"""Monadron, the Unnumbered: an orbital rail cannon. Two long rails with light between them, a gyro ring as tall as a house, a caged reactor, four radiators. No face, no limbs: a gun."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('omnistar', 'Monadron, the Unnumbered', centre=(0, .55, 2.05), role='fusion', level=7, atk=3000, defense=2500, attribute='LIGHT', range='ranged',
          lore='Two machines were ordered to destroy each other and refused. What stood there in the morning has never been given a number, for there will be no second.')
Z, TAU = 2.05, 2 * np.pi
PLAIN = lambda g: g.use('metal').surface('smooth').paint('#1b2b44')
SHELL = lambda g: g.use('bone').surface('smooth').paint('#dfe4ea')


def beamy(path, size, bevel=.045, seg=3):
    """A long straight housing with cut corners through sections: path [(y, z)], size [(half width, half height)]."""
    c = [(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]
    ring_ = [(sx, sz, np.radians(a0 + q)) for sx, sz, a0 in c for q in np.linspace(0, 90, seg + 1)]
    ys = [p[0] for p in path]
    rows = []
    for (y, z), (w, h) in zip(path, size):
        b = min(bevel, w * .8, h * .8)
        rows.append([(sx * (w - b) + b * np.cos(a), y, z + sz * (h - b) + b * np.sin(a)) for sx, sz, a in ring_])
    # lids: two shrinking rows at each end
    def lid(r, dy):
        r = np.array(r); mid = r.mean(0)
        a = mid + (r - mid) * .93; a[:, 1] += dy * .5
        b = mid + (r - mid) * .80; b[:, 1] += dy
        return [a, b]
    s0 = np.sign(ys[0] - ys[1])
    A0, A1 = lid(rows[0], s0 * .02), lid(rows[-1], -s0 * .02)
    rows = [A0[1], A0[0], *[np.array(r) for r in rows], A1[0], A1[1]]
    k = len(ring_)
    v = np.vstack(rows)
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rows) - 1) for j in range(k)]
    f += [tuple(range(k))[::-1], tuple((len(rows) - 1) * k + j for j in range(k))]
    g = Geo(v, f, sharp=50)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[j]], g.v[q[j + 1]])) for q in f for j in range(1, len(q) - 1))
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = g.v.copy()
    return g


def dense(ps, step=.12):
    """More sections along the way, so that light and shade have points to lie on."""
    path, size = [], []
    for (p, q), (p1, q1) in zip(ps[:-1], ps[1:]):
        n = max(1, int(abs(p1[0] - p[0]) / step))
        for k in range(n):
            t = k / n
            path.append(tuple(A(*p) * (1 - t) + A(*p1) * t)); size.append(tuple(A(*q) * (1 - t) + A(*q1) * t))
    path.append(ps[-1][0]); size.append(ps[-1][1])
    return path, size


# ================================================================ bones
m.bone('gun', (0, .55, Z), (0, .55, Z + .4), 'rig')
m.bone('gyro', (0, .10, Z), (0, .50, Z), 'gun')
for q, s_ in ((1, '.L'), (-1, '.R')):
    m.bone('rail' + s_, (q * .26, -.3, Z), (q * .26, -1.2, Z), 'gun')
    for k, up in (('u', 1), ('d', -1)):
        m.bone(f'fin{k}{s_}', (q * .42, 1.05, Z + up * .20), (q * 1.3, 1.5, Z + up * .8), 'gun')

# ================================================================ the rails: 3.6 m, thick at the breech, a flared shoe at the muzzle
Y1 = -3.95


def rail(t):
    x, y, z = np.abs(t.wx) - .27, t.wy, t.wz - Z
    steel(t)
    side, top_, inner = smoothstep(np.abs(t.n[:, 0]), .6, .8), smoothstep(t.n[:, 2], .6, .8), t.soft(-x - .06, .02) * smoothstep(np.abs(t.n[:, 0]), .6, .8)
    for y0 in (-1.02, -1.86, -2.70, -3.44):
        groove(t, y - y0, .012)
        for dz in (-.11, .11):
            bolts(t, y - y0 - .07, z - dz, .019, side * (1 - inner))
    groove(t, z - .02 - .05 * np.sign(np.sin((y + 1.02) / .84 * np.pi)), .010, on=side * (1 - inner) * t.soft(-y - .7) * t.soft(y + 3.4))
    lane = t.soft(.020 - np.abs(x)) * top_ * t.soft(-y - .75) * t.soft(y + 3.35)               # a lane of light along the top, broken into dashes
    t.paint('#050912', t.soft(.042 - np.abs(x)) * top_ * t.soft(-y - .70) * t.soft(y + 3.40))
    t.paint(CYAN, lane * t.soft(.30 - np.abs(((y + .02) / .42) % 1 - .5) * .84))
    t.paint('#071326', inner)
    for dz in (-.075, 0, .075):
        t.paint(CYAN, inner * t.soft(.011 - np.abs(z - dz)) * t.soft(y + 3.86))
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(-y - 3.50) * (1 - inner)).paint(CYAN, t.soft(.010 - np.abs(y + 3.485)) * (1 - inner))
    warn(t, (y + 3.72) * 1., z + .0, .15, side * (1 - inner))


ps = [((-.20, Z), (.165, .300)), ((-.90, Z), (.155, .280)), ((-1.10, Z), (.128, .235)), ((-3.20, Z + .0), (.098, .175)), ((-3.42, Z), (.102, .185)), ((-3.62, Z), (.122, .245)), ((Y1, Z + .0), (.088, .21))]
path, size = dense(ps)
g = beamy(path, size, .040).move(.27)
g.p0 = g.v.copy()
m.put(PLAIN(g), 'rail.L', True, rail)
# clamps that hold the two rails together
def clamp(t):
    steel(t, [(-1, '#0a0f1a'), (0, '#1a2536'), (.6, '#3b4f6c'), (1, '#8197b4')])
    for q in (-1, 1):
        bolts(t, np.abs(t.wx) - .20, np.abs(t.wz - Z) - .30 * t.k_, .020, smoothstep(np.abs(t.n[:, 1]), .5, .8))
    t.paint(CYAN, t.soft(.010 - np.abs(t.wy - t.y0_)) * smoothstep(np.abs(t.n[:, 1]), .8, .3) * smoothstep(np.hypot(t.wx / .4, (t.wz - Z) / .28), .9, 1.1))


for y0, k in ((-1.46, 1.), (-2.30, .90), (-3.08, .80)):
    pts = []
    a = np.radians(np.linspace(0, 360, 56, endpoint=False))
    sec = [(-.045, -.085), (.045, -.085), (.062, -.055), (.062, .055), (.045, .085), (-.045, .085), (-.058, .05), (-.058, -.05)]
    v, f = [], []
    for q in a:
        cx, cz = np.cos(q), np.sin(q)
        sx, sz = np.sign(cx) * abs(cx) ** .42, np.sign(cz) * abs(cz) ** .42
        nx, nz = unit(A(cx, 0, cz))[[0, 2]]
        for o, y in sec:
            v.append((sx * (.415 * (1 - .06 * (1 - k))) + nx * o, y0 + y, Z + sz * (.30 * k) + nz * o))
    n = len(sec)
    f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 56) * n + (j + 1) % n, ((i + 1) % 56) * n + j) for i in range(56) for j in range(n)]
    g = Geo(np.array(v), f, sharp=50)
    c0 = g.v.mean(0)
    q0 = g.f[3]; nn = np.cross(g.v[q0[1]] - g.v[q0[0]], g.v[q0[2]] - g.v[q0[0]])
    if nn @ (g.v[list(q0)].mean(0) - c0) < 0:
        g.f = [q[::-1] for q in g.f]

    def art(t, y0=y0, k=k):
        t.y0_, t.k_ = y0, k
        clamp(t)
    m.put(PLAIN(g), 'gun', art=art)
m.bone('fx_core', (0, -.4, Z), (0, -.8, Z), 'gun'); m.links['fx_core'] = None
g = tube([(0, -.25, Z), (0, -1.6, Z), (0, -3.80, Z)], [.050, .042, .030], sides=12, res=5, sharp=180)
m.add(g.use(LIGHT).paint('#bdf3ff'), 'fx_core')
h = tube([(0, -.25, Z), (0, -1.6, Z), (0, -3.80, Z)], [.105, .09, .07], sides=12, res=5, sharp=180); h.paint(CYAN); h.col[:, 3] = .22
m.add(h.use('fx'), 'fx_core')

# ================================================================ the breech: a drum with an ivory hood, then the caged reactor, then the counterweight
def lathe_y(prof, seg=56, res=1):
    P, k = [prof[0]], .10                                                                     # rows close enough to carry light and shade
    for (y0, r0), (y1, r1) in zip(prof[:-1], prof[1:]):
        n = max(1, int(np.hypot(y1 - y0, r1 - r0) / k))
        P += [(y0 + (y1 - y0) * i / n, r0 + (r1 - r0) * i / n) for i in range(1, n + 1)]
    g = lathe([(max(r, 0), y) for y, r in P], seg, res, 40)
    g.v = np.stack([g.v[:, 0], g.v[:, 2], g.v[:, 1] + Z], 1)                                   # its axis runs along y through the middle of the gun
    g.f = [q[::-1] for q in g.f]
    g.p0 = g.v.copy()
    return g


def drum(t):
    y, z, x = t.wy, t.wz - Z, t.wx
    r, w = np.hypot(x, z), np.arctan2(x, z)
    steel(t)
    out_ = smoothstep(np.abs(t.n[:, 1]), .75, .5)
    hood = t.soft((1.02 - np.abs(w)) * r) * out_ * t.soft(y + .02) * t.soft(.92 - y)
    t.paint(t.ramp(t.n[:, 2], IVORY), hood)
    rim_ = np.maximum(np.maximum((np.abs(w) - 1.02) * r, -.02 - y), y - .92)
    groove(t, rim_, .012, on=out_)
    groove(t, y - .45, .010, on=hood)
    for q in range(5):                                                                       # slits in the flank
        s_ = t.soft(rbox((np.abs(w) - 1.62) * .52, y - .22 - q * .115, .30, .060, .02))
        t.paint('#04070e', s_ * out_).raise_(-.010, s_ * out_)
        t.paint(CYAN_LO, t.soft(rbox((np.abs(w) - 1.62) * .52, y - .22 - q * .115, .22, .020, .008)) * out_)
    for q in np.radians(np.arange(0, 360, 30)):
        bolts(t, (np.angle(np.exp(1j * (w - q)))) * r, y + .10, .020, out_)
    mark(t, -x, -(y - .66), .30, hood * smoothstep(t.n[:, 2], .5, .7), hot=False)


g = lathe_y([(-.34, 0), (-.34, .30), (-.30, .36), (-.20, .40), (-.16, .47), (-.04, .49), (.00, .52), (.40, .545), (.90, .52), (.95, .47), (1.02, .44), (1.06, .38), (1.06, 0)], 64)
m.put(PLAIN(g), 'gun', art=drum)
RC = (0, 1.42, Z)
m.bone('fx_sun', RC, A(*RC) + A(0, .2, 0), 'gun'); m.links['fx_sun'] = None
m.add(egg(.335, RC, 32, 20).use(LIGHT).paint('#dffbff'), 'fx_sun')
h = egg(.47, RC, 28, 16); h.paint(CYAN); h.col[:, 3] = .17
m.add(h.use('fx'), 'fx_sun')


def cage(t):
    steel(t, [(-1, '#0a0f1a'), (0, '#1a2536'), (.6, '#3b4f6c'), (1, '#8197b4')])
    q = np.linalg.norm(np.stack([t.wx - RC[0], t.wy - RC[1], t.wz - RC[2]], 1), axis=1)
    t.paint('#7fe6fb', t.soft(.455 - q, .02) * .85)                                          # lit from inside


for i in range(8):                                                                          # eight ribs round the reactor
    a = TAU * (i + .5) / 8
    d = A(np.sin(a), 0, np.cos(a))
    g = wing([A(0, .98, Z) + d * .40, A(0, 1.16, Z) + d * .50, A(*RC) + d * .545, A(0, 1.68, Z) + d * .50, A(0, 1.88, Z) + d * .38],
             [(.062, .062)] * 5, [.075, .085, .09, .085, .075], up=tuple(d), along=tuple(np.cross((0, 1, 0), d)), tip=0, N=22, K=7)
    m.put(PLAIN(g), 'gun', art=cage)


def tail(t):
    y, z, x = t.wy, t.wz - Z, t.wx
    r, w = np.hypot(x, z), np.arctan2(x, z)
    steel(t)
    out_ = smoothstep(np.abs(t.n[:, 1]), .75, .5)
    groove(t, y - 2.02, .012, on=out_)
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.045 - np.abs(y - 2.12)) * out_)
    for q in np.radians(np.arange(15, 360, 30)):
        bolts(t, np.angle(np.exp(1j * (w - q))) * r, y - 1.92, .018, out_)
    for q in range(3):                                                                       # rings of light in the nozzle
        t.paint(CYAN if q else CYAN_HI, t.soft(.014 - np.abs(r - .09 - .085 * q)) * t.soft(y - 2.20))


g = lathe_y([(1.80, 0), (1.80, .36), (1.84, .42), (2.00, .43), (2.22, .37), (2.36, .36), (2.44, .39), (2.46, .36), (2.40, .30), (2.26, .22), (2.24, 0)], 56)
m.put(PLAIN(g), 'gun', art=tail)

# ================================================================ the gyro ring, held by three struts that carry it round the drum
GR = 1.18


def gyro(t):
    w, r, y = np.arctan2(t.wx, t.wz - Z), np.hypot(t.wx, t.wz - Z), t.wy - .10
    q = (r - GR) / .085
    t.paint(t.ramp(t.n[:, 2] * .55 + t.n[:, 1] * -.35, STEEL)); t.shade(.4, t.hollow, '#0a1c4a')
    out_ = t.soft((r - GR - .045), .01)
    seg_ = np.abs((w / TAU * 12 + .5) % 1 - .5) / 12 * TAU * r
    groove(t, seg_, .012)
    face = smoothstep(np.abs(t.n[:, 1]), .6, .85)
    k = np.floor(w / TAU * 12 + .5) % 12
    iv = (k % 4 == 0) * 1.
    t.paint(t.ramp(t.n[:, 2] * .6 - t.n[:, 1] * .4, IVORY), iv * t.soft(seg_ - .018))
    t.paint('#050912', t.soft(.030 - np.abs(r - GR)) * face * (1 - iv) * t.soft(seg_ - .06)).paint(CYAN, t.soft(.013 - np.abs(r - GR)) * face * (1 - iv) * t.soft(seg_ - .075))
    t.paint(CYAN, t.soft(.012 - np.abs(y)) * out_ * (1 - iv) * t.soft(seg_ - .05))
    for d in (-.12, .12):
        bolts(t, np.angle(np.exp(1j * (w - np.round(w / TAU * 12) / 12 * TAU))) * r - d, r - GR, .018, face * iv)


sec = [(-.085, -.075), (-.06, -.115), (.05, -.115), (.095, -.07), (.095, .07), (.05, .115), (-.06, .115), (-.085, .075)]
g = ring(GR, 0, 108, section=[(a, b) for a, b in sec], sharp=30).rot(90).move(0, .10, Z)
m.put(PLAIN(g), 'gyro', art=gyro)


def strut(t):
    steel(t, [(-1, '#0a0f1a'), (0, '#1a2536'), (.6, '#3b4f6c'), (1, '#8197b4')])
    r = np.hypot(t.wx, t.wz - Z)
    for q in (.66, .98):
        t.paint(CYAN, t.soft(.010 - np.abs(r - q)))


for a in np.radians((0, 120, 240)):
    d = A(np.sin(a), 0, np.cos(a))
    g = wing([A(0, .12, Z) + d * .46, A(0, .12, Z) + d * .80, A(0, .10, Z) + d * 1.11], [(.15, .15), (.075, .075), (.12, .12)], [.13, .085, .11], up=(0, 1, 0), along=tuple(np.cross((0, 1, 0), d)), tip=0, N=16, K=8)
    m.put(PLAIN(g), 'gyro', art=strut)

# ================================================================ four radiators, swept back like the fins of a dart
def fin(t):
    L = 2.05
    s_, c_ = t.x, t.y
    steel(t)
    f0, b0 = -.36 + .10 * s_ / L, .44 - .16 * s_ / L
    ins = t.soft(s_ - .30) * t.soft(1.74 - s_) * t.soft(c_ - f0 - .13) * t.soft(b0 - .06 - c_)
    t.paint('#060d1c', ins)
    bars = t.soft(.030 - np.abs(((c_ - f0) / .095) % 1 - .5) * .095)
    glow_ = np.clip(1.1 - s_ / 1.9, .1, 1)[:, None]
    lit = rgb(CYAN) * glow_ + rgb('#0d3a63') * (1 - glow_)
    t.paint(lit.astype(np.float32), ins * bars).raise_(.004, ins * bars)
    for q in (.78, 1.26):
        t.paint('#1b2b44', t.soft(.024 - np.abs(s_ - q)) * ins); 
    e = t.soft(f0 + .045 - c_) * t.soft(s_ - .12)
    t.paint(t.ramp(t.n[:, 2], IVORY), e); groove(t, c_ - f0 - .055, .009, on=t.soft(s_ - .12))
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(s_ - 1.84)); t.paint(CYAN, t.soft(.010 - np.abs(s_ - 1.82)))


for k, up in (('u', 1), ('d', -1)):
    a, b = A(.44, 1.10, Z + up * .24), A(1.72, 2.05, Z + up * (1.18 if up > 0 else .92))
    d = unit(b - a)
    P_ = [a, a * .5 + b * .5, b]
    n_ = unit(np.cross(d, (0, 1, 0))); n_ = n_ if n_[2] > 0 else -n_
    g = wing(P_, [(.36, .44), (.31, .36), (.26, .28)], [.085, .062, .035], up=tuple(n_), along=(0, 1, 0), tip=.16, root=.04, N=26, K=14)
    m.put(PLAIN(g), f'fin{k}.L', True, fin)

# ================================================================ light of the shot
MZ = (0, -3.55, Z)
m.beam('lance', MZ, (0, -7.2, 1.55), .30, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
for i, y in enumerate((-1.46, -2.30, -3.08, -4.0)):
    m.halo(f'g{i}', (0, y, Z), .52 + .06 * i, parent='gun', c=CYAN, w=.09)
m.halo('hit0', (0, -6.6, 1.5), .95, c=CYAN, disc=.30)
m.halo('hit1', (0, -6.5, 1.5), 1.6, c=CYAN, w=.05, a=.6)
m.bubble((2.1, 3.4, 1.9), (0, -.8, Z))

# ================================================================ moves
m.stance({'rig': dict(rot=(5, 0, 0))})
spin = lambda a: {'gyro': (0, a, 0)}
fins = lambda a: {'finu.L': (0, -a, 0), 'finu.R': (0, a, 0), 'find.L': (0, a, 0), 'find.R': (0, -a, 0)}
recoil = lambda y: {'rail.L': dict(loc=(0, y, 0)), 'rail.R': dict(loc=(0, y, 0))}
m.play('idle', 120, {30: add_pose({'rig': dict(loc=(0, 0, .06), rot=(-1, 1.5, 1.5))}, spin(30), fins(2)), 60: add_pose({'rig': dict(loc=(0, 0, .02), rot=(0, 0, 0))}, spin(60)),
                     90: add_pose({'rig': dict(loc=(0, 0, .07), rot=(1, -1.5, -1.5))}, spin(90), fins(-2)), 120: spin(120)}, loop=True, light={30: 1.06, 60: .96, 90: 1.06})
rod = lambda k: {'fx_core': dict(scale=(k, 1, k))}                                          # it swells, it does not grow out of the muzzle
m.play('attack', 84, {
    12: add_pose({'rig': dict(loc=(0, .12, .06), rot=(-3, 0, 0))}, spin(80), fins(-10)), 24: add_pose({'rig': dict(loc=(0, .16, .10), rot=(-1, 0, 0))}, spin(250), fins(-18), rod(1.35)),
    32: add_pose({'rig': dict(loc=(0, .18, .10), rot=(-1, 0, 0))}, spin(400), fins(-20), rod(1.6)),
    35: add_pose({'rig': dict(loc=(0, .62, .14), rot=(-6, 0, 0))}, spin(455), fins(12), recoil(.38)), 40: add_pose({'rig': dict(loc=(0, .60, .13), rot=(-5, 0, 0))}, spin(520), fins(10), recoil(.34), rod(.7)),
    54: add_pose({'rig': dict(loc=(0, .24, .05), rot=(-1, 0, 0))}, spin(640), fins(3), recoil(.06), rod(.9)), 68: add_pose({'rig': dict(loc=(0, .03, .0))}, spin(705), recoil(0)), 84: spin(720)},
    fxk={'g0': {14: 0, 20: 1, 30: .9, 35: 1.2, 41: 0}, 'g1': {18: 0, 24: 1, 31: .9, 36: 1.2, 42: 0}, 'g2': {22: 0, 28: 1, 32: .9, 37: 1.2, 43: 0}, 'g3': {30: 0, 35: 1.3, 40: 1.7, 46: 0},
         'lance': {32: 0, 35: (1, 1, 1), 42: (.85, 1, .85), 50: (.02, 1, .02), 51: 0}, 'hit0': {34: 0, 39: 1, 49: 1.2, 57: 0}, 'hit1': {36: 0, 46: 1, 57: 1.15, 64: 0}}, light={24: 1.35, 32: 1.6, 38: .7, 54: .9}, hit=36)
m.play('defend', 64, {10: add_pose({'rig': dict(loc=(0, .15, -.10), rot=(0, 0, 34))}, spin(60), fins(24), recoil(.30)), 44: add_pose({'rig': dict(loc=(0, .15, -.10), rot=(0, 0, 34))}, spin(260), fins(24), recoil(.30)), 64: spin(360)},
       fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 44: 1., 52: 0}}, guard=(9, 45))
m.play('summon', 66, {0: add_pose({'rig': dict(loc=(0, 5.2, 2.6), rot=(18, 0, 0))}, fins(38), recoil(.55), spin(-360)), 24: add_pose({'rig': dict(loc=(0, 1.0, .55), rot=(8, 0, 0))}, fins(38), recoil(.55), spin(-150)),
                      34: add_pose({'rig': dict(loc=(0, -.10, .02), rot=(-3, 0, 0))}, fins(20), recoil(.50), spin(-90)), 46: add_pose({'rig': dict(loc=(0, .02, .05))}, fins(-4), recoil(-.04), spin(-30)), 56: add_pose(fins(1), recoil(0), spin(-8))}, light={0: .5, 34: .7, 48: 1.3})
down = {'rig': dict(loc=(0, .1, -1.02), rot=(3, 9, 0))}
m.play('defeat', 48, {0: {}, 9: add_pose({'rig': dict(loc=(0, 0, .10), rot=(-3, 0, 0))}, spin(60)), 18: add_pose({'rig': dict(loc=(0, .05, -.10), rot=(4, 4, 0))}, spin(110), fins(8)), 29: add_pose(down, spin(130), fins(16)), 33: add_pose({'rig': dict(loc=(0, 0, .05))}, down, spin(132), fins(12)), 38: add_pose(down, spin(133), fins(16)), 48: add_pose(down, spin(133), fins(16))},
       light={9: 1.1, 20: 0, 48: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='attack', frame=26, yaw=44, pitch=20, zoom=1.02, fov=38))
