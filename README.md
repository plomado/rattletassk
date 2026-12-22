# rattletassk

Two agents are checking a backup. One finds that photo 183 won’t open. The agent records the failed restore and the decision to keep the old disk in `project.jsonl`. The next agent runs `rattletassk story` offline and knows which photo to retry and which disk to leave alone. For a reminder to yourself, a note may be enough.

[Download 0.4.4 for x86-64-v3 Linux](https://github.com/plomado/rattletassk/releases/tag/v0.4.4) and follow the checksum and practice steps there. The archive’s `first-run.sh` prints `OK 2`. Use the verified binary’s absolute path for `rattletassk` below. Start with `rattletassk --help`. In an existing project, record a finding with `rattletassk note "Photo 183 failed to open. Keep the original disk."` Use the CLI to add corrections. Editing an earlier line breaks the chain.

The [x86-64-v3 Linux build steps](#build-and-test) run `bash examples/first-project.sh` once from the checkout. The [practice project](examples/first-project.sh) records its festival, decision and task as `demo`. Expect `OK 3`, a head ID and a new temporary folder. Your own project stays untouched. To reopen the practice project, set `rt="$PWD/bin/rattletassk"` in the checkout, change to the printed temporary folder and run `"$rt" story` there.

**0.5.0 source build**  ·  In an existing project, start with `rattletassk brief`. To pick up your shift, run `rattletassk --by jo resume`. For a step-by-step example see [Working across shifts](docs/workflow.md). Keep a verified copy before writing new event types. Everyone reading those events needs the new CLI.

rattletassk is intentionally headless. The agent claims work, records what it learned, checks the result and leaves the next agent enough context to continue. You should hear from it when a decision needs your judgment. A board is an optional extra that someone else can build from the file.

Keeping the engine small keeps it fast. The 0.2.0 release executable is **349 KiB**. In our [local test](#what-we-measured), a fresh process verified 1,000 events in **1.99 ms**. There’s no background service, embedded model or network request. Your agent runs the commands. The CLI itself doesn't schedule workers or send notifications.

**0.4.4 released · x86-64-v3 Linux**  ·  [Changelog](CHANGELOG.md)  ·  [Example projects](examples/)  ·  [Manual releases](RELEASING.md)  ·  [Manual](https://plomado.github.io/rattletassk/)

The [manual release process](RELEASING.md) tracks its own five tasks in [project.jsonl](project.jsonl). The build, compatibility checks, archive and public download each have separate evidence.

Use `rattletassk --help` on an unfamiliar build. Releases 0.4.0 through 0.4.4 support [read-only command help](docs/verbs.md). On 0.2.0 and an early candidate labeled 0.4.0, `create --help` can write a task. Check the archive checksum before relying on the version number. Start a handoff with `story` because a later project decision can change what is safe to do.

## A festival website in one day

[Afterlight](examples/afterlight/README.md) follows a fictional festival director from the first call to a working offline website. The [project file](examples/afterlight/project.jsonl) contains 317 tasks and 999 events. It includes 100 film listings, 100 illustrated poster assignments and 117 tasks for the site and its delivery. The clock and festival feedback are simulated. The browser checks ran against the included HTML.

The most useful event is [the test that could pass while the site was broken](examples/afterlight/project.jsonl#L800). The Friday screening was full. A check that looked only for a Friday warning passed even when the site also hid the Saturday action. The log gives the next worker both the failure and the test that distinguishes the broken copy from the working one.

On this Linux workload Rattletassk kept one project file. Backlog.md kept 318. **Both made 974 logical file changes.** Rattletassk spent less time and memory in the CLI and used about 6% more final storage. These are medians from three paired trials of the unreleased coaching build and Backlog.md 2.0.5.

[Compare the two CLIs](bench/README.md) · [See trial data](bench/results/README.md) · [Compare agent tokens](bench/tokens.md)

![Measured file counts, changes, wall time, CPU, memory and bytes for Afterlight](bench/results/comparison.svg)

[See a fresh agent take over the website](examples/morning/README.md). It found two launch obligations missing from the open list, fixed the saved schedule and handed off a browser check it could not run. The original 999-event project stays unchanged.

On the original 999-event day, `story` puts the complete narrative in **63,635 tokens** versus **183,280** for raw JSONL. In a fresh [974-write comparison](bench/tokens.md#reusing-the-coaching), one session with reusable coaching used **74,600 tokens** including setup, versus **81,486** for Backlog.md 2.0.5. The default session repeats every instruction and used 113,163. Optional compact storage reduced the paired project from 510,591 to 459,974 bytes.

## One file for the next agent

Open a saved project on GitHub to see a [photo import handoff](examples/handoff/project.jsonl), [verified CSV export](examples/evidence/project.jsonl), [change of scope](examples/conflict/project.jsonl) or [two workers sharing one file](examples/parallel/project.jsonl).

Run `rattletassk` with no arguments to read [project.jsonl](project.jsonl) from the beginning. Every accepted change occupies one line. Use `story` to read the same chronology without the repeated hashes.

![Terminal showing rattletassk version and a chronological read of an invoice export project](docs/images/cli-1.png)

When the worker says “done,” the CLI asks what it checked and what it observed. The rejected attempt never enters the file. The worker supplies the evidence and receives the saved event.

![Terminal showing a vague completion refused and a corrected 1,002-row result accepted](docs/images/cli-2.png)

These screenshots show **0.2.0** on disposable data. The second image shows `needs_detail` for request `test-1`. The worker keeps that key, reports 1,002 matches and zero duplicates, and receives a saved completion. Current coaching uses different wording. To repeat the exercise after building, run `python3 examples/demo.py evidence` from the checkout. This example includes a decision. The script uses `--agent` to create and claim the export task, then tries `complete` with just “done”. The demo prints the prompt to explain the check and result. The script reads the CSV back, compares all 1,002 invoice IDs including duplicates and retries with the check and result. The final story has five events and only one completion.

## Short references for agents

The 0.4.0 [session command](docs/session.md) keeps full identifiers in memory. Start `rattletassk session` and send `["story"]` on its own line. Keep the process open. After reviewing the project, use the returned labels for guarded writes and `["since","H1"]` for changes after H1. Each agent needs its own session. Labels expire at exit. Both v1 and compact v2 projects work.

## Several agents on one computer

Processes can share a login and a single local file. Create one worker ID per agent and retain it for that worker's entire assignment. A session restart must recover the same ID to release or complete its claim. Labels alone are not authentication.

Use a separate request key for each proposed change. Appending `.take` to a worker name can exceed the 96-character limit or repeat a key on the next task. Save the worker ID, key, head and task ID before sending the claim. If the reply is lost, repeat only the last line with the original values.

```bash
sky=$(rattletassk worker sky)
take_key=$(rattletassk worker take)
# After reading the project, use the exact head and full task ID from that snapshot.
rattletassk --agent "$sky" --task-at "$head" --request "$take_key" claim "$task"
```

| Guard | When to use it |
| --- | --- |
| `--at HEAD` | Default for agents. Any new event requires review. Use it when tasks share inputs or dependencies. |
| `--task-at HEAD` | Opt in for independent work on an existing task. The base must be present. The CLI permits only intervening changes to other tasks. Any change to this task, a project decision or a project note stops the proposal. |

The CLI serializes acceptance under one file lock and checks the current owner. It cannot infer whether two tasks touch the same code. Keep request keys unique across the whole project. Recorded `prev` points to the actual predecessor. The original task-scoped base is not a separate field in v1.

[50 workers under the same login](results/parallel.txt) each claimed a different task from the same snapshot. All 50 updates succeeded. When they raced for one task, exactly one won. A project decision invalidated all 50 pending proposals. Try `python3 examples/parallel.py 50` after building. Separate clones and synchronized copies do not share a lock.

## Why chronology matters

An agent spends an hour fixing a crash. The build passes. The ticket closes. You open the app and it crashes before you can pick a workspace.

The next morning a different agent sees “Fix workspace picker · Open.” What does it try first?

If it starts by running the same build again, the task system failed you.

We want the next agent to know the build already passed, the crash happened *before* the picker appeared, and the test that matters is launching the packaged app. That history belongs to the project. You should be able to change models, machines, editors, and task apps without losing it.

[Try it](#try-it) · [Agent handoff](#how-an-agent-should-work) · [File rules](#how-the-file-works) · [Measurements](#what-we-measured) · [Roadmap](#what-we-want-next)

[Backlog.md review](docs/backlog-review.md) covers the release history, open issue reports, our regression tests and the gaps we still need to close.

## The dumb shit we're leaving out

A feature can make sense for a team and still have no business in the engine. Here's where we draw the line.

### Making somebody maintain the task system

| We’ll skip | What we do instead |
| --- | --- |
| A setup wizard before the first task | Run `init` in a directory. |
| A workspace, organization, team, project, epic and sprint just to record one bug | Give the bug a title. Add detail as you learn it. |
| A new Markdown file for every task, draft, comment and decision | Put accepted changes in one chronological file. |
| Separate folders for the work we finished | Leave the evidence where the next agent can find it. Filter the view. |
| IDs that encode the team, parent, title or place in a list | Generate a permanent random task ID. Accept a unique prefix. Refuse to guess. |
| Renumbering tasks after two branches both created task 42 | Give order and identity different jobs. The same sequence on two branches can mean two different events. |
| Mandatory estimates, story points, sprint rollover and velocity charts | Record the result and how to check it. A fast agent can still spend all day solving the wrong problem. |
| A custom workflow designer and twenty synonyms for “working on it” | Keep open, claimed and done for ordinary work. In 0.5.0 an unmet dependency or explicit hold shows as blocked. A submitted task shows as review. |
| Percent complete | Say “19 of 20 fixtures pass. The empty file still crashes.” |
| A dashboard that silently becomes a second source of truth | Rebuild the task list from the log. Throw the view away whenever you want. |

### Forgetting how we got here

| We’ll skip | What we do instead |
| --- | --- |
| Overwriting yesterday's conclusion with today's | Append the correction and say what changed. |
| Hiding a project-wide decision in a comment on a closed ticket | Record a decision once at the project level. Give the reason. |
| Treating the Git commit as the whole explanation | Cite the commit in the event. Keep the reason, rejected approach and observed result beside it. |
| Sorting by whichever laptop has the most accurate clock | Order by the sequence assigned under the write lock. |
| “Done” because the model sounds confident | Require the owner to supply evidence text. Inspect the evidence separately. |
| Erasing a failed verification when work resumes | Reopen the same task with a reason. Preserve the earlier completion. |
| Stuffing the history with prompts, screenshots, terminal transcripts and heartbeat messages | Keep consequential facts here. Reference large evidence by durable path, revision or URL. |
| Replacing original history with a model-generated summary | Make summaries disposable. Preserve the events that can prove a summary wrong. |

### Assuming the same person will be back tomorrow

| We’ll skip | What we do instead |
| --- | --- |
| Agents opening dozens of files to figure out what's going on | Start with a full chronological read. Filter only when useful. |
| Replaying the whole conversation every time an agent wakes up | A returning agent with retained context can resume from an exact event ID. |
| Asking agents to drag cards across a board | Give them ordinary commands, JSON receipts and exit codes. |
| Two agents both saying “I’ll take that” | Serialize claims and reject the second one. |
| Last save wins | Supply the head you actually read with `--at`. A stale proposal fails. |
| Creating a second task because the first response got lost | Reuse a request key. Recover the original receipt. |
| Retrying every conflict until something sticks | Read the intervening decisions. Another agent may have invalidated the work itself. |
| An invisible bot that reorders priorities or rewrites tasks overnight | Keep judgment in the client. Make every accepted change visible. |
| An AI inside the engine choosing which other AI can use it | Any tool that can read text and run a process can participate. Humans get the same interface. |
| Treating text from an old task as permission to act | Treat the log as data. Check current authority before taking action. |
| Quietly “fixing” broken history and carrying on | Stop. Report the last valid head for a torn tail. Save the damaged bytes before explicit repair. |

These are design choices for a local engine. [Backlog.md](https://github.com/MrLesk/Backlog.md#working-with-ai-agents) already provides a unified CLI. We want the same single entry point even if the CLI disappears. [Jira transition screens](https://support.atlassian.com/jira/kb/require-field-edit-when-transitioning-the-status-of-a-jira-work-item/) and [Linear cycles](https://linear.app/docs/use-cycles) are examples of team policy we'd leave to a separate view or client.

## Try it

Before writing, use a readable project directory on a local filesystem that supports syncing files and directories. You also need write access to the log and permission to create files for initialization or recovery. A sync error can happen after an event becomes visible. Stop writers and preserve the file, proposal, original head and request key. Check storage health and verify a separate copy before retrying.

Use a disposable directory. For real work, choose a distinct worker name. If your login contains spaces, a domain separator or other unsupported characters, put `--by sam` before each write command, replacing `sam` with your own ID. Use 1–96 ASCII letters, digits or `-_.@`.

This CLI supports local, cooperating writers on x86-64-v3 Linux. [Build instructions](#build-and-test) are below.

```bash
# From the repository root after building
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) &&
cd -- "$work" &&
"$rt" init "Workspace picker" &&
"$rt" decision "We need an actual launch test. The build passed before the crash." &&
"$rt" create "Launch the packaged app on a disposable workspace" &&
"$rt" list &&
"$rt"
```

Read a compact timeline with an optional external tool. The CLI itself has no jq dependency.

```bash
"$rt" | jq -r '[.seq,.by,.event,.task[:8],.text] | @tsv'
```

## How an agent should work

**Check the folder before a write.** On the revised 0.4.0 source, run `rattletassk list --context`. Two copies of a backup plan can have the same name, tasks and head. Only the directory distinguishes them. Keep the same working directory through the write. The head protects the history within a copy. It cannot tell which identical copy you meant.

**Start with `rattletassk --agent worker-7 story`.** Read every event in order. This view keeps all event text, actors and sequence numbers. Each task's first line includes its permanent ID. Later lines use the creation sequence as a local reference, such as `#4`. Use the hex ID or a unique prefix in commands. The final line gives the exact head. For our 17-event project this took 2,886 bytes instead of 6,835 bytes of JSONL. We measured bytes. Token savings depend on the model.

`--agent NAME` must come first. It enables local, deterministic guidance. Every guarded write needs `--at HEAD` or `--task-at HEAD`, plus `--request KEY`. Use `root` for a new project's first head. Normal data and accepted event receipts stay on stdout. Read stderr too. A coaching response is one JSON object with `code`, `head`, `message` and `next`. An empty head means no verified snapshot is being reported. No extra instructions are written to your repo.

**Example.** An agent tries to close a task with “done”. The CLI exits 1, writes no event and asks two questions.

> What exactly did you test? What result did you observe?

The same request key is still available. The worker can answer with two short quoted arguments. If it has no evidence, it should update the task instead. Here's what each agent command asks for.

| Agent input | What the next worker gets |
| --- | --- |
| `create TITLE [ACCEPTANCE]` | A specific task and an optional check for success |
| `decision CHOICE WHY` | The choice and the constraint behind it |
| `update ID OBSERVATION [NEXT]` | A finding and an optional next step |
| `complete ID CHECK RESULT` | What was checked and what the worker actually saw |
| `reopen ID EXPECTED ACTUAL` | The expected behavior and the regression |

These fields are stored together as readable text so older clients can still replay the file. The checks reject blank or repeated answers, common placeholders and some flag-shaped values. They don't judge the truth or relevance of a claim. The human CLI still accepts single-string evidence. For a real workflow, inspect the cited evidence.

**Leave a useful handoff.** Explain what the work changes, which assumption failed, how to reproduce the issue and what remains uncertain. It flags a few generic requests and blanket assurances. A paragraph saying everything works can still lack evidence. A precise one-line blocker can save the next worker hours.

The checks are phrase heuristics. Specific-looking filler can pass, and concrete reports can be misclassified. The CLI never validates a real-world claim. Record the scenario, outcome and limits in your own words. If the assignment is unfinished, keep it open or write an update before releasing it.

**Try a guarded write.** Continue the disposable example above in Bash with jq. In an actual handoff, review the history before using the head from that snapshot.

```bash
set -euo pipefail
agent() { "$rt" --agent worker-7 "$@"; }
history_json=$(agent read)
head_id=$(jq -sr 'last.id' <<<"$history_json")
task=$(jq -sr 'map(select(.event=="create")) | last.task' <<<"$history_json")
receipt=$(agent --at "$head_id" --request launch-claim-1 claim "$task")
claim_id=$(jq -r .id <<<"$receipt")
agent --at "$claim_id" --request launch-note-1 update "$task" \
  "The previous test stopped after compilation" "Launch the packaged app next"
agent since "$claim_id"
agent history "$task"
```

Wait for a successful claim before acting. Keep unrelated work outside the lock. Give a returning worker its last known ID only if it still has the context from that read. For a fresh worker use a full read.

**If the reply gets lost**, repeat the identical command with the same request key. An accepted retry returns its original event, even if other writes followed. Its ID may no longer be the current head. For a task-scoped retry, run `since` from the original `--task-at` base you saved. Starting at the receipt can miss intervening work on other tasks, even when the 0.4.3 hint recommends it. Reusing the key for a different action fails. A short prefix can become ambiguous after another task arrives. Check the original create event and supply its full task ID with the same worker, key, guard and arguments.

**If the head moved**, run `rattletassk since OLD_ID`. Read those events before proposing a new change. Two agents can both read event 90. At 91 a human may cancel the entire approach. Automatically pasting 91 into the rejected command would defeat the safeguard. An unknown cursor can mean a fork, a restored backup or the wrong directory.

**Outside agent mode, if you omit `--at`**, the CLI evaluates the command against the current state under lock. It cannot tell what you previously saw. If a human omits `--request`, it generates a new key each time. For automation supply a head guard and a stable key. Without `--by`, the CLI uses `USER`. If it is unset, writes use `local`. In 0.4.1 an undecodable login could also become `local`. Use an explicit worker ID on that release. Version 0.4.2 refuses that write and accepts an explicit `--by NAME`. The engine trusts these labels. It does not authenticate the caller. Use full IDs in scripts. A human prefix needs at least three characters and exactly one matching task.

## Commands

The [0.5.0 workflow guide](docs/workflow.md) covers brief, resume, event, find, next, blocked, priority, block, unblock, handoff, goal, milestone, milestones, needs, unneed, require, submit, review, approve and return. These are one-shot commands. Older releases and sessions have a smaller vocabulary.

[Text limit](#text-limit) · [Fix a refused command](#when-a-command-fails) · [Recover a missing receipt](#missing-receipt-or-interrupted-copy)

**Before repairing a log**, stop all writers and back up the entire file in another folder. Run `rattletassk verify` without changing anything. Only an **unterminated** final record can be removed. Inspect the reported byte offset and length in the backup. The repair saves those exact bytes beside the original as `project.jsonl.tail-…` before truncating. Keep both copies and the fragment. A complete bad line or a shorter file that still verifies needs reconciliation with a trusted copy. Neither is a torn tail. Never run repair on a file just because a receipt is missing.

On source builds from [6592a25](https://github.com/plomado/rattletassk/commit/6592a25d96d95cb61a6ad68eb0154d19b41bc31f) onward, use `rattletassk create --help` for usage. Put `--` immediately after the command to save a literal help flag, as in `rattletassk note -- --help`. The latter saves a note. On older builds use only `rattletassk --help` for help. The version number alone cannot distinguish the two 0.4.0 builds.

| Command | Effect |
| --- | --- |
| `worker LABEL` | Print a fresh ID without opening a project. Supply 1–63 ASCII letters, digits, dots, dashes or underscores. The ID includes a random suffix. Use a new ID for each worker and keep it across restarts. |
| `session` | Since 0.4.0. Exchange JSON lines with short labels and compact receipts. |
| `init NAME` | Start a new history. Refuse to replace an initialized project. |
| `init NAME --compact` | Since 0.4.0. Start a smaller v2 log. All writers and readers need the new build. |
| `create TITLE` | Open a task. The receipt contains its permanent ID. |
| `claim ID`, `release ID` | Take eligible work or relinquish your own claim. Submitted work stays claimed through review. |
| `update ID TEXT` | Add an observation to an unfinished task. Other workers can contribute. |
| `complete ID EVIDENCE` | Owner only. Store nonempty evidence and clear the claim. In 0.5.0 use submit for a task with a reviewer. Blocked work must wait. |
| `reopen ID REASON` | Reopen a completed task. In 0.5.0 this also invalidates dependent results and submissions. |
| `decision TEXT`, `note TEXT` | Record a project-level choice or observation. |
| `read`, `read N` | All events by default, or those after sequence N. A number alone cannot detect forks. |
| `since HEAD`, `history ID` | Events after an exact digest or all events for one task. |
| `story` | Every event with short references, followed by the head ID. Version 0.4.1 displays Unicode line separators and direction controls as JSON escapes. Use the LF-delimited `read` output for exact event data. |
| `list`, `list --json` | Current state with the original title. Read `story` before acting on a title. JSON includes total, head, owner, status and creation and last-event sequences. |
| `list --context`, `list --json --context` | Include the project name and absolute directory. Human output shows project notes, decisions, updates, completions and reopens before the original titles. JSON keeps the existing task format. Use `story` for corrections. The JSON fields are `project` and `directory`. Omit this option when sharing output that should keep local paths private. |
| `verify` | Replay check with record count and head digest. |
| `--at HEAD verify` | Also require the exact expected tip. |
| `repair-tail --at HEAD` | Save and remove only an unterminated suffix after a valid prefix. |

Write options precede the command. Quote multiword arguments. Treat any nonzero exit as failure or uncertain delivery. Normal write receipts are the complete JSON event on stdout. Diagnostic messages go to stderr.

When you run `list --json --context` without `--agent`, the warning about original titles goes to stderr before the JSON. If that write fails, the current source exits 1 without printing the list. The 0.4.4 download can exit 0 even when the warning fails. Read `story` for decisions before acting on any title.

A worker who already owns a task gets a reminder to check current decisions before resuming. If someone else holds all the work, coordinate with them. An empty list of open tasks tells you nothing about final approval. For example, task history can show a successful restore and miss a later decision to keep the original disk.

The context view requires a UTF-8 directory name without control characters. It records no paths in the project. Ordinary list output works without that restriction.

### Text limit

The CLI expects UTF-8 arguments. In 0.4.1, a filename containing invalid bytes can abort the command before it runs. Version 0.4.2 identifies the argument by position, starting at 1 after the executable. It counts flags and their values separately. For a filename that cannot be represented in UTF-8, record an unambiguous reference instead. Never replace bytes in a request key or task ID.

One event holds up to 65,536 bytes (64 KiB) of decoded UTF-8 text, including any labels and newlines added by coaching. Split a longer report into meaningful observations. The file can contain many such events.

### When a command fails

Version 0.4.1 names the refused action and the task’s creation number. Find that number in `story` and check the latest project decisions. Use the full ID without brackets for commands. The published 0.4.0 build can still say `invalid transition or different owner` on a refused claim, release, update or reopen. Check `list --context` to see the current state and owner. A completed task needs a reason to reopen. An open or claimed task can take an update.

Use the same executable you started with. If you saved its absolute path in `rt`, use `"$rt" story`. After reading it, put the arguments following **Claim arguments** after `"$rt"` only if you should take the task. Earlier builds may report `invalid transition or different owner` for all three completion failures.

- **No project.jsonl here.** Open the project folder, or start a new one with rattletassk init 'My photos'. Nothing changed. In a new empty directory, run `rattletassk init 'My photos'`, then `rattletassk verify`. Expect `OK 1` and a head ID. Run `rattletassk story` to see the project name. For an existing project, locate the original file before doing anything else.
- **story numbers are local references.** Nothing changed. Run story with the same executable. Copy the task ID from the create line without brackets. If you see `create #2 [abc123…]`, copy the entire ID without brackets. Use `rattletassk history ID` to check the title. With a bare number like `history 3`, the message `need a task prefix` means you need at least three characters from the ID. Use the full ID for writes.
- **since needs a saved head ID.** Run rattletassk verify first. Use rattletassk read 3 only if the count is at least 3 and you trust this copy. That prints events after the third. A story number is local to this file. Run rattletassk story to review the project. For a saved head, use all 64 lowercase hexadecimal characters from an earlier verify. If you saved a head from a previous read, use `rattletassk since HEAD` with that ID to detect a different history.
- **cursor not in project history; check for a fork or truncation** means this file lacks the head you supplied. Stop writing. Compare the folder, project story and last known good copy. Keep both histories and resolve differences before continuing. Substituting the current head skips this check.
- **Task is open. Nothing changed.** Check rattletassk story first. If the work is yours, run `rattletassk --at HEAD claim ID` with the head and task ID shown. If stale, read story again. Give a separate claim its own request key if using keys. Repeat the check and submit your evidence against the new head. Keep the same `--by NAME` on both commands if you use it.
- **Only the current owner can complete this task. Nothing changed.** Ask the named owner to finish or release it. After a release, read the latest decisions and take your own claim.
- **Already complete. Nothing changed.** Check `rattletassk story` and then `rattletassk history ID`. If a restore actually failed, run `rattletassk reopen ID "Restore missed two files"` with the real reason. Keep the earlier completion as evidence.

### Missing receipt or interrupted copy

- **No space left on device** during append or sync means storage for the log may be full. Pause writers. Save the exact proposed command, evidence, actor, original head and request key. Free space elsewhere. Keep the original log and any incomplete tail. Run `rattletassk verify` and inspect `read` for the request key before retrying.
- **Broken pipe** during stdout means the receiving program closed the stream. **No space left on device** during stdout can also mean only the receipt destination filled. Restore the receiver or use a writable destination. The project may already contain the event. A session ends on fatal I/O. Restart it, read the log and recover full IDs before acting.
- Drain stdout and stderr together. Connect both to writable destinations. With read-only redirection, 0.4.4 can return success without delivering a receipt or agent feedback. A session can continue applying later requests. Stop the sender and check all outstanding keys before resuming. Current source exits 1 on the first such delivery failure. A writable discard sink can still lose the reply. If either stream fails, check the log even when the process returned an error. An `io_error` during `open project directory` can follow any append, including init, or a retry. Restore access and check storage health first. On an I/O error, preserve an independent copy and compare the last trusted head and outstanding requests before resuming. A subsequent successful sync cannot prove an earlier writeback error lost nothing. Reconcile and retry with the original request key. For repair, inspect the log and any `project.jsonl.tail-` fragments before acting.
- After verification, retry only the identical proposal with the same request key and original guard. An accepted request returns its original receipt. A stale head calls for review. If you never supplied a key, compare the project history and evidence before deciding whether another write is necessary.

### Export a checked copy

Never redirect into the source file. Stop all writers and save the trusted head separately. A copy can stop exactly between events and still verify. For example, losing a final decision can leave an earlier instruction to erase a disk. Keep the source until you have compared the copy with the saved head.

Use [checked-export.sh](examples/checked-export.sh) from the checkout or the verified archive. It needs Bash, GNU coreutils and `cmp`. Choose an existing private destination on durable local storage. Use absolute paths. From the source project folder run the following after setting `rt`, `script` and `destination`.

```bash
"$rt" verify
TMPDIR="$destination" bash "$script" "$rt"
```

Expect `Verified copy in` followed by a new folder, event count and head. The script compares two guarded reads before publishing the filename and checks the saved copy. The result is ordinary v1 even for compact input. Keep writers stopped. In the new folder, compare `verify` with the count **and head** saved before export. A different decision can leave two copies with the same count, task titles and owners. If the head differs, stop and reconcile the histories.

For an exact comparison, run `--at HEAD read` with the current executable on the source and the older executable on the v1 copy. Replace HEAD with the saved digest. Save each output separately and check both exit codes before comparing the bytes. A 0.2.0 story can display a raw line separator where 0.4.2 prints `\u2028`. Read the newer story for decisions. Resume in one copy only.

Press Ctrl+C to interrupt. If anything fails or the confirmation is missing, treat the output as partial even if a file looks complete. Preserve both folders, including any `events.partial`. Check for storage errors and intervening writes, then retry in a fresh destination. Never splice the files together.

## How the file works

The file lives in the current working directory. Use a regular file with a single link. Symlinks, hard-linked logs and special files are refused. Newly created logs and recovery fragments request mode 0600. Readers capture bytes under a shared lock and release it before formatting or printing. Writers check file identity after waiting and around writes. External replacements cannot be made atomic by advisory locking. Each line is canonical UTF-8 JSON ending in LF. Inspect [our own log](project.jsonl) for a real example. A normal write locks the file, replays the history, checks the proposal, appends one record, syncs the file and its containing directory under the lock, then releases the lock before returning the receipt. Returning an earlier receipt repeats both syncs. A readable first record does not prove the creator finished syncing the directory. The directory itself must already be durable in its parent. Independent agents can do the actual work concurrently.

**Optional compact storage in 0.4.0 and later.** For a new project run `rattletassk init "Festival preview" --compact`. This keeps one readable JSONL file with explicit predecessors. Version 2 stores the same ID bytes using unpadded Base64url, with 43 characters per digest and 22 per task. The first committed event fixes the format. Old projects stay v1. Mixed records fail verification.

**Compatibility.** The released 0.2.0 binary cannot read v2. The new build expands v2 before checking the original digests, which adds decoding work and a temporary in-memory copy. One-shot CLI commands use full hexadecimal IDs. `read`, `since`, `history` and write receipts emit canonical v1. Use the checked export above to produce a v1 copy for older readers.

The following rules describe the canonical record.

- `v` is 1. `seq` counts from 1. `prev` is `root` for the first event and the preceding event ID thereafter. `at` is Unix time in seconds.
- `by` and `request` use 1–96 ASCII letters, digits or `-_.@`. The request namespace spans the project.
- `event` is the command name. `task` is 128 random bits in lowercase hex, or an empty string for project events. `text` holds up to 64 KiB of decoded UTF-8.
- `id` is SHA-256 over the exact line prefix ending **after the closing quote of the text value**, before the comma introducing `id`. [The independent encoder](tests/check.py) specifies this byte for byte. Reordering keys, pretty-printing or converting line endings breaks the format.

**Recovery.** Back up the file before intervening. An incomplete final line halts replay. Inspect it, then use the reported last valid digest for explicit repair. A separate `project.jsonl.tail-…` file holds the removed bytes. A bad complete line, duplicate event, invalid transition or broken chain stops replay. No record is skipped. Never remove a complete line to make the rest load. Recover from a known good copy and reconcile outstanding receipts. Never sort, concatenate or automatically merge divergent logs.

**Limits.** File locks coordinate cooperating processes on one local filesystem. Editors, Git checkouts and cloud sync can bypass those locks. Stop writers before switching copies. Keep a known head outside the log to detect a valid-looking rollback. An actor who can rewrite the entire file can recompute the chain. Keep secrets out. A crashed worker's claim persists until released. There is no automatic takeover.

## How agents improve Rattletassk

Making a queue faster by hiding a decision can cost the next person a day. We use [What people hate about software](what-people-hate-about-software.md) to catch that tradeoff before a change goes in. Name the problem and what else could break. A second reviewer tries both on the proposed revision. [Give the same list to your coding agent](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712).

Start with `python3 tools/improve.py status` and [the research process](docs/improvement.md). Reproduce the problem before changing code. Record the source, findings, alternative, rollback and acceptance test in the same project history. Keep the baseline executable. The helper blocks completion on failed checks and material regressions. A separate [design and implementation review](docs/review.md) challenges the proposed fix, the tests and the complete diff before acceptance. Agents run this locally. The CLI has no built-in model, web connection or scheduler.

## What we want next

These are proposals. The command table above describes what ships.

1. **Keep unanswered questions visible.** Give questions and answers stable IDs. Let a fresh worker find open questions and the tasks they affect without reconstructing them from prose.
2. **Explain dependencies before a change.** The 0.5.0 build enforces declared prerequisites. A preview could show every downstream result at risk before reopening a task.
3. **Recover a stranded claim.** The 0.5.0 handoff requires a live owner. Design a deliberate recovery path for a worker that cannot return. A late result from the previous worker must fail. Silence alone should never authorize takeover.
4. **Link evidence to revisions.** The 0.5.0 named reviewer can accept or return a submission. Connect checks to the exact candidate and test receipts. The agent prompts ask for a test and observation, but a plausible answer can still be wrong.
5. **Compare forks.** Extend the stale-head response with read-only common ancestor detection and deliberate replay of selected changes with provenance.
6. **Give agents a safe place for proposals.** Preview a change and its consequences before acceptance. A suggestion, a rejected attempt and a project decision have different meanings.
7. **Escalate selectively.** Offer a read-only list of questions that need the owner, with the consequence of waiting. External clients can decide how to notify someone.

The acceptance test for a new feature is simple. Can a fresh agent explain what changed, why it changed, what evidence exists and what it can safely do next? If the feature doesn't help, it probably belongs outside the engine.

## What we measured

One x86-64 Linux VM, optimized release builds, disposable local data. Times in milliseconds, median of three warm runs. Each invocation starts a new process. Verify checks every record. Append includes replay, validation, writing and synchronization.

| Events | Rattle verify | Rust verify | Rattle append | Rust append |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 1.99 | 3.23 | 2.50 | 3.99 |
| 10,000 | 16.66 | 23.59 | 16.08 | 25.43 |
| 100,000 | 154.34 | 294.81 | 159.15 | 260.86 |
| 1,000,000 | 1712.56 | 2794.20 | 1664.10 | 2760.16 |

At a million events the log was 284 MB. Peak reported verification RSS reached 361 MiB for Rattle and 405 MiB for Rust. Both read the full log into memory. Targeted reads currently save agent context while still paying the replay cost. A CLI has no resident process between invocations. The Rattle executable was 357,384 bytes. The comparison Rust binary was 4,607,144 bytes before stripping and 429,384 afterward.

[Raw results](results/bench.jsonl) include first calls after an advisory file-cache eviction request. There is no guarantee of a cold machine. The fixture uses roughly 10% creates and otherwise short notes. The two compilers use the same executable logic, so this compares compilers. Both builds can share a design bug. Timing varied. In the ten-writer run Rattle took 23 ms and Rust took 35 ms. At 50 writers those figures were 131 ms and 155 ms. All writes survived. One noisy VM run cannot establish a general speed advantage.

[End-to-end checks](results/check.txt) include a separate race for a single task. One of 50 contenders claimed it. The other 49 were rejected. A killed mock writer left an incomplete record, including a partial UTF-8 character. Recovery preserved those bytes and restored the valid prefix. This simulates an interrupted append. We didn't test a power cut.

## Build and test

Before downloading the toolchain, run `bash tools/platform.sh` in the checkout. The [Rattle target](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) requires x86-64-v3 Linux. An older CPU or a VM with features hidden can report x86_64 and still crash with an illegal instruction. The check reads the kernel flags for each processor and exits silently on success. If it cannot confirm support, stop and ask the administrator for a compatible machine or VM. Check each new host before running a copied executable. In a verified archive use `bash ./platform.sh`. The standalone binary cannot check this before startup.

Use x86-64-v3 Linux with the [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) toolchain and the [rattleup](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) distribution's `rattle-run` wrapper on PATH. The wrapper is separate from the upstream compiler. Tested compiler SHA-256 `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`, wrapper distribution revision `9e70ea861f8a2b66454066be57b3694263019a1a`. The Rust comparison uses rustc 1.100.1 with edition 2024, Bash and sed. Tests use Python 3.10+ and the benchmark also needs cc.

Before downloading, run this read-only check in Bash. The Rattle wrapper uses both `sed` and `basename` even when you skip the Rust comparison. If a tool is missing, ask the machine administrator to install it. If the temporary directory fails, set `TMPDIR` to an existing folder you can write to and enter. Repeat until you see `Ready to unpack`.

```bash
(
  missing=0
  for tool in tar gzip sha256sum mktemp bash uname cp mv mkdir rm cat dirname basename sed env chmod readlink find sort cut; do
    command -v "$tool" >/dev/null || { echo "Missing $tool"; missing=1; }
  done
  tmp=${TMPDIR:-/tmp}
  if ! test -d "$tmp" || ! test -w "$tmp" || ! test -x "$tmp"; then
    echo "Choose a writable temporary directory for TMPDIR"
    missing=1
  fi
  if test "$missing" = 0; then echo "Ready to unpack"; else exit 1; fi
)
```

Download `rattle-x86_64-linux.tar.gz` from the linked rattleup release. In the download directory, verify the checksum before extracting anything. Stop on any failure.

```bash
echo 'fd8940895869c128ae6f43b01366ef292168f139a247633582601b729179fcca  rattle-x86_64-linux.tar.gz' | sha256sum -c - &&
kit=$(mktemp -d) &&
tar -xzf rattle-x86_64-linux.tar.gz -C "$kit" &&
export PATH="$kit/rattle-x86_64-linux/bin:$PATH"
```

Return to the checkout in the same shell. This temporary kit is for a rehearsal. For a lasting installation, use a fresh folder that you own outside the temporary directory. Keep the bundled toolchain and libraries together. This distribution supplies both the compiler and the wrapper. Before building, open the checkout root and run these read-only checks in Bash. Expect `Linux x86_64` and a path per tool. A standard user needs a writable checkout, temporary folder and home for the wrapper cache.

```bash
uname -sm
for tool in bash uname cp mv mkdir mktemp rm cat dirname basename sed env chmod readlink find sort sha256sum cut rattle-run; do
  command -v "$tool" || echo "Missing $tool"
done
test -r VERSION && test -d src && test -d proofs && test -w . && test -w "${TMPDIR:-/tmp}" && test -w "${XDG_CACHE_HOME:-$HOME}" || echo "Check checkout and folder permissions"
```

Stop on a missing requirement or an unexpected system. Check that any existing bin directory is writable. If you lack the base utilities or permission to run the toolchain, ask the machine administrator for a Linux build environment. The build and first project work without Python. Before running the Python tests, check `command -v python3` and `python3 --version` for 3.10 or newer. For the comparison and benchmark, also check `command -v rustc` and `command -v cc`.

```bash
bash build.sh rattle
bash examples/first-project.sh
```

For the optional tests and compiler comparison, run these from the same checkout after checking the additional tools above.

```bash
python3 tests/check.py bin/rattletassk
bash build.sh rust
python3 tests/check.py
python3 tests/regressions.py
python3 tests/bench.py
```

To test just the Rattle binary, pass `bin/rattletassk` to either Python test suite. Linux regression tests use /proc and /dev/full. [Extended results](results/regressions.txt) include a simulated handoff, 40 retries, a blocked reader, path replacement, interrupted writes, receipt failure and a separate model that checks 250 state changes per binary.

The release build runs `rattle-run --proved`. Five functions in [rules.rt](src/rules.rt) have explicit functional contracts for sequence increment and its overflow sentinel, predecessor and duplicate admission given boolean inputs, claim eligibility, completion eligibility and the task-scope freshness step. The rest of the CLI uses Rattle's Rust dialect. The Rust baseline strips the dialect and contract annotations from the same code for rustc.

**Proof scope matters.** The verdict checks these contracts under Rattle's assumptions. It does not establish that callers supply the right facts, that a filesystem survives power loss, that SHA-256 is implemented correctly, that two processes cannot race, or that any task actually passed a test. We exercise those boundaries with tests where possible. Rattle is a research preview. Use disposable data and keep backups.
