"""Check static manual inputs offline. Test the build separately in a browser."""
import re
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
def need(ok,reason):
    if not ok:
        print('FAIL',reason)
        sys.exit(1)

css=''.join((root/'manual/manual.css').read_text().split())
pre=';'.join(re.findall(r'(?:^|})pre\{([^}]+)',css))
need('white-space:pre-wrap' in pre and 'overflow-wrap:anywhere' in pre and 'overflow:hidden' not in pre,
     'long command examples require horizontal scrolling without a reliable keyboard target')
theme=(root/'manual/theme/main.html').read_text()
need('<nav aria-label="Manual">' in theme and 'aria-current="page"' in theme and
     '<main id="content" tabindex="-1">' in theme,'missing labeled navigation, page state or skip destination')
need('tabindex="0"' in (root/'tools/manual.py').read_text() or 'overflow:auto' not in css.split('table{')[-1].split('}')[0],
     'overflowing data tables need a keyboard route')
print('PASS wrapped samples, keyboard table route and current page landmarks in the static manual inputs')
