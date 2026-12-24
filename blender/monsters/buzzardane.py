"""Buzzardane, Marshal of the Last Mile: a tall marshal sealed in pale lacquer and leather, a steel helmet with a swept metal moustache under a
very wide hat, a collar of vulture feathers, a long coat that opens like wings, a lasso of light on the hip and a long engraved revolver.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('buzzardane', 'Buzzardane, Marshal of the Last Mile', H=3.2, build='m', attribute='WIND', type='Gunslinger', deck='Western', level=8, atk=2800, defense=2300,
          range='ranged', accent='#46e6e0', lore='The last mile of every road belongs to him. He has drawn his revolver only once, and the evening sun has hung there ever since.')
U = m.U
S0, S1, S2, S3 = '#8f7d5a', '#c9b98f', '#e6d8b4', '#fbf6e8'            # sand leather, dark to light
SV, SV2 = '#dfe7ec', '#8d99a3'                                          # silver
TQ, TQ2 = '#27c9c6', '#b6fff7'                                          # turquoise
INK, BR, BR2 = '#17130f', '#2b1c13', '#5c3d26'
LIGHT = 'glow:#7ff6ef'

m.hands(left=38, right=150)
m.suit(INK)


def put(g, bone, mat=None):
    m.add(g if mat is None else g.use(mat), bone)


def badge(at, R, bone=None, col=(SV2, SV), pts=5, tips=True, stone=TQ, up=None):
    """The marshal's star: a rolled ring, five round-tipped rays with a ridge, a stone in the middle. Our own sign: the ring is open below."""
    p, n, w = at
    face = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    ps = []
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    ps.append(rod(np.stack([R * sin(np.linspace(.45, 2 * pi - .45, 34) + pi), R * cos(np.linspace(.45, 2 * pi - .45, 34) + pi), 0 * np.linspace(0, 1, 34)], 1), R * .085, 8, 1))
    for i in range(pts):
        b = 2 * pi * i / pts
        d = A(sin(b), cos(b), 0)
        ps.append(petal(d * R * .02 + A(0, 0, R * .10), d, A(0, 0, 1), R * .98, R * .56, 0, bud(10, .8, .75, .25, .06), R * .16, 0, 10, 0, R * .14))
        if tips:
            ps.append(ball(R * .12, 10, 7).move(*(d * R * 1.02 + A(0, 0, R * .08))))
    for g in ps:
        g.grad(col[0], col[1], 'y')
        g = g.aim(p, n, face).use('metal')
        m.add(g, bone) if bone else m._put(g, np.tile(w, (len(g.v), 1)))
    if stone:
        m.jewel((p + n * R * .20, n, w), R * .24 / U, stone, SV, 0, 1, bone)


# ---- the helmet: sand lacquer and silver, a dark slit, a metal moustache in three swept blades a side
F = m.helm((S0, S1, S2), eye='#7ff6ef', trim=SV, slant=.40, brow_=(SV2, SV), visor=lambda c: ramp([(0, '#4d565e'), (.6, '#9aa6ae'), (1, '#e4ebef')], (c.z - 139) / 12), crest=False, holes=False, muzzle=.075)
for q in (1, -1):
    for k, (x0, z0, L, W, dn, up_) in enumerate(((.02, -.235, .74, .215, .34, .30), (.03, -.330, .50, .160, .80, .16))):
        o = m.HC + A(q * x0, -.590 + .020 * k, z0) * U
        d = unit(A(q, .16, -dn))
        g = petal(o, d, unit(A(q * .30, -1, .12)), L * U, W * U, 34, bud(16, .70, .62, .32, .06), .085 * U, -.20, 16, 0, .020 * U)
        t = np.clip(((g.v - o) @ d) / (L * U), 0, 1.1)
        g.v[:, 2] += up_ * U * t ** 2.6                                  # the ends curl up
        st_ = .5 + .5 * cos(g.u * 9)                                     # combed strands
        g.col[:, :3] = ramp([(0, '#7d858c'), (.3, '#d5dade'), (1, '#ffffff')], g.t * .75 + .25 * st_)
        g.tint('#59616a', (~g.top) * .8)
        put(g, 'head', 'bone')


