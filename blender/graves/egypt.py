"""Egypt: a shaft in a painted shrine, a golden mask on its rim. Whoever falls in sees two lapis leaves close, and the mask bows over them."""
from grave import *

SAND, PALE, LAPIS, DEEP, GOLD, TURQ, CLAY = '#c99a60', '#efd3a0', '#2d49c0', '#16205e', '#eaae34', '#35b3ae', '#c8582f'


def striped(rows, seg, at, cols):
    """A body from rings (half width, half depth, y, z), banded in turns: every band has edges of its own, so that they stay sharp."""
    a = np.linspace(0, T, seg, endpoint=False); q = spline(rows, 3); n = len(q); out = []
    for i, k in enumerate(np.array_split(np.arange(n - 1), len(cols))):
        P = q[k[0]:k[-1] + 2]; g = forge._stitch([np.stack([w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8, y + d * np.sin(a), a * 0 + z], 1) for w, d, y, z in P], False, 60); out.append(g.move(*at).paint(cols[i]))
    return out


def build():
    G = Grave('egypt', '#ffc24a'); G.lamp = 1.1
    G.add(slab([(0, 0), (0, .07), (.03, .11), (.12, .115), (.15, .36), (.10, .40), (.10, .47), (.15, .505)], hole=.66).grad('#a87a48', PALE, 'z', 0, .5), 'sand')
    G.add(slab([(.128, .150), (.112, .18), (.133, .21)], hole=0).paint(GOLD), 'metal'); G.add(slab([(.134, .215), (.122, .25), (.140, .28)], hole=0).paint(LAPIS), 'satin'); G.add(slab([(.141, .285), (.130, .31), (.147, .33)], hole=0).paint(TURQ), 'satin')
    # the mouth: a collar of gold, lapis and clay round the shaft
    for r0, r1, z, col, kind in ((.88, .80, .508, GOLD, 'metal'), (.80, .72, .522, LAPIS, 'satin'), (.72, .665, .534, CLAY, 'satin')): G.add(turned([(r0 + .006, .49), (r0 - .006, z + .016), (r1, z + .014)], 36).paint(col), kind)
    q = turned([(.68, .51), (.675, .565), (.645, .585), (.608, .55), (.60, .30)], 28).paint(GOLD); q.f = [f[::-1] for f in q.f]; G.add(q, 'metal'); G.pool(.40, .602)  # its inner wall fooled the stitching
    for i in range(12): t = 360 * i / 12 + 15; p = on(.76, t, .543); G.add(ball((.05, .028, .016), 6, 4).rot(z=t).move(*p).paint(TURQ if i % 2 else GOLD), 'satin' if i % 2 else 'metal')
    # two leaves hang in the shaft; they swing up under the collar and shut it
    a = np.linspace(-math.pi / 2, math.pi / 2, 13); o = [(.590 * math.cos(t), .590 * math.sin(t)) for t in a]
    for name, s in (('left', -1), ('right', 1)):  # drawn shut, then let down
        h = np.array((s * .60, C[1], .455)); G.node(name, tuple(h), turn=(0, 1, 0, s * 90), clear=True, late=0 if s < 0 else .2); parts = [(extrude([(x - .005, y) for x, y in o], .045, .010, 1).rot(x=-90), 'satin', LAPIS), (ball((.10, .10, .018), 10, 5).move(.02, 0, .028), 'metal', GOLD)]
        for q in (.24, .44): parts.append((tube([(q * math.cos(t), q * math.sin(t), .026) for t in np.linspace(-1.5, 1.5, 10)], [.017] * 10, 5, 1), 'metal' if q < .3 else 'satin', GOLD if q < .3 else TURQ))
        M = np.array(Matrix.Rotation(math.radians(-s * 90), 3, 'Y'))
        for g, k, c in parts:
            if s < 0: g.v[:, 0] *= -1; g.f = [f[::-1] for f in g.f]
            g.v[:] = (g.v + (0, 0, .455) + (0, C[1], 0) - h) @ M.T + h; G.add(g.paint(c), k, name)
    # the mask: a calm face of gold in a striped cloth, a sun on its brow
    P = (0, .86, .50); G.node('mask', P, turn=(1, 0, 0, 30), late=.45); parts = []
    cloth = [(.47, .13, .06, 0), (.50, .16, .06, .16), (.49, .18, .05, .34), (.43, .20, .04, .52), (.34, .21, .03, .68), (.21, .17, .03, .80), (.03, .04, .03, .85)]
    parts += [(g, 'satin' if i % 2 else 'metal') for i, g in enumerate(striped(cloth, 20, (0, 0, 0), [GOLD, LAPIS] * 6 + [GOLD]))]
    parts.append((ball((.05, .055, .03), 8, 4).move(0, .03, .855).paint(GOLD), 'metal'))
    face = fuse([ball((.225, .17, .255), 16, 12).move(0, -.12, .42), ball((.13, .12, .11), 14, 8).move(0, -.17, .25), ball((.05, .05, .05), 10, 6).move(0, -.292, .245)], .022, 3, 480); parts.append((face.grad('#c9821e', '#ffd46a', 'z', .16, .62), 'metal'))
    parts.append((tube([(0, -.27, .53), (0, -.300, .47), (0, -.335, .385), (0, -.30, .365)], [.022, .026, .036, .018], 7, 1).paint('#ffd46a'), 'metal')); parts.append((tube([(-.062, -.268, .295), (0, -.300, .300), (.062, -.268, .295)], [.008, .021, .008], 6, 2).paint('#b8691a'), 'metal'))
    for s in (-1, 1):
        parts.append((ball((.060, .020, .026), 10, 4).rot(z=s * 22).move(s * .098, -.262, .462).paint('#fff4da'), 'gloss')); parts.append((ball((.024, .014, .026), 8, 4).rot(z=s * 22).move(s * .094, -.278, .462).paint(DEEP), 'gloss'))
        parts.append((tube([(s * .030, -.283, .452), (s * .095, -.283, .494), (s * .165, -.236, .468), (s * .215, -.190, .462)], [.007, .012, .012, .008], 5, 1).paint(DEEP), 'satin')); parts.append((tube([(s * .035, -.284, .530), (s * .105, -.272, .556), (s * .195, -.200, .524)], [.010, .015, .008], 5, 1).paint(DEEP), 'satin'))
        parts.append((tube([(s * .27, -.10, .30), (s * .30, -.17, .16), (s * .29, -.20, .02), (s * .27, -.20, -.10)], [(.10, .055), (.115, .06), (.105, .055), (.085, .04)], 8, 2, up=(1, 0, 0)).paint(LAPIS), 'satin')); parts.append((tube([(s * .278, -.20, -.02), (s * .268, -.20, -.10), (s * .262, -.20, -.13)], [(.108, .06), (.095, .05), (.05, .03)], 8, 1, up=(1, 0, 0)).paint(GOLD), 'metal'))
    parts.append((ball((.075, .035, .075), 12, 5).move(0, -.195, .715).paint('#ffd98a'), 'glow:1.2')); parts.append((ring(.085, .016, 14, 5).rot(x=90).move(0, -.185, .715).paint(CLAY), 'satin'))
    for g, k in parts: G.add(g.scale(1.06).rot(x=-20).move(*P), k, 'mask')
    for s in (-1, 1):  # two small jars with lids keep watch at the front
        c = (s * .80, -.98); z = .50; G.add(turned([(.09, z), (.10, z + .02), (.15, z + .14), (.14, z + .23), (.10, z + .29), (.115, z + .31)], 12, at=c).grad('#b98a54', PALE, 'z', z, z + .3), 'marble'); G.add(turned([(.151, z + .10), (.160, z + .115), (.158, z + .16), (.149, z + .175)], 12, at=c).paint(LAPIS if s < 0 else CLAY), 'satin'); G.add(turned([(.122, z + .305), (.124, z + .33), (.09, z + .385), (.03, z + .42), (1e-6, z + .43)], 12, at=c).paint(GOLD), 'metal')
    G.sign('#2d3f9c', GOLD, '#ffe08a', kinds=('satin', 'metal', 'glow:1.5'), at=(0, -1.10, .64))
    return G
