"""Saltarelle, Spring-Heeled Courier: a messenger sealed in copper and leather who stands on two great coil springs. Goggles with a cold green light, a helmet with
swept messenger's wings, a scarf the colour of old copper roofs, and the long key that winds her up as a weapon. The satchel is a folded fan of
plates: opened, it is a round shield. `springs()` keeps every coil between boot and ground, whatever the legs do.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
import human

_Form = human.Form
human.Form = lambda m_, fn, nu=84, nv=48: _Form(m_, fn, nu, nv)            # a coarser helmet: this costume needs its triangles elsewhere

m = Human('sprocket', 'Saltarelle, Spring-Heeled Courier', H=1.62, build='f', deck='Clockwork', role='small', attribute='WIND', type='Machine', level=4, atk=1800,
          defense=1200, accent='#7df2dc', range='melee', reach=3.1,
          lore='No door was ever locked quickly enough to keep her letters out. She has delivered every message but one, and that one is addressed to you.')
U = m.U
C0, C1, C2, C3 = '#84493a', '#d08b74', '#f2c2ae', '#ffe4d8'             # polished copper, dark to light
L0, L1, L2 = '#3f2019', '#84493a', '#b87662'                            # copper-brown leather
BR, BR1 = '#e9b95c', '#ffe3a2'                                          # brass
V0, V1, V2 = '#14544e', '#2f9a8b', '#a6eada'                            # verdigris
IR, ST = '#33302f', '#e6dfd8'
INK = '#1d1512'
EYE = '#7df2dc'
HAIR = ('#54160a', '#b8431c', '#ff9f62')
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
LE = lambda t: ramp([(0, L0), (.6, L1), (1, L2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))


def gearring(R, r_in, n, h, t, bev=.12):
    """A solid cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * 6
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    s = np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5
    ro = R + h * smoothstep(s, 0, 1)
    b = t * bev * 2
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    M_ = len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % M_) * k + (j + 1) % k, ((i + 1) % M_) * k + j) for i in range(M_) for j in range(k)]
    g = Geo(v, f, sharp=60)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def turned(prof, seg=28, col=BR, mat='metal', res=1):
    """Lathe about z that closes itself; corners are rounded by short steps in the profile."""
    return lathe(prof, seg, res, 180 if res > 1 else 50).paint(col).use(mat)


def studs(P, N, r=.020, col=BR):
    """Round rivets on points with normals."""
    o = []
    for p, n in zip(P, N):
        g = lathe([(r * U, -.3 * r * U), (r * U * .82, r * U * .55), (0, r * U * .85)], 8, sharp=180)
        o.append(g.aim(p, n, (.13, -.7, .7)).paint(col))
    return many(o).use('metal')


m.hands(left=60, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK, lines=False)

# ---------------------------------------------------------------- helmet
F = m.helm((C0, C1, C2), eye=EYE, trim=BR, slant=.50, brow_=(L0, L1), mat='metal', crest=False, holes=False, keel=.075, muzzle=.085, wide=.97, jaw=.26)
# a crest plate from brow to nape, riveted
F.shell(lambda c: lo(1.7 - c.ax + .035 * (c.z - 160), hi(c.z - 156.2, (c.aa - 2.6) * 9), c.z - 148), .070, lambda c: CU((c.z - 146) / 20), BR, mat='metal', trim_r=.009)
for z in (158.5, 161.2, 163.2):
    a_ = F.spot(0, z)
    if a_:
        m.add(studs([a_[0] + a_[1] * .072 * U], [a_[1]], .026), 'head')
# breathing slots in the muzzle: three curved bars a side
for q_ in (1, -1):
    for i in range(3):
        P = [F.spot(q_ * (1.5 + 1.25 * i + .25 * k), 147.0 - .5 * i - k * 2.6) for k in np.linspace(0, 1, 7)]
        P = [x for x in P if x]
        p, n = np.array([x[0] for x in P]), np.array([x[1] for x in P])
        m.add(cord(p + n * .064 * U, n, np.linspace(.024, .016, len(P)) * U, .6, False, None, INK, 8, 'bone'), 'head')
# goggles: deep brass rings, a cold lens, a shutter that cuts the light to a narrow glare
for q_, sfx in SIDES:
    e = F.spot(q_ * 4.3, 152.9)
    n = unit(e[1] * [1, 1, .35] + A(q_ * .10, -.25, 0))
    o = e[0] + n * .045 * U
    ring_ = turned([(.105 * U, -.10 * U), (.190 * U, -.10 * U), (.192 * U, .02 * U), (.180 * U, .050 * U), (.150 * U, .060 * U), (.136 * U, .045 * U), (.132 * U, .0), (.105 * U, .0)], 40, BR)
    m.add(ring_.aim(o, n, UP), 'head')
    m.add(turned([(.196 * U, -.075 * U), (.214 * U, -.070 * U), (.214 * U, -.030 * U), (.196 * U, -.025 * U)], 40, C1).aim(o, n, UP), 'head')
    a = np.arange(8) * pi / 4 + .39
    fr = np.cross(UP, n); fr /= np.linalg.norm(fr); u2 = np.cross(n, fr)
    m.add(studs([o + (fr * cos(x) + u2 * sin(x)) * .168 * U + n * .052 * U for x in a], [n] * 8, .012, C0), 'head')
    lens = lathe([(.134 * U, .0), (.11 * U, .016 * U), (.07 * U, .028 * U), (0, .034 * U)], 36, sharp=180)
    r_ = np.hypot(lens.v[:, 0], lens.v[:, 1]) / (.134 * U)
    lens.col[:, :3] = ramp([(0, '#e8fffa'), (.45, EYE), (1, '#0f8f80')], r_)
    m.add(lens.use('glow:' + EYE).aim(o, n, UP), 'eye' + sfx)
    # the shutter: a lid that falls towards the nose, and a small one from below
    for sg, k0, tilt in ((1, .030, .42), (-1, -.075, .30)):
        t = np.linspace(-1, 1, 15)
        lim = .140 * U
        x = t * lim
        edge = (k0 + tilt * (x * q_) / U * 1.0) * U
        arc_ = sg * np.sqrt(np.maximum(lim ** 2 - x ** 2, 0))
        edge = np.clip(edge, -lim, lim)
        edge = np.where(sg * (arc_ - edge) < 0, arc_, edge)
        rows = [np.stack([x, edge * (1 - k) + arc_ * k, np.full(15, h)], 1) for k, h in ((0, .030 * U), (0, .044 * U), (.5, .048 * U), (1, .044 * U), (1, .020 * U))]
        v = np.concatenate(rows)
        f = [(i * 15 + j, i * 15 + j + 1, (i + 1) * 15 + j + 1, (i + 1) * 15 + j) for i in range(4) for j in range(14)]
        g = Geo(v, f if sg > 0 else [z[::-1] for z in f], sharp=60)
        w_ = np.stack([-g.v[:, 0], g.v[:, 1], g.v[:, 2]], 1)
        M_ = np.array([np.cross(u2, n), u2, n])
        g.v = np.stack([g.v[:, 0], g.v[:, 1], g.v[:, 2]], 1) @ np.array([A(1, 0, 0) - n * n[0] - u2 * u2[0], u2, n]) + o
        m.add(g.paint(C1 if sg > 0 else C0).use('metal'), 'head')
    # strap round the head
P = []
for a in np.linspace(1.02, 2 * pi - 1.02, 40):
    P.append(m.skull(a if a <= pi else a - 2 * pi, .02 + .10 * sin((a - 1.02) / (2 * pi - 2.04) * pi), .085 * U))
