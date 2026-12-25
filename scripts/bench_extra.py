#!/usr/bin/env python3
"""Đợt đo bổ sung A2 (kiểm giả thuyết, tách khỏi bộ p12_*): chạy trong WSL tại thư mục dự án.
  python3 scripts/bench_extra.py            # ~8 phút trên 12 CPU; kết quả ở results/extra_<ngày_giờ>/
  io   : thời gian đọc tệp t_io thay đổi theo số luồng và chính sách chờ của OpenMP (1M từ)
  ht   : hai luồng chung một nhân vật lý có chậm hơn hai luồng ở hai nhân không (1M từ, p=2)
  skew : static/dynamic/guided khi từ dài không đều (100k từ, 10% từ dài 1000 byte, ba cách xếp)
  hw   : k tiến trình tuần tự độc lập chạy cùng lúc (không OpenMP): giới hạn do phần cứng/máy ảo
  malloc: đọc tệp khi có thêm một luồng ngủ / đã kết thúc (scripts/exp_malloc.cpp)
Các arm chạy xen kẽ theo vòng; vòng 0 là chạy nóng, không dùng khi tổng hợp."""
import csv, os, random, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
REPEATS = int(os.environ.get('REPEATS', 20))
NPROC = os.cpu_count() or 1
T = 'c67107001ddb0dc5c063ada5f61015ef194d8ad4'  # không có trong mọi danh sách dưới đây
OUT = ROOT / 'results' / time.strftime('extra_%Y%m%d_%H%M%S')
OUT.mkdir(parents=True)
BIND = {'OMP_PROC_BIND': 'true', 'OMP_PLACES': 'cores'}
COLS = ('t_io', 't_compute', 't_total', 'checked')


def ensure_wordlists():
    d = ROOT / 'data' / 'wordlists'
    d.mkdir(parents=True, exist_ok=True)
    for size in (100000, 1000000):
        path = d / f'none_{size}.txt'
        if not path.exists():
            subprocess.run(
                ['python3', 'scripts/gen_data.py', '--size', str(size), '--seed', '42',
                 '--position', 'none', '--algo', 'sha1', '--output', str(path)],
                check=True,
            )


def make_skew(n=100000, heavy=10000):
    rng = random.Random(42)
    light = [f'Coffee{i:09d}!' for i in range(n - heavy)]
    long_ = [f'Heavy{i:07d}'.ljust(1000, 'x') for i in range(heavy)]
    rng.shuffle(light)
    mixed = light + long_
    rng.shuffle(mixed)
    layouts = {'heavy_first': long_ + light, 'heavy_last': light + long_, 'heavy_spread': mixed}
    d = ROOT / 'data' / 'wordlists'
    d.mkdir(parents=True, exist_ok=True)
    for name, words in layouts.items():
        path = d / f'skew_{name}.txt'
        if not path.exists():
            path.write_text(''.join(w + '\n' for w in words), encoding='ascii', newline='\n')
    return {name: d / f'skew_{name}.txt' for name in layouts} | {'uniform': d / 'none_100000.txt'}


def run_once(words, variant, threads, sched, chunk, env, prefix=()):
    cmd = [*prefix, './build/a2', '--wordlist', str(words), '--target', T, '--algo', 'sha1', '--variant', variant,
           '--threads', str(threads), '--sched', sched, '--chunk', str(chunk), '--input-mode', 'memory',
           '--early-exit', 'off']
    out = subprocess.run(cmd, env={**os.environ, **env}, capture_output=True, text=True, check=True).stdout
    kv = dict(line.split('=', 1) for line in out.splitlines() if '=' in line)
    if kv['status'] != 'not_found' or kv['scan_complete'] != '1':
        raise RuntimeError(f'lượt đo không quét hết: {cmd} -> {kv}')
    return [kv[c] for c in COLS]


