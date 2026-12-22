# Rattletassk 0.4.4

[Source b5a5aad](https://github.com/plomado/rattletassk/tree/b5a5aad29482bcf6f1d8d912616780d25c03bb97) · [Source manifest](SOURCE.sha256) · [Build checks](checks.log) · [Archive digest](rattletassk-0.4.4-linux-x86_64.tar.gz.sha256) · [Release tasks](../../project.jsonl#L631-L635)

The patch delivers the three corrections from [the 0.4.3 audit](../0.4.3/after-publication.md). It requires x86-64-v3 Linux. Retain the previous executable and a separate verified head when testing a copy. Both releases read the same v1 and compact v2 histories. No migration is required.

## Release checks

The clean source checkout and Forge agreed on the manifest. The proved Rattle build and Rust 1.100.1 comparison passed the release script. Both passed the append and replay matrix, failed syncs, partial writes, waiting claims and recovery with historical readers. In each format, the matrix accepted 22 valid transitions and refused 38 invalid ones. A 0.2.0 reader resumed work on the checked v1 export.

The [public archive test](../../tests/published_044.py) takes the tarball path and expects its separate checksum in the same folder. It checks the pinned digest before extracting the archive in a fresh home. Run it in the checkout using Python 3.10 or newer with assertions enabled.

```bash
python3 tests/published_044.py /path/to/rattletassk-0.4.4-linux-x86_64.tar.gz
```

| Change | What the test exercises |
| --- | --- |
| [4431292](https://github.com/plomado/rattletassk/commit/4431292) | Follow standalone help, negotiate a session and generate a worker. Reject misplaced options without changing the project. |
| [c3e350e](https://github.com/plomado/rattletassk/commit/c3e350e) | Follow the supplied retry cursor past another writer’s task, a lost claim response and a later hold. Reject stale commands after release and reclaim by the same person. |
| [865a27f](https://github.com/plomado/rattletassk/commit/865a27f) | Load the extracted Python example, compare it with the packaged guide and decode its seven requests in three modes. Refuse damaged success replies. |

The fresh reader found the keep-disk decision in story and waited for the owner to release before claiming the task. Task history alone omits project decisions. Orca spoke the owner conflict and the separate already-open refusal in order. The built manual passed keyboard and accessibility checks at 320 and 1280 pixels. Human first impressions, daily use and listening judgments remain [open](../../project.jsonl#L424-L426). These checks cover correctness and do not establish physical power-loss behavior.

## Publication

The [public release](https://github.com/plomado/rattletassk/releases/tag/v0.4.4) is pinned to b5a5aad. The [publishing run](https://github.com/plomado/rattletassk/actions/runs/51072980791) uploaded the 273,198-byte kit and separate checksum. The [one-time workflow was removed](https://github.com/plomado/rattletassk/commit/4a27cc7940a5865e67198ad025e0e850b25bda91) after publication.

Both independent Linux downloads matched the candidate and passed all three checks above in clean directories. An unprivileged Ubuntu Base install without Python reopened the practice log at `OK 2` twice, including with 0.2.0 first on PATH. See [the final receipt](../../project.jsonl#L645).

For bugs found after this release, see the [reproductions, workarounds and source fixes](after-publication.md).
