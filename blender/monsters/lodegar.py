"""Lodegar, the Riderless Wheel: one saw blade as high as a house, no axle, no rider; in its middle burns a spark that holds it with lightning. It cuts the ground open and whoever stands there."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

K_, R3, R = .70, 4.4, 1.75
C = A(0, 0, 2.46)
m = Winner('lodegar', 'Lodegar, the Riderless Wheel', K_, centre=tuple(C), level=4, atk=1800, defense=1200, attribute='EARTH', range='melee', reach=R3,
           lore='The rider fell off long ago. The wheel has noticed that it turns better so.')
Y = -R3 / K_
m.bone('wheel', C, C + A(.4, 0, 0), 'rig'); m.bone('inner', C, C + A(.3, 0, 0), 'rig')
put = lambda g: g.rot(0, 0, 90).move(*C)                                     # built round the y axis, then set upright to roll along y
N_T = 12


def tread(t):
    dark(t); L_ = 2 * np.pi * R; k = (t.x / (L_ / 36)) % 1; e = np.minimum(k, 1 - k) * L_ / 36; o = t.soft(t.z)
    groove(t, e, .013, on=t.soft(np.abs(t.y) - .13) * t.soft(.27 - np.abs(t.y))); groove(t, np.abs(t.y) - .13, .014, True)
    t.paint(t.ramp(t.n[:, 2] * .6 + .3, IVORY), t.soft(np.abs(t.y) - .275)); groove(t, np.abs(t.y) - .275, .010); groove(t, e, .008, on=t.soft(np.abs(t.y) - .275))
    bolts(t, ((t.x / (L_ / 36)) % 1 - .5) * L_ / 36, np.abs(t.y) - .20, .020, o)
    t.shade(.35, t.soft(-t.z) * t.soft(.13 - np.abs(t.y)), '#0a3a55')


m.put(plain_(put(hoop(R, .70, .30, (0, 0, 0), seg=96, K=8))), 'wheel', art=tread)
m.tight('rim', put(hoop(R - .17, .10, .05, (0, 0, 0), seg=72, K=3)), 'wheel', C)


def race(t):
    steel(t, GUNMETAL); groove(t, np.abs(t.y) - .07, .010); L_ = 2 * np.pi * (R - .42); k = np.abs(((t.x / (L_ / 24)) % 1 - .5) * L_ / 24)
    t.paint('#0a0a10', t.soft(.060 - k)); t.paint(COPPER, t.soft(.048 - k)); t.light(.5, t.soft(.02 - k), '#ffc890')


m.put(plain_(put(hoop(R - .42, .30, .12, (0, 0, 0), seg=72, K=6))), 'inner', art=race)


def tooth(t):
    dark(t); t.paint(t.ramp(t.n[:, 2] * .5 + .4, IVORY), t.soft(-t.y - .02)); t.paint(CYAN, t.soft(.011 - np.abs(t.y + .01)) * t.soft(t.x - .10)); groove(t, t.x - .22, .012, on=t.soft(t.y + .0))


for k in range(N_T):                                                         # the teeth lean forward, in the sense of its rolling
    a = 2 * np.pi * k / N_T; pts = []
    for q in np.linspace(0, 1, 6):
        b = a + q * .50; r = R + .02 + q ** 1.25 * .62; pts.append(A(np.cos(b) * r, 0, np.sin(b) * r))
    g = wing(pts, [(.05, .05), (.22, .15), (.21, .13), (.14, .10), (.08, .06), (.004, .004)], [.10, .18, .15, .10, .06, .006], up=(0, 1, 0), along=(np.cos(a), 0, np.sin(a)), tip=0, N=22, K=6, curl=True)
    m.put(plain_(put(g)), 'wheel', art=tooth)
m.sun('spark', C, .25, glow=((1.4, .34), (2.3, .13)))
at = lambda b, r: C + A(0, np.cos(b) * r, np.sin(b) * r)
for k in range(6):
    b = k * np.pi / 3 + .25; m.spark(f'z{k}', at(b, .18), at(b, R - .48), 'rig', 'inner', .022, k + 4, .13, 8)

# ================================================================ what it leaves behind
def scar(name, y0, y1, w, z=.05, tall=0.):
    """A cut of light: in the floor, or (tall) standing in the air."""
    P = [A(0, y0 + (y1 - y0) * q, z + tall * np.sin(np.pi * q)) for q in np.linspace(0, 1, 6)]; m.bone('fx_' + name, P[0], P[0] + A(0, -.4, 0), 'root')
    for u, col, a in ((1., CYAN, .45), (.38, '#f2fdff', .95)):
        g = wing(P, [(w * u * q, w * u * q) for q in (.1, .8, 1, .9, .6, .02)], .02, up=(0, 0, 1) if not tall else (1, 0, 0), along=(1, 0, 0) if not tall else (0, 0, 1), tip=0, N=32, K=4).use('fx').paint(col); g.col[:, 3] = a; m.add(g, 'fx_' + name)


scar('cut', .6, Y - 2.2, .22)
m.halo('hit0', (0, Y - 1.45, 1.75), .85, d=(1, -.25, .1), c=CYAN, disc=.45, w=.12)                 # only where the teeth go in
for k in range(5):                                                           # sheaves of sparks thrown up behind the contact point
    a = np.radians(18 + 13 * k); d = A(.22 * np.sin(k * 2.1), np.cos(a), np.sin(a)); L = 1.1 + .35 * (k % 3); m.bone(f'fx_s{k}', (0, .15, .08), (0, .5, .3), 'root')
    g = tube([A(0, .15, .08) + d * .15, A(0, .15, .08) + d * L * .5, A(0, .15, .08) + d * L], [.035, .03, 0], sides=5, res=2).use('fx').paint('#dff9ff'); g.col[:, 3] = .9; m.add(g, f'fx_s{k}')
m.bubble((2.55, 1.9, 2.55), tuple(C))

LEAN, TURN = 14, -45                                                         # it waits with its disc turned half to the front, so that nobody sees it from the edge
m.stance({'rig': dict(rot=(0, LEAN, TURN))})
def rig(y=0, z=0, lean=0, yaw=0, pitch=0, x=0, w=1.):
    """lean and yaw as if it stood in line with the enemy; w: how much of the turn of the stance is in it (0 = it rolls straight at him)."""
    q = lambda *a: Euler([np.radians(v) for v in a]).to_quaternion()
    e = (q(0, 0, TURN * w) @ q(pitch, lean, yaw) @ q(0, LEAN, 0) @ q(0, LEAN, TURN).inverted()).to_euler('XYZ')
    return {'rig': dict(loc=(x, y, z), rot=tuple(np.degrees(e)))}
roll = lambda a, b=None: {'wheel': (a, 0, 0), 'inner': (-a * .5 if b is None else b, 0, 0)}
big = lambda k: {'fx_spark': dict(scale=k)}
sp = lambda t0, t1, k=1.: {f's{i}': {max(t0 - 2, 0): 0, **{f: k * (.5 + .6 * abs(np.sin(f * 1.7 + i * 2.3))) for f in range(t0, t1, 3)}, t1: 0} for i in range(5)}
m.play('idle', 120, {30: add_pose(rig(0, .06, -5, 0), roll(90, -45), big(1.12)), 60: add_pose(rig(0, .0, -9), roll(180, -90), big(.92)), 90: add_pose(rig(0, .06, -4), roll(270, -135), big(1.12)), 120: roll(360, -180)}, loop=True, light={30: 1.1, 60: .95, 90: 1.1})
a_ = 0; ks = {}
for f, da, y, z, l, yw in ((5, -40, .30, 0, -6, 0), (10, -90, .75, -.02, -13, 2), (14, 60, .80, 0, -15, 2), (18, 150, .60, .02, -15, 0), (22, 170, Y * .10, .04, -14, -3), (26, 175, Y * .38, .05, -15, -6), (30, 175, Y * .74, .03, -18, -8), (34, 170, Y, -.10, -24, -11), (37, 160, Y - .75, -.16, -28, -14), (41, 150, Y - 1.10, -.02, -22, -10), (47, 90, Y - .55, .05, -10, 6), (56, -140, Y * .5, .04, -12, 5), (66, -150, .1, .05, 4, 0)):
    a_ += da; ks[f] = add_pose(rig(y, z, l, yw, w=float(np.interp(f, (0, 5, 10, 14, 47, 56, 66, 78), (1, .8, .35, 0, 0, .25, .8, 1)))), roll(a_, -a_ * .5), big(1.5 if 12 <= f <= 34 else 1.))
end = round(a_ / 360) * 360; ks[78] = roll(end, -end * .5)
m.play('attack', 78, ks, fxk={'cut': {21: 0, 22: (1, .10, 1), 26: (1, .42, 1), 30: (1, .76, 1), 34: (1, 1., 1), 44: (.8, 1, .8), 54: (.02, 1, .02), 55: 0}, 'hit0': {32: 0, 35: 1, 40: 1.1, 47: 0}} | sp(13, 27, 1.3), light={12: 1.2, 22: 1.6, 34: 1.8, 50: 1.}, hit=34)
face = lambda a: add_pose(rig(0, .04, -LEAN, -45), roll(a, -a), big(1.5))      # it turns its whole disc to the enemy: a wall that saws
m.play('defend', 66, {9: face(150), 17: face(290), 26: face(430), 35: face(570), 44: face(700), 55: add_pose(rig(0, .04, -4, -12), roll(715, -715), big(1.)), 66: roll(720, -720)}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 43: 1., 50: 0}}, guard=(9, 45), light={9: 1.5, 44: 1.4})
s0 = -980
m.play('summon', 76, {0: add_pose(rig(12, .05, -LEAN, w=0), roll(s0, 490)), 8: add_pose(rig(9, .05, -LEAN, w=0), roll(s0 + 140, 420)), 16: add_pose(rig(5.6, .25, -LEAN, w=0), roll(s0 + 280, 350)), 24: add_pose(rig(1.6, .05, -LEAN, w=0), roll(s0 + 420, 280)), 30: add_pose(rig(-.7, .05, -LEAN + 4, 0, w=.8), roll(s0 + 540, 220)), 38: add_pose(rig(-.5, .05, 12, -24), roll(s0 + 660, 160)),
                      50: add_pose(rig(-.1, .05, -10, 8), roll(s0 + 800, 90)), 62: add_pose(rig(0, .03, 3, 0), roll(s0 + 920, 30)), 76: roll(0, 0)}, fxk=sp(26, 41, 1.4), light={0: .8, 30: 1.5, 50: 1.2})
flat = lambda l, yw, z, a=0: add_pose(rig(0, z, l, yw), roll(a, -a * .5))
LIE = -(C[2] - .42)
m.play('defeat', 58, {0: {}, 7: add_pose(flat(-10, 8, .05, 60), big(1.7)), 13: add_pose(flat(-24, 30, .0, 90), big(.3)), 20: flat(22, 70, -.12, 110), 27: flat(-LEAN - 30, 120, -.20, 125), 31: flat(20, 136, -.35, 129), 35: flat(76 - LEAN, 150, LIE + .55, 132), 38: flat(90 - LEAN, 158, LIE, 134), 41: flat(83 - LEAN, 164, LIE + .20, 135), 45: flat(90 - LEAN, 168, LIE, 136), 58: flat(90 - LEAN, 168, LIE, 136)}, light={7: 1.6, 13: .3, 16: 0, 58: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=30, yaw=40, pitch=4, zoom=1.0, fov=36))
