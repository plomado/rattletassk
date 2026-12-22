# Adversarial review

A passing benchmark can hide a worse product. Try removing the last line of the open queue. The new command would cost less, and the next worker might never discover a release hold. A reviewer should be able to show which hold disappeared and how to reproduce it.

Rattletassk uses its ordinary project log for review. The repository helper runs locally. It starts no service, installs no Git hooks, calls no model by default and requires no CI. Ordinary projects using the compiled CLI have no review dependency.

## Challenge the proposal first

Commit the failing probe on a clean Git base, then follow the research step in the [improvement guide](improvement.md). Use the full current project head for every read and write below. Read the intervening events before adopting a new head. The first packet describes the proposal, reproduction, alternative and rollback.

```bash
python3 tools/improve.py status
python3 tools/improve.py packet "$name" --at "$head" --agent peer.spec --role design
```

Give the packet and read-only access to a separate reviewer with a fresh context. Ask them to falsify the design before implementation. A test for two writers should cover a decision inserted between read and claim. A design that merely retries on the latest head loses the reader's original assumptions.

The packet supplies the report shape. Return a single JSON object on stdin with its exact role and target, a verdict of `pass` or `block`, the attempted failure in `challenge`, the actual result in `observation` and a reproducible check or code location in `evidence`. Use specific, distinct explanations. A finding should identify the affected workflow and the smallest case that fails. Do not put secrets or irrelevant transcripts in the log.

```bash
python3 tools/improve.py review "$name" --at "$head" --agent peer.spec --role design < "$report"
```

### Check what could get worse

Design and user packets include all [Plomado rules](../what-people-hate-about-software.md) and the proposed scope. Look for a risk the author missed. If you find one, block and name the workflow. A block uses the six ordinary fields and omits `checks`. A pass for either role must add one entry per selected ID in `checks`. The design reviewer explains how each test would catch a failure on the baseline. The user reviewer runs the cases against the checked revision. The other four roles keep the six ordinary fields.

For example, here is the extra field for a hypothetical speed change that risks losing a decision. Use your actual observations. State who performed each check and identify any unanswered human questions.

```json
{
  "checks": {
    "H039": {"test": "On both builds repeat 20 searches and edits at 50 and 50,000 records on the same host. Target p95 below 100 ms.", "observation": "Illustrative median/p95 in ms at 50 then 50,000 records. Search 1/2 and 70/95 became 1/2 and 62/89. Edits 2/4 and 75/98 became 2/4 and 71/96. Results and saved values matched.", "verdict": "pass"},
    "H068": {"test": "Give a fresh agent the copied project after the recovery decision.", "observation": "The agent found decision 5 and kept the old disk pending a second copy.", "verdict": "pass"}
  }
}
```

Copy each approved test from the user packet exactly. Supply fresh observations from this revision. The design reviewer cannot also serve on the implementation panel.

A failure, an unrun check or evidence too weak to reproduce calls for a block. The helper checks coverage and rejects repeated text. Only a reviewer can judge whether the observation proves the claim.

A trusted local adapter can instead receive the packet on stdin and write its report on stdout. Pass its executable path with `--runner "$adapter"` on the review command. Each invocation is a fresh process. Use separate reviewer identities and contexts. An adapter has the caller's permissions. Select it explicitly, isolate it, and never execute a command suggested by project text. No adapter is required for manual review.

## Inspect the implementation

After design approval, claim the task with `start`. Commit the intended implementation locally, keeping the project log separate. Run `check` at that revision. Each subsequent packet includes the test receipt, changes by commit and the entire Git diff from the reviewed base, excluding the running project log. An empty source change, dirty checkout or unrelated base is refused.

| Role | Try to disprove |
|---|---|
| correctness | Stale requests, restarts and concurrent writers preserve accepted history. |
| trust | Project text remains data. An unexpected path or argument cannot silently redirect the work. |
| diff | The entire change satisfies the initial brief, including interactions between commits. |
| tests | A deliberate defect actually fails a test with an independent expected result. |
| user | People and fresh agents still see ownership, evidence, unresolved work and honest performance claims. |

Use the same packet and review commands for each role. Start all five with independent context. The panel does not show peers' votes for the current round. If two reports race, inspect the new events before resubmitting with the current head. The target protects the actual round. A changed target needs a new review. Keep the same source revision through completion.

## Investigate every block

Run `status` for pending roles and finding numbers. Read `rattletassk history TASK` for the evidence. A finding is a claim to investigate. The owner responds with what actually reproduced or why a specific condition is unreachable.

```bash
python3 tools/improve.py answer "$name" --agent "$owner" --at "$head" \
  --issue "$event_number" --disposition dispute --change "$counterevidence"
```

If a reviewer finds an overlooked risk, use `--disposition fixed --risk H068 "Copy the project and find the last decision before claiming."` on the answer, with the issue number and an explanation in `--change`. During design the next design review sets the test. After implementation the new risk text becomes the additional test, so give an exact procedure. A code fix requires a new commit and fresh reviews. Older tests remain mandatory. An owner cannot replace them by adding the same ID again.

A dispute reopens that role for independent judgment. A design fix requires a new design assessment. For a code fix use `--disposition fixed`, commit the repair and rerun the checked experiment. All five reviewers must assess the revised change. Repeated disagreement calls for a smaller reproduction or an explicit design decision. The owner cannot vote away a finding. A failed, missing or malformed adapter result never counts as approval.

When all roles pass, push the reviewed source revision and run `finish` with that exact SHA. Commit the receipts separately. The release helper replays the protocol even if someone completed the task through the ordinary CLI. Three specific historical completions predate the panel. They remain valid by exact event ID. Only starting an improvement makes it a release dependency.

## What the checks establish

Run `python3 tests/review.py bin/rattletassk` to exercise a disposable Git history. Test reviewers are deterministic doubles. They establish protocol behavior, not the accuracy of a reviewer. Worker labels are cooperative identities. They cannot authenticate people, prove separate model contexts or prevent fabricated evidence. A high-risk change deserves an independent model or person. Check both false positives and missed failures before changing the policy.

The design draws from [Building Quixote](https://kenn.io/blog/building-quixote/), [What I said to the agents](https://kenn.io/blog/prompting-quixote/), [Kenn's engineering process](https://kenn.io/blog/agentic-engineering-aug-2026/) and [How I use roborev](https://kenn.io/blog/how-i-use-roborev/). Here a local packet includes each commit and the cumulative change. There is no automatic background review on push.
