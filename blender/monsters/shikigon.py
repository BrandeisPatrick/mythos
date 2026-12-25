"""Shikigon, Night of a Hundred Faces: the robe that Shizuren and Onibara wear together. A giant festival robe with nobody in it, only night and sleeping faces; a rope
with seven masks stands behind it like an arch. In its collar hangs the calm mask of the lady, which splits down the middle, and behind it is the ogre (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('shikigon', 'Shikigon, Night of a Hundred Faces', attribute='DARK', type='Fiend', level=8, atk=2900, defense=2200, range='melee', reach=3.7, role='fusion', accent='#ffd27a',
          lore='Once a year the festival robe is hung out to air, and once a year it comes back heavier. Ninety-nine of the faces inside are asleep. The hundredth keeps the lady\'s face before its own, out of politeness.')
m.budget = 58000
ZS = 2.62                                                                    # height of the shoulders
m.bone('base', (0, .05, 1.0), (0, .05, 1.35), 'root'); m.bone('waist', (0, .05, 1.35), (0, .03, 1.95), 'base'); m.bone('chest', (0, .03, 1.95), (0, .0, ZS), 'waist')
for n, x, y in (('hem.L', .50, -.10), ('hemb', 0, .45), ('hemf.L', .22, -.42)):
    m.bone(n, (x, y, 1.12), (x * 1.5, y * 1.6, .30), 'base')
SH, EL, WR = A(.46, .0, ZS + .02), A(1.08, -.03, ZS - .02), A(1.70, -.08, ZS - .10)
m.bone('arm1.L', SH, EL, 'chest'); m.bone('arm2.L', EL, WR, 'arm1.L'); m.bone('hand.L', WR, WR + A(.2, -.05, -.05), 'arm2.L')
m.bone('slv1.L', (1.36, -.05, ZS - .42), (1.36, -.05, ZS - .85), 'arm2.L'); m.bone('slv2.L', (1.36, -.05, ZS - .85), (1.36, -.05, ZS - 1.45), 'slv1.L')
U = .56; HC = A(0, -.12, ZS + .44)
m.bone('head', (0, 0, ZS + .08), (0, 0, ZS + .4), 'chest')
FH = HC + A(.50 * U, -.16 * U, 0)
m.bone('face.L', FH, FH + UP * .2, 'head')
RC, RR = A(0, .40, ZS + .16), 1.10
m.bone('ring', RC, RC + UP * .4, 'chest')
AN = [0, 34, -34, 68, -68, 102, -102]
for i, a in enumerate(AN):
    p = RC + RR * A(sin(math.radians(a)), 0, cos(math.radians(a))) + A(0, -.10, 0)
    m.bone(f'mk{i}', p + UP * .16, p, 'ring')
IN_ = [A(.02, -.36, 1.98), A(-.10, -.50, .98), A(.13, -.58, .55)]
for i, p in enumerate(IN_):
    m.bone(f'in{i}', p, p + UP * .15, 'chest' if i == 0 else 'base')
m.mirror_bones()


# ---------------------------------------------------------------- the masks
MW, MH = .185, .235


def face(kind):
    """Asleep, all of them but one: closed eyes are one stroke of the brush."""
    def fn(t):
        x, z, y = t.x / MW, t.z / MH, t.y; a = np.abs(x); f = t.soft(-y - .004)
        S = lambda pts, w, dry=.2, seed=0: stroke(t, pts, w, (a, z, f), seed=seed, dry=dry)       # in units of the mask, both halves alike
        lid = lambda up=1, w=.10: S([(.20, .10), (.42, .10 - .13 * up), (.68, .12)], w, .1)
        if kind == 'lady':
            wash(t, z, [(-1, P1), (0, P2)], V0, .4); t.paint(INK, lid()); t.paint(N1, S([(.28, .52), (.55, .56)], .16, .5)); t.paint(V1, t.soft((.17 * (1 - (a / .30) ** 2) - np.abs(z + .48)) * MH) * (a < .3) * f)
            t.paint(INK, t.soft((z - .74 + .22 * a) * MH))
        elif kind == 'fox':
            wash(t, z, [(-1, P0), (0, P2)], V0, .4); t.paint(V1, S([(.18, .22), (.45, .34), (.80, .62)], .22)); t.paint(INK, S([(.22, .08), (.46, .10), (.76, .34)], .10))
            for q in (-.12, -.32):
                t.paint(V1, S([(.42, q), (.85, q + .12)], .08, .5))
            t.paint(INK, t.soft((.15 - np.hypot(x, (z + .40) * 1.3)) * MW) * f); t.paint(V1, t.soft((z - .92) * MH) * (a < .72))
        elif kind == 'oni':
            wash(t, z, [(-1, V0), (0, V1), (1, V2)], V0, .5); t.paint(INK, S([(.08, .34), (.40, .44), (.80, .72)], .20))
            d = np.hypot((a - .42) / 1.2, z - .10); t.paint(INK, t.soft((.27 - d) * MW) * f); t.paint('#ffd070', t.soft((.19 - d) * MW) * f); t.paint(INK, t.soft((.05 - np.abs(a - .42)) * MW) * (d < .19) * f)
            h = .20 * np.sqrt(np.clip(1 - (a / .66) ** 2, 0, 1)); yc = -.50 + .22 * a ** 2
            t.paint(INK, t.soft((h + .06 - np.abs(z - yc)) * MH) * f * (a < .72)); t.paint(P1, t.soft((h - np.abs(z - yc)) * MH) * f)
            t.paint(INK, t.soft((.03 - np.abs(((a / .22) % 1) - .5) * .22) * MW) * (np.abs(z - yc) < h) * f)
        elif kind == 'crow':
            wash(t, z, [(-1, N0), (.6, N2)], INK, .4); t.paint(P1, t.soft((.34 - np.hypot(a - .46, (z - .10) * 1.1)) * MW) * f); t.paint(INK, S([(.22, .14), (.46, .02), (.70, .14)], .10)); t.paint(V1, t.soft((.40 - a - .5 * np.abs(z + .15)) * MW) * (y < -.09))
            t.paint(V1, S([(.0, .86), (.0, .50)], .16))
        else:                                                                # the old man who laughs in his sleep
            wash(t, z, [(-1, P0), (.4, '#e0c394')], V0, .5); t.paint(INK, S([(.18, .06), (.44, .22), (.72, .04)], .10, .1)); t.paint(P2, S([(.18, .46), (.70, .40)], .22, .5))
            t.paint(V0, t.soft((.30 - np.hypot(a * .55, (z + .40))) * MH) * (z < -.38) * f); t.paint(INK, t.band(np.hypot(a * .55, z + .40), .30, .05) * MH * 0 + S([(.0, -.38), (.55, -.34)], .07, .1))
            for q in (.66, .80):
                t.paint(V0, S([(.0, q), (.40, q + .03)], .05, .5))
        gold(t, t.band(y, .012, .014))
    return fn


def mask(kind, s=1.0):
    """One closed form of about four hundred triangles, back flat, front towards -Y."""
    g = ball((MW, .125, MH), 20, 12); v = g.v; f = v[:, 1] < 0
    v[:, 1] = np.where(f, v[:, 1], v[:, 1] * .18)
    x, z = v[:, 0] / MW, v[:, 2] / MH
    v[:, 0] *= np.interp(z, [-1, -.5, .2, 1], [.70, .82, 1.0, 1.0])
    k = {'lady': .035, 'fox': .13, 'oni': .06, 'crow': .20, 'old': .06}[kind]; w = {'fox': .30, 'crow': .22}.get(kind, .16); c = {'fox': -.36, 'crow': -.15}.get(kind, -.05)
    v[:, 1] -= f * k * np.exp(-(x / w) ** 2 - ((z - c) / (w * 1.5)) ** 2)
    g.p0 = v.copy()
    for q in (1, -1):
        if kind == 'fox':
            e = tube([A(q * .10, .01, .15), A(q * .14, .0, .28), A(q * .165, .0, .40)], [(.062, .028), (.045, .02), (.004, .002)], 8, 2, sharp=180); e.p0 = e.v.copy(); g = g + e
        if kind == 'oni':
            e = tube([A(q * .08, -.05, .17), A(q * .14, -.07, .29), A(q * .12, -.13, .40)], [.036, .026, 0], 8, 3, sharp=180); e.p0 = e.v.copy(); g = g + e
    g.sharp = 180; p0 = g.p0 if len(g.p0) == len(g.v) else g.v.copy(); g.v = g.v * s; g.p0 = p0
    return g.use('bone').brush(face(kind))


KINDS = ['crow', 'fox', 'old', 'lady', 'oni', 'old', 'fox']


def oni(t):
    x, z = np.abs(t.wx) / U, (t.wz - HC[2]) / U
    y = (t.wy - HC[1]) / U
    wash(t, z, [(-.6, V0), (-.1, V1), (.5, '#e8503a')], V0, .75)
    fr = smoothstep(-t.n[:, 1], -.1, .2)
    s = lambda p, w, sd=0, dry=.35: stroke(t, [(a_ * U, b_ * U) for a_, b_ in p], w * U, (np.abs(t.wx), t.wz - HC[2], fr), seed=sd, dry=dry)
    d = np.hypot((x - .205) / 1.25, z - .075)
    t.paint(INK, t.soft((.125 - d) * U) * fr)
    t.paint(INK, s([(.03, .16), (.16, .235), (.32, .30), (.44, .42)], .115, 1))                              # brows like flames
    gold(t, s([(.05, .235), (.17, .315), (.31, .385), (.41, .50)], .040, 2) * .9)
    for i in range(3):
        t.paint(V0, s([(.0, .33 + .075 * i), (.10, .36 + .075 * i), (.20, .43 + .06 * i)], .030, 5 + i, .5))
    t.paint(V0, s([(.10, -.06), (.22, -.12), (.33, -.26), (.31, -.42)], .040, 8, .3)).paint(V0, s([(.36, -.02), (.43, -.14), (.42, -.30)], .030, 9, .4))
    yc = -.285 + .30 * x ** 2                                                # the grin: a band of teeth between lips of ink
    h = .098 * np.sqrt(np.clip(1 - (x / .335) ** 2, 0, 1))
    mth = t.soft((h - np.abs(z - yc)) * U) * fr
    t.paint(INK, t.soft((h + .030 - np.abs(z - yc)) * U) * fr * (x < .37)).paint(P1, mth).raise_(.010, mth)
    t.paint(INK, mth * np.clip(t.band((z - yc) * U, 0, .012) + t.soft(.0065 - np.abs(((x + .035) / .078) % 1 - .5) * .078 * U + 0, .003) * 0 + t.soft(.0065 - (.5 - np.abs(((x + .039) / .078) % 1 - .5)) * .078 * U, .003), 0, 1))
    t.light(.22, s([(.08, .02), (.05, -.10)], .05, 3), V2)


def horn(t):
    v = t.z / t.z.max()
    wash(t, v, [(0, INK), (.16, N0), (.24, P0), (.55, P1), (.85, P2)], V0, .4)
    t.paint(V1, t.soft((v - .86) * .5))
    for a in (.17, .23):
        gold(t, t.band(v, a, .022))
    t.paint(V1, t.band(v, .20, .035))


def manep(t):
    a, h = t.x, t.z
    x = a * .55
    wash(t, h, [(0, P1), (.35, P2), (.85, P1), (1.25, P0)], N2, .55)
    n = t.noise(.045, 3, 2, on=(x, 0 * x, h), stretch=(1, 1, 12))
    f = np.abs(((a * NL / (2 * pi)) % 1) - .5) * 2
    t.shade(.55, smoothstep(f, .80, 1.0), N2).raise_(.016, (1 - f ** 2) * smoothstep(h, .15, .4))
    t.shade(.30, smoothstep(n, .30, .75) * smoothstep(h, .2, .5), N2)
    t.paint(N2, t.soft(h - np.quantile(h, .97) * .97 - .05 * n) * .8)
    t.paint(N0, (t.y > .5) * 1.0)




# ---------------------------------------------------------------- the robe
QZ = [0, .05, .14, .30, .46, .60, .80, 1.0]
prof = lambda q: [np.interp(q, QZ, c) for c in ([ZS + .16, ZS + .09, ZS - .10, 2.05, 1.62, 1.25, .62, .07], [.20, .40, .56, .54, .47, .56, .78, 1.00], [.17, .24, .31, .36, .35, .44, .62, .86], [.06, .04, .02, .02, .05, .08, .14, .22], [.75, .62, .52, .36, .13, .34, .52, .60])]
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
    wash(t, q, [(0, N2), (.3, N1), (.65, N1), (1, N0)], INK, .5)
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


def night(t):
    """What fills the robe: the dark, and faces in it, row over row, all asleep."""
    z = t.wz; u = turn(t, .40)
    t.paint(t.ramp(z, [(.2, '#080818'), (1.2, INK), (2.6, N0)]))
    W_, H_ = .215, .25; k = np.floor(z / H_); x = u / W_ + .5 * (k % 2); c = np.floor(x + .5); h = brush_hash(c.astype(np.int32), k.astype(np.int32), k.astype(np.int32) * 0, 4)
    x = (x - c) * W_ + (h - .5) * .03; y = (z / H_ - k - .5) * H_; s = .62 + .38 * h
    d = np.hypot(x / .068, y / .092) / s
    on = t.soft((1 - d) * .07 * s); t.paint(t.ramp(h, [(0, N3), (.5, P0), (1, P1)]), on * .92); t.shade(.4, on * smoothstep(d, .5, 1), N0)
    ax = np.abs(x) / s
    t.paint(INK, on * t.soft(.0055 - np.abs(y / s - .012 + 2.2 * ((ax - .030) ** 2) * 4)) * (np.abs(ax - .030) < .019)); t.paint(V1, on * t.soft(.012 - np.hypot(x / s, (y / s + .046) * 1.4)))


m.add(turned([(0, .16), (.24, .16), (.40, .45), (.42, 1.1), (.33, 1.6), (.37, 2.05), (.30, ZS - .05), (.15, ZS + .20), (0, ZS + .20)], 30, 2, 'cloth').scale(.96, .72, 1).move(0, .0, 0).brush(night), 'waist')
for i, p in enumerate(IN_):
    m.add(mask(('fox', 'lady', 'oni')[i] if i < 2 else 'old', (.62, .95, .95)[i]).rot(0, (6, -8, 10)[i], 0).move(*p), f'in{i}')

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
    wash(t, z, [(.95, N0), (1.7, N1), (2.7, N2)], INK, .5); brocade(t, x, z, .15, out * 1.0, N3, .16)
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

# ---------------------------------------------------------------- the hands: pale, long, too large
D_ = unit(A(.86, -.30, -.42)); E1 = unit(np.cross(D_, UP)); E2 = np.cross(E1, D_)
fs = [tube([WR - D_ * .22, WR + D_ * .02], [.060, .066], 12, 2), ball((.15, .15, .065), 16, 10).aim(WR + D_ * .13, E2, D_)]
TIPS = []
for k, (s, L) in enumerate(((-1.05, .36), (-.38, .47), (.32, .50), (.98, .42), (1.9, .30))):
    p0 = WR + D_ * (.22 if k < 4 else .08) + E1 * s * (.085 if k < 4 else .055); d = unit(D_ + E1 * s * (.16 if k < 4 else .55))
    P = [p0 - d * .06, p0 + d * L * .40 + E2 * .05, p0 + d * L * .75 + E2 * .01, p0 + d * L - E2 * .11]
    fs.append(tube(P, [.044, .040, .033, .006], 10, 4)); TIPS.append(P[-1])


def handp(t):
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1); l = (p - WR) @ D_
    wash(t, l, [(-.2, N1), (.05, P0), (.3, P1), (.6, P2)], V0, .6)
    d = np.min([np.linalg.norm(p - q, axis=1) for q in TIPS], 0); t.paint(V1, t.soft(.125 - d)); gold(t, t.band(d, .130, .010))
    t.shade(.30, t.band(d, .27, .015, .012) + t.band(d, .20, .010, .01), V0)


g = fuse(fs, .017, 3, 2400); g.sharp = 180
m.add(g.use('skin').brush(handp), 'hand.L', mirror=True)

# ---------------------------------------------------------------- the arch of masks
b = np.radians(np.linspace(-124, 124, 60)); P = RC + RR * np.stack([sin(b), 0 * b, cos(b)], 1)
m.add(tube(P, np.interp(np.linspace(0, 1, 60), [0, .04, .96, 1], [.02, .052, .052, .02]), 10, 1, sharp=180).use('cloth').brush(lambda t: rope(t, V0, V1, .22, line=INK)), 'ring')
for i, a in enumerate(AN):
    p = m.bones[f'mk{i}'][1]
    m.add(mask(KINDS[i], 1.0 if i else 1.08).rot(0, a * .30, 0).move(*p), f'mk{i}')
SD = []
for i, a in enumerate((17, -17, 51, -51, 85, -85)):
    p = RC + RR * A(sin(math.radians(a)), 0, cos(math.radians(a))); n = m.bone(f'sd{i}', p, p - UP * .3, 'ring'); SD.append(n)
    m.add(shide(.085 * (1 if a > 0 else -1), .36).move(*(p - A(0, .02, .03))), n)

# ---------------------------------------------------------------- the ogre in the collar
V = lambda x, y, z: HC + A(x, y, z) * U
parts = [ball((.445 * U, .43 * U, .50 * U), 28, 18).move(*V(0, -.02, .02)), ball((.36 * U, .30 * U, .22 * U), 22, 12).move(*V(0, -.24, -.33)), ball((.115 * U, .14 * U, .10 * U), 16, 10).move(*V(0, -.50, -.05)),
         tube([V(0, -.44, .10), V(0, -.50, -.03)], [.075 * U, .095 * U], 12, 3), ball((.09 * U, .10 * U, .07 * U), 12, 8).move(*V(0, -.52, -.45))]
for q in (1, -1):
    parts += [tube([V(q * .04, -.46, .17), V(q * .20, -.44, .235), V(q * .36, -.30, .32), V(q * .43, -.12, .42)], [.075 * U, .095 * U, .085 * U, .04 * U], 14, 4), ball((.13 * U, .11 * U, .09 * U), 14, 9).move(*V(q * .29, -.33, -.10)),
              ball((.085 * U, .08 * U, .06 * U), 12, 8).move(*V(q * .10, -.49, -.09))]
mk = fuse(parts, .036 * U, 4, 3600); mk.p0 = mk.v.copy()
m.add(mk.use('bone').brush(oni), 'head')
for q in (1, -1):
    m.add(eye(.088 * U, .17, iris=.92).rot(0, 0, q * 22).rot(0, -q * 14, 0).move(*V(q * .205, -.375, .075)), 'head')
    HN = spline(np.array([V(q * .24, -.20, .40), V(q * .46, -.16, .70), V(q * .60, -.20, 1.06), V(q * .55, -.40, 1.46), V(q * .42, -.62, 1.70)]), 5)
    m.add(tube(HN, list(.135 * U * np.interp(np.linspace(0, 1, len(HN)), [0, .15, .6, 1], [.95, 1, .62, 0])), 16, 1, sharp=180).use('bone').brush(horn), 'head')
tk = [tube([V(q * x, y, z), V(q * x * 1.10, y - .10, z + dz * .5), V(q * x * 1.06, y - .11, z + dz)], [.044 * U, .034 * U, 0], 10, 4, sharp=180) for q in (1, -1) for x, y, z, dz in ((.255, -.40, -.36, .30), (.135, -.475, -.24, -.17))]
g = tk[0]
for h in tk[1:]:
    g = g + h
m.add(g.use('bone').paint(P2), 'head')
NL, na, nr = 15, 90, 12
a = np.linspace(-pi, pi, na, endpoint=False); aa = np.abs(a)
e_end = .92 - .86 * smoothstep(aa, 1.0, 1.45)
fall = np.interp(aa, [0, 1.1, 1.5, 2.1, pi], [.0, .04, .9, 1.30, 1.50]) * U
lk = np.abs(sin(a * NL / 2)) ** .7                                           # 1 in the middle of a lock
R0 = .52 * U
MB = m.chain('mane', [V(0, .46, .05), V(0, .82, -.55), V(0, 1.02, -1.35)], 'head')



def mane_pt(o):
    P, D = np.zeros((nr, na, 3)), np.zeros((nr, na))
    for j in range(na):
        arc_ = R0 * (pi / 2 - e_end[j]); tot = arc_ + fall[j] * (.80 + .20 * lk[j])
        for i, q in enumerate(np.linspace(0, 1, nr)):
            s = q * tot; el = pi / 2 - min(s, arc_) / R0; dn = max(s - arc_, 0)
            puff = 1 + .13 * lk[j] * smoothstep(s, .1 * U, .7 * U)
            r = (R0 * max(cos(el), .02) - o * (s > .1 * U)) * puff + .42 * U * (1 - np.exp(-dn / (.55 * U)))
            P[i, j] = HC + A(r * sin(a[j]) * 1.04, -r * cos(a[j]) * 1.02 + .06 * U, .05 * U + (R0 * 1.06 - o) * sin(el) - dn * .92 + .05 * U * lk[j])
            D[i, j] = s
    return P, D


p0_, dep = mane_pt(0); p1_, _ = mane_pt(.045 * U)
g = sheet(p0_, p1_, True, mat='hair')
g.p0 = np.vstack([np.stack([np.tile(a, nr), np.full(nr * na, float(k)), dep.ravel()], 1) for k in (0, 1)])
hd = np.tile(np.maximum(dep - (R0 * (pi / 2 - e_end))[None], 0).ravel(), 2) / U
bk = smoothstep(np.tile(np.tile(aa, nr), 2), 1.2, 2.3)
k1, k2 = smoothstep(hd, .15, .7) * bk, smoothstep(hd, .75, 1.35) * bk
g.w = ('map', {'head': 1 - k1, MB[0]: k1 - k2 * k1, MB[1]: k1 * k2}, 0)
m.add(g.brush(manep))



# ---- the lady's face before it, in two halves that open like doors
def lady_pts(o):
    zz = np.linspace(-.66, .43, 15); a = np.linspace(0, 1.30, 15); R = []
    for z in zz:
        k = np.sqrt(np.clip(1 - (np.abs(z + .02) / (.74 if z < 0 else .80)) ** 2.3, 0, 1)); nose = .11 * np.exp(-(a / .10) ** 2) * np.exp(-((z + .06) / .13) ** 2)
        R.append(np.stack([(.56 * k - o) * sin(a), -((.70 * k + nose) - o) * cos(a) - .04, 0 * a + z], 1) * U)
    return np.array(R)


def ladyp(t):
    x, z = np.abs(t.x) / U, t.z / U; out = inner_l(t)
    wash(t, z, [(-.7, P1), (0, P2), (.5, P1)], V0, .4)
    S = lambda p, w, sd=0, dry=.2: stroke(t, [(a_ * U, b_ * U) for a_, b_ in p], w * U, (x * U, z * U, out), seed=sd, dry=dry)
    t.paint(INK, S([(.09, .03), (.21, -.035), (.36, .045)], .050, 1, .1)); t.paint(INK, S([(.32, .03), (.42, .09)], .022, 2)); t.paint(V1, S([(.36, .10), (.44, .18)], .06, 6, .6))
    t.paint(N1, S([(.11, .285), (.25, .315)], .085, 3, .6))
    t.paint(V1, t.soft((.050 * np.clip(1 - (x / .115) ** 2, 0, 1) + .012 * (x > .03) * (x < .09) - np.abs(z + .345)) * U) * (x < .115) * out)
    t.paint(INK, t.soft(.006 * U - np.abs(z + .345) * U) * (x < .13) * out)
    gold(t, t.soft((.016 - x) * U) * out)                                    # the seam, mended with gold
    gold(t, S([(.0, .16), (.10, .13), (.13, .20), (.30, .17)], .013, 4, .05) * (t.wx > 0)); gold(t, S([(.0, -.18), (.14, -.24), (.20, -.20), (.34, -.34)], .013, 5, .05) * (t.wx < 0))
    t.paint(V0, 1.0 - out)


inner_l = lambda t: (t.x < 5) * 1.0
a_, b_ = lady_pts(0), lady_pts(.05)
g = sheet(a_, b_); k = len(g.v) // 2; g.p0 = g.v.copy(); g.p0[k:, 0] += 10; g.sharp = 180
m.add(g.use('bone').move(*HC).brush(ladyp), 'face.L', mirror=True)

# ---------------------------------------------------------------- effects
HIT = 38
END = A(0, -3.3, 1.2); G_ = END * [1, 1, 0]
for i, (x, r_) in enumerate(((.55, 24), (-.55, -24), (0, 84))):
    fx_cut(m, f'fx_cut{i}', A(x, -2.75 - .1 * i, 1.7), unit(A(-x * .3, 1, .25)), A(sin(math.radians(r_)), 0, cos(math.radians(r_))), 1.45, .46)
fx_mist(m, 'fx_burst', END, 1.4, 9, 4, (N1, N2, N3), .5, .5)
fx_drops(m, 'fx_drops', END, 14, 1.4, .08)
fx_ring(m, 'fx_ring', G_ + UP * .05, UP, 1.7, .28, (P1, V1), .8)
fx_mist(m, 'fx_fog', (0, .1, .14), 1.9, 9, 2, (N1, N2, N3), .5, .13)
fx_moon(m, 'fx_moon', A(0, 1.3, 2.7), A(0, -1, .1), 1.65, .72)
fx_ring(m, 'fx_ward', (0, -1.45, 1.75), A(0, -1, .12), 1.55, .26, (P1, V1), .75)


# ---------------------------------------------------------------- moves
def P_(aL=(6, 10, 0), aR=(14, 10, 0), fL=(-4, 14, 0), fR=(6, 16, 0), hand=0, open_=0, y=0, z=0, lean=0, turn_=0, side=0, chest=0, head=(0, 0, 0), ring=0, rs=1.0, hem=0, sq=1.0, hang=.75):
    """a = (lift, forward, twist) of the upper arm, f of the lower one; open_: how far the lady's face stands open."""
    P = {'base': dict(loc=(0, y, z), rot=(lean, side, turn_), scale=(1, 1, 1)), 'waist': (lean * .4, 0, turn_ * .3), 'chest': (chest, 0, 0), 'head': dict(rot=head, scale=HS), 'ring': dict(rot=(-lean * .8, ring, 0), scale=rs),
         'hemb': (hem, 0, 0), 'hem.L': (hem * .6, 0, 0), 'hem.R': (hem * .6, 0, 0), 'hemf.L': (hem * .5, 0, 0), 'hemf.R': (hem * .5, 0, 0), 'face.L': (0, 0, open_), 'face.R': (0, 0, -open_)}
    for s, q, a, f in (('.L', 1, aL, fL), ('.R', -1, aR, fR)):
        P['arm1' + s] = (a[2], -q * a[0], -q * a[1]); P['arm2' + s] = (f[2], -q * f[0], -q * f[1]); P['hand' + s] = (hand, 0, 0)
        P['slv1' + s] = (-(a[2] + f[2]) * hang, q * (a[0] + f[0]) * hang, 0)
    return P


