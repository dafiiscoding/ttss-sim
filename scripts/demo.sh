#!/usr/bin/env bash
# Kịch bản demo A2: chạy bản tuần tự rồi bản OpenMP trên cùng từ điển, in speedup.
# WSL/Linux, tại thư mục dự án. Tham số: [số luồng] [số từ] [vị trí mật khẩu] [lập lịch]
#   bash scripts/demo.sh                          # mặc định nproc luồng, 1 triệu từ, quét hết, static
#   bash scripts/demo.sh 6                        # đổi số luồng
#   bash scripts/demo.sh 12 100000 first          # vị trí: first | mid | last | none
#   bash scripts/demo.sh 12 100000 none guided    # lập lịch: static | dynamic | guided
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_PROC_BIND=true OMP_PLACES=cores PYTHONDONTWRITEBYTECODE=1
p=${1:-$(nproc)} n=${2:-1000000} pos=${3:-none} sched=${4:-static}
[ -x build/a2 ] || bash scripts/build.sh
words=build/demo_${pos}_$n.txt
[ -f "$words" ] || python3 scripts/gen_data.py --size "$n" --seed 42 --position "$pos" --algo sha1 --output "$words"

run() {  # biến-thể số-luồng
  ./build/a2 --wordlist "$words" --target c67107001ddb0dc5c063ada5f61015ef194d8ad4 --algo sha1 \
    --variant "$1" --threads "$2" --sched "$sched" --chunk 1 --input-mode memory --early-exit on
}
seq_out=$(run seq 1)
omp_out=$(run omp "$p")
get() { sed -n "s/^$2=//p" <<<"$1"; }

printf '\n%s từ · mật khẩu: %s · %s,1 · SHA-1\n\n' "$n" "$pos" "$sched"
printf '%-12s %-10s %10s %12s %12s\n' ban ket-qua so-bam 'bam (ms)' 'tong (ms)'
for row in "tuan-tu:$seq_out" "$p-luong:$omp_out"; do
  out=${row#*:}
  printf '%-12s %-10s %10s %12.3f %12.3f\n' "${row%%:*}" "$(get "$out" status)" "$(get "$out" checked)" \
    "$(awk "BEGIN{print 1000*$(get "$out" t_compute)}")" "$(awk "BEGIN{print 1000*$(get "$out" t_total)}")"
done
awk "BEGIN{printf \"\nSpeedup phan bam: %.2f   ca chuong trinh: %.2f\n\", \
  $(get "$seq_out" t_compute)/$(get "$omp_out" t_compute), $(get "$seq_out" t_total)/$(get "$omp_out" t_total)}"
