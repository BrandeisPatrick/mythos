"""Trooper: Landing Zone Nine. A pad of pale concrete on a scorched plain in the morning; drop capsules have opened round it like flowers of armour, banners stand, and walking fortresses wade through amber dust."""
from ground import *

sharp_ = lambda d, w=0.035: 1 - ease(d, -w, w)  # a shape from its distance: 1 inside


def coat(name, low, high, z0, z1, rough=0.55, metal=0.0):
    """Paint that is dusty and dark at the foot, light at the shoulder."""
    m = plain(name, high, metal, rough); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g, s, r, x = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMix')
    r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = z0, z1; x.data_type = 'RGBA'; x.inputs[6].default_value, x.inputs[7].default_value = rgb(low), rgb(high)
    L(g.outputs['Position'], s.inputs[0]); L(s.outputs[2], r.inputs['Value']); L(r.outputs[0], x.inputs[0]); L(x.outputs[2], p.inputs['Base Color']); return m


def shell(g, c, k, turn, a, prof, w, thick, open_, lean=0.0, m=7):
    """One door of a capsule: a piece of its round wall, folded outwards about its foot. prof: (radius, height) from the hinge up."""
    R0, H0 = prof[0]; pr = np.array(prof, float); d = np.gradient(pr, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); inner = pr + np.stack([-d[:, 1], d[:, 0]], -1) * thick; rows = []; co, so = math.cos(open_), math.sin(open_); t = np.linspace(-w, w, m)
    for (r, h), (q, j) in zip(pr, inner):
        P = np.concatenate([np.stack([r * np.cos(t), r * np.sin(t), t * 0 + h], -1), np.stack([q * np.cos(t[::-1]), q * np.sin(t[::-1]), t * 0 + j], -1)]); u, v = P[:, 0] - R0, P[:, 2] - H0
        X, Z = R0 + u * co + v * so, H0 + v * co - u * so; A = a + turn; rows.append(np.stack([c[0] + k * (X * math.cos(A) - P[:, 1] * math.sin(A)), c[1] + k * (X * math.sin(A) + P[:, 1] * math.cos(A)), c[2] + k * Z], -1))
    g.grid(rows, (False, True), (True, True))


def capsule(M, x, y, z, k=1.0, turn=0.0, n=4, open_=1.75, shut=()):
    """A drop capsule that has landed: heat shield, folded doors, a lit core under its nose cap. shut: doors that stayed closed."""
    c = (x, y, z); hi = 24 if k > 1.3 else 18; w = math.pi / n - 0.05
    M['iron'].lathe([(1.0 * k, -0.3 * k), (1.9 * k, 0.1 * k), (2.25 * k, 0.42 * k), (2.2 * k, 0.6 * k), (1.9 * k, 0.74 * k), (0.6 * k, 0.78 * k)], c, hi)
    M['iron'].lathe([(0.98 * k, 0.6 * k), (0.86 * k, 1.0 * k), (0.8 * k, 3.7 * k), (1.0 * k, 4.0 * k), (1.0 * k, 4.2 * k)], c, 12)
    M['glow'].lathe([(0.9 * k, 1.35 * k), (0.96 * k, 1.42 * k), (0.93 * k, 3.1 * k), (0.86 * k, 3.18 * k)], c, 12)
    for i in range(4): a = turn + (i + 0.5) * T / 4; M['iron'].box((x + 0.9 * k * math.cos(a), y + 0.9 * k * math.sin(a), z + 0.7 * k), (0.34 * k, 0.5 * k, 3.1 * k), a, 0.05 * k)
    M['olive'].lathe([(1.0 * k, 4.08 * k), (1.26 * k, 4.16 * k), (1.22 * k, 4.62 * k), (0.98 * k, 5.12 * k), (0.6 * k, 5.52 * k), (0.02, 5.7 * k)], c, hi); M['yellow'].lathe([(1.25 * k, 4.28 * k), (1.32 * k, 4.32 * k), (1.3 * k, 4.52 * k), (1.23 * k, 4.58 * k)], c, hi)
    P = [(2.0, 0.72), (2.14, 1.1), (2.18, 1.7), (2.0, 2.5), (1.62, 3.3), (1.06, 3.95)]; 
    for i in range(n):
        o = 0.04 if i in shut else open_ + 0.09 * math.sin(i * 2.4 + x); a = i * T / n
        shell(M['olive'], c, k, turn, a, P, w, 0.2, o); q = Geo()
        r0, h0 = P[0]; co, so = math.cos(o), math.sin(o)  # what lies on the door turns about the same hinge
        for g, prof, ww, lift in ((M['lining'], [(p[0] - 0.19, p[1] + 0.02) for p in P[1:-1]], w * 0.72, 0.07), (M['yellow'], [(2.2, 1.32), (2.225, 1.5), (2.225, 1.68), (2.2, 1.86)], w * 1.004, 0.1)):
            s = len(g.v); shell(g, (0, 0, 0), 1, 0, 0, prof, ww, lift, 0, m=5); V = np.array(g.v[s:]); u, v = V[:, 0] - r0, V[:, 2] - h0; X, Z = r0 + u * co + v * so, h0 + v * co - u * so; A = a + turn; g.v[s:] = [tuple(p) for p in np.stack([x + k * (X * math.cos(A) - V[:, 1] * math.sin(A)), y + k * (X * math.sin(A) + V[:, 1] * math.cos(A)), z + k * Z], -1)]