# ---- the hat: a very wide brim, rolled at the sides, low over the eyes; a tall pinched crown
def hat():
    n = 72
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    ca, sa = -cos(a), sin(a)                                             # 0 = front
    C = m.HC + A(0, .06, .250) * U
    tilt = quat((-5, 0, 0))

    def ring_(r, z, br=0.0, cr=0.0):
        """r in heads, z up; br 0..1 = place on the brim, cr 0..1 = height in the crown."""
        rx, ry = r * (1 - .02 * cr), r * 1.10
        x, y = rx * sa, ry * ca
        zz = np.full(n, z) + br ** 1.7 * (.40 * np.abs(sa) ** 2.6 - .06 * np.abs(ca) ** 3)
        fr = smoothstep(-ca, .1, 1.0)                                    # the front of the crown is pinched
        x = x * (1 - .34 * fr * cr ** 1.2)
        zz = zz + .06 * fr * cr ** 2
        zz = zz - .17 * smoothstep(cr, .72, .98) * np.exp(-(x / .15) ** 2) * smoothstep(y, .42, .05)    # the long dent on top
        P = np.stack([x, y, zz], 1) * U
        return np.array([tilt @ Vector(p) for p in P]) + C
    crown = [(.02, .84), (.10, .84), (.18, .838), (.26, .825), (.33, .79), (.385, .72), (.425, .60), (.45, .45), (.475, .25), (.495, .10), (.51, .035)]
    rows = [ring_(r, z, 0, np.clip(z / .84, 0, 1)) for r, z in crown]
    bk = np.linspace(0, 1, 11)[1:]
    R1 = 1.32
    rows += [ring_(.51 + (R1 - .51) * k, .022, k) for k in bk]
    rows += [ring_(R1 + .012, .0, 1)]
    rows += [ring_(.51 + (R1 - .51) * k, -.030, k) for k in bk[::-1]] + [ring_(.50, -.03), ring_(.47, .10), ring_(.40, .45)]
    g = rings(rows)
    k = np.repeat(np.arange(len(rows)), n)
    nc = len(crown)
    q = np.where(k < nc, .55 + .45 * (1 - k / nc), np.where(k < nc + 11, .25 + .55 * (k - nc) / 11, 0))
    g.col[:, :3] = ramp([(0, S0), (.5, S1), (.8, S2), (1, S3)], q)
    g.tint('#8d7850', (k >= nc + 11) * .9)
    put(g, 'head', 'skin')
    e = ring_(R1 + .012, 0, 1)
    put(cord(e, e - C + A(0, 0, .3 * U), .020 * U, 1, True, None, SV), 'head')
    e = ring_(.51 + (R1 - .51) * .90, .034, .90)
    put(cord(e, np.tile(UP, (n, 1)), .008 * U, 1, True, None, SV), 'head')
    # the band: dark leather between two silver cords, round silver studs, a star in front
    lo_, hi_ = ring_(.522, .06, 0, .06), ring_(.500, .235, 0, .27)
    ou = lambda P, o: P + unit_rows((P - C) * [1, 1, 0]) * o * U
    put(rings([lo_, ou(lo_, .022), ou((lo_ + hi_) / 2, .026), ou(hi_, .022), hi_]).paint(BR), 'head', 'skin')
    for P in (lo_, hi_):
        P = ou(P, .024)
        put(cord(P, (P - C) * [1, 1, 0], .011 * U, 1, True, None, SV), 'head')
    M_ = ou((lo_ + hi_) / 2, .034)
    for i in range(6, n - 5, 6):
        d = unit((M_[i] - C) * [1, 1, 0])
        put(lathe([(0, .030 * U), (.028 * U, .022 * U), (.046 * U, .006 * U), (.048 * U, -.01 * U)], 16, 2, 180).aim(M_[i], d, UP).grad(SV2, SV, 'z'), 'head', 'metal')
    badge((M_[0] + A(0, -.02, .02) * U, unit(A(0, -1, .10)), None), .125 * U, 'head')
    # two long feathers in the band, swept back on her left
    for j, (z, L, sp) in enumerate(((.18, 1.15, .24), (.13, .92, .46))):
        o = m.HC + A(.47, .10 + .05 * j, .34 + z * .3) * U
        d = unit(A(sp, 1, .62 - .16 * j))
        feather(o, d, unit(A(1, -.15, .10)), L * U, .26 * U, 'head', bend=-22)


unit_rows = lambda M: M / (np.linalg.norm(M, axis=1, keepdims=True) + 1e-12)


def feather(o, d, nrm, L, W, bone, bend=20, dark=.72, sides=12, n=12, quill=True, cols=None):
    """A soft round vulture feather: a pale vane with a dark band near the end and a silver-white quill."""
    c0, c1, c2 = cols or (S1, S3, '#6d5638')
    g = petal(o, d, nrm, L, W, bend, bud(n, .30, .42, .55, .05), .030 * U, -.22, sides, 10, .012 * U)
    tone(g, [(0, c0), (.35, c1), (dark - .06, c1), (dark + .04, c2), (.93, '#3d2c1b'), (1, '#3d2c1b')], c0, None, .2, '#ffffff' if quill else None, .045)
    put(g, bone, 'cloth')


hat()

# ---- the collar: three rows of round feathers that rise behind the head
for row, (nf, r0, z, L, W, rise, a1) in enumerate(((14, .30, 136.2, .74, .38, -.50, 2.42), (13, .27, 138.0, .72, .36, .02, 2.25), (11, .25, 139.4, .70, .34, .62, 1.75))):
    for i in range(nf):
        t = (i - (nf - 1) / 2) / ((nf - 1) / 2)
        a_ = pi + t * a1                                                 # from the back round to the front
        out = A(sin(a_), -cos(a_), 0)
        back = float(smoothstep(-out[1] * -1, -.4, 1.0))
        zc = m.M(A(0, 0, z / 100))[2]
        o = A(out[0] * r0 * 1.25 * U, m.P['neck'][1] + out[1] * r0 * U, zc + .02 * U * back)
        d = unit(out + UP * (rise + .80 * back * (row + 1) / 3))
        nr = unit(UP - d * d[2] + out * .10)
        feather(o, d, nr, L * U * (1 + .22 * back), W * U, 'chest', bend=44 - 30 * back, n=10, sides=8)
m.gorget((BR, BR2), 1, SV, high=140.4, point=0, mat='skin')

# ---- under the coat: a lacquered breastplate with silver rims and scrollwork, a waistcoat, a bandolier
m.shell(lambda c: lo(c.z - 92, 131 - c.z, c.trunk + 1), .014, lambda c: ramp([(0, BR), (1, BR2)], (c.z - 92) / 36), None, mat='skin')
bust = lambda c: 132.5 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 107 + .85 * np.maximum(8 - c.ax, 0) * (c.y < 0) * .55, bust(c), c.trunk + 1), .036, lambda c: ramp([(0, '#20160f'), (1, '#6a4a30')], (c.z - 106) / 26), SV, mat='bone', double=True, relax=10)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (95.0 + 4.3 * k) + .20 * np.maximum(8 - c.ax, 0) * (c.y < 2), (100.6 + 4.3 * k) - c.z - .20 * np.maximum(8 - c.ax, 0) * (c.y < 2), c.trunk + 2), .026 + .006 * k,
            lambda c: ramp([(0, '#1c130d'), (1, '#533823')], .5 - c.y / 30), SV, mat='bone', trim_r=.008, relax=6)
