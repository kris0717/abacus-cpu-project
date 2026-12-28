# ABACUS CPU PW benchmark

Baseline: `/home/cuikaiqi/repo/experiment/abacus-baseline/build/abacus_pw_para` (sha256 `5c679a47f8d6…`)
Candidate: `/home/cuikaiqi/repo/experiment/abacus-develop/build/abacus_pw_para` (sha256 `fac0576f7370…`)

| case | OMP | baseline median (s) | candidate median (s) | wall speed-up | veff_pw speed-up | energy error (eV) |
|---|---:|---:|---:|---:|---:|---:|
| Si2_80Ry_6k | 1 | 8.035 | 7.566 | 1.0673 | 1.0827 | 0.00e+00 |
| Si2_80Ry_6k | 2 | 5.511 | 5.176 | 1.0648 | 1.0907 | 0.00e+00 |
| Si2_80Ry_6k | 4 | 4.618 | 4.229 | 1.0958 | 1.122 | 1.99e-13 |
| Si8_60Ry_4k | 1 | 24.539 | 23.018 | 1.0748 | 1.106 | 0.00e+00 |
| Si8_60Ry_4k | 2 | 17.087 | 15.613 | 1.0944 | 1.1276 | 0.00e+00 |
| Si8_60Ry_4k | 4 | 17.783 | 14.210 | 1.2514 | 1.3567 | 3.41e-13 |
| Si8_gamma | 1 | 3.383 | 3.203 | 1.0586 | 1.1111 | 0.00e+00 |
| Si8_gamma | 2 | 2.510 | 2.344 | 1.0722 | 1.102 | 0.00e+00 |
| Si8_gamma | 4 | 2.695 | 2.281 | 1.1606 | 1.3261 | 1.59e-12 |
