"""Skyhook, the Centre: number 5. Taller than the door of the changing room; the ball turns on his fingertips, out of everybody's reach."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('skyhook', 'Skyhook, the Centre', 5, H=2.98, build=dict(mix=.95, wide=.90, legs=1.14, jaw=.4, heads=8.7, arm=1.13), role='medium', attribute='WIND', level=6, atk=2400, defense=1700, range='melee', reach=3.2,
           lore='The basket was hung higher, twice. After the third game they gave up and left it where it was.')
U, P = m.U, m.P
K = m.H / 2.45                                                                 # all points below are for 2.45 m
m.hands(left=20, right=14)
m.kit(sleeve=.22, bulk=.25, trousers=58, socks=40, pads=True, shins=False, caps=False, hem=.22, band=True)

ga, ax_, pn = (A(*v) for v in m.grip[-1])
wr = P['wrist'] * A(-1, 1, 1)
tip = max((v for v in m.V[list(m.sets[10])]), key=lambda v: np.linalg.norm(v - wr))
ZH = unit(tip - wr)                                                            # from the wrist to the fingertips
RB = .165 * K
m.bone('ball', (0, 0, 0), (0, 0, .2), 'root')
g = ball(RB, 24, 16); g.p0 = g.v.copy()
m.add(g.use('glow:#ffdc90').brush(ball_paint), 'ball')
TIP, PALM = tip + ZH * RB * .93, ga + pn * RB * .98


def hand_ball(tips, spin=22.5, path=None, soft=0):
    """live(): on the fingertips (1) or in the palm (0), as tips = [(frame, 0..1)] say; path = {frame: point} takes it out of the hand."""
    fr, va = zip(*tips)

    def live(a, f):
        u = float(np.interp(f, fr, va))
        p = a.at('hand.R', TIP * u + PALM * (1 - u))
        if path:
            ks = sorted(path)
            if ks[0] <= f <= ks[-1]:
                q = Vector([float(np.interp(f, ks, [path[k][i] for k in ks])) for i in range(3)])
                p = p.lerp(q, float(min(1, (ks[-1] - f) / 6, (f - ks[0]) / soft if soft else 1)))
        a.put('ball', p, quat((0, 0, f * spin)), None)
    return live


UP_ = hand_ball([(0, 1)])
HP = A(0, -3.15, 1.75)
m.flash('fx_flash', HP, 1.4)
m.ring('fx_ward', (0, -.85, 2.0), 1.25, .22, al=.6)
m.swoosh('fx_arc', 105, .50, up=False, cols=('#ffc060', '#ff7a18', '#c83a08'))                                           # the way of the dunk, it follows the hand

# ================================================================ moves
kk = lambda h: (tuple(A(*h[0]) * K), *h[1:])
hipL = ((.235, -.07, 1.53), (.1, .9, .35), (-1, .15, -.1), (1, .55, -.15))
HIGH = ((-.30, -.08, 2.78), (1, 0, .05), (0, -1, .05), (-1, .1, -.2))           # the arm straight up, the ball on top of it


def fig(low, at=(0, 0), up=0., lean=4, side=0, turn=0, twist=0, head=(0, 0, 0), L=(.2, 0), R=(-.2, 0), hl=hipL, hr=HIGH):
    s_ = lambda f: (f[0] * K, f[1] * K, *f[2:])
    return m.fig(low * K, tuple(A(*at) * K), up, lean, side, turn, twist, head, s_(L), s_(R), kk(hl), kk(hr))


def ready(low=.035, hx=0., side=4, tw=8, head=(-7, 0, 6), z=0., x=0., hl=hipL):
    return fig(low, (.045 + hx, 0), 0, 0, side, -10, tw, head, (.15, -.14, 14), (-.19, .16, -20), hl, ((-.30 + x, -.08, 2.78 + z), *HIGH[1:]))


READY = ready()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 16: ready(.05, .02, 6, 10, x=.03, z=-.03), 32: ready(.03, .0, 3, 6, (0, 0, 0), z=.01), 50: ready(.09, -.07, -3, 2, (0, 0, -8), z=-.09, x=-.05), 60: ready(.075, -.06, -2, 3, (-10, 0, 6), z=-.06, x=-.04), 78: ready(.04, .02, 5, 9, z=0.), L: READY}, None, UP_, loop=True)

# the dunk: ball down into the palm, three long strides, up, and down with it
arm = lambda q, y, z, x=.34: ((q * x, y, z), (0, -.35, 1), (-q, 0, 0), (q * .5, 1, -.2))
H, L = 36, 104
low_ball = lambda y=-.30, z=1.16: ((-.40, y, z), (.2, -.9, .1), (.25, .0, -1), (-.8, .8, -.3))      # the palm looks down, the ball jumps under it
CATCH = ((-.38, -.46, 1.70), (1, 0, .05), (0, -.6, .6), (-1, .4, -.3))
GET = fig(.12, (.02, -.02), 0, 12, 2, -14, -6, (0, 0, 0), (.14, -.44, 8, 0, -6), (-.18, .34, -16, 0, 34), arm(1, .10, 1.20), low_ball())
S1 = fig(.10, (.0, -.52), 0, 16, 0, 8, -10, (0, 0, 0), (.12, -.18, 4, .06, 50), (-.12, -.92, -6, .0, -8), arm(1, -.34, 1.26), low_ball(-.34, 1.12))
S2 = fig(.22, (.0, -1.06), 0, 18, 0, -8, 14, (0, 0, 0), (.12, -1.36, 4, 0, -4), (-.12, -.72, -6, .12, 58), arm(1, .16, 1.16), low_ball(-.36, 1.22))
RISE = fig(-.03, (.0, -1.50), .40, 0, 0, -8, -8, (-6, 0, 0), (.13, -1.34, 4, .34, 62), (-.14, -1.62, -6, .92, 24), arm(1, -.42, 1.80, .32), ((-.32, -.20, 2.90), (1, 0, .1), (0, -.8, .5), (-1, .3, -.1)))
TOP = lambda up=.74, y=-1.76: fig(-.03, (.0, y), up, -12, 0, -14, -14, (-10, 0, 0), (.15, y + .02, 4, up + .02, 66), (-.16, y - .14, -6, up + .52, 30), arm(1, -.44, 2.05, .40), ((-.26, .06, 3.34), (1, 0, .05), (0, -.75, .65), (-1, .3, .1)))      # the arm straight over the head
WHIP = fig(-.02, (.0, -1.90), .68, 14, 0, 0, 4, (-6, 0, 0), (.15, -1.80, 4, .66, 66), (-.16, -1.86, -6, .96, 46), arm(1, -.10, 1.70, .44), ((-.18, -.62, 2.92), (1, 0, .05), (0, -1, -.1), (-1, .2, .1)))
SLAM = fig(.02, (.0, -2.00), .46, 42, 0, 14, 18, (-10, 0, 0), (.16, -1.86, 6, .46, 56), (-.16, -1.84, -6, .60, 62), arm(1, .24, 1.40, .46), ((-.10, -.86, 1.84), (.95, 0, .2), (0, -.45, -.9), (-.9, .1, .3)))
LAND = fig(.42, (.0, -2.06), 0, 38, 0, 10, 10, (-6, 0, 0), (.40, -2.12, 16), (-.40, -1.94, -18, 0, 10), arm(1, .12, 1.02, .52), ((-.16, -.62, .86), (.9, -.1, .1), (0, -.3, -.95), (-.9, .1, .4)))
LOOK = fig(.12, (.0, -2.00), 0, 4, 0, 0, 0, (-14, 0, 0), (.32, -2.10, 14), (-.32, -1.94, -16), arm(1, -.10, 1.10), ((-.36, -.40, 1.86), (1, 0, .05), (0, -.6, .6), (-1, .4, -.3)))
back = {f: p for f, p in m.retreat(-1.96 * K, 60, 95, low=.07 * K, lean=7, step=.60, arms=lambda i: dict(hl=kk(arm(1, -.10, 1.14)), hr=kk(low_ball(-.34, 1.20)))).items()}
FLY_ = {36: tuple(HP + A(0, .12, .12)), 38: (-.05, -3.0, 2.15), 41: (-.14, -2.92, 2.75), 45: (-.26, -2.84, 3.12), 49: (-.36, -2.78, 2.85), 53: (-.44, -2.76, 2.25), 56: (-.46, -2.76, 2.0)}
sickle = m.swings('fx_arc', -1, [(32, .2), (34, 1), (39, 1), (42, .5), (43, .1)], PALM)


def dunk(a, f):
    """Where the ball is: twice on the floor, in the palm, on him, high up, back in the hand, and dribbling home."""
    up = lambda u: a.at('hand.R', TIP * u + PALM * (1 - u)); p = up(float(np.interp(f, [0, 3, 95, 103], [1, 0, 0, 1])))
    for t0, t1 in ((3, 9), (9, 15), (61, 70), (70, 79), (79, 88)):
        if t0 < f < t1:
            u = (f - t0) / (t1 - t0); k = 1 - (1 - min(2 * u, 2 - 2 * u)) ** 1.0; k = k ** 1.5; p = Vector((p.x, p.y - .06 * k, p.z + (RB - p.z) * k))
    ks = sorted(FLY_)
    if ks[0] <= f <= ks[-1]:
        q = Vector([float(np.interp(f, ks, [FLY_[k][i] for k in ks])) for i in range(3)]); w = float(smoothstep(f, 51, 56)) if f > 45 else 1 - min(1, (f - 35) / 2); p = q.lerp(p, w)
    a.put('ball', p, quat((0 if f < 36 else -(f - 36) * 24 * (f < 57), 0, f * 22.5)), None); sickle(a, f)


m.play('attack', L, {4: GET, 9: S1, 15: S2, 21: RISE, 25: TOP(), 31: TOP(.76, -1.80), 34: WHIP, H: SLAM, 41: LAND, 44: LAND, 51: LOOK, 57: fig(.08, (.0, -1.98), 0, 6, 0, 0, 0, (0, 0, 0), (.24, -2.08, 12), (-.24, -1.90, -14), arm(1, -.10, 1.10), CATCH), **back, L: READY},
       S('fx_flash', (H - 1, .3), (H + 2, 1.15), (H + 8, .9), (H + 11, .05)), dunk, hit=H, step=1)
# the block: off the ground, both hands above everything; the ball turns between them
L = 66
WALL = lambda up, low=-.02, x=0.: fig(low, (x, .0), up, 2, 0, 0, 0, (0, 0, 0), (.22, -.06, 10, up, 34 if up else 0), (-.22, .08, -10, up, 34 if up else 0), ((.42, -.32, 2.40), (-1, 0, .1), (0, -1, 0), (1, .2, -.2)), ((-.42, -.32, 2.40), (1, 0, .1), (0, -1, 0), (-1, .2, -.2)))
CR = fig(.24, (0, .02), 0, 20, 0, 0, 0, (0, 0, 0), (.24, -.06, 12), (-.24, .10, -14), arm(1, -.10, 1.16, .44), arm(-1, -.10, 1.16, .44))
m.play('defend', L, {6: CR, 13: WALL(.40), 17: WALL(.42), 24: WALL(0, .10), 34: WALL(0, .06, .05), 46: WALL(0, .07), 57: ready(.08), L: READY}, S('fx_ward', (10, .2), (16, 1.05), (19, 1.), (46, 1.), (52, .1)), UP_, guard=(12, 46))
m.kneel(live=hand_ball([(0, 1), (8, 0)], 9, {0: (-.62, -.30, 1.9), 12: (-.78, -.42, RB), 18: (-.86, -.50, RB + .34), 24: (-.92, -.56, RB), 40: (-1.0, -.62, RB), 90: (-1.0, -.62, RB)}, 8))        # it slips from his hand, bounces once and lies still
# summon: a leap out of the depth, he pedals through the air with the ball over his head, brings it down with a straight arm, lands behind it, and it jumps back up to his finger and spins
E = 63
air_ = lambda y, up, q, lean=0, arm_=0.: fig(-.02, (0, y), up, lean, 0, q * 8, -q * 14, (-8, 0, 0), (.14, y + (-.42 if q > 0 else .46), 4, up + (.52 if q > 0 else .02), 10 if q > 0 else 70), (-.14, y + (.46 if q > 0 else -.42), -4, up + (.02 if q > 0 else .52), 70 if q > 0 else 10),
                                          arm(1, -.40 if q < 0 else .10, 1.50 + up, .40), ((-.28, -.14 + arm_, 2.60 + up), (1, 0, .1), (0, -.8, .5), (-1, .3, -.1)))
down_ = fig(.02, (0, .04), .34, 38, 0, 12, 16, (-10, 0, 0), (.18, .20, 6, .34, 50), (-.18, .02, -6, .46, 40), arm(1, .24, 1.30, .46), ((-.12, -.80, 1.54), (.95, 0, .2), (0, -.45, -.9), (-.9, .1, .3)))
sat_ = fig(.42, (0, 0), 0, 34, 0, 8, 8, (-14, 0, 0), (.36, -.10, 16), (-.36, .14, -18, 0, 10), arm(1, .12, 1.02, .52), ((-.24, -.60, .92), (.9, -.1, .1), (0, -.3, -.95), (-.9, .1, .4)))
DROP_, UP0 = 25, 47
bounce = {DROP_ - 3: (-.12, -.80, 1.5), DROP_: (-.20, -.86, RB)}
for f in range(DROP_ + 2, UP0 + 1, 2):
    u = (f - DROP_) / (UP0 - DROP_); bounce[f] = (-.20 - .16 * u, -.86 + .78 * u, RB + (2.80 * K - RB) * u + 4 * 1.05 * u * (1 - u))
bounce[UP0 + 4] = (-.36, -.08, 2.80 * K)
m.play('summon', E, {0: air_(1.75, .05, 1, 16), 5: air_(1.38, .50, -1, 10), 10: air_(.95, .84, 1, 4), 15: air_(.52, .92, -1, -6, .10), 20: air_(.18, .70, 1, -14, .24), 24: down_, 27: sat_, 31: sat_, 39: fig(.10, (.02, 0), 0, 2, 2, -4, 2, (-22, 0, 4), (.20, -.12, 12), (-.22, .15, -18), arm(1, -.10, 1.10), ((-.38, -.34, 2.05), (1, 0, .05), (0, -.6, .6), (-1, .4, -.3))),
                     UP0: ready(.03, z=.05), 53: ready(.075, z=-.05), E: READY}, None, hand_ball([(0, 0), (UP0 - 6, 0), (UP0 - 2, 1), (E, 1)], 360 * 4 / E, bounce, 3), step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=0.94, shift=(0.012, -0.002)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
