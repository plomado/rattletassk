# Saved example projects

**Start with [Afterlight](afterlight/README.md)**. Follow a fictional festival customer from a phone call to a working website through 317 tasks. The [full-day log](afterlight/project.jsonl) preserves the changed brief, the handoff, the mistake a one-sided test would miss and the decisions still needed before launch.

## Short examples

Open any file below to read the full history on GitHub. Each folder is a separate project. The compiled CLI wrote these files using synthetic data and scripted worker identities.

| Project file | What happened |
| --- | --- |
| [Photo import handoff](handoff/project.jsonl) | One worker spots a filename collision and releases the task. The next worker identifies the actual duplicate and checks all three originals. |
| [Invoice export](evidence/project.jsonl) | A worker compares 1,002 invoice IDs and records the result. Only the accepted completion appears. |
| [Changed requirements](conflict/project.jsonl) | A decision excludes four voided invoices. The task stays claimed with a question for the owner about how to reconcile the export. |
| [Two workers on one machine](parallel/project.jsonl) | Two workers claim independent tasks. Only one gets the contested task. A project decision pauses both. |

For a shorter view, run these read-only commands from the repository root after building. Change `handoff` to any of the other folder names.

```bash
rt="$PWD/bin/rattletassk"
(
  cd examples/handoff || exit 1
  "$rt" verify
  "$rt" story
  "$rt" list --json
)
```

To try a write, copy a project into a new directory first.

```bash
rt="$PWD/bin/rattletassk"
scratch=$(mktemp -d) || exit 1
cp examples/handoff/project.jsonl "$scratch/" &&
  (cd "$scratch" && "$rt" create "Review the duplicate pair before archiving")
```

## Run the scripts

Run these commands from the repository root after `bash build.sh rattle` or from the unpacked Linux package. The scripts use Python 3.10+ and clean up their temporary projects on exit.

The examples look for `bin/rattletassk` in the source tree and `rattletassk` in the package. Set `RATTLETASSK` to an executable path to override both. An invalid override stops the example. For the original 0.2.0 archive, first run `export RATTLETASSK="$PWD/rattletassk"` from its unpacked folder.

| Run | What to look for |
| --- | --- |
| `python3 examples/demo.py handoff` | A new worker gets the full story and claims the open task. No conversation transcript is available. |
| `python3 examples/demo.py evidence` | The CLI rejects “done”. A worker writes a real CSV, checks its IDs and submits the observed result under the same key. |
| `python3 examples/parallel.py 2` | Two workers with the same login start from the same head. Independent changes succeed, a competing claim loses, and a decision stops stale work. Try 50 for a stress test. |
| `python3 examples/demo.py conflict` | A new decision invalidates the worker's plan. It reads the intervening event and records exactly what needs a human decision. |

The scripts play the workers. They do not contact an AI, run remote jobs or send messages. In a real integration, pass the stderr JSON back to the worker. Only escalate decisions the worker is not authorized to make. Questions in this preview are updates, so an external worker must surface them.
