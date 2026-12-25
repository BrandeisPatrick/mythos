"""Monadron, the Unnumbered: a machine angel. Black lacquer shells with silver edges, a smooth black oval for a face with a ring of light that turns before
it, a small sun under glass in the chest, robes of light, and six wing blades that belong to nobody: they float behind the shoulders, stand in a star when
he strikes and close round him like a bud when he is struck.

Each blade is made upright (point up, leading edge +x) and is brought to its place on every frame: `HOME`, `STAR`, `BUD`, `SWORDS` are the formations, `fleet`
leads the six from one to the next, each a little after the other.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form
import forge as _kit

m = Human('omnistar', 'Monadron, the Unnumbered', H=3.75, build=dict(mix=.80, wide=.98, legs=1.12, jaw=1.0, heads=9.0, arm=1.0), deck='Tech', role='fusion', attribute='LIGHT',
          type='Machine Warrior', level=7, atk=3000, defense=2500, range='ranged', accent='#8fe6ff',
          lore='Two machines were ordered to destroy each other and refused. What stood there in the morning has never been given a number, '
               'for there will be no second.')
m.budget = 120000
_ring = ring
ring = lambda R, r, seg=32, sides=6: (lambda g: (setattr(g, 'sharp', 180), g)[1])(_ring(R, r, seg, sides))
U = m.U
B0, B1, B2 = '#14181f', '#28303c', '#566376'                             # black lacquer: shade, body, light
FRAME = '#39414e'                                                         # the dark steel under it
SIL, SIL2 = '#c3ced9', '#f0f5f9'
LI, LD_, HOT = '#8fe6ff', '#3fb2ea', '#ffffff'
GL, GD, GW = 'glow:' + LI, 'glow:' + LD_, 'glow:#ffffff'
SIDES = ((1, '.L'), (-1, '.R'))
V = lambda x, y, z: A(x, y, z) * U
black = lambda k: ramp([(0, B0), (.5, B1), (1, B2)], k)


def shade(g, z0, z1, ax=2):
    g.col[:, :3] = black(np.clip((g.v[:, ax] - z0) / (z1 - z0), 0, 1)); return g


def turned(pf, col, mat='bone', seg=32, res=2):
    """A round part turned about Z from [(radius, height)], in metres."""
    g = lathe(pf, seg, res, 180).use(mat)
    return g.paint(col) if isinstance(col, str) else g.grad(col[0], col[-1], 'z')


def lamp(p, n, r, bone, col=LI, mt=GL, trim=SIL):
    n = unit(n)
    if trim:
        m.add(ring(r * 1.16, r * .24, 20, 6).aim(p, n).paint(trim).use('metal'), bone)
    t = np.linspace(0, pi / 2, 5)
    return m.add(lathe([(0, -.1 * r)] + [(r * cos(x), r * .5 * sin(x)) for x in t[:-1]] + [(0, r * .5)], 16, 1, 180).aim(p, n).paint(col).use(mt), bone)


def hull(rows, bone, col=None, n=44, p=.86, sh=None):
    """A round body from rows (height, half width, front, back, y); closed at both ends."""
    a = np.linspace(0, 2 * pi, n, endpoint=False); s, c = sin(a), cos(a)
    f = lambda x: np.sign(x) * np.abs(x) ** p
    q = [np.stack([rx * f(s), y - np.where(c > 0, rf, rb) * f(c), np.full(n, z)], 1) for z, rx, rf, rb, y in rows]
    g = rings(q, True).use('bone')
    if col:
        g.paint(col)
    else:
        shade(g, *(sh or (rows[0][0], rows[-1][0])))
    return m.add(g, bone) if bone else g


def barrel(a, b, R, bone, col=None, n=30, sq=.84, trim=(0, -1), mat='bone', tr=.011, front=FRONT):
    """A round shell round a limb from a to b; R = [(t, radius)] in metres."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); f = unit(np.asarray(front, float) - d * (np.asarray(front, float) @ d)); s = np.cross(d, f); L = np.linalg.norm(b - a)
    t_, r_ = spline(np.array(R, float), 3).T; an = np.linspace(0, 2 * pi, n, endpoint=False); pw = lambda x: np.sign(x) * np.abs(x) ** sq
    rows = [a + d * t * L + (np.outer(pw(cos(an)), s) + np.outer(pw(sin(an)), f)) * r for t, r in zip(t_, r_)]
    g = rings([a + d * (t_[0] + .03) * L + (rows[0] - a - d * t_[0] * L) * .7] + rows + [a + d * (t_[-1] - .03) * L + (rows[-1] - a - d * t_[-1] * L) * .7]).use(mat)
    if col:
        g.paint(col)
    else:
        g.col[:, :3] = black(1 - np.repeat(np.concatenate([[0], np.linspace(0, 1, len(rows)), [1]]), n) * .85)
    m.add(g, bone)
    for i in trim:
        m.add(cord(rows[i], rows[i] - rows[i].mean(0), tr, 1, True, None, SIL, 4, 'metal'), bone)
    return lambda t, an_, o=0.0: (a + d * t * L + (s * sin(an_) + f * cos(an_)) * (np.interp(t, t_, r_) + o), s * sin(an_) + f * cos(an_))


m.hands(left=38, right=34)
m.shell(lambda c: lo(hi(c.arm + 1.5, c.leg + 5), 139 - c.z, c.headless, (.98 - c.sh) * 37), .006, FRAME, None, mat='skin', relax=1)          # the frame of arms and legs; the trunk is all shells
blk = lambda z0, z1: (lambda c: black(np.clip((c.z - z0) / (z1 - z0), 0, 1)))

# ---------------------------------------------------------------- head: a smooth black oval in a cowl with a silver edge
HR = A(.355, .430, .520) * U
HC = m.HC + V(0, -.02, .02)
egg = lambda az, el: HC + np.stack([sin(az) * cos(el) * HR[0], -cos(az) * cos(el) * HR[1] * (1 - .10 * np.clip(-sin(el), 0, 1)), sin(el) * HR[2]], -1) * np.stack([1 - .20 * np.clip(-sin(el), 0, 1)] * 3, -1)
F = Form(m, egg, 112, 64)
face = lambda c: (np.sqrt((np.abs(c.az) / 1.12) ** 2 + ((c.el - .02) / 1.10) ** 2) - 1) * 9      # below 0: the oval of the face
F.shell(lambda c: .9 - face(c), .012, lambda c: ramp([(0, '#07090d'), (1, '#1b212c')], np.clip((c.el + 1) / 2, 0, 1)), None, mat='metal', relax=4)
F.shell(lambda c: face(c), .060, lambda c: black(np.clip((c.el + .9) / 2.2, 0, 1)), SIL, mat='bone', trim_r=.020, relax=4)
F.shell(lambda c: face(c) - 3.2, .105, lambda c: black(np.clip((c.el + .7) / 2.0, 0, 1)), None, mat='bone', relax=6)
FC = HC + A(0, -HR[1], .02 * U)
for n in ('mouth', 'shout'):
    m.bone(n, FC, FC + UP * .08 * U, 'head')
for q, n in SIDES:
    m.bone('eye' + n, FC + V(q * .1, 0, 0), FC + V(q * .1, 0, .1), 'head')
FIN = bud(14, .85, .55, .30)
for x, y, L, W in ((0, .30, 1.10, .22), (.42, .33, 1.00, .20), (-.42, .33, 1.00, .20), (.86, .36, .86, .18), (-.86, .36, .86, .18), (1.32, .39, .70, .16), (-1.32, .39, .70, .16)):      # a fan of seven feathers stands behind the cowl
    d = unit(A(sin(x), .22, cos(x))); nr = unit(A(0, -1, 0) - d * (A(0, -1, 0) @ d)); o = HC + A(sin(x) * .36, y - .12, cos(x) * .46) * U
    g = petal(o, d, nr, L * U, W * U, -10, FIN, .045 * U, -.16, 16); m.add(tone(g, [(0, B0), (.5, B1), (1, B2)], None, SIL, .13).use('bone'), 'head')
    P = np.array([o + d * L * U * k + nr * .040 * U for k in np.linspace(.18, .52, 6)]); m.add(sweep(P, nr, np.array([.6, 1, 1, .9, .7, .3]) * .014 * U, .008 * U, 0, 6, 0, True, .6).paint(LI).use(GL), 'head')
a = np.linspace(-1.75, 1.75, 30); P = np.array([HC + A(sin(x) * .44, .17, cos(x) * .55) * U for x in a]); m.add(sweep(P, FRONT, .055 * U * np.interp(np.abs(a), [0, 1.4, 1.75], [1, 1, .3]), .045 * U, 0, 12, 0, True, .7).paint(SIL).use('metal'), 'head')

# the ring of light: three broken arcs, a stone, and a second, finer ring that turns against it
RC, RA = HC + A(0, -HR[1] - .19 * U, .02 * U), unit(A(0, -1, .10))
RX, RZ = A(1, 0, 0), np.cross(A(1, 0, 0), RA) * -1
rp = lambda a, r, h=0.0: RC + (np.multiply.outer(cos(a), RX) + np.multiply.outer(sin(a), RZ)) * r * U + RA * h * U
for i in range(2):
    m.bone(f'halo{i}', RC, RC + RA * .2, 'head')


