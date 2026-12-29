# The painted ace stands on home without a card: python3 -I tools/painted.py <folder> ashkarion     (<slug>_figure.webp 1290 x 1792, <slug>.webp 1024 x 1536 -> assets/look3/free_<slug>.webp). The painted cards themselves come from the game (tools/over.py, viewer/over.js).
#   and, where the painting asks for it:  near=1.14 at=.5,.3 (how much nearer, round which point)  home=.9 (how large on home, 1 as it is)  right=1 (looks to the right)  face=.53,.33,.42 (middle and width of the head, for the key)  beam=.. (below)  deck=dragon (with face: the small picture of the deck)
# A wing that ends straight at the edge of the painting gets a hollow edge as between two fingers, and what would stick out below at the side stays inside the card.
import sys, os, json
from PIL import Image, ImageDraw, ImageChops, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); folder, slug = sys.argv[1:3]; say = dict(x.split('=') for x in sys.argv[3:]); out = 'assets/look3/'
EDGE = {'ashkarion': [(425, 835, 85)]}; EDGE2 = {'ashkarion': [(405, 975, 95)]}; TIP = {'nodurath': [(1130, 590), (1180, 632), (1230, 650), (1274, 655), (1230, 668), (1185, 684), (1130, 702)]}; INSIDE = {'campanorex': (0, 1440, 138, 1792)}  # hollows at the left edge (EDGE2: at the right one): from, to, how deep; the part that is taken away. TIP: a tail that leaves the painting comes to a point; the line round what stays of its end
f = Image.open(f'{folder}/{slug}_figure.webp').convert('RGBA'); a = f.getchannel('A'); w, h = f.size; m = Image.new('L', (w * 4, h * 4), 255); d = ImageDraw.Draw(m)
for y0, y1, deep in EDGE.get(slug, []):
    x0 = 4 * (a.crop((0, y0, w, y1)).getbbox() or (0,))[0]; d.polygon([(-9, 4 * y0)] + [(x0 + 4 * deep * (4 * t * (1 - t)) ** .8, 4 * (y0 + (y1 - y0) * t)) for t in [i / 40 for i in range(41)]] + [(-9, 4 * y1)], fill=0)
for y0, y1, deep in EDGE2.get(slug, []):
    d.polygon([(4 * w + 9, 4 * y0)] + [(4 * w - 4 * deep * (4 * t * (1 - t)) ** .8, 4 * (y0 + (y1 - y0) * t)) for t in [i / 40 for i in range(41)]] + [(4 * w + 9, 4 * y1)], fill=0)
if slug in TIP: l = TIP[slug]; x, y = zip(*l); d.rectangle([4 * min(x), 4 * min(y) - 80, 4 * w + 9, 4 * max(y) + 80], fill=0); d.polygon([(4 * u, 4 * v) for u, v in l], fill=255)
a = ImageChops.multiply(a, m.resize(f.size, Image.LANCZOS))
if slug in INSIDE: q = Image.new('L', f.size, 255); ImageDraw.Draw(q).rectangle(INSIDE[slug], fill=0); a = ImageChops.multiply(a, q.filter(ImageFilter.GaussianBlur(5)))
if 'beam' in say:  # beam=x0,y0,x1,y1 (dots of the painting): a white light inside him belongs to him, or his own shadow would turn it grey
    b = [int(v) for v in say['beam'].split(',')]; pic = Image.open(f'{folder}/{slug}.webp').convert('RGB'); low = ImageChops.darker(ImageChops.darker(*pic.split()[:2]), pic.split()[2]).point(lambda v: max(0, min(255, (v - 170) * 5))); m = Image.new('L', pic.size, 0); m.paste(low.crop(b), b[:2]); m = m.filter(ImageFilter.GaussianBlur(3)); sheet = Image.new('RGBA', f.size, (0, 0, 0, 0)); sheet.paste(pic, (133, 128)); mm = Image.new('L', f.size, 0); mm.paste(m, (133, 128)); mm = ImageChops.subtract(mm, a); f.paste(sheet, (0, 0), mm); a = ImageChops.lighter(a, mm)
if 'soft' in say:  # soft=left,right,from,to (dots of the figure's sheet): a painting that ends in the middle of a wing or a wheel fades there, over so many dots at the left and at the right, and downwards from one height to another
    l, r, y0, y1 = [int(v) for v in say['soft'].split(',')]; w, h = f.size; ramp = lambda n, v: max(0, min(255, round(255 * v / n))) if n else 255
    side = Image.new('L', (w, 1)); side.putdata([min(ramp(l, x), ramp(r, w - 1 - x)) for x in range(w)]); foot = Image.new('L', (1, h)); foot.putdata([ramp(y1 - y0, y1 - y) for y in range(h)]); a = ImageChops.multiply(a, ImageChops.multiply(side.resize(f.size), foot.resize(f.size)))
f.putalpha(a); f.save(f'{out}free_{slug}.webp', quality=84, method=6); full = Image.open(f'{folder}/{slug}.webp').convert('RGB')
p = f'{out}look.json'; j = json.load(open(p)); j['size'][f'free_{slug}'] = list(f.size)
how = j.setdefault('paint', {}).setdefault(slug, {})
for k, v in say.items():
    if k in ('near', 'home'): how[k] = float(v)
    if k in ('at', 'face'): how[k] = [float(x) for x in v.split(',')]
    if k == 'right': how[k] = v == '1'
if 'deck' in say and 'face' in how:  # the small picture of the deck: his head
    x, y, w = how['face']; k = round(w * full.width); x0 = max(0, min(full.width - k, round(x * full.width - k / 2))); y0 = max(0, round(y * full.height - k / 2)); full.crop((x0, y0, x0 + k, y0 + k)).resize((160, 160), Image.LANCZOS).save(f"{out}face_{say['deck']}.webp", quality=84, method=6)
json.dump(j, open(p, 'w'), separators=(',', ':'))
