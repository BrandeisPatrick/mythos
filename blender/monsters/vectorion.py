"""Vectorion, Pilot of the Light Grid: a flyer sealed in a cyan pressure suit with seams of light, a dark glass visor over a breathing mask.
Two wings that are only drawn: panes of light between bright lines. A ring blade round each fist, thrown along the lines of a grid.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape
from forge import _stitch

m = Human('vectorion', 'Vectorion, Pilot of the Light Grid', H=2.9, build='m', deck='Arcade', role='ace', attribute='THUNDER', type='Machine', level=7,
          atk=2800, defense=2200, accent='#35d0f2', range='ranged',
          lore='He flies only where a line has been drawn, and he draws every line himself. '
               'Those who stood on his grid remember the first corner he took, and nothing of the second.')
U = m.U
C0, C1, C2, C3 = '#0b4f78', '#169fd4', '#35d0f2', '#b9f5ff'              # cyan, dark to light
INK, NAVY = '#0b0f20', '#16244c'
VOLT, V0 = '#ffe23a', '#ff9d1a'
SIL, STEEL = '#e8f4fa', '#9fb6c6'
GV, GC = 'glow:' + VOLT, 'glow:' + C2
SIDES = ((1, '.L'), (-1, '.R'))
cm = lambda x, y, z: m.M(A(x, y, z) / 100)
hz = lambda z: m.H - U + (z - 142) / 22.16 * U
three = lambda k0, k1, a=C0, b=C1, c=C2: (lambda q: ramp([(0, a), (.5, b), (1, c)], (q.z - k0) / (k1 - k0)))


def slab(o, th, col, mat='bone', b=.012):
    return extrude(np.asarray(o, float), th, b, 1, 180).paint(col).use(mat)


def line(P, r, col=VOLT, mat=None, sides=8):
    """A straight rod of light with round ends."""
    P, out = np.asarray(P, float), []
    for a, b in zip(P, P[1:]):                                           # extra rings near the corners keep them in place when the picture is rounded
        L = np.linalg.norm(b - a)
        out += [a + (b - a) * k for k in [0] + [x for x in (1.2 * r / L, 4 * r / L, 12 * r / L) if x < .3] + [1 - x for x in (12 * r / L, 4 * r / L, 1.2 * r / L) if x < .3]]
    return tube(np.array(out + [P[-1]]), r, sides, 1, sharp=180).paint(col).use(mat or 'glow:' + col)


def many_(gs):
    g = gs[0].copy()
    for q in gs[1:]:
        g = g + q
    g.sharp = 180
    return g


# ---------------------------------------------------------------- the suit
m.hands(left=140, right=140)
m.suit(INK, lines=False)
for k in (.12, .90):
    m.seam(lambda c, k=k: (c.up - k) * 29, lambda c: c.arm + 2, .014, VOLT, .007, GV)
m.seam(lambda c: (c.th - .90) * 40, lambda c: c.leg + 1, .014, VOLT, .007, GV)

# ---- helmet: a hard dome with a jet's tail fin, a wide dark glass, a breathing mask with two canisters
F = Form(m, _helm_shape(m, keel=.045, muzzle=.035, wide=1.02, brow=.015, top=.56, jaw=.22), 128, 72)
lowg = lambda c: 147.6 - .30 * c.ax + .035 * c.ax ** 2                   # lower and upper edge of the glass
upg = lambda c: 156.6 - .10 * c.ax + .012 * c.ax ** 2
glass = lambda c: lo(c.z - lowg(c), upg(c) - c.z, (1.28 - c.aa) * 9)
F.shell(lambda c: lo(hi(c.z - upg(c), (c.aa - 1.28) * 9), c.z - 140.8 - 1.4 * cos(c.az * 2)), .040, three(143, 165), SIL, mat='bone', trim_r=.011)
F.shell(lambda c: lo(c.z - upg(c) - .2, 158.0 + .95 * np.maximum(4.2 - c.ax, 0) - c.z, (1.18 - c.aa) * 9), .074, (NAVY, '#31508f'), SIL, mat='bone', trim_r=.009)
F.shell(glass, .030, lambda c: ramp([(0, '#0d2a55'), (.45, '#07112b'), (1, '#1f6f9c')], (c.z - 146) / 11), None, mat='gem', relax=5)
F.shell(lambda c: lo(lowg(c) - .3 - c.z, (1.12 - c.aa) * 9 - .30 * np.maximum(147 - c.z, 0), c.z - 139.6 + .22 * c.ax), .062, three(139, 149, NAVY, '#22386e', '#3a5c9a'), SIL, mat='bone', double=True)
F.shell(lambda c: lo(c.ax - 1.7, 4.6 - c.ax + .10 * (c.z - 158), c.z - 159.6 + .55 * c.ax * 0, 40 - c.z + 130), .062, (C2, C3), SIL, mat='bone', trim_r=.007)      # two raised rails over the dome
F.seam(lambda c: c.z - upg(c) - 3.4 - .28 * c.ax, lambda c: lo(c.ax - 5.4, 12 - c.ax, -c.y + 5), .056, VOLT, .009, GV)
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .004 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint(INK).use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(VOLT, x=.185, z=-.045, w=.125, h=.036, slant=.50, lift=.098)
snout = m.HC + A(0, -.52, -.30) * U
m.add(lathe([(0, -.10), (.15, -.10), (.165, -.02), (.150, .05), (.120, .07), (.115, .10), (.085, .115), (0, .115)], 36, 2, 180).scale(U).aim(snout, unit(A(0, -1, -.32)), UP).paint(NAVY).use('bone'), 'head')
for r_, h_ in ((.150, .050), (.118, .100)):
    m.add(ring(r_ * U, .011 * U, 36, 8).aim(snout + unit(A(0, -1, -.32)) * h_ * U, unit(A(0, -1, -.32)), UP).paint(SIL).use('metal'), 'head')
for i in range(-1, 2):
    m.add(line([snout + unit(A(0, -1, -.32)) * .120 * U + A(x, 0, i * .038) * U for x in (-.055, .055)], .010 * U), 'head')
HOSE = []
for q_, n_ in SIDES:
    o = m.HC + A(q_ * .30, -.36, -.34) * U
    d = unit(A(q_ * .80, -.62, -.22))
    m.add(lathe([(0, -.05), (.115, -.05), (.125, .02), (.120, .10), (.100, .125), (0, .125)], 30, 2, 180).scale(U).aim(o, d, UP).grad(C1, C2).use('bone'), 'head')
    m.add(ring(.122 * U, .012 * U, 30, 8).aim(o + d * .045 * U, d, UP).paint(SIL).use('metal'), 'head')
    m.add(lathe([(0, 0), (.060, 0), (.055, .02), (0, .022)], 20, 1, 180).scale(U).aim(o + d * .122 * U, d, UP).paint(VOLT).use(GV), 'head')
    # ribbed hose from the canister to the box on the chest
    P = spline(np.array([o + A(q_ * .02, .0, -.08) * U, o + A(q_ * .12, -.10, -.34) * U, cm(q_ * 11.0, -21, 131), cm(q_ * 8.6, -19.5, 123)]), 10)
    t = np.linspace(0, 1, len(P))
    r_ = U * (.058 + .012 * np.cos(np.linspace(0, 2 * pi * 13, 130)))
    P = np.stack([np.interp(np.linspace(0, 1, 130), t, P[:, k]) for k in range(3)], 1)
    g = tube(P, r_, 12, 1, sharp=180)
    tt = np.clip(np.concatenate([np.repeat(np.linspace(0, 1, 136), 12), [0, 1]]), 0, 1)[:len(g.v)]
    kd = KDTree(130)
    for i, p in enumerate(P):
        kd.insert(p, i)
    kd.balance()
    u = np.array([kd.find(p)[1] / 129 for p in g.v])
    g.col[:, :3] = ramp([(0, INK), (.8, '#24305a'), (1, '#4a5c92')], .5 + .5 * np.cos(u * 2 * pi * 13))
    g.w = ('map', {'head': 1 - smoothstep(u, .05, .8), 'chest': smoothstep(u, .05, .8)}, 0)
    m.add(g.use('skin'))
    # ear housings and swept fins
    e = m.HC + A(q_ * .46, .02, .02) * U
    en = unit(A(q_, -.05, .05))
    m.add(lathe([(0, 0), (.21, 0), (.225, .04), (.18, .085), (.10, .10), (0, .10)], 36, 2, 180).scale(U).aim(e - en * .03 * U, en, UP).paint(SIL).use('bone'), 'head')
    m.add(ring(.150 * U, .012 * U, 36, 8).aim(e + en * .062 * U, en, UP).paint(VOLT).use(GV), 'head')
    for k, (up1, L, wd) in enumerate(((.20, 1.30, .34), (-.16, .95, .28))):
        g = petal(e + A(0, .04, .05 - .12 * k) * U, unit(A(q_ * .20, 1, up1)), unit(A(q_, .06, .1)), L * U, wd * U, -6, bud(14, .85, .75, .35), .040 * U, -.08, 16, 8, .012)
        m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], NAVY, SIL, .12, VOLT if k == 0 else None, .05).use('bone'), 'head')
# the tail fin over the crown
o = m.HC + A(0, -.16, .52) * U
fin = slab([(-.30, -.12), (.10, .06), (.95, .34), (1.22, .30), (1.12, .10), (.62, -.24), (.30, -.42), (.05, -.30)], .085, C1, 'bone', .030)
fin.v = np.column_stack([fin.v[:, 1], fin.v[:, 0], fin.v[:, 2]]); fin.f = [q[::-1] for q in fin.f]
m.add(fin.scale(U).move(*o).grad(C0, C2), 'head')
m.add(line([o + A(0, y, z) * U for y, z in ((-.28, -.095), (.10, .085), (.95, .370), (1.20, .325))], .020 * U), 'head')

# ---- collar and trunk
m.gorget((NAVY, C0), 3, high=140.4, point=4.4, trim=SIL)
bust = lambda c: 131.0 - c.z - .14 * np.maximum(c.ax - 9, 0) ** 1.3
vee = lambda c: np.maximum(11 - c.ax, 0) * (c.y < 2)
m.shell(lambda c: lo(c.z - 95 + .4 * vee(c), bust(c), c.trunk + 1), .020, lambda c: ramp([(0, INK), (1, NAVY)], (c.z - 95) / 34), SIL, mat='bone')
m.shell(lambda c: lo(bust(c) - 1.2, c.z - 111.5 + .60 * vee(c), 17.5 - c.ax, c.trunk + 1), .048, three(106, 131), SIL, mat='bone', double=True, relax=14)
m.shell(lambda c: lo(bust(c) - 1.0, c.z - 119.5 + 1.15 * np.maximum(9.5 - c.ax, 0) - .55 * np.maximum(c.ax - 9.5, 0), 15.5 - c.ax, -c.y + 2), .080, (NAVY, '#31508f'), SIL, mat='bone', relax=10)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (96.0 + 4.8 * k) + .26 * vee(c), (102.2 + 4.8 * k) - c.z - .26 * vee(c), c.trunk + 2), .036 + .006 * k,
            lambda c: ramp([(0, C0), (1, C1)], .5 - c.y / 30), SIL, mat='bone', trim_r=.007, relax=6)
for z, x in ((112.5, 12.5), (109.0, 11.0)):                              # seams of light that run to the sides
    m.draw([(x * q, z - 6.2 + 7.0 * q ** 1.3) for q in (.12, .3, .5, .7, .85, 1)], off=.066, r=.010, col=VOLT, mirror=True, mat=GV)
# his sign: three nested triangles, their point down
a = m.spot(0, 119.5)
p0, n0 = a[0] + a[1] * .105 * U, unit(a[1] * [0, 1, .4])
tri2 = lambda r: [(r * sin(t), -r * cos(t)) for t in (0, 2 * pi / 3, 4 * pi / 3)]
W_ = lambda g: (setattr(g, 'w', ('map', {'chest': np.ones(len(g.v))}, 0)), m.add(g))
sx, sz = A(1, 0, 0), unit(np.cross(A(1, 0, 0), n0) * -1); sz = sz if sz[2] > 0 else -sz
W_(slab(tri2(.33), .05, INK, 'bone', .03).scale(U).aim(p0, sz, n0))
for r_, c_ in ((.29, VOLT), (.18, C3)):
    q = [p0 + n0 * .035 * U + (sx * x + sz * z) * U for x, z in tri2(r_)]
    for i in range(3):
        W_(line([q[i], q[(i + 1) % 3]], .013 * U, c_, GV if c_ == VOLT else GC))
for q_, n_ in SIDES:                                                     # sockets of the hoses
    c = cm(q_ * 8.6, -17.5, 122.6)
    d = unit(A(q_ * .15, -.55, .85))
    m.add(lathe([(0, -.10), (.105, -.10), (.112, .0), (.09, .06), (0, .06)], 28, 2, 180).scale(U).aim(c, d, FRONT).paint(NAVY).use('bone'), 'chest')
    m.add(ring(.108 * U, .013 * U, 28, 8).aim(c + d * .01 * U, d, FRONT).paint(SIL).use('metal'), 'chest')

# ---- arms and legs
m.shell(lambda c: lo((c.up - .40) * 29, (.84 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, C2), (1, C0)], c.up), SIL, mat='bone')
m.shell(lambda c: lo((c.fo - .08) * 24, (1.03 - c.fo) * 24, c.arm), .036, lambda c: ramp([(0, C2), (1, C0)], c.fo), SIL, mat='bone', double=True, lift=lambda c: .070 * smoothstep(c.fo, .60, .05))
m.shell(lambda c: lo((c.fo - .16) * 24, (.95 - c.fo) * 24, c.arm, 3.0 - np.abs(c.y - 1) * (.6 + .5 * c.fo)), .105, (SIL, '#ffffff'), SIL, mat='bone', trim_r=.008)
m.shell(lambda c: lo((c.th - .16) * 40 + 6 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 6, (.80 - c.th) * 40, c.leg + 3), .034, lambda c: ramp([(0, C2), (1, C0)], c.th), SIL, mat='bone', double=True)
m.shoes(C1, INK, shaft=.26, trim=SIL)
m.shell(lambda c: lo((c.sh - .05) * 37 + 6 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.90 - c.sh) * 37, c.leg), .050, lambda c: ramp([(0, C2), (1, C0)], c.sh), SIL, mat='bone', double=True, lift=lambda c: .035 * smoothstep(c.sh, .5, .15))
for q_, n_ in SIDES:
    o = m.limb('shin' + n_, np.array([.10]), np.array([0.]), np.array([.07 * U]))[0]
    m.add(tone(petal(o - UP * .34 * U, UP, FRONT, .92 * U, .44 * U, -14, bud(13, .7, .60, .42), .036 * U, -.26, 14, 24, .022), [(0, C0), (.6, C1), (1, C2)], NAVY, SIL, .13, VOLT, .06).use('bone'), 'shin' + n_)
    # thighs: a dark guard over the plate, a drawn seam on each side
    o = m.limb('thigh' + n_, np.array([.16]), np.array([.15]), np.array([.050 * U]))[0]
    e = m.limb('thigh' + n_, np.array([.86]), np.array([.05]), np.array([.10 * U]))[0]
    m.add(tone(petal(o, e - o, FRONT + A(q_ * .15, 0, 0), np.linalg.norm(e - o), .60 * U, 8, bud(14, .75, .40, .70), .036 * U, -.30, 16, 0, .024), [(0, NAVY), (1, '#31508f')], INK, SIL, .11, VOLT, .045).use('bone'), 'thigh' + n_)
    for a0 in (1.15, -1.15):
        P = m.limb('thigh' + n_, np.linspace(.30, .74, 5), a0 + np.linspace(0, -.35 * np.sign(a0), 5), np.full(5, .048 * U))
        m.add(line([P[0], P[2], P[4]], .012 * U), 'thigh' + n_)
    for k in (.42, .60, .78):                                            # three marks of light up the shin
        c = m.limb('shin' + n_, np.array([k, k]), np.array([-.42, .42]), np.array([.066 * U] * 2))
        mid = m.limb('shin' + n_, np.array([k + .05]), np.array([0.]), np.array([.072 * U]))
        m.add(line([c[0], mid[0], c[1]], .011 * U), 'shin' + n_)
    o = m.limb('shin' + n_, np.array([.36]), np.array([pi * .72]), np.array([.05 * U]))[0]    # fins on the calves
    r_ = unit(A(q_ * .75, 1, 0))
    m.add(tone(petal(o, unit(r_ * .7 + UP), r_, .80 * U, .30 * U, -14, bud(12, .85, .7, .4), .034 * U, -.1, 14, 10, .012), [(0, C0), (1, C2)], NAVY, SIL, .13).use('bone'), 'shin' + n_)
    # shoulders: three swept delta plates, one above the other, each longer
    m.pauldron(q_, .42, (INK, NAVY), 2, SIL)
    c = m.P['shoulder'] * [q_, 1, 1]
    for k, (L, W, z, up1, back) in enumerate(((.95, .84, .02, -.34, .06), (1.12, .94, .13, -.10, .16), (1.32, .98, .25, .16, .28))):
        d = unit(A(q_, back, up1))
        nr = unit(np.cross(A(0, -1, 0), d) * -q_); nr = nr if nr[2] > 0 else -nr
        g = petal(c - d * .34 * U + UP * z * U, d, nr, L * U, W * U, 30 - 10 * k, bud(16, .70, .48, .62), .046 * U, -.14, 18, 14, .030)
        m.add(tone(g, [(0, C0), (.5, C1), (1, C2)], NAVY, SIL, .10, VOLT if k == 2 else None, .035).use('bone'), 'upper' + n_)
    m.jewel((c + A(q_ * .06, -.24, .34) * U, unit(A(q_ * .3, -.8, .7)), None), .070, VOLT, SIL, bone='upper' + n_)

# ---- pointed coat tails with drawn lines, a tabard, a belt
PEAK = (.95, 1.60, 2.30)
m.skirt(101, 3.75, 1.05, gap=2.1, pleats=5, col=(C0, C1), inside=NAVY, trim=SIL, off=.07, deep=.04, nb=12, seg=112,
        hem=lambda a: .62 + .40 * float(smoothstep(abs(a), 1.0, 2.7)) - .13 * abs(sin((abs(a) - 1.05) * 1.5)))
for a_, L, W in ((0, 2.35, .58), (pi, 3.65, .92)):
    i = len(m.parts)
    m.panel(a_, 99.5 if a_ == 0 else 100.5, L, W, (INK, NAVY), SIL, off=.14 if a_ == 0 else .17, flare=.18 if a_ == 0 else 1.15, tip=.95)
    g = m.parts[i]
    mid = lambda r: (g.v[r * 18 + 4] + g.v[r * 18 + 5]) / 2
    for r0, r1 in ((2, 6), (5, 9), (8, 12), (11, 15)):                   # arrows down the cloth
        T = unit(mid(r1) - mid(r0)); sd = unit(g.v[r0 * 18] - g.v[r0 * 18 + 9]); nr = np.cross(T, sd)
        nr = nr if nr @ A(sin(a_), -cos(a_), 0) > 0 else -nr
        hw = np.linalg.norm(g.v[r0 * 18] - g.v[r0 * 18 + 9]) * .33
        q = [mid(r0) + sd * hw + nr * .020 * U, (mid(r0 + 2) + nr * .032 * U), mid(r0) - sd * hw + nr * .020 * U]
        e = line(q, .013 * U)
        e.w = ('map', {b: np.full(len(e.v), float(v[r0 * 18 + 4])) for b, v in g.w[1].items()}, 0)
        m.add(e)
for aa, L in ((-.95, 1.05), (.95, 1.05), (-1.75, 1.25), (1.75, 1.25)):
    o = m.torso(np.array([aa]), 101.8, np.array([.13 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .42, r_, L * U, .66 * U, 8, bud(13, .75, .42, .75), .034 * U, -.18, 14, 8, .016), [(0, C1), (.5, C2), (1, C2)], C0, SIL, .10, VOLT, .035).use('bone'), b)
m.belt(101.6, .11, .070, INK, SIL, tilt=0, thick=.034)
f_ = m.torso(np.zeros(1), 101.6, np.array([.145 * U]))[0]
m.jewel((f_, FRONT, None), .110, VOLT, SIL, rays=0, bone='hips')

# ---- the pack: a spine with a round reactor and two engines, from which the wings are drawn
b0 = m.spot(0, 122, True)
BK = b0[0] + A(0, .10, 0) * U
m.add(slab([(-.30, .52), (.30, .52), (.42, .30), (.24, -.62), (.10, -.80), (-.10, -.80), (-.24, -.62), (-.42, .30)], .24, NAVY, 'bone', .05).scale(U).aim(BK, UP, A(0, 1, 0)), 'chest')
m.add(slab([(-.20, .44), (.20, .44), (.29, .26), (.15, -.50), (-.15, -.50), (-.29, .26)], .12, C1, 'bone', .04).scale(U).aim(BK + A(0, .10, 0) * U, UP, A(0, 1, 0)).grad(C0, C2), 'chest')
rc = BK + A(0, .175, .12) * U
m.add(lathe([(0, 0), (.185, 0), (.20, .03), (.165, .06), (.145, .045), (0, .045)], 40, 2, 180).scale(U).aim(rc - A(0, .01, 0) * U, A(0, 1, 0), UP).paint(SIL).use('metal'), 'chest')
m.add(lathe([(0, .0), (.140, .0), (.12, .035), (0, .055)], 32, 2, 180).scale(U).aim(rc + A(0, .03, 0) * U, A(0, 1, 0), UP).paint(VOLT).use(GV), 'chest')
for i in range(4):
    m.add(line([BK + A(x, .172 + .01 * (3 - i) * 0, -.16 - .10 * i) * U for x in (-.10 + .012 * i, .10 - .012 * i)], .014 * U), 'chest')
ROOT = {}
for q_, n_ in SIDES:
    e = BK + A(q_ * .44, .12, .06) * U
    d = unit(A(q_ * .22, .30, -1))
    m.add(lathe([(0, -.42), (.10, -.42), (.17, -.30), (.185, -.05), (.17, .22), (.13, .38), (.10, .38), (.105, .28), (0, .22)], 36, 2, 180).scale(U).aim(e, d, FRONT).grad(C2, C0).use('bone'), 'chest')
    for h_, r_ in ((-.05, .188), (.22, .172), (.375, .118)):
        m.add(ring(r_ * U, .013 * U, 36, 8).aim(e + d * h_ * U, d, FRONT).paint(SIL).use('metal'), 'chest')
    m.add(lathe([(0, .0), (.095, .0), (0, .10)], 24, 1, 180).scale(U).aim(e + d * .27 * U, d, FRONT).paint(VOLT).use(GV), 'chest')
    ROOT[q_] = BK + A(q_ * .40, .20, .22) * U

m._dress()
for f in m._forms:
    f._dress()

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
    if g.mat in ('skin', 'bone', 'metal'):
        lighten(g, dict(skin=.40, bone=.80, metal=.75)[g.mat])

# ---------------------------------------------------------------- wings: panes of light between bright lines, always shown
PANES = [((0, 0, .10), (3.55, .85, 2.25), (1.75, .55, -1.05)), ((.02, .02, -.16), (2.45, .62, -1.45), (.95, .42, -2.55)), ((.0, .02, .34), (1.55, .60, 2.95), (2.05, .50, 1.62))]
WING = []


def pane(P, c, a, n=7):
    """A triangle of light, stronger towards its root corner and its rim."""
    P = np.asarray(P, float)
    v, f, col = [], [], []
    ix = {}
    for i in range(n + 1):
        for j in range(n + 1 - i):
            u = np.array([1 - (i + j) / n, i / n, j / n])
            ix[i, j] = len(v)
            v.append(u @ P)
            k = max(u[0] ** 1.5, (1 - 3 * u.min()) ** 3 * .75)
            col.append((*ramp([(0, c[0]), (.6, c[1]), (1, c[2])], k), a[0] + (a[1] - a[0]) * k))
    for i in range(n):
        for j in range(n - i):
            f.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]))
            if i + j < n - 1:
                f.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
    return Geo(np.array(v), f, np.array(col), 'fx', 180)


def frame_(P, r, col=VOLT, nest=(1.0, .62), cols=None):
    """The drawn lines of a triangle: its rim and smaller copies inside."""
    P = np.asarray(P, float)
    c = P.mean(0)
    out = []
    for i, k in enumerate(nest):
        q = c + (P - c) * k
        cc = (cols or (VOLT, C3, C3))[i]
        out += [line([q[a], q[(a + 1) % 3]], r * (1 if i == 0 else .55), cc) for a in range(3)]
    return out


for q_, n_ in SIDES:
    for i, P in enumerate(PANES):
        P = [ROOT[q_] + A(q_ * x, y, z) * U for x, y, z in P]
        ctr = np.mean(P, 0)
        b = m.bone(f'fx_wing{i}{n_}', ROOT[q_], ROOT[q_] + unit(ctr - ROOT[q_]) * .5 * U, 'chest')
        WING.append((b, q_, i))
        m.add(pane(P, ('#1b9fe0', '#58dcff', '#e4fcff'), (.34, .72)), b)
        for g in frame_(P, .026 * U):
            m.add(g, b)

# ---------------------------------------------------------------- ring blades
DISC, RD = {}, .76 * U
for q_, n_ in SIDES:
    g_, ax, pn = m.grip[q_]
    nm = unit(np.cross(ax, pn)); fd = unit(m.P['wrist'] * [q_, 1, 1] - m.P['elbow'] * [q_, 1, 1]); nm = nm if nm @ fd > 0 else -nm
    b = m.bone('disc' + n_, g_, g_ + nm * .4 * U, 'hand' + n_)
    DISC[n_] = (b, g_, nm, ax)
    n = 144                                                              # a flat ring whose rim runs out into three swept points
    t = np.linspace(0, 2 * pi, n, endpoint=False)
    saw = ((t / (2 * pi) * 3) % 1)
    out = RD * (1.0 + .34 * np.where(saw < .80, (saw / .80) ** 2.2, np.maximum(1 - (saw - .80) / .20, 0) ** 1.6))
    sk = .10 * np.where(saw < .80, (saw / .80) ** 2.2, 1 - (saw - .80) / .20)   # the points lean into the spin
    row = lambda r_, h_, e=0.0: np.stack([r_ * cos(t + sk * e), r_ * sin(t + sk * e), np.full(n, h_)], 1)
    inn = RD * .80
    lay = [(inn, -.026, 0), (inn, .026, 0), (inn * 1.03, .040, 0), (RD * .93, .042, 0), (RD * .96, .030, .3), (out * .90, .022, .8), (out, .003, 1), (out, -.003, 1), (out * .90, -.022, .8), (RD * .96, -.030, .3), (RD * .93, -.042, 0), (inn * 1.03, -.040, 0)]
    R_ = [row(np.maximum(r_, RD * .93 if i in (4, 5, 6, 7, 8, 9) else 0), h_ * U, e) for i, (r_, h_, e) in enumerate(lay)]
    v = np.vstack(R_); f = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % 12) * n + (j + 1) % n, ((i + 1) % 12) * n + j) for i in range(12) for j in range(n)]
    blade = Geo(v, f, mat='bone', sharp=180)
    if (blade.normals()[:n] * v[:n]).sum() > 0:
        blade.f = [q[::-1] for q in blade.f]
    cc = [C0, C0, C1, C1, C2, C3, '#ffffff', '#ffffff', C3, C2, C1, C1]
    blade.col[:, :3] = np.vstack([np.tile(rgb(c), (n, 1)) for c in cc])
    m.add(blade.aim(g_, nm, ax), b)
    for s_ in (1, -1):
        m.add(ring(RD * .87, .016 * U, 72, 8).move(0, 0, s_ * .044 * U).aim(g_, nm, ax).paint(VOLT).use(GV), b)
    m.add(rod(np.array([g_ - ax * .61 * U, g_ + ax * .61 * U]), .040 * U, res=1).paint(INK).use('skin'), b)
    for s_ in (1, -1):
        m.add(ring(.045 * U, .014 * U, 20, 8).aim(g_ + ax * s_ * .26 * U, ax, nm).paint(SIL).use('metal'), b)

# ---------------------------------------------------------------- posture
def arms(p, L, La, Lp, R, Ra, Rp, lpole=None, rpole=None):
    """Both ring blades by their grips: place, direction of the grip, where the palm looks."""
    m.hold(p, 1, L, La, Lp, lpole); m.hold(p, -1, R, Ra, Rp, rpole)
    return p


READY = arms(m.stand(-1, 6, 1.35, -6), A(.62, -.78, 1.72), (.2, -.25, 1), (-1, .2, 0), A(-.86, -.30, 1.28), (.1, -.5, 1), (1, .1, 0), (.9, .4, -.7), (-.8, .7, -.5))
m.stance(READY)

BREATH = arms(m.stand(-1, 8, 1.35, -4), A(.63, -.80, 1.76), (.2, -.25, 1), (-1, .2, 0), A(-.87, -.31, 1.31), (.1, -.5, 1), (1, .1, 0), (.9, .4, -.7), (-.8, .7, -.5))
BREATH['hips']['loc'] = (-.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.5, -5, -5)
# attack: he bows and strikes the grid into the floor, crosses the blades, flings them, reads the lines with open arms, catches
DRAW = arms(m.fight(1, .75, 1.25, 18, 26, (0, -.10)), A(.42, -1.02, .86), (.5, -.6, .5), (-.7, 0, -.7), A(-.42, -.96, .90), (-.5, -.6, .5), (.7, 0, -.7), (1, .4, -.2), (-1, .4, -.2))
CROSS = arms(m.fight(1, .45, 1.2, 10, -2, (0, .10)), A(-.34, -.72, 1.86), (.1, 0, 1), (0, 1, 0), A(.34, -.86, 1.66), (-.1, 0, 1), (0, 1, 0), (.9, -.2, -.7), (-.9, -.2, -.7))
FLING = arms(m.fight(1, .70, 1.4, 4, 16, (0, -.25)), A(.80, -1.18, 1.62), (0, -.3, 1), (-1, 0, 0), A(-.80, -1.18, 1.62), (0, -.3, 1), (1, 0, 0), (1, .2, -.5), (-1, .2, -.5))
READ = arms(m.fight(1, .42, 1.3, 6, 2, (0, -.12)), A(1.02, -.62, 1.98), (0, -.3, 1), (-1, -.2, 0), A(-1.02, -.62, 1.98), (0, -.3, 1), (1, -.2, 0), (.6, .5, -.8), (-.6, .5, -.8))
SHUT = arms(m.fight(-1, .40, 1.0, 10, 8, (0, .15)), A(.20, -.74, 1.98), (-.45, 0, 1), (0, 1, 0), A(-.20, -.88, 1.66), (.45, 0, 1), (0, 1, 0), (.9, -.1, -.8), (-.9, -.1, -.8))


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def bar(p, q, w, c, al=1.0, z=None):
    """A flat strip of light on the floor from p to q, brighter in the middle."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    d = unit(q - p); s_ = np.cross(UP, d) * w / 2
    p, q = p - d * w / 2, q + d * w / 2
    v = [p + s_, p, p - s_, q + s_, q, q - s_]
    col = [(*rgb(c), al * .55), (*mix(c, '#ffffff', .6), al), (*rgb(c), al * .55)] * 2
    return Geo(np.array(v), [(0, 1, 4, 3), (1, 2, 5, 4)], np.array(col), 'fx', 180)


