"""Galaxira, Scroll-Shooter Pilot: the ace of a war that scrolled past. A slim suit under layered cyan plates, a flight jacket with a shearling collar and
short coat tails, a helmet with a broad gold visor and swept fins, four wing blades and two round engines on her back, a cannon on each arm, three drones.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('galaxira', 'Galaxira, Scroll-Shooter Pilot', H=1.95, build='f', deck='Arcade', role='small', attribute='WIND', type='Machine Pilot', level=4,
          atk=1700, defense=1300, accent='#35d0f2', range='ranged',
          lore='The war she was built for scrolled past long ago, and no one told her that it was won. '
               'She still flies the last level every night, and nothing behind her has ever remained standing.')
m.budget = 120000
_ring = ring
ring = lambda R, r, seg=32, sides=6: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(R, r, max(16, int(seg * .8)), 5 if r < .022 * m.U else sides))
U = m.U
_petal = petal


def petal(o, d, nrm, L, W, bend=0.0, shape=None, thick=.012, cup=.25, sides=18, *a, **k):
    return _petal(o, d, nrm, L, W, bend, shape, thick, cup, max(10, int(sides * .72)), *a, **k)


C0, C1, C2, C3 = '#0a5c86', '#17a4d3', '#3fd2f5', '#c2f5ff'              # cyan, dark to light
INK, NAVY, SLATE = '#121c3a', '#1f3264', '#456299'
WHITE, SIL, CHR = '#f5faff', '#cddde9', '#e4eef5'
GO0, GO1, GO2 = '#b06a12', '#ffbe38', '#ffe9a6'
MAG, YEL = '#ff2f7e', '#ffe06a'
FUR = ('#b9c6d2', '#eef4f8', '#ffffff')
GC, GY, GM, GW = 'glow:#7fe9ff', 'glow:' + YEL, 'glow:' + MAG, 'glow:#ffffff'
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)


def turned(pf, col, mat='bone', seg=28, res=2):
    """A round part turned about Z from [(radius, height)], in heads."""
    g = lathe(pf, max(14, int(seg * .68)), res, 180).scale(U).use(mat)
    return g.paint(col) if isinstance(col, str) else g.grad(col[0], col[1], 'z')


def band(pf, col, seg=28, mat='bone'):
    """An open strip about Z, in heads: hard colour borders without a painted edge."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False); n = len(pf)
    v = np.vstack([np.stack([max(r, 1e-4) * cos(a), max(r, 1e-4) * sin(a), np.full(seg, z)], 1) for r, z in pf])
    return Geo(v * U, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)], mat=mat, sharp=180).paint(col)


def lamp(p, n, r, c, mt, bone, up=UP, trim=GO1):
    n = unit(n); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)) if abs(unit(up) @ n) < .98 else None
    if trim:
        m.add(ring(r * 1.14, r * .24, 18, 6).aim(p, n).paint(trim).use('metal' if trim != WHITE else 'bone'), bone)
    t = np.linspace(0, pi / 2, 5)
    return m.add(lathe([(0, -.1 * r)] + [(r * cos(x), r * .55 * sin(x)) for x in t[:-1]] + [(0, r * .55)], 16, 1, 180).aim(p, n).paint(c).use(mt), bone)


def bolt_(p, n, r, bone, col=GO1):
    """A small round rivet."""
    m.add(ball((r * U, r * U, r * .55 * U), 7, 4).aim(p, n).paint(col).use('metal'), bone)


def tape(P, N, w, col, bone=None, mat='bone', t=.008, W=None):
    """A flat inlaid strip along P."""
    g = sweep(np.asarray(P, float), N, np.asarray(w) * U, t * U, 0, 6, 0, True, .6).paint(col).use(mat)
    if W is not None:
        g.w = ('map', W(g), 0); return m.add(g)
    return m.add(g, bone)


m.hands(left=150, right=150)
m.suit(SLATE, lines=False)

# ---------------------------------------------------------------- helmet: a long smooth dome, a gold visor from ear to ear, a breathing mask, five fins
SH = dict(keel=.045, muzzle=.030, wide=.98, brow=.015, top=.55, jaw=.30)
shape = _helm_shape(m, **SH)
F = Form(m, shape, 128, 72)
lowg = lambda c: 146.4 + .30 * c.ax - .012 * c.ax ** 2
upg = lambda c: 156.4 - .05 * c.ax
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.42) * 9), c.z - 140.8 - 1.5 * cos(c.az * 2)), .042, lambda c: ramp([(0, C0), (.45, C1), (1, C2)], (c.z - 143) / 20), GO1, mat='bone', trim_r=.010)
F.shell(lambda c: lo(c.z - lowg(c) + .4, upg(c) + .5 - c.z, (1.46 - c.aa) * 9), .030, lambda c: ramp([(0, GO0), (.35, GO1), (.62, GO2), (1, '#e08f1e')], (c.z - 146) / 11), None, mat='metal', relax=6)
F.shell(lambda c: lo(c.z - upg(c) + .3, upg(c) + 1.9 - .09 * c.ax - c.z, (1.38 - c.aa) * 9), .074, (SIL, WHITE), None, mat='bone', relax=3)           # the brow band
F.shell(lambda c: lo(lowg(c) - c.z, (1.30 - c.aa) * 9 - .25 * np.maximum(147 - c.z, 0), c.z - 139.6 + .24 * c.ax), .056, lambda c: ramp([(0, SIL), (1, WHITE)], (c.z - 139) / 8), C1, mat='bone', trim_r=.011, trim_mat='bone', relax=4)
F.shell(lambda c: lo(1.7 - c.ax, c.z - 158.4, 170 - c.z), .062, WHITE, None, mat='bone', relax=2); F.shell(lambda c: lo(c.ax - 2.4, 3.3 - c.ax, c.z - 158.6, 170 - c.z), .052, GO1, None, mat='metal', relax=2)     # racing stripes
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 14)], True)
m.add(g.paint(INK).use('cloth').surface('smooth', 0, 0), 'head')


def on_form(xs, zs, off):
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