P = np.array(P); N_ = P - m.HC; N_[:, 2] = 0; N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
m.add(sweep(P, N_, .125 * U, .016 * U, 0, 12).paint(L0).use('skin'), 'head')
# swept wings at the temples: five long rounded feathers of copper a side, on a round boss
for q_, sfx in SIDES:
    c = m.HC + A(q_ * .485, .10, .05) * U
    for k in range(5):
        an = math.radians(-14 + 13.5 * k)
        d = unit(A(q_ * (.42 + .02 * k), cos(an), sin(an) * 1.05))
        nr = unit(A(q_, -.22, .02))
        L_ = (1.18 - .10 * k + .10 * (k == 2)) * U
        g = petal(c - d * .06 * U + nr * (.012 * k) * U, d, nr, L_, .26 * U, -10, bud(13, .25, .55, .55), .026 * U, -.18, 14, 14, .016)
        m.add(tone(g, [(0, C0), (.45, C1), (1, C2)], C0, BR, .13, C3, .05).use('metal'), 'head')
    m.add(turned([(.15 * U, -.05 * U), (.17 * U, .0), (.165 * U, .045 * U), (.13 * U, .06 * U), (.11 * U, .045 * U), (0, .05 * U)], 32, BR).aim(c + A(q_ * .045, -.02, 0) * U, unit(A(q_, -.2, 0)), UP), 'head')
    m.add(gearring(.085 * U, .035 * U, 10, .020 * U, .035 * U).paint(C1).use('metal').aim(c + A(q_ * .105, -.03, 0) * U, unit(A(q_, -.2, 0)), UP), 'head')
    m.jewel((c + A(q_ * .115, -.032, 0) * U, unit(A(q_, -.2, 0)), None), .036, EYE, BR, bone='head')
# long copper hair, thrown back from a ring at the crown
kn = m.HC + A(0, .40, .36) * U
kd = unit(A(0, 1, .55))
m.add(turned([(.10 * U, -.06 * U), (.165 * U, -.06 * U), (.180 * U, .0), (.165 * U, .07 * U), (.12 * U, .09 * U), (.10 * U, .08 * U)], 28, BR).aim(kn, kd, UP), 'head')
m._tail('tail', [kn - kd * .02 * U, kn + A(-.05, .32, .14) * U, kn + A(-.25, .72, -.05) * U, kn + A(-.60, 1.02, -.50) * U, kn + A(-.85, 1.25, -1.10) * U, kn + A(-.82, 1.62, -1.62) * U, kn + A(-1.02, 2.05, -1.95) * U], .20 * U, HAIR, 4, 7)

# ---------------------------------------------------------------- neck: gorget, and the scarf wound over it
m.gorget((C0, C2), 2, high=140.4, trim=BR, mat='metal', point=3.0)
a = np.linspace(0, 2 * pi, 48, endpoint=False)
nk = m.P['neck']
for k, (r0, z0, th, tl) in enumerate(((.325, .075, .070, .10), (.375, -.005, .080, -.10), (.40, -.085, .070, .06))):
    rows = []
    for x in a:
        c = A(r0 * 1.10 * U * sin(x), nk[1] - .01 * U - r0 * .94 * U * cos(x), nk[2] + (.17 + z0 + tl * .35 * sin(x) - .13 * max(cos(x), 0) ** 2) * U)
        q = np.linspace(0, 2 * pi, 18, endpoint=False)
        rr = th * U * (1 + .15 * cos(4 * q + 2 * x + k * 2) + .07 * cos(3 * q - 3 * x))
        rows.append(c + np.outer(rr * .80 * cos(q), A(sin(x), -cos(x), 0)) + np.outer(rr * 1.30 * sin(q), UP))
    g = _stitch(rows + [rows[0]], False, 180)
    x, q = np.repeat(np.append(a, 0), 18), np.tile(np.linspace(0, 2 * pi, 18, endpoint=False), 49)
    g.col[:, :3] = ramp([(0, V0), (.5, V1), (1, V2)], .42 + .38 * cos(4 * q + 2 * x + k * 2) + .18 * sin(q))
    m.add(g.use('cloth'), 'chest')


def streamer(name, P, w, cols, n=4, parent='chest', phase=0.0, amp=5.0, stripes=True, twist=0.0):
    """A long strip of cloth that flies from P[0]: its own chain of bones, weights along its length, a striped end."""
    f = spline(P, 9)
    q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); q /= q[-1]
    at = np.stack([np.interp(np.linspace(0, 1, n + 1), q, f[:, i]) for i in range(3)], 1)
    C = m.chain(name, at, parent)
    m.soft.append(dict(bones=C, w=.34, gain=1.1, amp=amp, phase=phase, axis=(1, .2, .3), lag=.9, most=55))
    ang = twist * q + .35 * sin(q * 9 + phase)
    nr = np.stack([sin(ang) * .6, 0 * q, cos(ang)], 1)
    g = sweep(f, nr, w * U * (.62 + .38 * smoothstep(q, 0, .4)), .016 * U, .10 * sin(q * 8), 16)
    c = .45 + .35 * sin(g.t * 16 + g.u * 1.5) * .7 + .15 * g.u
    g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(c, 0, 1))
    if stripes:
        g.tint(BR1, np.maximum(smoothstep(np.abs(g.t - .90), .016, .010), smoothstep(np.abs(g.t - .95), .016, .010)))
    t = np.clip(g.t, 0, 1) * n
    W, last = {parent: 1 - smoothstep(t, 0, .5)}, None
    for i, b in enumerate(C):
        up = smoothstep(t, 0, .5) if i == 0 else smoothstep(t, i - .5, i + .5)
        dn = smoothstep(t, i + .5, i + 1.5) if i < n - 1 else 0
        W[b] = up * (1 - dn)
    tot = sum(W.values())
    g.w = ('map', {b: v / tot for b, v in W.items()}, 0)
    m.add(g.use('cloth'))
    return C


sb = nk + A(.16, .36, .14) * U
streamer('scarfa', [sb, sb + A(.18, .55, .10) * U, sb + A(.42, 1.35, -.10) * U, sb + A(.50, 2.25, .12) * U, sb + A(.78, 3.2, -.10) * U, sb + A(.82, 4.1, .18) * U], .27, (V0, V1, V2), 5, phase=0)
streamer('scarfb', [sb + A(-.10, -.02, -.06) * U, sb + A(-.06, .5, -.22) * U, sb + A(-.02, 1.15, -.55) * U, sb + A(.16, 1.9, -.70) * U, sb + A(.10, 2.7, -1.0) * U], .23, (V0, V1, V2), 4, phase=1.9)

# ---------------------------------------------------------------- jacket, breastplate, lames
neckl = lambda c: 132.5 - c.z - .10 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 97, neckl(c) + 1.5, c.trunk + 1, hi(112 - c.z, c.ax - 11.5, c.z - 128)), .016, lambda c: LE((c.z - 96) / 36), BR, mat='skin', trim_r=.008)
m.shell(lambda c: lo(neckl(c), c.z - 109.5 + .60 * np.maximum(9 - c.ax, 0) * (c.y < 0), 13.0 - c.ax + .16 * (c.z - 120) - .012 * np.maximum(c.z - 118, 0) ** 2, c.trunk + 3), .080, lambda c: CU((c.z - 104) / 27), BR, mat='metal', relax=16, trim_r=.015,
        lift=lambda c: .034 * np.exp(-(c.ax / 5.0) ** 2) * (c.y < 0))
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (98.2 + 3.6 * k) + .25 * np.maximum(9 - c.ax, 0) * (c.y < 2), (103.2 + 3.6 * k) - c.z - .25 * np.maximum(9 - c.ax, 0) * (c.y < 2), c.trunk + 2, 4 - c.y), .030 + .007 * k,
            lambda c: CU(.62 - c.y / 34), BR, mat='metal', trim_r=.010, relax=10)
# the dial over the heart: brass bezel, cream face, one hand
p, nn, w = m.spot(0, 120.6)
at = p + nn * .140 * U; nn = unit(nn * [1, 1, .5]); nn_ = nn
m.add(turned([(0, -.03 * U), (.150 * U, -.03 * U), (.165 * U, .0), (.155 * U, .030 * U), (.130 * U, .040 * U), (.118 * U, .022 * U), (0, .022 * U)], 36, BR).aim(at, nn, UP), 'chest')
m.add(turned([(0, .026 * U), (.112 * U, .026 * U), (.110 * U, .018 * U)], 36, '#fff3da', 'bone').aim(at, nn, UP), 'chest')
fr = unit(np.cross(UP, nn)); u2 = np.cross(nn, fr)
for k in range(12):
    d = fr * sin(k * pi / 6) + u2 * cos(k * pi / 6)
    m.add(rod(np.array([at + d * .082 * U + nn * .028 * U, at + d * .100 * U + nn * .028 * U]), .007 * U * (1.4 if k % 3 == 0 else 1), 6, 1).paint(INK).use('bone'), 'chest')
