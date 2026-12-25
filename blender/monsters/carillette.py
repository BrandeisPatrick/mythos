"""Carillette, Music-Box Dancer: a duellist on the point of one foot, above an open music box. A skirt like a flat disc of copper leaves cut as
cogs, a smooth ivory mask, a knot of coiled copper wire held by a steel comb, and a comb of steel tongues as a fan in either hand: they are her
blades. The key in her back is a treble clef. The eight leaves of the lid lie round the box, their crimson velvet up; when they rise she is safe.
Attack: she leaves the box in a pirouette and the fans cut; defend: the lid closes round her.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch

_Form = human.Form
human.Form = lambda m_, fn, nu=96, nv=54: _Form(m_, fn, min(nu, 92), min(nv, 52))       # a coarser head: the triangles are needed elsewhere

m = Human('carillette', 'Carillette, Music-Box Dancer', H=1.62, build='f', deck='Clockwork', role='small', attribute='LIGHT', type='Machine', level=4, atk=1700, defense=1300,
          accent='#ffb3c4', range='melee', reach=3.0,
          lore='Her box was opened once at every coronation, and once too often. The tune is eleven notes long; nobody she has danced for could say what the twelfth would have been.')
U, S = m.U, m.S
C0, C1, C2, C3 = '#a4502b', '#d47c50', '#f2a077', '#ffd6bb'             # polished copper, dark to light
BR0, BR, BR1 = '#b87a2c', '#edbb58', '#ffe6a6'                          # brass
IV0, IV, IV1 = '#c9c6c0', '#efece6', '#ffffff'                          # ivory enamel
R0, R1, R2 = '#6d0f2a', '#c22a4e', '#ff7f98'                            # crimson velvet
ST0, ST, ST1 = '#8f9aa8', '#d6dde6', '#ffffff'                          # steel of the combs
W1 = '#7c4129'
EM, EM1 = '#ff9db4', '#fff0ec'                                          # rose light
SUIT = '#7a4634'
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
IVR = lambda t: ramp([(0, IV0), (.5, IV), (1, IV1)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))
unitr = lambda P: P / (np.linalg.norm(P, axis=-1, keepdims=True) + 1e-12)
ZC = lambda z: m.M(np.stack([0 * np.asarray(z, float), 0 * np.asarray(z, float), np.asarray(z, float) / 100], -1))[..., 2]      # height of the 164 cm person -> metres


# ---------------------------------------------------------------- shapes of our own (as in fusilex.py)
def gearring(R, r_in, n, h, t, bev=.16, k=6):
    """A cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * k
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    s = np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5
    ro = R + h * smoothstep(s, 0, 1)
    b = t * bev * 2
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    M_ = len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % M_) * k + (j + 1) % k, ((i + 1) % M_) * k + j) for i in range(M_) for j in range(k)]
    g = Geo(v, f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def turned(prof, seg=28, col=BR, mat='metal', res=1):
    return lathe(prof, seg, res, 180).paint(col).use(mat)


def knob(p, n, r, bone=None, w=None, col=BR, seg=12):
    """A domed button with a rolled foot; r in heads."""
    r = r * U
    g = lathe([(r, -.35 * r), (r * 1.05, .02 * r), (r * .80, .30 * r), (r * .48, .54 * r), (0, .64 * r)], seg, 1, 180)
    g = g.aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col).use('metal')
    return m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))


def ember(p, n, r, bone=None, w=None, set_=BR):
    """A round light in a rolled brass setting; r in heads."""
    r = r * U
    up = UP if abs(unit(n)[2]) < .9 else FRONT
    put = (lambda g: m.add(g, bone)) if bone else (lambda g: m._put(g, np.tile(w, (len(g.v), 1))))
    put(lathe([(1.30 * r, -.4 * r), (1.38 * r, .0), (1.25 * r, .24 * r), (1.02 * r, .16 * r), (.96 * r, -.1 * r)], 22, 1, 180).aim(p, n, up).paint(set_).use('metal'))
    g = lathe([(1.0 * r, .0), (.88 * r, .26 * r), (.55 * r, .46 * r), (0, .54 * r)], 20, 1, 180)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.45, EM1), (1, '#ee6a86')], np.hypot(g.v[:, 0], g.v[:, 1]) / r)
    put(g.aim(p, n, up).use('glow:' + EM))


def sheet(fn, nu=13, nv=9, t=.010, top=None, under=None, rim=BR, rimw=.10, up=None):
    """A curved leaf with thickness and closed edges. fn(u, v) -> points, u -1..1 across, v 0..1 along; its shown face looks to `up`.
    top(u, v), under(u, v) -> colours; the rim is brass."""
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv))
    e = 3e-3
    P = fn(u, v)
    N = unitr(np.cross(fn(u + e, v) - fn(u - e, v), fn(u, np.minimum(v + e, 1)) - fn(u, np.maximum(v - e, 0))))
    turn = up is not None and (N @ np.asarray(up, float)).mean() < 0
    N = -N if turn else N
    edge = np.maximum(np.abs(u), np.where(v > .5, 2 * v - 1, 0))
    th = (t / 2 * np.sqrt(np.clip(1.06 - edge ** 10, .15, 1)))[..., None]
    A_, B_ = (P + N * th).reshape(-1, 3), (P - N * th).reshape(-1, 3)
    k = nu * nv
    F = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nv - 1) for j in range(nu - 1)]
    F += [tuple(x + k for x in f[::-1]) for f in F]
    loop = [j for j in range(nu)] + [i * nu + nu - 1 for i in range(1, nv)] + [(nv - 1) * nu + j for j in range(nu - 2, -1, -1)] + [i * nu for i in range(nv - 2, 0, -1)]
    for a, b in zip(loop, loop[1:] + loop[:1]):
        F.append((b, a, a + k, b + k))
    g = Geo(np.vstack([A_, B_]), [f[::-1] for f in F] if turn else F, sharp=180)
    U_, V_ = np.tile(u.ravel(), 2), np.tile(v.ravel(), 2)
    g.col[:k, :3] = top(U_[:k], V_[:k]); g.col[k:, :3] = (under or top)(U_[k:], V_[k:])
    if rim:
        g.tint(rim, smoothstep(np.tile(edge.ravel(), 2), 1 - rimw * 1.6, 1 - rimw * .6))
    g.u, g.t = U_, V_
    return g


# ---------------------------------------------------------------- body
m.hands(left=195, right=195)
m.suit(SUIT, lines=False)
H = m.HC

# ---- the mask: smooth ivory from brow to chin, a narrow slit, one crimson tear
F = m.helm((C0, C1, C2), eye=EM, trim=BR, slant=.44, slit=.80, crest=False, holes=False, mat='bone', void='#1c0a10', brow_=(IV, IV1), visor=lambda c: ramp([(0, IV0), (.45, IV), (1, IV1)], (c.z - 139) / 12),
           keel=.075, muzzle=.030, wide=.90, jaw=.34, top=.53, brow=.020)


def on_mask(pts, off, fine=8):
    q = spline(np.array(pts, float), fine)
    h = [a for a in (F.spot(x, z) for x, z in q) if a]
    P, N = np.array([a[0] for a in h]), np.array([a[1] for a in h])
    return P + N * off * U, N


line = lambda pts, off, r, col, prof=(.25, 1, .25), mat='bone': (lambda P, N: m.add(cord(P, N, r * U * np.interp(np.linspace(0, 1, len(P)), [0, .5, 1], prof), .5, False, None, col, 8, mat), 'head'))(*on_mask(pts, off))
for q_ in (1, -1):
    line([(q_ * 2.0, 149.6), (q_ * 4.6, 149.2), (q_ * 7.4, 151.0)], .058, .011, R1)       # a painted line below the eye
    line([(q_ * 7.6, 149.2), (q_ * 6.6, 145.4), (q_ * 4.4, 142.0), (q_ * 1.6, 140.6)], .058, .010, BR, (1, 1, .4), 'metal')
