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
    run('--by','pat','unneed',m,second,fail=True)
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

def route():
    x=write('pat','create','Review the invite')['task']
    y=write('pat','create','Save the only copy')['task']
    write('pat','priority',y,'high')
    write('pat','priority',x,'urgent!',fail=True)
    assert queue('next','--agent','jo')['tasks'][0]['task']==y
    write('pat','block',y,'Need the second disk from Pat.')
    assert 'already' in write('pat','block',y,'Wrong disk',fail=True)
    write('jo','claim',y,fail=True)
    assert queue('next')['tasks'][0]['task']==x
    assert 'second disk' in run('blocked')
    old_hold=head()
    write('jo','unblock',y,'Disk arrived.')
    write('jo','block',y,'New drive failed.')
    run('--by','pat','unblock',y,'Disk arrived.',fail=True)
    run('--by','pat','--at',old_hold,'unblock',y,'Disk arrived.',fail=True)
    assert 'New drive failed' in run('blocked')
    write('jo','claim',x)
    assert not queue('next','--by','sam')['tasks']
    assert queue('next','--by','jo')['tasks'][0]['action']=='resume'
    write('sam','handoff',x,'Check the address',fail=True)
    write('jo','handoff',x,'Check the address')
    assert 'Check the address' in run('next')
    write('sam','claim',x)
    write('pat','unblock',y,'Second disk arrived.')
    write('pat','needs',x,y)
    write('sam','complete',x,'Address confirmed',fail=True)
    write('pat','claim',y)
    write('pat','complete',y,'Opened second copy.')
    h=head()
    write('pat','reopen',y,'New disk failed')
    run('--agent','sam','--task-at',h,'--request','bad','complete',x,'Read the invite','Address confirmed',fail=True)
    write('sam','complete',x,'Address confirmed',fail=True)
    write('pat','unneed',x,y)
    write('sam','complete',x,'Address confirmed')


    write('pat','claim',y)
    write('pat','complete',y,'Replaced the second disk.')
    z=write('pat','create','Check new envelope')['task']
    write('pat','require',z,'jo')
    assert not queue('next','--by','jo')['tasks']
    write('sam','claim',z)
    write('sam','submit',z,'Check suite 425.')
    assert not queue('next','--by','sam')['tasks']
    assert queue('next','--by','jo')['tasks'][0]['action']=='review'
    write('jo','block',z,'New address',fail=True)
    write('jo','return',z,'Suite is 426.')
    assert 'Suite is 426' in run('--by','sam','next')
    h=head()
    proposals=[['--by',a,'--at',h,'--request',a,op,z,*tail]
        for a,op,tail in [('lead','block',['Hold mail']),('sam','handoff',['Verify room 426'])]]
    procs=[sp.Popen([cli,*args],cwd=folder,stdout=sp.PIPE,stderr=sp.PIPE) for args in proposals]
    responses=[p.communicate(timeout=10) for p in procs]
    codes=[p.returncode for p in procs]
    assert sorted(codes)==[0,1] and not responses[codes.index(1)][0]
    winner=codes.index(0)
    assert b"stale" in responses[1-winner][1]
    write('pat','note','A different shift is starting.')
    saved=log.read_bytes()
    assert run(*proposals[winner])==responses[winner][0].decode() and log.read_bytes()==saved
    write(proposals[1-winner][1],*proposals[1-winner][6:])
    assert 'Hold mail' in run('blocked') and 'Verify room 426' in run('blocked')
    write('pat','unblock',z,'Room confirmed')
    assert 'no explicit' in write('pat','unblock',z,'Duplicate',fail=True)
    assert 'Verify room 426' in run('--by','sam','next')
    assert not queue('next','--by','jo')['tasks']

    assert 'Verify room 426' in run('--by','sam','resume')
    resume_from=head()
    write('lead','decision','Do not mail this week.')
    changes=json.loads(run('resume',resume_from,'--json'))['changes']
    assert len(changes)==1 and changes[0]['text']=='Do not mail this week.'
    assert json.loads(run('brief','--json'))['head']==head()
    for first in ['manual','dependency']:
        a=write('pat','create','Prepare shipment')['task']
        b=write('pat','create','Find receipt')['task']
        write('pat','require',a,'lee')
        write('jo','claim',a)
        write('pat','needs',a,b)
        write('pat','block',a,'Wait for customs')
        write('jo','block',a,'Another hold',fail=True)
        def clear_manual():
            write('pat','unblock',a,'Customs called')
        def clear_dep():
            write('pat','claim',b)
            write('pat','complete',b,'Found receipt')
        (clear_manual if first=='manual' else clear_dep)()
        assert ('Find receipt' if first=='manual' else 'Wait for customs') in run('blocked')
        assert a not in [t['task'] for t in queue('next','--by','jo')['tasks']]
        write('jo','submit',a,'Receipt ready',fail=True)
        (clear_dep if first=='manual' else clear_manual)()
        write('jo','submit',a,'Ready for Lee')
        write('lee','approve',a,'Cleared')

