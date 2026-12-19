#!/usr/bin/env python3
import hashlib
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


class TestA2Seq(unittest.TestCase):
    def run_a2(self, args: list[str]) -> dict[str, str]:
        p = subprocess.run([BIN, *args], capture_output=True, text=True, check=True)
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
                    for mode in ("memory", "stream"):
                        res = self.run_a2([
                            "--wordlist", str(wl), "--target", target,
                            "--algo", algo, "--variant", "seq", "--input-mode", mode, "--early-exit", "on",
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


if __name__ == "__main__":
    unittest.main()
