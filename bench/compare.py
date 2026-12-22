"""Replay a shared task lifecycle in fresh directories. Linux, Python 3.10+."""
from pathlib import Path
import argparse, hashlib, json, os, platform, statistics, subprocess, tempfile, time, sys
HERE=Path(__file__).resolve().parent
def digest(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    tasks={}
    for line in path.read_bytes().splitlines():
        e=json.loads(line)
        t=e['task']
        op=e['event']
        if not t: continue
        if op=='create':
            brief,ac=e['text'].split('\nAcceptance: ',1)
            title,desc=brief.split('\n',1)
            tasks[t]=dict(title=title,desc=desc.strip(),ac=ac,notes=[],owner='',done='')
        elif op=='claim':
            tasks[t]['owner']=e['by']
        elif op=='update':
            tasks[t]['notes'].append(e['text'])
        elif op=='complete':
            tasks[t]['done']=e['text']
        elif op=='reopen':
            tasks[t]['done']=''
            tasks[t]['notes'].append(e['text'])
    return list(tasks.values())

def inventory(d):
    return {str(q.relative_to(d)): (q.stat().st_size,digest(q.read_bytes())) for q in d.rglob('*') if q.is_file()}

def trial(name,binary,meter,tasks,folder,trial_number,observe=None):
    rt=name=='rattletassk'
    records=[]
    files={}
    head='root'
    def run(op,*args):
        nonlocal files,head
        r=subprocess.run([meter,binary,*args],cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
        err,_,report=r.stderr.rpartition(b'\nMETER ')
        if r.returncode: raise RuntimeError((op,args[:6],err[:1000],r.stdout[:1000]))
        wall,user,system,rss=map(float,report.split())
        if observe is not None:
            observe(op,args,r.stdout,err)
        new=inventory(folder)
        created=len(new.keys()-files.keys())
        modified=sum(new[k]!=files[k] for k in files.keys()&new.keys())
        deleted=len(files.keys()-new.keys())
        records.append(dict(op=op,wall=wall,user=user,system=system,rss_kib=int(rss),
                            created=created,modified=modified,deleted=deleted,stdout=len(r.stdout),stderr=len(err)))
        files=new
        return r.stdout
    def write(op,actor,*args):
        nonlocal head
        event=json.loads(run(op,'--agent',actor,'--at',head,'--request',f'run.{len(records)}',op,*args))
        head=event['id']
        return event['task']
    if rt: write('init','lead','Afterlight')
    else: run('init','init','Afterlight','--no-git','--defaults','--no-agent-instructions')
    keys=[]
    for i,t in enumerate(tasks,1):
        if rt:
            k=write('create','lead',t['title']+'\n'+t['desc'],t['ac'])
        else:
            k=f'TASK-{i}'
            out=run('create','task','create',t['title'],'-d',t['desc'],'--ac',t['ac'])
            if k.encode() not in out: raise ValueError(out[:300])
        keys.append(k)
    for i,(k,t) in enumerate(zip(keys,tasks),1):
        actor=t['owner']
        if not actor: continue
        if rt: write('claim',actor,k)
        else: run('claim','task','edit',k,'-s','In Progress','-a','@'+actor)
        if t['notes']:
            note='\n\n'.join(t['notes'])
            if rt: write('update',actor,k,note)
            else: run('update','task','edit',k,'--append-notes',note)
        if t['done']:
            if rt: write('complete',actor,k,*t['done'].split('\nObserved: ',1))
            else: run('complete','task','edit',k,'--check-ac','1','-s','Done','--final-summary',t['done'])
        if i%25==0: run('list',*(['list','--json'] if rt else ['task','list','--json']))
        if i%50==0: run('detail',*(['history',k] if rt else ['task','view',k,'--json']))
    end=json.loads(run('list',*(['list','--json'] if rt else ['task','list','--json'])))
    state={(x['task'] if rt else x['id']):x for x in end['tasks']}
    if len(state)!=len(tasks): raise ValueError('Task count')
    for k,t in zip(keys,tasks):
        x=state[k]
        status=('done' if t['done'] else 'claimed' if t['owner'] else 'open')
        actual=x['status'] if rt else {'To Do':'open','Done':'done','In Progress':'claimed'}[x['status']]
        if actual!=status or x['title'].splitlines()[0]!=t['title']: raise ValueError((x,t))
        if not rt and x['acceptanceCriteriaCompleted']!=int(bool(t['done'])): raise ValueError(x)
    # Evidence must still exist. Compare semantic content after normalizing line breaks.
    corpus=' '.join((' '.join(q.read_text().split())) for q in folder.rglob('*.md' if not rt else '*.jsonl'))
    if rt: corpus=' '.join(' '.join(json.loads(l)['text'].split()) for l in (folder/'project.jsonl').read_bytes().splitlines())
    for t in tasks:
        for part in [t['desc'],t['ac'],*t['notes'],t['done']]:
            if ' '.join(part.split()) not in corpus: raise ValueError(('Missing content',part[:90]))
    # Never credit a run for evidence copied to the wrong task.
    by_task={k:[] for k in keys}
    if rt:
        for entry in (folder/'project.jsonl').read_bytes().splitlines():
            ev=json.loads(entry)
            if ev['task']:
                by_task[ev['task']].append(ev['text'])
    else:
        for path in (folder/'backlog/tasks').glob('*.md'):
            by_task[path.name.split(' - ')[0].upper()].append(path.read_text())
    for key,t in zip(keys,tasks):
        payload=' '.join(' '.join(by_task[key]).split())
        for part in [t['desc'],t['ac'],*t['notes'],t['done']]:
            if ' '.join(part.split()) not in payload:
                raise ValueError(('Wrong task evidence',key,part[:90]))
    totals={k:sum(r[k] for r in records) for k in ['created','modified','deleted','wall','user','system','stdout','stderr']}
    return dict(tool=name,trial=trial_number,tasks=len(tasks),commands=len(records),files=len(files),
                size=sum(v[0] for v in files.values()),peak_kib=max(r['rss_kib'] for r in records),
                cpu=totals['user']+totals['system'],**totals,operations=records)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('rattletassk',type=Path)
    ap.add_argument('backlog',type=Path)
    ap.add_argument('--log',type=Path,default=HERE.parent/'examples/afterlight/project.jsonl')
    ap.add_argument('--runs',type=int,default=3)
    ap.add_argument('--limit',type=int)
    ap.add_argument('--preflight',action='store_true',help='First verify a full untimed pair on disposable copies')
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    binaries={'rattletassk':a.rattletassk.resolve(),'backlog':a.backlog.resolve()}
    tasks=load(a.log)[:a.limit]
    if not tasks or a.runs<1: raise ValueError('No trials')
    a.out.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as td:
        meter=Path(td)/'meter'
        subprocess.run(['cc','-O2',HERE/'meter.c','-o',meter],check=True)
        info={'platform':platform.platform(),'python':platform.python_version(),'log':digest(a.log.read_bytes()),
              'binaries':{k:[subprocess.check_output([p,'--version'],text=True).strip(),p.stat().st_size,digest(p.read_bytes())] for k,p in binaries.items()}}
        (a.out/'environment.json').write_text(json.dumps(info,indent=2)+'\n')
        if a.preflight:
            for tool,binary in binaries.items():
                with tempfile.TemporaryDirectory(dir=td) as d:
                    trial(tool,binary,meter,tasks,Path(d),0)
            info.update(preflight=True,runs=a.runs,tasks=len(tasks),cpu_affinity=sorted(os.sched_getaffinity(0)),
                        driver=digest(Path(__file__).read_bytes()),meter=digest((HERE/'meter.c').read_bytes()))
            (a.out/'environment.json').write_text(json.dumps(info,indent=2)+'\n')
            print('Verified both complete workloads before recording samples.',flush=True)
        for i in range(a.runs):
            for tool in list(binaries)[::(-1 if i%2 else 1)]:
                with tempfile.TemporaryDirectory(dir=td) as d:
                    result=trial(tool,binaries[tool],meter,tasks,Path(d),i+1)
                    ops=result.pop('operations')
                    (a.out/f'{tool}-{i+1}.json').write_text(json.dumps(result,indent=2)+'\n')
                    (a.out/f'{tool}-{i+1}.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in ops))
                    print(result,flush=True)
