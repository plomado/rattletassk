# What we learned from Backlog.md

Reviewed December 21, 2026. I screened 111 distinct open issue titles, read the relevant reports and selected discussion threads, and checked the [release notes](https://github.com/MrLesk/Backlog.md/releases), [2.0 migration guide](https://github.com/MrLesk/Backlog.md/blob/main/MIGRATING-TO-2.0.md) and [CLI instructions](https://github.com/MrLesk/Backlog.md/blob/main/CLI-INSTRUCTIONS.md). No Backlog.md build was run. An open ticket can describe an old version, a feature request, or behavior already addressed. The tests here exercise rattletassk.

## What changed upstream

- [2.0.0](https://github.com/MrLesk/Backlog.md/releases/tag/v2.0.0) moved agent usage to the CLI, separated completed work from archives, changed JSON output and introduced project questions. Even a list command could migrate data. Our normal reads must leave both the log and project instructions untouched. A future format upgrade should be explicit and previewable.
- [2.0.2](https://github.com/MrLesk/Backlog.md/releases/tag/v2.0.2) narrowed when missing instruction sections are installed. [#1348](https://github.com/MrLesk/Backlog.md/issues/1348) is still useful design input even though there has been a release addressing it. Our CLI never edits an agent's instruction files.
- [2.0.3](https://github.com/MrLesk/Backlog.md/releases/tag/v2.0.3) exercised the built app instead of relying only on build output. Our checks run compiled binaries in fresh directories. The package must also pass after extraction.
- [2.0.4](https://github.com/MrLesk/Backlog.md/releases/tag/v2.0.4) cut repeat scans and rechecked files under lock. It also distinguished blocked work from work that is simply already in progress. A claim alone tells us who owns the work. It cannot tell us whether that worker can proceed.
- [2.0.5](https://github.com/MrLesk/Backlog.md/releases/tag/v2.0.5) exposed outstanding question counts in compact task output. This is the most interesting feature to borrow next. Asking an agent for clearer writing and tracking an unanswered question for the owner are separate problems.

## Failure cases we can test today

Run [the original suite](../tests/check.py) and [the additional scenarios](../tests/regressions.py). The issue numbers below link to individual reports. Where a report concerned the removed MCP server, we carry the lesson forward to the CLI.

| Upstream signal | Our failure case | Expected behavior in 0.2 |
| --- | --- | --- |
| [#1289](https://github.com/MrLesk/Backlog.md/issues/1289) expected revisions for scripts | A decision lands after a worker reads the file | Agent writes require an exact head. Return `stale` and point the worker to `since`. |
| [#1325](https://github.com/MrLesk/Backlog.md/issues/1325) an old done state wins | Reopen a task, then retry its old completion | Return the previous receipt. Keep the task open. |
| [#1345](https://github.com/MrLesk/Backlog.md/issues/1345) [#1301](https://github.com/MrLesk/Backlog.md/issues/1301) conflicting work copies | Two histories have equal length and different final events | Reject an unknown digest. No branch scan or automatic winner. |
| [#937](https://github.com/MrLesk/Backlog.md/issues/937) [#1063](https://github.com/MrLesk/Backlog.md/issues/1063) duplicate claims | 50 local processes claim one task | Exactly one local claim wins. Independent checkouts have no shared lock. |
| [#1183](https://github.com/MrLesk/Backlog.md/issues/1183) [#1182](https://github.com/MrLesk/Backlog.md/issues/1182) incomplete lists | Request 1,002 tasks and separately check a completed task | Return the entire list with an explicit count, head and item status. |
| [#1181](https://github.com/MrLesk/Backlog.md/issues/1181) [#1011](https://github.com/MrLesk/Backlog.md/issues/1011) ignored inputs | Unknown filter or repeated guards | Fail without returning a successful empty view or changing the log. |
| [#794](https://github.com/MrLesk/Backlog.md/issues/794) [#1266](https://github.com/MrLesk/Backlog.md/issues/1266) lost text | Append a second update or submit an empty change | Retain both valid observations. Reject empty required text. |
| [#1267](https://github.com/MrLesk/Backlog.md/issues/1267) [#1040](https://github.com/MrLesk/Backlog.md/issues/1040) reserved markers and multiline content | Put Markdown delimiters, commas, tabs, Unicode and line breaks inside text | Round-trip literal content. Each event remains one physical line. |
| [#1184](https://github.com/MrLesk/Backlog.md/issues/1184) [#1269](https://github.com/MrLesk/Backlog.md/issues/1269) path coupling | Give a task a title over 300 characters | The file path stays fixed and the identifier stays independent of the title. |
| [#1146](https://github.com/MrLesk/Backlog.md/issues/1146) [#1208](https://github.com/MrLesk/Backlog.md/issues/1208) [#1052](https://github.com/MrLesk/Backlog.md/issues/1052) duplicate identifiers | Two IDs share a three-digit prefix | Never guess. Full IDs are random and never reclaimed by archiving. There is no delete or archive command. |
| [#1034](https://github.com/MrLesk/Backlog.md/issues/1034) [#1204](https://github.com/MrLesk/Backlog.md/issues/1204) working directory confusion | Run from a different directory with no log | Refuse to read or silently initialize another project. The old MCP discussion also describes a configuration workaround. |
| [#998](https://github.com/MrLesk/Backlog.md/issues/998) [#1006](https://github.com/MrLesk/Backlog.md/issues/1006) intrusive instructions and template text | Pass “done”, a placeholder or an option as an observation | Coach only in explicit agent mode. No accepted event for a rejected answer. Plain reads stay quiet. |
| [#1147](https://github.com/MrLesk/Backlog.md/issues/1147) recovery doing unrelated work | Tear a record after every possible byte | Normal commands refuse it. Explicit repair preserves the fragment first and touches only the suffix. |
| [#1326](https://github.com/MrLesk/Backlog.md/issues/1326) losing an unsaved contribution | Simulate receipt output failing after a successful write | Report an I/O error. Repeating the same guarded request returns the original event exactly once. |

## Things we found in our own 0.1 build

A file lock attaches to the open file. We replaced the pathname while a writer waited. It then acknowledged a change to a retired file. We now compare the locked file's identity with the directory entry after waiting and around writes. An outside editor can still bypass the protocol. Stop writers before replacing a log or switching branches.

A reader blocked on a small output pipe also held up the next writer. Readers now release their shared lock after capturing bytes, then verify and render that snapshot. A writer releases its lock before returning a receipt.

We also reproduced a second `--at` overriding the first, a write following a symlink, and a panic on a full output device. These have explicit regression coverage.

## Next, in order

1. **Questions that survive handoff.** A worker asks a specific question with options, an affected task and the consequence of waiting. Give the question its own ID. Accept an answer referencing that ID. A new worker should discover unresolved questions in one read. A superseded answer must remain visible.
2. **Acceptance criteria with evidence.** [#1302](https://github.com/MrLesk/Backlog.md/issues/1302) reports work promised in notes being mistaken for completed work. Give each criterion a stable ID. Link a verification result and revision to it. Reopen the affected check when the revision changes. Until then, `complete` records an assertion by the owner. It cannot prove the deliverable works.
3. **Explicit ownership handoff.** A stopped agent must not block a task forever. Transfer the claim with a reason and an ownership generation. A late completion from the previous generation must fail, even when a worker name is reused. Cross-machine claims require separately designed coordination.
4. **A read-only fork comparison.** Show the common prefix and both sets of changes. Never choose the more advanced status automatically. Keep recovery separate from unrelated housekeeping.
5. **Scale measurement before caching.** [#1324](https://github.com/MrLesk/Backlog.md/issues/1324) illustrates the cost of repeatedly scanning shared history. We verify the full file per command. Measure large active projects before adding a disposable cache keyed to a known head. A cache must remain optional and recoverable.

We are leaving out board layouts, timeboxes, custom workflows and Git background scanning. A new surface would need the same receipts, write guards, and scope checks as the CLI.
