"""Arcanthe, Mistress of Both Moons: Kaleida's divided dress and Vesper's eclipse in one body. A tall mage whose robe is night on her right and day on her
left, the lining always the other way round. A mask split in black and white, a crown like a moon lying on its back, sleeves like wings, two crescent
blades that circle her, and behind the head the gold ring of the fused, broken into two halves.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk
from mathutils.bvhtree import BVHTree as _BVH

DRAFT = '--draft' in sys.argv


class Mage(Human):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)

    def _dress(s):
        """The cap and the mask are cut from a fine surface; most of it is a smooth dome that needs far fewer triangles."""
        n0 = len(s.parts)
        super()._dress()
        for f in s._forms:
            f._dress()
        for p in s.parts[n0:]:
            n = sum(len(x) - 2 for x in p.f)
            if p.w[0] == 'map' and set(p.w[1]) == {'head'} and n > 2500:
                p.decimate(int(n * .40)); p.rigid('head')


m = Mage('arcanthe', 'Arcanthe, Mistress of Both Moons', H=3.12, heads=7.8, build='f', attribute='DARK', type='Spellcaster', level=8, atk=2700, defense=2700,
         range='ranged', deck='Magician', role='fusion', accent='#c9a4ff',
         lore='Two magi asked the same sky for a name, and it had only one left to give. '
              'She keeps the night in her right sleeve and the day in her left, and has never yet confused them.')
m.budget = 120000
U, P_ = m.U, m.P
N0, N1, N2, N3 = '#160a38', '#2f1870', '#5230a8', '#8d6ae0'              # the night, on her right
D0, D1, D2, D3 = '#8b70d2', '#b9a3ec', '#e6dcfb', '#fdfaff'              # the day, on her left
G0, G1, G2 = '#a8761c', '#f2c14e', '#ffe39a'
INK = '#1b1036'
MOON, SUN = '#d9ccff', '#ffd98a'
GMN, GSN = 'glow:#c4b0ff', 'glow:#ffcf6e'
NIGHT, DAY = (N0, N1, N2, N3), (D0, D1, D2, D3)
side_ = lambda q: DAY if q > 0 else NIGHT                                # her left is the day

m.hands(left=34, right=34, spread=.35)
m.shell(lambda c: lo(c.headless, 140.4 - c.z, c.z - 135), .006, INK, None, mat='skin', relax=1)      # only the neck: everything else is covered
m.shoes('#2a1a5c', INK)
for p in m.parts:
    if len(p.f) > 1200 and p.w[0] == 'skin':                             # they hardly show under the robe
        p.decimate(800)

# ================================================================ helpers
arcp = lambda cx, cy, r, a0, a1, n=12, ry=None: [(cx + r * cos(math.radians(a)), cy + (ry or r) * sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
astro = lambda r, n=32, e=2.4: np.array([(r * np.sign(cos(x)) * abs(cos(x)) ** e, r * np.sign(sin(x)) * abs(sin(x)) ** e) for x in np.linspace(0, 2 * pi, n, endpoint=False)])
_flat0 = flat


def flat(*a, **kw):
    g = _flat0(*a, **kw)
    g.sharp = 180
    return g


def gem(p, n, r, col, bone, up=None, tall=1.0, rim=True):
    """A round stone in a rolled gold ring."""
    R = r * U
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    if rim:
        m.add(ring(R * 1.12, R * .24, 28, 8, sharp=180).scale(1, tall, 1).aim(p + n * R * .06, n, up).paint(G1).use('metal'), bone)
    g = ball((R, R * tall, R * .62), 22, 11).grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .5)), 'y')
    m.add(g.aim(p, n, up).use('bone'), bone)


def line(S, pts, off=.03, r=.009, col=G1, back=False, mirror=False, ends=.25, n=None, mat='metal', bone=None):
    """Fine raised line work on the body or a head cover, thin at both ends. pts in cm as seen from the front."""
    Q = spline(np.array([(x, 0, z) for x, z in pts], float), 10)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = n or int(np.clip(d[-1] * 1.7, 14, 60))
    Q = np.stack([np.interp(np.linspace(0, d[-1], n), d, Q[:, i]) for i in range(3)], 1)
    for sx in ((1, -1) if mirror else (1,)):
        h = [S.spot(sx * x + .017, z + .011, back) for x, _, z in Q]
        h = [x for x in h if x is not None]
        if len(h) < 6:
            print('  a line misses the surface', pts[0]); continue
        P, N, Wt = (np.array([x[i] for x in h]) for i in range(3))
        for _ in range(3):
            P[1:-1] += ((P[:-2] + P[2:]) / 2 - P[1:-1]) * .5; N[1:-1] += ((N[:-2] + N[2:]) / 2 - N[1:-1]) * .7
        k = np.linspace(0, 1, len(P))
        g = cord(P + N * off * U, N, r * U * np.minimum(1, ends + 5 * np.minimum(k, 1 - k)), .8, False, Wt, col, 6, mat)
        m.add(g, bone) if bone else m._put(g, g.cordw)


def cloth_(g):
    """A garment that can be embroidered: its surface, its weights, its nearest points."""
    t = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        t.insert(v, i)
    t.balance()
    return _BVH.FromPolygons([tuple(v) for v in g.v], g.f), {k: np.broadcast_to(v, len(g.v)) for k, v in g.w[1].items()}, t


def stitch(on, a0, z0, pts, r, off=.008, closed=False, col=G1, sides=5, mat='metal', solid=False):
    """Embroidery on hanging cloth: pts (across, up) in heads round the angle a0 at the height z0 (heads above the ground)."""
    P, N, I = [], [], []
    sb, sw, st = on
    r_, t_ = A(sin(a0), -cos(a0), 0), A(cos(a0), sin(a0), 0)
    for x, y in pts:
        o = A(0, P_['hips'][1], (z0 + y) * U) + t_ * x * U
        h_, n_, _, _ = sb.ray_cast(Vector(o + r_ * 2.6 * U), Vector(-r_))
        if h_ is None or (np.array(h_) - o) @ r_ < .15 * U:
            continue
        n_ = np.array(n_); n_ = n_ if n_ @ r_ > 0 else -n_
        P.append(np.array(h_)); N.append(n_); I.append(st.find(h_)[1])
    if len(P) < 5:
        print('  a line misses the cloth', a0, z0); return
    P, N, I = np.array(P), np.array(N), np.array(I)
    for _ in range(3):
        N[1:-1] = (N[:-2] + N[1:-1] + N[2:]) / 3
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    k_ = np.linspace(0, 1, len(P))
    if solid:                                                            # a filled shape: a thin pillow
        c0 = P.mean(0); n0 = unit(N.mean(0)); k = len(P)
        R = [P - N * .004 * U, P + N * off * U, c0 + (P - c0) * .55 + n0 * (off + .012) * U]
        g = _hk._stitch(R, True, 180); J = np.concatenate([np.tile(I, 3), [st.find(c0)[1]] * 2])
        g.paint(col).use(mat)
    else:
        g = cord(P + N * off * U, N, r * U * (1 if closed else np.minimum(1, .35 + 5 * np.minimum(k_, 1 - k_))), .8, closed, None, col, sides, mat)
        J = np.repeat(I, sides)
        J = J if closed else np.concatenate([J, I[[0, -1]]])
    g.w = ('map', {k: v[J] for k, v in sw.items()}, 0)
    m.add(g)


def tendril(cx, cy, R0, tn, fl, coils=1.2, tail=1.5, n=16):
    b_ = np.linspace(0, 2 * pi * coils, n); rr_ = R0 * (.10 + .90 * (b_ / b_[-1]) ** 1.2); an = math.radians(tn) + fl * (b_ - b_[-1])
    P = [(cx + r * cos(w), cy + r * sin(w)) for r, w in zip(rr_, an)]
    e, d, o = np.array(P[-1]), np.array([-sin(an[-1]), cos(an[-1])]) * fl, np.array([cos(an[-1]), sin(an[-1])])
    return P + [tuple(e + d * R0 * k + o * R0 * .4 * k * k) for k in np.linspace(.3, tail, 5)]


def moonp(r, phase, n=11, flip=1):
    """Outline of a phase of the moon: phase 1 full, 0 half, -.6 a crescent."""
    a = np.linspace(-pi / 2, pi / 2, n)
    return [(flip * r * cos(x), r * sin(x)) for x in a] + [(-flip * r * phase * cos(x), r * sin(x)) for x in a[::-1]][1:-1]


# ================================================================ head: a mask of two colours, lit eyes, a cap, the lying moon as a crown
HC = m.HC
MF = Form(m, _hk._helm_shape(m, keel=.050, muzzle=.034, wide=.92, brow=.014, top=.54, jaw=.38), 132, 76)
kf = U / 22.16
SL = .42
ez = lambda c: 151.7 + SL * (c.ax - 4.4)
hole = lambda c: (np.sqrt(((c.ax - 4.4) / 2.75) ** 2 + ((c.z - ez(c)) / 1.20) ** 2) - 1) * 1.5
for q, (c0, c1, c2) in ((1, ('#b3a2dc', '#f1ebff', '#ffffff')), (-1, ('#0c0620', '#1d1140', '#3a2670'))):
    MF.shell(lambda c, q=q: lo(hole(c), (1.16 - c.aa) * 9, c.z - 139.6 - .10 * c.ax ** 1.3, 162.5 - c.z, q * c.x + .02), .020,
             lambda c, c0=c0, c1=c1, c2=c2: ramp([(0, c0), (.45, c1), (1, c2)], (c.z - 139) / 19), None, mat='bone', relax=1)
g = rings([m.skull(np.linspace(-pi, pi, 36, endpoint=False), e, -.012 * U) for e in np.linspace(-1.35, 1.35, 18)], True)
m.add(g.paint('#07040f').use('cloth').surface('smooth', 0, 0), 'head')


def onmask(x, z, lift=.03):
    h = [MF.spot(float(a) + .003, float(b) + .002) for a, b in zip(np.ravel(x), np.ravel(z))]
    h = [q for q in h if q is not None]
    P, N = np.array([q[0] for q in h]), np.array([q[1] for q in h])
    return P + N * lift * U, N


for q in (1, -1):                                                         # a fine rim of gold round each eye, and the seam between night and day
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    x = 4.4 + 2.80 * cos(t); z = 151.7 + SL * (x - 4.4) + 1.24 * sin(t)
    P, N = onmask(q * x, z, .024)
    m.add(cord(P, N, .0105 * U, .9, True, None, G1, 7), 'head')
P, N = onmask(np.zeros(34), np.linspace(140.6, 160.5, 34), .022)
m.add(cord(P, N, .0115 * U, .9, False, None, G1, 7), 'head')
for q, n, col, gl in ((1, '.L', '#ffcf6e', GSN), (-1, '.R', '#cdbcff', GMN)):       # the eye of the day and the eye of the night
    x, z, w, h = .198, -.056, .112, .044
    f = lambda a, b: m.on_face(a / U, b / U)
    c = m.on_face(q * x, z)
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 26, endpoint=False)
    ex, e_ = cos(t) * w, np.where(sin(t) > 0, .70, 1.0) * sin(t) * h * (1 - .45 * cos(t))
    for k, cc, l in ((1.0, tuple(mix(col, '#000000', .30)), .030), (.86, col, .040), (.45, tuple(mix(col, '#ffffff', .8)), .050)):
        o = np.stack([(q * (x + ex * k)), z + e_ * k + SL * ex * k], 1) * U
        m.add(onto(flat(o, .006 * U, .004 * U), f, l * U).paint(cc).use(gl if k > .5 else 'glow:#ffffff'), 'eye' + n)
for n_ in ('mouth', 'shout'):
    m.bone(n_, m.on_face(0, -.3), m.on_face(0, -.3) + A(0, 0, .08 * U), 'head')


def inlay(pts, w, col, lift=.022, mat='metal', n=24, fat=.45):
    """A brush line on the mask, [(t, half width in cm)]."""
    q = spline(np.array([(x, z, 0) for x, z in pts], float), 10)
    q = q[np.linspace(0, len(q) - 1, n).astype(int)]
    P, N = onmask(q[:, 0], q[:, 1], lift)
    ww = np.interp(np.linspace(0, 1, len(P)), [a for a, _ in w], [b for _, b in w])
    m.add(cord(P, N, np.maximum(ww, .05) * kf, fat, False, None, col, 8, mat), 'head')


for q, dk in ((1, N1), (-1, D1)):                                        # each side wears the colour of the other
    inlay([(q * 1.2, 153.6), (q * 3.2, 154.6), (q * 5.6, 156.2), (q * 7.4, 158.2)], [(0, .05), (.4, .34), (1, .05)], dk, mat='bone')          # brow
    inlay([(q * 4.4, 149.2), (q * 4.2, 147.0), (q * 3.6, 144.6)], [(0, .05), (.35, .55), (1, .04)], dk, mat='bone', n=16)                  # the long tear of the harlequin
    inlay([(q * .7, 145.4), (q * 1.7, 145.25), (q * 2.7, 145.7)], [(0, .12), (.4, .22), (1, .04)], dk, mat='bone', n=12)                       # a closed, calm mouth
# the cap over the skull, in the same two halves
CF = Form(m, _hk._helm_shape(m, keel=.02, muzzle=.0, wide=1.06, brow=.03, top=.60, jaw=.10), 96, 56)
for q in (1, -1):
    cc = side_(q)
    CF.shell(lambda c, q=q: lo(hi((c.aa - 1.10) * 9, c.z - 158.6 + .10 * c.ax), c.z - 143.5 + 2.2 * np.minimum(c.aa - 1.1, 1.0), q * c.x + .02), .045,
             lambda c, cc=cc: ramp([(0, cc[0]), (.5, cc[1]), (1, cc[2])], (c.z - 143) / 23), G1, mat='bone', trim_r=.012, relax=2)
# the crown: two horns of the lying moon, night and day
for q in (1, -1):
    cc = side_(q)
    P = spline(HC + A(1, 1, 1) * U * np.array([(q * .18, -.30, .36), (q * .46, -.20, .44), (q * .84, -.06, .70), (q * 1.02, .06, 1.12), (q * .92, .12, 1.52), (q * .66, .12, 1.80)]), 7)
    e_ = np.linspace(0, 1, 28); e_ = 1 - (1 - e_) ** 1.35
    P = np.stack([np.interp(e_, np.linspace(0, 1, len(P)), P[:, x]) for x in range(3)], 1)
    w = U * pchip((0, .18, .45, .75, .93, 1), (.10, .185, .205, .120, .045, .010), e_)
    N = np.tile(A(0, -1, .12), (len(P), 1))
    g = sweep(P, N, w, np.minimum(.075 * U, w * .55), 0, 16, .03 * U * np.minimum(1, w / (.1 * U)))
    g.col[:, :3] = ramp([(0, cc[1]), (.5, cc[2]), (1, cc[3])], g.t) if q > 0 else ramp([(0, N0), (.5, N1), (1, N2)], g.t)
    m.add(g.use('bone'), 'head')
    k = (len(g.v) - 2) // 16
    G = g.v[:k * 16].reshape(k, 16, 3)
    for j in (0, 8):
        m.add(cord(G[:, j], N, .016 * U * np.minimum(1, 1.15 - e_), .9, False, None, G1, 6), 'head')
    s_ = np.linspace(.16, .82, 6)                                        # stars on the night, rays on the day
    for i, t in enumerate(s_):
        p = np.array([np.interp(t, e_, P[:, x]) for x in range(3)])
        th = np.interp(t, e_, np.minimum(.075 * U, w * .55)) + .03 * U
        if i % 2 == (q < 0):
            r = U * (.060 - .035 * t)
            for sy in (-1, 1):
                m.add(flat(astro(r, 16, 2.0), .010 * U, .008 * U, 2).rot(0, 0, 0 if sy < 0 else 180).move(*(p + A(0, sy * (th - .006 * U), 0))).paint(G1 if q > 0 else MOON).use('metal' if q > 0 else 'bone'), 'head')
        else:
            for sy in (-1, 1):
                m.add(ball((.020 * U, .012 * U, .020 * U), 10, 6).move(*(p + A(0, sy * th, 0))).paint(G1).use('metal'), 'head')
# the full moon on her brow, half dark, half bright
p = CF.spot(0.01, 160.0)
bm, bn = p[0] + p[1] * .10 * U, unit(p[1] + A(0, -.6, 0))
m.add(ring(.150 * U, .024 * U, 36, 8, sharp=180).aim(bm, bn).paint(G1).use('metal'), 'head')
g = ball((.142 * U, .142 * U, .07 * U), 28, 14)
g.col[:, :3] = np.where(g.v[:, :1] < 0, 1, 0) * np.array(rgb(SUN)) + np.where(g.v[:, :1] >= 0, 1, 0) * np.array(rgb(N1))
xs = np.sign((g.copy().aim(bm, bn).v - bm)[:, 0]); g.col[:, :3] = np.where(xs[:, None] >= 0, rgb('#ffe9b8'), rgb(N1))
m.add(g.aim(bm, bn).use('bone'), 'head')
# hair: two long tails that fall behind the shoulders, white from the night, dark from the day
m.HAIRC = None
for q, hc in ((1, ('#1a0d40', '#3d2387', '#8a68de')), (-1, ('#9d8fc4', '#ddd3f5', '#ffffff'))):
    o = HC + A(q * .26, .40, -.02) * U
    hp = np.array([o, o + A(q * .10, .22, -.22) * U, o + A(q * .16, .30, -.80) * U, o + A(q * .20, .30, -1.55) * U, o + A(q * .30, .44, -2.35) * U, o + A(q * .36, .66, -3.05) * U])
    f_ = spline(hp, 10)
    C_ = m.chain('hair' + ('L' if q > 0 else 'R'), [f_[0], f_[len(f_) // 4], f_[len(f_) * 3 // 5], f_[-1]], 'head')
    m.soft.append(dict(bones=C_, w=.42, amp=2.2, phase=len(m.soft)))
    for g in bundle(spline(hp, 5), A(1, 0, .02), .21 * U, hc, 5, 5 + q, .7, .05 * U, .12, 3):
        m._hang(g, C_, hp)
    m.add(ring(.155 * U, .038 * U, 26, 8, sharp=180).aim(o + A(q * .05, .10, -.08) * U, A(q * .2, .6, -.6)).paint(G1).use('metal'), 'head')

# ================================================================ body: bodice in halves, collar, mantle
m.gorget((N1, N2), 1, trim=None, high=140.0, point=0)
for z_, r_ in ((140.1, .275), (135.5, .415)):                             # its rolled edges
    a = np.linspace(0, 2 * pi, 44, endpoint=False)
    R_ = np.stack([r_ * 1.12 * sin(a) * U, m.P['neck'][1] + .01 * U - r_ * .92 * cos(a) * U, np.full(44, m.M(A(0, 0, z_ / 100))[2])], 1)
    m.add(cord(R_, np.stack([sin(a), -cos(a), 0 * a + .2], 1), .016 * U, 1, True, None, G1), 'neck')
for q in (1, -1):
    cc = side_(q)
    m.shell(lambda c, q=q: lo(c.z - 97, 134 - c.z, c.trunk + 2, q * c.x + .02), .020, lambda c, cc=cc: ramp([(0, cc[0]), (.5, cc[1]), (1, cc[2])], (c.z - 96) / 38), None, mat='cloth', relax=10)
    m.shell(lambda c, q=q: lo(q * c.x - .9, c.z - 105.5 + .5 * c.ax * (c.y < 0), 127.0 + .10 * c.ax - c.z, c.trunk + 1, 13.0 - c.ax), .074, lambda c, cc=cc: ramp([(0, cc[1]), (1, cc[3])], (c.z - 104) / 24), G1, mat='bone', relax=12, trim_r=.012)
    m.shell(lambda c, q=q: lo((.72 - c.fo) * 24 + 30 * (c.arm < -2), c.arm + 2, q * c.x), .026, lambda c, cc=cc: ramp([(0, cc[2]), (1, cc[0])], c.ar * 1.3), None, mat='cloth', relax=8, lift=lambda c: .02)
    m.shell(lambda c, q=q: lo((c.fo - .50) * 24, (1.00 - c.fo) * 24, c.arm, q * c.x), .044, lambda c, cc=cc: ramp([(0, cc[3]), (1, cc[1])], (c.fo - .4) / .6), G1, mat='bone', relax=5, trim_r=.010)
    m.shell(lambda c, q=q: lo(c.hand, (c.fo - .96) * 24, q * c.x), .012, lambda c, q=q: ramp([(0, '#24143f' if q < 0 else D1), (1, N2 if q < 0 else D3)], 1.9 - c.fo), None, mat='skin', relax=1)
    for k, dz in enumerate((0, -3.0)):                                    # two lines that follow the ribs
        line(m, [(q * (3.2 + .2 * k), 109.6 + dz), (q * 5.6, 109.9 + dz), (q * 8.0, 111.6 + dz), (q * 9.8, 114.8 + dz)], off=.100, r=.011 - .003 * k)
# harlequin stones down the middle
for i, z in enumerate((121.5, 115.5, 110.0)):
    p, n, w = m.spot(.02, z)
    o = [(0, -.105), (.066, 0), (0, .105), (-.066, 0)]
    o = spline(np.array(o + o[:1]) * U * (1.12 - .14 * i), 5)[:-1]
    g = flat(o, .030 * U, .030 * U, 3).rot(-90, 0, 0)
    pp = p + n * .070 * U
    g.col[:, :3] = np.where(g.v[:, :1] >= 0, rgb('#ffdf9a'), rgb('#6d49d6'))
    m.stick(g.use('bone'), (pp, n, w))
    c = cord(np.stack([o[:, 0], o[:, 1], 0 * o[:, 0]], 1), UP, .013 * U, 1, True, None, G1)
    m.stick(c, (pp + n * .010 * U, n, w))
# the mantle: on each shoulder one great shell that rises like a wing tip, and a lower one under it
for q in (1, -1):
    cc, n_ = side_(q), '.L' if q > 0 else '.R'
    s0 = P_['shoulder'] * [q, 1, 1]
    for k, (dx, L, W, bend, el, lift) in enumerate(((.0, 1.02, .80, 34, -.10, .13), (-.22, 1.30, .98, -30, .22, .24))):
        d = unit(A(q * 1, .06, el))
        o = s0 + A(q * (dx - .30), .0, lift) * U
        t_, w_ = _hk.bud(18, .50, .50, .48)
        g = petal(o, d, A(0, 0, 1), L * U, W * U, bend, (t_, w_), .034 * U, -.30, 22, 0, .02 * U)
        tone(g, [(0, cc[0]), (.45, cc[1] if q > 0 else N1), (1, cc[3] if k else cc[2])], side_(-q)[1])
        m.add(g.use('bone'), 'chest' if k else 'upper' + n_)
        kk = (len(g.v) - 2) // 22
        G = g.v[:kk * 22].reshape(kk, 22, 3)
        E = np.vstack([G[:-1, 0], G[-1:].mean(1), G[:-1, 11][::-1]])
        m.add(cord(E, UP, .016 * U, .9, False, None, G1, 6), 'chest' if k else 'upper' + n_)
        if k:                                                            # engraved: a crescent and rays that follow the shell
            top = G[:, 6]
            ii = np.arange(3, kk - 3)
            for j in (3, 5, 7):
                m.add(cord(G[ii, j] + UP * .004 * U, UP, .0080 * U * np.minimum(1, .3 + 4 * np.minimum(np.linspace(0, 1, len(ii)), 1 - np.linspace(0, 1, len(ii)))), .8, False, None, G1, 5), 'chest')
    gem(s0 + A(q * -.12, -.17, .32) * U, A(q * .15, -.75, .65), .085, SUN if q > 0 else '#a58cff', 'chest')

# ================================================================ robe: a gown within a robe, day under night and night under day
NB = 12


def recolour(g, inside):
    """Night on her right, day on her left, sharp down the middle."""
    v = g.v[:, 0]
    c = g.col[:, :3].copy()
    lum = c.mean(1); lum = (lum - lum.min()) / (np.ptp(lum) + 1e-9)
    return v, lum


def robe(z0, length, flare, gap, pleats, off, deep, prefix, swap, seg, inside, hem=None, trim=G1):
    """One skirt of the kit, coloured in two halves; swap = the other way round. -> what stitch() needs"""
    n0 = len(m.parts)
    m.skirt(z0, length, flare, gap=gap, pleats=pleats, col=('#000000', '#ffffff'), inside='#ff0000', off=off, deep=deep, nb=NB, seg=seg, hem=hem, prefix=prefix, trim=trim, line=prefix == 'sk')
    g = next(p for p in m.parts[n0:] if p.mat == 'cloth')
    inner = (g.col[:, 0] > .5) & (g.col[:, 1] < .2)
    lum = g.col[:, 1].copy()
    lum = np.clip(lum, 0, 1) ** .6
    left = g.v[:, 0] > 0
    if swap:
        left = ~left
    zz = g.v[:, 2]; zt = np.clip((zz - zz.min()) / np.ptp(zz), 0, 1)
    dn = ramp([(0, N0), (.5, N1), (1, N2)], np.clip(.12 + .55 * lum + .30 * zt, 0, 1))
    dd = ramp([(0, D0), (.5, D1), (1, D2)], np.clip(.18 + .62 * lum + .15 * (1 - zt), 0, 1))
    g.col[:, :3] = np.where(left[:, None], dd, dn)
    if inside:
        g.col[inner, :3] = np.where(left[inner][:, None], np.array(rgb(N1)), np.array(rgb(D1)))
    n = seg if gap <= 0 else len(g.v) // 27                               # night meets day in a clean line: the cell between them is made narrow
    n = next(k for k in range(20, 140) if len(g.v) % k == 0 and len(g.v) // k == 27)
    V = g.v[:27 * n].reshape(27, n, 3); L_ = left.reshape(27, n)
    for j in range(n if gap <= 0 else n - 1):
        j2 = (j + 1) % n
        if L_[13, j] != L_[13, j2]:
            a_, b_ = (j, j2) if abs(V[13, j, 0]) < abs(V[13, j2, 0]) else (j2, j)
            V[:, b_] = V[:, a_] + (V[:, b_] - V[:, a_]) * .10
    g.v = V.reshape(-1, 3)
    return cloth_(next(p for p in m.parts[n0:] if p.mat == 'cloth'))


gown = robe(101, 4.60, 1.05, 0, 9, .045, .050, 'gn', True, 66, False)
stitch(gown, 0, 0, [(0, y) for y in np.linspace(.35, 4.4, 26)], .014, sides=6)
over = robe(102, 4.52, 1.75, 1.75, 8, .085, .075, 'sk', False, 89, True, hem=lambda a: .97 + .06 * float(smoothstep(abs(a), 1.6, 3.0)))
# a seam of gold where night meets day, behind; and a long train panel over it
sun_ = lambda u, q: 0 * u
m.panel(pi, 101.5, 4.05, .74, (N1, N2), inside=D1, off=.16, flare=1.62, tip=.6)
_back = cloth_(next(p for p in m.parts[::-1] if p.mat == 'cloth'))
m.panel(0, 100.8, 3.75, .60, (N1, N2), inside=D1, off=.13, flare=1.32, tip=.7)
_front = cloth_(next(p for p in m.parts[::-1] if p.mat == 'cloth'))
m.belt(101.6, .15, .085, INK, tilt=0, thick=.036)
bk = m.torso(np.zeros(1), 101.6, np.array([.15 * U]))[0]
gem(bk, FRONT, .135, '#ffd98a', 'hips')

# embroidery: moons on the panels, stars over the night, a sun over the day
for z, ph, r, fl in ((4.05, -.55, .105, 1), (3.62, .0, .120, 1), (3.12, 1.0, .150, 1), (2.60, .0, .120, -1), (2.18, -.55, .105, -1)):
    stitch(_front, 0, z, moonp(r, ph, 9, fl), .01, off=.012, solid=True, col=G2)
for z, ph, r, fl in ((3.75, -.55, .13, 1), (3.10, .0, .15, 1), (2.35, 1.0, .20, 1), (1.55, .0, .15, -1), (1.0, -.55, .13, -1)):
    stitch(_back, pi, z, moonp(r, ph, 9, fl), .01, off=.012, solid=True, col=G2)
stitch(_back, pi, 2.35, arcp(0, 0, .28, 100, 260, 14), .013); stitch(_back, pi, 2.35, arcp(0, 0, .28, -80, 80, 14), .013)      # the broken ring
for a0 in (-1.25, -2.30):                                                # the night: a chart of stars
    N_ = [(-.36, .10), (-.12, .42), (.18, .20), (.40, .62), (.05, .92), (-.30, .80), (.22, -.22)]
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (2, 6)):
        p, q = np.array(N_[i]), np.array(N_[j])
        stitch(over, a0, 1.10, [p + (q - p) * t for t in np.linspace(.16, .84, 6)], .0085, col=MOON, mat='bone')
    for i, (x, y) in enumerate(N_):
        stitch(over, a0, 1.10, astro(.115 if i in (1, 3) else .070, 16, 2.0) + [x, y], .01, off=.012, solid=True, col=D2 if i in (1, 3) else G2, mat='bone' if i in (1, 3) else 'metal')
for a0 in (1.25, 2.30):                                                  # the day: a sun with long rays
    stitch(over, a0, 1.45, arcp(0, 0, .19, 0, 342, 20), .016, closed=True)
    stitch(over, a0, 1.45, moonp(.105, 1.0, 9), .01, off=.012, solid=True, col=G1)
    for i in range(12):
        b = 2 * pi * i / 12
        r1 = .52 if i % 2 == 0 else .38
        stitch(over, a0, 1.45, [(r * cos(b), r * sin(b)) for r in np.linspace(.25, r1, 6)], .013 if i % 2 == 0 else .010)

# ================================================================ sleeves like wings: cloth that hangs from the forearm, on bones that always look for the ground
SLV = {}
for q in (1, -1):
    n_, cc, oc = '.L' if q > 0 else '.R', side_(q), side_(-q)
    sh, el, wr = (P_[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist'))
    d = unit(wr - el)
    v = unit(-UP - d * (-UP @ d)); w = np.cross(d, v)                      # along the arm, down, across
    AX = np.array([sh * .52 + el * .48, el * .96 + sh * .04, wr + d * .20 * np.linalg.norm(wr - el)])
    S_ = np.linspace(0, 1, 15); SE = .40                                  # SE: where the elbow lies
    axis = lambda s: np.array([np.interp(s, (0, SE, 1), AX[:, x]) for x in range(3)])
    drop = lambda s: U * (.17 + 2.75 * s ** 1.45)
    rad = lambda s: U * (.200 + .055 * s)
    aa = np.linspace(0, 2 * pi, 44, endpoint=False)

    def ringp(s, o=0.0, k=1.0):
        """The sleeve is a drop: round over the arm, long below, a little open to the front."""
        ca, sa = cos(aa), sin(aa)
        dn = np.where(ca > 0, drop(s), rad(s))
        wd = rad(s) * (np.where(ca > 0, 1 - .66 * np.abs(ca) ** 1.6, 1))
        sw = .30 * U * s * np.maximum(ca, 0) ** 2                         # the long point swings outwards
        wave = .035 * U * s * sin(aa * 6) * np.maximum(ca, 0)
        return (axis(s) + np.outer((dn + o) * ca * k, v) + np.outer((wd + o) * np.sign(sa) * np.abs(sa) ** .85 + wave, w) + np.outer(sw, d))
    rows = [ringp(s, .012 * U) for s in S_] + [ringp(s, -.012 * U) for s in S_[::-1]]
    g = _hk._stitch(rows, False, 180)
    ss = np.repeat(np.concatenate([S_, S_[::-1]]), 44)
    ca = np.tile(cos(aa), 30)
    out_ = np.arange(len(g.v)) < 15 * 44
    dd = np.clip(ca, 0, 1) * drop(ss) / drop(1.0)
    fold = .5 + .5 * sin(np.tile(aa, 30) * 6)
    g.col[:, :3] = ramp([(0, cc[0]), (.5, cc[1]), (1, cc[2])], np.clip(.25 + .28 * fold + .50 * (1 - dd) * (1 if q > 0 else .8), 0, 1))
    g.col[~out_, :3] = rgb(oc[1])
    B = []
    for i, s in enumerate((.34, .68, 1.0)):
        o = axis(s)
        b = m.bone(f'sl{i}' + n_, o + v * .12 * U, o + v * (.12 * U + drop(s) * .45), ('fore' if i else 'upper') + n_)
        b2 = m.bone(f'sl{i}b' + n_, o + v * (.12 * U + drop(s) * .45), o + v * drop(s) * .98, b)
        B.append((b, b2))
        m.soft.append(dict(bones=[b, b2], w=.40, gain=.8, amp=1.6, phase=q + i * .7, axis=tuple(d), most=34))

    def slw(ss, dd_):
        """Weights: the arm above, the hanging bones below; dd_ = drop below the arm in metres."""
        k1, k2 = smoothstep(ss, .34, .68), smoothstep(ss, .68, 1.0)
        dr = drop(ss)
        f = np.clip(dd_ / dr, 0, 1) * smoothstep(dr, .22 * U, .8 * U)
        u, u2 = smoothstep(f, .05, .34), smoothstep(f, .38, .72)
        el_ = smoothstep(ss, SE + .08, SE - .08)                          # the first part belongs to the upper arm
        out = {'upper' + n_: (1 - u) * el_, 'fore' + n_: (1 - u) * (1 - el_)}
        for (b, b2), k in zip(B, (1 - k1, k1 * (1 - k2), k2)):
            out[b], out[b2] = u * (1 - u2) * k, u * u2 * k
        return out
    below = lambda p, ss: np.maximum(((p - np.stack([np.interp(ss, (0, SE, 1), AX[:, x]) for x in range(3)], 1)) @ v), 0)
    g.w = ('map', slw(ss, below(g.v, ss)), 0)
    m.add(g.use('cloth'))
    for s, r, o in ((1.0, .018, 0), (.93, .008, .014)):
        R_ = ringp(s, o * U)
        c = cord(R_, R_ - axis(s), r * U, 1, True, None, G1, 6)
        c.w = ('map', slw(np.full(len(c.v), s), below(c.v, np.full(len(c.v), s))), 0)
        m.add(c)
    SLV[q] = (d, v, w, B)
    # signs along the hem: moons on the night, small suns on the day, on both faces of the sleeve
    gs = cloth_(m.parts[[i for i, p in enumerate(m.parts) if p.mat == 'cloth'][-1]])
    for sd in (1, -1):
        for i, (s, f, r) in enumerate(((.78, .28, .095), (.80, .52, .125), (.83, .77, .095))):
            o = axis(s) + v * drop(s) * f + d * .30 * U * s * f ** 2
            pts = moonp(r * U, (-.5, 1.0, -.5)[i], 8, 1 if i < 2 else -1) if q < 0 else astro(r * U * 1.25, 16, 1.8)
            Q, NN, I = [], [], []
            for x, y in pts:
                h_, n0, _, _ = gs[0].ray_cast(Vector(o + d * x - v * y + w * sd * 1.2 * U), Vector(-w * sd))
                if h_ is None:
                    continue
                n0 = np.array(n0); n0 = n0 if n0 @ (w * sd) > 0 else -n0
                Q.append(np.array(h_)); NN.append(n0); I.append(gs[2].find(h_)[1])
            if len(Q) < 6:
                continue
            Q, NN, I = np.array(Q), np.array(NN), np.array(I)
            c0, n0 = Q.mean(0), unit(NN.mean(0))
            Q = Q - np.outer((Q - c0) @ n0, n0) + n0 * .012 * U; NN = np.tile(n0, (len(Q), 1))
            g = _hk._stitch([Q - NN * .004 * U, Q + NN * .012 * U, c0 + (Q - c0) * .55 + n0 * .022 * U], True, 180).paint(G2 if q > 0 else MOON).use('metal' if q > 0 else 'bone')
            J = np.concatenate([np.tile(I, 3), [gs[2].find(c0)[1]] * 2])
            g.w = ('map', {k: vv[J] for k, vv in gs[1].items()}, 0)
            m.add(g)

# ================================================================ the ring of the fused: broken into two halves behind her head
HO = HC + A(0, .62, .34) * U
m.bone('halo', HO, HO + UP * .2 * U, 'chest')
RH = 1.42 * U
for q in (1, -1):
    b = m.bone('halo.L' if q > 0 else 'halo.R', HO, HO + A(q * .2 * U, 0, 0), 'halo')
    a = np.radians(np.linspace(-78, 80, 40))
    P = HO + np.stack([q * RH * cos(a), 0 * a, RH * sin(a)], 1)
    N = (P - HO) / RH
    k = np.linspace(0, 1, 40)
    wd = U * (.030 + .062 * sin(pi * k) ** .7)
    g = sweep(P, A(0, -1, 0), wd, np.minimum(.034 * U, wd * .8), 0, 12, .012 * U)
    g.grad(G0, G2, 'z'); g.col[:, :3] = ramp([(0, G1), (.5, G2), (1, G1)], g.t)
    m.add(g.use('metal'), b)
    P2 = HO + (P - HO) * .885
    m.add(cord(P2[4:-4], A(0, -1, 0), .015 * U, 1, False, None, G2, 6), b)
    m.add(cord(P[2:-2] + A(0, -.040 * U, 0), A(0, -1, 0), .011 * U, 1, False, None, SUN if q > 0 else MOON, 6, GSN if q > 0 else GMN), b)
    m.add(cord(P[2:-2] + A(0, .040 * U, 0), A(0, 1, 0), .011 * U, 1, False, None, SUN if q > 0 else MOON, 6, GSN if q > 0 else GMN), b)
    for i, t in enumerate(np.radians((-52, -26, 0, 26, 52))):            # rays: long ones for the day, points for the night
        dr = A(q * cos(t), 0, sin(t))
        o = HO + dr * RH * 1.04
        L = U * (.34 if i == 2 else .24)
        g = petal(o, dr, FRONT, L, .13 * U, 0, bud(7, .7, .6, .3), .030 * U, 0, 10, 0, .010 * U)
        g.col[:, :3] = ramp([(0, G1), (1, G2)], g.t)
        m.add(g.use('metal'), b)
    for e in (0, -1):
        m.add(ball(.050 * U, 14, 9).move(*P[e]).paint(G2).use('metal'), b)

# ================================================================ the two crescents: blades as long as her arm
CR = .66                                                                 # radius of the outer edge in metres
CC = {}
for q in (1, -1):
    c = A(q * 1.55, -.55, 1.75)
    b = m.bone('moon.L' if q > 0 else 'moon.R', c, c + UP * .3, 'root')
    CC[q] = c
    cc = ('#cdb8f5', '#f4eeff', '#ffffff') if q > 0 else ('#130830', '#2b1666', '#5a38b4')
    a = np.radians(np.linspace(-122, 122, 40))
    k = np.linspace(-1, 1, 40)
    wd = .150 * (1 - np.abs(k) ** 1.9) ** 1.05 + .004                      # half width
    rr = CR - wd
    P = c + np.stack([q * rr * cos(a), 0 * a, rr * sin(a)], 1)
    g = sweep(P, A(0, -1, 0), wd, np.minimum(.040, wd * .8), 0, 18, .012)
    out_r = np.hypot(g.v[:, 0] - c[0], g.v[:, 2] - c[2]) / CR
    g.col[:, :3] = ramp([(.45, cc[0]), (.80, cc[1]), (1.0, cc[2])], out_r)
    m.add(g.use('bone'), b)
    kk = 40
    G = g.v[:kk * 18].reshape(kk, 18, 3)
    dist = np.hypot(G[20, :, 0] - c[0], G[20, :, 2] - c[2])
    jo, ji = int(np.argmax(dist)), int(np.argmin(dist))
    m.add(cord(G[:, jo], A(0, -1, 0), .013, 1, False, None, '#ffffff' if q > 0 else MOON, 8, GSN if q > 0 else GMN), b)      # the lit edge
    m.add(cord(G[:, ji], A(0, -1, 0), .013, 1, False, None, G1, 7), b)
    for sy in (-1, 1):
        ii = np.arange(7, 33)
        m.add(cord(c + np.stack([q * (CR - wd[ii] * .72) * cos(a[ii]), 0 * ii + sy * .036, (CR - wd[ii] * .72) * sin(a[ii])], 1), A(0, sy, 0), .0060, .8, False, None, G1, 5), b)
        for i, t in enumerate((-46, -23, 0, 23, 46)):
            t = math.radians(t)
            r0 = CR - .150 * (1 - (abs(t) / math.radians(122)) ** 1.9) ** 1.05 * 1.05
            pp = c + A(q * r0 * cos(t), sy * .050, r0 * sin(t))
            g = flat(astro((.050, .036, .074, .036, .050)[i], 16, 2.0), .012, .010, 2).rot(0, 0, 0 if sy < 0 else 180).move(*pp)
            m.add(g.paint(G1 if q > 0 else MOON).use('metal' if q > 0 else 'bone'), b)

# ================================================================ sleeves follow the ground, moons follow their orbit
_sk0 = m._skirts


def skirts(D):
    """Robes give way to the legs; the sleeves turn so that they hang."""
    out = _sk0(D)
    for q, n_ in ((1, '.L'), (-1, '.R')):
        d, v, w, B = SLV[q]
        dn = D('fore' + n_).to_quaternion() @ Vector(d)
        g_ = Vector((q * .16, .16, -1)).normalized()
        h = (g_ - dn * dn.dot(g_) * .45).normalized()
        x = (dn - h * h.dot(dn)).normalized()
        W = Matrix([list(x), list(h), list(x.cross(h))]).transposed() @ Matrix([list(d), list(v), list(w)])
        W = W.to_quaternion()
        Fu = D('upper' + n_).to_quaternion()
        du = (Fu @ Vector(d)).lerp(dn, .5).normalized()
        hu = (g_ - du * du.dot(g_) * .45).normalized(); xu = (du - hu * hu.dot(du)).normalized()
        Wu = (Matrix([list(xu), list(hu), list(xu.cross(hu))]).transposed() @ Matrix([list(d), list(v), list(w)])).to_quaternion()
        out[B[0][0]] = deg(Fu.inverted() @ Wu)
        F = D('fore' + n_).to_quaternion()
        out[B[1][0]] = deg(F.inverted() @ Wu.slerp(W, .6)); out[B[2][0]] = deg(F.inverted() @ W)
    Hq = D('head').to_quaternion()
    k = deg(Hq.inverted() @ Quaternion().slerp(Hq, .30))                  # the hair falls, wherever the head looks
    out['hairL1'] = out['hairR1'] = k
    return out


m._skirts = skirts
OC = A(0, .05, 1.98)


def orbit(q, t, r=1.52, lift=.42):
    """Place and turn of a moon on its tilted path; t in degrees."""
    a = math.radians(t) + (0 if q > 0 else pi)
    p = OC + A(r * cos(a), r * sin(a), lift * sin(a) - .10)
    return p, quat((0, 0, t)) @ quat((0, 0, 0))


def moons(t=lambda f: 0.0, over=None):
    """live(): both moons on their path, unless over(q, f) says otherwise -> (place, turn, size, how much)."""
    def live(a, f):
        for q, b in ((1, 'moon.L'), (-1, 'moon.R')):
            p, Q = orbit(q, t(f))
            sc = 1.0
            if over:
                o = over(q, f)
                if o:
                    p2, Q2, s2, k = o
                    p = p * (1 - k) + np.asarray(p2) * k; Q = Q.slerp(Q2, k); sc = 1 + (s2 - 1) * k if k < 1 else s2
            a.put(b, p, Q, max(sc, 1e-3))
        for n_, s_ in (('halo.L', 1), ('halo.R', -1)):                    # the two halves breathe apart and together
            a._set(n_, None, Vector((s_ * (.030 + .018 * math.sin(2 * pi * f / a.L)), 0, s_ * .035)))
    return live


# ================================================================ effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


WHT, LIL, VIO, DEEP, GOL = '#ffffff', '#d9c8ff', '#9a5cff', '#3a0f8c', '#ffd98a'


def rays(o, n, L, W, cols, alt=.6, al=(1, .9, .3)):
    """A burst of soft flames in the XZ plane round o."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), 0, sin(a))
        g = petal(o + d * .10 * L, d, FRONT, L * (1 if i % 2 == 0 else alt), W, 0, bud(8, .75, .30, .42), .05 * W, 0, 8)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        out.append(g.use('fx'))
    return out