for q, n in SIDES:                                                       # eyes: two long cuts of white light behind the gold
    c = m.on_face(q * .20, -.08)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    x = np.linspace(1.3, 8.0, 14); k = (x - 1.3) / 6.7
    hw = .030 * np.minimum(1, k * 1.3 + .22) * np.minimum(1, (1 - k) * 5.0 + .12)                  # broad at the outside, level below, cut off hard at the end
    for grow, col, mt, o in ((.022, INK, 'bone', .036), (0, '#ffffff', GW, .046)):
        P, N = on_form(q * x, 149.9 + 3.5 * k + hw * 9, o)
        m.add(sweep(P, N, U * (hw + grow), .008 * U, 0, 10, 0, True, .7).paint(col).use(mt), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')
sn = m.HC + V(0, -.462, -.375); sd = unit(A(0, -1, -.42))                 # the mask: a round valve and two hoses
m.add(turned([(0, -.06), (.105, -.06), (.118, .0), (.106, .035), (.082, .043), (.074, .027), (0, .027)], (SIL, WHITE), seg=26).aim(sn, sd, UP), 'head')
m.add(ring(.092 * U, .011 * U, 24, 6).aim(sn + sd * .041 * U, sd).paint(GO1).use('metal'), 'head')
for i in (-1, 0, 1):
    m.add(tube(np.array([sn + sd * .040 * U + V(x, 0, i * .032) for x in (-.044, .044)]), .008 * U, 6, 1, sharp=180).paint(C1).use('bone'), 'head')
for q, n in SIDES:
    P = np.array([sn + V(q * .08, .02, -.04), sn + V(q * .24, .02, -.20), sn + V(q * .30, .12, -.42), sn + V(q * .24, .24, -.62)])
    P = spline(P, 8); k = np.linspace(0, 1, 61); P = np.stack([np.interp(k * (len(P) - 1), range(len(P)), P[:, i]) for i in range(3)], 1)
    g = tube(P, U * (.036 + .006 * cos(k * 2 * pi * 10)), 8, 1, cap='flat', sharp=180).paint(NAVY).use('skin')
    kv = np.concatenate([np.repeat(k, 8), [0, 1]]); g.w = ('map', {'head': 1 - smoothstep(kv, .1, .9), 'chest': smoothstep(kv, .1, .9)}, 0); m.add(g)
    # the ear: a stepped disc in gold and white, and the fins that leave it
    o, e = m.HC + V(q * .395, .04, -.05), unit(A(q, .03, .04))
    for pf, col, mt in (([(0, -.04), (.235, -.04), (.250, .01), (.225, .05), (0, .055)], (C0, C1), 'bone'), ([(.0, .05), (.165, .05), (.175, .075), (.155, .100), (0, .100)], WHITE, 'bone')):
        m.add(turned(pf, col, mt).aim(o, e, UP), 'head')
    m.add(ring(.200 * U, .015 * U, 28, 6).aim(o + e * .056 * U, e).paint(GO1).use('metal'), 'head')
    lamp(o + e * .100 * U, e, .070 * U, C3, GC, 'head')
    for j in range(6):
        a = 2 * pi * j / 6; bolt_(o + e * .102 * U + (UP * cos(a) + unit(np.cross(e, UP)) * sin(a)) * .125 * U, e, .013, 'head')
    for up1, L, wd, dz, cols in ((.26, 1.55, .28, .06, (C0, C1, C2)), (.02, 1.15, .23, -.04, (SIL, WHITE, WHITE)), (-.20, .78, .18, -.12, (C0, C1, C2))):
        d = unit(A(q * .20, 1, up1))
        g = petal(o + V(q * .03, .06, dz), d, unit(A(q, -.10, .06)), L * U, wd * U, 8, bud(16, .55, .70, .30), .050 * U, -.14, 16, -16, .012 * U)
        m.add(tone(g, [(0, cols[0]), (.4, cols[1]), (1, cols[2])], None, GO1 if cols[1] == C1 else C1, .09).use('bone'), 'head')
phi = np.linspace(1.05, 2.15, 9)                                         # the keel over the crown, a gold ridge on it
d = np.stack([0 * phi, -cos(phi), sin(phi)], 1); on = shape(np.arctan2(d[:, 0], -d[:, 1]), np.arcsin(np.clip(d[:, 2], -1, 1)))
n_ = (on - m.HC) / np.linalg.norm(on - m.HC, axis=1, keepdims=True); e = on[-1]; T = unit(on[-1] - on[-2])
P = np.vstack([on + n_ * .05 * U, [e + n_[-1] * .05 * U + T * .17 * U * j + V(0, .055, .0) * j ** 1.6 for j in (1, 2, 3)]]); N = np.vstack([n_, np.tile(unit(n_[-1] + A(0, 0, .3)), (3, 1))])
P, N = spline(P, 3), spline(N, 3); k = np.linspace(0, 1, len(P)); h = U * .115 * sin(pi * np.clip(k * .82 + .05, 0, 1)) ** .8 * np.maximum(1 - k ** 6, .1)
m.add(sweep(P + N * h[:, None] * .4, N, U * .060 * np.maximum(1 - k ** 5, .25), h, 0, 14, 0, True, .8).grad(C1, C2).use('bone'), 'head')
tape(P[2:-2] + N[2:-2] * (h[2:-2] * 1.40)[:, None], N[2:-2], .020, GO1, 'head', 'metal', .016)

# ---------------------------------------------------------------- the shearling collar: a standing collar of leather, its fleece in locks of fine strands
nk = m.P['neck']
a = np.linspace(-pi * .80, pi * .80, 49) + pi
R = []
for r0, z0 in ((.50, -.42), (.55, -.12), (.63, .14), (.70, .34), (.72, .38), (.69, .34), (.60, .12), (.50, -.12), (.44, -.36)):
    up1 = .55 + .45 * np.maximum(-cos(a), 0) ** .7
    R.append(np.stack([nk[0] + r0 * 1.08 * sin(a) * U, nk[1] + .05 * U - r0 * .92 * cos(a) * U, nk[2] + (z0 * (up1 if z0 > 0 else 1) - (.14 * np.maximum(cos(a), 0) if z0 < 0 else 0)) * U], 1))
G = np.array(R); k_, n__ = G.shape[:2]
f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n__ - 1) for j in range(k_)] + [tuple(range(k_))[::-1], tuple((n__ - 1) * k_ + j for j in range(k_))]
g = Geo(G.transpose(1, 0, 2).reshape(-1, 3), f, mat='cloth', sharp=180); kk = np.tile(np.arange(k_), n__)
g.col[:, :3] = ramp([(0, C0), (1, C1)], np.clip(kk / 3.5, 0, 1)); g.tint(FUR[1], (kk >= 4) * 1.0)
if (g.normals()[kk == 1] * (g.v[kk == 1] - nk)).sum() < 0:
    g.f = [x[::-1] for x in g.f]
m.add(g, 'chest')
rn = np.random.default_rng(3)
fur_ring = lambda b, r, z: A(nk[0] + r * 1.08 * sin(b) * U, nk[1] + .05 * U - r * .92 * cos(b) * U, nk[2] + z * U)
for row, (cnt, r0, z0, r1, z1, W_) in enumerate(((29, .56, .30, .93, -.02, .185), (26, .58, .38, .90, .22, .175), (23, .62, .40, .74, .60, .160))):       # hanging outside, lying over the edge, standing up
    for i in range(cnt):
        b = pi + (i + .5 * (row % 2) - (cnt - 1) / 2) / cnt * 2 * pi * .84 + rn.uniform(-.03, .03)
        h_ = .55 + .45 * max(-cos(b), 0) ** .7
        j1, j2 = rn.uniform(-.13, .13), rn.uniform(-.06, .06)
        P = spline(np.array([fur_ring(b, r0, z0 * h_), fur_ring(b + j1 * .3, (r0 + r1) / 2 + .07, (z0 + .10) * h_ + (z1 - z0) * .2), fur_ring(b + j1, r1, z1 * (h_ if row else 1) - .12 * (row == 0) + j2)]), 8)
        P = P[[0, 4, 8, 12, 14, 16]]
        m.add(lock(P, unit(A(sin(b), -cos(b), .5)), W_ * U, .055 * U, FUR, 3, 50 * row + i, .45, .40, .75, -.15), 'chest')

# ---------------------------------------------------------------- the jacket: fitted, quilted at the waist, a white yoke, straps and a round buckle
bust = lambda c: 134.0 - c.z - .14 * np.maximum(c.ax - 9, 0) ** 1.3
vee = lambda c: np.maximum(9 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 96, 116.5 - c.z, c.trunk + 1), .024, lambda c: ramp([(0, C0), (1, C1)], (c.z - 96) / 20), None, mat='cloth', relax=10,
        lift=lambda c: .030 * np.abs(sin((c.z - 96) * pi / 4.1)) ** .6)                                                        # quilting
m.shell(lambda c: lo(c.z - 112.5 + .20 * vee(c), bust(c), c.trunk + 1.6), .050, lambda c: ramp([(0, C0), (.5, C1), (1, C2)], (c.z - 110) / 24), GO1, mat='bone', trim_r=.012, relax=12)
m.shell(lambda c: lo(c.z - 124.2 + .42 * np.maximum(6.5 - c.ax, 0) + .10 * np.maximum(c.ax - 9, 0), bust(c) - .3, 16.5 - c.ax, -c.y + 5, c.trunk + 1), .076, (SIL, WHITE), GO1, mat='bone', trim_r=.010, relax=7)     # the white yoke of a flight jacket
m.shell(lambda c: lo(c.z - 116.5, 131 - c.z, 13.5 - .22 * np.maximum(126 - c.z, 0) - c.ax, c.y - 1, c.trunk + 1), .080, (SIL, WHITE), GO1, mat='bone', trim_r=.010, relax=5)                       # the yoke of the pack
at = lambda x, z, off, back=False: (lambda s: (s[0] + s[1] * off * U, s[1]))(m.spot(x + .013, z + .011, back))
W_ch = lambda b: (lambda g: {b: np.ones(len(g.v))})
for q in (1, -1):                                                        # the harness: two white straps from the shoulders to the buckle, stitched in gold
    X = np.linspace(0, 1, 14)
    S_ = [at(q * (9.6 - 8.2 * x ** 1.2), 131.0 - 18.0 * x, .098 - .02 * x) for x in X]
    P, N = np.array([s[0] for s in S_]), np.array([s[1] for s in S_])
    for _ in range(3):
        P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
    tape(P, N, .062, NAVY, 'chest', 'cloth', .020)
    for i in range(1, 13, 2):
        bolt_(P[i] + N[i] * .022 * U, N[i], .014, 'chest')
    m.add(block((.17 * U, .05 * U, .11 * U), bevel=.022 * U, seg=2, sharp=180).aim(P[4] + N[4] * .020 * U, unit(P[3] - P[5]), N[4]).paint(GO1).use('metal'), 'chest')
    S_ = [at(q * x, 105.5 + .3 * i, .075) for i, x in enumerate((2.2, 5.2, 8.2, 10.6))]                                     # side straps
    P, N = spline(np.array([s[0] for s in S_]), 4), spline(np.array([s[1] for s in S_]), 4)
    tape(P, N, .045, NAVY, 'spine', 'cloth', .018)
