"""Farthrow, the Quarterback: number 8. Shoulders like a gate, the arm drawn back; the ball is on its way before the others have seen the gap."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('farthrow', 'Farthrow, the Quarterback', 8, H=2.62, build='big', role='medium', attribute='WATER', level=6, atk=2200, defense=1900, range='ranged',
           lore='Calls the play, takes three steps back, and lets go. The one who is meant to catch it is still running, and will be there.')
U, P = m.U, m.P
K = m.H / 2.45                                                                 # all points below are for 2.45 m
m.hands(left=95, right=62)
m.kit(sleeve=.36, bulk=1.5, trousers=41, caps=False, hem=.36, band=True)

# ---------------------------------------------------------------- the shoulder pads: two great shells and a yoke of plates over breast and back, laced in front
sh = P['shoulder']


for i, (dx, dz, r, tl, lap) in enumerate((((.125, -.035, (.225, .235, .170), 34, 1.62), (.045, .055, (.255, .270, .165), 17, 1.52)))):
    g = dome((sh[0] + dx * K, sh[1] + .0, sh[2] + dz * K), np.array(r) * K, tl, lap)
    m.add(dens(g.paint('#ffffff').use('bone').surface('smooth').brush(plate), 1.), 'chest', mirror=True)

# ---------------------------------------------------------------- the ball: an egg of light with laces
O = A(*m.grip[-1][0])
m.bone('ball', (0, 0, 0), (0, 0, .2), 'root')
RB = .125 * K
prof = [(RB * cos(a) ** 1.25 if abs(a) < 1.56 else 0, RB * 1.85 * sin(a)) for a in np.linspace(-pi / 2, pi / 2, 17)]


def egg(t):
    z, a = t.wz / RB, np.arctan2(t.wx, -t.wy)
    t.paint(t.ramp(np.abs(z), [(0, '#ffe2a0'), (1.0, '#ffb450'), (1.6, '#ff8a2a')]))
    t.paint('#fffaf0', t.soft((.10 - np.abs(np.abs(z) - 1.17)) * .1))
    t.paint('#7a3208', t.soft((.035 - np.abs(np.abs(z) - 1.28)) * .1) + t.soft((.035 - np.abs(np.abs(z) - 1.06)) * .1))
    q = np.abs(((a / (2 * pi) * 4) + .5) % 1 - .5) / 4 * 2 * pi
    t.paint('#7a3208', t.soft((.03 - q) * .1))
    t.paint('#fffaf0', t.soft((.05 - np.abs(a)) * .1) * (np.abs(z) < .62) + t.soft((.20 - np.abs(a)) * .1) * (np.abs((z / .26) % 1 - .5) < .16) * (np.abs(z) < .62))


g = lathe(prof, 20, 2, 180)
m.add(g.use('glow:#ffdc90').brush(egg), 'ball')
ball_, back_ = m.held('ball', -1, .055), m.held('ball', -1, .055, drop=(96,))
HP = A(0, -6.2, 1.25)
m.comet(r=.22, L=3.0)
m.ring('fx_hit', HP, 1.1); m.flash('fx_flash', HP, 1.45); m.flash('fx_go', A(-.30, -.55, 2.10) * K, .6)
m.ring('fx_ward', (0, -1.10, 1.45), 1.2, .2, al=.6)
m.tunnel()

# ================================================================ moves
point = ((.44, -.62, 1.62), (0, .25, 1), (-1, 0, 0), (.8, .5, -.5))             # the free hand shows the way
BACK = ((-.52, .20, 2.02), (.85, -.45, .25), (-.15, -.35, 1.), (-1, .4, -.35))
kk = lambda h: ((tuple(A(*h[0]) * K), *h[1:]))


def fig(low, at=(0, 0), up=0., lean=6, side=0, turn=0, twist=0, head=(0, 0, 0), L=(.2, 0), R=(-.2, 0), hl=point, hr=BACK):
    s_ = lambda f: (f[0] * K, f[1] * K, *f[2:])
    return m.fig(low * K, tuple(A(*at) * K), up, lean, side, turn, twist, head, s_(L), s_(R), kk(hl), kk(hr))


def ready(low=.12, hx=0., y=.10, side=-3, tw=-20, hl=point, hr=BACK, head=(0, 0, 0), lean=2, turn=-26):
    return fig(low, (hx, y), 0, lean, side, turn, tw, head, (.24, -.34, 4), (-.26, .40, -52, 0, 0), hl, hr)


READY = ready()
m.stance(READY)
mv = lambda h, dx=0, dy=0, dz=0: ((h[0][0] + dx, h[0][1] + dy, h[0][2] + dz), *h[1:])
L = 100                                                                       # small steps on the spot, the ball pumps once, he reads the field
m.play('idle', L, {0: READY, 12: ready(.16, .02, .12, hr=mv(BACK, 0, .02, -.03)), 24: ready(.10, -.02, .10, -2, -22, mv(point, 0, 0, .04)), 40: ready(.14, .05, .05, 1, -8, mv(point, -.03, -.05, .02), mv(BACK, .06, -.22, .06), lean=5), 50: ready(.13, .03, .10, -2, -24, hr=mv(BACK, -.02, .04, 0)),
                   68: ready(.11, -.02, .12, -3, -20, mv(point, .08, .06, -.06), head=(0, 0, 13)), 84: ready(.15, .0, .10, -3, -22, head=(0, 0, -10)), L: READY}, None, ball_, loop=True)

K0, H, L = 33, 45, 112
two = lambda dy=0, dz=0: (((.10, -.46 + dy, 1.56 + dz), (0, .2, 1), (-1, -.1, 0), (.9, .2, -.6)), ((-.10, -.42 + dy, 1.56 + dz), (0, .2, 1), (1, -.1, 0), (-.9, .2, -.6)))
D1 = fig(.10, (-.02, .42), 0, 4, 0, -34, -10, (0, 0, 0), (.14, .16, -20, 0, 24), (-.20, .74, -50), *two())
D2 = fig(.16, (-.02, .74), 0, 2, 0, -44, -14, (0, 0, 0), (.24, .52, -20, .08, 20), (-.22, 1.06, -64), *two(.02, .06))
LOAD = fig(.22, (-.06, .80), 0, -6, -5, -48, -22, (0, 0, 0), (.24, .20, -6, .05, -8), (-.26, 1.10, -66), mv(point, .02, -.02, .14), ((-.52, .32, 2.02), (.45, -.80, .15), (.10, -.35, 1.), (-1, .5, -.3)))
PLANT = fig(.18, (.0, .44), 0, 2, 0, -18, -26, (0, 0, 0), (.22, -.12, 4), (-.26, 1.00, -50, 0, 26), ((.40, -.30, 1.48), (0, .25, 1), (-1, 0, 0), (.9, .5, -.4)), ((-.52, .16, 2.10), (.45, -.80, .15), (.10, -.35, 1.), (-1, .1, -.1)))
GO = fig(.12, (.03, .16), 0, 16, 3, 24, 14, (6, 0, 0), (.22, -.14, 6), (-.20, .78, -20, 0, 52), ((.32, .02, 1.26), (0, -.3, 1), (-1, 0, 0), (.6, 1, -.2)), ((-.26, -.50, 2.16), (.75, .1, .6), (0, -1, -.1), (-1, .1, .1)))
THRU = fig(.18, (.05, .0), 0, 32, 5, 46, 22, (4, 0, 0), (.22, -.14, 8), (-.16, .56, -4, .10, 66), ((.36, .20, 1.18), (0, -.3, 1), (-1, 0, 0), (.5, 1, -.2)), ((.20, -.58, 1.06), (.9, .1, -.1), (0, -.2, -1), (-.8, -.3, .3)))
STEP = fig(.12, (.0, -.14), 0, 10, 0, 20, 8, (0, 0, 0), (.22, -.14, 10), (-.22, -.24, -8), ((.36, -.10, 1.14), (0, -.5, 1), (-1, 0, 0), (.5, 1, -.2)), ((-.34, -.30, 1.10), (0, -.5, 1), (1, 0, 0), (-.5, 1, -.2)))
WATCH = fig(.07, (.0, -.12), 0, 2, 0, 0, 0, (-6, 0, 0), (.22, -.14, 10), (-.22, -.10, -10), hip_l := ((.27, -.02, 1.36), (.1, .9, .35), (-1, .15, -.1), (1, .55, -.15)), ((-.27, -.02, 1.36), (-.1, .9, .35), (1, .15, -.1), (-1, .55, -.15)))
REACH = fig(.07, (.0, .02), 0, -3, -2, -10, -8, (-14, 0, 0), (.23, -.24, 8), (-.24, .22, -30), hip_l, ((-.40, -.10, 2.42), (.6, -.7, .1), (.05, -.2, 1), (-1, .3, .2)))
OFF, ON = {'ball': dict(scale=HIDDEN)}, {'ball': dict(scale=1)}
m.play('attack', L, {7: D1, 14: D2, 20: LOAD, 24: LOAD, 29: PLANT, K0: GO, 38: THRU, 44: THRU, 54: STEP, 64: WATCH, 78: WATCH, 90: REACH, 96: REACH, 102: ready(.15, 0, .10, hr=mv(BACK, 0, 0, .10)), L: READY},
       merge({0: ON, K0: ON, K0 + 1: OFF, 82: OFF, 84: ON, L: ON}, S('fx_go', (K0, .3), (K0 + 3, 1.1), (K0 + 9, .05)), m.fly(A(-.30, -.50, 2.20) * K, HP, K0, H, 1.35, .5, 1.35),
             S('fx_hit', (H, .3), (H + 7, 1.25), (H + 13, 1.55)), S('fx_flash', (H, .3), (H + 3, 1.15), (H + 9, .9), (H + 12, .05))), back_, hit=H)
# the block: he tucks the ball away behind him and sets the shoulder like a door
DOOR = lambda y=0., low=.34: fig(low, (.02, -.06 + y), 0, 30, 4, -56, -8, (6, 0, 16), (.20, -.52, 0), (-.30, .52, -62, 0, 14), ((.10, -.46 + y * .4, 1.40), (-.35, .3, .9), (-.3, .95, 0), (1, -.4, -.4)), ((-.24, .26, 1.20), (.6, -.5, .5), (.7, .6, 0), (-1, .6, -.2)))
L = 68
m.play('defend', L, {6: ready(.22, 0, .10, 0, -14, lean=10), 13: DOOR(), 26: DOOR(), 29: DOOR(.12, .40), 37: DOOR(), 48: DOOR(), 58: ready(.16), L: READY}, merge({0: ON, L: ON}, S('fx_ward', (11, .2), (17, 1.05), (20, 1.), (47, 1.), (53, .1))), ball_, guard=(13, 48))
m.kneel(keys={0: ON, 66: ON}, live=ball_)
carry = ((-.26, -.26, 1.34), (.3, -.85, .3), (.9, .4, .1), (-.8, .8, -.3))      # tucked under the arm
m.walk_on(READY, 88, hands=lambda q, c: dict(hr=kk(carry)), keys={0: ON, 88: ON}, live=ball_, own={8: fig(.08, (0, .02), 0, 3, 0, 0, 0, (0, 0, 0), (.22, -.04, 10), (-.22, .10, -14), *two()), 14: fig(.08, (0, .02), 0, 3, 0, 0, 0, (0, 0, 0), (.22, -.04, 10), (-.22, .10, -14), *two(-.10, .10)), 22: ready(.10, 0, .06, 0, -10)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.01, shift=(0.037, -0.036)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
