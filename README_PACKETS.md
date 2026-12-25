# BỘ PACKET MÔ PHỎNG VÒNG ĐỜI NHÓM — MI4364 (6 Wave · 11 Packet)

Thư mục này chứa 11 gói bàn giao (`packages/wave-*/Pxx_*/`) chia theo một trình tự phát triển mô phỏng của đề tài **Tính toán song song (`MI4364`)**:
- **A1:** Tích vô hướng hai vector `double` (`seq` vs `OpenMP reduction`).
- **A2:** Tấn công từ điển SHA-1/MD5 học thuật (`seq` → `OpenMP` → vá 4 lỗi biên: UTF-8 64B, đọc dòng 1 MiB, CR cuối file, timeout).

> **Nguyên tắc minh bạch (`SIMULATION.md`):** Bộ gói này phục vụ chia việc, đọc hiểu, tự chạy test và tích hợp theo mốc. Mỗi thành viên tự chạy kiểm thử và commit bằng tài khoản GitHub thật của mình, kèm công khai phần AI hỗ trợ trong `AI_USAGE.md`.

---

## Bản đồ 6 Wave · 11 Packet

| Wave / Tag | Packet | Người phụ trách | Phụ thuộc | Nhánh Git | Nội dung cốt lõi |
|---|---|---|---|---|---|
| **Wave 1** (`v0.1.0`) | [P01_duc_init-a1](packages/wave-1_v0.1.0/P01_duc_init-a1/HUONG_DAN.md) | Đức (`20237312`) | *(bắt đầu)* | `feat/init-a1-duc` | Khung repo, tài liệu PCAM, `build.sh` (A1), trọn bài A1 + test A1 |
| **Wave 1** (`v0.1.0`) | [P02_long_gen-data](packages/wave-1_v0.1.0/P02_long_gen-data/HUONG_DAN.md) | Long (`20237354`) | `P01` | `feat/gen-data-long` | `scripts/gen_data.py` sinh wordlist tổng hợp (SHA-1/MD5, 4 vị trí) |
| **Wave 2** (`v0.2.0`) | [P03_an_a2-seq](packages/wave-2_v0.2.0/P03_an_a2-seq/HUONG_DAN.md) | An (`20237288`) | `v0.1.0` | `feat/a2-seq-an` | `src/vendor/hashlib/*` (MIT), A2 lớp 1 (`seq`), `build.sh` (+A2), `test_a2.py` (`seq`) |
| **Wave 3** (`v0.3.0`) | [P04_an_a2-omp](packages/wave-3_v0.3.0/P04_an_a2-omp/HUONG_DAN.md) | An (`20237288`) | `v0.2.0` | `feat/a2-omp-an` | A2 lớp 2 (OpenMP `schedule(runtime)`, `atomic` early-exit, `critical`, `--timeout`, `--trace`) + `test_a2.py` (`omp`) |
| **Wave 3** (`v0.3.0`) | [P05_long_bench-suite](packages/wave-3_v0.3.0/P05_long_bench-suite/HUONG_DAN.md) | Long (`20237354`) | `v0.2.0` *(song song P04)* | `feat/bench-long` | `run_bench.py` (CSV 23 cột), `plot_bench.py`, `plot_trace.py`, `test_bench.py`, `test_plot_bench.py` |
| **Wave 4** (`v1.0.0`) | [P06_long_a2-edge-tests](packages/wave-4_v1.0.0/P06_long_a2-edge-tests/HUONG_DAN.md) | Long (`20237354`) | `v0.3.0` | `fix/a2-edge` *(chưa merge)* | Mở rộng `test_a2.py` bắt 4 lỗi thật: UTF-8 64B `>=0x80`, dòng >1 MiB, CR cuối file, timeout `nan` (FAIL thật) |
| **Wave 4** (`v1.0.0`) | [P07_an_fix-a2-edge](packages/wave-4_v1.0.0/P07_an_fix-a2-edge/HUONG_DAN.md) | An (`20237288`) | `P06` *(cùng nhánh)* | `fix/a2-edge` | A2 lớp 3 (bản cuối): `const unsigned char*`, `read_line()` 1 MiB, CR/timeout → PASS 100% |
| **Wave 4** (`v1.0.0`) | [P08_long_results](packages/wave-4_v1.0.0/P08_long_results/HUONG_DAN.md) | Long (`20237354`) | `P07` | `perf/results-long` | Đồng bộ 1 MiB trong `run_bench.py`, đo benchmark thật, `results/ENV.md` + manifest SHA-256 |
| **Wave 4** (`v1.0.0`) | [P09_duc_release-v1](packages/wave-4_v1.0.0/P09_duc_release-v1/HUONG_DAN.md) | Đức (`20237312`) | `P08` | `docs/release-v1` | Clean build, đồng bộ tài liệu, chốt `v1.0.0` (từ đây Đức làm `report/` độc lập khỏi `src/`) |
| **Wave 5** (`v1.0.1`) | [P10_long_tech-fixes](packages/wave-5_v1.0.1/P10_long_tech-fixes/HUONG_DAN.md) | Long (`20237354`) · An review · Đức tag | `v1.0.0` | `fix/post-release-long` | Vá do AI rà soát tìm ra: `alignas(64)` Trace, `--trace` fail-fast (+test, 9 test), runner chạy xen kẽ, `summarize.py`/`plot_svg.py`/`extra_bench.sh`, tự đo lại |
| **Wave 6** (`v1.1.0`) | [P11_long_p12-ext4-tools](packages/wave-6_v1.1.0/P11_long_p12-ext4-tools/HUONG_DAN.md) | Long (`20237354`) · An review · Đức tag | `v1.0.1` | `feat/p12-ext4-tools-long` | Bộ đo `p=1..nproc` trên `ext4` (`bench_p12.sh`, `check_p12.sh`), kiểm chứng giả thuyết (`bench_extra.py`, `exp_malloc.cpp`), `demo.sh`, `data/sample/mid_100.txt`, alias `--repeats` & `MAX_P` |

## Luật ghi nhật ký (áp dụng cho mọi phiên làm việc thật)

Con người quyết định; AI chỉ đề xuất. Sau mỗi phiên, người làm ghi ngay, không viết bù từ trí nhớ:

1. Ngày, người làm.
2. Prompt đã hỏi (nguyên văn) và câu trả lời của AI (ý chính hoặc đoạn trích).
3. Nhận, bỏ, sửa gì và vì sao.
4. Ai phản ứng, nói gì; ai chốt.
5. Lệnh đã chạy và output. Chưa chạy thì ghi "chưa chạy".

Ghi vào ô "Phần thật của bạn" trong `QUY-TRINH-MO-PHONG.html`, bấm Chép, rồi dán vào file riêng `nhat-ky/Pxx-<tên>.md` trong repo diễn tập (mẫu ở `HUONG-DAN-DIEN-TAP.md` mục 3). Không dán vào `DEVELOPMENT_LOG.md`: file đó có trong `files/` của nhiều gói nên gói sau chép đè mất. Lời thoại mô phỏng trong trang đó không phải lịch sử thật và không được dán vào log.
