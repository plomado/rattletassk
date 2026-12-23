"""Plomado regression probe for H077: human intent gate and planner/builder authority."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
CLI = ROOT / "bin" / "rattletassk-rust"


class TestIntentGate(unittest.TestCase):
    def test_unapproved_intent_change_and_builder_close_are_refused(self):
        if not CLI.exists():
            self.skipTest("bin/rattletassk-rust not built")
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as k:
            def run(*args, ok=True):
                p = sp.run([str(CLI), *args], cwd=d, capture_output=True, text=True, timeout=15)
                if ok:
                    self.assertEqual(p.returncode, 0, p.stderr)
                else:
                    self.assertNotEqual(p.returncode, 0, f"expected refusal for {args}")
                return p.stdout

            dk = str(Path(k) / "human.key")
            pk = str(Path(k) / "planner.key")
            run("keygen", dk)
            pp = run("keygen", pk).strip()
            run("--by", "owner", "init", "Probe")
            h = run("verify").split()[2]
            run("--by", "owner", "--key", dk, "--at", h, "authority", "Owner")
            h = run("verify").split()[2]
            run("--by", "owner", "--key", dk, "--at", h, "planner", "grant", pp, "Planner")
            h = run("verify").split()[2]
            ev = json.loads(run("--by", "owner", "--key", dk, "--at", h, "intent", "Never drop backup copies before checksum match."))
            iid = ev["text"].splitlines()[0].removeprefix("Intent: ")
            h = run("verify").split()[2]
            ms = json.loads(run("--by", "planner", "--key", pk, "--at", h, "milestone", "Safe backup", "Checksum verified"))["task"]
            h = run("verify").split()[2]
            run("--by", "builder", "--at", h, "intent-propose", iid[:8], "Allow dropping copies before checksum.", "Faster")
            # Active intent must remain unchanged while proposal is pending.
            info = json.loads(run("intents", "--json"))
            self.assertEqual(info["intents"][0]["statement"], "Never drop backup copies before checksum match.")
            h = run("verify").split()[2]
            # Builder impersonating planner cannot close the goal.
            run("--by", "planner", "--at", h, "claim", ms)
            h = run("verify").split()[2]
            run("--by", "planner", "--at", h, "complete", ms, "Mentioned intent.md", ok=False)
            # Planner with key also cannot close before substantive passing check.
            run("--by", "planner", "--key", pk, "--at", h, "complete", ms, "Looks done", ok=False)


if __name__ == "__main__":
    unittest.main()
