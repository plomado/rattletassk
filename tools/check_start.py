"""Check the public first commands and isolate the installed binary from PATH."""
from pathlib import Path
import os, shutil, subprocess as sp, sys, tempfile

package=Path(sys.argv[1]).resolve()
lines=(package/'START.txt').read_text().splitlines()
for command in ['sha256sum -c SHA256SUMS && bash first-run.sh','rt="$PWD/rattletassk"']:
    if lines.count('  '+command)!=1:
        sys.exit('Incorrect command in START.txt: '+command)
if not any('run "$rt" init "My project"' in line for line in lines):
    sys.exit('Use the verified absolute path for init')
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    decoy=root/'bundle'
    decoy.mkdir()
    (decoy/'rattletassk').write_text('#!/bin/sh\nexit 79\n')
    (decoy/'rattletassk').chmod(0o700)
    actual=root/'bundle\n'
    actual.mkdir()
    for name in ['first-run.sh','platform.sh','rattletassk']:
        shutil.copy2(package/name,actual/name)
    p=sp.run(['bash','first-run.sh'],cwd=actual,env=dict(PATH='/usr/bin:/bin',TMPDIR=tmp,HOME=tmp),
             capture_output=True,text=True,timeout=10)
    if p.returncode or 'OK 2 ' not in p.stdout:
        sys.exit('First run lost the exact package path')
