# Measured results

317 tasks · 993 CLI commands per tool · 3 paired runs. Values are medians.

![Comparison of task storage and CLI resource use](comparison.svg)

| Metric | Rattletassk | Backlog.md |
|---|---:|---:|
| Files at finish | 1 | 318 |
| File changes, including creations | 974 | 974 |
| Elapsed CLI time | 5.05 s | 51.39 s |
| CPU time, user + system | 2.47 s | 65.07 s |
| Peak resident memory | 3.21 MiB | 53.88 MiB |
| Final project size | 498.6 KiB | 470.9 KiB |
| Files created | 1 | 318 |
| Existing files changed, cumulative | 973 | 656 |
| Files deleted | 0 | 0 |
| Bytes on disk, logical | 510,591 | 482,208 |
| User CPU | 1.626 s | 36.741 s |
| System CPU | 0.842 s | 28.330 s |
| CPU time / wall time, one core | 48.9% | 126.9% |
| Combined stdout and stderr | 2,800.1 KiB | 2,933.5 KiB |

## Individual runs

| Pair | CLI | Time (s) | CPU (s) | Peak RSS (MiB) | Paths changed |
|---:|---|---:|---:|---:|---:|
| 1 | Rattletassk | 5.053 | 2.469 | 3.207 | 974 |
| 1 | Backlog.md | 51.393 | 65.071 | 54.125 | 974 |
| 2 | Rattletassk | 12.105 | 2.762 | 3.215 | 974 |
| 2 | Backlog.md | 52.554 | 66.755 | 53.750 | 974 |
| 3 | Rattletassk | 4.424 | 2.392 | 3.215 | 974 |
| 3 | Backlog.md | 49.751 | 63.116 | 53.875 | 974 |

[Method and limitations](../README.md) · [Environment and hashes](environment.json)
