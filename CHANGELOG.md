# Changelog

## Unreleased

- Migrated to Plomado's [100 user checks](what-people-hate-about-software.md) for improvement proposals, independent design and user reviews, and review replay. Packaging and publication readiness now run the first-use check. Existing project formats remain readable.

- Fixed command help, mistaken task references and recovery after a refused completion. On revised builds, use `note -- --help` to save the literal help flag.
- Added `list --context` for checking which copy is active. Personal projects get instructions based on ownership and available work. A handoff starts with the project story.
- Packaging checks the first project against both compilers and rejects stale instructions. The human walkthrough still holds 0.4.0. See the [first-use review](docs/verbs.md).

## 0.4.0 · 2026-12-22 · Candidate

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