HIT, ATT = 36, 74
GS, Y0, Y1 = .80, -1.0, -7.4
AT = A(0, -6.2, 1.35)
fxb('fx_long', A(0, Y0, .02), FRONT, 1.0)
for i in range(-2, 3):
    m.add(bar((i * GS, Y0, .020), (i * GS, Y1, .020), .045, C2, .95), 'fx_long')
CROSSL = [fxb(f'fx_cross{i}', A(0, Y0 - GS * i, .024), A(1, 0, 0)) for i in range(9)]
for i, n in enumerate(CROSSL):
    m.add(bar((-2 * GS, Y0 - GS * i, .024), (2 * GS, Y0 - GS * i, .024), .045, C2, .95), n)
yy = lambda k: Y0 - GS * k
TRACK = {'.L': [(2, 0), (2, 2), (-1, 2), (-1, 4), (1, 4), (1, 6.5), (0, 6.5)], '.R': [(-2, 0), (-2, 1), (0, 1), (0, 3), (-2, 3), (-2, 5), (0, 5), (0, 6.5)]}
FLY0, FLY1 = 21, HIT
ROUTE = {}
for n_, w in TRACK.items():
    P = np.array([(x * GS, yy(k), .62) for x, k in w]); P[-1, 2] = AT[2]; P[-2, 2] = .95
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    ROUTE[n_] = (P, FLY0 + 2 + (FLY1 - FLY0 - 2) * d)
    for i in range(len(P) - 1):
        a_, b_ = P[i] * [1, 1, 0] + A(0, 0, .035), P[i + 1] * [1, 1, 0] + A(0, 0, .035)
        n = fxb(f'fx_path{i}{n_}', a_, b_ - a_)
        m.add(bar(a_, b_, .13, VOLT if n_ == '.L' else '#ffffff', 1.0), n)

