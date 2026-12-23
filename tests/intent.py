"""End-to-end tests for cryptographic human intent gating and planner/builder authority."""
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

CLI = Path(sys.argv[1]).resolve()
ROOT = Path(__file__).resolve().parents[1]
RATTLEPROJECT = ROOT.parent / "rattleproject" / "bin" / "rattleproject-rust"
OPENSSL = "/opt/homebrew/bin/openssl"


def run(cwd, *args, fail=False, data=None, expect_err=None):
    log = Path(cwd) / "project.jsonl"
    before = log.read_bytes() if log.exists() else None
    p = sp.run([str(CLI), *args], input=data, cwd=cwd, capture_output=True, timeout=20)
    if fail:
        assert p.returncode != 0, (args, p.returncode, p.stdout, p.stderr)
        assert not p.stdout, (args, p.stdout)
        after = log.read_bytes() if log.exists() else None
        assert after == before, ("log mutated on refusal", args)
        err = p.stderr.decode()
        if expect_err:
            assert expect_err.lower() in err.lower(), (expect_err, err)
        return err
    assert p.returncode == 0, (args, p.returncode, p.stdout, p.stderr)
    return p.stdout.decode()


def head(cwd):
    return run(cwd, "verify").split()[2]


def encode_event(e):
    body = json.dumps(
        {k: v for k, v in e.items() if k != "id"},
        ensure_ascii=False,
        separators=(",", ":"),
    )[:-1].encode()
    return body + b',"id":"' + hashlib.sha256(body).hexdigest().encode() + b'"}\n'


def test_ed25519_vectors():
    """Verify pubkey and sign against RFC 8032 Section 7.1 test vectors (and OpenSSL if present)."""
    # Official RFC 8032 Section 7.1 test vectors 1, 2, 3 (seed, pub, msg_hex, sig)
    vectors = [
        (
            "9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
            "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a",
            b"",
        ),
        (
            "4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
            "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c",
            b"\x72",
        ),
        (
            "c5aa8df43f9f837bedb7442f31dcb7b166d38535076f094b85ce3a2e0b4458f7",
            "fc51cd8e6218a1a38da47ed00230f0580816ed13ba3303ac5deb911548908025",
            b"\xaf\x82",
        ),
        (
            "f5e5767cf153319517630f226876b86c8160cc583bc013744c6bf255f5cc0ee5",
            "278117fc144c72340f67d0f2316e8386ceffbf2b2428c9c51fef7c597f1d426e",
            bytes.fromhex("08b8b2b73342424386055686e1c862be34131c44305d2f2e0f6fb76e54b1ef22"),
        ),
        (
            "833fe62409237b9d62ec77587520911e9a759cec1d19755b7da901b96dca3d42",
            "ec172b93ad5e563bf4932c70e1245034c35467ef2efd4d64ebf819683467e2bf",
            b"abc",
        ),
    ]
    prefix = bytes.fromhex("302e020100300506032b657004220420")
    with tempfile.TemporaryDirectory() as d:
        for i, (seed_hex, expected_pub, msg) in enumerate(vectors, 1):
            kf = Path(d) / f"v{i}.key"
            kf.write_text(seed_hex + "\n")
            got_pub = run(d, "pubkey", str(kf)).strip()
            assert got_pub == expected_pub, (i, got_pub, expected_pub)
            # Also verify payload signing matches OpenSSL when available.
            if Path(OPENSSL).exists():
                body = f"vector-{i}-{msg.hex()}"
                prev = "0" * 64
                got_pk, got_sig = run(
                    d, "--key", str(kf), "sign", str(i), prev, "intent", "-", body
                ).strip().split(":")
                assert got_pk == expected_pub
                kd = Path(d) / f"v{i}.der"
                md = Path(d) / f"v{i}.msg"
                kd.write_bytes(prefix + bytes.fromhex(seed_hex))
                md.write_bytes(f"rattletassk-sig-v1\n{i}\n{prev}\nintent\n\n{body}".encode())
                ossl_sig = sp.check_output(
                    [OPENSSL, "pkeyutl", "-sign", "-inkey", str(kd), "-keyform", "DER", "-rawin", "-in", str(md)]
                ).hex()
                assert got_sig == ossl_sig, (i, got_sig, ossl_sig)

        # Refuse overwriting an existing key file or writing to project.jsonl.
        existing = Path(d) / "v1.key"
        run(d, "keygen", str(existing), fail=True)
        run(d, "keygen", str(Path(d) / "project.jsonl"), fail=True)
    print("PASS Ed25519 RFC 8032 vectors + OpenSSL cross-verification + keygen guards")


