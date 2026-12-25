"""Bird: a nest on a rock, its hollow between three speckled eggs; five feathers fold over what has come home."""
from grave import *


def build():
    G = Grave('bird', '#8ad8ff'); rnd = np.random.RandomState(4)
    g = slab([(0, 0), (.005, .05), (.03, .09), (.05, .13), (.16, .16), (.36, .17)]); r = np.hypot(g.v[:, 0], g.v[:, 1] - C[1]); g.v[:, 2] += (r > .9) * (g.v[:, 2] > .08) * .02 * np.sin(np.arctan2(g.v[:, 1], g.v[:, 0]) * 9); G.add(g.grad('#84648c', '#e4c094', 'z', 0, .15), 'sand')
    g = turned([(1.0, .15), (.97, .20), (.84, .225), (.6, .23)], 40, wave=lambda a, z: 1 + .035 * np.sin(a * 5 + 1) + .025 * np.sin(a * 11)); G.add(g.grad('#5c9440', '#a4d068', 'z', .15, .22), 'moss')
    # the wall of the nest: thick boughs that dive over and under each other
    g = turned([(.80, .17), (.88, .30), (.87, .44), (.77, .52), (.67, .50), (.61, .40), (.57, .30)], 40, wave=lambda a, z: 1 + .02 * np.sin(a * 13 + z * 30)); G.add(g.grad('#6e4630', '#b4844c', 'z', .17, .5), 'wood')
    for i in range(16):
        a0, w, lev, sg = i * 2.4 + rnd.uniform(-.1, .1), rnd.uniform(1.1, 1.8), (i * .618) % 1, (-1) ** i; ph = rnd.uniform(0, T); P, R = [], []
        for u in np.linspace(0, 1, 7):
            e = abs(2 * u - 1) ** 4; a = a0 + sg * (u - .5) * w; q = .83 + .075 * math.sin(ph + u * 6) - .07 * lev + e * rnd.uniform(.02, .16); P.append((C[0] + q * math.cos(a), C[1] + q * math.sin(a), .24 + .33 * lev + .035 * math.sin(ph * 2 + u * 8) + e * .05)); R.append(rnd.uniform(.055, .07) * (1 - .55 * e))
        k = i % 4; g = tube(P, R, 6, 2); G.add(g.paint(('#c88848', '#f0cc88', '#9c6038', '#dca860')[k]), 'wood')
    G.pool(.36, .60)
    # three eggs on the rim
    for n, (d, s, t) in enumerate(((93, 1.0, 8), (208, .92, -16), (-24, .88, 14))):
        e = ball(.215 * s, 16, 11); z = e.v[:, 2] / (.205 * s); e.v[:, :2] *= (1 - .13 * z)[:, None]; e.v[:, 2] *= 1.3; e.grad('#bca888', '#ece0cc', 'z', -.22, .12); f = np.arange(len(e.v)); spot = (rnd.rand(len(f)) < .20) * rnd.uniform(.5, 1, len(f)); e.tint('#3c6494', spot); x, y, z = on(.80, d, .66 if n == 0 else .62); e.rot(y=t, x=-6).move(x, y, z)
        G.node(f'egg{n}', (x, y, z - .2), hop=(.07, 2), late=.2 * n); G.add(e, 'satin', f'egg{n}')
    # feathers that stand round the hollow and lay themselves over it
    lf = []
    for u in np.linspace(-1, 1, 5): lf.append([(u * .25 * (math.sin(math.pi * min(1, t ** .8 * .96 + .04)) ** .7 + .06) , t * .80, .05 * (1 - abs(u)) * math.sin(math.pi * t) + .10 * t * t) for t in np.linspace(0, 1, 8)])
    q = loft(lf, 1, 1, .016); y = q.v[:, 1].copy(); u = np.abs(q.v[:, 0]); q.grad('#d8e6f0', '#6cb8ea', 'y', .15, .5); q.tint('#2c84cc', smoothstep(y + u * .3, .56, .60)); q.tint('#e4eef6', smoothstep(y + u * .3, .70, .74)); q.tint('#fff0d0', np.exp(-(u / .014) ** 2) * (y < .7)); q.v[:, 1] *= -1; q.f = [f[::-1] for f in q.f]
    q.scale(.80, .80, .80).rot(x=-118).move(C[0], C[1] - .66, .50); G.node('feather', on(.66, -90, .50), ring=5, clear=True, turn=(1, 0, 0, -56), sway=(1, 0, 0, 3, 4.6), wave=.012); G.nodes['feather']['at'] = on(.66, -54, .50); ax = math.radians(36); G.nodes['feather']['how']['turn'] = Y([math.cos(ax), math.sin(ax), 0, -56]); G.nodes['feather']['how']['sway'] = Y([math.cos(ax), math.sin(ax), 0, 3, 4.6]); G.add(around(q, 36), 'soft', 'feather')
    # grass, small flowers and a loose down feather
    for x, y, r in ((.84, -.98, .12), (1.0, -.76, .085), (-.95, -.84, .1)):
        for i in range(5): G.add(leaf(r, r * .72, .012, .008, .6, .25, 4).rot(x=58).rot(z=i * 72).move(x, y, .19).paint('#ffffff'), 'soft')
        G.add(ball(r * .26, 8, 5).move(x, y, .215).paint('#ff9c50'), 'soft')
    G.sign('#3c94d0', '#fff6e2', '#e8fbff', kinds=('satin', 'satin', 'glow:1.4'))
    return G
