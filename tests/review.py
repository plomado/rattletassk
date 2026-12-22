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
def vote(role,verdict='pass',who=None,ok=True,at=None,wrong=False):
    who=who or 'audit.'+role
    packet=json.loads(call('packet','--role',role,agent=who))
    if role!='design':
        assert 'VERSION' in packet['diff'] and packet['commits']
    report=dict(target='x' if wrong else packet['target'],role=role,verdict=verdict,
                evidence=f'{role} checked the recovery path after an interrupted writer.',
                challenge=f'{role} tried an expired cursor after a second agent claimed the task.',
                observation=f'{role} compared the history before and after reopening the file.')
    return call('review','--role',role,agent=who,ok=ok,at=at,data=json.dumps(report))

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
    run('git','add','tools','tests')
    base=commit('baseline')
    run(cli,'init','Local review exercise')
    call('research','--title','Retain a claim across a restart','--source','https://example.org/design',
         '--finding','The current recovery drops a live claim.','--alternative','A file per task destroys chronology.',
         '--goal','Stale writes fail without losing the current claim.','--rollback','Switch to the retained reader on a copy.')
    call('start',ok=False)
    vote('design',who='builder',ok=False)
    vote('design',wrong=True,ok=False)
    vote('design','block')
    call('start',ok=False)
    call('answer','--issue','3','--disposition','fixed','--change','Revised design preserves the cursor after reopening.')
    call('start',ok=False)
    with tempfile.TemporaryDirectory() as adapters:
        runner=Path(adapters)/'reviewer'
        runner.write_text('''#!/usr/bin/env python3
import json,sys
p=json.load(sys.stdin)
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
    call('answer','--issue',issue,'--disposition','fixed','--change','Added the missing check for the error path and verified the failure.')
    call('check',*change,ok=False)
    (d/'VERSION').write_text('repaired')
    final=commit('test the error path')
    call('check',*change)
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
    assert set(p.name for p in d.iterdir())=={'.git','tools','tests','VERSION','project.jsonl'}
print('PASS independent design, five reviewers, stale votes, disputes, recheck, dirty tree and final gate')