# the hit: a bolt runs down, triangles open one out of the other, drawn shards fly
fxb('fx_star', AT); m.add(star(1.7, 6, .13, '#ffffff', VOLT).aim(AT, (0, .85, .53), UP), 'fx_star')
for i in range(3):
    n = fxb(f'fx_tri{i}', AT)
    P = [AT + (A(1, 0, 0) * x + unit(A(0, -.53, .85)) * z) * (1.0 + .10 * i) for x, z in tri2(1.0 * (-1 if i == 1 else 1))]
    for g in frame_(P, .035 - .006 * i, nest=(1.0,), cols=((VOLT, C2, '#ffffff')[i],)):
        m.add(g, n)
    if i == 0:
        m.add(pane(P, ('#fff6b0', VOLT, '#ffffff'), (.25, .80)), n)
for j in range(2):
    n = fxb(f'fx_bolt{j}', A(0, AT[1], .04), UP, 1.0)
    zz = [(0, 5.0), (.42, 3.55), (.06, 3.62), (.50, 2.15), (.12, 2.22), (0, .04)]      # a drawn flash, turned so that both sides of the table see it flat
    left = [(-.30, 4.9), (.02, 3.20), (-.34, 3.28), (.02, 1.80), (-.30, 1.88)]
    o = np.array(zz + left[::-1]) * [1 if j == 0 else -1, 1]
    for k_, c, dy in ((1.0, VOLT, 0), (.55, '#ffffff', .03)):
        q = o.copy(); m_ = np.interp(q[:, 1], [.04, 1.8, 2.2, 3.2, 3.6, 5.0], [0, .10, .12, .04, .06, -.14]) * (1 if j == 0 else -1)
        q[:, 0] = m_ + (q[:, 0] - m_) * k_
        for sd in (1, -1):
            v = A(0, AT[1], 0) + np.outer(q[:, 0], A(.707, .707, 0)) + np.outer(q[:, 1], UP) + A(.707, -.707, 0) * dy * sd
            f = [(0, 1, 9, 10), (1, 2, 8, 9), (2, 3, 7, 8), (3, 4, 6, 7), (4, 5, 6)]
            if k_ < 1 or sd > 0:
                m.add(fxg(Geo(v, f, sharp=180), c, .95), n)
