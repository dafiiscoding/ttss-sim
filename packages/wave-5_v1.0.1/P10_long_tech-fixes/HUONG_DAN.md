# P10 — Wave 5 (`v1.0.1`) · Long (`20237354`)
**Nhiệm vụ:** Áp các bản vá kỹ thuật sau release (AI rà soát `v1.0.0` ngày 17–19/12 tìm ra), **tự đo lại** trên máy mình,
ghi kết quả vào `TEST_REPORT.md` + `results/ENV.md`, để An review phần `a2` và Đức gắn tag `v1.0.1`.

> **Nguồn gốc thay đổi:** toàn bộ diff trong `files/` do AI viết (xem dòng `P10` trong `AI_USAGE.md`). Vai của Long là
> đọc hiểu từng thay đổi, chạy lại test, tự đo và chịu trách nhiệm số liệu. Không chép số đo của máy khác vào báo cáo.

## 1. Điều kiện trước khi làm
- `main` đã có tag `v1.0.0` (sau `P09`): `git switch main && git pull && git describe --tags` → `v1.0.0`.

## 2. Nhánh Git cần tạo
```bash
git switch -c fix/post-release-long
```

## 3. Có gì thay đổi (đọc trước khi chép)

| File | Thay đổi | Vì sao |
|---|---|---|
| `src/a2_dict/main.cpp` | `struct alignas(64) Trace` | Mỗi luồng ghi 1 bản ghi trace nằm liền nhau trong `std::vector`. Bản ghi dài 56 byte → hai luồng có thể ghi chung một dòng cache 64 byte (false sharing). Đệm lên 64 byte thì mỗi bản ghi một dòng riêng. |
| `src/a2_dict/main.cpp` | Kiểm `--trace` đã tồn tại **ngay sau khi kiểm tham số**, bỏ kiểm cũ ở cuối | Trước đây chương trình quét hết wordlist rồi mới báo lỗi "trace output already exists" → mất trắng cả lượt chạy. |
| `tests/test_a2.py` | Thêm `test_trace_refuses_existing_file_before_scanning` (9 test) | Dùng wordlist **không tồn tại** + trace đã có: bản mới báo lỗi trace, bản cũ báo "cannot open wordlist" → test phân biệt được hai bản. |
| `scripts/run_bench.py` | Vòng lặp lượt (`run`) đưa ra ngoài cùng | Chạy xen kẽ seq, omp@1, omp@2… theo từng lượt. Bản cũ chạy hết seq rồi mới omp, trạng thái máy trôi giữa chừng làm `t_init` A1 2M lệch ~10%. |
| `scripts/summarize.py` (mới) | Bảng median/IQR/std, speedup, efficiency, speedup `t_total`, Amdahl `f` | Không cần matplotlib. Nhóm theo cả **lịch + chunk** (không gộp static với dynamic); `--max-p` bỏ điểm chạy quá số CPU khi tính `f`. Có `--self-check`. |
| `scripts/plot_svg.py` (mới) | Vẽ đồ thị speedup ra SVG | Không cần matplotlib; nhãn đường ghi cả vị trí đích, early-exit, lịch. |
| `scripts/extra_bench.sh` (mới) | Chạy lại toàn bộ đợt đo 19/12 | Để mọi số trong `TEST_REPORT.md` mục 5 đều có lệnh sinh lại. |
| `README.md`, `CHANGELOG.md`, `AI_USAGE.md`, `.gitignore` | Cập nhật theo các thay đổi trên | `.gitignore` thêm `.venv/`. |

## 4. Áp dụng & kiểm thử (WSL2 / Linux)
```bash
cp -r <đường-dẫn-gói>/P10_long_tech-fixes/files/. .
git diff --stat                      # phải chỉ đổi các file ở bảng trên
bash scripts/build.sh                # 0 warning
./build/test_a1 && python3 tests/test_a1_cli.py
python3 tests/test_a2.py             # Ran 9 tests ... OK
python3 tests/test_bench.py && python3 tests/test_plot_bench.py
python3 scripts/summarize.py --self-check
```

## 5. Tự đo lại (≈ 7 phút, máy để yên, cắm sạc)
```bash
bash scripts/extra_bench.sh results/$(date +%F)      # thư mục chưa có; script tự sinh wordlist seed 42
```
- Sinh đúng wordlist thì cột `dataset_id` trong CSV phải bằng:
  - `none_sha1_100000` / `none_md5_100000`: `ca40dde57d62597b1122925200af9f32500f2749dbd3b6fb9a51f8554fc85f8c`
  - `none_sha1_1000000`: `59a474c4adb918cd50cfbc26e33ebeb5bb2a3b95092af6b750d91388ddede249`
  - `mid_sha1_100000`: `b67dde2d086addd9609bce0eec69876329328e77ad18f144c00306e10197b67d`
- Ghi số vào `TEST_REPORT.md` **từ các file `*_summary.md` vừa sinh**, kèm ngày đo. Số của bạn sẽ khác bản tham chiếu
  (`release/TEST_REPORT.md`, đo 19/12) — đó là bình thường; cái phải khớp là **xu hướng**: A1 hiệu suất @4 thấp và tụt khi
  quá số CPU, A2 hiệu suất @4 cao, `sp(total)` nhỏ hơn nhiều `speedup`. Riêng `alignas` A/B: bản tham chiếu đo được chênh rất nhỏ (1–3%, lẫn trong nhiễu); không kỳ vọng thấy khác biệt rõ.
- Nếu xu hướng **không** khớp, ghi đúng cái đo được và báo nhóm; không sửa số cho giống.
- Cập nhật `results/ENV.md` theo máy của bạn (`lscpu`, `nproc`, `free -h`, `g++ --version`).

## 6. Commit gợi ý (3 commit, mỗi commit một ý)
```bash
git add src/a2_dict/main.cpp tests/test_a2.py
git commit -m "fix(a2): alignas(64) cho Trace; tu choi --trace da ton tai truoc khi quet (+test)"

git add scripts/run_bench.py scripts/summarize.py scripts/plot_svg.py scripts/extra_bench.sh
git commit -m "perf(bench): chay xen ke cac cau hinh; them summarize.py, plot_svg.py, extra_bench.sh"

git add README.md CHANGELOG.md AI_USAGE.md .gitignore TEST_REPORT.md results/
git commit -m "docs(results): do lai xen ke + thi nghiem bo sung, cap nhat bao cao v1.0.1"
```

## 7. Review chéo
- **An** (chủ `a2`) review commit 1: đọc diff `main.cpp`, rồi kiểm test mới **đỏ trên bản cũ, xanh trên bản mới**:
  ```bash
  git checkout v1.0.0 -- src/a2_dict/main.cpp          # tạm lấy bản cũ
  bash scripts/build.sh && python3 tests/test_a2.py   # đúng 1 test FAIL: test_trace_refuses_existing_file_before_scanning
  git checkout HEAD -- src/a2_dict/main.cpp && bash scripts/build.sh && python3 tests/test_a2.py   # 9/9 OK
  ```
- **Đức** đối chiếu số trong `TEST_REPORT.md` với `results/<ngày>/*_summary.md` (khớp 100%), merge vào `main`, rồi:
  ```bash
  git tag -a v1.0.1 -m "v1.0.1: va ky thuat sau release + do lai"
  ```