line([(4.5, 148.6), (4.4, 146.8), (4.2, 144.6)], .060, .022, R1, (.2, .7, 1))              # the tear
for q_ in (1, -1):                                                       # small cogs at the ears
    p = H + A(q_ * .425, .0, -.02) * U
    m.add(gearring(.085 * U, .04 * U, 11, .020 * U, .034 * U, k=5).paint(BR).use('metal').aim(p + A(q_ * .030, 0, 0) * U, A(q_, -.10, 0), UP), 'head')
    ember(p + A(q_ * .040, 0, 0) * U, A(q_, -.10, 0), .046, 'head')
    g = lathe([(0, .02), (.018, .015), (.030, -.03), (.034, -.065), (.024, -.095), (0, -.105)], 16, 2, 180).scale(U * 1.6).paint(R1)       # a drop hangs from each
    m.add(g.use('bone').move(*(p + A(q_ * .05, -.01, -.14) * U)), 'head')
# the hair: copper wire laid back from the brow in even strands, wound to a knot
for k in range(17):
    a0 = (k - 8) * .185
    pts = []
    for q in np.linspace(0, 1, 9):
        el = .52 + (1.18 - .52) * sin(q * pi * .5) if q < .5 else None
        az = a0 * (1 - q) ** .8 + pi * 0
        th = .62 + q * 1.75                                              # from the brow over the crown to the knot
        d = A(sin(a0) * cos(th - .62) * .95 * (1 - .75 * q), -cos(th), sin(th))
        pts.append(H + unit(d) * A(.425, .47, .50) * U * 1.13)
    P = np.array(pts)
    N = unitr(P - H)
    g = cord(P, N, .066 * U * np.interp(np.linspace(0, 1, 9), [0, .15, .8, 1], [.6, 1, .95, .7]), .75, False, None, C1, 8, 'metal')
    g.col[:-2, :3] = np.repeat(ramp([(0, C2), (.4, C1), (.65, C3), (1, C0)], np.linspace(0, 1, 9)), 8, 0)
    m.add(g, 'head')
KN = H + A(0, .47, .42) * U
for k in range(15):                                                      # and drawn up from the nape
    az = pi + (k - 7) * .215
    P0 = H + A(sin(az) * .445, -cos(az) * .505, -.40 + .30 * (abs(k - 7) / 7) ** 1.5) * U
    q = np.linspace(0, 1, 8)
    mid_ = H + unit(A(sin(az) * .85, -cos(az), .30)) * A(.475, .535, .52) * U
    P = (1 - q)[:, None] ** 2 * P0 + (2 * q * (1 - q))[:, None] * (mid_ * 1.0 + (mid_ - (P0 + KN) / 2) * .9) + q[:, None] ** 2 * (KN - A(0, .06, .04) * U)
    g = cord(P, unitr(P - H), .060 * U * np.interp(q, [0, .15, .75, 1], [.55, 1, .95, .6]), .75, False, None, C1, 8, 'metal')
    g.col[:-2, :3] = np.repeat(ramp([(0, C0), (.45, C1), (.65, C3), (1, C1)], q), 8, 0)
    m.add(g, 'head')
KD = unit(A(0, 1, .72))
m.add(ball(.205 * U, 18, 12).move(*KN).paint(C0).use('metal'), 'head')
for k, (r_, h_, w_) in enumerate(((.195, -.02, .070), (.185, .075, .066), (.145, .150, .058), (.080, .200, .050))):       # the knot: a coil of wire
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    M_ = np.array([np.cross(KD, A(1, 0, 0)), A(1, 0, 0)])
    P = KN + KD * h_ * U + np.outer(cos(t), M_[0]) * r_ * U + np.outer(sin(t), M_[1]) * r_ * U
    N = unitr(P - KN - KD * h_ * .6 * U)
    g = cord(P, N, w_ * U, 1, True, None, C1, 8)
    g.col[:, :3] = ramp([(0, C1), (1, C3)], np.repeat(.5 + .5 * sin(t * 3 + k), 8))
    m.add(g, 'head')
ember(KN + KD * .235 * U, KD, .050, 'head')
CB = H + A(0, .16, .40) * U                                              # the comb that stands in it: steel tongues in an arch, the middle ones highest
for k in range(11):
    a = (k - 5) * .205
    d = unit(A(sin(a) * 1.0, .26, cos(a)))
    L_ = (.74 - .30 * (abs(k - 5) / 5) ** 1.6) * U
    o = CB + A(sin(a) * .30, 0, cos(a) * .10) * U
    P = np.array([o + d * L_ * q for q in np.linspace(0, 1, 5)])
    g = sweep(P, FRONT, .034 * U * np.array([1, 1, 1, .95, .55]), .013 * U, 0, 8)
    g.col[:, :3] = ramp([(0, ST), (.5, ST1), (1, ST1)], g.t)
    m.add(g.use('metal'), 'head')
    m.add(ball(.034 * U, 10, 7).move(*(P[-1] + d * .012 * U)).paint(R1 if k % 2 else BR).use('bone' if k % 2 else 'metal'), 'head')
a = np.linspace(-1.12, 1.12, 21)
P = CB + np.stack([sin(a) * .50, .02 + 0 * a, .10 * cos(a) + .17 * cos(a)], 1) * U
m.add(cord(P, A(0, -1, .1), .046 * U, .8, False, None, BR, 8), 'head')
m.add(cord(P + FRONT * .034 * U, A(0, -1, .1), .016 * U, .8, False, None, R1, 6, 'bone'), 'head')

# ---------------------------------------------------------------- bodice: ivory enamel over copper, laced with brass
m.gorget((C0, C2), 1, BR, high=140.4, wide=1.02, mat='metal', point=1.2)
m.shell(lambda c: lo(c.z - 97, 137.5 - c.z, c.trunk + 1.5), .034, lambda c: CU((c.z - 96) / 36), None, mat='metal', relax=14)
wd = lambda z: np.interp(z, [98, 102, 110, 118, 126, 131, 134], [1.2, 2.2, 3.4, 5.2, 7.6, 7.2, 5.2])
m.shell(lambda c: lo(wd(c.z) - c.ax, c.z - 98.5, 133.5 - c.z, 2 - c.y), .062, lambda c: IVR((c.z - 94) / 32), BR, mat='bone', relax=14, trim_r=.014)      # an ivory front, narrow at the waist
m.shell(lambda c: lo(c.z - 122.5 - .30 * np.maximum(8 - c.ax, 0), 136.0 - c.z, c.trunk + 1.5, c.y - 1), .050, lambda c: CU((c.z - 116) / 18), BR, mat='metal', relax=10, trim_r=.011)
p, n, w = m.spot(0, 122.4)
o = p + n * .085 * U
m._put(gearring(.120 * U, .06 * U, 12, .028 * U, .040 * U, k=5).paint(BR).use('metal').aim(o, n, UP), np.tile(w, (12 * 5 * 8, 1)))
ember(o + n * .012 * U, n, .066, w=w)
for z in (114.4, 109.4, 104.6):
    p, n, w = m.spot(0, z)
    knob(p + n * .072 * U, n, .040, w=w)
