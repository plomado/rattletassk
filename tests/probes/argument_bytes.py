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
        index=next(i for i,a in enumerate(args,1) if isinstance(a,bytes))
        message=f'Argument {index} is not UTF-8. Nothing changed. Re-enter that argument as UTF-8.'
        if args[0]=='--agent':
            error=json.loads(p.stderr)
            assert error['code']=='invalid' and error['next'] and error['head']==''
            assert error['message']==message,error
        else:
            assert p.stderr==('rattletassk: '+message+'\n').encode(),p.stderr
        assert (path.read_bytes() if path.exists() else None)==before
    setup=['--agent','sam','--at','root','--request','init-key','init','Camera cards']
    for i in range(len(setup)):
        reject(*setup[:i],bad,*setup[i+1:])
    reject('--agent',bad,'--at',bad,'story')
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