p, nn = at(0, 113.2, .105); nn = unit(nn * [0, 1, .4])
for pf, col, mt in (([(0, -.05), (.215, -.05), (.235, .0), (.215, .045), (0, .05)], (GO0, GO1), 'metal'), ([(0, .04), (.165, .04), (.165, .06), (0, .065)], NAVY, 'bone')):
    m.add(turned(pf, col, mt, 32).aim(p, nn, UP), 'chest')
wing_ = np.array([(0, .105), (.045, .02), (.145, -.05), (.05, -.045), (0, -.085), (-.05, -.045), (-.145, -.05), (-.045, .02)])      # her sign: a small ship seen from above
m.add(extrude(wing_ * U, .030 * U, .006 * U, 1, 180).aim(p + nn * .075 * U, unit(UP - nn * nn[2]), nn).paint(C3).use(GC), 'chest')
for i in range(5):                                                       # a zip and its gold teeth
    pp, n2 = at(0, 109.0 - 2.5 * i, .062); m.add(block((.075 * U, .030 * U, .040 * U), bevel=.010 * U, seg=1, sharp=180).aim(pp, UP, n2).paint(GO1).use('metal'), 'spine')
for i in range(4):                                                       # her victories, a row of small ships on the breast
    pp, n2 = at(5.6 + 2.0 * i, 128.4 - .55 * i, .114); m.add(extrude(wing_ * .42 * U, .012 * U, .003 * U, 1, 180).aim(pp, unit(UP - n2 * n2[2]), n2).paint((MAG, MAG, MAG, GO1)[i]).use('bone'), 'chest')
pp, n2 = at(-8.6, 127.6, .108)                                           # an instrument on the other side
m.add(turned([(0, 0), (.085, 0), (.09, .02), (.075, .035), (.065, .025), (0, .025)], GO1, 'metal', 24).aim(pp, n2, UP), 'chest'); lamp(pp + n2 * .022 * U, n2, .050 * U, C2, GC, 'chest', trim=None)

# ---------------------------------------------------------------- belt, coat tails in two layers, holsters
m.belt(98.5, .17, .070, NAVY, GO1, thick=.040)
f0 = m.torso(np.zeros(1), 98.5, np.array([.125 * U]))[0]
m.add(block((.34 * U, .08 * U, .22 * U), bevel=.035 * U, seg=3, sharp=180).move(*f0).grad(GO0, GO2).use('metal'), 'hips')
lamp(f0 + V(0, -.045, 0), FRONT, .055 * U, C3, GC, 'hips', trim=None)
m.skirt(98.0, 1.75, .80, gap=2.3, pleats=7, col=(C0, C1), inside='#e9f4fa', trim=GO1, off=.075, deep=.050, nb=8, seg=46, hem=lambda b: .55 + .45 * float(smoothstep(abs(b), 1.1, 2.7)) - .50 * float(smoothstep(abs(b), 2.96, 3.02)), line=False)
m.shell(lambda c: lo(100 - c.z, c.z - 79 - .55 * c.ax, c.trunk + 6), .034, lambda c: ramp([(0, C1), (1, C1)], (c.z - 76) / 22), None, mat='cloth', relax=10)
for aa, L_, W_ in ((pi - .42, 2.95, .78), (pi + .42, 2.95, .78), (pi - 1.12, 2.30, .62), (pi + 1.12, 2.30, .62)):     # four long tails over the pleats, a white stripe and two chevrons on each
    m.panel(aa, 98.2, L_, W_, (C1, C2), GO1, off=.13, flare=1.15, tip=.42, inside='#e9f4fa')
    m.parts.pop(); P_ = m.parts[-2]; n18 = 18; mid = P_.v[:18 * n18].reshape(18, n18, 3); w_ = P_.w[1]
    fw = lambda idx, sides=6: (lambda g: {b: np.concatenate([np.repeat(np.asarray(v)[[i_ * n18 + 4 for i_ in idx]], sides), np.asarray(v)[[idx[0] * n18 + 4, idx[-1] * n18 + 4]]]) for b, v in w_.items()})
    r_ = A(sin(aa), -cos(aa), 0); ctr = (mid[:, 4] + mid[:, 5]) / 2; sdw = (mid[:, 0] - mid[:, 9]) / 2
    ix = list(range(1, 11)); T_ = np.gradient(ctr, axis=0); nr_ = np.cross(sdw, T_); nr_ /= np.linalg.norm(nr_, axis=1, keepdims=True); nr_ *= np.sign((nr_ @ r_).mean() or 1)
    for off_, wd_, col_ in ((0, .055, WHITE), (.40, .012, GO1), (-.40, .012, GO1)):
        tape((ctr + sdw * off_ + nr_ * .012 * U)[ix], nr_[ix], np.full(len(ix), wd_), col_, W=fw(ix))
    for i0 in (12, 14):
        x = np.linspace(-.72, .72, 9); P = np.array([ctr[i0] + sdw[i0] * u_ - T_[i0] * abs(u_) * .9 + nr_[i0] * .016 * U for u_ in x])
        g = sweep(P, nr_[i0], .034 * U, .010 * U, 0, 8, 0, True, .6).paint(MAG if i0 == 14 else WHITE).use('bone'); g.w = ('map', {b: np.full(len(g.v), float(np.asarray(v)[i0 * n18 + 4])) for b, v in w_.items()}, 0); m.add(g)
for i, aa in enumerate((-1.25, 1.25)):                                   # pouches on the hips
    r_ = A(sin(aa), -cos(aa), 0); o = m.torso(np.array([aa]), 96.0, np.array([.20 * U]))[0]
    m.add(block((.30 * U, .15 * U, .34 * U), bevel=.055 * U, seg=3, sharp=180).aim(o, UP, r_).grad(C0, C1).use('skin'), 'hips')
    m.add(block((.32 * U, .17 * U, .13 * U), bevel=.045 * U, seg=3, sharp=180).aim(o + V(0, 0, .12), UP, r_).grad(SIL, WHITE).use('bone'), 'hips'); bolt_(o + V(0, 0, .09) + r_ * .088 * U, r_, .026, 'hips')

# ---------------------------------------------------------------- shoulders and arms: two narrow plates over a sleeve with rings, a cannon on each forearm
for q, n in SIDES:
    S_ = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n, S_, S_ + V(q * .5, 0, 0), 'chest')
    for k_, (up1, L, W, dz, cols) in enumerate(((-.25, .62, .50, -.04, (SIL, WHITE, WHITE)), (.10, .78, .60, .10, (C0, C1, C2)))):
        d = unit(A(q, .10, up1 - .25)); nr = unit(np.cross(A(0, -1, 0), d) * -q); nr = nr if nr[2] > 0 else -nr
        g = petal(S_ - d * .20 * U + UP * (dz + .10) * U, d, nr, L * U, W * U, 46, bud(16, .18, .72, .55), .050 * U, -.34, 20, 8)
        m.add(tone(g, [(0, cols[0]), (.45, cols[1]), (1, cols[2])], None, GO1, .075).use('bone'), pad)
    p_ = S_ + V(q * .20, -.03, .215); lamp(p_, unit(A(q * .35, -.1, 1)), .070 * U, C3, GC, pad)
