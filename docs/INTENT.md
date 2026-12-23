# Rattle Tasks intent

Read this cold before changing goals, behavior, or plans. Use what we HAVE to reach what we WANT without doing what we DON'T WANT.

## HAVE

- One local append-only `project.jsonl` per project (canonical v1 JSONL and compact v2) with a SHA-256 hash chain and advisory `flock` locking.
- Zero-dependency `rattletassk` CLI in Rattle/Rust (`src/*.rt` and proved contracts in `src/rules.rt`) with one-shot commands and JSONL `session` mode — no daemon, database, or network service.
- Built-in log primitives: tasks, claims, releases, handoffs, dependencies (`needs`/`unneed`), holds (`block`/`unblock`), priorities, decisions, notes, goals, milestones, named-reviewer submissions (`require`/`submit`/`approve`/`return`), `brief`/`resume`/`story`/`find`/`event`, and pure Ed25519 intent/role signing (`authority`, `planner`, `intent`, `intent-propose`, `intent-approve`, `intent-reject`, `intent-check`, `--trust`).
- `rattleproject` layered one-way on top of `rattletassk` for multi-project discovery, rollups, and `rattleproject run` passthrough directly to `rattletassk`.
- Local machines (MacBook Pro and Mac Mini), local Git checkouts, and multiple AI coding agents/subagents sharing working copies on disk.
- Local regression test suite (`tests/`), Plomado rule checker (`.github/plomado/check.py`), and offline copy of [What people hate about software](../what-people-hate-about-software.md).

## WANT

- **Hand off work and trust "done".** I want to point agents at a project, walk away, and come back to finished work that actually serves what I asked for—not a checked box or a plausible summary. A tool helps because chats scroll away and agents drift toward whatever is easiest to close; holding standing intent next to the work keeps "done" honest.
- **Carry nothing in my head.** I want one place to look and immediately know what is waiting on my judgment, what agents can move on their own, what is stuck, and what actually changed while I was away—without rereading old chats or re-explaining decisions I already made.
- **Keep what I decided true until I say otherwise.** Once I log an intent, I want it to stay true across sessions, shifts, and agents. Anyone can suggest changing it, but nothing takes effect until I explicitly approve the change with a logged reason.
- **Separate building from judging.** I want builders to do the work and report real evidence, and a separate planning/reviewing role to challenge the plan and outcome against the bigger picture of what I actually want—so the builder cannot move the goalposts or mark its own goal complete.
- **Track real commitments through to closure.** When a concrete follow-up or plan arrives, I want it to become tracked work with a real outcome instead of vanishing into a forgotten note or chat thread.
- **Own a durable, portable history.** I want project history to survive changing models, agents, editors, and machines—one readable local file I own and can inspect offline with zero lock-in.

## DON'T WANT

- **The recurring list of software bullshit:** [What people hate about software (H001–H100)](https://gist.github.com/dshanklin-bv/376f2c20ceb041602b1288a1ccf18712) (local copy: [what-people-hate-about-software.md](../what-people-hate-about-software.md)). All 100 apply by default—especially:
  - `H002` It said it worked. It didn't.
  - `H005` A simple job takes far too many steps.
  - `H025` It waits until the end to tell me the rules.
  - `H043` My coworker's save erased mine.
  - `H064` An update made my old files useless.
  - `H068` I can't hand this off without a meeting.
  - `H073` The AI is almost right, which makes it hard to trust.
  - `H077` It says "finished" when it only tried.
  - `H078` I already corrected it yesterday.
- **No setup ceremony just to turn the guard on.** Don't force a multi-step key ceremony, credential pinning, or bootstrap wall for an everyday project before basic intent protection works.
- **No heavy extra infrastructure.** Don't add background daemons, hosted servers, external databases, SaaS dependencies, or third-party crates when local files and the CLI can do the job.
- **No safety theater.** Mentioning an intent file is not passing it, trusting `--by` actor labels is not authority, and enforcing rules only in an upper wrapper (`rattleproject`) that `run` bypasses is not enforcement.
- **No hand-editing the log.** Agents read and write through the CLI rather than editing `project.jsonl` directly.
- **No second source of truth or tracker bloat.** No mandatory sprints, story points, diverging dashboards, or per-task markdown sprawl.
