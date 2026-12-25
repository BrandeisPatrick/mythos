"""Topology, The Endless Loop: a white hall without a corner. One ribbon with a single side runs round the table, curls up behind the rival and passes through itself."""
from ground import *
from skin import *

VIOLET, DEEP, BLUE, WHITE = '#b7a4f7', '#7c62d8', '#9fd8f8', '#f6f2ff'


def knot(n=150, a=1.0, b=0.5, z=0.42):
    """The trefoil, lying flat."""
    t = np.arange(n) * T / n; r = a + b * np.cos(3 * t); return np.stack([r * np.cos(2 * t), r * np.sin(2 * t), z * np.sin(3 * t)], -1)


def net(name, along, around, main, edge, line, rough=0.3, px=(1024, 256), band=None):
    """Pearl skin with the fine net of the deck: lines along the form and across it, wide enough to stay calm."""
    def f(u, v):
        p = lay(paint(u, main), edge, 0.55 * (0.5 - 0.5 * np.cos(u * T * 2)) + 0.25 * (0.5 - 0.5 * np.cos(v * T * 2)))
        if band is not None: p = lay(p, band, ease(np.abs((v % 0.5) - 0.0), 0.0, 1) * 0 + (1 - ease(np.minimum(v % 0.5, 0.5 - v % 0.5), 0.035, 0.05)))
        a, b = stroke(every(u, along) * along, 0.045), stroke(every(v + 0.5 / around, around) * around, 0.05); return lay(p, line, 0.75 * np.maximum(a, b)), None
    return skin(name, f, px, rough)


