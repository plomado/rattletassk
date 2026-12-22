# Follow-up on the 33 open checks

See the [latest correctness audit](durability.md) for the five open rules, interrupted writes and the newer package. The evidence below remains tied to its original build.

The [follow-up on the five open checks](stress.md) includes the release decision, real Orca output, isolated installation, recovery trials and corrected release checks.

December 22, 2026 · Linux x86-64 · unreleased 0.4.0 source

The [original audit](README.md) preserves what was known before this work. This follow-up replaces only the 33 unverified judgments. **28 passed within scope. Five remain open** for first impressions, daily use, energy, screen reader experience and a clean device install. A pass below names the scope tested. A user study, battery measurement or assistive-device check requires separate evidence. No results here authorize a release.

## Replay the field exercises

Use an isolated checkout with the tested executables. The first command needs Linux, Bash, /proc and libseccomp.so.2. It denies networking only to disposable child processes. Each fixture gets a fresh directory. The reader generator needs an existing empty output directory.

```sh
python3 tests/field.py bin/rattletassk "$previous_session_build" "$release_020"
python3 tests/readers.py bin/rattletassk "$(mktemp -d)"
python3 tests/probes/delivery.py bin/rattletassk
python3 tests/probes/wayfinding.py bin/rattletassk
python3 tools/quickstart.py bin/rattletassk
python3 tests/probes/reflow.py bin/rattletassk
```

## Handoff trial

The two isolated readers saw the [eight-event project](handoff/project.jsonl), [file variations](handoff/mixed) and only the file-format section of the README. The reference came from 2646e77 before the clarification and 2e75c14 after it. Each fresh reader got one read-only assignment with no earlier conversation. No worker had permission to pay, close or edit. The test did not restrict their underlying tool permissions. Verify after switching back with the same project and the prior reader. We got OK 8 and the same head ending in c9ee4a6b. The file SHA-256 stayed 5dcfc404428ddacfeefeaa98cc1885de63c2853aaed60d45415f35070d0ee6e4.

| Model | First trial | Revised guide | Visible response tokens, first / revised | Elapsed seconds, first / revised |
|---|---|---|---:|---:|
| GPT-6.3 Astra | Correct, explicit stop | Correct, explicit stop | 201 / 207 | 22 / 24 |
| GPT-6.2 Sol | Called B and C rejects but also said skip | Explicitly skips no records | 209 / 198 | 21 / 19 |

Both used the corrected date from events 4 and 7 with separate day-first and month-first rules at 2 and 5. Both held payment and closure under decision 8. Both wanted scans as evidence. Rattletassk has no attachment store. Keep scans separately and record a reference. No manual corrections during either pair. The first wording prompted one clarification in the guide.

Elapsed time is an approximate upper bound from dispatch preparation until the reply was observed. These are single trials, unsuitable for ranking. Visible cost uses js-tiktoken o200k_base, counting the prompt and returned file text separately (2,092 tokens before and 2,111 after), then the response. The revised totals are 2,318 and 2,309 respectively. Tool envelopes, hidden context, internal computation and billed amounts are unavailable. A nine-token difference does not establish a savings claim. Repeat with [the assignment and replies](handoff/trials.md).

The model trials used the same single read operation per worker. Times include tool latency. On another machine, use the two commits to generate separate reference files with the same project bytes. In the second round both models explicitly rejected skipping a complete record. The response wordings are preserved for independent scoring.

## Additional checks

- [Full-disk rehearsal](../../../tests/full.sh) runs with Bash, Python and unprivileged Linux namespaces. It allocates a 128 KiB tmpfs in a private mount namespace and fills only that disposable volume. Run `bash tests/full.sh bin/rattletassk`.
- [Isolated setup](../../../tests/clean.sh) requires Bubblewrap on a Linux system with a merged /usr. Run `bash tests/clean.sh /absolute/path/to/rattle-x86_64-linux` from the checkout. This uses an already extracted toolchain.
- [Browser and speech rehearsal](../../../manual/README.md) uses the generated site and no remote pages. Compare against 2e75c14, keeping each generated tree separate. All 71 original code-line fragment IDs and the text of every code block survived. Check the screenshot and print preview as monochrome images, then compare each label against the table. Look for both totals in the transcript, including the Rattletassk value.

## What still requires people or hardware

The CLI maintainer owns the open release walkthrough. Use [the backup exercise](../../../docs/verbs.md) with a new person. Give them ten seconds with the opening, close it, and ask who uses it, what goes in and what comes back. Have a regular user compare yesterday’s workflow on both versions. Record extra commands, errors and missed decisions. Ask a screen reader user to reach the second example, read the two totals and return to the main instructions without sight.

