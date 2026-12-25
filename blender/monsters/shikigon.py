"""Shikigon, Night of a Hundred Faces: the blade of the new moon and the masked shogun in one body. A tall lord in smooth indigo lacquer, a pale mask over a
vermilion jaw, great horns and a white mane; one blade of moonlight, one of embers; two arms of smoke rise behind him, and round him hangs a hall of sleeping
masks, only one of them awake. A ring of gold light, broken into two halves, stands behind his head.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_ring0 = ring


def _kit_ring(*a, **k):
    g = _ring0(*a, **k); g.sharp = 180                                   # round already: nothing to soften
    return g

m = Human('shikigon', 'Shikigon, Night of a Hundred Faces', H=3.28, build=dict(mix=1.02, wide=1.10, legs=1.05, jaw=.6, heads=7.8, arm=1.0), attribute='DARK', type='Fiend',
          level=8, atk=2900, defense=2200, range='melee', reach=3.7, deck='Shadow', role='fusion', accent='#ffd27a',
          lore='When the shogun bowed to the moonless blade, the hall counted a hundred faces and one shadow. '
               'Ninety-nine are asleep; pray that you never learn which one is looking at you.')
m.budget = 120000
_add = m.add


def add(g, *a, **k):
    if g.mat not in ('metal', 'gem') and g.sharp < 180:
        g = g.copy(); g.sharp = 180                                      # inlays are round already: nothing to soften
    return _add(g, *a, **k)


m.add = add
U = m.U
N0, N1, N2, N3 = '#1c1a4a', '#343078', '#5a55b0', '#a09de8'             # midnight indigo, dark to light
GO, GO2, PALE, IVORY = '#e9b851', '#8d6420', '#f4f2fb', '#efe4cc'
INK, RED, RED2, RED0 = '#211f4a', '#cf3329', '#8c1a1a', '#4a0f1c'
L0, L1, L2 = '#fff3c4', '#ffd469', '#e8952a'                            # the gold light
M0, M1, M2, M3 = '#ffffff', '#cfe2ff', '#7f9df0', '#3a35a0'             # moonlight
E0, E1, E2, E3 = '#fff0c0', '#ffae4a', '#f2471f', '#8a1220'             # embers

m.hands(left=232, right=232)
for q in (1, -1):
    g_, ax, pn = m.grip[q]
    m.grip[q] = (g_ - q * np.cross(ax, pn) * .150 * U - pn * .19 * U, ax, pn)
m.suit(INK, lines=False)
_sl = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _sl(s, P, N, W, closed, n, step or (.048 if isinstance(s, _hk.Form) else .115) * U)


def line(S, pts, off=.03, r=.009, col=GO, back=False, mirror=False, ends=.25, n=None, mat='metal', flat=.8):
    """Fine raised line work, thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 1.6, 12, 54))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [x for x in (S.spot(sx * x + .017, z + .011, back) for x, _, z in Q) if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), flat, False, Wt, col, 6 if r < .02 else 8, mat)
        m._put(g, g.cordw)


