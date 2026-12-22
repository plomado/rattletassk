"""Drive concurrent compiled sessions against both formats. Use only disposable logs."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from features import expand

exe = Path(sys.argv[1]).resolve()

def native(folder,*args,ok=True):
    r = sp.run([exe,*args],cwd=folder,capture_output=True,timeout=20)
    assert r.returncode == int(not ok), (args,r.stderr[:300])
    return r.stdout

class Client:
    def __init__(self,folder):
        self.proc = sp.Popen([exe,'session'],cwd=folder,stdin=sp.PIPE,stdout=sp.PIPE,text=True)
        self.guides = None
        if len(sys.argv)>2:
            ack = self.send('receipts',sys.argv[2],code=None)
            assert ack['receipts']==sys.argv[2]
            self.guides = ack.get('guides')
    def send(self,*args,code='accepted'):
        self.proc.stdin.write(json.dumps(args,ensure_ascii=False)+'\n')
        self.proc.stdin.flush()
        line = self.proc.stdout.readline()
        assert line, (args,self.proc.poll())
        result = expand(json.loads(line),self.guides)
        if code:
            assert result['code'] == code, (args,result)
        return result
    def close(self):
        self.proc.stdin.close()
        assert self.proc.wait(timeout=10) == 0

def exercise(folder,compact):
    path = folder/'project.jsonl'
    init = ['write','lead','root','start','init','Review the opening night schedule']
    if compact:
        init.append('--compact')
    a, b = Client(folder), Client(folder)
    a.send('write','lead','root','start','init',code='invalid')
    a.send('write','lead','root','start','init','Preview','--wrong',code='invalid')
    assert not path.exists()
    original = a.send(*init)
    assert original['head'] == 'H1'
    b.send('since','H1',code='invalid')
    b.send('history','T1',code='invalid')
    a.send('write','lead','H1','brief','create','Fix homepage',code='needs_detail')
    text = 'Keep Saturday tickets visible when Friday sells out\nH1 and T1 stay literal. "例" \\ ✓'
    create = ['write','lead','H1','brief','create',text,'Saturday still has a working calendar button.']
    task = a.send(*create)
    assert task['head']=='H2' and task['task']=='T1' and text not in str(task)
    other = a.send('write','lead','H2','poster','create','Preserve readable prices on the poster at 375 px')
    snap = b.send('story',code='snapshot')
    assert snap['head']=='H1' and snap['events'][1][-1].startswith(text)
    assert len(snap['events'])==3 and snap['events'][-1][3]=='T2'
    assert not b.send('since','H1',code='snapshot')['events']
    base = path.read_bytes()
    # Same task, different label tables. A stale loser may not silently rebase.
    jobs = [(a,['task','ava',other['head'],'a1','claim','T1']),
            (b,['task','ben',snap['head'],'b1','claim','T1'])]
    with ThreadPoolExecutor(2) as pool:
        replies=list(pool.map(lambda pair:pair[0].send(*pair[1],code=None),jobs))
    assert sorted(x['code'] for x in replies)==['accepted','stale'], replies
    win=next(i for i,r in enumerate(replies) if r['code']=='accepted')
    winner, proposal=jobs[win]
    loser, old=jobs[1-win]
    loser.send(*old,code='stale')
    loser.send('write','other',old[2],'strict','claim','T2',code='stale')
    fresh=loser.send('task','other',old[2],'local','claim','T2')
    assert fresh['reviewSince']==old[2]
    retry=winner.send(*proposal,code='replayed')
    assert retry['head']==replies[win]['head']
    assert len(winner.send('since',retry['head'],code='snapshot')['events'])==1
    assert len(a.send('history','T1',code='snapshot')['events'])==2
    assert a.send(*create,code='replayed')['head']=='H2'
    a.send(*create[:-1],'A conflicting replacement for the acceptance test.',code='invalid')
    head = a.send('story',code='snapshot')['head']
    native(folder,'decision','Stop publication until the distributor confirms the rights')
    a.send('task','other',head,'pause','release','T2',code='stale')
    committed=path.read_bytes()
    records=native(folder,'read').splitlines(keepends=True)
    assert len(records)==6
    assert all(json.loads(x)['v']==(2 if compact else 1) for x in committed.splitlines())
    for line in records:
        assert hashlib.sha256(line.rsplit(b',"id":"',1)[0]).hexdigest()==json.loads(line)['id']
    # Equal-length fork that still contains the same tasks.
    path.write_bytes(base)
    for i in range(3):
        native(folder,'note',f'Alternate history {i}')
    a.send('since',head,code='invalid')
    a.send('write','lead',head,'fork','note','Do not write to a different chain',code='stale')
    a.close()
    b.close()
    path.write_bytes(committed+b'{"v":')
    native(folder,'verify',ok=False)
    native(folder,'repair-tail','--at',json.loads(records[-1])['id'])
    assert path.read_bytes()==committed
    assert next(folder.glob('*.tail-*')).read_bytes()==b'{"v":'
    print('PASS compact' if compact else 'PASS v1','session claims, retries, barriers, fork and tail recovery')

for compact in (False,True):
    with TemporaryDirectory() as d:
        exercise(Path(d),compact)
