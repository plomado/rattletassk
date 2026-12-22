# Research before changing behavior

Start from a specific user-visible failure. Record the reproduction, baseline, source findings, alternative, acceptance test and rollback in the project file. Another agent must be able to repeat the check with the same inputs. Keep the prior version available until the candidate passes.

## First investigation · interrupted release plans

A maintainer can be told that a release is ready even when there is no publication task. On the 0.3.0 candidate the planner inserts five tasks sequentially. The readiness loop exempts publication from completion checks, which also exempts a missing task. A valid log prefix can therefore produce the wrong answer.

[The reproduction](../tests/probes/release_plan.py) keeps the first four tasks on a disposable log, completes them and asks for readiness. It then resumes planning and tries again. A correct solution has to reject the first case, name the missing task and accept the repaired plan. Requiring publication to be complete before release would introduce a circular dependency.

## How to judge a proposed change

- [Linux regression guidance](https://www.kernel.org/doc/html/latest/process/handling-regressions.html) focuses on user-visible behavior and retaining the option to revert. Protect old commands and histories, including cases outside the original fix.
- [Google Benchmark](https://google.github.io/benchmark/user_guide.html#random-interleaving) describes interleaving repetitions to reduce the impact of changing machine conditions. Alternate the baseline and candidate on one host. Keep the samples and measure more than a single run.
- [Airspeed Velocity](https://asv.readthedocs.io/en/stable/using.html#asv-compare) separates failures, incomparable runs and changes beyond a chosen factor. Treat missing results as a blocker. Compare each metric independently to avoid hiding losses behind a composite score.

The thresholds used here are project choices. The 0.3.0 [performance trace](../results/0.3.0/performance.jsonl) includes a 210 ms warm append at 10,000 events and a 154 ms warm append at 100,000 events. A single VM timing is weak evidence. Preserve outliers and investigate repeatable changes.
