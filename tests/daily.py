"""Linux field comparison. Run with 0.2.0, a prior session build, and the new candidate."""
import ctypes as c
import errno, json, os, subprocess as sp, sys, tempfile, time
from pathlib import Path

expected_version = "rattletassk " + (Path(__file__).resolve().parents[1]/"VERSION").read_text().strip()

workflow_only=sys.argv[1:2]==['--workflow']
if workflow_only:
    del sys.argv[1]
released, prior, current = [Path(p).resolve() for p in sys.argv[1:]]
assert [sp.check_output([p,'--version'],text=True).strip() for p in (released,current)] == ['rattletassk 0.2.0',expected_version]
def invoke(cli, cwd, *args, fail=False):
    p=sp.run([cli,*args],cwd=cwd,capture_output=True,text=True,timeout=10)
    assert bool(p.returncode)==fail,(args,p.stderr)
    return p.stderr if fail else p.stdout

def daily():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        def seed(*args):
            return json.loads(invoke(released,root,*args))
        seed('init','Photos')
        task=seed('create','Restore photo 183 before erasing the source disk.')['task']
        seed('--by','pat','claim',task)
        seed('--by','pat','update',task,'The first restore failed after two other files opened.')
        seed('decision','Keep the source disk until a second independent copy restores.')
        original=(root/'project.jsonl').read_bytes()
        for cli in (released,current):
            d=root/str(len(list(root.iterdir())))
            d.mkdir()
            log=d/'project.jsonl'
            log.write_bytes(original)
            calls=[]
            def call(*args,**kw):
                calls.append(args)
                return invoke(cli,d,*args,**kw)
            story=call('story')
            assert task in story and 'second independent copy' in story
            base=story.splitlines()[-1].split()[-1]
            def write(actor,key,op,*args):
                nonlocal base
                row=json.loads(call('--by',actor,'--at',base,'--request',key,op,task,*args))
                assert row['prev']==base and row['task']==task
                base=row['id']
            write('pat','pat.out','release')
            assert 'second independent copy' in call('story')
            write('sam','sam.in','claim')
            before=log.read_bytes()
            call('--by','pat','complete',task,'A different worker now owns this task.',fail=True)
            assert log.read_bytes()==before
            write('sam','restore','update','Photo 183 opened from copy one. Copy two remains untested.')
            write('sam','restore2','complete','Restored photo 183 from both independent drives. Both file digests matched the source.')
            write('sam','recheck','reopen','The second drive disconnected. Repeat the restore after reconnecting.')
            rows=json.loads(call('list','--json'))['tasks']
            assert len(rows)==1 and rows[0]['task']==task and rows[0]['status']=='open'
            history=list(map(json.loads,call('history',task).splitlines()))
            assert [e['event'] for e in history]==['create','claim','update','release','claim','update','complete','reopen']
            assert call('verify').strip()==f'OK 10 {base}'
            assert log.read_bytes().startswith(original)
            assert invoke(released,d,'read')==invoke(current,d,'read')
            print('daily',cli,len(calls),'steps, 5 mutations, 1 ownership refusal, OK 10 and identical rollback read')

def offline():
    lib=c.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype=c.c_void_p
    lib.seccomp_rule_add.argtypes=[c.c_void_p,c.c_uint32,c.c_int,c.c_uint]
    lib.seccomp_load.argtypes=[c.c_void_p]
    ctx=lib.seccomp_init(0x7fff0000)
    for name in (b'socket',b'connect'):
        if lib.seccomp_rule_add(ctx,0x50000|errno.ENETDOWN,lib.seccomp_syscall_resolve_name(name),0):
            os._exit(96)
    if lib.seccomp_load(ctx):
        os._exit(97)

def sample(pid):
    root=Path('/proc')/str(pid)
    info=dict(line.split(':',1) for line in (root/'status').read_text().splitlines())
    sched=list(map(int,(root/'schedstat').read_text().split()))
    return sched[0],sched[2],int(info['voluntary_ctxt_switches']),int(info['nonvoluntary_ctxt_switches']),int(info['VmRSS'].split()[0]),(root/'wchan').read_text()

