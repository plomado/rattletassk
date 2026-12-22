"""Offline regression checks. Pair these with the rendered browser exercise."""
from pathlib import Path
import subprocess as sp
import sys
from xml.etree import ElementTree as ET

root=Path(__file__).resolve().parents[2]
out=root/'bench/results/0.4.0'
svg=(out/'operations.svg').read_bytes()
def need(test,reason):
    if not test:
        print('FAIL',reason)
        sys.exit(1)
need(svg==sp.check_output([sys.executable,root/'bench/suite.py',out/'suite.json','--chart']),
     'operation chart does not match measured inputs')
rows=[x.text for x in ET.fromstring(svg).iter('{http://www.w3.org/2000/svg}text') if x.get('x')=='944' and x.get('y')!='79']
need(len(rows)==16 and all(text.startswith(('BL ' if i%2 else 'RT ')) for i,text in enumerate(rows)),
     'operation values need an engine name even when colors are unavailable')
css=''.join((root/'manual/manual.css').read_text().split())
need('flex-wrap:wrap' in css and 'overflow-wrap:anywhere' in css and 'white-space:nowrap' not in css,
     'at 320 CSS px with double type, navigation or long headings can push the page sideways')
theme=(root/'manual/theme/main.html').read_text()
need('href="#content"' in theme and '<main id="content"' in theme,'no direct keyboard route to page content')
print('PASS generated comparison labels, narrow manual layout rules and keyboard bypass')
