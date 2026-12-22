"""A plan that stopped before creating the publish task cannot be ready."""
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
cli = Path(sys.argv[1]).resolve()
version = (root/'VERSION').read_text().strip()
release = [sys.executable, root/'tools/release.py']
env = dict(os.environ, RATTLETASSK=str(cli))

def run(*args):
    return sp.check_output(args,cwd=work,env=env,text=True,timeout=30)

with tempfile.TemporaryDirectory() as work:
    if run(cli,'--version').strip() != 'rattletassk '+version:
        raise SystemExit('Use the executable matching VERSION')
    path = Path(work)/'project.jsonl'
    head = json.loads(run(cli,'init','Interrupted release rehearsal'))['id']
    def plan(head):
        run(*release,'plan',version,'--agent','test','--at',head)
    plan(head)
    # Reproduce interruption after task four on this disposable copy only.
    lines = path.read_bytes().splitlines(keepends=True)
    assert len(lines)==6 and json.loads(lines[-1])['request'].endswith('.publish.plan')
    path.write_bytes(b''.join(lines[:-1]))
    for row in lines[1:-1]:
        task = json.loads(row)['task']
        run(cli,'--by','test','claim',task)
        run(cli,'--by','test','complete',task,'Disposable test of release prerequisites')
    before = path.read_bytes()
    partial = sp.run([*release,'ready',version],cwd=work,env=env,text=True,
                     capture_output=True,timeout=30)
    assert path.read_bytes()==before
    plan(json.loads(before.splitlines()[-1])['id'])
    repaired = run(*release,'ready',version)
    assert 'publish   open' in repaired
    if partial.returncode==0:
        print('FAIL ready accepted four completed tasks with publish missing. The repaired plan also passed.')
        sys.exit(1)
    if 'publish' not in partial.stderr.lower() or partial.returncode != 1:
        raise SystemExit('Unexpected failure instead of an explicit missing publish task')
    print('PASS ready refused the missing publish task and accepted the repaired plan with publication still open.')
