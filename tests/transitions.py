"""Compare historical writes, current CLI transitions and re-digested replay."""
from pathlib import Path
import base64, hashlib, json, subprocess as sp, sys, tempfile

cli,old,prior=(Path(x).resolve() for x in sys.argv[1:4])
def call(exe,*args,ok=True):
    p=sp.run([exe,*args],capture_output=True,cwd=tmp,timeout=12)
    assert p.returncode==int(not ok), (p.args,p.returncode,p.stderr[:120])
    if not ok:
        assert not p.stdout and p.stderr
    return p.stdout

def wire(row,compact):
    def encode(x):
        return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
    row=dict(row)
    row['id']=hashlib.sha256(encode(row)[:-1]).hexdigest()
    if compact:
        row['v']=2
        for k in ('id','task','prev'):
            row[k]=base64.urlsafe_b64encode(bytes.fromhex(row[k])).decode().rstrip('=')
    return encode(row)+b'\n'

for writer,fmt in ((old,[]),(prior,['--compact'])):
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/'project.jsonl'
        def seed(*args):
            return json.loads(call(writer,'--by','alex',*args))
        seed('init','Restore cards',*fmt)
        tid=seed('create','Keep the original until two restores pass.')['task']
        yes=no=0
        for n,(status,step) in enumerate([
            ('open',()),('claimed',('claim',tid)),('open',('release',tid)),
            ('claimed',('claim',tid)),('done',('complete',tid,'Both files opened.')),
            ('open',('reopen',tid,'Card B failed to mount.'))]):
            if step:
                seed(*step)
            before=log.read_bytes()
            raw=call(writer,'read')
            assert call(cli,'read')==raw
            last=json.loads(raw.splitlines()[-1])
            owner='alex' if status=='claimed' else ''
            for who in ('alex','lee'):
                allowed={
                    'claim':status=='open',
                    'release':owner==who,
                    'update':status!='done',
                    'complete':owner==who,
                    'reopen':status=='done',
                }
                for op,valid in allowed.items():
                    reason=[] if op in ('claim','release') else ['Test on a second reader.']
                    args=['--by',who,'--at',last['id'],'--request','test',op,tid,*reason]
                    accepted=call(cli,*args,ok=valid)
                    if valid:
                        yes+=1
                        record=json.loads(accepted)
                        assert record['by']==who and record['task']==tid and record['event']==op
                        assert call(cli,*args)==accepted and call(writer,'read')==raw+accepted
                        assert log.read_bytes()==before+wire({k:v for k,v in record.items() if k!='id'},fmt)
                        log.write_bytes(before)
                    else:
                        no+=1
                        assert log.read_bytes()==before
                    # Same event, generated independently with a clock earlier than the prior event.
                    proposal=dict(v=1,seq=last['seq']+1,prev=last['id'],at=1,by=who,
                                  request='test',event=op,task=tid,text=''.join(reason))
                    data=before+wire(proposal,fmt)
                    log.write_bytes(data)
                    if valid:
                        assert call(cli,'read')==raw+wire(proposal,False)
                        view=json.loads(call(cli,'list','--json'))['tasks'][0]
                        after={'claim':'claimed','release':'open','update':status,
                               'complete':'done','reopen':'open'}[op]
                        assert view['status']==after and view['owner']==(who if op=='claim' else owner if op=='update' else '')
                        assert view['last']==last['seq']+1 and view['created']==2
                        assert call(cli,*args)==wire(proposal,False)
                    else:
                        for cmd in [('verify',),('story',),('read',),('history',tid),('note','Never append')]:
                            call(cli,*cmd,ok=False)
                    assert log.read_bytes()==data
                    log.write_bytes(before)
        print('PASS',fmt or 'v1',yes,'allowed and',no,'refused transitions on append and replay, earlier clock, owner and retry checks')
