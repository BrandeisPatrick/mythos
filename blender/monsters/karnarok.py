"""Karnarok, Wrath of the First Age: the fusion of the deck. Triceratops and Tyrannosaurus grown into one beast: four pillars for legs, the jaws of the
tyrant under three horns and a low frill, and along the whole back one ridge of amber in which a complete skeleton lies."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#35322f', '#5d5751', '#8b8379', '#b9ad9a')

m = Dino('karnarok', 'Karnarok, Wrath of the First Age', role='fusion', attribute='EARTH', level=7, atk=3200, defense=1800, accent='#ffc23a', range='melee', reach=4.0,
         lore='In the resin of his back lies the first of them all, whole to the last small bone. When the two kings fell into one, it was the only thing they still agreed upon: to carry it.')

O = V(0, .10, -.62)                                       # where the tyrant's head has moved to
o = lambda x, y, z: (x + O[0], y + O[1], z + O[2])

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', (0, .95, 1.62), (0, .20, 1.58), 'root')
m.bone('chest', (0, .20, 1.58), (0, -.70, 1.60), 'hips')
m.bone('neck', (0, -.82, 1.66), (0, -1.28, 2.00), 'chest')
m.bone('head', o(0, -1.45, 2.74), o(0, -2.60, 2.72), 'neck')
m.bone('jaw', o(0, -1.56, 2.60), o(0, -2.70, 2.44), 'head')
TAIL = [(0, 1.38, 1.60), (0, 1.82, 1.52), (0, 2.28, 1.43), (0, 2.76, 1.36), (0, 3.24, 1.34), (0, 3.78, 1.40)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.40, .98, 1.46), (.58, .54, .98), (.57, 1.02, .50), (.57, .84, .14), [(.42, .56), (.39, .50), (.31, .37), .255, .235, .185, .155, .150, .145],
           [(.76, .52, 0), (.57, .42, 0), (.40, .52, 0)], .088, .13, k=.17, thigh_top=(.30, 1.02, 1.70))
fore = Leg(m, 'arm', 'chest', (.46, -.62, 1.36), (.70, -.34, .90), (.66, -.64, .42), (.66, -.76, .13), [(.33, .42), (.32, .38), (.26, .285), .225, .205, .165, .145, .140, .135],
           [(.83, -1.04, 0), (.66, -1.13, 0), (.50, -1.04, 0)], .080, .12, k=.17, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.38, -.64, 1.56))
eye = Eye(m, o(.252, -1.955, 2.950), (.80, -.58, .10), .084, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([o(0, -1.62, 2.82), (0, -1.28, 2.04), (0, -.92, 1.80), (0, -.45, 1.60), (0, .15, 1.56), (0, .88, 1.62), *TAIL],
             [(.34, .34, .33), (.42, .42, .46), (.56, .50, .60), (.70, .54, .70), (.86, .58, .72), (.72, .56, .60), (.50, .48, .48), (.37, .38, .37), (.26, .275, .27), (.17, .18, .18), (.10, .11, .11), .030], k=.2, bones=None)
shape = Limb(spine.path, spine.rad, k=.2, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([o(*p) for p in ((0, -1.52, 2.83), (0, -1.84, 2.85), (0, -2.14, 2.80), (0, -2.44, 2.755), (0, -2.70, 2.71), (0, -2.83, 2.675))],
             [(.31, .29, .24), (.305, .27, .24), (.225, .255, .19), (.190, .235, .155), (.165, .200, .13), (.110, .125, .085)], k=.12, bones=['head'], up=(0, .05, 1))
cheek = Ell(o(.225, -1.66, 2.70), (.125, .24, .22), rot=(-12, 0, 6), k=.14, bones=['head'])
brow = Limb([o(*p) for p in ((.135, -2.30, 3.015), (.205, -2.12, 3.065), (.272, -1.94, 3.075), (.280, -1.74, 3.055), (.215, -1.58, 3.03))], [.030, .058, .075, .070, .05], k=.06, bones=['head'])
boss = Ell(o(.200, -1.80, 3.10), (.125, .15, .10), k=.10, bones=['head'])
nosb = Ell(o(0, -2.48, 2.99), (.080, .13, .06), k=.07, bones=['head'])
fen = Ell(o(.235, -2.27, 2.80), (.045, .13, .095), rot=(6, 0, 10), k=.09, bones=['head'], cut=True)
NOS = o(.135, -2.735, 2.780)
nos = Ell(NOS, (.032, .050, .026), rot=(24, 0, -14), k=.022, bones=['head'], cut=True)
gape = Limb([o(*p) for p in ((0, -1.60, 2.565), (0, -2.05, 2.565), (0, -2.50, 2.555), (0, -2.95, 2.555))], [(.235, .055, .16), (.180, .060, .16), (.120, .055, .16), (.090, .045, .16)], k=.04, bones=['head'], cut=True)
trunk = [shape, upper, cheek]
body = Body(shape, upper, *two(*hind.prims, *fore.prims, cheek, brow, boss, *eye.flesh()), nosb, *two(fen), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(*o(0, -1.42, 2.70)) - p) @ unit(V(0, 1, .25))
parts = skin(body, .090, [(.033, (-.7, -3.1, 1.55), (.7, -.9, 2.8), cut), (.050, (0, .3, -.05), (1.2, 1.35, .50)), (.048, (0, -1.4, -.05), (1.2, -.45, .46))], tau=.075,
             rigid=[('head', lambda p: smoothstep(cut(p), -.10, .26) * smoothstep(p[:, 2], 1.35, 1.80))])
jaw = Limb([o(*p) for p in ((0, -1.50, 2.60), (0, -1.84, 2.49), (0, -2.22, 2.445), (0, -2.56, 2.445), (0, -2.78, 2.480))], [(.24, .14, .18), (.220, .075, .175), (.175, .060, .135), (.150, .055, .115), (.095, .045, .070)], k=.06, bones=['jaw'], up=(0, .1, 1))
jparts = skin(Body(jaw, Limb([o(*p) for p in ((0, -1.80, 2.590), (0, -2.20, 2.530), (0, -2.70, 2.545))], [(.140, .06, .055), (.115, .05, .050), (.080, .05, .035)], k=.035, bones=['jaw'], cut=True)), .030, tau=.05)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .15)
    h.base(line=.60)
    at = smoothstep(cut(t.w.astype(float)), -.10, .12) * (t.wz > 1.58)
    b = 1 - at
    h.pebbles(.074, b * (1 - smoothstep(h.b, .6, .8)) * .9, .004)
    h.stripes(.60, 124, .46, '#1c0c06', 7, .12, .07, b * smoothstep(h.s, .30, .55) * (h.s < 5.0), .26, amount=.95, limbs=smoothstep(t.wz, .95, 1.25))
    h.bosses([(52, .44, .085), (78, .50, .065)], TAWNY, 2, .020, b * (h.s > .5) * (1 - smoothstep(h.s, 4.0, 4.6)), .7)
    h.belly(.16, 140, b)
    h.rings(spine, .26, .5, UMBER, .82, 1.0)
    h.rings(hind.thigh, .22, .44, UMBER, .52, .86)
    h.light(.12)
    x = np.stack([h.x, t.wy, t.wz], 1)
    z = t.wz - O[2]
    y = t.wy - O[1]
    t.paint(t.ramp(z + (y + 2.2) * -.06, [(2.56, SAND), (2.64, TAWNY), (2.78, CHESTNUT), (2.96, BARK)]), at)
    h.pebbles(.050, at * .85, .003, 3)
    h.mask(eye.at, o(.12, -2.72, 2.775), o(.2, -1.40, 2.72), .068)
    red = 1 - smoothstep(brow(x.astype(float))[0], .005, .034)
    t.paint(BRICK, red * at * .92)
    d = t.cells(.075, 7, 'w', .4)[1]
    t.shade(.5, (1 - smoothstep(d, .02, .18)) * red * at, '#4a0f0c').raise_(.007, smoothstep(d, 0, .6) * red * at)
    for p, w in ((o(.205, -1.80, 3.13), .15), (o(0, -2.48, 3.02), .11)):         # a dark collar at the root of each horn
        t.shade(.7, (1 - smoothstep(np.linalg.norm(x - V(*p).astype(np.float32), axis=1), w * .9, w * 1.4)) * at, '#2c0e08')
    lip = np.exp(-((z - 2.605) / .020) ** 2) * at * (y < -1.75) * (h.x > .06)
    u = np.abs((y / .075) % 1 - .5) * 2
    t.light(.35, lip, CREAM).shade(.5, lip * smoothstep(u, .78, 1), '#6a2a1a').raise_(.006, lip * (1 - u ** 4))
    inside = smoothstep(-t.n[:, 2], .10, .30) * (y < -1.62) * ((h.x < .19) | (y < -1.93)) * (z < 2.645) * at * (z > 2.5)
    t.paint(MOUTH, inside).paint(GUM, inside * smoothstep(h.x, .07, .10))
    hinge_paint(t, x, h, at, eye, NOS, (.032, .050, .026))


def under(t):
    z, y = t.wz - O[2], t.wy - O[1]
    t.paint(t.ramp(z, [(2.35, CREAM), (2.47, SAND), (2.56, TAWNY)]))
    top = smoothstep(t.n[:, 2], .10, .35) * (y < -1.62)
    t.paint(GUM, top).paint(MOUTH, top * t.soft(.12 - np.abs(t.wx) - (-y - 1.8) * .055, .008)).paint(TONGUE, top * t.soft(.070 - np.abs(t.wx) - (-y - 1.8) * .030, .008) * (y > -2.62))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
hind.add()
fore.add()
bell = lambda a, b, at, w: (lambda u: a + (b - a) * math.exp(-((u - at) / w) ** 2))
teeth(m, 'head', [o(*p) for p in ((.034, -2.865, 2.625), (.100, -2.800, 2.615), (.148, -2.57, 2.608), (.180, -2.25, 2.608), (.215, -1.95, 2.612))], 10, bell(.055, .140, .40, .28), .22, True, .18, .06)
teeth(m, 'jaw', [o(*p) for p in ((.030, -2.790, 2.515), (.085, -2.725, 2.520), (.128, -2.48, 2.510), (.152, -2.20, 2.508), (.178, -1.95, 2.530))], 9, bell(.045, .092, .30, .28), .24, False, .14, .08)
BONEY = ('#4a3426', '#b08a5c', '#fff3d6')
m.add(claw([o(.195, -1.78, 3.08), o(.255, -1.86, 3.30), o(.345, -2.10, 3.56), o(.400, -2.44, 3.72), o(.415, -2.80, 3.78)], [.120, .108, .080, .044, .006], BONEY, 20, 7), 'head', mirror=True)
m.add(claw([o(0, -2.46, 2.98), o(0, -2.53, 3.15), o(0, -2.62, 3.28), o(0, -2.72, 3.36)], [(.068, .098), (.060, .078), (.035, .043), .005], BONEY, 18, 5), 'head')

# ---------------------------------------------------------------- the frill, low over the nape
FC, FN = V(*o(0, -1.50, 2.96)), unit(V(0, -.52, .85))


def rim(a):
    q = (a + 90) % 360 - 90
    R = .86 - .06 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .30 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260))
    return R * (1 + .085 * (abs(math.sin(math.radians((q + 8) / 196 * 180 * 11))) if -8 < q < 188 else 0) ** .8)


frill = shield(FC, FN, rim, lambda r, a: -.24 * r ** 2 + .12 * r ** 3 + .04 * r ** 2 * math.cos(math.radians(2 * a)), .080, 11, 110)


def frill_paint(t):
    r, a = np.hypot(t.x, t.y), np.degrees(np.arctan2(t.y, t.x))
    q = (a + 90) % 360 - 90
    u = r / (.86 - .06 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .30 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260)))
    pn = np.abs(((q + 5 * np.sin(u * 5 + 1)) / 180 * 9) % 1 - .5) * 2
    lead = smoothstep(pn, .84, .96) * smoothstep(u, .28, .40)
    amber(t, np.sin(np.pi * np.clip((u - .20) / .80, 0, 1)) ** .8 * (1 - .55 * pn ** 3), t.x, t.y, .6, 4, None, .8)
    t.paint(UMBER, lead * .92).raise_(.007, 1 - lead)
    t.paint(BRICK, t.band(u, .895, .060, .006)).paint(UMBER, t.band(u, .945, .036, .006))
    k = (q + 8) / 196 * 11
    on = t.edge(u, .966, .006) * (q > -8) * (q < 188)
    t.paint(CREAM, on).shade(.6, on * (1 - smoothstep(np.minimum(k % 1, 1 - k % 1), .02, .14)), '#5a2414').raise_(.010, on * np.sin(np.pi * (k % 1)))


m.add(frill.use('gem').brush(frill_paint), 'head')

# ---------------------------------------------------------------- the ridge: one body of amber from the shoulders to the tail
top = lambda y: float(np.interp(y, *zip(*sorted((float(p[1]), float(p[2] + r_[1])) for p, r_ in zip(spine.c, spine.r)))))
Y0, Y1, NY, NA = -.74, 2.86, 46, 22
ys = Y0 + (Y1 - Y0) * np.linspace(0, 1, NY)
u_ = (ys - Y0) / (Y1 - Y0)
HI = np.interp(u_, [0, .06, .18, .34, .50, .66, .82, .94, 1], [.02, .22, .50, .70, .68, .50, .30, .14, .02]) * (1 + .045 * np.cos(u_ * 2 * np.pi * 7))
WI = np.interp(u_, [0, .06, .18, .34, .50, .66, .82, .94, 1], [.03, .20, .40, .48, .47, .36, .22, .12, .03])
g_ = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2)
HI, WI = (np.convolve(np.pad(a, 4, 'edge'), g_ / g_.sum(), 'valid') for a in (HI, WI))
ph = np.linspace(0, np.pi, NA)
P, Q = [], []
for y, H, W in zip(ys, HI, WI):
    c, s = np.cos(ph), np.sin(ph)
    px, pz = W * np.sign(c) * np.abs(c) ** 1.12, H * s ** .92                  # a ridge like a roof with a round crest
    drop = .13 + .20 * (np.abs(px) / .5) ** 2                                  # its foot sinks into the hide
    P.append(np.column_stack([px, np.full(NA, y), top(y) - drop + pz]))
    arc_ = np.r_[0, np.cumsum(np.hypot(np.diff(px), np.diff(pz)))]
    Q.append(np.column_stack([np.full(NA, y - Y0), np.minimum(arc_, arc_[-1] - arc_), np.full(NA, arc_[-1] / 2)]))
P = np.array(P)
ridge = outward(Geo(P.reshape(-1, 3), grid(P), sharp=180, mat='gem'))
ridge.p0 = np.array(Q).reshape(-1, 3)
yy = np.linspace(-1.6, 3.7, 90)
_, names, W_ = cling(parts, np.column_stack([yy * 0, yy, [top(q) for q in yy]]))
gs = np.exp(-.5 * ((yy[:, None] - yy[None]) / .22) ** 2)
W_ = gs @ W_ / gs.sum(1, keepdims=True)
for k, n in enumerate(names):                                                  # it never follows head or legs
    if n not in ('neck', 'chest', 'hips', *tail):
        W_[:, k] = 0
W_ /= W_.sum(1, keepdims=True)
ridge.w = ('fixed', names, np.stack([np.interp(ridge.v[:, 1], yy, W_[:, i]) for i in range(len(names))], 1))
ridge.dense = 1.7


def resin(t):
    L, w, half = t.x, t.y, np.maximum(t.z, 1e-3)
    LL = Y1 - Y0
    k = w / half                                                               # 0 at the hide, 1 on the crest
    d = skeleton(L - .56, w - .13 - .05 * np.sin(np.pi * np.clip((L - .5) / 2.8, 0, 1)), 2.78)
    amber(t, smoothstep(w, .10, .42) * (.66 - .30 * smoothstep(k, .80, 1)) * smoothstep(np.minimum(L, LL - L), .05, .45), L, w, .9, 21, None, .8)
    t.shade(.80, np.clip(1 + d / .034, 0, 1) * (d < .002), '#4a1606')               # each bone with a dark line round it, itself pale as old ivory
    t.paint(t.ramp(d, [(0, '#e0bb80'), (.010, '#fbeac4'), (.03, '#fff8e4')]), t.soft(d, .003)).raise_(.007, t.soft(d, .008))
    t.paint(UMBER, 1 - smoothstep(w, .10, .19))
    t.paint(BRICK, t.edge(k, .955, .02) * .85 * (half > .2))


m.add(ridge.surface('smooth').brush(resin))
# healed wounds, as the tyrant wore them
for path in ([(.64, -.62, 2.00), (.74, -.42, 1.82), (.78, -.26, 1.60)], [(.66, -.36, 2.00), (.80, -.16, 1.82), (.84, -.02, 1.60)], [(.68, -.10, 2.00), (.82, .10, 1.84), (.86, .24, 1.64)]):
    p, nrm = body.pull(spline(np.array(path, float), 6), 6)
    k = np.sin(np.pi * np.linspace(.04, .96, len(p))) ** .7 * .026
    for r_, up_, col, mat_ in ((2.0, -.25, UMBER, 'skin'), (1.0, .30, '#ff9d1e', 'glow:#ff9a2a')):
        g = tube(p + nrm * (k * up_)[:, None], [(q * r_, q * .75) for q in k], sides=8, res=1, up=(0, 0, 1), sharp=180)
        g.w = cling(parts, g.v)
        m.add(g.paint(col).use(mat_).surface('smooth'))

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (13, 0, 0), 'neck': (4, 0, 0), 'head': dict(rot=(-4, 0, 0), scale=1.16), **{b: (x, 0, z) for b, x, z in zip(tail, (4, 2, 0, 0, -2, -2), (3, 6, 8, 9, 9, 8))}}
for n in range(4):
    dust(m, f'fx_dust{n}', .85, 8)
sweep(m, 'fx_hit', (0, -3.4, 1.7), .80, 1.30, 30, 150, CREAM, .6, (15, 0, 0))
sweep(m, 'fx_hit', (0, -3.4, 1.7), .80, 1.30, 210, 330, CREAM, .5, (15, 0, 0))
mo = Motion(m, base, LEGS, [(tail, 3.8, 2.3, .6)])
K0 = lambda: Keys(m, (0, .1, 1.5))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 108
    return {'hips': dict(loc=(.024 * math.sin(w), 0, .016 * math.sin(2 * w)), rot=(0, .8 * math.sin(w), 0)), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck': (1.6 * math.sin(2 * w - 1), 0, 4 * math.sin(w - .3)),
            'head': (-1.6 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 6 * math.sin(w - .5)), 'jaw': (2.5 * math.sin(2 * w - .3), 0, 0), **{b: (1.2 * math.sin(2 * w - .5 * i), 0, 5 * math.sin(w - .45 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((36, 0), (40, 1), (42, 1), (47, 0), (84, 0), (88, 1), (89, 1), (94, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 108, K, live=idle, loop=True)

# attack: the charge of the one, horns low, and then the jaws of the other
K, HIT = K0(), 40
K.body(9, 0, .12, .03, -4); K.body(20, 0, .32, -.12, 5); K.body(24, 0, .30, -.12, 5); K.body(29, 0, -.25, .07, -3); K.body(34, 0, -1.10, -.05, 5); K.body(HIT, 0, -1.70, -.06, 3); K.body(46, 0, -1.75, -.02, -3); K.body(53, 0, -1.55, -.02, 0); K.body(63, 0, -.80, -.01, 1); K.body(74, 0, -.08, -.01, 0); K.body(82)
K.at(9, neck=(-8, 0, 0), head=(-6, 0, 0), jaw=(8, 0, 0)); K.at(21, neck=(12, 0, 0), head=(14, 0, 0), jaw=(-13, 0, 0)); K.at(30, neck=(12, 0, 0), head=(12, 0, 0), jaw=(-10, 0, 0)); K.at(35, neck=(0, 0, 0), head=(-14, 6, 0), jaw=(20, 0, 0)); K.at(38, neck=(6, 0, 0), head=(-10, 6, 0), jaw=(18, 0, 0))
K.at(HIT, neck=(12, 0, 0), head=(-2, 6, 0), jaw=(-13, 0, 0)); K.at(44, neck=(6, 0, -5), head=(-6, -10, -8), jaw=(-13, 0, 0)); K.at(49, neck=(-2, 0, 5), head=(-8, 9, 8), jaw=(-12, 0, 0)); K.at(58, neck=(0, 0, 0), head=(0, 0, 0), jaw=(4, 0, 0)); K.at(70, jaw=(0, 0, 0))
K.step(24, 30, 'FR', 0, -1.10, .34, 26); K.step(25, 32, 'FL', 0, -1.25, .34, 26); K.step(32, 38, 'FR', -1.10, -1.90, .28, 26); K.step(33, HIT + 1, 'FL', -1.25, -2.00, .28, 26)
K.step(26, 33, 'L', 0, -1.05, .30, 30); K.step(28, 35, 'R', 0, -.95, .30, 30); K.step(35, 43, 'L', -1.05, -1.70, .22, 24); K.step(36, 44, 'R', -.95, -1.55, .22, 24)
for a, b, l, y0, y1 in ((50, 57, 'FR', -1.90, -1.0), (53, 60, 'L', -1.70, -.85), (56, 63, 'FL', -2.00, -.8), (59, 66, 'R', -1.55, -.4), (63, 70, 'FR', -1.0, 0), (65, 73, 'L', -.85, 0), (68, 76, 'FL', -.8, 0), (71, 79, 'R', -.4, 0)):
    K.step(a, b, l, y0, y1, .16, 12)
K.chain(9, tail, (-4, -3, 0, 2, 3, 3)); K.chain(24, tail, (8, 6, 4, 2, 0, 0)); K.chain(34, tail, (-8, -6, -3, 0, 3, 4)); K.chain(HIT + 3, tail, (9, 7, 4, 2, 0, 0)); K.chain(60, tail, 0)
for f, a in ((12, 0), (20, .3), (36, .3), (HIT, .8), (48, .6), (58, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 84, K, hit=HIT)
tip = W[HIT]['head'][0] @ ((V(*o(0, -2.75, 2.58)) - m.bones['head'][0]) * 1.16) + W[HIT]['head'][1]
print('jaws at the blow', np.round(tip, 2))
mo.clip('attack', 84, K, hit=HIT, fx=[dict(bone='fx_dust0', start=30, peak=36, hold=37, end=46, loc=foot(W, 'fing.L', 32)), dict(bone='fx_dust1', start=34, peak=40, hold=41, end=50, loc=foot(W, 'toe.R', 35)), dict(bone='fx_dust2', start=39, peak=45, hold=46, end=56, loc=foot(W, 'fing.L', 42)),
        dict(bone='fx_hit', start=HIT - 2, peak=HIT + 2, hold=HIT + 4, end=HIT + 11, loc=tuple(tip + V(0, .1, 0) - V(0, -3.4, 1.7)))])

# defend: he turns the ridge to the enemy and goes down behind it
K = K0()
S = (48, 0, .06, .08)
for f, (yw, x, y, _), z, r_ in ((15, S, -.22, 6), (28, S, -.23, 6), (32, (50, 0, .22, 0), -.26, -4), (41, S, -.22, 6), (52, S, -.22, 6), (70, (0, 0, 0, 0), 0, 0)):
    K.body(f, x, y, z, 0, r_, yw)
for a, b, l in ((3, 10, 'FL'), (5, 12, 'R'), (7, 14, 'FR'), (9, 16, 'L')):
    K.wheel(a, b, l, (0, 0, 0, 0), S, .15); K.turned(52 + a - 3, l, *S[:3], wide=S[3]); K.wheel(52 + a - 3, 52 + b, l, S, (0, 0, 0, 0), .15)
for f in (15, 52):
    K.at(f, neck=(8, 0, -20), head=(8, 0, -22), jaw=(6, 0, 0)); K.chain(f, tail, (-3, -2, 0, 0, 0, 0), (-10, -9, -7, -5, -3, 0))
K.at(32, neck=(12, 0, -14), head=(12, 0, -16), jaw=(-10, 0, 0)); K.at(41, neck=(8, 0, -20), head=(8, 0, -22), jaw=(12, 0, 0)); K.at(70, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0)); K.chain(70, tail, 0, 0)
for f, a in ((9, 0), (15, .3), (30, .3), (32, 1), (39, .3), (52, .3), (62, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 74, K, guard=(15, 51))
mo.clip('defend', 74, K, guard=(15, 51), fx=[dict(bone='fx_dust0', start=12, peak=18, hold=19, end=29, loc=foot(W, 'fing.R', 15)), dict(bone='fx_dust1', start=31, peak=37, hold=38, end=48, loc=foot(W, 'toe.L', 33)), dict(bone='fx_dust2', start=31, peak=37, hold=38, end=48, loc=foot(W, 'fing.L', 33))])

# summon: a hill with a light in it; it opens its eyes, stands up, and answers
K, SL = K0(), 66
K.body(0, 0, 0, -.62, 0); K.body(13, 0, 0, -.62, 0); K.body(29, 0, 0, .06, -3); K.body(36, 0, 0, -.05, 1); K.body(44, 0, .05, .06, -7); K.body(53, 0, .04, .04, -6); K.body(62, 0, 0, 0, 0)
for l in ('FL', 'FR', 'L', 'R'):
    K.plant(0, l, 0, 0, .14); K.plant(28, l, 0, 0, .14)
for l, d in (('FL', 0), ('R', 2), ('FR', 4), ('L', 6)):
    K.plant(28 + d, l, 0, 0, .14); K.step(29 + d, 36 + d, l, 0, 0, .12, 8, .14)
K.at(0, neck=(16, 0, 0), head=(8, 0, 0), jaw=(-13, 0, 0)); K.at(13, neck=(16, 0, 0), head=(8, 0, 0), jaw=(-13, 0, 0)); K.at(30, neck=(2, 0, 0), head=(2, 0, 0), jaw=(-8, 0, 0)); K.at(43, neck=(-14, 0, 0), head=(-10, 0, 0), jaw=(20, 0, 0)); K.at(49, neck=(-13, 0, 4), head=(-10, 4, 4), jaw=(23, 0, 0)); K.at(54, neck=(-10, 0, -3), head=(-7, -3, -3), jaw=(16, 0, 0)); K.at(62, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (-7, -5, 4, 6, 3, 2), (6, 9, 11, 10, 6, 0)); K.chain(14, tail, (-7, -5, 4, 6, 3, 2), (6, 9, 11, 10, 6, 0)); K.chain(44, tail, (7, 4, 0, -2, -3, -3), 0); K.chain(60, tail, 0, 0)
for f, a in ((0, 1), (9, 1), (15, 0), (44, .4), (54, .4), (61, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=35, peak=41, hold=42, end=52, loc=foot(W, 'fing.L', 37)), dict(bone='fx_dust1', start=39, peak=45, hold=46, end=56, loc=foot(W, 'toe.L', 42))])

# defeat: the fore legs give way, then the hind ones, and he lies as the skeleton in his back lies
K, DL = K0(), 44
K.body(7, 0, .05, .04, -4); K.body(18, 0, -.06, -.38, 11, 2); K.body(28, 0, -.02, -.66, 3, 5); K.body(34, 0, 0, -.63, 2, 4); K.body(DL, 0, 0, -.68, 1, 5)
for l, y, x_ in (('FL', -.10, .22), ('FR', -.10, .22), ('L', .10, .24), ('R', .10, .24)):
    a = 6 if l[0] == 'F' else 15
    K.plant(a, l); K.plant(a + 5, l, y * .5, .06, x_ * .6, 6); K.plant(a + 10, l, y, 0, x_); K.plant(DL, l, y, 0, x_)
K.at(7, neck=(-10, 0, 0), head=(-10, 0, 0), jaw=(12, 0, 0)); K.at(18, neck=(8, 0, 4), head=(-4, 4, 4), jaw=(8, 0, 0)); K.at(30, neck=(20, 0, 7), head=(-10, 8, 6), jaw=(-8, 0, 0)); K.at(DL, neck=(18, 0, 7), head=(-6, 9, 6), jaw=(-10, 0, 0))
K.chain(12, tail, (8, 6, 3, 0, 0, 0)); K.chain(30, tail, (-10, -8, 0, 6, 6, 4), (4, 5, 6, 6, 5, 3)); K.chain(DL, tail, (-9, -7, 2, 7, 6, 3), (5, 6, 7, 7, 5, 3))
for f, a in ((10, 0), (24, .5), (36, 1), (DL, 1)):
    K.put(f, eye.shut(a))
W = mo.clip('defeat', DL, K)
mo.clip('defeat', DL, K, fx=[dict(bone='fx_dust0', start=16, peak=22, hold=24, end=34, loc=foot(W, 'fing.L', 18)), dict(bone='fx_dust1', start=25, peak=31, hold=33, end=43, loc=foot(W, 'toe.R', 28), scale=1.2)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=48, yaw=58, pitch=12, zoom=1.15)
