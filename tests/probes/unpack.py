"""The published commands must use the verified executable in a fresh project."""
from pathlib import Path
import os, shutil, subprocess as sp, sys, tempfile

root=Path(__file__).resolve().parents[2]
cli=Path(sys.argv[1]).resolve()
def need(ok,why):
    if not ok:
        print('FAIL',why)
        sys.exit(1)

# Only the checked starter script runs, never shell text from a Markdown file.
starter=root/'tools/first-run.sh'
need(starter.is_file(),'archive instructions depend on a PATH install after changing folders')
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    package=work/'archive with spaces'
    package.mkdir()
    shutil.copy2(cli,package/'rattletassk')
    shutil.copy2(starter,package/'first-run.sh')
    platform=root/'tools/platform.sh'
    shutil.copy2(platform,package/'platform.sh')
    if len(sys.argv)>2:
        package=Path(sys.argv[2]).resolve()
        need((package/'first-run.sh').read_bytes()==starter.read_bytes(),'published script differs')
        need((package/'platform.sh').read_bytes()==platform.read_bytes(),'published CPU check differs')
        text=(package/'START.txt').read_text()
        need('bash first-run.sh' in text and 'optional' in text.lower(),'missing first command or Python boundary')
        guide=(package/'session.md').read_text()
        need('Use the verified executable in this archive' in guide
             and '/releases/tag/' not in guide
             and 'bash ./platform.sh' in guide and '"$rt" session' in guide,
             'session guide sends an installed reader to a different release')
        for file in ['session.md','CHANGELOG.md']:
            import re
            for link in re.findall(r'\]\(([^)]+)\)',(package/file).read_text()):
                need(link.startswith('https://') or (package/link.split('#')[0]).exists(),file+' broken destination '+link)
    old=work/'rattletassk'
    old.write_text('#!/bin/sh\ntouch "$HOME/wrong"\nexit 79\n')
    old.chmod(0o700)
    for path in ('/usr/bin:/bin',str(work)+':/usr/bin:/bin'):
        env=dict(HOME=tmp,PATH=path,TMPDIR=tmp,CDPATH=tmp,USER='pat')
        p=sp.run(['bash','first-run.sh'],cwd=package,env=env,capture_output=True,text=True,timeout=10)
        need(p.returncode==0 and not (work/'wrong').exists(),'stale or missing executable selected')
        project=Path(p.stdout.splitlines()[-1])
        need(project.parent==work and project!=package,'unsafe destination')
        check=sp.check_output([cli,'verify'],cwd=project,text=True).strip()
        need(check.startswith('OK 2 ') and check in p.stdout,'missing task or head')
    env['TMPDIR']=str(work/'absent')
    fail=sp.run(['bash','first-run.sh'],cwd=package,env=env,capture_output=True,timeout=10)
    need(fail.returncode and not (package/'project.jsonl').exists(),'failed setup wrote in package')
print('PASS first run selects the unpacked CLI with no install or a stale PATH and stops on setup failure')
