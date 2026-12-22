# One session per agent

[Download 0.4.4](https://github.com/plomado/rattletassk/releases/tag/v0.4.4) if you need a copy.

On a new host, check x86-64-v3 Linux support with `bash tools/platform.sh` in the checkout or `bash ./platform.sh` in the verified archive. Stop on failure. Start with `rattletassk --version` and `rattletassk --help`. On 0.2.0 use `rattletassk story` for a one-shot handoff. An early 0.4.0 candidate and its release report the same version. Check the archive checksum or [build from source](../README.md#build-and-test). On an unknown build, even `create --help` can write a task. Use the absolute path to the verified executable throughout.

Run `rattletassk session` in a disposable folder for the example below. For real work, start it in the folder containing `project.jsonl`. The 0.2.0 binary predates this command. An agent keeps its own process open and exchanges one UTF-8 JSON line at a time. There is no shared service, label file or background worker. The lock is released between commands. Every operation still replays the file.

## Try the handoff

In an empty directory, start the session and send each request after reading the previous response. The following inputs assume a successful run without other writers. A real client must use the labels it receives.

```jsonl
["write","lead","root","festival.start","init","Afterlight festival preview","--compact"]
["write","lead","H1","festival.repeat","create","Keep the Saturday screening available when Friday sells out. Parents planning a weekend visit were seeing a warning for the whole film.","Friday shows sold out. Saturday still offers a working calendar action for the same film."]
["task","editor","H2","repeat.take","claim","T1"]
["history","T1"]
["write","editor","H3","repeat.find","update","T1","The badge used film capacity for both dates. A check for the Friday warning still passed when Saturday disappeared.","Read availability from each screening and test both actions together at 375 px."]
["write","editor","H4","repeat.verify","complete","T1","Opened the film at 375 px with Friday full, then followed its Saturday link without a reload. Repeated with the old film flag as a negative control.","Friday showed sold out and Saturday exported the right date. The old flag hid Saturday. The external box office was outside this offline test."]
["since","H3"]
```

The last request returns the two new events with the complete observation and evidence. For an existing project, begin with `["story"]`. Use the returned `head` for the next proposal. A snapshot row contains sequence, actor, operation, task label and text, in that order. Project notes have an empty task label. The one-shot `read` command provides full IDs, timestamps and request keys.

| Request | Behavior |
|---|---|
| `["story"]` | Read the entire verified chronology and bind the current head. |
| `["since","H3"]` | Read all later events or report a missing cursor. No changes gives an empty array. |
| `["history","T1"]` | Read one task. Its snapshot head covers the whole project. Review intervening project decisions with `since` before advancing your working base. |
| `["write",worker,head,key,op,...]` | Strict project guard. Use `root` only for init. The remaining arguments follow agent mode. |
| `["task",worker,head,key,op,task,...]` | Independent task guard. Accept changes to other tasks. Reject changes to this task, decisions and project notes. |

The input is a restricted JSON array of up to eight strings. Send literal UTF-8 with standard escapes for backslash, quote, newline, carriage return and tab. In Python use `json.dumps(args, ensure_ascii=False)`. Send a newline after every request. A complete final array also runs when the pipe closes, even if the sender dies before writing the newline. If you lose the reply, inspect the verified history for your request key before retrying. An incomplete array that is still valid UTF-8 gets an `invalid` reply and cannot reserve a key.

A cut inside a multibyte character ends the process with `session input must be UTF-8` on stderr. There is no JSON reply for that frame. Earlier complete requests may have committed. Restart with the same executable. Use the one-shot `read` command to check the worker, request key and full predecessor ID, then start a fresh session with `["story"]`. Never reuse a label from the closed session. Repeat an uncertain write only with its original guard and key.

If the input stream fails, the current build exits 1 with `I/O failed during session input` and the operating system error. A read failure is different from closing the pipe. Even a complete array waiting for its newline is discarded on a read error. Follow the recovery steps above for earlier writes. On 0.4.4, write-only stdin can look like a clean end of input and other read errors can look like bad UTF-8. Check the stream before changing the text.

Versions 0.4.1 through 0.4.4 reject nonbreaking spaces and other non-JSON separators outside strings. For example, a pasted nonbreaking space after a comma can produce `Send one JSON array of UTF-8 strings per line.` Serialize the array again. Preserve the text inside each string. Released 0.4.0 can accept those malformed separators, so check the original request key first.

## What to do with a reply

- **accepted** carries the new head, a task label when applicable and coaching in `next`. The full event is saved once. If `reviewSince` appears, read from that older label to see the intervening events.
- **stale** leaves the log unchanged. Run `since` with the original label. Review the new facts before deciding whether to proceed. A missing cursor can indicate another branch.
- **needs_detail**, **usage**, **invalid_scope**, **invalid** and **rejected** require correction. A failed proposal does not reserve a new request key. After an ownership refusal send `["story"]` for decisions and then `["history","T1"]` with your actual task label for the latest claim. The 0.4.4 hint suggests `list --json`, which is a one-shot command. Task history alone omits project decisions.
- **replayed** returns the original receipt head. If the reply includes `reviewSince`, run `since` from that label. Otherwise use the receipt head. This covers both intervening changes and later work. On 0.4.3 the replay hint can skip the intervening changes. Prefer `reviewSince` even if the hint names a newer label.
- A fatal I/O or verification error may end the session. If a receipt was lost, inspect the verified log for the request key before attempting another write. Within a live session, retry the same proposal and key. After restart recover full IDs from the one-shot CLI and verify the original base before retrying.

**Labels belong to one running process.** An agent can call a revision H1 while another calls that same revision H3. Never send labels across processes, store them for a later session, or derive them from event numbers. Keep the worker identity and request keys stable. A new process starts with empty label tables and may reuse names. The engine expands each label back to the original full ID before applying the ordinary write checks. See [the concurrent session test](../tests/session.py).

## Opt in to shorter success replies

Send `["receipts","rows"]` and wait for `{"receipts":"rows"}`. Each ordinary success becomes an array containing `"accepted"`, head, task (empty for a project event) and the complete next instruction. Keep handling objects for errors, replays, snapshots and any success with `reviewSince`. If the server rejects negotiation, keep using objects. Switch back with `["receipts","inline"]`. Restarting also restores the default.

### Reuse guidance across many writes

Use `["receipts","guides"]` only when the client can keep the returned guidance in context. The acknowledgement contains `"receipts":"guides"` and a `guides` object keyed by operation. Keep that object for this process. For example, `["accepted","H3","T1","claim"]` means to follow the claim instruction for T1. It tells the worker to read story for project decisions before task history, explain why the change matters and how to test it, and record discoveries and reproducible evidence.

This Python example checks the shape of success receipts. Start with `ack = {"receipts": "inline"}` in a new process. After negotiation use the acknowledgement from that session. A head is H followed by a positive decimal number. A task is T followed by a positive decimal number, or an empty string for a project event. Use the labels the session returns.

In rows and guides modes, an accepted object needs a distinct review cursor and a task. Replays stay objects even without a gap. The sample expects printable, single-line coaching with at least one ASCII letter, as emitted by this CLI. The decoder passes other objects through. Handle snapshots and errors separately. A well-formed label alone cannot prove which request succeeded. Check the response against the pending request. If a reply is malformed or unexpected, stop and reconcile against the log before retrying.

```python
import re

def decode(reply, ack):
    mode = ack.get("receipts") if isinstance(ack, dict) else None
    if mode not in ("inline", "rows", "guides"):
        raise ValueError("Unknown receipt mode")
    project_ops = ("init", "decision", "note")
    task_ops = ("create", "claim", "update", "release", "complete", "reopen")
    if (isinstance(reply, dict) and reply.get("code") == "accepted"
            and mode != "inline" and "reviewSince" not in reply):
        raise ValueError("Expected a row or a review cursor")
    if isinstance(reply, list):
        if len(reply) != 4 or reply[0] != "accepted" or mode == "inline":
            raise ValueError("Unexpected row")
        code, head, task, instruction = reply
        if mode == "guides":
            guides = ack.get("guides")
            if (instruction not in project_ops + task_ops
                    or not isinstance(guides, dict) or not isinstance(task, str)
                    or bool(task) != (instruction in task_ops)):
                raise ValueError("Invalid guide or task")
            template = guides.get(instruction)
            if not isinstance(template, str):
                raise ValueError("Missing guide")
            instruction = template.replace("{task}", task)
        reply = dict(code=code, head=head, task=task, next=instruction)
    if not isinstance(reply, dict):
        raise ValueError("Expected a reply object")
    if reply.get("code") in ("accepted", "replayed"):
        for field, pattern in (("head", r"H[1-9][0-9]*"), ("task", r"(?:T[1-9][0-9]*)?"),
                               ("reviewSince", r"H[1-9][0-9]*")):
            if field == "reviewSince" and field not in reply:
                continue
            value = reply.get(field)
            if not isinstance(value, str) or not re.fullmatch(pattern, value):
                raise ValueError("Invalid " + field)
        if "reviewSince" in reply and (not reply["task"] or reply["reviewSince"] == reply["head"]):
            raise ValueError("Invalid task review cursor")
        hint = reply.get("next")
        if (not isinstance(hint, str) or not hint.isprintable()
                or not re.search("[A-Za-z]", hint) or hint.strip() in project_ops + task_ops):
            raise ValueError("Expected an expanded instruction")
    return reply
```

Never substitute inside project text. Reissue the handshake if the table drops out of context. Switch to rows or inline when each instruction needs to be self-contained. Expanding every reply before putting it in a model prompt costs the repeated text again. The [measurement](../bench/tokens.md#reusing-the-coaching) counts what crosses the session interface.
