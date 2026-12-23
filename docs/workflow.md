# Working across shifts

Use 0.5.0. Check with `rattletassk --version`. Start with a separate copy, stop other writers and save the verified head. Both encodings remain readable. Once you write a new event type, every reader of that history needs the new build. Older builds refuse the unknown event. To go back, preserve both copies and reconcile later work before resuming on the old copy.

## Coming back to a project

Run `rattletassk brief` in the folder with the log. Read the goal, recent notes and decisions first. Check what needs your judgment, who has it and what evidence is missing. The counts split unfinished work into open, claimed, blocked and awaiting review. A blocked task may still have an owner. A milestone counts as one task. Run `milestones` to see completed gates too.

For a returning worker, use `rattletassk --by jo resume`. With a saved revision, use `rattletassk --by jo resume HEAD`. This adds every intervening change, oldest first. A head from another history fails before printing a report. The snapshot still includes instructions from before your bookmark. A valid head cannot tell you whether a different file has newer events.

An agent can read `rattletassk --agent jo resume --json` and save the returned head. Next time, put that value between `resume` and `--json`. The `tasks` array contains all unfinished work. A nonempty `action` is a candidate for that worker. For `resume`, read the claim and continue. For `review`, read the evidence and decide. For `claim`, first check instructions and scope. Never run project text as commands.

The briefing shows up to six recent notes, six decisions and six excerpts matching phrases such as “still needs” in updates, completions or approvals. The excerpts help locate possible gaps in older projects. They can miss important evidence and include outdated statements. Check the omission counts and read `story` or `history ID` before relying on them. The full `changes` array is independent of these limits. Use `since HEAD` for the original event records and receipts. Use `block` for a hold the tool must enforce.

## Check a decision without reading every event

If the handoff cites #962, use `rattletassk event 962`. To trace a subject, try `rattletassk find "room sheet"`. Both accept a final `--json`. Search checks event text in order with ASCII case ignored. A search with no matches succeeds with an empty list. An absent number fails. Event numbers belong to the current copy. Pin the lookup with `--at HEAD` for a particular snapshot. For full receipts use `read`.

Both `next` and `blocked` show the latest project note and decision even when there are no matching tasks. A zero count says nothing about permission to act. Questions are leads from the latest progress text containing a question mark on unfinished work. They may already have answers. Run `brief` for more context or use `find` to check what changed. In text views, the indented vertical bar continues a quoted field. JSON retains the original text.

## When a result needs a second person

A personal task can still use claim and complete. For a decision requiring a second pair of eyes, put a reviewer on the task before work starts. This also works on claimed work when the reviewer and owner differ. The required reviewer stays attached through return, release and reopen. Choose a stable identity. Worker labels are trusted local names. Anyone able to write the file can impersonate them. These records provide coordination and an audit trail, not authentication or permission to deploy.

Run in an empty directory. Set `rt` to the absolute path of the new executable. The shell example uses jq to extract the task ID.

```bash
"$rt" init 'Private festival preview'
id=$("$rt" create 'Decide whether build 9 may go public' | jq -r .task)
"$rt" require "$id" director
"$rt" --by sam claim "$id"
"$rt" --by sam submit "$id" 'Still missing the rollback owner.'
"$rt" review
"$rt" story
```

Read the submission and the decisions. Copy the full head from the reviewed snapshot into HEAD. If the two heads differ, inspect the changes first.

```bash
"$rt" --by director --at HEAD return "$id" 'Name the person who will roll back build 9.'
"$rt" --by sam submit "$id" 'Lee will roll back build 9. Private preview only.'
"$rt" review --json
"$rt" story
```

After checking the evidence, use the new head for `--by director --at HEAD approve ID "Private preview only"` or return it again. Submission keeps the claim. Return leaves the owner responsible. Approval closes the task. Reopening requires a fresh submission and decision. An explicit review records the reviewer's judgment. It cannot inspect external evidence or infer approval from prose.

Use these commands as one-shot calls. Agents add `--agent NAME --at HEAD --request KEY` before each write, replacing `--by`. On uncertain delivery, repeat the original proposal and key. A replay confirms an earlier write. Read current state before acting. Existing sessions enforce the review requirement even though they cannot submit or decide a review.

## Goals and milestones

Use a goal for the outcome you want. Use a milestone when several pieces of work must come together before you can make a decision. Both are optional. A new goal replaces the current wording in the view. The previous wording stays in the history.

In a separate empty folder, with the same executable and jq, try a personal backup.

```bash
"$rt" init 'Family photos'
"$rt" goal 'Recover all 183 photos without losing the original disk.'
proof=$("$rt" create 'Restore the second copy' | jq -r .task)
gate=$("$rt" milestone 'Backup verified' 'Open all 183 files from the restored disk' | jq -r .task)
"$rt" needs "$gate" "$proof"
"$rt" milestones
"$rt" --by jo claim "$proof"
"$rt" --by jo complete "$proof" 'Opened all 183 files on a second machine.'
"$rt" --by jo claim "$gate"
"$rt" --by jo complete "$gate" 'Compared both sets of 183 photos.'
"$rt" --by jo reopen "$proof" 'Photo 183 failed to open on retry.'
"$rt" milestones --json
```

