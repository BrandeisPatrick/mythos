"""Alarin, the wing form of the hero. One idea: two wings taller than he is, folded round him like a cloak; when he opens them, the sky is his."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *

m = Hero('alarin', 'Alarin, Wing Form', 'wing', H=2.4, level=6, atk=2400, defense=1900, reach=3.2,
         build=dict(mix=.72, wide=.95, legs=1.17, jaw=.25, heads=8.3, arm=1.0),
         lore='The tower was burning and the stairs were gone. Those who jumped remember only a shadow with four edges, and that the ground came slowly.')
ANG[0], LOD[0] = False, .85
U, P_ = m.U, m.P
MN = ('#081428', '#14305a', '#3a6a9c')                               # midnight
SN = ('#8fb0cf', '#dcebf6', '#ffffff')                               # snow with blue shade
LINE = '#a9d4ea'
m.shoe, m.trim_, m.c2, m.star = MN, SN[1], MN, .55
m.body(hands=(135, 135), thigh=False, out=.27, clasp=1.08, scarf=.0, hand=1.08, slim=.90, yoke=False, wraps=False)
ZN, ZH, ZW, CY = P_['neck'][2], P_['hips'][2], P_['waist'][2], P_['hips'][1]
SH = P_['shoulder'] / U
shade = lambda t, k=.45: t.shade(k, sstep(t.hollow, .2, .85), '#050a1c')


# ---- under the wings: a slim robe of midnight, one pale line down the front
def body(t):
    t.paint(tone3(t, MN)); z = t.wz
    t.paint(LINE, t.soft(.026 * U - np.abs(np.abs(t.wx) - .14 * U)) * (t.wy < 0)); s_ = t.band(z, ZW - .10 * U, .40 * U)
    t.paint(tone3(t, SN), s_).raise_(.012, s_); shade(t)


def robe(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH - z) / ZH, 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, MN[1]), (.5, MN[1]), (1, MN[0])])); t.shade(.4, sstep(-np.cos(a * 7), .25, 1.), '#050a1c')
    t.paint(LINE, t.soft(.026 * U - np.abs(np.abs(t.wx) - .14 * U)) * (t.wy < CY)); t.paint(tone3(t, SN), t.soft(.70 * U - z) * t.soft(z - .44 * U)); t.paint(MN[0], ~out * 1.); shade(t)


def sleeve(t, S, nm, q):
    t.paint(tone3(t, MN)); t.paint(tone3(t, SN), t.soft((S.v - .86) * S.L) * float(nm == 'fore')); t.paint(MN[0], 1 - S.out); shade(t)


m.coat_(body, robe, sleeve, length=4.75, flare=.26, off=.34, prefix='rb', pleats=7, cuff=.10, deep=.03)


def plume(t, x, z, L, W, on, tip=1.):
    """A wing as a painter sees it: small round feathers on the arm, a row of middle ones, long blades that end in midnight."""
    v = np.clip(z / L, 0, 1)
    t.paint(t.ramp(v, [(0, SN[1]), (.30, SN[2]), (.55, SN[1]), (.72, '#7fa6cc'), (.86, MN[2]), (1, MN[1])]))
    for w, e0, e1, a0 in ((.34, .86, 1.05, .40), (.36, .56, .66, .24)):          # long feathers first, the middle row over them
        k = x / (w * U) + (.5 if a0 < .3 else 0); i = np.floor(k); f = k - i - .5
        end = (e0 + (e1 - e0) * np.abs(np.sin(i * 1.7 + 1))) * L - 1.1 * w * U * np.abs(f) ** 2.2 * 2
        below = t.soft(end - z) * t.soft(z - a0 * L)
        if a0 < .3:
            t.shade(.75, on * t.soft(z - end) * np.exp(-np.maximum(z - end, 0) / (.16 * U)) * (z < .80 * L), '#12386a')
            t.paint(t.ramp(v, [(0, SN[2]), (.45, SN[1]), (.66, '#8fb6d8')]), on * below)
        t.shade(.55, on * below * sstep(np.abs(f), .38, .50), '#0c2a58').raise_(-.006, on * below * sstep(np.abs(f), .40, .50))
        t.paint(SN[2] if a0 < .3 else LINE, on * below * t.soft((.030 - np.abs(f)) * w * U) * .8)
        t.light(.18, on * below * np.exp(-((f + .22) / .10) ** 2))
    r, sh, id_ = t.scales(x, -z, .30 * U, 1.25, 3)
    k = on * (1 - sstep(z, .25 * L, .31 * L))
    t.paint(t.ramp(id_, [(0, SN[1]), (1, SN[2])]), k); t.shade(.60, sh * k, '#2a5a90').raise_(.010, r * k)


# ---- the folded wings: from a peak above each shoulder down to the ground, open by a hand's breadth in front
TOP = SH[2] + 1.25


def fold(q):
    def fn(u, v):
        a = pi - (u + 1) / 2 * (pi - .50)                            # u -1 = the spine, 1 = the edge in front
        pk = np.exp(-((a - 1.15) / .52) ** 2)                        # the bent wrist of the wing stands up at the side
        r = 1.24 + .34 * sin(pi * np.clip(v * 1.15, 0, 1)) * (1 - .3 * v) + .78 * v ** 1.5 + .16 * pk * (1 - v)
        r = r * (1 - .42 * (1 - v) ** 4 * (1 - pk)) + .17 * np.exp(-((v - .10) / .10) ** 2) * sstep(a, 1.5, 2.1)
        top = SH[2] + .28 + (TOP - SH[2]) * pk
        hem = .20 + 1.05 * np.maximum((a - 2.0) / 1.14, 0) ** 1.5 + .30 * np.exp(-((a - .5) / .35) ** 2) + .13 * np.abs(np.cos(u * 13.5))
        return np.stack([q * sin(a) * r * 1.02, P_['chest'][1] / U + .16 - cos(a) * r * np.where(cos(a) < 0, 1.04, .84), top + (hem - top) * v ** .96], -1) * U
    return fn


def fold_art(t, S):
    plume(t, S.x, S.z, S.L, 0, np.ones(len(S.x)))
    t.light(.35, np.exp(-S.z / (.10 * U)), '#ffffff'); t.shade(.30, sstep(S.u, .5, -1.) * .8, '#12386a')
    t.paint(tone3(t, MN), 1 - S.out); t.paint(MN[2], (1 - S.out) * t.soft(.03 * U - np.abs(((S.x / (.34 * U)) % 1 - .5) * .34 * U)) * .5); shade(t, .4)


CL = {}
for q, n in ((1, '.L'), (-1, '.R')):
    g = slate(outward(fold(q), (q, 0, 0)), 34, 20, .06 * U, fold_art, bevel=.03, sharp=180, us=np.linspace(-1, 1, 33))
    piv = A(q * .55, P_['chest'][1] / U + .75, SH[2] - .1) * U
    m.shell_('ar_wing' + n, 'chest', g, at=piv, frm=A(q * 1.9, 1.0, .8) * m.H, away=(q, .2, 0)); CL['ar_wing' + n] = q

# ---- the guard: a second pair of feathers grows over the first and closes in front, one great snow bud
def bud(q):
    f0 = fold(q)

    def fn(u, v):
        a = pi - (u + 1) / 2 * (pi + .10)
        pk = np.exp(-((a - .95) / .60) ** 2)
        r = 1.52 + .34 * sin(pi * np.clip(v * 1.15, 0, 1)) + .78 * v ** 1.5 - .20 * (1 - v) ** 3
        top = SH[2] + .42 + 1.02 * pk
        hem = .16 + .62 * np.maximum((a - 2.0) / 1.14, 0) ** 1.5 + .12 * np.abs(np.cos(u * 11.5))
        return np.stack([q * sin(a) * r * 1.04, P_['chest'][1] / U + .10 - cos(a) * r * np.where(cos(a) < 0, 1.04, 1.02) - (.05 if q > 0 else 0) * np.exp(-(a / .3) ** 2), top + (hem - top) * v ** .96], -1) * U
    return fn


for q, n in ((1, '.L'), (-1, '.R')):
    b = 'fx_bud' + n; pv = A(0, P_['chest'][1] / U + .1, .1) * U; m.bone(b, pv, pv + A(0, 0, .4) * U, 'chest')
    m.add(slate(outward(bud(q), (q, 0, 0)), 26, 14, .05 * U, fold_art, bevel=.03, sharp=180, us=np.linspace(-1, 1, 25)), b)

# ---- the same wings, open: hidden until he flies
def saw(*w):
    o = [(0, .20), (.12, w[0] * .92)]
    for i, a in enumerate((.36, .55, .71, .85)):
        o += [(a, w[i]), (a + .03, w[i + 1])]
    return o + [(.95, w[4] * .6), (1, .012)]


ANG[0] = True
for q, n in ((1, '.L'), (-1, '.R')):
    BK = A(0, P_['chest'][1] / U + .70, SH[2] - .25)
    P = (BK + np.array([(.20, .05, .0), (1.45, .30, 1.10), (3.05, .75, 1.75), (5.2, 1.60, 2.0)]) * [q, 1, 1]) * U
    lead, trail = [(a, b * U) for a, b in ((0, .20), (.22, .34), (.6, .26), (1, .012))], [(a, 2.15 * b * U) for a, b in saw(.98, .82, .62, .42, .22)]
    g = blade(P, A(-.35 * q, .60, .72), trail if q > 0 else lead, lead if q > 0 else trail, th=.06 * U, cup=-.10, ridge=.06 * U, nu=10, nv=28)

    def open_art(t, g=g, q=q):
        S = Sheet(t, g); back = np.maximum(-S.x if q < 0 else S.x, 0) * 1.; back = np.where((S.x if q > 0 else -S.x) > 0, np.abs(S.x), 0)
        plume(t, S.z, back * 1.0 + .12 * U, 1.9 * U, 0, np.ones(len(S.x))); t.light(.3, np.exp(-S.d / (.07 * U)), '#ffffff'); shade(t, .3)
    b = 'fx_open' + n; m.bone(b, P[0], P[0] + A(q, .2, .3) * .3 * U, 'chest'); m.add(g.brush(open_art), b)
ANG[0] = False

# ---- the head: a smooth pale helm whose brow runs out into a short beak of shadow
def cap(u, v):
    au = np.abs(u); phi = 13 + 34 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .16 * np.exp(-((v - .02) / .05) ** 2) * (1 - .6 * au) + .05 * np.maximum(1 - au / .12, 0)


def cap_art(t, S):
    r, sh, id_ = t.scales(S.x, S.z * -1, .20 * U, 1.2, 5); k = sstep(S.v, .30, .45); t.shade(.35, sh * k, '#4a78a8').raise_(.006, r * k)
    t.paint(tone3(t, MN), t.soft(.055 * U - np.abs(S.x)) * t.soft(S.d - .07 * U))


m.cap_(cap, m.plate(SN, trim=MN[1], tw=.045, art=cap_art), nu=22, nv=16)
m._grow2 = []
m.lines_(); m.ward_(1.7); m.hit_ring(R=.9, c=('#ffffff', '#6f9ccc'))


def swing(k):
    """live(): k(f) 0 = folded, 1 = open (the open pair takes over), below 0 = drawn closer round him."""
    def live(a, f):
        x = k(f); y = float(sstep(x, .35, .75))
        for n, q in CL.items():
            a._set(n, quat((-10 * max(x, 0), 0, (46 if x > 0 else 0) * q * x)), None, max(1 - y, .001))
        w = float(sstep(-x, .15, 1.))
        for q, n in ((1, '.L'), (-1, '.R')):
            a._set('fx_bud' + n, quat((0, 0, -q * 24 * (1 - w))), None, max(w, .00001))
            fl = math.sin(f * .42) * 9 * y * (x < .97)
            a._set('fx_open' + n, quat((0, q * ((1 - x) * 40 + fl), 0)), None, max(y, .00001))
    return live


def ready(b=0.):
    """He stands under his wings like a closed gate; only the face and the heart look out."""
    p = m.fight(-1, .01 + .012 * b, .62, 32, -2 + .8 * b)
    for q, n in ((1, 'arm.L'), (-1, 'arm.R')):
        s_ = m._D(p, 'chest') @ Vector(P_['shoulder'] * [q, 1, 1]); m.place(p, n, Vector((0, 0, 0)) + (m._D(p, 'chest') @ Vector(P_['chest'])) + Vector((q * .20, -.98, -1.02 + .02 * b)) * U, (q * .55, -.15, -1), quat((0, 0, q * -40)))
    p['head'] = (1, 0, -18)
    return p


READY = ready(); m.stance(READY)
m.play('idle', 120, {0: READY, 60: ready(1)}, live=swing(lambda f: .035 * sin(2 * pi * f / 120)), loop=True, step=3)


def air(at, high, turn, lean, right, left, arms, rf=60, lf=60, head=0):
    p = m.fight(-1, .0, 1, turn, lean, (at[0], at[1]))
    p['hips'] = dict(rot=(lean, 0, turn * .6), loc=(at[0] * U, at[1] * U, high * U)); p['spine'] = (0, 0, turn * .2); p['chest'] = (-lean * .10, 0, turn * .2)
    p['neck'] = (-lean * .35 + head, 0, 0); p['head'] = (-lean * .40 + head, 0, -turn * .5)
    hp = m._D(p, 'hips')
    for n, q, o, w in (('leg.R', -1, right, rf), ('leg.L', 1, left, lf)):
        m.place(p, n, hp @ Vector(P_['thigh'] * [q, 1, 1]) + Vector(o) * U, (q * .3, -1, .3), quat((w, 0, 0)))
    c = m._D(p, 'chest') @ Vector(P_['chest'])
    for n, q, o in (('arm.R', -1, arms[0]), ('arm.L', 1, arms[1])):
        m.place(p, n, c + Vector(o) * U, (q, .3, .3))
    return p


# ---- attack: the cloak opens, one beat lifts him, he comes down like a falcon
K, HIT = {}, 36
SINK = m.fight(-1, .30, .85, 30, 10)
RISE = air((0, -.4), 1.6, 16, 2, (-.10, -.20, -3.2), (.15, .25, -3.2), ((-1.4, .1, -.4), (1.4, .1, -.4)), 30, 35)
TURN = air((0, -1.6), 2.5, 8, 40, (-.10, 1.95, -2.5), (.12, 2.1, -2.4), ((-.9, .4, -.9), (.9, .4, -.9)), 60, 65)
DIVE = air((0, -5.5), .75, 0, 66, (-.12, 3.0, -1.2), (.14, 3.05, -1.3), ((-.28, -2.0, -.55), (.28, -2.0, -.55)), 80, 80, -8)
PULL = air((0, -7.0), .55, 6, 30, (-.15, 1.6, -2.7), (.2, 1.8, -2.6), ((-1.3, -.4, -.3), (1.3, -.4, -.3)), 50, 55)
LAND = m.fight(-1, .45, .95, 34, 10, (0, -5.6))
BACK = m.fight(-1, .06, .7, 30, 0, (0, -2.2))
fk = lambda f: float(pchip([0, 5, 13, 24, HIT, 44, 56, 68, 80], [0, -.1, 1., .98, .95, 1., .9, 0, 0], f))
tp = tuple(A(0, -8.8, 4.0) * U)
show(K, 'fx_hit', (HIT, .35, tp), (HIT + 5, .9, tp), (HIT + 10, 1.1, tp), (HIT + 13, .7, tp)); m.ring_floor(K, 11, 1.3, (0, 0, 0), 14)
m.play('attack', 80, {8: SINK, 17: RISE, 26: TURN, HIT: DIVE, 42: PULL, 52: LAND, 66: BACK}, K, swing(fk), step=1, hit=HIT)

# ---- defend: he draws the wings shut before him
K, GA, GB = {}, 13, 46
SHUT = {}
for b in (0., 1.):
    p = ready(b * 1.5); p['neck'] = (6 + 3 * b, 0, 0); SHUT[len(SHUT)] = p
sk = lambda f: float(-1. * sstep(f, 2, GA) * (1 - sstep(f, GB, 58)))
at = tuple(A(0, -2.4, 4.4) * U)
show(K, 'fx_ward', (GA - 1, .3, at, (0, 0, 0)), (GA + 5, 1.0, at), (30, 1.05, at), (GB, 1.0, at), (GB + 5, .3, at))
m.play('defend', 60, {GA: SHUT[0], 27: SHUT[0], 30: SHUT[1], 36: SHUT[0], GB: SHUT[0]}, K, swing(sk), step=2, guard=(GA, GB))

K = m.unfold({}, 18, 38)
m.entrance(L=80, order=['ar_crest', 'ar_wing.L', 'ar_wing.R'], first=28, stag=7, fly=20, keys=K)
m.defeat(L=62, stag=3)
m.make(dict(clip='idle', frame=0, yaw=24, pitch=-5, zoom=1.05, fov=32))
