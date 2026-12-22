# Can a worker trust the handoff after a crash?

December 22, 2026 · [Original 462 events](https://github.com/plomado/rattletassk/blob/d2fb5b6/project.jsonl) · [Reproduction steps](../../../RELEASING.md#can-the-next-worker-trust-an-interrupted-handoff)

A fresh agent started with the log and a 0.2.0 reader, without the conversation. It found the public release, the older 0.3.0 hold and the unresolved status in the newcomer task. In a disposable copy another writer then changed the decision. The first proposal failed because the head had changed. After reading the intervening event the agent reused the unspent key at the new head. One claim survived.

A shorter copy that ends on a whole event can pass `verify`. Save the head separately when handing off a project. On arrival, run `rattletassk --at "$saved_head" verify` to check for an exact match. If it fails, use `rattletassk since "$saved_head"` to check for later changes. If that head is missing, preserve both copies and reconcile them before writing.

## Changes on main since the download

The two new runtime fixes follow the earlier refusal fix at 927a039. The [public archive](https://github.com/plomado/rattletassk/releases/tag/v0.4.0) is still b44d0f0. Its SHA-256 begins with `967d7874`. The [rehearsal](https://github.com/plomado/rattletassk/tree/67750b5687956f1ebbf197adc5514e76e0b30416) built both compilers from a clean checkout. Its separate local archive has SHA-256 `6d5a14ba7e26957060c21556d62b5f27b9662e4e5b4704423dd8598a89b155b2`. Both report 0.4.0. No tag, published asset or release checksum changed in this audit.

| What went wrong | How to reproduce and verify the fix |
|---|---|
| The refusal test still looked for an old command line. A worker following the suggestion could miss an intervening hold if the guard disappeared. | [4d9f246](https://github.com/plomado/rattletassk/commit/4d9f246) parses the suggested arguments for implicit and explicit actors. A later decision stops both claims and the bytes stay unchanged. The [duplicate-title cases](../../../tests/probes/refusals.py) also exercise the post-release errors from 927a039. |
| The session parser treated a vertical tab outside a string as whitespace. An invalid request could create the project or change receipt mode. | [52637de](https://github.com/plomado/rattletassk/commit/52637de) rejected 178 malformed requests per format. [The test](../../../tests/probes/frames.py) preserves quoted Unicode, CRLF, valid retries and a complete request ending at EOF. A cut inside a UTF-8 character ends the session. Check earlier receipts before restarting. |
| A pasted line separator made part of a note look like another decision. Invisible direction controls could reorder the display. | [734feff](https://github.com/plomado/rattletassk/commit/734feff) escapes these characters in `story`. [The test](../../../tests/probes/story_lines.py) decodes the displayed string and checks the original bytes, JSON, combining marks and emoji. A reviewer saw 17 lines on the control and four events plus one head with the fix. |
| The session instructions told people with a working download to compile again. | [977fba6](https://github.com/plomado/rattletassk/commit/977fba6) distinguishes old candidates from the checked archive. The published binary answered command help without creating a log and ran the seven example requests, with five accepted writes and two snapshots. |

## What replay established

The first 462 lines have SHA-256 `5629231ef2b2fa934a532a846a26acfc7d312f74e30e55f9e54170a6f575af4d`. The final event ID is `9cacc3aa0ca32a201b2dd786b03b69b54b1038cd50d801094bca24c751ff09b5`. Later receipts stay outside that fixture.

- [Independent replay](../../../tests/history462.py) rebuilt every event ID, state, owner, task history and session label. Both encodings matched all 70 tasks. For each encoding, 461 stale prefixes failed the saved-head check, 462 mutations failed without partial output, and 11 repairs saved the exact unfinished bytes.
- [Malformed rows](../../../tests/probes/badrows.py) exercised 38 v1 and 39 v2 cases including repeated fields with fresh digests, invalid transitions, overflows and noncanonical encodings. Ten read, retry, write and repair paths refused each case. Adding a fragment after a corrupt complete row did not make repair legal.
- [Torn writes and contention](../../../tests/stress.py) covered 301 v1 and 259 v2 cut positions per compiler. In each format, 64 competing initialization requests shared a receipt. Of 192 claim requests, 96 were accepted and the rest replayed. A new decision stopped all 96 stale updates. Exactly one of 96 strict writes won.
- [Five live waiters](../../../tests/waiting.py) opened the same log while a writer held an exclusive lock. After a complete write and SIGKILL, the lock cleared, two retries got the same receipt and the competing claim failed. A kernel-limited 51-byte write left all five unable to proceed until repair. No takeover timer is needed. A saved claim still belongs to its owner.

## Lost power and older readers

[Forced termination of the ext4 guest](../../../tests/guest_loss.py) interrupted eight workers. After reboot the SHA-256 values of both acknowledged prefixes and both synced fourth events matched their pre-kill values. Both unsynced writes disappeared along with the unsynced control file. Each unsynced history verified at three events, then reached four with one occurrence of the key after two attempts. The partial append and interrupted repair each preserved their fragments. This tested the loss of guest state. A physical drive losing power remains untested.

[Injected I/O failures](../../../tests/sync_faults.py) covered failed file and directory sync, full storage, backup ordering and truncation. The [117-byte short write](../../../tests/interrupt.py) left both copies when repair failed. A later retry saved one event.

The [upgrade and rollback exercise](../../../tests/upgrade.py) began with a real 0.2.0 project and a separate compact project. We repeated the compact case using a proved build of the [0.3.0 candidate](https://github.com/plomado/rattletassk/tree/2ff2a3c4b33f92d71fdc3b7a8f4958df88b8c944) to create the file. A stale owner could retrieve a historical claim receipt without taking the task back. The older reader refused direct compact writes. On a checked v1 export it agreed on the active owner, reopened the file and wrote an update. The source stayed byte-identical. Against the published 0.4.0 executable, both new builds passed 12 CLI comparisons, 18 session exchanges, restart and four negative controls.

For the same checks, run these from the reviewed checkout. Set `cli` to each new executable, `old` to 0.2.0, `public` to the published 0.4.0 executable, `prior03` to that 0.3.0 candidate and `kit` to the unpacked rehearsal directory. The [guest and Orca instructions](dirty-restart.md#repeat-the-checks) cover the separate Linux environment.

```bash
set -eu
unset PYTHONOPTIMIZE
python3 tests/roundtrip.py "$cli" "$old"
python3 tests/interrupt.py "$cli"
python3 tests/stress.py "$cli" "$old" torn concurrent
python3 tests/sync_faults.py "$cli"
python3 tests/upgrade.py "$old" "$cli" "$kit/examples/checked-export.sh"
python3 tests/upgrade.py "$old" "$cli" "$kit/examples/checked-export.sh" "$prior03"
python3 tests/features.py "$public" "$cli"
python3 tests/daily.py --workflow "$old" "$public" "$cli"
```

## The five open checks

The repository check verified all 100 rule definitions. The [earlier assessment](recheck.md) and participant tasks distinguish executable checks from human observations. The interface is a command line. There is no interactive board or TUI.

| Rule | Evidence from this run | Still open |
|---|---|---|
| [H003](../../../project.jsonl#L424) | The public archive ran the opening note and help. The practice scripts reached two events from the archive and three from source. The README now explains how to add a correction without breaking history. | Hide the opening after ten seconds. Ask a newcomer who uses it, what they bring and what they learn. |
| [H012](../../../project.jsonl#L425) | On copies of the same five-event history, 0.2.0 and each current build completed eleven commands, made five changes and refused a former owner. All finished reopened at event ten. The older reader read the same bytes. | Have a regular user compare mistakes, help needed and effort. Check that they noticed the newer instruction before acting. |
| [H059](../../../project.jsonl#L426) | The seven-page local manual passed 28 layouts and exposed 128 named links. Orca reached the second code example, both column labels and totals, then the failed photo and the instruction to keep the disk. The Xfce terminal run synthesized audio, preserved project bytes and distinguished two same-title tasks. | A daily listener must find the example and explain the change, refusal and safe next step unaided. |
| [H040](../../../project.jsonl#L288) | With networking denied, EOF and SIGKILL during an incomplete session left no queued action. A new writer used the unspent key once. | Energy testing was excluded from this run. |
| [H082](../../../project.jsonl#L288) | A fresh download of the pinned compiler archive matched the README digest. The isolated Ubuntu Base build as UID 1000 without Python reached three events. Separate archive installs with and without 0.2.0 on PATH reached two events. | The host downloaded the compiler before the isolated build. The separate clean-laptop exercise remains open. |

Orca terminal excerpts from the extracted rehearsal, before the long IDs, in the order checked by [the speech test](../../../tests/orca-terminal.sh).

> rattletassk: complete refused for task #2. Only the current owner can complete this task. Nothing changed. Ask alex to finish or release it.
>
> rattletassk: reopen refused for task #6. Already open. Nothing changed.

The original download checklist omitted `mktemp` and did not check the temporary directory. [9453659](https://github.com/plomado/rattletassk/commit/9453659) adds those checks. The first successful installation still hid two dependencies. Removing `sed` and `basename` one at a time stopped the compiler wrapper at lines 69 and 83. [8049d90](https://github.com/plomado/rattletassk/commit/8049d90) lists both before download. The [clean setup test](../../../tests/clean.sh) removed each required tool in turn, set TMPDIR to a file and finally built with only the documented commands on PATH. A separate [Ubuntu Base run](../../../tests/install-toolchain.sh) verified the compressed archive and compiler digests before the proved build and practice project.
