"""Knellis, Bell Mourner: a tall mourner veiled from the crest to the ground, so that her own outline is a bell. Nobody has seen more of her than
two lights behind the veil. She carries the grave bell on a long chain that runs through both hands, and swings it like a flail.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *


class Mourner(Human):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Mourner('knellis', 'Knellis, Bell Mourner', H=1.9, build=dict(BUILD['f'], heads=7.7), deck='Undead', attribute='DARK', type='Spirit', level=4, role='small',
            atk=1800, defense=1100, accent='#6dffc6', range='melee', reach=3.3,
            lore='She walks behind every coffin, and no one remembers inviting her. When her bell falls silent, the living feel how heavy their arms have become.')
m.budget = 120000
U = m.U
J0, J1, J2, J3, J4 = '#0d2b26', '#23594e', '#48907f', '#8fcfbb', '#d5f3e8'         # jade, dark to light
BR, BR2, BR3 = '#c98f45', '#7d4f22', '#f0c57e'                                       # old bronze
BONE, BONE2 = '#efe6cf', '#b9a986'
EYE, PALE = '#7dffcf', '#eafff6'
hyp = np.hypot
m.hands(left=205, right=225)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .185 * U, _a, _p)              # where the closed fingers really meet
_g, _a, _p = m.grip[1]
m.grip[1] = (_g - np.cross(_a, _p) * .150 * U - _p * .160 * U, _a, _p)


SGN = {}                                                                 # sheets whose outside is the other way round


def cloth(fn, nu, nv, th, wrap=False):
    """A sheet of cloth with two sides and round edges from fn(u, q) -> points (u across -1..1, q 0..1 down). Its outside is where the normal of
    (d/du x d/dq) points. g.u, g.q, g.out for colours and weights."""
    u = np.linspace(-1, 1, nu + 1)[:-1] if wrap else np.linspace(-1, 1, nu)
    q = np.linspace(0, 1, nv)
    G, Q = np.meshgrid(u, q)
    e = 1e-3
    P = fn(G, Q)
    s_ = SGN.get(fn, 1)
    N = s_ * np.cross(fn(G + e, Q) - fn(G - e, Q), fn(G, np.minimum(Q + e, 1)) - fn(G, np.maximum(Q - e, 0)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    taper = np.minimum(1, .45 + np.minimum(Q, 1 - Q) * 14)[..., None]
    if not wrap:
        taper = np.minimum(taper, np.minimum(1, .45 + (1 - np.abs(G)) * 14)[..., None])
    A_, B_ = P + N * th / 2 * taper, P - N * th / 2 * taper
    k = len(u)
    i = np.arange(nv * k).reshape(nv, k)
    j2 = lambda c: (c + 1) % k
    F = []
    for r in range(nv - 1):
        for c in range(k if wrap else k - 1):
            a, b, d, f = i[r, c], i[r, j2(c)], i[r + 1, j2(c)], i[r + 1, c]
            F.append((a, b, d, f)); F.append(tuple(nv * k + x for x in (f, d, b, a)))
    rim = [(i[-1, c], i[-1, j2(c)]) for c in range(k if wrap else k - 1)] + [(i[0, j2(c)], i[0, c]) for c in range(k if wrap else k - 1)]
    if not wrap:
        rim += [(i[r, 0], i[r + 1, 0]) for r in range(nv - 1)] + [(i[r + 1, -1], i[r, -1]) for r in range(nv - 1)]
    F += [(b, a, a + nv * k, b + nv * k) for a, b in rim]
    F = [f[::-1] for f in F] if s_ > 0 else F
    g = Geo(np.vstack([A_.reshape(-1, 3), B_.reshape(-1, 3)]), F, mat='cloth', sharp=180)
    g.u, g.q, g.out = np.tile(G.ravel(), 2), np.tile(Q.ravel(), 2), np.arange(2 * nv * k) < nv * k
    return g


def on_cloth(fn, us, qs, lift):
    """Points a little outside a sheet, and the outward normals there."""
    us, qs = np.asarray(us, float), np.asarray(qs, float)
    e = 1e-3
    N = SGN.get(fn, 1) * np.cross(fn(us + e, qs) - fn(us - e, qs), fn(us, np.minimum(qs + e, 1)) - fn(us, np.maximum(qs - e, 0)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    return fn(us, qs) + N * lift, N


def put(g, w):
    """w: {bone: weights}"""
    g.w = ('map', w, 0)
    return m.add(g)


def hem(fn, us, qs, r, col, wfn, lift=0.0, closed=False, mat='metal', sides=6):
    """A cord along a line (us, qs) of a sheet; wfn(u, q) gives its weights."""
    P, N = on_cloth(fn, us, qs, lift)
    c = cord(P, N, r, 1, closed, None, col, sides, mat)
    uu, qq = np.repeat(us, sides), np.repeat(qs, sides)
    if not closed:
        uu, qq = np.append(uu, [us[0], us[-1]]), np.append(qq, [qs[0], qs[-1]])
    return put(c, wfn(uu, qq))


def gem(p, n, r=.05, tall=1.0, rays=0, bone='head', up=None, col='#54ffc0'):
    n, R = unit(n), r * U
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    p_ = lambda g: m.add(g.aim(p, n, up), bone)
    p_(lathe([(0, -.4 * R), (1.18 * R, -.4 * R), (1.34 * R, 0), (1.20 * R, .24 * R), (1.0 * R, .12 * R)], 20, 1, 180).scale(1, tall, 1).paint(BR).use('metal'))
    g = lathe([(1.02 * R, .06 * R), (.92 * R, .32 * R), (.62 * R, .54 * R), (0, .66 * R)], 20, 1, 180).scale(1, tall, 1)
    p_(g.grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .35)), 'y').use('gem'))
    p_(ball((R * .16, R * .22, R * .05), 8, 4).move(-R * .30, R * .38 * tall, R * .54).paint('#ffffff').use('glow:#ffffff'))
    for i in range(rays):
        a = 2 * pi * i / rays
        p_(ball(R * .17, 8, 5).move(1.58 * R * cos(a), 1.58 * R * tall * sin(a), 0).paint(BR).use('metal'))


# ================================================================ body under the cloth
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(c.arm + 3, c.z - 129)), .006, lambda c: ramp([(0, J1), (.5, '#2c6b5d'), (1, BONE)], .5 * smoothstep(c.hand, -2, 3) + .5 * smoothstep(c.fo, 1.36, 1.42)), None, mat='skin', relax=1)
m.shell(lambda c: lo(c.z - 95, 131 - c.z, c.trunk + 1), .022, lambda c: ramp([(0, J0), (1, J1)], (c.z - 95) / 32), None, mat='cloth')
# a bodice of dark plate with one bronze edge, and long gloves of the same plate
m.shell(lambda c: lo(c.z - 99.5 + .55 * np.maximum(8 - c.ax, 0) * (c.y < 0), 130 - c.z, c.trunk), .044, lambda c: ramp([(0, J0), (.6, J1), (1, J2)], (c.z - 98) / 30), BR, mat='bone', relax=12, trim_r=.012)
m.shell(lambda c: lo((c.fo - .30) * 24, (1.0 - c.fo) * 24, c.arm), .030, lambda c: ramp([(0, J2), (1, J1)], (c.fo - .3) / .7), BR, mat='bone', relax=5)
m.shell(lambda c: lo((c.fo - .98) * 24, (1.38 - c.fo) * 24, c.arm), .022, lambda c: ramp([(0, J2), (1, J1)], (c.fo - 1) / .4), BR, mat='bone', relax=2, trim_r=.010)      # plate over the backs of the hands, bare bone beyond
for k in range(3):                                                       # ribs of polished bone laid over the bodice
    z_ = 115.5 - 4.6 * k
    m.draw([(1.0, z_ - 2.6), (4.0, z_ - 1.8), (7.4, z_ - .2), (9.6 - .5 * k, z_ + 2.6)], off=.056, r=.026 - .003 * k, col=BONE, mat='bone', mirror=True)
m.shoes('#1c463d', '#0b1b18', shaft=.45, trim=BR)

# ================================================================ the crest: a tall arch over the brow, like the crown of a bell
HC = m.HC
CO = HC + A(0, .06, .05) * U                                             # the middle of the arch
ARX, ARZ = .74, 1.18


def crest(th, s, y=0.0):
    """th 0 (her right) .. pi (her left), s 0 at the head band .. 1 at the rim; y = offset along its thickness."""
    th, s = np.broadcast_arrays(np.asarray(th, float), np.asarray(s, float))
    rx, rz = .455 + (ARX - .455) * s, .52 + (ARZ - .52) * s
    pt = 1 + .07 * np.exp(-((th - pi / 2) / .28) ** 2) * s                  # a soft point at the top
    return CO + np.stack([-rx * cos(th), -.08 + .10 * s + .16 * np.abs(cos(th)) ** 1.5 + .26 * s * s + y, rz * pt * sin(th) - .16 * np.abs(cos(th)) ** 6], -1) * U


TH0, TH1 = -.10, pi + .10
g = cloth(lambda u, q: crest(TH0 + (TH1 - TH0) * (u + 1) / 2, q), 56, 9, .060 * U)
g.col[:, :3] = ramp([(0, J0), (.55, J1), (1, J2)], g.q)
m.add(g.use('bone'), 'head')
t_ = np.linspace(TH0, TH1, 54)
for s_, r_ in ((1.0, .036), (.80, .015), (.02, .030)):
    P = crest(t_, s_, -.044 if s_ < 1 else 0)
    m.add(cord(P, P - CO, r_ * U, 1, False, None, BR, 8), 'head')
for i in range(9):                                                      # rays of polished bone between the rims
    th = pi * (i + .5) / 9
    P = crest(th, np.linspace(.03, .80, 9), -.050)
    k = np.linspace(0, 1, 9)
    m.add(cord(P, FRONT, U * (.022 + .034 * sin(pi * k ** 1.5) ** 1.1), .7, False, None, BONE, 10, 'bone').tint(BONE2, np.append(np.repeat(1 - k, 10), [1, 0]) * .7), 'head')
gem(crest(pi / 2, .90, -.060), FRONT + UP * .25, .085, 1.3, 0)
for q in (1, -1):                                                        # a small bell hangs at each temple
    e = crest(pi / 2 + q * (pi / 2 + .04), .88, -.05)
    m.add(ring(.030 * U, .010 * U, 14, 6).rot(90).move(*(e + A(0, -.02, -.06) * U)).paint(BR).use('metal'), 'head')
    m.add(lathe([(0, .20 * U), (.05 * U, .195 * U), (.075 * U, .14 * U), (.085 * U, .06 * U), (.125 * U, 0), (.105 * U, .0), (0, .06 * U)], 22, 2, 180).move(*(e + A(0, -.02, -.29) * U)).paint(BR).tint(BR2, lambda v, n: smoothstep(-n[:, 2], 0, .8)).use('metal'), 'head')
    m.add(ball(.035 * U, 12, 8).move(*(e + A(0, -.02, -.30) * U)).paint(EYE).use('glow:' + EYE), 'head')

# ================================================================ the face: a fine veil with darkness and two lights behind it
g = ball((.40 * U, .42 * U, .52 * U), 30, 18).move(*HC)
m.add(g.paint('#081512').use('cloth').surface('smooth', 0, 0), 'head')
VA = 1.42                                                                # how far round the head it reaches
ZB = -1.62                                                               # its lowest point, in heads from the middle of the head


def face_veil(u, q):
    """From the band of the crest over the face, then straight down to the breast in a soft point."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    az = u * VA
    low = ZB + .70 * np.abs(u) ** 1.3
    z = .50 + (low - .50) * q ** .92                                        # heads
    el = np.arcsin(np.clip(z / .56, -.55, .97))
    k = smoothstep(z, .60, .20)
    base = m.skull(az * .985, el, (.045 + .030 * k) * U) - HC
    # keep only half of the nose and brow, the cloth bridges the rest
    r = hyp(base[..., 0], base[..., 1])
    ex, ey = sin(az), -cos(az)
    rr = .455 * U * np.sqrt(np.maximum(1 - (np.clip(z, -.1, .6) / .70) ** 2, 0)) * (1 + .03 * cos(az))
    r = .40 * r + .60 * rr
    down = np.clip((-.22 - z) / .95, 0, 1.15) ** 1.15 * smoothstep(z, -.15, -.45)
    blend = smoothstep(z, -.05, -.45)
    r = r * (1 - blend) + (.45 + .50 * down) * U * blend
    fold = .040 * U * cos(az * 8.8) * smoothstep(z, -.35, -1.1)
    r = r + fold
    return HC + np.stack([ex * r * .97, ey * r * (1 - .13 * down) - .03 * U * down, z * U], -1)