m.draw([(-5.6, 118.5), (-2.4, 115.2), (0, 113.2), (2.4, 115.2), (5.6, 118.5)], off=.056, r=.010, col=SV)
m.draw([(-4.4, 115.4), (-2.0, 112.6), (0, 110.8), (2.0, 112.6), (4.4, 115.4)], off=.056, r=.008, col=SV)
p, nn, w = m.spot(0, 124.5)
m.jewel((p + nn * .050 * U, unit(nn + A(0, 0, .1)), w), .070, TQ, SV, rays=8, tall=1.25)

# ---- the coat: open in front, wide lapels, broad sleeves with deep cuffs, long tails
coat = lambda c: ramp([(0, S0), (.35, S1), (1, S2)], (c.z - 88) / 46 + .10 * cos(c.x * .55) * (c.y > 0))
front = lambda c: c.ax - 6.4 - .10 * np.maximum(c.z - 104, 0) + 60 * (c.y > 2)
m.shell(lambda c: lo(c.z - 90, 135.0 - c.z, c.trunk + 2.5, front(c)), .066, coat, SV, mat='skin', trim_r=.014, double=True, relax=8)
m.shell(lambda c: lo((.90 - c.fo) * 24, c.arm + 2.2), .052, lambda c: ramp([(0, S2), (.6, S1), (1, S0)], c.ar), None, mat='skin', lift=lambda c: .030 * smoothstep(c.fo, .1, .9) + .018 * sin(c.up * 26) * smoothstep(np.abs(c.up - 1), .30, .05), relax=8)
m.shell(lambda c: lo((c.fo - .52) * 24, (1.0 - c.fo) * 24, c.arm), .092, lambda c: ramp([(0, S3), (1, S1)], (c.fo - .5) * 2), SV, mat='skin', double=True, trim_r=.014, lift=lambda c: .050 * smoothstep(c.fo, 1.0, .5), relax=8)
m.shell(lambda c: lo((c.up - .20) * 29, (.62 - c.up) * 29, c.arm + 1), .072, lambda c: ramp([(0, S3), (1, S1)], c.up), SV, mat='bone', trim_r=.010, relax=6)
for q in (1, -1):                                                        # silver concho buttons on the coat's edge and the cuffs
    for z in (116, 109.5, 103, 96.5):
        s_ = m.spot(q * (8.1 + .10 * max(z - 104, 0)), z)
        if s_:
            m.stick(lathe([(0, .036 * U), (.034 * U, .028 * U), (.056 * U, .008 * U), (.058 * U, -.012 * U)], 18, 2, 180).grad(SV2, SV, 'z').use('metal'), (s_[0] + s_[1] * .084 * U, s_[1], s_[2]))
    n_ = '.L' if q > 0 else '.R'
    for t_ in (.62, .74, .86):
        o, e = m.limb('fore' + n_, np.array([t_] * 2), np.array([1.5] * 2), np.array([.100, .30]) * U)
        put(lathe([(0, .034 * U), (.030 * U, .026 * U), (.048 * U, .008 * U), (.050 * U, -.012 * U)], 16, 2, 180).aim(o, e - o, UP).grad(SV2, SV, 'z'), 'fore' + n_, 'metal')
m.skirt(101, 4.55, 1.30, gap=2.25, pleats=7, col=(S1, S2), trim=SV, inside='#b9a474', off=.085, deep=.075, nb=12, seg=76, mat='skin',
        hem=lambda a: .90 + .10 * float(smoothstep(abs(a), .7, 2.2)))
# a short mantle over the shoulders, its hem cut like wing feathers
m.cape((S1, S2), 2.05, 1.42, .62, 3, SV, 135, inside='#b9a474', bones=3, hem=lambda u: 1 - .13 * (1 - abs(sin((u + 1) * pi * 3.5)) ** .7) - .10 * abs(u), off=.20)
st = m.spot(9.8, 119.5)
badge((st[0] + st[1] * .115 * U, unit(st[1] + A(.05, 0, .10)), st[2]), .185 * U)

# a tabard between the coat tails
m.panel(0, 99.5, 2.25, .74, (S1, S3), SV, off=.12, inside='#b9a474', mat='skin')

# ---- shoulders: one smooth silver-rimmed guard each, scrolls and a turquoise
for q in (1, -1):
    m.pauldron(q, .50, (S1, S3), 1, SV, gem=TQ)

# ---- belts: a broad one with a star buckle, a gun belt that hangs low on his right with a row of cartridges
b0 = m.belt(100.5, .135, .100, BR, SV, 0, .036)
m.belt(95.5, .115, .125, BR2, SV, -6, .034)
badge((b0[0] + A(0, -.03, 0) * U, FRONT, None), .165 * U, 'hips')
for i in range(11):
    a_ = 1.1 + 4.1 * i / 10
    o = m.torso(np.array([a_]), 95.5 + 3 * sin(a_), np.array([.185 * U]))[0]
    r_ = A(sin(a_), -cos(a_), 0)
    put(lathe([(0, -.085 * U), (.026 * U, -.080 * U), (.028 * U, .045 * U), (.022 * U, .075 * U), (0, .098 * U)], 12, 2, 180).aim(o, UP, r_).grad(SV2, SV, 'z'), 'hips', 'metal')
    put(lathe([(.030 * U, -.030 * U), (.034 * U, -.02 * U), (.034 * U, .015 * U), (.030 * U, .025 * U)], 12, 1, 180).aim(o, UP, r_).paint(BR), 'hips', 'skin')

