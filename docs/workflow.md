# Working across shifts

Use a source build with the new commands. Check that `review --help` shows `review [--json]`. Start with a separate copy, stop other writers and save the verified head. Both encodings remain readable. Once you write a new event type, every reader of that history needs the new build. Older builds refuse the unknown event. To go back, preserve both copies and reconcile later work before resuming on the old copy.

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

`needs A B` means A waits for B. Supply the full prerequisite ID for B. `unneed A B` removes a mistaken link. Both append events. You cannot change the links on submitted or completed work. A reopened prerequisite reopens completed dependents all the way up the chain and withdraws pending submissions. Existing claims stay with their owners. Review the triggering event and check the work again. `invalidatedBy` gives its event number, or zero when there is no outstanding invalidation. Task history lists direct events. Use `story` for the cause on another task. Use the full project guard for dependent work.

A milestone describes what the project recorded. A link or a launch decision has no effect on a real disk or website.
