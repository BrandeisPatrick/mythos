# Called by tools/places.mjs: prints the views in one colour and trims the aces.
import colorsys, json, os, sys
from PIL import Image, ImageFilter, ImageDraw, ImageChops, ImageEnhance, ImageOps
FLY = {'fish', 'racer', 'bird', 'starship', 'egypt', 'topology'}
HEAD = {'bird': (.43, .42, .44), 'clockwork': (.52, .4, .56), 'egypt': (.53, .36, .92), 'myth': (.56, .27, .8), 'racer': (.68, .36, .66), 'tech': (.29, .47, .46)}  # painted aces, the small picture of the deck: middle and width of the head, in parts of the painting
NEAR = {'dragon': {'ace': .72, 'win': .74, 'vs': .72}}
def light(w, h):  # one light behind the ace, in the middle of the picture; the edges stay dark, there stand the words
    m = Image.radial_gradient('L').resize((round(w * 1.15), round(h * 1.5)), Image.BICUBIC); m = m.crop(((m.width - w) // 2, round(m.height * .5 - h * .42), (m.width - w) // 2 + w, round(m.height * .5 - h * .42) + h)); return m.point(lambda v: round(255 * (.2 + .8 * max(0, 1 - v / 205) ** 1.15)))
lin = lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4
def tone(rgb, light, s): # this hue, as bright as the eye sees it: white words stand on every one of them
    h, _, q = colorsys.rgb_to_hls(*[x / 255 for x in rgb]); a, b = 0, 1
    for _ in range(24):
        m = (a + b) / 2; c = colorsys.hls_to_rgb(h, m, min(.68, q * s)); a, b = (m, b) if .2126 * lin(c[0]) + .7152 * lin(c[1]) + .0722 * lin(c[2]) < light else (a, m)
    return [round(x * 255) for x in c]
size = {}
for ground, deck, ace, hue in json.loads(sys.argv[1]):
    raw = Image.open(f'build/places/{ground}.png').convert('RGB').resize((1200, 675), Image.LANCZOS); rgb = [int(hue[i:i + 2], 16) for i in (1, 3, 5)]; im = Image.open(f'build/places/{ground}.png').convert('L').resize((1200, 675), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
    n = im.histogram(); all_ = sum(n); cut = lambda k: next(i for i in range(256) if sum(n[:i + 1]) >= all_ * k); lo, hi = cut(.02), max(cut(.985), cut(.02) + 40)
    ends = [tone(rgb, .004, .75), tone(rgb, .026, .85), tone(rgb, .125, .85)]; lut = [[], [], []]; ends.append(tone(rgb, .36, .8))
    for i in range(256):
        x = i / 255; n = 0 if x < .34 else 1 if x < .68 else 2; a, b, k = ends[n], ends[n + 1], (x - (0, .34, .68)[n]) / (.34, .34, .32)[n]
        for c in range(3): lut[c].append(round(a[c] + (b[c] - a[c]) * k))
    im = im.point(lambda v: round(255 * (.16 + .84 * min(1, max(0, (v - lo) / (hi - lo)))))); l_ = light(*im.size); im = ImageChops.add(ImageChops.multiply(im, l_), l_.point(lambda v: round(max(0, v - 90) * .42)))  # and the air there is bright as well
    Image.merge('RGB', [im.point(l) for l in lut]).save(f'assets/look3/print_{deck}.webp', quality=74, method=6); one = Image.merge('RGB', [im.point(l) for l in lut])
    full = ImageEnhance.Contrast(ImageEnhance.Color(ImageChops.multiply(raw, Image.merge('RGB', [l_] * 3))).enhance(1.12)).enhance(1.12); Image.blend(full, one, .42).save(f'assets/look3/place_{deck}.webp', quality=78, method=6)  # its own colours, drawn towards the one of the deck
    pic = Image.open(f'assets/monsters/{ace}/{ace}_pic.webp').convert('RGB'); w, h = pic.size; y = round((h - w) * (.55 if deck == 'kitchen' else .14)); x, k = 0, w
    if deck in HEAD: cx, cy, cw = HEAD[deck]; k = round(cw * w); x = max(0, min(w - k, round(cx * w - k / 2))); y = max(0, min(h - k, round(cy * h - k / 2)))
    pic.crop((x, y, x + k, y + k)).resize((132, 132), Image.LANCZOS).save(f'assets/look3/face_{deck}.webp', quality=78, method=6)
    for kind in ('win', 'vs', 'ace'):  # other poses: win for the page of the end, vs for the match-up
     own = f'build/places/{kind}_{ace}.png'
     if kind != 'ace' and not os.path.exists(own): continue
     src = Image.open(own if os.path.exists(own) else f'assets/monsters/{ace}/{ace}_art.png').convert('RGBA'); src = src.crop(src.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox())
     part = NEAR.get(deck, {}).get(kind, 1); src = src.crop((0, 0, src.width, round(src.height * part)))  # seen from near: only down to the thighs, the name of the card covers the cut
     big = src.copy(); big.thumbnail((1150, 1000), Image.LANCZOS); a = big.getchannel('A')
     fall = Image.linear_gradient('L').resize(big.size).point(lambda v: 255 - round(max(0, v - 120) * .62)); r = ImageChops.multiply(big.convert('RGB'), Image.merge('RGB', [fall] * 3)); r.putalpha(a); big = r  # towards the floor the light leaves him
     # a rim of light on the side away from the sun, and his own shape as a shadow on the floor
     away = ImageChops.offset(a, round(a.width * .006), round(a.width * .003)).filter(ImageFilter.GaussianBlur(1.6)); rim = ImageChops.subtract(a, away).filter(ImageFilter.GaussianBlur(.8)).point(lambda v: round(v * .75)); r = Image.composite(Image.new('RGB', big.size, tuple(tone(rgb, .5, .7))), big.convert('RGB'), ImageChops.multiply(rim, a)); r.putalpha(a); big = r
     w, h = big.size; more = round(h * .035); page = Image.new('RGBA', (w, h + more), (0, 0, 0, 0))
     if deck not in FLY and kind != 'vs' and part == 1:
         flat = round(h * .2); s = a.resize((w, flat), Image.BICUBIC); s = s.transform((w, flat), Image.AFFINE, (1, .9, -.9 * flat, 0, 1, 0), Image.BICUBIC).point(lambda v: round(v * .5)); shade = Image.new('L', page.size, 0); shade.paste(s, (0, h - flat + round(more * .15))); edge = Image.linear_gradient('L').rotate(90, expand=True).resize((w, 1)); edge = Image.eval(edge, lambda v: min(255, round(min(v, 255 - v) * 5))).resize(page.size); shade = ImageChops.multiply(shade, edge)
         box = a.crop((0, round(h * .965), w, h)).point(lambda v: 255 if v > 60 else 0).getbbox() or (0, 0, w, 1); ImageDraw.Draw(shade).ellipse((box[0] - w * .03, h - more * .9, box[2] + w * .03, h + more * .55), fill=175); shade = shade.filter(ImageFilter.GaussianBlur(h * .007)); g = Image.new('RGBA', page.size, (0, 0, 0, 0)); g.putalpha(shade); page = g
     page.alpha_composite(big); big = page
     big.save(f'assets/look3/{kind}_{deck}.webp', quality=82, method=6)
     size[deck if kind == 'ace' else f'{kind}_{deck}'] = big.size
     src.thumbnail((240, 240), Image.LANCZOS); full_ = src.getchannel('A').point(lambda v: 255 if v > 40 else 0).histogram()[255] / 57600; q = max(.8, min(1, (.34 / full_) ** .5)); src = src.resize((round(src.width * q), round(src.height * q)), Image.LANCZOS)  # none weighs much more than the others
     tile = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); tile.alpha_composite(src, ((240 - src.width) // 2, (240 - src.height) // 2)); src = tile; src.save(f'assets/look3/small_{deck}.webp', quality=78, method=6)
     print(deck, big.size, os.path.getsize(f'assets/look3/place_{deck}.webp') // 1000, os.path.getsize(f'assets/look3/ace_{deck}.webp') // 1000, os.path.getsize(f'assets/look3/small_{deck}.webp') // 1000, 'kB')
import glob  # the other monsters that have a pose of their own (tools/aces.json), for the cards that are read large
for f in glob.glob('build/places/out_*.png'):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()); im.thumbnail((720, 720), Image.LANCZOS); im.save(f'assets/look3/{n}.webp', quality=80, method=6); size[n] = im.size
for f in glob.glob('assets/look3/free_*.webp') + glob.glob('assets/look3/lit_*.webp'): size[os.path.basename(f)[:-5]] = Image.open(f).size  # free_<slug>.webp is the painted figure alone, 1290 x 1792; his painting begins at 133, 128 and is 1024 wide
old = 'assets/look3/look.json'; o = json.load(open(old)) if os.path.exists(old) else dict(size={}, sign={}); o['size'].update(size); json.dump(o, open(old, 'w'), separators=(',', ':'))
