# What still holds 0.4.0

See the [latest correctness audit](durability.md) for the five open rules, interrupted writes and the newer package. The evidence below remains tied to its original build.

December 22, 2026 · Linux x86-64 · local rehearsal only

A release check accepted unrelated work. A rejected write could stop every worker. A fresh archive could silently start 0.2.0. Long examples could hide text from keyboard users. These were reproducible defects. This follow-up to the [33-rule review](recheck.md) records what changed and where human judgment still matters.

## Release decision

Keep verification open. The [release helper](../../../tools/release.py) requires completed scope, build, verification and package tasks, a clear improvement review, matching versions and another first-use check. It does not test five rule numbers. The independent challenge found three explicit conditions in [verification event 287](../../../project.jsonl#L287). The [device follow-up](../../../project.jsonl#L288) is a separate task. Neither automated results nor a reviewer can waive the recorded conditions.

| Rule | Evidence from this run | Remaining decision and owner |
|---|---|---|
| H003 | At word 110 an independent reader had only part of the first command. A second reader given the revised opening named the folder, story command, failed restore, second copy and reason to keep the disk. | Verification stays open. The CLI maintainer should give a newcomer ten seconds with the opening, close it and ask who uses it, what to bring and what it returns. Record the unaided answers. |
| H012 | The same five-event v1 seed took 11 commands on each build. Both needed five successful writes, rejected the old owner's completion without changing bytes and ended at OK 10. Both readers returned identical history for each resulting file. | Verification stays open. A regular user should repeat the [backup exercise](../../../docs/verbs.md) on the old and selected builds. Record extra steps, help requests, mistaken writes and missed decisions. The scripted comparison excludes setup. |
| H059 | Orca 46.1 reached the decoder, both labeled totals and the return instructions in Chrome 157. The automated keyboard and axe checks also passed. | Verification stays open. A daily screen reader user should find the second example, read both labeled totals and return to the instructions without sight. Record assistive technology, browser, spoken output and any help required. |
| H040 | The session waited for input with no observed CPU or scheduler activity in the tested intervals. | Separate device check. Compare visible, minimized and offline windows on the same laptop with a power meter. CPU counters do not establish battery life. |
| H082 | The proved source build and the verified archive both ran as UID 1000 without Python or network access in Ubuntu Base. | Separate fresh-device check. The toolchain was supplied, and the host kernel was shared. A clean laptop trial must include acquiring the toolchain and documenting any missing packages and who can provide them. |

The three manual checks concern the exact version people receive. A broken install or an inaccessible command still deserves a fix regardless of whether the release helper can detect it. The earlier source and archive receipts for 69fea19 cannot qualify a later executable.

## What failed and how to repeat it

1. **Startup.** After changing directories, a bare command returned 127 or ran the old release. The original exercise also needed Python. The [archive fix](https://github.com/plomado/rattletassk/commit/d6709ac97c20befb976d9b8f7928c8d6dd7a4bcf) uses the verified executable from its own folder. Review caught a path ending in a newline that selected a sibling executable. The startup probe now includes that decoy. The archive exercise creates two events. The source exercise creates three.
2. **Stalled diagnostics.** Fill the error pipe, submit a stale write and leave the consumer stopped. Before [the lock fix](https://github.com/plomado/rattletassk/commit/8eddd981db512a25d19c06bdf81f21fefdd415a5), a second writer could not acquire the lock. Now it can proceed. The rejected process can still wait for its consumer. Successful writers hold the lock through synchronization and the final path check. A diagnostic sent to /dev/full now exits with status 1 instead of crashing. Verify and retry the original key. If a task prefix has since become ambiguous, supply its original full ID.
3. **Manual.** Axe flagged six scrollable examples at 1,280 pixels and eleven at 320. The previous width check exempted local scrolling and the speech test accepted one value. [The revised manual](../../../manual/README.md) wraps text visually. The new test compares both Sessions samples to source, parses seven JSON requests, checks line bookmarks and verifies navigation, headings, current page, chart name, column headers and the total row. H031 covers the keyboard route. The original design incorrectly assigned it to H056, which concerns carrying context to another reviewer.

Across seven pages at two widths, Chrome exposed one main landmark per page, named Manual navigation and one current page. Axe reported no violations or incomplete checks for the selected tags. The 28 layout runs, including double text at 320 pixels, found no clipping and measured a minimum contrast ratio of 4.88 to 1. The narrow pass counted 125 named links. Keyboard navigation reached the reference and returned home, and reached the far side of the comparison table, left it and returned with a visible focus indicator. Virtual speech included the second example and the 993-call total row with Rattletassk 3,236.56 ms and Backlog.md 54,884.88 ms. Those are the existing chart values, unrelated to the new stress timings.

### Actual screen reader

Orca 46.1 ran against Chrome in an isolated Xvfb display and D-Bus session. The first attempts used delayed debug output and fixed tab counts. One opened the changelog and another reached Afterlight. Neither counted. The final run checked the focused link through AT-SPI before pressing Enter. The browser requested Sessions, Benchmarks and Start here in that order. Orca produced the decoder and error string, both engine names, total, 3236.56, 54884.88, then the failed photo number and the instruction to keep the original disk. This captures intended speech before audio playback. No person assessed intelligibility, pace or effort.

To repeat on an isolated Ubuntu 24.04 test host, run `bash tests/orca.sh "$site" "$orca_root"` from main. Use the generated site and the extracted Ubuntu package tree’s usr directory. The trial used Orca 46.1, Python 3 with PyAT-SPI and GI bindings, at-spi2-core, the GTK, Wnck and GStreamer introspection packages, Xvfb, xauth, xfwm4, D-Bus, xdotool and Google Chrome. Run in English with a fresh browser profile. The test creates a new display, profile and local web server, reads Orca’s English debug utterances in order and exits on a missed link. Use only the generated manual. No existing browser profile or desktop is required.

## What readiness checked

**Release identity.** A completed “Choose a poster” task could stand in for verification. Changing only the criterion also let readiness pass. An unrelated note using the publication key made the planner append four tasks and then fail. The helper now checks all five reserved keys, operation types, exact titles and acceptance criteria before filling gaps. A different worker can still resume. The final snapshot and each append retain their guards. This checks identity. A maintainer still has to judge the evidence.

The first test accidentally appended a literal backslash and n to the old text. It caught a suffix change. A separate check then replaced the actual criterion after a newline. That also passed incorrectly on the old helper. The [permanent probe](../../../tests/probes/plan_identity.py) retains both cases, a changed purpose, a swapped role, trailing whitespace and a note on the publication key. Both compilers rejected conflicts before mutation. Replaying both real plans on disposable copies preserved all ten original IDs.

## Failure injection and compatibility

- Cut a pending event at every internal byte boundary, including inside a multibyte character and before the newline. All 301 v1 and 259 compact v2 cuts refused normal reads and writes. A wrong repair head preserved the damage. Correct repair saved the exact suffix and restored the valid bytes. Replaying the same key twice left one new event.
- Force a real append to stop after 117 bytes. Then allow only five file descriptors during repair. The first repair saved the suffix but could not open the directory for sync, and preserved the damaged source. The second repair saved another exact copy before truncating. Both formats and both compilers ended at OK 2 after retry. A separate four-descriptor init failure required the original key after an event had reached disk.
- Per format, run up to 24 workers. Sixty-four keyed starts returned one receipt. Of 192 claims on 96 tasks, 96 were accepted. All 96 delayed retries succeeded without appending and 96 new proposals behind a project decision failed. One of 96 strict competitors won. Kill a writer before it gets the lock, then another after acceptance while stdout is blocked. Same-key retries ended at exactly 197 events.
- Reject unknown versions, malformed lines, invalid UTF-8, replayed lines, mixed encodings and a broken committed line ahead of a torn tail. The 0.2.0 reader and writer refused compact data without changing it. Exporting canonical v1 allowed the old writer to append. Both readers agreed on the result.

- Interrupt the first write at zero bytes, after one byte, partway through a four-byte character and before its newline. A nonempty fragment required explicit recovery against root. Preserve tabs, CRLF, literal backslashes, embedded quotes, spaces, combining marks, emoji and Unicode line separators through a session, history, list, export and rollback. Reusing the same key for a conflicting operation failed without mutation.

These tests exercise a cooperating local filesystem. They do not simulate a power loss, broken storage firmware, hostile editors or distributed locking.

## Rehearsal record

The [clean source](https://github.com/plomado/rattletassk/commit/58e65d6f90966e0528e010f5fdfdf2d91136099f) contains the fixes and review receipts. Candidate preparation completed locally with 87 PASS lines, including repeated checks on the two binaries. The archive digest and all internal checksums matched. The executable extracted from the archive matched the staged executable byte for byte. No tag, upload or deployment occurred.

| Item | SHA-256 |
|---|---|
| Proved Rattle binary | `38016fc387f997e810a8bcb1d42f43c4009d42a55daa4ef9c87ec0ac29cae0bb` |
| Rust comparison | `3fb23602d6f0f2a26bd250362c57d67a8a3c68d7def46fe7857eaf4aeb24a51e` |
| Local Linux x86-64 archive | `ef60a19686880481da88ebb958cd12981cc6c2ad3745adca0f6b1ed35ce02e46` |

These identify this rehearsal only. The improvement checkout produced a different whole-binary digest from the same CLI source. The ELF .text sections matched. We did not establish byte-for-byte build reproducibility. We reran the daily handoff, first-use, lock, release identity, interruption and contention checks against the extracted file. Compare artifacts directly and repeat acceptance on any replacement. The version string alone cannot identify the tested file.

## Repeat the checks

Use an isolated Linux x86-64 checkout and disposable data. Follow [the manual test instructions](../../../manual/README.md) to generate and inspect the site. The CLI tests below use a retained 0.2.0 executable for rollback. The daily comparison also needs the earlier session-capable candidate and libseccomp. See [the release procedure](../../../RELEASING.md) for packaging.

```bash
for cli in bin/rattletassk bin/rattletassk-rust; do
  python3 tests/probes/backpressure.py "$cli"
  python3 tests/probes/delivery.py "$cli"
  python3 tests/probes/plan_identity.py "$cli"
  python3 tests/interrupt.py "$cli"
  python3 tests/roundtrip.py "$cli" "$old"
  python3 tests/stress.py "$cli" "$old" torn concurrent
done
python3 tests/daily.py "$old" "$prior_session_build" bin/rattletassk
bash tests/build-clean.sh "$base" "$toolchain"
bash tests/install.sh "$base" "$archive" "$old"
```

The last two scripts need Bubblewrap, unprivileged namespaces and an extracted [Ubuntu Base 24.04.3 amd64 filesystem](https://cdimage.ubuntu.com/ubuntu-base/releases/24.04/release/). Check the signed SHA256SUMS with the Ubuntu archive keyring before extraction. The tested tarball SHA-256 was `6bc2cde3930ad088b3bb46fa45279e96d25bc3810f209850ecbe4722711874f9`. The scripts mount the base read-only, clear the environment and create a private temporary filesystem. Supply the pinned wrapper distribution directory for the source build. The package trial uses both a clean PATH and an older executable ahead of system utilities.
