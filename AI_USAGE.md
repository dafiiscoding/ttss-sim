# AI_USAGE — Công khai việc sử dụng công cụ AI

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

Mọi hoạt động AI hỗ trợ được phân loại theo 3 mức: (1) Trực tiếp hỗ trợ boilerplate/test mẫu; (2) Chỉ đề xuất kiến trúc/trade-off; (3) Bắt buộc kiểm chứng độc lập bằng build/test thật.

| Wave | Thành viên | Mức độ | Yêu cầu / Gợi ý AI | Phần tiếp nhận / bác bỏ | Cách kiểm chứng |
|---|---|---|---|---|---|
| Wave 1 (`P01`) | Đức | Mức 2 → Mức 1 | Gợi ý thiết kế dữ liệu A1 & boilerplate `main.cpp`/`build.sh` | **Bác bỏ** lưu file `.txt` & `float`; chốt `mt19937`, `double`, kiểm CLI & probe thread | `build.sh`, `./build/test_a1`, `tests/test_a1_cli.py` |
| Wave 1 (`P02`) | Long | Mức 1 | Gợi ý CLI `argparse` cho `scripts/gen_data.py` | Tiếp nhận khung CLI, bổ sung kiểm tra chống ghi đè & xác minh số hash khớp | Sinh thử 4 vị trí x 2 thuật toán = 8/8 ca PASS |
| Wave 2 (`P03`) | An | Mức 2 → Mức 1 | Hỏi lựa chọn thư viện SHA-1/MD5 & khung CLI A2 `seq` | **Bác bỏ** OpenSSL `-lcrypto`; chọn `Cra3z/hashlib 1.1.2` (MIT), bản `seq` đọc lô | `build.sh`, `tests/test_a2.py` (`seq`) |
| Wave 3 (`P04`) | An | Mức 2 → Mức 3 | Hỏi cơ chế dừng sớm OpenMP & cấu trúc `--trace` | **Bác bỏ** `#pragma omp cancel for`; chốt `std::atomic<bool> found` + `critical(a2_result)` | `tests/test_a2.py` (3 scheduler, `seq == omp`, trace, `OMP_THREAD_LIMIT`) |
| Wave 3 (`P05`) | Long | Mức 2 → Mức 1 | Runner 23 cột & script vẽ biểu đồ | **Bác bỏ** đổi stdout `a2` sang CSV; giữ `key=value`, thêm xác minh `target_pos` độc lập | `tests/test_bench.py`, `tests/test_plot_bench.py` |
