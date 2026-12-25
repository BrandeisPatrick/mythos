"""Puppy: a hole dug into the lawn, with its heap of earth, a bone and a small red shovel; two sods fall shut over what was buried."""
from grave import *


def tuft(G, x, y, z, k, n=5, col=('#4c8c34', '#b4e060')):
    for i in range(n): G.add(leaf(k * (1 - .1 * (i % 3)), k * .30, .010, .006, .4, -.35, 4).rot(x=62).rot(z=i * 360 / n + 20).move(x, y, z).grad(*col, 'z', z, z + k * .8), 'soft')


def bone(L, r):
    """Lies along x."""
    b = [tube([(-L / 2, 0, 0), (-L * .3, 0, 0), (L * .3, 0, 0), (L / 2, 0, 0)], [r * 1.1, r * .8, r * .8, r * 1.1], 10, 2)]
    return b + [ball(r * 1.3, 12, 8).move(sx * L * .53, sy * r * 1.0, 0) for sx in (-1, 1) for sy in (-1, 1)]


def build():
    G = Grave('puppy', '#ffc870'); G.lamp = .8
    g = slab([(0, 0), (0, .05), (.015, .09), (.05, .115), (.12, .125)]); G.add(g.grad('#5c3a26', '#a87048', 'z', 0, .1), 'soft')
    A = lambda k, z: np.c_[arch(k), np.full(len(arch(k)), z)]; g = forge._stitch([A(-.01, .10), A(-.03, .13), A(-.015, .165), A(.05, .19), A(.30, .20)], True, 60); a = np.arange(len(g.v)); g.v[:, 2] -= (g.v[:, 2] < .12) * .035 * (np.sin(a * 1.7) > 0); G.add(g.grad('#3c7c34', '#74b04c', 'z', .08, .2), 'moss')
    # the hole and the earth thrown up round it, highest at the back
    w = lambda a, z: 1 + .035 * np.sin(a * 3 + 1) + .03 * np.sin(a * 7 + 2) + .015 * np.sin(a * 12)
    g = turned([(1.0, .185), (.95, .24), (.87, .32), (.77, .365), (.68, .355), (.62, .30), (.585, .20)], 52, wave=w); a = np.arctan2(g.v[:, 1] - C[1], g.v[:, 0] - C[0]); g.v[:, 2] += np.clip((g.v[:, 2] - .2) / .16, 0, 1) * (.10 * np.sin(a) + .02 * np.sin(a * 5)); G.add(g.grad('#6a4028', '#c48c5c', 'z', .18, .44), 'soft'); G.pool(.285, .655)
    rnd = np.random.RandomState(2)
    for d, r, k in ((62, .98, .10), (80, 1.0, .07), (128, .97, .12), (150, 1.0, .075), (196, .98, .085), (-8, 1.0, .09), (22, .98, .065)): x, y, z = on(r, d, .20 + k * .4); G.add(ball((k, k * .85, k * .7), 9, 6).rot(z=d).move(x, y, z).paint('#94603c' if k > .08 else '#b47c50'), 'soft')
    # two sods are its lid, hinged on both sides
    half = lambda g: (g.v.__setitem__((slice(None), 0), np.maximum(g.v[:, 0], .008)), g)[1]; h = (C[0] + .70, C[1], .40)
    top = half(turned([(1e-6, .465), (.40, .46), (.58, .435), (.655, .39), (.665, .355), (.62, .335)], 28, wave=lambda a, z: 1 + .018 * np.sin(a * 9 + 1))); low = half(turned([(.645, .35), (.62, .28), (.52, .245), (1e-6, .235)], 28, wave=lambda a, z: 1 + .02 * np.sin(a * 7)))
    low.f = [f[::-1] for f in low.f]
    parts = [(top.grad('#4c8c3c', '#8ccc54', 'z', .34, .45), 'moss'), (low.grad('#6a4028', '#a87048', 'z', .23, .35), 'soft')] + [(leaf(.12, .09, .012, .008, .6, .25, 4).rot(x=58).rot(z=i * 72).move(.34, C[1] - .12, .455).paint('#ffffff'), 'soft') for i in range(5)] + [(ball(.028, 8, 5).move(.34, C[1] - .12, .475).paint('#ffc83c'), 'soft')]
    G.node('sod', h, ring=2, clear=True, turn=(0, 1, 0, -112), sway=(0, 1, 0, 1.5, 4.2), hop=(.03, 2))
    for q, kind in parts: G.add(q.move(-h[0], -h[1], -h[2]).rot(y=112).move(*h), kind, 'sod')
    # the bone, laid down before the hole, and the shovel stuck into the heap
    G.node('bone', (-.80, -.74, .28), hop=(.10, 2), turn=(0, 0, 1, 24), late=.3)
    for q in bone(.62, .085): G.add(q.rot(y=-6).rot(z=24).move(-.74, -.78, .30).grad('#ccb48c', '#f0e6d0', 'z', .2, .36), 'satin', 'bone')
    G.node('shovel', (.84, -.86, .18), sway=(0, 1, 0, 1.2, 3.6), turn=(1, .3, 0, 14), hop=(.06, 2))
    pr = [(-.13, 0), (-.125, .22), (-.07, .27), (0, .28), (.07, .27), (.125, .22), (.13, 0), (.09, -.13), (0, -.20), (-.09, -.13)]
    S = [(plate(pr[::-1], .035, .05, 3), '#d8e0e8', 'metal'), (tube([(0, 0, .24), (0, 0, .42)], [.045, .04], 10, 1), '#d8e0e8', 'metal'), (tube([(0, 0, .40), (0, 0, .86)], [.036, .034], 10, 1), '#f0c884', 'satin'), (tube([(0, 0, .84), (-.09, 0, .93), (-.10, 0, 1.02), (0, 0, 1.06), (.10, 0, 1.02), (.09, 0, .93), (0, 0, .84)], .034, 8, 3), '#d04038', 'satin')]
    for q, c, kind in S: G.add(q.scale(.86).rot(x=12, y=-10).rot(z=-24).move(.84, -.86, .27).paint(c), kind, 'shovel')
    tuft(G, .98, -1.12, .19, .17); tuft(G, -1.04, .06, .18, .20); tuft(G, .52, -1.18, .19, .15, 4); tuft(G, 1.03, .34, .18, .18, 4)
    G.sign('#c23a34', '#f4d088', '#fff4d8', kinds=('satin', 'metal', 'glow:1.3'))
    return G
