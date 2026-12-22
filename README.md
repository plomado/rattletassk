# rattletassk

**Give the next agent one file to read.**

An agent spends an hour fixing a crash. The build passes. The ticket closes. You open the app and it crashes before you can pick a workspace.

The next morning a different agent sees “Fix workspace picker · Open.” What does it try first?

If it starts by running the same build again, the task system failed you.

We want the next agent to know the build already passed, the crash happened *before* the picker appeared, and the test that matters is launching the packaged app. That history belongs to the project. You should be able to change models, machines, editors, and task apps without losing it.

**rattletassk** (two s’s) is an experimental, compiled Rattle CLI for x86-64 Linux. One project, one [project.jsonl](project.jsonl), one accepted change per line. Run it with no arguments to read the entire history. No account, server, database installation, background process, network call, or model subscription.

[Try it](#try-it) · [Agent handoff](#how-an-agent-should-work) · [File rules](#how-the-file-works) · [Measurements](#what-we-measured) · [Roadmap](#what-we-want-next)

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
| A custom workflow designer and twenty synonyms for “working on it” | Keep three states. Open, claimed, done. Explain a blocker in an update. |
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

Use a disposable directory. This preview targets local, cooperating writers on x86-64 Linux. [Build instructions](#build-and-test) are below.

```bash
# From the repository root after building
rt="$PWD/bin/rattletassk"
work=$(mktemp -d)
cd "$work"
"$rt" init "Workspace picker"
"$rt" decision "We need an actual launch test. The build passed before the crash."
"$rt" create "Launch the packaged app on a disposable workspace"
"$rt" list
"$rt"
```

Read a compact timeline with an optional external tool. The CLI itself has no jq dependency.

```bash
"$rt" | jq -r '[.seq,.by,.event,.task[:8],.text] | @tsv'
```

## How an agent should work

1. **Read.** Start with `rattletassk`. Keep the final event's `id` from the exact history you read. A separate call for a newer head could hide an intervening change.
2. **Claim.** Use a distinct actor per worker and a request key per intended change. Wait for a successful claim before acting.
3. **Work outside the lock.** Write down discoveries that would change another person's next move. A claim grants no permissions on the code or infrastructure.
4. **Check the result.** Supply the test, observation, revision or artifact when completing. If the test fails, record the failure. Release the task if someone else should take over.
5. **Hand off.** Keep the latest accepted receipt. Give a fresh agent the project file. Give a returning agent with trustworthy prior context the option of `since HEAD`.

For the disposable example above, with jq installed, run these commands in the same shell.

```bash
set -euo pipefail
history_json=$("$rt")
head_id=$(jq -sr 'last.id' <<<"$history_json")
task=$(jq -sr 'map(select(.event=="create")) | last.task' <<<"$history_json")
receipt=$("$rt" --by worker-7 --at "$head_id" --request launch-claim-1 claim "$task")
claim_id=$(jq -r .id <<<"$receipt")
"$rt" --by worker-7 --at "$claim_id" --request launch-note-1 update "$task" \
  "Test plan: capture the first visible window and the process exit code."
"$rt" since "$claim_id"
"$rt" history "$task"
```

**If the reply gets lost**, repeat the identical command with the same request key. An accepted retry returns its original event, even if other writes followed. Its ID may no longer be the current head. Reusing the key for a different action fails.

**If the head moved**, run `rattletassk since OLD_ID`. Read those events before proposing a new change. Two agents can both read event 90. At 91 a human may cancel the entire approach. Automatically pasting 91 into the rejected command would defeat the safeguard. An unknown cursor can mean a fork, a restored backup or the wrong directory.

**If you omit `--at`**, the CLI evaluates the command against the current state under lock. It cannot tell what you previously saw. If you omit `--request`, it generates a new key each time. For automation always supply both. `--by` defaults to `USER` or `local`. The engine trusts these labels. It does not authenticate the caller. Use full IDs in scripts. A human prefix needs at least three characters and exactly one matching task.

## Commands

| Command | Effect |
| --- | --- |
| `init NAME` | Start a new history. Refuse to replace an initialized project. |
| `create TITLE` | Open a task. The receipt contains its permanent ID. |
| `claim ID`, `release ID` | Take an open task or relinquish your own claim. |
| `update ID TEXT` | Add an observation to an unfinished task. Other workers can contribute. |
| `complete ID EVIDENCE` | Owner only. Store nonempty evidence text and clear the claim. |
| `reopen ID REASON` | Return a completed task to the open pool. |
| `decision TEXT`, `note TEXT` | Record a project-level choice or observation. |
| `read`, `read N` | All events by default, or those after sequence N. A number alone cannot detect forks. |
| `since HEAD`, `history ID` | Events after an exact digest or all events for one task. |
| `list`, `verify` | Task view or a replay check with record count and head digest. |
| `--at HEAD verify` | Also require the exact expected tip. |
| `repair-tail --at HEAD` | Save and remove only an unterminated suffix after a valid prefix. |

Write options precede the command. Quote multiword arguments. Treat any nonzero exit as failure or uncertain delivery. Normal write receipts are the complete JSON event on stdout. Diagnostic messages go to stderr.

## How the file works

The file lives in the current working directory. Each line is canonical UTF-8 JSON ending in LF. Inspect [our own log](project.jsonl) for a real example. A normal write locks the file, replays the history, checks the proposal, appends one record, syncs the file and returns the receipt. Independent agents can do the actual work concurrently.

- `v` is 1. `seq` counts from 1. `prev` is `root` for the first event and the preceding event ID thereafter. `at` is Unix time in seconds.
- `by` and `request` use 1–96 ASCII letters, digits or `-_.@`. The request namespace spans the project.
- `event` is the command name. `task` is 128 random bits in lowercase hex, or an empty string for project events. `text` holds up to 64 KiB of decoded UTF-8.
- `id` is SHA-256 over the exact line prefix ending **after the closing quote of the text value**, before the comma introducing `id`. [The independent encoder](tests/check.py) specifies this byte for byte. Reordering keys, pretty-printing or converting line endings breaks the format.

**Recovery.** Back up the file before intervening. An incomplete final line halts replay. Inspect it, then use the reported last valid digest for explicit repair. A separate `project.jsonl.tail-…` file holds the removed bytes. A bad complete line, invalid transition or broken chain stops replay. Recover from a known good copy and reconcile outstanding receipts. Never sort, concatenate or automatically merge divergent logs.

**Limits.** File locks coordinate cooperating processes on one local filesystem. Editors, Git checkouts and cloud sync can bypass those locks. Stop writers before switching copies. Keep a known head outside the log to detect a valid-looking rollback. An actor who can rewrite the entire file can recompute the chain. Keep secrets out. A crashed worker's claim persists until released. There is no automatic takeover.

## What we want next

These are proposals. The command table above describes what ships.

1. **Make the full read cheaper.** Render every event as a compact sentence with a sequence citation. Keep IDs available for precise reads. Measure tokens and handoff accuracy before adding semantic search.
2. **Let unrelated work proceed.** Track the project head an agent read, the last task event it saw and the actual predecessor at acceptance. Revalidate affected decisions and dependencies before admitting a stale proposal. Today a supplied head must match exactly.
3. **Survive a dead agent.** Allow explicit, recorded handoff with a reason and a new ownership generation. A late result from the previous worker must fail. Silence alone should never authorize takeover.
4. **Separate a claim of success from an observed result.** Link criteria, revisions and test receipts. Let a different worker verify or dispute them. Right now a nonempty string can still say “looks good.”
5. **Make conflicts actionable.** Return structured errors with the relevant intervening events, offer a read-only fork comparison and allow deliberate replay of selected changes with provenance.
6. **Give agents a safe place for proposals.** Preview a change and its consequences before acceptance. A suggestion, a rejected attempt and a project decision have different meanings.
7. **Make views replaceable.** Generate a board, an open-question list or a handoff brief at a specific head. Any cache must be disposable and independently rebuildable.

The acceptance test for a new feature is simple. Can a fresh agent explain what changed, why it changed, what evidence exists and what it can safely do next? If the feature doesn't help, it probably belongs outside the engine.

## What we measured

One x86-64 Linux VM, optimized release builds, disposable local data. Times in milliseconds, median of three warm runs. Each invocation starts a new process. Verify checks every record. Append includes replay, validation, writing and synchronization.

| Events | Rattle verify | Rust verify | Rattle append | Rust append |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 2.05 | 3.69 | 4.48 | 3.86 |
| 10,000 | 15.57 | 24.58 | 15.71 | 39.87 |
| 100,000 | 174.11 | 302.32 | 155.52 | 270.49 |
| 1,000,000 | 2021.04 | 2877.96 | 1995.81 | 2832.35 |

At a million events the log was 284 MB. Peak reported verification RSS reached 358 MiB for Rattle and 403 MiB for Rust. Both read the full log into memory. Targeted reads currently save agent context while still paying the replay cost. A CLI has no resident process between invocations. The Rattle executable was 331,808 bytes. The comparison Rust binary was 4,586,000 bytes before stripping and 411,976 afterward.

[Raw results](results/bench.jsonl) include first calls after an advisory file-cache eviction request. There is no guarantee of a cold machine. The fixture uses roughly 10% creates and otherwise short notes. The two compilers use the same executable logic, so this compares compilers. Both builds can share a design bug. Timing varied. In the ten-writer run Rattle took 324 ms and Rust took 50 ms. At 50 writers those figures were 160 ms and 239 ms. All writes survived. One noisy VM run cannot establish a general speed advantage.

[End-to-end checks](results/check.txt) include a separate race for a single task. One of 50 contenders claimed it. The other 49 were rejected. A killed mock writer left an incomplete record, including a partial UTF-8 character. Recovery preserved those bytes and restored the valid prefix. This simulates an interrupted append. We didn't test a power cut.

## Build and test

Use x86-64 Linux with the [Rattle](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56) toolchain and the [rattleup](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) distribution's `rattle-run` wrapper on PATH. The wrapper is separate from the upstream compiler. Tested compiler SHA-256 `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`, wrapper distribution revision `9e70ea861f8a2b66454066be57b3694263019a1a`. The Rust comparison uses rustc 1.100.1 with edition 2024, Bash and sed. Tests use Python 3.10+ and the benchmark also needs cc.

```bash
bash build.sh rattle
python3 tests/check.py bin/rattletassk
bash build.sh rust
python3 tests/check.py
python3 tests/bench.py
```

The release build runs `rattle-run --proved`. Four functions in [rules.rt](src/rules.rt) have explicit functional contracts for sequence increment and its overflow sentinel, predecessor and duplicate admission given boolean inputs, claim eligibility and completion eligibility. The rest of the CLI uses Rattle's Rust dialect. The Rust baseline strips the dialect and contract annotations from the same code for rustc.

**Proof scope matters.** The verdict checks these contracts under Rattle's assumptions. It does not establish that callers supply the right facts, that a filesystem survives power loss, that SHA-256 is implemented correctly, that two processes cannot race, or that any task actually passed a test. We exercise those boundaries with tests where possible. Rattle is a research preview. Use disposable data and keep backups.
