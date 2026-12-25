"""Tickit, Pocket-Watch Raven: the judge among the clockmakers' birds. Layers of thin copper and black enamel feathers, a skeleton watch at work behind
glass in its breast, a monocle of several lenses, a crown of clock hands, a watch on a chain, rings on its talons. The wings hang about it like a cloak.
Every flight feather has a bone of its own and carries its coverts; `wing()` lays a whole wing out from five directions, so that it can mantle, spread
and shut like a shield. Attack: twelve clock hands leave the wings, stand still in the air for one tick, then strike; defend: the wings close, a dial turns.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _stitch


class Bird(Monster):
    """The plain kit, with exact weights and clean surfaces as the human figure has them."""
    soft = ()

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Bird('tickit', 'Tickit, Pocket-Watch Raven', deck='Clockwork', role='small', attribute='LIGHT', type='Machine Bird', level=3, atk=1300, defense=1700,
         accent='#ffe9a0', range='melee', reach=3.0,
         lore='It steals only hours. Those who meet it at midnight are found at dawn, unharmed, and a great deal older.')
C0, C1, C2, C3 = '#a4502b', '#d47c50', '#f2a077', '#ffd6bb'             # polished copper, dark to light
BR0, BR, BR1 = '#b87a2c', '#edbb58', '#ffe6a6'                          # brass
K0, K1, K2 = '#1b1922', '#34313f', '#6d6880'                            # black enamel and its sheen
IV0, IV, IV1 = '#c9c6c0', '#efece6', '#ffffff'                          # ivory enamel
RU, RU1 = '#b01838', '#ff6a80'                                          # rubies in the bearings
ST0, ST, ST1 = '#8f9aa8', '#d6dde6', '#ffffff'
W1, MID = '#7c4129', '#8a4a30'
EM, EM1 = '#ffd766', '#fff4c8'                                          # its light
CU = lambda t: ramp([(0, C0), (.5, C1), (1, C2)], np.clip(t, 0, 1))
SIDES = ((1, '.L'), (-1, '.R'))
unitr = lambda P: P / (np.linalg.norm(P, axis=-1, keepdims=True) + 1e-12)
X = A(1, 0, 0)


# ---------------------------------------------------------------- shapes of our own
def gearring(R, r_in, n, h, t, bev=.16, k=6):
    """A cog about z with softly rounded teeth: R root radius, h tooth height, t thickness."""
    k = n * k
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    s = np.clip(cos(a * n) * 1.7, -1, 1) * .5 + .5
    ro = R + h * smoothstep(s, 0, 1)
    b = t * bev * 2
    rows = [(r_in + 0 * a, -t / 2), (r_in + 0 * a, t / 2), (np.full(k, R * .93), t / 2), (ro - b, t / 2), (ro, t / 2 - b), (ro, -t / 2 + b), (ro - b, -t / 2), (np.full(k, R * .93), -t / 2)]
    v = np.concatenate([np.stack([r * cos(a), r * sin(a), np.full(k, z)], 1) for r, z in rows])
    M_ = len(rows)
    f = [(i * k + j, i * k + (j + 1) % k, ((i + 1) % M_) * k + (j + 1) % k, ((i + 1) % M_) * k + j) for i in range(M_) for j in range(k)]
    g = Geo(v, f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def turned(prof, seg=28, col=BR, mat='metal', res=1):
    return lathe(prof, seg, res, 180).paint(col).use(mat)


def knob(p, n, r, bone=None, w=None, col=BR, seg=12):
    """A domed button with a rolled foot; r in metres."""
    r = r
    g = lathe([(r, -.35 * r), (r * 1.05, .02 * r), (r * .80, .30 * r), (r * .48, .54 * r), (0, .64 * r)], seg, 1, 180)
    g = g.aim(p, n, UP if abs(unit(n)[2]) < .9 else FRONT).paint(col).use('metal')
    return m.add(g, bone) if bone else m.add(weigh(g, **w))


def ember(p, n, r, bone=None, w=None, set_=BR):
    """A round light in a rolled brass setting; r in metres."""
    r = r
    up = UP if abs(unit(n)[2]) < .9 else FRONT
    put = (lambda g: m.add(g, bone)) if bone else (lambda g: m.add(weigh(g, **w)))
    put(lathe([(1.30 * r, -.4 * r), (1.38 * r, .0), (1.25 * r, .24 * r), (1.02 * r, .16 * r), (.96 * r, -.1 * r)], 22, 1, 180).aim(p, n, up).paint(set_).use('metal'))
    g = lathe([(1.0 * r, .0), (.88 * r, .26 * r), (.55 * r, .46 * r), (0, .54 * r)], 20, 1, 180)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.45, EM1), (1, '#e0962a')], np.hypot(g.v[:, 0], g.v[:, 1]) / r)
    put(g.aim(p, n, up).use('glow:' + EM))


def quill(o, d, n, L, W, a=.4, b=1.0, tip=None, rim=BR, bend=0.0, cup=-.14, rows=8, sides=10, thick=.007, pointed=.35, base=.50, wide=.58, shaft=BR1, under=C0, mat='metal', tipat=.60):
    """One feather of thin metal from o along d, its outer side towards n: copper from tone a to b, an enamel tip, a brass edge, a raised shaft."""
    g = petal(o, d, n, L, W, bend, bud(rows, pointed, base, wide), thick, cup, sides, 0, W * .035)
    g.col[:, :3] = CU(a + (b - a) * g.t)
    if tip is not None:
        s = smoothstep(g.t - .10 * np.abs(g.u), tipat, tipat + .09)
        g.tint(tip, s); g.tint(K2, s * .55 * smoothstep(np.abs(g.u + .35), .30, .05) * g.top)
    e = np.maximum(np.abs(g.u), smoothstep(g.t, .88, 1.0))
    if rim:
        g.tint(rim, smoothstep(e, .84, .94))
    if shaft:
        g.tint(shaft, smoothstep(np.abs(g.u), .22, .08) * smoothstep(g.t, .95, .75) * g.top * .9)
    g.tint(under, (~g.top) * .80)
    return g.use(mat).surface('feather', .42, .55)


# ---------------------------------------------------------------- skeleton: built with the wings laid out flat
BO = A(0, .07, .62)
NK, HC = A(0, -.115, 1.10), A(0, -.165, 1.335)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', BO, BO + A(0, -.03, .14), 'root')
m.bone('chest', (0, -.02, .82), (0, -.07, .98), 'body')
m.bone('neck', NK, NK + A(0, -.02, .12), 'chest')
m.bone('head', HC - A(0, -.02, .10), HC + A(0, 0, .06), 'neck')
m.bone('jaw', HC + A(0, -.085, -.050), HC + A(0, -.28, -.085), 'head')
HIP, HOCK, FT = A(.105, .055, .56), A(.125, .165, .270), A(.150, -.015, .035)
m.bone('thigh.L', HIP, HOCK, 'body'); m.bone('shin.L', HOCK, FT, 'thigh.L'); m.bone('foot.L', FT, FT + A(.02, -.12, 0), 'shin.L')

# ---- the body: a smooth core, and a skin() on which every feather lies
SPN = np.array([(0, .375, .455), (0, .290, .525), (0, .170, .615), (0, .070, .715), (0, -.005, .830), (0, -.055, .945), (0, -.095, 1.050), (0, -.125, 1.150), (0, -.150, 1.240), (0, -.160, 1.300)], float)
SPR = np.array([(.040, .030), (.105, .085), (.165, .150), (.198, .195), (.212, .215), (.198, .200), (.158, .155), (.118, .118), (.100, .108), (.098, .105)], float)      # half width, half depth
sp, sr = spline(SPN, 8), spline(SPR, 8)
sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]); sl /= sl[-1]
stn = unitr(np.gradient(sp, axis=0))


def skin(t, a, off=0.0):
    """Point, outward normal and the way the feathers lie: t 0 tail .. 1 head, a 0 front .. pi back, + to its left."""
    c = np.array([np.interp(t, sl, sp[:, i]) for i in range(3)]); r = np.array([np.interp(t, sl, sr[:, i]) for i in range(2)])
    T = unit(np.array([np.interp(t, sl, stn[:, i]) for i in range(3)]))
    f = unit(FRONT - T * (FRONT @ T))
    p = lambda t_, a_: (lambda c_, r_: c_ + X * sin(a_) * r_[0] + f * cos(a_) * r_[1])(np.array([np.interp(t_, sl, sp[:, i]) for i in range(3)]), np.array([np.interp(t_, sl, sr[:, i]) for i in range(2)]))
    e = 1e-2
    n = np.cross(p(t, a + e) - p(t, a - e), p(min(t + e, 1), a) - p(max(t - e, 0), a)); n = unit(n)
    if n @ (p(t, a) - c) < 0:
        n = -n
    dn = unit(p(max(t - e, 0), a) - p(min(t + e, 1), a))
    return p(t, a) + n * off, n, dn


def spine(t):
    """Weights along the body."""
    t = np.asarray(t, float)
    a, b, c = smoothstep(t, .34, .52), smoothstep(t, .66, .80), smoothstep(t, .88, .98)
    return dict(body=1 - a, chest=a * (1 - b), neck=b * (1 - c), head=c)


g = tube(SPN, SPR, 18, 3, sharp=180)
tt = np.array([sl[np.argmin(((sp - p) ** 2).sum(1))] for p in g.v])
g.paint(MID)
m.add(weigh(g.use('bone'), **spine(tt)))
WIN, WN = A(0, -.268, .835), unit(A(0, -1, .16))                         # the window in the breast
WR = .140
rows_ = [(t, nf, ln, w) for t, nf, ln, w in ((.10, 9, .150, .100), (.165, 12, .155, .105), (.23, 14, .155, .105), (.295, 16, .155, .100), (.36, 17, .150, .098), (.425, 18, .145, .092), (.49, 18, .140, .088),
                                             (.55, 18, .130, .084), (.61, 18, .122, .080), (.665, 17, .115, .074), (.715, 16, .108, .066))]
for j, (t, nf, ln, w) in enumerate(rows_):                               # eleven rows of breast and back feathers
    for i in range(nf):
        a = 2 * pi * (i + .5 * (j % 2)) / nf
        p, n, dn = skin(t, a, .006)
        if np.linalg.norm((p - WIN) - WN * ((p - WIN) @ WN)) < WR * .82 and p[1] < 0:
            continue
        e_ = p + unit(dn + n * .11) * ln * .85
        if np.linalg.norm((e_ - WIN) - WN * ((e_ - WIN) @ WN)) < WR * .86 and p[1] < 0 and p[2] > WIN[2]:       # none hangs into the glass
            continue
        back = .5 - .5 * cos(a)
        dark = (j % 3 == 1)
        g = quill(p - dn * .015, unit(dn + n * .11), n, ln * (1 + .15 * back), w, .34 + .30 * (j / 11), 1.0, K1 if dark or back > .62 else None, BR if j % 2 else C3, 7, -.18, 6, 6, .006, .20, .55, .60, None if j % 2 else BR1, C0, 'metal', .50)
        m.add(weigh(g, **{k: np.full(len(g.v), float(v)) for k, v in spine(t).items()}))
# the ruff: long narrow hackles in four rows, as a raven has at the throat
for j, (t, nf, ln, w) in enumerate(((.765, 18, .150, .052), (.81, 17, .142, .050), (.855, 17, .130, .047), (.90, 16, .118, .044), (.945, 15, .100, .042), (.985, 13, .080, .038))):
    for i in range(nf):
        a = 2 * pi * (i + .5 * (j % 2)) / nf
        p, n, dn = skin(t, a, .004)
        ln_ = ln * (1 - .30 * max(cos(a), 0) ** 2 * (j < 3))                # shorter in front: they frame the glass, they do not cover it
        e_ = p + unit(dn + n * .4) * ln_
        if j < 3 and np.linalg.norm((e_ - WIN) - WN * ((e_ - WIN) @ WN)) < WR * 1.02 and p[1] < 0:
            continue
        g = quill(p, unit(dn + n * (.42 - .04 * j)), n, ln_, w, .3, 1.0, K0 if j % 2 == 0 else None, BR1, -14, -.20, 7, 6, .006, .85, .45, .45, None, K1)
        m.add(weigh(g, **{k: np.full(len(g.v), float(v)) for k, v in spine(t).items()}))

# ---------------------------------------------------------------- the movement behind glass
WU = unit(UP - WN * (UP @ WN)); WX = np.cross(WU, WN)
AT = lambda x, y, h: WIN + (WX * x + WU * y) * WR + WN * h
AIM = lambda g_, x=0, y=0, h=0.0: g_.aim(AT(x, y, h), WN, WU)
g = turned([(1.16, -.50), (1.20, -.05), (1.22, .10), (1.17, .20), (1.08, .245), (1.00, .30), (.93, .335), (.86, .325), (.83, .27), (.82, .10), (.82, -.28)], 48, BR)
r_ = np.hypot(g.v[:, 0], g.v[:, 1])
g.col[:, :3] = ramp([(0, BR0), (.83, BR0), (.88, BR1), (1.06, BR), (1.10, C1), (1.22, C2)], r_)
m.add(AIM(g.scale(WR, WR, WR)), 'chest')
for i in range(12):                                                      # hour studs on the bezel, longer at the quarters
    a = i * pi / 6
    d = WX * sin(a) + WU * cos(a)
    q3 = i % 3 == 0
    m.add(ball((.0062 if q3 else .0042, .0125 if q3 else .0085, .0034), 8, 6).aim(AT(0, 0, .312 * WR) + d * WR * 1.0, WN, d).paint(K0).use('bone'), 'chest')
g = lathe([(.84, -.26), (.60, -.24), (.30, -.23), (0, -.23)], 28, 1, 180)
r_ = np.hypot(g.v[:, 0], g.v[:, 1]); g.col[:, :3] = ramp([(0, '#4a4560'), (.5, '#2b2838'), (.84, K0)], r_)
m.add(AIM(g.scale(WR, WR, WR)).use('bone'), 'chest')
GEAR = []


def cog(name, x, y, h, R, n, ratio, col, sp_=5, bow=.25, rim=.18):
    """An open cog of the movement on a bone of its own, a ruby in its bearing. ratio: turns against the first wheel."""
    c = AT(x, y, h)
    b = m.bone(name, c, c + WN * .03, 'chest'); GEAR.append((b, ratio))
    out = [gearring(R, R * (1 - rim), n, R * .11, .007, k=4).paint(col)]
    for i in range(sp_):
        a = 2 * pi * i / sp_
        q = np.linspace(0, 1, 4); rr = R * (.10 + (.90 - rim * .5) * q); bb = a + bow * sin(pi * q)
        out.append(sweep(np.stack([rr * cos(bb), rr * sin(bb), 0 * q], 1), UP, R * .055, .0026, 0, 6).paint(col))
    out.append(turned([(0, -.006), (R * .20, -.006), (R * .22, 0), (R * .18, .006), (R * .10, .007)], 12, BR1))
    m.add(many([g.use('metal') for g in out]).aim(c, WN, WU), b)
    m.add(ball((.0075, .0075, .005), 10, 7).aim(c + WN * .008, WN, WU).paint(RU).use('gem'), b)
    return b


cog('g_barrel', -.30, .32, -.018, .056, 22, 1.0, BR, 6)
cog('g_centre', .33, .30, -.010, .038, 16, -2.0, C2, 5)
cog('g_third', .43, -.22, -.018, .031, 14, 2.0, BR, 4)
cog('g_escape', -.08, -.60, -.012, .026, 12, -2.5, ST, 4, .5, .14)
BAL = m.bone('balance', AT(-.30, -.24, .004), AT(-.30, -.24, .03), 'chest')      # the balance, which swings to and fro, and its hairspring
g = [gearring(.044, .037, 1, .0, .006, k=30).paint(BR1)]
for i in range(3):
    a = 2 * pi * i / 3
    g.append(rod(np.array([(0, 0, 0), (.040 * cos(a), .040 * sin(a), 0)]), .0026, 8, 1).paint(BR1))
for i in range(12):
    a = 2 * pi * i / 12
    g.append(ball(.0038, 6, 4).move(.0445 * cos(a), .0445 * sin(a), 0).paint(C2))
m.add(many([q.use('metal') for q in g]).aim(AT(-.30, -.24, .004), WN, WU), BAL)
m.add(ball((.009, .009, .006), 12, 8).aim(AT(-.30, -.24, .012), WN, WU).paint(RU1).use('gem'), BAL)
t = np.linspace(0, 1, 44)
rr = .006 + .022 * t; aa = t * 2 * pi * 3.5
P = AT(-.30, -.24, .010) + np.outer(rr * cos(aa), WX) + np.outer(rr * sin(aa), WU)
m.add(cord(P, WN, .0014, 1, False, None, ST, 4), BAL)
for P in ([(-.80, .10), (-.45, -.02), (-.30, -.24), (-.02, -.18), (.12, -.62), (.10, -.80)], [(-.30, .32), (-.02, .16), (.33, .30), (.62, .06), (.43, -.22), (.72, -.36)]):      # two engraved bridges carry the wheels
    q = spline(np.array(P), 5)
    P3 = np.array([AT(x, y, -.0265) for x, y in q])
    g = sweep(P3, WN, .0105, .0030, 0, 10); g.col[:, :3] = ramp([(0, BR), (.7, BR), (1, BR1)], np.abs(g.u)); m.add(g.use('metal'), 'chest')
for x, y in ((-.62, .02), (.10, -.02), (.62, .56), (-.52, .66), (.62, -.52), (-.62, -.52)):
    g = ball((.0062, .0062, .0045), 10, 6).aim(AT(x, y, -.024), WN, WU).paint(RU); m.add(g.use('gem'), 'chest')
    m.add(cord(AT(x, y, -.0235) + np.outer(cos(np.linspace(0, 2 * pi, 14, endpoint=False)), WX) * .0078 + np.outer(sin(np.linspace(0, 2 * pi, 14, endpoint=False)), WU) * .0078, WN, .0020, 1, True, None, BR1, 5), 'chest')
m.bone('fx_glass', AT(0, 0, .03), AT(0, 0, .06), 'chest')                # its glass, always there
R_g, T_g = np.meshgrid(np.linspace(0, 1, 8), np.linspace(0, 2 * pi, 41), indexing='ij')
X_, Y_ = R_g * .85 * cos(T_g), R_g * .85 * sin(T_g)
g = Geo(np.stack([X_, Y_, .23 + .14 * (1 - R_g ** 2)], -1).reshape(-1, 3), [(i * 41 + j, i * 41 + j + 1, (i + 1) * 41 + j + 1, (i + 1) * 41 + j) for i in range(7) for j in range(40)], sharp=180)
d_ = (X_ * -.70 + Y_ * .70).ravel()
g.paint('#fffbe8', .03); g.col[:, 3] += (.40 * smoothstep(np.abs(d_ - .46), .15, .05) + .20 * smoothstep(np.abs(d_ - .18), .06, .02)) * smoothstep(R_g.ravel(), .98, .85)
m.add(AIM(g.scale(WR, WR, WR)).use('fx'), 'fx_glass')

# ---------------------------------------------------------------- the head
g = ball((.096, .125, .104), 20, 14).move(*HC); g.col[:, :3] = CU(.25 + 3.0 * (g.v[:, 2] - HC[2] + .06)); m.add(g.use('metal'), 'head')
for j, (el, nf, ln, w) in enumerate(((-.35, 13, .085, .046), (-.02, 13, .090, .048), (.30, 12, .092, .048), (.62, 10, .092, .046), (.92, 8, .088, .042), (1.22, 5, .080, .040))):       # small feathers, laid back
    for i in range(nf):
        az = pi + (i - (nf - 1) / 2) * (4.0 / nf)
        d = A(sin(az) * cos(el), -cos(az) * cos(el), sin(el))
        p = HC + d * A(.098, .127, .106)
        n = unit(d / A(.098, .127, .106))
        dn = unit(A(0, 1, -.42) - n * (A(0, 1, -.42) @ n))
        g = quill(p - dn * .035, unit(dn + n * .12), n, ln, w, .35, 1.0, K1 if j % 2 else None, BR if j % 2 else C3, 6, -.2, 6, 6, .005, .3, .55, .55, None)
        m.add(g, 'head')
for i in range(9):                                                       # and the throat, under the beak
    az = (i - 4) * .36
    d = A(sin(az) * cos(-.72), -cos(az) * cos(-.72), sin(-.72)); n = unit(d / A(.098, .127, .106))
    dn = unit(A(0, .25, -1) - n * (A(0, .25, -1) @ n))
    m.add(quill(HC + d * A(.090, .105, .098) - dn * .02, unit(dn + n * .22), n, .098, .044, .35, 1.0, K0 if i % 2 else None, BR1, 8, -.2, 6, 6, .005, .8, .5, .5, None), 'head')
# the beak: long and heavy, black enamel over copper, a brass tip, the lower half on the jaw
BP = np.array([HC + A(0, y, z) for y, z in ((-.060, .010), (-.120, .016), (-.200, .008), (-.275, -.018), (-.335, -.060), (-.362, -.102))])
g = tube(BP, [(.062, .066), (.055, .060), (.041, .050), (.027, .036), (.012, .018), (.002, .003)], 22, 6, sharp=180)
yy = -(g.v[:, 1] - HC[1])
g.col[:, :3] = ramp([(0, K1), (.6, K0), (1, K0)], smoothstep(yy, .06, .30)); g.tint(K2, smoothstep(np.abs(g.v[:, 0]), .016, .004) * (g.v[:, 2] > HC[2] - .05) * .8 * (yy < .30)); g.tint(BR, smoothstep(yy, .296, .312))
m.add(g.use('bone'), 'head')
JP = np.array([HC + A(0, y, z) for y, z in ((-.060, -.034), (-.130, -.040), (-.210, -.046), (-.275, -.064), (-.312, -.086))])
g = tube(JP, [(.050, .030), (.044, .026), (.032, .021), (.018, .014), (.003, .003)], 18, 5, sharp=180); g.col[:, :3] = ramp([(0, K1), (1, K0)], np.clip(-(g.v[:, 1] - HC[1]) * 4, 0, 1)); m.add(g.use('bone'), 'jaw')
t = np.linspace(0, 2 * pi, 26, endpoint=False)
P = HC + np.stack([.0585 * sin(t), np.full(26, -.108) + .012 * cos(t), .016 + .0635 * cos(t)], 1)
m.add(cord(P, np.stack([sin(t), 0 * t, cos(t)], 1), .0062, 1, True, None, BR, 7), 'head')      # a brass collar where the beak leaves the head
for q_ in (1, -1):
    P = np.array([HC + A(q_ * x, y, z) for x, y, z in ((.046, -.110, .040), (.040, -.165, .038), (.030, -.215, .024))])
    m.add(cord(P, A(q_, 0, 1), .0042, .7, False, None, C2, 6), 'head')
    for k in range(4):                                                   # bristles over the nostril
        o = HC + A(q_ * (.030 + .008 * k), -.085, .052 - .013 * k)
        m.add(quill(o, unit(A(q_ * .10, -1, -.06 - .05 * k)), unit(A(q_ * .6, 0, 1)), .085 - .008 * k, .020, .6, 1.0, None, None, 8, -.2, 6, 6, .005, .9, .6, .4, None), 'head')
    # the brow: a stern ridge that falls towards the beak
    P = np.array([HC + A(q_ * x, y, z) for x, y, z in ((.040, -.128, .030), (.070, -.108, .052), (.090, -.062, .064), (.097, .000, .076), (.088, .070, .092))])
    g = sweep(spline(P, 4), unit(A(q_ * .5, -.2, 1)), np.interp(np.linspace(0, 1, 17), [0, .3, .8, 1], [.008, .017, .014, .003]), .010, .1, 12)
    g.col[:, :3] = ramp([(0, K1), (.62, K1), (.80, BR), (1, BR1)], np.abs(g.u)); m.add(g.use('metal'), 'head')
# its right eye: a narrow light under the brow
o, n = HC + A(-.0855, -.066, .022), unit(A(-.86, -.48, .10))
m.add(turned([(0, -.012), (.034, -.012), (.038, -.002), (.034, .006), (.026, .006), (.024, -.001), (0, -.001)], 26, BR).aim(o, n, UP), 'head')
m.add(lathe([(.025, .0), (0, .001)], 20, 1, 180).paint(K0).use('bone').aim(o, n, UP), 'head')
m.bone('eye.R', o, o + UP * .04, 'head')
t = np.linspace(0, 2 * pi, 22, endpoint=False)
ol = np.stack([cos(t) * .023, np.where(sin(t) > 0, .45, 1.0) * sin(t) * .0145 - .003], 1)
g = flat(ol, .004, .003, 3); ex = unit(np.cross(UP, n)); g.v = o + np.outer(g.v[:, 0], ex) + np.outer(g.v[:, 2], unit(np.cross(n, ex))) - np.outer(g.v[:, 1], n) * 1.0 + n * .001
r_ = np.linalg.norm(g.v - o, axis=1) / .023; g.col[:, :3] = ramp([(0, '#ffffff'), (.30, EM1), (.62, EM), (1, '#d98a24')], r_); m.add(g.use('glow:' + EM), 'eye.R')
# its left eye: the monocle, three lenses deep, two more on hinged arms
o, n = HC + A(.0860, -.066, .020), unit(A(.84, -.53, .06))
mu = unit(UP - n * (UP @ n)); mx = np.cross(mu, n)
m.add(turned([(.030, -.020), (.047, -.018), (.050, -.006), (.050, .012), (.044, .018), (.044, .032), (.048, .036), (.048, .048), (.041, .053), (.037, .047), (.036, .020)], 34, BR).aim(o, n, UP), 'head')
m.add(gearring(.050, .042, 18, .006, .008, k=4).paint(C2).use('metal').aim(o + n * .024, n, UP), 'head')
g = lathe([(.037, .022), (.026, .031), (.013, .036), (0, .037)], 28, 1, 180); r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / .037
g.col[:, :3] = ramp([(0, '#ffffff'), (.25, EM1), (.6, EM), (1, '#b8741c')], r_); m.bone('eye.L', o, o + UP * .04, 'head'); m.add(g.aim(o, n, UP).use('glow:' + EM), 'head')
for k, (ang, R, col, h, aw) in enumerate(((58, .030, '#4fb8a8', .056, .078), (112, .024, '#6f7fe0', .048, .080))):      # green and blue lens, swung up out of the way
    b = m.bone(f'lens{k}', o + n * h + (mx * cos(math.radians(ang)) + mu * sin(math.radians(ang))) * .049, o + n * h + mu * .1, 'head')
    d = mx * cos(math.radians(ang)) + mu * sin(math.radians(ang))
    c = o + n * h + d * aw
    m.add(turned([(R * .82, -.004), (R, -.005), (R * 1.14, 0), (R, .005), (R * .82, .004)], 26, BR).aim(c, n, UP), b)
    g = lathe([(R * .86, 0), (R * .5, .005), (0, .007)], 22, 1, 180); r_ = np.hypot(g.v[:, 0], g.v[:, 1]) / R
    g.col[:, :3] = ramp([(0, '#ffffff'), (.4, col), (1, tuple(np.array(rgb(col)) * .45))], r_); m.add(g.use('gem').aim(c, n, UP), b)
    m.add(ball(.0075, 10, 7).move(*(o + n * h + d * .049)).paint(C2).use('metal'), b)

# the crown: a cog with seven clock hands that fan out from it
CRC = HC + A(0, .035, .105)
CN = unit(A(0, .30, 1))
m.add(gearring(.062, .046, 16, .009, .016, k=5).paint(BR).use('metal').aim(CRC, CN, FRONT), 'head')
m.add(turned([(0, -.006), (.045, -.004), (.050, .006), (.040, .018), (.022, .026), (0, .028)], 26, C2).aim(CRC, CN, FRONT), 'head')
ember(CRC + CN * .026, CN, .016, 'head')


def hand(o, d, n, L, W, col=(K1, BR), moon=.66, mat='metal'):
    """A clock hand from o along d, its flat side to n: a slender blade, an open moon, a point."""
    d = unit(d); n = unit(n - d * (n @ d)); s_ = np.cross(d, n)
    R = W * 1.75; zr = L * moon
    q = np.linspace(0, 1, 6)
    def bl(z, w):
        g = sweep(np.array([o + d * x for x in z]), n, w, np.maximum(np.asarray(w) * .30, .0016), 0, 8, 0, True, .85)
        g.col[:, :3] = ramp([(0, col[0]), (.70, col[0]), (.86, col[1]), (1, col[1])], np.abs(g.u)); return g.use(mat)
    g = bl(q * (zr - R * .9), W * np.interp(q, [0, .15, .6, 1], [.55, 1, .8, .45])) + bl(zr + R * .9 + q * (L - zr - R * .9), W * np.interp(q, [0, .3, .8, 1], [.45, .95, .42, .05]))
    t = np.linspace(0, 2 * pi, 18, endpoint=False)
    P = o + d * zr + np.outer(R * cos(t), d) + np.outer(R * sin(t), s_)
    c = cord(P, np.outer(cos(t), d) + np.outer(sin(t), s_), W * .42, 1, True, None, col[1], 6, mat)
    g = g + c
    g.surf = None
    return g


CROWN = []
for k in range(7):
    a = (k - 3) * .40
    L_ = (.285, .235, .185, .135)[abs(k - 3)]
    d = unit(X * sin(a) + UP * cos(a) + A(0, .34 + .05 * abs(k - 3), 0))
    b = m.bone(f'crown{k}', CRC + CN * .01, CRC + d * .15, 'head'); CROWN.append((b, a))
    m.add(hand(CRC + CN * .012 + d * .030, d, unit(FRONT + UP * .3), L_, .0125 if k % 2 else .0150, (K1, BR1) if k % 2 == 0 else (C1, BR1)), b)

# ---------------------------------------------------------------- legs: feathered thighs, ringed shanks, talons with rings
g = tube([HIP + A(-.005, .0, .06), HIP * .5 + HOCK * .5 + A(.004, -.012, 0), HOCK + A(0, 0, .012)], [(.085, .098), (.066, .072), (.024, .026)], 18, 5, sharp=180).paint(MID)
m.add(g.use('bone'), 'thigh.L', mirror=True)
hd = unit(HOCK - HIP)
for j, (q, nf, ln, w) in enumerate(((.02, 8, .125, .088), (.22, 8, .118, .080), (.42, 8, .105, .070), (.62, 7, .088, .056))):
    c = HIP + (HOCK - HIP) * q
    rx, ry = np.interp(q, [0, .5, 1], [.086, .068, .026]), np.interp(q, [0, .5, 1], [.098, .074, .028])
    f_ = unit(FRONT - hd * (FRONT @ hd)); sdv = np.cross(hd, f_)
    for i in range(nf):
        a = 2 * pi * (i + .5 * (j % 2)) / nf
        n = unit(f_ * cos(a) / ry + sdv * sin(a) / rx)
        p = c + f_ * cos(a) * ry + sdv * sin(a) * rx
        m.add(quill(p - hd * .02, unit(hd + n * .10), n, ln, w, .30 + .12 * j, 1.0, K1 if j % 2 else None, BR if j % 2 else C3, 7, -.18, 6, 6, .006, .25, .55, .60, None), 'thigh.L', mirror=True)
g = tube([HOCK, HOCK * .5 + FT * .5 + A(0, .004, 0), FT + A(0, 0, .020)], [.021, .016, .021], 16, 5, sharp=180).paint(K1); m.add(g.use('bone'), 'shin.L', mirror=True)
m.add(ball((.030, .034, .032), 18, 12).move(*HOCK).paint(BR).use('metal'), 'shin.L', mirror=True)
m.add(gearring(.022, .010, 10, .006, .010, k=5).paint(C2).use('metal').aim(HOCK + X * .031, X, UP), 'shin.L', mirror=True)
for k in range(7):                                                       # rings up the shank
    c = HOCK + (FT + A(0, 0, .02) - HOCK) * (.17 + .115 * k)
    m.add(turned([(.015, -.010), (.0235, -.009), (.0255, 0), (.0235, .009), (.015, .010)], 11, (C1, BR)[k % 2]).aim(c, unit(HOCK - FT), FRONT), 'shin.L', mirror=True)
m.add(ball((.036, .040, .026), 18, 12).move(*(FT + A(0, 0, .004))).paint(C1).use('metal'), 'foot.L', mirror=True)
for k, (ang, L_) in enumerate(((-26, .150), (4, .175), (34, .150), (178, .105))):
    d = A(sin(math.radians(ang)), -cos(math.radians(ang)), 0)
    P = np.array([FT + d * .02 + UP * .004, FT + d * L_ * .40 + UP * .012, FT + d * L_ * .80 - UP * .010, FT + d * L_ - UP * .016])
    g = tube(P, [.0195, .0175, .0155, .014], 10, 3, sharp=180); g.col[:, :3] = CU(.30 + .3 * sin(((g.v - FT) @ d) * 160)); m.add(g.use('metal'), 'foot.L', mirror=True)
    Q = np.array([P[-1] - d * .006, P[-1] + d * .030 + UP * .008, P[-1] + d * .056 - UP * .004, P[-1] + d * .066 - UP * .020])
    m.add(tube(Q, [.0135, .0115, .0065, .0012], 8, 3, sharp=180).paint(K0).use('bone'), 'foot.L', mirror=True)
    c = P[0] + (P[2] - P[0]) * .72 + UP * .003
    m.add(turned([(.015, -.0065), (.0225, -.006), (.0240, 0), (.0225, .006), (.015, .0065)], 11, BR1).aim(c, unit(P[2] - P[1]), UP), 'foot.L', mirror=True)      # a ring on every toe
    if k == 1:
        g = lathe([(.0125, 0), (.010, .006), (.005, .009), (0, .010)], 14, 1, 180); g.col[:, :3] = ramp([(0, RU1), (1, RU)], np.hypot(g.v[:, 0], g.v[:, 1]) / .0125); m.add(g.use('gem').aim(c + UP * .021, UP, FRONT), 'foot.L', mirror=True)
m.mirror_bones()

# ---------------------------------------------------------------- the wings
SH = A(.150, .010, 1.000)                                                # the shoulder
L1_, L2_, L3_ = .215, .270, .150                                         # upper arm, forearm, hand
FLAT = dict(h=(1, .30, 0), f=(1, -.28, 0), p=(1, .12, 0), n=(0, 0, 1), t0=(.05, 1, 0), t1=(.30, 1, 0), t2=(1, .20, 0))
FE = []                                                                  # (bone root, segment, place on it, place in the fan 0..1, length, width)
for i in range(3):
    FE.append(('w1', .45 + .25 * i, .045 * i, .30 + .02 * i, .105))
for i in range(8):
    FE.append(('w2', .04 + .125 * i, .14 + .045 * i, .37 + .012 * i, .102))
for i in range(9):
    FE.append(('w3', .02 + .12 * i, .52 + .06 * i, (.47, .505, .54, .57, .59, .60, .59, .555, .49)[i], .092))
slerp = lambda a, b, q: unit(np.asarray(a, float) * (1 - q) + np.asarray(b, float) * q)


def fan_dir(c, q):
    """The way feather q (0 innermost .. 1 outermost) points: from t0 over t1 (at the wrist) to t2."""
    return slerp(unit(c['t0']), unit(c['t1']), q / .5) if q <= .5 else slerp(unit(c['t1']), unit(c['t2']), (q - .5) / .5)


e0 = SH; e1 = e0 + unit(FLAT['h']) * L1_; e2 = e1 + unit(FLAT['f']) * L2_; e3 = e2 + unit(FLAT['p']) * L3_
m.bone('w1.L', e0, e1, 'chest'); m.bone('w2.L', e1, e2, 'w1.L'); m.bone('w3.L', e2, e3, 'w2.L')
SEG = dict(w1=(e0, e1), w2=(e1, e2), w3=(e2, e3))
QB = []
for i, (sg, at, q, ln, w) in enumerate(FE):
    a, b_ = SEG[sg]
    o = a + (b_ - a) * at
    d = fan_dir(FLAT, q)
    n = UP
    b = m.bone(f'q{i}.L', o, o + d * ln * .5, sg + '.L'); QB.append((b[:-2], q, d))
    prim = sg == 'w3'
    lift = .0035 * (i % 2)
    parts = [(0, ln, w, .20, .95, K0 if prim else K1, BR, .52 if prim else .66, 7, .30),                        # the flight feather
             (.013, ln * .52, w * .98, .10, .80, None, C3, .6, 6, .20),                                         # greater covert, copper
             (.024, ln * .345, w * .96, .30, .90, K1, BR1, .42, 6, .15),                                        # median covert, black enamel
             (.034, ln * .205, w * .92, .40, 1.0, None, BR, .6, 5, .10),                                        # lesser covert
             (-.012, ln * .50, w * .96, .35, 1.0, K1, BR, .62, 6, .20)]                                         # one below
    for k, (h, l2, w2, c0, c1, tp, rm, ta, rw, pt) in enumerate(parts):
        nn = n if k < 4 else -n
        g = quill(o + n * (h + lift) - d * .012, unit(d + n * (.05 if 0 < k < 4 else 0)), nn, l2, w2, c0, c1, tp, rm, 5 if k == 0 else 4, -.12, rw, 6, .0062, pt, .55, .62, BR1 if k in (0, 2) else None, C1, 'metal', ta)
        m.add(g, b, mirror=True)
# the arm along the leading edge: round copper shells, a cog at each joint
for (a, b_), r0, r1, b in ((SEG['w1'], .040, .030, 'w1.L'), (SEG['w2'], .031, .024, 'w2.L'), (SEG['w3'], .025, .012, 'w3.L')):
    d = b_ - a
    g = tube(np.array([a, a + d * .3, a + d * .7, b_]) + UP * .012, [(r0 * .95, r0), (r0 * 1.05, r0 * 1.1), (r1 * 1.05, r1 * 1.1), (r1 * .9, r1 * .9)], 14, 3, sharp=180)
    g.col[:, :3] = CU(.45 + 9 * (g.v[:, 2] - a[2] - .012)); m.add(g.use('metal'), b, mirror=True)
    for q in (.30, .70):
        r_ = np.interp(q, [0, .3, .7, 1], [r0, r0 * 1.1, r1 * 1.1, r1 * .9])
        m.add(turned([(r_ * .8, -.007), (r_ * 1.12, -.006), (r_ * 1.18, 0), (r_ * 1.12, .006), (r_ * .8, .007)], 12, BR).aim(a + d * q + UP * .012, unit(d), UP), b, mirror=True)
for c, R, b in ((SH, .060, 'w1.L'), (e1, .042, 'w2.L'), (e2, .054, 'w3.L')):       # a joint on either side, the outer one with its cog and ruby
    m.add(turned([(0, -.046), (R * .80, -.046), (R * .98, -.030), (R, 0), (R * .98, .030), (R * .80, .046), (0, .048)], 18, C1).aim(c + UP * .012, UP, FRONT), b, mirror=True)
    for s1 in (1, -1):
        o = c + UP * (.012 + s1 * .050)
        m.add(gearring(R * .78, R * .36, 9, R * .13, .011, k=3).paint(BR).use('metal').aim(o, UP * s1, FRONT), b, mirror=True)
        g = lathe([(R * .34, 0), (R * .24, R * .14), (0, R * .22)], 12, 1, 180).paint(RU); m.add(g.use('gem').aim(o, UP * s1, FRONT), b, mirror=True)
m.mirror_bones()

# ---------------------------------------------------------------- the tail: nine long feathers in a wedge, two rows of coverts
TB = A(0, .345, .485)
TD = unit(A(0, .62, -.78)); TNN = unit(np.cross(X, TD)); TNN = TNN if TNN[1] > 0 else -TNN
m.bone('tail', TB, TB + TD * .2, 'body')
TL = []
for k in range(9):
    a = (k - 4) * .115
    d = unit(TD * cos(a) + X * sin(a))
    o = TB + X * (k - 4) * .013
    b = m.bone(f't{k}', o, o + d * .25, 'tail'); TL.append((b, k - 4))
    ln = .50 - .030 * abs(k - 4)
    for h, l2, w2, tp, rm, c0, ta in ((.0045 * (4 - abs(k - 4)), ln, .098, K0, BR, .2, .50), (.030 + .003 * (k % 2), ln * .46, .094, None, C3, .2, .6), (.046 + .003 * (k % 2), ln * .27, .088, K1, BR1, .3, .45)):
        m.add(quill(o + TNN * h, unit(d + TNN * (.03 if h > .02 else 0)), TNN, l2, w2, c0, .95, tp, rm, 4, -.10, 9 if h < .02 else 6, 8, .0065, .25, .60, .66, BR1, C1, 'metal', ta), b)

# ---------------------------------------------------------------- a chain round the neck, a watch at its end
def link(p, d, n, r=.0125, w=.0036):
    t = np.linspace(0, 2 * pi, 10, endpoint=False)
    d = unit(d); n = unit(n - d * (n @ d)); s_ = np.cross(d, n)
    P = p + np.outer(cos(t) * r * 1.35, d) + np.outer(sin(t) * r * .85, s_)
    return cord(P, np.outer(cos(t), d) + np.outer(sin(t), s_), w, 1, True, None, BR, 5)


ch = []
for q_ in (1, -1):
    for k in range(12):
        q = k / 11
        a = q_ * (2.7 - 2.38 * q)
        p, n, _ = skin(.80 - .175 * q ** 1.6, a, .058 - .006 * q)
        ch.append((p, n, q_))
P = np.array([c[0] for c in ch[:12]] + [c[0] for c in ch[12:]][::-1])
t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
N_ = np.array([c[1] for c in ch[:12]] + [c[1] for c in ch[12:]][::-1])
nl = int(t[-1] / .0275)
for i in range(nl):
    u = t[-1] * (i + .5) / nl
    p = np.array([np.interp(u, t, P[:, c]) for c in range(3)]); n = unit(np.array([np.interp(u, t, N_[:, c]) for c in range(3)]))
    if np.linalg.norm((p - WIN) - WN * ((p - WIN) @ WN)) < WR * 1.10:       # it ends in a ring on either side of the glass
        continue
    p2 = np.array([np.interp(min(u + .01, t[-1]), t, P[:, c]) for c in range(3)]) - np.array([np.interp(max(u - .01, 0), t, P[:, c]) for c in range(3)])
    m.add(link(p, p2, n if i % 2 else np.cross(n, unit(p2))), 'chest')
CP = WIN - WU * WR * 1.10 + WN * .060                                    # below the window the chain hangs free
m.add(gearring(.022, .010, 9, .006, .010, k=5).paint(BR).use('metal').aim(CP, WN, WU), 'chest')
b1 = m.bone('chain1', CP, CP - UP * .07, 'chest'); b2 = m.bone('chain2', CP - UP * .07, CP - UP * .15, b1)
for k in range(6):
    m.add(link(CP - UP * (.014 + .0255 * k), UP, FRONT if k % 2 else X), b1 if k < 3 else b2)
PW = CP - UP * .228
m.add(rod(np.array([PW + UP * .062, PW + UP * .076]), .008, 12, 1).paint(BR).use('metal'), b2); m.add(link(PW + UP * .080, UP, FRONT, .013, .0042), b2)
m.add(turned([(0, -.016), (.050, -.014), (.059, -.004), (.060, .004), (.055, .012), (.049, .014), (.047, .009), (0, .009)], 36, BR).aim(PW, FRONT, UP), b2)
g = lathe([(.047, .0095), (.025, .0125), (0, .013)], 32, 1, 180); g.col[:, :3] = ramp([(0, IV1), (1, IV)], np.hypot(g.v[:, 0], g.v[:, 1]) / .047); m.add(g.use('bone').aim(PW, FRONT, UP), b2)
for h in range(12):
    a = h * pi / 6
    d = X * sin(a) + UP * cos(a)
    m.add(rod(np.array([PW + d * .034 + FRONT * .0125, PW + d * .041 + FRONT * .0115]), .0022 if h % 3 else .0032, 6, 1).paint(K0).use('bone'), b2)
for nm, L_, W_ in (('hourhand', .024, .0030), ('minhand', .035, .0023)):
    b = m.bone(nm, PW + FRONT * .015, PW + FRONT * .03, b2)
    m.add(hand(PW + FRONT * (.0150 if nm[0] == 'h' else .0175), UP, FRONT, L_, W_, (K0, K0), .62), b)
m.add(ball((.0045, .0045, .004), 10, 6).move(*(PW + FRONT * .0185)).paint(BR1).use('metal'), b2)
m.soft = [dict(bones=['chain1', 'chain2'], w=.42, gain=.7, amp=3.0, phase=0, axis=(.3, 1, 0), most=22)]


# ---------------------------------------------------------------- effects: gold light, hands of a clock
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)                              # not on the root: it moves, the light does not


L0, L1, L2 = '#fffef4', '#ffe9a0', '#e8a02c'                            # light: core, body, edge


def cogline(R, w, teeth=0, h=.10, n=72, al=1.0, cols=(L0, L1, L2)):
    """A cog drawn in light in the XY plane: a bright line w wide with soft edges that runs round R, with round teeth of height h * R."""
    n = teeth * 8 if teeth else n
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rr = R * (1 + h * smoothstep(np.clip(cos(a * teeth) * 1.8, -1, 1) * .5 + .5, 0, 1)) if teeth else R + 0 * a
    P = np.stack([rr * cos(a), rr * sin(a)], 1)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    N = np.stack([T[:, 1], -T[:, 0]], 1)
    v, c = [], []
    for k, col, a_ in ((-1, cols[2], 0), (-.42, cols[1], .9), (0, cols[0], 1), (.42, cols[1], .9), (1, cols[2], 0)):
        v.append(np.column_stack([P + N * w * k, 0 * a])); c.append(np.tile(np.append(rgb(col), a_ * al), (n, 1)))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(4) for j in range(n)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def shape(outline, c0=None, c1=None, al=.95):
    """A flat shape of light in the XY plane, bright in the middle."""
    o = np.asarray(outline, float); c = o.mean(0); k = len(o)
    v = np.vstack([[*c, 0], np.column_stack([o, 0 * o[:, 0]])])
    col = np.vstack([np.append(rgb(c0 or L0), al), np.tile(np.append(rgb(c1 or L1), al * .85), (k, 1))])
    return Geo(v, [(0, i + 1, (i + 1) % k + 1) for i in range(k)], col, mat='fx', sharp=180)


CARD = dict(clip='summon', frame=48, yaw=16, pitch=2, zoom=1.17, shift=(0, 0))


# ---------------------------------------------------------------- posture and moves
def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def turn_to(d, n, d0, n0):
    """Rotation that carries the pair (d0, n0) to (d, n); d exactly, n as near as it goes."""
    F = lambda a, b: (lambda a_, b_: np.stack([a_, b_, np.cross(a_, b_)], 1))(unit(a), unit(np.asarray(b, float) - unit(a) * (np.asarray(b, float) @ unit(a))))
    return Matrix((F(d, n) @ F(d0, n0).T).tolist()).to_quaternion()


MIR = A(-1, 1, 1)
WK = ('h', 'f', 'p', 'n', 't0', 't1', 't2')
MANTLE = dict(h=(.84, .20, .50), f=(.84, -.22, .48), p=(.72, -.30, -.62), n=(.25, .95, .15), t0=(-.10, .22, -1), t1=(.26, .06, -1), t2=(.52, -.10, -.85))
SPREAD = dict(h=(.88, .12, .44), f=(.92, -.10, .40), p=(.95, .02, .30), n=(0, 1, .10), t0=(.06, .14, -1), t1=(.50, .06, -.84), t2=(1, .04, .34))
HIGH = dict(h=(.70, .22, .72), f=(.62, .10, .82), p=(.42, .05, .92), n=(-.10, 1, .05), t0=(.42, .22, -.86), t1=(.94, .12, .05), t2=(.40, .05, 1))
SWEEP = dict(h=(.86, -.30, .26), f=(.70, -.74, .06), p=(.42, -.92, -.08), n=(.10, .10, 1), t0=(.30, .90, -.22), t1=(.92, .30, -.12), t2=(.56, -.90, -.10))
CLOSE = dict(h=(.80, -.50, .34), f=(-.10, -.96, .30), p=(-.96, -.22, .06), n=(.45, -.88, .10), t0=(.30, .10, -1), t1=(.16, -.16, -1), t2=(-.18, -.10, -1))
WRAP = dict(h=(.80, -.40, .20), f=(-.05, -.98, -.05), p=(-.96, -.20, -.20), n=(.45, -.88, .10), t0=(.20, .16, -1), t1=(.06, -.04, -1), t2=(-.22, .02, -1))


def pose(body=(0, 0, 0), tilt=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0.0, wing=MANTLE, right=None, fl=(0, 0, 0), fr=(0, 0, 0), tail=(0, 0, 0), crown=1.0, lens=0.0, ruffle=0.0):
    """Everything the bird does, as numbers that can be blended: offsets in metres, turns in degrees, wings as directions, feet as steps from home.
    tail = (lift, fan, turn); crown 1 open .. 0 laid back; ruffle lets the flight feathers stand apart."""
    w = np.array([unit(wing[k]) for k in WK]); r = np.array([unit((right or wing)[k]) for k in WK])
    return np.concatenate([np.ravel(x) for x in (body, tilt, chest, neck, head, jaw, w, r, fl, fr, tail, crown, lens, ruffle)]).astype(float)


CUT = np.cumsum([3, 3, 3, 3, 3, 1, 21, 21, 3, 3, 3, 1, 1, 1])
NAMES = ('body', 'tilt', 'chest', 'neck', 'head', 'jaw', 'wing', 'right', 'fl', 'fr', 'tail', 'crown', 'lens', 'ruffle')


def apply(a, V, f, L, tick=0.0, feet=True):
    """Lay the whole bird out for one frame."""
    P = dict(zip(NAMES, np.split(V, CUT[:-1])))
    a._set('body', quat(P['tilt']), Vector(P['body'])); a._set('chest', quat(P['chest'])); a._set('neck', quat(P['neck'])); a._set('head', quat(P['head']))
    a._set('jaw', quat((float(P['jaw'][0]), 0, 0)))
    for q_, sfx, k in ((1, '.L', 'fl'), (-1, '.R', 'fr')):
        T = FT * A(q_, 1, 1) + P[k]
        a.reach('thigh' + sfx, 'shin' + sfx, 'foot' + sfx, T, (q_ * .15, 1, -.1), quat((min(60, max(0, P[k][2]) * 160), 0, q_ * -4)))
    R3 = np.array(a.d('chest').to_quaternion().to_matrix())
    for q_, sfx, k in ((1, '.L', 'wing'), (-1, '.R', 'right')):
        M_ = A(q_, 1, 1)
        c = {n: unit(R3 @ (v * M_)) for n, v in zip(WK, P[k].reshape(7, 3))}
        n = c['n']
        def face(d, along):                                              # the plane of a feather holds the arm it stands on
            x = np.cross(along, d); k = float(smoothstep(np.linalg.norm(x), .20, .55))
            x = unit(x) * (1 if x @ n > 0 else -1)
            return unit(x * k + n * (1 - k))
        for b, d in (('w1', 'h'), ('w2', 'f'), ('w3', 'p')):
            a.turn(b + sfx, turn_to(c[d], face(c['t1'], c[d]), unit(FLAT[d]) * M_, UP))
        for i, (b, q, d0) in enumerate(QB):
            d = fan_dir(c, q)
            nn = face(d, c[dict(w1='h', w2='f', w3='p')[FE[i][0]]])
            ro = float(P['ruffle'][0]) * (1 if i % 2 else -1) * .10 + .012 * math.sin(2 * pi * (f / L * 2 - i * .07))
            d = unit(d + nn * ro)
            a.turn(b + sfx, turn_to(d, nn, d0 * M_, UP))
    lift, sp_, tr = P['tail']
    a._set('tail', quat((-lift, 0, tr)))
    for b, k in TL:
        a._set(b, Quaternion(Vector(TNN), math.radians(-k * sp_)))
    shut_ = 1 - float(P['crown'][0])
    for b, an in CROWN:
        a._set(b, Quaternion((1, 0, 0), math.radians(-62 * shut_)) @ Quaternion((0, 1, 0), -an * shut_ * .85))
    for k in range(2):                                                   # a lens swings down before the monocle
        a._set(f'lens{k}', Quaternion(Vector(n0_), math.radians((1, -1)[k] * 26 * float(P['lens'][0]))))
    # the movement: every wheel at its own pace, in ticks; the balance swings to and fro
    for b, ra in GEAR:
        a._set(b, Quaternion(Vector(WN), math.radians(tick * ra)))
    a._set('balance', Quaternion(Vector(WN), math.radians(130 * math.sin(2 * pi * f / (L / round(L / 15))))))
    a._set('hourhand', Quaternion((0, -1, 0), math.radians(0 if L == 96 else -tick))); a._set('minhand', Quaternion((0, -1, 0), math.radians(-tick * 2)))


n0_ = unit(A(.84, -.53, .06))


def play(name, L, poses, keys=None, live=None, tick=None, loop=False, step=2, **ev):
    P = dict(poses); P.setdefault(L, P[0])
    fr = sorted(P)
    T = np.array([P[f] for f in fr])
    tab = np.stack([pchip(fr, list(T[:, i]), np.arange(L + 1)) for i in range(T.shape[1])], 1)
    K = {k: dict(v) for k, v in (keys or {}).items()}
    for f in (0, L):
        K.setdefault(f, {})['fx_glass'] = dict(scale=1)

    def run(a, f):
        apply(a, tab[f], f, L, tick(f) if tick else 0.0)
        if live:
            live(a, f)
    m.clip(name, L, Act(m, L, K, run, m.soft, loop, step).done(), loop=loop, **ev)


HOME = dict(tilt=(2, 0, -6), chest=(-3, 0, -3), neck=(2, 0, 5), head=(3, -4, 12), fl=(.015, -.05, 0), fr=(-.01, .03, 0), tail=(6, 3.0, 3))
READY = pose(**HOME)
m.stance({})
play('idle', 96, {0: READY, 24: pose(**{**HOME, 'body': (0, 0, -.006), 'chest': (-5, 0, -3), 'head': (2, 3, 4), 'lens': 0}), 40: pose(**{**HOME, 'body': (0, 0, -.008), 'chest': (-5.5, 0, -2), 'head': (4, 9, -10), 'neck': (3, 0, -2), 'lens': 1}),
                 66: pose(**{**HOME, 'chest': (-4, 0, -3), 'head': (4, 8, -9), 'neck': (3, 0, -2), 'lens': 1})}, tick=lambda f: 180 * f / 96, loop=True, step=3)


# ---- what flies: twelve clock hands, a dial, the stroke
def dial_light(R, w=.040, big=True, bars_=True):
    """The face of a clock drawn in light, twelve at -y (which is up when aimed at the front)."""
    g = [cogline(R, w, n=54), cogline(R * .70, w * .42, n=44), cogline(R * 1.07, w * .30, n=54)]
    for h in range(12 if bars_ else 0):                                  # bars, the same from the front and from behind
        a = -pi / 2 + h * pi / 6
        e_, s2 = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
        bars = ((0,),) if not big else ((-.032, .032) if h % 3 == 0 else (0,),)
        for x in bars[0]:
            r0, w0, w1 = (.755, .010, .017) if h % 3 == 0 and big else (.79, .008, .015)
            g.append(shape([(e_ * r0 + s2 * (x - w0)) * R, (e_ * r0 + s2 * (x + w0)) * R, (e_ * .925 + s2 * (x * 1.15 + w1)) * R, (e_ * .925 + s2 * (x * 1.15 - w1)) * R]))
        if h % 3 == 0 and big:
            g.append(shape([(e_ * .70) * R, (e_ * .655 + s2 * .022) * R, (e_ * .60) * R, (e_ * .655 - s2 * .022) * R]))
    return many(g)


def dart(L, W, c0, c1):
    """A clock hand of light and metal along -y (the way it flies), crosswise, so that it is seen from every side."""
    R, zr = W * 2.0, L * .60
    out = []
    for ax in (0, 1):
        pl = [shape([(-W * .5, 0), (-W, L * .10), (-W * .5, zr - R), (W * .5, zr - R), (W, L * .10), (W * .5, 0)], c0, c1, 1.0), shape([(-W * .5, zr + R), (-W * 1.2, zr + R + L * .07), (0, L), (W * 1.2, zr + R + L * .07), (W * .5, zr + R)], c0, c1, 1.0)]
        t = np.linspace(0, 2 * pi, 18, endpoint=False)
        o, i = np.stack([R * sin(t), zr + R * cos(t), 0 * t], 1), np.stack([R * .58 * sin(t), zr + R * .58 * cos(t), 0 * t], 1)
        pl.append(Geo(np.vstack([o, i]), [(k, (k + 1) % 18, 18 + (k + 1) % 18, 18 + k) for k in range(18)], np.vstack([np.tile(np.append(rgb(c1), 1), (18, 1)), np.tile(np.append(rgb(c0), 1), (18, 1))]), mat='fx', sharp=180))
        g = many(pl)
        out.append(g.rot(0, 90 * ax, 0) if ax else g)
    return many(out).rot(0, 0, 180)


END = A(0, -3.05, .95)                                                   # where they strike
CC = A(0, -.95, 1.35)                                                    # the middle of the ring in which they stand still
DARTS = []
for i in range(12):
    a = 2 * pi * i / 12
    st = CC + A(sin(a) * .97, 0, cos(a) * .97)
    n_ = fxb(f'fx_dart{i}', st, FRONT)
    L_ = .74 if i % 3 == 0 else .60
    m.add(dart(L_, .038 if i % 3 == 0 else .031, ('#fff6d0', '#ffffff')[i % 2], ('#ffc23c', '#ff9d5c')[i % 2]).move(*st), n_)
    ax_ = unit(END + A(sin(a) * .10, 0, cos(a) * .10) - st)              # from there it looks at the enemy
    DARTS.append((n_, st, a, turn_to(ax_, UP, FRONT, UP)))
    n_ = fxb(f'fx_trail{i}', st, -ax_)
    g = []
    for sdv in (unit(np.cross(ax_, UP)), unit(np.cross(ax_, np.cross(ax_, UP)))):
        v = np.array([st + sdv * .030, st - ax_ * 1.25, st - sdv * .030, st + ax_ * .1])
        g.append(Geo(v, [(0, 1, 2, 3)], np.array([[*rgb(L1), .85], [*rgb(L2), 0], [*rgb(L1), .85], [*rgb(L0), .95]]), mat='fx', sharp=180))
    m.add(many(g), n_)
fxb('fx_dial', CC + A(0, .12, 0))
m.add(dial_light(1.14, .036, True, False).aim(CC + A(0, .12, 0), FRONT, UP), 'fx_dial')
fxb('fx_second', CC + A(0, .10, 0))
m.add(shape([(-.012, .16), (-.007, -1.02), (.007, -1.02), (.012, .16)]).aim(CC + A(0, .10, 0), FRONT, UP), 'fx_second')
fxb('fx_star', END)
m.add(many([star(1.05, 12, .11, L0, L1), star(.60, 12, .24, L0, L1).rot(0, 0, 15).move(0, 0, .02)]).aim(END, FRONT, UP), 'fx_star')
for k in range(3):
    fxb(f'fx_wave{k}', END)
    m.add((dial_light(.62, .040, False) if k == 0 else cogline(.62, .050 - .012 * k, (0, 18, 0)[k], .09, n=40)).aim(END + A(0, .10 * k, 0), FRONT, UP), f'fx_wave{k}')
SHED = []
for i in range(8):                                                       # feathers of copper and enamel that the beat throws off
    q_ = (1, -1)[i % 2]
    p_ = A(q_ * (.75 + .10 * (i // 2)), -.10, 1.15 + .09 * (i // 2))
    n_ = fxb(f'fx_shed{i}', p_); SHED.append((n_, q_))
    g = petal(p_ - UP * .09, UP, FRONT, .19, .055, 14, bud(7, .35, .5, .58), .004, -.16, 8)
    g.col[:, :3] = ramp([(0, C1), (.5, C3), (1, '#fff0d0')], g.t); g.col[:, 3] = 1; m.add(g.use('fx'), n_)
GC = A(0, -.80, .98)
fxb('fx_guard', GC)
m.add(dial_light(.88, .042).aim(GC, FRONT, UP), 'fx_guard')
for n_, L_, W_, h_ in (('fx_gmin', .60, .024, .02), ('fx_ghour', .42, .032, .03)):
    fxb(n_, GC + FRONT * h_)
    m.add(dart(L_, W_, '#ffffff', '#ffc23c').rot(0, 0, 0).aim(GC + FRONT * h_, FRONT, UP), n_)
fxb('fx_clash', GC)
m.add(many([star(.92, 12, .12, L0, L1), cogline(.36, .045)]).aim(GC + FRONT * .10, FRONT, UP), 'fx_clash')
fxb('fx_floor', (0, 0, .02))
m.add(dial_light(.95, .040).move(0, 0, .02), 'fx_floor')
fxb('fx_fhand', (0, 0, .035))
m.add(dart(.62, .026, '#ffffff', '#ffc23c').move(0, 0, .035), 'fx_fhand')
fxb('fx_halo', HC + A(0, .10, .22))
m.add(many([cogline(.36, .030, 16, .08), star(.52, 14, .10, L0, L1)]).aim(HC + A(0, .10, .22), FRONT, UP), 'fx_halo')

# ---- attack: a bow, the wings thrown open; the hands leave them, stand still for one tick, and strike
ATT, THROW, STOP, GO, HIT = 78, 16, 24, 36, 41
BOW = pose(body=(0, .05, -.10), tilt=(14, 0, -4), chest=(12, 0, 0), neck=(10, 0, 0), head=(6, 0, 4), wing=WRAP, fl=(.02, -.06, 0), fr=(-.02, .05, 0), tail=(16, 0, 0), crown=.45)
OPENW = pose(body=(0, -.02, .05), tilt=(-10, 0, 0), chest=(-12, 0, 0), neck=(-8, 0, 0), head=(10, 0, 0), jaw=26, wing=HIGH, fl=(.05, -.06, 0), fr=(-.05, .05, 0), tail=(-6, 6.5, 0), crown=1.12, ruffle=.6)
STILL = pose(body=(0, -.02, .035), tilt=(-6, 0, 0), chest=(-10, 0, 0), neck=(-4, 0, 0), head=(8, -10, 0), jaw=0, wing=SPREAD, fl=(.05, -.06, 0), fr=(-.05, .05, 0), tail=(-4, 6.5, 0), crown=1.12)
STILL2 = pose(body=(0, -.018, .033), tilt=(-6, 0, 0), chest=(-10, 0, 0), neck=(-4, 0, 0), head=(8, 10, 0), jaw=0, wing=SPREAD, fl=(.05, -.06, 0), fr=(-.05, .05, 0), tail=(-4, 6.5, 0), crown=1.12)
COMMAND = pose(body=(0, -.16, -.05), tilt=(20, 0, 0), chest=(12, 0, 0), neck=(6, 0, 0), head=(-14, 0, 0), jaw=30, wing=SWEEP, fl=(.05, -.20, 0), fr=(-.05, .06, 0), tail=(-18, 5, 0), crown=.8, ruffle=.4)
SETTLE = pose(body=(0, -.05, -.01), tilt=(4, 0, -3), chest=(0, 0, 0), neck=(2, 0, 2), head=(0, 0, 6), wing=SPREAD, fl=(.03, -.12, 0), fr=(-.03, .04, 0), tail=(4, 4, 0))
K = {}
for i, (n_, st, a, W) in enumerate(DARTS):
    q_ = 1 if sin(a) > .01 or (i == 0) else -1
    p0 = A(q_ * (.62 + .30 * abs(sin(a))), .02, 1.30 + .35 * cos(a)) - st     # out of the wings
    al = tuple(math.degrees(v) for v in W.to_euler('XYZ'))
    spin = 200 * q_
    t0 = THROW + (i % 4)
    show(K, n_, (t0, .25, tuple(p0), (0, 0, spin)), (t0 + 4, 1.0, tuple(p0 * .25), (0, 0, spin * .2)), (STOP, 1.0, (0, 0, 0), (0, 0, 0)), (STOP + 5, 1.0, (0, 0, 0), (0, 0, 0)), (STOP + 8, 1.08, tuple(unit(st - END) * .10), al), (GO, 1.08, tuple(unit(st - END) * .16), al),
         (HIT, 1.1, tuple((END - st) * .96), al), (HIT + 1, 0, tuple(END - st), al))
    show(K, f'fx_trail{i}', (GO, .2, (0, 0, 0)), (GO + 2, 1.0, tuple((END - st) * .40)), (HIT, 1.0, tuple((END - st) * .92)), (HIT + 4, (.3, .5, .3), tuple(END - st)), (HIT + 5, 0, tuple(END - st)))
show(K, 'fx_dial', (STOP - 5, .5, (0, 0, 0), (0, -30, 0)), (STOP, 1.0, (0, 0, 0), (0, 0, 0)), (GO - 1, 1.0, (0, 0, 0), (0, 0, 0)), (GO + 3, 1.35, (0, -.3, 0), (0, 25, 0)), (GO + 5, 0, (0, -.4, 0), (0, 30, 0)))
show(K, 'fx_second', (STOP - 1, 1.0, (0, 0, 0), (0, -6, 0)), (STOP + 5, 1.0, (0, 0, 0), (0, -6, 0)), (STOP + 6, 1.0, (0, 0, 0), (0, 0, 0)), (GO - 1, 1.0, (0, 0, 0), (0, 0, 0)), (GO + 2, 0, (0, 0, 0), (0, 0, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 1, 1.15), (HIT + 4, 1.0, (0, 0, 0), (0, 15, 0)), (HIT + 11, 0, (0, 0, 0), (0, 30, 0)))
for k in range(3):
    t = HIT + 3 * k
    show(K, f'fx_wave{k}', (t, .2, (0, 0, 0), (0, 0, 0)), (t + 5, 1.15 + .2 * k, (0, 0, 0), (0, 15, 0)), (t + 11, 1.55 + .2 * k, (0, 0, 0), (0, 30, 0)), (t + 15, 0, (0, 0, 0), (0, 36, 0)))
for i, (n_, q_) in enumerate(SHED):
    show(K, n_, (THROW - 1, .3, (0, 0, 0), (0, 0, 0)), (THROW + 6, 1.0, (q_ * .45, -.20 + .10 * (i % 3), .30 - .1 * (i % 4)), (60, 90 * q_, 60)), (THROW + 18, 1.0, (q_ * (.70 + .05 * i), -.25, -.15 - .06 * i), (150, 160 * q_, 150)), (THROW + 32, 0, (q_ * (.85 + .05 * i), -.25, -.75 - .04 * i), (260, 260 * q_, 220)))
play('attack', ATT, {0: READY, 9: BOW, 12: BOW, THROW + 3: OPENW, STOP: STILL, STOP + 5: STILL, STOP + 8: STILL2, GO - 1: STILL2, HIT - 1: COMMAND, HIT + 8: COMMAND, 62: SETTLE}, K,
     tick=lambda f: curve(f, {0: 0, STOP: 360, STOP + 5: 360, STOP + 6: 384, GO: 384, ATT: 720}), hit=HIT)

# ---- defend: the wings shut before it like two doors, a dial turns in front of them
DEF, GA, GB, BL = 68, 14, 47, 30
SHUT = pose(body=(0, .03, -.06), tilt=(4, 0, 0), chest=(6, 0, 0), neck=(6, 0, 0), head=(8, 0, 0), wing=CLOSE, fl=(.04, -.08, 0), fr=(-.04, .08, 0), tail=(10, 5, 0), crown=1.1)
PUSH = pose(body=(0, .10, -.10), tilt=(8, 0, 0), chest=(8, 0, 0), neck=(8, 0, 0), head=(10, 0, 0), wing=CLOSE, fl=(.04, -.08, 0), fr=(-.04, .10, 0), tail=(16, 6, 0), crown=.9, ruffle=.5)
K = {}
show(K, 'fx_guard', (GA - 4, .3, (0, 0, 0), (0, -60, 0)), (GA + 2, 1.0, (0, 0, 0), (0, 0, 0)), (BL - 1, .98, (0, 0, 0), (0, 0, 0)), (BL + 3, 1.12, (0, .10, 0), (0, 0, 0)), (BL + 11, 1.0, (0, 0, 0), (0, 0, 0)), (GB, 1.0), (GB + 6, 0, (0, 0, 0), (0, 40, 0)))
for n_, r0, r1 in (('fx_gmin', -300, 720), ('fx_ghour', -80, 120)):
    show(K, n_, (GA - 1, .3, (0, 0, 0), (0, r0, 0)), (GA + 3, 1.0, (0, 0, 0), (0, r0 * .7, 0)), *[(f_, 1.0, (0, 0, 0), (0, r0 * .7 + (r1 - r0 * .7) * float(smoothstep(f_, GA + 3, BL)), 0)) for f_ in range(GA + 5, BL, 2)], (BL, 1.0, (0, 0, 0), (0, r1, 0)), (BL + 3, 1.1, (0, .10, 0), (0, r1, 0)), (GB, 1.0, (0, 0, 0), (0, r1, 0)), (GB + 5, 0, (0, 0, 0), (0, r1, 0)))
show(K, 'fx_clash', (BL - 1, .3, (0, 0, 0), (0, 0, 0)), (BL + 1, 1.15, (0, .05, 0), (0, 10, 0)), (BL + 4, .9, (0, .1, 0), (0, 20, 0)), (BL + 9, 0, (0, .1, 0), (0, 30, 0)))
play('defend', DEF, {0: READY, 11: SHUT, BL - 1: SHUT, BL + 3: PUSH, BL + 12: SHUT, GB: SHUT}, K, tick=lambda f: curve(f, {0: 0, GA: 180, BL: 540, BL + 1: 540, GB: 540, DEF: 720}), guard=(GA, GB))

# ---- summon: it stands folded like a shut watch; the hand on the floor runs to twelve, the crown opens, then the wings
SUM, TW = 64, 22
SLEEP = pose(body=(0, .04, -.16), tilt=(14, 0, 0), chest=(14, 0, 0), neck=(26, 0, 0), head=(30, 0, 0), wing=WRAP, fl=(0, -.03, 0), fr=(0, .03, 0), tail=(20, 0, 0), crown=0)
WAKE = pose(body=(0, .03, -.10), tilt=(8, 0, 0), chest=(8, 0, 0), neck=(6, 0, 0), head=(2, 0, 0), wing=WRAP, fl=(0, -.03, 0), fr=(0, .03, 0), tail=(14, 0, 0), crown=.35)
CRY = pose(body=(0, -.02, .05), tilt=(-10, 0, 0), chest=(-12, 0, 0), neck=(-12, 0, 0), head=(-8, 0, 0), jaw=34, wing=HIGH, fl=(.05, -.06, 0), fr=(-.05, .05, 0), tail=(-6, 6.5, 0), crown=1.15, ruffle=.5)
PROUD = pose(body=(0, 0, .02), tilt=(-4, 0, -3), chest=(-8, 0, 0), neck=(-2, 0, 2), head=(6, 0, 8), wing=SPREAD, fl=(.03, -.06, 0), fr=(-.03, .04, 0), tail=(0, 5, 0), crown=1.1)
K = {}
for f_, v in ((0, .03), (12, .03), (16, 1.0), (SUM, 1)):
    K.setdefault(f_, {})['eye.R'] = dict(scale=(1, 1, v))
show(K, 'fx_floor', (1, .3, (0, 0, 0), (0, 0, -40)), (7, 1.0, (0, 0, 0), (0, 0, 0)), (TW, 1.0, (0, 0, 0), (0, 0, 0)), (TW + 4, 1.18, (0, 0, 0), (0, 0, 0)), (44, 1.05, (0, 0, 0), (0, 0, 0)), (52, 0, (0, 0, 0), (0, 0, 0)))
show(K, 'fx_fhand', (4, .5, (0, 0, 0), (0, 0, 0)), *[(f_, 1.0, (0, 0, 0), (0, 0, -720 * float(smoothstep(f_, 6, TW)))) for f_ in range(7, TW, 2)], (TW, 1.0, (0, 0, 0), (0, 0, -720)), (TW + 4, 1.2, (0, 0, 0), (0, 0, -720)), (44, 1.05, (0, 0, 0), (0, 0, -720)), (50, 0, (0, 0, 0), (0, 0, -720)))
show(K, 'fx_halo', (TW, .3, (0, 0, .05), (0, 0, 0)), (TW + 5, 1.25, (0, .05, .12), (0, 20, 0)), (TW + 12, 1.0, (0, .05, .12), (0, 45, 0)), (TW + 22, 0, (0, .05, .10), (0, 70, 0)))
for i, (n_, q_) in enumerate(SHED):
    show(K, n_, (TW, .3, (0, 0, 0), (0, 0, 0)), (TW + 7, 1.0, (q_ * .30, -.10 + .10 * (i % 3), .40 - .1 * (i % 4)), (60, 90 * q_, 60)), (TW + 20, 1.0, (q_ * (.45 + .05 * i), -.15, -.10 - .06 * i), (150, 160 * q_, 150)), (TW + 33, 0, (q_ * (.55 + .05 * i), -.15, -.70 - .04 * i), (260, 260 * q_, 220)))
play('summon', SUM, {0: SLEEP, 8: SLEEP, 16: WAKE, TW - 1: WAKE, TW + 5: CRY, TW + 13: CRY, 46: PROUD, SUM: READY}, K, tick=lambda f: curve(f, {0: -720, 6: -720, TW: -120, SUM: 0}))

if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    if 'sizes' in args:
        import collections
        c = collections.Counter()
        for g in m.parts:
            b = sorted(g.w[1])[0]
            c[(b.rstrip('0123456789').split('.')[0].rstrip('0123456789'), g.mat[:5])] += sum(len(f) - 2 for f in g.f)
        print(sum(c.values()), c.most_common(40))
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao=0 if '--draft' in sys.argv else .35, ao_tint='#6a3426', ao_dist=.25, soft=1)
