"""Palmagon, the Opening Mine: a black mine whose armour hangs open in spiked plates round a small star. It rolls up to its enemy shut, and opens."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

K_, R3 = .74, 4.2
C = A(0, 0, 2.15)
m = Winner('palmagon', 'Palmagon, the Opening Mine', K_, centre=tuple(C), level=4, atk=1900, defense=1000, attribute='EARTH', range='melee', reach=R3,
           lore='It was laid across the harbour mouth to keep one ship out. The ship never came, so it went to look for it.')
Y = -R3 / K_
rng = np.random.RandomState(3)


def plate(t):
    dark(t); e = np.minimum(np.minimum(t.x, 1 - t.x), np.minimum(t.y, 1 - t.y)); out_ = t.soft(t.z - .5)
    groove(t, (e - .14) * .8, .013, on=out_); groove(t, (e - .30) * .8, .010, on=out_)
    t.paint(t.ramp(t.n[:, 2] * .6 + .25, IVORY), t.soft(.050 - e, .012) * t.soft(t.z - .6)); t.paint('#050912', t.soft(.012 - np.abs(e - .056)) * out_)
    t.paint('#0b2a40', t.soft(.4 - t.z)); t.paint(CYAN, t.soft(.4 - t.z) * t.soft(.034 - np.abs(e - .16), .02)); t.paint(CYAN, t.soft(.07 - np.abs(t.z - .5)))
    bolts(t, np.abs(t.x - .5) - .28, np.abs(t.y - .5) - .28, .038, t.soft(t.z - .6))


PL = []
for row, (e0, e1, n, tw) in enumerate(((22, 82, 4, 30), (-22, 18, 6, 0), (-82, -26, 4, 60))):
    for k in range(n):
        a0 = tw + 360 / n * k; out = .38 + .20 * rng.rand() + (.22 if row == 1 and k in (4, 5) else 0)
        g = shell(C, .80, 1.10, (a0 + 4, a0 + 360 / n - 4), (e0, e1), 8); d = g.d0; b = f'p{len(PL)}'; p = C + d * (.95 + out)
        m.bone(b, p, p + d * .3, 'rig'); g.v = g.v + d * out; m.put(plain_(g), b, art=plate)
        s = turned_on([(-.06, .25), (.02, .25), (.08, .19), (.12, .16), (.75, .012), (.77, 0)], p + d * .11, d, 8, 20, step=.16)
        m.put(plain_(s), b, art=lambda t: (dark(t), edge_(t, t.z - .42), t.paint(CYAN, t.soft(.018 - np.abs(t.z - .10)))))
        PL.append((b, d, out, p, row))
        if k % 2 == row % 2:
            m.spark(f'z{len(PL)}', C + d * .40, C + d * (.80 + out), 'rig', b, .020, k * 7 + row, .25, 6)
m.sun('heart', C, .46, glow=((1.32, .34), (1.7, .13)))
m.halo('hit0', (0, Y, C[2]), 2.0, c=CYAN, disc=.45, w=.12); m.halo('hit1', (0, Y, .10), 2.9, d=(0, 0, 1), c=CYAN, w=.07); m.halo('hit2', (0, Y, C[2]), 3.2, c=CYAN, w=.05, a=.7)
m.halo('ring', tuple(C - A(0, 0, C[2] - .1)), 2.0, d=(0, 0, 1), c=CYAN, w=.07); m.bubble((2.15, 2.15, 2.15), tuple(C))

m.stance({'rig': dict(rot=(6, 0, 0))})
rig = lambda y=0, z=0, rx=0, ry=0, rz=0: {'rig': dict(loc=(0, y, z), rot=(rx, ry, rz))}
def op(k, twist=0., wave=0.):
    """k: -1 shut (a ball without a gap), 0 as it hangs at rest, above 0 blown apart."""
    P = {}
    for i, (b, d, out, p, row) in enumerate(PL):
        s = k * (out - .01) if k < 0 else k * (1 + .3 * np.sin(i * 2.4)); s += wave * np.sin(i * 1.7) * .10
        P[b] = dict(loc=tuple(d * s), rot=about(d, twist * (1 if i % 2 else -1)) if twist else (0, 0, 0))
    return P


big = lambda k: {'fx_heart': dict(scale=k)}
m.play('idle', 120, {30: add_pose(rig(0, .06, 0, 0, 7), op(.09, 0, 1), big(1.12)), 60: add_pose(rig(0, -.02, 0, 0, 0), op(-.18, 0, 0), big(.9)), 90: add_pose(rig(0, .06, 0, 0, -7), op(.09, 0, -1), big(1.12))}, loop=True, light={30: 1.1, 60: .95, 90: 1.1})
m.play('attack', 78, {
    9: add_pose(rig(.35, .05, -14), op(-1), big(.6)), 16: add_pose(rig(.55, -.35, -30), op(-1), big(.6)), 22: add_pose(rig(Y * .35, .35, 80), op(-1), big(.6)), 28: add_pose(rig(Y * .75, .20, 190), op(-1), big(.6)), 33: add_pose(rig(Y, .55, 290), op(-1), big(.4)),
    36: add_pose(rig(Y, 1.05, 354), op(1.25, 20), big(2.2)), 42: add_pose(rig(Y, 1.22, 354), op(1.45, 34), big(1.7)), 52: add_pose(rig(Y, .55, 354), op(.5, 10), big(1.1)), 64: add_pose(rig(Y * .22, .12, 354), op(-.3), big(.95)), 78: {'rig': (354 + 6 - 6 + 6, 0, 0)}},
    fxk={'hit0': {34: 0, 38: 1, 46: 1.25, 54: 0}, 'hit1': {35: 0, 44: 1, 54: 1.15, 60: 0}, 'hit2': {35: 0, 42: 1, 52: 1.2, 58: 0}}, light={9: .7, 33: .5, 37: 1.6, 50: 1.}, hit=35)
ball = lambda a: add_pose(rig(0, -.05, 0, 0, a), op(-1), big(.6))
m.play('defend', 64, {8: ball(0), 25: ball(110), 43: ball(230), 53: add_pose(rig(0, .04, 0, 0, 320), op(.15), big(1.2)), 64: rig(0, 0, 0, 0, 360)}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 43: 1., 50: 0}}, guard=(9, 44), light={8: .6, 43: .6, 52: 1.4})
SIT = -(C[2] - 1.86)                                                          # shut, it stands on its spikes
m.play('summon', 72, {0: add_pose(rig(.0, 8, 0), op(-1), big(.3)), 16: add_pose(rig(0, SIT, 0, 0, 90), op(-1), big(.3)), 20: add_pose(rig(0, SIT + .35, 0, 6, 110), op(-1), big(.3)), 25: add_pose(rig(0, SIT, 0, 0, 120), op(-1), big(.3)), 36: add_pose(rig(0, SIT, 0, 0, 120), op(-1), big(.4)),
                      42: add_pose(rig(0, .55, 0, 0, 180), op(.75, 0), big(1.8)), 54: add_pose(rig(0, .05, 0, 0, 300), op(-.35), big(.9)), 64: add_pose(rig(0, 0, 0, 0, 345), op(.10), big(1.05)), 72: rig(0, 0, 0, 0, 360)}, fxk={'ring': {38: 0, 45: 1, 54: 1.35, 60: 0}}, light={0: .3, 25: .3, 36: .5, 43: 1.7})
def heap(h=0.):
    """The plates lie on the floor round the place, spikes up."""
    P = {'rig': dict(rot=(-6, 0, 0))}
    for i, (b, d, out, p, row) in enumerate(PL):
        a = np.arctan2(d[1], d[0]) + .12 * np.sin(i * 5); r = {0: 1.05, 1: 2.15, 2: 1.75}[row] + .12 * np.sin(i * 3); a += .40 if row == 2 else 0
        up = unit(A(.16 * np.sin(i * 2.1), .16 * np.cos(i * 3.3), 1)); q = A(np.cos(a) * r, np.sin(a) * r, (.42 if row else .46) + h * (1 + .5 * np.sin(i)))
        P[b] = dict(loc=tuple(q - p), rot=towards(d, up, 40 * i))
    return P


m.play('defeat', 52, {0: {}, 7: add_pose(rig(0, .3), op(.5), big(1.8)), 13: add_pose(op(.25, 10), big(.4)), 27: heap(), 31: heap(.14), 35: heap(), 52: heap()}, light={7: 1.7, 12: .4, 15: 0, 52: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=30, yaw=20, pitch=8, zoom=1.32, fov=36, shift=(-.03, .02)))
