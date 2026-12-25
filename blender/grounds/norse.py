"""Norse: the Last Hall. An oak deck in a frozen fjord between the ribs of old ships, a hall under an upturned keel, and the roots of the world tree."""
from ground import *
from frieze import *

OAK, DARK, CARVED, IRON, SNOW, RUNE, ICE, RED, BONE = '#80604a', '#46322a', '#d8b080', '#56626e', '#dbe8f6', '#7fe0ff', '#8fc4d8', '#a8443a', '#e4d6bc'


def grain(c, along='y', plank=0.55, dark=DARK):
    """Boards: seams and long soft fibres."""
    s, t = (c.y, c.x) if along == 'y' else (c.x, c.y); i = np.floor(t / plank); c.shade((1 + 0.12 * noise(i, i * 0, 0.77, 3) + 0.1 * noise(s * 0.25, t * 3, 1.0, 5)).astype(np.float32)); c.lay(dark, plank / 2 - np.abs(tile(t, plank)) - 0.022, 0.85); return c


def timber():
    """The sheet of a ship's rib: oak, a woven band along its inner face, iron clasps."""
    c = grain(Canvas(4.8, 18, OAK), plank=0.6); t = c.x - 2.4; on = np.abs(t) < 0.62; k = Canvas(4.8, 18, DARK); braid(k, k.y, t, 0.3, 0.115, CARVED, '#33201a', 2.7); c.c = np.where(on[..., None], k.c, c.c); c.lay(CARVED, np.abs(np.abs(t) - 0.66) - 0.05)
    for y in (1.6, 7.0, 12.4): c.bands(y, (DARK, 0.06), (IRON, 0.5, 0.5), (DARK, 0.06))
    return c.material('timber', 0.75)


def shields(G, spots, r=1.12):
    """Round shields, four painted patterns of our own. spots: (x, y, z, the direction it faces, how far it leans back)."""
    c = Canvas(9.6, 2.4, OAK, 72); x, y = tile(c.x, 2.4), c.y - 1.2; i = np.floor(c.x / 2.4); q = np.hypot(x, y); a = np.arctan2(y, x)
    pick = lambda n, d: np.where(i == n, d, 9.0)
    for n, (ground_, mark) in enumerate(((('#4c7896'), BONE), (RED, BONE), (BONE, '#3c5f7c'), ('#3a4654', '#8fb8cc'))): c.lay(ground_, pick(n, q - 1.15)); shape = (np.sin(2 * a + q * 1.6) * np.maximum(q, 0.1) / 2, np.minimum.reduce([lens(*turned(x, y, T / 4 * j + 0.4 * 0), 1.05, 0.2) for j in (0, 1)]), np.sin(3 * a) * np.maximum(q, 0.1) / 3, np.abs(q - 0.72) - 0.13)[n]; c.lay(mark, pick(n, shape))
    c.lay(DARK, np.maximum(0.1 - np.abs(q - 1.0), -9) * 0 + np.abs(q - 1.02) - 0.03); c.lay(IRON, 1.03 - q, 1, 0.5); c.lay(IRON, q - 0.3, 1, 0.5); c.lay('#9fb0bc', np.abs(q - 0.27) - 0.03, 1, 0.5); k = Skin(); t = np.linspace(0, T, 17)
    for j, (X, Y, Z, f, back) in enumerate(spots):
        F = np.array([math.cos(f) * math.cos(back), math.sin(f) * math.cos(back), math.sin(back)]); S = np.array([-math.sin(f), math.cos(f), 0]); H = np.cross(F, S); o = np.array([X, Y, Z]); n = (j * 7 + int(abs(X)) + (X > 0)) % 4
        k.sheet([[o + (S * math.cos(b) + H * math.sin(b)) * r * e + F * h for b in t] for e, h in ((1.0, -0.04), (0.98, 0.08), (0.28, 0.2), (0.02, 0.44))], [[((n * 2.4 + 1.2 + math.cos(b) * 1.14 * e) / 9.6, 0.5 + math.sin(b) * 1.14 * e / 2.4) for b in t] for e in (1.0, 0.98, 0.26, 0.02)])
    k.add(G, c.material('shields', 0.6), sharp=50)


