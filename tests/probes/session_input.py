"""Separate transport errors from EOF, syntax errors and invalid UTF-8 on Linux."""
import errno, json, os, subprocess as sp, sys, tempfile
from pathlib import Path

cli = Path(sys.argv[1]).resolve()
errors = []
def run(*args, status=0, **kwargs):
    p = sp.run([cli, *args], cwd=folder, timeout=10, capture_output=True, **kwargs)
    assert p.returncode == status, (args, p)
    return p

def interrupted(fd, replies, cause):
    p = run('session', stdin=fd, status=1)
    assert [json.loads(line)['code'] for line in p.stdout.splitlines()] == replies, p
    if (b'I/O failed during session input' not in p.stderr or b'UTF-8' in p.stderr
            or f"(os error {cause})".encode() not in p.stderr
            or b'original request key' not in p.stderr or b'Verify' not in p.stderr):
        errors.append(p.stderr)

for options in ([], ['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        log = Path(folder)/'project.jsonl'
        fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
        try:
            interrupted(fd, [], errno.EISDIR)
        finally:
            os.close(fd)
        with open('/dev/null','wb') as denied:
            interrupted(denied, [], errno.EBADF)
        with open('/dev/null','rb') as empty:
            eof = run('session', stdin=empty)
            assert not eof.stdout and not eof.stderr
        assert not log.exists()
        init = json.dumps(['write','sam','root','start','init','Keep the originals',*options]).encode()
        note = b'["write","sam","H1","hold","note","Do not erase the old drive"]'
        # Leave the writer open. An I/O error after a full array is not EOF.
        r, w = os.pipe()
        try:
            os.set_blocking(r, False)
            payload = init + b'\n' + note
            assert os.write(w, payload) == len(payload)
            interrupted(r, ["accepted"], errno.EAGAIN)
        finally:
            os.close(w)
            os.close(r)
        saved = log.read_bytes()
        assert [json.loads(x)['request'] for x in run('read').stdout.splitlines()] == ['start']
        cut = run('session', input=init+b'\n'+note[:-2]+b'\xc3', status=1)
        assert b'session input must be UTF-8' in cut.stderr and b'I/O failed' not in cut.stderr
        assert json.loads(cut.stdout)['code'] == 'replayed' and log.read_bytes() == saved
        bad = run('session', input=init+b'\n'+note[:-1])
        assert not bad.stderr and [json.loads(x)['code'] for x in bad.stdout.splitlines()] == ['replayed','invalid']
        assert log.read_bytes() == saved
        for code in ('accepted', 'replayed'):
            eof = run('session', input=init+b'\n'+note)
            assert not eof.stderr and [json.loads(x)['code'] for x in eof.stdout.splitlines()] == ['replayed',code]
            assert run('verify').stdout.startswith(b'OK 2 ')
            if code == 'accepted':
                saved = log.read_bytes()
            assert log.read_bytes() == saved
        assert [json.loads(x)['request'] for x in run('read').stdout.splitlines()] == ['start','hold']
        # Force refills inside a multibyte character, with another frame queued.
        prefix = b'["write","sam","H1","long","note","'
        text = 'x' * (8191-len(prefix)) + '€' * 5000
        frame = prefix + text.encode() + b'"]\n'
        p = run('session', input=b'["story"]\n' + frame + frame + b'["story"]\n')
        assert not p.stderr
        rows = [json.loads(line) for line in p.stdout.splitlines()]
        assert [r['code'] for r in rows] == ['snapshot','accepted','replayed','snapshot']
        assert rows[-1]['events'][-1][-1] == text and run('verify').stdout.startswith(b'OK 3 ')
assert not errors, errors
print('PASS both formats, failed reads, damaged frames, complete EOF, retries and large frames')