def stone(at, r, col, bone, set_=GO):
    p, n, _ = at
    R = r * U
    m.add(_kit_ring(R * 1.10, R * .24, 22, 8).aim(p + n * R * .06, n).paint(set_).use('metal'), bone)
    g = ball((R, R, R * .62), 16, 8).grad(tuple(np.array(rgb(col)) * .30), tuple(mix(col, '#ffffff', .12)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


def plate_(o, d, nr, L, W, bone, bend=0, cols=(N0, N1, N2), cup=-.30, thick=.040, curl=0, shape=None, trim=GO, r=.013, sides=16, inner=True, crest=0):
    """One big lacquer shell with a rolled gold edge and, inside it, one fine second line."""
    s_ = shape or bud(15, .30, .62, .55)
    g = petal(o, d, nr, L * U, W * U, bend, s_, thick * U, cup, sides, curl, crest)
    n = (len(g.v) - 2) // sides
    G = g.v[:n * sides].reshape(n, sides, 3)
    tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], cols[0])
    m.add(g.use('bone'), bone)
    if trim:
        ctr = G.mean(1)
        l, r_ = G[:, 0], G[:, sides // 2]
        nn = np.cross(np.gradient(ctr, axis=0), r_ - l)
        nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12
        nn *= np.sign(nn @ np.asarray(nr, float))[:, None]
        m.add(cord(np.vstack([l, r_[::-1]]), np.vstack([nn, nn[::-1]]), r * U, .9, False, None, trim), bone)
        if inner:
            a, b = G[1:-3, 1], G[1:-3, sides // 2 - 1]
            P = np.vstack([a, b[::-1]]) + np.vstack([nn[1:-3], nn[1:-3][::-1]]) * .004 * U
            m.add(cord(P, np.vstack([nn[1:-3], nn[1:-3][::-1]]), r * .42 * U, .9, False, None, trim), bone)
    return G


# ---------------------------------------------------------------- the head: pale mask, vermilion jaw, lacquer helmet, horns, mane
F = m.mask((IVORY, PALE), eye='#ff9c1f', trim=GO, slant=.50, lower=146.2, upper=160.5, side=1.12, holes=1.22, off=.040, keel=.070, muzzle=.055, wide=.92, brow=.045, jaw=.30)
jl = lambda c: 148.2 + .34 * c.ax - 1.2 * np.exp(-(c.ax / 1.6) ** 2)
F.shell(lambda c: lo(jl(c) - c.z, (1.22 - c.aa) * 9, c.z - 139.4 + .10 * c.ax), .068, lambda c: ramp([(0, RED2), (.6, RED), (1, '#e8553a')], (c.z - 139) / 11), GO, mat='bone', trim_r=.011, double=False, relax=2)
F.shell(lambda c: lo(hi(c.z - 157.6 + .16 * c.ax + 1.8 * np.exp(-(c.ax / 1.8) ** 2) - 8 * smoothstep(c.aa, 1.0, 1.35), (c.aa - 1.16) * 9), c.z - 142.0 - 1.0 * cos(c.az * 2)), .092,
        lambda c: ramp([(0, N0), (.5, N1), (1, N2)], (c.z - 143) / 22), GO, mat='bone', trim_r=.016, relax=3)
HP = lambda x, y, z: m.HC + A(x, y, z) * U
line(F, [(5.8, 147.2), (4.6, 145.0), (3.0, 143.3), (1.5, 142.6)], off=.080, r=.013, col=GO, mirror=True, ends=.15)
line(F, [(6.6, 155.6), (4.4, 154.4), (2.0, 153.6)], off=.048, r=.024, col='#2a2338', mirror=True, ends=.10, mat='bone', flat=.5)      # brush brows
line(F, [(7.0, 149.4), (5.6, 148.9), (4.4, 148.7)], off=.047, r=.016, col=RED, mirror=True, ends=.12, mat='bone', flat=.5)
for q in (1, -1):
    # the horns: ivory, one calm curve, gold at the root
    P = spline([HP(q * .30, -.20, .40), HP(q * .52, -.30, .62), HP(q * .78, -.34, .98), HP(q * .80, -.30, 1.42), HP(q * .60, -.24, 1.78)], 7)
    k = np.linspace(0, 1, len(P))
    r = .120 * (1 - k ** 1.7) + .012
    g = tube(P, r * U, 16, 1, sharp=180)
    g.col[:, :3] = ramp([(0, '#b79c74'), (.35, IVORY), (.8, PALE), (1, '#ffffff')], np.clip(((g.v - P[0]) @ unit(A(q * .25, 0, 1))) / (1.45 * U), 0, 1))
    m.add(g.use('bone'), 'head')
    for i, w in ((3, 0), (7, 0)):
        T = unit(P[i + 1] - P[i - 1])
        m.add(_kit_ring(r[i] * U * 1.03, .022 * U, 28, 10).aim(P[i], T).paint(GO).use('metal'), 'head')
o = F.spot(0, 158.6)                                                     # brow stone between two small leaves of gold
stone((o[0] + o[1] * .10 * U, unit(o[1] + UP * .2), None), .085, RED, 'head')
for q in (1, -1):
    m.add(tone(petal(o[0] + o[1] * .085 * U + A(q * .08, 0, 0) * U, A(q, .22, .42), o[1], .40 * U, .13 * U, 10, bud(11, .6, .5, .4), .030 * U, -.2, 12), [(0, GO2), (.5, GO), (1, L1)]).use('metal'), 'head')
# crest ridge
P = np.array([F.V[np.argmax(((F.V - m.HC) / np.linalg.norm(F.V - m.HC, axis=1, keepdims=True)) @ unit(A(0, -cos(math.radians(a)), sin(math.radians(a)))))] for a in np.linspace(58, 172, 15)])
for _ in range(3):
    P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .6
Nn = P - m.HC; Nn /= np.linalg.norm(Nn, axis=1, keepdims=True)
k = np.linspace(0, 1, 15)
g = sweep(P + Nn * .105 * U, Nn, .050 * U * (sin(pi * (k * .9 + .05)) ** .5), .035 * U, 0, 12)
m.add(g.paint(GO).use('metal'), 'head')
# neck guard: two broad curved shells, open in front
for i, (r0, z0, r1_, z1_) in enumerate(((.50, .02, .80, -.40), (.47, -.20, .66, -.62))):
    a_ = np.linspace(math.radians(62), math.radians(298), 34)
    rows = []
    for t, o_ in [(x, .018) for x in np.linspace(0, 1, 7)] + [(1.02, 0)] + [(x, -.018) for x in np.linspace(1, 0, 7)]:
        rr = r0 + (r1_ - r0) * t ** 1.4 + o_; zz_ = z0 + (z1_ - z0) * t
        flare = .10 * t * np.abs(sin(a_)) ** 2
        rows.append(m.HC + np.stack([(rr + flare) * sin(a_), -rr * cos(a_) * 1.02, np.full(34, zz_) + .10 * t * np.abs(sin(a_)) ** 3], 1) * U)
    R = np.array(rows)
    n_, k_ = R.shape[:2]
    f_ = [(a * k_ + b, a * k_ + b + 1, (a + 1) * k_ + b + 1, (a + 1) * k_ + b) for a in range(n_ - 1) for b in range(k_ - 1)]
    g = Geo(R.reshape(-1, 3), f_, sharp=180)
    if (g.normals()[:k_] * (R[0] - m.HC)).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    tt = np.repeat(np.concatenate([np.linspace(0, 1, 7), [1.02], np.linspace(1, 0, 7)]), k_)
    g.col[:, :3] = ramp([(0, N0), (.6, N1), (1, N2)], np.clip(tt, 0, 1))
    g.tint(RED0, np.repeat(np.arange(n_) > 7, k_) * 1.0)
    m.add(g.use('bone'), 'head')
    rim = np.vstack([R[0:8, 0], R[7], R[7::-1, -1]])
    m.add(cord(rim, rim - m.HC, .015 * U, 1, False, None, GO), 'head')
    m.add(cord(R[5], R[5] - m.HC, .010 * U, .8, False, None, RED, 6, 'cloth'), 'head')
MANE = ('#8f93b8', '#dfe2f4', '#ffffff')                                 # the white mane falls out under the guard
rn = np.random.default_rng(5)
back_y = m.torso(pi, 128)[1]
CH = {}
for nm, x in (('maneL', .34), ('maneM', 0), ('maneR', -.34)):
    CH[nm] = m.chain(nm, [HP(x, .52, -.18), HP(x * 1.3, .92, -.80), HP(x * 1.5, 1.05, -1.65), HP(x * 1.4, 1.22, -2.55)], 'head')
    m.soft.append(dict(bones=CH[nm], w=.40, gain=.9, amp=2.4, phase=x * 4, most=34))
for j, (n, dy, W, L) in enumerate(((8, 0, .33, 2.5), (7, .085, .30, 2.15), (5, .160, .25, 1.7))):
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2 + .15) * (.52 - .07 * j) + rn.uniform(-.02, .02)
        t = np.linspace(0, 1, 14)
        L_ = L * rn.uniform(.86, 1.06) * (1 - .22 * abs(x) / .5)
        ph = rn.uniform(0, 6)
        P = np.stack([x * (1 + .42 * t) + .07 * sin(t * 6 + ph) * t, .40 + dy + .50 * sin(np.minimum(t * 1.9, 1) * pi / 2) + .20 * t ** 2 - .30 * abs(x) * (1 - t) + .05 * sin(t * 5 + ph), -.05 - .10 * j - L_ * t ** 1.10], 1) * U + m.HC
        g = lock(P, A(x * .8, 1, .25), W * U, .060 * U, MANE, 4, 40 * j + i, .30, .50, .55)
        f = np.clip(g.t * 3 * L_ / 2.5, 0, 2.999)
        s_ = np.clip(x / .34, -1, 1)
        w = {'head': 1 - smoothstep(f, 0, .6)}
        for nm, h in (('maneL', max(s_, 0)), ('maneM', 1 - abs(s_)), ('maneR', max(-s_, 0))):
            for c, b in enumerate(CH[nm]):
                up = smoothstep(f, 0, .6) if c == 0 else smoothstep(f, c - .4, c + .4)
                w[b] = up * (1 - (smoothstep(f, c + .6, c + 1.4) if c < 2 else 0)) * h
        g.w = ('map', {b: v for b, v in w.items() if np.max(v) > 0}, 0)
        m.add(g)

# ---------------------------------------------------------------- body: one great cuirass, a sash, a broken ring for a sign
m.gorget((N0, N1), 1, None, 140.6, 1.0)
m.shell(lambda c: lo(c.trunk + 2, c.z - 93, 136.0 - c.z), .022, lambda c: ramp([(0, N0), (1, N1)], (c.z - 95) / 38), None, mat='cloth')
up_ = lambda c: 131.0 + 1.0 * smoothstep(c.ax, 0, 6) - .075 * np.maximum(c.ax - 5, 0) ** 1.6 - c.z
m.shell(lambda c: lo(c.z - 101.5 + .32 * np.maximum(9 - c.ax, 0) * (c.y < 0), up_(c), c.trunk + 2), .074, lambda c: ramp([(0, N0), (.5, N1), (1, N2)], (c.z - 101) / 28), GO, mat='bone', trim_r=.015, relax=14, double=True)
line(m, [(1.6, 124.6), (6.0, 126.6), (11.0, 125.2), (14.2, 121.0)], off=.088, r=.010, mirror=True)
line(m, [(2.2, 109.0), (6.6, 108.2), (11.0, 110.6), (13.6, 114.6)], off=.088, r=.010, mirror=True)
line(m, [(2.2, 109.0), (6.6, 108.2), (11.0, 110.6), (13.6, 114.6)], off=.088, r=.010, mirror=True, back=True, n=12)


def broken_ring(at, back, R, bone, r=.030):
    """The sign: a ring of gold in two halves round a stone, one half pale as the moon, one red."""
    p, n, _ = at
    y = unit(UP - n * n[2]); x = np.cross(y, n)
    for q, c in ((1, GO), (-1, GO)):
        t = np.radians(np.linspace(-72, 72, 16))
        k = np.linspace(0, 1, 16)
        P = p + n * .010 * U + (np.outer(q * cos(t), x) + np.outer(sin(t), y)) * R * U + np.outer(np.full(16, q * .014), y) * U
        m.add(sweep(P, n, r * U * (.35 + .65 * sin(pi * k) ** .6), .024 * U, 0, 10).paint(c).use('metal'), bone)


p, n, w_ = m.spot(0, 117.2)
at = (p + n * .100 * U, unit(n + A(0, 0, .1)), None)
broken_ring(at, False, .30, 'chest'); stone(at, .115, RED, 'chest')
p, n, w_ = m.spot(0, 119.5, True)
at = (p + n * .100 * U, n, None)
broken_ring(at, True, .36, 'chest', .036); stone(at, .10, '#8fb8ff', 'chest')
m.belt(99.4, .52, .070, RED2, None, thick=.050, mat='cloth')
a = np.linspace(-pi, pi, 40, endpoint=False)
for z in (102.4, 96.4):
    P = m.torso(a, z, .130 * U)
    m.fit(cord(P, np.stack([sin(a), -cos(a), 0 * a], 1), .026 * U, 1, True, None, GO, 6, 'metal'))
f_ = m.torso(np.zeros(1), 99.4, np.array([.17 * U]))[0]
broken_ring((f_, FRONT, None), False, .19, 'hips', .026); stone((f_, FRONT, None), .085, '#8fb8ff', 'hips')

# ---------------------------------------------------------------- shoulders: a dome and two broad shells each
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    S, E = m.P['shoulder'] * [q, 1, 1], m.P['elbow'] * [q, 1, 1]
    ou = unit(A(q, -.05, .30)); dn = unit(A(q * .42, 0, -1)); dn = unit(dn - ou * (dn @ ou))
    sq = (np.linspace(0, 1, 11), np.array([.62, .80, .92, .98, 1.0, 1.0, 1.0, 1.0, .98, .90, .66]))
    for k, (up, L, W, off) in enumerate(((.02, 1.22, 1.22, .24), (.20, .98, 1.34, .38))):
        o = S + ou * off * U - dn * up * U + A(0, 0, .10) * U
        G = plate_(o, dn, ou, L, W, 'upper' + n_, 14, (N0, N1, N2), -.44, .050, 14, sq, GO, .016, 18, k == 1)
        if k:
            mid = G[5].mean(0) + (G[5, 4:6].mean(0) - G[5].mean(0)) * 1.0      # the sign of the fused, on each arm
            broken_ring((mid + ou * .02 * U, ou, None), False, .27, 'upper' + n_, .034)
            stone((mid + ou * .02 * U, ou, None), .075, RED if q > 0 else '#8fb8ff', 'upper' + n_)
    m.pauldron(q, .56, (N1, N2), 1, GO, None, 'bone', .72)
    c = S + unit(A(q * .62, 0, .80)) * (.56 * .72) * U - UP * .10 * U
    stone((c, unit(A(q * .62, 0, .80)), None), .105, RED if q > 0 else '#8fb8ff', 'upper' + n_)

# ---------------------------------------------------------------- arms and legs
m.shell(lambda c: lo((c.up - .25) * 29, (1.03 - c.up) * 29, c.arm + 1), .034, lambda c: ramp([(0, N1), (1, N0)], .5 + .5 * sin(c.up * 20)), None, lift=lambda c: .055 * sin(np.clip((c.up - .25) / .78, 0, 1) * pi))
m.shell(lambda c: lo((c.fo - .10) * 24, (1.00 - c.fo) * 24, c.arm), .040, lambda c: ramp([(0, N3), (.4, N2), (1, N0)], (c.fo - .1) / .9), GO, mat='bone', trim_r=.014, double=True, lift=lambda c: .050 * smoothstep(c.fo, .60, .10))
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o, e = (m.limb('fore' + n_, np.array([t_]), np.array([q * 1.25]), np.array([.085 * U]))[0] for t_ in (.86, .10))
    nr = unit(o - (m.P['wrist'] * [q, 1, 1] * .8 + m.P['elbow'] * [q, 1, 1] * .2))
    plate_(o, e - o, nr, 1.05, .40, 'fore' + n_, 2, (N1, N2, N3), -.30, .036, 16, bud(13, .45, .55, .5), GO, .011, 14, False)
fold = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y) * 6)
m.shell(lambda c: lo((c.th + .16) * 40, (1.08 - c.th) * 40, c.leg + 9, 92 - c.z, -c.arm - 2), .040, lambda c: ramp([(0, N0), (1, N1)], .5 + .5 * fold(c)), None,
        lift=lambda c: (.15 * (.42 + .58 * smoothstep(c.ax, 4, 10)) * sin(np.clip((c.th + .02) / 1.10, 0, 1) ** 1.35 * pi) ** .8 + .018 * fold(c) * smoothstep(c.th, 0, .3)))
