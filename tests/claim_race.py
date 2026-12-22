"""A suggested claim must stop when a decision arrived after the refusal."""
import json
from pathlib import Path
import shlex
import subprocess as sp
import sys
import tempfile

exe=Path(sys.argv[1]).resolve()
for identity in ([],['--by','pat']):
    with tempfile.TemporaryDirectory() as folder:
        def invoke(*args, status=0):
            p=sp.run([exe,*args],cwd=folder,text=True,capture_output=True,timeout=10)
            assert p.returncode==status, (args,p)
            return p
        invoke('init','Two copies')
        e=json.loads(invoke('create','Restore the new disk').stdout)
        for invalid in ('#2','123abc','-1'):
            reason=invoke('since',invalid,status=1).stderr
            assert 'saved head' in reason and 'fork' not in reason
        refusal=invoke(*identity,'--at',e['id'],'--request','restore.check',
                       'complete',e['task'],'Opened the backup',status=1)
        marker='Claim arguments: '
        assert refusal.stderr.count(marker)==1 and 'same executable' in refusal.stderr
        args=shlex.split(refusal.stderr.partition(marker)[2])
        assert args==[*identity,'--at',e['id'],'claim',e['task']],args
        invoke('--by','sam','decision','Hold the restore until the second disk arrives')
        path=Path(folder)/'project.jsonl'
        before=path.read_bytes()
        assert 'stale' in invoke(*args,status=1).stderr
        assert path.read_bytes()==before
print('PASS a later hold stops both suggested claims')
