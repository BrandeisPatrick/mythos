"""The interface, carved: frames, medallions, icons, crests and the sixteen deck emblems, all in one material language
(dark stone, aged bronze, enamel, gems), seen straight from above and saved with their shadows as transparent pictures.
  /opt/blender-venv/bin/python blender/ui.py [name ...] [spp=48]     -> assets/ui/<name>.webp   (names: see the end; default all)
The logo needs the font Grenze Gotisch 800 (open licence) as build/uifont/gotisch.ttf.
"""
import math
import os
import re
import sys

import bpy
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'ui')
TAU = 2 * math.pi
DECKS = dict(dragon='#c8302c', magician='#7a45c8', fish='#1f63c4', tech='#23272f', sports='#f0761c', myth='#d99a1c', undead='#3f9880', garden='#3f9a2f',
             dino='#8d4f2a', shadow='#34318a', candy='#f884b4', clockwork='#c0643c', arcade='#1fb4dc', racer='#a8c814', band='#dc1c78', western='#d8bc84')
NEW = dict(trooper='#6b7230', bird='#4ca4dc', puppy='#dc9c48', kitchen='#e8604a', hero='#d81b75')  # decks that came later: each emblem is a piece of its own, emblem_<deck>, so that the old ones stay as they are
DECKS2 = dict(egypt='#2a3cae', norse='#6f8798')  # the river and the winter: drawn by `emblems2`, the old sheet stays as it is
lin = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 3294.6 for i in (1, 3, 5)] + [1]


# ------------------------------------------------------------ outlines: lists of points, y up, one unit is what the caller makes of it
def path(d, s=.02, o=50):
    """SVG path (M L Q C Z, absolute) in a box of 100 -> outlines around the middle, y up."""
    out, cur = [], None
    for cmd, args in re.findall(r'([MLQCZ])([^MLQCZ]*)', d):
        v = [float(x) for x in re.findall(r'-?[\d.]+', args)]; v = list(zip(v[::2], v[1::2]))
        if cmd == 'M': cur = [v[0]]; out.append(cur); v = v[1:]; cmd = 'L'
        if cmd == 'L': cur += v
        k = {'Q': 2, 'C': 3}.get(cmd)
        if k:
            for i in range(0, len(v), k):
                p = np.array([cur[-1]] + v[i:i + k]); t = np.linspace(0, 1, 15)[1:, None]
                cur += [tuple(q) for q in ((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2] if k == 2 else (1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3])]
    return [[((x - o) * s, (o - y) * s) for x, y in c] for c in out]


