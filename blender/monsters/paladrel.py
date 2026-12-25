"""Paladrel, the Open Ribcage - Puppet deck. A sword stand that has learned to walk: a spine of iron, broad sabres for ribs, one cold flame hanging in the middle, and four blades to stand on.
The cage opens and snaps shut like a trap. One rib is missing: it has drawn that one itself and holds it over its empty face."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('paladrel', 'Paladrel, the Open Ribcage', deck='Puppet', attribute='LIGHT', type='Machine', level=4, atk=1900, defense=1300, range='melee', reach=3.3, accent='#c86aff',
           lore='Every duellist it has beaten left a sword between its ribs, and it has room for one more.')
LO, HI = 0, 2.8
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, .20, 1.02), (0, .20, 1.5), 'root')
SP = spline([V3(0, .30, 1.00), V3(0, .50, 1.40), V3(0, .52, 1.88), V3(0, .40, 2.28), V3(-.02, .14, 2.52), V3(-.04, -.10, 2.56)], 10)
sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(SP, axis=0), axis=1))]); sl /= sl[-1]
pt = lambda q: np.array([np.interp(q, sl, SP[:, j]) for j in range(3)])
def spine(t):
    iron(t, .6, 2.8)
    s_ = t.soft(.012 - np.abs((t.z % .105) - .052))
    t.paint(VOID, s_).raise_(-.03, s_)
m.add(tube(SP, np.interp(sl, [0, .3, .7, 1], [.13, .15, .135, .09]), 20, 2).use('metal').brush(spine), 'body')
pv = hull([(-.20, .10, .10, .10, 0), (-.10, .27, .24, .25, 0), (.04, .29, .24, .27, 0), (.12, .15, .13, .15, 0)], 26, .85, 3)
m.add(pv.move(0, .16, 1.02).use('metal').brush(lambda t: iron(t, .3, 1.6)), 'body')

# ---- the ribs: few and broad, their flats lean outwards like the petals of a bud
RIBS = {}
def rib_paint(t):
    e = np.abs(t.x) / (t.y + 1e-4)
    t.paint('#1e2233').light(.22, S(t.n[:, 2], 0, .85), STEEL).shade(.5, S(e, .08, .45) * (1 - S(e, .55, .68)), '#0a0612').paint('#a9b2ca', S(e, .70, .80))
    k = S(t.z, .08, .14) * (1 - S(t.z, .74, .86))
    t.paint('#4a1070', t.soft(.030 - np.abs(t.x)) * k * .85).paint('#e79cff', t.soft(.012 - np.abs(t.x)) * k)
    dusk(t, .5, 2.6, .85, .2)
for i, (q, out, fw, dz, W) in enumerate(((.24, .64, .70, -.16, .150), (.47, .86, .90, -.26, .178), (.71, .90, 1.02, -.36, .185))):
    P = pt(q)
    for q_, sg in (('.L', 1), ('.R', -1)):
        if i == 2 and sg < 0:
            continue                                        # this is the one it has drawn
        name = f'rib{i}{q_}'
        path = [P + V3(sg * .08, .02, .02), P + V3(sg * out * .66, .06, .09), P + V3(sg * out, -.26, .04), P + V3(sg * out * .96, -.64 * fw, dz * .45), P + V3(sg * out * .64, -1.02 * fw, dz * .9), P + V3(sg * out * .22, -1.26 * fw, dz * 1.3)]
        pts = spline(path, 6)
        T = np.gradient(pts, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None]
        n_ = len(pts)
        wd = np.interp(np.linspace(0, 1, n_), [0, .2, .45, .7, .88, 1], np.array([.55, .85, 1., 1., .76, 0])) * W
        rad = pts * (1, 1, 0) - V3(0, -.20, 0)
        rad /= np.linalg.norm(rad, axis=1)[:, None]
        up = V3(0, 0, .80) - rad * .60
        up = np.array([unit(u - t * (u @ t)) for u, t in zip(up, T)])
        on = np.cross(T, up) * sg
        prof = [(-1, 0), (-.42, 1), (0, 1.2), (.42, 1), (1, 0), (.42, -1), (0, -1.2), (-.42, -1)]
        v = np.concatenate([pts + up * (a * wd)[:, None] + on * (b * np.maximum(wd * .13, .0006))[:, None] for a, b in prof])
        f = [(a * n_ + j, a * n_ + j + 1, ((a + 1) % 8) * n_ + j + 1, ((a + 1) % 8) * n_ + j) for a in range(8) for j in range(n_ - 1)]
        if sg < 0:
            f = [x[::-1] for x in f]
        g = Geo(v, f, sharp=25)
        g.p0 = np.stack([np.concatenate([a * wd for a, b in prof]), np.concatenate([wd for _ in prof]), np.tile(np.linspace(0, 1, n_), 8)], 1)
        m.bone(name, P, P + V3(0, 0, .3), 'body')
        m.add(g.use('metal').brush(rib_paint), name)
        h0, hd = P + V3(sg * .10, .06, .03), unit((sg * .78, .60, .26 + .22 * i))
        m.add(lathe([(0, .06), (.06, .055), (.125, .02), (.155, -.025), (.12, -.035), (0, .0)], 20, 2, sharp=60).aim(h0 + hd * .17, -hd).use('metal').brush(lambda t: iron(t, .6, 2.8, BRASS)), name)
        m.add(turned(h0 + hd * .05, h0 + hd * .54, [(0, .040), (.3, .046), (.78, .042), (.84, .074), (1, .02)], 12, 3).brush(lambda t: iron(t, .6, 2.8, '#4a1a2c')), name)
        RIBS[name] = (P, sg, i)

# ---- the empty middle: one cold flame on a thread of light
CO = V3(0, -.26, 1.62)
m.bone('heart', CO + V3(0, .04, .62), CO, 'body')
fl = tube([CO + V3(*p) for p in ((0, 0, -.42), (.03, 0, -.26), (-.02, .0, -.02), (.03, .01, .26), (0, .03, .56))], [0, .150, .190, .100, 0], 18, 6, sharp=180)
fl.paint('#7a18c4').tint('#c860ff', S(fl.v[:, 2], CO[2] - .42, CO[2] - .16) * (1 - S(fl.v[:, 2], CO[2] + .14, CO[2] + .46))).tint('#f2ccff', S(fl.v[:, 2], CO[2] - .26, CO[2] - .10) * (1 - S(fl.v[:, 2], CO[2] - .02, CO[2] + .20)))
m.add(fl.use(VIO), 'heart')
m.add(tube([CO + V3(0, .03, .50), CO + V3(0, .16, .72), pt(.80) + (0, -.05, -.02)], .012, 6, 2).paint(PALE).use(VIO), 'body')

# ---- four legs: a limb of lacquer, and below the knee a broad blade
LEG = {'fL': ((.20, .02), (.72, -.50, 1.08), (.92, -.92)), 'fR': ((-.20, .02), (-.70, -.38, 1.10), (-.98, -.66)), 'hL': ((.20, .30), (.76, .64, 1.02), (1.06, .96)), 'hR': ((-.20, .30), (-.78, .58, 1.04), (-1.04, 1.06))}
HIP, FT = {}, {}
for k, ((hx, hy), K, (fx, fy)) in LEG.items():
    H, K, F = V3(hx, hy, .99), V3(*K), V3(fx, fy, .015)
    HIP[k], FT[k] = H, F
    m.bone('foot' + k, F, F + (0, 0, .2), 'root')
    l1, l2 = np.linalg.norm(K - H), np.linalg.norm(F - K)
    sg = 1 if k[1] == 'L' else -1
    pole = K - (H + F) / 2
    E_ = reach(m, 'leg' + k, 'body', H, 'foot' + k, F, tuple(unit(pole)), l1, l2)
    ball_joint(m, 'body', H, .135, (0, 1, 0), 0, 2)
    bone_(m, f'leg{k}1', H, E_, .108, .080, 1.15, 0, 2, (.12, .105), seg=20)
    ball_joint(m, f'leg{k}2', E_, .126, (0, 1, 0), 0, 2)
    d = unit(F - E_)
    m.add(lathe([(0, -.02), (.08, -.02), (.140, .03), (.150, .07), (.09, .10), (0, .10)], 20, 2, sharp=60).aim(E_ + d * .10, d).use('metal').brush(lambda t: iron(t, 0, 1.6, BRASS)), f'leg{k}2')
    b0 = E_ + d * .16
    Lb = np.linalg.norm(F - b0)
    long_blade(m, f'leg{k}2', [b0, b0 + d * Lb * .4, b0 + d * Lb * .8, F], [.11, .162, .125, 0], V3(sg * .45, -.85, .35) if k[0] == 'f' else V3(sg * .7, .35, .6), 0, 1.8, .13, 5, (.02, .70), 1.9, '#1e2233', .20, (.70, .80), '#a9b2ca')

# ---- the face, empty
HO = V3(.0, -.34, 2.60)
Rn = frame3((.12, -.96, .06), (.48, .02, .88))
NECK = pt(1.)
m.bone('head', NECK, HO, 'body')
m.add(tube([pt(.96), HO + Rn @ V3(0, .10, .02)], [.085, .066], 14, 3).use('metal').brush(lambda t: iron(t, 1, 3)), 'head')
blank_head(m, 'head', Rn, HO, 1.55, [[(.014, .18), (-.012, .11), (.016, .04), (-.010, -.04), (.012, -.11), (.0, -.18)]] * 2 + [[(.016, .04), (.06, .06), (.075, .10)]], 1.6, 3., face='#dccfba')

# ---- its one arm, and the rib it has drawn
S0 = pt(.80) + V3(-.30, .0, .02)
E1 = S0 + V3(-.62, -.04, .14)
W1 = E1 + V3(-.10, -.38, .52)
m.bone('arm1', S0, E1, 'body')
m.bone('arm2', E1, W1, 'arm1')
m.bone('hand', W1, W1 + V3(.3, -.1, .3), 'arm2')
m.add(tube([pt(.80), S0], .085, 14, 1).use('metal').brush(lambda t: iron(t, 1, 3)), 'body')
ball_joint(m, 'arm1', S0, .160, (0, 1, 0), 1, 3)
bone_(m, 'arm1', S0, E1, .110, .080, 1.15, 1, 3.2, (.14, .10), seg=20)
ball_joint(m, 'arm1', E1, .118, (0, 1, 0), 1, 3)
bone_(m, 'arm2', E1, W1, .098, .066, 1.22, 1, 3.4, (.10, .065), seg=20)
ball_joint(m, 'hand', W1, .078, (0, 1, 0), 1, 3.4)
ds = unit((.74, -.26, .62))
G = W1 + V3(.10, -.09, .10)
long_hand(m, 'hand', W1 + V3(.02, -.03, .02), (.55, -.35, .55), (-.55, -.10, .62), 1.65, 11, (30, 60, 60), side=1, lo=1.4, hi=3.4)
P = G + ds * .15
bow = unit(V3(-.4, 0, 1) - ds * (V3(-.4, 0, 1) @ ds))
LS = 1.78
SB = [P + ds * LS * q + bow * .20 * LS * (4 * q * (1 - q) * .55 - q * q * .9) for q in (0, .22, .45, .68, .86, 1)]
long_blade(m, 'hand', SB, np.array([.62, .74, .90, 1., .80, 0]) * .180, V3(-.10, -.80, .55), 1., 4., .11, 6, (.04, .74), 2.3, '#1e2233', .20, (.70, .80), '#a9b2ca')
m.add(lathe([(0, .06), (.06, .055), (.13, .02), (.160, -.025), (.13, -.035), (0, .0)], 24, 3, sharp=60).aim(P - ds * .01, ds).use('metal').brush(lambda t: iron(t, 1., 4., BRASS)), 'hand')
m.add(turned(P - ds * .03, P - ds * .36, [(0, .038), (.2, .044), (.8, .040), (.86, .068), (1, .02)], 14, 3).brush(lambda t: iron(t, 1., 4., '#4a1a2c')), 'hand')

# ---- the stage
sky(m, (0, 0, 4.6))
m.solid('body', 6, (.6, .6, 1.4), (0, .30, 1.7), [], 0, fixed=True)
for n_, (p, sg, i) in RIBS.items():
    m.solid(n_, 1, (.8, 1., .2), p, [], 0, fixed=True)
    m.bodies[n_].up = 'body'
for k, F in FT.items():
    m.solid('foot' + k, 1, (.2, .2, .4), F, [], 0, fixed=True)
m.solid('heart', .2, (.3, .3, .8), CO, [], 0)
m.link('heart', 'body', m.bones['heart'][0], None, 22, 3.)
m.solid('head', .7, (.35, .35, .6), HO, [HO + Rn @ V3(*p) for p in ((0, 0, .30), (0, -.2, 0), (.18, 0, 0), (-.18, 0, 0))], 0)
m.link('head', 'body', NECK, None, 85, 12)
m.solid('arm1', .8, (.25, .25, .6), None, [E1], 0)
m.solid('arm2', .6, (.25, .25, .6), None, [W1], 0)
m.solid('hand', .7, (.3, .3, 1.4), P + ds * .5, [SB[-1], SB[3], P - ds * .35], 0)
m.link('arm1', 'body', S0, None, 150, 34)
m.link('arm2', 'arm1', E1, None, 140, 34)
m.link('hand', 'arm2', W1, None, 110, 34)
strand(m, 'wrist', 'arm2', W1 + V3(-.05, .05, .06), 1.0, (-.05, .12), .012)
strand(m, 'elbow', 'arm1', E1 + V3(0, .02, .11), 1.5, (-.06, .12), .012)
strand(m, 'back', 'body', pt(.72) + V3(.02, .10, .10), 1.55, (.04, .14), .012)
strand(m, 'head', 'head', HO + Rn @ V3(0, .04, .315), 1.05, (.06, .12), .012)
for v_ in m.threads.values():
    v_['L'] += .9
m.drag, m.air = 5., 1.8

m.bone('fx_a', (0, -2.8, 1.2), (0, -2.8, 1.6), 'root')
m.add((violet_arc(.75, 1.10, 15, 165).rot(0, 0, 90) + violet_arc(.75, 1.10, 15, 165).rot(0, 0, -90)).rot(-90, 0, 0).move(0, -2.8, 1.15), 'fx_a')
m.bone('fx_b', (0, -2.8, 1.2), (0, -2.8, 1.6), 'root')
m.add(violet_arc(1.05, 1.48, -20, 160).rot(0, -34, 0).rot(0, 0, 18).move(0, -2.75, 1.05), 'fx_b')
m.bone('fx_ring', (0, -2.8, 0), (0, -2.8, .3), 'root')
m.add(ripple(.85, .17, '#c86aff', .7).move(0, -2.8, 0), 'fx_ring')

m.stance({})
m.hang(120)
L, Z = 120, (0, 0, 0)
def cage(*tabs, ease=0):
    """How far the ribs stand open, in degrees beyond the pose (below 0: closed); one table for all, or one for each pair."""
    out = {}
    for n_, (p, sg, i) in RIBS.items():
        t_ = tabs[min(i, len(tabs) - 1)]
        out[n_] = dict(rot={f: (0, 0, sg * o * (1 + .10 * i)) for f, o in t_.items()})
    return out
def step(**k):
    return {'foot' + n_: dict(loc=t_) for n_, t_ in k.items()}
SHUT = -20
m.act('idle', L, move={'body': dict(loc=jerks({0: Z, 34: (.03, -.02, -.05), 76: (-.03, 0, .03), 106: Z, L: Z}, 6), rot=jerks({0: Z, 34: (2, 0, 4), 76: (-2, 0, -4), 106: Z, L: Z}, 6)),
                       **cage(jerks({0: 0, 24: 9, 58: -9, 64: 6, 96: 0, L: 0}, 5), jerks({0: 0, 27: 10, 61: -9, 67: 6, 99: 0, L: 0}, 5), jerks({0: 0, 30: 11, 64: -9, 70: 6, 102: 0, L: 0}, 5)),
                       **step(fR={0: Z, 70: Z, 74: (.02, -.05, .16), 78: (.03, -.08, 0), 100: (.03, -.08, 0), 104: (.01, -.04, .12), 108: Z, L: Z})},
      aim={'head': jerks({0: Z, 18: (0, -40, 0), 24: (0, -34, 0), 62: (4, 16, 20), 98: Z, L: Z}, 4), 'hand': jerks({0: Z, 48: (0, 14, 0), 88: Z, L: Z}, 5)}, size={'heart': {0: (1, 1, 1), 30: (1.12, 1.08, 1.12), 60: (.92, .96, .92), 90: (1.1, 1.06, 1.1), L: (1, 1, 1)}}, loop=True)
FW = (0, -1.15, 0)
m.act('attack', 82, move={'body': dict(loc={0: Z, 12: (0, .36, .16), 17: (0, .38, .18), 25: (0, -1.40, .02), 30: (0, -1.42, .0), 40: (0, -1.28, .10), 47: (0, -1.34, .0), 58: (0, -.7, .08), 70: Z}, rot={0: Z, 12: (-20, 0, 0), 17: (-22, 0, 0), 25: (16, 0, 0), 31: (12, 0, 0), 38: (-6, 0, -14), 46: (8, 0, 20), 60: Z}),
                          **cage({0: 0, 12: 52, 21: 58, 26: SHUT, 29: SHUT + 7, 32: SHUT, 40: SHUT, 52: 10, 62: 0}),
                          **step(fL={0: Z, 15: Z, 20: (.10, -.65, .60), 26: FW, 52: FW, 58: (0, -.55, .22), 64: Z}, fR={0: Z, 16: Z, 21: (-.10, -.65, .60), 27: FW, 55: FW, 61: (0, -.55, .22), 67: Z},
                                 hL={0: Z, 21: Z, 27: (0, -.5, .24), 32: (0, -.95, 0), 50: (0, -.95, 0), 56: (0, -.45, .2), 62: Z}, hR={0: Z, 23: Z, 29: (0, -.5, .24), 34: (0, -.95, 0), 53: (0, -.95, 0), 59: (0, -.45, .2), 65: Z})},
      aim={'arm1': {0: Z, 12: (-18, 0, -16), 30: (-24, 0, -20), 37: (-30, 0, -34), 45: (40, 0, 46), 54: (34, 0, 44), 70: Z}, 'arm2': {0: Z, 30: (-10, 0, 0), 37: (-30, 0, 0), 45: (20, 0, 0), 68: Z}, 'hand': {0: Z, 36: (-16, 0, 0), 45: (34, 0, 20), 68: Z}, 'head': {0: Z, 14: (-14, 30, 0), 22: (-14, 30, 0), 27: (18, 0, 0), 60: Z}},
      size={'heart': {0: (1, 1, 1), 14: (1.35, 1.2, 1.35), 24: (1.45, 1.25, 1.45), 28: (.8, .9, .8), 60: (1, 1, 1)}}, carry=('body', {0: .7}), fx=[dict(bone='fx_a', start=20, peak=26, hold=28, end=36), dict(bone='fx_b', start=38, peak=45, hold=47, end=56), dict(bone='fx_ring', start=26, peak=33, hold=34, end=45)], hit=26)
m.act('defend', 70, move={'body': dict(loc={0: Z, 12: (0, .12, -.26), 46: (0, .12, -.26), 60: Z}, rot={0: Z, 12: (8, 0, 0), 46: (8, 0, 0), 60: Z}), **cage({0: 0, 6: 12, 13: SHUT - 4, 16: SHUT, 19: SHUT - 4, 46: SHUT - 4, 56: 6, 62: 0})},
      aim={'arm1': {0: Z, 13: (20, 0, 58), 46: (20, 0, 58), 60: Z}, 'arm2': {0: Z, 13: (10, 0, 20), 46: (10, 0, 20), 60: Z}, 'hand': {0: Z, 13: (10, 30, 0), 46: (10, 30, 0), 60: Z}, 'head': {0: Z, 13: (24, 0, 0), 46: (24, 0, 0), 60: Z}}, size={'heart': {0: (1, 1, 1), 14: (.72, .85, .72), 46: (.72, .85, .72), 60: (1, 1, 1)}}, guard=(14, 46))
UP = lambda x, y, z=2.1: (x, y, z)
m.act('summon', 88, move={'body': dict(loc={0: (0, 0, 2.5), 16: (0, 0, -.34), 21: (0, 0, -.26), 25: (0, 0, -.32), 38: (0, 0, -.32), 48: (0, 0, .08), 56: Z}, rot={0: (14, 0, 50), 16: (14, 0, 0), 38: (14, 0, 0), 48: (-8, 0, 0), 58: Z}),
                          **cage(*({0: SHUT, 40 + 5 * i: SHUT, 46 + 5 * i: 26, 54 + 5 * i: 0} for i in range(3))),
                          **step(fL={0: UP(-.45, .35), 14: Z}, fR={0: UP(.45, .25), 14: Z}, hL={0: UP(-.5, -.45), 15: Z}, hR={0: UP(.5, -.5), 15: Z})},
      aim={'head': jerks({0: (30, 0, 0), 62: (0, 40, 0), 72: Z}, 4), 'arm1': {0: (30, 0, 40), 44: (30, 0, 40), 60: (-18, 0, -10), 70: Z}, 'arm2': {0: (50, 0, 0), 44: (50, 0, 0), 60: (-10, 0, 0), 70: Z}}, size={'heart': {0: (.05, .05, .05), 38: (.05, .05, .05), 50: (1.35, 1.2, 1.35), 62: (1, 1, 1)}}, limp=24)
m.act('hit', 42, move={'body': dict(loc={0: Z, 5: (0, .28, -.02), 15: (0, .12, -.10), 30: Z}, rot={0: Z, 5: (-16, 0, 8), 15: (6, 0, 0), 30: Z}), **cage({0: 0, 5: 30, 13: -12, 22: 8, 32: 0})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 1}}, size={'heart': {0: (1, 1, 1), 5: (.5, .7, .5), 26: (1, 1, 1)}})
m.act('defeat', 92, move={'body': dict(loc={0: Z, 10: (0, 0, .06), 24: (0, 0, .0), 38: (0, 0, -.70), 42: (0, 0, -.66), 46: (0, 0, -.70)}, rot={0: Z, 10: (0, 4, 0), 24: (-4, -4, 0), 38: (12, 6, 0), 46: (10, 5, 0)}), **cage({0: 0, 26: 0, 40: 40, 46: 34, 60: 40}),
                          **step(fL={0: Z, 26: Z, 38: (.42, -.30, 0)}, fR={0: Z, 26: Z, 38: (-.40, -.25, 0)}, hL={0: Z, 26: Z, 38: (.36, .30, 0)}, hR={0: Z, 26: Z, 38: (-.36, .28, 0)})},
      cut={'wrist': 8, 'elbow': 12, 'back': 18, 'head': 24}, grip={'*': {0: 1, 8: 1, 22: .04}, 'heart': {0: 1}}, size={'heart': {0: (1, 1, 1), 26: (1, 1, 1), 44: (.7, .8, .7), 78: (.02, .02, .02)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=6, yaw=20, pitch=2, zoom=.93, fov=36), soft=0)
