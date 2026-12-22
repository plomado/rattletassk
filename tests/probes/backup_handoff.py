"""H003/H012/H059/H082 technical checks only. No claim about human understanding."""
import json
from pathlib import Path
import shutil, subprocess as sp, sys, tempfile

root = Path(__file__).resolve().parents[2]
exe = Path(sys.argv[1]).resolve()
opening, download = (root/'README.md').read_text().split('\n\n')[1:3]
for term in ('agent', 'photo 183', 'keep the old disk', 'project.jsonl', 'rattletassk story'):
    assert term in opening, term
note = 'Photo 183 failed to open. Keep the original disk.'
assert 'rattletassk note "' + note + '"' in download
assert 'x86-64-v3 Linux' in download and 'OK 2' in download

with tempfile.TemporaryDirectory() as tmp:
    source, copy = Path(tmp)/'personal backup', Path(tmp)/'second reader'
    source.mkdir()
    copy.mkdir()
    def run(*args, folder=source, code=0):
        p = sp.run([exe,*args], cwd=folder, capture_output=True, text=True,
                   env={'USER':'pat', 'PATH':'/usr/bin:/bin'}, timeout=10)
        assert p.returncode == code, p
        if code:
            assert not p.stdout and p.stderr
        return p.stderr if code else p.stdout

    run('init','Photo restore')
    title = 'Restore photo 183 from both copies before erasing the original disk.'
    first = json.loads(run('create',title))
    assert run('verify') == 'OK 2 '+first['id']+'\n'
    assert json.loads(run('note',note))['text'] == note
    run('claim',first['task'])
    other = json.loads(run('create',title))
    pinned = run('verify')
    log = source/'project.jsonl'
    saved = log.read_bytes()
    shutil.copyfile(log,copy/log.name)
    assert run('verify',folder=copy) == pinned
    story = run('story',folder=copy)
    assert note in story and '4 pat claim #2' in story and story.endswith('head '+other['id']+'\n')
    assert 'Photo 183 failed' not in run('history',first['task'],folder=copy)
    for task,number,reason in [(first,2,'Ask pat'),(other,5,'Task is open')]:
        error = run('--by','sam','complete',task['task'],'Two copies opened',folder=copy,code=1)
        assert 'complete refused for task #'+str(number)+'.' in error
        assert task['task'] in error and reason in error and 'Nothing changed' in error
        assert (copy/log.name).read_bytes() == log.read_bytes() == saved
    run('--by','pat','release',first['task'],folder=copy)
    run('--by','sam','claim',first['task'],folder=copy)
    history = run('story',folder=copy)
    assert note in history and '7 sam claim #2' in history and log.read_bytes() == saved
print('PASS opening example, copied project note, distinct spoken references and owner handoff')
