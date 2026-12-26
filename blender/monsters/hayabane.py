"""Hayabane, Falcon Courier: a falcon knight of the night. Layered indigo lacquer, a closed falcon helmet with a hooked beak and gold eyes, and on his
arms two wings of steel feathers in three rows, each feather on its own bone, so that they open like a fan and shut like a shield. A long split
scarf, a skirt of feathers that grows into a tail, boots with talons.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
from mathutils.bvhtree import BVHTree

m = Human('hayabane', 'Hayabane, Falcon Courier', H=1.76, build=dict(BUILD['m'], wide=1.0, heads=7.7, legs=1.08), deck='Shadow', role='small', attribute='WIND', type='Warrior', level=4,
          atk=1900, defense=900, accent='#a8f0e6', range='melee', reach=3.3,
          lore='No gate was ever opened to him, and no letter he carried ever came too late. Those who hear the wings have already received the message.')
m.budget = 120000
THIN = .60
U = m.U
N0, N1, N2, N3 = '#1c1b47', '#34328a', '#5d5fc4', '#aab0f2'               # indigo lacquer, dark to light
T0, T1, T2 = '#4a5296', '#a3aee2', '#f1f4ff'                              # steel
V0, V1, V2 = '#8f1420', '#dc3a30', '#ff8a6a'                              # vermilion
A0, A1, A2, A3 = '#94651a', '#dfaa34', '#f8cf5c', '#fff0b8'               # gold
SUIT = '#2c2b5e'
EDGE = '#c3caf6'
W0_, W1_, W2_ = '#ffffff', '#c9fff4', '#58cfc0'                           # his wind
gs = lambda q, s: np.exp(-(q / s) ** 2)
lac = lambda t: ramp([(0, N0), (.45, N1), (1, N2)], np.clip(t, 0, 1))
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


m.hands(left=42, right=42)
m.suit(SUIT, lines=False)

# ---------------------------------------------------------------- the helmet: a falcon's head
HC = m.HC + A(0, .03, .02) * U
ty = np.array([.50, .43, .28, .08, -.12, -.29, -.42, -.52])
tab = lambda v: (lambda y: pchip(-ty, np.array(v), -y))
fw_, ft_, fb_ = tab([.03, .25, .41, .465, .455, .385, .275, .175]), tab([.10, .34, .50, .55, .515, .400, .250, .120]), tab([.02, -.26, -.47, -.55, -.54, -.47, -.37, -.25])
yy = np.concatenate([np.linspace(.50, .40, 5), np.linspace(.36, -.52, 23)])
rows = []
for y in yy:
    a = np.linspace(0, 2 * pi, 48, endpoint=False)
    zc, zh = (ft_(y) + fb_(y)) / 2, (ft_(y) - fb_(y)) / 2
    sx, sz = np.sign(sin(a)) * np.abs(sin(a)) ** .88, np.sign(cos(a)) * np.abs(cos(a)) ** .92
    x = fw_(y) * sx * (1 - .10 * np.clip(-cos(a), 0, 1))
    sock = .055 * gs(np.arctan2(sx, sz) % pi - 1.36, .30) * 0
    rows.append(HC + np.stack([x, np.full(48, y), zc + zh * sz], 1) * U)
g = _stitch(rows, True, 180)
HT = BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)


def hs(x, y, z, o=0.0):
    """Point and normal of the head where a ray from outside towards (0, y, z*.3) meets it; x, y, z in heads."""
    p = HC + A(x, y, z) * U * 2.2 - A(0, y, z * .3) * U * 1.2
    d = unit(HC + A(0, y, z * .3) * U - p)
    h, n, _, _ = HT.ray_cast(Vector(p), Vector(d))
    n = np.array(n); n = n if n @ d < 0 else -n
    return np.array(h) + n * o * U, n


q = (g.v - HC) / U
nz = q[:, 2]
g.col[:, :3] = lac(.30 + .75 * nz)
face = smoothstep(q[:, 1], .16, .02) * smoothstep(nz, .10, .02)
g.tint('#c3c9ee', face * smoothstep(nz, -.62, -.40)); g.tint(T0, .75 * face * smoothstep(q[:, 1], -.12, .14))      # steel cheeks and throat
stripe = gs(q[:, 1] + .17 - .10 * (nz + .1), .085 + .05 * smoothstep(nz, -.05, -.35)) * smoothstep(nz, .12, .0) * smoothstep(nz, -.50, -.40)
g.tint(N0, np.clip(stripe * 1.7, 0, 1))                                    # the dark tear below the eye, the falcon's mark
m.add(g.use('bone'), 'head')
yl = np.linspace(.40, -.44, 24)                                            # a gold line runs where dark meets pale
for s in (1, -1):
    X = [hs(s * .5, y, .11 - .02 * sin(4 * y)) for y in np.linspace(.13, .03, 4)] if False else []
    tk = [(s * .45, .12, .30), (s * .5, .15, .10), (s * .5, .16, -.12), (s * .45, .14, -.36), (s * .30, .06, -.52)]
    X = [hs(*p, .004) for p in spline(np.array(tk), 6)]
    strip(np.array([a[0] for a in X]), np.array([a[1] for a in X]), .020 * U, A2, .7, bone='head')
for s in (1, -1):
    for i in range(3):
        X = [hs(*p, .003) for p in spline(np.array([(s * .26, -.40, -.16 - .09 * i), (s * .40, -.26, -.17 - .09 * i), (s * .48, -.08, -.10 - .10 * i), (s * .5, .08, -.02 - .10 * i)]), 6)]
        strip(np.array([a[0] for a in X]), np.array([a[1] for a in X]), .012 * U, N1, .6, bone='head')
# beak: dark steel with a gold cere, a true hook
bp = HC + np.array([(0, -.36, .045), (0, -.49, .035), (0, -.61, .000), (0, -.705, -.075), (0, -.750, -.180), (0, -.728, -.285)]) * U
g = tube(bp, np.array([(.180, .155), (.155, .138), (.115, .112), (.074, .080), (.038, .046), (.009, .012)]) * U, 22, 6, sharp=180)
g.col[:, :3] = ramp([(0, A1), (.33, A2), (.38, '#8a92cc'), (.70, '#3a3a74'), (1, '#1b1a3c')], np.clip((HC[1] - .36 * U - g.v[:, 1]) / (.455 * U), 0, 1))
m.add(g.use('metal'), 'head')
g = tube(HC + np.array([(0, -.34, -.150), (0, -.47, -.160), (0, -.58, -.185), (0, -.645, -.215)]) * U, np.array([(.150, .10), (.120, .080), (.075, .050), (.018, .014)]) * U, 18, 5, sharp=180)
m.add(g.grad('#6a72b4', '#23224a', '-y' if False else (0, -1, 0)).use('metal'), 'head')
strip(np.array([HC + A(s_ * (.145 - .10 * k), -.42 - .22 * k, -.092 - .040 * k) * U for s_, k in ((1, 0), (1, .25), (1, .5), (1, .75), (1, .95))]), np.tile(A(1, -.2, 0), (5, 1)), .010 * U, A2, .5, bone='head')
strip(np.array([HC + A(-(.145 - .10 * k), -.42 - .22 * k, -.092 - .040 * k) * U for k in (0, .25, .5, .75, .95)]), np.tile(A(-1, -.2, 0), (5, 1)), .010 * U, A2, .5, bone='head')
for s, nm in ((1, '.L'), (-1, '.R')):
    m.add(ball((.020 * U, .032 * U, .017 * U), 12, 8).move(*(HC + A(s * .125, -.500, .070) * U)).paint('#2a1a10').use('bone'), 'head')      # nostril
    ec = hs(s * .40, -.290, .060)
    m.bone('eye' + nm, ec[0], ec[0] + A(0, 0, .12 * U), 'head')
    en = unit(ec[1] * .6 + A(s * .55, -.75, 0) * .6); eu = unit(UP - en * en[2]); ex = np.cross(eu, en) * s       # ex: towards the temple
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    for k, cc, l, mt in ((1.22, '#0f0e26', .012, 'bone'), (.92, '#ffbf2e', .036, 'glow:#ffc23a'), (.40, '#fff6cf', .050, 'glow:#fff0b0')):
        px, pz = cos(t) * .112 * k, np.where(sin(t) > 0, .28, .72) * sin(t) * .082 * k + .42 * cos(t) * .112 * k
        P = []
        for a, b in zip(px, pz):
            o = ec[0] + ex * a * U + eu * b * U + en * .6 * U
            h, n_, _, _ = HT.ray_cast(Vector(o), Vector(-en)); P.append(np.array(h) if h is not None else ec[0] + ex * a * U + eu * b * U)
        P = np.array(P) + en * l * U
        P = np.vstack([P, P.mean(0) + en * .018 * U])
        m.add(Geo(P, [(i, (i + 1) % 28, 28)[::s] for i in range(28)], sharp=180).paint(cc).use(mt), 'eye' + nm)
    # the brow: a long lacquer blade that runs from the beak over the eye and leaves the head as a plume
    ky = [(s * .09, -.50, .085), (s * .23, -.42, .100), (s * .37, -.26, .165), (s * .45, -.02, .270)]
    X = [hs(*p, .030) for p in ky]
    P = np.array([a[0] for a in X] + [HC + A(s * .50, .26, .42) * U, HC + A(s * .54, .56, .56) * U, HC + A(s * .55, .84, .64) * U])
    N = np.array([unit(a[1] + UP * .5) for a in X] + [unit(A(s * .8, 0, .7))] * 3)
    P, N = spline(P, 6), spline(N, 6)
    k = np.linspace(0, 1, len(P))
    g = sweep(P, N, np.interp(k, (0, .12, .45, .8, 1), (.030, .074, .110, .076, .010)) * U, np.interp(k, (0, .15, .6, 1), (.026, .062, .040, .008)) * U, -.10, 16, .02 * U)
    m.add(tone(g, [(0, N1), (.5, N2), (1, T1)], None, A2, .16).use('bone'), 'head')
    for i, (y0, z0, L, dz) in enumerate(((.10, .10, .62, .20), (.12, -.10, .56, .02), (.10, -.28, .48, -.16))):      # feathers behind the cheek
        o = hs(s * .5, y0, z0, -.01)
        d = unit(A(s * .38, 1, dz))
        g = petal(o[0], d, unit(o[1] + A(s * .5, 0, .2)), L * U, .25 * U, -6, bud(9, .75, .6, .45), .030 * U, -.22, 12, 14, .012 * U)
        m.add(tone(g, [(0, N0), (.5, N1), (1, N2)], N0, EDGE, .12, T1, .06).use('bone'), 'head')
for i, (x, z, L, W, up) in enumerate(((0, .52, 1.02, .30, .42), (.17, .47, .90, .26, .34), (-.17, .47, .90, .26, .34), (.31, .36, .74, .24, .26), (-.31, .36, .74, .24, .26))):      # crest
    o = hs(x + 1e-3, .10, z + .1, .0)
    g = petal(o[0], unit(A(x * .7, 1, up)), unit(A(x * 1.4, -.2, 1)), L * U, W * U, 14, bud(10, .8, .5, .40), .036 * U, -.24, 12, 22, .016 * U)
    m.add(tone(g, [(0, N0), (.45, N1), (.8, N2), (1, T1)], N0, EDGE, .12, V1 if i == 0 else T1, .07).use('bone'), 'head')
for j, (z, n, hw_, L, W) in enumerate(((-.40, 5, .30, .46, .26), (-.17, 6, .38, .46, .25), (.07, 5, .33, .44, .25), (.28, 4, .24, .42, .24))):      # small feathers lie down the back of the head
    for i in range(n):
        x = (i - (n - 1) / 2) / ((n - 1) / 2) * hw_
        h, n_, _, _ = HT.ray_cast(Vector(HC + A(x, 2, z) * U), Vector((0, -1, 0)))
        if h is None:
            continue
        n_ = np.array(n_); n_ = n_ if n_[1] > 0 else -n_
        d = unit(A(x * .5, .34, -1) - n_ * (A(x * .5, .34, -1) @ n_) * .75)
        g = petal(np.array(h) + n_ * (.006 + .010 * j) * U, d, n_, L * U, W * U, -4, bud(6, .55, .5, .55), .024 * U, -.16, 8, 8)
        m.add(tone(g, [(0, N0), (.5, N1), (1, N2)] if j % 2 else [(0, N1), (.6, T0), (1, T1)], None, EDGE, .13, T1, .06).use('bone'), 'head')
X = [hs(.001, y, z, .010) for y, z in ((-.46, .30), (-.36, .45), (-.22, .55), (-.06, .60), (.08, .60))]      # a gold ridge over the brow
strip(np.array([a[0] for a in X]), np.array([a[1] for a in X]), .036 * U, A2, .6, bone='head')

# ---------------------------------------------------------------- armour: lacquer in long smooth bands
muscle = lambda c: np.where(c.y < 1, .036 * gs(c.ax - 7, 6) * gs(c.z - 121, 5), 0)
m.shell(lambda c: lo(135 - c.z - .10 * np.maximum(c.ax - 8, 0) ** 1.3, c.z - 111 + .14 * np.maximum(9 - c.ax, 0) ** 1.2 * (c.y < 0), c.trunk + 1.2), .058, lambda c: lac(.20 + .70 * (c.z - 108) / 26 + 3 * muscle(c)), EDGE, mat='bone', lift=muscle, relax=14, trim_r=.014)
for i, (z1, z0) in enumerate(((113.6, 107.4), (108.6, 102.6), (103.8, 97.6))):
    m.shell(lambda c, z0=z0, z1=z1: lo(z1 - c.z - .12 * np.maximum(9 - c.ax, 0) ** 1.1 * (c.y < 0), c.z - z0 + .12 * np.maximum(9 - c.ax, 0) ** 1.1 * (c.y < 0), c.trunk + 1), .046 - .006 * i, lambda c, z0=z0: lac(.15 + .6 * (c.z - z0) / 6), EDGE, mat='bone', relax=6, trim_r=.010, hides=False)
    for x in (2.6, 7.6):                                                   # vermilion lacing in pairs
        for back in (False, True):
            for s in (1, -1):
                X = [m.spot(s * (x + .0), z, back) for z in np.linspace(z0 + 1.0, z0 + 4.6, 4)]
                X = [a for a in X if a is not None]
                if len(X) == 4:
                    m.fit(strip(np.array([a[0] + a[1] * (.052 - .006 * i) * U for a in X]) - UP * .0, np.array([a[1] for a in X]), .024 * U, V1, .7, 'cloth'))
# on the breast a falcon with open wings, inlaid in steel and gold
p, nn, w = m.spot(0, 121.4)
put = lambda g: m._put(g, np.tile(w, (len(g.v), 1)))
for s in (1, -1):
    for i in range(5):
        a = math.radians(62 + 19 * i)
        X = m.spot(s * 1.0, 121.6 - .3 * i)
        d = A(s * sin(a), 0, cos(a)); q_ = X[0] + X[1] * (.080 + .028 * (4 - i) / 4) * U
        L = (.62, .60, .53, .43, .32)[i]
        e = m.spot(s * (1.0 + L * 15 * sin(a)), 121.6 + L * 15 * cos(a) * .9)
        d = unit(e[0] + e[1] * .085 * U - q_) if e is not None else d
        g = petal(q_, d, nn + A(s * .4, 0, 0), L * U, .125 * U, 4, bud(8, .7, .5, .5), .016 * U, 0, 10)
        put(tone(g, [(0, T0), (1, T2)], None, A2, .16).use('metal'))
put(lathe([(0, .045 * U), (.07 * U, .040 * U), (.115 * U, .012 * U), (.12 * U, -.03 * U)], 24, 3, 180).aim(p + nn * .110 * U, nn, UP).paint(A2).use('metal'))
m.jewel((p + nn * .125 * U, nn, w), .060, '#ff4a34', A3)
bkp = m.spot(0.01, 122.5, True)                                            # and on the back the mark of the courier: a ring and three feathers
pb = lambda g: m._put(g, np.tile(bkp[2], (len(g.v), 1)))
bn = unit(bkp[1]); bu = unit(UP - bn * bn[2]); bx = np.cross(bu, bn)
pb(ring(.30 * U, .026 * U, 40, 8, sharp=180).aim(bkp[0] + bn * .085 * U, bn, UP).paint(A2).use('metal'))
for i in range(3):
    a = math.radians(-32 + 32 * i); d = -bu * cos(a) + bx * sin(a)
    pb(tone(petal(bkp[0] + bn * .095 * U + bu * .20 * U, d, bn, .56 * U, .17 * U, 2, bud(9, .7, .55, .5), .022 * U, -.1, 12), [(0, T0), (1, T2)], None, A2, .14, V1, .07).use('metal'))

# ---------------------------------------------------------------- shoulders: three curved plates each, laced in vermilion
for s, nm in ((1, '.L'), (-1, '.R')):
    c = m.P['shoulder'] * [s, 1, 1]
    PB = m.bone('pauld' + nm, c - X_ * s * .10 * U, c + X_ * s * .5 * U, 'chest')
    n0 = len(m.parts); m.pauldron(s, .60, (N0, N2), 3, A2, None, 'bone', .84)
    for g in m.parts[n0:]:
        g.w = ('rigid', [PB], 0)
    for i in range(3):                                                     # laces run down over the plates
        b = R_ = .60 * (1 - .13 * i); e = unit(A(s * (.62 + .30 * i), 0, .80 - .42 * i)); o = c + A(s * (.02 + .10 * i), 0, -.10 - .13 * i) * U
        f0 = unit(FRONT - e * (FRONT @ e)); x0 = np.cross(f0, e)
        for a in (-.62, -.22, .22, .62):
            d = x0 * s * cos(a) + f0 * sin(a) if (x0 * s)[0] * s > 0 else -x0 * s * cos(a) + f0 * sin(a)
            P = np.array([o + (e * cos(v) * .84 + d * sin(v)) * (R_ + .012) * U for v in np.linspace(.80, 1.12, 5)])
            strip(P, np.array([unit(x - o) for x in P]), .024 * U, V1, .7, 'cloth', PB)
    m.jewel((c + A(s * .22, 0, .30) * U, unit(A(s * .6, 0, .8)), None), .055, '#ff4a34', A3, bone=PB)
    for j, (L, W) in enumerate(((.78, .34), (.86, .38), (.78, .34))):       # three feathers fall from under them
        a = (j - 1) * .75; d = unit(A(s * .30, .35 * (j - 1) , -1)); n_ = unit(A(s * cos(a), sin(a), .2))
        m.add(tone(petal(c + (n_ * .40 + A(s * .05, 0, -.22)) * U, d, n_, L * U, W * U, 4, bud(9, .7, .55, .5), .028 * U, -.18, 12, 6, .012 * U), [(0, N0), (.6, N1), (1, N2)], None, EDGE, .12, T1, .06).use('bone'), PB)

# ---------------------------------------------------------------- arms: lacquer bracers, talon gloves
m.shell(lambda c: lo((c.up - .30) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: lac(.65 - .4 * c.up), None, mat='bone', relax=10)
m.shell(lambda c: lo((c.fo - .06) * 24, (1.02 - c.fo) * 24, c.arm), .044, lambda c: lac(.85 - .6 * c.fo), A2, mat='bone', lift=lambda c: .030 * smoothstep(c.fo, .45, .10), trim_r=.014, relax=8)
for f0 in (.34, .56, .78):
    m.seam(lambda c, f0=f0: (c.fo - f0) * 24, lambda c: c.arm, .066, EDGE, .008)

# ---------------------------------------------------------------- the wings: ten feather bones on each arm, three rows of steel and lacquer
FAN = []
NF = 11
OPEN = np.linspace(80, 4, NF); SHUT = np.linspace(-52, -26, NF)            # where a feather points: 0 = square to the arm, + towards the hand
LEN = np.interp(np.arange(NF), (0, 1.5, 4, 7, 10), (3.75, 4.0, 3.5, 2.75, 2.1))
fshape = (np.array([0, .10, .28, .50, .70, .84, .93, .98, 1.0]), np.array([.34, .62, .90, 1.0, .94, .74, .47, .22, .05]))
for s, nm in ((1, '.L'), (-1, '.R')):
    S_, E_, W_ = (m.P[k] * [s, 1, 1] for k in ('shoulder', 'elbow', 'wrist'))
    side_ = E_ - (S_ + W_) / 2
    for i in range(NF):
        up_ = i >= 8
        a0, a1 = (S_, E_) if up_ else (E_, W_)
        t = (.86 - .30 * (i - 8)) if up_ else 1.10 - .135 * i
        d = unit(a1 - a0); tr = unit(side_ - d * (side_ @ d)); n_ = np.cross(tr, d)            # turning tr towards d is a turn about n_
        o = a0 + (a1 - a0) * t + tr * .16 * U
        b = m.bone(f'wf{i}' + nm, o, o + tr * .5 * U, ('upper' if up_ else 'fore') + nm)
        FAN.append((b, i, Vector(n_), s))
        z_ = (i - NF / 2) * .010 * U
        L, W = LEN[i] * U, np.interp(i, (0, 3, 10), (.46, .56, .58)) * U
        g = petal(o + n_ * z_, tr, n_, L, W, 5 * s, fshape, .030 * U, .10 * s, 10, 0, 0)
        g.col[:, :3] = ramp([(0, N0), (.30, N1), (.62, T0), (.86, T1), (1, T2)], g.t)
        g.tint(T2, smoothstep(np.abs(g.u), .70, .92) * smoothstep(g.t, .15, .5))              # ground edges
        g.tint(N1, .55 * (np.abs(((g.t * 6.5) % 1) - .5) < .16) * smoothstep(g.t, .30, .42) * smoothstep(g.t, .97, .9) * (np.abs(g.u) < .72))      # bars, as on a falcon's wing
        m.add(g.use('metal').surface('feather', .8, .6), b)
        strip(np.array([o + n_ * (z_ + sg_ * .020 * U) + tr * L * q_ for q_ in np.linspace(.02, .90, 8)]) if False else np.array([o + tr * L * q_ + n_ * (z_ + .022 * U) for q_ in np.linspace(.02, .9, 8)]), np.tile(n_, (8, 1)), .020 * U, T2, .7, bone=b)
        for f_ in (1, -1):                                                 # coverts on both sides: lacquer with a pale rim, then small ones with gold
            for r_, (l_, w_, h_, cc, ed) in enumerate(((.50, 1.02, .040, [(0, N0), (.6, N1), (1, N2)], T1), (.27, .96, .066, [(0, N1), (.7, N2), (1, N3)], A2))):
                if f_ < 0 and r_ and i % 1:
                    continue
                g = petal(o + n_ * (z_ + f_ * h_ * U) - tr * .05 * U, tr, n_ * f_, L * l_ * (1 if i < 8 else 1.15), W * w_, 3, bud(7, .22, .62, .70), .024 * U, -.12, 8, 0, .010 * U)
                m.add(tone(g, cc, None, ed, .10, T1 if r_ == 0 else None, .055).use('bone'), b)
    # the leading edge: one smooth plate from elbow to knuckles
    d = unit(W_ - E_); tr = unit(side_ - d * (side_ @ d))
    P = np.array([E_ - d * .10 * U - tr * .02 * U, E_ + d * .25 * U - tr * .06 * U, (E_ + W_) / 2 - tr * .10 * U, W_ - tr * .08 * U, W_ + d * .30 * U + tr * .02 * U]) + np.cross(tr, d) * s * -.0
    for f_ in (1,):
        g = sweep(spline(P - tr * .16 * U, 5), -tr, np.interp(np.linspace(0, 1, 21), (0, .2, .7, 1), (.05, .17, .15, .04)) * U, np.interp(np.linspace(0, 1, 21), (0, .3, 1), (.03, .06, .02)) * U, -.35, 18, .03 * U)
        m.add(tone(g, [(0, N1), (1, N2)], None, A2, .14).use('bone'), 'fore' + nm)
    for j in range(4):                                                     # talons over the fingers
        k_ = m.grip[s][0] + d * (.10) * U + m.grip[s][1] * (.105 - .07 * j) * U * 1.0 - m.grip[s][2] * .10 * U
        P = np.array([k_, k_ + d * .16 * U - m.grip[s][2] * .02 * U, k_ + d * .30 * U + m.grip[s][2] * .05 * U])
        m.add(tube(P, np.array([.040, .032, .006]) * U, 10, 5, sharp=180).grad(T0, T2, tuple(d)).use('metal'), 'hand' + nm)

# ---------------------------------------------------------------- legs: lacquer in three bands, boots with talons
m.shell(lambda c: lo((c.th - .34) * 40, (.90 - c.th) * 40, c.leg + 4), .034, lambda c: lac(.30 + .45 * c.th), EDGE, mat='bone', relax=8, trim_r=.012)
m.shoes('#26255a', '#15142f', shaft=None, trim=None)
m.shell(lambda c: lo((c.sh + .03) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.985 - c.sh) * 37, c.leg), .046, lambda c: lac(.95 - .65 * c.sh), A2, mat='bone', trim_r=.014, relax=8)
for f0 in (.36, .62):
    m.seam(lambda c, f0=f0: (c.sh - f0) * 37 + 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), lambda c: c.leg, .062, EDGE, .009)
an, to = m.P['ankle'], m.P['toe']
ff = unit((to - an) * [1, 1, 0]); fs = np.cross(UP, ff); FLn = np.linalg.norm((to - an)[:2])
fpt = lambda a, b, c: an * [1, 1, 0] + ff * a * FLn + fs * b * U + UP * c * U
for b0, b1, L in ((-.10, -.24, .80), (0, 0, 1.0), (.10, .24, .80)):           # three toes in front, each a plate and a talon
    P = np.array([fpt(.62, b0 * .8, .165), fpt(.95, b0, .175), fpt(1.18, (b0 + b1) / 2, .130), fpt(1.18 + .22 * L, b1, .10)])
    m.add(tube(P, np.array([.050, .078, .070, .052]) * U, 14, 5, sharp=180).grad(N0, N2, 'z').use('bone'), 'foot.L', mirror=True)
    e = P[-1]; d = unit(P[-1] - P[-2])
    m.add(tube(np.array([e - d * .06 * U, e + d * .10 * U + UP * .015 * U, e + d * .22 * U - UP * .030 * U, e + d * .28 * U - UP * .088 * U]), np.array([.054, .050, .030, .005]) * U, 12, 5, sharp=180).grad(T0, T2, tuple(d)).use('metal'), 'foot.L', mirror=True)
P = np.array([fpt(-.12, 0, .16), fpt(-.34, 0, .15), fpt(-.52, 0, .09), fpt(-.58, 0, .02)])
m.add(tube(P, np.array([.060, .050, .030, .006]) * U, 12, 5, sharp=180).grad(T0, T2, 'z').use('metal'), 'foot.L', mirror=True)
for s, nm in ((1, '.L'), (-1, '.R')):
    o = m.limb('shin' + nm, np.array([.09]), np.array([0.]), np.array([.060 * U]))[0]
    for aa, L in ((-.62, .42), (.62, .42), (0, .58)):
        d = UP * cos(aa) + X_ * sin(aa)
        m.add(tone(petal(o - FRONT * .014 * U * (aa != 0) - UP * .08 * U, d, FRONT, L * U, .25 * U, -8, bud(9, .75, .5, .45), .028 * U, -.22, 12, 18, .012 * U), [(0, T0), (1, T2)], None, A2, .13).use('metal'), 'shin' + nm)

# ---------------------------------------------------------------- the skirt of feathers, longer behind like a tail
SLEN, SFL = 2.75, .62
hem = lambda a: .42 + .58 * float(smoothstep(abs(a), .9, 2.7))
m.skirt(101, SLEN, SFL, gap=.50, pleats=9, col=(N0, '#2b2a6c'), inside='#5a2436', trim=None, off=.035, deep=.0, nb=12, seg=70, hem=hem)
m._sk[-1] = (*m._sk[-1][:2], -9)                                              # the skirt gives way before the thigh reaches it
z101 = m.torso(np.array([0.]), 101)[0][2]
g = m.parts[-1]                                                            # the cloth stays well inside the feathers that lie on it
c_ = m.P['hips'] * [0, 1, 0]; h_ = g.v - c_; r_ = np.hypot(h_[:, 0], h_[:, 1]); k_ = smoothstep(z101 - g.v[:, 2], .02 * U, .5 * U)
g.v[:, :2] -= (h_[:, :2] / r_[:, None]) * (.17 * U * k_)[:, None]
k_ = np.clip((z101 - g.v[:, 2]) / (SLEN * U), 0, 1); f_ = (np.arctan2(h_[:, 0], -h_[:, 1]) % (2 * pi)) / (2 * pi) * 12      # and it swings exactly as they do
u1, u2 = smoothstep(k_, .02, .40), smoothstep(k_, .40, .72); w_ = {'hips': 1 - u1}
for i in range(12):
    h = np.maximum(1 - np.minimum(np.abs(f_ - i), 12 - np.abs(f_ - i)), 0)
    w_[f'sk{i}'] = u1 * (1 - u2) * h; w_[f'sk{i}b'] = u1 * u2 * h
g.w = ('map', w_, 0)


def tail_w(g, a):
    k = np.clip((z101 - g.v[:, 2]) / (SLEN * U), 0, 1)
    f = (a % (2 * pi)) / (2 * pi) * 12; j = int(f) % 12; r = f % 1
    u, u2 = smoothstep(k, .02, .40), smoothstep(k, .40, .72)
    w = {'hips': 1 - u}
    for b, h in ((j, 1 - r), ((j + 1) % 12, r)):
        w[f'sk{b}'] = u * (1 - u2) * h; w[f'sk{b}b'] = u * u2 * h
    g.w = ('map', w, 0)
    return m.add(g)


def tail_pt(a, k, o):
    top = m.torso(np.array([a]), 101, np.array([.060 * U]))[0]
    return top - UP * k * SLEN * U + A(sin(a), -cos(a), 0) * (SFL * (1 - (1 - np.clip(k, 0, 1.3) / 1.3) ** 1.7) * 1.06 + o) * U


for j, (k0, n, L, W, cc, ed) in enumerate(((.54, 12, 1.42, .56, [(0, N1), (.45, T0), (1, T2)], T2), (.30, 12, 1.26, .56, [(0, N0), (.6, N1), (1, N2)], EDGE), (.10, 12, 1.08, .54, [(0, N0), (.6, N1), (1, N2)], EDGE), (-.02, 12, .74, .50, [(0, N1), (.7, N2), (1, N3)], A2))):
    for i in range(n):
        a = 2 * pi * (i + .5 * (j % 2)) / n
        a = a if a <= pi else a - 2 * pi
        if abs(a) < .24 or k0 + .10 > hem(a):
            continue
        r_ = A(sin(a), -cos(a), 0)
        o, e = tail_pt(a, k0, .125 + .016 * j), tail_pt(a, k0 + L / SLEN, .200 + .016 * j)
        g = petal(o, e - o, r_ + UP * .2, L * U, W * U, -3, bud(8, .55, .60, .55), .026 * U, -.06, 8, 6, .012 * U)
        tone(g, cc, None, ed, .11, T1 if j else V1, .055)
        tail_w(g.use('metal' if j == 0 else 'bone'), a)
m.belt(101.8, .13, .085, V0, A2, thick=.034)
f_ = m.torso(np.zeros(1), 101.8, np.array([.140 * U]))[0]
kn = lathe([(0, .055 * U), (.10 * U, .048 * U), (.150 * U, .012 * U), (.145 * U, -.03 * U)], 26, 3, 180)
m.add(kn.aim(f_, FRONT, UP).paint(A2).use('metal'), 'hips')
m.jewel((f_ + FRONT * .042 * U, FRONT, None), .056, '#ff4a34', A3, bone='hips')
for s in (1, -1):                                                          # the knot of the vermilion sash, two short ends with tassels
    P = f_ + np.array([(s * .05, .02, -.04), (s * .13, -.05, -.24), (s * .10, -.06, -.52), (s * .17, -.05, -.78)]) * U
    g = sweep(spline(P, 5), FRONT, np.linspace(.055, .085, 16) * U, .012 * U, 0, 12)
    g.col[:, :3] = ramp([(0, V0), (1, V1)], g.t); g.tint(A2, smoothstep(g.t, .90, .93)); m.add(g.use('cloth'), 'sk0')

# ---------------------------------------------------------------- the ruff of small feathers, the scarf and its two long ends
for j, (n, L, W, tl, z, r0, cc, ed) in enumerate(((14, .62, .34, -26, 136.6, .42, [(0, N0), (.6, N1), (1, N2)], EDGE), (12, .46, .30, -6, 138.4, .36, [(0, T0), (1, T2)], T2))):
    for i in range(n):
        a = 2 * pi * (i + .5 * j) / n
        r_ = A(sin(a), -cos(a), 0); t = math.radians(tl)
        o = A(r_[0] * r0 * 1.08 * U, m.P['neck'][1] + r_[1] * r0 * U, m.M(A(0, 0, (z - 2.2 * max(cos(a), 0)) / 100))[2])
        g = petal(o, r_ * cos(t) + UP * sin(t), UP * cos(t) - r_ * sin(t), L * U, W * U, 24, bud(8, .6, .5, .5), .024 * U, -.2, 10, 10)
        g.w = ('map', {'chest': np.full(len(g.v), .85), 'neck': np.full(len(g.v), .15)}, 0)
        m.add(tone(g, cc, None, ed, .13, None).use('bone' if j == 0 else 'metal'))
a = np.linspace(0, 2 * pi, 54, endpoint=False)
for k, (r0, z, th) in enumerate(((.41, 139.0, .105), (.36, 141.2, .085))):
    zc = z - 2.6 * np.maximum(cos(a), 0) ** 2 * (1 - .4 * k)
    P = np.stack([r0 * 1.10 * sin(a) * U, m.P['neck'][1] - r0 * cos(a) * U * np.where(cos(a) > 0, 1.02, .95), m.M(np.stack([0 * a, 0 * a, zc / 100], 1))[:, 2]], 1)
    g = cord(P, np.stack([sin(a), -cos(a), 0 * a + .4], 1), th * U * (1 + .12 * cos(a * 6 + k)), 1, True, None, V1, 12, 'cloth')
    g.col[:, :3] = ramp([(0, V0), (1, V1)], .55 + .45 * np.repeat(cos(a * 6 + 1.5 * k), 12))
    g.w = ('map', {'chest': np.full(len(g.v), .7 - .4 * k), 'neck': np.full(len(g.v), .3 + .4 * k)}, 0); m.add(g)
SCB = {}
NS, SL = 7, 1.75
for s, nm in ((1, '.L'), (-1, '.R')):
    R0 = A(s * .10 * U, m.P['neck'][1] + .42 * U, m.M(A(0, 0, 1.385))[2])
    q = np.linspace(0, 1, 40)
    P = R0 + np.column_stack([s * (.08 + .34 * q) * q + .05 * sin(q * 7 + s), q * SL * (1 if s > 0 else .86), .10 * sin(q * 7.5 + s) * q ** .7 + .10 * q])
    C = m.chain('sc' + nm[1], [P[int(i)] for i in np.linspace(0, 39, NS + 1)], 'chest'); SCB[s] = C
    tw = .45 * sin(q * 7 + 1.5 * s)
    N = np.column_stack([sin(tw) + .12 * s, 0 * q, cos(tw)])
    wd = np.interp(q, (0, .08, .60, .90, 1), (.035, .070, .105, .125, .115))
    g = sweep(P, N, wd, .0070, -.06, 16, 0, True, .8)
    g.col[:, :3] = ramp([(0, V0), (.35, V1), (.8, V1), (1, V2)], g.t)
    g.tint(N0, smoothstep(g.t, .74, .76) * smoothstep(g.t, .93, .91)); g.tint(A2, gs(g.t - .745, .008) + gs(g.t - .925, .008)); g.tint(V0, .6 * gs(np.abs(g.u) - .9, .06))
    f = g.t * NS; W = {}
    for i, b in enumerate(C):
        a_ = np.ones(len(f)) if i == 0 else smoothstep(f, i - .5, i + .5); z = smoothstep(f, i + .5, i + 1.5) if i < NS - 1 else 0
        W[b] = a_ * (1 - z)
    t = sum(W.values()); g.w = ('map', {b: v / t for b, v in W.items()}, 0); m.add(g.use('cloth'))
    for i in range(7):                                                     # a fringe of small steel feathers at each end
        x = (i - 3) / 3
        T_ = unit(P[-1] - P[-4]); sd = unit(np.cross(T_, N[-1]))
        o = P[-1] + sd * x * .095 - T_ * .012
        m.add(tone(petal(o, T_ + sd * x * .25, N[-1], (.115 - .02 * abs(x)), .040, 0, bud(7, .7, .5, .5), .006, 0, 8), [(0, T0), (1, T2)], None, A2, .16).use('metal'), C[-1])
m.jewel((m.spot(0, 134.5)[0] + A(0, -.30, -.02) * U, unit(A(0, -1, .2)), None), .085, A2, A3, bone='chest') if False else None


# ---------------------------------------------------------------- posture and moves
AN, HZ, TH = m.P['ankle'][2], m.bones['hips'][0][2], m.P['thigh'][2]


def wings(p, l, r=None):
    """How far the feathers stand open: 0 shut, 1 a full fan; one number, or (at the hand, at the shoulder)."""
    r = l if r is None else r
    for b, i, n, s in FAN:
        k = l if s > 0 else r
        k = k if np.isscalar(k) else k[0] + (k[1] - k[0]) * i / (NF - 1)
        p[b] = deg(Quaternion(n, math.radians(SHUT[i] + (OPEN[i] - SHUT[i]) * k)))
    return p


def arm(p, s, at, pole, W=None):
    """A wing: the wrist at `at`; the feathers hang to the side where the elbow points (pole)."""
    return m.place(p, 'arm.L' if s > 0 else 'arm.R', at, pole, W)


def both_(p, at, pole, W=None):
    f = A(-1, 1, 1)
    arm(p, 1, A(*at), pole, W); arm(p, -1, A(*at) * f, tuple(A(*pole) * f), None if W is None else W)
    return p


def poseR(k=0.0):
    p = m.stand(-1, -10, 1.25, 12)
    p['spine'] = (2 - k, -4, -3); p['chest'] = (1 - 1.5 * k, -5, -5); p['head'] = (3 + k, 3, 10 - 4 * k)
    arm(p, 1, A(.57, -.22, 1.24 + .012 * k), (.50, .50, -1)); arm(p, -1, A(-.60, -.10, 1.10 + .014 * k), (-.40, .60, -.90))
    return wings(p, (.40 + .06 * k, .34 + .06 * k), (.28 + .06 * k, .30 + .06 * k))


READY = poseR()
m.stance(READY)


UD = {nm: Vector(unit((m.P['elbow'] - m.P['shoulder']) * [s, 1, 1])) for s, nm in ((1, '.L'), (-1, '.R'))}


def wind(a, f, amp=1.0, cycles=2, pitch=0.0, side=0.0):
    """Both ends of the scarf stream with the wind; pitch lifts them (falling) or lets them hang (rising)."""
    for nm in ('.L', '.R'):                                                # the shoulder plates follow the swing of the arm, not its twist
        c = a.d('chest').to_quaternion(); d = c.inverted() @ (a.at('upper' + nm, m.bones['fore' + nm][0]) - a.at('upper' + nm, m.bones['upper' + nm][0]))
        a.turn('pauld' + nm, c @ Quaternion().slerp(UD[nm].rotation_difference(d.normalized()), .62))
    t = 2 * pi * cycles * f / a.L
    for s, C in SCB.items():
        a.turn(C[0], quat((pitch + 5 * amp * sin(t + s), 0, side + 4 * amp * cos(t + s))))
        for i, b in enumerate(C[1:], 1):
            a._set(b, quat(((4 + 1.6 * i) * amp * sin(t - .75 * i + s), 0, (3 + i) * amp * sin(t - .9 * i + 1.0 + s))))


# ---------------------------------------------------------------- effects: dark light with a cold rim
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


D0, D1, D2 = '#100e30', '#2b2683', '#726bdc'
END = A(0, -3.75, 1.05); LOOK = unit(A(0, .18, 1)); LUP = unit(FRONT - LOOK * (FRONT @ LOOK))


def shade_feather(P, N, w, al=.93, th=.012):
    """A feather of dark light: night inside, a cold bright rim."""
    g = sweep(P, N, w * np.interp(np.linspace(0, 1, len(P)), *fshape), th, 0, 8)
    e = smoothstep(np.abs(g.u), .55, .95)
    g.col[:, :3] = ramp([(0, D0), (.6, D1), (1, D2)], g.t); g.tint(W1_, e); g.tint(W2_, .5 * gs(np.abs(g.u) - .55, .15))
    g.col[:, 3] = al
    return g.use('fx')


def path(o, d, L, n=9, bend=None):
    q = np.linspace(0, 1, n)
    return np.asarray(o, float) + np.outer(q * L, unit(d)) + (0 if bend is None else np.outer(q ** 2 * L, bend))


Q0 = A(0, 0, 1.0)
SF = unit(A(0, -3.6, -2.6)); SN_ = unit(np.cross(X_, SF)); SN_ = SN_ if SN_[2] > 0 else -SN_      # the way he falls, and the falcon's back
fxb('fx_falcon', Q0, SF)
fal = []
for s in (1, -1):
    ac = spline(np.array([(s * .10, .40, 0), (s * .42, .62, .02), (s * .82, .52, .03), (s * 1.12, .18, .02)]), 6)      # arm of the wing, half shut in the stoop
    for i in range(9):
        t = i / 8; o = ac[int(t * (len(ac) - 1))]
        d = unit(A(s * (.10 + .42 * t), -1, 0))
        fal.append(shade_feather(path(o + A(0, 0, -.012 * i), d, .75 + .75 * t), A(0, 0, 1), .105 + .02 * t))
    for i in range(7):
        t = i / 6; o = ac[int(t * (len(ac) - 1))]
        fal.append(shade_feather(path(o + A(0, 0, .03), unit(A(s * (.05 + .4 * t), -1, 0)), .42 + .25 * t, 7), A(0, 0, 1), .10, .95))
for i in range(5):
    x = (i - 2) / 2
    fal.append(shade_feather(path(A(.05 * x, -.62, -.01 * abs(i - 2)), A(.24 * x, -1, 0), .80 - .06 * abs(x)), A(0, 0, 1), .085))
g = sweep(np.array([(0, y, 0) for y in np.linspace(-.80, .92, 16)]), A(0, 0, 1), np.interp(np.linspace(0, 1, 16), (0, .3, .62, .80, .90, 1), (.05, .20, .26, .17, .165, .07)), np.interp(np.linspace(0, 1, 16), (0, .5, .9, 1), (.03, .15, .13, .05)), 0, 18)
g.col[:, :3] = ramp([(0, D0), (.7, D1), (1, D2)], g.t); g.tint(W2_, .7 * smoothstep(np.abs(g.u), .80, .98)); g.col[:, 3] = .96
fal.append(g.use('fx'))
g = sweep(np.array([(0, .88, .03), (0, 1.00, .02), (0, 1.09, -.03), (0, 1.12, -.11)]), A(0, 0, 1), np.array([.075, .055, .030, .006]), np.array([.07, .05, .03, .006]), 0, 12)
fal.append(fxg(g, W1_, 1.0))
for s in (1, -1):
    v = np.array([(s * .095, .84, .115), (s * .165, .76, .095), (s * .150, .70, .120), (s * .085, .77, .140)])
    fal.append(Geo(v, [(0, 1, 2, 3), (3, 2, 1, 0)], np.tile([*rgb('#ffd45a'), 1.0], (4, 1)), mat='fx', sharp=180))
for g in fal:
    x = np.abs(g.v[:, 0]); g.v[:, 2] += .55 * np.maximum(x - .12, 0) - .10 * x ** 2      # the wings stand in a V: it is a falcon from every side
    m.add(place(g, Q0, SN_, SF), 'fx_falcon')
fxb('fx_trail', Q0, SF)                                                    # the air tears behind him
for i in range(6):
    a = 2 * pi * i / 6
    o = np.array([.42 * cos(a), .2, .30 * sin(a)])
    P = o + np.column_stack([0 * np.linspace(0, 1, 12), -np.linspace(0, 2.6, 12), 0 * np.linspace(0, 1, 12)])
    k = np.linspace(0, 1, 12)
    g = sweep(P, o * [1, 0, 1], .035 * (1 - k) + .004, .008, 0, 8); g.col[:, :3] = ramp([(0, W0_), (1, W2_)], g.t); g.col[:, 3] = .9 * (1 - g.t)
    m.add(place(g.use('fx'), Q0, SN_, SF), 'fx_trail')
for i, s in enumerate((1, -1)):                                            # both wings cut crosswise
    n = fxb(f'fx_cut{i}', END, UP); nrm = unit(A(s * .62, .12, .80)); c = END + A(0, 1.05, 0)
    m.add(place(crescent(1.95, -62, 62, .50, (W0_, D2, D0), 56, .96), c, nrm, FRONT), n)
    m.add(place(crescent(1.98, -66, 66, .13, (W0_, W1_, W2_), 56, 1.0), c + nrm * .015, nrm, FRONT), n)
    m.add(place(crescent(1.60, -50, 54, .10, (W1_, W2_, D1), 40, .9), c + nrm * .03, nrm, FRONT), n)
fxb('fx_star', END, LOOK)
m.add(star(1.5, 8, .10, W0_, W1_).aim(END + LOOK * .12, LOOK, LUP), 'fx_star')
for j in range(2):
    fxb(f'fx_ring{j}', END, LOOK)
    m.add(disc_ring(1.25, .15, 72, W0_, W2_, 1, .1).aim(A(0, END[1], .06 + .5 * j), LOOK if j else UP, LUP), f'fx_ring{j}')
fxb('fx_gust', END, FRONT)                                                 # and the wind goes on through whatever stood there
for i in range(5):
    x = (i - 2) * .26; q_ = np.linspace(0, 1, 14)
    P = END + np.column_stack([x * (1 + .5 * q_), -.1 - 2.3 * q_, .10 * cos(i * 2.) + .10 * sin(q_ * 5 + i)])
    g = sweep(P, UP, (.075 - .012 * abs(i - 2)) * sin(np.linspace(.15, pi - .05, 14)) ** .8 + .002, .008, 0, 8); g.col[:, :3] = ramp([(0, W0_), (.4, W1_), (1, D2)], g.t); g.col[:, 3] = .92 * (1 - g.t ** 2)
    m.add(g.use('fx'), 'fx_gust')
FLY = []
for i in range(14):                                                        # steel feathers torn loose
    a = 2 * pi * i / 14 + .2
    FLY.append(unit(A(cos(a), sin(a) * .85, .25 + .4 * (i % 3))))
    n = fxb(f'fx_fea{i}', END)
    g = petal(END - FLY[-1] * .11, FLY[-1], unit(np.cross(FLY[-1], A(.3, 1, .2))), .26, .080, 24, bud(8, .6, .5, .5), .010, -.2, 8, 14)
    m.add(tone(g, [(0, N1), (.5, T0), (1, T2)] if i % 2 else [(0, N0), (1, N2)], None, T2, .14).use('bone'), n)
WC = A(0, -1.12, 1.30)
for s, nm in ((1, '.L'), (-1, '.R')):                                      # two wings of light before him, shut like doors
    n = fxb('fx_ward' + nm, WC + A(s * .95, .30, 0), UP)
    for r_, (cnt, L0, L1, w_, al) in enumerate(((8, 1.35, .90, .115, .88), (7, .80, .55, .115, .92), (6, .42, .32, .110, .95))):
        for i in range(cnt):
            t = i / (cnt - 1)
            o = WC + A(s * (.04 + .92 * t), .28 * t ** 2, .62 - .52 * t ** 1.3)
            d = unit(A(s * (.02 + .34 * t), .10 * t, -1))
            m.add(shade_feather(path(o - A(0, .016 * r_ + .004 * i, 0), d, L0 + (L1 - L0) * t, 8), FRONT, w_, al), n)
fxb('fx_wave', WC, FRONT)
m.add(disc_ring(1.15, .13, 72, W0_, W2_, 1, .1).aim(WC - A(0, .15, 0), unit(A(0, -1, .2)), UP), 'fx_wave')
for i in range(3):                                                         # a whirl on the ground
    o = A(0, 0, .03 + .25 * i); n = fxb(f'fx_whirl{i}', o)
    for k in range(4):
        m.add(curl(.25, .95 - .12 * i, 90 * k + 30 * i, 90 * k + 30 * i + 200, .075 - .012 * i, 40).move(*o), n)

m.play('idle', 90, {0: READY, 45: poseR(1.0)}, m.blink({}, 30, 70), lambda a, f: wind(a, f, 1.0, 2), loop=True, step=2)

# ---------------------------------------------------------------- attack: up and out of the picture, down as a falcon of dark light, both wings cut crosswise
H0 = A(*m.bones['hips'][0])


def air(P, th, legs=1.0, split=.0, tuck=0.0, yaw=0.0):
    """In the air: hips at P, the body leaning th degrees forward (150 = head first), legs trailing."""
    p = m.fight(1, 0, .4, 0, 0, (0, 0))
    P = np.asarray(P, float); p['hips'] = dict(rot=(th, 0, yaw), loc=tuple(P - H0))
    t = math.radians(th); F = A(0, -sin(t), cos(t)); B_ = A(0, -cos(t), -sin(t))          # to the head, to the breast
    for b in ('spine', 'chest', 'neck'):
        p[b] = (0, 0, 0)
    p['head'] = (-min(th, 110) * .35, 0, 0); p['neck'] = (-min(th, 110) * .22, 0, 0)
    for s, l in ((1, 'leg.L'), (-1, 'leg.R')):
        m.place(p, l, P - F * .78 * legs + A(s * .09, 0, 0) + B_ * (.10 + s * split + tuck), tuple(B_ + F * .3 + A(s * .2, 0, 0)), quat((th + 48, 0, 0)))
    p['_F'], p['_B'], p['_P'] = F, B_, P
    return p


def fly(p, out, along, fwd, pole, kl, kr=None):
    """Both wrists, seen from the shoulders: out to the side, along the body towards the head, towards the breast."""
    F, B_, P = p.pop('_F'), p.pop('_B'), p.pop('_P')
    for s in (1, -1):
        arm(p, s, P + F * (.50 + along) + B_ * fwd + A(s * out, 0, 0), tuple(A(s * pole[0], 0, 0) + F * pole[1] + B_ * pole[2]))
    return wings(p, kl, kr)


ATT, HIT = 84, 40
YE = -3.0
p = m.fight(-1, .95, .80, 10, 26, (0, .3)); p['head'] = (-26, 0, 0)
CROUCH = wings(both_(p, (.62, .38, .98), (.5, .2, -1)), (.35, .25))
LEAP = fly(air((0, .05, 2.10), 6, 1.0, .10), .56, .34, -.02, (.1, -1, -.1), (1.0, 1.0))
OUT_ = fly(air((0, .45, 4.25), 4, 1.02), .50, -.26, .16, (.3, -1, -.3), (.9, .9))
TURN = fly(air((0, .55, 4.60), 78, .92, .05, .12), .60, .16, .02, (.1, -1, -.2), (1.0, 1.0))
STOOP = fly(air((0, -.10, 4.02), 126, 1.0), .34, -.22, -.10, (.6, -.8, -.6), (.10, .05))
FALL = fly(air((0, -1.75, 2.55), 124, 1.0), .36, -.18, -.12, (.6, -.8, -.6), (.16, .10))


def cross(deep, y, k, w, lean=14):
    p = m.fight(-1, deep, 1.35, 10, lean, (0, y / U)); p['head'] = (-14, 0, 0)
    arm(p, 1, A(-.20 * k + .62 * (1 - k), y - .46, 1.10 - .12 * k + .30 * (1 - k)), (.7, -.35, -1)); arm(p, -1, A(.20 * k - .62 * (1 - k), y - .56, 1.22 - .14 * k + .30 * (1 - k)), (-.7, -.35, -1))
    return wings(p, w)


WIDE = cross(.75, YE, 0, (1, 1), 6)
CUT = cross(1.0, YE, 1, (.95, .8))
HOLD = cross(.95, YE, .92, (.90, .75), 12)
BACK = fly(air((0, -1.35, 1.95), -8, .86, .12, .16), .60, .22, .04, (.1, -1, -.2), (1.0, 1.0))
LAND = wings(both_(m.fight(-1, .42, .9, 0, 10, (0, -.1)), (.60, .02, 1.10), (.5, .5, -1)), (.6, .5))
K = m.blink({}, 74)
F0, F1 = 27, HIT - 1


def at_fall(f):
    return A(0, .50, 4.55) + (A(0, -3.05, 1.35) - A(0, .50, 4.55)) * ((f - F0) / (F1 - F0)) ** 1.45


show(K, 'fx_falcon', *[(f, sc, tuple(at_fall(f) - Q0)) for f, sc in ((F0, .4), (F0 + 3, 1.45), (F0 + 6, 1.62), (F0 + 9, 1.68), (F1, 1.70), (HIT + 2, 1.2))], (HIT + 4, .1, tuple(at_fall(F1) - Q0 + A(0, -.4, 0))))
show(K, 'fx_trail', *[(f, sc, tuple(at_fall(f) - Q0)) for f, sc in ((F0 + 3, (.5, .2, .5)), (F0 + 7, (1, 1, 1)), (F1, (1.1, 1.3, 1.1)))], (HIT + 4, (.6, .2, .6), tuple(at_fall(F1) - Q0)))
for i in range(2):
    show(K, f'fx_cut{i}', (HIT - 1 + i, .30, (0, .45, 0)), (HIT + 2 + i, 1.0, (0, 0, 0)), (HIT + 7 + i, 1.14, (0, -.22, 0)), (HIT + 12, 1.18, (0, -.32, 0)), (HIT + 15 + i, .1, (0, -.4, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
for j in range(2):
    show(K, f'fx_ring{j}', (HIT + 2 * j, .3), (HIT + 6 + 2 * j, 1.25), (HIT + 11 + 2 * j, 1.6), (HIT + 14 + 2 * j, 0))
show(K, 'fx_gust', (HIT, (.8, .15, .8), (0, 0, 0)), (HIT + 5, (1, 1, 1), (0, -.1, 0)), (HIT + 11, (.9, 1.05, .9), (0, -.7, 0)), (HIT + 16, (.2, .6, .2), (0, -1.5, 0)))
for i, d in enumerate(FLY):
    s_ = 1.2 + .35 * (i % 3)
    show(K, f'fx_fea{i}', (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.25, tuple(d * .95 * s_), (80, 30 * i, 60)), (HIT + 19, 1.1, tuple(d * 1.35 * s_ - A(0, 0, .15)), (170, 30 * i, 150)), (HIT + 30, 0, tuple(d * 1.5 * s_ - A(0, 0, .6)), (250, 30 * i, 230)))
for i in range(2):
    show(K, f'fx_whirl{i}', (10 + i, .3, (0, 0, 0), (0, 0, 0)), (16 + i, 1.25, (0, 0, .05), (0, 0, -120)), (23 + i, 1.6, (0, 0, .15), (0, 0, -230)), (27 + i, 0, (0, 0, .2), (0, 0, -280)))
PT = lambda f: float(pchip([0, 9, 15, 23, 28, 33, 39, 44, 54, 63, 72, ATT], [0, 8, -62, -70, -10, 58, 62, 15, 0, 40, 30, 0], float(f)))
m.play('attack', ATT, {8: CROUCH, 11: CROUCH, 16: LEAP, 23: OUT_, 28: TURN, 32: STOOP, 36: FALL, 39: WIDE, 42: CUT, 53: HOLD, 64: BACK, 74: LAND}, K, lambda a, f: wind(a, f, 1.0 + .5 * sin(pi * f / ATT), 4, PT(f)), step=1, hit=HIT)

# ---------------------------------------------------------------- defend: the wings close before him like two shields
DEF, GA, GB = 66, 13, 48


def guard(deep, y, k, w, lean=10):
    p = m.fight(1, deep, 1.0, 6, lean, (0, y)); p['head'] = (-4, 0, 0)
    c = np.array(m._D(p, 'chest') @ Vector(m.P['chest']))
    for s in (1, -1):
        arm(p, s, A(s * (.05 + .52 * (1 - k)), c[1] - .38 + .07 * (s < 0) + .2 * (1 - k), c[2] + .32), (s * 1.0, .40, -1.0))
    return wings(p, w)


SPREAD = guard(.30, .3, .0, (1.0, .9)); SHUT_ = guard(.62, .45, 1, (.52, .62), 14); PUSH = guard(.80, .62, 1, (.50, .60), 20)
K = m.blink({}, 29, 58, shut=.4)
for s, nm in ((1, '.L'), (-1, '.R')):
    show(K, 'fx_ward' + nm, (GA - 7, .3, (s * .2, .5, 0), (0, 0, -s * 100)), (GA, 1.06, (0, 0, 0), (0, 0, s * 6)), (GA + 4, 1.0, (0, 0, 0), (0, 0, 0)), (26, 1.0, (0, 0, 0), (0, 0, 0)), (30, 1.05, (0, .12, 0), (0, 0, s * 8)), (36, 1.0, (0, 0, 0), (0, 0, 0)), (GB, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 7, .3, (s * .2, .5, 0), (0, 0, -s * 100)), (GB + 9, 0, (s * .2, .5, 0), (0, 0, -s * 120)))
show(K, 'fx_wave', (29, .4), (35, 1.3), (40, 1.65), (43, 0))
for i, d in enumerate(FLY):
    b_ = WC - END
    show(K, f'fx_fea{i}', (29, .4, tuple(b_), (0, 0, 0)), (37, 1.0, tuple(b_ + d * A(1, .5, 1) * .9), (70, 30 * i, 60)), (50, 0, tuple(b_ + d * A(1, .6, .7) * 1.4 - A(0, 0, .5)), (170, 30 * i, 170)))
m.play('defend', DEF, {6: SPREAD, GA: SHUT_, 26: SHUT_, 30: PUSH, 37: SHUT_, GB: SHUT_, GB + 7: SPREAD}, K, lambda a, f: wind(a, f, 1.0 + .5 * sin(pi * f / DEF), 3, 14 * gs(f - 30, 6)), guard=(GA, GB))

# ---------------------------------------------------------------- summon: he crouches wrapped in his wings; they burst open, he stands up into the wind
SUM = 60


def wrapped(deep, head):
    p = m.fight(-1, deep, .55, 6, 20, (0, .05)); p['head'] = (head, 0, 0)
    c = np.array(m._D(p, 'chest') @ Vector(m.P['chest']))
    for s in (1, -1):
        arm(p, s, A(s * .05, c[1] - .42 + .07 * (s < 0), c[2] + .30), (s * 1.0, .10, -1.0))
    return wings(p, (.42, .55))


WR0, WR1 = wrapped(1.75, 26), wrapped(1.65, 8)
p = m.stand(-1, -4, 1.3, 0); p['hips']['loc'] = (*p['hips']['loc'][:2], .02); p['chest'] = (-8, -5, -4); p['spine'] = (-4, -4, -3); p['head'] = (10, 2, 4)
BURST = wings(both_(p, (.60, .02, 1.86), (.55, .10, -1)), (1.0, 1.0))
p = m.stand(-1, -4, 1.3, 4); p['chest'] = (-6, -5, -4); p['head'] = (8, 2, 6)
BEAT = wings(both_(p, (.66, -.06, 1.62), (.45, .30, -1)), (.92, .9))
K = {}
for f_, v in ((1, .05), (17, .05), (21, 1.25), (34, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for i in range(3):
    show(K, f'fx_whirl{i}', (2 + 3 * i, .4, (0, 0, .2 * i), (0, 0, 0)), (12 + 3 * i, 1.0, (0, 0, .3 * i), (0, 0, -170)), (24 + 2 * i, 1.35, (0, 0, .35 * i), (0, 0, -400)), (33 + 2 * i, 0, (0, 0, .4 * i), (0, 0, -520)))
for i, d in enumerate(FLY):
    a = 2 * pi * i / 14; P_ = lambda t, R, z: tuple(A(R * cos(a + t), R * sin(a + t), z) - END)
    show(K, f'fx_fea{i}', (2, .5, P_(0, .95, .25 + .05 * (i % 4)), (0, 0, 0)), (12, 1.0, P_(1.4, .80, .55 + .16 * (i % 4)), (60, 30 * i, 80)), (22, 1.1, P_(2.8, .62, .80 + .2 * (i % 4)), (120, 30 * i, 160)), (30, 1.2, P_(3.4, 1.35, 1.25 + .16 * (i % 4)), (190, 30 * i, 230)), (46, 0, P_(3.9, 1.75, .45 + .1 * (i % 4)), (270, 30 * i, 330)))
show(K, 'fx_ring0', (24, .25, (0, -END[1], .05)), (31, 1.1, (0, -END[1], .05)), (37, 1.4, (0, -END[1], .05)), (40, 0, (0, -END[1], .05)))
m.play('summon', SUM, {0: WR0, 14: WR0, 21: WR1, 28: BURST, 34: BURST, 46: BEAT, SUM: READY}, K, lambda a, f: wind(a, f, 1.0 + .5 * sin(pi * f / SUM), 3, float(pchip([0, 20, 28, 40, SUM], [-20, -20, 22, 8, 0], float(f)))))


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
        v = (('body', 25, 5), ('body', 155, 10), ((m.HC, .62), 35, 0), ((A(0, 0, 1.25), 1.0), 10, 5), ((A(0, .1, 1.2), 2.2), -135, 55))
        m.preview(sys.argv[1], [('body', float(os.environ.get('YAW', 28)), float(os.environ.get('PITCH', 2)))] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 640)
    else:
        m.finish(card=dict(clip='attack', frame=17, yaw=32, pitch=2, zoom=1.16, shift=(-.005, .035)), ao_tint='#2a2a5a', ao=0 if '--draft' in sys.argv else .5, soft=1)
