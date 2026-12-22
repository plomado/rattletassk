# Afterlight benchmark

[0.4.0 paired results by operation](results/0.4.0/README.md) · The original comparison follows below.

How much work does each CLI do to maintain the same customer project? This test drives two actual Linux executables in separate empty directories on the same host. No server, browser UI, Git history or CI jobs are involved.

[Agent tokens and storage](tokens.md) · [Measured results](results/README.md) · [Workload](../examples/afterlight/project.jsonl) · [Driver](compare.py) · [Resource meter](meter.c) · [Chart generator](report.py)

![Afterlight results](results/comparison.svg)

## What changed

Both engines made 974 logical changes. Rattletassk created a single file and modified it 973 times. Backlog.md created 318 files and modified existing files 656 times. Neither deleted files. The main difference is how many files an agent has to discover or carry between environments. A single file can also become a shared contention point in a Git merge.

Rattletassk took 5.05 seconds at the median and Backlog.md took 51.39 seconds. Rattletassk wall time varied from 4.42 to 12.10 seconds across the three included trials. Backlog.md used about 28 KiB less logical storage. Its CPU time can exceed wall time because multiple threads can run at once. These measurements do not estimate developer hours saved, agent reasoning time, task quality or model-token use.

## Reproduce it

Use Linux x86-64, Python 3.10+, a C compiler, npm and a built Rattletassk. The script installs the pinned Backlog.md npm packages into a temporary directory, invokes the native binary directly, then removes that temporary installation. Installation needs network access. The task runs are local.

```bash
bash build.sh rattle
bash bench/run.sh bin/rattletassk /tmp/afterlight-comparison
```

The output path must be new. Set `RUNS=1` for a quick check. The driver alternates order and writes a summary and per-command JSONL trace for each tool and trial. Use `python3 bench/report.py /tmp/afterlight-comparison` to regenerate the chart. The report expects the summary JSON files, not the raw traces. To target existing installations, compile the Rattle client, then run the Python driver directly.

```bash
python3 bench/compare.py bin/rattletassk /path/to/native/backlog --runs 3 --out /tmp/afterlight-native
python3 bench/report.py /tmp/afterlight-native
```

## Exactly what we counted

We use the final history to construct a common lifecycle. The fixture contains 317 distinct tasks, including 100 film listings, 100 poster commissions and 117 site, operations and delivery tasks. The editor and artist assignments follow repeatable patterns. This is a content-heavy customer project. It does not model 317 unrelated software defects.

| Operation | Calls per tool | Rattletassk | Backlog.md |
| --- | ---: | --- | --- |
| Initialize | 1 | Agent mode, fresh root | Defaults, no Git, no agent instruction file |
| Create | 317 | Title, brief and acceptance check | Title, description and one acceptance criterion |
| Start | 314 | Claim with the final worker identity | Assign and move to In Progress in one edit |
| Record progress | 28 | Update | Append implementation notes |
| Finish | 314 | Check and observation | Check the criterion, add final summary and set Done in one edit |
| Read list | 13 | JSON | JSON |
| Read one task | 6 | Task history | Task view as JSON |
| **Total** | **993** | | |

All tasks are created first so the tools process the full catalog during subsequent work. Both tools get the same task content. Updates for one task are joined into one progress entry. Project notes, decisions and an intermediate change of owner remain in the example chronology. They are excluded from the timed comparison because the two CLIs represent those operations differently. Rattletassk carries the previous receipt forward as its head and uses a unique request key on writes. Backlog.md uses its own task IDs, checklist and workflow. The script checks each command’s exit status, title and final state for every ID, Backlog.md checklist completion, and presence of descriptions, criteria, notes and results in the resulting project. The three external decisions remain open.

This measures a workflow in which an agent records each transition through a fresh CLI invocation. Both tools can be used differently. Batching common edits, omitting updates, daemon-based access, tracking branches, enabling Git or running simultaneous sessions would represent different workloads. Neither interface is forced to implement the other’s features. List and detail calls return different information. The comparison is not a feature-parity score.

## Reading the measurements

- **Files** count regular files left inside each clean project. Executables, dependencies, caches outside the project, the website and the measurement harness are excluded. Backlog.md created one configuration file alongside the task files.
- **File changes** count paths created, content-modified or deleted between snapshots after each command. A new file counts once. Appending to one file 100 times counts as 100 changes. A path rewritten with identical bytes, an intermediate temporary file or several writes inside a single command are invisible to this method. These are logical changes, not filesystem syscalls, Git commits or lines in a diff.
- **Size** sums final regular-file lengths in bytes. Allocation units, directory entries and write amplification are excluded. The benchmark log differs from the complete example because of normalization.
- **Elapsed time** sums monotonic wall time from fork through process termination. It includes native CLI startup and I/O. Installation, compilation, argument preparation, file inventory, result validation, fixture construction, model latency and website work are outside that interval. Hashing files between commands can warm the filesystem cache.
- **CPU** sums user and system seconds returned by Linux wait4. CPU divided by wall time expresses average utilization relative to one CPU core. Parallel threads can take this above 100%.
- **Peak memory** is the largest per-command Linux maximum resident set size in each trial. A small compiled parent launches both tools so Python’s large resident set does not set the child’s starting high-water mark. This is not a sum of resident memory, an idle measurement or whole-system usage.
- **Output** counts the CLI bytes sent to stdout and stderr excluding the measurement trailer. It does not estimate model tokens.

## Conditions and exclusions

The measured build is the unreleased coaching revision of Rattletassk based on 0.2.0. It still reports the base version. Use the executable digests in [environment.json](results/environment.json) to distinguish it from the release. We installed [Backlog.md](https://github.com/MrLesk/Backlog.md) 2.0.5 using npm and invoked the matching Linux x64 executable without the Node wrapper. The observed npm install took 1.59 seconds with the available cache and network. A Rattle compiler installation was already present. Installation time is reported separately and never compared with compile time.

The host was a four-vCPU Linux VM reporting an AMD EPYC 9254. These are local observations, not a guarantee for other projects, operating systems or file systems. Early pilot runs used a different fixture. The first pair on the final fixture overlapped a pilot and was excluded as a pair. We used the next two pairs and one replacement pair after the pilot ended. The checked-in summaries are numbered in execution order after the exclusion. Per-command traces, including the excluded pair, were retained on the test host. The first included pair ran Backlog.md first. The next two ran Rattletassk first. Other activity on a shared machine and caching can still affect timings. Three trials do not establish a latency distribution.
