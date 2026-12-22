"""Real release writes → new claims and recovery → old reader/writer on a checked export."""
from pathlib import Path

expected_version = "rattletassk " + (Path(__file__).resolve().parents[1]/"VERSION").read_text().strip()
import json, os, subprocess as sp, sys, tempfile

if len(sys.argv) not in (4,5):
    raise SystemExit("usage: upgrade.py V02 NEW CHECKED_EXPORT [V03]")
old,cli,export=(Path(p).resolve() for p in sys.argv[1:4])
compact_writer=Path(sys.argv[4]).resolve() if len(sys.argv)==5 else cli
if len(sys.argv)==5:
    if sp.check_output([compact_writer,'--version']).strip()!=b'rattletassk 0.3.0':
        raise SystemExit('Supply a 0.3.0 executable for the historical compact project')
def run(exe,*args,ok=True):
    p=sp.run([exe,*args],cwd=work,capture_output=True,timeout=10)
    assert p.returncode==int(not ok),(args,p)
    return p.stdout
assert sp.check_output([old,'--version']).strip()==b'rattletassk 0.2.0'
assert sp.check_output([cli,'--version']).strip()==expected_version.encode()
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)/'studio'
        work.mkdir()
        log=work/'project.jsonl'
        first=compact_writer if fmt else old
        run(first,'init','Personal video archive',*fmt)
        task=json.loads(run(first,'create','Disk "2"\nkeep both 🐦\u2028originals and literal \\u2028'))['task']
        base=json.loads(run(first,'decision','Do not erase either card.'))['id']
        key=['--by','owner','--request','mine','--at',base,'claim',task]
        claim=run(first,*key)
        original=log.read_bytes()
        if fmt:
            assert original.startswith(b'{"v":2,')
            assert run(first,'verify')==run(cli,'verify')
            assert run(first,'read')==run(cli,'read')
            run(old,'verify',ok=False)
            run(old,'note','Unsafe downgrade',ok=False)
        assert run(cli,*key)==claim and log.read_bytes()==original
        stale=json.loads(claim)['id']
        run(cli,'--by','owner','release',task)
        run(cli,'--by','next','claim',task)
        head=run(cli,'verify').split()[2].decode()
        before=log.read_bytes()
        run(cli,'--by','owner','--at',stale,'complete',task,'Restore complete.',ok=False)
        assert run(cli,*key)==claim and log.read_bytes()==before
        # A stale but internally valid copy loses two events.
        log.write_bytes(original)
        run(cli,'verify')
        run(cli,'--at',head,'verify',ok=False)
        run(cli,'since',head,ok=False)
        run(cli,'--at',head,'note','Do not accept on an older copy.',ok=False)
        assert log.read_bytes()==original
        # A valid sibling can have the same count and ownership yet a different decision.
        branch=b'\n'.join(original.split(b'\n',2)[:2])+b'\n'
        log.write_bytes(branch)
        run(first,'decision','Preserve the left card only.')
        run(first,'--by','owner','claim',task)
        run(first,'--by','owner','release',task)
        run(first,'--by','next','claim',task)
        sibling=log.read_bytes()
        assert run(cli,'verify').split()[:2]==[b'OK',b'6']
        assert json.loads(run(cli,'list','--json'))['tasks'][0]['owner']=='next'
        run(cli,'--at',head,'read',ok=False)
        run(cli,'--at',head,'note','Wrong copy.',ok=False)
        assert log.read_bytes()==sibling
        log.write_bytes(before)
        canonical=run(cli,'--at',head,'read')
        result=sp.run(['bash',export,cli],env=dict(os.environ,TMPDIR=tmp),cwd=work,
                      capture_output=True,check=True,timeout=20)
        copy,=Path(tmp).glob('rattletassk.*/copy')
        assert (copy/'project.jsonl').read_bytes()==run(cli,'read')
        expected=run(cli,'list','--json')
        work=copy
        assert run(old,'verify')==run(cli,'verify')
        # Story escaping changed. Compare LF-delimited records for exact equality.
        assert run(old,'--at',head,'read')==canonical==run(cli,'--at',head,'read')
        assert run(old,'story')!=run(cli,'story')
        title=json.loads(canonical.split(b'\n')[1])['text']
        assert '\u2028' in title and r'\u2028' in title
        assert json.loads(run(cli,'story').split(b'\n')[1].split(b'] ',1)[1])==title
        assert run(old,'list','--json')==expected and run(old,*key)==claim
        assert json.loads(expected)['tasks'][0]['owner']=='next'
        run(old,'--by','next','--at',head,'update',task,'Old reader resumed after rollback.')
        assert run(old,'read')==run(cli,'read')
        assert run(old,'verify')==run(cli,'verify') and log.read_bytes()==before
        print('PASS',fmt or 'v1','old/new ownership, stale prefix, receipts, checked v1 rollback and resumed writes')