m.shoes(N1, INK, trim=GO)
m.shell(lambda c: lo((c.sh - .10) * 37 + 3.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.92 - c.sh) * 37, c.leg), .060, lambda c: ramp([(0, N3), (.4, N2), (1, N0)], c.sh), GO, mat='bone', trim_r=.015, double=True)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.40]), np.array([0.]), np.array([.080 * U]))[0]
    plate_(o, UP, FRONT, .92, .54, 'shin' + n_, -10, (N1, N2, N3), -.32, .040, 22, bud(14, .35, .55, .55), GO, .012, 14, False)
    stone((o + UP * .42 * U + FRONT * .085 * U, unit(FRONT + UP * .1), None), .070, RED, 'shin' + n_)

# ---------------------------------------------------------------- the long coat: night outside, vermilion inside
m.skirt(97.0, 3.75, 1.15, gap=1.35, pleats=9, col=(N0, N1), inside=RED2, trim=GO, off=.10, deep=.085, nb=10, seg=66, line=False,
        hem=lambda a: .80 + .22 * float(smoothstep(abs(a), .8, 2.8)))
for a_, L, W in ((.86, 1.55, .92), (-.86, 1.55, .92), (1.80, 1.75, 1.0), (-1.80, 1.75, 1.0)):
    r_ = A(sin(a_), -cos(a_), 0)
    o = m.torso(np.array([a_]), 97.0, np.array([(.175 + .04 * (abs(a_) < 1)) * U]))[0]
    b = f'sk{int(round((a_ % (2 * pi)) / (2 * pi) * 10)) % 10}'
    plate_(o, -UP + r_ * .34, r_, L, W, b, 4, (N0, N1, N2), -.32, .044, 12, sq, GO, .015, 16)
m.panel(0, 97.0, 2.65, .84, (N0, N1), GO, off=.16, tip=.55, prefix='tab', inside=RED2)
m.panel(pi, 97.0, 3.05, 1.05, (N1, N2), GO, off=.30, flare=1.28, tip=.55, prefix='train', inside=RED2)
for a_, off, fl, L_, pre, qs in ((0, .16, .18, 2.65, 'tab', .66), (pi, .30, 1.28, 3.05, 'train', .60)):
    r_ = A(sin(a_), -cos(a_), 0)
    o = m.torso(np.array([a_]), 97.0, np.array([off * U]))[0]
    broken_ring((o - UP * qs * L_ * U + r_ * (fl * (1 - (1 - qs) ** 1.7) + .035) * U, unit(r_ + UP * fl * .30), None), False, .25 if a_ == 0 else .34, pre + '0b', .032)

# ---------------------------------------------------------------- the ring of gold light, broken into two halves, behind his head
RC = m.HC + A(0, .62, .22) * U
RR = 1.22 * U
for q in (1, -1):
    n_ = 'haloL' if q > 0 else 'haloR'
    m.bone(n_, RC, RC + UP * .3, 'chest')
    t = np.radians(np.linspace(-80, 80, 32)); k = np.linspace(0, 1, 32)
    P = RC + np.stack([q * RR * cos(t), 0 * t, RR * sin(t)], 1) + A(q * .03, 0, q * .06) * U
    w = .115 * sin(pi * (k * .92 + .04)) ** .55
    m.add(sweep(P, FRONT, U * w, .030 * U, 0, 14, 0, True, .8).paint(GO).use('metal'), n_)
    for s_ in (1, -1):
        g = sweep(P + FRONT * s_ * .026 * U, FRONT * s_, U * w * .62, .014 * U, 0, 8)
        g.col[:, :3] = ramp([(0, L2), (.5, L0), (1, L2)], g.t)
        m.add(g.use('glow:#ffcf5a'), n_)
    for i in range(5):                                                   # short rays, long in the middle
        b0 = math.radians(-52 + 26 * i)
        d = A(q * cos(b0), 0, sin(b0)); L_ = (.20, .30, .38, .30, .20)[i]
        o = RC + d * (RR + .10 * U) + A(q * .03, 0, q * .06) * U
        m.add(tone(petal(o, d, FRONT, L_ * U, .105 * U, 0, bud(9, .5, .45, .35), .040 * U, 0, 10), [(0, GO2), (.4, GO), (1, L1)]).use('metal'), n_)

