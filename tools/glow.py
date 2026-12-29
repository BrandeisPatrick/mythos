# The place behind the card (assets/look3/lit_<deck>.webp): a painted one, or cool dark stone (place_<deck>.webp) lit behind the card in the colour of the deck.
#   python3 -I tools/glow.py dragon=<folder>/dragon.webp (a painted place)     hero (no painted place yet)   (look.json, places: how far to the right it is pushed, in parts of the screen, where the card would hide what matters)
import sys, os, re, json
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); W, H = 1200, 675; y, x = np.mgrid[0:H, 0:W]
KEY = {'dragon': (255, 112, 34), 'egypt': (255, 172, 80), 'clockwork': (255, 176, 88), 'starship': (96, 164, 255)}  # his painting is half fire, half ice: the fire is behind him
ball = lambda cx, cy, rx, ry: np.clip(1 - np.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2), 0, 1)[..., None]
def own(deck):  # the colour of the deck, as bright as a light
    m = re.search(rf"\b{deck}: \['#([0-9a-f]{{6}})'", open('viewer/look.js').read(), re.I); c = np.array([int(m[1][i:i + 2], 16) for i in (0, 2, 4)], float); c = c * 255 / c.max(); c = (c * .8 + c.mean() * .2) * .86; return np.array([c, c, c])
PLACE = 'assets/look3/look.json'
for arg in sys.argv[1:]:
    deck, _, slug = arg.partition('='); j = json.load(open(PLACE)); known = j.setdefault('places', {})
    if slug.endswith('.webp'):  # a painted place, 16:9, empty and dark at the left: taken as it is, and no light is made for this deck again
        Image.open(slug).convert('RGB').resize((1600, 900), Image.LANCZOS).save(f'assets/look3/lit_{deck}.webp', quality=82, method=6); j['size'][f'lit_{deck}'] = [W, H]; known.setdefault(deck, .16); json.dump(j, open(PLACE, 'w'), separators=(',', ':')); print(deck, 'painted place', os.path.getsize(f'assets/look3/lit_{deck}.webp') // 1000, 'kB'); continue
    if deck in known: print(deck, 'keeps its painted place'); continue
    base = Image.open(f'assets/look3/place_{deck}.webp').convert('L').resize((W, H)); b = np.asarray(base, float); b = b * 52 / b.mean(); b = np.clip((b - 52) * 1.35 + 52, 0, 255)[..., None] / 255  # every place equally bright to begin with
    left, mid, right = own(deck) / 255; mid = np.array(KEY[deck]) / 255 if deck in KEY else mid; near = ball(700, 300, 450, 440) ** 1.1; far = ball(1110, 250, 330, 430) ** 1.2; cold = np.array([.36, .46, .66])
    out = b * 1.5 * (cold * (1 - .85 * near) + near * mid * 2.1 + far * right * .6) + near * mid * .2 + far * right * .07; out = np.clip(out * np.clip(.36 + x / W, 0, 1)[..., None], 0, 1)  # darker at the left, where the words stand
    Image.fromarray((out * 255).astype('uint8')).save(f'assets/look3/lit_{deck}.webp', quality=82, method=6); print(deck, os.path.getsize(f'assets/look3/lit_{deck}.webp') // 1000, 'kB')
    p = 'assets/look3/look.json'; j = json.load(open(p)); j['size'][f'lit_{deck}'] = [W, H]; json.dump(j, open(p, 'w'), separators=(',', ':'))
