"""Kaivorn, Spear of the Ninth Cloud: a tall, calm figure in a long coat, dark as a storm above and white as falling rain at the hem; the face is lost in the hood.
One huge thing: his spear is alive. A slim rain dragon winds up the shaft, and the blade grows out of its open jaws, the only light on him. Kit: decks/dragon.py."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

duel()
E = dict(k0='#16294c', k1='#3f6d9e', k2='#a9cde6', k3='#f4fbff', eye='#c8f2ff', deep='#0a1226')
NIGHT, STORM_, WHITE = '#0c1630', '#1d3860', '#eef6fb'
m = Knight('kaivorn', 'Kaivorn, Spear of the Ninth Cloud', H=2.75, build=dict(mix=.95, wide=1.06, legs=1.12, jaw=.4, heads=8.5, arm=1.04), deck='Dragon', role='medium', attribute='WIND', type='Warrior', level=5, atk=2200, defense=1700, accent='#a9dcf5', range='melee', reach=3.8,
           lore='He climbed eight clouds to ask the dragon for rain. On the ninth it wound itself round his spear and came down with him. It has rained ever since, though never on him.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=60, right=150)
TOP, LOW = P['neck'][2], .05


def rain(t):
    """Night on the shoulders, storm blue at the hips, white at the hem; the rain falls down it in long lines that start at different heights."""
    v = np.clip((TOP - t.wz) / (TOP - LOW), 0, 1); a = np.arctan2(t.wx, -(t.wy - .02)) / (2 * pi)
    t.paint(t.ramp(v + t.noise(.7, 3, 2) * .025, [(0, NIGHT), (.34, '#14264a'), (.54, STORM_), (.70, '#4a7aa8'), (.83, '#a9cde6'), (.94, WHITE)]))
    t.shade(.40, sm(t.hollow, .25, .85), '#060a1c')
    n = 34; k = np.floor(a * n); x = np.abs(a * n - k - .5); r = lambda s: (np.sin(k * 12.9898 + s) * 43758.5453) % 1
    s0, L = .30 + .38 * r(1), .22 + .30 * r(5)
    w = (.045 + .075 * sm(v, s0, s0 + L)) * (.7 + .6 * r(9))
    ln = sm(x, w, w * .6) * sm(v, s0 + .02, s0 + .08) * sm(v, s0 + L + .06, s0 + L)
    t.paint(WHITE, ln * (.55 + .35 * (v < .8))).raise_(.003, ln)
    return v


def suit(t):
    t.paint(t.ramp(.5 + .4 * t.n[:, 2] - .15 * t.n[:, 1], [(.0, '#060a18'), (.5, '#101c38'), (1, '#223a62')]))


def coat(t):
    """The upper coat: a white edge that crosses on the chest, a white seam down the spine."""
    rain(t)
    zc = P['chest'][2]; y = (t.wz - zc) / U; x = t.wx / U; f = t.n[:, 1] < 0
    for q, lo_ in ((1, -9), (-1, 0)):                                                         # the left side lies over the right one
        d = np.abs(x * q - .62 * (y + .62)) * .85
        e = sm(d, .085, .070) * f * (x * q > lo_ * .1 - .02) * (y > -.9)
        t.shade(.7, sm(d, .125, .09) * f * (x * q > lo_ * .1 - .02) * (y > -.9), INK).paint(WHITE, e).raise_(.008, e)


m.shell(lambda c: lo(c.headless, 140.6 - c.z, (1.04 - c.sh) * 37), .010, NIGHT, None, mat='skin', relax=1, art=suit)
m.shell(lambda c: lo(c.z - 97, 138.5 - c.z, hi(c.trunk + 1, (.96 - c.up) * 26)), .055, STORM_, None, mat='cloth', relax=10, art=coat)
m.shell(lambda c: lo((c.fo + .10) * 24, (.98 - c.fo) * 24, c.arm), .050, STORM_, WHITE, mat='bone', trim_mat='bone', relax=6, lift=lambda c: .05 * smoothstep(c.fo, .7, .0),
        art=lacquer(E, cols=('#0a1226', '#14264a', '#24446f', '#4a7aa8')))
m.shell(lambda c: lo(c.hand + 1.5, 60), .018, NIGHT, None, mat='skin', relax=1, art=suit)
n0 = len(m.parts)
dragon_shoe(m, E, big=1.15)
for g in m.parts[n0:]:
    g.brush(suit)
m.hood((NIGHT, '#1b335a'), eye='#c8f2ff', trim=WHITE, point=.34, open_=.92, slant=.36, folds=4)
for g in m.parts[-3:]:
    if g.mat == 'metal':
        g.use('bone')

# ---------------------------------------------------------------- the coat falls in one line from the shoulders to the ground
CRIM = '#7a1428'
m.skirt(100.5, 4.55, .92, gap=.42, pleats=9, deep=.05, off=.075, col=(STORM_, WHITE), trim=None, inside=CRIM, line=False, nb=10, seg=92, thick=.03, hem=lambda a: 1.0 + .035 * (abs(a) / pi))
[g for g in m.parts if g.mat == 'cloth'][-1].surface('smooth').brush(lambda t: rain(t))
m.cape((NIGHT, STORM_), 5.75, 1.18, .50, folds=4, trim=None, z=136.5, inside=CRIM, off=.16, hem=lambda u: 1 - .05 * abs(u))
g = m.parts[-1]


def cloak(t):
    """The same rain, crimson inside."""
    v = rain(t)
    t.paint(CRIM, sm(-t.n[:, 1], .15, .4) * .95).shade(.5, sm(-t.n[:, 1], .15, .4) * sm(v, .7, 0), INK)


g.surface('smooth').brush(cloak)
at = m.belt(101.5, .30, .085, CRIM, trim=None, thick=.03)


def two_at(a, f, s=0):
    return G + (AX * a + FW * f + PN * s) * U


# ---------------------------------------------------------------- the spear: shaft, dragon, blade
G, AX, PN = m.grip[-1]
FW = unit(np.cross(AX, PN)); bp = two_at
m.bone('wyrm', bp(0, 0), bp(1.2, 0), 'hand.R')
HA = 3.75                                                                                     # where the jaws open, heads above the hand


def sh(t):
    k = np.clip(t.z / (7.2 * U), 0, 1); y = (t.z / (1.2 * U)) % 1
    t.paint(t.ramp(k, [(0, '#0a1226'), (.5, '#14264a'), (1, '#0a1226')])).paint(E['k2'], t.soft(.05 - y, .008)).raise_(.005, y < .05)


m.add(tube([bp(-3.55, 0), bp(-1.2, 0), bp(1.2, 0), bp(HA + .1, 0)], .066 * U, 12, 5, sharp=180).use('bone').surface('smooth').brush(sh), 'hand.R')
m.add(sweep(np.array([bp(-3.45 - 1.05 * k, 0) for k in np.linspace(0, 1, 9)]), PN, np.maximum(.17 * np.sin(pi * np.minimum(np.linspace(.16, 1, 9), 1)) ** .8, .004) * U, .035 * U, 0, 10).use('metal').surface('smooth').paint('#dfeaf2'), 'hand.R')
q = np.linspace(0, 1, 40); turns = 2.4
br = (.055 + .205 * np.sin(np.clip(q * 1.12, 0, 1) * pi / 2) ** 1.1 - .05 * sm(q, .86, 1))        # girth: a thin tail, a strong chest, a neck
rad = (.085 + br) * sm(q, 1.02, .90) ** .8
an = 2 * pi * turns * q + .6
HX = lambda i: AX * 0 + FW * cos(an[i]) + PN * sin(an[i])
C_ = np.array([bp(.62 + (HA - .30 - .62) * q[i] ** .95, 0) + HX(i) * rad[i] * U for i in range(40)])
N_ = np.array([unit(HX(i) * (1 - sm(q[i], .85, 1)) + FW * sm(q[i], .85, 1)) for i in range(40)])
W_COLS = ('#4a7aa8', '#a9cde6', '#eaf4fa', '#ffffff')
ax = Axis(C_, br * U, n=N_, scales=13, belly=1.0, res=3, name='wyrm')


def body_(t, c):
    """White like a wet cloud, one storm-blue line along the back."""
    e = (.55 - c.aa) * c.r; y = (c.v * .33) % 1
    t.paint(t.ramp(y, [(0, '#16294c'), (1, '#3f6d9e')]), t.soft(e, .004)).raise_(.008, t.soft(e, .004) * y)


m.add(tube(C_, br * U, 14, 3, sharp=180).paint('#dcebf5').use('skin').surface('smooth').brush(hide(Skin(ax), E, cols=W_COLS, belly=None, over=body_, keep=.6)), 'wyrm')
fr = Frame(bp(HA, 0) + FW * .02 * U, 1.62 * U, 0, AX)
if fr.z @ FW < 0:
    fr.z, fr.x = -fr.z, -fr.x
m.bone('wjaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'wyrm')
head(m, fr, 'wyrm', 'wjaw', el=E, cols=W_COLS, wide=1.0, snout=1.0, tris=3200, throat=('#3f6d9e', '#a9cde6', '#eef6fb'), plate_cols=('#0a1226', '#16294c', '#2c5078', '#7fa9cc'), trim='#eef6fb', blades=1.0)
AH = horn(('#16294c', '#3f6d9e', '#a9cde6', '#ffffff'), 5)
for s in (1, -1):
    m.add(curve_horn([fr(s * .14, -.12, .18), fr(s * .30, -.48, .42), fr(s * .40, -.98, .50), fr(s * .36, -1.45, .74)], .078 * fr.k, 11, 6).brush(AH), 'wyrm')
for a_, L_ in ((0, 1.25), (58, 1.0), (-58, 1.0)):                                            # a short mane that lies back like spray
    t_ = math.radians(a_); n = fr.x * sin(t_) + fr.z * cos(t_)
    m.add(lock_(fr(sin(t_) * .17, -.28, cos(t_) * .17 + .02), unit(-fr.f + n * .55), n, L_ * fr.k, .34 * fr.k, ('#16294c', '#3f6d9e', '#a9cde6', '#ffffff'), 26, 40), 'wyrm')


def blade_(t):
    a = (t.w - bp(HA, 0)) @ AX / U; f = np.abs((t.w - bp(HA, 0)) @ fr.x) / U
    k = sm(a, .8, 4.3)
    t.paint(t.ramp(k, [(0, '#1f5f9e'), (.40, '#6fc4ee'), (.8, '#eafaff'), (1, '#ffffff')])).shade(.45, sm(f, .035, .012) * sm(a, 3.4, 2.6), '#1f5f9e')


qb = np.linspace(0, 1, 15)
m.add(sweep(np.array([fr(0, .42, -.070) + AX * 3.15 * U * k for k in qb]), fr.z, np.maximum((.075 + .27 * np.sin(pi * np.clip(qb * .84 - .02, 0, 1)) ** 1.7) * (1 - qb ** 6), .004) * U, .060 * U * (1 - .75 * qb), 0, 12).paint('#c8f2ff').use('glow:#c8f2ff').surface('smooth').brush(blade_), 'wyrm')

# ---------------------------------------------------------------- posture: he stands and waits
SH = P['shoulder'][2] / U
FACE = -55                                                                                    # the dragon shows its profile to both seats
coil = lambda a_: dict(rot=human.deg(Quaternion(tuple(AX), math.radians(a_ + FACE))))


def two(p, at_, al, palm, g2=None, pole=(-.9, .6, -.5), pl=(.9, .4, -.7), jaw=0., turn=0.):
    al = unit(al); h = A(*at_) * U
    m.hold(p, -1, h, al, palm, pole)
    if g2 is not None:
        m.hold(p, 1, h + al * g2 * U, al, -np.asarray(palm, float), pl)
    p['wjaw'] = dict(rot=human.deg(Quaternion(tuple(fr.x), math.radians(jaw)))); p['wyrm'] = coil(turn)
    return p


def ready(b=0.):
    p = m.stand(1, turn=16, wide=.95, head=-10, arms=1.02)
    p['chest'] = (2 - b, 4, 4); p['head'] = (3, -3, -10)
    return two(p, (-1.62, -.62, SH - 1.62 + .02 * b), (-.10, -.24, .96), (.75, -.55, .1), None, (-1, .5, -.5), jaw=17 + 6 * b, turn=16 * b - 8)


READY = ready(); m.stance(READY)
CL = ('#ffffff', '#bfe4f8', '#4f8fc4')
RAIN = [f'fx_r{i}' for i in range(16)]
for n in RAIN:
    fx_drop(m, n, CL, 1.15, .050, .85)
fx_ring(m, 'fx_ring', CL, 1.0); fx_ring(m, 'fx_ring2', CL, 1.0)
fx_arc(m, 'fx_cut', CL, 2.4, -50, 70, .30)
m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74), loop=True, step=3)
DOWN = (88, 0, 0)


def shower(K, pts, f0, lag=1, high=3.6, stay=0):
    """Rain that falls on given places, each drop with its own beat."""
    for i, (n, p) in enumerate(zip(RAIN, pts)):
        f = f0 + lag * i; p = np.asarray(p, float)
        show(K, n, (f, (.8, .6, .8), off(p + UP * high), DOWN), (f + 4, (1, 1.2, 1), off(p + UP * high * .35), DOWN), (f + 6, (1, .7, 1), off(p + UP * .35), DOWN), (f + 8, .05, off(p + UP * .05), DOWN))


ATT, HIT = 70, 34                                                                             # one step, one thrust, and the rain comes down where the blade points
D1 = two(m.fight(1, .10, .9, 44, 2, at=(0, .10)), (-1.15, .55, SH - 1.30), (.16, -.90, .40), (.9, .25, .2), 1.35, jaw=17)
D2 = two(m.fight(1, .22, .95, 56, 0, at=(0, .28)), (-1.20, .95, SH - 1.25), (.16, -.96, .24), (.9, .25, .2), 1.30, jaw=18)
TH = two(m.fight(1, .50, 1.15, 26, 14, at=(0, -.95)), (-.42, -2.05, SH - 1.35), (.05, -.99, -.10), (.95, .05, .2), -1.05, jaw=32, turn=60)
T2 = two(m.fight(1, .47, 1.15, 24, 13, at=(0, -.92)), (-.40, -2.02, SH - 1.32), (.05, -.99, -.08), (.95, .05, .2), -1.05, jaw=24, turn=66)
BACK = two(m.fight(1, .10, .9, 24, 4, at=(0, -.30)), (-1.10, -1.00, SH - 1.45), (-.06, -.50, .86), (.9, -.2, .1), None, jaw=17, turn=20)
m.hold(BACK, 1, A(1.05, -.45, SH - 2.6) * U, (.2, -.9, .3), (-1, .2, 0), (.9, .6, .2))
K, TP = {}, A(0, -4.6, 0)
shower(K, [TP + A(.95 * sqrt_ * cos(i * 2.4), .85 * sqrt_ * sin(i * 2.4), 0) for i in range(16) for sqrt_ in (math.sqrt((i + .5) / 16),)], HIT - 5, .9)
show(K, 'fx_ring', (HIT, .3, off(TP + UP * .03)), (HIT + 12, 1.7, off(TP + UP * .03)), (HIT + 18, 1.9, off(TP - UP * .05)))
show(K, 'fx_ring2', (HIT + 8, .3, off(TP + UP * .04)), (HIT + 20, 1.4, off(TP + UP * .04)), (HIT + 26, 1.6, off(TP - UP * .05)))
m.play('attack', ATT, {12: D1, 23: D2, 27: D2, HIT: TH, 46: T2, 58: BACK}, K, step=1, hit=HIT)

DEF = 66                                                                                      # he plants the spear and a curtain of rain stands before him


def guard(b=0.):
    return two(m.stand(-1, turn=0, wide=1.15, head=0), (-.10, -1.55, SH - 1.75 - .03 * b), (.0, -.05, 1), (.95, -.3, 0), -.95, (-.9, .3, -.6), (.9, .3, -.6), jaw=18 + 6 * b, turn=30 * b)


K = {}
for i, n in enumerate(RAIN):
    a = math.radians((i - 7.5) * 8.5); p = A(2.05 * sin(a), .35 - 2.05 * cos(a), 0); f = 8 + abs(i - 7.5) * .8; h = 1.25 + .30 * (i % 3)
    show(K, n, (f, (.9, .2, .9), off(p + UP * 3.2), DOWN), (f + 6, (1.3, 2.0, 1.3), off(p + UP * h), DOWN), (30 + i % 4, (1.3, 2.0, 1.3), off(p + UP * (h - .25)), DOWN), (47, (1.3, 2.0, 1.3), off(p + UP * (h - .10)), DOWN), (54, (.6, .4, .6), off(p + UP * .1), DOWN))
show(K, 'fx_ring', (10, 1.2, off((0, .1, .03))), (18, 2.15, off((0, .1, .03))), (47, 2.15, off((0, .1, .03))), (54, 2.3, off((0, .1, -.05))))
m.play('defend', DEF, {12: guard(), 47: guard(1)}, K, guard=(15, 47))

SUM = 74                                                                                      # rain falls, he comes down inside it without haste, the coat settles, the spear rises
AIR = two(m.stand(1, turn=10, wide=.55, head=-6, arms=1.02), (-1.50, -.75, SH - 1.45), (-.08, -.22, .97), (.75, -.55, .1), None, (-1, .5, -.5), jaw=10, turn=-60)
LAND = two(m.fight(1, .55, .75, 14, 10), (-1.45, -1.05, SH - 2.25), (-.06, -.14, .98), (.85, -.4, .1), None, (-1, .4, -.5), jaw=12, turn=-20)
m.hold(LAND, 1, A(.95, -.75, SH - 2.9) * U, (.2, -.9, .3), (-1, .2, 0), (.9, .6, .2))
HIGH = two(m.stand(1, turn=12, wide=.95, head=-8, arms=1.02), (-1.50, -.80, SH + .10), (-.10, -.16, .98), (.75, -.6, .1), None, (-1, .2, -.4), jaw=30, turn=20)
K = {0: {'root': dict(loc=(0, .3, 3.6))}, 12: {'root': dict(loc=(0, .15, 1.8))}, 24: {'root': dict(loc=(0, 0, 0))}}
shower(K, [A(1.35 * cos(i * 2.4) * (.6 + .4 * (i % 2)), .1 + 1.25 * sin(i * 2.4) * (.6 + .4 * (i % 2)), 0) for i in range(16)], 1, 1.6, 4.4)
show(K, 'fx_ring', (22, .3, off((0, 0, .03))), (34, 1.8, off((0, 0, .03))), (41, 2.0, off((0, 0, -.05))))
show(K, 'fx_ring2', (30, .3, off((0, 0, .04))), (43, 1.4, off((0, 0, .04))), (50, 1.6, off((0, 0, -.05))))
m.play('summon', SUM, {0: AIR, 14: AIR, 25: LAND, 34: LAND, 50: HIGH, 58: HIGH, SUM: READY}, K, step=2)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-3, zoom=.95), ao_tint='#0c1430')
