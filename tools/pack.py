"""Collect every monster into assets/monsters/index.json, by deck and level, with small card pictures for the web.
Run after building monsters: node tools/web.mjs && node tools/measure.mjs && /opt/blender-venv/bin/python tools/pack.py   (pack.py faces: only the small pictures of the start page;
pack.py <slug> ...: new pictures only for these and for those without one, which takes seconds)"""
import json
import os
import sys
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parent.parent / 'assets' / 'monsters'
decks = ['Dragon', 'Magician', 'Fish', 'Tech', 'Sports', 'Myth', 'Undead', 'Garden', 'Dino', 'Shadow',
<<<<<<< HEAD
         'Candy', 'Clockwork', 'Arcade', 'Pixel', 'Racer', 'Topology', 'Trooper', 'Starship', 'Bird', 'Puppy', 'Egypt', 'Norse', 'Puppet', 'Hero', 'Kitchen', 'Band', 'Western']
MADE = {'Hero', 'Kitchen'}  # few monsters and all small; the great ones, their forms and recipes, wait beside the deck
=======
         'Candy', 'Clockwork', 'Arcade', 'Pixel', 'Racer', 'Topology', 'Trooper', 'Starship', 'Bird', 'Puppy', 'Egypt', 'Norse', 'Puppet', 'Hero', 'Kitchen']
>>>>>>> f8cf0172958693b4a0160269ca836f0168022cfa
READY = set((Path(__file__).parent / 'ready.txt').read_text().split())  # decks whose new monsters may join: before that a new one waits, so that no deck is half old and half new
VALUES = {w[0]: [int(x) for x in w[1:4]] for w in (l.split() for l in (Path(__file__).parent / 'values.txt').read_text().splitlines()) if len(w) > 3 and w[0] != '#'}  # level, attack, defence as the game balances them; they go before those of the monster's own script
REST = set((Path(__file__).parent / 'rest.txt').read_text().split())  # monsters that no longer play: a better one has taken their place (the files stay)
ASIDE = ('token', 'form')  # monsters that are in no deck from the start: servants a deck calls, forms a hero takes on
FULL = int(os.environ.get('FULL', 6))  # a deck joins the game with this many monsters, small, medium and boss among them


def faces(cards):
    """The row of decks on the start page: each deck's boss, small (192 dots on the shorter side) -> assets/ui/face_<deck>.webp"""
    for d in decks:
<<<<<<< HEAD
        own = [c for c in cards if c['deck'] == d and (d in MADE or not c.get('extra'))]
=======
        own = [c for c in cards if c['deck'] == d and not c.get('extra') and c.get('role') not in ASIDE]
>>>>>>> f8cf0172958693b4a0160269ca836f0168022cfa
        if len(own) < 5:
            continue
        im = Image.open(root / own[-1]['slug'] / own[-1]['card'])
        k = 192 / min(im.size)
        im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(root.parent / 'ui' / f'face_{d.lower()}.webp', quality=82, method=6)


if sys.argv[1:] == ['faces']:  # only these, from the finished list
    faces(json.loads((root / 'index.json').read_text()))
    sys.exit()
ONLY, had = set(sys.argv[1:]), {c['slug']: c for c in json.loads((root / 'index.json').read_text())} if (root / 'index.json').exists() else {}
cards = []
look = json.loads((root / 'measure.json').read_text()) if (root / 'measure.json').exists() else {}


def near(im, slug):
    """How a wide picture is brought closer on the card: [how much larger, which part across is in the middle], so that the figure fills the window."""
    a = im.width / im.height
    z = min(1.6, a / 0.78)
    if z < 1.06:
        return None
    s = im.getchannel('A').point(lambda v: 255 if v > 215 else 0).resize((200, 40), Image.BOX)  # the solid body counts, not the light round it
    col = [sum(s.getpixel((x, y)) for y in range(40)) for x in range(200)]
    w = round(200 / z)
    best = max(range(0, 201 - w), key=lambda i: (sum(col[i:i + w]), -abs(i + w / 2 - 100)))
    mid = (best + w / 2) / 200
    z, mid = NEAR.get(slug, (z, mid))
    return [round(z, 2), round(min(1 - 0.5 / z, max(0.5 / z, mid)), 3)]


