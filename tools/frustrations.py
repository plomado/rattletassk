"""Validate the offline Plomado edition and the evidence stored in project.jsonl."""
from pathlib import Path
import hashlib
import json

FILE = Path(__file__).resolve().parents[1]/'what-people-hate-about-software.md'
# Append editions after independent review. Keep old entries for completed receipts.
EDITIONS = {'50f4b79682fc27fc89056b3b2b280f1d051f732f8d5834d66b5239929e390316': 25}
CURRENT = next(reversed(EDITIONS))

def rules():
    raw = FILE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CURRENT:
        raise ValueError('Plomado checklist changed. Restore the reviewed edition or review a new one.')
    rows = [[v.strip() for v in line.strip('|').split('|')]
            for line in raw.decode().splitlines() if line.startswith('| P')]
    if ([row[0] for row in rows] != ids(CURRENT)
            or any(len(row)!=4 or not all(row) for row in rows)):
        raise ValueError('Incomplete Plomado checklist')
    return {row[0]: dict(complaint=row[1], prevention=row[2], test=row[3]) for row in rows}

def ids(edition):
    return [f'P{i:02}' for i in range(1,EDITIONS[edition]+1)]

def validate(scope):
    if not isinstance(scope,dict) or set(scope) != {'edition','pain','risks'}:
        raise ValueError('Missing Plomado review scope')
    keys = ids(scope['edition'])
    if scope['pain'] not in keys:
        raise ValueError('Choose --pain from the Plomado checklist, such as P13')
    risks = scope['risks']
    if not isinstance(risks,dict) or not risks:
        raise ValueError('Explain what could get worse with --risk P17 "how the change could hide a decision"')
    for key, reason in risks.items():
        if (key not in keys or key == scope['pain'] or not isinstance(reason,str)
                or not 16 <= len(reason.strip()) <= 500 or len(reason.splitlines()) != 1):
            raise ValueError('Give each --risk a different valid ID and explain the failure in one line.')
    return scope

def risks_by_id(risks):
    values = dict(risks)
    if len(values)!=len(risks):
        raise ValueError('Repeated --risk ID')
    return values

def proposal(pain, risks):
    return 'Plomado '+json.dumps(validate(dict(edition=CURRENT,pain=pain,risks=risks_by_id(risks))))

def decode(raw):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError('Duplicate field in review data')
        return obj
    return json.loads(raw,object_pairs_hook=unique)

def read(text):
    row = text.split('\n')[2]
    if not row.startswith('Plomado '):
        raise ValueError('Missing Plomado review scope')
    return validate(decode(row.removeprefix('Plomado ')))

def coverage(scope, report, history, cases):
    # An omission itself can be grounds to block, even before any test runs.
    if report['role'] not in ('design','user') or report['verdict']=='block':
        if 'checks' in report:
            raise ValueError('Omit checks on blocks and technical reviews.')
        return
    checks = report.get('checks')
    if not isinstance(checks,dict) or set(checks)!={scope['pain'],*scope['risks']}:
        raise ValueError('Cover the original problem and every risk separately in checks.')
    seen = set()
    if report['role']=='user':
        for prior in history:
            if prior.get('role')=='design':
                seen.update(' '.join(check['observation'].casefold().split())
                            for check in prior.get('checks',{}).values())
    for key, result in checks.items():
        if not isinstance(result,dict) or set(result)!={'test','observation','verdict'} or result['verdict']!='pass':
            raise ValueError(f'{key} needs a passing check. Block on failed or missing evidence.')
        if report['role']=='user' and result['test']!=cases[key]:
            raise ValueError(f'{key} must rerun the test supplied in the packet.')
        for field in ('test','observation'):
            value = result[field]
            if not isinstance(value,str) or not 16<=len(value.strip())<=1000:
                raise ValueError(f'Explain the {field} for {key}.')
            normalized = ' '.join(value.casefold().split())
            if normalized in seen:
                raise ValueError('Give separate tests and observations for each problem.')
            seen.add(normalized)
