#!/usr/bin/env python3
"""Benchmark runner for A1 and A2 (MI4364) — canonical 23-column CSV with 1 MiB bounded line check."""

from __future__ import annotations

import argparse
import csv
import hashlib
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_LINE = 1024 * 1024
CSV_FIELDS = [
    "bench", "variant", "size", "dataset_id", "seed", "hash", "target_hash", "target_pos",
    "early_exit", "threads", "sched", "chunk", "input_mode", "run", "status", "timed_out",
    "scan_complete", "t_init", "t_io", "t_compute", "t_total", "items_checked", "result_hex",
]


def default_threads() -> list[int]:
    try:
        cpus = len(os.sched_getaffinity(0))
    except AttributeError:
        cpus = os.cpu_count() or 1
    out, t = [], 1
    while t <= cpus:
        out.append(t)
        t *= 2
    if cpus not in out:
        out.append(cpus)
    return out


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_bounded_lines(path: Path):
    with path.open("rb") as f:
        while True:
            raw = f.readline(MAX_LINE + 3)
            if not raw:
                break
            has_lf = raw.endswith(b"\n")
            if has_lf:
                raw = raw[:-1]
                if raw.endswith(b"\r"):
                    raw = raw[:-1]
            if len(raw) > MAX_LINE:
                raise ValueError("wordlist line exceeds 1 MiB")
            yield raw


def verify_wordlist(path: Path, algo: str, target_hash: str, target_pos: str) -> tuple[int, str]:
    """Stream-read wordlist with 1 MiB line limit and independently verify target_pos label."""
    digest_id = sha256_file(path)
    n = 0
    matches = []
    target_l = target_hash.lower()
    for idx, raw in enumerate(iter_bounded_lines(path)):
        n += 1
        if target_pos != "unknown" and hashlib.new(algo, raw).hexdigest() == target_l:
            matches.append(idx)
    if target_pos == "unknown":
        return n, digest_id
    if target_pos == "none":
        if matches:
            raise ValueError(f"target_pos=none but found {len(matches)} match(es)")
    else:
        if len(matches) != 1:
            raise ValueError(f"target_pos={target_pos} requires exactly 1 match, got {len(matches)}")
        idx = matches[0]
        if target_pos == "first" and idx != 0:
            raise ValueError(f"Expected first (0), got {idx}")
        if target_pos == "last" and idx != n - 1:
            raise ValueError(f"Expected last ({n - 1}), got {idx}")
        if target_pos == "mid" and not (n // 4 <= idx <= 3 * n // 4):
            raise ValueError(f"Expected mid, got {idx}/{n}")
    return n, digest_id


def parse_kv(stdout: str) -> dict[str, str]:
    out = {}
    for line in stdout.strip().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def run_a1(sizes: list[int], threads_list: list[int], runs: int, seed: int, output: Path) -> None:
    if runs < 5:
        raise ValueError("runs must be >= 5")
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    env = os.environ.copy()
    env.update({"OMP_PROC_BIND": "true", "OMP_PLACES": "cores"})
    rows = []
    for n in sizes:
        baseline = None
        # Run index outermost: seq and every omp config alternate, so slow drift in machine
        # state (turbo, heat, background load) cannot bias whichever variant ran last.
        for r in range(1, runs + 1):
            for variant, t_list in (("seq", [1]), ("omp", threads_list)):
                for t in t_list:
                    p = subprocess.run(
                        [str(ROOT / "build" / "a1"), str(n), str(t), str(seed), variant],
                        env=env, capture_output=True, text=True, check=True,
                    )
                    rec = list(csv.DictReader(p.stdout.strip().splitlines()))[0]
                    val = float(rec["result"])
                    if baseline is None:
                        baseline = val
                    elif abs(val - baseline) > 1e-6 + 1e-9 * abs(baseline):
                        raise RuntimeError(f"A1 mismatch: seq={baseline}, got={val}")
                    rows.append({
                        "bench": "a1", "variant": variant, "size": n, "dataset_id": "-", "seed": seed,
                        "hash": "-", "target_hash": "-", "target_pos": "-", "early_exit": "-",
                        "threads": t, "sched": "-", "chunk": "-", "input_mode": "ram", "run": r,
                        "status": "ok", "timed_out": 0, "scan_complete": 1,
                        "t_init": rec["t_init"], "t_io": "0", "t_compute": rec["t_compute"],
                        "t_total": rec["t_total"], "items_checked": "-", "result_hex": rec["result"],
                    })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(rows)


def run_a2(
    wordlist: Path, target: str, algo: str, target_pos: str, threads_list: list[int],
    sched: str, chunk: int, input_mode: str, early_exit: str, runs: int, output: Path,
) -> None:
    if runs < 5:
        raise ValueError("runs must be >= 5")
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    n_lines, digest_id = verify_wordlist(wordlist, algo, target, target_pos)
    env = os.environ.copy()
    env.update({"OMP_PROC_BIND": "true", "OMP_PLACES": "cores"})
    rows = []
    expected_status = None
    for r in range(1, runs + 1):  # interleaved, as in run_a1
        for variant, t_list in (("seq", [1]), ("omp", threads_list)):
            for t in t_list:
                p = subprocess.run(
                    [
                        str(ROOT / "build" / "a2"), "--wordlist", str(wordlist), "--target", target,
                        "--algo", algo, "--variant", variant, "--threads", str(t), "--sched", sched,
                        "--chunk", str(chunk), "--input-mode", input_mode, "--early-exit", early_exit,
                    ],
                    env=env, capture_output=True, text=True, check=True,
                )
                kv = parse_kv(p.stdout)
                if int(kv["timed_out"]) != 0:
                    raise RuntimeError("Timeout run excluded from benchmark CSV")
                if expected_status is None:
                    expected_status = kv["status"]
                elif kv["status"] != expected_status:
                    raise RuntimeError(f"Inconsistent status across runs: {expected_status} vs {kv['status']}")
                if early_exit == "off" and int(kv["checked"]) != n_lines:
                    raise RuntimeError(f"Full scan checked={kv['checked']} != lines={n_lines}")
                if kv["status"] == "found":
                    found_hash = hashlib.new(algo, bytes.fromhex(kv["result_hex"])).hexdigest()
                    if found_hash != target.lower():
                        raise RuntimeError("Returned candidate does not hash to target")
                rows.append({
                    "bench": "a2", "variant": variant, "size": n_lines, "dataset_id": digest_id, "seed": "-",
                    "hash": algo, "target_hash": target.lower(), "target_pos": target_pos, "early_exit": early_exit,
                    "threads": t, "sched": "-" if variant == "seq" else sched,
                    "chunk": "-" if variant == "seq" else chunk, "input_mode": input_mode, "run": r,
                    "status": kv["status"], "timed_out": kv["timed_out"], "scan_complete": kv["scan_complete"],
                    "t_init": kv["t_init"], "t_io": kv["t_io"], "t_compute": kv["t_compute"],
                    "t_total": kv["t_total"], "items_checked": kv["checked"], "result_hex": kv["result_hex"],
                })
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="\n") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(rows)