# ---- legs: lacquered thigh plates, chaps, high boots with silver spurs
m.shell(lambda c: lo((c.th - .16) * 40, (.98 - c.th) * 40, c.leg + 2), .018, lambda c: ramp([(0, BR2), (1, BR)], c.th), None, mat='skin')
m.shell(lambda c: lo((c.th - .10) * 40, (.84 - c.th) * 40, c.leg + 2), .044, lambda c: ramp([(0, S3), (1, S1)], c.th), SV, mat='bone')
m.shoes(BR, '#17100b', heel=.10, trim=SV, shaft=.12)
m.shell(lambda c: lo((c.sh - .10) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.86 - c.sh) * 37, c.leg), .056, lambda c: ramp([(0, S3), (1, S1)], c.sh), SV, mat='bone')
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.10]), np.array([0.]), np.array([.045 * U]))[0]
    g = petal(o - UP * .18 * U, UP, FRONT, .46 * U, .36 * U, -12, bud(13, .55, .60, .5), .030 * U, -.30, 14, 20, .02 * U)
    put(tone(g, [(0, S1), (1, S3)], S0, SV, .13), 'shin' + n_, 'bone')
    m.jewel((o + FRONT * .055 * U + UP * .05 * U, unit(FRONT + UP * .1), None), .055, TQ, SV, bone='shin' + n_)
    # the spur: a band over the heel, an arm, a wheel of eight round points on its own bone
    an, to = m.P['ankle'] * [q, 1, 1], m.P['toe'] * [q, 1, 1]
    f_ = unit((to - an) * [1, 1, 0]); sd = np.cross(UP, f_)
    hz = .20 * U
    a = np.linspace(-1.9, 1.9, 24)
    hb = np.array([an * [1, 1, 0] - f_ * (.17 * cos(x) + .02) * U + sd * .165 * sin(x) * U + UP * (hz + .03 * U * (1 - cos(x))) for x in a])
    put(cord(hb, hb - an * [1, 1, 0], .026 * U, 1, False, None, SV), 'foot' + n_)
    bk = an * [1, 1, 0] - f_ * .19 * U + UP * hz
    tip = bk - f_ * .17 * U + UP * .03 * U
    put(rod(np.array([bk, (bk + tip) / 2 + UP * .012 * U, tip]), .021 * U, 10).paint(SV), 'foot' + n_, 'metal')
    b = m.bone('spur' + n_, tip, tip + sd * .1 * U, 'foot' + n_)
    for i in range(8):
        x = 2 * pi * i / 8
        d = f_ * cos(x) + UP * sin(x)
        put(rod(np.array([tip, tip + d * .055 * U, tip + d * .110 * U]), [.022 * U, .017 * U, .008 * U], 8, 2).paint(SV), b, 'metal')
    put(ball(.030 * U, 12, 8).move(*tip).paint(TQ), b, 'gem')

# ---- the lasso of light on his left hip
LC = m.torso(np.array([.98]), 92.0, np.array([.27 * U]))[0]
LT, LN_ = A(cos(.98), sin(.98), 0), A(sin(.98), -cos(.98), 0)
m.bone('lasso', LC, LC + UP * .3 * U, 'hips')
for i in range(3):
    a = np.linspace(0, 2 * pi, 40, endpoint=False)
    P = LC + (np.outer((.27 + .022 * i) * sin(a + .4 * i), LT) + np.outer((.36 + .018 * i) * cos(a + .4 * i) - .26, UP) + np.outer(.030 * i + .02 * sin(a * 2 + i), LN_)) * U
    g = cord(P, P - LC, .019 * U, 1, True, None, TQ2, 8, 'cloth')
    put(g.paint('#8ff8f0').use(LIGHT), 'lasso')
put(rod(np.array([LC + (UP * .02 - LN_ * .04) * U, LC + (UP * .12 + LN_ * .10) * U, LC + (UP * .20 + LN_ * .05) * U, LC + (UP * .22 - LN_ * .08) * U]), .034 * U, 10, 3).paint(BR), 'lasso', 'skin')

# ---- the revolver: ivory grip, a fluted drum on its own bone, a very long engraved barrel
g_, ax, pn = m.grip[-1]
fw = np.cross(pn, ax)                                                    # where the barrel points: a hand that holds the grip upright aims forward
B = lambda x, y, z: g_ + pn * x * U + fw * y * U + ax * z * U            # x to his left, y along the barrel, z up
R3 = lambda *q: np.array([B(*x) for x in q])
m.bone('gun', B(0, 0, .10), B(0, .5, .10), 'hand.R')
gz = .30                                                                 # height of the bore above the middle of the fist
put(sweep(R3((0, .03, .20), (0, .00, .08), (0, -.03, -.06), (0, -.09, -.20), (0, -.12, -.27)), -fw, np.array([.048, .050, .054, .066, .056]) * U, np.array([.062, .058, .064, .080, .060]) * U, 0, 16).grad(S2, '#fffaf0', 'z'), 'gun', 'bone')
put(ball((.075 * U, .075 * U, .035 * U), 16, 10).aim(B(0, -.125, -.285), ax * -1 + fw * -.3, pn).paint(SV), 'gun', 'metal')
put(lathe([(0, 0), (.052 * U, 0), (.060 * U, .02 * U), (.052 * U, .04 * U), (0, .04 * U)], 20, 2, 180).aim(B(.050, -.05, -.10), pn, ax).paint(TQ), 'gun', 'gem')
# frame round the drum
put(sweep(R3((0, -.12, gz - .06), (0, .02, gz - .10), (0, .20, gz - .135), (0, .42, gz - .125), (0, .52, gz - .06)), -ax, .050 * U, .034 * U, 0, 14).grad(SV2, SV, 'z'), 'gun', 'metal')
put(sweep(R3((0, -.13, gz - .05), (0, -.10, gz + .10), (0, .06, gz + .150), (0, .32, gz + .150), (0, .52, gz + .10)), ax, .040 * U, .026 * U, 0, 14).grad(SV2, SV, 'z'), 'gun', 'metal')
put(sweep(R3((0, -.12, gz - .10), (0, -.09, gz + .02), (0, -.07, gz + .11)), -fw, .062 * U, .050 * U, 0, 16).grad(SV2, SV, 'z'), 'gun', 'metal')
put(rod(R3((0, .06, .16), (0, .10, .05), (0, .20, .02), (0, .29, .07), (0, .30, .18)), .017 * U, 10, 5).paint(SV), 'gun', 'metal')      # trigger guard
put(rod(R3((0, .17, .19), (0, .18, .12), (0, .155, .07)), .014 * U, 8, 3).paint(SV2), 'gun', 'metal')
m.bone('hammer', B(0, -.10, gz), B(0, -.18, gz + .16), 'gun')
put(rod(R3((0, -.10, gz + .0), (0, -.155, gz + .10), (0, -.175, gz + .17), (0, -.235, gz + .20)), [.030 * U, .026 * U, .022 * U, .017 * U], 10, 3).paint(SV), 'hammer', 'metal')
m.bone('drum', B(0, .03, gz), B(0, .33, gz), 'gun')
a = np.linspace(0, 2 * pi, 72, endpoint=False)
fl = 1 - .16 * np.maximum(cos(6 * a), 0) ** 1.6
rows = []
for y, r, f in ((-.030, .055, 0), (-.030, .110, 0), (-.018, .128, 0), (.06, .130, 0), (.10, .130, .5), (.18, .130, 1), (.27, .130, 1), (.290, .122, 1), (.300, .105, .8), (.300, .05, 0)):
    k = r * (1 - f * (1 - fl))
    rows.append(B(0, .05 + y, gz) + np.outer(k * U * cos(a), pn) + np.outer(k * U * sin(a), ax))
