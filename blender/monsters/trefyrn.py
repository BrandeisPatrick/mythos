"""Trefyrn, the Trefoil: a dragon tied into the simplest knot, and the outside of every loop is a scythe. In the blow the knot turns sideways and rolls over the enemy like a saw."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('trefyrn', 'Trefyrn, Scythe Knot', attribute='DARK', level=6, atk=2400, defense=1900, range='melee', reach=3.6,
         lore='Everybody who tried to untie this knot pulled at a loop, and every loop is a scythe.')

K, A, r, LEAN = 1.06, .56, .165, 24
C = np.array((0, .28, 1.75))
E1, E2, E3 = np.array((1., 0, 0)), np.array((0, math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)))), np.array((0, -math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))))


def knot(t):
    """x = sin t + 2 sin 2t, y = cos t - 2 cos 2t, z = -sin 3t, laid on the leaning plane with one lobe up."""
    x, y, z = np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t), -np.sin(3 * t)
    return C + A * (np.multiply.outer(-x, E1) + np.multiply.outer(-y, E2) + np.multiply.outer(z * .85, E3))


cut0, cut1 = PI + .66, 3 * PI - .16
tan = lambda t: unit(knot(t + .01) - knot(t - .01))
H, HD = np.array((.32, -1.0, 3.08)), unit((.16, 1, -.05))      # the neck joint, and the way from it into the neck
tip = np.array((-1.55, .7, 3.55))
neck = hermite(H, HD * 2.4, knot(cut0), tan(cut0) * 2.2)
tail = hermite(knot(cut1), tan(cut1) * 1.6, tip, unit((-.5, .3, .9)) * 1.2)
ahead = np.stack([H - HD * q for q in np.linspace(3.2, 0, 60)])
way = Way(ahead, np.vstack([neck, knot(np.linspace(cut0, cut1, 700))[1:], tail[1:]]), tip + np.multiply.outer(np.linspace(0, .5, 9), unit((-.5, .3, .9))), smooth=60, bends=[knot(cut0), knot(cut1)])
L = way.L
rad = lambda s: r * (.95 + .30 * np.exp(-((s - 1.4) / 1.0) ** 2)) * (1 - .15 * smoothstep(s, 2.5, 8.)) * (1 - .86 * smoothstep(s, L - 1.9, L) ** 1.1)

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 46, 0, L - .02)
g = sweep(way, rad, -.06, L, 320, 24, tail=.05)
m.along(g.brush(skin(rad, L, turns=3, phase=PI, half=1.4, every=0.32, around=6)))
P, F = way.at(0.)
m.put_head(P, F, 'body', K, pale=True, wears='swept', keen=True)
lames(m, way, rad, .16, 3, .34)
seam(m, way, rad, L, 3, PI, 1.4, 1.0)


def scythe(s0, s1, wide=.50, hook=1.5):
    """A blade along the outside of a loop: it grows out of the back from s0 to s1 and ends in a free hook. The edge is lit."""
    u, v = np.linspace(0, 1, 56), np.linspace(0, 1, 9)
    grow = lambda q: wide * np.clip(q, 0, 1) ** 1.5

    def f(U, V):
        s = s0 + (s1 - s0) * U
        P, F = way.at(s.ravel())
        o = P - C
        o = unit(o - F[:, :, 1] * np.sum(o * F[:, :, 1], 1)[:, None])
        w, q = grow(U.ravel()), V.ravel()
        return (P + o * (rad(s.ravel()) * .72 * (w > .02) + w * q)[:, None] + F[:, :, 1] * (hook * w * q ** 1.6)[:, None]).reshape(*U.shape, 3)
    g = sheet(f, u, v, thick=lambda U, V: .060 * (1 - V) * np.sin(PI * U) ** .5 + .002, mat='metal')
    g.way_s = s0 + (s1 - s0) * np.tile(np.repeat(u, 9), 2)

    def paint(t):
        w = np.maximum(grow(t.x), .004)
        t.paint(t.ramp(t.y, [(0, NIGHT), (.14, VIOLET), (.32, LILAC), (.55, WHITE), (1, WHITE)]))
        t.shade(.35, t.soft(.007 - np.abs((1 - t.y) * w - .085), .003) * (t.y > .3), '#4b3a92').raise_(-.004, t.soft(.007 - np.abs((1 - t.y) * w - .085), .003))   # the ground edge
        t.shade(.10, t.noise(26., 3) if hasattr(t, 'noise') else 0 * w, '#6d5ac4')
        t.paint(MINT, t.soft(.030 - (1 - t.y) * w, .004))
    m.along(g.use('bone').brush(paint))


for t in (5 * PI / 3, 7 * PI / 3):                              # the two whole loops; the third is neck and tail
    s = float(way.s[np.argmin(np.linalg.norm(way.P - knot(t), axis=1))])
    scythe(s - 1.35, s + .75)
blade(m, way, L - .10, 1.5)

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
    k['jaw'] = (1.5 - 1.5 * math.cos(TAU * x), 0, 0)
    add(k, 'head', (-3 * math.sin(TAU * x), 0, 4 * math.sin(TAU * x)))
    return k | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 14 * math.sin(TAU * x - 1.5))}


def spin(yaw, roll, lean=0.):
    """The knot turned about the upright axis, then rolled forward about the enemy's left-right axis; degrees."""
    return tuple(math.degrees(q) for q in Matrix((turn(x=lean) @ turn(x=roll) @ turn(z=yaw)).tolist()).to_euler('XYZ'))


