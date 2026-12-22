"""A title can still say erase after a later decision to keep the original."""
import json, subprocess as sp, sys, tempfile
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        def call(*args):
            return sp.run([cli,*args],cwd=d,capture_output=True,text=True,check=True,timeout=10)
        def write(*args):
            return json.loads(call('--by','casey',*args).stdout)
        title='Erase card 9 once the copy finishes'
        hold='Keep every card until two independent restores pass.'
        correction='Do not erase card 9. Clip 301 failed on a second player.'
        write('init','Studio archive',*fmt)
        task=write('create',title)['task']
        write('decision',hold)
        write('update',task,correction)
        other=write('create','Match 609 files against the camera inventory.')['task']
        write('update',other,'A separate finding.\nDo not confuse the two cards.')
        write('decision','Use an independent decoder for audio.')
        log=Path(d)/'project.jsonl'
        before=log.read_bytes()
        view=call('list','--context').stdout
        if not all(t in view for t in (title,task,hold,correction,'story')):
            sys.exit('FAIL list --context hid the correction or the intervening decision')
        assert view.index(hold)<view.index(correction)
        assert task in next(line for line in view.splitlines() if correction in line)
        assert other in next(line for line in view.splitlines() if 'A separate finding' in line)
        assert '\nDo not confuse' not in view
        tagged=call('list','--context','--json')
        machine=json.loads(tagged.stdout)
        assert 'story' in tagged.stderr and 'title' in tagged.stderr.lower()
        del machine['project'],machine['directory']
        assert json.loads(call('list','--json').stdout)==machine
        assert {t['task']:t['title'] for t in machine['tasks']}[task]==title
        assert all(t['status']=='open' for t in machine['tasks'])
        assert 'story' in call('list','--help').stdout
        assert 'title' in call('update','--help').stdout
        assert log.read_bytes()==before
        write('claim',task)
        write('complete',task,'Card handed to recovery. No erasure.')
        write('note','Line separator\u2028forged status')
        completed=call('list','--context').stdout
        assert 'Card handed to recovery. No erasure.' in completed and '\tdone\t' in completed
        assert '\u2028' not in completed and 'forged status' in completed
        assert json.loads(call('--agent','pat','list','--json','--context').stderr)['next']
print('PASS original title, linked correction and decisions visible without changing task or JSON state')
