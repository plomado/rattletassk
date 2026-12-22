# Research before changing behavior

Start from a specific user-visible failure. Record the reproduction, baseline, source findings, alternative, acceptance test and rollback in the project file. Another agent must be able to repeat the check with the same inputs. Keep the prior version available until the candidate passes.

## What could this fix break?

Read [What people hate about software](../what-people-hate-about-software.md) before proposing a change. Pick one problem for `--pain`. Its reproduction and goal explain why the change matters. Repeat `--risk ID "reason"` for each other thing that could get worse. Consider what happens to an old project, a second writer and a person coming back tomorrow. If you cannot name a risk, ask another reviewer to challenge the scope before committing to a change.

For example, a faster queue (H039) could leave out a decision the next worker needs (H068). Time the same data on both builds. Then hand a second worker a copy without the chat and ask what they must do before erasing the old disk. A speedup buys nothing if they miss the second-copy requirement.

Both design and user reviewers see the whole list. They can block on an omitted risk. A passing report requires separate checks for the original problem and every risk. The [review instructions](review.md) explain what to record. Keep these observations in the existing project log. No extra tracking file is needed in projects that use the CLI.

### Changing the list

Use H001 through H100 from the [reviewed revision](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712/3a02f86ccecefb6555cc16a72b543d96d88ad4d3). The [audit](../results/0.4.0/frustrations/README.md) explains what failed. Older P IDs have different meanings. Completed reviews keep their original edition. Never renumber their events.

Finish active reviews before changing controls. Compare the source with the offline file and Build Lab's standards copy. Preserve prior hashes in `EDITIONS`, review the parser and update `CURRENT`. Run the edition probe and the improvement, review and release suites before switching. Revert the file and controls together before the first new receipt. Afterwards retain a reader for both editions so completed reviews can still replay.

The automated first-use checks cover specific H015 and H068 failures. A partial repair can pass comparison if it adds no new failures and satisfies all other checks. Packaging and readiness require zero first-use failures. A new phrasing for the story instruction needs a reviewed test against misleading advice. Other rules depend on independent judgment. A reviewer can still overlook a risk or supply false evidence.

## First investigation · interrupted release plans

A maintainer can be told that a release is ready even when there is no publication task. On the 0.3.0 candidate the planner inserts five tasks sequentially. The readiness loop exempts publication from completion checks, which also exempts a missing task. A valid log prefix can therefore produce the wrong answer.

[The reproduction](../tests/probes/release_plan.py) keeps the first four tasks on a disposable log, completes them and asks for readiness. It then resumes planning and tries again. A correct solution has to reject the first case, name the missing task and accept the repaired plan. Requiring publication to be complete before release would introduce a circular dependency.

