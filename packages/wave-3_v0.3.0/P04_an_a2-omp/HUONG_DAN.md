# P04 — Wave 3 (`v0.3.0`) · An (`20237288`)
**Nhiệm vụ:** Nâng cấp `src/a2_dict/main.cpp` (lớp 2) thêm song song hóa OpenMP (`schedule(runtime)`, `atomic` early-exit, `critical(a2_result)`, thread probe, `--timeout`, `--trace`) và mở rộng `tests/test_a2.py`.

## 1. Điều kiện trước khi làm
- Chờ Wave 2 (`v0.2.0`) merge vào `main`: `git switch main && git pull`.
- Có thể làm **song song** với `P05` (Long) về mã nguồn. Lưu ý: cả hai cùng sửa `DEVELOPMENT_LOG.md` và `AI_USAGE.md`, nên `P04` merge trước, `P05` kéo `main` rồi mới nối thêm dòng của mình.

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/a2-omp-an
```

## 3. Điểm kỹ thuật & Bất đồng kỹ thuật #1 (AI vs Nhóm)
- **Prompt hỏi AI:** Cách dừng sớm vòng `#pragma omp parallel for` ngay khi 1 thread tìm thấy hash.
- **Đề xuất AI bị bác bỏ:** Dùng `#pragma omp cancel for`.
- **Lý do bác bỏ:** Thử thực tế cho thấy `omp cancel` **tắt mặc định** nếu môi trường không đặt `OMP_CANCELLATION=true`.
- **Chốt kỹ thuật:** Dùng `std::atomic<bool> found` bỏ qua bước băm ở các vòng lặp còn lại (`continue`/return sớm trong lambda `process`), kết hợp `#pragma omp critical(a2_result)` để ghi `result` an toàn, và ghi rõ đây là *bỏ bước băm*, không gọi là dừng hẳn vòng lặp `omp for`.

## 4. Lệnh kiểm chứng bắt buộc
```bash
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
```

## 5. Commit gợi ý
```bash
git add src/a2_dict/main.cpp tests/test_a2.py DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "feat(a2): song song hoa OpenMP schedule(runtime), atomic early-exit, timeout va trace"
```

## 6. Review chéo
- **Đức (`20237312`)** review ngữ nghĩa `scan_complete`/`timed_out` và đồng bộ `critical(a2_result)` -> merge `P04` vào `main` trước khi Long hoàn tất test cuối cho `P05`.
