from __future__ import annotations

import json
import os
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def main(results_dir: str = "results") -> None:
    sample_path = Path(results_dir) / "intent_shift_sample.json"
    if not sample_path.exists():
        raise FileNotFoundError(f"Missing {sample_path}; run experiments/run_benchmark.py first.")

    with sample_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(results_dir, exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))

    for pol, payload in data.items():
        xy = np.array(payload["traj"])
        axes[0].plot(xy[:, 0], xy[:, 1], "-o", markersize=3, label=pol)
        axes[1].plot(payload["clearances"], "-s", markersize=3, label=pol)

    axes[0].scatter([0.0], [0.0], c="green", s=70, label="Start")
    axes[0].scatter([8.0], [8.0], c="gold", edgecolor="black", s=110, marker="*", label="Goal")
    axes[0].set_title("Trajectories — intent_shift")
    axes[0].set_xlabel("X (m)")
    axes[0].set_ylabel("Y (m)")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8)

    axes[1].axhline(0.0, color="red", linestyle="--", linewidth=1.0, label="Contact boundary (0m)")
    axes[1].set_title("Clearance Over Time — intent_shift")
    axes[1].set_xlabel("Step")
    axes[1].set_ylabel("Clearance (m)")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    out_img = Path(results_dir) / "intent_shift_summary.png"
    plt.savefig(out_img, dpi=150)
    plt.close(fig)
    print(f"Saved plot to {out_img}")


if __name__ == "__main__":
    main()