def beast(g, eye, tooth, at, way, up, k):
    """A carved head at the end of a prow: long jaws, a curl behind the ear."""
    X, Z = np.array(way, float), np.array(up, float); X /= np.linalg.norm(X); Z = Z - X * (Z @ X); Z /= np.linalg.norm(Z); Y = np.cross(Z, X); p = lambda x, y, z: np.array(at) + (X * x + Y * y + Z * z) * k
    g.tube([p(-0.9, 0, -0.55), p(-0.2, 0, 0.0), p(0.45, 0, 0.22), p(1.2, 0, 0.26), p(1.85, 0, 0.36), p(2.12, 0, 0.62)], np.array([0.5, 0.62, 0.52, 0.34, 0.26, 0.1]) * k, 9, 0.72, 2); g.tube([p(-0.1, 0, -0.35), p(0.6, 0, -0.42), p(1.3, 0, -0.46), p(1.62, 0, -0.36)], np.array([0.36, 0.26, 0.18, 0.05]) * k, 7, 0.72, 2)
    for s in (-1, 1): g.tube([p(0.0, s * 0.34, 0.3), p(-0.5, s * 0.46, 0.75), p(-1.15, s * 0.46, 0.85), p(-1.5, s * 0.42, 0.5), p(-1.25, s * 0.4, 0.22)], np.array([0.2, 0.2, 0.16, 0.12, 0.05]) * k, 6, 1, 2); eye.blob(p(0.55, s * 0.36, 0.38), (0.12 * k,) * 3, n=6, rough=0); [tooth.tube([p(x, s * 0.17, 0.05), p(x + 0.03, s * 0.17, -0.22)], np.array([0.075, 0.01]) * k, 5) for x in (1.0, 1.45)]


def snowy(name, a, b, snow=SNOW, at=0.55):
    """Rock on which the snow lies wherever it is flat enough."""
    m = stone(name, a, b, 0.9, 0.35, 0.35, cracks=0.1); nt, N, L = nodes(m); p = nt.nodes['Principled BSDF']; g, s, r, x, n = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMix'), N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.6; L(g.outputs['Position'], n.inputs['Vector']); L(g.outputs['Normal'], s.inputs[0]); q = N('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = 0.5; L(n.outputs['Fac'], q.inputs[0]); L(s.outputs[2], q.inputs[2])
    r.interpolation_type = 'SMOOTHSTEP'; r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = at + 0.17, at + 0.33; L(q.outputs[0], r.inputs['Value']); x.data_type = 'RGBA'; L(r.outputs[0], x.inputs[0]); L(p.inputs['Base Color'].links[0].from_socket, x.inputs[6]); x.inputs[7].default_value = rgb(snow); L(x.outputs[2], p.inputs['Base Color']); return m


def lights(k):
    """Northern lights: quiet curtains in green and violet."""
    for col, e0, sd, hi, pw in (('#58f0b4', 0.2, 3, 0.17, 0.55), ('#6cd0ff', 0.33, 8, 0.2, 0.38), ('#a88cff', 0.46, 14, 0.24, 0.34)):
        a = k.az; e = e0 + 0.09 * np.sin(a * 2 + sd) + 0.05 * np.sin(a * 5 + sd * 2) ; ray = 0.62 + 0.38 * noise(np.cos(a) * 9 + sd, np.sin(a) * 9, 1.0, sd); d = k.up - e; f = ease(d, -0.035, 0.03) * np.exp(-np.maximum(d, 0) / (hi * ray)); s = 0.35 + 0.65 * ease(np.sin(a * 1.0 + sd * 1.7), -0.5, 0.6); k.c += lin(col) * (pw * f * ray * s)[..., None].astype(np.float32)


