"""Pollenna, Lady of the Seed Clock: the tall lady of the dandelion clocks. She floats in a gown of long toothed leaves over seed silk, under a hat that is one
open yellow bloom, behind a mask of leaves. Her wings are seed parachutes in three rows; her sceptre is a stem with a whole clock on it. She blows across it
and a hundred seeds go out, circle the enemy and burst into one golden bloom; when she guards, the clock grows round her as a globe.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _h

m = Human('pollenna', 'Pollenna, Lady of the Seed Clock', H=1.72, heads=7.9, build='f', attribute='WIND', type='Fairy', level=4, atk=1600, defense=1800, accent='#ffd84a', deck='Garden', role='small',
          range='ranged',
          lore='She danced for the wind once, and it has followed her from meadow to meadow ever since. '
               'With every turn a seed leaves her crown, and where it lands the next dancer is already counting the beat.')
U = m.U
m.budget = 120000
G0, G1, G2, G3 = '#134a2b', '#2f8f3c', '#74c64c', '#dcf79c'
Y0, Y1, Y2 = '#e08a12', '#ffc21f', '#ffe95e'                              # the bloom
SK0, SK1, SK2 = '#e3e8bb', '#f8f6dc', '#fffef4'                          # seed silk
SILK = ('#a8965c', '#ecdfae', '#fffbe4')
LF = [(0, G0), (.45, G1), (1, G2)]
SIDES = ((1, '.L'), (-1, '.R'))
AIR = .27                                                                  # how high she floats
rnd = np.random.default_rng(7)


# ---------------------------------------------------------------- shapes
def thin(g, share):
    """Fewer triangles; the weights are taken over from the nearest old points."""
    old, w = g.v.copy(), g.w
    g.decimate(max(24, int(sum(len(q) - 2 for q in g.f) * share)))
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        w = ('map', {b: (np.asarray(a)[J] * D).sum(1) for b, a in w[1].items()}, 0)
    g.w = w
    return g


def strip(P, N, w, col, h=.0007, W=None, mat='bone'):
    """An inlaid line: one open band that lies on a surface, a little higher in its middle. w = half width, one or one a point."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    T, S, N = frame_along(P, N)
    n = len(P)
    w = np.broadcast_to(np.asarray(w, float), n)
    v = np.stack([P - S * w[:, None] - N * h, P + N * h * 1.5, P + S * w[:, None] - N * h], 1).reshape(-1, 3)
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n - 1) for j in range(2)]
    g = Geo(v, f, mat=mat, sharp=180).paint(col)
    if np.cross(v[1] - v[0], v[3] - v[0]) @ N[0] < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def pappus(o, d, R, rays=22, cup=.35, cols=(SK0, SK1, SK2), layers=2, seed=0.0, web=.42):
    """The parachute of a dandelion seed: a star of fine silk rays round o that opens along d."""
    d = unit(d)
    a = unit(np.cross(d, (.31, .2, .93) if abs(d[2]) < .9 else (1, .2, .1))); b = np.cross(d, a)
    v, f, c = [], [], []
    for j in range(layers):
        k0 = len(v)
        cu, r1 = cup * (1 + .9 * j), R * (1 - .16 * j)
        ph = seed + pi / rays * j
        v.append(np.asarray(o, float) + d * R * .02 * j); c.append(rgb(cols[0]))
        for i in range(rays):
            q = 2 * pi * i / rays + ph
            v.append(o + (a * cos(q) + b * sin(q)) * r1 * web + d * R * cu * web * .75); c.append(rgb(cols[1]))
        for i in range(rays):
            q = 2 * pi * (i + .5) / rays + ph
            L = 1 - .10 * (i % 3 == 0) - .05 * (i % 2)
            v.append(o + (a * cos(q) + b * sin(q)) * r1 * L + d * R * cu * L ** 1.5); c.append(rgb(cols[2]))
        for i in range(rays):
            i2 = (i + 1) % rays
            f += [(k0, k0 + 1 + i, k0 + 1 + i2), (k0 + 1 + i, k0 + 1 + rays + i, k0 + 1 + i2)]
    return Geo(np.array(v), f, np.column_stack([np.array(c), np.ones(len(v))]), mat='cloth', sharp=180)


def seedling(root, d, L, R, rays=22, stem=.0035, cup=.35, face=None, seed=0.0, layers=2, ach=1.0):
    """A whole seed: achene, fine stalk, parachute. d = where the stalk goes, face = where the parachute opens."""
    d = unit(d); face = d if face is None else unit(face)
    e = np.asarray(root, float) + d * L
    k = rod([root, root + d * L * .5, e], [stem * 1.3, stem, stem], 4, 1, cap='none').paint('#cfe08a').use('bone')
    s_ = rod([root - d * .020 * ach, root + d * .006 * ach, root + d * .034 * ach], np.array([.001, .0065, .002]) * ach, 5, 2, cap='none').paint('#a8772c').use('bone')
    return [k, s_, pappus(e, face, R, rays, cup, seed=seed, layers=layers)]


