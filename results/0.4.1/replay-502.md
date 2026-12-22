# What a new worker could trust after 502 events

December 22, 2026 · [Frozen project](https://github.com/plomado/rattletassk/blob/3d8d50f3e52815a84e5e3478e9aebfedb2c640e4/project.jsonl) · [Public release and installation](README.md)

## Two defects found in the public download

A task belonged to `local`. A process with invalid UTF-8 in its Unix `USER` value could complete it without naming a worker. Both 0.4.1 builds treated that value as a missing login. On the release, use **an explicit worker name** before a write, such as `--by pat`. If this happened in a project, read the affected task history and reconcile any work attributed to `local` before acting. Worker labels rely on cooperation and do not authenticate anyone.

An invalid byte in a command argument also aborted the executable before command dispatch. The Rattle process exited on signal 4 and the Rust build on signal 6. Use UTF-8 command arguments. Avoid silently replacing bytes in an identifier or request key.

Both corrections are on main after the tag. The release download still contains the original behavior.

| Source change | What the replay proved |
|---|---|
| [30a7a18](https://github.com/plomado/rattletassk/commit/30a7a1826dcde224ee62e937d87eb04bddca06c1) | A malformed login cannot initialize, claim, replay a local claim, release it or finish it implicitly. Unset USER, explicit workers, reads, tail repair and sessions still work. |
| [06f8893](https://github.com/plomado/rattletassk/commit/06f8893c68b1933a9932487470cb6ca177395a0d) | Malformed arguments return exit 1, empty stdout and one diagnostic that omits the argument contents. Agent mode returns JSON. All eight argument positions were checked. Correcting and retrying a key saved a single note. |
| [e5db125](https://github.com/plomado/rattletassk/commit/e5db125c12a850fff57878f0694a239b99c114f1) | The release probe now tests an actual SIGINT even if its parent ignores or blocks that signal. All nine combinations of three executables and three starting signal states passed. |

The test reviewer caught a hole in the first argument check. A wrapper that reported argument 99 for every error still passed. The repeated review rejected all six altered runs. Each runtime fix passed separate correctness, trust, test, diff and user reviews. The two builds used for the wider replay have the same source as 06f8893. Only the argument probe changed in the last review.

## Replay and state transitions

The first 502 lines have SHA-256 `e2f3176b5eef9bedeca7c36252e7075aba832e8515051ca28202af7ac5c2951f`. Their last event ID is `5a584c39ff8da661b8584018dcae279e6127c74797db3397ac0ced0b1f4970e3`.

- The independent model agreed on all 76 task histories, owners, states and session labels in the original and compact encodings. It checked every prefix against the recorded head at that point. All 501 older nonempty prefixes per format failed the final saved-head test. Each format rejected 502 mutations and preserved 11 exact repair fragments.
- The transition check started with real 0.2.0 and 0.3.0 writers. It tried five actions by two different actors at six points from creation through release, a second claim, completion and reopening. Each encoding accepted 22 and refused 38. Replaying independently generated events with fresh digests and an earlier clock gave the same decisions. Ownership, creation sequence, last change and retry receipts matched.
- The public download and both revised builds agreed. Sync failures, aborted exports, truncated first writes, waiting processes, rollback, receipt delivery, stale proposals and the 999-event festival example were repeated on both revised builds.

## First use and returning workers

| Check | Observed | Still open |
|---|---|---|
| H003 | The independent reader reopened the source exercise at three events. The published starter produced two. The manual now distinguishes the two exercises and says when sessions became available. | A newcomer’s unaided ten-second answer. |
| H012 | Every five-event restore copy reached ten events after five changes, one refused former owner and a final reopen. The older reader agreed. | A regular user's comparison of confusion, effort and mistakes. |
| H059 | The published executable passed the original Orca terminal check. Both new errors were also spoken in the revised build. The keyboard route visited the second manual example and returned to the decision to keep the original disk. | A daily listener’s unaided interpretation. |
| H082 | Two isolated installs of the fresh asset used an unprivileged user without Python, including an older command on PATH. | Acquisition through installation on a separate clean laptop. |
| H040 | With the network disabled, an incomplete request at EOF or process death left no queued work. | Device measurements were excluded. |

The terminal check captured these Orca utterances and verified synthesized audio and unchanged project bytes.

> rattletassk: USER is not UTF-8. Nothing changed. Put --by NAME before the command with your worker ID.
>
> rattletassk: Argument 2 is not UTF-8. Nothing changed. Re-enter that argument as UTF-8.

## Repeat on disposable inputs

Use the [release setup](../../RELEASING.md) and Python with assertions enabled. Set `cli` to an absolute executable path. Set `old` to 0.2.0 and `prior` to the proved [0.3.0 candidate](https://github.com/plomado/rattletassk/tree/2ff2a3c4b33f92d71fdc3b7a8f4958df88b8c944). Run from the checkout root.

```bash
set -eu
unset PYTHONOPTIMIZE
python3 tests/history462.py "$cli" "$old" project.jsonl 502
python3 tests/transitions.py "$cli" "$old" "$prior"
for mode in default ignore block; do
  env --"$mode"-signal=INT python3 tests/probes/delivery.py "$cli"
done
```

The following two probes deliberately fail on the public 0.4.1 control. Use them with the revised source build. For the optional speech test use the [isolated terminal setup](../0.4.0/frustrations/dirty-restart.md#repeat-the-checks) and append `bytes` to the existing terminal test arguments.

```bash
python3 tests/probes/login_bytes.py "$cli"
python3 tests/probes/argument_bytes.py "$cli"
```
