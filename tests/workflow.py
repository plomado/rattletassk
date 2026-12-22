"""Exercise the compiled CLI on personal and shared work in disposable directories."""
from pathlib import Path
import json, subprocess as sp, sys, tempfile

cli = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[1]
def run(*args, fail=False, data=None):
    before = log.read_bytes() if log.exists() else None
    p = sp.run([cli,*args],input=data,cwd=folder,capture_output=True,timeout=15)
    assert p.returncode == int(fail), (args,p)
    if fail:
        assert not p.stdout and p.stderr and log.read_bytes() == before, p
        return p.stderr.decode()
    return p.stdout.decode()

def head():
    return run('verify').split()[2]

def write(actor,*args,fail=False):
    result = run('--by',actor,'--at',head(),*args,fail=fail)
    return result if fail else json.loads(result)

def queue(op='list', *args):
    return json.loads(run(*args,op,'--json'))

def review():
    task = write('pat','create','Authorize the preview')['task']
    write('sam','claim',task)
    write('pat','require',task,'sam',fail=True)
    write('pat','require',task,'director')
    write('sam','require',task,'lee',fail=True)
    write('sam','release',task)
    write('director','claim',task,fail=True)
    write('sam','claim',task)
    assert 'submit' in write('sam','complete',task,'No director approval was received.',fail=True)
    write('lee','submit',task,'Candidate 9',fail=True)
    write('sam','submit',task,'No approval yet. Missing rollback owner.')
    for name,words in [('sam','Your submission'),('director','decision needs you')]:
        feedback=sp.run([cli,'--agent',name,'list','--json'],cwd=folder,capture_output=True,check=True)
        hint=json.loads(feedback.stderr)['next']
        assert words in hint and 'review' in hint and 'story' in hint
    packet = queue('review')
    assert packet['head']==head() and len(packet['tasks'])==1
    item=packet['tasks'][0]
    assert item['task']==task and item['reviewer']=='director' and item['owner']=='sam' and 'rollback' in item['submission']
    assert queue()['tasks'][0]['status']=='review'
    for actor,op in [('sam','approve'),('lee','return'),('lee','approve'),('sam','release'),('sam','complete')]:
        write(actor,op,task,*([] if op=='release' else ['Signed']),fail=True)
    run('--by','director','approve',task,'Reviewed it',fail=True)
    run('--by','director','return',task,'Missing signature',fail=True)
    for op in ['approve','return']:
        run('--agent','director','--task-at',head(),'--request','review.bad',op,task,'Reviewed the proof',fail=True)
    stale=head()
    write('lead','note','Check the named reviewer.')
    run('--by','director','--at',stale,'return',task,'Missing owner',fail=True)
    write('director','return',task,'Identify the rollback owner.')
    write('director','approve',task,'No new evidence',fail=True)
    assert queue()['tasks'][0]['status']=='claimed'
    returned=json.loads(run('history',task).splitlines()[-1])
    assert returned['event']=='return' and returned['text']=='Identify the rollback owner.'
    write('sam','submit',task,'Build 9, private preview only. Lee owns rollback.')
    h=head()
    pending,=queue('review')['tasks']
    assert pending['task']==task and pending['reviewer']=='director' and pending['owner']=='sam'
    assert pending['submission']=='Build 9, private preview only. Lee owns rollback.'
    assert pending['submitted']==returned['seq']+1
    write('lead','decision','Hold all public releases.')
    run('--by','director','--at',h,'approve',task,'Public release',fail=True)
    args=['--agent','director','--at',head(),'--request','accept.9','approve',task,'Private preview only. Lee owns rollback.']
    first=run(*args)
    assert not queue('review')['tasks'] and queue()['tasks'][0]['status']=='done'
    write('pat','reopen',task,'New candidate digest')
    saved=log.read_bytes()
    assert run(*args)==first and saved==log.read_bytes()
    write('sam','claim',task)
    write('sam','complete',task,'Previous review',fail=True)
    assert head()==json.loads(run('read').splitlines()[-1])['id']

def afterlight():
    log.write_bytes((root/'examples/afterlight/project.jsonl').read_bytes())
    t=next(t['task'] for t in queue()['tasks'] if t['created']==997)
    write('lead','require',t,'director')
    write('relief','claim',t)
    write('relief','complete',t,'No approval. Destination and rollback owner missing.',fail=True)
    write('relief','submit',t,'No approval. Destination and rollback owner missing.')
    assert len([t for t in queue()['tasks'] if t['status']!='done'])==3
    assert 'Destination' in run('review')

