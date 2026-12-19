| bench | size | algo | mode | pos | early | sched | variant | thr | n | median(s) | min | max | IQR | std | speedup | eff | sp(total) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | - | seq | 1 | 10 | 0.0222 | 0.0220 | 0.0230 | 0.0002 | 0.0003 | - | - | - |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 1 | 10 | 0.0222 | 0.0221 | 0.0223 | 0.0001 | 0.0000 | 1.00 | 1.00 | 1.01 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 2 | 10 | 0.0112 | 0.0110 | 0.0113 | 0.0001 | 0.0001 | 1.99 | 0.99 | 1.14 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 4 | 10 | 0.0057 | 0.0055 | 0.0057 | 0.0000 | 0.0001 | 3.93 | 0.98 | 1.28 |
| a2 | 100000 | sha1 | memory | none | off | - | seq | 1 | 10 | 0.0450 | 0.0443 | 0.0560 | 0.0013 | 0.0040 | - | - | - |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 1 | 10 | 0.0452 | 0.0444 | 0.0539 | 0.0002 | 0.0028 | 1.00 | 1.00 | 1.03 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 2 | 10 | 0.0231 | 0.0223 | 0.0347 | 0.0014 | 0.0035 | 1.94 | 0.97 | 1.24 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 4 | 10 | 0.0115 | 0.0113 | 0.0215 | 0.0002 | 0.0030 | 3.90 | 0.97 | 1.46 |
| a2 | 100000 | sha1 | stream | none | off | - | seq | 1 | 10 | 0.0451 | 0.0445 | 0.0507 | 0.0008 | 0.0018 | - | - | - |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 1 | 10 | 0.0453 | 0.0437 | 0.0508 | 0.0044 | 0.0025 | 1.00 | 1.00 | 0.96 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 2 | 10 | 0.0231 | 0.0222 | 0.0323 | 0.0035 | 0.0033 | 1.96 | 0.98 | 1.25 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 4 | 10 | 0.0115 | 0.0112 | 0.0140 | 0.0001 | 0.0008 | 3.92 | 0.98 | 1.48 |
| a2 | 1000000 | sha1 | memory | none | off | - | seq | 1 | 10 | 0.4600 | 0.4548 | 0.4692 | 0.0092 | 0.0049 | - | - | - |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 1 | 10 | 0.4595 | 0.4472 | 0.4648 | 0.0067 | 0.0052 | 1.00 | 1.00 | 1.00 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 2 | 10 | 0.2342 | 0.2292 | 0.2497 | 0.0052 | 0.0057 | 1.96 | 0.98 | 1.27 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 4 | 10 | 0.1338 | 0.1168 | 0.1517 | 0.0114 | 0.0098 | 3.44 | 0.86 | 1.40 |

**Amdahl serial fraction f (from the largest-thread speedup, p <= --max-p):**

| bench | size | algo | mode | pos | early | sched | p | speedup@p | f |
|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | static,64 | 4 | 3.93 | 0.006 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | 4 | 3.90 | 0.009 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | 4 | 3.92 | 0.007 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | 4 | 3.44 | 0.054 |
