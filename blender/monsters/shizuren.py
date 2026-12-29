"""Shizuren, Blade of the New Moon: a masked lady in two robes. The inner one is pale, the outer one is the night itself with its sea, its clouds and its moon;
hair to the hips in one piece, an old white mask that broke once and was mended with gold, one long black blade (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Person('shizuren', 'Shizuren, Blade of the New Moon', H=2.36, build=dict(mix=.10, wide=.95, legs=1.08, jaw=0.0, heads=7.6, arm=.95), attribute='DARK', type='Warrior', level=5, atk=2200, defense=1500,
           range='melee', reach=4.1, role='medium', accent='#a9c8ff',
           lore='On nights without a moon the watchmen count their lanterns twice, for she carries the missing light at her side. Nobody has seen her draw it; they have only seen the sky grow dark, and then the house.')
U, HC = m.U, m.HC
ROBE, SKO, SKI, OBI, MASK = '#ff0010', '#00ff10', '#0010ff', '#ffff00', '#00ffff'
m.hands(left=40, right=232)
g_, ax, pn = m.grip[-1]
m.grip[-1] = (g_ + np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
ZN = m.P['neck'][2]


# ---------------------------------------------------------------- paint
def robe(t):
    x, z = t.wx, t.wz
    wash(t, z, [(ZN - 2.4 * U, N0), (ZN - 1.2 * U, N1), (ZN, N2)], INK, .5)
    t.paint(N2, smoothstep(np.abs(x), .58 * U, .80 * U))                    # the arms run on into the sleeves
    fr = smoothstep(-t.n[:, 1], -.25, .0)
    for sx, w, c in ((-1, .30, P1), (1, .30, P1), (-1, .16, V1), (1, .16, V1)):     # collars laid one over the other: paper, then vermilion
        p = [(sx * .34 * U, ZN + .30 * U), (sx * .27 * U, ZN - .20 * U), (0, ZN - 1.02 * U), (-sx * .22 * U, ZN - 1.60 * U)]
        d_, _ = t._way(x, z, p if sx > 0 else p[:3], False, 8)
        k = t.soft(w * U / 2 - d_) * fr
        t.paint(c, k).raise_(.006, k).paint(INK, t.band(d_, w * U / 2, .010) * fr * .8)


def outer(t):
    a = turn(t, 1.0, (0, m.P['hips'][1])); z = t.wz
    r = np.hypot(t.wx, t.wy - m.P['hips'][1])
    top_, low = z.max(), .02
    q = (top_ - z) / (top_ - low)
    out = 1 - inner(t, (0, m.P['hips'][1]))
    u = a * .85
    wash(t, q, [(0, N1), (.35, N2), (.65, N1), (1, N0)], INK, .5)
    lvl = low + .30 * (top_ - low) + .10 * np.cos(a * 2)
    surf(t, u, z, lvl, .16, .74, 5, INK, P1, P2, out, lines=5, step=.060, relief=.010)
    back = smoothstep(np.abs(a), 1.9, 2.3)
    drift(t, u, z, .74, .125, 12, mask=out * t.soft(z - lvl - .16) * t.soft(top_ - .22 - z) * (1 - t.soft(.36 - np.hypot(t.wx, z - .92)) * back), share=.85)
    moon(t, 0, .92, .27, (t.wx, z, back * out))
    t.paint(V1, t.band(np.abs(a), GAP + .03, .055)).raise_(.006, t.band(np.abs(a), GAP + .03, .055))
    hem(t, .055 + .02, z, .05)
    t.paint(t.ramp(q, [(0, V0), (1, V1)]), 1 - out)


GAP = .62                                                                    # half the opening of the outer robe, radians


def inner_robe(t):
    a = turn(t, 1.0, (0, m.P['hips'][1])); z = t.wz
    wash(t, z, [(0, P0), (.4, P1), (1.2, P2)], V0, .55)
    fans(t, a * .42, z, .105, t.soft(.52 - z) * 1.0, N2, .85)
    hem(t, .545, z, .028); hem(t, .06, z, .05, N1)
    paper(t, 2, .3)


def obi(t):
    a = turn(t, .5); c = (t.wz.max() + t.wz.min()) / 2; v = t.wz - c
    wash(t, v, [(-.14, V0), (.06, V1)], V0)
    brocade(t, a, v, .13, 1., V0, .55)
    t.paint(P1, t.band(v, 0, .040)).raise_(.010, t.band(v, 0, .05, .01)); t.paint(INK, t.stripes(a + v, .040, .16) * t.band(v, 0, .040))


def sleeve(t):
    L, D = m.sleeve_size
    under = t.y > .5
    v = t.z / D
    wash(t, v, [(0, N2), (.4, N1), (1, N0)], INK)
    drift(t, t.x + .1, -t.z + 2, .46, .085, 21, mask=(~under) * t.soft(t.z - .20 * D) * t.soft(.62 * D - t.z), share=.9)
    surf(t, t.x, -t.z, -.70 * D, .085, .40, 8, INK, P1, P2, (~under) * 1.0, lines=3, step=.045, relief=.006)
    hem(t, L - .030, t.x, .045); t.paint(V1, t.band(t.z, D - .02, .05))
    t.paint(t.ramp(v, [(0, V0), (1, V1)]), under * 1.0)


def face(t):
    x, z = t.wx / U, (t.wz - HC[2]) / U
    wash(t, z, [(-.5, P0), (-.1, P2), (.4, '#fffaf0')], V0, .30)
    f = (x, z, smoothstep(-t.n[:, 1], .0, .2))
    s = lambda p, w, sd=0, dry=.4: stroke(t, [(a_ * U, b_ * U) for a_, b_ in p], w * U, (t.wx, t.wz - HC[2], f[2]), seed=sd, dry=dry)
    for q in (1, -1):
        t.paint(INK, s([(q * .10, .165), (q * .17, .192), (q * .25, .180)], .066, 3, .35) * .92)          # brows as thumbprints of ink, high on the brow
        t.paint(INK, s([(q * .085, -.045), (q * .20, .012), (q * .345, .050)], .036, 5, .2))                # the painted lid
        t.paint(V1, s([(q * .27, .085), (q * .345, .078), (q * .39, .040)], .030, 6, .6) * .9)
        d_ = np.hypot(x - q * .235, (z + .10) * 1.3)
        t.paint(V2, smoothstep(d_, .13, .0) * .22)
    lip = lambda c, h, w: t.soft((h * np.sqrt(np.clip(1 - (x / w) ** 2, 0, 1)) - np.abs(z - c - .035 * np.abs(x))) * U) * f[2]
    t.paint(V1, np.maximum(lip(-.243, .026, .085), lip(-.285, .028, .060))).paint(V0, lip(-.264, .006, .10))
    t.paint(V1, t.soft((.034 - np.hypot(x, (z - .285) * .8)) * U) * f[2])                                   # the mark on the brow
    cr = [(.10, .46), (.155, .30), (.12, .17), (.205, .05), (.175, -.09), (.26, -.20), (.24, -.34)]
    d_, _ = t._way(x * U, z * U, [(a_ * U, b_ * U) for a_, b_ in cr], False, 1)
    e_, _ = t._way(x * U, z * U, [(a_ * U, b_ * U) for a_, b_ in ((.175, -.09), (.07, -.13), (.03, -.20))], False, 1)
    gold(t, np.maximum(t.soft(.0062 - d_), t.soft(.0048 - e_)) * f[2])


def hairp(t):
    a, h = t.x, t.z                                                         # radians from the face, metres below the parting
    x = a * .36
    wash(t, h, [(0, N0), (.35, INK), (1.0, N0), (1.35, N1)], INK, .35)
    n = t.noise(.020, 3, 2, on=(x, 0 * x, h), stretch=(1, 1, 14))
    t.paint(N3, smoothstep(n, .30, .8) * (.10 + .34 * t.band(h, .30 + .03 * np.sin(a * 9), .10, .06) + .20 * t.band(h, .95, .16, .10)))
    f = np.abs(((a * 3.2) % 1) - .5) * 2
    t.shade(.6, smoothstep(f, .86, 1.0), INK).raise_(.008, (1 - f ** 2) * smoothstep(h, .1, .3))
    k = t.band(h, .800, .075) * (np.abs(a) > 1.75)                           # a sleeve of white paper ties it
    t.paint(P2, k).raise_(.010, k).paint(V1, (t.band(h, .766, .012) + t.band(h, .834, .012)) * (np.abs(a) > 1.75))
    t.paint(INK, (t.y > .5) * 1.0)


# ---------------------------------------------------------------- the robes
m.brushes = {ROBE: robe, SKO: outer, SKI: inner_robe, OBI: obi, MASK: face}
m.shell(lambda c: lo(c.headless, 138.5 - c.z + .30 * c.ax, hi(c.z - 92, -9 + 0 * c.z), (.80 - c.up) * 29 + 99 * (c.arm < 0), hi(c.trunk, c.arm) + 2), .055, ROBE, None, relax=14, sink=.05)
m.belt(105.0, .80, .15, OBI, None, thick=.06, mat='cloth')
m.skirt(101, 4.08, .34, pleats=8, deep=.030, off=.05, col=SKI, trim=None, inside=P0, line=False, nb=10, prefix='si', seg=60)
long_ = lambda a: .985 + .10 * smoothstep(abs(a), 1.6, 2.9)
m.skirt(103, 4.16, 1.45, hem=long_, gap=2 * GAP, pleats=9, deep=.050, off=.13, col=SKO, trim=None, inside=V1, line=False, nb=10, prefix='so', seg=84)
m.sleeve(sleeve, drop=2.25, wide=.36)
kb = m.torso(np.array([pi]), 106.0, np.array([.34 * U]))[0]                  # the knot of the sash, a pillow of brocade
knot = block((.92 * U, .30 * U, .74 * U), bevel=.09 * U, seg=3).use('cloth')
knot.sharp = 180
c_ = kb.copy()


def knotp(t, c_=c_):                                                      # c_ is used again further down
    wash(t, t.wz, [(c_[2] - .1, V0), (c_[2] + .1, V1)], V0)
    brocade(t, t.wx, t.wz, .13, 1., V0, .55)
    k = t.soft(.105 - np.hypot(t.wx, t.wz - c_[2])) * (t.n[:, 1] > .3)
    t.paint(V1, k); crest(t, 0, c_[2], .092, 'back', col=P2)


m.add(knot.move(*kb).brush(knotp), 'spine')
F = m.mask((P1, P2), '#ffc04e', None, slant=.30, holes=.72, lower=139.6, upper=162.5, side=1.22, keel=.050, muzzle=.012, jaw=.40)
F._wear[-1]['col'] = MASK

# ---- the hair: one sheet from the parting over the skull and down
na, nr = 78, 19
a = np.linspace(-pi, pi, na, endpoint=False)
aa = np.abs(a)
e_end = np.where(aa < 1.0, .62 - .10 * aa, 0) * (1 - smoothstep(aa, .98, 1.10)) + 0
fall = np.interp(aa, [0, 1.02, 1.12, 1.50, 1.62, 2.1, pi], [0, 0, 1.42, 1.42, 2.30, 2.60, 2.70]) * U
HB_ = m.chain('lock', [HC + A(0, .44, -.15) * U, HC + A(0, .60, -1.10) * U, HC + A(0, .76, -1.85) * U, HC + A(0, .88, -2.7) * U], 'chest')
m.soft.append(dict(bones=HB_, w=.36, gain=.9, amp=1.6, phase=.6, most=42))
R0 = .50 * U


def hair_pt(o):
    P, depth = np.zeros((nr, na, 3)), np.zeros((nr, na))
    for j in range(na):
        arc_ = R0 * (pi / 2 - e_end[j]); tot = arc_ + fall[j]
        for i, q in enumerate(np.linspace(0, 1, nr) ** 1.0):
            s = q * tot
            el = pi / 2 - min(s, arc_) / R0
            r = (R0 + .012 * U * cos(a[j] * 20) - o) * max(cos(el), .015)
            dn = max(s - arc_, 0)
            pull = smoothstep(dn / U, .2, 1.4) * smoothstep(aa[j], 1.3, 2.0)                      # gathered at the back
            x = r * sin(a[j]) * (1.0 - .34 * pull) * .98
            y = -r * cos(a[j]) * (1.04 if aa[j] > 1.6 else 1.0) + .05 * U + pull * (.15 + .13 * dn / U) * U
            if 1.08 < aa[j] < 1.58:
                y += -.02 * U * dn / U; x += np.sign(a[j]) * .06 * dn
            P[i, j] = HC + A(x, y, .04 * U + (R0 * 1.03 - o) * sin(el) - dn)
            depth[i, j] = s
    return P, depth


P0_, dep = hair_pt(0); P1_, _ = hair_pt(.030 * U)
g = sheet(P0_, P1_, True, mat='hair')
g.p0 = np.vstack([np.stack([np.tile(a, nr), np.full(nr * na, float(k)), dep.ravel()], 1) for k in (0, 1)])
dn = np.tile(np.maximum(dep - R0 * (pi / 2 - e_end)[None], 0).ravel(), 2) / U
bk = smoothstep(np.tile(np.tile(aa, nr), 2), 1.45, 1.75)
hw = 1 - smoothstep(dn, .10, .95)
kk = np.clip((dn - .35) / .80, 0, 3)
w = {'head': hw, 'chest': (1 - hw) * (1 - bk)}
for i, b in enumerate(HB_):
    lo_ = 1 if i == 0 else smoothstep(kk, i - .5, i + .5)
    hi_ = smoothstep(kk, i + .5, i + 1.5) if i < 2 else 0
    w[b] = (1 - hw) * bk * lo_ * (1 - hi_)
t_ = sum(w.values()); g.w = ('map', {b: v / t_ for b, v in w.items()}, 0)
m.add(g.brush(hairp))
tt = np.linspace(-1.15, 1.15, 17)                                           # a comb like a young moon
cb = np.vstack([np.stack([.34 * sin(tt), .34 * cos(tt) - .16], 1), np.stack([.30 * sin(tt[::-1]) * .92, .22 * cos(tt[::-1]) - .13], 1)]) * U
comb = extrude(cb, .035 * U, .010 * U).rot(-18, 0, 0).move(*(HC + A(0, -.20, .44) * U)).use('metal')
m.add(comb.brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'head')

bow_ = [ball((.30 * U, .10 * U, .17 * U), 18, 10).rot(0, q * 16, 0).move(*(HC + A(q * .27, .46, .30) * U)) for q in (1, -1)] + [ball((.10 * U, .12 * U, .10 * U), 12, 8).move(*(HC + A(0, .47, .27) * U))]
bow_ = bow_[0] + bow_[1] + bow_[2]                                           # a red bow at the back of the head, for the table to see
bow_.p0 = bow_.v.copy()
m.add(bow_.use('cloth').brush(lambda t: (wash(t, t.wz, [(HC[2] + .1 * U, V0), (HC[2] + .4 * U, V1)], V0), t.paint(P2, t.band(np.abs(t.wx), .46 * U, .05 * U)))), 'head')

# ---------------------------------------------------------------- the blade: black, with an edge of light
gr = m.grip[-1][0]; side = np.cross(ax, pn)
B = lambda x, z, y=0.0: gr + side * x + pn * y + ax * z
m.add(tube([B(0, -.24), B(0, .0), B(0, .20)], [(.026, .032)] * 3, 14, 5, sharp=180, up=side).use('cloth').brush(lambda t: (wash(t, t.z, [(0, V0), (.4, V1)], V0), t.paint(P1, t.soft(.013 - np.abs(((t.z / .075) % 1) - .5) * .075 - np.abs(t.x) * .45)))), 'hand.R')
m.add(turned([(0, -.012), (.062, -.012), (.070, 0), (.062, .012), (0, .012)], 26, 2, 'metal').scale(1, 1.25, 1).aim(B(0, .215), ax, side).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'hand.R')
q = np.linspace(0, 1, 30); LB = 1.62
BP_ = np.array([B(-.20 * k ** 2.0, .225 + LB * k) for k in q])
bw_ = np.interp(q, [0, .1, .9, 1], [.034, .032, .026, .002])
g = sweep(BP_, pn, bw_, np.interp(q, [0, .92, 1], [.011, .008, .001]), 0, 10).use('metal')


def blade(t):
    v = t.x / .034
    s = np.sign(EDGE)
    t.paint(t.ramp(v * s, [(-1, INK), (.1, N0), (.42, N1)]))
    w_ = .50 + .10 * np.sin(t.z * 21) + .05 * np.sin(t.z * 47)
    t.paint(t.ramp(v * s, [(.3, N3), (.8, '#eef2ff')]), t.soft((v * s - w_) * .034, .002))


EDGE = 1.0 if np.dot(g.v[np.argmax(g.u * (np.abs(g.t - .5) < .05))] - BP_[15], side) > 0 else -1.0
m.add(g.brush(blade), 'hand.R')
TIP = BP_[-1]

# ---------------------------------------------------------------- effects: ink, and the moon that is not there
END = A(0, -3.55, 1.25)
MID, REACH = A(0, -1.88, 1.42), 1.95                                      # she is the middle of the stroke, and it is as long as arm and blade
fx_bone(m, 'fx_cut', MID)
for r_, w_, a_, c_, al_ in ((REACH, .85, 88, ('#ffffff', N3, N1), 1.), (REACH * .78, .10, 70, (N3, N1, INK), .8)):
    m.add(crescent(r_, -a_, a_, w_, c_, 40, al_).aim(MID, unit(A(.05, .0, 1)), FRONT * -1), 'fx_cut')
fx_cut(m, 'fx_cut2', END + A(0, .25, .05), unit(A(.70, -.2, .60)), A(0, -1, .2), 1.45, .30, 78, (N3, N2, N0), .8)
fx_drops(m, 'fx_drops', END, 13, 1.15, .065)
fx_mist(m, 'fx_fog', (0, 0, .12), 1.25, 8, 2, (N1, N2, N3), .5, .14)
fx_moon(m, 'fx_moon', A(0, 1.05, 1.95), A(0, -1, .1), 1.12, .75)
fx_moon(m, 'fx_ward', A(0, -1.05, 1.30), A(0, -1, .15), .92, .62)

# ---------------------------------------------------------------- moves
BR, BL = (-.9, .5, -.5), (.9, .5, -.5)


def pose(p, at, along, palm, left=None, lpole=BL, pole=BR):
    m.hold(p, -1, at, along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


def ready(b=0.0):
    p = m.stand(1, -14, 1.0, 14, .5)
    p['chest'] = (p['chest'][0] - 2 - 1.2 * b, *p['chest'][1:]); p['head'] = (4 - b, *p['head'][1:])
    return pose(p, A(-.80, -.26, 1.22 + .010 * b), (-.42, -.62, -.66), (.7, -.5, .1), A(.72, -.40, 1.28 + .012 * b), (1, .2, -.8))


m.stance(ready())
m.play('idle', 96, {0: ready(), 48: ready(1.0)}, m.blink({}, 36, 78), m.hang, loop=True, step=3)
HIT = 29
# She draws: low, the blade hidden behind her hip, a long slide, and then one level stroke from her left to her right, right through him. The ink of it stands in the air for a moment.
LP = (-.6, -.8, -.4)
SHEATH = lambda t=0.: pose(m.fight(1, .62 + .05 * t, .95, 46 + 6 * t, 13 + 3 * t, (0, (.10 + .04 * t) / U)), A(.34, .06 + .05 * t, 1.08 - .02 * t), (.52, .84, -.10), (-.8, .5, .1), A(.42, -.20, 1.10), pole=LP)
SLIDE = pose(m.fight(1, .70, .95, 50, 18, (0, -.80 / U)), A(.36, -.86, 1.10), (.60, .78, -.06), (-.8, .5, .1), A(.44, -1.12, 1.12), pole=LP)
OUT_ = pose(m.fight(-1, .60, 1.10, 40, 19, (0, -1.35 / U)), A(.34, -1.92, 1.26), (.90, -.42, .04), (-.35, -.35, -.85), A(.52, -1.20, 1.16), pole=(-.7, -.2, -.7))
THRU = pose(m.fight(-1, .64, 1.20, 26, 20, (0, -1.68 / U)), A(-.12, -2.40, 1.38), (.05, -1, .03), (.1, .0, -1), A(.62, -1.42, 1.20))
WIDE_ = pose(m.fight(-1, .66, 1.20, 4, 20, (0, -1.72 / U)), A(-.76, -2.02, 1.40), (-.93, -.34, .05), (.0, -.1, -1), A(.60, -1.55, 1.18))
OVER = pose(m.fight(-1, .66, 1.20, -14, 18, (0, -1.74 / U)), A(-.86, -1.62, 1.38), (-.78, .62, .12), (0, -.2, -1), A(.52, -1.72, 1.10))
FLICK = pose(m.fight(-1, .52, 1.10, 6, 10, (0, -1.60 / U)), A(-.84, -1.75, 1.10), (-.55, -.42, -.72), (.6, -.5, -.3), A(.50, -1.62, 1.12))
BACK = pose(m.fight(1, .25, .8, 18, 4, (0, -.6 / U)), A(-.72, -.75, 1.22), (-.45, -.55, -.66), (.7, -.5, .1), A(.44, -1.05, 1.28))
K = m.blink({}, 12)
show(K, 'fx_cut', (HIT - 3, (.55, .55, 1), (0, 0, 0), (0, 0, 105)), (HIT - 1, (.92, .92, 1), (0, 0, 0), (0, 0, 48)), (HIT + 1, 1.0, (0, 0, 0), (0, 0, 6)), (HIT + 6, 1.03, (0, 0, 0), (0, 0, -30)), (HIT + 12, (1.06, 1.06, .8), (0, -.05, 0), (0, 0, -44)), (HIT + 17, (1.02, .30, .3), (0, -.1, 0), (0, 0, -50)))
show(K, 'fx_drops', (HIT, .2, (.5, .4, 0)), (HIT + 5, 1.0, (.1, .1, 0)), (HIT + 11, 1.15, (-.15, 0, -.35)), (HIT + 15, (1.1, .1, 1.1), (-.2, 0, -.9)))
m.play('attack', 74, {11: SHEATH(), 21: SHEATH(1.), 25: SLIDE, HIT - 2: OUT_, HIT: THRU, HIT + 4: WIDE_, HIT + 9: OVER, HIT + 14: OVER, HIT + 21: FLICK, HIT + 33: BACK}, K, m.hang, step=1, hit=HIT)
W_ = lambda y=.05, d=.35: pose(m.fight(1, d, .9, 26, 8, (0, y / U)), A(-.16, -.62 + y, 1.42), (.80, -.10, .42), (.1, -1, 0), A(.40, -.60 + y, 1.62), (1, -.1, -.5))
K = m.blink({}, 28)
show(K, 'fx_ward', (9, .3, (0, .3, 0)), (15, 1.0, (0, 0, 0)), (27, .97), (31, 1.08), (38, 1.0), (46, 1.0), (54, 0))
show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (56, 0, (0, 0, 0), (0, 0, 150)))
m.play('defend', 66, {12: W_(), 26: W_(), 30: W_(.22, .50), 38: W_(), 46: W_()}, K, m.hang, guard=(12, 47))
# Arrival: she kneels in the mist before a pale moon, rises, and the moon goes out behind her.


def kneel(b=1.0):
    p = m.stand(1, 0, .8, 0, .4)
    p['hips'] = dict(rot=(8 * b, 0, 0), loc=(0, .10, -2.05 * U)); p['spine'] = (10 * b, 0, 0); p['chest'] = (8 * b, 0, 0); p['neck'] = (10 * b, 0, 0); p['head'] = (12 * b, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.16, -.42, an), (.15, -1, .3), 6)
    m.place(p, 'leg.R', (-.16, .62, an + .16), (-.1, -1, -.8), quat((52, 0, -4)))
    return pose(p, A(-.44, -.38, .84), (.10, -.98, -.10), (.2, .1, -1), A(.30, -.52, .72))


K = {f_: {'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))} for f_, v in ((0, .08), (20, .08), (27, 1), (66, 1))}
show(K, 'fx_moon', (1, .5, (0, 0, -.6)), (12, 1.0, (0, 0, -.2)), (30, 1.04, (0, 0, 0)), (44, .9, (0, 0, .1)), (54, 0, (0, .2, .1)))
show(K, 'fx_fog', (1, .4), (14, 1.0, (0, 0, 0), (0, 0, 40)), (34, 1.15, (0, 0, 0), (0, 0, 90)), (52, 0, (0, 0, .1), (0, 0, 140)))
show(K, 'fx_cut2', (30, .4, (0, 2.6, .1)), (34, 1.0, (0, 2.6, .1)), (39, 1.06, (0, 2.6, .1)), (44, 0, (0, 2.6, .1)))
m.play('summon', 66, {0: kneel(), 14: kneel(1.1), 28: pose(m.stand(1, -8, .9, 8, .5), A(-.50, -.46, 1.30), (-.10, -.55, .80), (.8, -.4, .1), A(.30, -.50, 1.20)), 34: pose(m.fight(1, .25, .9, 20, 4), A(-.78, -.36, 1.30), (-.84, -.50, -.10), (.1, -.2, -1), A(.50, -.40, 1.40)),
                       46: pose(m.fight(1, .20, .9, 18, 2), A(-.76, -.34, 1.22), (-.70, -.55, -.35), (.3, -.3, -1), A(.42, -.45, 1.34))}, K, m.hang)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=4, zoom=1.0), ao_tint='#2a2850', soft=1)
