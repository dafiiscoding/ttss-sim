#!/usr/bin/env bash
# Đo A1 (6 cỡ) và A2 (13 cấu hình + 2 cỡ nhỏ) với p = 1..nproc (mặc định 1..12 nếu máy có 12 CPU).
# Mỗi lần chạy tạo một thư mục mới, không ghi đè.
# WSL/Linux, tại thư mục dự án:   bash scripts/bench_p12.sh
# Đổi số luồng / số lượt:          env P=1,6,12 REPEATS=5 bash scripts/bench_p12.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_PROC_BIND=true OMP_PLACES=cores PYTHONDONTWRITEBYTECODE=1
NPROC=$(nproc)
P=${P:-$(seq -s, 1 "$NPROC")}
REPEATS=${REPEATS:-20}
OUT=results/p12_$(date +%Y%m%d_%H%M%S)
T=c67107001ddb0dc5c063ada5f61015ef194d8ad4   # SHA-1 của từ đích (gen_data.py in ra ở target_hash=)

# Giữ binary đang có; chỉ build khi chưa có.
[ -x build/a1 ] && [ -x build/a2 ] || bash scripts/build.sh
mkdir -p data/wordlists
for name in none_100 none_1000 none_10000 none_100000 none_1000000 first_100000 mid_100000 last_100000; do
  [ -f data/wordlists/$name.txt ] || python3 scripts/gen_data.py --size "${name#*_}" --seed 42 \
    --position "${name%_*}" --algo sha1 --output data/wordlists/$name.txt
done
mkdir -p results && mkdir "$OUT"
sha256sum build/a1 build/a2 src/a1_dotproduct/* src/a2_dict/main.cpp scripts/build.sh scripts/gen_data.py \
  scripts/run_bench.py data/wordlists/*.txt > "$OUT/manifest.sha256"

# Python có matplotlib: ưu tiên trong WSL, không có thì dùng Python của Windows.
PLOT=
for py in python3 python.exe; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import matplotlib' >/dev/null 2>&1; then PLOT=$py; break; fi
done
POWER=$(python.exe -c "import ctypes as c
s=(c.c_ubyte*12)(); c.windll.kernel32.GetSystemPowerStatus(s); print({0:'pin',1:'cam sac'}.get(s[0],'khong ro'))" 2>/dev/null | tr -d '\r') || POWER="khong ro"

{ echo "# Môi trường đo $(date '+%F %T')"; echo '```'
  echo "nproc=$NPROC  P=$P  REPEATS=$REPEATS  nguon=$POWER"
  echo "thu_muc=$PWD  he_tep=$(findmnt -no FSTYPE -T .)"   # 9p = o Windows (/mnt/c), doc tep cham hon nhieu
  lscpu | grep -E 'Model name|^CPU\(s\)|Thread|Core|Socket'
  free -h; uname -r; g++ --version | head -1
  echo "OMP_PROC_BIND=$OMP_PROC_BIND OMP_PLACES=$OMP_PLACES"
  echo '```'; } > "$OUT/ENV.md"

bench() {  # tên, tham số còn lại của run_bench.py
  local name=$1; shift
  echo "== $name"
  python3 scripts/run_bench.py --threads "$P" --repeats "$REPEATS" --output "$OUT/$name.csv" "$@"
}
a2() {  # tên wordlist vị-trí sched early-exit
  bench "$1" --kind a2 --wordlist data/wordlists/$2.txt --target $T --target-pos "$3" \
    --sched "$4" --chunk 1 --early-exit "$5" --input-mode memory
}
for n in 100 1000 10000 100000 1000000; do a2 a2_none_$n none_$n none static off; done
for pos in first mid last; do
  for e in off on; do a2 a2_${pos}_static_${e}_100000 ${pos}_100000 $pos static $e; done
done
a2 a2_none_static_on_100000 none_100000 none static on
for s in dynamic guided; do a2 a2_none_${s}_off_100000 none_100000 none $s off; done
# A1 đo sau cùng: chạy vài phút với mảng 1,6 GB, đo trước thì số A2 ngay sau bị chậm.
bench a1 --kind a1 --sizes 1000,10000,100000,1000000,10000000,100000000

sha256sum --quiet -c "$OUT/manifest.sha256" && echo "manifest: khớp sau khi đo"

python3 - "$OUT" <<'PY'
import csv, glob, os, statistics, sys
out = sys.argv[1]
table = [['cau_hinh', 'N', 'p', 'so_luot', 't_compute_median_s', 't_min_s', 't_max_s',
          'speedup_tinh', 'hieu_suat', 'speedup_ca_chuong_trinh']]
for path in sorted(glob.glob(out + '/a[12]*.csv')):
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    for n in sorted({int(r['size']) for r in rows}):
        def pick(variant, p, col):
            return [float(r[col]) for r in rows if int(r['size']) == n
                    and r['variant'] == variant and int(r['threads']) == p]
        seq_c, seq_t = (statistics.median(pick('seq', 1, c)) for c in ('t_compute', 't_total'))
        for p in sorted({int(r['threads']) for r in rows if r['variant'] == 'omp'}):
            t = pick('omp', p, 't_compute')
            med = statistics.median(t)
            table.append([os.path.basename(path)[:-4], n, p, len(t), f'{med:.6f}', f'{min(t):.6f}',
                          f'{max(t):.6f}', f'{seq_c / med:.2f}', f'{seq_c / med / p:.2f}',
                          f"{seq_t / statistics.median(pick('omp', p, 't_total')):.2f}"])
with open(out + '/summary.csv', 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f).writerows(table)
PY

if [ -n "$PLOT" ]; then
  for f in "$OUT"/a1.csv "$OUT"/a2_none_[0-9]*.csv "$OUT"/a2_none_dynamic*.csv "$OUT"/a2_none_guided*.csv; do
    "$PLOT" scripts/plot_bench.py "$f" "${f%.csv}.png"
  done
else
  echo "Không có matplotlib (WSL lẫn Windows): vẽ SVG bằng scripts/plot_svg.py."
  for f in "$OUT"/a1.csv "$OUT"/a2_none_[0-9]*.csv "$OUT"/a2_none_dynamic*.csv "$OUT"/a2_none_guided*.csv; do
    python3 scripts/plot_svg.py "$f" --out "${f%.csv}.svg" --title "$(basename "${f%.csv}")"
  done
fi
echo
echo "XONG. Kết quả ở: $OUT"
echo "  summary.csv (bảng tổng hợp) · *.csv (số đo thô) · *.png/*.svg (biểu đồ) · ENV.md · manifest.sha256"