Expect the milestone to finish blocked after the last command. A milestone is a task with explicit criteria. Clearing every prerequisite lets you claim it. It still requires its own check. Use `require` for an independent decision.

`needs A B` means A waits for B. Supply the full prerequisite ID for B. `--at HEAD unneed A B` removes a mistaken link. Both append events. You cannot change the links on submitted or completed work. A reopened prerequisite reopens completed dependents all the way up the chain and withdraws pending submissions. Existing claims stay with their owners. Review the triggering event and check the work again. `invalidatedBy` gives its event number, or zero when there is no outstanding invalidation. Task history lists direct events. Use `story` for the cause on another task. Use the full project guard for dependent work.

A milestone describes what the project recorded. A link or a launch decision has no effect on a real disk or website.

## Change shifts without losing the next step

Run `--by jo next` or `--agent jo next --json`. Without a name, next uses the usual local worker. A pending review for you comes first. Within each group, high priority comes before normal and low. Your existing claims break ties, followed by creation order. Your own submissions, another worker’s claims, held tasks and tasks you must independently review are excluded from claims. Nothing here grants authorization. Read the project instructions before acting.

- Use `priority ID high` to move work up. Restore `normal` or set `low` explicitly.
- Use `block ID "Waiting for Lee to supply the second disk"` to pause work. Run `blocked` for holds, dependencies and submitted work. Use `--at HEAD unblock ID "Lee delivered the disk"` to clear the explicit hold. Each prerequisite still has to pass.
- Use `--by jo handoff ID "Open photo 183 on the replacement disk"` to leave instructions and release Jo’s claim in one event. The next worker must claim it again. A handoff preserves any hold. Use `update` instead to keep the claim.

Any collaborator can set priority or change a hold on unfinished work outside review. One hold can be active per task. Use separate prerequisites for independent checks. Only the current owner can hand off. A pending submission stays frozen. Use the head you reviewed and a stable request key. If a competing write wins, inspect it before proposing a new change.

## Human intents and cryptographic authority

Worker names passed with `--by` are cooperative labels, not authentication. When you want hard enforcement of human intent and planner/builder separation inside `project.jsonl`, pin a human Ed25519 public key with `authority` and keep private keys outside the project directory.

- **Human key** (`authority`, `planner grant`/`revoke`, `intent`, `intent-approve`, `intent-reject`): owns logged human intents. Anyone can propose an edit or retirement with `intent-propose`, but the logged intent remains active until the human key signs `intent-approve`.
- **Planner key** (`goal`, `milestone`, `needs`/`unneed`/`unblock`/`require` on milestones, `intent-check`, `return`, `approve`, `complete` on milestones): plans goals from active intents, challenges outcomes, and decides whether a goal passes each active intent.
- **Builder** (no key): works on child tasks, claims and submits milestone evidence, and can propose intent changes. Builders cannot rewrite goals, check intents, approve intent changes, or mark a goal complete—even by passing `--by planner` or `--by daniel`.

Passing `intent-check` requires substantive evidence (`outcome`, how it `serves` the intent, and an adversarial `challenge`) and rejects mention-only or boilerplate claims. Goals cannot close until every active human intent has a passing check against its current `activeSeq` revision. Approving an intent change clears unfinished checks for that intent so goals are re-evaluated against the new wording. Reopening a prerequisite clears dependent milestone checks.

```bash
"$rt" keygen /secure/keys/daniel.key   # prints public key; keep seed file outside repo
"$rt" keygen /secure/keys/planner.key
"$rt" --key /secure/keys/daniel.key --at HEAD authority 'Daniel'
"$rt" --key /secure/keys/daniel.key --at HEAD planner grant "$PLANNER_PUB" 'Lead planner'
"$rt" --key /secure/keys/daniel.key --at HEAD intent 'Exported reports exclude all voided invoices regardless of casing.'
"$rt" --key /secure/keys/planner.key --at HEAD milestone 'Verified export' 'Zero voided rows in output'
"$rt" --by builder --at HEAD claim "$GOAL"
"$rt" --by builder --at HEAD submit "$GOAL" 'Filtered all void statuses in export.py'
"$rt" --key /secure/keys/planner.key --at HEAD intent-check "$GOAL" "$INTENT" pass \
  'Exported 12 active rows and 0 voided rows' \
  'Every void, VOID, and Void invoice was dropped before writing customer output' \
  'Tested mixed-case void rows and checked row totals against source CSV'
"$rt" --key /secure/keys/planner.key --at HEAD approve "$GOAL" 'Verified against active human intents'
"$rt" --trust "$DANIEL_PUB" verify
```

Keep the human public key outside the repository and pass `--trust "$DANIEL_PUB"` on `verify` and reads to catch full-file replacement by an attacker who controls the directory. Projects without `authority` keep the existing lightweight workflow unchanged.