# ---------------------------------------------------------------- two arms of smoke
SMK = [(0, N0), (.35, N1), (.65, N2), (.88, N3), (1, PALE)]
SM = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    S0 = m.P['chest'] * [0, 1, 0] + A(q * .42, .50, 0) * U + UP * m.M(A(0, 0, 1.32))[2]
    E0_ = S0 + A(q * 1.85, .60, .30) * U
    W0_ = E0_ + A(q * 1.75, -.40, .18) * U
    dH = unit(W0_ - E0_)
    m.bone('smu' + n_, S0, E0_, 'chest'); m.bone('smf' + n_, E0_, W0_, 'smu' + n_); m.bone('smh' + n_, W0_, W0_ + dH * .5 * U, 'smf' + n_)
    span = np.linalg.norm(W0_ - S0) + 1.7 * U
    col_ = lambda g: ramp(SMK, np.clip(((g.v - S0) @ dH) / span, 0, 1) ** 1.15)
    g = tube([S0 - A(q * .25, .05, .1) * U, S0 + (E0_ - S0) * .40, E0_, E0_ + (W0_ - E0_) * .40, W0_, W0_ + dH * .40 * U, W0_ + dH * .72 * U],
             [(.14 * U, .14 * U), (.30 * U, .30 * U), (.225 * U, .225 * U), (.285 * U, .285 * U), (.165 * U, .150 * U), (.330 * U, .165 * U), (.26 * U, .10 * U)], 16, 5, up=FRONT, sharp=180)
    g.col[:, :3] = col_(g)
    m.add(g.use('skin'), bones=['smu' + n_, 'smf' + n_, 'smh' + n_], power=6)
    for i, (h, L_, sp, w_) in enumerate(((.25, 1.12, .24, .088), (.085, 1.30, .07, .094), (-.085, 1.24, -.09, .092), (-.245, 1.00, -.27, .082), (.24, .92, .95, .092))):
        o = W0_ + dH * (.56 if i < 4 else .18) * U + UP * h * U                # long fingers that run out into claws
        d = unit(dH + UP * sp + FRONT * (.38 if i == 4 else .04))
        P = np.array([o - d * .16 * U, o + d * L_ * .24 * U + A(0, .02, 0) * U, o + d * L_ * .50 * U + A(0, .035, 0) * U, o + d * L_ * .76 * U - A(0, .03, 0) * U, o + d * L_ * U - A(0, .19, 0) * U])
        g = tube(P, np.array([w_, w_ * .92, w_ * .98, w_ * .62, .010]) * U, 10, 4, sharp=180)
        g.col[:, :3] = col_(g); g.tint(PALE, smoothstep(np.clip(((g.v - o) @ d) / (L_ * U), 0, 1), .62, .95) * .8)
        a_ = m.bone(f'sf{i}a' + n_, o, P[2], 'smh' + n_); b_ = m.bone(f'sf{i}b' + n_, P[2], P[-1], a_)
        m.add(g.use('skin'), bones=[a_, b_], power=8)
    for i in range(6):                                                   # smoke that winds round the arm and tears off behind it
        s0 = .04 + .145 * i
        k = np.linspace(0, 1, 15)
        base = lambda s: S0 + (E0_ - S0) * np.minimum(s * 2, 1)[:, None] + (W0_ - E0_) * np.maximum(s * 2 - 1, 0)[:, None]
        s = np.clip(s0 + .30 * k, 0, 1)
        an = i * 2.1 + k * 3.6 * q
        r = (.31 + .05 * sin(k * 4)) * (1 - .1 * k) * U
        P = base(s) + np.outer(r * cos(an), UP) + np.outer(r * sin(an), A(0, 1, 0)) + np.outer(k * sin(2.7 * k) * .62 * U, unit(A(-q * .10, 1, .05))) + np.outer(k * (1 - cos(2.7 * k)) * .60 * U, UP)      # curls up like smoke
        nr = np.outer(cos(an), UP) + np.outer(sin(an), A(0, 1, 0)) + A(0, .2, .1)
        g = sweep(P, nr, U * (.150 * sin(pi * (k * .94 + .05) ** .8) + .004), .016 * U, .2, 8)
        g.col[:, :3] = ramp([(0, N1), (.5, N2), (.85, N3), (1, PALE)], g.t)
        m.add(g.use('skin'), 'smu' + n_ if s0 < .42 else 'smf' + n_)
    SM[q] = (S0, E0_, W0_)

# ---------------------------------------------------------------- the hall of masks
MH = .245                                                                # half the height of a mask, metres


