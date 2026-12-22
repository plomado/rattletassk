"""Research, claim, measure and qualify improvements in the existing project log."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
from urllib.parse import urlsplit
import guard

ROOT = guard.ROOT
CLI = Path(os.environ.get('RATTLETASSK',ROOT/'bin/rattletassk')).resolve()

def run(*args):
    p = sp.run([CLI,*args],text=True,capture_output=True,timeout=60)
    if p.returncode:
        raise SystemExit(p.stderr.strip() or 'Inspect the log before retrying.')
    return p.stdout

def fingerprint(patterns):
    h=hashlib.sha256()
    for pattern in patterns:
        for p in sorted(ROOT.glob(pattern)):
            h.update(str(p.relative_to(ROOT)).encode()+b'\0'+guard.digest(p).encode())
    return h.hexdigest()

def code():
    return fingerprint(['src/*.rt','proofs/*','VERSION','build.sh','tools/release.py','tools/candidate.sh'])

def controls():
    return fingerprint(['tools/guard.py','tools/improve.py','tests/*.py','tests/probes/*.py',
                        'bench/meter.c','examples/parallel.py','examples/afterlight/project.jsonl'])

def state(events):
    tasks={}
    by_id={}
    for e in events:
        match=re.fullmatch(r'improve\.([a-z0-9_-]+)\.research',e['request'])
        if match and e['event']=='create':
            key=match[1]
            tasks[key]=[]
            by_id[e['task']]=key
        if e['task'] in by_id:
            tasks[by_id[e['task']]].append(e)
    return tasks

def phase(events):
    if not events:
        return 'research',None
    if len(events)==1:
        return 'start',None
    owner=None
    for e in events:
        if e['event']=='claim':
            owner=e['by']
        if e['event'] in ('release','reopen'):
            owner=None
    last=events[-1]
    prefix=events[0]['request'].removesuffix('research')
    if last['event']=='complete':
        verified = (len(events)>=4 and last['request'].startswith(prefix+'finish.')
                    and events[-2]['event']=='update' and events[-2]['request'].startswith(prefix+'pass.')
                    and events[-2]['by']==last['by'] and '\nChecked ' in events[-2]['text']
                    and any(e['request'].startswith(prefix+'start.') and e['event']=='claim'
                            and e['by']==last['by'] for e in events))
        return ('done' if verified else 'unverified'),owner
    if not owner:
        return 'start',None
    return ('finish' if last['request'].startswith(prefix+'pass.') else 'check'),owner

def blockers(events):
    return [key for key,items in state(events).items() if phase(items)[0]!='done' and len(items)>1]

def require(ok,why):
    if not ok:
        raise SystemExit(why)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['status','research','start','check','finish','gate'])
    p.add_argument('name',nargs='?')
    for option in ['agent','at','title','source','finding','alternative','rollback','goal',
                   'probe','change','revision']:
        p.add_argument('--'+option)
    p.add_argument('--baseline',type=Path)
    a=p.parse_args()
    events=list(map(json.loads,run('read').splitlines()))
    head=events[-1]['id']
    tasks=state(events)
    if a.action in ('status','gate'):
        print('head',head)
        for key,items in tasks.items():
            step,owner=phase(items)
            print(key,step,owner or '-',items[0]['task'],items[0]['text'].splitlines()[0])
            if step!='done':
                print('  ',items[-1]['text'] or 'Run the recorded reproduction and check the acceptance test.')
        if a.action=='gate':
            require(not blockers(events),'Blocked improvements: '+', '.join(blockers(events)))
        return
    require(a.name and re.fullmatch('[a-z0-9_-]{1,36}',a.name),'Use a stable improvement name')
    require(a.agent and a.at==head,'Supply --agent and the exact --at head you reviewed')
    prefix='improve.'+a.name+'.'
    steps=tasks.get(a.name,[])
    todo,owner=phase(steps)
    require(a.action==todo or (a.action=='check' and todo=='finish'),f'Next step: {todo}')
    def append(stage,op,*args):
        key=prefix+stage+('' if stage=='research' else '.'+str(events[-1]['seq']))
        result=json.loads(run('--agent',a.agent,'--at',head,'--request',key,op,*args))
        print(json.dumps(dict(operation=stage,task=result['task'],head=result['id'])))
    def binding():
        require(a.baseline and a.baseline.is_file(),'Pass --baseline pointing to the retained executable')
        require(a.probe and re.fullmatch('[a-z0-9_]+',a.probe),'Supply the reviewed --probe name')
        require((ROOT/'tests/probes'/f'{a.probe}.py').is_file(),'Missing reproduction')
        return f'Probe {a.probe} | baseline {guard.digest(a.baseline)} | controls {controls()}'
    if a.action=='research':
        for field in ('title','source','finding','alternative','rollback','goal'):
            value=getattr(a,field)
            require(value and '\n' not in value and len(value.strip())>=12,f'Explain --{field} in one line')
        url=urlsplit(a.source)
        require(url.scheme=='https' and url.hostname and not url.username and not url.password,'Cite the primary source you consulted over HTTPS')
        stamp=binding()
        require(len({a.finding,a.alternative,a.rollback,a.goal})==4,'Give distinct findings, alternatives, rollback and acceptance criteria')
        passed,observed=guard.probe(a.probe,a.baseline.resolve())
        require(not passed,'Baseline already passes. Supply a failing reproduction before proposing work.')
        detail=(f'{a.title}\nSource: {a.source}\nFinding: {a.finding}\nAlternative: {a.alternative}'
                f'\nRollback: {a.rollback}\nReproduction: {observed}\n{stamp}\nBefore {code()}')
        append('research','create',detail,a.goal)
        return
    task=steps[0]['task']
    original=steps[0]['text'].splitlines()
    if a.action=='start':
        require(binding() in original and 'Before '+code() in original,
                'Baseline, probe, controls or source changed. Research the new baseline before starting.')
        append('start','claim',task)
        return
    require(owner==a.agent,'Only the claiming agent can check or finish this change')
    require(next(e for e in reversed(steps) if e['event']=='claim')['request'].startswith(prefix+'start.'),
            'Missing guarded start')
    stamp=binding()
    require(stamp in original,'Baseline or test controls changed. Review before continuing.')
    current=code()
    proof=f'Checked {current} | executable {guard.digest(CLI)}'
    if a.action=='check':
        require(a.change and len(a.change.strip())>=20,'Describe the experiment and its limits with --change')
        try:
            passed,observed=guard.probe(a.probe,CLI)
            if not passed:
                raise ValueError(observed)
            if 'Before '+current in original and guard.digest(CLI)==guard.digest(a.baseline):
                raise ValueError('No changed implementation to evaluate')
            summary=guard.compare(a.baseline.resolve(),CLI)
            if stamp!=binding() or current!=code() or not proof.endswith(guard.digest(CLI)):
                raise ValueError('Inputs changed during evaluation')
        except (ValueError, OSError, sp.SubprocessError) as err:
            append('blocked','update',task,f'Blocked experiment. {a.change}\n{err}',
                   'Keep the prior implementation. Investigate the failure and rerun the same check before acceptance.')
            raise SystemExit(f'Blocked: {err}')
        append('pass','update',task,f'{a.change}\n{observed}\n{summary}\n{proof}',
               'Review the diff, commit the checked code separately and cite the tested commit when finishing.')
    else:
        require(proof in steps[-1]['text'].splitlines(),'Stale check. Run check again on the exact candidate.')
        require(a.revision and re.fullmatch('[0-9a-f]{40}',a.revision),'Supply --revision with the tested commit')
        append('finish','complete',task,f'Reviewed {a.revision} against the research and check at event {steps[-1]["seq"]}.',
               f'{proof}. Reproduction, behavior suites and cost limits passed. See event {steps[-1]["seq"]} for measurements.')

if __name__=='__main__':
    main()
