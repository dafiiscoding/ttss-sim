# Làm dự án: 11 gói, lần lượt, mỗi người commit bằng tài khoản của mình

Dự án bạn sẽ dựng là repo **`ttss-sim-dien-tap`** (Đức làm chủ), bắt đầu rỗng. Repo `ttss-sim` này chỉ là kho
tài liệu và gói để chép ra. Làm **đúng thứ tự P01 → P11**; gói sau chỉ bắt đầu khi gói trước đã merge.

> **Không muốn cài WSL?** Thành viên dùng Windows thuần (chỉ cần **Git Bash + `gh` CLI**) xem bản tuần tự riêng: [HUONG-DAN-WINDOWS-GH.md](HUONG-DAN-WINDOWS-GH.md).

## 0 · Ai làm gì

| Gói | Người làm | Review | Nhánh | Tag sau khi merge |
|---|---|---|---|---|
| P01 khung repo + A1 | Đức | An | `feat/init-a1-duc` | |
| P02 sinh dữ liệu | Long | Đức | `feat/gen-data-long` | `v0.1.0` |
| P03 A2 tuần tự | An | Đức, Long | `feat/a2-seq-an` | `v0.2.0` |
| P04 A2 OpenMP | An | Đức | `feat/a2-omp-an` | |
| P05 bộ đo | Long | Đức, An | `feat/bench-long` | `v0.3.0` |
| P06 test cạnh biên (đỏ) | Long | (chưa merge) | `fix/a2-edge` | |
| P07 vá 4 lỗi | An | Long | `fix/a2-edge` | |
| P08 đo thật | Long | An, Đức | `perf/results-long` | |
| P09 phát hành | Đức | An | `docs/release-v1` | `v1.0.0` |
| P10 vá sau phát hành | Long | An | `fix/post-release-long` | `v1.0.1` |
| P11 bộ đo 12 CPU ext4 + demo | Long | An | `feat/p12-ext4-tools-long` | `v1.1.0` |

## 1 · Cài đặt, mỗi người làm một lần (trong WSL Ubuntu)

