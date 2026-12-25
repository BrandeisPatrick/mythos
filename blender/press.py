"""The print of the cards: one blank card, built as a real relief (stock, embossed plates, cut windows, collars), photographed under white light and then inked, kind by kind.
  /opt/blender-venv/bin/python blender/press.py [signs plain effect boss fused spell trap field equip sign way back] [draft=1]
-> assets/cards/<kind>.webp         the frame of a card that is read (800 px wide); the picture and the deck's colour lie beneath and show through
   assets/cards/<kind>_s.webp       the same card for the hand and the table (440 px): fewer and larger parts
   assets/cards/<kind>_m.webp       where the gold is, for those that have some
   assets/cards/<kind>_r.webp       its surface for the light on the table: r, g the slope, b one: metal, a half: foil
   assets/cards/signs.webp          elements, kinds, level stones and stamps, enamel in relief
   assets/cards/back.webp           the back, for both
   viewer/measure.js                where everything stands: the one source for the page (viewer/print.js) and the table (game/cards.js)
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ui as u
import card as c

OUT, TMP, TAU = c.OUT, c.TMP, math.tau
W, H = c.W, c.H
rect, circle, star, turn, move, path = u.rect, u.circle, u.star, u.turn, u.move, u.path


# ------------------------------------------------------------ the small signs, enamel and metal
SIGN = dict(  # in a box of 100
    FIRE='M50 4 C57 26 82 38 82 63 C82 83 67 95 50 95 C33 95 18 83 18 63 C18 48 27 40 32 28 C36 40 41 43 45 42 C53 34 48 20 50 4 Z M50 57 C44 65 37 69 37 77 C37 84 43 88 50 88 C57 88 63 84 63 77 C63 69 56 65 50 57 Z',
    WATER='M50 4 C62 26 82 43 82 64 C82 83 68 96 50 96 C32 96 18 83 18 64 C18 43 38 26 50 4 Z M29 64 C29 77 38 85 50 86 C43 81 39 74 40 63 Z',
    EARTH='M4 86 L37 20 L52 48 L64 30 L96 86 Z M37 40 L29 57 L38 52 L44 60 L47 57 Z',
    DARK='M66 5 C34 7 12 29 12 54 C12 80 34 96 62 93 C42 86 32 72 32 54 C32 34 45 16 66 5 Z M74 34 L79 47 L92 52 L79 57 L74 70 L69 57 L56 52 L69 47 Z',
    THUNDER='M62 2 L20 55 L45 55 L36 98 L80 42 L54 42 Z',
    spell='M50 2 L61 39 L98 50 L61 61 L50 98 L39 61 L2 50 L39 39 Z',
    trap='M8 10 L36 10 L22 40 Z M36 10 L64 10 L50 40 Z M64 10 L92 10 L78 40 Z M8 90 L22 60 L36 90 Z M36 90 L50 60 L64 90 Z M64 90 L78 60 L92 90 Z',
    equip='M50 2 L61 16 L58 62 L42 62 L39 16 Z M22 62 L78 62 L78 72 L22 72 Z M44 72 L56 72 L56 92 L50 98 L44 92 Z',
    way='M50 3 L80 50 L50 97 L20 50 Z M50 22 L32 50 L50 78 L68 50 Z M44 40 L56 40 L56 60 L44 60 Z')
CELL = ['FIRE', 'WATER', 'WIND', 'EARTH', 'LIGHT', 'DARK', 'THUNDER', 'spell', 'trap', 'field', 'equip', 'sign', 'way', 'stone', 'gold', 'mark', 'small', 'medium', 'boss', 'fused']
TINT = dict(FIRE='#b83312', WATER='#155d9f', WIND='#2b7a3c', EARTH='#744518', LIGHT='#c98608', DARK='#5a36a0', THUNDER='#3a4bb8', spell='#1f7d70', trap='#96283f', field='#64752e', equip='#a0602c', sign='#8f6018', way='#23262f')
COLS, ROWS = 5, 4

def signs():
    for i, n in enumerate(CELL):
        x, y = i % COLS - (COLS - 1) / 2, (ROWS - 1) / 2 - i // COLS; k = .0058
        if n in TINT:
            u.dome(.47, .05, f'enamel:{TINT[n]}', x, y); body = 'gold' if n in ('sign', 'way') else 'pearl'
            if n == 'WIND':  # three gusts that curl up
                for dy, L, r, s in ((.1, .3, .085, 1), (-.02, .36, .0, 1), (-.13, .26, .075, -1)):
                    pts = [(x - .29 + q * (L + .1), y + dy) for q in np.linspace(0, 1, 8)]
                    if r: pts += [(pts[-1][0] + r * math.sin(a), y + dy + s * (r - r * math.cos(a))) for a in np.linspace(.2, 4.4, 18)]
                    c.tube(pts, .028, .02, .045, 'pearl')
            elif n == 'LIGHT': u.relief(star(8, .33, .19, x, y), .05, .04, 'pearl', .012); u.dome(.13, .05, 'gold', x, y, .08)
            elif n == 'field':  # the sun behind a hill
                u.relief([p for p in circle(.17, x, y + .02, 48) if p[1] > y - .02], .05, .04, 'pearl', .012); u.relief(rect(.56, .045, .02, x, y - .07), .05, .04, 'pearl', .01); u.relief(rect(.38, .045, .02, x, y - .17), .05, .04, 'pearl', .01)
                for a in (-1, -.5, 0, .5, 1): u.relief(turn(rect(.035, .09, .01, x, y + .27), a, x, y + .02), .05, .04, 'pearl', .008)
            elif n == 'sign': u.hoop(.27, .05, .06, 'gold', x, y, .04); u.relief(star(5, .2, .09, x, y), .05, .04, 'gold', .012)
            else: u.relief([move(q, x, y, 1) for q in path(SIGN[n], k)], .05, .04, body, .012)
        elif n in ('stone', 'gold'):  # the level: plain ones, and from the fifth on golden ones, which cost a tribute each two
            if n == 'stone': u.hoop(.4, .12, .12, 'silver', x, y); u.gem(.36, 'enamel:#5c8dff', x, y, .03, 8, .62); u.dome(.1, .03, 'pearl', x - .13, y + .15, .16)
            else:
                u.hoop(.4, .12, .12, 'gold', x, y); u.gem(.36, 'enamel:#f58a12', x, y, .03, 8, .62); u.dome(.1, .03, 'pearl', x - .13, y + .15, .16)
        elif n == 'mark':
            for a in range(16): c.ray(.16, .46 if a % 4 == 0 else .36 if a % 2 == 0 else .27, .065 if a % 2 == 0 else .045, a * TAU / 16, .08, .0, 'gold', x, y, .25)
            u.hoop(.16, .05, .08, 'gold', x, y); u.dome(.13, .06, 'gold', x, y, .02)
        else:  # the stamp: the rarer, the richer
            if n == 'small': u.dome(.2, .1, 'silver', x, y)
            if n == 'medium': u.relief(turn(rect(.42, .42, .03, x, y), TAU / 8, x, y), .1, 0, 'silver', .04)
            if n == 'boss': u.stargem(.42, 'gold', x, y, 0, .45, .4, 5)
            if n == 'fused': u.stargem(.46, 'gold', x, y, 0, .5, .4, 8); u.dome(.12, .2, 'gem:#ffb53a', x, y, .02)

# ------------------------------------------------------------ the blank card. Every part is one of these; its colour comes later, so one photograph serves every kind
IDS = ['stock', 'field', 'deep', 'paper', 'name', 'metal', 'plate', 'accent', 'hole']  # accent and hole are open: the deck's colour and the picture show through
ROUGH = dict(stock=.6, field=.32, deep=.3, paper=.7, name=.5, plate=.22, accent=.3, hole=.9)
MODE = 'clay'

def matter(name):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = lambda t: nt.nodes.new('ShaderNode' + t); L = nt.links.new; out = N('OutputMaterial'); k = IDS.index(name)
    if MODE[:2] == 'id' or MODE == 'normal':
        e = N('Emission'); L(e.outputs[0], out.inputs[0])
        if MODE == 'normal': g, a = N('NewGeometry'), N('VectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); L(g.outputs['Normal'], a.inputs[0]); L(a.outputs[0], e.inputs[0])
        else: e.inputs[0].default_value = tuple(1. if int(MODE[2]) * 3 + q == k else 0. for q in range(3)) + (1,)
        return m
    b = N('BsdfPrincipled'); L(b.outputs[0], out.inputs[0]); i = b.inputs
    if MODE == 'clay': i['Base Color'].default_value = (.8, .8, .8, 1); i['Roughness'].default_value = 1; i['Specular IOR Level'].default_value = 0
    elif name == 'metal': i['Base Color'].default_value = (.9, .9, .9, 1); i['Metallic'].default_value = 1; i['Roughness'].default_value = .26
    else: i['Base Color'].default_value = (0, 0, 0, 1); i['Roughness'].default_value = ROUGH[name]; i['Specular IOR Level'].default_value = 0 if name == 'hole' else .5
    return m

R = lambda x0, y0, x1, y1, r=.1: rect(x1 - x0, y1 - y0, r, (x0 + x1) / 2, (y0 + y1) / 2)
X = 2.6  # half the width of what is printed
def bow(x0, y0, x1, y1, h, n=48):  # straight sides, a flat bow h high on top
    w = (x1 - x0) / 2; r = (w * w + h * h) / (2 * h); a = math.asin(min(1, w / r)); return [(x0, y0), (x1, y0)] + [((x0 + x1) / 2 + r * math.sin(t), y1 - r + r * math.cos(t)) for t in np.linspace(a, -a, n)]
def spire(x0, y0, x1, y1, h, n=24):  # a pointed arch
    w = (x1 - x0) / 2; r = (w * w + h * h) / (2 * w); a = math.asin(min(1, h / r)); right = [(x1 - r + r * math.cos(t), y1 - h + r * math.sin(t)) for t in np.linspace(0, a, n)]; return [(x0, y0), (x1, y0)] + right + [(x0 + x1 - p, q) for p, q in right[-2::-1]]
def ticket(x0, y0, x1, y1, a, n=9):  # corners bitten out in a quarter circle
    q = lambda cx, cy, t: [(cx + a * math.cos(s), cy + a * math.sin(s)) for s in np.linspace(t + 1, t, n) * TAU / 4]; return q(x1, y1, 2) + q(x0, y1, 3) + q(x0, y0, 0) + q(x1, y0, 1)
def cut(x0, y0, x1, y1, a, b=None):  # corners cut off: a above, b below
    b = a if b is None else b; return [(x0 + b, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - a), (x1 - a, y1), (x0 + a, y1), (x0, y1 - a), (x0, y0 + b)]
def soft(x0, y0, x1, y1, a, b, n=14):  # round corners: a above, b below
    q = lambda cx, cy, r, t: [(cx + r * math.cos(s), cy + r * math.sin(s)) for s in np.linspace(t, t + 1, n) * TAU / 4]; return q(x1 - a, y1 - a, a, 0) + q(x0 + a, y1 - a, a, 1) + q(x0 + b, y0 + b, b, 2) + q(x1 - b, y0 + b, b, 3)

# How the window is cut says the kind, together with the colour of the frame. d: that much larger (for the mouldings round it).
def window(kind, b, d=0.):
    x0, y0, x1, y1 = b[0] - d, b[1] - d, b[2] + d, b[3] + d
    return dict(plain=lambda: bow(x0, y0, x1, y1, .7 + d * .1), effect=lambda: bow(x0, y0, x1, y1, .7 + d * .1), boss=lambda: bow(x0, y0, x1, y1, .7 + d * .1), fused=lambda: bow(x0, y0, x1, y1, .7 + d * .1),
                spell=lambda: soft(x0, y0, x1, y1, 1.1 + d, .16 + d), trap=lambda: cut(x0, y0, x1, y1, .16 + d * .4, .7 + d * .4), field=lambda: soft(x0, y0, x1, y1, .06 + d, .06 + d), equip=lambda: cut(x0, y0, x1, y1, .5 + d * .4, .16 + d * .4),
                sign=lambda: bow(x0, y0, x1, y1, 1.0 + d * .1), way=lambda: spire(x0, y0, x1, y1, 1.9 + d * .2))[kind]()

BEAST = ('plain', 'effect', 'boss', 'fused')
def measure(kind, small):
    """Boxes [left, bottom, right, top] in the units of the card (5.9 x 8.6, the middle is 0, 0); sign: middle and radius; level: how the stones follow the bow of the window."""
    if kind == 'back': return dict(win=[-2.2, -2.2, 2.2, 2.2])
    m, w = kind in BEAST, 2.44 if small else 2.5
    if small:
        b = dict(head=[-W / 2 + .2, 3.1, W / 2 - .2, H / 2 - .2], name=[-1.5, 3.16, X - .04, 4.04], sign=[-2.14, 3.56, .47], win=[-w, -1.2, w, 2.94], band=[-X, -1.88, X, -1.42], text=[-X, -2.82 if m else -3.68, X, -2.0], foot=[-X + .1, -4.03, X - .1, -3.79], crest=[2.1, -1.6, .52])
        if m: b['nums'] = [-X, -3.71, X, -2.93]; b['level'] = [.27, .07]
    else:
        b = dict(head=[-W / 2 + .2, 3.34, W / 2 - .2, H / 2 - .2], name=[-1.62, 3.4, X - .08, 4.04], sign=[-2.2, 3.68, .4], win=[-w, -1.2, w, 2.98 if m else 3.1], band=[-X, -1.8, X, -1.38], text=[-X, -3.06 if m else -3.68, X, -1.91], foot=[-X + .1, -4.02, X - .1, -3.78], crest=[2.12, -1.56, .48])
        if m: b['nums'] = [-X, -3.7, X, -3.14]; b['level'] = [.18, .1]
    if kind == 'field': b['win'][0], b['win'][2] = -W / 2 + .21, W / 2 - .21
    return b
BOW = {**dict.fromkeys(BEAST, .7), 'sign': 1.}

def blank(kind, small):
    b, m, rel = measure(kind, small), kind in BEAST, u.relief; k = 1.45 if small else 1.  # small cards: broader mouldings
    line = lambda a, i, h=.05, z=0., mat='metal', bevel=.012: rel([a, i], h, z, mat, bevel); floor = lambda s, mat, z: rel(s, .02, z - .02, mat, .002); G = lambda q, d, r: R(q[0] - d, q[1] - d, q[2] + d, q[3] + d, r)
    # the stock: a plain border of cut paper; within it the printed field, a hair lower
    rel([R(-W / 2, -H / 2, W / 2, H / 2, .3), R(-W / 2 + .2, -H / 2 + .2, W / 2 - .2, H / 2 - .2, .15)], .14, -.14, 'stock', .028); floor(R(-W / 2 + .1, -H / 2 + .1, W / 2 - .1, H / 2 - .1), 'hole', -.17)
    win = window(kind, b['win']); holes = [win, G(b['text'], 0, .08), G(b['band'], 0, .03)]
    outer = R(-W / 2 + .19, -H / 2 + .19, W / 2 - .19, H / 2 - .19, .16); rel([outer, *holes], .13, -.14, 'field', .02)
    if kind != 'field': line(R(-W / 2 + .27, -H / 2 + .27, W / 2 - .27, H / 2 - .27, .1), R(-W / 2 + .3, -H / 2 + .3, W / 2 - .3, H / 2 - .3, .08), .03, -.01, 'metal' if kind in ('boss', 'fused', 'sign', 'way') else 'field', .006)
    # the window: a moulding, a fine line inside it on the precious ones
    line(window(kind, b['win'], .085 * k), win, .1, -.01, bevel=.03 * k)
    if kind in ('boss', 'fused', 'sign', 'way'): line(window(kind, b['win'], .165 * k), window(kind, b['win'], .13 * k), .06, -.01, bevel=.01)
    # the head with the name, the band of the deck, the text
    x0, y0, x1, y1 = b['head']; rel(R(x0, y0, x1, y1, .15), .09, -.01, 'plate' if kind in ('fused', 'way') else 'field', .035); rel(R(x0 + .07, y0 + .035, x1 - .07, y0 + .035 + .04 * k, .01), .12, 0, 'metal', .012)
    floor(G(b['band'], 0, .03), 'accent', -.045); line(G(b['band'], .03, .05), G(b['band'], 0, .03), .035, -.01, bevel=.008)
    floor(G(b['text'], 0, .08), 'paper', -.05); line(G(b['text'], .04 * k, .11), G(b['text'], 0, .08), .03, -.01, 'deep', .008)
    e = b['text']; f = lambda d, a: ticket(e[0] + d, e[1] + d, e[2] - d, e[3] - d - (.2 * k if kind == 'trap' else 0), a); g, a = (.11, .2) if small else (.08, .15); rel([f(g, a), f(g + .022 * (1.5 if small else 1), a)], .012, -.052, 'deep', .003)  # an engraved line in the paper, its corners bitten out
    for s in (-1, 1): rel(turn(rect(.09 * k, .09 * k, .005, s * (X - g - .01), (e[1] + e[3]) / 2 - (.1 * k if kind == 'trap' else 0)), TAU / 8, s * (X - g - .01), (e[1] + e[3]) / 2 - (.1 * k if kind == 'trap' else 0)), .02, -.055, 'metal', .008)
    x, y, r = b['sign']; u.hoop(r + .035, .13, .18, 'metal', x, y, .05); rel(circle(r + .02, x, y), .11, 0, 'deep', .02)
    if m:
        q = b['nums']; f = lambda d: cut(q[0] - d, q[1] - d, q[2] + d, q[3] + d, .14 * k + d * .4); rel(f(0), .11, 0, 'plate', .045); line(f(.05 * k), f(-.02), .13, 0, bevel=.02)
    # what only one kind has
    free = lambda x, y, d=.05: -W / 2 + .36 < x < W / 2 - .36 and -H / 2 + .36 < y < H / 2 - .36 and not any(p[0] - d - .06 < x < p[2] + d + .06 and p[1] - d - .06 < y < p[3] + d + .06 for p in [b[n] for n in ('head', 'band', 'text', 'nums') if n in b]) and y > b['band'][3] and math.hypot(x - b['sign'][0], y - b['sign'][1]) > b['sign'][2] + .16 + d
    def inside(p, poly): x, y = p; s = False; n = len(poly); [s := s ^ ((poly[i][1] > y) != (poly[i - 1][1] > y) and x < (poly[i - 1][0] - poly[i][0]) * (y - poly[i][1]) / (poly[i - 1][1] - poly[i][1] or 1e-9) + poly[i][0]) for i in range(n)]; return s
    if kind == 'fused':  # the whole frame is stamped with rays
        rim = window(kind, b['win'], .2 * k); cy = (b['win'][1] + b['win'][3]) / 2
        for i in range(88 if not small else 48):
            a = (i + .5) * TAU / (88 if not small else 48); run = []
            for d in np.arange(1.2, 5.2, .04):
                p = (d * math.cos(a), cy + d * math.sin(a))
                if free(*p) and not inside(p, rim): run.append(d)
                elif run: break
            if len(run) > 3: w = .035 * k; rel(turn([(run[0], cy - w * .6), (run[-1], cy - w), (run[-1], cy + w), (run[0], cy + w * .6)], a, 0, cy), .05, -.012, 'metal', .012)
    if kind in ('boss', 'fused'):  # a fan of light in the corners that the bow leaves free
        for s in (-1, 1):
            for i in range(4): a = math.pi / 2 + s * (i - .4) * .42; x, y = s * (X - .08), b['win'][3] - .58; L = (.34, .4, .34, .24)[i]; rel(move(turn([(0, -.03), (L * .6, -.045), (L, 0), (L * .6, .045), (0, .03)], a), x - s * .02, y), .06, -.01, 'metal', .014)
    if kind == 'equip':
        for sx in (-1, 1): u.dome(.09 * k, .07, 'metal', sx * (X - .1), b['win'][3] - .1, 0)
    if kind == 'trap':  # teeth above the text
        q = b['text']; n = 13 if not small else 9; w = (q[2] - q[0]) / n
        for i in range(n): x = q[0] + (i + .5) * w; rel([(x - w * .5, q[3] - .02), (x, q[3] - .2 * k), (x + w * .5, q[3] - .02)], .06, -.06, 'field', .012)
    if kind == 'sign':  # five studs for the seals: the frame of the deck's own card
        for i in range(5): t = (i - 2) * .3; u.dome(.075 * k, .06, 'metal', 2.75 * math.sin(t) * 1.02, b['win'][3] + .16 * k - (1 - math.cos(t)) * 3.3, 0) if not small else None

def reverse():
    """The back: a sun on night-blue enamel, thirteen studs around it, one for each deck."""
    rel = u.relief; line = lambda a, i, h=.05, z=0., mat='metal', bevel=.012: rel([a, i], h, z, mat, bevel)
    rel([R(-W / 2, -H / 2, W / 2, H / 2, .3), R(-W / 2 + .2, -H / 2 + .2, W / 2 - .2, H / 2 - .2, .15)], .14, -.14, 'stock', .028); rel(R(-W / 2 + .19, -H / 2 + .19, W / 2 - .19, H / 2 - .19, .16), .13, -.14, 'field', .02)
    frame = lambda d: cut(-W / 2 + d, -H / 2 + d, W / 2 - d, H / 2 - d, .62 - d * .4); line(frame(.34), frame(.42), .09, -.01, bevel=.025); line(frame(.5), frame(.53), .05, -.01, bevel=.008)
    for x in (-1, 1):
        for y in (-1, 1): u.dome(.07, .07, 'metal', x * (W / 2 - .42), y * (H / 2 - .42), 0)
        for i in range(7): L = 1. - abs(i - 3) * .16; rel(move(turn([(.24, -.02), (L * .62, -.062), (L, 0), (L * .62, .062), (.24, .02)], x * math.pi / 2 + (i - 3) * .36), 0, x * 2.62), .07, -.01, 'metal', .02)  # a fan of light above and below
        u.dome(.12, .1, 'metal', 0, x * 2.62, 0)
    rel(circle(2.22, n=160), .06, -.01, 'plate', .02); u.hoop(2.22, .1, .16, 'metal'); u.hoop(1.98, .03, .06, 'metal', z=.05)
    for i in range(13): a = math.pi / 2 + i * TAU / 13; u.dome(.055, .06, 'metal', 2.1 * math.cos(a), 2.1 * math.sin(a), .05)
    for i in range(16): c.ray(.8, 1.88 if i % 4 == 0 else 1.72 if i % 2 == 0 else 1.36, .3 if i % 2 == 0 else .18, i * TAU / 16, .3 if i % 2 == 0 else .18, .05, 'metal', k=.16)
    u.hoop(.92, .15, .3, 'metal', z=.06); rel(circle(.86, n=96), .14, .06, 'paper', .02)
    for i in range(8): c.ray(.12, .72 if i % 2 == 0 else .46, .13 if i % 2 == 0 else .09, i * TAU / 8 + math.pi / 2, .15, .2, 'metal', k=.32)
    u.dome(.2, .16, 'metal', 0, 0, .22)

def studio(sc, clay):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links.new; bg = nt.nodes['Background']
    def put(kind, turn_, **kw):
        l = bpy.data.lights.new('l', kind); [setattr(l, k, v) for k, v in kw.items()]; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = __import__('mathutils').Vector(turn_).to_track_quat('Z', 'Y'); return o
    if clay:  # one soft lamp from above on the left, and a room full of light
        bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .35; put('SUN', (-1, 1.25, .95), energy=3.2, angle=.22); put('SUN', (1, -.6, 1.2), energy=.5, angle=.6); return
    tc, se, ra, mr = (nt.nodes.new('ShaderNode' + n) for n in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'MapRange')); mr.inputs['From Min'].default_value = -1; L(tc.outputs['Generated'], se.inputs[0]); L(se.outputs['Y'], mr.inputs[0]); L(mr.outputs[0], ra.inputs[0]); e = ra.color_ramp.elements
    for q, (p, v) in zip([e[0], e[1], e.new(.5), e.new(.66)], ((0, .12), (1, 1.2), (.46, .35), (.62, 1.5))): q.position = p; q.color = (v, v, v, 1)
    L(ra.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .7
    for at, size, e in (((-7, 8, 4.2), 2.5, 900), ((6, -4, 5), 4, 120)): put('AREA', at, size=size, energy=e).location = at

def shoot(kind, small, px, spp):
    """The relief under white light, its shine, which part is what, and its slope."""
    global MODE; out = {}
    for MODE in ('clay', 'gloss', 'id0', 'id1', 'id2', 'normal'):
        lit = MODE in ('clay', 'gloss'); bpy.ops.wm.read_factory_settings(use_empty=True); u.material = matter; sc = bpy.context.scene; reverse() if kind == 'back' else blank(kind, small); r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = spp if lit else 8; sc.cycles.use_denoising = lit; sc.cycles.max_bounces = 2 if lit else 0; r.film_transparent = True; r.filter_size = 1.3
        if lit: studio(sc, MODE == 'clay')
        r.resolution_x, r.resolution_y = round(W * px), round(H * px); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = H; o = bpy.data.objects.new('c', cam); o.location.z = 10; sc.collection.objects.link(o); sc.camera = o
        i = r.image_settings; i.file_format = 'OPEN_EXR'; i.color_mode = 'RGBA'; i.color_depth = '16'; f = os.path.join(TMP, f'_{os.getpid()}.exr'); r.filepath = f; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); out[MODE] = a.reshape(im.size[1], im.size[0], 4)[::-1].copy(); os.remove(f)
    out['id'] = np.dstack([out.pop(f'id{k}')[..., :3] for k in range(3)]); out['normal'] = out['normal'][..., :3]; return out


def photograph(make, w, h, px, spp, name):
    c.MODE = 'lit'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; u.material = c.material; make(); r = sc.render; r.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; r.film_transparent = True; r.filter_size = 1.2; r.resolution_x, r.resolution_y = round(w * px), round(h * px); sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h); o = bpy.data.objects.new('c', cam); o.location.z = 10; sc.collection.objects.link(o); sc.camera = o; c.studio(sc)
    f = os.path.join(TMP, name + '.png'); r.filepath = f; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); return Image.open(f).convert('RGBA')



# ------------------------------------------------------------ ink: paper, colour and metal on the photographed relief
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
SILVER, GOLD = '#ccd4e4', '#ecc06a'
INK = dict(  # the printed field and its fine lines, the hollows, the dark plate, the metal, the name
    plain=('#cbc1ac', '#e6dfce', '#8a7f69', '#4a4437', '#dcd9d2', '#2a2620'), effect=('#26335f', '#53659f', '#161e3d', '#151c3a', SILVER, '#ffffff'), boss=('#26335f', '#6474ae', '#161e3d', '#151c3a', GOLD, '#ffdf94'),
    fused=('#d6a544', '#fbe7b0', '#7a5218', '#3f290c', '#f6d486', '#ffe2a0'), spell=('#1b685d', '#46998b', '#0e3f39', '#0e3f39', '#cfe4dc', '#ffffff'), trap=('#7d2037', '#ad5066', '#47101e', '#47101e', '#e6c9cd', '#ffffff'),
    field=('#5c6a2c', '#8f9e55', '#343d15', '#343d15', '#e0dfb8', '#ffffff'), equip=('#8a5a34', '#bb8a60', '#4d2e17', '#4d2e17', '#e8d3bd', '#ffffff'), sign=('#e0d2b0', '#fff8e4', '#a58a55', '#4a3c1f', GOLD, '#4a3408'), way=('#23262f', '#4c515f', '#111319', '#15171d', GOLD, '#ffdf94'),
    back=('#1c2669', '#4253ae', '#10174a', '#27348c', GOLD, '#ffffff'))
def noise(h, w, seed, layers):
    r = np.random.default_rng(seed); s = np.zeros((h, w), np.float32)
    for n, a in layers: s += a * np.asarray(Image.fromarray(r.random((max(2, int(n * 1.46)), n)).astype(np.float32)).resize((w, h), Image.BICUBIC))
    return (s - s.mean()) / s.std()

def ink(o, kind, small):
    I, (field, fine, deep, plate, metal, _) = o['id'], INK[kind]; h, w = I.shape[:2]; clay = o['clay'][..., :3].mean(-1); flat = np.median(clay[I[..., 0] > .98]); shade = np.clip(clay / flat, 0, 1.3); gloss = o['gloss'][..., :3].mean(-1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); x, y = (xx / w - .5) * W, (.5 - yy / h) * H; b = measure(kind, small); cy = b['win'][1] + (b['win'][3] - b['win'][1]) * .5
    n = 76 if small else 132; r = np.hypot(x, y - cy); ray = np.clip(1.5 - np.abs(np.sin(np.arctan2(y - cy, x) * n / 2)) * r / (n / 2) / (.021 if small else .013), 0, 1)  # engraved light, from the middle of the picture outwards
    fibre, cloud = noise(h, w, 1, ((3, .6), (9, .4), (60, .4), (200, .5))), noise(h, w, 2, ((3, 1.), (7, .6))); C = np.zeros((h, w, 3), np.float32); one = np.ones((h, w, 1), np.float32)
    def put(k, col): nonlocal C; C = C + I[..., IDS.index(k)][..., None] * col
    lift = I[..., 0] * np.clip((W / 2 - .05 - np.abs(x)) / .03, 0, 1) * np.clip((H / 2 - .05 - np.abs(y)) / .03, 0, 1) * .85  # no smudge of a shadow on the white border
    if kind in BEAST: lift = np.maximum(lift, I[..., 1] * np.clip((b['nums'][1] - y) / .04, 0, 1) * .5)  # nor on the small print
    shade = shade + lift * np.clip(1 - shade, 0, 1); put('stock', hx('#f4efe4') * (1 + .012 * fibre[..., None])); f = hx(field) * (1 + .035 * cloud[..., None]); put('field', f + (hx(fine) - f) * (ray * (.5 if kind != 'fused' else .35))[..., None]); put('deep', hx(deep) * one); put('plate', hx(plate) * (1 + .03 * cloud[..., None])); put('paper', hx('#f4edde') * (1 + .014 * fibre[..., None]))
    C = C * shade[..., None] ** 1.1
    sheen = .5 + .5 * np.sin((x * .7 + y) * .9 + 1.2); M = hx(metal); C += I[..., 5:6] * (M * (.5 + .34 * sheen[..., None]) + np.clip(gloss - .25, 0, 1.6)[..., None] * M * .55) * np.clip(shade, .45, 1.2)[..., None]
    C += np.clip(gloss * .5, 0, .3)[..., None] * (I[..., 1:3].sum(-1) + I[..., 6])[..., None]
    if kind == 'fused': C += I[..., 1:2] * hx('#fff3cf') * (.26 * sheen ** 3)[..., None]
    solid, open_ = np.clip(I[..., :7].sum(-1), 0, 1), np.clip(I[..., 7:].sum(-1), 0, 1); dark = np.clip(1 - shade / .98, 0, 1) * .8 * open_; a = solid + dark; edge = o['clay'][..., 3].clip(0, 1)
    return np.dstack([np.clip(C / np.maximum(a, 1e-3)[..., None], 0, 1), np.clip(a, 0, 1) * edge])

def press(kind, draft=False):
    for small in (1,) if kind == 'back' else (0, 1):
        o = shoot(kind, small, (78 if draft else 112) if small else (75 if draft else 136), 12 if draft else 28); a = ink(o, kind, small); to = (440, 641) if small else (800, 1166); f = os.path.join(OUT, kind + ('_s' if small and kind != 'back' else '') + '.webp')
        im = Image.fromarray((np.dstack([a[..., :3] * a[..., 3:], a[..., 3:]]) * 255 + .5).astype(np.uint8)).resize(to, Image.LANCZOS); v = np.asarray(im, np.float32) / 255; v = np.dstack([np.clip(v[..., :3] / np.maximum(v[..., 3:], 1e-3), 0, 1), v[..., 3:]])  # smaller without dark seams
        Image.fromarray((v * 255 + .5).astype(np.uint8)).save(f, quality=84, method=6, alpha_quality=88); print(kind, 'small' if small else 'large', os.path.getsize(f) // 1024, 'KB', flush=True)
        if not small and kind in ('boss', 'fused', 'sign', 'way'):  # where the gold is, for the light that runs over it
            m = (np.clip(o['id'][..., 5], 0, 1) * 255 + .5).astype(np.uint8); f = os.path.join(OUT, kind + '_m.webp'); Image.merge('LA', (Image.new('L', m.shape[::-1], 255), Image.fromarray(m))).convert('RGBA').resize((480, 700), Image.LANCZOS).save(f, quality=20, method=6, alpha_quality=70); print('  gold', os.path.getsize(f) // 1024, 'KB', flush=True)
        if small:
            foil = o['id'][..., 8] * (kind in ('boss', 'fused', 'sign', 'way')); r = np.dstack([o['normal'][..., :2], np.clip(o['id'][..., 5] + foil * .5, 0, 1)]); r[o['clay'][..., 3] < .5] = (.5, .5, 0)
            f = os.path.join(OUT, kind + '_r.webp'); Image.fromarray((np.clip(r, 0, 1) * 255 + .5).astype(np.uint8)).resize((256, 373), Image.LANCZOS).save(f, quality=88, method=6); print('  surface', os.path.getsize(f) // 1024, 'KB', flush=True)

def notes():
    """The measures as a module, so that the page and the table read the same ones."""
    q = lambda v: [round(x, 3) for x in v]; M = {k: [{n: q(v) for n, v in measure(k, small).items()} for small in (0, 1)] for k in INK if k != 'back'}
    with open(os.path.join(u.ROOT, 'viewer', 'measure.js'), 'w') as f:
        f.write('// Written by blender/press.py: where everything stands on a card, as [left, bottom, right, top] from its middle; [0] the card that is read, [1] the small one.\n')
        f.write(f"export const W = {W}, H = {H}, BOW = {BOW['boss']}, GRID = [{COLS}, {ROWS}], CELL = {json.dumps(CELL)};\n")
        f.write('export const INK = {' + ', '.join(f"{k}: '{v[5]}'" for k, v in INK.items() if k != 'back') + '}; // the name\nexport const PLATE = {' + ', '.join(f"{k}: '{v[3]}'" for k, v in INK.items() if k != 'back') + '};\n')
        f.write('export const PLACE = {\n' + ''.join(f'  {k}: {json.dumps(v)},\n' for k, v in M.items()) + '};\n')

if __name__ == '__main__':
    o = dict(a.split('=') for a in sys.argv[1:] if '=' in a); names = [a for a in sys.argv[1:] if '=' not in a] or ['signs', *INK]; os.makedirs(TMP, exist_ok=True); notes()
    for n in names:
        if n in INK: press(n, bool(o.get('draft')))
        elif n == 'signs':
            im = photograph(signs, COLS, ROWS, 128 if o.get('draft') else 256, 12 if o.get('draft') else 48, 'signs').resize((COLS * 128, ROWS * 128), Image.LANCZOS); f = os.path.join(OUT, 'signs.webp'); im.save(f, quality=88, method=6, alpha_quality=90); print('signs', os.path.getsize(f) // 1024, 'KB', flush=True)
