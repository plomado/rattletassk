# Where did I leave off?

Two people are checking a backup. Can the next person erase the old disk? On a new machine, check x86-64-v3 Linux support first with `bash tools/platform.sh` in the checkout or `bash ./platform.sh` in the verified archive. Stop if the check fails. Open the folder containing `project.jsonl` and run `rattletassk story` to read the checks and decisions in order. If you built from source, use the absolute path to `bin/rattletassk` in place of the bare command.

All 240 files copied, but photo 183 failed to open. The last decision was to keep the old disk until a second copy restores. Retry that photo. The log records what someone reported. It cannot check the backup.

If a note works for you, use one. The history helps when people or agents take turns and need to know who owns the next check.

[Download 0.4.4](https://github.com/plomado/rattletassk/releases/tag/v0.4.4). The archive uses `first-run.sh` and prints `OK 2`. The source exercise below prints `OK 3`. Use the absolute path to your verified executable for each command. When in doubt, use `rattletassk --help`. On 0.2.0 and the original 0.4.0 candidate, `create --help` can save a task. The [revised source](https://github.com/plomado/rattletassk/commit/6592a25d96d95cb61a6ad68eb0154d19b41bc31f) makes command help read-only. The early candidate and the published release both say 0.4.0. Check the release checksum before using command-specific help.

[Fix a refused command](commands.md#when-a-command-fails) · [Find the text limit](commands.md#text-limit) · [Recover a missing receipt](commands.md#missing-receipt-or-interrupted-copy)

## Try a first project

[Build from source](https://github.com/plomado/rattletassk#build-and-test) on x86-64-v3 Linux. Check the host with `bash tools/platform.sh` from the checkout before running the executable. Start in the checkout with the binary at `bin/rattletassk`. Run `bash examples/first-project.sh`. It records all three entries under the practice name `demo` and prints the temporary folder on its last line. If the executable is missing, check the build and working directory. If mktemp fails, check temporary space and permissions. Restart from the checkout after fixing the reported problem.

The same script is shown here in full. Keep the setup checks if you copy it.

```bash
#!/usr/bin/env bash
(
set -eu
unset CDPATH
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" --by demo init "Afterlight preview"
"$rt" --by demo decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" --by demo create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
pwd
)
```

Expect `OK 3` followed by a 64-character head ID. The three events are the project name, the box office decision and one open task. The file is `project.jsonl` in the temporary folder. Save the path printed on the last line. Keep the head ID for comparison.

To reopen it from the checkout, run `rt="$PWD/bin/rattletassk"` before changing directories. Return to the printed folder and run `"$rt" story` and `"$rt" verify` again. Look for **Keep the Saturday screening available when Friday sells out** and the same head.

If you see `OK 2`, the first two records can be intact while the task is missing. Check the folder and read the story. Keep both files if a copy differs. Compare against the source and restore a verified complete copy in a separate folder. If you are just practicing, repeat the example in a fresh directory. Never append a replacement task before checking whether you opened the wrong copy.

Procedure owner — CLI maintainer. Last verified with 0.4.4.

## Can another worker take over?

Start with `rattletassk story`. A task’s `history` omits project decisions. If the project has outgrown a full read, use `since` with a head you reviewed earlier before narrowing to a task.

A worker received a festival website and 999 events. The open list showed three unresolved decisions. The full history revealed two more. The worker changed the printed schedule, then handed the remaining browser check to someone who could run it.

[Follow the handoff](handoff.md) or [see how agents claim work](agents.md).

## Check the costs

[Compare 993 commands](benchmarks.md) across Rattletassk and Backlog.md, including elapsed time, CPU, peak memory and storage. The [agent token comparison](https://github.com/plomado/rattletassk/blob/main/bench/tokens.md) measures a separate session protocol.

## Maintain the project

Read the [CLI reference](commands.md), [session protocol](sessions.md) and [review process](review.md). The released 0.2.0 executable predates sessions and compact storage. Use 0.4.0 or later for both. Choose 0.4.4 for corrected worker and session help, retry instructions that include intervening changes and a checked Python receipt example.
