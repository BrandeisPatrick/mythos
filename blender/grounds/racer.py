"""Racer: Midnight Circuit, for racers that fly. The table is a platform high above a night city; round it floats the track, a ribbon of light that passes through great rings. Barriers of energy, full stands, five steady start lights. Three racers glide round on their warm-up lap."""
from ground import *

LIME, WHITE, NIGHT = '#c6e61e', '#f2f4ee', '#161a26'
inside_ = lambda d, w=0.035: 1 - ease(d, -w, w)  # a shape from its distance: 1 inside


class Paint:
    """Layers of colour on a floor, with how much they cover."""
    def __init__(s, x): s.o = np.zeros(x.shape + (4,), np.float32)
    def lay(s, c, m): k = np.clip(m, 0, 1)[..., None].astype(np.float32); o = s.o; o[..., :3] = mix(o[..., :3], lin(c), k / np.maximum(k + o[..., 3:] * (1 - k), 1e-4)); o[..., 3:] = k + o[..., 3:] * (1 - k)


def field(x, y):
    """The start field: a worn racing line, a broad stripe of the deck, and the chequered line at both ends."""
    p = Paint(x); ax, ay = np.abs(x), np.abs(y); out = np.maximum(np.hypot(np.maximum(ax - 6.9, 0), np.maximum(ay - 4.9, 0)) - 6.4, np.maximum(ax - 13.3, ay - 11.3))
    p.lay('#3c4252', 0.8 * ease(out, -0.03, 0.03)); p.lay(WHITE, 0.8 * inside_(np.abs(out) - 0.06)); p.lay(LIME, 0.92 * inside_(np.abs(out - 0.42) - 0.13))
    k = 0.62; i, j = np.floor(ax / k), np.floor(y / k + 2); band = inside_(np.maximum(np.abs(ax - 10.23) - 1.55, ay - 1.24)); p.lay('#dfe2dc', 0.4 * band * ((i + j) % 2 == 0)); p.lay('#20242e', 0.4 * band * ((i + j) % 2 == 1))
    rub = fbm(np.stack([x * 0.1, y * 0.55, x * 0], -1), 3, 6); p.lay('#1c2028', 0.3 * ease(rub, 0.05, 0.4) * ease(np.hypot(x, y), 2.5, 8))
    return p.o


def city(x, y):
    """The night city far below: broad dark blocks, a few avenues of soft light that run out from under the table."""
    p = Paint(x); r, a = np.hypot(x, y), np.arctan2(y, x); u, v = x * 0.94 + y * 0.34, y * 0.94 - x * 0.34; k = 7.5
    du, dv = np.abs((u / k) % 1 - 0.5) * k, np.abs((v / k) % 1 - 0.5) * k; n = noise(np.stack([np.floor(u / k), np.floor(v / k), x * 0], -1).astype(np.float32), 5)
    p.lay('#2c3a70', 0.7 * (n > 0.1)); road = np.maximum(ease(-du, -0.75, -0.35), ease(-dv, -0.75, -0.35)); p.lay('#6a7cc8', 0.55 * road)
    big = np.maximum(ease(-np.abs(u - 1.2), -1.0, -0.3), ease(-np.abs(v + 2), -1.0, -0.3)); p.lay('#ffd9a0', 0.75 * big); p.lay('#c6e61e', 0.5 * ease(-np.abs(r - 31), -0.9, -0.3))
    return p.o


TILT, LOW = math.radians(6), -0.7  # the track lies aslant: high behind the rival, low in front
def lean(g):
    """Lays what was built flat round the middle onto the plane of the track."""
    c, s = math.cos(TILT), math.sin(TILT); g.v = [(x, y * c - z * s, y * s + z * c + LOW) for x, y, z in g.v]; return g


