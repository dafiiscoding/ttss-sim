# Hướng dẫn tuần tự trên Windows (Git Bash + `gh` CLI — KHÔNG cần WSL)

> Dành cho thành viên dùng **Windows chưa cài WSL** (chỉ cần cài **Git for Windows** + **GitHub CLI `gh`**, ~70 MB, không cần restart).
> Dự án đích: **`ttss-sim-dien-tap`** (Đức làm chủ). Repo `ttss-sim` chỉ là kho tài liệu và gói `P01..P11`.
> **Thứ tự bắt buộc:** làm lần lượt **P01 → P11**; gói sau chỉ bắt đầu khi gói trước đã merge vào `main`.
> Máy đã có WSL (như Long) chạy phần build/test/đo ở [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md).

## 0 · Bảng thứ tự P01 → P11

| Gói | Người làm | Review | Nhánh | Tag sau merge | Ghi chú không có WSL |
|---|---|---|---|---|---|
| P01 khung repo + A1 | Đức | An | `feat/init-a1-duc` | | Git Bash + `gh` |
| P02 sinh dữ liệu | Long | Đức | `feat/gen-data-long` | `v0.1.0` | Long chạy test trong WSL |
| P03 A2 tuần tự | An | Đức, Long | `feat/a2-seq-an` | `v0.2.0` | Git Bash + `gh` |
| P04 A2 OpenMP | An | Đức | `feat/a2-omp-an` | | Git Bash + `gh` |
| P05 bộ đo | Long | Đức, An | `feat/bench-long` | `v0.3.0` | Long chạy test trong WSL |
| P06 test cạnh biên (đỏ) | Long | (chưa merge) | `fix/a2-edge` | | Long xác nhận 3 test FAIL trong WSL |
| P07 vá 4 lỗi | An | Long | `fix/a2-edge` | | An đẩy git/PR; Long review test xanh trong WSL |
| P08 đo thật | Long | An, Đức | `perf/results-long` | | Long đo thật trong WSL (không bịa số) |
| P09 phát hành | Đức | An | `docs/release-v1` | `v1.0.0` | Git Bash + `gh` |
| P10 vá sau phát hành | Long | An | `fix/post-release-long` | `v1.0.1` | Long đo & test trong WSL |
| P11 bộ đo 12 CPU ext4 + demo | Long | An | `feat/p12-ext4-tools-long` | `v1.1.0` | Long đo & test trong WSL |

---

## 1 · Cài đặt 1 lần trên Windows (KHÔNG cần WSL)

### 1a · Chạy trên PowerShell Windows

Kiểm tra máy đã có `git` và `gh` chưa:

```powershell
git --version
gh --version
```

Nếu thiếu cái nào thì cài bằng `winget` (không cần restart máy):

```powershell
winget install --id Git.Git -e
winget install --id GitHub.cli -e
```

**Đóng và mở lại PowerShell**, sau đó đăng nhập `gh` **ngay trong PowerShell** (tránh lỗi giao diện tương tác trong Git Bash):

```powershell
gh auth login     # Chọn: GitHub.com -> HTTPS -> Yes (authenticate Git) -> Login with a web browser
gh auth setup-git
```

### 1b · Mở **Git Bash** (từ đây về sau dán toàn bộ lệnh vào Git Bash)

> Bấm phím Windows → gõ **`Git Bash`** → mở lên. Git Bash tự dùng lại đăng nhập `gh` vừa làm ở bước `1a`.

```bash
git --version && gh --version && gh auth status
git config --global core.autocrlf input
git config --global user.name "Họ Tên của bạn"
git config --global user.email "$(gh api user -q '"\(.id)+\(.login)@users.noreply.github.com"' | tr -d '\r')"
git config user.name && git config user.email
git clone https://github.com/dafiiscoding/ttss-sim.git ~/ttss-sim
```

