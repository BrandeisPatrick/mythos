"""Gantodile, the Thing that Was Several - Puppet deck. A beast on all fours that somebody has put together from two mannequins, waist to waist: four long arms for legs, the elbows higher than the back, a tail of forearms with a hand at its end.
Where the first neck stops there is no head but a steel trap, set, with a plate of light in it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('gantodile', 'Gantodile, the Thing that Was Several', deck='Puppet', attribute='WATER', type='Machine', level=3, atk=1500, defense=1600, range='melee', reach=3.3, accent='#c86aff',
           lore='The workshop was one beast short and had arms to spare. It has never learned which of its hands is the first, so it puts all of them down at once.')
LO, HI = 0, 1.7
C = V3(0, .22, .80)
Rf = turn3(84, 0, 5)                                       # the first mannequin: breast to the ground, neck to the front
Rr = turn3(-78, 0, -6) @ turn3(0, 0, 180)                  # the second one the other way round
WF, WR_ = C + V3(0, -.02, .02), C + V3(0, .10, .0)
fr = lambda x, y, z: WF + Rf @ V3(x, y, z)
re = lambda x, y, z: WR_ + Rr @ V3(x, y, z)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', WF, fr(0, 0, .4), 'root')
m.bone('rear', WR_, re(0, 0, .4), 'body')
NECK = fr(0, .0, .76)

# ---- two breasts of black lacquer, one iron waist
def breast(up):
    def fn(t):
        t.paint(LACQ)
        a = np.arctan2(t.wx, t.wy)                         # the back of the mannequin looks up
        t.paint(SHEEN, S(np.cos(a - .5), .82, 1) * .6).paint('#9aa0b8', S(np.cos(a - .5), .97, 1) * .5).paint('#5a2a7a', S(np.cos(a + 1.3), .84, 1) * .6)
        z = t.wz
        for zz in (.245, .735):
            g = t.soft(.014 - np.abs(z - zz))
            t.paint(GUN, g).light(.4, g * S(np.cos(a - .5), .6, 1), STEEL).raise_(.006, g)
        b_ = S(t.wy, 0, .05)
        l = t.soft(.005 - np.abs(t.wx)) * b_
        t.paint(VOID, l).raise_(-.006, l)
        if up:
            crack(t, [(.0, .70), (-.03, .62), (.02, .54), (-.02, .45), (.01, .36)], .0065, 'back')
            crack(t, [(.02, .54), (.08, .57), (.11, .53)], .0045, 'back')
            crack(t, [(-.02, .45), (-.08, .43)], .0045, 'back')
        dusk(t, .2, 1.05, .8)
    return fn
tk = [(.20, .085, .075, .08, 0), (.26, .125, .105, .10, .01), (.38, .185, .140, .125, .02), (.54, .240, .160, .145, .025), (.66, .230, .140, .14, .02), (.75, .14, .10, .10, .01), (.80, .07, .06, .06, 0)]
m.add(place(hull(tk, 28).use('bone'), Rf, WF, breast(1)), 'body')
m.add(place(hull([(z * .95, w * .92, a * .92, b * .92, k) for z, w, a, b, k in tk], 28).use('bone'), Rr, WR_, breast(0)), 'rear')
sp = tube([fr(0, 0, .28), fr(0, .01, .10), (WF + WR_) / 2 + V3(0, 0, .03), re(0, .01, .10), re(0, 0, .28)], [.080, .064, .062, .064, .080], 18, 6)
def ribs(t):
    iron(t, .2, 1.1)
    s_ = t.soft(.007 - np.abs((t.z % .050) - .025))
    t.paint(VOID, s_).raise_(-.014, s_)
m.add(sp.use('metal').brush(ribs), 'body')

# ---- four long arms to stand on
FOOT = {'fL': (V3(.80, -.92, .15), (.25, -.96, -.20)), 'fR': (V3(-.86, -.62, .15), (-.35, -.92, -.20)), 'hL': (V3(.92, .82, .15), (.62, -.76, -.20)), 'hR': (V3(-.84, 1.06, .15), (-.55, -.80, -.20))}
SOCK = {'fL': fr(.31, .02, .62), 'fR': fr(-.31, .02, .62), 'hL': re(-.29, .02, .58), 'hR': re(.29, .02, .58)}
LEN = {'f': (.70, 1.02), 'h': (.74, 1.06)}
for k, (T, d) in FOOT.items():
    sg = 1 if k[1] == 'L' else -1
    own = 'body' if k[0] == 'f' else 'rear'
    m.bone('paw' + k, T, T + unit(d) * .25, 'root')
    E_ = reach(m, 'leg' + k, own, SOCK[k], 'paw' + k, T, (sg * .55, .10 if k[0] == 'f' else .25, 1.), *LEN[k[0]])
    ball_joint(m, own, SOCK[k], .118, (0, .3, 1), .2, 1.2)
    bone_(m, f'leg{k}1', SOCK[k], E_, .076, .052, 1.15, .2, 1.6, (.105, .072), seg=16)
    ball_joint(m, f'leg{k}2', E_, .086, (0, 1, 0), .2, 1.6)
    bone_(m, f'leg{k}2', E_, T, .070, .040, 1.22, 0, 1.6, (.075, .045), seg=16)
    ball_joint(m, 'paw' + k, T, .058, (1, 0, 0), -.3, 1.2)
    long_hand(m, 'paw' + k, T + unit(d) * .035, d, (0, -.15, 1), 1.30, 20, (-6, 14, 16), side=-sg, lo=-.3, hi=1.2, thumb=False)

# ---- the tail: three forearms and a hand that feels its way
TW = [re(0, .0, .74), re(0, .0, .74) + V3(.05, .34, .22), re(0, .0, .74) + V3(-.02, .62, .56), re(0, .0, .74) + V3(-.16, .62, .98)]
for i in range(3):
    m.bone(f'tail{i}', TW[i], TW[i + 1], f'tail{i - 1}' if i else 'rear')
    ball_joint(m, f'tail{i}', TW[i], .088 - .014 * i, (1, 0, 0), .2, 1.8)
    bone_(m, f'tail{i}', TW[i], TW[i + 1], .062 - .009 * i, .046 - .007 * i, 1.18, .2, 2., (.072 - .012 * i, .055 - .008 * i), seg=12)
Wt = TW[3]
m.bone('hand', Wt, Wt + V3(-.05, -.15, .2), 'tail2')
ball_joint(m, 'hand', Wt, .046, (1, 0, 0), .2, 1.8)
long_hand(m, 'hand', Wt + V3(-.01, -.02, .03), (-.16, -.62, .75), (.05, .78, .62), 1.18, 16, (24, 30, 30), side=1, lo=.2, hi=1.9, thumb=False)

# ---- the head: a trap that is set
HG = NECK + V3(-.02, -.20, .02)                            # the hinge
Rh = turn3(6, 12, -10)
hd = lambda x, y, z: HG + Rh @ V3(x, y, z)
m.bone('head', NECK, HG, 'body')
m.bone('jawU', HG, hd(0, -.3, .15), 'head')
m.bone('jawL', HG, hd(0, -.3, -.15), 'head')
def neck(t):
    iron(t, .2, 1.1)
    s_ = t.soft(.006 - np.abs((t.z % .036) - .018))
    t.paint(VOID, s_).raise_(-.011, s_)
m.add(tube([fr(0, 0, .72), NECK, HG], [.080, .062, .070], 16, 5).use('metal').brush(neck), 'head')
BOW = [(.235, .02, 0), (.30, -.16, 0), (.285, -.38, 0), (.17, -.57, 0), (0, -.64, 0), (-.17, -.57, 0), (-.285, -.38, 0), (-.30, -.16, 0), (-.235, .02, 0)]
GAPE = {'jawU': 34, 'jawL': -26}
hinge = tube([hd(-.29, 0, 0), hd(.29, 0, 0)], .048, 16, 1, cap='flat')
m.add(hinge.use('metal').brush(lambda t: iron(t, .3, 1.2)), 'head')
for sx in (1, -1):
    m.add(ring(.082, .020, 22, 8).aim(hd(sx * .20, 0, 0), Rh @ V3(1, 0, 0)).use('metal').brush(lambda t: iron(t, .3, 1.2, BRASS)), 'head')
for b, g_ in GAPE.items():
    up = 1 if b == 'jawU' else -1
    Rj = Rh @ turn3(-g_)
    pts = [HG + Rj @ (V3(*p) * (1 if up > 0 else .95)) for p in BOW]
    m.add(fangs(pts, Rj @ V3(0, 0, -up), lambda q: .085 + .085 * math.sin(math.pi * q) ** 2, 17 if up > 0 else 15, .026, .062), b)
    # the ridge over each jaw: a long blank half of a lacquer oval, like a face that was cut in two
    rows = []
    for a in np.linspace(0, np.pi, 19):
        x, y = math.cos(a) * .285, .02 - math.sin(a) ** .8 * .62
        rows.append([HG + Rj @ (V3(x * k, .0 + (y - .0) * (1 - .55 * (1 - k)) - .10 * (1 - k), up * (.055 + h)) * (1 if up > 0 else .95)) for k, h in ((1, 0), (.94, .070), (.74, .135), (.42, .175), (.02, .190))])
    sh = loft(rows if up > 0 else rows[::-1], res=2, cross=1, sharp=180).solidify(.022)
    sh.p0 = (sh.v - HG) @ Rj
    def shellp(t, up=up):
        t.paint(LACQ if up > 0 else LACQ)
        t.paint(SHEEN, S(t.n[:, 2], .55, .95) * .65).paint('#9aa0b8', S(t.n[:, 2], .93, 1) * .4).paint('#5a2a7a', S(t.n[:, 0], .5, 1) * .4)
        ins = S(-(t.n @ (Rj @ V3(0, 0, up)).astype(np.float32)), .1, .4)
        t.paint('#1a0626', ins).paint('#7a22c0', ins * S(t.y, -.45, .0) * .6)
        s_ = t.soft(.004 - np.abs(t.x)) * (1 - ins)
        t.paint(VOID, s_).raise_(-.006, s_)
        dusk(t, .2, 1.4, .85, .3)
    m.add(sh.use('bone').brush(shellp), b)
# the plate in its mouth
pl = lathe([(0, 0), (.115, 0), (.125, .012), (.115, .026), (.0, .034)], 28, 2)
m.add(pl.aim(hd(0, -.27, -.06), Rh @ V3(0, -.10, 1)).paint('#c044ff').tint('#f4d0ff', 1 - S(np.hypot(pl.v[:, 0] - hd(0, -.27, -.06)[0], pl.v[:, 1] - hd(0, -.27, -.06)[1]), .02, .10)).use(VIO), 'head')
m.add(tube([hd(0, 0, 0), hd(0, -.14, -.07), hd(0, -.27, -.065)], [.034, .026, .022], 10, 3).use('metal').brush(lambda t: iron(t, .2, 1.2)), 'head')

# ---- the stage
sky(m, (0, 0, 3.4))
m.solid('body', 5, (.6, .8, .4), fr(0, 0, .4), [], 0, fixed=True)
m.solid('rear', 5, (.6, .8, .4), re(0, 0, .4), [], 0, fixed=True)
m.solid('head', 2, (.5, .4, .2), HG, [], 0, fixed=True)
m.bodies['rear'].up = m.bodies['head'].up = 'body'
for b in GAPE:
    m.solid(b, 1, (.5, .6, .2), HG, [], 0, fixed=True)
    m.bodies[b].up = 'head'
for k, (T, d) in FOOT.items():
    m.solid('paw' + k, 1, (.2, .3, .1), T, [], 0, fixed=True)
for i in range(3):
    m.solid(f'tail{i}', .35 - .06 * i, (.2, .2, .4), None, [TW[i + 1]], 0)
    m.link(f'tail{i}', f'tail{i - 1}' if i else 'rear', TW[i], None, 75, 9 if i else 14)
m.solid('hand', .15, (.2, .2, .3), Wt + V3(-.03, -.12, .15), [], 0)
m.link('hand', 'tail2', Wt, None, 70, 8)
strand(m, 'back', 'body', fr(.02, .15, .60), 1.75, (.04, .08))
strand(m, 'rear', 'rear', re(0, .14, .50), 1.75, (-.04, .10))
strand(m, 'jaw', 'jawU', HG + Rh @ turn3(-34) @ V3(0, -.40, .235), 1.45, (.03, .05))
strand(m, 'hand', 'hand', Wt + V3(.0, .035, .035), 1.0, (-.05, .1))
for v_ in m.threads.values():
    v_['L'] += 1.2
cut_light(m, 'ca', 'body', fr(-.30, .12, .62), (-.6, .1, .8), .55)
m.drag, m.air = 5., 1.8

dark_drapes(m, 2.7, 1.9, -1.95, .04)

m.stance({})
m.hang(120)
L, Z = 120, (0, 0, 0)
def jaws(tab):
    """1: as it is set; 0: shut."""
    return {b: dict(rot={f: (g_ * (1 - o), 0, 0) for f, o in tab.items()}) for b, g_ in GAPE.items()}
def step(k, tab):
    return {'paw' + k: dict(loc=tab)}
m.act('idle', L, move={'body': dict(loc=jerks({0: Z, 30: (.05, -.03, -.03), 70: (-.05, 0, .03), 104: Z, L: Z}, 6), rot=jerks({0: Z, 30: (0, 4, 3), 70: (0, -4, -3), 104: Z, L: Z}, 6)),
                       'rear': dict(rot=jerks({0: Z, 44: (0, -7, 0), 84: (0, 5, 4), 110: Z, L: Z}, 6)), 'head': dict(rot=jerks({0: Z, 20: (0, 46, 0), 26: (0, 40, 0), 60: (6, -24, 24), 98: Z, L: Z}, 4)), **jaws(jerks({0: 1, 50: .72, 56: 1.08, 62: 1, L: 1}, 3)),
                       **step('fR', {0: Z, 26: Z, 29: (0, -.04, .16), 32: (0, -.10, 0), 74: (0, -.10, 0), 77: (0, -.05, .14), 80: Z, L: Z})}, loop=True)
# The jaws open as far as they go, laid on the side so that one sees into them; it leaps, bites, and turns over once with him, as crocodiles do. Then it lets go and creeps back.
R0, R1 = 28, 46                                                           # it rolls
AX_ = V3(0, 0, .78)                                                        # the line it turns about lies this high
def roll(f):
    return 360 * float(S(f, R0, R1))
def round_(p, f, tuck):
    """Where a paw is while the body turns: carried round with it, drawn in."""
    a = math.radians(roll(f)); q = (p - AX_) * (1, 1, 1); q = V3(q[0] * tuck, q[1] * (.55 + .45 * tuck), q[2] * tuck)
    return AX_ + V3(q[0] * math.cos(a) + q[2] * math.sin(a), q[1], -q[0] * math.sin(a) + q[2] * math.cos(a))
BODY = {0: (0, 0, 0), 8: (0, .22, -.16), 16: (0, .30, .20), 19: (0, .20, .24), 23: (0, -.95, .34), 26: (0, -1.36, .06), 29: (0, -1.42, .0), 45: (0, -1.30, .0), 50: (0, -1.22, -.08), 60: (0, -.45, .02), 70: (0, 0, 0)}
by = track(BODY)
bl, br, paws = {}, {}, {k: ({}, {}) for k in FOOT}
WALK = {'fL': (15, 25, 50, 57), 'fR': (16, 26, 56, 63), 'hL': (18, 28, 54, 61), 'hR': (19, 29, 60, 67)}   # when each leaves its place, lands beside him, leaves again, is home
tilt = track({0: Z, 8: (7, 0, 0), 16: (-22, 0, 0), 19: (-22, 0, 0), 23: (-12, 0, 0), 26: (4, 0, 0), 29: (0, 0, 0), 45: (0, 0, 0), 50: (6, 0, 0), 60: Z, 76: Z})
FWD = V3(0, -1.25, 0)
for f in range(0, 77):
    o = V3(*by(f)); a = math.radians(roll(f)); c_ = AX_ - np.array(WF, float)
    # the body turns about the line AX_, not about its own joint
    v = -c_; r_ = V3(v[0] * math.cos(a) + v[2] * math.sin(a), v[1], -v[0] * math.sin(a) + v[2] * math.cos(a))
    lift_ = .10 * math.sin(math.pi * float(S(f, R0, R1)))
    bl[f] = tuple(o + c_ + r_ + V3(0, 0, lift_)); t_ = tilt(f); br[f] = (t_[0], roll(f), t_[2])
    for k, (T, d) in FOOT.items():
        a0, a1, b0, b1 = WALK[k]; T = np.array(T, float)
        w = float(S(f, a0, a1) * (1 - S(f, b0, b1))); hop = .42 * math.sin(math.pi * float(S(f, a0, a1))) + .20 * math.sin(math.pi * float(S(f, b0, b1)))
        p_ = FWD * w + V3(0, 0, hop)
        tk_ = 1 - .42 * float(S(f, R0, R0 + 5) * (1 - S(f, R1 - 4, R1 + 1)))
        q_ = round_(T, f, tk_) + V3(0, 0, lift_) if R0 <= f <= R1 + 1 else T
        paws[k][0][f] = tuple(q_ - T + p_); paws[k][1][f] = (0, roll(f), 0)
m.act('attack', 76, move={'body': dict(loc=bl, rot=br), 'head': dict(rot={0: Z, 9: (-4, 14, 0), 17: (2, 44, 0), 23: (-2, 44, 0), 26: (2, 30, 0), 29: (0, 0, 0), 46: (0, 0, 0), 50: (6, -14, 0), 54: (0, 10, 0), 62: Z}), 'rear': dict(rot={0: Z, 14: (0, -10, 0), 24: (0, 8, 0), 29: Z, 34: (0, -26, 0), 41: (0, -20, 0), 47: (0, 10, 0), 54: Z}),
                          **jaws({0: 1, 9: 1.6, 17: 2.15, 23: 2.25, 25: 1.5, 26: .10, 28: .22, 30: .02, 46: .02, 50: 1.5, 58: .7, 66: 1}), **{'paw' + k: dict(loc=l, rot=r) for k, (l, r) in paws.items()}}, step=1, hit=26)
m.act('defend', 68, move={'body': dict(loc={0: Z, 12: (0, .20, -.30), 45: (0, .20, -.30), 58: Z}, rot={0: Z, 12: (6, 0, 0), 45: (6, 0, 0), 58: Z}), 'head': dict(rot={0: Z, 12: (14, 0, 0), 45: (14, 0, 0), 58: Z}), **jaws({0: 1, 12: .3, 45: .3, 56: 1})}, bones=lambda f: draw_drapes(f, (6, 15), (45, 56)), guard=(15, 45))
# summon: a heap of limbs is dropped on the card; then one thread after the other is drawn tight, and with every one a limb is jerked to its place, until the last one opens the jaws
def lies(k, at, x, y, high):
    """A paw: thrown down at (x, y), left lying, and at `at` jerked up and set where it belongs."""
    return step(k, {0: (x * .6, y * .6, high), 6: (x * .9, y * .9, high * .55), 10: (x, y, .02), at: (x, y, .02), at + 3: (x * .45, y * .45, .52), at + 6: (0, 0, .0), at + 8: (0, 0, .05), at + 10: Z})
heap = {0: (.0, .0, 2.5), 5: (0, 0, 1.45), 10: (0, 0, -.52), 13: (0, 0, -.42), 16: (0, 0, -.52), 18: (0, 0, -.52), 22: (.05, .05, -.34), 25: (.05, .05, -.38), 28: (-.05, 0, -.20), 31: (-.05, 0, -.24), 34: (.04, 0, -.04), 37: (.04, 0, -.08), 41: (0, 0, .16), 46: (0, 0, -.03), 52: Z}
tips = {0: (24, 40, 20), 10: (6, 16, 10), 18: (6, 16, 10), 22: (0, -15, 5), 25: (0, -13, 5), 28: (9, 13, 0), 31: (8, 11, 0), 34: (-10, -8, -4), 37: (-8, -7, -4), 41: (-8, 4, 0), 47: (3, 0, 0), 53: Z}
m.act('summon', 68, move={'body': dict(loc=heap, rot=tips), 'rear': dict(rot={0: (0, 40, 0), 10: (0, -22, 0), 18: (0, -22, 0), 22: (0, 20, 0), 28: (0, -14, 0), 34: (0, 10, 0), 41: (0, -4, 0), 48: Z}),
                          'head': dict(rot={0: (30, -40, 0), 10: (34, 62, 0), 22: (32, 50, 8), 28: (34, 66, -6), 34: (32, 54, 0), 43: (32, 56, 0), 47: (-16, -8, 0), 52: (4, 0, 0), 57: Z}), **jaws({0: .12, 9: .12, 11: .5, 14: .15, 46: .12, 50: 1.75, 53: .55, 57: 1.15, 61: 1}),
                          **lies('hR', 18, .30, -.55, 2.1), **lies('fL', 24, -.50, .60, 2.5), **lies('hL', 30, .30, -.35, 2.4), **lies('fR', 37, .75, .20, 2.2)},
      grip={f'tail{i}': {0: .03, 42: .03, 49: 1.3, 60: 1} for i in range(3)} | {'hand': {0: .02, 42: .02, 50: 1}}, reel={'rear': {0: 0, 15: 0, 19: 1}, 'back': {0: 0, 27: 0, 31: 1}, 'hand': {0: 0, 40: 0, 44: 1}, 'jaw': {0: 0, 42: 0, 46: 1}}, limp=20, step=1)
m.act('hit', 42, move={'body': dict(loc={0: Z, 5: (0, .28, .02), 15: (0, .14, -.10), 30: Z}, rot={0: Z, 5: (-10, 8, 6), 15: (4, 0, 0), 30: Z}), 'head': dict(rot={0: Z, 5: (-20, 30, 10), 16: (10, -10, 0), 30: Z}), **jaws({0: 1, 5: 1.4, 12: .5, 24: 1})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 1}})
m.act('defeat', 92, move={'body': dict(loc={0: Z, 8: (0, 0, .06), 22: (0, 0, .02), 34: (0, 0, -.56), 38: (0, 0, -.53), 42: (0, 0, -.56)}, rot={0: Z, 8: (0, 5, 0), 34: (0, 10, 0)}), 'rear': dict(rot={0: Z, 20: Z, 32: (0, -16, 0)}), 'head': dict(rot={0: Z, 24: Z, 38: (10, 30, 0), 42: (8, 28, 0)}), **jaws({0: 1, 30: 1, 40: 1.35, 52: 1.35, 57: .03, 60: .14, 63: .03}),
                          **{a: b for k, x, y in (('fL', .25, -.15), ('fR', -.25, .1), ('hL', .2, .1), ('hR', -.2, .15)) for a, b in step(k, {0: Z, 24: Z, 36: (x, y, 0)}).items()}}, cut={'hand': 8, 'rear': 14, 'back': 20, 'jaw': 26}, grip={'*': {0: 1, 12: 1, 26: .04}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=8, yaw=28, pitch=0, zoom=1.0, fov=40), soft=0)
