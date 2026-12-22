"""Switch compilers mid-shift, replay lost replies and compare both projections."""
from pathlib import Path
import json
import subprocess as sp
import sys
import tempfile

left, right = (Path(arg).resolve() for arg in sys.argv[1:])
if not __debug__:
    sys.exit("Run with assertions enabled.")

def invoke(cli, *args, status=0):
    p = sp.run([cli,*args], cwd=work, capture_output=True, timeout=15)
    assert p.returncode == status, (args,p)
    return p.stdout,p.stderr

def compare(*args, status=0):
    a = invoke(left,*args,status=status)
    b = invoke(right,*args,status=status)
    assert a == b, args
    return a[0]

def write(name, *args):
    before = compare('verify').split()[2].decode()
    proposal = ['--by',name,'--at',before,'--request','shift.'+before,*args]
    seq = int(compare('verify').split()[1])
    first,second = (left,right) if seq%2 else (right,left)
    receipt = invoke(first,*proposal)[0]
    saved = log.read_bytes()
    assert invoke(second,*proposal)[0] == receipt and saved == log.read_bytes()
    for view in ['brief','resume','milestones','next','blocked','review']:
        compare('--by','sam',view)
        json.loads(compare('--agent','lee',view,'--json'))
    change, = json.loads(compare('resume',before,'--json'))['changes']
    assert change['op'] == args[0] and change['by'] == name
    if args[0]=='goal':
        assert compare('event',str(change['seq']),'--json') == compare('find',change['text'],'--json')
    return json.loads(receipt)['task']

for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as work:
        log = Path(work)/'project.jsonl'
        invoke(left,'--by','sam','init','Release rehearsal',*fmt)
        write('lee','goal','Deliver a private preview — 100 films')
        proof = write('sam','create','Confirm date and room')
        gate = write('lee','milestone','Preview verified','Independent venue check')
        write('lee','needs',gate,proof)
        write('lee','require',gate,'lee')
        write('sam','priority',proof,'high')
        write('sam','claim',proof)
        write('sam','block',proof,'Missing the room sheet.')
        write('sam','handoff',proof,'Compare Friday and Saturday.')
        write('kim','unblock',proof,'Approved copy received.')
        write('kim','claim',proof)
        write('kim','complete',proof,'Matched all 101 performances.')
        write('sam','claim',gate)
        write('sam','submit',gate,'All performances checked.')
        write('lee','return',gate,'Which version?')
        write('sam','submit',gate,'Venue sheet 19.')
        write('lee','approve',gate,'Confirmed version 19.')
        write('kim','reopen',proof,'Venue replaced its schedule.')
        row, = json.loads(compare('milestones','--json'))['tasks']
        assert row['status']=='blocked' and row['invalidatedBy']==19
        snapshot = log.read_bytes()
        log.write_bytes(snapshot[:-3])
        for args in [('event','1'), ('find','films'), ('brief','--json')]:
            assert not compare(*args,status=1)
        assert log.read_bytes()==snapshot[:-3]
        print('PASS alternating shift, receipts, six views, withdrawal and damaged tail',fmt or 'v1')