> Lưu ý:
> - `| tr -d '\r'` loại ký tự `\r` của `gh.exe` trên Windows để không làm hỏng `user.email` hay biến `PR`.
> - `core.autocrlf input` giữ nguyên xuống dòng `LF` cho file `.sh`/`.py`/`.cpp`.
> - Kiểm lại `git config user.name && git config user.email`: email nên đúng `<id>+<login>@users.noreply.github.com` để commit gắn đúng nick/avatar GitHub. Nếu máy đang dùng email khác cho dự án khác thì bỏ `--global` và đặt riêng bên trong `~/ttss-sim-dien-tap`.
> - **Phân biệt 2 thư mục ngang nhau trong `~`:**
>   - `~/ttss-sim` = **kho nguồn** chứa các gói `packages/` (chỉ `pull`, **không** commit/push).
>   - `~/ttss-sim-dien-tap` = **repo làm bài** của Đức (nơi tách nhánh, chép file, commit, push, PR).
> - **Mẹo dán lệnh trong Git Bash (Mintty):** **không dùng `Ctrl + V`** — dùng **chuột phải → Paste** hoặc **`Shift + Insert`**. Dán từng cụm ngắn và **liếc cuối dòng trước khi Enter**: nếu dính ký tự **`~`** thừa (lỗi bracketed paste) thì xóa đi, tránh `git clone` tạo nhầm thư mục `~/ttss-sim~`.

---

## 2 · Đức tạo repo `ttss-sim-dien-tap` & mời An, Long (Git Bash)

**Đức chạy:**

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

*(Thay `TEN_GITHUB_AN`, `TEN_GITHUB_LONG` bằng username GitHub thật; giữ nguyên `{owner}/{repo}` và **không** thêm dấu `/` đầu `repos/...`, vì Git Bash/MSYS2 sẽ tự đổi `/repos/...` thành `C:/msys64/repos/...`.)*

- Đức tạo repo và gửi lời mời ngay được (**không cần chờ** An/Long accept mới tạo repo). Tuy nhiên An & Long **bắt buộc bấm Accept** tại link `invitations` trước khi `git push` hoặc `gh pr review --approve`.

- Khuyến nghị bật Branch Protection trên web GitHub: **Settings → Branches → Add rule** cho `main` → tick *Require a pull request before merging* và *Require approvals: 1*.
- Khi bật Branch Protection, reviewer **bắt buộc** chạy `--approve` (không chỉ comment) thì Đức mới merge được.

**An và Long:** bấm chấp nhận lời mời (email hoặc `github.com/TEN_GITHUB_DUC/ttss-sim-dien-tap/invitations`), rồi chạy trong **Git Bash**:

```bash
cd ~ && gh repo clone TEN_GITHUB_DUC/ttss-sim-dien-tap
```

---

## Trước mỗi gói

- Cập nhật gói mới nhất: `git -C ~/ttss-sim pull`
- Không sửa đè vào `DEVELOPMENT_LOG.md` vì các gói sau sẽ ghi đè bản tích lũy; việc thật mỗi người làm có thể ghi riêng vào `nhat-ky/Pxx-<ten>.md` rồi `git add nhat-ky/Pxx-<ten>.md` cùng gói đó.
- Lệnh `gh pr review` bên dưới đã có sẵn câu nhận xét mẫu sát phạm vi kiểm của từng gói (chép chạy thẳng được ngay; nếu phát hiện điểm riêng thì sửa lại cho đúng thực tế).

### Quy trình 3 nhịp an toàn (tránh lỗi P01–P02 thực tế)

**Không dán cả khối 10–15 dòng một phát.** Nếu `git switch -c` lỗi (vd nhánh đã tồn tại) hoặc bị sót khi paste, các lệnh phía dưới vẫn chạy tiếp và đẩy thẳng lên `main`.

