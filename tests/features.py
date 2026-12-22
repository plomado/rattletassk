"""Differential user and agent behavior. Use fixed inputs and disposable projects."""
import hashlib
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
FIXTURE=ROOT/'examples/afterlight/project.jsonl'

def same(label,before,after):
    if before!=after:
        raise ValueError(f'Feature regression in {label}. Inspect both responses before accepting.')

def expand(row,templates):
    if isinstance(row,dict):
        return row
    code,head,task,hint=row
    if templates is not None:
        hint=templates[hint].replace('{task}',task)
    return dict(code=code,head=head,task=task,next=hint)

def exchange(exe,folder,requests,mode=None):
    args=([['receipts',mode]] if mode else [])+requests
    data=''.join(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n' for a in args)
    p=sp.run([exe,'session'],input=data,cwd=folder,text=True,capture_output=True,timeout=30,check=True)
    if p.stderr:
        raise ValueError('Unexpected session stderr '+p.stderr[:160])
    lines=p.stdout.splitlines(keepends=True)
    same('one response per request',len(args),len(lines))
    rows=list(map(json.loads,lines))
    templates=None
    if mode:
        ack=rows.pop(0)
        same('mode negotiation',mode,ack.get('receipts'))
        templates=ack.get('guides')
        if mode=='guides' and not templates:
            raise ValueError('Coaching dictionary missing')
    return [expand(r,templates) for r in rows],data.splitlines(keepends=True),lines

def journey(exe,mode=None,compact=False):
    requests=[
        ['write','lead','root','a','init','Two dates, one film']+(['--compact'] if compact else []),
        ['write','lead','H1','b','create','Fix homepage'],
        ['write','lead','H1','b','create','One film, two dates\nFriday sells out before Saturday.',
         'Visitors can still save Saturday without a ticket purchase.'],
        ['task','sky','H2','c','claim','T1'],
        ['task','other','H2','d','claim','T1'],
        ['task','sky','H3','e','update','T1','At 375 px the Friday badge hides both actions.',
         'Test each date independently and preserve the literal {task} string.'],
        ['write','sky','H4','f','release','T1'],
        ['write','dawn','H5','g','claim','T1'],
        ['write','sky','H6','h','complete','T1','Opened both dates','Saturday still offered a calendar action.'],
        ['write','dawn','H6','i','complete','T1','Checked dialog','Looks fine'],
        ['write','dawn','H6','i','complete','T1','At 375 px opened Friday then Saturday.',
         'Friday was full and Saturday exported. Human approval remains outstanding.'],
        ['write','lead','H7','j','decision','Keep the offline preview private','The venue sheet is still unconfirmed.'],
        ['write','lead','H8','k','reopen','T1','A human must verify announcements.','Only the live region markup was checked.'],
        ['write','dawn','H6','i','complete','T1','At 375 px opened Friday then Saturday.',
         'Friday was full and Saturday exported. Human approval remains outstanding.'],
        ['write','lead','H9','l','note','No publication until the customer signs off.'],
        ['since','H7'],['history','T1'],['story']]
    with tempfile.TemporaryDirectory() as d:
        rows,_,_=exchange(exe,d,requests,mode)
        same('lifecycle and refusal codes',
             'accepted needs_detail accepted accepted stale accepted accepted accepted rejected needs_detail accepted accepted accepted replayed accepted snapshot snapshot snapshot'.split(),
             [r['code'] for r in rows])
        fresh,_,_=exchange(exe,d,[['story'],['history','T1']])
        same('fresh worker chronology',rows[-1]['events'],fresh[0]['events'])
        same('fresh worker history',rows[-2]['events'],fresh[1]['events'])
        return rows

def views(exe):
    with tempfile.TemporaryDirectory() as d:
        data=FIXTURE.read_bytes()
        path=Path(d)/'project.jsonl'
        path.write_bytes(data)
        events=list(map(json.loads,data.splitlines()))
        task=events[900]['task']
        calls=[[],['story'],['list'],['list','--json'],['verify'],['since',events[959]['id']],
               ['history',task[:12]],['read','998'],['--at',events[0]['id'],'verify'],
               ['--agent','dawn','story'],['--agent','dawn','history',task],
               ['--agent','dawn','--at',events[-1]['id'],'--request','review','create','Fix homepage']]
        results={}
        for args in calls:
            p=sp.run([exe,*args],cwd=d,capture_output=True,timeout=15)
            results[' '.join(args) or 'read']=(p.returncode,p.stdout,p.stderr)
            same('reads and refusals leave log untouched',data,path.read_bytes())
        summary=json.loads(results['list --json'][1])
        same('outstanding tasks',3,sum(t['status']!='done' for t in summary['tasks']))
        for number in [9,901,962,999]:
            text=events[number-1]['text'].splitlines()[0].encode()
            if text not in results['story'][1]:
                raise ValueError(f'Missing handoff context at {number}')
        return results

def available(exe):
    with tempfile.TemporaryDirectory() as d:
        modes=['rows','guides']
        replies,_,_=exchange(exe,d,[['receipts',m] for m in modes])
        return [m for m,r in zip(modes,replies) if r.get('receipts')==m]

# Only these four acceptances and one refusal may differ from the original session.
# Compare every other byte and keep the original transcript digest below.
OPEN = (
    'Claim T1 before working. If the brief lacks a test, record the customer goal, constraints and a concrete pass condition in an update.',
    'Read story before claiming T1. If the brief lacks a test, record the goal, constraints and a concrete pass condition in an update.')
TAKE = (
    'Run history T1. Before changing anything, explain the customer impact and the acceptance test. As you work, record what failed, which assumption changed, why you chose the fix and how someone else can reproduce it.',
    'Read story for decisions, then history T1. Explain who is affected and how to test the result. Record what failed, which assumption changed, why you chose the fix and how to reproduce it.')
REFUSAL = (
    'Review list --json and the task history. Only the current owner can release or complete a claim.',
    'Read story for decisions, then history for this task. Only the current owner can release or complete a claim.')
GUIDANCE = [(2,OPEN),(3,TAKE),(7,TAKE),(8,REFUSAL),(12,OPEN)]

def original(rows):
    result=rows.copy()
    for index,(old,new) in GUIDANCE:
        if rows[index]['next']==new:
            result[index]=dict(rows[index],next=old)
    return result

def compare(old,new,modes=()):
    before=views(old)
    after=views(new)
    for key in before:
        same(key,before[key],after[key])
    for compact in [False,True]:
        base=journey(old,compact=compact)
        for mode in [None,*modes]:
            current=journey(new,mode,compact)
            for index,(_,expected) in GUIDANCE:
                same(f'personal guidance at receipt {index+1}',expected,current[index]['next'])
            if mode is None:
                inline=current
            same("expanded coaching",inline,current)
            for i,(a,b) in enumerate(zip(original(base),original(current))):
                same(f'{mode or "default"} receipt {i+1}',a,b)
    return before,base

def negative_controls(views,rows):
    for name,expected,mutant in [
        ('human lost story',views['story'],(0,b'',b'')),
        ('agent lost coaching',rows[3],dict(rows[3],next='ok')),
        ('rejection lost recovery',rows[4],dict(rows[4],next='Retry')),
        ('handoff lost a decision',rows[-1],dict(rows[-1],events=rows[-1]['events'][:-1]))]:
        try:
            same(name,expected,mutant)
        except ValueError:
            continue
        raise AssertionError(name)

def pinned(outputs,rows):
    # Session-capable reference before either optimization, retained for upgrades
    # from 0.2.0. Only update after reviewing the actual transcript differences.
    h=hashlib.sha256()
    for key,(status,out,err) in outputs.items():
        for value in (key.encode(),str(status).encode(),out,err):
            h.update(len(value).to_bytes(8,'big')+value)
    same('retained CLI outputs','7381879a166c29ce53bd11d7cad6fccaff3e4d9ae249acc9bed370da806be493',
         h.hexdigest())
    same('retained session transcript','97b572f8367214b64bba00e70be45a96967e52ab5d6f4e1ce29a924ba281f672',
         hashlib.sha256(json.dumps(original(rows),sort_keys=True).encode()).hexdigest())

if __name__=='__main__':
    old,new=map(lambda p:Path(p).resolve(),sys.argv[1:3])
    modes=available(new)
    if not set(available(old)).issubset(modes):
        raise ValueError('Lost a previously supported receipt mode')
    outputs,rows=compare(old,new,modes)
    if old==new:
        pinned(outputs,rows)
    if not {'rows','guides'}.issubset(modes):
        raise ValueError('Candidate must support rows and guides')
    for mode in modes:
        sp.run([sys.executable,ROOT/'tests/session.py',new,mode],check=True,timeout=40)
        with tempfile.TemporaryDirectory() as d:
            rows2,_,wire=exchange(new,d,[['receipts','invalid'],['receipts','inline'],
                ['write','lead','root','key','init','Check reset']],mode)
            same('refuse unknown mode','invalid',rows2[0]['code'])
            same('reset inline',{'receipts':'inline'},rows2[1])
            same('restore object receipts','accepted',json.loads(wire[-1])['code'])
    negative_controls(outputs,rows)
    print('PASS 12 CLI comparisons, both storage formats, 18 session exchanges, restart and four negative controls')
