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
    if steps[:2] != ['rt="$PWD/bin/rattletassk"', 'cd "$(mktemp -d)"']:
        return 'Check the prerequisites and isolated destination.'
    commands = [shlex.split(line) for line in steps[2:]]
    if [c[:2] for c in commands] != [['$rt',op] for op in ('init','decision','create','story','verify')]:
        return 'Check the first-project commands for a rename.'
    with tempfile.TemporaryDirectory() as tmp:
        def call(*args):
            return sp.check_output([exe,*args],cwd=tmp,text=True,timeout=10)
        outputs = [call(*step[1:]) for step in commands]
        events = list(map(json.loads,call('read').splitlines()))
        if ([e['event'] for e in events] != ['init','decision','create']
                or events[-1]['text'] != title or title not in outputs[3]
                or outputs[4].split() != ['OK','3',events[-1]['id']]
                or call('verify') != outputs[4] or call('story') != outputs[3]):
            return 'Expected a three-event project with the Saturday task on reopening.'
        prose = example.split('```')[2]
        if not all(x in prose for x in ('OK 3','OK 2','project.jsonl',title,'reopen')):
            return 'Missing expected count, task, path or short-copy recovery.'
        version = call('--version').split()[-1]
        if owner not in guide or 'verified with '+version not in guide:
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
