"""Maridelle, Tidecaller Captain: a sea captain in a long ocean-blue coat. Her closed helmet is a shell with fins, over it the wings of a manta
spread as the brim of her hat; a long wavy tail of white hair. A sabre of clear water in a guard of coral; the tide comes when she calls.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('maridelle', 'Maridelle, Tidecaller Captain', H=2.5, build='f', deck='Fish', type='Fish', attribute='WATER', level=6, atk=2300, defense=2000,
          accent='#5fe0ff', range='melee', reach=3.3,
          lore='No harbour has ever seen her ship, for she does not need one. '
               'When she raises her blade the tide goes out, and those who know the coast begin to run.')
U = m.U
B0, B1, B2, B3 = '#0d2a66', '#1b57b4', '#4b97ea', '#a9dcff'              # ocean blue, dark to light
INK = '#0c1430'
PE, PE2 = '#eef5ff', '#a9c4ea'                                           # pearl
C0, C1, C2 = '#9c1f2c', '#f0503c', '#ffa184'                             # coral
HAIR = ('#7d98c6', '#dde9fa', '#ffffff')
EYE, AQ = '#8df2ff', '#7fe6f7'
FOAM, AQUA, SEA, ABYSS = '#f4feff', '#8fe9fb', '#2f9ce8', '#174fae'
V = A

m.hands(left=45, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U + _a * .08 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK)


def mix(a, b, t):
    """Like the kit's, but either colour may be a row of colours."""
    q = [c if isinstance(c, np.ndarray) and c.ndim > 1 else rgb(c) for c in (a, b)]
    t = np.asarray(t, float)
    t = t[..., None] if t.ndim else t
    return q[0] * (1 - t) + q[1] * t


def unit3(n):
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def shell(R=.2, spread=68, dome=.06, ribs=7, relief=.011, thick=.013, nv=10, k=5, lip=.0, wide=1.0, rim=None, cols=(PE, PE2, B2, GOLD)):
    """A scallop: hinge at the origin, fanning out along -Z, its back towards -Y."""
    nu, rim = ribs * k, R * .055 if rim is None else rim
    a = np.linspace(-1, 1, nu + 1)
    v = np.concatenate([np.linspace(.07, .82, nv - 5), [.86, .885, .92, .965, 1]])            # rows gather at the rim
    A, W = np.meshgrid(a, v)
    wave = np.cos(A * math.pi * ribs)                 # +1 in the grooves at both edges of the fan
    wave = -wave if ribs % 2 == 0 else -wave
    rib = .5 + .5 * -np.cos((A + 1) * math.pi * ribs)
    r = R * W * (.62 + .38 * np.maximum(np.cos(A * math.pi * .5), 0) ** .55 + .022 * (rib - .5) * W)
    th = np.radians(A * spread)
    x, z = r * np.sin(th) * wide, -r * np.cos(th)
    y = -(dome * np.sin(np.pi * (.12 + .74 * W) ** .85) * (1 - .55 * A ** 2) + relief * rib ** .8 * np.sin(np.pi * np.minimum(W * .62, 1)) * smoothstep(W, .885, .82) + rim * smoothstep(W, .86, .895) * smoothstep(W, 1.04, .96) + lip * W ** 4)
    P = np.stack([x, y, z], -1)
    top = P.reshape(-1, 3)
    du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0)
    N = unit3(np.cross(du, dv).reshape(-1, 3))
    if N[:, 1].mean() > 0:
        N = -N
    V2 = np.vstack([top, top - N * thick])
    n, c = nv, nu + 1
    f1 = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(n - 1) for j in range(c - 1)]
    o = n * c
    loop = [j for j in range(c)] + [i * c + c - 1 for i in range(1, n)] + [(n - 1) * c + j for j in range(c - 2, -1, -1)] + [i * c for i in range(n - 2, 0, -1)]
    f2 = [tuple(q + o for q in x)[::-1] for x in f1]
    side = [(loop[i], loop[(i + 1) % len(loop)], loop[(i + 1) % len(loop)] + o, loop[i] + o) for i in range(len(loop))]
    g = Geo(V2, f1 + f2 + side, sharp=60)
    nn = g.normals()
    if (nn[:o] * N).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    ww, rr = np.tile(W.ravel(), 2), np.tile(rib.ravel(), 2)
    g.paint(cols[0]).tint(cols[1], (1 - smoothstep(rr, .05, .55)) * smoothstep(ww, 1.0, .5) * .9).tint(cols[2], smoothstep(ww, .42, .08) * .8)
    g.tint('#c9f3ee', smoothstep(np.abs(ww - .66), .075, .03) * .45).tint(cols[3], smoothstep(ww, .855, .89))
    return g.use('bone').surface('smooth', 1, .4)


BLUE_ = (B2, B1, B0, GOLD)
PEARL_ = (PE, PE2, B2, GOLD)

# ---------------------------------------------------------------- helmet: a closed shell with fins
m.HAIRC = HAIR
F = m.helm((B0, B1, B2), eye=EYE, slant=.46, brow_=(PE2, PE), crest=False, keel=.075)
F.draw([(0, 149.0), (0, 146), (0, 142.5)], off=.085, r=.010)
for q_ in (1, -1):
    for k, (up1, L, wd) in enumerate(((.42, .98, .34), (.02, .84, .32), (-.42, .62, .27))):      # three fins behind each temple
        o = m.HC + A(q_ * .40, .05 + .04 * k, -.03 - .12 * k) * U
        d = unit(A(q_ * .62, 1, up1))
        nr = unit(A(q_, -.45, .10))
        m.add(tone(petal(o, d, nr, L * U, wd * U, -20, bud(14, .62, .60, .36), .026 * U, -.22, 16, 22, .016), [(0, B0), (.45, B1), (.85, B2), (1, B3)], B0, GOLD, .11, B3, .06).use('bone'), 'head')
    a_ = m.HC + A(q_ * .465, -.03, -.07) * U
    m.add(shell(.27 * U, 66, .055 * U, 5, .012 * U, .018 * U, 10, 5, cols=PEARL_).aim(a_ + A(0, .02, -.10) * U, unit(A(0, -.30, -1)), unit(A(q_, -.25, .05))), 'head')
    m.jewel((a_ + A(q_ * .055, -.03, -.09) * U, unit(A(q_, -.3, .05)), None), .058, C1, rays=0, bone='head')

