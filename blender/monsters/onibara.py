"""Onibara, Masked Shogun: an ogre lord. A mask of red lacquer with horns, a white mane, armour of lacquer and silk cord, and over it a war coat with one great
picture on its back; in his fist a club in which the fire never went out. Few forms, everything on them painted (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Person('onibara', 'Onibara, Masked Shogun', H=3.36, build=dict(mix=1.18, wide=1.42, legs=.86, jaw=1.0, heads=6.0, arm=1.18), attribute='FIRE', type='Fiend', level=8, atk=3000, defense=2300,
           range='melee', reach=4.4, role='ace', accent='#ff4a2a',
           lore='Nine provinces sent him their best swordsmen, and he sent back nine boxes of folded armour. It is said that he smiles beneath the mask as well, but nobody has been asked to confirm it.')
m.budget = 70000
U, HC = m.U, m.HC
SKIN, CUI, TAS, TRO, GRE, ARM = '#ff0010', '#00ff10', '#0010ff', '#ffff00', '#00ffff', '#ff00ff'
m.hands(left=170, right=215)
g_, ax, pn = m.grip[-1]
m.grip[-1] = (g_ + np.cross(ax, pn) * .14 * U - pn * .19 * U, ax, pn)
ZN, ZH = m.P['neck'][2], m.P['hips'][2]


# ---------------------------------------------------------------- paint
def hide(t):
    x, y, z = np.abs(t.wx), t.wy, t.wz
    wash(t, z, [(0, INK), (.4, N0), (1.3, N1), (2.2, '#5854ac')], INK, .55)
    a = smoothstep(x, .95 * U, 1.05 * U) * smoothstep(m.P['wrist'][0] - .15 * U - x, -.02, .02)        # the sea in his skin
    s = (x - .95 * U)
    for i in range(3):
        c = .25 * U + .30 * U * i + .05 * U * np.sin(z * 11 + y * 9)
        t.paint((P1, V1, P1)[i], t.band(s, c, (.055, .030, .030)[i] * U * 1.4) * a * .9)


CALM = '#5a57ac'


def cuirass(t):
    a = turn(t, .46); z = t.wz - m.P['waist'][2] + .9
    lames(t, a, z, .205, .24, cord=CALM)
    top_ = t.soft(z - .9 - .74 * U, .01)                                    # the breast plate itself is one calm field with the crest
    t.paint(t.ramp(z, [(.9 + 1.0 * U, N0), (.9 + 1.9 * U, N1)]), top_); t.h = t.h * (1 - top_)
    gold(t, t.band(z, .9 + .74 * U, .026))
    crest(t, 0, m.P['waist'][2] + 1.20 * U, .27 * U, 'front', col=G1)


def tassets(t):
    a = turn(t, .62, (0, m.P['hips'][1]))
    lames(t, a, t.wz - t.wz.min(), .185, .24, cord=CALM)
    low = t.wz.min()
    t.paint(V1, t.band(t.wz, low + .045, .070)).raise_(.008, t.band(t.wz, low + .045, .070)); gold(t, t.band(t.wz, low + .092, .016))
    k = np.abs(((a / .62 / (2 * pi) * 7) % 1) - .5) * 2 * pi * .62 / 7       # seven panels
    t.shade(.9, t.soft(k - (.5 * 2 * pi * .62 / 7 - .018)), INK)
    t.paint(V0, inner(t, (0, m.P['hips'][1])))


def trousers(t):
    x = np.abs(t.wx); z = t.wz
    wash(t, z, [(.35, P0), (.75, P1), (1.2, P2)], V0, .55)
    c = m.P['knee'][0]
    a = np.arctan2(x - c, -(t.wy)) * .26
    surf(t, a, z, .72, .075, .55, 4, N1, P1, P2, lines=3, step=.055, relief=.006)
    fold(t, np.abs(a) - .10 - .10 * (1.2 - z), .06, .16, .004)


def greave(t):
    z = t.wz; x = np.abs(t.wx) - m.P['knee'][0]
    wash(t, z, [(.1, INK), (.35, N0), (.65, N1)], INK)
    for k in (-.10, 0, .10):
        gold(t, t.band(x, k, .020) * (t.wy < 0))
    t.paint(V1, t.band(z, z.max() - .035, .045)).paint(V1, t.band(z, z.min() + .035, .045))


def guard_(t):
    x = np.abs(t.wx)
    wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N1)], INK)
    for e in (x.min() + .045, x.max() - .045):
        t.paint(V1, t.band(x, e, .050)); gold(t, t.band(x, e + (.036 if e < x.mean() else -.036), .014))
    cx = (x.min() + x.max()) / 2
    k = t.soft(.095 - np.hypot(x - cx, t.wy - np.median(t.wy))) * (t.n[:, 2] > .2)
    t.paint(P1, k).raise_(.006, k); t.paint(N0, k * t.soft(.060 - np.hypot(x - cx - .03, t.wy - np.median(t.wy) + .03)))


def coat(t):
    """The war coat: on its back the family's picture, as large as it will go."""
    x, z = t.wx, t.wz
    top_, low = z.max(), z.min()
    q = (top_ - z) / (top_ - low)
    out = smoothstep(t.n[:, 1], -.12, .05)
    wash(t, q, [(0, N2), (.35, N1), (.75, N1), (1, N0)], INK, .5)
    lvl = low + .245 * (top_ - low)
    surf(t, x + .1, z, lvl, .20, .95, 7, INK, P1, P2, out, lines=4, step=.080, relief=.012)
    moon(t, 0, low + .525 * (top_ - low), .56, (x, z, out))
    e = np.minimum(z - low, 9)
    hem(t, .055, e, .075)
    t.paint(t.ramp(q, [(0, V0), (1, V1)]), 1 - out)


