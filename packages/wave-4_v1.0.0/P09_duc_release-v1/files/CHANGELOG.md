# CHANGELOG

## [1.0.0] — Wave 4 (Release)
- **Long (`P06`):** Mở rộng `tests/test_a2.py` bắt 4 lỗi biên thật (UTF-8 `>= 0x80` khối 64B, dòng >1 MiB, CR cuối file, timeout `nan`).
- **An (`P07`):** Vá `src/a2_dict/main.cpp` (`const unsigned char*`, `read_line()` đệm 1 MiB, xử lý CR & `parse_timeout`) → `test_a2.py` PASS 100%.
- **Long (`P08`):** Đồng bộ kiểm tra dòng 1 MiB trong `scripts/run_bench.py`; bổ sung quy trình đo thật, `results/ENV.md` và manifest SHA-256.
- **Đức (`P09`):** Clean build, đồng bộ toàn bộ tài liệu, hoàn thiện `CONTRIBUTIONS.md` và gắn tag `v1.0.0` (tách nhánh `docs/report-duc` làm Báo cáo/Slide độc lập).

## [0.3.0] — Wave 3
- **An (`P04`):** Song song hóa OpenMP A2 (`schedule(runtime)`, `atomic` early-exit, `critical`, `--timeout`, `--trace`).
- **Long (`P05`):** `scripts/run_bench.py` (CSV 23 cột), `plot_bench.py`, `plot_trace.py`, `tests/test_bench.py`, `tests/test_plot_bench.py`.

## [0.2.0] — Wave 2
- **An (`P03`):** Tích hợp `Cra3z/hashlib 1.1.2` (MIT); cài đặt A2 `seq`, cập nhật `build.sh` và `tests/test_a2.py` (`seq`).

## [0.1.0] — Wave 1
- **Đức (`P01`):** Khung repo, tài liệu PCAM, `build.sh` (A1), trọn bài A1 + test A1.
- **Long (`P02`):** Thêm `scripts/gen_data.py`.
