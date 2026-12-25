"""Trefyrn, the Trefoil: a dragon tied into the simplest knot. In the blow the whole body runs through its own knot, and the knot stays where it is."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('trefyrn', 'Trefyrn, Trefoil Wyrm', attribute='DARK', level=6, atk=2400, defense=1900, range='melee', reach=3.6,
         lore='Three lobes, three crossings, one dragon. Sailors, kings and blades have tried to undo it; all of them had to pull.')

K, A, r, LEAN = .86, .50, .235, 64
C = np.array((0, .28, 1.32))
E1, E2, E3 = np.array((1., 0, 0)), np.array((0, math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)))), np.array((0, -math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))))


def knot(t):
    """x = sin t + 2 sin 2t, y = cos t - 2 cos 2t, z = -sin 3t, laid on the leaning plane with one lobe up."""
    x, y, z = np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t), -np.sin(3 * t)
    return C + A * (np.multiply.outer(-x, E1) + np.multiply.outer(-y, E2) + np.multiply.outer(z * .85, E3))


cut0, cut1 = PI + .66, 3 * PI - .16
tan = lambda t: unit(knot(t + .01) - knot(t - .01))
H, HD = np.array((.26, -.62, 2.70)), unit((.10, 1, -.04))      # the neck joint, and the way from it into the neck
tip = np.array((-1.45, 1.55, 2.95))
neck = hermite(H, HD * 2.4, knot(cut0), tan(cut0) * 2.2)
tail = hermite(knot(cut1), tan(cut1) * 1.6, tip, unit((-.5, .3, .9)) * 1.2)
ahead = np.stack([H + (-HD) * q + np.array((0, 0, -.045)) * q * q for q in np.linspace(3.2, 0, 60)])
way = Way(ahead, np.vstack([neck, knot(np.linspace(cut0, cut1, 700))[1:], tail[1:]]), tip + np.multiply.outer(np.linspace(0, .5, 9), unit((-.5, .3, .9))), smooth=60, bends=[knot(cut0), knot(cut1)])
L = way.L
rad = lambda s: r * (.78 + .40 * np.exp(-((s - 1.5) / 1.1) ** 2) * smoothstep(s, .15, 1.1) + .08 * smoothstep(s, .1, 1)) * (1 - .22 * smoothstep(s, 2.5, 8.)) * (1 - .86 * smoothstep(s, L - 1.9, L) ** 1.1)

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 46, 0, L - .02)
g = sweep(way, rad, -.06, L, 320, 24, tail=.05)
m.along(g.brush(skin(rad, L, turns=3, phase=PI, half=1.5, every=0.32, around=6)))
P, F = way.at(0.)
m.put_head(P, F, 'body', K, pale=True, wears='three')
lames(m, way, rad, .16, 3, .36)
seam(m, way, rad, L, 3, PI, 1.5, 1.0)


def fins(at, ang, size, name, back=.55):
    """A pair of fins on the way at `at`."""
    p, f = way.at(at)
    b = m.near('s', at)
    for sx, e in ((1, '.L'), (-1, '.R')):
        o, u = -sx * f[:, 0], f[:, 2]
        o = o * (1 if (f[:, 0] @ E1) < 0 else 1)
        root = p + (o * .8 + u * .3) * rad(np.array([at]))[0]
        q = lambda a, c, h: root + size * (o * a + f[:, 1] * c + u * h)
        m.bone(name + e, root, q(.4, .1, .05), b)
        m.add(fin([q(0, 0, 0), q(.22, .05, .10), q(.46, .17, .17), q(.68, .36, .17), q(.80, .58, .08)], [.10 * size, .16 * size, .16 * size, .10 * size, 0], .024, up=u), name + e)


fins(.80, 0, 1.4, 'fin')
p1, f1 = way.at(L - .10)                                        # the tail ends in a blade
m.bone('blade', p1, p1 + f1[:, 1] * .3, m.near('s', L - .1))
m.add(fin([p1 + f1[:, 1] * q + f1[:, 2] * h for q, h in ((-.12, 0), (.10, .04), (.32, .07), (.56, .02), (.78, -.10))], [.03, .17, .19, .10, 0], .022, up=f1[:, 0]), 'blade')

m.stance({'jaw': (0, 0, 0)})
AT = m.spines['s'][1]
F0 = np.array(F)


def pose(glide=0., pulse=0., amp=.05, lift=None):
    """glide: metres the whole body has run forward along its knot."""
    sg = AT - glide + .05 * np.sin(TAU * (pulse - AT / 1.9))
    off = np.zeros((len(AT), 3))
    off[:, 2] = amp * np.sin(TAU * (pulse - AT / 2.6)) * smoothstep(AT, 0, .8)
    k = m.lay_spine('s', sg, off, scale=1 + .05 * np.sin(TAU * (pulse - AT / 1.6)))
    p, f = way.at(sg[0])
    k |= m.rigid_key('head', p + off[0], f, F0)
    return k


def add(k, bone, rot):
    a = dict(k.get(bone, {}))
    R0 = np.array(Euler([math.radians(q) for q in a.get('rot', (0, 0, 0))], 'XYZ').to_matrix())
    a['rot'] = tuple(math.degrees(q) for q in Matrix((R0 @ turn(*rot)).tolist()).to_euler('XYZ'))
    k[bone] = a
    return k


def idle(f, L=100):
    x = f / L
    k = pose(.16 * math.sin(TAU * x), x)
    k['body'] = dict(loc=(0, 0, .05 * math.sin(TAU * x - .8)))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    add(k, 'head', (-3 * math.sin(TAU * x), 0, 4 * math.sin(TAU * x)))
    return k | both('fin', 0, 10 * math.sin(TAU * x - .6), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 14 * math.sin(TAU * x - 1.5))}


def attack(f, L=68):
    x = f / L
    d = float(kf(f, (0, 0), (17, -.45), (28, 1.75), (36, 1.85), (64, 0)))
    k = pose(d, 2 * x, .05)
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (17, .35), (28, -1.0), (37, -1.0), (64, 0))), 0), rot=(float(kf(f, (0, 0), (17, -8), (28, 7), (38, 5), (64, 0))), 0, 0))
    k['jaw'] = (float(kf(f, (0, 0), (17, 6), (24, 30), (28, 26), (30, -5), (40, -5), (56, 0))), 0, 0)
    add(k, 'head', (float(kf(f, (0, 0), (17, -14), (28, 12), (38, 6), (60, 0))), 0, 0))
    return k | both('fin', 0, 0, float(kf(f, (0, 0), (17, -14), (28, 38), (40, 24), (62, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (20, 20), (36, 22), (60, 0))))


def defend(f, L=60):
    x, g_ = f / L, float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
    k = pose(-.62 * g_, x)                                      # the head draws back into the knot
    k['body'] = dict(rot=(-14 * g_, 0, 0), loc=(0, .25 * g_, .06 * g_))
    add(k, 'head', (14 * g_, 0, 0))
    return k | both('fin', 0, -20 * g_, -34 * g_) | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L=70):
    g_ = float(kf(f, (0, 1), (54, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(-1.6 * g_, 0)
    k['body'] = dict(rot=(0, 0, 420 * g_), loc=(0, 1.0 * g_, 1.6 * g_ * (1 - g_)), scale=1 - .9 * g_ ** 1.5)
    return k


for i in range(3):
    m.light(f'fx_ring{i}', hoop(.55, .030 - .006 * i) + veil(.55, .7), way.at(-1.75)[0] + (0, -1.5 - .3 * i, -.1))
q = np.linspace(0, TAU, 161)                                    # the knot itself, drawn in light, before the dragon
m.light('fx_guard', tube((knot(q) - C) * 1.18, .022, 5, 1, cap='none').paint(MINT, .85).use('fx:' + MINT), C + (0, -.95, .1))

m.bake('idle', idle, 100, 4, loop=True)
m.bake('attack', attack, 68, 2, hit=28, fx=[dict(bone=f'fx_ring{i}', start=26 + 2 * i, peak=33 + 3 * i, end=46 + 3 * i, hold=38 + 3 * i, scale=1.2 - .25 * i) for i in range(3)])
m.bake('defend', defend, 60, 3, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])
m.bake('summon', summon, 70, 2)

if '--check' in sys.argv:
    c = np.sum(way.N[1:] * way.N[:-1], 1)
    print('frame jump', c.min(), way.s[c.argmin()], L)
if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='attack', frame=22, yaw=30, pitch=4, zoom=1.45, fov=38))
