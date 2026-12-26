"""Sigrune, Rune Fencer: a duellist mage. A convex fencing mask of gold mesh, set in a great crescent that opens to one side; silver hair combed back into a long braid;
a split coat of violet whose front is turned back to show an embroidered lining; a half cape in three tiers over the left shoulder; a braided cord, tall ivory gauntlets;
and a rapier whose guard is a ring of runes that turns by itself.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _h
from mathutils.bvhtree import BVHTree as Tree


class Fencer(Human):
    """The card has a pose of its own: card() below defines the clip 'card' after the export."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        return super().pose(clip, frame)


m = Fencer('sigrune', 'Sigrune, Rune Fencer', H=1.80, heads=7.6, build='f', attribute='LIGHT', type='Spellcaster', level=4, atk=1900, defense=1000, range='melee', reach=3.2,
           deck='Magician', role='small', accent='#ffe08a',
           lore='She signs every duel in the air before it is fought, and the signature has never needed correcting. Behind the golden mesh, they say, the eyes are already reading your name.')
U = m.U
m.budget = 120000
V0, V1, V2, V3 = '#38207f', '#6338c4', '#8b5fe8', '#c8b0ff'            # violet cloth, deep to light
I0, I1, I2 = '#c9bbe6', '#f2ebff', '#ffffff'                            # ivory with a breath of lilac
S0, S1, S2 = '#8f83b8', '#d6cdf0', '#ffffff'                            # silver hair
F0, F1, F2 = '#a8741f', '#f0bd4c', '#ffe9a6'
LIT, WHT = '#ffe08a', '#fff8dc'
SIDES = ((1, '.L'), (-1, '.R'))
RING = np.linspace(0, 2 * pi, 41)                                        # an open ring whose ends meet: no closed thin cords, the light model nicks them


# ---------------------------------------------------------------- helpers
def lighter(n0, share, least=60):
    """Thin the parts added since n0; weights are taken over from the nearest old points."""
    for g in m.parts[n0:]:
        old, w, n = g.v.copy(), g.w, sum(len(q) - 2 for q in g.f)
        g.decimate(max(least, int(n * share)))
        if w[0] == 'map' and len(g.v) != len(old):
            kd = KDTree(len(old))
            for i, p in enumerate(old):
                kd.insert(p, i)
            kd.balance()
            I = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.asarray(v)[I] for b, v in w[1].items()}, 0)


def carry(g, src):
    """Give g the weights of the nearest points of a part that is already there."""
    kd = KDTree(len(src.v))
    for i, p in enumerate(src.v):
        kd.insert(p, i)
    kd.balance()
    I = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.asarray(v)[I] for b, v in src.w[1].items()}, 0) if src.w[0] == 'map' else src.w
    return m.add(g)


def rope(P, r, turns, k=10, cols=(F0, F1, F2), up=UP):
    """A cord laid of two strands."""
    P = np.asarray(P, float); n = max(len(P), int(turns * 7)); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); r = np.broadcast_to(np.asarray(r, float), len(P))
    x = np.linspace(0, d[-1], n); P, r = np.stack([np.interp(x, d, P[:, c]) for c in range(3)], 1), np.interp(x, d, r)
    T, S, N = frame_along(P, up)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    r = np.broadcast_to(np.asarray(r, float), len(P)); a = np.arange(k) * 2 * pi / k
    w = np.abs(cos(a)) ** .8
    g = rings([P[i] + np.outer((.62 + .42 * w) * r[i] * cos(a - 2 * pi * turns * d[i]), S[i]) + np.outer((.62 + .42 * w) * r[i] * sin(a - 2 * pi * turns * d[i]), N[i]) for i in range(len(P))], True)
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.concatenate([np.tile(w, len(P)), [1, 1]]))
    return g.use('metal')


def tassel(o, L, r, bone, col=(F0, F1, F2)):
    """A gold tassel that hangs from o."""
    g = lathe([(.0, .02), (.55, 0), (.75, -.16), (.50, -.30), (.62, -.36), (.88, -.62), (1.0, -.96), (.86, -1.0), (0, -.97)], 20, 2, 180)
    a = np.arctan2(g.v[:, 1], g.v[:, 0]); z = g.v[:, 2]
    g.v[:, :2] *= (1 + .10 * cos(10 * a) * smoothstep(-z, .34, .6))[:, None]
    g.col[:, :3] = ramp([(0, col[0]), (.5, col[1]), (1, col[2])], np.clip(.55 + .30 * cos(10 * a) - .25 * smoothstep(-z, .8, .2), 0, 1))
    g.v = g.v * [r, r, L] + o
    return m.add(g.use('metal'), bone)


def stretch(W_, n):
    """Weights along a line, brought to n places."""
    W_ = np.asarray(W_, float); a, b = np.linspace(0, 1, len(W_)), np.linspace(0, 1, n)
    return np.stack([np.interp(b, a, W_[:, c]) for c in range(W_.shape[1])], 1)


def stone(at, r, bone=None, cols=('#3a1c86', '#c9a6ff')):
    p, n, w = at
    for g in (ring(r * 1.14, r * .26, 22, 7, sharp=180).paint(GOLD).use('metal'), ball((r, r, r * .66), 16, 9).grad(*cols, 'y').use('gem')):
        g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT)
        m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