def spark(r):
    """A star with six slender points, the same from every side."""
    g = ball(1.0, 8, 6)
    k = np.abs(g.v).max(1)
    g.v *= (r * (.20 + .80 * smoothstep(k, .80, 1.0)))[:, None]
    return g


UPM = A(0, -.95, 3.55)                                                   # where the moons meet over her
END = A(0, -6.2, 1.55)
fxb('fx_moon', UPM)
g = ball(.54, 26, 14)
xz = g.v / .54
sea = sum(np.exp(-(((xz - unit(A(*c))) ** 2).sum(1) / r ** 2)) for c, r in (((.35, -.8, .4), .30), ((-.45, -.8, .15), .36), ((.1, -.9, -.45), .30), ((.5, .8, .2), .4), ((-.4, .8, -.3), .4), ((.8, 0, -.5), .3), ((-.8, .1, .6), .3)))
g.col[:, :3] = ramp([(0, '#fff8e6'), (1, '#cbb2ff')], np.clip(sea, 0, 1))
m.add(g.move(*UPM).use('glow:#efe2ff'), 'fx_moon')
for y_ in (-.02, .02):
    m.add(disc_ring(.98, .50, 48, VIO, LIL, 0, .85).aim(UPM + A(0, y_, 0), FRONT, UP), 'fx_moon')
