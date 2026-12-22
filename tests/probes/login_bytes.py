"""An undecodable login must not acquire the authority of the fallback label."""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path

cli=Path(sys.argv[1]).resolve()
bad=b'pat\xff'
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        log=Path(d)/'project.jsonl'
        def run(*args,user=bad,data=None):
            env=dict(os.environ)
            env.pop('USER',None)
            if user is not None:
                env['USER']=user
            return sp.run([cli,*args],env=env,cwd=d,input=data,capture_output=True,timeout=10)
        def ok(*args,**kw):
            p=run(*args,**kw)
            assert p.returncode==0,p
            return p.stdout
        def reject(*args):
            before=log.read_bytes() if log.exists() else None
            p=run(*args)
            assert p.returncode==1 and not p.stdout and b'USER' in p.stderr and b'--by' in p.stderr,p
            assert b'pat' not in p.stderr and b'\xff' not in p.stderr
            assert (log.read_bytes() if log.exists() else None)==before
        reject('init','Studio',*fmt)
        boot=json.loads(ok('init','Studio',*fmt,user=None))
        assert boot['by']=='local'
        t=json.loads(ok('--by','sam','create','Keep disk one'))
        args=['--at',t['id'],'--request','once','claim',t['task']]
        reject(*args)
        assert json.loads(ok(*args,user='local'))['by']=='local'
        reject(*args)
        reject('complete',t['task'],'Only one copy opened.')
        reject('release',t['task'])
        assert json.loads(ok('list','--json'))['tasks'][0]['owner']=='local'
        assert b'Keep disk one' in ok('story') and ok('verify').startswith(b'OK 3 ')
        before=log.read_bytes()
        assert b'Usage' in ok('claim','--help') and before==log.read_bytes()
        head=ok('verify').split()[2]
        log.write_bytes(before+b'partial')
        ok('repair-tail','--at',head)
        assert log.read_bytes()==before
        assert json.loads(ok('--agent','local','--at',head,'--request','give','release',t['task']))['by']=='local'
        rows=ok('session',data=b'["story"]\n["task","sam","H1","take","claim","T1"]\n')
        assert json.loads(rows.splitlines()[-1])['code']=='accepted'
        assert json.loads(ok('history',t['task']).splitlines()[-1])['by']=='sam'
        assert json.loads(ok('note','Keep both copies.',user='lee'))['by']=='lee'
        print('PASS missing, malformed and explicit workers, guarded retries, repair and sessions',fmt)
