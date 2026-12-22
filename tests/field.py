"""Disposable Linux field trials. Arguments: current, prior session build, 0.2.0."""
import ctypes as c
import errno
import json
import os
from pathlib import Path
import pty
import select
import subprocess as sp
import sys
import tempfile
import time

current, previous, released = map(lambda x: Path(x).resolve(), sys.argv[1:])
def call(*args, exe=current, ok=True, **kw):
    r = sp.run([exe,*args],cwd=d,text=True,capture_output=True,timeout=10,**kw)
    assert (r.returncode==0)==ok,(args[:3],r.returncode,r.stderr[:220])
    return r.stdout if ok else r.stderr

def event(*args, **kw):
    return json.loads(call(*args,**kw))

def status():
    return {t['task']:t for t in event('list','--json')['tasks']}

with tempfile.TemporaryDirectory() as d:
    event('init','Guest checks')
    other=event('create','Outside selection')['task']
    tasks=[event('create',f'Check badge {n}')['task'] for n in range(100)]
    held={tasks[17],tasks[91]}
    for t in tasks:
        call('--by','lee' if t in held else 'sky','claim',t)
    baseline=status()
    snap=event('list','--json')['head']
    failed={}
    for page in (tasks[:34],tasks[34:68],tasks[68:]):
        for t in page:
            args=['--agent','sky','--task-at',snap,'--request','badge.'+t,'complete',t,
                  'Compared the name and access zone on the badge with the admission list.',
                  'The name and zone matched the entry for '+t+'.']
            if t in held:
                failed[t]=event(*args,ok=False)['code']
            else:
                assert event(*args)['task']==t
    now=status()
    assert {t for t in now if now[t]['status']=='done'}==set(tasks)-held
    assert all(now[t]==baseline[t] for t in held|{other})
    print('H029',98,failed,'outside unchanged')

with tempfile.TemporaryDirectory() as d:
    event('init','Review print proofs')
    tasks=[event('create',f'Proof {n}')['task'] for n in range(50)]
    for t in tasks[:48]:
        call('--by','lee' if t in tasks[45:] else 'sky','claim',t)
    def complete(t,ok=True):
        return call('--by','sky','--at',event('list','--json')['head'],'--request','proof.'+t,
                    'complete',t,'Compared the trim marks and confirmed a 3 mm bleed.',ok=ok)
    for t in tasks[:48]:
        complete(t,t not in tasks[45:])
    rows=status()
    groups=[[t for t in rows if pred(rows[t])] for pred in
            (lambda r:r['status']=='done',lambda r:r['owner']=='lee',lambda r:r['status']=='open')]
    assert list(map(len,groups))==[45,3,2] and len(rows)==50
    for t in tasks[45:]:
        if t in tasks[45:48]:
            call('--by','lee','release',t)
        call('--by','sky','claim',t)
        complete(t)
    assert sum(r['status']=='done' for r in status().values())==50
    assert len([e for e in map(json.loads,call('read').splitlines()) if e['event']=='complete'])==50
    print('H077 45 done, 3 refused, 2 unsent. Reconciled to 50 unique completions.')
    a,b,z=tasks[:3]
    call('decision',f'Print proof {b} depends on corrected image {a}. Other images stand.')
    for t in (a,b):
        call('reopen',t,'Image was rejected for incorrect contrast. Recheck the dependent proof.')
    assert {t for t,v in status().items() if v['status']=='open'}=={a,b}
    assert '3 mm bleed' in call('history',a)
    before=call('history',z)
    call('update',a,'Replaced the image with a higher contrast scan.')
    for t in (a,b):
        call('claim',t)
        call('complete',t,'Checked the replacement scan against the signed proof.')
    assert call('history',z)==before and '3 mm bleed' in call('history',a)
    print('H071 two explicit reopenings, earlier evidence preserved.')
    reads=[sp.Popen([current,'history',t],cwd=d,stdout=sp.PIPE) for t in (a,b,z)]
    for p,t in zip(reversed(reads),(z,b,a)):
        data=p.communicate(timeout=5)[0]
        assert p.returncode==0 and {e['task'] for e in map(json.loads,data.splitlines())}=={t}
    base=event('list','--json')['head']
    call('--at',base,'reopen',a,'Correction. Check proof A against the March edition.')
    call('--at',base,'reopen',b,'Out of date',ok=False)
    assert 'March edition' in call('history',a) and status()[b]['status']=='done'
    print('H022 reversed responses preserved IDs, stale write rejected.')

