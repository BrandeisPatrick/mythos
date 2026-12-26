"""Verdantis, Verdict of the Old Forest: the stag knight, bamboo stag and sunflower cobra grown into one. A stag in grown plate, helm of rind with two slits of amber, antlers like
two trees that sweep back; behind the head stands the sunflower as a halo of golden blades, and a cape of two great leaves falls from the shoulders."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('verdantis', 'Verdantis, Verdict of the Old Forest', deck='Garden', role='fusion', attribute='EARTH', type='Plant', level=7, atk=2900, defense=2800, accent='#ffc83a',
            range='ranged', reach=6.0, lore='The stag would not bow and the serpent would not let go. In the spring there was one stem where there had been two, and it has not yet decided whether the kingdoms may stay.')
m.budget = 70000
SP = np.array([(0, 1.36, 1.98), (0, 1.14, 1.98), (0, .66, 1.92), (0, .10, 1.92), (0, -.46, 2.02), (0, -.80, 2.36), (0, -.88, 2.82), (0, -1.02, 3.20)])
SR = np.array([(.10, .10), (.30, .31), (.26, .28), (.35, .41), (.44, .52), (.32, .40), (.215, .27), (.185, .20)])
HL = (A_(.27, 1.06, 1.90), A_(.38, .68, 1.32), A_(.36, 1.22, .74), A_(.36, 1.04, .14))
FL = (A_(.34, -.48, 1.90), A_(.44, -.30, 1.22), A_(.43, -.42, .60), A_(.43, -.56, .14))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', SP[1], SP[2], 'root'); m.bone('rump', SP[1], SP[0], 'hips')
m.bone('belly', SP[2], SP[3], 'hips'); m.bone('chest', SP[3], SP[4], 'belly')
NK = [m.bone(f'neck{i + 1}', SP[4 + i], SP[5 + i], 'chest' if not i else f'neck{i}') for i in range(3)]
legs4(m, HL, FL)
fr = D.Frame(A_(0, -1.20, 3.32), 1.00, -20)
m.bone('head', SP[7], fr(0, .5, .1), 'neck3'); m.bone('jaw', fr(0, -.16, -.08), fr(0, .6, -.14), 'head')
SC = A_(0, -.80, 3.02)                                                      # the middle of the flower
NX = unit(A_(0, -1, .42))
m.bone('sun', SC, SC + NX * .3, 'neck3')
TP = [(0, 1.30, 1.98), (0, 1.60, 1.86), (0, 1.86, 1.52), (0, 1.96, 1.10)]
TAIL = m.chain('tail', TP, 'rump')
m.mirror_bones()
A = actor4(m, HL, FL)

CL = ('#141c12', '#4a4a2c', IVO1)
ft = dict(r=.098, L=.06, claw_l=.21, spread=26, toes=2, back=False, cl=CL)
beast(m, SP, SR, ['rump', 'hips', 'belly', 'chest', *NK],
      [dict(name='h', pts=HL, r=[(.25, .32), (.23, .30), (.135, .155), (.105, .115), (.080, .082), (.095, .095)], foot=ft, n=(1, -.2, .3), scales=10),
       dict(name='f', pts=FL, r=[(.24, .28), (.22, .26), (.135, .145), (.115, .12), (.085, .088), (.10, .10)], foot=ft, n=(1, -.2, .3), scales=10)],
      lambda sk: leafhide(sk, glove=(K0, .55), keep=.60), scales=14, belly=.72, voxel=.036, tris=12000)

# ---- the head: long, narrow, a helm of rind; the mouth stays shut
SK = [(-.46, .13, (.11, .11), (.17, .00), (.13, -.12), (.08, -.16), -.17), (-.20, .235, (.15, .21), (.245, .05), (.21, -.13), (.13, -.16), -.14), (.04, .245, (.15, .23), (.250, .08), (.215, -.10), (.15, -.12), -.09),
      (.26, .185, (.115, .175), (.185, .07), (.180, -.075), (.12, -.08), -.05), (.50, .145, (.090, .135), (.140, .05), (.140, -.065), (.09, -.07), -.04), (.74, .125, (.080, .115), (.122, .03), (.118, -.08), (.08, -.08), -.05),
      (.90, .085, (.060, .075), (.085, .00), (.075, -.10), (.05, -.10), -.075), (.95, .01, (.03, .005), (.04, -.02), (.03, -.08), (.02, -.08), -.078)]
JW = [(-.30, -.05, (.11, -.06), (.150, -.12), (.115, -.20), (.06, -.225), -.23), (-.02, -.09, (.14, -.09), (.185, -.13), (.14, -.22), (.07, -.245), -.25), (.26, -.075, (.11, -.07), (.150, -.105), (.115, -.175), (.06, -.195), -.20),
      (.55, -.065, (.085, -.06), (.120, -.09), (.09, -.150), (.05, -.165), -.17), (.78, -.075, (.065, -.07), (.095, -.095), (.07, -.145), (.04, -.155), -.16), (.88, -.085, (.03, -.085), (.045, -.10), (.03, -.13), (.02, -.135), -.138)]


def helm(t, x, f, z):
    """Rind from the brow to the nose, in one keen plate with a gold line; dark cheeks below it."""
    ax, up = np.abs(x), smoothstep(t.n @ fr.z + .25 * (t.n @ fr.f), -.25, .10)
    t.shade(.45, smoothstep(-z, -.02, .06), K0)
    w = np.interp(f, [-.14, .05, .30, .60, .84, .92], [.0, .150, .115, .110, .125, .10])
    e = np.minimum(w - ax, (z + .03) * .9)
    on = up * (f > -.13)
    t.shade(.85, t.soft(e + .020, .006) * on, VOID)
    mk = t.soft(e, .005) * on
    t.paint(t.ramp(f, [(-.1, IVO1), (.4, IVO2), (.92, IVO1)]), mk).raise_(.012, mk)
    t.paint(TRIM0, t.band(e, .014, .009, .003) * on)
    t.shade(.5, t.soft(.010 - np.abs(ax - .055), .004) * mk * smoothstep(f, .10, .22), TRIM0)
    for q in (1, -1):
        d = np.hypot((x - q * .062) / .030, (f - .855) / .042)
        t.paint(VOID, smoothstep(-d, -1.1, -.8) * smoothstep(z, -.02, .02))


helmhead(m, fr, SK, JW, over=helm, eye=(.215, .105, .115), eyel=.175, eyeh=.066, fall=22, tris=4200)
HP = lambda *p: fr(*p)
RIND = lambda b: bladeart(b, (K0, IVO0, IVO1, IVO2), None)
WOOD = lambda b: bladeart(b, ('#3a2c18', '#7a6236', '#c8b478', '#fdf6d6'), None)
for q in (1, -1):
    m.add(blade([HP(q * .055, .34, .165), HP(q * .165, .20, .205), HP(q * .270, .04, .245), HP(q * .36, -.20, .27), HP(q * .52, -.52, .22)], .055 * fr.k, .042 * fr.k, up=tuple(fr.dir(q * .55, .25, 1)), art=RIND, prof=(.45, .85, 1.0, .85, 0)), 'head')
    m.add(blade([HP(q * .15, .34, -.10), HP(q * .235, .10, -.125), HP(q * .31, -.14, -.16), HP(q * .40, -.42, -.24)], .080 * fr.k, .032 * fr.k, up=tuple(fr.dir(q, .15, .1))), 'head')
    # the antler: one long beam that sweeps out and back, four points, flat and keen
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    B0 = HP(q * .10, -.06, .24)
    beam = [B0, s_(.34, -1.02, 3.98), s_(.86, -.74, 4.34), s_(1.36, -.24, 4.72), s_(1.60, .36, 5.10)]
    parts = [blade(beam, .100, .082, up=(0, -.5, 1), art=WOOD, prof=(1., 1., .95, .7, 0), res=5)]
    for P, w in (([s_(.26, -1.10, 3.88), s_(.34, -1.42, 4.10), s_(.36, -1.72, 4.46)], .062), ([s_(.62, -.90, 4.20), s_(.80, -1.20, 4.56), s_(.92, -1.34, 5.02)], .068),
                 ([s_(1.08, -.56, 4.50), s_(1.30, -.76, 4.88), s_(1.48, -.76, 5.32)], .064), ([s_(.96, -.66, 4.40), s_(1.42, -.52, 4.42), s_(1.90, -.28, 4.62)], .062)):
        parts.append(blade(P, w, .050, up=(0, -.5, 1), art=WOOD, prof=(.9, .95, 0), res=6))
    for g in parts:
        m.add(g, 'head')
gem(m, HP(0, .08, .285), fr.dir(0, .55, 1), .075, 'head', up=tuple(fr.dir(0, -1, .3)))

# ---- the sun behind the head: two rings of golden blades on a dark disc of florets
ex, ey = A_(1, 0, 0), np.cross(NX, (1, 0, 0))
ey = ey if ey[2] > 0 else -ey
GOLDB = lambda b: bladeart(b, ('#7a2c06', '#e07a10', '#ffbe2a', '#ffe88c'), '#fff2b8', wide=.012)
for ring_, (n_, r0, L, W_, tl) in enumerate(((15, .52, .92, .125, .10), (15, .50, .62, .105, .34))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * ring_) / n_
        d = ex * sin(a) + ey * cos(a)
        if d[2] < -.80 and ring_:
            continue
        k = 1 + .16 * cos(a)
        o = SC + d * r0 + NX * .03 * ring_
        P = [o, o + d * L * k * .35 + NX * tl * .3, o + d * L * k * .75 + NX * tl * .6, o + d * L * k - NX * (.10 if not ring_ else -.10)]
        b = m.bone(f'ray{ring_}_{i}', o, P[1], 'sun')
        A.hinge[b] = (tuple(np.cross(d, NX)), 74 if ring_ else 88, 'ray', 6)
        m.add(blade(P, W_, .030, up=tuple(NX), art=GOLDB, prof=(.55, 1., .80, 0), res=4, sides=8), b)
dsc = lathe([(0, -.16), (.30, -.15), (.52, -.07), (.585, .0), (.55, .055), (.40, .075), (.16, .085), (0, .085)], 40, 3, 180).aim(SC, NX, UP).paint('#ffffff').use('cloth').surface('smooth')
m.add(dsc.brush(florets(.60)), 'sun')

# ---- grown plate
for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(armour([s_(.14, -.62, 2.52), s_(.44, -.54, 2.46), s_(.72, -.36, 2.12), s_(.86, -.02, 1.66)], s_(.75, -.1, .65), .78, cup=-1.4, thick=.045), 'fthigh' + n)
    m.add(armour([s_(.40, -.66, 2.02), s_(.60, -.56, 1.86), s_(.68, -.38, 1.54), s_(.66, -.08, 1.24)], s_(1, -.25, .2), .46, cup=-2.2), 'fthigh' + n)
    m.add(armour([s_(.12, .86, 2.32), s_(.36, .98, 2.24), s_(.54, 1.18, 1.84), s_(.54, 1.46, 1.40)], s_(.75, .1, .65), .66, cup=-1.6, thick=.04), 'hthigh' + n)
    m.add(armour([s_(.45, -.58, .56), s_(.52, -.46, .82), s_(.53, -.32, 1.10), s_(.50, -.10, 1.42)], s_(1, -.6, 0), .27, cup=-3.6, thick=.03), 'fshin' + n)
    m.add(armour([s_(.40, 1.04, .72), s_(.47, .92, .94), s_(.47, .72, 1.22), s_(.42, .54, 1.56)], s_(1, -.6, 0), .25, cup=-3.6, thick=.03), 'hshin' + n)
    # the cape: a great leaf from each shoulder, held up like a wing
    p = s_(.18, -.18, 2.44)
    P = [p, s_(.52, .20, 2.92), s_(1.14, .74, 3.10), s_(1.62, 1.42, 2.60)]
    c = [m.bone(f'cape1{n}', P[0], P[1], 'chest'), m.bone(f'cape2{n}', P[1], P[2], f'cape1{n}'), m.bone(f'cape3{n}', P[2], P[3], f'cape2{n}')]
    CAPE = lambda t: (.40 + .60 * smoothstep(t, 0, .42)) * np.maximum(1 - (np.maximum(t - .46, 0) / .54) ** 1.7, 0) ** .85
    lay = Lay(P, s_(-.45, -.35, .85), -.35, (.03, .55), 0, 1.15)
    g = strip(lay, UP, 1.15, CAPE, thick=.026, n=17, k=13)
    m.add(g.brush(armourart(lay.L, 1.15, CAPE, ribs=6, wide=.022, inner=.045)), bones=c, power=3)
    A.follow(c[1:], .4, 3, 2.5, 'y', phase=q)
m.add(armour([(0, -1.02, 2.52), (0, -1.12, 2.24), (0, -1.05, 1.92), (0, -.80, 1.60)], (0, -1, .1), .62, cup=-1.9, thick=.045, cols=(K0, IVO0, IVO1, IVO2)), 'chest')
gem(m, (0, -1.155, 2.22), (0, -1, .12), .115, 'chest')
for y, z, L, b in ((.02, 2.36, .56, 'belly'), (.52, 2.22, .50, 'hips')):
    m.add(blade([(0, y - .10, z - .10), (0, y + L * .2, z + .02), (0, y + L * .62, z + .10), (0, y + L, z + .32)], .17, .06, up=(0, -.2, 1), art=RIND), b)
# ---- the tail: a dark stem with three leaf blades
m.add(tube(TP, [.095, .070, .055, .040], 12, 5).paint('#ffffff').surface('smooth').brush(stemart((K0, K1, K2), .9, 2.1)), bones=['rump'] + TAIL, power=6)
A.follow(TAIL, .45, 2.5, 6, 'z')
for x, L in ((0, .86), (.26, .66), (-.26, .66)):
    o = A_(*TP[-1])
    m.add(blade([o + UP * .14, o + A_(x * .5, .10, -.16), o + A_(x, .10, -.44), o + A_(x * 1.3, -.06, -L)], .12, .03, up=(0, 1, .2)), TAIL[-1])

# ---- effects: lances of leaf that run through the ground, the verdict: a crown of golden blades
HITP = A_(0, -6.0, 0)
SHOOT = []


def lance(name, p, h, w, art, lean=(0, 0)):
    b = fxbone(m, name, p)
    p = A_(*p)
    m.add(blade([p - UP * .1, p + UP * h * .3, p + UP * h * .7 + A_(*lean, 0) * .4, p + UP * h + A_(*lean, 0)], w, w * .45, up=(0, -1, .1), art=art, prof=(.6, 1., .7, 0)), b)
    return b


for i in range(5):
    SHOOT.append(lance(f'fx_run{i}', ((-1) ** i * .24, -2.1 - .75 * i, 0), 1.0 + .2 * i, .13 + .012 * i, lambda b: bladeart(b), (0, -.35)))
BIG = [lance(f'fx_big{i}', HITP + A_(x, y, 0), h, w, GOLDB, (x * 1.2, y * 1.2)) for i, (x, y, h, w) in enumerate(((0, 0, 3.0, .26), (.48, .16, 2.2, .20), (-.48, .10, 2.3, .20), (.22, -.44, 1.9, .18), (-.26, -.42, 2.0, .18)))]
WALL = [lance(f'fx_wall{i}', (sin(a) * 1.45, -cos(a) * 1.85 + .1, 0), 1.9 + .4 * (i % 3), .20, lambda b: bladeart(b), (-sin(a) * .45, cos(a) * .45)) for i, a in enumerate(2 * pi * (np.arange(8) + .5) / 8)]
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.5, .28, '#fff3c4', '#ffb52a', .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_sun', SC + NX * .2, NX); m.add(fxring(1.75, .20, '#fff3c4', '#ffb52a', .75).aim(SC + NX * .2, NX, UP), 'fx_sun')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(2.05, .22, '#fff3c4', '#ffb52a', .7).move(0, 0, .04), 'fx_guard')
PET = petals_fx(m, 'pet', HITP + UP * 1.6, 12, .34, .13, petalart(.34, .13, ('#a8480a', '#ffb514', '#ffe982'), lines=5), 'ray')



def shoot(name, p, h, w, lean):
    """A young shoot, full of light: gold at the foot, bright green, nearly white at the point."""
    b = fxbone(m, name, p); p = A_(*p); o = A_(*lean, 0)
    for x, k_, t_ in ((0, 1, 1), (.55, .62, .8), (-.55, .55, .8)):
        s = A_(x * w * 1.2, 0, 0); g = tube([p - UP * .1 + s * .2, p + UP * h * k_ * .32 + s + o * .1, p + UP * h * k_ * .7 + s * 1.5 + o * .45, p + UP * h * k_ + s * 2.1 + o], [w * .22 * t_, w * .52 * t_, w * .34 * t_, .004], 6, 2, sharp=181)
        m.add(fxcol(g, (g.v[:, 2] - p[2]) / (h * k_), ('#e8a21e', '#8fd42a', '#c8ff5a', '#fbffd0'), 1.), b)
    return b


RUN = [shoot(f'fx_shoot{i}', (((-1) ** i) * (.34 - .03 * i), -1.75 - .72 * i, 0), 1.15 + .20 * i, .34 + .03 * i, (0, -.45)) for i in range(6)]

# ---- moves: proud; the weight on the hind legs, one hoof lifted, the head turned to the enemy
HH, FH = .74, .60
F = lambda **k: {f'foot.{a}': b for a, b in k.items()}
cape = lambda a, b=0., c=0.: {'cape1.L': (0, -a, -b), 'cape1.R': (0, a, b), 'cape2.L': (0, -c, 0), 'cape2.R': (0, c, 0)}
A.ready |= {'@hips': (0, .04, -.07), 'hips': (-3, 0, 6), 'belly': (0, 0, -4), 'chest': (-3, 0, -6), 'neck1': (0, 0, -4), 'neck2': (-2, 0, -4), 'neck3': (3, 0, -5), 'head': (8, 0, -7),
            'sole.fR': (34, 0, -6), 'sole.fL': (0, 0, 5), 'sole.hR': (0, 0, -8)} | F(hL=(.42, 1.34, HH), hR=(-.42, .96, HH), fL=(.46, -.62, FH), fR=(-.42, -.70, FH + .34)) | cape(0)
A.play('idle', 116, {29: {'neck2': (-3, 0, 0), '%ray': (-.06, 0, 0)} | cape(3), 58: {'@hips': (0, .05, -.10), 'chest': (-1, 0, -5), 'neck1': (1, 0, 0), 'neck3': (3, 0, 2), 'head': (7, 2, 8), 'foot.fR': (-.42, -.68, FH + .28)} | cape(7, 3), 87: {'neck2': (-3, 0, 2), '%ray': (-.06, 0, 0)} | cape(3)}, loop=True, blink=(36, 92), step=4)
HIT = 42
rear = {'@hips': (0, .26, .10), 'hips': (-26, 0, 0), 'belly': (0, 0, 0), 'chest': (-12, 0, 0), 'neck1': (6, 0, 0), 'neck2': (8, 0, 0), 'neck3': (10, 0, 0), 'head': (12, 0, 0), '%ray': (-.18, 0, 0), 'sole.fL': (50, 0, 0), 'sole.fR': (40, 0, 0)} | F(hL=(.44, 1.18, HH), hR=(-.44, .92, HH), fL=(.44, -1.30, 2.10), fR=(-.44, -1.10, 1.74)) | cape(30, 6, 12)
stamp = {'@hips': (0, -.32, -.16), 'hips': (12, 0, 0), 'belly': (0, 0, 0), 'chest': (12, 0, 0), 'neck1': (14, 0, 0), 'neck2': (10, 0, 0), 'neck3': (4, 0, 0), 'head': (-16, 0, 0), '%ray': (-.10, 0, 0), 'sole.fR': (0, 0, 0)} | F(hL=(.46, 1.14, HH), hR=(-.46, .90, HH), fL=(.50, -1.14, FH), fR=(-.50, -.94, FH)) | cape(-6, -12, -8)
K = {}
show(K, 'fx_sun', (13, .3, (0, .55, .10), (-34, 0, 0)), (21, .85, (0, .60, .12), (-34, 0, 0)), (27, .5, (0, .2, 0), (-10, 0, 0)), (30, .02, (0, -.2, -.2)))
for i, b in enumerate(RUN):                                                  # a wave of shoots that runs to him: each springs up, and sinks when the next but one stands
    f0 = 29 + 2 * i
    show(K, b, (f0, (.5, .05, .5)), (f0 + 2, (.9, .95, .9)), (f0 + 4, (1.08, 1.12, 1.08)), (f0 + 7, 1.0), (f0 + 13, 1.0), (f0 + 21, (.5, .04, .5)))
for i, b in enumerate(BIG):
    f0 = HIT - 4 + i
    show(K, b, (f0, (.6, .05, .6)), (f0 + 5, (1.05, 1.1, 1.05)), (f0 + 9, 1.0), (66 + i, 1.0), (76 + i, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_ring', (HIT - 2, .2), (HIT + 6, 1.0), (HIT + 15, 1.35), (HIT + 20, .02))
fly(K, PET, HIT + 1, HIT + 32, far=1.5, fall=1.5, size=1.1)
toss = stamp | {'@hips': (0, -.16, -.10), 'hips': (2, 0, 0), 'chest': (0, 0, 0), 'neck1': (-6, 0, 0), 'neck2': (-8, 0, 0), 'neck3': (-6, 0, 0), 'head': (-30, 0, 0), '%ray': (-.22, 0, 0)} | cape(18, 2, 6)
A.play('attack', 88, {14: rear, 21: rear | {'@hips': (0, .28, .14)} | cape(36, 6, 14), 28: stamp, 33: stamp | {'@hips': (0, -.36, -.22), 'neck1': (22, 0, 0), 'neck2': (16, 0, 0), 'neck3': (10, 0, 0), 'head': (4, 0, 0)}, HIT: toss, 48: toss | {'head': (-22, 0, 0), 'neck2': (-4, 0, 0)}, 58: stamp | {'@hips': (0, -.20, -.12), 'neck1': (4, 0, 0), 'neck2': (2, 0, 0), 'neck3': (2, 0, 0), 'head': (-2, 0, 0), 'chest': (4, 0, 0), 'hips': (4, 0, 0)} | cape(4), 72: {'@hips': (0, -.05, -.05), 'foot.fL': (.46, -.80, FH + .3)}}, hit=HIT, fxkeys=gone(K, 88))
g_ = {'@hips': (0, .18, -.30), 'hips': (4, 0, 0), 'belly': (0, 0, 0), 'chest': (8, 0, 0), 'neck1': (18, 0, 0), 'neck2': (18, 0, 0), 'neck3': (14, 0, 0), 'head': (14, 0, 0), '%ray': (.45, 0, 0), 'sole.fR': (0, 0, 0)} | F(hL=(.50, 1.26, HH), hR=(-.50, 1.18, HH), fL=(.50, -.62, FH), fR=(-.50, -.56, FH)) | cape(10, -52, 4)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 8 // 2
    show(K, b, (5 + q, (.6, .05, .6)), (14 + q, (1.05, 1.1, 1.05)), (18 + q, 1.0), (52 + q, 1.0), (60 + q, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_guard', (9, .4), (18, 1.0), (32, .94), (52, 1.0), (60, .02))
A.play('defend', 72, {14: g_, 22: g_ | {'@hips': (0, .28, -.32)}, 52: g_}, guard=(14, 53), fxkeys=K)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 8 // 2
    show(K, b, (q, (.6, .05, .6)), (12 + q, (1.05, .85, 1.05)), (30 + q, (1, .8, 1)), (42 + q, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_guard', (28, .3), (38, 1.0), (48, 1.2), (53, .02))
bud = {'*root': .46, 'root': (0, 0, -70), '@hips': (0, 0, -.84), 'hips': (0, 0, 0), 'belly': (0, 0, 0), 'chest': (10, 0, 0), 'neck1': (34, 0, 0), 'neck2': (30, 0, 0), 'neck3': (20, 0, 0), 'head': (16, 0, 0), '%ray': (1., 0, 0), 'sole.fR': (0, 0, 0)} | F(hL=(.46, 1.20, HH), hR=(-.46, 1.20, HH), fL=(.46, -.56, FH), fR=(-.46, -.56, FH)) | cape(12, -58, 4)
A.play('summon', 78, {0: bud, 9: bud | {'*root': .52}, 30: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.60)}, 45: rear | {'*root': 1., 'root': (0, 0, 0)}, 54: rear | {'*root': 1., 'root': (0, 0, 0), '%ray': (-.08, 0, 0)}, 65: {'*root': 1., '@hips': (0, 0, -.12)} | cape(12), 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=34, pitch=-8, zoom=1.04, fov=40), ao_tint='#0c2a24', ao=.5)
