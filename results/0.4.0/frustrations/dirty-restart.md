# What survived a dirty restart?

December 22, 2026 · [0.4.0 source b44d0f0](https://github.com/plomado/rattletassk/tree/b44d0f0b9bd16104f912b1a04ce4060c80899159)

Two defects changed what a worker could safely do next.

* A worker corrected an instruction to erase card nine and went back to the list. The old instruction was still there with no visible correction. [The human-readable context view](https://github.com/plomado/rattletassk/commit/40919479e4523da6f0f1f83d2568aca1c058110e) now puts the sequence of changes and decisions before original titles. Updates preserve the original record. A plain list or a JSON list alone still cannot tell a worker which decision applies. Start with `story`.
* An interrupted export ended cleanly after two of three events. The destination passed verification and omitted the last instruction. [The checked export](https://github.com/plomado/rattletassk/commit/56a87f1db38dc5589c0113d3fd08682a91733706) checks the source head, count, final ID, content and copied history before reporting success. Review also caught a late append and an interrupt between a rename and handler setup. Both now have regression tests.

## What the file can prove

There is no separate snapshot database. A copy of the event log is the snapshot. A partial record is detectable. Removing complete records can leave a perfectly valid older project. Save the expected head separately. A checksum or `verify` run on the received file alone cannot establish freshness.

Stop writers throughout export. Use a separate destination and keep the source. If the exporter dies without confirming success, treat everything it left behind as unconfirmed, including any file in `.checking` or `copy`. Check the source and destination against the saved head before switching. SIGKILL can bypass shell cleanup and an independent writer can race the final rename.

## Recovery evidence

| Experiment | Observation |
|---|---|
| Interrupt initialization, including halfway through a UTF-8 character, and cut the final record at every tested byte | Both formats refused damaged data. Repair saved the exact fragment before restoring the valid prefix. |
| Limit a real write to 117 bytes and interrupt repair before truncation | The failed attempt preserved the log and backup. A second repair restored the prefix. Repeating the keyed request twice added one event. |
| Fail write, sync and repair operations | No false success. A retry after ownership changed returned the old receipt without changing the new owner. |
| SIGKILL a writer after a short write, after a complete unsynced write, after both syncs or at repair truncation, then kill QEMU | The four pre-retry hashes for the two prefixes and two synced writes matched across boots. Both unsynced appends disappeared (OK 3), as did the unsynced control. Replaying each request twice produced exactly one fourth event in all eight cases. |
| Resume a 0.2.0 project and try rolling back a compact one | The old CLI refused compact writes. The checked v1 export preserved escaped text, owner, head and receipt. The old writer appended to the exported project and both readers agreed. The source stayed byte-identical. |
| Restore event four over a six-event copy after a release and reclaim | Plain verification accepted four. Verification pinned to event six, a request for changes since six and a guarded write all refused the stale copy. |

The guest used a disposable ext4 disk and lost its page cache without shutdown. Its host and storage controller kept power. This does not demonstrate behavior under a physical power cut or a device that falsely acknowledges a flush.

## H003 and H012

A fresh agent saw only the opening paragraph and identified the worker, file, command and decision. In a separate handoff it found 609 of 610 clips, a black frame in clip 301 and the instruction to keep the cards. After an update left the erase title visible it created another task. After the fix a different worker with no conversation history recovered the missing clip, hold, two restores and director approval from `list --context`, then checked `story`. No card was erased.

A returning agent used the released CLI and then the earlier 0.4.0 build on identical five-event copies. Nine commands on each left Alex owning the task at event eight. Ren could no longer complete it. The candidate named the owner in the error. The final package repeated the scripted handoff and upgrade checks. These exercises measure what agents found. [H003 and H012](../../../project.jsonl#L424-L425) still need a person's first impression and a regular user's comparison of effort and mistakes.

## H059

Orca in Xfce flat review spoke these lines in order during keyboard navigation. Excerpts omit paths, IDs and unrelated lines.

> Append an observation. The original title stays unchanged. Read story for later corrections and decisions.
>
> rattletassk: Only the current owner can complete this task. Nothing changed. Ask alex to finish or release it.
>
> Read rattletassk story before acting. Review these notes, decisions and task changes first.
>
> Keep card nine. The second player showed a black frame.
>
> Preserve every card until two restores pass.
>
> Current status with original titles. Later instructions may supersede them.

The test reads Orca's own utterance log and checks for nonzero audio synthesized through Speech Dispatcher and eSpeak NG into a private ALSA file. The first parser dropped multiline utterances. The revised test reads through their closing delimiters. It checks the project bytes after the refused completion. It does not infer that every word played to completion during keyboard navigation.

The seven-page manual passed 28 layout checks with 126 named links in Chrome 157. Its keyboard and accessibility-tree tests ran at 320 and 1280 pixels. In a separate session Orca generated these utterances in order before synthesis, using the existing comparison table for navigation.

> Unexpected receipt
>
> Benchmarks link.
>
> Rattletassk ms
>
> Backlog.md ms
>
> total
>
> 3236.56
>
> 54884.88
>
> Start here link.
>
> All 240 files copied, but photo 183 failed to open.
>
> The last decision was to keep the old disk until a second copy restores.

Run the two reader tests serially. Two launches stopped before testing when Orca reported an existing reader. A private PID namespace let the packaged check finish. Never replace a user's active reader.

The [listener task](../../../project.jsonl#L426) remains open for actual comprehension and navigation by a daily screen reader user.

## Package receipt

The clean build reported 103 PASS lines. Both binaries passed 301 v1 and 259 compact cuts each, 37 corrupt-row cases each, claim races and disconnected sessions. Both eleven-step return workflows made five changes, refused the former owner and finished at ten events with identical rollback reads. The extracted Rattle executable matched the compiled one. The archive passed isolated startup with and without an older executable on PATH.

* Rattle SHA-256 `bd6f935999f1f06be552bb9ac28dac5286afed1fcb66f04e428ac43a2a6e161d`
* Rust SHA-256 `c62d04689a6c718122eb97505aaf35847679f2d6c4091c88015bbbf719e2475f`
* Linux archive SHA-256 `967d7874920e3f07c79c3a4551bf9bd9a715df74ee067bf672c4dd9c72349d2a`

This correctness review used the release suite, independent reviews and the existing improvement gate. The cost comparison was excluded. The release remains unpublished.

## Repeat the checks

From the tested checkout, set `old` to the 0.2.0 binary and `kit` to the extracted rattletassk directory. Use absolute paths. The terminal test expects an isolated Ubuntu x86-64 test host with Xfce, Xvfb, xdotool, bubblewrap, ALSA and extracted package trees for Orca and Speech Dispatcher with eSpeak NG.

```bash
cli="$kit/rattletassk"
python3 tests/roundtrip.py "$cli" "$old"
python3 tests/interrupt.py "$cli"
python3 tests/stress.py "$cli" "$old" torn concurrent
python3 tests/sync_faults.py "$cli"
python3 tests/probes/export.py "$cli" "$kit/examples/checked-export.sh"
python3 tests/upgrade.py "$old" "$cli" "$kit/examples/checked-export.sh"
python3 tests/guest_loss.py "$cli" "$kernel" "$busybox" "$bios"
bwrap --unshare-pid --bind / / --dev-bind /dev /dev --proc /proc --die-with-parent bash tests/orca-terminal.sh "$cli" "$orca_usr" "$speech_usr"
bash tests/orca.sh "$site" "$orca_usr"
```

See [guest dependencies](../../../tests/guest_loss.py), [manual checks](../../../manual/README.md) and [the prior sync fault investigation](durability.md).
