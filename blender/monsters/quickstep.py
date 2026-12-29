"""Quickstep, the Sprinter: number 7. Slender, on two running blades, always half a stride ahead."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('quickstep', 'Quickstep, the Sprinter', 7, H=2.30, build='f', role='small', attribute='WIND', level=3, atk=1500, defense=700, range='melee', reach=3.2,
           lore='The others warm up for an hour. Quickstep has already been to the far goal, and back, and says the grass is good.')
U, P = m.U, m.P
m.hands(left=70, right=70)
m.kit(sleeve=.26, bulk=.35, trousers=64, socks=48, pads=False, shins=False, caps=False, hem=.30, band=True, feet=False)

# ---------------------------------------------------------------- the running blades: a cup round the shin, and a spring of dark carbon that bends back and comes forward to the ground
an = P['ankle']


def cup(t):
    x, y, z = m.cm(t)
    dyed(t, (CR0, CR1, CR2, CR3), low=.5)
    dyed(t, (OG0, OG1, OG2, OG3), low=.5, m_=t.soft((1.5 - np.abs(z - 33)) / 100))
    t.paint(DK1, t.soft((.35 - np.abs(np.abs(z - 33) - 2.2)) / 100)).shade(.5, t.hollow, SH)


m.shell(lambda c: lo(c.leg, 42 - c.z, c.z - 22.5), .085, trim=DK2, trim_r=.014, brush=cup, share=.4, mat='bone', relax=10)
bx, by = an[0], an[1]
C_ = [(by + .085, .46), (by + .125, .40), (by + .150, .30), (by + .135, .20), (by + .060, .115), (by - .040, .065), (by - .130, .030), (by - .205, .020), (by - .245, .030)]
pt = [A(bx, y, z) for y, z in C_]
g = tube(pt, [(.014, .054), (.018, .058), (.020, .060), (.020, .062), (.019, .063), (.017, .063), (.015, .061), (.012, .055), (.007, .040)], 12, 5, up=(1, 0, 0), sharp=60)


def blade(t):
    dyed(t, (DK0, DK1, DK2, DK3), low=.75)
    e = np.abs(np.abs(t.wx) - bx)
    dyed(t, (OG0, OG1, OG2, OG3), low=.8, m_=t.soft(.012 - e) * (t.wz > .08))
    t.light(.25, smoothstep(np.abs(t.n[:, 1]), .5, 1.) * smoothstep(np.sin(t.wz * 26), .4, 1.), '#b8bfd6')
    t.paint(CR2, t.soft(.016 - t.wz))


m.add(g.paint('#ffffff').use('metal').surface('smooth').brush(blade), bones=['shin.L', 'foot.L'], power=5, mirror=True)


def band_(t, u, k_, ins):
    dyed(t, (OG0, OG1, OG2, OG3), low=-.3)
    dyed(t, (CR0, CR1, CR2, CR3), low=-.3, m_=t.soft((.30 - np.abs(u)) * .04) + t.soft((k_ - .90) * .5))


HB = m.HC + A(0, .47 * U, .10 * U)
m.cloth_tail('ta', HB + A(.03, 0, 0), .42, .62, .075, .10, band_, side=.13, amp=1.6)
m.cloth_tail('tb', HB + A(-.03, 0, 0), .34, .50, .075, .09, band_, side=-.10, amp=1.6)

HP = A(0, -3.2, 1.25)
m.flash('fx_flash', HP, 1.25)
m.ring('fx_ward', (.0, -.9, 1.15), 1.0, .2, al=.55)
for i, (x, z, L_, r) in enumerate(((.20, 1.45, 2.6, .05), (-.16, 1.05, 3.1, .07), (.05, .62, 2.3, .05))):          # what the eye still sees of her
    m.bone(f'fx_trail{i}', (x, 0, z), (x, 0, z + .3), 'root')
    g = tube([(x, 0, z), (x, L_ * .5, z), (x, L_, z)], [r, r * .7, .003], 8, 2)
    c_ = np.clip(g.v[:, 1] / L_, 0, 1)
    g.col = np.ones((len(g.v), 4)); g.col[:, :3] = mix('#fff0cc', '#ff8a30', c_); g.col[:, 3] = .75 * (1 - c_)
    m.add(g.use('fx'), f'fx_trail{i}', fx=True)
trail = lambda *k: merge(*[S(f'fx_trail{i}', *[(f + i, (1, s, 1) if s > .01 else HIDDEN, p) for f, s, p in k]) for i in range(3)])

# ================================================================ moves: always on the toe of the blade
arms = lambda a=0., b=0.: (((.33, .24 + a, 1.12 + b), (0, -.35, 1), (-1, 0, 0), (.45, 1, -.1)), ((-.27, -.50 - a, 1.30 + b), (0, -.35, 1), (1, 0, 0), (-.5, .9, -.4)))


def start(low=.21, lean=33, y=0., hx=0., bend=0., head=(0, 0, 0), lift=0., tw=0.):
    l, r = arms(bend, 0)
    return m.fig(low, (hx, y), lift, lean, 0, 10, -26 + tw, head, (.13, -.44, 4, lift * .6, 6), (-.15, .66, -6, lift, 34), l, r)


READY = start()
m.stance(READY)
L = 84                                                                        # rocks between the blades, two quick hops, ready again
m.play('idle', L, {0: READY, 14: start(.25, 37, -.05, bend=.03), 28: start(.18, 29, .05, .02, -.03, (0, 0, 7)), 40: start(.24, 35, -.02), 46: start(.13, 28, .0, .0, .06, lift=.07), 52: start(.25, 35, .0), 58: start(.13, 28, .0, .0, -.06, lift=.07), 64: start(.26, 36, .0), L: READY}, loop=True)

H, L = 25, 92
SHOULDER = m.fig(.34, (.05, -2.55), 0, 48, 10, 70, -6, (6, 0, 0), (.20, -3.02, 10, 0, 0), (-.12, -1.85, -20, .10, 58), ((.16, -.34, 1.30), (0, .2, 1), (-.6, .8, 0), (1, -.4, -.5)), ((-.24, .20, 1.10), (0, -.35, 1), (1, 0, 0), (-.4, 1, -.1)))
PASS = m.fig(.40, (.02, -2.80), 0, 44, 8, 66, -8, (6, 0, 0), (.22, -3.06, 10), (-.16, -2.12, -24, 0, 26), ((.20, -.32, 1.22), (0, .2, 1), (-.6, .8, 0), (1, -.4, -.5)), ((-.30, .10, 1.06), (0, -.35, 1), (1, 0, 0), (-.4, 1, -.1)))
BACK = m.fig(.44, (.03, -2.36), .0, 34, 4, 52, 4, (6, 0, 0), (.26, -2.62, 10, 0, -8), (-.20, -1.72, -22, 0, 30), ((.34, -.34, 1.16), (0, .2, 1), (-.6, .8, 0), (1, -.2, -.5)), ((-.40, .06, 1.10), (0, -.35, 1), (1, 0, 0), (-.5, 1, -.1)))      # thrown back by her own blow
HOP = lambda y, q: m.fig(.26, (q * .03, y), .05, 30, q * 3, 12, -10, (0, 0, 0), (.16, y - .28, 6, .10 if q > 0 else 0, 20), (-.16, y + .34, -8, .10 if q < 0 else 0, 36), *arms(-.06))
m.play('attack', L, {7: start(.36, 46, .12, bend=.05), 10: start(.37, 47, .14, bend=.05), 14: m.drive(-.45, 1, .10, 36, 1.15), 17: m.stride(-1.05, -1, .13, 32, 1.2, .02), 20: m.drive(-1.70, -1, .08, 30, 1.2, .08), H: SHOULDER, 30: PASS, 37: BACK, 42: HOP(-2.02, 1), 47: HOP(-1.74, -1), **m.retreat(-1.62, 50, 86, low=.12, lean=14), L: READY},
       merge(trail((12, .2, (0, -.2, 0)), (17, 1.0, (0, -1.0, 0)), (23, 1.15, (0, -2.2, 0)), (26, .25, (0, -2.45, 0))), S('fx_flash', (H - 1, .3), (H + 2, 1.15), (H + 8, .9), (H + 11, .05))), hit=H)
# the dodge: gone to the side before the blow is there; a light stays where she stood
L = 62
SIDE = lambda x, side, low=.30: m.fig(low, (x, .10), 0, 26, side, 12, -20, (0, 0, 0), (x + .34, -.26, 12, 0, 8), (x - .46, .46, -14, 0, 38), ((.40, .06, 1.16), (0, -.35, 1), (-1, 0, 0), (.5, 1, -.1)), ((-.30, -.44, 1.18), (0, -.35, 1), (1, 0, 0), (-.5, .9, -.4)))
m.play('defend', L, {5: start(.34, 34, .05, -.06), 9: m.fig(.10, (.17, .05), .10, 18, -10, 0, 0, (0, 0, 0), (.40, -.22, 8, .14, 20), (-.10, .46, -8, .06, 52), *arms()), 13: SIDE(.31, 9), 20: SIDE(.30, 7, .33), 40: SIDE(.30, 7, .33), 47: m.fig(.10, (.14, .03), .08, 18, 8, 0, 0, (0, 0, 0), (.30, -.36, 8, .06, 40), (-.08, .54, -8, .12, 30), *arms()), 54: start(.25, 35), L: READY},
       S('fx_ward', (8, .2), (14, 1.05), (17, 1.), (41, 1.), (47, .1)), guard=(9, 41))
m.kneel()
# summon: out of the blocks like a shot, three strides, a hard brake on both blades, four quick steps on the spot, and she is in the blocks
B_, E = 24, 68
set_ = lambda low, lean, y: m.fig(low, (0, y), 0, lean, 0, 10, -26, (0, 0, 0), (.13, y - .44, 4, 0, 6), (-.15, y + .66, -6, 0, 34), *arms(.05))
P_ = {0: set_(.30, 42, 1.90), 6: set_(.42, 50, 1.98), 9: m.drive(1.72, 1, .14, 40, 1.15, .02), 13: m.stride(1.36, -1, .14, 34, 1.2, .02), 17: m.drive(1.06, -1, .07, 28, 1.2, .08), 21: m.stride(.80, 1, .12, 14, 1.1)}
brake = lambda y, low, lean: m.fig(low, (0, y), 0, lean, 0, 34, -26, (4, 0, 0), (.18, y - .92, 26, 0, -20), (-.17, y - .30, 20, 0, -6), ((.58, .16, 1.34), (0, -.35, 1), (-1, 0, 0), (.6, 1, -.1)), ((-.54, -.40, 1.50), (0, -.35, 1), (1, 0, 0), (-.6, .9, -.4)))
P_.update({B_: brake(.66, .22, -20), B_ + 4: brake(.30, .44, -30), B_ + 8: brake(.10, .40, -22)})


def trot(q, k=1.):                                                              # on the spot: one knee high, the other blade straight under her
    A1 = lambda e: ((e * .30, (.30 if e != q else -.44) * k, 1.10 if e != q else 1.50), (0, -.35, 1), (-e, 0, 0), (e * .5, 1, -.2))
    f = {q: (q * .11, .10, q * 4, .03, 20), -q: (-q * .11, -.30, -q * 4, .68 * k, 10)}
    return m.fig(.01, (q * .04, .02), .02, 10, q * 4, q * 5, -q * 12, (0, 0, 0), f[1], f[-1], A1(1), A1(-1))


for i, f in enumerate((38, 43, 48, 53, 58)):
    P_[f] = trot(1 if i % 2 else -1, 1. - .10 * i)
P_[63] = start(.27, 37, -.03, bend=.03)
m.play('summon', E, {**P_, E: READY}, trail((8, .2, (0, 1.7, 0)), (14, .5, (0, 1.25, 0)), (24, .6, (0, .5, 0)), (32, .05, (0, .1, 0))), step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=0.98, shift=(-0.018, -0.021)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
