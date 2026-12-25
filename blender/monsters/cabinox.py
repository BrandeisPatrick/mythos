"""Cabinox, Coin-Op Guardian: an arcade cabinet that stood up and became a knight. Its curved side walls are helmet and breast, the screen its face
with two eyes of light, the control panel a ledge over the chest. In the right hand a joystick as a mace, on the left arm a coin as large as a shield.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import forge as _kit

m = Human('cabinox', 'Cabinox, Coin-Op Guardian', H=1.62, build=dict(mix=1.18, wide=1.32, legs=.86, jaw=1.0, heads=7.5, arm=1.10), deck='Arcade', role='small', attribute='THUNDER', type='Machine', level=3,
          atk=1000, defense=2000, accent='#35d0f2', range='melee', reach=1.8,
          lore='When the hall was closed it stayed behind to guard the last coin ever paid. '
               'The coin is still good, and whoever asks for it back is given one more game.')
m.budget = 120000
_ring = ring
ring = lambda R, r, seg=32, sides=8: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(R, r, max(20, int(seg * .85)), 6 if r < .035 * m.U else sides))
U = m.U
C0, C1, C2, C3 = '#0b5f88', '#1fb0dc', '#3fd6f6', '#c4f7ff'              # cyan, dark to light
INK, NAVY, SLATE = '#10172e', '#1b2850', '#34508e'
WHITE, SIL, STEEL = '#f4fbff', '#cfe3ee', '#8ea6bd'
MAG, MAG0 = '#ff2f7e', '#9c0c46'
YEL, AMB, AMB0 = '#ffe45a', '#ffc233', '#b86a08'
GC, GY, GM = 'glow:#7fe9ff', 'glow:' + YEL, 'glow:' + MAG
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U


def disc(r, h, seg=36, soft=.4):
    e = min(h, r) * soft
    return lathe([(0, 0), (r, 0), (r, h - e), (r - .3 * e, h - .3 * e), (r - e, h), (0, h)], seg, 1, 180)


def dome(r, h, seg=32):
    t = np.linspace(0, pi / 2, 8 if seg > 26 else 6 if seg > 20 else 4)
    return lathe([(0, -.02 * r)] + [(r * cos(x), h * sin(x)) for x in t[:-1]] + [(0, h)], seg, 1, 180)


def loop(P, R, n=7):
    """A closed outline through the points with round corners of radius R (one number or one a point), evenly dense."""
    P = np.asarray(P, float); k = len(P); R = np.broadcast_to(R, k)
    out = []
    for i in range(k):
        a, b, c = P[i - 1], P[i], P[(i + 1) % k]
        u, v = unit(a - b), unit(c - b)
        r = min(R[i], .49 * np.linalg.norm(a - b), .49 * np.linalg.norm(c - b))
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * (b + u * r) + 2 * t * (1 - t) * b + t * t * (b + v * r))
    out = np.array(out)
    q = np.vstack([out, out[:1]])                                        # even steps
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    m_ = max(30, k * 7)
    s = np.linspace(0, d[-1], m_, endpoint=False)
    return np.stack([np.interp(s, d, q[:, j]) for j in range(2)], 1)


def slab(o, x0, x1, r, bulge=.0, both=True):
    """A thick body with the side outline o = [(y, z)], from x0 to x1, its rims rolled with radius r, its faces gently domed. In heads."""
    o = np.asarray(o, float)
    c = o.mean(0)
    T = np.roll(o, -1, 0) - np.roll(o, 1, 0); N = np.stack([T[:, 1], -T[:, 0]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    if ((o - c) * N).sum() < 0:
        N = -N
    rows = []
    lay = lambda x, q: np.stack([np.full(len(q), x), q[:, 0], q[:, 1]], 1)
    for s, x in ((-1, x0), (1, x1)):
        part = []
        for t in np.linspace(0, pi / 2, 5):
            part.append(lay(x - s * r * (1 - sin(t)), o - N * r * (1 - cos(t))))
        i = o - N * r
        for k in (.80, .50, .16):
            part.append(lay(x + s * bulge * (1 - k * k), c + (i - c) * k))
        part = part[::-1]
        rows += part if s < 0 else part[::-1]
    g = _kit._stitch(rows, True, 180).scale(U)
    g.n = len(o)
    return g


def rim(o, x, r, col, bone, mat='bone', out=1.0):
    """The rolled edge moulding of a cabinet wall."""
    o = np.asarray(o, float)
    P = np.stack([np.full(len(o), x), o[:, 0], o[:, 1]], 1) * U
    m.add(cord(P, np.tile(A(1, 0, 0), (len(P), 1)), r * U, 1, True, None, col, 10, mat), bone)


def barrel(a, b, R, col, bone, n=32, sq=.80, front=FRONT, trim=None):
    """A great round shell round a limb, from a to b; R = [(t, half width)], t = 0 at a. A little square, with rolled ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a); f = unit(np.asarray(front, float) - d * (np.asarray(front, float) @ d)); s = np.cross(d, f)
    t_, r_ = spline(np.array(R, float), 3).T
    L = np.linalg.norm(b - a)
    an = np.linspace(0, 2 * pi, n, endpoint=False)
    ca, sa = np.sign(cos(an)) * np.abs(cos(an)) ** sq, np.sign(sin(an)) * np.abs(sin(an)) ** sq
    rows = [a + d * t * L + (np.outer(ca, s) + np.outer(sa, f)) * r * U for t, r in zip(t_, r_)]
    g = rings([a + d * (t_[0] + .03) * L + (rows[0] - a - d * t_[0] * L) * .78] + rows + [a + d * (t_[-1] - .03) * L + (rows[-1] - a - d * t_[-1] * L) * .78])
    k = np.repeat(np.concatenate([[0], np.linspace(0, 1, len(rows)), [1]]), n)
    g.col[:, :3] = ramp([(0, col[0]), (.5, col[1]), (1, col[2])], k)
    m.add(g.use('bone'), bone)
    if trim:
        for i in (0, -1):
            m.add(cord(rows[i], rows[i] - rows[i].mean(0), .024 * U, 1, True, None, trim, 6, 'metal'), bone)
    return lambda t, an_, o=0: a + d * t * L + (s * sin(an_) + f * cos(an_)) * (np.interp(t, t_, r_) + o) * U


m.hands(left=200, right=205)
m.shell(lambda c: lo(hi(c.arm + 1.5, c.leg + 5, 94 - c.z), 139 - c.z, c.headless, (1.04 - c.sh) * 37), .006, NAVY, None, mat='skin', relax=1)      # rubber under the plates; the trunk is all cabinet

