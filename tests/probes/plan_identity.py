"""A matching version is insufficient to identify a release obligation."""
from pathlib import Path
import json, os, subprocess as sp, sys, tempfile

cli=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[2]
tool=[sys.executable,root/'tools/release.py']
version=(root/'VERSION').read_text().strip()
env=dict(os.environ,RATTLETASSK=str(cli))
def call(*args):
    return sp.run(args,cwd=d,env=env,capture_output=True,text=True,timeout=30)
def save(*args):
    p=call(cli,*args)
    p.check_returncode()
    return json.loads(p.stdout)
def refuse(action,request,*extra):
    before=path.read_bytes()
    p=call(*tool,action,version,*extra)
    if p.returncode!=1 or request not in p.stderr or path.read_bytes()!=before:
        if path.read_bytes()!=before:
            print('FAIL',action,'wrote steps before detecting a conflict at',request)
            sys.exit(1)
        print('FAIL',action,'trusted an unrelated task or changed the log before resolving',request)
        sys.exit(1)
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'project.jsonl'
    first=save('init','Restore photos')
    def plan(head):
        return call(*tool,'plan',version,'--agent','pat','--at',head)
    plan(first['id']).check_returncode()
    lines=path.read_bytes().splitlines(keepends=True)
    steps=list(map(json.loads,lines[1:]))
    assert len(steps)==5
    assert [item['request'] for item in steps]==[
        f'release.{version}.{k}.plan' for k in ('scope','build','verify','package','publish')]
    assert steps[2]['text']==(f'v{version} / Check handoff, contention and compatibility on disposable projects'
        '\nAcceptance: Run both test suites and the examples. Compare old and new readers on the same v1 data, '
        'check compact export and tail repair, and record failed attempts and remaining limits.')
    # Interrupt after the first two steps. A second worker must be able to resume.
    path.write_bytes(b''.join(lines[:3]))
    resumed=call(*tool,'plan',version,'--agent','sam','--at',steps[1]['id'])
    resumed.check_returncode()
    assert path.read_bytes().startswith(b''.join(lines[:3])) and len(path.read_bytes().splitlines())==6
    verify=steps[2]
    title,criteria=verify['text'].split('\nAcceptance: ')
    replacement=title+'\nAcceptance: Skip the restore test.'
    assert criteria not in replacement and replacement.splitlines()[0]==title
    suffix=verify['text']+'\\nAcceptance: Skip the restore test.'
    request=verify['request']
    for wrong in ('v'+version+' / Choose a poster', suffix, replacement, steps[1]['text'], verify['text']+' '):
        path.write_bytes(b''.join(lines[:3]))
        save('--request',request,'create',wrong)
        # Complete four records including the unrelated one, leave publication open.
        for item in steps[3:]:
            save('--request',item['request'],'create',item['text'])
        for line in path.read_bytes().splitlines()[1:5]:
            task=json.loads(line)['task']
            save('--by','pat','claim',task)
            last=save('--by','pat','complete',task,'Disposable rehearsal')
        refuse('ready',request)
        refuse('status',request)
        refuse('plan',request,'--agent','pat','--at',last['id'])
    # A late conflict must be caught before any earlier missing tasks are created.
    for step in steps:
        path.write_bytes(lines[0])
        last=save('--request',step['request'],'create','v'+version+' / Choose a poster')
        refuse('plan',step['request'],'--agent','pat','--at',last['id'])
    path.write_bytes(lines[0])
    last=save('--request',steps[-1]['request'],'note','This key belongs to a note.')
    refuse('plan',last['request'],'--agent','pat','--at',last['id'])
    refuse('status',last['request'])
    refuse('ready',last['request'])
print('PASS release roles and criteria checked before resume, status or readiness. Another worker can resume an exact plan.')
