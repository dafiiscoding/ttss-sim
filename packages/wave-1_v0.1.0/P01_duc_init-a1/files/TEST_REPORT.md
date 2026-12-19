# TEST_REPORT — Báo cáo kiểm thử theo phiên bản

> Chỉ ghi nhận kết quả từ các lệnh chạy thật.

## Wave 1 (`v0.1.0`) — P01 (A1)
| Bộ test | Lệnh chạy | Trạng thái | Ghi chú |
|---|---|---|---|
| Build A1 | `bash scripts/build.sh` | *(chạy để xác nhận)* | 0 warning với `-Wall -Wextra` |
| Unit test A1 | `./build/test_a1` | *(chạy để xác nhận)* | Rỗng, 1 phần tử, tổng gần 0, 1/2/4 threads |
| CLI test A1 | `python3 tests/test_a1_cli.py` | *(chạy để xác nhận)* | Chặn hậu tố `100abc`, seed âm, variant sai |
