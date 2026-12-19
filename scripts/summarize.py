#!/usr/bin/env python3
"""Summarize benchmark CSVs: median / min-max / IQR / std per configuration,
then speedup, efficiency and an Amdahl serial-fraction estimate per workload.

Reads one or more canonical 23-column CSVs (same schema as run_bench.py), so the
numbers come straight from measured runs; this script computes, it never invents.

Usage:
    python3 scripts/summarize.py results/a1_*.csv            # markdown to stdout
    python3 scripts/summarize.py results/a1.csv --out results/a1_summary.md
    python3 scripts/summarize.py results/a2_*.csv --max-p 4  # f only from p <= 4 CPUs
    python3 scripts/summarize.py --self-check                # run built-in checks
"""
from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import defaultdict
from pathlib import Path

# One workload = these columns shared by the seq baseline and its omp runs.
WORKLOAD_KEY = ("bench", "size", "dataset_id", "hash", "target_pos", "early_exit", "input_mode")


def percentile(values: list[float], q: float) -> float:
    """Linear-interpolation percentile (numpy default), q in [0, 100]."""
    if not values:
        raise ValueError("percentile of empty list")
    s = sorted(values)
    if len(s) == 1:
        return s[0]
    pos = (len(s) - 1) * q / 100.0
    lo = int(pos)
    frac = pos - lo
    if lo + 1 >= len(s):
        return s[lo]
    return s[lo] * (1 - frac) + s[lo + 1] * frac


def describe(values: list[float]) -> dict[str, float]:
    s = sorted(values)
    q1, q3 = percentile(s, 25), percentile(s, 75)
    return {
        "n": len(s),
        "median": statistics.median(s),
        "min": s[0],
        "max": s[-1],
        "iqr": q3 - q1,
        "std": statistics.pstdev(s) if len(s) > 1 else 0.0,
    }


def amdahl_serial_fraction(speedup: float, p: int) -> float | None:
    """Invert Amdahl's law S = 1/(f + (1-f)/p) for f. None if p <= 1."""
    if p <= 1:
        return None
    return (p / speedup - 1.0) / (p - 1.0)