HS = 1.16
m.stance(P_())
SOFT = [dict(bones=['slv1' + s, 'slv2' + s], w=.34, gain=.9, amp=2.5, phase=p, most=45) for s, p in (('.L', 0), ('.R', 1.1))]
SOFT += [dict(bones=[b], w=.40, gain=.8, amp=1.6, phase=i * .9, most=25) for i, b in enumerate(('hemb', 'hem.L', 'hem.R', 'hemf.L', 'hemf.R'))]
SOFT += [dict(bones=[f'mk{i}'], w=.45, gain=.6, amp=3, phase=i * .8, most=25) for i in range(7)] + [dict(bones=[n], w=.5, gain=.8, amp=5, phase=i * 1.1, most=45) for i, n in enumerate(SD)] + [dict(bones=MB, w=.42, gain=.7, amp=1.8, phase=.6, most=30)]
SOFT += [dict(bones=[f'in{i}'], w=.4, gain=.5, amp=4, phase=i * 2, most=20) for i in range(3)]
K = {0: P_(), 32: P_((12, 12, 0), (8, 10, 0), z=.05, side=1.2, head=(0, 0, 5)), 62: P_((8, 8, 0), (16, 8, 0), z=.07, open_=0, head=(3, 0, 0)), 72: P_((7, 6, 0), (18, 6, 0), z=.06, open_=26, head=(-4, 0, 0)), 82: P_((7, 6, 0), (18, 6, 0), z=.05, open_=26, head=(-4, 0, 0)), 90: P_((6, 9, 0), (15, 9, 0), z=.03), 108: P_()}
m.move('idle', 108, K, None, SOFT, loop=True, step=3)
UPA = lambda b=0: P_((34 + b, -14, 0), (34 + b, -14, 0), (30, -4, 0), (30, -4, 0), -20, 100, .20, .22, -9, 0, 0, -6, (-6, 0, 0), 22 + b, 1.06, 6)
HITP = lambda y=-1.30, b=0: P_((-26 - b, 74, 0), (-26 - b, 74, 0), (-18, 14, 0), (-18, 14, 0), 30, 118, y, .02, 17, 0, 0, 10, (-16, 0, 0), -14, 1.0, -16)
K = {0: P_(), 12: P_((-26, 40, 0), (-26, 40, 0), (-26, 40, 0), (-26, 40, 0), 10, 0, .10, -.06, 8, chest=8, head=(12, 0, 0), ring=-20), 24: UPA(), 32: UPA(5), HIT: HITP(), 44: HITP(-1.34, 4), 54: HITP(-1.25, 8), 68: P_(y=-.35, open_=40, lean=3), 84: P_()}
for i in range(3):
    show(K, f'fx_cut{i}', (HIT - 3 + 2 * i, .35, (0, .6, .4)), (HIT + 1 + 2 * i, 1.0), (HIT + 6 + 2 * i, 1.06, (0, -.08, -.05)), (HIT + 11 + 2 * i, 0, (0, -.2, -.1)))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0, (0, 0, 0), (0, 0, 30)), (HIT + 17, 1.12, (0, 0, .15), (0, 0, 65)), (HIT + 23, 0, (0, 0, .3), (0, 0, 85)))
