"""A failed export must never leave a usable but stale project at the destination."""
from pathlib import Path
import os, subprocess as sp, sys, tempfile

root=Path(__file__).resolve().parents[2]
cli=Path(sys.argv[1]).resolve()
script=root/'examples/checked-export.sh'
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory(prefix='export test ') as tmp:
        parent=Path(tmp)
        src=parent/'source'
        src.mkdir()
        def run(*args,folder=src):
            return sp.check_output([cli,*args],cwd=folder,timeout=10)
        run('init','Disk archive',*fmt)
        run('create','Wipe original after copy')
        run('decision','Hold original until independent restore')
        log=src/'project.jsonl'
        saved=log.read_bytes()
        expected=run('verify')
        wrapper=parent/'fault'
        wrapper.write_text("""#!/bin/bash
set -eu
if [[ " $* " == *" read "* ]]; then
    case $MODE in
        boundary) "$REAL" read | head -n 2; exit 1 ;;
        torn) "$REAL" read | head -c 117; exit 1 ;;
        kill) "$REAL" read | head -n 2; kill -KILL $$ ;;
        short) "$REAL" read | head -n 2; exit 0 ;;
        late) "$REAL" "$@"; "$REAL" note 'A concurrent change' >/dev/null; exit 0 ;;
    esac
fi
exec "$REAL" "$@"
""")
        wrapper.chmod(0o700)
        for mode in ['boundary','torn','kill','short','ok','late']:
            dest=parent/mode
            dest.mkdir()
            env=dict(os.environ,REAL=str(cli),rt=str(wrapper),MODE=mode,TMPDIR=str(dest),CDPATH=str(src))
            p=sp.run(['bash',script],cwd=src,env=env,capture_output=True,timeout=15)
            assert log.read_bytes()==saved if mode!='late' else log.read_bytes().startswith(saved)
            copies=list(dest.rglob('project.jsonl'))
            if mode!='ok':
                if not p.returncode or b'Verified copy' in p.stdout or copies:
                    raise SystemExit('FAIL '+mode+' left a live project or claimed success')
                continue
            p.check_returncode()
            copy,=copies
            assert b'Verified copy' in p.stdout and str(copy.parent).encode() in p.stdout
            assert run('verify',folder=copy.parent)==expected
            assert copy.read_bytes()==run('read')
            assert copy.stat().st_mode & 0o077 == 0
print('PASS checked export rejected interrupted, short and changing histories and preserved exact portable copies')
