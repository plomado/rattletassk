"""Command help cannot be mistaken for data. Use only a disposable directory."""
from pathlib import Path
import json
import subprocess as sp
import sys
import tempfile
from first_use import usage

exe=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    def run(*args):
        return sp.run([exe,*args],cwd=tmp,capture_output=True,text=True,timeout=10)
    log=Path(tmp)/'project.jsonl'
    init=json.loads(run('init','Family photos').stdout)
    before=log.read_bytes()
    for prefix in ([],['--by','pat'],['--agent','pat','--at',init['id'],'--request','ask']):
        for op in ('init','create','note','decision','claim','release','complete','update','reopen','repair-tail'):
            for flag in ('-h','--help'):
                result=run(*prefix,op,flag)
                if before!=log.read_bytes() or result.returncode or not usage(op,result.stdout):
                    print('FAIL',*prefix,op,flag,'changed the file or did not give command usage')
                    sys.exit(1)
    for args in [('note','some text','--help'),('create','--help','--help'),('update','abc','--help')]:
        result=run(*args)
        if result.returncode or log.read_bytes()!=before or not usage(args[0],result.stdout):
            print('FAIL misplaced help',args)
            sys.exit(1)
    result=run('note','--','--help')
    if result.returncode or json.loads(result.stdout)['text']!='--help':
        print('FAIL no way to store literal --help')
        sys.exit(1)
    assert len(log.read_bytes().splitlines())==2
    print('PASS help preserved the project, literal --help saved once')
