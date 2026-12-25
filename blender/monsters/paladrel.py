"""Paladrel, Four Times the Last Bow - Puppet deck. A duellist without a face, bent far forward over its strings: four arms, each pulled its own way, and where the hands should be, four long thin blades."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('paladrel', 'Paladrel, Four Times the Last Bow', deck='Puppet', attribute='LIGHT', type='Machine', level=4, atk=1900, defense=1300, range='melee', reach=3.3, accent='#c86aff',
           lore='It bows before every duel. Two of its arms learned to fence from its first opponent, the other two from the last; none of the four has ever been told that it is over.')
LO, HI = 0, 2.7
PEL = V3(0, .42, 1.30)
Rb = turn3(44, 10, -12)
at = lambda x, y, z: PEL + Rb @ V3(x, y, z)
NECK = at(0, -.02, .80)
HO = NECK + V3(.05, -.24, .10)
Rn = frame3((.10, -.98, .10), (-.62, .05, .78))
SH = {'.UL': at(.31, 0, .68), '.UR': at(-.31, 0, .68), '.LL': at(.25, .02, .38), '.LR': at(-.25, .02, .38)}
def arm(k, e, w, b):
    E_ = SH[k] + V3(*e)
    W_ = E_ + V3(*w)
    return E_, W_, unit(b)
ARM = {'.UL': arm('.UL', (.42, -.26, .24), (.26, -.38, .26), (.82, -.42, .42)), '.UR': arm('.UR', (-.46, .04, .32), (-.02, -.22, .52), (-.50, -.40, .78)),      # the four blades stand like a star
       '.LL': arm('.LL', (.50, .16, .02), (.32, -.20, -.42), (.66, -.36, -.62)), '.LR': arm('.LR', (-.34, .02, -.42), (-.24, -.06, -.46), (-.90, -.34, -.24))}
BL = 1.58
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', PEL, at(0, 0, .5), 'root')
m.bone('head', NECK, HO, 'body')
for k, (E_, W_, b) in ARM.items():
    m.bone('arm1' + k, SH[k], E_, 'body')
    m.bone('arm2' + k, E_, W_, 'arm1' + k)
    m.bone('sword' + k, W_, W_ + b * .5, 'arm2' + k)
HIP = {'.L': at(.12, 0, -.10), '.R': at(-.12, 0, -.10)}
KN = {'.L': HIP['.L'] + V3(.08, -.40, -.42), '.R': HIP['.R'] + V3(-.06, .10, -.58)}
AN = {'.L': KN['.L'] + V3(.02, .20, -.52), '.R': KN['.R'] + V3(-.02, .50, -.24)}
TO = {'.L': AN['.L'] + V3(.02, -.12, -.20), '.R': AN['.R'] + V3(0, .10, -.24)}
for q in ('.L', '.R'):
    m.bone('leg1' + q, HIP[q], KN[q], 'body')
    m.bone('leg2' + q, KN[q], AN[q], 'leg1' + q)
    m.bone('foot' + q, AN[q], TO[q], 'leg2' + q)

# ---- the body: a wasp waist of iron, a breast of black lacquer that has cracked down the middle
def breast(t):
    black(t, None, .7, -1, 1.2)
    x, z = t.wx, t.wz
    for sg in (1, -1):
        s_ = t.line([(sg * .03, .26), (sg * .15, .33), (sg * .21, .46)], .006, res=1)
        t.paint(VOID, s_).raise_(-.005, s_)
    for zz in (.255, .745):
        g = t.soft(.014 - np.abs(z - zz))
        t.paint(GUN, g).light(.4, g * S(np.cos(np.arctan2(x, -t.wy) - .7), .7, 1), STEEL).raise_(.006, g)
    crack(t, [(.0, .73), (.016, .64), (-.014, .56), (.010, .47), (-.010, .39), (.004, .29)], .0062)
    crack(t, [(-.014, .56), (-.075, .60), (-.11, .575)], .0042)
    crack(t, [(.010, .47), (.065, .445), (.085, .40)], .0042)
    dusk(t, -.1, .9, .85)
tk = hull([(.20, .085, .075, .08, 0), (.26, .125, .105, .10, .01), (.38, .185, .150, .115, .03), (.54, .235, .175, .13, .045), (.66, .225, .150, .13, .035), (.75, .14, .10, .10, .01), (.80, .07, .06, .06, 0)], 40)
m.add(place(tk.use('bone'), Rb, PEL, breast), 'body')
sp = tube([at(0, .0, -.06), at(0, .03, .08), at(0, .0, .26)], [.085, .060, .075], 18, 6)
def ribs(t):
    iron(t, .8, 2)
    s_ = t.soft(.006 - np.abs((t.z % .042) - .021))
    t.paint(VOID, s_).raise_(-.012, s_)
m.add(sp.use('metal').brush(ribs), 'body')
hp = hull([(-.20, .05, .06, .06, 0), (-.12, .15, .115, .12, 0), (-.03, .165, .12, .125, .01), (.04, .10, .09, .09, 0)], 28, .85, 3)
m.add(place(hp.use('bone'), Rb, PEL, lambda t: black(t, None, .7, -1.5, 1.)), 'body')
# two iron bars for the four shoulders
for a, b, y in (('.UL', '.UR', .02), ('.LL', '.LR', .06)):
    c = (SH[a] + SH[b]) / 2 + Rb @ V3(0, y, 0)
    m.add(tube([SH[a], c, SH[b]], [.055, .062, .055], 14, 4).use('metal').brush(lambda t: iron(t, .8, 2.4)), 'body')

# ---- neck, and the head: an empty oval of old bone, split from the crown to the chin
def neck(t):
    iron(t, 1., 2.6)
    s_ = t.soft(.005 - np.abs((t.z % .032) - .016))
    t.paint(VOID, s_).raise_(-.009, s_)
m.add(tube([at(0, 0, .77), NECK + V3(0, -.04, .05), HO + Rn @ V3(0, .05, -.18)], [.062, .046, .044], 14, 5).use('metal').brush(neck), 'head')
blank_head(m, 'head', Rn, HO, 1.18, [[(.006, .20), (-.004, .15), (.008, .09), (-.005, .03), (.006, -.03), (-.004, -.09), (.003, -.17)], [(.006, .20), (-.004, .15), (.008, .09), (-.005, .03), (.006, -.03), (-.004, -.09)], [(.008, .09), (.040, .115)]], 1., 2.4, face='#d8ccb8')
cl = shell([[at(k * .11, -.02 + .11 * (1 - abs(k)), .74), at(k * .17, .02 + .13 * (1 - abs(k)), .83), at(k * .21, .02 + .17 * (1 - abs(k)), .94 + .05 * abs(k))] for k in (-1, -.7, -.35, 0, .35, .7, 1)], .016, 3, 3)
def collar(t):
    black(t, None, .7, 1., 2.4)
    v_ = t.y / max(t.y.max(), 1e-6)
    t.paint(GUN, S(v_, .84, .88)).light(.4, S(v_, .92, .97), STEEL)
m.add(cl.use('bone').brush(collar), 'body')

# ---- four arms that end in blades
TIP = {}
for k, (E_, W_, b) in ARM.items():
    sg = 1 if k[2] == 'L' else -1
    up_ = k[1] == 'U'
    ball_joint(m, 'arm1' + k, SH[k], .098 if up_ else .086, (0, 1, 0), .4, 2.4)
    bone_(m, 'arm1' + k, SH[k], E_, .062, .044, 1.15, .3, 2.6, (.085, .062), seg=18)
    ball_joint(m, 'arm1' + k, E_, .070, (sg, .2, 0), .4, 2.4)
    bone_(m, 'arm2' + k, E_, W_, .056, .036, 1.25, .2, 2.8, (.060, .035), seg=18)
    side = unit(np.cross(b, V3(0, 0, 1) if abs(b[2]) < .8 else V3(0, 1, 0)))
    dn = unit(np.cross(side, b))
    # the bell of the sword sits on the wrist like a cuff
    bell = lathe([(0, .13), (.030, .125), (.036, .07), (.060, .035), (.112, .010), (.118, -.006), (.100, -.006), (.05, .015), (0, .02)], 26, 3, sharp=60)
    m.add(bell.aim(W_ - b * .03, b).use('metal').brush(lambda t: iron(t, .2, 2.8, '#4a505e')), 'sword' + k)
    m.add(ring(.115, .010, 26, 8).aim(W_ - b * .030, b).use('metal').brush(lambda t: iron(t, .2, 2.8, BRASS)), 'sword' + k)
    P = W_ + b * .02
    pth = [P, P + b * BL * .3, P + b * BL * .7 - dn * .012, P + b * BL - dn * .05]
    long_blade(m, 'sword' + k, pth, [.050, .060, .046, 0], unit(V3(0, -.78, .62) - b * (V3(0, -.78, .62) @ b)), .2, 2.8, .16, 4, (.02, .66), 1.1)
    TIP[k] = pth[-1]

# ---- legs that only just reach the floor
for q, sg in (('.L', 1), ('.R', -1)):
    ball_joint(m, 'leg1' + q, HIP[q], .090, (1, 0, 0), 0, 2)
    bone_(m, 'leg1' + q, HIP[q], KN[q], .080, .056, 1.12, 0, 2, (.07, .07), front=(0, -1, .3))
    ball_joint(m, 'leg1' + q, KN[q], .080, (1, 0, 0), 0, 2)
    bone_(m, 'leg2' + q, KN[q], AN[q], .068, .038, 1.28, 0, 2, (.07, .04))
    ball_joint(m, 'foot' + q, AN[q], .050, (1, 0, 0), 0, 2)
    d = unit(TO[q] - AN[q])
    m.add(tube([AN[q] + d * .02, AN[q] + d * .10, AN[q] + d * .19, TO[q] + d * .03], [.036, .050, .036, .006], 14, 5).use('bone').brush(lambda t: dusk(t.paint(LACQ).light(.4, S(t.n[:, 2], .2, .9), STEEL), 0, 1.5)), 'foot' + q)

# ---- the coat: two long torn tails of wine-dark cloth
def coat(t):
    fd = .5 + .5 * np.cos(t.x * 11)
    ins = S(-t.n[:, 1], .1, .5) * S(-t.n[:, 2], -.2, .3)
    t.paint('#3a0a1c').paint('#6a1630', S(fd, .55, 1) * .7).shade(.6, (1 - fd) ** 1.4, '#14030c')
    e = S(np.abs(t.x), .90, .93)
    t.paint(BRASS, e * (1 - S(np.abs(t.x), .965, .975)) * .8)
    t.paint('#180510', ins * .7)
    dusk(t, .1, 1.9, .8, .3)
rs = np.random.RandomState(9)
for q, sg in (('.L', 1), ('.R', -1)):
    A = at(sg * .10, .13, .10)
    way = spline([A, A + V3(sg * .06, .20, -.02), A + V3(sg * .16, .42, -.34), A + V3(sg * .24, .60, -.86), A + V3(sg * .30, .92, -1.22)], 6)
    pt = lambda v_: np.array([np.interp(v_ * (len(way) - 1), range(len(way)), way[:, j]) for j in range(3)])
    m.bone('tail1' + q, pt(0), pt(.5), 'body')
    m.bone('tail2' + q, pt(.5), pt(1), 'tail1' + q)
    U = np.linspace(-1, 1, 25)
    tr = np.interp(U, np.linspace(-1, 1, 9), np.where(np.arange(9) % 2, .72 + .1 * rs.rand(9), .92 + .08 * rs.rand(9)))
    cols = []
    for u, r_ in zip(U, tr):
        cols.append([pt(v_ * r_) + V3(u * np.interp(v_ * r_, [0, .2, .6, 1], [.11, .17, .23, .25]), -.10 * abs(u) ** 2 + .028 * math.cos(u * 11) * S(v_, 0, .3), .012 * math.cos(u * 11)) for v_ in np.linspace(0, 1, 9)])
    torn(m, cols, ['body', 'tail1' + q, 'tail2' + q], lambda u, v, p: np.stack([1 - S(v, .02, .16), S(v, .02, .16) - S(v, .38, .62), S(v, .38, .62)]), coat, .014)

# ---- the stage
sky(m, (0, 0, 4.2))
m.solid('body', 5, (.5, .4, .8), at(0, 0, .4), [], 0, fixed=True)
m.solid('head', .5, (.3, .3, .5), HO, [HO + Rn @ V3(0, 0, .22)], 0)
m.link('head', 'body', NECK, None, 85, 10)
for k, (E_, W_, b) in ARM.items():
    limp = k == '.LR'
    m.solid('arm1' + k, .5, (.2, .2, .6), None, [E_], 0)
    m.solid('arm2' + k, .4, (.2, .2, .6), None, [W_], 0)
    m.solid('sword' + k, .3, (.2, .2, 1.2), W_ + b * .45, [TIP[k], W_ + b * .7], 0)
    m.link('arm1' + k, 'body', SH[k], None, 150, 3 if limp else 22)
    m.link('arm2' + k, 'arm1' + k, E_, None, 140, 3 if limp else 22)
    m.link('sword' + k, 'arm2' + k, W_, None, 95, 6 if limp else 24)
for q in ('.L', '.R'):
    m.solid('leg1' + q, .7, (.2, .2, .6), None, [KN[q]], 0)
    m.solid('leg2' + q, .5, (.2, .2, .6), None, [AN[q]], 0)
    m.solid('foot' + q, .2, (.1, .1, .3), None, [TO[q] + (0, 0, .01)], 0)
    m.link('leg1' + q, 'body', HIP[q], None, 95, 7)
    m.link('leg2' + q, 'leg1' + q, KN[q], None, 110, 6)
    m.link('foot' + q, 'leg2' + q, AN[q], None, 60, 4)
    for n_, p in (('tail1' + q, 'body'), ('tail2' + q, 'tail1' + q)):
        a, b_ = (np.array(x) for x in m.bones[n_][:2])
        m.solid(n_, .10, (.4, .06, .6), None, [b_], 0)
        m.link(n_, p, a, None, 60, 1.6 if n_[4] == '1' else 1.)
ups = V3(0, 0, .07)
strand(m, 'UL', 'arm2.UL', ARM['.UL'][1] - unit(ARM['.UL'][1] - ARM['.UL'][0]) * .06 + (0, 0, .035), 1.75, (.05, .15))
strand(m, 'UR', 'arm2.UR', ARM['.UR'][1] + V3(0, .02, .03), 1.05, (-.05, .10))
strand(m, 'LL', 'arm1.LL', ARM['.LL'][0] + ups, 1.75, (.10, .10))
strand(m, 'LR', 'arm1.LR', ARM['.LR'][0] + V3(-.03, .03, .06), 2.05, (-.12, .12))
strand(m, 'back', 'body', at(0, .13, .62), 1.65, (0, .1))
strand(m, 'head', 'head', HO + Rn @ V3(0, .04, .24), 1.55, (.05, .1))
strand(m, 'knee', 'leg1.L', KN['.L'] + V3(0, -.03, .075), 2.3, (.06, .05))
for v_ in m.threads.values():
    v_['L'] += .8
cut_light(m, 'ca', 'leg1.R', KN['.R'] + V3(-.03, -.02, .07), (-.5, -.5, .6), .55)
m.drag, m.air = 5., 1.8

m.bone('fx_a', (0, -2.9, 1.1), (0, -2.9, 1.5), 'root')
m.add(violet_arc(1.0, 1.32, -30, 130).rot(0, -52, 0).rot(0, 0, 24).move(0, -2.7, 1.15), 'fx_a')
m.bone('fx_b', (0, -2.9, 1.1), (0, -2.9, 1.5), 'root')
m.add(violet_arc(1.0, 1.32, 40, 200).rot(0, 48, 0).rot(0, 0, -24).move(0, -2.75, 1.15), 'fx_b')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add(ripple(.75, .15, '#c86aff', .7).move(0, -2.9, 0), 'fx_ring')
dark_drapes(m, 2.6, 2.5, -1.95, .04)

m.stance({})
m.hang(120)
L = 112
Z = (0, 0, 0)
m.act('idle', L, move={'body': dict(loc=jerks({0: Z, 40: (0, -.02, .05), 82: (0, 0, -.02), 100: Z, L: Z}, 5), rot=jerks({0: Z, 40: (-3, 2, 5), 82: (3, 0, -3), 100: Z, L: Z}, 5))},
      aim={'head': jerks({0: Z, 22: (0, 44, 0), 28: (0, 38, 0), 66: (0, -20, 10), 98: Z, L: Z}, 3), 'arm2.UR': jerks({0: Z, 52: (-16, 0, 8), 90: Z, L: Z}, 3), 'arm1.LL': jerks({0: Z, 34: (0, -14, 0), 74: Z, L: Z}, 3), 'sword.UL': jerks({0: Z, 60: (0, 0, 14), 64: (0, 0, -4), 78: Z, L: Z}, 3)}, loop=True)
m.act('attack', 78, move={'body': dict(loc={0: Z, 11: (.05, .50, .10), 17: (.05, .54, .06), 25: (0, -1.45, .0), 31: (0, -1.62, .04), 42: (0, -1.40, .10), 58: (0, -.4, .12), 70: Z}, rot={0: Z, 11: (-26, 0, 20), 17: (-28, 0, 22), 25: (4, 0, -16), 31: (8, 0, -20), 40: (-6, 0, 16), 58: Z}), 'sky': dict(loc={0: Z, 14: (0, .4, 0), 28: (0, -1.2, 0), 42: (0, -1.2, 0), 66: Z})},
      aim=({'arm1.UR': {0: Z, 12: (-20, 0, -10), 17: (-24, 0, -12), 25: (52, 0, 22), 32: (62, 0, 26), 60: Z}, 'sword.UR': {0: Z, 14: (-30, 0, 0), 25: (18, 0, 0), 34: (24, 0, 0), 60: Z},
                  'arm1.UL': {0: Z, 12: (30, 0, 30), 21: (30, 0, 30), 28: (-14, 0, -20), 36: (-14, 0, -24), 62: Z}, 'arm2.UL': {0: Z, 14: (-50, 0, 0), 21: (-50, 0, 0), 28: Z},
                  'arm1.LL': {0: Z, 12: (0, 0, 40), 24: (0, 0, 40), 32: (-30, 0, -70), 40: (-30, 0, -80), 64: Z}, 'arm1.LR': {0: Z, 12: (20, 0, 0), 27: (20, 0, 0), 36: (-96, 0, 26), 44: (-100, 0, 30), 66: Z}, 'sword.LR': {0: Z, 27: Z, 36: (-60, 0, 0), 46: (-60, 0, 0), 66: Z}, 'head': {0: Z, 14: (0, 50, 0), 24: (0, 50, 0), 28: (0, -10, 0), 60: Z}}),
      grip={'arm1.LR': {0: 1, 10: 6, 50: 6, 62: 1}, 'arm2.LR': {0: 1, 10: 6, 50: 6, 62: 1}, 'sword.LR': {0: 1, 10: 4, 50: 4, 62: 1}}, carry=('body', {0: .7}),
      fx=[dict(bone='fx_a', start=20, peak=26, hold=28, end=37), dict(bone='fx_b', start=30, peak=36, hold=38, end=47), dict(bone='fx_ring', start=25, peak=32, hold=33, end=44)], hit=26)
m.act('defend', 68, move={'body': dict(loc={0: Z, 12: (0, .22, -.04), 45: (0, .22, -.04), 58: Z}, rot={0: Z, 12: (-20, 0, 0), 45: (-20, 0, 0), 58: Z})},
      aim={'arm1.UL': {0: Z, 13: (-20, 0, -60), 45: (-20, 0, -60), 58: Z}, 'arm1.UR': {0: Z, 13: (30, 0, 50), 45: (30, 0, 50), 58: Z}, 'arm1.LL': {0: Z, 13: (-30, 0, -60), 45: (-30, 0, -60), 58: Z}, 'head': {0: Z, 13: (0, -40, 0), 45: (0, -40, 0), 58: Z}}, carry=('body', {0: .5}),
      bones=lambda f: draw_drapes(f, (6, 15), (45, 56)), guard=(15, 45))
m.act('summon', 80, move={'body': dict(loc={0: (0, 0, 2.7), 16: (0, 0, -.42), 20: (0, 0, -.38), 40: (0, 0, -.38), 48: (0, 0, .12), 58: Z}, rot={0: (30, 0, 0), 16: (34, 0, 0), 40: (34, 0, 0), 48: (-14, 0, 0), 60: Z})},
      grip={'*': {0: .04, 38: .04, 42: 1}, 'arm1.UR': {0: .04, 42: .04, 47: 2, 60: 1}, 'arm2.UR': {0: .04, 42: .04, 47: 2, 60: 1}, 'arm1.UL': {0: .04, 48: .04, 53: 2, 64: 1}, 'arm2.UL': {0: .04, 48: .04, 53: 2, 64: 1}, 'arm1.LL': {0: .04, 54: .04, 59: 2, 68: 1}, 'arm2.LL': {0: .04, 54: .04, 59: 2, 68: 1}}, aim={'head': jerks({0: Z, 60: (0, 60, 0), 70: Z}, 3)}, carry=('body', {0: .8, 24: .5}), limp=50)
m.act('hit', 42, move={'body': dict(loc={0: Z, 5: (0, .34, .02), 15: (0, .18, -.05), 30: Z}, rot={0: Z, 5: (-26, 0, 12), 15: (8, 0, 0), 30: Z})}, grip={'*': {0: 1, 2: .06, 13: .06, 24: 1.5, 34: 1}})
m.act('defeat', 92, move={'body': dict(loc={0: Z, 10: (0, 0, .08), 24: Z, 40: (0, -.10, -1.02), 44: (0, -.10, -.96), 48: (0, -.12, -1.04)}, rot={0: Z, 10: (-12, 0, 0), 24: (0, 14, 0), 40: (34, 6, 0), 50: (40, 4, 0)})}, cut={'UL': 7, 'LL': 11, 'LR': 14, 'UR': 18, 'knee': 20, 'head': 22, 'back': 27}, grip={'*': {0: 1, 6: 1, 24: .03}, 'arm1.UL': {0: 1, 6: 1, 9: .03}, 'arm2.UL': {0: 1, 6: 1, 9: .03}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=8, yaw=6, pitch=-4, zoom=1.12, fov=40), soft=0)
