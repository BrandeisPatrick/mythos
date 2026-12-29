"""Kickstar, the Striker: number 9. One foot on a ball of light; she needs one kick."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('kickstar', 'Kickstar, the Striker', 9, H=2.32, build='f', role='small', attribute='FIRE', level=4, atk=1800, defense=1000, range='ranged',
           lore='Nobody had written down her name on draft day. By the end of the first match, nobody needed to.')
U, P = m.U, m.P
m.hands(left=38, right=38)
m.kit(sleeve=.40, bulk=.55, trousers=66, socks=50, pads=False, hem=.50, band=True)

# ---------------------------------------------------------------- the ball
RB = .165
B0 = A(-.17, -.44, RB)
m.bone('ball', B0, B0 + UP * .2, 'root')
g = ball(RB, 30, 20)
g.p0 = g.v.copy()
m.add(dens(g.rot(14, 20, 0).move(*B0).use('glow:#ffdc90').brush(ball_paint), 1.4), 'ball')
HP = A(0, -6.2, 1.25)
m.bone('fx_comet', (0, 0, 0), (0, 0, .2), 'root')
m.add(ball(.24, 20, 14).use('fx').paint('#fffbe8', alpha=.95), 'fx_comet', fx=True)
for r_, L_, al, c0, c1 in ((.24, 2.6, .8, '#ffe6a8', '#ff8a2a'), (.38, 1.7, .32, '#ffb060', '#d8480e')):
    g = tube([(0, 0, 0), (0, L_ * .4, -.02), (0, L_, -.10)], [r_, r_ * .62, .01], 16, 4)
    k = np.clip(g.v[:, 1] / L_, 0, 1)
    g.col = np.ones((len(g.v), 4)); g.col[:, :3] = mix(c0, c1, k); g.col[:, 3] = al * (1 - k)
    m.add(g.use('fx'), 'fx_comet', fx=True)
m.ring('fx_hit', HP, 1.05); m.flash('fx_flash', HP, 1.4)
m.flash('fx_kick', (-.10, -.66, .34), .75)
m.ring('fx_ward', (0, -1.0, 1.30), 1.05, .20, al=.6)

# ================================================================ moves. Arms of a runner: (point, thumb, palm, elbow)
run = lambda q, f, z=1.12, x=.34: ((q * x, f, z), (0, -.5, 1), (-q, 0, 0), (q * .45, 1, -.25))
out = lambda q, x=.66, y=-.05, z=1.32: ((q * x, y, z), (0, -1, .1), (0, .1, -1), (q * .2, 1, -.3))
hip = lambda q: ((q * .235, -.06, 1.36), (q * .1, .9, .35), (-q, .15, -.1), (q * 1, .55, -.15))
BY, FZ = -.44, RB * 2 - .02                                                   # the sole rests on the ball


def ready(y=0., low=.05, side=3, hx=0., tw=10, head=(0, 0, 0), breathe=0.):
    return m.fig(low, (.045 + hx, .04), 0, 3, side, -8, tw, head, (.15, .10, 16), (-.17, BY + y + .13, -8, FZ, -6), hip(1), ((-.40, -.06, 1.06 + breathe), (0, -1, .1), (1, 0, 0), (-.7, .8, 0)))


READY = ready()
m.stance(READY)
turn = lambda a: (-math.degrees(a / RB), 0, 0)                                  # the ball turns as far as it rolls (a metres towards the rival)
bl = lambda y=0., z=0., x=0., s=1., r=None: {'ball': dict(loc=(x, y, z), scale=s, rot=turn(-y) if r is None else r)}
# she rolls the ball under her sole, and shifts her hips against it
L = 96
m.play('idle', L, {0: READY, 16: ready(-.09, .06, 5, .02, 14), 32: ready(.03, .035, 2, -.01, 6, (0, 0, 8), .02), 48: ready(.08, .07, 5, .02, 12), 62: ready(.05, .04, 3, .0, 8, (-4, 0, -8), .02), 80: ready(-.04, .055, 4, .01, 11), L: READY},
       {0: bl(0), 16: bl(-.09), 32: bl(.03), 48: bl(.08), 62: bl(.05), 80: bl(-.04), L: bl(0)}, loop=True)

# the free kick: back, two strides, the standing foot beside the ball, the whip of the leg, and the follow-through carries her off the ground
K0, H, L = 35, 45, 116
BACK1 = m.fig(.06, (.02, .42), 0, 6, -2, 4, -6, (2, 0, 0), (.14, .20, 8, 0, 16), (-.17, .72, -10), run(1, -.18), run(-1, .10))
BACK2 = m.fig(.10, (.04, .86), 0, 10, 0, 10, 4, (4, 0, 0), (.16, 1.12, 14), (-.15, .66, -8), run(1, .06), run(-1, -.16))
SET = m.fig(.16, (.05, .92), 0, 18, 0, 14, 10, (0, 0, 0), (.17, 1.16, 16, 0, 22), (-.13, .56, -6), run(1, -.24, 1.16), run(-1, .16))
STRIDE = m.fig(.10, (.03, .42), .02, 14, 0, -16, 20, (0, 0, 0), (.13, .74, 6, .22, 58), (-.13, .20, -6, 0, 10), run(1, -.34, 1.26), run(-1, .26))
COCK = m.fig(.12, (.09, -.12), 0, -9, 9, -34, 44, (6, 0, 0), (.17, -.40, 6), (-.30, .52, -30, .52, 78), out(1, .56, -.40, 1.52), out(-1, .50, .34, 1.30))
HITB = m.fig(.13, (.08, -.26), 0, 6, 10, 4, 8, (12, 0, 0), (.17, -.40, 6, 0, 8), (-.13, -.56, -14, .13, 34), out(1, .62, .06, 1.42), out(-1, .56, -.18, 1.34))
THRU = m.fig(-.01, (.05, -.46), .06, -24, 6, 26, -34, (6, 0, 0), (.15, -.44, 4, .05, 40), (.04, -1.46, 10, 1.02, -24), out(1, .52, .36, 1.32), out(-1, .40, -.52, 1.50))
DOWN = m.fig(.18, (.0, -.72), 0, 14, 0, 10, -14, (0, 0, 0), (.16, -.42, 8, .06, 34), (-.10, -1.00, -6), run(1, .06, 1.10), run(-1, -.26, 1.18))
LOOK = m.fig(.05, (.02, -.62), 0, 4, 0, 0, 0, (-4, 0, 0), (.17, -.52, 10), (-.15, -.72, -8), run(1, -.12, 1.10), run(-1, -.10, 1.10))
HOME = m.fig(.05, (.03, -.20), 0, 5, 0, 4, -4, (6, 0, 0), (.16, -.10, 10, .06, 10), (-.16, -.26, -8), run(1, -.10), run(-1, -.04))
TRAP = m.fig(.07, (.05, .04), 0, 5, 3, -6, 8, (16, 0, 0), (.15, .10, 16), (-.17, BY + .10, -8, FZ + .16, -14), out(1, .46, -.10, 1.20), out(-1, .48, -.06, 1.18))
m.play('attack', L, {8: BACK1, 15: BACK2, 20: SET, 26: STRIDE, 31: COCK, K0: HITB, 40: THRU, 44: THRU, 51: DOWN, 62: LOOK, 74: LOOK, 86: HOME, 98: TRAP, 104: ready(0, .07), L: READY},
       merge({0: bl(), K0 - 1: bl(), K0: bl(-.10, .06), K0 + 1: bl(-.12, .06, s=HIDDEN), 84: bl(0, 2.4, s=HIDDEN, r=(0, 0, 0)), 85: bl(0, 2.3, r=(0, 0, 0)), 94: bl(0, 0, r=(-160, 0, 0)), 98: bl(0, .16, r=(-220, 0, 0)), 102: bl(0, 0, r=(-300, 0, 0)), L: bl(0, r=(-360, 0, 0))},
             S('fx_kick', (K0, .3), (K0 + 3, 1.1), (K0 + 8, .05)),
             S('fx_comet', (K0, .75, (-.12, -.72, .30)), (K0 + 4, 1.0, (.10, -2.9, 1.30)), (H, 1.35, tuple(HP)), (H + 2, .1, tuple(HP))),
             S('fx_hit', (H, .3), (H + 7, 1.25), (H + 13, 1.55)), S('fx_flash', (H, .3), (H + 3, 1.15), (H + 9, .9), (H + 12, .05))), hit=H)

# the block: she flicks the ball up and sets her shoulder behind it; it spins before her like a shield
L = 70
FLICK = m.fig(.08, (.06, .06), 0, 0, 5, -10, 14, (10, 0, 0), (.15, .10, 14), (-.16, -.62, -6, .46, -30), out(1, .50, -.12, 1.28), out(-1, .46, .06, 1.16))
arm = lambda q, z: ((q * .10, -.42, z), (q * -.2, 0, 1), (0, .9, .1), (q * 1, -.2, -.6))
BLOCK = lambda d=0.: m.fig(.24, (.02, .10 + d), 0, 17, 2, 34, -14, (6, 0, 0), (.24, -.36 + 0 * d, 4), (-.26, .52, -46, 0, 12), ((.16, -.44 + d * .5, 1.46), (-.3, .1, 1), (-.2, .95, 0), (1, -.3, -.7)), ((-.12, -.42 + d * .5, 1.24), (.3, .1, 1), (.2, .95, 0), (-1, -.1, -.6)))
m.play('defend', L, {6: FLICK, 14: BLOCK(), 27: BLOCK(), 30: BLOCK(.07), 37: BLOCK(), 48: BLOCK(), 60: TRAP, 64: ready(0, .07), L: READY},
       merge({0: bl(), 5: bl(-.02, .10), 13: bl(-.55, 1.12, .17, 1.35, (-300, 0, 0)), 30: bl(-.50, 1.12, .17, 1.6, (-1200, 0, 0)), 48: bl(-.55, 1.12, .17, 1.35, (-2100, 0, 0)), 57: bl(0, .22, 0, 1, (-2380, 0, 0)), 62: bl(0, 0, 0, 1, (-2480, 0, 0)), L: bl(0, 0, 0, 1, (-2520, 0, 0))},
             S('fx_ward', (11, .2), (17, 1.05), (20, 1), (47, 1.), (53, .1))), guard=(13, 48))
m.kneel(keys={0: bl(), 8: bl(-.10, 0), 24: bl(-.75, 0, .10), 66: bl(-.95, 0, .14)})
# summon: first only the ball, down out of the sky, three bounces on her place; she comes running and puts her sole on it as it comes down for the last time
E, T_ = 68, 34
hops = [(0, .42, 5.2), (11, .30, 0.), (22, .14, 0.), (30, .04, 0.), (T_, 0., 0.)]            # frame, place, height
fly_ = {}
for f in range(0, T_ + 1):
    if f <= 11:
        y, z = .42 - .12 * f / 11, 5.2 * (1 - (f / 11) ** 2)
    else:
        a, b, top = next((a, b, h) for a, b, h in ((hops[1], hops[2], 1.45), (hops[2], hops[3], .62), (hops[3], hops[4], .16)) if a[0] <= f <= b[0])
        u = (f - a[0]) / (b[0] - a[0]); y, z = a[1] + (b[1] - a[1]) * u, 4 * top * u * (1 - u)
    fly_[f] = bl(y, z)
OVER = m.fig(.05, (.06, .16), 0, 2, 5, -6, 10, (16, 0, 0), (.15, .18, 14), (-.17, BY + .16, -8, FZ + .30, -14), out(1, .54, -.06, 1.26), out(-1, .54, -.04, 1.22))
def eyes_(p, nod, side=0.):                                                    # head, neck and shoulders go with the ball
    q = dict(p); add = lambda b, k: tuple(x + y for x, y in zip(p[b], (nod * k, side * k, 0)))
    q['head'], q['neck'], q['chest'] = add('head', .55), add('neck', .45), add('chest', .22); return q


HOP_ = m.fig(-.01, (.05, .34), .20, 4, 3, 0, 4, (14, 0, 0), (.16, .34, 14, .22, 34), (-.16, .02, -8, .34, 10), out(1, .66, -.08, 1.62), out(-1, .64, -.10, 1.58))
HALT = m.fig(.16, (.05, .58), 0, -6, 2, 10, -10, (12, 0, 0), (.15, .16, 12, 0, -14), (-.15, .92, -8, 0, 20), out(1, .50, -.10, 1.20), out(-1, .46, -.20, 1.24))
m.play('summon', E, {0: eyes_(m.stride(2.15, 1, .10, 14, .8), -34), 6: eyes_(m.drive(1.90, 1, .05, 12, .8, .05), -26), 11: eyes_(m.stride(1.62, -1, .14, 16, .8), 26), 16: eyes_(m.drive(1.22, -1, .05, 6, .8, .05), -16), 21: eyes_(m.stride(.86, 1, .16, 18, .7), 30), 25: eyes_(HALT, -4), 29: HOP_, 32: eyes_(OVER, 16), T_ + 1: eyes_(TRAP, 14, 4),
                     T_ + 3: ready(0, .10, 5, .02, 14),
                     42: ready(.20, .09, 6, .0, 16), 45: m.fig(.09, (.06, .10), 0, 3, 4, -8, 12, (16, 0, 0), (.15, .10, 14), (-.17, BY - .02, -8, .02, -6), out(1, .52, -.06, 1.22), out(-1, .50, -.06, 1.20)),
                     49: m.fig(.03, (.06, .10), 0, -7, 5, -10, 14, (12, 0, 0), (.15, .10, 14), (-.17, BY - .06, -8, .42, -10), out(1, .62, -.02, 1.42), out(-1, .60, .0, 1.40)), 57: OVER, 60: TRAP, 63: ready(0, .10, 4, .01, 12), E: READY},
       # she draws the ball back, lifts it with her instep, and sets her sole on it again
       {**fly_, 37: bl(0), 42: bl(.22), 45: bl(.08, .04), 47: bl(.0, .30), 50: bl(-.03, .72), 53: bl(-.03, .90), 56: bl(-.02, .70), 60: bl(0, .0), 63: bl(0), E: bl(0)}, step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=0.96, shift=(0.018, -0.008)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
