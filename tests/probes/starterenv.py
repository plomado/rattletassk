"""Do not infer a real worker identity for either bundled practice project."""
import json, os, shutil, subprocess as sp, sys, tempfile
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as tmp:
    parent=Path(tmp)
    home=parent/'folder with spaces'
    (home/'bin').mkdir(parents=True)
    for f in (home/'rattletassk',home/'bin/rattletassk'):
        shutil.copy2(cli,f)
    shutil.copy2(root/'tools/first-run.sh',home/'first-run.sh')
    shutil.copy2(root/'tools/platform.sh',home/'platform.sh')
    log=home/'project.jsonl'
    log.write_bytes(b'unchanged\n')
    for script,count in [(home/'first-run.sh',2),(root/'examples/first-project.sh',3)]:
        for user in ('',r'DOMAIN\sam','sam$','Casey Smith','sam','üser'):
            env=dict(PATH='/usr/bin:/bin',HOME=str(home),TMPDIR=tmp,USER=user)
            result=sp.run(['bash',script],cwd=home,env=env,capture_output=True,text=True,timeout=10)
            assert log.read_bytes()==b'unchanged\n'
            if result.returncode:
                print('FAIL',script.name,'practice project rejected the login instead of using a demo worker')
                sys.exit(1)
            project=Path(result.stdout.splitlines()[-1])
            assert project.parent==parent and project!=home
            rows=[json.loads(line) for line in (project/'project.jsonl').read_bytes().splitlines()]
            if len(rows)!=count or {r['by'] for r in rows}!={'demo'}:
                print('FAIL',script.name,'recorded a machine-specific identity')
                sys.exit(1)
            summary=sp.check_output([cli,'verify'],cwd=project,env=env,text=True).strip()
            assert summary==f"OK {count} {rows[-1]['id']}" and summary in result.stdout
print('PASS both practice projects use a stable demo worker and preserve the starting directory')