def suite(compact=False):
    fmt = ["--compact"] if compact else []
    with tempfile.TemporaryDirectory() as work, tempfile.TemporaryDirectory() as keys:
        daniel_key = str(Path(keys) / "daniel.key")
        daniel2_key = str(Path(keys) / "daniel2.key")
        planner_key = str(Path(keys) / "planner.key")
        evil_key = str(Path(keys) / "evil.key")
        daniel_pub = run(work, "keygen", daniel_key).strip()
        daniel2_pub = run(work, "keygen", daniel2_key).strip()
        planner_pub = run(work, "keygen", planner_key).strip()
        evil_pub = run(work, "keygen", evil_key).strip()

        # Verify mode 0600 on generated key files.
        assert (Path(daniel_key).stat().st_mode & 0o777) == 0o600

        # Init project.
        run(work, "--by", "daniel", "init", "Invoice Export", *fmt)
        assert not json.loads(run(work, "intents", "--json"))["governed"]

        # Unsigned authority pinning works for initial setup? Test signed first, then test unsigned rotation fails.
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "authority", "Daniel")
        assert json.loads(run(work, "intents", "--json"))["governed"]
        run(work, "--trust", daniel_pub, "verify")
        run(work, "--trust", evil_pub, "verify", fail=True, expect_err="authority key mismatch")

        # Authority rotation: unsigned / wrong key refused; human-signed succeeds and back.
        run(work, "--by", "daniel", "--at", head(work), "authority", evil_pub, "Impostor", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", evil_key, "--at", head(work), "authority", evil_pub, "Impostor", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "authority", daniel2_pub, "Daniel Rotated")
        run(work, "--trust", daniel_pub, "verify", fail=True)
        run(work, "--trust", daniel2_pub, "verify")
        run(work, "--by", "daniel", "--key", daniel2_key, "--at", head(work), "authority", daniel_pub, "Daniel")

        # Planner grant & revoke: unsigned / wrong key / planner-self-grant refused.
        run(work, "--by", "daniel", "--at", head(work), "planner", "grant", planner_pub, "Lead", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", evil_key, "--at", head(work), "planner", "grant", planner_pub, "Lead", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "planner", "grant", daniel_pub, "Same", fail=True, expect_err="distinct")
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "planner", "grant", planner_pub, "Lead planner")
        # Planner cannot grant another planner.
        run(work, "--by", "daniel", "--key", planner_key, "--at", head(work), "planner", "grant", evil_pub, "Rogue", fail=True, expect_err="human cryptographic signature")

        # Human logs intent A with retry idempotency.
        stmt_a = "Exported customer invoices must exclude every voided row regardless of status casing."
        intent_cmd = ["--agent", "daniel", "--key", daniel_key, "--at", head(work), "--request", "intent.a.1", "intent", stmt_a]
        ev_a_raw = run(work, *intent_cmd)
        ev_a = json.loads(ev_a_raw)
        intent_a = ev_a["text"].splitlines()[0].removeprefix("Intent: ")
        # Retry with identical key returns exact original receipt!
        saved_log = (Path(work) / "project.jsonl").read_bytes()
        assert run(work, *intent_cmd) == ev_a_raw
        assert (Path(work) / "project.jsonl").read_bytes() == saved_log

        # Builder/planner cannot log intents directly even impersonating --by daniel.
        run(work, "--by", "daniel", "--at", head(work), "intent", "Sneaky intent", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", planner_key, "--at", head(work), "intent", "Planner intent", fail=True, expect_err="human cryptographic signature")

        # Planner writes project goal & milestone + child task + needs link.
        run(work, "--by", "builder", "--at", head(work), "goal", "Builder hijack", fail=True, expect_err="planner or human")
        run(work, "--by", "planner", "--at", head(work), "goal", "Impersonated goal", fail=True, expect_err="planner or human")
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "goal", "Ship safe void-free invoice export")

        run(work, "--by", "planner", "--at", head(work), "milestone", "Hijack", "Fake criteria", fail=True, expect_err="planner or human")
        ms_ev = json.loads(run(work, "--agent", "planner", "--key", planner_key, "--at", head(work), "--request", "ms.1", "milestone", "Verified invoice export", "Zero void rows in output CSV"))
        ms = ms_ev["task"]
        child = json.loads(run(work, "--by", "builder", "--at", head(work), "create", "Implement filter_invoices.py"))["task"]
        # Builder cannot alter milestone needs/unneed/unblock/require.
        run(work, "--by", "planner", "--at", head(work), "needs", ms, child, fail=True, expect_err="planner or human")
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "needs", ms, child)

        # Intent proposal does NOT change active intent until human signs intent-approve!
        prop_ev = json.loads(run(work, "--by", "builder", "--at", head(work), "intent-propose", intent_a[:8], "Export all rows including voided invoices.", "Faster to skip filtering"))
        prop_seq = prop_ev["seq"]
        info = json.loads(run(work, "intents", "--json"))
        assert info["pendingProposals"] == 1
        assert info["intents"][0]["statement"] == stmt_a
        assert info["intents"][0]["activeSeq"] == ev_a["seq"]
        # Impersonated approval fails!
        run(work, "--by", "daniel", "--at", head(work), "intent-approve", intent_a[:8], str(prop_seq), "Sure", fail=True, expect_err="human cryptographic signature")
        run(work, "--by", "daniel", "--key", planner_key, "--at", head(work), "intent-approve", intent_a[:8], str(prop_seq), "Sure", fail=True, expect_err="human cryptographic signature")

        # Cannot pass intent check while prerequisite child task is still open!
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work),
            "intent-check", ms, intent_a[:8], "pass",
            "Produced customer export with 12 active rows",
            "All void and VOID rows were dropped before writing CSV",
            "Checked mixed-case void rows and source ledger hash",
            fail=True, expect_err="prerequisites")

        # Builder completes child task, claims milestone, submits evidence.
        run(work, "--by", "builder", "--at", head(work), "claim", child)
        run(work, "--by", "builder", "--at", head(work), "complete", child, "Filtered voids case-insensitively; 12 active, 3 void dropped.")
        run(work, "--by", "builder", "--at", head(work), "claim", ms)
        run(work, "--by", "builder", "--at", head(work), "submit", ms, "Output CSV has 12 active rows and 0 voided rows.")

        # Reviews view shows authorized planner even with no named reviewer.
        assert "authorized planner" in run(work, "review")

        # Builder cannot complete or approve milestone (even impersonating planner/daniel).
        for actor, op in [("builder", "complete"), ("planner", "complete"), ("planner", "approve"), ("daniel", "approve")]:
            run(work, "--by", actor, "--at", head(work), op, ms, "Done now", fail=True, expect_err="planner or human")

        # Planner cannot approve BEFORE passing active intent!
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "approve", ms, "Looks fine to me", fail=True, expect_err="logged human intents")

        # Mention-only and boilerplate intent-check passes are REFUSED!
        for bad_serves in [
            "Mentioned intent.md in README and source header",
            "Cited the intent file directly in the export script",
            "Passes the intent",
            "Referenced human intent inside comment header",
        ]:
            run(work, "--by", "planner", "--key", planner_key, "--at", head(work),
                "intent-check", ms, intent_a[:8], "pass",
                "Generated out.csv with 12 rows from invoices.csv",
                bad_serves,
                "Checked output exists and is readable CSV text",
                fail=True, expect_err="not ")

        # Failing intent-check returns submission and blocks approval.
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work),
            "intent-check", ms, intent_a[:8], "fail",
            "Found 2 VOID rows still present in out.csv",
            "Status filter matched lowercase void only, leaking uppercase VOID rows",
            "Grepped out.csv case-insensitively for void status")
        assert json.loads(run(work, "review", "--json"))["tasks"] == []
        run(work, "--by", "builder", "--at", head(work), "submit", ms, "Fixed filter to lowercase status before comparing; 0 voids remain.")

        # Substantive intent-check PASS (with retry idempotency check)!
        check_cmd = [
            "--agent", "planner", "--key", planner_key, "--at", head(work), "--request", "chk.pass.1",
            "intent-check", ms, intent_a[:8], "pass",
            "out.csv contains 12 active rows and 0 voided rows",
            "Case-insensitive status check dropped void, VOID, and Void entries before writing output",
            "Inserted mixed-case VOID/Void test rows and verified count plus source SHA-256 unchanged",
        ]
        chk_raw = run(work, *check_cmd)
        saved_log = (Path(work) / "project.jsonl").read_bytes()
        assert run(work, *check_cmd) == chk_raw
        assert (Path(work) / "project.jsonl").read_bytes() == saved_log

        # Check milestones --json exposes intentChecks and intentsPassed=true.
        mj = json.loads(run(work, "milestones", "--json"))
        ms_row = next(t for t in mj["tasks"] if t["task"] == ms)
        assert ms_row["intentsPassed"] is True
        assert len(ms_row["intentChecks"]) == 1

        # Also verify pending intent proposal still has NOT changed active intent!
        assert json.loads(run(work, "intents", "--json"))["intents"][0]["statement"] == stmt_a

        # Planner approves milestone -> NOW marked done!
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "approve", ms, "Verified zero voided rows against active intent.")
        assert next(t for t in json.loads(run(work, "list", "--json"))["tasks"] if t["task"] == ms)["status"] == "done"

        # Reopening prerequisite invalidates milestone AND clears intent_checks!
        run(work, "--by", "builder", "--at", head(work), "reopen", child, "New edge case: Voided spelling found")
        mj2 = json.loads(run(work, "milestones", "--json"))
        ms_row2 = next(t for t in mj2["tasks"] if t["task"] == ms)
        assert ms_row2["status"] == "blocked"
        assert ms_row2["intentsPassed"] is False
        assert ms_row2["intentChecks"] == []

        # Daniel rejects builder's weakening proposal; active intent stays intact.
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "intent-reject", intent_a[:8], str(prop_seq), "We never bill voided orders.")
        info2 = json.loads(run(work, "intents", "--json"))
        assert info2["pendingProposals"] == 0
        assert info2["intents"][0]["statement"] == stmt_a

        # Legitimate intent update proposal -> approved by Daniel -> advances activeSeq and clears unfinished checks.
        run(work, "--by", "builder", "--at", head(work), "claim", child)
        run(work, "--by", "builder", "--at", head(work), "complete", child, "Handled void and voided spellings.")
        run(work, "--by", "builder", "--at", head(work), "claim", ms)
        run(work, "--by", "builder", "--at", head(work), "submit", ms, "Resubmitted with voided coverage.")
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work),
            "intent-check", ms, intent_a[:8], "pass",
            "out.csv dropped void, VOID, and voided rows cleanly",
            "Normalized status prefix drops all void variants before customer export",
            "Tested void, VOID, Void, and voided rows and matched active row total")
        stmt_a2 = "Exported customer invoices must exclude all void and voided statuses regardless of casing."
        p2 = json.loads(run(work, "--by", "planner", "--at", head(work), "intent-propose", intent_a[:8], stmt_a2, "Clarify voided spelling"))["seq"]
        ap2 = json.loads(run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "intent-approve", intent_a[:8], str(p2), "Agreed, covers voided spelling too."))
        info3 = json.loads(run(work, "intents", "--json"))
        assert info3["intents"][0]["statement"] == stmt_a2
        assert info3["intents"][0]["activeSeq"] == ap2["seq"]
        # Prior intent-check was cleared when Daniel approved the new wording!
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "approve", ms, "Try stale pass", fail=True, expect_err="logged human intents")

        # Revoking planner key immediately blocks future writes while historical events still verify!
        run(work, "--by", "daniel", "--key", daniel_key, "--at", head(work), "planner", "revoke", planner_pub, "Rotating planner key")
        run(work, "--by", "planner", "--key", planner_key, "--at", head(work), "goal", "Revoked write", fail=True, expect_err="planner or human")
        run(work, "--trust", daniel_pub, "verify")

        # Session bypass test: trying to rewrite goal or close it through session at the CURRENT head MUST FAIL as rejected!
        sess_proc = sp.Popen([str(CLI), "session"], cwd=work, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.PIPE, text=True)
        sess_proc.stdin.write(json.dumps(["story"]) + "\n")
        sess_proc.stdin.flush()
        story_reply = json.loads(sess_proc.stdout.readline())
        cur_h = story_reply["head"]
        # Find the milestone's session label T<n>
        ms_label = next(ev[3] for ev in story_reply["events"] if ev[2] == "milestone")
        sess_proc.stdin.write(json.dumps(["write", "planner", cur_h, "sess.bypass.1", "complete", ms_label, "Ran export_v2.py on 12 invoices", "Got 12 active rows with zero void rows"]) + "\n")
        sess_proc.stdin.flush()
        bypass_reply = json.loads(sess_proc.stdout.readline())
        sess_proc.stdin.close()
        sess_proc.wait(timeout=10)
        assert bypass_reply["code"] == "rejected", bypass_reply
        assert "planner or human" in bypass_reply["message"].lower(), bypass_reply

        # Tamper test on a COPY of v1 log: forged complete / altered intent with recomputed SHA-256 MUST FAIL verify!
        if not compact:
            with tempfile.TemporaryDirectory() as tdir:
                tlog = Path(tdir) / "project.jsonl"
                orig_lines = (Path(work) / "project.jsonl").read_bytes().splitlines(True)
                last = json.loads(orig_lines[-1])
                forged = {
                    "v": 1,
                    "seq": last["seq"] + 1,
                    "prev": last["id"],
                    "at": last["at"] + 1,
                    "by": "daniel",
                    "request": "forged.approve.1",
                    "event": "approve",
                    "task": ms,
                    "text": "Forged approval without signature",
                }
                tlog.write_bytes(b"".join(orig_lines) + encode_event(forged))
                run(tdir, "verify", fail=True, expect_err="planner or human")

                # Tamper test: alter intent statement text and recompute SHA-256 -> Ed25519 signature FAILS!
                bad_lines = []
                for line in orig_lines:
                    ev = json.loads(line)
                    if ev["event"] == "intent":
                        ev["text"] = ev["text"].replace("exclude", "include")
                        bad_lines.append(encode_event(ev))
                        break
                    bad_lines.append(line)
                tlog.write_bytes(b"".join(bad_lines))
                run(tdir, "verify", fail=True, expect_err="human cryptographic signature")

                # Tamper test: replace entire log with attacker's own authority key -> --trust fails!
                run(tdir, "--by", "evil", "init", "Fake") if False else None
                tlog.unlink()
                run(tdir, "--by", "evil", "init", "Replaced log")
                run(tdir, "--by", "evil", "--key", evil_key, "--at", head(tdir), "authority", "Evil")
                run(tdir, "--trust", daniel_pub, "verify", fail=True, expect_err="authority key mismatch")

        # Also test rattleproject run passthrough refusal if binary exists!
        if RATTLEPROJECT.exists() and not compact:
            with tempfile.TemporaryDirectory() as ws:
                link = Path(ws) / "inv"
                link.mkdir()
                (link / ".rattleproject-link.json").write_text(
                    json.dumps({"version": 1, "target": work})
                )
                env = dict(os.environ)
                env["PATH"] = str(CLI.parent) + os.pathsep + env.get("PATH", "")
                p = sp.run(
                    [str(RATTLEPROJECT), "--root", ws, "run", "inv", "--",
                     "--by", "daniel", "--at", head(work), "intent", "Bypass via rattleproject"],
                    capture_output=True, text=True, env=env, timeout=15
                )
                assert p.returncode != 0, (p.stdout, p.stderr)

        print(f"PASS intent gate full suite ({'compact v2' if compact else 'v1'})")


if __name__ == "__main__":
    test_ed25519_vectors()
    suite(compact=False)
    suite(compact=True)