# ---- arms: round caps, ivory sleeves, copper gauntlets, brass joints
for q_, sfx in SIDES:
    s_ = m.P['shoulder'] * [q_, 1, 1]
    e = unit(A(q_ * .72, -.02, .69))
    o = s_ + A(q_ * -.01, 0, -.04) * U
    R = .40 * U
    half = lambda g_, sfx=sfx: weigh(g_, chest=.35, **{'upper_' + sfx[1]: .65})
    ph = np.linspace(0, 1.36, 11)
    pf = [(R * sin(x), R * .84 * cos(x)) for x in ph] + [(R * sin(1.36) + .010 * U, R * .84 * cos(1.42)), (R * .90, R * .16), (R * .5, R * .60), (R * .05, R * .70)]
    g = lathe(pf, 36, 1, 180)
    lob = np.arctan2(g.v[:, 1], g.v[:, 0])
    g.v[:, :2] *= (1 + .030 * cos(lob * 9) * smoothstep(R * .84 - g.v[:, 2], .05 * R, .6 * R))[:, None]      # fluted like a shell
    g.col[:, :3] = ramp([(0, C0), (.5, C1), (1, C2)], .55 + .35 * cos(lob * 9) + .1 * g.v[:, 2] / R)
    m.add(half(g.use('metal').aim(o, e, FRONT)))
    t = np.linspace(0, 2 * pi, 40, endpoint=False)
    P = np.stack([R * 1.0 * cos(t), R * 1.0 * sin(t), 0 * t + R * .84 * cos(1.37)], 1)
    m.add(half(cord(P, np.stack([cos(t), sin(t), 0 * t + .4], 1), .022 * U, 1, True, None, BR, 8).aim(o, e, FRONT)))
    ember(o + e * R * .83, e, .062, w=np.array([.35 if b == 'chest' else .65 if b == 'upper' + sfx else 0 for b in human.BODY]))
    el = m.P['elbow'] * [q_, 1, 1]
    d = unit(m.P['wrist'] * [q_, 1, 1] - m.P['shoulder'] * [q_, 1, 1])
    m.add(ball((.118 * U, .118 * U, .118 * U), 18, 12).move(*el).paint(BR).use('metal'), 'fore' + sfx)
    g = turned([(.118, -.10), (.150, -.095), (.156, -.075), (.150, -.055), (.116, -.050)], 24, C2).scale(U)
    m.add(g.aim(el - d * .05 * U, -d, FRONT), 'upper' + sfx)
    m.add(turned([(.116, -.10), (.146, -.095), (.152, -.075), (.146, -.055), (.116, -.050)], 24, C2).scale(U).aim(el + d * .05 * U, d, FRONT), 'fore' + sfx)
m.shell(lambda c: lo((c.up - .20) * 29, (.96 - c.up) * 29, c.arm + 1.5), .026, lambda c: CU(1.0 - .5 * c.up), None, mat='metal', relax=8)
m.shell(lambda c: lo((c.fo - .05) * 24, (.96 - c.fo) * 24, c.arm), .030, lambda c: CU(1.0 - .5 * c.fo), None, mat='metal', relax=8, trim_r=.011, lift=lambda c: .045 * smoothstep(c.fo, .62, .14))
m.shell(lambda c: lo((c.fo - .64) * 24, (1.0 - c.fo) * 24, c.arm), .056, lambda c: ramp([(0, R1), (1, R0)], (c.fo - .6) * 2), BR, mat='bone', relax=6, trim_r=.012, lift=lambda c: .040 * smoothstep(c.fo, .94, .64))

# ---------------------------------------------------------------- legs: ivory and copper in turn, brass at the knee, shoes for the point
m.shell(lambda c: lo(98.5 - c.z, (.40 - c.th) * 40, 26 - c.ax), .020, lambda c: ramp([(0, R1), (1, R0)], (c.z - 70) / 28), None, mat='skin', relax=6)
m.shell(lambda c: lo((c.th - .24) * 40 + 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.95 - c.th) * 40, c.leg + 3), .040, lambda c: CU(1.0 - .7 * c.th), BR, mat='metal', relax=8, trim_r=.012)
m.shell(lambda c: lo((c.sh - .03) * 37, (.99 - c.sh) * 37, c.leg), .038, lambda c: CU(1.05 - .7 * c.sh), BR, mat='metal', relax=8, trim_r=.012)
for t_, c_, w_ in ((.44, BR, .016), (.50, IV, .030), (.56, BR, .016)):       # a garter of ivory and brass, a pair of bands under the knee
    m.seam(lambda c, t_=t_: (c.th - t_) * 40, lambda c: c.leg + 3, .046, c_, w_, 'metal' if c_ == BR else 'bone')
for t_, c_ in ((.20, BR), (.26, R1)):
    m.seam(lambda c, t_=t_: (c.sh - t_) * 37, lambda c: c.leg, .044, c_, .015, 'metal' if c_ == BR else 'bone')
for t_, c_ in ((.30, BR), (.36, R1)):
    m.seam(lambda c, t_=t_: (c.fo - t_) * 24, lambda c: c.arm, .060, c_, .014, 'metal' if c_ == BR else 'bone', lift=lambda c: .030 * smoothstep(c.fo, .62, .14))
    m.seam(lambda c, t_=t_: (c.up - t_ - .22) * 29, lambda c: c.arm + 1.5, .034, c_, .014, 'metal' if c_ == BR else 'bone')
_n0 = len(m.parts)
m.shoes(C1, C0, trim=None)
for g in m.parts[_n0:_n0 + 2]:
    g.decimate(1500); g.col[:, :3] = ramp([(0, R0), (.5, R1), (1, R1)], np.clip(3.0 * g.v[:, 2] / U, 0, 1)); g.use('bone')
for q_, sfx in SIDES:
    kn = m.P['knee'] * [q_, 1, 1]
    m.add(ball((.185 * U, .185 * U, .185 * U), 20, 12).move(*kn).paint(BR).use('metal'), 'shin' + sfx)
    o = m.limb('shin' + sfx, np.array([.0]), np.array([0.]), np.array([.030 * U]))[0]
    g = turned([(.140, -.07), (.165, -.03), (.135, .030), (.07, .056), (0, .060)], 26, IV, 'bone', 2).scale(U)
    m.add(g.aim(o, FRONT, UP), 'shin' + sfx); ember(o + FRONT * .048 * U, FRONT, .050, 'shin' + sfx)
    for i, (tt, col) in enumerate(((.60, R1), (.69, R1), (.78, R1), (.87, R1))):       # the ribbons of the shoe cross on the shin
        t = np.linspace(0, 2 * pi, 22, endpoint=False)
        P = m.limb('shin' + sfx, tt + .045 * sin(t) * (-1) ** i, t, np.full(22, .052 * U))
        c_ = kn + (m.P['ankle'] * [q_, 1, 1] - kn) * tt
        m.add(cord(P, unitr((P - c_) * [1, 1, 0]), .030 * U, .45, True, None, col, 6, 'bone'), 'shin' + sfx)

# ---------------------------------------------------------------- the skirt: a flat disc in three layers, every leaf cut like a cog
CY_ = m.P['hips'][1]
ZW = ZC(99.0)
NL = 12
for i in range(NL):
    a = 2 * pi * i / NL
    r = A(sin(a), -cos(a), 0)
    o = A(0, CY_, ZW) + r * A(.50, .42, 0) * U
    m.bone(f'tu{i}', o, o + (r * .9 - UP * .25) * .9 * U, 'hips')
    m.soft.append(dict(bones=[f'tu{i}'], w=.85, gain=.35, amp=1.1, phase=-a, axis=(cos(a), sin(a), 0), most=16))
lay = dict(lo=(0, 1.98, 17.5, -.10, .30, 3), mid=(.5, 1.62, 16.5, .02, .22, 3), hi=(0, 1.16, 17.0, .12, .15, 2))     # turn, radius, half angle, height, droop, teeth
for nm, (tn_, R_, hf, z_, dr_, nt) in lay.items():
    for i in range(NL):
        a0 = 2 * pi * (i + tn_) / NL

        def fn(u, v, a0=a0, R_=R_, hf=hf, z_=z_, dr_=dr_, nt=nt, i=i):
            tooth = smoothstep(np.clip(-cos(u * nt * pi * .98) * 1.5, -1, 1) * .5 + .5, 0, 1) if nt == 3 else smoothstep(np.clip(cos(u * nt * pi) * 1.5, -1, 1) * .5 + .5, 0, 1)
            v = np.clip(v, 0, 1)
            rr = .40 + (R_ - .40) * v * (1 + .085 * tooth * v ** 6)
            a = a0 + math.radians(hf) * u * (1 - .16 * v ** 3 * np.abs(u) ** 4) * (.98 + .10 * (1 - v))
            z = z_ * smoothstep(v, 0, .35) - dr_ * v ** 1.8 - .055 * u ** 2 * v + .035 * u * v                          # a little twisted: each edge lies on its neighbour
            return np.stack([sin(a) * rr * U, CY_ - cos(a) * rr * .97 * U, ZW + z * U], -1)
        ivory = nm == 'mid'
        g = sheet(fn, 13, 9, .030 * U, (lambda u, v: IVR(.25 + .75 * v)) if ivory else (lambda u, v: CU(.30 + .70 * v - .15 * np.abs(u))), lambda u, v: ramp([(0, R0), (1, R1)], v), BR, .11, UP)
        k0, k1 = int(math.floor(i + tn_)) % NL, int(math.ceil(i + tn_)) % NL
        up = smoothstep(g.t, 0, .35)
        m.add(weigh(g, hips=1 - up, **({f'tu{k0}': up} if k0 == k1 else {f'tu{k0}': up * .5, f'tu{k1}': up * .5})).use('bone' if ivory else 'metal'))
        if nm != 'mid':
            c = fn(np.array(0.), np.array(.80 if nm == 'lo' else .72))
            knob(c + UP * .020 * U, UP, .046 if nm == 'lo' else .038, w=None, bone=f'tu{k0}', col=BR if nm == 'lo' else R1)
