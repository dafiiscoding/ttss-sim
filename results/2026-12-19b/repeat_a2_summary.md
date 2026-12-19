| bench | size | algo | mode | pos | early | sched | variant | thr | n | median(s) | min | max | IQR | std | speedup | eff | sp(total) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | - | seq | 1 | 10 | 0.0223 | 0.0218 | 0.0340 | 0.0023 | 0.0044 | - | - | - |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 1 | 10 | 0.0221 | 0.0216 | 0.0314 | 0.0003 | 0.0035 | 1.01 | 1.01 | 1.01 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 2 | 10 | 0.0113 | 0.0109 | 0.0215 | 0.0012 | 0.0031 | 1.98 | 0.99 | 1.09 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 4 | 10 | 0.0058 | 0.0056 | 0.0090 | 0.0010 | 0.0013 | 3.86 | 0.97 | 1.19 |
| a2 | 100000 | sha1 | memory | none | off | - | seq | 1 | 10 | 0.0448 | 0.0445 | 0.0536 | 0.0041 | 0.0032 | - | - | - |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 1 | 10 | 0.0452 | 0.0441 | 0.0529 | 0.0015 | 0.0030 | 0.99 | 0.99 | 1.02 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 2 | 10 | 0.0226 | 0.0222 | 0.0272 | 0.0008 | 0.0015 | 1.98 | 0.99 | 1.22 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 4 | 10 | 0.0116 | 0.0113 | 0.0232 | 0.0020 | 0.0035 | 3.85 | 0.96 | 1.45 |
| a2 | 100000 | sha1 | stream | none | off | - | seq | 1 | 10 | 0.0449 | 0.0447 | 0.0527 | 0.0053 | 0.0032 | - | - | - |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 1 | 10 | 0.0451 | 0.0447 | 0.0505 | 0.0012 | 0.0019 | 1.00 | 1.00 | 0.96 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 2 | 10 | 0.0227 | 0.0225 | 0.0311 | 0.0004 | 0.0025 | 1.98 | 0.99 | 1.22 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 4 | 10 | 0.0117 | 0.0114 | 0.0137 | 0.0009 | 0.0008 | 3.82 | 0.96 | 1.44 |
| a2 | 1000000 | sha1 | memory | none | off | - | seq | 1 | 10 | 0.4461 | 0.4279 | 0.4739 | 0.0266 | 0.0162 | - | - | - |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 1 | 10 | 0.4555 | 0.4298 | 0.4754 | 0.0185 | 0.0129 | 0.98 | 0.98 | 0.99 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 2 | 10 | 0.2364 | 0.2271 | 0.2819 | 0.0222 | 0.0173 | 1.89 | 0.94 | 1.25 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 4 | 10 | 0.1267 | 0.1122 | 0.1399 | 0.0066 | 0.0082 | 3.52 | 0.88 | 1.41 |

**Amdahl serial fraction f (from the largest-thread speedup, p <= --max-p):**

| bench | size | algo | mode | pos | early | sched | p | speedup@p | f |
|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | static,64 | 4 | 3.86 | 0.012 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | 4 | 3.85 | 0.013 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | 4 | 3.82 | 0.015 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | 4 | 3.52 | 0.045 |
