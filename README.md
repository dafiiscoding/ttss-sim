# Sim TTSS — tập làm nhóm trên đề tài Tính toán song song (MI4364)

> **Đây là bản MÔ PHỎNG để học.** Mã nguồn, test và số đo là thật. Phân công, review và lời trao đổi gắn
> với từng thành viên là **kịch bản dựng sẵn**, không phải ghi chép việc họ đã làm (`release/SIMULATION.md`).
> AI viết phần lớn tài liệu và các bản vá sau phát hành.

## Dự án làm gì

- **A1:** tích vô hướng hai vector `double`, song song bằng OpenMP `reduction`.
- **A2:** dò từ điển SHA-1/MD5 trên wordlist tự sinh (chỉ để học), song song theo lô, dừng sớm.
- Đo speedup có kiểm chứng: nhiều lượt, trung vị và IQR, CSV 23 cột.

Ở 4 luồng, riêng phần tính: A1 nhanh 1,8–2,7 lần, A2 nhanh 3,1–3,9 lần. Cả chương trình nhanh ít hơn nhiều.
Chi tiết: `release/TEST_REPORT.md`.

## Bạn muốn làm gì?

| Muốn | Làm |
|---|---|
| **Làm lần lượt 10 gói thành một dự án, commit bằng tài khoản của mình** | [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md) |
| Chạy thử bản hoàn chỉnh | mục "Chạy thử" bên dưới |
| Hiểu dự án và ôn lý thuyết | mục "Đọc theo thứ tự" bên dưới |

## Tải về

```bash
git clone https://github.com/dafiiscoding/ttss-sim.git ~/ttss-sim
```

Chạy trong **WSL Ubuntu** (hoặc Linux). Clone vào `~`, không clone vào `/mnt/c`. Chỉ muốn đọc: nút
**Code → Download ZIP** trên GitHub.

**Các file `.html` không hiển thị trên github.com** (chỉ thấy mã). Tải về rồi mở bằng trình duyệt; không cần mạng.
Từ WSL: `explorer.exe "$(wslpath -w ~/ttss-sim/TONG-QUAN.html)"`.

## Đọc theo thứ tự

| # | Mở | Để hiểu |
|---|---|---|
| 1 | `TONG-QUAN.html` | Kết quả cuối và giới hạn |
| 2 | `QUY-TRINH-MO-PHONG.html` | Ai làm gói nào, theo thứ tự nào |
| 3 | `ON-TAP.html` phần A–D | Lý thuyết nền |
| 4 | `ON-TAP.html` phần E, mở kèm `release/src/` | Từng dòng code A1/A2 và vì sao viết vậy |
| 5 | `release/TEST_REPORT.md` | Số đo hai đợt 17/12 và 19/12, giới hạn đã biết |
| 6 | `packages/…/HUONG_DAN.md` của gói mình | Việc của mình |
| 7 | `TAI-LIEU-THAM-KHAO.html` | Tài liệu gốc (OpenMP, FIPS 180-4, RFC 1321…) |

## Chạy thử bản hoàn chỉnh

```bash
sudo apt update && sudo apt install -y g++ python3 git
cd ~/ttss-sim/release
bash scripts/build.sh
./build/test_a1
python3 tests/test_a1_cli.py
python3 tests/test_a2.py
python3 tests/test_bench.py
python3 tests/test_plot_bench.py
python3 scripts/summarize.py --self-check
```

## Cấu trúc

- `packages/` — 10 gói P01–P10, mỗi gói có `HUONG_DAN.md` và `files/` (chép đè lên gốc dự án).
- `release/` — bản `v1.0.1` hoàn chỉnh, dùng làm **đáp án**.
- `.ai/evidence/` — phép đo phụ (số nhân CPU trong WSL).
- Nhánh [`lich-su-mau`](../../tree/lich-su-mau) — dựng lại dự án qua 10 gói, tag `mau-v0.1.0` … `mau-v1.0.1`.
  Mọi commit ở đó do một người chạy lại từ các gói; vai ghi trong lời commit, **không** có nghĩa người đó viết code.

```bash
git log --oneline origin/lich-su-mau
git diff mau-v0.3.0 mau-v1.0.0 -- src/a2_dict/main.cpp     # 4 lỗi được vá thế nào
```

## Quy tắc

- Không bịa số đo. Số trong báo cáo là số đo trên máy mình, kèm `results/ENV.md` của máy mình.
- Không sửa tác giả hay ngày của commit.
- Dùng AI được, ghi vào `AI_USAGE.md`.
- Đây không phải bài nộp. Đừng chép để nộp làm bài của mình.

Thư viện băm trong `src/vendor/hashlib/` là của Cra3z, giấy phép MIT (kèm `LICENSE` và `SOURCE.md`).
