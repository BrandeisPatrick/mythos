"""Never Alone: over an open landing cradle the next capsule already hangs on its braking fire. When it is needed it drops through, and another one comes down.
  /opt/blender-venv/bin/python blender/props/relic_trooper.py && node tools/props.mjs relic_trooper"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from decks.trooper_machines import *
from human import spline as _sp

m = Machine('relic_trooper', 'Never Alone', '', tall=1.2); m.budget = 6000
UP3 = lambda z: A(0, 0, z)
m.bone('cradle', UP3(0), UP3(.2), 'root'); m.bone('pod', UP3(.46), UP3(.8), 'root'); m.bone('fire', UP3(.52), UP3(.30), 'pod')
AZ = (60, 180, 300)

# ---- the cradle: a dark steel ring with a hatch of light, three claws that stand open
ringp = [(.40, .0), (.62, .0), (.66, .05), (.60, .15), (.52, .19), (.43, .17), (.39, .10)]


def rp(t):
    a, r = np.arctan2(t.wx, -t.wy), np.hypot(t.wx, t.wy); metal(t, (GRN_D, GRN, GRN_L), 0.); up = t.soft(t.n[:, 2] - .25)
    k = t.band(r, .555, .085) * up; s = t.stripes(a, pi / 9, .5); t.paint('#e0a020', k); t.paint('#15181a', k * s); t.paint(GUN_L, t.band(r, .465, .05) * up); t.paint('#15181a', t.soft(.415 - r))


m.add(hoop(ringp, 36, 32).use('stone').brush(rp), 'cradle')
m.add(lathe([(1e-4, .03), (.20, .03), (.42, .05)], 28, 1, 60).use('glow:' + AMB), 'cradle').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(0, '#ffd27a'), (.2, '#f08a14'), (.40, '#5a2408')])))
W = cv({0: .13, .3: .15, .7: .10, 1: .012}); RR = cv({0: .56, .3: .74, .65: .80, 1: .66}); ZZ = cv({0: .06, .3: .22, .65: .50, 1: .78}); vs = np.linspace(0, 1, 30); ws = np.array([W(q) for q in vs])


def cp(t):
    v, F = t.z, t.y > 0; e = np.interp(v, vs, ws) - np.abs(t.x); metal(t, (GRN_D, GRN, GRN_L), 0.); t.paint(IVO, t.band(v, .50, .30) * F); t.paint('#e0a020', t.band(v, .71, .05)); t.paint('#c3cccc', t.soft((v - .86) * .5)); t.paint(GUN, 1. * ~F * (v < .84)); t.paint('#ffb43a', ~F * t.band(t.x, 0, .045) * (v < .84) * (v > .15)); cut(t, t.band(v, .34, .02) * F + t.band(v, .66, .02) * F, .004)


for i, a in enumerate(AZ):
    c, s_ = cos(math.radians(a)), sin(math.radians(a)); h = A(.56 * s_, -.56 * c, .08); m.bone(f'claw{i}', h, h + UP3(.2), 'cradle')
    g = sheet(lambda u, v: (W(v) * u, -RR(v) + .02 * u * u, ZZ(v)), 5, 12, lambda u, v: .03 + .05 * (1 - u * u) * (1 - .6 * v), 1, 1); g.p0[:, 0] *= np.interp(g.p0[:, 2], vs, ws)
    m.add(turned(g.rot(z=a)).use('stone').brush(cp), f'claw{i}')

# ---- the capsule: heat shield below, ivory belt, four short fins at its shoulder
P0 = .46; pod = [(1e-4, P0), (.20, P0 + .015), (.32, P0 + .07), (.345, P0 + .13), (.33, P0 + .17), (.30, P0 + .30), (.245, P0 + .45), (.17, P0 + .58), (.115, P0 + .66), (.075, P0 + .72), (.03, P0 + .775), (1e-4, P0 + .79)]


def pp(t):
    z, a = t.wz - P0, np.arctan2(t.wx, -t.wy); metal(t, (GRN_D, GRN, GRN_L), 0.); t.paint(t.ramp(z, [(0, '#3a1c0c'), (.07, '#2a2320'), (.14, '#1c1c1e')]), t.soft(.145 - z)); t.paint(IVORY(t), t.band(z, .335, .19)); t.paint('#e0a020', t.band(z, .175, .030)); t.paint(GUN, t.soft(z - .655)); t.paint(GUN_L, t.soft(z - .75))
    for k in (.24, .43): cut(t, t.band(z, k, .012), .004)
    cut(t, t.stripes(a, pi / 2, .03) * t.band(z, .335, .19), .004)
    v = t.stripes(a + pi / 24, pi / 12, .45) * t.band(z, .335, .10); t.paint(GRN_D, v).raise_(-.006, v)


m.add(lathe(pod, 28, 1, 40).use('stone').brush(pp), 'pod')
for i in range(4):
    a = 90 * i; g = panel([(-.050, .0), (-.060, .05), (-.030, .30), (.030, .30), (.060, .05), (.050, .0)], .030, .008, .2); g.p0 = g.v.copy()
    g = g.rot(x=24).move(0, -.225, P0 + .46).rot(z=a); m.add(g.use('stone').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), 0.), t.paint(IVO, t.soft(t.z - .20)))), 'pod')

# ---- the fire it stands on: the only light
fl = lathe([(1e-4, .10), (.05, .15), (.13, .28), (.19, .40), (.20, .46), (.14, .50), (1e-4, .50)], 20, 2, 180)
m.add(fl.use('glow:' + AMB), 'fire').brush(lambda t: t.paint(t.ramp(t.wz, [(.12, '#f07a10'), (.28, '#ffae38'), (.44, '#fff0c0')])))


# ---------------------------------------------------------------- moves
def sc(K, b, tr):
    for f, v in tr.items(): K.setdefault(f, {}).setdefault(b, {})['scale'] = v
def claws(tr):
    C = cv(tr); from mathutils import Quaternion, Vector
    return lambda a, f: [a._set(f'claw{i}', Quaternion(Vector((cos(math.radians(q)), sin(math.radians(q)), 0)), math.radians(C(f)))) for i, q in enumerate(AZ)]


Z = 1e-3
K = {}; T(K, 'cradle', {0: (0, 0, -90, 0, 0, -.35), 7: (0, 0, 0), 18: (0, 0, 0)}); T(K, 'pod', {0: (0, 0, -60, 0, 0, 2.4), 5: (0, 0, -50, 0, 0, 2.1), 13: (0, 0, 0, 0, 0, -.12), 18: (0, 0, 0)}); sc(K, 'cradle', {0: .3, 7: 1., 18: 1.}); sc(K, 'pod', {0: Z, 4: Z, 7: 1., 18: 1.}); sc(K, 'fire', {0: 1.1, 13: 1.4, 18: 1.})
m.move('rise', 18, K, live=claws({0: -58, 5: -58, 12: 12, 18: 0}), step=1)
K = {}; T(K, 'pod', {0: (0, 0, 0), 30: (0, 0, 22.5, 0, 0, .05), 60: (0, 0, 45), 90: (0, 0, 67.5, 0, 0, -.03), 120: (0, 0, 90)}); sc(K, 'fire', {0: 1., 30: (1.06, 1.14, 1.06), 60: 1., 90: (.95, .90, .95), 120: 1.})
m.move('idle', 120, K, live=claws({0: 0, 60: 3, 120: 0}), step=5)
K = {}; T(K, 'pod', {0: (0, 0, 0), 3: (0, 0, 0, 0, 0, .14), 8: (0, 0, 20, 0, 0, -1.45), 9: (0, 0, 20, 0, 0, -1.45), 10: (0, 0, -60, 0, 0, 2.2), 12: (0, 0, -50, 0, 0, 1.9), 19: (0, 0, -6, 0, 0, -.08), 24: (0, 0, 0)}); sc(K, 'pod', {0: 1., 8: 1., 9: Z, 11: Z, 13: 1., 24: 1.}); sc(K, 'fire', {0: 1., 3: 1.35, 8: 1.3, 14: 1.2, 19: 1.4, 24: 1.})
m.move('work', 24, K, live=claws({0: 0, 5: 16, 9: -16, 14: 14, 20: 3, 24: 0}), step=1)
if __name__ == '__main__':
    m.finish(out=os.path.join(HERE, '../../build/props'), texture=1024, card=None, ao_tint='#23242a', ao=.45, relief=.35)
