"""Egypt: the House of Two Suns. Painted columns under an open sky, sand that drifts in, and a boat that carries the second sun."""
from ground import *
from frieze import *

SAND, STONE, LAPIS, DEEP, TURQ, TERRA, GOLD, CREAM = '#e8c890', '#e2bf88', '#2a3cae', '#1c2768', '#35b3ae', '#c8603c', '#f2b838', '#f8e8c4'


def trims(c, y, k=1.0):
    """The striped band of the house: gold, lapis, cream, clay, cream, lapis, gold."""
    return c.bands(y, (GOLD, 0.12 * k, 0.5), (LAPIS, 0.3 * k), (CREAM, 0.1 * k), (TERRA, 0.24 * k), (CREAM, 0.1 * k), (TURQ, 0.24 * k), (GOLD, 0.12 * k, 0.5))


def leaves(c, y, h, n, cols, up=1):
    """A ring of pointed leaves; the later colours lie inside the first."""
    w = c.w / n; t = tile(c.x, w)
    for i, col in enumerate(cols): q = 1 - 0.27 * i; c.lay(col, np.maximum(lens(*(((c.y - y) * up, t)), h * q, w * 0.47 * q), -(c.y - y) * up))


def columns():
    """The sheet of a column: leaves at the foot, bands, a field with one great sign on every side, bands, the bound neck, the open blossom."""
    c = Canvas(7.2, 13, STONE); c.shade(np.interp(c.y, [0, 3, 13], [0.86, 1.0, 1.04]).astype(np.float32)); leaves(c, 0.7, 2.1, 8, (LAPIS, TURQ, CREAM)); c.bands(0, (DEEP, 0.7)); y = trims(c, 2.95)
    for i in range(3): c.lay((LAPIS, TERRA, LAPIS)[i], sign((0, 2, 1)[i], (c.x - (i + 0.5) * 2.4) / 0.98, (c.y - 5.75) / 0.98)); c.lay(LAPIS, np.abs(c.x - i * 2.4) - 0.06)
    y = trims(c, 7.3); c.bands(y, *[(q, 0.17) for q in (LAPIS, CREAM) * 3]); leaves(c, 9.75, 3.0, 12, (LAPIS, TURQ, GOLD)); c.bands(12.7, (GOLD, 0.4, 0.5)); return c.material('column', 0.75)


def frieze(w, h, base, n=6, gold=True):
    """A long beam: one row of signs between bands."""
    c = Canvas(w, h, base); s = w / n
    for i in range(n): c.lay((GOLD if base == LAPIS else (LAPIS, TERRA)[i % 2]), sign(i * 3 + 1, (c.x - (i + 0.5) * s) / (h * 0.27), (c.y - h * 0.5) / (h * 0.27)), 1, 0.4 if base == LAPIS else 0)
    c.bands(0, (GOLD, h * 0.07, 0.5), (TERRA, h * 0.08)); c.bands(h * 0.85, (TURQ, h * 0.08), (GOLD, h * 0.08, 0.5)); return c.material('beam' + base[1:], 0.7)


def pylons():
    """The front of a gate tower: a great sun over water, a heron before it, signs down both edges."""
    c = Canvas(13, 21, STONE, 40); x, y = c.x - 6.5, c.y; c.shade(np.interp(y, [0, 5, 21], [0.88, 1.0, 1.05]).astype(np.float32)); c.lay(CREAM, box(x, y, 4.0, 5.9, 0, 9.4, 0.2)); c.lay(LAPIS, np.abs(box(x, y, 4.1, 6.0, 0, 9.4, 0.2)) - 0.16)
    c.lay(TERRA, disc(x, y, 2.6, 0, 11.6)); c.lay(GOLD, disc(x, y, 2.15, 0, 11.6), 1, 0.5); c.lay(LAPIS, sign(2, (x + 0.2) / 3.1, (y - 8.1) / 3.1))
    for i, q in enumerate((TURQ, LAPIS, TURQ)): c.lay(q, np.maximum(np.abs(y - 4.95 + i * 0.52 - 0.22 * np.sin(x * 3.4)) - 0.13, np.abs(x) - 3.9))
    for i in range(5):
        for sg in (-1, 1): c.lay((TERRA, LAPIS)[i % 2], sign(i + (sg > 0) * 3, (x - sg * 5.25) / 0.78, (y - 4.6 - i * 2.35) / 0.78))
    leaves(c, 0.5, 2.2, 13, (LAPIS, TURQ, CREAM)); trims(c, 17.0, 1.2); leaves(c, 18.7, 2.2, 13, (LAPIS, GOLD)); return c.material('pylon', 0.8)


