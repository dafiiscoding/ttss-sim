# P07 — Wave 4 (`v1.0.0`) · An (`20237288`)
**Nhiệm vụ:** Vá trọn bộ lỗi biên trong `src/a2_dict/main.cpp` (lớp 3 — bản cuối 207 dòng) ngay trên nhánh `fix/a2-edge` của Long, chứng minh `tests/test_a2.py` chuyển từ **FAIL → PASS 100%**, rồi merge vào `main`.

## 1. Điều kiện trước khi làm
- Chờ Long push `P06` lên nhánh `fix/a2-edge`:
```bash
git fetch origin
git switch fix/a2-edge
git pull
```

## 2. Những gì đã vá trong `src/a2_dict/main.cpp`
1. Ép `reinterpret_cast<const unsigned char*>(word.data())` khi gọi `ctx.update(...)` → sửa triệt để lỗi sign-extend byte `>= 0x80` ở khối 64 byte.
2. Thay `std::getline` bằng hàm `read_line()` dùng bộ đệm cố định `kMaxLine + 3` (1 MiB) → chặn tràn RAM trước khi cấp phát.
3. Sửa cắt `\r` chỉ khi `!input.eof()` (giữ nguyên CR đứng riêng cuối file) và bổ sung `parse_timeout()` chặn `nan`/`inf`/âm/hậu tố lạ.

## 3. Lệnh kiểm chứng bắt buộc
```bash
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
python3 tests/test_bench.py
```

## 4. Commit & Merge nhánh `fix/a2-edge`
```bash
git add src/a2_dict/main.cpp DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "fix(a2): ep unsigned char sua loi UTF-8 64B, read_line 1MiB va xu ly CR/timeout"
git push
```
- **Long** review & xác nhận `tests/test_a2.py` PASS 100% -> **Đức** merge `--no-ff` nhánh `fix/a2-edge` vào `main`.
