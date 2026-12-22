"""Independent Base64url check and canonical export against the full Afterlight fixture."""
import base64
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

exe = Path(sys.argv[1]).resolve()
fixture = Path(__file__).resolve().parents[1]/'examples/afterlight/project.jsonl'

def native(folder,*args,ok=True):
    r = sp.run([exe,*args],cwd=folder,capture_output=True,timeout=20)
    assert r.returncode == int(not ok), (args,r.stderr[:300])
    return r.stdout

def pack(row):
    out = {**row,'v':2}
    for key in ('prev','id','task'):
        if out[key] not in ('','root'):
            out[key] = base64.urlsafe_b64encode(bytes.fromhex(out[key])).decode().rstrip('=')
    return json.dumps(out,ensure_ascii=False,separators=(',',':')).encode()+b'\n'

with TemporaryDirectory() as d:
    path=Path(d)/'project.jsonl'
    init=native(d,'init','Customer schedule','--compact')
    added=native(d,'create','Keep Saturday tickets available when Friday sells out')
    assert path.read_bytes()==pack(json.loads(init))+pack(json.loads(added))
    assert native(d,'read')==init+added
    assert native(d,'since',json.loads(init)['id'])==added
    native(d,'verify')
with TemporaryDirectory() as d:
    path=Path(d)/'project.jsonl'
    raw=fixture.read_bytes()
    rows=[pack(json.loads(x)) for x in raw.splitlines()]
    path.write_bytes(b''.join(rows))
    assert native(d,'read')==raw
    assert native(d,'story')==native(fixture.parent,'story')
    assert path.stat().st_size==472643
    for bad in [rows[0]+raw.splitlines(keepends=True)[1], rows[0]+rows[2],
                rows[0].replace(b'Afterlight',b'AFTERLIGHT'),rows[0][:-4]+b'!"}\n',
                rows[0][:-4]+b'B"}\n', rows[0][:-3]+b'="}\n']:
        path.write_bytes(bad)
        native(d,'note','Nothing may append to a damaged chain',ok=False)
        assert path.read_bytes()==bad
    path.write_bytes(raw)
    native(d,'init','No implicit conversion','--compact',ok=False)
    assert path.read_bytes()==raw
    print('PASS 999 event round trip, mixed formats, gaps, corruption, noncanonical encoding')
