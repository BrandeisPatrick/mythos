"""Heliantheon, Gate of the Sun: Heliandros and Gorrath in one body. A temple guardian of honey marble and gold with the horns of the bull on his
shoulders and the crown of rays on a calm mask. His shield is a gate as tall as he is, his mace is its key. The broken ring of light lies in two
halves on the doors and in two halves behind his head.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
from mathutils import noise

m = Human('heliantheon', 'Heliantheon, Gate of the Sun', H=3.42, build=dict(BUILD['big'], mix=1.12, wide=1.30, heads=8.3, arm=1.14, legs=1.02), deck='Myth', role='fusion', attribute='LIGHT', type='Warrior', level=8,
          atk=2600, defense=3200, accent='#ffd977', range='melee', reach=4.4,
          lore='The maze had one way in and the dawn had one way out, and the day they met he was standing in it. '
               'He has opened the gate for the sun every morning since, and closed it behind whoever came to stop him.')
m.budget = 120000
THIN = .36
U = m.U
A0, A1, A2, A3 = '#8e5f18', '#dca632', '#f8cc58', '#fff0b8'               # gold
M0, M1, M2, M3 = '#a87f42', '#dcb877', '#f3dcae', '#fff8e6'               # honey marble
B0, B1 = '#5b3a18', '#8f6428'                                             # bronze
EDGE = '#ffdd80'
SUIT = '#5c4326'
GL, GL1, GL2 = '#ffd977', '#ffab32', '#fff6d0'                            # the light of the gate
gs = lambda q, s: np.exp(-(q / s) ** 2)
_cord0 = cord


def cord(P, N, r=.01, flat=1.0, closed=False, W=None, col='#f2c14e', sides=6, mat='metal'):
    g = _cord0(P, N, r, flat, closed, W, col, 5 if sides < 10 else 6, mat)
    g.sharp = 181                                                          # the mark of line work: it is never thinned, so it stays smooth
    return g


gold = lambda t: ramp([(0, A0), (.35, A1), (.75, A2), (1, A3)], np.clip(t, 0, 1))
RAY = (np.array([0, .08, .35, .70, .90, .975, 1.0]), np.array([.70, .95, .82, .52, .29, .17, .06]))


def vein(P, k=1.0):
    """Soft veins of a stone at points P (metres): 0..1."""
    out = np.empty(len(P))
    for i, p in enumerate(P):
        v = Vector(p) * 1.15 * k
        w = noise.noise(v * .8 + Vector((3.1, 0, 7)))
        out[i] = noise.noise(v + Vector((w, w * 1.7, -w)) * 1.4)
    return gs(out, .045)


def marble(t):
    """Colour function for a shell: honey marble, lighter upwards by t(c), with golden veins."""
    def f(c):
        P = np.stack([c.x, c.y, c.z], 1) / 48
        col = ramp([(0, M0), (.35, M1), (.75, M2), (1, M3)], np.clip(t(c), 0, 1))
        w = vein(P)[:, None] * .55
        return col * (1 - w) + np.array(rgb('#c08a3a')) * w
    return f


def stone_(g, k=1.0):
    """Marble for a free part whose colour is already painted."""
    w = vein(g.v * 1.0, k)[:, None] * .5
    g.col[:, :3] = g.col[:, :3] * (1 - w) + np.array(rgb('#c08a3a')) * w
    return g.use('bone')


m.hands(left=215, right=232)
for q_ in (1, -1):
    _g, _a, _p = m.grip[q_]
    m.grip[q_] = (_g - q_ * np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit(SUIT)

# ---------------------------------------------------------------- the mask: calm, closed, light behind the lids
FS = .400 * U
FO, FN = m.HC + A(0, -.135, .0) * U, A(0, -1, 0)


def face_d(x, y):
    ax = np.abs(x)
    d = .92 * np.sqrt(np.maximum(1 - (x / 1.06) ** 2 - ((y + .02) / 1.52) ** 2, .003)) ** .80
    nose = gs(ax, .12 + .07 * smoothstep(y, .05, -.28)) * (.13 + .22 * smoothstep(y, .42, -.27)) * smoothstep(y, -.44, -.32) * smoothstep(y, .80, .45)
    sock = -.12 * gs(ax - .42, .26) * gs(y - .20, .15) + .045 * gs(ax - .43, .20) * gs(y - .17, .085)
    brow = .10 * gs(y - (.44 - .10 * (ax - .42) ** 2), .085) * smoothstep(ax, .98, .78)
    lips = .050 * gs(ax, .27) * (gs(y + .635, .058) + 1.05 * gs(y + .755, .062))
    chin = .15 * gs(ax, .34) * gs(y + 1.12, .20)
    cheek = .06 * gs(ax - .62, .20) * gs(y + .12, .20)
    return d + nose + sock + brow + lips + chin + cheek


def seat(g, o, n, up, s=1.0):
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v * s @ np.array([x, up, n]) + np.asarray(o, float)
    return g


n, k = 47, 61
s_ = np.linspace(-1, 1, n); s_ = s_ * (.72 + .28 * s_ ** 2)
S, T = np.meshgrid(s_, np.linspace(-1, 1, k))
x, y = S * np.sqrt(1 - T ** 2 / 2), T * np.sqrt(1 - S ** 2 / 2) * 1.40
x = x * (1 - .13 * smoothstep(-y, .25, 1.4))
d = face_d(x, y)
i = np.arange(n * k).reshape(k, n)
F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
FP = np.stack([x, y, d], -1).reshape(-1, 3)
g = Geo(FP.copy(), F, mat='metal', sharp=180)
c = np.clip(.55 + .22 * y / 1.4 + 1.0 * (d - .92 * np.sqrt(np.maximum(1 - (x / 1.06) ** 2 - ((y + .02) / 1.52) ** 2, .003)) ** .80 - .03), 0, 1)
g.col[:, :3] = gold(c.ravel())
g.tint(A0, (np.exp(-((y + .695) / .022) ** 2) * smoothstep(np.abs(x), .34, .24)).ravel() * .85)
m.add(seat(g, FO, FN, UP, FS), 'head')
rim_ = np.concatenate([i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]])[::2]
m.add(seat(cord(FP[rim_], FP[rim_] * [1, 1, 0] + [0, 0, .3], .060, 1, True, None, A3, 8), FO, FN, UP, FS), 'head')
fp = lambda a, b, h=0.0: FO + (A(1, 0, 0) * a + UP * b + FN * (float(face_d(np.array(float(a)), np.array(float(b)))) + h)) * FS


def fline(pts, r, col, lift=.01, mat='metal'):
    q = spline(np.array([(a, b, 0) for a, b in pts], float), 6)
    P = np.array([fp(a, b, lift) for a, b, _ in q]); w_ = np.linspace(0, 1, len(P))
    m.add(cord(P, P - (FO + A(0, .2 * U, 0)), r * FS * np.minimum(1, .2 + 4 * np.minimum(w_, 1 - w_)), .8, False, None, col, 8, mat), 'head')


for q, nm in ((1, '.L'), (-1, '.R')):
    ex, ey = .43, .165
    c = fp(q * ex, ey)
    m.bone('eye' + nm, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    ox = cos(t) * .235; oy = np.where(sin(t) > 0, .42, .72) * sin(t) * .100 + .07 * ox
    P0 = np.array([fp(q * (ex + a), ey + b) for a, b in zip(ox, oy)]); c0 = P0.mean(0)
    for kk, cc, l in ((1.0, B0, .012), (.82, GL, .042), (.44, '#ffffff', .066)):
        P = np.vstack([c0 + (P0 - c0) * kk, c0 + FN * .03 * FS]) + FN * l * FS
        m.add(Geo(P, [(a, (a + 1) % 28, 28)[::q] for a in range(28)], sharp=180).paint(cc).use('bone' if kk == 1 else 'glow:' + (GL if kk > .5 else '#ffffff')), 'eye' + nm)
    fline([(q * .11, .33), (q * .32, .47), (q * .56, .50), (q * .84, .40), (q * .98, .28)], .036, A3, .02)
    fline([(q * .66, -.02), (q * .74, -.36), (q * .62, -.74), (q * .36, -1.06)], .024, A0, .010)
for b in ('mouth', 'shout'):
    m.bone(b, fp(0, -.7), fp(0, -.7) + A(0, 0, .08 * U), 'head')
fline([(0, .92), (0, .66), (0, .46)], .040, A3, .02)

# ---- helmet: a smooth dome, a neck guard, a broad circlet and the crown of rays
hd = lathe([(.02 * U, .60 * U), (.22 * U, .565 * U), (.38 * U, .43 * U), (.465 * U, .20 * U), (.48 * U, -.05 * U), (.465 * U, -.28 * U), (.52 * U, -.46 * U), (.58 * U, -.54 * U), (.54 * U, -.555 * U), (.42 * U, -.40 * U)], 44, 3, 180)
hd.v[:, 1] *= 1.06
hd.f = [f for f in hd.f if not (np.mean([hd.v[a][1] for a in f]) < -.12 * U and np.mean([hd.v[a][2] for a in f]) < .40 * U and abs(np.mean([hd.v[a][0] for a in f])) < .36 * U)]
hd.grad(A0, A2, 'z', -.5 * U, .5 * U)
m.add(hd.move(*(m.HC + A(0, .03, 0) * U)).use('metal'), 'head')
m.add(ball((.40 * U, .42 * U, .50 * U), 24, 14).move(*(m.HC + A(0, .08, -.02) * U)).paint(B0).use('bone'), 'head')
CB = lambda a, h=0.0, o=0.0: m.HC + A((.485 + o) * sin(a), -.525 * cos(a) - o * cos(a) + .03, .235 + .105 * cos(a) + h) * U      # the line of the circlet: higher over the brow
a_ = np.linspace(-pi, pi, 72, endpoint=False)
P = np.array([CB(a, 0, .025) for a in a_])
m.add(cord(P, P - m.HC, .075 * U, .38, True, None, A2, 10), 'head')
for h in (.078, -.078):
    P = np.array([CB(a, h, .030) for a in a_]); m.add(cord(P, P - m.HC, .015 * U, 1, True, None, A3, 6), 'head')
for i in range(7):                                                         # seven rays, tallest over the brow
    a = math.radians(-117 + 39 * i)
    big = i % 2 == 1
    L = (1.04 if big else .74) * (1 - .34 * (abs(a) / 2.41) ** 1.5) * U
    o = CB(a, .04, .02)
    r_ = A(sin(a), -cos(a), 0)
    d = unit(UP * 1.0 + r_ * (.30 + .30 * abs(sin(a))))
    g = petal(o, d, r_, L, (.36 if big else .30) * U, -6, RAY, .085 * U, 0, 12, 0, .035 * U)
    m.add(tone(g, [(0, A2), (.5, '#ffdf86'), (1, '#fff6d2')], None, EDGE, .13).use('metal'), 'head')
p = CB(0, .0, .075)
m.jewel((p, FRONT, None), .070, '#ff9a14', A3, 0, 1.25, 'head')

# ---- the broken ring of light behind the head: two halves in golden channels
HO, HN_ = m.HC + A(0, .62, .18) * U, unit(A(0, -1, .16))
HU = unit(UP - HN_ * HN_[2]); HX = np.cross(HU, HN_)
HR = 1.40 * U


def arc_(R, a0, a1, n=40):
    a = np.radians(np.linspace(a0, a1, n))
    return np.column_stack([R * sin(a), R * cos(a), 0 * a])                 # 0 = top, clockwise towards +x


def half_ring(q, R, w, a0=9, a1=171, seg=44, notch=True):
    """One half of the broken ring in the plane x right, y up, z front: light in a golden channel, stepped ends."""
    P = arc_(R, a0, a1, seg) * [q, 1, 1]
    N = np.tile(A(0, 0, 1), (seg, 1))
    k_ = np.linspace(0, 1, seg); e = np.minimum(1, .55 + 12 * np.minimum(k_, 1 - k_))
    out = []
    g = cord(P, N, w * .62 * e, .62, False, None, GL2, 10); g.col[:, :3] = ramp([(0, GL2), (1, GL)], np.abs(np.concatenate([np.repeat(k_, (len(g.v) - 2) // seg), [0, 1]]) - .5) * 2)
    out.append(g.use('glow:' + GL))
    for s in (1.0, -1.0):
        Q = arc_(R + s * w * .78, a0, a1, seg) * [q, 1, 1]
        out.append(cord(Q, N, w * .30, 1.25, False, None, A2, 8))
    for a in (a0, a1):                                                     # round caps like lion-less finials
        c = arc_(R, a, a, 1)[0] * [q, 1, 1]
        out.append(ball((w * 1.12, w * 1.12, w * .62), 16, 10).move(*c).paint(A1).use('metal'))
        out.append(ball((w * .42, w * .42, w * .40), 12, 8).move(*c).move(0, 0, w * .42).paint(GL2).use('glow:' + GL))
    return out


for q, nm in ((1, '.L'), (-1, '.R')):
    c = HO + HX * q * HR
    m.bone('halo' + nm, c, c + HU * .3 * U, 'neck')
    for g in half_ring(q, HR, .130 * U):
        m.add(seat(g, HO, HN_, HU), 'halo' + nm)

m.gorget((A0, A2), 1, EDGE, high=140.6, point=1.0, wide=1.16, mat='metal')

# ---------------------------------------------------------------- the body: one great breastplate of marble, a belly of golden bands
blob = lambda c, x, z, sx, sz: np.exp(-((c.ax - x) / sx) ** 2 - ((c.z - z) / sz) ** 2)
muscle = lambda c: np.where(c.y < 1, .050 * blob(c, 7.6, 120.5, 6.6, 5.4), .040 * blob(c, 7.5, 121, 6, 9))
low = lambda c: c.z - 109.5 + .13 * np.maximum(10 - c.ax, 0) ** 1.2 * (c.y < 0) + .10 * np.maximum(10 - c.ax, 0) ** 1.2 * (c.y > 0)
m.shell(lambda c: lo(136 - c.z - .08 * np.maximum(c.ax - 9, 0) ** 1.3, low(c), c.trunk + 1.4), .078, marble(lambda c: .25 + .60 * (c.z - 106) / 28 + 2.6 * muscle(c)), A2, mat='bone', lift=muscle, relax=8, trim_r=.020, double=False)
m.shell(lambda c: lo(136.5 - c.z - .08 * np.maximum(c.ax - 9, 0) ** 1.3, c.z - 116.0 - .62 * c.ax * (c.y < 0) - 5.0 * (c.y >= 0), c.trunk + 1.6), .112, lambda c: gold(.35 + .55 * (c.z - 116) / 20), A3, mat='metal', lift=muscle, relax=6, trim_r=.020, hides=False)
m.shell(lambda c: lo(114 - c.z, c.z - 96.5, c.trunk + 1.2), .044, lambda c: gold(.30 + .55 * np.exp(-(c.ax / 10) ** 2) * (c.y < 2)), None, mat='metal', relax=14)
for z in (108.8, 104.6, 100.4):
    m.seam(lambda c, z=z: c.z - z + .12 * np.maximum(9 - c.ax, 0) ** 1.1 * (c.y < 0), lambda c: c.trunk + 1, .052, A3, .013)


def rays_on(c0, n0, up0, R0, R1, n, W, add_, big=.70, cols=((0, A1), (1, A3)), a0=0.0):
    x_ = np.cross(up0, n0)
    for i in range(n):
        a = 2 * pi * i / n + a0
        d = x_ * sin(a) + up0 * cos(a)
        g = petal(c0 + d * R0, d, n0, (R1 - R0) * (1 if i % 2 == 0 else big), W, 0, RAY, W * .30, 0, 10, 0, W * .14)
        add_(tone(g, list(cols), None, EDGE, .13).use('metal'))


p, nn, w = m.spot(0, 119.6)
nn = unit(nn + A(0, 0, .05)); up0 = unit(UP - nn * nn[2])
put = lambda g: m._put(g, np.tile(w, (len(g.v), 1)))
rays_on(p + nn * .165 * U, nn, up0, .21 * U, .50 * U, 12, .115 * U, put)
put(lathe([(0, .02 * U), (.40 * U, .015 * U), (.44 * U, -.01 * U), (.42 * U, -.10 * U)], 36, 2, 180).aim(p + nn * .135 * U, nn, UP).paint(B0).use('metal'))
put(ring(.435 * U, .024 * U, 40, 6, sharp=180).aim(p + nn * .140 * U, nn, UP).paint(A3).use('metal'))
put(lathe([(0, .055 * U), (.12 * U, .050 * U), (.20 * U, .015 * U), (.215 * U, -.02 * U), (.19 * U, -.07 * U)], 36, 3, 180).aim(p + nn * .165 * U, nn, UP).grad(A1, A3, tuple(nn)).use('metal'))
m.jewel((p + nn * .205 * U, nn, w), .098, '#ff9a14', A3)

# ---------------------------------------------------------------- shoulders: great domes of marble with the horns of the bull
def meander(n, w, h, r, fn, col=A2, mat='metal', sides=6, border=True):
    """A Greek key along a surface: fn(u, v) -> (point, normal), u along (0..n*w), v across (0..h)."""
    unit_ = [(.06, 0), (.06, 1), (.80, 1), (.80, .30), (.42, .30), (.42, .66)]
    out = []
    for i in range(n):
        q = []
        for (a, b), (c_, e) in zip(unit_[:-1], unit_[1:]):
            for t in (0, .5):
                q.append(((i + a + (c_ - a) * t) * w, (.16 + .68 * (b + (e - b) * t)) * h))
        q.append(((i + unit_[-1][0]) * w, (.16 + .68 * unit_[-1][1]) * h))
        X = [fn(*u) for u in q]
        out.append(cord(np.array([a[0] for a in X]), np.array([a[1] for a in X]), r, .8, False, None, col, 5, mat))
    if border:
        for v in (0, h):
            X = [fn(u, v) for u in np.linspace(0, n * w, max(8, n * 5))]
            out.append(cord(np.array([a[0] for a in X]), np.array([a[1] for a in X]), r * 1.15, .9, False, None, col, sides, mat))
    return out


for q, nm in ((1, '.L'), (-1, '.R')):
    sh = m.P['shoulder'] * [q, 1, 1]
    PB = m.bone('pauld' + nm, sh + A(-q * .10, 0, .05) * U, sh + A(q * .5, 0, .05) * U, 'chest')
    ax_ = unit(A(q * .66, -.02, .78)); f0 = unit(FRONT - ax_ * (FRONT @ ax_)); s0 = np.cross(f0, ax_)
    C = sh + A(q * .10, .0, -.16) * U
    R = .94 * U
    sp = lambda th, b, o=0.0: C + (ax_ * cos(th) * .86 + (f0 * cos(b) + s0 * sin(b)) * sin(th)) * (R + o)
    nr = lambda th, b: unit(ax_ * cos(th) / .86 + (f0 * cos(b) + s0 * sin(b)) * sin(th))
    TH = np.linspace(0, 1.30, 15)
    rows = [np.array([sp(t, b) for b in np.linspace(0, 2 * pi, 48, endpoint=False)]) for t in TH[1:]] + [np.array([sp(t, b, -.055 * U) for b in np.linspace(0, 2 * pi, 48, endpoint=False)]) for t in TH[:6:-2]]
    g = _stitch([sp(0, 0)[None]] + rows, False, 180)
    g.col[:, :3] = ramp([(0, M0), (.35, M1), (.75, M2), (1, M3)], smoothstep(g.v[:, 2], C[2] - .2 * U, C[2] + .95 * U))
    m.add(stone_(g, .9), PB)
    bb = np.linspace(0, 2 * pi, 60, endpoint=False)
    for th, r in ((1.30, .034), (.96, .014), (.36, .020)):
        m.add(cord(np.array([sp(th, b, .008 * U) for b in bb]), np.array([nr(th, b) for b in bb]), r * U, 1, True, None, A2 if r > .03 else EDGE, 8), PB)
    n_ = 13
    for g in meander(n_, 2 * pi / n_, .24, .0125 * U, lambda u, v: (sp(1.01 + v, u, .010 * U), nr(1.01 + v, u)), border=False):
        m.add(g, PB)
    for th, L, wd in ((1.10, .52, .62), (1.05, .40, .5)) if False else ():
        pass
    # second, lower plate of gold over the upper arm
    C2 = sh + A(q * .30, 0, -.52) * U; a2 = unit(A(q * .93, 0, .30)); f2 = unit(FRONT - a2 * (FRONT @ a2)); s2 = np.cross(f2, a2)
    rows = [np.array([C2 + (a2 * cos(t) * .80 + (f2 * cos(b) + s2 * sin(b)) * sin(t)) * rr * U for b in np.linspace(0, 2 * pi, 36, endpoint=False)]) for t, rr in [(t, .74) for t in np.linspace(.35, 1.18, 7)] + [(1.18, .70), (.9, .70)]]
    g = rings(rows); g.grad(A0, A2, 'z'); m.add(g.use('metal'), 'upper' + nm)
    P = rows[6]; m.add(cord(P, P - C2, .024 * U, 1, True, None, EDGE, 8), 'upper' + nm)
    # the horn
    hb = sp(.10, 0, -.02 * U)
    H_ = [hb, hb + A(q * .34, .02, .22) * U, hb + A(q * .88, .02, .50) * U, hb + A(q * 1.28, -.04, 1.05) * U, hb + A(q * 1.26, -.16, 1.70) * U, hb + A(q * 1.02, -.26, 2.12) * U]
    g = tube(H_, np.array([.265, .255, .215, .155, .085, .028]) * U, 24, 7, sharp=180)
    fr = np.clip(((g.v - hb) @ unit(H_[-1] - hb)) / np.linalg.norm(H_[-1] - hb), 0, 1)
    g.col[:, :3] = ramp([(0, '#b98f56'), (.35, '#ecd3a0'), (1, '#fffaf0')], fr)
    m.add(g.use('bone').surface('growth', 2.6, .4), PB)
    hs = spline(np.array(H_), 7); hr = spline(np.column_stack([np.array([.265, .255, .215, .155, .085, .028]) * U] * 2), 7)[:, 0]
    T_, S_, N_ = frame_along(hs, A(0, -1, 0))
    for k0, w0, c in ((2, .115, A2), (6, .035, EDGE), (13, .055, A2)):
        r0 = hr[k0]
        m.add(seat(lathe([(r0 * .98, -w0 * U), (r0 * 1.10, -w0 * .7 * U), (r0 * 1.13, 0), (r0 * 1.06, w0 * .7 * U), (r0 * .94, w0 * U)], 28, 2, 180), hs[k0], T_[k0], N_[k0]).paint(c).use('metal'), PB)
    k0 = 34                                                                # golden tip
    g = tube(np.vstack([hs[k0 - 4:], [hs[-1] + T_[-1] * .03 * U]]), np.append(hr[k0 - 4:] * 1.10 + .006 * U, .010 * U), 20, 1, sharp=180); m.add(g.paint(A2).use('metal'), PB)

# ---------------------------------------------------------------- arms: marble over bronze, long golden bracers
m.shell(lambda c: lo((c.up - .30) * 29, (.88 - c.up) * 29, c.arm + 1.5), .036, lambda c: ramp([(0, B1), (1, B0)], c.up), None, mat='metal', relax=12)
m.shell(lambda c: lo((c.fo - .08) * 24, (1.02 - c.fo) * 24, c.arm), .056, lambda c: gold(.88 - .55 * c.fo), EDGE, mat='metal', lift=lambda c: .050 * smoothstep(c.fo, .45, .10), trim_r=.019, relax=10)
m.seam(lambda c: (c.fo - .30) * 24, lambda c: c.arm, .088, A3, .010); m.seam(lambda c: (c.fo - .82) * 24, lambda c: c.arm, .066, A3, .010)
for q, nm in ((1, '.L'), (-1, '.R')):
    e = m.P['elbow'] * [q, 1, 1]
    m.add(tone(petal(e + A(q * .06, .20, .22) * U, unit(A(q * .25, .15, -1)), unit(A(q * .5, 1, 0)), .52 * U, .40 * U, 8, bud(12, .25, .6, .5), .040 * U, -.22, 16, 10, .012 * U), [(0, A1), (1, A2)], A0, EDGE, .13).use('metal'), 'fore' + nm)

m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 24), .010, lambda c: ramp([(0, B1), (1, '#c08a2e')], np.clip((c.fo - .95) * 1.6, 0, 1)), None, mat='metal', relax=2)      # golden gauntlets

# ---------------------------------------------------------------- legs like columns
m.shoes(A1, B0, shaft=None, toe=A3, trim=EDGE)
m.shell(lambda c: lo((c.sh + .02) * 37 + 3.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.98 - c.sh) * 37, c.leg), .060, lambda c: gold(.95 - .65 * c.sh), A3, mat='metal', trim_r=.022, relax=10)
m.shell(lambda c: lo((c.th - .40) * 40, (.98 - c.th) * 40, c.leg + 3), .036, lambda c: ramp([(0, B1), (1, B0)], c.th), None, mat='metal', relax=12)
for q, nm in ((1, '.L'), (-1, '.R')):
    o = m.limb('shin' + nm, np.array([.06]), np.array([0.]), np.array([.075 * U]))[0]
    m.add(lathe([(0, .10 * U), (.11 * U, .085 * U), (.19 * U, .035 * U), (.215 * U, 0), (.18 * U, -.06 * U)], 32, 3, 180).aim(o, FRONT, UP).grad(A1, A3, 'z').use('metal'), 'shin' + nm)

# ---------------------------------------------------------------- the robe: fluted like a temple, a golden band of keys above the hem
m.skirt(100.5, 3.30, .62, gap=.95, pleats=12, col=('#cdb48a', '#fffaf0'), inside='#a9782e', trim=A2, off=.060, deep=.055, nb=12, seg=80, hem=lambda a: 1.0 + .04 * abs(a) / pi, thick=.022)
m.panel(0, 99.5, 3.05, .74, (A0, A2), trim=EDGE, off=.16, flare=.40, tip=.55, inside=B1, thick=.030, mat='metal')
for i in range(10):                                                        # broad golden plates round the hips
    a = 2 * pi * (i + .5) / 10; a = a if a <= pi else a - 2 * pi
    if abs(a) < .5:
        continue
    o = m.torso(np.array([a]), 100.4, np.array([.15 * U]))[0]; r_ = A(sin(a), -cos(a), 0)
    g = petal(o, -UP + r_ * .30, r_, 1.15 * U, .56 * U, 2, bud(10, .15, .92, .35), .044 * U, -.16, 14, 0)
    m.add(tone(g, [(0, A0), (.5, A1), (1, A2)], None, EDGE, .12).use('metal'), f'sk{int(round((a % (2 * pi)) / (2 * pi) * 12)) % 12}')
m.belt(101.8, .16, .125, A1, A3, thick=.040, mat='metal')
f_ = m.torso(np.zeros(1), 101.4, np.array([.20 * U]))[0]
m.add(lathe([(0, .07 * U), (.18 * U, .06 * U), (.27 * U, .015 * U), (.25 * U, -.05 * U)], 36, 3, 180).aim(f_, FRONT, UP).grad(A1, A3, 'z').use('metal'), 'hips')
for q in (1, -1):                                                          # the bull's sign: two small horns round the stone of the belt
    P = f_ + np.array([(q * .10, -.075, .02), (q * .21, -.07, .06), (q * .25, -.06, .17), (q * .19, -.06, .27)]) * U
    m.add(tube(P, np.array([.040, .040, .028, .008]) * U, 12, 5, sharp=180).paint(M3).use('bone'), 'hips')
m.jewel((f_ + FRONT * .060 * U, FRONT, None), .085, '#ff9a14', A3, bone='hips')


# ---------------------------------------------------------------- the mantle, with the broken ring drawn large on it
def mantle(length=5.35, folds=5, bones=4):
    q, u = np.linspace(0, 1, 20), np.linspace(-1, 1, 49)
    th = .022 * U
    z1 = m.M(A(0, 0, 1.345))[2]; yb = m.torso(pi, 126)[1] + .30 * U

    def pt(uu, qq, o):
        uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
        w = (.86 + 1.10 * qq ** .85) * U
        y = yb + (.12 * qq ** .5 + .72 * qq ** 1.5) * U - .30 * U * np.abs(uu) ** 2.6 * (1 - .5 * qq)
        am = .085 * U * qq ** .5 * (.35 + .65 * smoothstep(np.abs(np.hypot(uu * 1.25, (qq - .50) * 2.5)), .5, 1.0))      # flat where the emblem lies
        return np.stack([uu * w, y + am * cos(uu * folds * pi) + o, z1 - qq * length * U - .12 * U * np.abs(uu) ** 1.6 * (1 - qq)], -1)
    rows = [np.vstack([pt(u, a, th), pt(1.008, a, 0)[None], pt(u, a, -th)[::-1], pt(-1.008, a, 0)[None]]) for a in q]
    g = _stitch(rows, True, 180)
    k, n = len(rows[0]), len(u)
    uu = np.concatenate([np.tile(np.concatenate([u, [1], u[::-1], [-1]]), len(q)), [0, 0]]); qq = np.concatenate([np.repeat(q, k), [0, 1]])
    out = np.concatenate([np.tile(np.concatenate([np.ones(n + 1, bool), np.zeros(k - n - 1, bool)]), len(q)), [True, True]])
    g.col[:, :3] = ramp([(0, '#cbb084'), (.5, '#f2e4c6'), (1, '#fffaf0')], np.clip(.62 + .38 * cos(uu * folds * pi) * qq ** .3, 0, 1))
    g.col[~out, :3] = ramp([(0, A0), (1, A1)], np.clip(.4 + .4 * cos(uu[~out] * folds * pi), 0, 1))
    ch = {}
    for nm, x in (('capeL', .75), ('capeM', 0), ('capeR', -.75)):
        ch[nm] = m.chain(nm, [pt(x, v, 0) for v in np.linspace(.04, 1, bones + 1)], 'chest')
        m.soft.append(dict(bones=ch[nm], w=.32, gain=.85, amp=1.5, phase=x, most=36))

    def weights(uu, qq):
        f = np.clip((qq - .04) / .96, 0, 1) * bones
        Lw = {'capeL': np.clip(uu / .75, 0, 1), 'capeR': np.clip(-uu / .75, 0, 1)}; Lw['capeM'] = 1 - Lw['capeL'] - Lw['capeR']
        w = {'chest': 1 - smoothstep(f, 0, .5)}
        for nm, C in ch.items():
            for i, b in enumerate(C):
                a = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
                e = smoothstep(f, i + .5, i + 1.5) if i < bones - 1 else 0
                w[b] = a * (1 - e) * Lw[nm]
        t_ = sum(w.values())
        return {b: v / t_ for b, v in w.items()}
    g.w = ('map', weights(uu, qq), 0)
    m.add(g.use('cloth')).keep = True

    def line(uu, qq, r, col=A2, o=2.0, closed=False, sides=6, flat=.8, mat='metal'):
        uu, qq = np.broadcast_arrays(np.asarray(uu, float), np.asarray(qq, float))
        P = pt(uu, qq, th * o); n_ = len(P)
        c = cord(P, np.tile(A(0, 1, .15), (n_, 1)), r, flat, closed, None, col, sides, mat)
        sides = len(c.v) // n_; a, b = np.repeat(uu, sides), np.repeat(qq, sides)
        if not closed:
            a, b = np.concatenate([a, uu[:1], uu[-1:]]), np.concatenate([b, qq[:1], qq[-1:]])
        c.w = ('map', weights(a, b), 0)
        return m.add(c)
    line(u, 1.0, .020 * U, EDGE, 0); line(u, 0.0, .024 * U, EDGE, 0)
    for s in (1, -1):
        line(np.full(20, s * 1.0), q, .018 * U, EDGE, 0)
    line(u * .985, .93, .010 * U, A1); line(u * .985, .845, .010 * U, A1)
    # keys along the hem
    N = 14
    for i in range(N):
        u0, du = -1 + 2 * i / N, 2 / N
        pts = [(.10, 0), (.10, 1), (.82, 1), (.82, .30), (.44, .30), (.44, .66)]
        uv = np.array([(a + (c - a) * t, b + (d - b) * t) for (a, b), (c, d) in zip(pts[:-1], pts[1:]) for t in (0, .5)] + [pts[-1]])
        line((u0 + uv[:, 0] * du) * .97, .915 - .055 * uv[:, 1], .0085 * U, A1, 1.9, False, 5)
    # the broken ring and its sun: circles in true metres on the cloth
    ctr = .50; Lm, wm = length, lambda qv: .86 + 1.10 * qv ** .85
    cir = lambda R, a: ((R * sin(a)) / wm(ctr - R * cos(a) / Lm), ctr - R * cos(a) / Lm)
    for s in (1, -1):
        a = np.radians(np.linspace(11, 169, 34)) * s
        for R, r, c, mt in ((.86, .052, GL, 'glow:' + GL), (.95, .024, A2, 'metal'), (.77, .024, A2, 'metal')):
            uu, qq = zip(*[cir(R, x) for x in a]); line(np.array(uu), np.array(qq), r * U, c, 2.6, False, 5, .7, mt)
    for i in range(12):
        a = 2 * pi * i / 12; big = i % 2 == 0
        R0, R1 = .25, .64 if big else .50
        t = np.linspace(0, 1, 9); W = (.095 if big else .075) * np.interp(t, *zip(*zip(RAY[0], RAY[1])))
        P, S = [], []
        uu, qq = zip(*[cir(R0 + (R1 - R0) * x, a) for x in t])
        c = pt(np.array(uu), np.array(qq), th * 2.2)
        g = sweep(c, A(0, 1, .12), W * U, .016 * U, 0, 10, .010 * U)
        tone(g, [(0, A1), (1, A3)], None, EDGE, .13)
        uq = np.concatenate([np.repeat(uu, 10), [uu[0], uu[-1]]]); qv = np.concatenate([np.repeat(qq, 10), [qq[0], qq[-1]]])
        g.w = ('map', weights(uq, qv), 0); m.add(g.use('metal'))
    c = pt(0., ctr, th * 2.0)
    g = lathe([(0, .055 * U), (.13 * U, .045 * U), (.20 * U, .012 * U), (.21 * U, -.02 * U)], 32, 3, 180).aim(c, A(0, 1, .12), UP).grad(A1, A3, 'y'); g.w = ('map', {b: np.full(len(g.v), float(v)) for b, v in weights(np.array(0.), np.array(ctr)).items()}, 0)
    m.add(g.use('metal'))
    return pt


mantle()

# ---------------------------------------------------------------- the key: a mace whose head is a key bit cut like a maze
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('key', B(0, 0, .1), B(0, 0, 2.5), 'hand.R')
K_ = lambda g: m.add(g, 'key')
SD = lambda prof, sg=26, rs=2: lathe([(r * U, z * U) for r, z in prof], sg, rs, 180).aim(g_, ax, side)
KB, KT = 1.75, 3.35                                                        # below and above the fist, in heads
K_(SD([(.062, -KB), (.070, -KB + .2), (.062, -.7), (.066, .7), (.062, 2.2), (.080, KT - .1)], 18).paint(B1).use('metal'))
h = np.linspace(0, 1, 90)
K_(cord(g_ + np.outer(.072 * U * cos(h * 50), side) + np.outer(.072 * U * sin(h * 50), pn) + np.outer((-.55 + 1.1 * h) * U, ax), np.outer(cos(h * 50), side) + np.outer(sin(h * 50), pn), .020 * U, .8, False, None, M3, 6, 'cloth'))
for z in (-1.35, -.68, .68, 1.75, 2.10, KT - .02):
    K_(SD([(.062, z - .13), (.105, z - .09), (.122, z), (.105, z + .09), (.062, z + .13)]).paint(A2).use('metal'))
K_(SD([(.10, KT), (.115, KT + .08), (.085, KT + .20), (.045, KT + .30), (0, KT + .33)]).grad(A1, A3, tuple(ax)).use('metal'))
# the bow of the key: a small broken ring with a sun
c = B(0, 0, -KB - .42)
a_ = np.linspace(0, 2 * pi, 48, endpoint=False)
P = c + (np.outer(cos(a_), side) + np.outer(sin(a_), ax)) * .36 * U
K_(cord(P, np.tile(pn, (48, 1)), .070 * U, .85, True, None, A2, 10))
rays_on(c, pn, ax, .11 * U, .30 * U, 10, .070 * U, K_)
K_(ball((.115 * U, .115 * U, .085 * U), 18, 12).move(*c).paint('#ff9a14').use('gem'))
# the bit: two broad plates with rounded steps, a maze between them
bit = np.array([(.05, 1.95), (.62, 1.95), (.62, 2.28), (.40, 2.28), (.40, 2.46), (.78, 2.46), (.78, 2.98), (.40, 2.98), (.40, 3.14), (.62, 3.14), (.62, 3.42), (.05, 3.42)])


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


for s in (1, -1):
    g = slab(bit * [s, 1], .075, .035) if s > 0 else slab(np.array([(.05, 2.30), (.44, 2.30), (.50, 2.72), (.44, 3.14), (.05, 3.14)]) * [-1, 1], .070, .035)
    g.v = g_ + np.outer(g.v[:, 0] * U, side) + np.outer(g.v[:, 1] * U, ax) + np.outer(g.v[:, 2] * U, pn)
    if s < 0:
        pass
    K_(g.grad(A1, A3, tuple(ax)))
for fz in (1, -1):
    path = np.array([(.14, 2.10), (.50, 2.10), (.50, 2.17), (.26, 2.17), (.26, 2.60), (.66, 2.60), (.66, 2.84), (.40, 2.84), (.40, 2.72)])
    q = np.concatenate([np.linspace(a, b, 4, endpoint=False) for a, b in zip(path[:-1], path[1:])] + [path[-1:]])
    P = np.array([B(a, fz * .088, b) for a, b in q])
    K_(cord(P, np.tile(pn * fz, (len(P), 1)), .022 * U, .8, False, None, GL, 6, 'glow:' + GL))

# ---------------------------------------------------------------- the gate: columns, arch and two doors, as tall as he is
G0_ = A(0, -4.5, 0)                                                        # where it waits at rest, far from the body; the poses bring it to his side
m.bone('gate', G0_, G0_ + UP * .5, 'root')
GW, ZS, RA = .84, 2.18, .74                                               # half distance of the columns, spring of the arch, its inner radius
Z0 = .20                                                                   # the sill
RZ = 1.86                                                                  # middle of the ring
for q, nm in ((1, '.L'), (-1, '.R')):
    hx = G0_ + A(q * RA, 0, Z0)
    m.bone('door' + nm, hx, hx + UP * .5, 'gate')
GP_ = lambda g, b='gate': m.add(seat(g, G0_, FRONT, UP), b)                 # frame: x to its left, y up, z out of its face

for q in (1, -1):                                                          # columns with flutes, base and capital
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    fl = 1 - .10 * np.abs(sin(a * 5)) ** .7 * 0 - .085 * (.5 + .5 * cos(a * 10))
    zz = [.30, .34, 1.2, 2.06, 2.10]; rr = [.118, .125, .120, .112, .108]
    rows = [np.column_stack([q * GW + r * fl * cos(a), np.full(40, z), r * fl * sin(a)]) for z, r in zip(zz, rr)]
    g = _stitch(rows, True, 180); g.col[:, :3] = ramp([(0, M1), (.6, M2), (1, M3)], np.clip((g.v[:, 1] - .3) / 1.8, 0, 1) * .5 + .5 * np.tile(np.append(0, 0), len(g.v))[:len(g.v)])
    GP_(stone_(g, 1.2))
    LT = lambda pf: (lambda g: (setattr(g, 'v', g.v[:, [0, 2, 1]] * [1, 1, -1] + [q * GW, 0, 0]), g)[1])(lathe(pf, 36, 2, 180))
    GP_(LT([(.170, .165), (.180, .19), (.176, .225), (.145, .25), (.152, .29), (.125, .32)]).paint(A1).use('metal'))
    GP_(LT([(.110, 2.06), (.140, 2.09), (.130, 2.13), (.150, 2.17), (.195, 2.24), (.215, 2.29), (.21, 2.34), (.17, 2.36)]).paint(A2).use('metal'))
    for s in (1, -1):                                                      # volutes like small horns
        a2 = np.linspace(0, 2 * pi * 1.25, 26); R = .072 - .052 * a2 / a2[-1]
        P = np.column_stack([q * GW + s * (.150 + R * cos(a2 + pi * .5) * -1), 2.225 + R * sin(a2 + pi * .5), np.full(26, .155)])
        GP_(cord(P, np.tile(A(0, 0, 1), (26, 1)), .020, 1, False, None, A3, 7))
# sill and steps
def bar(w, h, d, y, mat, col, b=.022):
    """A plain long block with rolled edges, w wide, h high, d deep, its foot at y."""
    g = block((w, d, h), 1, b, 3, sharp=40)
    g = Geo(g.v[:, [0, 2, 1]] * [1, 1, -1] + [0, y + h / 2, 0], g.f, None, mat, 40)
    g = GP_(g.paint(col)); g.keep = True
    return g


bar(2.16, .13, .46, 0, 'bone', M2); bar(2.02, .05, .38, .125, 'metal', A1, .015)
# the arch
a_ = np.linspace(-pi / 2, pi / 2, 41)
ar = lambda R, z=0.0, dy=0.0: np.column_stack([R * sin(a_), ZS + .12 + dy + R * cos(a_), np.full(41, z)])
nrm_ = np.column_stack([sin(a_), cos(a_), 0 * a_])
g = sweep(ar(.86), A(0, 0, 1), .105, .125, 0, 20, 0, True, .55); g.col[:, :3] = ramp([(0, M1), (.6, M2), (1, M3)], np.clip((g.v[:, 1] - ZS) / 1.0, 0, 1)); GP_(stone_(g, 1.2))
for R, r, z in ((.962, .032, .06), (.758, .028, .06), (.962, .032, -.06), (.758, .028, -.06)):
    GP_(cord(ar(R, z), nrm_, r, 1, False, None, A2, 8))
for z, s in ((.132, 1), (-.132, -1)):                                      # keys round the arch, front and back
    n_ = 11
    for g in meander(n_, pi / n_, .130, .0105, lambda u, v, z=z, s=s: (A((.795 + v) * sin(u - pi / 2), ZS + .12 + (.795 + v) * cos(u - pi / 2), z), A(0, 0, s)), border=False):
        GP_(g)
for i in range(9):                                                         # a crown of rays on the arch: the gate wears what he wears
    a = math.radians(-72 + 18 * i); big = i % 2 == 0
    d2 = A(sin(a), cos(a), 0)
    g = petal(A(0, ZS + .12, 0) + d2 * .955, d2, (0, 0, 1), (.40 if big else .25) * (1 - .22 * abs(a)), .155 if big else .115, 0, RAY, .060, 0, 12, 0, .026)
    GP_(tone(g, [(0, A1), (1, A3)], None, EDGE, .13).use('metal'))

# the doors: each a leaf of marble with one half of the ring and one half of the sun
for q, nm in ((1, '.L'), (-1, '.R')):
    b = 'door' + nm
    a = np.linspace(0, pi / 2, 14)
    o = [(q * .012, Z0 + .015), (q * (RA - .012), Z0 + .015)] + [(q * (RA - .012) * cos(x), ZS + .12 + (RA - .012) * sin(x)) for x in a[:-1]] + [(q * .012, ZS + .12 + RA - .014)]
    o = np.array(o); o = o if q > 0 else o[::-1]
    c = np.array([q * .30, 1.55]); n_ = len(o)
    fine = []
    for a0, a1 in zip(o, np.roll(o, -1, 0)):
        kk = max(1, int(np.linalg.norm(a1 - a0) / .10)); fine += [a0 + (a1 - a0) * t for t in np.linspace(0, 1, kk, endpoint=False)]
    o = np.array(fine); n_ = len(o)
    L_ = lambda s, z: np.column_stack([c + (o - c) * s, np.full(n_, z)])
    g = _stitch([np.array([[*c, -.040]])] + [L_(s, z) for s, z in ((.35, -.040), (.7, -.040), (.93, -.040), (.985, -.030), (1, -.010), (1, .010), (.985, .030), (.93, .040), (.7, .040), (.35, .040))] + [np.array([[*c, .040]])], False, 180)
    g.col[:, :3] = ramp([(0, M1), (.45, M2), (1, M3)], np.clip((g.v[:, 1] - .2) / 2.7, 0, 1))
    GP_(stone_(g, 1.35), b)
    for z in (.040, -.040):
        P = np.column_stack([c + (o - c) * .955, np.full(n_, z)])
        GP_(cord(P, np.tile(A(0, 0, np.sign(z)), (n_, 1)), .020, 1, True, None, A2, 7), b)
    a = np.linspace(0, pi, 24)                                              # a field of dark enamel behind the ring of light
    for s in (1, -1):
        hs_ = [np.column_stack([q * r_ * sin(a) + q * .012, RZ + r_ * cos(a), np.full(24, s * z_)]) for r_, z_ in ((.001, .052), (.30, .052), (.55, .050), (.62, .047), (.635, .038))]
        g = loft(hs_, sharp=180); g.mat = 'metal'
        g.f = [f[::-1] for f in g.f] if (g.normals()[:, 2].sum() * s < 0) else g.f
        r0 = np.hypot(g.v[:, 0], g.v[:, 1] - RZ)
        g.col[:, :3] = ramp([(0, '#7a4f1c'), (.7, '#5a3812'), (.9, A1), (1, A2)], r0 / .635)
        GP_(g, b).keep = True
    for s in (1, -1):                                                      # front and back
        face = lambda g, s=s: (g if s > 0 else Geo(g.v * [1, 1, -1], [f[::-1] for f in g.f], g.col, g.mat, g.sharp))
        for g in half_ring(q, .52, .062, 6, 174, 34):
            g.v = g.v + [0, RZ, .055]; GP_(face(g), b)
        a = np.linspace(0, pi, 18)                                         # half a sun
        hs_ = [np.column_stack([q * r * sin(a) + q * .008, RZ + r * cos(a), np.full(18, z)]) for r, z in ((.001, .118), (.06, .114), (.115, .096), (.150, .066), (.158, .040))]
        g = loft(hs_, sharp=180); g = Geo(g.v, g.f if q < 0 else [f[::-1] for f in g.f], None, 'metal', 180); g.v[:, 2] += 0
        GP_(face(g.paint(A2)), b)
        for i in range(6):
            t = math.radians(15 + 30 * i); big = i % 2 == 0
            d2 = A(q * sin(t), cos(t), 0)
            g = petal(A(0, RZ, .052) + d2 * .165, d2, (0, 0, 1), .265 if big else .18, .092 if big else .070, 0, RAY, .040, 0, 10, 0, .016)
            GP_(face(tone(g, [(0, A1), (1, A3)], None, EDGE, .13).use('metal')), b)
        # lower field: a frame of keys and a round boss
        for z_ in (1,):                                                     # a dark field in the lower panel too
            g = block((.48, .024, .27), 1, .010, 2, sharp=40); g = Geo(g.v[:, [0, 2, 1]] * [1, 1, -1] + [q * .37, .74, .040], g.f, None, 'metal', 40); GP_(face(g.paint('#6b4517')), b)
        fr = np.array([(q * .10, .36), (q * .64, .36), (q * .64, 1.12), (q * .10, 1.12)])
        q2 = np.concatenate([np.linspace(a0, a1, 6, endpoint=False) for a0, a1 in zip(fr, np.roll(fr, -1, 0))])
        g = cord(np.column_stack([q2, np.full(len(q2), .042)]), np.tile(A(0, 0, 1), (len(q2), 1)), .016, 1, True, None, A2, 7); GP_(face(g), b)
        if s > 0:
            for g in meander(3, .18, .16, .0105, lambda u, v: (A(q * (.10 + u), .92 + v, .044), A(0, 0, 1)), border=False):
                GP_(g, b)
            for g in meander(3, .18, .16, .0105, lambda u, v: (A(q * (.10 + u), .40 + v, .044), A(0, 0, 1)), border=False):
                GP_(g, b)
        P = np.array([(q * .37, .74, .040)])
        g = lathe([(0, .055), (.05, .050), (.10, .020), (.115, 0)], 26, 3, 180).move(q * .37, .74, .040).paint(A1).use('metal'); GP_(face(g), b)
g = tube(np.array([(-GW + .02, 1.52, -.12), (-GW + .02, 1.60, -.27), (-GW + .02, 1.94, -.27), (-GW + .02, 2.02, -.12)]), .034, 14, 6, sharp=180); GP_(g.paint(B1).use('metal'))      # the bar he holds
GRIP = G0_ + A(-GW + .02, .27, 1.77)


# ---------------------------------------------------------------- posture and moves
def gate(p, x, y, yaw=0.0, lean=0.0, z=0.0):
    """Stand the gate at (x, y), turned by yaw, leaning back by lean; his left hand holds its bar."""
    p['gate'] = dict(rot=(-lean, 0, yaw), loc=tuple(A(x, y, z) - G0_))
    return p


def hold_gate(p, pole=(.6, .8, -.5)):
    D = m._D(p, 'gate'); at = np.array(D @ Vector(GRIP)); M_ = D.to_3x3()
    m.hold(p, 1, at, np.array(M_ @ Vector((0, 0, 1))), np.array(M_ @ Vector((.55, -1, 0))), pole)
    return p


def arms(p, key, along, palm=(1, -.3, 0), pole=(-.8, .5, -.7)):
    m.hold(p, -1, key, along, palm, pole)
    return hold_gate(p)


READY = arms(gate(m.stand(-1, 8, 1.35, -6), 1.78, -.10, 20, 3), A(-1.10, -.50, 1.55), (-.16, -.10, 1), (1, -.35, 0))
m.stance(READY)
BREATH = arms(gate(m.stand(-1, 9, 1.35, 0), 1.78, -.10, 20, 3), A(-1.105, -.50, 1.565), (-.16, -.10, 1), (1, -.35, 0))
BREATH['hips']['loc'] = (-.11 * U, 0, -.014 * U); BREATH['chest'] = (-1.4, -5, -6); BREATH['head'] = (-4, 2, 3)


def shoulders(a, f):
    """The great domes follow the arms a third of the way."""
    for nm in ('.L', '.R'):
        c, u = a.d('chest').to_quaternion(), a.d('upper' + nm).to_quaternion()
        a.turn('pauld' + nm, c.slerp(u, .22 if c.dot(u) >= 0 else .0))


def grip(a, f, k=1.0):
    """The left hand stays on the bar of the gate, however the gate moves."""
    if k > 0:
        W = a.d('hand.L').to_quaternion(); w0 = Vector(m.bones['hand.L'][0])
        t = a.at('gate', GRIP) - W @ (Vector(m.grip[1][0]) - w0)
        a.reach('upper.L', 'fore.L', 'hand.L', a.at('hand.L', w0).lerp(t, k), m.track['ik']['arm.L'][1][f], W)
    shoulders(a, f)


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


BIG = 3.0                                                                  # what grows large waits small, high above him
FAR = A(0, 0, 6.5)
LOOK = unit(A(0, .18, 1)); LUP = unit(FRONT - LOOK * (FRONT @ LOOK))
YF, END, RC = -1.25, A(0, -4.3, 1.55), A(0, -1.25, RZ)                      # the gate before him, where the sun strikes, the middle of the ring
SK = 1 / BIG
L0, L1, L2, L3 = '#d9791a', '#ffb02e', '#ffd977', '#fff8dc'


def showA(K, bone, home, *keys):
    """show() with true places: loc is where the thing stands, home where it waits."""
    show(K, bone, *[(f, sc, tuple(np.asarray(at, float) - home), *rest) for f, sc, at, *rest in keys])


SUNP = FAR
fxb('fx_sun', SUNP, LOOK)                                                  # the sun that comes through: a heart, two crowns of flames, a ring
g = ball((.44 * SK, .44 * SK, .44 * SK), 26, 16); g.col[:, :3] = ramp([(0, L2), (.6, L3), (1, '#ffffff')], smoothstep(np.abs(g.v[:, 2]), 0, .44 * SK))
m.add(seat(g, SUNP, LOOK, LUP).use('glow:' + GL), 'fx_sun')
for j, (n, r0, L, W, cc, z) in enumerate(((12, .40, .92, .34, [(0, L3), (.5, L2), (1, L1)], .02), (12, .40, 1.25, .30, [(0, L1), (1, L0)], -.05))):
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        d2 = A(sin(a), cos(a), 0); t2 = A(cos(a), -sin(a), 0)
        q = np.linspace(0, 1, 8)
        P = (d2 * r0 + np.outer(q * L, d2) + np.outer(.13 * L * sin(q * pi * 1.3), t2)) * SK + [0, 0, z * SK]
        g = sweep(P, A(0, 0, 1), W / 2 * SK * np.interp(q, *RAY), .07 * SK, 0, 8)
        m.add(seat(tone(g, cc, None, L3, .15), SUNP, LOOK, LUP).use('glow:' + GL), 'fx_sun')
fxb('fx_beam', A(0, -1.35, RZ), FRONT)                                      # the light through the open doors
t = np.linspace(0, 1, 12)
for R, al, c0, c1 in ((.24, None, '#ffffff', L2), (.56, (.50, .34, .0), L2, L1)):
    g = sweep(np.array([A(0, -1.35 - 3.1 * q, RZ - .3 * q) for q in t]), UP, R * (.75 + .5 * t), R * (.95 + .4 * t), 0, 16); g.col[:, :3] = ramp([(0, c0), (1, c1)], g.t)
    if al:
        g.col[:, 3] = np.interp(g.t, (0, .6, 1), al); m.add(g.use('fx'), 'fx_beam')
    else:
        g = sweep(np.array([A(0, -1.35 - 2.9 * q, RZ - .3 * q) for q in t]), UP, R * np.interp(t, (0, .2, .8, 1), (.8, 1, .7, .05)), R * np.interp(t, (0, .2, .8, 1), (1, 1, .7, .05)), 0, 14); g.col[:, :3] = ramp([(0, c0), (1, c1)], g.t); m.add(g.use('glow:' + GL), 'fx_beam')
fxb('fx_floor', A(0, -1.4, .02), FRONT)                                     # and what it paints on the ground
for i in range(5):
    b0 = (i - 2) * .26; w0, w1 = .10, .22
    v = np.array([(b0 - w0, -1.45, .02), (b0 + w0, -1.45, .02), (b0 * 2.4 + w1, -4.6, .02), (b0 * 2.4 - w1, -4.6, .02)])
    m.add(Geo(v, [(0, 1, 2, 3)], np.array([[*rgb(L2), .85]] * 2 + [[*rgb(L1), 0]] * 2), mat='fx', sharp=180), 'fx_floor')
fxb('fx_star', END, LOOK)
m.add(star(2.6, 12, .12, '#ffffff', L2).aim(END + LOOK * .3, LOOK, LUP), 'fx_star')
for j in range(2):
    fxb(f'fx_ring{j}', END, LOOK)
    m.add(disc_ring(1.75, .20, 80, '#ffffff', L1, 1, .15).aim(END, LOOK, LUP), f'fx_ring{j}')
SH = []
for i in range(12):
    a = 2 * pi * i / 12 + .2
    SH.append(unit(A(cos(a), sin(a) * .85, .35 + .45 * (i % 3))))
    n = fxb(f'fx_mote{i}', END)
    m.add(lathe([(0, -.15), (.055, 0), (0, .15)], 10, 1, 180).aim(END, SH[-1], UP).paint(L2).use('glow:' + GL), n)
HP = FAR + A(0, 0, 1.2)
for i, q in enumerate((1, -1)):                                            # the great ring in two halves, with flames
    n = fxb(f'fx_half{i}', HP, UP)
    for g in half_ring(q, 1.62 * SK, .125 * SK, 7, 173, 40):
        m.add(seat(g, HP, FRONT, UP), n)
    for k in range(6):
        a = math.radians(15 + 30 * k); d2 = A(q * sin(a), cos(a), 0)
        g = petal(d2 * 1.76 * SK, d2, (0, 0, 1), (.74 if k % 2 else .48) * SK, .32 * SK, 0, RAY, .08 * SK, 0, 8, 0, .03 * SK)
        m.add(seat(tone(g, [(0, L1), (.6, L2), (1, L3)], None, L3, .15).use('glow:' + GL), HP, FRONT, UP), n)
fxb('fx_wave', A(0, -1.7, 1.9), FRONT)
m.add(disc_ring(1.8, .20, 80, '#ffffff', L1, 1, .3).aim(A(0, -1.7, 1.9), unit(A(0, -1, .25)), UP), 'fx_wave')
fxb('fx_dust', A(0, YF, .03))
m.add(disc_ring(1.55, .16, 72, L3, L1, 1, .2).move(0, YF, .03), 'fx_dust')
m.add(disc_ring(1.25, .04, 72, L3, L3, .9, .8).move(0, YF, .032), 'fx_dust')


def fires(K, keys):
    """The two halves behind the head: frame -> (how far apart, scale)."""
    for f, (ap, sc) in keys.items():
        for q, nm in ((1, '.L'), (-1, '.R')):
            K.setdefault(f, {})['halo' + nm] = dict(loc=tuple(HX * q * ap), scale=max(sc, .001))


K = m.blink({}, 40, shut=.35)
fires(K, {0: (0, 1), 45: (.045, 1.02), 90: (0, 1)})
m.play('idle', 90, {0: READY, 45: BREATH}, K, grip, loop=True, step=3)

# ---------------------------------------------------------------- attack: the gate comes down before him, the key turns, the sun comes through
ATT, HIT = 84, 44
COIL = arms(gate(m.fight(1, .30, 1.10, 22, 2, (0, .35)), 1.25, -.75, 10, 10, .42), A(-1.10, .28, 2.40), (-.28, .45, 1), (1, .2, .1), (-1, .5, -.3))
SLAM = arms(gate(m.fight(1, .55, 1.20, 12, 12, (0, .55)), 0, YF, 0, 0), A(-1.02, .05, 2.05), (-.10, -.45, 1), (1, -.1, .1), (-1, .5, -.3))
LOCK = arms(gate(m.fight(1, .62, 1.20, 20, 14, (-.25, 1.0)), 0, YF, 0, 0), A(-.13, .27, 1.80), (.085, -1, .035), (1, .1, 0), (-1, .6, -.1))
TURN = arms(gate(m.fight(1, .66, 1.20, 26, 14, (-.25, 1.0)), 0, YF, 0, 0), A(-.13, .27, 1.80), (.085, -1, .035), (.05, 0, 1), (-1, .5, .3))
OPEN = arms(gate(m.fight(1, .42, 1.25, 8, -4, (-.10, .75)), 0, YF, 0, 0), A(-1.28, .10, 2.30), (-.42, .12, 1), (1, -.2, .3), (-1, .5, -.3))
OPEN['head'] = (-12, 0, 0)
BACK = arms(gate(m.fight(1, .20, .95, 12, 2, (0, .25)), 1.20, -.62, 12, 6, .28), A(-1.10, -.25, 1.85), (-.18, -.05, 1), (1, -.35, 0))
K = m.blink({}, 76)
D = lambda f, k, t=0: K.setdefault(f, {}).update({'door.L': dict(rot=(0, 0, k)), 'door.R': dict(rot=(0, 0, -k))})
for f, k in ((34, 0), (37, 10), (42, 112), (45, 100), (48, 105), (60, 104), (67, 0)):
    D(f, k)
fires(K, {30: (0, 1), 37: (.05, 1.0), HIT: (.17, 1.10), 58: (.12, 1.04), 70: (0, 1)})
showA(K, 'fx_sun', SUNP, (35, .10 * BIG, A(0, YF - .05, RZ), (72, 0, 0)), (39, .42 * BIG, A(0, YF - .12, RZ), (72, 0, 30)), (HIT, 1.02 * BIG, END, (0, 0, 80)), (HIT + 4, 1.38 * BIG, END, (0, 0, 105)), (HIT + 9, 1.24 * BIG, END + A(0, 0, .04), (0, 0, 130)), (HIT + 17, 1.30 * BIG, END + A(0, 0, .1), (0, 0, 165)), (HIT + 23, 0, END + A(0, 0, .2), (0, 0, 220)))
show(K, 'fx_beam', (38, (.3, .15, .3)), (42, (1, 1, 1)), (52, (1.06, 1, 1.06)), (59, (.75, 1, .75)), (64, (.02, 1, .02)))
show(K, 'fx_floor', (38, (.6, .15, 1)), (43, (1, 1, 1)), (57, (1.05, 1, 1)), (64, (.05, 1, 1)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 3, 1.1), (HIT + 9, 0))
for j in range(2):
    show(K, f'fx_ring{j}', (HIT + 3 * j, .3), (HIT + 7 + 3 * j, 1.25), (HIT + 12 + 3 * j, 1.6), (HIT + 15 + 3 * j, 0))
for i, d in enumerate(SH):
    s_ = 1.6 + .5 * (i % 3)
    show(K, f'fx_mote{i}', (HIT + 1, .5, (0, 0, 0)), (HIT + 8, 1.3, tuple(d * s_)), (HIT + 17, 1.0, tuple(d * 1.4 * s_)), (HIT + 24, 0, tuple(d * 1.6 * s_)))
show(K, 'fx_dust', (19, .2), (24, 1.1), (29, 1.35), (33, 0))
m.play('attack', ATT, {10: COIL, 13: COIL, 20: SLAM, 22: SLAM, 28: LOCK, 30: LOCK, 34: TURN, 36: TURN, 42: OPEN, 60: OPEN, 71: BACK}, K, grip, hit=HIT)

# ---------------------------------------------------------------- defend: the gate stands, and round it closes the ring
DEF, GA, GB = 70, 14, 50
LIFT = arms(gate(m.fight(1, .30, 1.10, 18, 2, (0, .35)), .95, -.95, 6, 8, .40), A(-1.15, .10, 1.95), (-.20, .10, 1), (1, -.2, .1), (-1, .5, -.3))
WALL = arms(gate(m.fight(1, .80, 1.20, 16, 14, (0, .60)), 0, YF, 0, 0), A(-1.12, -.10, 1.50), (-.10, -.12, 1), (1, -.3, .1), (-1, .5, -.3))
PUSH = arms(gate(m.fight(1, .95, 1.22, 18, 18, (0, .75)), 0, YF + .10, 0, 3), A(-1.12, -.02, 1.42), (-.10, -.12, 1), (1, -.3, .1), (-1, .5, -.3))
K = m.blink({}, 28, 60, shut=.4)
fires(K, {8: (0, 1), 16: (.10, 1.06), 29: (.05, 1.0), 33: (.16, 1.12), GB: (.08, 1.03), 62: (0, 1)})
RP = A(0, YF - .42, 1.88)
for i, q in enumerate((1, -1)):
    showA(K, f'fx_half{i}', HP, (GA - 6, .45 * BIG, RP + A(q * 1.7, .3, -.2), (0, 0, q * 40)), (GA + 1, 1.04 * BIG, RP + A(-q * .02, 0, 0), (0, 0, 0)), (GA + 4, 1.0 * BIG, RP, (0, 0, 0)), (26, 1.0 * BIG, RP), (31, 1.10 * BIG, RP + A(q * .07, .10, 0), (0, 0, 0)), (37, 1.0 * BIG, RP),
          (GB, 1.0 * BIG, RP), (GB + 7, .35 * BIG, RP + A(q * 1.5, .3, 0), (0, 0, q * 40)), (GB + 9, 0, RP + A(q * 1.7, .3, 0), (0, 0, q * 50)))
show(K, 'fx_wave', (30, .4), (37, 1.3), (42, 1.6), (45, 0))
show(K, 'fx_dust', (GA - 2, .2), (GA + 4, 1.1), (30, 1.0), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {8: LIFT, GA: WALL, 27: WALL, 31: PUSH, 39: WALL, GB: WALL, GB + 9: BACK}, K, grip, guard=(GA, GB))

# ---------------------------------------------------------------- summon: curled round the ring of light; it parts, rises behind his head, and the gate comes up beside him
SUM = 63
RING0 = A(0, -.62, 1.22)


def curl(head, lean, sink=2.30):
    p = gate(m.fight(1, sink, .46, 6, lean, (0, .10)), 1.78, -.10, 20, 3, -3.7)
    m.place(p, 'leg.R', A(-.26, .66, m.P['ankle'][2] + .11), (-.25, -.6, -1), quat((40, 0, -10)))
    m.hold(p, -1, A(-.98, -.46, 1.50), (-.03, .02, 1), (1, -.35, 0), (-1, .4, -.2))
    m.place(p, 'arm.L', A(.42, -.72, .92), (1, .1, -.3), quat((0, 40, -70)))
    p['head'] = head
    return p


CURL, WAKE = curl((30, 0, 0), 26), curl((-6, 0, 0), 8, 2.20)
RISE = gate(m.stand(-1, 2, 1.35, 0), 1.78, -.10, 20, 3, -.9)
m.hold(RISE, -1, A(-1.14, -.42, 1.95), (-.14, -.05, 1), (1, -.35, 0), (-1, .5, -.4)); m.place(RISE, 'arm.L', A(1.12, -.62, 1.95), (1, .3, -.4), quat((0, -10, -60)))
RISE['head'] = (-12, 0, 0); RISE['chest'] = (-8, -5, -5)
SET = arms(gate(m.stand(-1, 8, 1.35, -6), 1.78, -.10, 20, 3), A(-1.10, -.50, 1.47), (-.16, -.10, 1), (1, -.35, 0))
SET['hips']['loc'] = (-.11 * U, 0, -.13 * U)
K = {}
for f_, v in ((1, .05), (15, .05), (20, 1.4), (34, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
fires(K, {0: (.2, .001), 34: (.2, .001), 38: (.13, 1.12), 44: (0, .98), 50: (0, 1)})
HB = HO + A(0, .10, 0)
for i, q in enumerate((1, -1)):
    showA(K, f'fx_half{i}', HP, (1, .42 * BIG, RING0, (0, 0, 0)), (14, .45 * BIG, RING0, (0, 0, 0)), (19, .50 * BIG, RING0 + A(q * .16, -.05, .08), (0, 0, 0)), (28, .52 * BIG, A(q * 1.05, -.35, 2.45), (0, 0, q * 35)), (36, .36 * BIG, HB + A(q * .10, 0, 0), (0, 0, 0)), (39, 0, HB, (0, 0, 0)))
show(K, 'fx_dust', (44, .2, (1.6, 1.15, 0)), (50, 1.0, (1.6, 1.15, 0)), (56, 1.25, (1.6, 1.15, 0)), (60, 0, (1.6, 1.15, 0)))
for i, d in enumerate(SH):
    b_ = HB - END
    show(K, f'fx_mote{i}', (36, .4, tuple(b_)), (43, 1.0, tuple(b_ + d * [1, .5, 1] * 1.0)), (54, 0, tuple(b_ + d * [1, .5, 1] * 1.5)))
gate_on = lambda a, f: grip(a, f, float(smoothstep(f, 36, 44)))
m.play('summon', SUM, {0: CURL, 14: CURL, 22: WAKE, 25: WAKE, 36: RISE, 40: RISE, 46: SET, SUM: READY}, K, gate_on)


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
    for g in m.parts:                                                       # the armour of the chest keeps its shape
        if g.w[0] == 'map' and ('spine' in g.w[1] or 'hand.L' in g.w[1] and 'upper.L' not in g.w[1]) and dense(g) > 1500 and g.mat in ('metal', 'bone'):
            g.keep = True
    for g in m.parts:
        if g.fx or getattr(g, 'keep', False) or g.sharp == 181:
            continue
        c_ = dense(g)
        if g.mat == 'skin' and c_ > 5000:
            thin(g, 3000)
        elif g.mat == 'skin' and c_ > 3000:
            thin(g, 1300)
        elif c_ > 420 and g.w[0] == 'map' and g.mat in ('cloth', 'metal', 'bone'):
            thin(g, int(c_ * THIN))
        elif c_ > 420 and g.mat == 'metal' and not g.w[0] == 'map' and not g.w[1][0].startswith('fx'):
            thin(g, int(c_ * .36))
    for gs_ in groups.values():
        v, f, n = [], [], 0
        for g in gs_:
            v.append(g.v); f += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
        tr = BVHTree.FromPolygons([tuple(p) for p in np.vstack(v)], f)
        for g in gs_:
            if getattr(g, 'keep', False) or (g.sharp == 181 and g.w[1][0][:4] in ('halo', 'door', 'gate')):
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
        clip, *fr = [x for x in sys.argv[2:] if x[:2] != '--'] or ['']
        v = (('body', 28, 4), ('body', 190, 8), ((A(.05, -.1, 3.05), 1.7), 18, 2), ((A(.2, 0, 2.4), 2.6), -135, 50), ((A(1.4, -.4, 1.7), 3.7), 16, 3))
        m.preview(sys.argv[1], [((A(0, -.3, 2), 5.4), 28, 4)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=4, pitch=-5, zoom=1.2), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)
