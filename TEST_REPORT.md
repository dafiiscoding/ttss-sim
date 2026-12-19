# TEST_REPORT — Báo cáo kiểm thử tổng hợp (`v1.0.1`)

> Chạy trực tiếp trên WSL2 Ubuntu 24.04 (g++ 13.3.0, Python 3.12.3), trên cây nguồn ráp từ 9 gói
> P01→P09 cộng gói vá P10 (thư mục `release/`). Hai đợt đo:
> - **17/12** (bản `v1.0.0`): `results/*.csv`, mỗi cấu hình 5 lượt, runner chạy **lần lượt** (hết seq rồi tới omp).
> - **19/12** (bản `v1.0.1`): `results/2026-12-19/*.csv`, runner đã sửa để chạy **xen kẽ** từng lượt, bộ chính 10 lượt.
>
> Mọi bảng tính bằng `scripts/summarize.py` từ CSV, không gõ tay.

## 1. Các bộ kiểm thử (chạy lại 19/12 sau các bản vá)

| Bộ kiểm thử | Lệnh chạy | Trạng thái | Phạm vi kiểm chứng |
|---|---|---|---|
| Build sạch | `bash scripts/build.sh` | **PASS (0 warning)** | `-std=c++17 -O3 -fopenmp -Wall -Wextra` |
| A1 Unit | `./build/test_a1` | **PASS** | Rỗng, known-answer, tổng gần 0, 1/2/4 threads |
| A1 CLI | `python3 tests/test_a1_cli.py` | **PASS (3/3)** | Chặn hậu tố `100abc`, seed âm, `OMP_THREAD_LIMIT` |
| A2 Full + Edge | `python3 tests/test_a2.py` | **PASS (9/9)** | `seq==omp`, 3 sched, trace, UTF-8 64B, >1 MiB, CR EOF, timeout `nan`, trace có sẵn bị từ chối trước khi quét |
| Runner Bench | `python3 tests/test_bench.py` | **PASS (2/2)** | Smoke A1/A2, cấm ghi đè, từ chối sai nhãn `target_pos` |
| Plot Validator | `python3 tests/test_plot_bench.py` | **PASS (2/2)** | Từ chối lượt lặp và `nan` |
| Summarize self-check | `python3 scripts/summarize.py --self-check` | **PASS** | median/IQR, speedup/efficiency, speedup `t_total`, không gộp 2 lịch, Amdahl bỏ điểm quá số CPU |

## 2. Kết quả đo A1 (tích vô hướng, sinh trong RAM)

Speedup = median(seq t_compute) / median(omp t_compute); efficiency = speedup / threads.
Nguồn 17/12: `results/a1_scaling_real.csv` → `results/a1_summary.md`, `results/a1_scaling.svg`.
Nguồn 19/12: `results/2026-12-19/a1_interleaved_r10.csv` → `repeat_a1_summary.md`, `repeat_a1_scaling.svg`.

| size | sp@4 (17/12) | eff@4 (17/12) | sp@4 (19/12) | eff@4 (19/12) | băng thông @4 (17/12 → 19/12) |
|---|---|---|---|---|---|
| 2.000.000 | 1,94 | 0,49 | 2,29 | 0,57 | 24,6 → 25,5 GB/s |
| 10.000.000 | 1,81 | 0,45 | 2,44 | 0,61 | 20,9 → 27,4 GB/s |
| 40.000.000 | 1,76 | 0,44 | 2,67 | 0,67 | 21,4 → 28,9 GB/s |

Băng thông = 16·N byte (đọc `a[i]`, `b[i]`) / median t_compute. Một luồng cả hai ngày ~11–13 GB/s.

