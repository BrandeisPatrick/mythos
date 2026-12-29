"""Norse: a ship frozen into the fjord. Its stem rears over a round hole in the ice; when something sinks in, a round shield falls over it."""
from grave import *

OAK, DARK, CARVED, IRON, ICE, DEEP, SNOW, BLUE, BONE, RUNE = '#8c6040', '#3c281e', '#d8ac74', '#6b7a88', '#86c3dc', '#22587c', '#eef6ff', '#4a7ca4', '#ece0c8', '#9cecff'


def build():
    G = Grave('norse', '#7fe4ff'); G.lamp = 1.1; rnd = np.random.RandomState(5)
    # the ice, thick and clear, broken in big steps at its rim
    w = lambda P, k: P + (P - C) * (k * (.5 + .5 * np.sin(np.arctan2(P[:, 1] - C[1], P[:, 0]) * 9 + 1)))[:, None]; rings = [np.c_[w(arch(k), j), np.full(len(arch(k)), z)] for k, z, j in ((.02, 0, 0), (.0, .10, -.015), (.05, .27, -.03), (.09, .33, -.03), (.20, .35, 0))]
    P = rings[-1]; a = np.arctan2(P[:, 1] - C[1], P[:, 0]); rings.append(np.c_[.62 * np.cos(a), C[1] + .62 * np.sin(a), P[:, 2] * 0 + .355]); g = forge._stitch(rings, False, 24); G.add(g.grad(DEEP, ICE, 'z', 0, .33), 'gloss')
    q = turned([(.70, .34), (.685, .40), (.64, .425), (.59, .415), (.565, .37), (.56, .15)], 28, wave=lambda t, z: 1 + .02 * np.sin(t * 7 + 1) + .015 * np.sin(t * 11)).grad(BLUE, SNOW, 'z', .2, .41); q.f = [f[::-1] for f in q.f]; G.add(q, 'soft'); G.pool(.26, .565)
    for x, y, r, h in ((-.80, -.90, .40, .15), (.80, -.98, .36, .12), (-.92, .52, .24, .13), (.98, .10, .20, .10), (-.02, -.60, .24, .05)):  # snow that has settled
        q = ball(1, 12, 6); q.v *= (1 + .10 * np.sin(q.v[:, :1] * 4 + x * 7) + .06 * np.sin(q.v[:, 1:2] * 6)); G.add(q.scale(r, r * .8, h).move(x, y, .34).grad('#bcd6ea', SNOW, 'z', .33, .46), 'soft')
    # the ship: her bow stands out of the ice behind the hole, planks and all
    d = np.array((math.cos(math.radians(58)), math.sin(math.radians(58)))); n = np.array((-d[1], d[0])); B = lambda f, s, z: (C[0] + d[0] * f + n[0] * s, C[1] + d[1] * f + n[1] * s, z)
    stem = [B(.98, 0, .20), B(1.03, 0, .52), B(.98, 0, .84), B(.84, 0, 1.08), B(.70, 0, 1.24)]; G.add(tube(stem, [(.10, .15), (.10, .15), (.09, .135), (.082, .115), (.09, .11)], 9, 3, up=(n[0], n[1], 0)).grad(DARK, OAK, 'z', .2, 1.0), 'wood')
    s_ = spline(stem, 5); t_ = np.gradient(s_, axis=0); t_ /= np.linalg.norm(t_, axis=1, keepdims=True); N3 = np.array((n[0], n[1], 0))
    for ph in (0, math.pi):  # one endless line, woven up the stem on the side of the hole
        k = np.linspace(2, len(s_) - 4, 30); at = np.stack([np.interp(k, np.arange(len(s_)), s_[:, i]) for i in range(3)], 1); tn = np.stack([np.interp(k, np.arange(len(s_)), t_[:, i]) for i in range(3)], 1); face = np.cross(tn, N3); face *= np.sign((face @ np.array((-d[0], -d[1], .3))))[:, None]; u = np.arange(30) * .55 + ph
        G.add(tube(at + N3 * (.056 * np.sin(u))[:, None] + face * (.128 + .012 * np.cos(u * 2 + ph))[:, None], [.021] * 30, 5, 1).paint(CARVED), 'satin')
    for s in (-1, 1):
        for i, z in enumerate((.34, .47, .60)):  # planks that run from the stem down into the ice
            L = [B(1.0, s * .05, z + .10), B(.88, s * .26, z + .05), B(.62, s * .52 + s * .02 * i, z - .02 - .02 * i), B(.30, s * .74 + s * .02 * i, .28 + .03 * i)]
            G.add(tube(L, [(.030, .075), (.032, .082), (.032, .080), (.022, .05)], 6, 2, up=(0, 0, 1)).grad(DARK, OAK if i % 2 else '#9c6e4a', 'z', .25, .75), 'wood')
    H = np.array(B(.62, 0, 1.27)); X, Y3, Z = np.array((-d[0], -d[1], -.12)), N3, np.array((0, 0, 1.0)); p = lambda x, y, z: H + (X * x + Y3 * y + Z * z)  # the carved head looks down into the hole
    G.add(tube([p(-.16, 0, -.10), p(-.03, 0, .0), p(.10, 0, .035), p(.26, 0, .02), p(.40, 0, .035), p(.445, 0, .085)], [(.10, .12), (.115, .125), (.10, .10), (.072, .062), (.058, .05), (.02, .02)], 10, 2, up=(n[0], n[1], 0)).grad('#6e4a30', '#b88654', 'z', 1.24, 1.44), 'wood'); G.add(tube([p(-.02, 0, -.10), p(.12, 0, -.09), p(.26, 0, -.10), p(.33, 0, -.075)], [(.07, .05), (.055, .035), (.04, .028), (.012, .012)], 10, 2, up=(n[0], n[1], 0)).paint('#7c5436'), 'wood')
    for s in (-1, 1): G.add(tube([p(-.03, s * .085, .07), p(-.16, s * .115, .11), p(-.27, s * .115, .04), p(-.24, s * .11, -.06), p(-.16, s * .11, -.04)], [.034, .036, .030, .024, .012], 6, 2).paint(CARVED), 'satin'); G.add(ball((.030, .018, .022), 8, 5).move(*p(.09, s * .096, .065)).paint(RUNE), 'glow:1.8'); [G.add(tube([p(x, s * .045, -.01), p(x + .01, s * .045, -.062)], [.014, .002], 6, 1).paint(BONE), 'bone') for x in (.20, .28, .355)]
    G.add(ring(.135, .022, 16, 5).rot(x=90).rot(z=math.degrees(math.atan2(n[1], n[0]))).move(*(np.array(B(1.02, 0, .60)))).scale(1).paint(IRON), 'dull')
    # the shield: leans open at the back, four fields, an iron boss, the same on both sides
    deg = 128; R = .57; hub = np.array(on(.60, deg, .43)); e = np.array(on(1, deg, 0)) - np.array((*C, 0)); parts = []; m = 48; an = np.linspace(0, T, m, endpoint=False); cols = [BLUE, BONE]
    for sg in (-1, 1):
        rr = (.17, .30, .42, .525)
        for q in range(8):  # curved fields that turn like a wheel
            rows = []
            for r in rr: b = np.linspace(q, q + 1, 7) * T / 8 + (r - .17) * 1.7; rows.append(np.stack([r * np.cos(b), r * np.sin(b), b * 0 + sg * (.045 - .05 * r * r)], 1))
            v = np.vstack(rows); f = [(i * 7 + j, i * 7 + j + 1, (i + 1) * 7 + j + 1, (i + 1) * 7 + j) for i in range(3) for j in range(6)]; parts.append((Geo(v, f if sg < 0 else [x[::-1] for x in f], sharp=40).paint(cols[q % 2]), 'satin'))
        parts.append((lathe([(1e-6, sg * .125), (.06, sg * .115), (.115, sg * .075), (.13, sg * .05), (.185, sg * .042), (.185, sg * .02)][::sg], 14).paint('#8494a2'), 'dull')); [parts.append((ball((.02, .02, .012), 6, 4).move(.157 * math.cos(t), .157 * math.sin(t), sg * .05).paint('#c4d2dc'), 'metal')) for t in np.arange(6) * T / 6]
    parts.append((ring(.535, .036, 24, 4).paint(IRON), 'dull')); G.node('shield', tuple(hub), turn=(-e[1], e[0], 0, -117), clear=True)
    c = np.array((*C, .43)); M = Matrix.Rotation(math.radians(117), 3, Vector((-e[1], e[0], 0)))
    for g, k in parts: g.move(*c); g.v[:] = (g.v - hub) @ np.array(M).T + hub; G.add(g, k, 'shield')
    for L in ([(-.62, -.42), (-.70, -.66), (-.52, -.80), (-.60, -1.12)], [(.60, -.36), (.80, -.52), (.72, -.74)], [(-.70, .42), (-.90, .56)]):  # cracks that run out from the hole
        G.add(tube([(x, y, .352) for x, y in L], [.020, .014, .010, .002][:len(L)], 4, 1).paint('#e6fbff'), 'soft')
    # shards of ice, and marks of light in them
    for x, y, h, r, tx, ty in ((-1.0, -.30, .40, .14, 8, -14), (-.86, -.08, .26, .10, -10, -16), (1.02, -.36, .30, .12, 10, 16)):
        G.add(lathe([(r, 0), (r * 1.05, h * .55), (r * .45, h * .92), (1e-6, h)], 6, sharp=20).rot(tx, ty).move(x, y, .27).grad(DEEP, '#d4f4ff', 'z', .27, .27 + h), 'gloss')
    G.sign('#4c6074', '#c4d4e0', '#a8f0ff', kinds=('slate', 'dull', 'glow:1.6'), at=(0, -1.12, .46))
    return G
