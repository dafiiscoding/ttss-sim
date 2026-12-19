# DEVELOPMENT_LOG — Nhật ký trao đổi, review & quyết định kỹ thuật

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

> Lưu ý: Nhật ký này ghi lại các mốc quyết định kỹ thuật, bất đồng và review chéo theo từng Wave (xem `SIMULATION.md`).

## Wave 1 (`v0.1.0`) — P01 (Đức)
- **Bàn kế hoạch với AI & bác bỏ đề xuất:**
  - AI gợi ý lưu 2 vector `N = 10^8` ra file `.txt`, dùng `float` và so sai số `|a - b| < 1e-6`.
  - Nhóm bác bỏ vì ghi file 1.6 GB làm phình `t_init`, `float` sai số tích lũy, còn ngưỡng tuyệt đối/tương đối đơn lẻ vỡ khi tổng gần 0.
  - **Chốt:** Sinh vector trong RAM bằng `std::mt19937(seed)`, dùng `double`, kiểm sai số bằng ngưỡng hỗn hợp `atol + rtol * |a|`, và kiểm tra `omp_set_dynamic(0)` + probe số thread trước khi đo.
- **Review chéo (An review P01):** Xác nhận `dot.hpp` sạch, `test_a1.cpp` có ca tổng bằng 0 và `test_a1_cli.py` chặn được hậu tố lạ như `100abc`.
