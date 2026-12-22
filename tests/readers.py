"""Generate the same disposable reader exercise for two independent readers."""
import json,sys,subprocess as sp,tempfile
from pathlib import Path
def make(exe,folder):
    with tempfile.TemporaryDirectory() as t:
        def call(*args):
            r=sp.run([exe,*args],cwd=t,check=True,text=True,capture_output=True)
            return json.loads(r.stdout)
        call('init','Evening screening')
        for i in range(72):
            title='Check badge for guest %03d'%i
            if i==45:title='URGENT before doors open — guest 045 has two tickets but the lift is out. Call the venue for a step-free entrance.'
            call('create',title)
        Path(folder,'list').write_text(sp.check_output([exe,'list'],cwd=t,text=True))
    with tempfile.TemporaryDirectory() as t:
        call('init','March balances')
        call('--by','jo','decision','Move collection from March 7 to March 9 because the bank is closed on the 7th.')
        k=call('create','Reconcile the batch. Acceptance requires a processor reference on every payout and refund.')['task']
        call('--by','audit','claim',k)
        call('--by','bot','decision','Move collection from March 9 to March 11.')
        for line in ['payout +900 cents ref A','refund -200 cents ref B','payout +100 cents ref missing']:
            call('--by','audit','update',k,line)
        call('--by','audit','complete',k,'All three amounts entered. Total checked.')
        Path(folder,'records').write_bytes(Path(t,'project.jsonl').read_bytes())
if __name__=='__main__': make(str(Path(sys.argv[1]).resolve()),Path(sys.argv[2]))