def hulls():
    """The side of the sun boat: planks of cedar, a lapis strake, an eye at the bow and at the stern."""
    c = Canvas(24, 5, '#c98a4c', 48); x = np.abs(c.x - 12); y = c.y
    for i in range(1, 5): c.lay('#8c5228', np.abs(y - 0.72 * i) - 0.035)
    c.bands(3.5, (GOLD, 0.16, 0.5), (LAPIS, 0.9), (GOLD, 0.16, 0.5)); t = tile(c.x, 1.2); c.lay(TURQ, np.maximum(disc(t, y, 0.32, 0, 4.1), y - 9)); c.lay(GOLD, disc(t, y, 0.15, 0, 4.1), 1, 0.5)
    c.lay(CREAM, lens(x - 7.6, y - 2.1, 1.35, 0.72)); c.lay(DEEP, np.abs(lens(x - 7.6, y - 2.1, 1.35, 0.72)) - 0.11); c.lay(LAPIS, disc(x, y, 0.5, 7.6, 2.1)); c.lay(DEEP, disc(x, y, 0.24, 7.6, 2.1)); c.lay(DEEP, line(x, y, (8.6, 1.9), (10.4, 1.3), 0.11, 0.05)); return c.material('hull', 0.6)


def wings():
    """One wing: three rows of feathers, gold at the shoulder."""
    c = Canvas(8, 5, LAPIS); x, y = c.x, c.y
    def row(y0, h, n, a, b):
        w = c.w / n; t = tile(x, w); d = np.maximum(U(np.maximum(np.abs(t) - w * 0.42, y0 + w * 0.4 - y), disc(t, y, w * 0.42, 0, y0 + w * 0.4)), y - y0 - h); c.lay(DEEP, np.maximum(-(y - y0 + 0.02), y - y0 - h)); c.lay(a, d); c.lay(b, np.maximum(d + w * 0.17, y - y0 - h))
    row(0.02, 2.3, 13, TURQ, LAPIS); row(1.95, 1.5, 13, GOLD, TERRA); row(3.15, 1.2, 13, CREAM, TURQ); c.lay(GOLD, 4.0 - y, 1, 0.5); c.lay(LAPIS, disc(tile(x, 0.8), y, 0.2, 0, 4.45)); return c.material('wing', 0.55)


