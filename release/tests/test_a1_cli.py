#!/usr/bin/env python3
import csv
import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = str(ROOT / "build" / "a1")


class TestA1CLI(unittest.TestCase):
    def test_valid_seq_and_omp(self):
        p_seq = subprocess.run([BIN, "1000", "1", "42", "seq"], capture_output=True, text=True, check=True)
        p_omp = subprocess.run([BIN, "1000", "2", "42", "omp"], capture_output=True, text=True, check=True)
        r_seq = list(csv.DictReader(p_seq.stdout.strip().splitlines()))[0]
        r_omp = list(csv.DictReader(p_omp.stdout.strip().splitlines()))[0]
        self.assertEqual(r_seq["variant"], "seq")
        self.assertEqual(r_omp["variant"], "omp")
        self.assertAlmostEqual(float(r_seq["result"]), float(r_omp["result"]), places=9)

    def test_reject_invalid_args(self):
        bad_cases = [
            ["100abc", "1", "42", "seq"],
            ["-10", "1", "42", "seq"],
            ["100", "0", "42", "omp"],
            ["100", "2", "-1", "omp"],
            ["100", "2", "42", "gpu"],
        ]
        for args in bad_cases:
            p = subprocess.run([BIN, *args], capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0, f"Should reject {args}")

    def test_reject_insufficient_threads(self):
        env = os.environ.copy()
        env["OMP_THREAD_LIMIT"] = "1"
        p = subprocess.run([BIN, "1000", "4", "42", "omp"], env=env, capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)


if __name__ == "__main__":
    unittest.main()
