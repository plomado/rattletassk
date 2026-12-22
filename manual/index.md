# One file for the next agent

Rattletassk is a headless task manager. A single `project.jsonl` records what the customer asked for, what changed, what failed and what still needs a decision. Each accepted event points to its predecessor.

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
