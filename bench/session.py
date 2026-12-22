"""Replay the captured writes with session-local labels. Bench only, no live projects."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

class Session:
    """One immutable label table per in-memory session and working directory."""
    def __init__(self, exe, work):
        self.exe, self.work = exe, work
        self.refs = {'root':'root'}
        self.tasks = 0

    def expand(self, args):
        # Only rewrite known positional arguments, never project prose.
        argv = list(args)
        if (argv[0] != '--agent' or argv[2] not in ('--at','--task-at')
                or argv[4] != '--request' or not argv[3].startswith('H') and argv[3] != 'root'):
            raise ValueError('expected guarded agent write')
        argv[3] = self.refs[argv[3]]
        if argv[6] in ('claim','update','complete','release','reopen'):
            if not argv[7].startswith('T'):
                raise ValueError('expected task label')
            argv[7] = self.refs[argv[7]]
        elif argv[6] not in ('init','create','decision','note'):
            raise ValueError('unsupported operation')
        return argv

    def send(self, args):
        return sp.run([self.exe,*self.expand(args)], cwd=self.work, text=True,
                      capture_output=True, timeout=15)

    def accept(self, args, result):
        # Consume only a newly accepted event. Replays and errors require review.
        result.check_returncode()
        event, hint = json.loads(result.stdout), json.loads(result.stderr)
        if hint['code'] != 'accepted' or hint['head'] != event['id']:
            raise ValueError('expected new receipt')
        head = f"H{event['seq']}"
        if head in self.refs:
            raise ValueError('cannot rebind an observed revision')
        self.refs[head] = event['id']
        hint['head'] = head
        out = ''
        if event['task']:
            if event['event'] == 'create':
                self.tasks += 1
                task = f'T{self.tasks}'
                self.refs[task] = event['task']
                out = f'task {task}\n'
            else:
                task = args[7]
                assert self.refs[task] == event['task']
            hint['next'] = hint['next'].replace(event['task'], task)
        return dict(command=shlex.join(['rattletassk',*args]),out=out,
                    err=json.dumps(hint,ensure_ascii=False,separators=(',',':'))+'\n')

def replay(exe, work, calls):
    session = Session(exe, work)
    short = []
    for call in calls:
        if call['op'] in ('list','detail'):
            continue
        args = shlex.split(call['command'])[1:]
        args[3] = f'H{len(short)}' if short else 'root'
        if call['op'] in ('claim','update','complete'):
            args[7] = f"T{call['n']}"
        result = session.send(args)
        short.append(session.accept(args,result))
        before, after = json.loads(call['out']), json.loads(result.stdout)
        for key in ('seq','request','event','by','text'):
            assert before[key] == after[key], key
    assert len(short) == 974 and session.tasks == 317
    log = (work/'project.jsonl').read_text()
    assert len(log.splitlines()) == len(short)
    assert sp.check_output([exe,'verify'],cwd=work,text=True).strip() == 'OK 974 ' + session.refs['H974']
    return short

def race(exe, work):
    s = Session(exe,work)
    def proposal(i, label, op, *args):
        return ['--agent',f'worker{i}','--at',label,'--request',f'key{i}',op,*args]
    for a in [proposal(0,'root','init','Testing short agent labels'),
              proposal(1,'H1','create','Preserve a stale proposal during concurrent work',
                       'Exactly one claimant owns this task and the stale claimant sees the intervening change.')]:
        s.accept(a,s.send(a))
    try:
        s.expand(proposal(2,'H999','claim','T1'))
        raise AssertionError('unknown base')
    except KeyError:
        pass
    # Freeze both expansions before either receipt can change the session.
    jobs = [proposal(i,'H2','claim','T1') for i in (2,3)]
    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(s.send,jobs))
    assert sorted(json.loads(x.stderr)['code'] for x in results) == ['accepted','stale']
    winner = next(i for i,x in enumerate(results) if x.returncode == 0)
    s.accept(jobs[winner],results[winner])
    before = (work/'project.jsonl').read_bytes()
    assert json.loads(s.send(jobs[1-winner]).stderr)['code'] == 'stale'
    assert json.loads(s.send(jobs[winner]).stderr)['code'] == 'replayed'
    assert before == (work/'project.jsonl').read_bytes()
    assert len(before.splitlines()) == 3

if __name__ == '__main__':
    exe, capture = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    with tempfile.TemporaryDirectory() as d:
        race(exe,Path(d))
    with tempfile.TemporaryDirectory() as d:
        calls = json.loads((capture/'rattletassk.json').read_text())['calls']
        data = replay(exe,Path(d),calls)
        (capture/'session.json').write_text(json.dumps(data,ensure_ascii=False))
    print('PASS conflict, stale retry, idempotent replay and 974 guarded writes')
