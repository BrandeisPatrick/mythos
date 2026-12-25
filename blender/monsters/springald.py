"""Springald, the Lid Never Holds - Puppet deck, small. A box that was locked for a reason: an armoured serpent-knight shoots out of it, two sickles for hands,
a helm with three horns that end in blades."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('springald', 'Springald, the Lid Never Holds', deck='Puppet', attribute='WIND', type='Trickster', level=4, atk=1700, defense=1400, range='melee', reach=3.3, accent='#ffd98a',
           lore='Count to three, and it comes out at two. The box was locked, nailed and tied with a cord; it signed the knot.')
LO, HI = 0, 1.8
B, BH = .34, .52                                          # half the width of the box, its height
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('box', (0, 0, .02), (0, 0, BH), 'root')
m.bone('lid', (0, B, BH), (0, B, BH + .3), 'box')
Rt = turn3(26, 0, -16)                                    # it leans out over the edge, one shoulder ahead
T0 = V3(0, -.20, 1.06)                                    # the waist, where the serpent becomes a knight
at = lambda x, y, z: T0 + Rt @ V3(x, y, z)
NECK = at(0, -.01, .46)
Rn = frame3((.05, -1, -.12))
SH = {'.L': at(.235, 0, .37), '.R': at(-.235, 0, .37)}
EL = {'.L': SH['.L'] + V3(.27, .02, -.12), '.R': SH['.R'] + V3(-.25, .10, .09)}
WR = {'.L': EL['.L'] + V3(.10, -.27, -.02), '.R': EL['.R'] + V3(-.10, -.18, .19)}
m.bone('torso', T0, T0 + Rt @ V3(0, 0, .3), 'root')
m.bone('head', NECK, NECK + (0, 0, .3), 'torso')
for q in ('.L', '.R'):
    m.bone('arm1' + q, SH[q], EL[q], 'torso')
    m.bone('arm2' + q, EL[q], WR[q], 'arm1' + q)
NS = 8
A0, AU, EU = V3(0, .02, .16), V3(0, .25, 1.), Rt @ V3(0, 0, 1)
def bow(A, E, ua, ue, n, loose=1.):
    """The way of the serpent: from the bottom of the box in one great swing to the waist of the knight."""
    L = np.linalg.norm(E - A)
    P = []
    for k in range(n + 1):
        s_ = k / n
        p = A * (2 * s_ ** 3 - 3 * s_ ** 2 + 1) + ua * (L * 1.1 * (s_ ** 3 - 2 * s_ ** 2 + s_)) + E * (3 * s_ ** 2 - 2 * s_ ** 3) + ue * (L * .9 * (s_ ** 3 - s_ ** 2))
        w = loose * math.sin(math.pi * s_) ** 1.2
        P.append(p + V3(.27 * math.sin(2 * math.pi * s_ + .3) * w, .22 * math.cos(2 * math.pi * s_ - .9) * w, 0))
    return np.array(P)
P0 = bow(A0, at(0, .01, .02), unit(AU), EU, NS)
for i in range(NS):
    m.bone(f'spring{i}', P0[i], P0[i + 1], 'root')

# ---- the box: every side is a small poster
def side(t):
    t.paint(WINE)
    x, y, z = t.wx, t.wy, t.wz
    n = np.abs(t.n)
    u = np.where(n[:, 0] > n[:, 1], y, x)
    fr = np.maximum(np.abs(u) / B, np.abs(z - BH / 2) / (BH / 2))
    grain(t, 'x', .06, NIGHT, .15)
    c = np.abs(u) / .235 + np.abs(z - BH / 2) / .20
    lz = t.soft((1 - c) * .14)
    lr = t.soft((1.16 - c) * .14) - lz
    t.paint(IVORY, lz).paint(GOLD, lr)
    grain(t, 'x', .05, amount=.35, mask=lz)
    cor = t.soft((np.abs(u) / .235 + np.abs(z - BH / 2) / .20 - 1.62) * .1)
    t.paint(IVORY, cor * .0)
    s0, n0 = t.w, t.n
    t.w = np.stack([u, u * 0, z], 1).astype(np.float32)
    t.n = np.tile(np.array([0, -1., 0], np.float32), (len(u), 1))
    sign(t, (0, BH / 2 + .012), .165, colour=WINE)
    t.w, t.n = s0, n0
    e = t.soft(fr - .885)
    t.paint(GOLD, e).raise_(.006, e)
    chips(t, .035, .3, 8, .3, 'x', 1 - lz)
    t.paint(NIGHT, S(t.n[:, 2], .6, .8) * (z > .1) * t.soft(.27 - np.maximum(np.abs(x), np.abs(y))))
    shade_all(t, -.1, 1.0, .72, NIGHT)
m.add(block((2 * B, 2 * B, BH - .05), 1, .025, 3).move(0, 0, BH / 2 + .02).use('bone').brush(side), 'box')
for sx in (1, -1):
    for sy in (1, -1):
        c_ = V3(sx * B, sy * B, 0)
        o_ = V3(sx, sy, 0) / math.sqrt(2)
        m.add(tube([c_ + V3(0, 0, .20), c_ + o_ * .055 + V3(0, 0, .10), c_ + o_ * .115 + V3(0, 0, .012), c_ + o_ * .19 + V3(0, 0, .035)], [.030, .048, .036, 0], 12, 5, sharp=180).use('metal').brush(gilt(-.3, .8)), 'box')
        m.add(tube([c_ - o_ * .02 + V3(0, 0, BH - .10), c_ + o_ * .03 + V3(0, 0, BH - .01), c_ + o_ * .09 + V3(0, 0, BH + .10)], [.028, .034, 0], 12, 5, sharp=180).use('metal').brush(gilt(-.3, .8)), 'box')
def lidp(t):
    x, z = t.x, t.y
    r = np.maximum(np.abs(x), np.abs(z)) / B
    t.paint(WINE)
    grain(t, 'x', .06, NIGHT, .15)
    c = (np.abs(x) + np.abs(z)) / B
    t.paint(IVORY, t.soft((.78 - c) * .2)).paint(GOLD, t.soft((.05 - np.abs(c - .80)) * .2))
    s_ = np.hypot(x, z)
    ray = np.abs(((np.arctan2(x, z) * 8 / (2 * np.pi)) % 1) - .5) * 2
    t.paint(WINE, t.soft((ray - .5) * s_ * .6) * t.soft((.70 - c) * .2))
    t.paint(GOLD, t.soft(.052 - s_))
    e = t.soft(r - .885)
    t.paint(GOLD, e).raise_(.006, e)
    chips(t, .035, .3, 5, .25, 'x', t.soft((c - .95) * .2))
LG = block((2 * B + .02, 2 * B + .02, .05), 1, .02, 3).use('bone')
LG.p0 = LG.v.copy()
m.add(LG.move(0, 0, BH + .025).brush(lidp), 'lid')

# ---- the serpent: lapping rings of lacquer over a gold belly
body = tube(P0, [.115, .118, .120, .120, .118, .114, .108, .102, .098], 26, 5, sharp=180).use('bone')
Lb = float(body.p0[:, 2].max())
ang = np.arctan2(body.p0[:, 1], body.p0[:, 0])
body.p0 = np.stack([ang, np.clip(body.p0[:, 2], 0, Lb), np.hypot(body.p0[:, 0], body.p0[:, 1])], 1)
def serpent(t):
    a, z = t.x, t.y
    r = .098
    k = (z / r + .16 * np.cos(a)) % 1                     # one plate over the next
    t.paint(t.ramp(z / Lb, [(0, '#3d0a24'), (.5, WINE), (1, '#8c2050')]))
    e = np.minimum(k, 1 - k) * r
    t.raise_(.012, k)
    t.shade(.85, t.soft(.007 - (1 - k) * r), JET)
    g = t.soft(.012 - np.abs(k * r - .078))
    t.paint(GOLD, g)
    t.light(.20, S(k, .15, .55) * (1 - S(k, .55, .75)), '#ff9ab4')
    t.shade(.3, t.hollow, NIGHT)
m_ = np.clip(body.p0[:, 1] / Lb * NS - .5, 0, NS - 1 - 1e-6)
i0, fr_ = m_.astype(int), m_ - m_.astype(int)
W = np.zeros((NS, len(m_)))
W[i0, np.arange(len(m_))] = 1 - fr_
W[np.minimum(i0 + 1, NS - 1), np.arange(len(m_))] += fr_
m.own(body.brush(serpent), [f'spring{i}' for i in range(NS)], W)
for i in range(1, NS):                                    # a crest of blades along its back
    d = unit(P0[min(i + 1, NS)] - P0[i - 1])
    out = V3(P0[i][0] * 1.4, P0[i][1] + .25, .25)
    out = unit(out - d * (out @ d))
    s_ = .75 + .45 * math.sin(math.pi * i / NS)
    m.add(blade([P0[i] + out * .085 - d * .05, P0[i] + out * .16 * s_ + d * .0, P0[i] + out * .23 * s_ - d * .10], np.array([.040, .034, 0]) * s_, .25, 4, fuller=False, up=out), f'spring{i - 1}')
def follow(Wd):
    A = np.array(spot(Wd, 'box', A0))
    E = np.array(spot(Wd, 'torso', at(0, .01, .02)))
    ua, ue = np.array(Wd['box'][0] @ Vector(unit(AU))), np.array(Wd['torso'][0] @ Vector(EU))
    L = np.linalg.norm(E - A)
    P = bow(A, E, ua, ue, NS, float(np.clip(1.9 - L / np.linalg.norm(at(0, .01, .02) - A0), 0, 1.5)))
    out = {}
    for k in range(NS):
        d0, d = Vector(P0[k + 1] - P0[k]), Vector(P[k + 1] - P[k])
        out[f'spring{k}'] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(P[k] - P0[k]), scale=(1, max(d.length / d0.length, .02), 1))
    return out
m.hooks.append(follow)

# ---- the knight
breastplate(m, 'torso', Rt, T0, 1., .070, .7, 1.7)
def belt(t):
    t.paint(GOLD).shade(.5, t.hollow, UMBER)
m.add(place(ring(.105, .024, 28, 8).scale(1, .9, 1), Rt, at(0, 0, .0), belt).use('metal'), 'torso')
HO = NECK + V3(0, -.03, .035)
helm(m, 'head', Rn, HO, 1.0, crest=(0, 0, 0), lo=.8, hi=2.)
# three horns that end in blades: two to the sides, one over the back
for x, a in ((0, 0), (1, 1), (-1, 1)):
    p = [V3(0, .03, .33), V3(0, .12, .47), V3(0, .32, .53), V3(0, .50, .43), V3(0, .60, .25)] if not a else [V3(x * .075, .02, .29), V3(x * .21, .05, .40), V3(x * .37, .06, .40), V3(x * .47, .03, .27), V3(x * .50, -.03, .10)]
    h = tube(p[:4], [.050, .052, .040, .028], 14, 6, sharp=180).use('bone')
    def hp(t):
        q = t.z / float(t.z.max())
        k = np.floor(q * 5) % 2
        t.paint(WINE).paint(JET, k)
        t.paint(GOLD, t.soft(.010 - np.abs(((q * 5 + .5) % 1) - .5) * float(t.z.max()) / 5))
        t.shade(.3, t.hollow, NIGHT)
    m.add(place(h, Rn, HO).brush(hp), 'head')
    d = unit(p[4] - p[3])
    m.add(place(blade([p[3] - d * .03, p[3] + d * .06, p[4] + d * .02, p[4] + d * .20], [.022, .050, .040, 0], .2, 5, up=(1, 0, 0) if not a else (0, 1, 0)), Rn, HO), 'head')
for q, sg in (('.L', 1), ('.R', -1)):
    out = V3(sg * .7, .3, .5)
    limb(m, 'arm1' + q, SH[q], EL[q], 'upper', out)
    R = limb(m, 'arm2' + q, EL[q], WR[q], 'fore', out)
    joint_ball(m, 'arm1' + q, EL[q], .046)
    pauldron(m, 'torso', 'torso', frame3(unit((sg * .72, -.60, 0)), (sg * .30, .1, .95)), SH[q] + V3(sg * .02, 0, .03), .70, 2, ((-.06, .042, .22), (.07, .042, .22)), .8, 1.8)
    # the hand is a sickle, drawn back along the arm and forward past the fist
    d = unit(WR[q] - EL[q])
    s_ = unit(np.cross(d, (0, 0, 1))) * sg
    up_ = np.cross(s_, d) * sg
    pts = [WR[q] - d * .05, WR[q] + d * .10 + up_ * .01, WR[q] + d * .30 + up_ * .10, WR[q] + d * .52 + up_ * .10, WR[q] + d * .70 - up_ * .06, WR[q] + d * .76 - up_ * .26]
    m.add(blade(pts, [.030, .058, .072, .070, .050, 0], .14, 6, up=s_), 'arm2' + q)
    m.add(knob(WR[q] + d * .02, .058).scale(1, 1, 1).use('metal').brush(gilt(0, 2)), 'arm2' + q)

# ---- stage: the box is led; the knight is thrown by the serpent as by a spring
m.solid('box', 6, (.7, .7, .6), (0, 0, BH / 2), [(x, y, .0) for x in (B, -B) for y in (B, -B)], 0, fixed=True)
m.solid('torso', 1.6, (.45, .3, .5), at(0, 0, .25), [at(.24, 0, .35), at(-.24, 0, .35), at(0, -.2, .3), at(0, .15, .3)], .0)
m.solid('head', .8, (.4, .4, .4), HO + (0, 0, .2), [HO + q for q in ((0, -.2, .1), (.5, 0, .1), (-.5, 0, .1), (0, .55, .3), (0, 0, .4))], .0)
m.link('torso', 'box', T0, None, 170, 9., soft=1 / 900.)
m.loose.add('torso')
m.link('head', 'torso', NECK, None, 60, 9.)
for q in ('.L', '.R'):
    m.solid('arm1' + q, .3, (.24, .09, .12), None, [EL[q]], 0)
    m.solid('arm2' + q, .4, (.24, .6, .2), None, [WR[q] + unit(WR[q] - EL[q]) * .7], 0)
    m.link('arm1' + q, 'torso', SH[q], None, 130, 16)
    m.link('arm2' + q, 'arm1' + q, EL[q], None, 120, 16)
cut_string(m, 'sa', 'arm2.R', WR['.R'] + V3(0, .05, .05), (-.2, .8, .6), .80, (-3, 8, 13))
cut_string(m, 'sb', 'arm2.L', WR['.L'] + V3(0, .05, .05), (.3, .8, .6), .75, (3, 8, 13))
m.drag, m.air = 4.5, 1.6

m.bone('fx_arc', (0, -2.9, 1.0), (0, -2.9, 1.4), 'root')
m.bone('fx_arc2', (0, -2.95, 1.0), (0, -2.95, 1.4), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add(sweep_arc(.70, 1.08, -30, 150, LAMP, .85).rot(0, 35, 0).move(0, -2.9, .95), 'fx_arc')
m.add(sweep_arc(.70, 1.08, 30, 210, '#ff7aa0', .6).rot(0, -35, 0).move(0, -2.95, .95), 'fx_arc2')
m.add(ripple(.7), 'fx_ring')
drapes(m, 1.8, 1.75, -.95, .04)

m.stance({})
OPEN = 118
lids = lambda keys: (lambda k: (lambda f: {'lid': dict(rot=(-k(f), 0, 0))}))(track(keys, 1, OPEN))
m.hang(150)
ARM = ('arm1.L', 'arm1.R')
m.act('idle', 96, shift={'torso': {0: (0, 0, 0), 24: (.05, 0, .03), 48: (0, -.02, -.02), 72: (-.05, 0, .03), 96: (0, 0, 0)}}, aim={'torso': {0: (0, 0, 0), 24: (0, 3, 6), 48: (3, 0, 0), 72: (0, -3, -6), 96: (0, 0, 0)}, 'head': {0: (0, 0, 0), 24: (0, 0, 8), 72: (0, 0, -10), 96: (0, 0, 0)},
      'arm2.L': {0: (0, 0, 0), 48: (-8, 0, 0), 96: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 48: (8, 0, 0), 96: (0, 0, 0)}}, bones=lids({0: OPEN}), loop=True)
m.act('attack', 70, move={'box': dict(rot={0: (0, 0, 0), 12: (-6, 0, 0), 20: (10, 0, 0), 30: (9, 0, 0), 42: (-5, 0, 0), 52: (0, 0, 0)}, loc={0: (0, 0, 0), 20: (0, -.03, .02), 30: (0, -.05, .03), 42: (0, 0, .02), 52: (0, 0, 0)})},
      shift={'torso': {0: (0, 0, 0), 11: (0, .34, -.34), 15: (0, .36, -.36), 24: (0, -1.75, .02), 29: (0, -1.85, -.06), 38: (0, -.8, .16), 50: (0, 0, 0)}},
      aim={'torso': {0: (0, 0, 0), 12: (-22, 0, 0), 23: (30, 0, 0), 30: (24, 0, 0), 48: (0, 0, 0)}, 'head': {0: (0, 0, 0), 12: (14, 0, 0), 23: (-28, 0, 0), 30: (-22, 0, 0), 48: (0, 0, 0)},
           'arm1.L': {0: (0, 0, 0), 12: (-20, 0, 58), 20: (-20, 0, 40), 26: (6, 0, -58), 34: (6, 0, -60), 50: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (-20, 0, -58), 20: (-20, 0, -40), 26: (6, 0, 58), 34: (6, 0, 60), 50: (0, 0, 0)}},
      carry=('box', {0: 0}), bones=lids({0: OPEN, 12: 126, 26: 100, 44: 122, 56: OPEN}), fx=[dict(bone='fx_arc', start=20, peak=25, hold=27, end=36), dict(bone='fx_arc2', start=22, peak=27, hold=29, end=38), dict(bone='fx_ring', start=25, peak=32, hold=33, end=43)], hit=25)
m.act('defend', 66, shift={'torso': {0: (0, 0, 0), 12: (0, .26, -.42), 44: (0, .26, -.42), 58: (0, 0, 0)}},
      aim={'head': {0: (0, 0, 0), 12: (12, 0, 0), 44: (12, 0, 0), 56: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 12: (-30, 0, -62), 44: (-30, 0, -62), 56: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (-20, 0, 62), 44: (-20, 0, 62), 56: (0, 0, 0)}},
      bones=lambda f: {**lids({0: OPEN, 14: 92, 44: 92, 56: OPEN})(f), **draw_drapes(f, (6, 15), (44, 55))}, guard=(15, 44))
IN = (0, .20, -.80)
m.act('summon', 72, move={'box': dict(loc={0: (0, 0, 1.9), 13: (0, 0, 0), 17: (0, 0, .06), 21: (0, 0, 0), 27: (0, 0, .05), 30: (0, 0, 0), 34: (0, 0, .07), 38: (0, 0, 0)}, rot={0: (8, 14, 0), 13: (0, 0, 0), 27: (0, 6, 0), 31: (0, 0, 0), 34: (0, -7, 0), 39: (0, 0, 0)})},
      shift={'torso': {0: IN, 38: IN, 45: (0, .10, .40), 53: (0, -.05, -.10), 62: (0, 0, 0)}}, size={'torso': {0: (.1, .1, .1), 37: (.1, .1, .1), 43: (1, 1, 1)}}, carry=('box', {0: 1, 20: 0}),
      aim={'arm1.L': {0: (0, 0, 0), 40: (0, 0, 0), 48: (-40, 0, 30), 60: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 40: (0, 0, 0), 48: (-40, 0, -30), 60: (0, 0, 0)}},
      bones=lids({0: 0, 25: 0, 28: 9, 31: 0, 34: 14, 38: 0, 43: 136, 50: 108, 58: OPEN}), limp=40)
# while the lid is shut the serpent is folded away as well
def tucked(keys, k=track({0: .02, 37: .02, 42: 1}, 1, .02)):
    for f, pose in keys.items():
        s_ = max(k(f), .02)
        if s_ < .99:
            for i in range(NS):
                b = pose[f'spring{i}']
                b['scale'] = (s_, b['scale'][1], s_)
            for n in m.bones:
                if n.startswith(('sa_', 'sb_')):
                    pose[n] = {**pose.get(n, {}), 'scale': s_ if n.endswith('_1') else 1}
tucked(m.clips['summon']['keys'])
m.act('hit', 42, move={'box': dict(rot={0: (0, 0, 0), 5: (-7, 0, 0), 12: (2, 0, 0), 18: (0, 0, 0)}, loc={0: (0, 0, 0), 5: (0, .05, .03), 14: (0, .03, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .12, 14: .12, 26: 1}},
      push={'torso': {0: (0, 0, 0), 1: (0, 120, 10), 5: (0, 0, 0)}}, bones=lids({0: OPEN, 6: 130, 16: 106, 26: OPEN}))
m.act('defeat', 84, move={'box': dict(rot={0: (0, 0, 0), 26: (0, 0, 0), 34: (5, 3, 0), 40: (0, 0, 0)})}, shift={'torso': {0: (0, 0, 0), 12: (0, .06, .06), 34: (.05, -.34, -.62), 46: (.06, -.40, -.70)}}, aim={'torso': {0: (0, 0, 0), 14: (-10, 0, 0), 34: (66, 0, 20)}},
      grip={'*': {0: 1, 10: .6, 22: .03}, 'torso': {0: 1, 18: .8, 30: 1}}, bones=lids({0: OPEN, 26: OPEN, 34: 134, 40: 122, 46: 126}), end=False)

if __name__ == '__main__':
    m.finish(ao=.4, ao_tint=NIGHT, card=dict(clip='idle', frame=24, yaw=24, pitch=-6, zoom=1.2, fov=38), soft=0)
