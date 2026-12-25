"""Springald, the Lid Never Holds - Puppet deck, small. A jack-in-the-box: a jester's half-mask on a spring, two gloves on strings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('springald', 'Springald, the Lid Never Holds', deck='Puppet', attribute='WIND', type='Trickster', level=4, atk=1700, defense=1400, range='melee', reach=3.3, accent='#ffd98a',
           lore='Count to three, and it comes out at two. The box was locked, nailed and tied with a cord; it signed the knot.')
LO, HI = 0, 1.6
B, BH = .33, .56                                          # half the width of the box, its height
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('box', (0, 0, .02), (0, 0, BH), 'root')
m.bone('lid', (0, B, BH), (0, B, BH + .3), 'box')
T0 = np.array([0, -.02, 1.10])                            # where the spring holds the figure
m.bone('torso', T0, T0 + (0, 0, .2), 'root')
m.bone('head', (0, -.03, 1.32), (0, -.03, 1.62), 'torso')
SH, EL, WR = (.13, -.02, 1.255), (.34, -.01, 1.16), (.53, -.15, 1.27)
m.bone('arm1.L', SH, EL, 'torso')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, np.array(WR) + (.06, -.05, .09), 'arm2.L')
HN = [('h0', (0, .03, 1.58), (0, .30, 1.86), (0, .47, 1.66)), ('h1.L', (.09, -.02, 1.57), (.32, -.02, 1.80), (.46, -.04, 1.56))]
for n, a, b, c in HN:
    m.bone(n.replace('.L', 'a.L') if '.L' in n else n + 'a', a, b, 'head')
    m.bone(n.replace('.L', 'b.L') if '.L' in n else n + 'b', b, c, n.replace('.L', 'a.L') if '.L' in n else n + 'a')
NS = 5
ZS = np.linspace(BH - .30, T0[2] - .01, NS + 1)
for i in range(NS):
    m.bone(f'spring{i}', (0, -.02 * i / NS, ZS[i]), (0, -.02 * (i + 1) / NS, ZS[i + 1]), 'root')
m.mirror_bones()

# ---- the box: every side is a small poster
def side(t):
    t.paint(WINE)
    x, y, z = t.wx, t.wy, t.wz
    n = np.abs(t.n)
    u = np.where(n[:, 0] > n[:, 1], y, x)
    fr = np.maximum(np.abs(u) / B, np.abs(z - BH / 2) / (BH / 2))
    grain(t, 'x', .06, NIGHT, .15)
    c = np.abs(u) / .235 + np.abs(z - BH / 2) / .20
    lz = t.soft((1 - c) * .14)
    lr = t.soft((1.16 - c) * .14) - lz
    t.paint(IVORY, lz).paint(GOLD, lr)
    grain(t, 'x', .05, amount=.35, mask=lz)
    cor = t.soft((np.abs(u) / .235 + np.abs(z - BH / 2) / .20 - 1.62) * .1)
    t.paint(IVORY, cor * .0)
    s0, n0 = t.w, t.n
    t.w = np.stack([u, u * 0, z], 1).astype(np.float32)
    t.n = np.tile(np.array([0, -1., 0], np.float32), (len(u), 1))
    sign(t, (0, BH / 2 + .012), .165, colour=WINE)
    t.w, t.n = s0, n0
    e = t.soft(fr - .885)
    t.paint(GOLD, e).raise_(.006, e)
    chips(t, .035, .3, 8, .3, 'x', 1 - lz)
    t.paint(NIGHT, S(t.n[:, 2], .6, .8) * (z > .1) * t.soft(.27 - np.maximum(np.abs(x), np.abs(y))))
    shade_all(t, -.1, 1.0, .72, NIGHT)
m.add(block((2 * B, 2 * B, BH - .05), 1, .025, 3).move(0, 0, BH / 2 + .02).use('bone').brush(side), 'box')
for sx in (1, -1):
    for sy in (1, -1):
        m.add(ball(.052, 16, 10).move(sx * (B - .03), sy * (B - .03), .045).use('metal').brush(gilt(-1, 1)), 'box')
def lidp(t):
    x, z = t.x, t.y
    r = np.maximum(np.abs(x), np.abs(z)) / B
    t.paint(WINE)
    grain(t, 'x', .06, NIGHT, .15)
    c = (np.abs(x) + np.abs(z)) / B
    t.paint(IVORY, t.soft((.78 - c) * .2)).paint(GOLD, t.soft((.05 - np.abs(c - .80)) * .2))
    s_ = np.hypot(x, z)
    ray = np.abs(((np.arctan2(x, z) * 8 / (2 * np.pi)) % 1) - .5) * 2
    t.paint(WINE, t.soft((ray - .5) * s_ * .6) * t.soft((.70 - c) * .2))
    t.paint(GOLD, t.soft(.052 - s_))
    e = t.soft(r - .885)
    t.paint(GOLD, e).raise_(.006, e)
    chips(t, .035, .3, 5, .25, 'x', t.soft((c - .95) * .2))
LG = block((2 * B + .02, 2 * B + .02, .05), 1, .02, 3).use('bone')
LG.p0 = LG.v.copy()
m.add(LG.move(0, 0, BH + .025).brush(lidp), 'lid')
def lid_open(deg_):
    return {'lid': dict(rot=(-deg_, 0, 0))}

# ---- the spring: a coil of wood-coloured wire that follows the figure
turns = 5.5
pts = [(.135 * math.cos(a), .135 * math.sin(a) - .02 * i / 70, ZS[0] + (ZS[-1] - ZS[0]) * i / 70) for i, a in enumerate(np.linspace(0, turns * 2 * np.pi, 71))]
co = tube(pts, .021, 9, 1, sharp=180).use('metal')
z = np.clip((co.v[:, 2] - ZS[0]) / (ZS[-1] - ZS[0]) * NS - .5, 0, NS - 1 - 1e-6)
i0, fr_ = z.astype(int), z - z.astype(int)
W = np.zeros((NS, len(z)))
W[i0, np.arange(len(z))] = 1 - fr_
W[np.minimum(i0 + 1, NS - 1), np.arange(len(z))] += fr_
m.own(co.brush(lambda t: t.paint(GOLD).shade(.4, t.hollow, UMBER)), [f'spring{i}' for i in range(NS)], W)
def follow(Wd):
    """The coil runs in a soft bow from the bottom of the box to the figure, wherever that is."""
    A = spot(Wd, 'box', (0, 0, ZS[0]))
    E = spot(Wd, 'torso', T0 - (0, 0, .01))
    ua, ue = Wd['box'][0] @ Vector((0, 0, 1)), Wd['torso'][0] @ Vector((0, 0, 1))
    L = (E - A).length
    P = []
    for k in range(NS + 1):
        s_ = k / NS
        P.append(A * (2 * s_ ** 3 - 3 * s_ ** 2 + 1) + ua * (L * 1.1 * (s_ ** 3 - 2 * s_ ** 2 + s_)) + E * (3 * s_ ** 2 - 2 * s_ ** 3) + ue * (L * .9 * (s_ ** 3 - s_ ** 2)))
    out = {}
    for k in range(NS):
        h, t_ = (Vector(q) for q in m.bones[f'spring{k}'][:2])
        d0, d = t_ - h, P[k + 1] - P[k]
        out[f'spring{k}'] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(P[k] - h), scale=(1, max(d.length / d0.length, .02), 1))
    return out
m.hooks.append(follow)

# ---- the jester: a turned bust, a collar with points, a half-mask
def bust(t):
    a, z = t.around(), t.z
    hf = t.soft(t.wx)
    t.paint(WINE)
    lozenges(t, a, z, .095, .16)
    t.paint(GOLD, t.soft(.026 - z))
    t.paint(GOLD, t.soft(.020 - np.abs(t.wx)) * S(-t.n[:, 1], .2, .5))
    for zz in (.075, .145):
        t.paint(IVORY, t.soft(.020 - np.hypot(t.wx, t.wz - T0[2] - zz)) * (t.wy < 0))
    shade_all(t, .6, 1.6, .75, NIGHT)
m.add(lathe([(0, -.02), (.10, -.015), (.15, .01), (.165, .06), (.150, .13), (.115, .19), (.05, .225), (0, .23)], 30, 3).scale(1, .86, 1).move(*T0).use('bone').brush(bust), 'torso')
n = 16 * 5
A = np.linspace(0, 2 * np.pi, n, endpoint=False)
sp = .5 + .5 * np.cos(A * 8)
R0, R1 = .075, .17 + .115 * sp
rows = [np.stack([r * np.cos(A), .9 * r * np.sin(A), z_], 1) for r, z_ in ((R0, A * 0 + .035), ((R0 + R1) / 2, .040 + .012 * sp), (R1, .0 - .055 * sp))]
f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(2) for j in range(n)]
cl = velvet(Geo(np.concatenate(rows), f, sharp=180).solidify(.02))
def collar(t):
    a = np.arctan2(t.y / .9, t.x)
    k = (np.floor(a * 8 / (2 * np.pi) + .5) % 2)
    t.paint(IVORY).paint('#a02a52', k)
    r = np.hypot(t.x, t.y / .9)
    t.shade(.45, 1 - S(r, .08, .16), NIGHT)
m.add(cl.move(*(T0 + (0, 0, .20))).brush(collar), 'torso')
bells = None
for a in np.arange(8) * np.pi / 4:
    g = ball(.024, 10, 6).move(.285 * math.cos(a), .9 * .285 * math.sin(a), -.06)
    bells = g if bells is None else bells + g
m.add(bells.move(*(T0 + (0, 0, .20))).paint(GOLD).use('metal'), 'torso')
HC = np.array([0, -.03, 1.48])
def face(t):
    t.paint(IVORY)
    grain(t, 'z', .05, amount=.4)
    x, z = t.wx, t.wz - HC[2]
    fr = S(-t.n[:, 1], -.02, .15)
    # the half-mask: wine and gold over brow and nose
    mk = t.shape([(-.165, 1.555), (0, 1.60), (.165, 1.555), (.175, 1.455), (.105, 1.425), (.045, 1.45), (0, 1.425), (-.045, 1.45), (-.105, 1.425), (-.175, 1.455)])
    mr = t.shape([(-.165, 1.555), (0, 1.60), (.165, 1.555), (.175, 1.455), (.105, 1.425), (.045, 1.45), (0, 1.425), (-.045, 1.45), (-.105, 1.425), (-.175, 1.455)], grow=.014) - mk
    t.paint('#7a1a42', mk).paint(GOLD, mr).raise_(.007, np.clip(mk + mr, 0, 1))
    for sg in (1, -1):
        ey = [(sg * .025, 1.487), (sg * .070, 1.525), (sg * .128, 1.512), (sg * .080, 1.475)]
        t.paint(GOLD, t.shape(ey, grow=.014)).paint(NIGHT, t.shape(ey, grow=.003))
        t.paint(ROSE, t.soft(.030 - np.hypot(t.wx - sg * .092, t.wz - 1.392), .003) * fr * .9)
        t.shade(.6, t.line([(sg * .045, 1.375), (sg * .043, 1.318)], .009, res=1), UMBER)
    t.paint('#8c1d3c', t.line([(-.088, 1.392), (-.045, 1.367), (0, 1.360), (.045, 1.367), (.088, 1.392)], .019, taper=.6))
    t.paint(WINE, 1 - S(-t.n[:, 1], -.45, -.3))
    t.paint(GOLD, t.soft(.016 - np.abs(t.wz - 1.592)))
    t.paint(WINE, t.soft(t.wz - 1.606))
    shade_all(t, .6, 1.7, .85, '#8a3a34')
hd = lathe([(0, -.185), (.055, -.175), (.115, -.115), (.155, -.02), (.160, .06), (.135, .12), (.07, .155), (0, .16)], 34, 3, sharp=180).scale(1, .96, 1).move(*HC).use('bone')
m.add(hd.brush(face), 'head')
nose = tube([(0, -.165, 1.505), (0, -.215, 1.47), (0, -.265, 1.425), (0, -.268, 1.402)], [.014, .024, .021, .010], 12, 5, sharp=180).use('bone')
m.add(nose.brush(lacquer('#7a1a42', 'z', .4, 1.5, share=0)), 'head')
for sg in (1, -1):
    e = ball((.032, .012, .014), 14, 8).rot(0, -sg * 14, 0).rot(0, 0, sg * 22).move(sg * .078, -.168, 1.500)
    m.add(e.paint(LAMP).use(STRING), 'head')
# the cap: three horns with bells
def hornp(c, d):
    def fn(t):
        t.paint(c)
        k = np.abs(((t.z / .16) % 1) - .5) * 2
        t.paint(d, t.soft((k - .62) * .08))
        t.shade(.35, t.hollow, NIGHT)
        shade_all(t, .8, 1.7, .85, NIGHT)
    return fn
def cap(n0, a, b, c, col, d, mir):
    a, b, c = (np.array(q, float) for q in (a, b, c))
    g = velvet(tube([a - (b - a) * .18, a + (b - a) * .45 + (0, 0, .02), b, b * .4 + c * .6 + (b - a) * .10, c], [.125, .105, .078, .045, .016], 18, 6, sharp=180))
    t_ = g.p0[:, 2] / g.p0[:, 2].max()
    na, nb = (n0.replace('.L', 'a.L'), n0.replace('.L', 'b.L')) if '.L' in n0 else (n0 + 'a', n0 + 'b')
    k, h = S(t_, .42, .68), 1 - S(t_, .05, .30)
    for sg in ((1, -1) if mir else (1,)):
        gg = g if sg > 0 else g.mirrored()
        nm = [q if sg > 0 else q.replace('.L', '.R') for q in (na, nb)]
        m.own(gg.brush(hornp(col, d) if sg > 0 else hornp(d, col)), ['head', *nm], np.stack([h, (1 - h) * (1 - k), (1 - h) * k]))
        q = c * (sg, 1, 1)
        m.add(ball(.042, 14, 9).move(*q).paint(GOLD).use('metal'), nm[1])
cap(*HN[0], WINE, GOLD, False)
cap(*HN[1], WINE, IVORY, True)
# arms and gloves
def big(g, c, k=1.45):
    g.v = (g.v - c) * k + c
    return g
def sleeve(t):
    t.paint(WINE)
    L = float(t.z.max())
    k = np.floor(t.z / L * 4) % 2
    t.paint(IVORY, k)
    t.shade(.4, t.hollow, NIGHT)
for q, sg in (('.L', 1), ('.R', -1)):
    M = np.array([sg, 1, 1])
    a, b, c = np.array(SH) * M, np.array(EL) * M, np.array(WR) * M
    m.add(turned(a, b, [(0, .02), (.08, .042), (.5, .044), (.92, .032), (1, .015)], 14, 3).brush(sleeve), 'arm1' + q)
    m.add(knob(b, .036).brush(wood(every=.03)), 'arm1' + q)
    m.add(turned(b, c, [(0, .015), (.08, .032), (.45, .040), (.78, .050), (.97, .075), (1, .05)], 16, 3).brush(sleeve), 'arm2' + q)
    d = c - b
    d /= np.linalg.norm(d)
    s_ = np.cross(d, (0, 0, 1)) * sg
    pl_ = [tube([c, c + d * .055], [(.040, .034), (.052, .036)], 12, 3)]
    for j, w in enumerate((-.36, 0, .36)):
        e = d + s_ * w
        pl_.append(tube([c + d * .04 + s_ * w * .09, c + d * .11 + e * .02 + (0, 0, .012), c + d * .10 + e * .085 - (0, 0, .012)], [.022, .021, .014], 9, 4))
    pl_.append(tube([c + d * .02, c + d * .04 - s_ * .065 + (0, 0, .02), c + d * .095 - s_ * .085 + (0, 0, .03)], [.022, .021, .013], 9, 4))
    m.add(big(fuse(pl_, .009, 2, 1500), c).use('bone').brush(wood(lo=.5, every=.035, amount=.35)), 'hand' + q)

# ---- stage
C0 = np.array([0, .06, 2.16])
ends = cross_piece(m, C0, .60, .021)
m.solid('box', 6, (.7, .7, .6), (0, 0, BH / 2), [(x, y, .0) for x in (B, -B) for y in (B, -B)] + [(x, y, BH) for x in (B, -B) for y in (B, -B)], 0, fixed=True)
m.solid('torso', 1.0, (.3, .26, .28), T0 + (0, 0, .10), [T0 + q for q in ((.15, 0, .05), (-.15, 0, .05), (0, .15, .05), (0, -.15, .05))], .15)
m.solid('head', 1.0, (.32, .34, .36), HC, [HC + q for q in ((.16, 0, 0), (-.16, 0, 0), (0, .15, 0), (0, -.24, -.05), (0, 0, .16))], .16)
m.link('torso', 'box', T0, None, 80, 2.6, soft=1 / 260.)
m.loose.add('torso')
m.link('head', 'torso', m.bones['head'][0], None, 45, 1.6)
for q, sg in (('.L', 1), ('.R', -1)):
    M = np.array([sg, 1, 1])
    m.solid('arm1' + q, .15, (.24, .09, .12), None, [np.array(EL) * M], .04)
    m.solid('arm2' + q, .15, (.24, .16, .12), None, [np.array(WR) * M], .04)
    m.solid('hand' + q, .15, (.12, .14, .1), np.array(WR) * M + (sg * .06, -.05, .03), [np.array(WR) * M + (sg * .10, -.10, .04)], .05)
    m.link('arm1' + q, 'torso', np.array(SH) * M, None, 100, 1.2)
    m.link('arm2' + q, 'arm1' + q, np.array(EL) * M, None, 90, 1.2)
    m.link('hand' + q, 'arm2' + q, np.array(WR) * M, None, 55, 1.4)
    m.thread('hand' + q, 'hand' + q, np.array(WR) * M + (sg * .05, -.04, .045), 'cross', ends[0 if sg > 0 else 1], bead=.018)
    m.thread('head' + q, 'head', (sg * .15, .0, 1.565), 'cross', ends[2 if sg > 0 else 3])
for a, b in (('h0a', 'h0b'), ('h1a.L', 'h1b.L'), ('h1a.R', 'h1b.R')):
    m.solid(a, .10, (.2, .2, .2), None, [], 0)
    m.solid(b, .12, (.12, .12, .2), None, [m.bones[b][1]], 0)
    m.link(a, 'head', m.bones[a][0], None, 30, 5.)
    m.link(b, a, m.bones[b][0], None, 60, 2.2)

m.bone('fx_arc', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add(sweep_arc(.55, .92, 25, 200, LAMP, .8).rot(0, -20, 0).rot(0, 0, 40).move(0, -2.9, .85), 'fx_arc')
m.add(ripple(.7), 'fx_ring')
drapes(m, 1.8, 1.75, -.78, .04)

m.stance({})
OPEN = 108
lids = lambda keys: (lambda k: (lambda f: {'lid': dict(rot=(-k(f), 0, 0))}))(track(keys, 1, OPEN))
m.hang(150)
m.act('idle', 96, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, 0, .05), 24: (.05, 0, 0), 36: (.05, 0, .05), 48: (0, 0, 0), 60: (0, 0, .05), 72: (-.05, 0, 0), 84: (-.05, 0, .05), 96: (0, 0, 0)}, rot={0: (0, 0, 0), 24: (0, 9, 12), 48: (0, 0, 0), 72: (0, -9, -12), 96: (0, 0, 0)})},
      aim={'head': {0: (0, 0, 0), 24: (0, 12, 12), 72: (0, -12, -12), 96: (0, 0, 0)}}, bones=lids({0: OPEN}), loop=True)
m.act('attack', 70, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, .30, -.42), 15: (0, .34, -.46), 24: (0, -2.05, -.18), 28: (0, -2.22, -.22), 34: (0, -1.7, .05), 44: (0, -.35, .20), 54: (0, .06, .05), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (-16, 0, 0), 24: (20, 0, 0), 32: (0, 0, 0)}),
                         'box': dict(rot={0: (0, 0, 0), 12: (-5, 0, 0), 20: (9, 0, 0), 30: (10, 0, 0), 42: (-5, 0, 0), 52: (0, 0, 0)}, loc={0: (0, 0, 0), 20: (0, -.03, .02), 30: (0, -.05, .03), 42: (0, 0, .02), 52: (0, 0, 0)})},
      shift={'torso': {0: (0, 0, 0), 10: (0, .10, -.42), 15: (0, .10, -.46), 24: (0, -2.0, -.12), 29: (0, -2.1, -.14), 38: (0, -.9, .08), 48: (0, 0, 0)}}, aim={'torso': {0: (0, 0, 0), 12: (-14, 0, 0), 23: (58, 0, 0), 30: (44, 0, 0), 46: (0, 0, 0)}, 'head': {0: (0, 0, 0), 12: (12, 0, 0), 23: (-34, 0, 0), 30: (-22, 0, 0), 46: (0, 0, 0)},
           'arm1.L': {0: (0, 0, 0), 12: (30, 0, 40), 24: (0, 0, -66), 32: (0, 0, -60), 48: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (30, 0, -40), 24: (0, 0, 66), 32: (0, 0, 60), 48: (0, 0, 0)}}, grip={'arm1.L': {0: 1, 8: 9, 34: 9, 50: 1}, 'arm1.R': {0: 1, 8: 9, 34: 9, 50: 1}, 'torso': {0: 1, 10: 6, 34: 6, 50: 1}, 'head': {0: 1, 10: 5, 50: 1}},
      pull={k: {0: 0, 8: .3, 44: .3, 58: 0} for k in ('hand.L', 'hand.R')}, carry=('cross', {0: .6, 70: .9}), bones=lids({0: OPEN, 12: 118, 26: 96, 44: 116, 56: OPEN}), fx=[dict(bone='fx_arc', start=20, peak=25, hold=27, end=36), dict(bone='fx_ring', start=25, peak=32, hold=33, end=43)], hit=25)
m.act('defend', 66, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, .10, -.66), 44: (0, .10, -.66), 58: (0, 0, 0)})}, shift={'torso': {0: (0, 0, 0), 12: (0, .04, -.62), 44: (0, .04, -.62), 56: (0, 0, .05), 62: (0, 0, 0)}},
      aim={'head': {0: (0, 0, 0), 12: (16, 0, 0), 44: (16, 0, 0), 56: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 12: (0, 0, -40), 44: (0, 0, -40), 56: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (0, 0, 40), 44: (0, 0, 40), 56: (0, 0, 0)}}, carry=('cross', {0: .7}),
      bones=lambda f: {**lids({0: OPEN, 14: 74, 44: 74, 56: OPEN})(f), **draw_drapes(f, (6, 15), (44, 55))}, guard=(15, 44))
m.act('summon', 72, move={'cross': dict(loc={0: (0, 0, 1.0), 14: (0, 0, -.55), 38: (0, 0, -.55), 46: (0, 0, .26), 54: (0, 0, -.04), 64: (0, 0, 0)}), 'box': dict(loc={0: (0, 0, 1.9), 13: (0, 0, 0), 17: (0, 0, .06), 21: (0, 0, 0), 27: (0, 0, .05), 30: (0, 0, 0), 34: (0, 0, .07), 38: (0, 0, 0)}, rot={0: (8, 14, 0), 13: (0, 0, 0), 27: (0, 6, 0), 31: (0, 0, 0), 34: (0, -7, 0), 39: (0, 0, 0)})},
      shift={'torso': {0: (0, 0, -.90), 38: (0, 0, -.90), 45: (0, 0, .30), 52: (0, 0, -.05), 60: (0, 0, 0)}}, size={'torso': {0: (.16, .16, .16), 37: (.16, .16, .16), 43: (1, 1, 1)}}, reel={k: {0: 0, 39: 0, 48: 1} for k in m.threads}, carry=('box', {0: 1, 20: 0}), pull={'hand.L': {0: .6, 40: .6, 54: 0}, 'hand.R': {0: .6, 40: .6, 54: 0}},
      bones=lids({0: 0, 25: 0, 28: 9, 31: 0, 34: 14, 38: 0, 43: 128, 50: 98, 58: OPEN}), limp=40)
m.act('hit', 42, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .25, .02), 14: (0, .10, -.06), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-14, 10, 10), 28: (0, 0, 0)}), 'box': dict(rot={0: (0, 0, 0), 5: (-7, 0, 0), 12: (2, 0, 0), 18: (0, 0, 0)}, loc={0: (0, 0, 0), 5: (0, .05, .03), 14: (0, .03, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .05, 14: .05, 26: 2, 36: 1}},
      pull={k: {0: 0, 3: .5, 14: .5, 26: 0} for k in ('hand.L', 'hand.R')}, push={'torso': {0: (0, 0, 0), 1: (0, 95, 10), 5: (0, 0, 0)}, 'head': {0: (0, 0, 0), 1: (0, 70, 0), 4: (0, 0, 0)}}, bones=lids({0: OPEN, 6: 128, 16: 96, 26: OPEN}))
m.act('defeat', 84, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 26: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (0, 10, 0), 26: (0, -6, 0)}), 'box': dict(rot={0: (0, 0, 0), 26: (0, 0, 0), 34: (5, 3, 0), 40: (0, 0, 0)})}, cut={'hand.R': 6, 'hand.L': 10, 'head.R': 16, 'head.L': 21}, free={'cross': 30},
      shift={'torso': {0: (0, 0, 0), 18: (0, 0, 0), 34: (.05, -.42, -.55), 46: (.06, -.50, -.60)}}, aim={'torso': {0: (0, 0, 0), 18: (0, 0, 0), 34: (96, 0, 20)}}, grip={'*': {0: 1, 8: .4, 22: .04}, 'torso': {0: 1, 18: .6, 30: 1.2}}, bones=lids({0: OPEN, 26: OPEN, 34: 130, 40: 118, 46: 122}), end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=24, yaw=26, pitch=6, zoom=1.05), soft=0)
