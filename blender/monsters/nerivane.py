"""Nerivane, Lancer of the Deep Court: a slim knight in ocean blue plate that flows like a ray. The helmet is a closed manta with one lit slit, its
tail hangs down the back; the cape is a pair of living manta wings; the lance is a narwhal's horn. Wings are laid on a net of bones (see WING).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('nerivane', 'Nerivane, Lancer of the Deep Court', H=1.95, build=dict(mix=.30, wide=.93, legs=1.09, jaw=0.0, heads=7.6, arm=.95), attribute='WATER',
          type='Sea Knight', deck='Fish', role='small', accent='#6df3ff',
          lore='The Deep Court has never sent a herald, only a lancer, and has never had to send a second. Sailors who saw a great ray pass beneath the keel now lower their flags and wait to be judged.',
          level=4, atk=1900, defense=900, range='melee', reach=3.3)
m.budget = 120000
U = m.U
B0, B1, B2, B3 = '#0c2a63', '#1f63c4', '#4a92ea', '#a6d2ff'              # ocean blue, dark to light
P0, P1 = '#a9c3e6', '#f1f7ff'                                           # the pale belly of a ray
SV = '#cfdef0'                                                          # silver trim
GL = '#6df3ff'
SUIT = '#27477f'
TR = dict(trim_mat='metal')

m.hands(left=62, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
m.suit(SUIT, lines=False)
mixs = lambda a, b, t: rgb(a) * (1 - t[:, None]) + rgb(b) * t[:, None]


def lens(at, r, bone, col=GL, tall=1.0, face=None):
    """A lit pearl in a silver ring."""
    p, n = np.asarray(at[0], float), unit(at[1])
    R = r * U
    up = face if face is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    m.add(ring(R * 1.08, R * .26, 24, 8, sharp=180).scale(1, tall, 1).aim(p + n * R * .05, n, up).paint(SV).use('metal'), bone)
    g = ball((R, R * tall, R * .55), 18, 9)
    g.col[:, :3] = ramp([(0, '#1b86c9'), (.55, col), (1, '#ffffff')], .5 + .5 * g.v[:, 1] / (R * tall))
    m.add(g.aim(p, n, up).use('glow:' + col), bone)


# ---------------------------------------------------------------- the helmet: a manta that has closed round a head
from human import _helm_shape
F = Form(m, _helm_shape(m, keel=.075, muzzle=.040, wide=.96, brow=.030, top=.56, jaw=.24), 100, 56)
zs = lambda c: 150.4 + .40 * c.ax - .012 * c.ax ** 2                                     # the slit rises towards the temples
hw = lambda c: .80 + .95 * np.exp(-((c.ax - 5.0) / 3.0) ** 2)
crown = lambda c: lo(hi(c.z - zs(c) - hw(c), (c.aa - 1.42) * 9), c.z - 140.2 - 1.0 * cos(c.az * 2))
F.shell(crown, .040, lambda c: ramp([(0, B0), (.45, B1), (1, B2)], (c.z - 143) / 21), SV, mat='bone', trim_r=.012)
F.shell(lambda c: lo(zs(c) - hw(c) - c.z, (1.50 - c.aa) * 9 - .20 * np.maximum(150 - c.z, 0), c.z - 139.0 + .25 * c.ax), .058,
        lambda c: mixs(P0, P1, smoothstep(c.z, 139, 149)), SV, mat='bone', trim_r=.012)
for k in range(3):                                                       # gill lines on the cheeks
    F.draw([(3.3 + 1.25 * k, 147.0 + .35 * k), (3.0 + 1.25 * k, 145.1 + .35 * k), (3.35 + 1.25 * k, 143.4 + .45 * k)], off=.060, r=.0085, col=B1, mirror=True, mat='bone')
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint('#071226').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(GL, x=.200, z=-.050, w=.155, h=.050, slant=.36, F=F, lift=.050)


def ray(u, c):
    """The outline and back of a manta over a head, in heads from its middle: u = -1..1 from tip to tip, c = 0 front edge .. 1 rear edge."""
    u, c = np.broadcast_arrays(np.asarray(u, float), np.asarray(c, float))
    s = np.clip((np.sqrt(u * u + .030) - .1732) / .8417, 0, 1)                 # flat over the middle, so that the crown is round
    x = np.linspace(0, 1, 5)
    E = lambda Q: np.stack([np.interp(np.abs(u), np.linspace(0, 1, 60), pchip(x, [q[0] for q in Q], np.linspace(0, 1, 60)))] + [pchip(x, [q[k] for q in Q], s) for k in (1, 2)], -1)
    L = E([(0, -.545, .30), (.33, -.47, .31), (.60, -.12, .26), (.84, .36, .08), (1.00, .92, -.26)])
    M_ = E([(0, .06, .715), (.31, .08, .620), (.585, .24, .36), (.83, .56, .06), (1.005, .94, -.27)])
    T_ = E([(0, .70, .10), (.24, .665, .12), (.50, .66, .12), (.77, .76, -.02), (1.01, .96, -.28)])
    c = c[..., None]
    P = L * (1 - c) * (1 - 2 * c) + M_ * 4 * c * (1 - c) + T_ * c * (2 * c - 1)
    P[..., 0] *= np.sign(u)
    return P


def sheet(fn, nu, nc, th, two=True):
    """Closed skin over a surface fn(u, c), th(u, c) thick. -> part, u, c, True on the outer side."""
    u, c = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nc))
    S = fn(u, c)
    e = 1e-3
    N = np.cross(fn(np.clip(u + e, -1, 1), c) - fn(np.clip(u - e, -1, 1), c), fn(u, np.clip(c + e, 0, 1)) - fn(u, np.clip(c - e, 0, 1)))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if N[nc // 2, nu // 2, 2] < 0:
        N = -N
    h = th(u, c)[..., None]
    n = nu * nc
    ix = lambda i, j: i * nu + j
    f = []
    for i in range(nc - 1):
        for j in range(nu - 1):
            q = (ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j))
            f += [q, tuple(n + k for k in q[::-1])]
    rim = [ix(0, j) for j in range(nu)] + [ix(i, nu - 1) for i in range(1, nc)] + [ix(nc - 1, j) for j in range(nu - 2, -1, -1)] + [ix(i, 0) for i in range(nc - 2, 0, -1)]
    f += [(b, a, n + a, n + b) for a, b in zip(rim, rim[1:] + rim[:1])]
    g = Geo(np.concatenate([(S + N * h).reshape(-1, 3), (S - N * h).reshape(-1, 3)]), f, sharp=180)
    a0, a1, a2 = (g.v[f[2 * (nc // 2 * (nu - 1) + nu // 2)][k]] for k in range(3))
    if np.cross(a1 - a0, a2 - a0) @ N[nc // 2, nu // 2] < 0:
        g.f = [x[::-1] for x in g.f]
    return g, np.tile(u.ravel(), 2), np.tile(c.ravel(), 2), np.arange(2 * n) < n


g, gu, gc, go = sheet(ray, 57, 15, lambda u, c: (.012 + .030 * np.minimum(1, 6 * c) * np.minimum(1, 6 * (1 - c)) * (1 - np.abs(u) ** 3)))
g.v = g.v * U + m.HC
au = np.abs(gu)
g.col[:, :3] = ramp([(0, B1), (.45, B1), (1, B2)], au)
g.tint(B3, np.maximum(smoothstep(gc, .10, .02), smoothstep(gc, .90, .98)) * .9)
g.tint(B3, .85 * smoothstep(np.abs(gc - .50 - .34 * (au - .36) ** 2 * 4), .055, .025) * smoothstep(au, .10, .22) * smoothstep(au, .62, .40))    # the pale mark of a ray
g.tint(P0, (~go) * .9)
m.add(g.use('bone'), 'head')
u = np.linspace(-1, 1, 61)
P = ray(u, 0 * u) * U + m.HC
m.add(cord(P, P - m.HC, .017 * U * (1 - .55 * np.abs(u) ** 2), 1, False, None, SV), 'head')
for q_ in (1, -1):
    # the two lobes beside a ray's mouth, curled down round the slit
    pts = np.array([(.36, -.36, .33), (.455, -.44, .17), (.475, -.50, -.03), (.42, -.575, -.22), (.315, -.625, -.36)]) * [q_, 1, 1]
    P = spline(m.HC + pts * U, 6)
    t = np.linspace(0, 1, len(P))
    g = sweep(P, unit(A(q_, -.55, .10)), U * np.maximum((.075 + .050 * sin(pi * t ** .9)) * np.sqrt(np.maximum(1 - smoothstep(t, .62, 1.0) ** 1.5, 0)), .006), U * .036 * np.sqrt(np.maximum(1.02 - t ** 4, .02)), -.16, 18)
    tone(g, [(0, B1), (.6, B1), (1, B2)], P0)
    g.tint(B3, smoothstep(np.abs(g.u), .72, .95) * .85)
    m.add(g.use('bone'), 'head')
    for a, c, R in ((.30, .80, .030), (.45, .74, .034), (.59, .66, .028)):          # lit spots on its back
        x0 = ray(q_ * a, c); e = .01
        nn = unit(np.cross(ray(q_ * a + e, c) - ray(q_ * a - e, c), ray(q_ * a, c + e) - ray(q_ * a, c - e))); nn = nn if nn[2] > 0 else -nn
        d = ball((R * U, R * U, R * .45 * U), 14, 6)
        d.col[:, :3] = ramp([(0, GL), (1, '#e8feff')], smoothstep(np.hypot(d.v[:, 0], d.v[:, 1]) / (R * U), 1, .2))
        m.add(d.aim(m.HC + (x0 + nn * .036) * U, nn, UP).use('glow:' + GL), 'head')
a_ = F.spot(0, 156.6)
lens((a_[0] + a_[1] * .050 * U, a_[1]), .058, 'head', tall=1.5)
# the back of the ray narrows to a ridge and runs out into the tail
c = np.linspace(.22, 1.0, 14)
RG = m.HC + (ray(0 * c, c) + A(0, 0, .036)) * U
TP = np.vstack([RG[-1], RG[-1] + A(0, .13, -.22) * U, RG[-1] + A(.02, .24, -.80) * U, RG[-1] + A(.05, .42, -1.7) * U, RG[-1] + A(-.04, .66, -2.7) * U, RG[-1] + A(.04, 1.05, -3.6) * U])
f = spline(TP, 10)
TAIL = m.chain('tail', [f[0], f[11], f[22], f[36], f[-1]], 'head')
m.soft.append(dict(bones=TAIL, w=.40, amp=3.0, phase=1.0, most=50))
f = np.vstack([RG[:-1], f])
t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); t /= t[-1]
k_ = t[len(RG) - 1]
w = U * np.where(t < k_, .020 + .085 * smoothstep(t / k_, 0, .75), .105 * np.maximum(1 - (t - k_) / (1 - k_), 0) ** .75 * .80 + .021)
g = sweep(f, np.vstack([RG[:-1] - m.HC, np.tile(A(0, 1, .25), (len(f) - len(RG) + 1, 1))]), w, w * np.where(t < k_, .55, 1) * (.75 + .25 * smoothstep(t, k_, k_ + .1)), 0, 16)
tt = np.clip((g.t - k_) / (1 - k_), 0, 1)
g.col[:, :3] = ramp([(0, B2), (k_, B1), (1, B2)], g.t)
u_ = smoothstep(g.t, k_ - .05, k_ + .05)
W_ = [np.ones(len(g.v)) * 0 for _ in TAIL]
x = np.clip(tt * 4, 0, 3.999)
for i in range(4):
    W_[i] = np.clip(1 - np.abs(x - .5 - i), 0, 1)
W_[0] = np.where(x < .5, 1, W_[0]); W_[3] = np.where(x > 3.5, 1, W_[3])
g.w = ('map', {'head': 1 - u_, **{b: W_[i] * u_ for i, b in enumerate(TAIL)}}, 0)
m.add(g.use('skin'))
g = petal(f[-5], f[-1] - f[-5], A(1, 0, 0), .56 * U, .22 * U, 0, bud(12, .9, .3, .45), .03 * U, 0, 14)
m.add(tone(g, [(0, B1), (1, B3)]).use('skin'), TAIL[-1])
m.gorget((B1, B2), 2, trim=SV, high=140.4, point=3.0)

# ---------------------------------------------------------------- armour: few big shells
side_ = lambda c: 8.0 - 4.6 * smoothstep(c.z, 118, 101) + 1.2 * smoothstep(c.z, 118, 130) - c.ax      # the pale belly of the ray, narrow at the waist
trunk = lambda c: lo(c.z - 97.5 + .55 * np.maximum(8 - c.ax, 0) * (c.y < 0), 135.5 - c.z, c.trunk + 1)
m.shell(lambda c: lo(trunk(c), hi(-side_(c), c.y + 1)), .044, lambda c: ramp([(0, B0), (.6, B1), (1, B2)], (c.z - 95) / 36), SV, mat='bone', relax=16)
m.shell(lambda c: lo(trunk(c), side_(c) + 2.0, -c.y + 1), .028, lambda c: ramp([(0, P0), (1, P1)], (c.z - 96) / 28), None, mat='bone', relax=16)
for z0 in (113.8, 107.0):                                         # where the belly bends
    m.seam(lambda c, z0=z0: c.z - z0 + .035 * c.ax ** 2, lambda c: lo(side_(c), -c.y), .029, B2, .0095, 'bone')
p, nn, w = m.spot(0, 122.6)
lens((p + nn * .050 * U, unit(nn + A(0, 0, .12))), .088, 'chest', tall=1.35)
for q_ in (1, -1):                                                       # two small fins hold the pearl
    g = petal(p + nn * .045 * U, A(q_, -.05, .22), nn, .50 * U, .19 * U, 14, bud(13, .85, .5, .35), .030 * U, -.2, 16)
    m.add(tone(g, [(0, B2), (1, B1)], None, None).tint(B3, smoothstep(np.abs(g.u), .75, .95) * .8).use('bone'), 'chest')

m.shell(lambda c: lo((c.up - .30) * 29, (.88 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, B2), (1, B0)], c.up), SV, mat='bone')
m.shell(lambda c: lo((c.fo - .10) * 24 + 1.2 * cos(np.arctan2(c.x * c.q, c.y)), (1.02 - c.fo) * 24, c.arm), .038, lambda c: ramp([(0, B2), (1, B0)], (c.fo - .1) / .9), SV, mat='bone',
        lift=lambda c: .050 * smoothstep(c.fo, .60, .12))
m.shell(lambda c: lo((c.fo - 1.0) * 24, c.hand + 5, (1.42 - c.fo) * 24, 5), .030, lambda c: ramp([(0, B1), (1, B2)], (c.fo - 1.0) / .4), None, mat='bone')
for q_ in (1, -1):                                                       # a fin along each forearm, laid back over the elbow
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('fore' + n_, np.array([.74]), np.array([1.9]), np.array([.045 * U]))[0]
    e = m.limb('fore' + n_, np.array([.10]), np.array([1.9]), np.array([.20 * U]))[0]
    nr = unit(o - (m.P['wrist'] * [q_, 1, 1] * .7 + m.P['elbow'] * [q_, 1, 1] * .3))
    g = petal(o, e - o, nr, 1.10 * U, .40 * U, -14, bud(16, .85, .35, .50), .040 * U, -.25, 18)
    m.add(tone(g, [(0, B1), (1, B2)], P0).tint(B3, smoothstep(np.abs(g.u), .76, .95) * g.top * .85).use('bone'), 'fore' + n_)
m.shell(lambda c: lo((c.th - .16) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.80 - c.th) * 40, c.leg + 3), .034, lambda c: ramp([(0, B2), (1, B0)], c.th), SV, mat='bone')
m.shoes(B1, B0, trim=SV)
m.shell(lambda c: lo((c.sh + .10) * 37 + 3.5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 2, (.95 - c.sh) * 37, c.leg), .046, lambda c: ramp([(0, B2), (.5, B1), (1, B0)], c.sh), SV, mat='bone', relax=8)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.42]), np.array([1.75]), np.array([.055 * U]))[0]      # a fin at the outer calf
    g = petal(o, A(q_ * .42, .55, .75), A(q_, -.5, 0), .74 * U, .34 * U, -10, bud(15, .85, .35, .48), .036 * U, -.22, 16)
    m.add(tone(g, [(0, B1), (1, B2)], P0).tint(B3, smoothstep(np.abs(g.u), .76, .95) * g.top * .85).use('bone'), 'shin' + n_)
    kn = m.limb('shin' + n_, np.array([-.02]), np.array([0.]), np.array([.060 * U]))[0]
    lens((kn, unit(FRONT + UP * .15)), .050, 'shin' + n_)

# ---- hips: a belt, a narrow tabard and long fins that give way to the legs
m.panel(0, 99.5, 2.6, .60, (B0, B1), trim=SV, inside=P0, off=.12, flare=.20)
o = m.torso(np.array([0.]), 99.5, np.array([.12 * U]))[0] + A(0, -.150, -1.02) * U        # the sign of the court: a ray
b = next(n for n in m.bones if n.startswith('pn') and n.endswith('0'))
pf = unit(A(0, -1, -.05))
Q = np.array([(0, .10), (.035, .155), (.07, .10), (.17, .075), (.255, -.045), (.13, -.04), (.055, -.09), (.018, -.17), (0, -.42)])
Q = np.vstack([Q, Q[1:-1][::-1] * [-1, 1]])
m.add(flat(Q * U, .016 * U, .012 * U).rot(-3).move(*o).paint(P1).use('bone'), b)
m.belt(101.0, .10, .075, B0, trim=SV, tilt=0, thick=.034)
f_ = m.torso(np.zeros(1), 101.0, np.array([.14 * U]))[0]
lens((f_, FRONT), .085, 'hips', tall=1.0)
for i, (aa, L, W) in enumerate(((.86, 1.50, .74), (1.72, 2.05, .86), (2.62, 1.80, .72))):
    for q_ in (1, -1):
        a1 = aa * q_
        o = m.torso(np.array([a1]), 101.5, np.array([.12 * U]))[0]
        r_ = A(sin(a1), -cos(a1), 0)
        nm = f'hf{i}{"L" if q_ > 0 else "R"}'
        m.bone(nm + '0', o, o + (-UP + r_ * .25) * U * L * .5, 'hips'); m.bone(nm + '0b', o + (-UP + r_ * .25) * U * L * .5, o + (-UP + r_ * .25) * U * L, nm + '0')
        m._sk.append((nm, [a1 % (2 * pi)], 14))
        m.soft.append(dict(bones=[nm + '0', nm + '0b'], w=.55, gain=.4, amp=1.2, phase=i, axis=(cos(a1), sin(a1), 0), most=24))
        g = petal(o - UP * -.05 * U, -UP + r_ * .42, r_, L * U, W * U, 16, bud(18, .80, .62, .46), .038 * U, -.24, 20)
        tone(g, [(0, B0), (.35, B1), (1, B2)], P0, None).tint(B3, smoothstep(np.abs(g.u), .80, .96) * g.top * .85)
        u, u2 = smoothstep(g.t, .02, .22), smoothstep(g.t, .30, .66)
        g.w = ('map', {'hips': 1 - u, nm + '0': u * (1 - u2), nm + '0b': u * u2}, 0)
        m.add(g.use('bone'))

# ---- shoulders: one full shell each, like the head of a wave
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .03, 0, .06) * U
    for k, (L, wd, dz, bn, cl) in enumerate(((1.04, .72, -.10, 50, (B0, B1)), (1.02, .92, .06, 58, (B1, B2)))):
        d = unit(A(q_, .06, -.16 - .22 * (1 - k)))
        g = petal(c - d * .30 * U + UP * (.17 + dz) * U, d, UP, L * U, wd * U, bn, bud(18, .30, .62, .45), .050 * U, -.42, 24)
        tone(g, [(0, cl[0]), (.4, cl[0]), (1, cl[1])], P0).tint(B3, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .84, 1.0)), .82, .97) * g.top * .85)
        m.add(g.use('bone'), 'upper' + n_)

# ---------------------------------------------------------------- the lance: a narwhal's horn, built along the grip
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
F_ = lambda *q: np.array([B(*x) for x in q])
m.bone('lance', B(0, 0, .10), B(0, 0, 7.0), 'hand.R')
m.add(rod(F_((0, 0, -2.3), (0, 0, -1.2), (0, 0, .50)), .054 * U, 16).paint('#17408c').use('skin'), 'hand.R')
for z, r in ((-.42, .066), (-1.25, .066)):
    m.add(ring(r * U * .9, .020 * U, 24, 8, sharp=180).aim(B(0, 0, z), ax, side).paint(SV).use('metal'), 'hand.R')
g = petal(B(0, 0, -1.95), -ax, side, .95 * U, .34 * U, 0, bud(14, .85, .4, .42), .06 * U, 0, 16)      # the butt is a small tail fin
m.add(tone(g, [(0, B1), (1, B3)]).use('bone'), 'hand.R')
vp = [(.05, .22), (.20, .26), (.335, .37), (.36, .45), (.335, .53), (.24, .68), (.165, .90), (.125, 1.15), (.135, 1.24), (.125, 1.32), (.09, 1.34)]
g = lathe([(r * U, z * U) for r, z in vp], 36, 3, 180)
g.col[:, :3] = ramp([(0, B0), (.35, B1), (1, B2)], (g.v[:, 2] / U - .25) / 1.0)
m.add(g.aim(B(0, 0, 0), ax, side).use('bone'), 'hand.R')
m.add(ring(.352 * U, .022 * U, 40, 8, sharp=180).aim(B(0, 0, .45), ax, side).paint(SV).use('metal'), 'hand.R')
m.add(ring(.132 * U, .024 * U, 28, 8, sharp=180).aim(B(0, 0, 1.24), ax, side).paint(SV).use('metal'), 'hand.R')
for k in range(3):                                                       # three fins hold the horn
    b0 = 2 * pi * k / 3 + pi / 2
    d = side * cos(b0) + pn * sin(b0)
    g = petal(B(0, 0, .55) + d * .26 * U, ax * 1 + d * .16, d, 1.15 * U, .30 * U, 10, bud(14, .9, .5, .35), .034 * U, -.25, 14)
    m.add(tone(g, [(0, B1), (1, B2)]).tint(B3, smoothstep(np.abs(g.u), .72, .95) * .8).use('bone'), 'hand.R')
n, k = 90, 24                                                          # the horn: three round strands wound into one
z = np.linspace(0, 1, n)
th = np.linspace(0, 2 * pi, k, endpoint=False)
rows, cc = [], []
for q in z:
    R = U * (.112 * (1 - q) ** .85 + .010)
    tw = 2 * pi * (3.4 * q + .9 * q * q)
    lob = np.abs(cos(1.5 * (th - tw)))                                   # 1 on a strand, 0 in the groove
    r = R * (.80 + .24 * lob ** .55)
    rows.append(B(0, 0, 1.20 + 5.9 * q) + np.outer(r * cos(th), side) + np.outer(r * sin(th), pn)); cc.append(lob)
g = rings(rows, True)
lob = np.concatenate([np.ravel(cc), [1, 1]]); zz = np.concatenate([np.repeat(z, k), [0, 1]])
g.col[:, :3] = ramp([(0, '#9db8dd'), (.35, '#e6edf6'), (1, '#ffffff')], zz)
g.tint('#3f86d8', smoothstep(lob, .42, .12) * (1 - .5 * zz))
m.add(g.use('bone').surface('smooth'), 'lance')

# ---------------------------------------------------------------- WING: the cape, two manta wings on a net of 4 x 4 bones each
# (a, r): a = 0 the leading edge .. 1 the edge at the spine; r = 0 shoulder .. 1 hem. A shape is a function (q, a, r) -> points in the rest space of the chest.
Zs = m.M(A(0, 0, 1.352))[2] / U
Yb = m.torso(pi, 130)[1] / U
hemr = lambda a: np.interp(a, np.linspace(0, 1, 9), [5.55, 4.70, 4.15, 3.95, 4.00, 4.25, 4.60, 4.90, 5.05])


def top(q, a):
    return np.stack([q * (.60 * (1 - a) ** .8 + .015), Yb + .16 - .26 * (1 - a) ** 2, Zs + .06 - .14 * (1 - a) ** 1.5 * 1.0 + .0 * a], -1)


def fan(lead, back=.55, curl=.5, inner=90, lift=0.0, fold=.075):
    """The wing hangs or spreads like a fan from the shoulder: lead = degrees of the leading edge below the horizon."""
    def fn(q, a, r):
        a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
        th = np.radians(lead + (inner - lead) * a ** .85)
        R = hemr(a) * r
        c = curl * (1 - a) ** 2 * r ** 2.2                               # the tip bends up and out, like a ray's
        x, zz = R * cos(th - c * .9), -R * sin(th - c * .9)
        y = back * (.25 * r ** .5 + .75 * r ** 1.4) * (1 + .9 * (1 - a)) + fold * cos(a * 5 * pi) * r ** .6 * smoothstep(a, 0, .15) + lift * r ** 1.5
        p = top(q, a)
        return (p + np.stack([q * x, y, zz], -1)) * U
    return fn


def wrap(over=.40, R0=1.45, R1=3.1, low=3.95, up=0.25):
    """Closed round the body, the leading edge a little past the middle in front."""
    def fn(q, a, r):
        a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
        an = pi * a - over * (1 - a)
        R = .62 + (R0 - .62) * np.minimum(r / .22, 1) ** .7 + (R1 - R0) * np.maximum(r - .22, 0) + .10 * q * (1 - a) ** 2
        s = hemr(a) / 5.05
        p = np.stack([q * R * sin(an), Yb - .45 - R * cos(an) * (.95 + .15 * (a < .5)), Zs + up * (1 - a) * sin(pi * r) - low * s * r + .05], -1)
        k = smoothstep(r, 0, .25)[..., None]
        return (top(q, a) * (1 - k) + p * k) * U
    return fn


def screen(q, a, r):
    """One wing thrown round before the body: its leading edge runs from the shoulder across the front, chin high, to the far side."""
    a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
    th = np.radians(9 - 112 * a ** .85)
    R = hemr(a) * r * (1 - .10 * (1 - a))
    hor, ver = R * cos(th), R * sin(th)
    Rc = 2.15 + .25 * r * a
    an = math.radians(88) - hor / Rc
    p = np.stack([q * Rc * sin(an), Yb - .55 - 1.12 * Rc * cos(an) + .5 * smoothstep(an, 0, -1.2), Zs + .10 + ver + .35 * sin(pi * np.clip(hor / 4.8, 0, 1))], -1)
    k = (smoothstep(r, .30, .0) * 1.0)[..., None]
    return (p * (1 - k) + (top(q, a) + np.stack([0 * a, -.4 * r, 0 * a], -1)) * k) * U


HANG, SPREAD, FLARE, WRAP = fan(63, .60, .40), fan(-14, .75, .30, 82, .1, .03), fan(26, .95, .6, 84, .2, .05), wrap()
SHAPES = dict(hang=HANG, spread=SPREAD, flare=FLARE, wrap=WRAP, part=wrap(-1.75, 1.6, 3.5, 4.0), screen=screen, back=fan(20, 3.2, .3, 78, .9, .04))
NA, NR = np.array([0, .33, .66, 1.0]), np.array([.03, .34, .67, 1.0])


_net = {}


def net(k, q, a, r):
    """node() of a named shape, remembered."""
    if (k, q, a, r) not in _net:
        _net[k, q, a, r] = node(SHAPES[k], q, a, r)
    return _net[k, q, a, r]


def node(fn, q, a, r):
    """Point and frame (down the wing, across, outward) of a net point."""
    e = .02
    p = fn(q, a, r)
    dr = unit(fn(q, a, min(r + e, 1)) - fn(q, a, max(r - e, 0)))
    da = fn(q, min(a + e, 1), r) - fn(q, max(a - e, 0), r)
    da = unit(da - dr * (da @ dr))
    return p, dr, da


NODES = {}
for q_, s_ in ((1, 'L'), (-1, 'R')):
    for i, a in enumerate(NA):
        for j, r in enumerate(NR):
            p, dr, da = node(HANG, q_, a, r)
            NODES[m.bone(f'w{s_}{i}{j}', p, p + dr * .25 * U, 'chest')] = (q_, a, r, p, np.stack([dr, da, np.cross(dr, da)], 1))


def hats(x, nodes):
    f = np.clip(np.interp(x, nodes, np.arange(len(nodes))), 0, len(nodes) - 1)
    out = []
    for i in range(len(nodes)):
        d = np.clip(1 - np.abs(f - i), 0, 1)
        out.append(.5 * d + .5 * smoothstep(d, 0, 1))
    return np.array(out) / np.sum(out, 0)


def wweights(s_, a, r):
    ha, hr = hats(a, NA), hats(r, NR)
    return {f'w{s_}{i}{j}': ha[i] * hr[j] for i in range(4) for j in range(4)}


na, nr = 37, 29
aa, rr = np.linspace(0, 1, na), np.linspace(0, 1, nr)
for q_, s_ in ((1, 'L'), (-1, 'R')):
    A2, R2 = np.meshgrid(aa, rr)
    S = HANG(q_, A2, R2)
    N = np.cross(np.gradient(S, axis=1), np.gradient(S, axis=0)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if (N[:, :, 1]).mean() < 0:
        N = -N
    th = .5 * U * (.030 + .050 * np.exp(-(A2 / .10) ** 2) * (1 - .5 * R2)) * np.minimum(1, (1 - R2) * 14 + .25) * np.minimum(1, np.minimum(A2, 1 - A2) * 16 + .3)
    V = np.concatenate([(S + N * th[..., None]).reshape(-1, 3), (S - N * th[..., None]).reshape(-1, 3)])
    n = na * nr
    f_ = []
    ix = lambda i, j: i * na + j
    for i in range(nr - 1):
        for j in range(na - 1):
            a, b, c, d = ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j)
            f_ += [(a, b, c, d), (n + d, n + c, n + b, n + a)]
    rim = [ix(0, j) for j in range(na)] + [ix(i, na - 1) for i in range(1, nr)] + [ix(nr - 1, j) for j in range(na - 2, -1, -1)] + [ix(i, 0) for i in range(nr - 2, 0, -1)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        f_.append((b, a, n + a, n + b))
    g = Geo(V, f_, mat='cloth', sharp=180)
    a0, a1, a2_ = (g.v[f_[0][k]] for k in range(3))
    if np.cross(a1 - a0, a2_ - a0) @ N[0, 0] < 0:
        g.f = [x[::-1] for x in g.f]
    al, rl = np.tile(A2.ravel(), 2), np.tile(R2.ravel(), 2)
    out = np.arange(2 * n) < n
    # the back of the ray: dark along the spine, lighter to the tip, a pale chevron on the shoulder, rows of soft spots
    g.col[:, :3] = ramp([(0, B0), (.45, B1), (1, B2)], np.clip(.18 + .75 * rl * (1 - .55 * al) + .12 * cos(al * 5 * pi) * rl, 0, 1))
    edge = np.maximum(smoothstep(al, .055, .02), smoothstep(rl, .955, .985))
    g.tint(B3, edge * .9)
    inn = ramp([(0, P1), (.6, P0), (1, B2)], rl)
    for k in range(4):                                                    # gill slits inside
        w_ = np.abs(rl - (.16 + .055 * k + .10 * (al - .5) ** 2)) + .02 * (np.abs(al - .5) > .22) + .2 * (np.abs(al - .5) > .26)
        s1 = smoothstep(w_, .016, .008)[:, None]
        inn = inn * (1 - s1) + rgb(B1) * s1
    inn = inn * (1 - edge[:, None] * .8) + rgb(B1) * edge[:, None] * .8
    g.col[~out, :3] = inn[~out]
    g.w = ('map', wweights(s_, al, rl), 0)
    g.surface('smooth')
    m.add(g)
    for k_, rw in ((0, .0125), (.035, .0065)):                              # the pale mark on a ray's shoulders, laid on as piping
        a = np.linspace(.12, .985, 40)
        r = .135 + k_ + .62 * np.abs(a - .52) ** 1.7
        Q = [node(HANG, q_, x, y) for x, y in zip(a, r)]
        N_ = np.array([np.cross(x[1], x[2]) for x in Q]); N_ *= np.sign(N_[:, 1:2])
        c = cord(np.array([x[0] for x in Q]) + N_ * .020 * U, N_, rw * U * np.minimum(1, .3 + 6 * np.minimum(a - .12, .985 - a) / .4), .7, False, None, B3, 6, 'bone')
        c.w = ('map', wweights(s_, np.concatenate([np.repeat(a, 6), a[:1], a[-1:]]), np.concatenate([np.repeat(r, 6), r[:1], r[-1:]])), 0)
        m.add(c)
    # lit spots along the leading edge and in a second row, as on the back of a ray
    for a, r, R in [(.17, .34, .050), (.15, .46, .056), (.13, .58, .056), (.11, .69, .050), (.095, .79, .042), (.085, .875, .034),
                    (.42, .50, .040), (.42, .60, .036), (.42, .69, .031), (.70, .52, .036), (.70, .62, .032), (.70, .71, .028)]:
        p, dr, da = node(HANG, q_, a, r)
        nn = np.cross(dr, da); nn = nn if nn[1] > 0 else -nn
        d = ball((R * U, R * U, R * U * .40), 12, 5)
        d.col[:, :3] = ramp([(0, GL), (1, '#e8feff')], smoothstep(np.hypot(d.v[:, 0], d.v[:, 1]) / (R * U), 1, .2))
        d.aim(p + nn * .022 * U, nn, dr).use('glow:' + GL)
        W_ = wweights(s_, np.array([a]), np.array([r]))
        d.w = ('map', {b: np.full(len(d.v), v[0]) for b, v in W_.items() if v[0] > .01}, 0)
        m.add(d)


def wings(mixL, mixR=None, ripple=None, L=60, loop=False, lag=.42):
    """-> live(act, frame): lays both wings into a blend of the shapes. mixL, mixR: {frame: {shape: share}}; ripple(f) = size of the wave in heads."""
    mixR = mixR or mixL
    st = {}

    def share(M, f):
        x = sorted(M)
        ks = {k for v in M.values() for k in v}
        w = {k: float(pchip(x, [M[t].get(k, 0) for t in x], float(f))) if len(x) > 1 else M[x[0]].get(k, 0) for k in ks}
        t = sum(w.values()) or 1
        return {k: v / t for k, v in w.items() if v > 1e-4}

    def live(a, f):
        C = a.d('chest')
        yaw = C.to_quaternion().to_euler('XYZ')
        # the lower part hangs from the shoulders by its own weight: it takes the turn of the chest, and only a part of its lean
        q0 = C.to_quaternion()
        fwd = q0 @ Vector((0, -1, 0)); an = math.atan2(fwd.x, -fwd.y)
        q1 = Quaternion((0, 0, 1), an)
        sh = Vector((0, Yb * U, Zs * U))
        base = C @ sh
        sw = {1: share(mixL, f), -1: share(mixR, f)}
        rp = ripple(f) if ripple else 0.0
        for b, (q, u, r, p0, M0) in NODES.items():
            P = np.zeros(3); D1 = np.zeros(3); D2 = np.zeros(3); hold = 0
            for k, w in sw[q].items():
                p, dr, da = net(k, q, u, r)
                P += w * p; D1 += w * dr; D2 += w * da
                hold += w * dict(hang=.25, flare=.45, spread=.75, back=.6, wrap=.12, part=.3, screen=.30)[k]
            ph = 2 * pi * (f / L * (1 if loop else L / 45)) - 2.6 * r - .9 * u + (.5 if q < 0 else 0)
            n_ = np.cross(D1, D2); n_ /= np.linalg.norm(n_) + 1e-9
            amp = (.055 * r ** 1.3 + rp * r ** 1.4) * U
            P = P + n_ * amp * sin(ph)
            D1 = unit(D1 - n_ * cos(ph) * 2.6 * amp / (4.5 * U))
            D2 = unit(D2 - D1 * (D2 @ D1))
            k = smoothstep(r, .0, .35) * (1 - hold)
            qt = q0.slerp(q1, float(k))
            v = Vector(P) - sh
            T = base + qt @ v
            if not loop:
                y = st.get(b)
                if f == 0 or y is None:
                    y = (T.copy(), Vector((0, 0, 0)))
                else:
                    pos, vel = y
                    w_ = float(1.25 - lag * 1.9 * r)
                    for _ in range(4):
                        vel = vel + (w_ * w_ * (T - pos) - 2 * .62 * w_ * vel) / 4
                        pos = pos + vel / 4
                    y = (pos, vel)
                st[b] = y
                e = float(smoothstep(L - f, 0, 10))
                T = T.lerp(y[0], e)
            M1 = np.stack([D1, D2, np.cross(D1, D2)], 1)
            W = qt @ Matrix((M1 @ M0.T).tolist()).to_quaternion()
            a.put(b, T, W)
    return live




# ---------------------------------------------------------------- posture
def arms(p, tip, at, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7)):
    m.hold(p, -1, at, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


def ready(dz=0.0, b=0.0):
    p = arms(m.stand(1, 2 + 2 * b, 1.10, -8 + 3 * b), (-.40, -.34, .85), A(-.47, -.30, 1.02 + dz), (.85, -.5, .2), A(.36, -.13, .97 + dz), (1, .45, -.1))
    p['chest'] = (p['chest'][0] - 2 - 1.5 * b, *p['chest'][1:])
    return p


READY, BREATH = ready(), ready(.012, 1)
m.stance(READY)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 78), wings({0: dict(hang=1)}, ripple=lambda f: .05, L=90, loop=True), loop=True, step=3)


# ---------------------------------------------------------------- effects: clear water and light
W0, W1, W2 = '#ffffff', '#8fe9ff', '#2b86e6'


def fxb(n, p=(0, 0, 0), d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def water(rows, al, foam=.16, c=(W0, W1, W2), closed=False):
    """A sheet of water: rows from its crest (0) to its foot (1); white crisp crest, clear body. al(t, k) -> alpha along t and down k."""
    R = np.asarray(rows, float)
    n, k = R.shape[:2]
    K, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    cl = ramp([(0, c[0]), (foam, c[0]), (foam + .10, c[1]), (1, c[2])], K.ravel())
    return Geo(R.reshape(-1, 3), f, np.column_stack([cl, np.clip(al(T_.ravel(), K.ravel()), 0, 1)]), mat='fx', sharp=180)


END = A(0, -3.05, 1.12)
# a bow wave that carries him: two breakers that roll outwards, and a smooth back of water under the feet
for q_, s_ in ((1, 'L'), (-1, 'R')):
    fxb('fx_wave' + s_, (0, 0, 0))
    t = np.linspace(0, 1, 26)
    rows = []
    for k in np.linspace(0, 1, 11):
        R = .05 + .30 * t ** .8 * (1 - .45 * smoothstep(t, .7, 1))
        an = np.radians(-60 + 235 * (1 - k))                              # from the foot up, over and down again
        cx = .10 + .52 * t ** .7
        rows.append(np.stack([q_ * (cx + R * (1.15 * sin(an))), -.72 + 2.0 * t, np.maximum(R * (.62 - cos(an)) * 1.05, .01)], 1))
    m.add(water(rows, lambda T_, K: (1 - .55 * K) * np.minimum(1, T_ * 7 + .15) * smoothstep(T_, 1, .72)), 'fx_wave' + s_)
fxb('fx_run', (0, 0, 0))
t = np.linspace(0, 1, 26)
rows = [np.stack([x * (.10 + .42 * t ** .7), -.80 + 2.5 * t, .035 + .10 * sin(pi * t) * (1 - x * x)], 1) for x in np.linspace(-1, 1, 9)]
g = water(rows, lambda T_, K: .80 * smoothstep(T_, 1, .55) * np.minimum(1, T_ * 9), 0)
x = np.repeat(np.linspace(-1, 1, 9), 26)
g.col[:, :3] = ramp([(0, W2), (.7, W1), (1, W0)], np.abs(x)); m.add(g, 'fx_run')
# two ribbons of water wind along the lance
LA = A(0, -1.05, 1.18); LEN = 2.1
for k in range(2):
    n = fxb(f'fx_rib{k}', LA, (0, -1, 0), 1.0)
    q = np.linspace(0, 1, 56)
    R = .30 * (1 - q) ** .8 + .035
    an = 2 * pi * 2.0 * q ** 1.15 + pi * k
    P = LA + np.stack([R * cos(an), -q * LEN, R * sin(an)], 1)
    o = np.stack([cos(an), 0 * q, sin(an)], 1)
    wd = .085 * sin(pi * np.clip(q * .95 + .05, 0, 1)) ** .6
    rows = [P + A(0, 1, 0) * (wd * x)[:, None] + o * (.02 * (1 - x * x)) for x in np.linspace(-1, 1, 6)]
    m.add(water(rows, lambda T_, K: (.95 - .75 * K) * np.minimum(1, T_ * 8) * np.minimum(1, (1 - T_) * 8), .10), n)
fxb('fx_tip', LA, (0, -1, 0), 1.0)
for r in (A(1, 0, 0), A(0, 0, 1)):
    m.add(Geo(np.array([LA + r * .05, LA + A(0, -2.5, 0), LA - r * .05, LA + A(0, .1, 0)]), [(0, 1, 3), (3, 1, 2)], np.array([[1, 1, 1, .95], [.7, .95, 1, 0], [1, 1, 1, .95], [1, 1, 1, 0]], float), mat='fx', sharp=180), 'fx_tip')
# the ray of light that leaves the point and flies on through the rival
for q_, s_ in ((1, 'L'), (-1, 'R')):
    fxb('fx_ray' + s_, END, (0, -1, 0), .5)
    u, c = np.meshgrid(np.linspace(0, 1, 22), np.linspace(0, 1, 11))
    lead = np.stack([1.25 * u, -.62 + .20 * u + .72 * u ** 2.2, .26 * u - .10 * u ** 3], -1)
    trail = np.stack([1.25 * u, .42 - .22 * u + .30 * u ** 2, .26 * u - .10 * u ** 3], -1)
    P = lead + (trail - lead) * c[..., None]; P[..., 2] += .34 * sin(pi * c) * u * (1 - u)
    P[..., 0] *= q_
    e = np.maximum(smoothstep(c, .14, .02), smoothstep(c, .90, .99))
    cl = ramp([(0, W2), (.55, '#4fc4ff'), (1, W1)], (.3 + .7 * u).ravel()) * (1 - e.ravel()[:, None]) + e.ravel()[:, None]
    al = np.maximum(.72 - .25 * u, e)
    f_ = [(i * 22 + j, i * 22 + j + 1, i * 22 + 23 + j, i * 22 + 22 + j) for i in range(10) for j in range(21)]
    m.add(Geo(P.reshape(-1, 3) + END, f_, np.column_stack([cl, al.ravel()]), mat='fx', sharp=180), 'fx_ray' + s_)
    P = np.array([(q_ * .20, -.60, .02), (q_ * .27, -.78, .02), (q_ * .19, -.95, -.02)])                   # lobes
    m.add(fxg(tube(P, [.050, .045, .012], 8, 3, sharp=180), W0, .95).move(*END), 'fx_ray' + s_)
    q = np.linspace(0, 1, 18)
    P = np.stack([.05 * sin(q * 5), .40 + 1.5 * q, .02 + .06 * sin(q * 4)], 1)
    if q_ > 0:
        g = tube(P, .040 * (1 - q) + .004, 8, 1, sharp=180); g.paint(W0)
        g.col[:, 3] = np.clip(1.0 - (g.v[:, 1] - .40) / 1.6, 0, 1); m.add(g.use('fx').move(*END), 'fx_ray' + s_)


def crown(n, R, H_, seed=0, tilt=.62):
    """A splash about +Z: one ring of water whose lip rises in n rounded tongues, tall and short, and leans outwards."""
    k = n * 9
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    w = np.abs(cos(a * n / 2))
    rnd = np.random.default_rng(seed)
    tall = np.array([.72, 1.0, .62, .9])[(np.round(a * n / (2 * pi)).astype(int)) % 4] * (1 + .10 * np.interp(a, np.linspace(0, 2 * pi, 7), rnd.uniform(-1, 1, 7)))
    h = H_ * (.36 + .64 * tall * w ** 2)
    rows = []
    for q in np.linspace(1, 0, 9):
        z = h * q * (1 - .20 * q ** 3)
        rr = R + h * tilt * q ** 1.8
        rows.append(np.stack([rr * cos(a), rr * sin(a), z], 1))
    return water(rows, lambda T_, K: np.where(K < .14, 1, .82 - .62 * K), .13, closed=True)


fxb('fx_splash', END, (0, 1, .15))
m.add(crown(12, .14, .80, 1, .95).aim(END, (0, 1, .15), UP), 'fx_splash')
fxb('fx_star', END)
m.add(star(1.15, 6, .10, W0, W1).aim(END, (0, 1, .4), UP).move(0, .12, .05), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.80, .13, 56, W0, W1, 1, 0).aim(END, (0, 1, .3), UP), 'fx_ring')
DR = []
for i, d in enumerate(fib(9, .4)):
    fxb(f'fx_drop{i}', END)
    DR.append(unit(d * [1, .55, 1] + A(0, .35, .30)))
    m.add(ball(.042 + .016 * (i % 3), 10, 6).grad('#7fd4f5', '#ffffff').move(*END).use('fx'), f'fx_drop{i}')
# on the ground: a rising collar of water, a ring, two sickles that run round
fxb('fx_surge'); m.add(crown(16, .80, .85, 3, .45), 'fx_surge')
fxb('fx_pool'); m.add(disc_ring(1.15, .16, 72, W0, W1, 1, 0, .03), 'fx_pool'); m.add(disc_ring(.90, .05, 72, W0, W1, .9, .2, .03), 'fx_pool')
for k in range(2):
    fxb(f'fx_sick{k}')
    m.add(crescent(1.28, -75 + 180 * k, 75 + 180 * k, .34, (W0, W1, W2), 40).move(0, 0, .75 + .42 * k), f'fx_sick{k}')


# ---------------------------------------------------------------- attack: he couches the lance, a wave lifts him, he glides and pierces
def up_(p, dz):
    """Lift a whole pose off the ground."""
    h = dict(p['hips']); l = h['loc']; h['loc'] = (l[0], l[1], l[2] + dz); p['hips'] = h
    for k in ('leg.L', 'leg.R'):
        t_, po = p['_ik'][k]
        W = m._D(p, 'foot' + k[3:]).to_quaternion()
        m.place(p, k, (t_[0], t_[1], t_[2] + dz), po, W)
    return p


ATT, HIT = 62, 27
DRAW = arms(m.fight(1, .42, .80, 34, 6, (0, .55)), (.10, -1, .10), A(-.36, .22, 1.00), (.55, 0, -1), A(.24, -.46, 1.12), (.9, .2, -.7), (-1, .5, .2))
GLIDE = arms(up_(m.fight(1, .34, .95, 30, 17, (0, -.70)), .10), (.05, -1, .05), A(-.33, -.10, 1.10), (.45, 0, -1), A(.52, -.18, 1.12), (.6, .7, -.5), (-1, .5, .2))
LUNGE = arms(up_(m.fight(-1, .72, 1.42, 52, 19, (0, -2.3)), .05), (.02, -1, -.02), A(-.08, -1.32, 1.14), (.2, 0, -1), A(.60, -.10, 1.10), (.5, .7, .2), (-.8, .3, -.5))
HOLD = arms(m.fight(-1, .74, 1.42, 55, 20, (0, -2.42)), (.03, -1, .0), A(-.07, -1.38, 1.12), (.2, 0, -1), A(.62, -.06, 1.08), (.5, .7, .2), (-.8, .3, -.5))
BACK = arms(m.fight(-1, .20, .75, 26, 6, (0, -.60)), (-.28, -.72, .62), A(-.44, -.50, 1.08), (.8, -.3, -.2), A(.42, -.30, 1.02))
K = m.blink({}, 52)
for s_ in 'LR':
    show(K, 'fx_wave' + s_, (12, (.3, 1, .2), (0, .25, 0)), (18, (1, 1, 1), (0, .05, 0)), (HIT, (1.15, 1, 1.15), (0, -.55, 0)), (HIT + 7, (1.35, 1, .8), (0, -.85, 0)), (HIT + 13, (1.6, 1, .05), (0, -1.05, 0)))
    q_ = 1 if s_ == 'L' else -1
    show(K, 'fx_ray' + s_, (HIT - 2, .15, (0, .9, 0), (0, 0, 0)), (HIT + 2, .85, (0, .1, .05), (0, -26 * q_, 0)), (HIT + 7, 1.15, (0, -1.0, .15), (0, 22 * q_, 0)), (HIT + 12, 1.25, (0, -2.2, .38), (0, -24 * q_, 0)), (HIT + 16, .9, (0, -3.0, .60), (0, 10 * q_, 0)), (HIT + 18, 0, (0, -3.4, .7), (0, 20 * q_, 0)))
show(K, 'fx_run', (13, (.4, 1, .3), (0, .2, 0)), (19, 1, (0, 0, 0)), (HIT, 1, (0, -.55, 0)), (HIT + 8, (1.2, 1, .6), (0, -.85, 0)), (HIT + 13, (.3, 1, .1), (0, -1.0, 0)))
for k in range(2):
    show(K, f'fx_rib{k}', (16, (.4, .1, .4), (0, .75, 0), (0, 0, 0)), (22, (1, .8, 1), (0, .40, 0), (0, 120, 0)), (HIT, (1, 1, 1), (0, -.30, 0), (0, 235, 0)), (HIT + 7, (1.45, 1, 1.45), (0, -.45, 0), (0, 340, 0)), (HIT + 11, (1.7, .1, 1.7), (0, -1.6, 0), (0, 400, 0)))
show(K, 'fx_tip', (HIT - 5, .2, (0, .3, 0)), (HIT - 1, 1.1, (0, -.2, 0)), (HIT + 4, 0, (0, -.9, 0)))
show(K, 'fx_splash', (HIT - 1, .15), (HIT + 3, 1.0), (HIT + 9, (1.35, 1.0, 1.35)), (HIT + 14, (1.6, .05, 1.6)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 7, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.35), (HIT + 10, 1.6), (HIT + 12, 0))
for i, d in enumerate(DR):
    s_ = .75 + .3 * (i % 3)
    show(K, f'fx_drop{i}', (HIT, .4, (0, 0, 0)), (HIT + 6, 1.2, tuple(d * s_)), (HIT + 13, 1.0, tuple(d * s_ * 1.4 - A(0, 0, .18))), (HIT + 17, .8, tuple(d * s_ * 1.55 - A(0, 0, .50))), (HIT + 19, 0, tuple(d * s_ * 1.6 - A(0, 0, .70))))
m.play('attack', ATT, {10: DRAW, 14: DRAW, 20: GLIDE, HIT - 1: LUNGE, HIT + 10: HOLD, 49: BACK}, K,
       wings({0: dict(hang=1), 10: dict(back=.35, hang=.65), 14: dict(back=.6, hang=.4), 21: dict(spread=1), HIT + 9: dict(spread=1), 48: dict(flare=.7, hang=.3), 59: dict(hang=1)}, ripple=lambda f: .05 + .10 * float(smoothstep(f, 14, 20) * smoothstep(f, 44, 34)), L=ATT), hit=HIT)

# ---- defend: he turns the shoulder in, one wing sweeps round before him like a tall shield
DEF, GA, GB = 64, 14, 45
RAISE = arms(m.fight(1, .42, .95, 34, 7, (0, .15)), (-.42, -.12, .90), A(-.52, .16, 1.02), (.7, -.6, .3), A(.24, -.30, 1.22), (1, .1, -.35))
PUSH = arms(m.fight(1, .54, 1.0, 36, 10, (0, .32)), (-.46, -.08, .88), A(-.53, .22, .96), (.7, -.6, .3), A(.24, -.22, 1.16), (1, .1, -.35))
K = m.blink({}, 27, 56, shut=.4)
show(K, 'fx_pool', (GA - 6, .2, (0, 0, 0), (0, 0, 0)), (GA + 2, 1.05, (0, 0, 0), (0, 0, 60)), (26, 1.0), (30, 1.12), (GB, 1.0, (0, 0, 0), (0, 0, 150)), (GB + 7, 1.35, (0, 0, 0), (0, 0, 170)), (GB + 9, 0))
show(K, 'fx_surge', (GA - 4, (1, .1, 1)), (GA + 3, (1.15, 1.05, 1.15)), (GA + 8, (1.18, .72, 1.18)), (27, (1.18, .70, 1.18)), (31, (1.24, 1.0, 1.24)), (37, (1.2, .70, 1.2)), (GB, (1.2, .62, 1.2)), (GB + 8, (1.35, .04, 1.35)))
for k in range(2):
    show(K, f'fx_sick{k}', (GA - 5, .5, (0, 0, -.3), (0, 0, -170)), (GA + 2, 1.0, (0, 0, 0), (0, 0, -50)), (GA + 9, 1.08, (0, 0, .1), (0, 0, 60)), (GA + 14, 0, (0, 0, .15), (0, 0, 120)))
m.play('defend', DEF, {11: RAISE, 23: RAISE, 27: PUSH, 33: RAISE, GB: RAISE}, K,
       wings({0: dict(hang=1), 6: dict(back=.55, hang=.45), GA: dict(screen=1), 27: dict(screen=1), GB: dict(screen=1), GB + 7: dict(back=.45, hang=.55), 59: dict(hang=1)},
             {0: dict(hang=1), GA: dict(flare=.9, hang=.1), GB: dict(flare=.9, hang=.1), 58: dict(hang=1)}, ripple=lambda f: .04 + .05 * float(np.exp(-((f - 28) / 5) ** 2)), L=DEF), guard=(GA, GB))

# ---- summon: closed in his wings like a ray asleep on the sea floor; they burst open, he rises, the wings settle
SUM, OPEN = 62, 27


def kneel(lift=0.0, bow=1.0):
    p = m.stand(1, -6, 1, 0, .4)
    p['hips'] = dict(rot=(7, 0, -8), loc=(0, .10, -(1.84 - lift) * U))
    p['spine'] = (9 * bow, 0, 3); p['chest'] = (9 * bow, 0, 4); p['neck'] = (13 * bow, 0, 0); p['head'] = (15 * bow, 0, 1)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.15, -.32, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.14, .48, an + .14), (-.15, -1, -.8), quat((58, 0, -6)))
    return arms(p, (.0, -.06, 1), A(-.06, -.33, .92), (.9, -.45, 0), A(.09, -.30, .74), (.9, .3, -.5), (-.9, .3, -.5))


RISE = arms(m.stand(1, -4, 1.15, 0, .5), (-.18, -.30, .95), A(-.36, -.40, 1.36), (.85, -.5, .1), A(.52, -.16, 1.18), (.8, .5, -.6), (-1, .1, -.5))
RISE['head'] = (-9, 0, 0); RISE['chest'] = (-7, *RISE['chest'][1:])
K = {}
for f_, v in ((1, .06), (18, .06), (24, 1.25), (36, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_pool', (3, .15, (0, 0, 0), (0, 0, 0)), (12, .80, (0, 0, 0), (0, 0, 90)), (OPEN - 4, .70, (0, 0, 0), (0, 0, 200)), (OPEN + 3, 1.25, (0, 0, 0), (0, 0, 260)), (OPEN + 12, 1.55, (0, 0, 0), (0, 0, 300)), (OPEN + 15, 0))
for k in range(2):
    show(K, f'fx_sick{k}', (4, .35, (0, 0, -.65), (0, 0, 0)), (14, .80, (0, 0, -.35), (0, 0, 150)), (OPEN - 4, .72, (0, 0, .15), (0, 0, 290)), (OPEN + 2, 1.15, (0, 0, .2), (0, 0, 380)), (OPEN + 6, 0, (0, 0, .2), (0, 0, 430)))
show(K, 'fx_surge', (OPEN - 5, (.6, .1, .6)), (OPEN + 1, (1.1, 1.35, 1.1)), (OPEN + 6, (1.35, 1.0, 1.35)), (OPEN + 13, (1.6, .03, 1.6)))
o_ = tuple(A(0, .1, 1.7) - END)
for s_, q_ in (('L', 1), ('R', -1)):
    show(K, 'fx_ray' + s_, (OPEN - 1, .1, o_, (-78, 0, 0)), (OPEN + 5, .62, tuple(np.array(o_) + A(0, 0, .55)), (-74, -20 * q_, 0)), (OPEN + 11, .75, tuple(np.array(o_) + A(0, .1, 1.15)), (-70, 18 * q_, 0)), (OPEN + 17, .5, tuple(np.array(o_) + A(0, .2, 1.7)), (-66, -18 * q_, 0)), (OPEN + 20, 0, tuple(np.array(o_) + A(0, .2, 1.9)), (-66, 0, 0)))
for i in range(9):
    a_ = 2 * pi * i / 9
    b_ = A(.7 * cos(a_), .7 * sin(a_), .5) - END
    show(K, f'fx_drop{i}', (OPEN, .4, tuple(b_)), (OPEN + 7, 1.2, tuple(b_ + A(.75 * cos(a_), .75 * sin(a_), .9 + .2 * (i % 3)))), (OPEN + 15, 1.0, tuple(b_ + A(1.0 * cos(a_), 1.0 * sin(a_), .7))), (OPEN + 21, 0, tuple(b_ + A(1.1 * cos(a_), 1.1 * sin(a_), 0))))
KN = kneel()
m.play('summon', SUM, {0: KN, 17: KN, 23: kneel(.15, .6), OPEN + 6: RISE, OPEN + 13: RISE, SUM: READY}, K,
       wings({0: dict(wrap=1), 19: dict(wrap=1), 24: dict(part=1), OPEN + 3: dict(spread=1), OPEN + 11: dict(spread=.9, flare=.1), 52: dict(hang=.9, flare=.1), 60: dict(hang=1)}, ripple=lambda f: .02 + .08 * float(smoothstep(f, 24, 30) * smoothstep(f, 52, 40)), L=SUM))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        V = dict(body=('body', 20, 5), back=('body', 160, 8), head=('head', 25, 4), headb=('head', 150, 12), front=('head', 0, 0), chest=('chest', 20, 4), up1=('body', -135, 58), up2=('body', 45, 58), side=('body', 90, 5),
                 torso=((A(0, 0, 1.25), .95), 20, 5), hip=((A(0, 0, .9), .9), 20, 5), leg=((A(0, 0, .4), .9), 20, 5), hand=((A(-.42, -.3, 1.0), .5), -30, 5))
        a = [x for x in sys.argv[2:]]
        clip = a[0] if a and a[0] in m.clips else None
        fr = [int(x) for x in a if x.isdigit()]
        v = [V[x] for x in a if x in V] or [V['body'], V['back']]
        if fr:
            v = [v[0]] * len(fr)
        m.preview(sys.argv[1], v, clip or 'idle', fr or 0, size=560 if len(v) > 3 else 800)
    else:
        m.finish(card=dict(clip='attack', frame=24, yaw=25, pitch=-5, zoom=1.56, shift=(.09, -.025)), ao_tint='#1a2f5e', ao=0 if '--draft' in sys.argv else .5, soft=1)
