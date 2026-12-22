"""Check the saved project, the noon handoff and the full history without writing."""
from pathlib import Path
from collections import Counter
import hashlib, json, subprocess, sys, tempfile
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'examples'/'afterlight'
exe=Path(sys.argv[1] if len(sys.argv)>1 else ROOT/'bin/rattletassk').resolve()
data=(source/'project.jsonl').read_bytes()
lines=data.splitlines(keepends=True)
events=[json.loads(line) for line in lines]
def run(*args,cwd=source):
    return subprocess.check_output([exe,*args],cwd=cwd,timeout=15)
assert run('read')==data
assert run('verify').split()[1]==b'999'
assert len(set(e['task'] for e in events if e['event']=='create'))==317
assert len({e['request'] for e in events})==len(events)
assert events[-1]['at']-events[0]['at']==36000
assert all(a['at']<=b['at'] for a,b in zip(events,events[1:]))
assert hashlib.sha256((source/'index.html').read_bytes()).hexdigest() in data.decode()
view=json.loads(run('list','--json'))
assert Counter(t['status'] for t in view['tasks'])=={'done':314,'open':3}
cut=next(e for e in events if e['text'].startswith('Noon handoff.'))
assert run('since',cut['id'])==b''.join(lines[cut['seq']:])
with tempfile.TemporaryDirectory() as d:
    Path(d,'project.jsonl').write_bytes(b''.join(lines[:cut['seq']]))
    then=json.loads(run('list','--json',cwd=d))
    active=[t for t in then['tasks'] if t['status']!='done']
    assert len(active)==2
    assert any(t['status']=='open' and 'busiest visitor' in t['title'] for t in active)
    assert any(t['owner']=='illustrator' and 'Night Relay' in t['title'] for t in active)
    for t in active:
        assert json.loads(run('history',t['task']).splitlines()[-1])['event']=='complete'
assert data==(source/'project.jsonl').read_bytes()
print('PASS 317 tasks, 999 events, simulated ten-hour chronology, noon recovery, final outcomes and HTML digest')
