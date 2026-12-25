"""Hero: the Neon Rooftops. The table is the flat roof of a high house at dusk; round it lie other roofs, lower and higher, with a water tank, a glass house, a stair house and slow fans; neon shapes (never letters) glow softly over the canyons of a night city."""
from ground import *

MAG, CYAN, WHITE = '#e6207e', '#1fc3d0', '#ece8f2'
in_ = lambda d, w=0.035: 1 - ease(d, -w, w)  # a shape from its distance: 1 inside


def octo(w, h, c): return np.array([(w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c), (-w + c, -h), (w - c, -h)], float)


def terrace(x, y):
    """Painted on the roof: a white line, a magenta one, and at both ends a ring with six notches, the clasp of the hero."""
    o = np.zeros(x.shape + (4,), np.float32); ax, ay = np.abs(x), np.abs(y)
    def lay(c, m): k = np.clip(m, 0, 1)[..., None].astype(np.float32); o[..., :3] = mix(o[..., :3], lin(c), k / np.maximum(k + o[..., 3:] * (1 - k), 1e-4)); o[..., 3:] = k + o[..., 3:] * (1 - k)
    out = np.maximum.reduce([ax - 13.3, ay - 11.2, (ax + ay - 21.4) * 0.7071]); lay('#4c4468', 0.7 * ease(out, -0.03, 0.03)); lay(WHITE, 0.6 * in_(np.abs(out) - 0.05)); lay(MAG, 0.85 * in_(np.abs(out - 0.3) - 0.09))
    r, a = np.hypot(ax - 10.35, y), np.arctan2(y, ax - 10.35); notch = np.abs((a / (T / 6)) % 1 - 0.5) * r * T / 6
    lay(WHITE, 0.4 * in_(np.maximum(np.abs(r - 1.22) - 0.13, 0.17 - notch))); lay(MAG, 0.5 * in_(np.abs(r - 0.86) - 0.045)); lay(WHITE, 0.38 * in_((np.abs(ax - 10.35) + ay - 0.42) * 0.7071))
    return o


def streets(x, y):
    """The canyons far below: dark blocks, avenues of soft warm light, one of them magenta."""
    o = np.zeros(x.shape + (4,), np.float32); k = 9.0; du, dv = np.abs(((x + 2) / k) % 1 - 0.5) * k, np.abs((y / k) % 1 - 0.5) * k; w = 0.9 + 0.2 * swell(x, y, 0.3); road = np.maximum(ease(-du, -w, -w * 0.4), ease(-dv, -w, -w * 0.4)); pink = 0.5 + 0.5 * swell(x, y, 0.07, 4)
    o[..., :3] = mix(np.broadcast_to(lin('#ffb27a'), o[..., :3].shape), lin('#e85a9c'), ease(pink, 0.45, 0.6)[..., None]); o[..., 3] = 0.62 * road; return o


def house(M, i, x, y, w, d, top, turn=0.0, rim=True):
    """A house whose roof lies at height top: walls with windows, a slab, a low wall all round."""
    M['wall%d' % (i % 2)].box((x, y, -22), (w, d, 22 + top - 0.3), turn, 0.25); M['roof'].box((x, y, top - 0.3), (w + 0.3, d + 0.3, 0.3), turn, 0.08); c, s = math.cos(turn), math.sin(turn)
    if rim:
        for u, v, a, b in ((0, d / 2, w + 0.3, 0.32), (0, -d / 2, w + 0.3, 0.32), (w / 2, 0, 0.32, d), (-w / 2, 0, 0.32, d)): M['rim'].box((x + u * c - v * s, y + u * s + v * c, top - 0.02), (a, b, 0.42), turn, 0.09)


def tank(M, x, y, z, k=1.0):
    """A water tank on four legs, with a pointed hat."""
    for a in range(4): c, s = math.cos(a * T / 4 + T / 8), math.sin(a * T / 4 + T / 8); M['steel'].tube([(x + 1.35 * k * c, y + 1.35 * k * s, z), (x + 1.1 * k * c, y + 1.1 * k * s, z + 1.7 * k)], 0.13 * k, 6)
    M['tank'].lathe([(1.5 * k, 1.6 * k), (1.62 * k, 1.75 * k), (1.62 * k, 4.0 * k), (1.5 * k, 4.15 * k)], (x, y, z), 20); M['rim'].lathe([(1.78 * k, 4.08 * k), (1.7 * k, 4.3 * k), (0.9 * k, 5.0 * k), (0.12 * k, 5.45 * k), (0.02, 5.5 * k)], (x, y, z), 20); [M['mag'].lathe([(1.6 * k, h * k), (1.68 * k, (h + 0.04) * k), (1.68 * k, (h + 0.2) * k), (1.6 * k, (h + 0.24) * k)], (x, y, z), 20) for h in (2.3,)]