m.bone('needle', at + nn * .03 * U, at + nn * .13 * U, 'chest')
m.add(rod(np.array([at + nn * .036 * U - u2 * .03 * U, at + nn * .036 * U + u2 * .085 * U]), [.011 * U, .005 * U], 8, 1).paint('#b8321c').use('bone'), 'needle')
m.add(ball(.018 * U, 12, 8).move(*(at + nn * .036 * U)).paint(BR).use('metal'), 'chest')
for z, x in ((127, 9.4), (112.6, 10.2)):
    q = [m.spot(s_ * x, z) for s_ in (1, -1)]
    m.add(studs([i[0] + i[1] * .046 * U for i in q], [i[1] for i in q], .024), 'chest')

# ---------------------------------------------------------------- back: a cog with the keyhole that winds her, and a rack of message tubes
p, nn, w = m.spot(0, 119.5, back=True)
nb = unit(nn * [0, 1, .3])
bc = p + nb * .10 * U
m.add(turned([(0, -.10 * U), (.25 * U, -.10 * U), (.275 * U, -.06 * U), (.275 * U, .0), (.25 * U, .025 * U), (0, .025 * U)], 40, C1).aim(bc, nb, UP), 'chest')
m.bone('wind', bc, bc + nb * .1 * U, 'chest')
m.add(gearring(.235 * U, .10 * U, 16, .042 * U, .05 * U).paint(BR).use('metal').aim(bc + nb * .055 * U, nb, UP), 'wind')
m.add(turned([(0, .02 * U), (.105 * U, .02 * U), (.112 * U, .07 * U), (.095 * U, .092 * U), (.080 * U, .075 * U), (0, .070 * U)], 28, C2).aim(bc, nb, UP), 'wind')
kh = np.vstack([np.stack([.026 * cos(x), .018 + .026 * sin(x)], 1) for x in (np.linspace(-.9, pi + .9, 14),)] + [np.array([(-.028, -.045), (.028, -.045)])]) * U
m.add(flat(kh, .004 * U, .002 * U).paint(EYE).use('glow:' + EYE).rot(-90, 0, 0).aim(bc + nb * .074 * U, nb, UP), 'wind')
for k in range(5):                                                      # tubes: a fan behind the shoulders
    an = math.radians(-58 + 29 * k)
    d = unit(A(sin(an), .34, cos(an)))
    o = bc + A(0, .10 + .012 * (k % 2), .0) * U + d * .22 * U
    L_ = (.86 + .12 * (2 - abs(k - 2))) * U
    r = .082 * U
    pr = [(0, 0), (r * .8, 0), (r, .03 * U), (r, .10 * U), (r * 1.18, .11 * U), (r * 1.18, .17 * U), (r, .18 * U), (r, L_ - .24 * U), (r * 1.20, L_ - .23 * U), (r * 1.20, L_ - .17 * U), (r * 1.06, L_ - .155 * U), (r * 1.06, L_ - .10 * U), (r * 1.34, L_ - .09 * U), (r * 1.38, L_ - .07 * U), (r * 1.38, L_ - .02 * U), (r * 1.32, L_), (r * .8, L_), (r * .7, L_ - .03 * U), (0, L_ - .03 * U)]
    g = turned(pr, 22, C1)
    z_ = g.v[:, 2]
    g.col[:, :3] = CU(.25 + .6 * z_ / L_)
    g.tint(BR, ((np.abs(z_ - .14 * U) < .035 * U) | (z_ > L_ - .21 * U)) * 1.0)
    m.add(g.aim(o, d, nb), 'chest')
    gl = turned([(r * 1.0, L_ * .36), (r * 1.05, L_ * .37), (r * 1.05, L_ * .66), (r * 1.0, L_ * .67)], 22, V2, 'gem')
    m.add(gl.aim(o, d, nb), 'chest')
P = np.array([bc + A(sin(t) * .60, .20, cos(t) * .50) * U for t in np.radians(np.linspace(-66, 66, 13))])
m.add(sweep(P, nb, .055 * U, .030 * U, 0, 12).paint(BR).use('metal'), 'chest')

# ---------------------------------------------------------------- arms
for q_, sfx in SIDES:
    big = q_ > 0
    for i, (dx, dz, k_, el) in enumerate(((.02, -.10, 1, .80), (.12, -.24, .90, .38), (.20, -.40, .78, .02))[:3 if big else 2]):
        R = (.45 if big else .37) * k_ * U
        e = unit(A(q_ * (.62 + .30 * i), 0, el))
        k = np.linspace(0, 1.20, 9)
        pf = [(R * sin(v), R * .80 * cos(v)) for v in k] + [(R * sin(1.20) + .012 * U, R * .80 * cos(1.24)), (R * sin(1.20) - .012 * U, R * .80 * cos(1.30)), (R * .84, R * .30), (R * .5, R * .60)]
        g = lathe(pf, 34, 1, 180)
        ang = np.arccos(np.clip(g.v[:, 2] / (R * .80), -1, 1))
        g.col[:, :3] = CU(1.05 - ang / 1.3 * .95)
        g.tint(BR, smoothstep(ang, 1.12, 1.17) * (np.hypot(g.v[:, 0], g.v[:, 1]) > R * .86))
        m.add(g.use('metal').aim(m.P['shoulder'] * [q_, 1, 1] + A(q_ * dx, 0, dz) * U, e, FRONT), 'upper' + sfx)
        t = np.linspace(0, 2 * pi, 34, endpoint=False)
        m.add(cord(np.stack([R * sin(1.0) * cos(t), R * sin(1.0) * sin(t), 0 * t + R * .80 * cos(1.0)], 1), np.stack([cos(t), sin(t), 0 * t + .5], 1), .007 * U, 1, True, None, BR).aim(m.P['shoulder'] * [q_, 1, 1] + A(q_ * dx, 0, dz) * U, e, FRONT), 'upper' + sfx)
    c = m.P['shoulder'] * [q_, 1, 1]
    e = unit(A(q_ * .62, 0, .80)); R = (.45 if big else .37) * U
    o = c + A(q_ * .02, 0, -.10) * U + e * R * .80
    m.add(gearring((.17 if big else .11) * U, (.075 if big else .05) * U, 14 if big else 10, .034 * U, .04 * U).paint(BR).use('metal').aim(o + e * .012 * U, e, FRONT), 'upper' + sfx)
    m.jewel((o + e * .02 * U, e, None), .060 if big else .042, EYE, BR, bone='upper' + sfx)
m.shell(lambda c: lo((c.up - .42) * 29, (.80 - c.up) * 29, c.arm + 1.5), .032, lambda c: CU(1 - c.up), BR, mat='metal', double=True)
m.shell(lambda c: lo((c.fo - .16) * 24, (.90 - c.fo) * 24, c.arm), .034, lambda c: CU(1.1 - c.fo), BR, mat='metal', double=True, lift=lambda c: .060 * smoothstep(c.fo, .50, .12))
m.shell(lambda c: lo((c.fo - .74) * 24, (1.06 - c.fo) * 24, c.arm), .050, lambda c: LE(1.6 - c.fo), BR, mat='skin', lift=lambda c: .045 * smoothstep(c.fo, .95, .72))
for q_, sfx in SIDES:                                                   # elbow cops
    o = m.limb('upper' + sfx, np.array([.99]), np.array([pi]), np.array([.02 * U]))[0]
    n = unit(o - m.P['elbow'] * [q_, 1, 1])
    m.add(lathe([(.13 * U, -.05 * U), (.145 * U, -.01 * U), (.11 * U, .05 * U), (.05 * U, .08 * U), (0, .085 * U)], 26, 2, 180).paint(C1).use('metal').aim(o, n, UP), 'fore' + sfx)
    m.add(studs([o + n * .083 * U], [n], .036), 'fore' + sfx)

# ---------------------------------------------------------------- hips: belt, tailcoat, tassets
m.skirt(101, 2.75, .95, gap=2.9, pleats=6, col=(L0, C1), inside=V1, trim=BR, off=.055, deep=.05, nb=12, seg=70,
        hem=lambda a: (.55 + .50 * float(smoothstep(abs(a), 1.45, 2.7)) - .42 * float(np.exp(-((abs(a) - pi) / .16) ** 2))))
