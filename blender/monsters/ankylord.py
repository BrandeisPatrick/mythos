"""Ankylord, Siege Tail: Ankylosaurus magniventris. Broader than it is high, a wide head with four horns at its corners, bone buttons in rows over a coat
like a giraffe's, and a tail that is stiff as a pole behind its middle and ends in a club."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#2b1a10', '#46301f', '#694a31', '#a78354')

m = Dino('ankylord', 'Ankylord, Siege Tail', role='medium', attribute='EARTH', level=5, atk=2000, defense=2700, accent='#e0a050', range='melee', reach=3.5,
         lore='Three kings laid siege to the hill before one of them noticed that it was breathing. The beetle in its hammer has seen them all from close by.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .72, 1.04), (0, .10, 1.06), 'root')
m.bone('chest', (0, .10, 1.06), (0, -.70, 1.00), 'hips')
m.bone('neck', (0, -.86, .98), (0, -1.22, 1.00), 'chest')
m.bone('head', (0, -1.28, 1.02), (0, -1.95, .84), 'neck')
m.bone('jaw', (0, -1.42, .86), (0, -1.90, .72), 'head')
TAIL = [(0, 1.15, .96), (0, 1.48, .86), (0, 1.80, .77), (0, 2.12, .71), (0, 2.44, .68), (0, 2.90, .68)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.46, .76, .90), (.64, .48, .60), (.62, .76, .29), (.62, .67, .11), [(.32, .40), (.30, .35), (.225, .26), .190, .175, .145, .130, .125, .120],
           [(.76, .47, 0), (.63, .42, 0), (.49, .47, 0)], .066, .062, k=.14, thigh_top=(.36, .78, 1.04), blunt=True)
fore = Leg(m, 'arm', 'chest', (.46, -.62, .84), (.70, -.42, .54), (.65, -.66, .24), (.65, -.72, .10), [(.26, .31), (.25, .285), (.20, .215), .170, .150, .128, .120, .118, .112],
           [(.77, -.88, 0), (.66, -.94, 0), (.53, -.89, 0)], .060, .058, k=.13, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.38, -.62, .98), blunt=True)
eye = Eye(m, (.218, -1.640, 1.020), (.84, -.52, .10), .060, turn=12)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.35, 1.02), (0, -1.05, .99), (0, -.62, 1.00), (0, .05, 1.06), (0, .66, 1.05), *TAIL],
             [(.27, .19, .20), (.40, .26, .30), (.66, .36, .44), (.90, .43, .52), (.80, .40, .46), (.44, .29, .31), (.27, .21, .21), (.18, .155, .155), (.135, .125, .125), (.115, .11, .11), (.11, .09, .09)], k=.16, bones=None)
shape = Limb(spine.path, spine.rad, k=.16, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.34, 1.02), (0, -1.58, 1.00), (0, -1.80, .945), (0, -1.96, .875), (0, -2.05, .820)], [(.27, .15, .16), (.245, .145, .13), (.175, .125, .095), (.120, .090, .070), (.070, .055, .045)], k=.09, bones=['head'], up=(0, -.25, .97))
brow = Limb([(.120, -1.84, 1.045), (.205, -1.70, 1.085), (.245, -1.56, 1.105), (.24, -1.40, 1.115)], [.036, .048, .055, .05], k=.05, bones=['head'])
CORNER = [((.20, -1.37, 1.075), (.33, -1.31, 1.115), (.46, -1.23, 1.17)), ((.215, -1.47, .905), (.335, -1.41, .850), (.44, -1.34, .775))]
nos = Ell((.092, -1.972, .895), (.036, .048, .030), rot=(24, 0, -22), k=.030, bones=['head'], cut=True)
gape = Limb([(0, -1.48, .868), (0, -1.75, .822), (0, -2.10, .755)], [(.165, .024, .08), (.120, .022, .08), (.070, .018, .08)], k=.022, bones=['head'], cut=True, up=(0, -.2, .98))
FLANK = [(-.62, .66, .185), (-.24, .88, .215), (.16, .985, .225), (.56, .93, .205), (.94, .70, .170)]            # the spikes that make the outline: y, x, length
club = [Ell((.20, 2.92, .68), (.255, .32, .185), rot=(0, 0, -8), k=.09, bones=['tail5']), Ell((0, 3.14, .68), (.18, .20, .155), k=.08, bones=['tail5'])]
stub = Limb([(0, 2.30, .69), (0, 2.62, .68), (0, 2.80, .68)], [(.12, .115), (.13, .12), (.10, .09)], k=.05, bones=['tail5'])
trunk = [shape, upper]
body = Body(shape, upper, *two(*hind.prims, *fore.prims, brow, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.26, 1.0) - p) @ unit(V(0, 1, .1))
parts = skin(body, .072, [(.028, (-.55, -2.3, .6), (.55, -1.0, 1.4), cut), (.038, (0, .30, -.05), (1.1, 1.05, .22)), (.038, (0, -1.1, -.05), (1.1, -.50, .21))], tau=.055,
             rigid=[('head', lambda p: smoothstep(cut(p), -.06, .12)), ('tail5', lambda p: smoothstep(p[:, 1], 2.45, 2.65))])
jaw = Limb([(0, -1.42, .865), (0, -1.65, .800), (0, -1.86, .742), (0, -2.00, .720)], [(.185, .05, .085), (.145, .035, .068), (.095, .028, .050), (.050, .022, .028)], k=.04, bones=['jaw'], up=(0, -.2, .98))
jparts = skin(Body(jaw, Limb([(0, -1.55, .868), (0, -1.94, .768)], [(.095, .03, .025), (.045, .016, .018)], k=.02, bones=['jaw'], cut=True)), .021, tau=.05)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]
CLUB = [V(.20, 2.92, .68), V(0, 3.14, .68)]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .13)
    h.base(line=.62)
    at = smoothstep(cut(t.w.astype(float)), -.05, .08)
    b = 1 - at
    x = np.stack([h.x, t.wy, t.wz], 1)
    # the giraffe's net: chestnut islands in a sand-coloured web
    top = b * (1 - smoothstep(h.a, 86, 106)) * (1 - h.limb) * (t.wy < 2.35)
    mid, e, k = t.cells(.34, 5, [h.s, np.radians(h.a) * h.r * np.sign(t.wx + 1e-9), h.s * 0 + .17], .75)
    w = t.noise(.10, 4, 1, 'w') * .05
    net = 1 - smoothstep(e + w, .075, .13)
    t.shade(.35, smoothstep(e + w, .16, .7) * top, '#4a1c0c').paint(SAND, net * top * .92)
    legnet = h.limb * smoothstep(t.wz, .30, .55) * smoothstep(t.n[:, 0] * np.sign(t.wx), -.1, .4)
    _, e2, _ = t.cells(.24, 8, 'w', .7)
    t.paint(SAND, (1 - smoothstep(e2 + w, .10, .17)) * legnet * .85)
    h.pebbles(.060, b * (1 - smoothstep(h.b, .62, .8)) * .8, .004)
    # bone buttons in rows, each a low keel in a ring of small scales
    h.bosses([(0, .40, .115), (26, .40, .130), (52, .40, .120), (76, .40, .085)], '#cfa468', 2, .034, b * (h.s > .30) * (1 - smoothstep(h.s, 2.9, 3.2)), .8, .06)
    h.belly(.13, 142, b)
    h.light(.12)
    h.rings(spine, .16, .5, UMBER, .74, .92)
    # head: tiled like a pavement
    t.paint(t.ramp(t.wz + (t.wy + 1.6) * .28, [(.82, SAND), (.90, TAWNY), (1.00, CHESTNUT), (1.12, BARK)]), at)
    d, k = t.cells(.085, 3, 'w', .5)[1:]
    q = at * smoothstep(t.n[:, 2], .1, .5)
    t.shade(.6, (1 - smoothstep(d, .03, .16)) * q, '#3a140c').light(.22, smoothstep(d, .3, .7) * q, TAWNY).raise_(.009, smoothstep(d, 0, .5) * q)
    h.pebbles(.045, at * (1 - q) * .8, .003, 3)
    h.mask(eye.at, (.08, -1.975, .895), (.2, -1.16, 1.00), .050)
    k = t.edge(-t.wy + (.86 - t.wz) * .4, 1.955, .008, .012, .08) * at
    t.paint(t.ramp(t.wz, [(.76, '#7a573c'), (.92, HORN)]), k).raise_(.005, k)
    inside = smoothstep(-t.n[:, 2], .15, .35) * (h.x < .15) * (t.wy < -1.47) * at * (t.wz < .905 + (t.wy + 1.5) * .19)
    t.paint(MOUTH, inside)
    hinge_paint(t, x, h, at, eye, (.092, -1.972, .895), (.036, .048, .030))


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 1.6) * .2, [(.73, CREAM), (.82, SAND), (.88, TAWNY)]))
    t.paint(HORN, t.edge(-t.wy, 1.90, .008, .012, .08))
    top = smoothstep(t.n[:, 2], .2, .45) * (np.abs(t.wx) < .105) * (t.wy > -1.93)
    t.paint(MOUTH, top).paint(TONGUE, top * t.soft(.055 - np.abs(t.wx), .006) * (t.wy > -1.82))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
lump = Body(Ell((0, 2.96, .68), (.24, .30, .175), k=.1), *two(*[Ell(q.c, q.r, rot=(0, 0, -8), k=.10) for q in club[:1]]), Ell((0, 3.16, .68), (.19, .21, .155), k=.09)).lay(.045, 12)


def beetle(x, y, s):
    """From above, head towards -y."""
    X, Y = np.abs(x) / s, y / s
    b = np.maximum(1 - np.hypot(X / .27, (Y - .12) / .38), np.maximum(1 - np.hypot(X / .22, (Y + .26) / .13), 1 - np.hypot(X / .13, (Y + .42) / .10))) * .2
    b = np.where((X < .014) & (Y > -.14), -.02, b)
    for y0, y1, x1 in ((-.24, -.46, .46), (.0, .02, .56), (.16, .42, .50)):
        u = np.clip((X - .15) / (x1 - .15), 0, 1)
        b = np.maximum(b, .030 - np.hypot(Y - (y0 + (y1 - y0) * u ** .8), np.maximum(X - x1, 0) + np.maximum(.15 - X, 0)))
    return b * s


def resin(t):
    x, y = t.wx, t.wy - 2.95
    top = np.clip(t.n[:, 2] * np.sign(t.n[:, 2]), 0, 1)
    amber(t, smoothstep(top, .10, .75) * (.86 - .62 * smoothstep(np.hypot(x / .46, y / .42), .45, 1)), x, y, .55, 8, cut_in(beetle(x, y, .46), .026) * smoothstep(top, .45, .6), .7)
    t.paint(UMBER, 1 - smoothstep(t.wy, 2.60, 2.70))


lump.dense = 1.6
m.add(lump.use('gem').surface('smooth').brush(resin), 'tail5')
hind.add()
fore.add()
BONEY = ('#7a5234', '#cda470', '#fff3d6')
for a, b, c in CORNER:
    a, b, c = V(*a), V(*b), V(*c)
    m.add(claw([a - (b - a) * .3, b, c], [(.085, .100), (.062, .070), .006], BONEY, 16, 5), 'head', mirror=True)
for y, x, L in FLANK:                                                    # five flat spikes along each flank make the outline
    p = [V(x - .14, y - .02, 1.03), V(x + L * .5, y + .04, 1.01), V(x + L * 1.25, y + .17, .99)]
    m.add(claw(p, [(.135, .062), (.085, .040), .006], BONEY, 16, 5), 'chest' if y < .1 else 'hips', mirror=True)

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (-2, 0, 0), **{b: (x, 0, z) for b, x, z in zip(tail, (0, 0, 0, 0, 0, 0), (4, 8, 9, 6, 2, 0))}}
for n in range(4):
    dust(m, f'fx_dust{n}', .62, 7)
mo = Motion(m, base, LEGS, [(tail, 4.6, 4.6, .4)])
K0 = lambda: Keys(m, (0, .1, 1.0))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 96
    return {'hips': dict(loc=(.018 * math.sin(w), 0, .010 * math.sin(2 * w)), rot=(0, .8 * math.sin(w), 0)), 'chest': (.7 * math.sin(2 * w - .5), 0, 0), 'neck': (2 * math.sin(2 * w - 1), 0, 6 * math.sin(w - .3)),
            'head': (-2 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 8 * math.sin(w - .5)), 'jaw': (2 + 2 * math.sin(4 * w), 0, 0), **{b: (1.0 * math.sin(2 * w - .3 * i), 0, 7 * math.sin(w - .4 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((26, 0), (30, 1), (31, 1), (36, 0), (72, 0), (76, 1), (77, 1), (82, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 96, K, live=idle, loop=True)

# attack: he turns his back on the enemy, the hind legs stretch, the club goes up as high as a house and falls straight down on him. No sweep: that is the stegosaur's
K, HIT = K0(), 38
A0, A1, A2 = (0, 0, 0), (-88, -.02, -.28), (-177, 0, -.62)
for f, (yw, x, y), z, p_ in ((4, (6, 0, .03), -.03, 0), (10, A1, -.05, 0), (17, A2, -.10, -3), (24, (-178, 0, -.60), .06, 13), (28, (-178, 0, -.58), .12, 19), (32, (-178, 0, -.60), .13, 20), (35, (-178, 0, -.80), .02, 6), (HIT, (-178, 0, -1.05), -.10, -9),
                             (41, (-178, 0, -1.04), -.12, -10), (44, (-178, 0, -1.0), -.10, -5), (48, (-178, 0, -.98), -.11, -3), (54, A2, -.04, 0), (64, A1, -.02, 0), (77, A0, 0, 0)):
    K.body(f, x, y, z, p_, 0, yw)
for a, b, l, p, q in ((3, 9, 'FR', A0, A1), (4, 10, 'L', A0, A1), (6, 12, 'FL', A0, A1), (7, 13, 'R', A0, A1), (10, 16, 'FR', A1, A2), (11, 17, 'L', A1, A2), (13, 19, 'FL', A1, A2), (14, 20, 'R', A1, A2),
                      (51, 58, 'FL', A2, A1), (53, 60, 'R', A2, A1), (56, 63, 'FR', A2, A1), (58, 65, 'L', A2, A1), (64, 71, 'FL', A1, A0), (66, 73, 'R', A1, A0), (69, 76, 'FR', A1, A0), (71, 78, 'L', A1, A0)):
    K.wheel(a, b, l, p, q, .13)
FL_ = lambda f, l, z, p=0: K.turned(f, l, *A2, lift=z, pitch=p)                      # as the club comes down the fore legs leave the ground
for l, d in (('FL', 0), ('FR', 1)):
    FL_(33, l, 0); FL_(HIT + d, l, .20, 14); FL_(HIT + 3 + d, l, .30, 20); FL_(HIT + 7 + d, l, 0); FL_(49, l, 0)
up = lambda q: tuple(q * x for x in (30, 32, 27, 13, 3, 0)); level = tuple(-z for z in (4, 8, 9, 6, 2, 0))
for f, xs in ((7, (-3, -2, 0, 0, 0, 0)), (15, (-4, -3, 0, 2, 0, 0)), (20, up(.35)), (25, up(.92)), (28, up(1.05)), (31, up(1.10)), (33, up(1.0)), (35, up(.62)), (36, up(.40)), (37, up(.17)), (HIT, (-3, -4, -3, 0, 0, 0)), (HIT + 1, (-3, -4, -2, 0, 0, 0)), (HIT + 2, (0, 0, 1, 1, 0, 0)), (HIT + 5, (9, 12, 9, 4, 0, 0)), (HIT + 8, (-1, -1, 0, 0, 0, 0)), (HIT + 11, (2, 2, 1, 0, 0, 0)), (54, (0, 0, 0, 0, 0, 0))):
    K.chain(f, tail, xs, level if 12 < f < 54 else 0)
K.at(6, neck=(0, 0, -16), head=(2, 0, -16)); K.at(17, neck=(2, 0, -14), head=(4, 0, -18)); K.at(29, neck=(-10, 0, -10), head=(-8, 0, -16), jaw=(4, 0, 0)); K.at(HIT, neck=(4, 0, -4), head=(8, 0, -6), jaw=(14, 0, 0)); K.at(HIT + 3, neck=(16, 0, -4), head=(16, 0, -8), jaw=(6, 0, 0)); K.at(HIT + 8, neck=(-4, 0, -10), head=(-2, 0, -14), jaw=(0, 0, 0)); K.at(74, neck=(0, 0, 0), head=(0, 0, 0))
for f, a in ((24, 0), (34, .5), (HIT, 1), (HIT + 3, .8), (52, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 82, K, hit=HIT)
at_ = lambda f: W[f]['tail5'][0] @ (V(0, 3.0, .70) - m.bones['tail5'][0]) + W[f]['tail5'][1]
print('club at the blow', np.round(at_(HIT), 2), 'highest', np.round(max(at_(f)[2] for f in range(20, 36)), 2), 'lowest', np.round(min(at_(f)[2] for f in range(HIT, 50)), 2), 'bounces', np.round(at_(HIT + 5)[2], 2))
P = np.array([at_(f) for f in range(33, HIT + 1)])
m.bone('fx_hit', tuple(P.mean(0)), tuple(P.mean(0) + V(0, 0, .3)), 'root')
m.add(ribbon(P, .30, (1, 0, 0), SAND, CREAM, .55, (.05, 1), 4), 'fx_hit')
G = V(at_(HIT + 1)[0], at_(HIT + 1)[1], .035); m.bone('fx_crack', tuple(G), tuple(G + V(0, 0, .3)), 'root')
for i in range(7):                                                                   # the floor cracks under it
    a = 2 * math.pi * (i + .3 * (i % 2)) / 7; L = 1.05 if i % 2 else .72; d = V(math.cos(a), math.sin(a), 0); s = V(-d[1], d[0], 0); u = np.linspace(0, 1, 6)
    Q = [G + d * L * q + s * .10 * (-1) ** k * (0 < k < 5) for k, q in enumerate(u)]; w = .060 * (1 - u) + .006
    m.add(fxgeo(np.array([q + s * x * v for q, v in zip(Q, w) for x in (-1, 1)]), grid(np.array([q + s * x * v for q, v in zip(Q, w) for x in (-1, 1)]).reshape(6, 2, 3)), '#2a1a10', .85), 'fx_crack')
torn(m, 'fx_torn', .95, 7, at=(0, 0, 0))
mo.fxb += ['fx_hit', 'fx_crack', 'fx_torn']
mo.clip('attack', 82, K, hit=HIT, fx=[dict(bone='fx_hit', start=HIT - 3, peak=HIT, hold=HIT + 1, end=HIT + 6), dict(bone='fx_crack', start=HIT, peak=HIT + 3, hold=62, end=74), dict(bone='fx_torn', start=HIT, peak=HIT + 5, hold=HIT + 6, end=HIT + 16, loc=(G[0], G[1], 0))])

# defend: he lies down like a stone, and nothing soft is left to hit
K = K0()
for f, y, z, p in ((6, .04, .03, -1), (15, .04, -.40, 1), (27, .04, -.41, 1), (31, .16, -.43, 0), (39, .05, -.40, 1), (52, .04, -.40, 1), (63, 0, .02, -1), (70, 0, 0, 0)):
    K.body(f, 0, y, z, p)
for l, d, y in (('FL', 0, -.12), ('FR', 2, -.12), ('L', 1, .10), ('R', 3, .10)):
    K.step(3 + d, 11 + d, l, 0, y, .10, 8, 0, .16); K.plant(53 + d, l, y, 0, .16); K.step(54 + d, 63 + d, l, y, 0, .10, 8, .16)
for f in (15, 52):
    K.at(f, neck=(8, 0, 0), head=(12, 0, 0), jaw=(0, 0, 0)); K.chain(f, tail, (-6, -4, 6, 6, 2, 0), (6, 10, 12, 8, 2, 0))
K.at(31, neck=(10, 0, 0), head=(16, 0, 0)); K.at(39, neck=(8, 0, 0), head=(12, 0, 0)); K.at(66, neck=(0, 0, 0), head=(0, 0, 0)); K.chain(66, tail, 0, 0)
for f, a in ((9, 0), (15, .5), (29, .5), (31, 1), (38, .5), (52, .4), (62, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 74, K, guard=(15, 51))
mo.clip('defend', 74, K, guard=(15, 51), fx=[dict(bone='fx_dust0', start=12, peak=18, hold=19, end=29, loc=(.6, 0, 0)), dict(bone='fx_dust1', start=12, peak=18, hold=19, end=29, loc=(-.6, 0, 0)), dict(bone='fx_dust2', start=30, peak=36, hold=37, end=46, loc=(.6, .3, 0)), dict(bone='fx_dust3', start=30, peak=36, hold=37, end=46, loc=(-.6, .3, 0))])

# summon: the hill opens its eyes, stands up, and lets the club fall once
K, SL, DOWN = K0(), 66, 46
K.body(0, 0, 0, -.42, 0); K.body(12, 0, 0, -.42, 0); K.body(26, 0, 0, .05, -2); K.body(34, 0, 0, -.02, 1); K.body(DOWN, 0, 0, -.03, 1); K.body(58)
for l in ('FL', 'FR', 'L', 'R'):
    K.plant(0, l, 0, 0, .12); K.plant(24, l, 0, 0, .12)
for l, d in (('FL', 0), ('R', 2), ('FR', 4), ('L', 6)):
    K.plant(26 + d, l, 0, 0, .12); K.step(27 + d, 34 + d, l, 0, 0, .10, 8, .12)
K.at(0, neck=(10, 0, 0), head=(14, 0, 0)); K.at(12, neck=(10, 0, 0), head=(14, 0, 0)); K.at(27, neck=(-8, 0, 0), head=(-4, 0, 0), jaw=(4, 0, 0)); K.at(38, neck=(-6, 0, 10), head=(-4, 0, 14), jaw=(10, 0, 0)); K.at(DOWN + 2, neck=(-2, 0, 8), head=(0, 0, 10), jaw=(2, 0, 0)); K.at(60, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (-6, -4, 7, 6, 2, 0), (6, 10, 12, 8, 2, 0)); K.chain(14, tail, (-6, -4, 7, 6, 2, 0), (6, 10, 12, 8, 2, 0)); K.chain(38, tail, (12, 14, 12, 6, 0, 0), 0); K.chain(DOWN, tail, (-9, -9, -6, -1, 0, 0), 0); K.chain(DOWN + 5, tail, (-8, -8, -5, -1, 0, 0), 0); K.chain(60, tail, 0, 0)
for f, a in ((0, 1), (8, 1), (13, 0), (DOWN - 1, 0), (DOWN + 1, .8), (54, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
c = min(((at_(f)[2], f) for f in range(40, 56)))
print('summon: the club falls to', round(float(c[0]), 2), 'at frame', c[1])
p = at_(DOWN)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL, 12), fx=[dict(bone='fx_dust0', start=DOWN - 1, peak=DOWN + 5, hold=DOWN + 6, end=DOWN + 16, loc=(p[0], p[1], 0), scale=1.2)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=39, yaw=52, pitch=10, zoom=1.2)
