"""Maestrigon, the Hand behind the Curtain - Puppet deck, the boss. A lord of the haunted theatre in carved armour: a horned helm with nothing in it but two lights,
two halves of a great curtain spread from his shoulders like wings, and ten strings of light on ten claws."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('maestrigon', 'Maestrigon, Hand behind the Curtain', deck='Puppet', attribute='DARK', type='Spellcaster', level=8, atk=3000, defense=2500, range='ranged', accent='#ffd98a',
           lore='The last master of the travelling stage left his gloves, his mask and his mantle on a nail. In the morning they had gone, and the theatre with them.')
LO, HI = .2, 3.2
V3 = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
K = 1.72
Rb = turn3(12, 0, -14)                                    # he leans over his stage and turns a little
WAI = V3(0, .16, 1.62)
at = lambda x, y, z: WAI + Rb @ (V3(x, y, z) * K)
NECK = at(0, -.01, .46)
Rn = frame3((.08, -1, -.24))
SH = {'.L': at(.235, 0, .37), '.R': at(-.235, 0, .37)}
EL = {'.L': SH['.L'] + V3(.40, -.14, -.42), '.R': SH['.R'] + V3(-.50, -.10, -.02)}
WR = {'.L': EL['.L'] + V3(.12, -.54, .06), '.R': EL['.R'] + V3(-.14, -.40, .42)}
HD = {'.L': (.10, -.92, -.10), '.R': (-.10, -.90, .02)}
UPV = {'.L': (.12, -.1, 1), '.R': (-.15, -.30, 1)}
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', WAI - (0, 0, .4), WAI + (0, 0, .3), 'root')
m.bone('head', NECK, NECK + V3(0, -.05, .5), 'body')
for q in ('.L', '.R'):
    m.bone('arm1' + q, SH[q], EL[q], 'body')
    m.bone('arm2' + q, EL[q], WR[q], 'arm1' + q)
    m.bone('hand' + q, WR[q], WR[q] + unit(HD[q]) * .25, 'arm2' + q)
HEM = {'hemF': (0, -1), 'hemB': (0, 1), 'hem.L': (1, 0), 'hem.R': (-1, 0)}
for n, (x, y) in HEM.items():
    m.bone(n, (x * .42, .16 + y * .34, 1.15), (x * .92, .20 + y * .80, .25), 'body')

# ---- the skirt of the mantle: heavy pleats, torn below, open in front over plates
SEG, NV = 108, 13
TH = np.linspace(0, 2 * np.pi, SEG, endpoint=False)
rs = np.random.RandomState(4)
T18 = .5 + .5 * np.where(np.arange(18) % 2, .15 + .5 * rs.rand(18), .75 + .25 * rs.rand(18))
tr_ = np.interp(TH, np.linspace(0, 2 * np.pi, 19), np.r_[T18, T18[0]])
rowsv = []
for i, v in enumerate(np.linspace(0, 1, NV)):
    r = np.interp(v, [0, .25, .6, 1], [.29, .40, .66, 1.02])
    z = 1.60 - v * (1.12 + .40 * tr_)
    f_ = 1 + S(v, .1, .8) * (.11 * np.cos(TH * 12) + .04 * np.cos(TH * 5 + 1))
    rowsv.append(np.stack([r * f_ * np.cos(TH) * 1.05, .17 + .04 * v + r * f_ * np.sin(TH) * .90, z], 1))
sk = Geo(np.concatenate(rowsv), [(i * SEG + j, (i + 1) * SEG + j, (i + 1) * SEG + (j + 1) % SEG, i * SEG + (j + 1) % SEG) for i in range(NV - 1) for j in range(SEG)], sharp=180)
sk.p0 = np.stack([np.tile(np.cos(TH), NV), np.repeat(np.linspace(0, 1, NV), SEG), np.tile(np.sin(TH), NV)], 1)
sk = velvet(sk.solidify(.03))
def skirt(t):
    a, v = np.arctan2(t.z, t.x), t.y
    out_ = S(t.wx * t.n[:, 0] + (t.wy - .18) * t.n[:, 1], -.05, .05)
    fd = .5 + .5 * np.cos(a * 12)
    t.paint(WINE)
    n = 12
    c = ((a * n / (2 * np.pi)) + .5) % 1 - .5
    lz = np.abs(c) * 2 + np.abs(v - .74) / .13
    t.paint('#4c0e2c', S(v, .30, .75) * .6)
    t.paint('#a3295a', t.soft((.80 - lz) * .12)).paint(GOLD, t.soft((.92 - lz) * .12) - t.soft((.80 - lz) * .12))
    t.shade(.62, (1 - fd) ** 1.5 * S(v, .05, .5), JET).light(.18, S(fd, .80, 1) * S(v, .1, .5), '#ff7aa0')
    e = t.soft(v - .945)
    t.paint(GOLD, e).shade(.5, e * (1 - fd), OLD)
    t.paint(GOLD, t.soft(.010 - np.abs(v - .905)))
    t.paint(JET, 1 - out_)
    shade_all(t, .1, 2.2, .66, NIGHT, .35)
a_ = np.arctan2(sk.p0[:, 2], sk.p0[:, 0])
low = S(sk.p0[:, 1], .22, .72)
m.own(sk.brush(skirt), ['body', 'hemF', 'hemB', 'hem.L', 'hem.R'], np.stack([1 - low] + [np.clip(np.cos(a_ - b), 0, 1) ** 2 * low for b in (-np.pi / 2, np.pi / 2, 0, np.pi)]))

# ---- breastplate with the great core of light
def breast(t):
    x, y, z = t.wx / K, t.wy / K, t.wz / K
    so = lambda d: t.soft(d * K)
    fr = S(-t.n[:, 1], -.1, .2)
    t.paint(WINE)
    grain(t, 'z', .09, NIGHT, .14)
    rib = z - (.17 - .30 * np.abs(x)) * fr - .16 * (1 - fr)
    t.paint(JET, so(-rib))
    for i in range(3):
        l = so(.020 - np.abs(z - .015 - i * .052 + .10 * np.abs(x))) * so(-rib - .010)
        t.paint(DEEP, l).raise_(.014, l)
        t.paint(GOLD, so(.0035 - np.abs(z + .004 - i * .052 + .10 * np.abs(x))) * so(-rib - .010))
    g = so(.012 - np.abs(rib))
    t.paint(GOLD, g).raise_(.012, g)
    for sg in (1, -1):
        for a, w in (([(.075, .200), (.150, .262), (.210, .365)], .013), ([(.105, .185), (.170, .235), (.222, .300)], .008), ([(.055, .400), (.105, .385), (.150, .345)], .008)):
            l = t.line([(sg * p * K, q * K) for p, q in a], w * K, taper=.7)
            t.paint(GOLD, l).raise_(.006, l)
    sign(t, (0, .235 * K), .24 * K, 'back', raised=.010)
    t.shade(.5, S(np.abs(x), .10, .23) * .7, NIGHT)
    shade_all(t, 1., 2.7, .8, NIGHT, .45)
tk = hull([(-.05, .115, .105, .105, 0), (.04, .108, .095, .095, .01), (.13, .135, .112, .108, .025), (.24, .195, .145, .122, .060), (.34, .235, .155, .132, .062), (.41, .185, .115, .115, .025), (.46, .085, .075, .08, 0)], 44)
tk.v *= K
m.add(place(tk, Rb, WAI, breast), 'body')
GO, GR = at(0, -.205, .285), Rb @ turn3(-10)
OL = [(0, -.29), (.13, -.09), (.20, .06), (.105, .165), (0, .225), (-.105, .165), (-.20, .06), (-.13, -.09)]
m.add(place(plate([(x * 1.22, z * 1.20) for x, z in OL], .06, .03, 3).use('metal'), GR, GO, lambda t: t.paint(GOLD).shade(.5, t.hollow, UMBER)), 'body')
m.add(place(gem([(x * .84, z * .84) for x, z in OL], .075).move(0, -.045, 0), GR, GO), 'body')
for sg in (1, -1):                                        # four claws of gold hold the stone
    for a, b, c in (((.24, .19), (.17, .13), (.075, .055)), ((.20, -.17), (.13, -.13), (.05, -.05))):
        h = tube([V3(sg * a[0], -.02, a[1]), V3(sg * b[0], -.095, b[1]), V3(sg * c[0], -.128, c[1])], [.034, .028, 0], 10, 4, sharp=180).use('metal')
        m.add(place(h, GR, GO, lambda t: t.paint(GOLD).shade(.4, t.hollow, UMBER)), 'body')

# plates over the hips, one long one in front with the sign
for a, w, L, big in ((0, .40, 1.02, 1), (52, .34, .62, 0), (-52, .34, .62, 0), (104, .34, .50, 0), (-104, .34, .50, 0)):
    r = math.radians(a)
    n, s_ = V3(math.sin(r), -math.cos(r), 0), V3(math.cos(r), math.sin(r), 0)
    c = [[n * .24 + s_ * k * w * .40 + V3(0, 0, .02), n * .33 + s_ * k * w * .54 + V3(0, 0, -.14), n * (.47 - .05 * abs(k)) + s_ * k * w * .50 + V3(0, 0, -.12 - L * .50), n * (.62 - .05 * abs(k)) + s_ * k * w * .16 + V3(0, 0, -.02 - L * (1.02 - .16 * abs(k)))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c, .032, 4, 3)
    def mark(t, u, v):
        w0, n0 = t.w, t.n
        t.w = np.stack([u, u * 0, -v], 1).astype(np.float32); t.n = np.tile(np.array([0, -1., 0], np.float32), (len(u), 1))
        sign(t, (0, -.42), .30)
        t.w, t.n = w0, n0
    m.add(place(sh, turn3(0, 0, -8), V3(0, .17, 1.60), gilded(sh, WINE, .034, pattern=mark if big else None, lo=.4, hi=2.2)), 'body')

# ---- helm: a high prow, open below the brow: inside only darkness and two lights
HO = NECK + Rn @ V3(0, -.05, .05)
def helmp(t):
    x, y, z = t.wx / K, t.wy / K, t.wz / K
    so = lambda d: t.soft(d * K)
    fr = S(-t.n[:, 1], -.25, .05)
    t.paint(WINE)
    grain(t, 'z', .09, NIGHT, .12)
    v = z - (.180 + .40 * np.abs(x))
    face_ = np.minimum(np.minimum(.052 - v, v + .150 - .55 * np.abs(x)), .098 - np.abs(x))
    face_ = np.maximum(face_, np.minimum(np.minimum(.030 - np.abs(v), .118 - np.abs(x)), 9))
    o = so(face_) * fr
    rm = so(face_ + .013) * fr - o
    t.paint(GOLD, rm).raise_(.012, rm).paint('#080106', o).raise_(-.03, o)
    t.paint(GOLD, so(.011 - np.abs(z - .010)))
    for sg in (1, -1):
        l = t.line([(sg * .030 * K, .285 * K), (sg * .066 * K, .325 * K), (sg * .058 * K, .40 * K)], .012 * K, taper=.7)
        t.paint(GOLD, l).raise_(.006, l)
    t.shade(.4, S(np.abs(t.n[:, 0]), .45, 1) * (1 - o), NIGHT)
    shade_all(t, 1.6, 3.4, .9, NIGHT, .35)
hm = hull([(-.03, .055, .075, .07, .01, .01), (.01, .085, .095, .09, .035), (.08, .104, .112, .110, .050), (.16, .116, .122, .122, .036), (.24, .114, .112, .124, .022), (.33, .094, .086, .110, .016, .012), (.42, .062, .056, .082, .012, .035), (.49, .028, .026, .045, .004, .065), (.51, .008, .008, .012, 0, .075)], 44)
hm.v *= K
m.add(place(hm, Rn, HO, helmp), 'head')
m.add(place(slits(K, .066, .018, .054, 24, -.122, .197, 30), Rn, HO), 'head')
bw = shell([[V3(k * .140, -.168 + .145 * abs(k) ** 1.4, .190 + .080 * abs(k)) * K, V3(k * .128, -.142 + .14 * abs(k) ** 1.4, .245 + .072 * abs(k)) * K, V3(k * .100, -.100 + .13 * abs(k) ** 1.4, .310 + .060 * abs(k)) * K] for k in (-1, -.66, -.33, 0, .33, .66, 1)], .026, 3, 3)
m.add(place(bw, Rn, HO, gilded(bw, '#a3295a', .020, line=False, lo=1.4, hi=3.4, low=.9)), 'head')
for sg in (1, -1):
    h = tube([V3(sg * .085, .0, .285) * K, V3(sg * .215, .02, .33) * K, V3(sg * .335, .05, .46) * K, V3(sg * .345, .04, .63) * K, V3(sg * .245, -.02, .78) * K], np.array([.050, .054, .043, .027, 0]) * K, 18, 7, sharp=180).use('bone')
    m.add(place(h, Rn, HO).brush(hornp(rings=9)), 'head')
    m.add(place(blade([V3(sg * .098, -.075, .075) * K, V3(sg * .150, -.02, .065) * K, V3(sg * .185, .09, .11) * K], np.array([.032, .036, 0]) * K, .35, 5, fuller=False, lo=1), Rn, HO), 'head')
for y, L_, w in ((-.055, 1., .085), (.045, .72, .070)):
    f = blade([V3(0, y, .36) * K, V3(0, y + .05, .47 + .06 * L_) * K, V3(0, y + .17 * L_, .50 + .10 * L_) * K, V3(0, y + .36 * L_, .46 + .10 * L_) * K], np.array([w * .6, w, w * .6, 0]) * K, .20, 6, core=WINE, lo=1, up=(1, 0, 0))
    m.add(place(f, Rn, HO), 'head')
gg = shell([[V3(k * .10, -.10 + .11 * abs(k) ** 1.6, -.085) * K, V3(k * .155, -.135 + .15 * abs(k) ** 1.6, -.030) * K, V3(k * .175, -.130 + .19 * abs(k) ** 1.6, .035 + .07 * abs(k)) * K] for k in (-1, -.66, -.33, 0, .33, .66, 1)], .026, 3, 3)
m.add(place(gg, Rb @ turn3(-8), NECK + V3(0, .0, .03), gilded(gg, WINE, .024, line=False, lo=1, hi=3.2)), 'body')

# ---- arms
UPA = [(.02, .06, .065, .065, 0), (.15, .10, .105, .105, 0), (.5, .10, .108, .104, .010), (.9, .070, .075, .075, 0), (.98, .05, .05, .05, 0)]
FOA = [(.03, .066, .070, .070, 0), (.14, .100, .105, .105, .02), (.45, .118, .122, .122, .034), (.80, .098, .100, .100, .020), (.95, .125, .125, .125, 0), (.99, .09, .09, .09, 0)]
def shellpaint(ends, rim):
    def make(L):
        def fn(t):
            q = -t.wz / L
            t.paint(WINE)
            grain(t, 'z', .08, NIGHT, .15)
            t.paint(IVORY, np.maximum(S(-q, -ends[0] - .005, -ends[0]), S(q, ends[1], ends[1] + .005)))
            for e in ends:
                g = t.soft(rim / 2 - np.abs(q - e) * L)
                t.paint(GOLD, g).raise_(.010, g)
            w = np.interp(q, [ends[0], (ends[0] + ends[1]) / 2, ends[1]], [.022, .055, .016])
            t.paint(GOLD, t.soft(.007 - np.abs(np.abs(t.wx) - w)) * (t.n[:, 1] < 0) * (q > ends[0]) * (q < ends[1]))
            t.light(.22, t.soft(.012 - np.abs(t.wx)) * (t.n[:, 1] < 0), '#ff9ab4')
            t.shade(.35, S(np.abs(t.n[:, 0]), .4, 1), NIGHT)
            shade_all(t, .6, 2.6, .75, NIGHT)
        return fn
    return make
def limb(b, a, c, prof, paint_, out):
    d = c - a
    R = frame3(np.cross(unit(d), np.cross(np.asarray(out, float), unit(d))), -d)
    L = np.linalg.norm(d)
    m.add(place(hull([(-z * L, w, f_, b_, k) for z, w, f_, b_, k in prof[::-1]], 26, .85, 4), R, a, paint_(L)), b)
    return R
TIP = {}
FD = {}
for q, sg in (('.L', 1), ('.R', -1)):
    out = V3(sg * .7, .25, .55)
    limb('arm1' + q, SH[q], EL[q], UPA, shellpaint((.30, .84), .028), out)
    R = limb('arm2' + q, EL[q], WR[q], FOA, shellpaint((.12, .93), .032), out)
    m.add(knob(EL[q], .092).use('metal').brush(gilt(0, 2.4)), 'arm1' + q)
    for i, (z0, L_) in enumerate(((-.02, 1.), (-.16, .8), (-.30, .62))):
        m.add(place(blade([V3(0, -.08, z0 - .10), V3(0, -.20 * L_, z0 - .13), V3(0, -.29 * L_, z0 + .02), V3(0, -.34 * L_, z0 + .22 * L_)], np.array([.052, .062, .042, 0]) * L_, .28, 5, fuller=False, lo=.5), R, EL[q]), 'arm2' + q)
    tp = claws(m, 'hand' + q, WR[q], HD[q], UPV[q], 2.75, 24, (20, 30, 34), sg)
    for i, p in enumerate(tp):
        TIP[(i, q)] = p

# ---- ten strings of light, straight and keen like blades, one on each claw
FAN = {'.L': [(-.62, -.40, -1.), (-.20, -.80, -1.), (.24, -.86, -1.), (.72, -.50, -1.), (-.75, .15, -1.)], '.R': [(-.80, -.45, -1.), (-.32, -.80, -1.), (.14, -.84, -1.), (.60, -.45, -1.), (.75, .15, -1.)]}
SL = 1.30
for (i, q), p in TIP.items():
    d = unit(FAN[q][i])
    n = f'ray{i}{q}'
    L_ = min(SL, (p[2] - .06) / -d[2])
    m.bone(n, p, p + d * L_, 'hand' + q)
    FD[(i, q)] = (d, L_)
    g = tube([p - d * .02, p + d * L_ * .12, p + d * L_ * .6, p + d * L_], [.004, .017, .013, 0], 7, 3, sharp=180).paint('#ffe6a8').use(STRING)
    m.add(g, n)

# ---- pauldrons: three shells and a crest of horns on each shoulder
for q, sg in (('.L', 1), ('.R', -1)):
    Rp = frame3(unit((sg * .78, -.60, .0)), (sg * .30, .05, .95))
    Pp = SH[q] + V3(sg * .05, -.02, .10)
    for i, (s_, dz, dy) in enumerate(((1.0, .0, 0), (.90, -.16, -.03), (.78, -.31, -.08))):
        c = [[V3(k * .30 * s_, .19 - .08 * abs(k), .20 + dz), V3(k * .37 * s_, -.03 + dy, .23 - .10 * abs(k) + dz), V3(k * .355 * s_, -.21 + .05 * abs(k) + dy, .07 - .08 * abs(k) + dz), V3(k * .25 * s_, -.30 + .09 * abs(k) + dy, -.15 + dz + .06 * abs(k))] for k in (-1, -.6, 0, .6, 1)]
        sh = shell(c, .032, 5, 3)
        m.add(place(sh, Rp, Pp, gilded(sh, '#8c2050' if i == 0 else WINE, .033, lo=.8, hi=2.9)), 'arm1' + q if i == 2 else 'body')
    for x, r, L_ in ((-.17, .058, .34), (.0, .078, .52), (.18, .058, .34)):
        h = tube([V3(x, -.06, .16), V3(x * 1.15, -.09, .20 + L_ * .45), V3(x * 1.25, .0, .20 + L_)], [r, r * .72, 0], 14, 6, sharp=180).use('bone')
        m.add(place(h, Rp, Pp).brush(hornp(rings=5)), 'body')

# ---- the two halves of the great curtain, each hung on a swept golden rail
NU = 25
for q, sg in (('.L', 1), ('.R', -1)):
    M = V3(sg, 1, 1)
    A = [at(.10, .13, .40) * 1., WAI + V3(.62, .52, 1.32), WAI + V3(1.22, .62, 1.72), WAI + V3(1.78, .56, 1.86), WAI + V3(2.12, .40, 1.72)]
    A[0] = V3(.16, .36, 2.36)
    rail = [p * M for p in A]
    m.bone('wing' + q, rail[0], rail[2], 'body')
    g = tube([*rail, rail[-1] + V3(sg * .16, -.20, -.26)], [.050, .046, .040, .034, .026, 0], 14, 7, sharp=180)
    m.add(g.use('metal').brush(gilt(1, 3)), 'wing' + q)
    way = spline(rail, 10)
    way = way[:int(len(way) * .985)]
    u = np.linspace(0, 1, NU)
    P = np.stack([np.interp(u * (len(way) - 1), range(len(way)), way[:, j]) for j in range(3)], 1)
    ln = np.interp(u, [0, .25, .5, .75, 1], [1.55, 2.0, 2.15, 1.75, 1.05])
    tear = np.interp(u, np.linspace(0, 1, 13), [.98, .80, 1.02, .74, 1.05, .84, 1.0, .70, 1.06, .78, 1.0, .72, .92])
    cols = []
    for i in range(NU):
        c = []
        for v in np.linspace(0, 1, 11):
            z = -ln[i] * tear[i] * v
            f_ = math.cos(u[i] * 7 * 2 * math.pi)
            c.append(P[i] + V3(-sg * .28 * v ** 1.3 * u[i], .06 * f_ * (.35 + v) + .24 * v ** 1.6, z - .05 * math.sin(math.pi * ((u[i] * 7) % 1)) * (1 - v)))
        cols.append(c)
    cu = loft(cols, res=2, cross=1, sharp=180)
    nu, nv = len(cu.v) // (10 * 2 + 1), 10 * 2 + 1
    uu, vv = np.repeat(np.linspace(0, 1, nu), nv), np.tile(np.linspace(0, 1, nv), nu)
    cu.p0 = np.stack([uu, vv, np.repeat(np.interp(np.linspace(0, 1, nu), u, ln * tear), nv)], 1)
    cu = velvet(cu.solidify(.026))
    def curtain(t):
        u_, v_, L_ = t.x, t.y, t.z
        fd = .5 + .5 * np.cos(u_ * 7 * 2 * np.pi)
        fr_ = S(-t.n[:, 1], -.05, .1)
        t.paint(WINE).paint(DEEP, S(v_, .35, 1) * .55)
        lozenges(t, u_ * 2.2, v_ * L_, .315, .62, '#7d1843', '#3d0a24', mask=S(v_, .30, .60))
        e = (1 - v_) * L_
        t.shade(.62, (1 - fd) ** 1.4, JET).light(.16, S(fd, .8, 1), '#ff7aa0')
        t.paint(GOLD, t.soft(.095 - e)).shade(.5, t.soft(.095 - e) * (1 - fd), OLD)
        t.paint(GOLD, t.soft(.012 - np.abs(e - .15)))
        t.paint(GOLD, t.soft(.05 - v_ * L_) )
        t.shade(.35, 1 - fr_, NIGHT)
        shade_all(t, .4, 3.2, .7, NIGHT, .3)
    nb = 3
    for i in range(nb):
        k = (i + .5) / nb
        p = np.array([np.interp(k * (len(way) - 1), range(len(way)), way[:, j]) for j in range(3)])
        l_ = float(np.interp(k, u, ln))
        m.bone(f'cu{i}{q}', p, p + V3(-sg * .2 * k, .2, -l_), 'wing' + q)
    W = [np.clip(1 - np.abs(cu.p0[:, 0] * nb - i - .5), 0, 1) + (cu.p0[:, 0] * nb < .5) * (i == 0) * .5 + (cu.p0[:, 0] * nb > nb - .5) * (i == nb - 1) * .5 for i in range(nb)]
    k = S(cu.p0[:, 1], .02, .75)
    m.own(cu.brush(curtain), ['wing' + q] + [f'cu{i}{q}' for i in range(nb)], np.stack([(1 - k)] + [w * k for w in W]))

# ---- stage
m.solid('body', 8, (1.2, .9, 1.4), WAI + (0, 0, .2), [(.9, .2, .2), (-.9, .2, .2), (0, .9, .2), (0, -.6, .2)], 0, fixed=True)
m.solid('head', 2, (.5, .5, .9), HO + (0, 0, .35), [HO + p for p in ((0, -.3, .2), (.6, 0, 1.0), (-.6, 0, 1.0), (0, .5, .9), (0, 0, 0))], .25)
m.link('head', 'body', NECK, None, 45, 40)
for q, sg in (('.L', 1), ('.R', -1)):
    m.solid('arm1' + q, 1.2, (.3, .3, .6), None, [EL[q]], .0)
    m.solid('arm2' + q, 1.0, (.3, .3, .6), None, [WR[q]], .0)
    m.solid('hand' + q, .8, (.4, .5, .3), WR[q] + unit(HD[q]) * .22, [TIP[(1, q)], TIP[(3, q)], TIP[(4, q)]], .0)
    m.link('arm1' + q, 'body', SH[q], None, 130, 40)
    m.link('arm2' + q, 'arm1' + q, EL[q], None, 120, 40)
    m.link('hand' + q, 'arm2' + q, WR[q], None, 90, 40)
    a, b = m.bones['wing' + q][:2]
    m.solid('wing' + q, 1.0, (1.4, .3, 1.0), None, [m.bones['wing' + q][1]], 0)
    m.link('wing' + q, 'body', a, None, 70, 24)
    for i in range(nb):
        a, b = (np.array(p) for p in m.bones[f'cu{i}{q}'][:2])
        m.solid(f'cu{i}{q}', .25, (.6, .1, np.linalg.norm(b - a)), None, [b], 0)
        m.link(f'cu{i}{q}', 'wing' + q, a, None, 60, .5)
        m.wind[f'cu{i}{q}'] = (sg * 2.0, 1.6, 0)
for n, (x, y) in HEM.items():
    a, b = (np.array(q) for q in m.bones[n][:2])
    m.solid(n, .5, (.5, .5, 1.0), None, [b], 0)
    m.link(n, 'body', a, None, 28, 1.1)
m.drag, m.air = 4.5, 1.6

# ---- effects
m.bone('fx_ring', (0, -6.2, 0), (0, -6.2, .4), 'root')
m.add(ripple(1.35, .32, LAMP, .75), 'fx_ring')
m.bone('fx_ring2', (0, -6.2, 0), (0, -6.2, .4), 'root')
m.add(ripple(.75, .22, '#ff7aa0', .6), 'fx_ring2')
m.bone('fx_seal', (0, -6.2, 0), (0, -6.2, .4), 'root')
sl = None                                                 # the control cross of light over the one he has caught
for a, b in (((-.95, -.8), (.95, .8)), ((.95, -.8), (-.95, .8))):
    g = tube([V3(a[0], a[1], 0), V3(0, 0, 0), V3(b[0], b[1], 0)], [.03, .05, .03], 8, 2, sharp=180)
    sl = g if sl is None else sl + g
sl = sl + ring(.24, .045, 28, 8)
m.add(sl.move(0, -6.2, 3.0).paint('#ffe2a0', alpha=.95).use('fx'), 'fx_seal')
drapes(m, 3.9, 3.3, -2.0, .08, n=6)

m.stance({})
m.hang(120)
L = 120
def rays(k=1., extra=None):
    """The strings: how long they are, by frame."""
    def fn(f):
        s_ = k(f) if callable(k) else k
        out = {f'ray{i}{q}': dict(scale=(1, max(s_ * (1 + .05 * math.sin(2 * math.pi * (f / L * 2 + i * .2 + (q == '.R') * .5))), .01), 1)) for i, q in TIP}
        if extra:
            out.update(extra(f))
        return out
    return fn
m.act('idle', L, move={'body': dict(loc={0: (0, 0, 0), 30: (0, 0, .05), 60: (0, 0, 0), 90: (0, 0, .05), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (1.5, 0, 2), 60: (0, 0, 0), 90: (1.5, 0, -2), L: (0, 0, 0)})},
      aim={'head': {0: (0, 0, 0), 28: (4, 0, 14), 52: (4, 0, 12), 80: (2, 0, -14), 104: (2, 0, -12), L: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 30: (-8, 6, 0), 60: (0, 0, 0), 90: (6, -5, 0), L: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 30: (6, 5, 0), 60: (0, 0, 0), 90: (-8, -6, 0), L: (0, 0, 0)},
           'hand.R': {0: (0, 0, 0), 30: (-10, 0, 6), 90: (10, 0, -5), L: (0, 0, 0)}, 'hand.L': {0: (0, 0, 0), 30: (10, 0, 5), 90: (-10, 0, -6), L: (0, 0, 0)}, 'wing.L': {0: (0, 0, 0), 30: (0, 3, 0), 90: (0, -4, 0), L: (0, 0, 0)}, 'wing.R': {0: (0, 0, 0), 30: (0, -3, 0), 90: (0, 4, 0), L: (0, 0, 0)}}, bones=rays(1.), loop=True)
# the strings of the raised hand fly out, take hold, lift, and strike down
def cast(state):
    def fn(f):
        out = rays(1.)(f)
        k = float(S(f, 18, 25) * (1 - S(f, 46, 56)))
        up_ = float(S(f, 27, 35) * (1 - S(f, 36, 40)))
        if state is None or k < .01:
            return out
        W = {}
        q_, x = state[f]['hand.R']
        b = m.bodies['hand.R']
        for i in range(5):
            A = x + q_ @ (Vector(TIP[(i, '.R')]) - b.c)
            d0, L0 = FD[(i, '.R')]
            home = q_ @ Vector(d0)
            E = Vector(((i - 2) * .42, -6.2 + .3 * (i % 2), .55 + 1.35 * up_ + .22 * ((i * 2) % 5)))
            d = (A + home * L0).lerp(E, k) - A
            rel = Vector(d0).rotation_difference(q_.conjugated() @ d)
            out[f'ray{i}.R'] = dict(rot=deg(rel), scale=(1 + 1.1 * k, d.length / L0, 1 + 1.1 * k))
        return out
    return fn
def attack():
    kw = dict(move={'body': dict(loc={0: (0, 0, 0), 13: (0, .30, .18), 24: (0, -.30, .0), 34: (0, -.14, .22), 40: (0, -.40, -.10), 52: (0, -.24, 0), 68: (0, 0, 0)}, rot={0: (0, 0, 0), 13: (-9, 0, -16), 24: (8, 0, 14), 34: (-4, 0, 10), 40: (13, 0, 14), 54: (5, 0, 5), 68: (0, 0, 0)})},
              aim={'arm1.R': {0: (0, 0, 0), 13: (-46, 0, -34), 23: (-20, 0, 52), 34: (-62, 0, 40), 40: (22, 0, 52), 50: (16, 0, 46), 66: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 13: (-40, 0, 0), 23: (8, 0, 0), 34: (-14, 0, 0), 40: (18, 0, 0), 66: (0, 0, 0)}, 'hand.R': {0: (0, 0, 0), 13: (-30, 0, 0), 23: (-16, 0, 0), 34: (-30, 0, 0), 40: (26, 0, 0), 66: (0, 0, 0)},
                   'arm1.L': {0: (0, 0, 0), 14: (10, 0, -10), 26: (20, -14, 40), 42: (24, -18, 44), 64: (0, 0, 0)}, 'head': {0: (0, 0, 0), 13: (-8, 0, 12), 24: (0, 0, -14), 34: (-12, 0, -12), 40: (6, 0, -12), 64: (0, 0, 0)},
                   'wing.L': {0: (0, 0, 0), 14: (0, -10, 14), 26: (0, 8, -10), 34: (0, -12, 4), 41: (0, 14, -10), 66: (0, 0, 0)}, 'wing.R': {0: (0, 0, 0), 14: (0, 10, -14), 26: (0, -8, 10), 34: (0, 12, -4), 41: (0, -14, 10), 66: (0, 0, 0)}}, carry=('body', {0: .5}))
    r = m.act('attack', 76, bones=cast(None), hit=40, **kw)
    m.act('attack', 76, bones=cast(r), hit=40, fx=[dict(bone='fx_seal', start=22, peak=28, hold=40, end=50), dict(bone='fx_ring', start=39, peak=49, hold=50, end=63), dict(bone='fx_ring2', start=39, peak=44, hold=45, end=57)], **kw)
attack()
fold_ = {'wing.L': (6, 0, -62), 'wing.R': (6, 0, 62), 'arm1.L': (-14, 0, -52), 'arm1.R': (6, 0, 52), 'head': (14, 0, 0)}
m.act('defend', 70, move={'body': dict(loc={0: (0, 0, 0), 14: (0, .22, -.08), 46: (0, .22, -.08), 62: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-3, 0, 12), 46: (-3, 0, 12), 62: (0, 0, 0)})}, aim={n: {0: (0, 0, 0), 15: v, 46: v, 61: (0, 0, 0)} for n, v in fold_.items()}, carry=('body', {0: .5}),
      bones=rays(track({0: 1, 12: .55, 48: .55, 60: 1}, 1), lambda f: draw_drapes(f, (7, 17), (46, 58))), guard=(16, 46))
shut_ = {'wing.L': (0, 0, -70), 'wing.R': (0, 0, 70), 'arm1.L': (16, 0, -36), 'arm1.R': (40, 0, 40), 'head': (34, 0, 0)}
m.act('summon', 74, move={'body': dict(loc={0: (0, 0, 2.7), 22: (0, 0, .05), 28: (0, 0, -.08), 40: (0, 0, -.04), 50: (0, 0, .14), 62: (0, 0, 0)}, rot={0: (0, 0, -34), 24: (4, 0, 0), 38: (8, 0, 0), 50: (-6, 0, 0), 62: (0, 0, 0)})},
      aim={n: {0: v, 34: v, 48: tuple(-.18 * q for q in v), 62: (0, 0, 0)} for n, v in shut_.items()}, carry=('body', {0: .8, 30: .4}), bones=rays(track({0: .02, 36: .02, 50: 1.15, 60: 1}, 1, .02)), limp=30)
m.act('hit', 40, move={'body': dict(loc={0: (0, 0, 0), 5: (0, .30, -.04), 16: (0, .16, .04), 30: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-12, 0, 8), 16: (4, 0, 0), 30: (0, 0, 0)})}, grip={'*': {0: 1, 2: .10, 12: .10, 22: 1}}, bones=rays(track({0: 1, 5: .4, 24: 1}, 1)))
m.act('defeat', 92, move={'body': dict(loc={0: (0, 0, 0), 12: (0, .05, .10), 30: (0, .05, .0), 50: (0, .10, -.62), 92: (0, .10, -.66)}, rot={0: (0, 0, 0), 12: (-8, 0, 0), 34: (10, 0, 0), 54: (24, 4, 0)})}, grip={'*': {0: 1, 10: .8, 22: .03, 40: 0}}, bones=rays(track({0: 1, 8: 1.1, 20: .02}, 1)),
      size={'hemF': {0: (1, 1, 1), 34: (1, 1, 1), 54: (1.2, .45, 1.2)}, 'hemB': {0: (1, 1, 1), 34: (1, 1, 1), 54: (1.2, .45, 1.2)}, 'hem.L': {0: (1, 1, 1), 34: (1, 1, 1), 54: (1.2, .45, 1.2)}, 'hem.R': {0: (1, 1, 1), 34: (1, 1, 1), 54: (1.2, .45, 1.2)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.4, ao_tint=NIGHT, card=dict(clip='idle', frame=24, yaw=16, pitch=-11, zoom=1.30, fov=40), soft=0)