1. **Nhịp 1 — Kéo `main`, tách nhánh & chốt tên nhánh:**
   ```bash
   git -C ~/ttss-sim pull
   cd ~/ttss-sim-dien-tap && git switch main && git pull
   git log --oneline -n 2       # phải thấy commit merge PR gói trước
   git switch -c <ten-nhanh>
   git branch --show-current    # BẮT BUỘC khác "main"
   ```
2. **Nhịp 2 — Chép gói & soi `git status`:**
   Chạy lệnh `cp -r ~/ttss-sim/packages/.../files/. .` rồi chạy `git status`.
   - Từ **P02 trở đi**, các file nền (`README.md`, `DEVELOPMENT_LOG.md`, `AI_USAGE.md`, `CHANGELOG.md`...) phải hiện ở mục **`modified`**.
   - Nếu **tất cả** file đều nằm dưới `Untracked files` → bạn đã tách nhánh từ `main` cũ chưa pull gói trước → dừng lại, xem bảng lỗi mục 4 trước khi commit.
3. **Nhịp 3 — Commit, push, PR & kiểm lại:**
   `git add ...` → `git commit -m "..."` → `git push -u origin HEAD` → `gh pr create ...`. Mở link PR vừa tạo (hoặc `gh pr view`) xác nhận: `OPEN`, `MERGEABLE`, đúng danh sách file và đúng nick GitHub của tác giả.

### Quy tắc Review & Merge

- **Review hiện ngay sau khi Submit** trên tab *Pull requests* (không cần đợi merge, và **không** xuất hiện trong `git log`). Nếu review trên web GitHub ở tab *Files changed*, nhớ bấm nút xanh **Finish your review → Approve → Submit review** (để `Pending` thì người khác không thấy).
- **Không cần `git pull` trước khi merge PR** (merge chạy trên server GitHub). Đúng thứ tự là **merge PR xong (`--merge --delete-branch`) rồi mọi người mới `git switch main && git pull`**.

---

## 3 · Chuỗi lệnh tuần tự P01 → P11 (Git Bash)

### P01 · Khung repo và bài A1

**Đức làm:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/init-a1-duc
cp -r ~/ttss-sim/packages/wave-1_v0.1.0/P01_duc_init-a1/files/. .
git status && git diff --stat
# (Máy không có WSL: bỏ qua build.sh/test_a1; đọc nhanh src/a1_dotproduct/ trước khi commit.)
git add .gitignore README.md PLAN.md ARCHITECTURE.md TEAM_ROLES.md PROJECT_ROADMAP.md DEVELOPMENT_LOG.md AI_USAGE.md CONTRIBUTIONS.md CHANGELOG.md TEST_REPORT.md SIMULATION.md scripts/build.sh
git commit -m "chore(init): dung khung repo, chot hop dong PCAM va build.sh cho A1"
git add src/a1_dotproduct/ tests/test_a1.cpp tests/test_a1_cli.py
git commit -m "feat(a1): cai dat tich vo huong double seq+omp va bo test A1"
git push -u origin HEAD
gh pr create --base main \
  --title "[P01] feat(a1): khung repo, hợp đồng PCAM và bài A1 seq+omp" \
  --body $'Khởi tạo khung repo, build.sh (A1), cài đặt A1 double seq+omp và test.\n\nĐã kiểm: git status/diff trên Git Bash (Windows không WSL); test C++ chạy ở WSL của Long.\nReviewer (An): kiểm src/a1_dotproduct/* và ngưỡng sai số hỗn hợp.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/init-a1-duc --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff src/a1_dotproduct/* va tests/test_a1*: reduction(+:sum) va nguong sai so hon hop atol+rtol*|ref| ro rang (chi doc diff tren Git Bash, chua chay test C++), OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/init-a1-duc --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
