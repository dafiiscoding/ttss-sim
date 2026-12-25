# TEAM_ROLES — Phân công nhóm (MI4364)

> **Mô phỏng:** các dòng gán việc, review hay trao đổi cho từng thành viên trong file này là kịch bản dựng sẵn (xem `SIMULATION.md`), **không phải ghi chép việc họ đã làm**. Khi diễn tập, chỉ giữ dòng nào người đó đã làm thật và sửa cho đúng.

| Thành viên | MSSV | Vai trò | Phạm vi `src/` & `scripts/` | Phần ngoài `src/` |
|---|---|---|---|---|
| Nguyễn Đăng Đức | 20237312 | Nhóm trưởng / A1 & Release | Khung repo, `scripts/build.sh`, `src/a1_dotproduct/*`, `tests/test_a1*`, merge/tag release | Báo cáo LaTeX & Slide Beamer (`report/`, làm độc lập sau `v1.0.0`) |
| Võ Hoàng An | 20237288 | Core A2 & OpenMP | `src/vendor/hashlib/*`, `src/a2_dict/main.cpp` (`seq` → `omp` → fix biên), `tests/test_a2.py` | Phần phương pháp A2/OpenMP cho báo cáo |
| Đoàn Danh Long | 20237354 | Data, QA & Benchmark | `scripts/gen_data.py`, `scripts/run_bench.py`, `scripts/plot_*.py`, `tests/test_bench*`, QA biên A2, `results/` | Bảng số liệu & biểu đồ cho báo cáo |

## Quy tắc phối hợp
- Mỗi thành viên chỉ sửa file trong phạm vi được giao; khi chạm file của người khác (như Long thêm test biên vào `tests/test_a2.py` ở Wave 4) phải trao đổi rõ và mở PR review chéo.
- Không push thẳng lên `main`; mọi thay đổi đi qua nhánh riêng và merge `--no-ff`.