# ---------------------------------------------------------------- the hat: a manta ray
HO = m.HC + A(0, .03, .31) * U
Rh = np.array(Euler((math.radians(-7), math.radians(-6), 0)).to_matrix())
hat = lambda p: HO + (np.asarray(p, float) @ Rh.T) * U
half = [(0, -.63), (.24, -.65), (.55, -.50), (.92, -.16), (1.28, .20), (1.62, .60), (1.66, .70), (1.56, .70), (1.18, .50), (.80, .50), (.42, .66), (.16, .78), (0, .80)]
ol = spline(np.array([(x, y) for x, y in half] + [(-x, y) for x, y in half[-2:0:-1]] + [half[0]], float), 5)[:-1]
cen = np.array([0, .06])
NQ = np.array([.30, .40, .52, .65, .78, .88, .95, 1.0])


def brim(P2, lift):
    """Height of the brim over the plan: wings swing up, front and back dip and roll."""
    x, y = P2[:, 0], P2[:, 1]
    z = .30 * np.abs(x) ** 1.75 + .16 * smoothstep(-y, .42, .68) * (1 - smoothstep(np.abs(x), .3, .8)) - .10 * smoothstep(y, .3, .85) * (1 - smoothstep(np.abs(x), .5, 1.0))
    return np.column_stack([x, y, z + lift])


rows, qs, top_ = [], [], []
for q, t in [(q, .034 * (1 - .55 * q)) for q in NQ] + [(1.012, 0)] + [(q, -.034 * (1 - .55 * q)) for q in NQ[::-1]]:
    rows.append(hat(brim(cen + (ol - cen) * q, t)))
    qs.append(q); top_.append(t > 0)
g = rings(rows)
k_ = len(ol)
qv, tv = np.repeat(qs, k_), np.repeat(top_, k_)
pv = np.vstack([cen + (ol - cen) * q for q in qs])
g.col[:, :3] = ramp([(0, B0), (.55, B1), (1, B2)], np.clip((np.hypot(pv[:, 0], pv[:, 1]) - .4) / 1.2, 0, 1))
marks = np.zeros(len(pv))                                                # the pale shoulder marks of a manta
marks = np.maximum(marks, smoothstep(np.abs(np.hypot((np.abs(pv[:, 0]) - .66) / 1.0, (pv[:, 1] + .02) / .62) - .30), .10, .05) * (pv[:, 1] < .06))
g.tint(PE, marks * tv * .9).tint(B3, (~tv) * .55 * smoothstep(qv, .4, .8))
m.add(g.use('cloth'), 'head')
E_ = hat(brim(cen + (ol - cen) * 1.012, 0))
m.add(cord(E_, np.column_stack([ol - cen, 0 * ol[:, 0]]), .021 * U, 1, True, None, GOLD), 'head')
m.add(cord(hat(brim(cen + (ol - cen) * .90, .022)), np.tile(UP, (k_, 1)), .0085 * U, .8, True, None, GOLD), 'head')
for q_ in (1, -1):                                                       # ribs of the wings, and the two curled lobes in front
    for (x0, y0), (x1, y1) in (((.42, -.10), (1.38, .42)), ((.46, .06), (1.10, .44)), ((.42, .22), (.74, .46))):
        s_ = np.linspace(0, 1, 14)[:, None]
        P2 = np.array([[x0, y0]]) * (1 - s_) + np.array([[x1, y1]]) * s_ + np.array([[0, -.05]]) * np.sin(pi * s_)
        m.add(cord(hat(brim(P2 * [q_, 1], .030)), np.tile(UP, (14, 1)), .013 * U * np.linspace(1.2, .5, 14), .8, False, None, B3, 6, 'bone'), 'head')
    P3 = [(q_ * .20, -.60, .20), (q_ * .27, -.76, .22), (q_ * .30, -.92, .30), (q_ * .24, -1.00, .42), (q_ * .16, -.96, .50), (q_ * .15, -.88, .49)]
    m.add(rod(hat(P3), np.array([.060, .066, .058, .046, .032, .014]) * U, 14, 6).paint(tuple(mix(B2, B3, .3))).use('cloth'), 'head')
TP = [(0, .74, -.09), (.02, 1.10, -.12), (.05, 1.50, -.04), (.02, 1.90, .16), (-.06, 2.18, .42)]      # the ray's tail trails behind as a plume
TC = m.chain('ray', list(hat(TP[1:])), 'head')
m.soft.append(dict(bones=TC, w=.42, amp=3.0, phase=1.0))
g = rod(hat(TP), np.array([.075, .055, .040, .028, .012]) * U, 12, 8)
f_ = (g.v - hat([TP[0]])[0]) @ unit(hat([TP[-1]])[0] - hat([TP[0]])[0])
g.grad(B1, B3, unit(hat([TP[-1]])[0] - hat([TP[0]])[0]))
g.skin(['head'] + TC, 4)
m.add(g.use('cloth'))
# crown: a round whorl with a coral band
cr = lathe([(.485, -.06), (.500, .02), (.490, .14), (.470, .24), (.42, .35), (.32, .43), (.18, .475), (0, .485)], 64, 2, 180)
a_ = np.arctan2(cr.v[:, 1], cr.v[:, 0]); r_ = np.hypot(cr.v[:, 0], cr.v[:, 1])
wh = .5 + .5 * cos(a_ * 7 + r_ * 5.5)
cr.v[:, :2] *= (1 + .030 * (wh - .5) * smoothstep(cr.v[:, 2], .16, .30))[:, None]
cr.v[:, 2] += .020 * (wh - .5) * smoothstep(cr.v[:, 2], .20, .34) * smoothstep(r_, .02, .15)
cr.col[:, :3] = ramp([(0, B0), (.5, B1), (1, B2)], np.clip(.25 + .75 * wh, 0, 1))
cr.v = hat(cr.v)
m.add(cr.use('cloth'), 'head')
t_ = np.linspace(0, 2 * pi, 64, endpoint=False)
rg = lambda r, z: hat(np.column_stack([r * cos(t_), r * sin(t_), np.full(64, z)]))
b_ = rings([rg(.495, .055), rg(.530, .065), rg(.533, .11), rg(.530, .155), rg(.480, .165)])
m.add(b_.paint(C1).tint(C2, np.repeat([0, .5, 0, .5, 0], 64)).use('cloth'), 'head')
for r, z, w in ((.530, .062, .012), (.525, .160, .012)):
    m.add(cord(rg(r, z), np.column_stack([cos(t_), sin(t_), 0 * t_]), w * U, 1, True, None, GOLD), 'head')
