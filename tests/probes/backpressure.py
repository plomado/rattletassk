"""Exercise stderr backpressure without filling storage or blocking another project."""
import fcntl, json, os, resource, subprocess as sp, sys, tempfile, time
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
def need(ok,why):
    if not ok:
        print('FAIL',why)
        sys.exit(1)

def test(compact):
    with tempfile.TemporaryDirectory() as d:
        def run(*args, **kw):
            return sp.run([cli,*args],cwd=d,stdout=sp.PIPE,timeout=3,**kw)
        def save(*args):
            r=run(*args)
            r.check_returncode()
            return json.loads(r.stdout)
        path=Path(d)/'project.jsonl'
        boot=['--agent','pat','--at','root','--request','boot','init','Pipe test']+(['--compact'] if compact else [])
        limit=lambda:resource.setrlimit(resource.RLIMIT_NOFILE,(4,4))
        failure=run(*boot,stderr=sp.PIPE,preexec_fn=limit)
        saved=path.read_bytes()
        again=run(*boot,stderr=sp.PIPE)
        need(again.returncode==0 and json.loads(again.stderr)['code']=='replayed' and path.read_bytes()==saved,
             'directory failure repeated init')
        missing=failure.returncode!=1 or b'open project directory' not in failure.stderr or b'original request key' not in failure.stderr
        task=save('create','Compare two restore attempts')['task']
        last=save('--by','pat','claim',task)['id']
        cases=[('stale',['--agent','sam','--at','root','--request','x','note','Read the new handoff first.']),
               ('rejected',['--agent','sam','--at',last,'--request','x','claim',task]),
               ('needs_detail',['--agent','sam','--at',last,'--request','x','create','Fix bug']),
               ('Only the current owner',['--by','sam','complete',task,'Two files verified.']),
               ('no unfinished tail',['repair-tail','--at',last]),
               ('unfinished tail',['note','Partial record']),
               ('random device',['create','Try the second disk']),
               ('invalid UTF-8',['note','Unreadable record']),
               ('line 4',['note','Corrupt record'])]
        before=path.read_bytes()
        for reason,cmd in cases:
            suffix={'unfinished tail':b'{"v":','invalid UTF-8':b'\xff\n','line 4':b'{}\n'}.get(reason,b'')
            path.write_bytes(before+suffix)
            r,w=os.pipe()
            cap=fcntl.fcntl(w,fcntl.F_GETPIPE_SZ)
            assert os.write(w,b'z'*cap)==cap
            with sp.Popen([cli,*cmd],cwd=d,stderr=w,stdout=sp.PIPE,preexec_fn=limit if reason=='random device' else None) as child:
                os.close(w)
                try:
                    for _ in range(300):
                        if child.poll() is not None:
                            raise AssertionError('expected refusal '+reason)
                        if 'pipe' in Path(f'/proc/{child.pid}/wchan').read_text():
                            break
                        time.sleep(.01)
                    else:
                        raise AssertionError('no diagnostic wait')
                    with path.open('rb') as handle:
                        try:
                            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
                        except BlockingIOError:
                            need(False,reason+' blocked another writer behind stderr')
                    if not suffix:
                        need(run('verify').returncode==0,'another reader could not replay')
                    assert os.read(r,cap)==b'z'*cap
                    msg=os.read(r,4096).decode()
                    need(child.wait(3)==1 and reason in msg and path.read_bytes()==before+suffix,reason+' changed bytes or diagnostic')
                finally:
                    os.close(r)
                    if child.poll() is None:
                        child.kill()
                        child.wait()
        path.write_bytes(before)
        args=['--agent','pat','--at',last,'--request','reply','note','Keep both copies for a second test.']
        with open('/dev/full','wb') as sink:
            p=run(*args,stderr=sink,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_CORE,(0,0)))
        need(p.returncode==1,'lost feedback must return clean failure, no panic')
        need(not missing,'lost original key guidance after init directory failed')
        receipt=path.read_bytes()
        retry=run(*args,stderr=sp.PIPE)
        need(retry.returncode==0 and json.loads(retry.stderr)['code']=='replayed' and retry.stdout==p.stdout
             and path.read_bytes()==receipt,'lost diagnostic duplicated an accepted event')
        frames=b'["story"]\n["write","sam","H1","try","create","Fix bug"]\n["story"]\n'
        response=run('session',input=frames,stderr=sp.PIPE)
        need(response.returncode==0 and [json.loads(x)['code'] for x in response.stdout.splitlines()]==
             ['snapshot','needs_detail','snapshot'] and path.read_bytes()==receipt,'session lost refusal or wrote through it')
for packed in (False,True):
    test(packed)
print('PASS both formats release refused writers before diagnostics and recover lost coaching once')
