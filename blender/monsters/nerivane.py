"""Nerivane, Lancer of the Deep Court: a knight in fine scale and pearl whose hooded cloak is a living manta ray. Its leading edge is the opening of the
cloak, its wing tips hang before his hips, its tail trails on the floor. In battle it leaves his shoulders, and he rides it, a narwhal's horn for a lance.
The ray is one skin on a net of bones (see RAY); in every frame the net is laid anew: as a cloak, spread flat, or closed round him like a shell.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('nerivane', 'Nerivane, Lancer of the Deep Court', H=1.95, build=dict(mix=.62, wide=1.0, legs=1.08, jaw=.2, heads=7.7, arm=.97), attribute='WATER',
          type='Sea Knight', deck='Fish', role='small', accent='#6df3ff',
          lore='The Deep Court has never sent a herald, only a lancer, and has never had to send a second. Sailors who saw a great ray pass beneath the keel now lower their flags and wait to be judged.',
          level=4, atk=1900, defense=900, range='melee', reach=4.1)
m.budget = 120000
U, P = m.U, m.P
m.bone('glide', (0, 0, 0), (0, 0, .3), 'root')                            # carries him over the water; light and foam hang on the root and stay
m.bones['hips'] = (*m.bones['hips'][:2], 'glide')
B0, B1, B2, B3 = '#0a2358', '#1b57b4', '#3f86e2', '#9fd0ff'              # ocean blue, dark to light
W0, W1 = '#b9cbe4', '#f6faff'                                           # the belly of the ray, pearl, enamel
G0, G1, G2 = '#8a5a14', '#eab64a', '#ffe7a6'
T0, T1 = '#16325f', '#29508c'                                           # what lies under the plates: a middle blue, never black
GL, GL1 = '#6df3ff', '#d9fdff'
IV = ('#a07f4c', '#f0e2c2', '#fffaf0')
V = lambda x, y, z: A(x, y, z) * U
deg_ = math.radians


def sq_(v, p):
    return np.sign(v) * np.abs(v) ** p


def pod(r, e=.55, seg=28, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq_(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq_(cos(a), e), r[1] * c * sq_(sin(a), e), np.full(seg, r[2] * sq_(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def turn_(prof, seg=32, res=2):
    return lathe([(r * U, z * U) for r, z in prof], seg, res, 180)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=6, section=None, sharp=180):
    return _ring(R, r, min(seg, 36), min(sides, 6), section, sharp)


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        Q, c_ = m.limb(limb + q_, np.full(n, t), a, off * U), m.limb(limb + q_, np.full(n, t), a, 0)
        mid = np.median(c_, 0)
        d_ = np.linalg.norm(Q - mid, axis=1)                             # a ray may meet the other leg: keep the ring on its own
        Q = mid + (Q - mid) * np.minimum(1, 1.15 * np.median(d_) / d_)[:, None]
        for _ in range(3):
            Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, flat_, True, None, col, 8, mat), limb + q_)




def strip(Q, N, w, col, mat='bone', bone=None, W=None, t=.018, sides=8, cup=0.0):
    """An open band of enamel or gold along points Q on a surface with normals N; w = half width in heads."""
    n = len(Q); k = np.linspace(0, 1, n)
    hw = np.broadcast_to(np.asarray(w, float), n) * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .10, .05, 1))
    g = sweep(Q, N, hw, t * U, cup, sides)
    if isinstance(col, (tuple, list)):
        g.col[:, :3] = ramp([(i / (len(col) - 1), c) for i, c in enumerate(col)], g.t)
    else:
        g.paint(col)
    g.sharp = 181
    if bone:
        return m.add(g.use(mat), bone)
    return m._put(g.use(mat), np.vstack([np.repeat(W, sides, 0), W[:1], W[-1:]]))


def pearl(p, r, bone=None, W=None, col=W1, seg=8):
    g = ball(r * U, seg, 5 if seg < 12 else 7).move(*p)
    g.col[:, :3] = mix('#c3b7dc', col, smoothstep(g.v[:, 2] - p[2], -r * U * .8, r * U * .5))
    g.sharp = 181
    return m.add(g.use('gem'), bone) if bone else m._put(g.use('gem'), np.tile(W, (len(g.v), 1)))


def lens(p, n, r, bone, col=GL, set_=G1, tall=1.0, up=UP):
    """A lit stone in a gold ring."""
    n = unit(n); up = up - n * (up @ n)
    m.add(turn_([(0, -.2 * r), (1.15 * r, -.2 * r), (1.32 * r, .05 * r), (1.20 * r, .32 * r), (1.0 * r, .28 * r), (.96 * r, .1 * r), (0, .1 * r)], 24).scale(1, tall, 1).aim(p, n, up).paint(set_).use('metal'), bone)
    g = turn_([(0, .06 * r), (.98 * r, .08 * r), (.80 * r, .36 * r), (.42 * r, .52 * r), (0, .56 * r)], 22).scale(1, tall, 1)
    g.col[:, :3] = mix('#ffffff', col, smoothstep(np.hypot(g.v[:, 0], g.v[:, 1] / tall) / (r * U), .1, .85))
    m.add(g.aim(p, n, up).use('glow:' + col), bone)


# ---------------------------------------------------------------- under everything: a middle blue suit; over it, row on row, fine scales
m.hands(left=38, right=232, spread=.2)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
front = lambda c: smoothstep(-c.y, -4, 6)
m.shell(lambda c: lo(c.headless, 139.8 - c.z, (1.02 - c.sh) * 37), .012, (T0, T1), None, mat='skin', relax=2)


def scale_(p, n, d, L, w, c0, c1):
    """One small scale: a shield with a round lower edge that stands off a little at its tip. 14 triangles."""
    s = np.cross(d, n)
    f = [(-.5, 0), (0, -.06), (.5, 0), (.52, .45), (.30, .85), (0, 1.0), (-.30, .85), (-.52, .45)]
    v = [p + s * x * w + d * y * L + n * (.006 + .034 * y * (1 - 1.5 * x * x)) * U for x, y in f] + [p + d * .45 * L + n * .042 * U]
    c = [mix(c0, c1, smoothstep(y, .1, 1.0)) for _, y in f] + [mix(c0, c1, .35)]
    return np.array(v), [(i, (i + 1) % 8, 8) for i in range(8)], np.array(c)


def scales(rows, bone=None):
    """rows = [[(point, normal, weights, down direction, length, width, colours), ...], ...]"""
    V_, F_, C_, W_, k = [], [], [], [], 0
    for r in rows:
        for p, n, w, d, L, wd, (c0, c1) in r:
            v, f, c = scale_(p, n, unit(d - n * (d @ n)), L, wd, c0, c1)
            V_.append(v); C_.append(c); F_ += [tuple(k + i for i in q) for q in f]; k += len(v)
            if bone is None:
                W_.append(np.tile(w, (len(v), 1)))
    g = Geo(np.vstack(V_), F_, None, 'bone', 181)
    g.col[:, :3] = np.vstack(C_)
    if (g.normals()[8] @ (rows[0][0][1])) < 0:
        g.f = [q[::-1] for q in g.f]
    if bone:
        m.add(g, bone)
    else:
        m._put(g, np.vstack(W_))


rows = []
for i, z in enumerate(np.linspace(113.0, 93.0, 11)):                      # the shirt of scales round the trunk
    n_ = 26
    row = []
    for j in range(n_):
        a = 2 * pi * (j + .5 * (i % 2)) / n_
        y0 = np.interp(z / 100, [.80, .90, 1.03, 1.13, 1.25, 1.375], [m.J['hips'][1], m.J['hips'][1], m.J['waist'][1], m.J['chest'][1], m.J['chest'][1], m.J['neck'][1]])
        dr = A(sin(a), -cos(a), 0)
        h = m._ray(A(0, y0, z / 100) + dr * .5, -dr, 'trunk')
        if h is None or z > 111.0 - 5.0 * np.exp(-(h[0][0] / U * 22.16 / 5.5) ** 2) * (cos(a) > 0) + 1.5:
            continue
        gold = (i % 5 == 2 and j % 2 == 0)
        row.append((h[0] + h[1] * .022 * U, h[1], h[2], -UP, .24 * U, .215 * U * (.86 + .14 * abs(cos(a * 1))), (B1, G2) if gold else (B0, B2)))
    if row:
        rows.append(row)
scales(rows)
for q in (1, -1):                                                        # and down the front and side of each thigh, and round the upper arms
    n = '.L' if q > 0 else '.R'
    for limb, t0, t1, nr, na, span, L, w_ in (('thigh', .20, .86, 11, 11, 4.4, .25, .22), ('upper', .30, .92, 8, 9, 5.0, .20, .165)):
        rows = []
        dn = unit(P[m.LIMB[limb][1]] - P[m.LIMB[limb][0]]) * [q, 1, 1]
        for i, t in enumerate(np.linspace(t0, t1, nr)):
            aa = np.linspace(-span / 2, span / 2, na) + (span / na / 2) * (i % 2) - (.35 if limb == 'thigh' else 1.2)
            Q = m.limb(limb + n, np.full(na, t), aa, .020 * U); C_ = m.limb(limb + n, np.full(na, t), aa, 0)
            rows.append([(Q[j], unit(Q[j] - C_[j] + 1e-9), None, dn, L * U, w_ * U, (B0, B2) if (i * 3 + j) % 7 else (B1, B3)) for j in range(na)])
        scales(rows, limb + n)

# ---- the cuirass: pearl enamel, a gold rim, the ray in gold wire on it
low_ = lambda c: 111.5 - 5.5 * np.exp(-(c.ax / 5.5) ** 2) * front(c) + .10 * c.ax
top_ = lambda c: 133.6 - c.z - .10 * np.maximum(c.ax - 7, 0) ** 1.35
m.shell(lambda c: lo(c.z - low_(c), top_(c), c.trunk + .5), .105, lambda c: ramp([(0, W0), (.45, W1), (1, W1)], (c.z - 106) / 24), G1, mat='bone', trim_r=.016, relax=14)
yk = lambda c: 124.6 + .62 * np.maximum(c.ax - 1.5, 0)
m.shell(lambda c: lo(c.z - yk(c), top_(c) + .3, c.trunk + .5, -c.y + 2), .135, (B1, B2), G1, mat='bone', trim_r=.012, relax=8, hides=False, sink=.05)


def wire(pts, r=.020, col=G1, off=.112, mirror=True, taper=.35):
    """Gold wire on the breast through (x, z) in centimetres, open, thin at both ends."""
    q = spline(np.array([(x, 0, z) for x, z in pts], float), 7)
    for sx in ((1, -1) if mirror else (1,)):
        h = [m.spot(sx * x, z) for x, _, z in q]; h = [x for x in h if x is not None]
        Q, N, W = (np.array([x[i] for x in h]) for i in range(3))
        k = np.linspace(0, 1, len(Q))
        g = cord(Q + N * off * U, N, r * U * (taper + (1 - taper) * sin(pi * np.clip(k, .02, .98)) ** .6), .7, False, W, col, 8)
        g.sharp = 181
        m._put(g, g.cordw)


wire([(.3, 121.6), (2.6, 121.9), (5.6, 120.2), (8.6, 121.8), (10.6, 119.4)])      # wings of the sign
wire([(10.4, 119.2), (7.6, 117.6), (4.4, 117.4), (1.6, 115.0), (.3, 111.0)])
wire([(.9, 122.0), (1.3, 123.6), (.7, 124.8)], .016)                       # its two horns
wire([(0, 111.0), (.5, 109.6), (-.4, 108.2), (.2, 107.0)], .013, mirror=False)      # its tail
p, nn, w = m.spot(0, 119.0)
lens(p + nn * .108 * U, nn, .085, 'chest', tall=1.25)
for x, z in ((3.4, 119.4), (5.6, 118.9), (7.7, 119.6)):
    for sx in (1, -1):
        h = m.spot(sx * x, z)
        pearl(h[0] + h[1] * .116 * U, .034, W=h[2])

# ---- collar: a gorget of three plates
m.gorget((B1, B2), 2, high=141.0, point=3.0, trim=G1)

# ---------------------------------------------------------------- the helmet, seen when the ray lifts: pearl and blue, one long slit of light
HS = _helm_shape(m, keel=.115, muzzle=.105, wide=.90, brow=.030, top=.525, jaw=.17)
F = Form(m, HS, 88, 50)
HC = m.HC
sl = lambda c: 151.0 + .16 * c.ax                                        # the slit
hw = lambda c: 1.25 * smoothstep(c.aa, 1.42, .95) + .55 * np.exp(-((c.ax - 4.8) / 2.4) ** 2)
F.shell(lambda c: hw(c) + 1.2 - np.abs(c.z - sl(c)), .018, (T0, T0), None, mat='bone', relax=1)
F.shell(lambda c: lo(c.z - sl(c) - hw(c), c.z - 140.8), .062, lambda c: ramp([(0, B0), (.4, B1), (1, B2)], (c.z - 149) / 14), G1, mat='bone', trim_r=.013, relax=3)
F.shell(lambda c: lo(sl(c) - hw(c) - c.z, c.z - 140.4 + .15 * c.ax), .058, lambda c: ramp([(0, W0), (.6, W1), (1, W1)], (c.z - 140) / 10), G1, mat='bone', trim_r=.013, relax=3)
F.shell(lambda c: lo(1.75 * np.clip((c.z - 146.6) / 8.5, 0, 1) ** .75 - c.ax, hi(c.z - 146.8, (c.aa - 2.4) * 9)), .096, (W0, W1), G1, mat='bone', trim_r=.010, relax=3, hides=False, sink=.05)


def on_helm(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        o_ = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            o_[i] = h[0] + h[1] * lift * U
        return o_
    return f


for i, (y, z, L, tilt) in enumerate(((-.30, .40, .50, .20), (-.10, .52, .62, .10), (.12, .50, .66, -.12), (.32, .36, .60, -.42))):      # a crest of four fins, low enough for the hood
    g = petal(HC + V(0, y, z - .06), unit(A(0, 1, .55 + tilt)), A(1, 0, 0), L * U, .24 * U, 16, bud(14, .55, .45, .30), .045 * U, 0, 14, 0, .02 * U)
    g.col[:, :3] = ramp([(0, B0), (.5, B2), (.85, B3), (1, W1)], g.t); g.sharp = 181
    m.add(g.use('bone'), 'head')
for q, n in ((1, '.L'), (-1, '.R')):
    for i, (z, L, up_) in enumerate(((.10, .66, .52), (-.03, .58, .20), (-.16, .46, -.12))):      # three fins swept back from each temple
        d = unit(A(q * .30, 1, up_))
        g = petal(HC + V(q * .40, .02, z), d, unit(A(q, -.30, 0)), L * U, .17 * U, 8, bud(12, .5, .5, .35), .040 * U, -.2, 12, 0, .015 * U)
        g.col[:, :3] = ramp([(0, G1), (.12, W1), (.6, W1), (1, B2)], g.t); g.sharp = 181
        m.add(g.use('bone'), 'head')
    ez, ex = m.H - U + (151.75 - 142) / 22.16 * U, q * .200 * U
    c = on_helm(.03)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    e1, e2 = cos(t) * .165, np.where(sin(t) > 0, .7, 1.0) * sin(t) * .044 * (1 - .40 * cos(t))
    g = flat(np.stack([ex + q * e1 * U, ez + (e2 + .17 * e1) * U], 1), .008 * U, .006 * U, 5)
    k = np.hypot((g.v[:, 0] - ex) / (.165 * U), (g.v[:, 2] - ez - .17 * q * (g.v[:, 0] - ex)) / (.040 * U))
    g.col[:, :3] = mix('#ffffff', GL, smoothstep(k, .25, .95))
    m.add(onto(g, on_helm(.074), 0).use('glow:' + GL), 'eye' + n)
    for i in range(3):                                                   # breathing slots, like gills
        Q = [F.spot(q * (2.9 + 1.2 * i + .35 * k_), 145.6 + .30 * i + 1.15 * k_) for k_ in np.linspace(-1, 1, 6)]
        Q = [a for a in Q if a is not None]
        if len(Q) < 4:
            continue
        strip(np.array([a[0] + a[1] * .070 * U for a in Q]), np.array([a[1] for a in Q]), .022, T0, 'bone', 'head', t=.010, sides=8)
    o, e = HC + V(q * .440, .05, -.02), unit(A(q, .02, .05))
    m.add(turn_([(0, -.04), (.125, -.04), (.145, .0), (.12, .045), (.085, .035), (0, .03)]).aim(o, e, UP).paint(G1).use('metal'), 'head')
    pearl(o + e * .035 * U, .062, 'head', seg=14)

# ---------------------------------------------------------------- hips: strings of pearls, a shell clasp, plates and a long tabard
m.belt(99.5, .15, .070, B0, G1, thick=.036, mat='skin')


def pearls(z0, tilt, sag, n, r, off):
    """A string of pearls round the hips that hangs lower on one side."""
    a = np.linspace(-pi, pi, n, endpoint=False)
    z = z0 - tilt * sin(a) - sag * (.5 + .5 * cos(a * 3 + .6))
    for i in range(n):
        dr = A(sin(a[i]), -cos(a[i]), 0)
        h = m._ray(A(0, m.J['hips'][1], z[i] / 100) + dr * .5, -dr, 'trunk')
        if h is not None:
            big = i % 6 == 0
            p = h[0] + unit(h[1] * [1, 1, .2]) * off * U
            pearl(p, r * (1.45 if big else 1), 'hips', col=W1 if not big else '#fff3dc')
            if big:
                m.add(ring(r * 1.5 * U, r * .32 * U, 12, 5).aim(p, unit(np.cross(UP, dr)), UP).paint(G1).use('metal'), 'hips')


pearls(96.4, 2.6, 1.0, 27, .052, .150)
pearls(93.2, -3.2, 1.6, 27, .046, .185)
o = m.torso(np.zeros(1), 99.0, np.array([.120 * U]))[0]
for i in range(9):                                                       # the clasp: an open shell
    b0 = deg_(-68 + 17 * i)
    d = UP * cos(b0) * -1 + A(1, 0, 0) * sin(b0)
    g = petal(o + UP * .07 * U, d, FRONT, (.27 - .05 * abs(sin(b0))) * U, .115 * U, 0, bud(8, .1, .35, .7), .040 * U, -.3, 10)
    g.col[:, :3] = ramp([(0, G1), (.4, W1), (1, G2)], g.t)
    m.add(g.use('metal'), 'hips')
lens(o + V(0, -.030, .080), FRONT, .070, 'hips')
m.panel(0, 97.0, 2.55, .74, (B0, B1), trim=G1, inside=T1, off=.150, tip=.80, thick=.030)
pb = [f'pn{len(m._sk) - 1}x0', f'pn{len(m._sk) - 1}x0b']
b0_, b1_, b2_ = m.bones[pb[0]][0], m.bones[pb[0]][1], m.bones[pb[1]][1]
for i, (k, s_) in enumerate(((.34, 1.0), (.62, .85), (.90, .70))):           # the sign of the ray, three times, smaller and smaller
    c = b0_ + (b1_ - b0_) * k * 1.9 if k < .5 else b1_ + (b2_ - b1_) * (k - .5) * 1.35
    c = c + V(0, -.045, 0)
    for sx in (1, -1):
        Q = spline(np.array([c + V(0, 0, .05) * s_, c + V(sx * .10, 0, .075) * s_, c + V(sx * .225, .006, -.045) * s_, c + V(sx * .09, 0, -.03) * s_, c + V(0, 0, -.13) * s_]), 5)
        k_ = np.linspace(0, 1, len(Q))
        g = cord(Q, np.tile(FRONT, (len(Q), 1)), .016 * U * (.4 + .6 * sin(pi * k_)), .7, False, None, G1, 8); g.sharp = 181
        m.add(g, pb[0] if k < .5 else pb[1])
for q in (1, -1):                                                        # three plates over each hip, blue on pearl, each with a gold lip
    n = 'thigh.L' if q > 0 else 'thigh.R'
    for a_, L, w_, sp, cols, o_ in ((.80, 1.02, .60, .22, (W0, W1, W1), .15), (1.42, 1.22, .66, .24, (B0, B1, B2), .19), (2.10, 1.10, .62, .24, (W0, W1, W1), .15)):
        o = m.torso(np.array([q * a_]), 96.0, np.array([o_ * U]))[0]
        r_ = unit(A(q * sin(a_), -cos(a_), 0))
        g = petal(o, -UP + r_ * sp, r_, L * U, w_ * U, 14, bud(18, .55, .75, .50), .060 * U, -.30, 20, 0, .030 * U)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t)
        g.tint(G1, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .86, 1)), .84, .90))
        g.sharp = 181
        m.add(g.use('bone'), n)
        pearl(o + (-UP + r_ * sp) * .16 * U + r_ * .055 * U, .050, n, seg=12)

# ---------------------------------------------------------------- shoulders, arms: overlapping lames, a long guard with a fin
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    m.pauldron(q, .42, (B0, B2) if q > 0 else (B0, B2), 2, G1, flat=.80)
m.shell(lambda c: lo((c.fo - .14) * 24, (.98 - c.fo) * 24, c.arm), .050, lambda c: ramp([(0, B2), (1, B0)], c.fo), G1, mat='bone', trim_r=.014, relax=8, lift=lambda c: .045 * smoothstep(c.fo, .60, .10))
m.shell(lambda c: lo((c.fo - .86) * 24, (1.12 - c.fo) * 24, hi(c.arm, c.hand)), .030, (W0, W1), G1, mat='skin', trim_r=.010)
m.shell(lambda c: lo((c.up - .88) * 29, (.16 - c.fo) * 24 + 40 * (c.up < .9), c.arm), .052, (W0, W1), None, mat='bone', relax=5)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    E_, W_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_); p_ = unit(A(q * .8, .6, 0) - d * (A(q * .8, .6, 0) @ d))
    for i, (t, L) in enumerate(((.60, .82), (.42, .66), (.26, .46))):      # a fin of three rays along the outside
        g = petal(E_ + (W_ - E_) * t + p_ * .10 * U, -d + p_ * .75, unit(np.cross(d, p_)), L * U, .24 * U, 10, bud(14, .70, .55, .42), .040 * U, 0, 14, 0, .02 * U)
        g.col[:, :3] = ramp([(0, B0), (.5, B2), (1, W1)], g.t)
        g.sharp = 181
        m.add(g.use('bone'), 'fore' + n)
    o = m.limb('fore' + n, np.array([.52]), np.array([-.5]), np.array([.085 * U]))[0]; c_ = m.limb('fore' + n, np.array([.52]), np.array([-.5]), 0)[0]
    lens(o, unit(o - c_), .052, 'fore' + n, up=d, tall=1.4)

# ---------------------------------------------------------------- legs: long greaves with a calf fin, knees like shells, pointed boots
m.shell(lambda c: lo((c.sh - .10) * 37 + 4.0 * leg_out(c), (.95 - c.sh) * 37, c.leg), .056, lambda c: ramp([(0, W1), (.55, W1), (1, W0)], c.sh), G1, mat='bone', trim_r=.015, relax=8, lift=lambda c: .030 * smoothstep(c.sh, .6, .1))
m.shoes(B1, G1, shaft=.62, trim=G1)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    kc = m.limb('shin' + n, np.array([.0]), np.array([0.]), np.array([.050 * U]))[0]
    kz = unit(FRONT + UP * .10)
    for i in range(7):                                                   # a scallop over the knee
        b0 = deg_(-72 + 24 * i)
        d = UP * cos(b0) + A(1, 0, 0) * sin(b0)
        g = petal(kc - UP * .10 * U + FRONT * .035 * U, d + FRONT * .10, FRONT, (.40 - .07 * abs(sin(b0))) * U, .185 * U, 18, bud(10, .1, .35, .70), .055 * U, -.34, 10)
        g.col[:, :3] = ramp([(0, B0), (.55, B2), (.86, B3), (1, W1)], g.t)
        m.add(g.use('bone'), 'shin' + n)
    pearl(kc - UP * .10 * U + FRONT * .085 * U, .070, 'shin' + n, seg=14)
    an = P['ankle'] * [q, 1, 1]
    dn = unit(P['ankle'] - P['knee']) * [q, 1, 1]
    for aa, col, w_ in ((0, B1, .055), (.42, G1, .014), (-.42, G1, .014)):      # a blue keel down the greave between two gold lines
        t_ = np.linspace(.22, .86, 14)
        Q = m.limb('shin' + n, t_, aa * (1 - .5 * np.linspace(0, 1, 14)), (.076 + .024 * (1 - t_)) * U); C_ = m.limb('shin' + n, t_, aa * (1 - .5 * np.linspace(0, 1, 14)), 0)
        Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
        strip(Q, Q - C_, w_, col, 'bone' if col == B1 else 'metal', 'shin' + n, t=.026 if col == B1 else .014, sides=12 if col == B1 else 8)
    for t, w_, col in ((.27, .036, B1), (.80, .030, B1)):
        aa = np.linspace(.62, 2 * pi - .62, 30) - pi * 0
        Q = m.limb('shin' + n, np.full(30, t), aa, .070 * U); C_ = m.limb('shin' + n, np.full(30, t), aa, 0)
        strip(Q, Q - C_, w_, col, 'bone', 'shin' + n, t=.020)
        for dz in (-1, 1):
            strip(Q + dn * dz * w_ * 1.1 * U, Q - C_, .010, G1, 'metal', 'shin' + n, t=.016, sides=6)
    for i, (t, L) in enumerate(((.62, .60), (.44, .50), (.28, .36))):
        o = m.limb('shin' + n, np.array([t]), np.array([-2.5]), np.array([.05 * U]))[0]; c_ = m.limb('shin' + n, np.array([t]), np.array([-2.5]), 0)[0]
        r_ = unit(o - c_)
        g = petal(o - r_ * .04 * U, -dn + r_ * .70, unit(np.cross(dn, r_)), L * U, .20 * U, 10, bud(12, .70, .55, .42), .038 * U, 0, 12)
        g.col[:, :3] = ramp([(0, B0), (.5, B2), (1, W1)], g.t); g.sharp = 181
        m.add(g.use('bone'), 'shin' + n)

# ---------------------------------------------------------------- the lance: a narwhal's horn in gold, a shell for a guard
g_, ax_, pn_ = m.grip[-1]
side = np.cross(ax_, pn_)
Bt = lambda x, y, z: g_ + side * x * U + pn_ * y * U + ax_ * z * U
m.bone('lance', Bt(0, 0, .2), Bt(0, 0, 4), 'hand.R')
m.add(rod(np.array([Bt(0, 0, -2.10), Bt(0, 0, .30)]), .046 * U, 14).paint(B0).use('skin'), 'hand.R')
for z in np.linspace(-1.95, -.38, 6):                                    # rings along the shaft
    m.add(turn_([(.046, -.05), (.066, -.035), (.072, 0), (.066, .035), (.046, .05)], 18).aim(Bt(0, 0, z), ax_, side).paint(G1).use('metal'), 'hand.R')
h = np.linspace(0, 1, 60)
m.add(cord(g_ + np.outer(.050 * U * cos(h * 34), side) + np.outer(.050 * U * sin(h * 34), pn_) + np.outer((-.26 + .46 * h) * U, ax_), np.outer(cos(h * 34), side) + np.outer(sin(h * 34), pn_), .009 * U, 1, False, None, G1, 6), 'hand.R')
m.add(turn_([(0, -.30), (.05, -.27), (.095, -.19), (.10, -.10), (.055, .0), (.05, .05)], 20).aim(Bt(0, 0, -2.12), ax_, side).paint(G1).use('metal'), 'hand.R')
pearl(Bt(0, 0, -2.44), .085, 'hand.R', seg=16)
for i in range(12):                                                      # the guard: a shell of twelve ribs that opens towards the hand
    b0 = 2 * pi * i / 12
    d = side * cos(b0) + pn_ * sin(b0)
    g = petal(Bt(0, 0, .72) + d * .05 * U, -ax_ * .80 + d * .62, d * .8 + ax_ * .62, .62 * U, .235 * U, -26, bud(10, .12, .30, .80), .045 * U, -.30, 10, 0, .012 * U)
    g.col[:, :3] = ramp([(0, G1), (.18, W1), (.62, B3), (.90, B1), (1, G1)], g.t)
    m.add(g.use('bone'), 'hand.R')
m.add(turn_([(.05, -.06), (.155, -.04), (.180, .04), (.150, .12), (.165, .18), (.120, .26), (.10, .30)], 28).aim(Bt(0, 0, .72), ax_, side).paint(G1).use('metal'), 'hand.R')
nz, ns = 86, 22                                                          # the horn itself: a round spindle with a broad groove that winds six times about it
z = np.linspace(0, 1, nz) ** .92
a = np.linspace(0, 2 * pi, ns, endpoint=False)
R_, sh = [], []
for q in z:
    rr = .142 * (1 - q) ** .80 + .006
    w_ = (a / (2 * pi) * 2 + q * 9.0) % 1
    gr = 1 - .24 * np.exp(-((w_ - .5) / .13) ** 2) + .05 * cos(2 * pi * w_)
    R_.append(Bt(0, 0, .95 + 4.75 * q) + np.outer(cos(a) * rr * gr * U, side) + np.outer(sin(a) * rr * gr * U, pn_)); sh.append(smoothstep(gr, .82, .98))
g = _stitch(R_, True, 180)
g.col[:nz * ns, :3] = ramp([(0, IV[0]), (.5, IV[1]), (1, IV[2])], np.concatenate(sh)); g.col[nz * ns:, :3] = rgb(IV[2])
g.sharp = 181
m.add(g.use('bone'), 'lance')
for z0, r_ in ((.98, .146), (2.10, .124)):
    m.add(turn_([(r_ - .01, -.06), (r_ + .022, -.045), (r_ + .03, 0), (r_ + .022, .045), (r_ - .01, .06)], 24).aim(Bt(0, 0, z0), ax_, side).paint(G1).use('metal'), 'lance')
TIP = Bt(0, 0, 5.7)

# ---------------------------------------------------------------- RAY. A net of 13 x 5 points: u across (-1 .. 1, tip to tip), v from the leading edge to the trailing edge
NU, NV = 13, 5
OFF = A(0, 5.0, 0)                                                       # where its skin is modelled: apart, so that it bakes no shade on him
S0 = np.array([                                                          # as a cloak, her left half, heads: [s 0, .25, .5, .75, 1][v 0 .. 1]
    [(0, -.78, 7.66), (0, -.06, 8.10), (0, .80, 6.95), (0, 1.12, 4.90), (0, 1.62, 2.35)],
    [(.56, -.56, 7.36), (.70, .02, 7.50), (.78, .72, 6.50), (.94, 1.10, 4.50), (1.05, 1.62, 1.75)],
    [(.62, -.60, 6.52), (1.30, -.16, 6.40), (1.72, .45, 5.20), (1.98, .88, 3.50), (2.12, 1.34, 1.30)],
    [(1.30, -.80, 5.55), (2.02, -.50, 5.10), (2.45, .02, 4.00), (2.78, .42, 2.75), (2.95, .80, 1.30)],
    [(2.75, -1.05, 2.45), (2.98, -.88, 2.08), (3.16, -.70, 1.74), (3.30, -.52, 1.42), (3.42, -.34, 1.12)]], float)
RIGHT = np.zeros((5, 5, 3))                                              # on the side of the lance the edge is thrown back over the shoulder
RIGHT[2, 0] = (.12, .22, .02); RIGHT[2, 1] = (.02, .12, .02)
RIGHT[3, 0] = (.44, .82, .02); RIGHT[3, 1] = (.10, .56, .02); RIGHT[3, 2] = (.0, .34, 0); RIGHT[3, 3] = (0, .20, 0)
RIGHT[4, :] = [(.02, 1.05, .10)] * 5


def cat(P_, n):
    """Catmull-Rom through the rows of P_ (k, ...) at n even places."""
    k = len(P_)
    Q = np.concatenate([[2 * P_[0] - P_[1]], P_, [2 * P_[-1] - P_[-2]]])
    t = np.linspace(0, k - 1, n); i = np.minimum(t.astype(int), k - 2); f = (t - i).reshape((-1,) + (1,) * (P_.ndim - 1))
    a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def full(L, R=None):
    """Both halves from one (heads -> metres): [u][v]."""
    R = L if R is None else R
    M = R[1:][::-1] * [-1, 1, 1]
    return np.concatenate([M, L]) * U


_c = lambda M: cat(M, 7)
DR = full(_c(S0), _c(S0 + RIGHT))                                                # the cloak, in the space of the body at rest


def frames(N):
    """Tangent frames of the net: x across, y back, z out of its upper side."""
    du = np.gradient(N, axis=0); dv = np.gradient(N, axis=1)
    x = du / (np.linalg.norm(du, axis=-1, keepdims=True) + 1e-9)
    z = np.cross(x, dv); z /= np.linalg.norm(z, axis=-1, keepdims=True) + 1e-9
    return np.stack([x, np.cross(z, x), z], -1)                          # columns


N0 = DR + OFF
R0 = frames(N0)


def area(N):
    """How much skin each point of the net stands for: the skin grows and shrinks with it."""
    du = np.gradient(N, axis=0); dv = np.gradient(N, axis=1)
    return np.linalg.norm(np.cross(du, dv), axis=-1) + 1e-6


AREA0 = area(N0)
for i in range(NU):
    for j in range(NV):
        m.bone(f'ray{i}_{j}', N0[i, j], N0[i, j] + R0[i, j][:, 2] * .10, 'root')


def hats(u, v):
    """Weights of points (u, v) on the net."""
    fu, fv = np.clip((np.asarray(u) + 1) / 2 * (NU - 1), 0, NU - 1), np.clip(np.asarray(v) * (NV - 1), 0, NV - 1)
    w = {}
    for i in range(NU):
        a_ = np.clip(1 - np.abs(fu - i), 0, 1); a_ = .5 * a_ + .5 * a_ * a_ * (3 - 2 * a_)
        if a_.max() < 1e-4:
            continue
        for j in range(NV):
            b_ = np.clip(1 - np.abs(fv - j), 0, 1); b_ = .5 * b_ + .5 * b_ * b_ * (3 - 2 * b_)
            k = a_ * b_
            if k.max() > 1e-4:
                w[f'ray{i}_{j}'] = k
    return w


MU, MV = 89, 29                                                         # the skin
uu, vv = np.linspace(-1, 1, MU), np.linspace(0, 1, MV)
SK = cat(np.swapaxes(cat(N0, MU), 0, 1), MV).swapaxes(0, 1)                  # MU x MV x 3
Nr = frames(SK)[..., 2]
UG, VG = np.meshgrid(uu, vv, indexing='ij')
SG = np.abs(UG)
SK = SK + Nr * ((.050 * cos(SG * pi * 6.2 + .4) * smoothstep(VG, .35, 1.0) * smoothstep(SG, .06, .30) * (1 - smoothstep(SG, .80, 1)))[..., None] * U)      # soft folds, the rays of the wing


def skin_at(u, v, o=0.0):
    """Points and normals on the finished skin (upper side + o heads outwards, belly for negative o)."""
    fu, fv = (np.asarray(u, float) + 1) / 2 * (MU - 1), np.asarray(v, float) * (MV - 1)
    i, j = np.clip(fu.astype(int), 0, MU - 2), np.clip(fv.astype(int), 0, MV - 2)
    a_, b_ = (fu - i)[..., None], (fv - j)[..., None]
    mixg = lambda G: G[i, j] * (1 - a_) * (1 - b_) + G[i + 1, j] * a_ * (1 - b_) + G[i, j + 1] * (1 - a_) * b_ + G[i + 1, j + 1] * a_ * b_
    p, n = mixg(SK), mixg(Nr); n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    return p + n * (np.asarray(o, float) * U)[..., None], n


TH = (.030 + .055 * np.exp(-(SG / .14) ** 2) * (1 - VG) + .040 * np.exp(-(VG / .07) ** 2)) * (1 - .55 * smoothstep(VG, .80, 1)) * (1 - .5 * smoothstep(SG, .85, 1))      # half thickness, heads
up_ = SK + Nr * TH[..., None] * U; dn_ = SK - Nr * TH[..., None] * U
# colours of the back: deep blue, paler towards the edges; the white shoulder marks of a manta; a fine pale border; rows of small lights
e_ = np.minimum(VG, 1 - VG)
back = ramp([(0, B0), (.35, B1), (.80, B1), (1, B2)], np.clip(.10 + .55 * SG + .30 * VG + .10 * cos(SG * pi * 6.2 + .4), 0, 1))
belly = ramp([(0, W1), (.7, W1), (1, W0)], np.clip(.25 + .5 * SG + .25 * VG, 0, 1))
edge = np.maximum(smoothstep(VG, .84, .96), smoothstep(SG, .80, .97)) * .85
belly = belly * (1 - edge[..., None]) + rgb(B2) * edge[..., None]
idx = np.arange(MU * MV).reshape(MU, MV); n1 = MU * MV
f = []
for i in range(MU - 1):
    for j in range(MV - 1):
        f.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
        f.append((n1 + idx[i, j], n1 + idx[i, j + 1], n1 + idx[i + 1, j + 1], n1 + idx[i + 1, j]))
bord = [idx[i, 0] for i in range(MU)] + [idx[MU - 1, j] for j in range(1, MV)] + [idx[i, MV - 1] for i in range(MU - 2, -1, -1)] + [idx[0, j] for j in range(MV - 2, 0, -1)]
for q in range(len(bord)):
    a_, b_ = bord[q], bord[(q + 1) % len(bord)]
    f.append((b_, a_, n1 + a_, n1 + b_))
g = Geo(np.vstack([up_.reshape(-1, 3), dn_.reshape(-1, 3)]), f, None, 'skin', 181)
if (g.normals()[idx[MU // 2, MV // 2]] @ Nr[MU // 2, MV // 2]) < 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = np.vstack([back.reshape(-1, 3), belly.reshape(-1, 3)])
g.w = ('map', {b: np.tile(w.ravel(), 2) for b, w in hats(UG, VG).items()}, 0)
m.add(g)


def ray_add(g, u, v):
    """A part that belongs to the ray: moves with the net at (u, v), one place or one for each point."""
    n = len(g.v)
    g.w = ('map', hats(np.broadcast_to(np.asarray(u, float), n), np.broadcast_to(np.asarray(v, float), n)), 0)
    return m.add(g)


def ray_line(u, v, w, col, mat, o, t=.012, sides=8):
    """An open line drawn on the skin of the ray."""
    u, v = np.asarray(u, float), np.asarray(v, float)
    p, n = skin_at(u, v, np.broadcast_to(o, len(u)))
    if np.min(o) < 0:
        n = -n
    k = np.linspace(0, 1, len(u))
    g = sweep(p, n, np.broadcast_to(w, len(u)) * U * np.sqrt(np.clip(np.minimum(k, 1 - k) / .08, .05, 1)), t * U, 0, sides)
    g.paint(col); g.sharp = 181
    ray_add(g.use(mat), np.concatenate([np.repeat(u, sides), [u[0], u[-1]]]), np.concatenate([np.repeat(v, sides), [v[0], v[-1]]]))


def thick_at(u, v):
    fu, fv = (np.asarray(u, float) + 1) / 2 * (MU - 1), np.asarray(v, float) * (MV - 1)
    i, j = np.clip(fu.astype(int), 0, MU - 2), np.clip(fv.astype(int), 0, MV - 2)
    a_, b_ = fu - i, fv - j
    return TH[i, j] * (1 - a_) * (1 - b_) + TH[i + 1, j] * a_ * (1 - b_) + TH[i, j + 1] * (1 - a_) * b_ + TH[i + 1, j + 1] * a_ * b_


def patch(u, v, col, side=1, o=.010, mat='skin'):
    """A field of colour with a clean border, laid on the back (side 1) or the belly (-1). u, v: grids (n, k)."""
    p, n = skin_at(u, v, side * (thick_at(u, v) + o))
    k0, k1 = u.shape
    f = [(i * k1 + j, (i + 1) * k1 + j, (i + 1) * k1 + j + 1, i * k1 + j + 1) for i in range(k0 - 1) for j in range(k1 - 1)]
    g = Geo(p.reshape(-1, 3), f, None, mat, 181)
    if (np.cross(p[k0 // 2, k1 // 2] - p[k0 // 2 - 1, k1 // 2], p[k0 // 2, k1 // 2] - p[k0 // 2, k1 // 2 - 1]) @ n[k0 // 2, k1 // 2]) * side < 0:
        g.f = [q[::-1] for q in g.f]
    g.col[:, :3] = col if np.ndim(col) == 2 else rgb(col)
    ray_add(g, u.ravel(), v.ravel())


rng = np.random.default_rng(11)
SPOTS = [(rng.uniform(.10, .60), rng.uniform(.36, .84), rng.uniform(.013, .030)) for _ in range(16)]
for sx in (1, -1):
    s, t = np.meshgrid(np.linspace(.07, .64, 34), np.linspace(-1, 1, 5), indexing='ij')      # the white shoulder marks of a manta
    v_ = .36 + .32 * np.maximum(s - .10, 0) ** .9 + t * .066 * np.sqrt(np.clip((s - .07) / .12, 0, 1)) * np.sqrt(np.clip((.64 - s) / .32, 0, 1))
    patch(sx * s, v_, W1)
    s = np.linspace(.02, .965, 120)                                       # a pale scalloped hem
    lo_, hi__ = .918 + .024 * np.abs(sin(s * pi * 15)), np.full(120, .985)
    patch(sx * np.stack([s, s, s], 1), np.stack([lo_, (lo_ + hi__) / 2, hi__], 1), B3)
    s = np.linspace(.20, .965, 90)
    hi__ = .118 - .022 * np.abs(sin(s * pi * 15)); lo_ = np.full(90, .034)
    patch(sx * np.stack([s, s, s], 1), np.stack([lo_, (lo_ + hi__) / 2, hi__], 1), B3)
    v_, t = np.meshgrid(np.linspace(.04, .985, 24), np.linspace(.945, .985, 3), indexing='ij'); patch(sx * t, v_, B3)
    for su, sv, sr in ((.36, .20, .030), (.50, .27, .024), (.63, .33, .020), (.75, .40, .016), (.25, .165, .018), (.70, .56, .018), (.80, .60, .013)):      # rings, like light through water
        a = np.linspace(0, 2 * pi, 19); rr = np.array([.62, 1.0])[:, None] * sr
        patch(sx * (su + rr * cos(a)), sv + rr * 1.2 * sin(a), B3)
    for i in range(9):                                                   # the rays of the wing: fine pale lines from the spine to the hem
        k = np.linspace(0, 1, 16); s1 = .13 + .092 * i
        u_, v_ = sx * s1 * (.50 + .50 * k ** .8), .52 + .36 * k + .10 * s1 * (1 - k)
        ray_line(u_, v_, .011 * (.4 + .6 * k), B2, 'skin', thick_at(u_, v_) + .004, .008, 4)
    for su, sv, sr in SPOTS:                                             # the spots on the belly, by which one ray is told from another
        a = np.linspace(0, 2 * pi, 19)
        rr = np.array([.02, 1.0])[:, None] * sr
        patch(sx * (su + rr * cos(a)), sv + rr * 1.35 * sin(a), B1, -1)


for sx in (1, -1):
    s = np.linspace(.10, .95, 34)
    ray_line(sx * s, .855 - .02 * s, .013, GL, 'glow:' + GL, .046)            # a line of cold light along the trailing edge of the back
    for i in range(5):                                                   # gills on the belly
        s, t = np.meshgrid(np.linspace(.05, .155 - .010 * i, 9), np.linspace(-1, 1, 3), indexing='ij')
        k = (s - .05) / (.105 - .010 * i)
        patch(sx * s, .215 + .042 * i + .10 * (s - .05) + t * .009 * np.sqrt(np.clip(4 * k * (1 - k), .01, 1)), T1, -1)
    for i, (s, v) in enumerate(((.16, .60), (.245, .655), (.33, .70), (.415, .735), (.50, .765), (.585, .79), (.67, .805))):      # lamps between mark and edge
        p, n = skin_at(np.array(sx * s), np.array(v), np.array(.040))
        r = (.052 - .0045 * i) * U
        g = turn_([(0, 0), (1, 0), (.9, .28), (.5, .48), (0, .54)], 14, 1).scale(r / U).aim(p, n, UP)
        k = np.linalg.norm(g.v - p, axis=1) / r
        g.col[:, :3] = mix('#ffffff', GL, smoothstep(k, .45, 1.0))
        ray_add(g.use('glow:' + GL), sx * s, v)
    # the horns of the ray: two lobes that roll forward beside the brow
    p, n = skin_at(np.array([sx * .10, sx * .135, sx * .17]), np.array([.015, .015, .02]), np.zeros(3))
    o = p[1]
    L_ = spline(np.array([o + V(0, .05, .02), o + V(sx * .15, -.10, .17), o + V(sx * .40, -.30, .36), o + V(sx * .56, -.50, .74), o + V(sx * .50, -.58, 1.14)]), 6)
    k = np.linspace(0, 1, len(L_))
    g = sweep(L_, A(sx * .55, 0, 1), .160 * U * np.sqrt(np.clip(1 - k ** 1.8, .004, 1)) * (.80 + .20 * sin(pi * k)), .082 * U * (1 - .7 * k), -.12, 16)
    g.col[:, :3] = ramp([(0, B1), (.55, B1), (1, B0)], g.t); g.tint(B2, (~g.top) * .8); g.tint(B3, smoothstep(np.abs(g.u), .84, .94)); g.tint(W1, (np.abs(g.t * 9 % 1 - .5) < .10) * (g.t > .45) * .9)
    g.sharp = 181
    ray_add(g.use('skin'), sx * .135, .02)
    p, n = skin_at(np.array(sx * .225), np.array(.075), np.array(.050))    # its eyes, small and old, in a gold ring
    e = unit(n + A(sx * .6, -.3, 0))
    g = turn_([(.10, -.012), (.122, -.012), (.125, .01), (.095, .05), (0, .05)], 22).aim(p, e, UP).paint(B0).use('bone'); ray_add(g, sx * .225, .075)
    g = ring(.095 * U, .016 * U, 24, 6).aim(p + e * .045 * U, e, UP).paint(G1).use('metal'); ray_add(g, sx * .225, .075)
    g = ball((.074 * U, .074 * U, .040 * U), 16, 8).aim(p + e * .048 * U, e, UP); k = np.linalg.norm(g.v - p - e * .048 * U, axis=1) / (.074 * U)
    g.col[:, :3] = mix('#ffffff', GL, smoothstep(k, .3, .9)); ray_add(g.use('glow:' + GL), sx * .225, .075)
for i, v in enumerate(np.linspace(.13, .90, 9)):                              # a ridge of pearls down its spine
    p, n = skin_at(np.array(0.), np.array(v), np.array(.075 - .02 * v))
    g = ball((.055 - .003 * i) * U, 12, 8).move(*(p + n * .015 * U)); g.col[:, :3] = mix('#c3b7dc', W1, smoothstep((g.v - p) @ n, -.02 * U, .05 * U)); g.sharp = 181
    ray_add(g.use('gem'), 0., v)
# the tail: a long whip on six bones of its own
NT = 7
TL = np.array([(0, 1.58, 2.50), (0, 1.86, 1.62), (0, 2.34, .82), (0, 3.02, .34), (0, 3.80, .22), (.15, 4.62, .26), (.10, 5.42, .30)]) * U
for i in range(NT):
    q = TL[min(i + 1, NT - 1)] - TL[max(i - 1, 0)]
    m.bone(f'tail{i}', TL[i] + OFF, TL[i] + OFF + unit(q) * .10, 'root')
Q = cat(TL + OFF, 49); k = np.linspace(0, 1, 49)
g = tube(Q, U * (.105 * (1 - k) ** 1.3 + .014), 12, 1, up=(1, 0, 0), sharp=181)
kk = np.array([k[np.argmin(((Q - v) ** 2).sum(1))] for v in g.v])
g.col[:, :3] = ramp([(0, B1), (.5, B0), (1, B2)], kk); g.tint(B3, (np.abs((kk * 16) % 1 - .5) < .16) * (kk > .12) * .9)
wt = np.clip(1 - np.abs(kk[:, None] * (NT - 1) - np.arange(NT)), 0, 1); wt = wt * wt * (3 - 2 * wt); wt /= wt.sum(1, keepdims=True)
g.w = ('map', {f'tail{i}': wt[:, i] for i in range(NT)}, 0)
m.add(g.use('skin'))


# ---- laying the net
ANCH = {}
for i in range(NU):
    for j in range(NV):
        s = abs(i - NU // 2) * 4 / (NU // 2)
        ANCH[i, j] = ('head', 'neck') if (s <= 1.4 and j <= 1) else ('neck', 'chest') if (s <= 1.4 and j == 2) else ('chest', 'chest') if j <= 2 else ('chest', 'hips')
LAGV = (0, 0, .30, .52, .68)


def flat_ray(flap=0.0, bank=0.0, ph=0.0, size=1.0, curl=0.0):
    """The ray spread flat, heading for -Y, its middle at the origin (metres)."""
    u = np.linspace(-1, 1, NU)[:, None]; v = np.linspace(0, 1, NV)[None]
    s = np.abs(u)
    lead, trail = -2.35 + 2.15 * s ** 1.55, 2.25 * (1 - s) ** 1.45 + .12
    y = lead * (1 - v) + trail * v
    x = 4.35 * np.sign(u) * s ** .94 * np.ones_like(v)
    z = .20 * np.exp(-(s / .22) ** 2) * (1 - .6 * v) + s ** 1.6 * (1.55 * flap + .35 * np.sin(ph - 1.6 * s - .8 * v)) + curl * s ** 2 - .18 * (1 - v) ** 3 * (1 - s)
    x = x * (1 - .10 * np.abs(flap) * s)
    N = np.stack([x + 0 * z, y + 0 * z, z + 0 * x], -1) * U * size
    c, d = math.cos(deg_(bank)), math.sin(deg_(bank))
    return np.stack([N[..., 0] * c + N[..., 2] * d, N[..., 1], -N[..., 0] * d + N[..., 2] * c], -1)


def tail_flat(ph=0.0, size=1.0):
    k = np.linspace(0, 1, NT)
    return np.stack([.35 * np.sin(ph - 3.2 * k) * k, 2.05 + 4.6 * k, .06 + .25 * np.sin(ph * 1.3 - 2.6 * k) * k], -1) * U * size


class Ray:
    """Lays the net in every frame. shapes(a, f) -> [(weight, points NU x NV x 3 in the world, tail NT x 3), ...]; what is missing to 1 is the cloak."""

    def __init__(s, L, shapes=None, loop=False, sway=1.0):
        s.L, s.shapes, s.loop, s.sway, s.y, s.t = L, shapes, loop, sway, None, None

    def cloak(s, a, f):
        N = np.zeros((NU, NV, 3))
        for (i, j), (b0, b1) in ANCH.items():
            x = DR[i, j]
            N[i, j] = (np.array(a.at(b0, x)) + np.array(a.at(b1, x))) / 2
        w = 2 * pi * f / s.L if s.loop else 2 * pi * f / 90
        for j in range(2, NV):                                           # a slow swell that runs from the shoulders to the hem
            u = np.linspace(-1, 1, NU)
            N[:, j, 1] += U * s.sway * (.028 * j) * (1 + np.sin(w - .7 * j + 1.3 * np.abs(u)))
            N[:, j, 0] += U * s.sway * (.016 * j) * np.sin(w - .7 * j + 2.0 * u)
        N[..., 2] = np.maximum(N[..., 2], .10 * U)
        # the cloth gives way to the legs
        for q in ('.L', '.R'):
            for nm, r in (('shin', .52), ('foot', .55)):
                k = np.array(a.at(nm + q, m.bones[nm + q][0]))
                for i in range(1, NU - 1):
                    for j in (3, 4):
                        d = N[i, j] - k
                        h = np.linalg.norm(d[:2])
                        near = math.exp(-(d[2] / (.9 * U)) ** 2)
                        if h < r * U:
                            N[i, j, :2] += (d[:2] / (h + 1e-6) * .3 + A(0, 1)) * (r * U - h) * near
        return N

    def cloak_tail(s, a, N, f):
        w = 2 * pi * f / s.L if s.loop else 2 * pi * f / 90
        k = np.arange(NT)[:, None]
        T = N[NU // 2, 4] + (TL - TL[0]) * [1, 1, 1] + np.stack([.05 * k[:, 0] * np.sin(w - .8 * k[:, 0]), 0 * k[:, 0], 0 * k[:, 0]], -1) * U
        T[:, 2] = np.maximum(T[:, 2], (.10 + .012 * k[:, 0]) * U)
        return T

    def __call__(s, a, f):
        C = s.cloak(a, f)
        CT = s.cloak_tail(a, C, f)
        sh = s.shapes(a, f) if s.shapes else []
        w = sum(q[0] for q in sh)
        if s.loop:
            s.y, s.t = C, CT
        else:
            if s.y is None:
                s.y, s.t = C.copy(), CT.copy()
            e = min(1, (s.L - f) / 10)                                   # heavy cloth follows late, and is home when the clip ends
            lag = np.array(LAGV)[None, :, None] * e * (1 - min(1, w))
            s.y = C * (1 - lag) + s.y * lag
            lt = np.linspace(.55, .82, NT)[:, None] * e * (1 - min(1, w))
            s.t = CT * (1 - lt) + s.t * lt
        N, T = s.y * (1 - w) + sum(q[0] * q[1] for q in sh), s.t * (1 - w) + sum(q[0] * q[2] for q in sh)
        if w > 1e-6:
            s.y, s.t = N, T
        N[..., 2] = np.maximum(N[..., 2], .09 * U); T = T.copy(); T[:, 2] = np.maximum(T[:, 2], .08 * U)
        R = frames(N); q = np.sqrt(area(N) / AREA0)[..., None].clip(.6, 1.8)
        for i in range(NU):
            for j in range(NV):
                a.put(f'ray{i}_{j}', N[i, j], Matrix(R[i, j] @ R0[i, j].T).to_quaternion(), (float(q[i, j, 0]),) * 3)
        for i in range(NT):
            d0 = TL[min(i + 1, NT - 1)] - TL[max(i - 1, 0)]; d1 = T[min(i + 1, NT - 1)] - T[max(i - 1, 0)]
            a.put(f'tail{i}', T[i], Vector(d0).rotation_difference(Vector(d1)))


# ---------------------------------------------------------------- posture. Lengths in heads of his own
SH = P['shoulder'][2] / U


def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    return dict(hips=dict(loc=tuple(A(*hips) * U), rot=rot), spine=spine, chest=chest, neck=neck, head=head)


def feet(p, L, R):
    """(x, y, height, yaw, heel lift) of each foot, heads and degrees; knees look where the toes look."""
    for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, 0, 0))
        w = deg_(yaw)
        m.place(p, n, A(x * U, y * U, P['ankle'][2] + z * U), k[0] if k else (sin(w), -cos(w), .25), W)
    return p


def lance(p, at, tip, palm=(1, -.3, 0), pole=(-.8, .6, -.6)):
    """The right hand at `at` (heads) with the horn pointing along tip."""
    return m.hold(p, -1, A(*at) * U, tip, palm, pole)


def left(p, at, pole=(.8, .5, -.8)):
    return m.place(p, 'arm.L', A(*at) * U, pole)


def ready(b=0.0):
    """At rest: the lance upright on the floor beside him, the weight on the left leg, the free hand open under the cloak."""
    p = body((.12, 0, -.05 + .012 * b), (1, -4, -14), (-3 - b, 3, 3), (-4 - 1.4 * b, 3, 7), (4, 0, 2), (5 + 1.2 * b, -2, 2 + 4 * b))
    feet(p, (.20, .06, 0, 12, 0), (-.48, -.40, 0, -34, 0))
    lance(p, (-1.32, -.72, 2.62 + 2.0), (-.02, -.05, 1), (.75, -.65, 0), (-.9, .7, -.3))
    left(p, (.98, -.62, SH - 2.20 + .04 * b), (.9, .7, -.2))
    return p


READY = ready()
m.stance(READY)


# ---------------------------------------------------------------- water and light: a breaker, bow spray, a wake, crowns of foam, drops
C0, C1, C2 = '#ffffff', '#8fdcff', '#2a86dc'
REST = A(0, 0, .5)
to = lambda p: tuple(np.asarray(p, float) - REST)


def fxb(n, d=UP, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def water(rows, al, foam=.16, closed=False):
    """A sheet of water: rows from the crest (0) to the foot (1); white crest, clear body. al(t, k) -> alpha along the rows and down them."""
    R = np.asarray(rows, float); n, k = R.shape[:2]
    K, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    cl = ramp([(0, C0), (foam, C0), (foam + .12, C1), (1, C2)], K.ravel())
    return Geo(R.reshape(-1, 3), f, np.column_stack([cl, np.clip(al(T_.ravel(), K.ravel()), 0, 1)]), 'fx', 180)


def crown(n, R, H_, tilt=.62):
    """A splash about +Z: a ring of water whose lip rises in n round tongues, tall and short, and leans outwards."""
    a = np.linspace(0, 2 * pi, n * 8, endpoint=False)
    tall = np.array([.72, 1.0, .62, .9])[(np.round(a * n / (2 * pi)).astype(int)) % 4]
    h = H_ * (.34 + .66 * tall * np.abs(cos(a * n / 2)) ** 2)
    rows = []
    for q in np.linspace(1, 0, 8):
        rr = R + h * tilt * q ** 1.8
        rows.append(np.stack([rr * cos(a), rr * sin(a), h * q * (1 - .20 * q ** 3)], 1))
    return water(rows, lambda T_, K: np.where(K < .14, 1, .85 - .65 * K), .13, True)


fxb('fx_wave')                                                           # the breaker that runs behind him: it stands up, curls over and ends in foam
NT_ = 97
t = np.linspace(-1, 1, NT_)
hh = (1 - np.abs(t) ** 2.2) ** .75 * (1 + .10 * sin(t * 7 + .6) + .06 * sin(t * 17))
fing = np.abs(sin(t * 15 + .5 * sin(t * 6))) ** 1.5                        # the lip, torn into fingers of foam
streak = np.clip(.5 + .32 * sin(t * 41 + 2 * sin(t * 9)) + .25 * sin(t * 67 + 1), 0, 1)
rows, KK = [], np.linspace(0, 1, 13)
for k in KK:
    if k < .60:                                                          # over the top, from the lip to the back
        b0 = deg_(232 - 240 * (k / .60)) - .9 * (1 - fing) * max(0, 1 - k / .28)
        y, z = .02 + .34 * np.cos(b0), .74 + .34 * np.sin(b0)
    else:
        q = (k - .60) / .40
        y, z = .36 + 1.25 * q ** 1.2 + 0 * t, .70 * (1 - q) ** 1.8 + 0 * t
    rows.append(np.stack([1.75 * t, y * (.45 + .55 * hh) + .95 * t ** 2, np.maximum(z * hh, .01)], 1))


def flow(g, base, line, amount):
    """Streaks along the way the water runs."""
    n = len(g.v) // NT_; k = np.repeat(np.linspace(0, 1, n), NT_); q = np.tile(streak, n) * amount(k)
    g.col[:, :3] = g.col[:, :3] * (1 - q[:, None]) + rgb(line) * q[:, None]
    return g


g = water(rows, lambda T_, K: (.96 - .75 * K ** 1.3) * smoothstep(np.abs(T_ * 2 - 1), 1, .72), .10)
m.add(flow(g, None, '#3f9be8', lambda k: .85 * smoothstep(k, .06, .20) * (1 - .6 * k)).move(*REST), 'fx_wave')
rows = [np.stack([1.70 * t, (.34 * (1 - (2 * k - 1) ** 2) + .02) * hh + .95 * t ** 2 + .04, 1.00 * k * hh + .01], 1) for k in np.linspace(1, 0, 8)]
g = water(rows, lambda T_, K: .90 * smoothstep(np.abs(T_ * 2 - 1), 1, .72), 0)      # its hollow face
g.col[:, :3] = ramp([(0, '#6cc6f6'), (.45, '#2f86d8'), (1, '#1d62b4')], np.repeat(np.linspace(0, 1, 8), NT_))
m.add(flow(g, None, '#c8f0ff', lambda k: .70 * (1 - .5 * k)).move(*REST), 'fx_wave')
for q_, s_ in ((1, 'L'), (-1, 'R')):                                      # two sheets of spray that roll out from under the wings
    fxb('fx_bow' + s_)
    t1 = np.linspace(0, 1, 26); rows = []
    for k in np.linspace(0, 1, 9):
        R = .06 + .34 * t1 ** .8 * (1 - .45 * smoothstep(t1, .7, 1)); an = np.radians(-60 + 215 * (1 - k))
        rows.append(np.stack([q_ * (.30 + .70 * t1 ** .7 + R * 1.15 * sin(an)), -.10 + 2.1 * t1, np.maximum(R * (.62 - cos(an)) * (.30 + .45 * t1), .01)], 1))
    m.add(water(rows, lambda T_, K: (1 - .55 * K) * np.minimum(1, T_ * 7 + .1) * smoothstep(T_, 1, .66)).move(*REST), 'fx_bow' + s_)
fxb('fx_splash', (0, 1, .15)); m.add(crown(12, .16, .95, .95).aim(REST, (0, 1, .15), UP), 'fx_splash')
fxb('fx_star', FRONT)
m.add(star(1.10, 8, .12, C0, C1).aim(REST, unit(A(0, 1, .4)), UP), 'fx_star'); m.add(star(.80, 6, .12, C0, C1).aim(REST, unit(A(1, .1, .1)), UP), 'fx_star')
fxb('fx_ring', FRONT); m.add(disc_ring(.85, .13, 56, C0, C1, 1, 0).aim(REST, (0, 1, .2), UP), 'fx_ring')
fxb('fx_floor')
for R_, w_, al in ((1.0, .20, .95), (.70, .06, .85), (.48, .035, .7)):
    m.add(disc_ring(R_, w_, 48, C0, C1, al, 0).move(*REST), 'fx_floor')
fxb('fx_surge'); m.add(crown(16, .82, .80, .45).move(*REST), 'fx_surge')
DROP = []
for i in range(14):
    n = fxb(f'fx_drop{i}')
    m.add(ball(.036 + .016 * (i % 3), 8, 5).grad('#7fd4f5', C0).move(*REST).use('fx'), n)
    b0 = 2 * pi * i / 14
    DROP.append((n, A(sin(b0), -cos(b0), .7 + .6 * (i % 3) / 2)))


# ---------------------------------------------------------------- moves
def curve(f, t):
    x = sorted(t); y = np.array([np.atleast_1d(np.asarray(t[k], float)) for k in x])
    v = np.array([float(pchip(x, list(y[:, i]), float(f))) for i in range(y.shape[1])])
    return float(v[0]) if len(v) == 1 else v


def turnm(rx=0.0, ry=0.0, rz=0.0):
    return np.array(quat((rx, ry, rz)).to_matrix())


def placed(N, T, pos, rx=0.0, ry=0.0, rz=0.0, w=1.0):
    M = turnm(rx, ry, rz)
    return w, N @ M.T + pos, T @ M.T + pos


def closed(f, puff=0.0, top=6.9, open_=0.0):
    """The ray shut round him: an egg of two wings, the left lapped over the right in front, his horn standing out at the top."""
    N = np.zeros((NU, NV, 3))
    for i, u in enumerate(np.linspace(-1, 1, NU)):
        for j, v in enumerate(np.linspace(0, 1, NV)):
            b0 = deg_(200 - 60 * open_ + (26 if u > 0 else -4) * (v - .45)) * np.sign(u) * abs(u) ** .92
            R = [.40, 1.46, 2.08, 2.30, 2.12][j] * (1 + puff * math.sin(pi * v)) + .16 * max(0, u) ** 3 - .05 * max(0, -u) ** 3 + .9 * open_ * abs(u) * v
            N[i, j] = (R * sin(b0), .10 + R * cos(b0) * .96, [top, top - .95, top - 2.70, top - 4.70, .20][j] + .05 * math.sin(2 * pi * f / 30 + 2 * u))
    k = np.arange(NT) / (NT - 1)
    a_ = deg_(8) + k * deg_(215)                                         # the tail lies round the shell on the floor
    T = np.stack([(2.25 + .35 * k) * np.sin(a_), .10 + (2.25 + .35 * k) * np.cos(a_), .22 - .10 * k], 1)
    return N * U, T * U


def ride(b=0.0, crouch=0.0):
    """On the back of the ray, left foot in front, the lance couched under the arm."""
    p = body((-.02, .35, -1.98 - .3 * crouch + .05 * b), (26, -4, -30), (6, 2, 8), (4, 2, 14), (-8, 0, 6), (-20, 2, 6))
    feet(p, (.34, -1.10, .02, -4, 0), (-.30, 1.75, .12, -18, 58, (-.1, -.8, -.6)))
    lance(p, (-.74, -.62, SH - 3.10 - .3 * crouch), (.08, -1, .03 + .03 * b), (.9, 0, -.5), (-.7, 1, .1))
    left(p, (.62, -1.55, SH - 3.95 + .1 * b), (1, .4, -.1))
    return p


def leap(k=0.0):
    p = body((0, .1, .15), (16, 0, -10), (4, 0, 0), (2, 0, 4), (-4, 0, 0), (-12, 0, 4))
    feet(p, (.35, -.45, .85, 6, 20), (-.35, .75, .55, -20, 40))
    lance(p, (-1.25, -.55, SH - 1.60), (.05, -.75, .66), (.9, -.3, -.3), (-.8, .8, -.3))
    left(p, (1.45, -.15, SH - 1.0), (.7, .9, -.3))
    return p


DIP = body((.05, 0, -.75), (18, -2, -14), (6, 0, 0), (4, 0, 4), (-6, 0, 0), (-14, 0, 4))
feet(DIP, (.32, -.30, 0, 14, 0), (-.46, .30, 0, -34, 12)); lance(DIP, (-1.28, -.75, 3.55), (-.04, -.35, .95), (.8, -.6, 0), (-.9, .7, -.3)); left(DIP, (1.30, .25, SH - 2.3), (.7, 1, -.2))
THRUST = body((.0, -.20, -1.62), (36, -4, 6), (8, 0, 12), (4, 0, 24), (-12, 0, -8), (-28, 2, -16))
feet(THRUST, (.34, -1.25, .02, -4, 0), (-.30, 1.95, .12, -18, 52, (-.1, -.8, -.4))); lance(THRUST, (-.40, -1.95, SH - 2.35), (.06, -1, -.0), (.9, 0, -.5), (-.9, .6, .1)); left(THRUST, (1.45, .75, SH - 2.05), (.6, 1, -.1))
LAND = body((.02, 0, -.95), (20, -2, -12), (6, 0, 0), (6, 0, 4), (-6, 0, 0), (-16, 0, 4))
feet(LAND, (.36, -.42, 0, 14, 0), (-.50, .55, 0, -34, 22)); lance(LAND, (-1.45, -.35, 3.35), (-.25, -.30, .92), (.8, -.6, 0), (-.9, .7, -.3)); left(LAND, (1.55, -.10, SH - 1.95), (.7, 1, -.2))

SZ = 1.38                                                                # spread flat it is far wider than as a cloak
ATT, HIT = 88, 38
GONE = -1.95


def att_pos(f):
    return A(curve(f, {0: 0, 14: 0, 22: -.10, HIT: 0, ATT: 0}),
             curve(f, {0: 0, 9: 0, 15: .42, 20: .55, 24: .20, HIT - 1: GONE, 45: GONE - .12, 50: GONE + .05, 63: 0, ATT: 0}),
             curve(f, {0: 0, 8: 0, 12: .55, 16: .34, 20: .27, 30: .20, HIT: .24, 46: .34, 50: .45, 56: .72, 64: 0, ATT: 0}))


def bank(f):
    return curve(f, {0: 0, 12: 0, 18: -13, 24: 11, 31: -3, HIT: 0, ATT: 0})


def carried(a_, pos, lean=0.0, pitch=0.0):
    q = quat((pitch, lean, 0))
    a_._set('glide', q, Vector(pos))


def att_ray(a_, f):
    if f <= 3 or f >= 74:
        return []
    p = att_pos(f)
    under = p - A(0, 0, .45 * U)
    if f < 12:                                                           # it slips from his shoulders, spreads, and is under his feet before he comes down
        k = smoothstep(f, 3, 11)
        under = A(0, 1.7 * (1 - k), .16 + .55 * (1 - k)); w = k
        N, T = flat_ray(.45 * (1 - k), 0, .5 * f, SZ), tail_flat(.35 * f, SZ)
        return [placed(N, T, under, 28 * (1 - k), w=w)]
    flap = curve(f, {12: .20, 17: .95, 21: .0, 26: .65, 31: .25, HIT - 2: .45, HIT + 3: .95, 48: 1.0, 55: .1, 62: .5, ATT: .5})
    N, T = flat_ray(flap, 0, .42 * f, SZ), tail_flat(.38 * f, SZ)
    if f <= 47:
        return [placed(N, T, under, curve(f, {12: 0, 17: -7, 23: 3, HIT: 0, 47: -10}), bank(f))]
    # it bears him back through the air: up behind his shoulders like wings, then it settles
    k = smoothstep(f, 47, 55)
    back = p + A(0, .20, 4.9 * U)
    return [placed(N, T, under * (1 - k) + back * k, -10 - 62 * k, 0, w=1 - smoothstep(f, 60, 73))]


def att_live(L):
    R = Ray(L, att_ray)

    def run(a_, f):
        carried(a_, att_pos(f), bank(f) * .8)
        R(a_, f)
    return run


K = m.blink({}, 70)
W = lambda f, x=0, y=0, z=.0: to(att_pos(f) * [1, 1, 0] + A(x, y, z))
show(K, 'fx_wave', (17, (.45, .5, .08), W(17, 0, 1.25)), (22, (.75, .85, .60), W(22, 0, 1.30)), (28, (1.0, 1, 1.0), W(28, 0, 1.25)), (HIT, (1.12, 1, 1.12), W(HIT, 0, 1.10)), (44, (1.20, 1.1, .95), W(HIT, 0, .55)), (50, (1.30, 1.3, .35), W(HIT, 0, .10)), (54, (1.35, 1.4, .03), W(HIT, 0, -.1)))
for s_ in 'LR':
    show(K, 'fx_bow' + s_, (14, .2, W(14, 0, .1)), (19, .7, W(19)), (25, .85, W(25)), (HIT, 1.0, W(HIT)), (45, (1.15, 1.1, .7), W(HIT)), (51, (1.25, 1.2, .04), W(HIT)))
HP = A(0, GONE - 1.95, 1.02)
show(K, 'fx_star', (HIT - 1, .25, to(HP)), (HIT + 1, 1.2, to(HP)), (HIT + 5, .8, to(HP)), (HIT + 8, .04, to(HP)))
show(K, 'fx_ring', (HIT - 1, .2, to(HP)), (HIT + 3, .95, to(HP + A(0, .1, 0))), (HIT + 8, 1.35, to(HP + A(0, .2, 0))), (HIT + 11, .04, to(HP + A(0, .2, 0))))
show(K, 'fx_splash', (HIT, .25, to(HP)), (HIT + 4, 1.0, to(HP)), (HIT + 9, (1.2, .8, 1.2), to(HP)), (HIT + 14, (1.3, .05, 1.3), to(HP)))
for i, (n, d) in enumerate(DROP):
    v = d * [1.0, .5, 1.1] + A(0, .35, .1)
    show(K, n, (HIT, .5, to(HP)), (HIT + 6, 1.3, to(HP + v * .8)), (HIT + 13, 1.1, to(HP + v * 1.25 - A(0, 0, .30))), (HIT + 21, .06, to(HP + v * 1.45 - A(0, 0, 1.0))))
show(K, 'fx_floor', (62, .3, to(A(0, 0, .02))), (67, .95, to(A(0, 0, .02))), (73, 1.25, to(A(0, 0, .02))), (76, .04, to(A(0, 0, .02))))
m.play('attack', ATT, {6: DIP, 11: leap(), 17: ride(0, .15), 24: ride(.5), 32: ride(0, .20), HIT - 1: THRUST, HIT + 6: THRUST, 53: leap(), 65: LAND, 70: LAND}, K, att_live(ATT), step=2, hit=HIT)

DEF, GA, GB, KN = 66, 14, 46, 28
HIDE = body((.02, .10, -1.30), (12, 0, -10), (8, 0, 0), (8, 0, 2), (0, 0, 0), (6, 0, 4))
feet(HIDE, (.34, -.62, 0, 10, 0), (-.34, .62, .10, -10, 50)); lance(HIDE, (-.30, -.95, 2.95), (.03, .10, 1), (.8, -.6, 0), (-1, .1, -.5)); left(HIDE, (.25, -.95, 3.45), (1, .1, -.5))
BURST = body((.05, 0, -.45), (2, 0, -14), (-4, 0, 0), (-6, 0, 4), (0, 0, 0), (2, 0, 4))
feet(BURST, (.45, -.35, 0, 18, 0), (-.55, .20, 0, -34, 4)); lance(BURST, (-1.65, -.55, 4.25), (-.18, -.10, 1), (.75, -.65, 0), (-.9, .7, -.3)); left(BURST, (1.85, -.35, SH - 1.2), (.5, 1, -.3))


def def_ray(a_, f):
    if f <= 1 or f >= 60:
        return []
    puff = curve(f, {0: 0, 12: .10, 15: 0, KN - 1: 0, KN + 1: -.10, KN + 5: .05, KN + 9: 0, GB: 0, GB + 4: .25, DEF: .25})
    op = curve(f, {0: 1.1, 5: 1.3, GA - 1: 0, GB: 0, GB + 6: 1.5, DEF: 1.5})
    N, T = closed(f, puff, 6.75, max(0, op))
    return [(smoothstep(f, 1, 8) * (1 - smoothstep(f, GB + 3, 59)), N, T)]


K = m.blink({}, 58)
O_ = A(0, .02, .02)
show(K, 'fx_surge', (8, (.8, .8, .1), to(O_)), (14, (1.0, 1.0, 1.0), to(O_)), (20, (1.12, 1.12, .55), to(O_)), (26, (1.18, 1.18, .04), to(O_)))
show(K, 'fx_floor', (8, .5, to(O_)), (15, .85, to(O_)), (KN, .85, to(O_)), (KN + 5, 1.15, to(O_)), (GB, 1.0, to(O_)), (GB + 8, 1.4, to(O_)), (GB + 11, .04, to(O_)))
GP = A(.05, -.72, 1.05)
show(K, 'fx_star', (KN - 1, .2, to(GP)), (KN + 1, .95, to(GP)), (KN + 6, .04, to(GP)))
show(K, 'fx_ring', (KN - 1, .2, to(GP)), (KN + 3, .75, to(GP)), (KN + 8, 1.05, to(GP)), (KN + 11, .04, to(GP)))
for i, (n, d) in enumerate(DROP):
    v = d * [1, .6, .9] + A(0, -.5, .1)
    show(K, n, (KN, .5, to(GP)), (KN + 6, 1.1, to(GP + v * .55)), (KN + 12, .9, to(GP + v * .85 - A(0, 0, .30))), (KN + 18, .06, to(GP + v * 1.0 - A(0, 0, .95))))
R_def = Ray(DEF, def_ray)
m.play('defend', DEF, {7: DIP, 13: HIDE, KN: HIDE, GB: HIDE, 50: BURST, 55: BURST}, K, R_def, step=2, guard=(GA, GB))

# ---- summon: the ray brings him in low over the water, tips up behind him in all its breadth, and lays itself on his shoulders
SUML = 80


def sum_pos(f):
    return A(0, curve(f, {0: 2.1, 26: .05, 30: 0, SUML: 0}), curve(f, {0: .42, 14: .30, 24: .30, 28: .16, 33: 0, SUML: 0}))


def sum_ray(a_, f):
    if f >= 68:
        return []
    p = sum_pos(f)
    flap = curve(f, {0: .1, 8: .55, 16: -.05, 24: .5, 34: .25, 44: .10, 56: -.25, SUML: -.3})
    N, T = flat_ray(flap, 0, .30 * f, SZ), tail_flat(.30 * f, SZ)
    k = smoothstep(f, 25, 38)
    pos = (p - A(0, 0, .45 * U)) * (1 - k) + A(0, .50, 5.1 * U) * k + A(0, .75, 0) * math.sin(pi * k)
    return [placed(N, T, pos, -84 * k, curve(f, {0: -8, 10: 7, 20: 0, SUML: 0}), w=1 - smoothstep(f, 49, 67))]


R_sum = Ray(SUML, sum_ray)


def sum_live(a_, f):
    carried(a_, sum_pos(f), curve(f, {0: -8, 10: 7, 20: 0, SUML: 0}) * .8)
    R_sum(a_, f)


KNEEL = body((-.02, .10, -1.55), (22, 0, -20), (12, 0, 4), (12, 0, 6), (6, 0, 4), (8, 0, 4))
feet(KNEEL, (.30, -.95, .02, -4, 0), (-.24, 1.05, .10, -30, 50)); lance(KNEEL, (-1.05, -.75, 2.85), (-.05, -.22, 1), (.8, -.6, 0), (-.9, .7, -.3)); left(KNEEL, (.45, -1.35, 2.75), (.9, .3, -.4))
PROUD = body((.10, 0, -.10), (-2, -4, -12), (-6, 2, 2), (-8, 2, 6), (0, 0, 2), (4, 0, 4))
feet(PROUD, (.30, .02, 0, 14, 0), (-.52, -.30, 0, -34, 0)); lance(PROUD, (-1.85, -.75, SH - .75), (-.10, -.12, 1), (.75, -.65, 0), (-.9, .7, -.3)); left(PROUD, (1.75, -.45, SH - 1.35), (.5, 1, -.3))
K = {}
for f_, v in ((0, .06), (18, .06), (27, 1.25), (36, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
Y = lambda f, y=0: to(sum_pos(f) * [1, 1, 0] + A(0, y, .0))
for s_ in 'LR':
    show(K, 'fx_bow' + s_, (0, .75, Y(0)), (14, .85, Y(14)), (24, .9, Y(24)), (30, (1.1, 1.1, .5), Y(30)), (35, (1.2, 1.2, .04), Y(30)))
show(K, 'fx_surge', (27, (.6, .6, .1), to(O_)), (33, (1.0, 1.0, 1.1), to(O_)), (40, (1.2, 1.2, .55), to(O_)), (46, (1.3, 1.3, .04), to(O_)))
show(K, 'fx_floor', (28, .4, to(O_)), (36, 1.1, to(O_)), (46, 1.5, to(O_)), (50, .04, to(O_)))
for i, (n, d) in enumerate(DROP):
    show(K, n, (28, .5, to(O_ + d * [.5, .5, .1])), (35, 1.2, to(O_ + d * [.95, .95, 1.1])), (43, 1.0, to(O_ + d * [1.2, 1.2, .9])), (50, .06, to(O_ + d * [1.3, 1.3, .1])))
m.play('summon', SUML, {0: KNEEL, 20: KNEEL, 33: DIP, 41: PROUD, 54: PROUD, SUML: READY}, K, sum_live, step=2)


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 34, 76, shut=.10), Ray(90, loop=True), loop=True, step=3)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if not g.fx and list(g.w[1])[0][:2] != 'fx' and k > 560 and g.sharp != 181:
            slim(g, int(k * dict(metal=.27, skin=.26).get(g.mat, .42 if k > 1650 else .48)))
    return _obj(name, parts)


m._make_object = _lean

CARD = dict(clip='attack', frame=30, yaw=24, pitch=13, zoom=1.45, shift=(.02, -.07))

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [(((0, 0, 4.2 * U), 11 * U), y_, p_) for y_, p_ in ((-135, 58), (45, 58), (8, -4), (90, 5))], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.preview(sys.argv[1], (((A(0, 0, 4.9 * U), 11 * U), 20, 0), ((A(0, 0, 4.9 * U), 11 * U), 160, 8), ((HC, 3.0 * U), 25, 0), ((A(0, 0, 4.6 * U), 4 * U), 15, 4)), None, 0, size=700)
    else:
        m.finish(card=CARD, soft=1, ao_tint='#12305e', ao=0 if '--draft' in sys.argv else .5)
