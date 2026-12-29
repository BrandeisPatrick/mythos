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
base = {'jaw': (-2, 0, 0)}
for n in range(4):
    dust(m, f'fx_dust{n}', .62, 7)
mo = Motion(m, base, LEGS, [(tail, 4.6, 4.6, .4)], damp=.85)
K0 = lambda: Keys(m, (0, .1, 1.0))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


IDLE = dino.stand(mo, m, tail, 144, eye, (.20, .70), sway=.065, tip=1.8, heave=.015, foot=.09, fore=.09, wave=5.0, breath=1.1, look=22, swing=2.4, late=.02)
dino.go(mo, m, (0, .1, 1.0), tail, 17, 1.6, dino.FOUR, duty=.50, lift=.23, heel=30, narrow=.05, base=-.04, bob=.02, sway=.045, tip=1.8, yaw=4, lean=0, answer=2.6, nod=1.2)
dino.go(mo, m, (0, .1, 1.0), tail, 22, 1.9, dino.FOUR, duty=.52, lift=.34, heel=28, narrow=.0, base=-.12, bob=.055, sway=.11, tip=4.5, yaw=9, lean=0, answer=4.2, nod=2, back=True, look=(2, -2), surge=.10, puff=.8)
mo.damp = .55                                                                # these two are as the owner has picked them, springs included
# the ball: chin on the belly, the legs drawn in, the tail wound under him until the club closes the ring
LIMBS = {n + s: r for s in ('.L', '.R') for n, r in (('leg1', (-62, 0, 0)), ('leg2', (118, 0, 0)), ('foot', (-60, 0, 0)), ('toe', (10, 0, 0)), ('arm1', (52, 0, 0)), ('arm2', (-112, 0, 0)), ('hand', (60, 0, 0)), ('fing', (0, 0, 0)))}
CURL = {'chest': (54, 0, 0), 'neck': (58, 0, 0), 'head': (46, 0, 0), 'jaw': (2, 0, 0), **{b: (-a, 0, 0) for b, a in zip(tail, (26, 34, 35, 34, 34, 36))}}


def ball(K, f, q=1., legs=None):
    """How far he is rolled up; legs: how far the legs have left the ground."""
    l = q if legs is None else legs
    K.put(f, {b: tuple(q * x for x in r) for b, r in CURL.items()})
    K.put(f, {b: tuple(l * x for x in r) for b, r in LIMBS.items()})
    return K.put(f, {'foot' + n + '.free': dict(loc=(l, 0, 0)) for n in ('L', 'R', 'FL', 'FR')})


CORE = V(0, .22, .62)                                                       # the middle of the ball, in the place of the standing body


def roll(K, f, y, z, angle):
    """The ball with its middle at y, z, turned forwards."""
    h = m.bones['hips'][0]
    return K.at(f, hips=dict(loc=tuple(rotm(angle, 0, 0) @ (h - CORE) + V(0, y, z) - h), rot=(angle, 0, 0)))


def afloat(K, name, length, frames, hop=lambda f: 0, **k):
    """The ball lies on the ground wherever it has turned to: its height comes from its own shell. hop: how far above it."""
    for _ in range(2):
        W = mo.clip(name, length, K, **k)
        for f in frames:
            low = min(g.v[:, 2].min() for g in mo.bake(W[f])); x = K[f]['hips']; K[f]['hips'] = dict(loc=(x['loc'][0], x['loc'][1], x['loc'][2] - low + hop(f)), rot=x['rot'])
    return mo.clip(name, length, K, **k)


# attack: he tips forward over his own nose, bowls into the enemy as a ball of armour, bounces off and falls open on his feet
K, HIT, G0 = K0(), 38, 13
K.body(4, 0, .10, .04, -6); K.at(4, neck=(-8, 0, 0), head=(-8, 0, 0), jaw=(6, 0, 0)); K.chain(4, tail, (5, 5, 3, 0, 0, 0), 0); ball(K, 6, 0); K.body(6, 0, .10, .02, -2)
share, X = [dino.seen(i / 400, HIT, .88) for i in range(401)], np.linspace(0, 1, 401)                         # he turns as fast as the game carries him over the table
u0 = np.interp(G0, share, X)
for f in range(7, G0):                                                        # over the nose
    q = (f - 6) / (G0 - 6)
    ball(K, f, .62 * q ** 1.2, .5 * smoothstep(q, .45, 1)); roll(K, f, .32 - .02 * q, .7, 40 * q ** 1.5)
for f in range(G0, HIT + 1):
    u = (np.interp(f, share, X) - u0) / (1 - u0)
    ball(K, f, min(1, .62 + (f - G0) * .1), min(1, .5 + (f - G0) * .2)); roll(K, f, .30 - 1.30 * u ** 1.7, .8, 40 + 680 * u ** 1.5 if f < HIT else 0)