def arc_(a0, a1, r, w, t, col, mat, bone, h=0.0):
    a = np.linspace(a0, a1, max(5, int((a1 - a0) * 9))); P = rp(a, r, h)
    return m.add(sweep(P, RA, np.full(len(a), w * U), t * U, 0, 8, 0, True, .7).paint(col).use(mat), bone)


for i in range(3):
    a0 = 2 * pi * i / 3
    arc_(a0 + .16, a0 + 1.94, .560, .044, .018, LI, GL, 'halo0'); arc_(a0 + .26, a0 + 1.84, .560, .017, .024, HOT, GW, 'halo0', .004)
    p = rp(np.array([a0]), .560)[0]; m.add(ball((.052 * U, .052 * U, .030 * U), 12, 7).aim(p, RA).paint(SIL2).use('metal'), 'halo0')
    arc_(a0 + .55, a0 + 1.55, .665, .011, .010, SIL, 'metal', 'halo1')
    for j in range(5):
        a_ = a0 + .55 + .25 * j; P = np.array([rp(np.array([a_]), r)[0] for r in (.665, .70, .735 + .05 * (j == 2))]); m.add(sweep(P, RA, np.full(3, .011 * U), .009 * U, 0, 6, 0, True, .7).paint(LI).use(GL), 'halo1')

# ---------------------------------------------------------------- trunk: a narrow waist of silver rings under a long breast; the sun in it
hU = lambda rows: [tuple(x * U for x in r) for r in rows]
hull(hU([(5.02, .10, .14, .14, -.05), (5.10, .28, .24, .28, -.05), (5.30, .44, .32, .37, -.05), (5.55, .60, .44, .44, -.12), (5.74, .74, .54, .54, -.16), (5.86, .72, .52, .52, -.16), (5.93, .52, .38, .38, -.14), (5.95, .34, .26, .26, -.13)]), 'hips', None, 40, .92)
hull(hU([(5.70, .25, .19, .19, -.12), (6.0, .235, .18, .18, -.13), (6.45, .27, .20, .20, -.12)]), 'spine', FRAME, 26, 1.0)       # the waist: a slim column in rings
for i, z in enumerate(np.linspace(5.84, 6.36, 5)):
    w = (.36, .325, .315, .335, .375)[i]; t = np.linspace(-pi / 2, pi / 2, 7); rr = .060 * cos(t)
    hull(hU([(z + .054 * sin(x), w - .06 + r, w * .80 - .06 + r, w * .80 - .06 + r, -.125) for x, r in zip(t, rr)]), 'hips' if i == 0 else 'spine' if i < 4 else 'chest', None, 40, 1.0, ((z - .08) * U, (z + .06) * U))
    a = np.linspace(0, 2 * pi, 36, endpoint=False); P = np.stack([sin(a) * (w + .002), -.125 - cos(a) * w * .805, np.full(36, z)], 1) * U
    m.add(cord(P, P - P.mean(0), .013 * U, 1, True, None, (LI, SIL)[i % 2], 6, (GL, 'metal')[i % 2]), 'hips' if i == 0 else 'spine' if i < 4 else 'chest')
BR = [(6.36, .26, .20, .20, -.12), (6.38, .35, .27, .27, -.12), (6.52, .47, .37, .35, -.11), (6.75, .62, .47, .42, -.09), (7.02, .75, .53, .46, -.05), (7.26, .785, .50, .46, -.02), (7.46, .70, .41, .42, .01), (7.62, .50, .30, .33, .02), (7.72, .30, .215, .235, .02), (7.76, .20, .15, .17, .02)]
sp = spline(np.array(BR), 3) * U
hull(sp, 'chest', None, 52, .90, (6.2 * U, 7.8 * U))
rowat = lambda z: np.array([np.interp(z, sp[:, 0], sp[:, i]) for i in range(1, 5)])


def on_chest(a, z, off=0.0):
    """A place on the breast: angle from the front, height in heads."""
    z = z * U; w, f_, b_, y = rowat(z); pw = lambda x: np.sign(x) * np.abs(x) ** .90; e = 1e-3
    g_ = lambda a: A(w * pw(sin(a)), y - (f_ if cos(a) > 0 else b_) * pw(cos(a)), z)
    w2, f2, b2, y2 = rowat(z + .02); up = A(w2 * pw(sin(a)), y2 - (f2 if cos(a) > 0 else b2) * pw(cos(a)), z + .02) - g_(a)
    N = unit(np.cross(g_(a + e) - g_(a - e), up)); N = N if N @ (g_(a) - A(0, y, z)) > 0 else -N
    return g_(a) + N * off * U, N


