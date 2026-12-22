# Where did I leave off?

You copied 240 photos to a new disk last week. Can you erase the old one?

The file count matched. Two of the three photos you tried to restore opened. The third failed. You decided to keep the old disk until you had a second copy. The next job is to retry photo 183.

If a note on the disk covers it, use a note. When several people or agents take turns, you may need to know who ran the check, which decision came later and whether someone already took the next job.

Rattletassk keeps that history in one plain-text file, `project.jsonl`. Run `rattletassk story` to read it in order. The software records what people and agents report. It cannot check a backup for you.

**The 0.4.0 release is on hold.** Use `rattletassk --help` if you are unsure which build you have. On 0.2.0 and the original 0.4.0 candidate, `create --help` can save a task. The [revised source](https://github.com/plomado/rattletassk/commit/6592a25d96d95cb61a6ad68eb0154d19b41bc31f) makes command help read-only. Both candidates report the same version.

[Fix a refused command](commands.md#when-a-command-fails) · [Find the text limit](commands.md#text-limit) · [Recover a missing receipt](commands.md#missing-receipt-or-interrupted-copy)

## Try a first project

[Build the candidate](https://github.com/plomado/rattletassk#build-and-test) on Linux. Start in the checkout with the binary at `bin/rattletassk`. Run `bash examples/first-project.sh`. It creates a disposable project, stops on the first error and prints the folder on its last line. If setup fails, fix the temporary directory and rerun the script from the checkout.

The same script is shown here in full. Keep the setup checks if you copy it.

```bash
#!/usr/bin/env bash
(
set -eu
unset CDPATH
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" init "Afterlight preview"
"$rt" decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
pwd
)
```

Expect `OK 3` followed by a 64-character head ID. The three events are the project name, the box office decision and one open task. The file is `project.jsonl` in the temporary folder. Save the path printed on the last line. Keep the head ID for comparison.

To reopen it, first set `rt` to the absolute path of the same executable, for example `rt=/home/pat/rattletassk/bin/rattletassk`. Return to the printed folder and run `"$rt" story` and `"$rt" verify` again. Look for **Keep the Saturday screening available when Friday sells out** and the same head.

If you see `OK 2`, the first two records can be intact while the task is missing. Check the folder and read the story. Keep both files if a copy differs. Compare against the source and restore a verified complete copy in a separate folder. If you are just practicing, repeat the example in a fresh directory. Never append a replacement task before checking whether you opened the wrong copy.

Procedure owner — CLI maintainer. Last verified with 0.4.0.

## Can another worker take over?

Start with `rattletassk story`. A task’s `history` omits project decisions. If the project has outgrown a full read, use `since` with a head you reviewed earlier before narrowing to a task.

A worker received a festival website and 999 events. The open list showed three unresolved decisions. The full history revealed two more. The worker changed the printed schedule, then handed the remaining browser check to someone who could run it.

[Follow the handoff](handoff.md) or [see how agents claim work](agents.md).

## Check the costs

[Compare 993 commands](benchmarks.md) across Rattletassk and Backlog.md, including elapsed time, CPU, peak memory and storage. The [agent token comparison](https://github.com/plomado/rattletassk/blob/main/bench/tokens.md) measures a separate session protocol.

## Maintain the project

Read the [CLI reference](commands.md), [session protocol](sessions.md) and [review process](review.md). The released 0.2.0 executable predates sessions and compact storage. Use the candidate for those features.
