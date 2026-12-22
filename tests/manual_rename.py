"""Reject stale copies of the guide and the old command against a renamed CLI."""
from pathlib import Path
import os
import shutil
import subprocess as sp
import sys
import tempfile

root = Path(__file__).resolve().parents[1]
cli = Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    guide = folder/'manual/index.md'
    probe = folder/'tests/probes/manual_example.py'
    for dest in (guide,probe):
        dest.parent.mkdir(parents=True)
        shutil.copyfile(root/dest.relative_to(folder),dest)
    wrapper = folder/'renamed'
    wrapper.write_text("""#!/bin/sh
if [ "$1" = story ]; then echo 'story was renamed' >&2; exit 1; fi
exec "$TEST_CLI" "$@"
""")
    wrapper.chmod(0o700)
    def check(exe,status):
        result = sp.run([sys.executable,probe,exe],env=dict(os.environ,TEST_CLI=str(cli)),
                        cwd=folder,capture_output=True,text=True,timeout=30)
        assert result.returncode == status, result
        if status:
            assert 'FAIL manual/index.md — CLI maintainer' in result.stdout, result
    check(wrapper,1)
    text = guide.read_text()
    version = sp.check_output([cli,'--version'],text=True,timeout=10).split()[-1]
    swapped = text.replace('OK 3','TEMP').replace('OK 2','OK 3').replace('TEMP','OK 2')
    guide.write_text(swapped)
    check(cli,1)
    for old,new in [
            ('"$rt" story','"$rt" timeline'), ('OK 3','OK 4'), ('OK 2','OK 1'),
            ('OK 3','OK 30'), ('OK 2','OK 20'), ('`"$rt" verify`','`"$rt" obsolete`'),
            ('`"$rt" story`','`"$rt" timeline`'), ('pwd\n)','pwd'),
            ('work=$(mktemp -d) || exit 1', 'cd "$(mktemp -d)"'),
            ('--by demo decision','decision'),
            ('CLI maintainer','Former CLI maintainer'), ('verified with '+version+'.', 'verified with '+version+'1.')]:
        assert old in text, old
        guide.write_text(text.replace(old,new))
        check(cli,1)
    guide.write_text(text)
    check(cli,0)
print('PASS renamed command and stale counts identify manual/index.md and CLI maintainer')