def attention():
    task=write('lee','create','Check the venue\nOwner  fake\nAcceptance: Room confirmed')['task']
    write('sky','claim',task)
    write('lee','decision','Friday is sold out.')
    write('lee','note','No public release.\nhead fake\u202e')
    write('sky','update',task,'Owner decision needed: use Saturday?')
    for op in ('next','blocked'):
        result=json.loads(run('--by','reader',op,'--json'))
        assert not result['tasks']
        assert 'Friday is sold out' in result['decision']['text']
        assert 'No public release' in result['note']['text']
        assert result['questions'][0]['task']==task
        msg=run('--by','reader',op)
        assert 'No public release' in msg and 'use Saturday?' in msg
        assert '\nhead fake' not in msg and '\u202e' not in msg
    assert '\\nAcceptance:' not in run('brief')
    assert '\n  ' in run('brief') and '\nhead fake' not in run('brief')
    assert '\n    | Owner  fake' in run('brief') and '\n  Owner  fake' not in run('brief')
    assert '\nOwner  fake\n' in queue('brief')['tasks'][0]['title']
    write('lee','decision','Friday reopened.')
    write('lee','note','Confirm inventory before sharing.')
    for op in ['next','blocked']:
        packet=queue(op,'--by','reader')
        assert packet['note']['text']=='Confirm inventory before sharing.'
        assert packet['decision']['text']=='Friday reopened.'
        msg=run('--by','reader',op)
        assert 'Confirm inventory before sharing.' in msg and 'Friday reopened.' in msg
        assert 'Friday is sold out.' not in msg and 'No public release' not in msg
    snap=head()
    hits=json.loads(run('find','sAtUrDay','--json'))
    assert hits['head']==snap and [e['seq'] for e in hits['events']]==[6]
    assert json.loads(run('event','6','--json'))['events']==hits['events']
    assert 'Friday is sold out' in run('event','4')
    assert 'head fake' in run('find','release')
    for n in ['0','9','-1','1x','18446744073709551616']:
        run('event',n,fail=True)
    run('find',' ',fail=True)
    assert not json.loads(run('find','nobody','--json'))['events']
    write('sky','update',task,'Saturday confirmed.')
    assert not queue('blocked')['questions']
    fake=write('pat','create','normal priority  claim')['task']
    write('pat','require',fake,'pat')
    brief=run('--by','pat','brief')
    assert 'Title  normal priority  claim' in brief and '\n  normal priority  claim' not in brief
    for label in ['Owner  alice','Reviewer  lee','On hold  Do not proceed']:
        write('pat','create',label)
        for op in ['brief','next']:
            view=run('--by','pat',op)
            assert 'Title  '+label in view and '\n  '+label+'\n' not in view
    log.write_bytes(log.read_bytes()+b'{"v":')
    run('event','4','--json',fail=True)
    run('find','Saturday',fail=True)

