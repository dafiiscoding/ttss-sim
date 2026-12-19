# BTL Tính toán song song (MI4364)

- **A1:** Tích vô hướng hai vector `double` (`src/a1_dotproduct/`).
- **A2:** Tấn công từ điển SHA-1/MD5 học thuật (`src/a2_dict/`, triển khai từ Wave 2).

## Build & chạy A1 (Wave 1 — `v0.1.0`)

```bash
bash scripts/build.sh
./build/test_a1
./build/a1 10000 4 42 omp
./build/a1 10000 1 42 seq
python3 tests/test_a1_cli.py
```

## Sinh dữ liệu mẫu cho A2

```bash
python3 scripts/gen_data.py --size 100 --seed 42 --position mid --algo sha1 --output build/words.txt
```