for i, (r_, c) in enumerate(((1.0, VOLT), (.72, C2))):
    n = fxb(f'fx_floor{i}', AT * [1, 1, 0] + A(0, 0, .05))
    q = [AT * [1, 1, 0] + A(x, y, .05 + .01 * i) for x, y in tri2(r_)]
    for k in range(3):
        m.add(bar(q[k], q[(k + 1) % 3], .10, c), n)
SHARD = []
for i in range(12):
    d = unit(A(cos(2.4 * i), sin(2.4 * i) * .8, .30 + .5 * ((i * 7) % 5) / 5))
    n = fxb(f'fx_shard{i}', AT)
    g = slab(tri2((.15, .10, .12)[i % 3]), .045, (C2, VOLT, C3)[i % 3], 'bone', .012)
    m.add(g.move(*AT), n)
    SHARD.append((n, d))

# the guard: a closed crystal
CZ, CR, CT, CB = 1.55, 1.42, 4.05, .85
ang = [2 * pi * i / 6 + pi / 6 for i in range(6)]
eq = [A(CR * sin(t), -.08 - CR * .86 * cos(t), CZ) for t in ang]
ft = [A(CB * sin(t), -.08 - CB * .86 * cos(t), .04) for t in ang]
top = A(0, -.08, CT)
fxb('fx_cap', A(0, -.08, CT), -UP); fxb('fx_cup', A(0, -.08, .04), UP); fxb('fx_belt', A(0, -.08, CZ))
ICE_ = ('#1b9fe0', '#58dcff', '#e4fcff')
for i in range(6):
    j = (i + 1) % 6
    al = (.16, .50) if i % 2 else (.10, .34)
    m.add(pane([top, eq[i], eq[j]], ICE_, al, 6), 'fx_cap')
    m.add(pane([ft[i], eq[i], eq[j]], ICE_, al, 4), 'fx_cup'); m.add(pane([ft[i], eq[j], ft[j]], ICE_, al, 4), 'fx_cup')
    m.add(line([top, eq[i]], .026, C3, GC), 'fx_cap'); m.add(line([eq[i], ft[i]], .022, C3, GC), 'fx_cup')
    m.add(line([eq[i], eq[j]], .036, VOLT), 'fx_belt'); m.add(line([ft[i], ft[j]], .018, C3, GC), 'fx_cup')


