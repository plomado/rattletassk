"""Disposable Linux regression and handoff scenarios, including Backlog.md reports."""
import concurrent.futures as cf
import fcntl
import json
import os
from pathlib import Path
import random
import subprocess as sp
import sys
import tempfile
import time

from bench import generate

ROOT = Path(__file__).resolve().parents[1]
BINS = [Path(x).resolve() for x in sys.argv[1:]] or [
    ROOT / 'bin' / name for name in ('rattletassk','rattletassk-rust')]
log = Path("project.jsonl")


def call(*args, ok=True, timeout=5):
    old = log.read_bytes() if not ok and log.is_file() else None
    ret = sp.run([EXE,*args], capture_output=True, timeout=timeout)
    assert ret.returncode == (0 if ok else 1), (args[:4],ret.returncode,ret.stderr[:500])
    if not ok:
        assert not ret.stdout
        if old is not None:
            assert log.read_bytes()==old
    if args and args[0]=='--agent':
        feedback = json.loads(ret.stderr)
        assert feedback['next'] and feedback['message']
        return feedback,ret.stdout
    if ok:
        assert not ret.stderr,ret.stderr
    return ret.stdout


def agent(who, head, key, *args, code="accepted"):
    hint, data = call('--agent',who,'--at',head,'--request',key,*args,
                      ok=code in ('accepted','replayed'))
    assert hint["code"]==code, (code,hint)
    if code=='accepted':
        assert json.loads(data)['id']==hint['head']
    return json.loads(data) if data else hint


def handoff():
    assert call('--agent','a','init','Sandbox',ok=False)[0]['code']=='missing_guard'
    assert not log.exists()
    h=agent('lead','root','start','init','Sandbox')['id']
    c=agent('lead',h,'next','create','Reopen workspace','Picker shows saved folder')
    t=c['task']
    # Fresh worker reads only the log, while the lead records a decision.
    snap,story=call('--agent','sky','story')
    assert b'Acceptance: Picker shows saved folder' in story and snap['head']==c['id']
    d=agent('lead',c['id'],'d1','decision','Use offline fixtures','Avoid touching real workspaces')
    fail=agent('sky',snap['head'],'claim','claim',t,code='stale')
    assert fail['head']==d['id'] and 'since' in fail['next']
    change=json.loads(call('since',snap['head']))
    assert change==d
    claim=agent('sky',change['id'],'claim','claim',t)
    h=claim['id']
    for op in [('complete',t,'done'),('complete',t,'launch','ok'),
               ('decision','Rust'),('note','commentsAppend?[]: string[]'),
               ('update',t,'working on it'),('update',t,'--status')]:
        hint=agent('sky',h,'work',*op,code='needs_detail')
        assert '?' in hint['message']
    agent('lead',h,'other','complete',t,'Ran build','Picker appeared',code='rejected')
    # A correction can reuse the key because the rejected proposal never entered the log.
    done=agent('sky',h,'work','complete',t,'Ran packaged app','Picker reopened folder')
    assert done['text'].endswith('Observed: Picker reopened folder')
    closed=log.read_bytes()
    assert json.loads(call('list','--json'))['tasks'][0]['status']=='done'
    agent('lead',done['id'],'r','reopen',t,'Picker should open','Crash on second launch')
    assert agent('sky',h,'work','complete',t,'Ran packaged app','Picker reopened folder',code='replayed')==done
    row=json.loads(call('list','--json'))['tasks'][0]
    assert row['status']=='open' and row['last']==6
    assert len(call('history',t).splitlines())==4
    # A sibling history with the same number of events must not satisfy an exact cursor.
    reopened=log.read_bytes()
    log.write_bytes(closed)
    alternate=json.loads(call('note','Other branch'))
    assert len(log.read_bytes().splitlines())==len(reopened.splitlines())
    log.write_bytes(reopened)
    call('since',alternate['id'],ok=False)
    for args in [('--at',h,'--at',json.loads(reopened.splitlines()[-1])['id']),
                 ('--request','a','--request','b'),('--by','a','--by','b')]:
        call(*args,'note','Bad option',ok=False)
    print('PASS handoff, stale head, coaching, claim owner, retry after reopen, fork, duplicate guards')


def coverage():
    original=log.read_bytes()
    Path('AGENTS.md').write_text("Keep this file byte-identical.\n")
    title='x'*310+' <!-- COMMENTS:BEGIN -->\n---\n## Comments\n🛠️'
    e=json.loads(call('create',title))
    assert e['text']==title
    for text in ('first observation','second observation'):
        call('update',e['task'],text)
    assert [json.loads(s)['text'] for s in call('history',e['task']).splitlines()]==[title,'first observation','second observation']
    call('list','--status','typo',ok=False)
    assert log.read_bytes().startswith(original)
    Path('copy').mkdir()
    child=sp.run([EXE,'list'],cwd='copy',capture_output=True)
    assert child.returncode==1 and not list(Path('copy').iterdir())
    last=generate(log,10012)
    before=log.stat()
    report=json.loads(call('list','--json'))
    assert report['total']==len(report['tasks'])==1002
    assert report['head']==last and len(set(t['task'] for t in report['tasks']))==1002
    assert all(t['created']==t['last'] for t in report['tasks'])
    for args in [('verify',),('read',),('since',last),('story',),('history',report['tasks'][-1]['task'])]:
        call(*args)
    assert log.stat().st_mtime_ns==before.st_mtime_ns
    assert Path('AGENTS.md').read_text()=="Keep this file byte-identical.\n"
    assert set(os.listdir('.'))=={'AGENTS.md','project.jsonl','copy'}
    print('PASS 1002 tasks without truncation, literal Markdown, append-only updates, read-only commands and directory isolation')