m.shell(lambda c: lo((c.up - .20) * 29, (.97 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, C1), (1, C0)], c.up), None, mat='cloth', relax=2, lift=lambda c: .020 * np.abs(sin(c.up * pi * 6)) ** .6)
CAN = {}
for q, n in SIDES:
    E, Wr = m.P['elbow'] * [q, 1, 1], m.P['wrist'] * [q, 1, 1]; fd = unit(Wr - E); L = np.linalg.norm(Wr - E) / U
    g_, ax, pn = m.grip[q]; kd = unit(-pn - fd * (-pn @ fd)); sd_ = np.cross(fd, kd)
    a = np.linspace(0, 2 * pi, 32, endpoint=False)
    R = [E + fd * t_ * L * U + (np.outer(cos(a), sd_) + np.outer(sin(a), kd)) * r * U for t_, r in ((.10, .13), (.06, .19), (.12, .225), (.45, .215), (.85, .175), (.97, .165), (.96, .11))]
    g = rings(R); g.col[:, :3] = ramp([(0, SIL), (1, WHITE)], np.repeat([0, .5, 1, 1, .8, .5, 0], 32)); m.add(g.use('bone'), 'fore' + n)
    for i in (2, 4):
        m.add(cord(R[i], R[i] - R[i].mean(0), .013 * U, 1, True, None, GO1, 6), 'fore' + n)
    m.add(block((.27 * U, .085 * U, .27 * U), bevel=.035 * U, seg=3, sharp=180).aim(Wr + fd * .25 * U + kd * .10 * U, fd, kd).grad(C1, C2, tuple(kd)).use('bone'), 'hand' + n)
    # the cannon: body, cooling rings, long barrel, bell of light; carried above the back of the hand
    b = m.bone('gun' + n, E + kd * .40 * U, E + kd * .40 * U + fd * .5 * U, 'fore' + n)
    o = E + kd * .42 * U + fd * .02 * U; Z = lambda g: m.add(g.aim(o, fd, kd), b)
    Z(turned([(0, -.62), (.10, -.62), (.17, -.54), (.20, -.40), (.21, -.30)], (NAVY, SLATE), seg=26))
    Z(turned([(.17, -.34), (.255, -.32), (.285, -.20), (.290, .25), (.275, .52), (.235, .60), (.17, .60)], (C0, C2), seg=30))
    Z(turned([(.16, .56), (.215, .58), (.215, .86), (.16, .88)], (NAVY, SLATE), seg=26))
    for z_ in (.62, .69, .76, .83):
        Z(ring(.222 * U, .016 * U, 26, 6).move(0, 0, z_ * U).paint(CHR).use('metal'))
    Z(turned([(.12, .86), (.185, .88), (.170, 1.10), (.155, 1.60), (.165, 1.72)], (SIL, WHITE), seg=26))
    Z(turned([(.150, 1.68), (.205, 1.70), (.245, 1.80), (.255, 1.94), (.235, 1.98), (.205, 1.92), (.165, 1.80), (0, 1.78)], (GO0, GO1), 'metal', 30))
    Z(turned([(0, 1.80), (.150, 1.80), (.12, 1.85), (0, 1.87)], C3, GC, 24))
    for z_, r_ in ((-.28, .272), (.50, .282)):
        Z(ring(r_ * U, .018 * U, 30, 6).move(0, 0, z_ * U).paint(GO1).use('metal'))
    Z(ring(.166 * U, .014 * U, 24, 6).move(0, 0, 1.30 * U).paint(C1).use('bone'))
    for s_ in (1, -1):                                                   # white cheeks with a line of light, a sight on top
        P = np.array([o + fd * z_ * U + sd_ * s_ * .288 * U for z_ in np.linspace(-.12, .44, 8)])
        tape(P, sd_ * s_, U * 0 + np.array([.05, .085, .095, .095, .095, .09, .08, .05]), WHITE, b, 'bone', .022); tape(P[1:-1] + sd_ * s_ * .024 * U, sd_ * s_, .020, C3, b, GC)
        bolt_(P[0] + sd_ * s_ * .02 * U, sd_ * s_, .016, b); bolt_(P[-1] + sd_ * s_ * .02 * U, sd_ * s_, .016, b)
    m.add(petal(o + fd * -.22 * U + kd * .26 * U, unit(-fd * .9 + kd * .55), kd, .52 * U, .10 * U, 0, bud(10, .5, .8, .4), .05 * U, 0, 12).grad(C1, C2).use('bone'), b)
    m.add(block((.07 * U, .16 * U, .34 * U), bevel=.025 * U, seg=2, sharp=180).aim(o + fd * .14 * U + kd * .30 * U, fd, kd).paint(GO1).use('metal'), b)
    for z_ in (.05, .40):
        m.add(tube(np.array([o + fd * z_ * U - kd * .20 * U, E + fd * (z_ + .02) * U + kd * .16 * U]), .055 * U, 10, 1, sharp=180).paint(SLATE).use('skin'), b)
    CAN[q] = (b, o + fd * 1.95 * U, fd)

# ---------------------------------------------------------------- legs: long, plates in rows over the suit, boots with small jets
m.shell(lambda c: lo((c.th + .15) * 40, (.80 - c.th) * 40, 92 - c.z, c.leg + 6), .022, lambda c: ramp([(0, C1), (1, C0)], c.th), None, mat='cloth', relax=6)
m.shoes(C1, NAVY, shaft=None, trim=GO1)
m.shell(lambda c: lo((c.sh - .14) * 37 + 3.5 * cos(seen(c)), (.97 - c.sh) * 37, c.leg), .045, lambda c: ramp([(0, WHITE), (.6, WHITE), (1, SIL)], c.sh), GO1, mat='bone', trim_r=.011, relax=8, lift=lambda c: .030 * smoothstep(c.sh, .45, .12))
JET = []
for q, n in SIDES:
    for k_, (t0, t1, an, W, off, cols) in enumerate(((.30, .84, .50, .42, .040, (C0, C1, C1)), (.16, .58, 1.40, .40, .040, (SIL, WHITE, WHITE)), (.38, .84, 1.25, .36, .058, (C0, C1, C1)))):     # three thigh plates that overlap
        o, e = (m.limb('thigh' + n, np.array([t_]), np.array([-an]), np.array([off * U]))[0] for t_ in (t0, t1))
        nr = unit(FRONT * cos(an) + A(q, 0, 0) * sin(an))
        g = petal(o, e - o, nr, np.linalg.norm(e - o), W * U, 3, bud(15, .30, .66, .50), .036 * U, -.36, 18, 4)
        m.add(tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], None, GO1, .075).use('bone'), 'thigh' + n)
        if k_ == 0:
            P = np.array([m.limb('thigh' + n, np.array([t_]), np.array([-an]), np.array([(off + .036) * U]))[0] for t_ in np.linspace(.40, .72, 7)]); tape(P, nr, .017, C3, 'thigh' + n, GC)
    Kn = m.limb('shin' + n, np.array([.04]), np.array([0.]), np.array([.050 * U]))[0]
    for g in (petal(Kn - UP * .26 * U + FRONT * .01 * U, UP, FRONT, .62 * U, .34 * U, -6, bud(14, .55, .55, .45), .050 * U, -.34, 18, 20, .02 * U),):
        m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], None, GO1, .09).use('bone'), 'shin' + n)
    lamp(Kn + FRONT * .055 * U, FRONT, .060 * U, C3, GC, 'shin' + n)
    P = np.array([m.limb('shin' + n, np.array([t_]), np.array([0.]), np.array([.060 * U]))[0] for t_ in np.linspace(.32, .86, 10)])
    tape(P, FRONT, U * 0 + np.interp(np.linspace(0, 1, 10), [0, .25, 1], [.03, .075, .04]), C1, 'shin' + n, 'bone', .022); tape(P[2:-1] + FRONT * .024 * U, FRONT, .013, GO1, 'shin' + n, 'metal')
    An = m.P['ankle'] * [q, 1, 1]
    for s_, up1, L in ((1, .55, .62), (1, .15, .46)):                     # a pair of small fins and a jet at each calf
        o = m.limb('shin' + n, np.array([.62 if up1 > .3 else .74]), np.array([pi * .70]), np.array([.03 * U]))[0]; r_ = unit(A(q * .85, .55, 0))
        g = petal(o, unit(r_ * .75 + UP * up1 + A(0, .25, 0)), unit(np.cross(r_, UP)) * q, L * U, .20 * U, -8, bud(12, .5, .75, .35), .036 * U, -.08, 12)
        m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], None, WHITE, .12).use('bone'), 'shin' + n)
    o = An + V(0, .20, .30); jd = unit(A(0, .25, -1)); jb = m.bone('jet' + ('A' if q > 0 else 'B'), o + jd * .20 * U, o + jd * .5 * U, 'shin' + n)
    m.add(turned([(0, -.26), (.07, -.26), (.115, -.16), (.125, .05), (.105, .16), (.085, .16), (.08, .08), (0, .08)], (SIL, WHITE), seg=24).aim(o, jd, FRONT), 'shin' + n); m.add(ring(.108 * U, .014 * U, 22, 6).aim(o + jd * .155 * U, jd).paint(GO1).use('metal'), 'shin' + n)
    JET.append((jb, o + jd * .10 * U, jd, .070, .55))

# ---------------------------------------------------------------- the pack: a spine of plates, two round engines, four wing blades on gold hinges
B0 = m.spot(0, 122, True)[0] + V(0, .16, 0)
m.add(block((.62 * U, .30 * U, 1.00 * U), bevel=.11 * U, seg=4, sharp=180).move(*B0).grad(NAVY, SLATE, 'z').use('bone'), 'chest')
for i, (z_, w_, h_) in enumerate(((.32, .44, .36), (-.02, .38, .30), (-.32, .30, .26))):
    m.add(block((w_ * U, .12 * U, h_ * U), bevel=.045 * U, seg=3, sharp=180).move(*(B0 + V(0, .165, z_))).grad(*((C0, C2) if i != 1 else (SIL, WHITE)), 'z').use('bone'), 'chest')
    m.add(block((w_ * .55 * U, .03 * U, .050 * U), bevel=.012 * U, seg=1, sharp=180).move(*(B0 + V(0, .235, z_))).paint((C3, GO1, C3)[i]).use((GC, 'metal', GC)[i]), 'chest')