**Nhận xét:** A1 là bài **memory-bound**: hiệu suất 4 luồng chỉ 0,44–0,67 và lên 8/16 luồng thì chậm đi
(mục 5.1). Mỗi phần tử chỉ có 1 phép nhân + 1 phép cộng trên 16 byte, nên 4 luồng chạm trần băng thông
RAM (~21–29 GB/s tùy ngày) chứ không thiếu nhân: phép đo 18/12 cho thấy 4 CPU ảo chạy trên 4 nhân thật
(xem `results/ENV.md`). Con số tuyệt đối **dao động theo ngày** (mục 5.6), kết luận định tính giữ nguyên.

## 3. Kết quả đo A2 (dò từ điển học thuật, ca `none` — quét hết, cùng khối lượng việc)

Nguồn 17/12: `results/a2_none_*.csv` → `results/a2_summary.md`, `results/a2_scaling.svg`.
Nguồn 19/12: `results/2026-12-19/a2_*_interleaved_r10.csv` → `repeat_a2_summary.md`, `repeat_a2_scaling.svg`.

| workload (static,64) | sp@4 (17/12) | eff@4 | sp@4 (19/12) | eff@4 |
|---|---|---|---|---|
| 100k, md5, memory | 3,72 | 0,93 | 3,93 | 0,98 |
| 100k, sha1, memory | 3,34 | 0,84 | 3,90 | 0,97 |
| 100k, sha1, stream | 3,37 | 0,84 | 3,92 | 0,98 |
| 1M, sha1, memory | 3,09 | 0,77 | 3,44 | 0,86 |

**Nhận xét:** A2 là bài **compute-bound** (mỗi từ ~22 byte nhưng tốn ~180–460 ns băm), 4 luồng trên 4 nhân
thật → speedup phần tính 3,1–3,9. Đây là tương phản cố ý với A1: cùng máy, cùng số luồng, bài compute-bound
song song hóa tốt hơn hẳn bài memory-bound.

## 4. Giới hạn trung thực

- Đo trên `/mnt/c` (không phải ext4 native) và trên 4 CPU ảo (WSL báo 2 nhân × 2 luồng; đo 18/12 cho thấy
  chạy trên 4 nhân thật) → số tuyệt đối sẽ khác trên máy khác; phải đo lại nếu đổi máy. Chi tiết: `results/ENV.md`.
- A2 đo với `--sched static --chunk 64` (mặc định của runner), tức khối 64 từ phát vòng tròn,
  không phải một khối liền cho mỗi thread. A1 không ghi `schedule` (mặc định GCC: static khối liền).
- Speedup ở mục 2–3 là của **phần tính** (`t_compute`). Cả chương trình (`t_total`, median, 4 thread)
  nhanh ít hơn nhiều vì phần tuần tự lớn (cột `sp(total)` của `summarize.py`):

  | workload | phần tuần tự / t_total (seq) | sp t_compute (17/12 · 19/12) | sp t_total (17/12 · 19/12) | trần Amdahl 1/s |
  |---|---|---|---|---|
  | A1 2M | sinh dữ liệu 94% | 1,94 · 2,29 | 1,15 · 1,07 | ≈ 1,07 |
  | A1 40M | sinh dữ liệu 93% | 1,76 · 2,67 | 1,05 · 1,09 | ≈ 1,08 |
  | A2 100k sha1 memory | đọc file 53% | 3,34 · 3,90 | 1,38 · 1,46 | ≈ 1,9 |
  | A2 1M sha1 memory | đọc file 55% | 3,09 · 3,44 | 1,38 · 1,40 | ≈ 1,8 |

  Cùng hiện tượng dự án thật đã đo (A1 t_init 93,3%; A2 t_io 51%, 1,392×).
- **A1 2M vượt nhẹ trần ở đợt 17/12 — đã giải thích 19/12:** đợt đó `t_init` bản omp ngắn hơn bản seq ~10%.
  Chạy 20 vòng **xen kẽ** seq/omp(1 luồng), đảo thứ tự mỗi vòng (`results/2026-12-19/a1_2M_tinit_order.csv`):
  seq 0,0394 s, omp 0,0400 s, không chênh. Vậy chênh lệch cũ do **thứ tự chạy** (runner cũ chạy hết seq rồi mới
  tới omp, trạng thái máy trôi giữa chừng), không do chương trình. Giả thuyết cũ "CPU tăng xung sau khối kiểm
  luồng" bị loại. Đã sửa runner sang chạy xen kẽ.
