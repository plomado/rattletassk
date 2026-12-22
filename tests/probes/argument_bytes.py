"""Reject opaque Unix argument bytes without leaking their contents or aborting."""
import json, resource, subprocess as sp, sys, tempfile
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CORE,(0,0))
cli=Path(sys.argv[1]).resolve()
bad=b'private\xff'
with tempfile.TemporaryDirectory() as d:
    path=Path(d)/'project.jsonl'
    def run(*args):
        return sp.run([cli,*args],cwd=d,capture_output=True,timeout=10)
    def reject(*args):
        before=path.read_bytes() if path.exists() else None
        p=run(*args)
        assert p.returncode==1 and not p.stdout and b'UTF-8' in p.stderr,p
        assert not any(word in p.stderr for word in [b'private',b'panic',b'\xff'])
        assert len(p.stderr.splitlines())==1
        if args[0]=='--agent':
            error=json.loads(p.stderr)
            assert error['code']=='invalid' and error['next']
        else:
            assert p.stderr.startswith(b'rattletassk:')
        assert (path.read_bytes() if path.exists() else None)==before
    reject(bad)
    reject('init',bad)
    reject('--agent',bad,'--help')
    base=json.loads(run('init','Saved notes').stdout)['id']
    keyed=['--agent','pat','--at',base,'--request','once']
    for args in [('note',bad),('create',bad,'--help'),('--by',bad,'note','Remember this'),
                 (*keyed,'note',bad),(*keyed[:-1],bad,'note','Keep both disks.')]:
        reject(*args)
    reject(*keyed[:-1],b'private\xfe','note','Keep both disks.')
    text='Keep both disks. 🌍 café \ufffd'
    a=run(*keyed,'note',text)
    assert a.returncode==0 and json.loads(a.stdout)['text']==text
    assert run(*keyed,'note',text).stdout==a.stdout and len(path.read_bytes().splitlines())==2
    assert json.loads(run('note','--','--help').stdout)['text']=='--help'
    print('PASS opaque arguments, private data, agent JSON, Unicode and one retry')