with tempfile.TemporaryDirectory() as d:
    call('init','Archive')
    call('create','é'*32768)
    path=Path(d)/'project.jsonl'
    good=path.read_bytes()
    for suffix in (good.splitlines(keepends=True)[-1],b'{"v":1}\n',b'{"v":1'):
        path.write_bytes(good+suffix)
        print('H016',call('verify',ok=False)[:90].strip())
        call('note','Do not append',ok=False)
        assert path.read_bytes()==good+suffix
    path.write_bytes(good)
    call('create','é'*32768+'a',ok=False)
    assert path.read_bytes()==good and call('verify').startswith('OK 2 ')

with tempfile.TemporaryDirectory() as tmp:
    for name,rule in [('Oak','Use day first.'),('Elm','Use month first.')]:
        d=Path(tmp)/name
        d.mkdir()
        call('init',name)
        call('decision',rule)
    for name,word,other in [('Oak','day first','month first'),('Elm','month first','day first')]:
        d=Path(tmp)/name
        for agent in ('sky','lee'):
            story=call('--agent',agent,'story')
            assert word in story and other not in story
    print('H078 fresh agents see only the current project decision.')

# Apply a reversible-by-exit filter to individual children only.
lib=c.CDLL('libseccomp.so.2')
lib.seccomp_init.restype=c.c_void_p
lib.seccomp_rule_add.argtypes=[c.c_void_p,c.c_uint32,c.c_int,c.c_uint]
lib.seccomp_load.argtypes=[c.c_void_p]
def deny():
    ctx=lib.seccomp_init(0x7fff0000)
    for name in (b'socket',b'connect'):
        number=lib.seccomp_syscall_resolve_name(name)
        if number<0 or lib.seccomp_rule_add(ctx,0x50000|errno.ENETDOWN,number,0):
            os._exit(96)
    if lib.seccomp_load(ctx):
        os._exit(97)

with tempfile.TemporaryDirectory() as d:
    event('init','Itinerary')
    saved=event('note','Meet at 81 Grove St')
    original=Path(d,'project.jsonl').read_bytes()
    assert 'Network is down' in call('-c','import socket;socket.socket()',exe=sys.executable,ok=False,preexec_fn=deny)
    time.sleep(1)
    assert '81 Grove St' in call('story',preexec_fn=deny)
    n=event('read','1',preexec_fn=deny)
    assert n==saved and time.time()>=saved['at']
    print('H041 blocked socket control. Age in seconds',int(time.time())-n['at'])
    def measure(p):
        stat=Path(f'/proc/{p.pid}/stat').read_text().split()
        return sum(map(int,stat[13:15])),int(stat[23])*os.sysconf('SC_PAGE_SIZE')//1024
    for exe in (previous,current):
        for offline in (False,True):
            with sp.Popen([exe,'session'],stdin=sp.PIPE,stdout=sp.PIPE,cwd=d,
                          preexec_fn=deny if offline else None) as p:
                p.stdin.write(b'["story"]\n')
                p.stdin.flush()
                assert b'81 Grove St' in p.stdout.readline()
                start,rss=measure(p)
                time.sleep(5)
                end,final=measure(p)
                print('H040',exe.parent.parent.name,offline,'ticks',end-start,'KiB',rss,final,Path(f'/proc/{p.pid}/wchan').read_text())
                p.communicate(timeout=3)
    assert Path(d,'project.jsonl').read_bytes()==original

# Use an interactive Bash on a real pseudo-terminal, including prompt return.
for exe in (released,current):
    with tempfile.TemporaryDirectory() as d:
        event('init','Photos',exe=released)
        t=event('create','Restore test',exe=released)['task']
        pid,fd=pty.fork()
        if pid==0:
            os.chdir(d)
            os.execve('/bin/bash',['bash','--norc','--noprofile','-i'],
                      dict(PATH='/usr/bin:/bin',PS1='test> ',TERM='dumb',USER='sky',rt=str(exe)))
        def prompt():
            buf=b''
            while not buf.endswith(b'test> '):
                assert select.select([fd],[],[],5)[0],buf
                buf+=os.read(fd,65536)
            return buf
        prompt()
        for cmd in ['claim '+t,'update '+t+' "Two files opened."','complete '+t+' "Both passed."',
                    'reopen '+t+' "Third file failed."','create "Retry third photo"']:
            os.write(fd,('"$rt" '+cmd+'\n').encode())
            assert b'"seq":' in prompt()
        os.write(fd,b'exit\n')
        assert os.waitpid(pid,0)[1]==0
        os.close(fd)
        assert status()[t]['status']=='open' and call('verify').startswith('OK 7 ')
        print('H012 H031',call('--version',exe=exe).strip(),'5 commands, 5 prompt returns, OK 7')