m.add(disc_ring(1.02, .035, 56, WHT, LIL, 1, .3).aim(UPM, FRONT, UP), 'fx_moon')
fxb('fx_mrays', UPM)
for g in rays(UPM + A(0, .05, 0), 10, 1.45, .20, (WHT, LIL, VIO), .62, (.95, .7, .0)):
    m.add(g, 'fx_mrays')
fxb('fx_tail', END)
for r_, c0, c1, al, L in ((.50, WHT, VIO, .42, 2.6), (.30, WHT, LIL, .70, 1.7)):
    g = tube([END, END + A(0, .35, 0), END + A(0, L * .55, 0), END + A(0, L, 0)], [r_ * .9, r_, r_ * .55, .01], 14, 4, sharp=180)
    k = np.clip((g.v[:, 1] - END[1]) / L, 0, 1)
    g.col[:, :3] = ramp([(0, c0), (1, c1)], k); g.col[:, 3] = al * (1 - k) ** .9
    m.add(g.use('fx'), 'fx_tail')
fxb('fx_boom', END)
for g in rays(END, 14, 2.5, .36, (WHT, LIL, VIO), .58):
    m.add(g, 'fx_boom')
fxb('fx_boom2', END)
for g in rays(END + A(0, -.08, 0), 8, 1.5, .30, (WHT, GOL, '#ff9a4a'), .7):
    m.add(g, 'fx_boom2')
