"""Check the entry points and exercise their examples in an empty folder."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

cli = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[2]
readme = (root/'README.md').read_text()
home = (root/'manual/index.md').read_text()
session = (root/'docs/session.md').read_text()
notes = (root/'CHANGELOG.md').read_text().split('## 0.4.1')[0]
reference = readme.split('## Commands\n')[1].split('## How agents improve')[0]
missing = []

def require(label, page, *terms):
    if any(term not in page for term in terms):
        missing.append(label)

require('first input and result', readme.split('\n\n')[1], 'agent','project.jsonl','story')
require('entry point', readme[:1100], 'bash examples/first-project.sh','OK 3')
require('homepage routes', home, 'commands.md#when-a-command-fails','commands.md#text-limit')
require('reference routes', reference,'(#when-a-command-fails)','### Text limit','65,536')
require('bookmark',session[:850], '0.2.0','/releases/tag/v0.4.3','same version','--help','#build-and-test')
require('upgrade check',notes,'verify','story','head','copy','0.2.0')
require('image transcript',readme.split('## One file for the next agent')[1].split('## Short references')[0],
        '0.2.0','1,002','--agent','complete')
require('build preflight',readme.split('## Build and test')[1],'command -v','HOME','PATH')
with tempfile.TemporaryDirectory() as d:
    def call(*args, ok=True):
        p=sp.run([cli,*args],cwd=d,capture_output=True,text=True,timeout=10)
        if (p.returncode==0)!=ok:
            missing.append(args[0])
        return p.stdout if ok else p.stderr
    call('init','Preview')
    call('decision','Only the box office can reserve seats.')
    task=json.loads(call('create','Check the Saturday screening.'))['task']
    require('story to history',call('history',task),'Saturday')
    before=call('verify')
    require('example count',before,'OK 3 ')
    require('local reference',call('history','#3',ok=False),'local references')
    require('short prefix',call('history','3',ok=False),'need a task prefix')
    if 'old message `need a task prefix`' in reference:
        missing.append('current prefix error called obsolete')
    call('create','é'*32768+'a',ok=False)
    if call('verify')!=before:
        missing.append('refusal wrote')
    call('create','é'*32768)
if missing:
    print('FAIL',', '.join(missing))
    sys.exit(1)
print('PASS first project, recovery routes, current build warnings, ID and UTF-8 boundaries')
