"""Run actual native sessions on the captured paired workload."""
import hashlib
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

exe, folder = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
calls = json.loads((folder/'rattletassk.json').read_text())['calls']

def replay(work, compact):
    turns, keys, events, seen = [], {}, [], []
    head, checkpoint = 'root', None
    with sp.Popen([exe,'session'],cwd=work,text=True,stdin=sp.PIPE,stdout=sp.PIPE) as proc:
        for call in calls:
            op, n = call['op'], call['n']
            if op == 'list':
                args = ['since',checkpoint] if checkpoint else ['story']
            elif op == 'detail':
                args = ['history',keys[n]]
            else:
                a = shlex.split(call['command'])
                assert a[7] == op
                args = ['write',a[2],head,a[6],op,*a[8:]]
                if op in ('claim','update','complete'):
                    args[5] = keys[n]
                if op == 'init' and compact:
                    args.append('--compact')
            command = json.dumps(args,ensure_ascii=False,separators=(',',':'))+'\n'
            proc.stdin.write(command)
            proc.stdin.flush()
            response = proc.stdout.readline()
            r = json.loads(response)
            head = r['head']
            turns.append(dict(op=op,command=command,response=response))
            if op == 'list':
                checkpoint = head
                seen.extend(r['events'])
                assert seen == events
            elif op == 'detail':
                assert r['events'] == [e for e in events if e[3] == keys[n]]
            else:
                assert r['code'] == 'accepted' and r['next']
                if op == 'create':
                    keys[n] = r['task']
                assert r['task'] == keys.get(n,'')
                e = json.loads(call['out'])
                events.append([e['seq'],e['by'],op,r['task'],e['text']])
        proc.stdin.close()
        assert proc.wait(timeout=10) == 0
    assert len(seen) == len(events) == 974 and len(keys) == 317
    assert len(turns)==993
    assert len(list(work.iterdir()))==1
    data = (work/'project.jsonl').read_bytes()
    raw = sp.check_output([exe,'read'],cwd=work)
    assert len(raw.splitlines())==974
    assert all(json.loads(row)['v']==(2 if compact else 1) for row in data.splitlines())
    assert sp.check_output([exe,'verify'],cwd=work).split()[1]==b'974'
    return dict(turns=turns,bytes=len(data),expandedBytes=len(raw))

output = {'sha256':hashlib.sha256(exe.read_bytes()).hexdigest()}
for label in ('v1','compact'):
    with tempfile.TemporaryDirectory() as d:
        output[label] = replay(Path(d), label=='compact')
a,b = output['v1'],output['compact']
assert a['bytes'] == b['expandedBytes']
assert a['turns'][1:] == b['turns'][1:]
(folder/'native.json').write_text(json.dumps(output,ensure_ascii=False))
print('PASS both native formats, 974 writes, 13 chronological reads and six histories')
