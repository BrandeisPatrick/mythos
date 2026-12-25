"""relic_arcade (the Pixel deck), Twice Risen: a black fist of cubes breaks up out of the floor and holds the last life, a burning heart. When the deck's power works the fist closes, the heart breaks in
two, and in the next instant it is whole again and larger.  Clips: rise 0.6 s, idle 4 s, work 0.8 s."""
from deep import *

U = .0525                                                       # one cube
p = Prop('relic_arcade', 'Twice Risen')
p.bone('root', (0, 0, 0), (0, 0, .2)); p.bone('arm', (0, 0, 0), (0, 0, .35), 'root')
HC = A(0, 0, 16.6 * U)
p.bone('heart', HC, HC + A(0, 0, .2), 'root')
for n_, x in (('hl', -.17), ('hr', .17)):
    p.bone(n_, HC + A(x, 0, 0), HC + A(x, 0, .15), 'heart')
PAL = {'b': ['#07070d', '#10121c', '#1c2030', '#2c3348', '#56648a'], 'k': ['#04040a', '#0a0b12', '#12141f', '#1c2030', '#343c54'], 'g': ['#20263a', '#333c56', '#4d5a7c', '#7484ac', '#b4c4e4'], 'w': ['#7a8098', '#b0b8d0', '#dde4f2', '#f6f9ff', '#ffffff'],
       'h': ['#8a0a34', '#d01450', '#ff2a68', '#ff5a88', '#ffa0b8'], 'r': ['#5a0420', '#8a0a30', '#c0143f', '#e83060', '#ff7a98'], 'i': ['#ff8aa8', '#ffc0d0', '#ffe8ee', '#ffffff', '#ffffff']}


def cubes(cells, mat='metal'):
    """{(x, y, z): letter} -> one skin of large flat faces; the picture shows every single cube, so it costs next to nothing."""
    V, F, O = [], [], []
    for ax in range(3):
        a, b = [q for q in range(3) if q != ax]
        for s in (1, -1):
            by = {}
            for c in cells:
                n = list(c); n[ax] += s
                if tuple(n) not in cells:
                    by.setdefault(c[ax], set()).add((c[a], c[b]))
            for lv, left in by.items():
                while left:
                    u0, v0 = min(left); u1 = u0
                    while (u1 + 1, v0) in left: u1 += 1
                    v1 = v0
                    while all((u, v1 + 1) in left for u in range(u0, u1 + 1)): v1 += 1
                    left -= {(u, v) for u in range(u0, u1 + 1) for v in range(v0, v1 + 1)}
                    q = []
                    for u, v in ((u0 - .5, v0 - .5), (u1 + .5, v0 - .5), (u1 + .5, v1 + .5), (u0 - .5, v1 + .5)):
                        x = [0, 0, 0]; x[ax], x[a], x[b] = lv + .5 * s, u, v; q.append(x)
                    nrm = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
                    if nrm[ax] * s < 0: q = q[::-1]
                    F.append(tuple(range(len(V), len(V) + 4))); V += q; O += q
    g = Geo(np.array(V, float) * U, F, sharp=180); g.p0 = np.array(O, float)
    lo = np.min(list(cells), 0) - 1; G = np.zeros(np.max(list(cells), 0) - lo + 3, int); L = sorted(set(cells.values()))
    for c, l in cells.items(): G[tuple(np.subtract(c, lo))] = L.index(l) + 1
    C5 = np.array([[[int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)] for h in PAL[l]] for l in L])

    def art(t):
        P = np.stack([t.x, t.y, t.z], 1); n = t.n; ax = np.abs(n).argmax(1); I = np.arange(len(P)); sg = np.sign(n[I, ax]); Q = P.copy(); Q[I, ax] -= .5 * sg
        q = np.round(Q).astype(int); g_ = G[tuple(np.clip(q - lo, 0, np.array(G.shape) - 1).T)]; g_ = np.maximum(g_ - 1, 0)
        tone = np.where(ax == 2, np.where(sg > 0, 3, 0), np.where(ax == 1, 2, 1)); tone = np.clip(tone + ((q @ [7, 13, 5]) % 5 == 0), 0, 4)       # lit from above, one cube in five a shade lighter
        o = np.abs(P - np.round(Q)); o[I, ax] = 0; e = .5 - o.max(1)
        for l in range(len(L)):
            for k in range(5):
                t.paint(PAL[L[l]][k], ((g_ == l) & (tone == k)) * 1.)
        t.shade(.55, smoothstep(-e, -.10, -.03), '#020208').raise_(-.006, smoothstep(-e, -.10, -.03)); t.light(.22, smoothstep(-np.abs(e - .15), -.05, 0) * (sg > 0) * (ax == 2), '#ffffff')
    return g.use(mat).surface('smooth').paint('#1c2030').brush(art)


