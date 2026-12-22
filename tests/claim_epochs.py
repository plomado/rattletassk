"""Race two builds on one project, then replay receipts after the owner returns."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
import json, subprocess as sp, sys, tempfile

if not __debug__:
    sys.exit('Enable assertions to check ownership and recovery.')
left, right = [Path(x).resolve() for x in sys.argv[1:]]
def call(cli, *args):
    return sp.run([cli,*args], cwd=folder, capture_output=True, timeout=15)

def checked(p, code):
    assert p.returncode == int(code not in ('accepted','replayed')), p
    assert json.loads(p.stderr)['code'] == code, p
    assert bool(p.stdout) == (p.returncode == 0), p
    return p.stdout

def race(jobs):
    gate = Barrier(len(jobs), timeout=10)
    def worker(job):
        gate.wait()
        return call(*job)
    with ThreadPoolExecutor(len(jobs)) as pool:
        return list(pool.map(worker, jobs))

def parity(*args, status=0):
    a, b = [call(cli,*args) for cli in (left,right)]
    assert a.returncode == b.returncode == status and (a.stdout,a.stderr) == (b.stdout,b.stderr), (a,b)
    return a

def propose(actor, base, key, verb, *detail):
    return ['--agent',actor,'--task-at',base,'--request',key,verb,task,*detail]

for fmt in ([], ['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder)/'project.jsonl'
        def save(*args):
            p = call(left,'--by','sam',*args)
            p.check_returncode()
            return json.loads(p.stdout)
        save('init','Two backup copies',*fmt)
        created = save('create','Restore the second copy')
        task = created['task']
        base = created['id']
        claims = [propose(actor,base,actor+'.take','claim') for actor in ('sam','lee')]
        # Each owner sends the same request through both executables.
        jobs = [[cli,*request] for request in claims for cli in (left,right)]
        results = race(jobs)
        codes = [json.loads(p.stderr)['code'] for p in results]
        assert sorted(codes) == ['accepted','replayed','stale','stale'], results
        win = codes.index('accepted')
        claim = checked(results[win],'accepted')
        assert checked(results[win ^ 1],'replayed') == claim
        for i in range(4):
            if i//2 != win//2:
                checked(results[i],'stale')
        owner = ('sam','lee')[win//2]
        other = 'lee' if owner == 'sam' else 'sam'
        head = json.loads(claim)['id']
        assert json.loads(claim)['by'] == owner and json.loads(claim)['seq'] == 3
        saved = log.read_bytes()
        checked(parity(*propose(other,base,owner+'.take','claim'),status=1),'invalid')
        assert log.read_bytes() == saved
        finish = [propose(owner,head,'release','release'),
                  propose(owner,head,'complete','complete','Restored both copies','All 183 files matched')]
        outcomes = race([[left,*finish[0]],[right,*finish[1]]])
        assert sorted(p.returncode for p in outcomes) == [0,1]
        done = int(outcomes[1].returncode == 0)
        receipt = checked(outcomes[done],'accepted')
        checked(outcomes[1-done],'stale')
        assert json.loads(receipt)['event'] == ('release','complete')[done]
        if done:
            save('reopen',task,'Review the second disk')
        reclaimed = call(right,'--by',owner,'claim',task)
        reclaimed.check_returncode()
        fresh = json.loads(reclaimed.stdout)
        saved = log.read_bytes()
        assert checked(parity(*claims[win//2]),'replayed') == claim
        assert checked(parity(*finish[done]),'replayed') == receipt
        checked(parity(*finish[1-done],status=1),'stale')
        view = json.loads(parity('list','--json').stdout)
        assert view['head'] == fresh['id'] and view['tasks'][0]['owner'] == owner
        assert log.read_bytes() == saved
        # A failed request did not consume its key. A different actor cannot
        # reuse a successful key. A new project decision fences both builds.
        pending = finish[1-done]
        assert pending[5] not in [json.loads(row)['request'] for row in parity('read').stdout.splitlines()]
        fragment = b'{"v":' + (b'2' if fmt else b'1') + b',"text":"\xe2\x82'
        log.write_bytes(saved+fragment)
        blocked = parity(*finish[done],status=1)
        checked(blocked,'invalid')
        assert b'unfinished tail' in blocked.stderr
        assert not parity('repair-tail','--at',head,status=1).stdout
        assert log.read_bytes() == saved+fragment and not list(Path(folder).glob('*.tail-*'))
        call(right,'repair-tail','--at',fresh['id']).check_returncode()
        assert [x.read_bytes() for x in Path(folder).glob('*.tail-*')] == [fragment]
        assert checked(parity(*finish[done]),'replayed') == receipt
        assert log.read_bytes() == saved
        assert parity('verify').stdout.split() == [b'OK',str(5+done).encode(),fresh['id'].encode()]
        assert parity('story').stdout and parity('read').stdout
        # Re-propose the rejected action after reviewing the new claim.
        retry = pending.copy()
        retry[3] = fresh['id']
        stop = save('decision','Both restores passed. The owner may now release or complete.')
        stopped = log.read_bytes()
        checked(parity(*retry,status=1),'stale')
        assert checked(parity(*finish[done]),'replayed') == receipt
        assert log.read_bytes() == stopped
        assert stop['id'].encode() in parity('since',fresh['id']).stdout
        retry[3] = stop['id']
        accepted = checked(call(left,*retry),'accepted')
        assert json.loads(accepted)['prev'] == stop['id']
        assert checked(call(right,*retry),'replayed') == accepted
        assert parity('verify').stdout.split()[1] == str(7+done).encode()
        print('PASS',fmt or 'v1',owner,'won,',('release','complete')[done],'accepted, retries and tail recovered')
