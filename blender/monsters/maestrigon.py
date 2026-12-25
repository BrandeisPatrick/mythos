"""Maestrigon, the Hand behind the Curtain - Puppet deck, the boss. Two carved gloves, a crowned mask and a velvet mantle with nobody inside;
in its breast a small lit stage, from its fingers hang the figures of the deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('maestrigon', 'Maestrigon, Hand behind the Curtain', deck='Puppet', attribute='DARK', type='Spellcaster', level=8, atk=3000, defense=2500, range='ranged', accent='#ffd98a',
           lore='The last master of the travelling stage left his gloves, his mask and his mantle on a nail. In the morning they had gone, and the theatre with them.')
LO, HI = .2, 3.0
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .1, .35), (0, .1, 1.2), 'root')
m.bone('head', (0, -.08, 2.62), (0, -.08, 3.2), 'root')
HEM = {'hemF': (0, -1), 'hemB': (0, 1), 'hem.L': (1, 0), 'hem.R': (-1, 0)}
for n, (x, y) in HEM.items():
    m.bone(n, (x * .80, .1 + y * .55, 1.35), (x * 1.12, .1 + y * .85, .3), 'body')

# ---- the mantle: one velvet sheet all round, deep folds towards the hem
SEG, ROW = 84, 22
PROF = spline([(.20, 2.74, .20), (.40, 2.71, .35), (.74, 2.56, .47), (.90, 2.32, .55), (.84, 1.95, .56), (.76, 1.50, .57), (.88, .95, .68), (1.10, .50, .86), (1.24, .26, .97)], 3)
def fold(a, h):
    k = S(-h, -2.2, -.3)
    return 1 + k * (.075 * np.cos(a * 12) + .03 * np.cos(a * 5 + 1))
v = []
TH = np.linspace(0, 2 * np.pi, SEG, endpoint=False)
for w, z, d in PROF:
    q = fold(TH, z)
    e = .86                                                # a little square: broad shoulders
    cx, sy = np.sign(np.cos(TH)) * np.abs(np.cos(TH)) ** e, np.sign(np.sin(TH)) * np.abs(np.sin(TH)) ** e
    drop = .035 * np.cos(TH * 12) * S(-z, -.6, -.26)
    v.append(np.stack([w * q * cx, .1 + d * q * sy, z - drop], 1))
R_ = len(v)
f = [(i * SEG + j, (i + 1) * SEG + j, (i + 1) * SEG + (j + 1) % SEG, i * SEG + (j + 1) % SEG) for i in range(R_ - 1) for j in range(SEG)]
mt = Geo(np.concatenate(v), f, sharp=180)
mt.p0 = np.stack([np.tile(TH, R_), mt.v[:, 1], np.repeat([q[1] for q in PROF], SEG)], 1)
mt = velvet(mt.solidify(.035))
def mantle(t):
    x, y = t.wx, t.wy - .1
    a = np.arctan2(y / .62, x / .95)
    out = S(x * t.n[:, 0] / .9 + y * t.n[:, 1] / .4, -.12, .12)
    z = t.wz
    t.paint(WINE)
    fd = .5 + .5 * np.cos(a * 12)
    k = S(-z, -2.1, -.7)
    t.shade(.55, (1 - fd) ** 1.6 * k, NIGHT).light(.16, S(fd, .80, 1) * k, '#ff9fb8')
    # a broad band of lozenges over the hem, a gold border under it
    band = t.band(z, .74, .46, .004)
    t.paint('#4d0f2f', band * .55)
    p, q = a * 12 / np.pi / 2 * 2 + (z - .74) / .46 * 1.0, a * 12 / np.pi / 2 * 2 - (z - .74) / .46 * 1.0
    lz = np.maximum(np.abs(((a * 24 / (2 * np.pi)) % 1) - .5) * 2 * .30, 0) + np.abs(z - .74) / .46 * 2 * .30
    loz = t.soft((.255 - lz) * .7, .004) * band
    t.paint('#a83059', loz).raise_(.006, loz)
    t.paint(GOLD, t.soft((.060 - lz) * .7, .004) * band)
    for z0, w in ((.985, .035), (.50, .035), (.375, .10)):
        g = t.band(z, z0, w, .004)
        t.paint(GOLD, g).shade(.45, g * (1 - fd) * .8, OLD).raise_(.008, g)
    # the valance over the shoulders: swags with a gold fringe
    n = 10
    s_ = np.abs((a * n / (2 * np.pi) + .25) % 1 - .5) * 2
    low = 2.10 - .20 * np.sqrt(np.clip(1 - s_ ** 2, 0, 1))
    val = t.soft(z - low, .004)
    t.shade(.5, t.soft(z - low + .09, .05) * (1 - val), NIGHT)
    t.paint('#6d1539', val)
    t.shade(.35, S(np.abs(((z - low) / .11 % 1) - .5) * 2, .5, 1) * val * S(-(z - low), -.36, -.05), NIGHT)
    fr = t.soft(z - low, .004) * t.soft(low + .070 - z, .004)
    t.paint(GOLD, fr).raise_(.010, val)
    t.shade(.5, fr * t.soft(np.abs(((a * n / (2 * np.pi) * 8) % 1) - .5) * .09 - .034, .004), OLD)
    t.paint(GOLD, t.soft(.045 - np.hypot(((a * n / (2 * np.pi) + .25) % 1 - .0 - (((a * n / (2 * np.pi) + .25) % 1) > .5)) * .55, z - 2.12)) )
    # the sign, large, in the middle of the back
    c = t.col.copy()
    sign(t, (0, 1.52), .92, 'back', raised=.010)
    t.paint('#2b0a1f', (1 - out))
    shade_all(t, LO, HI - .6, .62, NIGHT, .35)
mt.brush(mantle)
x, y, z = mt.v[:, 0], mt.v[:, 1] - .1, mt.v[:, 2]
low = S(-z, -1.75, -.55)
a = np.arctan2(y / .62, x / .95)
W = [np.clip(np.cos(a - b), 0, 1) ** 2 * low for b in (-np.pi / 2, np.pi / 2, 0, np.pi)]
m.own(mt, ['body', 'hemF', 'hemB', 'hem.L', 'hem.R'], np.stack([1 - low, *W]))
m.add(lathe([(0, 0), (.62, 0), (.60, .05), (0, .05)], 30, 1).scale(1.2, .8, 1).move(0, .1, 2.0).paint(NIGHT).use('cloth'), 'body')        # nobody inside: a dark floor under the collar

# ---- the standing collar: two swept wings of stiff cloth that frame the mask from behind
rows = []
for k in np.linspace(-1, 1, 25):
    a = k * 2.02
    b = np.array([.42 * math.sin(a), .10 + .30 * math.cos(a), 2.60 - .02 * math.cos(a)])
    up_ = .58 + .34 * abs(k) ** 1.2 - .50 * S(abs(k), .80, 1.0)
    o = np.array([math.sin(a) * .72, math.cos(a) * .50, 0])
    scal = 1 + .05 * math.cos(k * 9 * math.pi)
    rows.append([b, b + o * .22 + (0, 0, up_ * .33), b + o * .52 + (0, 0, up_ * .70), b + o * .86 * scal + (0, 0, up_ * scal)])
col_ = velvet(loft(rows, res=4, thick=.035, sharp=180))
col_.p0 = col_.v.copy()
def collar(t):
    a = np.arctan2(t.wx / .72, (t.wy - .1) / .55)
    inn = S(-(t.n[:, 0] * np.sin(a) + t.n[:, 1] * np.cos(a)), -.1, .2)
    r = np.hypot(t.wx / .72, (t.wy - .1) / .5)
    rib = .5 + .5 * np.cos(a / 2.02 * 9 * np.pi)
    t.paint('#6d1539')
    t.paint(IVORY, inn * S(rib, .42, .58))
    t.paint('#a83059', inn * (1 - S(rib, .42, .58)))
    t.shade(.35, (1 - rib) * (1 - inn), NIGHT)
    t.paint(GOLD, S(t.rim, .90, .905)).raise_(.008, S(t.rim, .90, .905))
    t.shade(.6, inn * S(-t.wz, -2.85, -2.62), NIGHT)
    shade_all(t, LO, HI - .4, .7, NIGHT)
nr = np.array(rows)[:, 0]
def collar_(t):
    i = np.clip((np.arctan2(t.wx / .42, (t.wy - .1) / .30) / 2.02 + 1) * 12, 0, 24)
    top = np.interp(i, range(25), [q[3][2] for q in rows])
    bot = np.interp(i, range(25), [q[0][2] for q in rows])
    t.rim = (t.wz - bot) / np.maximum(top - bot, .05)
    collar(t)
m.add(col_.brush(collar_), 'body')

# ---- the mask and its crown (drawn at a man's measure, then carved larger)
MC, MK, MT = np.array([0, -.20, 3.02]), 1.26, np.array([0, -.24, 3.14])
def big(g):
    g.v = (g.v - MC) * MK + MT
    return g
def small(fn):
    def go(t):
        t.w = ((t.w - MT) / MK + MC).astype(np.float32)
        t.wx, t.wy, t.wz = t.w.T
        fn(t)
    return go
def mask(t):
    t.paint(IVORY)
    x, z = t.wx, t.wz - MC[2]
    seen = S(-t.n[:, 1], -.15, .1)
    grain(t, 'z', .075, amount=.4)
    half = t.soft(x + .012 * np.sin(z * 9), .003) * seen
    was = t.col.copy()
    lozenges(t, x, z, .135, .235, '#97264f', '#5c1235')
    t.col = was * (1 - half[:, None]) + t.col * half[:, None]
    g = t.line([(0, 3.52), (0, 3.2), (0, 2.62)], .022, res=1)
    t.paint(GOLD, g)
    for sg in (1, -1):
        rim = t.shape([(sg * .055, 3.085), (sg * .16, 3.155), (sg * .30, 3.12), (sg * .20, 3.035)], grow=.030)
        ho = t.shape([(sg * .055, 3.085), (sg * .16, 3.155), (sg * .30, 3.12), (sg * .20, 3.035)], grow=.004)
        t.paint(GOLD, rim).raise_(.008, rim).paint(NIGHT, ho)
        br = t.line([(sg * .04, 3.20), (sg * .15, 3.285), (sg * .33, 3.235)], .034, taper=.7)
        t.paint(NIGHT if sg < 0 else GOLD, br)
        t.paint(ROSE, t.soft(.070 - np.hypot(t.wx - sg * .215, t.wz - 2.935), .006) * seen * .85)
    t.paint('#8c1d3c', t.shape([(-.105, 2.765), (-.03, 2.79), (0, 2.778), (.03, 2.79), (.105, 2.765), (0, 2.715)]))
    t.shade(.7, t.line([(-.11, 2.765), (0, 2.755), (.11, 2.765)], .010, taper=.5), NIGHT)
    t.paint(GOLD, t.line([(-.13, 2.80), (-.13, 2.768)], .014, res=1))
    drop = t.soft(.026 - np.hypot((t.wx + .175) * 1.5, t.wz - 3.0)) * seen
    chips(t, .045, .34, 7, .22, 'z', seen * S(np.abs(t.wx), .2, .26))
    t.paint('#2b0a1f', 1 - S(-t.n[:, 1], -.35, -.2)).paint('#6d1539', S(t.wz, 3.37, 3.38))
    shade_all(t, 1.0, 2.9, .8, '#8a3a34')
g = lathe([(0, -.44), (.09, -.425), (.19, -.35), (.285, -.18), (.335, .04), (.33, .24), (.27, .40), (.15, .50), (0, .53)], 44, 3, sharp=180).scale(1, .72, 1)
def shape_face(v):
    f = np.maximum(-v[:, 1], 0)
    v[:, 1] -= .05 * np.exp(-(v[:, 0] / .055) ** 2) * S(v[:, 2], -.20, -.10) * S(-v[:, 2], -.16, .02) * (f > .05) * 2.0    # the nose
    v[:, 1] += .045 * np.exp(-((np.abs(v[:, 0]) - .17) / .075) ** 2 - ((v[:, 2] - .08) / .06) ** 2) * (f > .05)
    v[:, 1] -= .030 * np.exp(-(v[:, 0] / .10) ** 2 - ((v[:, 2] + .265) / .045) ** 2) * (f > .02)
    return v
g = g.subdiv(1)
g.warp(shape_face)
g.p0 = g.v.copy()
m.add(big(g.move(*MC)).use('bone').brush(small(mask)), 'head')
for sg in (1, -1):
    e = ball((.085, .018, .026), 18, 10).rot(0, -sg * 14, 0).rot(0, 0, sg * 16).move(sg * .175, -.408, 3.098)
    m.add(big(e).paint(LAMP).use(STRING), 'head')
# the crown: the front of a theatre, five points, balls of ivory
n = 60
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
pk = .5 + .5 * np.cos(A * 5 + 1.5 * np.pi)
top = .16 + .30 * np.clip(pk, 0, 1) ** 1.7 * (.72 + .28 * S(-np.sin(A), -.2, 1))
r0, r1 = .315, .40
rowsC = [np.stack([r0 * np.cos(A), .80 * r0 * np.sin(A), A * 0], 1), np.stack([(r0 + .02) * np.cos(A), .80 * (r0 + .02) * np.sin(A), A * 0 + .09], 1), np.stack([(r0 + .045) * np.cos(A), .80 * (r0 + .045) * np.sin(A), A * 0 + .15], 1),
         np.stack([r1 * np.cos(A), .80 * r1 * np.sin(A), (top + .15) / 2 + .02], 1), np.stack([(r1 + .03) * np.cos(A), .80 * (r1 + .03) * np.sin(A), top], 1)]
f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
cr = Geo(np.concatenate(rowsC), f, sharp=180).solidify(.03).use('metal')
def crown(t):
    t.paint(GOLD).shade(.4, S(t.noise(.2, 5, 2), .1, .8), OLD)
    b = t.band(t.z, .075, .085)
    t.paint(WINE, b)
    s_, k = t.spots(.5, .01)
    a = np.arctan2(t.y / .8, t.x)
    d = np.hypot((((a * 10 / (2 * np.pi)) % 1) - .5) * 2 * np.pi * .33 / 10, t.z - .075)
    t.paint(IVORY, t.soft(.024 - d)).raise_(.006, t.soft(.024 - d))
    t.shade(.4, t.hollow, UMBER)
CP = np.array([0, -.16, 3.36])
m.add(big(cr.rot(8).move(*CP)).brush(crown), 'head')
pks = [i for i in range(n) if pk[i] >= pk[i - 1] and pk[i] > pk[(i + 1) % n]]
for i in pks:
    p = Geo(np.array([rowsC[4][i] + (0, 0, .02)]), []).rot(8).move(*CP).v[0]
    m.add(big(ball(.044, 16, 10).move(*p)).use('bone').brush(wood(lo=1, hi=3.)), 'head')

# ---- the small stage in its breast
SC = np.array([0, -.66, 1.60])
def arch(w, h, r, n=12):
    p = [(-w, -h), (w, -h), (w, h - r)]
    p += [(w * math.cos(q), h - r + r * math.sin(q)) for q in np.linspace(0, math.pi, n + 1)[1:-1]]
    return p + [(-w, h - r)]
def scene(t):
    x, z = t.x, t.z
    t.paint(t.ramp(z, [(-.42, '#c25a3a'), (-.15, '#a33a55'), (.15, '#5a1c50'), (.45, '#2b1040')]))
    d = np.hypot(x - .13, z - .13)
    t.paint('#ffca70', t.soft(.185 - d, .02) * .35).paint('#ffeab8', t.soft(.135 - d))
    h1 = -.12 + .06 * np.sin(x * 9 + 1) + .03 * np.sin(x * 21)
    t.paint('#6a1c44', t.soft(h1 - z))
    h2 = -.22 + .05 * np.sin(x * 7 + 3)
    t.paint('#3c0f30', t.soft(h2 - z))
    # a tower on the hill, a small dragon before the moon
    tw = t.soft(.045 - np.abs(x + .25)) * t.soft(.13 - z) * t.soft(z + .3)
    t.paint('#3c0f30', np.maximum(tw, t.soft(.062 - np.abs(x + .25)) * t.band(z, .13, .05)))
    t.paint('#ffca70', t.soft(.013 - np.abs(x + .25)) * t.band(z, .03, .06))
    q = t._way(x, z, np.array([(-.02, .16), (.06, .20), (.12, .12), (.20, .10), (.27, .19)]), False, 6)
    t.paint('#3c0f30', t.soft(.026 * (1 - .75 * q[1]) - q[0]))
    t.paint('#3c0f30', t.soft(.034 - np.hypot((x + .03) * .8, z - .165)))
bg = extrude(arch(.43, .46, .30), .03, 0).use('glow:#ffcf80').brush(scene)
m.add(bg.move(*(SC + (0, .06, 0))), 'body')
o, i_ = np.array(arch(.55, .60, .38)), np.array(arch(.415, .435, .30))
k = len(o)
FR = []
for q, y in ((i_, .06), (i_, -.16), (i_ * 1.06, -.20), (o * .97, -.20), (o, -.16), (o * 1.02, .14)):
    FR.append(np.stack([q[:, 0], np.full(k, y), q[:, 1]], 1))
f = [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for a in range(5) for j in range(k)]
fr = Geo(np.concatenate(FR), f, sharp=60).use('metal')
def frame(t):
    t.paint(GOLD).shade(.35, S(t.noise(.2, 5, 2), .1, .8), OLD)
    x, z = t.x, t.z
    b = S(-t.y, .185, .195)
    t.paint(WINE, b * t.soft(np.abs(x) - .455) * t.soft(.20 - z) * t.soft(z + .50) * t.soft(.515 - np.abs(x)))
    t.paint(IVORY, b * t.band(z, -.545, .055) * t.soft(.40 - np.abs(x)))
    t.shade(.6, t.hollow, UMBER)
m.add(fr.move(*SC).brush(frame), 'body')
m.add(ball((.075, .05, .075), 16, 10).move(0, SC[1] - .19, SC[2] + .62).paint(IVORY).use('bone').brush(wood(lo=0, hi=2)), 'body')
for sg, sd in ((1, '.L'), (-1, '.R')):                      # its own little curtains, tied back
    b = m.bone('cur' + sd, SC + (sg * .43, -.05, -.42), SC + (sg * .43, -.05, .4), 'body')
    rw = []
    for z, w in ((.43, .24), (.25, .19), (.02, .10), (-.06, .085), (-.15, .11), (-.42, .15)):
        rw.append([(sg * (.43 - w * q), -.075 + .022 * math.cos(q * 9.4), z) for q in np.linspace(0, 1, 9)])
    c = velvet(loft(rw, res=4, thick=.02, sharp=180))
    c.p0 = c.v.copy()
    def cur(t):
        t.paint('#a02a52').shade(.5, .5 - .5 * np.cos(t.wx * 60), NIGHT)
        t.paint(GOLD, t.band(t.z, -.06, .04)).paint(GOLD, t.soft(-.375 - t.z))
    m.add(c.move(*SC).brush(cur), 'cur' + sd)

# ---- the gloves: carved, ball-jointed, as large as a man
HK = 1.28                                                  # how much larger than a man's hand is on a man of this height
HAND = np.array([1.46, -.66, 2.50])
FIN = [(-.30, -.10, 26, .42), (-.17, -.30, 9, .54), (-.0, -.34, 0, .58), (.17, -.30, -9, .52), (.30, -.18, -22, .42)]       # root x, y in the palm (left hand: thumb towards the middle), spread, length
m.bone('hand.L', HAND, HAND + (0, .3, .05), 'root')
m.bone('hand.R', HAND * (-1, 1, 1), HAND * (-1, 1, 1) + (0, .3, .05), 'root')
TIPS = {}
DROP = 34
def fingers(sg, sd):
    for j, (x, y, sp, L) in enumerate(FIN):
        L *= HK
        a = np.array([sg * x, y, -.02 if j else -.08]) * HK
        th = math.radians(sp)
        d1 = np.array([sg * -math.sin(th), -math.cos(th), -.30 if j else -.5])
        d1 /= np.linalg.norm(d1)
        d2 = np.array([sg * -math.sin(th) * .75, -math.cos(th) * .62, -1.05])
        d2 /= np.linalg.norm(d2)
        b = a + d1 * L * .52
        c = b + d2 * L * .50
        P = HAND * (sg, 1, 1)
        m.bone(f'f{j}a{sd}', P + a, P + b, 'hand' + sd)
        m.bone(f'f{j}b{sd}', P + b, P + c, f'f{j}a{sd}')
        TIPS[(j, sd)] = P + c
        r = (.078 if j in (1, 2, 3) else .070) * HK
        m.add(turned(P + a, P + b, [(0, r * .7), (.12, r * 1.05), (.5, r * .92), (.86, r * .85), (1, r * .5)], 16, 3).brush(fing), f'f{j}a{sd}')
        g = tube([P + b, P + b + d2 * L * .25, P + c], [r * .95, r * .85, r * .62], 16, 5, sharp=180).use('bone')
        m.add(g.brush(ftip), f'f{j}b{sd}')
def fing(t):
    t.paint(IVORY)
    grain(t, 'z', .05, amount=.4)
    L = float(t.z.max())
    for q in (.03, .97):
        t.shade(.6, t.band(t.z, L * q, .035, .01), UMBER)
    t.paint(GOLD, t.band(t.z, L * .5, .035))
    shade_all(t, .6, 2.4, .8, '#8a3a34')
def ftip(t):
    t.paint(IVORY)
    grain(t, 'z', .05, amount=.4)
    L = float(t.z.max())
    t.paint(WINE, t.soft(t.z - L * .70))
    t.paint(GOLD, t.band(t.z, L * .70, .022))
    shade_all(t, .6, 2.4, .8, '#8a3a34')
def palm(t):
    t.paint(IVORY)
    grain(t, 'y', .07, amount=.4)
    top = S(t.n[:, 2], .1, .4)
    x, y = (np.abs(t.wx) - HAND[0]) / HK, (t.wy - HAND[1]) / HK
    for j in range(1, 5):                                  # three carved lines on the back of the glove, as on old gloves
        if j < 4:
            q = FIN[j]
            l = t.soft(.011 - np.abs(x - q[0] * (1 + .15 * (y + .3)))) * t.soft(.02 - y) * t.soft(y + .24) * top
            t.paint(WINE, l).raise_(-.008, l)
    c = np.hypot(x, y - .14)
    t.paint(GOLD, top * t.band(c, .085, .022))
    t.paint(WINE, top * t.soft(.062 - c))
    chips(t, .04, .3, 3, .2, 'y')
    shade_all(t, .8, 2.4, .8, '#8a3a34')
def cuff(t):
    a = np.arctan2(t.x, t.y)
    t.paint(WINE)
    lozenges(t, a * .30, t.z, .2355, .40)
    h = float(t.z.max())
    hem(t, t.z, h - .075, .065)
    hem(t, t.z, .035, .035)
    r = np.hypot(t.x, t.y) / HK
    ins = t.soft(np.interp(t.z / HK, [0, .02, .16, .34, .5, .52], [.155, .175, .21, .29, .40, .395]) - .022 - r)
    t.paint(NIGHT, ins)                                    # and nobody in it
    shade_all(t, LO, HI, .8, NIGHT)
for sg, sd in ((1, '.L'), (-1, '.R')):
    P = HAND * (sg, 1, 1)
    pg = fuse([tube([(sg * -.02, .30, .03), (0, .12, .05), (0, -.12, .04), (0, -.32, -.02)], [(.17, .11), (.24, .13), (.31, .12), (.29, .075)], 20, 5), tube([(sg * -.12, .10, .0), (sg * -.30, -.09, -.08)], [.12, .085], 12, 3)], .03, 5, 2200).use('bone')
    m.add(pg.scale(HK).move(*P).brush(palm), 'hand' + sd)
    fingers(sg, sd)
    c = lathe([(.155, 0), (.175, .02), (.21, .16), (.29, .34), (.40, .50), (.39, .52), (.27, .36), (.16, .15), (.13, .02)], 34, 2, sharp=180)
    m.add(velvet(c.scale(HK).aim(P + np.array([sg * -.02, .24, .035]) * HK, (sg * .10, .80, .46), (0, 0, 1))).brush(cuff), 'hand' + sd)

# ---- the little company: turned pegs, everything on them is painted
def peg(prof, paint_, at):
    g = lathe(prof, 26, 3, sharp=180).use('bone')
    return g.move(*at).brush(paint_)
MIN, PK = {}, 1.28
def shrunk(fn, at):
    def go(t):
        t.w = ((t.w - at) / PK + at).astype(np.float32)
        t.wx, t.wy, t.wz = t.w.T
        fn(t)
    return go
def mini(name, tip, L, build, mass=.35):
    top = TIPS[tip] - (0, 0, .04)
    at = top - (0, 0, L)
    m.bone('p_' + name, at - (0, 0, .5 * PK), at, 'root')
    n = len(m.parts)
    build('p_' + name, at)
    for g in m.parts[n:]:                                  # a little larger, about the point they hang from
        g.v = (g.v - at) * PK + at
        if g.art:
            g.art = shrunk(g.art, at)
    m.solid('p_' + name, mass, (.2, .2, .5), at - (0, 0, .3), [at + np.array(q) * PK for q in ((0, 0, -.52), (.12, 0, -.45), (-.12, 0, -.45), (0, .12, -.45), (0, -.12, -.45), (0, 0, 0))], .14)
    MIN[name] = tip
    return at
def face_(t, z0, k=1.):
    x, y, seen = t._flat('front', None)
    f = t.soft(.082 * k - np.hypot(x, (y - z0) * .85)) * seen
    t.paint(IVORY, f)
    for sg in (1, -1):
        t.paint(NIGHT, t.soft(.013 * k - np.hypot(x - sg * .033 * k, y - z0 - .012 * k)) * f)
        t.paint(ROSE, t.soft(.018 * k - np.hypot(x - sg * .050 * k, y - z0 + .026 * k)) * f)
    return f
def b_knight(b, at):
    def p(t):
        t.paint(WINE)
        lozenges(t, t.around(), t.z, .10, .16, mask=t.soft(-.30 - t.z))
        for z in (-.30, -.485, -.06):
            t.paint(GOLD, t.band(t.z, z, .026))
        face_(t, -.155)
        shade_all(t, .6, 2, .8, NIGHT)
    m.add(peg([(0, -.52), (.14, -.51), (.155, -.47), (.10, -.33), (.115, -.28), (.075, -.235), (.10, -.17), (.095, -.08), (.05, -.03), (0, -.02)], p, at), b)
    m.add(velvet(tube([(0, -.02, -.03), (0, .02, .05), (0, .12, .06), (0, .19, -.03)], [.03, .055, .045, .012], 12, 5, sharp=180)).move(*at).brush(lambda t: t.paint(t.ramp(t.wy - at[1], [(0, '#b43a63'), (.16, IVORY)]))), b)
    m.add(extrude([(-.018, 0), (-.03, .28), (0, .38), (.03, .28), (.018, 0)], .02, .006).rot(0, -24, 0).move(*(at + (-.13, -.05, -.33))).use('bone').brush(wood(lo=0)), b)
def b_doll(b, at):
    def p(t):
        t.paint(WINE)
        k = t.soft(-.27 - t.z)
        t.paint(IVORY, t.shape([(0, -.29), (.075, -.37), (0, -.46), (-.075, -.37)], 'front', None))
        t.paint(GOLD, t.band(t.z, -.265, .022)).paint(GOLD, t.soft(-.49 - t.z))
        t.paint(ROSE, t.shape([(0, -.325), (.04, -.37), (0, -.42), (-.04, -.37)], 'front', None))
        face_(t, -.125, 1.05)
        shade_all(t, .6, 2, .8, NIGHT)
    m.add(peg([(0, -.52), (.11, -.515), (.15, -.44), (.165, -.35), (.13, -.25), (.105, -.215), (.115, -.13), (.09, -.05), (.04, -.012), (0, 0)], p, at), b)
def b_jester(b, at):
    def p(t):
        a = t.around()
        hf = t.soft(t.x)
        t.paint(IVORY, 1 - hf).paint(WINE, hf)
        up_ = t.soft(-.27 - t.z)
        t.paint(WINE, (1 - hf) * up_).paint(IVORY, hf * up_)
        t.paint(GOLD, t.band(t.z, -.27, .03)).paint(GOLD, t.soft(-.495 - t.z))
        face_(t, -.15)
        shade_all(t, .6, 2, .8, NIGHT)
    m.add(peg([(0, -.52), (.06, -.515), (.08, -.44), (.12, -.33), (.14, -.27), (.07, -.24), (.095, -.17), (.09, -.08), (.05, -.03), (0, -.02)], p, at), b)
    for sg, c in ((1, WINE), (-1, IVORY)):
        m.add(tube([(sg * .02, 0, -.05), (sg * .10, 0, .05), (sg * .19, 0, .0), (sg * .20, 0, -.09)], [.05, .05, .032, .012], 12, 5, sharp=180).move(*at).paint(c).use('bone'), b)
        m.add(ball(.026, 12, 8).move(*(at + (sg * .20, 0, -.11))).paint(GOLD).use('metal'), b)
def b_dragon(b, at):
    q = np.array([(-.24, -.02), (-.30, -.10), (-.20, -.13), (-.10, -.09), (-.04, -.18), (-.07, -.30), (-.02, -.42), (.12, -.47), (.27, -.40), (.36, -.27), (.24, -.31), (.14, -.34), (.09, -.28), (.12, -.17), (.10, -.03), (.0, .035), (-.06, .11), (-.09, .035)]) * .95
    g = extrude(q, .035, .006, res=3).move(*at)
    def p(t):
        t.paint('#6a1638')
        x, z = t.wx - at[0], t.wz - at[2]
        w = t._way(x, z, np.array([(-.02, -.03), (.03, -.14), (.0, -.26), (.03, -.37), (.14, -.41), (.27, -.35)]) * .95, False, 6)
        t.paint('#ffb23e', t.soft(.030 * (1 - .5 * w[1]) - w[0]) * t.soft(np.abs(((w[1] * 9) % 1) - .5) * .06 - .010))
        t.paint('#ffe9b0', t.soft(.020 - np.hypot(x + .10, z + .045)))
    m.add(g.use('glow:#ffb040').brush(p), b)
# ---- bodies of the stage
m.solid('body', 6, (1.8, 1.2, 1.8), (0, .1, 1.5), [(1.1, .1, .3), (-1.1, .1, .3), (0, .9, .3), (0, -.7, .3)], 0, fixed=True)
hb = m.solid('head', 1.6, (.6, .5, .9), (0, -.16, 3.18), [(0, -.55, 3.1), (0, .1, 3.2), (.4, -.1, 3.2), (-.4, -.1, 3.2), (0, -.2, 2.62), (.4, -.15, 3.95), (-.4, -.15, 3.95)], .3, fixed=True)
hb.up = 'body'
for sg, sd in ((1, '.L'), (-1, '.R')):
    P = HAND * (sg, 1, 1)
    h = m.solid('hand' + sd, 1.4, (.6, .9, .3), P, [P + q for q in ((.3, -.3, 0), (-.3, -.3, 0), (0, .6, .4), (0, .5, -.05))] + [TIPS[(j, sd)] for j in range(5)], .25, fixed=True)
    h.up = 'body'
for n, (x, y) in HEM.items():
    a, b = (np.array(q) for q in m.bones[n][:2])
    m.solid(n, .5, (.5, .5, 1.0), None, [b], 0)
    m.link(n, 'body', a, None, 26, .9)
mini('knight', (1, '.R'), .42, b_knight)
mini('jester', (3, '.R'), .72, b_jester)
mini('doll', (1, '.L'), .72, b_doll)
mini('dragon', (3, '.L'), .42, b_dragon, .2)
for n, (j, sd) in MIN.items():
    m.thread(n, 'p_' + n, m.bones['p_' + n][1], 'hand' + sd, TIPS[(j, sd)] - (0, 0, .03), r=.013, bead=.026, tip=f'f{j}b{sd}')

# ---- and above him hangs a cross as well; nobody has seen who holds it
C0 = np.array([0, .02, 4.36])
ends = cross_piece(m, C0, 1.25, .040)
m.bodies['cross'].up = 'body'
for q, sg, a, b in (('.L', 1, 0, 2), ('.R', -1, 1, 3)):
    m.thread('wrist' + q, 'hand' + q, HAND * (sg, 1, 1) + np.array([sg * -.02, .24, .20]), 'cross', ends[a], r=.019, bead=.045)
    m.thread('crown' + q, 'head', (sg * .40, .02, 3.66), 'cross', ends[b], r=.019, bead=.04)

# ---- effects: five strings of light go out to the rival, lift, and are struck down; a ring on the ground; the great curtain
AIM = np.array([0, -6.2, 1.5])
for j in range(5):
    p = TIPS[(j, '.R')]
    m.bone(f'fx_s{j}', p, p + (0, 0, -.5), 'root')
    g = tube([p, p + (0, 0, -.5), p + (0, 0, -1.)], [.034, .028, .020], 8, 1, cap='flat', sharp=180).paint('#ffe2a0', alpha=.9).use('fx')
    m.add(g, f'fx_s{j}')
m.bone('fx_ring', (0, -6.2, 0), (0, -6.2, .4), 'root')
m.add(ripple(1.25, .3, LAMP, .7), 'fx_ring')
m.bone('fx_ring2', (0, -6.2, 0), (0, -6.2, .4), 'root')
m.add(ripple(.7, .2, GOLD, .7), 'fx_ring2')
drapes(m, 3.6, 3.0, -1.75, .08, n=6)

m.stance({})
def play(f, L=120, amp=1.):
    """The fingers never rest."""
    out = {}
    for sd, ph in (('.L', 0), ('.R', .5)):
        for j in range(5):
            w = math.sin(2 * math.pi * (f / L * 2 + ph + j * .16)) * amp
            out[f'f{j}a{sd}'] = dict(rot=(-8 * w, 0, 0))
            out[f'f{j}b{sd}'] = dict(rot=(-10 * w, 0, 0))
    return out
m.hang(120, move={})
L = 120
m.act('idle', L, move={'body': dict(loc={0: (0, 0, 0), 30: (0, 0, .04), 60: (0, 0, 0), 90: (0, 0, .04), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (0, 0, 2), 60: (0, 0, 0), 90: (0, 0, -2), L: (0, 0, 0)}),
                       'head': dict(loc={0: (0, 0, 0), 60: (0, 0, .03), L: (0, 0, 0)}, rot={0: (0, 0, 0), 26: (6, 4, 16), 46: (6, 4, 14), 74: (4, -5, -18), 98: (4, -5, -14), L: (0, 0, 0)}),
                       'hand.L': dict(loc={0: (0, 0, 0), 30: (0, -.03, .16), 60: (0, 0, 0), 90: (0, .03, -.10), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (-7, 0, 4), 90: (6, 0, -3), L: (0, 0, 0)}),
                       'hand.R': dict(loc={0: (0, 0, 0), 30: (0, .03, -.10), 60: (0, 0, 0), 90: (0, -.03, .16), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (6, 0, 3), 90: (-7, 0, -4), L: (0, 0, 0)})},
      bones=play, loop=True)

def cast(f):
    out = play(f, 74, max(0, 1 - f / 10))
    sp = S(f, 12, 22) * (1 - S(f, 48, 62))
    for j in range(5):
        out[f'f{j}a.R'] = dict(rot=(-34 * sp, 0, (j - 2) * -5 * sp))
        out[f'f{j}b.R'] = dict(rot=(-46 * sp, 0, 0))
    return out
def tip_at(st, j, f):
    """Where the finger is, from the played stage."""
    q, x = st['hand.R']
    b = m.bodies['hand.R']
    h = lambda n: Vector(m.bones[n][0])
    o = cast(f)
    p = x + q @ (h(f'f{j}a.R') - b.c)
    q1 = q @ quat(o[f'f{j}a.R']['rot'])
    p = p + q1 @ (h(f'f{j}b.R') - h(f'f{j}a.R'))
    q2 = q1 @ quat(o[f'f{j}b.R']['rot'])
    return p + q2 @ (Vector(TIPS[(j, '.R')]) - h(f'f{j}b.R'))
def strings_(f):
    out = cast(f)
    k, off = float(S(f, 19, 27)), float(S(f, 42, 52))
    if not (19 < f < 52):
        return {**out, **{f'fx_s{j}': dict(scale=HIDDEN) for j in range(5)}}
    up_ = float(S(f, 27, 34) * (1 - S(f, 35, 39)))
    for j in range(5):
        A = tip_at(m.now[f], j, f)
        E = Vector((AIM[0] + (j - 2) * .26, AIM[1] + .15 * (j % 2), .9 + 1.0 * up_ + .22 * ((j * 2) % 5) / 2))
        E = A.lerp(E, k)
        A2 = A.lerp(E, off)
        d = E - A2
        q = Vector((0, 0, -1)).rotation_difference(d)
        out[f'fx_s{j}'] = dict(rot=deg(q), loc=tuple(A2 - Vector(TIPS[(j, '.R')])), scale=(1 - .6 * off, max(d.length, .01), 1 - .6 * off))
    return out
atk = {'body': dict(loc={0: (0, 0, 0), 14: (0, .34, .14), 26: (0, -.22, .02), 34: (0, -.10, .16), 40: (0, -.34, -.10), 50: (0, -.22, 0), 66: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-7, 0, 10), 26: (6, 0, -8), 34: (-3, 0, -6), 40: (10, 0, -6), 52: (5, 0, -3), 66: (0, 0, 0)}),
       'head': dict(rot={0: (0, 0, 0), 14: (-8, 0, 8), 26: (4, 0, 8), 34: (-10, 0, 6), 40: (12, 0, 6), 64: (0, 0, 0)}),
       'hand.R': dict(loc={0: (0, 0, 0), 14: (-.05, .62, .52), 24: (.55, -.86, .02), 34: (.48, -.40, .95), 39: (.52, -.92, -.62), 46: (.50, -.86, -.52), 66: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-34, 0, 0), 24: (-10, 0, 14), 34: (-36, 0, 12), 39: (30, 0, 12), 46: (24, 0, 10), 66: (0, 0, 0)}),
       'hand.L': dict(loc={0: (0, 0, 0), 14: (.10, .30, -.16), 26: (.12, .34, .30), 40: (.10, .26, .42), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (10, 0, -8), 26: (-18, 0, -14), 42: (-20, 0, -14), 64: (0, 0, 0)})}
def attack():
    kw = dict(move=atk, carry=('hand.R', {0: .5}))
    r = m.act('attack', 74, bones=cast, hit=39, **kw)          # once to know where the fingers are, then again with the strings on them
    m.now = r
    m.act('attack', 74, bones=strings_, hit=39, fx=[dict(bone='fx_ring', start=38, peak=48, hold=49, end=62), dict(bone='fx_ring2', start=38, peak=43, hold=44, end=56)], **kw)
attack()
def shut(f):
    k = float(S(f, 6, 15) * (1 - S(f, 46, 57)))
    out = {**play(f, 70, .4), **draw_drapes(f, (6, 16), (46, 58))}
    for sd in ('.L', '.R'):
        out['cur' + sd] = dict(scale=(1 + 1.0 * k, 1, 1))
    return out
m.act('defend', 70, move={'body': dict(loc={0: (0, 0, 0), 16: (0, .20, -.06), 46: (0, .20, -.06), 62: (0, 0, 0)}, rot={0: (0, 0, 0), 16: (-4, 0, 0), 46: (-4, 0, 0), 62: (0, 0, 0)}), 'head': dict(rot={0: (0, 0, 0), 16: (14, 0, 0), 46: (14, 0, 0), 62: (0, 0, 0)}),
      'hand.L': dict(loc={0: (0, 0, 0), 9: (.12, .05, .30), 17: (-.80, -.30, .12), 46: (-.80, -.30, .12), 61: (0, 0, 0)}, rot={0: (0, 0, 0), 9: (-10, 0, 0), 17: (0, 0, -34), 46: (0, 0, -34), 61: (0, 0, 0)}),
      'hand.R': dict(loc={0: (0, 0, 0), 9: (-.12, .05, .30), 17: (.80, -.30, .02), 46: (.80, -.30, .02), 61: (0, 0, 0)}, rot={0: (0, 0, 0), 9: (-10, 0, 0), 17: (0, 0, 34), 46: (0, 0, 34), 61: (0, 0, 0)})}, carry=('hand.R', {0: .4}), bones=shut, guard=(16, 46))
def enter(f):
    k = float(1 - S(f, 34, 50))
    out = play(f, 66, float(S(f, 36, 60)))
    for sd in ('.L', '.R'):
        out['cur' + sd] = dict(scale=(1 + 1.0 * k, 1, 1))
        for j in range(5):
            b = float(1 - S(f, 26 + j * 2, 40 + j * 2))
            out[f'f{j}a{sd}'] = dict(rot=(out[f'f{j}a{sd}']['rot'][0] + 34 * b, 0, 0))
            out[f'f{j}b{sd}'] = dict(rot=(out[f'f{j}b{sd}']['rot'][0] + 26 * b, 0, 0))
    return out
m.act('summon', 72, move={'body': dict(loc={0: (0, 0, 2.6), 24: (0, 0, .10), 30: (0, 0, -.06), 44: (0, 0, .05), 58: (0, 0, 0)}, rot={0: (0, 0, -30), 26: (0, 0, 4), 44: (0, 0, 0)}),
      'head': dict(loc={0: (0, -.10, -.26), 34: (0, -.10, -.26), 48: (0, 0, .04), 60: (0, 0, 0)}, rot={0: (40, 8, 0), 32: (42, 8, 0), 47: (-8, 0, 0), 60: (0, 0, 0)}),
      'hand.L': dict(loc={0: (-.55, .05, -.75), 28: (-.55, .05, -.80), 42: (.10, 0, .22), 58: (0, 0, 0)}, rot={0: (34, 0, 0), 28: (34, 0, 0), 42: (-14, 0, 0), 58: (0, 0, 0)}),
      'hand.R': dict(loc={0: (.55, .05, -.75), 31: (.55, .05, -.80), 45: (-.10, 0, .22), 60: (0, 0, 0)}, rot={0: (34, 0, 0), 31: (34, 0, 0), 45: (-14, 0, 0), 60: (0, 0, 0)})}, carry=('body', {0: .8, 40: .3}), bones=enter, limp=40)
def slack(f):
    b = float(S(f, 1, 6) * (1 - S(f, 14, 26)))
    return {**{f'f{j}{q}{sd}': dict(rot=(38 * b * (1 + .1 * j), 0, 0)) for j in range(5) for q in 'ab' for sd in ('.L', '.R')}}
m.act('hit', 42, move={'body': dict(loc={0: (0, 0, 0), 5: (0, .30, -.04), 16: (0, .16, .04), 32: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-9, 0, 8), 16: (3, 0, 0), 32: (0, 0, 0)}), 'head': dict(loc={0: (0, 0, 0), 5: (0, .08, -.06), 26: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-14, 12, 12), 15: (18, -6, 0), 32: (0, 0, 0)}),
      'hand.L': dict(loc={0: (0, 0, 0), 7: (.06, .1, -.42), 16: (.04, .1, -.36), 30: (0, 0, 0)}, rot={0: (0, 0, 0), 7: (24, 8, 0), 30: (0, 0, 0)}), 'hand.R': dict(loc={0: (0, 0, 0), 8: (-.06, .1, -.46), 17: (-.04, .1, -.38), 32: (0, 0, 0)}, rot={0: (0, 0, 0), 8: (26, -8, 0), 32: (0, 0, 0)})}, bones=slack)
def fall(f):
    b = float(S(f, 18, 30))
    out = {f'f{j}{q}{sd}': dict(rot=(-26 * b, 0, 0)) for j in range(5) for q in 'ab' for sd in ('.L', '.R')}
    for sd in ('.L', '.R'):
        out['cur' + sd] = dict(scale=(1 + 1.0 * float(S(f, 4, 18)), 1, 1))
    return out
m.act('defeat', 92, move={'body': dict(loc={0: (0, 0, 0), 10: (0, .05, .10), 34: (0, .05, .06), 52: (0, .05, -.24), 92: (0, .05, -.26)}, rot={0: (0, 0, 0), 10: (-4, 0, 0), 34: (0, 0, 0), 60: (0, 0, 10)}), 'head': dict(rot={0: (0, 0, 0), 12: (-10, 0, 0), 28: (16, 10, 0)}),
      'hand.L': dict(loc={0: (0, 0, 0), 12: (.05, 0, .16), 22: (.05, 0, .10)}), 'hand.R': dict(loc={0: (0, 0, 0), 12: (-.05, 0, .16), 26: (-.05, 0, .10)})},
      cut={'knight': 8, 'jester': 12, 'doll': 10, 'dragon': 14, 'wrist.L': 21, 'wrist.R': 26, 'crown.L': 33, 'crown.R': 37}, free={'cross': 46, 'hand.L': 22, 'hand.R': 27, 'head': 38}, size={'body': {0: (1, 1, 1), 36: (1, 1, 1), 54: (1.12, .22, 1.12), 60: (1.14, .16, 1.14), 92: (1.14, .15, 1.14)}}, push={'head': {0: (0, 0, 0), 38: (0, 0, 0), 39: (0, -9, 0), 46: (0, 0, 0)}}, bones=fall, end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=30, yaw=22, pitch=2, zoom=1.0), soft=0)
