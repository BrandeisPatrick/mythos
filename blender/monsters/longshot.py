"""Longshot, the Batter: number 4. A bat as long as a leg over the shoulder; the ball that meets it does not come down in this stadium."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('longshot', 'Longshot, the Batter', 4, H=2.45, build='m', role='small', attribute='EARTH', level=4, atk=1900, defense=900, range='ranged',
           lore='Points at the place where the ball will land. Some have laughed. The hole in the scoreboard is exactly there.')
U, P = m.U, m.P
m.hands(left=130, right=130)
m.kit(sleeve=.45, bulk=.75, trousers=41, pads=False, shins=False, hem=.44, band=True)

# ---------------------------------------------------------------- the bat, upright, the grip of his right hand in the origin
O = A(*m.grip[-1][0])
m.bone('bat', O, O + UP * .4, 'root')
prof = [(0, -.235), (.045, -.232), (.058, -.215), (.050, -.195), (.032, -.180), (.030, -.05), (.031, .20), (.040, .42), (.066, .72), (.098, 1.00), (.112, 1.22), (.108, 1.38), (.080, 1.455), (0, 1.47)]
prof = [(r * (1 + .30 * min(max(z / .8, 0), 1)), z * (1.10 if z > 0 else 1)) for r, z in prof]


def bat(t):
    z = t.wz - O[2]
    a = np.arctan2(t.wx - O[0], t.wy - O[1])
    v = t.noise(.05, 4, 2, None, (1, 1, 9))
    t.paint(t.ramp(v * .6 + t.n[:, 0] * .25 + .1, [(-1, '#7a3f1c'), (0, '#c07c3c'), (1, '#efbc78')]))
    w = np.abs((z / .036 + a / (2 * np.pi)) % 1 - .5) * 2
    g_ = t.soft(.235 - z)
    dyed(t, (OG0, OG1, OG2, OG3), low=-.2, m_=g_); t.shade(.45, g_ * smoothstep(w, .72, 1), OG0).raise_(.004, g_ * (1 - w))
    dyed(t, (DK0, DK1, DK2, DK3), low=-.2, m_=t.soft(-.180 - z) + t.band(z, .245, .025))
    dyed(t, (DK0, DK1, DK2, DK3), low=-.2, m_=t.band(z, 1.16, .20)); t.paint(AU1, np.maximum(t.band(z, 1.05, .014), t.band(z, 1.27, .014)))
    q = np.abs((a / (2 * np.pi) * 2) % 1 - .5) * np.pi * .11                      # the star of the team on two sides
    r, b = np.hypot(q, z - 1.16), np.arctan2(q, z - 1.16)
    t.paint(CR3, t.soft(.022 + .052 * np.clip(np.abs((b / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r))
    t.shade(.25, smoothstep(t.noise(.03, 9, 2), .7, 1.2) * (z > .4), '#5a2c14')


m.add(dens(lathe(prof, 22, 3, 180).move(*O).paint('#ffffff').use('bone').surface('smooth').brush(bat), 1.3), 'bat')
bat_ = m.held('bat', -1)
HP = A(0, -6.2, 1.25)
HITP = A(-.10, -.98, 1.18)                                                    # where bat and ball meet
m.bone('ball', (0, 0, 0), (0, 0, .2), 'root')
g = ball(.115, 22, 14); g.p0 = g.v.copy()
m.add(g.use('glow:#ffdc90').brush(ball_paint), 'ball')
m.comet(r=.21)
m.ring('fx_hit', HP, 1.05); m.flash('fx_flash', HP, 1.4); m.flash('fx_crack', HITP, .85)
m.ring('fx_ward', (0, -1.05, 1.35), 1.1, .2, al=.6)
g = crescent(1.35, -70, 105, .34, (WARM_L, '#ffb050', '#d8480e'), 40, .8)                              # the sweep of the bat, lying in the air
m.bone('fx_sweep', (0, -.1, 1.2), (0, -.1, 1.5), 'root')
m.add(g.rot(0, 0, -90).move(0, -.1, 1.2), 'fx_sweep', fx=True)
m.tunnel()
NO = {'ball': dict(scale=HIDDEN)}

# ================================================================ moves
hip = ((.235, -.06, 1.42), (.1, .9, .35), (-1, .15, -.1), (1, .55, -.15))
W2 = .115                                                                      # the left hand grips below the right one


def both(at, along, palmR=(0, -1, 0), palmL=None, pr=(-.8, .3, -.6), pl=(.8, -.2, -.6)):
    al = unit(A(*along))
    at = A(*at)
    return (tuple(at - al * W2 * 1.0), tuple(al), palmL or tuple(-A(*palmR)), pl), (tuple(at), tuple(al), palmR, pr)


def ready(low=.05, side=-3, hx=0., tw=-6, z=1.60, y=-.24, head=(0, 0, 0), al=(-.52, .62, .60), l=None):
    return m.fig(low, (-.05 + hx, 0), 0, 2, side, -10, tw, head, (.24, -.22, 18), (-.20, .16, -20), l or hip, ((-.25, y, z), al, (.3, -.62, .72), (-.9, -.1, -.6)))


READY = ready()
m.stance(READY)
L = 108                                                                       # taps the bat on his shoulder, looks along the stands, shifts his weight
m.play('idle', L, {0: READY, 14: ready(.045, -3, 0, -6, 1.66, al=(-.42, .48, .80)), 20: ready(.055, -3, 0, -6, 1.595), 30: ready(.045, -3, .0, -6, 1.66, al=(-.42, .48, .80)), 36: ready(.055, -3), 62: ready(.07, 3, .09, 4, 1.58, head=(0, 0, 12)), 84: ready(.06, 2, .07, 2, 1.60, head=(-3, 0, -10)), L: READY}, {0: NO, L: NO}, bat_, loop=True)

POINT = ready(.05, -2, 0, -20, head=(0, 0, 0), l=((.10, -.92, 1.72), (-.9, 0, .4), (.1, .2, -1), (.8, .1, -.7)))
hl, hr = both((-.38, .16, 1.72), (-.10, .30, 1), (.55, -.8, 0), pr=(-1, .4, .1), pl=(.2, -.8, -.7))
LOAD = m.fig(.16, (-.14, .14), 0, 8, -4, -46, -30, (4, 0, 10), (.16, -.30, -10, 0, 12), (-.32, .30, -52), hl, hr)
hl, hr = both((-.42, .20, 1.66), (-.25, .55, .8), (.55, -.8, 0), pr=(-1, .4, .1), pl=(.2, -.8, -.7))
STEP = m.fig(.20, (-.04, .02), 0, 10, 0, -34, -44, (4, 0, 8), (.22, -.72, 6), (-.30, .30, -48), hl, hr)
hl, hr = both((-.36, -.28, 1.30), (-.80, .42, .06), (.45, -.85, .1), pr=(-1, .2, -.5), pl=(.6, -.5, -.6))
WHIP = m.fig(.22, (.02, -.14), 0, 12, 3, 14, -28, (8, 0, 4), (.22, -.72, 4), (-.27, .30, -30, 0, 26), hl, hr)
hl, hr = both((-.06, -.60, 1.22), (-.30, -.96, -.04), (.95, -.3, .1), pr=(-1, .1, -.6), pl=(1, 0, -.6))
CRACK = m.fig(.20, (.04, -.20), 0, 8, 4, 42, 2, (10, 0, 0), (.22, -.72, 4), (-.22, .28, -10, 0, 46), hl, hr)
hl, hr = both((.36, -.34, 1.50), (.88, .20, .42), (.2, .9, -.3), pr=(-.4, -.8, -.5), pl=(1, .3, -.6))
AFTER = m.fig(.12, (.05, -.24), 0, -2, 3, 66, 26, (4, 0, -6), (.22, -.72, 6), (-.16, .24, 6, 0, 60), hl, hr)
hl, hr = both((.34, .02, 1.74), (.30, .90, -.28), (.55, .2, .8), pr=(-.2, -1, -.3), pl=(1, .5, -.5))
WRAP = m.fig(.08, (.06, -.24), 0, -5, 2, 74, 34, (-4, 0, -10), (.22, -.72, 8), (-.14, .20, 10, 0, 62), hl, hr)
K0, H, L = 40, 52, 112
m.play('attack', L, {9: POINT, 15: POINT, 24: LOAD, 28: LOAD, 34: STEP, 37: WHIP, K0: CRACK, 43: AFTER, 47: WRAP, 66: WRAP, 84: ready(.09, 2, .05, 10, 1.60), 96: ready(.06, -2), L: READY},
       merge({0: NO, 27: NO, 28: {'ball': dict(scale=1, loc=(-.10, -4.2, 1.70), rot=(0, 0, 0))}, 34: {'ball': dict(scale=1, loc=(-.10, -2.5, 1.62), rot=(-400, 0, 0))}, K0 - 1: {'ball': dict(scale=1, loc=tuple(HITP), rot=(-800, 0, 0))}, K0: NO, L: NO},
             S('fx_crack', (K0, .3), (K0 + 3, 1.15), (K0 + 9, .05)), S('fx_sweep', (36, (.8, .8, 1)), (40, 1), (45, (1.08, 1.08, 1))), m.fly(HITP, HP, K0, H, 1.5, .35, 1.35),
             S('fx_hit', (H, .3), (H + 7, 1.25), (H + 13, 1.55)), S('fx_flash', (H, .3), (H + 3, 1.15), (H + 9, .9), (H + 12, .05))), bat_, hit=H)
# the bunt: he squares up and holds the bat across, one hand on the thick end
bunt = lambda d=0., low=.26: m.fig(low, (0, .04 + d), 0, 20, 0, 0, 0, (4, 0, 0), (.32, -.12, 12), (-.32, .12, -14), ((.36, -.56 + d * .5, 1.44), (-.2, .3, 1), (0, -.75, -.6), (1, .2, -.6)), ((-.42, -.52 + d * .5, 1.34), (1, -.02, .10), (0, -.9, -.4), (-1, .3, -.5)))
L = 66
m.play('defend', L, {6: ready(.14, 0, .03, 10, 1.56), 12: bunt(), 26: bunt(), 29: bunt(.08, .30), 36: bunt(), 46: bunt(), 57: ready(.10, 0, .02, 4, 1.58), L: READY}, merge({0: NO, L: NO}, S('fx_ward', (10, .2), (16, 1.05), (19, 1.), (46, 1.), (52, .1))), bat_, guard=(12, 46))
m.kneel(keys={0: NO, 66: NO}, live=bat_)
# he walks on with the bat over the shoulder
sh = ((-.27, -.20, 1.60), (-.52, .62, .60), (.3, -.62, .72), (-.9, -.1, -.6))
m.walk_on(READY, 88, keys={0: NO, 88: NO}, live=bat_, hands=lambda q, c: dict(hr=sh), own={10: ready(.06, 1, .03), 20: POINT, 28: POINT})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.05, shift=(0.043, -0.059)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
