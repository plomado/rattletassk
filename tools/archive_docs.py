"""Keep source references useful outside the checkout without duplicating the repo."""
from pathlib import Path
import re
import sys

source, destination = sys.argv[1:]
if not re.fullmatch('[0-9a-f]{40}', source):
    raise SystemExit('Expected the reviewed source commit.')
base = 'https://github.com/plomado/rattletassk/'
for name in ['CHANGELOG.md', 'docs/session.md']:
    path = Path(name)
    def link(match):
        target = match.group(1)
        if target.startswith(('https://', '#')):
            return match.group()
        relative = (path.parent / target.split('#')[0]).resolve().relative_to(Path.cwd())
        kind = 'tree' if target.endswith('/') else 'blob'
        anchor = '#' + target.split('#')[1] if '#' in target else ''
        return f']({base}{kind}/{source}/{relative}{anchor})'
    text = re.sub(r'\]\(([^)]+)\)', link, path.read_text())
    if name == 'docs/session.md':
        # The source guide can point to the previous release during packaging.
        text = re.sub(r'^\[Download [^\n]+$', 'Use the verified executable in this archive.',
                      text, count=1, flags=re.MULTILINE)
        text = ('**Unpacked archive.** After checking SHA256SUMS, run `bash ./platform.sh` in the unpacked folder. Stop on a failed CPU check. Then save '
                '`rt="$PWD/rattletassk"` in the unpacked folder. Use `"$rt" session` '
                'from the project folder. No rebuild is needed. Substitute `"$rt"` '
                'for the command name in the examples below.\n\n' + text)
    (Path(destination) / path.name).write_text(text)
