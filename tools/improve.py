"""Research, claim, measure and qualify improvements in the existing project log."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
from urllib.parse import urlsplit
import guard
import frustrations
import review

ROOT = guard.ROOT

def run(cli,*args):
    p = sp.run([cli,*args],text=True,capture_output=True,timeout=60)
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
    return fingerprint(['tools/frustrations.py',frustrations.FILE.name,'tools/guard.py','tools/improve.py','tools/review.py','tests/*.py','tests/probes/*.py',
                        'bench/meter.c','examples/parallel.py','examples/afterlight/project.jsonl'])

def state(events):
    tasks={}
    by_id={}
    for e in events:
        match=re.fullmatch(r'improve\.([a-z0-9_-]+)\.research',e['request'])
        if match and e['event']=='create':
            key=match[1]
            require(key not in tasks,'Duplicate improvement name')
            tasks[key]=[]
            by_id[e['task']]=key
        if e['task'] in by_id:
            tasks[by_id[e['task']]].append(e)
    return tasks

def phase(events):
    if not events:
        return 'research',None
    if events[-1]['id'] in review.LEGACY:
        return 'done',events[-1]['by']
    try:
        panel=review.Panel(events)
        return panel.phase(),panel.owner
    except (ValueError,KeyError,IndexError,TypeError):
        return 'unverified',None

def blockers(events):
    frustrations.rules()
    return [key for key,items in state(events).items()
            if phase(items)[0]!='done' and any(e['event']!='update' for e in items[1:])]

def require(ok,why):
    if not ok:
        raise SystemExit(why)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['status','research','start','check','finish','gate','packet','review','answer'])
    p.add_argument('name',nargs='?')
    for option in ['agent','at','title','source','finding','alternative','rollback','goal',
                   'probe','change','revision','role','runner','issue','disposition']:
        p.add_argument('--'+option)
    p.add_argument('--baseline',type=Path)
    p.add_argument('--pain',action='append',default=[])
    p.add_argument('--risk',nargs=2,action='append',default=[],metavar=('ID','REASON'))
    a=p.parse_args()
    # Keep ./name distinct from a PATH lookup. Pin the CLI for child checks too.
    requested=os.environ.get('RATTLETASSK',str(ROOT/'bin/rattletassk'))
    found=shutil.which(requested)
    if not found:
        raise SystemExit(f'Cannot run {requested!r}. Set RATTLETASSK to the verified executable path.')
    cli=Path(found).resolve(strict=True)
    os.environ['RATTLETASSK']=str(cli)
    frustrations.rules()
    require(not a.pain or a.action=='research','Choose --pain during research only.')
    require(not a.risk or a.action in ('research','answer'),'Add risks during research or when answering a finding.')
    events=list(map(json.loads,run(cli,'read').rstrip('\n').split('\n')))
    head=events[-1]['id']
    tasks=state(events)
    if a.action in ('status','gate'):
        print('head',head)
        for key,items in tasks.items():
            step,owner=phase(items)
            print(key,step,owner or '-',items[0]['task'],items[0]['text'].splitlines()[0])
            if step not in ('done','unverified'):
                panel=review.Panel(items)
                if step in ('design','review','answer'):
                    print('   Missing',panel.missing(),'findings',panel.open)
                if panel.history:
                    print('   Reports',sum('role' in x for x in panel.history),
                          'blocks',sum(x.get('verdict')=='block' for x in panel.history),
                          'disputes',sum(x.get('disposition')=='dispute' for x in panel.history))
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
    require(a.action==todo or (a.action in ('packet','review') and todo in ('design','review','answer'))
            or (a.action=='check' and todo in ('review','finish')),f'Next step: {todo}')
    def append(stage,op,*args):
        key=prefix+stage+('' if stage=='research' else '.'+str(events[-1]['seq']))
        result=json.loads(run(cli,'--agent',a.agent,'--at',head,'--request',key,op,*args))
        print(json.dumps(dict(operation=stage,task=result['task'],head=result['id'])))
    def binding():
        require(a.baseline and a.baseline.is_file(),'Pass --baseline pointing to the retained executable')
        require(a.probe and re.fullmatch('[a-z0-9_]+',a.probe),'Supply the reviewed --probe name')
        require((ROOT/'tests/probes'/f'{a.probe}.py').is_file(),'Missing reproduction')
        return f'Probe {a.probe} | baseline {guard.digest(a.baseline)} | controls {controls()}'
    if a.action=='research':
        for field in ('title','source','finding','alternative','rollback','goal'):
            value=getattr(a,field)
            require(value and '\n' not in value and '\r' not in value and len(value.strip())>=12,f'Explain --{field} in one line')
        url=urlsplit(a.source)
        require(url.scheme=='https' and url.hostname and not url.username and not url.password,'Cite the primary source you consulted over HTTPS')
        require(len(a.pain)==1,'Choose exactly one --pain ID')
        scope=frustrations.proposal(a.pain[0],a.risk)
        stamp=binding()
        require(len({a.finding,a.alternative,a.rollback,a.goal})==4,'Give distinct findings, alternatives, rollback and acceptance criteria')
        passed,observed=guard.probe(a.probe,a.baseline.resolve())
        require(not passed,'Baseline already passes. Supply a failing reproduction before proposing work.')
        base=review.revision()
        detail=(f'{a.title}\nReview base {base}\n{scope}\nSource: {a.source}\nFinding: {a.finding}\nAlternative: {a.alternative}'
                f'\nRollback: {a.rollback}\nReproduction: {observed}\n{stamp}\nBefore {code()}')
        append('research','create',detail,a.goal)
        return
    task=steps[0]['task']
    original=steps[0]['text'].splitlines()
    panel=review.Panel(steps)
    if a.action in ('packet','review','answer'):
        if a.action=='answer':
            body=dict(issue=a.issue,disposition=a.disposition,reason=a.change)
            if a.risk:
                body['risks']=frustrations.risks_by_id(a.risk)
            panel.answer(a.agent,body,head)
            label=f'Finding {a.issue} {a.disposition}'
        else:
            packet=panel.packet(steps,a.role)
            if a.action=='packet':
                print(json.dumps(packet,ensure_ascii=False))
                return
            body=review.collect(packet,a.runner)
            panel.vote(a.agent,body,events[-1]['seq']+1)
            require(review.revision()==(panel.base if panel.design else panel.tip),'Reviewer changed source.')
            label=f"{a.role} review {body['verdict']}"
        append(a.action,'update',task,label+'\n'+json.dumps(body),
               'Inspect pending findings and missing roles with improve.py status. A response always needs independent verification.')
        return
    if a.action=='start':
        require(not panel.design or review.revision()==panel.base,'Design base changed.')
        require(a.agent not in panel.reviewers,'Reviewer cannot implement this proposal.')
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
    proof=f'Checked {current} | executable {guard.digest(cli)}'
    if a.action=='check':
        require(a.change and len(a.change.strip())>=20,'Describe the experiment and its limits with --change')
        tip=review.revision()
        review.patches(panel.base,tip)
        require(not panel.repair or panel.tip!=tip,'Commit the fix before rechecking.')
        try:
            passed,observed=guard.probe(a.probe,cli)
            if not passed:
                raise ValueError(observed)
            if 'Before '+current in original and guard.digest(cli)==guard.digest(a.baseline):
                raise ValueError('No changed implementation to evaluate')
            summary=guard.compare(a.baseline.resolve(),cli)
            if review.revision()!=tip or stamp!=binding() or current!=code() or not proof.endswith(guard.digest(cli)):
                raise ValueError('Inputs changed during evaluation')
        except (ValueError, OSError, sp.SubprocessError) as err:
            append('blocked','update',task,f'Blocked experiment. {a.change}\n{err}',
                   'Keep the prior implementation. Investigate the failure and rerun the same check before acceptance.')
            raise SystemExit(f'Blocked: {err}')
        append('pass','update',task,f'Revision {tip}\n{a.change}\n{observed}\n{summary}\n{proof}',
               'Collect all five independent assessments of this commit before finishing.')
    else:
        require(a.revision==panel.tip==review.revision(),'Use the reviewed Git revision and a clean worktree.')
        require(proof in panel.checked['text'].splitlines(),'Stale check. Run check again on the exact candidate.')
        require(a.revision and re.fullmatch('[0-9a-f]{40}',a.revision),'Supply --revision with the tested commit')
        append('finish','complete',task,f'Reviewed {a.revision} against the research and check at event {panel.checked["seq"]}.',
               f'{proof}. Reproduction, behavior suites and cost limits passed. See event {panel.checked["seq"]} for measurements.')

if __name__=='__main__':
    try:
        main()
    except (ValueError,OSError,sp.SubprocessError) as exc:
        raise SystemExit(str(exc))
