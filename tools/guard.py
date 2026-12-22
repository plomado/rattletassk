"""Compare two trusted local executables. Never run commands from project text."""
from pathlib import Path
import hashlib
import json
import os
import statistics
import subprocess as sp
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT/'examples/afterlight/project.jsonl'
SUITES = ('check','regressions','afterlight','coaching','compact','session','release','improve','review')
# Allowed increase = larger of relative and absolute tolerance. No aggregate score.
BUDGETS = {'binary_bytes':(.05,0), 'log_bytes':(.05,0), 'tokens':(.05,0),
           'wall_ms':(.20,1), 'cpu_ms':(.20,1), 'rss_kib':(.20,512)}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def violations(before,after):
    result = []
    for k,(fraction,floor) in BUDGETS.items():
        a,b = before.get(k),after.get(k)
        if not all(isinstance(x,(float,int)) and 0<x<float('inf') for x in (a,b)):
            result.append(f'{k} missing or invalid')
        elif b > a + max(floor,fraction*a):
            result.append(f'{k} increased from {a} to {b}')
    return result

def require(args, **kwargs):
    p = sp.run(args, capture_output=True, timeout=120, **kwargs)
    if p.returncode:
        detail = (p.stderr or p.stdout).decode(errors='replace')[-350:]
        raise ValueError(f'{Path(args[0]).name} {Path(args[1]).name} failed ({p.returncode}) {detail}')
    return p.stdout

def probe(name,cli):
    # Name is checked by improve.py. No execution of log-provided paths.
    p = sp.run([sys.executable,ROOT/'tests/probes'/f'{name}.py',cli],
               capture_output=True,text=True,timeout=90)
    outcome = p.stdout.strip()
    if (p.returncode,outcome.split(' ',1)[0]) not in ((0,'PASS'),(1,'FAIL')):
        raise ValueError('Inconclusive probe. '+(p.stderr or outcome)[-350:])
    return p.returncode==0,outcome

def sample(cli,meter,work):
    p = sp.run([meter,cli,'verify'],cwd=work,capture_output=True,timeout=15)
    if p.returncode or not p.stdout.startswith(b'OK 999 '):
        raise ValueError('Afterlight replay failed')
    wall,user,system,rss = map(float,p.stderr.split(b'METER ')[-1].split())
    return [1000*wall,1000*(user+system),rss]

def costs(cli,folder):
    folder.mkdir()
    calls = [['write','lead','root','r1','init','Festival preview','--compact'],
             ['write','lead','H1','r2','create','Keep Saturday available when Friday sells out.',
              'The Saturday button must export the calendar date.'],
             ['task','editor','H2','r3','claim','T1'],
             ['write','editor','H3','r4','complete','T1','Opened Friday then Saturday at 375 px.',
              'Friday showed sold out. Saturday exported the repeat date.'],
             ['since','H1']]
    lines = [json.dumps(x,separators=(',',':'))+'\n' for x in calls]
    replies = require([cli,'session'],cwd=folder,input=''.join(lines).encode()).decode().splitlines(True)
    decoded = list(map(json.loads,replies))
    if [x['code'] for x in decoded] != ['accepted']*4+['snapshot'] or len(decoded[-1]['events'])!=3:
        raise ValueError('Missing task history or receipt')
    if [row[2] for row in decoded[-1]['events']] != ['create','claim','complete'] or any(
            evidence not in decoded[-1]['events'][-1][-1] for evidence in calls[3][-2:]):
        raise ValueError('The completion lost the check or its observed result')
    if not all(x.get('next') for x in decoded[:4]):
        raise ValueError('Coaching missing from successful writes')
    if len(list(folder.iterdir())) != 1:
        raise ValueError('Expected one project file')
    return {'binary_bytes':cli.stat().st_size,'log_bytes':(folder/'project.jsonl').stat().st_size},lines+replies

def first_use(cli):
    passed, observation = probe('first_use', cli)
    if not passed:
        raise ValueError('Plomado H015/H068 first use blocked. '+observation)
    return observation

def first_use_losses(old,new):
    def failures(cli):
        passed, text = probe('first_use',cli)
        return set() if passed else set(text.removeprefix('FAIL ').split(' | '))
    before, after = failures(old), failures(new)
    if after-before:
        raise ValueError('New first-use failures: '+' | '.join(sorted(after-before)))
    return f'First-use failures {len(before)} to {len(after)}. '

def compare(old,new):
    first = first_use_losses(old,new)
    if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
        raise ValueError('Run with Python assertions enabled')
    require([sys.executable,ROOT/"tests/features.py",old,new],cwd=ROOT)
    for suite in SUITES:
        require([sys.executable,ROOT/'tests'/f'{suite}.py',new],cwd=ROOT)
    require([sys.executable,ROOT/'examples/parallel.py','50'],cwd=ROOT,env=dict(os.environ,RATTLETASSK=str(new)))
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        meter = work/'meter'
        require(['cc','-O2',ROOT/'bench/meter.c','-o',meter])
        (work/'project.jsonl').write_bytes(FIXTURE.read_bytes())
        cli = [old,new]
        costs_by_tool = [costs(tool,work/str(i)) for i,tool in enumerate(cli)]
        metrics = [x[0] for x in costs_by_tool]
        js = """const e=require('js-tiktoken').getEncoding('o200k_base');
        const lines=JSON.parse(require('fs').readFileSync(0,'utf8'));
        console.log(JSON.stringify(lines.map(a=>a.reduce((n,s)=>n+e.encode(s,[],[]).length,0))));"""
        tokens=json.loads(require(['node','-e',js],input=json.dumps([x[1] for x in costs_by_tool]).encode()))
        samples = [[],[]]
        for tool in cli:
            sample(tool,meter,work)
        for n in range(9):
            for i in ([0,1] if n%2==0 else [1,0]):
                samples[i].append(sample(cli[i],meter,work))
        for i,m in enumerate(metrics):
            m['tokens']=tokens[i]
            for key,series in zip(('wall_ms','cpu_ms','rss_kib'),zip(*samples[i])):
                m[key]=round(statistics.median(series),4)
        if digest(work/'project.jsonl')!=digest(FIXTURE):
            raise ValueError('Read changed the benchmark project')
    problems=violations(*metrics)
    print(json.dumps(dict(before=metrics[0],after=metrics[1],samples=samples,blocked=problems)),file=sys.stderr)
    summary=', '.join(f'{k} {metrics[0][k]} to {metrics[1][k]}' for k in BUDGETS)
    if problems:
        raise ValueError('Material regression. '+'; '.join(problems)+'. '+summary)
    return first+summary
