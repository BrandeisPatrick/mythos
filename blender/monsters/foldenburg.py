"""Foldenburg, Castle on Page Nine: a pop-up castle that got up and left with its book. Keep, two towers and a wall of printed card stand on the open spread; the
gate is the mouth, two lit windows the eyes, behind it stands the night as a cut-out with the star of the house (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('foldenburg', 'Foldenburg, Castle on Page Nine', attribute='EARTH', type='Rock', level=5, atk=1900, defense=2600, range='ranged', reach=6.3, role='medium', accent='#ffd27a',
         lore='The garrison is made of paper, the walls are made of paper, and so is the king. It has never been taken, because nobody who marched against it could bear to be the one who tore it.')
BW, BD, BH, OY, Z0 = 1.02, .82, .17, .05, .62
m.bone('body', (0, OY, Z0), (0, OY, Z0 + .3), 'root')
T0 = Z0 + .24
m.bone('keep', (0, OY + .16, T0), (0, OY + .16, T0 + .8), 'body'); m.bone('roof', (0, OY + .16, T0 + 1.02), (0, OY + .16, T0 + 1.5), 'keep')
m.bone('gate', (0, OY - .18, T0 + .03), (0, OY - .18, T0 + .40), 'keep')
m.bone('tower.L', (.64, OY - .20, T0), (.64, OY - .20, T0 + .8), 'body'); m.bone('cap.L', (.64, OY - .20, T0 + .80), (.64, OY - .20, T0 + 1.2), 'tower.L')
m.bone('sky', (0, OY + .60, T0), (0, OY + .60, T0 + 1.0), 'body')
LG = {}
for n, y in (('f', OY - .56), ('b', OY + .56)):
    H, K_, F = A(.74, y, Z0 - .02), A(1.04, y + (-.10 if n == 'f' else .10), .42), A(1.00, y - .06, .09)
    m.bone(n + '1.L', H, K_, 'body'); m.bone(n + '2.L', K_, F, n + '1.L'); m.bone(n + '3.L', F, F + A(.02, -.2, -.03), n + '2.L')
    for q, s in ((1, '.L'), (-1, '.R')):
        LG[n + s] = (n + '1' + s, n + '2' + s, n + '3' + s, F * [q, 1, 1])
m.mirror_bones()


# ---------------------------------------------------------------- paint
def bricks(t, u, v, mask=1., h=.105, w=.20, amount=.5):
    """Masonry as a woodcutter does it: a few courses, then a rest."""
    k = np.floor(v / h); f = v / h - k; x = u / w + .5 * (k % 2); c = np.floor(x); g = x - c
    on = hsh(c, k, 3) > .42
    ln = np.maximum(t.soft(.008 - np.minimum(f, 1 - f) * h), t.soft(.008 - np.minimum(g, 1 - g) * w)) * on
    t.paint(INKV, ln * mask * amount); t.shade(.22, (hsh(c, k, 5) > .82) * mask, D1)
    return t


def spread_(t):
    u, v = t.x, -t.y; side = np.abs(t.n[:, 2]) < .5; f = (~side) * 1.0
    leaf_(t, 1 - .6 * smoothstep(np.abs(u), .20, 0))
    script(t, u, v, f * t.soft(.36 - np.abs(np.abs(u) - .56)) * t.soft(.16 - np.abs(v - .56)), .095, .75, 9)
    script(t, u, v, f * t.soft(.36 - np.abs(np.abs(u) - .56)) * t.soft(.13 - np.abs(v + .60)), .095, .75, 2)
    d = np.abs(u - .10 * np.sin(v * 7)); t.paint(R1, t.soft(.13 - d) * (v > .20) * f); gilt(t, t.band(d, .13, .024) * (v > .20) * f)      # a road that runs to the gate
    edges(t, t.z, side * 1.0, .045)


def boards_(t):
    board(t, t.x, -t.y, BW + .08, BD + .08, None, 1.0); gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - BW - BD + .10), .010)


def wall(sign=None):
    def fn(t):
        z = t.z; a = np.where(np.abs(t.n[:, 0]) > .6, t.y, t.x)
        t.paint(t.ramp(z, [(0, C0), (.4, C1), (1.0, C2)])).shade(.55, t.hollow, D1)
        bricks(t, a, z, 1.0)
        t.shade(.24, (t.n[:, 0] > .5) * 1.0, D2)
        if sign == 'keep':
            f = (t.n[:, 1] < -.5) * 1.0
            ar = np.where(z > .27, np.hypot(t.x, z - .27), np.abs(t.x))      # the gate, dark, with its teeth painted behind the bridge
            t.paint(INKV, t.soft(.215 - ar) * f); gilt(t, t.band(ar, .215, .035) * f)
            for x in (-.12, 0, .12):
                t.paint(A1, t.soft(.018 - np.abs(t.x - x)) * t.soft(z - .20 - .06 * np.abs(np.sin(x * 40))) * t.soft(.195 - ar) * f)
            star_sign(t, t.x, z - .55, .22, (t.n[:, 1] > .5) * 1.0)
            gilt(t, t.band(z, .955, .040))
    return fn


def crown(t):
    t.paint(t.ramp(t.z, [(-.08, D1), (.09, D2)])); gilt(t, t.band(t.z, -.055, .030)); gilt(t, t.soft(t.z - .075))


def roofp(t):
    z = t.z; a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(z, [(0, D1), (.3, D2), (.6, '#9a66e0')])); r = np.hypot(t.x, t.y)
    b, rim, k = t.scales(a * .22, z, .115, 1.0, 5)
    t.shade(.55, rim, INKV).raise_(.008, b).paint(D3, smoothstep(b, .62, .95) * .35)
    gilt(t, t.soft(.035 - z))


def night(t):
    x, z = t.x, t.z; out = np.abs(t.n[:, 1]) > .5
    t.paint(t.ramp(z, [(0, D2), (.5, D1), (1.2, D0)]))
    fr = (t.y < 0) * out
    bk = (t.y > 0) * out
    chart(t, x, z - .62, .56, bk * 1.0, A1, 7, 15, 1.0); star_sign(t, x, z - .62, .34, bk * 1.0)
    for i, (a, b, s) in enumerate(((-.72, .62, .09), (-.42, 1.08, .07), (.10, 1.26, .06), (.55, 1.0, .10), (.80, .55, .06))):
        star_sign(t, x - a, z - b, s, fr * 1.0)
    mo = t.soft(.17 - np.hypot(x + .02, z - .98)) * t.soft(np.hypot(x - .08, z - 1.02) - .145) * 0
    t.paint(C1, (~out) * 1.0)
    e = np.where(z > .30, np.hypot(x / 1.02, (z - .30) / 1.12), np.abs(x) / 1.02)
    gilt(t, t.band(e, .945, .030) * out)


def card_leg(t):
    v = t.z / t.z.max()
    t.paint(t.ramp(v, [(0, C1), (.5, C2), (1, C0)])); bricks(t, np.where(np.abs(t.y) > np.abs(t.x), t.x, t.y), t.z, 1.0, .10, .16, .5)
    gilt(t, t.band(v, .08, .05)); t.paint(D2, t.band(v, .92, .12)); gilt(t, t.band(v, .85, .02))


# ---------------------------------------------------------------- the book and its legs
g = block((2 * BW + .16, 2 * BD + .16, .07), bevel=.024, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, OY, Z0).brush(boards_), 'body')
m.add(pages(BW, BD, BH, .30, 18).move(0, OY, Z0 + .035).brush(spread_), 'body')
dia = [(1, .8), (.8, 1), (-.8, 1), (-1, .8), (-1, -.8), (-.8, -1), (.8, -1), (1, -.8)]
for n in 'fb':
    b1, b2, b3 = (m.bones[f'{n}{i}.L'] for i in (1, 2, 3))
    g = tube(np.array([b1[0] + A(-.05, 0, 0), (b1[0] + b1[1]) / 2, b1[1] + A(.02, 0, .02), (b2[0] + b2[1]) / 2, b2[1] + A(0, 0, .02)]), [.115, .145, .135, .120, .110], section=dia, res=3, sharp=180, up=(0, 1, 0)).use('cloth')
    m.add(g.brush(card_leg), bones=[f'{n}1.L', f'{n}2.L'], power=6, mirror=True)
    f = b3[0]; paw = block((.31, .37, .13), taper=(.80, .70), bevel=.03).move(*(f + A(.02, -.05, -.025))).use('bone'); paw.sharp = 180; paw.p0 = paw.v - f
    m.add(paw.brush(lambda t: (t.paint(t.ramp(t.z, [(-.1, D0), (.05, D1)])), gilt(t, t.soft(-t.y - .06 - .8 * np.abs(((t.x / .10) % 1) - .5) * .10), .010))), f'{n}3.L', mirror=True)


# ---------------------------------------------------------------- the castle
def ring_wall(rx, ry, h, th, n, square):
    """Battlements in one piece: a crown of card whose upper edge goes up and down."""
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False) + pi / 4
    c, s = cos(a), sin(a)
    if square:
        q = 1 / np.maximum(np.abs(c), np.abs(s)); c, s = c * q, s * q
    up_ = np.where((np.arange(n * 4) // 2) % 2, h, h * .35)
    lay = lambda o: np.array([np.stack([(rx - o) * c, (ry - o) * s, 0 * a - .09], 1), np.stack([(rx - o) * c, (ry - o) * s, up_], 1)])
    return sheet(lay(0), lay(th), True, None, 40)


KP = A(0, OY + .16, T0)
g = block((.74, .62, 1.0), bevel=.012, seg=1).use('cloth'); g.v[:, 2] += .5; g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(*KP).brush(wall('keep')), 'keep')
m.add(ring_wall(.435, .375, .10, .035, 9, True).move(*(KP + UP * 1.0)).brush(crown), 'keep')
g = turned([(.40, 0), (.385, .03), (.20, .34), (.06, .60), (0, .66)], 4, 1, 'cloth'); g.v = g.rot(0, 0, 45).v * [1, .84, 1]; g.p0 = g.v.copy()
m.add(facet(g).move(*(KP + UP * 1.03)).brush(roofp), 'roof')
fl = spline(np.array([(0, 0, .60), (.0, 0, .92)]), 1)
m.add(tube([KP + A(0, 0, 1.64), KP + A(0, 0, 2.06)], .014, 8, 2, sharp=180).use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'roof')
m.bone('flag', KP + A(.01, 0, 1.94), KP + A(.40, .05, 1.92), 'roof')
g = cloth(lambda u, v: np.stack([.012 + (u * .5 + .5) * .44, .03 * np.sin(u * 4), 2.04 - .21 * v * (1 - .55 * (u * .5 + .5)) - .05 * (u * .5 + .5)], -1), 12, 4, .010, (.44, .21))
g.w = None
m.add(chain_w(m, g.move(*KP), ['roof', 'flag'], np.where(g.U > -.8, 2, 0)).brush(lambda t: (t.paint(t.ramp(t.x, [(-.2, '#8a1f38'), (.2, '#e0526c')])), star_sign(t, t.x + .10, t.z - .10, .07, 1.0))))
for q in (1, -1):                                                           # two lit windows
    c = KP + A(q * .205, -.318, .70)
    fr_ = turned([(0, -.02), (.125, -.02), (.135, .01), (.115, .035), (0, .035)], 24, 1, 'metal').rot(90, 0, 0).move(*c)
    m.add(fr_.brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'keep')
    m.add(eye(.100, .20, iris=.88, deep=.5).move(*(c + A(0, -.030, 0))), 'keep')
    m.add(lid_shell((.118, .080, .118)).rot(-22, 0, 0).rot(0, -q * 22, 0).move(*(c + A(0, -.024, 0))).brush(lambda t: (t.paint(t.ramp(t.z, [(0, D1), (.11, D2)])), gilt(t, t.soft(.018 - t.z)))), 'keep')
g = slab(.43, .46, .040, .012); g.v[:, 2] += .23


def bridge(t):
    out = t.y < 0
    t.paint('#7a4a2c').shade(.4, np.abs(((t.x / .105) % 1) - .5) * 2, INKV)
    gilt(t, t.band(t.z, -.12, .040)); gilt(t, t.band(t.z, .12, .040)); t.paint(R1, t.soft(.10 - np.abs(t.x)) * (~out) * 1.0); gilt(t, t.band(np.abs(t.x), .10, .018) * (~out))


m.add(g.move(0, OY - .18, T0 + .03).brush(bridge), 'gate')
for s_ in (1,):
    c = A(.64, OY - .20, T0)
    g = turned([(0, 0), (.215, 0), (.205, .06), (.190, .10), (.190, .74), (.215, .80), (0, .80)], 24, 1, 'cloth').use('cloth'); g.p0 = g.v.copy()

    def tw(t):
        a = np.arctan2(t.x, -t.y) * .19
        t.paint(t.ramp(t.z, [(0, C0), (.4, C1), (.8, C2)])).shade(.5, t.hollow, D1); bricks(t, a, t.z, 1.0); gilt(t, t.band(t.z, .765, .035))
        sl = np.where(t.z > .52, np.hypot(a, t.z - .52), np.abs(a)); t.paint(INKV, t.soft(.045 - sl) * t.soft(t.z - .38)); gilt(t, t.band(sl, .055, .016) * t.soft(t.z - .37))
    m.add(g.move(*c).brush(tw), 'tower.L', mirror=True)
    m.add(ring_wall(.245, .245, .09, .030, 7, False).move(*(c + UP * .80)).brush(crown), 'tower.L', mirror=True)
    g = turned([(.225, 0), (.21, .025), (.115, .30), (.03, .56), (0, .60)], 18, 2, 'cloth'); g.p0 = g.v.copy()
    m.add(g.move(*(c + UP * .82)).brush(roofp), 'cap.L', mirror=True)
o = [(-1.02, 0)] + [(1.02 * cos(b), .30 + 1.12 * sin(b)) for b in np.linspace(pi, 0, 31)] + [(1.02, 0)]
g = extrude(o, .045, .010).use('cloth'); g.p0 = g.v.copy(); g.sharp = 180
m.add(g.move(0, OY + .62, T0 - .02).brush(night), 'sky')

# ---------------------------------------------------------------- effects and moves
HIT = 36
CC = A(0, -.95, 1.75); END = A(0, -6.1, 1.3)
SR = [fx_star(m, f'fx_shot{i}', CC, FRONT, (.42, .34, .34)[i], .95) for i in range(3)]
LV = [fx_leaf(m, f'fx_leaf{i}', CC, .30, .9) for i in range(4)]
fx_star(m, 'fx_star', END, A(0, .8, .5), 1.25, .9)
fx_mist(m, 'fx_burst', END, 1.0, 8, 4, (D0, D2, D3), .8, .5)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .05, UP, 1.35, .24, (A2, D2), .75)
fx_star(m, 'fx_ward', A(0, -1.5, 1.4), A(0, -1, .15), 1.25, .75)
fx_ring(m, 'fx_pool', (0, OY, .04), UP, 1.6, .2, (A2, D2), .7)
feet = leg_ik(m, LG, {k: ((1 if k[-1] == 'L' else -1), -.5 if k[0] == 'f' else .5, .4) for k in LG})


def P_(y=0, z=0, r=0, yaw=0, roll=0, keep=(0, 0, 0), roof=0, gate=4, tw=(0, 0), cap=0, sky=0, sq=1.0):
    return {'body': dict(loc=(0, y, z), rot=(r, roll, yaw)), 'keep': dict(rot=keep, scale=(1, sq, 1)), 'roof': dict(loc=(0, 0, roof), rot=(0, 0, 0)), 'gate': (gate, 0, 0), 'sky': (sky, 0, 0),
            'tower.L': dict(rot=(tw[0], tw[1], 0), scale=(1, sq, 1)), 'tower.R': dict(rot=(tw[0], -tw[1], 0), scale=(1, sq, 1)), 'cap.L': dict(loc=(0, 0, cap)), 'cap.R': dict(loc=(0, 0, cap))}


m.stance({'gate': (28, 0, 0)})
SOFT = [dict(bones=['flag'], w=.4, gain=1.0, amp=9, phase=.4, most=45, axis=(0, 0, 1), cycles=2)]
m.move('idle', 90, {0: P_(), 22: P_(0, -.02, 0, 0, 1.5, (0, -2, 0), .015, 10, (0, 2), .02), 45: P_(0, .015, 1, 0, 0, (1, 0, 0), 0, 0, (1, 0), 0, -1), 68: P_(0, -.02, 0, 0, -1.5, (0, 2, 0), .015, 10, (0, -2), .02), 90: P_()}, feet(90), SOFT, loop=True, step=3)
K = {0: P_(), 14: P_(.10, -.18, 5, keep=(6, 0, 0), gate=-26, sq=.84, sky=4), 24: P_(.16, .04, -12, keep=(-6, 0, 0), gate=-24, sq=1.10, sky=-3), 29: P_(.18, .05, -13, keep=(-7, 0, 0), gate=-22, sq=1.12, sky=-3),
     32: P_(-.18, -.05, 10, keep=(5, 0, 0), roof=.40, gate=78, tw=(4, 0), cap=.42, sq=.95, sky=6), 38: P_(-.16, -.05, 8, keep=(4, 0, 0), roof=.22, gate=80, tw=(3, 0), cap=.20, sq=.97, sky=4), 44: P_(-.10, -.04, 5, gate=74, roof=0, cap=0), 56: P_(-.02, 0, 1, gate=30), 70: P_()}
for i, n in enumerate(SR):
    x = (0, .64, -.64)[i]; st = 31 + i
    show(K, n, (st, .3, (x, .3, .0), (0, 0, 0)), (st + 2, 1.2, (x, -.6, .15), (0, 60, 0)), (HIT + i - 1, 1.2, (x * .35, -4.7, -.35), (0, 250, 0)), (HIT + 1 + i, 0, (x * .3, -5.0, -.4), (0, 300, 0)))
for i, n in enumerate(LV):
    b = 2 * pi * i / 4 + .6; o = A(.75 * cos(b), 0, .5 * sin(b)); st = 32 + i % 3
    show(K, n, (st, .3, (0, .2, -.5), (0, 0, 0)), (st + 2, 1.0, tuple(o + A(0, -.8, -.3)), (0, 50 * i, 0)), (HIT + i % 3, 1.0, tuple(o * .5 + A(0, -4.4, -.4)), (10, 50 * i + 180, 0)), (HIT + 2 + i % 3, 0, tuple(A(0, -4.8, -.4)), (10, 50 * i + 220, 0)))
show(K, 'fx_star', (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.0, (0, 0, 0), (0, 22, 0)), (HIT + 14, 1.08, (0, 0, 0), (0, 45, 0)), (HIT + 18, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0), (HIT + 15, 1.1), (HIT + 20, 0)); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 9, 1.05), (HIT + 13, 1.2), (HIT + 16, 0))
m.move('attack', 70, K, feet(70), SOFT, hit=HIT)
G = lambda y=.05, z=-.34, s=.80: P_(y, z, 0, gate=-28, sq=s, sky=26, tw=(0, -5))
K = {0: P_(), 6: P_(0, .03, -2, gate=-10, sq=1.06), 13: G(), 26: G(), 30: G(.22, -.38, .74), 38: G(), 47: G(), 66: P_()}
show(K, 'fx_ward', (10, .3, (0, .3, 0)), (16, 1.0), (27, .97), (31, 1.08), (38, 1.0), (47, 1.0), (55, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (47, 1.05), (57, 0))
m.move('defend', 66, K, feet(66), SOFT, guard=(13, 48))
# Arrival: an open book on the floor; sky, keep and towers stand up out of it one after the other, then it gets to its feet.
Z = lambda: {**P_(0, -.48, 0, gate=-28, sq=.03, sky=-86), 'roof': dict(loc=(0, 0, -.36), scale=.02), 'cap.L': dict(loc=(0, 0, -.2), scale=.02), 'cap.R': dict(loc=(0, 0, -.2), scale=.02), 'flag': dict(scale=.02)}
one = {'roof': dict(loc=(0, 0, 0), scale=1.0), 'cap.L': dict(loc=(0, 0, 0), scale=1.0), 'cap.R': dict(loc=(0, 0, 0), scale=1.0), 'flag': dict(scale=1.0)}
K = {0: Z(), 12: Z(), 20: {**Z(), 'sky': (10, 0, 0)}, 23: {**Z(), 'sky': (0, 0, 0)}, 31: {**P_(0, -.48, 0, gate=-28, sq=1.14), **one}, 36: {**P_(0, -.48, 0, gate=-28, sq=.95), **one}, 40: P_(0, -.48, 0, gate=-28), 50: P_(0, .04, -4, gate=40, cap=.10, roof=.08), 58: P_(0, -.03, 1, gate=20), 74: {**P_(), **one}}
show(K, 'fx_pool', (2, .3), (12, .95), (34, 1.15), (42, 0)); show(K, 'fx_ward', (18, .3, (0, 2.0, 0)), (26, 1.0, (0, 2.0, .1)), (36, 1.1, (0, 2.0, .3)), (44, 0, (0, 2.0, .3)))
m.move('summon', 74, K, feet(74), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=12, zoom=.92), ao_tint='#2c1a55', soft=1)