> **Cảnh báo:** **KHÔNG dán trực tiếp** các lệnh Bash (mục `1b` trở xuống, P01–P11) vào PowerShell (`pwsh`) — sẽ lỗi cú pháp (`PR=$(...)`, `for ... done`, dấu `\`, `~` trỏ sai ổ Windows). Mở PowerShell / Windows Terminal → gõ **`wsl`** để vào Ubuntu Bash rồi mới dán.

### 1a · Kiểm tra và cài WSL Ubuntu (chạy trên PowerShell Windows)

```powershell
wsl -l -v
```

- Nếu đã hiện `Ubuntu` → gõ `wsl` để vào thẳng Ubuntu Bash (bỏ qua lệnh cài bên dưới).
- Nếu báo chưa có WSL hoặc chưa có Ubuntu → mở PowerShell bằng **Run as Administrator**, chạy:

```powershell
wsl --install -d Ubuntu
```

Khởi động lại máy nếu Windows yêu cầu, mở `Ubuntu` để tạo username/password Linux, sau đó gõ `wsl` để vào Bash.

### 1b · Kiểm tra và cài `git`, `g++`, `python3`, `gh` (chạy bên trong WSL Ubuntu Bash)

```bash
# Kiểm tra máy đang có gì / thiếu gì
for cmd in git g++ python3 gh; do
  command -v "$cmd" >/dev/null && "$cmd" --version | head -1 || echo "THIEU: $cmd"
done

# Cài các gói thiếu (Ubuntu 24.04 có sẵn cả gh trong apt)
sudo apt update && sudo apt install -y git g++ python3 gh
```

*(Nếu Ubuntu cũ hơn 24.04 không có `gh` trong `apt`, cài `gh` từ kho chính thức của GitHub CLI:)*

```bash
sudo mkdir -p -m 755 /etc/apt/keyrings
wget -qO- https://cli.github.com/packages/githubcli-archive-keyring.gpg | sudo tee /etc/apt/keyrings/githubcli-archive-keyring.gpg >/dev/null
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | sudo tee /etc/apt/sources.list.d/github-cli.list >/dev/null
sudo apt update && sudo apt install -y gh
```

Sau khi có đủ 4 công cụ, đăng nhập GitHub và clone bộ tài liệu:

```bash
gh --version                    # nên >= 2.40
gh auth login                   # GitHub.com → HTTPS → Login with a web browser
gh auth setup-git
git config --global user.name "Họ Tên của bạn"
git config --global user.email "$(gh api user -q '"\(.id)+\(.login)@users.noreply.github.com"')"
git clone https://github.com/dafiiscoding/ttss-sim.git ~/ttss-sim
```

Dòng `user.email` dùng địa chỉ ẩn danh của GitHub, để email thật không lộ trong repo công khai.
Đã đặt `user.name`/`user.email` khác cho dự án khác thì bỏ `--global` và chạy hai lệnh đó trong `~/ttss-sim-dien-tap`.

## 2 · Đức tạo dự án

```bash
cd ~
gh repo create ttss-sim-dien-tap --public --clone
cd ttss-sim-dien-tap
git commit --allow-empty -m "chore: khoi tao du an"
git branch -M main
git push -u origin main
gh api -X PUT 'repos/{owner}/{repo}/collaborators/TEN_GITHUB_AN' -f permission=push
gh api -X PUT 'repos/{owner}/{repo}/collaborators/TEN_GITHUB_LONG' -f permission=push
```

Thay `TEN_GITHUB_AN`, `TEN_GITHUB_LONG`; giữ nguyên `{owner}/{repo}` (gh tự điền). Đức tạo repo và gửi lời mời ngay được (không cần chờ accept mới tạo repo), nhưng An & Long **bắt buộc bấm Accept** trước khi `git push` hoặc `gh pr review --approve`.
Nên bật bảo vệ nhánh (miễn phí với repo công khai): **Settings → Branches → Add rule** cho `main`, chọn
*Require a pull request before merging*, *Require approvals: 1*.

**Lưu ý khi bật Branch Protection:** reviewer **bắt buộc** dùng `gh pr review "$PR" --approve` (không chỉ comment) thì `gh pr merge` mới cho gộp.

**An và Long:** bấm chấp nhận lời mời (email, hoặc trang `github.com/TEN_GITHUB_DUC/ttss-sim-dien-tap/invitations`), rồi:

```bash
cd ~ && gh repo clone TEN_GITHUB_DUC/ttss-sim-dien-tap
```

## 3 · Nhật ký làm việc thật (`nhat-ky/`)

Không sửa đè vào `DEVELOPMENT_LOG.md` vì các gói sau sẽ cập nhật file tích lũy đó. Việc **thật** mỗi người đã làm (hỏi AI gì, bỏ gì, ai phản ứng, lệnh đã chạy) ghi vào file riêng `nhat-ky/Pxx-<ten>.md` theo mẫu ngắn:

```markdown
# Pxx — <Tên người làm> (<YYYY-MM-DD>)
- Prompt đã hỏi AI (nguyên văn):
- Ý chính AI trả lời:
- Nhận / bỏ / sửa gì và vì sao:
- Ai phản ứng, nói gì; ai chốt:
- Lệnh đã chạy và kết quả:
```

Khi có file `nhat-ky/Pxx-<ten>.md`, nhớ `git add nhat-ky/Pxx-<ten>.md` cùng gói đó.

## Trước mỗi gói

- `git -C ~/ttss-sim pull` để lấy gói mới nhất.
- Test không ra như ghi ở gói thì **dừng**, đừng commit; hỏi nhóm.
- **Quy ước PR:** luôn dùng `--title "[Pxx] <type>(<scope>): <tóm tắt>"` và `--body` nêu rõ thay đổi + test đã chạy (không dùng `--fill`). Khi review/merge, lấy số `PR` bằng `PR=$(gh pr list --head <nhánh> --json number -q '.[0].number')` để ổn định trên mọi bản `gh`.

## P01 · Khung repo và bài A1

**Người làm: Đức** · **Review: An** · Đọc trước: `~/ttss-sim/packages/wave-1_v0.1.0/P01_duc_init-a1/HUONG_DAN.md`

**Đức:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/init-a1-duc
cp -r ~/ttss-sim/packages/wave-1_v0.1.0/P01_duc_init-a1/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash -n scripts/build.sh && bash scripts/build.sh
./build/test_a1                              # PASS
./build/a1 10000 4 42 omp                    # status=ok
python3 tests/test_a1_cli.py                 # OK
git add .gitignore README.md PLAN.md ARCHITECTURE.md TEAM_ROLES.md PROJECT_ROADMAP.md DEVELOPMENT_LOG.md AI_USAGE.md CONTRIBUTIONS.md CHANGELOG.md TEST_REPORT.md SIMULATION.md scripts/build.sh
git commit -m "chore(init): dung khung repo, chot hop dong PCAM va build.sh cho A1"
git add src/a1_dotproduct/ tests/test_a1.cpp tests/test_a1_cli.py
git commit -m "feat(a1): cai dat tich vo huong double seq+omp va bo test A1"
git push -u origin HEAD
gh pr create --base main \
  --title "[P01] feat(a1): khung repo, hợp đồng PCAM và bài A1 seq+omp" \
  --body $'Khởi tạo khung repo, build.sh (A1), cài đặt A1 double seq+omp và test.\n\nĐã kiểm: build.sh (0 warning), ./build/test_a1, test_a1_cli.py.\nReviewer (An): kiểm src/a1_dotproduct/* và ngưỡng sai số hỗn hợp.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/init-a1-duc --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da build, chay test_a1 + test_a1_cli.py va xem diff src/a1_dotproduct/*: nguong sai so hon hop va reduction(+:sum) dung, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/init-a1-duc --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
```

## P02 · Script sinh dữ liệu

**Người làm: Long** · **Review: Đức** · Đọc trước: `~/ttss-sim/packages/wave-1_v0.1.0/P02_long_gen-data/HUONG_DAN.md`

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/gen-data-long
cp -r ~/ttss-sim/packages/wave-1_v0.1.0/P02_long_gen-data/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
for pos in first mid last none; do
  rm -f build/test_${pos}.txt build/test_${pos}_md5.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo sha1 --output build/test_${pos}.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo md5 --output build/test_${pos}_md5.txt
done
# Nếu muốn ghi kết quả chạy thử vào TEST_REPORT.md thì tự sửa tay file TEST_REPORT.md trước khi git add.
git add scripts/gen_data.py README.md DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
# (Thêm TEST_REPORT.md nếu bạn có sửa tay ở trên; thêm nhat-ky/P02-long.md nếu có ghi nhật ký.)
git commit -m "feat(data): them script gen_data.py sinh wordlist tong hop theo seed"
git push -u origin HEAD
gh pr create --base main \
  --title "[P02] feat(data): script gen_data.py sinh wordlist theo seed" \
  --body $'Thêm scripts/gen_data.py sinh dữ liệu tổng hợp (4 vị trí x SHA-1/MD5), kiểm duy nhất hash và chống ghi đè.\n\nĐã kiểm: 8/8 ca size=11, seed=42.\nReviewer (Đức): kiểm vị trí từ đích và đóng Wave 1 (tag v0.1.0).'
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/gen-data-long --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1
for pos in first mid last none; do
  rm -f build/test_${pos}.txt build/test_${pos}_md5.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo sha1 --output build/test_${pos}.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo md5 --output build/test_${pos}_md5.txt
done
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da chay thu 8 ca gen_data.py (4 vi tri x SHA-1/MD5, size=11, seed=42) va xem diff: kiem hash duy nhat va chong ghi de dung, OK merge va tag v0.1.0."
```

**Đức merge và gắn tag `v0.1.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/gen-data-long --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.1.0 -m "v0.1.0: A1 va gen_data"
git push origin v0.1.0
```

## P03 · A2 bản tuần tự

**Người làm: An** · **Review: Đức và Long** · Đọc trước: `~/ttss-sim/packages/wave-2_v0.2.0/P03_an_a2-seq/HUONG_DAN.md`

**An:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/a2-seq-an
cp -r ~/ttss-sim/packages/wave-2_v0.2.0/P03_an_a2-seq/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py
python3 tests/test_a2.py                     # OK
git add src/vendor/hashlib/
git commit -m "chore(vendor): tich hop Cra3z/hashlib 1.1.2 (MIT) kem LICENSE va SOURCE"
# Tự cập nhật README.md và TEST_REPORT.md (trạng thái A2 seq, kết quả chạy thật) nếu muốn ghi kèm vào commit.
git add src/a2_dict/main.cpp scripts/build.sh tests/test_a2.py DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
# (Thêm README.md TEST_REPORT.md nếu bạn có sửa tay; thêm nhat-ky/P03-an.md nếu có ghi nhật ký.)
git commit -m "feat(a2): cai dat loi A2 tuan tu (SHA-1/MD5, stream/memory) va test_a2 seq"
git push -u origin HEAD
gh pr create --base main \
  --title "[P03] feat(a2): tích hợp hashlib (MIT) và A2 tuần tự" \
  --body $'Nhúng Cra3z/hashlib 1.1.2 (MIT), cài đặt A2 bản seq (SHA-1/MD5, stream/memory) và test_a2.py.\n\nĐã kiểm: build.sh, test_a1, test_a1_cli.py, test_a2.py.\nReviewer (Đức, Long): kiểm giao diện key=value và đọc theo lô.'
```

**Đức hoặc Long review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/a2-seq-an --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da build, chay test_a1/test_a1_cli/test_a2 (seq) va xem diff hashlib + main.cpp: du LICENSE/SOURCE.md va doc theo lo dung, OK merge va tag v0.2.0."
```

**Đức merge và gắn tag `v0.2.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/a2-seq-an --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.2.0 -m "v0.2.0: A2 tuan tu"
git push origin v0.2.0
```

## P04 · A2 song song

**Người làm: An** · **Review: Đức** · Đọc trước: `~/ttss-sim/packages/wave-3_v0.3.0/P04_an_a2-omp/HUONG_DAN.md`

**An:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/a2-omp-an
cp -r ~/ttss-sim/packages/wave-3_v0.3.0/P04_an_a2-omp/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
git add src/a2_dict/main.cpp tests/test_a2.py DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "feat(a2): song song hoa OpenMP schedule(runtime), atomic early-exit, timeout va trace"
git push -u origin HEAD
gh pr create --base main \
  --title "[P04] feat(a2): song song hóa A2 với OpenMP, atomic early-exit, timeout và trace" \
  --body $'Thêm OpenMP schedule(runtime), cờ atomic early-exit, critical(a2_result), --timeout, --trace và mở rộng test_a2.py.\n\nĐã kiểm: build.sh, test_a1, test_a1_cli.py, test_a2.py.\nReviewer (Đức): kiểm ngữ nghĩa scan_complete, timed_out và trace.'
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/a2-omp-an --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da build, chay test_a1/test_a2 va xem diff OpenMP schedule(runtime), atomic early-exit, timeout va trace: dat yeu cau, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/a2-omp-an --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
```

## P05 · Bộ đo

**Người làm: Long** · **Review: Đức và An** · Đọc trước: `~/ttss-sim/packages/wave-3_v0.3.0/P05_long_bench-suite/HUONG_DAN.md`

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/bench-long
cp -r ~/ttss-sim/packages/wave-3_v0.3.0/P05_long_bench-suite/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash scripts/build.sh
python3 tests/test_bench.py                  # OK
python3 tests/test_plot_bench.py             # OK
git add scripts/run_bench.py scripts/plot_bench.py scripts/plot_trace.py tests/test_bench.py tests/test_plot_bench.py DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
git commit -m "feat(bench): them run_bench.py 23 cot, plot_bench/trace va bo test_bench"
git push -u origin HEAD
gh pr create --base main \
  --title "[P05] feat(bench): runner benchmark 23 cột và script vẽ biểu đồ" \
  --body $'Thêm run_bench.py (CSV 23 cột, xác minh target_pos độc lập), plot_bench.py, plot_trace.py và test.\n\nĐã kiểm: build.sh, test_bench.py, test_plot_bench.py.\nReviewer (Đức, An): kiểm schema 23 cột và đóng Wave 3 (tag v0.3.0).'
```

**Đức hoặc An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/bench-long --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && python3 tests/test_bench.py && python3 tests/test_plot_bench.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da chay test_bench.py + test_plot_bench.py va xem diff run_bench.py (23 cot), plot_bench.py, plot_trace.py: dat yeu cau, OK merge va tag v0.3.0."
```

**Đức merge và gắn tag `v0.3.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/bench-long --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.3.0 -m "v0.3.0: A2 OpenMP va bo do"
git push origin v0.3.0
```

## P06 · Test cạnh biên: cố ý ĐỎ

**Người làm: Long** · **Review: chưa review, chưa merge** · Đọc trước: `~/ttss-sim/packages/wave-4_v1.0.0/P06_long_a2-edge-tests/HUONG_DAN.md`

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c fix/a2-edge
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P06_long_a2-edge-tests/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash scripts/build.sh
python3 tests/test_a2.py                     # phải FAIL 3 test (đó là mục đích: chứng minh 4 lỗi thật)
git add tests/test_a2.py DEVELOPMENT_LOG.md
git commit -m "test(a2): tai hien loi UTF-8 khoi 64B, dong >1MiB, CR cuoi file va timeout nan"
git push -u origin fix/a2-edge
```

**Không** tạo PR và không merge: `main` phải luôn xanh. An lấy đúng nhánh này ở P07.

## P07 · Vá 4 lỗi trên chính nhánh của Long

**Người làm: An** · **Review: Long** · Đọc trước: `~/ttss-sim/packages/wave-4_v1.0.0/P07_an_fix-a2-edge/HUONG_DAN.md`

**An:**

```bash
cd ~/ttss-sim-dien-tap && git fetch origin && git switch fix/a2-edge && git pull
bash scripts/build.sh && python3 tests/test_a2.py   # trước khi chép: thấy 3 test đỏ
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P07_an_fix-a2-edge/files/. .
git diff --stat
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
python3 tests/test_bench.py                  # tất cả OK
git add src/a2_dict/main.cpp DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "fix(a2): ep unsigned char sua loi UTF-8 64B, read_line 1MiB va xu ly CR/timeout"
git push -u origin HEAD
gh pr create --base main \
  --title "[P06-P07] fix(a2): tái hiện và vá 4 lỗi biên (UTF-8 64B, 1 MiB, CR, timeout)" \
  --body $'Commit 1 (Long): 3 test cạnh biên tái hiện 4 lỗi thật.\nCommit 2 (An): ép const unsigned char*, read_line 1 MiB, xử lý CR EOF và parse_timeout.\n\nĐã kiểm: build.sh, test_a1, test_a1_cli.py, test_a2.py (FAIL -> PASS), test_bench.py.\nReviewer (Long): xác nhận đúng 3 test đỏ trước đó đã xanh.'
```

**Long review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head fix/a2-edge --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da build va chay lai test_a2.py: 3 test canh bien do o P06 da chuyen xanh sau ban va unsigned char*, read_line 1MiB, CR/timeout, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head fix/a2-edge --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
```

## P08 · Đo thật

**Người làm: Long** · **Review: An và Đức** · Đọc trước: `~/ttss-sim/packages/wave-4_v1.0.0/P08_long_results/HUONG_DAN.md`

Máy để yên, cắm sạc. Số đo là của **máy người chạy**, không chép số của máy khác.

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c perf/results-long
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P08_long_results/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash scripts/build.sh && python3 tests/test_bench.py
for n in 10000 100000 1000000; do
  python3 scripts/gen_data.py --size $n --seed 42 --position none --algo sha1 --output data/wordlists/none_${n}.txt
done
python3 scripts/gen_data.py --size 100000 --seed 42 --position mid --algo sha1 --output data/wordlists/mid_100000.txt
python3 scripts/run_bench.py --kind a1 --sizes 100000,1000000,10000000 --runs 5 --output results/a1_bench.csv
T=c67107001ddb0dc5c063ada5f61015ef194d8ad4   # sha1 của từ đích (gen_data.py in ra ở dòng target_hash=)
for n in 10000 100000 1000000; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/none_${n}.txt --target $T --algo sha1 \
    --target-pos none --early-exit off --sched static --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_none_${n}_static.csv
done
for s in dynamic guided; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/none_100000.txt --target $T --algo sha1 \
    --target-pos none --early-exit off --sched $s --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_none_100000_${s}.csv
done
for e in on off; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/mid_100000.txt --target $T --algo sha1 \
    --target-pos mid --early-exit $e --sched dynamic --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_mid_100000_early-${e}.csv
done
sha256sum build/a1 build/a2 src/a1_dotproduct/* src/a2_dict/main.cpp scripts/build.sh scripts/gen_data.py scripts/run_bench.py data/wordlists/*.txt > results/run_manifest.sha256
sha256sum -c results/run_manifest.sha256
```

Rồi **tự điền tay** `results/ENV.md` (`lscpu`, `free -h`, `uname -r`, `g++ --version`) và ghi số vào `TEST_REPORT.md`
từ các file CSV. Muốn bảng trung vị/speedup tính sẵn:
`python3 ~/ttss-sim/release/scripts/summarize.py results/a1_bench.csv --out results/a1_summary.md`.

**Long, sau khi điền xong:**

```bash
git add scripts/run_bench.py results/ TEST_REPORT.md
git commit -m "perf(results): dong bo runner 1MiB, bo sung benchmark that, ENV.md va manifest SHA-256"
git push -u origin HEAD
gh pr create --base main \
  --title "[P08] perf(results): đồng bộ runner 1 MiB, đo benchmark thật và manifest SHA-256" \
  --body $'Đồng bộ kiểm tra dòng 1 MiB trong run_bench.py, thêm CSV đo thật trên máy người chạy, ENV.md, manifest SHA-256 và cập nhật TEST_REPORT.md.\n\nĐã kiểm: test_bench.py, sha256sum -c results/run_manifest.sha256.\nReviewer (An, Đức): đối chiếu số TEST_REPORT.md với CSV thô.'
```

**Lưu ý khi review P08:** `results/run_manifest.sha256` có ghi hash của `build/` và `data/wordlists/` (đều nằm trong `.gitignore`), nên trên máy reviewer không nên chạy thẳng `sha256sum -c` (sẽ báo thiếu file). Muốn kiểm lại: tự build + sinh lại wordlist bằng `gen_data.py --seed 42` rồi so dòng hash source/wordlist.

**An hoặc Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head perf/results-long --json number -q '.[0].number')
gh pr checkout "$PR"
column -s, -t results/a1_bench.csv | head       # đối chiếu với TEST_REPORT.md
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da doi chieu results/a1_bench.csv voi TEST_REPORT.md va xem diff run_bench.py, ENV.md, manifest: so lieu khop CSV tho, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head perf/results-long --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
```

## P09 · Phát hành v1.0.0

**Người làm: Đức** · **Review: An** · Đọc trước: `~/ttss-sim/packages/wave-4_v1.0.0/P09_duc_release-v1/HUONG_DAN.md`

`P09/files/` **không chứa** `TEST_REPORT.md` nữa nên không sợ đè mất số đo của `P08`.

**Đức:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c docs/release-v1
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P09_duc_release-v1/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
rm -rf build/
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
python3 tests/test_bench.py && python3 tests/test_plot_bench.py
git add README.md CHANGELOG.md CONTRIBUTIONS.md
# (Thêm TEST_REPORT.md nếu Đức có bổ sung bảng tổng hợp cuối.)
git commit -m "docs(release): dong bo tai lieu, cap nhat CONTRIBUTIONS va chot v1.0.0"
git push -u origin HEAD
gh pr create --base main \
  --title "[P09] docs(release): nghiệm thu clean build và phát hành v1.0.0" \
  --body $'Clean build, chạy lại đủ bộ test, cập nhật README/CHANGELOG/CONTRIBUTIONS và giữ nguyên số đo P08.\n\nĐã kiểm: clean build + 5 bộ test PASS.\nReviewer (An): kiểm đồng bộ tài liệu trước khi gắn tag v1.0.0.'
```

Trước khi merge: sửa `CONTRIBUTIONS.md` cho đúng việc từng người **đã thật sự làm**.

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head docs/release-v1 --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da chay build + bo test A1/A2 va xem diff README, CHANGELOG, CONTRIBUTIONS: tai lieu dong bo va giu nguyen so do P08, OK merge va tag v1.0.0."
```

**Đức merge và gắn tag `v1.0.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head docs/release-v1 --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.0.0 -m "v1.0.0: A1, A2 OpenMP, va loi bien, bo do"
git push origin v1.0.0
```

## P10 · Vá sau phát hành

**Người làm: Long** · **Review: An** · Đọc trước: `~/ttss-sim/packages/wave-5_v1.0.1/P10_long_tech-fixes/HUONG_DAN.md`

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c fix/post-release-long
cp -r ~/ttss-sim/packages/wave-5_v1.0.1/P10_long_tech-fixes/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
git diff --stat
bash scripts/build.sh                        # không cảnh báo
./build/test_a1 && python3 tests/test_a1_cli.py
python3 tests/test_a2.py                     # Ran 9 tests ... OK
python3 tests/test_bench.py && python3 tests/test_plot_bench.py
python3 scripts/summarize.py --self-check
bash scripts/extra_bench.sh results/$(date +%F)     # ~7 phút, máy để yên
```

Ghi số từ các file `results/<ngày>/*_summary.md` vừa sinh vào `TEST_REPORT.md`, cập nhật `results/ENV.md`, rồi:

**Long:**

```bash
git add src/a2_dict/main.cpp tests/test_a2.py
git commit -m "fix(a2): alignas(64) cho Trace; tu choi --trace da ton tai truoc khi quet (+test)"
git add scripts/run_bench.py scripts/summarize.py scripts/plot_svg.py scripts/extra_bench.sh
git commit -m "perf(bench): chay xen ke cac cau hinh; them summarize.py, plot_svg.py, extra_bench.sh"
git add README.md CHANGELOG.md AI_USAGE.md .gitignore TEST_REPORT.md results/
git commit -m "docs(results): do lai xen ke + thi nghiem bo sung, cap nhat bao cao v1.0.1"
git push -u origin HEAD
gh pr create --base main \
  --title "[P10] fix(post-release): alignas(64) Trace, fail-fast trace, runner xen kẽ và v1.0.1" \
  --body $'Commit 1: alignas(64) cho Trace + từ chối --trace đã tồn tại trước khi quét (+test mới).\nCommit 2: runner chạy xen kẽ, thêm summarize.py, plot_svg.py, extra_bench.sh.\nCommit 3: đo lại xen kẽ + cập nhật tài liệu v1.0.1.\n\nĐã kiểm: build.sh, 5 bộ test, summarize.py --self-check.\nReviewer (An): kiểm test mới đỏ trên v1.0.0 và xanh trên HEAD.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head fix/post-release-long --json number -q '.[0].number')
gh pr checkout "$PR"
git fetch --tags
git checkout v1.0.0 -- src/a2_dict/main.cpp          # tạm lấy bản cũ
bash scripts/build.sh && python3 tests/test_a2.py    # đúng 1 test FAIL
git checkout HEAD -- src/a2_dict/main.cpp
bash scripts/build.sh && python3 tests/test_a2.py    # 9/9 OK
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da tai hien 1 test FAIL tren v1.0.0 va xac nhan 9/9 PASS tren HEAD, xem diff alignas(64) Trace + runner xen ke, OK merge va tag v1.0.1."
```

**Đức merge và gắn tag `v1.0.1`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head fix/post-release-long --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.0.1 -m "v1.0.1: va ky thuat sau phat hanh va do lai"
git push origin v1.0.1
```

## P11 · Bộ đo 12 CPU ext4, kiểm chứng giả thuyết và demo

**Người làm: Long** · **Review: An** · Đọc trước: `~/ttss-sim/packages/wave-6_v1.1.0/P11_long_p12-ext4-tools/HUONG_DAN.md`

**Long:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/p12-ext4-tools-long
cp -r ~/ttss-sim/packages/wave-6_v1.1.0/P11_long_p12-ext4-tools/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
bash -n scripts/build.sh scripts/extra_bench.sh scripts/bench_p12.sh scripts/check_p12.sh scripts/demo.sh
python3 -m py_compile scripts/gen_data.py scripts/run_bench.py scripts/plot_bench.py scripts/plot_trace.py scripts/plot_svg.py scripts/summarize.py scripts/bench_extra.py
bash scripts/build.sh
./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
python3 tests/test_bench.py && python3 tests/test_plot_bench.py && python3 scripts/summarize.py --self-check
bash scripts/demo.sh 2 100 mid static
g++ -O3 -std=c++17 -pthread scripts/exp_malloc.cpp -o build/exp_malloc && ./build/exp_malloc data/sample/mid_100.txt single
git add scripts/run_bench.py scripts/extra_bench.sh scripts/bench_p12.sh scripts/check_p12.sh scripts/bench_extra.py scripts/exp_malloc.cpp
git commit -m "feat(bench): bo sung bench_p12, check_p12, bench_extra va alias --repeats"
git add scripts/demo.sh data/sample/mid_100.txt
git commit -m "feat(demo): them demo.sh va du lieu mau mid_100.txt"
git add README.md CHANGELOG.md AI_USAGE.md DEVELOPMENT_LOG.md CONTRIBUTIONS.md
git commit -m "docs(release): cap nhat tai lieu len v1.1.0"
git push -u origin HEAD
gh pr create --base main \
  --title "[P11] feat(bench): bộ đo p=1..12 trên ext4, kiểm chứng giả thuyết, demo.sh và v1.1.0" \
  --body $'Thêm bench_p12.sh, check_p12.sh, bench_extra.py, exp_malloc.cpp, demo.sh, data/sample/mid_100.txt; thêm alias --repeats và bỏ hardcode --max-p 4.\n\nĐã kiểm: bash -n, py_compile, build.sh, đủ bộ test, demo.sh, exp_malloc.\nReviewer (An): kiểm diff run_bench.py/extra_bench.sh và chạy thử demo.sh.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/p12-ext4-tools-long --json number -q '.[0].number')
gh pr checkout "$PR"
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a2.py && python3 tests/test_bench.py
bash scripts/demo.sh 2 100 mid static
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da chay build, test_a1/test_a2/test_bench, demo.sh va xem diff bench_p12/bench_extra/demo: tat ca dat, OK merge va tag v1.1.0."
```

**Đức merge và gắn tag `v1.1.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/p12-ext4-tools-long --json number -q '.[0].number')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.1.0 -m "v1.1.0: bo do p=1..nproc ext4, kiem chung gia thuyet va demo"
git push origin v1.1.0
```

## Xong: so với đáp án

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
diff -rq --exclude=.git --exclude=build --exclude=wordlists --exclude=results --exclude=nhat-ky --exclude=__pycache__ --exclude=.venv . ~/ttss-sim/release
git log --first-parent --oneline main
```

Chỉ được khác `TEST_REPORT.md` (số của bạn) và file bạn cố ý sửa tay. Dữ liệu mẫu `data/sample/mid_100.txt` phải khớp.

## Kẹt thì xem

| Lỗi | Cách xử lý |
|---|---|
| `$'\r': command not found` | Đang dùng bản tải trên Windows. Clone lại **trong WSL** (`~`). |
| `403` / `Permission denied` khi push | Chưa chấp nhận lời mời, hoặc đang đăng nhập nhầm tài khoản (`gh auth status`). |
| `run_bench.py` từ chối ghi | File CSV đã có. Đổi tên file cũ; runner cố ý không ghi đè. |
| `gh pr create` báo `No commits between` | Quên `git commit`. |
| Không approve được PR | GitHub không cho tự approve PR của mình; người khác phải review. |
| `gh pr merge` bị chặn dù đã review | Nếu bật Branch Protection, reviewer phải dùng `--approve`, không chỉ comment. |
| Merge báo xung đột | Bạn tạo nhánh khi gói trước chưa merge. `git switch main && git pull`, tạo nhánh mới, chép lại gói. |
| `head branch "main" is the same as base branch "main"` | Lỡ commit/push thẳng lên `main`. Khi `main` chưa chặn force-push và chưa ai pull: `git switch -C <nhanh> && git push -u origin <nhanh>`, sau đó `git switch main && git reset --hard <sha_truoc> && git push --force-with-lease origin main`, rồi `git switch <nhanh>` và chạy `gh pr create`. |
| Review trên web không hiện | Đang kẹt ở `Pending` trong tab *Files changed* → bấm **Finish your review → Approve → Submit review**. Review lưu trên tab PR (không hiện trong `git log`); merge xong mới `git pull`. |
| Sau `cp` từ P02 trở đi thấy toàn bộ file đều `Untracked` | Tách nhánh trước khi `pull` gói trước. Trước khi commit chạy `git clean -fd && git switch main && git pull && git switch -C <nhanh>` rồi `cp` lại gói. |
