# P02 — Wave 1 (`v0.1.0`) · Long (`20237354`)
**Nhiệm vụ:** Viết script sinh wordlist tổng hợp tái lập theo seed (`scripts/gen_data.py`) cho 4 vị trí đích (`first|mid|last|none`) và 2 thuật toán (`sha1|md5`).

## 1. Điều kiện trước khi làm
- Chờ `P01` (Đức) merge vào `main`: `git switch main && git pull`.

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/gen-data-long
```

## 3. Điểm kỹ thuật cần nắm
- Không dùng mật khẩu thật; toàn bộ ứng viên sinh tổng hợp theo `seed` cố định để tái lập nguyên byte.
- Kiểm tra tính duy nhất của hash đích trước khi ghi; không ghi đè file đã tồn tại.
- Xuất ra dòng `target_hash=...` để runner hoặc người chạy dùng trực tiếp.

## 4. Lệnh kiểm chứng bắt buộc
```bash
for pos in first mid last none; do
  rm -f build/test_${pos}.txt build/test_${pos}_md5.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo sha1 --output build/test_${pos}.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo md5 --output build/test_${pos}_md5.txt
done
```

## 5. Commit gợi ý
```bash
git add scripts/gen_data.py README.md DEVELOPMENT_LOG.md AI_USAGE.md TEST_REPORT.md CHANGELOG.md
git commit -m "feat(data): them script gen_data.py sinh wordlist tong hop theo seed"
```

> **Lưu ý:** `TEST_REPORT.md` không có trong `files/`. Tự thêm kết quả chạy thật của mình vào file đã có trong repo trước khi `git add`.

## 6. Review & Đóng Wave 1
- **Đức (`20237312`)** review `gen_data.py`, merge vào `main`, chạy lại toàn bộ kiểm thử Wave 1 rồi gắn tag **`v0.1.0`**.
