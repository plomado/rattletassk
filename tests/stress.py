"""Adversarial Linux field checks. Only disposable logs are mutated."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import base64, fcntl, json, os, signal, subprocess as sp, sys, tempfile, time
from statistics import median
sys.path.insert(0,str(Path(__file__).parent))
from bench import generate

cli,old=map(lambda p:Path(p).resolve(),sys.argv[1:3])
def run(*args,exe=cli,ok=True,**kw):
    p=sp.run([exe,*args],cwd=d,stdout=sp.PIPE,stderr=sp.PIPE,timeout=45,**kw)
    if ok is not None:
        assert (p.returncode==0)==ok,(args[:2],p.returncode,p.stderr[:160])
    return p

def put(*args,**kw):
    return json.loads(run(*args,**kw).stdout)

def torn(compact):
    init=put('--request','i','init','Copy review',*(['--compact'] if compact else []))
    base=log.read_bytes()
    args=['--agent','amy','--at',init['id'],'--request','u1','note','Track a missing copy. 🐦 Verified metadata, awaiting restore.']
    first=run(*args)
    record=log.read_bytes()[len(base):]
    # The cut can split a UTF-8 character or stop just before the LF.
    for cut in range(1,len(record)):
        fragment=record[:cut]
        log.write_bytes(base+fragment)
        need=run('verify',ok=False)
        assert b'unfinished tail' in need.stderr
        run(*args,ok=False)
        run('repair-tail','--at','root',ok=False)
        assert log.read_bytes()==base+fragment
        run('repair-tail','--at',init['id'])
        backup,=d.glob('project.jsonl.tail-*')
        assert backup.read_bytes()==fragment and log.read_bytes()==base
        backup.unlink()
        receipt=run(*args)
        assert receipt.stdout==run(*args).stdout
        assert run('verify').stdout.startswith(b'OK 2 ')
    print('v',1+compact,'cuts checked',len(record)-1)
    log.write_bytes(base+record)
    assert first.stdout==run(*args).stdout
    stable=log.read_bytes()
    for malformed in [b'{"v":3,"seq":3}\n',b'{"v":2}\n',b'null\n',b'\xff\n',record,b'{}\ntruncated']:
        log.write_bytes(stable+malformed)
        for cmd in [('verify',),('note','Never write through bad data'),('repair-tail','--at',json.loads(first.stdout)['id'])]:
            run(*cmd,ok=False)
        assert log.read_bytes()==stable+malformed
    log.write_bytes(stable)
    if compact:
        run('verify',exe=old,ok=False)
        run('note','Old writer',exe=old,ok=False)
        assert log.read_bytes()==stable
        export=run('read').stdout
        assert export.startswith(b'{"v":1,')
        log.write_bytes(base+export.splitlines(keepends=True)[1])
        run('verify',ok=False)
        log.write_bytes(export)
    assert run('verify',exe=old).stdout==run('verify').stdout
    put('note','Older reader resumes',exe=old)
    assert run('read',exe=old).stdout==run('read').stdout
    print('schema boundaries and older writer passed')

def concurrent(compact):
    with ThreadPoolExecutor(max_workers=24) as workers:
        def wave(args):
            return list(workers.map(lambda a:run(*a,ok=None),args))
        init=['--agent','sky','--at','root','--request','boot','init','Photos']+(['--compact'] if compact else [])
        results=wave([init]*64)
        assert all(r.returncode==0 for r in results) and len({r.stdout for r in results})==1
        assert json.loads(results[0].stdout)['seq']==1
        tasks=[put('create','Restore photo '+str(n)) for n in range(96)]
        base=tasks[-1]['id']
        claims=[['--agent','w'+str(i),'--task-at',base,'--request','take.'+str(i),'claim',t['task']] for i,t in enumerate(tasks)]
        result=wave(claims+claims[::-1])
        assert all(r.returncode==0 for r in result)
        assert len({r.stdout for r in result})==96
        assert sum(json.loads(r.stderr)['code']=='accepted' for r in result)==96
        barrier=put('decision','Stop. The old disk must be retained.')['id']
        before=log.read_bytes()
        assert all(r.returncode==0 for r in wave(claims))
        assert all(r.returncode!=0 for r in wave([[*a[:5],a[5]+'.redo','update',a[7],'Restore checked.'] for a in claims]))
        assert log.read_bytes()==before
        race=wave([['--by','w'+str(i),'--at',barrier,'--request','race.'+str(i),'note','Only one accepted.'] for i in range(96)])
        assert sum(p.returncode==0 for p in race)==1
        snap=run('read').stdout.splitlines()
        assert len(snap)==195
        assert len({json.loads(r)['request'] for r in snap})==195
        # Kill before lock acquisition and after acceptance but before the consumer reads stdout.
        for accepted in (False,True):
            r,w=os.pipe()
            assert os.write(w,b'x'*fcntl.fcntl(w,fcntl.F_GETPIPE_SZ))>0
            with log.open('rb') as f:
                if not accepted:
                    fcntl.flock(f,fcntl.LOCK_EX)
                args=['--request','kill.'+str(accepted),'note','Interrupted writer']
                original=log.read_bytes()
                with sp.Popen([cli,*args],cwd=d,stdout=w,stderr=sp.PIPE) as p:
                    os.close(w)
                    try:
                        for _ in range(400):
                            wait=Path(f'/proc/{p.pid}/wchan').read_text()
                            if ('pipe' in wait if accepted else 'lock' in wait):
                                break
                            time.sleep(.005)
                        else:
                            raise AssertionError(wait)
                        p.kill()
                        assert p.wait(5)==-signal.SIGKILL
                    finally:
                        os.close(r)
            assert (log.read_bytes()!=original)==accepted
            assert run(*args).stdout==run(*args).stdout
        assert run('verify').stdout.startswith(b'OK 197 ')
        print('v',1+compact,'64 init retries, 192 claims, 96 delayed retries, 96 blocked updates, 96 strict writes, both kills passed')

def scale(n,compact=False):
    head=generate(log,n)
    if compact:
        # Encode this known canonical fixture independently of the product.
        fixture=log.with_suffix('.v1')
        log.rename(fixture)
        with fixture.open('rb') as src, log.open('wb') as dest:
            for row in src:
                e=json.loads(row)
                e['v']=2
                for key in ('id','prev','task'):
                    if e[key] and e[key]!='root':
                        e[key]=base64.urlsafe_b64encode(bytes.fromhex(e[key])).rstrip(b'=').decode()
                dest.write((json.dumps(e,separators=(',',':'))+'\n').encode())
            dest.flush()
            os.fsync(dest.fileno())
        assert run('read').stdout==fixture.read_bytes()
    print('format',1+compact,flush=True)
    length=log.stat().st_size
    def once(op):
        args={'verify':['verify'],'list':['list','--json'],'append':['--at',head,'note','Late check'],'story':['story'],'session':['session']}[op]
        start=time.monotonic_ns()
        data=run(*args,input=b'["story"]\n' if op=='session' else None).stdout
        dt=(time.monotonic_ns()-start)/1e6
        if op=='verify':
            assert data.decode().strip()==f'OK {n} {head}'
        elif op=='list':
            obj=json.loads(data)
            assert obj['head']==head and len(obj['tasks'])==n//10
        elif op=='append':
            e=json.loads(data)
            assert e['seq']==n+1 and e['prev']==head
            with log.open('r+b') as f:
                f.truncate(length)
        elif op=='story':
            assert data.endswith(('head '+head+'\n').encode()) and data.count(b'\n')==n+1
        else:
            obj=json.loads(data)
            assert len(obj['events'])==n and obj['events'][-1][0]==n
        return dt
    for op in ('verify','list','append','story','session'):
        once(op)
        samples=sorted(once(op) for _ in range(5))
        print(n,length,op,'median %.1f max %.1f ms'%(median(samples),samples[-1]),flush=True)
    # Independently measure a fresh verifier, excluding the Python driver's RSS.
    meter = """import resource, subprocess, sys
subprocess.run([sys.argv[1],'verify'],stdout=subprocess.DEVNULL,check=True,timeout=45)
print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
"""
    peak=int(sp.check_output([sys.executable,'-c',meter,cli],cwd=d,timeout=50))
    print(n,'verify peak KiB',peak,flush=True)
    run('--at',head,'decision','Pause destructive operations')
    before=log.read_bytes()
    run('--at',head,'claim',f'{2:032x}',ok=False)
    assert log.read_bytes()==before

for job in (sys.argv[3:] or ['torn','concurrent','scale']):
    for value in ((100000,250000) if job in ('scale','compact') else (False,True)):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            log=d/'project.jsonl'
            {'torn':torn,'concurrent':concurrent,'scale':scale,'compact':lambda n:scale(n,True)}[job](value)