SGN[face_veil] = -1
g = cloth(face_veil, 66, 34, .014 * U)
x, z = (g.v[:, 0] - HC[0]) / U, (g.v[:, 2] - HC[2]) / U
pl = .5 + .5 * cos(g.u * VA * 8.8)
g.col[:, :3] = ramp([(0, '#1a463d'), (.5, '#37796a'), (1, '#7cc4ae')], np.clip(.15 + .45 * g.q + .38 * pl * smoothstep(z, -.3, -1.1), 0, 1))
shade = np.exp(-(np.abs(x / .37) ** 3.0 + np.abs((z + .10) / np.where(z < -.10, .74, .44)) ** 2.6))
g.tint('#0a1f1b', np.clip(shade * 1.30, 0, .97))                             # the dark behind the thin cloth
for q in (1, -1):                                                        # the lights shine through it
    g.tint('#2f9c7c', .85 * np.exp(-((x - q * .175) / .115) ** 2 - ((z + .045 - .18 * (x * q - .175)) / .060) ** 2) * g.out)
g.tint(J0, (~g.out) * .9)
fw = lambda u, q: {'head': 1 - .75 * smoothstep(np.asarray(q, float), .60, .97), 'chest': .75 * smoothstep(np.asarray(q, float), .60, .97)}
put(g, fw(g.u, g.q))
m.add(lathe([(.485, .36), (.475, .44), (.40, .56), (.24, .645), (0, .67)], 40, 2, 180).scale(.97 * U, 1.0 * U, U).move(*HC).paint(J1).use('bone'), 'head')
cz = lambda a: np.stack([.490 * sin(a), -.500 * cos(a), .39 + .05 * cos(a)], -1) * U + HC           # a circlet holds it at the brow
a_ = np.linspace(-pi, pi, 56, endpoint=False)
rows = [cz(a_) + np.stack([sin(a_) * o, -cos(a_) * o, 0 * a_ + h], -1) * U for o, h in ((-.03, -.045), (.012, -.050), (.022, 0), (.012, .050), (-.03, .045))]
m.add(rings(rows).paint(BR).tint(BR3, lambda v, n: smoothstep(n[:, 2], 0, 1) * .6).use('metal'), 'head')
gem(cz(0.) + A(0, -.030, 0) * U, FRONT + UP * .1, .072, 1.35)
us = np.linspace(-1, 1, 72)
hem(face_veil, us, np.ones(72), .016 * U, BR, fw)
hem(face_veil, us * .985, np.full(72, .945), .007 * U, BR, fw, .010 * U)
for s_ in (-1, 1):
    hem(face_veil, np.full(26, s_ * 1.0), np.linspace(0, 1, 26), .012 * U, BR, fw)
