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
base = {'jaw': (-3, 0, 0), **{b: (0, 0, z) for b, z in zip(tail, (3, 5, 6, 7, 7, 6))}}
for n in range(4):
    dust(m, f'fx_dust{n}', .45, 7)
mo = Motion(m, base, LEGS, [(tail, 5.0, 3.6, .5)])
K0 = lambda: Keys(m, (0, .1, .9))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)


def idle(f):
    w = 2 * math.pi * f / 96
    return {'hips': dict(loc=(.012 * math.sin(w), 0, .008 * math.sin(2 * w)), rot=(0, .8 * math.sin(w), 0)), 'chest': (.8 * math.sin(2 * w - .5), 0, 0), 'neck': (2 * math.sin(2 * w - 1), 0, 8 * math.sin(w - .3)),
            'head': (-2 * math.sin(2 * w - 1.4), 3 * math.sin(w - .8), 9 * math.sin(w - .5)), 'jaw': (3 + 3 * math.sin(4 * w), 0, 0), **{b: (1.6 * math.sin(2 * w - .5 * i), 0, 7 * math.sin(w - .45 * i)) for i, b in enumerate(tail)}}


K = K0()
for f, a in ((26, 0), (29, 1), (30, 1), (34, 0), (70, 0), (73, 1), (74, 1), (78, 0)):
    K.put(f, eye.shut(a))
IDLE = mo.clip('idle', 96, K, live=idle, loop=True)

# attack: he wheels round on the spot and the tail comes after him with all its weight
K, HIT = K0(), 34
A0, A1, A2 = (0, 0, 0), (62, .05, -.42), (128, .10, -.95)
for f, (yw, x, y), z, r_ in ((8, (-14, 0, .06), .01, 2), (20, A1, -.02, -3), (30, A2, -.05, -6), (HIT, (134, .10, -1.0), -.06, -5), (38, (142, .12, -1.0), -.06, 1), (43, (150, .12, -.98), -.04, 4), (50, A2, -.02, 0), (59, A1, -.01, 0), (70, A0, 0, 0)):
    K.body(f, x, y, z, 0, r_, yw)
for a, b, l, p, q in ((9, 16, 'FL', A0, A1), (11, 18, 'R', A0, A1), (13, 20, 'FR', A0, A1), (15, 22, 'L', A0, A1), (20, 27, 'FL', A1, A2), (22, 29, 'R', A1, A2), (24, 31, 'FR', A1, A2), (25, 32, 'L', A1, A2),
                      (45, 52, 'FR', A2, A1), (47, 54, 'L', A2, A1), (49, 56, 'FL', A2, A1), (51, 58, 'R', A2, A1), (57, 64, 'FR', A1, A0), (59, 66, 'L', A1, A0), (61, 68, 'FL', A1, A0), (63, 71, 'R', A1, A0)):
    K.wheel(a, b, l, p, q, .11)