def group(name, arms):
    """arms: [(tên, hàm)]; hàm trả về danh sách các dòng giá trị (một dòng mỗi tiến trình)."""
    rows = []
    for r in range(REPEATS + 1):
        for arm, fn in arms:
            rows += [[arm, r, *vals] for vals in fn()]
        print(f'{name}: vòng {r}/{REPEATS}', flush=True)
    with open(OUT / f'{name}.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['arm', 'run', *COLS])
        w.writerows(rows)


def once(*a):
    return lambda: [run_once(*a)]


def concurrent(k, words):
    """k tiến trình tuần tự, mỗi tiến trình ghim vào một CPU, chạy cùng lúc."""
    avail = list(range(NPROC))
    evens = [c for c in avail if c % 2 == 0]
    odds = [c for c in avail if c % 2 == 1]
    cpus = (evens + odds)[:k]
    def go():
        procs = [subprocess.Popen(['taskset', '-c', str(c), './build/a2', '--wordlist', str(words), '--target', T,
                 '--algo', 'sha1', '--variant', 'seq', '--threads', '1', '--sched', 'static', '--chunk', '1',
                 '--input-mode', 'memory', '--early-exit', 'off'], stdout=subprocess.PIPE, text=True) for c in cpus]
        res = []
        for p in procs:
            kv = dict(l.split('=', 1) for l in p.communicate()[0].splitlines() if '=' in l)
            assert kv['scan_complete'] == '1' and p.returncode == 0
            res.append([kv[c] for c in COLS])
        return res
    return go


def micro(words, mode):
    def go():
        out = subprocess.run(['./build/exp_malloc', str(words), mode], capture_output=True, text=True, check=True).stdout
        kv = dict(l.split('=', 1) for l in out.splitlines())
        assert kv['n'] == '1000000'
        return [[kv['t_io'], '', '', kv['n']]]
    return go


if not (ROOT / 'build' / 'a2').exists():
    subprocess.run(['bash', 'scripts/build.sh'], check=True)
ensure_wordlists()
W1M = ROOT / 'data' / 'wordlists' / 'none_1000000.txt'
passive, active = {'OMP_WAIT_POLICY': 'passive'}, {'OMP_WAIT_POLICY': 'active'}
io_ps = [p for p in (1, 2, 3, 6, 12) if p <= NPROC]
if NPROC not in io_ps:
    io_ps.append(NPROC)
io_arms = [
    ('seq', once(W1M, 'seq', 1, 'static', 1, {})),
    ('seq_pin_cpu0', once(W1M, 'seq', 1, 'static', 1, {}, ('taskset', '-c', '0'))),
]
for p in io_ps:
    io_arms.append((f'p{p}', once(W1M, 'omp', p, 'static', 1, BIND)))
for p in (2, 6, 12):
    if p <= NPROC:
        io_arms.append((f'p{p}_passive', once(W1M, 'omp', p, 'static', 1, BIND | passive)))
io_arms.append((f'p{NPROC}_active', once(W1M, 'omp', NPROC, 'static', 1, BIND | active)))
io_arms.append((f'p{NPROC}_nobind', once(W1M, 'omp', NPROC, 'static', 1, {'OMP_PROC_BIND': 'false'})))
group('io', io_arms)

if not (ROOT / 'build' / 'exp_malloc').exists():
    subprocess.run(['g++', '-O3', '-std=c++17', '-pthread', 'scripts/exp_malloc.cpp', '-o', 'build/exp_malloc'], check=True)
group('malloc', [(m, micro(W1M, m)) for m in ('single', 'idle', 'joined')])

ht_arms = [('p1_cpu0', once(W1M, 'omp', 1, 'static', 1, {'OMP_PROC_BIND': 'true', 'OMP_PLACES': '{0}'}))]
if NPROC >= 3:
    ht_arms.append(('p2_two_cores', once(W1M, 'omp', 2, 'static', 1, {'OMP_PROC_BIND': 'true', 'OMP_PLACES': '{0},{2}'})))
if NPROC >= 2:
    ht_arms.append(('p2_one_core', once(W1M, 'omp', 2, 'static', 1, {'OMP_PROC_BIND': 'true', 'OMP_PLACES': '{0},{1}'})))
group('ht', ht_arms)

hw_ks = [k for k in (1, 2, 3, 4, 6, 8, 12) if k <= NPROC]
if NPROC not in hw_ks:
    hw_ks.append(NPROC)
group('hw', [(f'k{k}', concurrent(k, W1M)) for k in hw_ks])

skew_ps = [p for p in (6, 12) if p <= NPROC] or [NPROC]
arms = []
for layout, path in make_skew().items():
    arms.append((f'{layout}|seq|1', once(path, 'seq', 1, 'static', 1, {})))
    for p in skew_ps:
        block = -(-100000 // p)
        for label, sched, chunk in (('static_block', 'static', block), ('static_1', 'static', 1),
                                    ('dynamic_1', 'dynamic', 1), ('dynamic_64', 'dynamic', 64),
                                    ('guided_1', 'guided', 1)):
            arms.append((f'{layout}|{label}|{p}', once(path, 'omp', p, sched, chunk, BIND)))
group('skew', arms)
(OUT / 'ENV.md').write_text(
    f'# Đợt đo bổ sung {time.strftime("%F %T")}\n\nthu_muc={ROOT} he_tep={subprocess.run(["findmnt", "-no", "FSTYPE", "-T", "."], capture_output=True, text=True).stdout.strip()} REPEATS={REPEATS}\n'
    f'nproc={NPROC}\n', encoding='utf-8')
print('XONG:', OUT)
