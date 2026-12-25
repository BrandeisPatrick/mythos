"""Fish: a giant clam on the reef, mother of pearl inside, with a whirl of water in it. It shuts on whatever sinks into it."""
from grave import *

N = 7  # ribs


def branch(p, d, r, n, rnd, out):
    """Coral: a thick stem that forks."""
    q = [np.array(p, float)]; d = np.array(d, float)
    for i in range(3): d = d + rnd.uniform(-.16, .16, 3) * (1, 1, .3) + (0, 0, .10); d /= np.linalg.norm(d); q.append(q[-1] + d * r * 2.3)
    out.append(tube(q, [r, r * .92, r * .86, r * .98], 7, 1))
    if n:
        for s in (-1, 1): e = d + np.array((s * .75, rnd.uniform(-.35, .35), 0)); branch(q[-1] - d * r * .3, e / np.linalg.norm(e), r * .78, n - 1, rnd, out)


def build():
    G = Grave('fish', '#4fd8ff'); blue, deep, pale = '#1f63c4', '#0c2c6c', '#6fb0ee'
    g = slab([(0, 0), (0, .07), (.03, .12), (.10, .15), (.32, .16)]); G.add(g.grad('#0c2547', '#2c5a86', 'z', 0, .16), 'stone')
    G.add(slab([(.05, .125), (.045, .155), (.065, .175), (.10, .175), (.115, .15)], hole=0).paint('#d8e6ee'), 'pearl')
    H, lift = np.array((0, .60)), .47; u = np.linspace(-1, 1, 57); ph = u * math.radians(152); rib = np.cos(u * math.pi * N)
    rim = np.stack([1.08 * np.sin(ph), -.02 - .64 * np.cos(ph)], -1) * (1 + .045 * rib)[:, None]
    def valve(sg, deep_, k=1.0, m=6):
        """One half of the shell, as it lies when shut. sg: -1 the lower one, 1 the upper one."""
        R = np.linspace(.02, 1, m) ** .85; rows, rr = [], []
        for thick, l in ((0, R), (.05, R[::-1])):
            for r in l:
                b = math.sin(math.pi * min(r ** .62, 1)) ** .8; p = H + (rim - H) * r * k; z = sg * (b * (deep_ - thick) + .035 * rib * r * (.4 + .6 * b) * (.45 if thick else 1)) + .035 * rib * (r > .97) - (sg * .012 if thick else 0); rows.append(np.c_[p, z + lift]); rr.append(r)
        n = len(u); f = [(p * n + j, p * n + j + 1, (p + 1) * n + j + 1, (p + 1) * n + j) for p in range(len(rows) - 1) for j in range(n - 1)]; g = Geo(np.vstack(rows), f if sg < 0 else [x[::-1] for x in f], sharp=75)
        r, inside, c = np.repeat(rr, n), np.repeat(np.arange(len(rows)) >= m, n), np.tile(.5 + .5 * rib, len(rows))
        o = mix(deep, blue, smoothstep(r, .05, .7)) * (.45 + .8 * c)[:, None]; band = (.55 * smoothstep(np.sin(r * 24), .3, .95))[:, None]; o = o * (1 - band) + rgb(pale) * band; o[r > .95] = rgb('#f1e4d2')
        i = mix('#f6d9e6', '#a9dcf2', smoothstep(r, .15, .8)); i = np.where((r > .86)[:, None], rgb('#fff4e6'), i) * (.60 + .40 * c)[:, None]; g.col[:, :3] = np.where(inside[:, None], i, o); return g
    G.add(valve(-1, .36), 'pearl'); G.node('lid', (0, .60, lift), turn=(1, 0, 0, 122), sway=(1, 0, 0, 2.0, 5.2)); up = valve(1, .30, .91)
    G.add(up.move(0, -.60, -lift).rot(x=-126).move(0, .60, lift + .03), 'pearl', 'lid')
    G.add(tube([(-.42, .66, lift), (0, .72, lift), (.42, .66, lift)], [.05, .105, .05], 10, 3).paint('#16407f'), 'satin')  # the hinge
    G.pool(lift - .075, outline=H + (rim / (1 + .045 * rib)[:, None] - H)[2:-2:2] * .885)
    for x, y, r in ((-.80, -.98, .155), (-.53, -1.10, .085)): G.add(ball(r, 18, 11).move(x, y, .16 + r * .9).paint('#fbf1f2'), 'pearl')
    rnd = np.random.RandomState(5); l = []; [branch((x, y, .13), d, r, 2, rnd, l) for x, y, d, r in ((.84, -.86, (.1, .0, 1), .062), (.62, -1.10, (-.1, -.2, 1), .046))]
    for q in l: G.add(q.grad('#c23a34', '#ff9a78', 'z', .15, .62), 'soft')
    for x, y, r in ((-1.0, .78, .17), (.98, .84, .20), (.72, 1.02, .13)): G.add(ball((r, r * .9, r * .62), 12, 7).move(x, y, .17).paint('#285483'), 'stone')
    G.sign('#123a70', '#dfe9f0', '#9ff0ff', kinds=('satin', 'pearl', 'glow:1.6'))
    return G