def shoulder(t):
    w = np.abs(t.x).max(); L = t.z.max()
    lames(t, t.x, L - t.z, .20, .19)
    t.paint(N0, t.soft(.15 - t.z)); gold(t, t.band(t.z, .15, .022)); t.h = t.h * (t.z > .15)
    t.paint(V1, t.soft(np.abs(t.x) - w + .05)).paint(V0, (t.y > .5) * 1.0)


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


# ---------------------------------------------------------------- body, armour, coat
m.brushes = {SKIN: hide, CUI: cuirass, TAS: tassets, TRO: trousers, GRE: greave, ARM: guard_}
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37), .006, SKIN, None, mat='skin', relax=1)
m.shell(lambda c: lo(c.leg + 3, (.46 - c.sh) * 37, 96 - c.z), .17, TRO, None, relax=16, sink=.10, lift=lambda c: .10 * smoothstep(c.sh, -.5, .1) * smoothstep(c.sh, .48, .20))
m.shell(lambda c: lo(c.leg, (c.sh - .30) * 37, (.96 - c.sh) * 37), .130, GRE, None, mat='bone', relax=12)
m.shell(lambda c: lo(c.arm, (c.fo - .16) * 24, (.94 - c.fo) * 24), .095, ARM, None, mat='bone', relax=12)
m.shell(lambda c: lo(c.trunk + 1, c.z - 97, 135.4 - c.z - .07 * np.maximum(c.ax - 8, 0) ** 1.4), .150, CUI, None, mat='bone', relax=18, sink=.06)
m.shoes(N0, INK, trim=None)
m.skirt(99, 1.30, .30, pleats=7, deep=.020, off=.17, col=TAS, trim=None, inside=V0, line=False, nb=8, mat='bone', thick=.05, seg=84)
n0 = len(m.parts)
m.cape((N0, N1), 3.72, 2.15, 1.25, 3, None, z=134, inside=V0, off=.34)
m.parts[-1].brush(coat)
for q, n in ((1, '.L'),):                                                    # one broad plate on each shoulder
    S0 = m.P['shoulder'] * [q, 1, 1]
    up = unit(A(q * .62, 0, .60)); dn = unit(A(q * .42, 0, -1))

    def fn(u, v, q=q, S0=S0):
        th = u * .95
        r = .84 * U * (1 + .16 * v)
        c0 = S0 + A(q * .02, 0, .42) * U
        out_ = np.stack([q * np.cos(th) * r, np.sin(th) * r * 1.10, 0 * u], -1)
        return c0 + out_ * (np.sin(np.clip(v * 2.6 + .42, 0, pi / 2)))[..., None] + np.multiply.outer(v, A(q * .52, 0, -1.50) * U) + np.stack([0 * u, 0 * u, -.10 * U * u ** 2], -1)
    g = cloth(fn, 17, 13, .045 * U, (1.60 * U, 1.60 * U), 'bone')
    m.add(g.brush(shoulder), 'upper' + n, mirror=True)