def longship(G, at, L, turn, M, sail=True):
    """A ship frozen in: hull of overlapping boards, both ends rearing up into beasts, a square sail with the deck's sign."""
    hull, rim, eye, tooth, k = Skin(), Geo(), Geo(), Geo(), L / 13; u, v = np.meshgrid(np.linspace(-1, 1, 29), np.linspace(0, 1, 8)); c, s = math.cos(turn), math.sin(turn)
    put = lambda x, y, z: np.stack(np.broadcast_arrays(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z), -1); a = np.abs(u); lift = 3.4 * a ** 3; deep = 3.1 * k; wide = 2.6 * k * (1 - a ** 2.6) ** 0.75 + 0.1
    for sd in (-1, 1): hull.sheet(put(u * L, -sd * wide * np.sin(v * T / 4) ** 0.7, lift * k + deep * v), np.stack([(u + 1) / 2, v], -1), sd < 0)
    t = np.linspace(-1, 1, 25); W = lambda q: 2.6 * k * max(0, 1 - abs(q) ** 2.6) ** 0.75 + 0.1; Z = lambda q: 3.4 * abs(q) ** 3 * k + deep
    for sd in (-1, 1): rim.tube([put(q * L, -sd * W(q), Z(q)) for q in t], 0.16 * k, 6)
    dk = Geo(); dk.grid([[put(q * L, -sd * W(q) * 0.95, Z(q) - 0.7 * k) for q in t] for sd in (-1, 1)]); G.add(dk, M['wood'])
    for sg in (-1, 1): N = [put(sg * (L - 0.7 * k), 0, 3.0 * k), put(sg * (L + 0.5 * k), 0, 5.6 * k), put(sg * (L + 0.9 * k), 0, 8.0 * k), put(sg * (L + 1.0 * k), 0, 9.6 * k)]; rim.tube(N, np.array([0.5, 0.5, 0.44, 0.46]) * k, 10, 1, 4); beast(rim, eye, tooth, put(sg * (L + 1.4 * k), 0, 10.2 * k), put(sg, 0, 0) - put(0, 0, 0), (0, 0, 1), 1.25 * k)
    hull.add(G, M['hull'], sharp=70); G.add(rim, M['wood']); G.add(eye, M['rune']); G.add(tooth, M['bone'])
    if sail:
        m, w = Geo(), Skin(); m.tube([put(0, 0, deep - 1), put(0, 0, 15.5 * k)], 0.26 * k, 8); m.tube([put(-5.6 * k, -0.4, 14.4 * k), put(5.6 * k, -0.4, 14.4 * k)], 0.18 * k, 8); G.add(m, M['wood']); u, v = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(0, 1, 9)); n = 0
        for o in (0, 0.06): f = -1 if o else 1; n = len(w.v); w.sheet(put(u * 5.4 * k, (0.5 + o + 1.5 * np.sin(v * math.pi) * (1 - 0.5 * u * u)) * M['belly'], (5.6 + 8.8 * v + 0.5 * u * u * (1 - v)) * k)[::f], np.stack([(u * M['belly'] + 1) / 2, v], -1)[::f]); w.mark(np.stack([u, (1 - v) ** 1.2], -1)[::f], n)
        w.add(G, M['sail'], turn=False, sharp=80, move=dict(do='sway', amp=0.16))


def star_of_winter(x, y):
    """The sign of the deck: six arms of frost, bound by one woven ring."""
    arm = lambda u, v: U(line(u, v, (0.18, 0), (0.98, 0), 0.075, 0.03), line(u, np.abs(v), (0.5, 0), (0.74, 0.22), 0.055, 0.025)); return U(round_(x, y, 6, arm), C(np.abs(np.hypot(x, y) - 0.36 - 0.045 * np.sin(6 * np.arctan2(y, x) - T / 4)) - 0.045, round_(x, y, 6, lambda u, v: np.abs(v) - 0.11)))


