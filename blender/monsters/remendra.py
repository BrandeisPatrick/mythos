"""Remendra, Repair Ship of the Dawn Yard: a hull bent to a horseshoe. In its open dock hangs a lamp in a ring, at its bow two long arms with careful fingers.
In the attack the fingers meet and what usually welds becomes a lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('remendra', 'Remendra, Repair Ship of the Dawn Yard', centre=(0, .15, 1.25), level=5, atk=2000, defense=2400, attribute='EARTH',
         lore='It has put back together every ship of the fleet at least once, some of them better than before. It keeps one screw from each and will not say why.')

# the horseshoe: a straight hull, bent round the dock
RX, LEG = .80, 1.02
QU = np.pi * RX / 2
HL = QU + LEG
h = hull([(-HL, .22, 1.38, .15, .17), (-HL * .6, .31, 1.29, .19, .26), (0, .39, 1.18, .23, .33), (HL * .6, .31, 1.29, .19, .26), (HL, .22, 1.38, .15, .17)], nose=.07, tail=.07, n=3.2, m=1.5, N=84, K=26, B=12)


def bent(v):
    y, x = v[:, 1], v[:, 0]
    a = np.clip(y / RX, -np.pi / 2, np.pi / 2)
    leg = np.maximum(np.abs(y) - QU, 0)
    c = np.stack([np.sin(a) * RX, -np.cos(a) * RX + leg - .28, v[:, 2]], 1)
    out = np.stack([np.sin(a), -np.cos(a), 0 * a], 1)                      # away from the dock
    return c + out * x[:, None]


h.v = bent(h.v)
h.f = h.f if sum(np.dot(h.v[q[0]], np.cross(h.v[q[1]], h.v[q[2]])) for q in h.f) > 0 else [q[::-1] for q in h.f]


def shoe(t):
    up = (t.x > 0) * 1.
    inner = np.hypot(t.wx, np.minimum(t.wy + .28, 0)) - RX                # metres out from the middle line of the bent hull
    roof(t, t.soft(np.minimum(np.minimum(.13 - inner, inner + .235), 2.06 - np.abs(t.y))) * up)
    x, y, see = flat(t, 'top')
    a = np.abs(t.y)
    for q in (1.32,):
        vents(t, a - 1.22, t.x - .205, .08, 4, .046, up)
    coat(t, t.soft(.035 - np.abs(np.abs(a - .84) - .07)) * t.soft(np.minimum(.13 - inner, inner + .235)) * up)
    d = a - 2.42 + t.x * .8
    coat(t, np.maximum(t.soft(d), t.soft(.028 - np.abs(d + .09))) * up)
    for q in (1, -1):
        sign(t, x + q * .75, y + .22, .30, on=see * t.soft(.3 - np.abs(x + q * .80)) * (q > 0))
    number(t, x - .75, y + .22, .19, '04', PEARL_HI, on=see)


m.put(h, art=livery(win=(-1.90, 1.90, .130, .036, .078), frames=(-1.46, -.56, .56, 1.46), extra=shoe))
m.eye((0, -1.20, 1.22), .30, pitch=22, lid=13, low=17, mood=10, hood=.52)
for q in (1, -1):
    m.engine((q * RX, LEG - .10, 1.37), .185, .56)

# the lamp in the dock, held by a beam between the legs
m.bone('lamp', (0, .38, 1.34), (0, .38, 1.64), 'ship')
bar = wing([(-.60, .38, 1.30), (0, .38, 1.24), (.60, .38, 1.30)], [(.10, .10), (.13, .13), (.10, .10)], [.08, .07, .08], tip=0, N=24, K=10)
m.put(bar, art=lambda t: (pearl(t), coat(t, t.soft(.10 - np.abs(np.abs(t.wx) - .34))), seam(t, t.band(np.abs(t.wx), .24, .012) + t.band(np.abs(t.wx), .44, .012))))


def gimbal(t):
    pearl(t)
    k = t.x / .27
    coat(t, t.soft((.28 - np.abs((k / (np.pi / 2) + .5) % 1 - .5) * np.pi / 2) * .27))
    for q in np.arange(-4, 5) * np.pi / 4:
        seam(t, t.band(t.x, (q + .28) * .27, .012))


m.put(hoop(.27, .11, .05, (0, .38, 1.52), seg=44, K=8), 'lamp', art=gimbal)
m.add(ball(.125, 24, 14).move(0, .38, 1.52).use(GLOW).paint('#ffcf80'), 'lamp')

# two arms, each a shoulder, two smooth links, a hand of three fingers
S0, S1, S2, S3 = A(.86, -.66, 1.16), A(1.34, -.92, 1.34), A(1.06, -1.62, 1.22), A(.98, -1.80, 1.18)
m.bone('arm1.L', S0, S1, 'ship'); m.bone('arm2.L', S1, S2, 'arm1.L'); m.bone('hand.L', S2, S3, 'arm2.L')
m.mirror_bones()


def link(t):
    pearl(t)
    k = t.z / t.z.max()
    coat(t, t.soft((.13 - np.abs(k - .30)) * .5))
    coat(t, t.soft((.025 - np.abs(k - .50)) * .5))
    for q in (.14, .47, .53, .80):
        seam(t, t.band(k, q, .02))


def joint(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#5a6078'), (.2, '#9a9db0'), (1, '#c8cad4')]))
    seam(t, t.band(t.x, 0, .014))


for a, b, r, bn in ((S0, S1, .095, 'arm1.L'), (S1, S2, .085, 'arm2.L')):
    L = np.linalg.norm(b - a)
    g = lathe([(.0, .03), (r * .8, .035), (r, L * .3), (r * .86, L * .6), (r * .7, L * .95), (0, L)], 22, 5, 180)
    g.p0 = g.v.copy()
    m.put(g.use('bone').surface('smooth').paint(PEARL).aim(a, b - a, (0, 0, 1)), bn, True, link)
for p, r, bn in ((S0, .115, 'arm1.L'), (S1, .105, 'arm2.L'), (S2, .085, 'hand.L')):
    m.put(ball(r, 20, 12).use('metal').surface('smooth').paint(STEEL).move(*p), bn, True, joint)
f, sd = unit(S3 - S2), A(1, 0, 0)
for w in (90, 210, 330):
    o = np.cos(np.radians(w)) * sd + np.sin(np.radians(w)) * unit(np.cross(sd, f))
    g = tube([S2 + f * .04 + o * .05, S2 + f * .15 + o * .115, S2 + f * .27 + o * .085, S2 + f * .345 + o * .02], [.036, .034, .026, .008], 12, 5)
    m.put(g.use('bone').surface('smooth').paint(PEARL), 'hand.L', True, lambda t: (pearl(t), coat(t, t.soft(t.z - .20)), seam(t, t.band(t.z, .20, .012))))

for q in (1, -1):
    m.turret('gun.L' if q > 0 else 'gun.R', (q * .56, -.70, 1.42), .62)
M = (0, -2.10, 1.24)
m.beam('lance', M, (0, -6.7, 1.5), .16)
m.bone('fx_seed', M, A(*M) + A(0, -.3, 0), 'root')
for r, c, a in ((.24, '#ff8a2c', .28), (.17, '#ffb050', .6), (.10, '#fff0c8', .98)):
    m.add(ball(r, 20, 12).move(*M).use('fx').paint(c, alpha=a), 'fx_seed')
m.halo('ring', (0, -2.25, 1.25), .42, w=.09)
m.halo('hit', (0, -6.7, 1.5), .8, c='#ffcf90', disc=.35)
m.bubble((1.62, 1.95, 1.08), (0, -.20, 1.26))

m.stance({'ship': dict(rot=(-2, 0, 0), loc=(0, 0, -.28)), **both('arm1', 0, 0, 0), **both('hand', 0, 0, 0)})
pose = lambda a1, a2, hd: {**both('arm1', *a1), **both('arm2', *a2), **both('hand', *hd)}
m.idle(108, 4, .05, {0: {'lamp': (0, 0, 0)}, 27: {'lamp': (0, 0, 60), **pose((0, -6, 4), (6, 0, 6), (14, 0, 10))}, 54: {'lamp': (0, 0, 120), **pose((0, 4, -3), (-6, 0, -6), (-10, 0, -14))},
                     81: {'lamp': (0, 0, 180 - 60), **pose((0, -3, 3), (4, 0, 3), (6, 0, 8))}, 108: {'lamp': (0, 0, 0)}})
grip = pose((0, 4, -60), (0, 0, 42), (0, 0, 0))
m.fly('attack', 76, {
    12: {'ship': dict(rot=(-9, 38, -22), loc=(.14, .34, .14)), **pose((0, -16, 24), (0, 0, 22), (20, 0, 20)), 'lamp': (0, 0, 60)},
    26: {'ship': dict(rot=(4, -4, 3), loc=(0, .04, .04)), **grip, 'lamp': (0, 0, 180)},
    34: {'ship': dict(rot=(3, 0, 0), loc=(0, .02, .02)), **grip, 'lamp': (0, 0, 300)},
    39: {'ship': dict(rot=(-1, 0, 0), loc=(0, .18, .04)), **pose((0, 2, -53), (0, 0, 38), (0, 0, 2)), 'lamp': (0, 0, 380)},
    54: {'ship': dict(rot=(0, 2, 0), loc=(0, .14, .03)), **pose((0, 2, -53), (0, 0, 38), (0, 0, 2)), 'lamp': (0, 0, 500)},
    66: {'lamp': (0, 0, 620), **pose((0, -6, 6), (0, 0, 6), (6, 0, 6))},
    76: {'lamp': (0, 0, 720)},
}, jet={12: .5, 26: 1.3, 39: 1.3, 56: .9}, lid={12: 12, 28: 16, 38: -6, 56: 0}, look={12: (0, 12), 26: (-6, 0), 50: (-4, 0), 62: (0, 0)},
    fxk={'seed': {18: 0, 30: .9, 36: 1.25, 50: .9, 58: 0}, 'ring': {28: 0, 39: 1.1, 50: .8, 58: 0}, 'lance': {33: 0, 38: (.8, 1, .8), 44: (1, 1, 1), 50: (.85, 1, .85), 57: (.02, 1, .02), 58: 0},
         'hit': {36: 0, 43: 1, 52: 1.15, 61: 0}}, hit=38)
fold = pose((0, 6, -44), (0, 0, 0), (-20, 0, -20))
m.guard(62, extra={'mid': fold, 'full': fold})
m.arrive(60, extra={0: pose((0, 10, 50), (0, 0, 40), (0, 0, 0)), 30: pose((0, -14, 24), (0, 0, 20), (0, 0, 20)), 44: pose((0, 4, -6), (0, 0, -8), (0, 0, -6))})

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=9, yaw=30, pitch=26, zoom=1.1, shift=(-.01, -.14)))