# Her own signs: strokes in a unit square, drawn with one or two lines and a moon.
arc_ = lambda cx, cy, r, a0, a1, n=9: [(cx + r * cos(math.radians(a)), cy + r * sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
GLYPH = [
    [arc_(0, .22, .36, 90, 450, 13), [(0, -.14), (0, -.95)], [(-.34, -.55), (.34, -.55)], arc_(0, .92, .32, 200, 340, 6)],
    [[(0, .62), (.46, 0), (0, -.62), (-.46, 0), (0, .62)], [(0, -.95), (0, .95)]],
    [arc_(0, .42, .50, 180, 360, 9), [(0, .92), (0, -.92)], [(-.30, -.92), (.30, -.92)]],
    [[(-.48, .85), (.48, .85), (-.48, -.85), (.48, -.85), (-.48, .85)], [(-.56, 0), (-.22, 0)], [(.22, 0), (.56, 0)]],
    [[(0, .95), (0, -.95)], [(-.48, .30), (0, .72), (.48, .30)], [(-.48, -.22), (0, .20), (.48, -.22)], [(-.48, -.74), (0, -.32), (.48, -.74)]],
    [arc_(-.80, 0, .80, 62, -62, 9), arc_(.80, 0, .80, 118, 242, 9), [(-.50, 0), (.50, 0)]],
    [arc_(0, .1, .70, 50, 310, 13), arc_(.24, .1, .42, 75, 285, 9), [(.10, .1), (.72, .1)]],
    [arc_(0, .50, .40, 0, 180, 7), arc_(0, -.50, .40, 180, 360, 7), [(-.40, .50), (.40, -.50)], [(.40, .50), (-.40, -.50)]]]


def glyph(i, fn, r, col=GOLD, mat='metal', sides=4, bone=None, n=None):
    """Sign i laid on a surface: fn(x, y) -> point, normal. -> parts"""
    out = []
    for s in GLYPH[i % len(GLYPH)]:
        q = np.array(s if len(s) > 3 else spline(np.array([(x, y, 0) for x, y in s], float), 1 if len(s) > 2 else 4)[:, :2])
        P, N = zip(*[fn(x, y) for x, y in q])
        k = np.linspace(0, 1, len(P))
        out.append(cord(np.array(P), np.array(N), r * np.minimum(1, .55 + 3 * np.minimum(k, 1 - k)), .7, False, None, col, sides, mat))
    return out


# ---------------------------------------------------------------- the woman
m.hands(left=38, right=232, spread=.35)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit('#4a3490', lines=False)

# ---- the mask: a convex mesh of gold over the dark, two lights behind it
helm_ = _h._helm_shape(m, keel=.055, muzzle=.075, wide=1.0, brow=.01, top=.50, jaw=.20)
NM = 40
p_, q_ = np.meshgrid(np.linspace(-1, 1, NM + 1), np.linspace(-1, 1, NM + 1), indexing='ij')
X = (p_ + q_) / 2; Y = (q_ - p_) / 2                                     # the grid runs along the wires
X, Y = X * 1.0, Y * 1.0
rr = np.maximum(np.abs(X) + np.abs(Y), 1e-6) / np.maximum(np.hypot(X, Y), 1e-6)      # the square becomes a disc
AZ, EL = X * rr * 1.14, Y * rr * 1.02 - .10
D = helm_(AZ.ravel(), EL.ravel())
i_, j_ = np.meshgrid(np.arange(NM + 1), np.arange(NM + 1), indexing='ij')
wire = np.maximum((i_ % 4 == 0), (j_ % 4 == 0)).ravel() * 1.0
Dn = unit(D.mean(0) - m.HC)
nr = D - (m.HC + A(0, .12, 0) * U); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
D = D + nr * (.030 + .016 * wire)[:, None] * U
ix = np.arange((NM + 1) ** 2).reshape(NM + 1, NM + 1)
g = Geo(D, [(ix[i, j], ix[i, j + 1], ix[i + 1, j + 1], ix[i + 1, j]) for i in range(NM) for j in range(NM)], mat='cloth', sharp=180)
if (g.normals() * nr).sum() < 0:
    g.f = [x[::-1] for x in g.f]
rim_ = smoothstep(np.hypot(X, Y).ravel() * rr.ravel(), .80, 1.0)
g.col[:, :3] = np.where(wire[:, None] > .5, ramp([(0, F2), (1, F1)], rim_), ramp([(0, '#5b35a8'), (1, '#2a165c')], rim_))
m.add(g, 'head')
t = np.linspace(0, 2 * pi, 53)                                           # its rolled frame
P = helm_(1.15 * sin(t), 1.03 * cos(t) - .10)
N = P - m.HC
m.add(cord(P + N * .10, N, .058 * U, 1, False, None, F1, 9, 'metal'), 'head')


def on_mask(x, z):
    x, z = np.asarray(x, float) / U, np.asarray(z, float) / U
    el = np.arcsin(np.clip(z / .50, -.98, .98))
    return helm_(np.arcsin(np.clip(x / (.435 * np.maximum(cos(el), .2)), -.98, .98)), el)


for q, n in ((1, '.L'), (-1, '.R')):
    c = on_mask(q * .19 * U, -.01 * U)
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    a = np.linspace(0, 2 * pi, 26, endpoint=False)
    ex, ez = cos(a) * .118, np.where(sin(a) > 0, .55, 1.0) * sin(a) * .048 * (1 - .45 * cos(a))
    for k, cc, l in ((1.20, '#c8862a', .052), (.92, LIT, .062), (.52, '#ffffff', .072)):
        o = np.stack([q * (.195 + ex * k), .000 + ez * k + .46 * ex * k], 1) * U
        g = onto(flat(o, .006 * U, .003 * U, 2), on_mask, l * U); g.sharp = 180
        m.add(g.paint(cc).use('glow:' + ('#ffffff' if k < .6 else LIT)), 'eye' + n)
m.bone('shout', m.HC, m.HC + A(0, 0, .08 * U), 'head')

# ---- the crescent: a great moon of gold round the head, open to her right
CR = quat((0, -14, 0)).to_matrix()
CC = m.HC + A(.02, .02, .03) * U
MOON = lambda th, r: CC + (np.outer(cos(th), np.array(CR @ Vector((1, 0, 0)))) + np.outer(sin(th), np.array(CR @ Vector((0, 0, 1))))) * np.asarray(r).reshape(-1, 1) * U
th = np.radians(np.linspace(-116, 146, 46))
k = np.linspace(0, 1, 46)
wd = .235 * sin(pi * k) ** .72 + .010
R0 = .665 + .14 * smoothstep(k, .55, 1) + wd * .55
g = sweep(MOON(th, R0), FRONT, wd * U, np.maximum(.052 * sin(pi * k) ** .5, .012) * U, 0, 16, .030 * U * sin(pi * k), True, .8)
g.col[:, :3] = ramp([(0, F0), (.45, F1), (1, F2)], np.clip(.45 + .45 * np.abs(g.u) + .15 * g.t, 0, 1))
m.add(g.use('metal'), 'head')
for face, off in ((FRONT, .074), (-FRONT, .074)):                        # enamel laid into both sides, with her signs in it
    kk = np.linspace(.12, .88, 34); t_ = np.radians(-116 + 262 * kk)
    w_ = (.235 * sin(pi * kk) ** .72 + .010) * .66
    r_ = .665 + .14 * smoothstep(kk, .55, 1) + (.235 * sin(pi * kk) ** .72 + .010) * .55
    g = sweep(MOON(t_, r_) + face * off * U, face, w_ * U * np.minimum(1, .15 + 7 * np.minimum(np.linspace(0, 1, 34), 1 - np.linspace(0, 1, 34))), .016 * U, 0, 12)
    g.col[:, :3] = ramp([(0, V0), (.6, V1), (1, V2)], np.clip(.9 - np.abs(g.u) * .8, 0, 1))
    m.add(g.use('cloth'), 'head')
    for j, x in enumerate((.26, .38, .50, .62, .74)):
        th0, r0 = math.radians(-116 + 262 * x), .665 + .14 * float(smoothstep(x, .55, 1)) + (.235 * math.sin(pi * x) ** .72 + .010) * .55
        c = MOON(np.array([th0]), [r0])[0] + face * (off + .030) * U
        o_ = unit(c - CC - FRONT * ((c - CC) @ FRONT)); s_ = np.cross(o_, face)
        for g in glyph(j, lambda a, b: (c + (s_ * a + o_ * b) * .088 * U, face), .013 * U, F2):
            m.add(g, 'head')
for x in (.04, .96):                                                     # round tips
    c = MOON(np.radians([-116 + 262 * x]), [.665 + .14 * float(smoothstep(x, .55, 1)) + .05])[0]
    m.add(ball(.055 * U, 14, 9).move(*c).paint(F2).use('metal'), 'head')
o = m.HC + A(.47, .0, -.02) * U
stone((o, unit(A(1, -.25, 0)), None), .085 * U, 'head')

# ---- silver hair, combed back in strands, and one long braid
aa = np.linspace(-pi, pi, 48, endpoint=False)
HAIR = (S0, S1, S2)
g = rings([m.scalp(aa, 1.0 * (m.hairline(aa) * 1.05) * q, .014 * U) for q in np.linspace(.03, 1.02, 11)], True)
m.add(g.paint(tuple(mix(S0, S1, .3))).use('hair').surface('hair'), 'head')
n0 = len(m.parts)
for i, a in enumerate(np.linspace(-pi, pi, 22, endpoint=False) + pi / 22):
    q = np.linspace(.98, .0, 10)                                        # every lock runs from the brow over the crown to the knot behind
    front = m.scalp(np.full(10, a), m.hairline(a) * q, .0)
    back = m.scalp(np.full(10, pi), .95, 0.0)
    w = (1 - q / .98) ** 1.5
    d = front * (1 - w)[:, None] + back * w[:, None] - m.HC
    P = m.HC + d / np.linalg.norm(d, axis=1, keepdims=True) * np.maximum(np.linalg.norm(m.scalp(np.full(10, a), m.hairline(a) * q, .05 * U) - m.HC, axis=1), .47 * U)[:, None] * (1 + .05 * sin(pi * w))[:, None]
    m.add(lock(P, P - m.HC, .30 * U, .050 * U, HAIR, 5, i, .36, .85, .9), 'head')
lighter(n0, .78)
kn = m.scalp(np.array(pi), .95, .06 * U)
p = np.array([kn, kn + A(.02, .16, -.10) * U, kn + A(.06, .30, -.60) * U, kn + A(.10, .44, -1.25) * U, kn + A(.04, .72, -1.95) * U, kn + A(.10, .90, -2.60) * U, kn + A(.06, 1.02, -3.05) * U])
f = spline(p, 8)
C = m.chain('braid', [f[0], f[len(f) // 4], f[len(f) // 2], f[len(f) * 3 // 4], f[-1]], 'head')
m.soft.append(dict(bones=C, w=.42, amp=2.0, gain=.45, phase=1, most=15))
n0 = len(m.parts)
for g in braid(p, A(0, 1, .1), .165 * U, HAIR, 2, 5, 3, .16):
    m._hang(g, C, p)
lighter(n0, .46)
for x in (.06, .84):
    i = int(x * (len(f) - 1)); T = unit(f[i + 1] - f[i - 1])
    g = lathe([(.10, -.07), (.165, -.075), (.185, 0), (.165, .075), (.10, .07)], 24, 2, 180).scale(U * (1.1 if x < .5 else .72)).aim(f[i], T, FRONT).paint(F1).use('metal')
    m._hang(g, C, p)

# ---------------------------------------------------------------- the doublet: violet, with an ivory breast, six gold frogs
bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8.5, 0) ** 1.3
vio = lambda t: ramp([(0, V0), (.5, V1), (1, V2)], np.clip(t, 0, 1))
m.shell(lambda c: lo(c.z - 90, bust(c), hi(c.trunk, 96 - c.z) + 2), .036, lambda c: vio((c.z - 92) / 38 + .10 * cos(c.x * .5)), None, mat='cloth', relax=10)
m.shell(lambda c: lo(3.6 + .30 * np.maximum(c.z - 102, 0) - .034 * np.maximum(c.z - 117, 0) ** 2 - c.ax, bust(c) - 1.2, c.z - 98, -c.y + 1), .072, lambda c: ramp([(0, '#20104e'), (1, '#3c2288')], (c.z - 98) / 28), None, mat='cloth', relax=14)
for s_ in (1, -1):                                                       # braid along the edge of the breast
    z = np.linspace(99.5, 128.0, 20)
    x = s_ * (3.6 + .30 * np.maximum(z - 102, 0) - .034 * np.maximum(z - 117, 0) ** 2)
    h = [m.spot(a, b) for a, b in zip(x, z)]
    P, N, W_ = (np.array([q[i] for q in h]) for i in range(3))
    g = rope(P + N * .078 * U, .030 * U, 9, 8, up=FRONT); W_ = stretch(W_, (len(g.v) - 2) // 8)
    m._put(g, np.vstack([np.repeat(W_, 8, 0), W_[:1], W_[-1:]]))
for k in range(5):
    z = 122.6 - 4.5 * k; x = 6.2 - .75 * k
    m.draw([(-x, z + .9), (-x * .55, z - .3), (0, z), (x * .55, z - .3), (x, z + .9)], off=.094, r=.014, taper=False)
    for s_ in (1, 0, -1):
        o, nn, w = m.spot(s_ * x, z + .9 * abs(s_))
        m.stick(ball((.040 * U, .040 * U, .030 * U) if s_ == 0 else (.028 * U, .028 * U, .020 * U), 12, 7).move(0, 0, .105 * U).paint(F1 if s_ else F2).use('metal'), (o, nn, w))

# ---- the collar: high, open in front, violet outside, embroidered ivory inside
cz = m.M(A(0, 0, 1.352))[2]
YN = m.P['neck'][1]


def collar(u, v, off=0.0):
    """u -1..1 from one front edge round the back to the other, v up."""
    a = 2.62 * u
    r = .30 + .10 * v + .20 * v ** 2 * np.abs(u) ** 3 + off
    tall = .74 + .20 * cos(a) - .10 * np.abs(u) ** 4
    return A(0, YN + .02 * U, cz) + np.stack([1.10 * r * sin(a), r * cos(a) * 1.0, tall * v - .05 * (1 - v) * np.abs(u)], -1) * U


u, v = np.linspace(-1, 1, 53), np.linspace(0, 1, 8)
for off, col in ((.022, None), (-.022, I1)):
    g = Geo(np.array([collar(u, np.full(53, x), off) for x in v]).reshape(-1, 3), [(i * 53 + j, i * 53 + j + 1, (i + 1) * 53 + j + 1, (i + 1) * 53 + j) for i in range(7) for j in range(52)], mat='cloth', sharp=180)
    ce = g.v - A(0, YN, 0); ce[:, 2] = 0
    if ((g.normals() * ce).sum() > 0) != (off > 0):
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = vio(np.repeat(v, 53) * .8 + .2) if off > 0 else ramp([(0, I0), (1, I2)], np.repeat(v, 53))
    w = smoothstep(np.repeat(v, 53), 0, .5)
    g.w = ('map', {'chest': 1 - .35 * w, 'neck': .35 * w}, 0)
    OUT = m.add(g)
P = np.vstack([collar(np.full(7, -1.0), v[:7]), collar(u, np.ones(53)), collar(np.full(7, 1.0), v[:7][::-1])])
N = P - A(0, YN, 0); N[:, 2] = .3 * U
carry(cord(P, N, .036 * U, 1, False, None, F1, 8, 'metal'), OUT)
for j, x in enumerate(np.linspace(-.80, .80, 6)):                        # signs outside
    def fn(a, b, x=x):
        c = collar(np.array(x + a * .052), np.array(.52 + b * .24), .040); n_ = c - collar(np.array(x + a * .052), np.array(.52 + b * .24), .0)
        return c, unit(n_)
    for g in glyph(j + 2, fn, .012 * U, F1):
        carry(g, OUT)
a = np.linspace(0, 2 * pi, 41)                                           # a soft stock at the throat, two folds
for z, r, w in ((1.405, .245, .070), (1.378, .275, .075)):
    P = m.P['neck'] * [0, 1, 0] + A(0, 0, m.M(A(0, 0, z))[2]) + np.stack([1.06 * r * sin(a + pi), -r * cos(a + pi), 0 * a], 1) * U
    m.add(cord(P, np.stack([sin(a + pi), -cos(a + pi), 0 * a], 1), w * U, .9, False, None, I1, 9, 'cloth'), 'neck')
stone((m.P['neck'] * [0, 1, 0] + A(0, -.335 * U, m.M(A(0, 0, 1.368))[2]), unit(A(0, -1, .1)), None), .075 * U, 'chest')

# ---- sleeves, tall gauntlets
m.shell(lambda c: lo((c.up - .02) * 29, (1.03 - c.up) * 29, c.arm + 3), .036, lambda c: vio(1 - .7 * c.up), None, mat='cloth', relax=5)
m.shell(lambda c: lo((c.fo + .03) * 24, (.60 - c.fo) * 24, c.arm), .034, lambda c: vio(.35 + .3 * c.fo), None, mat='cloth', relax=5)
m.shell(lambda c: lo((c.fo - .16) * 24, (1.05 - c.fo) * 24, c.arm), .046, lambda c: ramp([(0, I2), (.5, I1), (1, I0)], c.fo), None, mat='bone', relax=5, lift=lambda c: .115 * smoothstep(c.fo, .66, .18))


def around(name, t, off, n=41, start=0.0, wave=None):
    """Points, normals and weights of a ring round a limb; t = place along it (a number, or a function of the angle)."""
    q = 1 if name[-1] == 'L' else -1
    part = 'leg' if name[:2] in ('th', 'sh') else 'arm'
    x, y = [m.J[k] * [q, 1, 1] for k in m.LIMB[name[:-2]]]
    d = unit(y - x); f_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f_) * q
    P, N, W_ = [], [], []
    for b in np.linspace(0, 2 * pi, n) + start:
        r_ = f_ * cos(b) + sd * sin(b)
        c_ = x + (y - x) * (t(b) if callable(t) else t)
        h = m._ray(c_, r_, part) if part == 'leg' else m._ray(c_ + r_ * .10, -r_, part)
        h = h or m._ray(c_, r_, 'all')
        P.append(h[0] + r_ * off * U); N.append(r_); W_.append(h[2])
    P, N, W_ = np.array(P), np.array(N), np.array(W_)
    for _ in range(2):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    P[0] = P[-1] = (P[1] + P[-2]) / 2
    return P, N, W_


def hoop(name, t, off, r, col=F1, mat='metal', twist=0, start=pi):
    P, N, W_ = around(name, t, off, start=start)
    if twist:
        g = rope(P, r * U, twist, 8, up=P[0] - P.mean(0)); k = 8; W_ = stretch(W_, (len(g.v) - 2) // 8)
    else:
        g = cord(P, N, r * U, 1, False, None, col, 8, mat); k = 8
    m._put(g, np.vstack([np.repeat(W_, k, 0), W_[:1], W_[-1:]]))


for q_, n_ in SIDES:
    hoop('fore' + n_, .15, .165, .034)
    hoop('fore' + n_, .30, .122, .015)
    hoop('fore' + n_, 1.02, .058, .024)
    for j, (b0, t0) in enumerate(((pi * .5 * 1, .62), (pi, .62), (-.2, .62))):       # a sign on every side of the gauntlet
        x, y = [m.J[k] * [q_, 1, 1] for k in ('elbow', 'wrist')]
        d = unit(y - x); f_ = unit(FRONT - d * (FRONT @ d)); sd = np.cross(d, f_) * q_
        def fn(a, b, b0=b0, t0=t0):
            bb = b0 + a * .30; tt = t0 - b * .17
            r_ = f_ * cos(bb) + sd * sin(bb)
            h = m._ray(x + (y - x) * tt + r_ * .10, -r_, 'arm')
            return h[0] + r_ * (.060 + .115 * float(smoothstep(tt, .66, .18))) * U, r_
        for g in glyph(j + 3 * (q_ > 0), fn, .012 * U, V1, 'gem'):
            m.fit(g)
    # shoulder of the coat: a padded roll and a wing of three leaves under it
    n0 = len(m.parts)
    if q_ < 0:                                                           # the sword side: three small plates, one under the other
        ELB = m.P['elbow'] * [-1, 1, 1]; SH_ = m.P['shoulder'] * [-1, 1, 1]
        d = unit(ELB - SH_); o_ = unit(A(-1, 0, .25) - d * (A(-1, 0, .25) @ d)); fr = np.cross(d, o_)
        for k_ in (2, 1, 0):
            xx, yy = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 7))
            an = xx * (1.45 - .10 * k_); tip = 1 - .42 * np.abs(xx) ** 1.7
            al = -.20 + .24 * k_ + (.50 + .02 * k_) * yy * tip
            rd = .295 + .020 * (2 - k_) + .075 * yy - .30 * np.maximum(-(al - .06), 0) ** 1.4 - .025 * k_
            V_ = SH_ + (d[None, None] * al[..., None] + (o_[None, None] * cos(an)[..., None] + fr[None, None] * sin(an)[..., None]) * rd[..., None]) * U
            for off, out in ((.014, 1), (-.014, 0)):
                ra = o_[None, None] * cos(an)[..., None] + fr[None, None] * sin(an)[..., None]
                g = Geo((V_ + ra * off * U).reshape(-1, 3), [(i * 25 + j, i * 25 + j + 1, (i + 1) * 25 + j + 1, (i + 1) * 25 + j) for i in range(6) for j in range(24)], mat='gem' if out else 'cloth', sharp=180)
                if ((g.normals() * ra.reshape(-1, 3)).sum() > 0) != bool(out):
                    g.f = [x[::-1] for x in g.f]
                g.col[:, :3] = ramp([(0, V0), (.5, V1), (1, V2)], .25 + .75 * yy.ravel())
                m.add(g, 'upper.R')
            edge = np.vstack([V_[:, 0][:-1], V_[-1], V_[::-1, -1][1:]]); ra2 = np.vstack([ra[:, 0][:-1], ra[-1], ra[::-1, -1][1:]])
            m.add(cord(edge, ra2, .024 * U, 1, False, None, F1, 8), 'upper.R')
            for g in glyph(k_ + 3, lambda a, b: (SH_ + d * (-.20 + .24 * k_ + .36 - b * .075) * U + (o_ * cos(a * .20) + fr * sin(a * .20)) * (.375 + .020 * (2 - k_) - .025 * k_) * U, o_), .012 * U, F2):
                m.add(g, 'upper.R')
    c = m.P['shoulder'] * [q_, 1, 1]

# ---- breeches and boots
m.shell(lambda c: lo(96 - c.z, (.98 - c.th) * 40, -c.arm - 1), .022, lambda c: ramp([(0, '#3c2288'), (1, '#2a165c')], c.th), None, mat='cloth', relax=6)
n0 = len(m.parts); m.shoes(V0, '#2a1a4e', shaft=None, trim=None); lighter(n0, .45)
m.shell(lambda c: lo((c.sh + .16) * 37, (1.0 - c.sh) * 37, c.leg), .042, lambda c: ramp([(0, V2), (.4, V1), (1, V0)], c.sh), None, mat='gem', relax=8)
for q_, n_ in SIDES:
    hoop('shin' + n_, lambda b: -.16 - .06 * cos(b), .060, .042)
    hoop('shin' + n_, .01, .052, .014)
    hoop('shin' + n_, .90, .054, .020, twist=12)
    x, y = [m.J[k] * [q_, 1, 1] for k in ('knee', 'ankle')]
    def fn(a, b):
        h = m._ray(x + (y - x) * (.20 - b * .13) + FRONT * .0 + A(a * .022, 0, 0), FRONT, 'leg')
        return h[0] + FRONT * .056 * U, FRONT
    for g in glyph(6, fn, .013 * U, F1):
        m.fit(g)
    for k in range(5):                                                   # laced at the side
        P, N, W_ = around('shin' + n_, .40 + .095 * k, .056, 41)
        sl = slice(7, 14)
        z = np.linspace(-1, 1, 7)[:, None] * .030 * U * (UP * (1 if k % 2 else -1))
        g = cord(P[sl] + z, N[sl], .013 * U, 1, False, None, F1, 6)
        m._put(g, np.vstack([np.repeat(W_[sl], 6, 0), W_[sl][:1], W_[sl][-1:]]))

# ---------------------------------------------------------------- the coat: long, split in front, its corners turned back
NB, LEN, FL, GAP = 12, 3.55, .92, .95
for i in range(NB):
    b = 2 * pi * i / NB
    p = m.torso(b, 102, .06 * U); r_ = A(sin(b), -cos(b), 0)
    e = lambda q: p + (r_ * FL * (1 - (1 - q) ** 1.6) - UP * LEN * q) * U
    m.bone(f'sk{i}', e(0), e(.5), 'hips'); m.bone(f'sk{i}b', e(.5), e(1), f'sk{i}')
    m.soft.append(dict(bones=[f'sk{i}', f'sk{i}b'], w=.60, gain=.30, amp=1.3, phase=-b, axis=(cos(b), sin(b), 0), most=24))
m._sk.append(('sk', [2 * pi * i / NB for i in range(NB)], math.degrees(math.atan(FL / LEN)) * .5))
AT = np.linspace(0, 2 * pi, 121)
TOPT = m.torso(AT, 103, .050 * U)


def coat(a, k, off=0.0):
    """A point of the coat: a = angle round her (0 front, + her left), k = 0 waist .. 1 hem."""
    a, k = np.broadcast_arrays(np.asarray(a, float), np.asarray(k, float))
    am = a % (2 * pi)
    top = np.stack([np.interp(am, AT, TOPT[:, c]) for c in range(3)], -1)
    rd = np.stack([sin(a), -cos(a), 0 * a], -1)
    long_ = 1 + .10 * smoothstep(cos(a), .2, -1)                         # a little longer behind
    d = k * long_
    fo = (.17 * cos(9 * a) * smoothstep(-cos(a), -.35, .4) + .030 * cos(14 * a + 1)) * smoothstep(k, .10, .75) * (.4 + .6 * k)
    r = FL * (1 - (1 - np.minimum(k, 1)) ** 1.7) + .07 * smoothstep(k, .02, .12) + fo + off
    return top + rd * (r * U)[..., None] - UP * (d * LEN * U)[..., None]


def coat_n(a, k):
    e = 1e-3
    du, dv = coat(a + e, k) - coat(a - e, k), coat(a, k + e) - coat(a, k - e)
    n = np.cross(dv, du); return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)


def coat_w(a, k):
    f_ = (np.asarray(a) / (2 * pi) * NB) % NB
    j, r_ = f_.astype(int) % NB, f_ % 1
    u_, u2 = smoothstep(k, .02, .36), smoothstep(k, .40, .72)
    w = {'hips': 1 - u_}
    for i in range(NB):
        h = (j == i) * (1 - r_) + ((j + 1) % NB == i) * r_
        w[f'sk{i}'] = u_ * (1 - u2) * h; w[f'sk{i}b'] = u_ * u2 * h
    return w


def sheet(a, k, off, colour, outside=True, mat='cloth'):
    """A piece of the coat from grids of angles and depths."""
    ns = coat_n(a, k)
    V = coat(a, k) + ns * np.broadcast_to(off, a.shape)[..., None] * U
    r_, c_ = a.shape
    g = Geo(V.reshape(-1, 3), [(i * c_ + j, i * c_ + j + 1, (i + 1) * c_ + j + 1, (i + 1) * c_ + j) for i in range(r_ - 1) for j in range(c_ - 1)], mat=mat, sharp=180)
    if ((g.normals() * ns.reshape(-1, 3)).sum() > 0) != outside:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = colour(a.ravel(), k.ravel())
    g.w = ('map', coat_w(a.ravel(), k.ravel()), 0)
    return m.add(g)


def sew(A_, K_, r, off=.020, col=F1, mat='metal', sides=6, tw=0):
    """A line of embroidery on the coat through angles and depths."""
    A_, K_ = np.asarray(A_, float), np.asarray(K_, float)
    N = coat_n(A_, K_); P = coat(A_, K_) + N * off * U
    if tw:
        g = rope(P, r * U, tw, 8, up=N[0]); sides = 8
    else:
        g = cord(P, N, r * U, .85, False, None, col, sides, mat)
    if tw:
        n = (len(g.v) - 2) // 8; x = np.linspace(0, 1, n); y = np.linspace(0, 1, len(A_)); A_, K_ = np.interp(x, y, A_), np.interp(x, y, K_)
    g.w = ('map', coat_w(np.concatenate([np.repeat(A_, sides), A_[[0, -1]]]), np.concatenate([np.repeat(K_, sides), K_[[0, -1]]])), 0)
    m.add(g)


NA = 110
a_ = np.linspace(GAP / 2, 2 * pi - GAP / 2, NA)
ks = np.linspace(0, 1, 14)
AA, KK = np.meshgrid(a_, ks)
fold_ = lambda a: .5 + .5 * cos(9 * a) * smoothstep(-cos(a), -.35, .4)
sheet(AA, KK, .016, lambda a, k: ramp([(0, V0), (.45, V1), (1, V2)], np.clip(.05 + .62 * fold_(a) + .30 * k, 0, 1)) * (1 - .30 * smoothstep(np.abs(k - .905), .050, .035))[:, None])
sheet(AA, KK, -.016, lambda a, k: ramp([(0, I0), (1, I1)], .3 + .7 * k), False)
# the lining turned back over the front corners
WT = lambda k: .10 + .62 * smoothstep(k, .10, 1.0) ** 1.15
for s_ in (1, -1):
    kk = np.linspace(.05, 1.0, 15); uu = np.linspace(0, 1, 9)
    K_, Q_ = np.meshgrid(kk, uu, indexing='ij')
    A_ = GAP / 2 - .012 + Q_ * WT(K_)
    A_ = A_ if s_ > 0 else 2 * pi - A_
    TB = sheet(A_, K_, .046 + .030 * sin(pi * Q_), lambda a, k: ramp([(0, I0), (.4, I1), (1, I2)], .35 + .6 * k))
    side_ = lambda q, k: (GAP / 2 - .012 + q * WT(k)) if s_ > 0 else 2 * pi - (GAP / 2 - .012 + q * WT(k))
    k_ = np.linspace(.05, 1.0, 20)
    sew(side_(np.ones(20), k_), k_, .034, .052, tw=11)                   # a laid cord along the fold
    sew(side_(np.full(20, .80), k_), np.minimum(k_, .95), .011, .070)
    sew(side_(np.linspace(0, 1, 10), np.ones(10)), np.ones(10), .026, .052)
    sew(side_(np.linspace(.04, .80, 9), np.full(9, .95)), np.full(9, .95), .011, .074)
    for j, (k0, sz) in enumerate(((.83, .150), (.64, .115), (.48, .085))):       # signs in violet and gold
        q0 = .42
        def fn(x, y, k0=k0, sz=sz):
            k1 = k0 - y * sz * .52; an = side_(np.array(q0), np.array(k0)) + x * sz * .75 * (1 if s_ > 0 else 1)
            n_ = coat_n(np.array(an), np.array(k1)); return coat(np.array(an), np.array(k1)) + n_ * .084 * U, n_
        for g in glyph(j * 2 + (s_ > 0), fn, (.020, .016, .013)[j] * U, V1 if j % 2 else F1, 'gem' if j % 2 else 'metal'):
            carry(g, TB)
    o = coat(np.array(side_(np.array(1.0), np.array(.62))), np.array(.62)); n_ = coat_n(np.array(side_(np.array(1.0), np.array(.62))), np.array(.62))
    g = ball((.055 * U, .055 * U, .040 * U), 14, 8).aim(o + n_ * .085 * U, n_, UP).paint(F2).use('metal'); carry(g, TB)
# edges, hem, signs round the hem
for s_ in (1, -1):
    e = GAP / 2 if s_ > 0 else 2 * pi - GAP / 2
    sew(np.full(18, e), np.linspace(.0, 1, 18), .024, .0)
hem = np.linspace(GAP / 2 + .70, 2 * pi - GAP / 2 - .70, 76)
sew(np.linspace(GAP / 2, 2 * pi - GAP / 2, 80), np.ones(80), .028, .0)
sew(hem, np.full(76, .952), .013, .022, sides=4); sew(hem, np.full(76, .858), .013, .022, sides=4)
LAST = next(g for g in m.parts if g.mat == 'cloth' and 'sk0' in g.w[1])
for j in range(13):
    a0 = hem[0] + (hem[-1] - hem[0]) * (j + .5) / 13
    def fn(x, y, a0=a0):
        aa_, k1 = np.array(a0 + x * .058), np.array(.905 - y * .034)
        n_ = coat_n(aa_, k1); return coat(aa_, k1) + n_ * .026 * U, n_
    for g in glyph(j, fn, .0125 * U, F2):
        carry(g, LAST)
for a0, hh in ((pi, .0),):                                               # a tall sign climbs the middle of her back
    for j, (k0, sz) in enumerate(((.66, .125), (.44, .095), (.27, .070))):
        def fn(x, y, k0=k0, sz=sz):
            aa_, k1 = np.array(pi + x * sz * 1.5), np.array(k0 - y * sz * .80)
            n_ = coat_n(aa_, k1); return coat(aa_, k1) + n_ * .028 * U, n_
        for g in glyph((7, 1, 4)[j], fn, (.020, .017, .014)[j] * U, F1):
            carry(g, LAST)
for s_ in (1, -1):                                                       # tendrils up the sides
    for a0 in (1.75, 2.45):
        k_ = np.linspace(.82, .30, 14)
        sew(s_ * (a0 + .10 * sin((k_ - .3) * 12)) % (2 * pi), k_, .012, .022)
        for kc, d_ in ((.70, 1), (.55, -1), (.42, 1)):
            t = np.linspace(0, 1.5 * pi, 9); rr_ = .055 * (1 - t / (2.4 * pi))
            ac = a0 + .10 * math.sin((kc - .3) * 12) + d_ * .055
            sew((s_ * (ac - d_ * rr_ * cos(t))) % (2 * pi), kc - .75 * rr_ * sin(t) * .55, .010, .022, sides=5)

# ---- belt, sword hanger, cord
m.belt(102.6, .15, .115, V0, trim=None, tilt=0, thick=.040)
for dz in (-.44, .44):
    P = m.torso(RING + pi, 102.6 + dz * .15 * U / m.S * 100, .160 * U)
    m.fit(cord(P, np.stack([sin(RING + pi), -cos(RING + pi), 0 * RING], 1), .015 * U, 1, False, None, F1, 7))
o = m.torso(np.zeros(1), 102.6, np.array([.165 * U]))[0]
g = sweep(np.stack([.16 * U * sin(np.linspace(-2.2, 2.2, 22)), 0 * np.linspace(0, 1, 22) - .02 * U, .16 * U * -cos(np.linspace(-2.2, 2.2, 22))], 1) + o, FRONT, .050 * U * sin(np.linspace(.15, pi - .15, 22)), .020 * U, 0, 10)
m.add(g.paint(F1).use('metal'), 'hips')                                  # buckle: a moon again
stone((o + A(0, -.01, .01) * U, FRONT, None), .070 * U, 'hips')
# braided cord from the right shoulder across the breast, two swags and two tassels
sh = [m.spot(-10.8, 130.5), m.spot(-8.5, 125.2), m.spot(-5.0, 121.5), m.spot(-1.0, 121.6), m.spot(3.2, 126.0), m.spot(4.6, 129.5)]
for sag, tw, r in ((0, 9, .044), (4.0, 11, .036)):
    pts = [m.spot(x, z - sag * s_) for (x, z), s_ in zip(((-10.6, 130.8), (-9.0, 126.0), (-5.4, 121.6), (-1.0, 120.8), (2.8, 124.4), (4.8, 129.2)), (0, .55, 1, 1, .6, 0))]
    P = spline(np.array([q[0] + q[1] * (.115 + .02 * (sag > 0)) * U for q in pts]), 7)
    g = rope(P, r * U, tw, 9, up=FRONT)
    g.w = ('map', {'chest': np.ones(len(g.v))}, 0); m.add(g)
o = pts[0][0] + pts[0][1] * .10 * U
stone((o, unit(A(-.5, -.8, .5)), None), .075 * U, 'chest')
C2 = m.chain('cord', [o + A(-.02, -.05, -.02) * U, o + A(-.05, -.07, -.36) * U, o + A(-.05, -.05, -.66) * U], 'chest')
m.soft.append(dict(bones=C2, w=.6, amp=3, phase=.4, most=30))
for dx, L in ((-.05, .40), (.045, .30)):
    e = o + A(-.05 + dx, -.07, -L) * U
    P = spline(np.array([o, o + A(-.02 + dx * .6, -.07, -L * .45) * U, e]), 6)
    g = rope(P, .030 * U, 5, 8, up=FRONT); t = np.concatenate([np.repeat(np.linspace(0, 1, (len(g.v) - 2) // 8), 8), [0, 1]])
    g.w = ('map', {'chest': 1 - smoothstep(t, 0, .4), 'cord1': smoothstep(t, 0, .4)}, 0); m.add(g)
    tassel(e, .30 * U, .075 * U, 'cord2')

# ---------------------------------------------------------------- the half cape: three tiers over the left shoulder, longest behind
SHL = m.P['shoulder']
CT = spline(np.array([SHL + A(-.42, -.40, .20) * U, SHL + A(.04, -.33, .22) * U, SHL + A(.25, .02, .22) * U, SHL + A(.05, .36, .18) * U, SHL + A(-.45, .50, .16) * U, A(-.02 * U, SHL[1] + .55 * U, SHL[2] + .22 * U), A(-.52 * U, SHL[1] + .44 * U, SHL[2] + .22 * U)]), 10)
CD = np.array([(-.10, -1, 0), (.55, -.70, 0), (1, .10, 0), (.55, .80, 0), (.05, 1, 0), (-.05, 1, 0), (-.40, .9, 0)], float)
CD = spline(CD, 10); CD /= np.linalg.norm(CD, axis=1, keepdims=True)
UQ = np.linspace(0, 1, len(CT))
CL = [np.interp(UQ, [0, .16, .33, .5, .8, 1], x) for x in ((.42, .62, .74, .80, .84, .62), (.60, .98, 1.22, 1.36, 1.46, 1.05), (.70, 1.30, 1.72, 2.02, 2.24, 1.60))]
capeb = []
for i, x in enumerate((.30, .62, .92)):
    j = int(x * (len(CT) - 1)); L = CL[2][j]
    P = [CT[j] + CD[j] * (.10 + .20 * q + .16 * q * q) * U - UP * L * q * U for q in (0.06, .38, .70, 1)]
    capeb.append(m.chain(f'cp{i}', P, 'chest'))
    m.soft.append(dict(bones=capeb[-1], w=.40, gain=.45, amp=2.2, phase=i * .8, most=17))


def cape(u, q, tier, off=0.0):
    """u along the shoulder 0..1, q down the cloth 0..1, tier 0 top .. 2 longest."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    T = np.stack([np.interp(u, UQ, CT[:, c]) for c in range(3)], -1); D_ = np.stack([np.interp(u, UQ, CD[:, c]) for c in range(3)], -1)
    L = np.interp(u, UQ, CL[tier])
    z = q * L
    fo = .055 * cos(u * 2 * pi * 6) * smoothstep(z, .15, .9) * (1 + .4 * q)
    out = .06 + .19 * smoothstep(z, 0, .55) + .13 * z / 2 + (2 - tier) * .050 * smoothstep(z, 0, .3) + fo + off
    out = out + (.27 + .13 * smoothstep(z, .45, 1.0)) * np.exp(-((u - .30) / .15) ** 2) * smoothstep(z, 0, .60)
    return T + D_ * (out * U)[..., None] - UP * ((z + .02 * cos(u * 2 * pi * 6) * q) * U)[..., None]


def cape_w(u, q, tier):
    u, q = np.asarray(u, float), np.asarray(q, float)
    d = q * np.interp(u, UQ, CL[tier]) / np.interp(u, UQ, CL[2])
    f_ = np.clip((d - .06) / .94, 0, 1) * 3
    x = np.interp(u, [0, .30, .62, .92, 1], [0, 0, 1, 2, 2])
    w = {'chest': 1 - smoothstep(f_, 0, .6)}
    for i in range(3):
        s_ = np.clip(1 - np.abs(x - i), 0, 1)
        for j, b in enumerate(capeb[i]):
            a = smoothstep(f_, 0, .6) if j == 0 else smoothstep(f_, j - .4, j + .4)
            e = smoothstep(f_, j + .6, j + 1.4) if j < 2 else 0
            w[b] = a * (1 - e) * s_
    t = sum(w.values())
    return {b: v_ / t for b, v_ in w.items()}


for tier in (2, 1, 0):
    nu, nq = 52, 7 + 2 * tier
    uu, qq = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nq))
    fo = .5 + .5 * cos(uu * 2 * pi * 6)
    for off, out in ((.016, True), (-.016, False)):
        g = Geo(cape(uu, qq, tier, off).reshape(-1, 3), [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nq - 1) for j in range(nu - 1)], mat='cloth', sharp=180)
        dd = np.stack([np.interp(uu, UQ, CD[:, c]) for c in range(3)], -1).reshape(-1, 3)
        if ((g.normals() * dd).sum() > 0) != out:
            g.f = [x[::-1] for x in g.f]
        t = np.clip(.15 + .50 * fo + .35 * qq, 0, 1).ravel()
        g.col[:, :3] = (ramp([(0, V0), (.5, V1), (1, V2)], t) if tier != 1 else ramp([(0, I0), (.5, I1), (1, I2)], t)) if out else ramp([(0, V0), (1, V1)], .3 + .5 * qq.ravel())
        g.w = ('map', cape_w(uu.ravel(), qq.ravel(), tier), 0)
        m.add(g)
    u_ = np.linspace(0, 1, 60)
    for q0, r, o_ in ((1.0, .024, 0.0), (.86 if tier else .80, .012, .028)):
        P = cape(u_, np.full(60, q0), tier, o_)
        N = np.stack([np.interp(u_, UQ, CD[:, c]) for c in range(3)], -1)
        g = cord(P, N, r * U, 1, False, None, F1, 5)
        g.w = ('map', cape_w(np.concatenate([np.repeat(u_, 5), [0, 1]]), np.full(60 * 5 + 2, q0), tier), 0); m.add(g)
    for e_ in (0.0, 1.0):
        q_ = np.linspace(.04, 1, 12)
        g = cord(cape(np.full(12, e_), q_, tier), np.tile(np.array([np.interp(e_, UQ, CD[:, c]) for c in range(3)]), (12, 1)), .020 * U, 1, False, None, F1, 7)
        g.w = ('map', cape_w(np.full(86, e_), np.concatenate([np.repeat(q_, 7), [.04, 1]]), tier), 0); m.add(g)
    if tier == 2:                                                        # a fringe of small gold drops
        for u0 in np.linspace(.03, .97, 34):
            P = cape(np.full(4, u0), np.array([1.0, 1.02, 1.045, 1.075]), 2)
            g = tube(P, U * np.array([.012, .016, .030, .008]), 7, 1, sharp=180).paint(F1).use('metal')
            g.w = ('map', {b: np.full(len(g.v), float(v_[0])) for b, v_ in cape_w(np.array([u0]), np.array([1.0]), 2).items()}, 0); m.add(g)
    if tier < 2:
        for j in range(7 if tier else 6):
            u0 = (j + .5) / (7 if tier else 6)
            def fn(x, y, u0=u0, tier=tier):
                u1, q1 = np.array(u0 + x * .030), np.array((.67 if tier == 0 else .72) + -y * (.105 if tier == 0 else .075))
                n_ = np.array([np.interp(u1, UQ, CD[:, c]) for c in range(3)]); return cape(u1, q1, tier, .030), n_
            for g in glyph(j + tier * 3, fn, .012 * U, F1 if tier == 0 else V1, 'metal' if tier == 0 else 'gem'):
                w = cape_w(np.array([u0]), np.array([.7]), tier)
                g.w = ('map', {b: np.full(len(g.v), float(v_[0])) for b, v_ in w.items()}, 0); m.add(g)
g = rope(CT[2:] + UP * .035 * U + CD[2:] * .05 * U, .050 * U, 13, 9, up=UP)
g.w = ('map', {'chest': np.ones(len(g.v))}, 0); m.add(g)
stone((CT[1] + A(0, -.05, .0) * U, unit(A(.1, -1, .4)), None), .105 * U, 'chest')

# ---------------------------------------------------------------- the rapier
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
F = lambda *q: np.array([B(*x) for x in q])
m.bone('blade', B(0, 0, .2), B(0, 0, 4.0), 'hand.R')
m.add(rope(np.array([B(0, 0, z) for z in np.linspace(-.24, .20, 12)]), .052 * U, 4, 10, (V0, V1, V2), up=pn).use('cloth'), 'hand.R')
m.add(lathe([(0, -.12), (.055, -.10), (.075, -.04), (.055, .02), (.035, .05)], 18, 2, 180).scale(U).aim(B(0, 0, -.26), ax, pn).paint(F1).use('metal'), 'hand.R')
m.add(lathe([(.05, -.06), (.10, -.05), (.125, 0), (.085, .06), (.05, .13), (.04, .20)], 22, 2, 180).scale(U).aim(B(0, 0, .24), ax, pn).paint(F1).use('metal'), 'hand.R')
GZ = .34                                                                 # where the ring of the guard stands
for s_ in (1, -1):                                                       # two arms that carry the ring, one bow that shields the knuckles
    m.add(tube(F((0, 0, .26), (s_ * .16, s_ * .06, .30), (s_ * .33, s_ * .12, GZ)), U * np.array([.034, .026, .022]), 9, 4, sharp=180).paint(F1).use('metal'), 'hand.R')
m.add(tube(F((0, .10, .26), (0, .27, .16), (0, .30, -.04), (0, .20, -.22), (0, .03, -.28)), U * np.array([.026, .024, .022, .022, .020]), 9, 4, sharp=180).paint(F1).use('metal'), 'hand.R')
RG = lambda a, r, z=GZ: np.array([B(r * cos(x), r * sin(x), z) for x in np.atleast_1d(a)])
aa = np.linspace(0, 2 * pi, 49)
rad_ = lambda a: np.array([sd_ * cos(x) + pn * sin(x) for x in np.atleast_1d(a)])
m.add(cord(RG(aa, .37), rad_(aa), .030 * U, 1, False, None, F1, 8), 'hand.R')
m.bone('runes', B(0, 0, GZ), B(0, 0, GZ + .4), 'hand.R')
m.add(cord(RG(aa, .60), rad_(aa), .020 * U, 1, False, None, F2, 7), 'runes')
def ray(P, N, w, c0, c1, al=1.0):
    """A band of light along P, bright in the middle: drawn without an ink line, so fine signs stay clean."""
    P = np.asarray(P, float); T, S, _ = frame_along(P, N)
    w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]; n = len(P)
    V = np.vstack([P - S * w, P - S * w * .5, P + S * w * .5, P + S * w])
    c = np.vstack([np.tile([*rgb(x), a_], (n, 1)) for x, a_ in ((c1, 0), (c0, al), (c0, al), (c1, 0))])
    return Geo(V, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(3) for i in range(n - 1)], c, mat='fx', sharp=180)


a = np.linspace(0, 2 * pi, 49)
SQ = [(.375, -.010), (.595, -.010), (.595, .010), (.375, .010), (.375, -.010)]      # the ring that turns: enamel between two hoops, her eight signs in light on both faces
V_ = np.array([[B(q * cos(x), q * sin(x), GZ + h) for x in a[:-1]] for q, h in SQ[:-1]])
g = Geo(V_.reshape(-1, 3), [((k % 4) * 48 + i, (k % 4) * 48 + (i + 1) % 48, ((k + 1) % 4) * 48 + (i + 1) % 48, ((k + 1) % 4) * 48 + i) for k in range(4) for i in range(48)], mat='cloth', sharp=40)
c_ = np.array([[B(.485 * cos(x), .485 * sin(x), GZ) for x in a[:-1]]] * 4).reshape(-1, 3)
if (g.normals() * (g.v - c_)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(g.paint(V0), 'runes')
for j in range(8):
    a0 = 2 * pi * j / 8; a1 = a0 + pi / 8
    for s_ in (1, -1):
        for q in GLYPH[j]:
            q = np.array(q, float)
            aa_ = a0 - s_ * q[:, 0] * .21; r_ = .485 + q[:, 1] * .088
            P = np.array([B(k * cos(x), k * sin(x), GZ + s_ * .030) for x, k in zip(aa_, r_)])
            m.add(ray(P, ax * s_, .017 * U, WHT, LIT), 'runes')
    m.add(tube(np.array([B(k * cos(a1), k * sin(a1), GZ) for k in (.385, .49, .60)]), .020 * U, 6, 1, sharp=180).paint(F1).use('metal'), 'runes')
z = np.linspace(0, 1, 26)
bl = sweep(np.array([B(0, 0, .38 + 3.95 * x) for x in z]), pn, U * np.maximum(.070 * (1 - .50 * z) * np.minimum(1, (1 - z) / .10) ** .7, .003), U * np.maximum(.028 * (1 - .5 * z ** 2), .003), 0, 12, .008 * U, True, .85)
bl.col[:, :3] = ramp([(0, '#a58be8'), (.25, '#d9ccff'), (1, '#ffffff')], np.clip(bl.t + .25 * bl.u, 0, 1)); bl.tint(LIT, .9 * smoothstep(np.abs(bl.u), .34, .16) * smoothstep(bl.t, .98, .7))
m.add(bl.use('glow:#f4ecff'), 'blade')
for j in range(5):                                                       # signs along the forte
    for s_ in (1, -1):
        for q in GLYPH[(j + 1) % 8]:
            m.add(ray(np.array([B(x * .034 * s_, 0, .68 + .24 * j + y * .085) + pn * s_ * .040 * U for x, y in q]), pn * s_, .013 * U, V0, V1), 'blade')


# ---------------------------------------------------------------- posture
def arms(p, r, tip, palm, l, lt, lp, rpole=(-.8, .5, -.7), lpole=(.9, .4, -.7)):
    m.hold(p, -1, r, tip, palm, rpole)
    m.hold(p, 1, l, lt, lp, lpole)
    return p


def ease(b=0.0, h=0):
    p = m.stand(1, -20, 1.05, 12 + h)
    p['hips']['loc'] = tuple(A(*p['hips']['loc']) - A(0, 0, b * .4))
    p['chest'] = tuple(A(*p['chest']) + A(-4 - 70 * b, 0, 0)); p['head'] = tuple(A(*p['head']) + A(2, 0, 0))
    return p


READY = arms(ease(), (-.50, -.36, 1.22), (-.20, -.66, .66), (.75, -.35, -.5), (.42, -.40, 1.10), (.55, .55, .62), (-.35, -.55, .75))
BREATH = arms(ease(.012, -4), (-.505, -.37, 1.24), (-.22, -.64, .68), (.75, -.35, -.5), (.425, -.41, 1.125), (.55, .55, .62), (-.35, -.55, .75))
m.stance(READY)


def turning(tr=None):
    """The ring of runes turns by itself; tr = {frame: degrees}, a whole number of turns so that the clip closes."""
    def live(a, f):
        d = (45 * f / a.L) if tr is None else float(pchip(sorted(tr), [tr[k] for k in sorted(tr)], float(f)))
        a._set('runes', Quaternion(Vector(ax), math.radians(d)))
    return live


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 32, 74), turning(), loop=True, step=3)


# ---------------------------------------------------------------- effects: they stand in the world
def turned(p, ang, x=0.0, y=0.0, z=0.0):
    """The whole pose turned about her own axis by ang degrees and carried to x, y, z (metres). Hands and feet go with it."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    M_ = np.array(Matrix.Rotation(math.radians(ang), 3, 'Z'))
    q['root'] = dict(rot=(0, 0, ang), loc=(x, y, z))
    q['_ik'] = {k: (tuple(M_ @ A(*t) + A(x, y, z)), tuple(M_ @ A(*po))) for k, (t, po) in p['_ik'].items()}
    return q


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def light(P, N, w, c0, c1, al=1.0):
    """A band of light along P, bright in the middle."""
    P = np.asarray(P, float)
    T, S, _ = frame_along(P, N)
    w = np.broadcast_to(np.asarray(w, float), len(P))[:, None]; n = len(P)
    V = np.vstack([P - S * w, P - S * w * .45, P + S * w * .45, P + S * w])
    c = np.vstack([np.tile([*rgb(x), a_], (n, 1)) for x, a_ in ((c1, 0), (c0, al), (c0, al), (c1, 0))])
    return Geo(V, [(k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i) for k in range(3) for i in range(n - 1)], c, mat='fx', sharp=180)


GO, WH, VI = '#ffb93a', '#fff6d0', '#7a45e8'


def written(P, bone, w):
    """A stroke of her hand: gold with a white heart, on a breath of violet."""
    P = np.asarray(P, float); w = np.asarray(w, float)
    m.add(light(P + A(0, .012, 0), FRONT, w * 2.1, VI, VI, .75), bone)
    m.add(light(P, FRONT, w, GO, '#ff9a1f', 1.0), bone)
    m.add(light(P - A(0, .010, 0), FRONT, w * .42, WH, GO, 1.0), bone)


BL = 4.30 * U                                                            # hilt to point
RC = A(.02, -1.52, 1.30)                                                 # the great sign in the air: a moon, struck through, with a star stroke
moon_ = np.array(arc_(-.02, 0, .66, 52, 308, 31))
STROKE = [moon_[0:9], moon_[8:16], moon_[15:23], moon_[22:31], np.linspace((.12, .92), (.12, -.92), 13), np.linspace((-.36, .0), (.66, .0), 11), np.linspace((-.16, -.42), (.40, .40), 11)]
PEN, TIME = [], [8]
for k_, q in enumerate(STROKE):
    P = RC + np.stack([q[:, 0], 0 * q[:, 0] - .004 * k_, q[:, 1]], 1)
    L_ = float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())
    fxb(f'fx_ink{k_}', P[0], P[-1] - P[0], .3)
    x_ = (np.arange(len(q)) + (0, 8, 15, 22, 0, 0, 0)[k_]) / (30 if k_ < 4 else len(q) - 1)      # pressed at the beginning, drawn out at the end
    written(P, f'fx_ink{k_}', .064 * np.clip(np.minimum(x_ / .10, (1 - x_) / .45), .04, 1) ** .7)
    PEN.append((P[0], P[len(P) // 2], P[-1])); TIME.append(TIME[-1] + (2 if k_ < 4 else 2))
END = A(-.05, -3.30, 1.28)
fxb('fx_seal', RC, FRONT, .3)                                              # the wave when she goes through it
m.add(disc_ring(.80, .09, 72, '#ffffff', VI, 1, 0).aim(RC, FRONT, UP), 'fx_seal')
FROM = [A(-.20, -2.20, 1.33), A(1.02, -2.30, 1.80), A(-1.15, -2.30, .80)]
for k_, o in enumerate(FROM):                                            # three thrusts at once: her own, and two of pure light
    d = unit(END - o); L_ = float(np.linalg.norm(END - o)) + .22
    n = fxb(f'fx_thrust{k_}', o, d, .5)
    e1 = unit(np.cross(d, UP)); e2 = np.cross(e1, d)
    x = np.linspace(-.10 if k_ else .1, 1, 9)
    w = np.array([.15, .8, 1, .92, .8, .66, .48, .26, .01])
    P = o + np.outer(x * L_, d)
    if k_:
        for e in (e1, e2):
            m.add(light(P, e, .075 * w, VI, VI, .8), n); m.add(light(P, e, .038 * w, GO, '#ff9a1f', 1), n); m.add(light(P, e, .019 * w, '#ffffff', WH, 1), n)
        m.add(disc_ring(.27, .028, 40, GO, '#ff9a1f', 1, .6).aim(o, d, UP), n)
        m.add(disc_ring(.15, .022, 32, GO, '#ff9a1f', 1, .6).aim(o, d, UP), n)
        for j in range(6):
            a0 = 2 * pi * j / 6; c = o + (e1 * cos(a0) + e2 * sin(a0)) * .205
            for q in GLYPH[(j + k_) % 8]:
                q = np.array(q, float)
                rr2, tt2 = e1 * cos(a0) + e2 * sin(a0), -e1 * sin(a0) + e2 * cos(a0)
                m.add(light(np.array([c + (tt2 * a + rr2 * b) * .045 for a, b in q]), d, .010, WH, GO, 1), n)
    else:
        for e in (e1, e2):
            m.add(light(P, e, .060 * w, WH, GO, .85), n)
    for j in range(2):                                                   # two moons of air wind off every thrust
        n2 = fxb(f'fx_wind{k_}{j}', o + d * (.35 + .38 * j), d, .4)
        m.add(crescent(.30 - .08 * j, -100, 100, .10, ('#ffffff', '#cdb0ff', VI), 30, .9).aim(o + d * (.35 + .38 * j), d, UP), n2)
fxb('fx_star', END)
m.add(star(1.10, 6, .11, '#ffffff', GO).aim(END, (0, .8, .6), UP).move(0, .12, .06), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.85, .13, 60, '#ffffff', VI, 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
for i in range(8):                                                       # her eight signs as coins of light; live() lays them on every frame
    n = fxb(f'fx_sign{i}', (0, 0, 1), UP, .2)
    a = np.linspace(0, 2 * pi, 28, endpoint=False)
    g = Geo(np.vstack([[0, 0, 0], np.stack([.150 * cos(a), 0 * a, .150 * sin(a)], 1)]), [(0, j + 1, (j + 1) % 28 + 1) for j in range(28)], np.vstack([[*rgb('#4a22a8'), .85], np.tile([*rgb('#6a35d0'), .85], (28, 1))]), mat='fx', sharp=180).move(0, 0, 1)
    m.add(g, n)
    for turn in (0, 1):                                                  # the same sign once for each side: the viewer draws back faces first, so each side needs its own on top
        def put_(g):
            if turn:
                g.f = [x[::-1] for x in g.f]
            m.add(g, n)
        put_(disc_ring(.165, .030, 32, WH, GO, 1, .5).aim(A(0, -.004, 1) if not turn else A(0, .004, 1), FRONT, UP))
        for q in GLYPH[i]:
            q = np.array(q, float)
            put_(light(np.stack([q[:, 0] * .105, 0 * q[:, 0] + (.007 if turn else -.007), 1 + q[:, 1] * .105], 1), FRONT, .020, WH, GO, 1))
fxb('fx_wheel', (0, 0, 1), FRONT, .3)                                    # the circle that carries them
for R_, w_ in ((1.02, .075), (.64, .045)):
    m.add(disc_ring(R_, w_, 72, WH, GO, 1, .1).aim((0, 0, 1), FRONT, UP), 'fx_wheel')
for i in range(16):
    a = 2 * pi * (i + .5) / 16
    e = A(cos(a), 0, sin(a))
    m.add(light(np.array([A(0, 0, 1) + e * x for x in (.66, .80, .96)]), FRONT, .012 if i % 2 else .020, GO, GO, .9), 'fx_wheel')
fxb('fx_flash', (0, 0, 1))
m.add(star(.80, 8, .13, '#ffffff', GO).aim((0, 0, 1), FRONT, UP), 'fx_flash')

ST = Quaternion()


def curve(t, f):
    k = sorted(t)
    return np.array([float(pchip(k, [np.atleast_1d(t[q])[i] for q in k], float(f))) for i in range(len(np.atleast_1d(t[k[0]])))])


def signs(fn, tr=None):
    """fn(i, f) -> place, size, rotation of coin i."""
    spin = turning(tr)

    def live(a, f):
        spin(a, f)
        for i in range(8):
            p, sc, W = fn(i, f, a)
            a.put(f'fx_sign{i}', tuple(p), W, max(float(sc), .0004))
    return live


# ---------------------------------------------------------------- moves
fg = lambda deep, wide, turn, lean, y=0.0: m.fight(-1, deep, wide, turn, lean, (0, y / U))
BACKHAND = ((.62, .10, 1.52), (.2, .3, 1), (-.4, -.9, .2))               # the free hand raised behind her, as the old masters teach


def duel(p, r, tip, l=BACKHAND, palm=(.75, .2, -.6)):
    return arms(p, r, tip, palm, *l, (-.8, .3, -.7), (.8, .6, -.4))


def pen(P, deep=.30, y=-.10, turn=34):
    """Her point is at P."""
    P = np.asarray(P, float); g = A(-.16 + .42 * P[0], 0, 1.24 + .42 * (P[2] - 1.30))
    h = max(BL ** 2 - (P[0] - g[0]) ** 2 - (P[2] - g[2]) ** 2, .1)
    g[1] = P[1] + math.sqrt(h)
    return duel(fg(deep, .95, turn, 3, y), g, unit(P - g))


ATT, HIT = 68, 34
W = {5: pen(PEN[0][0] + A(0, .10, .12))}
for k_, (a, b, c) in enumerate(PEN):
    W[TIME[k_]] = pen(a); W[TIME[k_] + 1] = pen(b)
W[TIME[-1]] = pen(PEN[-1][-1])
W[27] = duel(fg(.62, .95, 44, -4, .06), (-.42, -.16, 1.38), (.10, -1, -.02), ((.44, -.56, 1.36), (.2, -.5, .9), (-.7, -.6, 0)))
LUNGE = lambda y, d: duel(fg(d, 1.45, 48, 13, y), (-.17, y - .93, 1.33), (.03, -1, -.02), ((.46, y + .62, 1.52), (.1, .8, .6), (-.5, .2, -.8)))
W[HIT - 1] = LUNGE(-1.30, 1.0); W[HIT + 9] = LUNGE(-1.34, 1.04)
W[52] = duel(fg(.30, .95, 34, 2, -.55), (-.40, -1.05, 1.20), (-.25, -.75, .60))
K = m.blink({}, 60)
for k_ in range(7):
    a = PEN[k_][0] - RC; b = PEN[k_][2] - RC; out = (a + b) / 2
    out = out / (np.linalg.norm(out) + .15)
    f = TIME[k_]
    show(K, f'fx_ink{k_}', (f, (1, .04, 1)), (f + 2, 1.0), (26, 1.0, (0, 0, 0)), (28, 1.0, (0, 0, 0), (0, 0, 0)), (31, (1.0, 1.0, 1.0), tuple(out * .30 + A(0, -.25, 0)), (0, 14 * (-1) ** k_, 0)), (36, (.5, .55, .5), tuple(out * .85 + A(0, -.75, 0)), (0, 50 * (-1) ** k_, 0)), (40, (.05, .1, .05), tuple(out * 1.1 + A(0, -1.0, 0)), (0, 80 * (-1) ** k_, 0)))
show(K, 'fx_seal', (28, .5), (32, 1.05), (36, 1.2), (38, (1.22, 1, 1.22)), (39, 0))
for k_ in range(3):
    d = unit(END - FROM[k_])
    show(K, f'fx_thrust{k_}', (HIT - 5, (.6, .5, .6), tuple(-d * .95)), (HIT, 1.0, (0, 0, 0)), (HIT + 6, 1.0, tuple(d * .05)), (HIT + 10, (.08, 1, .08), tuple(d * .10)))
    for j in range(2):
        show(K, f'fx_wind{k_}{j}', (HIT - 2 + j, .4, tuple(d * .4), (0, 0, 0)), (HIT + 3 + j, 1.2, (0, 0, 0), tuple(np.degrees(d) * 1.2)), (HIT + 9 + j, 1.7, tuple(-d * .3), tuple(np.degrees(d) * 2.4)), (HIT + 11 + j, 0, tuple(-d * .3), tuple(np.degrees(d) * 2.6)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.2), (HIT + 6, .7), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.4), (HIT + 9, 1.7), (HIT + 11, 0))


def fly(i, f, a):
    """At the hit her eight signs spring out of the wound."""
    x = 2 * pi * i / 8 + .2; t = (f - HIT) / 22
    if not 0 <= t <= 1:
        return A(0, 0, 1), 0, ST
    R_ = 1.05 * (1 - (1 - t) ** 2.4)
    return END + A(cos(x) * R_, -.05 + .35 * t, sin(x) * R_ * .85 + .10), curve({0: .3, .2: 1.15, .6: 1, 1: 0}, t)[0], quat((0, 0, 45)) @ quat((0, 70 * t * (-1) ** i, 0))


m.play('attack', ATT, W, K, signs(fly, {0: 0, 24: 200, HIT: 560, 46: 700, ATT: 720}), hit=HIT)

DEF, GA, GB = 66, 15, 48
CD_ = A(0, -1.02, 1.16)
SALUTE = arms(m.stand(-1, 16, 1.10, -10), (-.13, -.40, 1.30), (.05, -.10, 1), (.9, .25, 0), (.40, .10, 1.06), (.2, -.6, -.6), (-.9, .2, -.3))
SALUTE2 = arms(m.stand(-1, 16, 1.10, -10), (-.13, -.37, 1.28), (.05, -.04, 1), (.9, .25, 0), (.40, .11, 1.05), (.2, -.6, -.6), (-.9, .2, -.3))
K = m.blink({}, 58)
o = tuple(CD_ - A(0, 0, 1))
show(K, 'fx_wheel', (4, .12, o, (0, -200, 0)), (GA, 1.0, o, (0, -90, 0)), (28, 1.0, o, (0, -20, 0)), (32, .90, o, (0, 0, 0)), (37, 1.04, o, (0, 14, 0)), (GB, 1.0, o, (0, 60, 0)), (GB + 8, .10, o, (0, 170, 0)))
show(K, 'fx_flash', (29, .2, o), (32, 1.15, o, (0, 0, 0)), (36, .7, o, (0, 25, 0)), (39, 0, o))
show(K, 'fx_seal', (31, .3, tuple(CD_ - RC)), (37, 1.35, tuple(CD_ - RC)), (40, 1.6, tuple(CD_ - RC)), (42, 0, tuple(CD_ - RC)))


def ward(i, f, a):
    """They keep their places in the circle; when the blow comes, all eight strike it together and go home again."""
    R_ = curve({0: .1, 4 + i * .6: .1, 13 + i * .3: .84, 27: .84, 31: .25, 34: .33, 40: .84, GB: .84, GB + 8: .1, DEF: .1}, f)[0]
    sc = curve({0: 0, 4 + i * .6: 0, 13 + i * .3: 1.18, 27: 1.18, 31: 1.0, 40: 1.18, GB: 1.18, GB + 8: 0, DEF: 0}, f)[0]
    x = 2 * pi * i / 8 + math.radians(curve({0: -160, GA: -40, 27: 0, 31: 50, 40: 90, GB: 105, DEF: 230}, f)[0])
    return CD_ + A(cos(x) * R_, -.05 - .20 * (.84 - R_) * (27 < f < 40), sin(x) * R_), sc, ST


m.play('defend', DEF, {12: SALUTE, 28: SALUTE, 32: SALUTE2, 38: SALUTE, GB: SALUTE}, K, signs(ward, {0: 0, DEF: 720}), guard=(GA, GB))

# summon: she kneels on her own seal, point to the floor; the eight signs climb round her, she draws the blade up through them and they fly into the guard
SUM = 64
KNEEL = arms(fg(1.60, .62, 10, 16, .05), (-.22, -.50, .98), (.04, -.12, -1), (.9, .2, 0), (.10, -.42, .98), (.2, -.8, .4), (-.6, .5, -.6))
KNEEL['head'] = (2, 0, 0); KNEEL['neck'] = (0, 0, 0)
RISE = arms(m.stand(-1, 10, 1.10, 0), (-.34, -.34, 1.72), (-.10, -.12, 1), (.8, -.4, 0), (.50, -.16, 1.24), (.6, -.5, .5), (-.4, -.7, .5))
RISE['chest'] = tuple(A(*RISE['chest']) + A(-7, 0, 0)); RISE['head'] = (-8, 0, 0)
SWEEP = arms(m.stand(1, -20, 1.10, 12), (-.66, -.30, 1.16), (-.80, -.52, -.25), (.4, -.5, .7), (.44, -.36, 1.14), (.55, .55, .62), (-.35, -.55, .75))
K = {}
for f_, v in ((0, .06), (9, .06), (17, 1.35), (32, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
o = (0, 0, -.95)
FLAT = 90
show(K, 'fx_wheel', (0, .50, o, (FLAT, 0, 0)), (8, 1.05, o, (FLAT, 0, 60)), (26, 1.12, o, (FLAT, 0, 190)), (38, 1.35, o, (FLAT, 0, 300)), (44, (1.5, .1, 1.5), o, (FLAT, 0, 330)), (45, 0, o, (FLAT, 0, 330)))
show(K, 'fx_flash', (31, .10, (-.38, -.36, .85)), (35, .75, (-.38, -.36, .85)), (42, .4, (-.38, -.36, .85)), (45, 0, (-.38, -.36, .85)))


def climb(i, f, a):
    x = 2 * pi * i / 8 + math.radians(curve({0: 0, 12: 80, 34: 420, SUM: 500}, f)[0])
    z = curve({0: .20, 8: .30, 28: .55 + .16 * i, 34: 1.2 + .10 * i, SUM: 1.6}, f)[0]
    R_ = curve({0: .55, 8: 1.02, 26: .86, 34: .70, SUM: .6}, f)[0]
    p = A(sin(x) * R_, -cos(x) * R_, z)
    g = np.array(a.at('hand.R', B(0, 0, GZ))); t = smoothstep(f, 28 + i * .7, 37 + i * .7)
    sc = curve({0: .5, 8: 1.1, 28: 1.1, 34 + i * .7: .8, 38 + i * .7: 0, SUM: 0}, f)[0]
    return p * (1 - t) + g * t, sc, quat((0, 0, math.degrees(x)))


m.play('summon', SUM, {0: KNEEL, 9: KNEEL, 24: RISE, 34: RISE, 43: SWEEP, SUM: READY}, K, signs(climb, {0: 0, 20: 90, 40: 700, SUM: 1080}))


def card():
    """She has signed: the great moon stands behind her, the eight coins keep their places round it, and the point is already on whoever holds the card."""
    p = duel(fg(.42, .98, 34, 0, 0), (-.46, -.52, 1.30), (-.22, -.72, .66), ((.56, -.06, 1.46), (.25, .1, 1), (-.4, -.9, .2)))
    p['head'] = tuple(A(*p['head']) + A(2, 0, 0))
    K = {}
    o_ = A(-.10, .75, 1.22)
    for f in (0, 4, 8):
        K[f] = {}
        K[f]['fx_wheel'] = dict(scale=.98, loc=tuple(o_ - A(0, 0, 1)))

    def ring_(i, f, a):
        x = 2 * pi * (i + .5) / 8
        return o_ + A(cos(x), -.04, sin(x)) * A(.83, 1, .83), 1.0, ST
    m.play('card', 8, {0: p, 4: p, 8: p}, K, signs(ring_, {0: 20, 8: 20}), soft=[])


m.card_pose = card


def cost():
    import collections
    a = collections.Counter(); b = collections.Counter()
    for q in m.parts:
        n = sum(len(f) - 2 for f in q.f); a[(q.mat[:5], '/'.join(sorted(q.w[1]))[:26])] += n; b[q.mat] += n
    print(sum(b.values()), b.most_common(), a.most_common(22))


def dress():
    """Cut the garments now and thin what the tailor made finer than such smooth forms need."""
    for f in [m, *m._forms]:
        n0 = len(m.parts); f._dress()
        for k in range(0 if f is m else n0, len(m.parts)):
            if sum(len(q) - 2 for q in m.parts[k].f) > 700 and (k >= n0 or m.parts[k].mat == 'skin'):
                one, rest = m.parts[k], m.parts
                m.parts = [one]; lighter(0, .50); m.parts = rest


if __name__ == '__main__':
    dress(); cost()
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        if os.environ.get('VIEWS'):                                      # close looks: x,y,z,width,yaw,pitch;...
            v = [((q[:3], q[3]), q[4], q[5]) for q in (tuple(map(float, x.split(','))) for x in os.environ['VIEWS'].split(';'))]
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=14, pitch=2, zoom=1.15), ao_tint='#3a2a6a', ao=0 if '--draft' in sys.argv else .5, soft=1)
