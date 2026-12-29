"""New numbers for monsters: writes them into tools/values.txt and into the list the game reads (what tools/pack.py would do), without packing anything anew.
  python3 tools/new_numbers.py megalorn 8 2500 2200, rhincora 4 1700 1900"""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).parent.parent
new = {w[0]: [int(x) for x in w[1:4]] for w in (part.split() for part in ' '.join(sys.argv[1:]).split(',')) if w}
values, index = ROOT / 'tools/values.txt', ROOT / 'assets/monsters/index.json'
lines, left = values.read_text().splitlines(), dict(new)
for i, line in enumerate(lines):
    if line.split(' ')[0] in left: slug = line.split(' ')[0]; lines[i] = ' '.join([slug, *map(str, left.pop(slug))])
values.write_text('\n'.join(lines + [' '.join([s, *map(str, n)]) for s, n in left.items()]) + '\n')
text, known = index.read_text(), {c['slug'] for c in json.loads(index.read_text())}
for slug, n in new.items():
    if slug not in known: raise SystemExit(f'nobody is called {slug}')
    text, k = re.subn(rf'(\{{"slug": "{slug}",.*?"level": )\d+(,[^{{}}]*?"atk": )\d+(, "defense": )\d+', lambda m: f'{m[1]}{n[0]}{m[2]}{n[1]}{m[3]}{n[2]}', text); assert k == 1, slug
index.write_text(text); json.loads(text)
