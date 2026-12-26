"""Repulsar, Forge of the First Star: two crowns of steel teeth hang one above the other in their own field and slam shut; between them they are forging a star."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

K_, R3 = .66, 4.4
m = Winner('repulsar', 'Repulsar, Forge of the First Star', K_, centre=(0, 0, 2.80), level=6, atk=2600, defense=2000, attribute='THUNDER', range='melee', reach=R3,
           lore='Every blow makes the star a little smaller and a little brighter. It has not said what it is for.')
C = A(0, 0, 2.80); Y = -R3 / K_


def body(t):
    dark(t); r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x); k = (a / (np.pi / 5)) % 1; e = np.minimum(k, 1 - k) * np.pi / 5 * r
    side = 1 - smoothstep(np.abs(t.n[:, 2]), .75, .9)
    t.paint(t.ramp(t.n[:, 2] * .7 + .2, IVORY), t.soft(.10 - np.abs(t.z - .27)) * side); groove(t, np.abs(t.z - .27) - .11, .014, True, on=side)
    k2 = ((a / (np.pi / 10)) % 1 - .5) * np.pi / 10 * r; bolts(t, k2, t.z - .27, .022, side)
    groove(t, e, .012, on=side * t.soft(t.z - .42)); groove(t, t.z - .66, .012, on=side); coils(t, t.z, (1.00, 1.12, 1.24), side)
    t.paint('#0c4a68', t.soft(1.02 - r) * t.soft(.09 - t.z)); t.paint(CYAN, t.soft(.030 - np.abs(r - .80)) * t.soft(.06 - t.z)); t.paint('#c8f7ff', t.soft(.34 - r) * t.soft(.09 - t.z))


for name, q, k, n in (('top', 1, 1., 10), ('low', -1, .86, 10)):
    base = C + A(0, 0, q * .74)
    m.bone(name, base, base + A(0, 0, .5 * q), 'rig')
    m.put(plain_(turned_on([(.10, 0), (.10, .52), (0, .60), (0, 1.12 * k), (.10, 1.28 * k), (.48, 1.28 * k), (.62, 1.12 * k), (.92, .66 * k), (.98, .58 * k), (1.32, .55 * k), (1.40, .62 * k), (1.58, .56 * k), (1.70, .30 * k), (1.74, 0)], base, (0, 0, q), 48, step=.14)), name, art=body)
    for i in range(n):                                                       # the teeth of one crown stand in the gaps of the other
        a = 2 * np.pi * (i + (.5 if q < 0 else 0)) / n; d = A(np.cos(a), np.sin(a), 0); p = base + d * 1.12 * k
        g = wing([p + A(0, 0, q * .10), p + d * .10 - A(0, 0, q * .25), p + d * .02 - A(0, 0, q * .62), p - d * .16 - A(0, 0, q * .96)], [(.16, .16), (.16, .16), (.10, .10), (.004, .004)], [.24, .22, .14, .01], up=tuple(d), along=tuple(np.cross(d, (0, 0, 1))), tip=0, N=20, K=7)
        m.put(plain_(g), name, art=lambda t: (dark(t), edge_(t, t.x - .34)))
    for i in range(5):                                                       # swept fins on its back
        a = 2 * np.pi * (i + .5) / 5; d = A(np.cos(a), np.sin(a), 0); p = base + A(0, 0, q * .45)
        g = wing([p + d * 1.05 * k, p + d * 1.52 * k + A(0, 0, q * .30), p + d * 1.55 * k + A(0, 0, q * .85), p + d * 1.25 * k + A(0, 0, q * 1.45)], [(.22, .22), (.20, .20), (.13, .13), (.004, .004)], [.16, .13, .09, .008], up=tuple(np.cross(d, (0, 0, 1))), along=tuple(d), tip=0, root=.1, N=24, K=7, curl=True)
        m.put(plain_(g), name, art=lambda t: (dark(t), edge_(t, t.x - .85), groove(t, t.x - .42, .012)))
m.sun('star', C, .42)
for k in range(8):                                                           # flat rays of the star
    a = k * 2 * np.pi / 8 + .2; d = A(np.cos(a), np.sin(a), .12 * np.sin(k * 3)); L = 1.55 + .35 * (k % 2)
    g = tube([C + d * .3, C + d * .9, C + d * L], [.06, .035, 0], sides=6, res=3).use('fx').paint('#e8fcff'); g.col[:, 3] = .9
    m.bone(f'fx_ray{k}', C, C + d * .3, 'fx_star'); m.links[f'fx_ray{k}'] = None; m.add(g, f'fx_ray{k}')
for k in range(6):
    a = k * 1.05; q = 1 if k % 2 else -1
    m.spark(f'z{k}', C + A(np.cos(a) * .2, np.sin(a) * .2, q * .2), C + A(np.cos(a) * .7, np.sin(a) * .7, q * .74), 'rig', 'top' if q > 0 else 'low', .020, k + 5, .2, 6)
m.halo('hit0', (0, Y, C[2]), 2.1, d=(0, 0, 1), c=CYAN, disc=.35, w=.10); m.halo('hit1', (0, Y, C[2]), 3.3, d=(0, 0, 1), c=CYAN, w=.05, a=.7); m.halo('floor', (0, Y, .10), 2.4, d=(0, 0, 1), c=CYAN, w=.08)
m.halo('ring', (0, 0, C[2]), 2.0, d=(0, 0, 1), c=CYAN, w=.07); m.bubble((2.5, 2.5, 2.75), tuple(C))

m.stance({'rig': dict(rot=(4, 0, 0))})
def J(gap=0., y=0., z=0., rx=0., spin=0., ry=0., rz=0.):
    """gap: metres each crown moves away from the star (-.62 and the teeth are locked); spin: the crowns turn against each other."""
    return {'rig': dict(loc=(0, y, z), rot=(rx, ry, rz)), 'top': dict(loc=(0, 0, gap), rot=(0, 0, spin)), 'low': dict(loc=(0, 0, -gap), rot=(0, 0, -spin))}


big = lambda k: {'fx_star': dict(scale=k)}
m.play('idle', 120, {30: add_pose(J(.12, 0, .06, 0, 9), big(1.12)), 60: add_pose(J(-.05, 0, .0, 0, 0), big(.9)), 90: add_pose(J(.12, 0, .06, 0, -9), big(1.12))}, loop=True, light={30: 1.1, 60: .95, 90: 1.1})
m.play('attack', 80, {
    10: add_pose(J(-.25, .3, -.05, -6, 0), big(.7)), 22: add_pose(J(.62, .55, .62, -14, 36), big(1.35)), 30: add_pose(J(.80, Y * .62, .72, 6, 60), big(1.3)), 34: add_pose(J(.85, Y, .66, 0, 72), big(1.2)), 38: add_pose(J(-.66, Y, 0, 0, 72), big(.35)),
    41: add_pose(J(-.58, Y, .03, 0, 72), big(.5)), 45: add_pose(J(-.64, Y, 0, 0, 72), big(.45)), 52: add_pose(J(.35, Y, .32, 0, 72), big(1.7)), 66: add_pose(J(.12, Y * .18, .14, -5, 20), big(1.1))},
    fxk={'hit0': {37: 0, 41: 1, 50: 1.2, 58: 0}, 'hit1': {38: 0, 47: 1, 57: 1.15, 63: 0}, 'floor': {38: 0, 46: 1, 56: 1.2, 62: 0}}, light={10: .8, 22: 1.4, 34: 1.3, 38: .4, 52: 1.6, 66: 1.}, hit=38)
shut = lambda s_: add_pose(J(-.64, 0, -.05, 0, s_), big(.55))
m.play('defend', 66, {9: shut(20), 26: shut(110), 43: shut(200), 54: J(.1, 0, .06, 0, 330), 66: {'top': (0, 0, 360), 'low': (0, 0, -360)}}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 43: 1., 50: 0}}, guard=(9, 44), light={9: .5, 43: .5, 52: 1.4})
F = -(C[2] - .74 - 1.50)                                                     # so far down the lower crown stands on its fins
two = lambda zt, zl, s_=0, rx=0: {'rig': dict(loc=(0, 0, 0), rot=(-4 + rx, 0, 0)), 'top': dict(loc=(0, 0, zt), rot=(0, 0, s_)), 'low': dict(loc=(0, 0, zl), rot=(0, 0, -s_))}
LO, UP = -.17, -1.37
m.play('summon', 84, {0: two(9, 8), 10: two(9, LO), 13: two(8.4, LO + .10), 16: two(7, LO), 25: two(UP, LO), 28: two(UP + .28, LO), 31: two(UP, LO), 40: add_pose(two(UP, LO), big(.3)), 48: add_pose(two(UP + .1, LO), big(.7)), 56: add_pose(J(.55, 0, .45, 0, 40), big(1.5)), 68: add_pose(J(-.06, 0, -.03, 0, 8), big(.95))},
       fxk={'ring': {52: 0, 58: 1., 66: 1.35, 72: 0}}, light={0: 0, 25: 0, 40: .4, 56: 1.6})
def fall(zt, zl, tilt, x=0.): return {'rig': dict(rot=(-4, 0, 0)), 'top': dict(loc=(x, -.25 * tilt / 24, zt), rot=(tilt * .8, tilt, 0)), 'low': dict(loc=(0, 0, zl), rot=(0, 0, 0))}
m.play('defeat', 52, {0: {}, 8: add_pose(J(.4, 0, .30), big(1.6)), 14: add_pose(J(.1, 0, .05), big(.3)), 22: fall(-.1, LO, 0), 28: fall(UP + .10, LO, 0), 32: fall(UP + .32, LO, 9, .1), 38: fall(UP + .12, LO, 17, .2), 41: fall(UP + .17, LO, 14, .2), 44: fall(UP + .12, LO, 17, .2), 52: fall(UP + .12, LO, 17, .2)}, light={8: 1.6, 13: .3, 16: 0, 52: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=30, yaw=24, pitch=3, zoom=1.0, fov=36))
