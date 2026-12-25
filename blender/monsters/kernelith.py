"""Kernelith, the Wall That Bites - Puppet deck, boss. A nutcracker as large as a gate house: battlements for a hat, two leaves of a gate for hands,
a lever down its back, and a lit mouth that shuts like a portcullis."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('kernelith', 'Kernelith, the Wall That Bites', deck='Puppet', attribute='EARTH', type='Machine', level=7, atk=2500, defense=3000, range='melee', reach=3.6, accent='#ffc870',
           lore='It was built to guard a toy town and to crack one nut on each feast day. The town is long lost. It has not been told that everything else is not a nut.')
LO, HI = .1, 3.3
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .05, .55), (0, .05, 1.5), 'root')
m.bone('head', (0, .05, 1.86), (0, .05, 2.8), 'body')
J = np.array([0, .28, 2.28])
m.bone('jaw', J, J + (0, -.7, -.12), 'head')
m.bone('lever', J, J + (0, .5, -.35), 'head')
m.bone('leg.L', (.42, .05, .62), (.42, .05, .18), 'body')
SHO, ELB = np.array([1.04, .0, 1.72]), np.array([1.26, -.30, 1.42])
m.bone('arm.L', SHO, ELB, 'body')
m.bone('gate.L', ELB, ELB + (0, 0, -.9), 'arm.L')
m.mirror_bones()

def box(size, at, bev, taper=1., sub=0):
    g = block(size, taper, bev, 3).use('bone')
    g.v += np.asarray(at, float)
    g.sharp = 60
    return g
def stones(t, u, z, wide, high, a, b, joint, mask=1., deep=.75):
    """Large painted blocks in courses: the wall of a toy castle."""
    r = np.floor(z / high)
    c = u / wide + (r % 2) * .5
    e = np.minimum(np.abs(c - np.round(c)) * wide, np.abs(z / high - np.round(z / high)) * high)
    k = ((np.floor(c) * 7.13 + r * 3.77) % 1)
    t.paint(a, mask).paint(b, mask * (k > .55))
    j = t.soft(.013 - e, .004) * mask
    t.shade(deep, j, joint).raise_(-.012, j)
    t.light(.13, t.soft(.034 - np.abs(z / high - np.floor(z / high) - 1) * high) * (1 - j) * mask, '#ffb0c0')
    return e

# ---- the coat of the wall
W2, D2 = .86, .56
def coat(t):
    x, y, z = t.wx, t.wy - .05, t.wz
    n = np.abs(t.n)
    sd = n[:, 0] > n[:, 1]
    u = np.where(sd, y, x)
    fr = S(-t.n[:, 1], .3, .6)
    stones(t, u, z - .52, .56, .27, '#8f234c', '#7d1b41', NIGHT)
    # corners of ivory quoins
    half = np.where(sd, D2, W2)
    r = np.floor((z - .52) / .27)
    q = t.soft(np.abs(u) - half + .13 + .075 * (r % 2))
    t.paint(IVORY, q)
    grain(t, 'z', .07, amount=.4, mask=q)
    e = t.soft(.012 - np.abs((z - .52) / .27 - np.round((z - .52) / .27)) * .27) * q
    t.shade(.6, e, UMBER)
    t.shade(.6, t.band(np.abs(u), half - .13 - .075 * (r % 2), .02), NIGHT)
    # in front the frogs of a uniform, that are at the same time the bars of a gate
    pl = t.soft(.40 - np.abs(x)) * fr
    t.paint(DEEP, pl)
    for i in range(4):
        zz = .80 + i * .27
        b = t.soft(.036 - np.abs(z - zz - .05 * np.abs(x) / .4)) * t.soft(.37 - np.abs(x)) * fr
        t.paint(GOLD, b).raise_(.012, b)
        for sg in (1, -1):
            k = t.soft(.062 - np.hypot(x - sg * .335, z - zz - .042)) * fr
            t.paint(GOLD, k).raise_(.014, k).paint(OLD, t.soft(.026 - np.hypot(x - sg * .335, z - zz - .042)) * fr)
    t.paint(GOLD, t.band(np.abs(x), .405, .032) * fr)
    # on the back the sign, on a field of its own
    bk = S(t.n[:, 1], .3, .6)
    f = t.soft((1 - np.abs(x) / .52 - np.abs(z - 1.26) / .60) * .30) * bk
    t.paint(DEEP, f).paint(GOLD, t.soft((1.09 - np.abs(x) / .52 - np.abs(z - 1.26) / .60) * .30) * bk - f)
    sign(t, (0, 1.25), .62, 'back', raised=.012)
    for z0, w in ((.585, .11), (1.83, .10)):
        g = t.band(z, z0, w)
        t.paint(GOLD, g).raise_(.010, g)
        lz = np.abs(((u / .16) % 1) - .5) * 2 + np.abs(z - z0) / (w * .42)
        t.paint(WINE, t.soft((.95 - lz) * .05) * g)
    chips(t, .06, .55, 4, .28, 'z', (1 - pl) * (1 - f) * (1 - bk * .7))
    shade_all(t, LO, HI - .6, .64, NIGHT)
m.add(box((1.72, 1.12, 1.36), (0, .05, 1.20), .07).brush(coat), 'body')

# ---- boots
def bootp(t):
    t.paint(DEEP)
    grain(t, 'z', .07, NIGHT, .2)
    c = t.soft(t.wz - .40)
    t.paint(GOLD, c).raise_(.010, c)
    t.paint(NIGHT, t.soft(.075 - t.wz))
    d = t.soft((1 - np.abs(np.abs(t.wx) - .42) / .13 - np.abs(t.wz - .27) / .10) * .09) * S(-t.n[:, 1], .1, .4)
    t.paint(GOLD, d)
    shade_all(t, -.1, 1.2, .72, NIGHT)
bt = fuse([tube([(.42, .06, .56), (.42, .06, .30), (.42, .04, .16)], [(.30, .28), (.27, .26), (.30, .29)], 26, 4), tube([(.42, .16, .13), (.43, -.20, .13), (.44, -.50, .15), (.44, -.62, .22)], [(.27, .125), (.29, .125), (.25, .12), (.12, .07)], 22, 4)], .035, 5, 2000).use('bone')
fl = bt.v[:, 2]
bt.v[:, 2] = np.maximum(fl, .012)
m.add(bt.brush(bootp), 'leg.L', mirror=True)

# ---- the head: brow and nose above, a lit mouth behind, the jaw with the beard below
HW, HD_ = .76, .54
def headp(t):
    x, y, z = t.wx, t.wy - .05, t.wz
    n = np.abs(t.n)
    sd = n[:, 0] > n[:, 1]
    u = np.where(sd, y, x)
    fr = S(-t.n[:, 1], .25, .55)
    t.paint('#8f234c')
    stones(t, u, z - 1.92, .50, .25, '#8f234c', '#851f46', NIGHT, deep=.5)
    fc = np.maximum(fr, t.soft(-y - .16) * sd) * t.soft(z - 2.36) * t.soft(3.0 - z)
    was = t.col.copy()
    t.paint(IVORY)
    grain(t, 'z', .085, amount=.45)
    t.col = was * (1 - fc[:, None]) + t.col * fc[:, None]
    e = t.band(-y, .16, .035) * sd * t.soft(z - 2.36) * t.soft(3.0 - z)
    t.paint(GOLD, e).raise_(.010, e)
    for sg in (1, -1):
        ey = [(sg * .16, 2.700), (sg * .32, 2.785), (sg * .53, 2.755), (sg * .34, 2.655)]
        t.paint(GOLD, t.shape(ey, grow=.042)).raise_(.010, t.shape(ey, grow=.042)).paint(NIGHT, t.shape(ey, grow=.012))
        t.paint(NIGHT, t.line([(sg * .11, 2.80), (sg * .33, 2.915), (sg * .63, 2.90)], .062, taper=.6))
        t.paint(ROSE, t.soft(.095 - np.hypot(x - sg * .50, z - 2.52), .008) * fr * .88)
    chips(t, .055, .5, 3, .22, 'z', 1 - fr * t.soft(.66 - np.abs(x)))
    shade_all(t, LO, HI - .4, .8, NIGHT, .12)
hd = box((2 * HW, 2 * HD_, .72), (0, .05, 2.71), .06)
m.add(hd.brush(headp), 'head')
def cheekp(t):
    stones(t, t.wy, t.wz - 1.86, .50, .25, '#8f234c', '#7d1b41', NIGHT)
    shade_all(t, LO, HI - .4, .8, NIGHT)
for sg in (1, -1):                                         # the two walls that the jaw runs between
    m.add(box((.17, 2 * HD_, .56), (sg * (HW - .085), .05, 2.10), .035).brush(cheekp), 'head')
m.add(box((1.24, .40, .56), (0, .34, 2.10), .03).brush(cheekp), 'head')
def throat(t):
    r = np.hypot(t.x / .60, (t.z) / .27)
    t.paint(t.ramp(r, [(0, '#fff0c0'), (.35, '#ffc45c'), (.75, '#d8553a'), (1.1, '#5a1230')]))
m.add(extrude([(-.60, -.25), (.60, -.25), (.60, .25), (-.60, .25)], .03, 0).use('glow:#ffb050').brush(throat).move(0, .10, 2.12), 'head')
# nose
ns = tube([(0, -.47, 2.80), (0, -.62, 2.66), (0, -.77, 2.52), (0, -.60, 2.455)], [(.06, .05), (.085, .08), (.125, .11), (.07, .05)], 18, 6, sharp=180).use('bone')
m.add(ns.brush(lambda t: grain(t.paint('#eab98d'), 'z', .06, amount=.4).paint(ROSE, S(-t.wy, .62, .78) * .6)), 'head')
# moustache: one great swung piece
def hair(t):
    t.paint('#fff0d4')
    k = np.abs(((t.around() / .075) % 1) - .5) * 2
    t.shade(.42, S(k, .55, 1), '#8a4a50').raise_(.010, 1 - k)
    t.shade(.3, t.hollow, '#8a3a34')
ms = tube([(0, -.60, 2.435), (.18, -.64, 2.40), (.44, -.63, 2.33), (.72, -.58, 2.40), (.93, -.52, 2.60), (.90, -.50, 2.70)], [(.07, .065), (.115, .10), (.11, .095), (.085, .075), (.05, .045), (.015, .015)], 20, 6, sharp=180).use('bone')
m.add(ms.brush(hair), 'head', mirror=True)
for sg in (1, -1):
    e = plate([(sg * a_, b_) for a_, b_ in ((-.165, -.015), (-.01, .062), (.185, .032), (.0, -.058))], .02, .014, 3, 4)
    m.add(e.move(sg * .335, -.502, 2.718).paint(LAMP).use(STRING), 'head')
# teeth above, in one row
def row(z, d, n=6, w=.96, hgt=.13):
    out = None
    for i in range(n):
        g = block((w / n * .88, .13, hgt), (.86, .9), .022, 2)
        if d < 0:
            g = g.rot(180, 0, 0)
        g.v += np.array([(i - (n - 1) / 2) * w / n, 0, z])
        out = g if out is None else out + g
    return out.use('bone')
tp = lambda t: grain(t.paint('#fff0d0'), 'z', .06, amount=.3).shade(.45, t.hollow, UMBER)
m.add(row(2.315, -1).move(0, -.40, 0).brush(tp), 'head')

# ---- the jaw
def jawp(t):
    t.paint(IVORY)
    grain(t, 'x', .08, amount=.45)
    t.paint('#7a1a3a', S(t.n[:, 2], .5, .8))
    l = t.band(t.wz, 2.12, .045) * S(-t.n[:, 1], .3, .6)
    t.paint('#a8324f', l)
    shade_all(t, LO, HI - .8, .8, '#8a3a34')
jb = fuse([box((1.14, .86, .24), (0, -.10, 2.03), .05), box((1.10, .22, .30), (0, -.45, 2.00), .06)], .035, 4, 1800).use('bone')
m.add(jb.brush(jawp), 'jaw')
m.add(row(2.195, 1, 6, .96, .12).move(0, -.43, 0).brush(tp), 'jaw')
bd = [[(x, -.50 - .10 * math.cos(x / .56 * 1.5), 2.04) for x in np.linspace(-.54, .54, 13)],
      [(x, -.60 - .13 * math.cos(x / .56 * 1.5), 1.84) for x in np.linspace(-.52, .52, 13)],
      [(x, -.62 - .10 * math.cos(x / .56 * 1.5), 1.58) for x in np.linspace(-.40, .40, 13)],
      [(x, -.645 - .05 * math.cos(x / .3 * 1.5), 1.34 - .10 * math.cos(x / .26 * 1.5) + .03 * math.cos(x * 48)) for x in np.linspace(-.26, .26, 13)]]
b_ = loft(bd, res=5, cross=4, thick=.075, sharp=180)
b_.p0 = b_.v.copy()
def beard(t):
    t.paint('#fff0d4')
    w = np.interp(t.wz, [1.3, 1.58, 1.84, 2.04], [.27, .40, .52, .54])
    c = t.wx / w * 4.5 + .22 * np.sin(t.wz * 9)
    k = np.abs((c % 1) - .5) * 2
    t.shade(.42, S(k, .55, 1), '#8a4a50').raise_(.012, 1 - k)
    t.shade(.25, S(-t.wz, -1.7, -1.3), '#8a3a34')
m.add(b_.use('cloth').tile('fur', plain=True).brush(beard), 'jaw')

# ---- battlements for a hat
def crownp(t):
    x, y, z = t.wx, t.wy - .05, t.wz
    n = np.abs(t.n)
    u = np.where(n[:, 0] > n[:, 1], y, x)
    stones(t, u, z - 3.12, .42, .26, IVORY, '#ead0a0', UMBER)
    b = t.band(z, 3.135, .10)
    t.paint(GOLD, b).raise_(.012, b)
    lz = np.abs(((u / .19) % 1) - .5) * 2 + np.abs(z - 3.135) / .045
    t.paint(WINE, t.soft((.95 - lz) * .05) * b)
    top = S(t.n[:, 2], .5, .8)
    t.paint(GOLD, top * t.soft(z - 3.47))
    t.paint('#6d1539', top * t.soft(3.40 - z))
    t.shade(.4, t.hollow, '#8a3a34')
A, B_, T = .86, .64, .13
cr = box((2 * A, 2 * B_, .30), (0, .05, 3.20), .035)
for sx in (-1, 0, 1):
    for sy in (-1, 1):
        cr = cr + box((.36, T * 1.5, .24), (sx * (A - .18), .05 + sy * (B_ - T * .75), 3.43), .03)
for sx in (-1, 1):
    cr = cr + box((T * 1.5, .34, .24), (sx * (A - T * .75), .05, 3.43), .03)
cr.sharp = 60
m.add(cr.use('bone').brush(crownp), 'head')
# a flag of velvet on the hat, for the outline
m.add(turned((0, .12, 3.30), (0, .12, 4.02), [(0, .035), (.9, .026), (.93, .05), (1, 0)], 12, 2).brush(gilt(0, 1)), 'head')
m.bone('flag1', (0, .14, 3.84), (0, .48, 3.84), 'head')
m.bone('flag2', (0, .48, 3.84), (0, .86, 3.82), 'flag1')
fl = [[(0.03 * math.sin(y * 5), .14 + y, 3.84 + s_ * (.165 - .11 * y)) for y in np.linspace(0, .74, 9)] for s_ in (1, .33, -.33, -1)]
fg = velvet(loft(fl, res=2, cross=3, thick=.022, sharp=180))
y = fg.v[:, 1]
k = S(y, .36, .60)
def flagp(t):
    t.paint('#97264f')
    c, z = t.wy - .14, t.wz - 3.84
    t.paint(IVORY, t.soft(.10 - np.abs(c - .22) * .55 - np.abs(z) * .8)).paint(GOLD, t.soft(.045 - np.abs(c - .22) * .55 - np.abs(z) * .8))
    t.paint(GOLD, t.soft(np.abs(z) - (.165 - .11 * c) + .022))
m.own(fg.brush(flagp), ['flag1', 'flag2'], np.stack([1 - k, k]))

# ---- shoulders: two round towers with roofs
def tower(t):
    a, z = np.arctan2(t.x, -t.y), t.wz
    stones(t, a * .30, z - 1.36, .47, .22, '#8f234c', '#7d1b41', NIGHT)
    w = t.soft(.040 - np.abs(((a / (np.pi / 2) + .5) % 1) - .5) * .47) * t.band(z, 1.74, .20)
    t.paint(NIGHT, np.maximum(w, 0)).paint('#ffcf6a', t.soft(.024 - np.abs(((a / (np.pi / 2) + .5) % 1) - .5) * .47) * t.band(z, 1.74, .16))
    for z0, w_ in ((1.40, .07), (2.00, .08)):
        g = t.band(z, z0, w_)
        t.paint(GOLD, g).raise_(.010, g)
    shade_all(t, LO, HI - .6, .7, NIGHT)
def roof(t):
    a = np.arctan2(t.x, -t.y)
    k = np.floor(a / (np.pi / 5)) % 2
    t.paint(IVORY).paint('#97264f', k)
    t.paint(GOLD, t.soft(2.085 - t.wz))
    e = np.abs(((a / (np.pi / 5)) % 1) - .5) * 2
    t.shade(.35, S(e, .8, 1), NIGHT)
    t.shade(.35, t.hollow, NIGHT)
for sg in (1, -1):
    c = np.array([sg * 1.03, .05, 0])
    m.add(lathe([(0, 1.33), (.20, 1.335), (.27, 1.37), (.275, 1.44), (.255, 1.50), (.255, 1.92), (.30, 1.97), (.31, 2.04), (0, 2.05)], 30, 1, sharp=50).move(*c).use('bone').brush(tower), 'body')
    m.add(lathe([(0, 2.03), (.36, 2.03), (.355, 2.075), (.22, 2.30), (.10, 2.52), (.03, 2.66), (0, 2.68)], 30, 1, sharp=50).move(*c).use('bone').brush(roof), 'body')
    m.add(ball(.062, 14, 9).move(*(c + (0, 0, 2.70))).use('metal').brush(gilt(0, 2)), 'body')

# ---- arms that carry the two leaves of the gate
GW, GH, GT = .80, 1.62, .13
GC = np.array([.17, -.22, -.02])                          # middle of a leaf, from the elbow
YAW = 38
def gate(sg):
    def fn(t):
        x, z = t.x * sg, t.z                              # x: 0 .. at the hinge side is outside
        fr = 1 - S(np.abs(t.n[:, 2]), .6, .8)
        t.paint('#97264f')
        grain(t, 'z', .085, NIGHT, .2)
        p = np.abs(((x / .20) % 1) - .5) * .20
        l = t.soft(np.abs(p) - .089)
        t.shade(.6, l, NIGHT).raise_(-.012, l)
        for z0 in (-.52, .47):
            b = t.band(z, z0, .15)
            t.paint(GOLD, b).raise_(.014, b)
            for q in (-.28, 0, .28):
                k = t.soft(.036 - np.hypot(x - q, z - z0))
                t.paint(OLD, k).raise_(.012, k)
        # half of a great lozenge with half the sign: only when both are shut it is whole
        d = np.abs(x + GW / 2) / .60 + np.abs(z + .02) / .42
        i = t.soft((1 - d) * .22)
        t.paint(IVORY, i).paint(GOLD, t.soft((1.13 - d) * .22) - i)
        w0, n0 = t.w, t.n
        t.w = np.stack([(x + GW / 2) * 1., x * 0, z], 1).astype(np.float32)
        t.n = np.tile(np.array([0, -1., 0], np.float32), (len(x), 1))
        c0 = t.col.copy()
        sign(t, (0, -.02), .44, colour=WINE)
        t.w, t.n = w0, n0
        r = t.soft(np.maximum(np.abs(x) - GW / 2 + .05, np.abs(z) - archz(x) + .05))
        t.paint(IVORY, r).raise_(.012, r)
        t.shade(.5, t.band(np.maximum(np.abs(x) - GW / 2 + .05, np.abs(z) - archz(x) + .05), 0, .018), NIGHT)
        chips(t, .05, .45, 9 + sg, .26, 'z', (1 - i) * (1 - r))
        t.shade(.35, S(-z, .2, .85), NIGHT)
    return fn
def archz(x):
    """The upper edge rises towards the middle of the gate: both leaves together make an arch."""
    q = np.clip((x + GW / 2) / GW, 0, 1)
    return np.where(np.isscalar(x), 0, 0) + GH / 2 - .26 * q ** 2.2
for sg, sd in ((1, '.L'), (-1, '.R')):
    M = np.array([sg, 1, 1])
    a, b = SHO * M, ELB * M
    m.add(turned(a + (0, 0, -.06), b, [(0, .08), (.15, .125), (.6, .115), (1, .08)], 18, 3).brush(wood(lo=0, hi=2.)), 'arm' + sd)
    m.add(knob(b, .125).brush(wood(lo=0, hi=2., every=.05)), 'arm' + sd)
    xs = np.linspace(-GW / 2, GW / 2, 13)
    ol = [(x, float(archz(x))) for x in xs] + [(GW / 2, -GH / 2), (-GW / 2, -GH / 2)]
    ol = [(x * sg, z) for x, z in ol]
    g = extrude(ol, GT, .022, sharp=50).use('bone')
    g.p0 = g.v.copy()
    g.rot(0, 0, sg * YAW).move(*((ELB + GC) * M))
    m.add(g.brush(gate(sg)), 'gate' + sd)
    h_ = fist((ELB + GC * .35) * M + (0, .03, .0), .125, (0, 0, -1), (sg * .6, -1, 0), -sg)
    m.add(h_.brush(wood(lo=0, hi=2., every=.05)), 'gate' + sd)

# ---- the lever down its back
def leverp(t):
    L = float(t.z.max())
    t.paint(IVORY)
    grain(t, 'z', .07, amount=.45)
    for q in (.30, .62):
        t.paint(WINE, t.band(t.z, L * q, .10)).paint(GOLD, t.band(t.z, L * q, .035))
    shade_all(t, 0, 2.2, .8, '#8a3a34')
LV = [J + (0, .10, .02), J + (0, .60, .02), J + (0, .92, -.20), J + (0, 1.04, -.62)]
m.add(tube(LV, [(.13, .08), (.12, .08), (.095, .075), (.075, .07)], 18, 6, sharp=180).use('bone').brush(leverp), 'lever')
m.add(ball(.135, 20, 12).move(*(LV[-1] + (0, .01, -.10))).use('metal').brush(gilt(0, 1.8)), 'lever')

# ---- stage
C0 = np.array([0, .05, 4.38])
m.bone('cross', C0, C0 + (0, 0, .15), 'root')
def bar(L):
    return lambda t: t.paint(WINE).paint(GOLD, S(np.abs(t.z - L / 2), L * .41, L * .413))
PR = [(0, 0), (.02, .055), (.07, .055), (.09, .034), (.5, .045), (.91, .034), (.93, .055), (.98, .055), (1, 0)]
E_ = [np.array([sx * .80, sy * .42, 0]) for sy in (-1, 1) for sx in (1, -1)]
for a, b in ((E_[0], E_[3]), (E_[1], E_[2])):
    m.add(turned(C0 + a, C0 + b, PR, 14, 2).brush(bar(float(np.linalg.norm(b - a)))), 'cross')
m.add(ring(.115, .034, 26, 9).move(*(C0 + (0, 0, .045))).paint(GOLD).use('metal'), 'cross')
m.solid('cross', 1.5, (1.2, .8, .1), C0, [C0 + e for e in E_], .15, fixed=True)
m.solid('body', 20, (1.7, 1.1, 1.4), (0, .05, 1.2), [(sx * .75, .05 + sy * .5, .52) for sx in (1, -1) for sy in (1, -1)], .5, fixed=True)
hb = m.solid('head', 9, (1.5, 1.1, 1.4), (0, .05, 2.6), [(sx * .84, .05 + sy * .62, z) for sx in (1, -1) for sy in (1, -1) for z in (1.92, 3.5)] + [(0, -.64, 1.22)], .5, fixed=True)
hb.up = 'body'
for sg, sd in ((1, '.L'), (-1, '.R')):
    M = np.array([sg, 1, 1])
    lb = m.solid('leg' + sd, 2, (.5, .9, .5), (sg * .42, -.1, .25), [(sg * .42 + x, y, .0) for x in (.22, -.22) for y in (.2, -.6)], .2, fixed=True)
    lb.up = 'body'
    m.solid('arm' + sd, .8, (.3, .3, .4), None, [], 0)
    c = (ELB + GC) * M
    d = np.array([math.cos(math.radians(YAW)) * GW / 2, sg * math.sin(math.radians(YAW)) * GW / 2 * sg, 0])
    m.solid('gate' + sd, 1.6, (.8, .4, 1.6), c, [c + d + (0, 0, -GH / 2), c - d + (0, 0, -GH / 2), c + d + (0, 0, GH / 2), c - d + (0, 0, GH / 2)], 0)
    m.link('arm' + sd, 'body', SHO * M, None, 80, 4.5)
    m.link('gate' + sd, 'arm' + sd, ELB * M, None, 70, 2.4)
    m.thread('gate' + sd, 'gate' + sd, c + (0, .0, GH / 2 - .10), 'cross', C0 + E_[0 if sg > 0 else 1], r=.021, bead=.045)
    m.thread('head' + sd, 'head', (sg * .74, .50, 3.52), 'cross', C0 + E_[2 if sg > 0 else 3], r=.021, bead=.045)
for a, p in (('flag1', 'head'), ('flag2', 'flag1')):
    m.solid(a, .05, (.04, .36, .3), None, [], 0)
    m.link(a, p, m.bones[a][0], None, 55, 6.)

m.bone('fx_ring', (0, -3.1, 0), (0, -3.1, .4), 'root')
m.bone('fx_ring2', (0, -3.1, 0), (0, -3.1, .4), 'root')
m.add(ripple(1.5, .32, LAMP, .75), 'fx_ring')
m.add(ripple(.9, .22, GOLD, .7), 'fx_ring2')
m.bone('fx_bite', (0, -2.95, 1.2), (0, -2.95, 1.7), 'root')
g = sweep_arc(.70, 1.12, 25, 155, LAMP, .8).move(0, 0, -.30) + sweep_arc(.70, 1.12, 205, 335, LAMP, .8).move(0, 0, .30)
m.add(g.rot(0, 0, 0).move(0, -2.95, 1.2), 'fx_bite')
shells = [(-.75, .5, 0), (.70, .75, 1), (-.25, 1.15, 2), (.35, .35, 3)]
for i, (x, h, sd_) in enumerate(shells):                   # the halves of a nut
    m.bone(f'fx_n{i}', (0, -3.0, 1.1), (0, -3.0, 1.4), 'root')
    p = spline([(.0, -.17), (.10, -.14), (.155, -.02), (.13, .10), (.05, .17), (0, .19)], 3)
    q = lathe([(r, z) for r, z in p], 14, 1).scale(1, .62, 1)
    q.v[:, 1] = np.minimum(q.v[:, 1], .02)
    q.paint('#b5713a', alpha=1).tint('#ffe0a8', S(q.v[:, 1], -.01, .015)).use('fx')
    m.add(q.rot(20 * i, 40 * i, 90 * i).move(0, -3.0, 1.1), f'fx_n{i}')
drapes(m, 3.3, 3.1, -1.45, .06, n=6)

def pose(jaw, lev=1.35):
    """The jaw runs down between the two walls, as in a real nutcracker; the lever at the back lifts it shut."""
    return {'jaw': dict(rot=(jaw * .12, 0, 0), loc=(0, 0, -.0088 * jaw)), 'lever': dict(rot=(jaw * lev, 0, 0))}
def nuts(f, f0=29, f1=52):
    out = {}
    for i, (x, h, _) in enumerate(shells):
        if f0 < f < f1:
            q = (f - f0) / (f1 - f0)
            z = h * 4 * q * (1 - q) - .85 * q ** 1.5
            out[f'fx_n{i}'] = dict(loc=(x * 1.6 * q, -.5 * q, z), rot=(300 * q * (1 if i % 2 else -1), 90 * q, 0), scale=max(float(S(q, 0, .08) * (1 - S(q, .82, 1))), HIDDEN))
        else:
            out[f'fx_n{i}'] = dict(scale=HIDDEN)
    return out
def mouth(keys, extra=None):
    k = track(keys, 1, keys.get(0, 6))
    return lambda f: {**pose(k(f)), **(extra(f) if extra else {})}
OPEN = 8
m.stance({})
m.hang(160)
L = 120
m.act('idle', L, move={'cross': dict(loc={0: (0, 0, 0), 30: (.04, 0, .06), 60: (0, 0, 0), 90: (-.04, 0, .06), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (0, 4, 4), 60: (0, 0, 0), 90: (0, -4, -4), L: (0, 0, 0)}),
                       'body': dict(rot={0: (0, 0, 0), 30: (0, 1.2, 1.5), 60: (0, 0, 0), 90: (0, -1.2, -1.5), L: (0, 0, 0)}, loc={0: (0, 0, 0), 30: (0, 0, .025), 60: (0, 0, 0), 90: (0, 0, .025), L: (0, 0, 0)}),
                       'leg.L': dict(rot={0: (0, 0, 0), 30: (0, -1.2, -1.5), 60: (0, 0, 0), 90: (0, 1.2, 1.5), L: (0, 0, 0)}, loc={0: (0, 0, 0), 30: (0, 0, -.015), 60: (0, 0, 0), 90: (0, 0, -.03), L: (0, 0, 0)}),
                       'leg.R': dict(rot={0: (0, 0, 0), 30: (0, -1.2, -1.5), 60: (0, 0, 0), 90: (0, 1.2, 1.5), L: (0, 0, 0)}, loc={0: (0, 0, 0), 30: (0, 0, -.03), 60: (0, 0, 0), 90: (0, 0, -.015), L: (0, 0, 0)}),
                       'head': dict(rot={0: (0, 0, 0), 20: (0, 0, 9), 44: (0, 0, 9), 66: (0, 0, -9), 100: (0, 0, -9), L: (0, 0, 0)})},
      bones=mouth({0: OPEN, 46: OPEN, 50: 0, 54: 15, 58: 0, 70: OPEN, L: OPEN}), loop=True)
m.act('attack', 78, move={'cross': dict(loc={0: (0, 0, 0), 13: (0, .30, .55), 18: (0, .30, .60), 28: (0, -1.85, -.30), 36: (0, -1.75, -.20), 50: (0, -.9, .30), 62: (0, 0, .05), 70: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-14, 0, 0), 28: (12, 0, 0), 44: (0, 0, 0)}),
                         'body': dict(loc={0: (0, 0, 0), 13: (0, .30, .46), 18: (0, .28, .56), 24: (0, -.85, .52), 28: (0, -1.55, -.02), 36: (0, -1.52, 0), 44: (0, -1.20, .34), 52: (0, -.62, .08), 58: (0, -.20, .16), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 13: (-13, 0, 0), 18: (-15, 0, 0), 24: (8, 0, 0), 28: (17, 0, 0), 36: (13, 0, 0), 46: (-5, 0, 0), 54: (0, 0, 0)}),
                         'head': dict(rot={0: (0, 0, 0), 14: (-9, 0, 0), 24: (0, 0, 0), 28: (11, 0, 0), 36: (8, 0, 0), 48: (0, 0, 0)}),
                         'leg.L': dict(rot={0: (0, 0, 0), 14: (22, 0, 0), 22: (-26, 0, 0), 28: (-17, 0, 0), 36: (-13, 0, 0), 46: (16, 0, 0), 54: (0, 0, 0)}, loc={0: (0, 0, 0), 28: (0, 0, -.02), 36: (0, 0, 0)}),
                         'leg.R': dict(rot={0: (0, 0, 0), 14: (10, 0, 0), 22: (-14, 0, 0), 28: (-17, 0, 0), 36: (-13, 0, 0), 46: (8, 0, 0), 54: (0, 0, 0)}, loc={0: (0, 0, 0), 28: (0, 0, -.02), 36: (0, 0, 0)})},
      aim={'arm.L': {0: (0, 0, 0), 14: (20, 0, 26), 26: (-34, 0, 8), 36: (-30, 0, 8), 52: (0, 0, 0)}, 'arm.R': {0: (0, 0, 0), 14: (20, 0, -26), 26: (-34, 0, -8), 36: (-30, 0, -8), 52: (0, 0, 0)}, 'gate.L': {0: (0, 0, 0), 14: (0, 0, 26), 28: (0, 0, 30), 52: (0, 0, 0)}, 'gate.R': {0: (0, 0, 0), 14: (0, 0, -26), 28: (0, 0, -30), 52: (0, 0, 0)}},
      grip={'*': {0: 1, 10: 2.5, 40: 2.5, 56: 1}}, carry=('body', {0: .6, 78: .7}), pull={'gate.L': {0: 0, 10: .5, 44: .5, 60: 0}, 'gate.R': {0: 0, 10: .5, 44: .5, 60: 0}}, bones=mouth({0: OPEN, 15: 38, 25: 40, 29: -5, 40: -5, 54: 14, 66: OPEN}, nuts),
      fx=[dict(bone='fx_bite', start=25, peak=29, hold=31, end=40), dict(bone='fx_ring', start=28, peak=38, hold=39, end=52), dict(bone='fx_ring2', start=28, peak=34, hold=35, end=46)], hit=29)
def gates(k):
    """How the two leaves come together before the breast."""
    return {'arm.L': (-14 * k, 0, -36 * k), 'arm.R': (-14 * k, 0, 36 * k), 'gate.L': (14 * k, 0, (36 - YAW) * k), 'gate.R': (14 * k, 0, -(36 - YAW) * k)}
ga = {n: {0: (0, 0, 0), 15: gates(1.)[n], 46: gates(1.)[n], 60: (0, 0, 0)} for n in gates(1)}
m.act('defend', 72, move={'cross': dict(loc={0: (0, 0, 0), 14: (0, .05, -.10), 46: (0, .05, -.10), 60: (0, 0, 0)}), 'body': dict(loc={0: (0, 0, 0), 8: (0, .05, .08), 15: (0, .10, 0), 46: (0, .10, 0), 60: (0, 0, 0)}, rot={0: (0, 0, 0), 8: (-4, 0, 0), 15: (3, 0, 0), 46: (3, 0, 0), 60: (0, 0, 0)}),
      'head': dict(rot={0: (0, 0, 0), 15: (7, 0, 0), 46: (7, 0, 0), 60: (0, 0, 0)}), 'leg.L': dict(rot={0: (0, 0, 0), 15: (-3, 0, 0), 46: (-3, 0, 0), 60: (0, 0, 0)}), 'leg.R': dict(rot={0: (0, 0, 0), 15: (-3, 0, 0), 46: (-3, 0, 0), 60: (0, 0, 0)})}, aim=ga,
      grip={'*': {0: 1, 8: 5, 48: 5, 62: 1}}, pull={'gate.L': {0: 0, 10: .6, 48: .6, 62: 0}, 'gate.R': {0: 0, 10: .6, 48: .6, 62: 0}}, bones=mouth({0: OPEN, 12: -4, 48: -4, 62: OPEN}, lambda f: draw_drapes(f, (7, 17), (46, 58))), guard=(17, 46))
UPZ = 3.0
m.act('summon', 74, move={'cross': dict(loc={0: (0, 0, UPZ), 17: (0, 0, .10), 21: (0, 0, -.06), 30: (0, 0, -.30), 44: (0, 0, .12), 58: (0, 0, 0)}, rot={0: (0, 6, 14), 18: (0, 0, 0)}), 'body': dict(loc={0: (0, 0, UPZ), 17: (0, 0, .0), 20: (0, 0, -.05), 25: (0, 0, .05), 29: (0, 0, 0)}, rot={0: (4, 0, 12), 17: (0, 0, 0), 21: (5, 0, 0), 34: (5, 0, 0), 46: (-3, 0, 0), 58: (0, 0, 0)}),
      'head': dict(rot={0: (18, 0, 0), 17: (18, 0, 0), 21: (22, 0, 0), 34: (20, 0, 0), 46: (-7, 0, 0), 58: (0, 0, 0)}), 'leg.L': dict(rot={0: (14, 0, 0), 15: (0, 0, 0)}, loc={0: (0, 0, 0), 17: (0, 0, 0), 20: (0, 0, .05), 25: (0, 0, -.02), 29: (0, 0, 0)}), 'leg.R': dict(rot={0: (-10, 0, 0), 15: (0, 0, 0)}, loc={0: (0, 0, 0), 17: (0, 0, 0), 20: (0, 0, .05), 25: (0, 0, -.02), 29: (0, 0, 0)})},
      grip={'*': {0: .12, 32: .12, 46: 2, 60: 1}}, pull={'gate.L': {0: .5, 32: .5, 46: -.08, 60: 0}, 'gate.R': {0: .5, 32: .5, 46: -.08, 60: 0}}, carry=('body', {0: .85, 20: .3}), bones=mouth({0: 24, 17: 24, 20: 34, 26: 10, 38: 6, 46: 38, 54: 38, 58: -4, 62: 12, 68: OPEN}), limp=30)
m.act('hit', 42, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .20, .02), 26: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-6, 6, 6), 26: (0, 0, 0)}), 'body': dict(loc={0: (0, 0, 0), 5: (0, .18, .03), 14: (0, .10, 0), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-8, 2, 0), 13: (4, -1, 0), 22: (-1, 0, 0), 28: (0, 0, 0)}),
      'leg.L': dict(rot={0: (0, 0, 0), 5: (8, -2, 0), 13: (-4, 1, 0), 22: (1, 0, 0), 28: (0, 0, 0)}), 'leg.R': dict(rot={0: (0, 0, 0), 5: (8, -2, 0), 13: (-4, 1, 0), 22: (1, 0, 0), 28: (0, 0, 0)}), 'head': dict(rot={0: (0, 0, 0), 5: (-9, 6, 8), 13: (8, -4, -4), 28: (0, 0, 0)})},
      grip={'*': {0: 1, 2: .1, 14: .1, 26: 2, 36: 1}}, bones=mouth({0: OPEN, 5: 30, 9: 6, 13: 26, 18: 4, 23: 16, 30: OPEN}), push={'gate.L': {0: (0, 0, 0), 1: (14, 24, 0), 5: (0, 0, 0)}, 'gate.R': {0: (0, 0, 0), 1: (-14, 24, 0), 5: (0, 0, 0)}})
m.act('defeat', 96, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .12), 30: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (0, 5, 0), 30: (0, -4, 0)}), 'body': dict(loc={0: (0, 0, 0), 30: (0, 0, 0), 40: (0, 0, -.38), 44: (0, 0, -.36), 48: (0, 0, -.40)}, rot={0: (0, 0, 0), 14: (-2, 2, 0), 30: (2, -2, 0), 40: (3, 3, 0), 48: (2, 4, 4)}),
      'leg.L': dict(loc={0: (0, 0, 0), 30: (0, 0, 0), 40: (.30, -.05, .40)}, rot={0: (0, 0, 0), 30: (0, 0, 0), 40: (0, 0, 30)}), 'leg.R': dict(loc={0: (0, 0, 0), 30: (0, 0, 0), 40: (-.30, -.05, .40)}, rot={0: (0, 0, 0), 30: (0, 0, 0), 40: (0, 0, -30)}), 'head': dict(rot={0: (0, 0, 0), 16: (-6, 0, 0), 28: (6, -6, 0), 40: (12, -8, -6)}, loc={0: (0, 0, 0)})},
      cut={'gate.L': 7, 'gate.R': 11, 'head.L': 17, 'head.R': 22}, free={'cross': 34, 'head': 46}, push={'head': {0: (0, 0, 0), 45: (0, 0, 0), 47: (3, -16, 6), 56: (0, 0, 0)}}, grip={'*': {0: 1, 7: .6, 20: .04}}, bones=mouth({0: OPEN, 18: 20, 28: 34, 60: 34, 68: 20}), end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=20, yaw=24, pitch=4, zoom=1.03), soft=0)
