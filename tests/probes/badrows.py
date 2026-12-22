"""Complete but invalid events must block reads, retries and tail repair alike."""
import base64, hashlib, json, subprocess as sp, sys, tempfile
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
alphabet=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
def wire(fields,compact,extra=b''):
    def dump(row):
        return json.dumps(row,separators=(',',':'),ensure_ascii=False).encode()
    row=fields.copy()
    row['id']=hashlib.sha256(dump(row)[:-1]+extra).hexdigest()
    if compact:
        row['v']=2
        for field in ('task','prev','id'):
            row[field]=base64.urlsafe_b64encode(bytes.fromhex(row[field])).rstrip(b'=').decode()
    body,tail=dump(row).rsplit(b',"id":',1)
    return body+extra+b',"id":'+tail+b'\n'

for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as tmp:
        log=Path(tmp)/'project.jsonl'
        def run(*args,frames=None):
            return sp.run([cli,*args],input=frames,capture_output=True,cwd=tmp,timeout=10)
        def ok(*args):
            p=run(*args)
            assert p.returncode==0,p
            return p.stdout
        init=['--by','sam','--request','boot','init','Photos',*fmt]
        ok(*init)
        created=json.loads(ok('--by','sam','--request','make','create','Restore photo 183'))
        tid=created['task']
        base=log.read_bytes()
        head=created['id']
        claim=json.loads(ok('--by','sam','--request','mine','claim',tid))
        claim.pop('id')
        valid=log.read_bytes()
        assert valid==base+wire(claim,fmt)
        row=dict(claim,event='update',seq=4,prev=json.loads(ok('read').splitlines()[-1])['id'],
                 request='check',text='Repeat "test" on disk two. 🐦\t\n')
        line=wire(row,fmt)
        log.write_bytes(valid+line)
        saved=ok('verify').split()[2].decode()
        assert json.loads(ok('history',tid).splitlines()[-1])['text']==row['text']
        log.write_bytes(valid)
        for cmd in [('--at',saved,'verify'),('since',saved),('--at',saved,'note','stale copy')]:
            assert run(*cmd).returncode==1 and log.read_bytes()==valid
        bad=[wire(dict(row,**delta),fmt) for delta in [
            dict(by='lee',event='complete'),dict(by='x'*97),dict(request='boot'),dict(seq=3),
            dict(prev=head),dict(seq=2**64),dict(at=-1),dict(event='reopen'),
            dict(task=('1' if tid[0]=='0' else '0')*32),dict(event='create'),dict(extra=0),dict(text='é'*32769),
            dict(text='\u007f'),dict(request='bad token'),dict(event='clear')]]
        # Duplicate fields retain correct outer digests. A permissive parser
        # might otherwise use the last value and silently change the operation.
        for name,value in [('v',1),('seq',4),('at',0),('prev','root'),('by','lee'),
                           ('request','other'),('event','release'),('task',''),('text','Erase'),('id','')]:
            extra=(',"'+name+'":'+json.dumps(value)).encode()
            bad.append(wire(row,fmt,extra))
        bad += [wire(dict(row,**change),fmt) for change in (
            dict(seq=5),dict(at=2**64),dict(event='init',task=''),dict(event='claim',text=''),
            dict(event='release',by='lee',text=''),dict(event='decision'),
            dict(by=''),dict(request=''),dict(text=' \t\n'),dict(event='note',task=tid))]
        bad.extend([line[:-1]+b'\r\n',line.replace(b'4,',b'04,',1),line.replace(b'test',b'\xff')])
        if fmt:
            # The final two unused bits must be zero even if the decoded ID matches.
            bad.append(line[:-4]+bytes([alphabet[alphabet.index(line[-4])^1]])+line[-3:])
        for index,broken in enumerate(bad):
            data=valid+broken+b'{"partial":'
            for cmd in [('verify',),('story',),('read',),('history',tid),('list','--json'),
                        ('session',),init,('--by','sam','--request','mine','claim',tid),('note','add'),('repair-tail','--at',row['prev'])]:
                # Exercise normal replay without the extra fragment as well.
                log.write_bytes(data if cmd[0]=='repair-tail' else valid+broken)
                before=log.read_bytes()
                p=run(*cmd,frames=b'["story"]\n' if cmd[0]=='session' else None)
                assert p.returncode==1 and not p.stdout and p.stderr,(fmt,index,cmd,p)
                assert log.read_bytes()==before and not list(Path(tmp).glob('*.tail-*'))
        print('PASS',len(bad),'corrupt rows, guarded rollback and no partial reads or repair',fmt)
