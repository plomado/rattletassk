# Afterlight on Linux

Rattletassk 0.4.0 candidate and Backlog.md 2.0.5 each processed **993 commands**. The median of three complete runs was **3.237 s** and **54.885 s** respectively. Both made 974 logical file changes. Rattletassk kept one file (510,591 bytes). Backlog.md kept 318 (482,208 bytes). Storage favored Backlog.md.

![Elapsed time by operation](operations.svg)

## How to read the results

Each row sums all calls of that kind within a run before taking its median. The total uses the medians of complete runs, so summing the displayed rows can give a different result. Time ratio divides Backlog.md elapsed time by Rattletassk elapsed time. The last two columns give Rattletassk first, then Backlog.md. Lower measurements are better. Peak memory uses the maximum child RSS in each group.

| Operation | Calls | Rattletassk ms | Backlog.md ms | Time ratio | CPU ms (RT / BL) | Peak MiB (RT / BL) |
|---|---:|---:|---:|---:|---:|---:|
| init | 1 | 1.48 | 22.25 | 15.06× | 0.6 / 22.5 | 0.38 / 38.38 |
| create | 317 | 694.47 | 13009.88 | 18.73× | 475.0 / 16325.4 | 3.05 / 51.75 |
| claim | 314 | 1175.07 | 19715.76 | 16.78× | 972.4 / 24860.6 | 3.34 / 52.00 |
| update | 28 | 116.02 | 1705.42 | 14.70× | 95.5 / 2138.0 | 3.34 / 52.00 |
| complete | 314 | 1174.64 | 19674.11 | 16.75× | 971.1 / 24754.7 | 3.34 / 52.25 |
| list | 13 | 50.36 | 811.16 | 16.11× | 49.2 / 1003.3 | 3.34 / 54.00 |
| detail | 6 | 18.28 | 394.17 | 21.56× | 17.7 / 488.7 | 3.32 / 51.75 |
| total | 993 | 3236.56 | 54884.88 | 16.96× | 2580.2 / 69020.8 | 3.34 / 54.00 |

## Reproduce

Run `bash bench/run.sh bin/rattletassk /tmp/afterlight-new` from the repository root with a new destination. The [recorded inputs and six samples](suite.json) include the fixture, driver, meter and binary digests. Regenerate the table or chart with `python3 bench/suite.py bench/results/0.4.0/suite.json` and optionally `--chart`.

We adapted [Quixote's benchmark method](https://quixote.sh/benchmarks/). Before retaining timings, both engines completed a separate verification run against the same 317-task reference. The driver checks titles, final statuses and each task's description, acceptance, notes and completion evidence, normalizing whitespace. Every measured pair repeats those checks. Tool order alternates. A partial run or different operation sequence fails the report. The private scratch output also retains one timing per command.

Each sample covers a fresh process per command through exit. Project inventory and verification outside the CLI are excluded. The preflight warms caches. These are standard CLI workflows. A history and a task view return different detail, and a claim in Backlog.md is a status and assignment edit. The benchmark does not certify identical semantics, contention safety, reasoning quality or time saved by a person. Two repeatable editorial workflows account for 200 tasks.

One Linux VM exposed four logical CPUs. No exclusive physical-core pinning, quiet-host guarantee, hardware scaling claim or multi-machine comparison. Session token costs are a [separate experiment](../../tokens.md).
