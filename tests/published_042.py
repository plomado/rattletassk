"""Validate the downloaded 0.4.2 asset against the recorded release, not a rehearsal."""
from pathlib import Path
import hashlib, tarfile, sys
root=Path(__file__).resolve().parents[1]
results=root/'results/0.4.2'
archive=Path(sys.argv[1])
commit='0bec5e13ae541f914a0a592d546d94b145205289'
name='rattletassk-0.4.2-linux-x86_64.tar.gz'
expected='c35363965625058f0d3f4750871bab5567d7d578c3988d09f8f2ffb47ab02d09'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==expected
assert (results/(name+'.sha256')).read_text()==expected+'  '+name+'\n', 'stale archive digest'
assert (results/'SOURCE.sha256').read_text().splitlines()[0]=='# '+commit
with tarfile.open(archive,'r:gz') as tf:
    assert tf.extractfile('rattletassk/SOURCE').read().decode().strip()==commit
    assert tf.extractfile('rattletassk/VERSION').read().decode().strip()=='0.4.2'
assert '/releases/tag/v0.4.2' in (results/'README.md').read_text()
print('PASS 0.4.2 download, source, digest and release page')
for path in ('README.md','docs/session.md','manual/index.md'):
    text=(root/path).read_text()[:1800]
    assert '/releases/tag/v0.4.2' in text and 'unpublished' not in text and 'on hold' not in text,path
assert 'Use the candidate for those features' not in (root/'manual/index.md').read_text()
print('PASS all three entry points lead to the patch')