put(rings(rows, True).grad(SV2, '#f7fbfd', 'z'), 'drum', 'metal')
# barrel: a long tube with a rib, rolled rings, a muzzle crown; engraved with turquoise bands and vines
Bz = gz + .055
prof = [(.066, .36), (.082, .37), (.084, .46), (.070, .49), (.064, .56), (.062, 1.55), (.074, 1.58), (.076, 1.68), (.062, 1.71), (.060, 1.80), (.082, 1.84), (.092, 1.90), (.088, 1.97), (.062, 1.985), (.040, 1.97), (.038, 1.80)]
put(lathe([(r * U, z * U) for r, z in prof], 28, 1, 180).aim(B(0, 0, Bz), fw, ax).grad(SV2, '#f7fbfd', 'z'), 'gun', 'metal')
put(lathe([(.0385 * U, 1.80 * U), (0, 1.80 * U)], 20, 1, 180).aim(B(0, 0, Bz), fw, ax).paint('#0a0a0c'), 'gun', 'bone')
put(sweep(R3((0, .40, Bz + .064), (0, 1.0, Bz + .066), (0, 1.86, Bz + .066)), ax, .020 * U, .016 * U, 0, 10).paint(SV), 'gun', 'metal')
put(petal(B(0, 1.70, Bz + .070), fw * .5 + ax, -fw, .13 * U, .07 * U, 10, bud(9, .4, .8, .4), .026 * U, 0, 10).paint(TQ), 'gun', 'gem')
put(sweep(R3((0, .46, Bz - .095), (0, .9, Bz - .090), (0, 1.24, Bz - .080)), -ax, .032 * U, .030 * U, 0, 12).grad(SV2, SV, 'z'), 'gun', 'metal')
for z in (.42, 1.63):
    put(lathe([(.078 * U, (z - .022) * U), (.090 * U, (z - .012) * U), (.090 * U, (z + .012) * U), (.078 * U, (z + .022) * U)], 28, 1, 180).aim(B(0, 0, Bz), fw, ax).paint(TQ), 'gun', 'gem')
for s_ in (1, -1):                                                       # a vine that winds along the barrel
    t = np.linspace(0, 1, 36)
    an_ = s_ * (t * 2 * pi * 2.5)
    P = B(0, 0, Bz) + np.outer((.58 + .94 * t) * U, fw) + np.outer(.0655 * U * cos(an_), pn) + np.outer(.0655 * U * sin(an_), ax)
    N = np.outer(cos(an_), pn) + np.outer(sin(an_), ax)
    put(cord(P, N, .0075 * U, .7, False, None, '#5d6a74' if s_ > 0 else TQ), 'gun', 'metal' if s_ > 0 else 'gem')
MUZ = B(0, 2.0, Bz)


# ---------------------------------------------------------------- posture
def gun(p, at, aim, up=(0, 0, 1), pole=(-1, .6, -.5)):
    """The right hand at `at`, the barrel along `aim`, the sights towards `up`."""
    f = unit(aim); u = np.asarray(up, float); u = unit(u - f * (u @ f))
    m.hold(p, -1, at, u, np.cross(u, f) * -1 if np.cross(np.cross(u, f) * -1, u) @ f > 0 else np.cross(u, f), pole)
    return p


h_ = lambda *x: A(*x) * m.H                                              # places as shares of his height


READY = gun(m.stand(1, 6, 1.22, -4, .55), h_(-.235, -.075, .465), (-.16, -.52, -.84), (-.1, -1, .55), (-1, .8, -.2))
m.hold(READY, 1, h_(.205, -.085, .575), (.25, -.75, .55), (-.75, .5, -.4), (1, .45, -.1))
READY['head'] = (-7, *READY['head'][1:])
m.stance(READY)

# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


O, END = A(-.22, -2.15, 2.70), A(0, -6.3, 1.55)                          # the muzzle when he fires, and where the shot arrives
AX = unit(END - O)
rnd = np.random.default_rng(4)
SAND, SUNC = ('#8f7248', '#d8bd8c'), ('#ff8a1f', '#ffd25a', '#fffbe6')

TW = A(0, -2.5, .46)                                                     # a tumbleweed: a ball of round twigs
fxb('fx_weed', TW)
for i in range(10):
    ax_ = unit(rnd.normal(size=3)); u_ = unit(np.cross(ax_, A(.3, .5, .8))); v_ = np.cross(ax_, u_)
    a = rnd.uniform(0, 6) + np.linspace(0, 5.6, 16)
    r_ = .40 * (1 - .16 * sin(a * 2 + i))
    P = TW + ax_ * .12 * sin(a * 3)[:, None] + np.outer(r_ * cos(a), u_) + np.outer(r_ * sin(a), v_)
    m.add(tube(P, .020, 6, 1, sharp=180).paint(('#8a6a3c', '#b8955c', '#d9bd86')[i % 3]).use('skin'), 'fx_weed')

