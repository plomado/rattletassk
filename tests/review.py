"""Exercise the real CLI and gate on local Git commits, with deterministic reviewer doubles."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
cli=Path(sys.argv[1]).resolve()
env=dict(os.environ,RATTLETASSK=str(cli),PYTHONDONTWRITEBYTECODE='1')
for key in list(env):
    if key.startswith('GIT_'):
        del env[key]
roles=['correctness','trust','diff','tests','user']
def run(*args,ok=True,data=''):
    p=sp.run(args,cwd=d,env=env,input=data,text=True,capture_output=True,timeout=20)
    assert (p.returncode==0)==ok and 'Traceback' not in p.stderr,(args,p.stderr,p.stdout[:180])
    return p.stdout.strip()
def head():
    return json.loads(log.read_bytes().splitlines()[-1])['id']
def call(action,*args,agent='builder',at=None,ok=True,data=''):
    before=log.read_bytes()
    result=run(sys.executable,'tools/improve.py',action,'case','--agent',agent,'--at',at or head(),
               '--baseline',cli,'--probe','sample',*args,ok=ok,data=data)
    if not ok:
        assert log.read_bytes()==before
    return result
def commit(message):
    run('git','add','VERSION')
    run('git','commit','-qm',message)
    return run('git','rev-parse','HEAD')
def vote(role,verdict='pass',who=None,ok=True,at=None,wrong=False,defect=None):
    who=who or 'audit.'+role
    packet=json.loads(call('packet','--role',role,agent=who))
    if role!='design':
        assert 'VERSION' in packet['diff'] and packet['commits']
    report=dict(target='x' if wrong else packet['target'],role=role,verdict=verdict,
                evidence=f'{role} checked the recovery path after an interrupted writer.',
                challenge=f'{role} tried an expired cursor after a second agent claimed the task.',
                observation=f'{role} compared the history before and after reopening the file.')
    if role in ('design','user'):
        assert 'H100' in packet['rules'] and packet['scope']['pain']=='H001'
        expected={'H001','H100'} if role=='design' else {'H001','H100','H043','H064'}
        assert set(packet['report']['checks'])==expected
        if verdict=='pass':
            report['checks']=checks={
                'H001':dict(test='Claim with the old head after a decision.',observation='The stale write left both histories intact.',verdict='pass'),
                'H100':dict(test='Resume with a second worker on a copy.',observation='Pat found the decision before claiming.',verdict='pass')}
            if role=='user':
                assert packet['report']['checks']['H043']['test']=='Rehearsed the proposed failure for H043'
                assert packet['report']['checks']['H064']['test']=='Move the project to another disk and compare all records.'
                for key,case in packet['report']['checks'].items():
                    checks.setdefault(key,dict(observation='The copied file retained the evidence for '+key,verdict='pass'))
                    checks[key]['test']=case['test']
            if defect=='substitute': checks['H100']['test']='Read just the title and ignore the late decision.'
            if defect=='omitted': del checks['H043']
            if defect=='missing': del checks['H100']
            if defect=='failed': checks['H100']['verdict']='fail'
            if defect=='unknown': checks['H101']=checks.pop('H100')
            if defect=='generic': checks['H100']=checks['H001']
            if defect=='empty': checks['H001']['observation']=''
            if defect=='absent': del report['checks']
            if defect=='reused': checks['H100']['observation']='The baseline demonstrated the risk for H100'
            if role=='user' and not defect: checks['H001']['observation']+='\u2028Verified after restart.'
    data=json.dumps(report)
    if defect=='duplicate':
        data=data.replace('"verdict": "pass"}', '"verdict": "fail", "verdict": "pass"}')
    return call('review','--role',role,agent=who,ok=ok,at=at,data=data)

with tempfile.TemporaryDirectory() as folder:
    d=Path(folder)
    log=d/'project.jsonl'
    shutil.copytree(root/'tools',d/'tools',ignore=shutil.ignore_patterns('__pycache__'))
    (d/'tests/probes').mkdir(parents=True)
    (d/'tests/probes/sample.py').write_text("""from pathlib import Path
