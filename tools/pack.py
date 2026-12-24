"""Collect every monster into assets/monsters/index.json, by deck and level, with small card pictures for the web.
Run after building monsters: node tools/web.mjs && /opt/blender-venv/bin/python tools/pack.py"""
import json
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent / 'assets' / 'monsters'
decks = ['Dragon', 'Magician', 'Fish', 'Tech', 'Sports', 'Myth', 'Undead', 'Garden', 'Dino', 'Shadow',
         'Candy', 'Clockwork', 'Arcade', 'Racer', 'Band', 'Western']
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
    if (d / f'{d.name}_web.glb').exists():
        c['web'] = f'{d.name}_web.glb'
    book = d / 'battle' / 'strips.json'
    if book.exists() and len(json.loads(book.read_text())['clips']) == 6:  # all three moves, from both sides
        c['battle'] = True
    if c.get('deck') not in decks:
        print('no deck, left out:', d.name)
        continue
    if c.get('attribute') not in ('FIRE', 'DARK', 'LIGHT', 'EARTH', 'WATER', 'WIND', 'THUNDER') or not all(c.get(k) for k in ('atk', 'defense', 'level', 'lore', 'size', 'clips', 'card', 'web')):
        print('something is missing or unknown, left out:', d.name, c.get('attribute'))
        continue
    cards.append(c)
for c in cards:
    if c.get('role') == 'fusion': c['extra'] = True  # waits beside the deck, see Duel.fuse in game/rules.js
cards.sort(key=lambda c: (decks.index(c['deck']), c['level'], c['atk']))
board = root.parent / 'board'
for f in sorted(board.glob('*.png')) if board.exists() else []:
    Image.open(f).convert('RGB').save(f.with_suffix('.webp'), quality=88, method=5)
(root / 'index.json').write_text('[\n' + ',\n'.join(json.dumps(c) for c in cards) + '\n]\n')
print(len(cards), 'monsters:', ', '.join(c['slug'] for c in cards))
