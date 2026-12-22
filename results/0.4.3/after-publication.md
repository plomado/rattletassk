# Recovery and handoff after 0.4.3

The [public download](README.md) still contains the original executable and Python example. The version string on a source build can also say 0.4.3. Check the archive checksum or the Git commit before relying on a fix.

| If you have the public kit | Source change | Regression |
| --- | --- | --- |
| Run `worker sky` and `session` without one-shot options. Following their agent help with `--agent` exits 1. | [Standalone help](https://github.com/plomado/rattletassk/commit/4431292a2189a5d14a9d35e168cd6803f6906a65) | [Run both commands](../../tests/probes/standalone_help.py) |
| Save the exact base before claiming. On a delayed task retry, use `since` from that base or the session’s `reviewSince`. Starting at the accepted receipt can omit work by another writer. | [Replay cursor](https://github.com/plomado/rattletassk/commit/c3e350e77eddcbb92bc81a11149aedf5195c5082) | [Follow both emitted cursors](../../tests/probes/replay_gap.py) |
| Check each reply against the pending request. The old Python example can return success for an empty head. Use the [revised example](../../examples/session_receipts.py) and reconcile unexpected replies against the log. | [Receipt validation](https://github.com/plomado/rattletassk/commit/865a27ff44c7f687d970bc94a52c922905af7e4e) | [Check the printed Python against real and damaged replies](../../tests/probes/session_receipts.py) |

In the replay case the worker last saw event 2. A peer created another task at 3, the claim landed at 4 and a hold arrived at 5. The old session instruction showed only 5. Following the corrected instruction showed 3, 4 and 5. Retrying returned the same receipt without appending. The caller must retain the original guard because the event stores its actual predecessor. A replay confirms a past write. Check current ownership before acting.

## What ran

- The public archive matched the separate checksum, release digest, tagged source and internal manifest. Two offline Ubuntu Base installs as an unprivileged user reopened the practice file with and without 0.2.0 first on PATH. Another fresh installation went from two events to six through a claim, decision, retry, wrong-owner refusal, completion and reopen. The seven documented session requests returned the expected final two changes.
- In both formats the independent model reconstructed 103 task histories at the 600-event tag and the 607-event continuation. Each pass checked all shorter nonempty prefixes against a saved head, one mutation per record and 11 exact tail fragments. Ordinary verification alone accepts a clean shorter prefix.
- The ownership matrix allowed 22 and refused 38 transitions per format on append and replay. Releasing and reclaiming with the same identity invalidated old guarded writes even before a later project decision. Claims persist across process death. There is no timer-based lease.
- The local workspace disallowed child tracing. On Forge the downloaded kit and the updated Rattle and Rust builds passed both short and complete interrupted writes with five waiting processes, directory and file sync errors, no space and failed truncation. These are process and system call tests. Physical power loss remains untested.
- The updated guide ran with all three binaries. Damaged examples were synthetic. The tests do not show that the CLI emitted a malformed success. A structurally valid reply still needs matching against the pending request.

## Repeat the checks

Run from the checkout with Python 3.10 or newer and a proved build. Set `public` to the extracted 0.4.3 executable, `archive` to its downloaded tarball and `old` to a verified 0.2.0 executable. Use absolute paths. Check CPU support before launching any executable.

```bash
set -eu
bash tools/platform.sh
cli="$PWD/bin/rattletassk"
python3 tests/published_043.py "$archive"
python3 tests/probes/unpack.py "$public" "$(dirname "$public")"
for n in 600 607 630; do
  python3 tests/history462.py "$cli" "$old" project.jsonl "$n"
done
python3 tests/transitions.py "$cli" "$old" "$public"
python3 tests/daily.py --workflow "$old" "$public" "$cli"
python3 tests/upgrade.py "$old" "$cli" examples/checked-export.sh
for probe in standalone_help replay_gap session_receipts backup_handoff; do
  python3 "tests/probes/$probe.py" "$cli"
done
python3 tests/interrupt.py "$cli"
```

On Linux with a C compiler and permission to trace disposable children, also run `python3 tests/waiting.py "$cli"` and `python3 tests/sync_faults.py "$cli"`. The latter requires strace with injection support.

## Limits of the open checks

The [backup handoff](../../tests/probes/backup_handoff.py) reopens the project from the README example, distinguishes identical titles in refusal messages and preserves both copies. Orca announced the owner conflict and already-open task in order. The manual passed keyboard and accessibility checks across seven pages at 320 and 1280 pixels. The eleven-command daily exercise reopened a saved project, refused the former owner and finished at ten events.

The [project receipts](../../project.jsonl#L623) leave newcomer comprehension (H003), a regular user’s comparison (H012), listener judgment (H059) and a clean physical laptop (H082) open. Energy testing (H040) was excluded. The reviews covered correctness. No performance qualification or new release was attempted.
