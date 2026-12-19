# Làm dự án: 10 gói, lần lượt, mỗi người commit bằng tài khoản của mình

Dự án bạn sẽ dựng là repo **`ttss-sim-dien-tap`** (Đức làm chủ), bắt đầu rỗng. Repo `ttss-sim` này chỉ là kho
tài liệu và gói để chép ra. Làm **đúng thứ tự P01 → P10**; gói sau chỉ bắt đầu khi gói trước đã merge.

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

## 1 · Cài đặt, mỗi người làm một lần (trong WSL Ubuntu)

```bash
sudo apt update && sudo apt install -y git g++ python3 gh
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
gh api -X PUT 'repos/{owner}/{repo}/collaborators/TEN_GITHUB_AN'
gh api -X PUT 'repos/{owner}/{repo}/collaborators/TEN_GITHUB_LONG'
```

Thay `TEN_GITHUB_AN`, `TEN_GITHUB_LONG`; giữ nguyên `{owner}/{repo}` (gh tự điền).
Nên bật bảo vệ nhánh (miễn phí với repo công khai): **Settings → Branches → Add rule** cho `main`, chọn
*Require a pull request before merging*, *Require approvals: 1*.

**An và Long:** bấm chấp nhận lời mời (email, hoặc trang `github.com/TEN_GITHUB_DUC/ttss-sim-dien-tap/invitations`), rồi:

```bash
cd ~ && gh repo clone TEN_GITHUB_DUC/ttss-sim-dien-tap
```

## Trước mỗi gói

- `git -C ~/ttss-sim pull` để lấy gói mới nhất.
- Test không ra như ghi ở gói thì **dừng**, đừng commit; hỏi nhóm.
- Ghi việc **thật** mình làm (hỏi AI gì, bỏ gì, ai phản ứng) vào file riêng `nhat-ky/Pxx-ten.md` rồi `git add` cùng gói.
  Đừng ghi vào `DEVELOPMENT_LOG.md`: gói sau chép đè file đó.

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
gh pr create --fill --base main
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout feat/init-a1-duc
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py
gh pr diff feat/init-a1-duc
gh pr review feat/init-a1-duc --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge feat/init-a1-duc --merge --delete-branch
git switch main && git pull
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
git add scripts/gen_data.py README.md DEVELOPMENT_LOG.md AI_USAGE.md TEST_REPORT.md CHANGELOG.md
git commit -m "feat(data): them script gen_data.py sinh wordlist tong hop theo seed"
git push -u origin HEAD
gh pr create --fill --base main
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout feat/gen-data-long
bash scripts/build.sh && ./build/test_a1
for pos in first mid last none; do
  rm -f build/test_${pos}.txt build/test_${pos}_md5.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo sha1 --output build/test_${pos}.txt
  python3 scripts/gen_data.py --size 11 --seed 42 --position $pos --algo md5 --output build/test_${pos}_md5.txt
done
gh pr diff feat/gen-data-long
gh pr review feat/gen-data-long --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge và gắn tag `v0.1.0`:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge feat/gen-data-long --merge --delete-branch
git switch main && git pull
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
git add src/a2_dict/main.cpp scripts/build.sh tests/test_a2.py README.md DEVELOPMENT_LOG.md AI_USAGE.md TEST_REPORT.md CHANGELOG.md
git commit -m "feat(a2): cai dat loi A2 tuan tu (SHA-1/MD5, stream/memory) va test_a2 seq"
git push -u origin HEAD
gh pr create --fill --base main
```

**Đức hoặc Long review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout feat/a2-seq-an
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff feat/a2-seq-an
gh pr review feat/a2-seq-an --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge và gắn tag `v0.2.0`:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge feat/a2-seq-an --merge --delete-branch
git switch main && git pull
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
gh pr create --fill --base main
```

**Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout feat/a2-omp-an
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff feat/a2-omp-an
gh pr review feat/a2-omp-an --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge feat/a2-omp-an --merge --delete-branch
git switch main && git pull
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
gh pr create --fill --base main
```

**Đức hoặc An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout feat/bench-long
bash scripts/build.sh && python3 tests/test_bench.py && python3 tests/test_plot_bench.py
gh pr diff feat/bench-long
gh pr review feat/bench-long --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge và gắn tag `v0.3.0`:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge feat/bench-long --merge --delete-branch
git switch main && git pull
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
gh pr create --fill --base main
```