OPEN = HIT + 15
for f in range(HIT + 1, OPEN):                                                # thrown back he opens in the air
    q = (f - HIT) / (OPEN - HIT)
    a = 1 - smoothstep(q, .35, 1); ball(K, f, a, 1 - smoothstep(q, .3, .8)); roll(K, f, -1.0 + .52 * q ** .7, .7, -22 * math.sin(math.pi * q))
Y = -.70                                                                       # there he stands
for l in ('FL', 'FR', 'L', 'R'):
    K.plant(6, l); K.plant(7, l, Y); K.plant(50, l, Y)
ball(K, OPEN, 0); K.body(OPEN, 0, Y, .0, 0); K.body(OPEN + 3, 0, Y, -.24, 2); K.body(OPEN + 8, 0, Y, .02, -2); K.body(OPEN + 12, 0, Y, -.02, 0); K.body(73, 0, -.35, -.02, 0); K.body(80, 0, 0, 0, 0)
K.chain(OPEN - 2, tail, (6, 14, 14, 8, 2, 0), 0); K.chain(OPEN + 1, tail, (4, 6, 6, 2, 0, 0), 0); K.chain(OPEN + 4, tail, (-5, -8, -8, -2, 0, 0), 0); K.chain(OPEN + 7, tail, (6, 8, 4, 0, 0, 0), 0); K.chain(OPEN + 11, tail, (-1, -1, 0, 0, 0, 0), 0); K.chain(OPEN + 15, tail, 0, 0)
K.at(OPEN + 3, neck=(10, 0, 0), head=(12, 0, 0), jaw=(8, 0, 0)); K.at(OPEN + 7, neck=(-8, 6, 8), head=(-8, 12, 10), jaw=(6, 0, 0)); K.at(OPEN + 11, neck=(-4, -6, -8), head=(-4, -12, -10)); K.at(OPEN + 15, neck=(0, 2, 2), head=(0, 4, 3), jaw=(0, 0, 0)); K.at(OPEN + 19, neck=(0, 0, 0), head=(0, 0, 0))
for k, (l, y) in enumerate((('FL', Y), ('R', Y), ('FR', Y), ('L', Y))):
    K.step(OPEN + 11 + 3 * k, OPEN + 18 + 3 * k, l, y, 0, .13, 10)
for f, a in ((5, 0), (9, 1), (OPEN - 1, 1), (OPEN + 2, .6), (OPEN + 8, 0)):
    K.put(f, eye.shut(a))
W = afloat(K, 'attack', 82, range(7, OPEN), lambda f: .42 * math.sin(math.pi * np.clip((f - HIT) / (OPEN - HIT), 0, 1)), hit=HIT, loose=lambda f: 0 if 6 < f < OPEN + 14 else 1)
at_ = lambda f: W[f]['tail5'][0] @ (V(0, 3.0, .70) - m.bones['tail5'][0]) + W[f]['tail5'][1]
torn(m, 'fx_torn', .95, 7, at=(0, 0, 0)); torn(m, 'fx_trail', .7, 6, at=(0, 0, 0), ahead=-.9, seed=2)
mo.fxb += ['fx_torn', 'fx_trail']
mo.clip('attack', 82, K, hit=HIT, loose=lambda f: 0 if 6 < f < OPEN + 14 else 1, fx=[dict(bone='fx_dust0', start=11, peak=15, hold=16, end=23, loc=(0, -.4, 0)), dict(bone='fx_trail', start=20, peak=25, hold=30, end=37, loc=lambda f: (0, W[f]['hips'][1][1] + .3, 0)),
        dict(bone='fx_torn', start=HIT, peak=HIT + 5, hold=HIT + 6, end=HIT + 15, loc=(0, -1.6, 0)), dict(bone='fx_dust1', start=OPEN + 1, peak=OPEN + 6, hold=OPEN + 7, end=OPEN + 17, loc=(0, Y, 0), scale=1.3), dict(bone='fx_dust2', start=OPEN + 3, peak=OPEN + 7, hold=OPEN + 8, end=OPEN + 16, loc=(at_(OPEN + 4)[0], at_(OPEN + 4)[1], 0))])

mo.damp = .85
# defend: he bends all four legs and lies down on his belly under his own armour; nothing soft is left to hit, the club stays a hand above the ground, ready
K = K0()
for f, y, z, p in ((6, .04, .02, -1), (15, .04, -.40, 1), (27, .04, -.41, 1), (31, .14, -.43, 0), (39, .05, -.40, 1), (52, .04, -.40, 1), (63, 0, .01, -1), (70, 0, 0, 0)):
    K.body(f, 0, y, z, p)
for l, d, y in (('FL', 0, -.12), ('FR', 2, -.12), ('L', 1, .10), ('R', 3, .10)):
    K.step(3 + d, 11 + d, l, 0, y, .10, 8, 0, .16); K.plant(53 + d, l, y, 0, .16); K.step(54 + d, 63 + d, l, y, 0, .10, 8, .16)
