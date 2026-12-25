"""Sigrune, Rune Fencer: a duellist mage in a long split coat of violet, a cape slung over the left shoulder, a deep hood. The mask under it is
blank but for one eye, drawn with a brush and lit from behind. The blade of the rapier is a line of light, and runes run along it.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

DRAFT = '--draft' in sys.argv


class Fencer(Human):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Fencer('sigrune', 'Sigrune, Rune Fencer', H=1.85, build='f', attribute='LIGHT', type='Spellcaster', level=4, atk=1900, defense=1000,
          range='melee', reach=3.2, deck='Magician', role='small', accent='#ffe08a',
          lore='She signs every duel in the air before it is fought, and the signature has never needed correcting. '
               'The eye on her mask is only paint; those who saw it close were not believed.')
m.budget = 120000
U = m.U
V0, V1, V2, V3 = '#2c1460', '#5a2fa6', '#7f4fd0', '#b79af0'              # violet, dark to light
IV, IV1, IV2 = '#f4f1ff', '#cfc6ee', '#8f80c4'                         # moon ivory
G_, G2_ = '#f2c14e', '#a8761c'
SUIT = '#3b2c66'
LIT, LG = '#ffe28a', 'glow:#ffdf80'
WHITE = '#fffbe6'

m.hands(left=38, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)

# ---------------------------------------------------------------- signs of her own alphabet: strokes in a unit box, x right, y up
arcp = lambda cx, cy, r, a0, a1, n=12, ry=None: [(cx + r * cos(math.radians(a)), cy + (ry or r) * sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
astro = lambda r, n=40: np.array([(r * np.sign(cos(x)) * abs(cos(x)) ** 2.4, r * np.sign(sin(x)) * abs(sin(x)) ** 2.4) for x in np.linspace(0, 2 * pi, n, endpoint=False)])
SIGN = [
    [[(0, -1), (0, 1)], arcp(0, .30, .46, -90, 90)],
    [arcp(0, 0, .55, 20, 340, 20), [(0, -.25), (0, .25)]],
    [[(-.40, -1), (-.40, 1)], arcp(-.40, -.1, .75, -62, 62), [(-.40, .0), (.05, .0)]],
    [arcp(0, .30, .55, 200, 340), [(-.40, -.75), (.40, -.75)], [(0, .55), (0, .95)]],
    [arcp(0, -.38, .40, 0, 360, 20), arcp(0, .10, .72, 35, 145)],
    [[((.12 + .62 * t) * cos(8.8 * t), (.12 + .62 * t) * sin(8.8 * t)) for t in np.linspace(0, 1, 20)]],
    [arcp(.12, 0, .62, 70, 290, 16), [(-.1, 0), (.5, 0)]],
    [arcp(0, 0, .40, 0, 360, 20), [(0, .4), (0, 1)], [(0, -.4), (0, -1)]],
]


def sign(k, fn, h, r, mat='metal', col=G_, flat_=.8, sides=6, dense=2):
    """Strokes of sign k on a surface: fn(x, y) in metres -> (points, normals). Returns parts."""
    out = []
    for st in SIGN[k % len(SIGN)]:
        q = np.array([(x, y, 0.) for x, y in st]) * h / 2
        q = spline(q, dense) if len(q) > 2 else np.array([q[0] + (q[1] - q[0]) * t for t in np.linspace(0, 1, 7)])
        P, N = fn(q[:, 0], q[:, 1])
        k_ = np.linspace(0, 1, len(P))
        closed = np.linalg.norm(q[0] - q[-1]) < 1e-6
        if closed:
            P, N = P[:-1], N[:-1]; w = r
        else:
            w = r * np.minimum(1, .55 + 5 * np.minimum(k_, 1 - k_))
        out.append(cord(P, N, w, flat_, closed, None, col, sides, mat))
    return out


def line(S, pts, off=.03, r=.009, col=G_, back=False, mirror=False, ends=.25, n=None, mat='metal', bone=None):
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


def stone(p, n, r, col, bone, up=None):
    """A round stone in a gold ring."""
    R = r * U
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    m.add(ring(R * 1.12, R * .26, 24, 8, sharp=180).aim(p + n * R * .06, n).paint(G_).use('metal'), bone)
    g = ball((R, R, R * .62), 20, 10).grad(tuple(np.array(rgb(col)) * .40), tuple(mix(col, '#ffffff', .45)), 'y')
    m.add(g.aim(p, n, up).use('gem'), bone)


m.suit(SUIT, lines=False)

# ---------------------------------------------------------------- mask: blank, with one drawn eye
MF = Form(m, _hk._helm_shape(m, keel=.035, muzzle=.030, wide=.93, brow=.010, top=.54, jaw=.36), 96, 60)
MF.shell(lambda c: lo((1.18 - c.aa) * 9, c.z - 139.7 - .10 * c.ax ** 1.3, 163 - c.z), .015,
         lambda c: ramp([(0, IV2), (.35, IV1), (.75, IV)], (c.z - 139) / 17 - .035 * np.maximum(c.ax - 4, 0)), G_, mat='bone', trim_r=.012, relax=2)
g = rings([m.skull(np.linspace(-pi, pi, 32, endpoint=False), e, -.015 * U) for e in np.linspace(-1.35, 1.35, 16)], True)
m.add(g.paint('#140a2c').use('cloth').surface('smooth', 0, 0), 'head')
EZ = 151.6
kf = U / 22.16
EC = MF.spot(.001, EZ)[0]


def onmask(x, z, lift=.03):
    """Point and normal on the mask at x, z in cm from the middle of the eye."""
    h = [MF.spot(float(a) + .003, EZ + float(b) + .002) for a, b in zip(np.ravel(x), np.ravel(z))]
    P, N = np.array([q[0] for q in h]), np.array([q[1] for q in h])
    return P + N * lift * U, N


for n_ in ('.L', '.R'):
    m.bone('eye' + n_, EC, EC + A(0, 0, .12 * U), 'head')
for n_ in ('mouth', 'shout'):
    m.bone(n_, EC, EC + A(0, 0, .08 * U), 'head')


def brush(pts, w, col, lift, mat='bone', bone='head', n=30, fat=.55, side=0):
    """One stroke of a brush on the mask: swells and thins as w says, [(t, half width in cm)]."""
    q = spline(np.array([(x, z, 0) for x, z in pts], float), 10)
    q = q[np.linspace(0, len(q) - 1, n).astype(int)]
    P, N = onmask(q[:, 0], q[:, 1], lift)
    ww = np.interp(np.linspace(0, 1, n), [a for a, _ in w], [b for _, b in w])
    m.add(cord(P, N, np.maximum(ww, .05) * kf, fat * .55, False, None, col, 10, mat), bone)


INK = '#2a0f5c'
brush([(-6.6, 2.5), (-5.0, 1.35), (-2.8, 1.35), (0, .95), (2.8, 1.35), (5.0, 1.35), (6.6, 2.5)], [(0, .06), (.2, .52), (.5, .86), (.8, .52), (1, .06)], INK, .018)
brush([(-5.0, 1.0), (-3.0, -1.15), (0, -2.05), (3.0, -1.15), (5.0, 1.0)], [(0, .05), (.3, .30), (.5, .40), (.7, .30), (1, .05)], INK, .018)
brush([(-5.4, 4.3), (-2.8, 3.7), (0, 2.9), (2.8, 3.7), (5.4, 4.3)], [(0, .04), (.5, .24), (1, .04)], G_, .017, 'metal')
brush([(0, 4.3), (0, 6.0), (0, 8.6)], [(0, .06), (.4, .34), (1, .06)], INK, .017, n=12)
brush([(0, -3.6), (0, -6.0), (0, -9.4)], [(0, .06), (.3, .42), (1, .05)], INK, .017, n=14)
for q_ in (1, -1):
    brush([(q_ * 1.7, -3.4), (q_ * 2.2, -4.9), (q_ * 3.4, -6.4)], [(0, .05), (.35, .26), (1, .04)], INK, .017, n=12)


def disc(r, lift, col, mat, bone='eye.L', rz=None, bulge=.004, clip_=None):
    o = oval(r, rz or r, 32)
    if clip_:
        o[:, 1] = np.minimum(o[:, 1], clip_)
    g = flat(o * kf, .005 * U, bulge * U, 3)
    x, y, z = g.v.T
    P, N = onmask(x / kf, z / kf, 0)
    g.v = P + N * (lift * U - y)[:, None]
    m.add(g.paint(col).use(mat), bone)


disc(1.95, .022, '#e8a92c', 'glow:#ffb92e', clip_=.62)
disc(1.45, .030, LIT, LG, clip_=.58)
disc(.40, .038, '#2a0f5c', 'bone', rz=1.12, clip_=.60)
m.add(ball((.30 * kf, .12 * kf, .30 * kf), 10, 6).move(*(onmask([-.75], [.10], .040)[0][0])).paint('#ffffff').use('glow:#ffffff'), 'eye.L')

# ---------------------------------------------------------------- hood: deep, drawn to a soft point behind, a rolled gold edge


def _hoodfn(az, el):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    low, bk, fr = smoothstep(-z, .0, 1.0), smoothstep(y, -.1, .95), smoothstep(-y, -.35, .5)
    r = np.stack([x * .50 * (1 + .10 * low), y * np.where(y < 0, .60, .54), z * np.where(z > 0, .60, .70)], -1) * U
    k = np.exp(-(x / .26) ** 2)                                           # a seam runs over the crown like the keel of a boat
    r[..., 2] += U * .115 * k * smoothstep(z, .25, .95)
    r[..., 1] -= U * .20 * np.exp(-((el - .92) / .36) ** 2) * fr * (.35 + .65 * k)             # the peak over the brow
    t = np.exp(-((el - .42) / .36) ** 2) * bk * np.exp(-(x / .42) ** 2)     # the tail of the hood
    r[..., 1] += U * .62 * t ** 1.3; r[..., 2] += U * .02 * t
    fo = .030 * cos(el * 8.5 - np.abs(az) * 2.6) * smoothstep(np.abs(az), .95, 1.7) * smoothstep(1.0 - el, 0, .5) * (1 - .6 * t)
    return m.HC + A(0, .02, 0) * U + r * (1 + fo)[..., None]


HF = Form(m, _hoodfn, 88, 54)
gate = lambda c: (np.sqrt((c.x / 7.5) ** 2 + ((c.z - 150.6) / np.where(c.z > 150.6, 11.6 - .42 * c.ax, 15.5)) ** 2) - 1) * 7
HF.shell(lambda c: lo(hi(gate(c), (c.y + .6) * 1.0), c.z - 134.6), .02, lambda c: ramp([(0, V0), (.45, V1), (1, V2)], .42 + .34 * cos(c.el * 8.5 - c.aa * 2.6) * np.clip(1.25 - c.el, 0, 1) + .014 * (c.z - 150)), G_, trim_r=.024, sink=.07, relax=4)
# the cowl: two soft rolls of cloth round the neck and over the collar bones
a = np.linspace(0, 2 * pi, 72, endpoint=False)
for lay, (rw, cc) in enumerate(((((.34, 141.6), (.46, 140.0), (.58, 137.6), (.67, 135.0), (.68, 133.0), (.65, 132.8), (.52, 135.0), (.34, 138.5)), (V0, V1)),
                               (((.32, 143.8), (.44, 142.6), (.55, 140.4), (.60, 138.0), (.57, 136.4), (.50, 136.8), (.40, 139.0), (.30, 141.0)), (V1, V2)))):
    RW = []
    for q, (r0, z0) in enumerate(rw):
        k = 1 + .030 * cos(a * (5 + 2 * lay) + .9 + lay) * smoothstep(q, 0, 4)
        zc = z0 - (2.2 * np.abs(sin(a)) ** 3 * (1 - lay) + (3.8 - lay) * np.maximum(cos(a), 0) ** 4) * smoothstep(q, 1, 4)
        RW.append(np.stack([r0 * 1.14 * k * sin(a) * U, m.P['neck'][1] - .03 * U - r0 * .88 * k * cos(a) * U, m.M(np.stack([0 * a, 0 * a, zc / 100], 1))[:, 2]], 1))
    g = rings([x for x in np.moveaxis(np.array([spline(np.array(RW)[:, i], 2) for i in range(72)]), 0, 1)])
    q = np.repeat(np.linspace(0, 7, len(g.v) // 72), 72)
    g.col[:, :3] = ramp([(0, cc[0]), (1, cc[1])], np.clip(.40 + .35 * cos(np.tile(a, len(g.v) // 72) * (5 + 2 * lay) + .9 + lay) + .3 * smoothstep(q, 2, 4), 0, 1))
    cw = smoothstep(q, 0, 2.5) * (1 - .55 * lay)
    g.w = ('map', {'chest': cw, 'neck': 1 - cw}, 0)
    m.add(g.use('cloth'))
    c = cord(RW[4], np.stack([sin(a), -cos(a), .2 + 0 * a], 1), .014 * U, 1, True, None, G_)
    c.w = ('map', {'chest': np.full(len(c.v), 1 - .55 * lay), 'neck': np.full(len(c.v), .55 * lay)}, 0)
    m.add(c)

# ---------------------------------------------------------------- coat: waistcoat, body and sleeves in one, lapels, cuffs
opening = lambda c: 1.6 + .19 * np.maximum(c.z - 103, 0) + .10 * np.maximum(103 - c.z, 0)
m.shell(lambda c: lo(c.z - 95, 137 - c.z, c.trunk + 1, opening(c) + 1.1 - c.ax, 2 - c.y), .018, lambda c: ramp([(0, IV2), (.5, IV1), (1, IV)], (c.z - 95) / 34), None, mat='cloth', relax=14)
coat = lambda c: lo(c.z - 96, 139 - c.z, hi(c.trunk, c.arm) + 2, (.80 - c.fo) * 24 + 30 * (c.arm < -2), hi(c.ax - opening(c), c.y + 1))
m.shell(coat, .048, lambda c: ramp([(0, V0), (.55, V1), (1, V2)], np.where(c.arm > 0, 1 - .7 * c.ar, (c.z - 92) / 44)), G_, mat='cloth', relax=10, trim_r=.012,
        lift=lambda c: .035 * smoothstep(c.fo, -.1, .7) * (c.arm > -2))
for x0, z0, R0, tn, fl in ((7.2, 124, 2.0, -70, 1), (8.4, 108.5, 1.6, 110, -1)):               # embroidery on the breast of the coat
    b_ = np.linspace(0, 2 * pi * 1.2, 26); rr_ = R0 * (.12 + .88 * (b_ / b_[-1]) ** 1.2); an = math.radians(tn) + fl * (b_ - b_[-1])
    line(m, [(x0 + r * cos(w), z0 + r * sin(w)) for r, w in zip(rr_, an)][::3], off=.080, r=.0105, mirror=True)
for i in range(4):                                                      # buttons of the waistcoat
    p, n, w = m.spot(.02, 122 - i * 5.6)
    m.stick(ball((.030 * U, .030 * U, .018 * U), 14, 8).paint(G_).use('metal'), (p + n * .032 * U, n, w))
# gauntlets: fencing gloves with a wide cuff
m.shell(lambda c: lo((c.fo - .42) * 24, (.97 - c.fo) * 24, c.arm), .062, lambda c: ramp([(0, IV), (1, IV2)], (c.fo - .4) / .6), G_, mat='skin', trim_r=.012, relax=5,
        lift=lambda c: .085 * smoothstep(c.fo, .86, .42))
m.shell(lambda c: lo(c.hand, (c.fo - .98) * 24), .012, lambda c: ramp([(0, IV2), (1, IV1)], 1.8 - c.fo), None, mat='skin', relax=1)

# ---------------------------------------------------------------- legs: tall boots with a turned top
m.shoes(V0, '#1d0f3c', shaft=None, toe=None)
m.shell(lambda c: lo((c.th - .80) * 40, (1.02 - c.sh) * 37, c.leg), .034, lambda c: ramp([(0, V1), (1, V0)], c.sh), None, mat='skin', relax=6)
m.shell(lambda c: lo((c.th - .70) * 40 + 3.0 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 1.5, (.12 - c.sh) * 37 - 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) + 1.5, c.leg + 3), .060, lambda c: ramp([(0, IV), (1, IV2)], (c.th - .6) * 1.6), G_, mat='skin', double=True, relax=8,
        lift=lambda c: .03 * smoothstep(c.th, .95, .70))

# ---------------------------------------------------------------- coat tails, belt
HEM = lambda a: .93 + .10 * float(smoothstep(abs(a), .7, 1.6)) - .30 * float(np.exp(-((abs(a) - pi) / .22) ** 2))
m.skirt(101, 3.25, 1.05, gap=1.25, pleats=6, col=(V0, V2), inside=IV2, off=.055, deep=.060, nb=12, seg=78, hem=HEM)
_skirt = next(p_ for p_ in m.parts[::-1] if p_.mat == 'cloth' and p_.w[0] == 'map' and 'sk0' in p_.w[1])
from mathutils.bvhtree import BVHTree as _BVH


def cloth_(g):
    """A garment that can be embroidered: its surface, its weights, its nearest points."""
    t = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        t.insert(v, i)
    t.balance()
    return _BVH.FromPolygons([tuple(v) for v in g.v], g.f), {k: np.broadcast_to(v, len(g.v)) for k, v in g.w[1].items()}, t


_tails = cloth_(_skirt)


def ontail(a0, z0, pts, r, off=.006, closed=False, col=G_, sides=5, on=None):
    """Embroidery on the coat tails: pts (across, up) in heads round the angle a0 at the height z0 (heads above the ground)."""
    P, N, I = [], [], []
    _sb, _sw, _st = on or _tails
    r_, t_ = A(sin(a0), -cos(a0), 0), A(cos(a0), sin(a0), 0)
    for x, y in pts:
        o = A(0, m.P['hips'][1], (z0 + y) * U) + t_ * x * U
        h_, n_, _, _ = _sb.ray_cast(Vector(o + r_ * 1.5), Vector(-r_))
        if h_ is None or (np.array(h_) - o) @ r_ < .15 * U:
            continue
        n_ = np.array(n_); n_ = n_ if n_ @ r_ > 0 else -n_
        P.append(np.array(h_)); N.append(n_); I.append(_st.find(h_)[1])
    if len(P) < 5:
        print("  a line misses the cloth", a0, z0); return
    P, N = np.array(P), np.array(N)
    for _ in range(3):
        N[1:-1] = (N[:-2] + N[1:-1] + N[2:]) / 3
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    k_ = np.linspace(0, 1, len(P))
    c = cord(P + N * off * U, N, r * U * (1 if closed else np.minimum(1, .35 + 5 * np.minimum(k_, 1 - k_))), .8, closed, None, col, sides)
    I = np.array(I); J_ = np.repeat(I, sides)
    J_ = J_ if closed else np.concatenate([J_, I[[0, -1]]])
    c.w = ('map', {k: v[J_] for k, v in _sw.items()}, 0)
    m.add(c)


def tendril(cx, cy, R0, tn, fl, coils=1.2, tail=1.5):
    b_ = np.linspace(0, 2 * pi * coils, 16); rr_ = R0 * (.10 + .90 * (b_ / b_[-1]) ** 1.2); an = math.radians(tn) + fl * (b_ - b_[-1])
    P = [(cx + r * cos(w), cy + r * sin(w)) for r, w in zip(rr_, an)]
    e, d, o = np.array(P[-1]), np.array([-sin(an[-1]), cos(an[-1])]) * fl, np.array([cos(an[-1]), sin(an[-1])])
    return P + [tuple(e + d * R0 * k + o * R0 * .4 * k * k) for k in np.linspace(.3, tail, 5)]


for a0, fl in ((1.12, 1), (-1.12, -1)):                                    # vines that climb the front corners of the tails
    ontail(a0, 2.12, tendril(-.10 * fl, 0, .20, 90, fl, tail=2.2), .013)
    ontail(a0, 2.12, tendril(.24 * fl, .10, .13, 60, -fl), .011)
    ontail(a0, 2.12, tendril(-.16 * fl, .52, .11, 100, -fl), .010)
for a0 in (2.45, -2.45):                                                 # and a sign in a ring on each of the back tails
    ontail(a0, 2.08, [(.27 * cos(t), .27 * sin(t)) for t in np.linspace(0, 2 * pi, 30, endpoint=False)], .012, closed=True)
    ontail(a0, 2.08, astro(.20, 32), .012, closed=True)
    ontail(a0, 2.08, tendril(0, .46, .10, -90, 1, tail=.6), .010)
m.panel(0, 100.5, 2.05, .50, (V0, V2), inside=IV2, off=.09, flare=.10, tip=.75)
_front = cloth_(next(p_ for p_ in m.parts[::-1] if p_.mat == 'cloth'))
ontail(0, 3.62, astro(.15, 32) * [.8, 1.25], .011, closed=True, on=_front)
ontail(0, 3.62, arcp(0, 0, .045, 0, 345, 14), .010, closed=True, on=_front)
ontail(0, 4.08, tendril(0, 0, .075, -90, 1, tail=1.6), .010, on=_front)
ontail(0, 3.16, tendril(0, 0, .065, 90, 1, tail=1.6), .010, on=_front)
m.panel(-.98, 100.5, 2.35, .42, (IV2, IV), inside=V1, off=.12, flare=.62, tip=.8)
m.belt(101.3, .115, .075, V0, tilt=1.2, thick=.030)
bk = m.torso(np.zeros(1), 101.3, np.array([.135 * U]))[0]
stone(bk, FRONT, .088, '#ffd05a', 'hips')

# ---------------------------------------------------------------- cape over the left shoulder: from the breast round the back, hem running down behind
CA0, CA1, CN = .50, 4.10, 5                                             # angles (0 front, + her left, pi back), chains
sh_ = m.P['shoulder']
NK = m.P['neck']
zc_ = lambda z: m.M(A(0, 0, z / 100))[2]


def capept(a, q, o=0.0):
    """Point of the cape at the angle a, q 0 (neck) .. 1 (hem); o = outwards."""
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    u = (a - CA0) / (CA1 - CA0)
    s_, c_ = sin(a), cos(a)
    L = (1.75 + .75 * smoothstep(u, .05, .62) - .85 * smoothstep(u, .66, 1.0)) * U        # length below the shoulder
    over = smoothstep(q, 0, .30)                                          # across the shoulder
    down = np.maximum(q - .20, 0) / .80
    rx = .34 + .74 * over ** .8 + .40 * down
    ry = .34 + np.where(c_ > 0, .44, .36) * over ** .8 + np.where(c_ > 0, .22, .55) * down
    fold = .060 * cos(u * 6.5 * 2 * pi) * smoothstep(q, .22, .8)
    rr = 1 + fold
    x = s_ * rx * rr * U + s_ * o
    y = NK[1] - .02 * U - c_ * ry * rr * U - c_ * o
    z = zc_(139.6) - .28 * U * over ** 1.3 * (1 - .15 * np.abs(s_)) - down ** 1.05 * L + o * .3 * (q < .3)
    return np.stack([x, y, z], -1)


ca, cq = np.linspace(CA0, CA1, 79), np.concatenate([np.linspace(0, .30, 9)[:-1], np.linspace(.30, .70, 8), [.764, .776], np.linspace(.84, 1, 4)])
CB = np.linspace(CA0 + .25, CA1 - .25, CN)
for i, a_ in enumerate(CB):
    pr = 'chest'
    p_ = [capept(a_, q) for q in (.30, .62, 1.0)]
    m.bone(f'mc{i}', p_[0], p_[1], pr); m.bone(f'mc{i}b', p_[1], p_[2], f'mc{i}')
    m.soft.append(dict(bones=[f'mc{i}', f'mc{i}b'], w=.42, gain=.5, amp=1.6, phase=i * .5, axis=(cos(a_), sin(a_), 0), most=20))


def capew(a, q):
    f = np.clip((a - CB[0]) / (CB[1] - CB[0]), 0, CN - 1 - 1e-6)
    j, r = f.astype(int), f % 1
    r = smoothstep(r)
    u, u2 = smoothstep(q, .16, .42), smoothstep(q, .45, .78)
    w = {'chest': 1 - u}
    for i in range(CN):
        h = (j == i) * (1 - r) + (j + 1 == i) * r
        w[f'mc{i}'] = u * (1 - u2) * h; w[f'mc{i}b'] = u * u2 * h
    return w


def capenrm(a, q):
    e = 1e-3
    n = np.cross(capept(a + e, q) - capept(a - e, q), capept(a, np.minimum(q + e, 1)) - capept(a, np.maximum(q - e, 0)))
    n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
    out_ = np.stack([sin(a), -cos(a), 0 * a + .6], -1)
    return n * np.sign((n * out_).sum(-1, keepdims=True))


th_ = .012 * U
n_a = len(ca)
rows = [np.vstack([capept(ca, q) + capenrm(ca, np.full(n_a, q)) * th_, (capept(ca, q) - capenrm(ca, np.full(n_a, q)) * th_)[::-1]]) for q in cq]
g = _hk._stitch(rows, True, 180)
aa = np.concatenate([np.tile(np.concatenate([ca, ca[::-1]]), len(cq)), [ca.mean()] * 2])
qq = np.concatenate([np.repeat(cq, 2 * n_a), [0, 1]])
outer = np.concatenate([np.tile(np.arange(2 * n_a) < n_a, len(cq)), [True, True]])
uu = (aa - CA0) / (CA1 - CA0)
g.col[:, :3] = ramp([(0, V0), (.45, V1), (1, V2)], np.clip(.25 + .40 * (cos(uu * 6.5 * 2 * pi) * .5 + .5) * smoothstep(qq, .1, .6) + .40 * smoothstep(qq, .45, 0), 0, 1))
band = smoothstep(qq, .766, .774)
g.tint(IV, band * outer * .96)
g.col[~outer, :3] = rgb(IV2)
g.w = ('map', capew(aa, qq), 0)
m.add(g.use('cloth'))


def capecord(a, q, r, col=G_, lift=1.0, mat='metal'):
    a, q = np.broadcast_arrays(np.asarray(a, float), np.asarray(q, float))
    N = capenrm(a, q)
    c = cord(capept(a, q) + N * th_ * lift, N, r * U, .9, False, None, col, 6, mat)
    c.w = ('map', capew(np.concatenate([np.repeat(a, 6), a[:1], a[-1:]]), np.concatenate([np.repeat(q, 6), q[:1], q[-1:]])), 0)
    m.add(c)


capecord(ca, 1.0, .015, lift=0); capecord(ca, .77, .010)
qe = np.linspace(.17, 1, 26)
capecord(np.full(26, CA0), qe, .014, lift=0); capecord(np.full(26, CA1), qe, .014, lift=0)
capecord(ca, .0, .020, lift=0)
for i in range(13):                                                      # runes along the pale border
    a0 = CA0 + (i + .5) / 13 * (CA1 - CA0)

    def fn(x, y, a0=a0):
        R = np.linalg.norm(capept(a0 + .01, .88) - capept(a0 - .01, .88)) / .02
        LL = np.linalg.norm(capept(a0, .92) - capept(a0, .84)) / .08
        a, q = a0 - x / R * 1, .885 - y / LL
        fn.aq = (a, q)
        N = capenrm(a, q)
        return capept(a, q) + N * th_ * 1.1, N
    for st in SIGN[i % 8]:
        q_ = np.array([(x, y, 0.) for x, y in st]) * .150 * U
        q_ = q_[::2] if len(q_) > 12 else q_
        q_ = np.array([q_[0] + (q_[-1] - q_[0]) * t for t in np.linspace(0, 1, 6)]) if len(q_) == 2 else q_
        P, N = fn(-q_[:, 0], q_[:, 1])
        c = cord(P, N, .016 * U, .6, False, None, V1, 5, 'bone')
        a, q = fn.aq
        c.w = ('map', capew(np.concatenate([np.repeat(a, 6), a[:1], a[-1:]]), np.concatenate([np.repeat(q, 6), q[:1], q[-1:]])), 0)
        m.add(c)
# the clasp on the breast
cp = capept(CA0 + .06, .20) + A(-.02, -.06, 0) * U
stone(cp, (.15, -1, .35), .090, '#ffd05a', 'chest')

_sk0 = m._skirts


def skirts(D):
    """Coat tails give way to the legs, the cape gives way to the left arm."""
    out = _sk0(D)
    H_ = D('chest').to_3x3().inverted()
    s0, e0, w0 = (Vector(m.bones[b][0]) for b in ('upper.L', 'fore.L', 'hand.L'))
    E_ = D('upper.L') @ e0
    v = [H_ @ (E_ - D('upper.L') @ s0), H_ @ (D('fore.L') @ w0 - E_)]
    an_ = np.zeros((CN, 2))
    for i, a_ in enumerate(CB):
        r_ = Vector((sin(a_), -cos(a_), 0))
        for k, x in enumerate(v):
            an_[i, k] = max(0, math.degrees(math.atan2(x.dot(r_), max(-x.z, .12 * x.length))) - 10)
    an_ = np.stack([58 * np.tanh(an_[:, 0] / 58), 66 * np.tanh(an_[:, 1] / 66)], 1)
    an_ = .5 * an_ + .25 * np.vstack([an_[:1], an_[:-1]]) + .25 * np.vstack([an_[1:], an_[-1:]])          # neighbours share the lift, so the cloth never tears
    for i, a_ in enumerate(CB):
        ax_ = Vector((-cos(a_), -sin(a_), 0))
        out[f'mc{i}'] = deg(Quaternion(ax_, math.radians(an_[i, 0])))
        out[f'mc{i}b'] = deg(Quaternion(ax_, math.radians((an_[i, 1] - an_[i, 0]) * .8)))
    return out


m._skirts = skirts
# a circle of signs on the back of the cape


def onback(x, y):
    R_ = 4.6 * U * .25
    a, q = 2.86 - x / (1.02 * U), .47 - y / (2.9 * U)
    onback.aq = (a, q)
    N = capenrm(a, q)
    return capept(a, q) + N * th_ * 1.2, N


def backcord(x, y, r, closed=False, col=G_):
    P, N = onback(np.asarray(x, float), np.asarray(y, float))
    a, q = onback.aq
    c = cord(P, N, r * U, .8, closed, None, col, 6)
    tl = [] if closed else [0, -1]
    c.w = ('map', capew(np.concatenate([np.repeat(a, 6), a[tl]]) if tl else np.repeat(a, 6), np.concatenate([np.repeat(q, 6), q[tl]]) if tl else np.repeat(q, 6)), 0)
    m.add(c)


t = np.linspace(0, 2 * pi, 44, endpoint=False)
backcord(.52 * U * cos(t), .52 * U * sin(t), .014, True); backcord(.33 * U * cos(t), .33 * U * sin(t), .009, True)
for k in range(8):
    b0 = 2 * pi * k / 8
    backcord(np.linspace(.36, .49, 5) * U * cos(b0), np.linspace(.36, .49, 5) * U * sin(b0), .012)
st = astro(.29) * U
backcord(st[:, 0], st[:, 1], .013, True)                                 # a star with drawn-in sides, a small ring in its heart
st = np.array(arcp(0, 0, .075, 0, 345, 16)) * U
backcord(st[:, 0], st[:, 1], .012, True)

# right shoulder: two smooth shells
for k, (e_, of) in enumerate(((.46, .088), (.24, .122))):
    m.shell(lambda c, e_=e_: lo((e_ - c.up) * 29 + 1.6 * cos(np.arctan2(c.y - 1, 1)) , -c.x - 13.4 + 1.0 * k, c.arm + 4.5, 142 - c.z), of, lambda c: ramp([(0, V2), (1, V0)], np.clip(c.up, 0, .5) * 1.7), G_, mat='bone', relax=12, trim_r=.013, double=k == 0)

# ---------------------------------------------------------------- the rapier: a gold cup and swept rings; the blade is a line of light
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Fq = lambda *q: np.array([B(*x) for x in q])
BL = 3.9
m.bone('sword', B(0, 0, .30), B(0, 0, .30 + BL), 'hand.R')
m.add(rod(Fq((0, 0, -.26), (0, 0, .20)), .040 * U).paint(V0).use('skin'), 'hand.R')
h = np.linspace(0, 1, 44)
m.add(cord(g_ + np.outer(.043 * U * cos(h * 26), side) + np.outer(.043 * U * sin(h * 26), pn) + np.outer((-.22 + .40 * h) * U, ax), np.outer(cos(h * 26), side) + np.outer(sin(h * 26), pn), .009 * U, 1, False, None, G_), 'hand.R')
m.add(lathe([(0, -.13 * U), (.055 * U, -.12 * U), (.082 * U, -.06 * U), (.060 * U, -.005 * U), (.035 * U, .02 * U), (0, .02 * U)], 22, 3, 180).aim(B(0, 0, -.27), ax, side).paint(G_).use('metal'), 'hand.R')
cup = [(.05, .255), (.16, .22), (.255, .12), (.300, -.01), (.315, -.02), (.312, .005), (.268, .14), (.168, .245), (.05, .282)]
g = lathe([(r * U, z * U) for r, z in cup], 36, 2, 180)
m.add(g.aim(g_ + ax * .10 * U, ax, side).grad(G2_, '#ffe09a', tuple(ax)).use('metal'), 'hand.R')
for q_ in (1, -1):                                                       # quillons with round ends
    m.add(rod(Fq((0, 0, .33), (q_ * .20, 0, .37), (q_ * .40, 0, .33), (q_ * .52, 0, .42)), [.026 * U, .022 * U, .020 * U, .026 * U], 12, 5).paint(G_).use('metal'), 'hand.R')
    m.add(ball(.044 * U, 14, 8).move(*B(q_ * .525, 0, .44)).paint(G_).use('metal'), 'hand.R')
q = np.linspace(0, 1, 16)                                                # knuckle bow
m.add(rod(np.array([B(.0, -.31 * sin(pi * t) ** .75 * 1.0, .22 - .50 * t) for t in q]), .020 * U, 10, 2).paint(G_).use('metal'), 'hand.R')
m.add(lathe([(.034 * U, 0), (.050 * U, .03 * U), (.036 * U, .10 * U), (.024 * U, .17 * U), (.0, .19 * U)], 20, 3, 180).aim(B(0, 0, .36), ax, side).paint(G_).use('metal'), 'hand.R')
t = np.linspace(0, 1, 24)
g = tube([B(0, 0, .48 + (BL - .23) * x) for x in t], U * np.maximum(.036 * (1 - t ** 5) ** .8, .001), 12, 1, sharp=180).paint(WHITE)
m.add(g.use('glow:#fff2c0'), 'sword')
for e0, e1 in ((.40, .62),):                                             # where the light leaves the hilt
    m.add(tube([B(0, 0, .48), B(0, 0, .62), B(0, 0, .86)], [.052 * U, .050 * U, .030 * U], 14, 5, sharp=180).paint(LIT).use(LG), 'sword')
RUN = []
for i in range(5):                                                       # runes that run along the blade, each on its own bone
    z0 = .85 + i * .47
    c0 = B(0, 0, z0)
    b = m.bone(f'run{i}', c0, c0 + ax * .1 * U, 'sword')
    s_ = 1 if i % 2 else -1

    def fn(x, y):
        P = c0 + np.outer(x + s_ * .17 * U, side) + np.outer(y, ax)
        return P, np.tile(pn, (len(P), 1))
    for c in sign(i, fn, .34 * U, .019 * U, LG, LIT, 1, 4, 1):
        m.add(c, b)
    RUN.append(b)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.3, up='root'):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, up)


def light(P, r, n, core=WHITE, halo='#8a4dff', k=2.4, sides=8, ends=True):
    """A stroke of light: a bright core in a violet shine."""
    P = np.asarray(P, float)
    t = np.linspace(0, 1, len(P))
    w = np.minimum(1, .15 + 6 * np.minimum(t, 1 - t)) if ends else np.ones(len(P))
    g = tube(P, r * w, sides, 1, sharp=180).paint(core).use('glow:#ffe9b0')
    m.add(g, n)
    g = tube(P[::2] if len(P) > 12 else P, (r * w * k)[::2] if len(P) > 12 else r * w * k, 6, 1, sharp=180).paint(halo, alpha=.20).use('fx')
    m.add(g, n)


END, SZ = A(0, -2.75, 1.30), .95                                         # the drawn eye that she writes with three thrusts
W3 = lambda x, z, y=0.: END + A(x * SZ, y, z * SZ)
lid = lambda P: np.array([W3(x, z) for x, z in spline(np.array(P, float), 4)])
ST = [lid([(-1.05, -.06), (-.60, .26), (0, .42), (.60, .26), (1.05, -.06)]),
      lid([(.86, .02), (.50, -.28), (0, -.42), (-.50, -.28), (-.86, .02)]),
      lid([(0, 1.05), (0, .4), (0, -.4), (0, -1.15)])]
for i, P in enumerate(ST):
    fxb(f'fx_st{i}', P[0], P[-1] - P[0])
    light(P, .042, f'fx_st{i}')
fxb('fx_eye', END)
m.add(Geo(np.vstack([[W3(0, 0)], [W3(.25 * cos(q), .25 * sin(q)) for q in np.linspace(0, 2 * pi, 40, endpoint=False)]]), [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)],
          np.vstack([np.append(rgb('#fff6cf'), 1)] + [np.append(rgb('#ffb92e'), .75)] * 40), mat='fx', sharp=180), 'fx_eye')
m.add(ring(.25 * SZ, .020, 40, 8, sharp=180).aim(END, FRONT).paint(LIT).use(LG), 'fx_eye')
fxb('fx_star', END)
m.add(star(1.25, 8, .10, '#ffffff', '#ffd980').aim(END, FRONT, UP), 'fx_star')
m.add(star(.9, 4, .12, '#ffffff', '#c9a4ff').aim(END + A(0, .03, 0), (1, -.02, 0), UP), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.90, .15, 64, '#fff3c4', '#a066ff', 1, 0).aim(END, FRONT, UP), 'fx_ring')
fxb('fx_ring2', END)
m.add(disc_ring(.80, .06, 64, '#ffffff', '#ffe28a', 1, .1).aim(END, FRONT, UP), 'fx_ring2')
FLY = []
for i in range(8):                                                       # signs that fly out of the burst
    b0 = 2 * pi * i / 8 + .3
    d = A(cos(b0), -.25 + .5 * (i % 2), sin(b0))
    fxb(f'fx_sg{i}', END)
    for c in sign(i, lambda x, y: (END + np.outer(x, A(1, 0, 0)) + np.outer(y, UP), np.tile(FRONT, (len(x), 1))), .26, .017, LG, LIT, 1, 4, 1):
        m.add(c, f'fx_sg{i}')
    FLY.append(unit(d))
RAYS = []
for i, (x, z) in enumerate(((.0, .32), (0, -.40), (0, .0))):              # the light that leaves the point in each thrust
    o, e = A(-.04, -1.55, 1.30), W3(x, z)
    fxb(f'fx_ray{i}', o, e - o)
    d = e - o
    m.add(tube([o - d * .25, o + d * .1, o + d * .7, e], [.004, .040, .028, .004], 10, 6, sharp=180).paint(WHITE).use('glow:#fff2c0'), f'fx_ray{i}')
    m.add(tube([o - d * .1, o + d * .2, o + d * .7, e], [.01, .11, .07, .01], 12, 6, sharp=180).paint('#9a63ff', alpha=.22).use('fx'), f'fx_ray{i}')
    q = np.linspace(0, 1, 40)
    P = o + np.outer(.05 + q * .8, d) + np.outer(.13 * sin(pi * q) * cos(q * 15), A(1, 0, 0)) + np.outer(.13 * sin(pi * q) * sin(q * 15), UP)
    m.add(tube(P, .012 * sin(pi * q) + .001, 6, 1, sharp=180).paint(LIT).use(LG), f'fx_ray{i}')
GC, GR = A(0, -1.30, 1.10), .74                                          # the circle she draws to defend
NSEG = 14
for i in range(NSEG):
    a0 = pi / 2 - 2 * pi * i / NSEG
    P = np.array([GC + GR * A(cos(x), 0, sin(x)) for x in np.linspace(a0 + .02, a0 - 2 * pi / NSEG - .02, 7)])
    fxb(f'fx_seg{i}', P[0], P[-1] - P[0], .2)
    light(P, .024, f'fx_seg{i}', ends=False)
fxb('fx_ward', GC)
m.add(disc_ring(GR * .97, GR * .50, 72, '#a066ff', '#cfa8ff', .62, .10).aim(GC, FRONT, UP), 'fx_ward')
m.add(disc_ring(GR * .48, .030, 64, '#fff3c4', '#ffe28a', 1, .5).aim(GC, FRONT, UP), 'fx_ward')
fxb('fx_wsign', GC)
for i in range(8):
    b0 = 2 * pi * i / 8
    o, up_ = GC + GR * .735 * A(cos(b0), 0, sin(b0)), A(cos(b0), 0, sin(b0))
    sd_ = np.cross(up_, FRONT)
    for c in sign(i, lambda x, y: (o + np.outer(x, sd_) + np.outer(y, up_), np.tile(FRONT, (len(x), 1))), .24, .014, LG, LIT, 1, 4, 1):
        m.add(c, 'fx_wsign')
fxb('fx_wstar', GC)
for k in range(4):
    b0 = pi * k / 4
    d = A(cos(b0), 0, sin(b0)) * GR * .45
    light(np.array([GC + d * t for t in np.linspace(-1, 1, 9)]), .011, 'fx_wstar', k=2, sides=6)
fxb('fx_hit', GC)
m.add(disc_ring(GR * 1.10, .10, 72, '#ffffff', '#c9a4ff', 1, 0).aim(GC, FRONT, UP), 'fx_hit')
fxb('fx_floor', (0, 0, .03))                                             # the circle on the ground from which she rises
m.add(disc_ring(.92, .07, 72, '#ffffff', LIT, 1, .2).move(0, 0, .03), 'fx_floor'); m.add(disc_ring(.62, .035, 64, '#ffffff', LIT, 1, .2).move(0, 0, .03), 'fx_floor')
m.add(disc_ring(.90, .28, 72, '#a066ff', '#a066ff', .45, .0).move(0, 0, .024), 'fx_floor')
for i in range(8):
    b0 = 2 * pi * i / 8
    up_ = A(cos(b0), sin(b0), 0); o = up_ * .74 + UP * .035
    for c in sign(i + 2, lambda x, y: (o + np.outer(x, np.cross(up_, UP)) + np.outer(y, up_), np.tile(UP, (len(x), 1))), .20, .013, LG, LIT, 1, 4, 1):
        m.add(c, 'fx_floor')
MO = []
for i in range(6):                                                       # signs that rise round her
    b0 = 2 * pi * i / 6 + .5
    o = A(.62 * cos(b0), .62 * sin(b0), .10)
    MO.append(fxb(f'fx_up{i}', o))
    for c in sign(i, lambda x, y: (o + np.outer(x, A(-sin(b0), cos(b0), 0)) + np.outer(y, UP), np.tile(A(cos(b0), sin(b0), 0), (len(x), 1))), .20, .013, LG, LIT, 1, 4, 1):
        m.add(c, MO[-1])

# ---------------------------------------------------------------- posture and moves
BACKH = quat((10, 0, 60))


def arms(p, tip, sword, palm=(.9, -.3, 0), left=None, lpole=(.8, .7, -.3), pole=(-.8, .5, -.7)):
    """The rapier hand at `sword`, the blade along `tip`; the free hand at `left`."""
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


def runes(cycles=1):
    def live(a, f):
        for i, b in enumerate(RUN):
            t = (i / 5 + cycles * f / a.L) % 1
            a.put(b, a.at('sword', B(0, 0, .95 + 2.65 * t)), None, max(float(smoothstep(t, 0, .10) * smoothstep(t, 1, .88)), .001))
    return live


READY = arms(m.fight(-1, .06, .62, 26, 2), (-.30, -.80, .30), A(-.34, -.46, 1.10), (.9, -.3, 0), A(.40, .02, .92))
m.stance(READY)
BREATH = arms(m.fight(-1, .10, .62, 23, 3), (-.26, -.80, .36), A(-.34, -.47, 1.12), (.9, -.3, 0), A(.405, .01, .918))
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 78), runes(1), loop=True, step=3)

ATT, H1, H2, HIT = 72, 13, 22, 33


def thrust(z, y, x=-.04, lean=12, deep=.75, turn=52, step_=-1.2):
    e = W3(0, z) if z else END
    h = A(x, y, 1.27)
    return arms(m.fight(-1, deep, 1.35, turn, lean, (0, step_)), unit(e - h), h, (.2, 0, -1), A(.52, .30 + step_ * .1, 1.18), (.5, .5, .6), (-.7, .2, -.7))


def cock(step_=-.9, z=0):
    h = A(-.26, -.42 + step_ * .25 + .10, 1.34)
    return arms(m.fight(-1, .40, 1.15, 40, 4, (0, step_)), unit(W3(0, z) - h), h, (.3, 0, -1), A(.42, .02 + step_ * .2, 1.12), (.8, .5, -.4), (-1, .5, .1))


COIL = arms(m.fight(-1, .35, .85, 30, -2, (0, .35)), (.05, -1, -.02), A(-.32, .10, 1.40), (.3, 0, -1), A(.34, -.34, 1.16), (.8, .2, -.8), (-1, .6, .1))
BACK = arms(m.fight(-1, .22, .80, 25, 4, (0, -.45)), (-.45, -.70, -.40), A(-.40, -.60, 1.02), (.8, -.2, -.4), A(.36, .08, .95))
K = m.blink({}, 60)
for i, h_ in enumerate((H1, H2, HIT)):
    show(K, f'fx_ray{i}', (h_ - 3, (.4, .1, .4)), (h_, (1, 1, 1)), (h_ + 3, (.8, 1, .8)), (h_ + 6, (.05, 1, .05)))
    if i < 2:
        show(K, f'fx_st{i}', (h_ - 1, .05), (h_ + 5, 1.0, (0, 0, 0)), (HIT + 9, 1.0, (0, 0, 0)), (HIT + 11, (1.1, 1.0, 1.1), (0, 0, 0)), (HIT + 15, (.05, 1, .05), (0, 0, 0)))
show(K, 'fx_st2', (HIT - 2, .05), (HIT + 1, 1.0), (HIT + 9, 1.0), (HIT + 15, (.05, 1, .05)))
show(K, 'fx_eye', (HIT - 1, .1), (HIT + 3, 1.15), (HIT + 8, 1.0), (HIT + 12, 1.7), (HIT + 15, 0))
show(K, 'fx_star', (HIT, .2), (HIT + 4, 1.0), (HIT + 9, 1.25, (0, 0, 0), (0, 25, 0)), (HIT + 14, 0, (0, 0, 0), (0, 40, 0)))
show(K, 'fx_ring', (HIT + 2, .15), (HIT + 9, 1.25), (HIT + 14, 1.45), (HIT + 17, 0))
show(K, 'fx_ring2', (HIT + 5, .2), (HIT + 12, 1.5), (HIT + 17, 1.75), (HIT + 19, 0))
for i, d in enumerate(FLY):
    s_ = .95 + .3 * (i % 3)
    show(K, f'fx_sg{i}', (HIT + 2, .3, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.25, tuple(d * .75 * s_), (0, 20, 0)), (HIT + 16, 1.0, tuple(d * 1.1 * s_), (0, 35, 0)), (HIT + 23, 0, tuple(d * 1.25 * s_), (0, 45, 0)))
m.play('attack', ATT, {7: COIL, H1: thrust(.32, -1.12, step_=-.7, deep=.5), H1 + 4: cock(-.75), H2: thrust(-.40, -1.28, step_=-1.1, deep=.65), H2 + 5: cock(-1.0), H2 + 7: cock(-1.0),
                       HIT: thrust(0, -1.50, lean=15, deep=.95, turn=58, step_=-1.75), HIT + 11: thrust(0, -1.52, lean=16, deep=.97, turn=60, step_=-1.78), 58: BACK}, K, runes(2), hit=HIT)

DEF, GA, GB = 66, 18, 48
HC_ = A(-.10, -.44, 1.16)


def aimc(t, r=GR, deep=.35, w=1.0):
    """The point of the blade on the circle at the angle t (0 top, clockwise as she sees it)."""
    e = GC + r * A(sin(t), 0, cos(t))
    h = HC_ + A(sin(t), 0, cos(t)) * .10
    return arms(m.fight(-1, deep, 1.0, 34, 4, (0, .10)), unit(e - h), h, (.5, 0, -.8), A(.40, .22, 1.02), (.8, .6, -.2), (-.9, .4, -.6))


KEEP = arms(m.fight(-1, .50, 1.15, 36, 7, (0, .28)), (.42, -.42, .86), A(-.26, -.36, 1.08), (.7, -.6, 0), A(.30, -.42, 1.20), (.9, .4, -.5), (-.9, .5, -.6))
PUSH = arms(m.fight(-1, .56, 1.18, 38, 12, (0, .46)), (.42, -.40, .86), A(-.26, -.28, 1.05), (.7, -.6, 0), A(.29, -.33, 1.18), (.9, .4, -.5), (-.9, .5, -.6))
K = m.blink({}, 29, shut=.35)
NEAR = A(0, .34, .04)
for i in range(NSEG):
    f0 = 5 + round(11 * i / NSEG)
    show(K, f'fx_seg{i}', (f0, .1, (0, 0, 0)), (f0 + 2, 1, (0, 0, 0)), (GA, 1, (0, 0, 0)), (GA + 5, 1, tuple(NEAR)), (28, 1, tuple(NEAR + A(0, .08, 0))), (GB, 1, tuple(NEAR)), (GB + 3 + i % 4, 0, tuple(NEAR)))
show(K, 'fx_ward', (GA - 3, .15, (0, 0, 0)), (GA + 5, 1.0, tuple(NEAR)), (28, 1.0, tuple(NEAR + A(0, .08, 0))), (GB, 1, tuple(NEAR)), (GB + 6, 0, tuple(NEAR)))
show(K, 'fx_wsign', (GA - 2, .15, (0, 0, 0), (0, -60, 0)), (GA + 6, 1.0, tuple(NEAR), (0, 0, 0)), (GB, 1, tuple(NEAR), (0, 80, 0)), (GB + 6, 0, tuple(NEAR), (0, 110, 0)))
show(K, 'fx_wstar', (GA - 1, .1, (0, 0, 0), (0, 0, 0)), (GA + 6, 1.0, tuple(NEAR), (0, -10, 0)), (GB, 1, tuple(NEAR), (0, -60, 0)), (GB + 5, 0, tuple(NEAR), (0, -80, 0)))
show(K, 'fx_hit', (26, .4, tuple(NEAR)), (31, 1.05, tuple(NEAR)), (37, 1.35, tuple(NEAR)), (39, 0, tuple(NEAR)))
m.play('defend', DEF, {4: aimc(0), 7: aimc(pi / 2), 10: aimc(pi), 13: aimc(1.5 * pi), 16: aimc(2 * pi), GA + 5: KEEP, 25: KEEP, 29: PUSH, 36: KEEP, GB: KEEP}, K, runes(1), guard=(GA, GB))

# ---- summon: the salute. She stands with bowed head over a circle of signs, hilt before the mask, no blade; the eye opens, the light leaps out of the hilt, she sweeps it down
SUM, LEAP = 60, 20


def salute(bow=1.0, z=1.33, x=-.045):
    p = m.stand(1, 0, .45, 0, .45)
    p['spine'] = (3 * bow, 0, 0); p['chest'] = (4 * bow, 0, 2); p['neck'] = (10 * bow, 0, 0); p['head'] = (12 * bow - 4 * (1 - bow), 0, 0)
    return arms(p, (0, -.10, 1), A(x, -.36, z), (.35, .9, 0), A(.29, .10, .80), (.8, .6, -.3), (-1, .1, -.6))


CUT = arms(m.fight(-1, .22, .90, 34, 5, (0, -.10)), (-.72, -.42, -.55), A(-.52, -.40, .98), (.6, -.7, 0), A(.42, .16, 1.0))
K = {}
for f_, v in ((0, .04), (12, .04), (17, 1.35), (24, 1.1), (SUM, 1)):
    K.setdefault(f_, {})['eye.L'] = dict(scale=(1, v, 1))
for f_, v in ((0, .004), (LEAP - 3, .004), (LEAP + 1, 1.22), (LEAP + 4, .95), (LEAP + 7, 1), (SUM, 1)):
    K.setdefault(f_, {})['sword'] = dict(scale=(1, v, 1))
show(K, 'fx_floor', (1, .3, (0, 0, 0), (0, 0, 0)), (12, 1.0, (0, 0, 0), (0, 0, 50)), (34, 1.0, (0, 0, 0), (0, 0, 110)), (44, 0, (0, 0, 0), (0, 0, 150)))
for i, b in enumerate(MO):
    f0 = 4 + 2 * i
    show(K, b, (f0, .2, (0, 0, 0), (0, 0, 0)), (f0 + 8, 1.1, (0, 0, .55), (0, 0, 60)), (f0 + 20, .9, (0, 0, 1.35), (0, 0, 140)), (f0 + 27, 0, (0, 0, 1.75), (0, 0, 180)))
TOPS = A(-.045, -.40, 1.55)
show(K, 'fx_star', (LEAP - 2, .1, tuple(TOPS - END)), (LEAP + 2, .52, tuple(TOPS - END)), (LEAP + 8, 0, tuple(TOPS - END)))
show(K, 'fx_ring2', (LEAP - 1, .1, tuple(TOPS - END)), (LEAP + 6, .75, tuple(TOPS - END)), (LEAP + 9, 0, tuple(TOPS - END)))
S0 = salute()
S1 = salute(0, 1.40)
m.play('summon', SUM, {0: S0, 13: S0, LEAP: S1, LEAP + 9: S1, LEAP + 17: CUT, LEAP + 22: CUT, SUM: READY}, K, runes(1))


def card():
    """Blade up beside her, the cape in the wind, the signs awake."""
    p = arms(m.fight(-1, .10, .72, 34, 1), (-.62, -.22, .75), A(-.40, -.50, 1.24), (.75, -.65, .1), A(.50, .10, 1.02), (.6, .6, -.5), (-.9, .4, -.6))
    p['head'] = (-1, -3, -2)
    K = {f: {} for f in (0, 4, 8)}
    for f in K:
        for i in range(CN):
            K[f][f'mc{i}'] = (6, -5, 0); K[f][f'mc{i}b'] = (10 - 2 * i, -8, 0)
    m.play('card', 8, {0: p, 4: p, 8: p}, K, runes(1), soft=[])


m.card_pose = card
if '--count' in sys.argv:
    m._dress(); C_ = {}
    for f_ in m._forms:
        f_._dress()
    for p_ in m.parts:
        k_ = ('fx ' if p_.w[0] != 'map' and str(list(p_.w[1])[0]).startswith('fx') else '') + p_.mat + (' form' if len(p_.v) > 1500 else '')
        C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
    print(sorted(C_.items(), key=lambda x: -x[1])); print(sorted([sum(len(x) - 2 for x in p_.f) for p_ in m.parts])[-22:]); sys.exit()
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        if not clip:
            m.stance(m.stand(1))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 800)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=20, pitch=-4, zoom=1.22), ao_tint='#3a2a6a', ao=0 if DRAFT else .5, soft=1)