**Long review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout fix/a2-edge
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff fix/a2-edge
gh pr review fix/a2-edge --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge fix/a2-edge --merge --delete-branch
git switch main && git pull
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
gh pr create --fill --base main
```

**An hoặc Đức review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout perf/results-long
column -s, -t results/a1_bench.csv | head       # đối chiếu với TEST_REPORT.md
gh pr diff perf/results-long
gh pr review perf/results-long --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge perf/results-long --merge --delete-branch
git switch main && git pull
```

## P09 · Phát hành v1.0.0

**Người làm: Đức** · **Review: An** · Đọc trước: `~/ttss-sim/packages/wave-4_v1.0.0/P09_duc_release-v1/HUONG_DAN.md`

**Đức:**

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
git switch -c docs/release-v1
cp -r ~/ttss-sim/packages/wave-4_v1.0.0/P09_duc_release-v1/files/. .
git status                      # xem file nào đổi; đọc diff trước khi commit
git restore TEST_REPORT.md                   # BẮT BUỘC: bản trong gói là mẫu trống, giữ số đo thật của P08
rm -rf build/
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
python3 tests/test_bench.py && python3 tests/test_plot_bench.py
git add README.md CHANGELOG.md CONTRIBUTIONS.md TEST_REPORT.md
git commit -m "docs(release): dong bo tai lieu, cap nhat CONTRIBUTIONS va chot v1.0.0"
git push -u origin HEAD
gh pr create --fill --base main
```

Trước khi merge: sửa `CONTRIBUTIONS.md` cho đúng việc từng người **đã thật sự làm**.

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout docs/release-v1
bash scripts/build.sh && ./build/test_a1 && python3 tests/test_a1_cli.py && python3 tests/test_a2.py
gh pr diff docs/release-v1
gh pr review docs/release-v1 --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge và gắn tag `v1.0.0`:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge docs/release-v1 --merge --delete-branch
git switch main && git pull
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
gh pr create --fill --base main
```

**An review:**

```bash
cd ~/ttss-sim-dien-tap && git fetch && gh pr checkout fix/post-release-long
git fetch --tags
git checkout v1.0.0 -- src/a2_dict/main.cpp          # tạm lấy bản cũ
bash scripts/build.sh && python3 tests/test_a2.py    # đúng 1 test FAIL
git checkout HEAD -- src/a2_dict/main.cpp
bash scripts/build.sh && python3 tests/test_a2.py    # 9/9 OK
gh pr diff fix/post-release-long
gh pr review fix/post-release-long --approve -b "GHI DIEU BAN THAT SU DA KIEM"
```

**Đức merge và gắn tag `v1.0.1`:**

```bash
cd ~/ttss-sim-dien-tap
gh pr merge fix/post-release-long --merge --delete-branch
git switch main && git pull
git tag -a v1.0.1 -m "v1.0.1: va ky thuat sau phat hanh va do lai"
git push origin v1.0.1
```

## Xong: so với đáp án

```bash
cd ~/ttss-sim-dien-tap && git switch main && git pull
diff -rq --exclude=.git --exclude=build --exclude=data --exclude=results --exclude=nhat-ky --exclude=__pycache__ --exclude=.venv . ~/ttss-sim/release
git log --first-parent --oneline main
```

Chỉ được khác `TEST_REPORT.md` (số của bạn) và file bạn cố ý sửa tay.

## Kẹt thì xem

| Lỗi | Cách xử lý |
|---|---|
| `$'\r': command not found` | Đang dùng bản tải trên Windows. Clone lại **trong WSL** (`~`). |
| `403` / `Permission denied` khi push | Chưa chấp nhận lời mời, hoặc đang đăng nhập nhầm tài khoản (`gh auth status`). |
| `run_bench.py` từ chối ghi | File CSV đã có. Đổi tên file cũ; runner cố ý không ghi đè. |
| `gh pr create` báo `No commits between` | Quên `git commit`. |
| Không approve được PR | GitHub không cho tự approve PR của mình; người khác phải review. |
| Merge báo xung đột | Bạn tạo nhánh khi gói trước chưa merge. `git switch main && git pull`, tạo nhánh mới, chép lại gói. |
