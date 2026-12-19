# P05 — Wave 3 (`v0.3.0`) · Long (`20237354`)
**Nhiệm vụ:** Xây dựng trọn bộ runner benchmark 23 cột (`scripts/run_bench.py`), vẽ biểu đồ (`plot_bench.py`, `plot_trace.py`) và kiểm thử runner (`tests/test_bench.py`, `tests/test_plot_bench.py`).

## 1. Điều kiện trước khi làm
- Bắt đầu song song với `P04` từ tag `v0.2.0` (`git switch main && git pull`).
- Trước khi mở PR cuối, kéo `main` sau khi `P04` (An) merge để chạy full `test_bench.py` với A2 OpenMP.
- **Lưu ý:** Khi còn ở `v0.2.0` (chưa có `P04`), `test_a2_verify_target_pos_rejects_wrong_label` **sẽ FAIL** vì `a2` bản `seq` chưa nhận `--threads`/`--sched`/`--chunk` và `--variant omp`. Đây là FAIL do phụ thuộc, không phải lỗi runner; chỉ cần `test_a1_smoke_and_no_overwrite` PASS trong lúc chờ.

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/bench-long
```

## 3. Điểm kỹ thuật & Bất đồng kỹ thuật #2
- **Tranh luận:** Đề xuất đổi stdout của `a2` từ `key=value` sang CSV để runner đỡ parse; đề xuất tính speedup chung cho mọi vị trí đích.
- **Chốt (Đức + Long):** Giữ nguyên `key=value` ở `a2` (không phá `test_a2.py`, dễ đọc khi chạy tay), việc chuẩn hóa về 23 cột CSV đặt ở `run_bench.py`. Chỉ gọi là *speedup song song thuần* ở ca cùng khối lượng việc (`none` / `early-exit off`); ca `early-exit on` luôn đi kèm `items_checked`.
- Runner tự băm độc lập xác minh nhãn `target_pos`, cấm ghi đè CSV đã tồn tại, yêu cầu `runs >= 5`, và mặc định danh sách thread theo `os.sched_getaffinity(0)`.

## 4. Lệnh kiểm chứng bắt buộc
```bash
# Trong lúc chờ P04: chỉ chạy phần A1
python3 tests/test_bench.py TestBenchRunner.test_a1_smoke_and_no_overwrite
# Sau khi đã kéo main có P04 và build lại (bash scripts/build.sh): chạy đủ
python3 tests/test_bench.py
python3 tests/test_plot_bench.py   # nếu có matplotlib; không có thì kiểm py_compile
```

## 5. Commit gợi ý
```bash
git add scripts/run_bench.py scripts/plot_bench.py scripts/plot_trace.py tests/test_bench.py tests/test_plot_bench.py DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
git commit -m "feat(bench): them run_bench.py 23 cot, plot_bench/trace va bo test_bench"
```

## 6. Review & Đóng Wave 3
- **Đức & An** review schema 23 cột và biến môi trường `OMP_PROC_BIND=true`, `OMP_PLACES=cores` -> Đức merge `P05` vào `main`, gắn tag **`v0.3.0`**.
