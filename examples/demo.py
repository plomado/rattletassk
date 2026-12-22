"""Scripted workers. The CLI, project log, race and CSV checks are real."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

binary = Path(os.environ.get("RATTLETASSK", Path(__file__).resolve().parents[1] / "bin/rattletassk")).resolve()


def run(who, *args, want="accepted"):
    p = subprocess.run([binary, "--agent", who, *args], capture_output=True, text=True, timeout=10)
    feedback = json.loads(p.stderr)
    if feedback["code"] != want or p.returncode != int(want in ("needs_detail", "stale")):
        raise RuntimeError(feedback)
    if p.returncode:
        print(feedback["message"], feedback["next"])
        return None
    if want == "snapshot":
        print(p.stdout, end="")
        return feedback["head"]
    return json.loads(p.stdout)


def change(who, head, key, *args, **kwargs):
    return run(who, "--at", head, "--request", key, *args, **kwargs)


def demo(mode):
    start = change("lead", "root", "start", "init", "Offline invoice export")
    decision = change("lead", start["id"], "why", "decision", "Keep all rows",
                      "A single missing invoice breaks reconciliation")
    task = change("lead", decision["id"], "task", "create", "Check invoice CSV",
                  "Match every input ID exactly once")["task"]
    # Fresh worker only sees the project. Keep the head from this exact read.
    head = run("sky", "story", want="snapshot")
    claim = change("sky", head, "take", "claim", task)
    if mode == "handoff":
        print("Claim accepted", claim["id"])
        return
    if mode == "conflict":
        change("lead", claim["id"], "scope", "decision", "Exclude voided invoices",
               "Accounting changed the scope of this export")
        change("sky", claim["id"], "work", "update", task, "Checking all input IDs", want="stale")
        revised = run("sky", "since", claim["id"], want="snapshot")
        # A changed requirement needs a new decision, not an automatic retry.
        change("sky", revised, "question", "update", task,
               "Source includes 4 voided invoices. The last decision conflicts with the original check.",
               "Owner decision needed: compare 998 active rows or include the 4 voids separately?")
    elif mode == "evidence":
        change("sky", claim["id"], "finish", "complete", task, "done", want="needs_detail")
        ids = [str(i) for i in range(1, 1003)]
        with open("export.csv", "w", newline="") as f:
            csv.writer(f).writerows([x] for x in ids)
        with open("export.csv", newline="") as f:
            got = [row[0] for row in csv.reader(f)]
        if sorted(got) != sorted(ids):
            raise RuntimeError("Mismatch, leave the task open")
        change("sky", claim["id"], "finish", "complete", task,
               "Compared invoice IDs in export.csv against the fixture",
               f"All {len(got)} IDs matched, including multiplicities")
    run("sky", "story", want="snapshot")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("handoff", "evidence", "conflict"):
        raise SystemExit("Choose handoff, evidence or conflict")
    with TemporaryDirectory() as tmp:
        os.chdir(tmp)
        demo(sys.argv[1])
