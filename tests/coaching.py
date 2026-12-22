"""Run in a temporary project, without touching a customer history."""
from pathlib import Path
import subprocess as sp, json, sys, tempfile, os
B=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as cwd:
    os.chdir(cwd)
    head='root'
    def action(key,*args,code='accepted',binary=B):
        global head
        p=Path('project.jsonl')
        before=p.read_bytes() if p.exists() else None
        r=sp.run([binary,'--agent','editor','--at',head,'--request',key,*args],capture_output=True,text=True,timeout=8)
        hint=json.loads(r.stderr)
        assert hint['code']==code,(args,hint)
        print(key,code,hint['next'])
        if code=='needs_detail':
            assert r.returncode==1 and not r.stdout and p.read_bytes()==before
            return
        assert r.returncode==0
        event=json.loads(r.stdout)
        head=event['id']
        return event
    action('start','init','Film program review')
    action('page','create','Fix homepage',code='needs_detail')
    task=action('page','create','Keep the repeat screening available when opening night sells out','On the same film, Friday shows sold out and Saturday still has a working schedule action.')['task']
    action('take','claim',task)
    action('find','update',task,'Made changes',code='needs_detail')
    action('find','update',task,'At 375 px the Friday badge also appears on the Saturday repeat.','Read the screening record before drawing each badge.')
    action('finish','complete',task,'Checked site','Looks fine',code='needs_detail')
    action('finish','complete',task,'The team thoroughly reviewed every part of the updated festival experience across desktop and mobile, including availability, navigation and the complete customer journey.','After a comprehensive review we are satisfied that everything works as expected and the site is ready for launch.',code='needs_detail')
    action('finish','complete',task,'Opened Friday from the lineup and followed the repeat link without reloading. The old film-level flag used to hide both actions.','Friday showed sold out. Saturday still offered the calendar action. The external ticket service was outside this test.')
    if len(sys.argv)>2:
        old=head
        event=action('old','create','Fix homepage',binary=Path(sys.argv[2]))
        head=old
        assert action('old','create','Fix homepage',code='replayed')==event