t = np.linspace(0, 2 * pi, 60, endpoint=False)
P = np.stack([sin(t) * .60, -cos(t) * .55, 0 * t + .16], 1) * U + A(0, CY_, ZW)
m.add(cord(P, unitr((P - A(0, CY_, 0)) * [1, 1, 0]), .055 * U, 1, True, None, BR, 8), 'hips')
m.add(cord(P + UP * .075 * U, unitr((P - A(0, CY_, 0)) * [1, 1, 0]), .030 * U, 1, True, None, R1, 8, 'bone'), 'hips')
f_ = A(0, CY_ - .57 * U, ZW + .20 * U)
m.add(gearring(.14 * U, .07 * U, 12, .032 * U, .045 * U, k=5).paint(BR).use('metal').aim(f_, unit(FRONT + UP * .25), UP), 'hips')
ember(f_ + unit(FRONT + UP * .25) * .02 * U, unit(FRONT + UP * .25), .080, 'hips')

# ---------------------------------------------------------------- the key in her back: a treble clef of brass
p, n, w = m.spot(0, 118.0, back=True)
NB = unit(A(0, 1, .10))
BC = p + NB * .075 * U
m.add(turned([(0, -.06), (.17, -.06), (.19, -.03), (.185, .01), (.15, .035), (.10, .040), (0, .040)], 32, C1).scale(U).aim(BC, NB, UP), 'chest')
m.bone('key', BC, BC + NB * .3 * U, 'chest')
m.add(gearring(.115 * U, .04 * U, 12, .026 * U, .036 * U, k=5).paint(BR).use('metal').aim(BC + NB * .055 * U, NB, UP), 'key')
m.add(turned([(.045, .04), (.060, .08), (.042, .12), (.040, .34), (.062, .37), (.066, .42), (.040, .45), (0, .455)], 18, BR).scale(U).aim(BC, NB, UP), 'key')
CF = [(.02, -.30), (-.17, -.18), (-.24, .06), (-.10, .27), (.12, .24), (.21, .04), (.10, -.13), (-.06, -.09), (-.09, .06), (.02, .14)]       # the curl
CF = CF[::-1] + [(.24, -.16)] * 0
cl = spline(np.array([(.03, .13), (-.09, .07), (-.07, -.09), (.09, -.13), (.22, .03), (.13, .25), (-.10, .27), (-.25, .06), (-.17, .0 + .42), (.05, .64), (.13, .88), (.04, 1.03), (-.05, .86), (-.02, .55), (.05, .10), (.11, -.34), (.05, -.52), (-.09, -.50), (-.10, -.40)]), 7)
kc = BC + NB * .41 * U - UP * .24 * U
P = kc + np.outer(cl[:, 0] * 1.12 * U, A(-1, 0, 0)) + np.outer(cl[:, 1] * 1.12 * U, unit(np.cross(NB, A(1, 0, 0)) * (1 if np.cross(NB, A(1, 0, 0))[2] > 0 else -1)))
k = np.linspace(0, 1, len(P))
g = cord(P, NB, .044 * U * np.interp(k, [0, .1, .35, .6, .92, 1], [.6, 1, 1.25, .85, 1, 1.5]), .85, False, None, BR, 10)
m.add(g, 'key')
ember(kc + UP * .06 * U + NB * .02 * U, NB, .060, 'key')

# ---------------------------------------------------------------- the fans: combs of steel tongues, long ones low, short ones high
FANS = {}
NT = 11
for q_, sfx in SIDES:
    g_, ax, pn = m.grip[q_]
    fd = unit(np.cross(pn, ax)); fd = fd if fd @ (m.P['palm'] * [q_, 1, 1] - m.P['wrist'] * [q_, 1, 1]) > 0 else -fd       # where the fingers point
    ro = g_ + ax * .020
    b0 = m.bone('fan' + sfx, ro, ro + ax * .2, 'hand' + sfx)
    TN = []
    mid = unit(ax * .92 + fd * .39)                                      # the middle tongue
    sd = unit(np.cross(pn, mid))
    for k in range(NT):
        a = (k - (NT - 1) / 2) * math.radians(13.2)
        d = mid * cos(a) + sd * sin(a)
        L_ = .60 - .021 * k
        b = m.bone(f'to{k}{sfx}', ro, ro + d * .3, b0); TN.append((b, a))
        q = np.linspace(0, 1, 7)
        P = ro + np.outer(.030 + (L_ - .030) * q, d) + pn * .0022 * (k - 5)
        g = sweep(P, pn, np.interp(q, [0, .25, .8, .96, 1], [.010, .024, .034, .026, .012]), np.interp(q, [0, .8, 1], [.0042, .0034, .0018]), .10, 10)
        g.col[:, :3] = ramp([(0, BR), (.20, BR), (.24, ST), (.6, ST1), (1, ST1)], g.t)
        g.tint(ST1, smoothstep(np.abs(g.u), .75, .98) * (g.t > .24) * .8)
        m.add(g.use('metal'), b)
        o = ro + d * L_ * .84 + pn * (.0022 * (k - 5) + .004)
        m.add(ball((.011, .011, .006), 10, 6).aim(o, pn, d).paint(R1).use('bone'), b)
        for r_, w_, c_ in ((.235, .0105, BR), (.262, .0055, R1)):        # the arch that joins them, a piece on each
            aa = np.linspace(-.125, .125, 5)
            Q = ro + np.outer(cos(aa) * r_, d) + np.outer(sin(aa) * r_, np.cross(pn, d)) + pn * .0022 * (k - 5)
            m.add(cord(Q, pn, w_, .8, False, None, c_, 6, 'metal' if c_ == BR else 'bone'), b)
    m.add(turned([(0, -.014), (.022, -.013), (.028, -.004), (.028, .004), (.022, .013), (0, .014)], 22, BR).aim(ro + mid * .012, pn, mid), b0)
    ember(ro + mid * .012 + pn * .014, pn, .060, b0); ember(ro + mid * .012 - pn * .014, -pn, .060, b0)
    m.add(rod(np.array([ro - ax * .115, ro - ax * .05, ro + ax * .01]), [.013, .014, .013], 12, 3).paint(R0).use('bone'), b0)
    m.add(ball(.020, 14, 9).move(*(ro - ax * .122)).paint(BR).use('metal'), b0)
    FANS[q_] = (b0, TN, mid, pn, ro)