```

---

### P02 · Script sinh dữ liệu

**Long làm** *(ưu tiên chạy trong WSL theo `HUONG-DAN-DIEN-TAP.md` để chạy đủ 8 ca `gen_data.py`; nếu chạy Git Bash thuần thì dùng khối dưới)*:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/gen-data-long
cp -r ~/ttss-sim/packages/wave-1_v0.1.0/P02_long_gen-data/files/. .
git status && git diff --stat
# (Chạy thử 8 ca size=11, seed=42 trong WSL nếu dùng Windows thuần.)
# Nếu có tự ghi kết quả vào TEST_REPORT.md thì thêm TEST_REPORT.md vào git add bên dưới.
git add scripts/gen_data.py README.md DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
git commit -m "feat(data): them script gen_data.py sinh wordlist tong hop theo seed"
git push -u origin HEAD
gh pr create --base main \
  --title "[P02] feat(data): script gen_data.py sinh wordlist theo seed" \
  --body $'Thêm scripts/gen_data.py sinh dữ liệu tổng hợp (4 vị trí x SHA-1/MD5), kiểm duy nhất hash và chống ghi đè.\n\nĐã kiểm: 8/8 ca size=11, seed=42.\nReviewer (Đức): kiểm vị trí từ đích và đóng Wave 1 (tag v0.1.0).'
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/gen-data-long --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff scripts/gen_data.py: du 4 vi tri first/mid/last/none x SHA-1/MD5, co kiem duy nhat hash va chong ghi de, OK merge va gan tag v0.1.0."
```

**Đức merge & gắn tag `v0.1.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/gen-data-long --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.1.0 -m "v0.1.0: A1 va gen_data"
git push origin v0.1.0
```

---

### P03 · A2 bản tuần tự

**An làm:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/a2-seq-an
cp -r ~/ttss-sim/packages/wave-2_v0.2.0/P03_an_a2-seq/files/. .
git status && git diff --stat
# (Máy không có WSL: bỏ qua build.sh/test_a2; đọc nhanh src/a2_dict/main.cpp và LICENSE.)
git add src/vendor/hashlib/
git commit -m "chore(vendor): tich hop Cra3z/hashlib 1.1.2 (MIT) kem LICENSE va SOURCE"
# (Tự sửa README.md / TEST_REPORT.md nếu muốn ghi kèm.)
git add src/a2_dict/main.cpp scripts/build.sh tests/test_a2.py DEVELOPMENT_LOG.md AI_USAGE.md CHANGELOG.md
git commit -m "feat(a2): cai dat loi A2 tuan tu (SHA-1/MD5, stream/memory) va test_a2 seq"
git push -u origin HEAD
gh pr create --base main \
  --title "[P03] feat(a2): tích hợp hashlib (MIT) và A2 tuần tự" \
  --body $'Nhúng Cra3z/hashlib 1.1.2 (MIT), cài đặt A2 bản seq (SHA-1/MD5, stream/memory) và test_a2.py.\n\nĐã kiểm: git status/diff trên Git Bash; build/test C++ xác nhận ở WSL của Long.\nReviewer (Đức, Long): kiểm giao diện key=value và đọc theo lô.'
```

**Đức hoặc Long review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/a2-seq-an --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff src/vendor/hashlib (du LICENSE/SOURCE.md), src/a2_dict/main.cpp ban seq va tests/test_a2.py: giao dien key=value va doc theo lo ro rang, OK merge va gan tag v0.2.0."
```

**Đức merge & gắn tag `v0.2.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/a2-seq-an --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.2.0 -m "v0.2.0: A2 tuan tu"
git push origin v0.2.0
```

---

### P04 · A2 song song

