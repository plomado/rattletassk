"""Catch the repeat allocation and exercise the affected parse errors."""
from pathlib import Path
import hashlib
import json
import subprocess as sp
import sys
import tempfile

exe=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[2]
def need(test,reason):
    if not test:
        print('FAIL',reason)
        sys.exit(1)

with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)/'project.jsonl'
    def run(*args):
        return sp.run([exe,*args],cwd=folder,text=True,capture_output=True,timeout=10)
    run('init','Test').check_returncode()
    title='Date "A"\nCafé\t\\'
    task=json.loads(run('create',title).stdout)['task']
    rows=json.loads(run('list','--json').stdout)['tasks']
    need([(r['task'],r['title']) for r in rows]==[(task,title)],'list changed text or ID')
    first,last=path.read_bytes().splitlines()
    body=last.rsplit(b',"id":"',1)[0]
    for bad,reason in [(last[:-1],b'expected canonical v1 JSON'),
                       (last.replace(b'Date',b'Gate'),b'digest mismatch')]+[
            (b+b',"id":"'+hashlib.sha256(b).hexdigest().encode()+b'"}',b'expected canonical v1 JSON')
            for b in [body.replace(b'"seq":2',b'"seq":02'),
                      body.replace(b'"seq":2',b'"seq":18446744073709551616'),
                      body.replace(b'"by":',b'"missing":')]]:
        original=first+b'\n'+bad+b'\n'
        path.write_bytes(original)
        result=run('verify')
        need(result.returncode and reason in result.stderr.encode() and path.read_bytes()==original,
             'malformed record was accepted, misdiagnosed or rewritten')
source=(root/'src/event.rt').read_text().split('pub fn parse(',1)[1].split('pub struct Task',1)[0]
n=source.count('.ok_or(err.clone())')
need(n==0,f'{n} eager error string clones per valid event, {n*50000} at 50,000 events')
print('PASS eager error clones removed, escaped text, canonical failures and rejection boundaries preserved')
