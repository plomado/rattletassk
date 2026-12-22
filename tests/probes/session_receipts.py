"""Exercise the reviewed Python example, never execute text from a project file."""
import json, runpy, subprocess as sp, sys, tempfile
from pathlib import Path

exe = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[2]
guide = Path(sys.argv[2]) if len(sys.argv) > 2 else root/'docs/session.md'
module = root/'examples/session_receipts.py'
assert '```python\n'+module.read_text()+'```' in guide.read_text(), 'guide and tested example differ'
decode = runpy.run_path(str(module))['decode']
rows = {'receipts':'rows'}
bad = [
    ['accepted','','T1','Review story'], ['accepted','H0','T1','Review story'],
    ['accepted','H1','T01','Review story'], ['accepted','H1',None,'Review story'],
    ['accepted','H1','T1',42], ['accepted','H1','T1','  '],
    ['accepted','H1','T1'], ['accepted','H1','T1','ok',1], ['stale','H1','T1','ok'],
    ['accepted','H١','T1','Review story'], ['accepted','H1','H2','Review story'],
    {'code':'accepted'}, {'code':'replayed','head':'H1','task':'','next':'','reviewSince':'T2'},
]
def refuse(reply, ack):
    try:
        decode(reply, ack)
    except ValueError:
        return
    raise SystemExit('FAIL malformed success decoded: '+repr(reply))
valid = dict(code='accepted', head='H2', task='T1', next='Review story')
assert decode(valid, {'receipts':'inline'}) == valid
bad.extend([valid, dict(valid, reviewSince='H2'), dict(valid, task='', reviewSince='H1'),
            dict(valid, code='replayed', task='', reviewSince='H1')])
for blank in ('\u3164', '\u115f', '\u1160', '\uffa0', '\u200b', '\u2060', '\x00', '\x1b[31m'):
    bad.append(['accepted','H2','T1',blank])
for reply in bad:
    refuse(reply, rows)
for ack in ({'receipts':'inline'}, {'receipts':'unknown'}, None):
    refuse(['accepted','H2','T1','Review story'], ack)
refuse(['accepted','H2','T1','claim'], {'receipts':'guides','guides':{}})
for reply in [
    dict(code='replayed',head='H2',task='T1',next='Run since H1',reviewSince='T2'),
    dict(code='accepted',head='H2',task='T1',next='claim'),
    ['accepted','H2','T1','claim'],
]:
    refuse(reply, rows)
for key, value in [('claim','  '),('unknown','Read story'),('claim',42)]:
    refuse(['accepted','H2','T1',key], {'receipts':'guides','guides':{key:value}})
for mode in (None,'inline','rows','guides'):
    with tempfile.TemporaryDirectory() as d:
        claim = ['task','pat','H2','take','claim','T1']
        frames = [['receipts',mode], ['write','pat','root','start','init','Archive'],
                  ['write','pat','H1','one','create','Check photo 183'],
                  ['write','lee','H2','two','create','Keep both disks'],
                  claim, claim, ['since','H2'], ['task','lee','H2','late','claim','T1']]
        frames.append(frames[2])
        if mode is None:
            frames.pop(0)
        data = ''.join(json.dumps(a)+'\n' for a in frames).encode()
        output = sp.check_output([exe,'session'],cwd=d,input=data,timeout=10)
        replies = list(map(json.loads,output.splitlines()))
        ack = replies.pop(0) if mode else {'receipts':'inline'}
        assert ack['receipts'] == (mode or 'inline')
        decoded = [decode(r,ack) for r in replies]
        assert [r['code'] for r in decoded] == ['accepted']*4+['replayed','snapshot','stale','replayed']
        assert decoded[-1]['head'] == 'H2' and 'reviewSince' not in decoded[-1]
        assert decoded[0]['task'] == '' and decoded[1]['task'] == 'T1'
        assert 'T1' in decoded[1]['next'] and '{task}' not in decoded[1]['next']
        if mode in ('rows', 'guides'):
            lost = dict(decoded[3])
            del lost['reviewSince']
            refuse(lost, ack)
        assert decoded[3]['reviewSince'] == decoded[4]['reviewSince'] == 'H2'
        assert all(out == r for out,r in zip(decoded,replies) if isinstance(r,dict))
        assert [e[0] for e in decoded[5]['events']] == [3,4]
        if mode == 'guides':
            refuse(['accepted','H2','T1','missing'], ack)
            refuse(['accepted','H2','','claim'], ack)
            refuse(['accepted','H2','T1','init'], ack)
print('PASS documented decoder refuses malformed successes and preserves real replies in all modes')