o = hat([(0, -.60, .135)])[0]; n_ = unit(Rh @ A(0, -1, .22))               # the badge on the turned-up front: a scallop on crossed coral
for q_ in (1, -1):
    for P3 in ([(q_ * .02, -.585, .10), (q_ * .16, -.60, .24), (q_ * .30, -.59, .33)], [(q_ * .15, -.60, .23), (q_ * .15, -.61, .33), (q_ * .19, -.61, .41)], [(q_ * .22, -.60, .28), (q_ * .32, -.59, .26), (q_ * .40, -.57, .27)]):
        m.add(rod(hat(P3), np.array([.026, .024, .026]) * U, 10, 5).paint(tuple(mix(C1, C2, .25))).use('bone'), 'head')
m.add(shell(.34 * U, 64, .060 * U, 7, .014 * U, .022 * U, 11, 5, cols=PEARL_).aim(o + n_ * .03 * U, -unit(Rh @ A(0, .22, 1)), n_), 'head')
m.jewel((o + n_ * .075 * U + UP * .03 * U, n_, None), .062, '#38d8ff', rays=0, bone='head')

# ---------------------------------------------------------------- hair: a long wavy tail, and a lock over her right shoulder
kn = m.HC + A(0, .47, -.02) * U
kd = unit(A(0, 1, -.35))
m.add(lathe([(.10 * U, -.06 * U), (.165 * U, -.06 * U), (.182 * U, .02 * U), (.160 * U, .11 * U), (.10 * U, .12 * U)], 28, 2, 180).aim(kn, kd, UP).paint(GOLD).use('metal'), 'head')
m._tail('tail', [kn - kd * .03 * U, kn + A(0, .24, -.12) * U, kn + A(.10, .52, -.62) * U, kn + A(-.12, .74, -1.25) * U, kn + A(.10, .92, -1.72) * U, kn + A(-.06, 1.16, -2.10) * U], .27 * U, HAIR, 4, 9)
m._tail('lock', [m.HC + A(-.33, .20, -.22) * U, m.HC + A(-.46, .08, -.55) * U, m.HC + A(-.44, -.30, -.92) * U, m.HC + A(-.40, -.52, -1.40) * U, m.HC + A(-.48, -.55, -1.90) * U, m.HC + A(-.40, -.62, -2.25) * U], .115 * U, HAIR, 9, 5)

# ---------------------------------------------------------------- body: pearl waistcoat plate, coat over it, sash and belt
m.gorget((B0, B2), 2, high=140.6, point=3.0)
front = lambda c: lo(c.z - 92, 130.0 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3, c.trunk + 1)
m.shell(front, .018, lambda c: ramp([(0, PE2), (1, PE)], (c.z - 95) / 32), GOLD, mat='bone')
for k in range(4):                                                       # scalloped rows on the waistcoat, as on a fish
    m.shell(lambda c, k=k: lo(c.z - (98.0 + 5.0 * k) - 1.3 * np.abs(cos(c.ax * .55)), 105.2 + 5.0 * k - c.z, 9.5 - c.ax, -c.y + 1), .030 + .004 * k,
            lambda c, k=k: ramp([(0, B2), (1, PE)], (c.z - (98 + 5 * k)) / 6), None, mat='bone', relax=2)
p, nn, w = m.spot(0, 122.5)
m.add(shell(.30 * U, 66, .045 * U, 5, .012 * U, .018 * U, 10, 5, cols=BLUE_).aim(p + nn * .06 * U + UP * .10 * U, unit(A(0, -.08, -1)), unit(nn)), 'chest')
m.jewel((p + nn * .10 * U + UP * .02 * U, unit(nn + A(0, 0, .15)), w), .068, C1, rays=0, tall=1.2)
op = lambda c: c.ax - 4.6 - .22 * np.maximum(c.z - 106, 0) + 60 * (c.y > 0)          # the coat stands open
m.shell(lambda c: lo(c.z - 95, 134 - c.z, c.trunk + 1, op(c)), .060, lambda c: ramp([(0, B0), (.5, B1), (1, B1)], (c.z - 95) / 38), GOLD, mat='cloth', double=True)
m.shell(lambda c: lo(c.z - 107, 132.5 - c.z, c.trunk + 1, op(c) - .2, 4.6 - op(c) - .0 * c.z + 2.2 * smoothstep(c.z, 108, 122), -c.y + 1), .088, lambda c: ramp([(0, B0), (1, B2)], (c.z - 107) / 26), GOLD, mat='cloth', trim_r=.010)
for q_ in (1, -1):                                                       # gold buttons and braid down both fronts
    for k in range(4):
        z = 102.5 + 5.6 * k
        x = 6.6 + .22 * max(z - 106, 0) + (1.6 if z > 107 else 0)
        s_ = m.spot(q_ * x, z)
        if s_:
            m.add(lathe([(0, -.02 * U), (.050 * U, -.02 * U), (.056 * U, .012 * U), (.035 * U, .030 * U), (0, .036 * U)], 16, 1, 180).aim(s_[0] + s_[1] * .105 * U, s_[1], UP).paint(GOLD).use('metal'), 'chest' if z > 110 else 'spine')
m.scroll(7.0, 125.5, 2.0, 200, 1.2, -1, back=True, mirror=True, off=.075, r=.0085)
m.draw([(0, 131), (0, 118), (0, 100)], back=True, off=.074, r=.009)
# sleeves with great turned-back cuffs
m.shell(lambda c: lo(c.arm + 1.5, (.60 - c.fo) * 24, (c.up - .55) * 29 + 40 * (c.fo > .02)), .034, lambda c: ramp([(0, B1), (1, B0)], c.fo), None, mat='cloth')
m.shell(lambda c: lo((c.fo - .30) * 24, (.90 - c.fo) * 24, c.arm + 1), .06, lambda c: ramp([(0, B2), (1, B1)], (c.fo - .3) / .6), GOLD, mat='cloth', double=True, trim_r=.014, lift=lambda c: .13 * smoothstep(c.fo, .85, .30))
m.shell(lambda c: lo((c.fo - .84) * 24, (1.05 - c.fo) * 24, c.arm), .030, lambda c: ramp([(0, PE), (1, PE2)], (c.fo - .84) / .2), GOLD, mat='bone')
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    for k, aa in enumerate((-.5, .5)):
        o = m.limb('fore' + n_, np.array([.55]), np.array([aa]), np.array([.135 * U]))[0]
        c_ = (m.P['wrist'] * [q_, 1, 1] + m.P['elbow'] * [q_, 1, 1]) / 2
        m.add(lathe([(0, -.02 * U), (.042 * U, -.02 * U), (.048 * U, .012 * U), (.030 * U, .028 * U), (0, .034 * U)], 14, 1, 180).aim(o, unit(o - c_), UP).paint(GOLD).use('metal'), 'fore' + n_)
