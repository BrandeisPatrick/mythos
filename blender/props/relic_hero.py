"""The relic of Never the Same Mask: a cloak that nobody wears, and over its collar one head with two faces, one for each side of the table. When the rule works
the head whirls round, opens like a shell, lets its light out and shuts again: the same cloak, somebody else.
    /opt/blender-venv/bin/python blender/props/relic_hero.py     -> assets/props/relic_hero.glb, relic_hero_sheet.webp"""
from kit_magician import *
from mathutils import Matrix, Vector
from decks.hero_armour import slate, outward, Sheet, emblem

m = prop('relic_hero', 6000)
MAG, MAG_D, HOT = '#e6207e', '#7c0c48', '#ff7ab8'
IV, GD = ('#a08f7c', '#efe4cf', '#fffaf0'), ('#7a5218', '#d2a244', '#ffe6a0')
ZC = .830
m.bone('head', (0, 0, ZC), (0, 0, ZC + .3), 'root')

def sstep_(x, a, b):
    k = np.clip((x - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)


# ---- the cloak: it stands by itself, broad in the shoulders, a high collar, open in front so that one sees that it is empty
m.bone('cloak', (0, 0, .02), (0, 0, .32), 'root')


def cloak(u, v):
    a = pi + u * (pi - np.interp(v, [0, .3, .45, 1], [.95, .62, .30, .34])); b = .5 - .5 * cos(a)                # b: 0 in front, 1 at the back
    r = np.interp(v, [0, .16, .30, .42, .56, 1], [.335, .25, .19, .33, .47, .66]); z = np.interp(v, [0, .30, .42, .56, 1], [0, 0, .385, .30, .012])
    z = np.where(v < .30, .40 + (.16 + .13 * b) * (1 - v / .30), np.interp(v, [.30, .42, .56, 1], [.40, .385, .30, .012]))
    k = sstep_(v, .50, 1.); r = r * (1 + .115 * k * np.cos(9 * a + .5)); sh = 1 + .30 * np.exp(-((v - .50) / .16) ** 2)
    return np.stack([sin(a) * r * sh * 1.05, -cos(a) * r * .92, z + .018 * k * np.cos(9 * a + .5)], -1)


def cloak_art(t):
    S = Sheet(t, g_); a = np.arctan2(t.wx, -t.wy); f = np.cos(9 * a + .5); k = sstep_(S.v, .48, .8); o = S.out
    t.paint(t.ramp(S.v, [(0, '#2c2942'), (.35, '#1f1d2e'), (1, '#100e18')])); t.light(.34, sstep_(f, .2, 1) * k, '#6a66a0'); t.shade(.5, sstep_(-f, .2, 1) * k, '#06050c'); t.light(.30, np.exp(-((S.v - .43) / .06) ** 2), '#7a76b4')
    x, z = t.wx / .15, (t.wz - .20) / .15 / .75                                                      # on his back the two half moons, small enough not to be a badge
    t.paint(MAG, o * (t.wy > 0) * t.soft(emblem('base', x, z) * .15))
    t.paint(t.ramp(S.v, [(0, HOT), (.30, '#ffd0e6'), (.5, HOT), (.75, MAG), (1, MAG_D)]), 1 - o); e = np.minimum((1 - np.abs(S.u)) * 2.8 * np.hypot(t.wx, t.wy), np.minimum(1 - S.v, S.v) * S.L); t.paint(MAG, t.soft(.030 - e))


g_ = slate(outward(cloak, (0, 1, 0)), 44, 14, .016, None, bevel=.02, sharp=180, mat='cloth'); m.add(g_.brush(cloak_art), 'cloak')

# ---- one head, two faces, a gap between them, and the light inside
SZ = .47
W = lambda v: np.interp(v, [0, .10, .34, .62, .85, 1], [.015, .13, .40, .52, .47, .20])
for i, (col, slant, smile) in enumerate(((IV, .80, 1.7), (GD, -.40, -1.5))):
    a = pi * i; n, x_ = A(sin(a), -cos(a), 0), A(cos(a), sin(a), 0); c = A(0, 0, ZC) + n * .045; k = A(0, 0, ZC - 1.0 * SZ) + n * .06; m.bone(f'face{i}', k, k + A(0, 0, .2), 'head')

    def fn(u, v, n=n, x_=x_, c=c):
        z = -1.02 + 1.75 * v + .16 * np.abs(u) ** 2 * (v > .8) * (v - .8) * 5; y = .42 * np.sqrt(np.maximum(1 - .80 * u * u, 0)) * (.35 + .65 * sin(pi * np.clip(v * .8 + .15, 0, 1))) + .10 * np.exp(-(u / .16) ** 2) * np.exp(-((v - .50) / .13) ** 2)
        return c + ((u * W(v))[..., None] * x_ + z[..., None] * A(0, 0, 1) + y[..., None] * n) * SZ
    g = slate(outward(fn, tuple(n)), 14, 15, .016, None, bevel=.05, sharp=60)

    def art(t, g=g, x_=x_, c=c, col=col, slant=slant, smile=smile):
        S = Sheet(t, g); q = np.stack([t.wx, t.wy, t.wz], 1) - c; x, z = q @ x_ / SZ, q[:, 2] / SZ; ax = np.abs(x); el = lambda k: np.sqrt(np.maximum(1 - ((ax - .25) / k) ** 2, 0))
        t.paint(t.ramp(z, [(-1, col[0]), (-.2, col[1]), (.5, col[2])])); t.shade(.35, sstep_(ax, .28, .5), '#2a1030')
        d = z - (.10 + slant * (ax - .24)); t.paint('#08040a', t.soft((.17 * el(.24) - np.abs(d)) * SZ)); t.paint('#ff3d98', t.soft((.105 * el(.18) - np.abs(d)) * SZ)); t.paint('#fff0f8', t.soft((.045 * el(.13) - np.abs(d)) * SZ))
        if smile: t.paint('#08040a', t.soft((.055 - np.abs(z + .50 - smile * ax * ax)) * SZ) * (ax < .27))
        t.paint(MAG, t.soft((.035 - ax) * SZ) * (z > .36)); t.paint(t.ramp(z, [(-1, MAG), (.7, '#ffd0e6')]), 1 - S.out)
    m.add(g.brush(art), f'face{i}')
g = lathe([(0, .43), (.05, .49), (.12, .63), (.165, .81), (.155, .96), (.08, 1.08), (0, 1.11)], 12, 1, 180).use('glow:#ffffff'); g.p0 = g.v.copy()


def light(t):                                                        # who is under the masks? someone made of light, with the same eyes
    t.paint(t.ramp(t.wz, [(.5, MAG), (.7, HOT), (.95, '#ffe2f0'), (1.15, '#ffffff')])); ax = np.abs(t.wx); d = t.wz - (.885 + .55 * (ax - .06)); t.paint('#8c0a50', t.soft(.030 * np.sqrt(np.maximum(1 - ((ax - .068) / .050) ** 2, 0)) - np.abs(d)))


m.add(g.brush(light), 'head')


# ---- clips
def euler(ax, deg):
    return tuple(math.degrees(k) for k in Matrix.Rotation(math.radians(deg), 3, Vector(ax)).to_euler())


def P_(face=0., spin=0., z=0., sc=1., hs=1., cl=(1, 1, 1), ct=0., bz=0.):
    """face: how far the two faces fall open; spin and height of the head; cl, ct: the cloak's breadth and turn."""
    P = {'root': dict(scale=(sc,) * 3, loc=(0, 0, bz)), 'cloak': dict(scale=cl, rot=(0, 0, ct)), 'head': dict(scale=(hs,) * 3, loc=(0, 0, z), rot=(0, 0, spin))}
    for i in range(2):
        P[f'face{i}'] = euler(A(cos(pi * i), sin(pi * i), 0), face)
    return P


m.stance({})
O_ = .02
m.move('rise', 18, {0: P_(0, -300, -1.3, 1, .8, (.35, .35, .2), -140), 5: P_(0, -260, -1.0, 1, .85, (.62, .62, 1.25), -70), 10: P_(0, -60, .10, 1, 1.04, (1.10, 1.10, .92), 8), 13: P_(16, -8, .03, 1, 1.03, (.97, .97, 1.03), 0), 18: P_()}, None, ())
L = 120
m.move('idle', L, {f: P_(2.5 - 2.5 * cos(4 * pi * f / L), 14 * sin(2 * pi * f / L), .024 * sin(2 * pi * f / L + 1), cl=(1 + .012 * sin(2 * pi * f / L), 1 + .012 * sin(2 * pi * f / L), 1 - .015 * sin(2 * pi * f / L)), ct=2.5 * sin(2 * pi * f / L - .8)) for f in range(0, L + 1, 6)}, None, (), loop=True)
m.move('work', 24, {0: P_(), 4: P_(0, -30, -.05, 1, .97, (.90, .90, 1.08), -14), 8: P_(0, 130, .02, 1, 1, (.94, .94, 1.05), 10), 12: P_(46, 340, .06, 1, 1.05, (1.14, 1.14, .90), 12), 15: P_(52, 361, .05, 1, 1.05, (1.10, 1.10, .93), 4), 20: P_(0, 361, 0, 1, 1, (.98, .98, 1.02), 0), 24: P_(spin=360)}, None, ())
if __name__ == '__main__':
    ship(m, 512, [('rise', 8), ('idle', 0), ('work', 8), ('work', 13)], 90, '0,0,.55', 1.7)
