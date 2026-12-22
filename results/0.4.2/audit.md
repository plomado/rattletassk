# What survived the 0.4.2 handoff?

[Public archive and build record](README.md) · [Which source to test](../../RELEASING.md#can-the-next-worker-trust-an-interrupted-handoff)

## Read the exact file first

The [independent replay model](../../tests/history462.py) checks each request key, predecessor, event digest, task transition and owner. It compares every task history, the complete story and the session labels with the compiled CLI. It repeats those checks on a separately encoded compact copy. The 0.2.0 control must accept the original and refuse a direct write to compact storage.

| Saved prefix | Task histories | Older nonempty prefixes checked per format | Mutations per format |
| --- | ---: | ---: | ---: |
| Before planning 0.4.2 | 85 | 543 | 544 |
| Tagged source | 93 | 560 | 561 |
| After the audit | 96 | 587 | 588 |

Both encodings matched. The run also recovered 11 exact fragments per format and prefix. The first row includes deletion of the last event. That file correctly verified at 543, yet a write using the separately saved head from 544 failed. Treat a missing receipt as unresolved even if every remaining record is valid.

The [upgrade rehearsal](../../tests/upgrade.py) forks the same project after two events. Each branch ends with six events and the same owner. A different decision makes the heads differ. Guarded reads and writes refused the sibling. On the correct branch, 0.2.0 and 0.4.2 produced the same canonical records from a checked v1 export. A real line separator and the literal characters `\\u2028` survived. The older story can look different.

## Interrupted work

The downloaded CLI rejected every interior cut in the test note, 301 positions in v1 and 259 in compact storage. Each run included a split inside a multibyte character. The contention test exercised 192 competing claims per format. Five waiting processes observed a complete write or a torn tail after the writer was killed. Retry after the necessary repair saved one claim. These are process and filesystem fault tests. They do not simulate the full behavior of a particular disk losing power.

Run from the current checkout with the verified absolute paths to 0.4.2 in `cli`, 0.2.0 in `old`, the 0.3.0 compact writer in `prior`, and the extracted 0.4.2 directory in `kit`.

```bash
set -eu
unset PYTHONOPTIMIZE
python3 tests/upgrade.py "$old" "$cli" "$kit/examples/checked-export.sh" "$prior"
python3 tests/stress.py "$cli" "$old" torn concurrent
for check in waiting interrupt sync_faults; do python3 "tests/$check.py" "$cli"; done
for check in badrows queue selection; do python3 "tests/probes/$check.py" "$cli"; done
```

## What changed on main after the tag

- [20e9cb9](https://github.com/plomado/rattletassk/commit/20e9cb952f883d37825b4c77e03bbcb24ca517c8) fixes a wrong executable in the improvement helper. A bare name follows PATH. A local file requires an explicit path or a PATH entry pointing there. Prefer a verified absolute path. The helper itself is a review control, so an older in-progress experiment needs fresh review if controls change.
- [09a872b](https://github.com/plomado/rattletassk/commit/09a872b98ae74f86400cc44418ad3e2b7bad1d7f) clarifies the upgrade check above. Older starter text still suggests comparing stories.
- [2dff4f3](https://github.com/plomado/rattletassk/commit/2dff4f3d5728d35a75ae5e2999d3484b99e7268b) separates a claim key from the worker ID. Appending `.take` to a 96-character worker produces an invalid key. A saved independent key returned the original receipt even after a later decision.

## What a person still needs to try

The [four observation records](../../project.jsonl#L583-L586) distinguish the repeatable checks from what remains open.

| Rule | Evidence from this release | Remaining observation |
| --- | --- | --- |
| H003 | An independent agent found the box-office restriction, reopened the practice project and followed the corrected seven-request example. | Ask a newcomer to describe the purpose after ten seconds. |
| H012 | A saved 0.2.0 workflow reached the same ten-event outcome on both releases. It refused a former owner without writing. | Have a regular user compare mistakes and requests for help. |
| H059 | Orca read the UTF-8 refusals, the owner conflict on task 2 and the already-open state on task 6. The six-event log stayed unchanged. The manual keyboard route returned to the decision to keep the old disk. | Check which instruction a daily listener understands without seeing the screen. |
| H082 | Ubuntu Base as uid 1000 passed fresh installs with and without a prior CLI on PATH. A separate isolated root extracted the pinned toolchain, built the checked binary and reached three events. | Repeat setup on a clean physical device. |
| H040 | No energy measurement was attempted. | Device energy use is outside this correctness audit. |

The release tag is unchanged. The rendered manual was tested locally. Publishing the separate documentation site is independent of releasing the CLI.