EZ, EX = -.045, .175
for q, n in ((1, '.L'), (-1, '.R')):                                       # two narrow lights
    def srf(a, b, q=q):
        zz = np.asarray(b, float) / U
        uu = np.arcsin(np.clip(np.asarray(a, float) / U / .47, -.95, .95)) / VA
        return face_veil(uu, ((.50 - zz) / (.50 - (ZB + .70 * np.abs(uu) ** 1.3))) ** (1 / .92))
    c = srf(q * EX * U, EZ * U)
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    ex, ez = cos(t) * .098, np.where(sin(t) > 0, .72, 1.0) * sin(t) * .036 * (1 - .50 * cos(t))
    for k, cc, l in ((1.0, '#3fc79c', .010), (.78, EYE, .018), (.42, PALE, .026)):
        o = np.stack([q * (EX + ex * k), EZ + ez * k + .20 * ex * k], 1) * U
        m.add(onto(flat(o, .006 * U, .004 * U), srf, l * U).paint(cc).use('glow:' + (EYE if k > .5 else '#ffffff')), 'eye' + n)

# ================================================================ the great veil: from the rim of the crest down her back
yb = m.torso(pi, 126)[1]
ZS = m.M(A(0, 0, 1.36))[2]                                               # the height of the shoulders
VF = 6


def back_veil(u, q):
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    th = pi / 2 + u * (pi / 2 + .10)
    P0 = crest(th, 1.0)
    au = np.abs(u)
    x1 = u * (1.06 + .10 * q) * U
    z1 = ZS - (3.35 - 2.75 * au ** 1.9) * U                                    # long in the middle, short over the arms
    y1 = yb + (1.42 - 1.30 * au ** 2.0) * U
    P3 = np.stack([x1, y1, z1 + 0 * u], -1)
    P1 = P0 + np.stack([.10 * u, .30 + .25 * (1 - au), .10 * (1 - au)], -1) * U
    P2 = np.stack([u * .84 * U, yb + (.40 - .43 * au ** 2) * U, ZS + (.05 + .20 * au) * U + 0 * u], -1)
    s = q[..., None]
    P = P0 * (1 - s) ** 3 + 3 * P1 * s * (1 - s) ** 2 + 3 * P2 * s * s * (1 - s) + P3 * s ** 3
    f = .062 * U * cos(u * VF * pi) * smoothstep(q, .10, 1.0) * (1 - .4 * au)
    R = np.stack([.75 * u, 1 - .5 * au, 0 * u], -1)
    return P + R * f[..., None] + np.stack([0 * u, 0 * u, .05 * U * cos(u * VF * pi) * smoothstep(q, .8, 1)], -1)


vb = [back_veil(0., v) for v in (.42, .72, 1.0)]
m.bone('veil1', vb[0], vb[1], 'chest'); m.bone('veil2', vb[1], vb[2], 'veil1')
m.soft.append(dict(bones=['veil1', 'veil2'], w=.42, gain=.7, amp=1.4, most=30))


def bw(u, q):
    q = np.asarray(q, float)
    a, b, c = smoothstep(q, .22, .52), smoothstep(q, .50, .75), smoothstep(q, .72, 1.0)
    return {'head': 1 - a, 'chest': a * (1 - b), 'veil1': a * b * (1 - c), 'veil2': a * b * c}


SGN[back_veil] = 1
g = cloth(back_veil, 74, 26, .022 * U)
pl = .5 + .5 * cos(g.u * VF * pi)
g.col[:, :3] = ramp([(0, J2), (.5, J3), (1, J4)], np.clip(.18 + .55 * pl * smoothstep(g.q, .05, .5) + .28 * g.q, 0, 1))
g.tint(J1, (~g.out) * .95)
put(g, bw(g.u, g.q))
bv = back_veil
us = np.linspace(-1, 1, 66)
hem(bv, us, np.ones(66), .018 * U, BR, bw)
hem(bv, us * .985, np.full(66, .955), .008 * U, BR, bw, .016 * U)
for s_ in (-1, 1):
    hem(bv, np.full(30, s_ * 1.0), np.linspace(0, 1, 30), .014 * U, BR, bw)


def sign(R, n=40):
    """The sign of the house: a bell in outline, (across, down) about its middle."""
    k = np.array([(0, -1.0), (.24, -.95), (.44, -.70), (.50, -.25), (.58, .20), (.80, .52), (1.0, .66), (.92, .76), (.45, .78), (0, .78)])
    k = np.vstack([k, k[::-1][1:] * [-1, 1]])
    return spline(k, 4) * R


sg = sign(1.0)
hem(bv, sg[:-1, 0] * .30, .56 + sg[:-1, 1] * .095, .015 * U, BR, bw, .030 * U, True)
a_ = np.linspace(0, 2 * pi, 40, endpoint=False)
hem(bv, .47 * cos(a_), .56 + .150 * sin(a_), .011 * U, BR, bw, .030 * U, True)
p, n = on_cloth(bv, np.array([0.]), np.array([.655]), .030 * U)
gem(p[0], n[0], .050, 1.0, 0, 'veil1')