# ---------------------------------------------------------------- ribbons of crimson from the key
def streamer(name, P, w, n=5, parent='hips', phase=0.0):
    """A long band of silk on its own chain of bones, both faces lit."""
    f = spline(P, 8)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); q /= q[-1]
    at = np.stack([np.interp(np.linspace(0, 1, n + 1), q, f[:, i]) for i in range(3)], 1)
    C = m.chain(name, at, parent)
    m.soft.append(dict(bones=C, w=.32, gain=1.15, amp=4.0, phase=phase, axis=(1, .2, .3), lag=.9, most=58))
    ang = .9 * sin(q * 5 + phase) + .3
    g = sweep(f, np.stack([sin(ang) * .8, 0 * q + .5, cos(ang)], 1), w * U * (.55 + .45 * smoothstep(q, 0, .4)) * (1 - .15 * smoothstep(q, .9, 1)), .020 * U, .08 * sin(q * 8), 14)
    g.col[:, :3] = ramp([(0, R0), (.5, R1), (1, R2)], .45 + .30 * sin(g.t * 15 + g.u * 1.5) + .15 * g.u)
    g.tint(BR1, smoothstep(np.abs(g.u), .74, .88) + smoothstep(np.abs(g.t - .955), .020, .012))
    t = np.clip(g.t, 0, 1) * n
    W, L = {parent: 1 - smoothstep(t, 0, .5)}, len(C)
    for i, b in enumerate(C):
        up = smoothstep(t, 0, .5) if i == 0 else smoothstep(t, i - .5, i + .5)
        W[b] = up * (1 - (smoothstep(t, i + .5, i + 1.5) if i < L - 1 else 0))
    tot = sum(W.values())
    g.w = ('map', {b: v / tot for b, v in W.items()}, 0)
    m.add(g.use('cloth'))


sb = A(0, CY_ + .60 * U, ZW + .22 * U)
m.add(many([ball((.13 * U, .07 * U, .10 * U), 14, 9), ball((.17 * U, .06 * U, .11 * U), 14, 9).move(.19 * U, .02 * U, .03 * U), ball((.17 * U, .06 * U, .11 * U), 14, 9).move(-.19 * U, .02 * U, .03 * U)]).move(*sb).paint(R1).use('cloth'), 'hips')
streamer('riba', [sb, sb + A(.35, .75, -.02) * U, sb + A(.75, 1.65, -.42) * U, sb + A(.95, 2.45, -.55) * U, sb + A(1.35, 3.25, -1.05) * U, sb + A(1.55, 4.05, -1.05) * U], .145, 5, phase=.4)
streamer('ribb', [sb, sb + A(-.30, .80, -.08) * U, sb + A(-.55, 1.70, -.62) * U, sb + A(-.95, 2.40, -.90) * U, sb + A(-1.05, 3.20, -1.45) * U], .130, 5, phase=2.2)

# ---------------------------------------------------------------- the music box: a round plate she stands on, the pinned drum inside, the lid in eight leaves
D0, RB = .175, .40                                                       # height of the deck, radius
m.bone('box', (0, 0, 0), (0, 0, .1))
g = turned([(0, .0), (.40, .0), (.425, .008), (.430, .025), (.415, .040), (.395, .046), (.388, .060), (.388, .120), (.396, .134), (.418, .140), (.428, .152), (.424, .166), (.405, .172), (.372, .172), (.366, .160)], 72, C1)
z = g.v[:, 2]
g.col[:, :3] = CU(.35 + 2.4 * z); g.tint(BR, ((z < .043) | ((z > .131))) * 1.0)
m.add(g, 'box')
for i in range(24):                                                      # the drum shows in the side: rows of pins
    a = 2 * pi * i / 24
    for j, zz in enumerate((.074, .090, .106)):
        if (i * 7 + j * 5) % 3:
            d = A(sin(a + .04 * j), -cos(a + .04 * j), 0)
            m.add(ball(.0095, 8, 6).move(*(d * .390 + UP * zz)).paint(BR1).use('metal'), 'box')
m.bone('deck', (0, 0, .15), (0, 0, .25))
g = turned([(0, .1765), (.150, .1765), (.158, .172), (.166, .168), (.330, .166), (.350, .170), (.364, .164), (.364, .150)], 72, R1, 'cloth')
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = ramp([(0, IV1), (.150, IV), (.156, BR), (.166, BR), (.170, R1), (.320, R0), (.334, BR), (.364, BR)], r_)
m.add(g.use('bone'), 'deck')
for i in range(12):                                                      # twelve notes set in the velvet
    a = 2 * pi * i / 12
    p = A(sin(a) * .248, -cos(a) * .248, .167)
    m.add(turned([(.020, -.004), (.022, .003), (.014, .009), (0, .011)], 14, BR).move(*p), 'deck')
m.add(gearring(.352, .320, 48, .013, .012, k=5).paint(BR).use('metal').move(0, 0, .170), 'deck')
NLID = 8
HL, WL = 2.12, .235                                                      # closed: height of the lid, half width at its foot
SX, SY, SZ = 1 / .90, 1 / .245, 1 / .33                                  # how much a leaf grows from lying to closed (across, along, through)
LIDS = []
prof_h = lambda v: v                                                     # along the leaf
bulge = lambda v: .235 * sin(pi * np.clip(v, 0, 1) ** .80) ** .9 - (RB + .02) * np.clip(v, 0, 1) ** 3.2     # how far it stands outside the hinge when closed
for i in range(NLID):
    a = 2 * pi * (i + .5) / NLID
    r, sdv = A(sin(a), -cos(a), 0), A(cos(a), sin(a), 0)
    hg = r * (RB + .018) + UP * .150
    b = m.bone(f'lid{i}', hg, hg + r * .4, 'box'); LIDS.append((b, a, r, sdv, hg))

    def fn(u, v, r=r, sdv=sdv, hg=hg, i=i):
        v = np.clip(v, 0, 1)
        rad = np.maximum(RB + .02 + bulge(v), .0)                         # radius of the closed bell at this height
        w = rad * math.tan(pi / NLID) * 1.07 * u
        out = bulge(v) - .10 * rad * u ** 2 + (.012 if i % 2 else -.004)
        w = np.where(v > .985, w, w)
        return hg + np.multiply.outer(w / SX, sdv) + np.multiply.outer(v * HL / SY, r) - np.multiply.outer(out / SZ, UP)
    def arms_(u, v, base, line, field):                                  # drawn on the grid itself, so that every line is clean: a rib, an arch, a band
        c = base(u, v)
        on = lambda q, w: np.clip(w, 0, 1)[:, None] * (rgb(q) - c)
        au, iv = np.round(np.abs(u) * 6), np.round(v * 22)
        c = c + on(field, ((au >= 1) & (au <= 3) & (iv > 8) & (iv < 17)) * 1.0)
        c = c + on(line, ((au == 4) & (iv > 2) & (iv < 19)) * 1.0)
        c = c + on(line, (((iv == 3) | (iv == 8) | (iv == 17)) & (au <= 4)) * 1.0)
        return c + on(line, ((au == 0) & (iv > 17)) * 1.0)
    g = sheet(fn, 13, 23, .012, lambda u, v: arms_(u, v, lambda u, v: ramp([(0, R0), (.6, R1), (1, R1)], .15 + .85 * v), BR, R0),
              lambda u, v: arms_(u, v, lambda u, v: CU(.30 + .60 * v), BR, R1), BR, .10, UP)          # velvet looks up, copper and crimson out when it is shut
    m.add(g.use('bone'), b)
    knob(fn(np.array(0.), np.array(.985)) + UP * .008, UP, .075, b)
    m.add(turned([(0, -.055), (.012, -.054), (.012, .054), (0, .055)], 12, BR).aim(hg, sdv, UP), 'box')


# ---------------------------------------------------------------- effects: rose light, notes
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)                              # not on the root: she turns, the light does not


L0, L1, L2 = '#ffffff', '#ffe6d8', '#ff7f9c'                            # light: core, body, edge


