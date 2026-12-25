#!/usr/bin/env bash
# Bằng chứng kèm theo đợt đo p=12: (1) vì sao một số lượt chậm, (2) TSan ở 8 và 12 luồng.
# Dùng:  bash scripts/check_p12.sh results/p12_<giờ>     (ghi slow_runs.csv và check.txt, không ghi đè)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:?thieu thu muc ket qua}
[ -d "$OUT" ] && [ ! -e "$OUT/check.txt" ] && [ ! -e "$OUT/slow_runs.csv" ] || { echo "can thu muc da co va chua kiem: $OUT" >&2; exit 1; }
export PYTHONDONTWRITEBYTECODE=1
TMP=$(mktemp -d)
T=c67107001ddb0dc5c063ada5f61015ef194d8ad4

[ -x build/a1 ] && [ -x build/a2 ] || bash scripts/build.sh
mkdir -p data/wordlists
[ -f data/wordlists/none_100000.txt ] || python3 scripts/gen_data.py --size 100000 --seed 42 \
  --position none --algo sha1 --output data/wordlists/none_100000.txt >/dev/null

{ echo "# $(date -u '+%F %T UTC') nproc=$(nproc)"
python3 - "$OUT/slow_runs.csv" "$TMP/trace.csv" <<'PY'
import csv, os, random, statistics, subprocess, sys
out, trace = sys.argv[1:]
base = {'OMP_PROC_BIND': 'true', 'OMP_PLACES': 'cores'}
cases = {'p12 cores': (12, base), 'p12 threads': (12, {**base, 'OMP_PLACES': 'threads'}),
         'p12 khong ghim': (12, {'OMP_PROC_BIND': 'false'}), 'p12 passive': (12, {**base, 'OMP_WAIT_POLICY': 'passive'}),
         'p11 cores': (11, base), 'p8 cores': (8, base), 'p6 cores': (6, base)}
rows = []
random.seed(1)
for run in range(1, 41):
    for name in random.sample(list(cases), len(cases)):   # xen ke de troi thoi gian chia deu
        p, extra = cases[name]
        if os.path.exists(trace):
            os.remove(trace)
        env = {k: v for k, v in os.environ.items() if not k.startswith('OMP_')} | extra
        stdout = subprocess.run(['build/a2', '--wordlist', 'data/wordlists/none_100000.txt', '--target',
            'c67107001ddb0dc5c063ada5f61015ef194d8ad4', '--threads', str(p), '--sched', 'static', '--chunk', '1',
            '--early-exit', 'off', '--input-mode', 'memory', '--trace', trace],
            env=env, capture_output=True, text=True, check=True).stdout
        t = float(dict(line.split('=', 1) for line in stdout.splitlines())['t_compute']) * 1000
        spans = list(csv.DictReader(open(trace)))
        starts = [float(s['first_hash_start']) * 1000 for s in spans]
        busy = max(float(s['last_hash_end']) * 1000 - a for s, a in zip(spans, starts))
        rows.append([name, p, run, f'{t:.3f}', f'{max(starts) - min(starts):.3f}', f'{busy:.3f}'])
with open(out, 'x', newline='') as f:
    csv.writer(f).writerows([['kieu', 'p', 'luot', 't_compute_ms', 'lech_gio_vao_ms', 'luong_ban_lau_nhat_ms']] + rows)
print('A2 100k, static,1, 40 luot xen ke. "cham" = t_compute > 1,3 x bach phan vi 10 cua cung kieu. Trung vi (ms):')
for name in cases:
    r = [x for x in rows if x[0] == name]
    limit = 1.3 * statistics.quantiles([float(x[3]) for x in r], n=10)[0]
    for label, group in (('nhanh', [x for x in r if float(x[3]) <= limit]), ('cham', [x for x in r if float(x[3]) > limit])):
        if group:
            m = [statistics.median(float(x[i]) for x in group) for i in (3, 4, 5)]
            print(f'  {name:15} {label:5} {len(group):2}/40  t={m[0]:.2f}  lech_vao={m[1]:.2f}  ban_max={m[2]:.2f}')
PY

L=/usr/lib/llvm-18/lib
if command -v clang++ >/dev/null && [ -f $L/libarcher.so ]; then
  clang++ -std=c++17 -O1 -g -fopenmp -fsanitize=thread src/a2_dict/main.cpp -o $TMP/a2
  clang++ -std=c++17 -O1 -g -fopenmp -fsanitize=thread src/a1_dotproduct/main.cpp src/a1_dotproduct/dot.cpp -o $TMP/a1
  printf '#include <cstdio>\nint main(){long s=0;\n#pragma omp parallel for num_threads(12)\nfor(int i=0;i<100000;++i)s+=i;\nstd::printf("%%ld\\n",s);}\n' > $TMP/race.cpp
  clang++ -std=c++17 -O1 -g -fopenmp -fsanitize=thread $TMP/race.cpp -o $TMP/race
  for pos in mid none; do python3 scripts/gen_data.py --size 10000 --position $pos --output $TMP/$pos.txt >/dev/null; done
  echo 'called_from_lib:libomp.so.5' > $TMP/supp.txt
  export OMP_TOOL_LIBRARIES=$L/libarcher.so TSAN_OPTIONS="suppressions=$TMP/supp.txt ignore_noninstrumented_modules=1 exitcode=66"
  n=0; ok=0; reports=0
  one() { local rc=0 o; o=$(setarch -R "$@" 2>&1) || rc=$?; n=$((n+1)); [ $rc -eq 0 ] && ok=$((ok+1))
          reports=$((reports + $(grep -c 'WARNING: ThreadSanitizer' <<<"$o" || true))); }
  for p in 8 12; do
    for f in mid none; do for s in static dynamic guided; do for e in on off; do for m in memory stream; do
      one $TMP/a2 --wordlist $TMP/$f.txt --target $T --threads $p --sched $s --early-exit $e --input-mode $m
    done; done; done; done
    one $TMP/a1 100000 $p 42 omp
  done
  echo "TSan (clang + Archer), p=8 va 12: chay=$n exit0=$ok bao_cao=$reports"
  control=$(setarch -R $TMP/race 2>&1 | grep -c 'WARNING: ThreadSanitizer' || true)
  echo "Doi chung race co y (s+=i, 12 luong): bao_cao=$control (phai > 0)"
else
  echo "TSan: bo qua (khong co clang++ hoac libarcher)"
fi
} > "$OUT/check.txt"
cat "$OUT/check.txt"
