"""Glacendra, Rider of the Long Winter: Rimelda and Frostvane grown into one. The body of the dragon carries the warrior where its neck was: four legs, two
wings with frost ferns, a tail with the ice vane; above it her breastplate of ice, the crowned helmet and a glaive as long as a mast."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = ICE
m = Knight('glacendra', 'Glacendra, Rider of the Long Winter', H=3.0, build='f', deck='Dragon', role='fusion', attribute='WATER', type='Dragon', level=8, atk=3000, defense=2600, accent='#8fe8ff', range='melee', reach=4.0,
           lore='On the last night of the year the archer went out to the wyvern, and in the morning one set of tracks led back. It has four feet and the stride of someone who is no longer in a hurry.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=150, right=150)
SK = m.axes(15)
HZ, HY = P['hips'][2], P['hips'][1]

# ---------------------------------------------------------------- the dragon below: bones
SP = np.array([(0, 4.35, .55), (0, 3.65, .48), (0, 2.95, .66), (0, 2.35, 1.00), (0, 1.80, 1.30), (0, 1.15, 1.40), (0, .55, 1.36), (0, .08, 1.40), (0, HY - .03, 1.72)])
SR = np.array([(.03, .03), (.085, .08), (.13, .125), (.20, .20), (.33, .35), (.37, .41), (.41, .47), (.40, .44), (.29, .24)])
m.bone('croup', SP[5], SP[4], 'hips')
TAIL = m.chain('tail', SP[4::-1], 'croup')
m.bone('withers', SP[6], SP[7], 'hips')
HL = (A(.27, 1.55, 1.26), A(.50, 1.18, .86), A(.50, 1.68, .42), A(.52, 1.45, .10))
FL_ = (A(.30, .12, 1.26), A(.50, .34, .84), A(.50, .02, .44), A(.51, -.14, .10))
hind, front_ = leg_bones(m, 'h', HL, 'croup'), leg_bones(m, 'f', FL_, 'withers')
W = dict(shoulder=A(.30, .62, 1.70), elbow=A(1.12, 1.05, 2.42), wrist=A(1.78, .62, 3.25), tips=[A(3.45, 1.30, 3.95), A(3.45, 2.25, 3.05), A(2.80, 2.95, 2.15)], trail=A(1.55, 2.75, 1.65), flank=A(.26, 1.75, 1.62), bow=(0, 0, .16))
wing_bones(m, W, 'withers')
for n, b in list(m.bones.items()):
    if n.endswith('.L') and n[:-2] + '.R' not in m.bones:
        f = A(-1, 1, 1); m.bones[n[:-2] + '.R'] = (b[0] * f, b[1] * f, b[2][:-2] + '.R' if b[2].endswith('.L') else b[2])


def frost(t, c):
    y = (c.v * .5) % 1
    w = (.155 - .10 * y) * 2.4 * sm(c.s, .02, .12) * sm(c.s, .93, .84)
    e = (w - c.aa) * c.r
    t.shade(.8, t.band(e, .0, .030, .006) * (c.k == 0) * (w > .02), '#2a0430')
    p = t.soft(e - .008, .006) * (c.k == 0)
    t.paint(t.ramp(y, [(0, E['k3']), (.35, E['k2']), (1, E['k1'])]), p).raise_(.018, p * (1 - y))
    sign(t, (.44, .18, 1.36), (1, -.12, .22), size=.38, col=E['k3'], edge=E['deep'])


ft = dict(r=.085, L=.30, claw_l=.20, cl=(E['deep'], E['k1'], E['k3']))
beast(m, SP, SR, [*TAIL[::-1], 'croup', 'croup', 'withers', 'hips'],
      [dict(name='h', pts=HL, r=[(.24, .30), (.22, .29), (.145, .165), (.12, .145), (.082, .088), (.086, .086)], foot=dict(ft, yaw=8), n=(1, -.3, .2)),
       dict(name='f', pts=FL_, r=[(.22, .26), (.19, .23), (.135, .145), (.115, .125), (.085, .088), (.088, .088)], foot=dict(ft, yaw=8), n=(1, -.3, .2))],
      lambda sk: hide(sk, E, glove=(E['deep'], .50), over=frost), tris=15000, extra=[ball((.20, .30, .22), 16, 10).move(q * .28, .66, 1.60) for q in (1, -1)])


def ferns(t, a, u, P_, mm):
    x = np.abs(a - .5)
    st = sm(x, .016, .009) * sm(u, .30, .36) * sm(u, .97, .93)
    y = (u * 9 + x * 5.5) % 1
    br = sm(np.abs(y - .5), .13, .07) * sm(x, .02 + .34 * sm(u, .34, .62), .0) * sm(u, .36, .42) * (x < .30)
    t.paint(E['k3'], np.maximum(st, br) * .92).raise_(.005, np.maximum(st, br))
    t.paint(E['k2'], sm(u, .84, .99) * .75 * (1 - np.maximum(st, br)))


wing(m, W, wing_skin((C1, C2, '#e8606a'), hem=E['k3'], over=ferns, veins=6), E, r=.064, bone_paint=horn((E['k1'], E['k2'], E['k3']), .001), scallop=.19)
for a, L in ((-34, .62), (0, .86), (34, .62)):
    d = unit(A(sin(math.radians(a)), cos(math.radians(a)), .10))
    g = petal(SP[0] - d * .10, d, UP, L, .32, -14, bud(12, .85, .25, .5), .05, .15, 12, 0, .015)

    def fan(t):
        t.paint(t.ramp(t.z / .75, [(0, C2), (.35, E['k1']), (1, E['k3'])])).light(.5, sm(np.abs(t.x), .020, .006)).shade(.5, sm(np.abs((t.z * 8 + np.abs(t.x) * 7) % 1 - .5), .12, .04), E['deep'])
    m.add(g.use('bone').surface('smooth').brush(fan), TAIL[-1])

# ---------------------------------------------------------------- the warrior above
m.shell(lambda c: lo(c.headless, 140.6 - c.z, c.z - 88), .010, C2, None, mat='skin', relax=1, art=mail(SK, E, front=(E['k0'], E['k2'], E['k3'])))


def breast(t, k):
    x, y, z = t.wx, t.wy, t.wz
    zc = P['chest'][2]; v = (z - zc) / U
    w = (.10 + .26 * sm(v, -.6, .9)) * U
    fr_ = (t.n[:, 1] < .1)
    pm = t.soft(w - np.abs(x), .005) * fr_
    t.shade(.8, t.band(w - np.abs(x), -.004, .026, .005) * fr_, INK)
    q = (v * 2.2 + np.abs(x) / U * 1.5) % 1
    t.paint(t.ramp(q, [(0, E['k1']), (.2, E['k2']), (1, E['k3'])]), pm).raise_(.010, pm * q)
    sign(t, (0, y.max(), zc + .42 * U), (0, 1, .1), size=.95 * U, col=E['k3'], edge=E['deep'], mirror=False)


bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8.0, 0) ** 1.35
m.shell(lambda c: lo(c.z - 109.5 + .5 * np.maximum(9 - c.ax, 0) * (c.y < 0), bust(c), c.trunk + 1), .042, C2, E['k2'], mat='bone', relax=14, trim_r=.012, art=lacquer(E, over=breast))
m.shell(lambda c: lo((c.fo - .16) * 24, (1.02 - c.fo) * 24, c.arm), .036, C2, E['k2'], mat='bone', lift=lambda c: .07 * smoothstep(c.fo, .55, .16), art=lacquer(E, lo_=P['wrist'][2], hi_=P['elbow'][2]))
gaunt = lacquer(E, cols=(E['deep'], C0, C1, C2))
m.shell(lambda c: lo(c.hand + 1.5, 60), .018, C0, None, mat='skin', relax=1, art=gaunt)
m.gorget((C0, C2), 1, E['k2'], point=2.6)
for q in (1, -1):
    dome(m, q, E, .56, 3)
dragon_helm(m, E, [([(.20, -.06, .44), (.28, .20, .86), (.34, .62, 1.28), (.42, 1.22, 1.56)], .100), ([(.34, .02, .30), (.58, .26, .54), (.80, .64, .74), (.98, 1.10, .80)], .078), ([(.40, .10, .06), (.64, .32, .08), (.82, .62, .04), (.94, .96, -.06)], .058)])


def apron(t):                                                                                # where she becomes the dragon: great scales, one over the other
    a = np.arctan2(t.wx, -(t.wy - HY)); v = (HZ + .35 * U - t.wz) / (.30 * U)
    r, rim, n = tiles(t, a / (2 * pi) * 14, -v * 1.6, 7)
    k = sm(v, 0, 4.6)
    t.paint(t.ramp(k, [(0, C1), (.5, C2), (1, C3)])).shade(.6, rim, '#3a0424').light(.3, sm(r, .55, .95), '#ff9c84').raise_(.011, r)


m.skirt(100, 1.45, .62, gap=0, pleats=8, deep=.03, col=(C1, C2), trim=E['k2'], inside=C0, line=False, off=.07, nb=8, seg=72, hem=lambda a: 1 + .16 * cos(a * 8) + .10 * cos(a))
[g for g in m.parts if g.mat == 'cloth'][-1].use('skin').surface('smooth').brush(apron)
m._sk = []                                                                                   # no legs below: the skirt stays where it is
at = m.belt(101.0, .11, .06, C0, trim=E['k2'], thick=.03)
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
    m.add(g.use('bone').surface('smooth').brush(blade_), 'hand.R')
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
    for k, v in {**both('warm', 0, a, s), **both('wfore', 0, f, 0), **both('whand', 0, f * .8, 0), **both('wf1b', 0, a * .2, 0), **both('wf2b', 0, a * .22, 0), **both('wf3b', 0, a * .24, 0)}.items():
        p[k] = v['rot']
    p['shout'] = dict(scale=.001)
    return p


READY = pose(spine=(-2, 0, -4), chest=(-2, 0, -6), head=(4, 0, 6))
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

ATT, HIT = 74, 36
REAR = pose(hips=(0, .45, .42), rot=(-27, 0, 0), spine=(-2, 0, -10), chest=(-4, 0, -22), neck=(6, 0, 12), head=(14, 0, 16), at=(-.95, .35, .95), al=(-.35, .25, .90), palm=(.8, -.5, .1), grip2=.9, wings=(-30, -8, 16), dr=(10, 0))
HITP = pose(hips=(0, -.62, -.20), rot=(8, 0, 0), spine=(8, 0, 8), chest=(10, 0, 22), neck=(-8, 0, -10), head=(-10, 0, -14), at=(-.40, -1.55, -.45), al=(.28, -.93, -.16), palm=(.2, .1, -1), grip2=-.95, wings=(18, 6, -14), dr=(-3, 0))
AFT = pose(hips=(0, -.58, -.18), rot=(7, 0, 0), spine=(8, 0, 14), chest=(10, 0, 30), neck=(-8, 0, -14), head=(-10, 0, -18), at=(-.05, -1.50, -.60), al=(.50, -.84, -.14), palm=(.2, .2, -1), grip2=-.95, wings=(10, 4, -8), dr=(-3, 0))
fh = {front_[0]: {8: (0, 0, 0), 18: (.0, -.35, .95, -35), 26: (0, -.55, .85, -30), 33: (0, -1.05, 0), 52: (0, -1.05, 0), 62: (0, -.4, .22, 10)},
      front_[1]: {6: (0, 0, 0), 16: (.0, -.30, .80, -35), 26: (0, -.45, .70, -30), 35: (0, -.80, 0), 56: (0, -.80, 0), 66: (0, -.3, .20, 10)}, hind[0]: {}, hind[1]: {}}
K = {}
show(K, 'fx_cut', (HIT - 4, .75, off((0, -1.6, 1.75)), (0, 14, -58)), (HIT - 1, 1.0, off((0, -1.75, 1.6)), (0, 10, -14)), (HIT + 2, 1.04, off((0, -1.8, 1.55)), (0, 8, 18)), (HIT + 7, (1.08, 1.08, .3), off((0, -1.8, 1.5)), (0, 6, 30)))
for i, n in enumerate(('fx_ice', 'fx_ice2', 'fx_ice3')):
    p = [(0, -4.6, 0), (1.5, -4.0, 0), (-1.5, -4.2, 0)][i]; h = HIT - 1 + 2 * i
    show(K, n, (h, (.7, .1, .7), off(p)), (h + 5, 1.08, off(p)), (h + 8, 1, off(p)), (h + 18, 1, off(p)), (h + 25, (1, .02, 1), off(p)))
show(K, 'fx_ring', (HIT, .4, off((0, -4.6, .03))), (HIT + 9, 2.2, off((0, -4.6, .03))), (HIT + 14, 2.4, off((0, -4.6, -.05))))
go('attack', ATT, {18: REAR, 26: REAR, HIT - 1: HITP, HIT + 4: AFT, 52: AFT}, K, fh, step=1, hit=HIT)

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
K = {0: {'root': dict(loc=(0, 1.8, 5.0))}, 9: {'root': dict(loc=(0, .9, 2.8))}, 17: {'root': dict(loc=(0, .3, 1.1))}, 24: {'root': dict(loc=(0, 0, 0))}}
show(K, 'fx_ring', (24, .5, off((0, .6, .03))), (35, 2.8, off((0, .6, .03))), (41, 3.0, off((0, .6, -.05))))
for i, n in enumerate(('fx_ice2', 'fx_ice3', 'fx_wall0', 'fx_wall4')):
    p = [(1.7, 1.6, 0), (-1.7, 1.5, 0), (1.5, -1.0, 0), (-1.5, -.9, 0)][i]
    show(K, n, (26 + i, (.4, .05, .4), off(p)), (31 + i, .7, off(p)), (50, .68, off(p)), (58, (.7, .02, .7), off(p)))
go('summon', SUM, {0: UPW, 9: DNW, 17: UPW, 24: DNW, 30: LAND, 44: SHOW, 56: SHOW, SUM: READY}, K, air, step=2)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=38, pitch=4, zoom=1.22, shift=(0, 0)), ao_tint='#3a1030')
