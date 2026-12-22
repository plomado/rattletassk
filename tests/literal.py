"""Retain the help review's counterexamples. Only use disposable directories."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

cli=Path(sys.argv[1]).resolve()
with tempfile.TemporaryDirectory() as tmp:
    def call(*args):
        return sp.check_output([cli,*args],cwd=tmp,text=True,timeout=10)
    assert json.loads(call('init','--','--compact'))['text']=='--'
    assert json.loads(Path(tmp,'project.jsonl').read_text())['v']==2
    assert 'note -- --help' not in call('--agent','pat','note','--help')
    assert 'Put --agent' not in call('--agent','pat','repair-tail','--help')
    assert json.loads(call('note','--'))['text']=='--'
    assert json.loads(call('note','--','--help'))['text']=='--help'
    assert json.loads(call('note','--','-h'))['text']=='-h'
    assert call('verify').startswith('OK 4 ')
    original=call('--request','-h','note','Key check')
    assert json.loads(original)['request']=='-h'
    assert json.loads(call('--by','--help','note','Owner check'))['by']=='--help'
    assert call('--request','-h','note','Key check')==original
    assert call('verify').startswith('OK 6 ')
print('PASS literal dashes preserve names, storage mode, request keys and notes')