# legs: thigh plates, high boots with shell knees
m.shell(lambda c: lo((c.th - .22) * 40, (.80 - c.th) * 40, c.leg + 3), .030, lambda c: ramp([(0, B2), (1, B0)], c.th), GOLD, mat='bone', double=True)
m.shoes(B1, '#141c3a', shaft=.20)
m.shell(lambda c: lo((c.sh - .04) * 37 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.95 - c.sh) * 37, c.leg), .044, lambda c: ramp([(0, B2), (1, B0)], c.sh), GOLD, mat='bone', double=True)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.14]), np.array([0.]), np.array([.06 * U]))[0]
    m.add(shell(.46 * U, 60, .070 * U, 5, .016 * U, .022 * U, 11, 5, cols=PEARL_).aim(o - UP * .16 * U, UP + FRONT * .10, FRONT), 'shin' + n_)
    m.jewel((o - UP * .13 * U + FRONT * .075 * U, unit(FRONT + UP * .1), None), .050, C1, bone='shin' + n_)

# ---------------------------------------------------------------- coat tails, sash, cape
m.skirt(101.5, 3.55, 1.05, gap=1.55, pleats=6, col=(B0, B1), inside='#9fd2fb', off=.09, deep=.060, nb=12, seg=100,
        hem=lambda a: (.90 - .62 * float(smoothstep(abs(a), 1.65, 2.35))) * (1 - .055 * abs(sin(abs(a) * 5))))
m.panel(0, 100, 1.75, .62, (B0, B1), inside=B0, off=.07, tip=.8)
m.panel(.32, 100, 2.35, .34, (C0, C1), inside=C0, off=.27, tip=.75)
m.panel(.60, 100, 1.80, .30, (C0, C1), inside=C0, off=.27, tip=.75)
m.belt(102.5, .20, .075, C1, trim=GOLD, tilt=0, thick=.030, mat='cloth')
m.belt(100.6, .085, .110, '#1a2244', tilt=5, thick=.030)
f_ = m.torso(np.zeros(1), 101.0, np.array([.155 * U]))[0]
m.add(shell(.30 * U, 64, .050 * U, 7, .012 * U, .020 * U, 10, 5, cols=(PE, PE2, B2, GOLD)).aim(f_ + UP * .13 * U, -UP, FRONT), 'hips')
m.jewel((f_ + FRONT * .055 * U + UP * .06 * U, FRONT, None), .058, '#38d8ff', bone='hips')
m.cape((B0, B1), 4.55, 1.15, 1.10, 5, GOLD, 131, inside='#9fd2fb', hem=lambda u: 1 - .06 * abs(sin(u * pi * 2.5)), off=.37, pattern=lambda u, q: float(smoothstep(abs(q - .85), .035, .012)))
for d_ in m.soft:                                                        # cape and coat tails swing together, the cape stays outside
    if d_['bones'][0].startswith('cape'):
        d_.update(gain=.6, amp=1.5, most=26)
    elif d_['bones'][0].startswith('sk'):
        d_.update(most=13)
# the badge on the cape: a manta in gold over a round of coral
zb_ = m.M(A(0, 0, .945))[2]
qb_ = (m.M(A(0, 0, 1.31))[2] - zb_) / (4.55 * U)
BC = A(0, m.torso(pi, 125)[1] + (.37 + .10 * qb_ ** .5 + .55 * qb_ ** 1.5 + .07 * qb_ ** .5 + .055) * U, zb_)
bn = unit(A(0, 1, .13)); bu = unit(UP - bn * bn[2]); bx = np.cross(bu, bn)
Bd = lambda P: BC + np.outer(np.asarray(P, float)[:, 0] * U, bx) + np.outer(np.asarray(P, float)[:, 1] * U, bu)
m.add(lathe([(0, -.05 * U), (.40 * U, -.05 * U), (.42 * U, .0), (.38 * U, .030 * U), (0, .045 * U)], 48, 2, 180).aim(BC, bn, bu).paint(B1).tint(B2, lambda v, n: smoothstep(np.linalg.norm(v - BC, axis=1), .38 * U, .10 * U)).use('bone'), 'capeM2')
t_ = np.linspace(0, 2 * pi, 48, endpoint=False)
m.add(cord(Bd(np.column_stack([.415 * cos(t_), .415 * sin(t_)])) + bn * .012 * U, np.tile(bn, (48, 1)), .024 * U, 1, True, None, GOLD), 'capeM2')
g = flat(np.column_stack([ol[::2, 0] * .19, .02 - ol[::2, 1] * .24]) * U, .030 * U, .020 * U, 3)
gv = g.v.copy()
g.v = BC + np.outer(gv[:, 0], bx) + np.outer(gv[:, 2], bu) + np.outer(-gv[:, 1] + .035 * U, bn)
g.f = [f[::-1] for f in g.f] if np.cross(bx, bu) @ bn < 0 else g.f
m.add(g.paint(GOLD).use('metal'), 'capeM2')
m.add(rod(np.array([Bd([(0, -.16)])[0], Bd([(.03, -.24)])[0], Bd([(-.02, -.33)])[0]]) + bn * .05 * U, np.array([.020, .013, .006]) * U, 8, 5).paint(GOLD).use('metal'), 'capeM2')

# ---------------------------------------------------------------- shoulders: great scallops, gold cords under the left one
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1] + A(-q_ * .10, .02, .16) * U
    for k, (R_, a0, cols_, lf) in enumerate(((.78, -.62, BLUE_, 0), (.60, -.28, PEARL_, .05), (.42, .10, BLUE_, .10)) if q_ > 0 else ((.66, -.55, BLUE_, 0), (.47, -.15, PEARL_, .06))):
        d = unit(A(q_, 0, a0))
        nr = unit(A(-q_ * a0 * .9 + q_ * .12, -.06, 1))
        m.add(shell(R_ * U, 72, .15 * U, 7, .024 * U, .030 * U, 13, 5, cols=cols_).aim(c + A(-q_ * .02 * k, 0, lf) * U, -d, nr), 'upper' + n_)
    m.jewel((c + A(0, 0, .215 if q_ > 0 else .17) * U, unit(A(-q_ * .1, -.25, 1)), None), .075, C1, rays=8, bone='upper' + n_)
# ---------------------------------------------------------------- the sabre: a blade of clear water, a guard of coral
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
if side[1] > 0:
    side = -side                                                         # the edge looks forward
