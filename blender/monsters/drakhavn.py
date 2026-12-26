"""Drakhavn, the Ship that Woke: a dragon that is a longship. The hull of overlapping planks is his ribcage and it is open: inside burns the northern light. The stem is his neck, the
stern his tail, both rolled at the end; four oak legs shod with iron, shields along the gunwale, and for wings two striped sails with the sign, on yards that bend.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *
from norse import _stitch

m = Beast('drakhavn', 'Drakhavn, the Ship that Woke', deck='Norse', attribute='WIND', type='Dragon', level=8, role='ace', atk=3100, defense=2500, accent='#5fe3e8', range='ranged',
          lore='They buried the king in his ship, with his shields, under a hill, so that he would have something to sail in. Nobody had asked the ship. One winter night, when the sky was green, it got up and left. The king was not on board.')
m.budget, m.aim, m.size = 70000, 50000, 1.36
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
tr = lambda P, r, s=24, **kw: tube(P, r, s, 5, sharp=180, **kw)
# ================================================================ bones
bb('root', (0, 0, 0), (0, 0, .4))
bb('body', (0, .30, 1.35), (0, -.60, 1.40), 'root')
NK = np.array([(0, -1.18, 1.42), (0, -1.66, 1.72), (0, -1.84, 2.28), (0, -1.70, 2.84), (0, -1.92, 3.28), (0, -2.28, 3.42)])
NB = m.chain('neck', NK, 'body')
bb('head', NK[-1], NK[-1] + A(0, -.6, 0), NB[-1]); bb('jaw', NK[-1] + A(0, -.20, -.10), NK[-1] + A(0, -.8, -.14), 'head')
TL = np.array([(0, 1.55, 1.40), (0, 2.02, 1.66), (0, 2.34, 2.16), (0, 2.34, 2.76), (0, 2.02, 3.10), (0, 1.72, 2.92), (0, 1.78, 2.66)])
TB = m.chain('tail', TL[:5], 'body')
LEG = {'f': (A(.68, -.78, 1.05), A(.90, -.52, .82), A(.86, -.70, .36), A(.86, -.80, 0)), 'h': (A(.66, 1.00, 1.08), A(.94, .66, .88), A(.88, 1.20, .50), A(.88, 1.04, 0))}
W = [A(.84, -.62, 1.80), A(1.56, -.36, 2.78), A(2.38, -.24, 3.00), A(3.33, .10, 2.86)]
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEG.items():
        bb(f + 'a' + n, a * s, b * s, 'body'); bb(f + 'b' + n, b * s, c * s, f + 'a' + n); bb(f + 'c' + n, c * s, (p + A(0, -.1, .06)) * s, f + 'b' + n)
        m.leg(f + n, (f + 'a' + n, f + 'b' + n, f + 'c' + n), p * s, c * s, (q * .10, 1, .05) if f == 'f' else (q * .25, -1, .1))
    for i in range(3):
        bb(f'w{i}' + n, W[i] * s, W[i + 1] * s, f'w{i - 1}' + n if i else 'body')
m.soft = [dict(bones=TB[1:], w=.36, amp=2.2, axis=(0, 0, 1), most=16)]

# ================================================================ the hull: one shell, outside and inside
Y0, Y1 = -1.42, 1.78
bw = lambda y: .98 * np.maximum(1 - np.abs((y - .16) / 1.72) ** 2.6, .02) ** .60
zt = lambda y: 1.72 + .30 * ((y - .16) / 1.6) ** 2
zk = lambda y: .82 + .42 * np.abs((y - .16) / 1.6) ** 3.2
NY, NS = 40, 15
ys_, ss = np.linspace(Y0, Y1, NY), np.linspace(-1, 1, 2 * NS - 1)


def hull_pt(y, s, d=0.):
    """Outside of the hull: s -1..1 from gunwale to gunwale over the keel; d metres inwards."""
    b, a = bw(y) - d * .9, np.abs(s)
    x = np.sign(s) * np.maximum(b, .01) * np.sin(np.minimum(a * 1.12, 1) * pi / 2) ** .80
    return np.stack([x, y + 0 * x, zk(y) + d + (zt(y) - zk(y) - d) * a ** 1.75], -1)


V, P0 = [], []
for i, y in enumerate(ys_):
    o, n_ = hull_pt(np.full(len(ss), y), ss), hull_pt(np.full(len(ss), y), ss, .075)
    V += [o, n_[::-1]]
    ar = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); ar = np.abs(ar - ar[len(ss) // 2])
    P0 += [np.stack([ar, np.zeros(len(ss)), np.full(len(ss), y)], 1), np.stack([ar[::-1], np.ones(len(ss)), np.full(len(ss), y)], 1)]
k = 2 * len(ss)
ix = np.arange(NY * k).reshape(NY, k)
F = [(ix[i, j], ix[i, (j + 1) % k], ix[i + 1, (j + 1) % k], ix[i + 1, j]) for i in range(NY - 1) for j in range(k)]
hull = Geo(np.vstack(V), F, mat='stone', sharp=70); hull.p0 = np.vstack(P0)
c = hull.v[list(F[20 * k + len(ss) // 2])]
if np.cross(c[2] - c[0], c[3] - c[1])[2] > 0:
    hull.f = [q[::-1] for q in hull.f]
OK0, OK1, OK2 = '#2f2a2e', '#5d4c46', '#9a8372'                            # oak that has lain in the ice: grey-brown


def wood(t, u, v, wide=.15, cols=(OK0, OK1, OK2)):
    """Clinker planks: each lies over the next with a shadow under its edge; u across the planks, v along them."""
    b = np.floor(u / wide); f = u / wide - b
    r = np.abs(np.sin(b * 12.99 + 3) * 43758.5) % 1
    g = np.sin((f * 5 + 1.3 * np.sin(v * 2.1 + r * 20) + r * 9) * 2.4) * .5 + .5
    t.paint(t.ramp(np.clip(.22 + .35 * r + .28 * f + .16 * g, 0, 1), [(0, cols[0]), (.5, cols[1]), (1, cols[2])]))
    t.shade(.75, smoothstep(f, .16, .0), IR0).raise_(.016, f)
    t.light(.35, smoothstep(f, .88, .97), ICE3)
    return b, f


def hull_(t):
    ar, y = t.x, t.z
    inside = t.y > .5
    wood(t, ar, y)
    top_ = zt(y) - t.wz
    b, _ = t.spots(.30, .020, 1, vary=0, jitter=0, on=(y, 0 * y + .15, np.floor(ar / .15) * .30 + .15)) if 0 else (0 * y, 0)
    on = t.soft(.20 - top_) * (1 - inside)                                # the strake under the gunwale carries the endless line
    belt(t, y, top_ - .115, .100, 3, line=.024, deep=.016, area=on)
    t.paint(PALE1, smoothstep(top_, .022, .008)).paint('#1c4a58', inside * .55)
    t.paint('#3affc0', inside * smoothstep(t.wz, 1.62, 1.30) * .55)        # light from within on the planks
    kl = smoothstep(ar, .075, .055) * (1 - inside)
    t.paint(IR1, kl).raise_(.015, kl)
    t.paint(ICE4, (1 - inside) * smoothstep(np.abs((ar - .62) - .05 * np.sin(y * 5)), .05, .02) * 0)
    t.shade(.6, t.hollow * (1 - inside), NIGHT)


m.add(dens(hull.paint('#ffffff').surface('smooth').brush(hull_), 1.15), 'body')
# the northern light: a pool that fills the hull, with standing waves
ny, nx = 34, 15
yy = np.linspace(Y0 + .22, Y1 - .20, ny)
V, P0 = [], []
for y in yy:
    b = float(bw(y)) * .92
    for u in np.linspace(-1, 1, nx):
        V.append((u * b, y, 1.40 + .16 * ((y - .16) / 1.6) ** 2 + .055 * math.sin(y * 7 + u * 2.5) * (1 - u * u)))
ix = np.arange(ny * nx).reshape(ny, nx)
pool = Geo(np.array(V), [(ix[i, j], ix[i, j + 1], ix[i + 1, j + 1], ix[i + 1, j]) for i in range(ny - 1) for j in range(nx - 1)], mat='glow:#5fe3e8', sharp=180)
if pool.normals()[len(pool.v) // 2][2] < 0:
    pool.f = [q[::-1] for q in pool.f]


def pool_(t):
    w = t.wy + .25 * np.sin(t.wx * 5 + t.wy * 2)
    q = np.clip(.5 + .5 * np.sin(w * 2.6), 0, 1)
    polar(t, q, t.wy * .8 + .5 * t.wx)
    t.shade(.55, smoothstep(np.abs(t.wx) / np.maximum(bw(t.wy), .05), .60, .95), '#0f3a6a')


m.add(pool.paint('#ffffff').brush(pool_), 'body')
for y in (-.72, .16, 1.04):                                               # three thwarts across it, in one piece with their knees
    b = float(bw(y)) * .97
    P = [(-b, y, zt(y) - .02), (-b * .7, y, zt(y) - .10), (0, y, zt(y) - .13), (b * .7, y, zt(y) - .10), (b, y, zt(y) - .02)]
    g = tube(P, [(.075, .05)] * 5, 10, 4, sharp=60)
    m.add(g.paint('#ffffff').use('stone').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#2a8f86'), (0, OK1), (1, OK2)])), belt(t, t.z - .6, t.x, .050, 2, line=.012, area=(t.n[:, 2] > .5) * 1.))), 'body')


# ================================================================ neck and tail: stem and stern
def stem(R, LN, back=1):
    def fn(t):
        z = t.z; a = np.arctan2(t.x, t.y)
        # the side towards the bow of the curve carries an endless band of interlace, the rest is planks
        aa = np.abs(a)
        r = np.interp(z, np.linspace(0, LN, len(R)), R)
        wood(t, aa * r + .07, z, .13)
        y = (aa - pi / 2) * r
        h = r * .52
        on = t.soft(h - np.abs(y)) * smoothstep(z, .30, .36) * smoothstep(z, LN - .10, LN - .16)
        kn = plait(t, z, y / np.maximum(h, .03) * .20, .175, 3, period=.62, w=.034)
        lay(t, kn, (PALE1, PALE), IR0, on, .015)
        t.paint(AUR[1][1], kn.line * on)
        e = t.band(np.abs(y), h, .022) * smoothstep(z, .30, .36) * smoothstep(z, LN - .10, LN - .16)
        t.paint(PALE, e).raise_(.010, e)
        t.shade(.6, t.hollow, NIGHT)
    return fn


RN = [.54, .48, .40, .335, .290, .265]
g = tube(NK, [(r * .82, r) for r in RN], 24, 6, sharp=180)
LN = float(np.sum(np.linalg.norm(np.diff(spline(NK, 6), axis=0), axis=1)))
m.add(dens(g.paint('#ffffff').use('stone').surface('smooth').brush(stem(RN, LN)), 1.1), bones=['body'] + NB, power=6)
RT = [.50, .41, .31, .175, .130, .100, .060]
g = tube(TL, [(r * .82, r) for r in RT], 22, 6, sharp=180)
LT = float(np.sum(np.linalg.norm(np.diff(spline(TL, 6), axis=0), axis=1)))
m.add(g.paint('#ffffff').use('stone').surface('smooth').brush(stem(RT, LT)), bones=['body'] + TB, power=6)

# ================================================================ head: the carved beast of the prow
O = NK[-1]
hp = [ball((.215, .29, .20), 24, 16).move(0, -.16, .06), tr([(0, .12, .0), (0, -.10, .04)], [(.19, .20), (.20, .19)]),
      tr([(0, -.26, .08), (0, -.52, .045), (0, -.78, .04), (0, -.94, .07)], [(.185, .145), (.140, .105), (.118, .088), (.105, .082)])]
for q, _ in SIDES:
    hp += [ball((.075, .17, .050), 16, 10).rot(-14, 0, q * 10).move(q * .125, -.33, .190), ball((.105, .17, .13), 16, 10).move(q * .135, -.13, -.02)]
    lp = np.array([(q * .150, .02, .10), (q * .215, .20, .16), (q * .25, .40, .28), (q * .25, .50, .46), (q * .24, .42, .58), (q * .23, .32, .52), (q * .23, .36, .43)])
    hp.append(tr(lp, [.090, .085, .072, .060, .050, .042, .030], 12))     # the lappet that rolls back: his only horns
t_ = np.linspace(0, 1, 13); b_ = -pi * .5 + t_ * pi * 1.8
sp = np.stack([0 * t_, -.95 - .125 * (1 - .52 * t_) * cos(b_), .185 + .125 * (1 - .52 * t_) * sin(b_)], 1)
hp.append(tr(np.vstack([[(0, -.80, .05)], sp]), np.interp(np.linspace(0, 1, 14), [0, .3, 1], [.085, .070, .040]).tolist(), 16))
skull = fuse(hp, .0185, 3, 6400)
HS = Skin(skull, far=.8)


def face(t):
    x, y, z, up = np.abs(t.x), t.y, t.z, t.n[:, 2]
    g = np.sin((z * 26 + 1.6 * np.sin(y * 7) + x * 9) * 2) * .5 + .5
    t.paint(t.ramp(np.clip(.30 + .25 * g + (z + .1) * 1.2, 0, 1), [(0, OK0), (.45, OK1), (1, OK2)])).raise_(.005, g)
    pale = np.maximum(smoothstep(up, .30, .70) * smoothstep(x, .12, .05) * smoothstep(y, -.28, -.42), smoothstep(up, .2, .6) * smoothstep(np.abs(x - .125), .075, .03) * smoothstep(np.abs(y + .33), .19, .12))
    t.paint(PALE, pale)
    P_ = Pad(t, -y, z, np.abs(t.n[:, 0]) > .15)
    ln = np.maximum.reduce([P_.line([(-.02, .02), (.16, .06), (.34, .10), (.50, .10), (.70, .09), (.86, .12)], .026, taper=.5), P_.line([(.28, -.040), (.50, -.026), (.74, -.020), (.92, .005)], .024, taper=.3),
                             P_.line([(-.02, -.10), (.06, .0), (.02, .12)], .022), P_.line([(-.06, .10), (-.22, .17), (-.36, .27), (-.45, .40)], .024, taper=.4)])
    t.paint(PALE, ln).raise_(.010, ln)
    c = np.hypot(-y - .95, z - .185)
    sw = (np.abs(((np.arctan2(z - .185, -y - .95) / (2 * pi) - c / .092) % 1) - .5) < .13) * (c < .155) * (np.abs(t.n[:, 0]) > .45)
    t.paint(PALE, sw * 1.).raise_(.008, sw * 1.)
    k = np.hypot((-y - .42) / .115, (z - .110) / .046)
    t.paint(IR0, smoothstep(k, 1.25, 1.0) * (x > .07))
    t.paint('#1f6f78', smoothstep(up, -.55, -.85) * smoothstep(y, -.30, -.38) * (z < .03))
    t.shade(.65, t.hollow, NIGHT)


def on_head(g, bone='head'):
    p0 = g._p0().copy(); g.move(*O); g.p0 = p0
    return m.add(g, bone)


on_head(dens(skull.paint('#ffffff').use('stone').surface('smooth').tile('lacquer', plain=True).brush(face), 1.7))
jaw = fuse([tr([(0, -.16, -.10), (0, -.42, -.115), (0, -.68, -.105), (0, -.88, -.070)], [(.165, .062), (.128, .052), (.096, .044), (.068, .036)])], .0165, 3, 1300)


def jaw_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, OK2), (0, OK1), (.55, OK0), (.8, '#2a8f86'), (1, '#5fe3e8')]))
    P_ = Pad(t, -t.y, t.z, np.abs(t.n[:, 0]) > .3)
    l = P_.line([(.26, -.098), (.56, -.090), (.86, -.060)], .022)
    t.paint(PALE, l).raise_(.008, l).shade(.5, t.hollow, NIGHT)


on_head(dens(jaw.paint('#ffffff').use('stone').surface('smooth').tile('lacquer', plain=True).brush(jaw_), 1.2), 'jaw')
for q, n in SIDES:
    p, nn = HS.ray((q * .07, -.42, .112), (q, -.42, .20))
    bb('eye' + n, O + p, O + p + nn * .08, 'head')
    m.add(eye_(O + p + nn * .005, nn, (q * .4, 1, .60), .078, .030), 'eye' + n)
    for y, x, l, r in ((-.86, .075, .150, .027), (-.70, .096, .085, .021), (-.56, .112, .075, .020)):
        on_head(tube([(q * x, y, -.015), (q * x * 1.05, y - .012, -.015 - l * .55), (q * x * .98, y + .02, -.015 - l)], [r, r * .8, .003], 8, 2, sharp=180).paint('#eef4f2').use('bone'))
    for y, x, l, r in ((-.80, .054, .120, .024), (-.62, .082, .070, .019)):
        on_head(tube([(q * x, y, -.085), (q * x * 1.10, y - .008, -.085 + l * .55), (q * x * 1.04, y + .015, -.085 + l)], [r, r * .8, .003], 8, 2, sharp=180).paint('#eef4f2').use('bone'), 'jaw')
# a torc with the sign where neck and hull meet
R = .235
p = A(0, -1.80, 1.42)
m.add(dens(brooch(R).brush(sign(R)).aim(p, unit(A(0, -1, .02)), UP), 1.5), NB[0])


# ================================================================ legs of oak, shod with iron
def leg_(t):
    wood(t, np.arctan2(np.abs(t.wx) - .86, t.wy) * .12 + .2, t.wz, .11)
    z = t.wz
    ir = smoothstep(z, .335, .325)
    iron(t2 := t, z, 0, .36, (IR0, IR1, IR2)) if 0 else None
    t.paint(t.ramp(z, [(0, IR0), (.35, IR2)]), ir)
    c = smoothstep(z, .30, .24)
    f = np.where(np.abs(t.wy - LEG['f'][3][1]) < .45, 0, 1)
    py = np.where(f == 0, LEG['f'][3][1], LEG['h'][3][1])
    t.paint(PALE1, smoothstep(py - .30 - t.wy, 0, .02) * (z < .2))
    cx = np.where(f == 0, .86, .88)
    a = np.arctan2(np.abs(t.wx) - cx, -(t.wy - np.where(f == 0, -.72, 1.17)))
    belt(t, a * .115, z - .415, .070, 2, count=(4, 2 * pi * .115), line=.020, deep=.012)
    t.shade(.55, t.hollow, NIGHT)


RR = {'f': ((.17, .24), (.17, .21), (.135, .155), (.115, .125), (.105, .110)), 'h': ((.18, .28), (.18, .24), (.145, .165), (.110, .130), (.100, .108))}
for f in 'fh':
    m.add(dens(paw_leg(*LEG[f], RR[f], .165, 4, .11, .024, 1900).paint('#ffffff').use('stone').surface('smooth').brush(leg_), .85), bones=[f + 'a.L', f + 'b.L', f + 'c.L'], power=7, mirror=True)

# ================================================================ shields along the gunwale, overlapping like tiles
RS = .280
TINT = (ICE1, None, ICE3, None, ICE1)
for q, n in SIDES:
    for i, y in enumerate((-.90, -.44, .02, .48, .94, 1.38)):
        p = hull_pt(np.array([y]), np.array([.93 * q]))[0]
        nn = unit(A(q, 0, .10) + A(0, .42 * (y - .16), 0))
        m.add(dens(round_shield(RS, .16, 22).brush(lambda t, c=(ICE1, OK2, ICE4)[i % 3]: shield(t, t.x, t.y, RS, c)).rot(0, 0, 0).aim(p + nn * (.055 + .012 * (i % 2)) - UP * .06, unit(nn + A(0, -.16, 0)), UP), 1.25), 'body')

# ================================================================ sails for wings
ARM = spline(np.array([W[0], W[0] * .5 + W[1] * .5 + A(-.04, 0, .06), W[1], W[2], W[3]]), 10)
sA = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ARM, axis=0), axis=1))]); LA = sA[-1]; sA /= LA
NU, NV = 36, 14
V, P0, KK = [], [], []
for i in range(NU):
    k = i / (NU - 1)
    a = np.array([np.interp(k, sA, ARM[:, j]) for j in range(3)])
    foot = np.array([np.interp(k, [0, .30, .55, .80, 1], v) for v in ([.98, 1.58, 2.23, 2.88, 3.30], [1.42, 1.72, 1.72, 1.36, .55], [1.78, 1.62, 1.72, 2.00, 2.44])])
    foot = foot + A(0, -.10, .05) * abs(math.sin(k * pi * 4))              # the free edge is cut in bows
    for j in range(NV):
        v = j / (NV - 1)
        p = a + (foot - a) * v
        p = p + A(.10, .10, 1) * (.24 * math.sin(pi * v) * (.45 + .55 * math.sin(pi * min(k * 1.05, 1))))      # wind in it
        V.append(p); P0.append((k * LA, 0, v)); KK.append(k)
ix = np.arange(NU * NV).reshape(NU, NV)
sail = Geo(np.array(V), [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(NU - 1) for j in range(NV - 1)], mat='cloth', sharp=180)
sail.p0 = np.array(P0, float); KK = np.array(KK); VV = sail.p0[:, 2].copy()
if sail.normals()[NU * NV // 2][2] < 0:
    sail.f = [q[::-1] for q in sail.f]
n1 = len(sail.v)
sail.solidify(.020)
rep = lambda x: np.concatenate([x, x]) if len(sail.v) == 2 * n1 else np.resize(x, len(sail.v))
k_, v_ = rep(KK), rep(VV)
s1, s2 = float(np.interp(W[1][0], ARM[:, 0], sA)), float(np.interp(W[2][0], ARM[:, 0], sA))
a1, a2 = smoothstep(k_, s1 - .10, s1 + .10), smoothstep(k_, s2 - .10, s2 + .10)
hb = smoothstep(v_, .35, 1.) * smoothstep(k_, .30, .02)                      # the inner corner stays with the hull
sail.w = ('map', {'body': hb, 'w0.L': (1 - hb) * (1 - a1), 'w1.L': (1 - hb) * a1 * (1 - a2), 'w2.L': (1 - hb) * a1 * a2}, 0)


def sail_(t):
    s, v = t.x, t.z
    x = s - LA * .56; yv = (v - .50) * 1.22
    b = np.floor(s / .30)
    t.paint(t.pick(np.where(b % 2 == 0, .2, .8), [ICE4, ICE1])).shade(.30, smoothstep(np.abs(s / .30 - b - .5), .44, .50), NIGHT)
    t.shade(.28, smoothstep(v, .75, .0) * .8, NIGHT).light(.25, np.exp(-((v - .45) / .2) ** 2), ICE4)
    e = (1 - v) * 1.55
    belt(t, s, e - .125, .100, 3, (PALE1, PALE), IR0, .022, .008, period=.60)
    knot(t, x, yv, .47, (PALE1, PALE), IR0, .010)
    c = np.hypot(x, yv)
    t.paint(AUR[0][1], t.band(c, .505, .030))
    for u in (.30, .62, .88):                                             # battens
        k = t.band(s, LA * u, .030) * t.soft(c - .53)
        t.paint(OK1, k).raise_(.010, k)
    t.shade(.4, t.hollow, NIGHT)


m.add(dens(sail.paint('#ffffff').brush(sail_), 1.0), mirror=True)
yard = tube(ARM[::4], np.interp(np.linspace(0, 1, len(ARM[::4])), [0, .35, .7, 1], [.125, .095, .070, .035]), 14, 2, sharp=180)


def yard_(t):
    a = np.arctan2(t.x, t.y)
    wood(t, a * .09 + .4, t.z, .10)
    for u in (.10, .43, .72):
        belt(t, a * .085, t.z - LA * u, .065, 2, count=(3, 2 * pi * .085), line=.020, deep=.012)
    t.shade(.5, t.hollow, NIGHT)


m.add(yard.paint('#ffffff').use('stone').surface('smooth').brush(yard_), bones=['w0.L', 'w1.L', 'w2.L'], power=6, mirror=True)

# ================================================================ stance and moves
MO = O + A(0, -.80, -.04)
X = effects(m, hit=(0, -4.7, .9), ward=(0, -2.9, 1.9), R=1.75, big=1.5, ice=7, flakes=6)
lights(m, (0, -4.7, .0), 3, 3.0, 1.9)
for i in range(2):                                                       # breath: two twisting ribbons of the light
    fx_bone(m, f'fx_polar{i}', MO, FRONT)
    g = breath(2.7, .40, 3, i * 2 + 1, .9, 26)
    k = np.clip(g.v[:, 2] / 2.7, 0, 1)
    g.col[:, :3] = ramp(AUR, np.clip(.05 + .85 * k, 0, 1)) * .8 + .2
    m.add(g.aim(MO, unit(A(0, -1, -.42)), UP), f'fx_polar{i}')


def ps(body=(0, 0, 0), at=(0, 0, 0), neck=(0, 0, 0), bow=0, head=(0, 0, 0), jaw=0, tail=0, up=0, sweep=0, fold=0):
    """neck: turn of every neck bone; bow > 0 curls the neck back into an S; up / sweep / fold: the sails."""
    up = min(up + 44, 66) if fold == 0 else up; at = (at[0], at[1], at[2] - .20)   # low on his legs;                                       # at rest both sails stand in a V
    k = {'body': dict(rot=body, loc=at), 'head': head, 'jaw': (jaw, 0, 0)}
    for i, b in enumerate(NB):
        k[b] = (neck[0] + bow * (1, .6, -.2, -.9, -.8)[i], neck[1], neck[2])
    for i, b in enumerate(TB):
        k[b] = (tail * (1 - .2 * i), 0, 0)
    for q, n in SIDES:
        k['w0' + n] = (0, -q * up, q * sweep); k['w1' + n] = (0, -q * (up * .35 - fold), q * sweep * .5); k['w2' + n] = (0, -q * (up * .25 - fold * 1.1), q * sweep * .4)
    return k


m.stance({})
m.base = {'f.L': A(.02, -.14, 0), 'f.R': A(-.02, .08, 0), 'h.L': A(.02, .12, 0), 'h.R': A(-.02, -.12, 0)}
STILL = ps(at=(0, 0, -.05), head=(8, 0, 0))
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 120                                                           # he rocks a little, like a ship at anchor
    m.move('idle', IDLE, merge({0: STILL, 30: ps(body=(1, 1.6, 0), at=(0, 0, -.03), neck=(-1, 0, 2), head=(6, 0, 5), jaw=3, tail=2, up=4), 60: ps(at=(0, 0, -.07), neck=(1.2, 0, 0), head=(7, 0, 0), jaw=6, tail=-2, up=-3),
                                90: ps(body=(1, -1.6, 0), at=(0, 0, -.03), neck=(-1, 0, -2), head=(6, 0, -5), jaw=3, tail=2, up=4), IDLE: STILL}, eyelids((0, 1), (72, 1), (76, .1), (81, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT = 88, 44                                                    # he rears like a ship on a wave, light fills the hull, the sails clap forward and roll it out as a curtain of northern light
    K = merge({0: STILL, 10: ps(body=(-6, 0, 0), at=(0, .16, .00), neck=(-3, 0, 0), bow=-5, head=(10, 0, 0), jaw=4, tail=6, up=8, sweep=16), 18: ps(body=(-13, 0, 0), at=(0, .30, .22), neck=(-4, 0, 0), bow=-8, head=(12, 0, 0), jaw=6, tail=10, up=14, sweep=30),
               27: ps(body=(-25, 0, 0), at=(0, .46, .56), neck=(-2, 0, 0), bow=-10, head=(20, 0, 0), jaw=10, tail=14, up=20, sweep=38), 33: ps(body=(-28, 0, 0), at=(0, .46, .64), neck=(-1, 0, 0), bow=-10, head=(20, 0, 0), jaw=16, tail=14, up=20, sweep=36),
               37: ps(body=(-16, 0, 0), at=(0, .16, .40), neck=(3, 0, 0), bow=-2, head=(4, 0, 0), jaw=30, tail=4, up=-2, sweep=0), 41: ps(body=(-1, 0, 0), at=(0, -.22, .06), neck=(6, 0, 0), bow=3, head=(-14, 0, 0), jaw=38, tail=-8, up=-20, sweep=-40),
               HIT: ps(body=(6, 0, 0), at=(0, -.38, -.12), neck=(8, 0, 0), bow=5, head=(-20, 0, 0), jaw=36, tail=-12, up=-26, sweep=-50), 50: ps(body=(8, 0, 0), at=(0, -.42, -.20), neck=(8, 0, 2), bow=4, head=(-18, 0, 3), jaw=24, tail=-8, up=-22, sweep=-40),
               58: ps(body=(2, 1.4, 0), at=(0, -.30, -.08), neck=(5, 0, -2), bow=2, head=(-8, 0, -3), jaw=12, tail=2, up=-4, sweep=-12), 68: ps(body=(-2, -1.4, 0), at=(0, -.12, -.02), neck=(1, 0, 0), head=(5, 0, 0), jaw=5, tail=5, up=8, sweep=6), 78: ps(body=(1, .8, 0), at=(0, -.02, -.06), head=(8, 0, 0), jaw=2, up=-2), ATT: STILL}, eyelids((0, 1), (22, .6), (36, 1.15), (62, 1), (ATT, 1)))
    ST = {}
    for l, i in (('f.L', 1), ('f.R', 0)):                                # the forelegs leave the ground, paw the air and come down with the blow
        ST[l] = track({0: (0, 0, 0, 0), 11 + i: (0, 0, 0, 0), 18 + i: (0, -.05, .42, 24), 27 + i: (0, -.18 - .12 * i, 1.32, 34), 33 + i: (0, -.30 + .16 * i, 1.46, 26), 38 + i: (0, -.42, .86, 8), 43 + i: (0, -.42, .02, -4), 46 + i: (0, -.42, 0, 0), 60 + 6 * i: (0, -.42, 0, 0), 64 + 6 * i: (0, -.18, .16, 14), 69 + 6 * i: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})
    MF = m.track(ATT, K, ST)
    for i in range(3):                                                   # three folds of one curtain: gathered in the hull, then rolled out one close behind the other
        go_, foot = 34 + i, A(0, -4.7, 0)
        hull = lambda f: np.asarray(MF(f, 'body', (0, -.10 + .45 * i, 2.05))) - foot
        ks = [(f, (.40 + .16 * g, .40 + .20 * g, .10 + .85 * g), tuple(hull(f)), (0, 0, 90 + 24 * (i - 1) + 3 * (f - 14))) for f, g in ((14 + 2 * i, .0), (20 + i, .35), (27, .8), (32, 1.), (go_, 1.05))]
        a0, a1 = hull(go_), A(0, -.55 + .60 * i, .02)
        for f in range(go_ + 1, HIT + i + 1):
            k = (f - go_) / (HIT + i - go_); e = k ** .85
            ks.append((f, (.58 + .60 * min(1, 1.8 * k), .6 + .5 * k, .92 + .18 * sin(pi * k)), tuple(a0 + (a1 - a0) * A(e, e, 1 - (1 - k) ** 2)), (12 * sin(pi * k), 0, (90 + 24 * (i - 1) + 63) * max(0, 1 - 2.2 * k))))
        h = HIT + i
        ks += [(h + 3, (1.2, 1.1, 1.0), tuple(a1 + A(0, -.35, 0)), (16, 0, 0)), (h + 7, (1.26, 1.1, .80), tuple(a1 + A(0, -.80, .05)), (44, 0, 0)), (h + 12, (1.26, 1.0, .34), tuple(a1 + A(0, -1.20, .06)), (70, 0, 0)), (h + 16, (1.30, 1.0, .04), tuple(a1 + A(0, -1.45, .05)), (80, 0, 0))]
        show(m, K, f'fx_light{i}', *ks)
    m.move('attack', ATT, K, ST, hit=HIT, step=1)

    DEF, GA, GB = 72, 17, 52                                             # both sails come forward and close before him
    WALL = lambda k=0: ps(body=(3, 0, 0), at=(0, .18 + .12 * k, -.16 - .03 * k), neck=(-6, 0, 0), bow=-6 - 2 * k, head=(18, 0, 0), jaw=6 + 8 * k, tail=6, up=-20 - 3 * k, sweep=-46 - 3 * k, fold=10)
    K = merge({0: STILL, 7: ps(body=(-3, 0, 0), at=(0, .06, 0), up=22, sweep=6), 15: WALL(), 28: WALL(), 33: WALL(1), 41: WALL(), GB: WALL(), 62: ps(at=(0, .02, -.05), up=8, sweep=-6), DEF: STILL}, eyelids((0, 1), (15, .7), (33, .4), (43, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 30)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 88                                                             # he sails in through the air under full canvas, comes down, and the light flares up over him
    UPS = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        UPS[l] = track({0: (0, 3.4, 2.4, 35), 18: (0, 1.7, 1.75, 35), 34: (0, .35, .60, 14), 41 + i + 2 * (l[0] == 'f'): (0, 0, 0, 0), SUM: (0, 0, 0, 0)})
    K = merge({0: ps(body=(8, 0, 0), at=(0, 3.4, 2.4), neck=(6, 0, 0), head=(-10, 0, 0), up=16, sweep=8), 10: ps(body=(3, 3, 0), at=(0, 2.5, 2.05), neck=(4, 0, 0), up=-8), 20: ps(body=(-4, -3, 0), at=(0, 1.55, 1.65), neck=(0, 0, 0), up=26, tail=8), 32: ps(body=(-13, 0, 0), at=(0, .45, .72), neck=(-4, 0, 0), bow=-5, head=(12, 0, 0), up=-6, tail=10),
               44: ps(body=(3, 0, 0), at=(0, 0, -.24), neck=(4, 0, 0), head=(6, 0, 0), up=18, tail=-6), 58: ps(body=(-4, 0, 0), at=(0, .04, .0), neck=(-7, 0, 0), bow=-4, head=(-14, 0, 0), jaw=34, up=34, sweep=6), 70: ps(body=(-4, 0, 0), at=(0, .04, .0), neck=(-7, 0, 0), bow=-4, head=(-14, 0, 0), jaw=28, up=30, sweep=6), SUM: STILL}, eyelids((0, 1), (44, .7), (58, 1.1), (SUM, 1)))
    whirl(m, K, 24, 54, 1.4)
    show(m, K, 'fx_ring', (42, .3), (50, 1.7), (57, 2.1), (60, .02))
    for i in range(3):
        t = 52 + 3 * i
        d = tuple(A(0, 4.7 + .2, 1.55)); r = (0, 0, (90, 74, 106)[i])
        show(m, K, f'fx_light{i}', (t, (.5, .4, .08), d, r), (t + 7, (.95, .8, 1.0), d, r), (t + 16, (1.0, .9, 1.05), d, r), (t + 25, (1.1, .9, .05), d, r))
    m.move('summon', SUM, K, UPS)


def card():
    p = ps(body=(-3, 0, 0), at=(0, 0, 0), neck=(-1, 0, 2), bow=-3, head=(6, 0, -6), jaw=28, tail=4, up=12, sweep=2)
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=58, pitch=26, zoom=1.28), ao_tint=NIGHT)