def circle(r, x=0, y=0, n=64): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, TAU, n, endpoint=False)]
def star(n, R, r, x=0, y=0, rot=math.pi / 2): return [(x + (R, r)[i % 2] * math.cos(rot + i * math.pi / n), y + (R, r)[i % 2] * math.sin(rot + i * math.pi / n)) for i in range(2 * n)]
def rect(w, h, r=0, x=0, y=0, n=8):
    if r <= 0: return [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
    return [(x + sx * (w / 2 - r) + r * math.cos(a), y + sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(a0, a0 + 1, n) * math.pi / 2]
def notch(w, h, c, x=0, y=0): # a plate with stepped corners
    a, b = w / 2, h / 2; q = [(a - c, b), (a - c, b - c * .45), (a - c * .45, b - c * .45), (a - c * .45, b - c), (a, b - c)]
    return [(x + p, y + r) for p, r in [*[(-p, r) for p, r in q][::-1][0:0], *q, *[(p, -r) for p, r in q[::-1]], *[(-p, -r) for p, r in q], *[(-p, r) for p, r in q[::-1]]]]
def turn(pts, a, x=0, y=0): c, s = math.cos(a), math.sin(a); return [(x + (p - x) * c - (q - y) * s, y + (p - x) * s + (q - y) * c) for p, q in pts]
def lantern():
    """A paper lantern: five hoops of paper that swell in the middle, a lid, a foot and a tassel."""
    w = lambda y: .60 * math.sqrt(max(0, 1 - (y / .74) ** 2)); out = []
    for i in range(5):
        a, b = -.50 + i * .205, -.50 + i * .205 + .165; ys = np.linspace(a, b, 7); out.append([[(-w(y), y) for y in ys] + [(w(y), y) for y in ys[::-1]]][0:1])
    return out + [[rect(.52, .11, .03, 0, .605)], [rect(.44, .11, .03, 0, -.605)], [rect(.07, .20, .02, 0, .74)], [rect(.10, .20, .03, 0, -.76)]]
def move(pts, x, y, k=1): return [(p * k + x, q * k + y) for p, q in pts]
def flip(pts): return [(-p, q) for p, q in pts][::-1]


# ------------------------------------------------------------ materials
def material(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    kind, _, col = name.partition(':')
    def node(t, **kw):
        n = nt.nodes.new('ShaderNode' + t)
        for k, v in kw.items(): n.inputs[k].default_value = v
        return n
    def ramp(a, *stops):
        n = node('ValToRGB'); e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = lin(c) if isinstance(c, str) else (c, c, c, 1)
        L(a, n.inputs[0]); return n.outputs[0]
    pos = node('TexCoord').outputs['Object']; noise = lambda s, d=6: (lambda n: (L(pos, n.inputs['Vector']), n)[1])(node('TexNoise', Scale=s, Detail=d)).outputs[0]
    round_ = node('Bevel', Radius=.018 if kind != 'stone' else .03); round_.samples = 3
    ao = node('AmbientOcclusion', Distance=.14); ao.samples = 3
    def bump(tex, k, dist=.02): n = node('Bump', Strength=k, Distance=dist); L(tex, n.inputs['Height']); L(round_.outputs[0], n.inputs['Normal']); L(n.outputs[0], b.inputs['Normal'])
    def grime(c, dark, lo=.35, hi=.85): # dirt sits in the corners
        x = node('Mix'); x.data_type = 'RGBA'; L(ramp(ao.outputs['AO'], (lo, 0.), (hi, 1.)), x.inputs[0]); x.inputs[6].default_value = lin(dark)
        L(c, x.inputs[7]) if hasattr(c, 'links') else setattr(x.inputs[7], 'default_value', c); L(x.outputs[2], b.inputs['Base Color'])
    if kind in ('bronze', 'gold', 'steel', 'iron'):
        a, c, d = dict(bronze=('#a26c34', '#cf9c56', '#1c120c'), gold=('#d08a20', '#ffd880', '#3a1c08'), steel=('#aab0ba', '#dfe3e8', '#23252b'), iron=('#4a4852', '#78757f', '#0c0b0e'))[kind]
        grime(ramp(noise(5), (.36, a), (.66, c)), d); b.inputs['Metallic'].default_value = 1
        L(ramp(noise(9), (.3, .24), (.7, .46)), b.inputs['Roughness']); bump(noise(7, 3), .22, .05)
    elif kind == 'stone':
        grime(ramp(noise(3.2, 9), (.3, '#17121b'), (.7, '#2f2833')), '#060408', .2, .9); b.inputs['Roughness'].default_value = .62; bump(noise(11, 10), .55, .03)
    elif kind == 'enamel':
        c = np.array(lin(col)); grime(tuple(c), '#%02x%02x%02x' % tuple(int(int(col[i:i + 2], 16) * .22) for i in (1, 3, 5)), .3, .95); b.inputs['Roughness'].default_value = .3; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .06; bump(noise(4, 2), .12, .05)
    elif kind == 'gem':
        b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = .08; b.inputs['Coat Weight'].default_value = 1; b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = .7
    elif kind == 'ivory':
        grime(ramp(noise(6), (.3, '#d9c49c'), (.7, '#fff6e0')), '#5a3418', .3, .8); b.inputs['Roughness'].default_value = .38; b.inputs['Coat Weight'].default_value = .4; L(round_.outputs[0], b.inputs['Normal'])
    return m


# ------------------------------------------------------------ solids
def add(me, mat, z=0, smooth=True):
    me.materials.append(material(mat)); o = bpy.data.objects.new('part', me); o.location.z = z; bpy.context.scene.collection.objects.link(o); return o
def relief(outlines, h=.1, z=0, mat='bronze', bevel=.03):
    """Raises outlines from the ground, with rounded edges; an outline inside another is a hole."""
    if outlines and isinstance(outlines[0], tuple): outlines = [outlines]
    c = bpy.data.curves.new('part', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(h / 2 - bevel, .001); c.bevel_depth = bevel; c.bevel_resolution = 3; c.offset = -bevel
    for pts in outlines:
        s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, (x, y) in zip(s.points, pts): p.co = (x, y, 0, 1)
    o = add(c, mat, z + h / 2); return o
def lathe(profile, mat, x=0, y=0, z=0, n=128, flat=False):
    a = np.linspace(0, TAU, n, endpoint=False); v = [(x + r * math.cos(t), y + r * math.sin(t), q) for r, q in profile for t in a]; k = len(profile)
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]
    me = bpy.data.meshes.new('part'); me.from_pydata(v, [], [q[::-1] for q in f]); me.polygons.foreach_set('use_smooth', [not flat] * len(f)); return add(me, mat, z)
def hoop(R, w, h, mat='bronze', x=0, y=0, z=0): # a round moulding
    return lathe([(R + w / 2 * math.cos(t), h * max(math.sin(t), 0)) for t in np.linspace(math.pi, 0, 14)], mat, x, y, z)
def dome(R, h, mat, x=0, y=0, z=0, **k): return lathe([(1e-4, h)] + [(R * math.sin(t), h * math.cos(t)) for t in np.linspace(.1, math.pi / 2, 14)], mat, x, y, z, **k)
def gem(R, mat, x=0, y=0, z=0, n=8, h=.7): lathe([(1e-4, R * h), (R * .52, R * h), (R * .9, R * h * .5), (R, 0)], mat, x, y, z, n=n, flat=True)
def stargem(R, mat, x=0, y=0, z=0, r=.45, h=.45, n=5):
    p = star(n, R, R * r, x, y); v = [(*q, 0) for q in p] + [(x, y, R * h)]; me = bpy.data.meshes.new('part'); me.from_pydata(v, [], [(i, (i + 1) % (2 * n), 2 * n) for i in range(2 * n)]); return add(me, mat, z)
def drop(L, w, x, y, a, h=.06, z=0, mat='bronze'): # a leaf or a stroke, thick in the middle
    t = np.linspace(0, 1, 16); up = [(L * q, w / 2 * math.sin(math.pi * q ** .8)) for q in t]; relief(move(turn(up + [(p, -q) for p, q in up[1:-1]][::-1], a), x, y), h, z, mat, min(.02, w * .2))


# ------------------------------------------------------------ the emblems
def heart():
    return [rect(9, 9, 1.4, 14 + 12 * j, 86 - 20 - 12 * i) for i, r in enumerate(('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...')) for j, q in enumerate(r) if q == 'X']
def gear(n, R, r, k=.5): return [(q * math.cos(a), q * math.sin(a)) for i in range(n) for a0 in [i * TAU / n] for d, q in ((-.5 * k, r), (-.32 * k, R), (.32 * k, R), (.5 * k, r)) for a in [a0 + d * TAU / n]]
def symbol(n):
    """Each symbol: a list of (outlines, extra height); in a box of about 1.6 units."""
    s = .0165; P = lambda d: path(d, s); M = lambda d: [*(q := path(d, s)), *[flip(c) for c in q]]
    one = lambda *ps: [[p] for p in ps]
    return dict(
        dragon=lambda: [*one(*M('M37 40 C28 32 22 22 25 4 C11 18 11 40 31 53 Z')), *one(*M('M31 55 L12 56 L31 67 Z')), P('M50 26 C62 28 70 38 69 49 C68 59 60 64 58 75 C57 84 54 92 50 95 C46 92 43 84 42 75 C40 64 32 59 31 49 C30 38 38 28 50 26 Z M37 47 L47 55 L40 57 Z M63 47 L60 57 L53 55 Z')],
        magician=lambda: [[star(8, .76, .3), circle(.17)]] + one(circle(.09)),
        fish=lambda: [P('M50 4 L60 25 L55 25 L55 52 C66 49 70 41 70 31 L64 31 L74 12 L84 31 L79 31 C79 51 69 60 55 63 L55 94 L45 94 L45 63 C31 60 21 51 21 31 L16 31 L26 12 L36 31 L30 31 C30 41 34 49 45 52 L45 25 L40 25 Z')],
        tech=lambda: [[star(3, .76, .76), star(3, .59, .59)], P('M57 20 L32 54 L48 54 L43 80 L68 45 L52 45 Z')],
        sports=lambda: [*one(*M('M31 20 L13 20 C13 40 20 50 37 53 L34 45 C26 42 22 37 22 28 L31 28 Z')), P('M28 12 L72 12 C72 44 64 56 55 61 L55 71 L67 78 L67 88 L33 88 L33 78 L45 71 L45 61 C36 56 28 44 28 12 Z')],
        myth=lambda: [P('M50 8 L92 34 L8 34 Z M50 17 L43 28 L57 28 Z')] + one(*[rect(.15, .62, 0, x, -.1) for x in (-.5, -.17, .17, .5)], rect(1.3, .16, 0, 0, -.55)),
        undead=lambda: [P('M50 8 C74 8 88 24 88 43 C88 56 81 62 74 66 L71 86 L29 86 L26 66 C19 62 12 56 12 43 C12 24 26 8 50 8 Z') + [circle(.165, -.27, .06), circle(.165, .27, .06), *P('M50 55 L56 66 L44 66 Z'), rect(.04, .2, 0, -.13, -.5), rect(.04, .2, 0, .13, -.5)]],
        garden=lambda: one(*[turn(path('M50 45 C30 36 30 12 50 5 C70 12 70 36 50 45 Z', s)[0], i * TAU / 5) for i in range(5)]) + one(circle(.17)),
        dino=lambda: [P('M50 54 C64 54 72 64 70 76 C68 88 58 93 50 93 C42 93 32 88 30 76 C28 64 36 54 50 54 Z')] + one(*[turn(P('M50 3 C60 18 62 34 57 48 L43 48 C38 34 40 18 50 3 Z')[0], a, 0, -.4) for a in (0, .72, -.72)]),
        shadow=lambda: lantern(),
        candy=lambda: one(*M('M33 42 L5 24 L13 50 L5 76 L33 58 Z')) + [[circle(.4)] + path('M50 30 C62 32 66 44 58 52 C54 56 46 54 46 48 C48 52 54 50 54 44 C54 38 46 36 40 42 C42 34 46 30 50 30 Z', s)],
        clockwork=lambda: [[gear(10, .78, .62), circle(.44)]] + one(rect(.09, .4, .03, 0, .16), turn(rect(.09, .32, .03, 0, .12), -2.1), circle(.1)),
        arcade=lambda: one(*[move(c, -50 * s, -50 * s, s) for c in heart()]),
        racer=lambda: [[circle(.56, .2), circle(.42, .2)]] + one([(.88, 0), (.3, .13), (.0, .3), (-.06, .1), (-.2, 0), (-.06, -.1), (.0, -.3), (.3, -.13)][::-1], *[[(-.86 + d, y - .055), (-.44, y - .055), (-.44, y + .055), (-.86 + d, y + .055)] for y, d in ((.27, .14), (0, 0), (-.27, .14))]),  # a flying racer shoots through a hover ring
        hero=lambda: [[[(q * math.cos(t), q * math.sin(t)) for q, l in ((.8, np.linspace(a - .40, a + .40, 9)), (.66, np.linspace(a + .38, a - .38, 9))) for t in l]] for a in [i * TAU / 6 + TAU / 12 for i in range(6)]] + [[[(-.40, .30), (0, .46), (.40, .30), (.36, -.14), (0, -.52), (-.36, -.14)][::-1], [(-.29, .13), (-.06, -.03), (-.09, -.10), (-.27, -.02)], [(.29, .13), (.27, -.02), (.09, -.10), (.06, -.03)]]],  # a mask with two cuts for eyes, in the clasp with its six notches
        trooper=lambda: one(circle(.24, 0, .34), [(-.72, .12), (-.72, -.22), (0, -.68), (.72, -.22), (.72, .12), (0, -.32)][::-1]),
        band=lambda: [P('M34 20 L82 8 L82 70 L73 70 L73 29 L43 36 L43 80 L34 80 Z')] + one(turn([(x * 1.35 - .42, y - .48) for x, y in circle(.15)], .3, -.42, -.48), turn([(x * 1.35 + .22, y - .32) for x, y in circle(.15)], .3, .22, -.32)),
        bird=lambda: [*one(*M('M39 45 C27 41 13 26 8 5 C25 9 38 21 41 35 Z')), *one(*M('M40 56 C27 55 11 44 5 27 C20 30 33 38 39.5 47 Z')), *one(*M('M41 67 C29 69 15 62 7 49 C20 47 33 51 40 58 Z')), P('M49 16 C56 15 60 20 59 27 L70 33 L58 35 C61 48 60 62 55 73 L64 94 L50 86 L36 94 L45 73 C40 62 39 48 42 35 C39 25 42 17 49 16 Z') + [circle(.034, .07, .43)]],
        kitchen=lambda: [P('M20 48 L20 40 C6 36 8 24 22 25 L78 25 C92 24 94 36 80 40 L80 48 Z'), P('M10 52 L90 52 L90 56 C86 65 79 65 74 58 C69 66 63 66 58 58 C53 66 47 66 42 58 C37 66 31 66 26 58 C21 65 14 65 10 56 Z'), P('M16 70 L84 70 L84 75 L16 75 Z'), P('M18 80 L82 80 L82 86 C82 91 79 93 75 93 L25 93 C21 93 18 91 18 86 Z'), [circle(.135, 0, .70), circle(.03, 0, .70)], P('M48 16.5 L52 16.5 L52 25 L48 25 Z')],
        puppy=lambda: one([(.54 * (1 + .16 * math.cos(3 * (a - math.pi / 2))) * math.cos(a), -.32 + .42 * (1 + .16 * math.cos(3 * (a - math.pi / 2))) * math.sin(a)) for a in np.linspace(0, TAU, 60, endpoint=False)], *[turn([(x + p, y + q * 1.4) for p, q in circle(.165 + .02 * (abs(x) < .4))], t, x, y) for x, y, t in ((-.62, .10, .45), (-.24, .47, .12), (.24, .47, -.12), (.62, .10, -.45))]),
        western=lambda: [[star(5, .66, .34), circle(.13)]] + one(*[circle(.11, .68 * math.cos(a), .68 * math.sin(a)) for a in [math.pi / 2 + i * TAU / 5 for i in range(5)]]),
        egypt=lambda: one(*M('M61 47 C75 46 90 36 97 21 C100 41 89 56 63 59 Z'), *M('M63 62 C78 61 89 55 94 45 C94 64 81 72 63 71 Z'), *M('M62 74 C73 74 82 70 87 63 C85 79 74 86 58 84 Z'), *M('M48.4 44 L48.4 94 C38 89 34 74 36 57 C37 49 42 44 48.4 44 Z')) + [P('M35 41 C36 29 64 29 65 41 Z')] + one(circle(.155, 0, .56)),
        norse=lambda: [P('M29 97 C27 84 33 74 41 64 C47 56 47 48 42 40 C36 32 38 23 46 19 C54 14 62 16 70 21 C80 24 90 26 98 24 C99 32 96 38 89 40 L85 48 L80 41 L76 49 L71 42 L64 43 C62 47 63 50 66 52 C74 54 83 53 91 49 C90 58 82 64 73 64 C67 64 63 63 60 62 C54 72 51 84 55 97 Z M56 26 L69 30 L58 34 Z')] + one(*[P(d)[0] for d in ('M40 22 C34 9 20 5 8 12 C20 13 28 19 31 31 C34 32 38 29 40 22 Z', 'M37 42 C29 33 16 33 6 42 C18 41 26 45 32 54 Z', 'M34 64 C26 56 14 58 7 67 C17 65 23 69 27 77 Z')]),
    )[n]()


def medal(x, y, col, sym, k=1.0, rim='bronze'):
    hoop(k, .2 * k, .13 * k, rim, x, y); hoop(.86 * k, .06 * k, .1 * k, 'gold', x, y); dome(.9 * k, .05, f'enamel:{col}', x, y, .01)
    for i in range(4): gem(.075 * k, 'gem:#ffc850', x + k * math.cos(i * TAU / 4 + TAU / 8), y + k * math.sin(i * TAU / 4 + TAU / 8), .11 * k)
    for o in symbol(sym): relief([move(c, x, y, k * .88) for c in o], .16 * k, .03, 'ivory', .028 * k)


# ------------------------------------------------------------ single pieces: name -> (width, height in units, pixels a unit, builder)
def emblems():
    for i, (n, c) in enumerate((n, DECKS[n]) for n in SHEET): medal(-3.6 + 2.4 * (i % 4), 3.6 - 2.4 * (i // 4), c, n)

def emblems2():
    for i, (n, c) in enumerate(DECKS2.items()): medal(-1.2 + 2.4 * i, 0, c, n)

def icons():
    at = lambda i: (-3.3 + 2.2 * (i % 4), 2.2 - 2.2 * (i // 4)); s = .0175
    def put(i, d, mat='gold', h=.2, z=0, a=0, k=1): [relief(move(turn(c, a), *at(i), k), h, z, mat, .035) for c in path(d, s)]
    a = -math.pi / 4
    put(0, 'M50 0 L60 14 L58 62 L42 62 L40 14 Z', 'steel', .2, .02, a); put(0, 'M50 4 L52 14 L51.6 60 L48.4 60 L48 14 Z', 'iron', .04, .2, a); put(0, 'M24 60 L76 60 L79 72 L21 72 Z', 'gold', .26, 0, a); put(0, 'M44 72 L56 72 L55 90 L45 90 Z', 'bronze', .2, 0, a); x, y = move(turn([(0, -.78)], a), *at(0))[0]; gem(.16, 'gem:#ff4030', x, y, .1)
    put(1, 'M50 4 C62 13 78 16 90 15 C90 54 78 82 50 98 C22 82 10 54 10 15 C22 16 38 13 50 4 Z', 'gold', .18); put(1, 'M50 17 C60 24 70 27 80 27 C79 54 70 74 50 86 C30 74 21 54 20 27 C30 27 40 24 50 17 Z', 'enamel:#2a63b8', .1, .14); x, y = at(1); stargem(.3, 'steel', x, y, .23, .35, .4, 4)
    for q in range(3): x, y = at(2); relief(rect(1.02, 1.42, .1, x - .16 + .16 * q, y - .12 + .12 * q), .08, .08 * q, 'gold' if q == 2 else 'bronze', .025)
    relief(rect(.78, 1.16, .04, x + .16, y + .12), .05, .22, 'enamel:#7a2622', .015); stargem(.3, 'gold', x + .16, y + .12, .27, .4, .5, 4)
    put(3, 'M22 88 L22 42 C22 22 36 8 50 8 C64 8 78 22 78 42 L78 88 Z', 'steel', .2); put(3, 'M12 84 L88 84 L88 98 L12 98 Z', 'steel', .28); put(3, 'M45 24 L55 24 L55 36 L67 36 L67 46 L55 46 L55 72 L45 72 L45 46 L33 46 L33 36 L45 36 Z', 'iron', .06, .19)
    x, y = at(4)
    for q, t in enumerate((.42, 0, -.42)): relief(move(turn(rect(.74, 1.12, .08, 0, .3), t, 0, -.75), x, y - .02), .08, .09 * q, 'gold', .025); relief(move(turn(rect(.54, .9, .04, 0, .3), t, 0, -.75), x, y - .02), .05, .09 * q + .05, 'enamel:#7a2622', .012)
    stargem(.95, 'gem:#ffb020', *at(5), 0, .5, .5)
    ex, ey = at(6); [relief(move(c, ex, ey), .16, 0, 'gold', .03) for c in ()]
    relief([move(c, ex, ey) for c in path('M2 50 C20 22 36 14 50 14 C64 14 80 22 98 50 C80 78 64 86 50 86 C36 86 20 78 2 50 Z M16 50 C28 32 40 25 50 25 C60 25 72 32 84 50 C72 68 60 75 50 75 C40 75 28 68 16 50 Z', s)], .2, 0, 'gold', .035); dome(.36, .16, 'enamel:#7a2622', ex, ey, .02); stargem(.27, 'gem:#ffd060', ex, ey, .16, .38, .5, 4)
    put(7, 'M8 38 L92 38 L92 92 L8 92 Z', 'gold', .16); put(7, 'M17 47 L83 47 L83 83 L17 83 Z', 'enamel:#7a2622', .08, .11); put(7, 'M41 52 L64 65 L41 78 Z', 'ivory', .1, .15); [put(7, d, m, .18, 0, .16) for d, m in (('M8 16 L92 16 L92 32 L8 32 Z', 'gold'), ('M20 14 L34 14 L26 34 L12 34 Z', 'iron'), ('M48 14 L62 14 L54 34 L40 34 Z', 'iron'), ('M76 14 L90 14 L82 34 L68 34 Z', 'iron'))]
    bx, by = at(8); relief(move(rect(1.76, 1.5, .1), bx, by), .1, 0, 'bronze', .03); [relief(rect(.34, .48, .04, bx - .55 + .55 * i, by - .33 + .66 * j), .1, .08, 'gold' if j == 0 else 'enamel:#a32a24', .025) for i in range(3) for j in range(2)]
    put(9, 'M22 6 L78 6 L78 16 C78 34 62 42 57 50 C62 58 78 66 78 84 L78 94 L22 94 L22 84 C22 66 38 58 43 50 C38 42 22 34 22 16 Z', 'gold', .16); put(9, 'M32 80 C36 68 46 66 50 58 C54 66 64 68 68 80 L68 84 L32 84 Z M36 22 L64 22 C62 34 54 38 50 44 C46 38 38 34 36 22 Z', 'gem:#e04028', .06, .14)
    lx, ly = at(10); hoop(.62, .24, .16, 'gold', lx, ly); gem(.4, 'gem:#ff4030', lx, ly, .02, 8, .5)
    lx, ly = at(11); [relief(move(turn(rect(1.5, .3, .1), t), lx, ly), .2, 0, 'gold', .04) for t in (TAU / 8, -TAU / 8)]

def panel(w=2.4, h=2.4, c=.3):
    relief(notch(w - .06, h - .06, c), .1, 0, 'stone', .02); relief([notch(w - .06, h - .06, c), notch(w - .24, h - .24, c * .9)], .2, 0, 'bronze', .03); relief([notch(w - .34, h - .34, c * .8), notch(w - .385, h - .385, c * .78)], .13, 0, 'gold', .008)
    for sx in (-1, 1):
        for sy in (-1, 1): relief(turn(rect(.2, .2, .03, sx * (w / 2 - .3), sy * (h / 2 - .3)), TAU / 8, sx * (w / 2 - .3), sy * (h / 2 - .3)), .22, 0, 'bronze', .03); gem(.07, 'gem:#c03026', sx * (w / 2 - .3), sy * (h / 2 - .3), .2, 4)

def frame(w=2.4, h=2.4):
    relief([rect(w - .06, h - .06, .08), rect(w - .26, h - .26, .03)], .2, 0, 'bronze', .035); relief([rect(w - .3, h - .3, .03), rect(w - .35, h - .35, .02)], .12, 0, 'gold', .01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            relief([(sx * (w / 2 - p), sy * (h / 2 - q)) for p, q in ((.0, .0), (.62, .0), (.5, .2), (.32, .32), (.2, .5), (.0, .62))], .24, 0, 'bronze', .03); gem(.09, 'gem:#c03026', sx * (w / 2 - .17), sy * (h / 2 - .17), .22, 4)

def button(col, w=2.4, h=1.2):
    relief(rect(w - .06, h - .06, .14), .12, 0, 'bronze', .03); relief([rect(w - .06, h - .06, .14), rect(w - .2, h - .2, .09)], .2, 0, 'bronze', .03); relief(rect(w - .24, h - .24, .07), .16, 0, f'enamel:{col}' if col else 'stone', .05)

def nameplate():
    W, H = 6.8, 2.0; x = -W / 2 + H / 2
    arc = lambda y: [(x + .9 * math.cos(a), .9 * math.sin(a)) for a in np.linspace(-math.asin(y / .9), math.asin(y / .9), 24)]; body = arc(.72) + [(W / 2 - .3, .72), (W / 2 - .06, .45), (W / 2 - .06, -.45), (W / 2 - .3, -.72)]; inner = [(p + .1, q) for p, q in arc(.6)] + [(W / 2 - .36, .6), (W / 2 - .19, .4), (W / 2 - .19, -.4), (W / 2 - .36, -.6)]
    relief(body, .1, 0, 'stone', .02); relief([body, inner], .18, 0, 'bronze', .03)
    lathe([(.69, 0), (.69, .16), (.73, .26), (.8, .26), (.84, .2), (.88, .3), (.95, .3), (.98, .2), (.98, 0)], 'bronze', x)
    for i in range(8): a = i * TAU / 8; (gem(.09, 'gem:#c03026', x + .9 * math.cos(a), .9 * math.sin(a), .26) if i % 2 == 0 else dome(.05, .05, 'gold', x + .9 * math.cos(a), .9 * math.sin(a), .28))

def gauge():
    W, H = 6.0, .6
    relief([rect(W - .06, H - .06, .26), rect(W - .3, H - .22, .19)], .16, 0, 'bronze', .03)
    for sx in (-1, 1): relief(turn(rect(.34, .34, .04, sx * (W / 2 - .28)), TAU / 8, sx * (W / 2 - .28)), .22, 0, 'bronze', .03); gem(.12, 'gem:#ffc850', sx * (W / 2 - .28), 0, .2)

def socket(col='#3a1a1c', n=8):
    lathe([(.7, 0), (.72, .14), (.78, .2), (.84, .16), (.88, .24), (.96, .22), (1, .1), (1, 0)], 'bronze'); dome(.74, .04, 'stone', 0, 0, .02)
    for i in range(n): dome(.045, .04, 'gold', .92 * math.cos(i * TAU / n + .39), .92 * math.sin(i * TAU / n + .39), .22)

def endturn(on):
    m, g = ('bronze', 'gold') if on else ('iron', 'iron')
    for i in range(16): a = i * TAU / 16; relief(turn([(1.06, -.13), (1.32 if i % 2 else 1.24, 0), (1.06, .13)], a), .1, 0, m, .02)
    lathe([(.86, 0), (.88, .2), (.94, .26), (1., .2), (1.03, .3), (1.12, .3), (1.17, .18), (1.17, 0)], m); hoop(.86, .05, .2, g, z=.05)
    dome(.86, .2, 'enamel:#98120e' if on else 'stone', z=.03)
    for i in range(8): gem(.075, 'gem:#ffcf5a' if on else 'gem:#4a5a78', 1.07 * math.cos(i * TAU / 8), 1.07 * math.sin(i * TAU / 8), .27)

def flourish():
    for s in (-1, 1):
        a = 0 if s > 0 else math.pi
        drop(3.0, .11, s * .42, 0, a, .1, 0, 'gold'); drop(1.5, .09, s * .42, 0, a + s * .16, .08, 0, 'bronze'); drop(1.5, .09, s * .42, 0, a - s * .16, .08, 0, 'bronze'); stargem(.13, 'gold', s * 3.5, 0, 0, .4, .5, 4)
        relief(turn(rect(.17, .17, .02, s * .5), TAU / 8, s * .5), .16, 0, 'gold', .02)
    relief(turn(rect(.5, .5, .03), TAU / 8), .16, 0, 'bronze', .03); gem(.24, 'gem:#c83228', 0, 0, .12, 4, .6)

def laurel(mat, droop=0):
    for s in (-1, 1):
        for i in range(9):
            a = -2.0 + i * .27; r = 1.42 + droop * i * .012; x, y = r * math.cos(a), r * math.sin(a) + .05
            for t in (.75, -.35): drop(.52 - i * .012, .2, s * x, y, (a + math.pi / 2 + t) if s > 0 else math.pi - (a + math.pi / 2 + t), .1, .02 + .02 * (t > 0), mat)

SHIELD = 'M50 2 C62 11 78 14 92 13 C92 54 80 82 50 99 C20 82 8 54 8 13 C22 14 38 11 50 2 Z'
def victory():
    for i in range(24): relief(turn([(1.0, -.07), (1.98 if i % 2 else 1.72, 0), (1.0, .07)], i * TAU / 24 + .13), .05, 0, 'bronze', .012)
    laurel('gold'); relief(path(SHIELD, .023), .2, .05, 'gold', .05); relief(path(SHIELD, .0185), .1, .2, 'enamel:#8e1f1c', .03); stargem(.62, 'gold', 0, .05, .3, .42, .5, 8); gem(.2, 'gem:#ffd060', 0, .05, .5)
    for i in range(5): relief(turn([(-.12, 1.12), (0, 1.62 if i % 2 == 0 else 1.45), (.12, 1.12)], (i - 2) * .27), .16, .1, 'gold', .025); gem(.07, 'gem:#ff5040', 1.36 * math.sin(-(i - 2) * .27), 1.36 * math.cos((i - 2) * .27) - .04, .25)
def defeat():
    laurel('iron', 3); cut = [(50, 2), (45, 22), (56, 38), (44, 56), (55, 74), (50, 99)]; L = 'L'.join(f'{x} {y} ' for x, y in cut[::-1][1:])
    l = path('M50 2 C38 11 22 14 8 13 C8 54 20 82 50 99 L' + L + 'Z', .023); r = path('M50 2 C62 11 78 14 92 13 C92 54 80 82 50 99 L' + L + 'Z', .023)
    for q, t, d in ((l, .13, -.12), (r, -.17, .13)):
        o = [move(turn(c, t), d, -.02 - abs(t)) for c in q]; relief(o, .2, .05, 'iron', .04); relief([move(c, d * .22 + (.86 - 1) * 0, 0, .8) for c in o], .08, .22, 'stone', .02)
    for x, y, a in ((-.95, -1.3, .5), (.9, -1.42, 2), (.25, -1.62, 1)): relief(move(turn(star(3, .16, .08), a), x, y), .1, 0, 'iron', .02)

def logo():
    """The word mark: flat dark ink, nothing carved, for the light glass interface."""
    f = ImageFont.truetype(os.path.join(ROOT, 'build', 'uifont', 'gotisch.ttf'), 300); a, b, c, d = f.getbbox('Mythos'); im = Image.new('RGBA', (c - a + 8, d - b + 8)); ImageDraw.Draw(im).text((4 - a, 4 - b), 'Mythos', font=f, fill='#1b2036'); save(im, 'logo')

def card(kind):
    """The metalwork of a card, 5.9 x 8.6: rim, name bar, picture frame, plates for the values. The coloured field shows through."""
    W, H = 5.9, 8.6; m = dict(monster='bronze', ace='gold', spell='steel', trap='iron')[kind]
    relief([rect(W, H, .3), rect(W - .34, H - .34, .16)], .22, 0, m, .05)
    relief(rect(W - .56, .86, .1, 0, 3.66), .1, 0, 'stone', .02); relief([rect(W - .5, .92, .12, 0, 3.66), rect(W - .64, .78, .08, 0, 3.66)], .16, 0, m, .025)
    top, bot = (2.62, -1.5) if kind in ('monster', 'ace') else (3.06, -1.75); h = top - bot; y = (top + bot) / 2
    relief([rect(W - .5, h, .1, 0, y), rect(W - .8, h - .3, .05, 0, y)], .2, 0, m, .04)
    y, h = -3.72, .78; relief(rect(W - .56, h, .1, 0, y), .1, 0, 'stone', .02); relief([rect(W - .5, h + .06, .12, 0, y), rect(W - .64, h - .08, .08, 0, y)], .16, 0, m, .025)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - .2), sy * (H / 2 - .2)
            if kind in ('ace', 'trap'): relief([(x + sx * .2 - sx * p, y + sy * .2 - sy * q) for p, q in ((0, 0), (1.0, 0), (.62, .3), (.3, .62), (0, 1.0))], .28, 0, m, .04)
            gem(.15 if kind == 'ace' else .1, dict(monster='gem:#d08a30', ace='gem:#ff4030', spell='gem:#40e0d0', trap='gem:#e040a0')[kind], x, y, .22, 4)

def small(kind):
    """The same card for the hand, where it is as wide as a thumb: big name bar, big picture, big values."""
    W, H = 5.9, 8.6; m = dict(monster='bronze', ace='gold', spell='steel', trap='iron')[kind]; bar = lambda y, h: (relief(rect(W - .5, h, .16, 0, y), .1, 0, 'stone', .02), relief([rect(W - .4, h + .08, .2, 0, y), rect(W - .74, h - .26, .1, 0, y)], .2, 0, m, .05))
    relief([rect(W, H, .4), rect(W - .44, H - .44, .2)], .24, 0, m, .07); bar(3.42, 1.36); bar(-3.42, 1.36); relief([rect(W - .44, 5.4, .1), rect(W - .8, 5.1, .1)], .2, 0, m, .05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 - .24), sy * (H / 2 - .24)
            if kind in ('ace', 'trap'): relief([(x + sx * .24 - sx * p, y + sy * .24 - sy * q) for p, q in ((0, 0), (1.3, 0), (.8, .4), (.4, .8), (0, 1.3))], .3, 0, m, .05)
            gem(.24 if kind == 'ace' else .16, dict(monster='gem:#d08a30', ace='gem:#ff4030', spell='gem:#40e0d0', trap='gem:#e040a0')[kind], x, y, .24, 4)

def back():
    W, H = 5.9, 8.6; relief(rect(W, H, .3), .06, 0, 'stone', .02); relief([rect(W, H, .3), rect(W - .4, H - .4, .16)], .22, 0, 'bronze', .05); relief([rect(W - .8, H - .8, .1), rect(W - .9, H - .9, .08)], .12, 0, 'gold', .015)
    for r, k in ((2.15, 16), (1.55, 8)):
        for i in range(k): relief(turn([(r * .55, -.16), (r, 0), (r * .55, .16)], i * TAU / k), .14, 0, 'bronze' if k > 8 else 'gold', .03)
    hoop(1.0, .2, .2, 'bronze'); hoop(2.3, .1, .14, 'bronze'); dome(.9, .16, 'enamel:#7a1f1c', z=.04); stargem(.62, 'gold', 0, 0, .18, .4, .5, 4)
    for sy in (-1, 1):
        for s in (-1, 1): drop(1.7, .3, 0, sy * 3.05, 0 if s > 0 else math.pi, .12, 0, 'bronze')
        gem(.28, 'gem:#c83228', 0, sy * 3.05, .08, 4)


PIECES = dict(emblems=(9.6, 9.6, 80, emblems), emblems2=(4.8, 2.4, 80, emblems2), icons=(8.8, 6.6, 60, icons), panel=(2.4, 2.4, 100, panel), frame=(2.4, 2.4, 100, frame), btn_red=(2.4, 1.2, 80, lambda: button('#8a130f')), btn_dark=(2.4, 1.2, 80, lambda: button('')), btn_gold=(2.4, 1.2, 80, lambda: button('#a8680e')),
              plate=(6.8, 2.0, 100, nameplate), gauge=(6.0, .6, 100, gauge), socket=(2.1, 2.1, 72, socket), end_on=(2.7, 2.7, 96, lambda: endturn(1)), end_off=(2.7, 2.7, 96, lambda: endturn(0)), flourish=(7.6, .8, 100, flourish),
              victory=(4.2, 4.0, 110, victory), defeat=(4.2, 4.0, 110, defeat), card=(5.9, 8.6, 80, lambda: card('monster')), card_ace=(5.9, 8.6, 80, lambda: card('ace')), card_spell=(5.9, 8.6, 80, lambda: card('spell')), card_trap=(5.9, 8.6, 80, lambda: card('trap')), back=(5.9, 8.6, 50, back), **{f'mini{k}': (5.9, 8.6, 42, lambda n=n: small(n)) for k, n in (('', 'monster'), ('_ace', 'ace'), ('_spell', 'spell'), ('_trap', 'trap'))})
PIECES.update({f'emblem_{n}': (2.4, 2.4, 80, lambda n=n, c=c: medal(0, 0, c, n)) for n, c in {**NEW, 'racer': DECKS['racer']}.items()})
CELLS = dict(emblems=(4, 4, [f'emblem_{n}' for n in DECKS]), emblems2=(2, 1, [f'emblem_{n}' for n in DECKS2]), icons=(4, 3, ['atk', 'def', 'deck', 'grave', 'hand', 'star', 'cam_smart', 'cam_film', 'cam_board', 'wait', 'jewel', 'close']))


def render(name, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H, px, make = PIECES[name]; make()
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .06; r.film_transparent = True; r.resolution_x, r.resolution_y = round(W * px), round(H * px); sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(W, H); o = bpy.data.objects.new('c', cam); o.location.z = 10; sc.collection.objects.link(o); sc.camera = o
    if name not in ('back',):
        me = bpy.data.meshes.new('g'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('g', me); g.is_shadow_catcher = True; sc.collection.objects.link(g)
    # a studio: dark room, one big soft window up and to the left, a warm strip on the right, a bright band the flat metal mirrors
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeSeparateXYZ'); ad = nt.nodes.new('ShaderNodeMath'); ra = nt.nodes.new('ShaderNodeValToRGB')
    L(tc.outputs['Generated'], mp.inputs[0]); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; ad.inputs[2].default_value = .5; L(mp.outputs['Y'], ad.inputs[0]); L(ad.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements
    for q, (p, c) in zip([e[0], e[1], e.new(.5), e.new(.62)], ((0, (.05, .035, .05, 1)), (1, (.9, .85, .8, 1)), (.44, (.16, .12, .12, 1)), (.6, (1.1, 1., .9, 1)))): q.position = p; q.color = c
    L(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .75
    for x, y, z, size, p, c in ((-6, 7, 7, 3.5, 520, (1, .95, .88)), (7, -1, 4, 1.5, 120, (1, .6, .35)), (-2, -7, 5, 2, 60, (.5, .65, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = p; l.color = c; o = bpy.data.objects.new('l', l); o.location = (x, y, z); sc.collection.objects.link(o); from_ = o.location.to_track_quat('Z', 'Y'); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = from_
    f = f'/tmp/ui_{name}.png'; r.filepath = f; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True)
    im = Image.open(f).convert('RGBA'); os.makedirs(OUT, exist_ok=True)
    if name in CELLS:
        nx, ny, names = CELLS[name]; cw, ch = im.width // nx, im.height // ny
        for i, n in enumerate(names): x, y = i % nx * cw, i // nx * ch; save(im.crop((x, y, x + cw, y + ch)), n)
    else: save(im, name)

def save(im, n): im.save(os.path.join(OUT, n + '.webp'), quality=84, method=6, alpha_quality=88)


if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[1:] if '=' in a); names = [a for a in sys.argv[1:] if '=' not in a] or list(PIECES)
    for n in names + ['logo'] * (len(names) == len(PIECES)): logo() if n == 'logo' else render(n, int(o.get('spp', 48)))