def build(G):
    k = Sky(); k.fade((-1, '#a99ae0'), (-0.1, '#d8ccf6'), (0.0, '#cbb9fa', 0.9), (0.1, '#b6a0f4', 0.88), (0.3, '#9a82ea', 0.85), (0.6, '#8570dc', 0.8), (1, '#6c58c8', 0.8)); k.light((-14, 16, 13), '#fff6ff', 2.2, 0.16, 1.3, 8)
    k.clouds('#ffffff', '#c4b4f2', 0.42, 1.2, 0.02, 0.75, 14, 3.4); d = k.d  # far loops of light in the sky, faint
    for c, r, w, a in (((0.35, 0.8, 0.42), 0.62, 0.016, 0.34), ((-0.1, 0.86, 0.5), 0.72, 0.01, 0.26), ((-0.5, -0.75, 0.42), 0.6, 0.016, 0.32), ((0.2, -0.86, 0.4), 0.7, 0.01, 0.26)): c = np.array(c, np.float32) / np.linalg.norm(c); k.lay(lin('#f6f0ff') * 0.95, a * stroke(np.arccos(np.clip(d @ c, -1, 1)) - r, w, 0.6))
    G.panorama(k, 0.9); G.sun((-6, -11, 17), '#fff4f4', 2.6); G.haze = ('#d8ccfa', 0.3); G.calm = 0.45; G.tone = 0.068; G.lift = dict(floor=(0.03, 0.6), land=(0.4, 0.45), prop=(0.22, 0.6))
    slab, white, violet, inlay, glow = stone('slab', '#6f6a86', '#5f5a78', 0.35, 0.5, 0.03, cracks=0), plain('pearl', '#ece6fb', 0, 0.35), plain('violet', '#9a82ee', 0, 0.3), plain('inlay', '#cdbcff', 0, 0.35), plain('glow', '#c8b4ff', glow=0.8)
    # The table: a soft outline with three swells, a trefoil in its middle, and at the sides the lines of a map that has no edge.
    a = np.linspace(0, T, 160, endpoint=False); P = (14.35 + 0.55 * np.cos(3 * (a - T / 4)))[:, None] * np.stack([np.cos(a), np.sin(a)], -1); G.floor(slab, MID('panel', '#56526a', '#4b475e'), inlay, star=0, layout='rings', step=1.9, shape=P, rim=False, lines=False); bpy.data.materials['joint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgb('#3a3454'); m, e = Geo(), Geo(); st = lambda q, w, g=m, z=0.022: g.band(inset(q, -w), inset(q, w), -0.1, z, 0.005)
    for q, w in ((0.35, 0.09), (0.75, 0.03)): st(inset(P, q), w)
    K = knot(240, 0.72, 0.36)
    for s0 in range(3):  # the knot lies over and under itself: where it dives, the line stops short
        i = np.arange(-38, 39) + 80 * s0 + 20; q = K[i % 240][:, :2]; t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); o = np.stack([-t[:, 1], t[:, 0]], -1); k0 = len(m.v); m.grid([[(*(p + n * w), z) for w, z in ((0.1, -0.1), (0.1, 0.03), (-0.1, 0.03), (-0.1, -0.1))] for p, n in zip(q, o)])
    for sg in (-1, 1):  # beside the field the lines of one map: two hills, the pass between them, and the line that goes round both
        f, x0 = 3.6, sg * 11.2; t = np.linspace(0, T, 120, endpoint=False)
        for b, w in ((0.62, 0.03), (0.86, 0.03), (1.035, 0.05), (1.075, 0.025)):
            c2 = np.cos(2 * t); root = np.sqrt(np.maximum(b ** 4 - np.sin(2 * t) ** 2, 0))
            if b > 1: r = f * np.sqrt(c2 + root); st(np.stack([x0 + r * np.sin(t) * 1.05, r * np.cos(t)], -1)[::-1], w)
            else:
                lim = 0.5 * math.asin(b * b) * 0.9999; h = lim * np.sin(np.linspace(-math.pi / 2, math.pi / 2, 40)); ro = np.sqrt(np.maximum(b ** 4 - np.sin(2 * h) ** 2, 0)); q = np.r_[np.stack([f * np.sqrt(np.cos(2 * h) + ro), h], -1), np.stack([f * np.sqrt(np.cos(2 * h) - ro), h], -1)[-2:0:-1]]
                for up in (-1, 1): P2 = np.stack([x0 + q[:, 0] * np.sin(q[:, 1]) * 1.05, up * q[:, 0] * np.cos(q[:, 1])], -1); st(P2[::-1] if up > 0 else P2, w)
    G.add(m, inlay, 'floor', ink=True); G.edge(white, violet, 0.9, 1, 0.12); q = Skin(); spin(q, [(11.5, -7.4), (9.2, -6.4), (7.8, -5.2), (7.4, -3.9), (8.6, -2.7), (12.4, -1.7), (14.6, -0.85)], n=56, cap=False)
    put(G, q, skin('stem', lambda u, v: (lay(lay(paint(u, '#e8e0fa'), VIOLET, 0.5 * (1 - u)), '#a48ef0', 0.7 * np.maximum(stroke(every(u, 7) * 7, 0.05), stroke(every(v, 42) * 42, 0.05))), None), (512, 1024)))
    # Below: a white floor that rises into the hall without a corner, with the lines of its height.
    def map_(x, y):
        h = fbm(np.stack([x * 0.055, y * 0.055, x * 0], -1).astype(np.float32), 2, 8); l = np.abs((h * 11) % 1 - 0.5); g = np.stack(np.gradient(h * 11), -1); w = np.linalg.norm(g, axis=-1) + 1e-4; r = np.hypot(x, y); c = lay(paint(x, '#ddd2f8'), '#bfb0f0', ease(h, -0.4, 0.4)); return np.concatenate([lay(c, '#a892ee', 0.8 * (1 - ease((0.5 - l) / w, 0.9, 2.1)) * (1 - ease(r, 30, 40))), np.ones(x.shape + (1,), np.float32)], -1)
    G.ground(painted(plain('hall', '#d8ccf6', 0, 0.5), 46, map_, 1400), lambda x, y, r, a: -7.0 + 0.7 * swell(x, y, 0.09) + 9.0 * ease(r, 24, 52) ** 1.3, r0=6)
    # The hall: columns that open at the foot and at the head, so that only round openings are left between them.
    n = 14; R = 37.5; S = T * R / n; H0, H1 = -7.0, 9.6; g = Skin(); hs = (1 - np.cos(np.linspace(0, math.pi, 15))) / 2
    for i in range(n):
        t = (i + 0.5) * T / n + T / 4; x, y = far(t, R, 36); t = math.atan2(y, x); rows = []
        for h in hs:
            w = S / 2 * 1.04 - 5.9 * math.sqrt(max(0, 1 - (2 * h - 1) ** 2)); q = np.arange(16) * T / 16; pw = 0.5 + 0.4 * (2 * h - 1) ** 4 * -1 + 0.4; u, v = np.sign(np.sin(q)) * np.abs(np.sin(q)) ** max(pw, 0.45) * w, np.cos(q) * (1.15 + 0.6 * (2 * h - 1) ** 4); rows.append(np.stack([x + math.cos(t) * v - math.sin(t) * u, y + math.sin(t) * v + math.cos(t) * u, q * 0 + H0 + (H1 - H0) * h], -1))
        g.sheet(rows, (False, True))
    t = np.linspace(0, T, 84, endpoint=False); q = np.linspace(0, T, 12, endpoint=False); C = np.array([far(v, R, 36) for v in t]); D = C / np.linalg.norm(C, axis=1, keepdims=True); g.sheet([[(*(c + o * 2.0 * math.cos(b)), H1 + 0.7 + 1.7 * math.sin(b)) for b in q] for c, o in zip(C, D)], (True, True), v=(0.98, 0.98))
    put(G, g, skin('hallwall', lambda u, v: (lay(lay(lay(paint(u, '#fbf8ff'), '#b29df2', 0.85 * (1 - ease(u, 0.0, 0.55))), '#cfc0fa', 0.6 * ease(u, 0.75, 1.0)), '#b9a7f6', 0.45 * stroke(every(v, 8) * 8, 0.06) * ease(u, 0.1, 0.3) * ease(1 - u, 0.05, 0.3)), None), (256, 256)), sharp=70)
    # The ribbon. Behind the rival it curls once and goes through itself; behind the player it closes, one half turn later.
    side = [(4, 26.0, 3.6), (-5.5, 28.8, 5.8), (-9.4, 29.4, 11.5), (-6.2, 28.8, 17.4), (0, 28.2, 19.6)]; low = [(14, 21.8, 3.0), (19.6, 13, 0.4), (21.0, 2, -2.0), (18.2, -10.5, -3.8), (10, -18.6, -4.2)]
    loop = low[::-1] + side + [(-x, y, z) for x, y, z in side[-2::-1]] + [(-x, y, z) for x, y, z in low] + [(0, -21, -4.2)]
    g = Skin(); p, l = ribbon(g, loop, 4.0, 0.62, 330, 14, 1, 0.0)
    def band(u, v):
        e = np.minimum(v % 0.5, 0.5 - v % 0.5); p = lay(lay(paint(u, '#fdfaff'), '#9c84f4', 0.9 * (0.5 - 0.5 * np.cos(u * T * 4))), BLUE, 0.6 * (0.5 + 0.5 * np.cos(u * T * 6 + 1)) * (0.5 + 0.5 * np.cos(u * T * 4)))
        p = lay(p, '#7f64e0', 0.75 * np.maximum(stroke(every(u, round(l / 1.9)) * l, 0.06), stroke(every(v, 12) * 11, 0.06)) * ease(e, 0.05, 0.08)); return lay(p, DEEP, 1 - ease(e, 0.036, 0.046)), 0.14 * (1 - ease(e, 0.036, 0.046))
    put(G, g, skin('ribbon', band, (4096, 256), 0.25), sharp=70)
    # Four shapes float slowly round the table: a knot, two linked rings, a bottle without an inside, three rings in one.
    pearl, lilac, sky_ = net('n1', 60, 6, '#f8f4ff', '#c6b6fa', '#9078e6'), net('n2', 36, 6, '#b49ff6', '#8d74ea', '#efe8ff'), net('n3', 36, 6, '#b8e4fb', '#92c4f4', '#ffffff'); ring = lambda r, n=56: np.stack([r * np.cos(np.arange(n) * T / n), r * np.sin(np.arange(n) * T / n), np.zeros(n)], -1)
    def afloat(x, y, z, parts, tilt, turn, speed, kk=1.0):
        for pts, r, mt in parts: q = Skin(); rod(q, np.asarray(pts), r, 14); moved(q, 0, (x, y, z), turn, tilt, kk); put(G, q, mt, sharp=80, move=dict(do='turn', at=[x, y, z], axis=[0, 0, 1], speed=speed))
    afloat(-20.0, 8.6, 5.4, [(knot(132, 2.0, 0.95, 0.85), 0.62, pearl)], 1.25, 0.5, 0.1); o = ring(2.0); o2 = np.stack([o[:, 0] + 2.0, o[:, 2], o[:, 1]], -1); afloat(20.0, 8.6, 5.2, [(o - [1, 0, 0], 0.55, lilac), (o2 - [1, 0, 0], 0.55, pearl)], 0.75, -0.4, -0.1)
    afloat(20.5, -6.6, 2.6, [(ring(1.75), 0.5, sky_), (ring(1.75)[:, [0, 2, 1]], 0.5, pearl)], 0.5, 0.6, 0.12); q = Skin()  # the bottle: its neck bends over and goes in at its own side
    spin(q, [(0.02, 0.0), (0.9, 0.04), (1.6, 0.4), (1.85, 1.1), (1.6, 1.9), (1.0, 2.6), (0.62, 3.2), (0.46, 3.9)], n=24); neck = np.array([(0, 0, 3.75), (0.02, 0, 4.4), (0.45, 0, 5.0), (1.2, 0, 5.05), (1.85, 0, 4.5), (2.0, 0, 3.6), (1.8, 0, 2.7), (1.1, 0, 1.9), (0.4, 0, 1.2)]); tm = np.linspace(0, 8, 26); N = np.stack([np.interp(tm, np.arange(9), neck[:, i]) for i in range(3)], -1); N[1:-1] = (N[:-2] + 2 * N[1:-1] + N[2:]) / 4; D = np.gradient(N, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); W = np.stack([D[:, 2], D[:, 0] * 0, -D[:, 0]], -1); b = np.arange(14) * T / 14; rr = np.interp(tm, [0, 2, 6, 8], [0.46, 0.4, 0.42, 0.6])
    q.sheet(N[:, None] + rr[:, None, None] * (np.cos(b)[None, :, None] * W[:, None] + np.sin(b)[None, :, None] * np.array([0, 1.0, 0])), (False, True)); moved(q, 0, (-20.5, -6.8, -0.2), 0.7, 0.18, 1.0); put(G, q, net('n4', 9, 12, '#d6cafc', '#a690f2', '#7f66de', px=(256, 256)), sharp=80, move=dict(do='turn', at=[-20.5, -6.8, 0], axis=[0, 0, 1], speed=-0.1))
    big = net('n5', 90, 8, '#f8f4ff', '#a993f6', '#8268e2', px=(2048, 256)); q = Skin(); rod(q, knot(160, 5.0, 2.4, 2.0), 1.5, 16); moved(q, 0, (0, -36, 9.5), 0.0, math.pi / 2); put(G, q, big, sharp=80)
    studs(G, white, glow, [polar(12.5, t)[:2] for t in (0.92, T / 2 - 0.92, -0.92, 0.92 - T / 2)] + [(sg * 13.1, 0) for sg in (-1, 1)], '#d8c8ff', 40); [G.lamp(polar(14.5, (i + 0.5) * T / 8, -4.4), '#c4b0ff', 130, 1.5) for i in range(8)]
    G.info.update(fill=['#e4dcfa', '#7a6ca8', 0.72], fog=['#cdbef6', 60, 170], shade='#1c1236', shadow=0.5, flow=dict(do='mist', speed=0.035, far=0.02), specks=dict(n=70, color='#ffffff', light=0.55, speed=0.12, size=0.07, sway=0.9))
