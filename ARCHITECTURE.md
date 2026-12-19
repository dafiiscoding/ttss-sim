# ARCHITECTURE — Thiết kế PCAM & 4 Hợp đồng kỹ thuật

## 1. Môi trường chuẩn
- WSL2 Ubuntu / Linux, `g++ -std=c++17 -O3 -fopenmp -Wall -Wextra` (không `-march=native`).
- Python 3 cho script sinh dữ liệu, runner benchmark và kiểm thử.

## 2. Thiết kế PCAM
### A1 — Tích vô hướng 2 vector `double`
- **P:** Chia `N` phần tử thành khối liên tục cho từng thread.
- **C:** Reduction cộng dồn tổng cục bộ (`reduction(+:sum)`).
- **A:** Mỗi thread xử lý 1 đoạn liên tục tận dụng cache.
- **M:** `#pragma omp parallel for reduction(+:sum) num_threads(threads)`.
- **Quyết định kỹ thuật:** Sinh vector trực tiếp trong RAM bằng `std::mt19937(seed)` để tránh ghi/đọc file hàng trăm MB làm phình `t_init`. Dùng `double` toàn bộ; kiểm sai số bằng ngưỡng hỗn hợp `|a - b| <= atol + rtol * |a|` (xử lý cả ca tổng gần 0).

### A2 — Tấn công từ điển SHA-1/MD5 học thuật (thiết kế dự kiến Wave 2–3)
- **P:** Chia mảng từ ứng viên theo lô (`memory` hoặc `stream`).
- **C:** Cờ `std::atomic<bool> found` dùng chung; ghi kết quả trong vùng găng đặt tên.
- **M:** `#pragma omp parallel for schedule(runtime)` hỗ trợ `static|dynamic|guided` + `--chunk`.

## 3. Bốn hợp đồng kỹ thuật khóa cứng
1. **Build (`scripts/build.sh`):** Wave 1 biên dịch `build/a1`, `build/test_a1`; Wave 2 trở đi bổ sung `build/a2`.
2. **CLI & stdout A1:** `./build/a1 <size> <threads> <seed> <seq|omp>` → exit `0` (hợp lệ) / `2` (lỗi). Stdout 2 dòng CSV:
   `variant,size,threads,seed,t_init,t_compute,t_total,result`
3. **CLI & stdout A2 (Wave 2+):** `./build/a2 --wordlist <p> --target <hex> [--algo sha1|md5] [--variant seq|omp] [--threads N] [--sched static|dynamic|guided] [--chunk K] [--input-mode stream|memory] [--early-exit on|off] [--timeout S] [--trace <csv>]` → stdout 9 dòng `key=value`: `status`, `checked`, `timed_out`, `scan_complete`, `t_init`, `t_io`, `t_compute`, `t_total`, `result_hex`.
4. **CSV Benchmark 23 cột (Wave 3+):**
   `bench,variant,size,dataset_id,seed,hash,target_hash,target_pos,early_exit,threads,sched,chunk,input_mode,run,status,timed_out,scan_complete,t_init,t_io,t_compute,t_total,items_checked,result_hex`