def scarab(G, coat, gold, clay, x, y, z, k):
    """The watcher: a great beetle on its shrine, looking at the player, the sun between its horns."""
    at = lambda u, v, w: (x + u * k, y + v * k, z + w * k); g, m, c = Geo(), Geo(), Geo(); a = np.linspace(0, T, 28, endpoint=False)
    def dome(q, v, rx, ry, h, rings=7): t = np.linspace(0, math.pi / 2 * 0.97, rings); q.grid([[at(rx * math.cos(r) * math.cos(b), v + ry * math.cos(r) * math.sin(b), 0.22 + h * math.sin(r)) for b in a] for r in t], (False, True), (False, True))
    dome(g, 0.75, 1.36, 1.95, 1.55); dome(g, -1.25, 1.2, 0.85, 1.25); dome(g, -2.05, 0.72, 0.62, 0.85)
    arc = lambda u: [at(u * math.cos(r) * 1.38, 0.75 + 1.97 * math.sin(r) * math.sqrt(max(0, 1 - (u * 0.5) ** 2)), 0.26 + 1.56 * math.cos(r) * math.sqrt(max(0, 1 - u * u * 0.8))) for r in np.linspace(-1.15, 1.35, 12)]
    for u in (-0.62, 0, 0.62): m.tube(arc(u), 0.07 * k, 6)
    m.tube([at(1.27 * math.cos(b), -0.72 - 0.16 * math.sin(b), 0.2 + 1.36 * math.sin(b)) for b in np.linspace(0, math.pi, 17)], 0.11 * k, 8); m.tube([at(0.95 * math.cos(b), -1.78 - 0.05 * math.sin(b), 0.24 + 0.95 * math.sin(b)) for b in np.linspace(0, math.pi, 13)], 0.07 * k, 7)
    for s in (-1, 1):
        m.tube([at(s * 0.42, -1.75, 1.0), at(s * 0.98, -1.85, 1.9), at(s * 1.02, -1.75, 2.9), at(s * 0.62, -1.6, 3.7)], np.array([0.24, 0.2, 0.15, 0.03]) * k, 10, 1, 4); m.blob(at(s * 0.4, -2.5, 0.72), (0.13 * k,) * 3, n=7, rough=0)
        for v, w, e in ((-1.35, -2.5, 1.2), (0.0, -0.5, 1.75), (1.4, 2.0, 1.7)): m.tube([at(s * 0.9, v, 0.5), at(s * 1.42, (v + w) / 2, 0.62), at(s * e, w, 0.1)], np.array([0.2, 0.18, 0.09]) * k, 8, 1, 3)
    c.grid([[at(0.78 * r * math.cos(b), -1.72 + d, 2.55 + 0.78 * r * math.sin(b)) for b in a] for r, d in ((0.05, -0.2), (0.8, -0.16), (1.0, 0), (0.8, 0.16), (0.05, 0.2))], (False, True)); m.tube([at(0.82 * math.cos(b), -1.72, 2.55 + 0.82 * math.sin(b)) for b in np.linspace(0, T, 25)], 0.08 * k, 6)
    G.add(g, coat, sharp=60); G.add(m, gold); G.add(c, clay, sharp=60)


def flags(G, metal, spots, h, w):
    """Long cloths with the boat of the sun on them. spots: (x, y, foot, direction they face)."""
    c = Canvas(2.2, 7, LAPIS, 72); x, y = c.x - 1.1, c.y; c.shade((1 - 0.16 * np.cos(x * 5.2) ** 2).astype(np.float32)); c.lay(GOLD, 0.95 - np.abs(x)); c.lay(CREAM, sign(0, x / 0.72, (y - 4.6) / 0.72)); c.bands(0, (GOLD, 0.24), (TERRA, 0.5), (CREAM, 0.14), (TURQ, 0.4), (CREAM, 0.14)); leaves(c, 1.42, 1.3, 3, (GOLD, LAPIS)); c.bands(6.2, (CREAM, 0.12), (TERRA, 0.68)); k, m = Skin(), Geo(); u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 9))
    for x, y, z, a in spots:
        fx, fy, sx, sy = math.cos(a), math.sin(a), -math.sin(a), math.cos(a); d = 0.35 + 0.16 * np.sin(u * 5 + v * 3 + x) * v; q = u * w / 2
        for o in (0.0, 0.05):
            n = len(k.v); f = -1 if o else 1; k.sheet(np.stack([x + sx * q + fx * (d + o), y + sy * q + fy * (d + o), z + h - 0.4 - v * h * 0.78], -1)[::f], np.stack([(u + 1) / 2, 1 - v], -1)[::f]); k.mark(np.stack([u, v ** 1.5], -1)[::f], n)
        m.tube([(x, y, z - 1.5), (x, y, z + h)], 0.12, 8); m.tube([(x - sx * w * 0.58 + fx * 0.35, y - sy * w * 0.58 + fy * 0.35, z + h - 0.35), (x + sx * w * 0.58 + fx * 0.35, y + sy * w * 0.58 + fy * 0.35, z + h - 0.35)], 0.09, 6); m.blob((x, y, z + h + 0.2), (0.24, 0.24, 0.34), n=6, rough=0)
    k.add(G, c.material('cloth', 0.85), turn=False, sharp=80, move=dict(do='sway', amp=0.22)); G.add(m, metal)


