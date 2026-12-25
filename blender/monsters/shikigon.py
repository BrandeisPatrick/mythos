"""Shikigon, Night of a Hundred Faces: a giant in a festival robe, calm as a gate. Under the wide hat hangs a veil of ivory paper, and behind the veil there is no face at all, only
night and two lights. The new moon of the blade dancer stands on his hat, and once more, as long as he is tall, on the glaive he keeps beside him (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('shikigon', 'Shikigon, Night of a Hundred Faces', attribute='DARK', type='Fiend', level=8, atk=2900, defense=2200, range='melee', reach=3.7, role='fusion', accent='#ffd27a',
          lore='A hundred lords have lifted that veil to see who stands behind it. The robe has grown a little heavier each time, and nobody has yet come back to describe the face.')
m.budget = 58000
ZS = 2.62                                                                    # height of the shoulders
m.bone('base', (0, .05, 1.0), (0, .05, 1.35), 'root'); m.bone('waist', (0, .05, 1.35), (0, .03, 1.95), 'base'); m.bone('chest', (0, .03, 1.95), (0, .0, ZS), 'waist')
for n, x, y in (('hem.L', .50, -.10), ('hemb', 0, .45), ('hemf.L', .22, -.42)):
    m.bone(n, (x, y, 1.12), (x * 1.5, y * 1.6, .30), 'base')
SH, EL, WR = A(.46, .0, ZS + .02), A(1.08, .02, ZS - .02), A(1.70, -.08, ZS - .10)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L'); m.bone('hand.L', WR, WR + A(.2, -.02, 0), 'arm2.L')
m.bone('slv1.L', (1.36, -.05, ZS - .42), (1.36, -.05, ZS - .85), 'arm2.L'); m.bone('slv2.L', (1.36, -.05, ZS - .85), (1.36, -.05, ZS - 1.45), 'slv1.L')
HC = A(0, -.06, ZS + .42)
m.bone('head', (0, 0, ZS + .08), (0, 0, ZS + .4), 'chest')
m.bone('veil.L', HC + A(.30, -.20, .18), HC + A(.34, -.26, -.30), 'head'); m.bone('veilb', HC + A(0, .36, .18), HC + A(0, .44, -.40), 'head')
GP = A(-1.10, -.60, 1.98)                                                     # where the right hand holds the glaive
m.bone('glaive', GP, GP + UP * .4, 'root')
m.mirror_bones()


# ---------------------------------------------------------------- the robe
QZ = [0, .05, .14, .30, .46, .60, .80, 1.0]
prof = lambda q: [np.interp(q, QZ, c) for c in ([ZS + .16, ZS + .09, ZS - .10, 2.05, 1.62, 1.25, .62, .07], [.20, .40, .54, .52, .45, .50, .64, .84], [.17, .24, .31, .35, .34, .40, .52, .74], [.06, .04, .02, .02, .05, .08, .14, .22], [.55, .42, .30, .16, .07, .16, .30, .38])]
NR_, NC = 26, 61


def robe_pts(o):
    q = np.linspace(0, 1, NR_); z, rx, ry, yc, g = prof(q); c = np.linspace(-1, 1, NC); R = []
    for i in range(NR_):
        a = pi + c * (pi - g[i]); w = 1 + .055 * smoothstep(q[i], .5, 1) * np.sin(a * 11) * (np.abs(c) < .97)
        R.append(np.stack([(rx[i] - o) * w * sin(a), yc[i] - (ry[i] - o) * w * cos(a), z[i] + .10 * smoothstep(q[i], .85, 1) * np.abs(np.cos(a / 2)) ** 4 + 0 * a], 1))
    return np.array(R), np.stack(np.meshgrid(c, z), -1)


def robe(t):
    x, z, c = t.wx, t.wz, np.abs(t.x); out = t.y < .5
    q = (ZS + .16 - z) / (ZS + .09); half = np.interp(z, prof(np.linspace(0, 1, 40))[0][::-1], (prof(np.linspace(0, 1, 40))[1] * 2.6)[::-1]); e = (1 - c) * half
    wash(t, q, [(0, N1), (.3, N1), (.6, N0), (1, INK)], INK, .5)
    a = turn(t, .80, (0, .10)); bk = smoothstep(t.n[:, 1], -.05, .15) * out
    brocade(t, a, z, .15, out * smoothstep(z, 1.0, 1.4) * 1.0, N3, .16)
    drift(t, a, z, .80, .135, 5, out * t.soft(z - .98) * t.soft(1.40 - z + .5 * 0) * t.soft(e - .2) * t.soft(np.hypot(x, z - .98) - .52 * (t.wy > 0)), share=.8)
    surf(t, a, z, .50, .150, .72, 3, INK, P1, P2, out * 1.0, lines=4, step=.062, relief=.010)
    moon(t, 0, 1.00, .42, (x, z, bk))
    for z0, w, col in ((1.64, .33, V1),):                                    # the sash is painted: vermilion, gold cord, the crest in front
        k = t.soft(w / 2 - np.abs(z - z0)) * out; t.paint(t.ramp(z, [(1.47, V0), (1.62, V1), (1.80, '#e0523a')]), k); brocade(t, a, z, .11, k, V0, .45)
        gold(t, (t.band(np.abs(z - z0), w / 2, .024) + t.band(z, z0, .030)) * out)
    top_ = t.soft(z - 1.82) + t.soft(1.46 - z)
    t.paint(P2, t.soft(.150 - e) * out * top_); t.shade(.4, t.band(e, .105, .012, .01) * out * top_, V0); t.paint(V1, t.soft(.085 - e) * out * top_); gold(t, t.band(e, .152, .014) * out * top_)
    t.paint(V1, t.soft(.13 - z) * out)
    t.paint(t.ramp(z, [(.1, V1), (1.4, V0), (2.5, '#4a1020')]), (~out) * 1.0)


p_, uv = robe_pts(0); i_, _ = robe_pts(.018)
g = sheet(p_, i_, False, uv)
v = g.v; low = smoothstep(v[:, 2], 1.10, .45); aa = np.arctan2(v[:, 0], -(v[:, 1] - .1))
w = {'chest': smoothstep(v[:, 2], 1.80, 2.10)}; w['waist'] = smoothstep(v[:, 2], 1.25, 1.50) * (1 - w['chest']); r_ = 1 - w['chest'] - w['waist']; w['base'] = r_ * (1 - low)
hb = {'hemf.L': np.exp(-((aa - .75) / .6) ** 2), 'hem.L': np.exp(-((aa - 1.7) / .6) ** 2), 'hemf.R': np.exp(-((aa + .75) / .6) ** 2), 'hem.R': np.exp(-((aa + 1.7) / .6) ** 2), 'hemb': np.exp(-((pi - np.abs(aa)) / .6) ** 2)}
tot = sum(hb.values()); w.update({k: r_ * low * x / tot for k, x in hb.items()}); g.w = ('map', w, 0)
m.add(g.brush(robe))




def under(t):
    """The robe below: ivory, quiet, the sea at its foot."""
    z = t.wz; a = turn(t, .40)
    wash(t, z, [(.1, P0), (.8, P1), (1.9, P2), (2.5, P0)], V0, .5)
    t.paint(V1, t.band(z, .66, .040)); gold(t, t.band(z, .695, .012)); t.shade(.35, t.band(a, .035, .012, .02), N1)
    t.paint(t.ramp(z, [(2.45, N0), (2.7, '#05050c')]), t.soft(z - 2.50))


m.add(turned([(0, .10), (.62, .10), (.56, .45), (.42, 1.1), (.33, 1.6), (.37, 2.05), (.30, ZS - .05), (.15, ZS + .20), (0, ZS + .20)], 30, 2, 'cloth').scale(.96, .74, 1).brush(under), 'waist')

# ---------------------------------------------------------------- the sleeves, wide as banners
NS, NK_ = 16, 40
s_ = np.linspace(0, 1, NS); X = .40 + 1.24 * s_
DROP = lambda s: np.interp(s, [0, .22, .40, .6, 1], [.42, .60, 1.30, 1.55, 1.62])


def sleeve_pts(o):
    b = np.linspace(0, 2 * pi, NK_, endpoint=False); R = []
    for i, s in enumerate(s_):
        k = (1 - cos(b)) / 2; D = DROP(s); th = (.155 - .10 * k ** .7) * (1 + .1 * s); fo = .030 * np.sin(k * 0 + s * 13) * k
        R.append(np.stack([X[i] + 0 * b + .05 * k * s, -.03 - .05 * s + fo + (th - o) * np.sign(sin(b)) * np.abs(sin(b)) ** .6, ZS + .13 - .10 * s - o * cos(b) - (D - 0 * o) * k], 1))
    return np.array(R)


def sleeve_(t):
    x, z = np.abs(t.wx), t.wz; out = OUT_(t); fr = (t.n[:, 1] < 0) & out; L = t.wx > 0
    wash(t, z, [(.95, INK), (1.6, N0), (2.7, N1)], INK, .5); brocade(t, x, z, .15, out * 1.0, N3, .16)
    mc = (1.17, 1.88)
    drift(t, x, z, .62, .12, 8, out * t.soft(z - 1.40) * t.soft(np.hypot(x - mc[0], z - mc[1]) - .40), share=.75)
    moon(t, mc[0], mc[1], .31, (x, z, out * (~L) * 1.0))                    # on her right sleeve the moon, on her left the sun
    d = np.hypot(x - mc[0], z - mc[1]); su = t.soft(.31 - d) * out * L
    t.paint(t.ramp(z, [(1.55, V0), (1.85, V1), (2.2, V2)]), su); gold(t, t.band(d, .335, .018) * out * L)
    for i, (h, o) in enumerate(((-.12, .05), (-.20, -.06), (.02, -.10))):
        t.paint(N1, su * t.soft((.030, .024, .014)[i] * np.sqrt(np.clip(1 - ((x - mc[0] - o) / .24) ** 2, 0, 1)) - np.abs(z - mc[1] - h)))
    surf(t, x, z, 1.24, .10, .46, 6, INK, P1, P2, out * 1.0, lines=3, step=.05, relief=.008)
    e = 1.64 - x + .05 * np.clip((ZS - z) / 1.6, 0, 1)
    t.paint(V1, t.soft(.075 - e) * out); gold(t, t.band(e, .088, .014) * out); t.paint(t.ramp(z, [(1.0, V1), (2.6, V0)]), (~out) * 1.0)


OUT_ = lambda t: t.x < 5                                                     # own coordinates: 10 is added to x on the inside
for q, n in ((1, '.L'), (-1, '.R')):
    a_, b_ = sleeve_pts(0), sleeve_pts(.014)
    g = sheet(a_, b_, True); k = len(g.v) // 2; v = g.v.copy(); g.p0 = np.where(np.arange(2 * k)[:, None] < k, 0, 10) * np.ones((1, 3))
    if q < 0:
        g.v[:, 0] *= -1; g.f = [f[::-1] for f in g.f]
    dn = ZS + .13 - v[:, 2]; h1 = smoothstep(dn, .30, .62) * smoothstep(v[:, 0], .70, 1.05); h2 = smoothstep(dn, .75, 1.20) * h1
    el = smoothstep(v[:, 0], .86, 1.30); sh = smoothstep(v[:, 0], .34, .52)
    g.w = ('map', {'chest': (1 - sh) * (1 - h1), 'arm1' + n: sh * (1 - el) * (1 - h1), 'arm2' + n: sh * el * (1 - h1), 'slv1' + n: h1 - h2, 'slv2' + n: h2}, 0)
    m.add(g.brush(sleeve_))


# ---------------------------------------------------------------- gauntlets that hold: closed round a shaft that stands upright 0.17 m before the wrist
D_ = unit((WR - EL) * [1, 1, 0]); E1 = np.cross(UP, D_); FC_ = WR + D_ * .17
fs = [tube([WR - D_ * .20, WR + D_ * .02], [.085, .075], 12, 2), ball((.115, .070, .125), 14, 10).aim(WR + D_ * .10 + E1 * .0, E1, UP)]
for k, z in enumerate((.084, .028, -.028, -.084)):
    b = np.linspace(-2.3, 1.7, 9); fs.append(tube(FC_ + np.outer(.082 * cos(b), D_) + np.outer(-.082 * sin(b), E1) + UP * z, [.034, .036, .036, .036, .035, .034, .032, .028, .016], 8, 1))
fs.append(tube([FC_ - D_ * .06 + E1 * .06 + UP * .06, FC_ + E1 * .095 + UP * .10, FC_ + D_ * .07 + E1 * .06 + UP * .125], [.038, .036, .018], 8, 3))


def handp(t):
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1); l = (p - WR) @ D_
    wash(t, t.n[:, 2] + .3 * l, [(-1, INK), (0, N0), (1, N2)], INK); t.paint(V1, t.soft(-.03 - l)); gold(t, t.band(l, -.025, .014)); gold(t, t.band(l, .06, .010))


g = fuse(fs, .014, 2, 2200); g.sharp = 180
m.add(g.use('bone').brush(handp), 'hand.L', mirror=True)

# ---------------------------------------------------------------- the hat, the veil, and nobody
V = lambda x, y, z: HC + A(x, y, z)
m.add(ball((.24, .25, .34), 20, 14).move(*V(0, .02, .0)).use('cloth').brush(lambda t: t.paint('#05050c')), 'head')
slits(m, 'head', V(0, -.225, .02), .062, .015, .092, 14, 20, '#ffd27a')
RH = .69
hat = turned([(0, .30), (.05, .295), (.22, .235), (.44, .12), (RH, .0), (RH + .01, -.022), (.46, .072), (.24, .12), (0, .13)], 52, 2); hat.p0 = hat.v.copy()


def hatp(t):
    r = np.hypot(t.x, t.y); up = t.n[:, 2] > -.1
    wash(t, r, [(0, N1), (.5, N0), (RH, INK)], INK, .4)
    drift(t, np.arctan2(t.x, -t.y) * .55, r, .62, .085, 3, up * t.soft(r - .34) * t.soft(.70 - r), share=.55, amount=.8)
    t.paint(V1, t.soft(r - RH + .045) * up); gold(t, t.band(r, RH - .055, .014) * up); gold(t, t.band(r, .235, .014) * up); t.paint(V0, (~up) * 1.0)


m.add(hat.rot(4, 0, 0).move(*V(0, .02, .26)).brush(hatp), 'head')
a = np.radians(np.linspace(-205, 25, 31)); b_ = np.radians(np.linspace(-194, 14, 31))      # the new moon, upright on the hat
o0 = np.stack([.45 * cos(a), .45 * sin(a)], 1); o1 = np.stack([.394 * cos(b_), .333 * sin(b_) + .117], 1); RW = np.array([0, .12, .5, .88, 1])[:, None, None]
lay = lambda y: np.insert(o0[None] * (1 - RW) + o1[None] * RW, 1, y * np.array([.25, .9, 1, .9, .25])[:, None], axis=2)
g = sheet(lay(-.030), lay(.030), mat='metal'); g.p0 = g.v.copy()
m.add(g.rot(-6, 0, 0).move(*V(0, -.09, .90)).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'head')
nv, rv = 72, 12; gap_ = .50; b = np.linspace(gap_, 2 * pi - gap_, nv)


def veil_pts(o):
    R = []
    for v in np.linspace(0, 1, rv):
        w = 1 + (.030 + .045 * v) * np.sin(b * 17); r = (.42 + .10 * v ** 1.4 - o) * w; L_ = .74 + .34 * smoothstep(np.abs(b - pi), 1.9, .4)
        R.append(V(0, .02, .24) + np.stack([r * sin(b) * 1.02, -r * cos(b), -v * L_], 1))
    return np.array(R)


def veil(t):
    v = t.z; out = t.y < .5
    wash(t, v, [(0, P0), (.2, P1), (.7, P2), (1, P1)], N1, .5); paper(t, 3, .25)
    f = np.sin((t.x) * 17); t.shade(.30, smoothstep(-f, .2, 1) * 1.0, N2)
    e = np.minimum(t.x - gap_, 2 * pi - gap_ - t.x) * .46
    t.paint(V1, np.maximum(t.soft(.035 - e), t.soft((v - .955) * .9))); gold(t, np.maximum(t.band(e, .044, .010), t.band(v * .9, .94 * .9, .012)))
    t.paint(N0, (~out) * 1.0)


g = sheet(veil_pts(0), veil_pts(.012), False, np.stack(np.meshgrid(b, np.linspace(0, 1, rv)), -1))
v_ = np.tile(np.repeat(np.linspace(0, 1, rv), nv), 2); bb_ = np.tile(np.tile(b, rv), 2); k = smoothstep(v_, .10, .8); bk = smoothstep(np.abs(bb_ - pi), 2.0, .7); lf = (bb_ < pi) * 1.0
g.w = ('map', {'head': 1 - k, 'veilb': k * bk, 'veil.L': k * (1 - bk) * lf, 'veil.R': k * (1 - bk) * (1 - lf)}, 0)
m.add(g.brush(veil))

# ---------------------------------------------------------------- the glaive: a pole and the new moon
GX = A(GP[0], GP[1], 0); ZT = 3.28


def pole(t):
    wash(t, t.n[:, 2] + .6 * t.n[:, 0], [(-1, V0), (0, V1), (1, V2)], V0); z = t.wz if 0 else t.z
    for h in (.10, 1.40, 2.50, 3.12):
        t.paint(INK, t.band(z, h, .10)); gold(t, t.band(z, h - .058, .014) + t.band(z, h + .058, .014))


m.add(tube([GX + UP * z for z in (.02, 1.0, 2.0, ZT)], .036, 14, 6, sharp=180).use('bone').brush(pole), 'glaive')
a = np.radians(np.linspace(-192, 48, 41)); b_ = np.radians(np.linspace(-182, 38, 41))      # its horns look up and outwards
o0 = np.stack([.66 * cos(a), .66 * sin(a)], 1); o1 = np.stack([-.060 + .560 * cos(b_), .170 + .560 * sin(b_)], 1); o1[0] = o0[0] * .999; o1[-1] = o0[-1] * .999; RW = np.array([0, .10, .30, .75, 1])[:, None, None]
lay = lambda y: np.insert(o0[None] * (1 - RW) + o1[None] * RW, 1, y * np.array([.05, .5, 1, 1, .6])[:, None], axis=2)
g = sheet(lay(-.022), lay(.022), mat='metal'); g.p0 = g.v.copy()


def moonblade(t):
    r = np.hypot(t.x, t.z); a = np.arctan2(t.z, t.x)
    t.paint(t.ramp(r, [(.40, INK), (.56, N0), (.60, N1)])); w = .607 + .012 * np.sin(a * 19) + .006 * np.sin(a * 43)
    t.paint(t.ramp(r, [(.59, N3), (.655, '#f2f4ff')]), t.soft(r - w, .002)); gold(t, t.band(np.hypot(t.x + .06, t.z - .17), .582, .014))


m.add(g.move(*(GX + A(.10, 0, ZT + .60))).brush(moonblade), 'glaive')
m.add(turned([(0, -.14), (.055, -.14), (.080, -.05), (.060, .02), (.075, .08), (0, .10)], 16, 2, 'metal').move(*(GX + UP * (ZT - .02))).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'glaive')
TS = m.chain('tas', [GX + UP * (ZT - .10), GX + A(.05, .0, ZT - .32), GX + A(.06, .0, ZT - .60)], 'glaive')
P = spline(np.array([GX + UP * (ZT - .10), GX + A(.07, .0, ZT - .26), GX + A(.08, .0, ZT - .44), GX + A(.09, .0, ZT - .66)]), 5)
g = tube(P[::3], [.020, .030, .048, .055, .050, .030], 12, 2, sharp=180).use('cloth')
m.add(chain_w(m, g, TS, np.interp(g.p0[:, 2] / g.p0[:, 2].max(), [0, 1], [0, 2])).brush(lambda t: (wash(t, t.z, [(0, V0), (.5, V1)], V0), t.shade(.5, t.stripes(np.arctan2(t.y, t.x) * .05, .026, .3), V0), gold(t, t.band(t.z, .10, .03)))))

# ---------------------------------------------------------------- effects
HIT = 38
END = A(0, -3.3, 1.2); G_ = END * [1, 1, 0]
fx_cut(m, 'fx_cut0', A(0, -2.2, 1.45), unit(A(.10, -.12, 1)), A(0, -1, 0), 2.45, .72, 92, (P2, N3, N1))
fx_cut(m, 'fx_cut1', A(0, -2.1, 1.60), unit(A(-.35, -.2, 1)), A(0, -1, 0), 2.05, .30, 84, (N3, N2, N0), .85)
fx_mist(m, 'fx_burst', END, 1.4, 9, 4, (N1, N2, N3), .5, .5)
fx_drops(m, 'fx_drops', END, 14, 1.4, .08)
fx_ring(m, 'fx_ring', G_ + UP * .05, UP, 1.7, .28, (P1, V1), .8)
fx_mist(m, 'fx_fog', (0, .1, .14), 1.9, 9, 2, (N1, N2, N3), .5, .13)
fx_moon(m, 'fx_moon', A(0, 1.3, 2.7), A(0, -1, .1), 1.65, .72)
fx_moon(m, 'fx_ward', A(0, -1.55, 1.85), A(0, -1, .12), 1.35, .62)
fx_ring(m, 'fx_step', A(GP[0], GP[1], .04), UP, .75, .16, (P1, N2), .8)

# ---------------------------------------------------------------- moves
HS = 1.0


def P_(y=0, z=0, lean=0, turn_=0, side=0, chest=(0, 0, 0), head=(0, 0, 0), g=(0, 0, 0), gr=(0, 0, 0), hem=0, sq=1.0, hs=1.0, gs=1.0):
    """The body as before; g, gr: where the glaive goes from its place and how it turns."""
    return {'base': dict(loc=(0, y, z), rot=(lean, side, turn_), scale=(1 + .12 * (1 - sq), sq, 1 + .12 * (1 - sq))), 'waist': (lean * .4, 0, turn_ * .4), 'chest': chest, 'head': dict(rot=head, scale=hs),
            'hemb': (hem, 0, 0), 'hem.L': (hem * .6, 0, 0), 'hem.R': (hem * .6, 0, 0), 'hemf.L': (hem * .5, 0, 0), 'hemf.R': (hem * .5, 0, 0), 'glaive': dict(loc=g, rot=gr, scale=gs)}


REST = (.30, -.60, 1.72)


def arms(L, left, down=None):
    """The right hand holds the glaive where it is. left = {frame: (weight, x, y, z)}: weight 0, the hand is at x, y, z of the body's space; 1, it holds the shaft too, z = how far below
    (-) or above the right one."""
    x = sorted(left); T = np.stack([pchip(x, [left[k][i] for k in x], np.arange(L + 1)) for i in range(4)], 1)

    def grip(a, s, q, h):
        Q = a.d('glaive').to_quaternion(); C = Vector(a.at('glaive', GP + UP * h)); S_ = a.at('arm1' + s, SH * [q, 1, 1])
        v = Q.inverted() @ (C - S_); d = D_ * [q, 1, 1]; W = Q @ Quaternion((0, 0, 1), math.atan2(v.y, v.x) - math.atan2(d[1], d[0]))
        return C - W @ Vector((FC_ - WR) * [q, 1, 1]), W

    def live(a, f):
        for s, q in (('.R', -1), ('.L', 1)):
            pole = (q * .9, .6, -.5)
            if q < 0:
                p, W = grip(a, s, q, 0)
            else:
                w, *xyz = T[f]; hold_ = w > .5; k = float(np.clip(w, 0, 1))
                b0 = a.at('chest', A(*xyz) if not hold_ else A(*REST)); W0 = a.d('chest').to_quaternion() @ quat((0, 0, -118))
                if k > .001:
                    p1, W1 = grip(a, s, q, xyz[2] if hold_ else -.45); p, W = b0.lerp(p1, k), W0.slerp(W1, k)
                else:
                    p, W = b0, W0
            a.reach('arm1' + s, 'arm2' + s, 'hand' + s, p, pole, W)
            e, h = a.at('arm2' + s, EL * [q, 1, 1]), a.at('arm2' + s, WR * [q, 1, 1]); d = h - e; d0 = (WR - EL) * [q, 1, 1]
            y = math.atan2(d.y, d.x) - math.atan2(d0[1], d0[0]) if math.hypot(d.x, d.y) > .12 else Y_.get(s, 0)
            Y_[s] = y = Y_.get(s, y) + ((y - Y_.get(s, y) + pi) % (2 * pi) - pi); lift = math.asin(max(-1, min(1, d.z / d.length)))
            a.turn('slv1' + s, Quaternion((0, 0, 1), y) @ quat((0, -q * math.degrees(lift) * .25, 0)))
    return live


Y_ = {}
m.stance({})
SOFT = [dict(bones=['slv2' + s], w=.34, gain=.9, amp=2.5, phase=p, most=40) for s, p in (('.L', 0), ('.R', 1.1))]
SOFT += [dict(bones=[b], w=.40, gain=.8, amp=1.6, phase=i * .9, most=25) for i, b in enumerate(('hemb', 'hem.L', 'hem.R', 'hemf.L', 'hemf.R'))]
SOFT += [dict(bones=[b], w=.42, gain=.7, amp=2.2, phase=i * 1.2, most=22) for i, b in enumerate(('veil.L', 'veil.R', 'veilb'))] + [dict(bones=TS, w=.5, gain=.8, amp=4, phase=.4, most=45)]
F0 = (0, *REST)
S0 = lambda b=0.0: P_(0, .012 * b, -1.0 * b, 14, 0, (-3 - 1.5 * b, 0, 4), (-7 - b, 0, -8))
m.move('idle', 108, {0: S0(), 36: {**S0(.8), 'head': dict(rot=(-8, 0, -14), scale=1.0)}, 72: {**S0(1.2), 'head': dict(rot=(-7, 0, -4), scale=1.0)}, 108: S0()}, arms(108, {0: F0}), SOFT, loop=True, step=3)
# He lifts the glaive, lays it back, and reaps once.
SW = lambda y, yaw, dz=0: P_(y, -.04, 14, yaw * .35, 0, (6, 0, yaw * .20), (-10, 0, -yaw * .4), (.62 + .004 * yaw, y - .10, -.52 + dz), (84, 0, yaw), -12)
K = {0: S0(), 12: P_(.12, .0, -3, -14, 0, (-2, 0, -8), (2, 0, 10), (.10, .10, .26), (-8, 0, -14)), 22: P_(.20, .02, -5, -30, 0, (-4, 0, -16), (4, 0, 30), (.30, .30, .20), (52, 0, -112)), 30: P_(.18, .02, -5, -34, 0, (-4, 0, -18), (4, 0, 34), (.28, .32, .18), (56, 0, -120)),
     36: SW(-.95, -34), HIT + 1: SW(-1.10, 10), 43: SW(-1.15, 66, .04), 52: SW(-1.10, 76, .10), 66: P_(-.40, 0, 2, 10, 0, (0, 0, 2), (0, 0, -4), (.10, -.36, .16), (10, 0, 20)), 84: S0()}
show(K, 'fx_cut0', (34, .4, (0, .5, 0), (0, 0, -40)), (HIT + 1, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.06, (0, -.08, 0), (0, 0, 14)), (HIT + 13, 0, (0, -.2, 0), (0, 0, 24)))
show(K, 'fx_cut1', (36, .4, (0, .4, 0), (0, 0, -30)), (HIT + 3, 1.0), (HIT + 9, 1.05, (0, 0, 0), (0, 0, 16)), (HIT + 15, 0, (0, 0, 0), (0, 0, 26)))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0, (0, 0, 0), (0, 0, 30)), (HIT + 17, 1.12, (0, 0, .15), (0, 0, 65)), (HIT + 23, 0, (0, 0, .3), (0, 0, 85)))
show(K, 'fx_drops', (HIT, .2), (HIT + 7, 1.0), (HIT + 13, 1.1, (0, 0, -.35)), (HIT + 17, 0, (0, 0, -.7))); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 9, 1.05), (HIT + 14, 1.2), (HIT + 17, 0))
m.move('attack', 84, K, arms(84, {0: F0, 10: F0, 20: (1, 0, 0, -.42), 54: (1, 0, 0, -.42), 70: F0, 84: F0}), SOFT, hit=HIT)
# He sets the glaive across before himself; the moon stands in front of it.
G = lambda y=.05, b=0: P_(y, -.05, 4 + b, 0, 0, (4, 0, 0), (6, 0, 0), (.72, y - .28, .02), (0, 58, 0), -4)
K = {0: S0(), 6: P_(.02, .04, -3, 8, 0, (-2, 0, 0), (-2, 0, -4), (.10, 0, .14), (0, 6, 0)), 14: G(), 27: G(), 31: G(.24, 5), 39: G(), 48: G(), 70: S0()}
show(K, 'fx_ward', (11, .3, (0, .3, 0)), (18, 1.0), (28, .97), (32, 1.10), (39, 1.0), (48, 1.0), (56, 0)); show(K, 'fx_fog', (8, .3), (17, 1.0, (0, 0, 0), (0, 0, 30)), (48, 1.05, (0, 0, 0), (0, 0, 90)), (60, 0, (0, 0, 0), (0, 0, 110)))
m.move('defend', 70, K, arms(70, {0: F0, 5: F0, 14: (1, 0, 0, -.62), 48: (1, 0, 0, -.62), 62: F0, 70: F0}), SOFT, guard=(14, 49))


# Arrival: the hat lies on the robe on the ground like something left behind; the night fills it, he stands, and sets the glaive down once.
def low(h, g_=0.0, **kw):
    return P_(z=-.92 * (1 - h), sq=h, gs=max(g_, .02), g=(0, 0, kw.pop('gz', 0)), **kw)


K = {0: low(.10), 14: low(.10), 30: low(1.05, .4, turn_=8), 38: low(.99, 1.0, turn_=12, gz=.34, chest=(-3, 0, 4), head=(-4, 0, -8)), 45: low(1.0, 1.0, turn_=14, gz=.36, chest=(-3, 0, 4), head=(-3, 0, -8)), 49: low(1.0, 1.0, turn_=14, gz=0, lean=2, chest=(2, 0, 4), head=(4, 0, -8)), 60: low(1.0, 1.0, turn_=14, chest=(-1, 0, 4), head=(0, 0, -8)), 78: S0()}
show(K, 'fx_moon', (4, .4, (0, 0, -1.6)), (22, 1.0, (0, 0, -.7)), (42, 1.03), (56, .95, (0, 0, .1)), (66, 0, (0, .2, .2)))
show(K, 'fx_fog', (1, .4), (16, 1.0, (0, 0, 0), (0, 0, 30)), (38, 1.15, (0, 0, 0), (0, 0, 70)), (56, 0, (0, 0, .1), (0, 0, 105))); show(K, 'fx_step', (48, .2), (55, 1.3), (60, 1.9), (64, 0))
m.move('summon', 78, K, arms(78, {0: F0}), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-4, zoom=1.0), ao_tint='#2a2850', soft=1)
