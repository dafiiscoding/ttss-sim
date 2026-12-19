#!/usr/bin/env python3
import csv
import hashlib
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = str(ROOT / "build" / "a2")
GEN = str(ROOT / "scripts" / "gen_data.py")


def parse_kv(stdout: str) -> dict[str, str]:
    out = {}
    for line in stdout.strip().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


class TestA2Full(unittest.TestCase):
    def run_a2(self, args: list[str], env=None) -> dict[str, str]:
        p = subprocess.run([BIN, *args], env=env, capture_output=True, text=True, check=True)
        return parse_kv(p.stdout)

    def test_sha1_and_md5_all_positions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for algo in ("sha1", "md5"):
                for pos in ("first", "mid", "last", "none"):
                    wl = Path(tmp) / f"{algo}_{pos}.txt"
                    gp = subprocess.run(
                        ["python3", GEN, "--size", "50", "--seed", "42", "--position", pos, "--algo", algo, "--output", str(wl)],
                        capture_output=True, text=True, check=True,
                    )
                    target = gp.stdout.strip().split("target_hash=")[1].strip()
                    for variant in ("seq", "omp"):
                        for mode in ("memory", "stream"):
                            res = self.run_a2([
                                "--wordlist", str(wl), "--target", target, "--algo", algo,
                                "--variant", variant, "--threads", "2" if variant == "omp" else "1",
                                "--input-mode", mode, "--early-exit", "on",
                            ])
                            if pos == "none":
                                self.assertEqual(res["status"], "not_found")
                                self.assertEqual(int(res["checked"]), 50)
                                self.assertEqual(int(res["scan_complete"]), 1)
                            else:
                                self.assertEqual(res["status"], "found")
                                found_bytes = bytes.fromhex(res["result_hex"])
                                self.assertEqual(hashlib.new(algo, found_bytes).hexdigest(), target)

    def test_early_exit_off_scans_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "first.txt"
            gp = subprocess.run(
                ["python3", GEN, "--size", "40", "--seed", "7", "--position", "first", "--algo", "sha1", "--output", str(wl)],
                capture_output=True, text=True, check=True,
            )
            target = gp.stdout.strip().split("target_hash=")[1].strip()
            res = self.run_a2([
                "--wordlist", str(wl), "--target", target, "--algo", "sha1",
                "--variant", "seq", "--input-mode", "memory", "--early-exit", "off",
            ])
            self.assertEqual(res["status"], "found")
            self.assertEqual(int(res["checked"]), 40)
            self.assertEqual(int(res["scan_complete"]), 1)

    def test_seq_vs_omp_all_schedulers(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "mid.txt"
            gp = subprocess.run(
                ["python3", GEN, "--size", "500", "--seed", "42", "--position", "mid", "--algo", "sha1", "--output", str(wl)],
                capture_output=True, text=True, check=True,
            )
            target = gp.stdout.strip().split("target_hash=")[1].strip()
            seq = self.run_a2(["--wordlist", str(wl), "--target", target, "--variant", "seq", "--early-exit", "off"])
            for sched in ("static", "dynamic", "guided"):
                omp = self.run_a2([
                    "--wordlist", str(wl), "--target", target, "--variant", "omp",
                    "--threads", "2", "--sched", sched, "--chunk", "16", "--early-exit", "off",
                ])
                self.assertEqual(omp["status"], "found")
                self.assertEqual(omp["result_hex"], seq["result_hex"])
                self.assertEqual(int(omp["checked"]), 500)
                self.assertEqual(int(omp["scan_complete"]), 1)

    def test_trace_matches_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "none.txt"
            trace = Path(tmp) / "trace.csv"
            gp = subprocess.run(
                ["python3", GEN, "--size", "200", "--seed", "9", "--position", "none", "--algo", "md5", "--output", str(wl)],
                capture_output=True, text=True, check=True,
            )
            target = gp.stdout.strip().split("target_hash=")[1].strip()
            res = self.run_a2([
                "--wordlist", str(wl), "--target", target, "--algo", "md5", "--variant", "omp",
                "--threads", "2", "--sched", "dynamic", "--chunk", "8", "--trace", str(trace),
            ])
            with trace.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(sum(int(r["checked"]) for r in rows), int(res["checked"]))

    def test_trace_refuses_existing_file_before_scanning(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "no_such_wordlist.txt"  # never opened if the trace check comes first
            trace = Path(tmp) / "trace.csv"
            trace.write_text("keep me\n", encoding="utf-8")
            target = hashlib.sha1(b"alpha").hexdigest()
            p = subprocess.run(
                [BIN, "--wordlist", str(missing), "--target", target, "--variant", "omp", "--threads", "2", "--trace", str(trace)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("trace output already exists", p.stderr)
            self.assertEqual(trace.read_text(encoding="utf-8"), "keep me\n")

    def test_thread_limit_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "w.txt"
            wl.write_text("alpha\nbeta\n", encoding="utf-8")
            target = hashlib.sha1(b"alpha").hexdigest()
            env = os.environ.copy()
            env["OMP_THREAD_LIMIT"] = "1"
            p = subprocess.run(
                [BIN, "--wordlist", str(wl), "--target", target, "--variant", "omp", "--threads", "4"],
                env=env, capture_output=True, text=True,
            )
            self.assertNotEqual(p.returncode, 0)

    def test_utf8_block_boundaries(self):
        """Regression test: 17 block-boundary byte lengths containing bytes >= 0x80."""
        lengths = [0, 1, 2, 54, 55, 56, 57, 62, 63, 64, 65, 66, 119, 120, 127, 128, 129]
        with tempfile.TemporaryDirectory() as tmp:
            for algo in ("sha1", "md5"):
                for n in lengths:
                    raw = (b"\xc3\xa9" * ((n // 2) + 1))[:n]
                    wl = Path(tmp) / f"{algo}_{n}.txt"
                    wl.write_bytes(raw + b"\n")
                    target = hashlib.new(algo, raw).hexdigest()
                    res = self.run_a2(["--wordlist", str(wl), "--target", target, "--algo", algo, "--variant", "omp", "--threads", "2"])
                    self.assertEqual(res["status"], "found", f"Failed {algo} len={n} with UTF-8 >= 0x80")
                    self.assertEqual(bytes.fromhex(res["result_hex"]), raw)

    def test_reject_line_over_1mib(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "huge.txt"
            wl.write_bytes(b"a" * (1024 * 1024 + 10) + b"\n")
            target = hashlib.sha1(b"x").hexdigest()
            p = subprocess.run([BIN, "--wordlist", str(wl), "--target", target, "--variant", "seq"], capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0, "Must reject line > 1 MiB")

    def test_standalone_cr_at_eof_and_bad_timeout(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "cr_eof.txt"
            raw = b"pass_with_cr\r"
            wl.write_bytes(raw)
            target = hashlib.sha1(raw).hexdigest()
            res = self.run_a2(["--wordlist", str(wl), "--target", target, "--variant", "seq"])
            self.assertEqual(res["status"], "found")
            self.assertEqual(bytes.fromhex(res["result_hex"]), raw)

            for bad_t in ("nan", "inf", "-1", "1.5s"):
                p = subprocess.run(
                    [BIN, "--wordlist", str(wl), "--target", target, "--variant", "seq", "--timeout", bad_t],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(p.returncode, 0, f"Must reject --timeout {bad_t}")


if __name__ == "__main__":
    unittest.main()
