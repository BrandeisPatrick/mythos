"""Starship, Nebula Roads: the flight deck of a great carrier in the middle of an orange and blue nebula, its runway lights leading out to the fleet."""
from ground import *
from skin import *

PEARL, STEEL, ORANGE, SKY, GLASS = '#f1f3f6', '#33415e', '#f58a2c', '#6cd0ff', '#0f1c36'


def soft(P, z): return [(x, y, z) for x, y in P]


def hull(g, at, long, wide, high, turn=0.0, n=30, m=28, pitch=0.0, nose=0.62):
    """The one hull line of the fleet: a spindle, thickest behind its middle, its tail cut off for the engine. u runs from the tail to the bow, v round it from starboard over the top."""
    k = len(g.v); u = np.linspace(0, 1, n); u = 0.5 * u + 0.5 * ease(u); s = np.where(u < 0.38, 0.62 + 0.38 * np.sin(u / 0.38 * math.pi / 2), np.maximum(1 - ((u - 0.38) / 0.62) ** 2.1, 0.0) ** nose); s[-1] = 0.012; b = np.arange(m) * T / m
    g.sheet([np.stack([wide / 2 * q * np.cos(b), b * 0 + (w - 0.45) * long, high / 2 * q * np.sin(b) * np.where(np.sin(b) < 0, 0.8, 1.0) + 0.05 * high * q], -1) for q, w in zip(s, u)], (False, True), (True, True), us=u); moved(g, k, (0, 0, 0), 0, pitch); moved(g, k, at, turn)


def livery(name, windows, long, ring=0.8, plates=9, px=(2048, 512), floor='#8ea4cc'):
    """Pearl lacquer, one row of windows on each side, the orange ring round the bow, plate lines wide apart."""
    def f(u, v):
        up = 0.5 + 0.5 * np.sin(v * T); p = lay(lay(paint(u, PEARL), floor, 0.9 * (1 - ease(up, 0.1, 0.62))), '#c9d8f2', 0.5 * (1 - ease(u, 0.0, 0.5))); side = np.abs(((v + 0.25) % 0.5) - 0.25)  # 0 at both flanks
        p = lay(p, STEEL, 0.95 * (ease(side, 0.076, 0.08) * (1 - ease(side, 0.106, 0.11))) * (np.sin(v * T) < 0) * ease(u, 0.08, 0.085) * (1 - ease(u, 0.9, 0.93)))  # a dark keel band
        p = lay(p, '#93a6c6', 0.65 * np.maximum(stroke(every(u, plates) * long, 0.03 * long / 14, 0.5), stroke(np.minimum(np.abs(v - 0.18), np.abs(v - 0.32)) * 14, 0.035)) * (u < ring - 0.03))
        row = (np.abs(v - 0.045) < 0.016) | (np.abs(v - 0.455) < 0.016); c = np.abs(every(u, windows)) * windows < 0.33; win = row & c & (u > 0.2) & (u < ring - 0.09); p = lay(p, GLASS, ((np.abs(v - 0.045) < 0.026) | (np.abs(v - 0.455) < 0.026)) & (u > 0.19) & (u < ring - 0.08)); p = lay(p, '#ffdc9c', win)
        p = lay(p, ORANGE, stroke(u - ring, 0.03, 0.1)); p = lay(p, STEEL, np.maximum(stroke(u - ring + 0.038, 0.004, 0.2), stroke(u - ring - 0.038, 0.004, 0.2))); p = lay(p, STEEL, 1 - ease(u, 0.055, 0.06)); return p, np.where(win, 0.9, 0.0)
    return skin(name, f, px, 0.32)


def engine(m, l, at, r, turn=0.0, deep=0.6):
    """The one round engine: a thick ring, and blue fire deep in it. It looks backwards (-y before turning)."""
    k, j = len(m.v), len(l.v); m.lathe([(r * 0.72, -deep * r), (r * 1.0, -deep * r), (r * 1.12, -0.2 * r), (r * 1.08, 0.12 * r), (r * 0.92, 0.2 * r), (r * 0.78, 0.1 * r), (r * 0.7, -0.4 * r)], (0, 0, 0), 26); l.lathe([(r * 0.74, 0.0), (r * 0.5, 0.05 * r), (0.02, 0.09 * r)], (0, 0, 0), 22)
    for g, i in ((m, k), (l, j)): v = np.array(g.v[i:]); v = np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1); c, s = math.cos(turn), math.sin(turn); g.v[i:] = [(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z) for x, y, z in v]