**An làm:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/a2-omp-an
cp -r ~/ttss-sim/packages/wave-3_v0.3.0/P04_an_a2-omp/files/. .
git status && git diff --stat
# (Máy không có WSL: đọc diff OpenMP/atomic/critical trong src/a2_dict/main.cpp.)
git add src/a2_dict/main.cpp tests/test_a2.py DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "feat(a2): song song hoa OpenMP schedule(runtime), atomic early-exit, timeout va trace"
git push -u origin HEAD
gh pr create --base main \
  --title "[P04] feat(a2): song song hóa A2 với OpenMP, atomic early-exit, timeout và trace" \
  --body $'Thêm OpenMP schedule(runtime), cờ atomic early-exit, critical(a2_result), --timeout, --trace và mở rộng test_a2.py.\n\nĐã kiểm: git status/diff trên Git Bash; build/test xác nhận ở WSL của Long.\nReviewer (Đức): kiểm ngữ nghĩa scan_complete, timed_out và trace.'
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/a2-omp-an --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff OpenMP schedule(runtime), atomic early-exit, critical(a2_result), --timeout va --trace trong src/a2_dict/main.cpp (chi doc diff tren Git Bash), OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/a2-omp-an --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
```

---

### P05 · Bộ đo

**Long làm** *(chạy test `test_bench.py`, `test_plot_bench.py` trong WSL theo `HUONG-DAN-DIEN-TAP.md`)*:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/bench-long
cp -r ~/ttss-sim/packages/wave-3_v0.3.0/P05_long_bench-suite/files/. .
git status && git diff --stat
# (Chạy build.sh, test_bench.py, test_plot_bench.py trong WSL.)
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
PR=$(gh pr list --head feat/bench-long --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff scripts/run_bench.py (schema 23 cot, xac minh target_pos doc lap), plot_bench.py, plot_trace.py va tests/test_bench*, OK merge va gan tag v0.3.0."
```

**Đức merge & gắn tag `v0.3.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/bench-long --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v0.3.0 -m "v0.3.0: A2 OpenMP va bo do"
git push origin v0.3.0
```

---

### P06 · Test cạnh biên: cố ý ĐỎ (KHÔNG tạo PR)

**Long làm** *(chạy `python3 tests/test_a2.py` trong WSL để thấy đúng 3 test FAIL tái hiện 4 lỗi thật)*:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c fix/a2-edge
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P06_long_a2-edge-tests/files/. .
git status && git diff --stat
git add tests/test_a2.py DEVELOPMENT_LOG.md
git commit -m "test(a2): tai hien loi UTF-8 khoi 64B, dong >1MiB, CR cuoi file va timeout nan"
git push -u origin fix/a2-edge
```

**Không** tạo PR và không merge ở P06 — giữ `main` luôn xanh.

---

### P07 · Vá 4 lỗi trên chính nhánh `fix/a2-edge` của Long

**An làm:**

```bash
cd ~/ttss-sim-dien-tap && git fetch origin && git switch fix/a2-edge && git pull
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P07_an_fix-a2-edge/files/. .
git status && git diff --stat
# (Máy không có WSL: đọc diff src/a2_dict/main.cpp; Long kiểm 3 test đỏ -> xanh trong WSL.)
git add src/a2_dict/main.cpp DEVELOPMENT_LOG.md AI_USAGE.md
git commit -m "fix(a2): ep unsigned char sua loi UTF-8 64B, read_line 1MiB va xu ly CR/timeout"
git push -u origin HEAD
gh pr create --base main \
  --title "[P06-P07] fix(a2): tái hiện và vá 4 lỗi biên (UTF-8 64B, 1 MiB, CR, timeout)" \
  --body $'Commit 1 (Long): 3 test cạnh biên tái hiện 4 lỗi thật.\nCommit 2 (An): ép const unsigned char*, read_line 1 MiB, xử lý CR EOF và parse_timeout.\n\nĐã kiểm: git diff trên Git Bash; Long xác nhận 3 test FAIL -> PASS trên WSL.\nReviewer (Long): xác nhận đúng 3 test đỏ trước đó đã xanh.'
```

**Long review** *(chạy thêm `bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py` trong WSL)*:

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head fix/a2-edge --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff 2 commit (test canh bien + ban va unsigned char*, read_line 1MiB, CR EOF, parse_timeout) va kiem test A2 tren WSL, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head fix/a2-edge --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
```

---

### P08 · Đo thật