def walker(M, x, y, z, k, turn):
    """A fortress on six legs, far out in the dust: a broad shell, a keep on its back, one long gun."""
    c, s = math.cos(turn), math.sin(turn); at = lambda f, d, u: (x + k * (f * c - d * s), y + k * (f * s + d * c), z + k * u)
    M['hull'].lathe([(1.2 * k, 5.2 * k), (3.4 * k, 5.6 * k), (4.3 * k, 6.3 * k), (4.2 * k, 6.9 * k), (3.3 * k, 8.1 * k), (1.9 * k, 8.8 * k), (0.02, 9.0 * k)], (x, y, z), 18, squash=(1.25, 0.9), turn=turn)
    M['hull2'].lathe([(1.7 * k, 8.5 * k), (1.6 * k, 10.0 * k), (1.95 * k, 10.3 * k), (1.95 * k, 11.0 * k), (1.1 * k, 11.7 * k), (0.02, 11.9 * k)], (x, y, z), 12, squash=(1.2, 1.0), turn=turn)
    M['hull2'].tube([at(1.4, 0, 10.6), at(5.2, 0, 11.0), at(7.2, 0, 11.2)], np.array([0.5, 0.32, 0.36]) * k, 8); M['hull2'].tube([at(-1.6, 0.6, 11), at(-1.7, 0.6, 15)], np.array([0.14, 0.06]) * k, 5)
    for i, f in enumerate((3.4, 0.0, -3.4)):
        for d in (-1, 1): M['hull2'].tube([at(f * 0.8, d * 2.8, 6.2), at(f * 1.12, d * 5.2, 7.4), at(f * 1.3 + 0.4 * (-1) ** i * d, d * 6.1, 3.6), at(f * 1.35 + 0.8 * (-1) ** i * d, d * 6.3, 0.4)], np.array([0.75, 0.95, 0.6, 0.72]) * k, 7, smooth=2); M['hull2'].lathe([(1.4 * k, 0), (1.3 * k, 0.5 * k), (0.6 * k, 0.9 * k)], at(f * 1.35 + 0.8 * (-1) ** i * d, d * 6.3, 0), 8)
    for i in range(3): M['glow'].box(at(5.1 - i * 0.02, (i - 1) * 1.3, 6.45), (0.5 * k, 0.8 * k, 0.32 * k), turn, 0)


