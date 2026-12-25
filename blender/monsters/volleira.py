"""Volleira, Spike Ace: the tennis player of the team, a masked bird-woman in white and navy. A beak for a visor, a crest of long feathers that sweeps
back, a pleated tunic with a wide sash, a quiver of glowing balls, and a great racket whose frame is a pair of gilded wings. A volley is a stroke, too.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('volleira', 'Volleira, Spike Ace', H=1.84, build=dict(BUILD['f'], heads=7.6, legs=1.12, wide=.97, arm=.95), deck='Sports', role='small', attribute='WIND', type='Winged Warrior', level=4,
          atk=1800, defense=1200, accent='#ffb14a', range='ranged',
          lore='She leaves the floor before the ball is thrown, and those who watch forget to count how long she stays. '
               'What falls out of the light above her has scorched the ground of every court she ever led a team across.')
m.budget = 120000
THIN = .62
U = m.U
N0, N1, N2, N3 = '#172046', '#28367a', '#4a5fb8', '#9fb0ea'               # navy
I0, I1, I2 = '#c3cbe0', '#eef1fa', '#ffffff'                              # white
O0, O1, O2 = '#b8460c', '#f47b20', '#ffb060'                              # the team's orange
A0, A1, A2, A3 = '#94651a', '#dfaa34', '#f8cf5c', '#fff0b8'               # gilding
SUIT = '#26326a'
EDGE = O1
BALL = ('#fbffd0', '#e4ff6a', '#a8d820')
SKY = '#c4f2ff'
W0_, W1_, W2_ = '#ffffff', '#d3f3ff', '#6cc4ee'
gs = lambda q, s: np.exp(-(q / s) ** 2)
white = lambda t: ramp([(0, I0), (.5, I1), (1, I2)], np.clip(t, 0, 1))
navy = lambda t: ramp([(0, N0), (.5, N1), (1, N2)], np.clip(t, 0, 1))
X_ = A(1, 0, 0)


def strip(P, N, w, col=A2, h=.35, mat='metal', bone=None, taper=True):
    """An engraved line: a low open ridge on a surface, no closed cord, so nothing dark is left under it."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T, S, N = frame_along(P, N)
    k = np.linspace(0, 1, len(P)); ww = w * (np.minimum(1, .15 + 5 * np.minimum(k, 1 - k)) if taper else np.ones(len(P)))
    x = np.array([-1, -.55, 0, .55, 1]); y = np.array([-.25, .75, 1, .75, -.25]) * h
    v = np.array([P[i] + np.outer(x * ww[i], S[i]) + np.outer(y * ww[i], N[i]) for i in range(len(P))])
    n = len(P); f = [(i * 5 + j, i * 5 + j + 1, i * 5 + j + 6, i * 5 + j + 5) for i in range(n - 1) for j in range(4)]
    g = Geo(v.reshape(-1, 3), f, sharp=181)
    if (g.normals()[2::5] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    g.paint(col).use(mat)
    return m.add(g, bone) if bone else g


def slab(o, th, bev):
    """A flat piece with rolled edges from an outline in (x, y), corners rounded."""
    k = len(o); q = []
    for a in range(k):                                                     # round each corner
        p0, p1, p2 = o[a - 1], o[a], o[(a + 1) % k]
        r = min(.055, .45 * np.linalg.norm(p1 - p0), .45 * np.linalg.norm(p2 - p1))
        s, e = p1 + unit(p0 - p1) * r, p1 + unit(p2 - p1) * r
        q += [(1 - t) ** 2 * s + 2 * t * (1 - t) * p1 + t * t * e for t in (0, .5, 1)]
    q = np.array(q); q = q[::-1] if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0 else q
    T = np.roll(q, -1, 0) - np.roll(q, 1, 0); N = np.column_stack([T[:, 1], -T[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True)
    n_ = len(q)
    L = [np.column_stack([q - N * bev * x, np.full(n_, z)]) for x, z in ((1, -th), (.3, -th * .8), (0, -th * .3), (0, th * .3), (.3, th * .8), (1, th))]
    v = np.vstack(L); f = []
    for a in range(5):
        for b in range(n_):
            c_ = (b + 1) % n_
            f.append((a * n_ + b, a * n_ + c_, (a + 1) * n_ + c_, (a + 1) * n_ + b))
    f += [tuple(range(5 * n_, 6 * n_)), tuple(range(n_ - 1, -1, -1))]
    return Geo(v, f, mat='metal', sharp=50)


FC = [(0, N1), (.22, I1), (.70, I2), (.80, N2), (1, N0)]                    # her feathers: white with a navy tip


def wing(at, out, d0, L, W, n, spread, bone, up=UP, layers=2):
    """A small folded wing: n feathers fan from d0 by spread degrees, a second shorter row and a round shoulder on top. out: where it faces."""
    out = unit(out); d0 = unit(np.asarray(d0, float) - out * np.dot(d0, out)); s = np.cross(out, d0)
    for j in range(layers):
        for i in range(n - j):
            t = (i + .5 * j) / (n - 1)
            b = math.radians(spread * t)
            d = d0 * cos(b) + s * sin(b)
            l = L * (1 - .52 * t ** 1.1) * (1 if j == 0 else .52)
            g = petal(at + d * .02 * L + out * (.045 * j + .010 * i) * L, d, out, l, W * (1 if j == 0 else .92), 12 - 4 * j, bud(9, .18, .55, .66), .045 * W, -.14, 10, 0, .03 * W)
            m.add(tone(g, FC if j == 0 else [(0, A0), (.6, A1), (1, A2)], None, EDGE, .12, A2 if j == 0 else A3, .07).use('bone' if j == 0 else 'metal'), bone)
    b = math.radians(spread * .30); d = d0 * cos(b) + s * sin(b)
    m.add(ball((W * .52, W * .52, W * .34), 18, 10).aim(at + out * .10 * L, out, d).paint(A2).use('metal'), bone)


m.hands(left=40, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit(SUIT, lines=False)

# ---------------------------------------------------------------- the helmet: white, a navy face with two lights, the beak as a visor
HF = Form(m, lambda az, el: m.HC + (lambda x, y, z: np.stack([x * .455, y * np.where(y < 0, .465, .515), z * np.where(z > 0, .55, .55)], -1) * np.where(z < 0, 1 - .30 * z * z, 1)[..., None] * U)(sin(az) * cos(el), -cos(az) * cos(el), sin(np.broadcast_arrays(np.asarray(el, float), np.asarray(az, float))[0])), 128, 74)
gate = lambda c: lo(156.4 - .05 * c.ax ** 1.5 - c.z, c.z - 148.0 - .30 * np.maximum(c.ax - 5.5, 0) ** 1.4, (1.18 - c.aa) * 9)      # the opening of the face
HF.shell(lambda c: lo(-gate(c), c.z - 139.6 - 1.4 * cos(c.az * 2)), .045, lambda c: np.where((c.z < 148.6 + .16 * (c.y / U * 13))[:, None], navy(.35 + .5 * (c.z - 141) / 8), white(.35 + .75 * (c.z - 146) / 18)), O1, mat='bone', trim_r=.016, relax=2)
HF.shell(lambda c: lo(gate(c) + 1.2, 9), .012, lambda c: navy(.10 + .5 * (c.z - 147) / 10), None, mat='gem', relax=1)
m.add(ball((.40 * U, .42 * U, .47 * U), 24, 14).move(*(m.HC + A(0, .02, 0) * U)).paint('#10162e').use('cloth').surface('smooth', 0, 0), 'head')
for q, nm in ((1, '.L'), (-1, '.R')):
    c = HF.spot(q * 4.9, 152.0)
    m.bone('eye' + nm, c[0], c[0] + A(0, 0, .12 * U), 'head')
    t_ = np.linspace(0, 2 * pi, 26, endpoint=False)
    for k, cc, l in ((1.0, O1, .020), (.76, '#ffc35c', .030), (.34, '#ffffff', .040)):
        P = []
        for a, b in zip(cos(t_) * 2.7 * k, np.where(sin(t_) > 0, .40, .85) * sin(t_) * 1.15 * k + .46 * cos(t_) * 2.7 * k):
            h = HF.spot(q * (4.9 + a), 152.0 + b); P.append(h[0] + h[1] * l * U)
        P = np.array(P); P = np.vstack([P, P.mean(0) + c[1] * .006 * U])
        m.add(Geo(P, [(i, (i + 1) % 26, 26)[::q] for i in range(26)], sharp=180).paint(cc).use('glow:' + ('#ffb84a' if k > .5 else '#ffffff')), 'eye' + nm)
for b in ('mouth', 'shout'):
    m.bone(b, m.HC + A(0, -.45, -.2) * U, m.HC + A(0, -.45, -.1) * U, 'head')
# the beak: broad where it leaves the brow, slim and a little hooked, orange with a white ridge
bk = spline(m.HC + np.array([(0, -.16, .49), (0, -.45, .365), (0, -.72, .235), (0, -.92, .050), (0, -.985, -.190)]) * U, 7)
k = np.linspace(0, 1, len(bk))
bT = np.gradient(bk, axis=0); g = sweep(bk, unit(np.cross(A(1, 0, 0), -bT)) if np.cross(A(1, 0, 0), -bT[0])[2] > 0 else unit(np.cross(A(1, 0, 0), bT)), np.interp(k, (0, .22, .55, .85, 1), (.130, .235, .135, .055, .003)) * U, np.interp(k, (0, .25, .6, 1), (.030, .100, .075, .004)) * U, -.26, 22, .035 * U)
g.col[:, :3] = ramp([(0, O1), (.6, O1), (1, O0)], g.t); g.tint(N1, smoothstep(np.abs(g.u), .20, .13) * g.top * smoothstep(g.t, .80, .55)); g.tint(O0, (~g.top) * .55)
m.add(g.use('bone'), 'head')
a = np.linspace(-1.12, 1.12, 24)                                           # a band where beak and helmet meet
X = [HF.spot(8.6 * sin(x), 156.8 - .9 * x * x) for x in a]
strip(np.array([p[0] + p[1] * .062 * U for p in X]), np.array([p[1] for p in X]), .040 * U, O1, .7, 'bone', 'head')
for q in (1, -1):                                                          # ear discs
    n_ = unit(A(q, .05, .05)); c = m.HC + A(q * .470, .06, .02) * U
    m.add(lathe([(0, .075 * U), (.09 * U, .070 * U), (.135 * U, .040 * U), (.150 * U, 0), (.14 * U, -.05 * U)], 28, 3, 180).aim(c, n_, UP).paint(N1).use('bone'), 'head')
    m.add(ring(.105 * U, .018 * U, 28, 8, sharp=180).aim(c + n_ * .062 * U, n_, UP).paint(O1).use('bone'), 'head')
    for i, (L, dz) in enumerate(((.62, .30), (.72, .02), (.60, -.28))):     # small feathers sweep back from them
        g = petal(c + A(0, .05, 0) * U, unit(A(q * .22, 1, dz)), n_, L * U, .19 * U, 4, bud(9, .7, .5, .5), .024 * U, -.16, 10, 8)
        m.add(tone(g, [(0, I1), (.65, I2), (.75, O1), (1, O1)] if i == 1 else FC, None, None).use('bone'), 'head')
# the crest: three layers of long feathers on their own chain
CRB = m.HC + A(0, .10, .53) * U
cp = CRB + np.array([(0, 0, 0), (0, .62, .16), (0, 1.22, .10), (0, 1.80, -.12)]) * U
CR = m.chain('crest', cp, 'head')
m.soft.append(dict(bones=CR, w=.46, gain=.55, amp=2.2, most=26))
CNV, CWH, COR = [(0, N1), (.50, N1), (.72, N0), (1, N0)], FC, [(0, O0), (.45, O1), (1, O2)]
for j, (ph, n, L, W, up, sp, wx, cc) in enumerate((                         # rows from the nape up to the brow, each over the one behind it
        (100, 4, .58, .22, .34, .40, .20, CNV), (80, 5, .92, .24, .42, .34, .22, CWH), (60, 5, 1.34, .26, .40, .26, .22, CNV), (38, 5, 1.86, .27, .34, .22, .20, CWH),
        (16, 4, 1.80, .24, .34, .20, .15, COR), (-6, 4, 1.40, .23, .46, .20, .13, CWH), (-26, 3, .92, .20, .40, .22, .09, CNV))):
    p_ = math.radians(ph); nr = A(0, sin(p_), cos(p_)); tg = A(0, cos(p_), -sin(p_))
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2)
        o = m.HC + A(x * wx, sin(p_) * .47, cos(p_) * .53 - .05 * x * x) * U
        d = unit(tg * A(1, 1, .75) + nr * up * (1 - .2 * abs(x)) + A(x * sp, .25, 0)); n_ = unit(nr + A(x * .9, 0, .1))
        g = petal(o, d, n_, L * U * (1 - .24 * abs(x)), W * U, 22, bud(13, .55, .42, .55), .028 * U, -.20, 12, 0, .014 * U)
        tone(g, cc, None, None, .1, N3 if cc is CNV else O1 if cc is CWH else I2, .07)
        f = np.clip((g.v[:, 1] - cp[0][1]) / (cp[-1][1] - cp[0][1]), 0, 1) * 3
        w = {'head': 1 - smoothstep(f, .1, .8), CR[0]: smoothstep(f, .1, .8) * (1 - smoothstep(f, .8, 1.5)), CR[1]: smoothstep(f, .8, 1.5) * (1 - smoothstep(f, 1.7, 2.5)), CR[2]: smoothstep(f, 1.7, 2.5)}
        g.w = ('map', w, 0); m.add(g.use('bone'))

# ---------------------------------------------------------------- the tunic: white with navy flanks, a wide navy sash
tcol = lambda c: white(.35 + .55 * (c.z - 98) / 34)
m.shell(lambda c: lo(134.4 - c.z - .12 * np.maximum(c.ax - 9, 0) ** 1.3 + .20 * np.maximum(6 - c.ax, 0) * (c.y < 0), c.z - 99, c.trunk + 1.0), .032, tcol, O1, mat='cloth', relax=16, trim_r=.016)
m.shell(lambda c: lo(c.ax - 9.4 - .022 * np.abs(c.z - 112) ** 1.25, 133.6 - c.z - .12 * np.maximum(c.ax - 9, 0) ** 1.3, c.z - 99.5, c.trunk + .8), .046, lambda c: navy(.30 + .5 * (c.z - 98) / 34), O1, mat='cloth', relax=10, trim_r=.014)      # navy flanks
# a pair of wings on the breast, small and raised
p, nn, w = m.spot(0, 121.0)
put = lambda g, w=w: m._put(g, np.tile(w, (len(g.v), 1)))
for q in (1, -1):
    for i in range(4):
        a = math.radians(66 + 17 * i); e = m.spot(q * (.6 + (7.6 - 1.5 * i) * sin(a)), 121.4 + (7.6 - 1.5 * i) * cos(a)); o = m.spot(q * .6, 121.4 - .5 * i)
        if e is None:
            continue
        d = e[0] + e[1] * .050 * U - o[0] - o[1] * .052 * U
        put(tone(petal(o[0] + o[1] * (.060 + .008 * (3 - i)) * U, d, nn + A(q * .4, 0, 0), np.linalg.norm(d), .115 * U, 0, bud(8, .6, .5, .55), .016 * U, 0, 10), [(0, N1), (1, N2)] if i % 2 == 0 else [(0, O1), (1, O2)], None, None).use('bone'))
m.jewel((p + nn * .070 * U, nn, w), .055, '#ffb14a', A2)


# ---- the figure 1 on her back: raised, navy with an orange rim
def figure(o, bev, th, lift, col, grow=0.0):
    c = o.mean(0); g = slab(o + (0 if not grow else 0), th, bev)
    v = np.empty_like(g.v)
    for i, (x, z, d) in enumerate(g.v):
        h = m.spot(-x, z0N + z, True)
        v[i] = h[0] + BN * (lift + d) * U
    g.v = v
    c0 = g.v.mean(0); nf = lambda f: np.cross(g.v[f[len(f) // 3]] - g.v[f[0]], g.v[f[2 * len(f) // 3]] - g.v[f[0]])
    if nf(g.f[-2]) @ BN < 0:
        g.f = [f[::-1] for f in g.f]
    b = m.spot(.01, z0N, True)[2]
    g.sharp = 40
    m._put(g.paint(col).use('bone'), np.tile(b, (len(g.v), 1))).keep = True


z0N = 118.0
BN = unit(m.spot(.01, z0N, True)[1] * [0, 1, .6])
PIECES = [np.array(o) for o in ([(-1.6, -7.4), (1.55, -7.4), (1.55, 8.9), (-1.6, 8.9)], [(-3.9, -8.9), (3.9, -8.9), (3.9, -6.5), (-3.9, -6.5)], [(-4.6, 3.4), (-4.6, 5.6), (-.9, 8.9), (-.4, 8.9), (-.4, 6.0)])]


def grown(o, d):
    """The outline moved outwards by d."""
    n = len(o); r_ = []
    for i in range(n):
        a, b = unit(o[i] - o[i - 1]), unit(o[(i + 1) % n] - o[i]); na, nb = np.array([a[1], -a[0]]), np.array([b[1], -b[0]])
        r_.append(o[i] + (na + nb) / max(1 + na @ nb, .35) * d)
    return np.array(r_)


for o_ in PIECES:
    o_ = o_ * [1.18, 1.06]
    o_ = o_ if np.sum(o_[:, 0] * np.roll(o_[:, 1], -1) - np.roll(o_[:, 0], -1) * o_[:, 1]) > 0 else o_[::-1]
    figure(grown(o_, .85), .25, .012, .056, O1)
    figure(o_, .30, .030, .084, N0)
for z in (131.0,):                                                         # a small bar over it, as on a team shirt
    X = [m.spot(x, z - .012 * x * x, True) for x in np.linspace(-8, 8, 18)]
    m.fit(strip(np.array([x[0] + x[1] * .040 * U for x in X]), np.array([x[1] for x in X]), .036 * U, N1, .5, 'cloth'))

NK = [m.P['neck'] * [0, 1, 1] - UP * .10 * U, m.HC + A(0, .05, -.28) * U]    # the neck, ringed with soft folds
for i in range(7):
    m.add(ring(.225 * U, .050 * U, 28, 8, sharp=180).aim(NK[0] + (NK[1] - NK[0]) * i / 6, unit(NK[1] - NK[0]), FRONT).paint(N1 if i % 2 else N0).use('cloth'), 'neck')
m.add(rod(np.array(NK), .225 * U, 20, 3).paint(N0).use('cloth'), 'neck')
m.gorget((N0, N2), 1, O1, high=139.6, point=.8, wide=.98, mat='cloth')
# ---- skirt of the tunic: white pleats, navy in the folds, split at the hips into four panels
m.skirt(101, 1.42, .52, pleats=18, col=(I0, I2), inside=N1, trim=N1, pattern=lambda a, q: smoothstep(q, .80, .815), off=.055, deep=.060, nb=12, seg=126, hem=lambda a: 1.0 + .10 * cos(2 * a) - .10 * np.exp(-((abs(a) - 1.57) / .28) ** 2))
g = m.parts[-1] if len(m.parts[-1].v) > 2000 else max(m.parts[-3:], key=lambda x: len(x.v))      # room for the hips
c_ = m.torso(np.linspace(0, 2 * pi, 24, endpoint=False), 97).mean(0); d_ = (g.v - c_) * [1, 1, 0]; d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
g.v = g.v + d_ * (.17 * U * gs((g.v[:, 2] - c_[2] + .035) / U, .42) * (.45 + .55 * smoothstep(d_[:, 1], -.3, .7)))[:, None]
m.belt(103.2, .34, .060, N1, O1, thick=.040, mat='cloth')
for z in (100.6, 105.6):
    X = m.torso(np.linspace(0, 2 * pi, 49), z, .105 * U)
    m.fit(strip(X, X - X.mean(0), .013 * U, N3, .5, 'cloth', taper=False))
kn = m.torso(np.array([.85]), 103.0, np.array([.150 * U]))[0]; kd = unit(A(sin(.85), -cos(.85), 0))      # the knot at her left hip
m.add(ball((.16 * U, .13 * U, .12 * U), 18, 12).aim(kn, kd, UP).paint(N2).use('cloth'), 'hips')
for s, L in ((1, 1.15), (-1, .92)):
    sd = np.cross(UP, kd)
    P = spline(kn + np.array([(0, 0, 0)] * 1 + [tuple(sd * s * .10 + kd * .16 - UP * .30), tuple(sd * s * .17 + kd * .34 - UP * .68), tuple(sd * s * .26 + kd * .52 - UP * L)]) * U, 6)
    g = sweep(P, kd, np.linspace(.06, .15, len(P)) * U, .012 * U, -.1, 12)
    g.col[:, :3] = navy(.3 + .6 * g.t); g.tint(O1, smoothstep(g.t, .90, .93)); g.w = ('map', {'hips': 1 - smoothstep(g.t, .0, .5), 'sk2': smoothstep(g.t, .0, .5)}, 0); m.add(g.use('cloth'))

# ---------------------------------------------------------------- shoulders: caps with short fans of feathers
for q, nm in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [q, 1, 1]
    PB = m.bone('pauld' + nm, c - X_ * q * .10 * U, c + X_ * q * .5 * U, 'chest')
    n0 = len(m.parts); m.pauldron(q, .40, (I0, I2), 2, O1, None, 'bone', .84)
    for g in m.parts[n0:]:
        g.w = ('rigid', [PB], 0)
    for j, (L, W, n, cc) in enumerate(((.98, .30, 6, FC), (.62, .27, 5, [(0, N0), (.7, N1), (1, N2)]), (.36, .24, 4, [(0, O0), (.6, O1), (1, O2)]))):
        for i in range(n):
            t = (i + .5 * (6 - n) * .5) / 5; b = math.radians(-62 + 130 * t)
            d = unit(A(q * (cos(b) * .95 + .12), sin(b), -.42 + .14 * j)); n_ = unit(UP - d * d[2] + A(q * .15, 0, 0))
            g = petal(c + A(q * .13, 0, .24 + .040 * j) * U + d * .16 * U, d, n_, L * U * (1 - .20 * abs(t - .45)), W * U, 20, bud(9, .35, .5, .62), .026 * U, -.16, 10, 6)
            m.add(tone(g, cc, None, None, .1, O1 if j == 0 else None, .06).use('bone'), PB)
# ---- arms: navy sleeves of the suit, a white line, wrist guards; gloves
for q, nm in ((1, '.L'), (-1, '.R')):
    X = [m.limb('upper' + nm, np.array([t]), np.array([-1.5]), np.array([.012 * U]))[0] for t in np.linspace(.25, .98, 10)] + [m.limb('fore' + nm, np.array([t]), np.array([-1.5]), np.array([.012 * U]))[0] for t in np.linspace(.06, .50, 7)]
    X = np.array(X); g = strip(X, np.gradient(X, axis=0) * 0 + A(q, -.1, .3), .028 * U, O1, .35, 'cloth'); m.fit(g)
m.shell(lambda c: lo((c.fo - .52) * 24, (1.00 - c.fo) * 24, c.arm), .040, lambda c: white(.4 + .6 * c.fo), O1, mat='cloth', relax=8, trim_r=.016)
for f0, r in ((.69, .013), (.83, .013)):
    m.seam(lambda c, f0=f0: (c.fo - f0) * 24, lambda c: c.arm, .046, N1, r)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 24), .010, I1, None, mat='skin', relax=2)

# ---------------------------------------------------------------- legs: navy leggings with an orange line, knee guards, court shoes
for q, nm in ((1, '.L'), (-1, '.R')):
    for b_, t0, t1 in (('thigh', .30, .985), ('shin', .015, .70)):         # the team's line down the outside
        X = np.array([m.limb(b_ + nm, np.array([x]), np.array([-1.5]), np.array([.014 * U]))[0] for x in np.linspace(t0, t1, 11)])
        m.add(strip(X, np.tile(A(q, -.15, 0), (len(X), 1)), .034 * U, O1, .35, 'cloth', taper=False), b_ + nm)
    kn_ = m.limb('shin' + nm, np.array([.02]), np.array([0.]), np.array([.030 * U]))[0]
    g = lathe([(0, .135 * U), (.10 * U, .125 * U), (.19 * U, .080 * U), (.235 * U, .010 * U), (.225 * U, -.08 * U), (.16 * U, -.10 * U)], 32, 3, 180).scale(1, 1.18, 1)
    m.add(g.aim(kn_, FRONT, UP).grad(I1, I2, 'z').use('bone'), 'shin' + nm)
    m.add(ring(.150 * U, .017 * U, 32, 8, sharp=180).scale(1, 1.18, 1).aim(kn_ + FRONT * .108 * U, FRONT, UP).paint(O1).use('bone'), 'shin' + nm)
m.shell(lambda c: lo((c.sh - .74) * 37, (1.02 - c.sh) * 37, c.leg), .032, lambda c: white(.6), O1, mat='cloth', relax=6, trim_r=.012)      # socks
m.shoes(I1, N0, shaft=None, trim=None)
an, to = m.P['ankle'], m.P['toe']
ff = unit((to - an) * [1, 1, 0]); fs = np.cross(UP, ff); FL = np.linalg.norm((to - an)[:2])
G_ = lambda a, b, c: an * [1, 1, 0] + ff * a * FL + fs * b * U + UP * c * U
a = np.linspace(0, 2 * pi, 44, endpoint=False)
ox = .55 + .86 * cos(a); wd_ = .160 * (1 - .20 * np.exp(-((ox - .35) / .25) ** 2)) * np.abs(sin(a)) ** .75 * np.sign(sin(a)) * np.where(ox < .1, .88, 1)
lay = lambda k, z0, rise=0.: np.array([G_(.55 + (x - .55) * k, y * k, z0 + rise * (max(.05 - x, 0) * .8 + .28 * max(x - 1.0, 0))) for x, y in zip(ox, wd_)])
sole = [(.93, .002), (1.0, .014), (1.02, .040), (.985, .050), (1.02, .062), (1.045, .095), (1.03, .128), (.96, .140)]      # a real sole: tread, a groove, a rounded middle
g = _stitch([lay(k, z, .4) for k, z in sole], True, 180); kr = np.concatenate([np.repeat(np.arange(8), 44), [0, 7]])
g.col[:, :3] = np.where((kr < 3)[:, None], rgb(N0), np.where(((kr == 3) | (kr == 4))[:, None], rgb(O1), rgb(I2)))
m.add(g.use('skin'), 'foot.L', mirror=True).keep = True
for i, x in enumerate((.36, .50, .64, .78)):                                # laces over the tongue
    h_ = .305 - .13 * (x - .30) ** 1.0
    P = spline(np.array([G_(x - .03, -.085, h_ - .070), G_(x, -.045, h_ - .010), G_(x, .045, h_ - .010), G_(x + .03, .085, h_ - .070)]), 5)
    m.add(rod(P, .017 * U, 7, 1).paint(O1).use('cloth'), 'foot.L', mirror=True)
g = sweep(spline(np.array([G_(.10, 0, .43), G_(.24, 0, .365), G_(.46, 0, .285), G_(.80, 0, .205)]), 5), UP + ff * .4, np.linspace(.085, .070, 16) * U, .022 * U, -.3, 14); m.add(g.paint(N1).use('cloth'), 'foot.L', mirror=True)
for s in (1, -1):                                                          # a swept navy stripe on each side of the shoe
    P = spline(np.array([G_(-.08, s * .110, .225), G_(.20, s * .128, .130 + .02), G_(.55, s * .142, .165), G_(.88, s * .150, .200)]), 6)
    m.add(sweep(P, fs * s + UP * .5, np.interp(np.linspace(0, 1, 19), (0, .4, 1), (.012, .042, .006)) * U, .014 * U, 0, 10).paint(N1).use('cloth'), 'foot.L', mirror=True)

# ---------------------------------------------------------------- the quiver with three glowing balls, behind her left hip
qa = 2.15; qo = m.torso(np.array([qa]), 97.0, np.array([.52 * U]))[0]; qr = A(sin(qa), -cos(qa), 0)
qx = unit(UP + qr * .30 + A(0, .22, 0))
QS = lambda prof, seg=28: lathe([(r_ * U, z * U) for r_, z in prof], seg, 2, 180).aim(qo, qx, qr)
m.add(QS([(0, -.92), (.12, -.91), (.205, -.84), (.225, -.6), (.240, .20), (.250, .32), (.215, .33), (.20, .10)]).grad(N0, N2, 'z').use('bone'), 'hips')
for z, r_, c_ in ((.30, .262, O1), (-.20, .245, I2), (-.70, .232, O1)):
    m.add(QS([(r_ - .02, z - .05), (r_, z - .03), (r_, z + .03), (r_ - .02, z + .05)]).paint(c_).use('bone'), 'hips')
m.add(rod(np.array([qo + qx * .10 * U - qr * .16 * U, m.torso(np.array([qa]), 103, np.array([.12 * U]))[0]]), .035 * U, 8, 3).paint(N1).use('cloth'), 'hips')


def ball_(c, R, seg=18):
    """A tennis ball that glows, with its white seam."""
    g = ball(R, seg, 12).move(*c); u = (g.v - c) / R
    s_ = np.abs(u[:, 0] * np.sqrt(np.maximum(1 - u[:, 2] ** 2, 0)) * 1.0 - .55 * sin(2 * np.arctan2(u[:, 1], u[:, 2])))
    g.col[:, :3] = ramp([(0, BALL[2]), (.5, BALL[1]), (1, BALL[0])], .5 + .5 * u[:, 2]); g.tint('#ffffff', smoothstep(s_, .16, .06))
    return g


for i in range(3):
    b = 2 * pi * i / 3 + .4; sx = unit(np.cross(qx, qr))
    c = qo + qx * (.33 + .05 * i) * U + (qr * cos(b) + sx * sin(b)) * .105 * U
    m.add(ball_(c, .128 * U).use('glow:#e4ff6a'), 'hips')

# ---------------------------------------------------------------- the racket: two gilded wings meet round a field of glowing strings
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Bs = lambda P: np.array([B(*p) for p in P])
m.bone('racket', B(0, 0, 0), B(0, 0, 2.0), 'hand.R')
R_ = lambda g: m.add(g, 'racket')
SW, RX, RZ = 3.22, 1.10, 1.42                                              # middle of the strings, half width, half height, in heads
R_(rod(Bs([(0, 0, -.62), (0, 0, .75)]), .074 * U, 14, 4).paint(N0).use('skin'))
h = np.linspace(0, 1, 60)
R_(cord(g_ + np.outer(.080 * U * cos(h * 46), side) + np.outer(.080 * U * sin(h * 46), pn) + np.outer((-.55 + 1.20 * h) * U, ax), np.outer(cos(h * 46), side) + np.outer(sin(h * 46), pn), .020 * U, .6, False, None, O1, 6, 'cloth'))
SD = lambda prof, sg=22: lathe([(r_ * U, z * U) for r_, z in prof], sg, 2, 180).aim(g_, ax, side)
R_(SD([(0, -.76), (.09, -.75), (.125, -.68), (.115, -.60), (.08, -.56)]).paint(A2).use('metal'))
R_(SD([(.080, .66), (.125, .70), (.135, .77), (.120, .84), (.085, .90)]).paint(A2).use('metal'))
fr = lambda t, k=1.0: (RX * k * sin(t) * (1 - .10 * cos(t)), 0, SW + RZ * k * -cos(t))      # 0 = at the throat, pi = at the top
for s in (1, -1):                                                          # the throat: two arms that open into the frame
    P = spline(Bs([(0, 0, .85), (s * .04, 0, 1.15), (s * .22, 0, 1.55), fr(s * .62)]), 7)
    R_(tube(P, np.interp(np.linspace(0, 1, len(P)), (0, .3, 1), (.085, .070, .072)) * U, 12, 1, sharp=180).grad(A1, A2, tuple(ax)).use('metal'))
    t_ = np.linspace(.50, pi - .05, 34)
    P = Bs([fr(s * x) for x in t_]); out_ = P - B(0, 0, SW)
    g = sweep(P, out_, np.interp(t_, (.5, 1.2, 2.4, 3.1), (.070, .095, .085, .060)) * U, .062 * U, 0, 14); R_(tone(g, [(0, A1), (.5, A2), (1, A3)]).use('metal'))
    for r_, (n, L0, L1, W, cc, dz) in enumerate(((10, .98, .62, .30, [(0, A0), (.4, A1), (.8, A2), (1, A3)], 0), (9, .54, .36, .27, [(0, A1), (1, A3)], .034))):
        for i in range(n):
            t = .62 + (pi - .78) * (i + .5 * r_) / (n - 1 + .5 * r_)
            o = B(*fr(s * t)); rad = unit(o - B(0, 0, SW)); tg = unit(B(*fr(s * (t + .02))) - B(*fr(s * (t - .02))))
            d = unit(rad * .62 + tg * .85)                                 # the feathers lie along the rim and rise to its top
            for f_ in ((1, -1) if r_ else (1,)):
                g = petal(o + rad * .03 * U + pn * f_ * dz * U, d, pn * f_, (L0 + (L1 - L0) * i / n) * U, W * U, 0, bud(9, .30, .5, .62), .045 * U if not r_ else .028 * U, 0, 10, 0, .012 * U)
                R_(tone(g, cc, None, I2 if r_ == 0 else None, .12, A0 if r_ == 0 else None, .06).use('metal'))
top_ = B(*fr(pi)); R_(ball((.125 * U, .085 * U, .125 * U), 16, 10).aim(top_, ax, -pn).paint('#ff9a3a').use('gem')); R_(ring(.125 * U, .026 * U, 24, 8, sharp=180).aim(top_, pn, ax).paint(A3).use('metal'))
for i in range(9):                                                         # strings: long ones and cross ones
    x = (i - 4) / 4.6 * RX; z = RZ * math.sqrt(max(1 - (x / RX) ** 2, 0)) * .97
    P = Bs([(x, .012 * (-1) ** i, SW + v) for v in np.linspace(-z, z, 4)]); R_(tube(P, .017 * U, 5, 1, sharp=180).paint(SKY).use('glow:' + SKY))
for i in range(12):
    z = (i - 5.5) / 6.1 * RZ; x = RX * math.sqrt(max(1 - (z / RZ) ** 2, 0)) * .97
    P = Bs([(v, .012 * (-1) ** i, SW + z) for v in np.linspace(-x, x, 4)]); R_(tube(P, .017 * U, 5, 1, sharp=180).paint(SKY).use('glow:' + SKY))
t_ = np.linspace(0, 2 * pi, 40, endpoint=False)                             # a breath of light between them, so that the head reads from far away
v = np.vstack([[B(0, 0, SW)], [B(*fr(x, .95)) for x in t_]]); c = np.vstack([[*rgb(SKY), .16], np.tile([*rgb('#7ed4f6'), .42], (40, 1))])
for s in (1, -1):
    m.add(Geo(v + unit(pn) * s * .055 * U, [(0, i + 1, (i + 1) % 40 + 1)[::s] for i in range(40)], c * [1, 1, 1, .62], mat='fx', sharp=180), 'racket')

# ---------------------------------------------------------------- posture and moves
UD = {nm: Vector(unit((m.P['elbow'] - m.P['shoulder']) * [s, 1, 1])) for s, nm in ((1, '.L'), (-1, '.R'))}
AN = m.P['ankle'][2]
RL = quat((0, 0, 0))


def caps(a, f):
    """The shoulder caps follow the swing of the arm, not its twist."""
    for nm in ('.L', '.R'):
        c = a.d('chest').to_quaternion(); d = c.inverted() @ (a.at('upper' + nm, m.bones['fore' + nm][0]) - a.at('upper' + nm, m.bones['upper' + nm][0]))
        a.turn('pauld' + nm, c @ Quaternion().slerp(UD[nm].rotation_difference(d.normalized()), .55))


def rk(p, at, along, face, left, lpole=(.8, .6, -.6), pole=(-.8, .5, -.7), W=None):
    """The racket hand at `at`, the racket along `along`, its strings looking to `face`; the left wrist at `left`."""
    m.hold(p, -1, at, along, face, pole)
    m.place(p, 'arm.L', left, lpole, W)
    return p


def ready(k=0.0):
    """Light on her feet, side-on, the racket up beside her."""
    p = m.fight(1, .16, .62, 24, 5, (0, .05))
    p['hips']['loc'] = (*p['hips']['loc'][:2], p['hips']['loc'][2] + .012 * k); p['head'] = (-3, 0, 12); p['chest'] = (1 - 1.5 * k, 0, -8)
    m.place(p, 'leg.R', A(-.20, .24, AN + .05), (-.6, -.9, .1), quat((16, 0, -38)))
    return rk(p, A(-.50, -.26, 1.12 + .014 * k), (-.30, -.05, 1), (.25, -1, .30), A(.42, -.42, 1.10 + .012 * k), W=quat((-30, 20, -50)))


READY = ready()
m.stance(READY)


# ---------------------------------------------------------------- things of light
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')





def curl(R0, R1, a0, a1, w, n=44, h=0.0, al=.95):
    """A streak of wind in the plane x, y: from radius R0 to R1, bright in the middle, thin at both ends."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n); R = R0 + (R1 - R0) * k
    ww = w * sin(pi * np.clip(k, .004, .996) ** .8) ** .8
    v, c = [], []
    for q, col, e in ((-1, W2_, .15), (-.35, W1_, .8), (.15, W0_, 1), (1, W2_, .05)):
        v.append(np.stack([(R + q * ww) * sin(a), -(R + q * ww) * cos(a), np.full(n, h) + 0 * k], 1)); c.append(np.tile(np.append(rgb(col), al * e), (n, 1)))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def place(g, o, n, up):
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v @ np.array([x, up, n]) + np.asarray(o, float)
    return g


FXR = {}


def fxn(n, p, d=UP):
    FXR[n] = np.asarray(p, float); return fxb(n, p, d)


def bent(o, d, sh=.35):
    """A crescent roof: two blades that lean apart, so that no camera sees it edge-on."""
    return [place(crescent(1.12, -100, 78, .34, ('#ffffff', '#d3f3ff', '#5fb8ea'), 52, .95), o, unit(d + A(s * sh, 0, 0)), UP) for s in (1, -1)]


SH = A(-.12, -.30, 2.02)                                                   # the middle of the stroke
fxn('fx_cut', SH, X_)
for g in bent(SH, A(1, 0, 0)):
    m.add(g, 'fx_cut')
CT = A(-.22, -.92, 2.86); TG = A(0, -6.0, 1.30); FD = unit(TG - CT)        # where she meets the ball, and where it goes
fxn('fx_toss', A(0, 0, 1)); m.add(ball_(A(0, 0, 1), .075, 16).use('fx'), 'fx_toss')
c = np.vstack([[*rgb(BALL[1]), .55], np.tile([*rgb(BALL[1]), 0], (24, 1))]); t_ = np.linspace(0, 2 * pi, 24, endpoint=False)
for nn_ in (unit(A(0, -1, 0)), UP, X_):
    g = Geo(np.vstack([[0, 0, 0], np.stack([cos(t_) * .20, sin(t_) * .20, 0 * t_], 1)]), [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)], c, mat='fx', sharp=180)
    m.add(place(g, A(0, 0, 1), nn_, UP if nn_[2] < .5 else FRONT), 'fx_toss')
fxn('fx_comet', CT, -FD)                                                   # the comet: ball, three winding tails, a spiral of feathers
cx = unit(np.cross(FD, UP)); cu = np.cross(cx, FD)
CW = lambda a, r_, s_: CT - FD * s_ + (cx * cos(a) + cu * sin(a)) * r_
m.add(ball_(CT, .125, 18).use('fx'), 'fx_comet')
for k_ in range(4):
    s_ = np.linspace(0, 1, 26); a = 2 * pi * k_ / 4 + s_ * 4.6; R = .10 + .20 * s_ ** .8
    wd = .10 * (1 - s_) ** .7 + .008; v, c = [], []
    for q, cc, e in ((-1, '#9be23a', .1), (0, '#f8ffc0', 1), (1, W2_, .1)):
        v.append(np.array([CW(x + q * w_ / max(r_, .1), r_, y * 1.55) for x, r_, y, w_ in zip(a, R, s_, wd)])); c.append(np.column_stack([np.tile(rgb(cc), (26, 1)), e * (1 - s_) ** .8]))
    m.add(Geo(np.vstack(v), [(j * 26 + i, j * 26 + i + 1, (j + 1) * 26 + i + 1, (j + 1) * 26 + i) for j in range(2) for i in range(25)], np.vstack(c), mat='fx', sharp=180), 'fx_comet')
for i in range(11):
    s_ = .22 + .115 * i; a = 1.25 * i; o = CW(a, .20 + .11 * s_, s_); rd = unit(CW(a, 1, 0) - CT); tg = np.cross(FD, rd)
    g = petal(o, unit(-FD * .9 + tg * .5 + rd * .25), rd, .26 - .007 * i, .080, 20, bud(8, .4, .5, .6), .010, -.2, 8, 12)
    m.add(tone(g, FC if i % 3 else COR, None, None).use('bone'), 'fx_comet')
FLY = []
for i in range(9):                                                         # feathers and a ring where it strikes
    a = 2 * pi * i / 9 + .2; FLY.append(unit(A(cos(a), .45 + .2 * (i % 2), sin(a)))); n = fxn(f'fx_fea{i}', TG)
    g = petal(TG - FLY[-1] * .10, FLY[-1], unit(np.cross(FLY[-1], A(.3, 1, .2))), .26, .085, 30, bud(8, .4, .5, .6), .010, -.2, 8, 20)
    m.add(tone(g, FC if i % 3 else COR, None, None).use('bone'), n)
HN = unit(A(0, 1, .55))
for i, (R, w_) in enumerate(((.55, .12), (.40, .07))):
    fxn(f'fx_ring{i}', TG, HN); m.add(place(disc_ring(R, w_, 56, '#ffffff', ('#d8ff5a', W2_)[i], 1, .05), TG, HN, UP), f'fx_ring{i}')
fxn('fx_star', TG, HN); m.add(place(star(.95, 8, .10, '#ffffff', '#e6ff8a'), TG + HN * .05, HN, UP), 'fx_star')
fxn('fx_ping', CT, HN); m.add(place(star(.62, 8, .09, '#ffffff', W1_), CT, HN, UP), 'fx_ping')

NW, NH, NY = 1.10, 1.22, -.98                                              # the net of light between two posts
fxn('fx_net', A(0, NY, 0)); m.bone('fx_bag', A(0, NY, .75), A(0, NY, 1.05), 'fx_net')
bag = lambda P: np.clip(1 - (P[:, 0] / NW) ** 2, 0, 1) ** 1.3 * np.clip(sin(pi * np.clip(P[:, 2] / NH * .86, 0, 1)), 0, 1) ** .8


def nadd(g):
    b = bag(g.v); g.w = ('map', {'fx_net': 1 - b, 'fx_bag': b}, 0); g.sharp = 181; g.keep = True; m.add(g)


def bar(P, w_, c0, al):
    P = np.asarray(P, float); T = unit(P[-1] - P[0]); s_ = unit(np.cross(T, A(0, 1, 0))); n_ = len(P)
    v = np.vstack([P + s_ * w_ * q for q in (-1, 0, 1)]); c = np.vstack([np.tile([*rgb(c_), a_], (n_, 1)) for c_, a_ in ((W2_, al * .25), (c0, al), (W2_, al * .25))])
    nadd(Geo(v, [(j * n_ + i, j * n_ + i + 1, (j + 1) * n_ + i + 1, (j + 1) * n_ + i) for j in range(2) for i in range(n_ - 1)], c, mat='fx'))


sag = lambda x: NH - .075 * (1 - (x / NW) ** 2)                            # the top hangs a little in the middle
for i in range(1, 16):
    x = -NW + 2 * NW * i / 16; bar([(x, NY, .06 + (sag(x) - .06) * k_) for k_ in np.linspace(0, 1, 9)], .011, W1_, .85)
for j in range(8):
    bar([(x, NY, .06 + (sag(x) - .06) * j / 8) for x in np.linspace(-NW, NW, 21)], .011, W1_, .85)
for z_, w_, cc in ((0, .055, '#ffffff'), (.0, .018, '#ffc35c')):
    bar([(x, NY - .006 * (w_ < .03), sag(x) + z_) for x in np.linspace(-NW, NW, 25)], w_, cc, 1)
x = np.linspace(-NW, NW, 17); v = np.array([(a_, NY + .004, z_ * sag(a_)) for z_ in np.linspace(.05, 1, 7) for a_ in x])
nadd(Geo(v, [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(6) for i in range(16)], np.tile([*rgb('#8fdcff'), .15], (len(v), 1)), mat='fx'))
for s in (1, -1):
    P0 = A(s * (NW + .03), NY, 0)
    m.add(lathe([(.10, 0), (.10, .02), (.045, .05), (.034, .08), (.030, NH + .02), (.045, NH + .03), (.040, NH + .06), (.055, NH + .10), (0, NH + .155)], 18, 2, 60).move(*P0).grad(N1, I2, 'z').use('bone'), 'fx_net')
    for i in range(3):                                                     # each post wears a small wing
        d = unit(A(s, .10, .9 - .55 * i)); m.add(tone(petal(P0 + UP * (NH + .03 - .03 * i), d, FRONT, .30 - .05 * i, .085, 12, bud(8, .4, .5, .6), .012, 0, 8), [(0, A1), (1, A3)], None, None).use('metal'), 'fx_net')
IM = A(.10, NY - .10, .86)
fxn('fx_blow', IM, unit(A(0, -1, .5))); m.add(place(star(.55, 8, .10, '#ffffff', W1_), IM, unit(A(0, -1, .5)), UP), 'fx_blow')
for i in range(2):
    n = fxn(f'fx_wav{i}', IM, FRONT); m.add(place(disc_ring(.42, .05, 48, '#ffffff', W1_, .95, .1), IM, unit(A(0, -1, .25)), UP), n)

LINES = []                                                                 # the lines of a court
for i, (p0, p1, w_) in enumerate((((-1.15, 1.0), (1.15, 1.0), .028), ((1.15, 1.0), (1.15, -1.35), .028), ((-1.15, 1.0), (-1.15, -1.35), .028), ((1.15, -.45), (-1.15, -.45), .024), ((0, -.45), (0, -1.35), .024), ((-1.15, -1.35), (1.15, -1.35), .028))):
    p0, p1 = A(*p0, .014), A(*p1, .014); d = unit(p1 - p0); s_ = np.cross(UP, d); L = np.linalg.norm(p1 - p0); n = fxn(f'fx_line{i}', p0); LINES.append((n, abs(d[0]) > .5))
    v = np.array([p0 + d * L * k_ + s_ * w_ * q + UP * (.001 if abs(q) < 2 else 0) for q in (-2.4, -1, 1, 2.4) for k_ in (0, 1)])
    c = np.array([[*rgb(W2_), 0]] * 2 + [[*rgb('#ffffff'), 1]] * 4 + [[*rgb(W2_), 0]] * 2)
    m.add(Geo(v, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)], c, mat='fx', sharp=180), n)
for i in range(2):
    n = fxn(f'fx_land{i}', A(0, 0, .03)); m.add(disc_ring(.75, .10, 56, '#ffffff', W2_, .9, 0).move(0, 0, .03), n)
    for k_ in range(3):
        m.add(curl(.45, .95, 120 * k_ + 60 * i, 120 * k_ + 60 * i + 105, .05).move(0, 0, .04), n)

# ---------------------------------------------------------------- idle
def live(a, f, amp=1.0):
    caps(a, f)


RV = {f'pauld{q}': (0, 0, 0) for q in ('.L', '.R')}
m.play('idle', 84, {0: READY, 42: ready(1.0)}, m.blink({}, 30, 66), live, loop=True, step=2)

# ---------------------------------------------------------------- attack: the toss, the bow, the stroke
ATT, HIT = 76, 43
LW = quat((-20, 10, -30))


def air(z, y, hip, sp, ch, hd, lz=(.10, -.06), knee=.0):
    """In the air: hips, spine and chest given; the legs trail."""
    p = m.fight(1, .1, .6, 20, 4, (0, 0))
    p['hips'] = dict(rot=hip, loc=(0, y, z)); p['spine'] = sp; p['chest'] = ch; p['neck'] = (hd[0] * .4, 0, hd[2] * .4); p['head'] = (hd[0] * .6, hd[1], hd[2] * .6)
    m.place(p, 'leg.L', A(.10, y - .10 + lz[0], z + AN + .10 + knee), (.15, -1, .1), quat((34, 0, 4)))
    m.place(p, 'leg.R', A(-.11, y + .16 + lz[1] + knee, z + AN + .22 + knee), (-.2, -1, 0), quat((52, 0, -14)))
    return p


T0 = m.fight(1, .20, .72, 40, 6, (0, .05)); T0['head'] = (6, 0, 14)
T0 = rk(T0, A(-.44, -.16, .98), (-.42, -.20, .88), (.6, -1, .2), A(.26, -.52, 1.04), W=quat((-60, 0, -30)))
T1 = m.fight(1, .06, .72, 44, -4, (0, .05)); T1['head'] = (-20, 0, 20)
T1 = rk(T1, A(-.56, .16, 1.28), (-.45, .25, .86), (.7, -.8, 0), A(.22, -.50, 1.78), (1, .3, 0), W=quat((-120, 0, -20)))
BOW = m.fight(1, .42, .62, 50, -16, (0, .02)); BOW['spine'] = (-12, 6, 0); BOW['chest'] = (-16, 8, -8); BOW['neck'] = (-8, 0, 12); BOW['head'] = (-20, 0, 22)      # bent like a bow
BOW = rk(BOW, A(-.50, .28, 1.52), (-.10, .42, .90), (.9, -.5, 0), A(.24, -.40, 1.92), (1, .3, 0), (-1, .5, .2), quat((-140, 0, -20)))
DROP = rk(air(.20, -.10, (-10, 0, -40), (-10, 4, 6), (-12, 4, 12), (-14, 0, 24)), A(-.36, .16, 1.98), (.10, .62, -.78), (.9, 0, .1), A(.40, -.36, 1.72), (1, .3, 0), (-1, .3, .8), LW)
CONT = rk(air(.38, -.28, (4, 0, 4), (4, -4, 4), (4, -6, 6), (-6, 0, 0)), A(-.24, -.60, 2.42), (.02, -.34, .94), (0, -1, -.25), A(.34, -.44, 1.52), (1, .3, -.3), (-1, .2, .2), LW)
FOL1 = rk(air(.24, -.42, (14, 0, 20), (12, -4, 8), (14, -4, 10), (-16, 0, -14), (.02, .10)), A(.02, -.92, 1.62), (.14, -.88, -.20), (.1, -.3, -1), A(.42, -.26, 1.42), (1, .3, -.3), (-1, 0, .1), LW)
FOL2 = m.fight(-1, .45, .9, 34, 20, (0, -1.6)); FOL2['head'] = (-22, 0, -14)
FOL2 = rk(FOL2, A(.18, -.92, .92), (.72, -.10, -.35), (.2, -.4, -1), A(.44, -.34, 1.14), (1, .4, -.4), (-1, -.2, -.3), LW)
UPR = m.fight(-1, .20, .7, 20, 6, (0, -.8)); UPR = rk(UPR, A(-.34, -.60, 1.10), (-.10, -.40, .90), (.25, -1, .3), A(.42, -.52, 1.10), W=LW)
KA = m.blink({}, 68)
Z1 = A(0, 0, 1)
hd_ = lambda *p: tuple(A(*p) - Z1)
show(KA, 'fx_toss', (4, .3, hd_(.27, -.60, 1.12)), (8, 1, hd_(.27, -.61, 1.13)), (10, 1, hd_(.27, -.61, 1.10)), (13, 1, hd_(.23, -.62, 1.60)), (16, 1, hd_(.18, -.66, 2.35)), (20, 1.05, hd_(.08, -.74, 2.98)), (24, 1.1, hd_(0, -.80, 3.22)), (28, 1.1, hd_(-.10, -.86, 3.16)), (32, 1.1, tuple(CT - Z1)), (33, .3, tuple(CT - Z1)))
show(KA, 'fx_ping', (31, .3), (34, 1.25), (39, 0))
show(KA, 'fx_cut', (28, .5, (0, .10, 0), (110, 0, 0)), (31, .95, (0, 0, 0), (50, 0, 0)), (34, 1.05, (0, 0, 0), (0, 0, 0)), (39, 1.12, (0, -.05, -.05), (-40, 0, 0)), (44, .02, (0, -.08, -.10), (-58, 0, 0)))
show(KA, 'fx_comet', (32, .6, (0, 0, 0)), (34, .95, tuple((TG - CT) * .16)), (HIT, 1.15, tuple(TG - CT)), (HIT + 2, .02, tuple((TG - CT) * 1.02)))
for i in range(2):
    show(KA, f'fx_ring{i}', (HIT - 1 + 2 * i, .25), (HIT + 6 + 2 * i, 1.35 + .3 * i), (HIT + 13 + 2 * i, (1.75 + .3 * i, .02, 1.75) if 0 else 0))
show(KA, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
for i, d in enumerate(FLY):
    k_ = .75 + .2 * (i % 3)
    show(KA, f'fx_fea{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.2, tuple(d * k_), (70, 30 * i, 60)), (HIT + 17, 1.0, tuple(d * k_ * 1.4 - UP * .10), (140, 30 * i, 150)), (HIT + 26, 0, tuple(d * k_ * 1.6 - UP * .35), (210, 30 * i, 240)))


def fly(a, f):
    caps(a, f)
    if 31 <= f <= HIT + 3:
        a.turn('fx_comet', Quaternion(Vector(FD), .62 * (f - 31)))


m.play('attack', ATT, {9: T0, 15: T1, 22: BOW, 25: BOW, 29: DROP, 32: CONT, 36: FOL1, 43: FOL2, 50: FOL2, 62: UPR}, KA, fly, step=1, hit=HIT)

# ---------------------------------------------------------------- defend: the net
DEF, GA, GB = 66, 13, 47
low = lambda d, y, l: m.fight(1, d, .95, 16, l, (0, y))
G1 = rk(low(1.10, .30, 20), A(-.30, -.46, .90), (.96, -.10, .20), (0, -1, .1), A(.17, -.54, 1.04), (.9, .2, -.7), (-1, .1, -.6), quat((-70, 20, 40)))
G2 = rk(low(1.30, .52, 24), A(-.30, -.34, .84), (.96, -.10, .20), (0, -1, .1), A(.17, -.42, .98), (.9, .2, -.7), (-1, .1, -.6), quat((-70, 20, 40)))
KD = m.blink({}, 30, 58, shut=.4)
F_ = .001
show(KD, 'fx_net', (GA - 7, (F_, F_, 1)), (GA - 3, (1, .10, 1)), (GA, (1, 1.05, 1)), (GA + 3, (1, 1, 1)), (GB, (1, 1, 1)), (GB + 5, (1, .06, 1)), (GB + 8, (F_, F_, 1)))
for f, y in ((28, 0), (31, .44), (35, -.24), (39, .13), (43, -.05), (46, 0)):
    KD.setdefault(f, {})['fx_bag'] = dict(loc=(0, y, 0), scale=1.0)
for f in (0, DEF):
    KD.setdefault(f, {})['fx_bag'] = dict(loc=(0, 0, 0), scale=1.0)
show(KD, 'fx_blow', (28, .3), (31, 1.2, (0, .20, 0)), (37, 0, (0, .1, 0)))
for i in range(2):
    show(KD, f'fx_wav{i}', (29 + 3 * i, .2, (0, .20, 0)), (35 + 3 * i, 1.3, (0, .06, 0)), (41 + 3 * i, 1.9, (0, 0, 0)), (43 + 3 * i, 0))
m.play('defend', DEF, {10: G1, 27: G1, 31: G2, 38: G1, GB: G1}, KD, live, step=1, guard=(GA, GB))

# ---------------------------------------------------------------- summon: a court draws itself, she drops in, a split step, the racket spins
SUM = 63
D0 = rk(air(1.75, .0, (6, 0, -10), (2, 0, 4), (4, 0, 4), (14, 0, 6), knee=.16), A(-.62, -.10, 3.30), (-.55, .10, .85), (.2, -1, .2), A(.62, -.14, 3.26), (.6, .5, -.4), W=quat((-60, 40, -40)))
D1 = rk(air(.50, .0, (4, 0, -8), (0, 0, 4), (0, 0, 4), (12, 0, 4), knee=.05), A(-.60, -.12, 2.10), (-.60, .10, .85), (.2, -1, .2), A(.62, -.16, 2.02), (.6, .5, -.4), W=quat((-60, 40, -40)))
SPL = m.fight(1, .62, 1.0, 4, 20, (0, .1)); m.place(SPL, 'leg.L', A(.36, -.14, AN), (.5, -1, .1), 16); m.place(SPL, 'leg.R', A(-.36, -.10, AN), (-.5, -1, .1), -16); SPL['head'] = (-20, 0, 0)
SPL = rk(SPL, A(-.46, -.46, .86), (-.40, -.45, .75), (.3, -1, .3), A(.46, -.50, .86), W=LW)
SH1 = m.stand(1, 8, 1.0, 0); m.place(SH1, 'leg.L', A(.22, -.10, AN), (.3, -1, .1), 14); m.place(SH1, 'leg.R', A(-.24, .02, AN), (-.4, -1, .1), -22)
SH1 = rk(SH1, A(-.40, -.44, 1.20), (-.12, -.10, 1), (.2, -1, .1), A(.40, -.20, 1.02), (1, .6, -.2), W=quat((-10, 30, -20)))
SQ = Vector(unit(A(-.12, -.10, 1)))


def twirl(a, f):
    caps(a, f)
    k = float(pchip([0, 33, 38, 48, 53, SUM], [0, 0, .5, 2.6, 3, 3], float(f)))
    if 1e-4 < k < 2.9999:
        a.turn('racket', Quaternion(SQ, 2 * pi * k) @ a.d('racket').to_quaternion())


KS = m.blink({}, 56)
for i, (n, xx) in enumerate(LINES):
    f0 = 1 + 3 * i; v_ = lambda L_, w_: (L_, 1, w_) if xx else (w_, 1, L_)
    show(KS, n, (f0, v_(F_, .5)), (f0 + 7, v_(1, 1)), (40, v_(1, 1)), (54, v_(1, F_)))
for i in range(2):
    show(KS, f'fx_land{i}', (20 + 2 * i, .3, (0, 0, 0), (0, 0, 0)), (28 + 3 * i, 1.4 + .2 * i, (0, 0, 0), (0, 0, 60 - 120 * i)), (36 + 3 * i, 0, (0, 0, 0), (0, 0, 100 - 200 * i)))
m.play('summon', SUM, {0: D0, 5: D0, 16: D1, 21: SPL, 26: SPL, 34: SH1, 50: SH1, SUM: READY}, KS, twirl, step=1)

# ---------------------------------------------------------------- leave out what can never be seen
def lighten(rays=22):
    """Rigid parts of one bone hide each other for good: drop the faces that are closed in on every side, and thin the densest pieces."""
    from mathutils.bvhtree import BVHTree
    m._dress()
    for f in m._forms:
        f._dress()
    m._forms.clear(); m._dress = lambda: None
    count = lambda: sum(len(q) - 2 for g in m.parts for q in g.f)
    k = np.arange(rays) + .5
    ph, th_ = np.arccos(1 - 2 * k / rays), np.pi * (1 + 5 ** .5) * k
    dirs = [Vector(q) for q in np.stack([cos(th_) * sin(ph), sin(th_) * sin(ph), cos(ph)], 1)]
    n0, groups = count(), {}
    for g in m.parts:
        if g.fx:
            continue
        if g.w[0] == 'map' and max(v.max() for v in g.w[1].values()) > .985 and max(np.ptp(v) for v in g.w[1].values()) < .02:
            g.w = ('rigid', [max(g.w[1], key=lambda q: g.w[1][q].max())], 0)
        if g.w[0] == 'rigid':
            groups.setdefault(g.w[1][0], []).append(g)
    def thin(g, n):
        """Fewer triangles for a soft part, its weights carried over from the nearest old points."""
        if sum(len(q) - 2 for q in g.f) <= n:
            return
        if g.w[0] == 'map':
            v0, w0_ = g.v.copy(), g.w[1]
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            g.decimate(n)
            near = [kd.find_n(p, 3) for p in g.v]
            ix = np.array([[x[1] for x in q] for q in near]); ds = np.array([[1 / (x[2] + 1e-5) for x in q] for q in near]); ds /= ds.sum(1, keepdims=True)
            g.w = ('map', {b: (np.asarray(v)[ix] * ds).sum(1) for b, v in w0_.items()}, 0)
        else:
            g.decimate(n)

    dense = lambda g: sum(len(q) - 2 for q in g.f)
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False):
            continue
        c_ = dense(g)
        if g.mat == 'skin' and c_ > 5000:
            thin(g, 5200)
        elif g.mat == 'skin' and c_ > 3000:
            thin(g, 1700)
        elif c_ > 900 and g.w[0] == 'map' and g.mat in ('cloth', 'metal') and 'thigh.L' not in g.w[1]:
            thin(g, int(c_ * THIN))
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
            if getattr(g, 'keep', False):
                continue
            keep = []
            for q in g.f:
                p = g.v[list(q)]; c = p.mean(0)
                nn_ = np.cross(p[1] - p[0], p[2] - p[0]) if len(q) == 3 else np.cross(p[2] - p[0], p[3] - p[1])
                l = np.linalg.norm(nn_)
                if l < 1e-13:
                    continue
                nn_ = Vector(nn_ / l)
                if not all(tr.ray_cast(Vector(x) + nn_ * .0012, d, 4)[0] is not None for x in (c, *(c + (p - c) * .8)) for d in dirs if d.dot(nn_) > .08):
                    keep.append(q)
            if 0 < len(keep) < len(g.f):
                ids = sorted({i for q in keep for i in q}); mp_ = {i: j for j, i in enumerate(ids)}
                p0_ = g._p0()[ids]
                g.v, g.col, g.f = g.v[ids], g.col[ids], [tuple(mp_[i] for i in q) for q in keep]
                g.p0 = p0_
    print('  hidden triangles left out:', n0 - count())
    if '--count' in sys.argv:
        by = {}
        for g in m.parts:
            k_ = (g.mat, list(g.w[1])[0] if g.w[0] == 'rigid' else '*' + list(g.w[1])[0]); by[k_] = by.get(k_, 0) + sum(len(q) - 2 for q in g.f)
        print('   ', sorted(((v, k_) for k_, v in by.items()), reverse=True)[:22])
        for g in sorted(m.parts, key=lambda g: -len(g.f))[:28]:
            print('   ', sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[:3], np.round(g.v.mean(0), 2))
        for mt in ('hair', 'metal', 'bone', 'cloth', 'skin'):
            print('   ', mt, sum(len(q) - 2 for g in m.parts if g.mat == mt for q in g.f))





if '--draft' not in sys.argv or '--count' in sys.argv:
    lighten()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr_ = [x for x in sys.argv[2:] if x[:2] != '--'] or ['']
        v = (('body', 25, 5), ('body', 160, 10), ((m.HC, .72), 30, 2), ((A(0, 0, 1.35), 1.0), 180, 10), ((A(0, .1, 1.3), 2.0), -135, 55))
        m.preview(sys.argv[1], [('body', float(os.environ.get('YAW', 28)), float(os.environ.get('PITCH', 2)))] * len(fr_) if fr_ else v, clip or None, [int(x) for x in fr_] or 0, size=560 if fr_ else 640)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-2, zoom=1.06), ao_tint='#2a3060', ao=0 if '--draft' in sys.argv else .5, soft=1)
