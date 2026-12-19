# P03 — Wave 2 (`v0.2.0`) · An (`20237288`)
**Nhiệm vụ:** Tích hợp thư viện băm `Cra3z/hashlib 1.1.2` (MIT), cài đặt A2 lớp 1 (tuần tự `seq`, `memory/stream`, `early-exit`), cập nhật `scripts/build.sh` (+A2) và viết `tests/test_a2.py` (bản `seq`).

## 1. Điều kiện trước khi làm
- Chờ Wave 1 (`v0.1.0`) merge vào `main`: `git switch main && git pull`.

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/a2-seq-an
```

## 3. Điểm kỹ thuật & Phản biện AI cần nắm trước khi commit
- **Prompt hỏi AI:** Chọn thư viện SHA-1/MD5 cho C++17 trên Windows/WSL.
- **Đề xuất AI bị bác bỏ:** Link OpenSSL (`-lcrypto`) — dễ lỗi link và lệch bản giữa 3 máy.
- **Chốt kỹ thuật:** Nhúng `Cra3z/hashlib 1.1.2` header-only (MIT, giữ nguyên `LICENSE` và `SOURCE.md`), build thuần `g++ -std=c++17 -O3 -fopenmp -Wall -Wextra`.
- **Lưu ý bóc lớp:** `src/a2_dict/main.cpp` ở Wave 2 mới cài đặt nhánh `seq` (đọc theo lô `words` 50.000 dòng / 16 MiB để sẵn sàng gắn OpenMP ở Wave 3 mà không phải viết lại I/O).

## 4. Lệnh kiểm chứng bắt buộc
```bash
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
```

## 5. Commit gợi ý (tách 2 commit rõ ràng)
```bash
git add src/vendor/hashlib/
git commit -m "chore(vendor): tich hop Cra3z/hashlib 1.1.2 (MIT) kem LICENSE va SOURCE"

git add src/a2_dict/main.cpp scripts/build.sh tests/test_a2.py README.md DEVELOPMENT_LOG.md AI_USAGE.md TEST_REPORT.md CHANGELOG.md
git commit -m "feat(a2): cai dat loi A2 tuan tu (SHA-1/MD5, stream/memory) va test_a2 seq"
```

> **Lưu ý:** `README.md` và `TEST_REPORT.md` không có trong `files/`. Tự cập nhật hai file trong repo (trạng thái A2, kết quả chạy thật) trước khi `git add`.

## 6. Review & Đóng Wave 2
- **Đức & Long** review giao diện 9 dòng `key=value` của `a2` và cấu trúc lô `words` -> Đức merge `--no-ff`, gắn tag **`v0.2.0`**.
