"""Stegorin, Ridge Warden: Stegosaurus stenops. A low narrow head, short fore legs, a back that arches highest over the hips, seventeen plates in two
rows that never stand in pairs, and four spikes at the end of the tail."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#171d22', '#2c363c', '#505d5f', '#96957f')

m = Dino('stegorin', 'Stegorin, Ridge Warden', role='small', attribute='EARTH', level=3, atk=1200, defense=2000, accent='#e0801e', range='melee', reach=3.0,
         lore='His plates are older than the ridge: in each of them a fern still stands as on the morning when the resin closed over it. Armies have read them from below, and gone home by the longer road.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .46, 1.04), (0, .05, .95), 'root')
m.bone('chest', (0, .05, .95), (0, -.42, .76), 'hips')
m.bone('neck', (0, -.52, .74), (0, -.92, .80), 'chest')
m.bone('head', (0, -.96, .83), (0, -1.45, .70), 'neck')
m.bone('jaw', (0, -1.05, .775), (0, -1.42, .665), 'head')
TAIL = [(0, .80, .98), (0, 1.12, .88), (0, 1.44, .81), (0, 1.76, .78), (0, 2.08, .80), (0, 2.42, .86)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.20, .46, .94), (.285, .20, .62), (.28, .47, .29), (.28, .38, .09), [(.20, .29), (.185, .25), (.145, .175), .120, .115, .088, .076, .080, .088],
           [(.365, .24, 0), (.285, .21, 0), (.205, .24, 0)], .044, .045, k=.10, thigh_top=(.15, .48, 1.05), blunt=True)
fore = Leg(m, 'arm', 'chest', (.19, -.36, .64), (.305, -.24, .42), (.285, -.38, .19), (.285, -.42, .08), [(.135, .18), (.13, .155), (.105, .115), .092, .085, .073, .068, .072, .078],
           [(.36, -.53, 0), (.29, -.56, 0), (.215, -.53, 0)], .040, .040, k=.09, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.15, -.36, .74), blunt=True)
eye = Eye(m, (.074, -1.155, .848), (.90, -.36, .16), .045, turn=10)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.02, .83), (0, -.80, .77), (0, -.45, .73), (0, .02, .88), (0, .44, 1.00), *TAIL],
             [(.090, .085, .085), (.125, .125, .135), (.225, .205, .27), (.315, .27, .37), (.275, .24, .29), (.185, .19, .20), (.130, .14, .14), (.095, .10), (.068, .07), (.048, .05), .012], k=.1, bones=None)
shape = Limb(spine.path, spine.rad, k=.1, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.00, .835), (0, -1.15, .825), (0, -1.30, .780), (0, -1.42, .735), (0, -1.48, .705)], [(.092, .085, .075), (.086, .080, .062), (.060, .060, .045), (.042, .045, .034), (.024, .028, .022)], k=.05, bones=['head'], up=(0, -.25, .97))
cheek = Limb([(.055, -1.02, .80), (.062, -1.14, .785), (.045, -1.28, .755)], [.045, .036, .022], k=.04, bones=['head'])
brow = Limb([(.052, -1.24, .868), (.078, -1.165, .896), (.074, -1.07, .892)], [.017, .024, .018], k=.022, bones=['head'])
nos = Ell((.034, -1.425, .752), (.012, .020, .010), rot=(25, 0, -15), k=.010, bones=['head'], cut=True)
gape = Limb([(0, -1.10, .752), (0, -1.30, .718), (0, -1.52, .672)], [(.055, .012, .035), (.045, .012, .035), (.03, .008, .03)], k=.012, bones=['head'], cut=True, up=(0, -.25, .97))
trunk = [shape, upper]
body = Body(shape, upper, *two(*hind.prims, *fore.prims, cheek, brow, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -.90, .80) - p) @ unit(V(0, 1, .1))
parts = skin(body, .054, [(.0165, (-.3, -1.7, .5), (.3, -.70, 1.1), cut), (.028, (0, .0, -.05), (.6, .62, .40)), (.028, (0, -.7, -.05), (.6, -.12, .34))], tau=.035,
             rigid=[('head', lambda p: smoothstep(cut(p), -.03, .10))])
jaw = Limb([(0, -1.04, .768), (0, -1.18, .738), (0, -1.32, .702), (0, -1.45, .668)], [(.066, .024, .042), (.056, .018, .032), (.038, .015, .024), (.018, .012, .013)], k=.02, bones=['jaw'], up=(0, -.2, 1))
jparts = skin(Body(jaw, Limb([(0, -1.10, .775), (0, -1.40, .694)], [(.036, .014, .012), (.016, .008, .01)], k=.012, bones=['jaw'], cut=True)), .0135, tau=.03)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]


def hide(t):
    h = Hide(t, spine, trunk, limbs, .08)
    h.base(line=.62)
    at = smoothstep(cut(t.w.astype(float)), -.03, .06)
    b = 1 - at
    h.pebbles(.042, b * (1 - smoothstep(h.b, .6, .8)) * .9, .0025)
    h.bosses([(38, .19, .038), (62, .16, .032), (84, .19, .026)], TAWNY, 3, .010, b * (h.s > .25) * (1 - smoothstep(h.s, 2.3, 2.6)), .6)
    h.belly(.09, 140, b)
    # throat: a fine paving of ossicles, as the fossil shows it
    d, k = t.cells(.034, 9, 'w', .4)[1:]
    thr = smoothstep(h.a, 105, 130) * (h.s < .62) * (1 - h.limb)
    t.shade(.35, (1 - smoothstep(d, .02, .22)) * thr, '#6a2a18').raise_(.003, smoothstep(d, 0, .6) * thr)
    h.rings(spine, .15, .5, UMBER, .72, 1.0)
    h.rings(hind.thigh, .11, .42, UMBER, .50, .94)
    h.light(.14)
    x = np.stack([h.x, t.wy, t.wz], 1)
    t.paint(t.ramp(t.wz + (t.wy + 1.2) * .28, [(.74, SAND), (.79, TAWNY), (.85, CHESTNUT), (.91, BARK)]), at)
    h.pebbles(.026, at * .7, .0015, 3)
    h.mask(eye.at, (.03, -1.425, .755), (.1, -.74, .80), .034)
    k = t.edge(-t.wy + (.75 - t.wz) * .3, 1.395, .005, .008, .05) * at
    t.paint(t.ramp(-t.wy, [(1.38, '#7a573c'), (1.48, HORN)]), k).raise_(.003, k)
    inside = smoothstep(-t.n[:, 2], .15, .35) * (h.x < .05) * (t.wy < -1.09) * at * (t.wz < .768 + (t.wy + 1.1) * .23)
    t.paint(MOUTH, inside)
    hinge_paint(t, x, h, at, eye, (.034, -1.425, .752), (.012, .020, .010))


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 1.2) * .25, [(.69, CREAM), (.75, SAND)]))
    t.paint(HORN, t.edge(-t.wy, 1.375, .005, .008, .05))
    top = smoothstep(t.n[:, 2], .2, .45) * (np.abs(t.wx) < .042) * (t.wy > -1.40)
    t.paint(MOUTH, top).paint(TONGUE, top * t.soft(.020 - np.abs(t.wx), .004) * (t.wy > -1.33))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
hind.add()
fore.add()

# ---------------------------------------------------------------- seventeen plates, each an evening sun
KITE = np.array([(0, .93), (.095, .90), (.205, .78), (.305, .58), (.355, .34), (.31, .12), (.19, -.05), (-.15, -.05), (-.27, .12), (-.345, .34), (-.315, .58), (-.225, .78), (-.105, .90)], float)      # round at the top, no thorn


def pane(H, seed):
    """A plate of amber: bright in its heart, dark at rim and root, and in the great ones a frond of fern."""
    def fn(t):
        x, z = t.x / H, t.y / H
        o = np.interp(z, [-.05, .12, .34, .58, .78, .90, .94], [.19, .30, .35, .31, .215, .10, .0])
        rim = np.clip((o - np.abs(x)) / .15, 0, 1) * np.clip((.94 - z) / .20, 0, 1)
        heart = smoothstep(rim, 0, 1) * (.50 + .50 * smoothstep(z, .02, .55))
        big = H > .30
        amber(t, heart, t.x, t.y, H * .8, seed, cut_in(fern(t.x + .05 * H * (z ** 2), t.y - .06 * H, H * .84, H * .20), H * .035) if big else None, .8 if big else 0)
        t.paint(UMBER, 1 - smoothstep((o - np.abs(x)) * H, .008, .020)).paint(UMBER, 1 - smoothstep(z, -.02, .07))
        t.raise_(.006, smoothstep(rim, 0, .5))
    return fn


N = 17
for i in range(N):
    u = i / (N - 1)
    s = .22 + 2.22 * u ** .96
    c, T = spine.pos(np.array([s]))[0], unit(spine._lin(spine.d, np.array([s])))[0]
    up = spine._lin(spine.r, np.array([s]))[0][1]
    H = .15 + .46 * math.exp(-((u - .50) / .27) ** 2)
    sg = 1 if i % 2 == 0 else -1
    U = unit(V(0, 0, 1) - T * T[2])
    lean = rad(16)
    d = U * math.cos(lean) + V(sg, 0, 0) * math.sin(lean)
    g = blade(KITE * H, .052 * (.55 + H), .38 * H, 4, 40 if H > .35 else 22)
    F = np.stack([np.cross(T, d), T, d], 1)
    g.v = g.v @ F.T + c + U * (up - .030) + V(sg * (.035 + .05 * H), 0, 0)
    g.dense = 1.5
    b = min(('neck', 'chest', 'hips', *tail), key=lambda b: np.linalg.norm((m.bones[b][0] + m.bones[b][1]) / 2 - c) if b != 'neck' or s < .5 else 9)
    m.add(g.use('gem').brush(pane(H, i)), b)
BONEY = ('#4a3426', '#b08a5c', '#fff3d6')
for p, q, b in (((.04, 1.93, .82), (.30, 2.10, .98), 'tail5'), ((.03, 2.17, .84), (.25, 2.45, 1.00), 'tail5')):
    p, q = V(*p), V(*q)
    m.add(claw([p, p + (q - p) * .5 + V(0, .0, -.015), p + (q - p) * .92 + V(.04, .045, .02)], [.050, .042, .016], BONEY, 14, 6), b, mirror=True)

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (-3, 0, 0)}
for n in range(4):
    dust(m, f'fx_dust{n}', .45, 7)
mo = Motion(m, base, LEGS, [(tail, 5.0, 3.6, .5)], damp=.85)
K0 = lambda: Keys(m, (0, .1, .9))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


IDLE = dino.stand(mo, m, tail, 138, eye, (.21, .69), sway=.05, tip=2.2, heave=.014, foot=.08, fore=.10, wave=5.0, breath=1.3, look=26, swing=2.6)
dino.go(mo, m, (0, .1, .9), tail, 17, 1.15, dino.FOUR, duty=.54, lift=.21, heel=36, narrow=.03, base=-.035, bob=.022, sway=.035, tip=2.6, yaw=6, lean=0, answer=2.6, nod=1.4)
dino.go(mo, m, (0, .1, .9), tail, 26, 1.3, dino.FOUR, duty=.60, lift=.30, heel=30, narrow=.0, base=-.10, bob=.05, sway=.085, tip=5.5, yaw=10, lean=-1, answer=4.2, nod=2.4, back=True, look=(-4, 2), surge=.075, puff=.75)
# attack: he runs up, and the last steps curve, so that he comes past him sideways and stands there broadside. From there only the rump travels on: the hind feet step after it twice, the fore feet hardly, and one long wave runs from the hip through the tail until the spikes come in. He looks back over his shoulder at the one he hits, follows through, and stands there a blink while his weight settles
K, HIT = K0(), 38
K.c = V(0, -.20, .85)                                                        # he turns about his shoulders
FROM, GO, SIDE = 1, 25, (1.8, -.10, 69)
way = dino.rushed(HIT, 2.8, 1.1, .72, .33, even=True)
dino.lift_tail(K, tail, {0: 0, 7: (3, 3, 2, 1, 1), GO: (4, 4, 3, 2, 2), HIT - 5: (7, 6, 4, 3, 2), HIT + 3: (7, 6, 4, 3, 2), HIT + 12: (2, 2, 2, 1, 1), HIT + 20: (-3, -1, 0, 1, 1), HIT + 32: 0, 84: 0})
at = dino.curve_go(K, FROM, GO, way, 2.8, SIDE, tail, 1.25, dino.FOUR, duty=.52, lift=.19, heel=34, phase=.12, bob=.02, flows=True)
YAW = {GO - 1: K[GO - 1]['hips']['rot'][2], GO: SIDE[2], 29: 84, 34: 103, HIT: 116, HIT + 4: 125, HIT + 10: 122, HIT + 20: 111, HIT + 30: 107, HIT + 35: 105, HIT + 44: 0}
ROLL = {GO: -4, 28: 3, 32: 2, HIT: 8, HIT + 5: 7, HIT + 13: -3, HIT + 21: 1, HIT + 30: 0, HIT + 44: 0}
fy, fr_ = sorted(YAW), sorted(ROLL)
yaw_ = lambda f: float(pchip(fy, np.array([YAW[q] for q in fy], float), np.array(float(f))))
home = lambda f: 1 - float(smoothstep(f, HIT + 34, HIT + 44))
for f in range(GO + 1, HIT + 45):
    a = float(smoothstep(f, GO, HIT))
    K.body(f, SIDE[0] * home(f), (SIDE[1] - .10 * a) * home(f), (-.05 - .03 * a + .03 * float(smoothstep(f, HIT + 22, HIT + 32)) - .06 * math.exp(-((f - HIT - 9) / 4) ** 2)) * home(f), 0, float(pchip(fr_, np.array([ROLL[q] for q in fr_], float), np.array(float(f)))), yaw_(f))
K.body(84)
for l, steps_ in (('L', ((25, 31, 98), (34, 41, 124))), ('R', ((28, 34, 108), (37, 44, 124))), ('FR', ((26, 31, 92), (35, 41, 122))), ('FL', ((29, 34, 102), (39, 45, 122)))):
    here = at[l]; K.turned(GO, l, *here)
    for a, b, to in steps_:
        there = (to, SIDE[0], SIDE[1] - .10 * float(smoothstep(b, GO, HIT))); K.wheel(a, b, l, here, there, .24 if l in 'LR' else .16, 16); here = there
    d = {'R': 0, 'L': 2, 'FR': 3, 'FL': 5}[l]
    K.turned(HIT + 33, l, *here); K.wheel(HIT + 33 + d // 2, HIT + 41 + d // 2, l, here, (0, 0, 0), .14, 8)   # he stands broadside, and his weight settles; the turn back is walked, see backs in game/acts.js
K.at(6, neck=(-4, 0, -3), head=(0, 0, -3)); K.at(GO, chest=(0, 0, -4), neck=(-4, 0, -20), head=(0, 0, -20)); K.at(29, chest=(0, 5, -10), neck=(-6, 0, -30), head=(0, 0, -30), jaw=(3, 0, 0)); K.at(HIT, chest=(0, 6, -14), neck=(-6, 0, -34), head=(0, 0, -34), jaw=(9, 0, 0)); K.at(HIT + 11, chest=(0, 0, -14), neck=(-6, 0, -34), head=(0, 0, -34), jaw=(4, 0, 0)); K.at(HIT + 20, chest=(0, 0, -10), neck=(-6, 0, -24), head=(0, 0, -24)); K.at(HIT + 30, chest=(0, 0, -4), neck=(-5, 0, -14), head=(1, 0, -14)); K.at(HIT + 42, chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
G = {-99: 0, 19: 0, 26: -.7, 31: -.1, 35: .85, 40: 1.1, 48: .65, 57: .1, 65: -.12, 74: 0, 199: 0}                                  # one swing: held back, through, and it runs out
fg = sorted(G)
g_ = lambda f: float(pchip(fg, np.array([G[q] for q in fg], float), np.array(float(f))))
WAVE = (12, 15, 18, 20, 19)
dino.bend_tail(K, tail, {GO: tuple(K[GO][b][2] for b in tail), **{f: tuple(A * g_(f - 1.5 * i) for i, A in enumerate(WAVE)) for f in range(GO + 1, HIT + 42)}, 84: 0})
for f, a in ((23, 0), (HIT, .5), (HIT + 6, .2), (HIT + 12, 0)):
    K.put(f, eye.shut(a))
calm = lambda f: 1 - smoothstep(f, 4, 8) + smoothstep(f, HIT + 28, HIT + 36)
W = mo.clip('attack', 84, K, hit=HIT, loose=calm)
torn(m, 'fx_torn', .55, 5); mo.fxb.append('fx_torn')
spike = lambda f: W[f]['tail5'][0] @ ((V(0, 2.40, .95) - m.bones['tail5'][0]) * W[f]['tail5'][2]) + W[f]['tail5'][1]
print('spikes at the blow', [np.round(spike(f), 2) for f in (HIT - 6, HIT - 3, HIT, HIT + 3, HIT + 8, HIT + 12)])
mo.clip('attack', 84, K, hit=HIT, loose=calm, fx=[dict(bone='fx_dust0', start=GO, peak=GO + 5, hold=GO + 6, end=GO + 14, loc=(0, -.3, 0)), dict(bone='fx_dust1', start=HIT - 3, peak=HIT + 2, hold=HIT + 3, end=HIT + 12, loc=(-.4, .1, 0))])

# defend: he turns his side to the blow, so that it meets the wall of plates; the hind foot steps out to prop him, and the spikes point at whoever comes near
K = K0()
S = (46, 0, .05, .04)
for f, (yw, x, y, _), z, r_ in ((14, S, -.07, 4), (28, S, -.07, 4), (32, (48, 0, .16, 0), -.10, -4), (40, S, -.07, 5), (50, S, -.07, 4), (66, (0, 0, 0, 0), 0, 0)):
    K.body(f, x, y, z, 0, r_, yw)
for a, b, l in ((3, 9, 'FL'), (5, 11, 'R'), (7, 13, 'FR'), (9, 15, 'L')):
    K.wheel(a, b, l, (0, 0, 0, 0), S, .10); K.turned(50 + a - 3, l, *S[:3], wide=S[3]); K.wheel(50 + a - 3, 50 + b, l, S, (0, 0, 0, 0), .10)
for f in (14, 50):
    K.at(f, neck=(8, 0, -24), head=(8, 0, -20))
K.at(32, neck=(12, 0, -18), head=(12, 0, -14)); K.at(66, neck=(0, 0, 0), head=(0, 0, 0))
dino.lift_tail(K, tail, {0: 0, 16: (4, 4, 3, 2, 1), 50: (4, 4, 3, 2, 1), 64: 0})
dino.bend_tail(K, tail, {0: 0, 7: -2, 18: (5, 6, 7, 6, 5), 29: (5, 6, 7, 6, 5), 35: (8, 9, 9, 8, 6), 43: (5, 6, 7, 6, 5), 52: (4, 5, 6, 5, 4), 66: 0})
for f, a in ((8, 0), (14, .4), (29, .4), (32, 1), (38, .4), (50, .3), (60, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 70, K, guard=(14, 49))
mo.clip('defend', 70, K, guard=(14, 49), fx=[dict(bone='fx_dust0', start=11, peak=16, hold=17, end=26, loc=foot(W, 'fing.R', 14)), dict(bone='fx_dust1', start=30, peak=35, hold=36, end=45, loc=foot(W, 'toe.L', 32)), dict(bone='fx_dust2', start=30, peak=35, hold=36, end=45, loc=foot(W, 'toe.R', 32))])

mo.damp = .55
# summon: a row of plates ploughs through the ground like fins, stops, and the animal heaves itself up under them
K, SL = K0(), 66
for f, y, z, p, r_ in ((0, 1.15, -1.62, 4, 0), (6, .72, -1.18, 4, 0), (14, .18, -.98, 2, 0), (18, .02, -1.02, 0, 0), (21, 0, -.98, 0, 5), (24, 0, -.94, -2, -5), (30, 0, -.42, -13, 2), (36, 0, -.16, -4, 0), (41, 0, .05, 3, 0), (45, 0, -.09, 0, 0), (48, 0, -.04, 0, 6), (51, 0, -.03, 0, -6), (54, 0, -.02, 0, 3), (59, 0, 0, 0, 0)):
    K.body(f, 0, y, z, p, r_)
for l, a, y in (('FL', 27, -.10), ('FR', 30, -.10), ('L', 34, .0), ('R', 37, .0)):       # the legs step out of the ground one after the other
    K.plant(0, l, 1.15, -1.62); K.plant(6, l, .72, -1.18); K.plant(14, l, .18, -.98); K.plant(a - 6, l, 0, -.96); K.plant(a, l, y - .12, .20, .05, 12, 16); K.plant(a + 4, l, y, 0, .04); K.plant(56, l, y, 0, .04)
K.step(56, 61, 'FL', -.10, 0, .06, 8, .04); K.step(59, 64, 'FR', -.10, 0, .06, 8, .04); K.step(57, 62, 'L', 0, 0, .03, 4, .04); K.step(60, 65, 'R', 0, 0, .03, 4, .04)
K.at(0, neck=(-4, 0, 0), head=(-4, 0, 0)); K.at(24, neck=(-6, 0, 0), head=(-6, 0, 0)); K.at(31, neck=(-26, 0, 0), head=(-14, 0, 0), jaw=(10, 0, 0)); K.at(41, neck=(4, 0, 0), head=(6, 0, 0), jaw=(2, 0, 0))
for f, r in ((45, 0), (48, 11), (51, -12), (54, 7), (58, 0)):
    K.put(f, {'neck': (0, r * .5, r * .5), 'head': (0, r, r * .6)})
K.chain(0, tail, (-3, -3, -3, -3, -2, -2), 0); K.chain(30, tail, (-6, -7, -7, -5, -3, -2), 0); K.chain(38, tail, (6, 9, 10, 9, 6, 4), 0); K.chain(45, tail, (-2, -2, 0, 0, 0, 0), (-12, -10, -8, -6, -4, -2)); K.chain(50, tail, 0, (12, 10, 8, 6, 4, 2)); K.chain(58, tail, 0, 0)
for f, a in ((0, 1), (33, 1), (38, 0), (46, .8), (54, .8), (58, 0)):
    K.put(f, eye.shut(a))
torn(m, 'fx_plough', .75, 6, ahead=-.8, seed=4); mo.fxb.append('fx_plough')
furrow = lambda f: (0, float(np.interp(f, (0, 6, 14, 18), (1.0, .57, .03, -.1))), 0)
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_plough', start=0, peak=5, hold=14, end=21, loc=furrow), dict(bone='fx_dust0', start=23, peak=28, hold=30, end=40, loc=(0, -.3, 0), scale=1.7), dict(bone='fx_dust1', start=29, peak=34, hold=36, end=46, loc=(0, .5, 0), scale=1.9), dict(bone='fx_dust2', start=45, peak=50, hold=52, end=60, scale=1.5)])

mo.damp = .85
dino.fall(mo, m, (0, .1, .9), tail, eye, 44, .52, ('L', 'FR', 'R', 'FL'), roll=9, spread=.12, tail_x=(-7, -3, 2, 4, 4), head=(8, 0), dust_=('fx_dust0', 1.4), fore=3)

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=41, yaw=62, pitch=8, zoom=1.0)