def standard(M, cloth, mark, bone, x, y, z, a, h, w):
    """A tall banner with the sign of the landing: a wedge that falls between two wings, three bars above it."""
    fx, fy, sx, sy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a); H = h * 0.74
    def sheet(g, P, lift):  # P: rows of (across -1..1, down 0..1); both faces are made
        P = np.asarray(P, float); u, v = P[..., 0], P[..., 1]; d = 0.3 + 0.14 * np.sin(u * 3.4 + v * 3.2 + x) * v; zz = z + h - 0.35 - v * H
        for o in (-lift, 0.05 + lift): Q = np.stack([x + sx * u * w / 2 + fx * (d + o), y + sy * u * w / 2 + fy * (d + o), zz], -1); f = -1 if o > 0 else 1; g.grid(Q[:, ::f], t=np.stack([u, v ** 1.5], -1)[:, ::f])
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 9)); v = v * (1 - 0.1 * (1 - np.abs(u))) ; sheet(cloth, np.stack([u, v], -1), 0.0)
    for v0, v1 in ((0.03, 0.07), (0.8, 0.84)): sheet(bone, [[(q, t - 0.1 * t * (1 - abs(q))) for q in np.linspace(-1, 1, 7)] for t in (v0, v1)], 0.02)
    A = w / H / 2; [sheet(mark, [[(l, c_ - A * 0.09), (r, c_ - A * 0.09)], [(l, c_ + A * 0.09), (r, c_ + A * 0.09)]], 0.03) for c_, l, r in ((0.2, -0.3, 0.3), (0.255, -0.3, 0.3))]
    sheet(mark, [[(-0.3, 0.32), (0, 0.32), (0.3, 0.32)], [(-0.3, 0.44), (0, 0.44), (0.3, 0.44)], [(-0.02, 0.44 + A * 0.75), (0, 0.44 + A * 0.75), (0.02, 0.44 + A * 0.75)]], 0.03)
    for q in (-1, 1): sheet(mark, [[(q * 0.4, 0.38), (q * 0.86, 0.32)][::q], [(q * 0.4, 0.44), (q * 0.7, 0.4)][::q]], 0.03); sheet(mark, [[(q * 0.4, 0.46), (q * 0.7, 0.42)][::q], [(q * 0.28, 0.44 + A * 0.36), (q * 0.42, 0.44 + A * 0.36)][::q]], 0.03)
    M['iron'].tube([(x, y, z - 1.5), (x, y, z + h)], 0.11, 7); M['iron'].tube([(x + sx * q * w * 0.56 + fx * 0.3, y + sy * q * w * 0.56 + fy * 0.3, z + h - 0.3) for q in (-1, 1)], 0.09, 6); M['yellow'].lathe([(0.02, 0), (0.24, 0.24), (0.02, 0.62)], (x, y, z + h), 6)


def trail(k, a, b, col, much, w0=0.0012, w1=0.012):
    """A line of vapour across the sky from direction a to b, thin and bright where the capsule is (b)."""
    a, b = (np.array(q, np.float32) / np.linalg.norm(q) for q in (a, b)); n = np.cross(a, b); n /= np.linalg.norm(n); e = np.cross(n, a); ang = np.arctan2(k.d @ e, k.d @ a); end = math.atan2(b @ e, b @ a); t = np.clip(ang / end, 0, 1); off = np.abs(k.d @ n + 0.004 * np.sin(ang * 40) * (1 - t)); w = w1 + (w0 - w1) * t
    k.lay(col, (much * t ** 1.4 * np.exp(-(off / w) ** 2) * ((ang > 0) & (ang < end))).astype(np.float32))


def markings(x, y):
    """What is painted and burnt onto the pad."""
    o = np.zeros(x.shape + (4,), np.float32); r, a = np.hypot(x, y), np.arctan2(y, x)
    def lay(c, m): k = np.clip(m, 0, 1)[..., None].astype(np.float32); o[..., :3] = mix(o[..., :3], lin(c), k / np.maximum(k + o[..., 3:] * (1 - k), 1e-4)); o[..., 3:] = k + o[..., 3:] * (1 - k)
    six = np.maximum.reduce([x * math.cos(i * T / 8) + y * math.sin(i * T / 8) for i in range(8)])  # distance to the sides of the octagon
    lay('#b4a686', 0.5 * ease(six, 11.2, 11.4)); burn = fbm(np.stack([np.cos(a) * 2.2, np.sin(a) * 2.2, r * 0.09], -1), 3, 4); lay('#2c241c', 0.6 * ease(six + 3.4 * burn, 11.6, 14.6))
    for u, v, q in ((-9.8, 8.6, 1.9), (10.4, -7.8, 2.2), (9.6, 9.4, 1.5)): d = np.hypot(x - u, y - v); lay('#2a221c', 0.4 * np.exp(-(d / q) ** 2 * (1 + 0.8 * burn)))
    side = np.abs(((a / (T / 8)) + 0.5) % 1 - 0.5) * T / 8 * r; edge = np.maximum(np.abs(six - 12.55) - 0.28, side - 2.5); lay('#3a362c', 0.8 * sharp_(edge)); lay('#dca82c', 0.85 * sharp_(np.maximum(edge + 0.05, 0.17 - np.abs(((side - six) / 0.95) % 1 - 0.5) * 0.67)))  # warning bands along the sides, corners free
    lay('#e8dcc0', 0.85 * sharp_(np.abs(six - 11.3) - 0.05))
    for sg in (-1, 1):  # arrows that point to the field
        for i in range(3): u = np.abs(x) - 11.0 + i * 0.0; q = np.where(x * sg > 0, 1, 0); d = np.maximum(np.abs(np.abs(x) - (8.75 + i * 0.62) - 0.7 * np.abs(y)) - 0.13, np.abs(y) - 0.62); lay('#e8dcc0', 0.75 * q * sharp_(d) * (1 - 0.22 * i))
    return o


