"""Racer: Midnight Circuit. The table is the start field inside a round street circuit at night: kerbs in lime and white, tyre walls, two arches of light over the track, full stands, and five steady start lights before the pit building. Three cars roll round on their warm-up lap."""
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


def circuit(x, y):
    """The land from above: the asphalt with its worn racing line. Lines and kerbs are shapes of their own (below), so that they stay sharp."""
    p = Paint(x); r, a = np.hypot(x, y), np.arctan2(y, x); w = 0.06; on = lambda lo, hi: ease(r, lo - w, lo + w) * (1 - ease(r, hi - w, hi + w))
    p.lay('#5a6070', on(16.6, 24.4)); p.lay('#434959', on(17.2, 23.6)); wear = np.exp(-((r - 20.4 - 1.1 * np.sin(a * 3 + 0.6)) / 1.1) ** 2); p.lay('#2a2f3c', 0.55 * wear * on(17.2, 23.6))
    return p.o


def tyre(g, x, y, z, r, h, n=12): g.lathe([(r * 0.56, 0.06 * h), (r * 0.84, 0), (r, h * 0.2), (r, h * 0.8), (r * 0.84, h), (r * 0.56, h * 0.94)], (x, y, z), n)


def stacks(dark, white, lime, spots, z, r=0.5, h=0.4, high=3):
    """A wall of tyres: every stack in one colour, its top tyre always dark."""
    for i, (x, y) in enumerate(spots):
        for j in range(high): tyre(dark if j != high // 2 else (white if i % 2 else lime), x + 0.03 * math.sin(i * 5 + j * 3), y + 0.03 * math.cos(i * 3 + j * 2), z + j * h * 0.97, r, h)


def car(M, a, r, z, main, stripe, k=1.0):
    """A racer from a few big forms, on its way round: nose, cabin, four wheels, one wing."""
    c, s = math.cos(a), math.sin(a); tx, ty = -s, c; at = lambda f, d, u: (r * c + k * (f * tx + d * c), r * s + k * (f * ty + d * s), z + k * u); face = math.atan2(ty, tx)
    main.box(at(-0.1, 0, 0.34), (4.3 * k, 1.86 * k, 0.5 * k), face, 0.2 * k, 0.94); main.box(at(-1.15, 0, 0.8), (1.9 * k, 1.8 * k, 0.24 * k), face, 0.1 * k, 0.9); M['dark'].box(at(-0.35, 0, 0.8), (2.0 * k, 1.4 * k, 0.56 * k), face, 0.2 * k, 0.72); main.box(at(-0.42, 0, 1.33), (1.0 * k, 0.94 * k, 0.08 * k), face, 0.03 * k)
    stripe.box(at(1.32, 0, 0.8), (1.3 * k, 0.5 * k, 0.05 * k), face, 0); stripe.box(at(-2.1, 0, 1.36), (0.5 * k, 2.0 * k, 0.09 * k), face, 0.03 * k); [M['dark'].box(at(-2.05, d, 0.95), (0.2 * k, 0.12 * k, 0.45 * k), face, 0) for d in (-0.7, 0.7)]
    for f in (-1.3, 1.35):
        for d in (-1, 1): M['dark'].tube([at(f, d * 0.72, 0.42), at(f, d * 1.04, 0.42)], 0.44 * k, 10)
    for d in (-0.62, 0.62): M['lamp'].box(at(2.03, d, 0.56), (0.12 * k, 0.4 * k, 0.16 * k), face, 0); M['tail'].box(at(-2.25, d, 0.62), (0.08 * k, 0.4 * k, 0.12 * k), face, 0)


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
    M = {n: Geo() for n in ('dark', 'white', 'lime', 'steel', 'stand', 'lamp', 'tail', 'wall')}
    # The field: smooth asphalt in wide lanes, a kerb of lime and white round it.
    P = np.array(rrect(0, 0, 29.4, 25.2, 7.6, 12)); slab = painted(stone('slab', '#626878', '#555b6a', 0.55, 0.4, 0.04, cracks=0), 16, field); G.floor(slab, MID('panel', '#474c5a', '#40444f'), plain('line', '#e6eae4', 0, 0.5), layout='brick', step=3.4, shape=P, rim=False, star=5, lines=False, runes=False)
    Q = dense(P, 0.4); n = len(Q); c1, c2 = Geo(), Geo(); L = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1))]; O, I = inset(Q, 0.02), inset(Q, 0.72); m = 56
    for i in range(n): g = c1 if int(L[i] / L[-1] * m) % 2 else c2; j = (i + 1) % n; s = len(g.v); g.v += [(*O[i], 0.0), (*O[j], 0.0), (*I[j], 0.02), (*I[i], 0.02)]; g.f.append((s, s + 1, s + 2, s + 3))
    G.add(c1, plain('kerb1', '#9ab81c', 0, 0.5), 'floor', ink=True); G.add(c2, plain('kerb2', '#c8ccc6', 0, 0.5), 'floor', ink=True)
    G.edge(plain('side', '#5c6278', 0, 0.6), plain('lip', '#dfe4dc', 0, 0.5), 1.15, 1, 0.35)
    grass = stone('grass', '#3a7a66', '#2e6658', 0.9, 0.3, 0.08, cracks=0); G.ground(painted(grass, 47, circuit, 1536), lambda x, y, r, a: -1.15 + 0.9 * ease(r, 26, 44), n=(128, 24), r0=11)
    ring = Geo(); lm = Geo(); Z = -1.09  # kerbs, lines, start line and start boxes: thin sheets just above the asphalt
    def patch(g, r0, r1, a0, a1, k=1): A = np.linspace(a0, a1, k + 1); g.grid([[(r0 * math.cos(a), r0 * math.sin(a), Z), (r1 * math.cos(a), r1 * math.sin(a), Z)] for a in A])
    for lo, hi, n in ((16.75, 17.4, 60), (23.4, 24.05, 80)): [patch(ring if i % 2 else lm, lo, hi, i * T / n, (i + 1) * T / n) for i in range(n)]
    for q in (17.75, 23.05): patch(ring, q - 0.09, q + 0.09, 0, T, 96)
    for i in range(3):
        for j in range(6): (i + j) % 2 or patch(ring, 17.95 + j * 0.82, 17.95 + (j + 1) * 0.82, T / 4 + (i - 1.5) * 0.04, T / 4 + (i - 0.5) * 0.04)
    for i in range(4): q = 19.2 if i % 2 else 21.6; a = T / 4 + 0.15 + i * 0.125; patch(ring, q - 0.9, q + 0.9, a - 0.008, a); [patch(ring, q + e * 0.9 - 0.08, q + e * 0.9 + 0.08, a, a + 0.07) for e in (-1, 1)]
    G.add(ring, plain('ring', '#e6e9e4', 0, 0.6), turn=False); G.add(lm, plain('ringlime', '#a6c418', 0, 0.6), turn=False)
    # Tyre walls in the four bends of the field, and out on the track.
    for a0 in (0.62, math.pi - 0.62): stacks(M['dark'], M['white'], M['lime'], [polar(15.75, a0 + j * 0.066)[:2] for j in range(-4, 5)], 0 - 1.1, 0.52, 0.5, 4)
    for a0 in (-0.7, -math.pi + 0.7): stacks(M['dark'], M['white'], M['lime'], [polar(15.85, a0 + j * 0.066)[:2] for j in range(-3, 4)], -1.1, 0.52, 0.42, 3)
    for a0 in (0.1, math.pi - 0.1, 1.15, math.pi - 1.15): stacks(M['dark'], M['white'], M['lime'], [polar(25.4, a0 + j * 0.046)[:2] for j in range(-4, 5)], -1.15, 0.56, 0.5, 3)
    # The barrier outside the track: long smooth pieces, white, night and lime.
    for i in range(36):
        a = i * T / 36; g = (M['white'], M['wall'], M['white'], M['lime'])[i % 4]
        if min(abs(a - q) for q in (0.1, math.pi - 0.1, 1.15, math.pi - 1.15)) < 0.2: continue
        g.arc(24.5, 24.95, -1.3, -0.25, a + 0.008, a + T / 36 - 0.008, 5, 0.1)
    # Two arches of light over the track.
    for a in (0.36, math.pi - 0.36, -0.52, -math.pi + 0.52):
        r = np.array([16.3, 16.35, 16.9, 18.3, 20.45, 22.6, 24.0, 24.55, 24.6]); z = np.array([-1.2, 1.4, 3.0, 4.1, 4.5, 4.1, 3.0, 1.4, -1.2]) + 0.0; q = [polar(u, a, v) for u, v in zip(r, z)]; M['white'].tube(q, 0.32, 10, smooth=2)
        for o in (-1, 1): M['neon'] = M.get('neon') or Geo(); M['neon'].tube([(x - math.sin(a) * 0.31 * o, y + math.cos(a) * 0.31 * o, v) for x, y, v in q], 0.09, 5, smooth=2)
    # The start light: five lamps in one broad beam on two feet; behind it the pit building with its open garages.
    y = 26.6; M['dark'].box((0, y, 5.6), (15.6, 1.3, 2.9), 0, 0.5); M['white'].box((0, y + 0.1, 8.35), (16.4, 1.5, 0.42), 0, 0.18); [M['white'].box((sg * 7.0, y + 0.2, -1.2), (1.1, 1.1, 7.0), 0, 0.3) for sg in (-1, 1)]; start = Geo()
    for i in range(5): x = (i - 2) * 2.86; a = np.linspace(0, T, 20, endpoint=False); start.grid([[(x + q * math.cos(t), y - 0.7 - d, 7.05 + q * math.sin(t)) for t in a] for q, d in ((1.02, 0.0), (0.98, 0.14), (0.6, 0.24), (0.02, 0.27))], (False, True), (True, False)); M['steel'].grid([[(x + q * math.cos(t), y - 0.62 - d, 7.05 + q * math.sin(t)) for t in a] for q, d in ((1.28, 0.0), (1.28, 0.3), (1.08, 0.3), (1.08, 0.0))], (True, True))
    G.add(start, plain('start', '#c8f03a', glow=1.0), move=dict(do='pulse', amp=0.12, speed=0.9)); y = 33.5; M['stand'].box((0, y, -1), (32, 6, 5.2), 0, 0.3); M['white'].box((0, y - 0.3, 4.2), (33.4, 7.4, 0.7), 0, 0.3); M['stand'].box((0, y + 1, 4.8), (22, 4.4, 3.0), 0, 0.3); M['white'].box((0, y + 0.8, 7.8), (23.4, 5.6, 0.5), 0, 0.22); M['lime'].box((0, y - 4.02, 4.4), (33.2, 0.12, 0.3), 0, 0)
    for i in range(9): x = (i - 4) * 3.4; M['warm'] = M.get('warm') or Geo(); M['warm'].box((x, y - 3.02, -0.7), (2.7, 0.12, 3.6), 0, 0)
    M['warm'].box((0, y - 1.24, 5.5), (20.6, 0.1, 1.5), 0, 0)
    crowd, skin = [Geo() for _ in range(4)], [Geo() for _ in range(2)]
    for a0, hw in ((0.02, 0.44), (math.pi - 0.02, 0.44), (-T / 4, 0.36)): stand(G, M, crowd, skin, a0, hw, 27.4 if a0 != -T / 4 else 31.5, 8 if a0 != -T / 4 else 6, 0.5)
    for g, c in zip(crowd, ('#b8d024', '#dfe2e6', '#3c4468', '#7c86b8')): G.add(g, plain('crowd' + c, c, 0, 0.8), sharp=89, turn=False, move=dict(do='crowd'))
    for g, c in zip(skin, ('#c49474', '#7c5240')): G.add(g, plain('skin' + c, c, 0, 0.7), sharp=89, turn=False, move=dict(do='crowd'))
    for a in (0.62, 0.98, math.pi - 0.62, math.pi - 0.98, -0.62, -math.pi + 0.62):  # light masts that lean over the track
        o = (lambda r, z: polar(r, a, z)); M['steel'].tube([o(26.6, -1.2), o(26.7, 6), o(26.2, 8.4), o(24.4, 9.4), o(22.6, 9.6)], [0.3, 0.24, 0.2, 0.18, 0.16], 7, smooth=2); M['white'].box(o(22.2, 9.45), (2.3, 1.0, 0.3), a, 0.12); M['lamp'].box(o(22.2, 9.3), (2.0, 0.76, 0.16), a, 0); G.lamp(polar(20.5, a, 7.5), '#f0f4ff', 520, 1.0)
    for a in (0.36, math.pi - 0.36): G.lamp(polar(20, a, 3.0), '#dcff70', 130)
    G.lamp((0, 20, 5), '#eaffb0', 420, 1.5); tw = [Geo(), Geo()]
    for i, (a, r, w_, h_) in enumerate(((0.7, 42, 6, 17), (0.98, 43, 5, 12), (2.44, 42, 6, 14), (2.16, 43, 5, 19), (3.75, 42, 6, 15), (4.1, 43, 5, 11), (5.67, 42, 6, 18), (5.32, 43, 5, 12), (1.32, 45, 6, 15), (1.84, 45, 5.4, 12))): x, y = far(a, r, 38); tw[i % 2].box((x, y, -2), (w_, w_, h_), a, 0.5); tw[i % 2].box((x, y, h_ - 2), (w_ * 0.66, w_ * 0.66, 2.6), a, 0.4); M['lime' if i % 3 == 0 else 'white'].box((x, y, h_ - 2.3), (w_ * 1.03, w_ * 1.03, 0.35), a, 0.1)
    G.add(tw[0], windows('city', '#3a4470', '#ffd9a0', '#a8c4ff', 0.3, (1.7, 2.2), 0.55)); G.add(tw[1], windows('city2', '#4a5688', '#ffe4b8', '#b8d0ff', 0.24, (2.0, 1.8), 0.5))
    # Three cars on the warm-up lap, all in one picture that turns.
    C = {n: Geo() for n in ('lime', 'white', 'dark', 'lamp', 'tail', 'red')}; car(C, 1.95, 19.4, -1.12, C['lime'], C['dark'], 1.12); car(C, 1.55, 21.3, -1.12, C['white'], C['lime'], 1.12); car(C, 1.12, 19.6, -1.12, C['lime'], C['white'], 1.12)
    roll = dict(do='turn', at=[0, 0, 0], axis=[0, 0, 1], speed=0.13); look = dict(lime=plain('lime', '#bfe01c', 0, 0.35), white=plain('white', '#eceef0', 0, 0.45), dark=plain('dark', '#262b3a', 0, 0.45), lamp=plain('lamp', '#fff6dc', glow=1.0), tail=plain('tail', '#ff5a4a', glow=0.7), steel=plain('steel', '#8a92ac', 0.4, 0.4), stand=plain('stand', '#4a5278', 0, 0.7), wall=plain('wall', '#2e3550', 0, 0.5), neon=plain('neon', '#d4f850', glow=1.0), warm=plain('warm', '#ffe2b0', glow=0.85))
    for n, g in C.items(): G.add(g, look.get(n, look['lime']), sharp=50, move=roll)
    for n, g in M.items(): G.add(g, look[n], sharp=50, turn=n != 'lamp' or True)
    G.info.update(fill=['#d4dcf8', '#3a4468', 0.8], fog=['#48548e', 55, 150], shade='#080a1c', specks=dict(n=50, color='#eaf4ff', light=0.6, speed=0.12, size=0.05, sway=0.8))
