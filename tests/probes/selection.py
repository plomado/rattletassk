"""The program probed for safety must be the program selected for the release."""
import json, os, subprocess as sp, sys, tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[2]
exe=Path(sys.argv[1]).resolve()
version=(root/'VERSION').read_text().strip()
tool=[sys.executable,root/'tools/release.py']
def need(ok,msg):
    if not ok:
        print('FAIL',msg)
        sys.exit(1)

with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    binpath=folder/'tools with spaces'
    binpath.mkdir()
    here=folder/'rattletassk'
    selected=binpath/'rattletassk'
    env=dict(os.environ,PATH=str(binpath)+os.pathsep+os.environ['PATH'],REAL_CLI=str(exe),RATTLETASSK='rattletassk')
    def run(*args,**other):
        return sp.run(args,cwd=folder,env=dict(env,**other),capture_output=True,text=True,timeout=45)
    def call(*args):
        r=run(*args)
        r.check_returncode()
        return r.stdout
    def unsafe(path):
        # A same-version binary that treats a help request as a write.
        path.write_text("""#!/bin/sh
if [ "$1" = create ] && [ "$2" = --help ]; then
  touch mistaken-write
fi
exec "$REAL_CLI" "$@"
""")
        path.chmod(0o700)
    log=folder/'project.jsonl'
    head=json.loads(call(exe,'init','Selection'))['id']
    run(*tool,'plan',version,'--agent','pat','--at',head,RATTLETASSK=str(exe)).check_returncode()
    for row in log.read_bytes().splitlines()[1:5]:
        task=json.loads(row)['task']
        call(exe,'--by','pat','claim',task)
        call(exe,'--by','pat','complete',task,'Disposable test')
    before=log.read_bytes()
    def ready(name):
        p=run(*tool,'ready',version,RATTLETASSK=str(name))
        need(log.read_bytes()==before and not (folder/'mistaken-write').exists(),'readiness modified the original directory')
        return p
    unsafe(selected)
    here.symlink_to(exe)
    bad=ready(selected)
    assert bad.returncode==1 and 'help wrote' in bad.stderr,bad
    assert ready(here).returncode==0
    p=ready('rattletassk')
    need(p.returncode==1 and 'help wrote' in p.stderr,'ready approved the unsafe PATH executable through a different local file')
    selected.unlink()
    here.unlink()
    selected.symlink_to(exe)
    unsafe(here)
    need(ready('rattletassk').returncode==0,'a conflicting current-directory executable replaced the selected one')
    need('help wrote' in ready('./rattletassk').stderr,'explicit relative path was searched on PATH')
    here.unlink()
    need(ready('rattletassk').returncode==0,'PATH lookup needs a duplicate in the project folder')
    here.symlink_to(here)
    need(ready('rattletassk').returncode==0,'unrelated symlink loop in project folder affected readiness')
    here.unlink()
    unsafe(here)
    stable=binpath/'trusted'
    stable.write_text("""#!/bin/sh
if [ "$1" = read ]; then
  ln -sf "$PWD/rattletassk" "$(dirname "$0")/rattletassk" || exit 1
fi
exec "$REAL_CLI" "$@"
""")
    stable.chmod(0o700)
    selected.unlink()
    selected.symlink_to(stable)
    need(ready('rattletassk').returncode==0 and selected.resolve()==here,
         'retargeting a symlink after the initial read switched programs')
    p=ready('not-installed-rattletassk')
    need(p.returncode and 'not-installed-rattletassk' in p.stderr and 'Traceback' not in p.stderr,'missing CLI failed without recovery guidance')
    # The improvement gate must inspect this same log, not a namesake in cwd.
    selected.unlink()
    selected.symlink_to(exe)
    marker=folder/'picked-local'
    here.write_text('#!/bin/sh\ntouch picked-local\nexit 79\n')
    here.chmod(0o700)
    expected='head '+json.loads(before.splitlines()[-1])['id']
    for action in ('status','gate'):
        def inspect(name):
            return run(sys.executable,root/'tools/improve.py',action,RATTLETASSK=name)
        for name in ('rattletassk',str(selected)):
            p=inspect(name)
            need(p.returncode==0 and p.stdout.splitlines()==[expected] and not marker.exists(),
                 action+' picked the current directory instead of the selected CLI')
        bad=inspect('absent-picker-probe')
        need(bad.returncode and 'Cannot run' in bad.stderr and 'RATTLETASSK' in bad.stderr
             and 'Traceback' not in bad.stderr,'no executable recovery instructions')
        need(inspect('./rattletassk').returncode and marker.exists(),'explicit path ignored')
        marker.unlink()
    here.unlink()
    pinned=binpath/'check pin'
    pinned.write_text('#!/bin/sh\ntest "$RATTLETASSK" = "$0" || exit 77\nexec "$REAL_CLI" "$@"\n')
    pinned.chmod(0o700)
    selected.unlink()
    selected.symlink_to(pinned)
    need(inspect('rattletassk').stdout.splitlines()==[expected],'child received an unpinned name')
    pinned.chmod(0o600)
    need('Cannot run' in inspect(str(pinned)).stderr,'missing execute permission did not explain recovery')
    need(run(sys.executable,root/'tools/improve.py','--help',RATTLETASSK='missing-picker').returncode==0,
         'help should work without an installed command')
    need(log.read_bytes()==before,'selection changed the log')
print('PASS the selected program handles release reads, version, isolated help and the final guarded snapshot')
