"""Holdfast, the Goalkeeper: number 1. Wide, low, two gloves as large as shields; nothing gets past them."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from team import *

m = Player('holdfast', 'Holdfast, the Goalkeeper', 1, H=2.42, build='big', role='small', attribute='EARTH', level=3, atk=1000, defense=2000, range='melee', reach=2.7,
           lore='In the last season the team let in ninety goals. Then this one was drafted, and the net has been dry ever since.')
U, P = m.U, m.P
m.hands(left=75, right=75)
m.kit(sleeve=.86, bulk=1.1, trousers=41, hands=False)

# ---------------------------------------------------------------- the gloves
G, FN = fused_glove()
KG = .58


def foam(t):
    x, y, z = t.x, t.y, t.z
    dyed(t, (OG0, OG1, OG2, OG3))
    ins = smoothstep(x, .008, .022)
    dyed(t, (CR0, CR1, CR2, CR3), m_=ins)
    t.shade(.6, t.soft(.007 - np.abs(x - .014), .004), DK0)
    for (y0, _, s0), (y1, _, s1) in zip(FN[:-1], FN[1:]):
        t.shade(.6, t.soft(.011 - np.abs(y - (y0 + y1) / 2 - (s0 + s1) / 2 * (z - .64)), .008) * (z > .56), DK0)
    for y0, L, s_ in FN:
        f = t.soft(.042 - np.abs(y - y0 - s_ * (z - .64))) * (x < 0) * t.soft(.035 - np.abs(z - .72 - .3 * (L - .25)))
        t.paint(DK1, f).raise_(.010, f)
    pl = t.soft(.15 - np.hypot(y * .85, z - .47)) * (x < -.02)
    t.paint(DK1, pl).raise_(.008, pl)
    a, r = np.arctan2(y, z - .47), np.hypot(y, z - .47)
    t.paint(CR3, t.soft(.030 + .090 * np.clip(np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r) * (x < -.02))
    q = np.abs((z / .10 + y * .8) % 1 - .5) * .10
    t.shade(.16, t.soft(.006 - q) * ins, CR0)
    t.shade(.5, t.hollow, SH)


for q, k in ((1, 'L'), (-1, 'R')):
    g_, th, pn = m.grip[q]
    wr = P['wrist'] * A(q, 1, 1)
    d = unit(m.V[list(m.sets[9 if q > 0 else 10])].mean(0) - wr)
    X_ = unit(pn - d * (pn @ d))
    Y_ = -unit(th - d * (th @ d) - X_ * (th @ X_))
    g = G.copy()
    g.p0 = np.array(G.v, float)
    g.v = (np.array(G.v, float) * KG) @ np.array([X_, Y_, d]) + wr - d * .12
    if np.linalg.det(np.array([X_, Y_, d])) < 0:
        g.f = [f[::-1] for f in g.f]
    m.add(dens(g.paint('#ffffff').use('skin').brush(foam), 1.2), 'hand.' + k)
    c = lathe([(.040, -.17), (.052, -.165), (.066, -.11), (.080, -.03), (.082, .02), (.066, .06), (.034, .080), (0, .085)], 22, 3, 180)
    c.v = c.v @ np.array([X_, Y_, d]) + wr - d * .02
    if np.linalg.det(np.array([X_, Y_, d])) < 0:
        c.f = [f[::-1] for f in c.f]
    m.add(c.paint('#ffffff').use('skin').brush(lambda t: hide_(t, (CR0, CR1, CR2, CR3))), 'fore.' + k)
# ---------------------------------------------------------------- the ball he holds, and the light
m.bone('fx_ball', (0, 0, 0), (0, 0, .2), 'root')
g = ball(.165, 20, 14)
g.p0 = g.v.copy()
m.add(g.use('fx:#ffe0a0').paint('#fff0c8', .95), 'fx_ball', fx=True)
m.add(ball(.23, 16, 10).use('fx').paint('#ffb050', alpha=.28), 'fx_ball', fx=True)
g = tube([(0, 0, 0), (0, -.8, 0), (0, -1.9, 0)], [.20, .12, .004], 14, 4)
g.col = np.ones((len(g.v), 4)); g.col[:, :3] = rgb('#ffc070')[:3]; g.col[:, 3] = .6 * np.clip(1 + g.v[:, 1] / 1.9, 0, 1)
m.bone('fx_streak', (0, 0, 0), (0, 0, .2), 'root')
m.add(g.use('fx'), 'fx_streak', fx=True)
HP = A(0, -2.75, 1.42)
m.flash('fx_flash', HP, 1.25)
m.ring('fx_ward', (.45, -1.15, 1.35), 1.05, .20, al=.5)

# ================================================================ moves
UPF = lambda q, o=.35, f=-1.: ((-q, 0, o), (0, f, .10))                       # thumb, palm: the open glove looks at the rival, fingers up


def guard(low=.26, at=(0, 0), lean=20, hx=.56, hz=1.30, hy=-.46, side=0, turn=0, wide=.44, head=(0, 0, 0), lift=(0, 0), pitch=(0, 0), up=0.):
    return m.fig(low, at, up, lean, side, turn, 0, head, (wide, .02 + at[1], 22, lift[0], pitch[0]), (-wide, .02 + at[1], -22, lift[1], pitch[1]),
                  ((hx, hy, hz), *UPF(1), (1, .1, -.8)), ((-hx, hy, hz), *UPF(-1), (-1, .1, -.8)))


READY = guard()
m.stance(READY)
L = 96                                                                        # he bounces on his toes and shifts from one foot to the other
m.play('idle', L, {0: READY, 9: guard(.31, (.05, 0), 23, side=2, hz=1.24), 17: guard(.17, (.07, 0), 17, side=3, hz=1.36, hx=.60, pitch=(16, 22)), 26: guard(.29, (.05, 0), 22, side=2, hz=1.26), 48: guard(.25, (0, 0), 20, hz=1.32, hx=.50, head=(0, 0, 6)),
                   57: guard(.31, (-.05, 0), 23, side=-2, hz=1.24), 65: guard(.17, (-.07, 0), 17, side=-3, hz=1.36, hx=.60, pitch=(22, 16)), 74: guard(.29, (-.05, 0), 22, side=-2, hz=1.26), L: READY}, loop=True)

FIST = lambda q: ((-q * .15, -.1, 1), (-q * .55, -.8, .05))
# out of the goal: two steps, a leap, both gloves punch the ball (and whoever stands behind it) away
H, L = 27, 88
COIL = lambda k=0.: m.fig(.52 + k, (0, .20 + k), 0, 36, 0, 0, 0, (4, 0, 0), (.38, .08, 18, 0, 6), (-.38, .30, -20, 0, 20), ((.28, -.02 + k, 1.02 - k), (-.5, 0, 1), (-.5, -1, 0), (1, .9, -.3)), ((-.28, -.02 + k, 1.02 - k), (.5, 0, 1), (.5, -1, 0), (-1, .9, -.3)))      # deep down, both gloves drawn to the chest
STEP = m.fig(.27, (0, -.46), 0, 28, 0, 8, -10, (0, 0, 0), (.20, -.95, 8, 0, -10), (-.24, .22, -16, 0, 40), ((.27, -.06, 1.12), (-.5, 0, 1), (-.5, -1, 0), (1, .9, -.3)), ((-.27, -.02, 1.10), (.5, 0, 1), (.5, -1, 0), (-1, .6, -.4)))
FLY = m.fig(.04, (0, -1.38), .34, 40, 0, -6, 4, (-4, 0, 0), (.20, -.86, 6, .30, 62), (-.24, -1.60, -6, .62, 26), ((.17, -1.12, 1.52), (-.35, 0, 1), (-.25, -1, 0), (1, .1, -.5)), ((-.17, -1.12, 1.52), (.35, 0, 1), (.25, -1, 0), (-1, .1, -.5)))
LAND = m.fig(.38, (0, -1.55), 0, 30, 0, 0, 0, (0, 0, 0), (.34, -1.60, 16), (-.34, -1.42, -16, 0, 12), ((.42, -.72, 1.12), *UPF(1), (1, .1, -.8)), ((-.42, -.72, 1.12), *UPF(-1), (-1, .1, -.8)))
back = lambda y, q, up_: m.fig(.20, (q * .05, y), 0, 16, q * 2, 0, 0, (0, 0, 0), (.30, y + (-.16 if q > 0 else .20), 14, 0 if q > 0 else up_, 0 if q > 0 else 18), (-.30, y + (.20 if q > 0 else -.16), -14, up_ if q > 0 else 0, 18 if q > 0 else 0),
                                ((.50, -.42, 1.28), *UPF(1), (1, .1, -.8)), ((-.50, -.42, 1.28), *UPF(-1), (-1, .1, -.8)))
m.play('attack', L, {8: COIL(), 13: COIL(.05), 20: STEP, H: FLY, 35: LAND, 44: guard(.24, (0, -1.50), 18), 54: back(-1.10, 1, .10), 64: back(-.65, -1, .10), 74: back(-.22, 1, .08), L: READY},
       S('fx_flash', (H - 1, .3), (H + 2, 1.15), (H + 8, .9), (H + 11, .05)), hit=H)

# the save: a leap to his left, both gloves high, the shot sticks in them; he comes down with it and hugs it
L = 74
DIP = guard(.38, (-.10, 0), 24, .50, 1.06, side=-4)
SAVE = m.fig(.0, (.62, -.05), .34, 4, 25, 0, 0, (0, -8, 0), (.98, .02, 14, .20, 34), (-.02, .06, -10, .10, 46), ((.86, -.40, 2.22), (-.75, 0, .65), (-.35, -1, .1), (1, .4, .2)), ((.50, -.46, 2.36), (.75, 0, .65), (.35, -1, .1), (-.6, -.2, .6)))
DOWN = m.fig(.34, (.55, -.02), 0, 24, 6, 0, 0, (10, 0, 0), (.93, .0, 20), (.12, .06, -18, 0, 8), ((.13, -.42, 1.40), (.1, -.2, 1), (-.75, .65, 0), (1, .2, -.6)), ((-.13, -.42, 1.30), (-.1, -.2, 1), (.75, .65, 0), (-1, .2, -.6)))
HUG = lambda z=0.: m.fig(.30 + z, (.50, 0), 0, 22, 3, 0, 0, (8, 0, 0), (.90, .0, 20), (.10, .04, -18), ((.12, -.41, 1.40 - z), (.1, -.2, 1), (-.75, .65, 0), (1, .2, -.6)), ((-.12, -.41, 1.31 - z), (-.1, -.2, 1), (.75, .65, 0), (-1, .2, -.6)))
B1 = (1.32, -.60, 2.48)
m.play('defend', L, {6: DIP, 13: SAVE, 17: SAVE, 25: DOWN, 32: HUG(), 40: HUG(.02), 48: HUG(), 60: m.fig(.20, (.22, 0), 0, 16, 0, 0, 0, (0, 0, 0), (.62, .02, 18), (-.20, .02, -18, .08, 14), ((.46, -.44, 1.22), *UPF(1), (1, .1, -.8)), ((-.46, -.44, 1.22), *UPF(-1), (-1, .1, -.8))), L: READY},
       merge(S('fx_ball', (4, 1.1, (.55, -5.4, 1.5)), (12, 1.1, B1), (17, 1.1, B1), (25, 1., (.55, -.66, 1.42)), (32, 1., (.50, -.62, 1.42)), (48, .95, (.50, -.62, 1.42)), (55, .05, (.50, -.7, 1.42))), S('fx_ward', (12, .2), (17, .95), (44, 1.), (50, .1))), guard=(12, 46))
m.kneel()
# summon: he kneels on one knee; the ball comes to him quietly, he takes it to his chest, looks up, and stands up behind it.
GOT = lambda hz, hy=-.46: (((.15, hy, hz), (.1, -.1, 1), (-.8, .5, 0), (1, .2, -.6)), ((-.15, hy, hz), (-.1, -.1, 1), (.8, .5, 0), (-1, .2, -.6)))
E, C_ = 72, 26
knee = lambda lean, up=0., nod=0., hands=None, low=.64: m.fig(low, (0, .10), up, lean, 0, 0, 0, (nod, 0, 0), (.26, -.30, 14, up, 0), (-.22, .62, -12, up, 58), *hands)
OPEN = lambda hz, hx=.27, hy=-.62, up=0.: (((hx, hy, hz + up), *UPF(1), (1, .1, -.7)), ((-hx, hy, hz + up), *UPF(-1), (-1, .1, -.7)))
RISE = m.fig(.40, (0, .06), 0, 26, 0, 0, 0, (4, 0, 0), (.30, -.24, 14, 0, 0), (-.27, .48, -14, 0, 46), *GOT(1.16, -.44))
m.play('summon', E, {0: knee(20, -.95, 10, OPEN(1.00, up=-.95)), 7: knee(20, -.42, 10, OPEN(1.00, up=-.42)), 14: knee(16, 0, 4, OPEN(1.10)), 21: knee(12, 0, 0, OPEN(1.22)), C_: knee(12, 0, 0, GOT(1.20, -.60)), 32: knee(17, 0, 10, GOT(1.02, -.46), .655), 41: knee(18, 0, 6, GOT(1.02, -.46), .65),
                     52: RISE, 62: guard(.20, (0, 0), 16, hz=1.30, hx=.46), E: READY},
       S('fx_ball', (12, .9, (0, -2.9, 1.05)), (19, 1.0, (0, -1.7, 1.50)), (C_, 1.05, (0, -.70, 1.34)), (32, 1.05, (0, -.52, 1.16)), (41, 1.05, (0, -.52, 1.16)), (52, 1., (0, -.56, 1.26)), (60, .05, (0, -.60, 1.30))), step=1)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.05, shift=(-0.021, -0.009)), ao_tint='#4a2030', ao=0 if '--draft' in sys.argv else .5, soft=1)
