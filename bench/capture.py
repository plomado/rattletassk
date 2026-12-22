"""Capture the same 993 CLI turns as compare.py. Scratch data stays out of the report."""
import argparse
import json
import shlex
import subprocess as sp
import tempfile
from pathlib import Path

from compare import HERE, digest, load, trial


def capture(tool, binary, tasks, meter, work, path, events):
    rt = tool == 'rattletassk'
    label = 'rattletassk' if rt else 'backlog'
    seen = 0
    current = 0
    ids = {}
    calls = []
    def observe(op,args,stdout,stderr):
        nonlocal seen,current
        if op == 'create':
            seen += 1
            current = seen
            task = json.loads(stdout)['task'] if rt else f'TASK-{seen}'
            ids[task] = seen
        elif op in ('claim','update','complete','detail'):
            current = ids[args[-1] if op=='detail' and rt else args[args.index(op)+1] if rt else args[2]]
        else:
            current = 0
        calls.append(dict(op=op,n=current,command=shlex.join([label,*args]),out=stdout.decode(),err=stderr.decode()))
    result = trial(tool,binary,meter,tasks,work,1,observe=observe)
    def run(*args):
        return sp.check_output([binary,*args],cwd=work,timeout=30).decode()
    def getfile(p):
        return p.read_text()
    opens = [k for k,i in ids.items() if not tasks[i-1]['done']]
    assert len(opens)==3 and len(calls)==993
    packet = dict(calls=calls,ids=ids,opens=opens,files=result['files'],bytes=result['size'])
    if rt:
        packet['raw']=[getfile(work/'project.jsonl')]
        packet['story']=run('story')
        packet['queue']=run('list')
        packet['filtered']='\n'.join(x for x in packet['queue'].splitlines() if x.split('\t')[0] in opens)+'\n'
        packet['open_files']=[run('history',k) for k in opens]
        packet['verified']=run('verify')
    else:
        md=sorted((work/'backlog/tasks').glob('*.md'))
        assert len(md)==len(tasks)
        files={p.name.split(' - ')[0].upper():getfile(p) for p in md}
        packet['raw']=[files[k] for k in ids]
        packet['open_files']=[files[k] for k in opens]
        packet['queue']=run('task','list','--max-count',str(len(tasks)),'--plain')
        packet['filtered']=run('task','list','--exclude-status','Done','--plain')
        packet['open_views']=[run('task','view',k,'--plain') for k in opens]
        assert all(key+' - ' in packet['queue'] for key in ids)
        # Add the full source's cross-task context only after measuring the paired replay.
        context='\n\n'.join(f"Event {e['seq']} · {e['by']} · {e['event']}\n{e['text']}" for e in events if not e['task'])
        run('doc','create','Afterlight project chronology','-c',context)
        docs=list((work/'backlog/docs').glob('*.md'))
        assert len(docs)==1
        packet['doc']=getfile(docs[0])
        assert context in packet['doc']
    # Verify that the compared text is really present on the corresponding task.
    if rt:
        by_task={k:[] for k in ids}
        for line in packet['raw'][0].splitlines():
            e=json.loads(line)
            if e['task']: by_task[e['task']].append(e['text'])
    for k,i in ids.items():
        t=tasks[i-1]
        raw='\n'.join(by_task[k]) if rt else files[k]
        for bit in [t['desc'], t['ac'], *t['notes'], t['done']]:
            if ' '.join(bit.split()) not in ' '.join(raw.split()):
                raise ValueError((tool,k,bit[:72]))
    (path/(tool+'.json')).write_text(json.dumps(packet,ensure_ascii=False))
    print(tool,len(calls),len(ids),packet['bytes'],flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('rt',type=Path)
    a.add_argument('backlog',type=Path)
    a.add_argument('out',type=Path)
    args=a.parse_args()
    args.out.mkdir(exist_ok=False)
    src=HERE.parent/'examples/afterlight/project.jsonl'
    tasks=load(src)
    data=src.read_bytes()
    events=[json.loads(x) for x in data.splitlines()]
    (args.out/'source.json').write_text(json.dumps(dict(
        raw=data.decode(),story=sp.check_output([args.rt.resolve(),'story'],cwd=src.parent).decode(),
        hash=digest(data),tasks=tasks,activetest=next(i+1 for i,t in enumerate(tasks)
        if t['title']=='Distinguish availability within a film')),ensure_ascii=False))
    with tempfile.TemporaryDirectory() as d:
        m=Path(d)/'meter'
        sp.run(['cc','-O2',HERE/'meter.c','-o',m],check=True)
        for name,exe in [('rattletassk',args.rt),('backlog',args.backlog)]:
            with tempfile.TemporaryDirectory(dir=d) as work:
                capture(name,exe.resolve(),tasks,m,Path(work),args.out,events)
