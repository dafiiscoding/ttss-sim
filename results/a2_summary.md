| bench | size | algo | mode | pos | early | sched | variant | thr | n | median(s) | min | max | IQR | std | speedup | eff | sp(total) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | - | seq | 1 | 5 | 0.0182 | 0.0176 | 0.0191 | 0.0006 | 0.0005 | - | - | - |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 1 | 5 | 0.0190 | 0.0169 | 0.0208 | 0.0029 | 0.0015 | 0.96 | 0.96 | 0.98 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 2 | 5 | 0.0090 | 0.0086 | 0.0099 | 0.0011 | 0.0005 | 2.01 | 1.00 | 1.16 |
| a2 | 100000 | md5 | memory | none | off | static,64 | omp | 4 | 5 | 0.0049 | 0.0047 | 0.0072 | 0.0003 | 0.0010 | 3.72 | 0.93 | 1.13 |
| a2 | 100000 | sha1 | memory | none | off | - | seq | 1 | 5 | 0.0359 | 0.0338 | 0.0367 | 0.0012 | 0.0010 | - | - | - |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 1 | 5 | 0.0351 | 0.0347 | 0.0367 | 0.0013 | 0.0008 | 1.02 | 1.02 | 0.96 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 2 | 5 | 0.0184 | 0.0176 | 0.0190 | 0.0004 | 0.0005 | 1.96 | 0.98 | 1.24 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | omp | 4 | 5 | 0.0107 | 0.0092 | 0.0113 | 0.0008 | 0.0007 | 3.34 | 0.84 | 1.38 |
| a2 | 100000 | sha1 | stream | none | off | - | seq | 1 | 5 | 0.0352 | 0.0345 | 0.0372 | 0.0009 | 0.0010 | - | - | - |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 1 | 5 | 0.0394 | 0.0363 | 0.0396 | 0.0006 | 0.0013 | 0.89 | 0.89 | 0.89 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 2 | 5 | 0.0199 | 0.0189 | 0.0219 | 0.0014 | 0.0011 | 1.77 | 0.89 | 1.15 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | omp | 4 | 5 | 0.0104 | 0.0098 | 0.0118 | 0.0015 | 0.0008 | 3.37 | 0.84 | 1.37 |
| a2 | 1000000 | sha1 | memory | none | off | - | seq | 1 | 5 | 0.3554 | 0.3473 | 0.3682 | 0.0030 | 0.0067 | - | - | - |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 1 | 5 | 0.3643 | 0.3525 | 0.3941 | 0.0160 | 0.0152 | 0.98 | 0.98 | 0.97 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 2 | 5 | 0.1923 | 0.1828 | 0.2124 | 0.0110 | 0.0107 | 1.85 | 0.92 | 1.25 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | omp | 4 | 5 | 0.1149 | 0.1103 | 0.1193 | 0.0019 | 0.0029 | 3.09 | 0.77 | 1.38 |

**Amdahl serial fraction f (from the largest-thread speedup, p <= --max-p):**

| bench | size | algo | mode | pos | early | sched | p | speedup@p | f |
|---|---|---|---|---|---|---|---|---|---|
| a2 | 100000 | md5 | memory | none | off | static,64 | 4 | 3.72 | 0.025 |
| a2 | 100000 | sha1 | memory | none | off | static,64 | 4 | 3.34 | 0.065 |
| a2 | 100000 | sha1 | stream | none | off | static,64 | 4 | 3.37 | 0.062 |
| a2 | 1000000 | sha1 | memory | none | off | static,64 | 4 | 3.09 | 0.098 |
