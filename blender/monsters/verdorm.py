"""Verdorm, Ring around the World: the serpent. One body, fourteen metres long, lies in a ring and a half; the whole flank carries one endless interlace, cut deep, with cold
light in its grooves; the neck rises out of the ring to a head like the prow of a ship, with rolled snout and two swept horns.
Every bone hangs on the root and is laid along a curve in each frame (see lay_out): the body really crawls through its own ring.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('verdorm', 'Verdorm, Ring around the World', deck='Norse', attribute='WATER', type='Sea Serpent', level=8, role='ace', atk=2900, defense=2700, accent='#8fdcff', range='ranged',
          lore='Sailors who reached the edge of the sea reported a cliff with a carving on it, very fine, in one line without beginning or end. They followed it for nine days to find the mason. On the tenth the cliff breathed in.')
m.budget = 70000
SIDES = ((1, '.L'), (-1, '.R'))

# ================================================================ the line of the body: tail (s = 0) to the back of the head
a0 = math.radians(-62)                                                    # where the tail ends, seen from above (0 = front, + = its left)
k = np.linspace(0, 1, 22)
ang = a0 - 2 * pi * 2.03 * k
rad = np.interp(k, [0, .10, .40, .56, .82, 1], [2.10, 1.95, 1.86, 1.42, 1.12, .92])
hgt = np.interp(k, [0, .08, .25, .45, .60, .78, .90, 1], [.10, .17, .33, .37, .55, .68, .98, 1.22])
COIL = np.stack([rad * sin(ang), -rad * cos(ang) + .10, hgt], 1)
NECK = np.array([(.28, .78, 1.42), (.06, .92, 1.98), (0, .74, 2.62), (0, .20, 3.10), (0, -.52, 3.16)])
C = spline(np.vstack([COIL, NECK]), 14)
D_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
LEN = D_[-1]
S_NECK = float(np.interp(21 * 14, np.arange(len(C)), D_))                  # where the neck begins to rise
at_s = lambda s: np.stack([np.interp(s, D_, C[:, i]) for i in range(3)], -1)
RAD = lambda s: np.interp(s / LEN, [0, .02, .10, .28, .55, .74, .86, .95, 1], [.012, .05, .15, .305, .375, .355, .315, .270, .245])


def back_(P, T):
    """Which way the back looks: up in the ring, backwards and up along the neck."""
    o = np.zeros_like(P)
    w = smoothstep(P[:, 2], 1.0, 1.7)[:, None]
    o = UP * (1 - w) + A(0, 1, .35) * w
    N = o - T * (o * T).sum(1, keepdims=True)
    return N / np.linalg.norm(N, axis=1, keepdims=True)


n_ = 190
s_ = np.linspace(0, 1, n_) ** .92 * LEN
P = at_s(s_); P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
N = back_(P, T); Sd = np.cross(N, T)                                      # Sd: to its left when it looks along T
SEC = 30
aa = np.linspace(-pi, pi, SEC + 1)
V, P0 = [], []
for i in range(n_):
    r = float(RAD(s_[i]))
    flat_ = 1 - .16 * np.maximum(-np.cos(aa), 0) ** 2 + .05 * np.exp(-(aa / .30) ** 2)           # a flatter belly, a low keel on the back
    V.append(P[i] + np.outer(np.sin(aa) * r * 1.04, Sd[i]) + np.outer(np.cos(aa) * r * flat_, N[i]))
    P0.append(np.stack([aa, np.full(SEC + 1, r), np.full(SEC + 1, s_[i])], 1))
ix = np.arange(n_ * (SEC + 1)).reshape(n_, SEC + 1)
F = [(ix[i, j], ix[i, j + 1], ix[i + 1, j + 1], ix[i + 1, j]) for i in range(n_ - 1) for j in range(SEC)]
body = Geo(np.vstack(V), F, mat='skin', sharp=180)
c = body.v[list(F[40 * SEC + SEC // 2])]
if np.cross(c[2] - c[0], c[3] - c[1]) @ N[40] < 0:
    body.f = [q[::-1] for q in body.f]
body.p0 = np.vstack(P0)
body.u = body.p0[:, 2].copy()

# ---- bones: heads along the line, one every 60 cm; weights by the way along it
NB = 30
SB = np.linspace(0, LEN, NB + 1)
BN = []
for i in range(NB):
    BN.append(m.bone(f'b{i:02d}', *(at_s(SB[i]), at_s(SB[i + 1])), 'root') if i else (m.bone('root', (0, 0, 0), (0, 0, .4)), m.bone('b00', at_s(SB[0]), at_s(SB[1]), 'root'))[1])


def along(s):
    """Weights of a point s metres along the body."""
    f = np.clip(np.asarray(s, float) / LEN * NB - .5, 0, NB - 1)
    w = {}
    for i, b in enumerate(BN):
        x = np.clip(1 - np.abs(f - i), 0, 1)
        x = x * x * (3 - 2 * x)
        if x.max() > 0:
            w[b] = x
    t_ = sum(w.values())
    return {b: x / t_ for b, x in w.items()}


def on_body(s, a, off=0.):
    """Point and normal on the hide, s metres along, a radians round from the middle of the back (+ = left)."""
    p = at_s(s); e = .02
    t = unit(at_s(s + e) - at_s(s - e)); nn = back_(p[None], t[None])[0]; sd = np.cross(nn, t)
    d = sd * sin(a) + nn * cos(a)
    return p + d * (float(RAD(s)) + off), d, t


SK0, SK1 = '#152636', '#25486a'
BAND = .300                                                               # half the width of the great band


def hide(t):
    a, s = t.x, t.z
    R = np.maximum(RAD(s), .02)
    aa = np.abs(a)
    arc = aa * R                                                          # metres down from the back
    big = np.interp(s / LEN, [0, .10, .30, .80, .90, 1], [.15, .45, 1, 1, .72, .62])
    t.paint(t.ramp(aa, [(0, SK1), (.8, SK1), (1.5, ICE1), (2.2, ICE2), (3.1, ICE3)]))
    neck = smoothstep(s, S_NECK - .3, S_NECK + .6)
    # scales on the back, large and calm, fading into the flank
    r, rim, k = t.scales(a * R, -s, .135, 1.25)
    q = smoothstep(aa, 2.2, 1.7)
    t.shade(.60 * q, rim, NIGHT).light(.30, q * smoothstep(r, .55, .95), ICE2).shade(.20 * q, k, NIGHT).raise_(.014, r * q)
    # belly plates
    b = smoothstep(aa, 2.22, 2.30)
    f = (s / .21) % 1
    t.paint(t.ramp(f, [(0, ICE1), (.18, ICE3), (1, ICE4)]), b).shade(.6, b * smoothstep(f, .12, 0), NIGHT).raise_(.012, b * smoothstep(f, 0, .25))
    # the endless interlace on both flanks
    half = BAND * big
    y = a * R
    on = t.soft(half - np.abs(y)) * smoothstep(s, .9, 1.0) * smoothstep(s, S_NECK + .55, S_NECK + .50)
    warp = np.interp(s, np.linspace(0, LEN, 200), np.concatenate([[0], np.cumsum(np.diff(np.linspace(0, LEN, 200)) / np.interp((np.linspace(0, LEN, 200)[1:]) / LEN, [0, .10, .30, .80, .90, 1], [.15, .45, 1, 1, .72, .62]))]))
    kn = plait(t, warp, y / np.maximum(big, .1), BAND - .040, 3, period=1.02, w=.047)
    lay(t, kn, (PALE1, PALE), IR0, on, .020)
    gl = kn.m * (1 - smoothstep(np.abs(kn.h - 1), .10, .22)) * on
    t.paint(LIGHT, np.maximum(kn.line * on, gl * .7)).paint(LIGHT1, kn.line ** 1.5 * on * .8)
    for e in (-1, 1):
        l = t.band(y, e * (half - .012), .026) * smoothstep(s, .9, 1.0) * smoothstep(s, S_NECK + .55, S_NECK + .50)
        t.paint(PALE, l).raise_(.012, l)
    sg = np.where(a > 0, 1, -1)
    for e in (.94, S_NECK + .54):                                        # the band closes
        l = t.band(s, e, .040) * t.soft(half - np.abs(y))
        t.paint(PALE, l).raise_(.012, l)
    for i in range(3):                                                   # marks of light up the neck
        s0 = S_NECK + .92 + .46 * i
        P_ = Pad(t, (aa - 1.55) * R, s - s0, (np.abs(s - s0) < .3) * 1.)
        mk = lambda w: mark(t, P_, (0, 3, 2)[i], .0, 0, .34, 0, w)
        shine(t, mk(.034), mk(.080))
    t.shade(.6, t.hollow, NIGHT)


body.w = ('map', along(body.u), 0)
m.add(body.paint('#ffffff').brush(hide))

# ================================================================ the crest: one long fin from the head down to the ring
sF = np.linspace(S_NECK + .75, LEN - .05, 46)
qF = np.linspace(0, 1, 46)
hF = .50 * sin(pi * np.clip(qF, 0, 1) ** 1.05) ** .7 * (1 + .10 * np.abs(sin(qF * pi * 7)))
V, P0 = [], []
for i, s in enumerate(sF):
    p, d, t_ = on_body(s, 0, -.03)
    sd = np.cross(d, t_)
    h = hF[i] + .03
    for j, (u, o) in enumerate(((0, 1), (.5, .75), (1, 0), (.5, -.75), (0, -1))):
        V.append(p + d * h * u - t_ * h * u * .55 + sd * o * .032)
        P0.append((u * h, .5 * (o < 0), s))
ix = np.arange(46 * 5).reshape(46, 5)
F = [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(45) for j in range(4)]
fin = Geo(np.array(V), F, mat='skin', sharp=180)
c = fin.v[list(F[20 * 4])]
if np.cross(c[2] - c[0], c[3] - c[1]) @ np.cross(on_body(sF[20], 0)[1], on_body(sF[20], 0)[2]) < 0:
    fin.f = [q[::-1] for q in fin.f]
fin.p0 = np.array(P0, float)
fin.w = ('map', along(np.repeat(sF, 5)), 0)


def crest(t):
    h, s = t.x, t.z
    H = np.maximum(np.interp(s, sF, hF), .03)
    q = np.clip(h / H, 0, 1)
    t.paint(t.ramp(q, [(0, SK1), (.45, ICE1), (.8, '#a9d8ec'), (1, LIGHT1)]))
    ray = t.stripes(s + h * .0, .15, .26, soft=.010)
    t.shade(.55, ray * (1 - q * .6), NIGHT).raise_(.010, ray)
    t.light(.5, t.soft(q - .93, .02) * 1., LIGHT1)


m.add(fin.paint('#ffffff').brush(crest))

# ================================================================ head, modelled looking along -Y with the joint to the neck at the origin
tr = lambda P, r, s=24, **kw: tube(P, r, s, 5, sharp=180, **kw)
hp = [ball((.330, .40, .275), 26, 18).move(0, -.30, .10), tr([(0, .12, .0), (0, -.20, .06)], [(.25, .24), (.30, .27)]),
      tr([(0, -.40, .12), (0, -.72, .07), (0, -1.02, .06), (0, -1.24, .10)], [(.270, .200), (.195, .140), (.160, .118), (.140, .108)])]
for q, _ in SIDES:
    hp += [ball((.105, .25, .070), 18, 12).rot(-12, 0, q * 10).move(q * .185, -.50, .270), ball((.16, .26, .20), 18, 12).move(q * .205, -.20, -.02), ball((.060, .30, .055), 14, 10).move(q * .115, -.90, .0)]
t_ = np.linspace(0, 1, 14)                                                # the snout rolls up like the stem of a ship
b_ = -pi * .5 + t_ * pi * 1.75
sp = np.stack([0 * t_, -1.26 - .155 * (1 - .52 * t_) * cos(b_), .245 + .155 * (1 - .52 * t_) * sin(b_)], 1)
hp.append(tr(np.vstack([[(0, -1.05, .075)], sp[::1]]), np.interp(np.linspace(0, 1, 15), [0, .3, 1], [.110, .088, .048]).tolist(), 18))
skull = fuse(hp, .024, 4, 6500)
HS = Skin(skull)


def face(t):
    x, y, z = np.abs(t.x), t.y, t.z
    up = t.n[:, 2]
    t.paint(t.ramp(z + .10 * up, [(-.25, ICE4), (-.06, ICE3), (.08, ICE1), (.24, ICE1), (.42, ICE2)]))
    r, rim, k = t.scales(np.arctan2(t.x, z + .05) * .30, y, .085, 1.2)
    q = smoothstep(y, -.62, -.40) * smoothstep(up, -.2, .3)
    t.shade(.6 * q, rim, NIGHT).light(.30, q * smoothstep(r, .55, .95), ICE2).raise_(.010, r * q)
    t.paint(ICE4, smoothstep(up, .35, .75) * smoothstep(x, .16, .06) * smoothstep(y, -.40, -.60)).paint(ICE4, smoothstep(up, .3, .7) * smoothstep(np.abs(x - .185), .10, .04) * smoothstep(np.abs(y + .50), .24, .16))      # pale ridge of the nose, pale brows
    P_ = Pad(t, -y, z, np.abs(t.n[:, 0]) > .15)                           # the carver's lines: brow, lip, the roll of the snout
    ln = np.maximum.reduce([P_.line([(.10, .02), (.32, .10), (.52, .15), (.72, .14), (.96, .13), (1.15, .17)], .030, taper=.6), P_.line([(.42, -.045), (.70, -.028), (1.0, -.020), (1.22, .0)], .030, taper=.3)])
    t.paint(PALE, ln).raise_(.010, ln)
    for i in range(3):
        g = P_.line([(.78 + .11 * i, .085 - .0 * i), (.82 + .11 * i, .055), (.80 + .11 * i, .015)], .018, taper=.7)
        t.shade(.75, g, NIGHT).raise_(-.008, g)
    c = np.hypot(-y - 1.26, z - .245)
    sw = (np.abs(((np.arctan2(z - .245, -y - 1.26) / (2 * pi) - c / .115) % 1) - .5) < .13) * (c < .19) * (np.abs(t.n[:, 0]) > .45)
    t.paint(PALE, sw * 1.).raise_(.008, sw * 1.)
    k = np.hypot((-y - .62) / .15, (z - .165) / .060)
    t.paint(IR0, smoothstep(k, 1.25, 1.0) * (x > .10))
    t.paint('#3a1622', smoothstep(up, -.6, -.85) * smoothstep(y, -.45, -.55) * (z < .05))      # the roof of the mouth
    t.shade(.65, t.hollow, NIGHT)


HEAD0 = C[-1]
HT = unit(A(0, -1, -.10))
RH = quat((0, 0, 0))
m.bone('head', HEAD0, HEAD0 + A(0, -.6, 0), 'root')
m.bone('jaw', HEAD0 + A(0, -.34, -.08), HEAD0 + A(0, -.9, -.12), 'head')


def on_head(g, bone='head'):
    p0 = g._p0().copy() if g.p0 is not None else g.v.copy()
    g.move(*HEAD0)
    g.p0 = p0
    return m.add(g, bone)


on_head(dens(skull.paint('#ffffff').use('skin').brush(face), 1.7))
jaw = fuse([tr([(0, -.26, -.115), (0, -.60, -.135), (0, -.92, -.125), (0, -1.18, -.085)], [(.235, .085), (.175, .072), (.130, .060), (.090, .048)])], .022, 3, 1500)


def jaw_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, ICE4), (0, ICE3), (.55, ICE1), (.75, '#5a2432'), (1, '#7c3446')]))
    P_ = Pad(t, -t.y, t.z, np.abs(t.n[:, 0]) > .3)
    l = P_.line([(.40, -.115), (.80, -.105), (1.16, -.070)], .026)
    t.paint(PALE, l).raise_(.008, l).shade(.5, t.hollow, NIGHT)


on_head(dens(jaw.paint('#ffffff').brush(jaw_), 1.2), 'jaw')
for q, n in SIDES:
    p, nn = HS.ray((q * .10, -.62, .165), (q * 1, -.42, .22))
    m.bone('eye' + n, HEAD0 + p, HEAD0 + p + nn * .1, 'head')
    m.add(eye_(HEAD0 + p + nn * .006, nn, (q * .4, 1, .62), .085, .030), 'eye' + n)
    for y, x, l, r in ((-1.13, .100, .210, .036), (-.95, .125, .120, .028), (-.80, .145, .105, .026), (-.66, .165, .090, .024)):
        on_head(tube([(q * x, y, -.02), (q * x * 1.05, y - .015, -.02 - l * .55), (q * x * .98, y + .025, -.02 - l)], [r, r * .8, .003], 8, 3, sharp=180).paint('#eef4f2').use('bone'))
    for y, x, l, r in ((-1.06, .072, .170, .032), (-.86, .105, .100, .026), (-.70, .130, .090, .024)):
        on_head(tube([(q * x, y, -.11), (q * x * 1.10, y - .01, -.11 + l * .55), (q * x * 1.04, y + .02, -.11 + l)], [r, r * .8, .003], 8, 3, sharp=180).paint('#eef4f2').use('bone'), 'jaw')

# ---- horns like the stems of two ships: back, out, and rolled at the end
hn = spline(np.array([(.170, -.22, .20), (.29, .02, .36), (.43, .32, .42), (.54, .60, .30), (.58, .72, .06), (.58, .58, -.14), (.60, .38, -.12), (.62, .32, .03)]), 5)
hs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(hn, axis=0), axis=1))])


def horn(t):
    s = t.z
    a = np.arctan2(t.x, t.y)
    r = np.interp(s, [0, hs[-1]], [.115, .05])
    t.paint(t.ramp(s / hs[-1], [(0, IR1), (.25, IR2), (.6, ICE1), (1, ICE4)]))
    for s0, h_ in ((.34, .12),):
        belt(t, a * .105, s - s0, h_, 3, count=(2, 2 * pi * .105), line=.018, deep=.012)
    v = t.stripes(s + .03 * np.cos(a), .16, .10) * smoothstep(s, .55, .65)
    t.shade(.6, v, NIGHT).raise_(-.008, v)
    t.light(.25, np.exp(-((a - 0) / .5) ** 2), ICE4)


for q, _ in SIDES:
    g = tube(hn * [q, 1, 1], np.interp(hs / hs[-1], [0, .15, .7, .92, 1], [.185, .168, .115, .065, .030]), 18, 1, sharp=180).paint('#ffffff').use('bone').brush(horn)
    m.add(dens(g.move(*HEAD0), 1.3), 'head')
    BB = spline(np.array([(.235, -.52, -.05), (.36, -.52, -.24), (.40, -.38, -.52), (.33, -.30, -.82), (.38, -.42, -1.06)]), 4)      # a long lip thread on each side
    m.bone('barb1' + n if 0 else f'barb1{_}', HEAD0 + BB[0] * [q, 1, 1], HEAD0 + BB[8] * [q, 1, 1], 'head'); m.bone(f'barb2{_}', HEAD0 + BB[8] * [q, 1, 1], HEAD0 + BB[-1] * [q, 1, 1], f'barb1{_}')
    g = tube(BB * [q, 1, 1], np.interp(np.linspace(0, 1, len(BB)), [0, .3, 1], [.052, .034, .006]), 10, 1, sharp=180).grad(ICE1, ICE4, 'z', -1.0, -.1)
    m.add(g.move(*HEAD0), bones=[f'barb1{_}', f'barb2{_}'], power=5)
m.soft = [dict(bones=[f'barb1{n}', f'barb2{n}'], w=.38, gain=.9, amp=4, axis=(1, 0, 0), most=30) for _, n in SIDES]

# ================================================================ iron: a ring round the throat with the sign
s0 = LEN - .62
p_, d_, t_ = on_body(s0, 0)
Cc = at_s(s0)
sd_ = np.cross(d_, t_)
an = np.linspace(0, 2 * pi, 28, endpoint=False)
tor = strap(Skin(body, far=.7), [Cc] * 28, [d_ * cos(x) + sd_ * sin(x) for x in an], .30, .030, .055, True, 3, sides=12)


def torc(t):
    iron(t, np.full(len(t.p), .5))
    belt(t, t.z, t.x, .148, 3, count=(7, tor.long), line=.024, deep=.016)


wT = {b: np.full(len(tor.v), float(v[0])) for b, v in along(np.array([s0])).items()}
tor.w = ('map', wT, 0)
m.add(dens(tor.use('metal').brush(torc), 1.2))
R = .27
bs = brooch(R).brush(sign(R)).aim(Cc - d_ * (float(RAD(s0)) * .9 + .10) - t_ * .02, unit(-d_ + A(0, 0, -.1)), t_)
bs.w = ('map', {b: np.full(len(bs.v), float(v[0])) for b, v in along(np.array([s0])).items()}, 0)
m.add(dens(bs, 1.5))

# ================================================================ how it moves
FR0 = {}


def frame(p, t):
    n = back_(p[None], t[None])[0]
    return np.stack([np.cross(n, t), t, n], 1)


S_JOIN = SB[int(round((S_NECK - 2.4) / LEN * NB))]                                                          # bones up to here follow the ring, the others the neck
KN = [i for i in range(NB) if SB[i] >= S_JOIN - 1e-6]
REST = [at_s(s) for s in (S_JOIN, S_JOIN + (LEN - S_JOIN) * .33, S_JOIN + (LEN - S_JOIN) * .67, LEN)]
tan_ = lambda s: unit(at_s(min(s + .05, LEN)) - at_s(max(s - .05, 0)))
for i in range(NB):
    FR0[i] = frame(at_s(SB[i]), tan_(SB[i]))


def lay_out(slide, neck, head, lift=None):
    """live(): slide(f) metres the ring crawls; neck(f) -> offsets of three points of the neck (12 .. 9 numbers: middle, upper, top); head(f) = (pitch, yaw, roll);
    lift(f, s) metres a place of the ring rises."""
    def live(a, f):
        dl = float(slide(f)) if callable(slide) else slide
        o = np.asarray(neck(f), float).reshape(3, 3)
        base = [i for i in range(NB) if i not in KN]

        def ring_pt(s):
            q = at_s(np.clip(s, 0, S_JOIN + .3)) if s >= 0 else at_s(0) + tan_(.05) * s
            return q + A(0, 0, lift(f, s) if lift else 0)
        for i in base:
            w = 1 - smoothstep(SB[i], S_JOIN - 2.2, S_JOIN)              # near the neck the ring holds still
            s = SB[i] + dl * w
            p, q = ring_pt(s), ring_pt(s + .06)
            t = unit(q - ring_pt(s - .06))
            R_ = frame(p, t) @ FR0[i].T
            a.put(BN[i], p, Matrix(R_.tolist()).to_quaternion())
        sq = np.linspace(S_JOIN, LEN, 25)
        base_ = at_s(sq); k = (sq - S_JOIN) / (LEN - S_JOIN)
        up_ = lift(f, S_JOIN) if lift else 0
        add = np.stack([np.interp(k, [0, .12, .42, .72, 1], [0, 0, o[0, i], o[1, i], o[2, i]]) for i in range(3)], 1)
        for _ in range(6):
            add[1:-1] = (add[:-2] + 2 * add[1:-1] + add[2:]) / 4
        Q = base_ + add + UP * up_
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); d *= (LEN - S_JOIN) / d[-1]
        pt = lambda s: np.array([np.interp(s - S_JOIN, d, Q[:, i]) for i in range(3)])
        for i in KN:
            p = pt(SB[i]); t = unit(pt(min(SB[i] + .12, LEN)) - pt(max(SB[i] - .12, S_JOIN)))
            a.put(BN[i], p, Matrix((frame(p, t) @ FR0[i].T).tolist()).to_quaternion())
        h = np.asarray(head(f), float)
        a.put('head', Q[-1], quat(tuple(h)), 1.5)
    return live


def play(name, L, keys, slide, neck, head, lift=None, loop=False, step=2, **ev):
    lv = lay_out(slide, track(neck), track(head), lift)
    m.clip(name, L, Act(m, L, keys, lv, m.soft, loop, step).done(), loop=loop, **ev)
    a = Act(m, L, keys, lv)

    def at(f, p):
        a.P = a.poses[int(round(min(max(f, 0), L)))]; a.D = {}
        return np.array(a.at('head', p))
    return at


MOUTH = HEAD0 + A(0, -1.05, -.05)
Z9 = (0,) * 9
HD = (10, 0, 0)                                                          # it looks down on you
X = effects(m, hit=(0, -6.1, 1.0), ward=(0, -2.35, 1.75), R=1.75, big=1.5, ice=7, flakes=7, mouth=MOUTH, L=2.3)
m.stance({})
S_FRONT = float(np.interp(-4 * pi, ang[::-1], np.interp(np.arange(22) * 14, np.arange(len(C)), D_)[::-1]))      # the place of the ring that lies in front
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        play(n, 10, {0: {}}, 0, {0: Z9, 10: Z9}, {0: HD, 10: HD}, **e)
else:
    jaws = lambda *k: {f: {'jaw': (v, 0, 0)} for f, v in k}
    lids = lambda *k: {f: {e: dict(scale=(1, 1, v)) for e in ('eye.L', 'eye.R')} for f, v in k}
    IDLE = 120
    play('idle', IDLE, merge(jaws((0, 3), (40, 6), (80, 2), (IDLE, 3)), lids((0, 1), (70, 1), (74, .08), (79, 1), (IDLE, 1))), lambda f: .11 * sin(2 * pi * f / IDLE),
         {0: Z9, 30: (.03, 0, 0, .10, .02, .01, .16, 0, .02), 60: (0, .02, .02, 0, .05, .05, 0, .06, .07), 90: (-.03, 0, 0, -.10, .02, .01, -.16, 0, .02), IDLE: Z9},
         {0: HD, 30: (9, 3, 9), 60: (7, 0, 0), 90: (9, -3, -9), IDLE: HD}, lift=lambda f, s: .025 * sin(2 * pi * (f / IDLE - s / 6)) * smoothstep(s, .5, 3), loop=True, step=3)

    ATT, HIT = 84, 40
    REAR = (.05, .15, .10, .12, .55, .28, .10, 1.05, .30)
    THR = (0, -.35, -.10, 0, -1.10, -.35, 0, -1.55, -1.05)
    TH2 = (0, -.33, -.10, .10, -1.05, -.36, .22, -1.48, -1.02)
    TH3 = (0, -.33, -.10, -.10, -1.05, -.36, -.22, -1.48, -1.02)
    NK = {0: Z9, 16: REAR, 24: REAR, 34: THR, 44: TH2, 54: TH3, 68: (0, -.08, 0, 0, -.3, .05, 0, -.4, -.1), ATT: Z9}
    HK = {0: HD, 16: (-8, 0, 0), 24: (-14, 0, 0), 34: (6, 0, 0), 44: (6, 0, 7), 54: (6, 0, -7), 68: (12, 0, 0), ATT: HD}
    SL = lambda f: float(pchip([0, 20, 36, 60, ATT], [0, -.45, .55, .30, 0], f))
    K = merge(jaws((0, 3), (16, 8), (24, 14), (31, 40), (54, 36), (64, 6), (ATT, 3)), lids((0, 1), (20, .55), (34, 1.15), (60, 1), (ATT, 1)))
    at = play('attack', ATT, K, SL, NK, HK, hit=HIT)
    MR = MOUTH - HEAD0 + HEAD0
    mo = lambda f: at(f, MR)
    frost(m, K, HIT - 8, mo, (0, 0, 0), 2, 1.0)
    X0 = dict(K)
    blow(m, K, HIT, stay=20)
    whirl(m, K, 5, 30, 1.05)
    play('attack', ATT, K, SL, NK, HK, hit=HIT)

    DEF, GA, GB = 72, 17, 52                                             # he lays the ring before himself like a wall
    LOW = (0, .10, -.10, 0, .35, -.45, 0, .62, -.80)
    LO2 = (0, .12, -.12, 0, .45, -.52, 0, .80, -.92)
    wall = lambda f, s: .62 * float(pchip([0, 5, 15, 29, 33, 40, GB, DEF], [0, 0, 1, 1, .86, 1, 1, 0], f)) * math.exp(-((s - S_FRONT) / 1.9) ** 2)
    K = merge(jaws((0, 3), (14, 12), (32, 24), (42, 12), (DEF, 3)), lids((0, 1), (14, .7), (32, .4), (42, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 30)
    play('defend', DEF, K, lambda f: float(pchip([0, 15, GB, DEF], [0, .5, .62, 0], f)), {0: Z9, 14: LOW, 29: LOW, 33: LO2, 41: LOW, GB: LOW, DEF: Z9},
         {0: HD, 14: (4, 0, 0), 32: (10, 0, 0), GB: (4, 0, 0), DEF: HD}, lift=wall, guard=(GA, GB))

    SUM = 84                                                             # the ring breaks through the ice, the neck follows, he looks round and breathes
    rise = lambda f, s: -1.55 * (1 - float(smoothstep(f - 5 * (1 - s / LEN), 1, 24))) - 3.6 * float(smoothstep(s, S_JOIN - 2.4, S_JOIN)) * (1 - float(smoothstep(f, 14, 44)))
    K = merge(jaws((0, 0), (44, 0), (52, 34), (66, 30), (SUM, 3)), lids((0, .1), (36, .1), (46, 1.2), (SUM, 1)))
    NK = {0: (0, .2, 0, 0, .7, -.3, 0, 1.0, -.6), 34: (0, .1, 0, 0, .5, -.1, 0, .8, -.2), 50: (0, .05, .05, 0, .2, .12, 0, .35, .22), 66: (0, .05, .05, 0, .2, .12, 0, .35, .22), SUM: Z9}
    HK = {0: (30, 0, 0), 36: (26, 0, 0), 50: (-26, 0, 0), 66: (-24, 0, 0), SUM: HD}
    SL = lambda f: float(pchip([0, 40, SUM], [-1.9, 0, 0], f))
    at = play('summon', SUM, K, SL, NK, HK, rise)
    blow(m, K, 6, (0, -1.75, .3), stay=14)
    whirl(m, K, 14, 50, 1.3)
    frost(m, K, 53, lambda f: at(f, MR), (-34, 0, 0), 2, .7)
    play('summon', SUM, K, SL, NK, HK, rise)


def card():
    K = {f: {'jaw': (30, 0, 0)} for f in (0, 4, 8)}
    N9 = (.1, .15, 0, .25, .25, .05, .35, .25, -.05)
    play('card', 8, K, 0, {0: N9, 8: N9}, {0: (2, 4, 18), 8: (2, 4, 18)})


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=34, pitch=9, zoom=1.12), ao_tint=NIGHT)
