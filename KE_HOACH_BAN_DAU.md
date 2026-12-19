# KẾ HOẠCH KHỞI TẠO & HÀNH TRÌNH BÀN LUẬN BAN ĐẦU — BTL TÍNH TOÁN SONG SONG (MI4364)

> **Mô phỏng:** phần phân công và các đoạn bàn luận gắn với từng thành viên dưới đây là kịch bản dựng sẵn, **không phải biên bản việc họ đã làm**.

- **Học phần:** Tính toán song song (`MI4364`, học kỳ `2026.1`)
- **Đề tài:**
  - **A1 (bài chung):** Tích vô hướng hai vector `double` (`seq` vs `OpenMP reduction`).
  - **A2 (chủ đề 10):** Tấn công từ điển dò 1 giá trị hash (`SHA-1` / `MD5`) bằng wordlist tổng hợp (*chỉ phục vụ mục đích học thuật*).
- **Thành viên nhóm:**
  - **Nguyễn Đăng Đức** (`20237312`) — Nhóm trưởng
  - **Võ Hoàng An** (`20237288`) — Thành viên
  - **Đoàn Danh Long** (`20237354`) — Thành viên

---

## 1. Bối cảnh tiếp nhận đề bài & Thống nhất phạm vi ban đầu

Sau khi đọc đề bài `MI4364` (yêu cầu làm bài chung A1 + 1 chủ đề tự chọn A2, đo benchmark >= 3 kích thước, >= 5 lượt/cấu hình, báo cáo median + min–max, tách pha `t_init` / `t_io` / `t_compute` / `t_total`, công khai `AI_USAGE.md` và `CONTRIBUTIONS.md`), nhóm họp phiên đầu để chốt 3 câu hỏi gốc:

1. **Chọn chủ đề A2 nào?**
   - *Phương án cân nhắc:* Chủ đề 10 (Dictionary Attack trên hash SHA-1/MD5) vs bài nén/xử lý ảnh.
   - *Lý do chọn Chủ đề 10:* Bài toán rõ ràng về chia việc song song (`embarrassingly parallel`), nhưng lại có điểm thú vị về mặt thực nghiệm: **hiệu ứng dừng sớm (early-exit)** làm thay đổi khối lượng công việc giữa `seq` và `omp`, dễ gây hiểu nhầm thành *super-linear speedup* nếu không thiết kế thực nghiệm chặt chẽ.
2. **Môi trường phát triển chung cho cả 3 máy:**
   - *Vấn đề:* Thành viên dùng Windows/WSL khác nhau dễ lệch compiler hoặc lỗi thư viện liên kết.
   - *Chốt:* Dùng chuẩn Linux/WSL2 (`g++ -std=c++17 -O3 -fopenmp -Wall -Wextra`, không `-march=native`) và Python 3 cho sinh dữ liệu, benchmark, kiểm thử. Đặt repo làm việc trong `~/` Linux khi đo để tránh nút thắt I/O qua `/mnt/c/`.
3. **Ngôn ngữ & phạm vi đầu ra:**
   - Lõi tính toán C++17 + OpenMP; script tự động Python (`stdlib` là chính, `matplotlib` cho vẽ biểu đồ).

---

## 2. Hành trình bàn luận kỹ thuật (Đề xuất → Phản biện → Chốt phương án)

Trong giai đoạn phân tích trước khi viết code, nhóm sử dụng AI ở mức **gợi ý phương án**, sau đó tự phản biện và bác bỏ các phương án có rủi ro kỹ thuật:

| # | Vấn đề kỹ thuật | Phương án ban đầu / AI gợi ý | Phản biện của nhóm (vì sao bác bỏ?) | Phương án chốt cuối cùng |
|---|---|---|---|---|
| 1 | **Sinh dữ liệu cho A1 (`N` lớn tới `10^7–10^8`)** | Ghi 2 vector ra file `.txt` rồi đọc vào khi chạy | `10^8` phần tử `double` tốn ~1.6 GB -> I/O chiếm hết `t_init`, tràn ổ và làm sai lệch đo lường | **Sinh trực tiếp trong RAM** bằng `std::mt19937` với seed truyền từ CLI |
| 2 | **Kiểu dữ liệu & kiểm sai số A1** | Dùng `float` và so `\|a - b\| < 1e-6` | `float` tích lũy sai số khi cộng `N` lớn; ngưỡng tương đối vỡ khi tổng gần `0` | Dùng **`double` toàn bộ**, kiểm sai số bằng **ngưỡng hỗn hợp** `\|a - b\| <= atol + rtol * \|a\|` (kèm unit test tổng bằng 0) |
| 3 | **Thư viện băm SHA-1/MD5 cho A2** | Link thư viện hệ thống OpenSSL (`-lcrypto`) | Dễ lỗi cài đặt/link `libssl-dev` lệch phiên bản giữa 3 máy | Nhúng thư viện **header-only giấy phép MIT** (`Cra3z/hashlib 1.1.2`, kèm `LICENSE` & `SOURCE.md`), build chỉ cần `g++ -O3 -fopenmp` |
| 4 | **Cơ chế dừng sớm trong `omp for` của A2** | Dùng `#pragma omp cancel for` | `omp cancel` **bị tắt mặc định** nếu thiếu biến môi trường `OMP_CANCELLATION=true` | Dùng **`std::atomic<bool> found`** để các vòng sau bỏ qua bước băm + `#pragma omp critical(a2_result)` khi ghi kết quả; ghi rõ không gọi đây là dừng hẳn vòng `omp for` |
| 5 | **Tránh hiểu nhầm Speedup ở A2** | Chỉ đo ca tìm thấy ở đầu/giữa wordlist | Khi `early-exit=on`, số lần băm khác nhau giữa các lượt và giữa `seq` vs `omp` -> dễ ngộ nhận speedup ảo | Tách rõ: đo ca **`none`** (quét hết, cùng khối lượng việc) để tính Speedup/Efficiency chuẩn; đo ca `first/mid/last` x `early-exit on/off` và ghi cột `items_checked` |
| 6 | **Kiểm soát luồng OpenMP khi đo** | Tin tưởng mặc định `num_threads(p)` | Runtime OpenMP có thể âm thầm cấp ít hơn `p` thread khi `OMP_THREAD_LIMIT` thấp | Tắt `omp_set_dynamic(0)` và **probe số thread thực tế** trước khi đo; thiếu thread -> báo lỗi ngay |
| 7 | **Định dạng giao tiếp giữa C++ và Benchmark Runner** | Đổi stdout `a2` thành CSV | Đổi stdout sẽ phá khả năng đọc nhanh trên CLI và test đơn vị | Giữ `a2` xuất 9 dòng `key=value` sạch; **`run_bench.py` chuẩn hóa** cả A1 & A2 về 1 schema **CSV 23 cột** |