def plan():
    write('pat','goal','Retire the old disk.')
    latest=write('pat','goal','Make the family archive safe to retire.')
    assert queue('milestones')['goalAt']==latest['seq']
    assert 'Retire the old disk.' in run('story')
    first = write('pat','create','Read the second disk')['task']
    second = write('pat','create','Compare file counts')['task']
    m = write('pat','milestone','Verified backup','Two copies checked and reviewed')['task']
    write('pat','needs',second,first)
    write('pat','needs',m,second)
    write('pat','needs',first,m,fail=True)
    write('pat','needs',m,second,fail=True)
    write('pat','needs',m,m,fail=True)
    write('pat','needs',m,'0'*32,fail=True)
    write('pat','require',m,'lee')
    row,=queue('milestones')['tasks']
    assert row['title']=='Verified backup\nAcceptance: Two copies checked and reviewed'
    assert row['task']==m and row['needs']==[second] and row['status']=='blocked'
    assert queue('milestones')['goal']=='Make the family archive safe to retire.'
    write('pat','claim',m,fail=True)
    write('pat','claim',second,fail=True)
    write('pat','unneed',m,second)
    write('pat','unneed',m,second,fail=True)
    write('pat','needs',m,second)
    def finish(t):
        write('pat','claim',t)
        write('pat','complete',t,'183 files matched on two disks.')
    finish(first)
    finish(second)
    old_edge=head()
    write('pat','claim',m)
    write('pat','submit',m,'Both readers agreed.')
    write('pat','unneed',m,second,fail=True)
    reviewed = head()
    run('--agent','pat','--task-at',old_edge,'--request','old.reopen','reopen',first,'Expected 183 files','Only 182 opened',fail=True)
    write('pat','reopen',first,'New read error.')
    assert not queue('review')['tasks']
    write('lee','approve',m,'Old evidence',fail=True)
    write('pat','submit',m,'Old evidence',fail=True)
    write('pat','claim',second,fail=True)
    write('jo','claim',first)
    assert second in run('milestones')
    feedback=sp.run([cli,'--agent','pat','list','--json'],cwd=folder,capture_output=True,check=True)
    assert 'prerequisite' in json.loads(feedback.stderr)['next']
    write('jo','release',first)
    write('pat','release',m)
    finish(first)
    finish(second)
    earlier=head()
    write('pat','reopen',first,'Check the new drive')
    finish(first)
    finish(second)
    run('--agent','pat','--task-at',earlier,'--request','old.gate','claim',m,fail=True)
    write('pat','claim',m)
    write('pat','submit',m,'Retested both disks.')
    run('--by','lee','--at',reviewed,'approve',m,'Old evidence',fail=True)
    before_approval=head()
    write('lee','approve',m,'Retested copy 183.')
    assert all(t['status']=='done' for t in queue()['tasks'])
    run('--agent','pat','--task-at',before_approval,'--request','old.approved','reopen',first,'Expected 183 files','Only 182 opened',fail=True)
    write('pat','unneed',m,second,fail=True)
    assert queue('milestones')['tasks'][0]['status']=='done'
    separate = write('pat','create','Unrelated garden task')['task']
    finish(separate)
    original=next(t for t in queue()['tasks'] if t['task']==separate)
    write('pat','reopen',first,'New files were added.')
    assert next(t for t in queue()['tasks'] if t['task']==separate)==original
    assert all(t['status']!='done' for t in queue()['tasks'] if t['task']!=separate)
    again=queue('milestones')['tasks'][0]
    assert again['status']=='blocked' and again['invalidatedBy']==int(run('verify').split()[1])
    assert again['reviewer']=='lee' and again['last']==again['invalidatedBy']
    assert run('story').count('Verified backup')==1
    assert 'Make the family archive' in run('story')

if __name__ == '__main__':
    for fmt in ([],['--compact']):
        for test in [review,plan]:
            with tempfile.TemporaryDirectory() as folder:
                log=Path(folder)/'project.jsonl'
                run('--by','pat','init','Family archive',*fmt)
                test()
                print('PASS',test.__name__,fmt or 'v1')
    with tempfile.TemporaryDirectory() as folder:
        log=Path(folder)/'project.jsonl'
        afterlight()
        print('PASS Afterlight approval gap')