WNG = []
for q, n in SIDES:
    d = unit(A(q * .16, .42, -1)); o = B0 + V(q * .50, .10, .06)
    Z = lambda g: m.add(g.aim(o, d, A(0, 1, 0)), 'chest')
    Z(turned([(0, -.50), (.16, -.52), (.19, -.56), (.245, -.54), (.285, -.40), (.300, -.10), (.275, .30), (.225, .50)], (C2, C0), seg=34))
    Z(turned([(0, -.44), (.17, -.46), (.10, -.56), (0, -.60)], (GO1, GO2), 'metal', 26))                                      # intake and spinner
    Z(turned([(.20, .44), (.235, .46), (.250, .54), (.220, .70), (.190, .70), (.195, .56), (.15, .50), (0, .50)], (GO0, GO1), 'metal', 32))
    for z_, r_, c_, mt in ((-.36, .294, WHITE, 'bone'), (-.02, .302, GO1, 'metal'), (.26, .284, WHITE, 'bone')):
        Z(ring(r_ * U, .020 * U, 34, 6).move(0, 0, z_ * U).paint(c_).use(mt))
    for j in range(8):                                                   # slots round the hot end
        a = 2 * pi * j / 8; e = A(cos(a), sin(a), 0)
        Z(block((.045 * U, .02 * U, .17 * U), bevel=.008 * U, seg=1, sharp=180).rot(z=math.degrees(a) + 90).move(*(e * .270 * U + UP * .36 * U)).paint(NAVY).use('bone'))
    jb = m.bone('jet' + ('C' if q > 0 else 'D'), o + d * .62 * U, o + d * .95 * U, 'chest'); JET.append((jb, o + d * .52 * U, d, .165, 1.35))
    for k_, (dv, L, W, hz) in enumerate(((A(q * .84, .46, .60), 3.20, .58, .30), (A(q * .90, .50, -.34), 2.45, .50, -.10))):
        w = m.bone(f'wing{k_}' + n, B0 + V(q * .30, .10, hz), B0 + V(q * .30, .10, hz) + unit(dv) * .5 * U, 'chest'); WNG.append((w, q, k_))
        dv = unit(dv); h = B0 + V(q * .30, .10, hz); nr = unit(np.cross(dv, UP)); nr = nr if nr[1] > 0 else -nr; fw = np.cross(nr, dv); fw = fw if fw[2] > 0 else -fw     # fw: the leading edge, upwards
        m.add(turned([(0, -.09), (.115, -.09), (.130, 0), (.115, .09), (0, .09)], (GO0, GO1), 'metal', 24).aim(h + dv * .06 * U, nr, UP), w); m.add(tube(np.array([h, h + dv * .55 * U]), [.085 * U, .055 * U], 12, 3, sharp=180).paint(CHR).use('metal'), w)
        t = np.linspace(0, 1, 22); cen = h + np.outer((.36 + t * L) * U, dv) + np.outer(-.42 * t ** 2.2 * U * (1 if k_ == 0 else -.6), fw) + np.outer(.22 * t ** 2 * U, nr)
        wd = W / 2 * np.interp(t, [0, .10, .35, .80, .95, 1], [.45, .92, 1.0, .60, .30, .10])
        g = sweep(cen, nr, U * wd, U * .040 * (1 - .55 * t), -.05, 20, .010 * U, True, .85)
        g.col[:, :3] = ramp([(0, C0), (.30, C1), (.72, C2), (.78, C2), (1, C2)], g.t); m.add(g.use('bone'), w)
        T_, Sd, N_ = frame_along(cen, nr); sg = np.sign((Sd @ fw).mean())
        tape(cen + Sd * (sg * wd * .93 * U)[:, None], N_, .032 * (1 - .45 * t), GO1, w, 'metal', .046)                          # the leading edge in gold
        for s_ in (1, -1):
            off_ = N_ * s_ * .046 * U
            sl = slice(3, 16); tape((cen + Sd * (sg * wd * .30 * U)[:, None] + off_)[sl], (N_ * s_)[sl], .060 * (1 - .4 * t[sl]), WHITE, w); tape((cen - Sd * (sg * wd * .28 * U)[:, None] + off_)[sl], (N_ * s_)[sl], .014, C3, w, GC)
            for i0 in (15, 17):                                          # two chevrons near the tip
                x = np.linspace(-.85, .85, 9); P = np.array([cen[i0] + Sd[i0] * sg * u_ * wd[i0] * U - T_[i0] * abs(u_) * .10 * U + N_[i0] * s_ * (.043 + .004) * U * (1 - .25 * abs(u_)) for u_ in x])
                tape(P, N_[i0] * s_, .030, WHITE if i0 == 15 else MAG, w)
            for i0 in (4, 8, 12):
                bolt_(cen[i0] - Sd[i0] * sg * wd[i0] * .72 * U + N_[i0] * s_ * .036 * U, N_[i0] * s_, .016, w)
        lamp(cen[-1], T_[-1], .045 * U, (MAG, C3)[q > 0], (GM, GC)[q > 0], w)
        # a second, shorter feather under it
        c2 = h - fw * .24 * U * (1 if k_ == 0 else 1) + np.outer((.30 + t * L * .56) * U, unit(dv - fw * .16)) + np.outer(-.30 * t ** 2 * U, fw) - nr * .055 * U
        w2 = W * .30 * np.interp(t, [0, .15, .5, .85, 1], [.5, 1, .95, .5, .12]); g = sweep(c2, nr, U * w2, U * .026, -.05, 16, 0, True, .85); g.col[:, :3] = ramp([(0, SIL), (.4, WHITE), (1, WHITE)], g.t); m.add(g.use('bone'), w)
        T2, S2, N2 = frame_along(c2, nr); s2 = np.sign((S2 @ fw).mean()); tape(c2 - S2 * (s2 * w2 * .9 * U)[:, None], N2, .016, C1, w, 'bone', .030)
for b, o, d, r, L in JET:                                                # flames: a blue tongue with a white heart
    for k_, c_, mt in ((1.0, '#6fe2ff', GC), (.58, '#ffffff', GW)):
        m.add(lathe([(0, 0), (r * .80 * k_, .02), (r * k_, .10 * L), (r * .72 * k_, .38 * L), (r * .30 * k_, .75 * L * (1 if k_ == 1 else .8)), (0, L * (1 if k_ == 1 else .84))], 16, 2, 180).scale(U).move(0, 0, .02 * U * (k_ < 1)).aim(o + d * .001, d, FRONT).paint(c_).use(mt), b)

# ---------------------------------------------------------------- the drones: a lens in a white shell, a gold orbit ring, two fins
DR = [A(1.12, -.25, 1.62), A(-1.12, -.15, 1.30), A(.92, .20, .78)]
for i, p in enumerate(DR):
    b = m.bone(f'drone{i}', p, p + A(0, -.2, 0), 'root'); u = U * 1.12
    m.add(ball((.27 * u, .30 * u, .27 * u), 18, 11).move(*p).grad(C0, C2, 'z').use('bone'), b)
    for pf, col, mt in (([(.10, .20), (.20, .235), (.235, .30), (.215, .335), (.170, .33), (.150, .285), (0, .285)], (SIL, WHITE), 'bone'), ([(0, .285), (.145, .285), (.10, .335), (0, .35)], C3, GC)):
        m.add(lathe(pf, 18, 2, 180).scale(u).aim(p, FRONT, UP).paint(col if isinstance(col, str) else WHITE).use(mt), b)
    m.add(ring(.155 * u, .014 * u, 24, 6).aim(p + FRONT * .325 * u, FRONT).paint(GO1).use('metal'), b)
    m.add(ring(.385 * u, .026 * u, 40, 8).aim(p + A(0, .02, 0) * u, unit(A(.25, .35, 1))).paint(GO1).use('metal'), b)
    for s_ in (1, -1):
        g = petal(p + A(s_ * .22, .06, .02) * u, unit(A(s_ * .70, .75, .28)), UP, .50 * u, .20 * u, 0, bud(12, .5, .7, .4), .040 * u, -.1, 12); m.add(tone(g, [(0, SIL), (1, WHITE)], None, C1, .14).use('bone'), b)
    m.add(lathe([(0, 0), (.09, .0), (.11, .06), (.08, .10), (0, .10)], 18, 2, 180).scale(u).aim(p + A(0, .26, 0) * u, A(0, 1, 0), UP).paint(NAVY).use('bone'), b); lamp(p + A(0, .365, 0) * u, A(0, 1, 0), .055 * u, C3, GC, b, trim=None)

