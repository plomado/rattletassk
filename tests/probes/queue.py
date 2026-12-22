"""Replay a personal handoff. Identical files in different folders share a head."""
import json
from pathlib import Path
import shutil
import subprocess as sp
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from features import exchange, OPEN, TAKE

exe=Path(sys.argv[1]).resolve()
def require(value,message):
    if not value:
        print('FAIL',message)
        sys.exit(1)

def run(folder,*args,status=0):
    p=sp.run([exe,*args],cwd=folder,capture_output=True,text=True,timeout=10)
    require(p.returncode==status,'unexpected result for '+str(args[:3]))
    return p

name='My "photos"'
title='Check a restore before erasing the old disk'
test='Open photo 183 from a second disk and compare it to the original.'
with tempfile.TemporaryDirectory() as tmp:
    a,b=Path(tmp)/'desk',Path(tmp)/'copy "2"'
    a.mkdir()
    b.mkdir()
    log=a/'project.jsonl'
    head=json.loads(run(a,'init',name).stdout)['id']
    def hint(actor='pat'):
        r=run(a,'--agent',actor,'list')
        return json.loads(r.stderr)['next'].lower()
    def write(key,op,*args):
        global head
        r=run(a,'--agent','pat','--at',head,'--request',key,op,*args)
        e=json.loads(r.stdout)
        head=e['id']
        expected=(TAKE if op=='claim' else OPEN)[1].replace('T1',e['task'])
        require(json.loads(r.stderr)['next']==expected,'review the personal '+op+' guidance')
        return e['task']
    require('no open' in hint(),'empty project still invites a claim')
    task=write('create','create',title,test)
    decision='Keep the original disk until a second copy passes the restore.'
    head=json.loads(run(a,'decision',decision).stdout)['id']
    shutil.copyfile(log,b/'project.jsonl')
    for folder in (a,b):
        plain=run(folder,'list','--json')
        require(str(folder) not in plain.stdout+plain.stderr,'path exposed without consent')
        x=json.loads(run(folder,'list','--json','--context').stdout)
        require(x.pop('project')==name and x.pop('directory')==str(folder.resolve()),'wrong project or directory')
        require(x==json.loads(plain.stdout) and x['head']==head,'context changed the original view')
        view=run(folder,'list','--context')
        require(str(folder.name).replace('"','\\"') in view.stdout+view.stderr,'missing working directory')
        require(decision in run(folder,'story').stdout,'decision lost during handoff')
    require(hint()=='run rattletassk story before claiming.','must see decision before claim')
    write('claim','claim',task)
    require('story' in hint() and 'your' in hint(),'owner needs a way to resume')
    require('no open' in hint('sam') and 'story' in hint('sam'),'another worker owns the only task')
    run(a,'--by','pat','complete',task,'Opened and compared photo 183 on both disks')
    head=run(a,'verify').stdout.split()[2]
    require('no open' in hint() and 'claim' not in hint(),'closed queue still invites a claim')
    write('again','reopen',task,'All photos should open from the second disk.','Photo 184 failed to open after remounting the second disk.')
    require(hint()=='run rattletassk story before claiming.','reopened work hidden')
    require(len((b/'project.jsonl').read_bytes().splitlines())==3,'other copy changed')

for mode in (None,'rows','guides'):
    with tempfile.TemporaryDirectory() as folder:
        rows,_,_=exchange(exe,folder,[['write','pat','root','a','init',name],
            ['write','pat','H1','b','create',title,test],['task','pat','H2','c','claim','T1']],mode)
        require([x.get('next') for x in rows[1:]]==[OPEN[1],TAKE[1]],'unexpected personal session advice')
print('PASS distinct copies, empty, open, owned, unavailable, done, reopened and three session modes')