# ---------------------------------------------------------------- moves
def wings(K, t):
    """Keys of the six panes: {frame: (sweep forward, lift, size)}; the lower and upper panes follow a little less."""
    for f, (sw, up, sc) in t.items():
        for b, q_, i in WING:
            k = (1, .85, 1.1)[i]
            K.setdefault(f, {})[b] = dict(rot=(0, -q_ * up * (1, .6, 1.2)[i], -q_ * sw * k), scale=max(sc, HIDDEN))
    return K


def smooth(f, a, b):
    return float(smoothstep(f, a, b))


def fly(a, f):
    """Between throw and catch the ring blades follow the lines of the grid, lying flat, and take every corner at full speed."""
    for q_, n_ in SIDES:
        b, g_, nm, ax = DISC[n_]
        if FLY0 < f < 60:
            hand, Wh = a.at('hand' + n_, g_), a.d('hand' + n_).to_quaternion()
            P, t = ROUTE[n_]
            p = Vector([np.interp(f, t, P[:, k]) for k in range(3)])
            back = smooth(f, 47, 60)
            if f > HIT:                                                  # they circle the target, then come home
                w = (f - HIT) * .55 + (0 if q_ > 0 else pi)
                R_ = 1.0 * smooth(f, HIT, HIT + 5)
                p = Vector(AT + A(R_ * sin(w), R_ * cos(w), .1))
            u = max(1 - smooth(f, FLY0, FLY0 + 2.5), back)
            pos = p.lerp(hand, u) + Vector((q_ * .9, 0, .5)) * math.sin(pi * back) * (f > 47)
            flat_ = Quaternion((0, 0, 1), q_ * f * .75) @ Vector(nm).rotation_difference(Vector(UP))
            a.put(b, pos, flat_.slerp(Wh, max(0, u * 1.6 - .6)))