m.add(ball(.42, 20, 12).move(*END).paint(WHT, alpha=.95).use('fx'), 'fx_boom2')
fxb('fx_dark', END)                                                      # the eclipse: a black disc with a burning rim
m.add(ball(.62, 28, 16).move(*END).paint('#0a0318').use('glow:#12062c'), 'fx_dark')
for y_ in (-.03, .03):
    m.add(disc_ring(1.02, .42, 56, VIO, WHT, 0, 1).aim(END + A(0, y_, 0), FRONT, UP), 'fx_dark')
for i, (R, w) in enumerate(((1.25, .16), (1.7, .06))):
    fxb(f'fx_ring{i}', END)
    m.add(disc_ring(R, w, 64, WHT, (VIO, GOL)[i], 1, .1).aim(END, FRONT, UP), f'fx_ring{i}')
for q, n in ((1, 'fx_cutL'), (-1, 'fx_cutR')):                           # the moons cut outwards as light
    fxb(n, END)
    g = crescent(1.55, -76, 76, .42, (WHT, GOL if q > 0 else LIL, VIO), 32).rot(90, 0, 0).rot(0, q * 90, 0)
    m.add(g.move(*END), n)
for i in range(8):
    fxb(f'fx_star{i}', END)
    m.add(spark(.22 if i % 2 else .28).move(*END).paint(GOL if i % 2 else LIL).use(GSN if i % 2 else GMN), f'fx_star{i}')