for q_, i in ((1, 5), (-1, 7)):                                         # a cog of brass on each tail of the coat
    aa = 2 * pi * i / 12
    r_ = A(sin(aa), -cos(aa), 0)
    p = np.array(m.bones[f'sk{i}b'][0]) * .42 + np.array(m.bones[f'sk{i}b'][1]) * .58
    n = unit(r_ + UP * .30)
    p = p + r_ * .055 * U
    m.add(gearring(.20 * U, .135 * U, 14, .035 * U, .018 * U).paint(BR).use('metal').aim(p, n, UP), f'sk{i}b')
    m.add(turned([(0, -.01 * U), (.075 * U, -.01 * U), (.080 * U, .0), (.05 * U, .016 * U), (0, .020 * U)], 24, BR).aim(p, n, UP), f'sk{i}b')
m.belt(101.2, .12, .060, L0, trim=BR, tilt=1.5, thick=.032)
f_ = m.torso(np.zeros(1), 101.0, np.array([.115 * U]))[0]
m.add(gearring(.115 * U, .055 * U, 12, .028 * U, .045 * U).paint(BR).use('metal').aim(f_, FRONT, UP), 'hips')
m.jewel((f_ + FRONT * .01 * U, FRONT, None), .046, EYE, BR, bone='hips')
for aa, L_, wd in ((-.62, .74, .50), (.62, .74, .50), (-1.35, .84, .54), (1.35, .84, .54), (-2.45, .92, .60), (2.45, .92, .60)):
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    for k in (1, 0):
        o = m.torso(np.array([aa]), 100.0, np.array([(.105 - .03 * k) * U]))[0]
        g = petal(o - UP * .20 * k * U, -UP + r_ * .38, r_, L_ * U, wd * U, 6, bud(12, .15, .75, .5), .026 * U, -.20, 14, 10, .010)
        m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], C0, BR, .11).use('metal'), b)
    m.add(studs([o - UP * .10 * U + r_ * .05 * U], [unit(r_ + UP * .3)], .030), b)

# ---------------------------------------------------------------- legs: plates over leather, greaves that house the springs
m.shell(lambda c: lo((c.th - .26) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.80 - c.th) * 40, c.leg + 3), .036, lambda c: CU(1.05 - c.th), BR, mat='metal', double=True)
m.shell(lambda c: lo((c.sh - .10) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 2, (.97 - c.sh) * 37, c.leg), .042, lambda c: CU(1.0 - c.sh), BR, mat='metal', double=True, lift=lambda c: .060 * smoothstep(c.sh, .60, .97))
for q_, sfx in SIDES:
    o = m.limb('shin' + sfx, np.array([.02]), np.array([0.]), np.array([.05 * U]))[0]      # knee cop: two round shells and a stud
    m.add(lathe([(.18 * U, -.09 * U), (.200 * U, -.03 * U), (.165 * U, .05 * U), (.09 * U, .095 * U), (0, .105 * U)], 30, 2, 180).scale(1, 1.15, 1).paint(C1).use('metal').aim(o, FRONT, UP), 'shin' + sfx)
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    m.add(cord(np.stack([.201 * U * cos(t), .231 * U * sin(t), 0 * t - .035 * U], 1), np.stack([cos(t), sin(t), 0 * t], 1), .013 * U, 1, True, None, BR).aim(o, FRONT, UP), 'shin' + sfx)
    m.jewel((o + FRONT * .098 * U, FRONT, None), .050, EYE, BR, bone='shin' + sfx)
    for aa in (-1.45, 1.45):                                             # pistons beside the calf
        a0 = m.limb('shin' + sfx, np.array([.30]), np.array([aa]), np.array([.105 * U]))[0]
        a1 = m.limb('shin' + sfx, np.array([.84]), np.array([aa]), np.array([.145 * U]))[0]
        mid = a0 + (a1 - a0) * .55
        m.add(rod(np.array([a0, mid]), .044 * U, 14, 1).paint(BR).use('metal'), 'shin' + sfx)
        m.add(rod(np.array([mid, a1]), .024 * U, 12, 1).paint(ST).use('metal'), 'shin' + sfx)

# ---------------------------------------------------------------- the springs
an_, toe_ = m.P['ankle'], m.P['toe']
fo = unit((toe_ - an_) * [1, 1, 0]); fs = np.cross(UP, fo); FL = np.linalg.norm((toe_ - an_)[:2])
m.add(tube([an_ + UP * .30 * U, an_ + UP * .06 * U, an_ * [1, 1, 0] + UP * .13 * U + fo * .02 * U], [.105 * U, .115 * U, .125 * U], 20, 3, sharp=180).paint(L1).use('skin'), bones=['shin.L', 'foot.L'], power=6, mirror=True)
G_ = lambda x, y, z: an_ * [1, 1, 0] + fo * x * FL + fs * y * U + UP * z * U
g = tube([G_(-.24, 0, .13), G_(.10, 0, .15), G_(.5, 0, .13), G_(.95, 0, .10), G_(1.24, 0, .08)], [(.10 * U, .09 * U), (.135 * U, .125 * U), (.135 * U, .11 * U), (.135 * U, .08 * U), (.09 * U, .05 * U)], 20, 4, sharp=180)
g.v[:, 2] = np.maximum(g.v[:, 2], .03 * U)
m.add(g.paint(C0).use('metal'), 'foot.L', mirror=True)
t = np.linspace(0, 2 * pi, 28, endpoint=False)
sx = .53 + .86 * cos(t); sw = .165 * np.abs(sin(t)) ** .7 * np.sign(sin(t))
lay = lambda k, z: np.array([G_(.53 + (x - .53) * k, y * k, z) for x, y in zip(sx, sw)])
m.add(_stitch([lay(.93, .0), lay(1.0, .012), lay(1.0, .045), lay(.95, .058)], True, 180).paint(IR).use('skin'), 'foot.L', mirror=True)
for k, (x0, x1, w0, h0) in enumerate(((.98, 1.36, .150, .118), (.55, 1.02, .165, .175), (.10, .62, .160, .270))):      # three lames over the instep
    rows = []
    for q in np.linspace(0, 1, 5):
        x = x0 + (x1 - x0) * q
        h_ = h0 * (1 - .22 * q) * (1 if k else (1 - .45 * q ** 2)); w_ = w0 * (1 if k else (1 - .40 * q ** 2.5))
        t = np.linspace(-1.42, 1.42, 15)
        rows.append(an_ * [1, 1, 0] + fo * x * FL + np.outer(sin(t) * w_ * U, fs) + np.outer((.045 + cos(t) ** .8 * h_ + .012) * U, UP))
    g = loft(rows, sharp=180).solidify(.022 * U)
    if np.sum(g.normals()[:, 2]) < 0 and False:
        g.f = [z[::-1] for z in g.f]
    g.col[:, :3] = CU(.35 + .2 * k)
    m.add(g.use('metal'), 'foot.L', mirror=True)
    m.add(cord(rows[0], UP, .010 * U, 1, False, None, BR), 'foot.L', mirror=True)
SP = .37                                                                # natural height of a spring
FC = m.P['ankle'] * [1, 1, 0] + fo * .40 * np.linalg.norm((m.P['toe'] - m.P['ankle'])[:2])
for q_, sfx in SIDES:
    c = FC * [q_, 1, 1]
    m.bone('coil' + sfx, c, c - UP * SP, 'foot' + sfx)
    m.bone('pad' + sfx, c - UP * SP, c - UP * (SP + .1), 'foot' + sfx)
    m.add(turned([(0, .015), (.066, .015), (.082, .004), (.085, -.012), (.080, -.026), (.050, -.032), (0, -.032)], 32, BR).aim(c, UP, FRONT), 'foot' + sfx)
    tn = 5.5
    q = np.linspace(0, 1, int(tn * 15))
    sq = .5 + (smoothstep(q, 0, 1) * .25 + q * .75 - .5) * 1.0
    rr = .056 + .020 * q ** 1.5
    P = np.stack([rr * cos(q * tn * 2 * pi) * q_, rr * sin(q * tn * 2 * pi), -.030 - sq * (SP - .058)], 1) + c
    g = tube(P, .0145, 8, 1, sharp=180)
    g.col[:, :3] = CU(.35 + .65 * (g.v[:, 2] - (c[2] - SP)) / SP)
    m.add(g.use('metal'), 'coil' + sfx)
    d = c - UP * SP
    m.add(turned([(0, .040), (.055, .040), (.082, .034), (.098, .016), (.104, -.002), (.104, -.010), (0, -.010)], 36, BR).move(*d).move(0, 0, .010), 'pad' + sfx)
    m.add(turned([(0, .004), (.107, .004), (.112, -.004), (.108, -.014), (0, -.014)], 36, IR, 'skin').move(*d).move(0, 0, .0145), 'pad' + sfx)
    m.add(rod(np.array([d + UP * .03, d + UP * (SP - .02)]), .018, 14, 1).paint(ST).use('metal'), 'pad' + sfx)
    m.add(turned([(.030, .03), (.044, .032), (.044, .055), (.030, .058)], 20, C1).move(*d), 'pad' + sfx)

