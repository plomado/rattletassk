# Rattletassk against 100 software frustrations

Start with the [462-event replay and crash tests](replay-462.md). See the [post-release audit](after-publication.md) and the [dirty restart, handoff and Orca checks](dirty-restart.md) for b44d0f0. See the [earlier audit](durability.md) for the previous package. The evidence below remains tied to its original build.

**[Follow-up on all 33 outstanding checks](recheck.md)** · 28 passed within the tested scope. Five still require people or hardware. The tables below preserve the earlier judgments.

**Original audit · 0.4.0 was on hold.** In the builds originally tested, asking for help could save a task. Following a suggested handoff could miss a decision about whether to erase a disk. Both problems also reproduced with the 0.2.0 executable.

Reviewed December 22, 2026 against the [exact Gist revision](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712/3a02f86ccecefb6555cc16a72b543d96d88ad4d3) and [repository at review](https://github.com/plomado/rattletassk/tree/90aa4802498458f5c20220189aaaacb20a95c0ca). Each H number below refers to that revision. The original P numbers have different meanings.

| Outcome | Rules | Interpretation |
| --- | ---: | --- |
| Fail | 12 | Observed a problem in the CLI, its instructions or the review process. Several rules cover one failure. |
| Pass | 23 | Evidence supports the specific local task described in the row. |
| Unverified | 33 | The evidence needed to pass is incomplete. |
| Outside scope | 32 | No corresponding feature in this local CLI. |

These are 100 review judgments. The executable tests cover a subset. Examples about invoices, accounts or websites were adapted to local work where there was an equivalent action. No human usability or assistive technology test was performed.

## Retest of the twelve reported failures

The original table below describes the earlier executables. On December 22, 2026 we repeated the failed cases on the revised source. The [project log](../../../project.jsonl#L133) includes the proposals, rejections, revised checks and exact commits. The 33 unverified items and the 32 outside scope keep their original status. Passing these cases does not prove the whole rule or replace a human trial. See [the tested source](https://github.com/plomado/rattletassk/tree/8386470dcf1e35c22c203008e4ed9cb7ec5d0166) and [the manual](https://plomado.github.io/rattletassk/).

| Original finding | What the new check established |
| --- | --- |
| H098 | [The new reader](https://github.com/plomado/rattletassk/commit/9f97e69743044ff544a4cefce40c5a56b73a7448) takes all 100 rules from the pinned edition and rejects mixed IDs. The [Build Lab copy](https://github.com/plomado/build-lab/commit/67cd222232eb9a918f60c5a91f3d8a0fb39c02a5) matched. Existing P reviews still replay under their original edition. |
| H015 | [Help](https://github.com/plomado/rattletassk/commit/6592a25d96d95cb61a6ad68eb0154d19b41bc31f) left files untouched across all 60 first-use attempts per executable. A separate test stored literal help flags and kept a compact project named `--` intact. |
| H007, H014, H017, H091 | [Recovery](https://github.com/plomado/rattletassk/commit/67255d4d3d8a3763fc3780f244c6fce29174db35) distinguishes a missing project, a story number, a sequence, a missing digest and three refused completions. Search the [actual messages](../../../README.md#when-a-command-fails). A hold inserted before the suggested claim stops it without writing. |
| H013, H020, H065, H068 | [Personal handoff](https://github.com/plomado/rattletassk/commit/db6ce377eed8a40ab0fb64bd1e189721e7f8d9f6) passed in one-shot and all three session modes. With identical copies, `list --json --context` identified the directory. Ordinary list output omits local paths. A closed queue stopped suggesting a claim. Sam found the second-copy decision through `story`. |
| H084, H099 | [The first project](../../../manual/index.md#try-a-first-project) now gives the path, task title, expected event count and recovery for a short copy. The packaging checks reject a simulated rename and identify the guide and maintainer. [Owners and retests](../../../RELEASING.md#who-retests-the-instructions) are part of manual release review. |

### What got slower

We ran [the original replay](replay.py) again on the same Linux host, alternating the retained Rattle build and the revised one in both orders. The original hash is in the audit below. The revised binary at `db6ce37` has SHA-256 `821f0a760f82d40447699ef850313c4a0503b39e86e09064ce0ff7662be080d7`. Each cell is median / p95 milliseconds across 20 launches after warm-up.

| Order | Build | List 50 | List 50,000 | Guarded note 50 | Guarded note 50,000 |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Original | 0.50 / 0.63 | 76.37 / 81.61 | 0.93 / 2.90 | 77.88 / 125.10 |
| 2 | Revised | 0.54 / 0.66 | 79.02 / 94.12 | 1.02 / 1.80 | 80.00 / 91.25 |
| 3 | Revised | 0.54 / 0.64 | 80.55 / 94.82 | 0.96 / 1.29 | 77.42 / 86.13 |
| 4 | Original | 0.50 / 0.56 | 74.40 / 81.07 | 0.88 / 0.94 | 78.35 / 84.06 |

A fresh build from `8386470` ran the same replay at 79.43 / 85.28 ms for the 50,000-event list and 78.85 / 81.40 ms for the guarded note. The archive rehearsal used this separate build. Its checksum and limitations are recorded under [verification](../../../project.jsonl#L219).

Large-list medians and p95 were higher in both orders. These runs do not isolate the cause. The release guard measures verification on 999 events, a different operation. H039 stays unverified. The five-request session check went from 389 to 386 tokens at the same 1,064 stored bytes. That small fixture cannot establish the cost of taking over a real project.

## Original priorities

1. [Protect help and handoffs](../../../project.jsonl#L102). In an empty folder, init with help created a file. In existing projects, create, note and decision saved help as content. All four failures occurred with bare commands and with an explicit worker using `--by`. That makes eight writing paths in 60 attempts per executable. For now use `rattletassk --help` and read `story` before relying on task history.
2. [Recover from mistakes](../../../project.jsonl#L128) and [identify the destination and next action](../../../project.jsonl#L129). In a project with no open items, the agent was told to claim one. A [personal project](../../../project.jsonl#L111) still elicited instructions about a customer.
3. [Make the first example verifiable](../../../project.jsonl#L131). The final whole event can disappear while the remaining prefix still verifies. Compare the expected task and count, or the exact previously saved head.
4. [Review the new edition](../../../project.jsonl#L127). The live Gist has 100 sections. Build Lab and Rattletassk had the same 25-row table at audit time. The current guard rejected the new digest. Supplying that digest and count in an isolated in-memory trial still produced an incomplete-checklist error. The old reader expects table rows starting with P. This audit did not replace the frozen controls.

## Evidence and reproduction

The Gist file has 69,339 bytes. Its SHA-256 is `a07df466a0ad11572b99127396856864633e99262f689a32eef36af39c88a430`. All 100 IDs were unique, sequential and accompanied by one proof prompt. The CLI binaries tested were retained Linux x86-64 builds.

| Executable | SHA-256 | Checks repeated |
| --- | --- | --- |
| 0.2.0 | `a8a3edf8da8fe7fffa66b93f8d0165a04efda92873b865d2a2cbf1e6bd032f49` | Replay, first use, Afterlight |
| 0.4.0 Rattle | `d27951311edbd2e8a6f7cb8de065dce7c56426f37ba96989acfc85e518c9545c` | Replay, first use, nine suites below, contention and manual examples |
| 0.4.0 Rust comparison | `628e809878a5136d1b55f6654afc606db512b70d4e382f77aa78392cdaba07aa` | First use |

Run from the repository root with a trusted candidate. The [replay](replay.py) prints observations on throwaway data. It exits successfully when it reproduces a bad outcome too. The independent first-use probe below must exit nonzero on these builds.

```bash
export RATTLETASSK="$PWD/bin/rattletassk"
python3 results/0.4.0/frustrations/replay.py "$RATTLETASSK"
for suite in check regressions session compact coaching afterlight improve review release
do
  python3 "tests/$suite.py" "$RATTLETASSK" || exit 1
done
python3 examples/parallel.py 50
python3 tests/probes/first_use.py "$RATTLETASSK"
```

All nine suites returned zero. The release suite uses a disposable plan with controlled first-use results. A separate `python3 tools/release.py ready 0.4.0` run stopped on the open verification step. There was no release.

### H039 timings

The candidate ran on one Linux host. Each cell gives median and nearest-rank p95 wall time in milliseconds for 20 measured process launches after one warm-up. The [fixture generator](../../../tests/bench.py) makes one task per ten events. The guarded append resets only the synthetic file between runs. These measurements do not establish an acceptable latency or compare machines.

| Trial | Project events | List JSON | Guarded note |
| ---: | ---: | ---: | ---: |
| 1 | 50 | 0.51 / 0.70 | 0.89 / 2.23 |
| 1 | 50,000 | 75.58 / 77.49 | 76.25 / 84.08 |
| 2 | 50 | 0.52 / 0.68 | 0.98 / 1.32 |
| 2 | 50,000 | 77.61 / 87.20 | 78.83 / 87.03 |


## First use

| ID | Outcome | Check | Observation |
| --- | --- | --- | --- |
| H001 | Pass | Saved work | Fresh processes recovered the exact marker after each exit. The writer interruption and tail tests passed. This covers accepted events only. |
| H002 | Pass | Acknowledgement | The create receipt reported one saved event. A second process read it. The delivery failure test recovered exactly one create. |
| H003 | Unverified | First impression | The manual opens with a concrete restore decision. No ten-second newcomer trial. |
| H004 | Pass | Usable output | Python parsed all 999 Afterlight events independently. The export carried the screening work and the site digest. |
| H005 | Outside scope | Deadline editing | No scheduling or deadline fields. |
| H006 | Outside scope | Search latency | No interactive search input or asynchronous query results. See H039 for list latency. |
| H007 | Fail | Error recovery | Completing an unclaimed task gave two possible causes and no action. The file stayed intact. [#128](../../../project.jsonl#L128) |
| H008 | Pass | Undo completion | Reopening restored the item and kept both Sam’s completion and the later reason in its seven-event history. |
| H009 | Outside scope | Archive search | No search service or archive filter. Full chronology is available. |
| H010 | Outside scope | Cancellation | No subscription. |
| H011 | Outside scope | Repeated entry | No form that collects the same personal data in several steps. |
| H012 | Unverified | Daily workflow | Both versions ran the same claim and reopen sequence. No regular user compared the effort. |
| H013 | Fail | Solo use | A personal photo task worked without an account but the next instruction still asked for a customer goal. [#111](../../../project.jsonl#L111) |
| H014 | Fail | Empty start | Bare invocation in an empty folder gave an OS file error. No first command or example. [#128](../../../project.jsonl#L128) |
| H015 | Fail | Help | Eight of 60 command and mode combinations changed files on each binary. Asking how to create a task could create one. [#48](../../../project.jsonl#L102) |
| H016 | Unverified | Mixed data | Corruption, duplicates and long titles were exercised separately. No first-time reader tried predicting recovery on a mixed project. |
| H017 | Fail | References | A displayed #2 failed as a claim argument. Passing 3 to since suggested a fork or truncation even though the input was a sequence. [#128](../../../project.jsonl#L128) |
| H018 | Unverified | Urgent exception | No unfamiliar reader tried to find a single urgent item in a busy list. |
| H019 | Outside scope | Discoverable controls | No buttons or hover actions. |
| H020 | Fail | Active destination | List JSON identified the head and tasks but omitted the project name and path. The two folders have no human-readable destination in that view. [#129](../../../project.jsonl#L129) |

## Working with records

| ID | Outcome | Check | Observation |
| --- | --- | --- | --- |
| H021 | Outside scope | Back navigation | No application navigation stack or scroll position. |
| H022 | Unverified | List and detail | An update left the original title visible. It is documented as a comment. No wrong-record edit was shown. Test whether readers find the correction. |
| H023 | Outside scope | Layout movement | No pointer targets. |
| H024 | Outside scope | Side-by-side windows | Window arrangement belongs to the terminal. |
| H025 | Outside scope | Form constraints | No multistep form or upload. |
| H026 | Pass | Spelling | The title preserved the name Zoë through a new read. Worker keys are separate machine identifiers. |
| H027 | Pass | Exact text | The marker preserved a leading zero, a date-like string and a 19-digit identifier character for character. |
| H028 | Outside scope | Paste and autofill | No app-owned paste handler or autofill control. |
| H029 | Unverified | Batch recovery | Fifty independent updates succeeded. The specific mixed case with locked exceptions was not run. |
| H030 | Outside scope | Preferences | No saved view or profile settings. |
| H031 | Unverified | Keyboard use | Lifecycle commands ran through subprocesses. No person exercised a keyboard-only workflow. |
| H032 | Pass | Incomplete work | A title alone could start work. Observations could be added before assignment. An unclaimed completion was refused. |
| H033 | Pass | Retry | The interrupted-reply test found one accepted create. Fifty retries returned the original receipts. |
| H034 | Outside scope | Progress display | No transfer bar or background job UI. |
| H035 | Unverified | Cancellation | Killed-writer recovery passed. A reader interrupting a long export into a partial destination was not tested. |
| H036 | Outside scope | Surveys | No survey prompts. |
| H037 | Outside scope | Notifications | No push or inbox system. |
| H038 | Outside scope | Focus | No background editor or application focus handling. |
| H039 | Unverified | Load | Recorded median and p95 below. No agreed list or append latency target for these sizes. |
| H040 | Unverified | Idle resources | One-shot processes exit. Did not measure an idle session or battery use. |

## Recovery, access and accessibility

| ID | Outcome | Check | Observation |
| --- | --- | --- | --- |
| H041 | Unverified | Offline | All inputs were local. The host network remained enabled. |
| H042 | Outside scope | Feed freshness | No external feeds. |
| H043 | Pass | Concurrent saves | Fifty different tasks advanced. One of fifty competing claims won. A later decision stopped every stale proposal. Scope is a shared local file. |
| H044 | Pass | Restore | Copied history preserved the head and decision in story. The 999-event fixture matched the companion HTML digest. External assets must travel separately. |
| H045 | Pass | Account requirement | Started, read and recovered the local history without an application account. |
| H046 | Outside scope | Login | No sign-in redirect. |
| H047 | Outside scope | Device replacement | No authentication device. |
| H048 | Outside scope | Login expiration | Session labels expire with the process. There is no login session or timeout. |
| H049 | Outside scope | Checkout price | No checkout. |
| H050 | Outside scope | Trial conversion | No trial billing. |
| H051 | Outside scope | Paywall | No paid export or feature gate. |
| H052 | Outside scope | Metered bills | No billing or quotas. External agent costs belong to the caller. |
| H053 | Pass | File scope | The regression suite preserved adjacent instructions and rejected link and FIFO substitutions. |
| H054 | Outside scope | Sharing controls | No application access list. The filesystem controls access. |
| H055 | Outside scope | Consent prompts | No optional collection prompt or preference. |
| H056 | Outside scope | Support continuity | No support case system. |
| H057 | Unverified | Text accessibility | Manual contrast, zoom and reflow need device or browser testing. |
| H058 | Unverified | Color | Plain output includes text states. No reader checked a monochrome rendering of the manual and charts. |
| H059 | Unverified | Screen reader | No screen reader or human announcement test. |
| H060 | Outside scope | Touch targets | No gesture controls in the CLI. |

## Portability, coordination and automation

| ID | Outcome | Check | Observation |
| --- | --- | --- | --- |
| H061 | Pass | Export | Compact export reproduced all 999 original records byte for byte. Both readers verified the canonical fixture. |
| H062 | Pass | Meaning in export | Complete chronology retained decisions, observations, actor IDs and receipt links. A task-only view does not have the same coverage. |
| H063 | Outside scope | Sync failures | No sync engine. |
| H064 | Pass | Old projects | Both readers opened the same v1 fixture. Compact conversion ran on a copy and returned the original bytes. |
| H065 | Fail | Actionable queue | After the only task closed, agent list still suggested claiming an open task. [#129](../../../project.jsonl#L129) |
| H066 | Unverified | Shared finish line | Coaching refused weak evidence. No two independent people judged the same deliverable. |
| H067 | Pass | Ownership | Pat released the task, Sam claimed it and the resulting list named Sam. Competing claims also had one winner. |
| H068 | Fail | Handoff | A copy verified but the suggested task history omitted decision 5. The full story kept the second-copy requirement. [#48](../../../project.jsonl#L102) |
| H069 | Unverified | Reasons | Chronology preserves explanations when supplied. No outside reviewer reconstructed two conflicting changes. |
| H070 | Pass | Counts | Independently counted 317 creates in 999 records. The list reported 314 done and three open. No claim that the project was launchable. |
| H071 | Unverified | Local correction | A single task reopened without resetting the project. No dependent review graph was tested. |
| H072 | Pass | Recurrence check | The missing-risk probe rejected the old bad proposal without appending. The review suite rejected a substituted test and accepted the approved cases. |
| H073 | Outside scope | Generated answers | No model generates answers inside the CLI. H068 covers what an external reader can miss. |
| H074 | Pass | Scope | The audit changed no runtime files, dependencies, thresholds or release status. |
| H075 | Outside scope | Sending drafts | No messaging or external send operation. |
| H076 | Outside scope | Acting on a prompt | The executable does not interpret natural-language jobs or compare arbitrary input files. |
| H077 | Unverified | Mixed outcomes | The contention run distinguished one accepted claim from 49 rejections. A mixed pending-work summary was not tested. |
| H078 | Unverified | Scoped preferences | The reviewer guard replays recorded decisions. No cross-project preference transfer was tested. |
| H079 | Pass | Independent use | Read, list, history and export ran without a model or adapter. |
| H080 | Unverified | Model replacement | The log is portable. No controlled handoff across two models with cost and permission comparisons. |

## Documentation

| ID | Outcome | Check | Observation |
| --- | --- | --- | --- |
| H081 | Unverified | README fit | The opening identifies who maintains a task board. No reader judged it unaided. |
| H082 | Unverified | Prerequisites | Builds were retained. No clean-machine compiler installation trial. |
| H083 | Pass | Runnable example | The manual project and the seven session requests ran twice in fresh directories. Each manual run verified three events and each session returned the expected two later events. |
| H084 | Fail | Expected outcome | The first project guide ends with verify. It never says to expect three events or what to do if only two survive. [#130](../../../project.jsonl#L131) |
| H085 | Unverified | Missing steps | No unfamiliar human narrated the first procedure. |
| H086 | Unverified | Terminology | CLI help distinguishes prefixes and heads. No newcomer tested the terms across pages. |
| H087 | Unverified | Warning placement | The README warns about help near the top. No independent walk through the first repair command using only preceding text. |
| H088 | Unverified | Text equivalents | The first project ran without screenshots. The optional images were not compared with the current CLI. |
| H089 | Unverified | Finding help | There are task-oriented manual pages. No two-path navigation trial. |
| H090 | Unverified | Direct answers | No separate first-time and reference reader trials. |
| H091 | Fail | Exact errors | The full cursor error had no match in the README, manual sources or documentation. The prefix error led to the critique, without a worked recovery. [#128](../../../project.jsonl#L128) |
| H092 | Unverified | Version selection | Session documentation labels the older release. No test from an obsolete bookmark. |
| H093 | Unverified | Field definitions | The README defines stored fields. Two readers did not independently reconstruct a result from the reference. |
| H094 | Pass | Failure protocol | The session guide covers stale heads, replay and rejected writes. The session suite exercised all three on v1 and compact projects. |
| H095 | Unverified | Troubleshooting | Tail recovery was tested. No full-disk walkthrough using just the documentation. |
| H096 | Pass | Reversal | Compact data was exported to v1 and checked against the original fixture. The guide describes stopping writers and retaining the source. |
| H097 | Unverified | Release notes | Versions and the release hold are explicit. No existing user predicted changes from the release notes alone. |
| H098 | Fail | Documentation drift | The improvement guide said the public and local checklists shared the same text. The Gist has 100 entries. Both reviewed copies still have 25. [#127](../../../project.jsonl#L127) |
| H099 | Fail | Maintenance | The release checklist verifies builds but lacks a named procedure owner and a retest for affected instructions after a rename. [#130](../../../project.jsonl#L130) |
| H100 | Unverified | Feedback loop | The help problem is documented and tracked. A new reader has not completed a corrected workflow without the workaround. |
