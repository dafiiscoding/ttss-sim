# P06 — Wave 4 (`v1.0.0`) · Long (`20237354`)
**Nhiệm vụ:** Viết bộ test biên QA cho A2 (`tests/test_a2.py` lớp 3) để kiểm chứng độc lập mã băm & đọc dòng — **chứng minh 4 lỗi thật (chạy ra FAIL)** trước khi An vá ở `P07`.

## 1. Điều kiện trước khi làm
- Chờ Wave 3 (`v0.3.0`) merge vào `main`: `git switch main && git pull`.

## 2. Nhánh Git cần tạo (CHƯA merge vào `main`)
```bash
git switch -c fix/a2-edge
```

## 3. Điểm kiểm chứng độc lập (Phản biện giả định của AI)
- Ở Wave 2–3, code `ctx.update(word.data(), ...)` và `std::getline` trông gọn và PASS hết test ASCII.
- Long bổ sung 3 nhóm test biên độc lập:
  1. **17 độ dài ranh giới khối 64B có byte UTF-8 `>= 0x80`** đối chiếu `hashlib` Python → **bắt lỗi sign-extend `char` ở khối 64 byte!**
  2. **Dòng vượt 1 MiB** → phải bị từ chối với exit code khác 0, không cấp phát tràn RAM.
  3. **CR đứng riêng cuối file (không có LF)** và `--timeout nan / inf / -1`.

## 4. Lệnh kiểm chứng (kỳ vọng FAIL thật trên code v0.3.0!)
```bash
python3 tests/test_a2.py
# Kỳ vọng: FAIL ở test_utf8_block_boundaries, test_reject_line_over_1mib và test_standalone_cr_at_eof_and_bad_timeout
# (3 test FAIL, phủ 4 lỗi: UTF-8 64B, dòng >1 MiB, CR cuối file, --timeout nan/inf)
```

## 5. Commit & đẩy nhánh cho An vá
```bash
git add tests/test_a2.py DEVELOPMENT_LOG.md
git commit -m "test(a2): tai hien loi UTF-8 khoi 64B, dong >1MiB, CR cuoi file va timeout nan"
git push -u origin fix/a2-edge
```
> **Lưu ý:** KHÔNG merge nhánh này vào `main` khi test còn FAIL — giữ `main` luôn xanh! An sẽ kéo đúng nhánh `fix/a2-edge` này về vá ở `P07`.