def load(csv_paths: list[Path]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for p in csv_paths:
        with p.open(encoding="utf-8", newline="") as f:
            rows.extend(csv.DictReader(f))
    return rows


def summarize(rows: list[dict[str, str]], max_p: int | None = None) -> dict[tuple, dict]:
    """Group rows -> per (variant, sched, chunk, threads) stats + speedup/efficiency vs seq baseline.

    max_p caps the thread count used for the Amdahl estimate (pass the CPU count, so
    oversubscribed points such as 8 threads on 4 CPUs do not enter f)."""
    by_cfg: dict[tuple, list[tuple[float, float]]] = defaultdict(list)
    for r in rows:
        t_c = float(r["t_compute"])
        if t_c <= 0:
            continue
        # sched/chunk belong to the key: runs with different schedules must never share one median.
        cfg = tuple(r[k] for k in WORKLOAD_KEY) + (r["variant"], r["sched"], r["chunk"], int(r["threads"]))
        by_cfg[cfg].append((t_c, float(r["t_total"])))

    out: dict[tuple, dict] = {}
    workloads: dict[tuple, dict] = defaultdict(lambda: {"omp": defaultdict(dict)})
    for cfg, vals in by_cfg.items():
        wl, (variant, sched, chunk, threads) = cfg[:-4], cfg[-4:]
        stats = describe([c for c, _ in vals])
        stats["median_total"] = statistics.median(t for _, t in vals)
        out[cfg] = {"workload": wl, "variant": variant, "sched": sched, "chunk": chunk,
                    "threads": threads, **stats}
        if variant == "seq":
            workloads[wl]["baseline"] = stats["median"]
            workloads[wl]["baseline_total"] = stats["median_total"]
        else:
            workloads[wl]["omp"][(sched, chunk)][threads] = stats["median"]

    for cfg, rec in out.items():
        wl = rec["workload"]
        base, base_total = workloads[wl].get("baseline"), workloads[wl].get("baseline_total")
        if base and rec["variant"] == "omp" and rec["median"] > 0:
            sp = base / rec["median"]
            rec["speedup"] = sp
            rec["efficiency"] = sp / rec["threads"]
            rec["speedup_total"] = base_total / rec["median_total"]
        else:
            rec["speedup"] = rec["efficiency"] = rec["speedup_total"] = None

    # Amdahl per workload and schedule, from the largest thread count <= max_p.
    amdahl = {}
    for wl, d in workloads.items():
        base = d.get("baseline")
        for (sched, chunk), omp in d["omp"].items():
            ps = [t for t in omp if t > 1 and (max_p is None or t <= max_p)]
            if base and ps:
                p = max(ps)
                sp = base / omp[p]
                amdahl[wl + (sched, chunk)] = (p, sp, amdahl_serial_fraction(sp, p))
    return {"rows": out, "amdahl": amdahl}


def to_markdown(summary: dict) -> str:
    lines = []
    lines.append("| bench | size | algo | mode | pos | early | sched | variant | thr | n | median(s) | min | max | IQR | std | speedup | eff | sp(total) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    # WORKLOAD_KEY = (bench, size, dataset_id, hash, target_pos, early_exit, input_mode)
    def dash(v):
        return v if v not in ("-", "") else "-"
    def sched_of(rec):
        return "-" if rec["sched"] in ("-", "") else f"{rec['sched']},{rec['chunk']}"
    def sort_key(item):
        cfg, rec = item
        wl = rec["workload"]
        return (wl[0], int(wl[1]), wl[3], wl[6], wl[4], wl[5], rec["variant"] != "seq", sched_of(rec), rec["threads"])
    def fmt(v):
        return f"{v:.2f}" if v is not None else "-"
    for cfg, rec in sorted(summary["rows"].items(), key=sort_key):
        wl = rec["workload"]
        lines.append(
            f"| {wl[0]} | {wl[1]} | {dash(wl[3])} | {dash(wl[6])} | {dash(wl[4])} | {dash(wl[5])} | {sched_of(rec)} | "
            f"{rec['variant']} | {rec['threads']} | {rec['n']} | "
            f"{rec['median']:.4f} | {rec['min']:.4f} | {rec['max']:.4f} | {rec['iqr']:.4f} | "
            f"{rec['std']:.4f} | {fmt(rec['speedup'])} | {fmt(rec['efficiency'])} | {fmt(rec['speedup_total'])} |"
        )
    if summary["amdahl"]:
        lines.append("")
        lines.append("**Amdahl serial fraction f (from the largest-thread speedup, p <= --max-p):**")
        lines.append("")
        lines.append("| bench | size | algo | mode | pos | early | sched | p | speedup@p | f |")
        lines.append("|---|---|---|---|---|---|---|---|---|---|")
        for key, (p, sp, f) in sorted(summary["amdahl"].items(),
                                      key=lambda kv: (kv[0][0], int(kv[0][1]), kv[0][3], kv[0][6], kv[0][4], kv[0][5], kv[0][7])):
            wl, sched, chunk = key[:7], key[7], key[8]
            fs = f"{f:.3f}" if f is not None else "-"
            sc = "-" if sched in ("-", "") else f"{sched},{chunk}"
            lines.append(f"| {wl[0]} | {wl[1]} | {dash(wl[3])} | {dash(wl[6])} | {dash(wl[4])} | {dash(wl[5])} | {sc} | {p} | {sp:.2f} | {fs} |")
    return "\n".join(lines) + "\n"


def self_check() -> None:
    # Known values: median of [1,2,3,4,5] = 3; IQR = p75 - p25 = 4 - 2 = 2.
    d = describe([1, 2, 3, 4, 5])
    assert d["median"] == 3, d
    assert abs(d["iqr"] - 2.0) < 1e-9, d
    assert d["min"] == 1 and d["max"] == 5
    # Amdahl: perfect scaling S=p=4 -> f=0; S=1 -> f=1.
    assert abs(amdahl_serial_fraction(4.0, 4) - 0.0) < 1e-9
    assert abs(amdahl_serial_fraction(1.0, 4) - 1.0) < 1e-9
    # Speedup/efficiency end to end: seq median 1.0, omp@2 median 0.5 -> speedup 2, eff 1.
    hdr = WORKLOAD_KEY
    def row(variant, threads, tc, sched="-"):
        base = {k: "-" for k in (
            "bench size dataset_id seed hash target_hash target_pos early_exit threads sched "
            "chunk input_mode run status timed_out scan_complete t_init t_io t_compute t_total "
            "items_checked result_hex").split()}
        base.update(bench="a1", size="1000", input_mode="ram",
                    variant=variant, threads=str(threads), t_compute=str(tc), t_total=str(tc + 1.0),
                    sched=sched, chunk="-" if sched == "-" else "64", run="1")
        return base
    rows = [row("seq", 1, 1.0), row("omp", 2, 0.5, "static"), row("omp", 2, 0.5, "static"),
            row("omp", 2, 0.25, "dynamic"), row("omp", 8, 0.4, "static")]
    s = summarize(rows, max_p=4)
    by = {(r["sched"], r["threads"]): r for r in s["rows"].values() if r["variant"] == "omp"}
    assert abs(by[("static", 2)]["speedup"] - 2.0) < 1e-9, by[("static", 2)]
    assert abs(by[("static", 2)]["efficiency"] - 1.0) < 1e-9
    # Different schedules are kept apart (were merged into one median before 2026-12-19).
    assert abs(by[("dynamic", 2)]["speedup"] - 4.0) < 1e-9, by[("dynamic", 2)]
    # Whole-program speedup uses t_total: (1+1)/(0.5+1).
    assert abs(by[("static", 2)]["speedup_total"] - 2.0 / 1.5) < 1e-9
    # Amdahl ignores the oversubscribed 8-thread point when max_p=4.
    amd = {k[7]: v for k, v in s["amdahl"].items()}
    assert amd["static"][0] == 2 and amd["dynamic"][0] == 2, amd
    print("summarize.py self-check: PASS")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="*", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-check", action="store_true")
    ap.add_argument("--max-p", type=int, help="largest thread count used for Amdahl f (set to the CPU count)")
    args = ap.parse_args()
    if args.self_check:
        self_check()
        return 0
    if not args.csv:
        ap.error("give at least one CSV, or --self-check")
    md = to_markdown(summarize(load(args.csv), args.max_p))
    if args.out:
        args.out.write_text(md, encoding="utf-8")
        print(f"wrote {args.out}")
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
