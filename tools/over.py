# Takes painted cards into the game:  python3 -I tools/over.py <folder> [names]
#   <name>_pic.webp    the picture, as large as the window of the card (1024 x 1520; a little taller is cut at both ends)
#   <name>_over.webp   only what goes over the frame, clear elsewhere (1560 x 2109: the card and 15 hundredths of its width round it)
# name: a monster, or a spell as it is called in assets/spells. Writes <name>_pic.webp (640 wide) and <name>_over.webp (cut to what is there, with its small shadow
# on the card) beside the monster or among the spells, and says in viewer/over.js where the layer lies. A layer of which nothing leaves the window is left out.
import sys, os, json, re
from PIL import Image, ImageDraw, ImageChops, ImageFilter
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); folder, only = sys.argv[1], sys.argv[2:]
K, HIGH, EDGE, SIDE = 640 / 94.6, 145.76, 2.7, 15  # dots of our file in a hundredth of the card's width; how high the card is; its frame; what the sheet shows round the card
W, H = round((100 + 2 * SIDE) * K), round((HIGH + 2 * SIDE) * K); LIST = 'viewer/over.js'
def shape(inset, r):  # the card (0) or its window (EDGE), drawn four times as large
    m = Image.new('L', (W * 4, H * 4), 0); a = (SIDE + inset) * K * 4; ImageDraw.Draw(m).rounded_rectangle((a, a, W * 4 - a, H * 4 - a), r * K * 4, fill=255); return m.resize((W, H), Image.LANCZOS)
CARD, WINDOW = shape(0, 5.4), shape(EDGE, 3.6)
old = json.loads(re.search(r'OVER = (\{.*\});', open(LIST).read(), re.S)[1]) if os.path.exists(LIST) else {}
for f in sorted(os.listdir(folder)):
    if not f.endswith('_pic.webp') or (only and f[:-9] not in only): continue
    name = f[:-9]; beast = f'assets/monsters/{name}/'; beast = beast if os.path.isdir(beast) else None; to = f'{beast}{name}_pic.webp' if beast else f'assets/spells/{name}.webp'
    p = Image.open(f'{folder}/{f}').convert('RGB'); assert abs(p.width / p.height - 94.6 / 140.36) < .01, (name, p.size); y = (p.height - p.width * 140.36 / 94.6) / 2; x = max(0, -y * p.width / p.height); y = max(0, y); p.crop((round(x), round(y), round(p.width - x), round(p.height - y))).resize((640, 950), Image.LANCZOS).save(to, quality=72, method=6); mine = f'{beast or "assets/spells/"}{name}_over.webp'
    old.pop(name, None); src = f'{folder}/{name}_over.webp'; note = 'no layer'
    if os.path.exists(mine): os.remove(mine)
    if os.path.exists(src):
        o = Image.open(src).convert('RGBA'); assert abs(o.width / o.height - (100 + 2 * SIDE) / (HIGH + 2 * SIDE)) < .004, (name, o.size); o = o.resize((W, H), Image.LANCZOS); a = o.getchannel('A').point(lambda v: v if v > 6 else 0); out = ImageChops.multiply(a, ImageChops.invert(WINDOW)); far = sum(out.histogram()[128:])
        if far > 250:
            s = ImageChops.offset(a.filter(ImageFilter.GaussianBlur(.8 * K)), round(.9 * K), round(1.4 * K)).point(lambda v: v * .6); s = ImageChops.multiply(s, CARD); under = Image.new('RGBA', (W, H), (0, 0, 0, 0)); under.putalpha(s); o.putalpha(a); o = Image.alpha_composite(under, o)
            b = o.getchannel('A').point(lambda v: 255 if v > 3 else 0).getbbox(); o = o.crop(b); o.save(mine, quality=78, method=6); old[name] = [round(b[0] / K - SIDE, 2), round(b[1] / K - SIDE, 2), round(o.width / K, 2), round(o.height / K, 2)]; note = f'{os.path.getsize(mine) // 1024} KB over'
    print(name, os.path.getsize(to) // 1024, 'KB,', note)
open(LIST, 'w').write('// What goes over the frame of a painted card (written by tools/over.py): where its layer lies on the card, left, top, width and height in hundredths of the card\'s width.\nexport const OVER = {\n' + ',\n'.join(f'  "{k}": {json.dumps(old[k])}' for k in sorted(old)) + '\n};\n')
