"""Print audit observations using a trusted executable. Only writes to disposable folders."""
import json
from pathlib import Path
from statistics import median
import subprocess as sp
import sys
import tempfile
import time

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root/'tests'))
from bench import generate

exe = Path(sys.argv[1]).resolve()
print(sp.check_output([exe,'--version'],text=True).strip())

with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    log = folder/'project.jsonl'

    def run(*args):
        return sp.run([exe,*args],cwd=tmp,text=True,capture_output=True,timeout=20)

    def read(*args):
        result = run(*args)
        result.check_returncode()
        return result.stdout

    def write(*args):
        return json.loads(read(*args))

    def inspect(*args):
        before = log.read_bytes() if log.exists() else None
        p = run(*args)
        after = log.read_bytes() if log.exists() else None
        print(args,p.returncode,'wrote' if before != after else 'unchanged',p.stderr.strip()[:155])

    inspect()
    write('init','Personal photos')
    marker = 'Zoë 00123 03-04 9876543210987654321'
    task = write('create',marker)['task']
    assert json.loads(read('read').splitlines()[-1])['text']==marker
    inspect('complete',task,'The backup directory exists.')
    inspect('claim','#2')
    inspect('since','3')
    write('--by','pat','claim',task)
    write('--by','pat','update',task,'Correction. Use the second drive, never the first.')
    print('Current task',json.loads(read('list','--json'))['tasks'][0])
    write('--by','pat','decision','Keep the old disk until a second restore succeeds.')
    write('--by','pat','release',task)
    write('--by','sam','claim',task)
    assert json.loads(read('list','--json'))['tasks'][0]['owner']=='sam'
    write('--by','sam','complete',task,'Restore test succeeded on the second disk.')
    print('Closed queue guidance',run('--agent','sam','list').stderr.strip())
    write('reopen',task,'Photo 183 is unreadable on the second disk.')
    assert len(read('history',task).splitlines())==7
    print('Reopened',read('verify').strip().split()[:2])
    inspect('create','--help')

for count in (50,50000):
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp)/'project.jsonl'
        head = generate(log,count)
        assert read('verify').strip()==f'OK {count} {head}'
        for args in [('list','--json'),('--at',head,'note','New restore observation')]:
            times = []
            length = log.stat().st_size
            for _ in range(21):
                start = time.perf_counter()
                result = read(*args)
                elapsed = time.perf_counter()-start
                if args[0]=='list':
                    assert len(json.loads(result)['tasks'])==count//10
                else:
                    assert json.loads(result)['seq']==count+1
                    with log.open('r+b') as f:
                        f.truncate(length)  # Only the disposable fixture is reset.
                times.append(elapsed*1000)
            samples=sorted(times[1:])
            print(count,args[0],f'median {median(samples):.2f} p95 {samples[18]:.2f} ms')

with tempfile.TemporaryDirectory() as parent:
    for name in ('DriveA','DriveB'):
        tmp = Path(parent)/name
        tmp.mkdir()
        write('init','Family photos')
        write('create','Check backup')
        print(name,read('list').strip(),read('list','--json').strip())

with tempfile.TemporaryDirectory() as tmp:
    write('init','Afterlight preview')
    write('decision','The plan is a reminder. Only the box office can reserve seats.')
    write('create','Keep the Saturday screening available when Friday sells out')
    print('Full example',read('verify').strip())
    sample = Path(tmp)/'project.jsonl'
    sample.write_bytes(b''.join(sample.read_bytes().splitlines(keepends=True)[:2]))
    print('Missing the task',read('verify').strip())