# ---------------------------------------------------------------- the breast: lower half of the cabinet, with the control panel as a ledge
lowbody = loop([(.78, 3.95), (.92, 6.55), (-.55, 6.62), (-1.28, 6.12), (-1.30, 5.86), (-.80, 5.45), (-.66, 3.95)], (.30, .30, .25, .16, .16, .40, .30))
wall = loop([(.90, 4.10), (1.06, 6.72), (-.62, 6.78), (-1.42, 6.20), (-1.44, 5.80), (-.94, 5.38), (-.82, 4.15), (.0, 3.84)], (.30, .40, .30, .18, .20, .45, .30, .5))
g = slab(lowbody, -.95, .95, .12)
g.grad(NAVY, SLATE, 'z')
m.add(g.use('bone'), 'chest')
for q, n in SIDES:
    x0, x1 = sorted((q * .90, q * 1.20))
    g = slab(wall, x0, x1, .10, .10)
    g.col[:, :3] = ramp([(0, C0), (.45, C1), (1, C2)], (g.v[:, 2] / U - 3.9) / 2.9)
    m.add(g.use('bone'), 'chest')
    rim(wall, q * 1.055, .046, WHITE, 'chest')
# the panel: a dark plate on the ledge, six lit buttons and the socket of the stick
pn = unit(A(0, -.50, .73)); pd = unit(A(0, -.73, -.50))
pc = V(0, -.90, 6.395)
m.add(slab(loop([(-.40, -.03), (.40, -.03), (.40, .05), (-.40, .05)], .03, 4), -.84, .84, .03).warp(lambda v: v @ np.array([[1, 0, 0], list(pd), list(pn)]) + pc).paint(INK).use('bone'), 'chest')
for i, (x, y, c, mt) in enumerate(((.08, -.12, MAG, GM), (.36, -.16, YEL, GY), (.64, -.12, C3, GC), (.08, .17, C3, GC), (.36, .13, MAG, GM), (.64, .17, YEL, GY))):
    p = pc + V(x, 0, 0) + pd * y * U + pn * .045 * U
    m.add(ring(.108 * U, .018 * U, 24, 6).aim(p + pn * .012 * U, pn).paint(WHITE).use('bone'), 'chest')
    m.add(dome(.092 * U, .070 * U, 20).aim(p, pn, UP).paint(c).use(mt), 'chest')
p = pc + V(-.46, 0, 0) + pn * .04 * U
m.add(lathe([(.27, 0), (.27, .03), (.20, .055), (.19, .085), (.13, .10), (.12, .14), (.05, .15), (0, .15)], 36, 2, 180).scale(U).aim(p, pn, UP).paint(SLATE).use('bone'), 'chest')
m.add(rod(np.array([p + pn * .10 * U, p + pn * .34 * U]), .038 * U, 12, 1).paint(SIL).use('metal'), 'chest')
m.add(ball(.135 * U, 24, 16).move(*(p + pn * .42 * U)).grad(MAG0, MAG).use('bone'), 'chest')

# the belly: the coin door, two lit slots over a round lock, set in a steel frame
door = V(0, -.725, 4.72)
dn = unit(A(0, -1, -.10)); du = unit(UP - dn * dn[2])
fr = lambda x, z, o=0: door + A(1, 0, 0) * x * U + du * z * U + dn * o * U
box = lambda w, h, t, r, c, mt, x, z, o: m.add(slab(loop([(-h, -t), (h, -t), (h, t), (-h, t)], r, 4), -w, w, r * .8).warp(lambda v: fr(0, 0) + np.outer(v[:, 0] / U + x, A(1, 0, 0)) * U + np.outer(v[:, 1] / U + z, du) * U + np.outer(v[:, 2] / U + o, dn) * U).paint(c).use(mt), 'spine' if 0 else 'chest')
box(.62, .36, .06, .05, STEEL, 'metal', 0, 0, .02)
box(.54, .29, .05, .04, INK, 'bone', 0, 0, .05)
for x, c, mt in ((-.24, YEL, GY), (.24, YEL, GY)):
    box(.155, .185, .035, .03, SLATE, 'bone', x, .02, .09)
    box(.030, .110, .020, .018, c, mt, x, .02, .125)

# ---------------------------------------------------------------- the helmet: marquee, sunken screen, cheek walls
hel = loop([(.62, 6.45), (.74, 7.75), (.48, 8.22), (-.62, 8.34), (-.88, 8.16), (-.84, 7.78), (-.50, 7.62), (-.62, 6.62), (-.30, 6.40)], (.30, .40, .35, .20, .12, .14, .10, .14, .2))
cheek = loop([(.74, 6.40), (.90, 7.78), (.60, 8.36), (-.70, 8.50), (-1.06, 8.24), (-1.02, 7.74), (-.80, 7.40), (-.96, 6.72), (-.80, 6.34), (-.10, 6.22)], (.35, .45, .40, .28, .20, .20, .45, .30, .22, .4))
g = slab(hel, -.76, .76, .08)
g.grad(INK, NAVY, 'z')
m.add(g.use('bone'), 'head')
for q, n in SIDES:
    x0, x1 = sorted((q * .72, q * .97))
    g = slab(cheek, x0, x1, .085, .085)
    g.col[:, :3] = ramp([(0, C0), (.40, C1), (1, C2)], (g.v[:, 2] / U - 6.3) / 2.1)
    m.add(g.use('bone'), 'head')
    rim(cheek, q * .845, .040, WHITE, 'head')
    # the hinge: a round boss with a lit ring
    o = V(q * 1.02, .10, 7.38); e = A(q, 0, 0)
    m.add(lathe([(0, 0), (.33, 0), (.345, .04), (.30, .09), (.22, .10), (.20, .07), (0, .07)], 44, 2, 180).scale(U).aim(o - e * .02 * U, e, UP).grad(SLATE, NAVY, 'z').use('bone'), 'head')
    m.add(ring(.255 * U, .024 * U, 40, 8).aim(o + e * .085 * U, e).paint(YEL).use(GY), 'head')
    m.add(dome(.15 * U, .10 * U, 28).aim(o + e * .05 * U, e, UP).paint(WHITE).use('bone'), 'head')
# the screen: a bulging dark tube in a soft frame, leaning back
sc0, sc1 = V(0, -.66, 6.66), V(0, -.55, 7.60)
su = unit(sc1 - sc0); sn = unit(np.cross(A(1, 0, 0), su)); sn = sn if sn[1] < 0 else -sn
SH = np.linalg.norm(sc1 - sc0) / U
scr = lambda x, z: sc0 + A(1, 0, 0) * x * U + su * (z + .5) * SH * U + sn * (.030 + .13 * (1 - (x / .72) ** 2) * (1 - (z / .5) ** 2)) * U
nx, nz = 25, 17
X, Z = np.meshgrid(np.linspace(-.72, .72, nx), np.linspace(-.5, .5, nz))
P = np.array([scr(x, z) for x, z in zip(X.ravel(), Z.ravel())])
f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
if np.cross(P[1] - P[0], P[nx] - P[0]) @ sn < 0:
    f = [q[::-1] for q in f]
g = Geo(P, f, mat='bone', sharp=180)
g.col[:, :3] = ramp([(0, '#154a7a'), (.55, '#0b1c3e'), (1, '#070c1e')], np.clip(np.hypot(X.ravel() / .72, Z.ravel() / .5), 0, 1))
m.add(g, 'head')