# ================================================================ mantle: two tiers over the shoulders
for i, (z1, r0, r1, c0, c1) in enumerate(((121.5, .40, 1.05, J1, J3), (129.0, .34, .87, J1, J2))):
    def mantle(u, q, z1=z1, r0=r0, r1=r1, i=i):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        a = u * pi
        r = r0 + (r1 - r0) * sin(q * pi / 2) ** 1.05 + .10 * (q > 1)
        k = 1 + .030 * cos(a * 12) * smoothstep(q, .3, 1)
        zt = 141.0 - 1.2 * i * 0
        z = zt + (z1 - zt) * (1 - cos(q * pi / 2)) ** .82 - (2.6 * np.abs(sin(a)) ** 3 + 5.0 * np.maximum(cos(a), 0) ** 6) * smoothstep(q, .3, 1) + .7 * cos(a * 12) * smoothstep(q, .7, 1)
        zz = m.M(np.stack([0 * a, 0 * a, z / 100], -1))[..., 2]
        return np.stack([-r * 1.13 * k * sin(a) * U, m.P['neck'][1] - .01 * U - r * .80 * k * cos(a) * U, zz], -1)
    g = cloth(mantle, 72, 9, .022 * U, True)
    pl = .5 + .5 * cos(g.u * pi * 12)
    g.col[:, :3] = ramp([(0, c0), (1, c1)], np.clip(.15 + .5 * g.q + .35 * pl * g.q, 0, 1))
    g.tint(J0, (~g.out) * .9)

    def mw(u, q):
        s_ = -np.sin(np.asarray(u, float) * pi)
        w = smoothstep(np.abs(s_), .55, 1.0) * smoothstep(np.asarray(q, float), .35, 1) * .50
        return {'chest': 1 - w, 'upper.L': w * (s_ > 0), 'upper.R': w * (s_ <= 0)}
    put(g, mw(g.u, g.q))
    us = np.linspace(-1, 1, 73)[:-1]
    hem(mantle, us, np.ones(72), .016 * U, BR, mw, closed=True)

# ================================================================ sleeves: long bells of cloth, their tails hang below the forearms
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    E, Wr = m.P['elbow'] * [q_, 1, 1], m.P['wrist'] * [q_, 1, 1]
    d = unit(Wr - E)
    dn = -m.grip[q_][1]; dn = unit(dn - d * (dn @ d))                        # the side of the little finger looks down in every pose
    sd = np.cross(d, dn) * q_
    L_ = np.linalg.norm(Wr - E)

    def sleeve(u, q, E=E, d=d, dn=dn, sd=sd, L_=L_, q_=q_):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        a = u * pi * q_
        low = (.5 + .5 * cos(a)) ** 1.6
        r = (.175 + .165 * q ** 1.6) * U * (1 + .04 * cos(a * 7) * q)
        t = -1.0 + (1.80 + .10 * low) * q
        o = E + np.multiply.outer(t * L_, d)
        return o + np.multiply.outer(cos(a), dn) * (r * (1 + .1 * q) + low * .62 * U * q ** 2.2)[..., None] + np.multiply.outer(sin(a), sd) * (r * (1 - .25 * low * q ** 2))[..., None]
    g = cloth(sleeve, 42, 13, .020 * U, True)
    pl = .5 + .5 * cos(g.u * pi * 7)
    g.col[:, :3] = ramp([(0, J1), (.5, '#559f8c'), (1, '#a5dccb')], np.clip(.1 + g.q * .65 + .25 * pl * g.q, 0, 1))
    g.tint(J4, (~g.out) * .75)
    sw = lambda u, q, n_=n_: (lambda w: {'upper' + n_: 1 - w, 'fore' + n_: w})(smoothstep(np.asarray(q, float), .22, .60))
    put(g, sw(g.u, g.q))
    us = np.linspace(-1, 1, 43)[:-1]
    hem(sleeve, us, np.ones(42), .016 * U, BR, sw, closed=True)
    hem(sleeve, us, np.full(42, .90), .007 * U, BR, sw, .012 * U, closed=True)

# ================================================================ the robe: a pale pleated skirt to the ground, a dark one over it, a stole
m.skirt(99, 4.62, 1.02, pleats=14, deep=.050, off=.045, col=('#57a18d', '#d5f3e8'), inside=J1, trim=BR, seg=84)
m.skirt(101, 4.30, 1.22, gap=1.25, pleats=8, deep=.060, off=.10, col=('#2c6b5d', '#5fae98'), inside=J2, trim=BR, seg=64, hem=lambda a: .80 + .26 * float(smoothstep(abs(a), .7, 2.4)))
n0 = len(m.parts)
m.panel(0, 100, 3.1, .56, (J0, J2), trim=BR, inside=J0, off=.16, tip=.55, flare=1.0)
host = m.parts[n0]
po = m.torso(np.zeros(1), 100, np.array([.16 * U]))[0]
sg_ = sign(1.0)[:-1]
for rr in (.013,):                                                       # the sign again, lying on the stole
    d_ = 2.18 + sg_[:, 1] * .20
    x_ = sg_[:, 0] * .155
    P = np.stack([x_ * U, po[1] - 1.0 * U * (1 - (1 - d_ / 3.1) ** 1.7) - .022 * U + .10 * U * .27 * ((x_ / .27) ** 2 - .5), po[2] - d_ * U], 1)
    g = cord(P, FRONT + UP * .4, rr * U, .8, True, None, BR)
    kd = KDTree(len(host.v))
    for i, v in enumerate(host.v):
        kd.insert(v, i)
    kd.balance()
    at_ = [kd.find(v)[1] for v in g.v]
    put(g, {k: np.broadcast_to(v, len(host.v))[at_] for k, v in host.w[1].items()})
m.belt(101.5, .13, .10, J0, trim=BR, thick=.034, mat='bone')
gem(m.torso(np.zeros(1), 101.5, np.array([.155 * U]))[0], FRONT, .085, 1.2, 10, 'hips')

# ================================================================ the grave bell and its chain. At rest both hang far to her right.
RX = A(-1.6, 0, 0)
NL, PITCH = 26, .066
CH = []
for i in range(NL):
    h = RX + UP * (2.3 - PITCH * i)
    b = m.bone(f'link{i}', h, h - UP * PITCH, 'root')
    CH.append(b)
    g = tube(np.array([[.0165 * sin(a), 0, -.027 * cos(a) - .010 * np.sign(cos(a)) * abs(cos(a)) ** .5] for a in np.linspace(0, 2 * pi, 13)[:-1]]), .0074, 5, 1, 'none', up=(0, 1, 0), sharp=180)
    k = 5
    g.f += [(11 * k + j, 11 * k + (j + 1) % k, (j + 1) % k, j) for j in range(k)]
    if i % 2:
        g.rot(z=90)
    m.add(g.move(*(h - UP * PITCH / 2)).paint(BR if i % 2 else BR3).use('metal'), b)
