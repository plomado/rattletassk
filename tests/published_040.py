"""Validate the downloaded 0.4.0 asset against the recorded release, not a rehearsal."""
from pathlib import Path
import hashlib, tarfile, sys
root=Path(__file__).resolve().parents[1]
results=root/'results/0.4.0'
archive=Path(sys.argv[1])
commit='b44d0f0b9bd16104f912b1a04ce4060c80899159'
name='rattletassk-0.4.0-linux-x86_64.tar.gz'
expected='967d7874920e3f07c79c3a4551bf9bd9a715df74ee067bf672c4dd9c72349d2a'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected
assert (results/(name+'.sha256')).read_text()==expected+'  '+name+'\n', 'stale archive digest'
assert (results/'SOURCE.sha256').read_text().splitlines()[0]=='# '+commit
with tarfile.open(archive,'r:gz') as tf:
    assert tf.extractfile('rattletassk/SOURCE').read().decode().strip()==commit
    assert tf.extractfile('rattletassk/VERSION').read().decode().strip()=='0.4.0'
for path in ('README.md','docs/session.md','manual/index.md'):
    text=(root/path).read_text()[:1800]
    assert '/releases/tag/v0.4.0' in text and 'unpublished' not in text and 'on hold' not in text,path
print('PASS downloaded bytes, tag source, release digest and three entry points')