def build(G):
    k = Sky(); k.fade((-1, '#7a98b4'), (-0.08, '#b8d0e0'), (0.0, '#f6dcd6', 1.0), (0.06, '#b8c4e2'), (0.15, '#6c98d0'), (0.34, '#2f60a8'), (1, '#16306c')); k.light((9, 12, 3), '#ffd8b0', 1.6, 0.5, 2, 9); lights(k); k.clouds('#fbeef0', '#8fa4cc', 0.24, 1.5, 0.0, 0.16, 12, 3.5); k.hills('#7f9ac4', 9, -3, 1.9, haze='#c4cce6'); G.panorama(k, 0.85)
    G.sun((7, -5, 17), '#fff2e4', 3.2, 0.1); G.haze = ('#8fafd8', 0.42); G.calm = 0.35; G.tone = 0.072; G.lift = dict(floor=(0.06, 0.45), land=(0.2, 0.7), prop=(0.09, 0.55))
    wood, dark, iron, snow, rune, bone, tree = stone('wood', OAK, '#6e4830', 0.75, 0.9, 0.15, cracks=0), stone('dark', '#5c3f2c', DARK, 0.8, 0.8, 0.2, cracks=0), plain('iron', IRON, 0.7, 0.4, bump=0.04), stone('snow', SNOW, '#d2e0f0', 0.9, 0.3, 0.06, cracks=0), plain('rune', RUNE, glow=1.0), plain('bone', BONE, 0, 0.5), snowy('tree', '#7c6654', '#54443c', at=0.72)
    # The deck: dark oak, frost at its edges, woven bands for a border.
    def frost(x, y):
        d = np.maximum(np.abs(x) - 13.4, np.abs(y) - 11.6); f = ease(d + 2.2 * np.maximum(noise(x, y, 0.18, 5) + 0.5 * noise(x, y, 0.45, 6), -0.4), -1.3, 0.2); breath = ease(d + 4 + 2.4 * noise(x, y, 0.3, 15), 0, 4.5) * 0.22; warm = 0.2 * np.exp(-((x / 4.2) ** 2 + ((y - 13) / 5) ** 2)); a = np.maximum(np.maximum(f * 0.94, breath), warm); col = lin('#b8cfe2') * (1 - f[..., None]) + lin('#dfe9f4') * f[..., None]; col = np.where((warm > np.maximum(f, breath))[..., None], lin('#ffb468'), col); return np.concatenate([col, a[..., None]], -1)
    slab, metal = stone('slab', '#6a4e3c', '#553d30', 0.7, 0.5, 0.08, cracks=0), plain('inlay', '#b4c6d2', 0.6, 0.4); painted(slab, 15, frost)
    G.floor(slab, MID('panel', '#51504f', '#454443'), metal, star=0, layout='plank', step=1.9, shape=rrect(0, 0, 27.8, 24.4, 1.6, 4), runes=False); c = Canvas(12, 0.9, '#3c2c26', 80); braid(c, c.x, c.y - 0.45, 0.2, 0.075, '#a9bcc8', '#251a18', 2.4); m = c.material('border', 0.6); b = Skin()
    for sg in (-1, 1): x0, y0 = 11.9, 11.62; b.sheet([[(x, sg * y0 + o * 0.36, 0.01) for x in (-x0, x0)] for o in (-1, 1)], [[(0, q), (1.98, q)] for q in (0, 1)]); b.sheet([[(sg * 13.32 - o * 0.36, y, 0.01) for y in (-10.2, 10.2)] for o in (-1, 1)], [[(0, q), (1.7, q)] for q in (0, 1)])
    next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE').extension = 'REPEAT'; b.add(G, m, part='floor', smooth=False, ink=True); s = Mesh()  # the middle: six arms of frost and a woven ring
    for i in range(6):
        a = i * T / 6 + T / 4; q, w = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); s.prism([tuple(p) for p in (q * 0.24 - w * 0.09, q * 1.12 - w * 0.035, q * 1.18, q * 1.12 + w * 0.035, q * 0.24 + w * 0.09)], -0.1, 0.035, chamfer=0.015)
        for sd in (-1, 1): e = q * math.cos(0.75) + sd * w * math.sin(0.75); n = np.array([-e[1], e[0]]); o = q * 0.66; s.prism([tuple(p) for p in (o - n * 0.05, o + e * 0.36 - n * 0.02, o + e * 0.36 + n * 0.02, o + n * 0.05)], -0.1, 0.03, chamfer=0.01)
    G.add(s, metal, 'floor', False, ink=True); r = Geo(); a = np.linspace(0, T, 96, endpoint=False)
    for ph in (0, math.pi): q = 0.5 + 0.055 * np.sin(6 * a + ph); d = np.stack([np.cos(a), np.sin(a)], -1); r.band(d * (q + 0.028)[:, None], d * (q - 0.028)[:, None], -0.1, 0.034, 0.008)
    G.add(r, metal, 'floor', ink=True); G.edge(wood, iron, 2.6, 2, 0.5)
    # The fjord: blue ice with snow blown over it and long cracks.
    def ice(x, y):
        q = np.hypot(x, y); n = fbm_(x, y); s = ease(n + 0.5 * ease(q, 26, 42), 0.02, 0.3); e = np.minimum(np.abs(noise(x + 3 * noise(x, y, 0.12, 21), y, 0.09, 22)), np.abs(noise(x, y + 3 * noise(x, y, 0.1, 23), 0.14, 24)) * 1.5); cr = ease(e, 0.022, 0.006) * (1 - 0.6 * s); c = lin('#4f9ab8') * (0.85 + 0.35 * noise(x, y, 0.12, 30))[..., None]; c = c * (1 - s[..., None]) + lin(SNOW) * s[..., None]; c = c * (1 - cr[..., None]) + lin('#d8f2fa') * cr[..., None]; return np.concatenate([c, np.ones(x.shape + (1,))], -1)
    fbm_ = lambda x, y: noise(x + 0.5 * y, y, 0.11, 40) * 0.6 + noise(x, y, 0.27, 41) * 0.3 + noise(x, y, 0.6, 42) * 0.12
    def bank(x, y, r, a): d = np.maximum(np.abs(x) - 13.9, np.abs(y) - 12.2); return -2.5 + 1.7 * np.exp(-np.maximum(d, 0) / 1.6) * ease(noise(x, y, 0.14, 9), -0.1, 0.5) + 0.12 * noise(x, y, 0.3, 1) + ease(r, 25, 44) * (2.2 + 3.0 * noise(x, y, 0.1, 4))
    G.ground(painted(plain('ice', ICE, 0, 0.45), 47, ice, 2048), bank, (144, 44), 11.5); drifts(G, snow, [(-13.0, 11.8, 4.4, 2.8, 0.5), (13.2, 11.6, 4.0, 3.2, 0.48), (13.9, -11.2, 3.0, 3.4, 0.4), (-14, -11.4, 3.4, 2.8, 0.44), (-14.9, 4.2, 1.8, 3.6, 0.3), (14.9, -1.6, 1.8, 3.8, 0.3)], ripple=0.03)
    g = Geo(); rnd = random.Random(7)
    for x, y, q in ((-16.4, -3, 1.5), (-17.4, -5.4, 1.1), (16.8, 6.4, 1.6), (18.2, 3.6, 1.1), (-15.2, 14.6, 1.4), (15.6, 14.8, 1.5), (16.4, -7.6, 1.2), (-17, 8.2, 1.2), (-4, -16, 1.3), (6, -16.5, 1.1)): g.lathe([(q * 1.05, -1.0), (q * 1.15, 0.2), (q * 0.95, 0.75), (q * 0.7, 0.85)], (x, y, -2.4), 6, lambda t, h, s=x: 1 + 0.2 * np.sin(t * 2 + s) + 0.1 * np.sin(t * 5 + s), turn=x, lean=(rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)))
    G.add(g, stone('floe', '#c4e6f2', '#8cc8de', 0.25, 0.5, 0.06, cracks=0), sharp=30)
    # Ribs of old ships on both sides, a board of shields between them.
    ribs_, tim = Skin(), timber(); board, clasp, white, sh = Geo(), Geo(), Geo(), []
    for sg in (-1, 1):
        for i, y in enumerate((-15.5, -7.5, 0.5, 8.5, 16.5)):
            h = 1.0 + 0.05 * i; pts = [(sg * 16.6, y, -3.4), (sg * 18.4, y, 1.2), (sg * 18.9, y, 5.6), (sg * 17.6, y, 10.2), (sg * 14.4, y, 13.8 * h), (sg * 10.2, y, 16.0 * h)]; beam(ribs_, pts, [0.75, 0.75, 0.72, 0.66, 0.56, 0.4], [0.85, 0.85, 0.8, 0.72, 0.6, 0.4], (0, -sg, 0), 4); p = curve(pts, 4)[6::2]; white.tube(p + np.array([sg * 0.35, 0, 0.42]), np.interp(np.linspace(0, 1, len(p)), [0, 0.15, 0.8, 1], [0.02, 0.4, 0.45, 0.1]), 8, 0.7)
        for j, y in enumerate((-11.5, -3.5, 4.5, 12.5)):
            board.box((sg * 17.7, y, -0.3), (0.35, 7.0, 0.9), 0, 0.06); board.box((sg * 17.9, y, 0.65), (0.35, 7.0, 0.8), 0, 0.06); white.tube([(sg * 17.9, y - 3.2, 1.5), (sg * 17.9, y, 1.55), (sg * 17.9, y + 3.2, 1.5)], [0.1, 0.24, 0.1], 7, 0.8, 3); sh += [(sg * 17.25, y + o, 0.55, 0 if sg < 0 else math.pi, 0.3) for o in (-2.05, 0.0, 2.05)]
    ribs_.add(G, tim, sharp=60)
    # The hall: its roof is a ship turned over; the door stands open and warm.
    Y, top, half = 21.5, 15.0, 8.8; prof = lambda v: half * np.maximum(1 - v ** 1.9, 0) ** 0.72; v = np.linspace(0, 1, 15); front = Canvas(18, 16, OAK, 56); grain(front, plank=0.9); x, y = front.x - 9, front.y; arch = lambda w, h: np.where(y < h - w, np.abs(x) - w, disc(x, y, w, 0, h - w))
    front.shade(np.interp(y, [0, 7, 16], [1.25, 1.12, 0.95]).astype(np.float32)); d = arch(2.6, 7.2); q = np.maximum(np.abs(arch(3.3, 7.95)) - 0.62, 0.0 - y); w = Canvas(18, 16, DARK, 56); th = np.where(y < 4.65, y, 4.65 + np.arctan2(y - 4.65, np.abs(x)) * 3.3); braid(w, th, arch(3.3, 7.95), 0.3, 0.12, CARVED, '#33201a', 2.4); front.c = np.where((q < 0)[..., None], w.c, front.c); front.lay(CARVED, np.abs(q) - 0.05); front.lay('#2a1a16', d)
    for sg in (-1, 1): front.lay('#33201a', disc(x, y, 1.15, sg * 5.6, 4.6)); front.lay(CARVED, np.abs(disc(x, y, 1.15, sg * 5.6, 4.6)) - 0.1); front.lay('#ffc070', np.maximum(disc(x, y, 0.9, sg * 5.6, 4.6), 0.07 - np.abs(np.abs(x - sg * 5.6) - 0.32)))
    front.lay('#9fc4d8', star_of_winter(x / 1.75, (y - 10.6) / 1.75)); f = Skin(); u = np.linspace(-1, 1, 9); f.sheet([[(q_ * prof(t), Y, -1.6 + top * t) for q_ in u] for t in v], [[(0.5 + q_ * prof(t) / 18, top * t / 16) for q_ in u] for t in v]); f.add(G, front.material('front', 0.75), smooth=False)
    tiles = Canvas(16, 18, '#4c5666', 48)
    for i in range(17):  # rows of shingles, each with a light lower edge; snow lies thicker towards the ridge
        y0 = 18 - i * 1.05; t = tile(tiles.x + 0.6 * (i % 2), 1.2); row = np.maximum(np.maximum(np.abs(t) - 0.57, tiles.y - y0), U(y0 - 1.0 - tiles.y, 9 + tiles.y * 0)); d = np.maximum(U(np.maximum(np.abs(t) - 0.56, y0 - 0.75 - tiles.y), disc(t, tiles.y, 0.56, 0, y0 - 0.75)), tiles.y - y0); tiles.lay('#2c3442', d - 0.05); tiles.lay('#5c6a7c' if i % 3 else '#667488', d)
    tiles.lay(SNOW, 0.5 * (13.5 - tiles.y) + 1.6 * noise(tiles.x, tiles.y, 0.35, 8) - 0.35 * np.cos(tiles.x * 5.2)); rf = Skin(); yy = np.linspace(-0.9, 15, 7)
    for sg in (-1, 1): rf.sheet([[(sg * (prof(t) + 0.35), Y + q, -1.6 + (top + 0.35 + 0.9 * (1 - q / 15) ** 2 * t) * t) for q in yy] for t in v], [[((q + 0.9) / 16, t) for q in yy] for t in v])
    rf.add(G, tiles.material('tiles', 0.8), sharp=60); P = [(prof(t), -1.6 + (top + 1.2 * t) * t) for t in np.linspace(0, 0.985, 9)]; barge, head, eye = Skin(), Geo(), Geo()
    for sg in (-1, 1): e = [(sg * (x + 0.15), Y - 0.8, z) for x, z in P] + [(-sg * 1.3, Y - 0.8, 16.9), (-sg * 2.9, Y - 0.8, 18.6)]; beam(barge, e, 0.5, 0.62, (0, -sg, 0), 3); beast(head, eye, eye, (-sg * 3.4, Y - 0.8, 19.1), (-sg, 0, 0.25), (0, 0, 1), 1.35)
    barge.add(G, tim, sharp=60); G.add(head, wood); c = Canvas(5.2, 7.2, '#f0a850'); x, y = c.x - 2.6, c.y; c.shade((0.42 + 0.75 * np.exp(-((x / 1.9) ** 2 + ((y - 2.2) / 2.6) ** 2)))[..., None] ** np.array([0.8, 1.15, 1.5])); [c.lay('#7a4422', box(x, y, w_, 3.6, sg * u_, 3.6), a_) for sg in (-1, 1) for u_, w_, a_ in ((0.95, 0.13, 0.35), (1.75, 0.24, 0.7))]; c.lay('#ffe0a0', U(*[lens(*turned(x - u_, y - 1.0 - h_, T / 4), h_, 0.3) for u_, h_ in ((-0.28, 0.6), (0, 0.95), (0.3, 0.55))]), 0.9); c.lay('#5a3220', box(x, y, 0.75, 0.16, 0, 0.75)); k_ = Skin()
    k_.sheet([[(u_ * (2.6 if t < 4.6 else math.sqrt(max(0, 2.6 ** 2 - (t - 4.6) ** 2))), Y - 0.06, t - 1.6) for u_ in (-1, 0, 1)] for t in (0, 4.6, 5.5, 6.2, 6.8, 7.1, 7.2)], [[(0.5 + 0.5 * u_ * (1 if t < 4.6 else math.sqrt(max(0, 2.6 ** 2 - (t - 4.6) ** 2)) / 2.6), t / 7.2) for u_ in (-1, 0, 1)] for t in (0, 4.6, 5.5, 6.2, 6.8, 7.1, 7.2)]); k_.add(G, c.material('hearth', 0.9, glow=0.9), smooth=False); G.lamp((0, Y - 3.4, 2.4), '#ffb066', 700, 1.5)
    st, steps = Skin(), Geo(); c = Canvas(9, 0.8, OAK, 72); braid(c, c.x, c.y - 0.4, 0.17, 0.07, CARVED, '#33201a', 2.25); c.lay(CARVED, 0.34 - np.abs(c.y - 0.4))  # broad steps with woven fronts
    for i in range(3): w_ = 7.4 - i * 1.0; y0 = 16.6 + i * 1.5; z = -1.75 + i * 0.75 - 0.8; steps.box((0, y0 + 3, z), (w_ * 2, 6, 0.8), 0, 0.05); st.wall((-w_, y0 - 0.02), (w_, y0 - 0.02), z, z + 0.78, uv=(0, w_ * 2 / 9, 0, 1))
    m = c.material('step', 0.75); next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE').extension = 'REPEAT'; st.add(G, m, smooth=False); G.add(board, wood); G.add(steps, snowy('steps', '#6e5442', '#5a4234', at=1.06))
    # Two standing stones with marks of light.
    q, l = snowy('stone', '#7488a0', '#5a6c84', at=0.6), Geo(); g = Geo(); mark = random.Random(11)
    for sg in (-1, 1):
        X, Z = sg * 12.6, -2.4; g.lathe([(1.75, 0), (1.62, 1.4), (1.5, 4.2), (1.2, 6.2), (0.7, 7.2), (0.05, 7.6)], (X, 15.8, Z), 10, lambda t, h, s=sg: 1 + 0.07 * np.sin(t * 3 + s) + 0.05 * np.sin(t * 5), (1.0, 0.55), sg * 0.12)
        for i in range(4):
            z = Z + 2.3 + i * 1.1; o = lambda x, h: (X + x, 15.8 - 0.98 + 0.2 * max(0, z - 1) / 4 + abs(x) * 0.14 - 0.02, z + h); l.tube([o(-0.02, -0.38), o(0.02, 0.38)], 0.065, 5)
            for h in mark.sample((-0.3, -0.05, 0.12, 0.34), 2): e = mark.choice((-1, 1)); l.tube([o(0, h), o(e * 0.36, h - 0.2 * mark.choice((-1, 1)))], 0.06, 5)
    G.add(g, q, sharp=50); G.add(l, rune)
    # The world tree behind the hall: its roots come down on both sides and grip the ice.
    g = Geo(); g.tube([(1, 40, -4), (0.4, 40, 6), (-0.6, 40.5, 14), (0.6, 41, 22), (0, 41, 29)], [6.4, 4.6, 4.0, 3.9, 3.0], 16, 1, 3)
    for sg in (-1, 1):
        for P, R in (([(2, 37, 13), (8.5, 32, 16.5), (13.0, 25, 10.5), (15.2, 20.6, 3.0), (17.4, 18.6, -1.4), (20.6, 16.4, -3.2)], [2.2, 1.7, 1.35, 1.15, 0.85, 0.3]), ([(3, 39, 8), (14, 34, 9.5), (20.5, 28, 4), (23.5, 22, -1.0), (27, 17, -3.0)], [2.2, 1.6, 1.3, 1.0, 0.3]), ([(12.6, 26, 11.2), (10.8, 21.8, 7.0), (10.6, 19.4, 2.2), (9.6, 17.8, -1.0), (8.6, 16.6, -2.6)], [0.8, 0.7, 0.6, 0.5, 0.2]), ([(0.5, 41, 24), (7, 40, 29), (15, 37, 31), (22, 34, 35)], [2.4, 1.5, 0.9, 0.2]), ([(6, 40, 28.4), (10, 38, 34), (13, 36, 40)], [1.0, 0.7, 0.15]), ([(14, 37.4, 30.8), (20, 34, 28.6), (25, 31, 29.4)], [0.75, 0.5, 0.12])): g.tube([(sg * x, y, z) for x, y, z in P], R, 9, 1, 3)
    G.add(g, tree, sharp=70)
    # Mountains round the fjord, and a ship that never sailed again behind the player.
    crags(G, snowy('crag', '#6c80a0', '#50627e', at=0.5), [(*far(a, r), w, h) for a, r, w, h in ((0.12, 40, 6, 11), (0.6, 43, 8, 16), (2.52, 43, 8, 15), (3.02, 40, 6, 12), (3.62, 40, 6, 10), (5.78, 40, 6, 11))], -4, 16)
    c = grain(Canvas(26, 3.2, '#7a5238', 40), 'x', 0.53); c.lay(CARVED, np.abs(c.y - 2.9) - 0.07); hull = c.material('hull', 0.75); c = Canvas(11, 9, BONE, 48); c.lay('#4c7896', np.sin(c.x * T / 2.75) * 0.44); c.lay(BONE, disc(c.x, c.y, 2.7, 5.5, 4.6)); c.lay(RED, np.abs(disc(c.x, c.y, 2.7, 5.5, 4.6)) - 0.14); c.lay('#33506a', star_of_winter((c.x - 5.5) / 2.2, (c.y - 4.6) / 2.2)); M = dict(hull=hull, wood=dark, rune=plain('eye', '#ffd070', glow=0.8), bone=bone, sail=c.material('sail', 0.85), belly=1)
    G.add(eye, bone); longship(G, (0, -36, -3.2), 12, math.pi + 0.08, M); longship(G, (-27.5, 8, -3.6), 9, T / 4 + 0.25, M, False)
    shields(G, sh); G.add(white, snow, sharp=80)
    for x, y in ((-12.3, 10.4), (12.3, 10.4), (-12.6, 0), (12.6, 0)): G.brazier(iron, plain('fire', '#ffa848', glow=1.1), x, y, 0, 0.7, 60, '#ffa858')
    G.info.update(fill=['#d4e4fa', '#8a8478', 0.8], fog=['#a2bee2', 75, 210], shadow=0.45, shade='#0c1428', specks=dict(n=120, color='#f4faff', light=0.55, speed=-0.28, size=0.07, sway=1.0))
