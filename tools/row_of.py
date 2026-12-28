"""Takes the clips of <slug>.json and the measure of measure.json over into the rows of these monsters in index.json, and nothing else of the list: python3 tools/row_of.py <slug ...>  (after graft.mjs and measure.mjs)"""
import json
import os
import sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'monsters')
book, look = os.path.join(root, 'index.json'), json.load(open(os.path.join(root, 'measure.json')))
out = []
for line in open(book).read().split('\n'):
    row = json.loads(line.rstrip(',')) if line.startswith('{"slug"') else None
    if row and row['slug'] in sys.argv[1:]:
        s = row['slug']
        row['clips'] = json.load(open(os.path.join(root, s, s + '.json')))['clips']
        row['look'] = {k: v for k, v in look[s].items() if k != 'id'}
        line = json.dumps(row, ensure_ascii=False) + (',' if line.endswith(',') else '')
    out.append(line)
open(book, 'w').write('\n'.join(out))
