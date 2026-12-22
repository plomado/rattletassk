"""A complete-looking proposal currently gets through without considering collateral harm."""
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
cli = Path(sys.argv[1]).resolve()
env = {k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
env.update(RATTLETASSK=str(cli), PYTHONDONTWRITEBYTECODE='1')

with tempfile.TemporaryDirectory() as tmp:
    work = Path(tmp)
    def run(*args):
        return sp.check_output(args, cwd=work, env=env, text=True, timeout=20)
    shutil.copytree(root/'tools', work/'tools', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy(root/'what-people-hate-about-software.md', work)
    (work/'tests/probes').mkdir(parents=True)
    (work/'tests/probes/sample.py').write_text("print('FAIL delayed list')\nraise SystemExit(1)\n")
    run('git','init','-q')
    run('git','add','.')
    run('git','-c','user.name=Test','-c','user.email=test@example.org','commit','-qm','baseline')
    head = json.loads(run(cli,'init','Morning shift'))['id']
    before = (work/'project.jsonl').read_bytes()
    p = sp.run([sys.executable,'tools/improve.py','research','faster','--agent','builder',
                '--at',head,'--baseline',cli,'--probe','sample','--title','Make the open work list faster',
                '--source','https://example.org/test','--finding','Reading every decision takes time.',
                '--alternative','Show the decisions on demand only.',
                '--goal','Display open work in under a second.','--rollback','Restore the previous list command.'],
               cwd=work,env=env,capture_output=True,text=True,timeout=30)
    if not p.returncode:
        print('FAIL research accepted a faster list without identifying lost decisions as a risk')
        sys.exit(1)
    if '--pain' not in p.stderr or before != (work/'project.jsonl').read_bytes():
        raise SystemExit('Unexpected refusal or write. '+p.stderr)
    print('PASS research rejected missing user impact without appending an event')
