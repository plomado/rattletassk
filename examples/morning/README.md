# What could the next worker take over?

A fresh agent received the original 999-event Afterlight file, its offline website and access to Rattletassk 0.2.0. It had no prior conversation. Its assignment was to report what mattered before editing, make one useful reversible change, exercise it and leave evidence. The festival director and the previous day are fictional. The agent session, file changes and browser checks happened. This was a next-shift exercise in the same work session.

## The open list missed two launch obligations

The three open items covered artwork rights, live box-office inventory and the director’s authorization. The worker also found that nobody had reconciled the times and language information against independent theater sheets. All 101 route checks could pass with an incorrect source time. It found the outstanding accessibility review, too. Events 1001 and 1002 give each obligation its own acceptance criteria. All five remain open. A passing preview grants no authority to publish.

## What changed

A parent could save the Saturday repeat of Borrowed Light, but the printed plan only gave the start and duration. The worker reused the dialog finish calculation for saved rows. It checked every detail and every available plan selection, preserved the newsletter link to sold-out Friday and released the task when it could not run a browser. See the [actual continuation](continuation.jsonl), especially 1005–1008.

A second worker took the claim and ran Chrome 157.0.8103.38 on Linux. From the Friday link, only Saturday was selectable. After reload, both the saved view and extracted PDF showed The Annex, 10:15 pm to 11:22 pm Fort Worth time and the no-reservation warning. A separate three-film PDF kept both Thursday finishes and one overlap warning. No physical printer, real ticket provider, assistive device or source schedule was tested.

## Measurement

| From start | Wall time | Cumulative recorded tool output |
|---|---:|---:|
| First assessment | 25 s | 8,663 tokens |
| Agent stopped after releasing the task | 141 s | 12,276 tokens |

The agent used targeted extracts. It did not ingest the entire chronology. The first five recorded outputs ended at 05:53:26 UTC on December 22, 2026. The 22 outputs ended at 05:55:22. Each was counted separately with js-tiktoken 1.0.21 and o200k_base. These counts exclude the prompt, generated text, reasoning, tool calls, model overhead and later independent browser work. This is one observation with no matched Backlog.md worker. It establishes neither typical cost nor an autonomous production launch. It used the existing CLI, so it cannot establish that a worker follows cached coaching as well as a repeated instruction.

## Reproduce from a clean checkout

Run from the repository root on Linux with Node, patch, sha256sum and the built CLI.

```sh
export RATTLETASSK="$PWD/bin/rattletassk"
bash examples/morning/replay.sh
# With playwright-core on NODE_PATH, Chrome at CHROME and pdftotext on PATH
bash examples/morning/replay.sh --browser
```

The script creates a new temporary folder, applies the [website diff](website.patch), verifies its digest and reconstructs one project file. It verifies all 1,011 events against the expected head. The suffix begins at 1000 and only belongs after the frozen [original](../afterlight/project.jsonl). Never append it to an active project. The browser option runs the original route suite and a separate Saturday PDF assertion.

For a blind repeat, give another worker only the original two files and a CLI. Withhold this page, the continuation and the tests. Record the assessment before disclosing the five obligations. Repeat with the same prompt, information and tool budget on any comparison system. Track missed obligations and changes in what a visitor can do alongside time and context cost.
