# P11 — Wave 6 (`v1.1.0`) · Long (`20237354`)
**Nhiệm vụ:** Bổ sung bộ công cụ đo `p = 1..nproc` trên ổ `ext4` (`bench_p12.sh`), kiểm chứng lượt chậm & TSan (`check_p12.sh`), đợt đo kiểm giả thuyết (`bench_extra.py` + `exp_malloc.cpp`), kịch bản demo nhanh (`demo.sh`), dữ liệu mẫu nhỏ (`data/sample/mid_100.txt`), và đồng bộ CLI (`--repeats`, `MAX_P`).

> **Nguồn gốc thay đổi:** đồng bộ từ đợt đo 20–21/12/2026 trên WSL2 12 CPU ext4. Khi diễn tập, người áp dụng tự đọc diff, chạy kiểm thử và tự đo trên máy mình nếu muốn có số liệu của máy đó.

## 1. Điều kiện trước khi làm
- `main` đã có tag `v1.0.1` (sau `P10`): `git switch main && git pull && git describe --tags` → `v1.0.1`.

## 2. Nhánh Git cần tạo
```bash
git switch -c feat/p12-ext4-tools-long
```

## 3. Có gì thay đổi
| File | Thay đổi | Vì sao |
|---|---|---|
| `scripts/bench_p12.sh` (mới) | Đo A1 (6 cỡ) + A2 (13 cấu hình + 2 cỡ nhỏ), `p = 1..nproc`, 20 lượt, A2 trước A1; fallback `plot_svg.py` nếu thiếu `matplotlib` | Một lệnh tái lập toàn bộ bộ đo chuẩn trên `ext4` |
| `scripts/check_p12.sh` (mới) | Tự sinh `none_100000.txt` nếu thiếu; đo 40 lượt xen kẽ kèm `--trace` bắt lượt chậm + TSan `p=8,12` | Truy vết nguyên nhân lượt chậm ở số luồng cao |
| `scripts/bench_extra.py` & `scripts/exp_malloc.cpp` (mới) | Kiểm 5 giả thuyết (`io`, `malloc`, `ht`, `hw`, `skew`), tự sinh wordlist và co giãn theo `os.cpu_count()` | Phân biệt giới hạn phần cứng/glibc malloc với lỗi OpenMP |
| `scripts/demo.sh` & `data/sample/mid_100.txt` (mới) | Demo nhanh A2 (mặc định `nproc` luồng) và wordlist mẫu 100 từ có sẵn trong repo | Chạy thử ngay sau khi clone mà không cần sinh data lớn |
| `scripts/run_bench.py` | Thêm alias `--repeats` cho `--runs` | Tương thích cả lệnh cũ (`--runs`) lẫn `bench_p12.sh` (`--repeats`) |
| `scripts/extra_bench.sh` | Bỏ hardcode `--max-p 4`, dùng `MAX_P=${MAX_P:-$(nproc)}` | Không cắt sai khi chạy trên máy >4 CPU |
| `README.md`, `CHANGELOG.md`, `AI_USAGE.md`, `DEVELOPMENT_LOG.md`, `CONTRIBUTIONS.md` | Cập nhật lên `v1.1.0` | Đồng bộ tài liệu tích lũy |

## 4. Áp dụng & kiểm thử (WSL2 / Linux)
```bash
cp -r <đường-dẫn-gói>/P11_long_p12-ext4-tools/files/. .
bash -n scripts/build.sh scripts/extra_bench.sh scripts/bench_p12.sh scripts/check_p12.sh scripts/demo.sh
python3 -m py_compile scripts/gen_data.py scripts/run_bench.py scripts/plot_bench.py scripts/plot_trace.py scripts/plot_svg.py scripts/summarize.py scripts/bench_extra.py
bash scripts/build.sh
./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
python3 tests/test_bench.py && python3 tests/test_plot_bench.py && python3 scripts/summarize.py --self-check
bash scripts/demo.sh 2 100 mid static
g++ -O3 -std=c++17 -pthread scripts/exp_malloc.cpp -o build/exp_malloc && ./build/exp_malloc data/sample/mid_100.txt single
```

*(Tùy chọn đo lại toàn bộ trên máy bạn — để máy rảnh, cắm sạc, chạy trong `~/` ext4):*
```bash
bash scripts/bench_p12.sh                          # ~11 phút trên 12 CPU
bash scripts/check_p12.sh results/p12_<ngày_giờ>   # ~2–3 phút
python3 scripts/bench_extra.py                     # ~8 phút
```

## 5. Commit gợi ý (3 commit gọn)
```bash
git add scripts/run_bench.py scripts/extra_bench.sh scripts/bench_p12.sh scripts/check_p12.sh scripts/bench_extra.py scripts/exp_malloc.cpp
git commit -m "feat(bench): bo sung bench_p12, check_p12, bench_extra va alias --repeats"

git add scripts/demo.sh data/sample/mid_100.txt
git commit -m "feat(demo): them demo.sh va du lieu mau mid_100.txt"

git add README.md CHANGELOG.md AI_USAGE.md DEVELOPMENT_LOG.md CONTRIBUTIONS.md
git commit -m "docs(release): cap nhat tai lieu len v1.1.0"
```

## 6. Review chéo & Đóng Wave 6
- **An (`20237288`)** chạy kiểm thử mục 4 và soát diff `run_bench.py`/`extra_bench.sh` -> approve PR.
- **Đức (`20237312`)** merge `--merge` vào `main`, rồi gắn tag:
  ```bash
  git tag -a v1.1.0 -m "v1.1.0: bo do p=1..nproc ext4, kiem chung gia thuyet va demo"
  git push origin v1.1.0
  ```
