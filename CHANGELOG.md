# Changelog

### Before switching builds

On a new host, run `bash tools/platform.sh` in the checkout or `bash ./platform.sh` in the verified archive. Stop if the x86-64-v3 check fails. Keep the old executable. On a separate copy run `rattletassk verify` and `rattletassk story` with both compatible builds. Expect the same event count, head and decisions. Use successful `--at HEAD read` outputs for byte comparisons. Older stories can render Unicode separators differently. Use 0.2.0 only with v1. In 0.4.0 and later, `list --context` adds the project name and location. It leaves the file unchanged. If the heads differ, stop and check the copy and working directory. Two 0.4.0 builds share a version number. Use top-level `--help` unless you know the revision.

## 0.5.0 · Source candidate

- Start with `brief` for the project outcome, decisions, evidence gaps and owners. Use `--agent NAME resume HEAD --json` for the current work and every change since a saved revision.
- Check a citation with `event NUMBER` or trace evidence with `find TEXT`. Empty queues retain the latest instructions and distinguish explicit holds from possible questions.
- Add optional goals, milestones, dependencies, priorities and review decisions. Pass a task to the next shift in one event. Reopening a prerequisite withdraws affected submissions and reopens dependent work.
- Read [Working across shifts](docs/workflow.md) before writing. Existing histories need no conversion. Older builds fail on new operations. Keep a verified pre-upgrade copy and reconcile subsequent changes before rolling back. The session command vocabulary is unchanged.

- Sessions distinguish failed reads, write-only stdin, invalid UTF-8 and clean EOF. A failed reply stops the session before the next request. Check the log before retrying an uncertain write.
- A refused worker gets a supported path to the current decision and owner. Invalid note keys get correction advice.
- A contextual JSON listing fails before printing titles if its warning cannot be written. Failed agent feedback and read-only output streams now produce exit 1. See the [0.4.4 recovery notes and regression checks](results/0.4.4/after-publication.md).

## 0.4.4 · 2026-12-22 · [Released](https://github.com/plomado/rattletassk/releases/tag/v0.4.4)

On x86-64-v3 Linux, keep 0.4.3 until the copy checks above pass. Both versions read v1 and compact v2. No conversion is needed. For rollback, stop writers, preserve the latest file and compare a copy against the saved head with 0.4.3. When retrying on 0.4.3, use the saved task guard to review changes even if the old hint suggests the receipt.

- The Python session example now rejects malformed success receipts before returning them to the caller. The wire format is unchanged.
- Help for `worker` and `session` now shows how to run them without one-shot options.
- Retrying a task-scoped write after intervening work now points back to the supplied base. Keep the original guard and key. The event and its receipt stay unchanged.

## 0.4.3 · 2026-12-22 · [Released](https://github.com/plomado/rattletassk/releases/tag/v0.4.3)

Keep the 0.4.2 executable until you verify your copy. Both versions read v1 and compact v2 directly. Stop writers before switching. Use the checks above to go back. No migration is required.

- In a source checkout the improvement helper now looks up a bare RATTLETASSK name on PATH just like release readiness. To choose a file in the current folder, include `./`. Prefer the absolute path of a verified executable.
- A valid worker ID can use all 96 characters. Generate an independent key for each new proposal. Keep the same key when retrying a lost reply.
- The starter explains how to compare an export against a saved head. Two branches can have the same number of events and different decisions.

## 0.4.2 · 2026-12-22 · [Released](https://github.com/plomado/rattletassk/releases/tag/v0.4.2)

Both 0.4.1 and 0.4.2 read v1 and compact v2 directly. Stop writers, save the head separately and compare a copy with both builds before switching. Keep the old binary for rollback. On 0.4.1 use an explicit worker name and UTF-8 arguments.

- Invalid UTF-8 in a command argument now produces a refusal with its position. The CLI leaves the file alone and keeps the argument contents private.

- A login containing invalid UTF-8 could complete work claimed by `local`. Implicit writes now stop before opening the log. Supply `--by NAME` to identify the worker. An unset login still defaults to `local`.

## 0.4.1 · 2026-12-22 · [Released](https://github.com/plomado/rattletassk/releases/tag/v0.4.1)

No file conversion is needed from 0.4.0. Stop writers, save your head outside the project and verify a copy before switching. To roll back, check that copy with the previous executable. Both versions read v1 and v2. A 0.2.0 reader needs a checked v1 export of compact data.

- If session input was malformed on 0.4.0, inspect the saved request key before retrying. A previous write may already have succeeded.

- A line separator inside a note could make the next words look like a separate decision. The story now escapes those separators and invisible direction controls. The file and JSON commands keep the original text.

