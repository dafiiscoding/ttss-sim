# CHANGELOG

## [1.0.1] — Wave 5 (vá kỹ thuật sau release)
> Các thay đổi dưới đây do **AI** làm ngày 17–19/12 khi rà soát bản `v1.0.0`; trong kịch bản diễn tập,
> Long áp dụng chúng qua gói `P10` (An review phần `a2`, Đức gắn tag). Ghi kèm trong `AI_USAGE.md`.
- **A2:** `struct alignas(64) Trace` để bản ghi trace của các luồng không chung dòng cache (đo 20 vòng: chênh ~3%, chưa tách khỏi nhiễu; giữ vì đúng nguyên tắc và không tốn gì).
- **A2:** `--trace` trỏ tới file đã có bị từ chối **trước** khi quét, không phải sau khi quét xong; thêm test (`test_a2.py` 9/9).
- **Runner:** `run_bench.py` chạy xen kẽ các cấu hình theo từng lượt (trước: hết seq rồi mới omp → trạng thái máy trôi làm lệch `t_init` A1 2M ~10%).
- **Tổng hợp:** thêm `scripts/summarize.py` (median/IQR/std, speedup, efficiency, speedup `t_total`, Amdahl `f` với `--max-p`, nhóm theo cả lịch + chunk) và `scripts/plot_svg.py` (SVG, không cần matplotlib).
- **Kết quả:** đo lại 10 lượt xen kẽ + thí nghiệm bổ sung (8/16 luồng, dynamic/guided, early-exit, `alignas` A/B, `OMP_PLACES`) ở `results/2026-12-19/`; cập nhật `TEST_REPORT.md`, `results/ENV.md`, `README.md`; `.gitignore` thêm `.venv/`.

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
