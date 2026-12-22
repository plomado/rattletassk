"""Check user data, interrupted initialization and exact rollback on throwaway logs."""
import json, subprocess as sp, sys, tempfile
from pathlib import Path

cli,old=(Path(a).resolve() for a in sys.argv[1:3])
def run(*args,exe=cli,ok=True,**kw):
    p=sp.run([exe,*args],cwd=folder,capture_output=True,timeout=10,**kw)
    assert p.returncode==int(not ok),(args[:3],p.stderr[:150])
    return p.stdout
def objects(data):
    assert data.endswith(b'\n')
    return [json.loads(line) for line in data[:-1].split(b'\n')]
for fmt in ([],['--compact']):
    with tempfile.TemporaryDirectory() as folder:
        path=Path(folder)/'project.jsonl'
        boot=['--by','pat','--at','root','--request','open','init','A project with "quotes" and 📷',*fmt]
        run(*boot)
        first=path.read_bytes()
        for cut in (0,1,first.index(b'\xf0')+2,len(first)-1):
            path.write_bytes(first[:cut])
            run('verify',ok=False)
            run('note','Do not initialize this file',ok=False)
            if cut:
                run(*boot,ok=False)
                run('repair-tail','--at','0'*64,ok=False)
                assert path.read_bytes()==first[:cut]
                run('repair-tail','--at','root')
                backup,=Path(folder).glob('project.jsonl.tail-*')
                assert backup.read_bytes()==first[:cut] and path.read_bytes()==b''
                backup.unlink()
            assert run(*boot)==run(*boot)
        text=' \tA\r\nB\n\\n C\t 例 "quote" \\ path 🐾 e\u0301 é \u2028 next \u2029 end  '
        task=json.loads(run('create',text))['task']
        frames=[['story'],['write','pat','H1','p1','note',text],['since','H1'],['history','T1'],['story']]
        replies=objects(run('session',input=b''.join(json.dumps(f,ensure_ascii=False).encode()+b'\n' for f in frames)))
        assert len(replies)==5 and replies[1]['code']=='accepted'
        assert replies[2]['events']==[[3,'pat','note','',text]]
        assert replies[3]['events']==[[2,objects(run('read'))[1]['by'],'create','T1',text]]
        assert replies[4]['events'][-1][-1]==text
        assert json.loads(run('list','--json'))['tasks'][0]['title']==text
        assert objects(run('history',task))[0]['text']==text
        before=path.read_bytes()
        for flag in ('--at','--task-at'):
            run('--agent','pat',flag,objects(run('read'))[0]['id'],'--request','p1','claim',task,ok=False)
        assert path.read_bytes()==before
        exported=run('read')
        path.write_bytes(exported)
        assert run('read',exe=old)==exported
        print('PASS',fmt or 'v1','first-write recovery, exact literal text through session and rollback, conflicting key refused')
