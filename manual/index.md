# Where did I leave off?

You copied 240 photos to a new disk last week. Can you erase the old one?

The file count matched. Two of the three photos you tried to restore opened. The third failed. You decided to keep the old disk until you had a second copy. The next job is to retry photo 183.

If a note on the disk covers it, use a note. When several people or agents take turns, you may need to know who ran the check, which decision came later and whether someone already took the next job.

Rattletassk keeps that history in one plain-text file, `project.jsonl`. Run `rattletassk story` to read it in order. The software records what people and agents report. It cannot check a backup for you.

> The 0.4.0 candidate is on hold. Use `rattletassk --help` for help. In this build, `create --help` creates a task. Start a handoff with `story` because task history alone omits project decisions. [Read the first-use review](https://github.com/plomado/rattletassk/blob/main/docs/verbs.md).

## Try a first project

[Build the candidate](https://github.com/plomado/rattletassk#build-and-test) on Linux. Start in the checkout with the binary at `bin/rattletassk`. These commands create a disposable project.

```bash
rt="$PWD/bin/rattletassk"
cd "$(mktemp -d)"
"$rt" init "Afterlight preview"
"$rt" decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
```

A new worker can read the project from the beginning. When the history gets too large, use a verified earlier head with `since`, or read a single task with `history`. Keep the full file as the record.

## Can another worker take over?

A worker received a festival website and 999 events. The open list showed three unresolved decisions. The full history revealed two more. The worker changed the printed schedule, then handed the remaining browser check to someone who could run it.

[Follow the handoff](handoff.md) or [see how agents claim work](agents.md).

## Check the costs

[Compare 993 commands](benchmarks.md) across Rattletassk and Backlog.md, including elapsed time, CPU, peak memory and storage. The [agent token comparison](https://github.com/plomado/rattletassk/blob/main/bench/tokens.md) measures a separate session protocol.

## Maintain the project

Read the [CLI reference](commands.md), [session protocol](sessions.md) and [review process](review.md). The released 0.2.0 executable predates sessions and compact storage. Use the candidate for those features.
