"""relic_kitchen, Everything in Its Place: a black serving dome has opened into two shells, and between them the parts of a sandwich hover, each waiting for the next; the molten cheese in the middle is the one light.
idle: the parts breathe and turn; work: they drop and clap together, the shells swing in; rise: the closed dome comes up out of the card, springs open, the parts leap up.
  /opt/blender-venv/bin/python blender/props/relic_kitchen.py [try]"""
from deep import *
from kitchen import brioche, circle, forged, iron, matt, satin, seared, sesame, wet

p = Prop('relic_kitchen', 'Everything in Its Place', deck='Kitchen', accent='#ff8a1e')
R, OPEN = .50, 56
p.bone('root', (0, 0, 0), (0, 0, .1))
p.bone('shell.L', (R, 0, .05), (R, .2, .05), 'root'); p.bone('shell.R', (-R, 0, .05), (-R, .2, .05), 'root')
AT = dict(low=.07, patty=.295, core=.525, red=.675, top=.900)
SLIM = lambda g: g.scale(.84, .84, 1)
for n, z in AT.items():
    p.bone(n, (0, 0, z), (0, 0, z + .1), 'root')


# ---- the dome, in two halves; black outside, copper full of light inside
def half(q):
    na, nr = 17, 8; V, O, F = [], [], []
    for side, r in ((0, R), (1, R - .045)):
        for i in range(nr + 1):
            b = math.pi / 2 * i / nr
            for j in range(na):
                a = math.pi * (j / (na - 1) - .5); V.append((q * r * math.cos(b) * math.cos(a) if j not in (0, na - 1) else q * .004, r * math.cos(b) * math.sin(a), .05 + r * 1.06 * math.sin(b))); O.append((side, i / nr, j / (na - 1)))
    n = (nr + 1) * na; at = lambda s, i, j: s * n + i * na + j
    for i in range(nr):
        for j in range(na - 1):
            F += [(at(0, i, j), at(0, i, j + 1), at(0, i + 1, j + 1), at(0, i + 1, j)), (at(1, i, j), at(1, i + 1, j), at(1, i + 1, j + 1), at(1, i, j + 1))]
        F += [(at(0, i, 0), at(0, i + 1, 0), at(1, i + 1, 0), at(1, i, 0)), (at(0, i, na - 1), at(1, i, na - 1), at(1, i + 1, na - 1), at(0, i + 1, na - 1))]
    F += [(at(0, 0, j), at(1, 0, j), at(1, 0, j + 1), at(0, 0, j + 1)) for j in range(na - 1)]
    if q < 0:
        F = [f[::-1] for f in F]
    g = Geo(np.array(V), F, sharp=50); g.p0 = np.array(O); return g


def dome(t):
    rim = np.minimum(np.minimum(t.z, 1 - t.z) * 1.7, t.y * .9); inn = (t.x > .5).astype(np.float32)
    t.paint(t.ramp(t.y, [(0, '#7a2c0a'), (.45, '#d8691a'), (1, '#ffb04a')]), inn)
    t.paint('#f6b25a', t.soft(.045 - rim, .006)).paint('#1a0c08', t.band(rim, .062, .020, .005) * (1 - inn))
    for y in (.36,):
        t.paint('#c8762c', t.band(t.y, y, .035, .006) * (1 - inn))


for q, n in ((1, 'shell.L'), (-1, 'shell.R')):
    p.add(iron(half(q), lambda t: (forged(t), dome(t))), n)

# ---- the parts
N = 30; ang = np.linspace(0, 2 * np.pi, N, endpoint=False)
lo = lathe([(0, .145), (.33, .145), (.375, .135), (.395, .09), (.375, .03), (.30, 0), (0, 0)], N, 1, 180)


def low_p(t):
    brioche(t, -.03, .20, 3); q = np.hypot(t.x, t.y); t.paint(t.ramp(q, [(.28, '#ffdc98'), (.36, '#c07a30')]), smoothstep(t.n[:, 2], .5, .8)); t.shade(.2, 1., '#6a3112')


