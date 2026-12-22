"""Check the guide a reader receives and run only the reviewed script on throwaway data."""
from pathlib import Path
import os
import subprocess as sp
import sys
import tempfile

from manual import ROOT, introduction

SCRIPT = ROOT/'examples/first-project.sh'
TITLE = 'Keep the Saturday screening available when Friday sells out'


def validate(page, version):
    section = page.split('## Try a first project\n', 1)[1].split('\n## ', 1)[0]
    command = '`bash examples/first-project.sh`'
    if command not in section or '```bash\n'+SCRIPT.read_text()+'```' not in section:
        raise ValueError('Missing guarded command')
    paragraphs = section.split('```')[2].strip().split('\n\n')
    full, reopen, short, owner = paragraphs
    if not full.startswith('Expect `OK 3` followed by a 64-character head ID.') or '`project.jsonl`' not in full:
        raise ValueError('Expected OK 3 and the project path')
    if not short.startswith('If you see `OK 2`, the first two records can be intact while the task is missing.'):
        raise ValueError('Expected OK 2 and missing task recovery')
    if ('Return to the printed folder and run `"$rt" story` and `"$rt" verify` again.' not in reopen
            or TITLE not in reopen or 'same head' not in reopen):
        raise ValueError('Review the commands after reopening')
    if owner != f'Procedure owner — CLI maintainer. Last verified with {version}.':
        raise ValueError('Incorrect owner or version')


def run(cli):
    version = sp.check_output([cli,'--version'],text=True,timeout=10).split()[-1]
    page = introduction()
    validate(page,version)
    swapped = page.replace('OK 3','TEMP').replace('OK 2','OK 3').replace('TEMP','OK 2')
    for bad in [swapped, page.replace('OK 3','OK 30'), page.replace('OK 2','OK 20'),
                page.replace('`"$rt" verify`','`"$rt" obsolete`'),
                page.replace('`"$rt" story`','`"$rt" timeline`'),
                page.replace('CLI maintainer','Former CLI maintainer'),
                page.replace('verified with '+version,'verified with '+version+'1')]:
        try:
            validate(bad,version)
        except ValueError:
            continue
        raise ValueError('A stale instruction escaped the guide check')

    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp).resolve()
        (home/'bin').mkdir()
        (home/'bin/rattletassk').symlink_to(cli)
        original = home/'project.jsonl'
        failed = sp.run(['bash',SCRIPT],cwd=home,capture_output=True,text=True,timeout=30,
                        env=dict(os.environ,TMPDIR=str(home/'missing')))
        if failed.returncode==0 or failed.stdout or original.exists():
            raise ValueError('Failed setup started a project in an empty checkout')
        sp.run([cli,'init','Preserve the starting folder'],cwd=home,check=True,
               stdout=sp.DEVNULL,timeout=10)
        before = original.read_bytes()
        for dest in (home/'missing',home):
            result = sp.run(['bash',SCRIPT],cwd=home,capture_output=True,text=True,timeout=30,
                            env=dict(os.environ,TMPDIR=str(dest)))
            if original.read_bytes()!=before:
                raise ValueError('Wrote to the starting directory')
            if dest!=home:
                if result.returncode==0 or result.stdout:
                    raise ValueError('Continued after mktemp failed')
                continue
            result.check_returncode()
            output = result.stdout.splitlines()
            folder = Path(output[-1])
            if folder.parent!=home or folder==home or TITLE not in result.stdout:
                raise ValueError('Incorrect output directory or title')
            verified = sp.check_output([cli,'verify'],cwd=folder,text=True,timeout=10).strip()
            if output[-2]!=verified or not verified.startswith('OK 3 '):
                raise ValueError('Unexpected result on reopening')


if __name__ == '__main__':
    try:
        run(Path(sys.argv[1]).resolve())
    except (ValueError, IndexError, OSError, sp.SubprocessError) as exc:
        sys.exit('FAIL manual/index.md — CLI maintainer — '+str(exc))
    print('PASS guarded script, failed setup, exact counts, reopen instructions and owner')