def fists(p, L, R, lp, rp, Lk, Rk):
    """Wrists at L and R (in heads); the forearms, and the cannons on them, point where shoulder and pole let them. k = where the back of the hand looks."""
    for q, n, at_, k, po in ((1, '.L', L, Lk, lp), (-1, '.R', R, Rk, rp)):
        g_, ax, pn = m.grip[q]
        w0, e0 = m.P['wrist'] * [q, 1, 1], m.P['elbow'] * [q, 1, 1]
        fd = unit(w0 - e0); kd = unit(-pn - fd * (-pn @ fd))
        m.place(p, 'arm' + n, A(*at_) * U, po)
        d = unit(np.array(m._D(p, 'fore' + n) @ Vector(w0)) - np.array(m._D(p, 'fore' + n) @ Vector(e0)))
        k = unit(np.asarray(k, float) - d * (np.asarray(k, float) @ d))
        W = Matrix([list(d), list(k), list(np.cross(d, k))]).transposed() @ Matrix([list(fd), list(kd), list(np.cross(fd, kd))])
        m._turn(p, 'fore' + n, W.to_quaternion()); m._turn(p, 'hand' + n, W.to_quaternion())
    return p


def hover(h=.95, turn=16, lean=5, tilt=0, legs=((.26, .55, .62), (-.30, .35, 2.05)), at=(0, 0), knee=(-1, -1)):
    """In the air: h = how high the hips hang above their place, in heads; the ankles at `legs` (in heads, z above the ground)."""
    p = m.fight(1, .0, .6, turn, lean, at)
    p['hips'] = dict(rot=(lean * .6, tilt, -turn), loc=(at[0] * U, (.05 + at[1]) * U, h * U - .02 * U))
    an = m.P['ankle'][2]
    for (x, y, z), n, k, q in zip(legs, ('.L', '.R'), knee, (1, -1)):
        m.place(p, 'leg' + n, ((x + at[0]) * U, (y + at[1]) * U, an + z * U), (q * .22, k, .15), quat((46 if q > 0 else 58, 0, q * 6 - turn * .5)))
    return p


READY = fists(hover(), (1.05, -1.75, 5.95), (-1.35, -.85, 6.55), (.55, .5, -1), (-.8, .6, -1), (.25, .1, 1), (-.75, -.2, .7))
m.stance(READY)
m._dress()
for f_ in m._forms:
    f_._dress()


def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)


for g in m.parts:
    if g.mat == 'skin' and g.w[0] == 'skin':
        g.decimate(1200)
    if g.mat in ('skin', 'bone', 'metal', 'cloth') and not any(b.startswith(('sk', 'pn')) for b in g.w[1]) and g.w[0] == 'map' and sum(len(q) - 2 for q in g.f) > 450:
        lighten(g, dict(skin=.24, bone=.23 if 'head' in g.w[1] else .32, metal=.28, cloth=.50)[g.mat])

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


HIT, ATT = 52, 94
P0, END = A(0, -1.45, 1.52), A(0, -6.3, 1.45)
SHOT = [18, 24, 30, 36]
for i in range(4):                                                       # four curtains: six arms of round bullets each, wound one way and then the other
    n = fxb(f'fx_wave{i}', P0, FRONT); tw = (.42, -.42)[i % 2]
    c_ = (MAG, C2, YEL, MAG)[i]
    pts = [A(r_ * cos(2 * pi * j / 6 + tw * k_ + .26 * i), 0, r_ * sin(2 * pi * j / 6 + tw * k_ + .26 * i)) for k_, r_ in enumerate((.34, .70, 1.08)) for j in range(6)]
    for p, k_ in zip(pts, [0] * 6 + [1] * 6 + [2] * 6):                  # each is a ring of colour with a white heart, drawn heart last
        r_ = .085 + .016 * k_
        m.add(fxg(ball(r_, 8, 4).move(*(P0 + p)), c_, 1), n); m.add(fxg(ball(r_ * .60, 6, 3).move(*(P0 + p + A(0, -.01, .01))), '#ffffff', 1), n)
for q, n in SIDES:                                                       # muzzle flashes, carried by the cannons
    b, mz, fd = CAN[q]
    k = m.bone('fx_flash' + n, mz, mz + fd * .3, b); m.add(star(.42, 6, .22, '#ffffff', C2).aim(mz + fd * .04, fd, UP), k); m.add(star(.30, 4, .2, '#ffffff', YEL).aim(mz + fd * .06, unit(fd + UP * .8), FRONT), k)
AX = unit(END - P0); BL = np.linalg.norm(END - P0)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
fxb('fx_beam', P0, AX, 1.0)
for R_, c0, c1, al in ((.62, C2, C1, .42), (.42, '#c9f7ff', C2, .72), (.22, '#ffffff', '#ffffff', 1.0)):     # the wide beam: a veil, a body and a white heart
    t = np.linspace(0, 1, 9); a = np.linspace(0, 2 * pi, 28, endpoint=False); rr = R_ * np.interp(t, [0, .07, .9, 1], [.45, 1, 1.08, .7])
    v = np.vstack([P0 + AX * BL * x + (np.outer(cos(a), ex) + np.outer(sin(a), ey)) * r_ for x, r_ in zip(t, rr)])
    col = np.concatenate([np.repeat(mix(c0, c1, t), 28, 0), np.repeat(al * np.interp(t, [0, .05, .9, 1], [.8, 1, 1, 0]), 28)[:, None]], 1)
    m.add(Geo(v, [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(8) for j in range(28)], col, 'fx', 180), 'fx_beam')
for i in range(3):                                                       # rings that run along it
    p = P0 + AX * BL * (.12 + .26 * i); n = fxb(f'fx_run{i}', p, AX); m.add(disc_ring(.86, .16, 48, '#ffffff', (C2, MAG, YEL)[i], .95, 0).aim(p, AX, UP), n)