def build(G):
    k = Sky(); k.fade((-1, '#d8b888'), (-0.1, '#f0d4a0'), (0.0, '#f6ecd0', 1.0), (0.05, '#bfe2ea'), (0.17, '#6cbce6'), (0.45, '#3f94d8'), (1, '#1f5cb4')); k.light((-12, 9, 15), '#fff2cc', 3.4, 0.45, 5, 7); k.clouds('#fffaf0', '#b8cfe0', 0.42, 1.5, 0.02, 0.6, 8, 3); k.hills('#d8a868', 6, -4, 1.2, haze='#d8e4dc', sharp=0); G.panorama(k, 0.7)
    G.sun((-6.5, 4.5, 18), '#fff0d0', 3.4, 0.1); G.haze = ('#bcd8e6', 0.46); G.calm = 0.6; G.tone = 0.1; G.lift = dict(floor=(0.1, 0.36), land=(0.25, 0.7), prop=(0.12, 0.6)); rnd = G.rnd
    slab, wall, gold, blue, clay = stone('slab', '#68708c', '#59607c', 0.5, 0.6, 0.06, cracks=0.1), stone('wall', STONE, '#d0aa74', 0.85, 0.4, 0.12, cracks=0.1), plain('gold', GOLD, 0.9, 0.3, bump=0.03), plain('lapis', LAPIS, 0, 0.35), plain('clay', TERRA, 0, 0.6)
    # The floor: blue slate with gold, light that falls between the columns, sand blown into the corners.
    def light(x, y):
        s = turned(x, y, 0.42)[0]; bar = ease(np.sin(s * 1.15 + 0.6), 0.1, 0.75) * (1 - ease(np.hypot(x, y * 1.1), 9, 15)); d = np.maximum(np.abs(x) - 13.4, np.abs(y) - 11.6); drift = ease(d + 2.4 * np.maximum(noise(x, y, 0.16, 5) + 0.5 * noise(x, y, 0.4, 6), -0.4) + 0.05 * np.sin((x + 0.6 * y + noise(x, y, 0.5, 7)) * 9), -0.9, 0.2)
        a = np.maximum(bar * 0.16, drift * 0.96); col = lin('#f4dcb0') * (1 - drift[..., None]) + lin(SAND) * drift[..., None]; return np.concatenate([col, a[..., None]], -1)
    P = rrect(0, 0, 27.8, 24.4, 0.5, 2); painted(slab, 15, light); G.floor(slab, MID('panel', '#565b6e', '#4a4f61'), gold, star=0, layout='brick', step=2.1, shape=P, runes=False); m = Geo()
    ray = Mesh()  # the middle: the boat with the first sun above it, and the second below the water
    for i in range(7): a = T / 4 + (i - 3) * 0.36; q, w = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([0, 0.2]); ray.prism([tuple(o + q * 0.56 - w * 0.07), tuple(o + q * 0.95), tuple(o + q * 0.56 + w * 0.07)], -0.1, 0.035, chamfer=0.015)
    ray.prism(circle(0.42, 40, 0, 0.2), -0.1, 0.05, chamfer=0.03); a = np.linspace(-math.pi * 0.93, -math.pi * 0.07, 40); ray.prism([(1.12 * math.cos(t), 0.12 + 0.86 * math.sin(t)) for t in a] + [(1.02 * math.cos(t), 0.16 + 0.42 * math.sin(t)) for t in a[::-1]], -0.1, 0.035, chamfer=0.02); G.add(ray, gold, 'floor', False, ink=True)
    # The border: a row of signs in gold.
    for i in range(22):
        for sg in (-1, 1): x = -12.6 + i * 1.2; m.band(circle(0.17, 20, x, sg * 11.62), circle(0.09, 20, x, sg * 11.62), -0.1, 0.03, 0.006); m.band([(x + 0.3, sg * 11.62 - 0.02), (x + 0.9, sg * 11.62 - 0.02), (x + 0.9, sg * 11.62 + 0.02), (x + 0.3, sg * 11.62 + 0.02)], [(x + 0.31, sg * 11.62)] * 1 + [(x + 0.89, sg * 11.62)] * 2 + [(x + 0.31, sg * 11.62)], -0.1, 0.03, 0.004)
    G.add(m, gold, 'floor', ink=True); G.edge(wall, gold, 2.6, 1, 0.16)
    def dune(x, y, r, a):  # it leans against the platform and climbs over its corners
        d = np.maximum(np.abs(x) - 13.9, np.abs(y) - 12.2); near = np.exp(-np.maximum(d, 0) / 2.6) * (0.55 + 0.75 * noise(x, y, 0.13, 9)) * ease(np.abs(d) * 9, 0, 1); e = np.hypot(x / 9.2, (y - 19.4) / 3.3); return np.minimum(np.where(d < 3, -0.6, 9), -1.55 + 1.45 * np.exp(-((e - 1.12) / 0.34) ** 2) + 1.5 * near + 0.35 * noise(x, y, 0.2, 1) + 0.05 * np.sin((x * 0.5 + y + 1.5 * noise(x, y, 0.3, 2)) * 4) * ease(r, 40, 20) + ease(r, 21, 44) * (2.0 + 3.6 * noise(x * 0.7 + y * 0.4, y, 0.1, 4)))
    G.ground(stone('sand', '#f2d8a2', '#e4bd80', 0.95, 0.12, 0.05, cracks=0), dune, (160, 48), 11.5)
    drifts(G, bpy.data.materials['sand'], [(-13.4, 12.0, 4.6, 2.6, 0.42), (13.2, 12.2, 4.2, 3.0, 0.4), (14.2, -11.4, 2.8, 3.4, 0.36), (-14.2, -11.8, 3.2, 2.8, 0.4), (-14.8, 3.6, 1.9, 4.2, 0.3), (14.9, -3, 1.9, 4.4, 0.3)])
    # The hall: two rows of painted columns on each side, beams with signs on them; the middle is open to the sun.
    col, cap = columns(), Geo(); ks = Skin(); prof = [(1.32, 0), (1.36, 0.5), (1.2, 0.72), (1.12, 1.2), (1.24, 2.4), (1.22, 4.5), (1.14, 7.2), (1.0, 9.0), (0.98, 9.7), (1.06, 10.3), (1.34, 11.4), (1.85, 12.5), (1.98, 12.75), (1.92, 13)]; ys = (-15.2, -7.2, 0.8, 8.8, 16.8)
    for sg in (-1, 1):
        for i, y in enumerate(ys): ks.turned(prof, (sg * 17.8, y, -1.7), 26, turn=math.pi * (sg > 0) + 0.52 + (i + 2) * T / 3); cap.box((sg * 17.8, y, 11.3), (2.3, 2.3, 0.8), 0, 0.1); cap.box((sg * 17.8, y, -2.2), (3.6, 3.6, 0.6), 0, 0.12)
        for i, y in enumerate((-3.4, 6, 15.4)): ks.turned([(r * 1.25, h * 1.25) for r, h in prof], (sg * 26.5, y, -2.5), 18, turn=0.4 + i); cap.box((sg * 26.5, y, 13.7), (3, 3, 1), 0, 0.1)
    ks.add(G, col, sharp=60); b1, b2 = Skin(), Skin()
    for sg in (-1, 1):
        x = sg * 16.75; a, b = ((x, 18.4), (x, -16.8)) if sg > 0 else ((x, -16.8), (x, 18.4)); b1.wall(a, b, 12.1, 14.3); cap.box((sg * 17.85, 0.8, 12.1), (2.1, 35.0, 2.2), 0, 0.06); cap.box((sg * 17.7, 0.8, 14.3), (2.8, 35.6, 0.55), 0, 0.12); cap.box((sg * 26.5, 6, 14.7), (2.4, 24, 2.4), 0, 0.1)
    b1.add(G, frieze(35.2, 2.2, LAPIS, 14), smooth=False)
    # The sun boat on its cradle, behind the rival.
    Y = 19.4; u, v = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(0, 1, 9)); L = 11.5; hull, rim, stem = Skin(), Geo(), Geo(); a = np.abs(u); lift = 0.6 + 5.6 * a ** 3.2; deep = 3.5 * (1 - a ** 2.4) + 0.3; wide = 2.5 * (1 - a ** 2.2) ** 0.8 + 0.12
    for sd in (-1, 1): hull.sheet(np.stack([u * L, Y - sd * wide * np.sin(v * T / 4) ** 0.75, -1.9 + lift + deep * (v - 0.0) + (3.5 - deep) * 0.75], -1), np.stack([(u * 0.985 + 1) / 2 if sd > 0 else (u * 0.985 + 1) / 2, v], -1), sd < 0)
    top = lambda t: (t * L, -1.9 + 0.6 + 5.6 * abs(t) ** 3.2 + (3.5 * (1 - abs(t) ** 2.4) + 0.3) + 0.75 * (3.5 - (3.5 * (1 - abs(t) ** 2.4) + 0.3)))
    hull.add(G, hulls(), sharp=70); t = np.linspace(-1, 1, 33)
    for sd in (-1, 1): rim.tube([(top(q)[0], Y - sd * (2.5 * max(0, 1 - abs(q) ** 2.2) ** 0.8 + 0.12), top(q)[1]) for q in t], 0.17, 7)
    deck = Geo(); deck.grid([[(top(q)[0], Y - sd * (2.4 * max(0, 1 - abs(q) ** 2.2) ** 0.8), top(q)[1] - 0.5) for q in t] for sd in (-1, 1)]); G.add(deck, clay)
    for sg in (-1, 1):  # both ends curl up into a blossom
        e = np.array([sg * L * 0.985, Y, top(1)[1] - 0.6]); stem.tube([e + q for q in np.array([(-sg * 0.6, 0, -0.7), (sg * 0.3, 0, 1.0), (sg * 0.55, 0, 2.6), (sg * 0.1, 0, 4.0), (-sg * 0.9, 0, 4.8)])], [0.42, 0.4, 0.34, 0.27, 0.25], 10, smooth=4)
        f = e + np.array([-sg * 0.9, 0, 4.8]); rim.tube([f, f + np.array([-sg * 0.5, 0, 0.2]), f + np.array([-sg * 1.25, 0, 0.35])], [0.3, 0.46, 0.8], 12, smooth=3); [rim.tube([e + np.array([sg * (0.3 + 0.16 * i), 0, 1.0 + i * 0.8]) - 0.0, e + np.array([sg * (0.33 + 0.16 * i), 0, 1.25 + i * 0.8])], 0.45, 10) for i in range(2)]
    G.add(stem, blue);
    # The second sun between two wings.
    s, w = Geo(), Skin(); c = np.array([0, Y, 7.8]); r = 3.3; a = np.linspace(0, T, 48, endpoint=False); s.grid([[c + np.array([math.cos(q) * k_, y_, math.sin(q) * k_]) for q in a] for k_, y_ in ((0.05, -0.95), (r * 0.5, -0.8), (r * 0.8, -0.5), (r * 0.9, -0.3), (r * 0.9, 0.3), (r * 0.8, 0.5), (0.05, 0.95))], (False, True)); G.add(s, plain('sun', '#ffc850', 0.55, 0.3, glow=0.22), sharp=70); q = Geo(); q.grid([[c + np.array([math.cos(t_) * (r * 1.0 + 0.24 * math.cos(p_)), 0.4 * math.sin(p_), math.sin(t_) * (r * 1.0 + 0.24 * math.cos(p_))]) for p_ in np.linspace(0, T, 8, endpoint=False)] for t_ in a], (True, True)); G.add(q, clay)
    u, v = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, 1, 6))
    for sg in (-1, 1):
        x = 2.9 + 7.0 * u; up = 9.0 + 3.8 * np.sin(u * 1.9) ** 1.2 + 0.5 * u; low = 5.6 + 5.6 * u ** 1.7; y = Y - 0.9 * np.sin(u * 2.6) + 0.35
        for o in (0, 0.22): w.sheet(np.stack([sg * x, y + o, low + (up - low) * v], -1), np.stack([u, v], -1), (sg < 0) != (o > 0))
    w.add(G, wings(), turn=False, sharp=80); post = Geo(); post.box((0, Y, 0.9), (3.2, 1.6, 3.6), 0, 0.12, 0.85); G.add(post, blue); G.add(rim, gold)
    # Watchers on their shrines, and the two gate towers behind.
    coat = plain('coat', '#2f46b4', 0, 0.35); f = frieze(5.4, 2.6, CREAM, 3); s1 = Skin()
    for sg in (-1, 1):
        x, y = sg * 14.2, 15.2; cap.box((x, y, -2), (3.0, 7.2, 3.9), 0, 0.05); cap.box((x, y, 1.9), (3.5, 7.8, 0.5), 0, 0.12); scarab(G, coat, gold, bpy.data.materials['sun'], x, y, 2.4, 1.12)
        s1.wall((x - 1.52, y - 3.62), (x + 1.52, y - 3.62), -0.9, 1.9, uv=(0.33, 0.67, 0, 1)); q = x - sg * 1.52; s1.wall(*(((q, y - 3.6), (q, y + 3.6)) if sg > 0 else ((q, y + 3.6), (q, y - 3.6)))[::-1], -0.9, 1.9)
    s1.add(G, f, smooth=False); py, ps = pylons(), Skin()
    for sg in (-1, 1):
        x = sg * 14.6; ps.wall((x - 6.6, 30), (x + 6.6, 30), -2.4, 19, 1.1); cap.grid([[(x + sx * (6.55 - i), 30.05 + (0 if sy < 0 else 6) + (1.1 * (i > 0) if sy < 0 else 0), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for i, z in ((0, -2.4), (1.1, 19))], (False, True), (False, True)); cap.box((x, 33.4, 19), (12.6, 5.6, 0.9), 0, 0.2, 1.06)
    cap.box((0, 32.5, 9.5), (17, 3, 3.2), 0, 0.1); b2.wall((-8.4, 30.95), (8.4, 30.95), 9.5, 12.7); b2.add(G, frieze(16.8, 3.2, LAPIS, 7), smooth=False)
    for sg in (-1, 1): ps.wall(*(((sg * 14.6 + 6.6, -34), (sg * 14.6 - 6.6, -34))), -2.4, 19, 1.1); cap.box((sg * 14.6, -36.5, -2.4), (13, 4.6, 21), 0, 0.2, 0.86)
    b3 = Skin(); b3.wall((8.4, -34.6), (-8.4, -34.6), 9.5, 12.7); b3.add(G, bpy.data.materials['beam' + LAPIS[1:]], smooth=False); cap.box((0, -36.3, 9.5), (17, 3, 3.2), 0, 0.1); ps.add(G, py, smooth=False); G.add(cap, wall)
    # Steps of old houses for the dead, far out in the sand.
    o = Geo()
    for x, y, w_, h in ((-39, 14, 15, 13), (40, 20, 17, 15), (-38, -17, 13, 11), (39, -14, 14, 12)):
        for i in range(5): o.box((x, y, -3 + i * h / 5), (w_ * (1 - i * 0.18),) * 2 + (h / 5,), 0.5, 0.2, 0.94)
    G.add(o, wall); flags(G, gold, [(sg * 9.4, 28.8, 4, -T / 4) for sg in (-1, 1)] + [(sg * 16.55, y, 2.2, 0 if sg < 0 else math.pi) for sg in (-1, 1) for y in (4.8, 12.8)], 9.0, 2.2)
    G.info.update(fill=['#dcebf8', '#c8a470', 0.85], fog=['#c4deea', 60, 190], shadow=0.42, shade='#1c1a38', specks=dict(n=90, color='#ffe8b4', light=0.8, speed=0.12, size=0.07, sway=1.6))