LT = NL * PITCH
BT = RX + UP * (2.3 - LT)                                                 # the ring on top of the bell
m.bone('bell', BT, BT - UP * .5, 'root')
BH, BR_ = .43, .245                                                       # height and radius of the mouth
prof = np.array([(0, .000), (.055, -.004), (.100, -.022), (.128, -.060), (.138, -.115), (.146, -.200), (.163, -.285), (.196, -.350), (.236, -.398), (.249, -.418), (.243, -.430)])
inner = np.array([(.222, -.424), (.196, -.385), (.165, -.330), (.142, -.260), (.128, -.180), (.110, -.080), (0, -.050)])
TOP = BT - UP * .075


def bell_r(z):
    p = spline(prof, 6)
    return np.interp(-z, -p[:, 1], p[:, 0])


g = lathe(np.vstack([spline(prof, 4), spline(inner, 2)]), 44, 1, 180)
zz = g.v[:, 2].copy()
rr = hyp(g.v[:, 0], g.v[:, 1])
inn = np.arange(len(g.v)) >= 44 * (len(spline(prof, 4)) - 1) + 1
g.col[:, :3] = ramp([(0, BR2), (.5, BR), (1, BR3)], smoothstep(zz, -.43, .02) * .55 + .22 * (rr > .2))
g.tint('#1a4a3f', inn * 1.0)
g.tint(EYE, inn * .55 * smoothstep(zz, -.40, -.12))
m.add(g.move(*TOP).use('metal'), 'bell')


def on_bell(a, z, lift=0.0):
    a, z = np.broadcast_arrays(np.asarray(a, float), np.asarray(z, float))
    r = bell_r(z) + lift
    return TOP + np.stack([r * sin(a), -r * cos(a), z], -1)


rad = lambda a: np.stack([sin(a), -cos(a), 0 * a], -1)
a_ = np.linspace(0, 2 * pi, 44, endpoint=False)
for z_, r_, c_ in ((-.052, .009, BR3), (-.300, .010, BR3), (-.322, .006, BR3), (-.405, .013, BR3), (-.118, .006, BR3)):
    m.add(cord(on_bell(a_, z_, .001), rad(a_), r_, 1, True, None, c_), 'bell')
N_A = 6
for i in range(N_A):                                                     # an arcade round the waist: arches of jade enamel, a flame of light in each
    a0 = 2 * pi * i / N_A
    ow, oh = .39, .125
    k = np.linspace(0, pi, 12)
    ax_ = np.concatenate([[ow], ow * cos(k), [-ow]]); az_ = np.concatenate([[-.285], -.205 + .062 * sin(k), [-.285]])
    c0 = np.array([0, -.225])
    v, c = [], []
    for s_ in (1, .75, .4, 0):
        v.append(on_bell(a0 + ax_ * s_, c0[1] + (az_ - c0[1]) * s_, .0035 + .003 * (1 - s_)))
        c.append(np.tile(np.append(mix(J1, J0, s_), 1), (len(ax_), 1)))
    n_ = len(ax_)
    F = [(r * n_ + j, r * n_ + (j + 1) % n_, (r + 1) * n_ + (j + 1) % n_, (r + 1) * n_ + j) for r in range(3) for j in range(n_)]
    m.add(Geo(np.vstack(v), [f[::-1] for f in F], np.vstack(c), 'bone', 180), 'bell')
    P = on_bell(a0 + ax_, az_, .005)
    m.add(cord(P, rad(a0 + ax_), .0062, 1, True, None, BR3), 'bell')
    fz = np.linspace(-.268, -.165, 9); kk = np.linspace(0, 1, 9)
    P = on_bell(a0 + .05 * sin(kk * 5), fz, .010)
    fl = sweep(P, rad(np.array(a0)), np.maximum(.024 * sin(pi * kk ** .62) ** .8, .001), np.maximum(.008 * sin(pi * kk ** .62), .001), 0, 10)
    fl.col[:, :3] = ramp([(0, PALE), (.5, EYE), (1, '#2fd79a')], fl.t)
    m.add(fl.use('glow:' + EYE), 'bell')
    e = on_bell(a0 + pi / N_A, -.365, .004)
    m.add(ball(.013, 12, 8).move(*e).paint(BR3).use('metal'), 'bell')
# the yoke on its crown, and the clapper: a drop of light
m.add(lathe([(0, .028), (.030, .026), (.048, .012), (.052, -.006), (.0, -.012)], 28, 2, 180).move(*TOP).paint(BR).use('metal'), 'bell')
m.add(ring(.034, .012, 26, 10).rot(90).move(*(TOP + UP * .050)).paint(BR3).use('metal'), 'bell')
m.add(rod(np.array([TOP - UP * .05, TOP - UP * .36]), .011, 10, 1).paint(BR2).use('metal'), 'bell')
g = ball((.052, .052, .062), 20, 14).move(*(TOP - UP * .415))
m.add(g.paint(EYE).tint(PALE, lambda v, n: smoothstep(-n[:, 2], 0, 1)).use('glow:' + EYE), 'bell')


