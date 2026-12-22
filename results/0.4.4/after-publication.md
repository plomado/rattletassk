# Correctness checks after 0.4.4

The [published download](README.md) is pinned to b5a5aad. These later changes are on main. Both executables can report 0.4.4. Use the tagged archive digest or the Git revision to distinguish them.

| What happened on the published kit | What to do on 0.4.4 | Regression on main |
| --- | --- | --- |
| A failed session read reported bad UTF-8 even for a directory or a nonblocking pipe. The first write had already committed. | Inspect the stream and the saved keys before retrying. Recover the full predecessor ID. Labels expire with the session. | [eb7525a](https://github.com/plomado/rattletassk/commit/eb7525a4628ef99ed01c72359c13758f1b076355) distinguishes the two I/O errors from a damaged character and clean EOF. [Probe](../../tests/probes/session_input.py) |
| A wrong-owner refusal suggested a command the session cannot run. An invalid note key also received ownership advice. | Send `["story"]` for decisions and `["history","T1"]` with the actual task label for ownership. Fix a malformed key before resubmitting a refused note. | [829b40c](https://github.com/plomado/rattletassk/commit/829b40cc1cecefad9fe2edcfedc544d3c05e1459) separates the two causes. [Probe](../../tests/probes/refused_worker.py) |
| With a broken pipe, full device or read-only stderr, `list --json --context` could return success and a title saying to erase a disk despite a later hold. | Always read `story` before acting. Drain both channels and check the exit status. | [ffc5c63](https://github.com/plomado/rattletassk/commit/ffc5c6326589e8cd7ceeb297b0cf8671755ae3cf) exits 1 before emitting the non-agent JSON if the warning write fails. [Probe](../../tests/probes/context_warning.py) |
| With read-only stdout, a session applied another write after silently losing the first receipt. Agent feedback could also go missing with exit 0. | Stop the sender. Verify the full log and inspect all pending keys before retrying. | [4f27094](https://github.com/plomado/rattletassk/commit/4f27094383f90561f4c5056de007be6800cad762) checks delivery and stops on the first missed reply. [Probe](../../tests/probes/output_fds.py) |
| A write-only input descriptor looked like clean EOF. | Check that stdin is readable and reconcile the number of replies with the submissions. | [56e4055](https://github.com/plomado/rattletassk/commit/56e40558eb9ea1ea950fcd4e19563ba7861086a4) reports the OS error with exit 1 and still accepts a complete final array at real EOF. [Probe](../../tests/probes/session_input.py) |

All four probes caught failures on the published kit. They passed on proved Rattle and the Rust comparison. No log format changed. To roll back, stop writers and compare the saved count, head and story on a copy with the checked 0.4.4 executable.

## Concurrent requests and recovery

The [mixed compiler check](../../tests/claim_epochs.py) runs two proposals for each of two identities. Each identity uses the same key on both binaries. Of four claims, one succeeded, its duplicate replayed the exact receipt and both rivals got stale refusals. Release and completion then competed for the same claim. Both outcomes occurred in the 24 mixed-compiler cases. Four more cases paired a new build with the public kit.

After the original owner reclaimed the task, an old receipt could still be retrieved without dropping the new claim. A torn multibyte tail blocked even a known retry. Repair with the wrong head failed. Correct repair saved the exact fragment. A later project decision made the old guard stale. The test read that decision before using the new guard. Only then did the test reuse the unconsumed key. Claims have no timed expiry.

## Output and recovery

The real Linux fault-injection tests passed on Forge with both compilers. They checked sync and unlock ordering before receipts, failed directory sync, no space and failed truncation. The trace follows each duplicate back to its original descriptor until close. With a limit of four open descriptors, an ordinary read still worked. A write that could not sync the directory returned recovery advice and replayed once. A writable discard sink accepts output and cannot establish that the recipient read it.

## Repeat locally

Run on x86-64-v3 Linux with Python 3.10 or newer and assertions enabled. Follow the [build instructions](../../README.md#build-and-test) for both binaries. Use disposable data.

```bash
set -e
for cli in bin/rattletassk bin/rattletassk-rust; do
  for probe in session_input output_fds context_warning dirsync refused_worker frames replay_gap backup_handoff; do
    python3 "tests/probes/$probe.py" "$cli"
  done
  python3 tests/features.py "$cli" "$cli"
  python3 tests/interrupt.py "$cli"
done
python3 tests/features.py bin/rattletassk bin/rattletassk-rust
python3 tests/claim_epochs.py bin/rattletassk bin/rattletassk-rust
python3 tests/claim_epochs.py bin/rattletassk-rust bin/rattletassk
```

The checks cover H007 recovery, H033 duplicate submissions, H043 conflicting writes and H068 handoff. The copied backup exercise checks what a returning reader can retrieve. The [participant observations](../../project.jsonl#L424-L426) for H003, H012 and H059 are still open. The isolated Ubuntu installs cover part of H082. They share a host kernel and do not establish a full clean-device setup. Process interruption does not establish physical power-loss recovery. H040 was outside this audit.
