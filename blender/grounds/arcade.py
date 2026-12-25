"""Arcade: a world of blocks and light grids inside a machine, under a sun made of pixels."""
from ground import *


def voxels(G, g, tops, x, y, z, r, deep, s, mat_top=None, seed=0, bump=0.0):
    """A floating island of blocks: flat on top, hanging down like a root. Only faces that can be seen are made."""
    n = int(r / s) + 1; H = {}
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            d = math.hypot(i, j) * s / r + 0.28 * float(noise(np.array([i * 0.37 + seed, j * 0.37, seed * 1.3]), seed))
            if d < 1: up = max(0, round(bump * (1 - d) * 3 * (0.6 + 0.6 * float(noise(np.array([i * 0.5, j * 0.5, seed + 4.0]), seed))))); H[i, j] = (up, -max(1, round(deep / s * (1 - d) ** 1.4 * (0.7 + 0.5 * G.rnd.random()))))
    for (i, j), (a, b) in H.items():
        cx, cy = x + i * s, y + j * s; h = s / 2; z1, z0 = z + a * s, z + b * s
        tops.quad((cx - h, cy - h, z1), (cx + h, cy - h, z1), (cx + h, cy + h, z1), (cx - h, cy + h, z1)); g.quad((cx - h, cy + h, z0), (cx + h, cy + h, z0), (cx + h, cy - h, z0), (cx - h, cy - h, z0))
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = H.get((i + dx, j + dy)); px, py = -dy, dx; A, B = (cx + dx * h - px * h, cy + dy * h - py * h), (cx + dx * h + px * h, cy + dy * h + py * h)
            for lo, hi in ([(z0, z1)] if q is None else [(max(z0, z + q[0] * s), z1), (z0, min(z1, z + q[1] * s))]):
                if hi - lo > 1e-4: g.quad((*A, lo), (*B, lo), (*B, hi), (*A, hi))
    return H


class Quads(Geo):
    """Loose rectangles, wound so that they face outwards."""
    def quad(self, a, b, c, d): self.grid([[a, b], [d, c]], (False, False), (False, False))


def pixels(m, art, x, y, z, s, thick, face=-T / 4):
    """Pixel art out of blocks: rows of text, '#' is filled. Neighbours in a row become one bar."""
    ux, uy = -math.sin(face), math.cos(face); w = max(len(r) for r in art)
    for j, row in enumerate(art):
        i = 0
        while i < len(row):
            if row[i] == '#':
                k = i
                while k < len(row) and row[k] == '#': k += 1
                c = ((i + k) / 2 - w / 2) * s; m.box((x + ux * c, y + uy * c, z + (len(art) - 1 - j) * s), (thick, (k - i) * s * 0.96, s * 0.96), face, 0); i = k
            else: i += 1


def octagon(R, cut, s):
    """An octagon whose slanting sides are stairs, anticlockwise."""
    k = int(round(cut / s)); q = []
    for i in range(k): q += [(R - i * s, R - cut + i * s), (R - i * s, R - cut + (i + 1) * s)] if i else [(R, R - cut + s)]
    q.append((R - cut, R)); out = []
    for t in range(4): c, s_ = round(math.cos(t * T / 4)), round(math.sin(t * T / 4)); out += [(x * c - y * s_, x * s_ + y * c) for x, y in q]
    keep = [p for i, p in enumerate(out) if abs((p[0] - out[i - 1][0]) * (out[(i + 1) % len(out)][1] - p[1]) - (p[1] - out[i - 1][1]) * (out[(i + 1) % len(out)][0] - p[0])) > 1e-6]
    return keep


