# Afterlight · a customer website in one working day

A caller remembers a film about a lighthouse. She only has Saturday free. The festival director wants her to find it without calling the office, save the right showing and understand that she still needs a ticket.

[Read the project file](project.jsonl) · [Website source](index.html) · [Compare the two CLIs](../../bench/README.md)

![The Afterlight preview with its illustrated sunset, search and film gallery](preview.jpg)

**317 tasks, 999 accepted events, 08:00 to 18:00 Central.** This is a fictional festival and a simulated day. One operator built the offline preview, exercised it in a browser and reconstructed the project with scripted worker roles. Customer quotations and work hours are illustrative. No tickets were issued, customer sign-off obtained or site published.

The 317 tasks include 100 individual film listings, 100 geometric poster commissions and 117 tasks for the brief, program, design, development, QA and delivery. Many commissions follow the same editorial process. The count describes deliverables, not engineering complexity or the number of independent AI agents. Of these, 314 close and three await decisions. A claim, an update and a completion count as events on one task.

## Read the customer story

| Moment | What the next worker needs |
| --- | --- |
| [The call](project.jsonl#L4) | The visitor knows the plot, not the title. A title-only search would fail her. |
| [The room sheet](project.jsonl#L37) | Check end times inside each room before adding another screening. |
| [The correction](project.jsonl#L626) | Friday sold out after the newsletter went out. Preserve its link and expose Saturday separately. |
| [The open assignment](project.jsonl#L679) | The second shift needs a test it can pick up from the task list. |
| [Noon](project.jsonl#L724) | One illustrator still has a claim. The next worker can test the repeat without waiting for the art or a ticket vendor. |
| [The false pass](project.jsonl#L800) | Friday correctly said sold out even when the Saturday action was broken. |
| [The limit of the evidence](project.jsonl#L962) | Comparing the rendered schedule to its own inputs cannot validate the organizer’s source facts. |
| [Close of day](project.jsonl#L999) | Rights approval, live availability and launch authority remain open. |

### The regression a shallow log would miss

> The earlier acceptance case checked only whether the full Friday show lost its save button. Disabling the action everywhere on this film could pass that check while destroying the reason for adding the Saturday encore. I made a disposable copy with Friday’s status applied to both rows. It displayed the correct Friday warning and zero usable actions.

[The complete task](project.jsonl#L798-L801) includes a follow-up test. In the clean file, Friday at 8 pm is sold out. Saturday at 10:15 pm is available. Save Saturday, close the dialog and reload. My plan should open Saturday first. This confirms the reminder survives on the same local browser profile. It says nothing about a purchase or persistence across devices.

## Try it

[Phone screenshot](mobile.jpg) · Download or extract [index.html](index.html) and open it in a JavaScript-enabled browser. Search for **lighthouse** and select Saturday. Open the spotlight separately to try the newsletter route. Save **Crowd Control** and **Lost Chord Club** to see the Thursday overlap warning.

The only task data lives in `project.jsonl`. The website is the deliverable. The following commands use a built binary from the repository root.

```bash
rt="$PWD/bin/rattletassk"
(
  cd examples/afterlight || exit 1
  "$rt" verify
  "$rt" story
  "$rt" history a3b25d10290587876c315a189ec41729
)
python3 tests/afterlight.py "$rt"
```

The timeline uses a fixed scenario clock on December 21, 2026. The CLI accepted the project operations in sequence. An offline fixture step assigned scenario timestamps to a separate copy and recomputed predecessor links and IDs using the v1 encoding. The original project log and real test timings are independent. The released 0.1.0 and 0.2.0 readers and the coaching build verified the resulting file.

## Browser evidence

[verify.cjs](verify.cjs) tests the rendered website with Playwright and Chrome. Use a scratch directory for its screenshots and print sample. On Linux with Chrome installed, run the following from the repository root.

```bash
testfile="$PWD/examples/afterlight/verify.cjs"
scratch=$(mktemp -d) || exit 1
(
  cd "$scratch" || exit 1
  npm install --ignore-scripts --no-audit --no-fund playwright-core@1.66.1
  NODE_PATH="$PWD/node_modules" node "$testfile"
)
```

The local run used Chrome 157 on Linux. It checked 101 detail routes against the embedded program, all five theaters and ten collections, the unavailable Friday and available repeat, overlap handling, malformed storage and a reload. There was no horizontal page overflow at 320, 390, 768, 1024 or 1440 CSS pixels. These are browser viewport tests. Device testing, rights review and verification against a real venue schedule remain outside the evidence.