def fin(g, P, thick, at=(0, 0, 0), turn=0.0, lean=0.0):
    """A wing or a tail: an outline in the plane of length and height, rounded, drawn up and leaning."""
    k = len(g.v); q = np.array(P, float); c = q.mean(0); g.sheet([np.stack([q[:, 0] * 0 + o * thick / 2, c[0] + (q[:, 0] - c[0]) * s, c[1] + (q[:, 1] - c[1]) * s], -1) for o, s in ((-1, 0.9), (-0.7, 0.98), (0, 1.0), (0.7, 0.98), (1, 0.9))], (False, True), (True, True)); moved(g, k, (0, 0, 0), 0, lean, 1, 1); moved(g, k, at, turn)


def wing(out, at): return [(x * out, at * 0.6 + y * out) for x, y in ((0.55, 0.0), (0.42, 0.34), (0.1, 0.72), (-0.42, 1.0), (-0.78, 1.04), (-0.86, 0.92), (-0.66, 0.7), (-0.5, 0.4), (-0.52, 0.0))]  # swept back and round, like the fin of a ray


def build(G):
    k = Sky(); k.fade((-1, '#101c48'), (-0.3, '#1c3a80'), (0.0, '#3f74c8', 0.95), (0.16, '#2c56ac'), (0.45, '#1b3580'), (1, '#0f1c4c')); d = k.d; at = lambda *a: np.array(a, np.float32) / np.linalg.norm(a)
    w = d * np.array([1.5, 1.5, 2.6], np.float32); warp = np.stack([fbm(w * 1.1, 3, 41), fbm(w * 1.1, 3, 47), fbm(w * 1.1, 3, 53)], -1); n1, n2, n3 = fbm(w * 1.3 + 1.5 * warp, 5, 5), fbm(w * 1.9 + 1.3 * warp, 5, 15), fbm(w * 1.0 + 1.9 * warp, 4, 25)
    river = np.exp(-((d @ at(0.42, -0.3, 0.86) - 0.36 - 0.35 * n3) / 0.34) ** 2) * ease(k.up, -0.35, 0.05)  # one broad river of gas across the sky
    k.lay(lin('#5fc0f0') * 0.95, 0.75 * ease(n2, -0.22, 0.42) * (0.35 + 0.65 * river)); k.lay(lin('#ee7a34') * 1.0, 0.95 * river * ease(n1, -0.22, 0.26)); k.lay(lin('#ffc27c') * 1.0, 0.85 * river * ease(n1, 0.02, 0.4)); k.lay(lin('#ffeccc') * 0.98, 0.7 * river ** 2 * ease(n1, 0.2, 0.52)); k.lay(lin('#1a2c6c'), 0.62 * ease(n3, 0.1, 0.42) * ease(-n1, -0.05, 0.3)); k.stars(1500, 5, 0.9)
    k.ball((-15, 24, 8.4), 8.5, '#ffd2a0', '#d8743c', (-6, -11, 9)); q = at(-15, 24, 8.4); ax = at(0.42, -0.25, 0.9); r = np.degrees(np.arccos(np.clip(d @ q, -1, 1))); h = d @ ax - q @ ax; e = np.hypot(h * 57.3 / 0.24, d @ (np.cross(ax, q) / np.linalg.norm(np.cross(ax, q))) * 57.3); k.lay(lin('#fff0dc') * 0.95, 0.85 * (stroke(e - 13.6, 1.5, 0.25) + 0.7 * stroke(e - 16.4, 0.7, 0.3)) * ((r > 8.6) | (h < 0)) * (r < 25)); k.ball((21, 20, 13), 2.6, '#bfe4ff', '#5a8cd0', (-6, -11, 9))
    k.c *= 0.9; G.panorama(k, 1.25); G.sun((-6, -11, 17), '#fff2e2', 3.2); G.haze = ('#6d95dc', 0.2); G.calm = 0.4; G.tone = 0.056; G.lift = dict(floor=(0.03, 0.6), land=(0.05, 0.6), prop=(0.09, 0.62))
    slab, metal, steel, org, lampw, lampo, fire = stone('slab', '#667083', '#586276', 0.4, 0.5, 0.03, cracks=0), plain('pearlm', '#e9edf3', 0.1, 0.35), plain('steel', STEEL, 0.55, 0.38), plain('orange', ORANGE, 0, 0.32), plain('lampw', '#7fcfff', glow=0.8), plain('lampo', '#ffa648', glow=0.85), plain('fire', '#7fd8ff', glow=1.0)
    # The deck: large plates with cut corners; the runway runs through between the rows, its marks stay at the sides.
    s_, c_ = 14.2, 5.4; P = dense(np.array([(s_, -s_ + c_), (s_, s_ - c_), (s_ - c_, s_), (c_ - s_, s_), (-s_, s_ - c_), (-s_, c_ - s_), (c_ - s_, -s_), (s_ - c_, -s_)]), 0.7)
    for _ in range(3): P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
    G.floor(slab, MID('panel', '#4d5667', '#434c5d'), metal, star=0, layout='brick', step=2.3, shape=P, rim=False); m, o = Geo(), Geo(); bpy.data.materials['joint'].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = rgb('#262e3e')
    m.band(inset(P, 0.28), inset(P, 0.42), -0.1, 0.022, 0.005); o.band(inset(P, 0.62), inset(P, 0.86), -0.1, 0.022, 0.005)
    for sg in (-1, 1):
        for i in range(8): m.band(rrect(sg * 11.35, -7.7 + i * 2.2, 0.16, 1.2, 0.05, 2), rrect(sg * 11.35, -7.7 + i * 2.2, 0.06, 1.1, 0.02, 2), -0.1, 0.022, 0.004)
        for y0 in (-1, 1):
            for i in range(3): y = y0 * (9.6 + i * 0.62); q = [(sg * 1.5, y), (sg * 0.0, y + y0 * 0.75), (sg * 0.0, y + y0 * 1.05), (sg * 1.5, y + y0 * 0.3)]; q = np.array(q if sg * y0 > 0 else q[::-1]); o.grid([[(*p, z) for p in q] for z in (-0.1, 0.022)], (False, True), (False, True))
    o.band(circle(0.98, 96), circle(0.84, 96), -0.1, 0.036, 0.01); hullline = [(x * 0.66, w * 0.17) for x in np.linspace(-1, 1, 15) for w in [max(0.03, 1 - abs(x) ** 2.2)]]; P3 = hullline + [(x, -y) for x, y in hullline[::-1]]; m.grid([[(*p, z) for p in P3[::-1]] for z in (-0.1, 0.04)], (False, True), (False, True))
    G.add(m, metal, 'floor', ink=True); G.add(o, org, 'floor', ink=True); G.edge(metal, org, 1.0, 1, 0.25)
    # The carrier under it: the same hull line as the fleet, but as long as the horizon. Its back is the runway.
    ys = np.linspace(-46, 46, 47); us = (ys + 46) / 92; wd = 21.5 * np.clip(1 - np.abs((ys + 6) / 54) ** 3.2, 0, 1) ** 0.5 + 0.6; sec = np.array([(0, 0), (0.3, 0), (0.62, -0.06), (0.86, -0.26), (0.98, -0.62), (1.0, -1.0), (0.93, -1.6), (0.74, -2.5), (0.42, -3.3), (0, -3.6)]); sec = np.r_[sec, (sec * (-1, 1))[-2:0:-1]][::-1]; g = Skin()
    vs = lambda v: v; g.sheet([np.stack([sec[:, 0] * w, sec[:, 0] * 0 + y, -1.05 + sec[:, 1] * 2.6 * (0.55 + 0.45 * w / 21.5)], -1) for y, w in zip(ys, wd)], (False, True), (True, True))
    def body(u, v):  # v: the section starts under the keel on the left and comes over the top; 18 steps
        j = v * 18; y = u * 92 - 46; p = lay(paint(u, '#e9eef6'), '#8ea2c8', np.clip(np.interp(j, [0, 3, 5, 13, 15, 18], [1, 0.7, 0, 0, 0.7, 1]), 0, 1)); top = np.abs(j - 9); near = np.hypot(y, 0) < 60
        p = lay(p, '#99a9c4', 0.7 * np.maximum(stroke((y + 1.5) % 7 - 3.5, 0.06), stroke(top - 2.05, 0.022) + stroke(top - 3.0, 0.022))); p = lay(p, GLASS, stroke(top - 4.45, 0.2, 0.08) * (np.abs(y) < 38)); win = (np.abs(top - 4.45) < 0.12) & ((y % 1.7) < 1.05) & (np.abs(y) < 37); p = lay(p, '#ffd894', win); p = lay(p, ORANGE, stroke(y - 34, 1.3, 0.05)); p = lay(p, STEEL, stroke(y - 32.2, 0.2, 0.1) + stroke(y - 35.8, 0.2, 0.1)); return p, np.where(win, 0.85, 0)
    put(G, g, skin('carrier', body, (1536, 1024), 0.35), sharp=60)
    way = Skin(); lw, lo = Geo(), Geo()
    for y0, y1 in ((13.6, 45), (-45, -13.6)):
        yy = np.linspace(y0, y1, 9); way.sheet([[(x * (1 - 0.45 * max(0, abs(y) - 14) / 31), y, z) for x, z in ((7.4, -1.1), (7.2, -0.72), (-7.2, -0.72), (-7.4, -1.1))] for y in yy], (False, False), u=(0, 1) if y0 > 0 else (1, 0))
        for y in np.linspace(abs(y0) + 2.0, abs(y1) - 1, 10):
            for sg in (-1, 1): w = 7.0 * (1 - 0.45 * (y - 14) / 31); (lo if sg else lw).blob((sg * w, y * (1 if y0 > 0 else -1), -0.6), (0.3, 0.3, 0.24), n=6, rough=0)
    def road(u, v):
        x = (v - 0.5) * 3; p = paint(u, '#4a556c'); p = lay(p, '#39435a', 0.8 * stroke(every(u, 8) * 31, 0.07)); p = lay(p, PEARL, 0.9 * (np.abs(x) < 0.035) * (np.abs(every(u, 9)) * 9 < 0.3)); p = lay(p, ORANGE, stroke(np.abs(x) - 0.43, 0.018, 0.2)); q = (u * 9 - np.abs(x) * 1.6) % 3; return lay(p, ORANGE, (q < 0.3) * (np.abs(x) < 0.26) * (np.abs(x) > 0.08) * 0.9), None
    put(G, way, skin('road', road, (1024, 512), 0.5))
    # On the right flank the bridge, on the left the hangar of the small ones: both rounded, one row of windows each.
    b, B = Skin(), Geo(); wall = skin('bridge', lambda u, v: ((lambda p, w: lay(lay(lay(p, GLASS, stroke(u - 0.66, 0.062, 0.06)), '#ffe0a8', w), ORANGE, stroke(u - 0.5, 0.02, 0.1) + stroke(u - 0.93, 0.012, 0.1)))(lay(lay(paint(u, PEARL), '#a9bad8', 0.9 * (1 - ease(u, 0, 0.45))), '#9aabc8', 0.7 * stroke(every(v, 10) * 30, 0.06) * (u < 0.46)), (np.abs(u - 0.66) < 0.04) & (np.abs(every(v, 26)) * 26 < 0.36)), np.where((np.abs(u - 0.66) < 0.04) & (np.abs(every(v, 26)) * 26 < 0.36), 0.9, 0)), (512, 1024), 0.32)
    spin(b, [(5.0, 0), (4.4, 1.0), (3.4, 2.4), (2.9, 4.2), (2.9, 5.2), (3.7, 6.2), (4.3, 6.9), (4.4, 7.7), (4.0, 8.5), (3.0, 9.1), (1.5, 9.4), (0.02, 9.5)], (19.4, 9.6, -2.6), 40, (0.78, 1.35)); B.tube([(19.4, 9.0, 6.4), (19.4, 9.0, 10.8)], [0.3, 0.1], 8); B.tube([(19.4, 11.2, 6.4), (19.4, 11.6, 9.2)], [0.24, 0.08], 8); B.lathe([(0.1, 0), (1.25, 0.35), (1.35, 0.5), (0.9, 0.4), (0.1, 0.25)], (19.4, 9.0, 8.4), 20)
    spin(b, [(3.4, 0), (3.1, 1.2), (2.5, 2.4), (2.6, 3.0), (3.0, 3.6), (2.8, 4.4), (1.8, 5.0), (0.02, 5.2)], (-20.0, 12.6, -2.6), 34, (0.85, 1.2)); put(G, b, wall)
    small = livery('small', 9, 8, plates=4, px=(1024, 512)); g, w, e = Skin(), Skin(), Geo()
    def fighter(x, y, z, t, s=1.0, tilt=0.0):
        hull(g, (x, y, z), 6.2 * s, 1.9 * s, 1.7 * s, t, 22, 20, tilt); c, n = math.cos(t), math.sin(t); engine(e, lfire, (x + 2.85 * s * n, y - 2.85 * s * c, z + 0.05 * s), 0.95 * s, t, 0.5)
        for sg in (-1, 1): fin(w, wing(2.6 * s, 0.6 * s), 0.24 * s, (x, y, z), t, -sg * 1.45)
    lfire = Geo(); fighter(-18.6, 4.6, -0.5, -0.5, 1.0); fighter(-18.9, -3.4, -0.5, -0.5, 1.0); fighter(19.0, -4.6, -0.5, 0.5, 1.0); [e.lathe([(1.5, 0), (1.3, 0.35), (0.5, 0.6), (0.4, 1.2)], (x, y, -2.0), 16) for x, y in ((-18.6, 4.6), (-18.9, -3.4), (19.0, -4.6))]
    # The fleet: the flagship across the end of the runway, others at her side and behind the player.
    big = Skin(); flag = livery('flag', 30, 34, plates=11); hull(big, (3.0, 37, 11.5), 38, 10.6, 9.0, 1.18, 44, 36, 0.0); t = 1.18; c, n = math.cos(t), math.sin(t); tail = lambda f, sd, up, X=(3.0, 37, 11.5): (X[0] - f * n + sd * c, X[1] + f * c + sd * n, X[2] + up)
    for sd, up, r in ((0, 0.3, 3.7), (-5.0, -1.4, 1.9), (5.0, -1.4, 1.9)): engine(e, lfire, tail(-17.4 if not sd else -11.5, sd, up), r, t)
    [fin(w, wing(9.0, 3.6), 0.9, (3.0, 37, 10.6), t, -sg * 1.75) for sg in (-1, 1)]; spin(b2 := Skin(), [(2.6, 0), (2.3, 1.0), (2.0, 1.6), (2.4, 2.2), (2.0, 3.0), (0.02, 3.3)], tail(-4.5, 0, 3.5), 24, (0.8, 1.5), t); put(G, b2, wall)
    for x, y, z, L_, t in ((-27, 29, 5.0, 14, 1.0), (29, 26, 3.0, 13, 1.35), (-35, 9, 9.5, 15, 0.6), (36, 6, 10.5, 15, -0.5), (-25, -31, 9, 17, 0.5), (24, -33, 12, 17, -0.4)):
        hull(big, (x, y, z), L_, L_ * 0.27, L_ * 0.24, t, 26, 22); c, n = math.cos(t), math.sin(t); engine(e, lfire, (x + 0.47 * L_ * n, y - 0.47 * L_ * c, z + 0.1), L_ * 0.13, t); [fin(w, wing(0.27 * L_, 0.1 * L_), L_ * 0.028, (x, y, z), t, -sg * 1.75) for sg in (-1, 1)]
    # Behind the player: the tail of the carrier, two fins and one great engine ring.
    for sg in (-1, 1): fin(w, [(-44, -2), (-29, -2), (-32, 3), (-36, 8), (-40, 11.5), (-43.5, 12.5), (-45, 11), (-44.5, 5)], 1.6, (sg * 13.5, 0, 0), 0, sg * 0.25)
    put(G, big, flag, sharp=60); put(G, g, small, sharp=60); put(G, w, skin('wing', lambda u, v: (lay(paint(u, '#dfe6f1'), ORANGE, 0 * u), None), (16, 16), 0.32), sharp=45); G.add(e, steel); G.add(B, steel); G.add(lfire, fire, move=dict(do='pulse', amp=0.12, speed=0.9)); G.add(lo, lampo); G.add(lw, lampw)
    # Far below lies the nebula like a sea of cloud.
    def gas(x, y): p = np.stack([x * 0.045, y * 0.045, x * 0], -1).astype(np.float32); q = p + 0.9 * np.stack([fbm(p * 1.4, 3, 3), fbm(p * 1.4, 3, 9), x * 0], -1); a, b = fbm(q * 1.5, 5, 11), fbm(q * 1.2, 4, 19); c = lay(lay(lay(paint(x, '#1f3f8e'), '#58b4ec', ease(b, -0.2, 0.42)), '#ea7634', 0.95 * ease(a, 0.0, 0.3)), '#ffc88c', 0.8 * ease(a, 0.2, 0.5)); return np.concatenate([c, np.ones(x.shape + (1,), np.float32)], -1)
    G.ground(painted(plain('gas', '#2a58b0', 0, 0.9), 46, gas, 1200), lambda x, y, r, a: -15.0 + 1.6 * swell(x, y, 0.1) + 0.6 * swell(x, y, 0.23, 4), r0=8)
    studs(G, metal, lampw, [(sg * 12.4, y) for sg in (-1, 1) for y in (-6.6, 0, 6.6)], '#bfe4ff', 40, 0.32)
    G.info.update(fill=['#cfdcf6', '#33406a', 0.75], fog=['#3a68b8', 60, 170], shade='#050a1c', flow=dict(do='mist', speed=0.04, far=0.03), specks=dict(n=60, color='#dff0ff', light=0.6, speed=0.1, size=0.05, sway=0.6))
