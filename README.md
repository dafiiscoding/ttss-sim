# Sim TTSS — tập làm nhóm trên đề tài Tính toán song song (MI4364)

> **Đây là bản MÔ PHỎNG để học.** Mã nguồn, test và số đo là thật. Phân công, review và lời trao đổi gắn
> với từng thành viên là **kịch bản dựng sẵn**, không phải ghi chép việc họ đã làm (`release/SIMULATION.md`).
> AI viết phần lớn tài liệu và các bản vá sau phát hành.

## Dự án làm gì

- **A1:** tích vô hướng hai vector `double`, song song bằng OpenMP `reduction`.
- **A2:** dò từ điển SHA-1/MD5 trên wordlist tự sinh (chỉ để học), song song theo lô, dừng sớm.
- Đo speedup có kiểm chứng: nhiều lượt (5–20), trung vị và min–max/IQR, CSV 23 cột, kèm script kiểm chứng giả thuyết (`io`, `malloc`, `ht`, `hw`, `skew`).

Kết quả bộ đo chuẩn mới nhất (`results/p12_20261220_194322/`, **12 CPU logic, ổ `ext4`**, 20 lượt/cấu hình, 5.200 lượt):
- **A1 ($N=10^8$):** $S_4 = 2{,}12$, $S_{12} = 2{,}14$ (bão hòa băng thông); cả chương trình $1{,}06\times$ (`t_init` chiếm 93,2%).
- **A2 (1M từ, `static,1`):** $S_{12} = 6{,}56$ phần băm, $2{,}59\times$ cả chương trình (`t_io` tăng 69,6 → 82,5 ms).
- Chi tiết hai đợt cũ (4 CPU `/mnt/c`) và đợt mới (12 CPU `ext4` + bổ sung): `release/TEST_REPORT.md`.

## Bạn muốn làm gì?

| Muốn | Làm |
|---|---|
| **Làm lần lượt 11 gói thành một dự án (có WSL — build/test/đo đầy đủ)** | [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md) |
| **Windows KHÔNG cài WSL (chỉ dùng Git Bash + `gh` CLI)** | [HUONG-DAN-WINDOWS-GH.md](HUONG-DAN-WINDOWS-GH.md) |
| Chạy thử bản hoàn chỉnh | mục "Chạy thử" bên dưới |
| Hiểu dự án và ôn lý thuyết | mục "Đọc theo thứ tự" bên dưới |

## Tải về

```bash
git clone https://github.com/dafiiscoding/ttss-sim.git ~/ttss-sim
```

Chạy trong **WSL Ubuntu** (hoặc Linux). Clone vào `~` (`ext4`), không clone vào `/mnt/c`. Chỉ muốn đọc: nút
**Code → Download ZIP** trên GitHub.

**Các file `.html` không hiển thị trên github.com** (chỉ thấy mã). Tải về rồi mở bằng trình duyệt; không cần mạng.
Từ WSL: `explorer.exe "$(wslpath -w ~/ttss-sim/TONG-QUAN.html)"`.

## Đọc theo thứ tự

| # | Mở | Để hiểu |
|---|---|---|
| 1 | `TONG-QUAN.html` | Kết quả cuối (cả 4 CPU và 12 CPU ext4) và giới hạn |
| 2 | `QUY-TRINH-MO-PHONG.html` | Ai làm gói nào (P01–P11), theo thứ tự nào |
| 3 | `ON-TAP.html` phần A–D | Lý thuyết nền |
| 4 | `ON-TAP.html` phần E, mở kèm `release/src/` | Từng dòng code A1/A2 và vì sao viết vậy |
| 5 | `release/TEST_REPORT.md` | Số đo 17/12, 19/12, 20–21/12 (12 CPU ext4 + extra) |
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
bash scripts/demo.sh 4 100 mid static
```

## Cấu trúc

- `packages/` — 11 gói P01–P11 (6 Wave, `v0.1.0 → v1.1.0`), mỗi gói có `HUONG_DAN.md` và `files/` (chép đè lên gốc dự án).
- `release/` — bản `v1.1.0` hoàn chỉnh, dùng làm **đáp án** (gồm `data/sample/mid_100.txt` và đủ các đợt đo).
- `.ai/evidence/` — phép đo phụ (số nhân CPU trong WSL).
- Nhánh [`lich-su-mau`](../../tree/lich-su-mau) — dựng lại dự án qua 11 gói, tag `mau-v0.1.0` … `mau-v1.1.0`.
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
