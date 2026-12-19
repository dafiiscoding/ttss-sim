#!/usr/bin/env python3
import csv
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GEN = str(ROOT / "scripts" / "gen_data.py")
BENCH = str(ROOT / "scripts" / "run_bench.py")


class TestBenchRunner(unittest.TestCase):
    def test_a1_smoke_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "a1.csv"
            subprocess.run(
                ["python3", BENCH, "--kind", "a1", "--sizes", "1000", "--threads", "1,2", "--runs", "5", "--output", str(out)],
                check=True,
            )
            with out.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 15)  # 5 seq + 5 omp(1) + 5 omp(2)
            p2 = subprocess.run(
                ["python3", BENCH, "--kind", "a1", "--sizes", "1000", "--threads", "1", "--runs", "5", "--output", str(out)],
                capture_output=True, text=True,
            )
            self.assertNotEqual(p2.returncode, 0)

    def test_a2_verify_target_pos_rejects_wrong_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            wl = Path(tmp) / "mid.txt"
            out = Path(tmp) / "a2.csv"
            gp = subprocess.run(
                ["python3", GEN, "--size", "50", "--seed", "42", "--position", "mid", "--algo", "sha1", "--output", str(wl)],
                capture_output=True, text=True, check=True,
            )
            target = gp.stdout.strip().split("target_hash=")[1].strip()
            bad = subprocess.run(
                [
                    "python3", BENCH, "--kind", "a2", "--wordlist", str(wl), "--target", target,
                    "--target-pos", "first", "--threads", "1", "--runs", "5", "--output", str(out),
                ],
                capture_output=True, text=True,
            )
            self.assertNotEqual(bad.returncode, 0)
            subprocess.run(
                [
                    "python3", BENCH, "--kind", "a2", "--wordlist", str(wl), "--target", target,
                    "--target-pos", "mid", "--threads", "1,2", "--runs", "5", "--output", str(out),
                ],
                check=True,
            )
            with out.open(encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 15)


if __name__ == "__main__":
    unittest.main()