- Nguyên nhân đọc file chậm (~49 MB/s ngày 17/12, ~42 MB/s ngày 19/12) do `/mnt/c` vẫn là **suy luận**, chưa đo đối chứng trên ext4.
- Đợt 17/12: 5 lượt/cấu hình, có cấu hình phân tán cao (A1 40M omp@2 IQR ~18%). Đợt 19/12 tăng lên 10 lượt.
- Manifest SHA-256: đợt 17/12 **không có** (gói P08 yêu cầu nhưng lượt đo đó không tạo). Đợt 19/12 có
  `results/2026-12-19/run_manifest.sha256` (binary, nguồn, script, wordlist), tạo sau khi đo xong; binary dựng 12:25 và không
  dựng lại trong suốt đợt đo. Riêng `run_bench.py` trong manifest là bản đã chạy xen kẽ; các CSV đo trước lúc sửa runner
  (`*_threads_1-16`, `*dynamic64`, `*guided64`, `*_early_on.csv`) dùng bản cũ, chỉ khác thứ tự chạy. Dòng hash binary
  chỉ khớp trên máy có cùng compiler; người khác kiểm dòng nguồn + wordlist.

## 5. Thí nghiệm bổ sung 19/12 (`results/2026-12-19/`, tổng hợp `extra_summary.md`)

Toàn bộ mục này sinh lại được bằng `bash scripts/extra_bench.sh results/<ngày>`. Chiều 19/12 đã chạy lại chính script đó
(`results/2026-12-19b/`, bản trước khi mục 4 của script đổi sang 20 vòng): speedup@4 A2 3,82–3,86 (1M: 3,52), A1 2,35–2,60,
cùng khoảng với buổi sáng.

### 5.1 Nhiều luồng hơn số CPU (oversubscription)

| bài | 4 luồng | 8 luồng | 16 luồng |
|---|---|---|---|
| A1 40M (static mặc định) | 2,69 | 2,34 | 2,35 |
| A2 100k sha1, static,64 | 3,76 | 2,90 | 3,09 |
| A2 100k sha1, dynamic,64 | 3,93 | 3,86 | — |
| A2 100k sha1, guided,64 | 3,99 | 3,51 | — |

Máy có 4 CPU nên 8/16 luồng phải chia lượt nhau. Với `static`, mỗi luồng nhận phần cố định; luồng nào
bị hệ điều hành tạm dừng thì cả vòng phải chờ nó → chậm đi. `dynamic` gần như không mất gì vì luồng bị
dừng chỉ nhận ít khối hơn. Amdahl `f` chỉ tính từ điểm p ≤ 4 (`--max-p 4`).

### 5.2 Ba kiểu lịch (ca `none`, early-exit off, 4 luồng)

| workload | static,64 | dynamic,64 | guided,64 |
|---|---|---|---|
| 100k sha1 memory | 3,76 | 3,93 | 3,99 |
| 1M sha1 memory | 3,44 (bộ xen kẽ) | 3,76 | 3,68 |

Mỗi từ tốn gần như nhau (21 byte → 1 khối băm), nên 3 lịch cho kết quả sát nhau; chênh lệch nằm trong
độ dao động giữa các lượt. Không có bằng chứng lịch nào thắng rõ ở 4 luồng; khác biệt chỉ rõ khi quá số CPU (5.1).

### 5.3 Early-exit on (100k sha1, từ đích ở đầu/giữa/cuối)

