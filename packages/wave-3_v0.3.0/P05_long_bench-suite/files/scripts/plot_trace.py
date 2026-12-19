#!/usr/bin/env python3
"""Plot thread timeline Gantt chart from A2 --trace CSV."""

import csv
import sys
from pathlib import Path


def plot_trace(csv_path: Path, out_png: Path) -> None:
    import matplotlib.pyplot as plt

    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    fig, ax = plt.subplots(figsize=(9, 3.5))
    for r in rows:
        t = int(r["thread"])
        b, e = float(r["first_hash_start"]), float(r["last_hash_end"])
        ax.barh(t, max(e - b, 1e-6), left=b, height=0.55, alpha=0.8)
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("OpenMP Thread ID")
    ax.set_title("A2 Thread Execution Span (--trace)")
    ax.grid(True, axis="x", alpha=0.3)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: plot_trace.py <trace.csv> <output.png>")
    plot_trace(Path(sys.argv[1]), Path(sys.argv[2]))