def main() -> None:
    p = argparse.ArgumentParser(description="Benchmark runner for A1/A2 (MI4364)")
    p.add_argument("--kind", choices=("a1", "a2"), required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--runs", "--repeats", dest="runs", type=int, default=5)
    p.add_argument("--threads", default="")
    p.add_argument("--sizes", default="100000,1000000")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--wordlist", default="")
    p.add_argument("--target", default="")
    p.add_argument("--algo", choices=("sha1", "md5"), default="sha1")
    p.add_argument("--target-pos", choices=("first", "mid", "last", "none", "unknown"), default="unknown")
    p.add_argument("--sched", choices=("static", "dynamic", "guided"), default="static")
    p.add_argument("--chunk", type=int, default=64)
    p.add_argument("--input-mode", choices=("memory", "stream"), default="memory")
    p.add_argument("--early-exit", choices=("on", "off"), default="off")
    args = p.parse_args()
    threads = [int(x) for x in args.threads.split(",") if x.strip()] if args.threads else default_threads()
    if args.kind == "a1":
        sizes = [int(x) for x in args.sizes.split(",") if x.strip()]
        run_a1(sizes, threads, args.runs, args.seed, Path(args.output))
    else:
        run_a2(
            Path(args.wordlist), args.target, args.algo, args.target_pos, threads,
            args.sched, args.chunk, args.input_mode, args.early_exit, args.runs, Path(args.output),
        )


if __name__ == "__main__":
    main()
