"""Require the full H edition, keeping P receipts separate."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'tools'))
import frustrations as f

def check():
    rules=f.rules()
    if list(rules)!=[f'H{i:03}' for i in range(1,101)]:
        raise ValueError('Expected H001 through H100 in order')
    if 'draft' not in rules['H001']['prevention'] or 'reader' not in rules['H100']['test']:
        raise ValueError('Wrong rule boundaries')
    f.proposal('H001',[('H100','A missing recovery step could go unreported.')])
    try:
        f.proposal('H001',[('P17','A previous edition must not silently change meaning.')])
    except ValueError:
        return
    raise ValueError('Mixed editions')

if __name__=='__main__':
    try:
        check()
    except ValueError as exc:
        print('FAIL',exc)
        sys.exit(1)
    print('PASS all 100 rules in order and no mixed IDs')
