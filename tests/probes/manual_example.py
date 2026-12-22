"""Replay the five commands as arguments, without evaluating Markdown in a shell."""
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[2]
exe = Path(sys.argv[1]).resolve()
owner = 'CLI maintainer'
title = 'Keep the Saturday screening available when Friday sells out'


def check():
    guide = (root/'manual/index.md').read_text()
    example = guide.split('## Try a first project')[1].split('## ')[0]
    steps = example.split('```bash\n')[1].split('```')[0].splitlines()
    # Pin the complete shell text before parsing the five argument lists.
    # A re-quoted command can parse to the same tokens and run different shell code.
    expected = '''#!/usr/bin/env bash
(
set -eu
unset CDPATH
rt="$PWD/bin/rattletassk"
work=$(mktemp -d) || exit 1
cd -- "${work:?}" || exit 1
"$rt" --by demo init "Afterlight preview"
"$rt" --by demo decision "The plan is a reminder. Only the box office can reserve seats."
"$rt" --by demo create "Keep the Saturday screening available when Friday sells out"
"$rt" story
"$rt" verify
pwd
)'''
    if steps != expected.splitlines():
        return 'Check the guarded first-project script and its destination.'
    commands = [shlex.split(line) for line in steps[7:-2]]
    writes = [['$rt','--by','demo',op] for op in ('init','decision','create')]
    if [c[:-1] for c in commands[:3]] != writes or commands[3:] != [['$rt','story'],['$rt','verify']]:
        return 'Check the first-project commands for a rename.'
    with tempfile.TemporaryDirectory() as tmp:
        def call(*args):
            return sp.check_output([exe,*args],cwd=tmp,text=True,timeout=10)
        outputs = [call(*step[1:]) for step in commands]
        events = list(map(json.loads,call('read').splitlines()))
        if ([e['event'] for e in events] != ['init','decision','create']
                or {e['by'] for e in events} != {'demo'}
                or events[-1]['text'] != title or title not in outputs[3]
                or outputs[4].split() != ['OK','3',events[-1]['id']]
                or call('verify') != outputs[4] or call('story') != outputs[3]):
            return 'Expected a three-event project with the Saturday task on reopening.'
        prose = example.split('```')[2]
        if not all(x in prose for x in ('OK 3','OK 2','project.jsonl',title,'reopen')):
            return 'Missing expected count, task, path or short-copy recovery.'
        version = call('--version').split()[-1]
        full, reopen, short, credit = prose.strip().split('\n\n')
        if not (full.startswith('Expect `OK 3` followed by a 64-character head ID.')
                and '`project.jsonl`' in full and title in reopen
                and 'Return to the printed folder and run `"$rt" story` and `"$rt" verify` again.' in reopen
                and 'same head' in reopen
                and short.startswith('If you see `OK 2`, the first two records can be intact while the task is missing.')):
            return 'Check the count, reopen commands and short-copy recovery.'
        if credit != f'Procedure owner — {owner}. Last verified with {version}.':
            return 'Missing owner or stale version. Check the instructions against '+version
        log = Path(tmp)/'project.jsonl'
        log.write_bytes(b''.join(log.read_bytes().splitlines(True)[:2]))
        if call('verify').split() != ['OK','2',events[1]['id']] or title in call('story'):
            return 'The missing-task control did not distinguish the two histories.'
    return ''


if __name__ == '__main__':
    try:
        failure = check()
    except (OSError, IndexError, KeyError, ValueError, sp.SubprocessError) as exc:
        failure = 'Check this example against the build. '+str(exc)
    if failure:
        print('FAIL manual/index.md —',owner,'—',failure)
        sys.exit(1)
    print('PASS manual/index.md quickstart, fresh read and two-event negative control')
