"""Force a real short write, then block repair before truncate. Linux only."""
from pathlib import Path
import json, resource, signal, subprocess as sp, sys, tempfile

cli=Path(sys.argv[1]).resolve()
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'project.jsonl'
        def invoke(*args,ok=True,**kw):
            p=sp.run([cli,*args],cwd=folder,capture_output=True,timeout=10,**kw)
            assert p.returncode==int(not ok), (p.returncode,p.stderr[:200])
            return p
        head=json.loads(invoke('init','Photos',*fmt).stdout)['id']
        baseline=path.read_bytes()
        def short():
            signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
            n=len(baseline)+117
            resource.setrlimit(resource.RLIMIT_FSIZE,(n,n))
        args=['--agent','pat','--at',head,'--request','attempt','note','Two copies needed. '*300]
        failure=invoke(*args,ok=False,preexec_fn=short)
        assert b'append' in failure.stderr and b'original request key' in failure.stderr
        damaged=path.read_bytes()
        assert damaged.startswith(baseline) and len(damaged)==len(baseline)+117
        assert b'unfinished tail' in invoke('verify',ok=False).stderr
        invoke(*args,ok=False)
        repair=['repair-tail','--at',head]
        def limits():
            resource.setrlimit(resource.RLIMIT_NOFILE,(5,5))
        refusal=invoke(*repair,ok=False,preexec_fn=limits)
        assert b'project.jsonl.tail-' in refusal.stderr and b'request key' not in refusal.stderr
        assert path.read_bytes()==damaged
        invoke(*repair)
        assert path.read_bytes()==baseline
        assert [x.read_bytes() for x in Path(folder).glob('project.jsonl.tail-*')]==[damaged[-117:]]*2
        assert invoke(*args).stdout==invoke(*args).stdout
        assert invoke('verify').stdout.startswith(b'OK 2 ')
        print('PASS', fmt or 'v1', '117 bytes written, failed repair left both copies, retry saved once')
