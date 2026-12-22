"""Linux. Kill the actual lock owner during an append with live CLI waiters."""
import fcntl, json, os, select, subprocess as sp, sys, tempfile, time
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
def run(*args):
    return sp.check_output([cli,*args],cwd=d,timeout=10)

with tempfile.TemporaryDirectory() as base:
    cut=Path(base)/'cut'
    sp.run(['cc',Path(__file__).with_name('cut.c'),'-o',cut],check=True)
    for fmt in ([],['--compact']):
        for count in (0,51):
            with tempfile.TemporaryDirectory() as d:
                log=Path(d)/'project.jsonl'
                run('init','Locked rehearsal',*fmt)
                task=json.loads(run('create','Restore file before erasing the original.'))
                head=task['id']
                claim=('--by','pat','--at',head,'--request','once','claim',task['task'])
                competing=('--by','lee','--at',head,'--request','two','claim',task['task'])
                before=log.read_bytes()
                waiters=[]
                writer=sp.Popen([cut,'hold-write',str(count),cli,*claim],cwd=d,stdin=sp.PIPE,
                                stdout=sp.PIPE,stderr=sp.PIPE)
                try:
                    assert select.select([writer.stderr],[],[],10)[0]
                    line=writer.stderr.readline()
                    assert line.startswith(b'locked '),line
                    with log.open('rb') as f:
                        try:
                            fcntl.flock(f,fcntl.LOCK_SH|fcntl.LOCK_NB)
                        except BlockingIOError:
                            pass
                        else:
                            raise AssertionError('writer did not own an exclusive lock')
                    for cmd in [('verify',),claim,competing,('story',),claim]:
                        waiters.append(sp.Popen([cli,*cmd],cwd=d,stdout=sp.PIPE,stderr=sp.PIPE))
                    # All waiters have opened this file. None can return yet.
                    for waiter in waiters:
                        end=time.monotonic()+10
                        while not any(os.path.realpath(fd)==str(log)
                                      for fd in Path(f'/proc/{waiter.pid}/fd').iterdir()):
                            assert waiter.poll() is None and time.monotonic()<end
                    assert all(p.poll() is None for p in waiters)
                    assert writer.communicate(b'K',timeout=10)==(b'',b'') and writer.returncode==0
                    results=[p.communicate(timeout=10) for p in waiters]
                    codes=[p.returncode for p in waiters]
                finally:
                    for p in [writer]+waiters:
                        if p.poll() is None:
                            p.kill()
                            p.wait()
                if count:
                    assert codes==[1]*5 and all(not out and b'unfinished tail' in err for out,err in results)
                    damaged=log.read_bytes()
                    assert damaged.startswith(before) and len(damaged)==len(before)+count
                    run('repair-tail','--at',head)
                    backup,=Path(d).glob('*.tail-*')
                    assert backup.read_bytes()==damaged[len(before):] and log.read_bytes()==before
                else:
                    assert codes==[0,0,1,0,0] and b'stale' in results[2][1]
                    assert results[1][0]==results[4][0]==run(*claim)
                assert run(*claim)==run(*claim)
                assert log.read_bytes().startswith(before)
                assert run('verify').startswith(b'OK 3 ')
                assert json.loads(run('list','--json'))['tasks'][0]['owner']=='pat'
                print('PASS',fmt or 'v1','short write' if count else 'complete write',
                      'SIGKILL released kernel lock, five waiters, one durable claim')
