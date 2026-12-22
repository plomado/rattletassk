"""A stale or repeated release plan must never create duplicate tasks."""
from pathlib import Path
import json
import os
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
cli = Path(sys.argv[1]).resolve()
env = dict(os.environ, RATTLETASSK=str(cli))
def check(*args,ok=True):
    p=sp.run([sys.executable,root/'tools/release.py',*args],cwd=d,env=env,capture_output=True)
    assert (p.returncode==0)==ok, (args,p.stdout,p.stderr)
    return p.stdout
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'project.jsonl'
    first=json.loads(sp.check_output([cli,'init','Disposable release rehearsal'],cwd=d))
    version=(root/'VERSION').read_text().strip()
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
    if sp.check_output([cli,'--version'],text=True).strip()=='rattletassk '+version:
        check('ready',version)
    sp.check_call([cli,'reopen',events[2]['task'],'Recheck after a new binary'],cwd=d,stdout=sp.DEVNULL)
    check('ready',version,ok=False)
    print('PASS stale plan, repeat, prerequisites, independent publication and reopen')

# Keep the first accepted improvement under test in every subsequent release.
if sp.check_output([cli,'--version'],text=True).strip() == 'rattletassk '+(root/'VERSION').read_text().strip():
    sp.run([sys.executable,root/'tests/probes/release_plan.py',cli],check=True,timeout=90)

sp.run([sys.executable,root/'tests/probes/unreviewed.py',cli],check=True,timeout=60)