def limb(cells, pts, rad, l, sy=1.):
    for (a, b), (r0, r1) in zip(zip(pts[:-1], pts[1:]), zip(rad[:-1], rad[1:])):
        a, b = A(*a), A(*b); lo, hi = np.floor(np.minimum(a, b) - max(r0, r1) - 1).astype(int), np.ceil(np.maximum(a, b) + max(r0, r1) + 1).astype(int)
        X = np.stack(np.meshgrid(*(np.arange(i, j + 1) for i, j in zip(lo, hi)), indexing='ij'), -1).reshape(-1, 3); d = b - a; t = np.clip(((X - a) @ d) / (d @ d), 0, 1)
        for c in X[np.linalg.norm((X - a - t[:, None] * d) / A(1, sy, 1), axis=1) <= r0 + (r1 - r0) * t]: cells.setdefault(tuple(int(q) for q in c), l)


# ---- the arm: a gauntlet with a thorned cuff, and broken floor round it
arm = {}
for k in range(6):                                              # the cuff first, so that its colour wins
    a = 2 * math.pi * k / 6 + math.pi / 6; d = A(math.cos(a), math.sin(a), 0); limb(arm, [d * 5 + A(0, 0, 4), d * 7.4 + A(0, 0, 7)], [1.4, .4], 'g')
for x in range(-7, 8):
    for y in range(-7, 8):
        r = math.hypot(x, y)
        for z in (3, 4):
            if 3 < r <= 5.6: arm[x, y, z] = 'g'
limb(arm, [(0, 0, -5), (0, 0, 3), (0, 0, 8)], [4.2, 3.6, 3.2], 'b'); limb(arm, [(0, 0, 8), (0, 0, 9.4)], [4.6, 5.2], 'b', .86)
p.add(cubes(arm), 'arm')
rub, R0 = {}, np.random.RandomState(5)
for k in range(11):
    a = 2 * math.pi * k / 11 + .2; r = 8.6 + 2.2 * R0.rand(); w, h = R0.randint(2, 4), R0.randint(1, 4); x0, y0 = int(round(math.cos(a) * r)), int(round(math.sin(a) * r * .92))
    for x in range(w):
        for y in range(R0.randint(2, 4)):
            for z in range(-1, h - (x == w - 1)): rub[x0 + x - 1, y0 + y - 1, z] = 'kb'[k % 2]
p.bone('rubble', (0, 0, 0), (0, 0, .1), 'root'); p.add(cubes(rub), 'rubble')
# ---- five fingers with pale claws; the heart is seen from the front and from behind
FA = [(-8, 1.), (188, 1.), (58, .84), (122, .84), (270, .62)]
FB = []
for i, (deg, k) in enumerate(FA):
    a = math.radians(deg); d = A(math.cos(a), math.sin(a), 0); H = 9
    w = [d * 3.6 + A(0, 0, 8.6), d * 7.6 + A(0, 0, 10.6), d * 9.0 + A(0, 0, 10.6 + 5.4 * k), d * 7.4 + A(0, 0, 10.6 + 10.4 * k)]; f_ = {}
    limb(f_, [w[2] * .35 + w[3] * .65, w[3], w[3] - d * 1.4 + A(0, 0, 2.2 * k)], [1.25, .95, .5], 'w'); limb(f_, w[:3], [1.7, 1.75, 1.55], 'b'); limb(f_, w[2:], [1.55, 1.2], 'b')
    for c in list(f_):                                          # a steel knuckle on every joint
        if min(np.linalg.norm(A(*c) - w[1] - d * 1.0), np.linalg.norm(A(*c) - w[2] - d * 1.0)) < 1.35 and f_[c] == 'b': f_[c] = 'g'
    j = (d * 4.4 + A(0, 0, 9)) * U; p.bone(f'f{i}', j, j + A(0, 0, .2), 'arm'); p.add(cubes(f_), f'f{i}'); FB.append(d)