m.play('idle', 90, {0: READY, 45: BREATH}, wings(m.blink({}, 30, 72), {0: (0, 0, 1), 30: (6, 3, 1), 62: (-5, -3, 1.0), 90: (0, 0, 1)}), loop=True, step=3)

K = wings(m.blink({}, 66), {0: (0, 0, 1), 9: (34, -14, .92), 16: (30, 10, 1.0), 22: (4, 12, 1.10), 34: (10, 8, 1.06), 50: (10, 6, 1.04), 62: (8, 0, 1), ATT: (0, 0, 1)})
show(K, 'fx_long', (8, (1, .02, 1)), (17, (1, 1, 1)), (62, (1, 1, 1)), (68, (.02, 1, 1)))
for i, n in enumerate(CROSSL):
    show(K, n, (9 + i, (1, .02, 1)), (12 + i, (1, 1, 1)), (61 - i // 2, (1, 1, 1)), (67 - i // 2, (1, .02, 1)))
for n_, (P, t) in ROUTE.items():
    for i in range(len(P) - 1):
        show(K, f'fx_path{i}{n_}', (t[i], (1, .02, 1)), (t[i + 1], (1, 1, 1)), (45 + i, (1, 1, 1)), (50 + i, (.02, 1, 1)))
K = {f: v for f, v in K.items()}
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 9, 0))
show(K, 'fx_bolt0', (HIT - 1, (1, .6, 1)), (HIT, (1, 1, 1)), (HIT + 3, (1.2, 1, 1.2)), (HIT + 5, (.05, 1, .05)))
show(K, 'fx_bolt1', (HIT + 4, (.6, 1, .6)), (HIT + 6, (1.1, 1, 1.1)), (HIT + 10, (.05, 1, .05)))
for i in range(3):
    show(K, f'fx_tri{i}', (HIT + 2 * i, .15, (0, 0, 0), (0, 0, 0)), (HIT + 5 + 2 * i, 1.0 + .28 * i, (0, 0, 0), (0, 0, 0)), (HIT + 11 + 2 * i, 1.15 + .35 * i), (HIT + 15 + 2 * i, 0))
