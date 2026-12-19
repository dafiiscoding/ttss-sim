# P08 — Wave 4 (`v1.0.0`) · Long (`20237354`)
**Nhiệm vụ:** Đồng bộ giới hạn đọc dòng 1 MiB trong `scripts/run_bench.py`, chạy benchmark thật trên môi trường đo, lưu `results/ENV.md`, `results/*.csv` và manifest `results/run_manifest.sha256`.

## 1. Điều kiện trước khi làm
- Chờ nhánh `fix/a2-edge` (`P06` + `P07`) merge vào `main`: `git switch main && git pull`.

## 2. Nhánh Git cần tạo
```bash
git switch -c perf/results-long
```

## 3. Lệnh đo thật & tạo manifest SHA-256 (chạy trong WSL2 / Linux)
> **Nguyên tắc trung thực:** Không tạo số liệu giả — chỉ commit CSV sinh ra từ lệnh chạy thật dưới đây.
```bash
bash scripts/build.sh
python3 tests/test_bench.py

# Sinh wordlist chuẩn theo seed 42 (3 kích thước cho ca `none`, thêm `mid` cho ca early-exit)
python3 scripts/gen_data.py --size 10000 --seed 42 --position none --algo sha1 --output data/wordlists/none_10000.txt
python3 scripts/gen_data.py --size 100000 --seed 42 --position none --algo sha1 --output data/wordlists/none_100000.txt
python3 scripts/gen_data.py --size 1000000 --seed 42 --position none --algo sha1 --output data/wordlists/none_1000000.txt
python3 scripts/gen_data.py --size 100000 --seed 42 --position mid --algo sha1 --output data/wordlists/mid_100000.txt

# Chạy benchmark thật (>=5 lượt/cấu hình); file output đã tồn tại sẽ bị từ chối -> xóa/đổi tên trước nếu chạy lại
python3 scripts/run_bench.py --kind a1 --sizes 100000,1000000,10000000 --runs 5 --output results/a1_bench.csv

# A2 - speedup thuần: ca `none`, early-exit off, 3 kích thước (cùng khối lượng việc giữa seq và omp)
T=c67107001ddb0dc5c063ada5f61015ef194d8ad4   # sha1 của từ đích, gen_data.py in ra ở dòng target_hash=
for n in 10000 100000 1000000; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/none_${n}.txt --target $T --algo sha1 \
    --target-pos none --early-exit off --sched static --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_none_${n}_static.csv
done

# A2 - so sánh scheduler trên cùng dataset
for s in dynamic guided; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/none_100000.txt --target $T --algo sha1 \
    --target-pos none --early-exit off --sched $s --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_none_100000_${s}.csv
done

# A2 - hiệu ứng early-exit (luôn báo kèm cột items_checked, không gọi là speedup thuần)
for e in on off; do
  python3 scripts/run_bench.py --kind a2 --wordlist data/wordlists/mid_100000.txt --target $T --algo sha1 \
    --target-pos mid --early-exit $e --sched dynamic --chunk 64 --input-mode memory --runs 5 \
    --output results/a2_mid_100000_early-${e}.csv
done
# Điền thông số máy vào results/ENV.md

# Khóa manifest SHA-256 cho source, binary, scripts và wordlist
# Lưu ý: build/ và data/wordlists/ nằm trong .gitignore nên binary và wordlist KHÔNG được commit.
# Manifest chỉ kiểm được trên máy đã đo; người khác kiểm bằng cách build lại + sinh lại wordlist theo
# đúng lệnh gen_data.py ở trên rồi so dòng hash của wordlist/source (dòng hash binary có thể lệch do khác compiler).
sha256sum build/a1 build/a2 src/a1_dotproduct/* src/a2_dict/main.cpp scripts/build.sh scripts/gen_data.py scripts/run_bench.py data/wordlists/*.txt > results/run_manifest.sha256
sha256sum -c results/run_manifest.sha256
```

## 4. Commit gợi ý
```bash
git add scripts/run_bench.py results/ENV.md results/*.csv results/run_manifest.sha256 TEST_REPORT.md
git commit -m "perf(results): dong bo runner 1MiB, bo sung benchmark that, ENV.md va manifest SHA-256"
```

> **Lưu ý:** `TEST_REPORT.md`, các CSV và `run_manifest.sha256` không có trong `files/`: chúng được tạo ra từ lượt đo thật. Ghi số vào `TEST_REPORT.md` từ CSV, không gõ từ trí nhớ.

## 5. Review chéo
- **An & Đức** đối chiếu số liệu trong `TEST_REPORT.md` khớp 100% với CSV thô -> merge vào `main`.
