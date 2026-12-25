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
HP = A(0, -2.95, 1.35)
m.ring('fx_hit', HP, 1.15); m.flash('fx_flash', HP, 1.4)
m.ring('fx_ward', (0, -.85, 2.0), 1.25, .22, al=.6)
g = crescent(1.55, -20, 100, .34, (WARM_L, '#ffb050', '#d8480e'), 40, .8)
m.bone('fx_arc', (0, -1.7, 1.9), (0, -1.7, 2.2), 'root')
m.add(g.rot(0, -90, 0).move(-.12, -1.55, 1.7), 'fx_arc', fx=True)
m.tunnel()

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
GET = fig(.12, (.02, .10), 0, 10, 2, -20, -10, (0, 0, 0), (.16, -.12, 10), (-.20, .30, -24, 0, 10), arm(1, -.30, 1.22), ((-.40, -.30, 1.40), (0, -.4, 1), (.8, -.2, .5), (-.8, .8, -.3)))
low_ball = ((-.40, -.22, 1.20), (.2, -.6, .8), (1, -.1, .2), (-.8, .8, -.3))
S1 = fig(.13, (.0, -.38), 0, 18, 0, -12, 24, (0, 0, 0), (.12, -.84, 4, 0, -10), (-.12, .22, -6, .06, 58), arm(1, .22, 1.18), low_ball)
S2 = fig(.16, (.0, -1.02), 0, 14, 0, 10, -14, (0, 0, 0), (.12, -.62, 4, .10, 60), (-.12, -1.36, -4, 0, -8), arm(1, -.36, 1.30), ((-.36, -.20, 1.30), (.2, -.6, .8), (1, -.1, .2), (-.8, .8, -.3)))
RISE = fig(-.03, (.0, -1.42), .42, -4, 0, -10, -10, (0, 0, 0), (.13, -1.58, 4, .86, 30), (-.14, -1.10, -6, .36, 66), arm(1, -.44, 1.86, .30), ((-.34, -.06, 2.50), (.8, -.6, .1), (.1, -.7, .4), (-1, .1, .1)))
TOP = fig(-.03, (.0, -1.66), .72, -14, 0, -22, -20, (0, 0, 0), (.15, -1.72, 4, 1.10, 40), (-.16, -1.30, -6, .52, 74), arm(1, -.40, 1.80, .36), ((-.36, .16, 2.60), (.8, -.6, .1), (.1, -.5, .6), (-1, .1, .1)))
SLAM = fig(.02, (.0, -1.86), .46, 34, 0, 16, 18, (-6, 0, 0), (.16, -1.76, 6, .50, 50), (-.16, -1.66, -6, .56, 66), arm(1, .20, 1.36, .46), ((-.10, -.80, 1.52), (.9, -.1, .3), (0, -.35, -.95), (-.9, -.1, .4)))
LAND = fig(.42, (.0, -1.92), 0, 36, 0, 10, 10, (-4, 0, 0), (.24, -2.0, 12), (-.24, -1.80, -14, 0, 14), arm(1, .10, 1.00, .46), ((-.14, -.66, .92), (.9, -.1, .1), (0, -.3, -.95), (-.9, .1, .4)))
TALL = fig(.05, (.0, -1.86), 0, 2, 0, 0, 0, (0, 0, 0), (.20, -1.98, 12), (-.20, -1.80, -14), arm(1, -.10, 1.10), ((-.38, -.40, 1.50), (.4, .5, .6), (.1, -.2, 1), (-.8, .8, -.3)))
CATCH = ((-.40, -.34, 1.62), (1, 0, .05), (0, -.6, .6), (-1, .4, -.3))
back = {f: p for f, p in m.retreat(-1.82 * K, 60, 94, low=.07 * K, lean=5, step=.60, arms=lambda i: dict(hl=kk(arm(1, -.10, 1.14)), hr=kk(CATCH))).items()}
out_ = {H: tuple(HP + A(0, 0, .1)), 39: (0, -3.0, RB), 46: (-.15, -2.75, 1.75), 53: (-.30, -2.60, 2.25), 60: (-.45, -2.55, 1.95)}
m.play('attack', L, {8: GET, 15: S1, 22: S2, 28: RISE, 32: TOP, H: SLAM, 42: LAND, 47: LAND, 57: TALL, **back, L: READY},
       merge(S('fx_arc', (31, (1, .7, .7)), (35, 1), (41, (1, 1.08, 1.08))), S('fx_hit', (H, .3), (H + 7, 1.25), (H + 13, 1.55)), S('fx_flash', (H - 1, .3), (H + 2, 1.15), (H + 8, .9), (H + 11, .05))),
       hand_ball([(0, 1), (7, 0), (88, 0), (98, 1)], 22.5, out_), hit=H)
# the block: off the ground, both hands above everything; the ball turns between them
L = 66
WALL = lambda up, low=-.02, x=0.: fig(low, (x, .0), up, 2, 0, 0, 0, (0, 0, 0), (.22, -.06, 10, up, 34 if up else 0), (-.22, .08, -10, up, 34 if up else 0), ((.42, -.32, 2.40), (-1, 0, .1), (0, -1, 0), (1, .2, -.2)), ((-.42, -.32, 2.40), (1, 0, .1), (0, -1, 0), (-1, .2, -.2)))
CR = fig(.24, (0, .02), 0, 20, 0, 0, 0, (0, 0, 0), (.24, -.06, 12), (-.24, .10, -14), arm(1, -.10, 1.16, .44), arm(-1, -.10, 1.16, .44))
m.play('defend', L, {6: CR, 13: WALL(.40), 17: WALL(.42), 24: WALL(0, .10), 34: WALL(0, .06, .05), 46: WALL(0, .07), 57: ready(.08), L: READY}, S('fx_ward', (10, .2), (16, 1.05), (19, 1.), (46, 1.), (52, .1)), UP_, guard=(12, 46))
m.kneel(live=hand_ball([(0, 1), (8, 0)], 9, {0: (-.62, -.30, 1.9), 12: (-.78, -.42, RB), 18: (-.86, -.50, RB + .34), 24: (-.92, -.56, RB), 40: (-1.0, -.62, RB), 90: (-1.0, -.62, RB)}, 8))        # it slips from his hand, bounces once and lies still
# he has to bow under the tunnel; then he stands up, and up
carry = ((-.36, -.20, 1.16), (.2, -.6, .8), (1, -.1, .2), (-.8, .8, -.3))
m.walk_on(READY, 92, 3.0, hands=lambda q, c: dict(hr=kk(carry)), live=hand_ball([(0, 0), (60, 0), (72, 1)]), own={8: fig(.10, (0, .02), 0, 14, 0, 0, 0, (0, 0, 0), (.18, -.06, 12), (-.18, .12, -14), arm(1, -.10, 1.10), carry), 18: fig(.05, (0, .02), 0, 4, 0, -4, 0, (0, 0, 0), (.17, -.10, 12), (-.18, .14, -16), arm(1, -.10, 1.12), ((-.40, -.34, 1.70), (1, 0, .05), (0, -.6, .6), (-1, .4, -.3))), 30: ready(.02, z=.02)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=0.94, shift=(0.012, -0.002)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
