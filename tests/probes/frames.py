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
        assert exchange(b'["story"]\n'+good)[-1]['code']=='accepted'
        replies=exchange(b'["story"]\n'+good+b'\n'+good)
        assert [r['code'] for r in replies]==['snapshot','replayed','replayed']
        assert exchange(b'["story"]\n')[0]['events'][-1]==[2,'sky','note','',text]
        assert len(log.read_bytes().splitlines())==2
        print('PASS session separators,',len(invalid)+len(bad),'invalid frames, CRLF, Unicode payload and retry',fmt)
