#!/usr/bin/env python3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import plot_bench  # noqa: E402


class TestPlotBench(unittest.TestCase):
    def test_reject_duplicate_and_nan(self):
        header = "bench,variant,size,dataset_id,seed,hash,target_hash,target_pos,early_exit,threads,sched,chunk,input_mode,run,status,timed_out,scan_complete,t_init,t_io,t_compute,t_total,items_checked,result_hex\n"
        row_ok = "a1,seq,100,-,42,-,-,-,-,1,-,-,ram,1,ok,0,1,0.001,0,0.01,0.011,-,1.0\n"
        row_nan = "a1,seq,100,-,42,-,-,-,-,1,-,-,ram,2,ok,0,1,0.001,0,nan,0.011,-,1.0\n"
        with tempfile.TemporaryDirectory() as tmp:
            p_dup = Path(tmp) / "dup.csv"
            p_dup.write_text(header + row_ok + row_ok, encoding="utf-8")
            with self.assertRaises(ValueError):
                plot_bench.load_validated(p_dup)
            p_nan = Path(tmp) / "nan.csv"
            p_nan.write_text(header + row_ok + row_nan, encoding="utf-8")
            with self.assertRaises(ValueError):
                plot_bench.load_validated(p_nan)

    def test_a2_rows_differing_only_in_config_are_not_duplicates(self):
        header = "bench,variant,size,dataset_id,seed,hash,target_hash,target_pos,early_exit,threads,sched,chunk,input_mode,run,status,timed_out,scan_complete,t_init,t_io,t_compute,t_total,items_checked,result_hex\n"
        row_on = "a2,seq,100,abc,-,sha1,t,mid,on,1,-,-,memory,1,found,0,0,0.001,0.001,0.01,0.012,51,ff\n"
        row_off = "a2,seq,100,abc,-,sha1,t,mid,off,1,-,-,memory,1,found,0,1,0.001,0.001,0.02,0.022,100,ff\n"
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a2.csv"
            p.write_text(header + row_on + row_off, encoding="utf-8")
            self.assertEqual(len(plot_bench.load_validated(p)), 2)


if __name__ == "__main__":
    unittest.main()