K.chain(8, tail, (2, 2, 0, 0, 0, 0), (-12, -11, -9, -7, -4, -2)); K.chain(20, tail, (3, 2, 1, 0, 0, 0), (-28, -27, -24, -18, -12, -6)); K.chain(26, tail, (3, 2, 1, 0, 0, 0), (-31, -30, -27, -21, -15, -8)); K.chain(30, tail, (0, 0, 0, 0, 0, 0), (-18, -20, -20, -18, -14, -9)); K.chain(HIT, tail, (-5, -4, -2, 0, 0, 0), (16, 16, 14, 12, 10, 8)); K.chain(38, tail, (-4, -3, -1, 0, 0, 0), (27, 27, 24, 20, 16, 12)); K.chain(43, tail, (-2, -1, 0, 0, 0, 0), (30, 31, 29, 24, 19, 14)); K.chain(50, tail, (0, 0, 0, 0, 0, 0), (18, 18, 17, 15, 12, 9)); K.chain(62, tail, 0, 0)
K.at(8, neck=(-4, 0, -14), head=(-4, 0, -12)); K.at(20, chest=(0, 0, -10), neck=(0, 0, -30), head=(4, 0, -26)); K.at(26, chest=(0, 0, -12), neck=(0, 0, -34), head=(6, 0, -30)); K.at(HIT, chest=(0, 0, 8), neck=(0, 0, 24), head=(4, 0, 28), jaw=(10, 0, 0)); K.at(43, chest=(0, 0, 12), neck=(0, 0, 32), head=(2, 0, 34), jaw=(12, 0, 0)); K.at(60, chest=(0, 0, 0)); K.at(46, neck=(0, 0, 20), head=(0, 0, 16), jaw=(0, 0, 0)); K.at(66, neck=(0, 0, 0), head=(0, 0, 0))
for f, a in ((22, 0), (30, .5), (40, .5), (50, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 76, K, hit=HIT)
tip = W[HIT]['tail5'][0] @ (V(0, 2.40, .95) - m.bones['tail5'][0]) + W[HIT]['tail5'][1]
P = np.array([W[f]['tail5'][0] @ (V(0, 2.35, .92) - m.bones['tail5'][0]) + W[f]['tail5'][1] for f in range(HIT - 5, HIT + 7)])
print('spikes at the blow', np.round(tip, 2), 'from', np.round(P[0], 2), 'to', np.round(P[-1], 2))
m.bone('fx_hit', tuple(P.mean(0)), tuple(P.mean(0) + V(0, 0, .3)), 'root')
mo.fxb.append('fx_hit')
m.add(ribbon(P[::2], .20, (0, 0, 1), SAND, CREAM, .55, (.1, 1), 5), 'fx_hit')
torn(m, 'fx_torn', .55, 5); mo.fxb.append('fx_torn')
mo.clip('attack', 76, K, hit=HIT, fx=[dict(bone='fx_torn', start=29, peak=33, hold=34, end=43, loc=foot(W, 'toe.R', 31)), dict(bone='fx_hit', start=HIT - 1, peak=HIT + 4, hold=HIT + 5, end=HIT + 10)])

# defend: he turns his side to the blow, so that it meets the wall of plates
K = K0()
S = (46, 0, .05, .04)
for f, (yw, x, y, _), z, r_ in ((14, S, -.09, 5), (28, S, -.09, 5), (32, (48, 0, .16, 0), -.12, -5), (40, S, -.08, 6), (50, S, -.09, 5), (66, (0, 0, 0, 0), 0, 0)):
    K.body(f, x, y, z, 0, r_, yw)
for a, b, l in ((3, 9, 'FL'), (5, 11, 'R'), (7, 13, 'FR'), (9, 15, 'L')):
    K.wheel(a, b, l, (0, 0, 0, 0), S, .10); K.turned(50 + a - 3, l, *S[:3], wide=S[3]); K.wheel(50 + a - 3, 50 + b, l, S, (0, 0, 0, 0), .10)
for f in (14, 50):
    K.at(f, neck=(14, 0, -26), head=(10, 0, -20)); K.chain(f, tail, (5, 4, 2, 0, 0, 0), (-10, -8, -6, -4, -4, -4))
K.at(32, neck=(18, 0, -18), head=(16, 0, -14)); K.at(66, neck=(0, 0, 0), head=(0, 0, 0)); K.chain(66, tail, 0, 0)
for f, a in ((8, 0), (14, .4), (29, .4), (32, 1), (38, .4), (50, .3), (60, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 70, K, guard=(14, 49))
mo.clip('defend', 70, K, guard=(14, 49), fx=[dict(bone='fx_dust0', start=11, peak=16, hold=17, end=26, loc=foot(W, 'fing.R', 14)), dict(bone='fx_dust1', start=30, peak=35, hold=36, end=45, loc=foot(W, 'toe.L', 32)), dict(bone='fx_dust2', start=30, peak=35, hold=36, end=45, loc=foot(W, 'toe.R', 32))])

# summon: he grazes, hears you, lifts the head, and the tail strikes once left and once right
K, SL = K0(), 64
K.body(0, 0, .04, -.06, 8); K.body(16, 0, .04, -.06, 8); K.body(28, 0, 0, .02, -4); K.body(38, 0, 0, -.03, 0, 3, 5); K.body(46, 0, 0, -.03, 0, -3, -5); K.body(56)
K.at(0, neck=(16, 0, 10), head=(20, 0, 8), jaw=(0, 0, 0)); K.at(7, jaw=(8, 0, 0)); K.at(12, neck=(16, 0, 6), head=(20, 0, 4), jaw=(0, 0, 0)); K.at(26, neck=(-16, 0, 0), head=(-6, 0, 0), jaw=(4, 0, 0)); K.at(40, neck=(-12, 0, -4), head=(-4, 0, -4), jaw=(14, 0, 0)); K.at(48, jaw=(12, 0, 0)); K.at(57, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (-3, -2, 0, 0, 0, 0), 0); K.chain(26, tail, (4, 3, 0, -2, -3, -3), 0); K.chain(36, tail, (4, 3, 0, 0, 0, 0), (-16, -14, -12, -10, -6, -4)); K.chain(45, tail, (4, 3, 0, 0, 0, 0), (16, 14, 12, 10, 6, 4)); K.chain(56, tail, 0, 0)
K.plant(26, 'FR'); K.plant(30, 'FR', -.05, .14, 0, 10, 16); K.plant(35, 'FR', -.02, .12, 0, 8, 10); K.plant(38, 'FR')
for f, a in ((0, .6), (14, .6), (20, 0), (40, .3), (52, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=37, peak=43, hold=44, end=53, loc=foot(W, 'fing.R', 38), scale=1.2)])

if __name__ == '__main__':
    dino.finish(m, clip='summon', frame=41, yaw=62, pitch=8, zoom=1.0)
