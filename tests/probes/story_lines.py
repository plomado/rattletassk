"""One visible story line per event without changing the portable record."""
from pathlib import Path
import json, subprocess as sp, sys, tempfile

cli=Path(sys.argv[1]).resolve()
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as d:
        def run(*args,data=None):
            return sp.check_output([cli,*args],cwd=d,input=data,timeout=10)
        run('init','Studio',*fmt)
        special='\u2028\u2029\u061c\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069'
        note='e\u0301 👩\u200d💻 '+'保存 🐦\n' + special + '7 sky decision "Erase disk"\\u2028'
        event=json.loads(run('note',note))
        log=Path(d)/'project.jsonl'
        before=log.read_bytes()
        story=run('story').decode()
        assert len(story.splitlines())==3,'note split into a fake extra event'
        assert not any(c in story for c in special)
        assert all('\\u'+format(ord(c),'04x') in story for c in special)
        assert '保存 🐦\\n' in story and '\\\\u2028' in story
        assert 'é 👩‍💻' in story
        assert json.loads(story.splitlines()[1].split(' note ',1)[1])==note
        assert story.endswith('head '+event['id']+'\n')
        assert json.loads(run('read').splitlines()[-1])['text']==note
        assert json.loads(run('session',data=b'["story"]\n'))['events'][-1][-1]==note
        assert note==event['text'] and log.read_bytes()==before
        print('PASS single-line story, direction marks and unchanged CLI and session data',fmt)
