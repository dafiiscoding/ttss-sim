# AI_USAGE — Công khai việc sử dụng công cụ AI

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

Mọi hoạt động AI hỗ trợ được phân loại theo 3 mức: (1) Trực tiếp hỗ trợ boilerplate/test mẫu; (2) Chỉ đề xuất kiến trúc/trade-off; (3) Bắt buộc kiểm chứng độc lập bằng build/test thật.

| Wave | Thành viên | Mức độ | Yêu cầu / Gợi ý AI | Phần tiếp nhận / bác bỏ | Cách kiểm chứng |
|---|---|---|---|---|---|
| Wave 1 (`P01`) | Đức | Mức 2 → Mức 1 | Gợi ý thiết kế dữ liệu A1 & boilerplate `main.cpp`/`build.sh` | **Bác bỏ** lưu file `.txt` & `float`; tiếp nhận khung `mt19937` + `omp reduction`, bổ sung kiểm tra chặt CLI & probe thread | `bash scripts/build.sh` (0 warning), `./build/test_a1`, `python3 tests/test_a1_cli.py` |
