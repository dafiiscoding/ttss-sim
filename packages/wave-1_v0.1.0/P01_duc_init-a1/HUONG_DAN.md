# P01 — Wave 1 (`v0.1.0`) · Đức (`20237312`)
**Nhiệm vụ:** Khởi tạo khung repo, chốt 4 hợp đồng kỹ thuật, `scripts/build.sh` (bản A1) và toàn bộ bài A1 (`seq` + `OpenMP`).

## 1. Điều kiện trước khi làm
- Bắt đầu từ repo trống (hoặc `main` mới `git init`).

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/init-a1-duc
```

## 3. Điểm kỹ thuật & Phản biện AI cần nắm trước khi commit
- **Prompt bàn kế hoạch với AI:** Hỏi cách sinh dữ liệu `N = 10^7..10^8` và kiểm sai số A1.
- **Đề xuất AI bị bác bỏ:** Ghi vector ra file `.txt` (gây `t_init` khổng lồ với 1.6 GB I/O), dùng `float`, so `|a - b| < 1e-6` (sai khi tổng gần 0).
- **Chốt kỹ thuật:** Sinh trực tiếp trong RAM bằng `std::mt19937(seed)`, dùng `double` toàn bộ, kiểm sai số bằng ngưỡng hỗn hợp `|a - b| <= atol + rtol * |a|`, tắt `omp_set_dynamic(0)` và kiểm chứng runtime cấp đủ số thread.
- `scripts/build.sh` bản Wave 1 **chỉ biên dịch `build/a1` và `build/test_a1`** (chưa có `a2` để tránh vỡ build).

## 4. Lệnh kiểm chứng bắt buộc (trong WSL2 / Linux)
```bash
bash -n scripts/build.sh
bash scripts/build.sh
./build/test_a1
./build/a1 10000 4 42 omp
python3 tests/test_a1_cli.py
```

## 5. Commit gợi ý (khuyên tách 2 commit gọn trên nhánh)
```bash
git add .gitignore README.md PLAN.md ARCHITECTURE.md TEAM_ROLES.md PROJECT_ROADMAP.md DEVELOPMENT_LOG.md AI_USAGE.md CONTRIBUTIONS.md CHANGELOG.md TEST_REPORT.md SIMULATION.md scripts/build.sh
git commit -m "chore(init): dung khung repo, chot hop dong PCAM va build.sh cho A1"

git add src/a1_dotproduct/ tests/test_a1.cpp tests/test_a1_cli.py
git commit -m "feat(a1): cai dat tich vo huong double seq+omp va bo test A1"
```

## 6. Review chéo
- **An (`20237288`)** review `src/a1_dotproduct/*` và `ARCHITECTURE.md` (xác nhận ngưỡng sai số và hợp đồng CLI) trước khi merge vào `main`.