p.add(SLIM(wet(lo, low_p)).move(0, 0, AT['low']), 'low')
pa = lathe([(0, .125), (.34, .125), (.395, .100), (.41, .060), (.39, .020), (.34, 0), (0, 0)], N, 1, 180); a = np.arctan2(pa.v[:, 1], pa.v[:, 0]); pa.v[:, :2] *= .94 * (1 + .022 * np.sin(a * 7) + .014 * np.sin(a * 12 + 1))[:, None]
p.add(SLIM(matt(pa, lambda t: seared(t, .4, 5))).move(0, 0, AT['patty']), 'patty')

# the cheese: a square slice, molten, its corners hanging; the light
V, O, F = [], [], []; nc = 40; ac = np.linspace(0, 2 * np.pi, nc, endpoint=False)
edge = .47 / np.maximum(np.abs(np.cos(ac - .5)), np.abs(np.sin(ac - .5))) ** .85; drip = np.maximum(0, np.sin(ac * 5 + 1.2)) ** 3 * .065
prof = [(0, .022), (.45, .022), (.80, .020), (1, .008), (1, -.020), (.80, -.022), (.45, -.022), (0, -.022)]
for k, h in prof:
    r = edge * k; sag = np.maximum(0, r - .42) * 1.5 + drip * smoothstep(np.full(nc, k), .8, 1)
    r = np.where(r > .42, .42 + (r - .42) * .34, r); V += list(np.stack([r * np.cos(ac), r * np.sin(ac), h - sag], 1)); O += [(k, h, 0)] * nc
F = [(i * nc + j, i * nc + (j + 1) % nc, (i + 1) * nc + (j + 1) % nc, (i + 1) * nc + j)[::-1] for i in range(len(prof) - 1) for j in range(nc)]
g = Geo(np.array(V), F, sharp=180)
if g.normals()[nc * 2][2] < 0:
    g.f = [f[::-1] for f in g.f]


def light(t):
    q = np.hypot(t.wx, t.wy); t.paint(t.ramp(q, [(0, '#fff2b8'), (.26, '#ffd050'), (.42, '#ff9a18'), (.50, '#ff7a0c')]))


p.add(SLIM(g).move(0, 0, AT['core']).paint('#ffc040').use('glow:#ff9a1e').brush(light), 'core')

# tomato and leaf as one part
rd = lathe([(0, .070), (.33, .070), (.375, .050), (.385, .035), (.375, .015), (.33, 0), (0, 0)], 26, 1, 180)


def red(t):
    q = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); t.paint(t.ramp(t.n[:, 2], [(-1, '#7c0c12'), (0, '#c01c18'), (1, '#d8301e')])); f = smoothstep(np.abs(t.n[:, 2]), .5, .8)
    c = t.soft(.105 - np.hypot(q - .20, (np.abs((a / 6.2832 * 6) % 1 - .5)) * 6.2832 / 6 * q * 1.0) * 1.0, .01) * f; t.paint('#8c1210', c).paint('#ffb45a', c * t.soft(.018 - np.hypot(q - .22, (np.abs((a / 6.2832 * 12) % 1 - .5)) * 6.2832 / 12 * q), .006)); t.light(.4, t.band(q, .345, .03, .01) * f, '#ff9a78')


p.add(SLIM(wet(rd, red)).move(0, 0, AT['red'] + .055), 'red')
V, F, O = [], [], []; nl = 48; al = np.linspace(0, 2 * np.pi, nl, endpoint=False)
for k, s in ((.62, 1), (.86, 1), (1.0, 1), (1.0, -1), (.86, -1), (.62, -1)):
    r = .455 * k * (1 + .05 * np.sin(al * 5 + 1) * (k > .7)); z = .082 + .008 * s + np.sin(al * 9) * .045 * smoothstep(np.full(nl, k), .65, 1) - .03 * (k > .9); V += list(np.stack([r * np.cos(al), r * np.sin(al), z], 1)); O += [(k, x, s) for x in al]
g = Geo(np.array(V), [(i * nl + j, (i + 1) * nl + j, (i + 1) * nl + (j + 1) % nl, i * nl + (j + 1) % nl) for i in range(5) for j in range(nl)], sharp=180); g.p0 = np.array(O)
if g.normals()[nl][2] < 0:
    g.f = [f[::-1] for f in g.f]
