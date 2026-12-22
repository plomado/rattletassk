"""Validate the downloaded 0.4.3 asset against the recorded release, not a rehearsal."""
from pathlib import Path
import hashlib, tarfile, sys
root=Path(__file__).resolve().parents[1]
results=root/'results/0.4.3'
archive=Path(sys.argv[1])
commit='76dc0749a77a4e641b96a96995238236817d1fe5'
name='rattletassk-0.4.3-linux-x86_64.tar.gz'
expected='a11846c23b295854aaafe23e451ba3d5b84ffccc94b41b811fa1690575f89669'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected
assert (results/(name+'.sha256')).read_text()==expected+'  '+name+'\n', 'stale archive digest'
assert (results/'SOURCE.sha256').read_text().splitlines()[0]=='# '+commit
with tarfile.open(archive,'r:gz') as tf:
    assert tf.extractfile('rattletassk/SOURCE').read().decode().strip()==commit
    assert tf.extractfile('rattletassk/VERSION').read().decode().strip()=='0.4.3'
assert '/releases/tag/v0.4.3' in (results/'README.md').read_text()
print('PASS 0.4.3 download, source, digest and release page')
