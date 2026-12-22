"""Measure complete CLI calls on one synthetic log. No global cache flush."""
import hashlib, json, os, pathlib, subprocess, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from statistics import median

ROOT = pathlib.Path(__file__).resolve().parents[1]
BINS = [ROOT / "bin" / name for name in ("rattletassk", "rattletassk-rust")]


def generate(path, n):
    last = 'root'
    with path.open('wb') as dest:
        for seq in range(1, n+1):
            op = 'init' if seq == 1 else ('create' if seq % 10 == 2 else 'note')
            task = f'{seq:032x}' if op == 'create' else ''
            body = (f'{{"v":1,"seq":{seq},"prev":"{last}","at":1700000000,'
                    f'"by":"bench","request":"r{seq}","event":"{op}",'
                    f'"task":"{task}","text":"Review workspace picker {seq}"').encode()
            last = hashlib.sha256(body).hexdigest()
            dest.write(body + b',"id":"' + last.encode() + b'"}\n')
        dest.flush()
        os.fsync(dest.fileno())
    return last


def measure(binary, *args):
    raw = subprocess.check_output(['./measure', binary, *args]).split()
    return float(raw[0]), int(raw[1])


def cool(path):
    # Scoped hint, never drop the machine's page cache.
    with path.open('rb') as f:
        os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)


def run(n):
    log = pathlib.Path('project.jsonl')
    last = generate(log, n)
    length = log.stat().st_size
    for binary in BINS:
        cool(log)
        first = measure(binary, 'verify')
        again = [measure(binary, 'verify') for _ in range(3)]
        assert subprocess.check_output([binary,'verify']).decode().strip() == f'OK {n} {last}'
        appends = []
        cool(log)
        for _ in range(4):
            appends.append(measure(binary, '--at', last, 'note', 'next')[0])
            with log.open('r+b') as f:  # restore this disposable benchmark fixture only
                f.truncate(length)
                os.fsync(f.fileno())
        print(json.dumps(dict(binary=binary.name, bytes=binary.stat().st_size, events=n,
            log_bytes=length, first_verify_ms=first[0], warm_verify_ms=median(x[0] for x in again),
            peak_kib=max(x[1] for x in [first]+again), first_append_ms=appends[0],
            warm_append_ms=median(appends[1:]))), flush=True)


def writers(n):
    for binary in BINS:
        log = pathlib.Path('project.jsonl')
        generate(log, 1000)
        start = time.perf_counter()
        with ThreadPoolExecutor(n) as pool:
            list(pool.map(lambda i: subprocess.check_call([binary, '--request', f'p{i}', 'note',
                        f'worker {i}'], stdout=subprocess.DEVNULL), range(n)))
        ms = round((time.perf_counter()-start)*1000, 2)
        assert int(subprocess.check_output([binary,'verify']).split()[1]) == 1000+n
        print(json.dumps(dict(binary=binary.name, writers=n, total_ms=ms)), flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        os.chdir(d)
        subprocess.check_call(["cc","-O2",ROOT / "tests/measure.c","-o","measure"])
        for count in (2, 10, 50):
            writers(count)
        for size in (1000, 10000, 100000, 1000000):
            run(size)
