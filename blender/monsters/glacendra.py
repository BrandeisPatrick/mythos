"""Glacendra, Rider of the Long Winter: Rimelda and Frostvane grown into one. The body of the dragon carries the warrior where its neck was: four legs, two
wings with frost ferns, a tail with the ice vane; above it her breastplate of ice, the crowned helmet and a glaive as long as a mast."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

duel()

E = ICE
m = Knight('glacendra', 'Glacendra, Rider of the Long Winter', H=4.0, build=dict(mix=.45, wide=1.14, legs=1.085, jaw=.2, heads=7.5, arm=1.10), deck='Dragon', role='fusion', attribute='WATER', type='Dragon', level=8, atk=3000, defense=2600, accent='#8fe8ff', range='melee', reach=4.4,
           lore='On the last night of the year the archer went out to the wyvern, and in the morning one set of tracks led back. It has four feet and the stride of someone who is no longer in a hurry.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=150, right=150)
HZ, HY = P['hips'][2], P['hips'][1]

# ---------------------------------------------------------------- the dragon below: bones
SP = np.array([(0, 4.35, .55), (0, 3.65, .48), (0, 2.95, .66), (0, 2.35, 1.00), (0, 1.80, 1.30), (0, 1.15, 1.40), (0, .52, 1.40), (0, .02, 1.62), (0, HY + .02, HZ - .05), (0, HY, HZ + .62 * U)])
SR = np.array([(.03, .03), (.085, .08), (.13, .125), (.20, .20), (.33, .35), (.37, .41), (.42, .48), (.43, .46), (.44, .38), (.375, .30)])
m.bone('croup', SP[5], SP[4], 'hips')
TAIL = m.chain('tail', SP[4::-1], 'croup')
m.bone('withers', SP[6], SP[7], 'hips')
HL = (A(.27, 1.55, 1.26), A(.50, 1.18, .86), A(.50, 1.68, .42), A(.52, 1.45, .10))
FL_ = (A(.30, .12, 1.26), A(.50, .34, .84), A(.50, .02, .44), A(.51, -.14, .10))
hind, front_ = leg_bones(m, 'h', HL, 'croup'), leg_bones(m, 'f', FL_, 'withers')
W = dict(shoulder=A(.30, .62, 1.70), elbow=A(1.12, 1.05, 2.42), wrist=A(1.78, .62, 3.25), tips=[A(3.45, 1.30, 3.95), A(3.45, 2.25, 3.05), A(2.80, 2.95, 2.15)], trail=A(1.55, 2.75, 1.65), flank=A(.26, 1.75, 1.62), bow=(0, 0, .16))
W = {k: ([W['shoulder'] + (t - W['shoulder']) * 1.22 for t in v] if k == 'tips' else v if k in ('bow', 'shoulder', 'flank') else W['shoulder'] + (v - W['shoulder']) * 1.22) for k, v in W.items()}
wing_bones(m, W, 'withers')
for n, b in list(m.bones.items()):
    if n.endswith('.L') and n[:-2] + '.R' not in m.bones:
        f = A(-1, 1, 1); m.bones[n[:-2] + '.R'] = (b[0] * f, b[1] * f, b[2][:-2] + '.R' if b[2].endswith('.L') else b[2])


def frost(t, c):
    """The broad field of ice down the back; it runs on up her spine."""
    y = (c.v * .5) % 1; k = (c.k == 0)
    w = (.92 - .34 * y) * sm(c.s, .0, .08)
    e = (w - c.aa) * c.r
    t.paint(t.ramp(c.s, [(0, E['k3']), (.2, E['k1'])]), sm(c.s + .03 * cos(c.aa * 5), .22, .14) * k)
    t.shade(.8, t.band(e, .0, .030, .006) * k, '#2a0430')
    p = t.soft(e - .008, .006) * k
    t.paint(t.ramp(y, [(0, E['k3']), (.35, E['k2']), (1, E['k1'])]), p).raise_(.018, p * (1 - y))
    sign(t, (.44, .18, 1.46), (1, -.12, .22), size=.38, col=E['k3'], edge=E['deep'])


ft = dict(r=.085, L=.30, claw_l=.20, cl=(E['deep'], E['k1'], E['k3']))
beast(m, SP, SR, [*TAIL[::-1], 'croup', 'croup', 'withers', 'hips', 'hips'],
      [dict(name='h', pts=HL, r=[(.24, .30), (.22, .29), (.145, .165), (.12, .145), (.082, .088), (.086, .086)], foot=dict(ft, yaw=8), n=(1, -.3, .2)),
       dict(name='f', pts=FL_, r=[(.22, .26), (.19, .23), (.135, .145), (.115, .125), (.085, .088), (.088, .088)], foot=dict(ft, yaw=8), n=(1, -.3, .2))],
      lambda sk: hide(sk, E, glove=(E['deep'], .50), over=frost, belly=('#16315c', '#4a8cc4', '#a8dcf4')), tris=15000, extra=[ball((.20, .30, .22), 16, 10).move(q * .28, .66, 1.60) for q in (1, -1)])


wing(m, W, wing_skin((C1, C2, '#e8606a'), hem=E['k3'], over=ferns(E), veins=6), E, r=.064, bone_paint=horn((E['k1'], E['k2'], E['k3']), .001), scallop=.19)
for a, L in ((-34, .62), (0, .86), (34, .62)):
    d = unit(A(sin(math.radians(a)), cos(math.radians(a)), .10))
    g = petal(SP[0] - d * .10, d, UP, L, .32, -14, bud(12, .85, .25, .5), .05, .15, 12, 0, .015)

    def fan(t):
        t.paint(t.ramp(t.z / .75, [(0, C2), (.35, E['k1']), (1, E['k3'])])).light(.5, sm(np.abs(t.x), .020, .006)).shade(.5, sm(np.abs((t.z * 8 + np.abs(t.x) * 7) % 1 - .5), .12, .04), E['deep'])
    m.add(g.use('bone').surface('smooth').brush(fan), TAIL[-1])

# ---------------------------------------------------------------- the warrior above
WHITE = (E['k0'], E['k1'], '#d4eef8', '#ffffff')


def breast(t, k):
    """White plate; the belly plates of the dragon climb to her collar, its keel runs up her spine into the horns; one heart of ice between them."""
    x, y, z = t.wx, t.wy, t.wz
    zc = P['chest'][2]; v = (z - zc) / U; ax = np.abs(x)
    fr_ = (t.n[:, 1] < .1)
    w = (.30 + .16 * sm(v, -.6, .9)) * U
    pm = t.soft(w - ax, .005)
    t.shade(.8, t.band(w - ax, -.004, .030, .005), E['deep'])
    q = (v * 1.9 + ax / U * (1.2 * fr_ - 1.1 * (1 - fr_))) % 1
    t.paint(t.ramp(q, [(0, C0), (.2, C2), (1, C3)]), pm * fr_).paint(t.ramp(q, [(0, E['k0']), (.3, E['k1']), (1, E['k2'])]), pm * (1 - fr_)).raise_(.012, pm * q)
    d = np.hypot(x / (.17 * U), (v - .42) * U / (.23 * U))
    t.paint(E['deep'], sm(d, 1.25, 1.12) * fr_).paint(t.ramp(d, [(0, '#ffffff'), (.5, E['eye']), (1, '#3fb0e8')]), sm(d, 1.0, .92) * fr_).raise_(.012, sm(d, 1.0, .5) * fr_)


armour(m, dict(E), trim=C2, mail_n=15, legs=False, shoulders=.62, layers=1, cols=WHITE, over=breast)
dragon_helm(m, E, [([(.20, -.06, .44), (.28, .20, .80), (.36, .66, 1.10), (.46, 1.26, 1.20)], .100), ([(.34, .02, .30), (.58, .26, .48), (.80, .66, .58), (.96, 1.12, .52)], .078), ([(.40, .10, .06), (.64, .32, .08), (.82, .62, .04), (.94, .96, -.06)], .058)], cols=(E['k0'], E['k1'], '#d4eef8', '#ffffff'))
NAVY = ('#0e1c3a', '#1c3f74', '#4a8cc4', '#c4ecfa')
regalia(m, E, 1.08, ((1.0, .55, .95, 1.75, .92), (1.0, .25, .30, 1.30, .84)), collar=1.15, hips=0, elbow=.95, legs=False, trim=E['k3'], gem=E['k2'], cols=NAVY)
for a, L in ((0, 1.75), (52, 1.6), (-52, 1.6), (104, 1.5), (-104, 1.5), (156, 1.3), (-156, 1.3)):       # her armour runs on over the shoulders of the dragon: here the two are one
    r = math.radians(a); n = A(sin(r), -cos(r), .15)
    m.add(scute(A(sin(r) * .66 * U, HY - cos(r) * .56 * U, HZ + .50 * U), A(n[0] * .42, n[1] * .42, -1), n, L * U, .86 * U, E, bend=-8, curl=22, cols=NAVY, trim=E['k3'], base=.7, wide=.4, thick=.05 * U), 'hips')
at = m.belt(103.5, .13, .10, C1, trim=E['k3'], thick=.04)
m.jewel(at, .10, E['k1'], E['k3'], 0, 1.2, 'hips')

# ---------------------------------------------------------------- the glaive: the bow of ice horns, straightened
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f, s=0: G + (AX * a + FW * f + PN * s) * U
shaft = tube([bp(-3.6, 0), bp(-1.2, 0), bp(1.2, 0), bp(3.1, 0)], .058 * U, 12, 6, sharp=180)


def sh(t):
    y = (t.z / (.52 * U)) % 1
    t.paint(t.ramp(y, [(0, C0), (.5, C1), (1, C2)])).paint(E['k2'], t.soft(.10 - y, .01)).raise_(.006, y)


m.add(shaft.use('bone').surface('smooth').brush(sh), 'hand.R')


def blade_(t):
    a = (t.w - G) @ AX / U; f = (t.w - G) @ FW / U
    k = sm(a, 3.0, 5.6)
    t.paint(t.ramp(k, [(0, E['k1']), (.25, E['k2']), (.7, E['k3']), (1, E['k3'])]))
    e = np.abs(f - (.10 - .34 * k ** 2) - .02)
    t.light(.7, sm(e, .035, .012), '#f2fcff').shade(.4, sm(np.abs(e - .07), .022, .008), E['k0'])
    y = np.abs(((a * 2.2 + np.abs(f) * 2.4) % 1) - .5)
    t.paint(E['k0'], sm(y, .10, .04) * sm(a, 4.6, 3.4) * .5)


for s_, L_ in ((1, 1.0), (-1, .42)):
    q = np.linspace(0, 1, 15)
    Pb = np.array([bp(s_ * (2.95 + 2.75 * L_ * k), .10 - .34 * k ** 2) for k in q]) if s_ > 0 else np.array([bp(-3.4 - 1.3 * k, 0) for k in q])
    wd = (.10 + .34 * np.sin(pi * np.minimum(q * .92 + .08, 1)) ** .8) * U * (1 if s_ > 0 else .45)
    g = sweep(Pb, PN, np.maximum(wd * (1 - q ** 6), .004), .055 * U * (1 - .7 * q), 0, 12)
    m.add((g.paint(E['k2']).use('glow:' + E['k2']) if s_ > 0 else g.use('bone')).surface('smooth').brush(blade_), 'hand.R')
for f0, l_ in ((1, .95), (-1, .6)):                                                          # two horns at the root of the blade
    m.add(curve_horn([bp(2.85, 0), bp(3.1, f0 * .28), bp(3.45, f0 * .48), bp(3.4 + l_, f0 * .52)], .085 * U, 10, 5).brush(horn((E['k0'], E['k1'], E['k3']), 5)), 'hand.R')
m.add(ball(.12 * U, 16, 10).move(*bp(2.9, 0)).paint(E['k1']).use('gem'), 'hand.R')

# ---------------------------------------------------------------- posture
SH = P['shoulder'][2] / U
SH_AT = A(1.05, 0, 0)


def pose(hips=(0, 0, 0), rot=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), at=(-1.05, -.75, 0), al=(.1, -.25, .97), palm=(1, .2, 0), left=None, wings=(0, 0, 0), dr=(0, 0), grip2=None, pole=(-.9, .6, -.4)):
    """The glaive is given by the place of the right hand (heads, z from the shoulder) and its direction; the left hand holds it at grip2 or goes to left."""
    p = {'hips': dict(loc=tuple(np.array(hips)), rot=rot), 'spine': spine, 'chest': chest, 'neck': neck, 'head': head, 'croup': (dr[0], 0, 0), 'withers': (dr[1], 0, 0)}
    for q, n in ((1, '.L'), (-1, '.R')):
        m.place(p, 'leg' + n, A(q * .15, HY, .3), (q * .2, -1, 0), 0)
    D = np.array(m._D(p, 'chest') @ Vector(P['shoulder'] * [0, 1, 1]))
    al = unit(al)
    h = D + A(*at) * U
    m.hold(p, -1, h, al, palm, pole)
    if grip2 is not None:
        m.hold(p, 1, h + al * grip2 * U, al, (-np.asarray(palm, float)), (.9, .4, -.7))
    else:
        l_ = left or ((1.25, -.70, -1.35), (.2, -.9, .3), (-1, .1, -.2))
        m.hold(p, 1, D + A(*l_[0]) * U, l_[1], l_[2], (.9, .6, -.5))
    a, f, s = wings
    a = a * (.3 if a < 0 else 1.7)
    for k, v in {**both('warm', 0, a - 30, s - 3), **both('wfore', 0, f, 0), **both('whand', 0, f * .8, 0), **both('wf1b', 0, a * .2, 0), **both('wf2b', 0, a * .22, 0), **both('wf3b', 0, a * .24, 0)}.items():
        p[k] = v['rot']
    p['shout'] = dict(scale=.001)
    return p


READY = pose(spine=(7, 0, -4), chest=(6, 0, -8), neck=(-4, 0, 2), head=(-6, 0, 8), at=(-1.15, -.85, -.10), al=(.24, -.42, .88))
m.stance(READY)
FT = {k: {} for k in (*hind, *front_)}
SOFT = [dict(bones=TAIL, w=.34, gain=.8, amp=2.4, axis=(0, 0, 1), most=30)]
IC = (E['k3'], E['k2'], '#4f9fd8')
fx_ring(m, 'fx_ring', IC, 1.0)
fx_shards(m, 'fx_ice', IC, 9, .95, 1.9, 4)
fx_shards(m, 'fx_ice2', IC, 7, .60, 1.2, 9)
fx_shards(m, 'fx_ice3', IC, 7, .60, 1.2, 12)
fx_arc(m, 'fx_cut', IC, 3.1, -70, 78, .55)
for i in range(5):
    fx_shards(m, f'fx_wall{i}', IC, 5, .48, 2.1 + .35 * (i in (1, 3)) + .5 * (i == 2), 20 + i, lean=.25)


def go(name, L, poses, K=None, feet=FT, live=None, **k):
    m.play(name, L, poses, merge(K or {}), planter(m, L, feet, live), SOFT, **k)


go('idle', 90, {0: READY, 45: pose(hips=(0, 0, -.045), spine=(-3, 0, -4), chest=(-4, 0, -6), head=(5, 0, 5), at=(-1.05, -.75, .03), wings=(-7, 4, 5))}, loop=True, step=3)

ATT, HIT = 78, 36
REAR = pose(hips=(0, .45, .42), rot=(-27, 0, 0), spine=(-2, 0, -4), chest=(-4, 0, -10), neck=(6, 0, 6), head=(14, 0, 8), at=(-1.10, .40, .80), al=(-.55, .35, .76), palm=(.8, -.5, .1), grip2=.9, wings=(-30, -8, 16), dr=(10, 0))
REAR2 = pose(hips=(0, .40, .40), rot=(-24, 0, 0), spine=(-2, 0, -8), chest=(-2, 0, -20), neck=(6, 0, 10), head=(12, 0, 16), at=(-1.35, .30, .20), al=(-.90, .30, .34), palm=(.5, -.6, .4), grip2=.9, wings=(-34, -8, 18), dr=(10, 0))
LOW = dict(spine=(16, 0, 8), chest=(20, 0, 22), neck=(-12, 0, -10), head=(-14, 0, -14))
SIDE = pose(hips=(0, -.40, -.16), rot=(6, 0, 0), spine=(12, 0, 0), chest=(16, 0, -8), neck=(-10, 0, 0), head=(-12, 0, 0), at=(-1.10, -1.20, -.95), al=(-.72, -.69, -.05), palm=(.2, .1, -1), grip2=-.95, wings=(12, 4, -8), dr=(0, 0))
HITP = pose(hips=(0, -.66, -.26), rot=(8, 0, 0), **LOW, at=(-.40, -1.60, -1.20), al=(.22, -.97, -.05), palm=(.2, .1, -1), grip2=-.95, wings=(18, 6, -14), dr=(-3, 0))
THRU = pose(hips=(0, -.62, -.24), rot=(7, 0, 0), spine=(14, 0, 18), chest=(17, 0, 44), neck=(-10, 0, -22), head=(-12, 0, -30), at=(.05, -1.45, -1.15), al=(.80, -.60, -.02), palm=(.2, .2, -1), grip2=-.95, wings=(12, 4, -10), dr=(-3, 0))
AFT = pose(hips=(0, -.50, -.18), rot=(5, 0, 0), spine=(8, 0, 24), chest=(10, 0, 56), neck=(-6, 0, -26), head=(-8, 0, -38), at=(.05, -1.25, -.75), al=(.98, -.10, .16), palm=(.1, .3, -1), grip2=-.95, wings=(4, 0, -4), dr=(-2, 0))
fh = {front_[0]: {8: (0, 0, 0), 18: (.0, -.35, .95, -35), 26: (0, -.55, .85, -30), 33: (0, -1.05, 0), 52: (0, -1.05, 0), 62: (0, -.4, .22, 10), 69: (0, 0, 0)},
      front_[1]: {6: (0, 0, 0), 16: (.0, -.30, .80, -35), 26: (0, -.45, .70, -30), 35: (0, -.80, 0), 56: (0, -.80, 0), 66: (0, -.3, .20, 10), 73: (0, 0, 0)}, hind[0]: {}, hind[1]: {}}
K = {}
show(K, 'fx_cut', (HIT - 3, .75, off((0, -1.7, 1.55)), (0, 4, -62)), (HIT - 1, 1.0, off((0, -1.9, 1.45)), (0, 3, -22)), (HIT + 1, 1.04, off((0, -1.95, 1.42)), (0, 2, 18)), (HIT + 4, (1.06, 1.06, .6), off((0, -1.95, 1.40)), (0, 0, 62)), (HIT + 6, (1.06, 1.06, .05), off((0, -1.95, 1.40)), (0, 0, 78)))
for i, n in enumerate(('fx_ice3', 'fx_ice', 'fx_ice2')):                  # the ice springs up one after another, along the way of the blade
    p = [(-1.2, -4.4, 0), (0, -4.7, 0), (1.3, -4.2, 0)][i]; h = HIT - 1 + 2 * i
    show(K, n, (h, (.7, .1, .7), off(p)), (h + 5, 1.08, off(p)), (h + 8, 1, off(p)), (h + 16, 1, off(p)), (h + 23, (1, .02, 1), off(p)))
go('attack', ATT, {16: REAR, 25: REAR2, HIT - 3: SIDE, HIT: HITP, HIT + 3: THRU, HIT + 7: AFT, 50: AFT, 62: pose(hips=(0, -.12, -.10), spine=(3, 0, 6), chest=(3, 0, 12), neck=(-4, 0, -4), head=(-6, 0, 0), at=(-.75, -1.05, -.35), al=(.50, -.55, .66))}, K, fh, step=1, hit=HIT)

DEF = 68
GUARD = pose(hips=(0, .12, -.30), rot=(3, 0, 0), spine=(4, 0, 0), chest=(5, 0, 0), neck=(-2, 0, 0), head=(-4, 0, 0), at=(-.95, -1.15, -.55), al=(.95, -.05, .30), palm=(0, -1, .1), grip2=1.9, wings=(30, 14, -26))
K = {}
for i in range(5):
    a = math.radians((i - 2) * 24); p = (3.0 * sin(a), .75 - 3.0 * cos(a), 0); q = 9 + 2 * abs(i - 2)
    show(K, f'fx_wall{i}', (q, (.6, .05, .6), off(p)), (q + 5, 1.06, off(p)), (q + 8, 1, off(p)), (48, 1, off(p)), (55, (1, .02, 1), off(p)))
go('defend', DEF, {13: GUARD, 48: GUARD}, K, guard=(15, 48))

SUM = 72
air = {k: {0: None, 20: None, 25: (0, 0, 0)} for k in FT}
UPW, DNW = pose(at=(-1.1, -.6, -.2), wings=(-36, -8, 0), dr=(8, 6)), pose(at=(-1.1, -.6, -.2), wings=(30, 8, 0), dr=(-8, -4))
LAND = pose(hips=(0, .05, -.40), rot=(4, 0, 0), spine=(8, 0, 0), chest=(8, 0, 0), head=(0, 0, 0), at=(-1.15, -.7, -.35), wings=(20, 8, 0))
SHOW = pose(hips=(0, .12, .06), rot=(-9, 0, 0), spine=(-4, 0, -4), chest=(-6, 0, -8), head=(6, 0, 8), at=(-1.10, -.35, .95), al=(-.25, -.15, .95), wings=(-26, -8, 8))
# Begin with the rider close to the withers and the wings swept back.
# The first downstroke lifts both off their print before the existing landing.
FOLD = pose(hips=(0,.02,-.36), rot=(7,0,0), spine=(9,0,0), chest=(7,0,-6), neck=(5,0,0),
            head=(-5,0,6), at=(-1.06,-.81,-.32), wings=(37,19,44), dr=(3,7))
UNFURL = pose(hips=(0,.02,-.12), spine=(6,0,0), head=(-5,0,4), at=(-1.1,-.69,-.31),
              wings=(-29,-2,22), dr=(6,5))
K = {0: {'root': dict(loc=(0, .34, .08))}, 6: {'root': dict(loc=(0, .56, .61))},
     12: {'root': dict(loc=(0, .67, 2.69))}, 17: {'root': dict(loc=(0, .3, 1.1))}, 24: {'root': dict(loc=(0, 0, 0))}}
show(K, 'fx_ring', (24, .5, off((0, .6, .03))), (35, 2.8, off((0, .6, .03))), (41, 3.0, off((0, .6, -.05))))
for i, n in enumerate(('fx_ice2', 'fx_ice3', 'fx_wall0', 'fx_wall4')):
    p = [(1.7, 1.6, 0), (-1.7, 1.5, 0), (1.5, -1.0, 0), (-1.5, -.9, 0)][i]
    show(K, n, (26 + i, (.4, .05, .4), off(p)), (31 + i, .7, off(p)), (50, .68, off(p)), (58, (.7, .02, .7), off(p)))
go('summon', SUM, {0: FOLD, 6: UNFURL, 11: DNW, 17: UPW, 24: DNW, 30: LAND, 44: SHOW, 56: SHOW, SUM: READY}, K, air, step=1)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-7, zoom=1.12), ao_tint='#3a1030')
