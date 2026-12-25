"""Cerbaros, Three at the Gate: one real, fierce hound with three heads. A great molossian: deep chest, dry loins, long hard legs, short coat, hackles up. Black marble with veins of white and gold.
Nothing is hung on it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('cerbaros', 'Cerbaros, Three at the Gate', role='medium', attribute='DARK', type='Beast', level=6, atk=2400, defense=2100, accent='#ffb52e', range='melee', reach=4.6,
          lore='One head watches the road in, one watches the road out. The third has never been seen to sleep, and nobody who asked what it was watching has walked away on either road.')
S = Stone()
# ---- the body: a deep chest between wide shoulders, a tucked waist, strong hips
S.egg((0, -.52, 1.30), (.56, .62, .64), (-12, 0, 0), k=.10)
S.egg((.20, -.80, 1.22), (.21, .24, .34), k=.09, mirror=True)
S.limb([(0, -.50, 1.42), (0, .0, 1.38), (0, .45, 1.36), (0, .88, 1.32)], [.44, .29, .205, .25], k=.12)
S.egg((.13, .80, 1.30), (.21, .33, .32), k=.09, mirror=True)
S.limb([(.24, -.42, 1.72), (.37, -.56, 1.46), (.38, -.52, 1.12)], [.17, .245, .19], k=.07, mirror=True)
# ---- legs
SH, EL, WR = A(.36, -.58, 1.42), A(.40, -.40, .98), A(.385, -.56, .40)
S.limb([SH, EL, EL * .55 + WR * .45 + A(0, -.03, 0), WR], [.18, .175, .148, .115], k=.09, mirror=True)
PF = A(.39, -.64, 0)
S.limb([WR + A(0, 0, .03), WR * .5 + PF * .5 + A(0, .03, .03), PF + A(0, .03, .12)], [.115, .108, .125], k=.07, mirror=True)
talons(S, PF, .170, turn=5)
HI, KN, HO = A(.24, .78, 1.28), A(.33, .52, .84), A(.31, 1.06, .50)
S.limb([HI, (HI + KN) / 2 + A(.03, .02, 0), KN], [.27, .245, .165], k=.10, mirror=True)
S.limb([KN, KN * .55 + HO * .45 + A(0, .03, 0), HO], [.155, .115, .078], k=.06, mirror=True)
PH = A(.31, .90, 0)
S.limb([HO + A(0, .045, .03), HO, HO * .5 + PH * .5 + A(0, .03, 0), PH + A(0, .03, .10)], [.05, .092, .085, .108], k=.06, mirror=True)
talons(S, PH, .150, turn=3)

# ---- three necks, three heads
LG = .84                                                                     # a hound's jaw, not a crocodile's
HEAD = {}
LK = []


def head(n, root, mid, o, yaw, pitch, k):
    """n: C, L, R; o = middle of the skull; it looks along yaw (degrees, + to its left) and pitch."""
    y, p = math.radians(yaw), math.radians(pitch)
    f = A(sin(y) * cos(p), -cos(y) * cos(p), sin(p)); s = A(cos(y), sin(y), 0); u = np.cross(f, s) * -1
    u = u if u[2] > 0 else -u
    o = np.asarray(o, float)
    h = lambda a, b, x=0.: o + (f * a + u * b + s * x) * k
    r = lambda *v: [x * k for x in v]
    rz = (math.degrees(p), 0, yaw)
    e = lambda c, R, kk=.05, **w: S.egg(c, r(*R), (-pitch if False else -pitch, 0, yaw), k=kk * k, **w)
    root, mid = np.asarray(root, float), np.asarray(mid, float)
    S.limb([root, mid, h(-.12, -.10)], [.38, .315, .245 * k / .8], k=.11, tag='neck' + n)
    war_skull(S, h, f, u, s, k, n, LG, 1.06)
    S.limb([h(.05, .17), h(.30, .115), h(.55, .035), h(.80, -.005)], r(.10, .085, .070, .060), k=.05 * k)                   # bridge of the nose
    S.egg(h(.850, -.035), r(.060, .078, .052), k=.020 * k, tag='nose' + n)
    for q in (1, -1):
        S.limb([h(.41, .085, q * .075), h(.345, .150, q * .155), h(.19, .180, q * .250), h(.02, .13, q * .285)], r(.045, .064, .052, .020), k=.055 * k, tag='brow' + n)      # hard brow
        S.limb([h(-.08, -.03, q * .215), h(.10, -.115, q * .225), h(.24, -.165, q * .190)], r(.10, .105, .06), k=.08 * k)    # the muscle that shuts the jaw
        S.limb([h(.38, -.005, q * .165), h(.56, -.060, q * .150), h(.72, -.120, q * .120)], r(.040, .062, .050), k=.035 * k)     # the lip drawn up over the teeth
        S.limb([h(-.05, .16, q * .19), h(-.15, .34, q * .285), h(-.31, .53, q * .335), h(-.47, .66, q * .345)], r(.095, .115, .075, .004), k=.030 * k, squash=(unit(f * .75 + s * q * .65), .42), tag='ear' + n)
    m.HB = getattr(m, 'HB', {})
    HEAD[n] = dict(h=h, f=f, u=u, s=s, k=k, root=root, mid=mid, o=o)


head('C', (0, -.70, 1.55), (0, -1.12, 1.78), (0, -1.52, 1.94), 0, -8, .82)
head('L', (.22, -.58, 1.62), (.62, -.82, 1.98), (.94, -1.02, 2.28), 40, 0, .74)
head('R', (-.22, -.58, 1.62), (-.62, -.82, 1.98), (-.94, -1.02, 2.28), -40, 0, .74)
# the ruff: short thick fur that lies along each neck, and hackles that stand up from the nape to the loins
i = 0
rs = np.random.default_rng(4)
for n, H in HEAD.items():
    h, k = H['h'], H['k']
    e0 = h(-.12, -.10); ax = unit(e0 - H['mid'])
    e1 = unit(np.cross(ax, A(0, 0, 1) if abs(ax[2]) < .9 else FRONT)); e2 = np.cross(e1, ax)
    for row_, (at_, ro, L_, num) in enumerate(((.80, .215, .30, 9), (.35, .270, .36, 10))):
        c = H['mid'] * (1 - at_) + e0 * at_
        for j in range(num):
            a = 2 * pi * (j + .5 * row_) / num + .15 * rs.uniform(-1, 1); d = e1 * cos(a) + e2 * sin(a); l_ = L_ * rs.uniform(.85, 1.2) * (1.25 if d[2] > .4 else 1)
            up_ = max(d[2], 0) * .10
            S.limb([c + d * ro * .75 + ax * .06, c + d * (ro + .045) - ax * l_ * .30, c + d * (ro + .085 + up_) - ax * l_ * .72, c + d * (ro + .105 + up_ * 2) - ax * l_ * 1.15], [.085, .100, .070, .003], k=.030, tag=f'lock{i}', res=3, squash=(d, .60))
            LK.append(f'lock{i}'); i += 1
for j, y in enumerate(np.linspace(-.78, .62, 9)):
    z = np.interp(y, [-.78, -.4, 0, .4, .7], [1.90, 1.80, 1.66, 1.56, 1.54]); w = np.interp(y, [-.78, -.3, .62], [1.15, 1.1, .55]); x = .035 * (-1) ** j
    S.limb([(x * .3, y - .10, z - .16), (x * .6, y, z - .02), (x, y + .14 * w, z + .11 * w), (x * .5, y + .34 * w, z + .22 * w)], np.array([.10, .115, .080, .003]) * w, k=.030, tag=f'lock{i}', res=4, squash=((1, 0, 0), .55))
    LK.append(f'lock{i}'); i += 1
# the tail of a hound, held out stiff
TA = [A(0, 1.00, 1.36), A(0, 1.30, 1.36), A(.03, 1.62, 1.30), A(.08, 1.94, 1.34), A(.14, 2.24, 1.50)]
S.limb(TA, [.130, .098, .088, .062, .004], k=.07, tag='tail', res=8)

# ---------------------------------------------------------------- paint
SN = lambda *p: S.snap(p)[0]
MUS = [S.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in (
    [(.40, -.18, 1.72), (.46, -.20, 1.40), (.40, -.24, 1.02)], [(.30, -.86, 1.50), (.42, -.78, 1.26), (.46, -.62, 1.06)], [(.10, -1.04, 1.20), (.12, -1.0, .98), (.22, -.85, .84)],
    [(.24, .50, 1.62), (.34, .48, 1.34), (.36, .44, 1.06)], [(.30, .04, 1.18), (.30, .12, 1.32), (.26, .22, 1.44)], [(.33, -.10, 1.14), (.34, -.03, 1.30), (.30, .08, 1.46)],
    [(.42, .86, .98), (.40, .82, .78), (.40, .90, .62)])]
SG = [SN(q * .60, -.58, 1.46) for q in (1, -1)]
SH2 = [SN(q * .5, .78, 1.30) for q in (1, -1)]


N0, N1, N2, N3 = '#0a0b15', '#15172a', '#20243c', '#2c3252'                     # black marble: night blue in the light


def hound(t):
    marble(t, -.1, 2.7, 5, vein=.55, deep=N0, mid=N1, light=N2, top=N3, cut=.10)
    S.relief(t)
    muscle(t, MUS, .050, .60, .016)
    t.light(.22, sst(t.n[:, 2], .40, .95) * (1 - t.hollow), '#7f8cc8')              # moonlight on the back and shoulders
    t.shade(.6, sst(t.hollow, .2, .8), '#05060c')
    joint(t, (.2, -.75, 1.15), (.5, .4, .8), .70, .050, 1); joint(t, (.30, .75, 1.15), (.8, -.6, .5), .60, .045, 2); joint(t, (-.35, -.3, 1.2), (.2, 1, .3), .66, .045, 3)
    joint(t, (.0, .2, 1.4), (.35, 1, .5), .40, .036, 6); joint(t, EL * [-1, 1, 1], (.3, .2, 1), .24, .034, 7); joint(t, HO, (.2, .4, 1), .22, .032, 8)
    for n, c in (('C', (.05, .10, .12)), ('L', (-.02, .05, .20)), ('R', (.0, .12, -.18))):
        joint(t, HEAD[n]['h'](*c), HEAD[n]['f'] * .5 + HEAD[n]['s'] * (.7 if n != 'L' else -.6) + UP * .4, .30, .026, 9 + ord(n) % 5)
    talon_paint(t, S)
    c0 = t.col.copy(); hr = hairline(t, S, LK, (N0, N1, N2, '#3d4570'), .040, tips=.0, dark=.75)
    t.col = np.where((hr > .02)[:, None], t.col * np.array([.80, .88, 1.15], np.float32), t.col)          # the kit warms every hair; this coat is cold
    for n, H in HEAD.items():
        h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
        war_mouth(t, h, f, u, s, k, LG, 1.06)
        t.paint(t.ramp(t.n[:, 2], [(-.4, '#050509'), (.9, '#23253a')]), t.soft(.004 - S.dist(t.w, 'nose' + n), .010))
        for q in (1, -1):
            t.paint('#020204', t.soft(.022 * k - np.linalg.norm(t.w - S.snap(h(.895, -.045, q * .038))[0], axis=1), .004))      # nostrils
            for j in range(3):                                                     # folds of the snarl
                w = draw3(t, [[h(.70 - .10 * j, .045 + .028 * j, q * .035), h(.64 - .10 * j, .020 + .03 * j, q * .105), h(.60 - .09 * j, -.055 + .02 * j, q * .155)]], .022 * k / .8, on=S)
                t.shade(.8, w, '#04040a').raise_(-.010, w)
            inner = sst(-S.dist(t.w, 'ear' + n), -.004, .004) * sst(t.n @ (f * .75 + s * q * .65), .35, .85) * (((t.w - H['o']) @ s) * q > 0)
            t.paint('#5a2f48', inner * .75)


b = m.bone
b('root', (0, 0, 0), (0, 0, .4))
b('hips', (0, .85, 1.36), (0, .30, 1.40), 'root')
b('chest', (0, .30, 1.40), (0, -.60, 1.46), 'hips')
TL = m.chain('tail', TA, 'hips')
b('up.L', SH, EL, 'chest'); b('low.L', EL, WR, 'up.L'); b('fpaw.L', WR, PF + A(0, -.12, .08), 'low.L')
b('th.L', HI, KN, 'hips'); b('sn.L', KN, HO, 'th.L'); b('hpaw.L', HO, PH + A(0, -.10, .08), 'sn.L')
m.mirror_bones()
for n, H in HEAD.items():
    h = H['h']
    b('neck' + n, H['root'], H['mid'], 'chest'); b('nape' + n, H['mid'], h(-.15, -.06), 'neck' + n)
    b('head' + n, h(-.15, -.02), h(.80, -.02), 'nape' + n); b('jaw' + n, h(.0, -.24), h(.62, -.47), 'head' + n)
for q in '.L', '.R':
    m.leg('f' + q, 'up' + q, 'low' + q, 'fpaw' + q, (0, 1, .1)); m.leg('h' + q, 'th' + q, 'sn' + q, 'hpaw' + q, (0, -1, .1))
g = S.mesh(.0165, 34000, hound)
m.add(g, bones=[x for x in m.bones if x != 'root'], power=5)
for n, H in HEAD.items():
    h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
    for q in (1, -1):
        eye(m, S.snap(h(.335, .068, q * .225))[0] - unit(f * .66 + s * q * .74) * .020 * k, unit(f * .66 + s * q * .74 - u * .06), .060 * k, 'head' + n, up=unit(u - s * q * .62), tall=.50, pupil=(.34, .8))          # the eye of a dog: small, amber, round pupil, dark rim
    fangs(m, h, f, u, s, k, 'head' + n, 'jaw' + n, LG, 1.06, col='#f3ead6')
m.soft = [dict(bones=TL[1:], w=.42, gain=.7, amp=5, axis=(0, 0, 1), most=24)]
NK = 'CLR'
MOOD = dict(C=2, L=-17, R=-6)                                                  # one snarls, one holds its teeth shut, one is about to call


def ps(at=(0, 0, 0), hips=0, turn=0, chest=0, neck=0, nape=0, head=0, jaw=0, yaw=0, tail=0, **each):
    """Angles in degrees, + = down; each: C=, L=, R= dict of the same for one head."""
    p = {'hips': dict(rot=(hips + 3, 0, turn + 5), loc=tuple(np.add(at, (0, 0, -.07)))), 'chest': (chest + 2, 0, -8), TL[0]: (tail, 0, 0)}
    for n in NK:
        o = {**dict(jaw=MOOD[n]), **{k_: v + (MOOD[n] if k_ == 'jaw' else 0) for k_, v in each.get(n, {}).items()}}
        g_ = lambda k_, v: v + o.get(k_, 0)
        side = dict(C=0, L=1, R=-1)[n]
        p['neck' + n] = (g_('neck', neck), 0, g_('yaw', yaw) * .5); p['nape' + n] = (g_('nape', nape), 0, g_('yaw', yaw) * .3)
        p['head' + n] = (g_('head', head), 0, g_('yaw', yaw) * .4); p['jaw' + n] = (max(g_('jaw', jaw), -20), 0, 0)
    return p


m.plant = {'f.L': (.05, -.30, 0, 0), 'f.R': (-.05, .10, 0, 0), 'h.L': (.04, .20, 0, 0), 'h.R': (-.04, -.16, 0, 0)}       # it never stands on four equal posts
m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0)
rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
BITE = {'C': A(0, -3.7, 1.35), 'L': A(.85, -3.5, 1.55), 'R': A(-.85, -3.5, 1.55)}
for n, p in BITE.items():                                                       # each bite leaves two soft arcs that close
    fxb(m, 'fx_bite' + n, p)
    m.add((sweep_arc(.78, 25, 155, .20, .85).rot(0, 90, 0).rot(0, 0, 0) + sweep_arc(.78, 205, 335, .20, .85).rot(0, 90, 0)).move(*p), 'fx_bite' + n)
fxb(m, 'fx_shield', (0, -2.2, 1.6), (0, -1, 0))
m.add((wreath(1.55, 32, .19, .8) + disc_ring(1.42, 1.32, 56, GF[1], GF[2], .30, .05)).aim((0, -2.25, 1.65), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 14, .085, 9)
Z = lambda *k: {f: v for f, v in k}
m.move('idle', 96, {0: ST, 24: ps(at=(0, 0, -.015), chest=1, L=dict(yaw=10, head=4), R=dict(yaw=6, neck=3), C=dict(neck=-3, head=3, jaw=-8), tail=3),
                    48: ps(at=(0, 0, .012), chest=-1, L=dict(yaw=-6, jaw=-10), R=dict(yaw=-12, head=-4), C=dict(neck=2, yaw=7), tail=-3), 72: ps(at=(0, 0, -.01), L=dict(neck=4), R=dict(jaw=-12), C=dict(yaw=-6)), 96: ST}, loop=True, step=3)
FT = {'f.L': {0: (0, 0, 0, 0), 14: (0, 0, 0, 0), 19: (0, -.75, .42, 18), 25: (0, -1.25, 0, 0), 48: (0, -1.25, 0, 0), 54: (0, -.6, .22, -12), 60: (0, 0, 0, 0), 74: (0, 0, 0, 0)},
      'h.L': {0: (0, 0, 0, 0), 16: (0, 0, 0, 0), 21: (0, -.35, .26, -20), 27: (0, -.85, 0, 0), 50: (0, -.85, 0, 0), 57: (0, -.4, .18, 0), 63: (0, 0, 0, 0), 74: (0, 0, 0, 0)}}
FT['f.R'] = {k + (1 if 14 < k < 60 else 0): v for k, v in FT['f.L'].items()}; FT['h.R'] = {k + (1 if 14 < k < 63 else 0): v for k, v in FT['h.L'].items()}
K = {0: ST, 13: ps(at=(0, .26, -.20), hips=-3, chest=4, neck=-16, nape=-8, head=10, jaw=6, tail=10), 20: ps(at=(0, -.70, .16), hips=-6, neck=-6, head=0, jaw=22),
     26: ps(at=(0, -1.25, -.18), hips=8, chest=6, neck=10, head=4, jaw=8, C=dict(neck=10, nape=8, jaw=-22), L=dict(neck=-22, jaw=18), R=dict(neck=-20, jaw=18), tail=-14),
     33: ps(at=(0, -1.35, -.16), hips=7, chest=5, neck=6, jaw=8, C=dict(jaw=-18), L=dict(neck=18, yaw=-34, nape=8, jaw=-22), R=dict(neck=-20, jaw=20), tail=-10),
     40: ps(at=(0, -1.38, -.17), hips=8, chest=5, neck=6, jaw=4, C=dict(jaw=-14), L=dict(neck=4, yaw=-12, jaw=-16), R=dict(neck=18, yaw=34, nape=8, jaw=-22), tail=-12),
     47: ps(at=(0, -1.25, -.10), hips=5, neck=2, jaw=-8), 60: ps(at=(0, -.10, .02), neck=-4, jaw=-6), 74: ST}
for n, f in (('C', 26), ('L', 33), ('R', 40)):
    show(K, 'fx_bite' + n, (f - 4, (1, .5, 1.5) if 0 else .7), (f, 1.0), (f + 4, 1.12), (f + 9, .2))
W1 = (0, -3.4, 0)
show(K, 'fx_w0', (25, .2, W1), (32, 1.3, W1), (46, 1.6, W1), (53, .05, W1)); show(K, 'fx_g0', (25, .2, W1), (33, 2.0, W1), (39, .05, W1))
dust.go(K, 26, W1, 20, 1.1, 1.3)
m.move('attack', 74, K, FT, hit=26)
G = ps(at=(0, .14, -.34), hips=2, chest=4, neck=14, nape=4, head=-6, jaw=12, L=dict(yaw=-26, neck=8), R=dict(yaw=26, neck=8), tail=12)
K = {0: ST, 12: G, 24: ps(at=(0, .20, -.36), hips=2, chest=4, neck=14, nape=4, head=-6, jaw=16, L=dict(yaw=-26, neck=8), R=dict(yaw=26, neck=8), tail=14), 40: G, 52: ps(neck=-3), 64: ST}
show(K, 'fx_shield', (12, .2), (19, 1), (38, 1.03), (45, .05)); show(K, 'fx_w1', (12, .4), (20, 1.7), (38, 1.75), (45, .05))
m.move('defend', 64, K, guard=(15, 40))
# summon: the statue lies before a gate; it wakes head by head, rises, and all three call
LIE = {'f.L': {0: (0, -.42, 0, 0), 24: (0, -.42, 0, 0), 30: (0, -.2, .12, 8), 35: (0, 0, 0, 0), 66: (0, 0, 0, 0)}, 'h.L': {0: (.05, -.22, 0, 0), 26: (.05, -.22, 0, 0), 32: (0, -.1, .08, 0), 37: (0, 0, 0, 0), 66: (0, 0, 0, 0)}}
LIE['f.R'] = {k + (3 if 20 < k < 60 else 0): v for k, v in LIE['f.L'].items()}; LIE['h.R'] = {k + (3 if 20 < k < 60 else 0): (-v[0], *v[1:]) for k, v in LIE['h.L'].items()}
D_ = dict(neck=26, nape=16, head=8, jaw=-24)
low = lambda **e: ps(at=(0, .05, -.72), chest=-2, tail=-10, **{n: {**D_, **e.get(n, {})} for n in NK})
UPH = dict(neck=-2, nape=0, head=-6, jaw=-8)
CALL = ps(at=(0, .06, .0), hips=-3, chest=-5, neck=-16, nape=-12, head=-20, jaw=20)
K = {0: low(), 8: low(), 14: low(L=UPH), 20: low(L=UPH, R=UPH), 25: low(L=UPH, R=UPH, C=UPH), 38: ps(at=(0, .02, -.04), chest=2, neck=4, jaw=-8), 46: CALL, 54: CALL, 66: ST}
show(K, 'fx_w0', (3, .4), (14, 1.6), (36, 1.75), (46, 2.2), (52, .05)); show(K, 'fx_g1', (43, .3), (54, 2.4), (59, .05))
dust.go(K, 26, (0, -.2, 0), 20, 1.6, 1.6)
m.move('summon', 66, K, LIE)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=19, yaw=16, pitch=-4, zoom=1.5, shift=(-.05, .02)), ao_tint='#7a6a9a')