- Sessions reject malformed JSON separators before applying a write or changing receipt mode. Complete requests at EOF and Unicode inside strings keep working.

- Refused task actions identify the action, story number, ID and current state. Claim guidance keeps the original head guard and uses the same executable. Copy IDs without the brackets.

## 0.4.0 · 2026-12-22 · [Released](https://github.com/plomado/rattletassk/releases/tag/v0.4.0)

- Human-readable `list --context` shows later decisions and corrections before the original task titles. The JSON output and the stored history are unchanged.
- Use `examples/checked-export.sh` with writers stopped when moving compact history to a 0.2.0 reader. A plain redirect can leave an incomplete copy that still passes verification.

- New writes and retries sync both the file and its directory before returning a receipt. If a sync fails, stop and inspect the log before reusing the original request key.
- The release checker uses the selected executable for the help test. Both practice projects now write as `demo`. The build and archive starter check for a compatible processor before launching Rattle.

- Storage and output errors now distinguish full destinations from broken pipes. After a missing receipt, inspect the log before repeating any write.

- Migrated to Plomado's [100 user checks](what-people-hate-about-software.md) for improvement proposals, independent design and user reviews, and review replay. Packaging and publication readiness now run the first-use check. Existing project formats remain readable.

- Fixed command help, mistaken task references and recovery after a refused completion. On revised builds, use `note -- --help` to save the literal help flag.
- Added `list --context` for checking which copy is active. Personal projects get instructions based on ownership and available work. A handoff starts with the project story.
- Packaging checks the first project against both compilers and rejects stale instructions. The human walkthrough remains open separately. See the [first-use review](docs/verbs.md).

- Added local design review, five independent inspections of the checked Git range and explicit responses to findings. The release gates reject unreviewed improvements. Existing v1 and v2 files keep their formats.
- Added a verified workload comparison by operation and a separately built Zensical manual.

- Added opt-in session replies with full instructions in rows or reusable guides. Default replies, conflict handling, event IDs and file formats are unchanged.
- The local improvement checks now compare human output, coaching, retries and handoffs against a retained executable. The release checks also cover upgrades from the pre-session CLI.
- Added a fresh-worker continuation of Afterlight with a reproducible PDF check, two newly tracked launch obligations and a paired write-token comparison including setup.

- Added local improvement tracking with research, reproducible failures, paired cost checks and guarded completion. Unverified work blocks readiness and candidate packaging.
- Release readiness now rejects a missing publication task. A planned publication may remain open.

## 0.3.0 · 2026-12-21 · Candidate

The release process now uses ordinary Rattletassk tasks for planning, building, verification, packaging and publication. This source version is awaiting publication.

- Added `rattletassk session` for short process-local task and revision labels, coached receipts and incremental reads using the same guarded command path.
- Added optional `init NAME --compact` for new logs. The v2 storage codec preserves full IDs and explicit predecessors. Existing v1 logs keep their format. Older binaries need a v1 export.
- Added the Afterlight website example and a repeatable local comparison with Backlog.md. The engine has no new runtime dependency.
- Agent prompts ask for customer impact, reproduction steps, changed assumptions, evidence and remaining uncertainty. New agent writes can return `needs_detail` on broad requests and blanket assurances. Previously accepted retries still replay before these extra checks. The existing v1 format is unchanged.

## 0.2.0 · 2026-12-21

Experimental x86-64 Linux release. The v1 log remains readable by 0.1.0. No data migration is required.

- Added `--version`, compact `story`, counted `list --json` and deterministic guidance for guarded agent writes.
- Added distinct worker IDs and opt-in `--task-at` for task-local proposals from the same snapshot. The strict project guard remains available.
- Refuse duplicate guard flags, ambiguous retry targets, symlinks, hard-linked logs and special files. Detect replacement while a writer waits. Slow output consumers no longer hold the log lock.
- Recover a failed receipt delivery with the original request key. Newly created project files and repair fragments request owner-only permissions.
- Added [examples](examples/), a [Backlog.md review](docs/backlog-review.md), [failure tests](results/regressions.txt) and [same-machine concurrency tests](results/parallel.txt).

A claim may remain held when an agent dies. There is no automatic takeover or cross-machine coordination. Feedback can ask for better evidence but cannot verify the truth of a statement.

## 0.1.0 · 2026-12-21

[Original source](https://github.com/plomado/rattletassk/tree/132463e9adb65b8c580b4ef728eb006c1dfd49c9). First Rattle CLI with canonical JSONL, per-file advisory locking, predecessor checking, request receipts, a Rust comparison and recovery of incomplete tails. Prefer 0.2.0 for new work.
