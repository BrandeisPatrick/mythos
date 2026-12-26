"""Hobbarion, the Beast of Two Halves - Puppet deck, medium. A pantomime beast: one carved head, one cloth, two pairs of legs that do not always agree."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('hobbarion', 'Hobbarion, Beast of Two Halves', deck='Puppet', attribute='EARTH', type='Beast', level=5, atk=2200, defense=1700, range='melee', reach=3.2, accent='#ffd98a',
           lore='The front half wanted to be a ram, the back half wanted to go home. They have been on tour together for three hundred years.')
LO, HI = 0, 1.9
YF, YH = -.52, .62                                        # where the two pairs of legs stand
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('fore', (0, YF, .95), (0, YF, 1.35), 'root')
m.bone('hind', (0, YH, .95), (0, YH, 1.35), 'root')
N0, H0 = np.array([0, YF - .16, 1.30]), np.array([0, YF - .52, 1.72])
m.bone('neck', N0, H0, 'fore')
HD = np.array([0, -.80, -.34]); HD /= np.linalg.norm(HD)
m.bone('head', H0, H0 + HD * .5, 'neck')
J0 = H0 + np.array([0, -.05, -.12])
m.bone('jaw', J0, J0 + (0, -.42, -.24), 'head')
m.bone('ear.L', H0 + (.17, .06, .04), H0 + (.42, .12, -.03), 'head')
m.bone('tail1', (0, YH + .36, 1.22), (0, YH + .58, 1.10), 'hind')
m.bone('tail2', (0, YH + .58, 1.10), (0, YH + .70, .78), 'tail1')
for n, y0, par in (('f', YF, 'fore'), ('h', YH, 'hind')):
    b = -.02 if n == 'f' else .04
    m.bone(f'{n}1.L', (.21, y0, .86), (.235, y0 + b - .03, .48), par)
    m.bone(f'{n}2.L', (.235, y0 + b - .03, .48), (.245, y0 + .02, .13), f'{n}1.L')
    m.bone(f'{n}3.L', (.245, y0 + .02, .13), (.26, y0 - .16, .06), f'{n}2.L')
m.mirror_bones()

# ---- the cloth: one sheet over both, open below; the halves are of two different costumes, laced together in the middle
rows, NC = [], 27
ys = [(-1.00, .30, .34, 1.42, .92), (-.90, .36, .40, 1.48, .72), (-.62, .43, .45, 1.46, .55), (-.30, .435, .46, 1.40, .53), (.05, .40, .42, 1.30, .60), (.36, .435, .46, 1.37, .54), (.68, .455, .47, 1.42, .52), (.95, .38, .43, 1.36, .60), (1.07, .24, .30, 1.22, .80)]
for y, w, wb, top, low in ys:
    r = []
    for a in np.linspace(-1, 1, NC):
        k = abs(a)
        if k < .56:
            q = k / .56 * math.pi / 2
            x, z = w * math.sin(q) ** .9, top - (.36 * (1 - math.cos(q)) ** 1.0)
        else:
            q = (k - .56) / .44
            x, z = w + (wb - w) * q, (top - .36) * (1 - q) + low * q
        r.append((math.copysign(x, a), y + 0, z))
    rows.append(r)
P = np.array(rows)
sh = loft(P, res=3, cross=5, sharp=180)
def sag(v):
    lo_ = S(-v[:, 2], -1.0, -.55)
    v[:, 0] += np.sign(v[:, 0]) * .022 * np.cos(v[:, 1] * 33) * lo_
    v[:, 2] += .020 * np.cos(v[:, 1] * 33) * lo_
    return v
sh = velvet(sh.warp(sag).solidify(.026))
def cloth(t):
    x, y, z = t.wx, t.wy, t.wz
    mid = .05
    f = t.soft(mid - y + .0, .003)                         # 1 = the front half
    low = np.interp(y, [q[0] for q in ys], [q[4] for q in ys]) + .020 * np.cos(y * 33)
    u = np.where(z > 1.02, np.abs(x) * 1.0, np.abs(x) + (1.02 - z))    # the way down from the spine
    c0 = t.col
    t.paint('#97264f')
    lozenges(t, y, u, .27, .42, '#97264f', '#58132f', gold=False)
    a = t.col.copy()
    t.col = c0
    t.paint(IVORY)
    lozenges(t, y - mid, u - .03, .34, .52, IVORY, '#97264f', gold=False)
    t.col = t.col * (1 - f[:, None]) + a * f[:, None]
    fd = .5 + .5 * np.cos(y * 33)
    k = S(-z, -1.15, -.65)
    t.shade(.40, (1 - fd) ** 1.6 * k, NIGHT).light(.10, S(fd, .8, 1) * k, '#ffb0c0')
    # the seam: a dark gap, gold cord crossed over it
    d = np.abs(y - mid)
    t.paint(GOLD, t.soft(.062 - d) * (1 - t.soft(.040 - d))).raise_(.007, t.soft(.062 - d))
    t.paint('#3a0a22', t.soft(.040 - d))
    zz = ((u / .15) % 1) * 2 - 1
    for sg in (1, -1):
        e = np.abs((y - mid) - sg * zz * .055) * .8
        g = t.soft(.0135 - e) * t.soft(.075 - d)
        t.paint('#ffd787', g).raise_(.008, g)
    g = t.soft(low + .115 - z) * t.soft(z - low - .035)
    t.paint(GOLD, g).raise_(.006, g).paint(OLD, t.band(z, low + .075, .012))
    t.paint(GOLD, t.soft(low + .018 - z))
    # a round saddle patch with the sign, seen from above and behind
    cx, cy = x, y - .66
    r = np.hypot(cx, cy)
    up_ = S(t.n[:, 2], .1, .3)
    t.paint(DEEP, t.soft(.265 - r) * up_).paint(GOLD, t.band(r, .272, .036) * up_)
    w0, n0 = t.w, t.n
    t.w = np.stack([cx, cx * 0, -cy], 1).astype(np.float32)
    t.n = np.stack([cx * 0, -np.where(up_ > .3, 1., -1.), cx * 0], 1).astype(np.float32)
    sign(t, (0, .02), .33)
    t.w, t.n = w0, n0
    ins = S(-(np.sign(x) * t.n[:, 0] * (np.abs(x) > .2) + t.n[:, 2] * (z > 1.1)), .15, .4)
    t.paint('#3d0d28', ins)
    shade_all(t, .3, 1.6, .74, NIGHT, .25)
y = sh.v[:, 1]
k = S(y, -.14, .24)
m.own(sh.brush(cloth), ['fore', 'hind'], np.stack([1 - k, k]))

# ---- neck of cloth, a ruff, and the head
nk = velvet(tube([(0, YF + .02, 1.16), N0 + (0, -.02, .06), (N0 + H0) / 2 + (0, .05, .05), H0 + (0, .04, .0), H0 + (0, -.05, -.02)], [(.24, .20), (.22, .20), (.175, .19), (.155, .165), (.12, .13)], 26, 6, sharp=180))
def neckp(t):
    a = t.around()
    t.paint('#97264f')
    lozenges(t, a, t.z, .20, .24, '#97264f', '#58132f', gold=False)
    shade_all(t, .3, 1.7, .8, NIGHT)
k = nk.p0[:, 2] / nk.p0[:, 2].max()
a, b = S(k, .16, .42), S(k, .78, .98)
m.own(nk.brush(neckp), ['fore', 'neck', 'head'], np.stack([1 - a, a * (1 - b), a * b]))
# mane: a ridge of cut felt, one piece
pts = [np.array([0, YF + .12, 1.44]), N0 + (0, .15, .20), (N0 + H0) / 2 + (0, .20, .16), H0 + (0, .15, .16), H0 + (0, -.02, .20)]
mg = velvet(tube(pts, [(.030, .05), (.042, .12), (.045, .14), (.042, .13), (.028, .06)], 16, 7, sharp=180))
def mane(t):
    t.paint(IVORY)
    k = np.abs(((t.z / .075) % 1) - .5) * 2
    t.shade(.55, S(k, .70, 1), '#8a3a34').raise_(.012, 1 - k)
    t.shade(.3, t.hollow, '#8a3a34')
near_ = mg.p0[:, 2] / mg.p0[:, 2].max()
a, b = S(near_, .05, .30), S(near_, .62, .85)
m.own(mg.brush(mane), ['fore', 'neck', 'head'], np.stack([1 - a, a * (1 - b), a * b]))

def along(p):
    """A point given as (sideways, forward along the muzzle, up from it) -> the room."""
    up_ = np.cross(np.array([1, 0, 0]), HD)
    up_ = up_ if up_[2] > 0 else -up_
    return H0 + np.array([p[0], 0, 0]) + HD * p[1] + up_ * p[2]
UPV = np.cross(np.array([1, 0, 0]), HD); UPV = UPV if UPV[2] > 0 else -UPV
def headp(t):
    d = t.w - H0
    x, f, u = d[:, 0], d @ HD, d @ UPV
    t.paint(IVORY)
    grain(t, 'z', .06, amount=.45)
    # a painted blaze of wine from the brow to the nose, gold lines beside it
    top = S(t.n @ UPV, .1, .4)
    w = np.interp(f, [-.1, .1, .35, .55], [.13, .115, .055, .075])
    t.paint(WINE, t.soft(w - np.abs(x)) * top).paint(GOLD, t.band(np.abs(x), w + .012, .022) * top)
    for i in range(3):
        l = t.soft((1 - np.abs(x) / .05 - np.abs(f - .10 - i * .13) / .05) * .03) * top
        t.paint(GOLD, l).raise_(.005, l)
    for sg in (1, -1):
        t.paint(ROSE, t.soft(.058 - np.hypot(f - .20, u + .035)) * S(np.abs(t.n[:, 0]), .4, .7) * .85)
        t.paint(NIGHT, t.soft(.098 - np.hypot((f - .065) * .80, (u - .055) * 1.45)) * S(np.abs(t.n[:, 0]), .25, .45))
        t.paint(NIGHT, t.soft(.030 - np.hypot(np.abs(x) - .065, (f - .575) * 1.0)))
    t.paint(WINE, t.soft(.018 - np.abs(u + .072 - .03 * S(f, .3, .6))) * (1 - top) * (f > .05))
    t.paint('#6b1030', S(-(t.n @ UPV), .6, .85) * (f > .02))
    chips(t, .03, .3, 5, .2, 'z')
    shade_all(t, .4, 1.6, .86, '#8a3a34')
sk = fuse([tube([along((0, -.12, .02)), along((0, .02, .045)), along((0, .20, .015)), along((0, .42, -.01)), along((0, .58, .0)), along((0, .63, -.01))], [(.13, .13), (.185, .155), (.145, .115), (.105, .080), (.120, .082), (.08, .05)], 24, 6),
           *[tube([along((sg * .11, -.02, .13)), along((sg * .155, .08, .13)), along((sg * .12, .20, .08))], [.045, .055, .03], 12, 4) for sg in (1, -1)]], .018, 4, 4200).use('bone')
sk.p0 = np.stack([sk.v[:, 0], (sk.v - H0) @ UPV, (sk.v - H0) @ HD], 1)
m.add(sk.brush(headp), 'head')
def jawp(t):
    t.paint(IVORY)
    grain(t, 'z', .05, amount=.45)
    t.paint('#6b1030', S(t.n @ UPV, .6, .85))
    t.paint(WINE, t.soft(.016 - np.abs((t.w - H0) @ UPV + .148)) * S(-(t.n @ UPV), -.8, -.2))
    shade_all(t, .4, 1.6, .82, '#8a3a34')
jw = tube([along((0, .0, -.115)), along((0, .16, -.135)), along((0, .40, -.130)), along((0, .55, -.115))], [(.11, .05), (.115, .045), (.085, .040), (.055, .025)], 20, 6, sharp=180).use('bone')
m.add(jw.brush(jawp), 'jaw')
tt = None
for f in (.20, .31, .42, .52):
    for sg in (1, -1):
        g = block((.045, .05, .055), .8, .012, 2).aim(along((sg * (.088 - .06 * max(0, f - .3)), f, -.085)), UPV, HD)
        tt = g if tt is None else tt + g
m.add(tt.use('bone').brush(lambda t: t.paint('#fff0cf').shade(.3, t.hollow, UMBER)), 'jaw')
bd = tube([along((0, .42, -.15)), along((0, .43, -.27)), along((0, .37, -.40))], [(.055, .04), (.06, .045), (.006, .006)], 14, 5, sharp=180)
m.add(velvet(bd).brush(lambda t: t.paint('#97264f').shade(.4, S(np.abs(((t.around() / .035) % 1) - .5) * 2, .6, 1), NIGHT)), 'jaw')
# two great horns that roll in, gold rings painted round them
def hornp(t):
    L = float(t.z.max())
    t.paint(t.ramp(t.z / L, [(0, HONEY), (.5, IVORY), (1, '#fff0d0')]))
    k = (t.z / L * 9) % 1
    t.shade(.55, S(np.abs(k - .5) * 2, .72, 1), UMBER).raise_(.008, 1 - np.abs(k - .5) * 2)
    t.paint(GOLD, t.soft(.05 - t.z)).paint(GOLD, t.soft(t.z - L * .90))
R = .235
pts = []
for i, a in enumerate(np.linspace(100, -250, 11)):
    q = math.radians(a)
    r = R * (1 - .055 * i)
    pts.append(H0 + np.array([.13 + .030 * i + .0022 * i * i, .14 - r * math.cos(q) * 1.0, .10 + r * math.sin(q)]))
hn = tube(pts, [.085, .086, .084, .080, .074, .067, .059, .050, .040, .028, .008], 18, 5, sharp=180).use('bone')
m.add(hn.brush(hornp), 'head', mirror=True)
el = leaf(.30, .15, .03, .012, .5, .12, 8).aim(H0 + (.16, .02, .0), (.95, .10, -.42), (0, -.6, .8))
m.add(velvet(el).brush(lambda t: t.paint(WINE).paint(ROSE, t.soft(.032 - np.abs(t.x)) * S(-t.n[:, 1], -.1, .3))), 'ear.L', mirror=True)
for sg in (1, -1):
    e = ball((.020, .064, .036), 14, 8).aim(along((sg * .168, .068, .058)), UPV * .9 + HD * .35, (0, 0, 1))
    m.add(e.paint(LAMP).use(STRING), 'head')

# ---- four legs: carved, in stockings and boots; the hind pair wears the other costume
def legp(c1, c2):
    def fn(t):
        L = float(t.z.max())
        t.paint(c1)
        k = np.floor(t.z / L * 5) % 2
        t.paint(c2, k)
        shade_all(t, -.2, 1.0, .72, NIGHT)
    return fn
def boot(c):
    def fn(t):
        t.paint(c)
        grain(t, 'y', .05, NIGHT if c != IVORY else HONEY, .2)
        t.paint(GOLD, t.soft(t.wz - .225)).raise_(.006, t.soft(t.wz - .225))
        t.paint(NIGHT, t.soft(.030 - t.wz))
        shade_all(t, -.2, .9, .72, NIGHT)
    return fn
for q, sg in (('.L', 1), ('.R', -1)):
    for n, c1, c2, cb in (('f', IVORY, IVORY, WINE), ('h', '#97264f', IVORY, DEEP)):
        a, b = m.bones[f'{n}1{q}'][:2]
        c, d = m.bones[f'{n}2{q}'][:2]
        m.add(turned(a, b, [(0, .05), (.1, .085), (.45, .082), (.9, .058), (1, .03)], 16, 3).brush(legp(c1, c2)), f'{n}1{q}')
        m.add(knob(b, .062).brush(wood(every=.035)), f'{n}1{q}')
        m.add(turned(c, d, [(0, .03), (.08, .056), (.35, .068), (.8, .048), (1, .04)], 16, 3).brush(legp(c1, c2) if n == 'h' else wood(lo=-.2, hi=1.)), f'{n}2{q}')
        x, y = d[0], d[1]
        st = fuse([tube([(x, y, .26), (x, y, .14), (x + sg * .003, y - .02, .075)], [(.075, .075), (.066, .068), (.075, .07)], 16, 4), tube([(x, y + .05, .055), (x + sg * .008, y - .10, .06), (x + sg * .018, y - .20, .068), (x + sg * .02, y - .245, .12)], [(.06, .05), (.072, .056), (.052, .05), (.018, .018)], 16, 4)], .016, 4, 1300)
        m.add(st.use('bone').brush(boot(cb)), f'{n}3{q}')
# tail: a bell rope
tl = tube([(0, YH + .34, 1.23), (0, YH + .50, 1.20), (0, YH + .60, 1.06), (0, YH + .68, .84)], [.034, .032, .030, .030], 12, 6, sharp=180)
kk = S(tl.p0[:, 2] / tl.p0[:, 2].max(), .35, .60)
m.own(velvet(tl).brush(lambda t: t.paint(GOLD).shade(.5, S(np.abs((((t.z + t.around() * .5) / .07) % 1) - .5) * 2, .6, 1), OLD)), ['tail1', 'tail2'], np.stack([1 - kk, kk]))
ts = tube([(0, YH + .675, .87), (0, YH + .70, .78), (0, YH + .74, .56)], [(.035, .035), (.062, .062), (.085, .085)], 16, 5, sharp=180)
m.add(velvet(ts).brush(lambda t: t.paint('#97264f').shade(.5, S(np.abs(((t.around() / .045) % 1) - .5) * 2, .5, 1), NIGHT).paint(GOLD, t.band(t.z, .10, .035))), 'tail2')

# ---- the bar and the strings
B0, B1 = np.array([0, YF - .42, 2.52]), np.array([0, YH + .22, 2.40])
mid = (B0 + B1) / 2
m.bone('cross', mid, mid + (0, 0, .15), 'root')
L = float(np.linalg.norm(B1 - B0))
def bar(L):
    return lambda t: t.paint(WINE).paint(GOLD, S(np.abs(t.z - L / 2), L * .42, L * .423))
PR = [(0, 0), (.02, .033), (.07, .033), (.09, .020), (.5, .027), (.91, .020), (.93, .033), (.98, .033), (1, 0)]
m.add(turned(B0, B1, PR, 12, 2).brush(bar(L)), 'cross')
YK = []
for c, w in ((B0 + (0, .20, -.015), .34), (B1 - (0, .16, -.015), .28)):
    a, b = c - (w, 0, 0), c + (w, 0, 0)
    m.add(turned(a, b, PR, 12, 2).brush(bar(2 * w)), 'cross')
    YK.append((b, a))
m.add(ring(.062, .017, 22, 8).move(*(mid + (0, 0, .03))).paint(GOLD).use('metal'), 'cross')
m.solid('cross', .8, (.6, 1.4, .06), mid, [B0, B1, *YK[0], *YK[1]], .1, fixed=True)
box_ = lambda y: [(sx * .43, y + sy * .32, z) for sx in (1, -1) for sy in (1, -1) for z in (.55, 1.25)]
m.solid('fore', 1.6, (.8, .7, .7), (0, YF, 1.08), box_(YF), .3)
m.solid('hind', 1.5, (.8, .7, .7), (0, YH, 1.06), box_(YH), .3)
m.link('hind', 'fore', (0, .05, 1.12), None, 34, .8, soft=1 / 420.)
m.loose |= {'fore', 'hind'}
m.solid('neck', .35, (.3, .3, .5), None, [], 0)
m.solid('head', 1.0, (.7, .6, .5), H0 + (0, -.12, .02), [along((0, .62, -.05)), along((.4, -.1, .1)), along((-.4, -.1, .1)), along((0, 0, .3))], .2)
m.solid('jaw', .18, (.2, .5, .1), None, [along((0, .5, -.15))], 0)
m.link('neck', 'fore', N0, None, 42, 2.2)
m.link('head', 'neck', H0, None, 48, 1.4)
m.link('jaw', 'head', J0, 'x', (-9, 34), 3.)
for q, sg in (('.L', 1), ('.R', -1)):
    m.solid('ear' + q, .04, (.25, .1, .1), None, [], 0)
    m.link('ear' + q, 'head', m.bones['ear' + q][0], None, 40, 2.)
    for n, par in (('f', 'fore'), ('h', 'hind')):
        a, b, c = m.bones[f'{n}1{q}'][0], m.bones[f'{n}2{q}'][0], m.bones[f'{n}3{q}'][0]
        m.solid(f'{n}1{q}', .35, (.15, .15, .4), None, [], 0)
        m.solid(f'{n}2{q}', .3, (.13, .13, .36), None, [], 0)
        m.solid(f'{n}3{q}', .3, (.15, .34, .12), c + np.array([0, -.08, -.05]), [(c[0] + sg * .05, c[1] + .10, 0), (c[0] - sg * .05, c[1] + .10, 0), (c[0] + sg * .07, c[1] - .20, .01), (c[0] - sg * .04, c[1] - .20, .01)], 0)
        m.link(f'{n}1{q}', par, a, None, 62, .5)
        m.link(f'{n}2{q}', f'{n}1{q}', b, 'x', (-6, 95), .35)
        m.link(f'{n}3{q}', f'{n}2{q}', c, 'x', (-35, 35), .6)
    m.thread('horn' + q, 'head', H0 + np.array([sg * .20, .13, .345]), 'cross', YK[0][0 if sg > 0 else 1], r=.015, bead=.03)
    m.thread('rump' + q, 'hind', (sg * .20, YH + .06, 1.40), 'cross', YK[1][0 if sg > 0 else 1], r=.015, bead=.03)
    m.thread('back' + q, 'fore', (sg * .20, YF, 1.42), 'cross', B0 + (sg * .2, .30, 0), show=False)
for a, p, b in (('tail1', 'hind', None), ('tail2', 'tail1', None)):
    m.solid(a, .06, (.08, .2, .3), None, [m.bones[a][1]], 0)
    m.link(a, p, m.bones[a][0], None, 70, .7)

m.bone('fx_arc', (0, -2.9, 1.1), (0, -2.9, 1.5), 'root')
m.bone('fx_ring', (0, -3.0, 0), (0, -3.0, .3), 'root')
g = sweep_arc(.62, .98, -10, 95, LAMP, .8) + sweep_arc(.62, .98, 85, 190, LAMP, .8)
m.add(g.rot(-30, 0, 0).move(0, -2.95, .75), 'fx_arc')
m.add(ripple(.95, .18).move(0, -3.0, 0), 'fx_ring')
drapes(m, 2.1, 2.1, -1.62, .04, n=4)

m.stance({})
A0 = {'jaw': {0: (6, 0, 0)}}
m.hang(200, aim=A0)
L = 96
clap = {0: (6, 0, 0), 60: (6, 0, 0), 64: (-4, 0, 0), 68: (20, 0, 0), 72: (-4, 0, 0), 76: (18, 0, 0), 80: (-4, 0, 0), 88: (6, 0, 0), L: (6, 0, 0)}
m.act('idle', L, move={'cross': dict(loc={0: (0, 0, 0), 24: (.04, 0, .04), 48: (0, 0, 0), 72: (-.04, 0, .04), L: (0, 0, 0)}, rot={0: (0, 0, 0), 24: (2, 4, 5), 48: (0, 0, 0), 72: (-2, -4, -5), L: (0, 0, 0)})}, aim={'jaw': clap}, grip={'jaw': {0: 6}},
      pull={'horn.L': {0: 0, 26: -.06, 48: 0, L: 0}, 'horn.R': {0: 0, 48: 0, 72: -.06, L: 0}}, loop=True)
m.act('attack', 80, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, .20, .42), 17: (0, .16, .50), 26: (0, -1.70, .02), 31: (0, -1.95, -.04), 40: (0, -1.80, .06), 58: (0, -.45, .08), 70: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (-20, 0, 0), 17: (-24, 0, 0), 26: (8, 0, 0), 34: (0, 0, 0)})},
      pull={'rump.L': {0: 0, 12: .5, 20: 1.9, 28: 2.0, 38: .0}, 'rump.R': {0: 0, 12: .5, 20: 1.9, 28: 2.0, 38: 0}, 'horn.L': {0: 0, 12: -.10, 24: .25, 34: .1, 46: 0}, 'horn.R': {0: 0, 12: -.10, 24: .25, 34: .1, 46: 0}},
      push={'hind': {0: (0, 0, 0), 16: (0, 0, 0), 18: (0, 13, 0), 26: (0, 13, 0), 29: (0, -10, 4), 34: (0, -14, 2), 40: (0, 0, 0)}}, aim={'jaw': {0: (6, 0, 0), 12: (28, 0, 0), 24: (24, 0, 0), 27: (-6, 0, 0), 48: (6, 0, 0)}, 'neck': {0: (0, 0, 0), 14: (-26, 0, 0), 26: (34, 0, 0), 34: (26, 0, 0), 50: (0, 0, 0)}, 'head': {0: (0, 0, 0), 14: (-10, 0, 0), 26: (30, 0, 0), 34: (22, 0, 0), 50: (0, 0, 0)},
           'f1.L': {0: (0, 0, 0), 14: (-55, 0, 0), 24: (-30, 0, 0), 32: (0, 0, 0)}, 'f1.R': {0: (0, 0, 0), 14: (-38, 0, 0), 24: (-46, 0, 0), 32: (0, 0, 0)}, 'f2.L': {0: (0, 0, 0), 14: (70, 0, 0), 26: (10, 0, 0)}, 'f2.R': {0: (0, 0, 0), 14: (55, 0, 0), 26: (10, 0, 0)}},
      grip={'jaw': {0: 6, 10: 14, 40: 14, 54: 6}, 'neck': {0: 1, 8: 7, 38: 7, 54: 1}, 'head': {0: 1, 8: 7, 38: 7, 54: 1}, **{f'f{i}{q}': {0: 1, 8: 8, 26: 8, 36: 1} for i in (1, 2) for q in ('.L', '.R')}}, carry=('cross', {0: .3, 18: .6, 80: .9}),
      fx=[dict(bone='fx_arc', start=23, peak=28, hold=30, end=39), dict(bone='fx_ring', start=27, peak=34, hold=36, end=47)], hit=27)
m.act('defend', 68, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, .32, -.10), 46: (0, .32, -.10), 60: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (6, 0, 0), 46: (6, 0, 0), 60: (0, 0, 0)})}, aim={'jaw': {0: (-4, 0, 0)}, 'neck': {0: (0, 0, 0), 12: (30, 0, 0), 46: (30, 0, 0), 58: (0, 0, 0)}, 'head': {0: (0, 0, 0), 12: (24, 0, 0), 46: (24, 0, 0), 58: (0, 0, 0)}},
      grip={'jaw': {0: 8}, 'neck': {0: 1, 8: 6, 46: 6, 58: 1}, 'head': {0: 1, 8: 6, 46: 6, 58: 1}}, pull={'horn.L': {0: 0, 12: .3, 46: .3, 58: 0}, 'horn.R': {0: 0, 12: .3, 46: .3, 58: 0}}, carry=('cross', {0: .5}), bones=lambda f: draw_drapes(f, (6, 15), (46, 57)), guard=(15, 46))
SL = {'horn.L': .6, 'horn.R': .6, 'rump.L': .16, 'rump.R': .16, 'back.L': .14, 'back.R': .14}
m.act('summon', 74, move={'cross': dict(loc={0: (0, .1, 2.0), 22: (0, 0, .02), 32: (0, 0, -.06), 46: (0, 0, .10), 58: (0, 0, 0)}, rot={0: (-10, 0, 26), 22: (4, 0, -5), 38: (0, 0, 0)})}, pull={k: {0: v, 32: v, 46: -.03, 58: 0} for k, v in SL.items()}, aim={'jaw': {0: (4, 0, 0), 44: (4, 0, 0), 48: (26, 0, 0), 52: (-4, 0, 0), 56: (20, 0, 0), 60: (-4, 0, 0), 66: (6, 0, 0)}},
      grip={'*': {0: .06, 32: .06, 48: 1.8, 62: 1}, 'jaw': {0: 1, 40: 1, 45: 10, 66: 6}}, carry=('cross', {0: .4}), limp=50)
m.act('hit', 42, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .26, .04), 14: (0, .12, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-9, 6, 8), 14: (4, -4, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .06, 14: .06, 26: 2, 36: 1}, 'jaw': {0: 6, 2: .1, 14: .1, 28: 6}},
      pull={k: {0: 0, 3: v * .6, 13: v * .6, 25: 0} for k, v in SL.items()}, push={'fore': {0: (0, 0, 0), 1: (0, 45, 10), 5: (0, 0, 0)}, 'head': {0: (0, 0, 0), 1: (20, 45, 10), 4: (0, 0, 0)}})
m.act('defeat', 92, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 30: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (5, 4, 0), 30: (-3, -4, 0)})}, cut={'rump.L': 8, 'rump.R': 11, 'horn.R': 20, 'horn.L': 27, 'back.L': 24, 'back.R': 27}, free={'cross': 36},
      grip={'*': {0: 1, 8: .5, 26: .03}, 'jaw': {0: 6, 20: .3}}, push={'hind': {0: (0, 0, 0), 10: (0, 0, 0), 14: (5, 3, 0), 24: (0, 0, 0)}, 'fore': {0: (0, 0, 0), 27: (0, 0, 0), 30: (-5, 0, 0), 40: (0, 0, 0)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=30, yaw=42, pitch=6, zoom=1.05), soft=0)