fxb('fx_core', P0, AX); m.add(star(1.05, 8, .20, '#ffffff', C2).aim(P0, unit(A(0, -.8, .6)), UP), 'fx_core'); m.add(disc_ring(.62, .14, 40, '#ffffff', C2, 1, 0).aim(P0, AX, UP), 'fx_core')
fxb('fx_star', END); m.add(star(2.2, 8, .13, '#ffffff', C2).aim(END, unit(A(0, -.6, .8)), UP), 'fx_star'); m.add(star(1.5, 4, .17, '#ffffff', YEL).aim(END + A(0, .05, .05), unit(A(0, -.6, .8)), UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_ring{i}', END); m.add(disc_ring((1.1, 1.5)[i], (.24, .12)[i], 56, '#ffffff', (C2, MAG)[i], 1, 0).aim(END, unit(A(0, -.75, .66)), UP), n)
BIT = []
for i in range(9):                                                       # what is hit falls apart into small bright bullets
    d = unit(A(cos(2.4 * i), -.1 + .6 * sin(2.4 * i), .25 + .9 * ((i * 7) % 5) / 5)); n = fxb(f'fx_bit{i}', END)
    m.add(fxg(ball(.10, 8, 5).move(*END), (C2, MAG, YEL)[i % 3], 1), n); m.add(fxg(ball(.06, 6, 4).move(*END), '#ffffff', 1), n); BIT.append((n, d))
# the barrier: a globe of six-sided cells
SC, SR = A(0, -.05, 1.32), 1.50
DIRS = fib(52, .4); FL = int(np.argmax(DIRS @ unit(A(-.25, -1, .30))))
for i in range(4):
    fxb(f'fx_cell{i}', SC)
fxb('fx_lone', SC + DIRS[FL] * SR, DIRS[FL])
for i, d in enumerate(DIRS):
    c = SC + d * SR; ux = unit(np.cross(d, UP)) if abs(d[2]) < .95 else A(1, 0, 0); uy = np.cross(ux, d)
    h6 = [2 * pi * j / 6 + pi / 6 for j in range(6)]; lay = lambda r_: [c + (ux * cos(a) + uy * sin(a)) * r_ - d * r_ * r_ * .32 for a in h6]
    c_ = MAG if i == FL else (C2, C1, C3)[i % 3]
    v = np.array([c] + lay(.250) + lay(.262) + lay(.318))
    col = np.array([[*rgb(c_), .10]] + [[*rgb(c_), .34]] * 6 + [[*rgb('#ffffff'), .95]] * 6 + [[*rgb(c_), .85]] * 6)
    f = [(0, 1 + j, 1 + (j + 1) % 6) for j in range(6)] + [(7 + j, 13 + j, 13 + (j + 1) % 6, 7 + (j + 1) % 6) for j in range(6)]
    m.add(Geo(v, f, col, 'fx', 180), 'fx_lone' if i == FL else f'fx_cell{min(3, int((1 - d[2]) * 2))}')
p = SC + DIRS[FL] * (SR + .06); fxb('fx_spark', p); m.add(star(.75, 6, .15, '#ffffff', MAG).aim(p, DIRS[FL], UP), 'fx_spark')
# the runway (summon): two lines of light and three lamps
fxb('fx_way', A(0, 0, .03), FRONT)
for q in (1, -1):
    x = q * .62; v = [(x - .05, 1.1, .03), (x + .05, 1.1, .03), (x + .05, -1.5, .03), (x - .05, -1.5, .03)]
    m.add(Geo(np.array(v), [(0, 1, 2, 3)], np.array([[*rgb(C2), .2]] * 2 + [[1, 1, 1, 1]] * 2), 'fx', 180), 'fx_way')
for i in range(3):
    p = A(0, -.85 - .30 * i, .04); n = fxb(f'fx_go{i}', p); m.add(disc_ring(.13, .13, 24, (MAG, YEL, C2)[i], '#ffffff', 1, 1).move(*p), n); m.add(disc_ring(.22, .07, 24, '#ffffff', (MAG, YEL, C2)[i], .9, 0).move(*p), n)
fxb('fx_blast', A(0, .1, .05)); m.add(disc_ring(1.25, .34, 64, '#ffffff', C2, .95, 0).move(0, .1, .05), 'fx_blast')


# ---------------------------------------------------------------- drones, engines, wings
def drones(f, plan):
    """{frame: function(i, f) -> (place, where the lens looks)}: from formation to formation, each a little after the other."""
    t = sorted(plan); out = []
    for i in range(3):
        g_ = max(t[0], f - 1.5 * i) if t[-1] > f else f
        j = max(x for x in range(len(t)) if t[x] <= g_); j1 = min(j + 1, len(t) - 1)
        w = float(smoothstep(g_, t[j], t[j1])) if j1 > j else 0
        (p0, d0), (p1, d1) = plan[t[j]](i, f), plan[t[j1]](i, f)
        out.append((A(*p0) * (1 - w) + A(*p1) * w + A(0, 0, .30 * math.sin(pi * w) * (np.linalg.norm(A(*p1) - A(*p0)) > .3)), unit(A(*d0) * (1 - w) + A(*d1) * w + A(1e-3, 0, 0))))
    return out


def beside(i, f, L=90):
    w = 2 * pi * f / L
    return DR[i] + A(.05 * sin(w + 2 * i), .06 * cos(w + 2 * i) - .06 * cos(2 * i), .06 * sin(w + 1.7 * i) - .06 * sin(1.7 * i)) - A(.05 * sin(2 * i), 0, 0), (0, -1, 0)


mouth = lambda R_, sp: (lambda i, f: (P0 + A(R_ * cos(2 * pi * i / 3 + sp * f), .22, R_ * sin(2 * pi * i / 3 + sp * f)), (0, -1, 0)))
orbit = lambda i, f: ((1.02 * sin(2 * pi * i / 3 + f * .11), -1.02 * cos(2 * pi * i / 3 + f * .11) * .95, 1.35 + .25 * sin(2 * pi * i / 3 + f * .11 + 1)), (sin(2 * pi * i / 3 + f * .11), -cos(2 * pi * i / 3 + f * .11), 0))


def live(plan, thrust, extra=None):
    """The last touch on every frame: shoulder plates, the drones, and flames that flicker with the thrust."""
    def run(a, f):
        for n in ('.L', '.R'):
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .28))
        for i, (p, d) in enumerate(drones(f, plan)):
            a.put(f'drone{i}', Vector(p), Vector(FRONT).rotation_difference(Vector(d)))
        T_ = float(np.interp(f, sorted(thrust), [thrust[x] for x in sorted(thrust)]))
        for i, (b, *_) in enumerate(JET):
            fl = T_ * (1 + .10 * math.sin(f * 2 * pi / 6 + 1.9 * i)); a._set(b, sc=(.80 + .20 * min(fl, 1.6), max(.04, fl), .80 + .20 * min(fl, 1.6)))
        if extra:
            extra(a, f)
    return run


def wings(K, t):
    """{frame: (down, back)} in degrees; the lower pair follows a little less."""
    for f, (dn, bk) in t.items():
        for w, q, k_ in WNG:
            K.setdefault(f, {})[w] = dict(rot=(0, q * dn * (1 if k_ == 0 else -.55 if dn < 0 else .45), q * bk * (1 if k_ == 0 else .8)))
    return K


# ---------------------------------------------------------------- moves
BREATH = fists(hover(1.10, 18, 4, 0, ((.26, .60, .76), (-.30, .38, 2.14))), (1.06, -1.77, 6.12), (-1.37, -.86, 6.75), (.55, .5, -1), (-.8, .6, -1), (.25, .1, 1), (-.75, -.2, .7))
m.play('idle', 90, {0: READY, 45: BREATH}, wings(m.blink({}, 30, 72), {0: (0, 0), 25: (-4, 3), 65: (4, -2), 90: (0, 0)}), live({0: beside}, {0: 1, 90: 1}), loop=True, step=3)

DRAW = fists(hover(.70, 30, 14, 0, ((.36, .75, .55), (-.42, 1.15, 1.35)), (0, .35)), (.55, -.85, 4.60), (-.95, -.45, 4.55), (.9, .7, -.4), (-.9, .8, -.4), (.6, .4, 1), (-.6, .4, 1))
FIREL = fists(hover(.95, 12, 8, 3, ((.34, .85, .75), (-.36, 1.05, 1.75)), (0, .05)), (.55, -2.75, 5.70), (-.90, -1.55, 5.55), (.8, .5, -.9), (-.8, .5, -.9), (.35, .1, 1), (-.35, .1, 1))
FIRER = fists(hover(.98, -8, 8, -3, ((.34, .85, .80), (-.36, 1.05, 1.80)), (0, .05)), (.90, -1.55, 5.60), (-.55, -2.75, 5.70), (.8, .5, -.9), (-.8, .5, -.9), (.35, .1, 1), (-.35, .1, 1))
AIM = fists(hover(.95, 0, 16, 0, ((.36, 1.25, 1.05), (-.36, 1.55, 1.75)), (0, .30)), (.52, -1.75, 5.35), (-.52, -1.75, 5.35), (.9, .6, -.6), (-.9, .6, -.6), (.8, 0, .6), (-.8, 0, .6))
BLAST = fists(hover(1.05, 0, 24, 0, ((.36, 1.70, 1.45), (-.36, 2.00, 2.15)), (0, -.35)), (.42, -3.10, 5.35), (-.42, -3.10, 5.35), (.9, .5, -.6), (-.9, .5, -.6), (.8, 0, .6), (-.8, 0, .6))
PRESS = fists(hover(1.05, 0, 14, 0, ((.36, 1.20, 1.10), (-.36, 1.50, 1.95)), (0, .35)), (.44, -2.35, 5.45), (-.44, -2.35, 5.45), (.9, .5, -.6), (-.9, .5, -.6), (.8, 0, .6), (-.8, 0, .6))
EASE = fists(hover(1.20, 24, -6, 0, ((.28, .25, .85), (-.32, .10, 2.35)), (0, .35)), (1.35, -1.25, 5.35), (-1.45, -.75, 6.30), (.7, .5, -1), (-.8, .6, -1), (.5, .1, 1), (-.7, 0, .7))
K = wings(m.blink({}, 82), {0: (0, 0), 10: (24, 22), 18: (-6, -4), 40: (-2, 2), 46: (18, 24), HIT: (-14, 8), HIT + 14: (-8, 6), 78: (-8, -4), ATT: (0, 0)})
for i, f in enumerate(SHOT):
    q = '.L' if i % 2 == 0 else '.R'
    show(K, 'fx_flash' + q, (f - 1, .3), (f + 1, 1.2), (f + 4, .1))
    n = f'fx_wave{i}'; go = lambda w: (0, -4.75 * w, -.05 * w); s_ = (1, -1)[i % 2]
    show(K, n, (f, .10, go(0), (0, 0, 0)), (f + 5, .72, go(.22), (0, s_ * 28, 0)), (f + 12, 1.0, go(.62), (0, s_ * 62, 0)), (f + 19, 1.06, go(1), (0, s_ * 95, 0)), (f + 22, .05, go(1.04), (0, s_ * 105, 0)))
for q in ('.L', '.R'):
    show(K, 'fx_flash' + q, (HIT - 1, .4), (HIT + 2, 1.5), (HIT + 10, 1.1), (HIT + 15, .1))