# ---- the rope round his hips and its paper
b = np.linspace(0, 2 * pi, 49)
RP = m.torso(b, 100.5, np.full(49, .27 * U)); RP[-1] = RP[0]
RP[:, 2] += -.06 * U * cos(b)
g = tube(RP, .115 * U, 14, 1, cap='none', sharp=180).use('cloth')
m.add(g.brush(lambda t: rope(t, P0, P2, .24, line=V1)), 'hips')
SH = []
for i, k in enumerate((0, .55, -.55)):
    p = m.torso(np.array([k]), 99.0, np.array([.57 * U]))[0]
    n = m.bone(f'paper{i}', p, p + A(0, 0, -.45), 'hips'); SH.append(n)
    m.add(shide(.165 * (1 if i < 2 else -1), .74 if i == 0 else .62).rot(-15, 0, math.degrees(k)).move(*p), n)

# ---- mask, horns, mane
V = lambda x, y, z: HC + A(x, y, z) * U
parts = [ball((.445 * U, .43 * U, .50 * U), 28, 18).move(*V(0, -.02, .02)), ball((.36 * U, .30 * U, .22 * U), 22, 12).move(*V(0, -.24, -.33)), ball((.115 * U, .14 * U, .10 * U), 16, 10).move(*V(0, -.50, -.05)),
         tube([V(0, -.44, .10), V(0, -.50, -.03)], [.075 * U, .095 * U], 12, 3), ball((.09 * U, .10 * U, .07 * U), 12, 8).move(*V(0, -.52, -.45))]
for q in (1, -1):
    parts += [tube([V(q * .04, -.46, .17), V(q * .20, -.44, .235), V(q * .36, -.30, .32), V(q * .43, -.12, .42)], [.075 * U, .095 * U, .085 * U, .04 * U], 14, 4), ball((.13 * U, .11 * U, .09 * U), 14, 9).move(*V(q * .29, -.33, -.10)),
              ball((.085 * U, .08 * U, .06 * U), 12, 8).move(*V(q * .10, -.49, -.09))]
mk = fuse(parts, .036 * U, 4, 5200); mk.p0 = mk.v.copy()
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
NL, na, nr = 17, 102, 15
a = np.linspace(-pi, pi, na, endpoint=False); aa = np.abs(a)
e_end = .92 - .86 * smoothstep(aa, 1.0, 1.45)
fall = np.interp(aa, [0, 1.1, 1.5, 2.1, pi], [.0, .04, .9, 1.30, 1.50]) * U
lk = np.abs(sin(a * NL / 2)) ** .7                                           # 1 in the middle of a lock
R0 = .52 * U
MB = m.chain('mane', [V(0, .46, .05), V(0, .82, -.55), V(0, 1.02, -1.35)], 'head')
m.soft.append(dict(bones=MB, w=.42, gain=.7, amp=1.8, phase=.6, most=30))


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

# ---- the club: a trunk of iron-wood that still burns inside
gr = m.grip[-1][0]; side = np.cross(ax, pn)
B = lambda z: gr + ax * z
SC = 1.0
CP_ = [(-.42, .058), (-.36, .070), (-.30, .058), (.34, .062), (.42, .125), (.56, .205), (.92, .285), (1.26, .305), (1.36, .285), (1.42, .18)]


