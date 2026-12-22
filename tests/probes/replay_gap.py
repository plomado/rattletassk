"""A retry must lead back to the last reviewed event, even after a new claim."""
import json, re, subprocess as sp, sys, tempfile
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
failures = []
for compact in ([], ['--compact']):
    for mode in ('inline', 'rows', 'guides'):
        with tempfile.TemporaryDirectory() as d:
            log = Path(d)/'project.jsonl'
            def invoke(*args, status=0):
                p = sp.run([exe, *args], cwd=d, capture_output=True, timeout=10)
                assert p.returncode == status, (args, p)
                return p
            def save(*args):
                return json.loads(invoke('--by', 'sam', *args).stdout)
            save('init', 'Restore family photos', *compact)
            a = save('create', 'Restore photo 183')
            b = json.loads(invoke('--by', 'lee', 'create', 'Keep the second disk').stdout)
            task = a['task']
            proposal = ['--agent', 'sam', '--task-at', a['id'], '--request', 'take', 'claim', task]
            claim = invoke(*proposal).stdout
            original = json.loads(claim)['id']
            assert json.loads(claim)['prev'] == b['id']
            save('release', task)
            save('claim', task)
            # Check the new claim before any project barrier can mask a stale guard.
            reclaimed = log.read_bytes()
            for op, extra in [('release', []), ('complete', ['Opened both', 'Two files matched'])]:
                blocked = invoke('--agent','sam','--task-at',original,'--request','old',op,task,*extra,status=1)
                assert not blocked.stdout and json.loads(blocked.stderr)['code'] == 'stale'
            assert log.read_bytes() == reclaimed
            decision = save('decision', 'Stop until the second restore passes.')
            saved = log.read_bytes()
            retry = invoke(*proposal)
            feedback = json.loads(retry.stderr)
            assert retry.stdout == claim and feedback['code'] == 'replayed'
            assert feedback['head'] == decision['id']
            cursor = re.search(r'\bsince ([0-9a-f]{64})\b', feedback['next'])
            if not cursor or cursor.group(1) != a['id']:
                failures.append('one-shot points past the intervening task')
            else:
                rows = list(map(json.loads, invoke('since', cursor.group(1)).stdout.splitlines()))
                assert [r['seq'] for r in rows] == [3,4,5,6,7]
                assert rows[0] == b and rows[-1] == decision
            adjacent = ['--agent','sam','--task-at',b['id'],*proposal[4:]]
            # An adjacent guard is also admissible. Only the caller knows the original base.
            immediate = invoke(*adjacent)
            assert immediate.stdout == claim and 'receipt ID' in json.loads(immediate.stderr)['next']
            for scope in ('--at', '--task-at'):
                for op, extra in [('release', []), ('complete', ['Opened both', 'Two files matched'])]:
                    stale = invoke('--agent', 'sam', scope, original, '--request', 'old', op, task, *extra, status=1)
                    assert not stale.stdout and json.loads(stale.stderr)['code'] == 'stale'
            wrong = invoke(*proposal[:3], decision['id'], *proposal[4:], status=1)
            assert not wrong.stdout and 'different proposal' in json.loads(wrong.stderr)['message']
            assert log.read_bytes() == saved

        with tempfile.TemporaryDirectory() as d:
            frames = [
                ['receipts', mode],
                ['write','sam','root','start','init','Restore photos',*compact],
                ['write','sam','H1','a','create','Open file 183'],
                ['task','sam','H2','take','claim','T1'],
                ['write','sam','H3','stop','note','Hold all work.'],
                ['task','sam','H2','take','claim','T1'],
                ['write','sam','H3','stop','note','Hold all work.'],
            ]
            with sp.Popen([exe,'session'], cwd=d, stdin=sp.PIPE, stdout=sp.PIPE, text=True) as p:
                def send(frame):
                    p.stdin.write(json.dumps(frame)+'\n')
                    p.stdin.flush()
                    return json.loads(p.stdout.readline())
                assert send(frames[0])["receipts"] == mode
                for f in frames[1:3]:
                    send(f)
                # A different writer adds an event unseen by this session.
                invoke('--by','lee','create','Keep the second disk')
                accepted = send(frames[3])
                assert accepted['reviewSince'] == 'H2' and accepted['head'] == 'H3'
                send(frames[4])
                log = Path(d)/'project.jsonl'
                before = log.read_bytes()
                replies = [send(f) for f in frames[5:]]
                gap, strict = replies[-2:]
                assert gap['code'] == 'replayed' and gap['head'] == 'H3' and gap['reviewSince'] == 'H2'
                assert strict['code'] == 'replayed' and 'reviewSince' not in strict and 'since H4' in strict['next']
                cursor = re.search(r'\bsince (H[0-9]+)\b', gap['next']).group(1)
                changes = send(['since',cursor])['events']
                if [r[0] for r in changes] != [3,4,5]:
                    failures.append(mode+' replay skipped the intervening task')
                else:
                    assert changes[0] == [3,'lee','create','T2','Keep the second disk']
                    assert changes[-1] == [5,'sam','note','','Hold all work.']
                assert len(send(['story'])['events']) == 5 and log.read_bytes() == before
                p.stdin.close()
                assert p.wait(timeout=10) == 0
if failures:
    sys.exit('FAIL '+', '.join(sorted(set(failures))))
print('PASS both formats, three session modes, original receipts, recovery cursor and stale ownership')