Bp = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
P_ = lambda *q: np.array([Bp(*x) for x in q])
m.bone('sword', Bp(0, 0, .16), Bp(0, 0, 3.4), 'hand.R')
m.add(rod(P_((0, 0, -.26), (.01, 0, 0), (0, 0, .20)), .038 * U, 14).paint(INK).use('skin'), 'hand.R')
h = np.linspace(0, 1, 70)
m.add(cord(g_ + np.outer(.042 * U * cos(h * 40), side) + np.outer(.042 * U * sin(h * 40), pn) + np.outer((-.22 + .40 * h) * U, ax), np.outer(cos(h * 40), side) + np.outer(sin(h * 40), pn), .008 * U, 1, False, None, GOLD), 'hand.R')
CURVE = lambda q: -.52 * q ** 2.0
z = 1 - (1 - np.linspace(0, 1, 34)) ** 1.3
wd = (.105 + .045 * sin(pi * np.clip(z * 1.05, 0, 1))) * np.where(z > .78, np.sqrt(np.maximum(1 - ((z - .78) / .22) ** 2, 0)), 1)
mid = np.array([Bp(CURVE(q) + .02, 0, .24 + 3.05 * q) for q in z])
bl = sweep(mid, pn, U * np.maximum(wd, .004), U * np.maximum(.034 * (1 - .7 * z ** 2), .002), 0, 18, 0, True, .85)
tone(bl, [(0, '#1f7fe0'), (.35, '#4fc4f6'), (.75, '#a8eeff'), (1, '#f2feff')], None, '#effdff', .22)
m.add(bl.use('gem'), 'sword')
for y_ in (1, -1):                                                       # a stream of light runs through the blade
    P = np.array([Bp(CURVE(q) + .02 + .030 * sin(q * 15), y_ * .034 * (1 - .7 * q ** 2), .30 + 2.65 * q) for q in np.linspace(0, 1, 44)])
    m.add(rod(P, np.interp(np.linspace(0, 1, 44), [0, .1, .8, 1], [.004, .016, .012, .002]) * U, 6, 1).paint('#e8feff').use('glow:#8df2ff'), 'sword')
m.add(lathe([(.03 * U, -.05 * U), (.13 * U, -.04 * U), (.155 * U, .0), (.12 * U, .05 * U), (.05 * U, .08 * U)], 28, 2, 180).aim(Bp(0, 0, .21), ax, side).paint(GOLD).use('metal'), 'hand.R')
CO = lambda pts, r: m.add(rod(P_(*pts), np.array(r) * U, 11, 5).paint(tuple(mix(C1, C2, .22))).use('bone'), 'hand.R')
CO([(.06, 0, .22), (.22, .01, .16), (.29, .02, 0), (.24, .01, -.18), (.05, 0, -.28)], [.040, .040, .036, .036, .034])          # the knuckle bow
CO([(.05, .06, .22), (.17, .14, .12), (.21, .17, -.02), (.16, .11, -.17), (.05, .02, -.27)], [.034, .034, .030, .028, .026])
for pts in ([(.18, .01, .18), (.30, .02, .28), (.34, .03, .40)], [(.27, .02, .08), (.40, .03, .12), (.46, .04, .20)], [(.28, .02, -.05), (.40, .02, -.08), (.47, .03, -.04)],
            [(-.05, 0, .22), (-.18, 0, .24), (-.27, 0, .33), (-.30, 0, .43)], [(-.17, 0, .24), (-.28, 0, .20), (-.36, 0, .22)], [(.16, .13, .14), (.22, .24, .22), (.22, .30, .33)]):
    CO(pts, np.linspace(.032, .027, len(pts)))
m.add(ball((.060 * U,) * 3, 18, 12).move(*Bp(0, 0, -.31)).paint(tuple(mix(PE, B3, .3))).use('gem'), 'hand.R')


# ---------------------------------------------------------------- water
def merge_(gs):
    n, vs, fs, cs = 0, [], [], []
    for g in gs:
        vs.append(g.v); cs.append(g.col); fs += [tuple(i + n for i in q) for q in g.f]; n += len(g.v)
    return Geo(np.vstack(vs), fs, np.vstack(cs), gs[0].mat, 180)


merge = merge_


def strip(P, cols, al, closed=False):
    """See-through sheet. P: rows x lanes x 3; cols: rows x lanes x 3 (or one colour to a lane); al: rows x lanes (or to a lane)."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    col = np.zeros((n, k, 4))
    col[..., :3] = np.array([rgb(c) for c in cols])[None] if isinstance(cols[0], str) else np.asarray(cols)
    col[..., 3] = np.broadcast_to(np.asarray(al, float), (n, k))
    f = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1) for i in range(n if closed else n - 1) for j in range(k - 1)]
    return Geo(P.reshape(-1, 3), f, col.reshape(-1, 4), 'fx', 180)


def tongue(pts, r, c0=SEA, c1=FOAM, a0=.75, a1=.95, sides=6, res=3, flat=.55):
    """A drawn-out drop of water along a curve, with a rounded head and a sharp end where r is 0."""
    r = np.asarray(r, float)
    g = tube(pts, np.stack([r, r * flat], 1), sides, res, sharp=180)
    n = len(g.v)
    t = g._p0()[:, 2]
    t = smoothstep(t, t.min(), t.max())
    g.col[:, :3] = mix(c0, c1, t)
    g.col[:, 3] = a0 + (a1 - a0) * t
    return g.use('fx')


def bead(c, r, col=AQUA, a=.9):
    """A round drop with a white glint."""
    g = ball(r, 12, 7).paint(col, a)
    g.tint(FOAM, lambda v, n: smoothstep(n[:, 2] - n[:, 1] * .4, .55, .75))
    return g.move(*c).use('fx')


def ripple(R, w, n=48, a=.95, z=0.0):
    """Flat ring on the ground with a crest of foam."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rs = np.array([R - w, R - w * .35, R, R + w * .30, R + w * .6])
    hs = np.array([0, .5, 1, .5, 0]) * w * .5
    P = np.array([[(q * math.cos(x), q * math.sin(x), z + h) for q, h in zip(rs, hs)] for x in t])
    return strip(P, (SEA, AQUA, FOAM, AQUA, SEA), (0, a * .6, a, a * .7, 0), True)


def crown(at, ax, n, L, r, back=.2):
    """Tongues of water bursting out round an axis, with a drop beyond each."""
    ax = unit(ax)
    x = unit(np.cross(ax, (.13, .2, 1)))
    y = np.cross(ax, x)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        d = x * math.cos(a) + y * math.sin(a)
        l = L * (1 if i % 2 == 0 else .68)
        out.append(tongue([at + d * l * .08 + ax * .10 * L, at + d * l * .45 - ax * .03 * L, at + d * l * .82 + ax * back * .3, at + d * l + ax * back], [r * .5, r * (1 if i % 2 == 0 else .74), r * .65, 0], FOAM, AQUA, .98, .88, res=4, flat=.5))
        out.append(bead(at + d * (l + .10) + ax * (back + .04), r * (.5 if i % 2 == 0 else .36), FOAM if i % 4 else AQUA))
    return merge(out)


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone('fx_' + n, p, p + unit(d) * L, 'root')


