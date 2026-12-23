# Rattle Tasks intent

Read this cold before changing goals, behavior, or plans. Use what we HAVE to reach what we WANT without doing what we DON'T WANT.

## HAVE

- The `rattletassk` CLI with one local `project.jsonl` log per project (tasks, goals, decisions, notes, dependencies, and reviews).
- `rattleproject` on top for managing multiple projects and passing commands straight down to `rattletassk`.
- Local machines (MacBook Pro and Mac Mini), local Git repos, and multiple AI agents/subagents sharing working copies on disk.
- [What people hate about software](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712) (offline copy in [what-people-hate-about-software.md](../what-people-hate-about-software.md)) as the standing checklist of software failures.

## WANT

- **Relief from carrying work in my head.** One place that tracks my projects, goals, next actions, and follow-ups so I can see what's waiting on me, what agents can move on their own, what's coming, and what's slipping—without rereading old chats or re-explaining decisions I already made.
- **Plans and follow-ups that stick.** Real commitments and captures (like a plan I send or "Dentist Thursday 2pm") become tracked tasks that move to closure instead of vanishing into plain notes.
- **Standing human intents that stay true.** Once I log an intent, it stays in force across sessions and agents. Anyone can propose changing it, but nothing takes effect until I explicitly approve the change with a logged reason; until then, goals are still checked against what is already logged.
- **Goals that only close when the outcome actually serves the intent.** Enforced inside Rattle Tasks itself so nothing layered on top can skip it, and never satisfied merely because an intent file was mentioned.
- **Real separation between planning and building, enforced by the tool.** The planner writes goals from logged intent, challenges plans against the bigger picture instead of just agreeing, and judges whether the real outcome passes. The builder does the work and reports evidence, and is blocked by Rattle Tasks from rewriting goals or marking them complete.
- **Real approval without ceremony.** Proof of my approval that cannot be faked by a local `--by` label, while working immediately without manual key-pinning hoops or a multi-step bootstrap.

## DON'T WANT

- Everything in [What people hate about software](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712) (local copy: [what-people-hate-about-software.md](../what-people-hate-about-software.md)).
- Describing the machine (schemas, commits, plugins, loops, internal plumbing) or pompous labels like "chief of staff" instead of the human outcome and relief.
- Setup ceremonies, manual Ed25519/key-pinning hoops, or bootstrap steps just to turn the intent gate on.
- Goals silently overwritten or marked complete when the actual outcome does not serve the logged intent, or passed just for mentioning the intent file.
- Planning with no real critic inside it, or literal agents building the wrong thing fast.
- Fake authority: treating `--by` reviewer names as proof of Daniel's approval, or putting checks only in Rattle Projects where `rattleproject run` bypasses them.
- Agents hand-editing `project.jsonl` instead of going through the CLI.
- Captured plans and follow-ups sitting as plain notes instead of becoming tracked tasks.
