"""Puppy, the Backyard Kingdom: a mown lawn inside a giant collar, a dog house as big as a castle, a picket fence, an old tree with a swing, balls and a bowl."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paint import *


def slab(g, P, y0, y1, r=0.12):
    """An outline in x and z, given thickness along y, with rounded edges."""
    P = np.asarray(P, float); Q = inset(P, r); f = lambda R, y: np.c_[R[:, 0], np.full(len(R), y), R[:, 1]]; g.grid([f(Q, y0), f(P, y0 + r), f(P, y1 - r), f(Q, y1)][::-1], (False, True), (True, True))


def turnto(g, k, at, face):
    """Turns what was added after point k, built round 0 and looking to -y, so that it looks to face, and puts it at a place."""
    c, s = math.cos(face + T / 4), math.sin(face + T / 4); g.v[k:] = [(at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z) for x, y, z in g.v[k:]]


def arch(w, h, n=9): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)]


def ball(g, at, r, n=20): g.blob(at, (r, r, r), 1, 0, n)


def bone(g, at, long, r, turn=0.0, up=0.0):
    """A bone, lying (up 0) or standing."""
    d = np.array([math.cos(turn) * math.cos(up), math.sin(turn) * math.cos(up), math.sin(up)]); sd = np.array([-math.sin(turn), math.cos(turn), 0]); at = np.array(at, float); g.tube([at + d * long * u for u in (-0.5, -0.36, 0, 0.36, 0.5)], np.array([1.15, 0.92, 0.8, 0.92, 1.15]) * r, 10)
    for e in (-1, 1): [g.blob(tuple(at + d * e * long * 0.53 + sd * o * r * 0.95), (r * 1.25,) * 3, 1, 0, 8) for o in (-1, 1)]


def paw(k=1.0):
    """The sign: one pad and four toes, as outlines."""
    E = lambda x, y, a, b, t=0.0, n=24: [(x + a * math.cos(q) * math.cos(t) - b * math.sin(q) * math.sin(t), y + a * math.cos(q) * math.sin(t) + b * math.sin(q) * math.cos(t)) for q in np.linspace(0, T, n, endpoint=False)]
    pad = [((0.5 + 0.09 * math.cos(3 * (q - T / 4))) * 1.02 * math.cos(q) * k, (-0.34 + (0.40 + 0.07 * math.cos(3 * (q - T / 4))) * math.sin(q)) * k) for q in np.linspace(0, T, 40, endpoint=False)]
    return [pad] + [[(x * k, y * k) for x, y in E(*e)] for e in ((-0.66, 0.14, 0.17, 0.25, 0.5), (-0.25, 0.52, 0.19, 0.28, 0.14), (0.25, 0.52, 0.19, 0.28, -0.14), (0.66, 0.14, 0.17, 0.25, -0.5))]


def build(G):
    k = Sky(); k.fade((-1, '#5c9448'), (-0.1, '#8cc468'), (0.0, '#e8f4dc', 0.92), (0.07, '#b8e0ec', 0.92), (0.25, '#6cbcec', 0.9), (0.55, '#3a8cd8', 0.85), (1, '#2464b0', 0.8)); k.light((-12, -10, 15), '#fff4d4', 3, 0.35, 4, 8); k.clouds('#fffaf0', '#a8c4e4', 0.42, 1.4, 0.03, 0.6, 14, 3.0); k.hills('#8cc078', 8, -4, 2.2, 6, haze='#d0e8b8', sharp=0, steps=3); G.panorama(k, 0.62); rnd = G.rnd
    G.sun((-9, -8, 16), '#fff0cc', 3.7); G.haze = ('#e0ecd8', 0.26); G.calm = 0.12; G.tone = 0.12; G.lift = dict(floor=(0.075, 0.6), land=(0.1, 0.6), prop=(0.16, 0.55))
    # The field is a lawn, mown in broad squares; the places are flat garden stones.
    def lawn(t):
        q = t.x * 0.7071; w = t.y * 0.7071; a = ((q + w) / 2.6 * math.pi).sin() * ((w - q) / 2.6 * math.pi).sin(); c = t.mix('#5a7e40', '#6a8f4a', a.ease(-0.12, 0.12)); return t.mix(c, '#4c6c3c', t.noise(1.6).ease(0.55, 0.75) * 0.3)
    cream, brass = plain('cream', '#e4d4b0', 0, 0.45), plain('brass', '#e8b850', 0.6, 0.35); R = 14.4
    G.floor(paint('lawn', lawn, 0.95), MID('panel', '#787060', '#6a6456'), cream, layout='rock', shape=circle(R, 96), rim=False); d, m = carve(G, cream, paw(0.98)); G.add(d, MID('disc', '#8a4638', '#7c3e32'), 'floor', False); G.add(m, cream, 'floor', False, ink=True)
    # Round it lies a collar of red leather, with a seam, studs of brass and a round tag at the front.
    red = paint('leather', lambda t: t.mix(t.mix('#7c2a2c', '#8c3430', t.noise(0.5).ease(0.35, 0.65)), '#f4dcb0', t.line(t.angle * 150 / T, 0.32, 0.2) * ((t.r - 13.35).abs().ease(0.035, 0.02)).max((t.r - 15.35).abs().ease(0.05, 0.03)) * t.nz.ease(0.6, 0.9)), 0.5); f = Geo(); f.band(circle(R + 0.1, 160), circle(13.1, 160), -0.2, 0.03, 0.05); G.add(f, red, 'floor', ink=True); s = Geo(); [s.lathe([(0.24, 0), (0.22, 0.07), (0.13, 0.12), (0.01, 0.14)], (*polar(14.1, (i + 0.5) * T / 32)[:2], 0.02), 16) for i in range(32)]; G.add(s, brass, 'floor', ink=True)
    c = Drawn(); a = np.linspace(0, T, 97)[:-1]; prof = [(R - 0.1, 0.03), (15.2, 0.03), (15.62, -0.12), (15.75, -0.5), (15.75, -1.5), (15.4, -2.1)]; c.grid([np.stack([r * np.cos(a), r * np.sin(a), a * 0 + z], -1) for r, z in prof][::-1], (False, True)); lay(G, c, red, sharp=60); b = Drawn()
    for sg in (-1, 1): b.tube([(15.8 * math.cos(q), sg * abs(15.8 * math.sin(q)), z) for q, z in ()] or [(sg * 1.5, -15.9, -0.2), (sg * 1.5, -16.05, -1.7)], 0.22, 8)
    b.lathe([(1.5, 0), (1.62, 0.1), (1.62, 0.3), (1.45, 0.4), (0.02, 0.44)], (0, -17.6, -1.7), 32)
    # The castle of the pack: a dog house with a wide door, two towers that are dog houses themselves, a gable with a bone.
    wall, roof, white, dark = wood('wall', '#ffdc9c', '#f0bc74', '#a0643c', 0.95), tiles('roof', '#e8604c', '#c8443c', '#7c2834', (1.15, 0.95)), paint('trim', lambda t: t.mix('#e8e0d4', '#fffaf0', (t.nz + t.noise(0.6)).ease(0.2, 0.9)), 0.6), paint('inside', lambda t: t.mix('#3c2028', '#7c4430', t.z.ease(5.5, -1.5)), 0.9); W, Ro, Tr, Da = Drawn(), Drawn(), Drawn(), Drawn()
    def house(x, y, z, w, dp, h, gable, face=-T / 4, door=0.5, over=0.8, tall=0.62):
        """Boards, a gable roof whose ridge runs from front to back, a round door framed in white."""
        ks = [len(g.v) for g in (W, Ro, Tr, Da)]; hw, hd = w / 2, dp / 2; slab(W, [(-hw, 0), (hw, 0), (hw, h), (0, h + gable), (-hw, h)], -hd, hd, 0.1)
        n = np.array([gable, hw]) / math.hypot(gable, hw); e = np.array([hw, -gable]) / math.hypot(gable, hw)
        for sg in (-1, 1):
            p = [np.array([0, h + gable + 0.05]), np.array([hw, h + 0.05]) + e * over]; q = p[1:] + p[:1]; P = [q[1], q[1] + n * 0.5, q[0] + n * 0.5, q[0]]; P = [(sg * u, v) for u, v in P]; slab(Ro, P[::-1] if sg > 0 else P, -hd - over, hd + over, 0.12); P = [p[0] - n * 0.12, p[1] - n * 0.12, p[1] + n * 0.62, p[0] + n * 0.62]; P = [(sg * u, v) for u, v in P]; slab(Tr, P if sg > 0 else P[::-1], -hd - over - 0.25, -hd - over + 0.1, 0.08)
        dw = w * door; dh = h * tall + dw * 0.25; A = arch(dw, dh); slab(Da, arch(dw * 0.99, dh * 0.99), -hd - 0.12, -hd + 0.1, 0.03); O = np.array(arch(dw + 0.9, dh + 0.45)); I = np.array(A); fr = lambda Q, yy: np.c_[Q[:, 0], np.full(len(Q), yy), Q[:, 1]]; Tr.grid([fr(I, -hd), fr(I, -hd - 0.4), fr(I * 1.02, -hd - 0.5), fr(O * 0.985, -hd - 0.5), fr(O, -hd - 0.4), fr(O, -hd)], (False, True))
        for g, q in zip((W, Ro, Tr, Da), ks): turnto(g, q, (x, y, z), face)
    house(-15, -36, -1.8, 9.0, 7.0, 5.4, 4.4, face=T / 4 - 0.35, door=0.46, over=0.8); house(13.5, -38, -1.8, 6.6, 5.5, 4.2, 3.6, face=T / 4 + 0.3, door=0.46, over=0.7)  # two of the pack live behind you
    X, Y = 0, 28; house(X, Y, -1.6, 13.5, 10, 7.0, 6.2, door=0.46, over=1.1, tall=0.55)
    for sg in (-1, 1): Tr.box((sg * 10.4, 26.5, -1.6), (5.4, 5.4, 0.7), 0, 0.15); W.box((sg * 10.4, 26.5, -1.0), (4.7, 4.7, 8.6), 0, 0.12); Tr.box((sg * 10.4, 26.5, 7.4), (6.0, 6.0, 0.8), 0, 0.15); house(sg * 10.4, 26.5, 8.1, 4.4, 4.2, 2.6, 2.6, door=0.42, over=0.6)
    B = Drawn(); q = Drawn(); q.lathe([(1.95, 0), (1.9, 0.3), (0.02, 0.34)], (0, 0, 0), 32); q.v = [(x, 22.95 - z, 9.0 + y) for x, y, z in q.v]; lay(G, q, red); q = Drawn(); a = np.linspace(0, T, 33)[:-1]; q.tube(np.stack([1.95 * np.cos(a), a * 0 + 22.72, 9.0 + 1.95 * np.sin(a)], -1).tolist() + [(1.95, 22.72, 9.0)], 0.2, 8); lay(G, q, brass); bone(B, (0, 22.5, 9.0), 1.9, 0.34); bone(B, (0, 28, 13.6), 3.2, 0.4, 0, T / 4); path = Drawn()
    for i, (x, y, r) in enumerate([(0.3, 18.6, 1.7), (-0.4, 21.4, 1.5), (3.2, 19.6, 0.95), (-3.4, 19.9, 1.05), (-17.8, -2.0, 1.3), (-20.8, -1.0, 1.4), (18.4, 1.6, 1.3), (21.6, 0.8, 1.5)]): path.blob((x, y, -1.62), (r * 1.15, r, 0.3), i, 0.1, 8, 1.2)
    for sg in (-1, 1):  # pennants on the towers
        Tr.tube([(sg * 10.4, 26.5, 13.2), (sg * 10.4, 26.5, 17.2)], 0.12, 7); q = Drawn(); u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(0, 1, 9))
        for o in (0, 0.05): Q = np.stack([sg * 10.4 + v * 3.4, 26.4 + o + 0.25 * np.sin(v * 5), 16.3 + u * 0.75 * (1 - v * 0.92) - 0.3 * v], -1); K = np.stack([u, v], -1); q.grid(Q if o else Q[:, ::-1], t=K if o else K[:, ::-1])
        lay(G, q, paint('pennant', lambda t: t.mix('#d8483c', '#fff0d4', t.v.ease(0.28, 0.32) * t.v.ease(0.50, 0.46)), 0.8), sharp=89, turn=False, move=dict(do='sway', amp=0.3))
    # A fence of broad white pickets all round, two small houses, hedges behind them.
    F = Drawn(); H = Drawn(); n = 74
    for i in range(n):
        a = (i + 0.5) * T / n; x, y = 31 * math.cos(a), 33 * math.sin(a)
        if y > 20 and abs(x) < 15 or y < -28 and (abs(x + 15) < 5.4 or abs(x - 13.5) < 4.4): continue
        q = len(F.v); h = 5.4 + 0.5 * math.sin(i * 1.7); w = 1.0; slab(F, [(-w, 0), (w, 0), (w, h - 0.9), (w * 0.5, h - 0.25), (0, h), (-w * 0.5, h - 0.25), (-w, h - 0.9)], -0.2, 0.2, 0.09); turnto(F, q, (x, y, -1.8), math.atan2(-y, -x))
    for z in (0.0, 2.0):
        for a0, a1 in ((T / 4 + 0.52, T * 1.25 - 0.52),): a = np.linspace(a0, a1, 60); F.tube(np.stack([31.6 * np.cos(a), 33.6 * np.sin(a), a * 0 + z], -1), 0.3, 6)
    for i in range(22):
        a = (i + 0.5) * T / 22; x, y = 37 * math.cos(a), 39 * math.sin(a); w = rnd.uniform(3.6, 5.0); H.blob((x, y, 1.2), (w, w, w * rnd.uniform(0.85, 1.15)), i, 0.13, 8, 1.5)
    # The old tree with its swing on the left, a young one on the right.
    bark = wood('bark', '#c08c68', '#94644c', '#5c3c40'); t_ = Drawn(); L = Drawn(); t_.tube([(-23.5, 11, -2.4), (-23.0, 11.2, 1.0), (-23.2, 11.4, 5), (-22.0, 11.6, 9), (-23.0, 12.4, 12.5)], [2.5, 1.65, 1.35, 1.2, 0.7], 14, smooth=4); t_.tube([(-22.6, 11.4, 7.6), (-20.5, 10.0, 9.2), (-17.6, 8.4, 9.8), (-14.8, 7.0, 9.9)], [0.9, 0.62, 0.45, 0.25], 10, smooth=4); [t_.tube([(-23.4, 11, -0.2), (-23.4 + 2.6 * math.cos(q), 11 + 2.6 * math.sin(q), -1.3), (-23.4 + 4.4 * math.cos(q + 0.2), 11 + 4.4 * math.sin(q + 0.2), -2.2)], [1.1, 0.7, 0.2], 8, smooth=3) for q in (0.3, 1.7, 3.2, 4.3, 5.4)]
    for i, (x, y, z, w) in enumerate([(-24.5, 13.0, 13.5, 5.2), (-19.2, 11.2, 12.0, 3.6), (-27.6, 9.6, 11.2, 3.7), (-22.6, 8.4, 11.2, 2.8), (-23, 17, 11.6, 3.8)]): L.blob((x, y, z), (w, w * 0.95, w * 0.68), i, 0.13, 12, 1.4)
    S = Drawn(); sx, sy, top = -17.4, 8.3, 9.6
    for o in (-1.0, 1.0): S.tube([(sx + o * 0.85, sy - o * 0.5, top), (sx + o * 0.85, sy - o * 0.5, 0.7)], 0.09, 6)
    lay(G, S, plain('rope', '#e8d8b0', 0, 0.9), move=dict(do='swing', at=[sx, sy, top], axis=[0.5, 0.86, 0], amp=0.12, speed=0.9)); S = Drawn(); S.box((sx, sy, 0.45), (2.7, 0.95, 0.26), -0.53, 0.08); lay(G, S, red, move=dict(do='swing', at=[sx, sy, top], axis=[0.5, 0.86, 0], amp=0.12, speed=0.9))
    t_.tube([(24.5, 12.5, -2), (24.2, 12.8, 3), (24.8, 13, 7)], [1.2, 0.8, 0.5], 10, smooth=3); [L.blob(p, (w, w, w * 0.75), i + 7, 0.13, 10, 1.4) for i, (p, w) in enumerate([((24.8, 13.2, 9.2), 4.2), ((21.8, 11.8, 7.4), 2.6), ((27.6, 12.4, 7.2), 2.8)])]
    t_.tube([(-1.0, -38, -2), (-1.4, -38, 4), (-0.6, -38, 8)], [1.7, 1.1, 0.7], 10, smooth=3); [L.blob(p, (w, w, w * 0.72), i + 11, 0.13, 10, 1.4) for i, (p, w) in enumerate([((-0.8, -38.4, 11.2), 5.4), ((-5.2, -37.2, 8.6), 3.4), ((3.8, -37.4, 9.0), 3.6)])]
    # What the pack plays with: balls, a bowl, a bone.
    stripes = lambda t: t.mix(t.mix('#d8483c', '#f05c48', (t.nz + 0.5).ease(0, 1)), '#fff4e0', ((t.nx * 0.55 + t.nz * 0.83).abs()).ease(0.30, 0.27)); G1 = Drawn(); ball(G1, (18.6, 7.4, 0.5), 2.3, 24); ball(G1, (-20.5, -14.5, -0.3), 1.7, 16); lay(G, G1, paint('ball', stripes, 0.4), sharp=89)
    G2 = Drawn(); ball(G2, (15.9, 10.6, -0.55), 1.2, 16); ball(G2, (-17.0, 3.2, -0.6), 1.2, 16); ball(G2, (20.6, -11.0, -0.4), 1.5, 16); lay(G, G2, paint('ball2', lambda t: t.mix(t.mix('#58a8dc', '#84ccf4', (t.nz + 0.5).ease(0, 1)), '#fff8e8', ((t.nx * 0.8 - t.ny * 0.6 + t.nz * 0.2).abs() - 0.42).abs().ease(0.09, 0.06)), 0.6), sharp=89)
    bw = Drawn(); bw.lathe([(3.1, 0), (3.2, 0.15), (2.75, 1.5), (2.6, 1.62), (2.42, 1.5), (2.3, 1.1), (0.02, 1.05)], (18.6, -5.6, -1.8), 36); lay(G, bw, paint('bowl', lambda t: t.mix(t.mix('#f4ead8', '#fffaf0', t.nz.ease(0, 1)), '#58a0d4', (t.z + 0.95).abs().ease(0.3, 0.27) * t.nz.ease(0.6, 0.4)), 0.35)); wt = Drawn(); wt.lathe([(2.38, 0), (0.02, 0.02)], (18.6, -5.6, -0.52), 32); lay(G, wt, paint('water', lambda t: t.mix('#6cc4e8', '#d4f2fc', t.noise(0.8).ease(0.5, 0.62)), 0.2))
    bone(B, (-18.8, -7.4, -1.3), 4.4, 0.62, 0.6); bone(B, (13.5, 17.4, -1.4), 3.0, 0.45, -0.5)
    # Bushes and tall flowers along the collar.
    U, fl, fy = Drawn(), Drawn(), Drawn()
    for i in range(17):
        a = i * T / 17 + 0.14; rr = rnd.uniform(18.0, 20.0)
        if abs(math.cos(a)) < 0.3: rr = 25 if math.sin(a) < 0 else rr
        if abs(math.cos(a)) < 0.42 and math.sin(a) > 0: continue
        x, y, _ = polar(rr, a); w = rnd.uniform(0.9, 1.5); U.blob((x, y, -1.5), (w, w, w * 0.85), i, 0.15, 8, 1.5); U.blob((x + w, y + 0.4, -1.6), (w * 0.7, w * 0.7, w * 0.6), i + 3, 0.15, 7, 1.5)
        for j in range(3):
            q = rnd.uniform(0, T); u, v = x + w * 0.62 * math.cos(q), y + w * 0.62 * math.sin(q); z = -1.5 + w * 0.72; g = fl if i % 2 else fy; g.lathe([(0.02, 0.1), (0.2, 0.13), (0.42, 0.05), (0.40, 0.0)][::-1], (u, v, z + 0.12), 15, lambda q_, h: 0.78 + 0.22 * np.cos(q_ * 5))
    lay(G, W, wall, sharp=50); lay(G, Ro, roof, sharp=50); lay(G, Tr, white, sharp=50); lay(G, F, white, sharp=50); lay(G, Da, dark); lay(G, B, paint('bone', lambda t: t.mix('#ecdcc0', '#fffaec', t.nz.ease(-0.4, 0.6)), 0.5), sharp=80); lay(G, path, paint('stones', lambda t: t.mix('#a89c90', '#d4c8b4', (t.nz + t.noise(0.8) - 0.5).ease(0, 1)), 0.9), sharp=80); lay(G, t_, bark, sharp=80); lay(G, b, brass, sharp=60)
    sway = dict(do='sway', amp=0.08); lay(G, L, leafy('leaf', '#c4e46c', '#74bc4c', '#2c7c54', 1.0), sharp=89, move=sway); lay(G, U, leafy('bush', '#b4dc64', '#68b04c', '#2c7450', 0.5), sharp=89, move=sway); lay(G, H, leafy('hedge', '#9cd068', '#58a454', '#2c7058', 1.4), sharp=89)
    lay(G, fl, plain('petal', '#ffffff', 0, 0.7), sharp=80, move=sway); lay(G, fy, plain('petal2', '#ffcc4c', 0, 0.7), sharp=80, move=sway)
    def grass(t):
        w = (t.y + (t.x * 0.09).sin() * 5) / 4.4; c = t.mix('#6cac44', '#8cc858', (w.fract() - 0.5).abs().ease(0.2, 0.3)); c = t.mix(c, '#58984c', t.noise(0.22).ease(0.5, 0.72) * 0.6); d, q = t.cells(0.9); return t.mix(c, '#fff8d8', d.ease(0.16, 0.10) * q.ease(0.72, 0.74))
    G.ground(paint('grass', grass, 0.95), lambda x, y, r, a: -1.85 + 0.35 * swell(x, y, 0.16), r0=12)
    G.info.update(fill=['#e4f0dc', '#7c8c50', 0.8], fog=['#c4e4d8', 60, 160], shadow=0.42, shade='#142018', specks=dict(n=70, color='#fff8dc', light=0.7, speed=0.15, size=0.08, sway=1.6))
