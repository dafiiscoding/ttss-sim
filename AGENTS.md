# AGENTS.md — sim-team-project

Luật dự án này **ghi đè** luật chung của người dùng chỉ ở phần nói riêng; phần không nói thì theo luật chung.

## 0. Dự án này là gì (đọc trước khi làm bất cứ gì)

`sim-team-project` là **MÔ PHỎNG CÓ NHÃN** vòng đời làm nhóm của BTL Tính toán song song
(MI4364): 6 Wave · 11 gói P01–P11 · 3 vai (Đức/An/Long). Mục đích: **thử xem AI dựng được
một dự án hoàn chỉnh tới đâu và thành quả cuối trông thế nào** — KHÔNG phải để nộp.

- **Bản TTSS thật đã nộp** ở một repo riêng khác. Dự án này **không đụng tới** repo đó.
- Lớp "vòng đời nhóm" (wave/gói/vai/đoạn hội thoại trong `DEVELOPMENT_LOG.md`,
  `QUY-TRINH-MO-PHONG.html`) là **dàn dựng để học/trình diễn**, có dán nhãn mô phỏng. **Không
  được trình bày nó như lịch sử phát triển thật của bài đã nộp.**

## 1. Ranh giới thật/mô phỏng (luật cứng của dự án)

| Phải THẬT (kiểm được) | Được DÀN DỰNG (có nhãn) |
|---|---|
| Mã C++/Python: build 0 warning, test PASS | Chia việc theo 3 vai, thứ tự wave |
| Số benchmark: sinh từ lệnh chạy thật, ≥5 lượt, lưu CSV | Đoạn hội thoại "An/Đức/Long bàn…" |
| Bảng/biểu đồ: tính từ CSV bằng `summarize.py`/`plot_svg.py` | Lời "review xác nhận PASS" viết sẵn |
| ENV: lấy từ `lscpu`/`free`/`g++ --version` | Mốc thời gian commit theo kịch bản |

**Cấm tuyệt đối:** bịa số benchmark, bịa log test PASS, sửa author/timestamp để giả bằng
chứng người thật đã làm. Mô phỏng vẫn phải trung thực ở tầng số liệu.

## 2. Bố cục

- `release/` — cây nguồn **ráp từ 11 gói P01→P11**, build + test được (bản `v1.1.0` "thành quả cuối"). Riêng `TEST_REPORT.md`, `results/ENV.md` và `results/` là số đo thật của máy đo, không nằm trong gói.
- `packages/` — 11 gói rời (mỗi gói: `HUONG_DAN.md` + `files/`), nguồn để ráp ra `release/`.
- `TONG-QUAN.html` — trang điều phối: toàn cảnh wave/gói + số thật + biểu đồ.
- `TAI-LIEU-THAM-KHAO.html` — kiến thức nền + giới hạn + link tài liệu ngoài.
- `QUY-TRINH-MO-PHONG.html` — kịch bản từng gói (prompt/chat/quyết định), ô điền phần thật.
- `.ai/state.md` (GOAL + trạng thái), `.ai/worklog.md` (nhật ký, append-only).

## 3. Build & kiểm (chạy trong WSL2 / Linux)

```bash
cd release
bash scripts/build.sh                    # a1, a2, test_a1 — 0 warning
./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py \
  && python3 tests/test_bench.py && python3 tests/test_plot_bench.py
python3 scripts/summarize.py --self-check
```

Đo + tổng hợp + vẽ:
```bash
python3 scripts/run_bench.py --kind a1 --sizes 2000000,10000000,40000000 --threads 1,2,4 --runs 5 --output results/a1_scaling_real.csv
python3 scripts/summarize.py results/a1_scaling_real.csv --out results/a1_summary.md
python3 scripts/plot_svg.py results/a1_scaling_real.csv --out results/a1_scaling.svg --title "A1 scaling"
```

## 4. Luật thừa kế từ Workspace (nhắc lại cái hay quên)

- Output cho Long đọc = **HTML local**; `.md` chỉ cho file AI đọc (state/worklog/báo cáo nguồn).
- Verify bằng `python`/`g++`/`grep`; **không** gọi PowerShell qua Bash.
- Không `git push`, không xóa đệ quy, trừ khi Long yêu cầu rõ.
- A2 là **dò từ điển học thuật** trên wordlist tự sinh (Chủ đề 10) — chỉ cho mục đích học.
