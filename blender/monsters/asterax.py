"""Asterax, Keeper of the Winding House: the minotaur. A wrestler's body cut from one block of marble, a great bull's head with a dark bronze mane, a kilt of straps and the double axe."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Statue('asterax', 'Asterax, Keeper of the Winding House', tris=30000, H=2.42, build=dict(BUILD['big'], wide=1.46, heads=6.9, arm=1.12, legs=.97), role='medium', attribute='EARTH', type='Beast-Warrior', level=6, atk=2500, defense=1900,
           accent='#ffb52e', range='melee', reach=4.0,
           lore='They built him a house with nine hundred corners so that he would never find the door. He found it on the first evening, looked out, did not think much of the world, and went back in to sharpen something.')
U, P, HC = m.U, m.P, m.HC
c_ = m.C                                                                    # heavier than a man: chest, shoulders, arms and thighs swell
big = .030 * smoothstep(c_.z, 108, 126) * smoothstep(c_.z, 141, 134) + .060 * np.exp(-((c_.up - .15) / .28) ** 2) * (c_.arm > -5) + .045 * np.exp(-((c_.up - .62) / .22) ** 2) * (c_.arm > 0) + .042 * np.exp(-((c_.fo - .30) / .25) ** 2) * (c_.arm > 0) + .040 * np.exp(-((c_.th - .35) / .3) ** 2) * (c_.leg > 0)
m.V = m.V + m.N * (m._spread(big[:, None], 14)[:, 0] * .62 * m.S)[:, None]
m._n = None
m.hands(left=205, right=225)
SHO = {q: P['shoulder'] * [q, 1, 1] for q in (1, -1)}
ZW = lambda z: m.M(A(0, 0, z / 100))[2]                                    # height in metres of z cm on the 164 cm person


sp_ = lambda pts, back=False: [np.array([q[0] for q in (m.spot(sx * x, z, back) for x, z in spline(np.array([(a, b_, 0) for a, b_ in pts], float), 6)[:, :2]) if q is not None]) for sx in (1, -1)]
MUS = sp_([(1.0, 116.5), (5, 114.6), (10, 116), (13.5, 121)]) + sp_([(.05, 130), (.05, 122), (.05, 114), (.05, 104)])[:1] + sp_([(.8, 111.5), (4, 111.2), (7, 112.6)]) + sp_([(.8, 106.6), (4, 106.2), (7, 107)]) \
    + sp_([(8.2, 113), (8.8, 107), (7.5, 100)]) + sp_([(12, 116), (10.5, 111), (11, 105)]) + sp_([(.05, 132), (.05, 118), (.05, 102)], True)[:1] + sp_([(3, 128), (7, 121), (12, 118), (14, 123)], True) + sp_([(2.5, 104), (5, 112), (11, 116)], True)


def body(t):
    marble(t, .1, 2.35, 3, cut=.17)
    t.shade(.35, sst(t.hollow, .05, .5), '#8676ac')
    muscle(t, MUS, .034, .50, .010)
    joint(t, SHO[-1] * [.6, 1, 1] + A(0, -.10, -.12), (.75, .3, .6), .52, .060, 1); joint(t, A(.10, .18, ZW(118)), (.5, .2, 1), .42, .055, 2); joint(t, P['knee'] * [1, 1, 1.25], (.3, .2, 1), .28, .046, 3); joint(t, SHO[1] * [1.15, 1, .86], (.1, .3, 1), .24, .046, 4)
    turn, v, r = about(t, (0, P['chest'][1], ZW(112)), (0, P['chest'][1], ZW(130)), (0, -1, 0))
    for q in (1, -1):
        sign(t, SHO[q] + A(q * .10, -.02, -.02), (q, -.25, .35), .125, depth=.22)
    # the baldric is painted: a band of key pattern from the left shoulder to the right hip
    n = unit(A(-.62, 0, .78)); c = A(0, 0, ZW(112))
    v = (t.w - c) @ n
    tr = (np.abs(t.wx) < .33 * m.S * 1.55) * (t.wz < ZW(134)) * (np.abs((t.w - SHO[-1]) @ unit(A(-.8, 0, .3))) > -1)
    s = (t.w - c) @ np.cross(n, A(0, 1, 0))
    u = np.where(t.n[:, 1] < 0, s, -s)
    on = frieze(t, u, v, .02, .125, 'key', None, TR(t))
    t.shade(.8, t.soft(.074 - np.abs(v - .02), .010) * (1 - on) * TR(t), '#8676ac')
    t.raise_(.010, on)




def TR(t):
    """1 on the trunk, 0 on arms and legs."""
    return (np.abs(t.wx) < np.interp(t.wz, [ZW(100), ZW(120), ZW(131), ZW(135)], [.40, .355, .30, .26]) * m.S * 1.06) * 1.


m.shell(lambda c: lo(c.headless, 141 - c.z, (.90 - c.sh) * 37), .004, M2, None, mat='stone', relax=0, brush=body, keep=1.25)

# ---------------------------------------------------------------- bronze: belt, greaves, bracers; a kilt of straps


def plate_(t):
    bronze(t, t.wz.min(), t.wz.max())


def greave(t):
    bronze(t, ZW(6), ZW(48))
    for q in (1, -1):
        k, a = P['knee'] * [q, 1, 1], P['ankle'] * [q, 1, 1]
        w = t.wx * q > 0
        turn, v, r = about(t, k, a, (0, -1, 0))
        L = np.linalg.norm(a - k)
        f = np.minimum(turn, 1 - turn) * 2 * pi
        frieze(t, 0, v, L * .86, .085, 'wave', (turn, .52), w)
        d, _ = ways(t, [])
        x = (turn + .5) % 1 - .5
        for z_, s_ in ((.30, .085), (.55, .065)):
            P_ = np.stack([x * .62, (v - L * z_)], 1)
            rr, an = np.hypot(*P_.T), np.arctan2(P_[:, 1], P_[:, 0])
            sp = np.abs(((rr / s_ * 1.5 - an / (2 * pi)) % 1) - .5) / 1.5 * s_
            gold(t, t.soft(.0075 - sp) * (rr < s_) * w * (f < 1.6), .006)
        gold(t, t.soft(.010 - np.abs(v - L * .06)) * w, .006)


m.shell(lambda c: lo((c.sh + .13 - .10 * smoothstep(c.y, 2, 8)) * 37, c.leg, (.95 - c.sh) * 37), .050, B2, O2, mat='metal', trim_r=.022, relax=6, brush=greave)


def bracer(t):
    bronze(t, t.wz.min(), t.wz.max())
    for q in (1, -1):
        e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
        turn, v, r = about(t, e, w_, (0, -1, 0))
        frieze(t, 0, v, np.linalg.norm(w_ - e) * .60, .095, 'laurel', (turn, .45), t.wx * q > 0)


m.shell(lambda c: lo((c.fo - .28) * 24, (.94 - c.fo) * 24, c.arm + 2), .050, B2, O2, mat='metal', trim_r=.020, relax=5, brush=bracer)
n0 = len(m.parts)
BZ = 99
m.skirt(BZ, 1.32, .56, hem=lambda a: 1 + .06 * cos(a * 8), pleats=8, deep=.045, off=.13, col=(B0, B2), trim=None, inside=B0, line=False, nb=10, thick=.045, seg=108, mat='skin')
KR = m.torso(np.array([0., pi / 2]), BZ, .05 * U)
z0 = m.torso(0., BZ)[2]


def kilt(t):
    turn, v, r = about(t, (0, KR[1][1], z0), (0, KR[1][1], z0 - 1), (0, -1, 0))
    f = cos(turn * 2 * pi * 8)
    t.paint(t.ramp(v / (1.32 * U), [(0, B0), (1, B2)])).shade(.55, sst(-f, .1, 1), '#1c2412').light(.22, sst(f, .4, 1), '#eef0b8')
    hem = (1 + .06 * f) * 1.32 * U
    gold(t, np.maximum(t.soft(v - hem + .050), t.soft(.010 - np.abs(v - hem + .085))), .007)


m.painted(n0, kilt)
n0 = len(m.parts)
m.belt(BZ, .30, .05, B2, None, thick=.05, mat='metal')


def belt(t):
    bronze(t, z0 - .06, z0 + .06)
    turn, v, r = about(t, (0, KR[1][1], z0), (0, KR[1][1], z0 + 1), (0, -1, 0))
    frieze(t, 0, v, 0, .092, 'wave', (turn, 2 * pi * .36), 1.)


m.painted(n0, belt)
g = lathe([(0, -.02), (.105, -.02), (.118, 0), (.110, .022), (.06, .034), (0, .038)], 32, 2, 180)


def buckle(t):
    bronze(t, z0 - .1, z0 + .1)
    d, bud = fan(t.x, t.y, .080, 5)
    gold(t, np.maximum(t.soft(d), t.soft(bud)), .008)


p_ = m.torso(0., BZ, .115 * U)
m.add(g.aim(p_, (0, -1, .1), UP).paint(B2).use('metal').brush(buckle), 'hips')

# ---------------------------------------------------------------- hooves, and a wide feathered fetlock over them
an = P['ankle']
FE = Stone()
FE.limb([P['knee'] * .25 + an * .75, an + A(0, .0, .02), an * [1, 1, 0] + A(0, -.03, .10)], [.080, .088, .10], k=.03)
FT_ = []
for i in range(9):
    a = 2 * pi * (i + .5) / 9
    d = A(sin(a), -cos(a), 0)
    c0 = an * [1, 1, 0] + A(0, -.02, 0)
    FE.limb([c0 + d * .060 + UP * .24, c0 + d * .125 + UP * .17, c0 + d * .175 + UP * .125, c0 + d * .200 + UP * .070], [.045, .064, .050, .006], k=.010, tag=f'lock{i}', res=4); FT_.append(f'lock{i}')


def fetlock(t):
    marble(t, 0, .5, 3, cut=0)
    hairline(t, FE, FT_, ('#8f7fb0', '#e6dcea', '#fffdf6'), .030)


m.add(FE.mesh(.0100, 1500, fetlock), 'foot.L', mirror=True)
hf = lathe([(0, .0), (.165, .0), (.182, .02), (.150, .17), (.10, .20), (0, .20)], 30, 2, 180)
hf.v[:, 1] = np.where(hf.v[:, 1] < 0, hf.v[:, 1] * 1.22, hf.v[:, 1])
hf.v[:, 1] += .045 * np.exp(-(hf.v[:, 0] / .022) ** 2) * (hf.v[:, 1] < -.05)                 # the cleft


def hoof(t):
    bronze(t, -.05, .20)
    gold(t, np.maximum(t.soft(.012 - np.abs(t.wz - .115)), t.soft(.010 - np.abs(t.x)) * (t.y < 0)), .006)


m.add(hf.move(an[0], an[1] - .03, 0).use('metal').paint(B1).surface('smooth').brush(hoof), 'foot.L', mirror=True)

# ---------------------------------------------------------------- the head
k = U * 1.30
C = HC + A(0, -.08, .12) * U
h = lambda x, y, z: C + A(x, y, z) * k
S = Stone()
r_ = lambda *r: [x * k for x in r]
S.egg(h(0, .0, .06), r_(.33, .40, .34), k=.05, tag='head')
S.egg(h(0, -.27, .13), r_(.285, .19, .29), (18, 0, 0), k=.06 * k * 2, tag='head')
S.limb([h(0, -.26, .02), h(0, -.50, -.13), h(0, -.72, -.25)], r_(.25, .195, .185), k=.10 * k, tag='head')
S.egg(h(0, -.80, -.235), r_(.205, .125, .145), (20, 0, 0), k=.05 * k, tag='head')
S.limb([h(0, -.10, -.27), h(0, -.42, -.37), h(0, -.68, -.435)], r_(.17, .135, .105), k=.045 * k, tag='head')
S.egg(h(.17, -.16, -.12), r_(.13, .24, .22), k=.07 * k, mirror=True, tag='head')
S.limb([h(.09, -.445, .10), h(.20, -.415, .185), h(.325, -.24, .16)], r_(.055, .078, .055), k=.045 * k, mirror=True, tag='head')
S.limb([h(0, -.45, .10), h(0, -.62, -.06), h(0, -.76, -.13)], r_(.085, .075, .05), k=.07 * k, tag='head')
S.egg(h(.232, -.405, .045), r_(.085, .075, .060), k=.035 * k, cut=True, mirror=True)
S.egg(h(.10, -.895, -.205), r_(.062, .07, .048), (0, 0, 25), k=.03 * k, cut=True, mirror=True)
S.limb([h(0, -.96, -.345), h(.12, -.86, -.340), h(.20, -.66, -.285), h(.235, -.50, -.21)], r_(.020, .024, .022, .010), k=.02 * k, cut=True, mirror=True)
S.limb([h(.33, .02, .10), h(.50, .03, .08), h(.70, -.03, -.01)], r_(.06, .115, .015), k=.05 * k, mirror=True, squash=((0, .55, .8), .45), tag='ear')
# the thick neck into the shoulders
S.limb([h(0, .08, -.02), h(0, .16, -.35), A(0, P['neck'][1] + .02, ZW(133)), A(0, P['chest'][1], ZW(122))], [.32 * k, .36 * k, .47 * k, .36 * k], k=.09 * k, tag='neck')
# mane: three rings of heavy locks, curls on the brow, a beard under the jaw
rs = np.random.default_rng(2)
lk = 0
for lay, (n, z1, out, L_) in enumerate(((9, -.62, .47, .52), (8, -.26, .43, .56), (7, .10, .36, .50))):
    for i in range(n):
        a = pi + (i - (n - 1) / 2) / (n - 1) * (3.9, 3.7, 2.9)[lay]
        d = A(sin(a), -cos(a), 0)
        e = d * A(1.05, 1.0, 1)
        s = A(cos(a), sin(a), 0) * .10 * (-1) ** (i + lay)
        q = [e * out * .86 + A(0, .10, z1 + .24), e * (out + .07) + A(0, .13, z1 + .06), e * (out + .13) + s + A(0, .15, z1 - .16), e * (out + .10) + s * 1.7 + A(0, .16, z1 - L_)]
        S.limb([C + x * k for x in q], r_(.12, .155, .115, .008), k=.010, tag=f'lock{lk}', squash=(d, .70), res=4); lk += 1
for i, (x, y, z, L_) in enumerate(((0, -.44, .33, .30), (.12, -.40, .35, .26), (-.12, -.40, .35, .26), (.22, -.28, .36, .20), (-.22, -.28, .36, .20), (.07, -.24, .43, .3), (-.07, -.24, .43, .3))):
    q = (1 if x > 0 else -1 if x < 0 else 0)
    S.limb([h(x * .8, y + .26, z + .06), h(x, y + .08, z + .055), h(x * 1.1 + .03 * q, y - .06, z - L_ * .4), h(x * 1.1 + .02, y - .10 + .02 * abs(i), z - L_ * .95)], r_(.055, .08, .065, .006), k=.010, tag=f'lock{lk}', res=4); lk += 1
for i, (x, y, L_) in enumerate(((0, -.44, .34), (.10, -.34, .32), (-.10, -.34, .32), (.17, -.18, .30), (-.17, -.18, .30))):
    S.limb([h(x, y, -.40), h(x * 1.1, y - .05, -.52), h(x * 1.0, y - .02, -.44 - L_)], r_(.075, .07, .005), k=.012, tag=f'lock{lk}', res=4); lk += 1
for i, (x, y0, a) in enumerate(((0, -.12, 0), (.17, -.08, .12), (-.17, -.08, -.12), (.09, .06, .05), (-.09, .06, -.05), (.24, .10, .2), (-.24, .10, -.2))):
    S.limb([h(x * .6, y0 - .05, .33), h(x, y0 + .10, .43), h(x + a * .4, y0 + .32, .34), h(x + a, y0 + .50, .02), h(x + a, y0 + .56, -.25)], r_(.07, .12, .13, .10, .01), k=.012, tag=f'lock{lk}', res=4); lk += 1
LOCKS = [f'lock{i}' for i in range(lk)]


def head(t):
    marble(t, HC[2] - 1.6 * U, HC[2] + .75 * U, 8, cut=.10)
    S.relief(t)
    joint(t, h(.12, -.35, .0), (.8, .3, -.5), .42, .042, 6)
    q = np.abs(t.wx)
    for s in (1, -1):
        t.shade(.75, t.soft(.115 * k - np.linalg.norm((t.w - h(s * .235, -.40, .045)) * [1, 1, 1.25], axis=1), .03), '#8676ac')
        t.shade(.92, t.soft(.062 * k - np.linalg.norm(t.w - h(s * .10, -.92, -.205), axis=1), .012), '#3a1206')
        mo = draw3(t, [[h(0, -.93, -.345), h(s * .12, -.87, -.340), h(s * .20, -.66, -.285), h(s * .235, -.50, -.21)]], .020, on=S)
        t.shade(.85, mo, '#4a1808')
        for a0 in (0, 1, 2):                                                     # folds over the nose
            w = draw3(t, [[h(s * .05, -.70 + .07 * a0, -.10 + .055 * a0), h(s * .12, -.64 + .07 * a0, -.13 + .06 * a0), h(s * .17, -.56 + .07 * a0, -.17 + .06 * a0)]], .012, on=S)
            t.shade(.55, w, '#8676ac').raise_(-.006, w)
    t.shade(.35, sst(t.wy, -.60 * k + C[1], -.85 * k + C[1]) * sst(-t.wz, -(C[2] + .0 * k), -(C[2] - .3 * k)), '#8676ac')
    hairline(t, S, LOCKS, ('#a3640e', O1, O2, '#ffe59a'))


n0 = len(m.parts)
hd = S.mesh(.0125, 12000, head)
hd.keep = 0
z_ = hd.v[:, 2]
hw = sst(z_, ZW(134), C[2] - .28 * k)
f_ = np.maximum(hw, sst(-(hd.v[:, 1] - C[1]), .22 * k, .40 * k))
nk = (1 - f_) * sst(z_, ZW(124), ZW(136)) * .7
hd.w = ('map', {'head': f_, 'neck': nk, 'chest': 1 - f_ - nk}, 0)
m.add(hd).keep = 0
for q, n in SIDES:
    m.bone('eye' + n, h(q * .232, -.40, .045), h(q * .232, -.40, .145), 'head')
    eye(m, h(q * .222, -.412, .052), unit(A(q * .75, -.75, -.02)), .062 * k, 'eye' + n, up=A(-q * .6, 0, 1), tall=.48)
HORN = [h(.20, .02, .24), h(.56, .05, .30), h(1.00, -.02, .36), h(1.32, -.20, .62), h(1.30, -.40, 1.04)]


def horn(t):
    z = t.z / t.z.max()
    t.paint(t.ramp(z, [(0, M0), (.3, M2), (.72, M3), (.74, O1), (1, O3)]))
    t.shade(.5, t.stripes(t.z, .055, .22, soft=.012) * sst(z, .70, .60), '#8676ac').raise_(-.006, t.stripes(t.z, .055, .22, soft=.012) * sst(z, .70, .60))
    gold(t, t.soft(z - .73, .004), .006)
    for a in (.14, .70):
        gold(t, t.soft(.018 - np.abs(t.z - a * t.z.max())), .008)


m.add(tube(HORN, r_(.145, .150, .122, .078, .004), 18, 7, sharp=180).use('stone').paint(M2).surface('smooth').brush(horn), 'head', mirror=True)
m.add(ring(.085 * k, .017 * k, 26, 10, sharp=180).aim(h(0, -.925, -.345), (0, -.25, 1) if 0 else (0, -1, .35), UP).paint(O2).use('metal'), 'head')

# ---------------------------------------------------------------- the double axe
gp, gx, gn = m.grip[-1]
gx, gn = unit(gx), unit(gn - unit(gx) * (gn @ unit(gx)))
wd = unit(np.cross(gx, gn))
m.bone('axe', gp, gp + gx * .9, 'hand.R')
W = lambda x, y, z: gp + wd * x + gn * y + gx * z                          # x across the blades, z along the shaft


def shaft(t):
    t.paint(t.ramp((t.wz * 0 + t.z / t.z.max()), [(0, B0), (1, B1)]))
    s = ((t.around() / .13 + t.z / .16) % 1)
    gold(t, t.soft(.008 - np.abs(s - .5) * .10) * (np.abs(t.z - .75) < .32), .005)
    for z in (.05, .42, 1.09, t.z.max() - .07):
        gold(t, t.soft(.020 - np.abs(t.z - z)), .007)


m.add(tube([W(0, 0, -.62), W(0, 0, .2), W(0, 0, 1.32)], [.034, .036, .034], 16, 6, sharp=180).use('bone').paint(B1).surface('smooth').brush(shaft), 'axe')
o = [(.0, .13), (.10, .115), (.22, .20), (.34, .37), (.45, .335), (.515, .18), (.535, 0), (.515, -.18), (.45, -.335), (.34, -.37), (.22, -.20), (.10, -.115), (0, -.13)]
o = o + [(-x, z) for x, z in o[::-1][1:-1]]
o = [(x * 1.32, z * 1.28) for x, z in o]
bl = plate(o, .035, .028, 6, 3, 180)


def blade(t):
    x, z = np.abs(t.x) / 1.32, t.z / 1.28
    bronze(t, t.wz.min(), t.wz.max())
    r = np.hypot((x - .02) / .53, z / .40)
    t.paint(t.ramp(x + .10 * np.abs(z), [(.05, B1), (.30, B2), (.42, B3), (.47, O2), (.56, O3)]))
    edge = t.soft(x - .438 + .55 * z * z, .003)
    t.light(.5, edge, '#fff0c8').raise_(-.006, edge)
    gold(t, t.soft(.007 - np.abs(x - .425 + .55 * z * z)), .006)
    d = t._way(x, z, np.array([(.05, .055), (.16, .07), (.27, .16), (.33, .22), (.36, .10), (.37, 0), (.36, -.10), (.33, -.22), (.27, -.16), (.16, -.07), (.05, -.055)]), False, 5)[0]
    gold(t, t.soft(.007 - d), .006)
    d, bud = fan(z, x - .270, .086, 5)                                              # a palmette that opens towards the edge
    gold(t, np.maximum(t.soft(d), t.soft(bud)), .006)


m.add(bl.aim(W(0, 0, 1.12), gx, gn).use('metal').paint(B2).surface('smooth').brush(blade), 'axe')
m.add(tube([W(0, 0, 1.0), W(0, 0, 1.12), W(0, 0, 1.24)], [.052, .066, .052], 18, 4, sharp=180).paint(O1).use('metal'), 'axe')
m.add(tube([W(0, 0, 1.30), W(0, 0, 1.37), W(0, 0, 1.50)], [.045, .055, .002], 14, 4, sharp=180).paint(O2).use('metal'), 'axe')

# ---------------------------------------------------------------- moves
H = lambda x, y, z: A(x * U, y * U, z * m.H)
QL = A(0, 0, -1)


def axe(p, at, along, palm=(1, 0, 0), left=None, pole=None, lp=None):
    """The right hand holds the shaft at `at`; left: how far up the shaft (metres) the left hand grips, or a place for the fist."""
    al = unit(along)
    m.hold(p, -1, at, al, palm, pole)
    if np.isscalar(left):
        m.hold(p, 1, A(*at) + al * left, al, tuple(-np.asarray(palm, float)), lp or (.9, .3, -.6))
    elif left is not None:
        m.place(p, 'arm.L', left, lp or (.9, .6, -.5))
    return p


def nod(p, h_=0, y=0, n=0):
    a = p.get('head', (0, 0, 0)); a = a['rot'] if isinstance(a, dict) else a
    p['head'] = (a[0] + h_, a[1], a[2] + y)
    b_ = p.get('neck', (0, 0, 0)); p['neck'] = (b_[0] + n, b_[1], b_[2])
    return p


def ready(b=0.):
    p = nod(m.fight(1, .34 - .02 * b, .95, 22, 16), 12 + b, 0, 8)              # head lowered as before a charge
    return axe(p, H(-1.75, -.95, .42 + .004 * b), (-.16, -.12, 1), (.62, -.78, 0), H(1.55, -1.15, .43 + .006 * b), (-.9, .5, -.5), (.95, .4, -.4))


READY = ready()
m.stance(READY)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0)
rings_fx(m, ['fx_g0'], 1.0, 'ring')
fxb(m, 'fx_arc', (0, -1.7, 1.7))
m.add(sweep_arc(1.75, -20, 128, .62).rot(0, 0, 0).rot(0, 90, 0).move(0, -1.3, 1.45), 'fx_arc')
fxb(m, 'fx_shield', (0, -1.25, 1.35), (0, -1, 0))
m.add((wreath(1.15, 26, .22, .8) + disc_ring(1.05, .98, 48, GF[1], GF[2], .30, .05)).aim((0, -1.25, 1.35), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 12, .07, 5)
m.play('idle', 90, {0: READY, 45: ready(1.)}, {28: {}, 30: {'eye.L': dict(scale=(1, 1, .15)), 'eye.R': dict(scale=(1, 1, .15))}, 27: {'eye.L': dict(scale=1), 'eye.R': dict(scale=1)}, 34: {'eye.L': dict(scale=1), 'eye.R': dict(scale=1)}}, loop=True, step=3)
AT = A(0, -3.25, 0)
UP_ = nod(m.fight(1, .10, 1.0, 20, -12, (0, .2)), 6)
axe(UP_, H(-.30, .30, 1.06), (.05, .75, .55), (1, 0, 0), -.40, (-1, .1, .2), (1, .1, .2))
LEAP = nod(m.fight(1, .20, 1.15, 8, 6, (0, -2.2)), 0)
axe(LEAP, H(-.15, -2.75, 1.08), (0, .25, .95), (1, 0, 0), -.40, (-1, .1, .1), (1, .1, .1))
HIT = nod(m.fight(1, .85, 1.25, -8, 34, (0, -3.0)), -14)
axe(HIT, H(-.10, -5.3, .36), (0, -.92, -.40), (1, 0, 0), -.40, (-1, .3, -.2), (1, .3, -.2))
DOWN = nod(m.fight(1, .95, 1.25, -10, 38, (0, -3.0)), -10)
axe(DOWN, H(-.10, -5.2, .30), (0, -.92, -.36), (1, 0, 0), -.40, (-1, .3, -.2), (1, .3, -.2))
BACK = nod(m.fight(1, .15, 1.0, 10, 4, (0, -1.2)), 4)
axe(BACK, H(-1.2, -2.6, .50), (-.10, -.45, .9), (1, .1, 0), -.32, (-.9, .3, -.6))
K = {}
show(K, 'fx_arc', (21, .5, (0, -.9, .1)), (25, 1, (0, -1.0, 0)), (29, 1.08, (0, -1.0, -.1)), (34, .3, (0, -1.0, -.2)))
show(K, 'fx_w0', (26, .2, tuple(AT)), (32, 1.15, tuple(AT)), (43, 1.35, tuple(AT)), (49, .05, tuple(AT)))
show(K, 'fx_g0', (26, .2, tuple(AT)), (34, 1.8, tuple(AT)), (40, .05, tuple(AT)))
dust.go(K, 26, AT, 18, 1.0, 1.3)
m.play('attack', 70, {12: UP_, 20: LEAP, 26: HIT, 32: DOWN, 42: DOWN, 56: BACK}, K, hit=26)
G = nod(m.fight(1, .55, 1.15, 25, 4), 10)
axe(G, H(-.95, -1.35, .60), (.86, -.25, .32), (0, -.3, -1), .72, (-.9, .2, -.6), (.9, .2, -.6))
G2 = nod(m.fight(1, .62, 1.15, 25, 2, (0, .12)), 14)
axe(G2, H(-.95, -1.25, .60), (.86, -.25, .32), (0, -.3, -1), .72, (-.9, .2, -.6), (.9, .2, -.6))
K = {}
show(K, 'fx_shield', (12, .2), (18, 1), (37, 1.03), (44, .05)); show(K, 'fx_w1', (12, .3), (20, 1.15), (37, 1.2), (44, .05))
m.play('defend', 62, {11: G, 22: G2, 38: G}, K, guard=(15, 39))
# summon: he kneels in a ring of laurel, his weight on the axe; he rises, tosses his horns, and strikes the shaft on the ground
def kneel(low, bow):
    p = nod(m.fight(1, low, .85, 5, 18), bow, 0, 14)
    return axe(p, H(-.95, -1.35, .30 + .12 * (1 - low)), (.0, -.05, 1), (1, .1, 0), H(.75, -1.35, .36), (-.9, .4, -.5))
KN = kneel(.98, 24)
RISE = nod(m.stand(1, 0, 1.55, 6), -24, 0, -8)
RISE['chest'] = (-8, 3, 4)
axe(RISE, H(-1.72, -1.0, .52), (-.10, -.10, 1), (1, .1, 0), H(1.75, -.35, .47), (-.9, .4, -.7))
LOW = ready(); LOW = nod(LOW, 14)
K = {}
show(K, 'fx_w0', (2, .3), (12, 1.0), (30, 1.15), (40, 1.4), (45, .05))
show(K, 'fx_g0', (42, .2, (-.62, -.4, 0)), (50, 1.1, (-.62, -.4, 0)), (55, .05, (-.62, -.4, 0)))
dust.go(K, 14, (0, -.1, 0), 20, 1.0, 1.5)
m.play('summon', 60, {0: KN, 12: KN, 28: RISE, 36: RISE, 44: LOW, 60: READY}, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=0, zoom=1.15), ao_tint='#7a6a9a')
