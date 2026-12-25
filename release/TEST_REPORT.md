# TEST_REPORT — Báo cáo kiểm thử tổng hợp (`v1.1.0`)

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

### 5.7 Đo 20/12 khi WSL được cấp 12 CPU (`results/2026-12-20-12cpu/`)

Cùng máy, cùng mã và cùng `run_bench.py`; 10 lượt xen kẽ, `static,64`, `OMP_PROC_BIND=true`, `OMP_PLACES=cores`.
Speedup phần tính (`t_compute`, trung vị) so với bản tuần tự đo trong cùng đợt:

| Bài, cỡ | p=2 | p=4 | p=8 | p=12 | p=16 (quá số CPU) |
|---|---|---|---|---|---|
| A1, N=10^7 | 1,75 | 2,04 | 2,09 | 2,19 | 1,97 |
| A1, N=4·10^7 | 1,77 | 2,02 | 2,20 | 2,19 | 2,17 |
| A2, 100k từ | 1,98 | 3,81 | 5,68 | 3,73 | 5,55 |
| A2, 1M từ | 1,84 | 3,23 | 5,59 | 6,93 | 6,32 |

- A1 gần như đứng yên từ 4 luồng: phù hợp với giới hạn băng thông bộ nhớ.
- A2 1M còn tăng đến 12 luồng (`t_total` chỉ 1,60×). Máy có 6 nhân vật lý nên phần vượt 6× nhiều khả năng nhờ siêu phân luồng (chưa đo riêng).
- A2 100k ở 12 luồng có hai cụm thời gian (khoảng 4–5 ms và 9–11 ms trong 10 lượt), trung vị 3,73× không đại diện; chưa rõ nguyên nhân.
- Không so trực tiếp với bảng 17/12 và 19/12: khi đó WSL chỉ có 4 CPU.

### 5.8 Bộ đo chuẩn mới nhất trên `ext4`, `p = 1..12` (`results/p12_20261220_194322/`)

15 tệp CSV (**5.200 lượt chạy**), WSL2 Ubuntu 24.04 cấp **12 CPU logic** (Intel Core i7-10750H, 6 nhân / 12 luồng),
mã và dữ liệu trên ổ **`ext4`** của WSL (`/home/doand/btl-ttss-bench`), `OMP_PROC_BIND=true`, `OMP_PLACES=cores`,
máy cắm sạc, 20 lượt/cấu hình, A2 đo trước A1 (20–21/12/2026).

> **Minh bạch nguồn gốc (provenance):** hai thư mục `p12_20261220_194322/` và `extra_20261221_002631/`
> được đo trực tiếp trên cây nguồn `btl-ttss` ngày 20–21/12 (trước 2 bản vá `P10` chỉ chạm `--trace`:
> `alignas(64)` và fail-fast `--trace`, không ảnh hưởng các lượt benchmark không bật `--trace`).
> `manifest.sha256` bên trong được giữ nguyên byte gốc lúc đo (`extra_20261221_002631/manifest.sha256` kiểm 6/6 OK).

**A1 — tốc độ phần tính (ms, trung vị) và speedup:**

| cỡ $N$ | seq (ms) | $S_4$ | $S_6$ | $S_8$ | $S_{12}$ | Ghi chú |
|---|---:|---:|---:|---:|---:|---|
| $10^3$ | 0,001 | — | 0,38 | — | 0,28 | quá nhỏ, overhead lấn át |
| $10^4$ | 0,010 | — | 1,73 | — | 1,56 | có lợi ít (đỉnh 1,92 tại $p=3$) |
| $10^5$ | 0,094 | — | 0,63 | — | 0,55 | ngoại lệ: luồng ngủ; đối chứng `OMP_WAIT_POLICY=active` cho $S_6=5,06$ (`wait_policy.txt`) |
| $10^6$ | 1,179 | 2,19 | 1,99 | 1,96 | 1,94 | đỉnh 2,30 tại $p=3$ |
| $10^7$ | 10,604 | 2,00 | 2,14 | 2,11 | 2,03 | bão hòa băng thông |
| $10^8$ | 106,335 | 2,12 | 2,15 | 2,24 | 2,14 | băng thông ~15 → ~32 GB/s rồi phẳng |

**A2 quét hết (`position=none`, `static`, `chunk=1`) — trung vị phần băm và speedup:**

| cỡ từ điển | seq (ms) | $S_4$ | $S_6$ | $S_{12}$ | Ghi chú |
|---|---:|---:|---:|---:|---|
| 100 | 0,032 | — | 2,94 | 3,75 | vài chục $\mu$s vẫn có lợi rõ |
| 1.000 | 0,315 | — | 3,77 | 6,74 | |
| 10.000 | 3,210 | 3,14 | 3,97 | 5,47 | đỉnh 5,76 tại $p=10$ |
| 100.000 | 32,066 | 3,83 | 5,40 | 3,76 | $p=11$ đạt 7,04; $p=12$ tụt do 14/20 lượt chậm gấp đôi |
| 1.000.000 | 297,820 | 3,52 | 4,09 | 6,56 | cả chương trình (`t_total`): $S_{12}=2,59$ |

