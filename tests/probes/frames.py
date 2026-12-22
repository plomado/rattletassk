"""Malformed session separators must never trigger a write, even before init."""
from pathlib import Path
import json, subprocess as sp, sys, tempfile

cli=Path(sys.argv[1]).resolve()
def exchange(data):
    p=sp.run([cli,'session'],cwd=d,input=data,capture_output=True,timeout=15,check=True)
    assert not p.stderr
    return [json.loads(line) for line in p.stdout.split(b'\n') if line]

def broken(row):
    fields=[json.dumps(v,ensure_ascii=False) for v in row]
    base='['+','.join(fields)+']'
    spots=[0,1,base.index(','),base.index(',')+1,len(base)-1,len(base)]
    for bad in ('\v','\f','\u00a0','\u0085','\u2003','\u2028','\u2029','\u3000'):
        for n in spots:
            yield (base[:n]+bad+base[n:]+'\n').encode()

for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        log=Path(d)/'project.jsonl'
        init=['write','sky','root','first','init','My photos',*fmt]
        invalid=list(broken(init))
        replies=exchange(b''.join(invalid))
        assert not log.exists(), 'invalid whitespace created project.jsonl'
        assert len(replies)==48 and all(r['code']=='invalid' for r in replies)
        boot=json.dumps(init).encode()
        assert exchange(b' \t\r'+boot.replace(b', ',b'\r,\t')+b'\r\n')[0]['code']=='accepted'
        original=log.read_bytes()
        modes=exchange(b'["receipts",\x0b"rows"]\n["story"]\n')
        assert modes[0]['code']=='invalid' and modes[1]['code']=='snapshot'
        text='Keep\u00a0all cards.\u2028The second reader failed.'
        note=['write','sky','H1','same','note',text]
        bad=list(broken(note))
        good=json.dumps(note,ensure_ascii=False).encode()
        for n in range(1,len(good)):
            if good[:n].endswith((b'\xc2',b'\xe2',b'\xe2\x80')):
                continue
            bad.append(good[:n]+b'\n')
        replies=exchange(b'["story"]\n'+b''.join(bad)+b'["story"]\n')
        assert len(replies)==len(bad)+2 and replies[0]==replies[-1]
        assert all(r['code']=='invalid' for r in replies[1:-1])
        assert log.read_bytes()==original
        # Historically a complete final JSON value can end at EOF.
        assert exchange(b'["story"]\n'+good[:-1])[-1]['code']=='invalid'
        assert log.read_bytes()==original
        for cut in range(1,4):
            fragment=good[:-2]+'🎬'.encode()[:cut]
            for suffix in (b'',b'\n'+good+b'\n'):
                p=sp.run([cli,'session'],cwd=d,input=b'["story"]\n'+fragment+suffix,
                         capture_output=True,timeout=10)
                assert p.returncode==1 and b'session input must be UTF-8' in p.stderr
                assert json.loads(p.stdout)['code']=='snapshot' and log.read_bytes()==original
        accepted=exchange(b'["story"]\n'+good)
        assert accepted[-1]['code']=='accepted'
        # In a new client H1 refers to the new tip, so it is the wrong retry base.
        replies=exchange(b'["story"]\n'+good+b'\n'+good)
        assert [r['code'] for r in replies]==['snapshot','invalid','invalid']
        assert all('different proposal' in r['message'] for r in replies[1:])
        base=json.loads(sp.check_output([cli,'read'],cwd=d).splitlines()[0])['id']
        saved=log.read_bytes()
        retry=sp.check_output([cli,'--by','sky','--at',base,'--request','same','note',text],cwd=d)
        assert json.loads(retry)['seq']==2 and log.read_bytes()==saved
        assert exchange(b'["story"]\n')[0]['events'][-1]==[2,'sky','note','',text]
        assert len(log.read_bytes().splitlines())==2
        next_note=good.replace(b'"same"',b'"another"')
        assert [r['code'] for r in exchange(b'["receipts",\x0b"rows"]\n["story"]\n'+next_note+b'\n'+next_note)]==['invalid','snapshot','accepted','replayed']
        print('PASS session separators,',len(invalid)+len(bad),'invalid frames, CRLF, Unicode payload and retry',fmt)
