"""Exercise the research and regression gates in an isolated miniature checkout."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import guard
cli=Path(sys.argv[1]).resolve()
cost={k:10000 for k in guard.BUDGETS}
assert not guard.violations(cost,cost)
for key in guard.BUDGETS:
    assert guard.violations(cost,{**cost,key:13000})
    assert guard.violations(cost,{**cost,key:float('nan')})
    assert guard.violations(cost,{k:v for k,v in cost.items() if k!=key})

with tempfile.TemporaryDirectory() as d:
    work=Path(d)
    (work/'tools').mkdir()
    (work/'tests/probes').mkdir(parents=True)
    for f in ('improve.py','release.py','guard.py','review.py'):
        shutil.copy(root/'tools'/f,work/'tools')
    probe=work/'tests/probes/rehearsal.py'
    probe.write_text("print('FAIL a disposable reproduction')\nraise SystemExit(1)\n")
    def git(*args):
        sp.run(['git','-c','user.name=Test','-c','user.email=test@example.org',*args],cwd=d,check=True,
               env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')})
    git('init','-q')
    git('add','tools','tests')
    git('commit','-qm','baseline')
    def call(*args,ok=True,data=None):
        r=sp.run([sys.executable,work/'tools/improve.py',*args],cwd=d,text=True,capture_output=True,
                 env=dict(os.environ,RATTLETASSK=str(cli),PYTHONDONTWRITEBYTECODE='1'),timeout=20,input=data)
        assert (r.returncode==0)==ok and 'Traceback' not in r.stderr,(args,r.stdout,r.stderr)
        return r.stdout
    def write(action,*args,ok=True,at=None):
        return call(action,'sample','--agent','worker','--at',at or head(),'--baseline',str(cli),
                    '--probe','rehearsal',*args,ok=ok)
    def head():
        return json.loads((work/'project.jsonl').read_text().splitlines()[-1])['id']
    sp.check_output([cli,'init','Research rehearsal'],cwd=d)
    before=head()
    write('start',ok=False)
    write('research',ok=False)
    assert head()==before
    write('research','--title','Document the failed release rehearsal','--source','https://example.org/manual',
          '--finding','The fourth step allows the plan through.','--alternative','Blocking all releases prevents the happy path.',
          '--goal','Refuse incomplete plans and allow the repaired plan.','--rollback','Restore the previous check and suspend packaging.')
    write('start',ok=False)
    call('review','sample','--agent','peer','--at',head(),'--role','design',
         data=json.dumps(dict(target=head(),role='design',verdict='pass',
             challenge='Interrupted planning after the fourth insertion.',
             observation='Incomplete plan went through before the fix.',
             evidence='Checked all four remaining tasks on a clean log.')))
    researched=head()
    write('start',at=before,ok=False)
    (work/'VERSION').write_text('different')
    write('start',ok=False)
    (work/'VERSION').unlink()
    assert head()==researched
    write('start')
    call('gate',ok=False)
    (work/'VERSION').write_text('new')
    git('add','VERSION')
    git('commit','-qm','candidate')
    write('finish','--revision','a'*40,ok=False)
    write('check','--change','Exercise a case that still fails on purpose.',ok=False)
    assert 'Blocked experiment' in call('status')
    probe.write_text("print('PASS modified criteria')\n")
    last=head()
    write('check','--change','Unexpected alteration of the reproduction.',ok=False)
    assert head()==last
    task=json.loads((work/'project.jsonl').read_text().splitlines()[1])['task']
    sp.check_output([cli,'--by','worker','complete',task,'Attempt to bypass the checked completion'],cwd=d)
    call('gate',ok=False)
    assert 'unverified' in call('status')
print('PASS missing research, stale head, changed source, changed test, unverified completion and six cost limits')