**So 3 lịch (100k từ, `none`, `chunk=1`, dùng chung mốc tuần tự 32,1 ms của cấu hình `static`):**
- Đến $p=6$: ba lịch sát nhau (`static` 5,40, `dynamic` 5,01, `guided` 5,73).
- Ở $p=12$: `guided` **8,23**, `dynamic` **7,33**, `static` **3,76** (do luồng vào muộn khiến `static` phải chờ).

**Vị trí đích và `early-exit` (100k từ, `static,1`, 12 luồng):**
- `first/on`: seq 0,001 ms (1 hash) vs 12T 0,364 ms (1.038 hash) → tỷ số **0,004×** (khác việc).
- `mid/on`: seq 15,406 ms (50.001 hash) vs 12T 2,265 ms (50.536 hash) → **6,80×** (khác việc).
- `none/off`: seq 32,066 ms vs 12T 8,531 ms (cùng 100.000 hash) → **3,76×**.

**Phân rã pha và Định luật Amdahl (bộ `ext4` 12 CPU):**
- **A1 ($N=10^8$):** `t_init` 1.454,4 ms / `t_total` 1.563,7 ms ($s \approx 93,2\%$, trần $1/s \approx 1,07$); $S_{12}$ cả chương trình **1,06×**.
- **A2 (1M từ):** `t_io` tăng từ 69,6 ms (seq) lên 78,9 ms ($p=2$) và **82,5 ms** ($p=12$); phần tính 297,8 → 45,4 ms (**6,56×**); `t_total` 378,4 → 145,9 ms (**2,59×**, thấp hơn mức 3,00× nếu `t_io` giữ nguyên 69,6 ms).

**Lượt chậm ở số luồng cao & TSan (`check.txt`, `slow_runs.csv`):**
- A2 100k `static,1`, 40 lượt xen kẽ kèm `--trace`: ở $p=12$ có **9–16/40 lượt chậm** (t = 9,0–9,9 ms so với 4,4–4,6 ms) đi kèm lệch giờ vào 4,0–5,7 ms (mọi cách ghim và `passive` đều không mất hẳn). Ở $p=6$: 15/40 lượt chậm nhưng lệch giờ vào chỉ 0,06 ms.
- TSan (Clang 18 + Archer), $p=8$ và $12$: **50/50 lượt exit 0, 0 báo cáo**; đối chứng race cố ý (`s+=i`, 12 luồng) bắt **1 báo cáo**.

### 5.9 Đợt đo bổ sung kiểm giả thuyết (`results/extra_20261221_002631/`)

Cùng máy, 20 lượt xen kẽ trên `ext4` (chạy bằng `scripts/bench_extra.py` và `scripts/exp_malloc.cpp`; trạng thái máy khác bộ `p12_20261220_194322` nên chỉ so sánh trong cùng đợt):
- **`io` & `malloc`:** thời gian đọc 1M từ tăng thêm **~10 ms (+12%)** ngay khi tiến trình có luồng thứ hai, rồi phẳng tới $p=12$. Chương trình nhỏ không OpenMP (`exp_malloc.cpp`) cũng chậm thêm **7,7 ms** khi có một luồng ngủ và **9,1 ms** khi luồng đó đã `join()`. Đã bác bỏ giả thuyết spin-wait (`OMP_WAIT_POLICY=passive` cho 92 ms, ngang mặc định) và ghim luồng (không ghim 91 ms; seq ghim CPU 0 là 82 ms). Cơ chế glibc `malloc` chuyển sang đa luồng là **suy luận** (chưa đo bằng profiler).
- **`ht` (giả thuyết chung nhân vật lý):** 2 luồng trên CPU 0,1 (WSL báo chung nhân) chạy **171 ms**, trên CPU 0,2 chạy **172 ms** → **không ủng hộ** giả thuyết "hai luồng chung nhân nên chậm".
- **`hw` (trần phần cứng/máy ảo):** 6 tiến trình tuần tự độc lập chạy cùng lúc đạt **~4,6×**, 12 tiến trình đạt **~6,5×** — gần bằng speedup OpenMP, cho thấy phần hao hụt nằm ở máy/máy ảo (tần số, SMT, nhiệt là suy luận).
- **`skew` (tải lệch tổng hợp, 10% từ dài 1.000 byte):** khi từ nặng dồn ở đầu, `guided` cho kết quả ngang `static` chia khối (mật khẩu thật thường ≤55 byte nên tải thực tế đều).

## 6. Còn để ngỏ

- Đo trên Linux native (ext4, không qua máy ảo) để tách phần chậm do `/mnt/c`.
- Tìm nguyên nhân chênh lệch giữa các ngày: đo trên Linux native để đọc được xung nhịp, hoặc ghi kèm chế độ nguồn điện (cắm sạc/pin, Power mode của Windows) mỗi lần đo.
- Tìm nguyên nhân hai cụm thời gian của A2 100k ở 12 luồng (mục 5.7): lặp lại nhiều lượt, ghi `--trace` để xem luồng nào đến chậm.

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