for q, n in ((1, 'fx_brL'), (-1, 'fx_brR')):                             # the broken ring as light
    fxb(n, END)
    a = np.radians(np.linspace(-80, 80, 30))
    P = END + np.stack([q * .80 * cos(a), 0 * a, .80 * sin(a)], 1)
    k = np.linspace(0, 1, 30)
    m.add(tube(P, .012 + .034 * sin(pi * k), 8, 1, sharp=180).paint('#fff0c0').use('glow:#ffd36e'), n)
    m.add(tube(P[::2], .03 + .075 * sin(pi * k[::2]), 8, 1, sharp=180).paint(GOL, alpha=.22).use('fx'), n)
SHC, SHR = A(0, -1.45, 1.95), 1.28                                       # the shield: a great moon, half night, half day
fxb('fx_shield', SHC)
for q in (1, -1):
    a = np.linspace(-pi / 2, pi / 2, 25)
    for r0, r1, a0, a1 in ((0, .55, .30, .42), (.55, 1.0, .42, .78)):
        v = np.vstack([SHC + np.stack([q * SHR * r * cos(a), 0 * a, SHR * r * sin(a)], 1) for r in (r0, r1)])
        c = np.vstack([np.tile(np.append(rgb(('#ffe9b8' if q > 0 else '#5a26c8') if r < .9 else ('#ffffff' if q > 0 else '#b48cff')), al), (25, 1)) for r, al in ((r0, a0), (r1, a1))])
        m.add(Geo(v, [(i, i + 1, i + 26, i + 25) for i in range(24)], c, mat='fx', sharp=180), 'fx_shield')
