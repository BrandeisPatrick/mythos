"""Alarin, the wing form of the hero: the cape has become four hard wings, held in a V."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero import *

m = Hero('alarin', 'Alarin, Wing Form', 'wing', H=2.2, level=6, atk=2400, defense=1900, reach=3.2,
         lore='The tower was burning and the stairs were gone. Those who jumped remember only a shadow with four edges, and that the ground came slowly.')
U = m.U
m.body(hands=(120, 120))
TIP = ('#b7c9dc', '#f2fbff', '#ffffff')
BK = A(0, m.P['chest'][1] / U + .62, m.P['shoulder'][2] / U - .42)


UPP, LOW = (.92, .74, .56, .38, .20), (.70, .56, .42, .29, .16)


def wing_art(low):
    """Three rows of long feathers, painted, that follow the blade; the rims white, one line of light along the leading edge."""
    lac = lacquer(m, both=True, tip=TIP, tw=.075, line=False)

    def art(t, S):
        lac(t, S)
        lead = S.x                                                   # over 0: the leading edge
        w = np.maximum(-lead, 0) / U
        k = np.array(LOW if low else UPP)
        for i in range(4):                                           # the feathers lie over each other: from each step a cut runs back towards the root
            on = t.soft((S.v - .10 - .05 * i) * S.L) * t.soft((STEP[i] + .012 - S.v) * S.L) * t.soft(S.d - .02 * U)
            y = 1.22 * k[i + 1] * (1 - .55 * np.clip((STEP[i] - S.v) / .5, 0, 1))
            t.shade(.42, on * t.soft((w - y) * U) * np.exp(-np.maximum(w - y, 0) / .13), HOLLOW)
            cut(t, on * t.soft((.024 - np.abs(w - y)) * U), .008, .7)
        l = t.band(S.d, .165 * U, .065 * U) * (lead > 0); t.paint(MAG, l)
        q = S.v * S.L
        e = emblem('wing', lead / (.30 * U), (q - .19 * S.L) / (.30 * U)) * .30 * U if not low else np.full(len(lead), -1.)
        t.paint(WHITE_L, t.soft(e) * 0)
    return art


# ---- upper and lower pair: hard blades, faces turned to the back and up, tips forward a little
FOLD = {}
LEAD = [(0, .14), (.22, .26), (.6, .20), (1, .012)]
STEP = (.36, .55, .71, .85)


def saw(*w):
    """The trailing edge: great feathers, each ends in a step."""
    o = [(0, .16), (.12, w[0] * .90)]
    for i, a in enumerate(STEP):
        o += [(a, w[i]), (a + .03, w[i + 1])]
    return o + [(.95, w[4] * .60), (1, .012)]


for q, n in ((1, '.L'), (-1, '.R')):
    for nm, pts, wr, wl_, nr in (
            ('ar_wingA', [(.16, .0, .0), (.92, .16, .66), (2.05, .42, 1.06), (3.30, .90, 1.30)], LEAD, saw(*UPP), (-.42, .52, .74)),
            ('ar_wingB', [(.16, .10, -.30), (.90, .42, -.30), (1.75, .82, -.42), (2.65, 1.25, -.36)], LEAD, saw(*LOW), (-.10, .62, .78))):
        P = (BK + np.array(pts) * [q, 1, 1] * 1.28) * U
        k = lambda w: [(a, b * U) for a, b in w]
        r_, l_ = k([(a, b * 1.22) for a, b in wr]), k([(a, b * 1.22) for a, b in wl_])
        g = blade(P, A(nr[0] * q, nr[1], nr[2]), l_ if q > 0 else r_, r_ if q > 0 else l_, th=.055 * U, cup=-.10, ridge=.06 * U, nu=10, nv=34)
        fn_ = wing_art(nm[-1] == 'B')

        def art(t, g=g, fn_=fn_, q=q):
            S = Sheet(t, g); S.x = -S.x if q > 0 else S.x
            fn_(t, S)
        g.brush(art)
        m.shell_(nm + n, 'chest', g, at=P[0], frm=A(q * 1.8, 1.2, 1.0 if nm[-1] == 'A' else .2) * m.H, away=(0, .3, 1))
        FOLD[nm + n] = q
# the clasp of the wings on the back: one plate that carries all four
pl = pod([(-.62 * U, .10 * U, .05 * U), (-.35 * U, .30 * U, .10 * U), (.10 * U, .38 * U, .13 * U), (.34 * U, .22 * U, .09 * U)], 24, 2.2, 4, .03 * U)


def back(t):
    t.paint(tone3(t, m.c2)); r = np.hypot(t.x, t.z + .08 * U)
    t.paint(BLACK, t.soft(.27 * U - r)); t.paint(MAG, t.band(r, .27 * U, .05 * U)); t.paint(WHITE_L, t.soft(emblem('wing', -t.x / (.22 * U), (t.z + .08 * U) / (.22 * U)) * .22 * U) * (t.y > 0))


m.shell_('ar_back', 'chest', pl.move(*(BK * U + A(0, -.05, -.05) * U)), back, frm=A(0, 1.9, .5) * m.H, away=(0, 1, 0))

# ---- a cowl shell with two short wings at the temples, set back; light breast and shins
def cap(u, v):
    au = np.abs(u)
    phi = 24 + 34 * sstep(au, .0, .5) * (1 - v) - 24 * sstep(au, .60, .95) * (1 - v) + 140 * v
    az, el = m.over(u * (1.16 - .30 * v), phi)
    return az, el, .070 + .07 * sstep(.24 - au, 0, .22) * (1 - .3 * v)


m.cap_(cap, lacquer(m, line=False, tw=.08), nu=20, nv=16)
for q, n in ((1, '.L'), (-1, '.R')):
    P = np.array([m.hd(q * 1.15, .02, .07), m.hd(q * 1.50, .28, .13), m.hd(q * 1.95, .42, .30), m.hd(q * 2.35, .52, .62)])
    m.shell_('ar_crest', 'head', blade(P, (q, 0, .1), [(0, .06 * U), (.35, .19 * U), (.7, .15 * U), (1, .01 * U)], th=.04 * U, ridge=.03 * U, nu=6, nv=12, art=lacquer(m, both=True, tip=TIP, line=False, tw=.05)))

    def shin(u, v, n=n):
        au = np.abs(u); t0 = -.20 + .40 * au ** 1.1; t1 = 1.0 - .22 * au
        return m.limb_('shin' + n, u * 3.05, t0 + (t1 - t0) * v, (.135 + .06 * np.exp(-((v - .04) / .12) ** 2)) * U)
    m.shell_('ar_shin' + n, 'shin' + n, slate(outward(shin, FRONT), 14, 14, .045 * U, lacquer(m, tw=.07), bevel=.07), frm=A(q * 1.4, -1.0, .1) * m.H, away=FRONT)
    c = m.P['shoulder'] * [q, 1, 1] / U
    P = c + np.array([(-.34 * q, -.12, .34), (q * .16, -.10, .50), (q * .66, -.02, .34), (q * 1.12, .08, -.10)])
    m.shell_('ar_sho' + n, 'upper' + n, blade(P * U, (q * .55, 0, 1), [(0, .10 * U), (.35, .54 * U), (.7, .44 * U), (1, .02 * U)], th=.05 * U, cup=.5, ridge=.05 * U, nu=8, nv=12, art=lacquer(m, tw=.08, line=False)), frm=A(q * 1.7, .3, .8) * m.H, away=(q * .6, 0, 1))


def breast(u, v):
    au = np.abs(u)
    z = 118 - 2.0 * au + (100 + 13.0 * au ** 1.1 - 118 + 2.0 * au) * v
    return m._chest(u * 1.30, z, (.10 + .03 * sin(pi * v)) * U)


m.shell_('ar_breast', 'chest', slate(outward(breast, FRONT), 18, 12, .05 * U, lacquer(m, tw=.08), bevel=.07), frm=A(0, -1.7, .2) * m.H, away=FRONT)
m.lines_(); m.hit_ring(R=.9, c=('#d8fffb', '#1fc3d0'))

HANDS = ((1.15, -.35, -.75), (-1.00, -.95, -.25))
ready = lambda b=0.: m.guardpose(b, .60, 1.44, 34, 5, hands=HANDS)
READY = ready(); m.stance(READY)


def beat(k):
    """live(): k(f) 0 = the V of his rest, 1 = folded back along the body, below 0 = opened further."""
    def live(a, f):
        x = k(f)
        for nm, q in FOLD.items():
            up = nm[7] == 'A'
            a._set(nm, quat((38 * x if up else 20 * x, (74 if up else 44) * q * x, -46 * q * x if up else -30 * q * x)))
    return live


br = lambda L, amp=.05, c=1: (lambda f: amp * sin(2 * pi * c * f / L))
m.play('idle', 96, {0: READY, 48: ready(1)}, live=beat(br(96)), loop=True, step=3)


def air(at, high, turn, lean, right, left, arms, rf=60, lf=60, head=0):
    p = m.fight(-1, .0, 1, turn, lean, (at[0], at[1]))
    p['hips'] = dict(rot=(lean, 0, turn * .6), loc=(at[0] * U, at[1] * U, high * U)); p['spine'] = (0, 0, turn * .2); p['chest'] = (-lean * .10, 0, turn * .2)
    p['neck'] = (-lean * .35 + head, 0, 0); p['head'] = (-lean * .40 + head, 0, -turn * .5)
    hp = m._D(p, 'hips')
    for n, q, o, w in (('leg.R', -1, right, rf), ('leg.L', 1, left, lf)):
        m.place(p, n, hp @ Vector(m.P['thigh'] * [q, 1, 1]) + Vector(o) * U, (q * .3, -1, .3), quat((w, 0, 0)))
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    for n, q, o in (('arm.R', -1, arms[0]), ('arm.L', 1, arms[1])):
        m.place(p, n, c + Vector(o) * U, (q, .3, .3))
    return p


# ---- attack: one beat of the wings lifts him, he folds them and dives; close above the ground they open again
K, HIT = {}, 34
SINK = m.guardpose(0, .60, 1.1, 34, 14, hands=((1.3, .5, -.5), (-1.3, .45, -.4)))
RISE = air((0, -.4), 1.55, 16, 4, (-.10, -.25, -3.0), (.15, .35, -2.9), ((-1.5, .2, .55), (1.5, .2, .55)), 30, 35)
TURN = air((0, -1.6), 2.45, 8, 46, (-.10, .9, -2.7), (.12, 1.7, -2.3), ((-.9, .5, -.2), (.9, .5, -.2)), 60, 65)
DIVE = air((0, -5.5), .55, 0, 78, (-.12, 2.9, .15), (.14, 3.0, -.25), ((-.28, -2.2, -.35), (.28, -2.2, -.35)), 80, 80, -8)
PULL = air((0, -7.0), .45, 6, 50, (-.15, 1.9, -1.9), (.2, 2.4, -1.4), ((-1.4, -.5, .1), (1.4, -.5, .1)), 60, 70)
LAND = m.fight(-1, .60, 1.15, 34, 14, (0, -5.6))
BACK = m.fight(-1, .10, .9, 30, 2, (0, -2.2))
fk = lambda f: float(pchip([0, 7, 12, 17, 22, 28, HIT, 39, 46, 58, 78], [0, -.30, .30, -.12, .30, 1., 1., -.25, -.10, .15, 0], f))
tp = tuple(A(0, -8.9, 4.0) * U)
show(K, 'fx_hit', (HIT, .35, tp), (HIT + 5, .9, tp), (HIT + 10, 1.1, tp), (HIT + 13, .7, tp))
m.ring_floor(K, 9, 1.2, (0, 0, 0), 14)
m.play('attack', 78, {8: SINK, 16: RISE, 24: TURN, HIT: DIVE, 40: PULL, 50: LAND, 64: BACK}, K, beat(fk), step=1, hit=HIT)

# ---- defend: the wings come round and close before him like four doors
K, GA, GB = {}, 13, 46


def close_(p, b=0.):
    c = m._D(p, 'chest') @ Vector(m.P['chest'])
    m.place(p, 'arm.R', c + Vector((.10, -1.0, .30 - b)) * U, (-1, .1, -.6)); m.place(p, 'arm.L', c + Vector((-.05, -1.15, -.05 - b)) * U, (1, .1, -.6)); return p


CL = close_(m.fight(-1, .52, 1.12, 12, 10)); CL2 = close_(m.fight(-1, .58, 1.12, 12, 13, (0, .14)))
KW = lambda f: float(sstep(f, 3, GA) * (1 - sstep(f, GB, 60)))


def doors(a, f):
    k = KW(f)
    if k <= 0:
        return beat(lambda f: 0)(a, f)
    b = .10 * math.exp(-((f - 30) / 2.4) ** 2)
    c = np.array(a.at('chest', m.P['chest']))
    for nm, q in FOLD.items():
        up = nm[7] == 'A'
        # each wing hangs from a point beside the shoulder, tip down and inwards, its face to the rival
        r = m.ar[nm]; P0 = np.array(r['tip'] - r['c']); d0 = unit(P0); n0 = unit(r['face'] - d0 * (r['face'] @ d0))
        d1 = unit(A(-q * (.10 if up else .02), -.10, -1)) if up else unit(A(q * .16, -.14, -1)); f1 = unit(A(q * (.10 if up else .42), -1, .1)); n1 = unit(f1 - d1 * (f1 @ d1))
        M = lambda x, y: Matrix([list(x), list(y), list(np.cross(x, y))]).transposed()
        W = (M(d1, n1) @ M(d0, n0).transposed()).to_quaternion()
        m.carry(a, nm, k, c + A(q * (.42 if up else 1.02), (-1.55 if up else -1.25) + b, 1.45 if up else 1.0) * U, W)


for nm, q in FOLD.items():
    V = m.ar[nm]['v'][0]; c = m.ar[nm]['c']
    m.ar[nm]['tip'] = V[np.argmax(np.linalg.norm(V - c, axis=1))]
    up = nm[7] == 'A'; m.ar[nm]['face'] = A(*((-.42 * q, .52, .74) if up else (-.10 * q, .62, .78)))
m.play('defend', 62, {GA: CL, 27: CL, 30: CL2, 36: CL, GB: CL}, K, doors, step=2, guard=(GA, GB))

m.entrance(order=['ar_shin.L', 'ar_shin.R', 'ar_breast', 'ar_sho.L', 'ar_sho.R', 'ar_crest', 'ar_back', 'ar_wingB.L', 'ar_wingB.R', 'ar_wingA.L', 'ar_wingA.R'], stag=3)
m.defeat(L=62)
m.make(dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=.98))