for i in range(2):
    show(K, f'fx_floor{i}', (HIT + 2 * i, .2, (0, 0, 0), (0, 0, 0)), (HIT + 7 + 2 * i, 1.7, (0, 0, 0), (0, 0, 60)), (HIT + 13 + 2 * i, 2.0, (0, 0, 0), (0, 0, 80)), (HIT + 16 + 2 * i, 0))
for i, (n, d) in enumerate(SHARD):
    q = d * (1.1 + .5 * (i % 3))
    show(K, n, (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.2, tuple(q * .75), (60, 40 * i, 90)), (HIT + 12, 1, tuple(q * 1.1 - A(0, 0, .25)), (90, 40 * i, 180)), (HIT + 20, 0, tuple(q * 1.25 - A(0, 0, 1.0)), (180, 40 * i, 200)))
m.play('attack', ATT, {9: DRAW, 12: DRAW, 18: CROSS, 22: FLING, 26: FLING, 34: READ, 50: READ, 60: READ}, K, fly, step=1, hit=HIT)

DEF, GA, GB = 66, 15, 48
K = wings(m.blink({}, 30, shut=.35), {0: (0, 0, 1), 6: (-14, 8, 1.08), 12: (78, -8, .80), GA + 1: (104, -12, .45), GA + 3: (110, -12, .04), GB + 1: (110, -12, .04), GB + 6: (70, -4, .7), GB + 12: (-8, 6, 1.06), DEF: (0, 0, 1)})
show(K, 'fx_cap', (9, .05, (0, 0, 1.2)), (GA, 1.04, (0, 0, 0)), (GA + 3, 1.0), (30, 1.0), (33, 1.05), (36, 1.0), (GB, 1.0, (0, 0, 0)), (GB + 6, .05, (0, 0, 1.0)))
show(K, 'fx_cup', (9, (.2, .02, .2)), (GA, (1.04, 1, 1.04)), (GA + 3, 1.0), (30, 1.0), (33, (1.05, 1, 1.05)), (36, 1.0), (GB, 1.0), (GB + 6, (.4, .02, .4)))
show(K, 'fx_belt', (GA - 1, 1.7, (0, 0, 0), (0, 0, -60)), (GA + 2, 1.0, (0, 0, 0), (0, 0, 0)), (30, 1.0), (33, 1.09), (36, 1.0), (GB, 1.0, (0, 0, 0), (0, 0, 0)), (GB + 5, .02, (0, 0, 0), (0, 0, 60)))
m.play('defend', DEF, {12: SHUT, GB: SHUT}, K, step=1, guard=(GA, GB))

