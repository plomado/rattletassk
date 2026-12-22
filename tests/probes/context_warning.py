"""Do not silently show a superseded title when the warning channel fails."""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path

cli = Path(sys.argv[1]).resolve()
failures = []
for fmt in ([], ['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        def run(*args, err=sp.PIPE):
            return sp.run([cli,*args], cwd=folder, timeout=10, stdout=sp.PIPE, stderr=err)
        def save(*args):
            p = run('--by','pat',*args)
            p.check_returncode()
            return json.loads(p.stdout)
        save('init','Family photos',*fmt)
        task = save('create','Erase the old disk')['task']
        save('claim',task)
        hold = 'Keep both disks until photo 183 opens.'
        last = save('decision',hold)
        log = Path(folder)/'project.jsonl'
        saved = log.read_bytes()
        for flags in [('--context','--json'),('--json','--context')]:
            p = run('list',*flags)
            assert p.returncode == 0 and b'Original titles only' in p.stderr and b'story' in p.stderr
            view = json.loads(p.stdout)
            assert view['head'] == last['id'] and view['tasks'][0]['owner'] == 'pat'
            assert view['tasks'][0]['title'] == 'Erase the old disk' and hold.encode() not in p.stdout
            assert hold.encode() in run('story').stdout
            agent = run('--agent','pat','list',*flags)
            assert agent.returncode == 0 and agent.stdout == p.stdout
            assert 'story' in json.loads(agent.stderr)['next']
            r,w = os.pipe()
            os.close(r)
            with os.fdopen(w,'wb') as pipe, open('/dev/full','wb') as full, open('/dev/null','rb') as readonly:
                for dest in (pipe,full):
                    lost = run('list',*flags,err=dest)
                    if lost.returncode != 1 or lost.stdout:
                        failures.append((fmt,flags,dest.name,lost.returncode,len(lost.stdout)))
                    lost_agent = run('--agent','pat','list',*flags,err=dest)
                    assert lost_agent.returncode == 1 and lost_agent.stdout == agent.stdout
                    plain = run('list','--json',err=dest)
                    assert plain.returncode == 0 and json.loads(plain.stdout)['tasks'] == view['tasks']
                    human = run('list','--context',err=dest)
                    assert human.returncode == 0 and hold.encode() in human.stdout
                # A read-only stderr produces EBADF, which std::io::stderr can suppress.
                denied = run('list',*flags,err=readonly)
                if denied.returncode != 1 or denied.stdout:
                    failures.append((fmt,flags,'read-only',denied.returncode,len(denied.stdout)))
                sink = run('list',*flags,err=sp.DEVNULL)
                assert sink.returncode == 0 and sink.stdout == p.stdout
            assert log.read_bytes() == saved
assert not failures, failures
print('PASS contextual JSON warning, both orders and formats, full device, broken pipe and read-only stderr')