def mask_shape(kind):
    """Outline radius r(angle) and depth y(x, z) of a mask that looks towards -Y."""
    def rad(a):
        c, s = cos(a), sin(a)
        chin = np.maximum(-s, 0)
        w = {'calm': .70, 'fox': .74, 'oni': .82}[kind]
        rx = w * (1 - {'calm': .30, 'fox': .62, 'oni': .20}[kind] * chin ** 1.5)
        return MH / np.sqrt((c / rx) ** 2 + s ** 2)

    def pt(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        t = np.clip(np.hypot(x, z) / rad(np.arctan2(z, x)), 0, 1)
        X, Z = x / MH, z / MH
        y = .50 * (1 - t ** 2.4) + .10 * np.exp(-(X / .10) ** 2 - ((Z + .02) / .30) ** 2) + .07 * np.exp(-((Z - .32) / .13) ** 2) * (1 - t ** 4) - .08 * np.exp(-((np.abs(X) - .30) / .15) ** 2 - ((Z - .10) / .12) ** 2) + .04 * np.exp(-(X / .22) ** 2 - ((Z + .55) / .14) ** 2)
        if kind == 'fox':
            y = y + .16 * np.exp(-(X / .20) ** 2 - ((Z + .42) / .30) ** 2)
        return np.stack([x, -y * MH, z], -1)
    return rad, pt


def mask(kind, cols, ink, bone, c, awake=False, horn=None):
    rad, pt = mask_shape(kind)
    a_ = np.linspace(0, 2 * pi, 24, endpoint=False)
    rows = [np.stack([.90 * rad(a_) * cos(a_), 0 * a_ + .035, .90 * rad(a_) * sin(a_)], 1)] + [pt(rad(a_) * t * cos(a_), rad(a_) * t * sin(a_)) for t in (1.0, .96, .84, .68, .50, .32, .14)] + [pt(np.array([0.]), np.array([0.]))]
    g = rings(rows, True)
    k = np.clip((g.v[:, 2] / MH + 1) / 2, 0, 1)
    g.col[:, :3] = ramp([(0, cols[0]), (.6, cols[1]), (1, cols[2])], k)
    g.tint(N0, g.v[:, 1] > .02)
    put = lambda x, mt: m.add(x.move(*c).use(mt), bone)
    put(g, 'bone')
    P = pt(rad(a_) * cos(a_), rad(a_) * sin(a_))
    put(cord(P, P, .0085, 1, True, None, GO), 'metal')
    deco = lambda x, z, w, col, mt='bone', lift=.004: put(cord(pt(np.asarray(x) * MH, np.asarray(z) * MH) + A(0, -lift, 0), FRONT, np.asarray(w) * MH, .5, False, None, col, 6, mt), mt)
    u = np.linspace(-1, 1, 7)
    for q in (1, -1):
        if not awake:                                                    # asleep: one soft line for each lid
            deco(q * .32 + .17 * u, .08 - .075 * (1 - u ** 2) + (.05 * u * q if kind != 'calm' else 0), .024 * (1.1 - u ** 2) + .004, ink)
        deco(q * (.34 + .17 * u), .36 + (.12 if kind == 'oni' else .06) * u + .05 * (1 - u ** 2) + (.10 if kind == 'calm' else 0), .040 * (1.05 - u ** 2) + .004, ink)
        if kind == 'fox':
            for j in range(2):
                deco(q * (.40 + .10 * u), -.16 - .14 * j + .05 * u, .022 * (1.1 - u ** 2) + .003, RED)
            put(tone(petal(A(q * .34, -.12, .74) * MH, A(q * .30, .05, 1), FRONT, .62 * MH, .40 * MH, 0, bud(9, .55, .75, .3), .05 * MH, -.3, 10), [(0, cols[1]), (.6, cols[2]), (1, RED)]), 'bone')
        if horn:
            P = spline([A(q * .36, -.30, .62) * MH, A(q * .52, -.44, .92) * MH, A(q * .54, -.40, 1.30) * MH], 5)
            put(tone(sweep(P, FRONT, MH * np.linspace(.115, .018, len(P)), MH * np.linspace(.115, .018, len(P)), 0, 10), [(0, horn), (1, PALE)]), 'bone')
    if not awake:
        deco(.13 * u, -.50 - .02 * (1 - u ** 2) * (1 if kind == 'calm' else -1), .030 * (1.05 - u ** 2) + .004, RED if kind != 'oni' else GO)
    if kind == 'calm':
        deco(.05 * u, .62 + 0 * u, .045 * (1.05 - u ** 2) + .004, RED)
    # the laugh: eyes and mouth of light, on a bone of their own
    lb = 'laugh' + bone[4:]
    m.bone(lb, c + A(0, -.05, 0), c + A(0, -.05, .1), bone)
    for q in (1, -1):
        t = np.linspace(0, 2 * pi, 14, endpoint=False)
        o = np.stack([q * .33 + .20 * cos(t), .09 + np.where(sin(t) > 0, .10, .035) * sin(t) + .30 * .20 * cos(t) * q], 1) * MH
        for s_, cc, l_ in ((1.28, '#12071a', .005), (.92, L1, .010)):
            d = flat(o.mean(0) + (o - o.mean(0)) * s_, .004, .003, 1)
            d.v = pt(d.v[:, 0], d.v[:, 2]) + np.outer(d.v[:, 1] - l_, [0, 1, 0])
            m.add(d.move(*c).paint(cc).use('bone' if s_ > 1 else 'glow:#ffcf5a'), lb)
    x = np.linspace(-1, 1, 9)
    o = np.vstack([np.stack([.46 * x, -.38 + .16 * x ** 2], 1), np.stack([.46 * x[::-1][1:-1], -.74 + .52 * x[1:-1] ** 2], 1)]) * MH
    for s_, cc, l_ in ((1.16, '#12071a', .006), (.90, E1, .011)):
        ct = np.array([0, -.52]) * MH
        d = flat(ct + (o - ct) * s_, .004, .002, 1)
        d.v = pt(d.v[:, 0], d.v[:, 2]) + np.outer(d.v[:, 1] - l_, [0, 1, 0])
        m.add(d.move(*c).paint(cc).use('bone' if s_ > 1 else 'glow:#ff9a3c'), lb)
    for i in range(5):                                                   # teeth
        xx = (-.26, -.13, 0, .13, .26)[i]
        z0 = -.38 + .16 * (xx / .46) ** 2
        q_ = pt(np.full(4, xx) * MH, (z0 - np.array([0, .05, .10, .14])) * MH) + A(0, -.018, 0)
        m.add(sweep(q_, FRONT, MH * np.array([.052, .050, .036, .008]), .004, 0, 6).move(*c).paint(PALE).use('bone'), lb)


MASKS = []
CZ = 1.92
for i, (az, kind) in enumerate(((44, 'awake'), (88, 'calm'), (132, 'oni'), (180, 'calm'), (-132, 'fox'), (-88, 'oni'), (-44, 'fox'))):
    c = A(0, 0, CZ)
    b = m.bone(f'mask{i}', c, c + UP * .2, 'root')
    if kind == 'awake':
        mask('oni', (RED2, RED, '#e8553a'), '#2a0f14', b, c, True, GO)
    elif kind == 'oni':
        mask('oni', (N1, N2, N3), GO, b, c, False, IVORY)
    else:
        mask(kind, ('#cfc6d8', IVORY, PALE), '#2a2338', b, c)
    MASKS.append((b, 'laugh' + str(i), math.radians(az), kind == 'awake'))

# ---------------------------------------------------------------- the two blades: one of moonlight, one of embers
BLADE = {}
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    h = 'hand' + n_
    g_, ax, pn = m.grip[q]
    side = np.cross(ax, pn) * -q
    B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
    m.bone('blade' + n_, B(0, 0, .3), B(0, 0, 3.6), h)
    m.add(rod(np.array([B(0, 0, z) for z in (-.95, -.5, 0, .30)]), [.044 * U, .046 * U, .044 * U, .050 * U], 16, 4).paint(N0 if q < 0 else RED0).use('skin'), h)
    u = np.linspace(0, 1, 26)
    for sgn in (1, -1):
        b = sgn * u * 17
        m.add(cord(np.array([B(.048 * cos(x), .048 * sin(x), -.86 + 1.08 * k) for x, k in zip(b, u)]), np.outer(cos(b), side) + np.outer(sin(b), pn), .013 * U, .7, False, None, PALE if q < 0 else GO, 6, 'cloth'), h)
    m.add(ball((.075 * U, .075 * U, .060 * U), 18, 10).aim(B(0, 0, -.99), ax).paint(GO).use('metal'), h)
    z = np.linspace(0, 1, 34)
    L = 4.35
    cen = lambda v: (-.10 * v + (.86 if q < 0 else .42) * v ** 2.1)
    wb = .060 + (.165 if q < 0 else .150) * sin(pi * np.clip(z * .90 + .08, 0, 1)) ** .7
    if q > 0:
        wb = wb * (1 + .10 * sin(z * 19) * (z > .06))                     # the ember blade burns in waves
    wb = np.maximum(wb * (1 - z ** 8), .008)
    P = np.array([B(-cen(v), 0, .36 + L * (v - .08 * v ** 3)) for v in z])
    g = sweep(P, pn, U * wb, U * np.maximum(.032 * (1 - z ** 6), .005), 0, 16, U * .014 * (1 - z), True, .75)
    if q < 0:
        g.col[:, :3] = ramp([(0, '#8d97bd'), (.3, '#d5dcee'), (1, '#ffffff')], g.t); g.tint('#7d9be0', smoothstep(g.u, -.1, -.75) * .55)
    else:
        g.col[:, :3] = ramp([(0, '#2a1230'), (.5, '#4a1a30'), (1, '#8a1c20')], g.t)
    m.add(g.use('metal'), 'blade' + n_)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    sd = np.cross(T, pn); sd *= np.sign((sd * side).sum(1, keepdims=True))
    g = sweep((P + sd * (wb * U)[:, None] * .92)[2:-1], pn, U * np.maximum(.044 * (1 - z[2:-1] ** 8), .008), U * .017, 0, 10)
    g.col[:, :3] = ramp([(0, M1), (1, '#ffffff')], g.t) if q < 0 else ramp([(0, E2), (.6, E1), (1, E0)], g.t)
    m.add(g.use('glow:#a9d0ff' if q < 0 else 'glow:#ff7a2a'), 'blade' + n_)
    g = sweep(P[3:-7], pn, .014 * U, U * .038, 0, 8)
    m.add(g.paint(M1 if q < 0 else E1).use('glow:#a9d0ff' if q < 0 else 'glow:#ff7a2a'), 'blade' + n_)
    t = np.radians(np.linspace(-75, 75, 20)); k = sin(pi * np.linspace(0, 1, 20)) ** .6        # the guard: one half of a gold ring
    for s_ in (1, -1):
        Pg = np.array([B(s_ * .235 * cos(x), 0, .36 + .235 * sin(x)) for x in t])
        m.add(sweep(Pg, pn, U * (.014 + .040 * k), U * (.014 + .030 * k), 0, 12).paint(GO).use('metal'), h)
    stone((B(0, .075, .33), pn, None), .055, '#8fb8ff' if q < 0 else RED, h); stone((B(0, -.075, .33), -pn, None), .055, '#8fb8ff' if q < 0 else RED, h)
    BLADE[q] = P


def slim(g, keep):
    """Fewer triangles for a part whose shape is calm; weights come from the nearest old points, left and right kept apart."""
    w = g.w
    if w[0] == 'map':
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [2.0, 0, 0])
        old = g.p0.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    if w[0] == 'map':
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        ix, iw = [], []
        for v in g.p0:
            n = kd.find_n(v, 4)
            ix.append([x[1] for x in n]); iw.append([1 / (x[2] ** 2 + 1e-8) for x in n])
        ix, iw = np.array(ix), np.array(iw); iw /= iw.sum(1, keepdims=True)
        g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w[1].items()}, 0)
        g.p0 = g.v.copy()


