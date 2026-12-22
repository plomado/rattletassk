"""Check recovery directions against failed reads and writes in a disposable project."""
from pathlib import Path
import json,subprocess as sp,sys,tempfile

cli=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as d:
    log=Path(d)/'project.jsonl'
    def call(*args):
        return sp.run([cli,*args],cwd=d,text=True,capture_output=True,timeout=10)
    def check(args,*terms):
        before=log.read_bytes() if log.exists() else None
        result=call(*args)
        if ((log.read_bytes() if log.exists() else None)!=before or result.returncode!=1
                or not all(t in result.stderr for t in terms)):
            print('FAIL',args[0] if args else 'empty start',result.stderr[:170])
            sys.exit(1)
    check([], 'rattletassk init','project.jsonl')
    for cmd in (['create','--help'],['--agent','pat','claim','-h'],['repair-tail','--help']):
        if not call(*cmd).stdout.endswith("\n"):
            print("FAIL help must end with a newline")
            sys.exit(1)
    call('init','Example').check_returncode()
    task=json.loads(call('create','Check my second copy').stdout)['task']
    check(['claim','#2'],'story','task ID')
    check(['since','3'],'read 3','head')
    check(['since','0'*64],'fork')
    check(['complete',task,'Copy matches'], 'claim',task)
    call('--by','pat','claim',task).check_returncode()
    check(['--by','sam','complete',task,'Finished'], 'pat','owner')
    call('--by','pat','complete',task,'Checked all file counts').check_returncode()
    check(['complete',task,'More evidence'],'reopen')
    assert len(log.read_bytes().splitlines())==4
    print('PASS actionable errors with no refused write and original owner preserved')
