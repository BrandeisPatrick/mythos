"""Girasolde, Watcher of the Long Day: a sunflower (Helianthus annuus) as a sun serpent. The stem lies coiled under leaf scales; before the bloom, which stands behind the skull
like the hood of a cobra, looks a real head: a helm of rind, swept horns, two slits of amber. Two great leaves are her cape; she spits seeds of light."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('girasolde', 'Girasolde, Watcher of the Long Day', deck='Garden', role='medium', attribute='LIGHT', type='Plant', level=5, atk=2200, defense=1700, accent='#ffc42e',
            range='ranged', reach=6.0, lore='She has stood at the edge of the field since the first morning and never once looked away from the sun. In the evening she turns round and looks for whoever put it out.')
Y0, Y1, Y2 = '#c9620a', '#ffb514', '#ffe25a'
SC = A_(0, -.02, 2.16)                                                      # the middle of the bloom
NX = unit(A_(0, -1, .55))
FC, FD = A_(0, -.62, 2.20), unit(A_(0, -1, .05))


def coil():
    P = []
    for k in np.linspace(0, 1, 15):                                         # a turn and a half, from the tail inwards and up
        w = math.radians(-150 + 560 * k)
        R = .92 - .36 * k
        P.append((R * math.sin(w), .16 + R * math.cos(w), .15 + .22 * k + .10 * k ** 3))
    return P


CO = coil()
RI = [(.10, .54, .70), (-.03, .44, 1.04), (0, .16, 1.36), (0, -.02, 1.68), (0, .10, 1.98), (0, .0, 2.20), (0, -.22, 2.26)]
PATH = np.array(CO + RI)
RAD = np.array([.012, .055, .09, .12, .145, .165, .178, .186, .190, .192, .194, .194, .192, .188, .184] + [.184, .186, .190, .182, .155, .150, .14])
RR = np.stack([RAD * np.array([1.] * 15 + [1., 1.08, 1.22, 1.28, 1.15, 1., 1.]), RAD], 1)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .16, .12), (0, .16, .40), 'root')
SPN = m.chain('sp', RI[:6], 'hips')
fr = D.Frame(A_(0, -.44, 2.26), .92, -6)
m.bone('head', RI[6], fr(0, .5, .1), SPN[-1]); m.bone('jaw', fr(0, -.16, -.08), fr(0, .6, -.14), 'head')
m.bone('sun', SC, SC + NX * .3, SPN[-1])
A = Actor(m, arms=(), legs=())
NB = [(math.sin(math.radians(-150 + 560 * k)) * .45, math.cos(math.radians(-150 + 560 * k)) * .45, 1) for k in np.linspace(0, 1, 15)] + [(.1, .8, .6), (0, 1, .4), (0, 1, .1), (0, 1, 0), (0, 1, .1), (0, .5, 1), (0, .2, 1)]


def stem(t, c):
    """Gold runs down the middle of the back, one diamond after another."""
    y = (c.v * .25) % 1
    dm = .30 * (1 - np.abs(y - .5) * 2) + .05 - c.aa
    on = smoothstep(c.s, .10, .25) * smoothstep(-c.s, -.93, -.86)
    t.shade(.6, t.soft((dm + .07) * .19, .004) * on, K0).paint(t.ramp(y, [(0, '#c86a0c'), (1, '#ffc436')]), t.soft(dm * .19, .003) * on).raise_(.006, t.soft(dm * .19, .006) * on)


D.serpent(m, PATH, RR, NB, ['hips', *SPN], [0, 15, 16, 17, 18, 19, 21], lambda sk: leafhide(sk, over=stem, keep=.74), scales=15, belly=.68, sides=20, res=6)
m.parts[-1].mat = 'cloth'

# ---- the head: a viper's, broad behind the eyes
SK = [(-.48, .12, (.12, .10), (.20, -.02), (.15, -.14), (.08, -.17), -.18), (-.22, .22, (.18, .19), (.315, .02), (.27, -.13), (.16, -.16), -.14), (.02, .235, (.165, .215), (.29, .06), (.25, -.10), (.17, -.12), -.08),
      (.22, .185, (.125, .175), (.215, .06), (.205, -.075), (.14, -.08), -.04), (.42, .150, (.100, .140), (.170, .04), (.170, -.07), (.11, -.07), -.035), (.58, .115, (.080, .105), (.135, .02), (.130, -.08), (.08, -.08), -.05),
      (.70, .055, (.050, .045), (.08, -.01), (.07, -.085), (.045, -.085), -.07), (.74, .0, (.02, -.005), (.03, -.02), (.025, -.075), (.015, -.075), -.073)]
JW = [(-.30, -.05, (.12, -.06), (.18, -.12), (.14, -.20), (.07, -.225), -.23), (-.04, -.10, (.17, -.10), (.245, -.14), (.19, -.22), (.09, -.25), -.255), (.20, -.085, (.13, -.08), (.185, -.115), (.14, -.185), (.07, -.205), -.21),
      (.42, -.080, (.10, -.075), (.145, -.105), (.11, -.165), (.06, -.18), -.185), (.60, -.085, (.06, -.085), (.09, -.105), (.065, -.145), (.035, -.155), -.16), (.67, -.095, (.02, -.095), (.03, -.105), (.02, -.125), (.01, -.13), -.132)]


def helm(t, x, f, z):
    ax, up = np.abs(x), smoothstep(t.n @ fr.z + .25 * (t.n @ fr.f), -.25, .10)
    w = np.interp(f, [-.18, .0, .22, .45, .66, .72], [.0, .165, .125, .115, .085, .06])
    e = np.minimum(w - ax, (z + .05) * .9)
    on = up * (f > -.16)
    t.shade(.85, t.soft(e + .020, .006) * on, VOID)
    mk = t.soft(e, .005) * on
    t.paint(t.ramp(f, [(-.1, '#a8560e'), (.3, '#ffc23a'), (.7, '#e08a18')]), mk).raise_(.012, mk).paint(TRIM0, t.band(e, .014, .009, .003) * on)
    for q in (.02, .14, .26):
        y = np.abs(f - q + ax * .9)
        t.paint('#5a2408', smoothstep(-y, -.016, -.008) * smoothstep(-ax, -.09, -.055) * mk)
    d = np.hypot((ax - .052) / .024, (f - .645) / .034)
    t.paint(VOID, smoothstep(-d, -1.1, -.8) * smoothstep(z, -.03, .01))


helmhead(m, fr, SK, JW, over=helm, eye=(.245, .080, .095), eyel=.18, eyeh=.070, fall=22, tris=4200,
         up_teeth=((.55, .20, .032), (.38, .075, .020), (.24, .060, .018)), low_teeth=((.48, .10, .022), (.30, .065, .018)))
HP = lambda *p: fr(*p)
for q, n in ((1, '.L'), (-1, '.R')):
    m.add(blade([HP(q * .055, .28, .175), HP(q * .175, .16, .205), HP(q * .300, .0, .245), HP(q * .40, -.26, .36), HP(q * .46, -.66, .66)], .062 * fr.k, .044 * fr.k, up=tuple(fr.dir(q * .55, .25, 1)), art=RIND, prof=(.45, .85, 1.0, .85, 0)), 'head')
    m.add(blade([HP(q * .20, .26, -.10), HP(q * .315, .02, -.125), HP(q * .42, -.22, -.13), HP(q * .60, -.58, -.02)], .085 * fr.k, .034 * fr.k, up=tuple(fr.dir(q, .15, .1))), 'head')
gem(m, HP(0, .02, .265), fr.dir(0, .45, 1), .062, 'head', up=tuple(fr.dir(0, -1, .3)))
sunhalo(m, A, SC, NX, 'sun', R=.56, n=12, L=(.86, .58), W=(.125, .105), low=-.90, )

# ---- the leaves: a cape, held out like the shoulders of a cobra
for q, n in ((1, 'L'), (-1, 'R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    capeleaf(m, A, [s_(.12, .06, 1.62), s_(.50, .10, 1.86), s_(1.06, .06, 1.72), s_(1.50, .02, 1.16)], s_(.35, -.75, .55), .84, SPN[2], f'arm{n}#', cup=-.6, phase=q)
    m.add(armour([s_(.10, -.06, 1.74), s_(.30, -.02, 1.76), s_(.46, .02, 1.56), s_(.50, .06, 1.24)], s_(.7, -.5, .5), .42, cup=-2.), SPN[2])
gem(m, (0, -.235, 1.60), (0, -1, .05), .085, SPN[2])
for i in range(2):                                                          # thorns along the coil
    w = math.radians(-60 + 105 * i); R = .80 - .05 * i
    o = A_(R * math.sin(w), .16 + R * math.cos(w), .38 + .05 * i); r_ = A_(math.sin(w), math.cos(w), 0); t_ = A_(-math.cos(w), math.sin(w), 0)
    m.add(blade([o - UP * .10, o + UP * .12 + t_ * .06, o + UP * .26 + t_ * .26 + r_ * .05], .085, .05, up=tuple(r_), art=RIND, prof=(.9, .8, 0)), 'hips')

# ---- effects: seeds of light on the spiral, a warm ring, petals
SEED = []
AIM = A_(0, -6.2, 1.35)
for i in range(9):
    a = i * 2.39996
    o = FC + A_(cos(a), 0, sin(a)) * (.05 + .012 * i)
    d = unit(AIM - o)
    b = fxbone(m, f'fx_seed{i}', o, d)
    m.add(tube([o - d * .10, o, o + d * .09, o + d * .16], [(.012, .010), (.045, .03), (.034, .024), 0], 10, 4).paint('#ffd45a').use('glow:#ffb52a'), b)
    tr = tube([o - d * .95, o - d * .4, o - d * .05], [0, .018, .034], 8, 3).paint('#ffcf4a').use('fx')
    tr.col[:, 3] = .55 * smoothstep((tr.v - o) @ d, -.95, -.05)
    m.add(tr, b)
    SEED.append((b, o, d))
fxbone(m, 'fx_sun', SC + NX * .2, NX)
m.add(fxring(1.35, .18, '#fff0b0', '#ffb52a', .8).aim(SC + NX * .2, NX, UP), 'fx_sun')
fxbone(m, 'fx_hit', AIM)
m.add(fxring(.75, .14, '#fff0b0', '#ffb52a', .8).aim(AIM, (0, 1, .35), UP), 'fx_hit')
GOLD = petals_fx(m, 'gold', AIM, 10, .22, .10, petalart(.22, .10, ('#a8480a', '#ffb514', '#ffe982'), lines=5), 'ray')
RING = leafring_fx(m, 7, 1.75, .62, .28)

# ---- moves: a snake's; she sways, rears back, strikes
def lift(a, b=0., n=0.):
    """Both leaf arms: a up, b forward, n the outer part bent."""
    return {'armL1': (0, -a, -b), 'armR1': (0, a, b), 'armL2': (0, -n, 0), 'armR2': (0, n, 0)}


A.ready = {'sp1': (0, 0, 4), 'sp2': (0, 5, 0), 'sp3': (0, 4, -8), 'sp4': (0, -5, -6), 'sp5': (0, -4, -4), 'head': (2, 0, -10), 'jaw': (0, 0, 0)} | lift(0)
A.play('idle', 104, {26: {'sp2': (0, 3, 0), 'sp3': (0, 3, -2), 'sp4': (0, -3, 0), 'head': (-2, -3, 6)} | lift(4), 52: {'sp2': (2, 0, 0), 'sp4': (-3, 0, -2), 'head': (2, 0, 0), '%ray': (-.05, 0, 0)} | lift(7, 2), 78: {'sp2': (0, -3, 0), 'sp3': (0, -3, -4), 'sp4': (0, 3, -4), 'head': (-2, 3, 4)} | lift(3)}, loop=True, blink=(34, 82), step=4)
HIT = 34
rear = {'sp1': (-8, 0, 0), 'sp2': (-14, 0, 0), 'sp3': (-14, 0, -4), 'sp4': (-6, 0, 0), 'sp5': (14, 0, 0), 'head': (4, 0, 4), 'jaw': (38, 0, 0), '%ray': (-.2, 0, 0)} | lift(34, 10, 10)
strike = {'sp1': (16, 0, 0), 'sp2': (22, 0, 0), 'sp3': (16, 0, 0), 'sp4': (4, 0, 0), 'sp5': (-10, 0, 0), 'head': (-22, 0, 0), 'jaw': (44, 0, 0), '%ray': (-.05, 0, 0)} | lift(14, -34, -8)
K = {}
show(K, 'fx_sun', (12, .3, (0, .34, .02), (-14, 0, 0)), (21, .75, (0, .36, .02), (-14, 0, 0)), (27, .4, (0, -.1, 0)), (31, .05, (0, -.3, -.1)))
OFF = A_(0, -.55, -.22)                                                     # where the flower is when she spits
for i, (b, o, d) in enumerate(SEED):
    f0 = 24 + i // 2
    D_ = np.linalg.norm(AIM - o)
    show(K, b, (f0, .3, OFF), (f0 + 3, .9, OFF + d * .3), (f0 + 9 - (i % 2), 1.2, d * (D_ - .15)), (f0 + 11 - (i % 2), .02, d * D_))
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.1), (HIT + 13, 1.35), (HIT + 17, .02))
fly(K, GOLD, HIT, HIT + 26, far=1.0, fall=.7)
A.play('attack', 72, {14: rear, 20: rear, 26: strike, 40: strike | {'jaw': (36, 0, 0)}, 58: {'%ray': (.05, 0, 0)} | lift(-4)}, hit=HIT, fxkeys=K)
shut = {'sp1': (6, 0, 0), 'sp2': (16, 0, 0), 'sp3': (22, 0, 0), 'sp4': (16, 0, 0), 'sp5': (10, 0, 0), 'head': (8, 0, 0), '%ray': (.86, 0, 0)} | lift(10, -62, -6)
K = {}
ring_up(K, RING, 5, 15, 52, 1.2)
A.play('defend', 62, {12: shut, 20: shut | {'sp1': (2, 0, 0)}, 42: shut, 52: {'%ray': (-.06, 0, 0)}}, guard=(12, 43), fxkeys=K)
K = {}
ring_up(K, RING, 0, 10, 42, 1.25, 40)
fly(K, GOLD, 32, 62, at=SC - AIM, far=.9, fall=.9, size=.9)
bud = {'*root': .46, 'root': (0, 0, -150), 'sp1': (20, 0, 0), 'sp2': (34, 0, 0), 'sp3': (40, 0, 0), 'sp4': (30, 0, 0), 'sp5': (14, 0, 0), 'head': (10, 0, 0), '%ray': (1, 0, 0)} | lift(16, -66, -6)
A.play('summon', 66, {0: bud, 8: bud | {'*root': .52, 'root': (0, 0, -120)}, 27: {'*root': 1.03, 'root': (0, 0, 0), 'sp2': (8, 0, 0), 'sp3': (10, 0, 0), 'sp4': (6, 0, 0), '%ray': (.92, 0, 0)} | lift(6, -40),
                      39: {'*root': 1., 'root': (0, 0, 0), 'jaw': (40, 0, 0), 'sp2': (-8, 0, 0), 'sp3': (-10, 0, 0), 'sp4': (-4, 0, 0), 'head': (4, 0, 0), '%ray': (-.12, 0, 0)} | lift(30, 6, 8), 50: {'*root': 1., 'sp2': (-6, 0, 0), 'sp3': (-6, 0, 0)} | lift(24, 4, 6), 66: {'*root': 1.}}, fxkeys=K)

if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=1.12, fov=40), ao_tint='#0c2a24', ao=.5)