def on_screen(x, z, w, t, col, mat, bone='head', o=.012, sides=10):
    P = np.array([scr(a, b) for a, b in zip(x, z)])
    m.add(sweep(P + sn * o * U, sn, np.asarray(w) * U, t * U, 0, sides).paint(col).use(mat), bone)


for k in np.linspace(-.40, .40, 9):                                      # quiet scan lines
    x = np.linspace(-.68, .68, 13)
    on_screen(x, 0 * x + k, .005 + 0 * x, .003, '#1a4f80', 'bone', o=.004, sides=6)
for q, n in SIDES:                                                       # the eyes: two hard wedges of light under a low brow
    c = scr(q * .34, .10)
    m.bone('eye' + n, c, c + su * .12 * U, 'head')
    o_ = loop([(.055, -.045), (.10, .015), (.56, .30), (.635, .24), (.60, .09)], (.02, .05, .04, .05, .08), 4)
    c_ = np.array([.39, .115])
    for s_, col, mt, o in ((1, '#f0a020', 'glow:#ffb42e', .010), (.76, YEL, GY, .016), (.42, '#fffbe0', 'glow:#ffffff', .022)):
        g = flat(c_ + (o_ - c_) * [s_ * .5 + .5 if s_ > .5 else .62, s_], .012, .004, 3)
        g.v = np.array([scr(q * x_, z_) + sn * (o - y_) * U for x_, y_, z_ in g.v])
        if (g.normals() @ sn).sum() < 0:
            g.f = [f_[::-1] for f_ in g.f]
        m.add(g.paint(col).use(mt), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, V(0, -.7, 6.9), V(0, -.7, 6.98), 'head')
# the marquee: a lit sign over the brow that comes down to a point, a row of lamps under it
mq = lambda x, z: V(x, -.90 - .10 * (1 - (x / .74) ** 2) + .16 * (z - 8.0), z)
x = np.linspace(-.71, .71, 31)
g = sweep(np.array([mq(a, 8.03) for a in x]), FRONT, .235 * U, .040 * U, 0, 20, 0, True, .35); m.add(g.paint(WHITE).use('bone'), 'head')
g = sweep(np.array([mq(a, 8.03) + FRONT * .030 * U for a in x[1:-1]]), FRONT, .185 * U, .030 * U, 0, 20, 0, True, .35)
g.col[:, :3] = ramp([(0, AMB), (1, '#fff3a8')], 1 - np.abs(g.t - .5) * 2)
m.add(g.use('glow:' + AMB), 'head')
bolt = np.array([(.10, .30), (-.20, -.05), (-.02, -.03), (-.11, -.32), (.21, .06), (.03, .04)])
m.add(extrude(loop(bolt, .03, 3) * .56, .05, .008, 1, 180).scale(U).move(*(mq(0, 8.03) + FRONT * .072 * U)).paint(NAVY).use('bone'), 'head')
for q in (1, -1):
    for k in range(2):                                                   # two bars on each side of the sign
        xx = np.linspace(.24, .60 - .11 * k, 9) * q
        m.add(sweep(np.array([mq(a, 8.10 - .13 * k) + FRONT * .066 * U for a in xx]), FRONT, .030 * U, .012 * U, 0, 10, 0, True, .6).paint(NAVY).use('bone'), 'head')
