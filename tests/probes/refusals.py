"""Try every refused transition on same-title tasks and resume via the chosen CLI."""
from pathlib import Path
import os, subprocess as sp, sys, json, tempfile, shutil, shlex
source=Path(sys.argv[1]).resolve()
missing=[]
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        here=Path(d)
        cli=here/"Rattle's tools"
        shutil.copy(source,cli)
        decoy=here/'rattletassk'
        decoy.write_text('#!/bin/sh\ntouch wrong-cli\nexit 1\n')
        decoy.chmod(0o700)
        log=here/'project.jsonl'
        def call(*args):
            return sp.run([cli,*args],cwd=d,capture_output=True,text=True,timeout=10,
                          env=dict(os.environ,PATH=d+':/usr/bin:/bin',USER='sam'))
        def write(*args):
            p=call(*args)
            p.check_returncode()
            return json.loads(p.stdout)
        def refuse(args,*wanted):
            before=log.read_bytes()
            p=call(*args)
            assert p.returncode==1 and not p.stdout and before==log.read_bytes()
            number=next((x for x in wanted if x.startswith('#')),None)
            if number:
                action=args[2] if args[0]=='--by' else args[0]
                prefix=f'rattletassk: {action} refused for task {number}. '
                if not p.stderr.startswith(prefix):
                    missing.append(('wrong action or story number',p.stderr[:80]))
                # A change from #2 to #20 must not count as the same spoken reference.
                assert not p.stderr.replace(number+'.',number+'0.').startswith(prefix)
            if any(t not in p.stderr for t in wanted):
                missing.append((args[0],p.stderr.strip()[:115]))
            assert 'ERASE' not in p.stderr and '\x1b' not in p.stderr
            return p.stderr.strip()
        write('init','Studio',*fmt)
        a,b=[write('create','ERASE\nKeep?')["task"] for _ in range(2)]
        write('claim',a)
        write('complete',a,'Restored.')
        write('decision','Keep both cards.')
        for op,extra in [('update',['ERASE']),('claim',[]),('complete',['ERASE']),('release',[])]:
            refuse([op,a,*extra],op,'#2',a,'Already complete','Nothing changed','story','reopen')
        refuse(['reopen',b,'ERASE'],'reopen','#3',b,'open','story','update')
        refuse(['history','#2'],'without brackets','story')
        refuse(['claim','['+a+']'],'without brackets','story')
        write('reopen',a,'Playback failed after restoring.')
        refuse(['release',a],'release','#2',a,'open','Nothing changed','story')
        refusal=refuse(['--by','alex','complete',a,'ERASE'],'#2',a,'Task is open','story','same executable','--by alex --at')
        if 'Claim arguments: ' in refusal:
            args=shlex.split(refusal.split('Claim arguments: ')[1])
            assert args==['--by','alex','--at',call('verify').stdout.split()[2],'claim',a]
            write('decision','Do not start a new restore.')
            refuse(args,'stale')
        else:
            missing.append(('no guarded arguments',refusal[:110]))
        write('--by','alex','claim',a)
        refuse(['--by','alex','claim',a],'claim','#2',a,'already','alex','story')
        for op,extra in [('claim',[]),('release',[]),('complete',['ERASE']),('reopen',['ERASE'])]:
            refuse([op,a,*extra],op,'#2',a,'alex','story','Nothing changed')
        head=write('update',a,'Another worker observed a missing audio track.')['id']
        msg=refuse(['--agent','sam','--at',head,'--request','retry','claim',a])
        assert json.loads(msg)['code']=='rejected'
        write('--by','alex','release',a)
        fresh=refuse(['--by','sam','complete',a,'ERASE'],'#2','Task is open')
        if 'Claim arguments: ' in fresh:
            write(*shlex.split(fresh.split('Claim arguments: ')[1]))
            write('complete',a,'Two successful restores.')
        assert not (here/'wrong-cli').exists()
if missing:
    sys.exit('FAIL refusals '+str(missing[:4]))
print('PASS duplicate titles, all five actions, post-reopen state, guarded recovery and agent refusal')