fxb('fx_flash', O, AX)
m.add(star(.95, 8, .15, '#ffffff', '#ffb648').aim(O, AX, UP), 'fx_flash')
m.add(ball(.15, 16, 10).move(*O).paint('#fff6d8').use('glow:#fff6d8'), 'fx_flash')
fxb('fx_cone', O, AX)
for i in range(7):
    b = 2 * pi * i / 7
    e1, e2 = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
    d = unit(AX + (e1 * cos(b) + e2 * sin(b)) * .34)
    g = petal(O, d, unit(e1 * cos(b) + e2 * sin(b)), .95, .24, 0, bud(9, .9, .2, .4), .03, 0, 8)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.4, '#ffd25a'), (1, '#ff7a1a')], g.t); g.col[:, 3] = 1 - .75 * g.t
    m.add(g.use('fx'), 'fx_cone')
fxb('fx_line', O, AX, 1.0)                                               # the shot: one white line with a golden sleeve
LN = np.linalg.norm(END - O)
for w_, c0, c1, al in ((.17, '#ffb648', '#ff8a1f', .55), (.065, '#ffffff', '#fff1cf', 1)):
    P = O + np.outer(np.linspace(0, 1, 12), AX) * LN
    g = tube(P, [w_ * (.35 + .65 * sin(pi * min(1, .1 + .55 * t))) for t in np.linspace(0, 1, 12)], 12, 1, sharp=180)
    g.grad(c1, c0, 'y'); g.col[:, 3] = al
    m.add(g.use('fx'), 'fx_line')
for i in range(6):                                                       # dust that leaps up under the shot
    c_ = A(.10 * (-1) ** i, -2.6 - .68 * i, .05)
    fxb(f'fx_dust{i}', c_)
    for j in range(4):
        b = 2 * pi * j / 4 + i
        r_ = .15 + .05 * (j % 2)
        g = ball((r_ * 1.25, r_ * 1.25, r_ * .7), 12, 7).move(*(c_ + A(.17 * cos(b), .17 * sin(b), .06 + .06 * (j % 3)))).grad(*SAND, 'z', a0=.10, a1=.62)
        m.add(g.use('fx'), f'fx_dust{i}')
fxb('fx_sun', END)                                                       # the evening sun
FC = unit(A(0, 1, .30))
for r_, c0, c1, al in ((.80, SUNC[0], SUNC[1], .40), (.62, SUNC[0], SUNC[1], .80)):
    m.add(ball(r_, 24, 14).move(*END).grad(c0, c1, 'z', a0=al, a1=al).use('fx'), 'fx_sun')
m.add(ball(.48, 20, 12).move(*END).paint(SUNC[2]).use('glow:#fff6d0'), 'fx_sun')
fxb('fx_rays', END)
for i in range(14):
    b = 2 * pi * i / 14
    e1, e2 = A(1, 0, 0), unit(np.cross(FC, A(1, 0, 0)))
    d = e1 * cos(b) + e2 * sin(b)
    g = petal(END + d * .72, d, FC, (.95, .60)[i % 2], (.24, .16)[i % 2], 0, bud(9, .8, .55, .3, .04), .02, 0, 8)
    g.col[:, :3] = ramp([(0, '#fff3c4'), (.5, '#ffc048'), (1, '#ff8a1f')], g.t); g.col[:, 3] = 1 - .5 * g.t
    m.add(g.use('fx'), 'fx_rays')
fxb('fx_ring', END)
m.add(disc_ring(1.55, .16, 72, '#fff1cf', '#ffb648', 1, 0).aim(END, FC, UP), 'fx_ring')

GC = A(0, -.05, 1.60)                                                    # the lasso that spins round him
for k, (R_, z_, w_) in enumerate(((1.62, 1.15, .050), (1.42, 1.85, .042), (1.05, 2.50, .034))):
    c_ = A(0, -.05, z_)
    fxb(f'fx_rope{k}', c_)
    a = np.linspace(0, 2 * pi, 60, endpoint=False)
    P = c_ + np.stack([R_ * cos(a), R_ * sin(a), .06 * sin(a * 3 + k)], 1)
    m.add(cord(P, P - c_, w_, 1, True, None, TQ2, 8, 'cloth').paint('#a8fff8').use(LIGHT), f'fx_rope{k}')
    m.add(disc_ring(R_ + .26, .52, 72, '#27c9c6', '#7ff6ef', 0, .42).move(*c_), f'fx_rope{k}')
SC, SN = A(.10, -1.75, 1.75), unit(A(0, -1, .16))                        # and stands before him as a loop with his star in it
fxb('fx_loop', SC, SN)
a = np.linspace(0, 2 * pi, 90, endpoint=False)
e1, e2 = A(1, 0, 0), unit(np.cross(SN, A(1, 0, 0))) * -1
e2 = e2 if e2[2] > 0 else -e2
P = SC + np.outer(1.22 * cos(a) * (1 + .02 * sin(a * 4)), e1) + np.outer(1.22 * sin(a), e2)
m.add(cord(P, P - SC, .052, 1, True, None, TQ2, 8, 'cloth').paint('#c9fffb').use(LIGHT), 'fx_loop')
g = Geo(np.vstack([P, SC[None]]), [(i, (i + 1) % 90, 90) for i in range(90)], np.vstack([np.tile([*rgb('#27c9c6'), .42], (90, 1)), [[*rgb('#a8fff8'), .10]]]), 'fx', 180)
m.add(g, 'fx_loop')
fxb('fx_star', SC, SN)
for i in range(5):
    b = 2 * pi * i / 5
    d = e1 * sin(b) + e2 * cos(b)
    g = petal(SC + SN * .04, d, SN, .92, .46, 0, bud(10, .8, .75, .25, .05), .02, 0, 8)
    g.col[:, :3] = ramp([(0, '#ffffff'), (1, '#46e6e0')], g.t); g.col[:, 3] = .85
    m.add(g.use('fx'), 'fx_star')