# ---------------------------------------------------------------- the key, along the grip of her right hand
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
K_ = lambda x, y, z: g_ + side * x + pn * y + ax * z
m.bone('key', K_(0, 0, .10), K_(0, 0, 1.0), 'hand.R')
KL0, KL1 = -.40, 1.02
AK = (K_(0, 0, 0), ax, pn)
sh = turned([(0, KL0), (.016, KL0), (.018, -.16), (.030, -.15), (.030, -.12), (.0175, -.11), (.0175, .11), (.030, .12), (.030, .15), (.019, .16), (.0185, .50), (.029, .51), (.033, .53), (.029, .55), (.0185, .56), (.018, .96), (.028, .97), (.028, 1.00), (.018, 1.02), (0, KL1 + .015)], 20, C1)
m.add(sh.aim(*AK), 'key')
m.add(turned([(.0190, -.105), (.0215, -.10), (.0215, .10), (.0190, .105)], 16, L0, 'skin').aim(*AK), 'key')
# the bow: a cog with three rings, a cold light in the middle
bw = K_(0, 0, KL0 - .10)
m.add(gearring(.098, .060, 14, .018, .030).paint(BR).use('metal').aim(bw, pn, ax), 'key')
for k in range(3):
    t = 2 * pi * k / 3 + pi
    o = bw + (ax * cos(t) + side * sin(t)) * .125
    if k:
        pass
    m.add(ring(.052, .014, 28, 10, sharp=180).paint(C1).use('metal').aim(o, pn, ax), 'key')
    m.add(rod(np.array([bw + (ax * cos(t + pi / 3) + side * sin(t + pi / 3)) * .02, bw + (ax * cos(t + pi / 3) + side * sin(t + pi / 3)) * .070]), .010, 10, 1).paint(BR).use('metal'), 'key')
m.jewel((bw + pn * .004, pn, None), .10, EYE, BR, bone='key')
m.jewel((bw - pn * .004, -pn, None), .10, EYE, BR, bone='key')
# the bit: a broad blade with wards cut into it, a cog behind
M_ = np.stack([side, -pn, ax])
for x0, x1, z0, z1, th in ((-.004, .145, .622, .925, .034), (.10, .205, .622, .700, .030), (.10, .238, .738, .802, .030), (.10, .205, .838, .925, .030)):
    g = block((x1 - x0, th, z1 - z0), 1.0, .010, 2).move((x0 + x1) / 2, 0, (z0 + z1) / 2)
    g.col[:, :3] = CU(.25 + 3.0 * g.v[:, 0])
    g.v = g.v @ M_ + g_
    if np.linalg.det(M_) < 0:
        g.f = [q[::-1] for q in g.f]
    m.add(g.use('metal'), 'key')
for z in (.66, .77, .88):
    m.add(studs([K_(.075, .017, z), K_(.075, -.017, z)], [pn, -pn], .055), 'key')
m.add(gearring(.062, .02, 10, .016, .030).paint(BR).use('metal').aim(K_(-.045, 0, .775), pn, ax), 'key')

# ---------------------------------------------------------------- the satchel: eight plates folded over each other at her left hip
aa = 1.75
hb = m.torso(np.array([aa]), 97.5, np.array([.30 * U]))[0]
SN = unit(A(sin(aa), -cos(aa), .42))
SD = unit(-UP - SN * (-UP @ SN))
SX = np.cross(SD, SN)
m.bone('satchel', hb, hb + SN * .1, 'hips')
m.add(turned([(0, -.030), (.075, -.030), (.085, -.020), (.085, .0), (0, .0)], 32, L1, 'skin').aim(hb, SN, -SD), 'satchel')
FAN, NF, FR = [], 8, .40
for i in range(NF):
    b = m.bone(f'fan{i}', hb + SN * .0105 * i, hb + SN * (.1 + .0105 * i), 'satchel')
    FAN.append(b)
    hw = pi / NF * 1.10
    rr, tt = np.array([.055, .10, .18, .27, .35, FR - .012, FR]), np.linspace(-hw, hw, 9)
    top, bot = [], []
    for r in rr:
        w_ = np.clip(r / .16, .35, 1)                                    # narrow at the hub
        rim = r - .020 * (r > .3) * (np.abs(tt / hw) ** 6)
        dome = .022 * sin(pi * np.clip((r - .05) / FR, 0, 1)) * (1 - (tt / hw) ** 2)
        P = hb + SN * .0105 * i + np.outer(rim * cos(tt * w_), SD) + np.outer(rim * sin(tt * w_), SX)
        ed = .002 if r in (rr[0], rr[-1]) else .0038
        e_ = np.where(np.abs(tt / hw) > .99, .002, ed)
        top.append(P + np.outer(dome + e_, SN)); bot.append(P + np.outer(dome - e_, SN))
    v = np.concatenate(top + bot); n = len(tt); k = len(rr)
    f = [(a_ * n + c_, a_ * n + c_ + 1, (a_ + 1) * n + c_ + 1, (a_ + 1) * n + c_) for a_ in range(k - 1) for c_ in range(n - 1)]
    f += [tuple(x + k * n for x in q[::-1]) for q in f]
    T_ = lambda a_, c_: a_ * n + c_
    Bt = lambda a_, c_: (k + a_) * n + c_
    for a_ in range(k - 1):
        f += [(T_(a_ + 1, 0), Bt(a_ + 1, 0), Bt(a_, 0), T_(a_, 0)), (T_(a_, n - 1), Bt(a_, n - 1), Bt(a_ + 1, n - 1), T_(a_ + 1, n - 1))]
    for c_ in range(n - 1):
        f += [(T_(0, c_), Bt(0, c_), Bt(0, c_ + 1), T_(0, c_ + 1)), (T_(k - 1, c_ + 1), Bt(k - 1, c_ + 1), Bt(k - 1, c_), T_(k - 1, c_))]
    g = Geo(v, f, sharp=60)
    if np.sum(g.normals()[:k * n] @ SN) < 0:
        g.f = [q[::-1] for q in g.f]
    rad = np.linalg.norm(g.v - hb, axis=1) / FR
    g.col[:, :3] = CU(.15 + .75 * rad) if i % 2 == 0 else CU(-.1 + .6 * rad)
    m.add(g.use('metal'), b)
    off_ = SN * (.008 * i)
    for r, wr in ((FR - .006, .0075), (.27, .0035)):
        t = np.linspace(-hw, hw, 13)
        rim = r - .020 * (r > .3) * (np.abs(t / hw) ** 6)
        P = hb + SN * .0105 * i + np.outer(rim * cos(t), SD) + np.outer(rim * sin(t), SX) + np.outer(.022 * sin(pi * np.clip((r - .05) / FR, 0, 1)) * (1 - (t / hw) ** 2) + .005, SN)
        m.add(cord(P, SN, wr, 1, False, None, BR), b)
    o = hb + SD * (FR + .004) + SN * (.002 + .0105 * i)                               # a cog tooth on the rim
    m.add(block((.052, .016, .036), .8, .006, 2).paint(BR).use('metal').aim(o, SD, -SN), b)
    m.add(studs([hb + SD * .33 + SN * (.012 + .0105 * i)], [SN], .034), b)
