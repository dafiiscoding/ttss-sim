# DEVELOPMENT_LOG — Nhật ký trao đổi, review & quyết định kỹ thuật

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

> Lưu ý: Nhật ký này ghi lại các mốc quyết định kỹ thuật, bất đồng và review chéo theo từng Wave (xem `SIMULATION.md`).

> Phần “Review” ghi sẵn là kịch bản: chỉ giữ sau khi người review đã đọc và chạy thật, và sửa theo đúng điều đã làm.

## Wave 1 (`v0.1.0`)
### P01 (Đức) — Khung repo & A1
- **Bàn kế hoạch với AI & bác bỏ đề xuất:** Bác bỏ lưu file `.txt` 1.6 GB và `float`; chốt sinh vector trong RAM bằng `std::mt19937(seed)`, `double` + ngưỡng hỗn hợp `atol + rtol * |a|`, kiểm `omp_set_dynamic(0)` + probe thread.
- **Review (An):** Xác nhận `dot.hpp`, `test_a1.cpp` (ca tổng bằng 0) và `test_a1_cli.py` đạt chuẩn.

### P02 (Long) — Script sinh dữ liệu A2 (`gen_data.py`)
- Dùng chuỗi tổng hợp theo seed cố định, cấm ghi đè file đã có và kiểm tra số hash khớp trước khi ghi.
- **Review (Đức):** Kiểm tra đủ 4 vị trí (`first|mid|last|none`) x 2 thuật toán (`sha1|md5`) -> chốt đóng **Wave 1 (`v0.1.0`)**.

## Wave 2 (`v0.2.0`) — P03 (An)
- **Bàn chọn thư viện băm với AI & bác bỏ OpenSSL:**
  - AI gợi ý link `-lcrypto` (OpenSSL). Nhóm bác bỏ vì dễ lệch phiên bản/lỗi link giữa 3 máy Windows/WSL.
  - **Chốt:** Dùng `Cra3z/hashlib 1.1.2` (header-only, MIT) kèm `LICENSE` và `SOURCE.md`.
- **Review chéo (Đức & Long):** Xác nhận output 9 dòng `key=value` đúng hợp đồng và cấu trúc đọc theo lô `words` sẵn sàng cho OpenMP ở Wave 3 -> chốt đóng **Wave 2 (`v0.2.0`)**.

## Wave 3 (`v0.3.0`) — P04 (An)
- **Bất đồng kỹ thuật #1 (`atomic` vs `omp cancel`):**
  - AI gợi ý `#pragma omp cancel for` để dừng vòng lặp khi tìm thấy hash.
  - Thử thực tế cho thấy `omp cancel` tắt mặc định nếu thiếu `OMP_CANCELLATION=true`.
  - **Chốt (An + Đức):** Dùng `std::atomic<bool> found` bỏ qua bước băm ở các vòng lặp còn lại + `#pragma omp critical(a2_result)` để ghi `result`; ghi rõ ngữ nghĩa trong `ARCHITECTURE.md`.
- **Review (Đức):** Xác nhận `scan_complete`, `timed_out`, `OMP_THREAD_LIMIT` và tổng `checked` trong `--trace` khớp tổng thực tế.

## Wave 3 (`v0.3.0`) — P05 (Long)
- **Bất đồng kỹ thuật #2 (P05 — Long + Đức):**
  - Đề xuất đổi stdout `a2` sang CSV bị bác bỏ vì phá `test_a2.py` và khó đọc khi chạy tay.
  - **Chốt:** Giữ `key=value` ở `a2`; `run_bench.py` chuyển đổi về CSV 23 cột, tự băm xác minh `target_pos`, và tách rõ speedup cùng khối lượng việc (`none` / `early-exit off`) với tỷ số tìm sớm (`early-exit on`).
- **Đóng Wave 3:** Cả `P04` và `P05` merge vào `main` -> tag **`v0.3.0`**.

## Wave 4 (`v1.0.0`) — P06 (Long, nhánh `fix/a2-edge`)
- **Phát hiện 4 lỗi thật qua kiểm chứng độc lập (3 test FAIL):**
  1. `test_utf8_block_boundaries` FAIL trên các chuỗi `>= 64 byte` có byte `>= 0x80` — nguyên nhân do `hashlib::w_table_` đọc `char` có dấu (sign-extend) khi xử lý trực tiếp khối 64 byte.
  2. `test_reject_line_over_1mib` FAIL — `std::getline` không chặn dòng >1 MiB.
  3. `test_standalone_cr_at_eof_and_bad_timeout` FAIL — cắt nhầm `\r` ở cuối file không có LF.
  4. Cùng test trên — `std::stod` chấp nhận `nan`/`inf` cho `--timeout`.
- Đẩy commit tái hiện lỗi lên nhánh `fix/a2-edge` (chưa merge `main`) bàn giao cho An vá ở `P07`.

## Wave 4 (`v1.0.0`) — P07 (An)
- **P07 (An):** Vá `const unsigned char*`, thêm `read_line()` đệm 1 MiB, sửa cắt `\r` (`!input.eof()`) và `parse_timeout()` trong `src/a2_dict/main.cpp` → toàn bộ `tests/test_a2.py` chuyển **FAIL → PASS 100%**.
- **Review (Long & Đức):** Xác nhận PASS, merge `--no-ff` nhánh `fix/a2-edge` vào `main`.

## Wave 6 (`v1.1.0`) — P11 (Long)
- **Đồng bộ công cụ đo 12 CPU ext4 & kiểm chứng giả thuyết:**
  - Bổ sung `bench_p12.sh`, `check_p12.sh`, `bench_extra.py`, `exp_malloc.cpp`, `demo.sh`, `data/sample/mid_100.txt`.
  - Thêm alias `--repeats` cho `--runs` trong `run_bench.py`; bỏ hardcode `--max-p 4` trong `extra_bench.sh` (`MAX_P=${MAX_P:-$(nproc)}`).
  - Các script mới tự sinh wordlist nếu thiếu và tự fallback `plot_svg.py` nếu máy thiếu `matplotlib`.
- **Review (An & Đức):** Xác nhận toàn bộ test, `demo.sh`, `exp_malloc` và đối chiếu bộ số thật `p12_20261220_194322/` + `extra_20261221_002631/` -> tag **`v1.1.0`**.