x = np.linspace(-.71, .71, 33)
brow = np.array([V(a, -.93 - .09 * (1 - (a / .72) ** 2), 7.74 - .20 * (1 - abs(a) / .72) ** 1.2) for a in x])
g = sweep(brow, unit(A(0, -1, -.25)), .085 * U, .055 * U, 0, 16, 0, True, .7); g.paint(C1); g.tint(C2, smoothstep(g.u, -.2, .6))
m.add(g.use('bone'), 'head')
# the crest: three broad steps of a keel over the roof, a lit line along it
Q = spline(np.array([(-.88, 8.50, .06), (-.45, 8.62, .16), (.20, 8.68, .27), (.82, 8.52, .38), (1.06, 8.05, .38), (1.02, 7.50, .26), (.90, 7.05, .08)]), 5)
P = np.stack([0 * Q[:, 0], Q[:, 0], Q[:, 1]], 1) * U
T = np.gradient(P, axis=0); N = np.stack([0 * T[:, 0], -T[:, 2], T[:, 1]], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
g = sweep(P, N, .165 * U * np.minimum(1, Q[:, 2] * 3 + .35), Q[:, 2] * U, 0, 20, 0, True, .62)
g.grad(NAVY, SLATE, 'z', 7.2 * U, 9.0 * U); m.add(g.use('bone'), 'head')
CR_ = P + N * Q[:, 2:] * U
P, N = CR_[2:-3], N[2:-3]
m.add(sweep(P, N, .050 * U, .022 * U, 0, 10).paint(YEL).use(GY), 'head')

# ---------------------------------------------------------------- the back: a round vent under a lit sign, two rounded ribs
bk = V(0, .985, 5.72)
bd = unit(A(0, 1, .06))
m.add(disc(.60 * U, .10 * U, 56, .6).aim(bk - bd * .03 * U, bd, UP).grad(C0, C1).use('bone'), 'chest')
m.add(ring(.595 * U, .036 * U, 56, 8).aim(bk + bd * .035 * U, bd).paint(WHITE).use('bone'), 'chest')
m.add(disc(.47 * U, .05 * U, 48, .5).aim(bk + bd * .055 * U, bd, UP).paint(INK).use('bone'), 'chest')
bu = unit(UP - bd * bd[2])
g = extrude(loop(bolt * [-1, 1], .04, 3) * 1.12, .08, .02, 1, 180).scale(U).rot(z=180)
m.add(g.move(*(bk + bd * .13 * U)).paint(YEL).use(GY), 'chest')
for q, n in SIDES:
    P = np.array([V(q * .74, y, z) for y, z in ((.95, 4.95), (1.04, 5.5), (1.06, 6.1), (.98, 6.6))])
    m.add(rod(P, .075 * U, 14, 6).paint(WHITE).use('bone'), 'chest')

# ---------------------------------------------------------------- waist, tassets
for i, (aa, L, W, Rx, Ry) in enumerate(((0, .86, 1.15, 0, .84), (1.42, 1.12, 1.30, 1.10, .3), (-1.42, 1.12, 1.30, 1.10, .3), (pi, 1.12, 1.90, 0, .92))):
    r_ = A(sin(aa), -cos(aa), 0)
    o = V(0, .06, 4.10) + r_ * [Rx, Ry, 0] * U
    b = m.bone(f'plate{i}', o, o - UP * L * U + r_ * .3 * U, 'hips')
    g = petal(o, -UP + r_ * .24, r_, L * U, W * U, 4, (np.array([0, .06, .25, .45, .65, .80, .90, .96, 1.0]), np.array([.90, .95, .98, 1.0, 1.0, .99, .95, .86, .62])), .10 * U, -.13, 26, 4)
    cols = (NAVY, NAVY, SLATE) if i == 0 else (C2, C1, C0)
    m.add(tone(g, [(0, cols[0]), (.5, cols[1]), (1, cols[2])], NAVY, None).use('bone'), b)
    sd = unit(np.cross(UP, r_))
    for k, c_ in ((.60, YEL), (.78, C3)):                                # two lines of light across each
        P = np.array([o + (-UP + r_ * .24) * k * L * .97 * U + sd * x * W * U + r_ * (.095 - .30 * x * x * W) * U for x in np.linspace(-.30, .30, 9)])
        m.add(sweep(P, r_, .030 * U, .018 * U, 0, 8).paint(c_).use(GY if c_ == YEL else GC), b)

# ---------------------------------------------------------------- arms: great domes, rubber joints, round forearms
for q, n in SIDES:
    S, E, Wr = (m.P[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist'))
    e = unit(A(q * .70, 0, .72))
    R = .84 * U
    t = np.linspace(0, 1.36, 11)
    g = lathe([(R * sin(x), R * .84 * cos(x)) for x in t] + [((R - .09 * U) * sin(x), (R - .09 * U) * .84 * cos(x)) for x in t[::-1]], 52, 1, 180)
    g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], np.clip(g.v[:, 2] / (R * .84), 0, 1))
    o = S + V(q * .52, 0, .02)
    pad = m.bone('pad' + n, S, S + V(q * .5, 0, 0), 'chest')
    m.add(g.aim(o, e, FRONT).use('bone'), pad)
    a = np.linspace(0, 2 * pi, 52, endpoint=False)
    for v_, r_, c_ in ((1.36, .036, WHITE), (.98, .014, C3)):
        P = np.stack([R * sin(v_) * cos(a), R * sin(v_) * sin(a), np.full(52, R * .84 * cos(v_))], 1)
        m.add(cord(P, np.stack([cos(a), sin(a), 0 * a + .5], 1), r_ * U, 1, True, None, c_, 8, 'bone').aim(o, e, FRONT), pad)
    top = o + e * R * .84
    m.add(ring(.27 * U, .035 * U, 40, 8).aim(top - e * .035 * U, e).paint(WHITE).use('bone'), pad)
    m.add(dome(.235 * U, .12 * U, 32).aim(top - e * .05 * U, e, UP).paint(YEL if q > 0 else MAG).use(GY if q > 0 else GM), pad)
    d = unit(E - S); L = np.linalg.norm(E - S)
    for i in range(4):                                                   # a rubber sleeve in soft rings
        m.add(ring((.285 - .008 * i) * U, .085 * U, 26, 8).aim(S + d * L * (.52 + .15 * i), d).paint((SLATE, NAVY)[i % 2]).use('skin'), 'upper' + n)
    m.add(ball((.33 * U, .33 * U, .33 * U), 26, 16).move(*E).grad(NAVY, SLATE).use('skin'), 'fore' + n)
    at = barrel(E, Wr, [(.12, .34), (.17, .42), (.45, .485), (.80, .47), (.98, .40), (1.03, .33)], (C2, C1, C0), 'fore' + n, trim=SIL, front=A(q, 0, .2))
    g_, ax, pn_ = m.grip[q]
    fd = unit(Wr - E); kd = unit(-pn_ - fd * (-pn_ @ fd))
    P = np.array([E + (Wr - E) * k + kd * (np.interp(k, [.2, .45, .85], [.445, .50, .49])) * U for k in np.linspace(.26, .82, 14)])
    m.add(sweep(P, kd, .085 * U, .020 * U, 0, 12, 0, True, .5).paint(NAVY).use('bone'), 'fore' + n)
    for i, k in enumerate((.34, .48, .62, .76)):                         # four lamps in a row on the arm
        m.add(dome(.052 * U, .040 * U, 18).aim(E + (Wr - E) * k + kd * (np.interp(k, [.2, .45, .85], [.445, .50, .49]) + .015) * U, kd, fd).paint((YEL, C3)[i % 2]).use((GY, GC)[i % 2]), 'fore' + n)
    c0 = Wr + fd * .30 * U
    m.add(block((.50 * U, .17 * U, .46 * U), bevel=.07 * U, seg=3, sharp=180).aim(c0 + kd * .17 * U, fd, kd).grad(NAVY, SLATE, tuple(kd)).use('bone'), 'hand' + n)
    m.add(block((.52 * U, .24 * U, .20 * U), bevel=.075 * U, seg=3, sharp=180).aim(c0 + fd * .26 * U + kd * .10 * U, fd, kd).paint(WHITE).use('bone'), 'hand' + n)

m.shell(lambda c: lo((c.th - .22) * 40, (.84 - c.th) * 40, c.leg + 4), .075, lambda c: ramp([(0, C2), (.5, C1), (1, C0)], c.th), SIL, mat='bone', trim_r=.026, trim_mat='metal', relax=16)
# ---------------------------------------------------------------- legs: rubber thighs with a guard, wide round greaves like the feet of the machine
for q, n in SIDES:
    H_, Kn, An = (m.P[k] * [q, 1, 1] for k in ('thigh', 'knee', 'ankle'))
    m.add(ball((.34 * U, .34 * U, .36 * U), 26, 16).move(*Kn).grad(NAVY, SLATE).use('skin'), 'shin' + n)
    g = petal(Kn + V(0, -.36, -.34), UP, FRONT, .74 * U, .56 * U, 6, bud(16, .35, .62, .50), .10 * U, -.36, 22, 26, .04 * U)      # a broad knee guard
    m.add(tone(g, [(0, C1), (1, C2)], NAVY, SIL, .10).use('bone'), 'shin' + n)
    m.add(sweep(np.array([Kn + V(x, -.475 + .35 * x * x, .06) for x in np.linspace(-.13, .13, 9)]), FRONT, .035 * U, .02 * U, 0, 10).paint(YEL).use(GY), 'shin' + n)
    at = barrel(Kn, An, [(.14, .34), (.20, .43), (.45, .47), (.80, .45), (.98, .52), (1.04, .46)], (C2, C1, C0), 'shin' + n, trim=SIL)
    P = np.array([at(k, 0, .012) for k in np.linspace(.32, .90, 14)])
    m.add(sweep(P, FRONT, U * np.linspace(.13, .10, 14), .030 * U, 0, 14, 0, True, .5).paint(NAVY).use('bone'), 'shin' + n)
    for k in (.42, .56, .70):
        m.add(dome(.050 * U, .040 * U, 16).aim(at(k, 0, .040), FRONT, UP).paint(YEL).use(GY), 'shin' + n)
    to = m.P['toe'] * [q, 1, 1]
    f_ = unit((to - An) * [1, 1, 0]); yaw = math.degrees(math.atan2(f_[0], -f_[1]))
    foot = loop([(.50, .03), (.52, .42), (.10, .62), (-.50, .52), (-1.08, .28), (-1.12, .03)], (.08, .22, .3, .4, .20, .06))
    g = slab(foot, -.42, .42, .17, .03); g.grad(C0, C2, 'z')
    m.add(g.rot(z=yaw).move(*(An * [1, 1, 0])).use('bone'), 'foot' + n)
    sole = loop([(.54, .0), (.54, .09), (-1.16, .09), (-1.16, .0)], .04, 3)
    m.add(slab(sole, -.45, .45, .04).rot(z=yaw).move(*(An * [1, 1, 0])).paint(NAVY).use('bone'), 'foot' + n)

# ---------------------------------------------------------------- the mace: a joystick, its red ball as heavy as a head
g_, ax, pn_ = m.grip[-1]
B = lambda z: g_ + ax * z * U
m.bone('mace', B(0), B(1.0), 'hand.R')
m.add(rod(np.array([B(-.72), B(1.75)]), .072 * U, 18, 1).paint(SIL).use('metal'), 'mace')
for i in range(7):
    m.add(ring(.090 * U, .040 * U, 24, 8).aim(B(-.42 + .14 * i), ax).paint(NAVY).use('skin'), 'mace')
m.add(lathe([(0, -.10), (.16, -.10), (.20, -.03), (.16, .05), (0, .06)], 32, 2, 180).scale(U).aim(B(-.78), ax, pn_).paint(SIL).use('metal'), 'mace')
m.add(lathe([(.10, 0), (.30, .02), (.33, .07), (.27, .13), (.22, .15), (.23, .21), (.16, .26), (.15, .33), (.09, .37)], 36, 2, 180).scale(U).aim(B(.92), ax, pn_).grad(NAVY, SLATE).use('bone'), 'mace')
MB, MR = B(2.10), .56
m.add(ball(MR * U, 40, 22).aim(MB, ax, pn_).use('bone').grad(MAG0, MAG, tuple(ax * .3 + UP * 0 - pn_ * .9)), 'mace')
for h_, r_ in ((-.30, .050), (.30, .050)):                              # two steel bands and a row of lit studs between them
    m.add(ring(math.sqrt(MR ** 2 - h_ ** 2) * U, r_ * .8 * U, 48, 8).aim(MB + ax * h_ * U, ax).paint(SIL).use('metal'), 'mace')
s1 = unit(np.cross(ax, pn_))
for i in range(6):
    a_ = 2 * pi * i / 6
    e = s1 * cos(a_) + unit(pn_) * sin(a_)
    m.add(lathe([(.19, -.05), (.19, .02), (.13, .10), (.07, .17), (0, .19)], 24, 3, 180).scale(U).aim(MB + e * (MR - .01) * U, e, ax).paint(SIL).use('metal'), 'mace')
m.add(dome(.20 * U, .12 * U, 28).aim(MB + ax * (MR - .035) * U, ax, pn_).paint(SIL).use('metal'), 'mace')

# ---------------------------------------------------------------- the coin: milled rim, a ring of beads, the bolt between two bars, both faces struck
E, Wr = m.P['elbow'], m.P['wrist']
fd = unit(Wr - E); kd = unit(-m.grip[1][2] - fd * (-m.grip[1][2] @ fd))
CC, CR = E + (Wr - E) * .74 + kd * .66 * U, 1.62
m.bone('coin', CC, CC + kd * .5 * U, 'fore.L')
cx, cu = unit(np.cross(fd, kd)), fd
n = 160
a = np.linspace(0, 2 * pi, n, endpoint=False)
mill = 1 + .007 * cos(a * 40)
rows = []
for r_, h_ in ((.0, -.075), (.60, -.075), (.80, -.070), (.85, -.115), (.93, -.125), (.985, -.095), (1.0, -.05), (1.0, .05), (.985, .095), (.93, .125), (.85, .115), (.80, .070), (.60, .075), (.0, .075)):
    k = mill if r_ >= .985 else 1
    rows.append(np.stack([CR * r_ * k * cos(a), CR * r_ * k * sin(a), np.full(n, h_)], 1) if r_ > 0 else np.array([[0, 0, h_]]))
g = _kit._stitch(rows, False, 180)
rr = np.hypot(g.v[:, 0], g.v[:, 1]) / CR
g.col[:, :3] = ramp([(0, '#ffe07a'), (.80, '#ffd257'), (.83, '#c98a1c'), (.87, '#ffe48c'), (1, '#ffcf4a')], rr)
put = lambda g_: g_.scale(U).aim(CC, kd, cu)
m.add(put(g).use('metal'), 'coin')
for s_ in (1, -1):
    F_ = lambda g_: m.add((g_ if s_ > 0 else g_.rot(y=180)).scale(U).aim(CC, kd, cu), 'coin')
    F_(ring(CR * .60, .035, 64).move(0, 0, .085).paint('#fff0a8').use('metal'))
    for i in range(16):
        t = 2 * pi * i / 16
        F_(ball((.050, .050, .030), 8, 5).move(CR * .71 * cos(t), CR * .71 * sin(t), .085).paint('#fff0a8').use('metal'))
    SIGN = globals().setdefault('SIGN', [])
    b_ = extrude(loop(bolt, .03, 3) * 1.95, .10, .025, 1, 180).rot(x=-90).move(0, 0, .11)
    SIGN.append(F_(b_.paint(C2).use('glow:#3fd6f6')))
    for i in range(12):                                                  # short rays round the bolt
        t = 2 * pi * i / 12
        P = np.array([(CR * k * cos(t), CR * k * sin(t), .083) for k in np.linspace(.47, .55, 5)])
        F_(sweep(P, UP, .040, .022, 0, 8).paint('#fff0a8').use('metal'))
m.add(rod(np.array([CC - kd * .10 * U, E + (Wr - E) * .74 + kd * .42 * U]), .20 * U, 20, 1).paint(NAVY).use('skin'), 'fore.L')


# ---------------------------------------------------------------- posture
def pose(p, L, R, tip, palm=(1, 0, 0), Lf=(0, -1, 0), lp=(.9, .5, -.5), rp=(-.9, .5, -.6)):
    """Left wrist at L with the face of the coin towards Lf; right grip at R with the mace along tip. Places in heads."""
    q0, q1 = m.P['wrist'], m.P['elbow']
    m.hold(p, -1, A(*R) * U, tip, palm, rp)
    k = unit(Lf); sh = np.array(m._D(p, 'chest') @ Vector(m.bones['upper.L'][0]))
    d = unit(A(*L) * U - (sh + A(.35, .1, -.9) * U)); d = unit(d - k * (d @ k))
    W = Matrix([list(d), list(k), list(np.cross(d, k))]).transposed() @ Matrix([list(fd), list(kd), list(np.cross(fd, kd))])
    m.place(p, 'arm.L', A(*L) * U, lp, W.to_quaternion())
    return p


def guard(deep=.22, turn=16, lean=5, at=(0, 0), wide=1.2, lead=1):
    """A broad stance: like fight(), but the feet stand well apart under the wide body."""
    p = m.fight(lead, deep, wide, turn, lean, at)
    n, k = ('.L', '.R') if lead > 0 else ('.R', '.L')
    an = m.P['ankle'][2]
    m.place(p, 'leg' + n, ((lead * .82 + at[0]) * U, (-(.42 + .5 * deep) * wide + at[1]) * U, an), (lead * .60, -1, .1), lead * 14)
    m.place(p, 'leg' + k, ((-lead * .92 + at[0]) * U, ((.40 + .5 * deep) * wide + at[1]) * U, an), (-lead * .90, -.80, .1), -lead * 42)
    return p


def shoulders(fn=None):
    """The last touch on every frame: shoulder guards turn a part of the way with the arms."""
    def run(a, f):
        for n in ('.L', '.R'):
            a.turn('pad' + n, a.d('chest').to_quaternion().slerp(a.d('upper' + n).to_quaternion(), .30))
        if fn:
            fn(a, f)
    return run


READY = pose(guard(.34, 14, 9), (1.15, -1.85, 4.75), (-1.95, -.85, 3.55), (-.42, -.50, .90), (.9, -.4, 0), (.38, -1, .12))
m.stance(READY)
R_ = np.array(m._D(READY, 'fore.L').to_3x3())                            # the sign stands upright when the coin is held in front
up_ = R_.T @ UP; up_ = unit(up_ - kd * (up_ @ kd))
for g in SIGN:
    a_ = math.atan2(np.cross(-fd, up_) @ kd, -fd @ up_)
    M_ = np.array(Matrix.Rotation(a_, 3, Vector(kd)))
    g.v = (g.v - CC) @ M_.T + CC

m._dress()


def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd_ = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd_.insert(p, i)
    kd_.balance()
    near = [kd_.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)


for g in m.parts:
    if g.w[0] == 'map' and sum(len(q) - 2 for q in g.f) > 700:
        lighten(g, .25 if g.mat == 'skin' else .45)

# ---------------------------------------------------------------- effects
HIT, ATT = 42, 78
BANG = A(-.10, -1.50, .95)                                               # where the mace stops
FAR = A(0, -3.6, 1.05)                                                   # where the coin strikes


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def zig(pts, w, c, mt):
    """A drawn bolt of lightning: a flat band with hard corners and thin ends."""
    P = np.asarray(pts, float)
    k = np.linspace(0, 1, len(P))
    fine = np.vstack([P[:-1] + (P[1:] - P[:-1]) * t for t in (0, .5)]).reshape(2, -1, 3).transpose(1, 0, 2).reshape(-1, 3)
    fine = np.vstack([fine, P[-1:]]); k = np.linspace(0, 1, len(fine))
    return sweep(fine, unit(A(0, -.6, .8)), w * np.maximum(1 - np.abs(2 * k - .7) ** 2, .08), w * .35, 0, 8).paint(c).use(mt)


fxb('fx_star', BANG); m.add(star(1.55, 6, .13, '#ffffff', YEL).aim(BANG, (0, -.70, .71), UP), 'fx_star')
fxb('fx_star2', FAR); m.add(star(.95, 4, .15, '#ffffff', AMB).aim(FAR, (0, -.6, .8), UP), 'fx_star2')
fxb('fx_ring', BANG); m.add(disc_ring(1.0, .22, 72, '#ffffff', C2, .95, 0).aim(BANG, (0, -.35, .94), UP), 'fx_ring')
fxb('fx_ring2', A(0, -1.5, .04)); m.add(disc_ring(1.15, .16, 72, YEL, AMB, .95, 0).move(0, -1.5, .04), 'fx_ring2')
rnd = np.random.default_rng(4)
ZIG = []
for i in range(6):                                                       # lightning that jumps out of the blow
    a_ = 2 * pi * i / 6 + .3
    d = unit(A(cos(a_), -.45, sin(a_) * .9 + .25)); s_ = unit(np.cross(d, (0, -.6, .8)))
    P = [BANG + d * (.18 + .20 * j) * (1 + .12 * (i % 2)) + s_ * (.11 if j % 2 else -.11) * (0 if j in (0, 6) else 1) for j in range(7)]
    n = fxb(f'fx_zig{i}', BANG, d)
    m.add(zig(P, .055, (YEL, C2)[i % 2], (GY, 'glow:#3fd6f6')[i % 2]), n); ZIG.append(n)
fxb('fx_swing', A(-.15, -.45, 1.35), A(1, 0, 0))                         # the trail of the red ball
for R_, w_, cols, al, dx in ((1.10, .42, ('#ffffff', '#ff6fa4', MAG), .9, 0), (1.22, .10, ('#ffffff', YEL, AMB), .9, .02)):
    g = crescent(R_, -14, 118, w_, cols, 44, al)
    v = g.v.copy(); g.v = np.stack([0 * v[:, 0] + dx, v[:, 0], v[:, 1]], 1)
    m.add(g.move(-.15, -.45, 1.35), 'fx_swing')
PAY = []
for i in range(12):                                                      # it pays out: small coins
    d = unit(A(cos(2.4 * i), -.35 + .6 * sin(2.4 * i), .45 + .8 * ((i * 5) % 6) / 6))
    n = fxb(f'fx_pay{i}', BANG)
    g = lathe([(0, -.012), (.085, -.012), (.095, -.018), (.105, 0), (.095, .018), (.085, .012), (0, .012)], 14, 1, 180).paint('#ffd257').use('metal')
    m.add(g.move(*BANG), n); PAY.append((n, d))
# the shutter: a drum over his head, seven rounded slats that unroll to the floor, one of them open for the eyes
SY, SW, TOPZ, SHh = -.86, .74, 1.90, .245
n = fxb('fx_drum', A(0, SY, TOPZ))
g = slab(loop([(-.16, -.13), (.16, -.13), (.16, .13), (-.16, .13)], .10, 6) / U, -SW * 1.08 / U, SW * 1.08 / U, .05 / U, .03 / U)
m.add(g.move(0, SY, TOPZ).grad(NAVY, SLATE, 'z').use('bone'), n)
for i in range(9):
    m.add(dome(.040, .030, 18).aim(A((i - 4) * .165, SY - .158, TOPZ), FRONT, UP).paint((YEL, C3, MAG)[i % 3]).use((GY, GC, GM)[i % 3]), n)
SLAT = []
for i in range(7):
    z = .125 + SHh * i
    n = fxb(f'fx_slat{i}', A(0, SY, z)); SLAT.append(n)
    if i == 6:                                                           # two rails with a slit between them
        for dz in (-.215, .085):
            m.add(sweep(np.array([(x, SY, z + dz) for x in np.linspace(-SW, SW, 9)]), FRONT, .038, .040, 0, 14, 0, True, .7).paint(C1).use('bone'), n)
        continue
    hw = .058 if i == 5 else .116                                        # the slat under the slit is only half as high
    z -= .058 if i == 5 else 0
    g = sweep(np.array([(x, SY, z) for x in np.linspace(-SW, SW, 7)]), FRONT, hw, .040, 0, 14, 0, True, .55)
    g.paint((C1, C2)[i % 2]); g.tint(C0, smoothstep(np.abs(g.u), .75, 1))
    m.add(g.use('bone'), n)
    if i in (2, 3):
        continue
    for j in range(7):
        m.add(dome(.034, .024, 16).aim(A((j - 3) * .20, SY - .040, z), FRONT, UP).paint((YEL, C3)[(i + j) % 2]).use((GY, GC)[(i + j) % 2]), n)
for q in (1, -1):                                                        # its rails at the sides
    n = fxb(f'fx_post{q}', A(q * SW * 1.02, SY, TOPZ), -UP, 1.0)
    m.add(rod(np.array([(q * SW * 1.04, SY, TOPZ - .05), (q * SW * 1.04, SY, .03)]), .045, 12, 1).paint(WHITE).use('bone'), n)
fxb('fx_sign', A(0, SY - .08, .125 + SHh * 2.5))
m.add(extrude(loop(bolt, .03, 3) * .78, .05, .012, 1, 180).move(0, SY - .07, .125 + SHh * 2.5).paint(YEL).use(GY), 'fx_sign')
fxb('fx_wave', A(0, SY - .12, 1.0), FRONT); m.add(disc_ring(1.05, .22, 72, '#ffffff', C2, .95, 0).aim(A(0, SY - .12, 1.0), FRONT, UP), 'fx_wave')

# ---------------------------------------------------------------- moves
KQ = np.array([kd, fd, np.cross(kd, fd)]).T


def face(nr, up):
    """True rotation of the coin with its face towards nr and its upper edge towards up."""
    nr = unit(nr); up = unit(np.asarray(up, float) - nr * (np.asarray(up, float) @ nr))
    return (Matrix(np.array([nr, up, np.cross(nr, up)]).T.tolist()) @ Matrix(KQ.tolist()).transposed()).to_quaternion()


def fly(a, f, keys, spin):
    """The coin leaves the arm between the first and the last key: {frame: (point, face)}; it eases out of the hand and back into it."""
    t = sorted(keys)
    if not t[0] < f < t[-1]:
        return
    home, Wh = a.at('coin', CC), a.d('coin').to_quaternion()
    p = Vector([float(np.interp(f, t, [keys[k][0][j] if keys[k] else home[j] for k in t])) for j in range(3)])
    nr = unit(np.array([float(np.interp(f, t, [(keys[k][1] if keys[k] else np.array(Wh @ Vector(kd)))[j] for k in t])) for j in range(3)]))
    W = Quaternion(Vector(nr), spin(f)) @ face(nr, (0, .3, 1))
    e = min(1, (f - t[0]) / 2.5) if keys[t[0]] is None else 1
    e = min(e, (t[-1] - f) / 4) if keys[t[-1]] is None else e
    a.put('coin', p, Wh.slerp(W, float(smoothstep(e))))


BREATH = pose(guard(.31, 15, 7), (1.15, -1.86, 4.83), (-1.97, -.86, 3.62), (-.42, -.48, .92), (.9, -.4, 0), (.38, -1, .12))
m.play('idle', 96, {0: READY, 48: BREATH}, m.blink({}, 30, 76), shoulders(), loop=True, step=3)

COIL = pose(guard(.55, 48, 10, (0, .30)), (-.35, -1.55, 4.55), (-2.05, -.10, 3.55), (-.45, .10, .95), (.9, -.4, 0), (-.55, -.8, .25), (.5, -.4, -.8))
CAST = pose(guard(.48, -26, 16, (0, -.55), 1.35), (1.55, -3.25, 5.00), (-2.05, .35, 4.10), (-.35, .55, .85), (.8, .4, 0), (.10, -.45, 1), (1, .2, -.4))
LIFT = pose(guard(.18, -44, -8, (0, -.85), 1.2, -1), (1.45, -2.30, 4.75), (-1.15, .15, 7.60), (.05, .85, .60), (1, 0, 0), (.3, -.8, .5), (.9, .3, -.5), (-.9, .2, .5))
SLAM = pose(guard(.80, 34, 24, (0, -2.10), 1.45, -1), (1.95, -2.10, 3.95), (-.30, -4.45, 4.75), (-.03, -.96, -.28), (1, 0, 0), (.75, -.6, .3), (.9, .5, -.2), (-.9, .2, .2))
SINK = pose(guard(.88, 36, 26, (0, -2.12), 1.45, -1), (2.00, -2.05, 3.85), (-.32, -4.42, 4.55), (-.03, -.94, -.34), (1, 0, 0), (.75, -.6, .3), (.9, .5, -.2), (-.9, .2, .2))
TAKE = pose(guard(.42, 10, 6, (0, -1.0), 1.2, -1), (1.25, -2.10, 6.30), (-1.75, -1.80, 3.60), (-.40, -.55, .80), (.9, -.4, 0), (.30, -.9, .35), (1, .3, -.3))
K = m.blink({}, 66)
for e in ('eye.L', 'eye.R'):
    for f, v in ((HIT - 8, 1), (HIT - 2, 1.35), (HIT + 8, 1.2), (HIT + 16, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
TH, AR, CA = 16, 24, 60                                                  # thrown, strikes, caught
show(K, 'fx_star2', (AR - 1, .2), (AR + 1, 1.2), (AR + 6, 0))
show(K, 'fx_swing', (HIT - 5, (1, .6, .6), (0, .05, .25), (-70, 0, 0)), (HIT - 2, (1, 1, 1), (0, 0, .05), (-22, 0, 0)), (HIT, (1, 1.03, 1.03), (0, 0, 0), (0, 0, 0)), (HIT + 4, (1, 1.06, 1.06), (0, -.05, -.05), (8, 0, 0)), (HIT + 8, (.1, 1.05, 1.05), (0, -.05, -.1), (12, 0, 0)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.3), (HIT + 5, .85), (HIT + 10, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 5, 1.25), (HIT + 9, 1.6), (HIT + 12, 0))
show(K, 'fx_ring2', (HIT + 1, .2), (HIT + 7, 1.2), (HIT + 12, 1.55), (HIT + 15, 0))
for i, n in enumerate(ZIG):
    j = i % 2 * 3
    show(K, n, (HIT + j, (.6, .2, .6)), (HIT + 2 + j, 1.15), (HIT + 4 + j, (.7, 1.25, .7)), (HIT + 6 + j, (1.1, 1.3, 1.1)), (HIT + 9 + j, (.05, 1.35, .05)))
for i, (n, d) in enumerate(PAY):
    s_ = 1.0 + .35 * (i % 3)
    show(K, n, (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.2, tuple(d * .85 * s_), (160, 40 * i, 90)), (HIT + 16, 1.1, tuple(d * 1.2 * s_ - A(0, 0, .35)), (330, 40 * i, 170)), (HIT + 23, 0, tuple(d * 1.35 * s_ - A(0, 0, .95)), (480, 40 * i, 230)))
PATH = {TH: None, TH + 2: (A(.25, -1.35, 1.25), A(.1, -.35, 1)), AR: (FAR, A(0, -.35, 1)), 33: (A(.15, -2.3, 2.75), A(0, -.6, .8)), 46: (A(.35, -1.05, 2.60), A(.1, -.7, .7)), CA: None}
m.play('attack', ATT, {10: COIL, 13: COIL, TH + 1: CAST, 21: CAST, 32: LIFT, 36: LIFT, HIT: SLAM, HIT + 8: SINK, CA - 1: TAKE, CA + 3: TAKE}, K, shoulders(lambda a, f: fly(a, f, PATH, lambda x: x * .9)), step=1, hit=HIT)

DEF, GA, GB = 66, 16, 48
BRACE = pose(guard(.66, 8, 14, (0, .30), 1.35), (.30, -1.75, 4.30), (-1.95, -.35, 3.35), (-.40, -.35, .95), (.9, -.4, 0), (.05, -1, .10), (.9, .2, -.6))
SHOCK = pose(guard(.76, 8, 10, (0, .62), 1.35), (.32, -1.38, 4.15), (-1.97, .02, 3.20), (-.42, -.30, .95), (.9, -.4, 0), (.05, -1, .12), (.9, .2, -.6))
K = m.blink({}, 58)
for e in ('eye.L', 'eye.R'):
    for f, v in ((GA - 4, 1), (GA, .62), (30, .62), (33, 1.3), (39, .7), (GB, .7), (GB + 6, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
show(K, 'fx_drum', (4, (.05, 1, 1), (0, 0, .15)), (8, (1, 1, 1), (0, 0, 0)), (30, 1.0, (0, 0, 0)), (32, 1.0, (0, .05, .02)), (36, 1.0, (0, 0, 0)), (GB + 8, 1.0, (0, 0, 0)), (GB + 12, (.05, 1, 1), (0, 0, .15)))
for q in (1, -1):
    show(K, f'fx_post{q}', (7, (1, .03, 1)), (12, (1, 1, 1)), (GB + 6, (1, 1, 1)), (GB + 10, (1, .03, 1)))
for i, n in enumerate(SLAT):                                             # the lowest leaves the drum first, all arrive together
    t0, up = 8 + (GA - 8) * i / 7.5, TOPZ - (.125 + SHh * i)
    j = .06 * sin(pi * (i + .5) / 7)
    show(K, n, (round(t0), 1, (0, 0, up)), (GA, 1, (0, 0, -.015)), (GA + 2, 1, (0, 0, 0)), (30, 1, (0, 0, 0)), (32, 1, (0, j, 0)), (35, 1, (0, -j * .3, 0)), (38, 1, (0, 0, 0)), (GB, 1, (0, 0, 0)), (GB + 8 - i, 1, (0, 0, up)))
show(K, 'fx_sign', (GA, .2), (GA + 4, 1.12), (GA + 7, 1.0), (30, 1.0), (32, 1.4), (37, 1.0), (GB - 2, 1.0), (GB + 1, 0))
show(K, 'fx_wave', (GA - 1, .3), (GA + 3, .9), (GA + 7, 0), (30, 0), (31, .3), (35, 1.15), (39, 1.35), (42, 0))
m.play('defend', DEF, {12: BRACE, 29: BRACE, 32: SHOCK, 38: BRACE, GB: BRACE}, K, shoulders(), step=1, guard=(GA, GB))

# the entrance: the machine kneels dark; the coin hangs turning over it, falls into its hand, the screen lights up, the mace rings on the coin
SUM = 60


def kneel(up=0.0, bow=1.0):
    p = m.stand(1, -6, 1, 0, .4)
    p['hips'] = dict(rot=(8 * bow, 0, -8), loc=(0, .10 * U, -(1.55 - up) * U)); p['spine'] = (12 * bow, 0, 2); p['chest'] = (10 * bow, 0, 4)
    p['neck'] = (6 * bow, 0, 0); p['head'] = (8 * bow, 0, 2)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.85 * U, -1.35 * U, an), (.45, -1, .3), 10)
    m.place(p, 'leg.R', (-.85 * U, 1.75 * U, an + .55 * U), (-.35, -1, -.8), quat((52, 0, -8)))
    return p


DARK = pose(kneel(), (1.15, -1.70, 3.10), (-1.55, -1.95, 2.60), (-.10, -.55, -.80), (.8, -.6, 0), (.35, -.55, .75), (1, .3, -.3))
OPEN = pose(kneel(.25, .55), (1.25, -1.85, 4.60), (-1.65, -1.75, 2.75), (-.15, -.60, -.75), (.8, -.6, 0), (.15, -.45, .88), (1, .3, -.4))
STAND = pose(guard(.16, 6, -6), (1.15, -1.95, 5.30), (-1.55, -.60, 6.10), (-.35, .30, .90), (1, 0, 0), (.25, -1, .15), (1, .2, -.5), (-1, .2, -.3))
RING_ = pose(guard(.42, 18, 10), (.75, -2.10, 4.95), (-1.05, -2.35, 4.30), (.10, -.62, .78), (1, .3, 0), (-.10, -1, .15), (1, .1, -.5), (-1, .3, -.3))
K = {}
for e in ('eye.L', 'eye.R'):
    for f, v in ((0, .03), (30, .03), (31, 1.0), (32, .1), (35, 1.45), (42, 1), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, 1, v))
cl = A(-.02, -.62, 1.02)
show(K, 'fx_star', (45, .15, tuple(cl - BANG)), (47, .85, tuple(cl - BANG)), (52, 0, tuple(cl - BANG)))
show(K, 'fx_ring', (45, .1, tuple(cl - BANG), (0, 0, 0)), (51, .95, tuple(cl - BANG)), (55, 1.2, tuple(cl - BANG)), (57, 0, tuple(cl - BANG)))
show(K, 'fx_ring2', (28, .2, (0, 1.5, 0)), (34, .75, (0, 1.5, 0)), (40, 1.05, (0, 1.5, 0)), (43, 0, (0, 1.5, 0)))
for i, n in enumerate(ZIG):
    a_ = 2 * pi * i / 6
    o_ = tuple(A(.10, -.10, 1.25) - BANG)
    show(K, n, (31 + i % 3, (.5, .2, .5), o_), (33 + i % 3, .95, o_), (36 + i % 3, (.05, 1.1, .05), o_))
DROP = {-1: (A(0, -.15, 2.25), A(.75, -.66, 0)), 10: (A(0, -.15, 2.40), A(.1, -1, .1)), 21: (A(.05, -.25, 2.42), A(-.2, -1, .3)), 29: None}
m.play('summon', SUM, {0: DARK, 20: DARK, 28: OPEN, 31: OPEN, 39: STAND, 41: STAND, 45: RING_, 49: RING_, SUM: READY}, K, shoulders(lambda a, f: fly(a, f, DROP, lambda x: 0.0)), step=1)

if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45])
    sys.exit()
CARD = dict(clip='idle', frame=0, yaw=14, pitch=-6, zoom=1.16, shift=(0, .005))
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .38, soft=1)
