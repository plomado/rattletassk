"""Cooperating local workers. Each CLI call is its own process under one OS user."""
import concurrent.futures as cf
import json
import os
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import threading

exe = Path(os.environ.get("RATTLETASSK", Path(__file__).resolve().parents[1] / "bin/rattletassk")).resolve()
n = int(sys.argv[1]) if len(sys.argv)>1 else 2
if not 2 <= n <= 64:
    raise SystemExit("use 2 to 64 workers")


def run(*args):
    return sp.check_output([exe,*args],timeout=15).decode().strip()


def propose(i, head, key, *args, want='accepted', scope='--task-at'):
    result=sp.run([exe,'--agent',workers[i],scope,head,'--request',f'w{i}.{key}',*args],
                  capture_output=True,text=True,timeout=15)
    feedback=json.loads(result.stderr)
    if want is not None:
        assert feedback['code']==want,(args,feedback)
    if feedback['code'] in ('accepted','replayed'):
        assert result.returncode==0
        return json.loads(result.stdout)
    assert result.returncode==1 and not result.stdout
    return feedback


def wave(fn):
    gate=threading.Barrier(n,timeout=15)
    def invoke(i):
        gate.wait()
        return fn(i)
    with cf.ThreadPoolExecutor(n) as pool:
        return list(pool.map(invoke,range(n)))


with tempfile.TemporaryDirectory() as work:
    os.chdir(work)
    workers=[run('worker','sky') for _ in range(n)]
    assert len(set(workers))==n
    run('init','Parallel fixture checks')
    tasks=[json.loads(run('create',f'Check fixture {i}'))['task'] for i in range(n)]
    common=json.loads(run('create','Contested task'))
    base=common['id']
    claims=wave(lambda i: propose(i,base,'claim','claim',tasks[i]))
    assert set(e['by'] for e in claims)==set(workers)
    assert sorted(e['seq'] for e in claims)==list(range(n+3,2*n+3))
    print(f'{n} distinct workers claimed {n} tasks from the same project snapshot.')
    # Each knows only its own receipt. All intervening writes are to independent tasks.
    updates=wave(lambda i: propose(i,claims[i]['id'],'update','update',tasks[i],f'Inspected fixture {i}'))
    assert all(propose(i,base,'claim','claim',tasks[i],want='replayed')==claims[i] for i in range(n))
    print(f'{n} independent updates accepted. {n} retries returned original receipts.')
    # Same-task changes, strict mode, invalid scopes and unknown bases must never rebase.
    propose(0,claims[0]['id'],'old','release',tasks[0],want='stale')
    propose(1,base,'strict','claim',common['task'],want='stale',scope='--at')
    propose(1,'f'*64,'fork','claim',common['task'],want='stale')
    propose(0,base,'partial','claim',tasks[0][:6],want='invalid_scope')
    propose(0,base,'bad','note','Global change',want='invalid_scope')
    cur=json.loads(run('list','--json'))['head']
    propose(1,cur,'mismatch','release',tasks[0],want='rejected')
    assert json.loads(run('list','--json'))['head']==cur
    race=wave(lambda i: propose(i,cur,'race','claim',common['task'],want=None))
    assert sum(r.get('event')=='claim' for r in race)==1
    assert sum(r.get('code')=='stale' for r in race)==n-1
    print(f'One contested task: 1 winner, {n-1} stale proposals.')
    before=json.loads(run('list','--json'))['head']
    decision=json.loads(run('decision','Pause work pending new fixture rules'))
    wave(lambda i: propose(i,before,'blocked','release',tasks[i],want='stale'))
    assert json.loads(run('list','--json'))['head']==decision['id']
    print(f'Project decision stopped all {n} stale workers.')
    assert len(run('read').splitlines())==3*n+4
    print(run('verify'))
