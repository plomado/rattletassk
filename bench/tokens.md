# How much context does an agent need?

On Afterlight, **the fastest way to waste tokens was asking for the whole board 13 times**. The bigger cost during routine Rattletassk writes was reading a copy of the event the agent had just submitted, along with repeated identifiers. We tested keeping that receipt local while preserving every word in the project.

![Token counts for reads, writes and the full Afterlight replay](results/tokens.svg)

[Exact counts by operation](results/tokens.json) · [Workload and equivalence checks](README.md) · [Source project](../examples/afterlight/project.jsonl)

## Reusing the coaching

We reran the paired workload with the installed Backlog.md 2.0.5 Linux CLI. Across **974 matched writes**, a single Rattletassk session with guides used **6,886 fewer tokens (8.5%)** than the Backlog.md CLI. The default session still costs more. [Exact counts and build digest](results/receipts.json) · [Protocol and decoder](../docs/session.md#reuse-guidance-across-many-writes)

| Mode | Sent | Received | Total | Setup included in total |
|---|---:|---:|---:|---:|
| Default session | 63,602 | 49,561 | 113,163 | 0 |
| Rows with every instruction repeated | 63,608 | 40,801 | 104,409 | 12 |
| Guides with the full table sent once | 63,609 | 10,991 | **74,600** | 287 |
| Backlog.md 2.0.5 CLI | 63,618 | 17,868 | 81,486 | 0 |

The fresh Backlog.md run returned 317 fewer tokens than the earlier run below. We used the smaller measured total for the acceptance test. The commands include initialization, 317 creates, 314 claims, 28 updates and 314 completions. The paired fixture has 200 repeated editorial and illustration assignments. It excludes project-wide notes and decisions. The CLI capture checks that both tools saved the shared content. The [receipt replay](../tests/receipt_cost.py) checks the exact event text, actor, request, task mapping and sequence, verifies the chain and compares every expanded response with the default. No agent wrote shorter descriptions to achieve this result.

A long-lived session can keep the nine instructions in context. Each extra copy of the table and request costs 287 tokens. Repeating that exchange 24 additional times alone would erase the measured lead. Independent agents also need their own snapshots, labels and conflict handling. We exercised contention separately. These totals cover sequential writes only, excluding reads, parallel coordination, model reasoning and billing. Expanding every hint before sending it to the model also gives up the savings. We have not measured whether models follow a remembered instruction as reliably as a repeated one.

Run the reproduction below to produce `receipts.json` and redraw the chart. The [fresh-worker trial](../examples/morning/README.md) measures a different question, whether someone could resume from the original project.

## Native session results

The compiled [session command](../docs/session.md) cut the visible text for **974 writes by 70.9%** in the earlier paired run. Backlog.md returned fewer tokens than that default session. The ordinary Rattletassk CLI keeps the full receipt and coaching. Session mode keeps the coaching, sends short references and omits the copy of the event.

| Same 974 writes | Sent | Received | Total tokens | Project bytes |
|---|---:|---:|---:|---:|
| Regular agent commands | 113,634 | 274,996 | 388,630 | 510,591 |
| Native session, v1 file | 63,602 | 49,561 | 113,163 | 510,591 |
| Native session, compact file | 63,605 | 49,561 | 113,166 | 459,974 |
| Backlog.md 2.0.5 | 63,618 | 18,185 | 81,803 | 482,208 |

Compact storage saves **50,617 bytes** on the replay. Its only extra command text is the flag on init. It changes the on-disk encoding and leaves the agent's view alone. Compact storage also performs extra decoding during replay. The earlier timing and memory chart used the original v1 build.

The native driver separately tested reading the entire story at the first checkpoint, then using `since` at the next 12. All 974 events appeared once in order. Those requests and replies used 60,220 tokens. Six individual task histories added 1,298, making **174,681 tokens** across the v1 session. These chronological reads provide different information from repeated JSON board snapshots. We only compare the matched write workload across tools.

[Native measurements and binary digest](results/native.json) · [Compiled replay driver](native.py) · [Token counter](native.cjs)

The following sections document the original run with the Python prototype. The same fixture was used in both runs. Generated IDs and timestamps vary.

## Taking over the project

| Text delivered to the agent | Rattletassk | Backlog.md |
|---|---:|---:|
| All saved task records from the paired run | 179,186 | 140,941 |
| Plain list of all tasks | 32,557 | 6,802 |
| Three open tasks with briefs and acceptance criteria | 326 | 618 |

The paired replay normalizes 317 tasks into a shared lifecycle. Rattletassk's raw file contains event metadata. The Backlog.md count sums 317 individual task Markdown files and excludes configuration, paths and discovery calls. Both tools retained the checked briefs, acceptance criteria, notes and final evidence. A separate Rattletassk `story` read costs **62,015** tokens for this replay. It keeps the narrative in order and the final head, omitting most bookkeeping. The views have different fields. For example, the plain Rattletassk list includes the entire original brief.

For the three open tasks we counted Rattletassk's locally filtered plain rows plus the verified head of the same static project. Backlog.md supplied a filtered plain list plus three Markdown files. These are alternative ways to resume work, with different metadata. With concurrent writers, filter one `list --json` response locally and retain its own head. Pairing an old list with a newer head can let a stale proposal through.

The [original day](../examples/afterlight/README.md) also includes decisions, project notes and a release of a claim. Its 999 events cost **183,280** tokens raw or **63,635** via `story`. Adding one document with the 23 project-wide entries to the Backlog.md task files costs **142,616** tokens overall. That document cannot reconstruct every intervening transition. For a returning Rattletassk agent, `since HEAD` retrieves only the events following the exact version it last reviewed.

## Maintaining the project

| Work | Commands sent | Replies including stderr | Total visible tokens |
|---|---:|---:|---:|
| Rattletassk, 974 writes | 113,388 | 274,247 | 387,635 |
| Rattletassk, same writes through the prototype | 67,837 | 51,806 | 119,643 |
| Backlog.md, 974 writes | 63,618 | 18,185 | 81,803 |
| Rattletassk, all 993 standard calls | 113,639 | 763,482 | 877,121 |
| Backlog.md, all 993 standard calls | 63,750 | 874,893 | 938,643 |

For one concrete task, “Distinguish availability within a film”, the create, claim, progress note and completion cost 1,614 tokens with the standard Rattletassk CLI and 328 with Backlog.md. The 13 full JSON list replies alone cost 485,745 and 851,472 tokens respectively. That explains why the overall winner flips. The workload also includes six detail requests. An agent doing fewer list reads can get a different result.

### What the prototype actually does

[session.py](session.py) replayed every write against a fresh copy of the compiled CLI. It saves the full head and task identifiers in memory. Within that one session, `H318` always expands to the exact head first bound to it, and `T24` to one task. A label cannot stand in for a revision across sessions or forks. Two projects can both have an event 318. After restart, obtain a new snapshot and discard old labels.

The adapter expands only argument positions reserved for identifiers. The CLI still receives full IDs, checks the original guard under the file lock and appends ordinary v1 JSONL. On success, the adapter returns a short head, a new task label when needed and the CLI's coaching with matching labels. The project keeps the full receipt. Simply suppressing the success echo and keeping full IDs and coaching would cost 215,125 tokens in the captured writes. The label prototype brings that down to 119,643, **69.1% below the standard write path**.

The test checks the text, sequence, operation, worker and request key for every write, verifies the final chain and races two claims against one observed head. The stale proposal stays stale after the winner is recorded. Retrying the winner returns its original receipt. This is a benchmark adapter for successful writes. It has no persistent state, automatic retry policy or production CLI flags. Error and replay responses require separate review. Backlog.md uses its normal CLI without a custom adapter.

## What fits in a shorter ID?

A 32-byte event digest occupies 64 hexadecimal characters. A random 16-byte task ID occupies 32. The original file spends 127,812 bytes on the values of `id` and `prev`, including the initial `root`. We tried unpadded Base64url to encode the same bytes as 43 and 22 characters respectively.

| In-memory representation of 999 events | UTF-8 bytes | Tokens |
|---|---:|---:|
| Original hex | 524,340 | 183,280 |
| Encode event IDs and explicit predecessors | 482,403 | 169,105 |
| Also encode task IDs | 472,643 | 166,022 |

The last option saves **51,697 bytes (9.9%)**. In the paired replay it would move Rattletassk from 510,591 to 459,974 bytes, versus 482,208 for the actual Backlog.md project. Both experiments round-trip each project to identical v1 bytes. The alternate text is case-sensitive and requires a decoder before v1 verification. The original benchmark build only accepted v1. The newer compiled build supports this encoding for fresh v2 projects via `init NAME --compact`. Existing projects keep their original format.

Concurrency depends on locking and checking the exact observed version. An independent digest also lets replay detect a modified record. The inexpensive change is to keep these checks and give agents shorter references. A sequence alone cannot distinguish equal-length forks. A project-wide guard must never silently advance to the latest head.

## Reproduce

Use the [same Linux setup](README.md) plus Node.js 24 and npm. This run used Node.js 24.21.0, js-tiktoken 1.0.21, Backlog.md 2.0.5 and the [same compiled binaries](results/environment.json) as the resource comparison. Installations and project copies are temporary.

```bash
bash bench/tokens.sh bin/rattletassk /tmp/afterlight-tokens
python3 bench/token_chart.py /tmp/afterlight-tokens
```

The first command needs a new output path and generates both JSON and SVG. When the executable supports sessions, it also produces `native.json` by replaying the same operations on two new projects. Each session request and response is tokenized as its own JSON line including the newline. Process startup, model reasoning and tool framing are excluded. The second redraws the chart. [capture.py](capture.py) records a separate paired run of the [existing driver](compare.py). [tokens.cjs](tokens.cjs) applies o200k_base to each shell-quoted command, stdout and stderr separately. It counts raw loads per file and preserves line endings. Random IDs and timestamps cause small variations. The timer's own output is excluded.

These are counts of text crossing an agent interface. They cannot establish how much context a particular model needs to understand the work. No model completed the project during this measurement. Billing also depends on the surrounding prompts, tool wrappers, cached context, repeated conversation history and model output. A script can hide many of these calls from a model entirely.