> **Bắt buộc đo trong WSL của Long** (theo đúng mục P08 của [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md)) để có CSV thật, `results/ENV.md` và `results/run_manifest.sha256` thật. Không bịa số đo trên Windows thuần.

**Long làm** *(đo trong WSL theo mục P08 của `HUONG-DAN-DIEN-TAP.md`, tự điền `results/ENV.md` + `TEST_REPORT.md` rồi commit/PR)*:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c perf/results-long
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P08_long_results/files/. .
# (Chạy đo thật, điền results/ENV.md và TEST_REPORT.md trong WSL trước khi commit.)
git add scripts/run_bench.py results/ TEST_REPORT.md
git commit -m "perf(results): dong bo runner 1MiB, bo sung benchmark that, ENV.md va manifest SHA-256"
git push -u origin HEAD
gh pr create --base main \
  --title "[P08] perf(results): đồng bộ runner 1 MiB, đo benchmark thật và manifest SHA-256" \
  --body $'Đồng bộ kiểm tra dòng 1 MiB trong run_bench.py, thêm CSV đo thật trên máy người chạy, ENV.md, manifest SHA-256 và cập nhật TEST_REPORT.md.\n\nĐã kiểm: test_bench.py, sha256sum -c results/run_manifest.sha256.\nReviewer (An, Đức): đối chiếu số TEST_REPORT.md với CSV thô.'
```

**An hoặc Đức review:** *(lưu ý `run_manifest.sha256` chứa `build/` và `data/wordlists/` bị ignore, nên chỉ đối chiếu CSV với `TEST_REPORT.md`)*

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head perf/results-long --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
head -n 10 results/a1_bench.csv
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem head results/a1_bench.csv va diff scripts/run_bench.py, results/ENV.md, TEST_REPORT.md: so lieu khop CSV tho, OK merge."
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head perf/results-long --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
```

---

### P09 · Phát hành `v1.0.0`

`P09/files/` **không chứa** `TEST_REPORT.md` nên không sợ đè mất số đo của `P08`.

**Đức làm:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c docs/release-v1
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P09_duc_release-v1/files/. .
git status && git diff --stat
# Tự sửa CONTRIBUTIONS.md cho đúng việc từng người đã thật sự làm trước khi commit.
git add README.md CHANGELOG.md CONTRIBUTIONS.md
git commit -m "docs(release): dong bo tai lieu, cap nhat CONTRIBUTIONS va chot v1.0.0"
git push -u origin HEAD
gh pr create --base main \
  --title "[P09] docs(release): nghiệm thu clean build và phát hành v1.0.0" \
  --body $'Cập nhật README/CHANGELOG/CONTRIBUTIONS và giữ nguyên số đo P08.\n\nĐã kiểm: git status/diff trên Git Bash; Long chạy clean build + test trên WSL.\nReviewer (An): kiểm đồng bộ tài liệu trước khi gắn tag v1.0.0.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head docs/release-v1 --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff README.md, CHANGELOG.md va CONTRIBUTIONS.md: tai lieu dong bo va giu nguyen so do P08, OK merge va gan tag v1.0.0."
