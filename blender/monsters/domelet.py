"""Domelet, Gate Breaker: Pachycephalosaurus. A dome of solid bone over a small stubborn face, a broad pelvis, long shins, a stiff tail."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#96703a', '#c09858', '#dcbb82', '#ead4a6')

m = Dino('domelet', 'Domelet, Gate Breaker', role='small', attribute='EARTH', level=4, atk=1700, defense=1400, accent='#ffc04a', range='melee', reach=3.6,
         lore='A sea shell lies in the amber of his brow, and nobody has told him that the sea is gone. He knocks at every gate to ask. Not one of them was ever closed again.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .22, 1.02), (0, -.06, 1.05), 'root')
m.bone('chest', (0, -.06, 1.05), (0, -.36, 1.14), 'hips')
m.bone('neck', (0, -.40, 1.18), (0, -.56, 1.40), 'chest')
m.bone('head', (0, -.58, 1.44), (0, -1.0, 1.40), 'neck')
m.bone('jaw', (0, -.62, 1.355), (0, -.98, 1.27), 'head')
TAIL = [(0, .40, 1.03), (0, .68, 1.03), (0, .98, 1.02), (0, 1.28, 1.02), (0, 1.58, 1.03), (0, 1.92, 1.06)]
tail = m.chain('tail', TAIL, 'hips')
m.chain('arm', [(.20, -.36, 1.00), (.27, -.24, .80), (.23, -.43, .68)], 'chest', '.L')
m.bone('hand.L', (.23, -.43, .68), (.215, -.52, .62), 'arm2.L')

leg = Leg(m, 'leg', 'hips', (.17, .22, .98), (.255, -.05, .66), (.25, .26, .34), (.25, .10, .075), [(.17, .21), (.15, .19), (.115, .13), .098, .095, .072, .050, .046, .055],
          [(.335, -.11, 0), (.245, -.17, 0), (.155, -.10, 0)], .042, .085, thigh_top=(.13, .24, 1.06))
eye = Eye(m, (.118, -.800, 1.452), (.86, -.50, .10), .058, turn=10)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -.60, 1.46), (0, -.52, 1.36), (0, -.42, 1.19), (0, -.20, 1.07), (0, .02, 1.02), (0, .24, 1.03), *TAIL[1:]],
             [(.125, .125), (.145, .155, .16), (.195, .195, .22), (.260, .225, .27), (.270, .215, .265), (.235, .20, .20), (.150, .145), (.105, .11), (.072, .078), (.044, .048), .010], k=.06, bones=None)
shape = Limb(spine.path[1:], spine.rad[1:], k=.10, bones=['neck', 'chest', 'hips', *tail[1:]])
arm = Limb([(.15, -.36, 1.06), (.22, -.31, .92), (.27, -.24, .80), (.25, -.34, .73), (.23, -.43, .685)], [.085, .066, .048, .042, .032], k=.07, bones=['arm1.L', 'arm2.L'], up=(0, -1, 0))
hand = Ell((.225, -.465, .660), (.034, .046, .030), k=.03, bones=['hand.L'])
FING = [((.255, -.545, .625), .018), ((.222, -.560, .612), .019), ((.190, -.535, .618), .017)]
fingers = [Limb([(.225, -.465, .660), (V(*p) + V(.225, -.465, .660)) / 2 + V(0, -.01, .012), p], [r * 1.1, r, r * .85], k=.02, bones=['hand.L']) for p, r in FING]
skull = Ell((0, -.70, 1.46), (.155, .22, .125), k=.07, bones=['head'])
dome = Ell((0, -.735, 1.545), (.160, .208, .150), rot=(-12, 0, 0), k=.045, bones=['head'])
snout = Limb([(0, -.78, 1.42), (0, -.93, 1.385), (0, -1.045, 1.335), (0, -1.075, 1.30)], [(.125, .085, .07), (.082, .068, .05), (.050, .045, .035), (.026, .02, .03)], k=.06, bones=['head'], up=(0, -.3, .95))
cheek = Limb([(.105, -.62, 1.40), (.115, -.75, 1.375), (.075, -.90, 1.345)], [.052, .045, .03], k=.05, bones=['head'])
brow = Limb([(.085, -.895, 1.475), (.166, -.80, 1.515), (.180, -.68, 1.520), (.12, -.55, 1.50)], [.026, .036, .038, .035], k=.03, bones=['head'])
KN = [(.095, -.500, 1.500, .036), (.150, -.560, 1.492, .036), (.182, -.640, 1.490, .032), (.030, -.475, 1.500, .036), (.062, -.955, 1.465, .020), (.040, -1.005, 1.430, .017)]
knobs = [Ell(p[:3], p[3], k=.026, bones=['head']) for p in KN]
nos = Ell((.050, -1.020, 1.372), (.016, .024, .012), rot=(20, 0, -20), k=.012, bones=['head'], cut=True)
gape = Limb([(0, -.60, 1.325), (0, -.85, 1.318), (0, -1.10, 1.272)], [(.075, .03, .05), (.062, .026, .05), (.035, .015, .05)], k=.015, bones=['head'], cut=True)
trunk = [shape, skull, dome, snout]
body = Body(shape, skull, snout, dome, *two(arm, hand, *fingers, *leg.prims, cheek, brow, *knobs, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
at_head = lambda p: smoothstep((V(0, -.60, 1.42) - p) @ unit(V(0, 1, -.25)), -.03, .08)
parts = skin(body, .046, [(.0165, (-.4, -1.3, 1.1), (.4, -.50, 1.95), lambda p: (V(0, -.52, 1.42) - p) @ unit(V(0, 1, -.35))),
                          (.023, (0, -.35, -.05), (.6, .4, .49)), (.021, (.15, -.7, .51), (.45, -.08, .92))], tau=.03, rigid=[('head', at_head)])

jaw = Limb([(0, -.60, 1.345), (0, -.78, 1.315), (0, -.93, 1.285), (0, -1.035, 1.262)], [(.095, .035, .055), (.085, .024, .046), (.055, .020, .036), (.022, .018, .02)], k=.03, bones=['jaw'], up=(0, .15, 1))
jbody = Body(jaw, Ell((0, -.66, 1.31), (.10, .10, .04), k=.04, bones=['jaw']), Limb([(0, -.70, 1.355), (0, -.95, 1.312)], [(.055, .022, .02), (.035, .014, .02)], k=.02, bones=['jaw'], cut=True))
jparts = skin(jbody, .014, tau=.03)
limbs = [arm, leg.thigh, *leg.toes]


def beak(t, y, z=9):
    return t.edge(-t.wy + (t.wz - 1.33) * .3, y, .006, .008, .05) * (t.wz < 1.445)


def hide(t):
    h = Hide(t, spine, trunk, limbs)
    h.base(line=.60)
    at = smoothstep(-t.wy, .50, .62) * (t.wz > 1.2)
    b = 1 - at
    h.pebbles(.036, b * (1 - smoothstep(h.b, .55, .75)) * .8, .002)
    h.dapples(.21, .056, '#6e4220', 5, 6, 66, b * (h.s > .45), vary=.55)
    h.bosses([(0, .125, .030), (17, .125, .024)], TAWNY, 2, .010, b * (h.s > .3) * (h.s < 2.3))
    h.belly(.085, 142, b)
    h.rings(leg.thigh, .10, .42, UMBER, .52, .98)
    h.rings(spine, .13, .5, UMBER, .72, 1.0)
    h.light(.14)
    # the head: quiet, with the mask, a horny beak and the painted dome
    c = t.ramp(t.wz, [(1.28, SAND), (1.34, TAWNY), (1.44, CHESTNUT), (1.55, BARK)])
    t.paint(c, at * (1 - h.limb))
    h.pebbles(.030, at * .7, .0015, 3)
    h.mask(eye.at, (.05, -1.02, 1.375), (.1, -.42, 1.36), .040)
    r = (t.w - V(0, -.735, 1.555).astype(np.float32)) @ np.array(dome.M, np.float32) / V(.165, .215, .165).astype(np.float32)
    rr = np.linalg.norm(r, axis=1)
    up = np.degrees(np.arccos(np.clip(r[:, 2] / np.maximum(rr, 1e-6), -1, 1))) / 78
    on = (1 - smoothstep(rr, 1.10, 1.22)) * (t.wz > 1.46)
    t.paint(UMBER, (1 - smoothstep(up, 1.0, 1.25)) * on * .9)
    for p in KN:
        for sg in (1, -1):
            d = np.linalg.norm(t.w - V(p[0] * sg, p[1], p[2]).astype(np.float32), axis=1) / p[3]
            t.shade(.5, np.exp(-((d - 1.35) / .25) ** 2), '#3a140c').paint(t.ramp(d, [(.5, SAND), (1.1, '#a5673a')]), 1 - smoothstep(d, 1.1, 1.3))
    k = beak(t, .985)
    t.paint(t.ramp(-t.wy, [(.98, '#6b4a34'), (1.08, HORN)]), k).raise_(.004, k)
    inside = (t.wz < 1.350) * (h.x < .075) * (t.n[:, 2] < -.3) * (t.wy < -.64) * (t.wz > 1.295) * (h.limb < .5) * at
    t.paint(MOUTH, inside)
    nn = np.linalg.norm((t.w * [np.sign(t.wx), 1, 1][0] if False else np.stack([h.x, t.wy, t.wz], 1)) - V(.050, -1.020, 1.372).astype(np.float32), axis=1)
    t.shade(.85, 1 - smoothstep(nn, .012, .024), '#160806')
    e = np.linalg.norm(np.stack([h.x, t.wy, t.wz], 1) - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, .95, 1.18)) * at)


def under(t):
    t.paint(t.ramp(t.wz, [(1.24, CREAM), (1.31, SAND)]))
    k = beak(t, .965)
    t.paint(HORN, k)
    top = smoothstep(t.n[:, 2], .1, .4) * (np.abs(t.wx) < .068)
    t.paint(MOUTH, top)
    t.paint(TONGUE, top * t.soft(.030 - np.abs(t.wx), .006) * (t.wy > -.93))


m.hide(parts, hide)
m.hide(jparts, under)
R3 = V(.176, .226, .178)
g = ball(1, 40, 24, sharp=180)
g.p0 = g.v * R3
g.v = (g.v * R3) @ np.array(dome.M).T + V(0, -.735, 1.558)
g.dense = 2.0


def resin(t):
    """The dome: polished amber, and in it, seen from above, an old coiled shell."""
    up = np.degrees(np.arccos(np.clip(t.z / R3[2], -1, 1)))
    r = np.radians(up) * .19
    k = r / np.maximum(np.hypot(t.x, t.y), 1e-5)
    x, y = t.x * k, t.y * k                                                # rolled out flat from the crown
    amber(t, 1 - smoothstep(up, 50, 112), x, y, .34, 3, cut_in(ammonite(x, y + .015, .155), .012), .7)
    t.paint(UMBER, t.band(up, 97, 6, 2)).paint(CREAM, t.band(up, 103, 6, 2)).paint(UMBER, t.edge(up, 106, 2))


m.add(g.paint('#ffffff').use('gem').surface('smooth').brush(resin), 'head')
eye.add()
leg.add()
for p, r in FING:
    d = unit(V(*p) - V(.225, -.465, .66))
    m.add(claw([V(*p) - d * .01, V(*p) + d * .02, V(*p) + d * .045 + V(0, .008, -.008)], [r * .75, r * .6, r * .1], sides=9, res=3), 'hand.L', mirror=True)
teeth(m, 'head', [(.052, -.97, 1.325), (.080, -.86, 1.345), (.085, -.72, 1.352)], 7, lambda u: .018, .32, True)

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR']
base = {}
torn(m, 'fx_torn', .55, 5, ahead=-.9); torn(m, 'fx_torn2', .5, 5, ahead=.6, seed=3)
dust(m, 'fx_dust', .55, 7)
dust(m, 'fx_dust2', .45, 6)
sweep(m, 'fx_hit', (0, -1.35, 1.0), .34, .62, 20, 160, CREAM, .7, (62, 0, 0))
mo = Motion(m, base, LEGS, [(tail, 5.0, 3.0, .6)], damp=.85)
K0 = lambda: Keys(m, (0, .1, 1.0))


IDLE = dino.stand(mo, m, tail, 132, eye, (.22, .68), sway=.05, tip=3.0, heave=.013, foot=.10, wave=4.5, ribs=.035, breath=1.5, look=24, swing=2.2, arms=True)
dino.go(mo, m, (0, .1, 1.0), tail, 16, 2.0, dino.BIPED, duty=.40, lift=.24, heel=42, narrow=.08, base=-.05, bob=.035, run=True, sway=.018, tip=2.4, yaw=8, lean=6, tail_x=-1, answer=2.6, nod=2.4, arms=8)
mo.damp = .55                                                                # these two are as the owner has picked them, springs included
# attack: three quick steps, the feet braced, and he knocks at the gate like a hammer: tock, tock, TOCK
K, HIT = K0(), 33
K.body(8, 0, .16, -.05, -4); K.body(14, 0, .20, -.14, 5); K.body(19, 0, -.10, -.06, 8); K.body(24, 0, -.70, -.05, 4); K.body(28, 0, -1.22, -.03, -10); K.body(30, 0, -1.36, -.02, -11)
K.at(8, neck=(-6, 0, 0), head=(-6, 0, 0), jaw=(8, 0, 0)); K.at(15, neck=(12, 0, 0), head=(14, 0, 0), jaw=(0, 0, 0)); K.at(23, neck=(-4, 0, 0), head=(0, 0, 0)); K.at(28, neck=(-30, 0, 0), head=(-20, 0, 0), chest=(-8, 0, 0)); K.at(30, neck=(-33, 0, 0), head=(-20, 0, 0), chest=(-9, 0, 0))
BLOWS = ((HIT, -1.85, 9, 1.0), (HIT + 6, -2.05, 9, 1.0), (HIT + 13, -2.60, 13, 1.15))                # frame, where the hips are, how far he bows, how hard
for f, y, p, q in BLOWS:
    K.body(f, 0, y, -.12 * q, p); K.at(f, neck=(23 * q, 0, 0), head=(33 * q, 0, 0), chest=(10 * q, 0, 0), jaw=(0, 0, 0))
    K.body(f + 1, 0, y - .02, -.13 * q, p); K.at(f + 1, neck=(21 * q, 0, 0), head=(30 * q, 0, 0), chest=(10 * q, 0, 0))
    K.chain(f + 1, tail, tuple(q * x for x in (-12, -8, -5, -2, 0, 0)))
for f, y, q in ((HIT + 3, -1.78, .55), (HIT + 9, -1.98, 1.15), (HIT + 10, -2.02, 1.2)):              # drawn back again, the last time as far as he can
    K.body(f, 0, y, -.02, -10 * q); K.at(f, neck=(-28 * q, 0, 0), head=(-18 * q, 0, 0), chest=(-9 * q, 0, 0), jaw=(8 * q, 0, 0)); K.chain(f, tail, tuple(q * x for x in (9, 7, 4, 2, 0, 0)))
K.body(HIT + 18, 0, -2.46, -.03, -5); K.body(HIT + 23, 0, -2.30, -.06, 1); K.body(HIT + 30, 0, -1.25, -.03, 2); K.body(66, 0, -.30, -.02, 0); K.body(73, 0, 0, 0, 0)
K.at(HIT + 18, neck=(-10, 0, 0), head=(-8, 0, 0), chest=(-3, 0, 0), jaw=(10, 0, 0)); K.at(HIT + 21, neck=(-4, 5, 6), head=(-2, 15, 11), chest=(0, 0, 0)); K.at(HIT + 24, neck=(0, -4, -6), head=(0, -13, -10), jaw=(8, 0, 0)); K.at(HIT + 27, neck=(0, 2, 3), head=(0, 8, 6), jaw=(0, 0, 0)); K.at(HIT + 34, neck=(0, 0, 0), head=(0, 0, 0))
K.step(12, 18, 'R', 0, -.75, .22, 34); K.step(17, 24, 'L', 0, -1.55, .24, 34); K.step(23, 29, 'R', -.75, -1.05, .16, 24, 0, .06)       # one foot before, one behind
K.step(HIT + 7, HIT + 12, 'L', -1.55, -2.55, .18, 20, 0, .05); K.step(HIT + 9, HIT + 15, 'R', -1.05, -1.85, .16, 20, .06, .06); K.step(HIT + 22, HIT + 28, 'L', -2.55, -1.05, .16, 14, .05, 0); K.step(HIT + 25, HIT + 32, 'R', -1.85, -.45, .14, 14, .06, 0); K.step(HIT + 28, HIT + 35, 'L', -1.05, 0, .14, 12); K.step(HIT + 32, HIT + 39, 'R', -.45, 0, .10, 10)
for f, x in ((9, 14), (17, 30), (29, -12), (HIT, 34), (HIT + 3, 0), (HIT + 6, 32), (HIT + 10, -14), (HIT + 13, 40), (HIT + 21, 6), (HIT + 32, 0)):
    K.put(f, both('arm1', x)); K.put(f, both('arm2', -x * .8))
K.chain(16, tail, (5, 4, 3, 1, 0, 0)); K.chain(29, tail, (8, 6, 4, 2, 0, 0)); K.chain(HIT + 23, tail, (2, 2, 0, 0, 0, 0)); K.chain(HIT + 32, tail, 0)
for f, a in ((10, 0), (16, .35), (30, .3), (32, 1), (35, 1), (37, .4), (39, 1), (40, 1), (43, .3), (45, 1), (50, 1), (56, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 74, K, hit=HIT)
crown = lambda f: W[f]['head'][0] @ (V(0, -.80, 1.70) - m.bones['head'][0]) + W[f]['head'][1]
print('dome at the blows', [np.round(crown(f), 2) for f, *_ in BLOWS])
knock = lambda f, k: dict(bone='fx_hit', start=f - 1, peak=f + 1, hold=f + 2, end=f + 6, loc=tuple(crown(f) - V(0, -1.35, 1.0)), scale=k)
mo.clip('attack', 74, K, hit=HIT, fx=[dict(bone='fx_torn', start=17, peak=21, hold=22, end=29, loc=(-.25, -.65, 0)), dict(bone='fx_torn2', start=HIT + 12, peak=HIT + 16, hold=HIT + 17, end=HIT + 26, loc=(0, -2.5, 0)), *[knock(f, k) for (f, *_), k in zip(BLOWS, (1.0, 1.0, 1.45))]])

mo.damp = .85
# defend: he plants one foot before and one behind, lowers the dome to the blow and takes it with the whole line of his back; the tail stays level
K = K0()
for f, y, z, p in ((6, .05, .02, -3), (13, .02, -.20, 9), (26, .02, -.21, 9), (30, .16, -.25, 10), (38, .04, -.20, 9), (48, .02, -.20, 9), (57, 0, .01, -1), (64, 0, 0, 0)):
    K.body(f, 0, y, z, p)
K.at(6, neck=(-6, 0, 0), head=(-4, 0, 0)); K.at(13, neck=(22, 0, 0), head=(33, 0, 0), chest=(5, 0, 0)); K.at(27, neck=(22, 0, 0), head=(33, 0, 0)); K.at(30, neck=(14, 0, 0), head=(28, 0, 0), jaw=(4, 0, 0)); K.at(38, neck=(23, 0, 0), head=(34, 0, 0), jaw=(0, 0, 0)); K.at(48, neck=(22, 0, 0), head=(33, 0, 0), chest=(5, 0, 0)); K.at(58, neck=(-2, 0, 0), head=(-4, 0, 0), jaw=(8, 0, 0), chest=(0, 0, 0))
K.step(5, 12, 'L', 0, -.24, .12, 10, 0, .08); K.step(6, 13, 'R', 0, .22, .10, 10, 0, .08); K.plant(49, 'L', -.24, 0, .08); K.plant(49, 'R', .22, 0, .08); K.step(50, 58, 'L', -.24, 0, .10, 10, .08); K.step(53, 61, 'R', .22, 0, .10, 10, .08)
dino.lift_tail(K, tail, {0: 0, 7: (3, 2, 1, 0, 0, 0), 14: (-4, -3, -1, 0, 0, 0), 27: (-4, -3, -1, 0, 0, 0), 32: (2, 2, 1, 0, 0, 0), 40: (-4, -3, -1, 0, 0, 0), 48: (-4, -3, -1, 0, 0, 0), 60: 0})
for f, a in ((7, 0), (13, .5), (28, .5), (30, 1), (36, .5), (48, .5), (56, 0)):
    K.put(f, eye.shut(a))
mo.clip('defend', 66, K, guard=(13, 48), fx=[dict(bone='fx_dust', start=11, peak=16, hold=17, end=25), dict(bone='fx_dust2', start=28, peak=33, hold=34, end=42, loc=(0, .1, 0))])

mo.damp = .55
# summon: somebody knocks from below: once, twice, then the dome breaks out of the ground, the whole of him after it, and he shakes his head clear
K, SL, LAND = K0(), 68, 36
for f, z, p in ((0, -1.86, -8), (8, -1.52, -8), (11, -1.66, -8), (13, -1.68, -8), (16, -1.34, -8), (19, -1.52, -8), (21, -1.56, -8), (25, -.70, -14), (29, .34, -14), (32, .36, -8), (LAND, -.04, 2), (LAND + 3, -.28, 10), (LAND + 8, -.02, 0), (LAND + 14, .03, -5), (LAND + 24, 0, 0)):
    K.body(f, 0, 0, z, p)
for l, d in (('L', 0), ('R', 1)):
    for f, z in ((0, -1.86), (8, -1.52), (11, -1.66), (13, -1.68), (16, -1.34), (19, -1.52), (21, -1.56)):
        K.plant(f, l, 0, z)
    K.plant(25, l, .06, -.86, 0, 24, 20); K.plant(29, l, .10 - .22 * d, .20, .02, 26, 26); K.plant(32, l, .04 - .14 * d, .26, .05, 8, 16); K.plant(LAND, l, .06 - .12 * d, 0, .06); K.plant(LAND + 14 + 4 * d, l, .06 - .12 * d, 0, .06); K.step(LAND + 14 + 4 * d, LAND + 20 + 4 * d, l, .06 - .12 * d, 0, .07, 10, .06)
for f, n, h in ((0, 10, 14), (8, 4, 6), (12, 12, 16), (16, 4, 6), (20, 12, 16), (25, -2, 8), (30, 4, 8), (LAND + 3, 20, 26), (LAND + 7, 8, 8)):
    K.at(f, neck=(n, 0, 0), head=(h, 0, 0))
for f, r in ((LAND + 9, 15), (LAND + 12, -16), (LAND + 15, 11), (LAND + 18, -5)):
    K.put(f, {'neck': (0, r * .5, r * .5), 'head': (-2, r, r * .6)})
K.at(LAND + 21, neck=(-7, 0, 0), head=(-8, 0, 0), jaw=(16, 0, 0)); K.at(LAND + 29, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0)); K.at(LAND + 10, jaw=(0, 0, 0))
for f, x in ((0, 0), (21, 0), (29, -34), (LAND + 3, 24), (LAND + 14, 0)):
    K.put(f, both('arm1', x)); K.put(f, both('arm2', -x * .7))
K.chain(0, tail, (-10, -10, -8, -6, -4, -2)); K.chain(22, tail, (-12, -12, -10, -8, -5, -3)); K.chain(31, tail, (-6, -4, -2, 0, 0, 0)); K.chain(LAND + 3, tail, (14, 10, 6, 3, 0, 0)); K.chain(LAND + 12, tail, (-3, -2, 0, 0, 0, 0)); K.chain(LAND + 20, tail, 0)
for f, a in ((0, 1), (26, 1), (31, 0), (LAND + 2, .8), (LAND + 16, 1), (LAND + 20, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
top = lambda f: (0, float(crown(f)[1]), 0)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust2', start=6, peak=9, hold=10, end=15, loc=top(8), scale=.8), dict(bone='fx_dust2', start=15, peak=18, hold=19, end=24, loc=top(16), scale=1.1), dict(bone='fx_torn2', start=22, peak=27, hold=29, end=38, loc=(0, -.3, 0), scale=1.6), dict(bone='fx_dust', start=LAND, peak=LAND + 5, hold=LAND + 6, end=LAND + 16, scale=1.2)])

mo.damp = .85
dino.fall(mo, m, (0, .1, 1.0), tail, eye, 42, .66, ('L', 'R'), roll=9, spread=.12, tail_x=(-9, -8, -4, 1, 4, 5), head=(14, 6), side=-1, dust_=('fx_dust', 1.1), more=both('arm1', 0, -38, 0))

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=42, yaw=42, pitch=10, zoom=1.2)