# ---- the chain as one line: from the left hand through the right hand to the bell
def sagged(p, q, L, n=22, side=(0, 0, -1)):
    """A hanging line of length L between two points."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    s = np.linspace(0, 1, n)
    base = p + np.outer(s, q - p)
    w = np.outer(4 * s * (1 - s), side)
    ln = lambda h: np.linalg.norm(np.diff(base + w * h, axis=0), axis=1).sum()
    if ln(0) >= L:
        return base
    a, b = 0, L
    for _ in range(26):
        c = (a + b) / 2
        a, b = (c, b) if ln(c) < L else (a, c)
    return base + w * a


def chain_pose(LH, RH, B, share, side=(0, 0, -1)):
    """-> joints of the links (NL + 1 points). share = metres of chain between the hands; B = where the bell should be."""
    LH, RH, B = (np.asarray(x, float) for x in (LH, RH, B))
    share = max(share, np.linalg.norm(LH - RH) * 1.002)
    rest = LT - share
    v = B - RH
    if np.linalg.norm(v) > rest:
        B = RH + unit(v) * rest
    P = np.vstack([sagged(LH, RH, share), sagged(RH, B, rest, side=side)[1:]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    u = np.linspace(0, d[-1], NL + 1)
    return np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1)


DOWN = Vector((0, 0, -1))
fresh = lambda t: DOWN.rotation_difference(Vector(t)) if t[2] < .999 else Quaternion((1, 0, 0), pi)


def hands_of(D):
    """Where the chain lies in the two fists. D(bone) = true transform."""
    return [np.array(D('hand' + n) @ Vector(m.grip[q][0])) for q, n in ((1, '.L'), (-1, '.R'))]


def lay(P, W0=None):
    """Bone places and turns for the joints P; W0 = the turns a frame earlier, so that no link ever spins."""
    out = []
    for i in range(NL + 1):
        t = unit(P[i + 1] - P[i]) if i < NL else unit(P[-1] - P[-3])
        if W0 is None:
            W = fresh(t)
        else:
            W = (W0[i] @ DOWN).rotation_difference(Vector(t)) @ W0[i]
        out.append((P[i], W))
    return out


def with_chain(p, B, share):
    """Adds the resting chain to a pose (used for the stance)."""
    LH, RH = hands_of(lambda b: m._D(p, b))
    for (x, W), b in zip(lay(chain_pose(LH, RH, B, share)), CH + ['bell']):
        p[b] = dict(rot=deg(W), loc=tuple(np.asarray(x) - m.bones[b][0]))
    return p


def swing(way, share, bell=None, ease=10, L=None, aim=None, side=(0, 0, -1), up=None):
    """live() for m.play. way(f) = (azimuth, elevation) in degrees of the taut chain from the right hand to the bell: 0, 0 = behind her, -90 = her right,
    elevation -90 = hanging. aim(f) = a point for the bell instead. share(f) = metres between the hands. bell(f) = its size; up(f) 0..1 sets it upright."""
    st = {}

    def live(a, f):
        LH, RH = hands_of(a.d)
        k = share(f)
        if aim:
            B = aim(f)
        else:
            az_, el_ = np.radians(way(f))
            B = RH + 9 * A(sin(az_) * cos(el_), cos(az_) * cos(el_), sin(el_))
        P = chain_pose(LH, RH, B, k, side)
        q = lay(P, st.get('W') if f else None)
        st['W'] = [w for _, w in q]
        for i, ((x, W), b) in enumerate(zip(q, CH + ['bell'])):
            if L and f > L - ease:                                        # settle into the turns of the stance
                W = W.slerp(fresh(unit(P[min(i + 1, NL)] - P[min(i, NL - 1)])), (f - L + ease) / ease)
            if b == 'bell' and up:
                W = W.slerp(Quaternion(), up(f))
            a.put(b, x, W, bell(f) if b == 'bell' and bell else None)
    return live


def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    if y.ndim == 1:
        return lambda f: float(pchip(x, y, float(f)))
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


# ================================================================ posture
def arms(p, r, ra, rp, l, la, lp, re=(-.9, .5, -.6), le=(.9, .5, -.6)):
    """Right fist at r with its thumb along ra and the palm to rp; the left the same."""
    m.hold(p, -1, r, ra, rp, re)
    m.hold(p, 1, l, la, lp, le)
    return p


SH0 = LT - .50
READY = arms(m.stand(1, 6, .8, -6), A(-.50, -.46, 1.42), (.45, -.15, .85), (.5, .8, -.2), A(.13, -.42, 1.36), (-.55, -.1, .80), (-.3, .9, 0))
READY['head'] = (-7, -3, -8)
HANG = hands_of(lambda b: m._D(READY, b))[1] + A(0, 0, -.50)
m.stance(with_chain(READY, HANG, SH0))


# ================================================================ effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def toll(R, w, marks=16, c0='#ffffff', c1='#35d9a0', al=.95):
    """One ring of sound about Z: a bright edge that fades inwards, a fine line inside, and a row of drops between them."""
    g = disc_ring(R, w, 64, c0, c1, al, 0) + disc_ring(R - w * 1.10, w * .16, 64, '#d8fff0', c1, al * .9, .2)
    for i in range(marks):
        a = 2 * pi * i / marks
        d, t = A(cos(a), sin(a), 0), A(-sin(a), cos(a), 0)
        c = d * (R - w * .55)
        v = [c + d * w * .42, c + t * w * .13, c - d * w * .42, c - t * w * .13]
        g = g + Geo(np.array(v), [(0, 1, 2, 3)], np.array([[*rgb('#f4fffb'), al]] * 4), mat='fx', sharp=180)
    return g


def trail(R, w, a0, a1, cols=('#ffffff', '#9dffdc', '#25b989'), al=.95, n=52):
    """The path of the bell in the XY plane: 0 = +Y, growing to a full round head at a1."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n)
    wd = w * (.04 + .96 * k ** 1.2) * np.sqrt(np.maximum(1 - np.maximum((k - .93) / .07, 0) ** 2, .02))
    v, c, f = [], [], []
    for u, cc, x in ((-1, cols[2], 0), (-.55, cols[2], .55), (0, cols[1], .85), (.55, cols[0], 1), (.85, cols[1], .95), (1, cols[2], .5)):
        rr = R + wd * u * .5
        v.append(np.stack([-rr * sin(a), rr * cos(a), 0 * a], 1))
        c.append(np.column_stack([np.tile(rgb(cc), (n, 1)), al * x * np.minimum(1, k * 2.2)]))
    for j in range(5):
        for i in range(n - 1):
            f.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


SPIN = A(-.06, -.30, 2.13)                                                # the hand, about which the bell circles
fxb('fx_spin', SPIN)
m.add(trail(1.42, .52, -210, -6).move(*SPIN), 'fx_spin')
fxb('fx_spin2', SPIN)
m.add(trail(1.12, .13, -170, -14, al=.8).move(*SPIN), 'fx_spin2')
OVER = A(-.03, -1.34, 1.50)
fxb('fx_over', OVER)
g = trail(1.62, .56, 30, 184); g.v = np.stack([0 * g.v[:, 0], g.v[:, 1], -g.v[:, 0]], 1)
m.add(g.move(*OVER), 'fx_over')
END = A(-.02, -3.25, 1.30)
fxb('fx_star', END)
m.add(star(1.35, 6, .10, '#ffffff', '#7dffcf').aim(END, (0, 1, .55), UP), 'fx_star')
WAVE = [fxb(f'fx_wave{i}', END, (0, -1, 0)) for i in range(3)]
for i, n in enumerate(WAVE):
    m.add(toll(1.0, .20 - .03 * i, 16).aim(END, (0, -1, 0), UP), n)
GND = [fxb(f'fx_ground{i}', A(0, 0, .03)) for i in range(2)]
for i, n in enumerate(GND):
    m.add(toll(1.0, .17, 20).move(0, 0, .03 + .012 * i), n)
GC = A(0, -.92, 1.22)                                                     # the bell that guards her
WARD = [fxb(f'fx_ward{i}', GC, (0, -1, 0)) for i in range(3)]
for i, n in enumerate(WARD):
    m.add(toll((.62, .88, 1.12)[i], (.10, .13, .16)[i], (10, 16, 24)[i], al=(.8, .9, .95)[i]).aim(GC + A(0, .10 * (1 - i), 0), FRONT, UP), n)
v, c = [], []                                                             # the quiet pane between the rings
a_ = np.linspace(0, 2 * pi, 49)[:-1]
for q, cc, al in ((0, '#1d9c76', .06), (.55, '#1d9c76', .16), (.9, '#35d9a0', .34), (1, '#8dffd6', .5)):
    v.append(GC + np.stack([1.04 * q * cos(a_), 0 * a_ - .10 * (1 - q * q), 1.04 * q * sin(a_)], 1)); c.append(np.tile([*rgb(cc), al], (48, 1)))
