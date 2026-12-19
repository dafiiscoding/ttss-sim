# TEST_REPORT — Báo cáo kiểm thử tổng hợp (`v1.0.0`)

> Lưu ý: Chỉ điền PASS/FAIL và số đo sau khi tự chạy trực tiếp trên môi trường WSL2/Linux.

## Tổng hợp các bộ kiểm thử
| Bộ kiểm thử | Lệnh chạy | Trạng thái (`v1.0.0`) | Phạm vi kiểm chứng |
|---|---|---|---|
| Build sạch | `rm -rf build && bash scripts/build.sh` | *(điền sau khi chạy)* | 0 warning với `-std=c++17 -O3 -fopenmp -Wall -Wextra` |
| A1 Unit | `./build/test_a1` | *(điền sau khi chạy)* | Rỗng, known-answer, tổng gần 0, 1/2/4 threads |
| A1 CLI | `python3 tests/test_a1_cli.py` | *(điền sau khi chạy)* | Chặn hậu tố `100abc`, seed âm, `OMP_THREAD_LIMIT` |
| A2 Full + Edge | `python3 tests/test_a2.py` | *(điền sau khi chạy)* | `seq==omp`, 3 sched, trace, UTF-8 64B (17 độ dài), >1 MiB, CR EOF, timeout `nan` |
| Runner Bench | `python3 tests/test_bench.py` | *(điền sau khi chạy)* | Smoke A1/A2, cấm ghi đè, từ chối sai nhãn `target_pos` |
| Plot Validator | `python3 tests/test_plot_bench.py` | *(điền sau khi chạy)* | Từ chối lượt lặp và `nan` |
| SHA-256 Manifest | `sha256sum -c results/run_manifest.sha256` | *(điền từ máy đo P08)* | 0 lệch source, binary, scripts & wordlist (binary/wordlist nằm trong `.gitignore`) |