m.add(tube([SHC + A(0, 0, z) * SHR for z in np.linspace(-1, 1, 9)], .014, 6, 1, sharp=180).paint(WHT).use('glow:#ffd36e'), 'fx_shield')
fxb('fx_phase', SHC)                                                     # the phases of the moon go round it
for i, ph in enumerate((1.0, .45, 0, -.55, -.9, -.55, 0, .45)):
    a = 2 * pi * i / 8 + pi / 2
    o = SHC + SHR * .52 * A(cos(a), 0, sin(a))
    ol = np.array(moonp(.105, ph, 6, 1 if i < 4 else -1))
    for sy in (-1, 1):
        g = flat(ol, .012, .010, 2)
        if sy > 0:
            g = g.rot(0, 0, 180); g.v[:, 0] *= -1; g.f = [x[::-1] for x in g.f]
        m.add(g.move(*o).paint('#fff6dc' if i % 2 == 0 else LIL).use('glow:#ffe9b8'), 'fx_phase')
fxb('fx_hit', SHC)
m.add(disc_ring(1.38, .16, 64, WHT, LIL, 1, 0).aim(SHC + A(0, -.04, 0), FRONT, UP), 'fx_hit')
fxb('fx_floor', (0, 0, .03))
m.add(disc_ring(1.75, .09, 72, WHT, LIL, 1, .2).move(0, 0, .03), 'fx_floor'); m.add(disc_ring(1.25, .04, 64, WHT, GOL, 1, .3).move(0, 0, .03), 'fx_floor'); m.add(disc_ring(1.72, .46, 72, VIO, VIO, .45, 0).move(0, 0, .024), 'fx_floor')

# ================================================================ posture and moves (places in heads)
H_ = lambda x, y, z: A(x, y, z) * U


def arms(p, r, l):
    """Hands by place, thumb direction and palm: r = (place, thumb, palm[, elbow]), the same for l."""
    for q, (at, th, pa, *po) in ((-1, r), (1, l)):
        m.hold(p, q, at, th, pa, po[0] if po else (q * .9, .45, -.55))
    return p


READY = arms(m.stand(1, -4, .8, 0), (H_(-1.62, -1.10, 5.75), (-.75, .25, .5), (-.1, -.15, 1)), (H_(1.72, -.85, 4.72), (-.55, -.65, .15), (.25, -.1, -1)))
READY['head'] = (3, *READY['head'][1:])
m.stance(READY)
BREATH = arms(m.stand(1, -2, .8, 3), (H_(-1.66, -1.12, 5.90), (-.75, .25, .5), (-.1, -.15, 1)), (H_(1.78, -.88, 4.84), (-.55, -.65, .15), (.25, -.1, -1)))
BREATH['chest'] = (-1.5, *BREATH['chest'][1:]); BREATH['head'] = (2, -2, 4)
IDLE = 150
m.play('idle', IDLE, {0: READY, 75: BREATH}, m.blink({}, 50, 120), moons(lambda f: 360 * f / IDLE), loop=True, step=3)

curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))
IDQ = Quaternion()