def wave(R, H, span, a0, a1, O=A(0, 0, 0), thick=.42, folds=3, turn=0, lean=.10, low=.42, k=39):
    """A standing wave on an arc round O (0 = front): dark foot, clear body, a crest of foam that rolls over outwards."""
    prof = spline([(-.10, .0), (.02, .20), (.04, .46), (-.02, .70), (-.02, .87), (.10, .99), (.27, .99), (.37, .88), (.33, .77), (.24, .76)], 2)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])
    q = d / d[-1]
    n = len(prof)
    P, C, Al = np.zeros((k, n, 3)), np.zeros((k, n, 3)), np.zeros((k, n))
    for j, t in enumerate(np.linspace(-1, 1, k)):
        a = math.radians(turn + span * t)
        e = (1 - abs(t) ** 2.6) ** .75
        h = H * (.05 + .95 * e) * (1 + .05 * math.cos(t * pi * folds))
        r = R + prof[:, 0] * thick * H * (.15 + .85 * e) + lean * prof[:, 1] * H
        P[j] = O + np.stack([math.sin(a) * r, -math.cos(a) * r, prof[:, 1] * h + .012], 1)
        c = mix(ABYSS, SEA, smoothstep(q, .10, .20))
        c = mix(c, AQUA, smoothstep(q, .40, .50))
        fl = smoothstep(math.cos(t * pi * folds * 3), .74, .90) * smoothstep(q, .06, .16) * smoothstep(q, .62, .48)
        c = c * (1 - .6 * fl[:, None]) + rgb(FOAM) * .6 * fl[:, None]
        cr_ = .62 + .035 * math.cos(t * pi * folds * 4)
        lip = np.maximum(smoothstep(q, cr_, cr_ + .03), smoothstep(q, .035, .02))
        C[j] = c * (1 - lip[:, None]) + rgb(FOAM) * lip[:, None]
        Al[j] = np.maximum(low + .28 * fl + .25 * smoothstep(q, .2, .0), .96 * lip)
    return strip(P, C, Al)


# the attack: a low wave carries her, the cut breaks as surf
fxb('ride', (0, .2, 0))
m.add(wave(.95, .62, 128, .7, .9, A(0, .15, 0), .55, 3, 180, .05, .72), 'fx_ride')
fxb('surf', (0, -1.6, 0))
m.add(wave(1.55, 1.75, 62, .6, .9, A(0, -1.15, 0), .50, 3, 0, .16, .62), 'fx_surf')
fxb('surf2', (0, -1.6, 0))
m.add(wave(2.15, .85, 56, .6, .9, A(0, -1.15, 0), .60, 4, 0, .16, .66), 'fx_surf2')
SC = A(0, -1.55, 1.30)
SR = Matrix([[-1, 0, 0], [0, -1, 0], [0, 0, 1]])
for i, (R_, w_, cc) in enumerate(((2.05, .52, ('#ffffff', AQUA, SEA)), (1.72, .16, ('#ffffff', '#ffffff', AQUA)))):
    fxb(f'cut{i}', SC)
    g = crescent(R_, -82, 82, w_, cc, 56, .97)
    g.v = g.v * [-1, -1, 1]; g.f = [f[::-1] for f in g.f]
    g.v[:, 2] += .16 * (g.v[:, 0] / R_)                                  # it falls from her right to her left
    m.add(g.move(*SC), f'fx_cut{i}')
HITP = A(0, -3.35, 1.15)
fxb('crown', HITP)
m.add(crown(HITP, (0, .9, .45), 8, 1.05, .11, .38), 'fx_crown')
fxb('flash', HITP)
m.add(merge_([ball(.20, 16, 10).paint(FOAM, .97).move(*HITP).use('fx'), star(.95, 6, .16, '#ffffff', AQUA).aim(HITP, (0, 1, .5), UP)]), 'fx_flash')
fxb('ring', HITP)
m.add(ripple(.75, .16, 52).aim(HITP, unit(A(0, 1, .5))), 'fx_ring')
fxb('floor', (0, -2.6, .02))
m.add(ripple(1.15, .20, 56).move(0, -2.6, .02), 'fx_floor')
DROP = []
for i in range(9):
    a = pi * (i + .5) / 9
    p0 = A(1.7 * cos(a), -1.3 - 1.75 * sin(a), 1.0)
    fxb(f'drop{i}', p0)
    m.add(merge_([bead(p0 + A(.07 * j, .03 * j, .08 * j), .060 - .013 * j, AQUA if j % 2 else FOAM) for j in range(3)]), f'fx_drop{i}')
    DROP.append(unit(A(cos(a), -.8 * sin(a), 1.1)))
# the guard: a wall of water, her hand flat against it
fxb('wall', (0, -.9, 0))
m.add(wave(1.04, 2.70, 72, .5, .9, A(0, .18, 0), .26, 3, 0, .02, .40, 43), 'fx_wall')
fxb('wall2', (0, -.9, 0))
m.add(wave(1.42, 1.10, 66, .6, .9, A(0, .18, 0), .55, 4, 0, .10, .58), 'fx_wall2')
HP = A(.14, -.92, 1.80)
for i, (R_, w_) in enumerate(((.24, .07), (.46, .09), (.72, .11))):
    fxb(f'palm{i}', HP)
    m.add(ripple(R_, w_, 44).aim(HP, FRONT), f'fx_palm{i}')
fxb('strike', HP + FRONT * .30)
m.add(crown(HP + FRONT * .30, FRONT, 8, .95, .085, .30), 'fx_strike')
for i in range(2):
    fxb(f'set{i}', (0, -.2, .02))
    m.add(ripple(1.25 + .45 * i, .20, 56).move(0, -.2, .02), f'fx_set{i}')


# ---------------------------------------------------------------- posture and moves
def arms(p, tip, sword, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7), lw=None):
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole, lw)
    return p


