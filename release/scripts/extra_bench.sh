#!/usr/bin/env bash
# Reproduces the 2026-12-19 batch (TEST_REPORT.md sections 2-3 "19/12" columns and section 5).
# Run from the repo root after `bash scripts/build.sh`. Takes ~7 minutes on 4 CPUs.
# Usage: bash scripts/extra_bench.sh results/<YYYY-MM-DD>     (the folder must not exist yet)
set -euo pipefail
OUT=${1:?usage: bash scripts/extra_bench.sh <new output folder>}
[ -e "$OUT" ] && { echo "refuse: $OUT already exists" >&2; exit 1; }
mkdir -p "$OUT" build
TMP=$(mktemp -d build/extra.XXXXXX)
WL=data/wordlists
SHA1=c67107001ddb0dc5c063ada5f61015ef194d8ad4   # sha1 of the fixed target word (gen_data.py)
MD5=1a0b48be7dee2b35a3b362e331f0026f            # md5 of the same word
MAX_P=${MAX_P:-$(nproc)}
export OMP_PROC_BIND=true

gen() {  # position algo size
  local f=$WL/$1_$2_$3.txt
  [ -f "$f" ] || python3 scripts/gen_data.py --size "$3" --seed 42 --position "$1" --algo "$2" --output "$f" >/dev/null
}
for p in none first mid last; do gen $p sha1 100000; done
gen none md5 100000; gen none sha1 1000000
a2() { python3 scripts/run_bench.py --kind a2 --target-pos none --sched static --chunk 64 "$@"; }

echo "== 1. Repeat of the main set, interleaved, 10 runs"
python3 scripts/run_bench.py --kind a1 --sizes 2000000,10000000,40000000 --threads 1,2,4 --runs 10 --output $OUT/a1_interleaved_r10.csv
a2 --wordlist $WL/none_md5_100000.txt --target $MD5 --algo md5 --threads 1,2,4 --runs 10 --output $OUT/a2_100k_md5_static64_interleaved_r10.csv
a2 --wordlist $WL/none_sha1_100000.txt --target $SHA1 --threads 1,2,4 --runs 10 --output $OUT/a2_100k_static64_interleaved_r10.csv
a2 --wordlist $WL/none_sha1_100000.txt --target $SHA1 --input-mode stream --threads 1,2,4 --runs 10 --output $OUT/a2_100k_stream_static64_interleaved_r10.csv
a2 --wordlist $WL/none_sha1_1000000.txt --target $SHA1 --threads 1,2,4 --runs 10 --output $OUT/a2_1M_static64_interleaved_r10.csv

echo "== 2. More threads than CPUs; three schedules"
python3 scripts/run_bench.py --kind a1 --sizes 40000000 --threads 1,2,4,8,16 --runs 5 --output $OUT/a1_40M_threads_1-16.csv
a2 --wordlist $WL/none_sha1_100000.txt --target $SHA1 --threads 1,2,4,8,16 --runs 5 --output $OUT/a2_100k_static64_threads_1-16.csv
for s in dynamic guided; do
  python3 scripts/run_bench.py --kind a2 --wordlist $WL/none_sha1_100000.txt --target $SHA1 --target-pos none --sched $s --chunk 64 --threads 1,2,4,8 --runs 5 --output $OUT/a2_100k_${s}64.csv
  python3 scripts/run_bench.py --kind a2 --wordlist $WL/none_sha1_1000000.txt --target $SHA1 --target-pos none --sched $s --chunk 64 --threads 1,2,4 --runs 5 --output $OUT/a2_1M_${s}64.csv
done

echo "== 3. Early-exit on: target first/mid/last; mid again with one contiguous block per thread"
for pos in first mid last; do
  python3 scripts/run_bench.py --kind a2 --wordlist $WL/${pos}_sha1_100000.txt --target $SHA1 --target-pos $pos --sched static --chunk 64 --early-exit on --threads 1,2,4 --runs 5 --output $OUT/a2_100k_${pos}_early_on.csv
done
python3 scripts/run_bench.py --kind a2 --wordlist $WL/mid_sha1_100000.txt --target $SHA1 --target-pos mid --sched static --chunk 25000 --early-exit on --threads 1,2,4 --runs 5 --output $OUT/a2_100k_mid_early_on_static_blocks.csv