# ---- attack: the crescents race round her, meet over her head as a full moon, and she lets it fall on the rival
ATT, MEET, GO, HIT = 88, 24, 33, 45
CROSS = arms(m.stand(1, -10, .85, 0), (H_(.10, -1.15, 5.55), (0, -.3, 1), (.3, 1, 0)), (H_(-.10, -1.40, 5.25), (0, -.3, 1), (-.3, 1, 0)))
CROSS['head'] = (12, 0, 0); CROSS['chest'] = (7, 0, 2)
LIFT = arms(m.stand(1, 0, .9, 0), (H_(-1.45, -1.15, 8.05), (.4, .5, .6), (.35, -.5, .8), (-1, .3, .1)), (H_(1.45, -1.15, 8.05), (-.4, .5, .6), (-.35, -.5, .8), (1, .3, .1)))
LIFT['head'] = (-13, 0, 0); LIFT['chest'] = (-8, 0, 2); LIFT['spine'] = (-5, 0, 2)
PULL = arms(m.fight(1, .10, .85, 16, -4, (0, .25)), (H_(-1.05, .10, 7.85), (.5, .3, .6), (.2, -.9, .3), (-1, .4, .2)), (H_(1.05, -.10, 7.85), (-.5, .3, .6), (-.2, -.9, .3), (1, .4, .2)))
CAST = arms(m.fight(1, .26, 1.0, 22, 12, (0, -.45)), (H_(-.62, -2.85, 5.75), (.6, 0, .8), (0, -1, .1), (-1, .2, -.4)), (H_(.62, -2.95, 5.75), (-.6, 0, .8), (0, -1, .1), (1, .2, -.4)))
OPENW = arms(m.fight(1, .20, .95, 18, 4, (0, -.30)), (H_(-2.45, -1.10, 5.55), (0, -.3, 1), (-.4, -.9, 0)), (H_(2.45, -1.20, 5.55), (0, -.3, 1), (.4, -.9, 0)))
FLYT = lambda f: float(np.clip((f - GO) / (HIT - GO), 0, 1)) ** 1.55
_g0 = UPM


def moonpos(f):
    t = FLYT(f)
    up = .22 * smoothstep(f, MEET + 2, GO)
    return (_g0 + A(0, .45, 1) * up) * (1 - t) + END * t + A(0, 0, .55 * math.sin(pi * t))


def strike(q, f):
    if f <= 6:
        return None
    k = float(smoothstep(f, 11, MEET))
    if f <= HIT:
        far = 1 - float(smoothstep(f, 13, MEET))                          # they come from both sides and close
        p = moonpos(f) + A(q * 1.5 * far, 0, 0)
        roll = -22 * far * q + 200 * FLYT(f)
        return p, quat((0, roll, 0)), 1 + .28 * float(smoothstep(f, MEET, GO)), k
    if f <= HIT + 14:
        t = (f - HIT) / 14
        return END + A(q * 2.4 * t ** .6, 0, .7 * t * q), quat((0, 200 + q * 260 * t, 0)), 1.28 * float(1 - smoothstep(t, .45, 1)) + 1e-3, 1.0
    s_ = float(smoothstep(f, 66, 78))
    p, Q = orbit(q, 720)
    return p, Q, max(s_ * (1 + .25 * math.exp(-((f - 77) / 2.5) ** 2)), 1e-3), 1.0


K = m.blink({}, 70)
at = lambda p, o: tuple(np.asarray(p, float) - o)
fr = list(range(MEET, HIT + 1, 2)) + [HIT]
show(K, 'fx_moon', (MEET - 2, .15, at(moonpos(MEET), UPM)), *[(f, 1 + .28 * float(smoothstep(f, MEET, GO)) + (.18 if f == MEET + 2 else 0), at(moonpos(f), UPM)) for f in sorted(set(fr))], (HIT + 1, 0, at(END, UPM)))
show(K, 'fx_mrays', (MEET - 1, .2, (0, 0, 0), (0, 0, 0)), (MEET + 3, 1.15, (0, 0, .05), (0, 20, 0)), (GO, 1.0, at(moonpos(GO), UPM), (0, 60, 0)), (GO + 5, 0, at(moonpos(GO + 3), UPM), (0, 80, 0)))
tl = [(f, (1, min(1.2, 2.2 * FLYT(f) + .1), 1), at(moonpos(f), END)) for f in range(GO + 2, HIT + 1)]
show(K, 'fx_tail', (GO + 1, (.6, .05, .6), at(moonpos(GO + 1), END)), *tl, (HIT + 3, (.3, .3, .3), (0, 0, 0)), (HIT + 4, 0, (0, 0, 0)))
z0 = (0, 0, 0)
show(K, 'fx_boom', (HIT - 1, .2, z0, z0), (HIT + 3, 1.0, z0, (0, 10, 0)), (HIT + 8, 1.15, z0, (0, 24, 0)), (HIT + 14, .6, z0, (0, 36, 0)), (HIT + 18, 0, z0, (0, 44, 0)))
show(K, 'fx_boom2', (HIT - 1, .3, z0, z0), (HIT + 2, 1.2, z0, (0, -12, 0)), (HIT + 6, .8, z0, (0, -26, 0)), (HIT + 9, 0, z0, (0, -34, 0)))
show(K, 'fx_dark', (HIT + 2, .1), (HIT + 7, 1.10), (HIT + 14, 1.0), (HIT + 20, 0))
show(K, 'fx_ring0', (HIT, .2), (HIT + 7, 1.35), (HIT + 12, 1.7), (HIT + 15, 0)); show(K, 'fx_ring1', (HIT + 4, .2), (HIT + 12, 1.3), (HIT + 18, 1.55), (HIT + 21, 0))
for q, n in ((1, 'fx_cutL'), (-1, 'fx_cutR')):
    show(K, n, (HIT, .3, z0, z0), (HIT + 4, .9, (q * .5, -.1, 0), (0, -q * 16, 0)), (HIT + 10, 1.25, (q * 1.2, -.1, .1 * q), (0, -q * 40, 0)), (HIT + 14, 0, (q * 1.5, -.1, .15 * q), (0, -q * 52, 0)))
for q, n in ((1, 'fx_brL'), (-1, 'fx_brR')):
    show(K, n, (HIT + 6, .3, z0, z0), (HIT + 12, 1.5, (q * .12, -.1, 0), (0, q * 12, 0)), (HIT + 20, 1.7, (q * .35, -.1, q * .15), (0, q * 24, 0)), (HIT + 25, 0, (q * .5, -.1, q * .2), (0, q * 30, 0)))
for i in range(8):
    a = 2 * pi * i / 8 + .25
    d = A(cos(a), .35 * (-1) ** i, sin(a) * .85 + .2)
    show(K, f'fx_star{i}', (HIT + 1, .4, z0, z0), (HIT + 8, 1.2, tuple(d * 1.5), (0, 90, 20)), (HIT + 17, 1.0, tuple(d * 2.1), (0, 190, 40)), (HIT + 25, 0, tuple(d * 2.35 + A(0, 0, -.4)), (0, 260, 60)))
m.play('attack', ATT, {9: CROSS, 13: CROSS, MEET: LIFT, MEET + 4: LIFT, GO: PULL, GO + 6: CAST, HIT + 5: CAST, HIT + 18: OPENW, HIT + 22: OPENW}, K,
       moons(lambda f: curve(f, {0: 0, 12: 360, MEET: 720, ATT: 720}), strike), hit=HIT)

# ---- defend: she crosses her sleeves, the crescents close before her and light a great moon, half night, half day
DEF, GA, GB = 70, 17, 48
SWEEP = arms(m.stand(1, 8, .9, 0), (H_(-2.35, -.80, 6.1), (0, -.2, 1), (-.3, -.9, .1)), (H_(2.35, -.80, 6.1), (0, -.2, 1), (.3, -.9, .1)))
WARD = arms(m.fight(1, .18, .95, 18, 5, (0, .10)), (H_(-.50, -1.95, 6.05), (.45, 0, .9), (0, -1, 0), (-1, .1, -.5)), (H_(.55, -1.75, 5.35), (-.45, 0, .9), (0, -1, 0), (1, .1, -.5)))
PUSH = arms(m.fight(1, .26, 1.0, 20, 9, (0, .32)), (H_(-.50, -1.60, 5.95), (.45, 0, .9), (0, -1, 0), (-1, .1, -.5)), (H_(.55, -1.42, 5.25), (-.45, 0, .9), (0, -1, 0), (1, .1, -.5)))
KS = SHR / CR * 1.02
spin = lambda f: curve(f, {0: -140, GA: 0, 26: 14, GB: 92, DEF: 150})


def ward(q, f):
    k = curve(f, {0: 0, 3: 0, GA - 2: 1, GB: 1, GB + 14: 0, DEF: 0})
    if k <= 0:
        return None
    j = .12 * math.exp(-((f - 29) / 2.2) ** 2)
    far = curve(f, {0: .9, 5: .9, GA: 0, GB: 0, GB + 10: .7, DEF: .8})
    s_ = curve(f, {0: 1, 4: 1, GA: KS * 1.06, GA + 4: KS, GB: KS, GB + 12: 1, DEF: 1})
    r = math.radians(spin(f))
    return SHC + A(q * far * cos(r), j, -q * far * sin(r)), quat((0, spin(f), 0)), s_, k


