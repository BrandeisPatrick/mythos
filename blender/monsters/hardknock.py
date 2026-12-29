"""Hardknock, the Boxer: number 3. Low guard, two gloves larger than his head; he comes in under everything."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('hardknock', 'Hardknock, the Boxer', 3, H=2.40, build='big', role='small', attribute='FIRE', level=4, atk=1700, defense=1300, range='melee', reach=2.6,
           lore='Never says a word before the match. After the match nobody else does.')
U, P = m.U, m.P
m.hands(left=150, right=150)
m.kit(sleeve=.24, bulk=.9, trousers=60, socks=36, pads=False, shins=False, caps=False, hands=False, hem=.30)

# ---------------------------------------------------------------- the gloves: one cushion of polished leather, the thumb laid on it, a high laced cuff
G = fuse([ball((.215, .225, .235), 22, 14).move(.02, 0, .55), ball((.185, .215, .19), 18, 12).move(.07, 0, .42), ball((.150, .165, .16), 16, 10).move(0, 0, .26),
          tube([(.06, -.12, .30), (.10, -.245, .42), (.12, -.265, .55), (.13, -.215, .655)], [.075, .085, .082, .055], 12, 3)], voxel=.020, smooth=16, tris=1700)
C = lathe([(.055, -.215), (.070, -.21), (.092, -.17), (.126, -.03), (.138, .04), (.150, .14), (.160, .20), (.140, .235), (.10, .24)], 24, 3, 180)
KG = .80


def leather(t):
    x, y, z = t.x, t.y, t.z
    dyed(t, (OG0, OG1, OG2, OG3), low=.30)
    t.light(.35, smoothstep(t.n[:, 2], .55, 1.) * smoothstep(t.noise(.10, 3, 2), -.4, .8), '#ffd9a8')
    s_ = np.abs(x - .045 - .05 * np.cos(z * 6))                                 # the seam round the cushion
    t.shade(.7, t.soft(.006 - s_, .004) * (z > .30), OG0).raise_(-.006, t.soft(.010 - s_) * (z > .30))
    a, r = np.arctan2(y, z - .52), np.hypot(y, z - .52)                         # our star on the back of the hand
    b = (x < 0) * 1.
    t.paint(CR3, t.soft(.030 + .090 * np.clip(np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r) * b)
    t.shade(.6, t.hollow, SH)


def cuff(t):
    x, y, z = t.x, t.y, t.z
    dyed(t, (CR0, CR1, CR2, CR3), low=.1)
    dyed(t, (DK0, DK1, DK2, DK3), low=.1, m_=t.soft(.016 - np.abs(z + .13)) + t.soft(.016 - np.abs(z - .13)))
    q = np.abs((z / .062) % 1 - .5) * .062
    t.paint(DK1, t.soft(.007 - np.abs(q - np.abs(y) * .30)) * (x > 0) * t.soft(.075 - np.abs(y)) * t.soft(.10 - np.abs(z)))      # the laces inside the wrist


for q in (1, -1):
    m.wear(dens(G.paint('#ffffff').use('bone').surface('smooth').brush(leather), 1.15), q, 'hand', KG, .03)
    m.wear(C.paint('#ffffff').use('bone').surface('smooth').brush(cuff), q, 'fore', KG * .80, .03)

HP = A(0, -2.35, 1.85)
m.flash('fx_flash', HP, 1.3); m.flash('fx_jab', (.12, -1.72, 1.72), .6)
m.ring('fx_ward', (0, -.95, 1.35), 1.0, .2, al=.6)
m.swoosh('fx_arc', 125, .55, cols=('#ffc060', '#ff7a18', '#c83a08'))                                                    # the way of the uppercut, it sits on the glove

# ================================================================ moves. A fist: a = how far it points up (degrees), i = turned inwards
def fist(q, x, y, z, a=50, i=0., pole=None):
    a, i = math.radians(a), math.radians(i)
    pm = A(-q * cos(i), -sin(i) * sin(a) * 0 - sin(i) * .0, -sin(i))
    return ((q * x, y, z), (0, sin(a), cos(a)), tuple(pm), pole or (q * .7, .15, -.9))


def box(low=.24, x=0., y=0., lean=20, side=0, up=0., tw=0., l=(.22, -.60, 1.36), r=(.21, -.36, 1.27), head=(0, 0, 0), heel=26, feet=(0, 0), turn=-24, la=32, ra=42):
    return m.fig(low, (x, y), up, lean, side, turn, 4 + tw, head, (.20, -.34 + feet[0], 6, up, 6), (-.25, .36 + feet[1], -34, up * .8, heel), fist(1, *l, la), fist(-1, *r, ra))


READY = box()
m.stance(READY)
L = 84                                                                        # on his toes, a feint with the left, gloves together
IN = lambda d, z=1.30: box(.27, 0, 0, 21, 0, 0, 6, (d + .03, -.52, z), (d + .03, -.50, z), la=42, ra=42)
m.play('idle', L, {0: READY, 7: box(.15, .03, 0, 17, 2, .05), 14: box(.28, .05, .0, 23, 3), 21: box(.15, .03, .02, 17, 2, .05), 28: box(.27, .0, .02, 22), 34: box(.24, .02, -.05, 21, 0, 0, -10, (.15, -.86, 1.56), la=24), 40: box(.26, 0, .02, 21, -2),
                   47: box(.15, -.04, 0, 17, -3, .05), 54: IN(.26), 58: IN(.155), 63: IN(.25), 67: IN(.155), 75: box(.27, 0, 0, 22), L: READY}, loop=True)

H, L = 30, 94
UP2 = lambda i: dict(hl=fist(1, .20, -.48, 1.44, 56), hr=fist(-1, .20, -.36, 1.36, 60))
SET_ = box(.28, .02, -.66, 24, 3, 0, 10, (.18, -.34, 1.42), (.18, -.44, 1.36), feet=(-.80, -.62), la=58, ra=58)
JAB = m.fig(.20, (.0, -.88), 0, 20, 0, -44, -14, (4, 0, 0), (.16, -1.36, 4), (-.22, -.42, -36, 0, 40), fist(1, .06, -.92, 1.70, 0, 0, (.6, .2, -.8)), fist(-1, .17, -.30, 1.48, 66))
JAB2 = m.fig(.21, (.0, -.96), 0, 23, 0, 14, 30, (4, 0, 0), (.16, -1.36, 4), (-.22, -.50, -30, 0, 46), fist(1, .18, -.30, 1.46, 66), fist(-1, .05, -.92, 1.66, 0, 0, (-.6, .2, -.8)))
DIP = m.fig(.50, (-.12, -1.02), 0, 30, -8, -62, -10, (4, 0, 0), (.18, -1.40, 4), (-.28, -.50, -40, 0, 36), fist(1, .22, -.44, 1.36, 66), fist(-1, .40, .02, .84, -30, 0, (-.5, .9, -.2)))
UPPER = m.fig(-.02, (.02, -1.44), .10, -8, -4, 26, 24, (-10, 0, 0), (.18, -1.52, 6, .08, 40), (-.16, -1.10, -14, .10, 58), fist(1, .26, -.16, 1.34, 60), fist(-1, .02, -.66, 2.12, 86, 0, (-.5, -.4, -.9)))
HANG = m.fig(.02, (.02, -1.50), .06, -11, -4, 34, 28, (-10, 0, 0), (.18, -1.52, 6, .04, 36), (-.16, -1.14, -14, .06, 50), fist(1, .26, -.14, 1.30, 60), fist(-1, .0, -.52, 2.26, 96, 0, (-.5, -.4, -.9)))
LAND = box(.36, .0, -1.40, 24, 0, feet=(-1.40, -1.40))
m.play('attack', L, {5: box(.36, .02, .10, 28, 2), 9: m.drive(-.12, 1, .12, 24, 1.05, arms=UP2(0)), 13: m.stride(-.52, -1, .14, 22, .95, .02, arms=UP2(0)), 17: SET_, 20: JAB, 23: JAB2, 26: DIP, H: UPPER, 34: HANG, 41: LAND, 52: box(.20, .05, -1.36, 18, 2, .04, feet=(-1.40, -1.40)), **m.retreat(-1.36, 54, 86, low=.20, lean=17, arms=lambda i: dict(hl=fist(1, .20, -.56, 1.46, 54), hr=fist(-1, .17, -.36, 1.42, 62))), L: READY},
       merge(S('fx_jab', (19, .3), (20, 1.0), (22, .10)), {22: {'fx_jab': dict(scale=.3, loc=(-.18, -.04, -.04))}, 23: {'fx_jab': dict(scale=1.1, loc=(-.18, -.04, -.04))}, 26: {'fx_jab': dict(scale=.05, loc=(-.18, -.04, -.04))}, 27: {'fx_jab': dict(scale=HIDDEN)}}, S('fx_flash', (H - 1, .3), (H + 2, 1.15), (H + 8, .9), (H + 11, .05))), m.swings('fx_arc', -1, [(26, .2), (28, 1), (34, 1), (39, .5), (40, .1)], out=1.9), step=1, hit=H)
# the cover: elbows in, both gloves before the helmet; the blow slides off, he bobs once under it
COVER = lambda low=.36, y=0., side=0, lean=26: m.fig(low, (side * .012, y), 0, lean, side, 0, 0, (12, 0, 0), (.27, -.24, 10), (-.27, .30, -24, 0, 18), fist(1, .19, -.44 + y * .5, 1.70 - low * .62, 84, 0, (.3, -.2, -1)), fist(-1, .19, -.44 + y * .5, 1.70 - low * .62, 84, 0, (-.3, -.2, -1)))
L = 66
m.play('defend', L, {5: box(.18, 0, .02, 14, 0, .03), 11: COVER(), 24: COVER(), 27: COVER(.42, .12, 0, 20), 34: COVER(.50, .02, 9, 30), 41: COVER(.44, 0, -6, 28), 47: COVER(.34), 57: box(.20, 0, 0, 18), L: READY}, S('fx_ward', (9, .2), (15, 1.05), (18, 1.), (46, 1.), (52, .1)), guard=(11, 47))
m.kneel(hands=None)
# summon: he drops from high above on both feet, takes the whole weight in his knees, looks up and knocks his gloves together twice
def fall_(u, tuck=.12, lean=10, open_=0.):
    return m.fig(-.02, (0, 0), u, lean, 0, 0, 0, (10, 0, 0), (.24, -.10, 10, u + tuck, 24), (-.24, .14, -14, u + tuck * 1.3, 34), fist(1, .36 + open_, -.24, 1.58 + u + open_ * .4, 60), fist(-1, .36 + open_, -.20, 1.54 + u + open_ * .4, 60))


SQUAT = lambda low, lean, z: m.fig(low, (0, .02), 0, lean, 0, 0, 0, (6, 0, 0), (.36, -.12, 18), (-.36, .14, -20, 0, 6), fist(1, .40, -.46, z, -20, 0, (.9, .3, .3)), fist(-1, .40, -.42, z, -20, 0, (-.9, .3, .3)))
BUMP = lambda d, z=1.50, low=.12, lean=8: m.fig(low, (0, 0), 0, lean, 0, 0, 0, (2, 0, 0), (.32, -.12, 14), (-.32, .12, -18), fist(1, d, -.54, z, 34), fist(-1, d, -.54, z, 34))
E, D_ = 66, 18
m.play('summon', E, {**{f: fall_(3.7 * (1 - (f / D_) ** 2), .06 + .22 * f / D_, 6 + f * .5, .26 * (1 - f / D_)) for f in range(0, D_ - 1, 3)}, D_ - 1: fall_(.10, .0, 14), D_: SQUAT(.20, 16, 1.02), D_ + 3: SQUAT(.62, 38, .52), D_ + 7: SQUAT(.60, 36, .54), D_ + 14: BUMP(.46, 1.36, .24, 16),
                     37: BUMP(.42, 1.50), 41: BUMP(.185, 1.52), 45: BUMP(.40, 1.52, .08, 4), 49: BUMP(.185, 1.54, .10, 6), 53: BUMP(.27, 1.50), 58: box(.17, .02, 0, 17, 2, .03), E: READY}, step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.08, shift=(0.006, -0.016)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