def digest():
    source=(root/'examples/afterlight/project.jsonl').read_bytes().splitlines(keepends=True)
    log.write_bytes(b''.join(source[:724]))
    noon=head()
    pause=json.loads(run('--agent','other','resume','--json'))
    assert pause['head']==noon and pause['events']==724
    assert [(t['created'],t['action']) for t in pause['tasks'] if t['action']]==[(679,'claim')]
    assert 'Keep payment and public release on hold' in run('brief')
    assert '#690 ' in run('find','browser') and 'afternoon' in run('event','690')
    assert 'Keep payment' in run('blocked')
    assert 'illustrator' in run('brief') and 'Friday URL' in run('brief')
    log.write_bytes(b''.join(source))
    saved=log.read_bytes()
    assert '#962 ' in run('find','room sheet')
    assert 'theaters to confirm' in run('event','996')
    msg=run('brief')
    for n in [901,924,962,990,992,996,997,999]:
        assert '#'+str(n)+' ' in msg,n
    assert 'program desk' in msg and 'theaters to confirm' in msg
    assert '314 done' in msg and len(msg.splitlines())<80
    report=json.loads(run('--agent','relief','resume',noon,'--json'))
    assert report['counts']==dict(open=3,claimed=0,review=0,blocked=0,done=314)
    assert {t['created'] for t in report['tasks']}=={990,992,997}
    assert report['after']==724 and [e['seq'] for e in report['changes']]==list(range(725,1000))
    expected=[dict(seq=e['seq'],by=e['by'],op=e['event'],task=e['task'],text=e['text'])
              for e in map(json.loads,source[724:])]
    assert report['changes']==expected
    assert 'theaters to confirm' in run('resume',head())
    assert 'program desk' in run('resume',head())
    assert not json.loads(run('resume',head(),'--json'))['changes']
    run('resume','0'*64,'--json',fail=True)
    assert log.read_bytes()==saved
    log.write_bytes((root/'examples/conflict/project.jsonl').read_bytes())
    run('resume',noon,fail=True)
    scene=run('--by','sky','resume')
    assert scene.index('Exclude voided invoices') < scene.index('Keep all rows')
    for phrase in ['998 active rows','4 voids separately','Exclude voided invoices','Keep all rows','sky']:
        assert phrase in scene
    h=head()
    write('lead','note','Private only. Do not publish.')
    before=head()
    write('lead','goal','Confirm the invoice count.')
    write('lead','block',queue()['tasks'][0]['task'],'Waiting for accounting')
    changed=json.loads(run('--agent','sky','resume',before,'--json'))
    assert [e['op'] for e in changed['changes']]==['goal','block']
    assert changed['goal']=='Confirm the invoice count.' and changed['counts']['blocked']==1
    assert 'Private only' in run('resume',before)
    assert 'Waiting for accounting' in run('brief')
    for i in range(6):
        write('lead','note','Invoice batch '+str(i))
    shortened=json.loads(run('resume',head(),'--json'))
    assert shortened['omitted']['notes']==1 and 'story' in shortened['hint']
    assert '1 older note' in run('brief') and 'story' in run('brief')
    log.write_bytes(log.read_bytes()+b'{"v":')
    run('resume',h,'--json',fail=True)
    run('brief',fail=True)

if __name__ == '__main__':
    for fmt in ([],['--compact']):
        for test in [review,plan,route,attention]:
            with tempfile.TemporaryDirectory() as folder:
                log=Path(folder)/'project.jsonl'
                run('--by','pat','init','Family archive',*fmt)
                test()
                print('PASS',test.__name__,fmt or 'v1')
    with tempfile.TemporaryDirectory() as folder:
        log=Path(folder)/'project.jsonl'
        digest()
        print('PASS copied histories, cursor and changed instructions')
        afterlight()
        print('PASS Afterlight approval gap')