def profile():
    with tempfile.TemporaryDirectory() as d:
        invoke(current,d,'init','Offline restore')
        control=sp.run([sys.executable,'-c','import socket;socket.socket()'],preexec_fn=offline,capture_output=True)
        assert b'Network is down' in control.stderr
        for state in ('online','offline'):
            processes=[]
            try:
                for cli in (prior,current):
                    p=sp.Popen([cli,'session'],cwd=d,stdin=sp.PIPE,stdout=sp.PIPE,
                               preexec_fn=offline if state=='offline' else None)
                    processes.append(p)
                    p.stdin.write(b'["story"]\n')
                    p.stdin.flush()
                    assert json.loads(p.stdout.readline())['code']=='snapshot'
                time.sleep(1)
                start=[sample(p.pid) for p in processes]
                time.sleep(15)
                end=[sample(p.pid) for p in processes]
                for cli,p,a,b in zip((prior,current),processes,start,end):
                    delta=[y-x for x,y in zip(a[:4],b[:4])]
                    print('idle',state,cli,'CPU ns, scheduler runs, voluntary, involuntary',delta,'RSS KiB',a[4],b[4],a[5],b[5])
                    assert delta==[0]*4 and a[4]==b[4] and 'pipe' in b[5]
                    out,_=p.communicate(b'["story"]\n',timeout=5)
                    assert not p.returncode and json.loads(out)['code']=='snapshot'
            finally:
                for p in processes:
                    if p.poll() is None:
                        p.kill()
                        p.wait()
def disconnect():
    # A partial frame at EOF must never become a write or survive for a new client.
    with tempfile.TemporaryDirectory() as d:
        control=sp.run([sys.executable,'-c','import socket;socket.socket()'],preexec_fn=offline,capture_output=True)
        assert b'Network is down' in control.stderr
        invoke(current,d,'init','Offline restore')
        log=Path(d)/'project.jsonl'
        before=log.read_bytes()
        for data,codes in [(b'',[]),(b'["story"]\n',['snapshot']),
                           (b'["story"]\n["write","sam","H1","lost","note","half',['snapshot','invalid'])]:
            p=sp.run([current,'session'],cwd=d,input=data,preexec_fn=offline,capture_output=True,timeout=10)
            assert p.returncode==0 and [json.loads(x)['code'] for x in p.stdout.splitlines()]==codes,p
            assert log.read_bytes()==before
        # Wait for the worker to consume a partial next frame, then kill it
        # with stdin still open. A fresh session must see only the durable prefix.
        import fcntl, termios, array, signal, select
        with sp.Popen([current,'session'],cwd=d,stdin=sp.PIPE,stdout=sp.PIPE,
                      stderr=sp.PIPE,preexec_fn=offline) as child:
            try:
                child.stdin.write(b'["story"]\n["write","sam","H1","lost","note","half')
                child.stdin.flush()
                assert select.select([child.stdout],[],[],10)[0]
                reply=child.stdout.readline()
                assert json.loads(reply)['code']=='snapshot'
                unread=array.array('i',[1])
                deadline=time.monotonic()+10
                while unread[0]:
                    fcntl.ioctl(child.stdin,termios.FIONREAD,unread,True)
                    if time.monotonic()>deadline:
                        raise AssertionError('partial frame never consumed')
                    if unread[0]:
                        time.sleep(.01)
            finally:
                child.kill()
                child.wait(timeout=10)
            assert child.returncode==-signal.SIGKILL and child.stdout.read()==b''
        fresh=sp.run([current,'session'],cwd=d,input=b'["story"]\n',preexec_fn=offline,
                     capture_output=True,check=True,timeout=10)
        assert fresh.stdout==reply and log.read_bytes()==before
        invoke(current,d,'--request','lost','note','Only the complete note belongs here.')
        assert log.read_bytes().startswith(before) and len(log.read_bytes().splitlines())==2
        print('PASS offline EOF and interrupted session left no queued write and released the project')

daily()
if workflow_only:
    disconnect()
else:
    profile()
