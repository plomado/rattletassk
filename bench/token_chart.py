"""Draw one linear scale per question from the published or freshly measured run."""
import html
import json
from pathlib import Path
import sys

folder = Path(sys.argv[1])
data = json.loads((folder/'tokens.json').read_text())
r, b = data['rattletassk'], data['backlog']
green, orange, blue = '#096b61', '#ad472a', '#335b9c'
rows = [
    ('Read all 317 tasks', [
        ('Rattletassk  /  raw JSONL',r['raw'],green),
        ('Rattletassk  /  story',r['story'],blue),
        ('Backlog.md  /  task files',b['raw'],orange)]),
    ('Send 974 writes and read the replies', [
        ('Rattletassk  /  agent mode',r['writes']['total'],green),
        ('Rattletassk  /  prototype',r['sessionLabels']['total'],blue),
        ('Backlog.md  /  CLI',b['writes']['total'],orange)]),
    ('Run all 993 calls, including 13 full JSON lists', [
        ('Rattletassk  /  agent mode',r['all']['total'],green),
        ('Backlog.md  /  CLI',b['all']['total'],orange)])
]
note = 'The prototype keeps full IDs locally and returns coaching without echoing the event.'
if (folder/'native.json').is_file():
    native = json.loads((folder/'native.json').read_text())
    assert native['fixture'] == data['fixture'] and native['encoding'] == data['encoding']
    rows[1] = ('Send 974 writes and read the replies  /  native session trial', [
        ('Rattletassk  /  agent mode',native['standard']['total'],green),
        ('Rattletassk  /  session',native['v1']['writes']['total'],blue),
        ('Backlog.md  /  CLI',native['backlog']['total'],orange)])
    note = 'The middle group uses a separate paired run with the compiled session command.'
if (folder/'receipts.json').is_file():
    receipts = json.loads((folder/'receipts.json').read_text())
    assert receipts['fixture'] == data['fixture'] and receipts['encoding'] == data['encoding']
    costs = receipts['tokens']
    if 'guides' in costs:
        rows[1] = ('974 writes and replies  /  one session including setup', [
            ('Rattletassk  /  inline',costs['inline']['total'],green),
            ('Rattletassk  /  guides',costs['guides']['total'],blue),
            ('Backlog.md  /  CLI',costs['backlog']['total'],orange)])
        note = 'Middle group only · New paired run. Guides send full instructions once and refer to them by name.'
desc = ' '.join(title + '. ' + ', '.join(f'{name} {n:,}' for name,n,_ in pairs) + '.'
                for title,pairs in rows)
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="880" viewBox="0 0 1200 880" role="img" aria-labelledby="title desc">',
       '<title id="title">Afterlight agent token comparison</title>',
       '<desc id="desc">'+html.escape(desc)+'</desc>']
def rect(x,y,w,h,fill):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')
def label(x,y,s,size,weight=400,color='#172b32',anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{html.escape(s)}</text>')
rect(0,0,1200,880,'#f3f1ea')
label(48,52,'AFTERLIGHT    /    AGENT TOKEN BENCHMARK',18,700,green)
label(46,110,'How many tokens does an agent use?',42,700)
label(48,150,'Visible text in o200k_base tokens   ·   Each group has its own scale',21)
y = 180
for title, pairs in rows:
    peak = max(n for _,n,_ in pairs)
    height = 79 + 42*len(pairs)
    rect(46,y,1108,height,'#ffffff')
    label(70,y+40,title,25,700)
    for i,(name,n,color) in enumerate(pairs):
        baseline = y+82+42*i
        label(70,baseline,name,21)
        rect(409,baseline-17,560,17,'#f0f0eb')
        rect(409,baseline-17,round(560*n/peak,2),17,color)
        label(1128,baseline,f'{n:,}',22,700,color,'end')
    y += height + 14
label(48,823,note,19)
label(48,852,'The full run uses standard CLI output. Token counts exclude model reasoning and chat history.',18)
(folder/'tokens.svg').write_text('\n'.join(svg+['</svg>','']))