_dress = m._dress


def dress():
    if not m._wear:
        return _dress()
    _dress()
    for f in m._forms:
        f._dress()
    for g in m.parts:
        n = sum(len(f) - 2 for f in g.f)
        if n > 800 and not getattr(g, 'fx', False) and g.mat in ('skin', 'cloth', 'bone') and not any(b.startswith('sm') for b in g.w[1]) and list(g.w[1])[0][:4] != 'mask':
            slim(g, min(.34, 2500 / n) if 'head' in g.w[1] else .30 if g.mat == 'skin' else .42)


m._dress = dress


# ---------------------------------------------------------------- posture
def blades(p, right, rdir, left, ldir, rpalm=(0, 0, -1), lpalm=(0, 0, -1), rpole=(-.8, .5, -.7), lpole=(.8, .5, -.7)):
    m.hold(p, -1, right, rdir, rpalm, rpole)
    m.hold(p, 1, left, ldir, lpalm, lpole)
    return p


def smoke(p, left, lpole=(.6, .9, -.3), right=None, rpole=None, curl=12, ldir=None, rdir=None):
    """The arms of smoke: hands go to points given from the chest, in heads (x outwards, y back, z up); ldir: where the fingers point."""
    for q, tg, pole, dr in ((1, left, lpole, ldir), (-1, right or left, rpole or lpole, rdir or ldir)):
        n_ = '.L' if q > 0 else '.R'
        S0, E, W = (Vector(x) for x in SM[q])
        tg = Vector(A(*tg) * [q, 1, 1] * U + m.P['neck'] * [0, 1, 1])
        pl = Vector(A(*pole) * [q, 1, 1])
        a, b = (E - S0).length, (W - E).length
        v = tg - S0
        D = min(max(v.length, abs(a - b) + 1e-3), (a + b) * .998)
        u = v.normalized(); pl = (pl - u * pl.dot(u)).normalized()
        x = (a * a + D * D - b * b) / (2 * D)
        K, T = S0 + u * x + pl * math.sqrt(max(a * a - x * x, 0)), S0 + u * D
        t = {}
        m._turn(t, 'smu' + n_, (E - S0).rotation_difference(K - S0))
        m._turn(t, 'smf' + n_, (W - E).rotation_difference(T - K))
        if dr is not None:
            m._turn(t, 'smh' + n_, (W - E).rotation_difference(Vector(A(*dr) * [q, 1, 1])))
        for i in range(5):
            t[f'sf{i}a' + n_] = dict(rot=(0, 0, -q * curl)); t[f'sf{i}b' + n_] = dict(rot=(0, 0, -q * curl * 1.5))
        p.update(t)
    return p


def ready(b=0.0):
    p = m.stand(1, -6, 1.55, 8, .5)
    p['chest'] = (p['chest'][0] - 3 - 1.5 * b, p['chest'][1], p['chest'][2]); p['head'] = (5 - b, *p['head'][1:])
    p['hips'] = dict(p['hips'], loc=(p['hips']['loc'][0], p['hips']['loc'][1], p['hips']['loc'][2] - .05 * U + .02 * U * b))
    blades(p, A(-1.02, -.42, 1.62 + .012 * b), (-.60, -.42, -.66), A(1.02, -.46, 1.66 + .012 * b), (.62, -.50, -.60), (.5, -.8, .1), (-.5, -.8, .1), (-1, .5, -.2), (1, .5, -.2))
    return smoke(p, (2.55, .75, 1.55 + .08 * b), (.5, .8, -.8), curl=14 + 6 * b, ldir=(.42, -.25, 1))


READY = ready()
m.stance(READY)


# ---------------------------------------------------------------- the masks and the ring live by a few numbers a frame
HALL = dict(x=0, y=0, z=0, turn=0, wide=1.0, tilt=1.0, size=1.0, laugh=0.0, ring=1.0, shut=0.0, rsize=1.0, face=0.0)


def hall(tr, L, loop=False):
    tab = {}
    for k, b in HALL.items():
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks); tab[k] = pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: float(v[f]) for k, v in tab.items()}
        w = 2 * pi * f / L
        turn = p['turn'] + (9 * math.sin(w) if loop else 0)
        for i, (b, lb, az, awake) in enumerate(MASKS):
            t = az + math.radians(turn)
            r = 1.50 * p['wide']
            pos = Vector((p['x'] + r * 1.04 * math.sin(t), p['y'] - r * .92 * math.cos(t), CZ + p['z'] - .62 * p['tilt'] * math.cos(t) + (.05 * math.sin(2 * w + i * 1.7) if loop else .05 * math.sin(i * 1.7))))
            yaw = math.degrees(t) + (180 * p['face'] if math.sin(t) >= 0 else 180 * p['face'])                         # face 1: they look inwards
            a.put(b, pos, quat((6 * math.cos(t) - 4, 5 * math.sin(i * 2.1), yaw)), max(p['size'] * (1.12 if awake else 1), .001))
            la = max(1.0 if awake else p['laugh'], .001) * (1 + .10 * p['laugh'] * math.sin(f * 1.9 + i))
            a.put(lb, a.at(b, a.h[lb]), None, la)
        C = a.d('chest')
        s0 = max((C.to_scale()[0]), 1e-4)
        for q, n_ in ((1, 'haloL'), (-1, 'haloR')):                      # ring 1: broken, behind the head; 0: whole, before the breast
            k = p['ring']
            home = a.at('chest', a.h[n_] + Vector((q * .05 * U * k, 0, 0)))
            front = a.at('chest', Vector((0, m.P['chest'][1] - 1.02 * U, m.P['neck'][2] - .55 * U)))
            pos = front.lerp(home, k)
            a.put(n_, pos, C.to_quaternion() @ quat((14 * (1 - k), 0, 0)) @ quat((0, q * (3 + 3 * math.sin(w)) * k * (1 if loop else 1) if loop else q * 3 * k, 0)), p['rsize'])
    return live


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


END = A(0, -3.65, 1.45)                                                  # where the two blades cross
for i, (sg, cs) in enumerate(((1, (M0, M2, M3)), (-1, (E0, E2, E3)))):   # one cut of moonlight, one of embers
    n = fxb(f'fx_cut{i}', END)
    nr = unit(A(.62 * sg, -.62, .48))
    out = unit(np.cross(np.cross(nr, unit(A(-.70 * sg, -.50, -.52))), nr))
    for j, (R, wd, c, al) in enumerate(((2.20, .74, cs, .96), (2.27, .17, ('#ffffff', cs[0], cs[1]), 1.0), (1.72, .13, cs, .8))):
        g = crescent(R, -84, 84, wd, c, 40, al)
        g.v = g.v + A(0, -1.55, 0)
        m.add(g.aim(END + nr * (.10 * i + .04 * j), nr, -out), n)