hc = hb + SN * (.0105 * NF + .006)
m.add(turned([(0, -.02), (.070, -.02), (.080, -.008), (.078, .010), (.055, .022), (.048, .014), (0, .014)], 32, BR).aim(hc, SN, -SD), 'satchel')
m.add(gearring(.045, .020, 10, .011, .016).paint(C1).use('metal').aim(hc + SN * .020, SN, -SD), 'satchel')
m.jewel((hc + SN * .024, SN, None), .085, EYE, BR, bone='satchel')
# its strap across the breastplate
for back in (False, True):
    X_ = np.linspace(-11.5, 13.0, 26)
    q = [m.spot(x, 131.0 - (x + 11.5) * (1.22 if not back else 1.18), back) for x in X_]
    q = [i for i in q if i is not None]
    P, N_, W_ = (np.array([i[j] for i in q]) for j in range(3))
    P, N_, W_ = m._smooth_line(P + N_ * .078 * U, N_, W_, False, 8, .06 * U)
    g = cord(P, N_, .050 * U, .30, False, W_, L1, 10, 'skin')
    m._put(g, g.cordw)

# ---------------------------------------------------------------- effects: cold light and wind
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


W0_, W1_, W2_ = '#ffffff', '#c4fff0', '#2fc4ae'
LY = -3.0                                                               # where she lands
END = A(0, LY, .02)


def hoops(R, w, waves=0, amp=.0, n=72, cols=(W2_, W1_, W0_), al=1.0, h=0.0):
    """A ring of light in the XY plane with a bright middle; waves make it tremble like a struck spring."""
    n = max(n, waves * 6)
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + amp * sin(a * waves))
    v, c = [], []
    for k, col_, al_ in ((-1, cols[0], 0), (-.45, cols[1], .9), (0, cols[2], 1), (.45, cols[1], .9), (1, cols[0], 0)):
        q = rr + w * k
        v.append(np.stack([q * cos(a), q * sin(a), 0 * a + h], 1)); c.append(np.tile(np.append(rgb(col_), al_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def cloud(r0=.17, lobes=16, seed=.6, top='#d8d2cc', low='#66757e'):
    """A rolling ring of dust in one piece, about the origin on the ground, radius 1, with even round lobes."""
    nu, nv = lobes * 6, 8
    t = np.arange(nu) * 2 * pi / nu
    r_ = r0 * (1 + .28 * np.abs(cos(t * lobes / 2)) ** .6 + .20 * sin(5 * t + seed))
    u = np.radians(np.linspace(-12, 192, nv))
    q = 1 + np.outer(r_, cos(u)) * 1.3
    v = np.stack([q * cos(t)[:, None], q * sin(t)[:, None], np.maximum(.012, np.outer(r_, sin(u)) * 1.15)], -1).reshape(-1, 3)
    g = Geo(v, [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)], mat='fx', sharp=180)
    if g.normals()[:, 2].sum() < 0:
        g.f = [x[::-1] for x in g.f]
    g.col[:, :3] = mix(low, top, smoothstep(v[:, 2], 0, r0 * 1.4) * .6 + .4 * smoothstep(g.normals() @ unit((-.35, -.25, .9)), -.2, .8))
    return g


for k in range(3):
    fxb(f'fx_ring{k}', END)
    m.add(hoops(1.0, .075 - .012 * k, 18 + 6 * k, .035).move(*(END + UP * (.02 + .012 * k))), f'fx_ring{k}')
fxb('fx_star', END + UP * .15)
g = []
for i in range(14):
    a = 2 * pi * i / 14
    d = A(cos(a), sin(a), .22 + .30 * (i % 2)) * (.85 if i % 2 else 1.25)
    n = unit(np.cross(d, UP)) * .055
    n2 = unit(np.cross(d, n)) * .055
    for q in (n, n2):
        g.append(Geo(np.array([d * .12, d * .35 + q, d, d * .35 - q]), [(0, 1, 2, 3)], np.array([[*rgb(W0_), 1], [*rgb(W1_), 1], [*rgb(W2_), .5], [*rgb(W1_), 1]]), mat='fx', sharp=180))
m.add(many(g).move(*(END + UP * .15)), 'fx_star')
fxb('fx_dust', END)
m.add(cloud(.13, 18).move(*END), 'fx_dust')
fxb('fx_puff', (0, 0, 0))
m.add(cloud(.14, 16, 2.0), 'fx_puff')
fxb('fx_blast', (0, 0, .05))
m.add(hoops(1.0, .10).move(0, 0, .05), 'fx_blast')
for k in range(3):                                                      # wind that winds round her as she goes up and comes down
    fxb(f'fx_gust{k}', (0, 0, 1.0))
    a = np.linspace(0, 1, 26)
    t, z = a * 4.4 + k * 2.1, (a - .5) * 1.1 + .25 * (k - 1)
    R = .62 + .10 * k
    wd = .085 * sin(pi * np.clip(a, .02, .98)) ** .7
    v, c = [], []
    for q, col_, al_ in ((-1, W2_, 0), (0, W0_, .95), (1, W2_, 0)):
        v.append(np.stack([R * cos(t), R * sin(t), z + q * wd], 1)); c.append(np.column_stack([np.tile(rgb(col_), (26, 1)), al_ * a]))
    m.add(Geo(np.vstack(v) + A(0, 0, 1.0), [(j * 26 + i, j * 26 + i + 1, (j + 1) * 26 + i + 1, (j + 1) * 26 + i) for j in range(2) for i in range(25)], np.vstack(c), mat='fx', sharp=180), f'fx_gust{k}')
fxb('fx_fall', END, UP, 1.0)                                            # streaks above the landing
g = []
for i in range(9):
    a = i * 2 * pi / 9 + 1.2; r_ = .44 + .07 * (i % 3)
    p = A(r_ * cos(a), r_ * sin(a), .25 + .10 * (i % 3)); L_ = 1.7 + .5 * (i % 3)
    for n in (A(.030, 0, 0), A(0, .030, 0)):
        g.append(Geo(np.array([p, p + UP * L_ * .25 + n, p + UP * L_, p + UP * L_ * .25 - n]), [(0, 1, 2, 3)], np.array([[*rgb(W0_), 1], [*rgb(W1_), .9], [*rgb(W2_), 0], [*rgb(W1_), .9]]), mat='fx', sharp=180))
m.add(many(g).move(*END), 'fx_fall')
GC = A(.02, -.72, 1.14)                                                 # the heart of the shield
fxb('fx_guard', GC)
g = many([hoops(.86, .055), hoops(.70, .022, 24, .03)])
m.add(g.aim(GC, FRONT, UP), 'fx_guard')
fxb('fx_whirl', GC)
g = []
for k in range(5):
    c = crescent(.98, 0, 62, .16, (W0_, W1_, W2_), 18, .9)
    ro = np.array(Matrix.Rotation(2 * pi * k / 5, 3, 'Z'))
    c.v = c.v @ ro.T; g.append(c)
m.add(many(g).aim(GC + FRONT * .03, FRONT, UP), 'fx_whirl')
fxb('fx_clash', GC)
m.add(many([star(.95, 6, .12, W0_, W1_), hoops(.42, .05)]).aim(GC + FRONT * .10, FRONT, UP), 'fx_clash')


# ---------------------------------------------------------------- posture
def raised(p, dz, dy=0.0):
    """The whole pose carried up by dz (on the springs) and forward by dy metres."""
    h = dict(p['hips']); l_ = h.get('loc', (0, 0, 0)); h['loc'] = (l_[0], l_[1] + dy, l_[2] + dz); p['hips'] = h
    p['_ik'] = {k: ((t[0][0], t[0][1] + dy, t[0][2] + dz), t[1]) for k, t in p['_ik'].items()}
    return p


def arms(p, at, tip, left, palm=(.3, 0, -1), pole=(-.8, .6, -.7), lpole=(.9, .7, -.4), W=None):
    m.hold(p, -1, at, tip, palm, pole)
    m.place(p, 'arm.L', left, lpole, W)
    return p


def ground(base, dz, y, at, tip, left, **k):
    """A pose on the springs, compressed or stretched to dz, y metres from home. Hands are given as if she stood at home, on her soles."""
    return raised(arms(base, at, tip, left, **k), dz, y)


def air(y, z, lean, turn, legs, at, tip, left, pitch=35, spine=8, **k):
    """In flight: hips at height z; legs = ankles and hands measured from the hips."""
    p = m.stand(1, turn, 1, 0, .5)
    O = A(0, y, z)
    p['hips'] = dict(rot=(lean, 0, turn), loc=tuple(O - m.P['hips']))
    p['spine'], p['chest'] = (spine, 0, 0), (spine, 0, 0)
    p['neck'], p['head'] = (-lean * .4, 0, -turn * .4), (-lean * .3 - spine, 0, -turn * .4)
    for q_, t in zip((1, -1), legs):
        m.place(p, 'leg.L' if q_ > 0 else 'leg.R', O + A(*t), (q_ * .25, -1, .1), quat((pitch, 0, q_ * 8)))
    return arms(p, O + A(*at), tip, O + A(*left), **k)


STANCE = lambda: m.fight(1, .12, .92, 26, 3)
READY = ground(STANCE(), SP, 0, (-.42, -.20, .92), (-.42, -.10, .90), (.37, -.10, .84), palm=(.5, .2, -.8), pole=(-.9, .5, -.5), lpole=(1, .55, -.1))
m.stance(READY)
BREATH = ground(m.fight(1, .17, .92, 30, 5), SP - .035, 0, (-.43, -.21, .895), (-.44, -.13, .89), (.375, -.11, .82), palm=(.5, .2, -.8), pole=(-.9, .5, -.5), lpole=(1, .55, -.1))
COIL_ = {f'coil{q}': FC * [s_, 1, 1] for s_, q in SIDES}


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def springs(a, f, nat=None):
    """Every coil runs from the sole to its plate; the plate stands on the ground as long as the spring reaches it."""
    n_ = SP * (curve(f, nat) if nat else 1.0)
    for q_, sfx in SIDES:
        c = FC * [q_, 1, 1]
        W = a.d('foot' + sfx).to_quaternion()
        p = a.at('foot' + sfx, c)
        dn = W @ Vector((0, 0, -1))
        near = 1 - float(smoothstep(p.z, SP * 1.0, SP * 1.8))
        d = dn.lerp(Vector((0, 0, -1)), .15 + .85 * near).normalized()
        L = min(n_, max(p.z, .05) / max(-d.z, .3)) if near > 0 else n_
        T = Vector((0, 0, -1)).rotation_difference(d) @ Quaternion((0, 0, 1), W.to_euler('XYZ').z)
        a.turn('coil' + sfx, T); a._set('coil' + sfx, None, None, (1, L / SP, 1))
        a.put('pad' + sfx, p + d * L, T)


m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 26, 70), lambda a, f: (springs(a, f), a._set('wind', Quaternion(Vector(nb), 2 * pi * 2 * f / 90 / 16 * 4))), loop=True, step=3)