def handle(t):
    wash(t, t.z, [(0, V0), (.5, V1)], V0)
    r = np.arctan2(t.y, t.x) * .06
    t.paint(P1, t.soft(.020 - np.abs((((t.z + r * 1.2) / .15) % 1) - .5) * .15)).raise_(.006, t.soft(.02 - np.abs((((t.z + r * 1.2) / .15) % 1) - .5) * .15))
    gold(t, t.soft(.075 - t.z)); gold(t, t.soft(t.z - t.z.max() + .035))


m.add(tube([B(z) for z, r in CP_[:4]], [r for z, r in CP_[:4]], 16, 4, sharp=180).use('cloth').brush(handle), 'hand.R')


def club(t):
    """Studs of iron in relief, bands of vermilion, and cracks with embers behind them."""
    r = .20; u = t.around(); L = t.z.max(); v = t.z / L
    t.paint(t.ramp(v, [(0, '#0c0c22'), (.5, '#17163c'), (1, '#262456')]))
    k = np.floor(t.z / .30); f = (t.z / .30) - k
    n = 5; per = 2 * pi * float(np.median(np.hypot(t.x, t.y))) / n
    du = np.abs(((u / per + .5 * (k % 2)) % 1) - .5) * per; d = np.hypot(du, (f - .5) * .30)
    zone = (t.z > .34) * (t.z < L - .10)
    t.paint(t.ramp(d, [(0, '#5b58a8'), (.05, '#35327a'), (.075, '#131232')]), t.soft(.072 - d) * zone).raise_(.020, smoothstep(d, .075, .02) * zone)
    _, rim, h = t.cells(.42, 7, jitter=.95)
    c = t.soft((.095 - rim) * .16, .003) * zone * t.soft(d - .072)
    t.paint(t.ramp(rim, [(0, '#e8853a'), (.05, '#b8401e'), (.095, '#6a1a20')]), c).raise_(-.010, c)
    for z, w in ((.30, .055), (L - .075, .055)):
        t.paint(V1, t.band(t.z, z, w)); t.paint(G1, t.band(t.z, z - .040, .014) + t.band(t.z, z + .040, .014))


g = tube([B(z) for z, r in CP_[3:]], [r for z, r in CP_[3:]], 24, 4, sharp=180).use('glow:#ff8a3a')
m.add(g.brush(club), 'hand.R')

# ---------------------------------------------------------------- effects: the ground breaks in ink and embers
END = A(0, -3.75, .30)
G_ = END * [1, 1, 0]
fx_cut(m, 'fx_cut', A(0, -2.55, 1.75), unit(A(1, -.10, .10)), A(0, -1, .35), 2.35, .70, 82, (P2, N3, N1))
for i in range(3):
    fx_ring(m, f'fx_ring{i}', G_ + UP * (.05 + .02 * i), UP, (1.3, 1.9, 2.4)[i], (.34, .26, .2)[i], ((P1, N2), ('#ffb45a', V1), (P1, N1))[i], .8)
fx_mist(m, 'fx_burst', END + UP * .3, 1.6, 9, 4, (N1, N2, N3), .5, .35)
fx_drops(m, 'fx_drops', END + UP * .2, 15, 1.7, .10, 3, (N0, N2), (0, 0, .5))
fx_drops(m, 'fx_ember', END + UP * .2, 14, 1.4, .060, 8, ('#ffb45a', V1), (0, 0, .6))
fx_mist(m, 'fx_fog', (0, 0, .16), 2.0, 9, 2, (N1, N2, N3), .5, .13)
fx_moon(m, 'fx_moon', A(0, 1.5, 2.5), A(0, -1, .1), 1.55, .72)
fx_ring(m, 'fx_ward', (0, -1.55, 1.6), A(0, -1, .15), 1.45, .26, (P1, V1), .75)

# ---------------------------------------------------------------- moves
BR, BL = (-1, .4, -.35), (1, .5, -.4)
SOFT = [dict(bones=[n], w=.5, gain=.9, amp=3, phase=i, most=45) for i, n in enumerate(SH)]


