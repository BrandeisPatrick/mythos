"""Ovember, a dragon's egg that cannot wait: one smooth crimson egg in a cup of big scales, cracked all round in a zigzag, with the fire showing through.
The crack is its mouth: it opens like a jaw and bites. When it is attacked, the scales of its cup close over it."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from dragon import *
from egypt import dense, merged, show, to
from forge import _stitch

m = Wyrm('ovember', 'Ovember, the Impatient Egg', deck='Dragon', role='token', attribute='FIRE', type='Dragon', level=1, atk=300, defense=1200, accent='#ff7a22', range='melee', reach=3.0,
         lore='It was due in spring. It has already bitten two nurses, a bucket and the calendar.')
R, H, N, TEETH = .60, 1.50, 72, 9
m.bone('root', (0, 0, 0), (0, 0, .2)); m.bone('body', (0, 0, .10), (0, 0, .5), 'root'); m.bone('cap', (0, .46, .84), (0, .10, .84), 'body'); m.bone('core', (0, 0, .70), (0, 0, 1.0), 'body')
an = np.linspace(0, 2 * pi, N, endpoint=False)
tri = lambda a: 2 * np.abs((a * TEETH / (2 * pi)) % 1 - .5) * 2 - 1
crack = lambda a: .86 + .085 * tri(a)
_u = np.linspace(0, 1, 200); _a = pi * _u; _r = sin(_a) * (1 + .16 * cos(_a)); _z = H * .5 * (1 - cos(_a))
rad = lambda z, k=1.: R * k * np.interp(z, _z, _r)


def rows(z, k=1.):
    r = rad(z, k); return np.stack([r * sin(an), -r * cos(an), np.broadcast_to(z, an.shape)], 1)


GAP, W = .010, .86
low = _stitch([A([0, 0, 0])] + [rows((crack(an) - GAP) * (.5 * (1 - cos(pi * q / 2 * 1.0)) * .15 + q * .85) + 0 * an) for q in np.linspace(.03, 1, 14)] + [rows(crack(an) - GAP - .02, W), rows(.66 + 0 * an, W), A([0, 0, .62])], False, 60)
top = _stitch([A([0, 0, 1.12]), rows(1.06 + 0 * an, .84), rows(crack(an) + GAP + .02, W)] + [rows(crack(an) + GAP + (H - .012 - crack(an)) * sin(pi / 2 * q)) for q in np.linspace(0, 1, 13)] + [A([0, 0, H])], False, 60)


def shell(t):
    a = np.arctan2(t.wx, -t.wy); r = np.hypot(t.wx, t.wy); z = t.wz
    inside = r < rad(z) * .93 - .012
    inside = inside * (z > .30) * (z < 1.38)
    t.paint(t.ramp(z + .10 * t.noise(.5, 2, 3), [(0, C0), (.35, C1), (.85, C2), (1.45, '#ee6a48')]))
    d = np.abs(z - crack(a))
    for c, zc, s in ((-.55, 1.22, .105), (.42, 1.30, .075), (.75, 1.10, .055), (-1.6, 1.14, .09), (1.9, 1.24, .10), (2.8, 1.1, .08), (.05, 1.13, .045), (-.25, .56, .055), (.62, .52, .09), (-1.2, .50, .10), (1.7, .55, .07), (2.7, .5, .11)):      # a few round spots, as eggs have
        q = np.hypot(np.angle(np.exp(1j * (a - c))) * np.maximum(r, .1), (z - zc) * 1.05) / s
        t.paint('#8e1428', t.soft(1 - q, .06) * .85)
    t.paint('#4a0a14', t.soft(.036 - d, .006) * (1 - inside)); t.paint(GOLD1, t.soft(.017 - d, .005) * (1 - inside))
    t.paint('#ffcf6a', inside * 1.)


for g, b in ((low, 'body'), (top, 'cap')):
    m.add(g.paint('#ffffff').use('stone').surface('smooth').tile('stone', plain=True).brush(shell), b)
# what sits in it: a dark round thing in the fire, with two eyes
g = ball((.45, .45, .30), 36, 20).move(0, 0, .80); g.col[:, :3] = ramp([(.55, '#e0421c'), (.80, '#ff8a22'), (.95, '#ffd257')], g.v[:, 2]); m.add(g.use('glow:#ff7a22'), 'core')
m.add(ball((.34, .34, .26), 30, 18).move(0, -.02, .98).paint('#2a0610').use('stone').surface('smooth').tile('stone', plain=True), 'core')
for q in (1, -1):
    m.add(ball((.075, .035, .050), 16, 10).rot(0, -q * 20, 0).rot(0, 0, q * 22).move(q * .145, -.335, 1.035).paint('#ffe36a').use('glow:#ffd23c'), 'core')

# ---- the cup: seven big scales that lie round its foot
LEAF = [2 * pi * (i + .0) / 7 for i in range(7)]
turn = {}


def leaf(t):
    k = np.clip(t.z / .60, 0, 1); e = np.interp(k, *bud(9, .90, .72, .42, .01)[:2]) * .30 - np.abs(t.x)
    t.paint(t.ramp(k, [(0, '#2a0814'), (.35, '#6a1424'), (1, '#a82434')])); t.paint(GOLD1, t.soft(.030 - e, .006)); t.paint('#d8483c', t.soft(.011 - np.abs(t.x), .005) * (k < .72))


for i, a in enumerate(LEAF):
    d = A(sin(a), -cos(a), 0); o = d * .42 + UP * .115
    m.bone(f'leaf{i}', o, o + unit(d + UP * .3) * .4, 'body'); turn[i] = A(-cos(a), -sin(a), 0)
    g = petal(o, unit(d + UP * .95), unit(d * .95 - UP), .60, .60, 24, bud(9, .90, .72, .42, .01), .05, .16, 12, 0, .02); m.add(g.use('stone').surface('smooth').tile('stone', plain=True).brush(leaf), f'leaf{i}')


def fold(deg, out=1., only=None):
    """The scales turn up by so many degrees round their own hinges."""
    P = {}
    for i, ax in turn.items():
        g = deg(i) if callable(deg) else deg
        e = Quaternion(Vector(ax), math.radians(g)).to_euler('XYZ'); P[f'leaf{i}'] = dict(rot=tuple(math.degrees(v) for v in e), scale=out)
    return P


# ---- effects: a bite of fire, shards, embers
HOT = ('#fff4c8', '#ffb23c', '#e0421c')
for i in range(5): fx_drop(m, f'fx_fire{i}', HOT, .62, .15)
for i in range(4): fx_drop(m, f'fx_chip{i}', ('#ff9a70', '#e2483c', '#8e1428'), .30, .10, shape='shard', layers=1)
fx_ring(m, 'fx_ring', HOT, 1.0, .30)
fx_ring(m, 'fx_bite', HOT, .62, .34)

PEEP = 17                                                                    # at rest it holds its lid open a little and looks out
m.stance({**fold(0), 'cap': dict(rot=(-PEEP, 0, 0)), 'core': dict(loc=(0, 0, .05))})
B = lambda y=0, z=0, r=0, s=1., roll=0, yaw=0: dict(loc=(0, y, z), rot=(r, roll, yaw), scale=s)
P = lambda b, cap=0, leaf=0, core=0, s=1.: {'body': b, 'cap': dict(rot=(PEEP - cap, 0, 0)), 'core': dict(loc=(0, 0, core - .05)), **fold(leaf, s)}
m.clip('idle', 96, dense({16: P(B(roll=4), PEEP, 2, .05), 36: P(B(roll=-4), PEEP, 0, .05), 46: P(B(0, 0, 0), 2, 0), 51: P(B(0, 0, 0), 2, 0), 60: P(B(0, .01, -2), 20, 5, .04), 72: P(B(0, .01, -2, yaw=8), 22, 5, .04), 82: P(B(), PEEP, 0, .05)}, 96), loop=True)

ATT, HIT = 62, 27                                                            # it leans back, hops at him, throws its upper half open and snaps shut on him, twice
K = {7: P(B(.10, 0, -10, (1.06, 1.06, .92)), 0, 6), 12: P(B(.18, -.01, -4, (1.26, 1.26, .62), yaw=-24), 0, 18), 14: P(B(.02, .20, -16, (.90, .90, 1.24), yaw=-44), 40, -6, .05), 17: P(B(-.55, .62, -8, (.96, .96, 1.08), yaw=-66), 90, -8, .10), 21: P(B(-1.20, .84, 2, (1.02, 1.02, 1.05), yaw=-74), 112, -16, .12),
     24: P(B(-1.80, .78, 16, 1.12, yaw=-56), 116, -14, .12), HIT: P(B(-2.12, .80, 34, (1.16, 1.16, 1.06), yaw=-44), 84, 0, .10),
     HIT + 3: P(B(-2.16, .74, 46, (1.16, 1.16, .92), yaw=-20), 0, 14), HIT + 6: P(B(-2.02, .88, 24, 1.10, yaw=-34), 74, -8, .06), HIT + 9: P(B(-2.12, .74, 42, (1.12, 1.12, .96), yaw=-18), 0, 12), HIT + 12: P(B(-1.70, .84, 18, 1.02, roll=10), 4, 0),
     HIT + 15: P(B(-1.05, .52, 6, (.98, .98, 1.04)), 16, -6, .03), HIT + 20: P(B(-.45, .0, -4, (1.08, 1.08, .86)), 0, 10), HIT + 25: P(B(-.18, .06, 6), 4, 2), HIT + 30: P(B(-.03, 0, -3), 0, 2)}
fx = {}; HP = A(0, -2.80, 1.05)
show(fx, 'fx_bite', (HIT - 1, .4, to(HP), (80, 0, 0)), (HIT + 3, 1.25, to(HP), (80, 0, 0)), (HIT + 9, 1.55, to(HP), (80, 0, 0)), (HIT + 12, .03, to(HP), (80, 0, 0)))
for i in range(5):
    a = 2 * pi * i / 5 + .3; d = A(cos(a), 0, sin(a)); r = (0, -math.degrees(math.atan2(d[0], d[2])), 0)
    show(fx, f'fx_fire{i}', (HIT, .4, to(HP + d * .2), (-90, r[1], 0)), (HIT + 4, 1.15, to(HP + d * .75), (-90, r[1], 0)), (HIT + 9, .9, to(HP + d * 1.15 + UP * .1), (-90, r[1], 0)), (HIT + 13, .03, to(HP + d * 1.3 + UP * .2), (-90, r[1], 0)))
m.clip('attack', ATT, merged(dense(K, ATT), fx), hit=HIT)

DEF, GA, GB = 62, 12, 46                                                     # it shuts, and the seven scales close over it like a bud; the blow tips it over and it swings back like a tumbler
C_ = 26
SHUT = P(B(0, .02, 0, (1.10, 1.10, 1.0)), 0, C_, 0, (1.75, 1.75, 1.85))
K = {5: P(B(0, -.02, 0, (1.07, 1.07, .86)), 0, -12), GA: SHUT, 26: SHUT, 30: P(B(.34, .10, -48, (1.14, 1.04, .97)), 0, C_ + 3, 0, (1.75, 1.75, 1.85)), 36: P(B(.02, .04, 27, (1.10, 1.10, 1.)), 0, C_, 0, (1.75, 1.75, 1.85)), 41: P(B(.10, .03, -15, (1.10, 1.10, 1.)), 0, C_, 0, (1.75, 1.75, 1.85)), GB: SHUT,
     53: P(B(0, .0, 0, (1.03, 1.03, .96)), 12, -6, .03), 58: P(B(), 0, 3)}
fx = {}
show(fx, 'fx_ring', (GA - 2, .5, to((0, 0, .04))), (GA + 3, 1.15, to((0, 0, .04))), (GA + 9, 1.45, to((0, 0, .04))), (GA + 13, .03, to((0, 0, .04))))
m.clip('defend', DEF, merged(dense(K, DEF), fx), guard=(GA, GB))

SUM = 64                                                                     # it drops out of a nest far above, bounces, rocks, and the crack springs open
K = {0: P(B(0, 3.3, 0, (.90, .90, 1.06), yaw=-300), 0, 24), 8: P(B(0, 2.9, 0, (.90, .90, 1.06), yaw=-200), 0, 24), 16: P(B(0, 0, 0, (1.34, 1.34, .58)), 0, -20), 18: P(B(0, 0, 0, (1.30, 1.30, .64)), 0, -20), 23: P(B(0, .50, -10, (.95, .95, 1.10), yaw=10), 0, 6), 28: P(B(0, 0, 12, (1.10, 1.10, .84)), 0, -6), 32: P(B(0, .03, -9), 0, 4), 36: P(B(-.02, 0, 6, (1.05, 1.05, .90)), 0, 8), 41: P(B(0, .10, -2, (.96, .96, 1.08)), 62, -8, .12), 49: P(B(0, .01, -3), 54, 4, .08),
     55: P(B(0, -.01, 2, (1.04, 1.04, .95)), 0, 6)}
fx = {}
show(fx, 'fx_ring', (16, .7, to((0, 0, .04))), (20, 1.5, to((0, 0, .04))), (27, 2.0, to((0, 0, .04))), (31, .03, to((0, 0, .04))))
for i in range(4):
    a = -.9 + .6 * i; d = A(sin(a), -.35, 0)
    show(fx, f'fx_chip{i}', (16, .5, to(d * .7 + UP * .10), (0, 0, 40 * i)), (20, 1.5, to(d * 1.15 + UP * .75), (140, 0, 40 * i)), (25, 1.4, to(d * 1.55 + UP * .45), (280, 0, 40 * i)), (29, 1.2, to(d * 1.8 + UP * .08), (430, 0, 40 * i)), (35, .03, to(d * 1.8 + UP * .06), (430, 0, 40 * i)))
for i in range(3):
    show(fx, f'fx_fire{i}', (39, .3, to((.26 * (i - 1), -.1, 1.0)), (-90, 0, 0)), (44, .95, to((.32 * (i - 1), -.1, 1.45)), (-90, 0, 0)), (50, .7, to((.36 * (i - 1), -.1, 1.75)), (-90, 0, 0)), (54, .03, to((.36 * (i - 1), -.1, 1.9)), (-90, 0, 0)))
m.clip('summon', SUM, merged(dense(K, SUM), fx))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=66, yaw=26, pitch=12, zoom=1.10), ao=0)