# the entrance: he crouches inside his folded wings while the triangle is drawn round him; lightning strikes, the wings burst open, he rises
SUM, ZAP = 62, 24
LOW = arms(m.fight(1, .98, .95, 6, 24, (0, .05)), A(.34, -.66, 1.02), (.25, -.3, 1), (-1, .3, 0), A(-.34, -.66, 1.02), (-.25, -.3, 1), (1, .3, 0), (1, .2, -.4), (-1, .2, -.4))
LOW['head'] = (18, 0, 0)
SPAN = arms(m.fight(1, .34, 1.35, 4, -8, (0, 0)), A(1.04, -.50, 2.16), (0, -.3, 1), (-1, -.2, 0), A(-1.04, -.50, 2.16), (0, -.3, 1), (1, -.2, 0), (.6, .5, -.8), (-.6, .5, -.8))
SPAN['head'] = (-10, 0, 0)
K = wings({}, {0: (108, -14, .80), ZAP - 5: (108, -14, .80), ZAP - 1: (116, -16, .74), ZAP + 5: (-16, 14, 1.18), ZAP + 10: (-6, 8, 1.08), ZAP + 20: (-8, 9, 1.10), SUM: (0, 0, 1)})
for e in ('eye.L', 'eye.R'):
    for f, k in ((0, .05), (ZAP - 3, .05), (ZAP + 1, 1.25), (ZAP + 8, 1), (SUM, 1)):
        K.setdefault(f, {})[e] = dict(scale=(1, k, 1))
hm = tuple(A(0, .30, 0) - AT * [1, 1, 0])                               # effects that wait at the target come home
show(K, 'fx_floor0', (3, .15, hm, (0, 0, -120)), (14, 1.75, hm, (0, 0, -20)), (ZAP, 1.6, hm, (0, 0, 0)), (ZAP + 6, 2.1, hm, (0, 0, 20)), (ZAP + 14, 0, hm, (0, 0, 40)))
show(K, 'fx_floor1', (7, .15, hm, (0, 0, 180)), (17, 1.6, hm, (0, 0, 60)), (ZAP, 1.4, hm, (0, 0, 60)), (ZAP + 6, 2.4, hm, (0, 0, 40)), (ZAP + 13, 0, hm, (0, 0, 20)))
show(K, 'fx_bolt0', (ZAP - 2, (1, .5, 1), hm), (ZAP, (1.1, 1, 1.1), hm), (ZAP + 3, (1.3, 1, 1.3), hm), (ZAP + 5, (.05, 1, .05), hm))
show(K, 'fx_bolt1', (ZAP + 4, (.7, 1, .7), hm), (ZAP + 6, (1.1, 1, 1.1), hm), (ZAP + 9, (.05, 1, .05), hm))
bh = tuple(A(0, .75, 2.0) - AT)
show(K, 'fx_star', (ZAP - 1, .3, bh), (ZAP + 2, 1.5, bh), (ZAP + 9, 0, bh))
for i in (1, 2):                                                        # drawn triangles open behind him
    show(K, f'fx_tri{i}', (ZAP + 2 * i, .2, bh, (0, 0, 0)), (ZAP + 6 + 2 * i, .95 + .22 * i, bh, (0, 0, 0)), (ZAP + 13 + 2 * i, 1.05 + .25 * i, bh), (ZAP + 17 + 2 * i, 0, bh))
for i, (n, d) in enumerate(SHARD):
    o_ = A(0, .2, 1.5) - AT
    q = d * (1.2 + .5 * (i % 3))
    show(K, n, (ZAP + 1, .2, tuple(o_), (0, 0, 0)), (ZAP + 6, 1.1, tuple(o_ + q * .8), (60, 40 * i, 90)), (ZAP + 14, .9, tuple(o_ + q * 1.15 - A(0, 0, .25)), (90, 40 * i, 180)), (ZAP + 22, 0, tuple(o_ + q * 1.3 - A(0, 0, 1.0)), (180, 40 * i, 200)))
m.play('summon', SUM, {0: LOW, ZAP - 6: LOW, ZAP - 1: LOW, ZAP + 7: SPAN, ZAP + 21: SPAN, SUM: READY}, K, step=1)

if '--check' in sys.argv:
    import forge as _kit
    for g in m.parts:
        if _kit._to_mesh(g).validate():
            print('invalid part', g.mat, list(g.w[1])[:3], len(g.f))
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=60, yaw=14, pitch=-5, zoom=1.17, shift=(0, .005)), ao_tint='#1a2a5a', ao=0 if '--draft' in sys.argv else .5)