| vị trí | lịch | sp@4 | `items_checked` @4 (5 lượt) |
|---|---|---|---|
| first (dòng 0) | static,64 | 0,01 | 9–43 (seq: 1) |
| mid (dòng 49.999) | static,64 | 3,88 | 49.900–50.541 (seq: 50.000) |
| mid (dòng 49.999) | static,25000 (khối liền) | 1,97 | 98.008–100.000 |
| last (dòng 99.999) | static,64 | 3,77 | 99.194–100.000 |

Cùng một wordlist, cùng 4 luồng, chỉ đổi cách chia mà "speedup" đi từ 1,97 lên 3,88. Với khối liền, dòng 49.999
là phần tử **cuối** khối của luồng T1, nên các luồng làm gần hết phần mình mới thấy. Ca `first`: bản song song
chậm hơn hẳn vì chi phí mở luồng lớn hơn việc băm 1 từ. Vì vậy speedup chuẩn chỉ đo ở ca `none` + early-exit off;
ca on chỉ dùng để minh họa. Cột `f` của các ca này trong `extra_summary.md` **không có nghĩa** (vd. 93 ở ca first).

### 5.4 False sharing: `--trace` có và không có `alignas(64)`

1M sha1, 4 luồng, static,64. Bản bỏ `alignas(64)` dựng tạm từ cùng nguồn bằng `sed`. `sizeof(Trace)` = 56 byte khi
không có `alignas` (bản ghi của 2 luồng liền nhau có thể chung 1 dòng cache 64 byte), 64 byte khi có.

| lượt đo | có `alignas(64)` | không `alignas` | không bật trace |
|---|---|---|---|
| sáng 19/12, 7 vòng, thứ tự cố định (`trace_alignas_ab.csv`) | 0,131 s | 0,152 s | — |
| chiều 19/12, 7 vòng (`2026-12-19b/`) | 0,154 s | 0,156 s | — |
| chiều 19/12, 20 vòng, đảo thứ tự mỗi vòng (`trace_alignas_ab_r20.csv`) | 0,158 s (IQR 0,025) | 0,155 s (IQR 0,017) | 0,147 s |

Lượt đầu cho thấy bỏ đệm chậm ~16%, nhưng **không lặp lại được**: hai lượt sau chênh 1–2%, trong khi độ dao động giữa
các vòng (IQR) lớn hơn thế. Ghép cặp theo từng vòng (20 vòng), bản không đệm chậm hơn ở 14/20 vòng, trung vị chậm hơn
~3%. Kết luận: với bài này, false sharing trên bản ghi trace có ảnh hưởng **nhỏ, chưa tách được khỏi nhiễu**. Lý do hợp lý:
mỗi từ tốn ~400 ns để băm, trong khi việc ghi vào bản ghi trace chỉ vài lệnh, nên lúc hai luồng tranh một dòng cache
chiếm phần rất nhỏ thời gian. `alignas(64)` vẫn giữ vì không tốn gì và đúng nguyên tắc; chỉ không được trình bày như
một cải thiện tốc độ đã đo được. Bật trace tốn thêm ~7% so với không bật (đo 20 vòng).

### 5.5 Ghim luồng `OMP_PLACES=cores` so với `threads`

Trên WSL, `cores` tạo 2 chỗ `{0,1},{2,3}` theo nhãn topology của máy ảo (kiểm bằng `OMP_DISPLAY_AFFINITY`):
4 luồng bị ghim theo cặp. Đo 7 lượt xen kẽ (`places_cores_vs_threads.csv`): A2 1M 0,146 s (cores) / 0,152 s
(threads); A1 40M 0,0216 / 0,0221 s → **không khác đáng kể**. Runner giữ `cores`.

### 5.6 Số đo khác ngày

Cùng code, cùng máy, cùng cấu hình, median `t_compute` (17/12 → 19/12):

