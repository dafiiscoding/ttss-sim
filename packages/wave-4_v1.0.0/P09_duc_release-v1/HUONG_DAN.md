# P09 — Wave 4 (`v1.0.0`) · Đức (`20237312`)
**Nhiệm vụ:** Code freeze `src/`, kiểm thử hồi quy toàn bộ trên clean build, cập nhật 4 tài liệu (`README`, `CHANGELOG`, `CONTRIBUTIONS`, `TEST_REPORT`), gắn tag **`v1.0.0`** — từ mốc này Đức làm Báo cáo LaTeX & Slide Beamer (`report/`) độc lập hoàn toàn trên nhánh `docs/report-duc` mà không đụng `src/`.

## 1. Điều kiện trước khi làm
- Chờ `P08` (Long) merge vào `main`: `git switch main && git pull`.

## 2. Nhánh Git cần tạo
```bash
git switch -c docs/release-v1
```

## 3. Lệnh nghiệm thu cuối (Clean Build + Full Regression)
```bash
rm -rf build/
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
python3 tests/test_bench.py
python3 tests/test_plot_bench.py
```

> **Ghi chú:** `P09/files/` không chứa `TEST_REPORT.md` để tránh ghi đè mất số đo của `P08`. Giữ nguyên số đo hiện có trong repo; nếu bổ sung bảng tổng hợp cuối thì tự sửa và thêm `TEST_REPORT.md` vào `git add`.

## 4. Commit & Gắn tag `v1.0.0`
```bash
git add README.md CHANGELOG.md CONTRIBUTIONS.md
git commit -m "docs(release): dong bo tai lieu, cap nhat CONTRIBUTIONS va chot v1.0.0"
# Sau khi merge vào main:
git switch main && git pull
git tag -a v1.0.0 -m "Release v1.0.0: A1 + A2 OpenMP, QA edge fixes, benchmark pipeline"
git push origin v1.0.0
```

## 5. Tách phần Báo cáo & Slide độc lập sau `v1.0.0`
```bash
git switch -c docs/report-duc
# Toàn bộ report/latex/ và report/slide/ phát triển độc lập trên nhánh này, đọc số liệu đã khóa từ results/
```