_g, _al, _pl = m.grip[1]
_fd = np.cross(_al, _pl); _fd = _fd * (1 if _fd @ (m.P['wrist'] - m.P['elbow']) > 0 else -1)
Fq = lambda a, b: Matrix([list(unit(a)), list(unit(unit(b) - unit(a) * (unit(a) @ unit(b)))), list(np.cross(unit(a), unit(unit(b) - unit(a) * (unit(a) @ unit(b)))))]).transposed()
palm = lambda look, fingers: (Fq(look, fingers) @ Fq(_pl, _fd).transposed()).to_quaternion()      # a true left hand: where the palm looks, where the fingers point
REST_H = palm(A(-1, -.10, -.25), A(-.25, -.85, -.45))
HIPL = A(.40, .02, 1.50)
READY = arms(m.stand(1, 8, 1.15, -10), (-.50, -.90, -.40), A(-.62, -.44, 1.30), (.8, -.45, 0), HIPL, (1, .45, .10), (-1, .45, -.35), REST_H)
m.stance(READY)
BREATH = arms(m.stand(1, 11, 1.15, 0), (-.46, -.92, -.34), A(-.63, -.46, 1.335), (.8, -.45, 0), HIPL + A(0, 0, .015), (1, .45, .10), (-1, .45, -.35), REST_H)
BREATH['hips']['loc'] = (.11 * U, 0, -.018 * U); BREATH['chest'] = (-2, 5, 8); BREATH['head'] = (-4, -2, 4)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 28, 70), loop=True, step=3)

ATT, HIT = 66, 29
CALL = arms(m.fight(1, .30, .85, 45, 2, (0, .50)), (-.75, .75, .55), A(-.82, .35, 1.72), (.2, -.2, -1), A(.42, -.62, 1.52), (.8, .2, -.8), (-1, .3, -.3))
S1 = arms(m.fight(-1, .20, .60, 10, 10, (0, -.35)), (-.90, .60, .40), A(-.80, -.10, 1.66), (.2, -.2, -1), A(.45, -.75, 1.45), (.8, .2, -.8), (-1, .3, -.3))
S2 = arms(m.fight(1, .30, .70, 48, 10, (0, -1.15)), (-1, .45, .30), A(-.85, -.75, 1.60), (.2, -.2, -1), A(.42, -1.20, 1.42), (.8, .2, -.8), (-1, .3, -.3))
CUT = arms(m.fight(-1, .80, 1.35, 30, 14, (0, -1.95)), (-.10, -1, .02), A(-.28, -2.05, 1.30), (.3, 0, -1), A(.66, -.55, 1.42), (.6, .5, .5), (-1, .2, -.5))
THRU = arms(m.fight(-1, .82, 1.35, 62, 15, (0, -2.0)), (1, -.35, -.10), A(.50, -1.92, 1.22), (.2, 0, -1), A(.55, .05, 1.35), (.6, .6, .3), (-.7, -.4, -.7))
REST = arms(m.fight(-1, .70, 1.25, 58, 12, (0, -1.9)), (1, -.15, -.25), A(.52, -1.80, 1.18), (.2, 0, -1), A(.55, .05, 1.30), (.6, .6, .3), (-.7, -.4, -.7))
BACK = arms(m.fight(-1, .20, .70, 22, 4, (0, -.55)), (-.35, -.95, -.10), A(-.55, -.80, 1.30), (.8, -.35, -.2), A(.50, -.45, 1.35), (.9, .4, -.3), (-1, .45, -.4))
K = m.blink({}, 54)
show(K, 'fx_ride', (6, (.5, .5, .1), (0, .5, 0)), (12, (1, 1, .9), (0, .25, 0)), (18, 1, (0, -.35, 0)), (HIT - 4, 1.05, (0, -1.15, 0)), (HIT + 1, (1.1, 1.1, .7), (0, -1.65, 0)), (HIT + 7, (1.15, 1.15, .1), (0, -1.75, 0)))
show(K, 'fx_cut0', (HIT - 3, (.55, .55, .6), (0, .25, 0), (0, 0, -70)), (HIT, 1, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.10, (0, -.12, 0), (0, 0, 16)), (HIT + 8, (1.15, .55, 1), (0, -.35, 0), (0, 0, 24)))
show(K, 'fx_cut1', (HIT - 2, .6, (0, .2, .06), (0, 0, -80)), (HIT + 1, 1.05, (0, 0, .06), (0, 0, 4)), (HIT + 6, (1.15, .5, 1), (0, -.3, .06), (0, 0, 24)))
show(K, 'fx_surf', (HIT - 2, (.55, .55, .12), (0, .55, 0)), (HIT + 2, (.95, .95, 1.0), (0, .05, 0)), (HIT + 6, (1.10, 1.10, 1.08), (0, -.30, 0)), (HIT + 12, (1.22, 1.25, .75), (0, -.65, 0)), (HIT + 18, (1.30, 1.35, .10), (0, -.90, 0)))
show(K, 'fx_surf2', (HIT + 1, (.6, .6, .1), (0, .4, 0)), (HIT + 5, 1, (0, 0, 0)), (HIT + 10, 1.12, (0, -.35, 0)), (HIT + 17, (1.25, 1.3, .1), (0, -.7, 0)))
show(K, 'fx_flash', (HIT, .4), (HIT + 2, 1.2), (HIT + 6, .05))
show(K, 'fx_crown', (HIT, .3), (HIT + 3, 1.0), (HIT + 8, 1.2, (0, -.05, .05)), (HIT + 12, (1.1, .2, 1.1), (0, -.05, -.15)))
show(K, 'fx_ring', (HIT + 1, .3), (HIT + 6, 1.4), (HIT + 11, 2.0))
show(K, 'fx_floor', (HIT + 3, .3), (HIT + 10, 1.2), (HIT + 19, 1.7))
for i, d in enumerate(DROP):
    show(K, f'fx_drop{i}', (HIT + 1 + i % 3, .5), (HIT + 6 + i % 3, 1.2, tuple(d * .55 + A(0, 0, .10))), (HIT + 12 + i % 3, 1.0, tuple(d * .95 - A(0, 0, .15))), (HIT + 18 + i % 3, .2, tuple(d * 1.2 - A(0, 0, .95))))
for f_, r_ in ((12, 0), (HIT - 6, 14), (HIT, 24), (HIT + 13, 24), (54, 8), (60, 0)):        # the hair flies clear of the cape
    K.setdefault(f_, {})['tail1'] = (r_, 0, 0)
m.play('attack', ATT, {9: CALL, 12: CALL, 17: S1, 23: S2, HIT - 1: CUT, HIT + 3: THRU, HIT + 13: REST, 54: BACK}, K, hit=HIT)

