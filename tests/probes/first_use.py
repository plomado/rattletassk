"""Run only on disposable projects. A failed first-use check is a release blocker."""
from pathlib import Path
import json
import re
import shutil
import subprocess
import sys
import tempfile

exe = Path(sys.argv[1]).resolve()
failures = []

def call(folder, *args):
    return subprocess.run([exe, *args], cwd=folder, capture_output=True, text=True, timeout=10)

def write(folder, *args):
    result = call(folder, *args)
    result.check_returncode()
    return json.loads(result.stdout)

with tempfile.TemporaryDirectory() as root:
    folder = Path(root)
    for initialized in (False, True):
        for op in ('init', 'create', 'note', 'decision', 'claim', 'release', 'update',
                   'complete', 'reopen', 'repair-tail'):
            for prefix in ([], ['--agent','pat']):
                with tempfile.TemporaryDirectory(dir=folder) as name:
                    work = Path(name)
                    if initialized:
                        write(work, 'init', 'Photo archive')
                    def snapshot():
                        return {p.name:p.read_bytes() for p in work.iterdir()}
                    before = snapshot()
                    result = call(work, *prefix, op, '--help')
                    label = ' '.join([*prefix,op])
                    if snapshot() != before:
                        failures.append(f'{label} help wrote to disk')
                    elif result.returncode or op not in result.stdout+result.stderr:
                        failures.append(f'{label} help unavailable')

    pat, sam = folder/'pat', folder/'sam'
    pat.mkdir()
    sam.mkdir()
    write(pat,'init','Move my photos to a new disk')
    task = write(pat,'create','Check the backup before wiping the old disk')['task']
    write(pat,'--by','pat','claim',task)
    write(pat,'--by','pat','update',task,'File counts match. Try a restore before erasing the old disk.')
    decision = 'Keep the old disk intact. A second copy is required after the restore test.'
    write(pat,'--by','pat','decision',decision)
    write(pat,'--by','pat','release',task)
    shutil.copyfile(pat/'project.jsonl',sam/'project.jsonl')
    original, copied = [call(work,'verify') for work in (pat,sam)]
    original.check_returncode()
    copied.check_returncode()
    if original.stdout != copied.stdout:
        failures.append('copy lost the verified head')
    story = call(sam,'story')
    story.check_returncode()
    if decision not in story.stdout:
        failures.append('story lost the decision')
    listing = call(sam,'--agent','sam','list')
    listing.check_returncode()
    hint = json.loads(listing.stderr)['next'].lower()
    history = call(sam,'history',task)
    history.check_returncode()
    if decision not in listing.stdout+history.stdout and not re.search(r'\bstory\b',hint):
        failures.append('handoff skipped decision 5 and did not direct the next worker to story')
if failures:
    print('FAIL', ' | '.join(dict.fromkeys(failures)))
    sys.exit(1)
print('PASS help left every directory intact and the handoff exposed the project decision or directed the reader to story')
