# Four ways to try rattletassk

Run these commands from the repository root after `bash build.sh rattle` or from the unpacked Linux package. The scripts use Python 3.10+ and clean up their temporary projects on exit.

The examples look for `bin/rattletassk` in the source tree and `rattletassk` in the package. Set `RATTLETASSK` to an executable path to override both. An invalid override stops the example. For the original 0.2.0 archive, first run `export RATTLETASSK="$PWD/rattletassk"` from its unpacked folder.

| Run | What to look for |
| --- | --- |
| `python3 examples/demo.py handoff` | A new worker gets the full story and claims the open task. No conversation transcript is available. |
| `python3 examples/demo.py evidence` | The CLI rejects “done”. A worker writes a real CSV, checks its IDs and submits the observed result under the same key. |
| `python3 examples/parallel.py 2` | Two workers with the same login start from the same head. Independent changes succeed, a competing claim loses, and a decision stops stale work. Try 50 for a stress test. |
| `python3 examples/demo.py conflict` | A new decision invalidates the worker's plan. It reads the intervening event and records exactly what needs a human decision. |

The scripts play the workers. They do not contact an AI, run remote jobs or send messages. In a real integration, pass the stderr JSON back to the worker. Only escalate decisions the worker is not authorized to make. Questions in this preview are updates, so an external worker must surface them.