```

**Đức merge & gắn tag `v1.0.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head docs/release-v1 --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.0.0 -m "v1.0.0: A1, A2 OpenMP, va loi bien, bo do"
git push origin v1.0.0
```

---

### P10 · Vá sau phát hành (`v1.0.1`)

> **Long chạy test + `extra_bench.sh` trong WSL** (theo mục P10 của [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md)), ghi số vào `TEST_REPORT.md` và `results/ENV.md`, rồi commit/PR:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c fix/post-release-long
cp -r ~/ttss-sim/packages/wave-5_v1.0.1/P10_long_tech-fixes/files/. .
# (Chạy build.sh, đủ bộ test, extra_bench.sh và cập nhật TEST_REPORT.md + results/ENV.md trong WSL trước khi commit.)
git add src/a2_dict/main.cpp tests/test_a2.py
git commit -m "fix(a2): alignas(64) cho Trace; tu choi --trace da ton tai truoc khi quet (+test)"
git add scripts/run_bench.py scripts/summarize.py scripts/plot_svg.py scripts/extra_bench.sh
git commit -m "perf(bench): chay xen ke cac cau hinh; them summarize.py, plot_svg.py, extra_bench.sh"
git add README.md CHANGELOG.md AI_USAGE.md .gitignore TEST_REPORT.md results/
git commit -m "docs(results): do lai xen ke + thi nghiem bo sung, cap nhat bao cao v1.0.1"
git push -u origin HEAD
gh pr create --base main \
  --title "[P10] fix(post-release): alignas(64) Trace, fail-fast trace, runner xen kẽ và v1.0.1" \
  --body $'Commit 1: alignas(64) cho Trace + từ chối --trace đã tồn tại trước khi quét (+test mới).\nCommit 2: runner chạy xen kẽ, thêm summarize.py, plot_svg.py, extra_bench.sh.\nCommit 3: đo lại xen kẽ + cập nhật tài liệu v1.0.1.\n\nĐã kiểm: build.sh, 5 bộ test, summarize.py --self-check.\nReviewer (An): kiểm diff src/a2_dict/main.cpp và tests/test_a2.py.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head fix/post-release-long --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff alignas(64) cho Trace, fail-fast --trace trong src/a2_dict/main.cpp, runner xen ke va tai lieu v1.0.1, OK merge va gan tag v1.0.1."
```

**Đức merge & gắn tag `v1.0.1`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head fix/post-release-long --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.0.1 -m "v1.0.1: va ky thuat sau phat hanh va do lai"
git push origin v1.0.1
```

---

### P11 · Bộ đo 12 CPU ext4, kiểm chứng giả thuyết và demo (`v1.1.0`)

> **Long chạy kiểm thử trong WSL** (theo mục P11 của [HUONG-DAN-DIEN-TAP.md](HUONG-DAN-DIEN-TAP.md)), rồi commit/PR:

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c feat/p12-ext4-tools-long
cp -r ~/ttss-sim/packages/wave-6_v1.1.0/P11_long_p12-ext4-tools/files/. .
# (Chạy bash -n, py_compile, build.sh, đủ bộ test, demo.sh, exp_malloc trong WSL trước khi commit.)
git add scripts/run_bench.py scripts/extra_bench.sh scripts/bench_p12.sh scripts/check_p12.sh scripts/bench_extra.py scripts/exp_malloc.cpp
git commit -m "feat(bench): bo sung bench_p12, check_p12, bench_extra va alias --repeats"
git add scripts/demo.sh data/sample/mid_100.txt
git commit -m "feat(demo): them demo.sh va du lieu mau mid_100.txt"
git add README.md CHANGELOG.md AI_USAGE.md DEVELOPMENT_LOG.md CONTRIBUTIONS.md
git commit -m "docs(release): cap nhat tai lieu len v1.1.0"
git push -u origin HEAD
gh pr create --base main \
  --title "[P11] feat(bench): bộ đo p=1..12 trên ext4, kiểm chứng giả thuyết, demo.sh và v1.1.0" \
  --body $'Thêm bench_p12.sh, check_p12.sh, bench_extra.py, exp_malloc.cpp, demo.sh, data/sample/mid_100.txt; thêm alias --repeats và bỏ hardcode --max-p 4.\n\nĐã kiểm: bash -n, py_compile, build.sh, đủ bộ test, demo.sh, exp_malloc.\nReviewer (An): kiểm diff run_bench.py/extra_bench.sh.'
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch
PR=$(gh pr list --head feat/p12-ext4-tools-long --json number -q '.[0].number' | tr -d '\r')
gh pr checkout "$PR"
gh pr diff "$PR"
gh pr review "$PR" --approve -b "Da xem diff bench_p12.sh, check_p12.sh, bench_extra.py, exp_malloc.cpp, demo.sh, data/sample/mid_100.txt va tai lieu v1.1.0, OK merge va gan tag v1.1.0."
```

