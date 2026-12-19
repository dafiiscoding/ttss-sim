#!/usr/bin/env python3
"""Dependency-free SVG scaling chart (speedup + efficiency vs threads), one line per
workload, from one or more canonical benchmark CSVs. Reuses summarize.summarize for the
numbers, so chart == table. No matplotlib / numpy needed; the .svg embeds offline.

Usage:
    python3 scripts/plot_svg.py results/a1_scaling_real.csv --out results/a1_scaling.svg --title "A1 scaling"
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import summarize as S  # noqa: E402

PALETTE = ["#3b82f6", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899", "#14b8a6"]


def collect(csv_paths: list[Path]):
    """-> ({label: {threads: speedup}}, {label: {threads: efficiency}}, max_threads)."""
    summary = S.summarize(S.load(csv_paths))
    sp: dict[str, dict[int, float]] = {}
    ef: dict[str, dict[int, float]] = {}
    for rec in summary["rows"].values():
        if rec["speedup"] is None:
            continue
        wl = rec["workload"]  # (bench,size,dataset_id,hash,target_pos,early_exit,input_mode)
        algo = wl[3] if wl[3] not in ("-", "") else ""
        mode = wl[6] if wl[6] not in ("-", "") else ""
        label = f"{wl[0]} n={wl[1]}" + (f" {algo}" if algo else "") + (f"/{mode}" if mode else "")
        if wl[4] not in ("-", "", "none") or wl[5] == "on":  # early-exit runs: position and flag matter
            label += f" pos={wl[4]} early={wl[5]}"
        if rec["sched"] not in ("-", ""):
            label += f" {rec['sched']},{rec['chunk']}"
        sp.setdefault(label, {})[rec["threads"]] = rec["speedup"]
        ef.setdefault(label, {})[rec["threads"]] = rec["efficiency"]
    max_t = max((t for d in sp.values() for t in d), default=1)
    return sp, ef, max_t


def panel(x0, y0, w, h, data, ymax, title, ymax_threads, ideal):
    """Return SVG fragment for one panel; data = {label: {x: y}}."""
    pad_l, pad_b, pad_t = 44, 28, 26
    px0, py0 = x0 + pad_l, y0 + pad_t
    pw, ph = w - pad_l - 12, h - pad_t - pad_b
    xmin, xmax = 1, ymax_threads
    def X(t): return px0 + (t - xmin) / max(xmax - xmin, 1) * pw
    def Y(v): return py0 + ph - (v / ymax) * ph
    out = [f'<text x="{x0 + w/2:.0f}" y="{y0+14:.0f}" text-anchor="middle" '
           f'font-size="13" font-weight="600" fill="#e5e7eb">{title}</text>']
    # y gridlines + labels
    steps = 4
    for i in range(steps + 1):
        v = ymax * i / steps
        yy = Y(v)
        out.append(f'<line x1="{px0:.0f}" y1="{yy:.1f}" x2="{px0+pw:.0f}" y2="{yy:.1f}" '
                   f'stroke="#374151" stroke-width="1"/>')
        out.append(f'<text x="{px0-6:.0f}" y="{yy+4:.0f}" text-anchor="end" font-size="10" '
                   f'fill="#9ca3af">{v:.1f}</text>')
    # x ticks (integer threads)
    for t in range(xmin, xmax + 1):
        xx = X(t)
        out.append(f'<text x="{xx:.0f}" y="{py0+ph+16:.0f}" text-anchor="middle" font-size="10" '
                   f'fill="#9ca3af">{t}</text>')
    out.append(f'<text x="{px0+pw/2:.0f}" y="{y0+h-2:.0f}" text-anchor="middle" font-size="10" '
               f'fill="#9ca3af">threads</text>')
    if ideal is not None:
        out.append(f'<line x1="{X(xmin):.1f}" y1="{Y(ideal(xmin)):.1f}" x2="{X(xmax):.1f}" '
                   f'y2="{Y(ideal(xmax)):.1f}" stroke="#6b7280" stroke-dasharray="4 3" stroke-width="1.5"/>')
    for i, (label, pts) in enumerate(sorted(data.items())):
        c = PALETTE[i % len(PALETTE)]
        xs = sorted(pts)
        poly = " ".join(f"{X(t):.1f},{Y(pts[t]):.1f}" for t in xs)
        out.append(f'<polyline points="{poly}" fill="none" stroke="{c}" stroke-width="2"/>')
        for t in xs:
            out.append(f'<circle cx="{X(t):.1f}" cy="{Y(pts[t]):.1f}" r="3" fill="{c}"/>')
    return "\n".join(out)


def legend(x, y, labels):
    out = []
    for i, label in enumerate(sorted(labels)):
        c = PALETTE[i % len(PALETTE)]
        yy = y + i * 16
        out.append(f'<rect x="{x}" y="{yy-8}" width="11" height="11" fill="{c}"/>')
        out.append(f'<text x="{x+16}" y="{yy+1}" font-size="10" fill="#d1d5db">{label}</text>')
    return "\n".join(out)


def build_svg(csv_paths: list[Path], title: str) -> str:
    sp, ef, max_t = collect(csv_paths)
    if not sp:
        raise SystemExit("no seq+omp workload pairs found")
    W, H = 920, 400
    sp_max = max(max(d.values()) for d in sp.values())
    sp_ymax = max(max_t, sp_max) * 1.1
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'font-family="system-ui,Segoe UI,sans-serif">',
        f'<rect width="{W}" height="{H}" fill="#111827"/>',
        f'<text x="{W/2:.0f}" y="18" text-anchor="middle" font-size="14" font-weight="700" '
        f'fill="#f9fafb">{title}</text>',
        panel(0, 28, 430, 300, sp, sp_ymax, "Speedup (median seq / median omp)", max_t,
              ideal=lambda t: t),
        panel(460, 28, 430, 300, ef, 1.15, "Efficiency (speedup / threads)", max_t,
              ideal=lambda t: 1.0),
        legend(20, 348, sp.keys()),
        '</svg>',
    ]
    return "\n".join(parts)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", nargs="+", type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--title", default="Scaling")
    args = ap.parse_args()
    args.out.write_text(build_svg(args.csv, args.title), encoding="utf-8")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
