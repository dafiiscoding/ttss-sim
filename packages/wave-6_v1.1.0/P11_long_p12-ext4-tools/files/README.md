# BTL Tính toán song song (MI4364) — Release `v1.1.0`

> Dự án **mô phỏng** vòng đời nhóm (xem `SIMULATION.md`). Mã nguồn, test và số đo là thật; lịch sử
> nhóm là kịch bản luyện tập.

- **A1:** Tích vô hướng hai vector `double` (`src/a1_dotproduct/`).
- **A2:** Tấn công từ điển SHA-1/MD5 học thuật (`src/a2_dict/`, `src/vendor/hashlib/` MIT).
- **Dữ liệu mẫu nhỏ:** `data/sample/mid_100.txt` (100 từ, mật khẩu đích ở giữa).
- **Benchmark:** `scripts/gen_data.py` (sinh wordlist), `scripts/run_bench.py` (đo, ghi CSV 23 cột, nhận cả `--runs` và `--repeats`).
- **Bộ đo 12 CPU & kiểm chứng giả thuyết (`v1.1.0`):** `scripts/bench_p12.sh`, `scripts/check_p12.sh`, `scripts/bench_extra.py`, `scripts/exp_malloc.cpp`, `scripts/demo.sh`.
- **Tổng hợp & hình (chỉ cần Python chuẩn):** `scripts/summarize.py` (bảng median/IQR/speedup/Amdahl),
  `scripts/plot_svg.py` (đồ thị SVG).
- **Hình PNG (tùy chọn, cần `matplotlib`):** `scripts/plot_bench.py`, `scripts/plot_trace.py`.

## Yêu cầu

Linux hoặc WSL2: `g++` có OpenMP (đã thử g++ 13.3), Python ≥ 3.10. Không cần thư viện Python ngoài,
trừ khi dùng hai script PNG ở trên (`pip install matplotlib`).

## Build & chạy toàn bộ kiểm thử

```bash
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py        # 3 test
python3 tests/test_a2.py            # 9 test
python3 tests/test_bench.py         # 2 test
python3 tests/test_plot_bench.py    # 2 test
python3 scripts/summarize.py --self-check
```

## Chạy A1, A2 & demo nhanh

```bash
./build/a1 100000 4 42 omp          # n, threads, seed, seq|omp
./build/a2 --wordlist data/sample/mid_100.txt --target c67107001ddb0dc5c063ada5f61015ef194d8ad4 \
  --algo sha1 --variant omp --threads 4 --sched dynamic --chunk 1 --early-exit on
bash scripts/demo.sh                # mặc định nproc luồng, 1M từ, none, static
bash scripts/demo.sh 6 100000 mid guided
```

`a2` dùng mặc định `--input-mode stream --chunk 1`; `run_bench.py` dùng mặc định `memory`, `--chunk 64`,
`--early-exit off`. Khi so số đo với chạy tay, ghi rõ các cờ này.

## Đo, tổng hợp, vẽ

```bash
python3 scripts/run_bench.py --kind a1 --sizes 100000,1000000 --runs 5 --output build/a1-bench.csv
python3 scripts/summarize.py build/a1-bench.csv --max-p "$(nproc)" --out build/a1-summary.md
python3 scripts/plot_svg.py build/a1-bench.csv --out build/a1-scaling.svg --title "A1 scaling"
```

- `run_bench.py` chạy **xen kẽ** (lượt 1 của seq, omp@1, omp@2…, rồi lượt 2…) để trạng thái máy trôi
  không thiên về cấu hình chạy sau. Hỗ trợ cả `--runs` và `--repeats`. Từ chối ghi đè file CSV đã có.
- `scripts/extra_bench.sh results/<ngày>` chạy lại đợt đo bổ sung 19/12 (`MAX_P` mặc định = `$(nproc)`).
- `scripts/bench_p12.sh` đo bộ chuẩn `p = 1..nproc` (20 lượt/cấu hình, A2 trước A1, ~11 phút trên 12 CPU ext4); đổi cấu hình bằng `env P=1,6,12 REPEATS=10 bash scripts/bench_p12.sh`.
- `scripts/check_p12.sh results/p12_<giờ>` kiểm lượt chậm ở số luồng cao (40 lượt xen kẽ kèm `--trace`) và TSan Clang+Archer nếu máy có cài `clang++` + `libarcher.so`.
- `python3 scripts/bench_extra.py` chạy đợt đo bổ sung (`io`, `malloc`, `ht`, `hw`, `skew`, ~8 phút trên 12 CPU).
- `summarize.py` tách nhóm theo (bài, kích thước, thuật toán, chế độ, vị trí, early-exit, **lịch, chunk**,
  số luồng); cột `sp(total)` là speedup cả chương trình. `--max-p` = số CPU thật, để Amdahl `f` không lấy
  điểm chạy quá số CPU.

## Kết quả

Đọc `TEST_REPORT.md` trước (bảng, giới hạn, thí nghiệm bổ sung). Dữ liệu thô:

| Thư mục | Nội dung |
|---|---|
| `results/*.csv`, `*_summary.md`, `*.svg` | Đợt đo 17/12 (`v1.0.0`), 4 CPU `/mnt/c`, 5 lượt/cấu hình |
| `results/2026-12-19/` | Đo lại xen kẽ 10 lượt; 8/16 luồng; dynamic/guided; early-exit; `alignas` A/B; `OMP_PLACES` |
| `results/2026-12-19b/` | Chạy lại `scripts/extra_bench.sh` cùng ngày (kiểm tái lập) |
| `results/2026-12-20-12cpu/` | Đo nhanh 8/12/16 luồng khi WSL lên 12 CPU (10 lượt, `/mnt/c`) |
| `results/p12_20261220_194322/` | **Bộ đo chuẩn mới nhất (`v1.1.0`):** 15 CSV, 5.200 lượt, 12 CPU ext4, `p = 1..12`, 20 lượt/cấu hình, A2 trước A1, kèm `wait_policy.txt`, `check.txt`, `slow_runs.csv` |
| `results/extra_20261221_002631/` | **Đợt đo bổ sung kiểm giả thuyết:** `io`, `malloc`, `ht`, `hw`, `skew` (20 lượt xen kẽ, 12 CPU ext4, manifest 6/6) |
| `results/ENV.md` | Máy đo, cách kiểm số nhân thật, ghim luồng |

Wordlist lớn không nằm trong repo (`.gitignore`): sinh lại bằng `gen_data.py --seed 42`, rồi so cột
`dataset_id` (SHA-256 của file) trong CSV để biết đã sinh đúng. Riêng `data/sample/mid_100.txt` được giữ sẵn để chạy thử nhanh.