def filesystem():
    baseline=log.read_bytes()
    other=Path('other')
    log.rename(other)
    log.symlink_to(other)
    call('note','unexpected',ok=False)
    log.unlink()
    os.link(other,log)
    call('note','unexpected',ok=False)
    log.unlink()
    os.mkfifo(log)
    call('verify',ok=False,timeout=2)
    log.unlink()
    assert other.read_bytes()==baseline
    other.rename(log)
    # Hold an exclusive lock until the child has actually opened this inode.
    with log.open('rb') as locked:
        fcntl.flock(locked,fcntl.LOCK_EX)
        p=sp.Popen([EXE,'note','wrong inode'],stdout=sp.PIPE,stderr=sp.PIPE)
        for _ in range(200):
            if any(f.exists() and f.samefile(log) for f in Path(f'/proc/{p.pid}/fd').iterdir()):
                break
            time.sleep(.01)
        else:
            p.kill()
            raise AssertionError('writer did not open the log')
        log.rename(other)
        log.write_bytes(baseline)
    output,err=p.communicate(timeout=2)
    assert p.returncode==1 and not output and log.read_bytes()==other.read_bytes()==baseline,err
    # A slow pipe reader has its own snapshot and cannot stall a writer.
    p=sp.Popen([EXE,'read'],stdout=sp.PIPE,pipesize=4096)
    assert p.stdout.read(1)==baseline[:1]
    try:
        call('note','not blocked',timeout=2)
    finally:
        remainder=p.stdout.read()
        p.wait(timeout=5)
    assert remainder==baseline[1:] and p.returncode==0
    print('PASS link and FIFO rejection, replacement during lock wait, stalled reader, snapshot consistency')


def retries():
    log.unlink()
    def worker(i):
        return sp.check_output([BINS[i%len(BINS)],'--agent','one','--request','shared',
                               '--at','root','init','Retry project'],stderr=sp.DEVNULL,timeout=5)
    with cf.ThreadPoolExecutor(20) as pool:
        replies=list(pool.map(worker,range(40)))
    assert len(set(replies))==1 and log.read_bytes()==replies[0]
    base=log.read_bytes()
    h=json.loads(base)['id']
    # Every incomplete prefix must be detected, including a complete JSON object missing its LF.
    line=call('note','emoji 🚀\nnext')
    for cut in range(1,len(line)):
        log.write_bytes(base+line[:cut])
        call('verify',ok=False)
    call('repair-tail','--at',h)
    assert log.read_bytes()==base
    backup=next(Path('.').glob('*.tail-*'))
    assert backup.read_bytes()==line[:-1] and not (backup.stat().st_mode & 0o077)
    print(f'PASS 40 identical init retries, {len(line)-1} interrupted byte boundaries, restricted backup')


def lost_reply():
    base=log.read_bytes()
    head=json.loads(base.splitlines()[-1])['id']
    args=['--agent','agent','--at',head,'--request','lost','create','Recover a lost reply']
    with open('/dev/full','wb') as full:
        p=sp.run([EXE,*args],stdout=full,stderr=sp.PIPE,timeout=3)
    assert p.returncode==1 and json.loads(p.stderr)['code']=='io_error',p.stderr
    hint,receipt=call(*args)
    assert hint['code']=='replayed' and log.read_bytes()==base+receipt
    print("PASS receipt delivery failure and exactly one accepted create")


def model():
    # Independent mutable model. Compare after every accepted or rejected transition.
    generate(log,1)  # independent fixture, no tasks from earlier scenarios
    rng=random.Random(579)
    state={}
    for i in range(7):
        ev=json.loads(call('create',f'Sample {i}'))
        state[ev['task']]=('open','')
    accepted=0
    for _ in range(250):
        t=rng.choice(list(state))
        who=rng.choice(['a','b'])
        op=rng.choice(['claim','release','complete','update','reopen'])
        s,owner=state[t]
        changes={'claim': (s=='open',('claimed',who)),
                 'release':(owner==who,('open','')),
                 'complete':(owner==who,('done','')),
                 'reopen':(s=='done',('open','')),
                 'update':(s!='done',(s,owner))}
        allowed,new=changes[op]
        detail=[] if op in ['claim','release'] else ['sample observation']
        call('--by',who,op,t,*detail,ok=allowed)
        if allowed:
            accepted+=1
            state[t]=new
        view=json.loads(call('list','--json'))
        assert {r['task']:(r['status'],r['owner']) for r in view['tasks']}==state
    print(f'PASS independent model over 250 transitions ({accepted} accepted, {250-accepted} refused)')


for EXE in BINS:
    print(EXE.name,flush=True)
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        assert call('--version').decode().strip()=='rattletassk '+(ROOT/'VERSION').read_text().strip()
        assert not log.exists()
        handoff()
        coverage()
        filesystem()
        retries()
        lost_reply()
        model()
        os.chdir(ROOT)
