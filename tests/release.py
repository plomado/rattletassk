"""A stale or repeated release plan must never create duplicate tasks."""
from pathlib import Path
import json
import shutil
import os
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
cli = Path(sys.argv[1]).resolve()
env = dict(os.environ, RATTLETASSK=str(cli))
def check(*args,ok=True):
    p=sp.run([sys.executable,fixture/'tools/release.py',*args],cwd=d,env=env,capture_output=True)
    assert (p.returncode==0)==ok, (args,p.stdout,p.stderr)
    return p.stdout
with tempfile.TemporaryDirectory() as d:
    # Isolate release-plan behavior from outstanding product failures. Exercise
    # both probe outcomes here. Packaging also runs the real probes on both builds.
    fixture=Path(d)/'source'
    shutil.copytree(root/'tools',fixture/'tools',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(root/'what-people-hate-about-software.md',fixture)
    (fixture/'tests/probes').mkdir(parents=True)
    shutil.copy(root/'tests/probes/release_plan.py',fixture/'tests/probes')
    probe=fixture/'tests/probes/first_use.py'
    version=sp.check_output([cli,'--version'],text=True).strip().split()[-1]
    (fixture/'VERSION').write_text(version)
    # Negative control from review. Bare and agent help look fine. --by still writes.
    wrapper=fixture/'bad-help'
    wrapper.write_text(f"""#!/usr/bin/env python3
import os,sys
args=sys.argv[1:]
if args[-1:] == ['--help']:
    if args == ['--by','pat','create','--help']:
        open('unwanted','w').close()
    print('Usage: rattletassk '+args[-2]+' ARG')
else:
    os.execv({str(cli)!r},[{str(cli)!r},*args])
""")
    wrapper.chmod(0o700)
    bad=sp.run([sys.executable,root/'tests/probes/first_use.py',wrapper],
               capture_output=True,text=True,timeout=40)
    assert bad.returncode==1 and 'existing --by pat create help wrote to disk' in bad.stdout,bad
    path=Path(d)/'project.jsonl'
    first=json.loads(sp.check_output([cli,'init','Disposable release rehearsal'],cwd=d))
    args=['plan',version,'--agent','owner','--at']
    check(*args,'root',ok=False)
    check(*args,first['id'])
    log=path.read_bytes()
    events=list(map(json.loads,log.splitlines()))
    assert len(events)==6 and len({e['task'] for e in events[1:]})==5
    check(*args,first['id'],ok=False)
    check(*args,events[-1]['id'])
    check('ready',version,ok=False)
    check('plan','v0.3.0',ok=False)
    assert log==path.read_bytes()
    for item in events[1:5]:
        for action in (['claim',item['task']],['complete',item['task'],'Disposable rehearsal only']):
            sp.check_call([cli,'--by','owner',*action],cwd=d,stdout=sp.DEVNULL)
    status=check('status',version)
    assert status.count(b'done')==4 and b'publish   open' in status
    probe.write_text("print('FAIL help wrote to disk')\nraise SystemExit(1)\n")
    check('ready',version,ok=False)
    probe.write_text("print('PASS synthetic first use')\n")
    assert b'PASS synthetic first use' in check('ready',version)
    sp.run([sys.executable,fixture/'tests/probes/release_plan.py',cli],check=True,timeout=90)
    sp.check_call([cli,'reopen',events[2]['task'],'Recheck after a new binary'],cwd=d,stdout=sp.DEVNULL)
    check('ready',version,ok=False)
    print('PASS stale plan, repeat, prerequisites, independent publication and reopen')


sp.run([sys.executable,root/'tests/probes/unreviewed.py',cli],check=True,timeout=60)
