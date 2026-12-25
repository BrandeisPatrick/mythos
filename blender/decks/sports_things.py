"""Sports, fourth round: sport as grand things and machines. No eyes, no limbs; each has one outline and one boast. Deep orange lacquer (the colour of the deck), ivory, gold, real leather, wood and steel,
one warm white light; navy only as a thin line.
Built on the workshop of clockwork.py (board, fresh, join, gears, light, moves); here are the colours and parts these things share.

    from sports_things import *
    c = Thing('slug', 'Name', H=2.5, ...)      # deck Sports, type Machine
"""
from clockwork import *

IV_LO, IV, IV_HI = '#8b7c80', '#d9ccb4', '#fbf3e0'
LQ_LO, LQ, LQ_HI = '#7c2a0b', '#c9561a', '#f59a50'                    # the colour of the deck: deep warm orange lacquer
LE_LO, LE, LE_HI = '#3c1712', '#7a3a20', '#b9683a'
PHI = (1 + 5 ** .5) / 2
ICO = np.array([unit(q) for a in (1, -1) for b in (PHI, -PHI) for q in ((0, a, b), (a, b, 0), (b, 0, a))])


class Thing(Clock):
    def __init__(s, slug, name, H, **info):
        info.setdefault('type', 'Machine')
        super().__init__(slug, name, H, **info)
        s.info['deck'] = 'Sports'

    def _weights(s, g):
        return g.w[1] if g.w and g.w[0] == 'map' else super()._weights(g)

    def bend(s, g, **w):
        """A part whose points follow several bones: bend(g, bone=weights, ...)."""
        g.w = ('map', w, 0)
        return s.add(g)

    def finish(s, card=None, **kw):
        if '--trial' in sys.argv and card:
            card = dict(card, size=300)
        super().finish(card=card, **kw)

    def comet(s, n='fx_comet', r=.42, L=3.0, cols=('#fff0c0', '#ffe6a8', '#ffb070')):
        """A ball of light that flies towards -y with its tail behind it. Modelled in the origin."""
        s.bone(n, (0, 0, 0), (0, 0, .4), 'root')
        s.add(ball(r, 20, 12).use('fx:' + cols[0]).paint('#fffbe8', .95), n)
        for q, l, al, col in ((r, L, .8, cols[1]), (r * 1.5, L * .7, .34, cols[2])):
            g = tube([(0, 0, 0), (0, l * .4, 0), (0, l, 0)], [q, q * .62, .02], 18, 4)
            g.col = np.ones((len(g.v), 4))
            s.add(g.use('fx:' + col).grad(col, col, 'y', 0, l, al, 0.), n)

    def beam(s, n, at, d, L, r0, r1, col='#ffe6a8', al=.5, parent='root', make=True):
        """A cone of light from `at` along d that fades out."""
        at, d = np.asarray(at, float), unit(d)
        if make:
            s.bone(n, at, at + d * .3, parent)
        g = unlid(lathe([(r0, 0), ((r0 + r1) / 2, L / 2), (r1, L)], 28, 1), 28)
        g.col = np.ones((len(g.v), 4))
        s.add(g.use('fx:' + col).grad(col, col, 'z', 0, L, al, 0.).aim(tuple(at), tuple(d), (0, 0, 1) if abs(d[2]) < .9 else (0, -1, 0)), n)


def unlid(g, n):
    """A turned ring without the lids that lathe puts on its two ends."""
    top = len(g.v) // n
    g.f = [f for f in g.f if len({int(i) // n for i in f}) > 1 and max(f) < top * n]
    return g


def firm(g, n=2):
    """More points on big flat faces: the card picture rounds every shape and would dent a large face beside a narrow bevel."""
    k = g.sharp
    g = g.subdiv(n, simple=True)
    g.sharp = k
    return g


def gold(t, m=1., raise_=.006):
    return t.paint(t.ramp(t.n[:, 2] * .7 - t.n[:, 1] * .2, [(-.9, BRASS_LO), (0, BRASS), (.9, BRASS_HI)]), m).raise_(raise_, m if np.ndim(m) else 0.)


def ivory(t, m=1.):
    return t.paint(t.ramp(t.n[:, 2] * .8, [(-1, IV_LO), (0, IV), (1, IV_HI)]), m)


def lacquer(t, m=1.):
    return t.paint(t.ramp(t.n[:, 2] * .85 - t.n[:, 1] * .25, [(-1, LQ_LO), (.05, LQ), (.75, '#e06a1c'), (1.1, LQ_HI)]), m)


def dark(t, m=1.):
    """Navy, only for a thin line or a small sign."""
    return t.paint(t.ramp(t.n[:, 2] * .85, [(-1, '#0b0e28'), (.05, '#1b2550'), (1.1, '#46609f')]), m)


def iron(t, m=1.):
    return t.paint(t.ramp(t.n[:, 2] * .8 - t.n[:, 1] * .3, [(-1, '#1d181b'), (0, '#4a4143'), (1, '#b8a89f')]), m)


def hide(t, cols=(LE_LO, LE, LE_HI), size=.022):
    """Grained leather."""
    t.paint(t.ramp(t.n[:, 2] * .8 + t.noise(.06, 3, 2) * .22, [(-1, cols[0]), (.05, cols[1]), (1, cols[2])]))
    p = t.cells(size, 5)[0]
    return t.raise_(.0035, 1 - p).shade(.18, smoothstep(p, .55, .95), cols[0])


def oak(t, along='z', seed=0):
    return walnut(t, along, .8, seed, None, '#4a1c14', '#8a4526', '#c47a42')


shine = lambda t, low=.72: light(t, low, '#5a1408', .7, .06)


def solid(fn, low=.74):
    """A painter from one of the materials above, lit."""
    def f(t):
        fn(t)
        light(t, low, '#2a1048', .65, .07)
    return f


def panels(t, seam_=.030):
    """The twelve panels of a ball, for a part that is a ball about the origin of its own coordinates. -> 0..1 to the middle of a panel, mask of the seams"""
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = np.sort(d @ ICO.T, 1)
    return q[:, -1], t.soft(seam_ - q[:, -1] + q[:, -2], .012)


def lightball(t):
    q, e = panels(t)
    t.paint(t.ramp(q, [(.80, '#ffb84a'), (.92, '#ffe39a'), (1, '#fffdf0')])).paint('#b8651c', e)


def put(c, g, paint, bone='body', mat='bone'):
    c.add(fresh(g).use(mat).surface('smooth').brush(paint), bone)


def along(k, bone, axis=2, sign_=1):
    """{frame: number} -> loc keys along one axis."""
    return {f: {bone: dict(loc=tuple(sign_ * v if i == axis else 0 for i in range(3)))} for f, v in k.items()}
