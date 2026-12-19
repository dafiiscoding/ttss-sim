#!/usr/bin/env python3
"""Plot Speedup and Efficiency from canonical 23-column benchmark CSV."""

import csv
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

# Every column that distinguishes one benchmark configuration from another, plus the run index.
RUN_KEY = (
    "bench", "variant", "size", "dataset_id", "hash", "target_pos", "early_exit",
    "threads", "sched", "chunk", "input_mode", "run",
)
# One curve = one workload; seq and omp rows of the same workload share these columns.
CURVE_KEY = ("bench", "size", "dataset_id", "hash", "target_pos", "early_exit", "input_mode")


def load_validated(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for r in rows:
        key = tuple(r[k] for k in RUN_KEY)
        if key in seen:
            raise ValueError(f"Duplicate run key: {key}")
        seen.add(key)
        t_c = float(r["t_compute"])
        if not math.isfinite(t_c) or t_c <= 0:
            raise ValueError(f"Non-finite or non-positive t_compute: {r['t_compute']}")
        if r["status"] not in ("ok", "found", "not_found"):
            raise ValueError(f"Invalid status: {r['status']}")
    return rows


def plot_csv(csv_path: Path, out_png: Path) -> None:
    import matplotlib.pyplot as plt

    rows = load_validated(csv_path)
    curves = defaultdict(list)
    for r in rows:
        curves[tuple(r[k] for k in CURVE_KEY)].append(r)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
    for key, sub in sorted(curves.items(), key=lambda kv: (kv[0][0], int(kv[0][1]), kv[0][2:])):
        omp_cfg = {(r["sched"], r["chunk"]) for r in sub if r["variant"] == "omp"}
        if len(omp_cfg) > 1:
            raise ValueError(f"Mixed sched/chunk in one curve {key}: {sorted(omp_cfg)}; plot each scheduler separately")
        seq_times = [float(r["t_compute"]) for r in sub if r["variant"] == "seq"]
        if not seq_times:
            raise ValueError(f"No seq baseline for curve {key}")
        seq_med = statistics.median(seq_times)
        threads = sorted({int(r["threads"]) for r in sub if r["variant"] == "omp"})
        sp = [seq_med / statistics.median(float(r["t_compute"]) for r in sub if r["variant"] == "omp" and int(r["threads"]) == t) for t in threads]
        ef = [s / t for s, t in zip(sp, threads)]
        bench, size, _, _, target_pos, early_exit, _ = key
        label = f"{bench} N={int(size):,}"
        if bench == "a2":
            label += f" pos={target_pos} early={early_exit}"
        ax1.plot(threads, sp, marker="o", label=label)
        ax2.plot(threads, ef, marker="s", label=label)

    ax1.set_title("Speedup (median t_compute)")
    ax1.set_xlabel("Threads")
    ax1.set_ylabel("Speedup S")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    ax2.set_title("Efficiency E = S / p")
    ax2.set_xlabel("Threads")
    ax2.set_ylabel("Efficiency E")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: plot_bench.py <input.csv> <output.png>")
    plot_csv(Path(sys.argv[1]), Path(sys.argv[2]))