fxb('fx_hit', SC, SN)
m.add(disc_ring(1.0, .22, 64, '#ffffff', '#7ff6ef', 1, 0).aim(SC + SN * .1, SN, UP), 'fx_hit')
m.add(star(1.0, 8, .10, '#ffffff', '#7ff6ef').aim(SC + SN * .12, SN, UP), 'fx_hit')
fxb('fx_puff', (0, 0, .05))                                              # dust round his boots
for j in range(11):
    b = 2 * pi * j / 11
    r_ = .20 + .07 * (j % 3)
    m.add(ball((r_ * 1.35, r_ * 1.35, r_ * .62), 11, 6).move((.80 + .08 * (j % 2)) * cos(b), (.80 + .08 * (j % 2)) * sin(b), .07).grad(*SAND, 'z', a0=.08, a1=.60).use('fx'), 'fx_puff')


# ---------------------------------------------------------------- moves
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def left(p, at, along=(.25, -.75, .55), palm=(-.75, .5, -.4), pole=(1, .45, -.1)):
    return m.hold(p, 1, h_(*at), along, palm, pole)


def works(spin=None, shot=None):
    """Drum, hammer and twirl of the revolver."""
    def fn(a, f):
        if spin:
            a._set('gun', Quaternion(Vector(pn), math.radians(curve(f, spin))))
        if shot:
            a._set('drum', Quaternion(Vector(fw), math.radians(curve(f, {0: 0, shot - 4: 0, shot: 60, 99: 60}))))
            a._set('hammer', Quaternion(Vector(pn), math.radians(curve(f, {0: 0, shot - 6: 0, shot - 1: -38, shot: 0, 99: 0}))))
    return fn


def eyes(K, *k):
    for f, v in k:
        K.setdefault(f, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
    return K


BREATH = left(gun(m.stand(1, 8, 1.18, 6, .55), h_(-.238, -.078, .472), (-.18, -.54, -.82), (-.1, -1, .55), (-1, .8, -.2)), (.207, -.088, .583))
BREATH['chest'] = (-2, 5, 6); BREATH['head'] = (-5, -2, 7)
m.play('idle', 90, {0: READY, 45: BREATH}, eyes({}, (0, 1), (28, 1), (31, .15), (35, 1), (90, 1)), loop=True, step=3)

ATT, SHOT, HIT = 69, 32, 36
STILL = left(gun(m.stand(-1, -10, 1.42, 6, .5), h_(-.205, .010, .455), (-.06, -.30, -.95), (0, -1, .3), (-1, .9, 0)), (.235, .015, .515), (.1, -.4, -.9), (-.9, .2, 0), (1, .9, 0))
STILL['head'] = (9, 0, 6); STILL['spine'] = (5, 0, -2)
COIL = left(gun(m.fight(-1, .20, 1.05, 24, 6), h_(-.215, .015, .485), (-.03, -.55, -.84), (0, -.84, .55), (-1, .9, .1)), (.250, .035, .520), (.1, -.4, -.9), (-.9, .2, 0), (1, .9, 0))
DRAW = left(gun(m.fight(-1, .26, 1.15, 40, 2, (0, -.10)), h_(-.068, -.395, .775), (.03, -1, -.13), (0, 0, 1), (-1, .1, -.6)), (.250, .070, .560), (.2, -.2, -1), (-.9, .2, 0), (1, .9, 0))
KICK = left(gun(m.fight(-1, .24, 1.15, 44, -3, (0, .02)), h_(-.085, -.330, .850), (.02, -.80, .60), (0, .6, .8), (-1, .1, -.6)), (.255, .080, .570), (.2, -.2, -1), (-.9, .2, 0), (1, .9, 0))
AIM = left(gun(m.fight(-1, .25, 1.15, 40, 2, (0, -.08)), h_(-.070, -.385, .780), (.03, -1, -.10), (0, 0, 1), (-1, .1, -.6)), (.250, .070, .560), (.2, -.2, -1), (-.9, .2, 0), (1, .9, 0))
K = eyes({}, (0, 1), (10, .45), (26, .45), (31, 1.35), (44, 1), (ATT, 1))
show(K, 'fx_weed', (2, (.6, .6, .6), (2.6, 0, .05), (0, 0, 0)), (8, 1, (1.5, 0, .30), (0, -150, 0)), (14, 1, (.4, 0, 0), (0, -300, 0)), (20, 1, (-.8, 0, .32), (0, -450, 0)), (26, 1, (-1.9, 0, 0), (0, -600, 0)), (31, .5, (-2.8, 0, .2), (0, -720, 0)))
show(K, 'fx_flash', (SHOT - 1, .4), (SHOT + 1, 1.25), (SHOT + 5, 0))
show(K, 'fx_cone', (SHOT - 1, .3), (SHOT + 1, 1.1), (SHOT + 4, (.1, .9, .1)))
show(K, 'fx_line', (SHOT - 1, (.6, .05, .6)), (SHOT + 1, (1.2, .55, 1.2)), (SHOT + 3, (1.2, 1, 1.2)), (SHOT + 7, (.7, 1, .7)), (SHOT + 11, (.02, 1, .02)))
for i in range(6):
    t = SHOT + 1 + i * .8
    t = int(round(t))
    show(K, f'fx_dust{i}', (t, .2, (0, 0, 0), (0, 0, 0)), (t + 5, 1.25, (0, 0, .06), (0, 0, 30)), (t + 13, 1.0, (0, 0, .16), (0, 0, 60)), (t + 20, 0, (0, 0, .22), (0, 0, 80)))
show(K, 'fx_sun', (HIT - 1, .1), (HIT + 4, 1.18), (HIT + 8, 1.0), (HIT + 15, 1.05), (HIT + 21, 0))
show(K, 'fx_rays', (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.15, (0, 0, 0), (0, 25, 0)), (HIT + 14, 1.0, (0, 0, 0), (0, 70, 0)), (HIT + 20, 0, (0, 0, 0), (0, 100, 0)))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.2), (HIT + 12, 1.75), (HIT + 13, 0))
m.play('attack', ATT, {9: STILL, 24: STILL, 28: COIL, SHOT - 1: DRAW, SHOT: DRAW, SHOT + 3: KICK, SHOT + 9: AIM, SHOT + 17: AIM}, K, works(shot=SHOT), hit=HIT)

