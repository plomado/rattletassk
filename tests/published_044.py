"""Verify the 0.4.4 download in a new home using the executable and decoder it ships."""
import hashlib, json, os, runpy, subprocess as sp, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
archive = Path(sys.argv[1]).resolve()
source = 'b5a5aad29482bcf6f1d8d912616780d25c03bb97'
digest = 'a99a5f946bddbc7cb8b9eda4700a3cb2cde0e97411ff5b6db7064eb06ea6863a'
name = 'rattletassk-0.4.4-linux-x86_64.tar.gz'
if not __debug__ or hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    sys.exit('Enable assertions and verify the public 0.4.4 archive digest before extraction.')
assert archive.with_name(name+'.sha256').read_text() == digest+'  '+name+'\n'
with tempfile.TemporaryDirectory() as tmp:
    home = Path(tmp)
    kit = home/'rattletassk'
    env = dict(PATH='/usr/bin:/bin', HOME=tmp, TMPDIR=tmp, USER='demo', PYTHONDONTWRITEBYTECODE='1')
    def run(*args, cwd=kit, data=None):
        return sp.check_output(args, cwd=cwd, input=data, env=env, text=True, timeout=60)
    run('tar','-xzf',archive,cwd=home)
    run('sha256sum','--quiet','-c','SHA256SUMS')
    assert (kit/'SOURCE').read_text().strip() == source
    assert (kit/'VERSION').read_text().strip() == '0.4.4'
    run('bash','./platform.sh')
    cli = kit/'rattletassk'
    assert run(cli,'--version').strip() == 'rattletassk 0.4.4'
    starter = run('bash','first-run.sh')
    folder = Path(starter.splitlines()[-1])
    assert folder.parent == home
    state = run(cli,'verify',cwd=folder)
    assert state.startswith('OK 2 ') and state in starter
    print('PASS downloaded kit, source, checksums, platform, version and reopened practice')
    for probe in ('standalone_help','replay_gap'):
        print(run(sys.executable,root/'tests/probes'/(probe+'.py'),cli,cwd=home).strip())
    guide = (kit/'session.md').read_text()
    sample = kit/'examples/session_receipts.py'
    assert '```python\n'+sample.read_text()+'```' in guide
    decode = runpy.run_path(str(sample))['decode']
    frames = guide.split('```jsonl\n')[1].split('```')[0]
    assert len(frames.splitlines()) == 7
    for mode in ('inline','rows','guides'):
        work = home/mode
        work.mkdir()
        data = json.dumps(['receipts',mode])+'\n'+frames
        ack,*replies = map(json.loads,run(cli,'session',cwd=work,data=data).splitlines())
        assert ack['receipts'] == mode
        rows = [decode(reply,ack) for reply in replies]
        assert [r['code'] for r in rows] == ['accepted']*3+['snapshot','accepted','accepted','snapshot']
        assert [r[2] for r in rows[-1]['events']] == ['update','complete']
        assert run(cli,'verify',cwd=work).startswith('OK 5 ')
        for broken in (['accepted','','T1','claim'],dict(rows[2],head=''),dict(rows[2],next='\u3164')):
            try:
                decode(broken,ack)
            except ValueError:
                continue
            raise AssertionError('accepted a damaged success')
    print('PASS shipped decoder on actual guide, 3 modes and malformed success refusals')

# Keep the live entry-point check with the current release.
root = Path(__file__).resolve().parents[1]
for path in ('README.md','docs/session.md','manual/index.md'):
    text=(root/path).read_text()[:1800]
    assert '/releases/tag/v0.4.4' in text and 'unpublished' not in text and 'on hold' not in text,path
assert 'Use the candidate for those features' not in (root/'manual/index.md').read_text()
print('PASS all three entry points lead to the patch')
