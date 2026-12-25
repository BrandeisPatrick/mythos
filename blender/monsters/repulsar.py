"""Repulsar, Gorilla of the Coil: a mountain of black glass that has no arms. Three rings of light stand between each shoulder and a fist that floats far ahead;
in the attack the fists are shot off and come home."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('repulsar', 'Repulsar, Gorilla of the Coil', centre=(0, .15, 1.35), level=6, atk=2600, defense=2000, attribute='THUNDER', range='ranged',
           lore='It was built to push ships off the dock with both hands, from the far end of the dock. It is very polite about distance.')

# the trunk: a black barrel, broad at the shoulders; under it a white basin; the core between them
m.part('chest', (0, .20, 1.10), (0, .10, 1.60))
g = pebble([(0, .24, 1.28), (0, .16, 1.56), (0, -.02, 1.88)], [(.40, .33), (.62, .44), (.46, .32)], 2.7, 36, 7, up=(0, -1, 0))


def chest(t):
    x, y, on = top(t)
    mark(t, x, (t.wz - 1.66) * .9, .46, smoothstep(t.n[:, 1], .1, .4))      # on the back: what its player sees
    for q in (1, -1):
        circuit(t, (t.wx - q * .27) * q, 1.50 - t.wz, .085, .017, smoothstep(t.n[:, 1], .1, .4), side=1)
    d = rbox(t.wx, t.wz - 1.52, .62, .40, .16)                              # a calm breast plate, only drawn
    f = smoothstep(-t.n[:, 1], .2, .5)
    t.paint(CYAN_LO, t.soft(.013 - np.abs(d)) * f).paint(CYAN, t.soft(.006 - np.abs(d)) * f)


m.put(g, 'chest', art=glass(g.L, (0,), .34, extra=chest))
m.part('hips', (0, .26, .98), (0, .30, .82))
m.put(egg((.33, .27, .165), (0, .30, .80), 32, 16, 2.5), 'hips', art=ceramic(crackle=lambda t: smoothstep(t.wy, .30, .50), extra=lambda t: (
    warn(t, t.wx, t.wz - .80, .13, smoothstep(-t.n[:, 1], .4, .7)), t.paint(INK, t.soft(t.z - .115)), t.paint(CYAN, t.soft(.010 - np.abs(t.z - .108))))))
m.bone('fx_core', (0, .25, 1.06), (0, .25, 1.2), 'rig'); m.links['fx_core'] = None
m.add(ball(.105, 22, 13).move(0, .25, 1.06).use(LIGHT).paint('#dffbff'), 'fx_core')
m.link('waist', (0, .25, 1.06), (0, .1, 1), .27, gap=.13)

# head: low and far forward, black, a heavy white brow and a white jaw
m.part('head', (0, -.28, 1.92), (0, -.45, 2.02), 'chest', .9)
g = pebble([(0, -.34, 2.10), (0, -.50, 2.05), (0, -.64, 1.95)], [(.17, .19), (.215, .215), (.165, .14)], 2.7, 30, 6)
m.put(g, 'head', art=glass(g.L, (), .15))
m.part('brow', (0, -.50, 2.20), (0, -.50, 2.28), 'head', .5)
g = wing([(0, -.58, 2.225), (.13, -.565, 2.235), (.245, -.49, 2.185)], [(.13, .16), (.12, .14), (.06, .06)], [.11, .10, .06], tip=.35, N=16, K=11)
h = g.mirrored()
m.put(g, 'brow', art=ceramic(extra=lambda t: coal(t))); m.put(h, 'brow', art=ceramic(extra=lambda t: coal(t)))


def coal(t):
    t.paint(INK, t.soft(.045 - np.abs(t.wx)) * t.soft(t.n[:, 2]))
    t.paint(CYAN, t.soft(.007 - np.abs(np.abs(t.wx) - .055)) * t.soft(t.n[:, 2]))


m.eyes((.092, -.712, 2.075), (.42, -1, .12), .066, 14)
m.part('jaw', (0, -.58, 1.84), (0, -.62, 1.76), 'head', .6)
g = pebble([(0, -.45, 1.79), (0, -.60, 1.765), (0, -.73, 1.775)], [(.125, .060), (.135, .062), (.095, .048)], 2.9, 24, 5)
m.put(g, 'jaw', art=ceramic())
m.link('neck', (0, -.21, 2.02), (0, -.85, .5), .185, 'chest', 'head', gap=.10)

# shoulders: two white domes; the arms are light; the fists
m.part('dome', (.60, .06, 1.72), (.80, .02, 1.74), 'chest', .7, mirror=True)
m.put(egg((.255, .285, .27), (.80, .03, 1.72), 32, 18, 2.4), 'dome.L', True, ceramic(crackle=lambda t: smoothstep(t.z, .05, .22) * smoothstep(t.y, -.02, .1), extra=lambda t: (
    t.paint(INK, t.soft(-t.y - .20 - t.z * .3)), t.paint(CYAN, t.soft(.011 - np.abs(t.y + .185 + t.z * .3))),
    warn(t, t.y - .02, t.z - .05, .15, smoothstep(t.n[:, 0], .5, .75)))))
m.link('dome', (.555, .08, 1.70), (1, -.1, .1), .20, 'chest', 'dome.L', gap=.075, mirror=True)
F = A(.86, -1.22, .50)
m.part('fist', (.86, -.80, .80), F, 'rig', 0, mirror=True)
g = egg((.27, .30, .285), F, 34, 20, 3.0)


def fist(t):
    for q in (-.125, 0, .125):                                              # four fingers, drawn as three deep grooves over the knuckles
        d = np.abs(t.x - q)
        e = t.soft(-t.y - .02) * t.soft(.20 - t.z)
        t.paint('#04050a', t.soft(.012 - d) * e).raise_(-.013, t.soft(.016 - d, .008) * e)
    t.paint(CYAN, t.soft(.008 - np.abs(t.y + .008)) * t.soft(.20 - np.abs(t.x)) * t.soft(t.n[:, 2] - .4))
    circuit(t, t.x, t.y - .04, .05, .013, smoothstep(t.n[:, 2], .3, .6))


m.put(g, 'fist.L', True, glass(extra=fist))
m.part('cuff', (.86, -.80, .80), (.86, -.84, .62), 'fist.L', 0, mirror=True)
g = pebble([(.86, -.90, .585), (.86, -.78, .69)], [(.215, .215), (.185, .185)], 2.5, 26, 4)
m.put(g, 'cuff.L', True, ceramic(g.L, (1,), .17))
arm0, arm1 = A(.83, -.22, 1.52), A(.86, -.68, .80)
for i, (k, r) in enumerate(((.18, .150), (.50, .165), (.83, .180))):
    p = arm0 + (arm1 - arm0) * k
    m.link(f'arm{i}', p, arm1 - arm0, r, 'rig', None, gap=.05, mirror=True, veil=.0)
for q, nm in ((1, 'fx_beamarm.L'), (-1, 'fx_beamarm.R')):                   # a soft column of light runs through the three rings
    a, b = arm0 * A(q, 1, 1), arm1 * A(q, 1, 1)
    m.bone(nm, a, a + unit(b - a) * .2, 'rig'); m.links[nm] = None
    L = np.linalg.norm(b - a)
    g = lathe([(.075 + .03 * np.sin(k * np.pi), k * L) for k in np.linspace(0, 1, 7)], 18, 1, 180)
    g.f = [c for c in g.f if len(c) == 4]
    g.paint(CYAN); g.col[:, 3] = .26
    m.add(g.use('fx').aim(a, b - a), nm)

# short legs: a black thigh, a white foot that stays on the floor
m.part('thigh', (.24, .30, .72), (.32, .26, .55), 'hips', .7, mirror=True)
g = pebble([(.29, .30, .62), (.33, .24, .50), (.33, .24, .41)], [.135, .140, .105], 2.4, 22, 5)
m.put(g, 'thigh.L', True, glass(g.L, (1,), .10))
m.part('foot', (.33, .24, .28), (.33, .12, .10), 'rig', .6, mirror=True)
g = pebble([(.33, .25, .19), (.33, .20, .115), (.33, .00, .10), (.33, -.14, .085)], [(.10, .10), (.135, .115), (.155, .10), (.115, .075)], 2.6, 24, 5)
m.put(g, 'foot.L', True, ceramic(g.L, (0,), .095, extra=lambda t: t.paint(INK, t.soft(.030 - t.wz))))
m.link('knee', (.33, .245, .285), (0, 0, 1), .125, 'thigh.L', 'foot.L', gap=.055, mirror=True)

for i, q in enumerate((1, -1)):
    m.halo(f'puff{i}', (q * .86, -1.62, .62), .42, c=CYAN, w=.12)
    m.halo(f'hit{i}', (q * .42, -6.35, 1.35), .75, c=CYAN, disc=.28)
m.halo('wave', (0, -6.2, 1.35), 1.35, c=CYAN, w=.05, a=.6)
m.bubble((1.45, 1.75, 1.35), (0, -.35, 1.18), c='#8fe6ff')

m.stance({'rig': dict(loc=(0, 0, 0))})
ARMS = [f'fx_arm{i}' for i in range(3)]


def reach(q, d):
    """The fist of one side goes by d; its three rings spread along the way, the column of light stretches."""
    s, d = '.L' if q > 0 else '.R', A(*d) * A(q, 1, 1)
    a, b = arm0 * A(q, 1, 1), arm1 * A(q, 1, 1)
    out = {'fist' + s: dict(loc=tuple(d))}
    for i, k in enumerate((.18, .50, .83)):
        out[f'fx_arm{i}{s}'] = dict(loc=tuple(d * k), scale=1.)
    v, w = b - a, b + d - a
    k = np.linalg.norm(w) / np.linalg.norm(v)
    e = Vector(v).rotation_difference(Vector(w)).to_euler('XYZ')
    out['fx_beamarm' + s] = dict(rot=tuple(np.degrees(e)), scale=(max(1 / k ** .5, .35), k, max(1 / k ** .5, .35)))
    return out


both_ = lambda d: {**reach(1, d), **reach(-1, d)}
m.play('idle', 96, {24: add_pose({'chest': dict(loc=(0, 0, .025), rot=(-1, 0, 2)), 'head': (0, 0, 12), 'dome.L': dict(loc=(.02, 0, .02)), 'dome.R': dict(loc=(-.02, 0, .02))}, reach(1, (0, 0, .07)), reach(-1, (0, 0, -.02))),
                    48: add_pose({'chest': dict(loc=(0, 0, -.015)), 'head': (3, 0, 10)}, reach(1, (0, -.03, 0)), reach(-1, (0, 0, .05))),
                    72: add_pose({'chest': dict(loc=(0, 0, .025), rot=(-1, 0, -2)), 'head': (0, 0, -12), 'dome.L': dict(loc=(.02, 0, .02)), 'dome.R': dict(loc=(-.02, 0, .02))}, reach(1, (0, 0, -.01)), reach(-1, (0, 0, .07)))},
       loop=True, light={24: 1.06, 48: .95, 72: 1.06})
wind = add_pose({'rig': dict(loc=(0, .18, 0)), 'chest': dict(rot=(-16, 0, 0), loc=(0, .10, -.04)), 'head': (12, 0, 0)}, m.burst(-.04, ('dome', 'head', 'hips'), 1.))
out_ = add_pose({'chest': dict(rot=(20, 0, 0), loc=(0, -.24, -.08)), 'head': dict(rot=(-14, 0, 0), loc=(0, -.10, 0)), 'jaw': (14, 0, 0)}, m.burst(.10, ('dome', 'brow')))
m.play('attack', 78, {
    14: add_pose(wind, both_((.10, 1.05, .55))), 20: add_pose(wind, both_((.12, 1.15, .60))),
    27: add_pose(out_, reach(1, (-.42, -4.75, .85)), reach(-1, (.05, -.4, .35))),
    31: add_pose(out_, reach(1, (-.42, -4.60, .85)), reach(-1, (-.42, -4.75, .85))),
    38: add_pose({'chest': dict(rot=(14, 0, 0), loc=(0, -.18, -.06)), 'head': (-10, 0, 0)}, reach(1, (-.2, -3.0, 1.2)), reach(-1, (-.42, -4.5, .9))),
    52: add_pose({'chest': dict(rot=(2, 0, 0), loc=(0, 0, .02))}, reach(1, (0, -.10, .16)), reach(-1, (.05, -1.4, .7))),
    60: add_pose({'chest': dict(rot=(-5, 0, 0), loc=(0, .05, .02))}, m.burst(-.02, ('dome', 'head'), 1.), reach(1, (0, .16, -.02)), reach(-1, (0, -.06, .10))),
    68: both_((0, .05, 0)),
}, fxk={'puff0': {20: 0, 25: 1.1, 33: 0}, 'puff1': {24: 0, 29: 1.1, 37: 0}, 'hit0': {25: 0, 30: 1, 38: 1.2, 45: 0}, 'hit1': {29: 0, 34: 1, 42: 1.2, 49: 0}, 'wave': {29: 0, 38: 1, 47: 1.15, 54: 0}}, hit=27)
wall = both_((-.42, .02, .72))                                              # both fists before the breast, side by side: a door
m.guard(60, extra=add_pose(wall, {'chest': dict(rot=(8, 0, 0), loc=(0, .06, -.10)), 'head': dict(rot=(6, 0, 0), loc=(0, .04, -.06))}))
m.weight['fist.L'] = m.weight['fist.R'] = .8
m.rise(60, 5)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=24, yaw=32, pitch=12, zoom=1.15))
