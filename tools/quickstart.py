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


def check_reference():
    reference=(ROOT/'README.md').read_text().split('## Commands\n',1)[-1].split('## How agents improve')[0]
    home=introduction()
    for heading in ('Text limit','When a command fails','Missing receipt or interrupted copy'):
        anchor='#'+heading.lower().replace(' ','-')
        if ('### '+heading not in reference.splitlines() or ']('+anchor+')' not in reference
                or '](commands.md'+anchor+')' not in home):
            raise ValueError('Check both routes to '+heading)
    limit=reference.split('### Text limit\n')[1].split('### ')[0]
    errors=reference.split('### When a command fails\n')[1].split('### ')[0]
    if 'up to 65,536 bytes (64 KiB) of decoded UTF-8' not in limit:
        raise ValueError('Confirm the event byte limit in README.md')
    if 'at least three characters from the ID' not in errors:
        raise ValueError('Confirm the minimum prefix in README.md')


def run(cli):
    check_reference()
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
        original = home/'project.jsonl'
        launcher = home/'bin/rattletassk'
        launcher.write_text('#!/bin/sh\ntouch "$MARKER"\nexit 1\n')
        launcher.chmod(0o700)
        marker = home/'called'
        shim = home/'bin/mktemp'
        shim.write_text('#!/bin/sh\nprintf "%s\\n" "$TMPDIR/missing"\n')
        shim.chmod(0o700)
        for initialized in (False, True):
            if initialized:
                sp.run([cli,'--by','demo','init','Preserve the starting folder'],cwd=home,check=True,
                       stdout=sp.DEVNULL,timeout=10)
            before = original.read_bytes() if initialized else None
            for fake in (False,True):
                env = dict(os.environ,TMPDIR=str(home if fake else home/'missing'),MARKER=str(marker))
                if fake:
                    # Simulate successful directory creation followed by failed cd.
                    env['PATH'] = str(home/'bin')+os.pathsep+env['PATH']
                failed = sp.run(['bash',SCRIPT],cwd=home,capture_output=True,text=True,
                                timeout=30,env=env)
                after = original.read_bytes() if original.exists() else None
                if failed.returncode==0 or failed.stdout or marker.exists() or before!=after:
                    raise ValueError('The CLI ran after setup failed')
        launcher.unlink()
        launcher.symlink_to(cli)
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