def rib(az, w, t, off, col=None, mat='bone', bone='chest', edge=None, n=16, sides=12):
    """A feather that lies on the breast along [(angle, height)], half width w, thickness t (in heads)."""
    az = spline(np.array(az, float), 6); k = np.linspace(0, 1, len(az)); s_ = np.linspace(0, 1, n)
    PN = [on_chest(np.interp(x, k, az[:, 0]), np.interp(x, k, az[:, 1]), off) for x in s_]; P = np.array([x[0] for x in PN]); N = np.array([x[1] for x in PN])
    hw = w * np.interp(s_, [0, .12, .45, .8, 1], [.35, .8, 1, .65, .06]) if np.isscalar(w) else np.interp(s_, np.linspace(0, 1, len(w)), w)
    g = sweep(P, N, hw * U, t * U, 0, sides, 0, True, .75).use(mat)
    if col is None:
        g.col[:, :3] = black(np.clip(.25 + .75 * g.t, 0, 1))
    else:
        g.paint(col)
    m.add(g, bone)
    if edge:
        T, S_, N_ = frame_along(P, N); s2 = 1 if (S_[n // 2] @ UP) > 0 else -1; Q = P + S_ * s2 * (hw * U)[:, None] * .97
        m.add(cord(Q[1:-1], N[1:-1], .012 * U, 1, False, None, edge, 5, 'metal'), bone)


for q, n in SIDES:
    for j, (a0, z0, a1, z1, a2, z2, w) in enumerate(((.34, 7.24, .80, 7.42, 1.45, 7.40, .125), (.46, 7.08, .95, 7.20, 1.62, 7.12, .125), (.46, 6.92, .98, 6.96, 1.68, 6.82, .115), (.36, 6.76, .92, 6.74, 1.66, 6.56, .100))):
        rib([(q * a0, z0), (q * a1, z1), (q * a2, z2)], w * 1.22, .030, .026 + .012 * (3 - j), None, edge=SIL)      # four feathers a side leave the sun
        if j in (0, 2):
            rib([(q * (a0 + .10), z0 + .01), (q * a1, z1), (q * (a2 - .35), z2 + (z1 - z2) * .42)], (.004, .016, .016, .004), .010, .062 + .012 * (3 - j), LI, GL, sides=6)
    for j, (z0, z1, w) in enumerate(((7.36, 7.52, .115), (7.16, 7.24, .120), (6.95, 6.94, .115), (6.74, 6.64, .100))):
        rib([(pi - q * .22, z0), (pi - q * .70, (z0 + z1) / 2 + .05), (pi - q * 1.30, z1)], w * 1.22, .030, .026 + .012 * (3 - j), None, edge=SIL)
    rib([(pi - q * .30, 7.40), (pi - q * .36, 7.05), (pi - q * .30, 6.62)], (.004, .016, .016, .004), .010, .105, LI, GL, sides=6)
SN, sn_ = on_chest(0, 7.02, .05); sn_ = unit(sn_ * [0, 1, .5])            # the sun
m.add(turned(np.array([(0, -.14), (.335, -.14), (.352, .02), (.325, .085), (.285, .105), (.262, .085), (.255, .02), (0, .02)]) * U, (B0, B2), 'bone', 44, 1).aim(SN, sn_, UP), 'chest')
m.add(ring(.300 * U, .020 * U, 44, 6).aim(SN + sn_ * .103 * U, sn_).paint(SIL2).use('metal'), 'chest'); m.add(ring(.354 * U, .013 * U, 44, 6).aim(SN + sn_ * .03 * U, sn_).paint(SIL).use('metal'), 'chest')
m.add(turned(np.array([(0, .02), (.258, .02), (.258, .028), (0, .030)]) * U, LD_, GD, 36, 1).aim(SN, sn_, UP), 'chest')
m.bone('sun', SN, SN + sn_ * .1, 'chest')
sx, sy = A(1, 0, 0), np.cross(sn_, A(1, 0, 0)) * -1
for k_, (n_, r0_, r1_, h, col, mt) in enumerate(((12, .11, .240, .045, LI, GL), (12, .08, .185, .062, '#d9f6ff', 'glow:#d9f6ff'))):     # its rays, two wreaths
    a = np.linspace(0, 2 * pi, 2 * n_, endpoint=False) + k_ * pi / n_; r_ = np.where(np.arange(2 * n_) % 2, r0_, r1_)
    v = np.vstack([[SN + sn_ * (h + .02) * U], SN + sn_ * h * U + (np.outer(cos(a), sx) + np.outer(sin(a), sy)) * r_[:, None] * U]); f = [(0, 1 + j, 1 + (j + 1) % (2 * n_)) for j in range(2 * n_)]
    g = Geo(v, f, mat=mt, sharp=180)
    if (g.normals() @ sn_).sum() < 0:
        g.f = [x[::-1] for x in g.f]
    m.add(g.paint(col), 'sun')
m.add(ball((.100 * U, .100 * U, .060 * U), 18, 10).aim(SN + sn_ * .075 * U, sn_).paint(HOT).use(GW), 'sun')
for i in range(8):                                                        # claws that hold the glass
    a_ = 2 * pi * (i + .5) / 8; d = sx * cos(a_) + sy * sin(a_); P = np.array([SN + d * r * U + sn_ * h * U for r, h in ((.330, .080), (.285, .130), (.225, .138))]); m.add(tube(P, .013 * U, 6, 2, sharp=180).paint(SIL2).use('metal'), 'chest')
for i, z in enumerate((6.58, 6.78, 6.98, 7.18, 7.38, 7.55)):              # the spine: six silver joints, each with a light
    p, nn = on_chest(pi, z, .02); m.add(ball(((.125 - .010 * abs(i - 2.5)) * U, .085 * U, .055 * U), 16, 8).aim(p, UP, nn).paint(SIL).use('metal'), 'chest'); lamp(p + nn * .072 * U, nn, .026 * U, 'chest', trim=None)
NB, NT = V(0, .02, 7.62), HC + V(0, .06, -.38); nd = unit(NT - NB)       # the neck
m.add(tube(np.array([NB, (NB + NT) / 2, NT]), np.array([.185, .140, .165]) * U, 20, 3, sharp=180).paint(FRAME).use('bone'), 'neck')
for i in range(4):
    p = NB + (NT - NB) * (.24 + .20 * i); m.add(ring((.172 - .010 * (i in (1, 2))) * U, .022 * U, 26, 6).aim(p, nd).paint((SIL, LI, SIL, LI)[i]).use(('metal', GL, 'metal', GL)[i]), 'neck')
for q, n in SIDES:                                                        # a high collar of two feathers a side
    for x, y, L, W, up_, out in ((.34, .22, 1.12, .40, 1.0, .30), (.50, .06, .84, .34, .92, .55)):
        o = m.P['neck'] + V(q * x, y, -.22); d = unit(A(q * out, .10, up_)); nr = unit(A(q * .75, .62, -.12))
        g = petal(o, d, nr, L * U, W * U, -10, bud(14, .8, .6, .34), .040 * U, .22, 18); m.add(tone(g, [(0, B0), (.5, B1), (1, B2)], FRAME, SIL, .10).use('bone'), 'chest')

# ---------------------------------------------------------------- shoulders like folded feathers, long smooth arms
for q, n in SIDES:
    J = {k: m.P[k] * [q, 1, 1] for k in ('shoulder', 'elbow', 'wrist', 'thigh', 'knee', 'ankle', 'toe')}
    Sh = J['shoulder']; pad = m.bone('pad' + n, Sh, Sh + A(q * .2, 0, 0), 'chest')
    e = unit(A(q * .55, -.05, .84))
    t = np.linspace(0, 1.30, 9); g = lathe([(.42 * sin(x), .36 * cos(x)) for x in t] + [(.42 * sin(x) - .03, .36 * cos(x) - .03) for x in t[::-2]], 34, 1, 180).scale(U).use('bone'); g.col[:, :3] = black(np.clip(g.v[:, 2] / (.36 * U), 0, 1))
    o = Sh + V(q * .10, 0, .02); m.add(g.aim(o, e, FRONT), pad); m.add(ring(.42 * sin(1.30) * U, .018 * U, 40, 6).aim(o + e * .36 * cos(1.30) * U, e).paint(SIL).use('metal'), pad)
    for k_, (L, W, lift, back) in enumerate(((1.25, .46, .62, .34), (1.08, .42, .20, .12), (.92, .38, -.28, -.05))):       # three feathers that lie over each other and point outwards
        d = unit(A(q, back, lift)); nr = unit(np.cross(d, A(0, q, 0)) + A(0, -.10, 0)); nr = nr if nr[2] > 0 else -nr
        g = petal(o + e * (.33 - .07 * k_) * U - d * .16 * U, d, nr, L * U, W * U, 26, FIN, .055 * U, -.24, 20); m.add(tone(g, [(0, B0), (.45, B1), (1, B2)], FRAME, SIL, .11).use('bone'), pad)
    lamp(o + e * .39 * U, e, .085 * U, pad, HOT, GW, SIL2)
    m.add(ring(.058 * U, .010 * U, 20, 6).aim(o + e * .425 * U, e).paint(LI).use(GL), pad)
    barrel(Sh, J['elbow'], np.array([(.30, .20), (.38, .235), (.62, .225), (.86, .175), (.92, .150)]) * [1, U], 'upper' + n, tr=.013 * U)
    ed = unit(np.cross(J['elbow'] - Sh, J['wrist'] - J['elbow'])); fd = unit(J['wrist'] - J['elbow']); bk = unit(np.cross(ed, fd)); bk = bk if bk @ (J['elbow'] - (Sh + J['wrist']) / 2) > 0 else -bk
    m.add(ball((.165 * U,) * 3, 18, 10).move(*J['elbow']).paint(SIL).use('metal'), 'fore' + n)
    f_ = barrel(J['elbow'], J['wrist'], np.array([(.12, .150), (.20, .205), (.42, .235), (.74, .190), (.98, .150), (1.02, .135)]) * [1, U], 'fore' + n, front=bk, tr=.013 * U)
    g = petal(J['wrist'] + bk * .15 * U - fd * .08 * U, unit(-fd + bk * .20), bk, 1.62 * U, .34 * U, -6, FIN, .050 * U, -.20, 18); m.add(tone(g, [(0, B0), (.5, B1), (1, B2)], None, SIL, .12).use('bone'), 'fore' + n)      # a long feather over the forearm, past the elbow
    for s0 in (pi / 2, -pi / 2):
        P = np.array([f_(k, s0, .004 * U)[0] for k in np.linspace(.24, .92, 10)]); m.add(sweep(P, f_(.5, s0)[1], np.full(10, .014 * U), .010 * U, 0, 6, 0, True, .6).paint(LI).use(GL), 'fore' + n)
    # legs: long shells, a feather over the knee, feet like blades
    barrel(J['thigh'], J['knee'], np.array([(.10, .30), (.20, .36), (.45, .345), (.80, .245), (.90, .205)]) * [1, U], 'thigh' + n, tr=.014 * U)
    m.add(ball((.190 * U,) * 3, 18, 10).move(*J['knee']).paint(SIL).use('metal'), 'shin' + n)
    f_ = barrel(J['knee'], J['ankle'], np.array([(.08, .190), (.16, .250), (.36, .275), (.66, .205), (.92, .150), (.97, .135)]) * [1, U], 'shin' + n, tr=.014 * U)
    sd = unit(J['ankle'] - J['knee'])
    for (k0, L, W, off) in ((.78, 2.05, .40, .215),):
        g = petal(J['knee'] + sd * np.linalg.norm(J['ankle'] - J['knee']) * k0 + FRONT * off * U, unit(-sd + FRONT * .02), FRONT, L * U, W * U, 8, FIN, .055 * U, -.24, 20); m.add(tone(g, [(0, B0), (.5, B1), (1, B2)], None, SIL, .11).use('bone'), 'shin' + n)
    P = np.array([f_(k, pi, .004 * U)[0] for k in np.linspace(.22, .88, 10)]); m.add(sweep(P, f_(.5, pi)[1], np.full(10, .016 * U), .010 * U, 0, 6, 0, True, .6).paint(LI).use(GL), 'shin' + n)
    an, tw = J['ankle'], unit((J['toe'] - J['ankle']) * [1, 1, 0])
    m.add(ball((.155 * U,) * 3, 16, 9).move(*an).paint(SIL).use('metal'), 'foot' + n)
    t = np.linspace(0, 1, 14); P = np.array([an + tw * (-.34 + 1.75 * k) * U + UP * (-.16 - .20 * k + .10 * k * k) * U for k in t]); w = np.interp(t, [0, .12, .40, .65, 1], [.05, .15, .175, .12, .012]) * U; h = np.interp(t, [0, .15, .30, .6, 1], [.06, .17, .16, .085, .012]) * U
    g = sweep(P, UP, w, h, 0, 16, 0, True, .85); shade(g, 0, .20); m.add(g.use('bone'), 'foot' + n)
    m.add(cord(np.array([P[j] + UP * h[j] * .98 for j in range(2, 13)]), UP, .013 * U, 1, False, None, SIL, 6, 'metal'), 'foot' + n)

# ---------------------------------------------------------------- robes: seven long tails of black lacquer, between them strips of light
for a_, L, W, fl in ((0, 3.30, .50, .30), (.92, 3.7, .60, .75), (-.92, 3.7, .60, .75), (1.80, 4.3, .66, .95), (-1.80, 4.3, .66, .95), (2.70, 4.9, .66, 1.05), (-2.70, 4.9, .66, 1.05)):
    m.panel(a_, 95.0, L, W, (B1, B2), SIL, -.06, fl, 1.0, FRAME, mat='bone', thick=.035)
a = np.linspace(0, 2 * pi, 44, endpoint=False); BX, BY, BZ_ = .80, -.16, .60
for z_, w_, col, mt in ((5.76, .085, None, 'bone'), (5.89, .016, SIL2, 'metal'), (5.63, .016, SIL, 'metal')):     # the belt
    P = np.stack([sin(a) * BX, BY - cos(a) * BZ_, np.full(44, z_)], 1) * U; g = cord(P, P - P.mean(0), (.045 if col is None else .018) * U, 1, True, None, col or B1, 8, mt)
    if col is None:
        g.v[:, 2] = z_ * U + (g.v[:, 2] - z_ * U) * 2.3; shade(g, (z_ - .12) * U, (z_ + .10) * U)
    m.add(g, 'hips')
fr = V(0, BY - BZ_ - .05, 5.76)
m.add(turned(np.array([(0, -.03), (.135, -.03), (.150, .015), (.120, .045), (.092, .038), (0, .038)]) * U, (B0, B2), 'bone', 30, 1).aim(fr, FRONT, UP), 'hips'); m.add(ring(.108 * U, .012 * U, 28, 6).aim(fr + FRONT * .046 * U, FRONT).paint(SIL2).use('metal'), 'hips')
o_ = np.array([(sin(x) * r, cos(x) * r) for x, r in zip(np.linspace(0, 2 * pi, 16, endpoint=False), [.085, .045] * 8)]) * U
v = np.vstack([[fr + FRONT * .056 * U], fr + FRONT * .046 * U + np.outer(o_[:, 0], A(1, 0, 0)) + np.outer(o_[:, 1], UP)]); g = Geo(v, [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)], mat=GL, sharp=180); g.f = g.f if (g.normals() @ FRONT).sum() > 0 else [x[::-1] for x in g.f]; m.add(g.paint(LI), 'hips')     # a small star
STRIP = []
for i, (a_, L, W, fl) in enumerate([(s_ * a, L, W, fl) for a, L, W, fl in ((.42, 5.0, .25, .55), (1.34, 5.3, .30, 1.10), (2.24, 5.8, .32, 1.35), (1.02, 4.6, .16, .80), (2.92, 6.0, .22, 1.30)) for s_ in (1, -1)]):
    o = m.torso(np.array([a_ % (2 * pi)]), 95.0, np.array([-.10 * U]))[0]; r = A(sin(a_), -cos(a_), 0); sd = np.cross(UP, r)
    q_ = np.linspace(0, 1, 19); P = o + np.outer(-q_ * L * U, UP) + np.outer(fl * U * (1 - (1 - q_) ** 1.6), r) + np.outer(.05 * U * sin(q_ * 5 + i), sd)
    w = W * U * (.35 + .65 * smoothstep(q_, 0, .35)) * (1 - .55 * smoothstep(q_, .55, 1))
    us, al = (-1, -.80, -.62, .62, .80, 1), (0.0, 1.0, .42, .42, 1.0, 0.0)
    v = np.vstack([P + np.outer(w * u, sd) for u in us]); fade = np.minimum(1, q_ * 9 + .2) * (1 - smoothstep(q_, .55, 1.0)) ** .8
    col = np.vstack([np.column_stack([ramp([(0, HOT), (.45, (LI, HOT)[abs(u) == .80]), (1, LD_)], q_), a * fade]) for u, a in zip(us, al)])
    g = Geo(v, [(c_ * 19 + j, c_ * 19 + j + 1, (c_ + 1) * 19 + j + 1, (c_ + 1) * 19 + j) for c_ in range(5) for j in range(18)], col, 'fx', 180)
    B_ = [f'fx_st{i}{x}' for x in 'abc']; cut = (0, 6, 12, 18)
    for j, b in enumerate(B_):
        m.bone(b, P[cut[j]], P[cut[j + 1]], B_[j - 1] if j else 'hips')
    k = np.tile(q_, 6); u1, u2 = smoothstep(k, .22, .45), smoothstep(k, .55, .78)
    g.w = ('map', {B_[0]: 1 - u1, B_[1]: u1 * (1 - u2), B_[2]: u1 * u2}, 0); m.add(g); STRIP.append(B_)
    m.soft.append(dict(bones=B_, w=.42, gain=.62, amp=2.6, phase=i * 1.1, axis=(cos(a_), sin(a_), 0), most=34))

# ---------------------------------------------------------------- the six blades: each three feathers of black lacquer on a silver joint
BL = 1.92                                                                 # length of a blade
B00 = A(0, .40, 3.0)                                                      # where they are made
WING = []
for i in range(6):
    b = m.bone(f'wing{i}', B00, B00 + UP * .5, 'root'); WING.append(b)
    for L, W, dx, z0, dy in ((BL, .150, .0, .0, 0), (BL * .74, .125, -.125, -.02, .020), (BL * .50, .100, -.225, -.04, .040)):
        t = np.linspace(0, 1, 18); bend = lambda k: -.30 * (L / BL) * k ** 2.0
        P = np.stack([dx * smoothstep(t, -.05, .22) + bend(t), 0 * t + dy * 0, z0 + L * t], 1)
        w = W * np.interp(t, [0, .06, .22, .50, .80, .94, 1], [.22, .42, .92, 1.0, .66, .26, .02]); tk = .030 * np.interp(t, [0, .3, 1], [1, .9, .25])
        g = sweep(P, A(0, -1, 0), w, tk, 0, 14, .012, True, 1.0); g.v[:, 1] += dy; g.col[:, :3] = black(np.clip(.15 + .75 * (g.v[:, 2] - z0) / L, 0, 1)); g.col[:, :3] *= (1 + .5 * np.clip(g.u, 0, 1) ** 3)[:, None]
        m.add(g.move(*B00).use('bone'), b)
        T, S_, N_ = frame_along(P, A(0, -1, 0)); lead = P + np.outer(w * .99, unit(A(1, 0, 0))) + A(0, dy, 0)      # the silver edge, in front
        m.add(cord(lead[1:-1] + B00, A(1, 0, 0), .012, 1, False, None, SIL2, 6, 'metal'), b)
        trail = P - np.outer(w * .99, A(1, 0, 0)) + A(0, dy, 0); m.add(cord(trail[3:-1] + B00, A(-1, 0, 0), .007, 1, False, None, SIL, 4, 'metal'), b)
        for s_ in (1, -1):                                                # a line of light on both faces, just proud of the ridge
            j = slice(3, 14); mid = np.abs(g.u) < .35; ty = np.array([(s_ * (g.v[mid & (np.abs(g.t - x) < .06), 1] - B00[1])).max() for x in t[j]]) + .003
            Q = np.stack([P[j][:, 0], s_ * ty, P[j][:, 2]], 1); m.add(sweep(Q + B00, A(0, s_, 0), np.interp(t[j], [.1, .3, .8], [.008, .017, .006]) * (L / BL) ** .5, .008, 0, 6, 0, True, .6).paint(LI).use(GL), b)
    m.add(ball((.105, .062, .105), 20, 12).move(*(B00 + A(-.02, .01, -.02))).grad(SIL, SIL2).use('metal'), b)
    for s_ in (1, -1):
        c = B00 + A(-.02, .01 + s_ * .055, -.02); m.add(ring(.062, .010, 24, 6).aim(c, A(0, s_, 0)).paint(B1).use('bone'), b); m.add(ball((.042, .042, .022), 14, 8).aim(c, A(0, s_, 0)).paint(HOT).use(GW), b)
    P = np.array([B00 + A(-.02, .01, -.10), B00 + A(-.06, .01, -.24), B00 + A(-.16, .01, -.36)]); m.add(tube(P, [.034, .024, .006], 10, 3, sharp=180).paint(SIL).use('metal'), b)


# ---------------------------------------------------------------- how he hangs in the air
def hang(h=1.0, lean=3, turn=0, legs=((.20, .10, .42), (-.24, .42, 1.05)), at=(0, 0), head=(0, 0), tilt=0, bow=0, toe=(50, 58)):
    """h: how high the hips are above their place, in heads; legs: ankles, measured from the hips' place, z above the ground at h = 1."""
    p = {'hips': dict(rot=(lean * .5, tilt, -turn), loc=(at[0] * U, at[1] * U, h * U)), 'spine': (lean * .3 + bow, 0, turn * .15), 'chest': (lean * .2 + bow, 0, turn * .3),
         'neck': (-lean * .4 + bow * .5, 0, turn * .2), 'head': (-lean * .6 + head[0], 0, turn * .35 + head[1]), 'shout': dict(scale=.001)}
    an = m.P['ankle'][2]
    for (x, y, z), n, q, t_ in zip(legs, ('.L', '.R'), (1, -1), toe):
        m.place(p, 'leg' + n, ((x + at[0]) * U, (y + at[1]) * U, an + (z + h - 1) * U), (q * .25, -1, .1), quat((t_, 0, q * 8 - turn * .6)))
    return p


def arms(p, L, Ld, Lp, R, Rd, Rp, lpole=(.8, .5, -.8), rpole=(-.8, .5, -.8)):
    """Hands (in heads): the place of the palm, where the fingers point, where the palm looks."""
    for q, a_, d, pl, po in ((1, L, Ld, Lp, lpole), (-1, R, Rd, Rp, rpole)):
        d = unit(A(*d)); pl = unit(A(*pl) - d * (A(*pl) @ d)); m.hold(p, q, A(*a_) * U, q * np.cross(pl, d), pl, po)
    return p


READY = arms(hang(), (1.95, -.95, 6.55), (.45, -.55, -.70), (-.1, -.9, .35), (-1.15, -1.55, 7.75), (.10, -.35, 1), (.35, -1, .1), (1, .6, -.5), (-1, .3, -.7))
frame_ = lambda d, l: (lambda z, x: Matrix([list(x), list(np.cross(z, x)), list(z)]).transposed().to_quaternion())(unit(d), unit(np.asarray(l, float) - unit(d) * (np.asarray(l, float) @ unit(d))))
RA_ = [(math.radians(x), y, z) for x, y, z in ((40, .34, 1.0), (74, .58, 1.0), (113, .40, .92))]                                     # the angle from upright, how far it leans back, size
ROOT = [A(.40, .52, 7.72), A(.52, .60, 7.20), A(.46, .56, 6.62)]


def home(i, br=0.0, sp=0.0):
    """Behind the shoulders (rest of the chest): place, direction, leading edge, size. br: how far it is raised, sp: spread (degrees)."""
    q, k = (1, -1)[i % 2], i // 2; an, back, sz = RA_[k]; an = an - math.radians(br * (1 - .35 * k)) + math.radians(sp * (k - 1))
    d = unit(A(q * sin(an), back, cos(an))); l = A(-q * cos(an), 0, sin(an))
    return ROOT[k] * [q, 1, 1] * U + d * .14, d, l, (sz,) * 3


def still(p):
    """The blades (and what hangs by itself) of a still pose."""
    C = m._D(p, 'chest'); q_ = C.to_quaternion()
    for i, b in enumerate(WING):
        o, d, l, sz = home(i); W = q_ @ frame_(d, l); p[b] = dict(rot=deg(W), loc=tuple(C @ Vector(o) - Vector(B00)), scale=sz)
    return p


m.stance(still(dict(READY)))
m._dress()
for f_ in m._forms:
    f_._dress()
def lighten(g, k):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    if g.w[0] != 'map' or sum(len(q) - 2 for q in g.f) < 420:
        return
    v0, w0 = g.v.copy(), g.w[1]
    g.decimate(int(sum(len(q) - 2 for q in g.f) * k))
    kd = KDTree(len(v0))
    for i, p in enumerate(v0):
        kd.insert(p, i)
    kd.balance()
    near = [kd.find(p)[1] for p in g.v]
    g.w = ('map', {b: np.broadcast_to(v, len(v0))[near] for b, v in w0.items()}, 0)



for g in m.parts:
    c_ = sum(len(q) - 2 for q in g.f)
    if g.w[0] == 'map' and g.mat in ('skin', 'bone', 'metal') and c_ > 600:
        lighten(g, dict(skin=.22, bone=.36, metal=.36)[g.mat])

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float); return m.bone(n, p, p + unit(d) * L, 'root')