def racer(M, a, r, main, stripe, k=1.0):
    """A flying racer: a long needle, a dark canopy, two turbines on short wings, a hover ring glowing under each. It leaves a short trail."""
    c, s = math.cos(a), math.sin(a); tx, ty = -s, c; at = lambda f, d, u: (r * c + k * (f * tx + d * c), r * s + k * (f * ty + d * s), 1.0 + k * u); face = math.atan2(ty, tx)
    main.tube([at(-2.0, 0, 0.12), at(-1.5, 0, 0.16), at(-0.3, 0, 0.16), at(1.2, 0, 0.04), at(2.9, 0, -0.1)], np.array([0.42, 0.62, 0.66, 0.4, 0.07]) * k, 10, 0.55, 3); M['dark'].tube([at(-1.2, 0, 0.42), at(-0.5, 0, 0.62), at(0.4, 0, 0.42), at(1.0, 0, 0.18)], np.array([0.12, 0.34, 0.3, 0.05]) * k, 8, 0.7, 3)
    stripe.box(at(-1.75, 0, 0.42), (0.9 * k, 0.1 * k, 0.75 * k), face, 0.03, 0.7); main.box(at(-0.9, 0, 0.0), (1.1 * k, 2.6 * k, 0.12 * k), face, 0.04)
    for d in (-1, 1):
        stripe.tube([at(-2.1, d * 1.35, 0.06), at(-1.9, d * 1.35, 0.06), at(-0.2, d * 1.35, 0.06), at(0.5, d * 1.35, 0.04)], np.array([0.3, 0.4, 0.42, 0.26]) * k, 10); M['dark'].tube([at(0.48, d * 1.35, 0.04), at(0.56, d * 1.35, 0.04)], 0.2 * k, 8); M['lamp'].tube([at(-2.16, d * 1.35, 0.06), at(-2.06, d * 1.35, 0.06)], 0.25 * k, 8)
        M['trail'].tube([polar(r + k * d * 1.35, a - q, 1.0 + 0.06 * k) for q in np.linspace(0.115, 0.36, 7) * k], np.linspace(0.14, 0.015, 7) * k, 5)
        x, y, z = at(-0.9, d * 1.35, -0.56); M['trail'].lathe([(0.5 * k, 0), (0.5 * k, 0.07), (0.36 * k, 0.07), (0.36 * k, 0)], (x, y, z), 14)


def fence(M, a0, half, r=15.75, z0=-1.1, n=5):
    """A barrier of energy in a bend: slim white posts, two bands of light between them."""
    A = np.linspace(a0 - half, a0 + half, n)
    for a in A: x, y, _ = polar(r, a); M['white'].lathe([(0.3, 0), (0.28, 1.5), (0.2, 2.1), (0.02, 2.25)], (x, y, z0), 9)
    for h, w in ((1.45, 0.17), (1.0, 0.09)): M['neon'].tube([polar(r, a, z0 + h) for a in np.linspace(A[0], A[-1], 13)], w, 6, 1.0)