**Đức merge & gắn tag `v1.1.0`:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
PR=$(gh pr list --head feat/p12-ext4-tools-long --json number -q '.[0].number' | tr -d '\r')
gh pr merge "$PR" --merge --delete-branch
git pull
git tag -a v1.1.0 -m "v1.1.0: bo do p=1..nproc ext4, kiem chung gia thuyet va demo"
git push origin v1.1.0
```

---

## 4 · Kiểm tra khi xong & xử lý lỗi hay gặp trên Windows Git Bash

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git log --first-parent --oneline main
git tag -l
diff -rq --exclude=.git --exclude=build --exclude=wordlists --exclude=results --exclude=nhat-ky --exclude=__pycache__ --exclude=.venv . ~/ttss-sim/release
```

| Lỗi | Cách xử lý |
|---|---|
| `gh: command not found` sau khi `winget install` | Đóng hẳn Git Bash & PowerShell rồi mở lại để nạp `PATH` mới. |
| `gh auth login` bị treo / lỗi TTY trong Git Bash | Chạy `gh auth login` trong **PowerShell Windows**, xong quay lại Git Bash dùng bình thường. |
| `gh pr review` / `merge` báo không tìm thấy PR hoặc có ký tự lạ | Thiếu `\| tr -d '\r'` sau `$(gh pr list ...)` — chép đúng lệnh trong file này. |
| `403` / `Permission denied` khi push | Chưa bấm chấp nhận lời mời collaborator, hoặc `gh auth status` đang sai tài khoản. |
| `gh pr merge` bị chặn dù đã review | Nếu bật Branch Protection, reviewer phải dùng `--approve`, không chỉ comment. |
| `warning: LF will be replaced by CRLF` | Quên chạy `git config --global core.autocrlf input` trước khi clone/commit. |
| `head branch "main" is the same as base branch "main", cannot create a pull request` | Lỡ commit/push thẳng lên `main` (do sót/lỗi `git switch -c`). Nếu `main` chưa chặn force-push và chưa ai pull: `git switch -C <ten-nhanh> && git push -u origin <ten-nhanh>`, rồi `git switch main && git reset --hard <sha_truoc_do> && git push --force-with-lease origin main`, rồi `git switch <ten-nhanh>` và chạy `gh pr create`. |
| `cp: cannot stat '~/ttss-sim/...'` hoặc `ls ~/ttss-sim` báo không có nhưng `git clone` báo `already exists` | Dính dấu `~` cuối dòng khi paste tạo `~/ttss-sim~`, hoặc lệnh clone gãy dòng chui vào `~/ttss-sim-dien-tap/ttss-sim`. Kiểm bằng `ls -dQ ~/*ttss*`; đổi tên bằng `mv ~/'ttss-sim~' ~/ttss-sim` (hoặc `mv ~/ttss-sim-dien-tap/ttss-sim ~/ttss-sim`). |
| Sau `cp` (từ P02 trở đi) thấy toàn bộ file đều là `Untracked`, không có `modified` | Tách nhánh khi `main` chưa có PR gói trước. **Trước khi commit**, chạy: `git clean -fd && git switch main && git pull && git switch -C <ten-nhanh>` rồi `cp` lại gói. |
| Reviewer bảo đã review trên web nhưng PR vẫn 0 review | Comment đang kẹt ở `Pending`. Vào tab *Files changed* → bấm **Finish your review → Approve → Submit review** (review lưu trên tab PR, không hiện trong `git log`). |
| `gh api -X PUT /repos/...` báo 404 hoặc đổi thành `C:/msys64/repos/...` | Bỏ dấu `/` đầu tiên: dùng `repos/{owner}/{repo}/collaborators/<USER> -f permission=push`. |