GATHER = arms(hang(.80, 14, 0, ((.22, .55, .95), (-.24, .75, 1.45)), (0, .25), (8, 0), bow=6), (.36, -1.10, 7.35), (-.75, -.1, .65), (0, .9, .3), (-.36, -1.18, 7.15), (.75, -.1, .65), (0, .9, .3), (1, -.2, -.6), (-1, -.2, -.6))
DRAWN = arms(hang(1.10, -8, 0, ((.24, -.10, .50), (-.26, .25, 1.05)), (0, .35), (0, 0), bow=-5), (2.05, .10, 8.35), (.75, .10, .65), (-.2, -1, .1), (-2.05, .10, 8.35), (-.75, .10, .65), (.2, -1, .1), (.8, .8, -.6), (-.8, .8, -.6))
THRUST = arms(hang(1.02, 13, 0, ((.24, 1.05, .85), (-.26, 1.35, 1.50)), (0, -.55), (-4, 0), bow=2), (1.55, -2.35, 7.55), (.45, -.75, .55), (-.35, -.85, -.2), (-1.55, -2.35, 7.55), (-.45, -.75, .55), (.35, -.85, -.2), (1, .3, -.5), (-1, .3, -.5))
BORNE = arms(hang(1.12, 3, 0, ((.24, .45, .60), (-.26, .80, 1.20)), (0, .30), (-2, 0)), (1.75, -1.75, 7.60), (.55, -.55, .65), (-.3, -.9, -.1), (-1.75, -1.75, 7.60), (-.55, -.55, .65), (.3, -.9, -.1), (1, .3, -.5), (-1, .3, -.5))
SUNW = A(*(m._D(DRAWN, 'chest') @ Vector(SN))); END = A(0, -6.3, 1.35)
SC = A(0, -1.75, SUNW[2] - .26); BD = unit(END - SC); BLEN = np.linalg.norm(END - SC)
bx, bz = A(1, 0, 0), unit(np.cross(A(1, 0, 0), BD)) * (1 if np.cross(A(1, 0, 0), BD)[2] > 0 else -1)
R0 = .34                                                                  # the hole in the middle of the star
hexa = lambda r, k=6, a0=0.0: np.stack([r * sin(a0 + 2 * pi * np.arange(k) / k), r * cos(a0 + 2 * pi * np.arange(k) / k)], 1)


