"""Replay a pinned prefix (see pins below) with an independent model. Mutate only temp files."""
import base64, collections, hashlib, json, random, subprocess as sp, sys, tempfile
from pathlib import Path

pins={
    462: "5629231ef2b2fa934a532a846a26acfc7d312f74e30e55f9e54170a6f575af4d",
    502: "e2f3176b5eef9bedeca7c36252e7075aba832e8515051ca28202af7ac5c2951f",
    544: "8fd967c836c3458644d513e57b570d88bfd706ad43da333738aecaa934d19155",
    561: "6e4a364da929014f69e3faaefd57564896e2638e3c3c52e138e2a364301da27e",
    588: "f74be03bccbc3b2b58018bd36160ce0c6ab4685f03c1394672dc6dd3c6865eb8",
    600: "c804dc152708ddc02fb15139deb615068e85786663e4abef35128fe68e57d9ec",
    607: "71e2ad7203ca385a272113a1a38c561bc10d09d6f4e4bebc883f18c22244c446",
    630: "25b00b5f7bfea9dbe3c56d3f773d83f3871ed77917d7037f93e0452e7146bf35",
}
if len(sys.argv) not in (4,5) or (len(sys.argv)==5 and sys.argv[4] not in set(map(str,pins))):
    raise SystemExit("usage: history462.py CLI OLD LOG [462|502|544|561|588|600|607|630]")
count=int(sys.argv[4]) if len(sys.argv)==5 else 462
cli, old, log = [Path(x).resolve() for x in sys.argv[1:4]]
with log.open('rb') as source:
    lines=[source.readline() for _ in range(count)]
raw=b''.join(lines)
assert hashlib.sha256(raw).hexdigest()==pins[count]
seen=set()
tasks={}
bytask=collections.defaultdict(list)
packed=[]
head='root'
rows=[]
def encode(row):
    return json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()
for n,line in enumerate(lines,1):
    row=json.loads(line)
    assert list(row)==['v','seq','prev','at','by','request','event','task','text','id']
    assert line==encode(row)+b'\n'
    assert row['seq']==n and row['v']==1 and row['prev']==head
    assert (n==1)==(row['event']=='init')
    assert row['request'] not in seen
    seen.add(row['request'])
    head=hashlib.sha256(line.rsplit(b',"id":"',1)[0]).hexdigest()
    assert row['id']==head
    key,op,actor,text=[row[k] for k in ('task','event','by','text')]
    if not key:
        assert op in ('init','decision','note')
    else:
        bytask[key].append(line)
        if op=='create':
            assert key not in tasks
            tasks[key]=dict(task=key,status='open',owner='',title=text,created=n,last=n)
        else:
            t=tasks[key]
            if op=='claim':
                assert t['status']=='open' and not text
                t.update(status='claimed',owner=actor)
            elif op in ('complete','release'):
                assert t['status']=='claimed' and actor==t['owner']
                t.update(status='done' if op=='complete' else 'open',owner='')
            elif op=='reopen':
                assert t['status']=='done'
                t.update(status='open')
            else:
                assert op=='update' and t['status']!='done'
            t['last']=n
    rows.append(row)
    compact=dict(row,v=2)
    for name in ('task','prev','id'):
        if compact[name] not in ('','root'):
            compact[name]=base64.urlsafe_b64encode(bytes.fromhex(row[name])).decode().rstrip('=')
    packed.append(encode(compact)+b'\n')

def call(*args,exe=cli,ok=True,data=None):
    p=sp.run([exe,*args],input=data,cwd=folder,capture_output=True,timeout=20)
    assert p.returncode==(0 if ok else 1),(args,p.returncode,p.stderr[:160])
    if not ok:
        assert not p.stdout and p.stderr
    return p.stdout

def check(current):
    assert call('read')==raw
    assert call('verify').split()==[b'OK',str(count).encode(),head.encode()]
    view=json.loads(call('list','--json'))
    assert view['head']==head and view['total']==len(tasks)
    assert view['tasks']==[tasks[k] for k in sorted(tasks)]
    for tid,events in bytask.items():
        assert call('history',tid)==b''.join(events)
    snapshot=json.loads(call('session',data=b'["story"]\n'))
    labels={}
    for e,entry in zip(rows,snapshot['events'],strict=True):
        label=labels.setdefault(e['task'],'T'+str(len(labels)+1)) if e['task'] else ''
        assert entry==[e['seq'],e['by'],e['event'],label,e['text']]
    assert path.read_bytes()==current

with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    path=folder/'project.jsonl'
    path.write_bytes(raw)
    assert call('read',exe=old)==raw
    baseline=call('story')
    assert len(baseline.decode().splitlines())==count+1
    for version,records in enumerate((lines,packed),1):
        complete=b''.join(records)
        path.write_bytes(complete)
        check(complete)
        assert call('story')==baseline
        for index in (0,1,99,287,423,441,460,count-1):
            assert call('since',rows[index]['id'])==b''.join(lines[index+1:])
        assert path.read_bytes()==complete
        if version==2:
            call('verify',exe=old,ok=False)
            call('note','Do not downgrade in place.',exe=old,ok=False)
            assert path.read_bytes()==complete
        # Each possible clean rollback has a valid internal chain, yet is stale.
        with path.open('wb') as stream:
            for i,record in enumerate(records[:-1]):
                stream.write(record)
                stream.flush()
                assert call('verify').split()[2]==rows[i]['id'].encode()
                call('--at',head,'verify',ok=False)
        assert path.read_bytes()==b''.join(records[:-1])
        rng=random.Random(count)
        for i,record in enumerate(records):
            # Delete, duplicate, swap, insert a foreign schema or flip a bit.
            n=rng.randrange(len(record)-1)
            corrupt=record[:n]+bytes([record[n]^(1<<rng.randrange(8))])+record[n+1:]
            changed=records.copy()
            case=i%5
            if case==0:
                changed[i]=corrupt
            elif case==1:
                changed.insert(i,record)
            elif case==2:
                changed[i]=(lines if version==2 else packed)[i]
            elif case==3:
                del changed[i]
            else:
                changed[i-1],changed[i]=changed[i],changed[i-1]
            damaged=b''.join(changed)
            path.write_bytes(damaged)
            cmd=[('story',),('verify',),('read',),('list','--json'),('note','Never append.'),('session',)][i%6]
            # Removing the final record leaves a valid history. The external
            # head detects rollback even when the remaining file is canonical.
            if case==3 and i==count-1:
                assert call('verify').split()==[b'OK',str(i).encode(),rows[i-1]['id'].encode()]
                cmd=('--at',head,'note','Never append to the older copy.')
            call(*cmd,ok=False,data=b'["story"]\n' if cmd==('session',) else None)
            assert path.read_bytes()==damaged
        for i in (0,1,8,14,45,47,99,287,423,441,count-1):
            prefix=b''.join(records[:i])
            fragment=records[i][:-1]
            path.write_bytes(prefix+fragment)
            last=rows[i-1]['id'] if i else 'root'
            call('repair-tail','--at',head,ok=False)
            assert path.read_bytes()==prefix+fragment
            call('repair-tail','--at',last)
            backup,=folder.glob('project.jsonl.tail-*')
            assert backup.read_bytes()==fragment and path.read_bytes()==prefix
            backup.unlink()
        print('PASS',version,len(seen),'events',len(tasks),f'histories, {count-1} stale prefixes, {count} mutations and 11 exact fragments')