| workload | 1 luồng | 4 luồng | speedup@4 |
|---|---|---|---|
| A1 40M | 0,0526 → 0,0590 s (+12%) | 0,0300 → 0,0221 s (−26%) | 1,76 → 2,67 |
| A1 2M | 0,0025 → 0,0029 s (+14%) | 0,0013 → 0,0013 s (−3%) | 1,94 → 2,29 |
| A2 100k sha1 | 0,0359 → 0,0450 s (+25%) | 0,0107 → 0,0115 s (+7%) | 3,34 → 3,90 |
| A2 100k md5 | 0,0182 → 0,0222 s (+22%) | 0,0049 → 0,0057 s (+16%) | 3,72 → 3,93 |
| A2 1M sha1 | 0,3554 → 0,4600 s (+29%) | 0,1149 → 0,1338 s (+16%) | 3,09 → 3,44 |

Ngày 19/12 bản **1 luồng chậm đi 12–29%** ở cả hai bài, bản 4 luồng của A2 chỉ chậm 7–16%, còn bản 4 luồng của
A1 40M lại nhanh hơn. Vậy speedup 19/12 cao hơn chủ yếu vì **mốc so sánh (1 luồng) chậm đi**, chỉ riêng A1 40M có
thêm phần băng thông 4 luồng tăng (21 → 29 GB/s). Một cách giải thích phù hợp với số liệu: hôm 17/12 một nhân chạy
một mình được tăng xung cao hơn (turbo một nhân) so với hôm 19/12; tăng xung một nhân làm mốc 1 luồng nhanh và kéo
speedup xuống. Đây là **suy luận**, chưa đo xung nhịp (WSL không đọc được tần số thật của CPU chủ).

Hệ quả: báo cáo nên ghi **khoảng** kèm ngày đo, và khi so speedup giữa hai lần đo phải xem cả hai vế của phép chia.
Kết luận định tính (A1 memory-bound, A2 compute-bound, cả chương trình chỉ nhanh 1,05–1,5×) đúng ở cả hai đợt.

## 6. Còn để ngỏ

- Đo trên Linux native (ext4, không qua máy ảo) để tách phần chậm do `/mnt/c`.
- Tìm nguyên nhân chênh lệch giữa các ngày: đo trên Linux native để đọc được xung nhịp, hoặc ghi kèm chế độ nguồn điện (cắm sạc/pin, Power mode của Windows) mỗi lần đo.

## 7. Giới hạn đã biết của mã (không phải lỗi; ghi để không ai hiểu nhầm)

- **Chế độ `stream` không chồng đọc và tính:** đọc xong một lô (≤50.000 từ / 16 MiB) mới băm; lúc đọc các luồng khác chờ.
  Đọc file vẫn là phần tuần tự lớn nhất (52–55% thời gian bản 1 luồng).
- **`scan_complete=0` khi dừng vì tìm thấy**, kể cả khi đích ở dòng cuối và thực tế đã xét hết: trường này nghĩa là
  "dừng vì hết file", không phải "đã xét hết".
- **`checked` khi bật dừng sớm không cố định** giữa các lần chạy (ca đích ở dòng 0: 9–43 ở 4 luồng), vì phụ thuộc luồng nào chạy trước.
- **Hai từ khác nhau cùng mã băm:** bản `omp` giữ từ vào `critical(a2_result)` trước, không nhất thiết từ đứng trước trong file.
  Không xảy ra với wordlist sinh ra.
- **`--timeout` đọc đồng hồ thêm 3 lần mỗi từ** khi được đặt (1 lúc đọc dòng, 2 lúc băm); benchmark không đặt nên số đo không bị ảnh hưởng.
- **Chế độ `memory` giữ mỗi từ trong một `std::string` riêng** (21 ký tự > 15 ký tự SSO → mỗi từ một lần cấp phát heap).
- **Mặc định khi chạy tay `a2` khác runner** (`stream`, chunk 1, dừng sớm bật so với `memory`, chunk 64, dừng sớm tắt):
  so số chạy tay với bảng này phải ghi rõ cờ.
- **`plot_bench.py`, `plot_trace.py` cần `matplotlib`**; đồ thị trong báo cáo dùng `plot_svg.py` (chỉ thư viện chuẩn).
