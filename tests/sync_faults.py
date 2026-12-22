"""Trace only our own disposable child processes. Linux strace with injection required."""
import json
from pathlib import Path
import re, subprocess as sp, sys, tempfile

cli=Path(sys.argv[1]).resolve()
def exercise(folder,fmt):
    log=folder/'project.jsonl'
    trace=folder/'trace'
    def run(args, fault='', frames=None):
        spec=['-e','inject='+fault] if fault else []
        result=sp.run(['strace','-qq','-yy','-s','8','-o',trace,
                       '-e','trace=flock,write,writev,fsync,fdatasync,ftruncate,fcntl,close',*spec,cli,*args],
                      cwd=folder,capture_output=True,input=frames,timeout=10)
        actual=[]
        outputs={}
        for line in trace.read_text().splitlines():
            m=re.match(r'^(\w+)\((\d+)<([^>]+)>',line)
            if not m:
                continue
            op,fd,name=m.groups()
            # Only recognize successful copies of the actual output descriptors.
            if op=='fcntl':
                duplicate=re.search(r', F_DUPFD_CLOEXEC, \d+\)\s+= (\d+)<',line)
                if duplicate and fd in ('1','2'):
                    outputs[duplicate[1]]=(fd,name)
                continue
            if op=='close':
                outputs.pop(fd,None)
                continue
            if fd in outputs:
                fd,source=outputs[fd]
                assert source==name and op in ('write','writev'),line
            if op=='flock':
                op='unlock' if 'LOCK_UN' in line else 'lock'
            where='stdout' if fd=='1' else ('stderr' if fd=='2' else
                  'dir' if name==str(folder) else 'log' if name==str(log) else 'backup' if name.startswith(str(log)+'.tail-') else name)
            actual.append((op.replace('writev','write'),where,'(INJECTED)' in line))
        if fault:
            assert result.returncode==1 and not result.stdout and sum(f for _,_,f in actual)==1,(result,actual)
            assert b'I/O failed' in result.stderr and not any(d=='stdout' for _,d,_ in actual)
        else:
            assert result.returncode==0 and result.stdout,(result,actual)
        return result,actual
    def sequence(events,steps):
        pairs=[op+':'+target for op,target,_ in events]
        assert pairs==steps.split(),(pairs,steps)
    first=['--agent','pat','--at','root','--request','start','init','Photos',*fmt]
    result,events=run(first,'fsync:error=EIO:when=2')
    sequence(events,'lock:log write:log fsync:log fsync:dir unlock:log write:stderr')
    prior=log.read_bytes()
    base=json.loads(sp.check_output([cli,'read'],cwd=folder))
    second=['--agent','sam','--at',base['id'],'--request','next','note','Keep photo 183.']
    result,events=run(second,'fsync:error=EIO:when=2')
    sequence(events,'lock:log write:log fsync:log fsync:dir unlock:log write:stderr')
    saved=log.read_bytes()
    assert saved.startswith(prior)
    for args in (first,second):
        for n in (1,2):
            result,events=run(args,f'fsync:error=EIO:when={n}')
            assert b'original request key' in result.stderr
            sequence(events,'lock:log fsync:log '+('fsync:dir ' if n==2 else '')+'unlock:log write:stderr')
        result,events=run(args)
        sequence(events,'lock:log fsync:log fsync:dir unlock:log write:stdout write:stderr')
        assert json.loads(result.stderr)['code']=='replayed' and log.read_bytes()==saved
    third=['--request','third','note','Preserve both copies.']
    for fault in ('write:error=ENOSPC:when=1','fsync:error=EIO:when=1'):
        result,events=run(third,fault)
        assert b'original request key' in result.stderr
        if fault.startswith('write'):
            assert log.read_bytes()==saved
    before=log.read_bytes()
    result,events=run(third)
    assert log.read_bytes()==before
    assert json.loads(result.stdout)['seq']==3
    result,events=run(['--request','fourth','note','Check both disks.'])
    sequence(events,'lock:log write:log fsync:log fsync:dir unlock:log write:stdout')
    head=json.loads(result.stdout)['id']
    before=log.read_bytes()
    fragment=b'{"v":1,"text":"\xf0\x9f'
    repair=['repair-tail','--at',head]
    for fault in ('write:error=ENOSPC:when=1','fsync:error=EIO:when=1','fsync:error=EIO:when=2',
                  'ftruncate:error=EIO:when=1','fsync:error=EIO:when=3',''):
        log.write_bytes(before+fragment)
        result,events=run(repair,fault)
        after_truncate=fault in ('','fsync:error=EIO:when=3')
        assert log.read_bytes()==(before if after_truncate else before+fragment)
        backup,=folder.glob('project.jsonl.tail-*')
        assert backup.read_bytes()==(b'' if fault.startswith('write:') else fragment)
        if fault:
            assert b'project.jsonl.tail-' in result.stderr
        else:
            sequence(events,'lock:log write:backup fsync:backup fsync:dir ftruncate:log fsync:log unlock:log write:stdout')
        if not after_truncate and not fault.startswith('ftruncate:'):
            assert not any(op=='ftruncate' for op,_,_ in events)
        backup.unlink()
    assert sp.check_output([cli,'verify'],cwd=folder).strip()==f'OK 4 {head}'.encode()

for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        exercise(Path(d).resolve(),fmt)
print('PASS both formats, directory barrier on append and replay, failed sync, no space, truncate and repair ordering')