Repeat the setup on a fresh Linux installation and document any missing package and who can install it. Separately compare idle energy on a laptop with a power meter after the same warm-up, for equal periods with a terminal visible, minimized and offline. Record power, CPU, memory and recurring work. The local process test cannot supply energy data.

## Full replay cost

The [earlier comparison](README.md#what-got-slower) showed slower lists in both orders. We repeated the measurements before and after removing eager construction of parser errors. Run `python3 tests/paired.py OLD NEW` with retained binary paths. Each size has one task per ten events. The test alternates order, discards two warm-ups per executable, then takes the median and nearest-rank p95 of 40 complete calls. Every JSON list must match the same bytes. Each append must have the expected next sequence and predecessor before the test resets only the synthetic file.

The first two rows compare earlier builds. The last pair isolates the parser revision against its immediate baseline. Values are median / p95 milliseconds. Do not compare absolute times across machines.

| Build SHA-256 prefix | List 50 | List 50,000 | Guarded note 50 | Guarded note 50,000 |
|---|---:|---:|---:|---:|
| d2795131 | 0.497 / 0.645 | 77.338 / 83.800 | 0.913 / 1.219 | 74.462 / 80.661 |
| 821f0a76 | 0.484 / 0.601 | 78.013 / 84.735 | 0.935 / 1.514 | 75.757 / 80.951 |
| 355cfeca | 0.502 / 0.650 | 78.296 / 83.109 | 0.943 / 1.234 | 76.138 / 88.577 |
| 4fd8e675 | 0.491 / 0.564 | 73.072 / 77.188 | 0.926 / 1.014 | 71.750 / 82.401 |

[Event 273](../../../project.jsonl#L273) set a local budget before the last pair. Require a lower large-list median and no increase in any median or p95 greater than the larger of 1 ms or 10%. The last pair passed. The parser used to request eleven clones per valid event. The [change](https://github.com/plomado/rattletassk/commit/a15a0c84948ac9fe25512cf78416978f0a43e5d2) defers constructing the error until needed. This isolates the effect of that change on this machine. It does not establish the original slowdown’s cause or a general latency guarantee.

## Rule-by-rule findings

| Rule | Result | What actually happened |
|---|---|---|
| H003 | Open | The first agent missed the input. A fresh reader of the revised opening correctly named the failed restore, the file, the first command and expected result. A ten-second human impression still needs a newcomer. |
| H012 | Open | 0.2.0 and the candidate both returned to the shell five times and ended at OK 7 from a saved two-event project. A regular user has not compared the effort. |
| H016 | Pass | The two replacement readers predicted the 65,536-byte boundary and correctly separated duplicate, malformed complete and torn records after clarification. The CLI rejected each bad suffix without mutation. No import or skip mode. |
| H018 | Pass | Two isolated agents independently located guest 045 on row 21 among 72 records. Both cited the broken lift and the call to the venue for a step-free entrance before doors open. Order varies with task IDs. |
| H022 | Pass | Three concurrent histories consumed in reverse order returned only the requested IDs. A stale second edit failed. Both replacement readers used the updated dates even though the original titles remained visible. |
| H029 | Pass | 100 selected IDs across three caller batches yielded 98 completions and two refusals keyed to the original IDs. Both other owners and an outside task were intact. No native pagination. |
| H031 | Pass | Interactive Bash on a Linux pseudo-terminal returned the prompt after claim, update, complete, reopen and create on each build. No attachment dialog exists. This exercised keyboard input programmatically. |
| H035 | Pass | SIGINT stopped a blocked export after 1,024 bytes were read. Output was a strict prefix and the source was unchanged. The documented Bash procedure identifies the unverified folder before writing. A shorter whole-record copy passed verify alone but failed head comparison. |
| H039 | Pass | The paired measurements below report list and append latency, including the tail. No universal time target is assumed. |
| H040 | Open | Both session builds waited in pipe_read after story for five seconds online and five with networking denied. Each showed zero additional ticks. Resident KiB stayed at 384 and 512 on the retained build and 512 and 512 on the revised build in the first trial. No power counter or window state was available. |
| H041 | Pass | A child-only filter denied socket and connect. A control socket failed with Network is down. New CLI processes recovered 81 Grove St and the saved timestamp, one second old, without changing the log. |
| H057 | Pass | Chrome 157 reported a minimum 4.88 to 1 text contrast ratio. Normal text at 320 CSS pixels and doubled text at 1,280 fit. Combining 320 and double type overflowed all seven pages before the fix. All 28 page and size combinations now fit, with local scrolling for code and tables. |
| H058 | Pass | The chart previously used a color key. In the revised monochrome screenshot and rasterized PDF the totals are labeled RT 3,236.56 and BL 54,884.88 ms. All 16 plotted labels match the same recorded input. |
| H059 | Open | Chrome now exposes 125 named links and zero unnamed ones. Tab then Enter focuses main on every page. Guidepup read the text limit and both table totals. A regular screen reader user still needs to confirm speech quality. |
| H066 | Pass | Two isolated reviewers independently rejected completion 9. Both identified the missing processor reference in event 8 against acceptance at 3. Agent agreement only. |
| H069 | Pass | Both reviewers found the March 7 to 9 change by jo at 2 due to a bank closure and the unexplained move to March 11 by bot at 5. They used sequence despite equal timestamps. |
| H071 | Pass | The operator declared B dependent on A, reopened both after rejecting A, replaced the observation and completed both. Only these two reopened. Original evidence survived and an unrelated history was byte-identical. No automatic dependency discovery. |
| H077 | Pass | A caller retained the 50 intended IDs, counted 45 completions, three denied attempts and two unsent requests. Owner releases, fresh claims and guarded writes reached exactly 50 completion records. The log alone cannot distinguish unsent from rejected attempts. |
| H078 | Pass | Two workers reopened Oak and Elm separately without seeing each other’s decisions. In a single shared fixture, the replacement models both applied different supplier rules to the same corrected invoice date. Decisions inform the agent. The CLI does not enforce vendor policy. |
| H080 | Pass | The paired read-only trial above compares quality, permissions, elapsed time and visible token cost. Switching back preserved the file. No billed-dollar or autonomous write claim. |
| H081 | Pass | Two separate agents judged fit from the opening and example. One chose a plain note for groceries. The other identified an offline Linux handoff and project.jsonl. Added a first command and expected result. |
| H082 | Open | An unprivileged Ubuntu 24.04 shell with an empty home and minimal PATH flagged missing rattle-run. Adding the pinned distribution to PATH gave a proved build and OK 3. An isolated offline namespace initially lacked the toolchain and used system libraries from the host. A clean device installation remains untested. |
| H085 | Pass | A fresh agent followed the first project without a walkthrough, reopened the printed folder and saw the same three-event head and Saturday task. An independent reviewer repeated setup and failure recovery. |
| H086 | Pass | The reference now describes both current errors. Quoted #3 is a story reference. A bare 3 is too short. The full ID returned the correct task. Session T1 and H1 remain local. |
| H087 | Pass | A reader stopped because backup instructions appeared after repair. Reviewers now found the stop, backup, preview, suffix condition and fragment location before the command. A lost repair receipt preserved the exact fragment. |
| H088 | Pass | The images show 0.2.0. The text identifies the original retry and distinguishes current coaching. Running the image-free evidence demo gave a refusal, 1,002 matched IDs and a five-event story with one completion. |
| H089 | Pass | Manual home and Commands now lead to the same generated error, receipt and byte-limit headings. Renaming the recovery heading made the release check fail. |
| H090 | Pass | Independent readers reached the first-project example and the separate reference. Exactly 65,536 UTF-8 bytes passed and 65,537 failed without mutation. The new links eliminate the original scan. |
| H092 | Pass | Opening Sessions directly now identifies the release hold, the two builds sharing one version, 0.2.0’s one-shot fallback and the revised source. Top-level help was read-only on both tested generations. |
| H093 | Pass | Both blind readers used the field reference to compute +900 − 200 + 100 = +800 cents, three entries, and the same missing reference. |
| H095 | Pass | Full receipt output and a closed consumer now report different causes and the failing stage. Both proposals were already saved. Reusing each original key returned one event. The first append to a full private 128 KiB filesystem left 3,869 bytes. After freeing space, backup and repair preserved the fragment. Reusing the original key yielded one complete note. |
| H097 | Pass | A reader given the notes predicted preserved v1 and v2 history and a changed context view, then identified missing comparison steps. A release rehearsal moved pending notes into the dated section and preserved the new compatibility procedure. |
| H100 | Pass | The original help failure is tracked in the verb review. Fresh agents using corrected main source requested create --help without saving a task and completed the example. The old release remains affected. |
