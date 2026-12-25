"""Nodurath, the Great Knot: the figure-eight knot, four crossings, drawn with a body of twenty metres. When it strikes, all of it runs through itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('nodurath', 'Nodurath, the Great Knot', attribute='DARK', level=8, atk=3100, defense=2400, range='melee', reach=4.4,
         lore='Every rope in the world ends somewhere, so every knot can be undone. Nodurath ate the end.')

K, A, r, LEAN = 1.62, .84, .30, 80
C = np.array((.45, .55, 1.72))
c, s_ = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
E1, E2, E3 = np.array((1., 0, 0)), np.array((0, s_, c)), np.array((0, -c, s_))
TURN = 5 * PI / 4                                               # it opens at the one corner over which neither player looks at the heart


def knot(t):
    """x = (2 + cos 2t) cos 3t, y = (2 + cos 2t) sin 3t, z = sin 4t, run through backwards (this knot is its own mirror image)"""
    t = -np.asarray(t, float)
    q = 2 + np.cos(2 * t)
    x, y, z = q * np.cos(3 * t), q * np.sin(3 * t), np.sin(4 * t)
    x, y = x * math.cos(TURN) - y * math.sin(TURN), x * math.sin(TURN) + y * math.cos(TURN)
    return C + A * (np.multiply.outer(x, E1) + np.multiply.outer(y, E2) + np.multiply.outer(z * 1.0, E3))


cut0, cut1 = .20, TAU - .05                                     # the knot opens at its highest point, for neck and tail
tan = lambda t: unit(knot(t + .01) - knot(t - .01))
H, HD = knot(np.array(0.)) + np.array((.50, -.42, 1.42)), unit((-.02, 1, -.10))
tip = knot(TAU) + np.array((-1.05, 1.25, 1.25))
ahead = np.stack([H - HD * q + np.array((0, 0, -.055)) * q * q for q in np.linspace(3.8, 0, 60)])
neck = hermite(H, HD * 2.6, knot(cut0), tan(cut0) * 2.6)
tail = hermite(knot(cut1), tan(cut1) * 2.2, tip, unit((-.1, .45, .85)) * 1.4)
way = Way(ahead, np.vstack([neck, knot(np.linspace(cut0, cut1, 1100))[1:], tail[1:]]), tip + np.multiply.outer(np.linspace(0, .6, 9), unit((-.1, .45, .85))), smooth=60, bends=[knot(cut0), knot(cut1)], reach=.6)
L = way.L
rad = lambda s: r * (1.06 + .30 * (1 - smoothstep(s, .05, 1.3)) + .14 * np.exp(-((s - 1.6) / 1.2) ** 2)) * (1 - .16 * smoothstep(s, 3, 10.)) * (1 - .86 * smoothstep(s, L - 3.0, L) ** 1.1)

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 66, 0, L - .02)
g = sweep(way, rad, -.08, L, 440, 26, tail=.06)
base = skin(rad, L, turns=4, phase=PI, half=.85, every=0.42, around=6)


def hide(t):
    base(t)
    d = np.linalg.norm(t.w - C - E3 * .16, axis=1)                         # the loops are lit from the heart
    toward = np.clip(np.sum((C + E3 * .16 - t.w) * t.n, 1) / np.maximum(d, .1), 0, 1)
    t.light(.80, toward ** 1.2 * (1 - smoothstep(d, .6, 1.9)), '#2fd3b0')


m.along(g.brush(hide))
P, F = way.at(0.)
F0 = np.array(F)
m.put_head(P, F, 'body', K, pale=True, wears='crown')
lames(m, way, rad, .16, 3, .62, size=1.7)
seam(m, way, rad, L, 4, PI, .85, 1.5)
pair_fins(m, way, 1.00, 1.55, r, thick=.034)
blade(m, way, L - .12, 1.45)

# the point at rest: a ball of light in the heart of the knot, which every loop goes round
HEART, Rb = C + E3 * .16, .52
m.bone('heart', HEART, HEART + (0, 0, .3), 'body')


def ember(t):
    lon, lat = np.arctan2(t.y, t.x), np.arcsin(np.clip(t.z / Rb, -1, 1))
    lines, *_ = net(t, lon, lat, TAU / 8, PI / 4, .034, Rb * np.cos(lat), Rb)
    t.paint(t.ramp(t.z, [(-Rb, '#0fae86'), (0, MINT), (Rb, '#d2fff0')])).paint('#0b6f66', lines)


ball_ = ball(Rb, 28, 18).use('glow:' + MINT, 180).brush(ember)
ball_.p0 = ball_.v.copy()
m.add(ball_.move(*HEART), 'heart')

m.stance({'jaw': (0, 0, 0)})
AT = m.spines['s'][1]


def pose(glide=0., pulse=0., amp=.06):
    """glide: metres the whole body has run forward along its knot."""
    sg = AT - glide + .06 * np.sin(TAU * (pulse - AT / 2.6))
    off = np.zeros((len(AT), 3))
    off[:, 2] = amp * np.sin(TAU * (pulse - AT / 3.4)) * smoothstep(AT, 0, 1.2)
    k = m.lay_spine('s', sg, off, scale=1 + .05 * np.sin(TAU * (pulse - AT / 2.1)))
    p, f = way.at(sg[0])
    k['heart'] = dict(rot=(0, 0, 90 * pulse))                  # an eighth is the same as none, so every clip joins
    return k | m.rigid_key('head', p + off[0], f, F0)


def idle(f, L=120):
    x = f / L
    k = pose(.24 * math.sin(TAU * x), x)
    k['body'] = dict(loc=(0, 0, .07 * math.sin(TAU * x - .8)))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    twist(k, 'head', (-3 * math.sin(TAU * x), 0, 4 * math.sin(TAU * x)))
    return k | both('fin', 0, 9 * math.sin(TAU * x - .6), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 13 * math.sin(TAU * x - 1.5))}


def attack(f, L=78):
    x = f / L
    k = pose(float(kf(f, (0, 0), (20, -.22), (33, 2.35), (42, 2.45), (74, 0))), 2 * x, .06)
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (20, .40), (33, -.75), (43, -.75), (74, 0))), 0), rot=(float(kf(f, (0, 0), (20, -8), (33, 8), (44, 5), (74, 0))), 0, 0))
    k['jaw'] = (float(kf(f, (0, 0), (20, 8), (29, 34), (33, 28), (35, -6), (46, -6), (64, 0))), 0, 0)
    twist(k, 'head', (float(kf(f, (0, 0), (20, -10), (33, 12), (44, 6), (70, 0))), 0, 0))
    return k | both('fin', 0, 0, float(kf(f, (0, 0), (20, -14), (32, 38), (46, 22), (72, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (22, 20), (42, 20), (70, 0))))


def defend(f, L=64):
    x, g_ = f / L, float(kf(f, (0, 0), (13, 1), (46, 1), (62, 0)))
    k = pose(-.25 * g_, x)
    k['body'] = dict(rot=(-13 * g_, 0, 0), loc=(0, .3 * g_, .08 * g_))
    twist(k, 'head', (13 * g_, 0, 0))
    return k | both('fin', 0, -20 * g_, -34 * g_) | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L=80):
    g_ = float(kf(f, (0, 1), (62, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(-.3 * g_, 0)
    k['body'] = dict(rot=(0, 0, 420 * g_), loc=(0, 1.2 * g_, 1.8 * g_ * (1 - g_)), scale=1 - .92 * g_ ** 1.5)
    return k


for i in range(3):
    m.light(f'fx_ring{i}', hoop(.85, .040 - .008 * i) + veil(.85, .7), way.at(-2.4)[0] + (0, -2.1 - .4 * i, -.2))
q = np.linspace(0, TAU, 241)                                    # the knot itself, drawn in light, before the dragon
m.light('fx_guard', tube((knot(q) - C) * 1.10, .026, 6, 1, cap='none').paint(MINT, .85).use('fx:' + MINT), C + (0, -1.5, .1))

m.bake('idle', idle, 120, 5, loop=True)
m.bake('attack', attack, 78, 2, hit=34, fx=[dict(bone=f'fx_ring{i}', start=31 + 2 * i, peak=39 + 3 * i, end=54 + 3 * i, hold=45 + 3 * i, scale=1.25 - .25 * i) for i in range(3)])
m.bake('defend', defend, 64, 3, guard=(13, 46), fx=[dict(bone='fx_guard', start=7, peak=16, end=56, hold=44)])
m.bake('summon', summon, 80, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='attack', frame=26, yaw=30, pitch=20, zoom=1.28, fov=38))