DEF, GA, GB = 66, 15, 47
FLAT = palm(FRONT, UP + A(.15, 0, 0))
RAISE = arms(m.fight(1, .45, .95, 28, 6, (0, .15)), (-.55, .60, -.55), A(-.72, .12, 1.22), (.4, -.4, -.6), A(.10, -1.21, 1.42), (1, .1, -.5), (-1, .5, -.2), FLAT)
SWEEP = arms(m.fight(1, .60, .95, 38, 12, (0, .30)), (-.55, .60, -.35), A(-.74, .15, 1.10), (.4, -.4, -.6), A(.30, -.70, .85), (1, .2, -.2), (-1, .5, -.2), FLAT)
PUSH = arms(m.fight(1, .62, 1.05, 32, 14, (0, .35)), (-.55, .60, -.55), A(-.72, .22, 1.12), (.4, -.4, -.6), A(.10, -1.14, 1.40), (1, .1, -.5), (-1, .5, -.2), FLAT)
K = m.blink({}, 27, 58, shut=.35)
show(K, 'fx_wall', (GA - 7, (.95, .95, .05)), (GA - 2, (1, 1, .75)), (GA + 2, (1.02, 1.02, 1.08)), (GA + 5, 1), (26, 1), (28, (1.05, .96, .93)), (32, (1, 1, 1.03)), (GB, 1), (GB + 4, (1.02, 1.05, .55)), (GB + 8, (1.05, 1.1, .05)))
show(K, 'fx_wall2', (GA - 4, (.9, .9, .05)), (GA + 2, (1, 1, 1.12)), (GA + 6, 1), (26, 1), (29, (1.08, 1.08, 1.15)), (34, 1), (GB, 1), (GB + 8, (1.1, 1.15, .05)))
for i in range(3):
    show(K, f'fx_palm{i}', (GA + 1 + 2 * i, .2), (GA + 6 + 2 * i, 1), (25, 1), (28 + i, 1.45), (33 + i, 1), (GB - 3, 1), (GB + 1, .1))
show(K, 'fx_strike', (25, .3), (28, .95), (33, 1.2), (37, (1.15, .2, 1.15)))
show(K, 'fx_set0', (GA - 5, .3), (GA + 3, 1.2), (GA + 10, 1.6)); show(K, 'fx_set1', (27, .4), (34, 1.1), (41, 1.4))
m.play('defend', DEF, {6: SWEEP, GA: RAISE, 24: RAISE, 28: PUSH, 34: RAISE, GB: RAISE}, K, guard=(GA, GB))



# ---------------------------------------------------------------- summon: on one knee in the surf, both hands to the sabre; she rises and lifts it
SUM = 60


def kneel(drop, lean, head):
    p = m.fight(1, 1, 1, 14, lean)
    p['hips'] = dict(rot=(lean * .5, 0, -10), loc=(0, .10 * U, -drop * U))
    p['head'] = (head, 0, 4)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.40 * U, -1.45 * U, an), (.30, -1, .2), 8)
    m.place(p, 'leg.R', (-.38 * U, 1.75 * U, an + .16 * U), (-.18, -1, -.35), Euler([math.radians(a) for a in (52, 0, -8)], 'XYZ').to_quaternion())
    return p


KNEE = arms(kneel(1.72, 14, 16), (.10, -.42, -1), A(-.18, -.78, 1.02), (-.2, .9, -.3), A(.22, -.62, 1.02), (.9, .1, -.4), (-1, .1, .1), palm(A(-.8, .5, -.4), A(-.5, -.7, -.2)))
WAKE = arms(kneel(1.66, 10, 2), (.10, -.42, -1), A(-.18, -.78, 1.05), (-.2, .9, -.3), A(.22, -.62, 1.05), (.9, .1, -.4), (-1, .1, .1), palm(A(-.8, .5, -.4), A(-.5, -.7, -.2)))
RISE = arms(m.fight(1, .45, .95, 16, 6, (0, .05)), (-.80, -.80, .10), A(-.58, -.70, 1.50), (.4, -.5, -.6), A(.50, -.42, 1.45), (.9, .3, -.3), (-1, .3, -.4))
SKY = arms(m.stand(1, 2, 1.25, -4), (-.10, -.16, 1), A(-.46, -.46, 2.02), (.8, -.6, 0), A(.55, -.20, 1.42), (.9, .3, -.3), (-1, .2, -.3))
SKY['chest'] = (-6, 4, 2); SKY['head'] = (-8, 0, -2)
DOWN = arms(m.stand(1, 6, 1.15, -8), (-.55, -.80, .30), A(-.66, -.52, 1.42), (.8, -.5, 0), HIPL + A(.08, -.02, .04), (1, .45, .10), (-1, .4, -.35), REST_H)
K = {}
show(K, 'fx_ride', (1, (.8, .8, .15)), (6, (1, 1, .7), (0, 0, 0), (0, 0, 40)), (16, (1.05, 1.05, 1), (0, 0, 0), (0, 0, 150)), (25, (1.15, 1.15, 1.25), (0, 0, 0), (0, 0, 260)), (33, (1.3, 1.3, .6), (0, 0, 0), (0, 0, 320)), (38, (1.4, 1.4, .08), (0, 0, 0), (0, 0, 350)))
show(K, 'fx_set0', (4, .3), (12, 1.2), (19, 1.6)); show(K, 'fx_set1', (24, .4), (31, 1.2), (39, 1.6))
m.play('summon', SUM, {0: KNEE, 10: KNEE, 16: WAKE, 25: RISE, 34: SKY, 40: SKY, 50: DOWN, SUM: READY}, K)


def slim(g, n):
    """Fewer triangles for a big hidden or even surface; every new point takes the weights of the nearest old one."""
    if sum(len(f) - 2 for f in g.f) <= n:
        return
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.asarray(x)[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        b = set(g.w[1])
        if not g.fx and k > 2500 and b == {'head'} and g.mat == 'bone':
            slim(g, 4200 if k > 8000 else 2300)
        elif not g.fx and g.mat == 'skin' and k > 5000:
            slim(g, 5200)
        elif not g.fx and b in ({'shin.L'}, {'shin.R'}) and k > 3000:
            slim(g, 1900)
        elif not g.fx and g.mat == 'metal' and 700 < k < 1500 and 'sword' not in b:
            slim(g, int(k * .62))
        elif not g.fx and b in ({'upper.L'}, {'upper.R'}) and k > 1500:
            slim(g, 1350)
        elif not g.fx and g.mat == 'cloth' and 5000 < k < 8000:
            slim(g, int(k * .76))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 3), ('body', 160, 8), ('head', 22, 1), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=1, zoom=1.2), ao_tint='#8fa4cf', ao=0 if '--draft' in sys.argv else .5)