show(K, 'fx_drops', (HIT, .2), (HIT + 7, 1.0), (HIT + 13, 1.1, (0, 0, -.35)), (HIT + 17, 0, (0, 0, -.7))); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 9, 1.05), (HIT + 14, 1.2), (HIT + 17, 0))
show(K, 'fx_moon', (16, .5, (0, 0, -.4)), (26, 1.0), (33, 1.03), (38, 0))
m.move('attack', 84, K, None, SOFT, hit=HIT)
# Both sleeves are drawn before the face, one over the other.
G = lambda y=.05, b=0: P_((14, 62, 0), (8, 70, 0), (24, 44, 0), (22, 52, 0), 0, 0, y, -.05, 3 + b, chest=5, head=(8, 0, 0), ring=0, rs=.94, hem=-4)
K = {0: P_(), 6: P_((6, -6, 0), (6, -6, 0), z=.05, lean=-3), 14: G(), 27: G(), 31: G(.25, 5), 39: G(), 48: G(), 70: P_()}
show(K, 'fx_ward', (11, .3), (18, 1.0), (28, .97), (32, 1.10), (39, 1.0), (48, 1.0), (56, 0)); show(K, 'fx_fog', (8, .3), (17, 1.0, (0, 0, 0), (0, 0, 30)), (48, 1.05, (0, 0, 0), (0, 0, 90)), (60, 0, (0, 0, 0), (0, 0, 110)))
m.move('defend', 70, K, None, SOFT, guard=(14, 49))


