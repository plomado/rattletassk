"""Treat a missing receipt and a partial export as different recovery jobs."""
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import sys
import tempfile

cli = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[2]
def need(test, reason):
    if not test:
        print('FAIL', reason)
        sys.exit(1)

def receive_interrupt():
    # A background shell may ignore or block SIGINT. Model Ctrl-C in a
    # foreground terminal for this child only, without changing the test host.
    signal.signal(signal.SIGINT,signal.SIG_DFL)
    signal.pthread_sigmask(signal.SIG_UNBLOCK,{signal.SIGINT})

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)/'project.jsonl'
    def run(*args, out=sp.PIPE):
        return sp.run([cli,*args],cwd=folder,stdout=out,stderr=sp.PIPE,timeout=10)
    first = json.loads(run('init','Receipts').stdout)
    for n, reason in enumerate(('No space left','Broken pipe')):
        args = ['--agent','sky','--at',first['id'],'--request','e'+str(n),
                'note','Keep this exact proposal for reconciliation.']
        if n:
            a,b=os.pipe()
            os.close(a)
            with os.fdopen(b,'wb') as dest:
                lost=run(*args,out=dest)
        else:
            with open('/dev/full','wb') as dest:
                lost=run(*args,out=dest)
        before=path.read_bytes()
        replay=run(*args)
        need(lost.returncode and reason in lost.stderr.decode(),reason+' was indistinguishable from other receipt failures')
        need(json.loads(lost.stderr)['code']=='io_error' and json.loads(replay.stderr)['code']=='replayed'
             and path.read_bytes()==before,'same-key recovery repeated the write')
        first=json.loads(replay.stdout)
    for i in range(8):
        run('note','x'*60000).check_returncode()
    baseline=path.read_bytes()
    with open('/dev/full','wb') as dest:
        export=run('read',out=dest)
        need(export.returncode and b'partial' in export.stderr and b'request key' not in export.stderr
             and baseline==path.read_bytes(),'read failure suggested a write retry')
        path.write_bytes(baseline+b'broken')
        head=json.loads(baseline.splitlines()[-1])['id']
        repair=run('repair-tail','--at',head,out=dest)
        need(repair.returncode and b'project.jsonl.tail-' in repair.stderr and b'request key' not in repair.stderr
             and baseline==path.read_bytes() and [p.read_bytes() for p in Path(folder).glob('project.jsonl.tail-*')]==[b'broken'],
             'lost repair confirmation must point to the preserved fragment')
    with sp.Popen([cli,'read'],cwd=folder,stdout=sp.PIPE,stderr=sp.PIPE,
                  preexec_fn=receive_interrupt) as p:
        prefix=p.stdout.read(1024)
        p.send_signal(signal.SIGINT)
        p.wait(timeout=5)
        fragment=prefix+p.stdout.read()
        need(p.returncode==-signal.SIGINT and 0<len(fragment)<len(baseline) and baseline.startswith(fragment)
             and baseline==path.read_bytes(),'interruption must stop the reader and preserve the source')
    guide=(root/'README.md').read_text()
    early=guide.split('| `repair-tail')[0]
    need(all(x in early for x in ['unterminated','rattletassk verify','back up','project.jsonl.tail-']),
         'reader reached repair before preview and recovery')
    need(all(x in guide for x in ('No space left','Broken pipe','partial','same request key')),
         'guide cannot distinguish full storage, interrupted copy and broken output')
    print('PASS two lost receipts recovered once each, interrupted read stopped, warnings precede repair')