K = m.blink({}, 29, shut=.35)
show(K, 'fx_shield', (GA - 3, .3, z0, (0, spin(GA - 3), 0)), (GA + 2, 1.03, z0, (0, spin(GA + 2), 0)), (26, 1.0, z0, (0, spin(26), 0)), (29, .97, (0, .12, 0), (0, spin(29), 0)), (34, 1.0, z0, (0, spin(34), 0)), (GB, 1.0, z0, (0, spin(GB), 0)), (GB + 6, 0, z0, (0, spin(GB + 6), 0)))
show(K, 'fx_phase', (GA - 1, .3, (0, -.05, 0), (0, 60, 0)), (GA + 5, 1.0, (0, -.05, 0), (0, 0, 0)), (GB, 1.0, (0, -.05, 0), (0, -95, 0)), (GB + 6, 0, (0, -.05, 0), (0, -130, 0)))
show(K, 'fx_hit', (27, .5), (31, 1.05), (37, 1.35), (40, 0))
show(K, 'fx_floor', (GA - 4, .3, z0, z0), (GA + 4, 1.0, z0, (0, 0, 20)), (GB, 1.0, z0, (0, 0, 80)), (GB + 8, 0, z0, (0, 0, 100)))
for i in range(4):
    a = 2 * pi * i / 4 + .5
    o = SHC + A(0, -.1, 0) - END
    d = A(cos(a), -.5, sin(a))
    show(K, f'fx_star{i}', (28, .3, tuple(o), z0), (33, .9, tuple(o + d * .9), (0, 90, 0)), (41, 0, tuple(o + d * 1.4), (0, 200, 0)))
m.play('defend', DEF, {7: SWEEP, GA: WARD, 25: WARD, 29: PUSH, 36: WARD, GB: WARD}, K, moons(lambda f: 0.0, ward), guard=(GA, GB))

# ---- summon: she hangs in the air, curled round a ring of gold light; it breaks, its halves become her halo, and she opens her sleeves
SUM, BRK = 66, 24
RC = A(0, -.74, 2.32)                                                    # the ring in her arms


def curl(z=1.25, k=1.0):
    p = m.stand(1, 0, .4, 0)
    p['hips'] = dict(rot=(12 * k, 0, 0), loc=(0, .30 * U, z * U)); p['spine'] = (14 * k, 0, 0); p['chest'] = (14 * k, 0, 0); p['neck'] = (8 * k, 0, 0); p['head'] = (10 * k, 0, 0)
    for q, n in ((1, '.L'), (-1, '.R')):
        m.place(p, 'leg' + n, H_(q * .30, -.30 + .5 * (1 - k), 1.55 + z * .55 - 1.1 * (1 - k)), (q * .3, -1, .5), quat((45 * k, 0, q * 6)))
    return arms(p, (RC + H_(-1.25, -.55, -.35), (0, -.3, 1), (1, .35, 0), (-1, .5, -.2)), (RC + H_(1.25, -.55, .35), (0, -.3, 1), (-1, .35, 0), (1, .5, -.2)))


SPREAD = arms(m.stand(1, 0, .8, 0), (H_(-3.0, -.75, 6.75), (0, -.4, 1), (-.2, -.9, .3), (-.6, .6, -.6)), (H_(3.0, -.75, 6.75), (0, -.4, 1), (.2, -.9, .3), (.6, .6, -.6)))
SPREAD['hips']['loc'] = (.11 * U, 0, .22 * U); SPREAD['chest'] = (-8, *SPREAD['chest'][1:]); SPREAD['head'] = (-7, 0, 0)
for q, n in ((1, '.L'), (-1, '.R')):
    m.place(SPREAD, 'leg' + n, H_(q * .22, -.08 * q, P_['ankle'][2] / U + .22), (q * .2, -1, 0), quat((22, 0, q * 10)))
C0 = curl()
C1 = curl(1.05, .9)


def born(q, f):
    """The moons are not there at first; they leave the broken ring as its halves fly up."""
    if f < BRK:
        return RC, IDQ, 1e-3, 1.0
    t = float(smoothstep(f, BRK, 40))
    p, Q = orbit(q, -200 + 200 * t)
    return RC * (1 - t) + p * t, IDQ.slerp(Q, t), max(t * (1 + .2 * math.sin(pi * t)), 1e-3), 1.0


def halo_(a, f):
    moons(lambda f: 0.0, born if f < 42 else None)(a, f)
    k = float(smoothstep(f, 30, 38)) * (1 + .22 * math.exp(-((f - 38) / 2.5) ** 2))
    for n_ in ('halo.L', 'halo.R'):
        q_, lo_, _ = a.P[n_]
        a.P[n_] = [q_, lo_, (max(k, 1e-3),) * 3]; a.D.clear()


K = {}
for f_, v in ((0, .04), (26, .04), (31, 1.25), (38, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
o = RC - END
HF_ = HO + A(0, -.02, .10) - END
for q, n in ((1, 'fx_brL'), (-1, 'fx_brR')):
    show(K, n, (1, .60, tuple(o), z0), (10, .66, tuple(o), (0, 70, 0)), (BRK - 4, .60, tuple(o), (0, 170, 0)), (BRK, .72, tuple(o), (0, 180, 0)), (BRK + 5, .75, tuple(o * .5 + HF_ * .5 + A(-q * .75, 0, .15)), (0, 180, 0)),
         (33, .72, tuple(HF_ + A(-q * .05, 0, 0)), (0, 180, 0)), (37, 0, tuple(HF_), (0, 180, 0)))
show(K, 'fx_mrays', (6, .3, tuple(RC - UPM), z0), (BRK - 2, .55, tuple(RC - UPM), (0, 50, 0)), (BRK + 2, 1.15, tuple(RC - UPM), (0, 66, 0)), (BRK + 8, 0, tuple(RC - UPM), (0, 80, 0)))
show(K, 'fx_floor', (2, .4, z0, z0), (14, .8, z0, (0, 0, 40)), (BRK + 4, 1.15, z0, (0, 0, 80)), (48, 1.0, z0, (0, 0, 130)), (58, 0, z0, (0, 0, 150)))
show(K, 'fx_hit', (BRK, .2, tuple(RC - SHC)), (BRK + 6, 1.1, tuple(RC - SHC)), (BRK + 11, 1.5, tuple(RC - SHC)), (BRK + 13, 0, tuple(RC - SHC)))
for i in range(8):
    a = 2 * pi * i / 8 + .2
    d = A(cos(a), .4 * sin(3 * a), sin(a) * .8 + .15)
    show(K, f'fx_star{i}', (BRK, .3, tuple(o), z0), (BRK + 8, .95, tuple(o + d * 1.25), (0, 90, 20)), (BRK + 18, .8, tuple(o + d * 1.75), (0, 190, 40)), (BRK + 27, 0, tuple(o + d * 1.9 + A(0, 0, -.3)), (0, 260, 60)))
m.play('summon', SUM, {0: C0, 14: C0, BRK - 2: C1, 36: SPREAD, 44: SPREAD, SUM: READY}, K, halo_)


def card():
    """Both sleeves wide, the moons at her sides, the glare from under the crown."""
    p = arms(m.stand(1, -8, .85, 6), (H_(-2.35, -1.25, 6.75), (-.5, -.1, .85), (-.35, -.35, .9), (-.7, .5, -.6)), (H_(2.45, -.95, 5.05), (-.3, -.6, .7), (.5, -.8, -.2), (.7, .5, -.5)))
    p['head'] = (4, -3, 8)

    def pl(q, f):
        return (A(-1.42, -.55, 3.30), quat((0, 26, 0)), .95, 1.0) if q < 0 else (A(1.55, -.45, 1.20), quat((0, 16, 0)), .95, 1.0)
    m.play('card', 8, {0: p, 4: p, 8: p}, {}, moons(lambda f: 0.0, pl), soft=[])


m.card_pose = card
CARD = dict(clip='card', frame=4, yaw=16, pitch=-5, zoom=1.26)

if '--count' in sys.argv:
    m._dress(); C_ = {}
    for f_ in m._forms:
        f_._dress()
    for p_ in m.parts:
        k_ = ('fx ' if str(list(p_.w[1])[0]).startswith('fx') else '') + ('map ' if p_.w[0] == 'map' else str(p_.w[1][0]) + ' ') + p_.mat
        C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
    print(sum(C_.values()), sorted(C_.items(), key=lambda x: -x[1])[:26]); sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.stance(m.stand(1))
        m.preview(sys.argv[1], (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4)), None, 0, size=800)
    else:
        m.finish(card=CARD, ao_tint='#2c1c5c', ao=0 if DRAFT else .5, soft=1)
