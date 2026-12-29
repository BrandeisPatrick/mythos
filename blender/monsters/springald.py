"""Springald, the Lid Never Holds - Puppet deck. A black box with a crank; out of it rises a spine of springs that is much too long, a hood with nothing in it, and one arm: a scythe."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('springald', 'Springald, the Lid Never Holds', deck='Puppet', attribute='WIND', type='Machine', level=4, atk=1700, defense=1400, range='melee', reach=3.3, accent='#c86aff',
           lore='Somebody still turns the crank. The box plays nothing, the lid lifts by itself, and what stands up in it has forgotten to bring a face.')
LO, HI = 0, 2.6
B, BH = .36, .56
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('box', (0, 0, .02), (0, 0, BH), 'root')
m.bone('lid', (0, B, BH), (0, B, BH + .3), 'box')
m.bone('crank', (-B - .05, .02, .30), (-B - .2, .02, .30), 'box')
Rt = turn3(34, 14, 10)                                    # it hangs over the edge, shoulders askew
T0 = V3(.06, -.40, 1.92)
at = lambda x, y, z: T0 + Rt @ V3(x, y, z)
NECK = at(0, -.02, .30)
Rn = frame3((.36, -.93, .02), (.60, .22, .77))           # the hood is tilted much too far
SH, EL, WR = at(-.30, 0, .20), at(-.30, 0, .20) + V3(-.52, .22, .34), at(-.30, 0, .20) + V3(-.66, -.42, .10)
m.bone('torso', T0, at(0, 0, .30), 'root')
m.bone('head', NECK, NECK + Rn @ V3(0, 0, .3), 'torso')
m.bone('arm1', SH, EL, 'torso')
m.bone('arm2', EL, WR, 'arm1')
NS = 12
A0, UA, UE = V3(0, .02, .14), V3(0, .35, 1.), Rt @ V3(0, 0, 1)
E0 = at(0, 0, -.06)
def bow(A, E, ua, ue, n, loose=1.):
    L = np.linalg.norm(E - A)
    P = []
    for k in range(n + 1):
        s_ = k / n
        p = A * (2 * s_ ** 3 - 3 * s_ ** 2 + 1) + ua * (L * 1.25 * (s_ ** 3 - 2 * s_ ** 2 + s_)) + E * (3 * s_ ** 2 - 2 * s_ ** 3) + ue * (L * 1.0 * (s_ ** 3 - s_ ** 2))
        w = loose * math.sin(math.pi * s_) ** 1.1
        P.append(p + V3(.13 * math.sin(2 * math.pi * s_) * w, .10 * w, 0))
    return np.array(P)
P0 = bow(A0, E0, unit(UA), UE, NS)
for i in range(NS):
    m.bone(f'spring{i}', P0[i], P0[i + 1], 'root')

# ---- the box: black lacquer in an iron frame, a keyhole of light, a crank
def side(t):
    x, y, z = t.wx, t.wy, t.wz
    n = np.abs(t.n)
    u = np.where(n[:, 0] > n[:, 1], y, x)
    t.paint(LACQ).paint(SHEEN, S((u + z * .55) % .92, .10, .22) * (1 - S((u + z * .55) % .92, .22, .30)) * .35)
    fr = np.maximum(np.abs(u) / B, np.abs(z - BH / 2) / (BH / 2))
    p = t.soft((.80 - fr) * B) - t.soft((.77 - fr) * B)
    t.paint(BRASS, p * .9)
    e = t.soft((fr - .865) * B)
    t.paint(GUN, e).light(.30, e * S(z, .3, .6), STEEL).raise_(.010, e)
    t.shade(.9, t.soft(.006 - np.abs(fr - .865) * B), VOID)
    for a in (-.92, 0, .92):
        for b in (-.92, 0, .92):
            if abs(a) + abs(b) > .9:
                d = np.hypot(u - a * B, z - BH / 2 - b * BH / 2)
                t.paint(STEEL, t.soft(.017 - d)).raise_(.008, t.soft(.017 - d))
    fr_ = S(-t.n[:, 1], .5, .8)
    k = np.maximum(t.soft(.036 - np.hypot(x, z - .31)), t.soft(np.minimum(.018 + (.31 - z) * .12 - np.abs(x), .085 - np.abs(z - .235))))
    kr = np.maximum(t.soft(.058 - np.hypot(x, z - .31)), t.soft(np.minimum(.040 + (.31 - z) * .12 - np.abs(x), .105 - np.abs(z - .235))))
    t.paint(BRASS, kr * fr_).raise_(.006, kr * fr_).paint('#8a22d0', k * fr_)
    top = S(t.n[:, 2], .6, .8)
    t.paint(VOID, top * t.soft(B * .84 - np.maximum(np.abs(x), np.abs(y))))
    dusk(t, -.1, 1.1, .7)
m.add(block((2 * B, 2 * B, BH - .05), 1, .022, 3).move(0, 0, BH / 2 + .02).use('bone').brush(side), 'box')
kh = extrude([(-.026, .0), (.026, .0), (.013, .085), (.026, .115), (.0, .145), (-.026, .115), (-.013, .085)], .006, 0, res=2).move(0, -B - .004, .165)
m.add(kh.paint('#e08cff').use(VIO), 'box')
for sx in (1, -1):
    for sy in (1, -1):
        c_ = V3(sx * (B - .02), sy * (B - .02), 0)
        o_ = V3(sx, sy, 0) / math.sqrt(2)
        m.add(tube([c_ + V3(0, 0, .13), c_ + o_ * .07 + V3(0, 0, .07), c_ + o_ * .12 + V3(0, 0, .008)], [.050, .040, 0], 10, 4, sharp=180).use('metal').brush(lambda t: iron(t, -.2, 1)), 'box')
def lidp(t):
    r = np.maximum(np.abs(t.x), np.abs(t.y)) / B
    t.paint(LACQ).paint(SHEEN, S((t.x + t.y * .6 + 1) % .8, .1, .2) * (1 - S((t.x + t.y * .6 + 1) % .8, .2, .28)) * .35)
    t.paint(BRASS, t.soft(.007 - np.abs(r - .76) * B))
    e = t.soft((r - .865) * B)
    t.paint(GUN, e).light(.35, e * .6, STEEL).raise_(.010, e).shade(.9, t.soft(.006 - np.abs(r - .865) * B), VOID)
    crack(t, [(.30, .30), (.16, .13), (.20, .02), (.04, -.09), (.07, -.20)], .005, 'top')
    crack(t, [(.16, .13), (.02, .16), (-.06, .10)], .004, 'top')
LG = block((2 * B + .02, 2 * B + .02, .05), 1, .018, 3).use('bone')
LG.p0 = LG.v.copy()
m.add(LG.move(0, 0, BH + .025).brush(lidp), 'lid')
# the crank
Cc = V3(-B - .05, .02, .30)
m.add(lathe([(0, 0), (.085, 0), (.085, .03), (.05, .045), (.05, .06), (0, .06)], 24, 1).aim(Cc + V3(.055, 0, 0), (-1, 0, 0)).use('metal').brush(lambda t: iron(t, -.5, 1)), 'box')
cr = fuse([tube([Cc + V3(.02, 0, 0), Cc + V3(-.10, 0, 0)], .026, 12, 3), tube([Cc + V3(-.09, 0, 0), Cc + V3(-.10, .0, .13), Cc + V3(-.09, 0, .25)], [.034, .025, .030], 12, 4), tube([Cc + V3(-.06, 0, .25), Cc + V3(-.25, 0, .25)], .017, 10, 3)], .014, 2, 1400).use('metal')
m.add(cr.brush(lambda t: iron(t, -.5, 1.2, BRASS)), 'crank')
m.add(turned(Cc + V3(-.11, 0, .25), Cc + V3(-.27, 0, .25), [(0, .02), (.1, .036), (.5, .042), (.9, .034), (1, .012)], 14, 3).brush(lambda t: dusk(t.paint('#2a0d1a').light(.3, S(t.n[:, 2], .4, 1), '#a05070'), -.5, 1)), 'crank')

# ---- the spine: one long spring, vertebrae of iron on it, a line of light in the middle
def skinline(z, L):
    q = np.clip(z / L * NS - .5, 0, NS - 1 - 1e-6)
    i0, f = q.astype(int), q - q.astype(int)
    W = np.zeros((NS, len(z)))
    W[i0, np.arange(len(z))] = 1 - f
    W[np.minimum(i0 + 1, NS - 1), np.arange(len(z))] += f
    return W
SPB = [f'spring{i}' for i in range(NS)]
line = spline(P0, 12)
ll = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
Lq = ll[-1]
turns, NP = 22, 22 * 13
pts, side_ = [], V3(1, 0, 0)
sq = np.linspace(0, Lq, NP)
for i, q in enumerate(sq):
    p = np.array([np.interp(q, ll, line[:, j]) for j in range(3)])
    d = unit(np.array([np.interp(min(q + .02, Lq), ll, line[:, j]) for j in range(3)]) - np.array([np.interp(max(q - .02, 0), ll, line[:, j]) for j in range(3)]))
    side_ = unit(side_ - d * (side_ @ d))
    v_ = np.cross(d, side_)
    r = .135 - .050 * (i / NP)
    a = i / 13 * 2 * math.pi
    pts.append(p + (side_ * math.cos(a) + v_ * math.sin(a)) * r)
co = tube(pts, .0185, 8, 1, sharp=180).use('metal')
wl = np.interp(co.p0[:, 2], np.linspace(0, co.p0[:, 2].max(), NP), sq)
m.own(co.brush(lambda t: dusk(t.paint('#6a7080').light(.45, S(t.n[:, 2], .2, .9), '#dfe4f0').shade(.6, S(-t.n[:, 2], .1, .9), '#0a0612'), 0, 2.2, .75)), SPB, skinline(wl, Lq))
g = tube(P0, [.020] * NS + [.014], 8, 4, sharp=180).paint('#a83cf0').use(VIO)
m.own(g, SPB, skinline(g.p0[:, 2], Lq))
for i in range(1, NS, 2):                                 # vertebrae: iron rings with one thorn each behind
    d = unit(P0[min(i + 1, NS)] - P0[i - 1])
    out = unit(V3(0, 1, .35) - d * (V3(0, 1, .35) @ d))
    r = .155 - .055 * i / NS
    m.add(ring(r, .028, 24, 8).aim(P0[i], d, -out).use('metal').brush(lambda t: iron(t, 0, 2.2)), f'spring{i}')
    m.add(tube([P0[i] + out * r * .8, P0[i] + out * (r + .10) + d * .03, P0[i] + out * (r + .19) - d * .06], [.040, .028, 0], 9, 4, sharp=180).use('metal').brush(lambda t: iron(t, 0, 2.2)), f'spring{i}')
def follow(Wd):
    A, E = np.array(spot(Wd, 'box', A0)), np.array(spot(Wd, 'torso', E0))
    ua, ue = np.array(Wd['box'][0] @ Vector(unit(UA))), np.array(Wd['torso'][0] @ Vector(Rt.T @ UE * 0 + UE))
    P = bow(A, E, ua, ue, NS, float(np.clip(2. - np.linalg.norm(E - A) / np.linalg.norm(E0 - A0), 0, 1.4)))
    out = {}
    for k in range(NS):
        d0, d = Vector(P0[k + 1] - P0[k]), Vector(P[k + 1] - P[k])
        out[f'spring{k}'] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(P[k] - P0[k]), scale=(1, max(d.length / d0.length, .02), 1))
    return out
m.hooks.append(follow)

# ---- the yoke of the shoulders and what is left of a breast: three iron ribs
yk = fuse([tube([at(.27, .02, .17), at(.12, .03, .24), at(-.10, .03, .24), at(-.30, .0, .20)], [.030, .050, .055, .060], 16, 5), tube([at(0, .02, -.08), at(0, .03, .10), at(0, .0, .32)], [.050, .046, .036], 14, 4)], .018, 4, 2200).use('metal')
m.add(yk.brush(lambda t: iron(t, .5, 2.2)), 'torso')
for i, z in enumerate((.10, .01, -.08)):
    w = .185 - .035 * i
    m.add(tube([at(sg * x, y, z + dz) for sg, x, y, dz in ((1, .02, .05, .02), (1, w * .8, .02, .0), (1, w, -.10, -.045), (1, w * .55, -.185, -.075), (1, .045, -.20, -.07))], [.022, .022, .020, .016, .004], 9, 5, sharp=180).use('metal').brush(lambda t: iron(t, .5, 2.2)), 'torso')
    m.add(tube([at(-x, y, z + dz) for x, y, dz in ((.02, .05, .02), (w * .8, .02, .0), (w, -.10, -.045), (w * .55, -.185, -.075), (.045, -.20, -.07))], [.022, .022, .020, .016, .004], 9, 5, sharp=180).use('metal').brush(lambda t: iron(t, .5, 2.2)), 'torso')

# ---- the hood, and the rags that hang from it
hood(m, 'head', Rn, NECK, 1.18, .30, .36, .8, 2.3, 5, (.0, .14))
bk, sd = unit(Rt @ V3(0, 1, 0) * (1, 1, .4)), Rt @ V3(1, 0, 0)
CT = at(0, .10, .22)
wy = spline([CT, CT + bk * .16 + V3(0, 0, -.12), CT + bk * .26 + V3(0, 0, -.42), CT + bk * .32 + V3(0, 0, -.72)], 6)
pt = lambda q: np.array([np.interp(q * (len(wy) - 1), range(len(wy)), wy[:, j]) for j in range(3)])
m.bone('rag1', pt(0), pt(.45), 'torso')
m.bone('rag2', pt(.45), pt(1), 'rag1')
rs = np.random.RandomState(3)
tr = np.interp(np.linspace(-1, 1, 29), np.linspace(-1, 1, 12), [.55, .95, .62, 1.0, .5, .88, .66, 1.0, .58, .9, .5, .8])
cols = [[pt(v * tr[i]) + sd * a * np.interp(v * tr[i], [0, .2, 1], [.27, .33, .42]) - bk * .15 * abs(a) ** 2.2 + bk * .03 * math.cos(a * 14) * v for v in np.linspace(0, 1, 9)] for i, a in enumerate(np.linspace(-1, 1, 29))]
def rag(t):
    fd = .5 + .5 * np.cos(t.x * 14)
    t.paint(CLOTH).paint(BLOOD, S(fd, .5, 1) * .75).shade(.5, (1 - fd) ** 1.5, VOID)
    t.shade(.5, S(t.y, .5, 1), VOID)
    dusk(t, .3, 2., .8, .3)
torn(m, cols, ['torso', 'rag1', 'rag2'], lambda u, v, p: np.stack([1 - S(v, .04, .2), S(v, .04, .2) - S(v, .38, .6), S(v, .38, .6)]), rag)

# ---- the one arm: too long, two great balls, and at its end the scythe
ball_joint(m, 'arm1', SH, .092, (0, 1, 0), .3, 2.2)
bone_(m, 'arm1', SH, EL, .066, .046, 1.15, .3, 2.2, (.085, .070))
ball_joint(m, 'arm1', EL, .078, (0, 1, .2), .3, 2.2)
bone_(m, 'arm2', EL, WR, .056, .046, 1.2, .3, 2.2, (.070, .02))
d = unit(WR - EL)
dn = unit(V3(0, 0, -1) - d * (-d[2]))
sidev = np.cross(d, dn)
m.add(lathe([(0, -.06), (.060, -.06), (.075, -.02), (.075, .05), (.050, .09), (0, .09)], 20, 2, sharp=50).aim(WR, d).use('metal').brush(lambda t: iron(t, .3, 2.2)), 'arm2')
bp = [WR - d * .20 + dn * .0, WR + d * .02 - dn * .02, WR + d * .34 - dn * .02, WR + d * .66 + dn * .14, WR + d * .86 + dn * .46, WR + d * .88 + dn * .86]
bw = [.0, .060, .105, .105, .080, 0]
bl = tube(bp, np.stack([np.array(bw), np.maximum(np.array(bw) * .13, .0005)], 1), section=[(1, 0), (.42, 1), (0, 1.15), (-.42, 1), (-1, 0), (-.42, -1), (0, -1.15), (.42, -1)], res=7, sharp=25, cap='flat', up=sidev).use('metal')
WB = float(max(bw))
def scythe(t):
    q = t.z / float(t.z.max())
    w = np.interp(q, np.linspace(0, 1, 6), bw) + 1e-4
    e = np.abs(t.x) / w
    t.paint('#4a5060').light(.30, S(t.y, 0, .012), STEEL).shade(.5, S(e, .1, .5) * (1 - S(e, .5, .62)), '#0a0612')
    t.paint('#dfe6f4', S(e, .70, .82))
    l = t.soft(.0065 - np.abs(t.x)) * S(q, .16, .22) * (1 - S(q, .70, .8))
    t.paint('#4a1070', t.soft(.016 - np.abs(t.x)) * S(q, .16, .22) * (1 - S(q, .70, .8)) * .8).paint('#e79cff', l)
    dusk(t, .2, 2.2, .8, .2)
m.add(bl.brush(scythe), 'arm2')
# on the other side there is nothing but the ball of the joint and the ends of two strings
ball_joint(m, 'torso', at(.29, .01, .17), .080, (0, 1, 0), .3, 2.2)

# ---- the stage
sky(m, (0, 0, 3.4))
m.solid('box', 6, (.7, .7, .6), (0, 0, BH / 2), [], 0, fixed=True)
m.solid('torso', 1.6, (.5, .3, .4), at(0, 0, .12), [at(.3, 0, .2), at(-.3, 0, .2), at(0, -.2, 0), at(0, .15, .1)], 0)
m.solid('head', .7, (.35, .35, .5), NECK + Rn @ V3(0, 0, .2), [NECK + Rn @ V3(*p) for p in ((.18, 0, .15), (-.18, 0, .15), (0, -.2, .15), (0, .1, .5))], 0)
m.solid('arm1', .5, (.2, .2, .6), None, [EL], 0)
m.solid('arm2', 1.0, (.5, .5, .9), WR + d * .15, [bp[-1], bp[-2], bp[3]], 0)
m.link('torso', 'box', T0, None, 175, 9., soft=1 / 1100.)
m.loose.add('torso')
m.link('head', 'torso', NECK, None, 80, 8.)
m.link('arm1', 'torso', SH, None, 140, 16)
m.link('arm2', 'arm1', EL, None, 130, 16)
m.solid('rag1', .10, (.5, .05, .4), None, [m.bones['rag1'][1]], 0)
m.solid('rag2', .10, (.5, .05, .4), None, [m.bones['rag2'][1]], 0)
m.link('rag1', 'torso', pt(0), None, 60, 1.2)
m.link('rag2', 'rag1', pt(.45), None, 60, .8)
strand(m, 'hood', 'head', NECK + Rn @ V3(0, .14, .435) * 1.18, 1.25, (-.1, .25))
strand(m, 'elbow', 'arm1', EL + V3(0, 0, .075), 1.35, (.05, .1))
strand(m, 'blade', 'arm2', WR + V3(0, 0, .07), 1.75, (.15, .15))
strand(m, 'back', 'torso', at(.1, .05, .26), 1.5, (.1, .2))
for v in m.threads.values():
    v['L'] += .5
cut_light(m, 'ca', 'torso', at(.33, -.02, .14), (.9, -.2, .1), .80, (.6, 1.2, 0))
cut_light(m, 'cb', 'torso', at(.31, .04, .13), (.6, .5, .0), .55, (.6, 1.2, 0))
m.drag, m.air = 5., 1.8

m.bone('fx_arc', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add(violet_arc(.95, 1.42, -20, 170).rot(0, -24, 0).rot(0, 0, 30).move(0, -2.75, .95), 'fx_arc')
m.add(ripple(.75, .15, '#c86aff', .7).move(0, -2.9, 0), 'fx_ring')
dark_drapes(m, 1.9, 1.95, -1.15, .04)

m.stance({})
OPEN = 126
def extra(lid, turn=0., L=96):
    k = track(lid, 1, OPEN)
    return lambda f: {'lid': dict(rot=(-k(f), 0, 0)), 'crank': dict(rot=(turn * 360 * f / L if turn else 0, 0, 0))}
def tick(f, L=96, n=8):
    """The crank goes on by clicks, one turn a round."""
    q = f / L * n
    return 360 * (math.floor(q) + float(S(q % 1, .72, 1.))) / n
m.hang(160)
def idle_(f):
    q = tick(f) % 360
    return {'lid': dict(rot=(-OPEN, 0, 0)), 'crank': dict(rot=(q if q <= 180 else q - 360, 0, 0))}
m.act('idle', 96, shift={'torso': jerks({0: (0, 0, 0), 26: (.03, 0, .05), 60: (-.03, -.03, -.03), 82: (0, 0, 0), 96: (0, 0, 0)})},
      aim={'head': jerks({0: (0, 0, 0), 28: (0, 26, 0), 34: (0, 22, 4), 62: (4, -34, 0), 84: (0, 0, 0), 96: (0, 0, 0)}, 3), 'arm2': jerks({0: (0, 0, 0), 44: (-12, 0, 6), 78: (0, 0, 0), 96: (0, 0, 0)}, 3)}, bones=idle_, loop=True)
m.act('attack', 70, move={'box': dict(rot={0: (0, 0, 0), 12: (-6, 0, 0), 20: (10, 0, 0), 30: (9, 0, 0), 42: (-5, 0, 0), 52: (0, 0, 0)}, loc={0: (0, 0, 0), 20: (0, -.03, .02), 30: (0, -.05, .03), 42: (0, 0, .02), 52: (0, 0, 0)})},
      shift={'torso': {0: (0, 0, 0), 9: (0, .55, -.10), 17: (0, .58, -.10), 25: (.1, -1.45, -.35), 31: (.1, -1.55, -.45), 40: (0, -.7, .10), 52: (0, 0, 0)}},
      aim={'torso': {0: (0, 0, 0), 10: (-34, 0, -24), 17: (-36, 0, -26), 25: (16, 0, 34), 32: (18, 0, 40), 50: (0, 0, 0)}, 'head': {0: (0, 0, 0), 10: (0, 40, 0), 17: (0, 40, 0), 25: (-14, -10, -20), 34: (-14, -14, -20), 50: (0, 0, 0)},
           'arm1': {0: (0, 0, 0), 10: (-30, 30, -30), 17: (-34, 34, -34), 25: (24, -10, 56), 33: (30, -14, 66), 52: (0, 0, 0)}, 'arm2': {0: (0, 0, 0), 10: (-40, 0, -20), 17: (-44, 0, -20), 25: (10, 0, 30), 33: (14, 0, 34), 52: (0, 0, 0)}},
      bones=extra({0: OPEN, 12: 134, 26: 104, 44: 130, 56: OPEN}, 3, 70), fx=[dict(bone='fx_arc', start=19, peak=25, hold=28, end=38), dict(bone='fx_ring', start=25, peak=32, hold=33, end=44)], hit=25)
m.act('defend', 66, shift={'torso': {0: (0, 0, 0), 9: (0, .30, -.62), 44: (0, .30, -.62), 56: (0, 0, 0)}}, aim={'head': {0: (0, 0, 0), 9: (10, -20, 0), 44: (10, -20, 0), 56: (0, 0, 0)}, 'arm1': {0: (0, 0, 0), 10: (10, -20, 64), 44: (10, -20, 64), 57: (0, 0, 0)}, 'arm2': {0: (0, 0, 0), 10: (0, 0, 40), 44: (0, 0, 40), 57: (0, 0, 0)}},
      bones=lambda f: {**extra({0: OPEN, 12: 96, 44: 96, 56: OPEN})(f), **draw_drapes(f, (5, 13), (44, 55))}, guard=(13, 44))
IN = (-.06, .42, -1.66)
# summon: the box falls on the card, somebody inside knocks twice, the crank goes round, and he shoots out of it
m.act('summon', 68, move={'box': dict(loc={0: (0, 0, 2.3), 10: (0, 0, 0), 12: (0, 0, .10), 14: (0, 0, 0), 16: (0, 0, .16), 18: (0, 0, 0), 21: (0, 0, .22), 24: (0, 0, 0), 30: (0, 0, -.04), 34: (0, 0, 0)}, rot={0: (10, 16, 0), 10: (0, 0, 0), 14: (0, 0, 0), 16: (0, 9, 4), 18: (0, 0, 2), 21: (0, -11, -4), 24: (0, 0, 0)})},
      shift={'torso': jerks({0: IN, 27: IN, 31: (-.06, .42, -.70), 36: (-.04, .10, .42), 42: (0, .10, -.22), 48: (0, .0, .14), 55: (0, 0, 0)}, 4)}, size={'torso': {0: (.1, .1, .1), 26: (.1, .1, .1), 32: (1, 1, 1)}}, aim={'head': jerks({0: (0, 0, 0), 36: (-24, 0, 0), 44: (16, -30, 0), 52: (-8, 34, 0), 61: (0, 0, 0)}, 3), 'arm1': {0: (0, -40, 30), 32: (0, -40, 30), 40: (-24, 30, -24), 48: (6, -8, 6), 58: (0, 0, 0)}},
      bones=lambda f: {'lid': dict(rot=(-track(jerks({0: 0, 14: 0, 16: 16, 18: 0, 21: 24, 24: 0, 29: OPEN + 14, 36: OPEN}, 2), 1, 0)(f), 0, 0)), 'crank': dict(rot=((lambda q: q if q <= 180 else q - 360)((min(f, 30) * 36) % 360), 0, 0))}, reel={n: {0: 0, 31: 0, 39: 1} for n in ('hood', 'elbow', 'blade', 'back')}, limp=60)
def tucked(keys, k):
    for f, pose in keys.items():
        s_ = max(k(f), .02)
        if s_ < .99:
            for i in range(NS):
                b = pose[f'spring{i}']
                b['scale'] = (s_, b['scale'][1], s_)
            for n in ('hood', 'elbow', 'blade', 'back'):
                b = pose['str_' + n]
                b['scale'] = (s_, b['scale'][1], s_)
tucked(m.clips['summon']['keys'], track({0: .02, 26: .02, 31: 1}, 1, .02))
m.act('hit', 42, move={'box': dict(rot={0: (0, 0, 0), 5: (-7, 0, 0), 12: (2, 0, 0), 18: (0, 0, 0)}, loc={0: (0, 0, 0), 5: (0, .05, .03), 14: (0, .03, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .10, 14: .10, 24: 1}}, push={'torso': {0: (0, 0, 0), 1: (0, 130, 10), 5: (0, 0, 0)}}, bones=extra({0: OPEN}))
m.act('defeat', 88, move={'box': dict(rot={0: (0, 0, 0), 26: (0, 0, 0), 34: (5, 3, 0), 40: (0, 0, 0)})}, cut={'blade': 6, 'elbow': 9, 'back': 15, 'hood': 20}, shift={'torso': {0: (0, 0, 0), 14: (0, .05, .05), 34: (.05, -.32, -1.48), 46: (.06, -.38, -1.62)}}, aim={'torso': {0: (0, 0, 0), 14: (-10, 0, 0), 34: (56, 0, 20)}},
      grip={'*': {0: 1, 10: .6, 22: .03}, 'torso': {0: 1, 18: .8, 30: 1}}, bones=extra({0: OPEN, 60: OPEN, 66: 90, 70: 40, 74: 62, 80: 58}), end=False)

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#0a0612', card=dict(clip='idle', frame=12, yaw=20, pitch=-6, zoom=1.02, fov=40), soft=0)