fxb('fx_pane', GC)
m.add(Geo(np.vstack(v), [(r * 48 + i, r * 48 + (i + 1) % 48, (r + 1) * 48 + (i + 1) % 48, (r + 1) * 48 + i) for r in range(3) for i in range(48)], np.vstack(c), mat='fx', sharp=180), 'fx_pane')
MOTE = []
for i in range(8):                                                       # drops of pale light, like candle flames
    n = fxb(f'fx_mote{i}', A(0, 0, .4))
    k = np.linspace(0, 1, 9)
    g = sweep(np.stack([.02 * sin(k * 5), 0 * k, .28 + .26 * k], 1), FRONT, np.maximum(.045 * sin(pi * k ** .6) ** .8, .002), np.maximum(.045 * sin(pi * k ** .6) ** .8, .002), 0, 8)
    g.col[:, :3] = ramp([(0, PALE), (.5, EYE), (1, '#2fd79a')], g.t)
    m.add(g.use('glow:' + EYE), n)
    MOTE.append(n)

# ================================================================ moves
still = lambda f: SH0
BREATH = arms(m.stand(1, 8, .8, 2), A(-.505, -.47, 1.45), (.45, -.15, .85), (.5, .8, -.2), A(.13, -.425, 1.385), (-.55, -.1, .80), (-.3, .9, 0))
BREATH['hips']['loc'] = (.11 * U, 0, -.016 * U); BREATH['chest'] = (-1, 5, 6); BREATH['head'] = (-9, -1, 2)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 78, shut=.12),
       swing(lambda f: (-60, -90 + 5.5 * math.sin(2 * pi * f / 90)), still), loop=True, step=3)

ATT, HIT = 70, 34
GATHER = arms(m.fight(1, .22, .72, 30, 4, (0, .1)), A(-.52, .02, 1.66), (.4, -.2, .9), (.6, .7, 0), A(.12, -.44, 1.36), (-.5, -.2, .8), (-.3, .9, 0))
WHIRL = arms(m.fight(1, .18, .75, 18, -2, (0, -.55)), A(-.12, -.22, 2.06), (.1, -.1, 1), (.7, .7, 0), A(.10, -.52, 1.52), (-.3, -.2, .9), (-.3, .9, 0))
WHIRL2 = arms(m.fight(1, .30, .85, 26, -4, (0, -1.2)), A(-.10, -.32, 2.06), (.1, -.1, 1), (.7, .7, 0), A(.10, -.66, 1.56), (-.3, -.2, .9), (-.3, .9, 0))
FLING = arms(m.fight(-1, .52, 1.05, 34, 14, (0, -2.7)), A(-.06, -1.36, 1.52), (.05, .97, .1), (.5, .1, -.8), A(.03, -1.12, 1.46), (.05, .97, .1), (-.5, .1, .8), (-.8, .2, -.7), (.9, .2, -.7))
KEEP = arms(m.fight(-1, .58, 1.05, 38, 16, (0, -2.8)), A(-.06, -1.38, 1.44), (.05, .97, .1), (.5, .1, -.8), A(.03, -1.12, 1.39), (.05, .97, .1), (-.5, .1, .8), (-.8, .2, -.7), (.9, .2, -.7))
BACK = arms(m.fight(1, .14, .60, 16, 2, (0, -.8)), A(-.50, -.72, 1.42), (.45, -.15, .85), (.5, .8, -.2), A(.13, -.62, 1.36), (-.55, -.1, .80), (-.3, .9, 0))
AZ = track({0: -70, 7: -90, 26: -720, ATT: -720})
EL = track({0: -90, 7: -42, 13: 2, 27: 6, HIT: 186, HIT + 3: 192, HIT + 9: 189, HIT + 20: 286, HIT + 28: 264, ATT: 270})
K = m.blink({}, 58, shut=.12)
sp = lambda f: tuple(m._D({}, 'root') @ Vector((0, 0, 0)))
for n, big in (('fx_spin', 1.0), ('fx_spin2', 1.0)):
    show(K, n, *[(f, big * min(1, (f - 9) / 4) if f < 26 else big * .7, (0, -.26 * (f - 10) / 16, 0), (8, 0, -float(AZ(f)))) for f in range(10, 28)])
show(K, 'fx_over', *[(f, (1, k, k), (0, .16 * max(HIT - f, 0), .09 * max(HIT - f, 0)), (float(EL(f)) - 188 if f <= HIT else (f - HIT) * 1.5, 0, 0)) for f, k in ((28, .9), (29, .95), (30, 1), (31, 1), (32, 1), (33, 1), (HIT, 1), (HIT + 4, 1.0), (HIT + 8, .92), (HIT + 10, .02))])
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
for i, n in enumerate(WAVE):
    t0 = HIT + 3 * i
    show(K, n, (t0, .12, (0, 0, 0)), (t0 + 5, 1.15 - .10 * i, (0, -.50, 0)), (t0 + 10, 1.55 - .10 * i, (0, -1.0, 0)), (t0 + 14, (.02, 1, .02), (0, -1.2, 0)))
for i, n in enumerate(GND):
    t0 = HIT + 1 + 5 * i
    show(K, n, (t0, .2, (0, END[1], 0)), (t0 + 7, 1.5, (0, END[1], 0)), (t0 + 12, 2.0, (0, END[1], 0)), (t0 + 15, .02, (0, END[1], 0)))
m.play('attack', ATT, {7: GATHER, 14: WHIRL, 26: WHIRL2, HIT: FLING, HIT + 9: KEEP, 58: BACK}, K,
       swing(lambda f: (AZ(f), EL(f)), track({0: SH0, 7: .80, 14: .45, 26: .45, HIT: .22, HIT + 9: .24, ATT - 8: SH0, ATT: SH0}),
             track({0: 1, 12: 1, HIT: 1.35, HIT + 9: 1.35, HIT + 20: 1, ATT: 1}), 12, ATT), step=1, hit=HIT)

