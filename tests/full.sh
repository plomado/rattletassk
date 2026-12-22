#!/usr/bin/env bash
# A 128 KiB private filesystem. Never allocate filler outside that mount.
set -euo pipefail
cli=$(realpath "$1")
d=$(mktemp -d)
trap 'rmdir "$d"' EXIT
unshare -Urnm --propagation private bash -euc '
  mount -t tmpfs -o size=128k tmpfs "$1"
  cd "$1"
  [[ $(stat -f -c %T .) == tmpfs && $(stat -f -c %b .) -le 128 ]]
  python3 - "$2"
' _ "$d" "$cli" <<'PY'
from pathlib import Path
import json,subprocess as sp,sys
def run(*args):
    return sp.run([sys.argv[1],*args],capture_output=True,text=True,timeout=10)
start=json.loads(run('init','Storage rehearsal').stdout)
original=Path('project.jsonl').read_bytes()
Path('filler').write_bytes(b'x'*(124*1024))
args=['--agent','sky','--at',start['id'],'--request','keep.1','note','scan '*3000]
p=run(*args)
print(p.stderr.strip())
assert p.returncode and 'No space left' in p.stderr and 'append' in p.stderr
Path('filler').unlink()
damaged=Path('project.jsonl').read_bytes()
assert damaged.startswith(original)
suffix=damaged[len(original):]
if suffix:
    Path('backup').write_bytes(damaged)
    assert 'unfinished tail' in run('verify').stderr
    run('repair-tail','--at',start['id']).check_returncode()
    assert [p.read_bytes() for p in Path('.').glob('project.jsonl.tail-*')]==[suffix]
assert Path('project.jsonl').read_bytes()==original
run('verify').check_returncode()
first=run(*args)
first.check_returncode()
assert run(*args).stdout==first.stdout
assert run('verify').stdout.startswith('OK 2 ')
print('PASS full append stopped. Preserved',len(suffix),'bytes. Same key produced exactly one event.')
PY