changed=Path('VERSION').read_text()!='old'
print('PASS changed fixture' if changed else 'FAIL unchanged fixture')
raise SystemExit(0 if changed else 1)
""")
    # Isolate resource sampling only. Production guard.compare runs separately.
    with (d/'tools/guard.py').open('a') as f:
        f.write("\ndef compare(*args): return 'disposable timing stub'\n")
    run('git','init','-q')
    run('git','config','user.email','fixture@example.org')
    run('git','config','user.name','Fixture')
    (d/'VERSION').write_text('old')
    shutil.copy(root/'what-people-hate-about-software.md',d)
    run('git','add','tools','tests','what-people-hate-about-software.md')
    base=commit('baseline')
    run(cli,'init','Local review exercise')
    research=('--title','Retain a claim across a restart','--source','https://example.org/design',
         '--finding','The current recovery drops a live claim.','--alternative','A file per task destroys chronology.',
         '--goal','Stale writes fail without losing the current claim.','--rollback','Switch to the retained reader on a copy.')
    risk=('--risk','H100','The next reader may hit the same missing recovery instruction.\u2028')
    for bad in [(),('--pain','P01','--pain','H001',*risk),('--pain','H001','--pain','H001',*risk),('--pain','H001'),('--pain','P00',*risk),('--pain','H100',*risk),
                ('--pain','H001',*risk,*risk),('--pain','H001','--risk','H100','ok')]:
        call('research',*research,*bad,ok=False)
    call('research',*research,'--pain','H001',*risk)
    call('start',ok=False)
    vote('design',defect='missing',ok=False)
    vote('design',who='builder',ok=False)
    vote('design',wrong=True,ok=False)
    vote('design','block')
    call('start',ok=False)
    answer=('answer','--issue','3','--disposition','fixed','--change','Revised design preserves the cursor after reopening.')
    call(*answer,'--pain','P01','--risk','H043','Another writer could erase the restored work.',ok=False)
    call(*answer,'--risk','H100','Replace the prior case with an easier one.',ok=False)
    call(*answer,'--risk','H043','Another writer could overwrite the recovered claim.')
    call('start',ok=False)
    with tempfile.TemporaryDirectory() as adapters:
        runner=Path(adapters)/'reviewer'
        runner.write_text('''#!/usr/bin/env python3
import json,sys
p=json.load(sys.stdin)
for k,item in p['report']['checks'].items():
    item.update(test='Rehearsed the proposed failure for '+k,observation='The baseline demonstrated the risk for '+k)
print(json.dumps(dict(p['report'],verdict='pass',challenge='Simulated a cursor handoff in a separate checkout.',
                      observation='The revised design anticipates an intervening writer.',
                      evidence='Compared the new design to the first blocked example.')))
''')
        runner.chmod(0o700)
        call('review','--role','design','--runner','/bin/false',agent='peer',ok=False)
        call('review','--role','design','--runner',str(runner),agent='peer')
    call('start')
    (d/'VERSION').write_text('new')
    change=['--change','Preserve an exact cursor after restarting the client.']
    call('check',*change,ok=False)
    first=commit('repair restart')
    call('check',*change)
    call('finish','--revision',first,ok=False)
    call('review','--role','tests',agent='qa',data='{}',ok=False)
    old=head()
    vote('correctness')
    vote('trust',at=old,ok=False)
    vote('trust',who='audit.correctness',ok=False)
    vote('tests','block')
    issue=str(json.loads(log.read_bytes().splitlines()[-1])['seq'])
    call('check',*change,ok=False)
    call('answer','--issue',issue,'--disposition','dispute','--change','The test covers a different reachable case in this version.')
    vote('tests','block')
    issue=str(json.loads(log.read_bytes().splitlines()[-1])['seq'])
    call('answer','--issue',issue,'--disposition','fixed','--change','Added the missing check for the error path and verified the failure.',
         '--risk','H064','Move the project to another disk and compare all records.')
    call('check',*change,ok=False)
    (d/'VERSION').write_text('repaired')
    final=commit('test the error path')
    call('check',*change)
    for defect in ('missing','failed','unknown','generic','empty','absent','duplicate','reused','substitute','omitted'):
        vote('user',defect=defect,ok=False)
    vote('user',who='peer',ok=False)
    for role in roles[1:]:
        vote(role)
    call('finish','--revision',final,ok=False)
    vote('correctness')
    call('finish','--revision',first,ok=False)
    (d/'VERSION').write_text('dirty')
    call('finish','--revision',final,ok=False)
    (d/'VERSION').write_text('repaired')
    call('finish','--revision',final)
    assert 'case done' in run(sys.executable,'tools/improve.py','gate')
    # The receipt must remain readable after the policy grows. An unfinished
    # review needs the new rules. A later edition cannot validate a forged pass.
    sys.path.insert(0,str(root/'tools'))
    import improve, frustrations
    events=list(map(json.loads,log.read_bytes().splitlines()))
    # Convert synthetic review data only, never a real project or receipt.
    legacy=json.dumps(events).replace(frustrations.CURRENT,frustrations.LEGACY)
    for new,previous in [('H001','P09'),('H100','P17'),('H043','P10'),('H064','P12')]:
        legacy=legacy.replace(new,previous)
    prior=json.loads(legacy)
    assert improve.phase(prior[1:])[0]=='done'
    assert improve.phase(prior[1:-1])[0]=='unverified'
    assert improve.phase(json.loads(legacy.replace('P17','H100'))[1:])[0]=='unverified'
    old=frustrations.CURRENT
    frustrations.CURRENT='f'*64
    frustrations.EDITIONS[frustrations.CURRENT]=101
    assert improve.phase(events[1:])[0]=='done'
    assert improve.phase(events[1:-1])[0]=='unverified'
    frustrations.CURRENT=old
    user=next(e for e in reversed(events) if 'user review pass' in e['text'])
    user['text']=user['text'].replace('"H100"', '"H101"')
    assert improve.blockers(events)==['case']
    checklist=d/'what-people-hate-about-software.md'
    checklist.write_text(checklist.read_text().replace('H100','H101'))
    run(sys.executable,'tools/improve.py','gate',ok=False)
    checklist.unlink()
    run(sys.executable,'tools/improve.py','gate',ok=False)
    shutil.copy(root/checklist.name,d)
    assert set(p.name for p in d.iterdir())=={checklist.name,'.git','tools','tests','VERSION','project.jsonl'}
print('PASS independent design, five reviewers, stale votes, disputes, recheck, dirty tree and final gate')