def toothed(P, N, W, lobes=4, thick=.012, cup=-.16, sides=10, cols=LF, under=G1, rim=None, veins=True, weigh_=None, bone=None, base=.32):
    """The leaf that gives the dandelion its name, along the path P (a fine one) with its outer side to N: lobes that point back to the stem, a broad head."""
    P, N = np.asarray(P, float), np.asarray(N, float)
    a0, a1 = .08, .66
    if lobes:                                                              # every lobe swells softly and runs out towards the tip
        t = np.unique(np.concatenate([[0], np.concatenate([a0 + (a1 - a0) * (i + np.array([0, .16, .32, .52, .76])) / lobes for i in range(lobes)]), a1 + (1 - a1) * np.array([0, .10, .22, .38, .55, .72, .86, .95, 1])]))
        k = np.clip((t - a0) / (a1 - a0), 0, .9999) * lobes
        p = k % 1
        env = base + (.74 - base) * smoothstep(t, .05, a1)
        dent = pchip([0, .16, .32, .52, .76, 1], [.70, .90, 1.0, .95, .82, .70], p)
        w = np.where(t < a1, env * dent, .52 + .48 * sin(pi / 2 * np.clip((t - a1) / .10, 0, 1)))
        x = np.clip((t - a1 - .10) / (.90 - a1), 0, 1)
        w = np.where(t > a1 + .10, .06 + .94 * (1 - x ** 1.5) ** .9, w)
    else:
        t, w = bud(13, .85, base, .45)
    q = np.linspace(0, 1, len(P))
    Q = np.stack([np.interp(t, q, P[:, k]) for k in range(3)], 1); M = np.stack([np.interp(t, q, N[:, k]) for k in range(3)], 1) if N.ndim == 2 else np.tile(N, (len(t), 1))
    g = sweep(Q, M, W / 2 * w, np.minimum(thick / 2, W * w * .2) + .0006, cup, sides, W * .035)
    tone(g, cols, under, None, .1, G3, .05)
    out = [(g.use('bone'), g.t)]
    n = len(t)
    R_ = g.v[:n * sides].reshape(n, sides, 3)
    top = R_[:, 1:sides // 2]                                              # the outer side
    if rim:
        E = np.vstack([R_[:, 0], R_[-1:].mean(1), R_[::-1, sides // 2]]); et = np.concatenate([t, [1], t[::-1]])
        c = cord(E, np.vstack([M, M[-1:], M[::-1]]), .0048, 1, False, None, rim, 4)
        out.append((c, np.concatenate([np.repeat(et, 4), [0, 0]])))
    if veins:
        mid = top[:, top.shape[1] // 2]
        for i in range(lobes + 1 if lobes else 0):
            k = min(2 + 5 * i, n - 6)
            for sg in (0, -1):
                on, tip = top[min(k + 1, n - 1)][1 if sg == 0 else -2], R_[min(k + 1, n - 1), 0 if sg == 0 else sides // 2]
                p0 = mid[max(k - 2, 0)]
                p = np.array([p0, (p0 + on) / 2, on * .6 + tip * .4]) + M[k] * .0012
                s_ = strip(p, M[k], W * np.array([.018, .012, .005]), G3)
                out.append((s_, np.full(9, t[k])))
    for g, tt in out:
        if weigh_:
            g.w = ('map', weigh_(tt), 0); m.add(g)
        else:
            m.add(g, bone)
    return t, Q


def leafto(o, d, nr, L, W, bend=0, curl=0, bone=None, **kw):
    """A toothed leaf from o along d that bends away from nr."""
    d = unit(d); nr = np.asarray(nr, float); nr = unit(nr - d * (nr @ d))
    f = np.linspace(0, 1, 40)
    an = np.radians(-bend * f + curl * np.maximum(f - .55, 0) / .45)
    st = np.outer(cos(an), d) + np.outer(sin(an), nr)
    P = np.vstack([[0, 0, 0], np.cumsum((st[1:] + st[:-1]) / 2, 0) / 39]) * L + o
    return toothed(P, np.outer(cos(an), nr) - np.outer(sin(an), d), W, bone=bone, **kw)


# ---------------------------------------------------------------- body
m.hands(left=38, right=232, spread=.4)
g_, a_, p_ = m.grip[-1]
c_ = m.V[list(set().union(*[m.sets[i] for f in _h._FING[-1][1:] for i in f]))].mean(0)
m.grip[-1] = (g_ + (c_ - g_) - a_ * ((c_ - g_) @ a_), a_, p_)
m.suit('#3b7a4a', lines=False)
bust = lambda c: 131.5 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 97, bust(c), c.trunk + 1), .022, lambda c: ramp([(0, G0), (.6, G1), (1, G2)], (c.z - 96) / 34), GOLD, mat='bone', relax=8)
# two leaves close over the bodice from the sides; silk shows between them
m.shell(lambda c: lo(c.z - 97, bust(c) - 1, 1.0 + .30 * (c.z - 100) - c.ax, -c.y), .034, lambda c: ramp([(0, '#b9c98c'), (1, '#e9ecc6')], (c.z - 98) / 26), GOLD, mat='bone', relax=8)
for i in range(5):                                                         # laced with a gold cord
    z = 103 + 4.2 * i
    w = .7 + .27 * (z - 100)
    m.draw([(-w, z), (0, z + 1.3), (w, z + 2.6)], off=.050, r=.008, taper=False); m.draw([(w, z), (0, z + 1.3), (-w, z + 2.6)], off=.056, r=.008, taper=False)
m.shell(lambda c: lo((c.up - .16) * 29, (1.02 - c.fo) * 24 + 50 * (c.up < 1), c.arm + 1.5), .022, lambda c: ramp([(0, G1), (1, G2)], c.ar), None, mat='bone', relax=4)
for k in (.40, .70):
    m.seam(lambda c, k=k: (c.up - k) * 29, lambda c: c.arm + 2, .030, GOLD, .009)
m.shell(lambda c: lo((c.fo - .34) * 24, (1.03 - c.fo) * 24, c.arm), .040, lambda c: ramp(LF, 1.1 - c.fo), GOLD, mat='bone', relax=6, lift=lambda c: .05 * smoothstep(c.fo, .6, .34))
m.shoes(G1, '#174a33', shaft=.55, trim=GOLD)
for q_, n_ in SIDES:                                                       # leaves that hang from the elbows, and three that lie on each shoulder
    o = m.P['elbow'] * [q_, 1, 1] * .55 + m.P['wrist'] * [q_, 1, 1] * .45
    fa = unit((m.P['wrist'] - m.P['elbow']) * [q_, 1, 1])
    dn = unit(np.cross(fa, A(0, 1, 0)) * q_); dn = dn if dn[2] < 0 else -dn
    for k, (x, L, W) in enumerate(((0, 1.35, .50), (.35, 1.05, .42))):
        leafto(o - fa * (.10 + x) * U + dn * .10 * U, dn - fa * (.35 + .3 * k) + A(0, .25, 0), A(q_ * .3, -.6 if k == 0 else .6, .1), L * U, W * U, 14, 0, 'fore' + n_, lobes=3, veins=k == 0)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .02, .01, .10) * U
    for a0, L, W, z in ((-.80, .92, .46, .0), (.80, .92, .46, .0), (0, 1.10, .54, .05)):
        d = unit(A(q_ * cos(a0), sin(a0), -.42))
        leafto(c + UP * z * U - d * .10 * U, d, UP, L * U, W * U, 40, 16, 'upper' + n_, lobes=3, rim=GOLD, thick=.010)

# ---- collar: silk and leaves that stand up round the neck
m.gorget((G1, G2), 1, high=140.4, point=2.2)
nk = A(0, m.P['neck'][1], 0)
zc = m.M(A(0, 0, 1.350))[2]
for i in range(9):
    a = pi - 2.05 + 4.1 * i / 8
    r = A(sin(a), -cos(a) * .9, 0)
    e = math.radians(50 - 8 * abs(i - 4) / 4)
    k = 1 - .45 * abs(i - 4) / 4
    leafto(nk + UP * (zc + .02) + r * .29 * U, r * cos(e) + UP * sin(e), r * sin(e) - UP * cos(e), 1.0 * k * U, .46 * U, -24, -20, 'chest', lobes=0, veins=False, rim=GOLD, base=.6, cols=[(0, G0), (1, G2)], under='#9fd873')

p, nn, w = m.spot(0, 123.0)
m.jewel((p + nn * .050 * U, unit(nn + A(0, 0, .15)), w), .085, '#ffc21f', rays=12, tall=1.2)

# ---------------------------------------------------------------- the head: a mask of leaves, silk hair, a hat that is one open bloom
HC = m.HC
m.eyes = lambda col, **k: _h._eyes(m, col, x=.205, z=-.058, w=.116, h=.047, slant=.50, lift=.036)
F = m.mask(('#9ad678', '#f6fbdc'), eye='#ffe27a', trim=GOLD, slant=.50, holes=1.12, lower=139.8, upper=161.5, side=1.25, keel=.075, jaw=.44)
for q_ in (1, -1):                                                         # two leaves sweep over the brows, two over the cheeks, one ridge down the nose
    for (x, z), d, L, W, b, cl in (((.7, 153.6), A(q_ * .84, .10, .54), 1.10, .34, 40, [(0, G0), (1, G2)]), ((1.0, 157.0), A(q_ * .50, .25, .85), .80, .34, 40, [(0, G1), (1, G2)])):
        s_ = F.spot(q_ * x, z)
        leafto(s_[0] + s_[1] * .050 * U, d - s_[1] * (d @ s_[1]) * .8, s_[1], L * U, W * U, b, 30, 'head', lobes=0, rim=GOLD, thick=.008, cols=cl, veins=False, base=.4)
P = np.array([F.spot(0, z)[0] + F.spot(0, z)[1] * .050 * U for z in (143.5, 146.5, 149.5, 152.5, 156)])
m.add(rod(P, np.array([.008, .020, .026, .024, .010]) * U, 8, 4).paint(GOLD).use('metal'), 'head')

# hair of seed silk, in fine strands, on three chains
back = HC[1]
for nm, x in (('hairL', .30), ('hairM', 0), ('hairR', -.30)):
    pts = [HC + A(x * 1.05, .40 + .06 * (x == 0), -.05) * U, HC + A(x * 1.25, .58, -.75) * U, HC + A(x * 1.6, .66, -1.75) * U, HC + A(x * 2.0, .90, -2.75) * U]
    m.chain(nm, pts, 'head'); m.soft.append(dict(bones=[f'{nm}{i + 1}' for i in range(3)], w=.42, amp=3.0, phase=x * 3))
    for i in range(6 if x == 0 else 5):
        k = (i - 2) / 2.0
        az = pi - x * 2.6 - k * .42
        d = A(sin(az), -cos(az), 0)
        ln = 1 - .10 * abs(k) - .07 * (i % 2)
        ph = i * 1.7 + x * 5
        Q = [HC + (d * .30 + UP * .47) * U, HC + (d * .52 + UP * .18) * U, HC + (d * .53 - UP * .35) * U]
        for t, (px, py, pz) in ((.4, pts[1] / U), (.7, pts[2] / U), (1.0, pts[3] / U)):
            t2 = t * ln
            bx = np.array([np.interp(t2, [0, .4, .7, 1], [q[j] for q in pts]) for j in range(3)])
            Q.append(bx + A(k * (.13 + .10 * t) + .11 * sin(ph + 5 * t), .05 * (i % 2) + .04 * cos(ph + 3 * t), 0) * U)
        g = lock(spline(np.array(Q), 5), d + A(0, .3, .1), .30 * U, .070 * U, SILK, 5, i + int(x * 20) + 40, .30, .42, .8, -.18)
        m._hang(g, [f'{nm}{i + 1}' for i in range(3)], pts)
for q_ in (1, -1):                                                         # two thin locks in front of the shoulders
    Q = [HC + A(q_ * x, y, z) * U for x, y, z in ((.40, -.08, .30), (.50, -.12, -.10), (.50, -.20, -.65), (.42, -.44, -1.25), (.40, -.50, -1.95))]
    m.chain('lk' + ('L' if q_ > 0 else 'R'), [Q[1], Q[2], Q[4]], 'head'); C = [f"lk{'L' if q_ > 0 else 'R'}{i}" for i in (1, 2)]
    m.soft.append(dict(bones=C, w=.45, amp=2.5, phase=q_))
    for i in range(2):
        m._hang(lock(spline(np.array(Q) + A(q_ * .05 * i, .03 * i, 0) * U, 5), A(q_ * .5, -1, .1), .20 * U, .05 * U, SILK, 4, 70 + i + q_, .30, .5, .7, -.2), C, Q[1:])

HX = unit(A(.05, .17, 1))                                                    # the hat looks up and a little back
HO = HC + A(0, .06, .42) * U
hx = A(1, 0, 0); hy = np.cross(HX, hx)
HAT = []
for j, (cnt, tilt, L, W, r0, c0) in enumerate(((21, -10, 1.40, .32, .20, Y0), (19, 9, 1.24, .29, .18, Y0), (15, 30, .94, .25, .14, Y1), (11, 54, .62, .19, .08, Y1))):
    b = m.bone(f'hat{j}', HO, HO + HX * .1, 'head'); HAT.append(b)
    for i in range(cnt):
        a = 2 * pi * (i + .5 * (j % 2)) / cnt + .1 * j
        r = hx * cos(a) + hy * sin(a)
        e = math.radians(tilt + 3 * (i % 2))
        g = petal(HO + r * r0 * U + HX * .035 * j * U, r * cos(e) + HX * sin(e), -r * sin(e) + HX * cos(e), L * U * (1 - .05 * (i % 3 == 1)), W * U, 20, bud(7, .16, .46, .66), .022 * U, .24, 7, 16, .035 * U)
        g.col[:, :3] = ramp([(0, Y0), (.42, Y1), (1, Y2)], g.t)
        g.tint('#ffcf38', (~g.top) * .8)
        m.add(g.use('bone'), b)
for i, d in enumerate(fib(40)):                                            # the florets in the middle, each a small curl
    if d[2] < .12:
        continue
    r = hx * d[0] + hy * d[1]
    o = HO + (r * .15 + HX * (.10 + .10 * d[2])) * U
    v = unit(r * .8 + HX * d[2])
    m.add(rod([o, o + v * .10 * U, o + (v * .17 + r * .05) * U], np.array([.020, .017, .010]) * U, 5, 2).paint(Y1 if i % 2 else '#ffb010').use('bone'), 'hat3')
m.add(lathe([(0, -.06), (.30, -.05), (.42, .0), (.30, .05), (0, .07)], 24, 2, 180).scale(U, U, U).aim(HO, HX, hy).paint(G1).use('bone'), 'head')
for i in range(12):                                                        # the green cup under the bloom
    a = 2 * pi * i / 12
    r = hx * cos(a) + hy * sin(a)
    g = petal(HO - HX * .03 * U + r * .30 * U, r * cos(.55) - HX * sin(.55), r * sin(.55) + HX * cos(.55), .46 * U, .20 * U, 14, bud(8, .8, .6, .4), .022 * U, -.2, 8)
    g.col[:, :3] = ramp(LF, g.t); m.add(g.use('bone'), 'head')

# ---------------------------------------------------------------- the gown: seed silk below, two rows of long toothed leaves over it
Z0, LG, FL, NB = 100.0, 4.85, .82, 8
m.skirt(Z0, LG, FL, pleats=20, col=('#dfe6b4', SK2), trim=SK2, inside='#f3f1d2', off=.05, deep=.045, nb=NB, seg=80, line=False,
        hem=lambda a: .88 + .13 * (abs(a) / pi) ** 1.5 + .030 * cos(a * 8))
m.soft[-NB:] = [dict(s_, gain=.8, amp=2.4, most=30) for s_ in m.soft[-NB:]]


def gpath(a, L, off, lift=0.0, n=40):
    """A line on the gown at the angle a, L heads long."""
    top = m.torso(np.array([a]), Z0 + .8, np.array([off * U]))[0]
    r = A(sin(a), -cos(a), 0)
    q = np.linspace(0, L / LG, n)
    out = FL * (1 - (1 - q / 1.3) ** 1.7) * 1.06 + .05 + lift * (q * LG / L) ** 2.5
    P = top + np.outer(-q * LG * U, UP) + np.outer(out * U, r)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = r - T * (T @ r)[:, None]
    return P, N / np.linalg.norm(N, axis=1, keepdims=True), r


def skw(a, k):
    f = (a / (2 * pi) * NB) % NB
    j, r = int(f) % NB, f % 1
    u, u2 = smoothstep(k, .02, .40), smoothstep(k, .40, .72)
    w = {'hips': 1 - u}
    for i, h in ((j, 1 - r), ((j + 1) % NB, r)):
        if h > .01:
            w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return w


for cnt, L, W, sh, off, li, lob, cols, rim in ((8, 4.15, .92, 0, .10, .16, 4, LF, GOLD), (8, 2.85, .84, .5, .16, .30, 3, [(0, G1), (.6, G2), (1, '#a5dc5e')], GOLD), (9, 1.40, .58, .25, .22, .40, 2, [(0, G0), (1, G1)], None)):
    for i in range(cnt):
        a = 2 * pi * (i + sh) / cnt
        ln = L * (1 + .14 * (1 - cos(a)) * .5 - .03 * (i % 2))
        P, N, r = gpath(a, ln, off, li)
        toothed(P, N, W * U, lob, .011, -.14, 10, cols, G1, rim, True, lambda t, a=a, ln=ln: skw(a, np.asarray(t) * ln / LG))
m.belt(101.2, .10, .10, G0, tilt=0, thick=.030, mat='bone')
f_ = m.torso(np.zeros(1), 101.0, np.array([.17 * U]))[0]


def bloom(o, face, R, bone, rows=((13, 12, 1.0), (11, 36, .78), (7, 60, .5))):
    """A small dandelion."""
    face = unit(face); x = unit(np.cross(face, (0.1, .2, 1))); y = np.cross(face, x)
    for cnt, tl, L in rows:
        for i in range(cnt):
            a = 2 * pi * i / cnt + tl; r = x * cos(a) + y * sin(a); e = math.radians(tl)
            g = petal(o + r * R * .08, r * cos(e) + face * sin(e), face * cos(e) - r * sin(e), R * L, R * .34, 12, bud(6, .2, .5, .6), R * .05, .1, 6)
            g.col[:, :3] = ramp([(0, Y0), (.5, Y1), (1, Y2)], g.t); m.add(g.use('bone'), bone)
    m.add(ball(R * .20, 10, 6).move(*(o + face * R * .22)).paint(Y1).use('bone'), bone)


bloom(f_, FRONT, .30 * U, 'hips')
bl = m.torso(np.array([pi]), 101.0, np.array([.17 * U]))[0]
bloom(bl, A(0, 1, .1), .34 * U, 'hips')
for q_ in (1, -1):                                                         # long ribbons of silk from the clasp behind
    P = bl + np.stack([q_ * np.linspace(.02, .55, 14) * U, np.linspace(.02, 1.05, 14) ** .8 * U, -np.linspace(.0, 4.0, 14) * U], 1)
    m.chain('rb' + ('L' if q_ > 0 else 'R'), [P[0], P[4], P[9], P[13]], 'hips'); C = [f"rb{'L' if q_ > 0 else 'R'}{i}" for i in (1, 2, 3)]
    m.soft.append(dict(bones=C, w=.34, amp=4.5, phase=q_ * 1.2, most=50))
    g = sweep(spline(P, 2), A(q_ * .3, 1, .2), .15 * U * np.linspace(.5, 1.0, 27), .004, .10, 12)
    g.col[:, :3] = ramp([(0, G2), (.5, SK1), (1, SK2)], g.t); g.tint(GOLD, smoothstep(np.abs(g.u), .84, .92))
    f = g.t * 3
    ws = {'hips': 1 - smoothstep(f, 0, .4), C[0]: smoothstep(f, 0, .4) * (1 - smoothstep(f, .6, 1.4)), C[1]: smoothstep(f, .6, 1.4) * (1 - smoothstep(f, 1.6, 2.4)), C[2]: smoothstep(f, 1.6, 2.4)}
    g.w = ('map', ws, 0); m.add(g.use('bone'))

# ---------------------------------------------------------------- wings: seed parachutes in three rows, each row on its own bone
WB = m.torso(np.array([pi]), 124.0, np.array([.07 * U]))[0]
WING = []
for q_, n_ in SIDES:
    o = WB + A(q_ * .035, .01, 0)
    root = m.bone('wing' + n_, o, o + A(q_ * .1, .05, .05), 'chest')
    leafto(o, A(q_ * .8, .25, .55), A(0, 1, 0), .24, .085, 10, 0, root, lobes=2, veins=False)
    leafto(o, A(q_ * .8, .25, -.35), A(0, 1, 0), .20, .075, 10, 0, root, lobes=2, veins=False)
    for j, (cnt, L, R, a0, a1) in enumerate(((4, .25, .115, 52, -48), (5, .44, .150, 64, -50), (6, .66, .185, 72, -46))):
        b = m.bone(f'wing{j}' + n_, o, o + A(q_ * .2, .06, .06), root); WING.append((b, q_, j))
        for i in range(cnt):
            e = math.radians(a0 + (a1 - a0) * i / (cnt - 1))
            ln = L * (1.05 - .24 * (i / (cnt - 1)) ** 1.5)
            d = unit(A(q_ * cos(e), .26 + .05 * j, sin(e)))
            R_ = R * (1.06 - .22 * i / cnt)
            for g in seedling(o + d * .05, d, ln - .05, R_, 4, .0030, .26, None, 0, 1, 1.3)[:2]:
                m.add(g, b)
            w_ = d * .42 + A(0, .85, .22)                                    # silk that catches the light by itself, a little golden at its heart
            disc = pappus(o + d * ln, w_, R_, 26, .26, ('#e3c163', '#f5e9ba', '#fffdf0'), 1, i + j, .40)
            m.add(disc.use('glow:#fff3cf'), b)
            rear = disc.copy().move(*(-unit(w_) * .002)); rear.f = [q[::-1] for q in rear.f]      # and its other face, for those who stand before her
            m.add(rear, b)
            m.add(pappus(o + d * (ln + .010), w_, R_ * .66, 20, .42, ('#d9ae45', '#f0dc9c', '#fff6d6'), 1, .4 * i, .34).use('glow:#fff3cf'), b)

# ---------------------------------------------------------------- the sceptre: a stem with a whole clock
g_, a_r, p_ = m.grip[-1]
sr = np.cross(a_r, p_)
S_ = lambda x, y, z: g_ + sr * x + p_ * y + a_r * z
CLK, RC = .80, .205                                                        # the clock's middle above the fist, its radius
m.bone('staff', S_(0, 0, .2), S_(0, 0, .6), 'hand.R')
z = np.linspace(-.72, CLK, 12)
wob = lambda q: S_(.010 * sin(q * 5), .008 * sin(q * 4 + 1), q)
g = tube(np.array([wob(q) for q in z]), np.linspace(.012, .0165, 12), 12, 3, sharp=180)
g.col[:, :3] = ramp([(0, '#a86a2a'), (.25, G1), (1, G2)], ((g.v - S_(0, 0, -.72)) @ a_r) / 1.5)
m.add(g.use('bone'), 'staff')
h = np.linspace(0, 1, 60)
P = np.array([wob(-.60 + 1.2 * q) for q in h]); an = h * 2 * pi * 4
N = np.outer(cos(an), sr) + np.outer(sin(an), p_)
m.add(cord(P + N * .0160, N, .0042, 1, False, None, GOLD, 5), 'staff')
m.add(lathe([(0, -.10), (.008, -.08), (.018, -.03), (.014, .01), (0, .02)], 14, 3, 180).aim(wob(-.72), a_r, p_).paint(GOLD).use('metal'), 'staff')
CO = wob(CLK)
for i in range(7):                                                         # sepals turned back under the clock
    a = 2 * pi * i / 7; r = sr * cos(a) + p_ * sin(a)
    g = petal(CO - a_r * .030 + r * .012, r * .9 - a_r * .45, a_r + r * .4, .095, .030, 40, bud(8, .8, .6, .4), .005, -.2, 8)
    g.col[:, :3] = ramp(LF, g.t); m.add(g.use('bone'), 'staff')
for x, s_ in ((.42, 1), (.30, -1)):
    leafto(wob(x), unit(sr * s_ + a_r * .7), a_r, .24, .080, 30, 0, 'staff', lobes=0, base=.3)
m.add(ball(.040, 16, 10).move(*CO).paint('#c9a04a').use('bone'), 'staff')
CLOCK = [m.bone(f'clock{i}', CO, CO + a_r * .1, 'staff') for i in range(4)]
ds = fib(52, .3)
for i, d in enumerate(ds):
    d = sr * d[0] + p_ * d[1] + a_r * d[2]
    if d @ a_r < -.93:
        continue
    for g in seedling(CO + d * .036, d, RC * .66 - .036, .074, 20, .0022, .42, d, i * .7, 1, .7):
        m.add(g, CLOCK[i % 4])
GLOW = m.bone('glow', CO, CO + a_r * .05, 'staff')
m.add(ball(.050, 14, 8).move(*CO).paint('#ffe27a').use('glow:#ffd84a'), GLOW)

# ---- a single seed hangs over her open left hand
gl, al, pl = m.grip[1]
SD = gl + pl * .17
m.bone('wish', SD, SD + UP * .05, 'hand.L')
WISH = pl
for g in seedling(SD - pl * .06, pl, .10, .075, 22, .0028, .35, pl, 0):
    m.add(g, 'wish')


# ---------------------------------------------------------------- moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def shift(p, dx=0.0, dy=0.0, dz=AIR):
    """The whole figure moves, hands and feet too: she floats."""
    q = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p.items()}
    h_ = q['hips']; h_ = dict(h_) if isinstance(h_, dict) else dict(rot=h_)
    h_['loc'] = tuple(np.array(h_.get('loc', (0, 0, 0)), float) + [dx, dy, dz]); q['hips'] = h_
    q['_ik'] = {k: (tuple(np.array(a) + [dx, dy, dz]), b) for k, (a, b) in p['_ik'].items()}
    return q


def drift(turn=0, lean=0, legs=0.0, head=0):
    """Hanging in the air: the body in a soft S, the legs together, the toes down, one knee a little drawn up."""
    p = m.stand(-1, turn, .5, head, .5)
    p['hips'] = dict(rot=(lean + 3, 4, turn), loc=(-.04 * U, 0, 0))
    an = m.P['ankle'][2]
    m.place(p, 'leg.R', (-.045, .05 + .35 * legs, an + .03 + .05 * legs), (-.1, -1, 0), quat((46 + 16 * legs, 0, 4)))
    m.place(p, 'leg.L', (.050, .13 + .45 * legs, an + .09 + .12 * legs), (.2, -1, 0), quat((58 + 16 * legs, 0, -4)))
    return p


def sceptre(p, clock, along, palm=(.7, -.7, 0), pole=(-.9, .6, -.6)):
    """The sceptre is placed by where its clock is."""
    al = unit(along)
    m.hold(p, -1, np.asarray(clock, float) - al * CLK, al, palm, pole)
    return p


def left(p, at, palm, along=(0, -1, 0), pole=(.9, .6, -.5)):
    m.hold(p, 1, at, along, palm, pole)
    return p


def ready(t=0.0):
    p = drift(-6, 0, .15 * t, 8)
    sceptre(p, A(-.60, -.40, 1.95 + .02 * t), (-.09, -.03, 1))
    left(p, A(.43, -.34 - .02 * t, 1.13 + .05 * t), (.05, -.12, 1), (.75, -.3, 0))
    p['chest'] = (p['chest'][0] - 2.5 * t, p['chest'][1], p['chest'][2]); p['head'] = (p['head'][0] - 1 + 2 * t, p['head'][1] - 3, p['head'][2] + 5 * t)
    return shift(p, dz=AIR + .055 * t)


READY = ready()
m.stance(READY)


def wings(a, f, L, open_=0.0, cycles=2, flap=7.0, size=None):
    """The three rows beat one after the other; open_ > 0 throws them back, < 0 folds them forward."""
    for b, q_, j in WING:
        an = open_ * (14 + 7 * j) + flap * (.6 + .3 * j) * sin(2 * pi * cycles * f / L - .7 * j)
        k = 1 if size is None else size(j)
        a._set(b, Quaternion((0, 0, 1), math.radians(q_ * an)) @ Quaternion((0, 1, 0), math.radians(-q_ * open_ * 5 * j)), None, None if size is None else k)


IDLE = 96
KI = m.blink({}, 30, 80)
KI.setdefault(0, {})['wish'] = dict(loc=(0, 0, 0)); KI.setdefault(48, {})['wish'] = dict(loc=(0, 0, .05), rot=(0, 0, 60)); KI.setdefault(IDLE, {})['wish'] = dict(loc=(0, 0, 0))
m.play('idle', IDLE, {0: READY, 48: ready(1)}, KI, lambda a, f: wings(a, f, IDLE), loop=True, step=3)


# ---------------------------------------------------------------- effects: every part of them is of see-through stuff, so that it hides
O0 = A(0, 0, 1.4)


def fxb(n, p=O0, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def lit(g, al=.95):
    g.col[:, 3] = al
    return g.use('fx')


NS = 8
for k in range(NS):                                                        # a hundred seeds, in eight flights
    b, out = fxb(f'fx_sw{k}'), []
    for i, d in enumerate(fib(13, k)):
        o = O0 + d * A(.30, .34, .26) * rnd.uniform(.45, 1.15)
        u = unit(d * .5 + A(0, .9, .45) + rnd.normal(0, .22, 3))
        out.append(pappus(o, u, .082, 10, .42, ('#ffe07a', '#fff6cf', '#ffffff'), 1, i, .30))
        sd = unit(np.cross(u, (.3, .1, .9)))
        out.append(Geo(np.array([o - sd * .003, o + sd * .003, o - u * .10]), [(0, 1, 2)], np.array([[*rgb('#ffe9a0'), 1]] * 3), mat='cloth', sharp=180))
    m.add(lit(many(out), .96), b)
END = A(0, -6.2, 1.50)
fxb('fx_gold')                                                             # they burst into one golden bloom
out = []
for cnt, tl, L, W in ((20, 6, 1.20, .25), (16, 30, .98, .23), (11, 56, .64, .19)):
    for i in range(cnt):
        a = 2 * pi * i / cnt + tl; e = math.radians(tl)
        r_ = A(cos(a), 0, sin(a)); ax = A(0, 1, 0)
        g = petal(O0 + r_ * .08, r_ * cos(e) + ax * sin(e), ax * cos(e) - r_ * sin(e), L, W, 14, bud(6, .2, .46, .66), .016, .2, 6)
        g.col[:, :3] = ramp([(0, '#ff9f12'), (.5, '#ffd02e'), (1, '#fff7b0')], g.t); out.append(g)
m.add(lit(many(out), .97), 'fx_gold')
fxb('fx_star'); m.add(star(1.75, 10, .12, '#ffffff', '#ffe27a').aim(O0, (0, 1, .4), UP), 'fx_star')
for k in range(2):
    m.add(disc_ring(1.15, .16, 56, '#fffbe0', '#ffc83a', 1, 0).aim(O0, (0, 1, .35), UP), fxb(f'fx_ring{k}'))
for k in range(3):                                                         # her breath: three ribbons of wind, one metre long
    q = np.linspace(0, 1, 30); an = 2 * pi * 1.1 * q + 2.1 * k
    P = O0 + np.outer(q, FRONT) + (.05 + .15 * q)[:, None] * np.stack([cos(an), 0 * an, sin(an)], 1)
    g = tube(P, .020 * sin(pi * np.clip(q * .94 + .03, 0, 1)) ** .7 + .001, 6, 1, sharp=180)
    m.add(lit(g.paint(('#ffffff', '#e8f7b8', '#ffeeb0')[k]), .75), fxb(f'fx_wind{k}', O0, FRONT, 1.0))
GC, GR = A(0, .02, 1.42), 1.36
fxb('fx_globe', GC)                                                        # the great clock that stands round her
out = []
for i, d in enumerate(fib(46, .5)):
    out.append(pappus(GC + d * GR * .90, d, .37, 18, .20, ('#ffe9a0', '#fffbe2', '#ffffff'), 1, i * .9, .34))
    a = unit(np.cross(d, (.2, .3, .9)))
    out.append(Geo(np.array([GC + d * GR * .90 - a * .006, GC + d * GR * .90 + a * .006, GC + d * GR * .62]), [(0, 1, 2)], np.array([[*rgb('#e9d98a'), 1]] * 3), mat='cloth', sharp=180))
g = many(out)
m.add(lit(g, .62), 'fx_globe')
for k in range(2):
    m.add(disc_ring(1.0, .07, 64, '#ffffff', '#ffe27a', .85, 0, .02), fxb(f'fx_sign{k}', (0, 0, 0)))


# ---------------------------------------------------------------- the clips
def fly(a, k, pos, turn, sc):
    a.put(f'fx_sw{k}', Vector(tuple(pos)), quat(turn), sc)


ATT, HIT = 72, 41
INH = drift(-10, -9, .4, 4)
sceptre(INH, A(-.10, -.66, 1.62), (.60, -.30, .74), (.6, -.6, .2)); left(INH, A(.50, -.30, 1.42), (-.5, -.8, .1), (.2, .1, 1))
INH['chest'] = (-9, 0, 2); INH['head'] = (-9, 0, 4); INH = shift(INH, dy=.10, dz=AIR + .08)
BLOW = drift(6, 14, .9, 0)
sceptre(BLOW, A(-.06, -.80, 1.50), (.60, -.36, .72), (.6, -.6, .2)); left(BLOW, A(.30, -.64, 1.44), (-.8, -.5, .1), (.1, -.3, 1))
BLOW['chest'] = (9, 0, -4); BLOW['neck'] = (6, 0, 0); BLOW['head'] = (4, 0, -2); BLOW = shift(BLOW, dy=-.16, dz=AIR + .04)
SEND = drift(12, 6, .6, 0)
sceptre(SEND, A(-.60, -.62, 1.70), (-.30, -.34, .9)); left(SEND, A(.26, -.86, 1.46), (0, -.75, .6), (.3, .4, 1), (.9, .3, -.5))
SEND = shift(SEND, dy=-.12, dz=AIR + .05)
MOUTH = A(-.05, -.95, 1.86)


def live_att(a, f):
    wings(a, f, ATT, curve(f, {0: 0, 12: 1.3, 20: -1.0, 30: -.4, 48: .2, ATT: 0}), 3)
    for i, b in enumerate(CLOCK):                                          # the clock empties, and grows again
        a._set(b, sc=max(curve(f, {0: 1, 18 + i: 1, 21 + i: .05, 50 + 2 * i: .05, 62 + 2 * i: 1.05, ATT: 1}), .02))
    a._set('glow', sc=curve(f, {0: 1, 12: 1.7, 22: 2.1, 30: 1, ATT: 1}))
    for k in range(NS):
        f0, f1 = 18 + .8 * k, 31 + .5 * k
        if f < f0 or f > HIT + 1:
            continue
        th0 = 2 * pi * k / NS
        t = min((f - f0) / (f1 - f0), 1)
        th = th0 + .30 * max(f - f0, 0) * smoothstep(f, f0, f1 + 3)
        R = 1.45 * curve(f, {0: 1, 33: 1, HIT - 3: .92, HIT + 1: .10})
        ring_ = END + A(R * cos(th), R * .85 * sin(th), .25 * sin(2 * th + k) + .45 * (k % 3 - 1) * R / 1.45)
        way = MOUTH + (ring_ - MOUTH) * smoothstep(t) + A(sin(th0 + 5 * t) * .5, 0, cos(th0 + 4 * t) * .45) * sin(pi * t)
        fly(a, k, way, (0, 0, math.degrees(th) * .6), curve(f, {0: .1, f0: .15, f0 + 5: .95, f1: 1.15, HIT - 1: 1.0, HIT + 1: .3}))


K = m.blink({}, 58)
MW = tuple(MOUTH - O0)
for k in range(3):
    show(K, f'fx_wind{k}', (17 + k, (.5, .1, .5), MW, (0, 0, 0)), (24 + k, (1.2, 2.6, 1.2), MW, (0, 120, 0)), (30 + k, (1.8, 3.6, 1.8), tuple(np.array(MW) + A(0, -.9, -.1)), (0, 220, 0)), (35 + k, (.05, .3, .05), tuple(np.array(MW) + A(0, -2.2, -.2)), (0, 270, 0)))
E_ = tuple(END - O0)
show(K, 'fx_gold', (HIT - 1, .05, E_, (0, 0, 0)), (HIT + 4, 1.15, E_, (0, 18, 0)), (HIT + 13, 1.02, E_, (0, 30, 0)), (HIT + 21, 0, E_, (0, 70, 0)))
show(K, 'fx_star', (HIT - 1, .3, E_), (HIT + 2, 1.15, E_), (HIT + 8, 0, E_))
show(K, 'fx_ring0', (HIT, .3, E_), (HIT + 6, 1.35, E_), (HIT + 11, 1.7, E_), (HIT + 13, 0, E_)); show(K, 'fx_ring1', (HIT + 4, .3, E_), (HIT + 11, 1.6, E_), (HIT + 16, 1.65, E_), (HIT + 18, 0, E_))
m.play('attack', ATT, {13: INH, 20: BLOW, 28: BLOW, 38: SEND, 50: SEND}, K, live_att, hit=HIT)

# ---- defend: the clock leaves the sceptre and grows round her as a globe
DEF, GA, GB = 68, 15, 47


def ward(k=0.0):
    p = drift(4, 4 + 5 * k, .8 + .5 * k, 0)
    sceptre(p, A(-.06, -.44, 1.98 - .03 * k), (.05, -.06, 1), (.5, -.9, 0)); left(p, A(.10, -.46, 1.36), (-.6, .7, 0), (0, 0, 1), (.9, .2, -.6))
    p['head'] = (5 + 4 * k, 0, 0)
    return shift(p, dy=.04 + .08 * k, dz=AIR + .03)


def live_def(a, f):
    wings(a, f, DEF, curve(f, {0: 0, GA: -2.0, GB: -2.0, GB + 14: .3, DEF: 0}), 2)
    for i, b in enumerate(CLOCK):
        a._set(b, sc=max(curve(f, {0: 1, 4 + i: 1, 10 + i: .05, GB + 6 + i: .05, GB + 16 + i: 1, DEF: 1}), .02))
    a._set('glow', sc=curve(f, {0: 1, GA: 2.0, 27: 1.6, 30: 2.6, 38: 1.7, GB: 1.6, DEF: 1}))
    s_ = curve(f, {0: 0, 5: .02, GA: 1.05, GA + 4: 1, 27: .98, 30: .90, 36: 1.03, 41: 1, GB: 1, GB + 11: .03, GB + 12: 0, DEF: 0})
    if s_ > .01:
        w = min(s_, 1)
        c0 = np.array(a.at('staff', CO))
        c1 = GC + A(0, .10 * curve(f, {0: 0, 27: 0, 30: 1, 38: 0, DEF: 0}), AIR * .15)
        a.put('fx_globe', Vector(tuple(c0 * (1 - w) + c1 * w)), quat((0, 0, 2.2 * f)), s_)
    for k in range(5):                                                     # seeds that the blow tears off drift away and up
        t = (f - 29 - .6 * k) / 24
        if 0 < t < 1:
            an = -pi / 2 + (k - 2) * .55
            fly(a, k, GC + A(cos(an) * (1.25 + 1.1 * t), sin(an) * (1.25 + 1.3 * t), .1 * k - .2 + .9 * t * t), (0, 0, 90 * t), .75 * sin(pi * t) ** .6)


K = m.blink({}, 29, 60, shut=.35)
show(K, 'fx_sign0', (6, .3), (GA + 1, 1.25), (24, 1.45), (26, 0)); show(K, 'fx_sign1', (28, .5), (38, 1.7), (42, 0))
FR = tuple(A(0, -1.38, 1.45) - O0)
show(K, 'fx_ring0', (28, .2, FR), (33, .75, FR), (39, 1.05, FR), (41, 0, FR))
m.play('defend', DEF, {GA - 2: ward(), 26: ward(), 30: ward(1), 38: ward(), GB: ward()}, K, live_def, guard=(GA, GB))

# ---- summon: a clock drifts down with her curled in it; the seeds leave, she uncurls, the hat opens, the wings come row by row
SUM = 64


def curled(k=1.0, dz=.30):
    p = m.stand(-1, 0, .5, 0, .5)
    p['hips'] = dict(rot=(16 * k, 0, 8), loc=(0, .10 * k, -.10 * k)); p['spine'] = (12 * k, 0, 0); p['chest'] = (12 * k, 0, 0); p['neck'] = (14 * k, 0, 0); p['head'] = (18 * k, 0, 0)
    m.place(p, 'leg.L', (.07, .08 - .06 * k, .10 + .50 * k), (.1, -1, .4), quat((40, 0, -4))); m.place(p, 'leg.R', (-.07, .12 - .06 * k, .06 + .44 * k), (-.1, -1, .4), quat((46, 0, 4)))
    m.place(p, 'arm.L', (.02, -.36, 1.00), (.9, .1, -.5), quat((20, 40, 60))); m.place(p, 'arm.R', (-.02, -.33, 1.06), (-.9, .1, -.5), quat((20, -40, -60)))
    return shift(p, dz=dz)


OPEN = drift(-4, -8, .5, 0)
sceptre(OPEN, A(-.62, -.34, 2.10), (-.24, -.10, 1)); left(OPEN, A(.62, -.28, 1.40), (.2, -.5, .8), (.4, -.4, .4))
OPEN['head'] = (-10, 0, 0); OPEN['chest'] = (-8, 0, 0); OPEN = shift(OPEN, dz=AIR + .12)


def live_sum(a, f):
    wings(a, f, SUM, curve(f, {0: -1.5, 24: -1, 42: .9, SUM: 0}), 2, size=lambda j: max(curve(f, {0: .03, 20 + 5 * j: .03, 32 + 5 * j: 1.10, 40 + 5 * j: 1, SUM: 1}), .03))
    a._set('staff', sc=curve(f, {0: .05, 22: .05, 36: 1.05, 42: 1, SUM: 1}))
    for j, b in enumerate(HAT):                                            # closed, the hat is a bud
        w = curve(f, {0: 0, 17 + 3 * j: 0, 30 + 3 * j: 1.08, 38 + 3 * j: 1, SUM: 1})
        a._set(b, sc=(.34 + .66 * w, 1.0 + .5 * (1 - min(w, 1)), .34 + .66 * w))
    a._set('wish', sc=max(curve(f, {0: 0, 44: 0, 54: 1.1, SUM: 1}), .01))
    s_ = curve(f, {0: .86, 8: .90, 15: .84, 19: 1.0, 25: .02, 26: 0, SUM: 0})
    if s_ > .01:
        a.put('fx_globe', Vector(tuple(GC + UP * (.34 - .012 * f))), quat((0, 0, 2.5 * f)), s_)
    for k in range(NS):
        t = (f - 16 - .4 * (k % 4)) / 24
        if 0 < t < 1:
            an = 2 * pi * k / NS + 1.1 * t
            R = .75 + 1.25 * smoothstep(t)
            fly(a, k, GC + A(R * cos(an), R * sin(an), .35 * (k % 3 - 1) + .75 * t), (0, 0, 120 * t), 1.05 * sin(pi * min(t * 1.1, 1)) ** .55)


K = {}
for f_, v in ((1, .06), (22, .06), (30, 1.3), (42, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_sign0', (15, .4), (28, 1.6), (33, 0)); show(K, 'fx_sign1', (21, .4), (32, 1.25), (35, 0))
m.play('summon', SUM, {0: curled(1, .42), 14: curled(1, .32), 24: curled(.55, .30), 38: OPEN, 45: OPEN, SUM: READY}, K, live_sum)


def cost():
    n = {}
    for g in m.parts:
        w = g.w[1]
        k = (max(w, key=lambda b: float(np.sum(w[b]))) if isinstance(w, dict) else w[0]).split('.')[0].rstrip('0123456789_b') + ' ' + g.mat.split(':')[0]
        n[k] = n.get(k, 0) + sum(len(q) - 2 for q in g.f)
    print(sorted(n.items(), key=lambda q: -q[1])[:34])


if __name__ == '__main__':
    m._dress(); [f._dress() for f in m._forms]
    for p in m.parts:                                                      # the tailor's meshes are finer than smooth forms need
        n_ = sum(len(q) - 2 for q in p.f)
        if n_ > 700 and p.w[0] in ('map', 'skin') and p.mat in ('bone', 'skin', 'metal'):
            thin(p, max(.40, 700 / n_) if p.mat != 'metal' else .5)
    cost()
    yw, pt_, zm, sx, sy = (float(x) for x in next((q[7:] for q in sys.argv if q.startswith('--card=')), '14,1,1.04,.0,-.01').split(','))
    ck, cf = next((q[7:] for q in sys.argv if q.startswith('--shot=')), 'summon@36').split('@')
    m.finish(card=dict(clip=ck, frame=int(cf), yaw=yw, pitch=pt_, zoom=zm, shift=(sx, sy)), ao_tint='#3d5a30', ao=0 if '--draft' in sys.argv else .4, soft=1)
