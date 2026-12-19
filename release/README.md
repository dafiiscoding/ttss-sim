# BTL Tính toán song song (MI4364) — Release `v1.0.1`

> Dự án **mô phỏng** vòng đời nhóm (xem `SIMULATION.md`). Mã nguồn, test và số đo là thật; lịch sử
> nhóm là kịch bản luyện tập.

- **A1:** Tích vô hướng hai vector `double` (`src/a1_dotproduct/`).
- **A2:** Tấn công từ điển SHA-1/MD5 học thuật (`src/a2_dict/`, `src/vendor/hashlib/` MIT).
- **Benchmark:** `scripts/gen_data.py` (sinh wordlist), `scripts/run_bench.py` (đo, ghi CSV 23 cột).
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

## Chạy A1 & A2

```bash
./build/a1 100000 4 42 omp          # n, threads, seed, seq|omp
python3 scripts/gen_data.py --size 1000 --seed 42 --position mid --algo sha1 --output build/words.txt
./build/a2 --wordlist build/words.txt --target c67107001ddb0dc5c063ada5f61015ef194d8ad4 --algo sha1 \
  --variant omp --threads 4 --sched dynamic --chunk 64 --early-exit on
```

`a2` dùng mặc định `--input-mode stream --chunk 1`; `run_bench.py` dùng mặc định `memory`, `--chunk 64`,
`--early-exit off`. Khi so số đo với chạy tay, ghi rõ các cờ này.

## Đo, tổng hợp, vẽ

```bash
python3 scripts/run_bench.py --kind a1 --sizes 100000,1000000 --runs 5 --output build/a1-bench.csv
python3 scripts/summarize.py build/a1-bench.csv --max-p 4 --out build/a1-summary.md
python3 scripts/plot_svg.py build/a1-bench.csv --out build/a1-scaling.svg --title "A1 scaling"
```

- `run_bench.py` chạy **xen kẽ** (lượt 1 của seq, omp@1, omp@2…, rồi lượt 2…) để trạng thái máy trôi
  không thiên về cấu hình chạy sau. Từ chối ghi đè file CSV đã có.
- `scripts/extra_bench.sh results/<ngày>` chạy lại toàn bộ đợt đo 19/12 (~7 phút).
- `summarize.py` tách nhóm theo (bài, kích thước, thuật toán, chế độ, vị trí, early-exit, **lịch, chunk**,
  số luồng); cột `sp(total)` là speedup cả chương trình. `--max-p` = số CPU thật, để Amdahl `f` không lấy
  điểm chạy quá số CPU.

## Kết quả

Đọc `TEST_REPORT.md` trước (bảng, giới hạn, thí nghiệm bổ sung). Dữ liệu thô:

| Thư mục | Nội dung |
|---|---|
| `results/*.csv`, `*_summary.md`, `*.svg` | Đợt đo 17/12 (`v1.0.0`), 5 lượt/cấu hình |
| `results/2026-12-19/` | Đo lại xen kẽ 10 lượt; 8/16 luồng; dynamic/guided; early-exit; `alignas` A/B; `OMP_PLACES` |
| `results/2026-12-19b/` | Chạy lại `scripts/extra_bench.sh` cùng ngày (kiểm tái lập) |
| `results/ENV.md` | Máy đo, cách kiểm số nhân thật, ghim luồng |

Wordlist không nằm trong repo (`.gitignore`): sinh lại bằng `gen_data.py --seed 42`, rồi so cột
`dataset_id` (SHA-256 của file) trong CSV để biết đã sinh đúng.