def bars(pts, w, c0, c1, al, close=True, face=None, o=A(0, 0, 0), x=A(1, 0, 0), z=UP):
    """Drawn lines of light: a bright core between two soft borders, along [(x, z)]."""
    P = np.asarray(pts, float); n = len(P); out = []; fc = np.cross(x, z)
    for i in range(n if close else n - 1):
        a, b = (np.asarray(o) + x * q[0] + z * q[1] for q in (P[i], P[(i + 1) % n])); s_ = unit(np.cross(b - a, fc)); u = [-w, -w * .32, w * .32, w]
        v = np.array([p + s_ * k for p in (a, b) for k in u]); col = np.array([[*rgb(c1), 0], [*rgb(c0), al], [*rgb(c0), al], [*rgb(c1), 0]] * 2); out.append(Geo(v, [(j, j + 1, j + 5, j + 4) for j in range(3)], col, 'fx', 180))
    return out


def put_all(gs, b):
    for g in gs:
        m.add(g, b)


def plume(p, d, nr, L, W, c0=HOT, c1=LI, al=1.0):
    """A flat feather of light."""
    d = unit(d); s_ = unit(np.cross(d, nr)); t = np.linspace(0, 1, 7); w = W * np.array([.10, .62, 1, .92, .66, .34, .0]); P = p + np.outer(t * L, d)
    v = np.vstack([P - s_ * w[:, None], P, P + s_ * w[:, None]]); col = np.vstack([np.column_stack([np.tile(rgb(c), (7, 1)), np.full(7, a)]) for c, a in ((c1, al * .55), (c0, al), (c1, al * .55))])
    return Geo(v, [(r * 7 + j, r * 7 + j + 1, (r + 1) * 7 + j + 1, (r + 1) * 7 + j) for r in range(2) for j in range(6)], col, 'fx', 180)


def sign(o, R_, n, x=A(1, 0, 0), z=A(0, -1, 0)):
    """His sign: six feathers of light round an open middle, a hexagon that ties them, two rings."""
    fc = np.cross(x, z); fc = fc if fc @ UP >= 0 else -fc
    m.add(disc_ring(R_, .11, 72, HOT, LI, 1, 0).move(*o), n); m.add(disc_ring(R_ * .36, .07, 40, HOT, LI, 1, 0).move(*o), n); put_all(bars(hexa(R_ * .66, 6, pi / 6), .035, LI, LD_, .9, o=o + UP * .004, x=x, z=z), n)
    for i in range(6):
        t = 2 * pi * i / 6; d = x * sin(t) + z * cos(t); m.add(plume(o + d * R_ * .30 + UP * .008, d, fc, R_ * .66, R_ * .085), n)


