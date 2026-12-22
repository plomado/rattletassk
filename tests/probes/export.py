"""A failed export must never leave a usable but stale project at the destination."""
from pathlib import Path
import os, resource, signal, subprocess as sp, sys, tempfile

root=Path(__file__).resolve().parents[2]
cli=Path(sys.argv[1]).resolve()
script=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'examples/checked-export.sh'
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
        fork=parent/'other'
        fork.mkdir()
        run('init','Another copy',folder=fork)
        run('create','Other work',folder=fork)
        run('note','Wrong branch',folder=fork)
        wrapper=parent/'fault'
        wrapper.write_text("""#!/bin/bash
set -eu
if [[ $MODE == checking && $PWD == */.checking ]]; then
    (cd "$SOURCE" && "$REAL" note 'Change during private verify' >/dev/null)
fi
if [[ " $* " == *" read "* ]]; then
    case $MODE in
        boundary) "$REAL" read | head -n 2; exit 1 ;;
        torn) "$REAL" read | head -c 117; exit 1 ;;
        kill) "$REAL" read | head -n 2; kill -KILL $$ ;;
        short) "$REAL" read | head -n 2; exit 0 ;;
        fork) cat "$OTHER"; exit 0 ;;
        second)
            "$REAL" "$@"
            if [[ -f $TMPDIR/once ]]; then "$REAL" note 'Decision after second read' >/dev/null; fi
            touch "$TMPDIR/once"
            exit 0 ;;
        late) "$REAL" "$@"; "$REAL" note 'A concurrent change' >/dev/null; exit 0 ;;
    esac
fi
exec "$REAL" "$@"
""")
        wrapper.chmod(0o700)
        shim=parent/'mv'
        shim.write_text("""#!/bin/bash
set -eu
/usr/bin/mv "$@"
if [[ $MODE == interrupt && ${!#} == */.checking/project.jsonl ]]; then
    kill -INT "$PPID"
fi
""")
        shim.chmod(0o700)
        def short_file():
            signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
            size=len(run_bytes)
            resource.setrlimit(resource.RLIMIT_FSIZE,(size,size))
        run_bytes=run('read').split(b'\n')[0]+b'\n'
        for mode in ['interrupt','kernel','boundary','torn','kill','short','fork','ok','late','second','checking']:
            log.write_bytes(saved)
            dest=parent/mode
            dest.mkdir()
            env=dict(os.environ,PATH=str(parent)+':/usr/bin:/bin',SOURCE=str(src),OTHER=str(fork/'project.jsonl'),REAL=str(cli),rt=str(wrapper),MODE=mode,TMPDIR=str(dest),CDPATH=str(src))
            p=sp.run(['bash',script],cwd=src,env=env,capture_output=True,timeout=15,
                     preexec_fn=short_file if mode=='kernel' else None)
            if mode=='kernel':
                part,=dest.rglob('events.partial')
                assert part.read_bytes()==run_bytes
            assert log.read_bytes()==saved if mode not in ('late','second','checking') else log.read_bytes().startswith(saved)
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
