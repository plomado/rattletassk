"""A writer cannot assume a previous process made the project name durable."""
import json
from pathlib import Path
import resource
import subprocess as sp
import sys
import tempfile

cli=Path(sys.argv[1]).resolve()
def need(condition, reason):
    if not condition:
        print('FAIL',reason)
        sys.exit(1)

def four():
    # stdin, stdout, stderr, project.jsonl. The directory cannot be opened.
    resource.setrlimit(resource.RLIMIT_NOFILE,(4,4))

def exercise(d,fmt):
    path=Path(d)/'project.jsonl'
    def call(*args,limited=False,frames=None):
        return sp.run([cli,*args],input=frames,capture_output=True,cwd=d,
                      preexec_fn=four if limited else None,timeout=10)
    def uncertain(result,where):
        need(result.returncode==1 and not result.stdout,where+' acknowledged without directory sync')
        error=json.loads(result.stderr)
        need(error['code']=='io_error' and 'open project directory' in error['message']
             and 'original request key' in error['next'],where+' lost recovery instructions')
    def read():
        return [json.loads(line) for line in call('read').stdout.splitlines()]
    boot=['--agent','pat','--at','root','--request','start','init','Photos',*fmt]
    uncertain(call(*boot,limited=True),'init')
    first,=read()
    proposal=['--agent','sam','--at',first['id'],'--request','keep','note','Keep both disks.']
    uncertain(call(*proposal,limited=True),'second writer')
    assert [e['request'] for e in read()]==['start','keep']
    saved=path.read_bytes()
    for args in (proposal,boot):
        uncertain(call(*args,limited=True),'keyed retry')
        need(path.read_bytes()==saved,'retry duplicated a write')
        reply=call(*args)
        need(reply.returncode==0 and json.loads(reply.stderr)['code']=='replayed'
             and json.loads(reply.stdout)==read()[int(args==proposal)] and path.read_bytes()==saved,
             'retry did not identify the original event')
    frames=b'["story"]\n["write","sam","H1","next","note","Check the second copy."]\n'
    result=call('session',frames=frames,limited=True)
    need(result.returncode==1 and len(result.stdout.splitlines())==1
         and json.loads(result.stdout)['code']=='snapshot' and b'original request key' in result.stderr,
         'session reported acceptance before directory sync')
    data=path.read_bytes()
    rows=read()
    assert len(rows)==3 and rows[-1]['request']=='next'
    retry=call('--agent','sam','--at',rows[1]['id'],'--request','next','note','Check the second copy.')
    need(retry.returncode==0 and json.loads(retry.stdout)==rows[-1] and path.read_bytes()==data,
         'session recovery did not return the exact original event')
    need(call('verify',limited=True).stdout.startswith(b'OK 3 '),'ordinary read needs an extra descriptor')

for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        exercise(d,fmt)
print('PASS both formats withhold new and replayed receipts on directory failure and recover the same keys')