---

## 3. Thiết kế PCAM & Hợp đồng kỹ thuật (khóa trước khi code)

### 3.1. Mô hình PCAM
- **A1 (Tích vô hướng):**
  - *Partitioning:* Chia `N` phần tử thành các đoạn liên tục.
  - *Communication:* Cộng dồn tổng cục bộ qua `reduction(+:sum)`.
  - *Agglomeration & Mapping:* `#pragma omp parallel for reduction(+:sum) num_threads(threads)`.
- **A2 (Dictionary Attack):**
  - *Partitioning:* Chia mảng ứng viên theo lô (`memory` hoặc `stream`).
  - *Communication:* 1 cờ `std::atomic<bool> found` dùng chung + vùng găng `critical(a2_result)`.
  - *Agglomeration & Mapping:* `#pragma omp parallel for schedule(runtime) num_threads(nthreads) reduction(+:batch_checked)` hỗ trợ `static`, `dynamic`, `guided` + `--chunk`.

### 3.2. Hợp đồng CLI & CSV
1. **CLI A1:** `./build/a1 <size> <threads> <seed> <seq|omp>` → stdout CSV: `variant,size,threads,seed,t_init,t_compute,t_total,result`
2. **CLI A2:** `./build/a2 --wordlist <p> --target <hex> [--algo sha1|md5] [--variant seq|omp] [--threads N] [--sched static|dynamic|guided] [--chunk K] [--input-mode stream|memory] [--early-exit on|off] [--timeout S] [--trace <csv>]` → stdout 9 dòng `key=value`: `status`, `checked`, `timed_out`, `scan_complete`, `t_init`, `t_io`, `t_compute`, `t_total`, `result_hex`.
3. **CSV Benchmark 23 cột:** `bench,variant,size,dataset_id,seed,hash,target_hash,target_pos,early_exit,threads,sched,chunk,input_mode,run,status,timed_out,scan_complete,t_init,t_io,t_compute,t_total,items_checked,result_hex`.

---

## 4. Phân công & Lộ trình 4 Wave (`v0.1.0` → `v1.0.0`)

| Thành viên | MSSV | Phạm vi phụ trách chính | Mốc tham gia |
|---|---|---|---|
| **Nguyễn Đăng Đức** | `20237312` | Khung repo, `scripts/build.sh`, toàn bộ **A1** (`src/a1_dotproduct/*`, `test_a1*`), review/merge release, và **Báo cáo LaTeX + Slide (`report/`)** làm độc lập sau `v1.0.0` | Wave 1 (`P01`), Wave 4 (`P09`) |
| **Võ Hoàng An** | `20237288` | Trọn bộ **A2** (`src/vendor/hashlib/*`, `src/a2_dict/main.cpp` từ `seq` → `omp` → vá lỗi biên, `tests/test_a2.py`) | Wave 2 (`P03`), Wave 3 (`P04`), Wave 4 (`P07`) |
| **Đoàn Danh Long** | `20237354` | Trọn bộ **Data, QA & Benchmark** (`gen_data.py`, `run_bench.py`, `plot_bench.py`, `plot_trace.py`, `test_bench*`, test biên QA A2, chạy đo thật & manifest SHA-256) | Wave 1 (`P02`), Wave 3 (`P05`), Wave 4 (`P06`, `P08`) |

### Quy ước Git & Minh bạch
- Nhánh `main` luôn biên dịch sạch và PASS test; mỗi phần việc tạo nhánh riêng (`feat/*`, `fix/*`, `docs/*`), review chéo trước khi merge `--no-ff`.
- Mọi hỗ trợ của AI được ghi nhận theo 3 mức trong `AI_USAGE.md`; không dùng AI tạo số liệu benchmark hay kết quả test giả.
