# BTL Tính toán song song (MI4364) — Release `v1.0.0`

- **A1:** Tích vô hướng hai vector `double` (`src/a1_dotproduct/`).
- **A2:** Tấn công từ điển SHA-1/MD5 học thuật (`src/a2_dict/`, `src/vendor/hashlib/` MIT).
- **Benchmark & Visualization:** `scripts/gen_data.py`, `scripts/run_bench.py`, `scripts/plot_bench.py`, `scripts/plot_trace.py`.

## Build & chạy toàn bộ kiểm thử

```bash
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
python3 tests/test_bench.py
python3 tests/test_plot_bench.py
```

## Chạy A1 & A2

```bash
./build/a1 100000 4 42 omp
python3 scripts/gen_data.py --size 1000 --seed 42 --position mid --algo sha1 --output build/words.txt
./build/a2 --wordlist build/words.txt --target c67107001ddb0dc5c063ada5f61015ef194d8ad4 --algo sha1 --variant omp --threads 4 --sched dynamic --chunk 64 --early-exit on
```

## Chạy Benchmark CSV 23 cột

```bash
python3 scripts/run_bench.py --kind a1 --sizes 100000,1000000 --runs 5 --output build/a1-bench.csv
python3 scripts/plot_bench.py build/a1-bench.csv build/a1-bench.png
```