def build(G):
    k = Sky(); k.fade((-1, '#04101c'), (-0.25, '#0a3448'), (0.0, '#10546e', 1.3), (0.12, '#0a2440'), (0.35, '#080f28'), (1, '#03040e')); d = k.d; az, el = np.arctan2(d[..., 1], d[..., 0]), np.arcsin(np.clip(d[..., 2], -1, 1)); st = 0.021
    qa, qe = np.floor(az / st), np.floor(el / st); rng = np.random.default_rng(5); field = rng.random((400, 200)); r = field[(qa.astype(int) + 200) % 400, (qe.astype(int) + 100) % 200]
    k.c[(r > 0.988) & (qe > 6)] += lin('#58d8ff') * 0.5; k.c[(r < 0.006) & (qe > 9)] += lin('#ff6ad0') * 0.45  # square stars
    for c0, e0, R in ((T / 4, 0.36, 0.3), (-T / 4, 0.4, 0.36)):  # the pixel sun, and its twin behind the player, in bars that grow thinner upwards
        da = (np.floor(((az - c0 + math.pi) % T - math.pi) / st) + 0.5) * st; de = (np.floor((el - e0) / st) + 0.5) * st; v = (de + R) / (2 * R); on = (np.hypot(da, de) < R) & ~((v < 0.5) & (np.mod(np.floor((el - e0) / st), 3) == 0)); g = np.clip(v, 0, 1)[..., None]
        k.c += (lin('#1890c0') * 0.5 * np.exp(-(np.hypot(da, de) / (R * 1.5)) ** 2)[..., None]); k.c = np.where(on[..., None], lin('#14b8e0') * 0.8 * (1 - g) + lin('#e8ffff') * 1.15 * g, k.c)
    for s0, base, col, edge, hi in ((0.05, 0.02, '#072438', '#1c86a8', 0.17), (0.075, -0.02, '#04121f', '#22b8dc', 0.13)):  # skylines of blocks
        i = np.floor(az / s0); h = base + hi * field[(i.astype(int) * 7 + 90) % 400, 11] * (0.5 + 0.8 * field[(i.astype(int) // 5 + 60) % 400, 17]); h = np.floor(h / st * 2) * st / 2; low = np.clip((el + 0.3) / (h + 0.3), 0, 1)[..., None] ** 2; k.c = np.where((el < h)[..., None], lin(col) * low + lin('#0f5a78') * (1 - low), k.c); k.c = np.where(((el < h) & (el > h - 0.0045))[..., None], lin(edge) * 0.8, k.c)
    G.panorama(k, 1.0)
    G.sun((5, -11, 17), '#d8f0ff', 3.0); G.haze = ('#0c4460', 0.5); G.calm = 0.8; G.tone = 0.045; rnd = G.rnd
    slab, block, dark, top, cyan, pink, metal = stone('slab', '#64686e', '#4c5056', 0.35, 0.7, 0.05, cracks=0), stone('block', '#2c5468', '#1c3444', 0.6, 0.9, 0.05, cracks=0), stone('dark', '#1c2834', '#121b25', 0.4, 0.9, 0.05, cracks=0), stone('top', '#3c8c94', '#2a646e', 0.6, 0.8, 0.05, cracks=0), plain('cyan', '#4ce4ff', glow=1.0), plain('pink', '#ff6cc8', glow=0.8), plain('metal', '#b4ecfa', 0.9, 0.3)
    P = octagon(14.4, 7.2, 0.9); G.floor(slab, MID('panel', '#54585f', '#494d54'), metal, star=4, layout='grid', step=1.8, shape=P, rim=False); m, q = Geo(), Geo()
    for k_, w in ((0.42, 0.06), (0.75, 0.025)): m.band(inset(P, k_ - w), inset(P, k_ + w), -0.1, 0.022, 0.004)
    for sx in (-1, 1):  # circuits of light beside the field
        for y, n in ((7.2, 1), (4.5, 2), (1.8, 3), (-1.8, 3), (-4.5, 2), (-7.2, 1)):
            for u, v, a, b in ((9.0, y, 0.18, 0.18), (9.72, y, 0.18, 0.18), (10.44, y, 0.18, 0.18))[:n]: (m if n != 2 else q).band(rrect(sx * u, v, a * 2, b * 2, 0.02, 1), rrect(sx * u, v, a, b, 0.01, 1), -0.1, 0.02, 0.004)
        m.box((sx * 11.5, 0, -0.1), (0.05, 15.6, 0.12), 0, 0.01)
    G.add(m, cyan, 'floor', ink=True); G.add(q, pink, 'floor', ink=True); G.edge(dark, cyan, 1.2, 2, 0.45)
    g, t = Quads(), Quads(); voxels(G, g, t, 0, 0, -2.7, 13.0, 13, 1.8, seed=3); G.add(g, block, smooth=False, turn=False); G.add(t, dark, smooth=False, turn=False)
    # Far below, a plain of light: a grid over dark ground.
    grid = plain('gridland', '#08131f', 0, 0.35); G.ground(grid, lambda x, y, r, a: x * 0 - 11.0, r0=2); w = Geo()
    for i in range(-11, 12): w.box((i * 4.0, 0, -11.05), (0.2, 92, 0.12), 0, 0); w.box((0, i * 4.0, -11.05), (92, 0.2, 0.12), 0, 0)
    G.add(w, cyan, 'land', ink=True)
    # Islands all round, with blocky trees, stairs, towers and gates.
    g, t, d_, c, p, p3 = Quads(), Quads(), Geo(), Geo(), Geo(), Geo(); isl = [(-20.5, 9.0, -1.8, 4.6, 6, 0.9, 0.5), (20.5, 9.0, -1.2, 4.6, 6, 0.9, 0.5), (-22.0, -5.5, -3.4, 4.2, 5, 0.9, 0), (22.0, -5.5, -3.0, 4.2, 5, 0.9, 0), (0, 27.5, -2.6, 9.0, 9, 1.3, 0), (-14.5, 28, 2.0, 4.6, 6, 1.0, 0.8), (14.5, 28, 3.2, 4.6, 6, 1.0, 0.8), (-31, 21, 5.5, 5.6, 8, 1.6, 0.9), (31, 21, 3.5, 5.6, 8, 1.6, 0.9), (-34, 2, 2.0, 5.4, 8, 1.6, 1), (34, 2, 5.0, 5.4, 8, 1.6, 1), (-26, -30, 0.5, 6, 8, 1.7, 1), (26, -30, 1.8, 6, 8, 1.7, 1), (0, -37, -2.0, 9, 10, 2.0, 0)]
    for i, (x, y, z, r, h, s, b) in enumerate(isl): voxels(G, g, t, x, y, z, r, h, s, seed=i + 5, bump=b)
    G.add(g, block, smooth=False, turn=False); G.add(t, top, smooth=False, turn=False)
    for i, (x, y, z, r, h, s, b) in enumerate(isl):  # streams of light that fall from the islands, broken into pixels
        for j in range(5 if r < 8 else 8):
            a = rnd.uniform(0, T); u, v, e = x + r * 0.86 * math.cos(a), y + r * 0.86 * math.sin(a), z - s
            while e > -10.5: n = rnd.choice((0.3, 0.6, 1.2, 2.0)); (p3 if j % 5 == 4 else c).box((u, v, e - n), (0.16, 0.16, n), 0, 0); e -= n + rnd.choice((0.25, 0.5, 1.4))
    G.add(p3, pink, smooth=False)
    def tree(x, y, z, s):
        d_.box((x, y, z), (s * 0.5, s * 0.5, s * 2.2), 0, 0.03); [p.box((x + a * s, y + b_ * s, z + (1.9 + e) * s), (f * s, f * s, h * s), 0, 0.05) for a, b_, e, f, h in ((0, 0, 0, 2.4, 0.9), (0, 0, 0.85, 1.7, 0.8), (0, 0, 1.6, 0.9, 0.7))]
    foliage = [(-21.6, 7.2, -1.3, 0.95), (-19.4, 11.2, -1.3, 0.8), (21.8, 7.0, -0.7, 0.95), (19.2, 11.0, -0.7, 0.8), (-22.6, -4.4, -3.4, 0.85), (22.8, -4.4, -3.0, 0.85), (-31.5, 19.5, 6.8, 1.3), (31.5, 19.5, 4.8, 1.3), (-26.5, -29, 2.0, 1.4), (26.5, -29, 3.2, 1.4), (-34, 0, 3.4, 1.3), (34, 0, 6.4, 1.3)]; [tree(*q_) for q_ in foliage]; G.add(p, stone('leaf', '#c05aa0', '#8c3c7c', 0.6, 0.8, 0.05, cracks=0), smooth=False)
    # The gate behind the rival: a stepped arch with a ring of light, stairs, and a crown of pixels.
    for i in range(6): d_.box((0, 20.6 + i * 0.9, -2.6), (8.6 - i * 0.5, 0.9, 0.3 + i * 0.3), 0, 0.03)
    for sg in (-1, 1):
        for i, (w_, h) in enumerate(((2.6, 3.4), (2.2, 3.0), (1.8, 2.8))): d_.box((sg * 5.2, 27, -2.6 + sum((3.4, 3.0, 2.8)[:i])), (w_, w_, h), 0, 0.06); c.box((sg * 5.2, 27, -2.7 + sum((3.4, 3.0, 2.8)[:i + 1])), (w_ + 0.12, w_ + 0.12, 0.14), 0, 0)
        for i in range(3): d_.box((sg * (4.0 - i * 1.25), 27, 5.6 + i * 0.95), (1.6, 1.6, 1.15), 0, 0.05)
    d_.box((0, 27, 8.2), (2.6, 1.8, 1.3), 0, 0.05); pixels(c, ['#.......#', '#.#.#.#.#', '#########', '.#######.'], 0, 26.4, 10.2, 0.62, 0.5); O = octagon(3.3, 1.65, 0.55); A = np.array(O + O[:1])
    for a, b in zip(A[:-1], A[1:]): mx, mz = (a + b) / 2; lx, lz = abs(a - b); c.box((mx, 26.6, 3.0 + mz - lz / 2 - 0.09), (lx + 0.18, 0.3, lz + 0.18), 0, 0)
    G.lamp((0, 24, 3), '#58e0ff', 500, 2)
    # Towers of the machine in the ring, with bars of light; floating cubes; a pixel heart, sword and key.
    for a, r, h, s in ((0.42, 37, 20, 3.0), (0.82, 38, 15, 2.6), (2.32, 38, 16, 2.6), (2.72, 37, 21, 3.0), (3.5, 36, 17, 2.8), (5.92, 36, 18, 2.8), (4.2, 40, 20, 3.0), (5.22, 40, 22, 3.0)):
        x, y = far(a, r)
        for i, f in enumerate((1.0, 0.76, 0.5)): d_.box((x, y, -11 + (h + 11) * (0, 0.55, 0.83)[i]), (s * 1.6 * f, s * 1.6 * f, (h + 11) * (0.55, 0.28, 0.17)[i]), 0, 0.08); c.box((x, y, -11 + (h + 11) * (0.55, 0.83, 1.0)[i] - 0.2), (s * 1.6 * f + 0.2, s * 1.6 * f + 0.2, 0.22), 0, 0)
        f = 1 if x < 0 else -1; [c.box((x + f * (s * 0.8 + 0.04), y + o * s * 0.45, -2 + j * 2.2), (0.1, 0.5, 1.1), 0, 0) for j in range(3) for o in (-1, 0, 1) if rnd.random() < 0.7]
    c2, fl = Geo(), Geo()
    for i in range(40):
        a = rnd.uniform(0, T); x, y = far(a, rnd.uniform(18, 33)); z, s = rnd.uniform(-6, 13), rnd.choice((0.4, 0.6, 0.9))
        if abs(y) < 34 and not (y > 14 and abs(x) < 20 and z > 1): (c2 if i % 5 == 0 else fl).box((x, y, z), (s, s, s), 0, 0)
    p2 = Geo(); pixels(p2, ['..###..', '.#####.', '##.####', '#.#####', '.#####.', '..###..', '...#...'], -14.5, 27.4, 6.6, 0.6, 0.6, -T / 4 + 0.35); pixels(c, ['...#...', '..###..', '.##.##.', '##...##', '.##.##.', '..###..', '...#...'], 14.5, 27.4, 7.6, 0.6, 0.6, -T / 4 - 0.35); pixels(c, ['.#######.', '#########', '#.#####.#', '#########', '..#####..', '...###...', '....#....', '...###...', '..#####..'], 0, -36.5, 3.4, 1.3, 1.0, T / 4); G.add(p2, pink, smooth=False, move=dict(do='turn', at=[-14.5, 27.4, 8.4], axis=[0, 0, 1], speed=0.7)); bob = dict(do='bob', amp=0.4); G.add(fl, dark, smooth=False, move=bob); G.add(c2, cyan, smooth=False, move=bob)
    G.add(d_, dark, smooth=False); G.add(c, cyan, smooth=False, move=dict(do='pulse', amp=0.3, speed=2.0)); lanterns(G, metal, cyan, [(sg * 12.9, y) for sg in (-1, 1) for y in (-6.3, 0, 6.3)], '#58dcff', 45, ball=0.3)
    G.info.update(fill=['#b8d8e8', '#142c3c', 0.75], fog=['#0c3c54', 55, 150], shade='#02080e', specks=dict(n=150, color='#70e8ff', light=1.0, speed=0.35, size=0.07, sway=0.3))