fxb('fx_lens', SC, BD)                                                    # the drawing in the middle of the star
m.add(disc_ring(.50, .13, 48, HOT, LI, 1, 0).aim(SC, BD, UP), 'fx_lens')
put_all(bars(hexa(.60, 6, pi / 6), .030, HOT, LI, .95, o=SC, x=bx, z=bz), 'fx_lens')
fxb('fx_wheel', SC, BD); m.add(disc_ring(2.42, .10, 84, HOT, LI, .95, 0).aim(SC, BD, UP), 'fx_wheel'); put_all(bars(hexa(2.36, 6), .035, LI, LD_, .8, o=SC, x=bx, z=bz), 'fx_wheel'); put_all(bars(hexa(1.55, 6, pi / 6), .022, LI, LD_, .6, o=SC, x=bx, z=bz), 'fx_wheel')
for i in range(3):                                                        # rings that run from the sun into the star
    n = fxb(f'fx_feed{i}', SUNW, FRONT); m.add(disc_ring(.40, .10, 40, HOT, LI, 1, 0).aim(SUNW, unit(SC - SUNW), UP), n)


def rod_(p, d, L, layers, n, k=16, rows=7, ends=(.25, 1, 1, .7), al_=(.2, 1, 1, .5)):
    ex = unit(np.cross(d, UP)) if abs(d[2]) < .95 else A(1, 0, 0); ey = np.cross(d, ex); t = np.linspace(0, 1, rows); a = np.linspace(0, 2 * pi, k, endpoint=False); w = np.interp(t, [0, .1, .92, 1], ends)
    for R_, c, al in layers:
        v = np.vstack([p + d * L * x + (np.outer(cos(a), ex) + np.outer(sin(a), ey)) * R_ * w_ for x, w_ in zip(t, w)]); col = np.column_stack([np.tile(rgb(c), (rows * k, 1)), np.repeat(al * np.interp(t, [0, .06, .92, 1], al_), k)])
        m.add(Geo(v, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(rows - 1) for j in range(k)], col, 'fx', 180), n)


SD = SC - SUNW; fxb('fx_thread', SUNW, SD); rod_(SUNW, unit(SD), np.linalg.norm(SD), ((.16, LI, .5), (.07, HOT, 1)), 'fx_thread', 12, 4, (1, 1, 1, 1), (.6, 1, 1, 1))
fxb('fx_beam', SC, BD); rod_(SC, BD, BLEN, ((.60, LD_, .30), (.40, LI, .62), (.20, HOT, 1)), 'fx_beam', 24, 9)
fxb('fx_twist', SC, BD)                                                   # six fine threads wound round the beam, one from each blade
for i in range(6):
    t = np.linspace(0, 1, 26); a = 2 * pi * i / 6 + t * 7.0; r = .30 + .42 * sin(pi * np.clip(t * 1.05, 0, 1)) ** .7; P = SC + np.outer(t * BLEN * .97, BD) + np.outer(cos(a) * r, bx) + np.outer(sin(a) * r, bz)
    S_ = np.gradient(P, axis=0); S_ = np.cross(S_, np.outer(cos(a), bx) + np.outer(sin(a), bz)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True); w = .040 * sin(pi * np.clip(t * .94 + .05, 0, 1))[:, None]
    m.add(Geo(np.vstack([P - S_ * w, P + S_ * w]), [(j, j + 1, 27 + j, 26 + j) for j in range(25)], np.column_stack([np.tile(ramp([(0, HOT), (1, LI)], t), (2, 1)), np.full(52, .95)]), 'fx', 180), 'fx_twist')
