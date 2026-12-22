"""Replay a plausible self-approved improvement against the actual gate."""
from pathlib import Path
import os
import subprocess as sp
import sys
import tempfile

root=Path(__file__).resolve().parents[2]
cli=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
    def write(*args):
        sp.run([cli,*args],cwd=d,check=True,stdout=sp.DEVNULL,timeout=10)
    def gate():
        return sp.run([sys.executable,root/'tools/improve.py','gate'],cwd=d,
                      env=dict(os.environ,RATTLETASSK=str(cli)),capture_output=True,text=True,timeout=10)
    write('init','Release rehearsal with a missing second opinion')
    assert gate().returncode==0
    import json
    event=json.loads(sp.check_output([cli,'--by','author','--request','improve.repro.research',
                                     'create','Keep evidence during retries'],cwd=d))
    for stage,op,extra in [('start','claim',[]),('pass','update',['Tests passed.\nChecked local binary']),
                           ('finish','complete',['Reviewed my own result'])]:
        write('--by','author','--request','improve.repro.'+stage+'.2',op,event['task'],*extra)
    r=gate()
    if r.returncode==0:
        print('FAIL gate accepted author-only research, claim, pass and finish without review')
        sys.exit(1)
    assert 'Blocked improvements: repro' in r.stderr,r.stderr
    print('PASS self-approved completion blocked by the release gate')
