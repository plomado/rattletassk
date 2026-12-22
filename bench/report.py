"""Create a self-contained Markdown comparison and an accessible SVG from measured trials."""
import sys, json, statistics, html
from pathlib import Path
from statistics import median
d=Path(sys.argv[1])
info=json.loads((d/'environment.json').read_text())
tools=['rattletassk','backlog']
names=['Rattletassk','Backlog.md']
colors=['#0e716a','#b84c29']
data=[[json.loads(p.read_text()) for p in sorted(d.glob(f'{t}-*.json'))] for t in tools]
rows=data[0]+data[1]
assert len(data[0])==len(data[1])>0
assert len({(r['tasks'],r['commands']) for r in rows})==1
for r in rows:
    r['changes']=r['created']+r['modified']+r['deleted']
    r['memory']=r['peak_kib']/1024
    r['storage']=r['size']/1024
    r['util']=100*r['cpu']/r['wall']
    r['out']=(r['stdout']+r['stderr'])/1024
def values(key):
    return [median(x[key] for x in trial) for trial in data]
def formatval(x,digits):
    return f'{x:,.{digits}f}'
n=len(data[0]);nt,nc=rows[0]['tasks'],rows[0]['commands']
charts=[('files','Files at finish',0,''),('changes','File changes, including creations',0,''),('wall','Elapsed CLI time',2,' s'),('cpu','CPU time, user + system',2,' s'),('memory','Peak resident memory',2,' MiB'),('storage','Final project size',1,' KiB')]
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 842" width="1200" height="842" role="img" aria-labelledby="title desc">','<title id="title">Afterlight task engine benchmark</title>']
alt=' '.join(label+' — '+', '.join(f'{a} {formatval(x,dec)}{unit}' for a,x in zip(names,values(k)))+'.' for k,label,dec,unit in charts)
svg.append('<desc id="desc">'+html.escape(alt)+'</desc>')
def rect(x,y,w,h,color,r=0):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>')
def label(x,y,txt,size,weight=400,color='#172b32',end='start'):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{end}" font-family="DejaVu Sans, sans-serif" font-weight="{weight}" font-size="{size}" fill="{color}">{html.escape(txt)}</text>')
rect(0,0,1200,842,'#f3f1ea')
label(48,47,'AFTERLIGHT    /    LOCAL CLI BENCHMARK',17,700,colors[0])
label(46,106,f'{nt} tasks across {nc} commands per tool',43,700)
label(48,145,f'Medians of {n} paired runs on Linux x86-64   ·   Native executables   ·   Git integration off',21)
for i,(k,title,dec,unit) in enumerate(charts):
    x=46+564*(i%2);y=182+194*(i//2)
    rect(x,y,544,178,'#ffffff',12)
    label(x+20,y+35,title,21,700)
    vals=values(k)
    for j,(name,val,color) in enumerate(zip(names,vals,colors)):
        a=y+80+j*49
        label(x+20,a,name,17,700,color)
        rect(x+154,a-15,244,14,'#ebece9')
        rect(x+154,a-15,244*val/max(vals),14,color)
        label(x+524,a,formatval(val,dec)+unit,18,700,end='end')
label(48,790,'A file change is a path created, modified or deleted between command snapshots.',18)
label(48,818,'Each chart starts at zero. Time excludes installation, file accounting and website development.',18)
svg.append('</svg>')
(d/'comparison.svg').write_text('\n'.join(svg)+'\n')
md=['# Measured results','',f'{nt} tasks · {nc} CLI commands per tool · {n} paired runs. Values are medians.','','![Comparison of task storage and CLI resource use](comparison.svg)','','| Metric | Rattletassk | Backlog.md |','|---|---:|---:|']
for k,name,dec,u in charts+[('created','Files created',0,''),('modified','Existing files changed, cumulative',0,''),('deleted','Files deleted',0,''),('size','Bytes on disk, logical',0,''),('user','User CPU',3,' s'),('system','System CPU',3,' s'),('util','CPU time / wall time, one core',1,'%'),('out','Combined stdout and stderr',1,' KiB')]:
    md.append('| '+name+' | '+' | '.join(formatval(x,dec)+u for x in values(k))+' |')
md+=['','## Individual runs','','| Pair | CLI | Time (s) | CPU (s) | Peak RSS (MiB) | Paths changed |','|---:|---|---:|---:|---:|---:|']
for i in range(n):
    for name,trial in zip(names,data):
        r=trial[i]
        md.append(f'| {i+1} | {name} | {r["wall"]:.3f} | {r["cpu"]:.3f} | {r["memory"]:.3f} | {r["changes"]} |')
md+=['','[Method and limitations](../README.md) · [Environment and hashes](environment.json)','']
(d/'README.md').write_text('\n'.join(md))