up_ = unit(A(0, -.65, .76))
fxb('fx_star', END); m.add(star(2.5, 6, .15, HOT, LI).aim(END, up_, UP), 'fx_star'); m.add(star(1.6, 12, .12, HOT, '#c9f2ff').aim(END + A(0, .05, .05), up_, UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_hit{i}', END); m.add(disc_ring((1.15, 1.65)[i], (.26, .11)[i], 60, HOT, (LI, LD_)[i], 1, 0).aim(END, up_, UP), n)
G0 = END * [1, 1, 0] + A(0, 0, .04); fxb('fx_seal', G0)                   # his sign burns on the ground
sign(G0, 1.75, 'fx_seal')
PLU = []
for i in range(12):                                                       # feathers of light burst from the blow and sail down
    d = unit(A(cos(2.4 * i), -.15 + .6 * sin(2.4 * i), .45 + .9 * ((i * 7) % 5) / 5)); n = fxb(f'fx_plume{i}', END, d); m.add(plume(END, d, unit(A(.2, -1, .4)), (.46, .34, .40)[i % 3], .085), n); PLU.append((n, d))
# the bud (defend): six petals of light between the blades, rings that hold them, the ring of the blow
BC = A(0, .02, .30); BR_, BH = 1.12, 4.15                                 # foot of the bud, its greatest radius, its height
prof = lambda t: BR_ * np.interp(t, np.linspace(0, 1, 11), [.34, .66, .87, .98, 1.0, .965, .88, .75, .57, .33, .04])
for i in range(6):
    a0 = 2 * pi * (i + .5) / 6; n = fxb(f'fx_petal{i}', BC); t = np.linspace(0, 1, 15); us = np.linspace(-1, 1, 7); rows = []; cols = []
    for u in us:
        a = a0 + u * .60 * sin(pi * np.clip(t * .93 + .07, 0, 1)) ** .55 + .55 * t; r = prof(t) * 1.03 + .02 * u
        rows.append(BC + np.stack([r * sin(a), -r * cos(a), t * BH], 1)); e = abs(u); cols.append(np.column_stack([np.tile(rgb(HOT if e > .9 else LI if e > .5 else LD_), (15, 1)), (.95 if e > .9 else .30 if e > .5 else .13) * np.interp(t, [0, .1, .85, 1], [.3, 1, 1, .8])]))
    m.add(Geo(np.vstack(rows), [(r_ * 15 + j, r_ * 15 + j + 1, (r_ + 1) * 15 + j + 1, (r_ + 1) * 15 + j) for r_ in range(6) for j in range(14)], np.vstack(cols), 'fx', 180), n)
for i, (z, r) in enumerate(((.05, 1.55), (1.75, 1.42), (3.35, 1.12))):
    n = fxb(f'fx_band{i}', A(0, .02, z)); m.add(disc_ring(r, .085, 72, HOT, LI, 1, .15).move(0, .02, z), n)
    for j in range(12):
        a = 2 * pi * j / 12; p = A((r + .02) * sin(a), .02 - (r + .02) * cos(a), z); d = A(sin(a), -cos(a), 0); s_ = A(cos(a), sin(a), 0); m.add(fxg(Geo(np.array([p - s_ * .022, p + s_ * .022, p + d * (.10 + .10 * (j % 3 == 0))]), [(0, 1, 2)], sharp=180), LI, .95), n)
HP = A(0, -1.30, 2.45); fxb('fx_ping', HP); m.add(star(1.3, 6, .14, HOT, LI).aim(HP, unit(A(0, -.85, .5)), UP), 'fx_ping'); fxb('fx_wave', HP); m.add(disc_ring(.95, .20, 56, HOT, LI, 1, 0).aim(HP, unit(A(0, -.85, .5)), UP), 'fx_wave')
fxb('fx_floor', A(0, 0, .04)); m.add(disc_ring(1.9, .30, 72, HOT, LI, .95, 0).move(0, 0, .04), 'fx_floor')
# the coming (summon): his sign on the ground under six planted blades, a shaft of light
SR_ = 1.62; fxb('fx_sign', A(0, 0, .03)); sign(A(0, 0, .03), SR_ + .12, 'fx_sign')
fxb('fx_shaft', A(0, 0, .03))
for R_, c, al in ((.95, LD_, .26), (.62, LI, .34), (.24, HOT, .85)):
    a = np.linspace(0, 2 * pi, 28, endpoint=False); zs = np.array([0, .5, 2.2, 4.2, 5.4]); v = np.vstack([np.stack([R_ * cos(a), R_ * sin(a), np.full(28, z + .03)], 1) for z in zs]); col = np.column_stack([np.tile(rgb(c), (140, 1)), np.repeat(al * np.array([1, .9, .6, .25, 0]), 28)])
    m.add(Geo(v, [(i * 28 + j, i * 28 + (j + 1) % 28, (i + 1) * 28 + (j + 1) % 28, (i + 1) * 28 + j) for i in range(4) for j in range(28)], col, 'fx', 180), 'fx_shaft')
for i in range(6):
    a = 2 * pi * i / 6; p = A(SR_ * sin(a), -SR_ * cos(a), .05); n = fxb(f'fx_stab{i}', p); m.add(disc_ring(.42, .16, 32, HOT, LI, 1, 0).move(*p), n)
HW_ = A(0, .25, 3.35); fxb('fx_glory', HW_, FRONT); m.add(star(2.3, 12, .10, HOT, LI, .9).aim(HW_, FRONT, UP), 'fx_glory'); m.add(disc_ring(1.25, .16, 64, HOT, LI, 1, 0).aim(HW_, FRONT, UP), 'fx_glory')


# ---------------------------------------------------------------- formations of the blades: f(i, frame, act) -> place, turn, size
def mixq(a, b, w):
    b = b if a.dot(b) >= 0 else -b
    return a.slerp(b, w)


step_ = lambda f, *k: float(pchip([x[0] for x in k], [x[1] for x in k], np.array([float(np.clip(f, k[0][0], k[-1][0]))]))[0])


def HOME(i, f, a, br=None, sp=None):
    C = a.d('chest'); s_ = sin(2 * pi * f / 120 - .55 * (i // 2)) * 3.2
    o, d, l, sz = home(i, s_ if br is None else br(f, i), 0 if sp is None else sp(f, i)); q_ = C.to_quaternion(); W = Quaternion().slerp(q_, .55)
    return A(*(C @ Vector(o))) + A(0, 0, .014 * sin(2 * pi * f / 120 - .9 * i)), W @ frame_(d, l), A(*sz)


ORDER = (0, 5, 1, 4, 2, 3)                                                # the place of each blade in the round, so that none crosses him
RANK = {0: 0, 2: 1, 4: 2, 5: 3, 3: 4, 1: 5}


def STAR(spin, open_=lambda f: 0.0):
    def fn(i, f, a):
        t = 2 * pi * (RANK[i] + .5) / 6 + spin(f); d = bx * sin(t) + bz * cos(t); l = bx * cos(t) - bz * sin(t)
        return SC + d * (R0 + open_(f)), frame_(d, l), A(1, 1, 1)
    return fn


def BUD(turn, close=lambda f: 1.0):
    def fn(i, f, a):
        t = 2 * pi * RANK[i] / 6 + pi / 6 + turn(f); r = A(sin(t), -cos(t), 0); s_ = A(cos(t), sin(t), 0); c = close(f)
        d = unit(UP * 1.0 + r * (-.14 + 1.05 * (1 - c)) + s_ * .20)
        return A(0, .02, .42) + r * (1.16 + .10 * (1 - c)), frame_(d, -s_), A(1.60, 1.95, 1.2)
    return fn


def SWORDS(drop):
    def fn(i, f, a):
        t = 2 * pi * RANK[i] / 6; r = A(sin(t), -cos(t), 0); d = unit(-UP - r * .02)
        return A(0, 0, BL + .06 + drop(i, f)) + r * SR_, frame_(d, A(cos(t), sin(t), 0)), A(1, 1, 1)
    return fn


def live(plan, halo=lambda f: 2 * pi * f / 120, sunr=lambda f: 2 * pi * f / 120, robe=lambda f: 1.0, lag=1.2):
    """plan: {frame: formation}. The blades go from one to the next in turn, on a bow. halo, sunr: angles; robe: how much light hangs from the belt."""
    T = sorted(plan)

    def run(a, f):
        C = a.d('chest').to_quaternion()
        for n in ('.L', '.R'):
            a.turn('pad' + n, C.slerp(a.d('upper' + n).to_quaternion(), .26))
        H = a.d('head').to_quaternion()
        a.turn('halo0', H @ Quaternion(Vector(RA), halo(f))); a.turn('halo1', H @ Quaternion(Vector(RA), -2 * halo(f))); a.turn('sun', C @ Quaternion(Vector(sn_), sunr(f)))
        for bs in STRIP:
            for j, b in enumerate(bs):
                a._set(b, sc=max(robe(f), 1e-3) if j == 0 else 1)
        for i, b in enumerate(WING):
            g_ = f if f >= T[-1] else max(T[0], f - lag * RANK[i] * (f < T[-1]))
            j = max(x for x in range(len(T)) if T[x] <= g_); j1 = min(j + 1, len(T) - 1)
            p, W, z = plan[T[j]](i, f, a)
            if j1 > j and plan[T[j1]] is not plan[T[j]]:
                w = float(smoothstep(g_, T[j], T[j1] - lag * 5 * (T[j1] == T[-1])))
                p1, W1, z1 = plan[T[j1]](i, f, a); p0 = p; p = p * (1 - w) + p1 * w; W = mixq(W, W1, w); z = z * (1 - w) + z1 * w
                out = unit(A(p[0], p[1] - .1, 0) + A((1, -1)[i % 2] * .9, 0, 0))            # round him on its own side, never across his face
                p = p + out * .75 * sin(pi * w) * min(1, np.linalg.norm(p1 - p0))
            a.put(b, p, W, tuple(z))
    return run


# ---------------------------------------------------------------- moves
BREATH = arms(hang(1.14, 1.5, 0, ((.21, .14, .46), (-.25, .47, 1.12)), head=(-2, 3)), (2.02, -.90, 6.78), (.50, -.50, -.68), (-.1, -.9, .35), (-1.18, -1.52, 7.98), (.12, -.38, 1), (.35, -1, .1), (1, .6, -.5), (-1, .3, -.7))
m.play('idle', 120, {0: READY, 60: BREATH}, {}, live({0: HOME}), loop=True, step=3)

GO, ON, FIRE, HIT, OFF, ATT = 8, 24, 52, 56, 72, 104
TILT = arms(hang(1.02, 4, -10, ((.20, .25, .50), (-.24, .60, 1.15)), (0, .20)), (1.70, -1.55, 7.30), (.40, -.60, .65), (-.2, -.9, .2), (-1.55, -1.75, 7.90), (-.20, -.45, .85), (.2, -.9, .2), (1, .3, -.5), (-1, .3, -.5))
spin = lambda f: 2 * pi * step_(f, (GO, -.10), (ON, 0), (38, .22), (FIRE, .95), (62, 1.38), (OFF, 1.5), (88, 1.55))
star_ = STAR(spin, lambda f: step_(f, (ON, 0), (46, -.05), (FIRE, -.10), (FIRE + 3, .30), (62, .14), (OFF, .10)))
home_ = lambda i, f, a: HOME(i, f, a, lambda f, i: 0, None)
K = {}
show(K, 'sun', (0, 1), (14, .8), (ON, 1.0), (30, 1.25), (34, 1.05), (40, 1.35), (44, 1.15), (FIRE - 2, 1.75), (OFF, 1.35), (ATT, 1))
show(K, 'fx_wheel', (18, .3), (27, 1.06), (30, 1.0), (FIRE - 1, 1.0), (FIRE + 3, 1.14), (OFF, 1.03), (OFF + 7, 0))
show(K, 'fx_lens', (22, .2), (29, 1.1), (32, 1.0), (FIRE - 3, .85), (FIRE, 1.5), (FIRE + 5, 1.2), (OFF, 1.1), (OFF + 5, 0))
for i in range(3):
    f = 26 + 7 * i; show(K, f'fx_feed{i}', (f, .3, (0, 0, 0)), (f + 4, 1.1, tuple(SD * .30)), (f + 10, .75, tuple(SD * .95)), (f + 12, 0, tuple(SD)))
show(K, 'fx_thread', (FIRE - 6, (.05, 1, .05)), (FIRE - 1, (.5, 1, .5)), (FIRE + 1, (1.35, 1, 1.35)), (FIRE + 8, 1), (OFF - 2, (.9, 1, .9)), (OFF + 3, (.03, 1, .03)))
show(K, 'fx_beam', (FIRE - 1, (.4, .04, .4)), (FIRE + 2, (.9, .55, .9)), (HIT, (1.15, 1, 1.15)), (HIT + 4, (.92, 1, .92)), (HIT + 7, (1.08, 1, 1.08)), (HIT + 10, (.94, 1, .94)), (OFF - 2, (1.02, 1, 1.02)), (OFF + 4, (.03, 1, .03)))
show(K, 'fx_twist', (FIRE, (.6, .3, .6), (0, 0, 0)), (HIT, (1, 1, 1), (0, 0, 0)), (HIT + 8, (1.25, 1, 1.25), (0, 0, 0)), (OFF - 2, (1.5, 1, 1.5), (0, 0, 0)), (OFF + 3, (1.9, 1, 1.9), (0, 0, 0)))
show(K, 'fx_star', (HIT - 1, .25), (HIT + 2, 1.25), (HIT + 6, .85), (HIT + 9, 1.05), (OFF, .85), (OFF + 6, 0))
for i in range(2):
    show(K, f'fx_hit{i}', (HIT + 3 * i, .2), (HIT + 7 + 3 * i, 1.2), (HIT + 12 + 3 * i, 1.6), (HIT + 15 + 3 * i, 0))
show(K, 'fx_seal', (HIT, .2, (0, 0, 0), (0, 0, -40)), (HIT + 6, 1.05, (0, 0, 0), (0, 0, 0)), (OFF + 4, 1.0, (0, 0, 0), (0, 0, 25)), (OFF + 14, (1.25, .05, 1.25), (0, 0, 0), (0, 0, 40)))
for i, (n, d) in enumerate(PLU):
    s_ = 1.25 + .35 * (i % 3); f = HIT + (i % 4) * 2; sw = .25 * (-1) ** i
    show(K, n, (f, .4, (0, 0, 0), (0, 0, 0)), (f + 7, 1.2, tuple(d * s_), (20, 40 * sw, 30)), (f + 17, 1.1, tuple(d * 1.35 * s_ + A(sw, 0, -.15)), (60, 90 * sw, 80)), (f + 28, .9, tuple(d * 1.45 * s_ + A(-sw, 0, -.75)), (95, -60 * sw, 130)), (f + 34, 0, tuple(d * 1.5 * s_ + A(0, 0, -1.1)), (110, 0, 150)))
m.play('attack', ATT, {12: TILT, 24: TILT, 34: GATHER, 40: GATHER, FIRE - 2: DRAWN, FIRE + 2: THRUST, FIRE + 7: BORNE, OFF - 2: BORNE, 88: BREATH}, K,
       live({0: home_, GO: home_, ON: star_, OFF + 2: star_, ATT: home_}, lambda f: 2 * pi * step_(f, (0, 0), (GO, .1), (FIRE, 3.0), (OFF, 4.5), (ATT, 5)), lambda f: 2 * pi * step_(f, (0, 0), (FIRE, 2.2), (ATT, 4)), lag=.9), step=1, hit=HIT)

DEF, GA, GB = 84, 16, 58
FOLD = arms(hang(.62, 8, 0, ((.20, -.70, 1.15), (-.22, -.30, 1.05)), (0, .48), (12, 0), bow=7, toe=(35, 45)), (-.30, -.52, 7.10), (-.70, -.12, .70), (.1, .95, .1), (.32, -.66, 7.00), (.70, -.12, .70), (-.1, .95, .1), (1, -.3, -.5), (-1, -.3, -.5))
SHOCK = arms(hang(.52, 13, 0, ((.20, -.60, 1.20), (-.22, -.20, 1.10)), (0, .66), (18, 0), bow=9, toe=(35, 45)), (-.30, -.42, 6.85), (-.70, -.12, .70), (.1, .95, .1), (.32, -.56, 6.75), (.70, -.12, .70), (-.1, .95, .1), (1, -.3, -.5), (-1, -.3, -.5))
BLOOM = arms(hang(1.25, -6, 0, ((.22, .15, .50), (-.26, .50, 1.15)), head=(-6, 0), bow=-4), (2.35, -.55, 7.90), (.85, -.30, .30), (-.1, -.9, .3), (-2.35, -.55, 7.90), (-.85, -.30, .30), (.1, -.9, .3), (.9, .6, -.6), (-.9, .6, -.6))
bud_ = BUD(lambda f: step_(f, (0, -.9), (GA, 0), (GB, .42), (GB + 14, .10)), lambda f: step_(f, (0, 0), (GA - 5, .25), (GA, 1), (36, 1), (38, .86), (44, 1), (GB, 1), (GB + 9, .1)))
K = {}
show(K, 'sun', (0, 1), (GA, .8), (36, .8), (39, 1.5), (48, .9), (GB + 8, 1.5), (DEF, 1))
for i in range(6):
    n = f'fx_petal{i}'; f = 7 + i % 3 * 2
    show(K, n, (f, (.5, .05, .5), (0, 0, 0), (0, 0, -70)), (GA + 1, (1.06, 1.03, 1.06), (0, 0, 0), (0, 0, 0)), (GA + 5, 1, (0, 0, 0), (0, 0, 2)), (35, 1, (0, 0, 0), (0, 0, 14)), (37, (.93, 1.02, .93), (0, .06, 0), (0, 0, 15)), (43, 1, (0, 0, 0), (0, 0, 19)), (GB, 1, (0, 0, 0), (0, 0, 30)), (GB + 9, (1.75, .12, 1.75), (0, 0, 0), (0, 0, 55)))
for i in range(3):
    f = GA - 5 + 3 * i; s_ = (1, -1, 1)[i]; show(K, f'fx_band{i}', (f, 1.8, (0, 0, .3), (0, 0, 0)), (f + 6, .97, (0, 0, 0), (0, 0, s_ * 40)), (36, 1, (0, 0, 0), (0, 0, s_ * 95)), (38, 1.12, (0, 0, 0), (0, 0, s_ * 100)), (43, 1, (0, 0, 0), (0, 0, s_ * 115)), (GB, 1, (0, 0, 0), (0, 0, s_ * 160)), (GB + 7, 1.8, (0, 0, 0), (0, 0, s_ * 185)))
show(K, 'fx_ping', (35, .2), (38, 1.25), (42, .8), (47, 0)); show(K, 'fx_wave', (36, .2), (41, 1.15), (45, 1.6), (48, 0)); show(K, 'fx_floor', (GA - 2, .3), (GA + 5, 1.0), (GA + 9, 1.2), (GA + 12, 0), (35, 0), (36, .4), (43, 1.1), (48, 1.3), (50, 0))
m.play('defend', DEF, {GA - 2: FOLD, 34: FOLD, 38: SHOCK, 46: FOLD, GB: FOLD, GB + 10: BLOOM, GB + 13: BLOOM}, K,
       live({0: home_, 3: home_, GA: bud_, GB + 4: bud_, DEF: home_}, lambda f: 2 * pi * step_(f, (0, 0), (GA, .8), (36, 1.2), (DEF, 3)), lag=.5), step=1, guard=(GA, GB))

SUM = 90
HIGH = arms(hang(3.4, 6, 0, ((.16, .10, .42), (-.18, .22, .62)), head=(12, 0), bow=5, toe=(62, 64)), (-.30, -1.00, 9.95), (-.70, -.12, .70), (.1, .95, .1), (.32, -1.14, 9.85), (.70, -.12, .70), (-.1, .95, .1), (1, -.3, -.5), (-1, -.3, -.5))
DOWN = arms(hang(1.05, 10, 0, ((.18, .05, .42), (-.20, .30, .80)), head=(12, 0), bow=6, toe=(60, 62)), (-.30, -1.05, 7.50), (-.70, -.12, .70), (.1, .95, .1), (.32, -1.19, 7.40), (.70, -.12, .70), (-.1, .95, .1), (1, -.3, -.5), (-1, -.3, -.5))
GLORY = arms(hang(1.30, -7, 0, ((.22, .05, .45), (-.26, .40, 1.10)), head=(-8, 0), bow=-5), (2.45, -.35, 8.95), (.90, -.10, .55), (-.1, -1, .1), (-2.45, -.35, 8.95), (-.90, -.10, .55), (.1, -1, .1), (.8, .7, -.6), (-.8, .7, -.6))
drop = lambda i, f: 5.0 * (1 - min(1, max(0, f - 1.6 * RANK[i]) / 5.0))
sw_ = SWORDS(drop)
K = {}
show(K, 'sun', (0, .02), (30, .02), (44, .9), (52, 2.0), (62, 1.2), (SUM, 1))
for h in ('halo0', 'halo1'):
    show(K, h, (0, .02), (38, .02), (46, 1.25), (52, 1.0), (SUM, 1))
for i, b in enumerate(WING):
    f = 5 + round(1.6 * RANK[i]); show(K, f'fx_stab{RANK[i]}', (f, .2), (f + 5, 1.1), (f + 9, 1.5), (f + 11, 0))
show(K, 'fx_sign', (13, .15, (0, 0, 0), (0, 0, -60)), (22, 1.03, (0, 0, 0), (0, 0, 0)), (46, 1.0, (0, 0, 0), (0, 0, 0)), (54, 1.35, (0, 0, 0), (0, 0, 20)), (58, 0, (0, 0, 0), (0, 0, 25)))
show(K, 'fx_shaft', (19, (.05, 1, .05)), (25, (1.12, 1, 1.12)), (30, 1), (44, (1.05, 1, 1.05)), (51, (.04, 1, .04)))
show(K, 'fx_glory', (47, .2, (0, 0, 0), (0, 0, 0)), (52, 1.15, (0, 0, .1), (0, 20, 0)), (58, 1.0, (0, 0, .1), (0, 32, 0)), (66, 0, (0, 0, .1), (0, 45, 0))); show(K, 'fx_floor', (49, .3), (56, 1.1), (62, 1.4), (65, 0))
m.play('summon', SUM, {0: HIGH, 20: HIGH, 42: DOWN, 46: DOWN, 53: GLORY, 62: GLORY, SUM: READY}, K,
       live({0: sw_, 46: sw_, 62: HOME, SUM: HOME}, lambda f: 2 * pi * step_(f, (36, 0), (54, 2), (SUM, 3)), robe=lambda f: step_(f, (22, .02), (44, 1), (52, 1.15), (62, 1)), lag=.6), step=1)

CARD = dict(clip='idle', frame=0, yaw=14, pitch=-7, zoom=1.10, shift=(0, .02))
if '--count' in sys.argv:
    t_ = sorted(((sum(len(f_) - 2 for f_ in g.f), g.mat, list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])
    print(sum(x[0] for x in t_), t_[:45]); sys.exit()
for a_ in sys.argv:
    if a_.startswith('--card='):                                         # try another picture: clip,frame,yaw,pitch,zoom,x,y
        c_ = a_[7:].split(',')
        CARD = dict(clip=c_[0], frame=int(c_[1]), yaw=float(c_[2]), pitch=float(c_[3]), zoom=float(c_[4]), shift=(float(c_[5]), float(c_[6])))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', -16, 4), ('body', 165, 8), ('head', 22, 3), ('chest', 10, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=CARD, ao_tint='#141c30', ao=0 if '--draft' in sys.argv else .38, soft=1)
