"""Summarize only complete verified pairs. Preserve the three underlying samples."""
from pathlib import Path
import json
from statistics import median
import sys

OPS=('init','create','claim','update','complete','list','detail')
NAMES=('rattletassk','backlog')

def collect(folder):
    info=json.loads((folder/'environment.json').read_text())
    if info.get('preflight') is not True or info['runs']!=3 or info['tasks']!=317:
        raise ValueError('Require the full three-pair preflight run')
    runs=[]
    order=None
    for i in range(1,4):
        for name in NAMES:
            key=f'{name}-{i}'
            summary=json.loads((folder/(key+'.json')).read_text())
            rows=list(map(json.loads,(folder/(key+'.jsonl')).read_text().splitlines()))
            sequence=[x['op'] for x in rows]
            if order is None:
                order=sequence
            if (order!=sequence or len(rows)!=993 or summary['trial']!=i or summary['tool']!=name or
                [sequence.count(op) for op in OPS]!=[1,317,314,28,314,13,6]):
                raise ValueError('Mismatched workload '+key)
            def metrics(part):
                return [len(part),round(sum(x['wall'] for x in part)*1000,6),
                        round(sum(x['user']+x['system'] for x in part)*1000,6),
                        max(x['rss_kib'] for x in part)]
            values={op:metrics([x for x in rows if x['op']==op]) for op in OPS}
            values['total']=metrics(rows)
            if abs(summary['wall']*1000-values['total'][1])>0.001:
                raise ValueError('Inconsistent timing '+key)
            runs.append(dict(engine=name,trial=i,files=summary['files'],size=summary['size'],
                        changes=sum(summary[x] for x in ('created','modified','deleted')),cases=values))
    return dict(environment=info,columns=['calls','elapsed_ms','cpu_ms','peak_KiB'],runs=runs)

def table(data):
    print('| Operation | Calls | Rattletassk ms | Backlog.md ms | Time ratio | CPU ms (RT / BL) | Peak MiB (RT / BL) |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for op in (*OPS,'total'):
        def med(name):
            return [median(numbers) for numbers in zip(*(r['cases'][op] for r in data['runs'] if r['engine']==name))]
        (n,a,u,m),(_,b,v,k)=map(med,NAMES)
        print(f'| {op} | {n} | {a:.2f} | {b:.2f} | {b/a:.2f}× | {u:.1f} / {v:.1f} | {m/1024:.2f} / {k/1024:.2f} |')

def chart(data):
    rows=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 600" role="img" aria-labelledby="t d">',
          '<title id="t">Afterlight median command time in milliseconds</title>',
          '<desc id="d">Paired timings for seven operations on Linux. The accompanying table contains exact values.</desc>',
          '<rect width="980" height="600" fill="#f7f8fa"/>',
          '<g font-family="system-ui,sans-serif" font-size="18" fill="#193040">',
          '<text x="32" y="44" font-size="26" font-weight="700">Afterlight · 993 commands</text>',
          '<text x="32" y="79" fill="#096b61">RT · Rattletassk</text><text x="230" y="79" fill="#a44222">BL · Backlog.md</text>',
          '<text x="944" y="79" text-anchor="end">Median ms · separate scale per row</text>']
    for i,op in enumerate((*OPS,'total')):
        times=[median(r['cases'][op][1] for r in data['runs'] if r['engine']==name) for name in NAMES]
        y=120+60*i
        rows.append(f'<text x="32" y="{y+12}">{op}</text>')
        for j,(v,c) in enumerate(zip(times,('#096b61','#a44222'))):
            dy=y+j*21
            engine=("RT","BL")[j]
            rows.append(f'<rect x="153" y="{dy-12}" width="{600*v/max(times):.2f}" height="13" fill="{c}"/>')
            rows.append(f'<text x="944" y="{dy}" text-anchor="end" fill="{c}">{engine} {v:,.2f}</text>')
    print('\n'.join(rows+['</g></svg>']))

if __name__=='__main__':
    src=Path(sys.argv[1])
    if src.is_dir():
        print(json.dumps(collect(src),separators=(',',':')))
    else:
        (chart if '--chart' in sys.argv else table)(json.loads(src.read_text()))