fxb('fx_star', END)
m.add(star(2.1, 6, .10, '#ffffff', L1).aim(END + A(0, .15, .1), unit(A(0, .8, .6)), UP), 'fx_star')
fxb('fx_ring', END); fxb('fx_ring2', END * [1, 1, 0] + UP * .04)
m.add(disc_ring(1.25, .22, 64, L0, L2, 1, 0).aim(END + A(0, .1, .1), unit(A(0, .8, .6)), UP), 'fx_ring')
m.add(disc_ring(1.25, .30, 64, L0, E2, .95, 0).move(*(END * [1, 1, 0] + UP * .04)), 'fx_ring2')
SH = []
for i in range(10):                                                      # splinters, half moon and half fire
    n = fxb(f'fx_shard{i}', END)
    b = 2 * pi * i / 10
    SH.append((n, A(cos(b) * 1.5, .5 + .4 * sin(3 * b), sin(b) * 1.2 + .35)))
    x = np.linspace(0, 1, 9)
    P = END + np.stack([.05 * sin(x * pi), 0 * x, -.17 + .34 * x], 1)
    m.add(sweep(P, FRONT, .058 * sin(pi * x) ** .8 + .002, .018 * sin(pi * x) + .002, 0, 6).paint(M1 if i % 2 else E1).use('glow:#a9d0ff' if i % 2 else 'glow:#ff8a3a'), n)
PUFF = []
rn = np.random.default_rng(11)
for i in range(3):                                                       # smoke where he goes and comes
    n = fxb(f'fx_puff{i}', (0, 0, 1.6)); PUFF.append(n)
    for k in range(7):
        t = np.linspace(0, 1, 13)
        v = rn.uniform(0, 1, 4)
        b = 2 * pi * (k / 7 + (.22 + .30 * v[0]) * t)
        rr = .20 + (.55 + .75 * v[1]) * sin(pi * (.10 + .80 * t)) ** .8
        P = np.stack([rr * cos(b), rr * sin(b), 1.6 + (1.2 + 1.7 * v[2]) * (t - .5) + 1.1 * (v[3] - .5)], 1)
        g = sweep(P, np.stack([cos(b), sin(b), 0 * t], 1), (.10 + .20 * v[3]) * sin(pi * t) ** 1.5 + .003, .02 * sin(pi * t) + .002, .1, 6)
        g.col = np.concatenate([ramp([(0, N0), (.5, N1), (1, N3)], g.t), (.95 * smoothstep(np.minimum(g.t, 1 - g.t), 0, .2))[:, None]], 1)
        m.add(g.use('fx'), n)
fxb('fx_ward', (0, 0, .035)); fxb('fx_wave', (0, 0, .035))
m.add(disc_ring(1.75, .20, 80, L0, L2, .95, 0).move(0, 0, .035), 'fx_ward')
for q in (1, -1):                                                        # the ring again on the ground, in two halves
    t = np.radians(np.linspace(-78, 78, 34)); k = np.linspace(0, 1, 34)
    P = np.stack([q * 1.45 * cos(t), 1.45 * sin(t), np.full(34, .05)], 1)
    g = sweep(P, UP, .055 * sin(pi * (k * .94 + .03)) ** .5, .006, 0, 6)
    g.col = np.concatenate([ramp([(0, L2), (.5, L0), (1, L2)], g.t), np.full(len(g.v), .95)[:, None]], 1)
    m.add(g.use('fx'), 'fx_ward')
m.add(disc_ring(1.75, .42, 80, L0, L2, .95, 0).move(0, 0, .035), 'fx_wave')
FC = A(0, -.95, 2.30)
fxb('fx_flash', FC)
m.add(star(2.0, 8, .12, '#ffffff', L1, .95).aim(FC, FRONT, UP), 'fx_flash')
fxb('fx_shield', FC)
m.add(disc_ring(1.30, .30, 72, L0, L2, .85, 0).aim(FC, FRONT, UP), 'fx_shield')
m.add(disc_ring(.96, .05, 64, '#ffffff', L1, .9, .1).aim(FC, FRONT, UP), 'fx_shield')

# ---------------------------------------------------------------- moves
def strike(lead, deep, wide, turn, lean, at, right, rdir, left, ldir, size=1.0, **kw):
    """A fighting pose carried to `at` (metres); the hands are given from there."""
    o = A(at[0], at[1], 0)
    p = m.fight(lead, deep, wide, turn, lean, (at[0] / U, at[1] / U))
    blades(p, o + A(*right), rdir, o + A(*left), ldir, **kw)
    p['hips'] = dict(p['hips'], scale=size)
    return p


m.play('idle', 90, {0: READY, 45: ready(1.0)}, m.blink({}, 30, 72), hall({}, 90, True), loop=True, step=3)

ATT, HIT = 68, 32
UPK = dict(rpalm=(0, -1, 0), lpalm=(0, -1, 0), rpole=(-1, -.1, -.1), lpole=(1, -.1, -.1))
COIL = lambda k: smoke(strike(1, .62, 1.10, 26, 14, (0, .15), (-.86, .30, 1.45), (-.45, .85, .25), (.86, .20, 1.50), (.45, .85, .25), k), (1.9, 1.7, .75), (.7, .6, -.5), curl=46, ldir=(.2, .8, .7))
HIGH = lambda k, y=-1.35: smoke(strike(1, .20, 1.05, 14, -4, (0, y), (-.62, -.12, 2.70), (-.42, .55, .72), (.62, -.12, 2.70), (.42, .55, .72), k, **UPK), (2.7, .4, 2.35), (.7, .8, -.4), curl=6, ldir=(.5, -.1, 1))
FALL = lambda k, y=-1.75, d=.85: smoke(strike(-1, d, 1.25, 16, 24, (0, y), (.42, -1.00, 1.18), (.68, -.66, -.30), (-.40, -1.10, 1.34), (-.68, -.66, -.30), k, rpole=(-1, .2, .1), lpole=(1, .2, .1)), (1.75, -2.1, -.1), (1, .3, .5), curl=34, ldir=(-.35, -.8, -.45))
HOME = lambda k: smoke(strike(1, .40, 1.15, 22, 8, (0, .05), (-.95, -.30, 1.45), (-.60, -.50, -.45), (.92, -.42, 1.50), (.62, -.52, -.40), k), (2.3, 1.1, 1.1), (.5, .8, -.8), curl=30, ldir=(.4, -.1, 1))
K = m.blink({}, 62)
show(K, 'fx_puff0', (9, .3, (0, .1, 0), (0, 0, 0)), (13, 1.1, (0, 0, 0), (0, 0, 110)), (20, 0, (0, -.6, .2), (0, 0, 240)))
show(K, 'fx_puff1', (18, .3, (0, -1.35, 0), (0, 0, 0)), (22, 1.05, (0, -1.35, 0), (0, 0, 100)), (28, 0, (0, -1.4, .2), (0, 0, 220)))
show(K, 'fx_puff2', (43, .3, (0, -1.8, -.2), (0, 0, 0)), (47, 1.0, (0, -1.6, 0), (0, 0, 110)), (50, .8, (0, -.5, 0), (0, 0, 170)), (55, 0, (0, 0, .2), (0, 0, 260)))
show(K, 'fx_cut0', (HIT - 4, .35, (0, 1.1, .7)), (HIT, 1.0, (0, 0, 0)), (HIT + 6, 1.10, (0, -.12, 0)), (HIT + 13, 0, (0, -.30, 0)))
show(K, 'fx_cut1', (HIT - 2, .35, (0, 1.1, .7)), (HIT + 2, 1.0, (0, 0, 0)), (HIT + 8, 1.12, (0, -.12, 0)), (HIT + 15, 0, (0, -.30, 0)))
show(K, 'fx_star', (HIT, .2), (HIT + 3, 1.15), (HIT + 9, 0))
show(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.4), (HIT + 10, 1.65), (HIT + 12, 0))
show(K, 'fx_ring2', (HIT + 1, .3), (HIT + 8, 1.35), (HIT + 13, 1.55), (HIT + 15, 0))
for i, (n, d) in enumerate(SH):
    show(K, n, (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.3, tuple(d * .8), (0, 50 * i, 0)), (HIT + 15, 1.0, tuple(d * 1.2 - A(0, 0, .1)), (0, 50 * i + 120, 0)), (HIT + 21, 0, tuple(d * 1.35 - A(0, 0, .5)), (0, 50 * i + 200, 0)))
