"""Reject the baseline CPU before the compiler or the archive starter runs."""
from pathlib import Path
import os, subprocess as sp, tempfile

root=Path(__file__).resolve().parents[2]
preflight=root/'tools/platform.sh'
if not preflight.is_file():
    raise SystemExit('FAIL x86_64 alone accepts the guest that faults on init')
features='lm cx16 lahf_lm popcnt pni ssse3 sse4_1 sse4_2 avx avx2 bmi1 bmi2 f16c fma abm movbe xsave'.split()
def cpu(flags):
    return 'processor : 0\nflags\t\t: '+' '.join(flags)+'\n'
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    info=d/'flags'
    check=d/'tools/platform.sh'
    check.parent.mkdir()
    os.environ['CPU_FIXTURE']=str(info)
    modified=preflight.read_text().replace('/proc/cpuinfo','"$CPU_FIXTURE"')
    check.write_text(modified)
    (d/'platform.sh').write_text(modified)
    for flags in [features,[],*[[x for x in features if x!=missing] for missing in features]]:
        info.write_text(cpu(features)+cpu(flags))
        p=sp.run(['sh',check],capture_output=True,text=True,timeout=5)
        assert (p.returncode==0)==(flags==features),(flags,p)
        if p.returncode:
            assert 'x86-64-v3' in p.stderr
    for incomplete in ('', cpu(features)+'processor : 1',cpu(features)+'processor : 1\n',cpu(features)+'flags : lm\n',
                       cpu(features).replace(' xsave',' xsaveopt')):
        info.write_text(incomplete)
        assert sp.run(['sh',check],capture_output=True).returncode
    info.write_text(cpu(['lm','pni','ssse3','sse4_1','sse4_2','popcnt']))
    (d/'VERSION').write_text('0.4.0\n')
    (d/'src').mkdir()
    (d/'proofs').mkdir()
    for name in ('rattle-run','rattletassk'):
        path=d/name
        path.write_text('#!/bin/sh\ntouch "$HOME/called"\nexit 1\n')
        path.chmod(0o700)
    for script,args in [('build.sh',['rattle']),('tools/first-run.sh',[])]:
        (d/'start').write_bytes((root/script).read_bytes())
        p=sp.run(['bash','start',*args],cwd=d,capture_output=True,text=True,timeout=10,
                 env=dict(os.environ,HOME=tmp,PATH=tmp+':/usr/bin:/bin',TMPDIR=tmp))
        assert p.returncode and 'x86-64-v3' in p.stderr and not (d/'called').exists(),p
        assert not list(d.rglob('project.jsonl'))
    # A changed helper must be refused before it gets to run.
    (d/'tools/candidate.sh').write_bytes((root/'tools/candidate.sh').read_bytes())
    source='a'*40
    (d/'SOURCE.sha256').write_text('# '+source+'\n'+'0'*64+'  tools/platform.sh\n')
    check.write_text('touch called\nexit 32\n')
    result=sp.run(['bash','tools/candidate.sh',source,'/bin/false','out'],cwd=d,
                  capture_output=True,timeout=10)
    assert result.returncode==1 and b'FAILED' in result.stdout and not (d/'called').exists(),result
print('PASS unsupported processor stopped before compilation and practice writes')
