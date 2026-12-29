"""Egypt: a shaft in a painted shrine, and round it a great scarab. Its wing cases stand open; when something falls in, they shut over it, and the mouth is the back of the beetle."""
from grave import *

SAND, PALE, LAPIS, DEEP, GOLD, TURQ, CLAY = '#c99a60', '#efd3a0', '#2d49c0', '#16205e', '#eaae34', '#35b3ae', '#c8582f'


def build():
    G = Grave('egypt', '#ffc24a'); G.lamp = 1.1
    G.add(slab([(0, 0), (0, .07), (.03, .11), (.12, .115), (.15, .36), (.10, .40), (.10, .47), (.15, .505)], hole=.66).grad('#a87a48', PALE, 'z', 0, .5), 'sand')
    G.add(slab([(.128, .150), (.112, .18), (.133, .21)], hole=0).paint(GOLD), 'metal'); G.add(slab([(.134, .215), (.122, .25), (.140, .28)], hole=0).paint(LAPIS), 'satin'); G.add(slab([(.141, .285), (.130, .31), (.147, .33)], hole=0).paint(TURQ), 'satin')
    # the mouth: a collar of gold, lapis and clay round the shaft
    for r0, r1, z, col, kind in ((.88, .80, .508, GOLD, 'metal'), (.80, .72, .522, LAPIS, 'satin'), (.72, .665, .534, CLAY, 'satin')): G.add(turned([(r0 + .006, .49), (r0 - .006, z + .016), (r1, z + .014)], 36).paint(col), kind)
    q = turned([(.68, .51), (.675, .565), (.645, .585), (.608, .55), (.60, .30)], 28).paint(GOLD); q.f = [f[::-1] for f in q.f]; G.add(q, 'metal'); G.pool(.40, .602)  # its inner wall fooled the stitching
    for i in range(12): t = 360 * i / 12 + 15; p = on(.76, t, .543); G.add(ball((.05, .028, .016), 6, 4).rot(z=t).move(*p).paint(TURQ if i % 2 else GOLD), 'satin' if i % 2 else 'metal')
    # the wing cases: half a dome each, open at the sides; shut they are the back of the beetle
    ph, R = np.linspace(-math.pi / 2, math.pi / 2, 13), np.array((1, .97, .86, .68, .42, .06)); W, L, H = .655, .70, .30
    for name, s in (('left', -1), ('right', 1)):  # drawn shut, then opened
        h = np.array((s * .665, C[1], .545)); G.node(name, tuple(h), turn=(0, 1, 0, -s * 112), clear=True, late=0 if s < 0 else .12); parts = []
        dome = lambda k, up: [np.stack([.012 + W * k * r * np.cos(ph), L * k * r * np.sin(ph), ph * 0 + up + H * k * math.sqrt(max(0, 1 - r * r))], 1) for r in R]
        g = forge._stitch(dome(1, 0), False, 60); parts.append((g.grad(DEEP, '#4468e0', 'z', 0, .30), 'satin')); q = forge._stitch(dome(.955, -.012)[::-1], False, 60); parts.append((q.paint(CLAY), 'satin'))
        for a in (-.95, -.32, .32, .95): parts.append((tube([(.012 + W * r * math.cos(a), L * r * math.sin(a), H * math.sqrt(max(0, 1 - r * r)) + .006) for r in (.99, .9, .7, .42, .2)], [.015, .018, .017, .014, .006], 5, 1).paint(GOLD), 'metal'))
        parts.append((tube([(.012 + W * math.cos(t), L * math.sin(t), .0) for t in np.linspace(-1.55, 1.55, 14)], [.026] * 14, 5, 1).paint(GOLD), 'metal')); parts.append((tube([(.022, L * u, H * math.sqrt(max(0, 1 - u * u))) for u in (-.98, -.8, -.4, 0, .4, .8, .98)], [.018] * 7, 5, 1).paint(GOLD), 'metal'))
        M = np.array(Matrix.Rotation(math.radians(s * 112), 3, 'Y'))
        for g, k in parts[:2]: g.f = [f for f in g.f if len(f) > 4 or not all(abs(g.v[v][0] - .012) < 1e-3 for v in f)]  # hollow, no wall along the seam
        for g, k in parts:
            up = sum(np.cross(g.v[f[1]] - g.v[f[0]], g.v[f[2]] - g.v[f[0]])[2] for f in g.f)
            if k == 'satin' and (up > 0) != (g is parts[0][0]): g.f = [f[::-1] for f in g.f]
            if s < 0: g.v[:, 0] *= -1; g.f = [f[::-1] for f in g.f]
            g.v[:] = (g.v + (0, C[1], .545) - h) @ M.T + h; G.add(g, k, name)
    # head and breast of the beetle behind the shaft; between its horns it carries the sun
    neck = fuse([ball((.47, .20, .22), 18, 10).move(0, .92, .62), ball((.30, .17, .17), 14, 8).move(0, 1.09, .64)], .03, 3, 460); G.add(neck.grad(DEEP, '#4468e0', 'z', .48, .84), 'satin')
    G.add(tube([(-.46, .86, .58), (-.30, .775, .70), (0, .735, .755), (.30, .775, .70), (.46, .86, .58)], [.014, .03, .034, .03, .014], 7, 3).paint(GOLD), 'metal')
    for s in (-1, 1): G.add(tube([(s * .16, 1.08, .74), (s * .33, 1.10, .92), (s * .33, 1.07, 1.14), (s * .20, 1.02, 1.32)], [.075, .06, .045, .008], 9, 3).paint(GOLD), 'metal'); G.add(ball((.055, .05, .055), 8, 5).move(s * .24, 1.17, .70).paint('#ffe2a0'), 'gloss')
    G.node('sun', (0, 1.06, 1.06), bob=(.018, 5.0)); G.add(ball((.215, .06, .215), 16, 6).rot(x=-24).move(0, 1.06, 1.06).paint('#ffcf72'), 'glow:1.1', 'sun'); G.add(ring(.222, .026, 22, 6).rot(x=90 - 24).move(0, 1.06, 1.06).paint(CLAY), 'satin', 'sun')
    for s in (-1, 1):  # its legs lie on the stone
        for P in ([(.66, -.18), (.92, -.42), (.90, -.72), (.98, -.90)], [(.74, .22), (1.0, .10), (1.04, -.16)], [(.50, .84), (.80, .92), (.90, .66)]): G.add(tube([(s * x, y, .54 - .012 * i) for i, (x, y) in enumerate(P)], [.055, .06, .045, .018][:len(P)] if len(P) == 4 else [.055, .055, .016], 6, 2).paint(GOLD), 'metal')
    G.sign('#2d3f9c', GOLD, '#ffe08a', kinds=('satin', 'metal', 'glow:1.5'), at=(0, -1.10, .64))
    return G