m.play('attack', ATT, {8: COIL(1.0), 11: COIL(1.0), 14: COIL(.02), 18: HIGH(.02), 21: HIGH(1.0), 26: HIGH(1.0, -1.45), HIT: FALL(1.0), 43: FALL(1.0, -1.85, .80), 46: FALL(.02, -1.85, .80), 47: HOME(.02), 50: HOME(1.0)}, K,
       hall(dict(y={8: .1, 18: -3.35, 44: -3.35, 58: 0}, wide={8: .85, 18: 1.10, 30: 1.15, 36: 1.38, 44: 1.25, 58: 1}, tilt={18: .55, 44: .55, 58: 1}, z={18: .45, 44: .45, 58: 0}, turn={0: 0, 8: -20, 20: 90, 44: 250, ATT: 360},
                 laugh={14: 0, 20: 1.1, 46: 1.1, 54: 0}, size={18: 1.35, 44: 1.35, 58: 1}, rsize={11: 1, 14: .02, 18: .02, 21: 1, 43: 1, 46: .02, 47: .02, 50: 1}), ATT), hit=HIT)

DEF, GA, GB = 66, 13, 46
GUARD = lambda d=.42, l=6, y=.05: smoke(strike(1, d, 1.12, 24, l, (0, y), (.20, -.72, 1.96 - .3 * d), (.60, -.18, .78), (-.18, -.82, 2.04 - .3 * d), (-.60, -.18, .78), rpalm=(0, -1, 0), lpalm=(0, -1, 0), rpole=(-1, .2, -.5), lpole=(1, .2, -.5)),
                                (1.42, -1.85, .35 - .2 * d), (1, .4, .2), curl=-4, ldir=(-.30, -.25, 1))
K = m.blink({}, 27, 58, shut=.35)
show(K, 'fx_shield', (GA - 3, .2), (GA + 3, 1.0), (26, .94), (30, 1.16), (36, 1.0), (GB, 1.0), (GB + 6, 0))
show(K, 'fx_ward', (GA - 3, .2, (0, 0, 0), (0, 0, 0)), (GA + 4, 1.0, (0, 0, 0), (0, 0, 60)), (30, 1.10, (0, 0, 0), (0, 0, 130)), (GB, 1.0, (0, 0, 0), (0, 0, 190)), (GB + 7, 0, (0, 0, 0), (0, 0, 240)))
show(K, 'fx_flash', (29, .2), (31, .8), (36, 0))
m.play('defend', DEF, {12: GUARD(), 26: GUARD(), 30: GUARD(.62, 11, .20), 37: GUARD(), GB: GUARD()}, K,
       hall(dict(ring={4: 1, 12: 0, GB: 0, GB + 11: 1}, rsize={5: .7, 13: 1.0, 26: 1.0, 30: 1.10, 37: 1.0, GB + 5: .75, GB + 12: 1}, wide={12: .84, 26: .84, 30: .96, 37: .84, GB: .84}, tilt={12: .25, GB: .25}, z={12: .10, GB: .10}, turn={0: 0, 12: 75, GB: 300, DEF: 360}), DEF), guard=(GA, GB))

# Summon: he kneels curled round the whole ring, the masks shut close about him; the ring breaks, he stands, and the hall opens.
SUM, BRK = 64, 27


def curled(lift=0.0, bow=1.0):
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(14 * bow, 0, -8), loc=(0, .16, -(1.90 - lift) * U))
    p['spine'] = (14 * bow, 0, 3); p['chest'] = (12 * bow, 0, 3); p['neck'] = (12 * bow, 0, 0); p['head'] = (15 * bow, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.30, -.52, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.26, .80, an + .22), (-.15, -1, -.8), quat((58, 0, -6)))
    blades(p, A(-.62, -.40, .95 + lift * .4), (-.25, .92, -.18), A(.64, -.42, 1.0 + lift * .4), (.25, .92, -.18), rpole=(-1, .3, .1), lpole=(1, .3, .1))
    return smoke(p, (.95, -1.95, -1.35), (1, -.1, .3), curl=52, ldir=(-.7, -.35, -.2))


OPEN = lambda d: smoke(strike(1, d, 1.18, 18, -3, (0, 0), (-1.12, -.22, 1.95), (-.80, -.30, .35), (1.12, -.28, 1.98), (.80, -.32, .32)), (2.75, .55, 1.95), (.6, .8, -.6), curl=2, ldir=(.65, -.2, 1))
K = {}
for f_, v in ((0, .06), (24, .06), (29, 1.3), (42, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_ward', (2, .2, (0, 0, 0), (0, 0, 0)), (10, .72, (0, 0, 0), (0, 0, 70)), (22, .60, (0, 0, 0), (0, 0, 190)), (30, 1.15, (0, 0, 0), (0, 0, 260)), (38, 0, (0, 0, 0), (0, 0, 300)))
show(K, 'fx_flash', (BRK - 3, .15, (0, 0, -1.05)), (BRK + 2, 1.15, (0, 0, -.35)), (BRK + 9, 0, (0, 0, 0)))
show(K, 'fx_wave', (BRK - 1, .2), (BRK + 6, 1.15), (BRK + 11, 1.45), (BRK + 13, 0))
show(K, 'fx_puff0', (BRK - 4, .4, (0, 0, -.4), (0, 0, 0)), (BRK + 2, 1.10, (0, 0, -.1), (0, 0, 100)), (BRK + 10, 0, (0, 0, .3), (0, 0, 230)))
for i, (n, d) in enumerate(SH):
    o_ = A(0, 2.9, .35)
    show(K, n, (BRK, .4, tuple(o_), (0, 0, 0)), (BRK + 7, 1.2, tuple(o_ + d * A(1.1, .5, 1)), (0, 50 * i, 0)), (BRK + 18, 0, tuple(o_ + d * A(1.6, .8, 1.35)), (0, 50 * i + 160, 0)))
m.play('summon', SUM, {0: curled(), 14: curled(), 22: curled(-.06, 1.1), BRK + 3: OPEN(.30), 42: OPEN(.22), SUM: READY}, K,
       hall(dict(ring={0: 0, BRK - 2: 0, BRK + 7: 1}, rsize={0: .62, 12: .70, 22: .56, BRK + 1: .95, BRK + 7: 1.12, 46: 1}, wide={0: .52, 22: .44, BRK + 6: 1.18, 48: 1}, tilt={0: .35, 22: .35, BRK + 8: 1}, z={0: -.78, 22: -.80, BRK + 6: .10, 48: 0},
                 size={0: .60, 22: .60, BRK + 5: 1.1, 48: 1}, face={0: 0, SUM: 0}, turn={0: -300, 22: -150, BRK + 8: -18, SUM: 0}, laugh={0: 0, BRK - 1: 0, BRK + 4: 1.1, 44: 1.0, 52: 0}), SUM))

if '--parts' in sys.argv:
    sys.argv.remove('--parts')
    m._dress()
    import re
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:34]:
        print(v, k)
    print('total', sum(G_.values()), '\n')
    T_ = {}
    for p_ in m.parts:
        k = (p_.mat, ' '.join(list(p_.w[1])[:2]), len(p_.f)); T_[k] = T_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(T_.items(), key=lambda x: -x[1])[:34]:
        print(v, k)
    sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 24, 4), ('body', 165, 10), ('head', 24, 0), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='summon', frame=49, yaw=17, pitch=-9, zoom=1.2), ao_tint='#2a2850', ao=0 if '--draft' in sys.argv else .5, soft=1)