def cogline(R, w, teeth=0, h=.10, n=72, al=1.0, cols=(L0, L1, L2)):
    """A cog drawn in light in the XY plane: a bright line w wide with soft edges that runs round R, with round teeth of height h * R."""
    n = teeth * 8 if teeth else n
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + h * smoothstep(np.clip(cos(a * teeth) * 1.8, -1, 1) * .5 + .5, 0, 1)) if teeth else R + 0 * a
    P = np.stack([rr * cos(a), rr * sin(a)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    v, c = [], []
    for k, col, a_ in ((-1, cols[2], 0), (-.42, cols[1], .9), (0, cols[0], 1), (.42, cols[1], .9), (1, cols[2], 0)):
        v.append(np.column_stack([P + N * w * k, 0 * a])); c.append(np.tile(np.append(rgb(col), a_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


RATIO, CARD = .54, dict(clip='summon', frame=48, yaw=16, pitch=2, zoom=1.20, shift=(0, 0))


def shape(outline, c0=None, c1=None, al=.95):
    """A flat shape of light in the XY plane, bright in the middle."""
    o = np.asarray(outline, float); c = o.mean(0); k = len(o)
    v = np.vstack([[*c, 0], np.column_stack([o, 0 * o[:, 0]])])
    col = np.vstack([np.append(rgb(c0 or L0), al), np.tile(np.append(rgb(c1 or L1), al * .85), (k, 1))])
    return Geo(v, [(0, i + 1, (i + 1) % k + 1) for i in range(k)], col, mat='fx', sharp=180)


def note(kind=0, s=.30, c1=None):
    """A note of light in the XZ plane, seen from both sides."""
    t = np.linspace(0, 2 * pi, 16, endpoint=False)
    head = lambda x, z: np.stack([x + .150 * cos(t) * cos(.45) - .098 * sin(t) * sin(.45), z + .150 * cos(t) * sin(.45) + .098 * sin(t) * cos(.45)], 1)
    bar = lambda x, z0, z1: [(x - .018, z0), (x + .018, z0), (x + .018, z1), (x - .018, z1)]
    if kind == 0:                                                        # one with a flag
        g = [shape(head(0, 0), None, c1), shape(bar(.125, .02, .78), None, c1), shape([(.12, .78), (.20, .62), (.34, .50), (.36, .30), (.30, .44), (.12, .60)], None, c1)]
    else:                                                                # two under a beam
        g = [shape(head(-.24, -.04), None, c1), shape(head(.24, .04), None, c1), shape(bar(-.115, .0, .68), None, c1), shape(bar(.365, .06, .78), None, c1), shape([(-.133, .56), (.383, .66), (.383, .80), (-.133, .70)], None, c1)]
    return many(g).scale(s).rot(90, 0, 0)


def whirl(R, w, z, n=30, arcs=3, span=100):
    """Curved cuts of light in the XY plane at height z."""
    g = []
    for k in range(arcs):
        c = crescent(R, 0, span, w, (L0, L1, L2), n, .92)
        g.append(c.rot(0, 0, 360 * k / arcs))
    return many(g).move(0, 0, z)


END = A(0, -3.05, 1.18)                                                  # where the fans strike
fxb('fx_cuta', (0, 0, 1.0))
m.add(whirl(1.10, .30, 1.62), 'fx_cuta')
fxb('fx_cutb', (0, 0, 1.0))
m.add(whirl(1.20, .24, 1.40, span=80), 'fx_cutb')
fxb('fx_stave', (0, -.35, 1.25), FRONT, 1.0)                             # five lines of light from the box to the enemy: she dances along them
q = np.linspace(0, 1, 34)
g = []
for k in range(5):
    y = -.35 - 2.75 * q
    z = 1.02 + .115 * k + .16 * sin(q * 7.0 + .4) + .10 * q
    x = .30 * sin(q * 5.2) * (1 - q)
    v, c = [], []
    for h, a_ in ((-1, 0), (0, 1), (1, 0)):
        v.append(np.stack([x + (k - 2) * .02, y, z + .022 * h], 1)); c.append(np.column_stack([ramp([(0, L2), (.4, L1), (1, L0)], q), a_ * np.minimum(1, q * 5) * .95]))
    g.append(Geo(np.vstack(v), [(j * 34 + i, j * 34 + i + 1, (j + 1) * 34 + i + 1, (j + 1) * 34 + i) for j in range(2) for i in range(33)], np.vstack(c), mat='fx', sharp=180))
m.add(many(g), 'fx_stave')
NOTES = []
for i in range(9):
    fxb(f'fx_note{i}', (0, 0, 1.2))
    m.add(note(i % 2, .34 + .05 * (i % 3), (L1, '#ffd9a0', L2)[i % 3]).move(0, 0, 1.2), f'fx_note{i}')
fxb('fx_star', END)
m.add(many([star(1.10, 8, .12, L0, L1), star(.62, 11, .22, L0, L1).rot(0, 0, 12).move(0, 0, .02)]).aim(END, FRONT, UP), 'fx_star')
fxb('fx_slash', END)                                                     # the two fans cross
g = []
for s1 in (1, -1):
    c = crescent(1.05, -62, 62, .34, (L0, L1, L2), 30, .95)
    g.append(c.move(0, -.88, 0).rot(0, 0, s1 * 52))
m.add(many(g).aim(END + FRONT * .05, FRONT, UP), 'fx_slash')
for k in range(3):
    fxb(f'fx_wave{k}', END)
    m.add(cogline(.62, .055 - .012 * k, (22, 0, 22)[k], .10, n=54).aim(END + A(0, .10 * k, 0), FRONT, UP), f'fx_wave{k}')
fxb('fx_floor', (0, 0, .02))                                             # a round stave on the floor with its notes
g = [cogline(.98 + .075 * k, .016, n=64) for k in range(5)]
for i in range(8):
    a = 2 * pi * i / 8
    g.append(note(i % 2, .30, L0).rot(-90, 0, 0).move(0, .98 + .10 * (i % 4), .012).rot(0, 0, math.degrees(a)))
m.add(many(g).move(0, 0, .02), 'fx_floor')
GC = A(0, -.98, 1.18)
fxb('fx_guard', GC)
m.add(many([cogline(.92, .050, 26, .08), cogline(.78, .020, n=54)]).aim(GC, FRONT, UP), 'fx_guard')
fxb('fx_clash', GC)
m.add(many([star(.90, 11, .13, L0, L1), cogline(.36, .045)]).aim(GC + FRONT * .10, FRONT, UP), 'fx_clash')
for k in range(3):                                                       # the box rings: hoops of sound that climb the closed lid
    fxb(f'fx_hoop{k}', (0, 0, .5))
    m.add(cogline(.80, .040, n=60).move(0, 0, .5), f'fx_hoop{k}')

# ---------------------------------------------------------------- posture and moves
an_ = m.P['ankle'][2]
LIFT = .062                                                              # how much higher the ankle is on the point


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def fan(p, q_, at, tip, face, pole):
    """A hand with its fan: the root of the fan at `at`, its middle tongue along `tip`, its flat side to `face`."""
    b0, _, mid, pn, ro = FANS[q_]
    t = unit(tip); f = np.asarray(face, float); f = unit(f - t * (f @ t))
    M0, M1 = np.stack([mid, pn, np.cross(mid, pn)], 1), np.stack([t, f, np.cross(t, f)], 1)
    W = Matrix((M1 @ M0.T).tolist()).to_quaternion()
    n = '.L' if q_ > 0 else '.R'
    w0 = Vector(m.bones['hand' + n][0])
    m.place(p, 'arm' + n, Vector(at) - W @ (Vector(ro) - w0), pole, W)
    return p


def dancer(k=0.0, turn=-16, leg='attitude', down=0.0, lean=0.0):
    """On the point of her right foot, over the middle of the box."""
    p = {}
    p['hips'] = dict(rot=(4 + lean, 3, turn), loc=(.02, .01, D0 + LIFT - .004 - down))
    p['spine'], p['chest'] = (-5 - lean * .4, -3, 4), (-7 - lean * .5 - 1.5 * k, -4, 7)
    p['neck'], p['head'] = (3, 2, 4), (4 - 1.5 * k, 3, 8)
    m.place(p, 'leg.R', (-.030, .035, D0 + an_ + LIFT), (-.35, -1, 0), quat((58, 0, -14)))
    if leg == 'attitude':                                                # the other leg lifted behind her, the knee bent
        m.place(p, 'leg.L', (.10, .66, .86 + .010 * k), (1, .05, .15), quat((128, 0, 30)))
    else:                                                                # drawn up, the point of the foot at the knee
        m.place(p, 'leg.L', (.045, -.045, D0 + .60), (1, -.55, .1), quat((72, 0, -40)))
    p['shout'] = dict(scale=.001)
    return p


def plie(dn=.18, bow=0.0):
    """Both feet on the plate, the knees out, low: before the leap, and shut in the box."""
    p = {}
    p['hips'] = dict(rot=(4 + bow * .5, 0, 0), loc=(0, .02, D0 - dn))
    p['spine'], p['chest'] = (3 + bow, 0, 0), (2 + bow, 0, 0); p['neck'], p['head'] = (2 + bow, 0, 0), (2 + bow * 1.3, 0, 0)
    m.place(p, 'leg.L', (.085, -.02, D0 + an_), (.95, -.75, 0), 42); m.place(p, 'leg.R', (-.085, .03, D0 + an_), (-.95, -.75, 0), -42)
    p['shout'] = dict(scale=.001)
    return p


def ready(k=0.0):
    p = dancer(k)
    fan(p, 1, (.44, -.04, 1.94 + .012 * k), (.60, -.08, .80), (.30, -.94, -.1), (1, .4, -.3))
    fan(p, -1, (-.52, -.30, 1.34 + .010 * k), (-.86, -.40, -.05), (.30, -.62, .72), (-.5, .6, -.8))
    return p


READY = ready()
m.stance(READY)
AX = {b: np.cross(r, UP) for b, a, r, sdv, hg in LIDS}


def works(a, f, L, key=0.0, deck=0.0, spin=None, go=None, lid=None, fold=None):
    """What the clockwork does: the key, the turning plate; spin and go carry the dancer (degrees, metres); lid 0 open .. 1 closed; fold 0 open .. 1 shut."""
    a._set('key', Quaternion(Vector(NB), math.radians(key))); a._set('deck', Quaternion((0, 0, 1), math.radians(deck)))
    if spin is not None or go is not None:
        a._set('root', Quaternion((0, 0, 1), math.radians(spin or 0)), Vector(go if go is not None else (0, 0, 0)))
    if fold:
        for q_ in (1, -1):
            _, TN, mid, pn, ro = FANS[q_]
            for k, (b, an) in enumerate(TN):
                a._set(b, Quaternion(Vector(pn), -an * fold * .90))
    if lid:
        for i, (b, an, r, sdv, hg) in enumerate(LIDS):
            w = lid(f - (0 if i % 2 else 1.5))
            if abs(w) < 1e-4:
                continue
            g = min(max(w, 0), 1)
            g = g * g * (3 - 2 * g)
            sc = tuple(1 * (1 - g) + s1 * g for s1 in (SX, SY, SZ))
            a._set(b, Quaternion(Vector(AX[b]), math.radians(90 * w)), None, sc)


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 28, 71, shut=.3), lambda a, f: works(a, f, 90, 360 * f / 90, 30 * f / 90, 9 * math.sin(2 * pi * f / 90)), loop=True, step=3)

ATT, HIT = 80, 41
GATHER = plie(.20, 5)
fan(GATHER, 1, (.10, -.42, 1.16), (-.62, -.30, .55), (.3, -.9, 0), (1, .3, -.3)); fan(GATHER, -1, (-.10, -.36, 1.08), (.62, -.30, .55), (-.3, -.9, 0), (-1, .3, -.3))
SPIN = dancer(0, 0, 'passe'); SPIN['hips']['rot'] = (0, 0, 0)
fan(SPIN, 1, (.56, -.10, 1.62), (.97, .22, .05), (0, .1, 1), (.4, 1, -.5)); fan(SPIN, -1, (-.56, -.10, 1.40), (-.97, -.22, .05), (0, .1, 1), (-.4, 1, -.5))
STRIKE = m.fight(1, .42, 1.15, 28, 15)
h = STRIKE['hips']; h['loc'] = tuple(A(*h['loc']) + A(0, 0, D0))
STRIKE['_ik'] = {k: ((t[0][0], t[0][1], t[0][2] + D0), t[1]) for k, t in STRIKE['_ik'].items()}
fan(STRIKE, -1, (.06, -.66, 1.36), (.45, -.86, .10), (.2, .15, 1), (-.9, -.1, -.5)); fan(STRIKE, 1, (.42, -.42, 1.62), (.35, -.80, .45), (-.6, .1, .8), (1, .3, -.2))
STRIKE['head'] = (-6, 0, STRIKE['head'][2])
OUT = m.fight(1, .50, 1.20, 40, 17)
h = OUT['hips']; h['loc'] = tuple(A(*h['loc']) + A(0, 0, D0))
OUT['_ik'] = {k: ((t[0][0], t[0][1], t[0][2] + D0), t[1]) for k, t in OUT['_ik'].items()}
fan(OUT, -1, (-.58, -.36, 1.20), (-.85, -.50, -.10), (.1, -.3, 1), (-.5, .7, -.6)); fan(OUT, 1, (.58, -.20, 1.72), (.72, -.10, .68), (.3, -.9, .2), (1, .4, -.3))
OUT['head'] = (-8, 0, OUT['head'][2])
WAY = {0: 0, 9: 0, 36: -1.92, HIT: -2.16, 54: -2.16, 70: 0, ATT: 0}
TURN_ = {0: 0, 8: 0, HIT - 1: -1080, 54: -1080, 70: -1440, ATT: -1440}
RISE_ = {0: 0, 9: 0, 15: .16, 22: -D0 + .03, 36: -D0 + .02, HIT: -D0, 54: -D0, 62: .15, 70: 0, ATT: 0}
go = lambda f: (0, curve(f, WAY), curve(f, RISE_))
K = m.blink({}, HIT + 1, shut=.4)
for n, f0, f1, sg in (('fx_cuta', 14, HIT - 1, -1), ('fx_cutb', 17, HIT, -1)):
    ks = [(f_, (1 if f_ > f0 + 3 else .55) * (1 + .10 * sin(f_)), (0, go(f_)[1], go(f_)[2]), (0, 0, -(f_ - f0) * 43)) for f_ in range(f0, f1, 3)]
    show(K, n, *ks, (f1, .4, (0, go(f1)[1], go(f1)[2]), (0, 0, -(f1 - f0) * 43)))
show(K, 'fx_stave', (10, (1, .04, 1)), (20, (1, .45, 1)), (34, (1, 1, 1)), (HIT + 4, (1, 1.02, 1)), (HIT + 13, (.4, 1.02, .08)), (HIT + 14, 0))
for i in range(9):                                                       # the notes leave the box one after the other and run along the stave
    t0 = 15 + 2 * i
    a = 2 * pi * i / 9
    d = A(cos(a) * .85, -.15 - .25 * (i % 2), .55 * sin(a) + .20)
    show(K, f'fx_note{i}', (t0, .3, (0, -.4, -.1), (0, 0, 0)), (t0 + 6, .9, (.25 * sin(i * 2.0), -1.25, .12 * cos(i * 1.7)), (0, -14, 25)), (HIT, 1.0, tuple(END - A(0, 0, 1.2) + A(.12 * sin(i), .35 + .10 * i, .12 * cos(i))), (0, 10, -20)),
         (HIT + 7, 1.25, tuple(END - A(0, 0, 1.2) + d * .95), (0, 20 * (-1) ** i, 30)), (HIT + 17, 1.0, tuple(END - A(0, 0, 1.2) + d * 1.30 + UP * .12), (0, -18 * (-1) ** i, -30)), (HIT + 24, 0, tuple(END - A(0, 0, 1.2) + d * 1.45 + UP * .30), (0, 0, 0)))
show(K, 'fx_slash', (HIT - 2, .35, (0, .1, 0), (0, -12, 0)), (HIT + 1, 1.05, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.12, (0, 0, 0), (0, 6, 0)), (HIT + 9, 0, (0, 0, 0), (0, 10, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.15), (HIT + 4, 1.0, (0, 0, 0), (0, 14, 0)), (HIT + 10, 0, (0, 0, 0), (0, 25, 0)))
for k in range(3):
    t = HIT + 3 * k
    show(K, f'fx_wave{k}', (t, .2, (0, 0, 0), (0, 0, 0)), (t + 5, 1.1 + .2 * k, (0, 0, 0), (0, 20, 0)), (t + 10, 1.5 + .2 * k, (0, 0, 0), (0, 32, 0)), (t + 13, 0, (0, 0, 0), (0, 38, 0)))
m.play('attack', ATT, {8: GATHER, 10: GATHER, 16: SPIN, 35: SPIN, HIT: STRIKE, HIT + 4: OUT, 53: OUT, 60: SPIN, 68: SPIN}, K,
       lambda a, f: works(a, f, ATT, curve(f, {0: 0, 8: 0, HIT: 1080, ATT: 1440}), curve(f, {0: 0, 40: 120, ATT: 180}), curve(f, TURN_), go(f)), hit=HIT)

DEF, GA, GB, BL = 70, 14, 48, 31
SHUT = plie(.30, 12)
fan(SHUT, 1, (.13, -.27, 1.20), (-.34, -.10, .92), (.2, -1, 0), (1, .1, -.7)); fan(SHUT, -1, (-.13, -.22, 1.20), (.34, -.10, .92), (-.2, -1, 0), (-1, .1, -.7))
LID = {0: 0, 3: 0, 13: 1.03, 16: 1, BL - 1: 1, BL + 1: .965, BL + 5: 1.01, BL + 9: 1, GB: 1, GB + 14: -.05, GB + 18: 0, DEF: 0}
K = m.blink({}, BL, 62, shut=.3)
show(K, 'fx_guard', (GA - 1, .3, (0, 0, 0), (0, 0, 0)), (GA + 5, 1.0, (0, 0, 0), (0, 30, 0)), (BL - 1, .98, (0, 0, 0), (0, 70, 0)), (BL + 3, 1.12, (0, .10, 0), (0, 80, 0)), (GB, 1.0, (0, 0, 0), (0, 130, 0)), (GB + 6, 0, (0, 0, 0), (0, 150, 0)))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 12, 0)), (BL + 4, .9, (0, .1, 0), (0, 25, 0)), (BL + 9, 0, (0, .1, 0), (0, 40, 0)))
for k in range(3):
    t = BL + 1 + 3 * k
    show(K, f'fx_hoop{k}', (t, .85, (0, 0, .55)), (t + 6, 1.30, (0, 0, .55)), (t + 12, 1.70, (0, 0, .55)), (t + 14, 0, (0, 0, .55)))
for i in range(5):
    a = pi * (.15 + .70 * i / 4)
    show(K, f'fx_note{i}', (BL + 1, .4, (.4 * cos(a), -.75, .4 * sin(a) - .2)), (BL + 8, 1.0, (1.0 * cos(a), -.95, .95 * sin(a) - .05), (0, 15 * (-1) ** i, 0)), (BL + 19, 0, (1.3 * cos(a), -.95, 1.30 * sin(a)), (0, -15 * (-1) ** i, 0)))
m.play('defend', DEF, {9: SHUT, GB + 3: SHUT}, K,
       lambda a, f: works(a, f, DEF, curve(f, {0: 0, 14: -270, GB: -270, DEF: 0}), curve(f, {0: 0, DEF: 60}), curve(f, {0: 0, 4: 0, 13: -180, 28: -300, GB: -360, DEF: -360}), (0, 0, 0), lambda g_: curve(min(max(g_, 0), DEF), LID), curve(f, {0: 0, 3: 0, 9: 1, GB + 4: 1, GB + 13: 0, DEF: 0})), guard=(GA, GB))

# ---- summon: the box stands shut and plays; its lid opens like a flower, and she unwinds from the middle of it
SUM, UPF = 62, 38
OPEN = dancer(.5); OPEN['head'] = (0, 3, 8)
fan(OPEN, 1, (.42, -.12, 1.96), (.55, -.20, .80), (.30, -.94, -.1), (1, .4, -.3)); fan(OPEN, -1, (-.42, -.22, 1.74), (-.80, -.25, .55), (.30, -.90, .25), (-1, .5, -.4))
TALL = dancer(0, 0, 'passe'); TALL['hips']['rot'] = (0, 0, 0)
fan(TALL, 1, (.10, -.14, 2.04), (-.16, -.05, 1), (.2, -1, 0), (1, .1, -.2)); fan(TALL, -1, (-.10, -.36, 1.30), (.80, -.15, .50), (-.2, -1, .2), (-1, .2, -.6))
K = {}
for f_, v in ((0, .02), (18, .02), (24, 1.4), (UPF, 1.1), (50, 1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_floor', (1, .3, (0, 0, 0), (0, 0, 0)), (8, .85, (0, 0, 0), (0, 0, 40)), (22, 1.0, (0, 0, 0), (0, 0, 130)), (44, 1.05, (0, 0, 0), (0, 0, 230)), (52, 0, (0, 0, 0), (0, 0, 260)))
for k in range(3):
    t = 3 + 5 * k
    show(K, f'fx_hoop{k}', (t, .85, (0, 0, -.2)), (t + 6, 1.10, (0, 0, .5)), (t + 12, .75, (0, 0, 1.25)), (t + 14, 0, (0, 0, 1.4)))
for i in range(9):                                                       # the notes rise round her in a spiral
    P_ = lambda t, i=i: (.80 * cos(2 * pi * i / 9 + t), .80 * sin(2 * pi * i / 9 + t), 0)
    t0 = 16 + i
    show(K, f'fx_note{i}', (t0, .2, tuple(A(*P_(0)) * .4 + UP * -.8), (0, 0, 0)), (t0 + 8, .9, tuple(A(*P_(1.2)) + UP * (-.25 + .05 * i)), (0, 0, 20)), (t0 + 18, 1.0, tuple(A(*P_(2.4)) * 1.1 + UP * (.35 + .06 * i)), (0, 12, -20)), (t0 + 27, 0, tuple(A(*P_(3.3)) * 1.2 + UP * (.85 + .06 * i)), (0, 0, 0)))
LS = {0: 1, 10: 1, 13: .97, 26: -.06, 30: .02, 34: 0, SUM: 0}
m.play('summon', SUM, {0: SHUT, 13: SHUT, 26: TALL, 31: TALL, UPF + 2: OPEN, 48: OPEN, SUM: READY}, K,
       lambda a, f: works(a, f, SUM, curve(f, {0: 0, 12: 360, UPF: 1080, SUM: 1440}), curve(f, {0: 0, UPF: 150, SUM: 180}), curve(f, {0: 0, 12: 0, UPF + 2: -720, SUM: -720}), (0, 0, 0), lambda g_: curve(min(max(g_, 0), SUM), LS), curve(f, {0: 1, 27: 1, UPF: 0, SUM: 0})))



def thin(ratio=.41, least=900):
    """Dense tailored parts give up triangles; colours stay, weights are read from the nearest old point."""
    m._dress(); [f._dress() for f in m._forms]
    for g in m.parts:
        n = sum(len(q) - 2 for q in g.f)
        if g.fx or g.mat in ('hair', 'cloth') or n < least or (g.mat == 'bone' and g.w[1] == ['head']) or any(b.startswith(('lid', 'tu')) for b in g.w[1]):
            continue
        v0, w0 = g.v.copy(), g.w
        g.decimate(int(n * (ratio if n > 2400 else .43 if n > 900 else .50)))
        if w0[0] == 'map':
            kd = KDTree(len(v0))
            for i, p in enumerate(v0):
                kd.insert(p, i)
            kd.balance()
            near = [kd.find(p)[1] for p in g.v]
            g.w = ('map', {b: np.broadcast_to(x, len(v0))[near] for b, x in w0[1].items()}, 0)


if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'sizes' in args:
        thin(RATIO, 420)
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0] if g.w else '') for g in m.parts), key=lambda x: -x[0])
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if 'fx' in x[2]), L[:36])
    elif args and args[0].endswith('.png'):
        clip, *fr = [x for x in args[1:] if x not in ('body', 'close')] or ['']
        v = (('body', 25, 5), ('body', 155, 10), ('body', 90, 5), ('head', 25, 3), ('chest', 20, 4), ('chest', 160, 10))
        v = v[:3] if 'body' in args else v[3:] if 'close' in args else v
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 640)
    else:
        thin(RATIO, 420)
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao=0 if '--draft' in sys.argv else .35, ao_tint='#7a3a26', soft=1)
