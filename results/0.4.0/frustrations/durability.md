# What can still go wrong after a successful write?

For the newer candidate, see [the dirty restart and rollback results](dirty-restart.md).

December 22, 2026 · [Tested source 7a13895](https://github.com/plomado/rattletassk/commit/7a138955c46081154c37c01462aaef7d94f2d97d) · 0.4.0 rehearsal

A creator wrote the first event and synced the file. Its directory sync failed. A second process could read the project, add a note and report success without ever syncing the name that makes the file reachable. Retrying the same key had the same problem. We reproduced that false acknowledgement on the previous candidate.

## How the write and repair paths behave

[The fix](https://github.com/plomado/rattletassk/commit/a909d3e1a72363d6d9cf19748e798aa22e1f49b9) holds the file lock through both syncs. Each accepted append and replay now syncs the log, syncs its parent directory, rechecks the file identity and unlocks before returning a receipt. Linux documents the separate [directory requirement](https://man7.org/linux/man-pages/man2/fsync.2.html). Start inside an already durable project directory. One writer cannot guarantee the creation of an entire ancestor path.

An append can tear. The CLI keeps the same locked inode and requires a complete LF-terminated record. A rename over it could strand a waiting writer on the old inode. The lock covers cooperating processes on one local filesystem. It cannot protect independent clones or an external replacement.

| Failure forced | Observed behavior on disposable data |
|---|---|
| File or directory sync returned EIO, the directory could not be opened, or the first write hit ENOSPC | The writer withheld the receipt. A keyed retry returned the original event once after recovery. Replaying an old claim after ownership changed left the new owner intact. |
| Backup write or sync, directory sync or truncate failed during repair | No truncation before the backup and its name were synced. The original bytes remained intact on each pre-truncation error. A failed backup write can leave an empty fragment. Inspect all fragments. |
| Repaired file sync failed after truncation | The CLI reported failure. The visible log contained the valid prefix and the backup held the exact tail. Inspect both before acting. |
| A complete but invalid line preceded a partial tail | Verification, story, read, history, list, session, keyed replay, append and repair refused. No partial stdout, changed bytes or new backup. The 18 ordinary and 19 compact cases include wrong ownership on completion, repeated requests, invalid predecessors, bad numeric fields, UTF-8 and compact padding. Other workers may still contribute observations. |
| A whole valid event disappeared | The shorter history can verify internally. Checking the separately saved head, resuming from that head and writing against it all refused. Preserve a trusted head outside the working copy. |

**After a storage error, stop writers and preserve both the source and any fragments.** Compare the last trusted head and outstanding requests with an independent copy. Fix the storage fault before resuming. A later successful fsync cannot prove an earlier writeback error lost nothing. The injected errors verify program behavior, without simulating damaged media.

Each compiler build passed 301 ordinary and 259 compact cuts through a record. Per format the contention run included 64 init retries, 192 claim attempts, 96 delayed retries, 96 updates blocked by a project decision, 96 competing strict writes and kills before and after acceptance.

## Abrupt guest loss

QEMU 8.2.2 ran Linux 6.8.0-31 with a fresh ext4 image, writeback cache and no network. The baseline qemu64 CPU originally crashed on an AVX instruction during init. The revised preflight rejected it before starting the CLI. On Haswell-noTSX we provisioned two directories, wrote and repaired both formats, appended a third event, recorded both digests and created an unsynced marker. The harness killed QEMU without an unmount, booted a new guest and remounted the same image.

The unsynced marker disappeared. Both repaired fragments matched the original torn bytes. Both histories reopened at three events and contained the second worker’s note. Each file had the same SHA-256 before and after the stop.

- Ordinary log `fa336bb0ff4a70ab5fd5a19c5c7c581eec175ba1f59b8018b328c453549d4ec6`
- Compact log `6590232c2069be7965f5e49d1b66913a075f2b52ca69231602acff1c8fe66827`

This loses guest RAM. Host caches and power stay available. No physical power cut was performed. Drive firmware, a controller that mishandles flushes and host power failure remain untested. None is a stated publication prerequisite.

## What holds the release

The [release helper](../../../tools/release.py) requires the verification task to be complete. The independent review traced the human commitments to [event 287](../../../project.jsonl#L287) and [event 362](../../../project.jsonl#L362). They are recorded acceptance decisions. The tool cannot infer a human result. The other two checks have their own [device task](../../../project.jsonl#L288).

| Rule | Rechecked | Remaining evidence |
|---|---|---|
| H003 | The opening names the worker, failed photo, file, story command and decision to keep the original. Help and the handoff ran in disposable directories. | Show a newcomer the opening for ten seconds, hide it and record their unaided answers about user, input and result. |
| H012 | 0.2.0 and the candidate started from identical five-event copies. Both workflows used 11 commands, made five writes, rejected the former owner and ended at OK 10. Both readers agreed on each resulting file. | Have a regular user repeat the [restore task](../../../docs/verbs.md#first-fix-and-retest) and report mistakes, help needed and effort. |
| H059 | Built all seven pages. Chrome 157 exposed 125 named links and passed 28 layout checks. The keyboard, accessibility tree and axe checks passed at 320 and 1280 pixels. Orca 46.1 emitted the code example, both table headings, both totals and the failed photo in order. See the [screen reader procedure](../../../manual/README.md). | The screen reader itself ran. A daily user still needs to locate the second example, read the labeled totals and return to the restore instructions without sight. Record any misleading or missing announcements. |
| H040 | With networking denied, EOF after an empty session, a read or an incomplete write exited without changing the file. The next writer reused the unused request key once. | Device energy remains unverified and separate. This run excluded performance work. |
| H082 | The [processor check](../../../tools/platform.sh) now catches an unsupported guest. Both [practice projects](../../../examples/first-project.sh) use demo on writes across six login values. The proved source build and extracted archive ran as UID 1000 in Ubuntu Base without Python or network access. | The toolchain was supplied. Acquiring and installing it from scratch on a clean device remains a separate check. Check each new host before running a copied executable directly. |

The [release selection fix](https://github.com/plomado/rattletassk/commit/37ce80dc03a3d539f2316570ae7f145861dbb70e) caught an unsafe program on PATH that previously passed by testing a same-name program in the project folder. The helper resolves the selected target before reading and reuses it through the final guarded snapshot. Keep that file in place and verify its checksum.

## Reproduction

Follow the [manual rehearsal](../../../RELEASING.md) from the source above. Use the previous release, a prior session-capable build, the two candidate executables and the extracted Rattle program. Keep the original files read-only. The [earlier rehearsal](stress.md) describes the Ubuntu Base fixture and manual checks.

```bash
set -eu
for cli in "$unpacked" bin/rattletassk-rust; do
  python3 tests/probes/dirsync.py "$cli"
  python3 tests/sync_faults.py "$cli"
  python3 tests/probes/badrows.py "$cli"
  python3 tests/interrupt.py "$cli"
  python3 tests/roundtrip.py "$cli" "$old"
  python3 tests/stress.py "$cli" "$old" torn concurrent
  python3 tests/daily.py --workflow "$old" "$prior" "$cli"
done
python3 tests/guest_loss.py "$unpacked" "$kernel" "$static_busybox" "$seabios_directory"
```

Use Linux strace with injection support, libseccomp, QEMU, cpio, mkfs.ext4, SeaBIOS and a guest kernel with built-in ext4 and virtio block support. The guest test uses the static Rattle executable. It fails as inconclusive if the unsynced control survives.

The clean candidate run produced 98 PASS lines, including the previous reader on the ordinary log and an exported compact log. The count describes script output. It does not count independent tests or human approvals.

| Artifact | SHA-256 |
|---|---|
| Proved Rattle executable | `d6b4b70661d3d60b2bdb419b56bff36246a124702c3c115c90f21ec42e45bea9` |
| Rust comparison executable | `6e18a59b15684adf512d6f4d05eb1a3145ba3d4c2b7fc00e156f9fa1f985f498` |
| rattletassk-0.4.0-linux-x86_64.tar.gz | `d7f4fe5bbf31537034bf04acbe32979b46c7b4a02a0a76054e4b9df6bf7172df` |

The four behavior changes received independent design review and five separate correctness, trust, test, diff and user judgments apiece. See [the task history](../../../project.jsonl#L366), including the blocked first processor patch. This was a correctness-only audit using ordinary tasks. The full improvement comparison also runs resource measurements and was excluded. No thresholds changed. The local rehearsal did not create a tag or upload an archive.
