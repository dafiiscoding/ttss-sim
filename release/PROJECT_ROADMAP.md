# PROJECT_ROADMAP — Lộ trình 4 Wave (`v0.1.0` → `v1.0.0`)

- **Wave 1 (`v0.1.0`):** Khung repo, khóa 4 hợp đồng kỹ thuật, `build.sh` (A1), trọn bài A1 (`seq` + `omp` + tests) [Đức] và `scripts/gen_data.py` [Long].
- **Wave 2 (`v0.2.0`):** Tích hợp `Cra3z/hashlib 1.1.2` (MIT), cài đặt A2 lõi tuần tự (`seq`, `memory/stream`, `early-exit`), cập nhật `build.sh` (+A2) và `tests/test_a2.py` bản `seq` [An].
- **Wave 3 (`v0.3.0`):** Song song hóa OpenMP A2 (`schedule(runtime)`, `atomic` early-exit, `critical`, `--timeout`, `--trace`) [An] song song với pipeline benchmark & biểu đồ (`run_bench.py`, `plot_bench.py`, `plot_trace.py`, `test_bench*`) [Long].
- **Wave 4 (`v1.0.0`):** QA test biên bắt 4 lỗi thật trên nhánh `fix/a2-edge` [Long] → vá UTF-8 64B, đọc dòng 1 MiB, CR cuối file & timeout [An] → đồng bộ runner & chạy benchmark thật + manifest SHA-256 [Long] → clean build & chốt release `v1.0.0` [Đức].
