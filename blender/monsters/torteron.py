"""Marchipane: a wedding cake that woke as a dragon. Three covered tiers are the trunk, four little ones the neck; wings of sugar lace, pillars for legs."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
import cake
from cake import *

FRUIT, WET, LITE = '#6a2a86', '#2a0c44', '#b078d0'
m = Monster('torteron', 'Marchipane, the Seven-Tier Castle', deck='Candy', role='ace', attribute='EARTH', type='Beast', level=8,
            atk=2700, defense=3000, accent='#ff8fc0', range='ranged',
            lore='It was baked for the wedding of two kingdoms that went to war before the cake was cut. It has carried the feast ever since, and no guest who raised a fork against it has been seen again.')
Y0 = .30                                                                     # the middle of the tower
Z1, Z2, Z3 = 1.02, 1.64, 2.12                                                # the feet of its three tiers
R1, R2, R3, H1, H2, H3 = 1.12, .80, .50, .62, .48, .42
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, Y0, 1.02), (0, Y0, 1.5), 'root')
m.bone('tower', (0, Y0, Z2), (0, Y0, Z3), 'hips')
m.bone('spire', (0, Y0, Z3), (0, Y0, 2.6), 'tower')
NK = [(0, -.62, 1.34), (0, -1.06, 1.52), (0, -1.36, 1.86), (0, -1.46, 2.28), (0, -1.40, 2.70)]
neck = m.chain('neck', NK, 'hips')
HEAD = np.array((0, -1.46, 2.96))
m.bone('head', HEAD, HEAD + (0, -.5, 0), neck[-1])
m.bone('jaw', HEAD + (0, .04, -.08), HEAD + (0, -.5, -.14), 'head')
tail = m.chain('tail', [(0, 1.30, 1.22), (0, 1.72, 1.10), (0, 2.10, 1.12), (0, 2.42, 1.34), (0, 2.58, 1.72)], 'hips')
LEG = {'f': [(.70, -.30, 1.10), (.86, -.44, .66), (.84, -.40, .30)], 'b': [(.70, .92, 1.10), (.88, .86, .66), (.86, 1.00, .30)]}
for k, q in LEG.items():
    m.bone(f'{k}1.L', q[0], q[1], 'hips')
    m.bone(f'{k}2.L', q[1], q[2], f'{k}1.L')
    m.bone(f'{k}3.L', q[2], np.add(q[2], (0, -.25, -.2)), f'{k}2.L')
WR = np.array((.66, .02, 2.02))                                              # the root of the wing
m.bone('wing1.L', WR, WR + (.85, .50, .62), 'tower')
m.bone('wing2.L', WR + (.85, .50, .62), WR + (1.7, 1.0, 1.24), 'wing1.L')
m.mirror_bones()
for i in range(3):
    m.bone(f'fx_wave{i + 1}', (0, -2.6 - 1.55 * i, 0), (0, -2.6 - 1.55 * i, .5), 'root')
m.bone('fx_burst', (0, -6.0, 1.2), (0, -6.0, 1.7), 'root')
m.bone('fx_ward', (0, -2.35, 1.6), (0, -2.35, 2.2), 'root')


def cover(R, h, look, lo, cut=None, tone='pink'):
    """Rolled fondant over a tier: pink, lighter upwards, with the painting that belongs to this storey."""
    def fn(t):
        dark = tone == 'dark'
        white = tone == 'white'
        a, r = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
        u, up = a * R, t.n[:, 2]
        side = t.soft(.6 - np.abs(up), .1)
        k = np.clip((t.wz - 1.1) / 2, 0, 1)
        t.paint(t.ramp(t.z / h + k * .25, [(0, '#e8bfa0'), (.45, '#ffeedd'), (1.2, '#fffaf2')] if white else [(0, '#2c0a18'), (.45, '#551a30'), (1.2, '#7e3350')] if dark else [(0, '#e0709f'), (.45, PINK), (1.2, '#ffc6de')]))
        t.light(.12 if dark else .28, t.band(t.z, h - .07, .07, .04) + smoothstep(up, .8, 1) * .4, '#fff2f8')
        if look == 'quilt':                                                     # a net of soft seams with a pearl on every crossing
            n = round(2 * math.pi * R / .30)
            e = 2 * math.pi * R / n
            p, q = u / e + t.z / e, u / e - t.z / e
            w = t.soft(t.z - .09, .02) * t.soft(h - .09 - t.z, .02) * side
            for c in (p, q):
                d = np.abs(c - np.round(c)) * e * .707
                t.shade(.34, t.soft(.016 - d, .010) * w, '#b0406e').raise_(-.014, t.soft(.026 - d, .022) * w)
            d = np.hypot((p - np.round(p) + q - np.round(q)) * e / 2, (p - np.round(p) - q + np.round(q)) * e / 2)
            b = t.soft(.032 - d, .004) * w
            t.paint('#fff6ea', b).raise_(.014, b * np.sqrt(np.clip(1 - (d / .032) ** 2, 0, 1)))
        if look in ('swag', 'small'):                                           # garlands of piped cream, a rosette where they hang
            n, drop, wd = (8, .19, .055) if look == 'swag' else (6, .10, .038)
            e = 2 * math.pi * R / n
            s = (u / e) % 1 - .5
            z0 = h * (.80 if look == 'swag' else .76)
            for dz, ww, col in ((0, wd, PINK if white else CREAM), (wd * 1.9, wd * .5, FRUIT)):
                z = z0 - dz * .6 - (drop + dz) * (1 - 4 * s * s)
                b = t.band(t.z, z, ww, .005) * side
                t.shade(.4, t.band(t.z, z - .018, ww + .03, .02) * side, WINE).paint(col, b).raise_(.014, b)
                if dz == 0:
                    t.shade(.3, b * smoothstep(np.abs((s * 11) % 1 - .5), .3, .5), '#dd7f98')
            c = np.round(u / e - .5) + .5
            d, w = np.hypot(u - c * e, t.z - z0), wd * 1.25
            f = t.soft(w * (1 + .16 * np.cos(5 * np.arctan2(t.z - z0, u - c * e))) - d, .004) * side
            t.shade(.45, t.soft(w * 1.3 - d, .02) * side, WINE).paint('#fffaf4', f).raise_(.016, f).paint(FRUIT, t.soft(w * .36 - d, .004) * side)
        if cut:
            for q in cut:
                nq = np.array((-math.sin(math.radians(q)), math.cos(math.radians(q))))
                on = t.soft(.012 - np.abs(t.x * nq[0] + t.y * nq[1]), .003) * t.soft(t.x * nq[1] - t.y * nq[0], .01) * smoothstep(np.abs(t.n[:, 0] * nq[0] + t.n[:, 1] * nq[1]), .6, .8)
                t.hull = R - .035
                layers(t, h, on, FRUIT)
                t.paint(PINK, on * t.soft(r - R + .014, .004))
        if look == 'quilt':
            seal(t, (0, Z2 + .25), .20, 'back', FRUIT)
        if look == 'plain':
            shells(t, u, t.z, .065, 2 * math.pi * R / round(2 * math.pi * R / .12), PINK if white else CREAM)
            g_ = np.maximum(t.soft(t.z - h * (.60 + .20 * np.sin(a * 7 + R * 9) + .08 * np.sin(a * 12)), .005), smoothstep(up, .5, .8))        # the glaze of the crown runs down
            t.paint(t.ramp(up, [(-.2, '#3a0f1e'), (.9, '#7e3350')]), g_).raise_(.012, g_)
        t.shade(.42, t.hollow, WINE)
    return fn


CUT = (114, 156)                                                               # the missing slice, behind on the left where its own player sees it
t1, t2, t3 = tier(R1, H1, CUT, 64), tier(R2, H2, CUT, 52), tier(R3, H3, None, 36)
m.add(whip(lathe([(0, 0), (R1 - .03, 0), (R1 - .01, .02), (R1 - .03, .045), (0, .045)], 56), bordered(1)).move(0, Y0, Z1 - .02), 'hips')
m.add(whip(t1, cover(R1, H1, 'swag', Z1, CUT, 'white')).move(0, Y0, Z1), 'hips')
m.add(whip(t2, cover(R2, H2, 'quilt', Z2, CUT, 'dark')).move(0, Y0, Z2), 'tower')
m.add(whip(t3, cover(R3, H3, 'small', Z3, None, 'white')).move(0, Y0, Z3), 'spire')
for R, z, sz, b in ((R1 - .02, Z1 + .02, .19, 'hips'), (R2 + .01, Z2 + .03, .15, 'tower'), (R3 + .01, Z3 + .03, .12, 'spire')):
    q = border(R, sz)
    if b == 'tower':                                                          # the slice is gone here as well
        c_ = np.array([q.v[list(f)].mean(0) for f in q.f])
        w_ = np.degrees(np.arctan2(c_[:, 1], c_[:, 0]))
        keep = [f for f, k_ in zip(q.f, w_) if not CUT[0] < k_ < CUT[1]]
        ids = sorted({i for f in keep for i in f})
        new_ = {o_: n_ for n_, o_ in enumerate(ids)}
        n_shell = q.shells
        q = Geo(q.v[ids], [tuple(new_[i] for i in f) for f in keep], sharp=180)
        q.shells = n_shell
    m.add(whip(q, bordered(q.shells, PINK if b != 'tower' else CREAM, '#c23a78' if b != 'tower' else '#dd7f98')).move(0, Y0, z), b)
gl = drape([(0, H3 + .005), (.25, H3 + .005), (R3 - .05, H3), (R3 - .005, H3 - .05), (R3 + .004, H3 - .2), (R3 + .004, .05)], drips(9, .60, (.02, .22), .17, 6), 60, 10, .03)
m.add(icing(gl, glaze('#551a30', '#2c0a18', '#8a4058')).move(0, Y0, Z3), 'spire')
bb = lathe([(0, -.09), (.07, -.08), (.115, -.01), (.10, .07), (.05, .115), (0, .12)], 14, 2)
m.add(whip(kiss(.20, .30), cream(2.5, 2.9, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')).move(0, Y0, Z3 + H3), 'spire')
m.add(icing(join([bb.copy().rot(14, 0, i * 120 + 30).move(.24 * math.cos(math.radians(i * 120 - 60)), .24 * math.sin(math.radians(i * 120 - 60)), .08) for i in range(3)]), drupes(FRUIT, WET, LITE, .062)).move(0, Y0, Z3 + H3), 'spire')


def wax(t):
    s = t.stripes(t.z / .17 + np.arctan2(t.y, t.x) / (2 * np.pi), 1, .5)
    t.paint(CREAM).paint(DEEP, s)


for x, y in ((.40, -.36),):                                                  # two candles before the spire: the one light
    c = np.array((x, Y0 + y - .22, Z2 + H2 - .02))
    m.add(whip(tube([c, c + (0, 0, .2), c + (0, 0, .42)], [.062, .058, .055], 12, 3), wax), 'tower', mirror=True)
    fl = tube([c + (0, 0, .44), c + (0, 0, .50), c + (0, 0, .57), c + (0, .02, .72)], [.018, .062, .052, 0], 12, 4)
    m.add(fl.grad('#ff9a3a', '#fff0b8', 'z').use('glow:#ffb84a'), 'tower', mirror=True)

# ---- the neck: four small tiers on a rope of cream
nr = rope([(0, -.45, 1.30), *NK, tuple(HEAD + (0, .02, -.02))], [.26, .27, .25, .23, .21, .19, .18], 8, .16, 60, 4)
m.add(whip(nr, cream(1.2, 2.9, 8)), bones=['hips', *neck], power=6)
for i in range(4):
    a, b = np.array(NK[i]), np.array(NK[i + 1])
    L, R = np.linalg.norm(b - a), .39 - .035 * i
    q = tier(R, L * .80, None, 40, .05)
    m.add(whip(q, cover(R, L * .80, 'plain', 0, None, 'pink' if i % 2 == 0 else 'white')).aim(a + (b - a) * .10, b - a, (0, -1, 0)), neck[i])

# ---- the head
BIG = 1.95
cake.SUGAR = '#ffb52e'


def loaf(z0, z1, wide):
    p = [(0, .34, 0), (0, .26, 0), (0, .10, 0), (0, -.14, 0), (0, -.42, 0), (0, -.62, 0), (0, -.72, 0)]
    r = [.12, .22, .275, .270, .235, .205, .12]
    g = tube(p, [(a * wide, a) for a in r], 24, 4)
    k = 1 + .22 * np.exp(-((g.v[:, 1] + .02) / .16) ** 2)                      # a brow over the eyes, a flat snout before it
    g.v[:, 2] = np.where(g.v[:, 2] > 0, g.v[:, 2] * z1 / .27 * k, g.v[:, 2] * -z0 / .27)
    g.p0 = g.v.copy()
    return g


def skull(t):
    t.paint(t.ramp(t.z, [(-.03, '#e8bfa0'), (.10, '#ffeedd'), (.3, '#fffaf2')]))
    b = t.shape([(-.30, .09), (-.28, .16), (-.12, .22), (.10, .22), (.12, .13), (-.10, .065)], 'side', on=(t.x, t.y, t.z))
    t.paint('#551a30', b)
    n = t.soft(.026 - np.hypot(t.y + .64, (t.z - .075) * 1.2), .005)
    t.paint(CHOC, n).raise_(-.01, n)
    e = t.band(t.z, .022, .03, .004) * t.soft(np.abs(t.n[:, 0]) - .2, .1)
    t.paint(FRUIT, e)
    t.paint(WET, smoothstep(-t.n[:, 2], .6, .8)).shade(.4, t.hollow, WINE)


def chin(t):
    t.paint(t.ramp(t.z, [(-.16, '#d99a86'), (-.03, '#ffeedd')])).paint(WET, smoothstep(t.n[:, 2], .6, .8)).shade(.4, t.hollow, WINE)
    k = smoothstep(t.n[:, 2], .6, .8) * t.soft(.085 - np.abs(t.x), .02)
    t.paint('#c23a78', k)


first, hd = len(m.parts), HEAD + (0, -.04, .02)
sk = loaf(-.03, .27, 1.0).move(*hd)
m.add(whip(sk, skull), 'head')
m.add(whip(loaf(-.16, .03, .9), chin).move(*(hd + (0, .01, -.075))), 'jaw')
ic = drape([(0, .335), (.08, .332), (.17, .29), (.225, .21), (.25, .12)], drips(7, .235, (.0, .07), .28, 5), 64, 10, .026)
m.add(icing(ic, glaze('#551a30', '#2c0a18', '#8a4058')).scale(1.02, 1.25, 1).rot(12).move(*(hd + (0, .06, .0))), 'head')
fc = (.86, -.48, .12)
ep, en = land(sk, hd + (.2, -.17, .115), fc)
eyes(m, 'head', ep - en * .010, tuple(en * .9 + np.array(fc) * .1), .125, 16, socket=1.0, wide=.62)
ld = tube([tuple(hd + q) for q in ((.165, -.40, .180), (.232, -.24, .222), (.250, -.05, .205))], [.02, .040, .02], 10, 4)
m.add(icing(ld, glaze('#ff9fc8', DEEP, '#ffc6de')), 'head', mirror=True)
for x, h, tl in ((0, .36, 0), (.15, .30, 24)):
    m.add(whip(kiss(.12 if x else .14, h, 6), cream(3.2, 4.0, 6, '#ff9cc2', '#fffaf4', .6, '#f0659c')).rot(-34, tl, 0).move(*(hd + (x, .20, .25 - x * .5))), 'head', mirror=x > 0)
for y, x, h in ((-.60, .115, .15), (-.42, .175, .10)):
    m.add(almond(h, h * .6).rot(180).move(*(hd + (x, y, -.01))), 'head', mirror=True)
    m.add(almond(h * .7, h * .55).move(*(hd + (x * .9, y + .08, -.06))), 'jaw', mirror=True)
for p in m.parts[first:]:
    p.v = HEAD + (p.v - HEAD) * BIG

# ---- wings: a fan of sugar lace, stiff ribs, a scalloped hem
N_ = 7


def lace(t):
    r, a = np.hypot(t.x, t.z), np.arctan2(t.z, t.x)
    k = (a - A0) / (A1 - A0) * N_
    f = np.abs(k % 1 - .5) * 2                                                 # 1 on a rib, 0 in the middle between two
    t.paint(t.ramp(r / RW, [(0, '#ff9cc4'), (.35, '#ffd3e6'), (.7, '#fff1e6'), (1, '#ffffff')]))
    rib = t.soft((f - 1) * r * .13 * 1.0 + .022 + .012 * (1 - r / RW), .006)
    d = (k % 1 - .5) * r * (A1 - A0) / N_
    for q, s, c in ((.42, .055, PINK), (.62, .085, PINK), (.82, .105, FRUIT)):   # openwork: drops that grow towards the hem
        h = np.hypot(d, (r - RW * q) * .62) - s
        t.shade(.35, t.soft(.016 - np.abs(h), .008), '#c23a78').paint(c, t.soft(-h, .005)).raise_(-.012, t.soft(-h, .010))
        if c == FRUIT:
            t.paint('#fffaf4', t.soft(s * .45 - np.hypot(d, r - RW * q), .004))
    t.shade(.3, t.soft(.02 + (f - 1) * r * .13 + .03, .02) * (1 - rib), '#c23a78').paint('#fffaf4', rib).raise_(.012, rib)
    hem = t.soft(r - RW * (.93 - .035 * f), .005)
    t.paint(t.ramp(r / RW, [(.88, '#3a0f1e'), (1, '#6a2840')]), hem).paint(PINK, t.band(r, RW * (.925 - .035 * f), .024, .004))


A0, A1, RW = math.radians(-8), math.radians(94), 2.15
a = np.linspace(A0, A1, N_ * 7 + 1)
w = (a - A0) / (A1 - A0)
rr = RW * (1 - .085 * (1 - np.abs(np.cos(w * N_ * math.pi)) ** .6)) * (.80 + .24 * np.sin(np.clip(w * 1.15, 0, 1) * math.pi))
rows_ = [np.column_stack([rr * np.cos(a) * u, .34 * u * u - .10 * u + .035 * u * np.cos(w * N_ * 2 * math.pi), rr * np.sin(a) * u]) for u in (.07, .2, .36, .52, .68, .82, .93, 1.)]
fan = loft(rows_, thick=.032, sharp=180)
fan.p0 = fan.v.copy()
fan.p0[:, [0, 2]] /= (np.interp(np.arctan2(fan.v[:, 2], fan.v[:, 0]), a, rr) / RW)[:, None]
m.add(whip(fan, lace).rot(-22, 0, 2).move(*WR), bones=['wing1.L', 'wing2.L'], power=3, mirror=True)
m.add(whip(kiss(.15, .22), cream(1.8, 2.3, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')).rot(0, 60, 0).move(*(WR + (-.04, 0, 0))), 'tower', mirror=True)

# ---- pillars for legs, claws of biscuit, a tail of cream
for k, p in LEG.items():
    l = rope([np.add(p[0], (-.10, 0, -.20)), np.add(p[0], (0, 0, -.27)), p[1], p[2]], [.15, .225, .215, .20], 10, .16, 0, 3, per=3)
    m.add(whip(l, cream(.3, 1.3, 10)), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    q = border(.215, .13, 10)
    m.add(whip(q, bordered(10, PINK, '#c23a78')).move(p[2][0], p[2][1], p[2][2] + .04), f'{k}2.L', mirror=True)
f = [tube([(0, 0, .06), (0, 0, -.05), (0, -.04, -.20)], [.20, .23, .25], 16, 3)]
for an in (-32, 0, 32):
    d = (math.sin(math.radians(an)), -math.cos(math.radians(an)))
    f.append(tube([(d[0] * .10, d[1] * .10, -.18), (d[0] * .32, d[1] * .32, -.18), (d[0] * .52, d[1] * .52, -.26)], [.125, .115, .045], 10, 3))
ft = fuse(f, voxel=.036, smooth=4, tris=800)
ft.v[:, 2] = np.maximum(ft.v[:, 2], -.295)
for k, p in LEG.items():
    m.add(dough(ft.copy(), cookie()).move(*p[2]), f'{k}3.L', mirror=True)
TL = [(0, 1.18, 1.26), (0, 1.72, 1.10), (0, 2.10, 1.12), (0, 2.42, 1.34), (0, 2.58, 1.70)]
m.add(whip(rope(TL, [.27, .22, .17, .13, .10], 7, .2, 220, 7), cream(1.0, 1.8, 7)), bones=['hips', *tail], power=6)
sl = tier(.74, .36, (22, 338), 14)                                           # the missing slice
sf = cover(.74, .36, 'plain', 1.8, (22, 338), 'dark')
m.add(whip(sl.rot(0, 0, 90).rot(28).move(0, 2.42, 1.60), sf), tail[-1])
m.add(icing(bb.copy().scale(1.25).rot(28).move(0, 2.68, 2.13), drupes(FRUIT, WET, LITE, .075)), tail[-1])

# ---- effects: he stamps, and a wave of cream runs along the ground
for i in range(3):
    w = None
    for x, h in ((-.62 - .1 * i, .55), (0, .95), (.62 + .1 * i, .55)):
        k = 1 + .22 * i
        q = tube([(x, 0, -.1), (x, .02, h * .3 * k), (x, -.06, h * .7 * k), (x, -.30, h * k)], [.36 * k, .30 * k, .17 * k, 0], 14, 4)
        q.grad(PINK, '#fffaf2', 'z', 0, h * k * .8, 1., .95)
        w = q if w is None else w + q
    m.add(w.move(0, -2.6 - 1.55 * i, 0).use('fx'), f'fx_wave{i + 1}')
burst(m, 'fx_burst', (0, -6.0, 1.2), 20, 1.45, .12, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -2.35, 1.6), 1.9, n=20)

# ---- moves
SOLE = lambda f: ((0, 0, 1), (math.sin(math.radians(f)), -math.cos(math.radians(f)), 0))
st = {'hips': dict(loc=(0, 0, -.02), rot=(-3, 0, -4)), 'neck1': (0, 0, 6), 'neck2': (0, 0, 6), 'head': (6, 0, 4), 'jaw': (12, 0, 0), **both('wing1', 0, -14, -14), **both('wing2', 0, -6, 6)}
st = P(m, st, L=(.86, -.52, .30), R=(-.86, -.30, .30), out=(.3, -1, 0), chain=('f1', 'f2', 'f3'), hold=0, f3_L=SOLE(14), f3_R=SOLE(-14))
st = P(m, st, L=(.90, .92, .30), R=(-.90, 1.10, .30), out=(.3, -1, 0), chain=('b1', 'b2', 'b3'), hold=0, b3_L=SOLE(16), b3_R=SOLE(-16))
m.stance(st)
for k in 'fb':
    for s in 'LR':
        m.ik(k + s, (f'{k}1.{s}', f'{k}2.{s}', f'{k}3.{s}'))
fly_ = lambda up, back=0: {**both('wing1', 0, -up, back), **both('wing2', 0, -up * .5, back * .5)}      # up: raised, back: folded behind
wag = [dict(bones=tail, axis='z', amp=7, cycles=1, lag=.12)]
m.clip('idle', 100, {50: {'hips': dict(loc=(0, 0, -.03), rot=(.6, 0, 0)), 'neck2': (3, 0, -3), 'neck4': (-3, 0, 0), 'head': (2, 0, -4), 'jaw': (-6, 0, 0), **fly_(-7, 5)}}, wave=wag, loop=True)
rear = {'hips': dict(loc=(0, .42, .42), rot=(-24, 0, 0)), 'neck1': (-6, 0, 0), 'neck3': (10, 0, 0), 'neck4': (12, 0, 0), 'head': (16, 0, 0), 'jaw': (10, 0, 0), 'tail1': (22, 0, 0), **fly_(20, -6)}
down = {'hips': dict(loc=(0, -.40, -.16), rot=(8, 0, 0)), 'neck1': (14, 0, 0), 'neck2': (12, 0, 0), 'neck3': (0, 0, 0), 'neck4': (-12, 0, 0), 'head': (-14, 0, 0), 'jaw': (26, 0, 0), 'tail1': (-10, 0, 0), **fly_(-26, -14)}
m.clip('attack', 86, {18: rear, 23: rear, 28: down, 42: {**down, 'jaw': (14, 0, 0)}, 62: {'hips': dict(loc=(0, -.08, .02)), **fly_(4)}},
       fx=[dict(bone='fx_wave1', start=27, peak=31, hold=33, end=41), dict(bone='fx_wave2', start=31, peak=35, hold=37, end=45), dict(bone='fx_wave3', start=35, peak=40, hold=42, end=51),
           dict(bone='fx_burst', start=38, peak=49, hold=50, end=60)], wave=wag, hit=39,
       ik={f'f{s}': {9: (0, 0, 0), 18: (0, -.10, .95), 23: (0, -.14, 1.0), 28: (0, -.36, 0), 48: (0, -.36, 0), 55: (0, -.18, .14), 62: (0, 0, 0)} for s in 'LR'})
shut = lambda y: {'hips': dict(loc=(0, y, -.20), rot=(3, 0, 0)), 'neck1': (-26, 0, 0), 'neck2': (-14, 0, 0), 'neck3': (12, 0, 0), 'neck4': (26, 0, 0), 'head': (18, 0, 0), 'jaw': (-12, 0, 0), **both('wing1', 0, 6, -62), **both('wing2', 0, 0, -30)}
m.clip('defend', 64, {10: shut(0), 24: shut(.14), 46: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=46, end=55)], wave=wag, guard=(9, 48))
cake_ = {'hips': dict(loc=(0, 0, -.46), rot=(3, 0, 4)), 'neck1': (34, 0, 0), 'neck2': (24, 0, 26), 'neck3': (-10, 0, 24), 'neck4': (-34, 0, 20), 'head': (-14, 0, 0), 'jaw': (-12, 0, 0), 'tail1': (-14, 0, 40), 'tail2': (0, 0, 30), **both('wing1', 0, 34, 58), **both('wing2', 0, 10, 30)}
call = lambda k: {'hips': dict(loc=(0, .06, .06), rot=(-5, 0, 0)), 'neck2': (-8, 0, 0), 'neck4': (-6, 0, 0), 'head': (-14, 0, 0), 'jaw': (24 - k, 0, 0), **fly_(16 - k, -4)}
m.clip('summon', 66, {0: cake_, 15: cake_, 32: call(0), 40: call(6), 48: call(0)}, wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=8, zoom=1.3))
