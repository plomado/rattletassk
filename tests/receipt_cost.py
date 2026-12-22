"""Replay actual matched writes. Count each request and reply, including negotiation."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

from features import FIXTURE, available, exchange, same

def writes(folder,name):
    packet=json.loads((folder/(name+'.json')).read_text())
    rows=[x for x in packet['calls'] if x['op'] not in ('list','detail')]
    same('writes',974,len(rows))
    return rows

def replay(exe,calls,mode):
    requests=[]
    expected=[]
    for i,c in enumerate(calls):
        a=shlex.split(c['command'])
        same('operation',c['op'],a[7])
        args=['write',a[2],f'H{i}' if i else 'root',a[6],a[7],*a[8:]]
        if c['op'] in ('claim','update','complete'):
            args[5]=f"T{c['n']}"
        requests.append(args)
        expected.append(json.loads(c['out']))
    with tempfile.TemporaryDirectory() as d:
        rows,commands,replies=exchange(exe,d,requests,mode)
        path=Path(d)/'project.jsonl'
        same('one file',[path],list(Path(d).iterdir()))
        actual=list(map(json.loads,path.read_bytes().splitlines()))
        same('accepted event count',len(calls),len(actual))
        labels={}
        for i,(c,r,a,b) in enumerate(zip(calls,rows,expected,actual),1):
            same('acceptance','accepted',r['code'])
            same('head',f'H{i}',r['head'])
            same('task',f"T{c['n']}" if c['n'] else '',r['task'])
            if b['event']=='create':
                labels[b['task']]=r['task']
            same('stored task',r['task'],labels[b['task']] if b['task'] else '')
            for k in ('seq','event','by','request','text'):
                same(f'event {i} {k}',a[k],b[k])
        same('task count',317,len(labels))
        sp.run([exe,'verify'],cwd=d,stdout=sp.DEVNULL,check=True,timeout=20)
        return rows,[commands,replies,commands[:1]+replies[:1] if mode else []]

def measure(exe,folder):
    fixture=hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    same('fixture',fixture,json.loads((folder/'source.json').read_text())['hash'])
    rt,bl=[writes(folder,name) for name in ['rattletassk','backlog']]
    same('paired operations',[(c['op'],c['n']) for c in rt],[(c['op'],c['n']) for c in bl])
    streams={'backlog':[[c['command'] for c in bl],[v for c in bl for v in (c['out'],c['err'])],[]]}
    default,streams['inline']=replay(exe,rt,None)
    for mode in available(exe):
        rows,streams[mode]=replay(exe,rt,mode)
        for i,(a,b) in enumerate(zip(default,rows),1):
            same(f'{mode} expanded receipt {i}',a,b)
    js="""const e=require('js-tiktoken').getEncoding('o200k_base')
    const data=JSON.parse(require('fs').readFileSync(0,'utf8'))
    for(const [name,lines] of Object.entries(data)){
      const [command,reply,setup]=lines.map(a=>a.reduce((n,s)=>n+e.encode(s,[],[]).length,0))
      data[name]={command,reply,total:command+reply,setup}
    }
    console.log(JSON.stringify(data))"""
    result=json.loads(sp.check_output(['node','-e',js],input=json.dumps(streams).encode(),timeout=30))
    return dict(encoding='o200k_base',fixture=fixture,binary=hashlib.sha256(exe.read_bytes()).hexdigest(),
                writes=len(rt),tokens=result)

def probe(mode):
    report=measure(Path(sys.argv[1]).resolve(),Path(os.environ['AFTERLIGHT_CAPTURE']))
    costs=report['tokens']
    actual=costs.get(mode,costs.get('rows',costs['inline']))['total']
    target=109000 if mode=='rows' else min(81803,costs['backlog']['total'])
    ok=mode in costs and actual<target
    print('PASS' if ok else 'FAIL',f'974 matched writes including setup: {actual} tokens, target below {target}, Backlog.md {costs["backlog"]["total"]}. Full prose and expanded receipts checked.')
    sys.exit(0 if ok else 1)

if __name__=='__main__':
    print(json.dumps(measure(Path(sys.argv[1]).resolve(),Path(sys.argv[2])),indent=2))
