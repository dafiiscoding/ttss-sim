# Môi trường chạy benchmark (ENV.md)

> Số dưới đây lấy trực tiếp từ `lscpu` / `free -h` / `uname -r` / `g++ --version`
> trên máy đo ngày **2026-12-17**. Mọi CSV trong `results/` (17/12) và `results/2026-12-19/` (19/12)
> sinh từ cùng máy, cùng môi trường này.
> Từ 20/12/2026 WSL2 được cấp 12 CPU; đợt đo nhanh 20/12 (`/mnt/c`) có môi trường riêng ở `results/2026-12-20-12cpu/ENV.md`.
> Bộ đo chuẩn mới nhất 20–21/12/2026 (12 CPU, ổ `ext4`, 20 lượt/cấu hình, A2 trước A1) ở `results/p12_20261220_194322/ENV.md`.
> Đợt đo bổ sung kiểm giả thuyết (`io`, `malloc`, `ht`, `hw`, `skew`, 20 lượt xen kẽ, `ext4`) ở `results/extra_20261221_002631/ENV.md`.

## Cấu hình phần cứng / phần mềm

| Mục | Giá trị |
|---|---|
| Ngày đo | 2026-12-17 (`v1.0.0`, 4 CPU `/mnt/c`), 2026-12-19 (`v1.0.1`, 4 CPU `/mnt/c`), 2026-12-20 (`2026-12-20-12cpu`, 12 CPU `/mnt/c`), **2026-12-20–21 (`p12_20261220_194322` & `extra_20261221_002631`, 12 CPU `ext4`, `v1.1.0`)** |
| CPU (host) | Intel Core i7-10750H @ 2.60 GHz — **6 nhân vật lý / 12 luồng** |
| **CPU mà WSL2 báo** | **4 CPU logic**; lscpu báo 2 nhân × 2 luồng/nhân (Thread(s) per core=2, Core(s) per socket=2, Socket=1) — chỉ là nhãn máy ảo; phép đo 18/12 cho thấy 4 CPU ảo chạy trên 4 nhân thật riêng (xem dưới) |
| `nproc` / affinity | 4 / 4 |
| RAM khả dụng (trong WSL) | 5.8 GiB tổng, ~5.3 GiB available |
| OS / Kernel | Ubuntu 24.04 trên WSL2, kernel `6.6.87.2-microsoft-standard-WSL2` |
| Compiler | `g++ (Ubuntu 13.3.0)`, cờ `-std=c++17 -O3 -fopenmp -Wall -Wextra` (không `-march=native`) |
| Python | 3.12.3 |
| Thư viện băm | `Cra3z/hashlib 1.1.2` (MIT, revision `54518dd569e434cc262c31409e35be411e237527`) |
| Biến OpenMP khuyến nghị | `OMP_PROC_BIND=true`, `OMP_PLACES=cores` |
| Vị trí repo khi đo | `/mnt/c/...` (ổ Windows qua 9p) — I/O chậm hơn ext4 native; đo `t_compute` tách riêng `t_io` để giảm ảnh hưởng |

## Nhân vật lý vs luồng logic — vì sao phải nói rõ

Đề bài yêu cầu ghi **số nhân thật**, không chỉ số CPU logic, vì đồ thị speedup
chỉ hiểu đúng khi biết trần lý thuyết là bao nhiêu:

- WSL2 thấy **4 CPU logic** và lscpu báo cấu trúc **2 nhân × 2 luồng** (CPU 0–1, 2–3 là cặp
  "cùng nhân"). Đó là cấu trúc máy ảo (Hyper-V) trình bày. **Đã kiểm 18/12:** chạy cùng lúc
  hai tiến trình số học ép kín cổng FP, ghim bằng `taskset`. Cặp "cùng nhân" (0+1, 2+3) mất
  0,84–1,04 s, ngang cặp "khác nhân" (0+2, 0,85–1,01 s); chạy một mình 0,79–0,82 s; nếu là
  siêu phân luồng thật thì phải ~1,6 s. → 4 CPU ảo chạy trên **4 nhân thật riêng**.
  Nguồn + bảng số: `.ai/evidence/topo_probe.c`, `.ai/evidence/topo_probe.md` (ở gốc sim).
  Giới hạn: đo khác ngày với benchmark (17/12); Windows có thể xếp khác giữa hai lần.
- **A1 (memory-bound):** các luồng tranh cùng đường băng bộ nhớ → speedup phần tính ở 4 thread
  **1,76–2,67** tùy ngày đo (17/12 so với 19/12), efficiency 0,44–0,67; lên 8/16 thread thì chậm đi.
  Đây là trần băng thông (~21–29 GB/s), không phải thiếu nhân.
- **A2 (compute-bound):** băm SHA-1/MD5 là phép số học nặng → speedup phần tính **3,1–3,9**
  ở 4 thread, efficiency 0,77–0,98 — khớp với 4 nhân thật.
- Cả chương trình (`t_total`) nhanh ít hơn nhiều: A1 ~1,05–1,15× (sinh dữ liệu 93% thời gian),
  A2 ~1,4–1,5× (đọc file 53–55%). Xem `TEST_REPORT.md` mục 4–5.
- Số tuyệt đối dao động giữa các ngày đo trên cùng máy (`TEST_REPORT.md` mục 5.6: 19/12 bản 1 luồng chậm hơn 17/12 tới 29%): luôn ghi ngày đo kèm số, và ghi chế độ nguồn điện khi đo.

Khi báo cáo: nêu rõ "4 CPU logic; WSL báo 2 nhân × 2 luồng nhưng đo cho thấy chạy trên 4 nhân thật",
kèm cách đã kiểm, để người đọc biết trần lý tưởng ở 4 thread là 4. Nếu sau này đo trên máy Linux native 6 nhân/12 luồng, trần sẽ khác —
phải đo lại và cập nhật bảng/hình.

## `default_threads()` và oversubscription

`run_bench.py::default_threads()` lấy danh sách thread là các lũy thừa của 2 không vượt số CPU
trong `os.sched_getaffinity(0)` (ở đây 4 → `1,2,4`). Muốn đo quá số CPU phải ghi tay `--threads 1,2,4,8,16`;
kết quả đợt 19/12 ở `TEST_REPORT.md` mục 5.1.

**`OMP_PLACES=cores` trên WSL** (kiểm 19/12 bằng `OMP_DISPLAY_AFFINITY=true`): libgomp đọc nhãn
"2 nhân × 2 luồng" nên tạo **2 chỗ** `{0,1}` và `{2,3}`; với `OMP_PROC_BIND=true` và 4 thread, mỗi chỗ
nhận 2 thread. Vì 4 CPU ảo thực chất là 4 nhân riêng (mục trên), cách ghim này không gây hại: đo xen kẽ
7 lượt so với `OMP_PLACES=threads` (4 chỗ, mỗi thread một CPU) không khác đáng kể (A2 1M 0,146/0,152 s;
A1 40M 0,0216/0,0221 s; `results/2026-12-19/places_cores_vs_threads.csv`).
