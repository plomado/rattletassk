"""Do not claim successful delivery through a read-only output descriptor."""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path

cli = Path(sys.argv[1]).resolve()
errors = []
for options in ([], ['--compact']):
    with tempfile.TemporaryDirectory() as folder, open('/dev/null','rb') as denied:
        def run(*args, out=sp.PIPE, err=sp.PIPE, data=None):
            return sp.run([cli,*args],cwd=folder,input=data,stdout=out,stderr=err,timeout=10)
        log = Path(folder)/'project.jsonl'
        p = run('--version',out=denied)
        if p.returncode != 1 or b'stdout' not in p.stderr:
            errors.append('version')
        fd = os.open('/dev/null', os.O_PATH)
        try:
            if run('--version',out=fd).returncode != 1:
                errors.append('path-only stdout')
        finally:
            os.close(fd)
        assert not log.exists()
        first = run('--by','pat','init','Recover photos',*options)
        first.check_returncode()
        head = json.loads(first.stdout)['id']
        for stream, kwargs in [('stdout',dict(out=denied)),('stderr',dict(err=denied))]:
            args = ['--agent','pat','--at',head,'--request',stream,'note','Keep both disks.']
            p = run(*args,**kwargs)
            saved = log.read_bytes()
            retry = run(*args)
            retry.check_returncode()
            head = json.loads(retry.stdout)['id']
            assert json.loads(retry.stderr)['code'] == 'replayed'
            assert json.loads(retry.stdout)['request'] == stream
            if p.returncode != 1:
                errors.append('write '+stream)
            if stream == 'stderr':
                assert p.stdout == retry.stdout
            elif json.loads(p.stderr)['code'] != 'io_error' or b'original request key' not in p.stderr:
                errors.append('missing uncertainty')
            for command in (args, ['--agent','pat','verify']):
                lost = run(*command,**kwargs)
                if lost.returncode != 1:
                    errors.append(('retry' if command == args else 'verify')+' '+stream)
                if stream == 'stderr':
                    good = run(*command)
                    assert good.returncode == 0 and lost.stdout == good.stdout and lost.stdout
                if stream == 'stdout' and command[-1]=='verify':
                    assert b'request key' not in lost.stderr
            assert log.read_bytes() == saved
        assert run('verify').stdout.split()==[b'OK',b'3',head.encode()]
        assert run('verify',out=sp.DEVNULL).returncode == 0
        assert run('--agent','pat','verify',err=sp.DEVNULL).returncode == 0
    with tempfile.TemporaryDirectory() as folder, open('/dev/null','rb') as denied:
        frame = json.dumps(['write','pat','root','first','init','Two copies',*options]).encode()+b'\n'
        p = run('session',out=denied,data=frame+b'["write","pat","H1","second","note","Keep both disks."]\n')
        if p.returncode != 1 or b'original request key' not in p.stderr:
            errors.append('session')
        if not run('verify').stdout.startswith(b'OK 1 '):
            errors.append('session continued')
        replay = run('session',data=frame)
        assert json.loads(replay.stdout)['code'] == 'replayed'
assert not errors, errors
print('PASS read-only stdout and stderr, receipts, retry, session stop and writable sink')
