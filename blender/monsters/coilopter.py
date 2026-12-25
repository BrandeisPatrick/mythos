"""Coilopter, Beetle of the Turning Coil: a round beetle whose two white wing cases stand away from the back, with a coil of light spinning between; six short feet, a forked horn."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('coilopter', 'Coilopter, Beetle of the Turning Coil', centre=(0, .10, .72), level=4, atk=1600, defense=1700, attribute='WIND', range='melee', reach=3.5,
           lore='The loaders use it to lift what no crane can grip. It has never dropped a crate, though it has declined to put some of them down.')

m.part('trunk', (0, .10, .60), (0, .16, .56))
g = egg((.40, .56, .22), (0, .16, .56), 36, 18, 2.3)
m.put(g, 'trunk', art=glass(extra=lambda t: (t.paint(CYAN, t.soft(.010 - np.abs(np.hypot(t.x / .40, t.y / .56) - .62) * .45) * t.soft(t.z)), t.paint(CYAN, t.soft(.008 - np.abs(t.z + .02))))))

# the coil: the core and two rings that turn under the open cases
m.bone('fx_core', (0, .20, .83), (0, .20, 1.0), 'rig'); m.links['fx_core'] = None
m.add(egg((.13, .13, .085), (0, .20, .83), 22, 12).use(LIGHT).paint('#dffbff'), 'fx_core')
for i, (R, z) in enumerate(((.24, .845), (.345, .815))):
    m.bone(f'fx_coil{i}', (0, .20, z), (0, .20, z + .2), 'rig'); m.links[f'fx_coil{i}'] = None
    m.add(ring(R, .017, 40, 6, sharp=180).use(LIGHT).paint('#8cecff').move(0, .20, z), f'fx_coil{i}')
    for k in range(3):
        a = 2 * np.pi * k / 3 + i
        m.add(egg(.040, (np.cos(a) * R, .20 + np.sin(a) * R, z), 12, 7).use(LIGHT).paint('#e6fcff'), f'fx_coil{i}')

# the wing cases: two halves of a dome, open like a book
def case(t):
    t.paint(t.ramp(t.n[:, 2], WHITE)); t.shade(.4, t.hollow, '#6a7cc0')
    inner = t.soft(-t.z)
    t.paint(INK, inner).paint(CYAN_LO, inner * .55)
    o = 1 - inner
    e = t.x                                                                # from the seam outwards
    t.paint(INK, t.soft(.075 - e) * o).paint(CYAN, t.soft(.010 - np.abs(e - .085)) * o)
    _, rim, _ = t.cells(.17, 5, jitter=.9)
    t.paint('#8ea4c4', t.soft((.045 - rim) * .17, .004) * smoothstep(t.wy, .35, .62) * o * t.soft(e - .10) * .75)
    warn(t, t.wy - .02, .30 - e, .13, o)
    t.paint(INK, t.soft(t.wy - .69 + e * .25) * o).paint(CYAN, t.soft(.009 - np.abs(t.wy - .67 + e * .25)) * o * t.soft(e - .09))


N_, K_ = 26, 13
v, p0 = [], []
for lay in (1, 0):
    for i in range(N_ + 1):
        for j in range(K_ + 1):
            y = -np.cos(np.pi * (.03 + .94 * i / N_))                       # along the body
            a = (.02 + .98 * j / K_) * np.pi * .46                          # from the seam down the side
            w = np.sqrt(max(1 - np.abs(y) ** 2.4, 0))
            th = .030 * lay * min(1, 6 * min(j / K_ + .04, 1 - j / K_ + .04, i / N_ + .02, 1 - i / N_ + .02))
            r = .47 * w + th
            v.append(A(np.sin(a) * r, .22 + y * (.62 + th), .60 + np.cos(a) * (r * .86)))
            p0.append(A(a * .47 * w, y * .62, 1 if lay else -1))
n, W, f = len(v) // 2, K_ + 1, []
for i in range(N_):
    for j in range(K_):
        a, b = i * W + j, (i + 1) * W + j
        f += [(a, a + 1, b + 1, b), (n + a, n + b, n + b + 1, n + a + 1)]
    f += [(i * W, (i + 1) * W, n + (i + 1) * W, n + i * W), (i * W + K_, n + i * W + K_, n + (i + 1) * W + K_, (i + 1) * W + K_)]
for j in range(K_):
    f += [(j, n + j, n + j + 1, j + 1), (N_ * W + j, N_ * W + j + 1, n + N_ * W + j + 1, n + N_ * W + j)]
g = Geo(np.array(v), f, sharp=180)
c = g.f[len(g.f) // 4 * 2 // 2 * 0 + 2 * 60]
if np.cross(g.v[c[1]] - g.v[c[0]], g.v[c[2]] - g.v[c[0]]) @ (g.v[c[0]] - A(0, .22, .6)) < 0:
    g.f = [q[::-1] for q in g.f]
g.p0 = np.array(p0)
# opened: turned round the hinge at the shoulders
hinge = A(.12, -.30, .92)
R_ = Euler([np.radians(q) for q in (16, 24, -27)], 'XYZ').to_matrix()
g.v = (g.v - hinge) @ np.array(R_).T + hinge + A(.035, .02, .09)
m.part('case', tuple(hinge), tuple(g.v.mean(0)), 'rig', .9, mirror=True)
m.put(g.use('bone').surface('smooth').paint('#f2f4f7'), 'case.L', True, case)
m.link('case', (.17, -.26, .905), (.5, -.3, 1), .075, 'rig', 'case.L', gap=.04, mirror=True, r=.012)

# neck shield, head, the forked horn
m.part('shield', (0, -.40, .68), (0, -.52, .72), 'rig', .8)
g = egg((.33, .185, .17), (0, -.50, .70), 32, 16, 2.4)
m.put(g, 'shield', art=glass(extra=lambda t: (mark(t, t.wx, -(t.wy + .49), .24, smoothstep(t.n[:, 2], .3, .6)), t.paint(CYAN, t.soft(.009 - np.abs(t.y - .10)) * t.soft(t.z + .02)))))
m.part('head', (0, -.71, .64), (0, -.86, .62), 'shield', .8)
g = pebble([(0, -.76, .64), (0, -.88, .64), (0, -1.00, .60)], [(.16, .105), (.185, .12), (.11, .07)], 2.7, 26, 6)
m.put(g, 'head', art=glass(g.L, (0,), .12))
m.eyes((.128, -.975, .655), (.75, -1, .30), .058, 18)
m.link('head', (0, -.705, .655), (0, -1, -.1), .125, 'shield', 'head', gap=.05)
m.part('horn', (0, -.98, .78), (0, -1.12, 1.02), 'head', .7)
g = pebble([(0, -1.00, .80), (0, -1.10, .92), (0, -1.15, 1.07)], [(.060, .055), (.050, .046), (.058, .046)], 2.2, 16, 5)
m.put(g, 'horn', art=ceramic(g.L, (0,), .05))
for q in (1, -1):
    b = wing([(q * .02, -1.15, 1.06), (q * .13, -1.19, 1.17), (q * .17, -1.27, 1.31)], [(.045, .045), (.045, .045), (.012, .012)], [.055, .05, .02], along=(q * .5, .1, -.6), tip=.15, root=.1, N=14, K=8)
    m.put(b, 'horn', art=ceramic(extra=lambda t: (t.paint(INK, t.soft(t.x - .19)), t.paint(CYAN, t.soft(.008 - np.abs(t.x - .18))))))

# six feet: a black bead under the body, a white hoof that stands
for i, (x, y) in enumerate(((.40, -.36), (.50, .12), (.42, .56))):
    m.part(f'leg{i}', (x * .82, y, .50), (x, y, .42), 'trunk', .6, mirror=True)
    m.put(egg((.085, .085, .095), (x, y, .415), 18, 11), f'leg{i}.L', True, glass())
    m.part(f'hoof{i}', (x * 1.12, y, .265), (x * 1.18, y, .12), 'rig', .7, mirror=True)
    g = pebble([(x * 1.13, y, .205), (x * 1.18, y - .01, .11), (x * 1.20, y - .04, .055)], [.052, .070, .078], 2.3, 16, 4)
    m.put(g, f'hoof{i}.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(.030 - t.wz)), t.paint(CYAN, t.soft(.007 - np.abs(t.wz - .038))))))
    m.link(f'leg{i}', (x * 1.09, y, .278), (.18, 0, -1), .068, 'rig', None, gap=.035, mirror=True, veil=0, r=.012)

m.halo('lift', (0, .1, .06), .75, d=(0, 0, 1), c=CYAN, w=.07, disc=.18)
m.halo('hit', (0, -3.45, .95), .62, c=CYAN, disc=.28)
m.halo('hit2', (0, -3.35, .95), .95, c=CYAN, w=.05, a=.6)
m.bubble((1.05, 1.35, .92), (0, -.02, .72))

m.stance({'rig': dict(loc=(0, 0, 0))})
turn_ = lambda k: {'fx_coil0': (0, 0, 120 * k), 'fx_coil1': (0, 0, -120 * k)}
open_ = lambda a, l=0.: both('case', a * .4, a, 0, loc=(l, 0, l * .7))
feet = lambda y, z: {f'hoof{i}{s}': dict(loc=(0, y, z)) for i in range(3) for s in ('.L', '.R')}
m.play('idle', 90, {30: add_pose(turn_(1), open_(-7, .02), {'head': (0, 0, 8), 'trunk': dict(loc=(0, 0, .015))}), 60: add_pose(turn_(2), open_(4, -.01), {'head': (4, 0, -8), 'shield': dict(loc=(0, 0, .01))}), 90: turn_(3)},
       loop=True, light={30: 1.06, 60: .96})
m.play('attack', 66, {
    10: add_pose({'rig': dict(loc=(0, .22, -.04), rot=(-8, 0, 0))}, open_(-18, .06), turn_(1.2), {'head': (14, 0, 0)}),
    18: add_pose({'rig': dict(loc=(0, .15, .38), rot=(-12, 0, 0))}, open_(-24, .10), turn_(2.4), feet(.05, .22), {'head': (16, 0, 0)}, m.burst(.03, ('leg', 'hoof'))),
    25: add_pose({'rig': dict(loc=(0, -1.55, .30), rot=(12, 0, 0))}, open_(10), turn_(3.6), feet(.16, .10), {'head': (10, 0, 0)}, m.burst(-.02, ('leg',))),
    28: add_pose({'rig': dict(loc=(0, -2.05, .16), rot=(8, 0, 0))}, open_(14, -.02), turn_(4.2), feet(.06, .02), {'shield': dict(loc=(0, -.10, 0)), 'head': dict(loc=(0, -.14, .02), rot=(-10, 0, 0)), 'horn': (-26, 0, 0)}),
    34: add_pose({'rig': dict(loc=(0, -1.85, .22), rot=(-10, 0, 0))}, open_(-6, .03), turn_(5.2), feet(0, .12), {'horn': (10, 0, 0)}),
    48: add_pose({'rig': dict(loc=(0, -.5, .26), rot=(-3, 0, 0))}, open_(-12, .05), turn_(6.6), feet(0, .14)),
    58: add_pose({'rig': dict(loc=(0, 0, .02))}, open_(5, -.02), turn_(7.8)), 66: turn_(9),
}, fxk={'lift': {8: 0, 17: 1, 24: .6, 29: 0}, 'hit': {26: 0, 31: 1, 38: 1.2, 45: 0}, 'hit2': {28: 0, 36: 1, 45: 1.15, 51: 0}}, light={18: 1.2, 34: .95}, hit=28)
m.guard(58, extra=add_pose(both('case', -8, 26, -16, loc=(-.05, 0, -.10)), {'head': dict(loc=(0, .10, 0), rot=(12, 0, 0)), 'horn': (8, 0, 0)}))
m.rise(57, 4)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=0, yaw=36, pitch=24, zoom=1.15))
