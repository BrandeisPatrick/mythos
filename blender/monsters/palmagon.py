"""Palmagon, the Open Hand: a single hand as tall as a man, standing on its wrist. A white back, a black palm with the core in the middle, five fingers of three links each.
In the attack the fingers fly off, close round the target as a cage, and return."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('palmagon', 'Palmagon, the Open Hand', centre=(0, .05, .95), level=4, atk=1900, defense=1000, attribute='EARTH', range='ranged',
           lore='It waves the ships in and waves them out again. Pilots wave back, and only later wonder which of the two had been the order.')

# the foot: a white cuff on the floor, a black wrist above it
m.part('cuff', (0, .10, .22), (0, .10, .10), 'rig', .6)
g = lathe([(0, 0), (.27, .0), (.305, .03), (.295, .10), (.235, .185), (.13, .205), (0, .20)], 36, 4, 180); g.p0 = g.v.copy()
m.put(g.use('bone').surface('smooth').move(0, .10, 0), 'cuff', art=ceramic(extra=lambda t: (
    t.paint(INK, t.soft(.045 - t.wz)), t.paint(CYAN, t.soft(.009 - np.abs(t.wz - .056))), t.paint(INK, t.soft(t.wz - .165)), t.paint(CYAN, t.soft(.009 - np.abs(np.hypot(t.x, t.y) - .115)) * t.soft(t.wz - .18)),
    warn(t, np.arctan2(t.x, -t.y) * .28, t.wz - .11, .085))))
m.part('wrist', (0, .10, .275), (0, .08, .42), 'rig', .7)
g = pebble([(0, .10, .37), (0, .08, .47)], [(.155, .125), (.185, .135)], 2.4, 28, 5, up=(0, -1, 0))
m.put(g, 'wrist', art=glass(g.L, (0, 1), .13))
m.link('wrist', (0, .10, .262), (0, 0, 1), .20, 'rig', 'wrist', gap=.045)

# the palm: a cushion, black in front, the white back of the hand as its own shell behind; the core sits in a round window
m.part('palm', (0, .06, .66), (0, .03, .96), 'rig', .5)
g = egg((.40, .135, .33), (0, .02, .965), 40, 22, 2.7)


def palm(t):
    f = smoothstep(-t.n[:, 1], .2, .5)
    r = np.hypot(t.x, t.z)
    for R, w in ((.235, .011), (.29, .006)):
        t.paint(CYAN, t.soft(w - np.abs(r - R)) * f)
    t.paint('#05060a', t.soft(.225 - r) * f)
    for a in (-52, 0, 52):                                                  # three inlaid lines run out of the window towards the fingers
        c, s = np.cos(np.radians(a + 90)), np.sin(np.radians(a + 90))
        trace(t, t.x * s - t.z * c, t.x * c + t.z * s, [(0, .29), (0, .345)], .015, f)


m.put(g, 'palm', art=glass(extra=palm))
m.part('back', (0, .20, .96), (0, .26, .98), 'palm', 1.2)
g = egg((.36, .085, .30), (0, .285, .98), 36, 18, 2.7)
m.put(g, 'back', art=ceramic(crackle=lambda t: smoothstep(-t.z, .02, .22), extra=lambda t: (
    t.paint(t.ramp(t.n[:, 1], BLACK), t.soft(.175 - np.hypot(t.x, t.z - .06)) * t.soft(t.n[:, 1])), t.paint(CYAN, t.soft(.009 - np.abs(np.hypot(t.x, t.z - .06) - .175)) * t.soft(t.n[:, 1])),
    mark(t, -t.x, t.z - .06, .27, t.soft(t.n[:, 1])))))
m.bone('fx_core', (0, -.14, .965), (0, -.3, .965), 'palm'); m.links['fx_core'] = None
m.add(egg((.135, .075, .135), (0, -.135, .965), 26, 14).use(LIGHT).paint('#dffbff'), 'fx_core')
h = egg((.20, .11, .20), (0, -.135, .965), 22, 12); h.paint(CYAN); h.col[:, 3] = .22
m.add(h.use('fx'), 'fx_core')
m.link('palm', (0, .065, .578), (0, 0, 1), .165, 'rig', 'palm', gap=.045)

# the fingers: black, white, black tip with a white nail; the thumb stands off. They lean a little towards the target.
FING = [('index', -.300, 1.325, -13, (.20, .165, .135), .083), ('middle', -.100, 1.385, -4, (.225, .185, .145), .087), ('ring', .100, 1.365, 5, (.205, .17, .14), .083), ('little', .290, 1.290, 15, (.16, .135, .12), .072)]
CH = {}


def finger(name, base, az, tilt, L, r):
    """base: middle of the gap at the palm; az: spread sideways; tilt: lean to the front of each link."""
    p, at, par, CH[name] = A(*base), None, 'palm', []
    for i, l in enumerate(L):
        a, b = np.radians(az), np.radians(tilt[i])
        d = unit(A(np.sin(a) * np.cos(b), -np.sin(b), np.cos(a) * np.cos(b)))
        n = f'{name}{i}'
        s, e = p + d * (.042 + r * .4), p + d * (.042 + l - r * .4)
        m.part(n, tuple(p), tuple((s + e) / 2), par, .55 if i else .9)
        k = r * (1 - .10 * i)
        g = bead(k, np.linalg.norm(e - s) / 2 + k * .52, (s + e) / 2, d, 20, 14, 2.9 if i < 2 else 2.5, .22 if i == 2 else 0.)
        if i == 1:
            m.put(g, n, art=ceramic(g.L, (), k))
        else:
            m.put(g, n, art=glass(g.L, (), k, extra=(lambda t, z=float(e[2]), L_=g.L, k=k: (t.paint(WHITE[3][1], t.soft(t.z - L_ * .62) * t.soft(.55 * k - np.abs(t.x)) * smoothstep(t.n[:, 1], .2, .4)), t.paint(CYAN, t.soft(.007 - np.abs(t.z - L_ * .28))))) if i == 2 else None))
        m.link(n, tuple(p), d, k * 1.05, par, n, gap=.04, r=.012, veil=.30)
        p, par = e + d * (r * .4 + .042), n
        CH[name].append(n)


for name, x, z, az, L, r in FING:
    finger(name, (x, .02, z), az, (4, 14, 26), L, r)
finger('thumb', (.445, -.02, .90), 62, (10, 20, 30), (.20, .17, .14), .090)

m.halo('cage', (0, -6.2, 1.35), .85, c=CYAN, w=.08, disc=.25)
m.halo('cage2', (0, -6.1, 1.35), 1.25, c=CYAN, w=.05, a=.6)
m.beam('pull', (0, -.25, .97), (0, -6.0, 1.35), .15, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
m.bubble((.95, .85, 1.12), (0, .0, .98))

m.stance({'rig': dict(loc=(0, 0, 0))})
ORDER = ['index', 'middle', 'ring', 'little', 'thumb']
def curl(a, spread=0., only=None):
    """All fingers bend by a degrees a link towards the front (the thumb across the palm)."""
    out = {}
    for j, n in enumerate(ORDER):
        if only and n not in only:
            continue
        for i, b in enumerate(CH[n]):
            out[b] = (a * (.75 if i == 0 else 1), spread * (j - 1.5) if i == 0 and n != 'thumb' else 0, 0) if n != 'thumb' else (a * .55, -a * .35, 0)
    return out


def wave_(k, a=9):                                                         # the fingers move one after another, as if drumming on the air
    return {CH[n][i]: (a * np.sin(2 * np.pi * (k - .13 * j) - i * .5) - a * np.sin(-2 * np.pi * .13 * j - i * .5), 0, 0) for j, n in enumerate(ORDER) for i in range(3)}


m.play('idle', 96, {**{12 * k: add_pose(wave_(k / 8), {'palm': dict(loc=(0, 0, .025 * np.sin(np.pi * k / 4))), 'back': dict(loc=(0, .02 * np.sin(np.pi * k / 4), 0))}) for k in range(1, 8)}}, loop=True, light={24: 1.07, 60: .95})
# where every finger flies: five places on a circle round the target, tips turned inwards
SPOT = {'index': (-.62, .50, -128), 'middle': (-.05, .80, 180), 'ring': (.58, .52, 128), 'little': (.52, -.45, 52), 'thumb': (-.55, -.45, -52)}


def cage(k):
    out = {}
    for n, (x, z, turn) in SPOT.items():
        b = CH[n][0]
        mid = (m.bones[b][0] + m.bones[CH[n][2]][1]) / 2
        out[b] = dict(loc=tuple((A(x * k, -6.0, 1.35 + z * k) - mid)), rot=(8, 0 if n != 'thumb' else -62, 0))
        out['fx_' + b] = dict(loc=tuple((A(x * k, -6.0, 1.35 + z * k) - mid) * .25), scale=HID)
    return out


m.play('attack', 78, {
    12: add_pose({'rig': dict(loc=(0, .10, 0)), 'palm': (-14, 0, 0)}, curl(-12, 5), m.burst(.05, ('index0', 'middle0', 'ring0', 'little0', 'thumb0'), 1.15)),
    18: add_pose({'rig': dict(loc=(0, .10, 0)), 'palm': (-16, 0, 0)}, curl(-14, 6), m.burst(.07, ('index0', 'middle0', 'ring0', 'little0', 'thumb0'), 1.2)),
    27: add_pose({'palm': (12, 0, 0)}, curl(20), cage(1.45)),
    32: add_pose({'palm': (12, 0, 0)}, curl(34), cage(.86)), 42: add_pose({'palm': (9, 0, 0)}, curl(32), cage(.92)),
    56: add_pose({'palm': (-5, 0, 0)}, curl(-6), m.burst(.10, ('index0', 'middle0', 'ring0', 'little0', 'thumb0'), 1.2)),
    62: add_pose({'palm': (2, 0, 0)}, curl(8), m.burst(-.015, ('index0', 'middle0', 'ring0', 'little0', 'thumb0'), 1.)), 70: curl(-3)},
    fxk={'pull': {20: 0, 26: (.5, 1, .5), 32: (1, 1, 1), 42: (.7, 1, .7), 48: (.02, 1, .02), 49: 0}, 'cage': {28: 0, 34: 1, 42: 1.1, 50: 0}, 'cage2': {31: 0, 39: 1, 48: 1.15, 55: 0}}, light={18: 1.2, 32: 1.1}, hit=32)
fist = add_pose(curl(52), {'palm': dict(rot=(6, 0, 0), loc=(0, .04, -.05))})
m.guard(58, pull=-.01, extra=fist)
m.rise(57, 6)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=36, yaw=26, pitch=10, zoom=1.15))