NEAR = dict(shagrune=(1.08, .46), threscia=(1.0, .5), serrath=(1.08, .46), malleor=(1.05, .48), rhincora=(1.05, .48), gobrilith=(1.2, .42), hangarde=(1.08, .46), bitorvane=(1.08, .46), strophane=(1.12, .45), sellaphyr=(1.05, .48), halcyra=(1.3, .64), gridrhino=(1.35, .42), pterastorm=(1.4, .47), hiscorion=(1.3, .45), inkit=(1.25, .55), pistonne=(1.18, .6), boilerheart=(1.45, .56), shenlao=(1.4, .6), cindermaw=(1.6, .57), scorvane=(1.4, .4))  # where the reckoning misses the head
for d in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith('_')):
    f = d / f'{d.name}.json'
    if not f.exists():
        continue
    c = json.loads(f.read_text())
    c['deck'] = {'Shark': 'Fish', 'Cake': 'Candy', 'Plant': 'Garden', 'Greek': 'Myth', 'Yokai': 'Shadow'}.get(c.get('deck'), c.get('deck'))  # the new name of the idea, the old key of the deck
    if d.name in REST or (d.name not in had and c['deck'] not in READY):
        continue
    if d.name in VALUES: c['level'], c['atk'], c['defense'] = VALUES[d.name]
    art = d / c['art']
    if ONLY and d.name not in ONLY and d.name in had and (d / f'{d.name}_card.webp').exists():
        c.update({k: had[d.name][k] for k in ('card', 'near') if k in had[d.name]})
    elif art.exists():
        im = Image.open(art).convert('RGBA')
        im = im.crop(im.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
        im.thumbnail((640, 640), Image.LANCZOS)
        im.save(d / f'{d.name}_card.webp', quality=88)
        c['card'] = f'{d.name}_card.webp'
        if near(im, d.name): c['near'] = near(im, d.name)
    if (d / f'{d.name}_web.glb').exists():
        c['web'] = f'{d.name}_web.glb'
    if d.name in look: c['look'] = {k: v for k, v in look[d.name].items() if k != 'id'}  # tools/measure.mjs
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
    if c.get('role') in ('fusion', 'form', 'recipe'): c['extra'] = True  # waits beside the deck, see Duel.fuse and Duel.makes in game/rules.js
    if c.get('role') == 'recipe' and not c.get('needs'): sys.exit(f"{c['slug']}: a recipe needs its list of ingredients")
for d in decks:
<<<<<<< HEAD
    own = [c for c in cards if c['deck'] == d and (d in MADE or not c.get('extra'))]
=======
    own = [c for c in cards if c['deck'] == d and not c.get('extra') and c.get('role') not in ASIDE]
>>>>>>> f8cf0172958693b4a0160269ca836f0168022cfa
    if own and (len(own) < FULL or not all(any(a <= c['level'] <= b for c in own) for a, b in ((1, 4), (5, 6), (7, 12)))):
        print('not complete yet, left out:', d, len(own))
        cards = [c for c in cards if c['deck'] != d]
cards.sort(key=lambda c: (decks.index(c['deck']), c['level'], c['atk']))
board = root.parent / 'board'
for f in sorted(board.glob('*.png')) if board.exists() else []:
    Image.open(f).convert('RGB').save(f.with_suffix('.webp'), quality=88, method=5)
(root / 'index.json').write_text('[\n' + ',\n'.join(json.dumps(c) for c in cards) + '\n]\n')
print(len(cards), 'monsters:', ', '.join(c['slug'] for c in cards))
faces(cards)