GR = 3.36 / 2.98                                                            # hands were placed for a smaller man


def pose(p, at, along, palm, left=None, lpole=BL, two=None, pole=BR):
    at = np.asarray(at, float) * GR; left = None if left is None else np.asarray(left, float) * GR
    p['head'] = dict(rot=p['head'], scale=1.28)
    m.hold(p, -1, at, along, palm, pole)
    if two is not None:                                                     # the left hand takes the shaft too, `two` metres further down
        m.hold(p, 1, np.asarray(at, float) - unit(along) * two, along, -np.asarray(palm, float), lpole)
    elif left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


def ready(b=0.0):
    p = m.fight(1, .34, 1.22, 14, 0)
    p['chest'] = (p['chest'][0] - 2 - 1.5 * b, *p['chest'][1:]); p['head'] = (p['head'][0] - 20 - b, *p['head'][1:])
    p['hips'] = dict(p['hips'], loc=(p['hips']['loc'][0], p['hips']['loc'][1], p['hips']['loc'][2] + .016 * b))
    an = m.P['ankle'][2]                                                    # legs apart, side by side
    m.place(p, 'leg.L', (.74 * U, -.26 * U, an), (.65, -1, .1), 20); m.place(p, 'leg.R', (-.78 * U, .20 * U, an), (-.75, -1, .1), -28)
    return pose(p, A(-1.12, -.40, 1.36 + .01 * b), (-.30, -.20, -.93), (.9, -.3, -.2), A(1.22, -.50, 1.30 + .015 * b), (1, .6, -.1))


m.stance(ready())
m.play('idle', 96, {0: ready(), 48: ready(1.0)}, {}, None, SOFT, loop=True, step=3)
HIT = 36
LIFT = lambda b=0.0: pose(m.fight(1, .20, .95, 22, -8 - 3 * b, (0, .10 / U)), A(-.30, .12 + .1 * b, 2.92 + .05 * b), (-.10, .92, .30 - .25 * b), (1, 0, 0), None, (1, -.4, .2), .34, (-1, -.3, .2))
LOAD = pose(m.fight(1, .55, 1.0, 30, 8, (0, .10 / U)), A(-1.05, .30, 1.30), (-.55, .60, .60), (.8, .2, -.4), A(.70, -.90, 1.45))
SMASH = lambda y=-.95, d=.88: pose(m.fight(-1, d, 1.12, 10, 32, (0, y / U)), A(-.10, y - 1.20, .98), (.04, -.93, -.36), (1, 0, .1), None, (1, .2, .1), .34, (-1, .2, .1))
BACK = pose(m.fight(1, .35, .92, 18, 8, (0, -.25 / U)), A(-1.0, -.95, 1.30), (-.30, -.30, .95), (.8, -.5, 0), A(.85, -.95, 1.35))
K = {}
show(K, 'fx_cut', (HIT - 4, .35, (0, 1.2, .9)), (HIT, 1.0, (0, 0, 0)), (HIT + 6, 1.06, (0, -.08, -.05)), (HIT + 12, 0, (0, -.2, -.1)))
for i in range(3):
    show(K, f'fx_ring{i}', (HIT + 2 * i, .2), (HIT + 7 + 2 * i, 1.0), (HIT + 12 + 2 * i, 1.18), (HIT + 15 + 2 * i, 0))
