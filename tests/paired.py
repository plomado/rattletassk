"""Alternate complete CLI calls on identical bytes, resetting only the generated file."""
from pathlib import Path
import hashlib
import json
from statistics import median
import subprocess as sp
import sys
import tempfile
import time
from bench import generate

bins = list(map(lambda x:Path(x).resolve(),sys.argv[1:]))
assert len(bins)==2
for exe in bins:
    print(exe.name,hashlib.sha256(exe.read_bytes()).hexdigest())
for n in (50,50000):
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'project.jsonl'
        head=generate(p,n)
        size=p.stat().st_size
        expected=sp.check_output([bins[0],"list","--json"],cwd=d)
        for args in (['list','--json'],['--at',head,'note','New restore observation']):
            samples={exe:[] for exe in bins}
            for i in range(42):
                for exe in bins[::1 if i%2==0 else -1]:
                    start=time.perf_counter_ns()
                    out=sp.check_output([exe,*args],cwd=d,timeout=15)
                    dt=(time.perf_counter_ns()-start)/1e6
                    row=json.loads(out)
                    if args[0]=='list':
                        assert out==expected
                        assert row['head']==head and len(row['tasks'])==n//10
                        assert row['tasks'][-1]['title']==f'Review workspace picker {n-8}'
                    else:
                        assert row['seq']==n+1 and row['prev']==head
                        with p.open('r+b') as f:
                            f.truncate(size)
                    if i>=2:
                        samples[exe].append(dt)
            for exe,v in samples.items():
                print(n,args[-1] if args[0]=='list' else 'note',exe.name,
                      'median %.3f p95 %.3f ms'%(median(v),sorted(v)[37]))