# Arrival: an empty robe lies on the ground; the night fills it from below, the arch of masks comes up behind, the face opens once.
def flat_(h, r=.05, **kw):
    P = P_(**{**dict(aL=(-6, -10, 0), aR=(-6, -10, 0), fL=(-4, 0, 0), fR=(-4, 0, 0), z=-.90 * (1 - h), rs=r), **kw}); P['base']['scale'] = (1, h, 1) if False else (1 + .12 * (1 - h), h, 1 + .12 * (1 - h)); return P


K = {0: flat_(.06), 14: flat_(.06), 32: flat_(1.06, .30, aL=(26, 0, 0), aR=(26, 0, 0), fL=(16, 0, 0), fR=(16, 0, 0)), 42: flat_(.98, 1.12, aL=(12, -4, 0), aR=(12, -4, 0), open_=104, ring=-34, head=(-8, 0, 0)), 54: flat_(1.0, 1.0, aL=(4, 0, 0), aR=(4, 0, 0), open_=100, ring=0, head=(-6, 0, 0)), 62: flat_(1.0, 1.0, open_=0, aL=(2, 4, 0), aR=(6, 4, 0)), 78: {**P_()}}
show(K, 'fx_moon', (4, .4, (0, 0, -1.6)), (22, 1.0, (0, 0, -.7)), (42, 1.03), (54, .95, (0, 0, .1)), (64, 0, (0, .2, .2)))
show(K, 'fx_fog', (1, .4), (16, 1.0, (0, 0, 0), (0, 0, 30)), (38, 1.15, (0, 0, 0), (0, 0, 70)), (56, 0, (0, 0, .1), (0, 0, 105)))
m.move('summon', 78, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=48, yaw=20, pitch=4, zoom=1.0), ao_tint='#2a2850', soft=1)
