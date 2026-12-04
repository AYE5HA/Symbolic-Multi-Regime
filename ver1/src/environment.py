from __future__ import annotations

from typing import Optional, Tuple

import numpy as np

from .state import CircularObstacle, HumanTrack, MissionState, NavigationAdapter, RobotState, Vec2, WorldState


class SyntheticSocialEnvironment(NavigationAdapter):
    """2D social navigation environment with dynamic humans, goal/rule shifts, and shock hooks."""

    adapter_name = "synthetic_social_2d"

    def __init__(self) -> None:
        self._scenario = "nominal"
        self._seed = 42
        self._dt_s = 0.25
        self._step_idx = 0
        self._pos = Vec2(0.0, 0.0)
        self._vel = Vec2(0.0, 0.0)

    def _world_for_step(self, step: int, pos: Vec2, vel: Vec2) -> WorldState:
        t_s = step * self._dt_s
        goal = Vec2(8.0, 8.0)
        rev = 0
        changed_t = 0.0
        urgency = 0.5
        zone_c: Optional[Vec2] = None
        zone_r = 0.0

        if self._scenario == "instruction_norm_change" and t_s >= 2.0:
            goal = Vec2(8.5, 6.5)
            rev = 1
            changed_t = 2.0
            urgency = 0.85
            zone_c = Vec2(5.0, 5.2)
            zone_r = 0.9

        mission = MissionState(
            goal=goal,
            urgency=urgency,
            instruction_revision=rev,
            changed_at_s=changed_t,
            restricted_zone_center=zone_c,
            restricted_zone_radius_m=zone_r,
        )

        if self._scenario == "intent_shift":
            if t_s < 2.2:
                h_pos = Vec2(5.4 - 0.35 * t_s, 3.2 + 0.40 * t_s)
                h_vel = Vec2(-0.35, 0.40)
            else:
                dt_sh = t_s - 2.2
                h_pos = Vec2(4.63 - 0.65 * dt_sh, 4.08 - 0.25 * dt_sh)
                h_vel = Vec2(-0.65, -0.25)
            humans = (
                HumanTrack("h1", h_pos, h_vel, position_sigma_m=0.14, velocity_sigma_mps=0.25, observed_at_s=t_s),
            )
            obstacles = (CircularObstacle("obs1", Vec2(2.4, 4.6), 0.50),)
        elif self._scenario == "instruction_norm_change":
            humans = (
                HumanTrack("h1", Vec2(4.5, 4.8 + 0.25 * t_s), Vec2(0.0, 0.25), observed_at_s=t_s),
                HumanTrack("h2", Vec2(6.2, 5.8), Vec2(0.0, 0.0), observed_at_s=t_s),
            )
            obstacles = (CircularObstacle("obs1", Vec2(3.0, 3.5), 0.45),)
        else:
            humans = (HumanTrack("h1", Vec2(4.2, 2.2 + 0.45 * t_s), Vec2(0.0, 0.45), observed_at_s=t_s),)
            obstacles = (CircularObstacle("obs1", Vec2(2.6, 4.6), 0.50),)

        robot = RobotState(
            position=pos,
            velocity=vel,
            heading_rad=float(np.arctan2(vel.y, vel.x)) if vel.norm > 1e-6 else 0.78,
        )
        return WorldState(
            episode_id=f"{self._scenario}_s{self._seed}",
            time_s=t_s,
            dt_s=self._dt_s,
            robot=robot,
            mission=mission,
            humans=humans,
            obstacles=obstacles,
        )

    def reset(self, scenario: str, seed: int, dt_s: float = 0.25) -> WorldState:
        self._scenario = scenario
        self._seed = seed
        self._dt_s = dt_s
        self._step_idx = 0
        self._pos = Vec2(0.0, 0.0)
        self._vel = Vec2(0.0, 0.0)
        return self._world_for_step(0, self._pos, self._vel)

    def step(self, command_vel: Vec2) -> Tuple[WorldState, bool, bool]:
        curr_world = self._world_for_step(self._step_idx, self._pos, self._vel)
        next_pos = Vec2(self._pos.x + command_vel.x * self._dt_s, self._pos.y + command_vel.y * self._dt_s)
        self._pos = next_pos
        self._vel = command_vel
        self._step_idx += 1
        next_world = self._world_for_step(self._step_idx, self._pos, self._vel)

        collided = False
        for h in curr_world.humans:
            if next_pos.distance_to(h.position) - curr_world.robot.radius_m - h.radius_m <= 0.0:
                collided = True
        for o in curr_world.obstacles:
            if next_pos.distance_to(o.center) - curr_world.robot.radius_m - o.radius_m <= 0.0:
                collided = True
        if curr_world.mission.restricted_zone_center is not None and curr_world.mission.restricted_zone_radius_m > 0:
            dz = (
                next_pos.distance_to(curr_world.mission.restricted_zone_center)
                - curr_world.robot.radius_m
                - curr_world.mission.restricted_zone_radius_m
            )
            if dz <= 0.0:
                collided = True

        reached = (not collided) and (next_pos.distance_to(curr_world.mission.goal) <= 0.85)
        return next_world, collided, reached
