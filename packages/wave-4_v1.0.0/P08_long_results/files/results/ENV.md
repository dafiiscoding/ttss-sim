# Môi trường chạy benchmark (ENV.md — điền số đo thật khi chạy P08)

- Ngày đo: *(điền ngày chạy thật)*
- CPU / số CPU logic: *(chạy `lscpu` và ghi rõ)*
- RAM khả dụng: *(chạy `free -h`)*
- OS / Kernel: *(chạy `uname -a`)*
- Compiler: `g++ --version` với cờ `-std=c++17 -O3 -fopenmp -Wall -Wextra` (không `-march=native`).
- Thư viện băm: `Cra3z/hashlib 1.1.2` (MIT, revision `54518dd569e434cc262c31409e35be411e237527`).
- Biến môi trường OpenMP: `OMP_PROC_BIND=true`, `OMP_PLACES=cores`.
- Giới hạn môi trường (cần nêu trung thực): vị trí lưu repo (`~/` Linux hay `/mnt/c/`), trạng thái cache (warm/cold), trạng thái sạc/tải nền.