def stand(G, M, crowd, skin, a0, half, r0, rows, z0, roof=True):
    """A grandstand that bends round the track, with people and a sail for a roof."""
    A = np.linspace(a0 - half, a0 + half, 15); P = []
    for i in range(rows): r, z = r0 + i * 1.15, z0 + i * 0.86; P += [(r, z), (r + 1.15, z)]
    e = r0 + rows * 1.15; M['stand'].grid([[(r * math.cos(a), r * math.sin(a), z) for r, z in [(r0, z0 - 3)] + P + [(e, z0 - 3)]] for a in A], (False, True), (True, True)); M['white'].arc(r0 - 0.3, r0 + 0.05, z0 - 2.6, z0 + 0.75, a0 - half, a0 + half, 15); M['lime'].arc(r0 - 0.36, r0 - 0.2, z0 + 0.3, z0 + 0.6, a0 - half, a0 + half, 15)
    def card(g, o, a, P, bulge): k = len(g.v); g.v += [(o[0] + math.sin(a) * x, o[1] - math.cos(a) * x, o[2] + z) for x, z in P] + [(o[0] - math.cos(a) * bulge, o[1] - math.sin(a) * bulge, o[2] + sum(z for _, z in P) / len(P))]; g.f += [(k + i, k + (i + 1) % len(P), k + len(P)) for i in range(len(P))]
    for i in range(rows):
        r, z = r0 + i * 1.15 + 0.62, z0 + i * 0.86; n = int(2 * half * r / 1.08)
        for j in range(n):
            a = a0 - half + 2 * half * (j + 0.5 + G.rnd.uniform(-0.16, 0.16)) / n
            if G.rnd.random() < 0.06: continue
            o = polar(r, a, z); card(crowd[G.rnd.choice((0, 0, 1, 1, 2, 3))], o, a, [(-0.32, 0), (0.32, 0), (0.38, 0.42), (0.18, 0.68), (-0.18, 0.68), (-0.38, 0.42)], 0.24); card(skin[G.rnd.randrange(2)], polar(r - 0.05, a, z + 0.86), a, [(0.2 * math.cos(q), 0.23 * math.sin(q)) for q in np.linspace(0, T, 6, endpoint=False)], 0.15)
    if roof:
        top = z0 + rows * 0.86 + 3.0; u = np.linspace(0, 1, 7); prof = [(e + 1.0 - 9.5 * q, top + 1.9 * math.sin(q * 2.0) - 0.9 * q) for q in u]; prof = prof + [(r, z - 0.24) for r, z in prof[::-1]]; M['white'].grid([[(r * math.cos(a), r * math.sin(a), z) for r, z in prof] for a in np.linspace(a0 - half * 1.03, a0 + half * 1.03, 13)], (False, True), (True, True)); r_, z_ = prof[6]
        M['lamp'].arc(r_ - 0.02, r_ + 0.3, z_ - 0.42, z_ - 0.2, a0 - half, a0 + half, 13); [M['steel'].tube([polar(e + 0.6, a, z0 - 3), polar(e + 0.9, a, top + 0.2)], 0.3, 7) for a in np.linspace(a0 - half * 0.9, a0 + half * 0.9, 4)]