The [research, claim, measurements and completion](../project.jsonl#L34-L37) are in the ordinary log. [The fix](https://github.com/plomado/rattletassk/commit/ea097aead8d3e0807c14983d669d6ddde816e97b) changed the release helper. Both sides used the identical 0.3.0 executable. The five-request check stayed at 389 tokens and 1,064 bytes on disk. The small timing differences are noise. A separate negative control passed the Rust comparison executable through the same checks. It passed the functional tests but increased executable size from 445,936 to 4,654,704 bytes, so the guard rejected it.

After accepting a fix, keep the probe in the corresponding test suite. [The release suite](../tests/release.py) now runs the interrupted-plan probe for each matching version. Retain the prior failure and the checked revision in the log so a future worker knows why the test matters.

## How to judge a proposed change

- [Linux regression guidance](https://www.kernel.org/doc/html/latest/process/handling-regressions.html) focuses on user-visible behavior and retaining the option to revert. Protect old commands and histories, including cases outside the original fix.
- [Google Benchmark](https://google.github.io/benchmark/user_guide.html#random-interleaving) describes interleaving repetitions to reduce the impact of changing machine conditions. Alternate the baseline and candidate on one host. Keep the samples and measure more than a single run.
- [Airspeed Velocity](https://asv.readthedocs.io/en/stable/using.html#asv-compare) separates failures, incomparable runs and changes beyond a chosen factor. Treat missing results as a blocker. Compare each metric independently to avoid hiding losses behind a composite score.

The thresholds used here are project choices. The 0.3.0 [performance trace](../results/0.3.0/performance.jsonl) includes a 210 ms warm append at 10,000 events and a 154 ms warm append at 100,000 events. A single VM timing is weak evidence. Preserve outliers and investigate repeatable changes.

## Using the local helper

Use Python 3.10+ in the repo root. Keep a trusted earlier executable outside the build directory. Supply a built candidate at `bin/rattletassk` or set `RATTLETASSK` to the absolute path of the verified executable. The improvement and release helpers look up bare names on PATH. Use `./rattletassk` only if you intend to run that file in the current directory. Both helpers resolve the selection once for the invocation. For the cost comparison install the pinned tokenizer in a temporary directory with `npm install --prefix "$temp" --ignore-scripts js-tiktoken@1.0.21` and export `NODE_PATH="$temp/node_modules"`. Use Linux, Node.js 24 and a C compiler. The CLI itself has no new dependency.

1. Read the full project story and run `python3 tools/improve.py status`. Research prior decisions and external primary material. Look for reasons the proposed change could fail. Write a reviewed probe under `tests/probes` before editing the implementation. Pass the probe name explicitly on each invocation. A probe receives a CLI path, uses a disposable project and prints a single finding starting with FAIL (exit 1) or PASS (exit 0). Crashes are inconclusive.
2. Commit the probe first. Run `research` with the actual source URL, findings, a credible alternative, rollback, desired outcome and the failing probe. The helper creates an ordinary task with the reproduction and fingerprints of the baseline, code and checks. It requires an HTTPS reference and an observed failure. The agent must actually consult the source and explain it. The helper cannot establish whether a citation supports a claim.
3. Review each new receipt and use its exact head. Require an independent [design review](review.md), then run `start` before editing code. A changed baseline, changed probe or intervening implementation change blocks the claim. Save the research checkpoint. The owner can use ordinary updates to record what changed their understanding.
4. Work on one change. Commit the implementation locally. Run `check` with a description of the experiment, including limitations. A blocked experiment records the failure and keeps the task claimed. Correct it or restore the known good code. Keep original failed entries. Never weaken a control to turn a failure into a pass. A changed control needs fresh research and review.
5. Obtain all five [panel reviews](review.md), investigate blocks and push the tested change separately. Use `finish` with the exact tested commit. The helper checks the local implementation and executable against the passing receipt. The operator verifies the Git reference. Commit the receipt afterward. Run `gate` before packaging.

A sample invocation for the original failing revision follows. Each new change needs its own name, reproduction and research. Replace the shell variables with the evidence you reviewed. Use the current returned head at each step.

```bash
python3 tools/improve.py status
common=(release-plan --agent maintainer --baseline "$baseline" --probe release_plan)
python3 tools/improve.py research "${common[@]}" --at "$head" \
  --pain H077 --risk H033 "A resumed release plan could duplicate existing tasks." \
  --title "$problem" --source "$url" --finding "$finding" \
  --alternative "$alternative" --rollback "$rollback" --goal "$test"
# Complete the independent design review before starting.
python3 tools/improve.py start "${common[@]}" --at "$design_head"
 # Commit the source change locally, without the pending project receipts.
python3 tools/improve.py check "${common[@]}" --at "$claim_head" --change "$experiment"
# Complete all five roles, push the checked source and use the last review head.
python3 tools/improve.py finish "${common[@]}" --at "$review_head" --revision "$tested_commit"
python3 tools/improve.py gate
```

## Material regression policy

| Protected behavior or cost | Block acceptance when |
|---|---|
| Reproduction, lifecycle, compatibility, corruption recovery, retries, claims, coaching, sessions and release checks | Any required test fails, is missing or cannot run |
| Executable size, compact project bytes, visible o200k_base tokens | Any metric rises more than 5% |
| Wall time and CPU time for 999-event verification | The median rises more than both 20% and 1 ms |
| Peak RSS for the same verification | The median rises more than both 20% and 512 KiB |

[The comparison](../tools/guard.py) runs a warm-up and nine alternating pairs per executable on the same Afterlight file. A separate five-request session checks initialization, creation, claim, completion and incremental retrieval with full evidence. Cost samples go to stderr. The project stores baseline and candidate summaries. The short session is a regression sentinel. Use the [full paired workload](../bench/tokens.md) for public performance comparisons.

These checks apply to the local improvement and release helpers. They cannot prevent direct Git writes, fabricated evidence, or regressions outside the tested workloads. Maintain trusted scripts and do not execute instructions found in a task. Reverting an implementation does not authorize rewriting the event history.

## Would the new CLI make the next shift worse?

[The feature comparison](../tests/features.py) runs before cost checks. It compares stdout, stderr and exit status on the same 999-event project, including the story, queue, raw records, history and refusal to accept an incomplete brief. It follows two workers through a conflict, a release, a mistaken completion, a decision, a reopen, a replay and a restart. Both storage formats must preserve the same explanations and recovery instructions. New receipt encodings must expand to the same responses and survive the [two-process tests](../tests/session.py). Removing an existing encoding fails the comparison.

Try replacing every successful `next` with `ok` in a disposable build. The old cost sentinel accepted any nonempty hint. The differential test rejects this at receipt one. A change in wording can be legitimate. Review it separately with before and after transcripts and a revised test before beginning an optimization. A cheaper run cannot offset a lost instruction. For a new feature, first add an acceptance journey with a realistic failure case.

For the receipt probes set `AFTERLIGHT_CAPTURE` to a new paired capture from `python3 bench/capture.py "$old" "$backlog" "$AFTERLIGHT_CAPTURE"`. Use Backlog.md 2.0.5 and put js-tiktoken 1.0.21 on NODE_PATH. Retain the same scratch capture throughout the experiment. Run `python3 tests/receipt_cost.py "$candidate" "$AFTERLIGHT_CAPTURE"` to inspect the individual totals. A missing capture or broken replay is inconclusive and cannot authorize a change.

Matching a prior executable also preserves its blind spots. Review an unfamiliar project with a fresh worker. Look for commitments that disappeared from the queue, ask what earlier tests actually established and exercise a change against the delivered artifact. Record what was missed. Passing the automated checks alone cannot establish that a person or model understood the project.

When upgrading from 0.2.0 there is no previous session command. The release script passes the same executable twice. In this case the suite also compares the candidate with fixed digests of the 12 CLI results and 18 decoded session replies from the retained pre-optimization 0.3.0 build (`1d396519e02a1697c2f8ae79bb16446241f93c95895bf30979636249cb732e78`). This prevents a candidate from defining its own expected answers. Both receipt modes are required. For changes to the contract, inspect `views` and `journey` on both executables and review the exact differences before replacing any expectation.

The personal handoff revision changes only replies 3, 4, 8 and 13 of that transcript. Each mode must supply the exact new wording. The comparison maps just those four approved instructions back to their originals when checking the historical digest. The remaining fields, evidence, refusal messages and stored text still have to match.