for f in (15, 52):
    K.at(f, neck=(6, 0, 0), head=(8, 0, 0), jaw=(0, 0, 0))
K.at(31, neck=(7, 0, 0), head=(10, 0, 0)); K.at(39, neck=(6, 0, 0), head=(8, 0, 0)); K.at(66, neck=(0, 0, 0), head=(0, 0, 0))
dino.lift_tail(K, tail, {0: 0, 16: (2, 4, 4, 3, 1), 28: (2, 4, 4, 3, 1), 33: (3, 5, 4, 3, 1), 52: (2, 4, 4, 3, 1), 66: 0})
dino.bend_tail(K, tail, {0: 0, 10: 0, 22: 3, 30: 3, 36: 5, 46: 3, 53: 2, 66: 0})
for f, a in ((9, 0), (15, .5), (29, .5), (31, 1), (38, .5), (52, .4), (62, 0)):
    K.put(f, eye.shut(a))
mo.clip('defend', 74, K, guard=(15, 51), fx=[dict(bone='fx_dust0', start=12, peak=18, hold=19, end=29, loc=(.6, 0, 0)), dict(bone='fx_dust1', start=12, peak=18, hold=19, end=29, loc=(-.6, 0, 0)), dict(bone='fx_dust2', start=30, peak=36, hold=37, end=46, loc=(.6, .3, 0)), dict(bone='fx_dust3', start=30, peak=36, hold=37, end=46, loc=(-.6, .3, 0))])

mo.damp = .55
# summon: a boulder comes rolling, rocks once on its back, falls open, and the club lands last
K, SL, STOP, OPEN = K0(), 66, 24, 41
way = lambda f: 3.3 * (1 - f / STOP) ** 1.5 if f < STOP else -.42 * math.sin(math.pi * (f - STOP) / 12) * math.exp(-(f - STOP) / 14)
for f in range(OPEN):
    q = float(np.clip((f - STOP - 5) / (OPEN - STOP - 5), 0, 1)); y = way(f)
    ball(K, f, 1 - smoothstep(q, .1, 1), 1 - smoothstep(q, 0, .75)); roll(K, f, y + .22, .8, -math.degrees(y / .86))
for l in ('FL', 'FR', 'L', 'R'):
    K.plant(0, l); K.plant(OPEN, l)
ball(K, OPEN, 0); K.body(OPEN, 0, 0, .0, 0); K.body(OPEN + 3, 0, 0, -.22, 2); K.body(OPEN + 9, 0, 0, .02, -2); K.body(OPEN + 14, 0, 0, 0, 0)
K.chain(OPEN - 2, tail, (6, 16, 16, 9, 2, 0), 0); K.chain(OPEN + 1, tail, (6, 10, 10, 4, 0, 0), 0); K.chain(OPEN + 4, tail, (-1, -2, -2, 0, 0, 0), 0); K.chain(OPEN + 8, tail, (4, 6, 3, 0, 0, 0), 0); K.chain(OPEN + 14, tail, 0, 0)
K.at(OPEN + 3, neck=(10, 0, 0), head=(12, 0, 0), jaw=(2, 0, 0)); K.at(OPEN + 9, neck=(-8, 0, 0), head=(-8, 0, 0), jaw=(12, 0, 0)); K.at(OPEN + 14, neck=(-4, 0, 4), head=(-4, 0, 6), jaw=(6, 0, 0)); K.at(OPEN + 21, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
for f, a in ((0, 1), (OPEN - 6, 1), (OPEN - 1, 0), (OPEN + 3, .8), (OPEN + 7, 0)):
    K.put(f, eye.shut(a))
go = dict(loose=lambda f: smoothstep(f, OPEN + 4, OPEN + 10), after=settle(m, tail, IDLE[0], SL, 12))
W = afloat(K, 'summon', SL, range(OPEN), lambda f: .16 * math.sin(math.pi * np.clip((f - OPEN + 7) / 7, 0, 1)), **go)
p = at_(OPEN + 4)
mo.clip('summon', SL, K, **go, fx=[dict(bone='fx_trail', start=2, peak=7, hold=16, end=25, loc=lambda f: (0, way(f) + .5, 0)), dict(bone='fx_dust1', start=OPEN + 1, peak=OPEN + 6, hold=OPEN + 7, end=OPEN + 16, scale=1.2), dict(bone='fx_dust0', start=OPEN + 3, peak=OPEN + 8, hold=OPEN + 9, end=OPEN + 18, loc=(p[0], p[1], 0))])

mo.damp = .85
dino.fall(mo, m, (0, .1, 1.0), tail, eye, 46, .44, ('L', 'FR', 'R', 'FL'), roll=4, spread=.18, tail_x=(-4, -5, -1, 4, 5), head=(9, 3), side=-1, dust_=('fx_dust0', 1.6), fore=2)

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=39, yaw=52, pitch=10, zoom=1.2)
