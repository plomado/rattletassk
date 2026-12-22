# Rattletassk 0.4.0

[Published v0.4.0](https://github.com/plomado/rattletassk/releases/tag/v0.4.0) · [Source b44d0f0](https://github.com/plomado/rattletassk/tree/b44d0f0b9bd16104f912b1a04ce4060c80899159) · [Archive digest](rattletassk-0.4.0-linux-x86_64.tar.gz.sha256) · [Tagged source manifest](SOURCE.sha256) · [Publication receipt](../../project.jsonl#L442)

[Run 51044574073](https://github.com/plomado/rattletassk/actions/runs/51044574073) created the tag and attached the checked archive and checksum. The public download matched the original byte for byte. All internal checksums passed. In two separate Ubuntu Base environments without Python, an ordinary user reached `OK 2` and reopened the same head. One environment had 0.2.0 first on PATH. Upgrade, rollback and recovery after an interrupted append passed for both formats.

The tagged archive retains the build-time candidate wording. Use the release page and digest above to identify the public build. Verify the source manifest at the tag. Later commits on main contain the receipts.

[Recovery, handoff, Orca and rollback results for b44d0f0](frustrations/dirty-restart.md)

[Post-release replay of 462 events, five waiting processes, setup and speech checks](frustrations/replay-462.md)

The [original review](../../docs/verbs.md) records why the first build was stopped.

The [previous correctness audit](frustrations/durability.md) covers 7a13895. The three participant observations remain open separately.

The [earlier rehearsal and remaining sign-offs](frustrations/stress.md) cover source 58e65d6. The checks and digests below describe the earlier candidate.

[Post-release audit, corrected refusals and setup checks](frustrations/after-publication.md)

## Earlier rehearsals

**Original hold after the [first-use review](../../docs/verbs.md).** Verification reopened at [event 102](../../project.jsonl#L102). The earlier results below describe the original build and the checks available at that time.

**Verified locally on Linux x86-64. CLI publication remains open.** The [public manual](https://plomado.github.io/rattletassk/) is independently deployed. No CLI release tag or hosted asset was created.

[Exact source 69fea19](https://github.com/plomado/rattletassk/commit/69fea195cb3b5f2f644de994195255c96dac4c36) · [Plan and receipts](../../project.jsonl#L46-L76) · [Manual procedure](../../RELEASING.md) · [Rehearsal checksum](rehearsal-69fea19/rattletassk-0.4.0-linux-x86_64.tar.gz.sha256)

See the [100-rule audit](frustrations/README.md) for the later retest of this candidate and the released CLI.

### Earlier evidence

| Check | Observation |
|---|---|
| Source | All 40 inputs matched the [manifest](rehearsal-69fea19/SOURCE.sha256) before and after packaging. Verify at the source commit. Later receipts changed the log on main. |
| Build | The proved Rattle path produced 458,224 bytes. Rust 1.100.1 produced 4,656,368 bytes. Both reported 0.4.0. |
| Behavior | Both builds passed the CLI, sessions, corruption, coaching, review, release and Afterlight checks. All demos and the 2, 10 and 50 worker exercises ran. The README screenshots are from 0.2.0. The refusal, retry and guarded update sequences still worked with updated instructions. |
| Review | The old checker accepted a simulated author-only completion. The new checker rejected it. The review protocol test uses a temporary Git repo, controlled reviewers and a timing stub. The separate resource comparison used real executables. The bootstrap that replaced the checker is recorded as task 52. No independent model verdicts are claimed for that change. |
| Readers | The packaging run used an earlier 0.2.0 build. A second check used the recorded 0.2.0 release reader. Both matched v1 reads through event 71 and verified an export from compact storage. Keep the original file and last trusted head before rollback. |
| Archive | 256,976 bytes. Extraction, SHA256SUMS, source ID, version, demos, concurrency, session, compact and Afterlight checks passed. |
| Readiness | The candidate verified event 76 and passed the improvement gate and release readiness against that snapshot. Publish only after checking the tag and hosted download separately. |

[Performance trace](performance.jsonl) covers the two candidate executables at 1,000 through 1,000,000 synthetic events. Warm median verification for Rattle was 1.969 ms at 1,000 and 1,704.869 ms at one million on this VM. The [paired tool comparison](../../bench/results/0.4.0/README.md) used a separate Rattle build. Its source, proofs, build script and VERSION matched the release stage byte for byte. The executable digests differ, so those measurements belong to the benchmark build.

### SHA-256 for the earlier 69fea19 rehearsal

| Artifact | Digest |
|---|---|
| Rattle compiler | `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` |
| Candidate executable | `d27951311edbd2e8a6f7cb8de065dce7c56426f37ba96989acfc85e518c9545c` |
| Rust comparison | `628e809878a5136d1b55f6654afc606db512b70d4e382f77aa78392cdaba07aa` |
| Packaging reader | `375d43ce70fcb0e767907df1f1e97d0b9001ce899af3e232833a059b6fbf93f9` |
| Released reader | `a8a3edf8da8fe7fffa66b93f8d0165a04efda92873b865d2a2cbf1e6bd032f49` |
| Build-host checks.log | `f5afd46d6efb6a5987dd4275975bf14f2e2c0ba611d624d5d52986542f112ede` |
| Manifest | `b11b9f25e838fd21c0ec54dd3df78861643a0869e3ee3d636a6a495b49fccc07` |
