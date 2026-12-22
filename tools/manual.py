"""Build a small, explicitly selected static manual. No publishing or network calls."""
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urljoin,urlsplit

ROOT=Path(__file__).resolve().parents[1]
PUBLIC='https://github.com/plomado/rattletassk/blob/main/'
CHART='bench/results/0.4.0/operations.svg'

def excerpt(path,start=None,end=None):
    text=(ROOT/path).read_text()
    if start:
        text=text[text.index(start):]
    if end:
        text=text[:text.index(end)]
    def link(m):
        target=m[1]
        if target.startswith(('https://','http://','#')):
            return m[0]
        if target=='operations.svg':
            return m[0]
        return ']('+urljoin(PUBLIC+path,target)+')'
    return re.sub(r'\]\(([^)]+)\)',link,text)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        self.links.extend(v for k,v in attrs if k in ('href','src') and v)

def introduction():
    # Publish the entire guarded script. Never offer just the individual writes for copying.
    source=(ROOT/'manual/index.md').read_text()
    script=(ROOT/'examples/first-project.sh').read_text()
    marker='```bash\n'
    before, steps=source.split(marker,1)
    body, after=steps.split('```',1)
    # Bash cd "" can succeed. Check the assignment separately before changing directory.
    body=body.replace('cd "$(mktemp -d)"','work=$(mktemp -d) || exit 1\ncd -- "${work:?}" || exit 1')
    if script != '#!/usr/bin/env bash\n(\nset -eu\nunset CDPATH\n'+body+'pwd\n)\n':
        raise ValueError('CLI maintainer must reconcile manual/index.md and examples/first-project.sh')
    return before+marker+script+'```'+after


def build(out):
    pages={'index':introduction(),
           'agents':'# Agent workflow\n\n'+excerpt('README.md','## Several agents','## Why chronology')
                    +excerpt('README.md','## How an agent','## Commands'),
           'commands':'# CLI reference\n\n'+excerpt('README.md','## Commands','## How agents improve'),
           'review':excerpt('docs/review.md'),'sessions':excerpt('docs/session.md'),
           'handoff':excerpt('examples/morning/README.md'),
           'benchmarks':excerpt('bench/results/0.4.0/README.md')}
    with tempfile.TemporaryDirectory() as name:
        work=Path(name)
        docs=work/'docs'
        docs.mkdir()
        for slug,source in pages.items():
            (docs/(slug+'.md')).write_text(source)
        shutil.copy(ROOT/CHART,docs)
        shutil.copytree(ROOT/'manual/theme',work/'theme')
        version=(ROOT/'VERSION').read_text().strip()
        config=(ROOT/'manual/zensical.toml').read_text()
        (work/'zensical.toml').write_text(config+f'\n[project.extra]\nversion = "{version}"\n')
        subprocess.run(['zensical','build','--clean','--strict'],cwd=work,check=True)
        site=work/'site'
        files={'manual.css':ROOT/'manual/manual.css','operations.svg':site/'operations.svg'}
        for slug in pages:
            key=('' if slug=='index' else slug+'/')+'index.html'
            files[key]=site/key
        for key,path in files.items():
            if not key.endswith('.html'):
                continue
            links=Links()
            html=path.read_text()
            links.feed(html)
            nav=html.split('<nav ',1)[1].split('</nav>',1)[0]
            labels=re.findall(r'<a href="[^"]+"[^>]*>([^<]+)</a>',nav)
            if len(set(labels))!=len(pages)+2 or nav.count('aria-current="page"')!=1:
                raise ValueError('Missing navigation labels or current page in '+key)
            if len(links.links)<10 or 'CLI manual' not in html or version not in html:
                raise ValueError('Missing navigation or version in '+key)
            for href in links.links:
                target=urlsplit(urljoin('https://plomado.github.io/rattletassk/'+key,href))
                if target.hostname=='plomado.github.io':
                    dest=target.path.removeprefix('/rattletassk/')
                    if dest not in files and dest+'index.html' not in files:
                        raise ValueError((key,href,dest))
        out.mkdir(parents=True)
        for key,path in files.items():
            (out/key).parent.mkdir(exist_ok=True)
            shutil.copyfile(path,out/key)
        (out/'.nojekyll').touch()
        print('Verified',len(pages),'pages and local asset paths in',out)

if __name__=='__main__':
    build(Path(sys.argv[1]))