show(K, 'fx_burst', (HIT, .3), (HIT + 7, 1.0, (0, 0, 0), (0, 0, 30)), (HIT + 17, 1.12, (0, 0, .15), (0, 0, 65)), (HIT + 23, 0, (0, 0, .3), (0, 0, 85)))
show(K, 'fx_drops', (HIT, .2), (HIT + 7, 1.0), (HIT + 13, 1.1, (0, 0, -.35)), (HIT + 17, 0, (0, 0, -.7)))
show(K, 'fx_ember', (HIT + 1, .2), (HIT + 9, 1.0, (0, 0, .2)), (HIT + 18, 1.15, (0, 0, .35)), (HIT + 24, 0, (0, 0, .5)))
m.play('attack', 82, {11: LOAD, 22: LIFT(), 29: LIFT(1.0), HIT: SMASH(), 42: SMASH(-.97, .92), 54: SMASH(-.95, .84), 68: BACK}, K, None, SOFT, hit=HIT)
WALL = lambda d=.55, y=0, l=10: pose(m.fight(1, d, 1.05, 14, l, (0, y / U)), A(-.62, -1.00 + y, 1.62 - .25 * d), (.98, .02, .16), (0, -1, 0), A(.36, -.78 + y, 1.62 - .25 * d), (1, .1, -.6), None, (-1, .1, -.5))
K = {}
show(K, 'fx_ward', (11, .3), (18, 1.0), (28, .97), (32, 1.10), (39, 1.0), (48, 1.0), (56, 0))
show(K, 'fx_fog', (8, .3), (17, 1.0, (0, 0, 0), (0, 0, 30)), (48, 1.05, (0, 0, 0), (0, 0, 90)), (60, 0, (0, 0, 0), (0, 0, 110)))
m.play('defend', 72, {13: WALL(), 27: WALL(), 31: WALL(.78, .22, 14), 40: WALL(), 48: WALL()}, K, None, SOFT, guard=(13, 49))


def kneel(b=1.0):
    p = m.fight(1, .5, .9, 6, 14 * b)
    p['hips'] = dict(rot=(10 * b, 0, 0), loc=(0, .10, -.62 * m.P['hips'][2])); p['spine'] = (12 * b, 0, 0); p['chest'] = (8 * b, 0, 0); p['neck'] = (12 * b, 0, 0); p['head'] = (16 * b, 0, 0)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.42, -.52, an), (.6, -1, .4), 14)
    m.place(p, 'leg.R', (-.40, .62, an + .22), (-.45, -1, -.6), quat((50, 0, -10)))
    return pose(p, A(-.62, -.92, .78), (.99, .02, .04), (0, .1, -1), A(.42, -.72, 1.02), (1, .2, .2), None, (-1, .2, .2))


ROAR = lambda b=0.0: pose(m.fight(1, .30, 1.0, 8, -10 - 2 * b), A(-1.25, -.30, 2.05 + .05 * b), (-.45, .10, .95), (.8, -.5, .1), A(1.32, -.40, 1.85 + .05 * b), (1, .3, -.7))
K = {}
show(K, 'fx_moon', (2, .5, (0, 0, -1.1)), (16, 1.0, (0, 0, -.6)), (36, 1.03, (0, 0, 0)), (50, .92, (0, 0, .1)), (60, 0, (0, .2, .2)))
show(K, 'fx_fog', (1, .4), (16, 1.0, (0, 0, 0), (0, 0, 30)), (38, 1.15, (0, 0, 0), (0, 0, 70)), (56, 0, (0, 0, .1), (0, 0, 105)))
for i in range(2):
    show(K, f'fx_ring{i}', (33 + 3 * i, .2, tuple(-G_)), (41 + 3 * i, 1.0, tuple(-G_)), (47 + 3 * i, 1.2, tuple(-G_)), (50 + 3 * i, 0, tuple(-G_)))
show(K, 'fx_ember', (34, .3, tuple(-G_ + UP * .4)), (44, 1.2, tuple(-G_ + UP * .9)), (56, 1.35, tuple(-G_ + UP * 1.3)), (62, 0, tuple(-G_ + UP * 1.5)))
m.play('summon', 74, {0: kneel(), 16: kneel(1.1), 28: pose(m.fight(1, .45, .95, 12, 10), A(-1.0, -.75, 1.25), (.35, -.20, .92), (.6, -.8, .1), A(.8, -.8, 1.3)), 36: ROAR(), 48: ROAR(1.0)}, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=46, yaw=26, pitch=1, zoom=1.0), ao_tint='#2a2850', soft=1)
