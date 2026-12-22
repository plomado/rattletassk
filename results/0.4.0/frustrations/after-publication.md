# Follow-up after the 0.4.0 download

December 22, 2026 · [Public build](https://github.com/plomado/rattletassk/releases/tag/v0.4.0) · [Publication receipt](../../../project.jsonl#L442)

Two tasks have the same title. Alex has claimed the first. The second is still open. A worker tries to finish Alex’s task, then tries to reopen the second one. The published executable can give a generic refusal without identifying the item. The new source names the attempted action and the creation number. The full ID targets the command. The number only helps find the right entry in the story.

[Refusal fix 927a039](https://github.com/plomado/rattletassk/commit/927a039aea9d4ba40dd94953c89344bf85d0aa28) · [Installation checks d619848](https://github.com/plomado/rattletassk/commit/d6198487eb47589b58469c5d586a0b88b363a857)

## What changed after publication

The [failing example](../../../tests/probes/refusals.py) also covers completion and reopening, the same worker claiming twice, a different worker releasing a claim and a command copied after another decision arrived. It puts a decoy executable first on PATH. The revised CLI prints guarded arguments to pass to the same binary. Nothing is executed on the worker’s behalf.

A reviewer changed #2 to #20. The original assertion accepted it. The revised check requires the entire action and delimited number. Another reviewer tried actual tasks #2 and #20. Only the intended task was claimed after correction. Both storage formats kept the original history and machine replies.

## Open observations and evidence

| Rule | Evidence | Remaining check |
|---|---|---|
| H003 | After reading only the first paragraph a fresh agent found the failed photo, protected disk, log and read command. They had no safe first write in view. The opening now shows how to record a note and separates the two-event archive from the three-event source exercise. | [A newcomer’s unaided answers after ten seconds](../../../project.jsonl#L424) |
| H012 | A returning agent reproduced the different state failures on duplicate titles. The executable tests cover a decision arriving between a refusal and a guarded retry. | [A regular user's comparison of mistakes, help and effort](../../../project.jsonl#L425) |
| H059 | In a fresh Xfce terminal Orca spoke the two distinct refusals in order before reading the correction and the old titles. Speech Dispatcher and eSpeak NG produced audio in a private file. The project bytes were unchanged. | [A daily listener's unaided comprehension](../../../project.jsonl#L426) |
| H040 | With the network denied, EOF and abrupt session termination left no queued write. Another writer obtained the lock and used the key once. | Energy testing remains outside this run. |
| H082 | Two clean Ubuntu Base installs passed as UID 1000 without Python, with and without 0.2.0 on PATH. A separate environment began without a compiler and extracted the pinned compressed distribution, verified the compiler and built the proved executable. | The distribution was supplied as an archive. Network acquisition and setup on a physical laptop were not tested. |

Terminal speech excerpts from the post-release build follow. Each stops before the full identifier.

> rattletassk: complete refused for task #2. Only the current owner can complete this task. Nothing changed. Ask alex to finish or release it.
>
> rattletassk: reopen refused for task #6. Already open. Nothing changed.

Reproduce with the [isolated reader procedure](dirty-restart.md#repeat-the-checks) and the updated binary. The three participant tasks remain open. No participant was recruited or counted as a pass.

## Failure and upgrade tests

An independent reviewer started from 0.2.0 v1 and 0.3.0 candidate compact files. For each format they killed the downloaded 0.4.0 writer at the first write, each sync, the second lock syscall and the second write after a 51-byte short write. There was no receipt. Readers refused the fragment until a guarded repair saved its exact bytes. Retrying an old request after transferring ownership returned its original receipt. Altered and stale proposals were refused. Compatible readers agreed on raw events, story, task history, JSON list and verification. We repeated the [dirty guest experiment](dirty-restart.md) with the fresh download. All eight killed workers recovered on ext4. Both synced fourth events matched across boots. Both unsynced writes disappeared as did the unsynced control. Retrying each request twice added at most one event. The two unacknowledged logs that lost the last write both replayed to head `a809af2ed988f4c40ea1b247eab9aee40e604de84e3dca7d7cc0a8b4da3fec6b` before retry. No physical power cut was attempted.

The older setup test was still requiring Python for the build. Its literal comparison stopped at line two. The revised test keeps the README check, then requires Python only for the optional evidence demo. Run these from a clean checkout with a trusted toolchain and an extracted Ubuntu Base 24.04.3 root.

```bash
bash tests/clean.sh "$extracted_toolchain"
bash tests/install-toolchain.sh "$base" "$compiler_archive"
bash tests/install.sh "$base" "$public_archive" "$old_cli"
python3 tests/published_040.py "$public_archive"
python3 tests/probes/refusals.py "$new_cli"
python3 tests/daily.py --workflow "$old_cli" "$previous_candidate" "$new_cli"
```

The native checks and independent reviews covered correctness. No performance comparison was run.