ATT, HIT = 78, 36
CR = dict(palm=(.4, 0, -1))
CROUCH = ground(m.fight(1, .72, 1.0, 12, 22), .17, 0, (-.52, .12, .62), (-.35, .55, .75), (.46, .10, .62), pole=(-1, .6, .2), lpole=(1, .6, .2), **CR)
LAUNCH = air(-.25, 1.75, 4, 6, ((.12, .10, -.78), (-.13, .22, -.76)), (-.36, -.12, .62), (-.25, .10, 1), (.34, -.10, .78), pitch=48, spine=-6, **CR)
APEX = air(-1.55, 4.0, 18, -14, ((.17, -.20, -.42), (-.17, .06, -.52)), (-.22, .02, .98), (.10, .62, .78), (.42, -.34, .52), pitch=40, spine=10, palm=(.2, -1, 0), pole=(-1, -.2, .2))
DIVE = air(-2.72, 2.15, -16, 0, ((.12, -.24, -.74), (-.12, -.26, -.72)), (-.22, -.10, .95), (.05, .45, .9), (.52, .08, .56), pitch=-8, spine=10, palm=(.2, -1, 0), pole=(-1, -.2, .2))
LAND = ground(m.fight(1, .70, 1.12, 16, 24), .13, LY + .12, (-.20, -.64, .52), (.16, -.93, -.10), (.60, .22, .82), palm=(-1, 0, -.3), pole=(-1, .3, .1), lpole=(.8, .4, .6))
SINK = ground(m.fight(1, .82, 1.12, 16, 27), .10, LY + .12, (-.20, -.66, .44), (.16, -.93, -.12), (.62, .26, .78), palm=(-1, 0, -.3), pole=(-1, .3, .1), lpole=(.8, .4, .6))
REB = ground(m.fight(1, .30, .92, 14, 10), .43, LY + .12, (-.26, -.52, .72), (.10, -.95, .10), (.58, .14, .92), palm=(-1, 0, -.3), pole=(-1, .3, .1), lpole=(.8, .4, .5))
SET = ground(m.fight(1, .42, .92, 18, 12), .29, LY + .12, (-.30, -.48, .66), (.02, -.96, .06), (.54, .06, .86), palm=(-1, 0, -.3), pole=(-1, .3, .1), lpole=(.8, .4, .4))
GATHER = ground(m.fight(1, .70, .95, 16, 16), .17, LY + .12, (-.42, -.20, .66), (-.30, -.75, .60), (.44, -.05, .66), pole=(-1, .6, .1), lpole=(1, .6, .1), **CR)
HOP = air(-1.45, 2.20, 10, 14, ((.15, -.18, -.50), (-.15, -.06, -.56)), (-.40, -.10, .20), (-.38, -.20, .90), (.46, -.05, .30), pitch=20, **CR)
HOME = ground(m.fight(1, .55, .95, 22, 12), .18, 0, (-.44, -.18, .72), (-.40, -.22, .88), (.40, -.06, .68), pole=(-.9, .5, -.3), lpole=(1, .55, 0), **CR)
K = m.blink({}, HIT + 1, shut=.4)
show(K, 'fx_puff', (15, .25), (21, .80, (0, 0, 0), (0, 0, 20)), (26, .95), (31, 0, (0, 0, -.05)))
show(K, 'fx_blast', (15, .2), (19, .9, (0, 0, .15)), (24, 1.35, (0, 0, .5)), (28, 0, (0, 0, .7)))
for k in range(3):
    up_, dn_ = (17 + k, (0, -.3, .8)), (HIT - 6 + k, (0, LY + .3, 1.0))
    show(K, f'fx_gust{k}', (16 + k, .5, (0, -.2, .3), (0, 0, 0)), (20 + k, 1.0, (0, -.7, 1.7), (0, 0, 120)), (25 + k, .02, (0, -1.4, 3.0), (0, 0, 250)),
         (HIT - 7 + k, .5, (0, -2.4, 1.8), (0, 0, 60)), (HIT - 3 + k, .95, (0, LY + .1, .5), (0, 0, 180)), (HIT + 2 + k, 0, (0, LY + .1, -.1), (0, 0, 300)))
show(K, 'fx_fall', (HIT - 5, (.8, .5, .8), (0, 0, .8)), (HIT - 1, (1, 1.15, 1), (0, 0, .1)), (HIT + 4, (.7, 1.2, .7), (0, 0, .2)), (HIT + 8, 0, (0, 0, .4)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.15), (HIT + 4, .95), (HIT + 9, 0))
for k in range(3):
    t = HIT + 5 * k
    show(K, f'fx_ring{k}', (t, .15, (0, 0, 0), (0, 0, 0)), (t + 5, 1.05 + .15 * k, (0, 0, 0), (0, 0, 14)), (t + 10, 1.45 + .15 * k, (0, 0, 0), (0, 0, -8)), (t + 14, 0, (0, 0, 0), (0, 0, 10)))
show(K, 'fx_dust', (HIT, .25), (HIT + 5, .85, (0, 0, 0), (0, 0, 15)), (HIT + 8, .92), (HIT + 12, 0, (0, 0, -.05)))
NAT = {0: 1, 12: 1, 17: 1.25, 20: .86, 23: 1.10, 26: .95, 30: 1.0, 33: 1.05, 60: 1.15, 64: .92, 68: 1.0, ATT: 1}
WIND = {0: 0, 4: 0, 14: -300, 18: 420, 34: 700, 44: 720, ATT: 720}


def att(a, f):
    springs(a, f, NAT)
    a._set('wind', Quaternion(Vector(nb), math.radians(curve(f, WIND))))
    a._set('needle', Quaternion(Vector(nn_), math.radians(curve(f, {0: 0, 12: 130, 17: 250, HIT: 360, 60: 360, ATT: 360}))))