DEF, GA, GB = 66, 14, 46
RAISE = left(gun(m.fight(1, .42, 1.12, 26, 8, (0, .10)), h_(-.215, .060, .510), (-.35, -.50, -.60), (-.1, -1, .6), (-1, .9, -.2)), (.115, -.300, .800), (0, -.25, 1), (-.3, -1, 0), (1, -.1, -.5))
BRACE = left(gun(m.fight(1, .56, 1.16, 28, 13, (0, .26)), h_(-.215, .100, .480), (-.35, -.50, -.62), (-.1, -1, .6), (-1, .9, -.2)), (.110, -.265, .770), (0, -.25, 1), (-.3, -1, 0), (1, -.1, -.5))
K = eyes({}, (0, 1), (GA, 1.3), (27, .5), (34, 1.2), (DEF, 1))
for f_, v in ((0, 1), (5, 1), (9, .02), (GB + 7, .02), (GB + 12, 1), (DEF, 1)):
    K.setdefault(f_, {})['lasso'] = dict(scale=v)
for k in range(3):
    s_ = (-1) ** k
    show(K, f'fx_rope{k}', (7 + 2 * k, .15, (0, 0, -.4), (6 * s_, 0, 0)), (GA + 1 + 2 * k, 1.08, (0, 0, 0), (9 * s_, 5, 150 * s_)), (28, .96, (0, 0, 0), (5 * s_, 9, 420 * s_)), (32, 1.12, (0, 0, 0), (9 * s_, 4, 500 * s_)),
         (GB, 1.0, (0, 0, 0), (6 * s_, 6, 800 * s_)), (GB + 8, .1, (0, 0, -.5), (4 * s_, 0, 950 * s_)))
show(K, 'fx_loop', (GA - 3, .15, (0, 0, 0), (0, 0, 0)), (GA + 3, 1.10), (GA + 7, 1.0), (27, 1.0), (30, .92, (0, .18, 0)), (35, 1.03, (0, 0, 0)), (GB, 1.0), (GB + 7, 0))
show(K, 'fx_star', (GA, .1, (0, 0, 0), (0, -70, 0)), (GA + 6, 1.08, (0, 0, 0), (0, 0, 0)), (27, 1.0), (30, 1.15, (0, .18, 0), (0, 8, 0)), (36, 1.0, (0, 0, 0), (0, 0, 0)), (GB - 1, 1.0), (GB + 5, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_hit', (28, .3), (31, 1.2), (36, 1.75), (38, 0))
show(K, 'fx_puff', (GA - 2, .5), (GA + 5, 1.25), (GA + 14, 1.35, (0, 0, .05)), (GA + 20, 0, (0, 0, .1)))
m.play('defend', DEF, {12: RAISE, 26: RAISE, 30: BRACE, 36: RAISE, GB: RAISE}, K, guard=(GA, GB))

# ---- summon: he waits behind his brim with the sun at his back, lifts the hat, twirls the revolver and is ready
SUM = 63
BOW = left(gun(m.stand(1, 4, 1.10, 0, .5), h_(-.215, -.020, .462), (-.10, -.25, -.96), (0, -1, .3), (-1, .9, 0)), (.080, -.205, .925), (-.8, -.2, .5), (0, .9, -.5), (1, -.2, -.7))
BOW['head'] = (26, 0, 0); BOW['neck'] = (14, 0, 0); BOW['chest'] = (6, 5, 5)
LOOK = left(gun(m.stand(1, 6, 1.14, -2, .5), h_(-.235, -.070, .490), (-.14, -.55, -.80), (0, -1, .6), (-1, .9, 0)), (.090, -.200, .955), (-.8, -.2, .5), (0, .9, -.5), (1, -.2, -.7))
LOOK['head'] = (-6, -2, -2)
TWIRL = left(gun(m.stand(1, 8, 1.18, -4, .55), h_(-.225, -.190, .660), (-.10, -1, .05), (0, 0, 1), (-1, .5, -.7)), (.225, .010, .560), (.2, -.6, -.7), (-.9, .3, 0), (1, .8, 0))
K = eyes({}, (0, .05), (15, .05), (23, 1.5), (32, 1.1), (SUM, 1))
BK = A(0, 1.35, 2.35) - END
show(K, 'fx_sun', (3, .15, tuple(BK - A(0, 0, .9)), (0, 0, 0)), (16, 1.25, tuple(BK), (0, 0, 0)), (32, 1.35, tuple(BK), (0, 0, 0)), (42, 0, tuple(BK + A(0, 0, .2)), (0, 0, 0)))
show(K, 'fx_rays', (6, .2, tuple(BK - A(0, 0, .6)), (0, 0, 0)), (18, 1.25, tuple(BK), (0, 40, 0)), (32, 1.35, tuple(BK), (0, 80, 0)), (41, 0, tuple(BK), (0, 110, 0)))
show(K, 'fx_puff', (1, .4), (8, 1.3), (18, 1.55, (0, 0, .06)), (26, 0, (0, 0, .12)))
m.play('summon', SUM, {0: BOW, 14: BOW, 24: LOOK, 30: LOOK, 38: TWIRL, 47: TWIRL, SUM: READY}, K, works(spin={0: 0, 36: 0, 39: 90, 42: 270, 45: 450, 48: 630, 51: 720, 99: 720}))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 18, -7), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=-3, zoom=1.04), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
