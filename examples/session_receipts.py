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