DEF, GA, GB = 66, 14, 47
RAISE = arms(m.stand(1, 0, 1.0, 0), A(-.03, -.74, 1.98), (.2, 0, 1), (.2, .95, 0), A(.40, -.40, 1.42), (-.6, -.1, .8), (-.5, .8, 0), (-.9, -.1, -.5))
BRACE = arms(m.stand(1, 0, 1.1, 0, at=(0, .25)), A(-.03, -.72, 1.94), (.2, 0, 1), (.2, .95, 0), A(.42, -.36, 1.40), (-.6, -.1, .8), (-.5, .8, 0), (-.9, -.1, -.5))
BRACE['chest'] = (6, 3, 2); BRACE['head'] = (9, -2, 0)
K = m.blink({}, 27, 57, shut=.35)
for i, n in enumerate(WARD):
    s_ = (1, -1, 1)[i]
    show(K, n, (GA - 4 + 2 * i, .15, (0, 0, 0), (0, 0, 0)), (GA + 3 + 2 * i, 1.06, (0, 0, 0), (0, 25 * s_, 0)), (27, .97, (0, 0, 0), (0, 60 * s_, 0)), (31 + i, 1.14, (0, -.10 * i, 0), (0, 80 * s_, 0)), (37 + i, 1.0, (0, 0, 0), (0, 100 * s_, 0)),
         (GB, 1.0, (0, 0, 0), (0, 130 * s_, 0)), (GB + 5 + i, .02, (0, 0, 0), (0, 150 * s_, 0)))
show(K, 'fx_pane', (GA - 2, .1), (GA + 5, 1.0), (28, .97), (32, 1.06), (GB, 1.0), (GB + 6, .02))
show(K, 'fx_ground0', (29, .3), (37, 1.35), (44, 1.75), (47, .02))
m.play('defend', DEF, {11: RAISE, 26: RAISE, 30: BRACE, 38: RAISE, GB: RAISE}, K,
       swing(lambda f: (0, float(D_EL(f))), track({0: SH0, 11: LT - .30, GB: LT - .30, 58: SH0, DEF: SH0}), track({0: 1, 11: 1.65, GB: 1.65, 58: 1, DEF: 1}), 10, DEF) if (D_EL := track({0: -90, 7: -108, 13: -86, 18: -91, 27: -90, 30: -108, 35: -84, 40: -96, 45: -89, GB: -90, DEF: -90})) else None, guard=(GA, GB))

# ---- summon: she stands bowed over the silent bell; the two lights open, she lifts it, and it tolls once
SUM = 62
BOW = arms(m.stand(1, 0, .7, 0), A(-.13, -.50, 1.18), (.5, -.3, .8), (.6, .7, 0), A(.09, -.50, 1.22), (-.5, -.3, .8), (-.5, .7, 0))
BOW['spine'] = (6, 2, 0); BOW['chest'] = (9, 2, 2); BOW['neck'] = (14, 0, 0); BOW['head'] = (20, 0, 0)
BOW = arms(BOW, A(-.13, -.52, 1.16), (.5, -.3, .8), (.6, .7, 0), A(.09, -.52, 1.20), (-.5, -.3, .8), (-.5, .7, 0))
WAKE = {**BOW, 'neck': (4, 0, 0), 'head': (0, 0, 0)}
LIFT = arms(m.stand(1, 4, .8, 0), A(-.46, -.50, 1.98), (.25, -.1, 1), (.5, .8, 0), A(.12, -.44, 1.44), (-.55, -.1, .80), (-.3, .9, 0), (-1, .1, -.4))
LIFT['head'] = (-13, -3, 8); LIFT['chest'] = (-6, 5, 3)
FLOOR_ = A(-.12, -.86, .50)
_h = hands_of(lambda b: m._D(LIFT, b))[1]
AIM = track({0: FLOOR_, 20: FLOOR_, 27: FLOOR_ + A(-.12, .10, .45), 33: _h + A(-.30, -.22, -.62), 37: _h + A(.26, .16, -.62), 42: _h + A(-.16, -.10, -.62), 48: HANG + A(.06, .04, .22), SUM - 6: HANG + A(-.02, 0, 0), SUM: HANG})
K = {}
for f_, v in ((0, .05), (9, .05), (16, 1.5), (24, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for i, n in enumerate(MOTE):
    a = 2 * pi * (i + .5) / 8
    q_ = lambda r, z: tuple(A(r * sin(a), -r * cos(a), z))
    show(K, n, (6 + i, .1, q_(1.0, -.25)), (13 + i, 1.0, q_(1.0, -.12)), (33, 1.1, q_(1.05, .10)), (38, 1.5, q_(1.2, .5)), (46, .02, q_(1.35, 1.0)))
show(K, 'fx_ground0', (3, .1), (13, .98, (0, 0, 0), (0, 0, 20)), (33, 1.0, (0, 0, 0), (0, 0, 60)), (40, 1.4, (0, 0, 0), (0, 0, 70)), (45, .02))
show(K, 'fx_ground1', (35, .2), (43, 1.5), (50, 1.9), (53, .02))
_b = _h + A(0, -.1, -.85)
for i, n in enumerate(WAVE[:2]):
    show(K, n, (34 + 3 * i, .15, tuple(_b - END)), (41 + 3 * i, .85, tuple(_b - END)), (47 + 3 * i, 1.10, tuple(_b - END)), (50 + 3 * i, (.02, 1, .02), tuple(_b - END)))
m.play('summon', SUM, {0: BOW, 8: BOW, 17: WAKE, 22: WAKE, 33: LIFT, 41: LIFT, SUM: READY}, K,
       swing(None, track({0: .42, 18: .42, 33: LT - .64, 42: LT - .64, SUM - 8: SH0, SUM: SH0}), None, 10, SUM, AIM, (-.75, -.55, -.30), track({0: 1, 31: 1, 38: 0, SUM: 0})))


def card():
    """The bell comes round towards the one who looks at the card; the great veil flies behind her."""
    p = arms(m.fight(1, .20, .75, 26, 0), A(-.60, -.40, 1.80), (.3, -.1, .9), (.6, .7, 0), A(.16, -.46, 1.44), (-.5, -.2, .8), (-.3, .9, 0), (-1, .2, -.3))
    p['head'] = (3, 5, 4)
    K = {4: {'veil1': (16, -8, 0), 'veil2': (22, -14, 0)}}
    for f in (0, 4, 8):
        K.setdefault(f, {})
        K[f]['fx_ground0'] = dict(scale=.98, loc=(0, 0, 0))
        for i, (x, y, z, k) in enumerate(((-.80, .45, .55, .9), (.74, .15, .30, 1.1), (.66, .60, .95, .9), (.80, -.45, .02, .9), (-.66, .75, 1.05, .8))):
            K[f][MOTE[i]] = dict(scale=k, loc=(x, y, z - .3))
    m.play('card', 8, {0: p, 4: p, 8: p}, K, swing(lambda f: (-168, -40), lambda f: LT - .52, lambda f: 1.18), soft=[])


m.card_pose = card

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if clip == 'card':
            card(); fr = ['4']
        v = (('body', 20, 5), ('body', 160, 10), ('head', 22, 3), ('body', 45, 58), ('body', -135, 58), ('body', 80, 8))
        m.preview(sys.argv[1], [('body', 16, -3)] if clip == 'card' else [((A(0, -.9, 1.2), 5.4), 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if len(fr) > 1 else 700)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=16, pitch=-3, zoom=1.34, shift=(-.03, .0)), soft=1, ao_tint='#23554a', ao=0 if '--draft' in sys.argv else .5)
