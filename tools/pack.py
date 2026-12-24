"""Collect every monster into assets/monsters/index.json and make small card pictures for the web.
Run after building monsters: /opt/blender-venv/bin/python tools/pack.py"""
import json
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent / 'assets' / 'monsters'
order = ['FIRE', 'DARK', 'LIGHT', 'EARTH', 'WATER', 'WIND']
cards = []
for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith('_')):
    f = d / f'{d.name}.json'
    if not f.exists():
        continue
    c = json.loads(f.read_text())
    art = d / c['art']
    if art.exists():
        im = Image.open(art).convert('RGBA')
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(d / f'{d.name}_card.webp', quality=88)
        c['card'] = f'{d.name}_card.webp'
    cards.append(c)
cards.sort(key=lambda c: order.index(c['attribute']))
(root / 'index.json').write_text('[\n' + ',\n'.join(json.dumps(c) for c in cards) + '\n]\n')
print(len(cards), 'monsters:', ', '.join(c['slug'] for c in cards))