def glasshouse(M, x, y, z, w, d, turn=0.0):
    """A small glass house full of soft light, ribs over a round roof, dark leaves inside."""
    c, s = math.cos(turn), math.sin(turn); a = np.linspace(0, math.pi, 9); put = lambda u, v, h: (x + u * c - v * s, y + u * s + v * c, z + h); arch = [(w / 2, 0)] + [(w / 2 * math.cos(q), 1.1 + w * 0.42 * math.sin(q)) for q in a] + [(-w / 2, 0)]
    M['pane'].grid([[put(u, v, h) for u, h in arch] for v in (-d / 2, d / 2)], (False, True), (True, True))
    for v in np.linspace(-d / 2, d / 2, 5): M['rim'].tube([put(u * 1.02, v, h * 1.02) for u, h in arch], 0.09, 5)
    for u in (-w / 2, w / 2): M['rim'].box(put(u, 0, 0), (0.24, d + 0.2, 0.4), turn, 0.06)


def tubes(g, P, r=0.1, close=True): g.tube(P + [P[0]] if close else P, r, 6)


def build(G):
    k = Sky(); k.fade((-1, '#1a1230'), (-0.25, '#6a3c70'), (-0.03, '#d08898'), (0.0, '#ffc09a', 1.0), (0.08, '#f8a0a0'), (0.2, '#c07cb0'), (0.38, '#6c58a4'), (0.55, '#34307a'), (1, '#1c1c50')); k.stars(700, power=0.9); k.light((-20, 16, 4.5), '#fff0dc', 3.4, 0.35, 3, 9); k.clouds('#ffb4a8', '#7c4c90', 0.5, 1.5, 0.01, 0.55, 14, 4)
    h, w = k.up.shape; col = np.arange(w)
    for d, (tone, hi, n, lit) in enumerate((('#f4a89c', 7.5, 70, 0.0), ('#c47c98', 4.0, 56, 0.08))):  # the skyline in two calm layers
        r = np.random.RandomState(d + 21); e = np.sort(r.randint(0, w, n)); hs = r.rand(n) ** 1.7 * hi + 1.2; b = np.searchsorted(e, col) % n; top = np.sin(np.radians(hs[b])); k.lay(tone, ease(top[None] - k.up, -0.002, 0.002) * (k.up > -0.03)); y, x = np.mgrid[0:h, 0:w]
        on = (r.rand(h // 7 + 1, w // 6 + 1)[y // 7, x // 6] < lit) & (y % 7 < 3) & (x % 6 < 3) & (top[None] - k.up > 0.008) & (k.up > -0.02); k.c += on[..., None] * lin('#ffd9a0') * 0.4
    G.panorama(k, 0.95); G.sun((-10, -7, 15), '#ffe6da', 3.1, 0.06); G.haze = ('#c0809c', 0.55); G.calm = 0.5; G.tone = 0.064; G.lift = dict(floor=(0.035, 0.6), land=(0.05, 0.6), prop=(0.05, 0.6)); rnd = G.rnd
    M = {n: Geo() for n in ('wall0', 'wall1', 'roof', 'rim', 'steel', 'tank', 'pane', 'mag', 'cyan', 'gold', 'dark')}
    P = octo(14.7, 12.6, 4.4); P = dense(P, 1.2); slab = painted(stone('slab', '#6e6684', '#605876', 0.6, 0.4, 0.05, cracks=0), 16, terrace); G.floor(slab, MID('panel', '#4a4556', '#433e4e'), plain('line', '#e2dcea', 0, 0.5), layout='brick', step=2.6, shape=P, rim=False, star=6, lines=False, runes=False); m = Geo(); m.band(inset(P, 0.02), inset(P, 0.42), -0.1, 0.03, 0.01); G.add(m, plain('coping', '#a49cb8', 0, 0.6), 'floor', ink=True); G.edge(plain('side', '#5a4e7c', 0, 0.7), plain('lip', '#cfc8de', 0, 0.6), 1.6, 1, 0.25)
    q = Geo(); I = inset(P, -0.1); q.grid([[(*p, z) for p in I] for z in (-22, -1.4)], (False, True)); G.add(q, windows('own', '#40366a', '#ffd0a0', '#ff9cc8', 0.3, (1.8, 2.2), 0.4))
    G.ground(painted(plain('street', '#2a2048', 0, 0.8), 47, streets, 1024), lambda x, y, r, a: x * 0 - 21.0, n=(64, 12), r0=9)
    # The neighbours: first the roofs one looks down on, then houses that stand up behind them.
    near = [(-20.5, 10.5, 8.2, 8.0, -1.9), (20.5, 10.8, 8.2, 8.0, -2.4), (-20.8, -1.6, 7.6, 9.0, -4.2), (20.8, -1.2, 7.6, 9.6, -3.6), (-20.2, -13.0, 8.0, 8.0, -2.6), (20.2, -13.4, 8.0, 8.0, -4.4), (0, 21.0, 17.0, 9.0, -1.7), (-11.6, 27.5, 7.0, 8.0, 1.0), (12.0, 28.0, 7.0, 8.0, 2.6)]
    for i, (x, y, w_, d_, t) in enumerate(near): house(M, i, x, y, w_, d_, t)
    tank(M, -21.4, 12.0, -1.9, 0.95); glasshouse(M, 20.8, 11.0, -2.4, 4.6, 5.6); glasshouse(M, -20.9, -2.0, -4.2, 4.2, 5.4); tank(M, 21.6, -14.6, -4.4, 0.9)
    M['wall1'].box((21.6, 0.8, -3.6), (3.2, 3.6, 2.7), 0, 0.2); M['rim'].box((21.6, 0.8, -0.95), (3.7, 4.1, 0.3), 0, 0.1); M['gold'].box((19.96, 0.8, -3.5), (0.08, 1.3, 2.0), 0, 0)  # a stair house, its door open
    for x, y, z in ((-18.0, 8.2, -1.9), (18.4, -3.8, -3.6), (-5.2, 21.0, -1.7), (5.2, 21.0, -1.7)): M['steel'].lathe([(1.15, 0), (1.15, 0.9), (1.0, 1.0), (0.94, 0.8), (0.02, 0.75)], (x, y, z), 18)
    fans = Geo()
    for x, y, z in ((-5.2, 21.0, -0.86),):
        for i in range(4): a = i * T / 4; fans.box((x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), z), (0.85, 0.3, 0.05), a, 0)
    G.add(fans, plain('blade', '#cfc8de', 0, 0.5), move=dict(do='turn', at=[-5.2, 21.0, 0], axis=[0, 0, 1], speed=0.8))
    for i in range(30):
        a = i * T / 30 + rnd.uniform(-0.06, 0.06); r = (31, 41)[i % 2] + rnd.uniform(-1.5, 1.5); x, y = far(a, r, 38 if i % 2 else 34)
        if abs(x) < 17 and 0 < y < 34: continue
        house(M, i, x, y, rnd.uniform(5, 7.4), rnd.uniform(5, 7.4), (rnd.uniform(-6, 1.5), rnd.uniform(1.5, 10))[i % 2], a, False)
    tank(M, *far(0.62, 41, 38), 8, 1.6); tank(M, *far(3.75, 41, 38), 8, 1.6)
    # Neon over the roofs: the clasp of the hero behind the rival, and a few plain shapes: three waves, a triangle, an arrow of chevrons, a moon.
    ring = lambda cx, y, cz, r, a0=0.0, a1=T, n=40: [(cx + r * math.cos(t), y, cz + r * math.sin(t)) for t in np.linspace(a0, a1, n)]
    for i in range(6): a = i * T / 6 + 0.1; M['mag'].tube(ring(0, 24.6, 5.0, 4.4, a, a + T / 6 - 0.2, 9), 0.24, 7)
    M['white'] = Geo(); M['white'].tube(ring(0, 24.6, 5.0, 3.5), 0.12, 6); [tubes(M['white'], [(0, 24.6, 5 + q), (q * 0.8, 24.6, 5), (0, 24.6, 5 - q), (-q * 0.8, 24.6, 5)], w) for q, w in ((2.1, 0.17), (1.0, 0.12))]; [M['steel'].tube([(s * 3.0, 24.9, -1.7), (s * 3.0, 24.9, 2.2)], 0.16, 6) for s in (-1, 1)]; M['steel'].tube(ring(0, 24.95, 5.0, 4.0), 0.12, 5)
    def board(x, y, z, a, w_, h_):  # a frame that looks to the middle
        c, s = math.cos(a), math.sin(a); M['dark'].box((x, y, z), (0.4, w_, h_), a, 0.12); return lambda u, v: (x + 0.32 * c - u * s, y + 0.32 * s + u * c, z + h_ / 2 + v)
    b = board(-24.5, 14.5, 1.6, -0.5, 6.4, 5.0); [tubes(M['cyan'], [b(-2.4 + 4.8 * t, 1.2 * j + 0.42 * math.sin(t * 9.4)) for t in np.linspace(0, 1, 15)], 0.13, False) for j in (-1, 0, 1)]
    b = board(24.5, 14.0, 1.2, math.pi + 0.5, 6.4, 5.0); [tubes(M['gold'], [b(-1.6 + d, -1.4), b(d, 0), b(-1.6 + d, 1.4)], 0.15, False) for d in (-0.6, 0.7, 2.0)]
    b = board(-26, -9, 0.5, 0.35, 5.4, 5.4); tubes(M['mag'], [b(1.8 * math.cos(t), 1.8 * math.sin(t)) for t in np.linspace(0.6, T - 0.6, 20)], 0.14, False); tubes(M['mag'], [b(0.75 + 1.25 * math.cos(t), 1.25 * math.sin(t)) for t in np.linspace(0.95, T - 0.95, 16)], 0.1, False)
    b = board(26, -8, 0.2, math.pi - 0.3, 5.4, 5.0); [tubes(M['cyan'], [b(*(p * q)) for p in np.array([(0, 1.9), (1.65, -0.95), (-1.65, -0.95)])], 0.12) for q in (1.0, 0.55)]
    # Paper lamps on two lines over the gaps left and right; low lights at the far corners of the roof.
    lamps = Geo()
    for sg in (-1, 1):
        L = [(sg * (14.6 + 5.4 * t), 8.6 + 1.2 * t, 2.6 - 3.0 * t * (1 - t) - 0.3 * t) for t in np.linspace(0, 1, 9)]; M['steel'].tube(L, 0.045, 4); M['steel'].tube([(sg * 14.45, 8.55, 0), (sg * 14.6, 8.6, 2.7)], 0.1, 6); M['steel'].tube([(sg * 20, 9.8, -2.0), (sg * 20, 9.8, 2.4)], 0.1, 6)
        for j in (2, 4, 6): x, y, z = L[j]; lamps.blob((x, y, z - 0.5), (0.4, 0.4, 0.46), 1, 0, 7)
        G.lamp((sg * 16, 8.6, 1.4), '#ffb890', 120); G.lamp((sg * 13, 5, 3), '#ff70b0', 60, 1.5)
    G.add(lamps, plain('paper', '#ffcf9c', 0, 0.8, glow=0.45), move=dict(do='bob', amp=0.07)); G.lamp((0, 20, 4), '#ff80c0', 420, 2.0)
    for x, y in ((-14.0, 4.0), (14.0, 4.0), (-14.0, -4.0), (14.0, -4.0), (-6.5, 12.0), (6.5, 12.0)): M['rim'].lathe([(0.34, 0), (0.34, 0.34), (0.22, 0.46), (0.02, 0.48)], (x, y, 0), 10); M['mag'].lathe([(0.345, 0.14), (0.37, 0.16), (0.37, 0.25), (0.345, 0.27)], (x, y, 0), 10)
    neon = dict(do='pulse', amp=0.1, speed=0.8); mats = dict(wall0=windows('house', '#54467e', '#ffd0a0', '#ff9cc8', 0.22, (1.5, 1.8), 0.42), wall1=windows('house2', '#46407a', '#ffd8b0', '#9ce0f0', 0.2, (1.6, 1.6), 0.4), roof=stone('roofs', '#7a6c98', '#685c88', 0.8, 0.4, 0.08, cracks=0), rim=plain('rim', '#c4b8d4', 0, 0.6), steel=plain('steel', '#6a6088', 0.3, 0.5), tank=stone('tank', '#8a5c80', '#784e74', 0.7, 0.6, 0.1, cracks=0), pane=plain('pane', '#5c9c98', 0, 0.5, glow=0.12), dark=plain('dark', '#2c2446', 0, 0.6), white=plain('white', '#d8d0e4', 0, 0.7, glow=0.35), mag=plain('mag', '#d8307e', 0, 0.7, glow=0.5), cyan=plain('cyan', '#2cb0bc', 0, 0.7, glow=0.42), gold=plain('gold', '#e8a458', 0, 0.7, glow=0.42))
    for n, g in M.items(): G.add(g, mats[n], sharp=50, **(dict(move=neon) if n in ('white', 'mag', 'cyan', 'gold') else {}))
    G.info.update(fill=['#ecd8ec', '#54406c', 0.8], fog=['#a86c94', 55, 150], shade='#120820', specks=dict(n=50, color='#ffd8e4', light=0.6, speed=0.1, size=0.05, sway=0.9))