def build(G):
    k = Sky(); k.fade((-1, '#5a4228'), (-0.1, '#a87c48'), (0.0, '#ffe0ac', 1.0), (0.06, '#f6d8a8'), (0.15, '#c4d6cc'), (0.3, '#88bcca'), (0.6, '#5494b0'), (1, '#36688a')); k.light((-14, 16, 12), '#fff0cc', 3.0, 0.4, 4, 9)
    k.ball((20, 26, 15), 7.5, '#f4e4c4', '#a8b8ac', (-10, 6, 14)); k.clouds('#fff2d8', '#d4a878', 0.45, 1.5, 0.02, 0.6, 12, 4)
    for a, b in (((6, 30, 30), (14, 30, 9)), ((-2, 30, 32), (5, 32, 13)), ((-26, 20, 30), (-20, 26, 8)), ((28, 6, 28), (30, 13, 7)), ((-6, -30, 30), (-14, -30, 9)), ((14, -28, 30), (7, -32, 12))): trail(k, a, b, '#fffaf0', 0.8)
    k.hills('#c09058', 6, -3, 1.2, haze='#f0c48a', sharp=0, seed=9); k.hills('#9c7040', 4.4, -4, 1.7, haze='#dca868', sharp=0, seed=4); G.panorama(k, 0.95)
    G.sun((-9, -7, 16), '#fff0d2', 3.4, 0.06); G.haze = ('#e2b880', 0.5); G.calm = 0.3; G.tone = 0.08; G.lift = dict(floor=(0.04, 0.6), land=(0.08, 0.6), prop=(0.07, 0.6)); rnd = G.rnd
    M = {n: Geo() for n in ('olive', 'bone', 'yellow', 'iron', 'glow', 'hull', 'hull2', 'wall', 'lining')}
    slab, line = painted(stone('slab', '#94897a', '#80776a', 0.6, 0.35, 0.05, cracks=0), 16, markings), plain('line', '#e4d8bc', 0, 0.5)
    P = [polar(14.6 / math.cos(T / 16), (i + 0.5) * T / 8)[:2] for i in range(8)]; G.floor(slab, MID('panel', '#5a584e', '#525046'), line, layout='grid', step=2.9, shape=P, rim=False, star=3, lines=False, runes=False); m = Geo(); m.band(inset(P, 0.02), inset(P, 0.26), -0.1, 0.02, 0.01); G.add(m, plain('kerb', '#6b7230', 0, 0.6), 'floor', ink=True)
    G.edge(coat('wall', '#7c5c38', '#a89878', -1.9, -0.2), plain('lip', '#6b7230', 0, 0.55), 1.5, 1, 0.5)
    craters = [(-24, 1.5, 4.2), (25, 3.5, 4.8), (-17, 21, 4.0), (19, 22, 4.4), (-20, -14, 4.4), (22, -13, 4.0), (-4, -25, 4.5)]
    def height(x, y, r, a):
        h = -1.55 + 0.5 * swell(x, y, 0.1, 3) * ease(r, 15, 20) + 1.5 * ease(r, 30, 46) * (0.6 + swell(x, y, 0.09, 7))
        for u, v, q in craters: d = np.hypot(x - u, y - v) / q; h = h - 0.95 * (1 - ease(d, 0.0, 0.95)) + 0.55 * np.exp(-((d - 1.05) / 0.2) ** 2)
        return h
    land = stone('plain', '#ecc490', '#d0a064', 0.9, 0.16, 0.12, cracks=0)
    def scorch(x, y):
        o = np.zeros(x.shape + (4,), np.float32); o[..., :3] = lin('#6a4a30'); a = 0.3 * np.exp(-((np.hypot(x, y) - 15) / 2.6) ** 2)
        for i, (u, v, q) in enumerate(craters + [(-18.6, 9.6, 3.6), (18.6, 9.6, 3.6), (-19.2, -5.6, 3.6), (19.2, -5.6, 3.6), (0, 27, 6)]): d, b = np.hypot(x - u, y - v) / q, np.arctan2(y - v, x - u); ray = noise(np.stack([np.cos(b) * 3.2 + i * 7, np.sin(b) * 3.2, b * 0], -1).astype(np.float32), i); a = np.maximum(a, (0.62 if i < len(craters) else 0.72) * (1 - ease(d * (1 - 0.34 * ray), 0.55, 1.75)))
        o[..., 3] = a; return o
    G.ground(painted(land, 47, scorch, 1024), height, n=(144, 40), r0=12)
    # Capsules: four beside the table, the great one opposite, others out on the plain.
    for x, y, q, t in ((-18.6, 9.6, 1.0, 0.35), (18.6, 9.6, 1.0, 1.2), (-19.2, -5.6, 1.0, 0.9), (19.2, -5.6, 1.0, 0.2)): capsule(M, x, y, -1.55, q, t); G.lamp((x * 0.93, y * 0.93, 1.6), '#ffc070', 90)
    capsule(M, 0, 26.0, -1.6, 2.15, T / 8, 4, 1.62); R = np.linspace(0, 1, 4); a, b = np.array([0, 22.2, 0.35]), np.array([0, 14.75, 0.03])  # its ramp comes down to the edge of the pad
    for g, w, lo, hi in ((M['iron'], 2.5, -0.35, 0.0), (M['lining'], 1.95, -0.1, 0.06)): g.grid([[(sx * w, *(a + (b - a) * t)[1:2], (a + (b - a) * t)[2] + h) for sx, h in ((-1, lo), (1, lo), (1, hi), (-1, hi))] for t in R], (False, True), (True, True))
    for sg in (-1, 1): M['yellow'].tube([(sg * 2.28, *(a + (b - a) * t)[1:2], (a + (b - a) * t)[2] + 0.06) for t in (0.02, 0.98)], 0.17, 6)
    for i in range(4): t = 0.2 + i * 0.2; q = a + (b - a) * t; M['iron'].box((0, q[1], q[2] + 0.04), (3.3, 0.26, 0.09), 0, 0)
    for a, r, q in ((1.0, 33, 1.5), (2.2, 34, 1.4), (4.05, 37, 1.6), (5.35, 37, 1.6), (0.12, 31, 1.3), (3.2, 31, 1.3)): capsule(M, *far(a, r), -1.5, q, a * 3, 4, 1.7, (1,) if q < 1.45 else ())
    for a, r, q, t in ((0.72, 38, 0.8, 3.6), (2.5, 38, 0.9, -0.5), (3.62, 37, 0.74, 0.5), (5.82, 38, 0.84, 2.4), (4.71, 41, 0.85, 0.1)): walker(M, *far(a, r, 38), -1.6, q, t)
    mesas(G, stone('mesa', '#b88450', '#a06c40', 0.9, 0.3, 0.1, cracks=0), [(*far(a, r, 40), w, h * 0.72) for a, r, w, h in ((1.35, 44, 5.5, 9), (1.9, 45, 4.4, 12), (0.33, 45, 5, 10), (2.9, 45, 5.5, 8), (4.3, 44, 5, 9), (5.1, 45, 4.6, 11))], -2)
    # Low shields of concrete on the rim, a yellow band on each; lights at the corners.
    for i in range(8):
        a = i * T / 8
        if i in (2, 6): continue
        for j in (-1, 1):
            c, s = math.cos(a), math.sin(a); d = j * 3.1; x, y = 14.0 * c - d * s, 14.0 * s + d * c
            M['wall'].box((x, y, 0), (0.95, 2.7, 0.34), a, 0.1); M['wall'].box((x, y, 0.3), (0.62, 2.6, 0.62), a, 0.12, 0.8); M['yellow'].box((x, y, 0.52), (0.62, 2.62, 0.16), a, 0.03, 0.97)
    G.add(M['wall'], plain('concrete', '#c4b698', 0, 0.75)); l, q = Geo(), Geo()
    for i in range(8): x, y, _ = polar(14.75, (i + 0.5) * T / 8); q.lathe([(0.52, 0), (0.5, 0.16), (0.3, 0.3), (0.26, 0.72), (0.4, 0.84), (0.4, 0.94)], (x, y, 0), 10); l.lathe([(0.32, 0.92), (0.36, 1.06), (0.3, 1.3), (0.02, 1.42)], (x, y, 0), 10); q.lathe([(0.02, 1.5), (0.36, 1.42), (0.28, 1.54), (0.02, 1.6)], (x, y, 0), 10); G.lamp((x * 0.95, y * 0.95, 1.5), '#ffc468', 40)
    G.add(q, plain('post', '#4c4a3c', 0.3, 0.5)); G.add(l, plain('lamp', '#ffcf78', glow=1.0), move=dict(do='pulse', amp=0.14, speed=1.0))
    # Banners behind the rival and beside the pad.
    cl, mk, bn = Geo(), Geo(), Geo()
    for x, y, z, h, w in ((-6.6, 16.6, -1.5, 7.2, 2.1), (6.6, 16.6, -1.5, 7.2, 2.1), (-11.8, 15.6, -1.5, 6.4, 1.9), (11.8, 15.6, -1.5, 6.4, 1.9), (-17.6, 2.2, -1.5, 6.6, 1.9), (17.6, 2.2, -1.5, 6.6, 1.9), (-12, -30, -1.5, 9.5, 2.8), (12, -30, -1.5, 9.5, 2.8)): standard(M, cl, mk, bn, x, y, z, math.atan2(-y, -x), h, w)
    sway = dict(do='sway', amp=0.3); G.add(cl, coat('cloth', '#525a22', '#7c8636', -0.5, 5, 0.85), turn=False, sharp=80, move=sway); G.add(mk, plain('mark', '#f0b824', 0, 0.7), turn=False, sharp=80, move=sway); G.add(bn, plain('hem', '#efe4c8', 0, 0.8), turn=False, sharp=80, move=sway)
    # A listening dish on a mast turns slowly.
    for x, y, z in ((-14.6, 20.5, -1.5),): M['iron'].lathe([(1.1, 0), (0.9, 0.3), (0.3, 0.8), (0.22, 4.6), (0.5, 4.8), (0.5, 5.1)], (x, y, z), 9); d = Geo(); d.lathe([(0.02, 0.0), (1.0, 0.22), (1.8, 0.8), (1.88, 0.76), (1.05, 0.1), (0.02, -0.14)], (0, 0, 0), 18); d.tube([(0, 0, 0), (0, 0, 1.2)], [0.08, 0.14], 5); V = np.array(d.v); c, s = math.cos(1.05), math.sin(1.05); d.v = [(x + u * c + w * s, y + v, z + 5.9 + w * c - u * s) for u, v, w in V]; G.add(d, plain('dish', '#e0d6bc', 0, 0.5), move=dict(do='turn', at=[x, y, z], axis=[0, 0, 1], speed=0.25))
    for n, mt, sh in (('olive', coat('olive', '#4c4a22', '#8a9440', -1.6, 3.4, 0.5), 50), ('lining', plain('lining', '#b4a880', 0, 0.6), 50), ('yellow', plain('yellow', '#f0b41c', 0, 0.45), 50), ('iron', plain('iron', '#4a4840', 0.35, 0.5), 45), ('glow', plain('glow', '#ffb45c', glow=0.95), 50), ('hull', coat('hull', '#4c4a24', '#7c8444', 1, 9, 0.6), 45), ('hull2', coat('hull2', '#4a3c28', '#5e5a38', 0, 10, 0.6), 45)): G.add(M[n], mt, sharp=sh)
    G.info.update(fill=['#e8e4d0', '#8a6844', 0.8], fog=['#d8ac74', 55, 150], shade='#241608', flow=dict(do='fog', speed=0.04, far=0.02, glint='#ecc48c'), specks=dict(n=70, color='#fff0cc', light=0.6, speed=0.12, size=0.07, sway=1.2))
