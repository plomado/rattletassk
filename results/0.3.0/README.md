# Rattletassk 0.3.0 candidate

[Source commit 2ff2a3c](https://github.com/plomado/rattletassk/commit/2ff2a3c4b33f92d71fdc3b7a8f4958df88b8c944) · [Release tasks and receipts](../../project.jsonl#L18-L33) · [Reproduction steps](../../RELEASING.md) · [Archive checksum](rattletassk-0.3.0-linux-x86_64.tar.gz.sha256)

**Local candidate verified. Publication pending.** Use the source commit above if publishing this exact candidate. The later commit containing these results and log entries records evidence after packaging.

| Check | Observed result |
|---|---|
| Source identity | All 28 inputs matched the source manifest. Both Linux x86-64 builds reported 0.3.0. |
| Build | Rattle 3237c1496 with the proved build path, 445,936 bytes. Rust 1.100.1 comparison, 4,654,704 bytes. |
| Release tracker | Repeated plans created no duplicates. Stale plans failed. Reopening a prerequisite blocked readiness. |
| Contention | 50 independent claims and updates succeeded. A contested claim had one winner and 49 stale proposals. A project decision stopped all 50 stale workers. |
| Compatibility | 0.2.0 and 0.3.0 read identical v1 project bytes. The older CLI accepted an exported v1 copy of a compact project. All 999 example events round-tripped. |
| Packaging | The extracted program passed manifest and version checks, demos, session, compact and Afterlight tests. The archive occupies 251,067 bytes. |
| Handoff | The new CLI wrote events 30–33. The previous CLI verified the same 33-event chain. The release tracker accepted the four prerequisites and left publication open. |

The [performance run](performance.jsonl) used synthetic v1 histories and separate CLI processes on one VM. Median warm Rattle verification took 2.001 ms at 1,000 events and 1,589.874 ms at one million. The 10,000-event append results include unusually slow measurements. These samples do not establish a consistent scaling curve. Session and compact mode have different costs.

## SHA-256

| Item | Digest |
|---|---|
| Rattle executable | `1d396519e02a1697c2f8ae79bb16446241f93c95895bf30979636249cb732e78` |
| Rust executable | `6a59a6611be86a1235bf25113582573487f62595f052f5bf42f721c8140710d5` |
| Prior reader | `a8a3edf8da8fe7fffa66b93f8d0165a04efda92873b865d2a2cbf1e6bd032f49` |
| Build host checks.log | `44ec30288c1c5e113d2352fb6c849892fb294d62f3f049dcb3f846cd17fc378d` |
| Transfer manifest | `c0b89860cbfa7872b61a058e61ca5ecc3d1330c04aad14064b34fc3ad8827517` |
