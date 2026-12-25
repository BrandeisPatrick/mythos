"""Cerbaros, Three at the Gate: the hound of the underworld as a guardian statue. One great molossian body, three heads that look three ways, three bronze collars, a serpent for a tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('cerbaros', 'Cerbaros, Three at the Gate', role='medium', attribute='DARK', type='Beast', level=6, atk=2400, defense=2100, accent='#ffb52e', range='melee', reach=4.6,
          lore='One head watches the road in, one watches the road out. The third has never been seen to sleep, and nobody who asked what it was watching has walked away on either road.')
S = Stone()
# ---- the body: a deep chest between wide shoulders, a tucked waist, strong hips
S.egg((0, -.50, 1.28), (.52, .60, .62), (-10, 0, 0), k=.10)
S.egg((.20, -.80, 1.22), (.21, .24, .34), k=.09, mirror=True)
S.limb([(0, -.50, 1.42), (0, .0, 1.40), (0, .45, 1.40), (0, .88, 1.36)], [.42, .30, .235, .28], k=.12)
S.egg((.13, .80, 1.30), (.21, .33, .32), k=.09, mirror=True)
S.limb([(.24, -.42, 1.72), (.37, -.56, 1.46), (.38, -.52, 1.12)], [.17, .245, .19], k=.07, mirror=True)
# ---- legs
SH, EL, WR = A(.36, -.58, 1.42), A(.40, -.40, .98), A(.385, -.56, .40)
S.limb([SH, EL, EL * .55 + WR * .45 + A(0, -.03, 0), WR], [.18, .175, .148, .115], k=.09, mirror=True)
PF = A(.39, -.64, 0)
S.limb([WR + A(0, 0, .03), WR * .5 + PF * .5 + A(0, .03, .03), PF + A(0, .03, .12)], [.115, .108, .125], k=.07, mirror=True)
paw(S, PF, .185)
HI, KN, HO = A(.24, .78, 1.28), A(.33, .52, .84), A(.31, 1.06, .50)
S.limb([HI, (HI + KN) / 2 + A(.03, .02, 0), KN], [.27, .245, .165], k=.10, mirror=True)
S.limb([KN, KN * .55 + HO * .45 + A(0, .03, 0), HO], [.155, .115, .078], k=.06, mirror=True)
PH = A(.31, .90, 0)
S.limb([HO + A(0, .045, .03), HO, HO * .5 + PH * .5 + A(0, .03, 0), PH + A(0, .03, .10)], [.05, .092, .085, .108], k=.06, mirror=True)
paw(S, PH, .165)

# ---- three necks, three heads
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
    S.limb([root, mid, h(-.12, -.10)], [.36, .315, .25 * k / .8], k=.10, tag='neck' + n)
    e(h(0, 0), (.30, .36, .285), .06)
    S.limb([h(.18, -.02), h(.46, -.055), h(.70, -.075)], r(.235, .215, .200), k=.07 * k, tag='mz' + n)
    e(h(.845, .070), (.075, .110, .066), .025, tag='nose' + n)
    for q in (1, -1):
        e(h(.02, -.14, q * .20), (.14, .22, .19), .06)
        S.limb([h(.33, .13, q * .06), h(.27, .20, q * .16), h(.08, .13, q * .265)], r(.060, .070, .020), k=.060 * k)           # brows that meet in a frown
        e(h(.265, .065, q * .20), (.055, .075, .045), .03, cut=True)
        e(h(.60, -.12, q * .135), (.085, .20, .125), .05, tag='mz' + n)                                                          # flews
        S.limb([h(-.02, .20, q * .20), h(-.14, .38, q * .27), h(-.30, .56, q * .30)], r(.085, .10, .012), k=.035 * k, squash=(unit(f * .8 + s * q * .6), .45), tag='ear' + n)
        e(h(.912, .068, q * .060), (.022, .03, .02), .012, cut=True)
    S.limb([h(-.02, -.24), h(.30, -.37), h(.60, -.455)], r(.18, .150, .130), k=.05 * k, tag='jaw' + n)
    S.limb([h(.92, -.33), h(.60, -.275), h(.22, -.19)], r(.085, .080, .02), k=.030 * k, cut=True, squash=None)
    m.HB = getattr(m, 'HB', {})
    HEAD[n] = dict(h=h, f=f, u=u, s=s, k=k, root=root, mid=mid, o=o)


head('C', (0, -.70, 1.55), (0, -1.10, 1.80), (0, -1.50, 2.00), 0, -10, .84)
head('L', (.22, -.58, 1.62), (.60, -.82, 1.98), (.90, -1.04, 2.30), 36, -4, .76)
head('R', (-.22, -.58, 1.62), (-.60, -.82, 1.98), (-.90, -1.04, 2.30), -36, -4, .76)
# a mane of flames in bronze and gold round each neck: three heads before three dark rings
i = 0
for n, H in HEAD.items():
    h, k = H['h'], H['k']
    ax = unit(h(-.12, -.10) - H['mid']); c = H['mid'] * .55 + h(-.12, -.10) * .45
    e1 = unit(np.cross(ax, A(0, 0, 1) if abs(ax[2]) < .9 else FRONT)); e2 = np.cross(e1, ax)
    for j in range(11):
        a = 2 * pi * (j + .5) / 11; d = e1 * cos(a) + e2 * sin(a); tw = (e2 * cos(a) - e1 * sin(a)) * .07 * (-1) ** j
        S.limb([c + d * .22 + ax * .06, c + d * .335 - ax * .01, c + d * .44 + tw - ax * .13, c + d * .52 + tw * 2 - ax * .33], [.09, .115, .085, .006], k=.010, tag=f'lock{i}', res=4)
        LK.append(f'lock{i}'); i += 1
# a crest of locks down the back, from between the necks to the loins
for j, (y, z, w) in enumerate(((-.70, 1.92, 1.0), (-.46, 1.84, 1.0), (-.22, 1.755, .95), (.02, 1.70, .86), (.26, 1.665, .76), (.48, 1.65, .62))):
    x = .045 * (-1) ** j
    S.limb([(x * .3, y - .12, z - .10), (x * .6, y, z + .02), (x, y + .20 * w, z + .12 * w), (x * 1.6, y + .46 * w, z + .13 * w), (x * 1.2, y + .66 * w, z + .24 * w)], np.array([.10, .125, .105, .062, .005]) * w, k=.012, tag=f'lock{i}', res=4, squash=((1, 0, 0), .85))
    LK.append(f'lock{i}'); i += 1
# the tail: a serpent that looks over the back
TA = [A(0, 1.02, 1.42), A(0, 1.36, 1.44), A(.10, 1.66, 1.66), A(.14, 1.66, 2.00), A(.02, 1.46, 2.24), A(-.04, 1.46, 2.46)]
S.limb(TA, [.155, .125, .108, .095, .082, .085], k=.05, tag='tail', res=8)
TF = unit(A(.35, .92, .06)); TH = TA[-1] + A(0, .03, .06)
S.limb([TH - TF * .05, TH + TF * .13, TH + TF * .38], [.11, .165, .080], k=.04, squash=((0, 0, 1), .72), tag='snake')
for q in (1, -1):
    S.egg(TH + TF * .10 + A(q * .120, 0, .045), (.045, .06, .045), k=.02, tag='snake')
S.limb([TH + TF * .47 + A(0, 0, -.022), TH + TF * .24 + A(.0, 0, -.028)], [.07, .14], k=.010, cut=True, squash=((0, 0, 1), .10))

# ---------------------------------------------------------------- paint
SN = lambda *p: S.snap(p)[0]
MUS = [S.snap(spline(np.array([(x * q, y, z) for x, y, z in L]), 5)) for q in (1, -1) for L in (
    [(.40, -.18, 1.72), (.46, -.20, 1.40), (.40, -.24, 1.02)], [(.30, -.86, 1.50), (.42, -.78, 1.26), (.46, -.62, 1.06)], [(.10, -1.04, 1.20), (.12, -1.0, .98), (.22, -.85, .84)],
    [(.24, .50, 1.62), (.34, .48, 1.34), (.36, .44, 1.06)], [(.30, .04, 1.18), (.30, .12, 1.32), (.26, .22, 1.44)], [(.33, -.10, 1.14), (.34, -.03, 1.30), (.30, .08, 1.46)],
    [(.42, .86, .98), (.40, .82, .78), (.40, .90, .62)])]
SG = [SN(q * .60, -.58, 1.46) for q in (1, -1)]
SH2 = [SN(q * .5, .78, 1.30) for q in (1, -1)]


def hound(t):
    marble(t, .0, 2.4, 5, cut=.17)
    S.relief(t)
    muscle(t, MUS, .045, .55, .012)
    joint(t, (.2, -.75, 1.15), (.5, .4, .8), .70, .075, 1); joint(t, (.30, .75, 1.15), (.8, -.6, .5), .55, .065, 2); joint(t, (-.35, -.3, 1.2), (.2, 1, .3), .62, .065, 3)
    chip(t, HEAD['L']['h'](-.27, .52, -.29), .10, 4); chip(t, PF * [-1, 1, 1] + A(-.03, -.20, .08), .10, 5)
    for c, q in zip(SG, (1, -1)):
        sign(t, c, S.normal(c)[0], .165)
    for a, b, g, at, kind in ((WR, PF + A(0, 0, .1), .62, .02, 'wave'), (HO, PH + A(0, .03, .1), .50, .10, 'wave')):
        for q in (1, -1):
            turn, v, r = about(t, a * [q, 1, 1], b * [q, 1, 1], (0, -1, 0))
            frieze(t, 0, v, at, .105, kind, (turn, g), (r < .15) * 1.)
    turn, v, r = about(t, (0, .20, 1.38), (0, .60, 1.38))                        # a girdle of key pattern round the waist
    frieze(t, 0, v, .06, .17, 'key', (turn, 1.95), (t.wz > .95) * 1.)
    claws(t, PF, .185); claws(t, PH, .165)
    for n, H in HEAD.items():
        h, k = H['h'], H['k']
        q0 = (t.w - H['o']) / k
        a, b, x = q0 @ H['f'], q0 @ H['u'], q0 @ H['s']
        near = (np.abs(x) < .42) * (a > .10) * (a < 1.02) * (np.abs(b) < .6)
        dn = S.dist(t.w, 'nose' + n)
        t.paint(t.ramp(t.n[:, 2], [(-.5, B0), (.9, B2)]), t.soft(.004 - dn, .012))
        # the mouth is dark, its rim a line of bronze
        gap = np.interp(a, [.15, .22, .60, .92], [-.18, -.19, -.275, -.33])
        wide = np.interp(a, [.18, .25, .60, .92], [.0, .040, .088, .098])
        mo = t.soft((wide - np.abs(b - gap)) * k, .006) * near
        lip = t.soft((wide + .030 - np.abs(b - gap)) * k, .006) * near * (1 - mo)
        t.paint('#8a4a5c', mo).shade(.5, mo * sst(t.n @ -H['f'], -.4, .6), '#3a1a30')
        gold(t, lip, .006)
        for q in (1, -1):
            t.shade(.8, t.soft(.10 * k - np.linalg.norm(t.w - h(.275, .055, q * .215), axis=1), .03), '#8676ac')
            W_ = [[h(.33 + .10 * j, .13 - .035 * j, q * .02), h(.30 + .11 * j, .09 - .02 * j, q * .13), h(.30 + .12 * j, -.03 - .01 * j, q * .19)] for j in (1, 2, 3)]
            w = draw3(t, W_, .020, on=S)
            t.shade(.62, w, '#8676ac').raise_(-.008, w)
            t.shade(.55, sst(-(S.dist(t.w, 'ear' + n)), -.004, .004) * sst(t.n @ (H['f'] * .8 + H['s'] * q * .6), .3, .9) * (x * q > 0), '#8676ac')
    # serpent tail: scales, a gold belly
    d = S.dist(t.w, 'tail'); on = t.soft(.004 - np.minimum(d, S.dist(t.w, 'snake')), .008) * sst(t.wy, .92, 1.10) + 0
    on = np.maximum(on, t.soft(.004 - np.minimum(d, S.dist(t.w, 'snake')), .008) * (t.wz > 1.95) * (t.wy > .8))
    P_ = spline(np.array(TA), 8)
    dd, kk = ways(t, [P_])
    L = np.linalg.norm(np.diff(P_, axis=0), axis=1).sum()
    side = np.cross(np.gradient(P_, axis=0), A(1, 0, .1))
    i_ = np.clip((kk * (len(P_) - 1)).astype(int), 0, len(P_) - 1)
    T_ = np.gradient(P_, axis=0)[i_]; T_ /= np.linalg.norm(T_, axis=1, keepdims=True)
    B_ = np.cross(T_, A(1, 0, 0)); B_ /= np.linalg.norm(B_, axis=1, keepdims=True) + 1e-9
    o_ = t.w - P_[i_]
    an = np.arctan2(o_[:, 0], (o_ * B_).sum(1))
    r, s_, z = t.scales(an * .105, -kk * L, .082, 1.15, 3)
    t.paint(t.ramp(kk + .15 * z, [(0, B1), (.5, B2), (1.1, '#c98a45')]), on)
    t.shade(.8, s_ * on, B0).light(.25, sst(r, .6, .95) * on, '#ffd9a0').raise_(.009, r * on)
    be = on * sst(np.abs(an), 2.35, 2.5)
    t.paint(t.ramp((kk * L / .07) % 1, [(0, O0), (.25, O1), (1, O3)]), be)
    hairline(t, S, LK, (B0, B1, B2, B3), .042, tips=.16)


b = m.bone
b('root', (0, 0, 0), (0, 0, .4))
b('hips', (0, .85, 1.36), (0, .30, 1.40), 'root')
b('chest', (0, .30, 1.40), (0, -.60, 1.46), 'hips')
TL = m.chain('tail', TA, 'hips')
b('snake', TH - TF * .05, TH + TF * .30, TL[-1])
b('up.L', SH, EL, 'chest'); b('low.L', EL, WR, 'up.L'); b('fpaw.L', WR, PF + A(0, -.12, .08), 'low.L')
b('th.L', HI, KN, 'hips'); b('sn.L', KN, HO, 'th.L'); b('hpaw.L', HO, PH + A(0, -.10, .08), 'sn.L')
m.mirror_bones()
for n, H in HEAD.items():
    h = H['h']
    b('neck' + n, H['root'], H['mid'], 'chest'); b('nape' + n, H['mid'], h(-.15, -.06), 'neck' + n)
    b('head' + n, h(-.15, -.02), h(.80, -.02), 'nape' + n); b('jaw' + n, h(.0, -.24), h(.62, -.47), 'head' + n)
for q in '.L', '.R':
    m.leg('f' + q, 'up' + q, 'low' + q, 'fpaw' + q, (0, 1, .1)); m.leg('h' + q, 'th' + q, 'sn' + q, 'hpaw' + q, (0, -1, .1))
g = S.mesh(.0165, 25000, hound)
m.add(g, bones=[x for x in m.bones if x != 'root'], power=5)
tooth = lambda p, d, L, r: tube([p, np.asarray(p) + unit(d) * L * .55, np.asarray(p) + unit(d) * L], [r, r * .8, .002], 8, 3, sharp=180).paint('#fff0cc').use('bone')
for n, H in HEAD.items():
    h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
    for q in (1, -1):
        eye(m, h(.290, .070, q * .200), unit(f * .80 + s * q * .62 + u * .05), .064 * k, 'head' + n, up=unit(u - s * q * .75), tall=.44)
        m.add(tooth(h(.70, -.165, q * .115), -u + f * .05, .15 * k, .034 * k), 'head' + n)
        m.add(tooth(h(.63, -.365, q * .095), u + f * .10, .13 * k, .030 * k), 'jaw' + n)
    c = H['mid'] * .36 + h(-.12, -.10) * .64
    e = unit(h(-.12, -.10) - H['mid'])
    rc = .315 * .62 + .25 * k / .8 * .38
    collar(m, c - e * .1, c + e * .1, (rc + .012, rc + .012), 'nape' + n, .19, .035, up=u)
for q in (1, -1):
    eye(m, TH + TF * .22 + np.cross(TF, UP) * q * .135 + A(0, 0, .055), unit(np.cross(TF, UP) * q + TF * .5 + UP * .3), .042, 'snake', ring_=False)

m.soft = [dict(bones=TL[1:], w=.42, gain=.7, amp=5, axis=(0, 0, 1), most=24)]
NK = 'CLR'
MOOD = dict(C=4, L=-15, R=-4)                                                  # one snarls, one holds its teeth shut, one is about to call


def ps(at=(0, 0, 0), hips=0, turn=0, chest=0, neck=0, nape=0, head=0, jaw=0, yaw=0, tail=0, **each):
    """Angles in degrees, + = down; each: C=, L=, R= dict of the same for one head."""
    p = {'hips': dict(rot=(hips, 0, turn), loc=at), 'chest': (chest, 0, 0), TL[0]: (tail, 0, 0)}
    for n in NK:
        o = {**dict(jaw=MOOD[n]), **{k_: v + (MOOD[n] if k_ == 'jaw' else 0) for k_, v in each.get(n, {}).items()}}
        g_ = lambda k_, v: v + o.get(k_, 0)
        side = dict(C=0, L=1, R=-1)[n]
        p['neck' + n] = (g_('neck', neck), 0, g_('yaw', yaw) * .5); p['nape' + n] = (g_('nape', nape), 0, g_('yaw', yaw) * .3)
        p['head' + n] = (g_('head', head), 0, g_('yaw', yaw) * .4); p['jaw' + n] = (max(g_('jaw', jaw), -20), 0, 0)
    return p


STILL = ps(jaw=-12)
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
    m.finish(card=dict(clip='attack', frame=22, yaw=34, pitch=2, zoom=1.22, shift=(-.04, 0)), ao_tint='#7a6a9a')
