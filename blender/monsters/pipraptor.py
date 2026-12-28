"""Pipraptor, Egg Runner: Velociraptor mongoliensis. Turkey-sized and fully feathered: quill knobs on the forearm prove the wing. A long low snout that turns
up a little, a stiff tail with a fan, and one great claw on each foot that never touches the ground."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#7a4708', '#b8741a', '#d69a34', '#ecc67c')

m = Dino('pipraptor', 'Pipraptor, Egg Runner', role='small', attribute='WIND', level=4, atk=1800, defense=900, accent='#e09a35', range='melee', reach=3.3,
         lore='He broke his shell in a hurry and has been running ever since. By night the herd sees only the drops of amber in his tail, already some way ahead.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .16, .92), (0, -.08, .91), 'root')
m.bone('chest', (0, -.08, .91), (0, -.38, .96), 'hips')
m.bone('neck', (0, -.42, 1.00), (0, -.62, 1.28), 'chest')
m.bone('head', (0, -.64, 1.345), (0, -1.10, 1.30), 'neck')
m.bone('jaw', (0, -.70, 1.285), (0, -1.10, 1.235), 'head')
TAIL = [(0, .36, .93), (0, .60, .94), (0, .86, .95), (0, 1.14, .97), (0, 1.42, 1.00), (0, 1.74, 1.05)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.115, -.40, .92), (.215, -.17, .80), (.225, -.46, .74)], 'chest', '.L')
m.bone('hand.L', (.225, -.46, .74), (.205, -.62, .68), 'arm2.L')
leg = Leg(m, 'leg', 'hips', (.125, .16, .88), (.175, -.09, .60), (.17, .20, .31), (.17, .10, .062), [(.125, .185), (.115, .155), (.082, .10), .068, .062, .042, .032, .030, .038],
          [(.235, -.05, 0), (.175, -.10, 0)], .027, .062, k=.08, thigh_top=(.09, .18, .95))
eye = Eye(m, (.069, -.795, 1.365), (.86, -.48, .10), .046, turn=12)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -.66, 1.34), (0, -.58, 1.22), (0, -.44, 1.02), (0, -.18, .92), (0, .10, .91), *TAIL],
             [(.082, .085, .08), (.092, .095, .10), (.128, .12, .155), (.172, .15, .21), (.160, .145, .175), (.125, .13, .125), (.085, .088), (.060, .064), (.044, .046), (.032, .034), .022], k=.06, bones=None)
shape = Limb(spine.path, spine.rad, k=.06, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -.68, 1.355), (0, -.80, 1.352), (0, -.92, 1.322), (0, -1.04, 1.302), (0, -1.13, 1.302), (0, -1.165, 1.297)], [(.084, .078, .062), (.078, .070, .056), (.050, .052, .036), (.036, .036, .028), (.028, .030, .024), (.017, .018, .015)], k=.04, bones=['head'])
cheek = Limb([(.058, -.70, 1.325), (.062, -.80, 1.310), (.040, -.94, 1.293)], [.038, .032, .017], k=.03, bones=['head'])
brow = Limb([(.036, -.93, 1.366), (.066, -.845, 1.402), (.080, -.77, 1.416), (.066, -.68, 1.405)], [.013, .020, .023, .018], k=.02, bones=['head'])
fen = Ell((.056, -.925, 1.322), (.012, .046, .022), rot=(0, 0, 12), k=.02, bones=['head'], cut=True)
nos = Ell((.030, -1.110, 1.313), (.010, .017, .008), rot=(10, 0, -12), k=.008, bones=['head'], cut=True)
gape = Limb([(0, -.72, 1.270), (0, -.90, 1.264), (0, -1.05, 1.258), (0, -1.20, 1.258)], [(.060, .015, .04), (.044, .014, .04), (.034, .014, .04), (.026, .012, .04)], k=.012, bones=['head'], cut=True)
arm = Limb([(.085, -.38, .96), (.165, -.27, .87), (.215, -.17, .80), (.225, -.32, .765), (.225, -.46, .74)], [.075, .058, .044, .040, .028], k=.06, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
FING = [((.250, -.615, .675), .0145), ((.215, -.650, .660), .0150), ((.180, -.600, .672), .0140)]
fingers = [Limb([(.225, -.46, .74), (V(*p) + V(.225, -.46, .74)) / 2 + V(0, -.015, .018), p], [r * 1.35, r, r * .85], k=.018, bones=['hand.L']) for p, r in FING]
sick = Limb([(.150, .085, .060), (.118, .03, .085), (.110, -.030, .115)], [.030, .027, .023], k=.02, bones=['toe.L'])
trunk = [shape, upper]
body = Body(shape, upper, *two(*leg.prims, sick, arm, *fingers, cheek, brow, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -.63, 1.32) - p) @ unit(V(0, 1, -.35))
parts = skin(body, .040, [(.0135, (-.25, -1.4, 1.1), (.25, -.50, 1.6), cut), (.0165, (0, -.25, -.05), (.4, .35, .50)), (.0180, (.12, -.75, .60), (.4, -.06, .88)), (.020, (-.15, .95, .8), (.15, 1.9, 1.2))], tau=.028,
             rigid=[('head', lambda p: smoothstep(cut(p), -.02, .06) * (p[:, 2] > 1.15))])
jaw = Limb([(0, -.69, 1.290), (0, -.82, 1.262), (0, -.96, 1.243), (0, -1.08, 1.238), (0, -1.15, 1.246)], [(.060, .024, .040), (.050, .016, .032), (.034, .013, .023), (.026, .012, .018), (.014, .010, .011)], k=.02, bones=['jaw'], up=(0, .1, 1))
jbody = Body(jaw, Limb([(0, -.78, 1.284), (0, -.95, 1.262), (0, -1.12, 1.258)], [(.034, .014, .012), (.021, .010, .010), (.013, .008, .008)], k=.010, bones=['jaw'], cut=True))
jparts = skin(jbody, .012, tau=.03)
limbs = [arm, leg.thigh, *leg.toes, *fingers]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .07)
    h.base(line=.64)
    at = smoothstep(cut(t.w.astype(float)), -.01, .05) * (t.wz > 1.15)
    b = 1 - at
    bare = np.maximum(smoothstep(t.wz, .37, .31), smoothstep(-t.wy, .43, .47) * (t.wz < .80) * (h.x > .12)) * b       # shins, toes and hands have scales
    down = b * (1 - bare)
    h.plumage(.062, down, .005, 1.8, .50)
    h.stripes(.175, 126, .60, UMBER, 6, .05, .020, down * smoothstep(h.s, .10, .2) * (h.s < 1.75), .30, limbs=smoothstep(t.wz, .62, .72) * (t.wy > -.14))
    h.rings(leg.thigh, .085, .45, UMBER, .28, .60, down)
    h.rings(spine, .13, .5, UMBER, .72, 1.0)
    h.light(.14)
    t.paint(t.ramp(t.wz, [(.0, BARK), (.33, '#a5673a')]), bare)
    f = np.abs(((t.wz + .25 * t.wy * (t.wz < .1)) / .034) % 1 - .5) * 2
    t.shade(.45, smoothstep(f, .72, 1) * bare, '#3a140c').raise_(.002, (1 - f ** 4) * bare)
    x = np.stack([h.x, t.wy, t.wz], 1)
    t.paint(t.ramp(t.wz + (t.wy + .9) * -.10, [(1.265, CREAM), (1.295, SAND), (1.325, TAWNY), (1.37, CHESTNUT), (1.42, BARK)]), at)
    face = at * smoothstep(-t.wy, .80, .90)
    h.pebbles(.024, face * .8, .0012, 3)
    r, rim, k = t.scales(t.wx * .7 + t.wz * np.sign(t.wx) * 1.0, t.wy, .034, 1.7)                                    # short feathers behind the face
    q = at * (1 - smoothstep(-t.wy, .80, .90))
    t.shade(.5, rim * q, '#3a140c').light(.18, smoothstep(r, .6, .95) * q, SAND).raise_(.0025, r * q)
    t.paint(BRICK, smoothstep(t.n[:, 2], .35, .7) * at * smoothstep(-t.wy, .60, .70) * (1 - smoothstep(-t.wy, .95, 1.05)) * t.soft(.045 - h.x, .010) * .95)
    h.mask(eye.at, (.02, -1.115, 1.312), (.1, -.52, 1.25), .034)
    inside = smoothstep(-t.n[:, 2], .15, .35) * (h.x < .052) * (t.wy < -.735) * at * (t.wz < 1.288)
    t.paint(MOUTH, inside).paint(GUM, inside * smoothstep(h.x, .018, .028))
    hinge_paint(t, x, h, at, eye, (.030, -1.110, 1.313), (.010, .017, .008))


def under(t):
    t.paint(t.ramp(t.wz, [(1.21, CREAM), (1.27, SAND)]))
    top = smoothstep(t.n[:, 2], .15, .4) * (t.wy < -.74)
    t.paint(GUM, top).paint(TONGUE, top * t.soft(.024 - np.abs(t.wx) - (-t.wy - .8) * .035, .004))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
leg.add()
for p, r in FING:
    d = unit(V(*p) - V(.225, -.46, .74))
    m.add(claw([V(*p) - d * .01, V(*p) + d * .025, V(*p) + d * .055 + V(0, .012, -.016)], [r * .8, r * .65, r * .08], sides=9, res=3), 'hand.L', mirror=True)
m.add(claw([(.112, -.022, .110), (.110, -.055, .150), (.110, -.110, .155), (.111, -.150, .112), (.112, -.158, .070)], [.021, .023, .019, .011, .0015], (AMBER[1], AMBER[2], AMBER[4]), sides=14, res=5).use('gem'), 'toe.L', mirror=True)
bell = lambda a, b, at, w: (lambda u: a + (b - a) * math.exp(-((u - at) / w) ** 2))
teeth(m, 'head', [(.012, -1.158, 1.284), (.025, -1.12, 1.279), (.033, -1.03, 1.276), (.042, -.92, 1.279), (.050, -.83, 1.283)], 7, bell(.018, .036, .35, .3), .22, True, .25, .05, sides=7)
teeth(m, 'jaw', [(.010, -1.135, 1.254), (.021, -1.08, 1.254), (.029, -.96, 1.260), (.040, -.84, 1.276)], 5, bell(.014, .022, .3, .3), .24, False, .2, .06, sides=7)

# ---------------------------------------------------------------- the wing: eleven feathers from wrist to elbow, and the fan of the tail
W0, W1 = V(.232, -.50, .728), V(.222, -.17, .795)
for i in range(8):
    u = i / 7
    o = W0 + (W1 - W0) * u
    L = .54 - .22 * u ** 1.4
    d = unit(V(.40 - .10 * u, .62 + .42 * u, -.44 - .28 * u))
    g = vane(L, .138, .10, 8, .009).aim(o + V(.004, 0, -.012 - .003 * (i % 2)), d, unit(V(.85, -.1, .45)))
    g.dense = 1.3
    m.add(g.brush(barred(every=.066, drop=False)), 'hand.L' if i < 2 else 'arm2.L', mirror=True)
for i in range(7):
    a = (i - 3) / 3
    g = vane(.48 - .08 * abs(a) ** 1.5, .140, -.05, 8, .009).aim((.020 * a, 1.46 + .02 * abs(a), 1.004 + .004 * (i % 2) + .012 * (1 - abs(a))), (math.sin(rad(40 * a)), math.cos(rad(40 * a)), .16), (0, -.16, 1))
    g.dense = 1.3
    m.add(g.brush(barred(every=.066)), 'tail5')
def quill(t):
    amber(t, smoothstep(t.y, .05, .6) * (1 - .6 * np.abs(t.x) ** 2), t.x * .03, t.z, .16, 6, None, 0)
    t.paint(UMBER, t.soft(.10 - np.abs(t.x), .04) * .8).paint(BRICK, t.edge(t.y, .86, .04))


for i in range(4):                                                       # a short crest that lies on the nape
    u = i / 3
    c, T = spine.pos(np.array([.03 + .16 * u]))[0], unit(spine._lin(spine.d, np.array([.03 + .16 * u])))[0]
    U = unit(V(0, 1, .6))
    g = vane(.23 - .05 * u, .066, .16, 7, .010).aim(c + unit(U - T * (U @ T)) * .075, unit(T * .62 + U * .85), (0, -.4, 1))
    m.add(g.use('gem').brush(quill), 'head' if i < 3 else 'neck')

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {'jaw': (1, 0, 0), **{b: (0, 0, z) for b, z in zip(tail, (2, 4, 5, 5, 4, 3))}}
for n in range(2):
    dust(m, f'fx_dust{n}', .36, 6)
mo = Motion(m, base, LEGS, [(tail, 7.0, 4.5, .5)])
K0 = lambda: Keys(m, (0, .05, .92))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 84
    hop = lambda c, s: math.exp(-((f - c) / s) ** 2)                       # a bird's head: it looks, stops, looks again
    look = 16 * (smoothstep(f, 14, 19) - smoothstep(f, 34, 39)) - 14 * (smoothstep(f, 46, 50) - smoothstep(f, 66, 72))
    return {'hips': dict(loc=(.010 * math.sin(w), 0, .010 * math.sin(2 * w))), 'chest': (2 * math.sin(2 * w - .5), 0, 0), 'neck': (2 * math.sin(2 * w - 1), 0, float(look) * .5),
            'head': (-2 * math.sin(2 * w - 1.2), float(look) * .5, float(look)), 'jaw': (2 * hop(42, 4) * 3, 0, 0), **both('arm1', 3 * math.sin(2 * w - .8), -2 - 2 * math.sin(2 * w)), **both('arm2', -4 * math.sin(2 * w - 1)),
            **{b: (1.4 * math.sin(2 * w - .4 * i), 0, 3.5 * math.sin(w - .3 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((17, 0), (19, 1), (20, 1), (23, 0), (46, 0), (48, 1), (49, 1), (52, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 84, K, live=idle, loop=True)

wing = lambda a, b=0: {**both('arm1', a * .3, -a, -a * .3), **both('arm2', b, 0, -a * .5)}
# attack: two quick strides, a leap with both great claws first; hanging on he rakes them down from top to bottom, and kicks himself back through the air with open wings
K, HIT, BACK = K0(), 32, 52
K.body(9, 0, .16, -.16, -4); K.body(13, 0, .10, -.14, 6); K.body(19, 0, -.60, -.02, 10); K.body(24, 0, -1.00, -.14, 0); K.body(28, 0, -1.20, .44, -32); K.body(HIT, 0, -1.44, .56, -58); K.body(HIT + 1, 0, -1.50, .57, -58)
K.body(HIT + 5, 0, -1.56, .40, -22); K.body(HIT + 7, 0, -1.58, .30, -12); K.body(HIT + 10, 0, -1.52, .40, -34); K.body(HIT + 13, 0, -1.18, .80, -34); K.body(HIT + 16, 0, -.86, .74, -14); K.body(BACK - 1, 0, -.62, .10, 0); K.body(BACK + 2, 0, -.54, -.30, 9); K.body(BACK + 6, 0, -.48, -.04, -3); K.body(BACK + 10, 0, -.36, -.01, 0); K.body(67, 0, -.05, 0, 0); K.body(72)
K.at(9, neck=(-6, 0, 0), head=(6, 0, 0)); K.at(19, neck=(14, 0, 0), head=(-14, 0, 0), jaw=(6, 0, 0)); K.at(28, neck=(10, 0, 0), head=(14, 0, 0), jaw=(26, 0, 0)); K.at(HIT, neck=(26, 0, 0), head=(30, 0, 0), jaw=(30, 0, 0)); K.at(HIT + 7, neck=(16, 0, 0), head=(12, 0, 0), jaw=(8, 0, 0)); K.at(HIT + 13, neck=(6, 0, 0), head=(14, 0, 0), jaw=(26, 0, 0)); K.at(BACK + 2, neck=(10, 0, 0), head=(-12, 0, 0), jaw=(4, 0, 0))
K.at(BACK + 6, neck=(-6, 0, 8), head=(0, 8, 16), jaw=(12, 0, 0)); K.at(BACK + 10, neck=(-4, 0, -6), head=(0, -6, -10), jaw=(2, 0, 0)); K.at(BACK + 15, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.step(12, 18, 'R', 0, -.85, .20, 34); K.step(16, 22, 'L', 0, -1.15, .20, 34); K.step(20, 24, 'R', -.85, -1.20, .12, 24)
for l, d in (('L', 0), ('R', 1)):
    y = -1.15 if l == 'L' else -1.20; e = -.66 if l == 'L' else -.44
    K.plant(24 + d, l, y); K.plant(27 + d, l, y - .35, .45, 0, 0, 20); K.plant(HIT, l, -2.18, 1.0 - .05 * d, 0, -72, -34); K.plant(HIT + 1, l, -2.22, 1.0 - .05 * d, .02, -72, -40)
    K.plant(HIT + 4 + d, l, -2.26, .48, .03, -40, 26); K.plant(HIT + 7 + d, l, -2.04, .10, .04, -14, 34)                         # down they go, claws in
    K.plant(HIT + 10, l, -2.05, .46, .02, -46, -10); K.plant(HIT + 13, l, -1.88, .62, .02, -30, 24); K.plant(HIT + 16, l, -1.12, .56, .02, 4, 24); K.plant(BACK - 1 + d, l, e, 0, .02); K.plant(BACK + 8, l, e, 0, .02)
K.step(BACK + 7, BACK + 13, 'L', -.66, 0, .14, 20, .02); K.step(BACK + 12, BACK + 18, 'R', -.44, 0, .12, 16, .02)
for f, a, b in ((9, -6, 0), (20, 22, 0), (27, 58, 10), (HIT, 80, 18), (HIT + 6, 22, 0), (HIT + 10, 70, 14), (HIT + 13, 40, 0), (HIT + 16, 86, 18), (BACK, 50, 6), (BACK + 3, 64, 10), (BACK + 8, 14, 0), (BACK + 14, 0, 0)):   # a beat of the wings for the claws, two for the way back
    K.put(f, wing(a, b))
K.chain(9, tail, (3, 2, 1, 0, 0, 0)); K.chain(27, tail, (14, 9, 5, 2, 0, 0)); K.chain(HIT, tail, (18, 12, 7, 3, 0, 0)); K.chain(HIT + 6, tail, (-10, -8, -5, -2, 0, 0)); K.chain(HIT + 12, tail, (6, 2, -3, -5, -4, 0)); K.chain(BACK, tail, (14, 10, 6, 2, 0, 0)); K.chain(BACK + 4, tail, (-8, -6, -3, 0, 0, 0)); K.chain(BACK + 13, tail, 0)
W = mo.clip('attack', 72, K, hit=HIT)
tip = np.mean([W[HIT]['toe.' + s][0] @ (V(q * .111, -.15, .11) - m.bones['toe.' + s][0]) + W[HIT]['toe.' + s][1] for s, q in (('L', 1), ('R', -1))], 0)
print('claws at the blow', np.round(tip, 2))
torn(m, 'fx_torn', .6, 6, ahead=.7); mo.fxb.append('fx_torn')
mo.clip('attack', 72, K, hit=HIT, fx=[dict(bone='fx_dust0', start=17, peak=21, hold=22, end=29, loc=foot(W, 'toe.R', 18)), dict(bone='fx_dust1', start=24, peak=29, hold=30, end=38, loc=(0, -1.15, 0)), dict(bone='fx_torn', start=BACK, peak=BACK + 4, hold=BACK + 5, end=BACK + 14, loc=(0, -.55, 0))])

# defend: he crouches, throws both wings round himself and shows only the bars
K = K0()
for f, y, z, p in ((5, .04, .04, -6), (12, .10, -.26, 6), (25, .10, -.27, 6), (28, .26, -.30, 2), (36, .12, -.26, 6), (46, .10, -.26, 6), (55, 0, .02, -4), (62, 0, 0, 0)):
    K.body(f, 0, y, z, p)
shield_ = lambda a: {**both('arm1', -30 * a, -18 * a, -46 * a), **both('arm2', -34 * a, 0, -38 * a), **both('hand', 0, 0, -16 * a)}
K.put(5, wing(46, 0)); K.put(12, shield_(1)); K.put(27, shield_(1)); K.put(29, shield_(1.12)); K.put(36, shield_(1)); K.put(46, shield_(1)); K.put(54, wing(36, 0)); K.put(61, wing(0, 0))
K.at(12, neck=(-14, 0, 0), head=(18, 0, 0), jaw=(8, 0, 0)); K.at(28, neck=(-22, 0, 0), head=(26, 0, 0), jaw=(2, 0, 0)); K.at(37, neck=(-14, 0, 0), head=(18, 0, 0), jaw=(14, 0, 0)); K.at(46, neck=(-14, 0, 0), head=(18, 0, 0), jaw=(8, 0, 0)); K.at(56, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.step(4, 11, 'L', 0, -.16, .10, 16, 0, .06); K.step(5, 12, 'R', 0, .16, .10, 16, 0, .06); K.plant(47, 'L', -.16, 0, .06); K.plant(49, 'R', .16, 0, .06); K.step(48, 55, 'L', -.16, 0, .10, 16, .06); K.step(50, 58, 'R', .16, 0, .10, 16, .06)
K.chain(12, tail, (9, 7, 5, 3, 2, 0)); K.chain(29, tail, (16, 11, 7, 3, 0, 0)); K.chain(46, tail, (9, 7, 5, 3, 2, 0)); K.chain(58, tail, 0)
for f, a in ((8, 0), (12, .3), (27, .3), (28, 1), (34, .3), (46, .3), (54, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 64, K, guard=(12, 46))
mo.clip('defend', 64, K, guard=(12, 46), fx=[dict(bone='fx_dust0', start=10, peak=15, hold=16, end=24, loc=(0, 0, 0)), dict(bone='fx_dust1', start=27, peak=32, hold=33, end=41, loc=(0, .15, 0))])

# summon: he darts in, stops dead, looks one way, darts on, looks the other way, and hops onto his place
K, SL = K0(), 64
for f, y, z, p in ((0, 3.0, -.06, 12), (8, 1.75, -.02, 11), (11, 1.42, -.08, -6), (15, 1.36, -.01, -2), (19, 1.34, -.07, 6), (24, .80, -.03, 11), (27, .58, -.08, -6), (31, .54, -.01, -2), (35, .54, -.20, 6), (39, .32, .40, -12), (42, .10, .42, -6), (46, 0, -.02, 2), (49, 0, -.22, 8), (55, 0, .02, -2), (61, 0, 0, 0)):
    K.body(f, 0, y, z, p)
for f, y0, y1, l in ((0, 2.95, 2.30, 'R'), (3, 2.55, 1.80, 'L'), (6, 2.30, 1.34, 'R'), (9, 1.80, 1.50, 'L'), (18, 1.34, .98, 'R'), (21, 1.50, .66, 'L'), (24, .98, .46, 'R')):
    K.step(f, f + 4, l, y0, y1, .17, 34)
K.plant(0, 'L', 2.55); K.plant(28, 'L', .66)
for l, d, e in (('L', 0, .66), ('R', 1, .46)):
    K.plant(35 + d, l, e); K.plant(39 + d, l, .42 - .1 * d, .34, 0, 30, 20); K.plant(42, l, .10, .40, .02, -6, 20); K.plant(46, l, 0, 0, .02); K.plant(52, l, 0, 0, .02)
stare = lambda f, z, n=0, h=0: K.at(f, neck=(n, 0, z * .5), head=(h, z * .4, z))
for f, z, n, h in ((0, 0, 16, -14), (9, 0, 12, -12), (11, 0, -10, 6), (13, 34, -10, 6), (17, 34, -8, 4), (19, 0, 12, -10), (24, 0, 12, -12), (27, 0, -10, 6), (29, -34, -10, 6), (33, -34, -8, 4), (35, 0, 6, 0), (41, 0, 4, 8), (49, 0, 4, -4), (53, 0, -8, 2)):
    stare(f, z, n, h)
K.at(53, jaw=(18, 0, 0)); K.at(50, jaw=(0, 0, 0)); K.at(58, jaw=(0, 0, 0)); stare(60, 0)
for f, a, b in ((0, 18, 0), (11, 34, 4), (16, 4, 0), (24, 18, 0), (27, 30, 4), (32, 4, 0), (38, 84, 16), (42, 50, 4), (46, 78, 14), (51, 24, 0), (59, 0, 0)):
    K.put(f, wing(a, b))
K.chain(0, tail, (4, 2, 0, 0, 0, 0)); K.chain(11, tail, (-9, -6, -3, 0, 0, 0)); K.chain(15, tail, (10, 8, 5, 2, 0, 0)); K.chain(24, tail, (3, 2, 0, 0, 0, 0)); K.chain(27, tail, (-8, -5, -3, 0, 0, 0)); K.chain(31, tail, (10, 8, 5, 2, 0, 0)); K.chain(41, tail, (-6, -4, 0, 0, 0, 0)); K.chain(49, tail, (12, 8, 4, 0, 0, 0)); K.chain(57, tail, 0)
for f, a in ((14, 0), (15, 1), (16, 0), (30, 0), (31, 1), (32, 0), (47, 0), (49, .7), (53, 0)):
    K.put(f, eye.shut(a))
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL, 12), fx=[dict(bone='fx_dust0', start=9, peak=13, hold=14, end=21, loc=(0, 1.35, 0), scale=.9), dict(bone='fx_dust1', start=25, peak=29, hold=30, end=37, loc=(0, .5, 0), scale=.9), dict(bone='fx_dust0', start=45, peak=50, hold=51, end=60, scale=1.25)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=17, yaw=42, pitch=6, zoom=1.2)
