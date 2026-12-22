# Rattletassk 0.5.0 Linux candidate

The tested source is [f08feb3](https://github.com/plomado/rattletassk/commit/f08feb3c833595eab09768d13c92781da74f3575). This is an unpublished candidate. Subsequent evidence commits do not change its identity. The [workflow assessment](scorecard.md) describes what the workers understood and what still needed judgment.

| File or check | Observed result |
| --- | --- |
| Source head | 712 events, `6c3bf7f4b44f7766776ffdfa195bebac2f1cabd25a5323a107eae8fa7f62d6fa` |
| Previous published Linux archive, 0.4.4 | SHA-256 `a99a5f946bddbc7cb8b9eda4700a3cb2cde0e97411ff5b6db7064eb06ea6863a` |
| Proved Rattle executable | SHA-256 `0a14fb49ed439175553ff8f06124631d4789ac12159e9f0e11d24ebb9600fd87` |
| Rust 1.100.1 comparison executable | SHA-256 `7ac64d9f72f552b36ac3cc9664491c95e5257e71b75fddf64c5dfb54c8a56863` |
| rattletassk-0.5.0-linux-x86_64.tar.gz | 345,805 bytes, SHA-256 `f1eed959dc53df2f7c4cad1654ef7f6f063c6842f42aa5c308b3f179df629081` |

On a clean checkout with the pinned compiler, set `old` to the verified 0.4.4 executable and `out` to an unused directory. Run `bash tools/candidate.sh "$(git rev-parse HEAD)" "$old" "$out"` from the exact source above. The full run passed. It compiled both backends and checked workflow, claims, recovery, parser and session behavior, manuals, upgrade and rollback examples, and an extracted package. The seven-page manual also built and passed local link checks.

The second local packaging run used the same source and compiler digest. Its archive hash differed. The unpacked trees differed only in the executable and its checksum manifest. All 78 differing executable bytes came from seven embedded temporary paths and the eight-byte GNU build ID. Do not substitute a rebuild for the exact verified artifact.

After transfer we checked the full-run archive digest again. In another empty home with a restricted PATH we checked the source ID, all internal checksums, platform, version, starter and reopened practice log. We reran the workflow suite against the installed binary, the standalone help and replay probes and the guide’s shipped receipt decoder in three modes, including malformed successes. We compared both readers on the unchanged repository history. The first new operation made the old writer stop safely.

The supplemental [shift parity test](../../tests/shift_parity.py) ran against the two candidate executables. It alternated writers for 18 proposals after initialization and retried each with the other executable. It compared text and JSON for six views at each step, withdrew an approved milestone after new evidence, then checked a torn tail on both encodings. From this evidence checkout run `python3 tests/shift_parity.py /path/to/rattletassk /path/to/rattletassk-rust`.

Keep an untouched verified copy before upgrading. Existing logs require no conversion. Upgrade every reader before writing new event types. If reverting, preserve the new history and reconcile changes separately. Review the [workflow guide](../../docs/workflow.md) before using the approval or dependency controls.