echo "== 4. False sharing: --trace with/without alignas(64), plus no trace (1M sha1, 4 threads, 20 rounds, order rotated)"
sed 's/struct alignas(64) Trace/struct Trace/' src/a2_dict/main.cpp > $TMP/a2_noalign.cpp
[ "$(grep -c 'struct Trace {' $TMP/a2_noalign.cpp)" = 1 ] || { echo "sed did not remove alignas" >&2; exit 1; }
g++ -std=c++17 -O3 -fopenmp -Wall -Wextra -I src/a2_dict $TMP/a2_noalign.cpp -o $TMP/a2_noalign
echo "round,build,t_compute,checked" > $OUT/trace_alignas_ab_r20.csv
ab() {  # name binary trace(0|1)
  local extra=(); [ "$3" = 1 ] && extra=(--trace $TMP/$1_$r.csv)
  kv=$(OMP_PLACES=cores $2 --wordlist $WL/none_sha1_1000000.txt --target $SHA1 --variant omp --threads 4 --sched static --chunk 64 --input-mode memory --early-exit off "${extra[@]}")
  echo "$r,$1,$(echo "$kv" | sed -n 's/^t_compute=//p'),$(echo "$kv" | sed -n 's/^checked=//p')" >> $OUT/trace_alignas_ab_r20.csv
}
for r in $(seq 1 20); do
  case $((r % 3)) in
    0) ab aligned ./build/a2 1; ab noalign $TMP/a2_noalign 1; ab notrace ./build/a2 0;;
    1) ab noalign $TMP/a2_noalign 1; ab notrace ./build/a2 0; ab aligned ./build/a2 1;;
    2) ab notrace ./build/a2 0; ab aligned ./build/a2 1; ab noalign $TMP/a2_noalign 1;;
  esac
done

echo "== 5. OMP_PLACES=cores vs threads (4 threads)"
echo "bench,places,run,t_compute" > $OUT/places_cores_vs_threads.csv
for r in 1 2 3 4 5 6 7; do
  for pl in cores threads; do
    kv=$(OMP_PLACES=$pl ./build/a2 --wordlist $WL/none_sha1_1000000.txt --target $SHA1 --variant omp --threads 4 --sched static --chunk 64 --input-mode memory --early-exit off)
    echo "a2_1M,$pl,$r,$(echo "$kv" | sed -n 's/^t_compute=//p')" >> $OUT/places_cores_vs_threads.csv
    echo "a1_40M,$pl,$r,$(OMP_PLACES=$pl ./build/a1 40000000 4 42 omp | tail -1 | cut -d, -f6)" >> $OUT/places_cores_vs_threads.csv
  done
done

echo "== 6. A1 2M t_init: seq vs omp(1 thread), order flipped every round"
echo "round,first,variant,t_init" > $OUT/a1_2M_tinit_order.csv
for r in $(seq 1 20); do
  if [ $((r % 2)) -eq 0 ]; then order="seq omp"; else order="omp seq"; fi
  for v in $order; do
    echo "$r,${order%% *},$v,$(./build/a1 2000000 1 42 $v | tail -1 | cut -d, -f5)" >> $OUT/a1_2M_tinit_order.csv
  done
done

echo "== 7. Summaries and plots"
python3 scripts/summarize.py $OUT/a1_interleaved_r10.csv --max-p "$MAX_P" --out $OUT/repeat_a1_summary.md
python3 scripts/summarize.py $OUT/a2_*_interleaved_r10.csv --max-p "$MAX_P" --out $OUT/repeat_a2_summary.md
python3 scripts/summarize.py $OUT/a1_40M_threads_1-16.csv $OUT/a2_100k_static64_threads_1-16.csv $OUT/a2_*64.csv $OUT/a2_100k_*_early_on*.csv --max-p "$MAX_P" --out $OUT/extra_summary.md
python3 scripts/plot_svg.py $OUT/a1_interleaved_r10.csv --out $OUT/repeat_a1_scaling.svg --title "A1 scaling (interleaved, 10 runs)"
python3 scripts/plot_svg.py $OUT/a2_*_interleaved_r10.csv --out $OUT/repeat_a2_scaling.svg --title "A2 scaling (interleaved, 10 runs)"
python3 scripts/plot_svg.py $OUT/a2_100k_static64_threads_1-16.csv $OUT/a2_100k_dynamic64.csv $OUT/a2_100k_guided64.csv --out $OUT/sched_oversub_a2.svg --title "A2 100k sha1: static/dynamic/guided, 1-16 threads"
echo "done: $OUT"