m.play('attack', ATT, {11: CROUCH, 14: CROUCH, 18: LAUNCH, 26: APEX, 32: DIVE, HIT: LAND, HIT + 3: SINK, 44: REB, 49: SET, 54: SET, 59: GATHER, 66: HOP, 72: HOME}, K, att, hit=HIT)

DEF, GA, GB, BL = 66, 14, 48, 31
SH_ = A(.02, -.52, .84)
GUARD = lambda y, sq, dz: ground(m.fight(1, sq, 1.05, 22, 10), dz, y, (-.50, .06, .86), (-.50, .45, .80), tuple(SH_ + A(.05, .09, .02)), pole=(-1, .4, .1), lpole=(1, .1, -.6), palm=(.4, .3, -1))
RAISE, PUSH = GUARD(0, .48, .22), GUARD(.16, .62, .17)
F0 = Matrix([list(SN), list(SD), list(np.cross(SN, SD))]).transposed()
n1 = unit(FRONT + UP * .10); d1 = unit(-UP - n1 * (-UP @ n1))
F1 = Matrix([list(n1), list(d1), list(np.cross(n1, d1))]).transposed()
TURN = (F1 @ F0.transposed()).to_quaternion()


def guard(a, f):
    springs(a, f)
    w = curve(f, {0: 0, 3: 0, 11: 1, GB + 4: 1, GB + 13: 0, DEF: 0})
    push = .13 * curve(f, {0: 0, BL - 1: 0, BL + 3: 1, BL + 12: .35, GB: 0, DEF: 0})
    if w > 1e-3:
        q0, p0 = a.d('satchel').to_quaternion(), a.at('satchel', hb)
        sc = 1 + .62 * curve(f, {0: 0, 6: 0, GA + 1: 1.08, GA + 5: 1, BL - 1: 1, BL + 2: .90, BL + 7: 1, GB: 1, GB + 9: 0, DEF: 0})
        P_ = p0.lerp(Vector(GC) + Vector((0, push, 0)), w) + Vector((.22, -.18, 0)) * math.sin(pi * min(max(w, 0), 1))
        a.put('satchel', P_, q0.slerp(TURN, min(max(w, 0), 1)), sc)
        h = a.at('satchel', hb - SN * .05)
        a.reach('upper.L', 'fore.L', 'hand.L', h.lerp(a.at('hand.L', a.h['hand.L']), 1 - float(smoothstep(w, .35, .95))), (1, .1, -.6)) if w > .35 else None
    o = curve(f, {0: 0, 8: 0, GA + 2: 1.03, GA + 6: 1, GB: 1, GB + 9: 0, DEF: 0})
    for i, b in enumerate(FAN):
        a._set(b, Quaternion(Vector(SN), 2 * pi * i / NF * o), None, None)


K = m.blink({}, BL, 58, shut=.3)
show(K, 'fx_guard', (GA - 2, .2, (0, 0, 0), (0, 0, 0)), (GA + 4, 1.0), (BL - 1, 1.0), (BL + 3, 1.10, (0, .13, 0)), (BL + 10, 1.0, (0, .05, 0)), (GB, 1.0), (GB + 6, 0))
show(K, 'fx_whirl', (GA - 1, .4, (0, 0, 0), (0, 0, 0)), (GA + 5, 1.0, (0, 0, 0), (0, 60, 0)), (BL, 1.0, (0, 0, 0), (0, 150, 0)), (BL + 4, 1.18, (0, .13, 0), (0, 220, 0)), (GB, 1.0, (0, 0, 0), (0, 330, 0)), (GB + 7, 0, (0, 0, 0), (0, 390, 0)))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 12, 0)), (BL + 4, .85, (0, .13, 0), (0, 25, 0)), (BL + 9, 0, (0, .1, 0), (0, 40, 0)))
m.play('defend', DEF, {11: RAISE, BL - 1: RAISE, BL + 3: PUSH, BL + 12: RAISE, GB: RAISE}, K, guard, guard=(GA, GB))

# the entrance: wound down to the last coil, then the key turns, she leaps once and lands in her stance
LOW = ground(m.fight(1, .92, 1.0, 14, 26), .12, 0, (-.44, -.42, .56), (.78, -.46, .42), (.40, -.34, .52), palm=(0, -.4, -1), pole=(-1, .4, .1), lpole=(1, .4, .1))
COILED = ground(m.fight(1, 1.0, 1.0, 14, 30), .09, 0, (-.44, -.42, .50), (.78, -.46, .38), (.40, -.32, .46), palm=(0, -.4, -1), pole=(-1, .4, .1), lpole=(1, .4, .1))
UP_ = air(0, 1.95, 2, 10, ((.12, .06, -.74), (-.14, .16, -.72)), (-.34, -.14, .66), (.10, -.30, .95), (.42, .02, .62), pitch=44, spine=-5, **CR)
TOP = air(0, 2.30, 6, 16, ((.17, -.16, -.46), (-.17, .02, -.56)), (-.30, -.14, .78), (-.55, .30, .78), (.46, .0, .52), pitch=26, spine=0, **CR)
DOWN = ground(m.fight(1, .72, 1.02, 22, 18), .13, 0, (-.44, -.26, .68), (-.40, -.40, .82), (.44, -.12, .60), palm=(.5, .2, -.8), pole=(-.9, .5, -.4), lpole=(1, .55, -.1))
BOUNCE = ground(m.fight(1, .06, .92, 26, 1), SP + .05, 0, (-.42, -.20, .95), (-.42, -.08, .90), (.37, -.09, .88), palm=(.5, .2, -.8), pole=(-.9, .5, -.5), lpole=(1, .55, -.1))
K = m.blink({}, 5, 36, shut=.2)
home = lambda p: tuple(A(*p) - END)
show(K, 'fx_blast', (14, .2), (18, .9, (0, 0, .15)), (23, 1.3, (0, 0, .45)), (27, 0, (0, 0, .6)))
for k in range(3):
    show(K, f'fx_gust{k}', (13 + k, .5, (0, 0, .1), (0, 0, 0)), (19 + k, 1.0, (0, 0, .9), (0, 0, 150)), (26 + k, .9, (0, 0, .7), (0, 0, 290)), (32 + k, 0, (0, 0, .1), (0, 0, 400)))
for k in range(2):
    t = 32 + 5 * k
    show(K, f'fx_ring{k}', (t, .15, home((0, 0, .02)), (0, 0, 0)), (t + 5, .85 + .15 * k, home((0, 0, .02)), (0, 0, 14)), (t + 10, 1.15 + .15 * k, home((0, 0, .02)), (0, 0, -8)), (t + 13, 0, home((0, 0, .02)), (0, 0, 10)))
show(K, 'fx_puff', (32, .25), (37, .80, (0, 0, 0), (0, 0, 20)), (41, .92), (46, 0, (0, 0, -.05)))


def wake(a, f):
    springs(a, f, {0: 1, 12: 1, 16: 1.2, 19: .88, 22: 1.08, 26: 1, 60: 1})
    a._set('wind', Quaternion(Vector(nb), math.radians(curve(f, {0: 0, 2: 0, 12: -270, 17: 180, 34: 360, 60: 360}))))
    a._set('needle', Quaternion(Vector(nn_), math.radians(curve(f, {0: -120, 10: 60, 20: 0, 60: 0}))))


m.play('summon', 58, {0: LOW, 8: COILED, 11: COILED, 16: UP_, 23: TOP, 32: DOWN, 35: DOWN, 43: BOUNCE, 58: READY}, K, wake)

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'sizes' in args:
        m._dress(); [f._dress() for f in m._forms]
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0] if g.w else '') for g in m.parts), key=lambda x: -x[0])
        print(sum(x[0] for x in L), L[:30])
    elif args and args[0].endswith('.png'):
        clip, *fr = args[1:] or ['']
        v = (('body', 25, 5), ('body', 155, 8), ('body', 90, 5), ('chest', 25, 3), ('chest', 155, 10), ('foot.L', 30, 8))
        m.preview(args[0], [('body', 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=dict(clip='attack', frame=47, yaw=30, pitch=0, zoom=1.30, shift=(-.04, .0)), ao=0 if '--draft' in sys.argv else .5)
