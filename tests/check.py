"""End-to-end tests with disposable local files only. Python 3.10+."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
import fcntl
import hashlib
import json
import os
import subprocess as sp
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BINS = [Path(s).resolve() for s in sys.argv[1:]] or [
    ROOT / 'bin' / name for name in ('rattletassk','rattletassk-rust')]
LOG = Path('project.jsonl')


def run(binary, *args, ok=True):
    before = LOG.read_bytes() if LOG.exists() else None
    p = sp.run([binary, *args], capture_output=True, timeout=12)
    if ok:
        assert p.returncode == 0, (args,p.stderr)
    else:
        assert p.returncode == 1, (args, p.returncode, p.stderr)
        assert (LOG.read_bytes() if LOG.exists() else None) == before, args
    return p.stdout if ok else p.stderr


def encode(e):
    body = json.dumps({k:v for k,v in e.items() if k != 'id'},
                      ensure_ascii=False, separators=(',',':'))[:-1].encode()
    return body + b',"id":"' + hashlib.sha256(body).hexdigest().encode() + b'"}\n'


def independent_check():
    head = 'root'
    seen = set()
    for i,line in enumerate(LOG.read_bytes().splitlines(keepends=True),1):
        e = json.loads(line)
        assert e['prev']==head and e['seq']==i and e['request'] not in seen
        assert encode(e)==line
        seen.add(e['request'])
        head = e['id']


def suite(a,b):
    def add(*args):
        return json.loads(run(a,'--by','sky',*args))
    run(a,'verify',ok=False)
    run(a,'init',' ',ok=False)
    init = add('--request','first','init','Example')
    run(a,'init','Replacement',ok=False)
    title='A "quote", commas, \\path\nnew\tline\r π 🛰'
    proposal = ['--at',init['id'],'--request','one','create',title]
    c = add(*proposal)
    key = c['task']
    assert c['text']==title
    add('decision','No server required')
    assert add(*proposal)==c and LOG.read_bytes().count(b'"request":"one"')==1
    run(a,'--by','sky','--request','one','create','other',ok=False)
    assert b'stale' in run(b,'--at',c['id'],'note','late',ok=False)
    run(a,'claim','a',ok=False)
    run(a,'claim','not-a-task',ok=False)
    run(b,'--by','sam','claim',key[:6])
    run(a,'--by','sky','complete',key,'false claim',ok=False)
    run(b,'--by','sam','release',key)
    add('claim',key)
    add('update',key,'Reproduced the problem')
    run(a,'--by','sky','complete',key,'',ok=False)
    add('complete',key,'test build 4')
    run(b,'claim',key,ok=False)
    add('reopen',key,'Build 5 regression')
    assert b'\topen\t' in run(b,'list')
    assert run(a)==run(b,'read')==LOG.read_bytes()
    assert run(a,'since',c['id'])==run(a,'read','2')
    run(a,'since','0'*64,ok=False)
    run(a,'--at',c['id'],'verify',ok=False)
    assert run(b,'read','2')==b''.join(LOG.read_bytes().splitlines(True)[2:])
    assert len(run(b,'history',key[:3]).splitlines())==7
    independent_check()
    print(a.name, 'PASS lifecycle, Unicode/escaping, CAS, retry, receipts, history and independent SHA-256')

    original = LOG.read_bytes()
    lines = original.splitlines(True)
    last = json.loads(lines[-1])
    # Syntactically correct, freshly hashed events with bad semantics must still fail.
    for changes in [dict(prev='0'*64),dict(seq=999),dict(request='one'),dict(event='claim')]:
        LOG.write_bytes(b''.join(lines[:-1])+encode({**last,**changes}))
        run(b,'verify',ok=False)
        run(a,'note','blocked',ok=False)
    LOG.write_bytes(original.replace(b'Example',b'ExampLe'))
    run(a,'verify',ok=False)
    LOG.write_bytes(original+b'invalid\n')
    run(a,'repair-tail','--at',last['id'],ok=False)
    LOG.write_bytes(original)
    # Kill a cooperating mock writer after writing a partial UTF-8 record.
    child = sp.Popen([sys.executable,'-c',
        "import fcntl,time; f=open('project.jsonl','ab',buffering=0); "
        "fcntl.flock(f,fcntl.LOCK_EX); f.write(b'{\\x22bad\\xe2'); print('ready',flush=True); time.sleep(8)"],
        stdout=sp.PIPE)
    assert child.stdout.readline()==b'ready\n'
    child.kill()
    child.wait()
    run(a,'verify',ok=False)
    run(a,'note','do not overwrite',ok=False)
    run(a,'repair-tail','--at',init['id'],ok=False)
    run(b,'repair-tail','--at',last['id'])
    assert LOG.read_bytes()==original
    assert next(Path('.').glob('*.tail-*')).read_bytes()==b'{"bad\xe2'
    # Confirm the writer waits while another process holds the log lock.
    with LOG.open('rb') as held:
        fcntl.flock(held,fcntl.LOCK_EX)
        p=sp.Popen([a,'note','unblocked'],stdout=sp.PIPE)
        time.sleep(.1)
        assert p.poll() is None
    assert p.wait(timeout=5)==0
    print(a.name,'PASS divergence, corruption, killed writer, tail backup and lock blocking')

    def race(i):
        return sp.run([BINS[i%len(BINS)],'--by',f'agent{i}','claim',key],capture_output=True,timeout=10)
    with ThreadPoolExecutor(50) as pool:
        results=list(pool.map(race, range(50)))
    assert sum(p.returncode==0 for p in results)==1
    assert sum(p.returncode==1 and b'owner' in p.stderr for p in results)==49
    independent_check()
    assert run(a,'verify')==run(b,'verify')
    print(a.name,'PASS 50 contenders, one accepted claim and 49 rejected')

    # Force a shared prefix, independent of RNG.
    e1 = {**c, 'task':'abc'+'1'*29}
    e2 = {**c, 'task':'abc'+'2'*29, 'prev':json.loads(encode(e1))['id'], 'seq':3, 'request':'two'}
    LOG.write_bytes(lines[0]+encode(e1)+encode(e2))
    assert b'ambiguous' in run(b,'claim','abc',ok=False)
    add('claim','abc1')
    independent_check()
    print(a.name,'PASS ambiguous IDs rejected')


for n,exe in enumerate(BINS):
    with TemporaryDirectory() as d:
        os.chdir(d)
        suite(exe,BINS[(n+1)%len(BINS)])
        os.chdir(ROOT)
