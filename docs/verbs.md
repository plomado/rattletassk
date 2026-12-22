# Would you know what to type?

**Original 0.4.0 findings.** An independent agent tried the compiled candidate with a personal software project before reading the manual. A second run used a photo backup. Neither was a human usability study.

## Retest on December 22, 2026

The findings below describe the original build. [Command help](https://github.com/plomado/rattletassk/commit/6592a25d96d95cb61a6ad68eb0154d19b41bc31f), [recovery](https://github.com/plomado/rattletassk/commit/67255d4d3d8a3763fc3780f244c6fce29174db35) and [handoff advice](https://github.com/plomado/rattletassk/commit/db6ce377eed8a40ab0fb64bd1e189721e7f8d9f6) now pass the disposable checks. The copied story exposed the second-copy decision. Use `list --context` to confirm the folder. The command `update` still appends an observation and leaves the original title intact.

The original and revised candidates both print 0.4.0. Check the source commit. The latest human-readable `list --context` shows corrections and decisions before original titles. Read `story` for the full sequence. The [human walkthrough](#first-fix-and-retest) is a separate follow-up.

## The important failure

Pat tells Sam to test a restore. Then Pat decides the old disk must stay intact until a second copy exists. Sam gets the file and follows the CLI's advice to check task history. The second-copy requirement is missing.

In the photo rehearsal, the original and the copy both verified at the same six-event head. Task history returned events 2, 3, 4 and 6. Event 5 was the decision. The project survived the transfer. The advice about what to read failed.

Today, start with `rattletassk story`. Use `history` for a closer look at one task. After taking time away, read the changes since your last verified project head.

## What the reviewer tried

| Attempt | What happened | What should happen |
|---|---|---|
| `create --help`, `note --help`, `decision --help` | Each saved a record containing `--help`. The log still verified. | Show help. The project must remain byte-for-byte unchanged. Define a deliberate way to enter literal text. |
| Copy `#2` from `story` into `claim '#2'` | “need a task prefix” | Print a usable reference or clearly label the sequence number. Never guess an ID for a write. |
| Correct a mistaken title with `update` | The command succeeded and the original title remained. Another worker could append an update while the task was claimed. | Say explicitly that the command appends a progress note. A real correction needs its own visible result. |
| Ask for changes with `since 3` | The error suggested a fork or truncation. `read 3` worked. | Distinguish event numbers from saved project heads in the command and error. |
| Run `--agent sam list` after the last completion | The reply still suggested claiming an open task. | Say there is no open work. |
| Start in an empty folder or complete an unclaimed task | An OS error or “invalid transition or different owner” | Explain the missing prerequisite and give a usable next command. |

## Where subcommands help

Keep short verbs for common actions with a clear object, such as `claim`, `complete` and `reopen`. Make project history, task detail and the current work list distinct. Try the following alternatives on paper before implementing any of them.

| Goal | Short commands | Grouped commands |
|---|---|---|
| Pick up work | `status` | `task list` |
| Understand a task and later decisions | `show ID` | `task show ID` |
| Record a finding | `comment ID TEXT` | `task comment ID TEXT` |
| Change a title | `rename ID TITLE` | `task rename ID TITLE` |
| Read project changes | `log --since HEAD` | `log since HEAD` |
| Give up a claim | `unclaim ID` | `task unclaim ID` |

These are proposals. The current `release` gives up a claim. It does not publish software. Adding `task` before every command would still leave the difference between recording progress and changing instructions unexplained.

## First fix and retest

Run `python3 tests/probes/first_use.py bin/rattletassk` on the candidate. The test creates disposable projects. A passing probe still needs a human walkthrough.

Start with help. In a disposable directory, save the file and its head before each help request. Require useful usage output, no appended record and no file creation in an empty folder. Try every write command, including the agent path. Keep old scripts and event names working. Then repeat the Pat-to-Sam test. Sam must recover the later constraint before acting.

Before choosing a grammar, give a person who has never seen the CLI a project left halfway through a backup. Ask them to find what is unsafe, correct a mistaken instruction, record a failed check and pass it on. Give the next person only the file. Repeat with a plain note and swap the order for another pair. Record missed decisions, wrong writes, requests for help and time to the first correct action. If the note works as well, keep the note. A fast parser cannot answer that question.