show(K, 'fx_core', (HIT - 12, .10), (HIT - 5, .55), (HIT - 2, .35), (HIT, 1.25), (HIT + 6, .95), (HIT + 12, 1.05), (HIT + 17, 0))
show(K, 'fx_beam', (HIT - 3, (.2, .05, .2)), (HIT, (1.12, 1, 1.12)), (HIT + 3, (.92, 1, .92)), (HIT + 6, (1.06, 1, 1.06)), (HIT + 9, (.94, 1, .94)), (HIT + 12, (1.02, 1, 1.02)), (HIT + 17, (.03, 1, .03)))
for i in range(3):
    show(K, f'fx_run{i}', (HIT + 2 * i, .3, (0, 0, 0)), (HIT + 5 + 2 * i, 1.0, (0, -.55, 0)), (HIT + 11 + 2 * i, 1.1, (0, -1.25, 0)), (HIT + 14 + 2 * i, 0, (0, -1.6, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 6, .85), (HIT + 10, 1.0), (HIT + 17, 0))
for i in range(2):
    show(K, f'fx_ring{i}', (HIT + 1 + 3 * i, .2), (HIT + 7 + 3 * i, 1.1), (HIT + 13 + 3 * i, 1.5), (HIT + 16 + 3 * i, 0))
for i, (n, d) in enumerate(BIT):
    q = d * (1.3 + .5 * (i % 3)); b0 = HIT + 1 + i % 3 * 3
    show(K, n, (b0, .3, (0, 0, 0)), (b0 + 7, 1.2, tuple(q * .8)), (b0 + 15, .9, tuple(q * 1.2)), (b0 + 21, 0, tuple(q * 1.35)))
m.play('attack', ATT, {9: DRAW, 12: DRAW, 18: FIREL, 21: FIREL, 24: FIRER, 27: FIRER, 30: FIREL, 33: FIREL, 36: FIRER, 38: FIRER, 44: AIM, HIT - 3: AIM, HIT: BLAST, HIT + 12: PRESS, 78: EASE}, K,
       live({0: beside, 2: beside, 15: mouth(.62, .10), 39: mouth(.62, .10), HIT - 3: mouth(.40, .22), HIT: mouth(.78, .22), HIT + 13: mouth(.78, .22), 86: beside, ATT: beside},
            {0: 1, 9: .5, 16: 1.1, 46: .6, HIT: 1.9, HIT + 12: 1.7, 76: .9, ATT: 1}), step=1, hit=HIT)

DEF, GA, GB = 66, 15, 48
SHUT = fists(hover(.85, 10, 10, 0, ((.24, .45, .85), (-.26, .15, 2.35)), (0, .10)), (-.10, -1.55, 5.75), (.10, -1.75, 5.35), (1, .1, -.6), (-1, .1, -.6), (.1, -1, .4), (-.1, -1, .4))
PUSHED = fists(hover(.85, 10, 2, 0, ((.24, .25, .85), (-.26, -.05, 2.35)), (0, .55)), (-.08, -1.25, 5.70), (.12, -1.45, 5.30), (1, .1, -.6), (-1, .1, -.6), (.1, -1, .4), (-.1, -1, .4))
K = wings(m.blink({}, 58), {0: (0, 0), 10: (34, -26), GA: (40, -32), 30: (40, -32), 33: (46, -38), 39: (40, -32), GB: (40, -32), GB + 9: (-8, 4), DEF: (0, 0)})
for i in range(4):
    show(K, f'fx_cell{i}', (GA - 8 + 2 * i, .2, (0, 0, 0), (0, 0, -40)), (GA - 1 + 2 * i, 1.05, (0, 0, 0), (0, 0, 4)), (GA + 2 + 2 * i, 1.0, (0, 0, 0), (0, 0, 0)), (30, 1.0), (33, 1.045), (38, 1.0), (GB - i, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 6 - i, .1, (0, 0, 0), (0, 0, 50)))
one = {GA - 2: .2, GA + 3: 1.1, GA + 6: 1.0, 31: 1.0, 32: .02, 34: .9, 35: .9, 36: .02, 38: 1.0, 40: 1.0, 41: .02, 44: 1.05, GB - 2: 1.0, GB + 2: .02}
show(K, 'fx_lone', *[(f, v) for f, v in sorted(one.items())])
show(K, 'fx_spark', (30, .2), (32, 1.25), (36, .5), (40, 0))
m.play('defend', DEF, {12: SHUT, 29: SHUT, 33: PUSHED, 40: SHUT, GB: SHUT}, K, live({0: beside, 2: beside, GA: orbit, GB: orbit, 63: beside, DEF: beside}, {0: 1, 12: .7, 33: 1.7, 42: .8, DEF: 1}), step=1, guard=(GA, GB))

# the entrance: three lamps count down on the runway; the engines fire, she shoots up in one turn, brakes with open wings, and the drones fall in
SUM, GO = 63, 21


def crouch(deep=0.0):
    p = m.fight(1, .92 + deep, .80, 12, 30, (0, .1)); p['head'] = (-26, 0, 2)
    return fists(p, (.75, -.35, 3.35), (-.85, .15, 3.35), (.8, .8, .3), (-.8, .8, .3), (.9, .1, .2), (-.9, .1, .2))


C0_, C1_ = crouch(), crouch(.06)
SHOOT = fists(hover(2.35, 0, -6, 0, ((.20, .15, 1.95), (-.20, .30, 2.15)), (0, 0)), (.75, -.35, 5.45), (-.80, -.25, 5.45), (.8, .9, -.2), (-.8, .9, -.2), (.9, .1, .2), (-.9, .1, .2))
BRAKE = fists(hover(2.05, 10, -14, 0, ((.34, -.55, 2.05), (-.40, -.35, 3.35)), (0, .25)), (2.00, -.95, 7.35), (-2.05, -.75, 7.25), (.6, .8, -1), (-.6, .8, -1), (.4, .2, 1), (-.4, .2, 1))
K = wings({}, {0: (64, 62), GO - 2: (70, 68), GO + 6: (66, 60), GO + 14: (-16, -10), GO + 22: (-10, -6), SUM: (0, 0)})
for e in ('eye.L', 'eye.R'):
    for f, v in ((0, .04), (13, .04), (17, 1.3), (30, 1), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_way', (0, (1, .05, 1)), (5, (1, 1, 1)), (GO + 3, (1, 1, 1)), (GO + 9, (.05, 1, 1)))
for i in range(3):
    show(K, f'fx_go{i}', (3 + 5 * i, .3), (5 + 5 * i, 1.35), (8 + 5 * i, 1.0), (GO + 1, 1.0), (GO + 5, 0))
show(K, 'fx_blast', (GO, .2), (GO + 6, 1.2), (GO + 11, 1.6), (GO + 14, 0))
at_ = tuple(A(0, -.35, 2.05) - END)
show(K, 'fx_ring0', (GO + 13, .2, at_), (GO + 18, 1.05, at_), (GO + 23, 1.35, at_), (GO + 26, 0, at_))
show(K, 'fx_star', (GO + 12, .15, at_), (GO + 15, .70, at_), (GO + 21, 0, at_))


def twirl(a, f):
    """One full turn about her own axis on the way up."""
    w = float(pchip([0, GO, GO + 13, SUM], [0, 0, 360, 360], float(f)))
    if 1e-3 < w < 359.9:
        R = Matrix.Rotation(math.radians(w), 4, 'Z'); M_ = R @ a.d('hips'); a.put('hips', R @ a.at('hips', m.bones['hips'][0]), M_.to_quaternion())


away = lambda i, f: (A(0, .55, 1.0) + A((.35, -.35, 0)[i], 0, (0, 0, .3)[i]), (0, -1, 0))
def climb(i, f):
    w = 2 * pi * i / 3 + f * .30
    return A(.85 * sin(w), -.85 * cos(w), 1.9), (sin(w), -cos(w), 0)


m.play('summon', SUM, {0: C0_, 13: C0_, GO - 1: C1_, GO + 6: SHOOT, GO + 14: BRAKE, GO + 23: BRAKE, SUM: READY}, K,
       live({0: away, GO + 4: away, GO + 14: climb, GO + 22: climb, SUM - 4: beside, SUM: beside}, {0: .04, 9: .04, 14: .5, GO - 1: .8, GO + 1: 2.6, GO + 10: 2.4, GO + 16: 1.2, SUM: 1}, twirl), step=1)

CARD = dict(clip='idle', frame=0, yaw=16, pitch=-8, zoom=1.30, shift=(.030, -.012))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 14, 4), ('body', 165, 8), ('head', 12, 3), ('chest', 10, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .38, soft=1)