def build(G):
    k = Sky(); k.fade((-1, '#0e1226'), (-0.12, '#26305c'), (0.0, '#7c86c8', 1.0), (0.07, '#5a62a8'), (0.22, '#2c3672'), (0.5, '#151c48'), (1, '#0a0e2a')); k.stars(1500, power=1.2, band=[('#8a90d8', 0.22, 31)]); k.light((-15, 20, 14), '#f4f6ff', 2.6, 0.4, 4, 8); k.clouds('#8a90d0', '#2c3468', 0.42, 1.8, 0.02, 0.5, 9, 4)
    h, w = k.up.shape; col = np.arange(w)  # the city all round, in two calm layers with few windows
    for d, (tone, hi, n, lit) in enumerate((('#4a558e', 13, 90, 0.1), ('#2a3362', 8.5, 66, 0.2))):
        r = np.random.RandomState(d + 11); edges = np.sort(r.randint(0, w, n)); hs = r.rand(n) ** 1.6 * hi + 1.5; b = np.searchsorted(edges, col) % n; top = np.sin(np.radians(hs[b])); m = ease(top[None] - k.up, -0.002, 0.002) * (k.up > -0.25); k.lay(tone, m); y, x = np.mgrid[0:h, 0:w]
        on = (r.rand(h // 7 + 1, w // 6 + 1)[y // 7, x // 6] < lit) & (y % 7 < 3) & (x % 6 < 3) & (top[None] - k.up > 0.008) & (k.up > -0.02); k.c += on[..., None] * lin('#ffd9a0') * 0.45
    k.c += lin('#6a78d0') * (0.3 * np.exp(-np.abs(k.up) / 0.06))[..., None]; G.panorama(k, 1.05)
    G.sun((-8, -9, 16), '#eef2ff', 3.1, 0.06); G.haze = ('#5e6cb0', 0.5); G.calm = 0.55; G.tone = 0.062; G.lift = dict(floor=(0.035, 0.6), land=(0.05, 0.6), prop=(0.05, 0.6)); rnd = G.rnd
    M = {n: Geo() for n in ('dark', 'white', 'lime', 'steel', 'stand', 'lamp', 'wall')}
    # The field: smooth asphalt in wide lanes, a kerb of lime and white round it.
    P = np.array(rrect(0, 0, 29.4, 25.2, 7.6, 12)); slab = painted(stone('slab', '#626878', '#555b6a', 0.55, 0.4, 0.04, cracks=0), 16, field); G.floor(slab, MID('panel', '#474c5a', '#40444f'), plain('line', '#e6eae4', 0, 0.5), layout='brick', step=3.4, shape=P, rim=False, star=5, lines=False, runes=False)
    Q = dense(P, 0.4); n = len(Q); c1, c2 = Geo(), Geo(); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1))]; O, I = inset(Q, 0.02), inset(Q, 0.72); m = 56
    for i in range(n): g = c1 if int(L[i] / L[-1] * m) % 2 else c2; j = (i + 1) % n; s = len(g.v); g.v += [(*O[i], 0.0), (*O[j], 0.0), (*I[j], 0.02), (*I[i], 0.02)]; g.f.append((s, s + 1, s + 2, s + 3))
    G.add(c1, plain('kerb1', '#9ab81c', 0, 0.5), 'floor', ink=True); G.add(c2, plain('kerb2', '#c8ccc6', 0, 0.5), 'floor', ink=True)
    G.edge(plain('side', '#5c6278', 0, 0.6), plain('lip', '#dfe4dc', 0, 0.5), 1.15, 1, 0.35)
    q = Geo(); q.lathe([(1.5, -9.5), (3.2, -7.6), (8.0, -4.6), (12.4, -2.4), (14.0, -1.1)], (0, 0, 0), 32); G.add(q, plain('keel', '#3a4470', 0.1, 0.5)); M['neon'] = Geo(); M['warm'] = Geo(); G.ground(painted(plain('blocks', '#18224a', 0, 0.8), 47, city, 1024), lambda x, y, r, a: x * 0 - 17.0, n=(64, 12), r0=3)
    # The track: a floating ribbon with a lit edge on both sides, white lines, the start line and start boxes.
    A = np.linspace(0, T, 97)[:-1]; rib, ring, edge = Geo(), Geo(), Geo(); rib.grid([[polar(u, a, v) for u, v in ((17.3, 0), (20.4, -0.1), (23.5, 0.22), (23.6, -0.2), (20.4, -0.75), (17.2, -0.35))] for a in A], (True, True))
    for u, v in ((17.25, 0.02), (23.55, 0.22)): edge.grid([[(polar(u + 0.17 * math.cos(t), a, v + 0.17 * math.sin(t))) for t in np.linspace(0, T, 6, endpoint=False)] for a in A], (True, True))
    top = lambda u: (-0.1 * (u - 17.3) / 3.1 if u < 20.4 else -0.1 + 0.32 * (u - 20.4) / 3.1) + 0.05
    def patch(g, r0, r1, a0, a1, k=1): g.grid([[polar(u, a, top(u)) for u in ((r0, 20.4, r1) if r0 < 20.3 and r1 > 20.5 else (r0, r1))] for a in np.linspace(a0, a1, k + 1)])
    for q in (18.0, 22.85): patch(ring, q - 0.08, q + 0.08, 0, T, 96)
    for i in range(3):
        for j in range(6): (i + j) % 2 or patch(ring, 18.2 + j * 0.75, 18.2 + (j + 1) * 0.75, T / 4 + (i - 1.5) * 0.037, T / 4 + (i - 0.5) * 0.037)
    for i in range(28): a = i * T / 28 + 0.11; abs(a - T / 4) < 0.2 or [patch(ring, 20.4 + d - 0.0, 20.4 + d + 0.12, a + 0.0, a + 0.08) for d in (0.0,)]
    G.add(lean(rib), plain('ribbon', '#4a5272', 0, 0.5), sharp=40); G.add(lean(ring), plain('ring', '#dfe4ec', 0, 0.6), turn=False); G.add(lean(edge), plain('edge', '#8fb018', 0, 0.8, glow=0.28))
    # Ring gates in the air: the track runs through them.
    g1, g2 = Geo(), Geo()
    for a, R in ((0.40, 3.9), (math.pi - 0.40, 3.9), (-0.50, 3.8), (-math.pi + 0.50, 3.8), (-T / 4 - 0.5, 4.2), (-T / 4 + 0.5, 4.2)):
        t = np.linspace(0, T, 45)[:-1]; o = lambda q, d, w: [polar(20.4 + q * math.cos(u), a, 1.3 + q * math.sin(u)) for u in t]; tx, ty = -math.sin(a), math.cos(a)
        g1.grid([[(x + tx * d, y + ty * d, z) for x, y, z in o(q, 0, 0)] for q, d in ((R, 0.42), (R + 0.5, 0.3), (R + 0.62, 0), (R + 0.5, -0.3), (R, -0.42), (R - 0.12, 0))], (True, True)); g2.grid([[(x + tx * d, y + ty * d, z) for x, y, z in o(q, 0, 0)] for q, d in ((R - 0.1, 0.16), (R - 0.26, 0.1), (R - 0.26, -0.1), (R - 0.1, -0.16))], (True, True))
    G.add(lean(g1), plain('gate', '#d4d9e4', 0, 0.45), sharp=60); G.add(lean(g2), plain('gatelight', '#a4c824', 0, 0.8, glow=0.4), move=dict(do='pulse', amp=0.12, speed=0.9))
    for a0 in (0.62, math.pi - 0.62): fence(M, a0, 0.27, z0=-1.0)
    for a0 in (-0.60, -math.pi + 0.60): fence(M, a0, 0.13, 15.9, -1.0, 3)
    # The start light: five lamps in one broad beam on two feet; behind it the pit building with its open garages.
    y = 26.6; M['dark'].box((0, y, 5.6), (15.6, 1.3, 2.9), 0, 0.5); M['white'].box((0, y + 0.1, 8.35), (16.4, 1.5, 0.42), 0, 0.18); [M['white'].lathe([(1.0, 0), (1.25, 0.2), (1.25, 0.5), (0.7, 0.8), (0.4, 1.5)], (sg * 6.6, y + 0.1, 4.2), 12) for sg in (-1, 1)]; [M['neon'].lathe([(1.0, 0), (1.05, 0.12), (0.7, 0.12), (0.65, 0)], (sg * 6.6, y + 0.1, 4.02), 14) for sg in (-1, 1)]; start = Geo()
    for i in range(5): x = (i - 2) * 2.86; a = np.linspace(0, T, 20, endpoint=False); start.grid([[(x + q * math.cos(t), y - 0.7 - d, 7.05 + q * math.sin(t)) for t in a] for q, d in ((1.02, 0.0), (0.98, 0.14), (0.6, 0.24), (0.02, 0.27))], (False, True), (True, False)); M['steel'].grid([[(x + q * math.cos(t), y - 0.62 - d, 7.05 + q * math.sin(t)) for t in a] for q, d in ((1.28, 0.0), (1.28, 0.3), (1.08, 0.3), (1.08, 0.0))], (True, True))
    G.add(start, plain('start', '#c8f03a', glow=1.0), move=dict(do='pulse', amp=0.12, speed=0.9)); y = 33.5; M['stand'].box((0, y, -1), (32, 6, 5.2), 0, 0.3); M['wall'].box((0, y, -3.4), (24, 4.4, 2.5), 0, 0.4); M['white'].box((0, y - 0.3, 4.2), (33.4, 7.4, 0.7), 0, 0.3); M['stand'].box((0, y + 1, 4.8), (22, 4.4, 3.0), 0, 0.3); M['white'].box((0, y + 0.8, 7.8), (23.4, 5.6, 0.5), 0, 0.22); M['lime'].box((0, y - 4.02, 4.4), (33.2, 0.12, 0.3), 0, 0)
    for i in range(9): x = (i - 4) * 3.4; M['warm'].box((x, y - 3.02, -0.7), (2.7, 0.12, 3.6), 0, 0)
    M['warm'].box((0, y - 1.24, 5.5), (20.6, 0.1, 1.5), 0, 0)
    crowd, skin = [Geo() for _ in range(4)], [Geo() for _ in range(2)]
    for a0, hw in ((0.02, 0.44), (math.pi - 0.02, 0.44), (-T / 4, 0.36)): stand(G, M, crowd, skin, a0, hw, 27.4 if a0 != -T / 4 else 31.5, 8 if a0 != -T / 4 else 6, 0.5)
    for g, c in zip(crowd, ('#b8d024', '#dfe2e6', '#3c4468', '#7c86b8')): G.add(g, plain('crowd' + c, c, 0, 0.8), sharp=89, turn=False, move=dict(do='crowd'))
    for g, c in zip(skin, ('#c49474', '#7c5240')): G.add(g, plain('skin' + c, c, 0, 0.7), sharp=89, turn=False, move=dict(do='crowd'))
    for a in (0.80, math.pi - 0.80, 1.2, math.pi - 1.2):  # lamps that hover over the track
        x, y, _ = polar(21, a); M['white'].lathe([(1.0, 0.0), (1.35, 0.18), (1.35, 0.42), (0.8, 0.75), (0.02, 0.9)], (x, y, 9.2), 14); M['lamp'].lathe([(0.02, -0.12), (0.8, -0.05), (0.98, 0.04)], (x, y, 9.2), 14); G.lamp((x, y, 7.8), '#f0f4ff', 520, 1.0)
    G.lamp((0, 20, 5), '#eaffb0', 300, 1.5); tw = [Geo(), Geo()]
    for i in range(30):  # the city: near towers end far below us, those at the rim stand up into the sky
        a = i * T / 30 + rnd.uniform(-0.07, 0.07); r = (21, 29, 41)[i % 3] + rnd.uniform(-1.5, 1.5); x, y = far(a, r, 38) if r > 36 else polar(r, a)[:2]; h_ = (rnd.uniform(-11.5, -8.5), rnd.uniform(-9.5, -6.5), rnd.uniform(4, 15))[i % 3]; w_ = (4.2, 5.0, 6.0)[i % 3]
        tw[i % 2].box((x, y, -17), (w_, w_, 17 + h_), 0.34, 0.4); tw[i % 2].box((x, y, h_), (w_ * 0.62, w_ * 0.62, 1.8), 0.34, 0.3); M['lime' if i % 9 == 0 else 'white'].box((x, y, h_ - 0.3), (w_ * 1.03, w_ * 1.03, 0.32), 0.34, 0.1)
    G.add(tw[0], windows('city', '#3a4470', '#ffd9a0', '#a8c4ff', 0.3, (1.7, 2.2), 0.55)); G.add(tw[1], windows('city2', '#4a5688', '#ffe4b8', '#b8d0ff', 0.24, (2.0, 1.8), 0.5))
    # Three racers on the warm-up lap, all in one picture that turns in the plane of the track.
    C = {n: Geo() for n in ('lime', 'white', 'dark', 'lamp', 'trail')}; racer(C, 1.98, 19.2, C['lime'], C['dark'], 1.05); racer(C, 1.55, 21.6, C['white'], C['lime'], 1.05); racer(C, 1.10, 19.4, C['lime'], C['white'], 1.05); [lean(g) for g in C.values()]
    roll = dict(do='turn', at=[0, 0, LOW], axis=[0, -math.sin(TILT), math.cos(TILT)], speed=0.13); look = dict(lime=plain('lime', '#bfe01c', 0, 0.35), white=plain('white', '#eceef0', 0, 0.45), dark=plain('dark', '#262b3a', 0, 0.45), lamp=plain('lamp', '#fff6dc', glow=1.0), trail=plain('trail', '#b4d83c', 0, 0.8, glow=0.4), steel=plain('steel', '#8a92ac', 0.4, 0.4), stand=plain('stand', '#4a5278', 0, 0.7), wall=plain('wall', '#2e3550', 0, 0.5), neon=plain('neon', '#a4c824', 0, 0.8, glow=0.35), warm=plain('warm', '#ffe2b0', glow=0.85))
    for n, g in C.items(): G.add(g, look.get(n, look['lime']), sharp=50, move=roll)
    for n, g in M.items(): G.add(g, look[n], sharp=50, turn=n != 'lamp' or True)
    G.info.update(fill=['#d4dcf8', '#3a4468', 0.8], fog=['#48548e', 55, 150], shade='#080a1c', specks=dict(n=50, color='#eaf4ff', light=0.6, speed=0.12, size=0.05, sway=0.8))
