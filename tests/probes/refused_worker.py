"""Follow the first recovery command after a wrong-owner refusal."""
import json, subprocess as sp, sys, tempfile
from pathlib import Path

cli = Path(sys.argv[1]).resolve()
hold = 'Keep the original disk until the second copy opens.'
errors = []
for options in ([], ['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        def run(*args, status=0, data=None):
            p = sp.run([cli,*args], cwd=folder, input=data, text=True, capture_output=True, timeout=10)
            assert p.returncode == status, p
            return p
        def save(*args):
            return json.loads(run('--by','pat',*args).stdout)
        save('init','Recover photos',*options)
        task = save('create','Restore from backup')['task']
        save('claim',task)
        head = save('decision',hold)['id']
        log = Path(folder)/'project.jsonl'
        before = log.read_bytes()
        assert hold not in run('history',task).stdout
        invalid = run('--agent','lee','--at',head,'--request','bad key','note',hold,status=1)
        assert not invalid.stdout
        bad = run('session',data=json.dumps(['story'])+'\n'+json.dumps(['write','lee','H1','bad key','note',hold])+'\n')
        assert not bad.stderr
        for reply in (json.loads(invalid.stderr),json.loads(bad.stdout.splitlines()[1])):
            assert reply['code'] == 'rejected' and 'actor and request' in reply['message']
            if 'Nothing was saved' not in reply['next'] or any(x in reply['next'] for x in ('owner','history','list')):
                errors.append(('invalid key',reply['next']))
        for verb, detail in [('release',[]), ('complete',['Opened the first disk','All 183 photos were readable'])]:
            p = run('--agent','lee','--at',head,'--request','finish',verb,task,*detail,status=1)
            assert not p.stdout
            reply = json.loads(p.stderr)
            assert reply['code'] == 'rejected' and reply['head'] == head
            if not reply['next'].startswith('Read story for decisions, then history '):
                errors.append(('agent',verb,reply['next']))
            else:
                assert hold in run('--agent','lee',reply['next'].split()[1]).stdout
                last = json.loads(run('--agent','lee','history',task).stdout.splitlines()[-1])
                assert last['event'] == 'claim' and last['by'] == 'pat'
            for mode in ('inline','rows','guides'):
                def exchange(*frames):
                    p = run('session',data=''.join(json.dumps(x)+'\n' for x in frames))
                    assert not p.stderr
                    return list(map(json.loads,p.stdout.splitlines()))
                frames = [['receipts',mode],['story'],['task','lee','H1','finish',verb,'T1',*detail]]
                ack, snap, refused = exchange(*frames)
                assert ack['receipts'] == mode and snap['head'] == 'H1'
                assert refused['code'] == 'rejected'
                if not refused['next'].startswith('Read story for decisions, then history '):
                    errors.append((mode,verb,refused['next']))
                    continue
                recovered, history = exchange(*frames,[refused['next'].split()[1]],['history','T1'])[-2:]
                assert recovered == snap and recovered['events'][-1][-1] == hold
                assert history['events'][-1] == recovered['events'][-2]
                assert recovered['events'][-2][1:4] == ['pat','claim','T1']
        assert log.read_bytes() == before
assert not errors, (len(errors),errors[0])
print('PASS owner refusal leads to project hold in both formats, agent and three session modes')