def attack(f, L=68):
    x = f / L
    side = float(kf(f, (0, 0), (15, 78), (44, 78), (62, 0)))    # edge on to the enemy: now the scythes stand like the teeth of a saw
    roll = float(kf(f, (0, 0), (15, -38), (30, 250), (46, 360), ease=lambda q: q * q * (3 - 2 * q)))
    k = pose(float(kf(f, (0, 0), (15, -.25), (28, .45), (46, 0))), x, .03)
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (15, .45), (28, -1.35), (38, -1.35), (62, 0))), float(kf(f, (0, 0), (15, .20), (22, .62), (28, .50), (40, .30), (62, 0)))), rot=spin(side, roll))
    k['jaw'] = (0, 0, 0)
    return k | both('ear', 0, 0, float(kf(f, (0, 0), (15, 22), (44, 22), (62, 0)))) | {'blade': (0, 0, float(kf(f, (0, 0), (15, -20), (30, 25), (62, 0))))}


def defend(f, L=60):
    x, g_ = f / L, float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
    k = pose(-.40 * g_, x)                                      # the head draws back into the knot, the scythes turn in front of it like a wheel
    turn_ = float(kf(f, (0, 0), (12, 40), (42, 80), (58, 0)))
    c = E3 * -1
    R = np.array(Matrix.Rotation(math.radians(turn_ * .45), 3, Vector(c.tolist())))
    k['body'] = dict(rot=tuple(math.degrees(q) for q in Matrix((turn(x=-10 * g_) @ R).tolist()).to_euler('XYZ')), loc=(0, .25 * g_, .10 * g_))
    add(k, 'head', (8 * g_, 0, 0))
    return k | both('ear', 0, 0, 20 * g_) | {'jaw': (0, 0, 0)}


def summon(f, L=70):
    g_ = float(kf(f, (0, 1), (54, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(-1.6 * g_, 0)
    k['body'] = dict(rot=(0, 0, 420 * g_), loc=(0, 1.0 * g_, 1.6 * g_ * (1 - g_)), scale=1 - .9 * g_ ** 1.5)
    return k


for i in range(3):
    m.light(f'fx_ring{i}', hoop(.55, .030 - .006 * i) + veil(.55, .7), C + (0, -3.0 - .25 * i, -.35))
q = np.linspace(0, TAU, 161)                                    # the knot itself, drawn in light, before the dragon
m.light('fx_guard', tube((knot(q) - C) * 1.18, .022, 5, 1, cap='none').paint(MINT, .85).use('fx:' + MINT), C + (0, -.95, .1))

m.bake('idle', idle, 100, 4, loop=True)
m.bake('attack', attack, 68, 1, hit=28, fx=[dict(bone=f'fx_ring{i}', start=26 + 2 * i, peak=33 + 3 * i, end=46 + 3 * i, hold=38 + 3 * i, scale=1.2 - .25 * i) for i in range(3)])
m.bake('defend', defend, 60, 3, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])
m.bake('summon', summon, 70, 2)

if '--check' in sys.argv:
    c = np.sum(way.N[1:] * way.N[:-1], 1)
    print('frame jump', c.min(), way.s[c.argmin()], L)
if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='idle', frame=0, yaw=22, pitch=6, zoom=1.42, fov=38, shift=(.115, -.02)))