# ---- the heart
ROWS = ['..XXX...XXX..', '.XXXXX.XXXXX.', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX', 'XXXXXXXXXXXXX', '.XXXXXXXXXXX.', '..XXXXXXXXX..', '...XXXXXXX...', '....XXXXX....', '.....XXX.....', '......X......']
SPLIT = [0, 1, 0, -1, 0, 1, 1, 0, -1, 0, 0]
half = ({}, {})
for r, row in enumerate(ROWS):
    for c, ch in enumerate(row):
        if ch != 'X': continue
        x, z = c - 6, 22 - r; e = min([abs(r - r2) + abs(c - c2) for r2 in range(-1, 12) for c2 in range(-1, 14) if not (0 <= r2 < 11 and 0 <= c2 < 13 and ROWS[r2][c2] == 'X')])
        for y in range(-min(e, 3) + 0, min(e, 3) + 1) if e > 1 else (0,):
            l = 'r' if e == 1 else 'h'
            if (c, r) in ((2, 2), (3, 2), (2, 3)) and y < 0 or (c, r) in ((10, 2), (9, 2), (10, 3)) and y > 0: l = 'i'
            half[0 if x < SPLIT[r] else 1][x, y, z] = l
for h, b in zip(half, ('hl', 'hr')): p.add(cubes(h, 'glow:#ff2a68'), b)

# ---- moves
def close(i, deg):
    """A finger turns about the line that touches the palm; + closes it over the heart."""
    import mathutils
    d = FB[i]; e = mathutils.Matrix.Rotation(math.radians(-deg), 4, mathutils.Vector((-d[1], d[0], 0))).to_euler('XYZ')
    return tuple(math.degrees(x) for x in e)


def pose(grip=0., z=0., arm=1., heart=1., split=0., turn=0., bob=0., rub=1., tilt=0.):
    return {'arm': dict(loc=(0, 0, z), scale=arm, rot=(0, 0, 0)), 'rubble': dict(scale=max(rub, 1e-4), loc=(0, 0, 0)), 'heart': dict(loc=(0, 0, z + bob), scale=max(heart, 1e-4), rot=(0, 0, turn)),
            'hl': dict(loc=(-split, 0, -split * .35), rot=(0, -split * 110, 0)), 'hr': dict(loc=(split, 0, split * .25), rot=(0, split * 90, 0)), **{f'f{i}': close(i, grip * (1. if i < 4 else .7)) for i in range(5)}}


p.clip('rise', 18, {f: pose(grip=key(f, (0, 30), (8, 30), (13, -9), (18, 0)), z=key(f, (0, -1.45), (7, .10), (11, 0), (18, 0)), heart=key(f, (0, .3), (8, .35), (14, 1.18), (18, 1)), rub=key(f, (0, .0), (3, .2), (7, 1.12), (11, 1), (18, 1)), turn=key(f, (0, -90), (18, 0))) for f in range(19)})
beat = lambda f: 1 + .085 * sum(max(0, 1 - abs((f % 60) - c) / 5) * k for c, k in ((8, 1.), (19, .6)))
p.clip('idle', 120, {f: pose(grip=2.5 * math.sin(2 * math.pi * f / 120), heart=beat(f), turn=16 * math.sin(2 * math.pi * f / 120), bob=.016 * math.sin(2 * math.pi * f / 60)) for f in range(0, 121, 3)}, loop=True)
p.clip('work', 24, {f: pose(grip=key(f, (0, 0), (5, 15), (9, 14), (14, -13), (24, 0)), heart=key(f, (0, 1), (5, .84), (9, .95), (15, 1.34), (19, 1.28), (24, 1)), split=key(f, (0, 0), (4, 0), (7, .15), (10, .17), (13, 0), (24, 0)), bob=key(f, (0, 0), (5, -.03), (15, .08), (24, 0))) for f in range(25)}, hit=14)

if __name__ == '__main__':
    p.done(512, [('rise', .27), ('idle', .3), ('work', .30), ('work', .50)], (90, 90 / 420), (0, 0, .60), 1.55, ao_dist=.2, box=.8)
