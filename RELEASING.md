# Manual release process

Releases start manually. See the [0.5.0 candidate checks](results/0.5.0/README.md) and [plan](project.jsonl#L699-L703). Publication is still open. See [0.4.4 publication receipts](results/0.4.4/README.md) and the [0.4.4 plan](project.jsonl#L631-L635). See [0.4.3 publication receipts](results/0.4.3/README.md) and the [0.4.3 plan](project.jsonl#L589-L593). See [0.4.2 publication receipts](results/0.4.2/README.md) and the [0.4.2 plan](project.jsonl#L545-L549). See the [0.4.1 publication receipts](results/0.4.1/README.md). The [0.4.1 plan](project.jsonl#L503-L507) follows the [0.4.0 plan](project.jsonl#L46-L50), [candidate evidence](results/0.4.0/README.md) and [previous candidate evidence](results/0.3.0/README.md).

## First-use checks

Packaging runs the first-use probe on each compiler output. Publication readiness repeats it on the selected CLI after the release tasks pass. Both require the reviewed [Plomado list](what-people-hate-about-software.md). H015 covers accidental writes and H068 covers handoffs. A successful release-plan rehearsal on synthetic inputs cannot clear these holds.

Read the [verb review](docs/verbs.md) before publishing. Run `python3 tests/probes/first_use.py bin/rattletassk`. The probe exercises help in empty and initialized directories, then copies a project to another worker. Inspect the actual instructions too. Repeat the handoff with a fresh reader. Keep verification open if help writes data or the suggested path hides a later decision. Check the general instructions on a personal project. They must make sense without a business relationship. A passing benchmark or a valid log does not satisfy these checks.

For 0.5.0, keep the three [participant observations](project.jsonl#L424-L426) separate from the technical checks. Record what a new worker understood, what a returning worker did after a refusal and which instructions Orca spoke. A missing correction, a wrong owner or an inaccessible step reopens verification. Keep the field observations open until participants actually try the workflow. Publication still requires authorization.

From a fresh extraction, run `python3 tests/upgrade.py OLD_CLI NEW_CLI EXTRACTED/examples/checked-export.sh` in the source checkout. Check both storage formats and resume writes with the released CLI on the exported copy. A valid prefix can pass plain verification. Compare against a separately retained head before accepting an interrupted transfer.

## Who retests the instructions?

The person claiming verification records the source commit, both compiler results, affected procedures and any exceptions on that release task. The table names the last checked version for each procedure. Recheck it at each release and whenever a command, output, screenshot or example changes.

| Procedure and source | Responsible role | Last checked | How to catch drift |
| --- | --- | --- | --- |
| First project in [the manual](manual/index.md) | CLI maintainer | 0.5.0 | Replay all five commands, reopen the project and compare the complete and short copies. Run the rename test below. |
| [Help, errors and task ownership](README.md#commands) | CLI maintainer | 0.5.0 | Check literal flags, guarded recovery, competing writers and matching error text in the rendered reference. |
| [Worker handoff](README.md#how-an-agent-should-work) and [sessions](docs/session.md) | Agent workflow maintainer | 0.5.0 | Run first use, queue, session and transcript checks. Read the copied story before claiming. |
| [Improvement](docs/improvement.md) and [review](docs/review.md) | Review maintainer | 0.5.0 with H001–H100 | Replay old reviews, challenge an omitted risk and reject a malformed edition. |
| Release planning, Linux packaging and rollback | Release maintainer | 0.5.0 | Run the release suite and clean candidate rehearsal below. Check the exact source and extracted files before signing off. |
| [Manual build](manual/README.md), handoff and benchmark pages | Documentation maintainer | 0.5.0 | Build all seven pages, check navigation, example links and version captions. Measurements stay attached to the tested revision. |

For a rename, search the old spelling in `README.md`, `manual/`, `docs/`, `examples/` and the archive instructions in `tools/candidate.sh`. Check screenshots visually. Run `python3 tests/manual_rename.py bin/rattletassk`. Its disposable command wrapper refuses `story`. The check must name the affected page and CLI maintainer, reject incorrect counts and pass the restored example. Run `python3 tools/quickstart.py bin/rattletassk` to catch swapped counts, broken reopen commands and failed temporary directories. Repeat with the comparison binary. Have a second reader follow the corrected instructions before clearing the finding. Rerun the manual build for changed pages. Keep verification open on any mismatch.

## Review improvements

Run `python3 tools/improve.py status` before choosing a candidate. The [research and regression checks](docs/improvement.md) apply to agent improvements. The packaging script and readiness command stop for unfinished or unverified improvement work. An unclaimed research proposal alone does not hold up unrelated releases.

## Track the work in Rattletassk

Run from the repository root with a trusted CLI. A previous v1-compatible binary can plan the next release. Use `RATTLETASSK` to select it. The tracker writes through that executable and keeps all state in [project.jsonl](project.jsonl). A new version gets five tasks. Each includes a concrete acceptance check.

```bash
export RATTLETASSK="$PWD/bin/rattletassk"
"$RATTLETASSK" story
# Supply the exact head from the history just reviewed.
python3 tools/release.py plan 0.5.0 --agent release.lead --at "$reviewed_head"
python3 tools/release.py status 0.5.0
```

Use the absolute path above. The release helper looks up a bare name on PATH once, follows symlinks and uses that same target to test help in disposable folders. If it says `Cannot run`, check the path and execute permission before retrying. Keep the verified binary in place through the final check. Recheck its checksum before publication.

If you see `Release task conflict`, stop publication. Run `"$RATTLETASSK" read` from the project folder and find the exact request key in the error. Compare the original create event, title and acceptance criteria with the release definition. All five reserved keys are checked before the planner adds any missing task. Keep the existing history. For an older definition use the matching reviewed helper to inspect it. If an unrelated event took the key, record the conflict and choose a new release version through the normal planning process. Never edit an old record or approve a substitute task.

Rerunning the plan against a reviewed current head fills missing tasks without duplicating existing ones. If a concurrent write intervenes, review it first. For each task use the ordinary guarded `claim`, `update` and `complete` commands with a stable worker ID and distinct request keys. Record the checks performed, observed results and outstanding risks. Use `reopen` when a changed input invalidates earlier evidence. Commit and push each tested change separately.

Run `python3 tools/release.py ready 0.5.0` with the candidate CLI. It checks that all five tasks exist, the first four are done, and both version strings match. It also rejects unfinished improvement work. It cannot judge the evidence. The publication task stays open until a maintainer verifies the remote tag and downloaded asset. Never move a tag to include a later receipt.

## Build and unpack a candidate

Use a clean checkout of the intended tag target. Point the second argument at a trusted prior release outside the checkout. The last argument must be a new directory. The script never updates the log, pushes code or publishes a release.

```bash
bash tools/candidate.sh "$(git rev-parse HEAD)" /opt/rattletassk-previous/rattletassk /tmp/rattletassk-candidate
```

On a separate Linux build host use an empty staging directory. Transfer just the files below with their relative paths and a manifest created on the clean source checkout. Verify the manifest against the original before relying on results. Do not include local binaries or untracked source files.

```bash
git status --porcelain   # expect no changes
{
  echo "# $(git rev-parse HEAD)"
  git ls-files -z what-people-hate-about-software.md VERSION CHANGELOG.md build.sh project.jsonl src proofs tools tests README.md manual/index.md manual/manual.css manual/theme/main.html bench/suite.py bench/results/0.4.0/{suite.json,operations.svg} docs/session.md examples/first-project.sh examples/checked-export.sh examples/demo.py examples/parallel.py examples/session_receipts.py examples/afterlight/{index.html,project.jsonl} | xargs -0 sha256sum
} > /tmp/SOURCE.sha256
```

Place the manifest at the staging root as `SOURCE.sha256`. Supply the reviewed commit ID as the first argument. The archive is copied to the new output directory only after extraction and testing succeed. Preserve `checks.log`, archive and checksum together. If any step fails, record the failure, fix it, commit and push, then repeat from the new revision. Use the exact tested source commit for the tag. Later progress receipts can advance main.

### Clean setup checks

For a release, check `tests/clean.sh` with the extracted toolchain on a merged-usr Linux host. The separate evidence demo needs Python 3.10 or later. For a fresh source install use the pinned compressed compiler distribution from the [build instructions](README.md#build-and-test), an extracted Ubuntu Base 24.04.3 amd64 root and Bubblewrap with unprivileged user namespaces. The host needs Git, tar, Bash and coreutils. The disposable root starts without a compiler, Python or network access. Neither command installs system packages.

```bash
bash tests/clean.sh "$extracted_toolchain"
bash tests/install-toolchain.sh "$base" "$compiler_archive"
```

### Can the next worker trust an interrupted handoff?

From the repository root, set `old` to the absolute path of the verified 0.2.0 executable. Use Python 3.10 or later with assertions enabled. The lock test requires Linux x86-64, `cc`, access to the test processes in `/proc` and permission to trace a child process. All damage and repairs happen in temporary directories.

```bash
set -eu
unset PYTHONOPTIMIZE
for cli in bin/rattletassk bin/rattletassk-rust; do
  python3 tests/history462.py "$cli" "$old" project.jsonl
  python3 tests/history462.py "$cli" "$old" project.jsonl 502
  python3 tests/history462.py "$cli" "$old" project.jsonl 544
  python3 tests/history462.py "$cli" "$old" project.jsonl 561
  python3 tests/history462.py "$cli" "$old" project.jsonl 588
  python3 tests/waiting.py "$cli"
  for probe in badrows frames story_lines refusals login_bytes argument_bytes; do
    python3 "tests/probes/$probe.py" "$cli"
  done
done
```

Expect 70 task histories for each encoding of the first 462 events and 76 for the first 502. Expect 85 for the pre-release 544, 93 for the tagged 561 and 96 for the audited 588. See the [0.4.2 replay notes](results/0.4.2/audit.md). The [transition matrix](results/0.4.1/replay-502.md) also uses a historical compact writer. The stored digest pins the original prefix. Later entries are allowed. A clean rollback to a shorter log can pass plain `verify`. Use `--at` with the head you saved separately to detect that loss. After a killed writer, five other processes must see either the complete claim or an unfinished tail. Only the latter needs repair. A retry with the original arguments and key must leave exactly one claim.

## Candidate checklist

1. Choose a version. Use a patch for compatible fixes and a minor for new capabilities. During 0.x, flag breaking changes in a new minor with explicit migration and rollback instructions. A file schema revision is a separate decision.
2. Update the single [VERSION](VERSION) file. Both compilers consume it. Move reviewed changes from Unreleased into a dated [changelog](CHANGELOG.md) entry. Keep the compatibility check at the top and repeat it when comparing old and new copies.
3. Verify x86-64-v3 Linux with `bash tools/platform.sh` on the build and test machines before running any Rattle executable. Then build both binaries and run the commands below. Confirm that the Rattle verdict completed. Never substitute an unproved build.
4. Check the original log with both versions on copies. Record limitations, timings, checksums, and the test environment. Verify README examples and screenshots against the release candidate.
5. Assemble the versioned tarball with the executable, runtime notices, quick start, examples and SHA256SUMS. Extract it into a new directory, verify hashes, rerun tests and check `--version`. Keep the archive digest alongside it.
6. Commit only reviewed sources, docs and results. Confirm the exact GitHub commit. Use an immutable `vX.Y.Z` tag at that commit for a hosted release. Verify the remote tag and uploaded archive separately before calling them published. Never move an existing tag.
7. For rollback, stop writers and preserve the log and the last trusted head. Check that the previous reader accepts a copy before switching. Do not delete accepted events to make an older build happy.

```bash
set -eu
bash tools/platform.sh
python3 tests/probes/processor.py
bash build.sh rattle
bash build.sh rust
bin/rattletassk --version
python3 tests/check.py
python3 tests/regressions.py
for exe in bin/rattletassk bin/rattletassk-rust; do
  for probe in edition help errors refusals frames story_lines delivery backpressure dirsync badrows export wayfinding reflow reading parsecost queue correction starterenv manual_example first_use; do python3 "tests/probes/$probe.py" "$exe"; done
  python3 tools/quickstart.py "$exe"
  for check in literal claim_race manual_rename; do python3 "tests/$check.py" "$exe"; done
  python3 tests/probes/release_plan.py "$exe"
  python3 tests/probes/selection.py "$exe"
  python3 tests/probes/plan_identity.py "$exe"
  python3 tests/review.py "$exe"
  python3 tests/improve.py "$exe"
  python3 tests/release.py "$exe"
  python3 tests/session.py "$exe"
  python3 tests/compact.py "$exe"
  python3 tests/coaching.py "$exe"
  python3 tests/afterlight.py "$exe"
  export RATTLETASSK="$PWD/$exe"
  for mode in handoff conflict evidence; do python3 examples/demo.py "$mode"; done
  for n in 2 10 50; do python3 examples/parallel.py "$n"; done
done
python3 tests/bench.py
```

For a release that changes storage, replay, or agent guidance, [rerun the manual comparison](bench/README.md) before updating performance claims. Keep the fixture digest and identify the measured build.