p.add(satin(SLIM(g), lambda t: (t.paint(t.ramp(t.x, [(.6, '#a8c860'), (.8, '#4f8a34'), (1, '#1f5a2c')])), t.light(.35, t.soft(np.sin(np.arctan2(t.wy, t.wx) * 24) - .75, .15), '#cfe89a'))).move(0, 0, AT['red'] - .055), 'red')

tp = lathe([(0, .300), (.12, .292), (.24, .255), (.335, .185), (.390, .100), (.398, .050), (.375, .008), (.33, 0), (0, 0)], 32, 1, 180)


def crown(t):
    brioche(t, .0, .27, 7); un = t.soft(-t.n[:, 2] - .6, .1); t.paint('#ffd890', un); sesame(t, .085, .021, 3, smoothstep(t.n[:, 2], .25, .5))


p.add(SLIM(wet(tp, crown)).move(0, 0, AT['top']), 'top')

# ---- moves
Z = (0, 0, 0)
DOWN = dict(low=0, patty=-.080, core=-.150, red=-.245, top=-.345)               # how far each part falls until it lies on the one below


def pose(open_=OPEN, near=0., lift=(0, 0, 0, 0, 0), turn=(0, 0, 0, 0, 0), size=1., flat=1., glow=1., all_=1., up=0.):
    k = {'root': dict(scale=max(all_, 1e-3), loc=(0, 0, up)), 'shell.L': dict(rot=(0, open_, 0)), 'shell.R': dict(rot=(0, -open_, 0))}
    for i, n in enumerate(AT):
        s = max(size, 1e-3) * (glow if n == 'core' else 1)
        k[n] = dict(loc=(0, 0, DOWN[n] * near + lift[i]), rot=(0, 0, turn[i]), scale=(s / flat ** .5, s * flat, s / flat ** .5))
    return k


S = lambda f, i: math.sin(2 * math.pi * f / 120 + i * .8)
idle = lambda f: pose(open_=OPEN + 2.5 * S(f, 0), lift=[(0, .012, .016, .020, .028)[i] * (S(f, i) - S(0, i)) for i in range(5)], turn=[(3, -5, 7, -8, 10)[i] * (S(f, i + 1) - S(0, i + 1)) for i in range(5)], glow=1 + .025 * (S(f, 2) - S(0, 2)))
p.clip('idle', 120, {f: idle(f) for f in range(0, 121, 5)}, loop=True)
p.clip('rise', 18, {f: pose(open_=key(f, (0, 0), (7, 0), (13, OPEN + 1), (18, OPEN)), near=key(f, (0, 1.0), (8, 1.0), (14, -.04), (18, 0)), size=key(f, (0, .60), (8, .62), (14, 1.02), (18, 1)), lift=[v * key(f, (0, 1), (8, 1), (13, 0), (18, 0)) for v in (0, -.03, -.10, -.12, -.23)], glow=key(f, (0, .6), (9, .8), (13, 1.2), (18, 1)), up=key(f, (0, -.95), (6, .05), (8, 0), (18, 0)), all_=key(f, (0, .8), (6, 1), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: pose(open_=key(f, (0, OPEN), (4, OPEN + 1), (9, OPEN - 26), (14, OPEN - 24), (24, OPEN)), near=key(f, (0, 0), (4, -.05), (9, 1.0), (14, 1.0), (20, -.03), (24, 0)), flat=key(f, (0, 1), (7, 1.05), (9, .80), (12, 1.06), (15, 1), (24, 1)),
                            glow=key(f, (0, 1), (4, 1.04), (9, .86), (14, .88), (24, 1)), turn=[t * key(f, (0, 0), (9, 1), (14, 1), (24, 0)) for t in (0, 20, -25, 30, -35)]) for f in range(25)}, hit=9)

if __name__ == '__main__':
    p.done(512, [('rise', .34), ('idle', 0.), ('work', .30), ('work', .60)], (90, 100 / 420), (0, 0, .55), 1.75, ao_dist=.2, box=.72)
