"""Pretzelot, Knight of the Salted Knot: a lean, proud knight sealed in poured pink sugar glaze over ivory plate. A closed helmet with a crest of
turned cream swept back like a wave, baked and salted pretzel knots on his shoulders, a tall wafer shield and a twisted candy lance.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('pretzelot', 'Pretzelot, Knight of the Salted Knot', H=1.95, build='m', skin='#ffe3d2', deck='Candy', role='small', attribute='EARTH', type='Warrior',
          level=4, atk=1700, defense=1300, accent='#ff8fc0', range='melee', reach=2.9,
          lore='He swore his oath over an oven that has not gone cold in three hundred years. Each grain of salt on his shoulders is a duel he did not lose.')
U = m.U
P0, P1, P2, P3 = '#c4528a', '#ff8cbc', '#ffb4d5', '#ffdcea'            # sugar glaze, dark to light
IV, IV2 = '#fff6ea', '#e6c9b8'
B0, B1, B2 = '#6e2f0e', '#c06f24', '#f2b662'                            # baked crust
K0, K1, K2 = '#2c0d1a', '#5e1f38', '#a34a6c'                            # dark chocolate lacquer, the plate under the glaze
W0, W1, W2 = '#a9672a', '#dc9c4c', '#f8d593'                            # wafer
RED, INK, AMB = '#ff2f6a', '#2a1019', '#ffc65a'
glz = lambda c0=P0, c1=P1, c2=P2: [(0, c0), (.5, c1), (1, c2)]


# ---------------------------------------------------------------- pieces of the bakery
def whip(P, r, lobes=5, turns=2.2, amp=.115, c0='#e9b9bf', c1='#fffaf2'):
    """Cream turned by a star nozzle along P: ridges wind round it and run out in a soft tip."""
    P = np.asarray(P, float)
    n, k = len(P), lobes * 3
    r = np.broadcast_to(np.asarray(r, float), n)
    T, S, N = frame_along(P, unit(np.cross(P[-1] - P[0], P[n // 2] - P[0])) if n > 2 else UP)
    a = np.arange(k) * 2 * pi / k
    w = .5 + .5 * cos(lobes * a)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    R = []
    for i in range(n):
        b = a + 2 * pi * turns * d[i]
        q = r[i] * (1 - amp + 2 * amp * w)
        R.append(P[i] + np.outer(q * cos(b), S[i]) + np.outer(q * sin(b), N[i]))
    g = rings(R, True)
    g.col[:, :3] = mix(c0, c1, smoothstep(np.concatenate([np.tile(w, n), [1, 1]]), .0, .75))
    return g.use('bone')


KNOT = np.array([(-.46, -.66), (-.20, -.30), (.10, .04), (.46, .40), (.84, .30), (.93, -.14), (.56, -.62), (0, -.80), (-.56, -.62), (-.93, -.14), (-.84, .30), (-.46, .40),
                 (-.10, .04), (.20, -.30), (.46, -.66)]) + (0, .16)


def pretzel(R=1.0, r=.17, dome=.0, salt=True, cols=(B0, B1, B2), mat='bone', sides=12):
    """A pretzel looking along +Z, up is +Y. dome: how far its edge bends back over a round shoulder. -> [parts]"""
    q = spline(KNOT, 4 if R > .4 * U else 3)
    n = len(q)
    t = np.linspace(0, 1, n)
    z = .13 * (np.exp(-((t - .125) / .05) ** 2) - np.exp(-((t - .875) / .05) ** 2)) / .17 * r * 1.0      # over and under where it crosses
    z = z + r * 1.35 * (smoothstep(t, .07, 0) + smoothstep(t, .93, 1))                                 # both ends lie on the bow
    P = np.column_stack([q, z - dome * (q ** 2).sum(1)]) * R
    rr = r * R * (.80 + .32 * np.exp(-((t - .5) / .22) ** 2)) * np.where((t < .02) | (t > .98), .9, 1)
    g = tube(P, rr, sides, 1, sharp=180)
    v = np.concatenate([np.repeat(P[:, 2], sides)]) if False else None
    kd = np.array([np.argmin(((P - x) ** 2).sum(1)) for x in g.v])
    h = (g.v[:, 2] - P[kd, 2]) / (rr[kd] + 1e-9)
    g.col[:, :3] = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], np.clip(.5 + .5 * h, 0, 1))
    out = [g.use(mat)]
    if salt:
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for k, i in enumerate(range(5, n - 5, 3)):
            s_ = unit(np.cross(T[i], UP))
            d = unit(UP + s_ * (.42 if k % 2 else -.42))
            c = block((.095 * R,) * 3, 1, .022 * R, 1, sharp=180).rot(20 * k, 31 * k, 47 * k).move(*(P[i] + d * rr[i] * 1.02))
            out.append(c.paint('#ffffff').use('bone'))
    return out


def drops(a, n, seed=0):
    """Hem of poured glaze: 0..1, round drops of three lengths, n round the body."""
    x = a / (2 * pi) * n
    k = np.floor(x + .5)
    L = np.array([1.0, .45, .75, .55])[(k + seed).astype(int) % 4]
    return L * (.5 + .5 * cos(2 * pi * (x - k))) ** .8


ang = lambda c: np.arctan2(c.x, -c.y)

# ---------------------------------------------------------------- the man
m.hands(left=135, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK)
F = m.helm((P0, P1, P2), eye=AMB, slant=.50, brow_=(IV2, IV), crest=False, gem=None, keel=.075, muzzle=.075)
m.HAIRC = (IV, IV, IV)
H_ = lambda *q: np.array([m.HC + A(*x) * U for x in q])
# the crest: one great wave of cream from the brow over the crown, two smaller ones beside it
q = spline(H_((0, -.24, .44), (0, -.12, .66), (0, .12, .80), (0, .46, .80), (0, .78, .62), (0, 1.02, .30), (0, 1.10, -.06), (0, 1.00, -.30), (0, .86, -.34)), 11)
t = np.linspace(0, 1, len(q))
m.add(whip(q, U * .185 * np.minimum(1, .45 + 2.2 * t) * np.maximum(1 - t ** 2.6, .03), 6, 2.6), 'head')
for s_ in (1, -1):
    for k, (x, z0, L, r) in enumerate(((.25, .30, .92, .100), (.41, .10, .80, .088))):
        q = spline(H_((s_ * (x - .02), -.10 + .06 * k, z0 + .02), (s_ * (x + .08), .08, z0 + .15), (s_ * (x + .10), .30, z0 + .18), (s_ * (x + .10), .30 + L * .45, z0 + .02), (s_ * (x + .14), .34 + L * .72, z0 - .26), (s_ * (x + .20), .30 + L * .74, z0 - .42)), 7)
        t = np.linspace(0, 1, len(q))
        m.add(whip(q, U * r * np.minimum(1, .5 + 2 * t) * np.maximum(1 - t ** 2.4, .03), 5, 2.0), 'head')
    # a salted knot on each temple
    o, d = m.HC + A(s_ * .455, -.03, -.04) * U, unit(A(s_, -.25, .05))
    m.add(lathe([(0, -.05 * U), (.20 * U, -.05 * U), (.225 * U, 0), (.20 * U, .035 * U), (0, .045 * U)], 36, 2, 180).aim(o, d, UP).paint(GOLD).use('metal'), 'head')
    for g in pretzel(.185 * U, .19, .1, False, ('#7a3a10', GOLD, '#ffe9a8'), 'metal', 10):
        m.add(g.aim(o + d * .065 * U, d, UP), 'head')
a_ = F.spot(0, 157.4)
m.jewel((a_[0] + a_[1] * .070 * U, a_[1], None), .062, RED, GOLD, 0, 1.4, 'head')
m.gorget((P0, P2), 2, high=140.6, point=3.4)

# ---- arms and legs
m.shell(lambda c: lo((c.up - .30) * 29, (.86 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp(glz(), 1 - c.up), GOLD, mat='bone')
m.shell(lambda c: lo((c.th - .16) * 40 + 4 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)) - 4, (.84 - c.th) * 40, c.leg + 3), .030, lambda c: ramp([(0, K2), (1, K0)], c.th), GOLD, mat='bone')
m.shell(lambda c: lo((.52 - c.th) * 40 + 9 * drops(np.arctan2(c.x * c.q - 8.5, -c.y), 6), (c.th - .10) * 40, c.leg + 3), .048, lambda c: ramp(glz(), 1 - c.th * 1.4), GOLD, mat='gem', trim_r=.008)
# ---- breastplate: ivory plate, and pink glaze poured over it from the shoulders
bust = lambda c: 131.0 - c.z - .16 * np.maximum(c.ax - 9, 0) ** 1.3
m.shell(lambda c: lo(c.z - 101 + .55 * np.maximum(9 - c.ax, 0) * (c.y < 0) * .5, bust(c), c.trunk + 1), .022, lambda c: ramp([(0, K0), (.5, K1), (1, K2)], (c.z - 98) / 26), GOLD, mat='bone')
pour = lambda c: c.z - 119.5 + 9.5 * drops(ang(c), 9, 2)
m.shell(lambda c: lo(bust(c) - 1.5, pour(c), c.trunk + 1), .050, lambda c: ramp(glz(), (c.z - 108) / 22), GOLD, mat='gem', trim_r=.010, relax=8)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (97.0 + 4.4 * k) + .20 * np.maximum(9 - c.ax, 0) * (c.y < 2), (102.8 + 4.4 * k) - c.z - .20 * np.maximum(9 - c.ax, 0) * (c.y < 2), c.trunk + 2), .038 + .006 * k,
            lambda c: ramp([(0, K0), (1, K1)], .5 - c.y / 30), GOLD, mat='bone', trim_r=.007, relax=6)
o, nn, w = m.spot(0, 121.0)
for g in pretzel(.30 * U, .17, .12, False, ('#8a4712', GOLD, '#fff0b8'), 'metal', 10):
    m.stick(g.move(0, 0, .085 * U), (o, nn, w))
m.jewel((o + nn * .075 * U - A(0, 0, .055) * U, nn, w), .050, RED, GOLD, 0)
m.scroll(8.6, 121.5, 2.3, -50, 1.2, 1, mirror=True, off=.066, r=.0085)
m.draw([(1.6, 104.5), (5.5, 106.0), (9.0, 104.0), (11.5, 106.5)], mirror=True, off=.034, r=.0075)
# ---- vambraces and greaves: ivory with glaze running down from elbow and knee
m.shell(lambda c: lo((c.fo - .20) * 24, (1.02 - c.fo) * 24, c.arm), .026, lambda c: ramp([(0, K2), (.6, K1), (1, K0)], c.fo), GOLD, mat='bone', double=True, lift=lambda c: .035 * smoothstep(c.fo, .62, .25))
m.shell(lambda c: lo((c.fo - .14) * 24, (.42 - c.fo) * 24 + 7 * drops(np.arctan2(c.x * c.q - 40, -c.y), 5), c.arm), .062, lambda c: ramp(glz(), 1 - c.fo * 1.3), GOLD, mat='gem', trim_r=.008, lift=lambda c: .035 * smoothstep(c.fo, .62, .25))
m.shoes(K1, INK, shaft=.20)
m.shell(lambda c: lo((c.sh - .05) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.94 - c.sh) * 37, c.leg), .044, lambda c: ramp([(0, K2), (.6, K1), (1, K0)], c.sh), GOLD, mat='bone')
m.shell(lambda c: lo((c.sh - .03) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.32 - c.sh) * 37 + 10 * drops(np.arctan2(c.x * c.q - 8.5, -c.y), 5, 0), c.leg), .068, lambda c: ramp(glz(), 1 - c.sh * 1.5), GOLD, mat='gem', trim_r=.009)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.06]), np.array([0.]), np.array([.10 * U]))[0]
    m.add(lathe([(0, -.05 * U), (.15 * U, -.05 * U), (.175 * U, 0), (.13 * U, .06 * U), (0, .085 * U)], 32, 3, 180).scale(1, 1.2, 1).aim(o, unit(FRONT + UP * .1), UP).grad(P1, P2).use('gem'), 'shin' + n_)
    m.jewel((o + FRONT * .075 * U, unit(FRONT + UP * .1), None), .050, AMB, bone='shin' + n_)
    o = m.P['elbow'] * [q_, 1, 1] + A(q_ * .04, .11, 0) * U
    d = unit(A(q_ * .35, 1, .1))
    m.add(lathe([(0, -.06 * U), (.13 * U, -.06 * U), (.16 * U, 0), (.11 * U, .07 * U), (0, .10 * U)], 28, 3, 180).aim(o, d, UP).paint(P1).use('gem'), 'fore' + n_)

# ---- shoulders: glazed domes that carry the salted knots
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    m.pauldron(q_, .47, (P0, P2), 2)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .02, 0, -.10) * U
    e = unit(A(q_ * .62, -.10, .80))
    for g in pretzel(.50 * U, .185, .34, True):
        m.add(g.move(0, 0, .50 * U).aim(c, e, unit(A(q_ * -.6, .0, .8))), 'upper' + n_)

# ---- coat tails, tabard, cape
hem = lambda a: (.80 + .22 * float(smoothstep(abs(a), 1.0, 2.2)))
m.skirt(100.5, 2.55, .85, gap=1.5, pleats=8, col=(P0, P1), inside=K1, off=.075, deep=.05, nb=12, seg=88, hem=hem)


def applique(bones, at, R, r=.012, back=False, off=.012):
    """A raised golden knot on cloth: laid on the part that hangs on `bones`, with that part's own weights."""
    from mathutils.bvhtree import BVHTree
    g = next(x for x in m.parts if x.w[0] == 'map' and bones in x.w[1] and x.mat == 'cloth')
    tr = BVHTree.FromPolygons([tuple(v) for v in g.v], g.f)
    y = 1 if back else -1
    q = spline(KNOT, 6)
    P, N, I = [], [], []
    for a, b in q:
        h, n, i, _ = tr.ray_cast(Vector((at[0] + a * R, y * 4, at[1] + b * R)), Vector((0, -y, 0)))
        n = np.array(n); n = n if n[1] * y > 0 else -n
        P.append(np.array(h) + n * off * U); N.append(n); I.append(int(min(g.f[i], key=lambda k: np.linalg.norm(g.v[k] - np.array(h)))))
    P, N = np.array(P), np.array(N)
    for w, h_, c in ((r * 2.2, 0, K1), (r, .016, GOLD)):
        c_ = cord(P + N * h_ * U, N, w * U, (.25 if c != GOLD else .8), False, None, c, 6)
        I_ = np.concatenate([np.repeat(I, 6), [I[0], I[-1]]])
        c_.w = ('map', {b: np.asarray(v)[I_] for b, v in g.w[1].items()}, 0)
        m.add(c_.use('metal' if c == GOLD else 'gem'))


m.panel(0, 99.5, 2.05, .66, (K0, K1), inside=K0, off=.13, tip=.55)
pz = m.torso(np.zeros(1), 99.5, np.zeros(1))[0][2]
applique('pn1x0', (0, pz - 1.32 * U), .20 * U, .014)
m.cape((P0, P1), 4.35, 1.05, 1.0, 5, GOLD, 131, inside=K1, hem=lambda u: 1 - .08 * abs(sin(u * pi * 2.5)), off=.24)
applique('capeM2', (0, m.H - 3.3 * U), .55 * U, .026, True, .016)
for i, aa in enumerate((-1.0, 1.0, -1.72, 1.72, -2.44, 2.44)):            # tassets: glazed plates over the hips
    o = m.torso(np.array([aa]), 101.0, np.array([.12 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    g = petal(o, -UP + r_ * .42, r_, .66 * U, .50 * U, 6, bud(13, .12, .80, .55), .030 * U, -.22, 24, 16, .008)
    m.add(tone(g, [(0, P0), (.5, P1), (1, P2)], P0, GOLD, .09).use('gem'), b)
    m.jewel((o - UP * .12 * U + r_ * .070 * U, unit(r_ + UP * .3), None), .036, AMB, bone=b)
m.belt(100.8, .10, .072, '#5a2413', tilt=0, thick=.032)
o = m.torso(np.zeros(1), 100.8, np.array([.135 * U]))[0]
m.add(lathe([(0, -.03 * U), (.185 * U, -.03 * U), (.205 * U, 0), (.18 * U, .03 * U), (0, .035 * U)], 36, 2, 180).aim(o, FRONT, UP).paint(P1).use('gem'), 'hips')
for g in pretzel(.165 * U, .19, .06, False, ('#8a4712', GOLD, '#fff0b8'), 'metal', 10):
    m.add(g.aim(o + FRONT * .055 * U, FRONT, UP), 'hips')

# ---------------------------------------------------------------- the lance: twisted candy
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
m.bone('lance', B(0, 0, .2), B(0, 0, 3.4), 'hand.R')
LT = 3.75


def candy(z, r, turns, lobes=3, per=8, cols=None):
    """A stick of twisted candy: stripes follow the mesh, so that their borders are clean."""
    k = lobes * per
    a = np.arange(k) * 2 * pi / k
    c = [rgb(x) for x in ([P0, P1, P1, P1, IV, '#ffffff', '#ffffff', IV] if cols is None else cols)] * lobes
    R, C = [], []
    for zz, rr in zip(z, r):
        b = a + 2 * pi * turns * (zz - z[0]) / (z[-1] - z[0])
        q = rr * (1 + .075 * cos(lobes * a - 1.0))
        R.append(np.array([B(q[i] * cos(b[i]), q[i] * sin(b[i]), zz) for i in range(k)])); C += c
    g = rings(R, True)
    g.col[:, :3] = np.array(C + [c[4], c[4]])
    return g.use('gem')


z = np.linspace(.30, LT, 40)
r = .118 * (1 - ((z - .30) / (LT - .30)) ** 1.5 * .72)
r[-4:] = r[-5] * np.array([.94, .78, .52, .18])
m.add(candy(z, r, 5.0), 'lance')
for zz, rr in ((.62, .135), (1.60, .122), (2.62, .100)):
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    m.add(cord(np.array([B(rr * cos(x), rr * sin(x), zz) for x in t]), np.array([sd_ * cos(x) + pn * sin(x) for x in t]), .024 * U, .8, True, None, GOLD), 'lance')
m.add(tube([B(0, 0, -.62), B(0, 0, -.2), B(0, 0, .3)], .046 * U, 14, 3, sharp=180).paint('#5a2413').use('skin'), 'hand.R')
bell = lathe([(.05, .40), (.09, .37), (.20, .30), (.32, .17), (.385, .03), (.40, -.03), (.375, -.045), (.35, .0), (.29, .13), (.18, .24), (.05, .28)], 36, 2, 180).scale(U)
bell.grad(P0, P2, 'z', -.04 * U, .36 * U)
m.add(bell.aim(B(0, 0, .16), ax, pn).use('gem'), 'hand.R')
t = np.linspace(0, 2 * pi, 48, endpoint=False)
for rr, zz, th in ((.395, .125, .017), (.335, .30, .008), (.20, .455, .012)):
    m.add(cord(np.array([B(rr * cos(x), rr * sin(x), zz) for x in t]), np.array([sd_ * cos(x) + pn * sin(x) for x in t]), th * U, 1, True, None, GOLD), 'hand.R')
for g in pretzel(.15 * U, .2, 0, False, ('#8a4712', GOLD, '#fff0b8'), 'metal', 10):
    m.add(g.aim(B(0, 0, -.74), pn, -ax), 'hand.R')

# ---------------------------------------------------------------- the wafer shield on his left forearm
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0))); SN = SN if SN[0] > 0 else -SN
SC = fe + (fw - fe) * .62 + SN * .21 * U
su = -fd
sd = np.cross(su, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'fore.L')
SW, SH = .74, 1.42                                                       # half width, half height in heads


def rim(n=80):
    """Outline of the shield: broad shoulders, a round point."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    x, y = sin(a), cos(a)
    w = np.where(y > 0, np.sign(x) * np.abs(x) ** .55, x * (1 - .0 * y))
    return np.stack([w * SW, np.where(y > 0, np.sign(y) * np.abs(y) ** .75 * SH * .62, y * SH) + .18], 1)


bow_ = lambda x, y: -.34 * x ** 2 - .05 * (y - .1) ** 2
place_ = lambda x, y, h: SC + (sd * np.asarray(x)[..., None] + su * np.asarray(y)[..., None] + SN * (np.asarray(h) + bow_(np.asarray(x), np.asarray(y)))[..., None]) * U
O_ = rim()


def slab_(O, h0, h1, ks=(1, 1.0, .97, .75, .5, .25), dome=.0):
    c = O.mean(0)
    R = [place_(*(c + (O - c) * .97).T, np.full(len(O), h0)), place_(*O.T, np.full(len(O), h0 + .02)), place_(*O.T, np.full(len(O), h1 - .02))]
    R += [place_(*(c + (O - c) * k).T, np.full(len(O), h1 + dome * (1 - k * k))) for k in ks[2:]]
    R += [place_(np.array([c[0]]), np.array([c[1]]), np.array([h1 + dome]))]
    R = [place_(np.array([c[0]]), np.array([c[1]]), np.array([h0]))] + [place_(*(c + (O - c) * k).T, np.full(len(O), h0)) for k in (.5,)] + R
    g = rings(R)
    q = (g.v - SC) @ SN
    return g


g = slab_(O_, -.035, .040).paint(W1)
g.col[:, :3] = ramp([(0, W0), (1, W1)], ((g.v - SC) @ su / U + 1.3) / 2.4)
m.add(g.use('bone'), 'shield')
inside = lambda x, y: np.min(np.linalg.norm(O_ - [x, y], axis=1)) > .055 and (lambda s_: s_)(sum(((O_[i][1] > y) != (O_[i - 1][1] > y)) and (x < (O_[i - 1][0] - O_[i][0]) * (y - O_[i][1]) / (O_[i - 1][1] - O_[i][1] + 1e-12) + O_[i][0]) for i in range(len(O_))) % 2 == 1)
for dr in (1, -1):                                                       # the waffle grid: even diagonal ribs
    for k in range(-8, 9):
        L = [(x, dr * x * 1.0 + k * .27 + .13) for x in np.linspace(-SW, SW, 50)]
        L = np.array([p for p in L if inside(*p)])
        if len(L) > 7:
            L = L[np.linspace(0, len(L) - 1, 6).astype(int)]
            pt = place_(L[:, 0], L[:, 1], np.full(6, .046 + .004 * dr))
            m.add(cord(pt, np.tile(SN, (6, 1)), .034 * U, .8, False, None, W2, 6, 'bone'), 'shield')
# glaze poured over its upper third
n = 60
x = np.linspace(-1, 1, n)
x = SW * .985 * sin(x * pi / 2 * .985)
up_ = O_[O_[:, 1] > .18 - 1e-9]; up_ = up_[np.argsort(up_[:, 0])]
top = np.stack([x, np.interp(x, up_[:, 0], up_[:, 1])], 1)
low = .30 - .62 * drops((top[:, 0] / SW * .5 + .5) * 2 * pi, 5, 2) * (1 - .35 * np.abs(top[:, 0] / SW) ** 2)
rows = []
for k, h in ((0, .02), (0, .075), (.04, .098), (.3, .110), (.6, .112), (.85, .114), (.95, .108), (1.0, .080), (1.0, .03)):
    y = top[:, 1] + (np.minimum(low, top[:, 1] - .02) - top[:, 1]) * k
    rows.append(place_(top[:, 0] * (.985 if k else 1), y, np.full(n, h)))
v = np.array(rows)
f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n - 1)]
g = Geo(v.reshape(-1, 3), f, sharp=180)
if (g.normals() @ SN).sum() < 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = ramp(glz(), ((g.v - SC) @ su / U + .3) / 1.3)
m.add(g.use('gem'), 'shield')
P = place_(O_[:, 0], O_[:, 1], np.full(len(O_), .02))
m.add(cord(P, P - SC, .062 * U, 1, True, None, GOLD, 8), 'shield')
m.add(cord(place_(O_[:, 0] * .90, (O_[:, 1] - .18) * .93 + .18, np.full(len(O_), .118)), np.tile(SN, (len(O_), 1)), .012 * U, 1, True, None, GOLD, 6), 'shield')
c = place_(np.array(0.), np.array(-.10), np.array(.13))
m.add(lathe([(0, -.08 * U), (.37 * U, -.08 * U), (.40 * U, -.01 * U), (.35 * U, .05 * U), (.18 * U, .075 * U), (0, .08 * U)], 44, 2, 180).aim(c, SN, su).grad(P0, P2, tuple(su)).use('gem'), 'shield')
m.add(cord(np.array([c + (sd * cos(a) + su * sin(a)) * .395 * U for a in t]), np.tile(SN, (48, 1)), .020 * U, 1, True, None, GOLD, 8), 'shield')
for g in pretzel(.33 * U, .19, .05, True):
    m.add(g.aim(c + SN * .12 * U, SN, su), 'shield')
for y in (-.30, .30):                                                     # straps
    o = SC + su * y * .5 * U - SN * .16 * U
    m.add(ring(.155 * U, .03 * U, 24, 8).scale(1, 1, 1.6).aim(o, fd, SN).paint('#5a2413').use('skin'), 'fore.L')

# ---------------------------------------------------------------- posture
def arms(p, tip, lance, palm, shield, spole=(1, .5, -.5), pole=(-.8, .6, -.7)):
    m.hold(p, -1, lance, tip, palm, pole)
    if shield is not None:
        m.place(p, 'arm.L', np.asarray(shield, float), spole)
    return p


k_ = m.H / 2.5
S_ = lambda *p: A(*p) * k_
READY = arms(m.stand(1, -8, 1.10, 4), (-.10, -.16, 1), S_(-.62, -.36, 1.10), (.9, -.3, 0), S_(.50, -.22, 1.16))
BR = arms(m.stand(1, -5, 1.10, 9), (-.13, -.20, 1), S_(-.63, -.37, 1.125), (.9, -.3, 0), S_(.51, -.23, 1.185))
BR['hips']['loc'] = (.11 * U, 0, -.018 * U); BR['chest'] = (-1.5, 5, 6); BR['head'] = (-5, -2, 5)


# ---------------------------------------------------------------- effects
for q_ in (READY, BR):                                                   # chin up: he looks down on everybody
    q_['head'] = tuple(A(*q_['head']) + A(-7, 0, 0))
m.stance(READY)


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


ATT, HIT = 66, 34
f1 = lambda deep, wide, turn, lean, y: m.fight(-1, deep, wide, turn, lean, (0, y))
SHB = lambda y: S_(.50, -.35, 1.62) + A(0, y * U, 0)
COIL = arms(f1(.45, .80, 48, 2, .55), (.10, -1, .06), S_(-.46, .42, 1.50), (.2, 0, -1), S_(.26, -.55, 1.60), (.9, .2, -.6), (-1, .7, -.1))
T1 = arms(f1(.55, 1.20, 52, 10, -.55), (.06, -1, .06), S_(-.16, -1.02, 1.62), (.2, 0, -1), S_(.62, .12, 1.45) + A(0, -.55 * U, 0), (.7, .5, -.4), (-.8, .3, -.6))
C1 = arms(f1(.45, .85, 44, 5, -.75), (.12, -1, -.02), S_(-.44, -.10, 1.55), (.2, 0, -1), S_(.44, -.70, 1.55), (.9, .2, -.6), (-1, .6, -.2))
T2 = arms(f1(.70, 1.25, 54, 13, -1.75), (.06, -1, -.10), S_(-.12, -1.50, 1.42), (.2, 0, -1), S_(.62, -.25, 1.38), (.7, .5, -.4), (-.8, .3, -.6))
C2 = arms(f1(.75, .75, 40, 8, -2.0), (.08, -1, .03), S_(-.44, -.45, 1.36), (.2, 0, -1), S_(.42, -1.05, 1.42), (.9, .2, -.6), (-1, .6, -.2))
T3 = arms(f1(1.05, 1.55, 60, 14, -3.7), (.02, -1, .02), S_(-.04, -2.42, 1.40), (.2, 0, -1), S_(.72, -.62, 1.52), (.5, .5, .7), (-.7, .2, -.7))
H3 = arms(f1(1.00, 1.55, 63, 15, -3.8), (.02, -1, .05), S_(-.03, -2.48, 1.42), (.2, 0, -1), S_(.74, -.60, 1.50), (.5, .5, .7), (-.7, .2, -.7))
BK = arms(f1(.35, .80, 28, 4, -1.2), (-.10, -.62, .75), S_(-.56, -.95, 1.36), (.8, -.3, 0), S_(.50, -.72, 1.35), (1, .5, -.5))


def tip_of(p, d):
    """Where the lance ends in a pose, and which way it points; d metres beyond the tip."""
    M_ = m._D(p, 'hand.R')
    a, b = (np.array(M_ @ Vector(B(0, 0, z))) for z in (.3, LT))
    return b + unit(b - a) * d, unit(b - a)


BLOWS = [(f, *tip_of(p, d), k) for f, p, d, k in ((18, T1, .02, .55), (25, T2, .02, .70), (HIT, T3, .06, 1.0))]
print('  blows', [tuple(np.round(b[1], 2)) for b in BLOWS])
for i, (f, E, AX, k) in enumerate(BLOWS):
    ex = unit(np.cross(AX, UP)); ey = np.cross(ex, AX)
    n = fxb(f'fx_line{i}', E, AX, 1.0)                                  # a clean line of light through the blow
    for a_, w, L, c0, c1 in ((0, .085, 1.35, '#ffffff', '#ff9fc8'), (pi / 2, .085, 1.35, '#ffffff', '#ff9fc8')):
        d = ex * cos(a_) + ey * sin(a_)
        m.add(Geo(np.array([E + AX * .42, E + d * w, E - AX * L, E - d * w]), [(0, 1, 2, 3)], np.array([[*rgb(c0), 1], [*rgb(c1), .9], [*rgb(c1), 0], [*rgb(c1), .9]]), mat='fx', sharp=180), n)
    n = fxb(f'fx_star{i}', E)
    m.add(star(.95 * k, 4, .13, '#ffffff', '#ffd98a').aim(E, (0, .75, .65), UP).move(0, .06, .05), n)
    n = fxb(f'fx_ring{i}', E)
    m.add(disc_ring(.62 * k, .10 * k, 56, '#ffffff', '#ff8fc0', 1, 0).aim(E, (0, 1, .45), UP), n)
    for j in range((5, 6, 9)[i]):                                       # sugar crystals, large and few
        n_ = (5, 6, 9)[i]
        a_ = 2 * pi * j / n_ + .4 * i
        d = unit(ex * cos(a_) + ey * sin(a_) * .9 + UP * .25 + A(0, .30, 0))
        b = fxb(f'fx_c{i}{j}', E)
        z = (.10 if j % 2 else .072) * (.8 + .4 * k)
        g = block((z, z, z * 1.15), .92, z * .16, 1, sharp=180).rot(35, 40, 20 * j).move(*E)
        m.add(g.grad(*((P1, '#ffd9ea') if j % 3 == 0 else ('#ffe6f0', '#ffffff'))).use('gem'), b)
E = BLOWS[2][1]
AXL = BLOWS[2][2]; ex = unit(np.cross(AXL, UP)); ey = np.cross(ex, AXL)
for k in range(2):                                                      # two cords of pulled sugar wind round the last thrust
    n = fxb(f'fx_coil{k}', E - AXL * 1.5, AXL, 1.0)
    q = np.linspace(0, 1, 42)
    R = .06 + .20 * sin(pi * q ** .8) ** .9
    an = 2 * pi * 2.2 * q + pi * k
    P = E - AXL * 1.5 + np.outer(q * 1.55, AXL) + np.outer(R * cos(an), ex) + np.outer(R * sin(an), ey)
    g = tube(P, .034 * (1 - .8 * q ** 2) + .003, 6, 1, sharp=180)
    m.add(g.paint(('#ffffff', P1)[k]).use('gem'), n)
PC = A(0, 0, .56)                                                    # the knot of light that ties itself in front of him
q = spline(KNOT, 6)
NS = 12
t = np.linspace(0, 1, len(q))
kz = .10 * (np.exp(-((t - .125) / .05) ** 2) - np.exp(-((t - .875) / .05) ** 2))
KP = np.column_stack([q[:, 0], -q[:, 1] - .22, kz + .10 * q[:, 1]]) * 1.28 + PC
for i in range(NS):
    a0, a1 = int(i * (len(q) - 1) / NS), int((i + 1) * (len(q) - 1) / NS)
    P = KP[a0:a1 + 1]
    n = fxb(f'fx_k{i}', P[0], P[1] - P[0], .2)
    T = np.gradient(KP, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    S_1 = np.cross(T, UP)
    for k in range(2):                                                  # two cords of light, plaited
        b_ = t * 2 * pi * 11 + pi * k
        Q = (KP + (S_1 * cos(b_)[:, None] + UP * sin(b_)[:, None]) * .034)[a0:a1 + 1]
        m.add(tube(Q, .021, 6, 1, 'round', sharp=180).paint(('#ffc65a', '#ffe9c0')[k]).use('glow:' + ('#ffc65a', '#ffe9c0')[k]), n)
fxb('fx_halo', A(0, -.25, .05))
m.add(disc_ring(1.50, .20, 72, '#ffffff', '#ff9fc8', .95, 0).move(0, -.25, .05), 'fx_halo')

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BR}, m.blink({}, 34, 74), loop=True, step=3)

K = m.blink({}, 52)
for i, (f, E, AX, k) in enumerate(BLOWS):
    show(K, f'fx_line{i}', (f - 2, (.6, .3, .6)), (f, (1.2, 1, 1.2)), (f + 5, (.3, 1.05, .3)), (f + 7, 0))
    show(K, f'fx_star{i}', (f - 1, .3), (f + 1, 1.1), (f + 5, .7), (f + 7, 0))
    show(K, f'fx_ring{i}', (f, .3), (f + 5, 1.2), (f + 8, 1.45), (f + 10, 0))
    n_ = (5, 6, 9)[i]
    ex = unit(np.cross(AX, UP)); ey = np.cross(ex, AX)
    for j in range(n_):
        a_ = 2 * pi * j / n_ + .4 * i
        d = unit(ex * cos(a_) + ey * sin(a_) * .9 + UP * .25 + A(0, .30, 0)) * (.62 + .22 * (j % 3)) * (.6 + .6 * k)
        T_ = 11 + 6 * (i == 2)
        show(K, f'fx_c{i}{j}', (f, .5, (0, 0, 0), (0, 0, 0)), (f + T_ // 2, 1.25, tuple(d), (100, 50 * j, 40)), (f + T_, .9, tuple(d * 1.45 - A(0, 0, .22)), (190, 80 * j, 90)), (f + T_ + 5, 0, tuple(d * 1.6 - A(0, 0, .55)), (250, 100 * j, 120)))
for k in range(2):
    show(K, f'fx_coil{k}', (HIT - 5, (.4, .05, .4)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 9, (1.15, 1, 1.15)), (HIT + 14, (.08, 1, .08)))
m.play('attack', ATT, {11: COIL, 14: COIL, 18: T1, 21: C1, 25: T2, 30: C2, HIT: T3, HIT + 10: H3, 54: BK}, K, hit=HIT)

DEF, GA, GB = 66, 17, 47
GUARD = arms(m.fight(1, 1.35, .90, 34, 12, (0, .15)), (-.40, .55, .42), S_(-.70, .20, .90), (0, -.6, -.8), S_(.10, -.66, .92), (1, .1, -.3))
PUSH = arms(m.fight(1, 1.5, .95, 36, 16, (0, .32)), (-.40, .55, .40), S_(-.70, .28, .84), (0, -.6, -.8), S_(.10, -.58, .88), (1, .1, -.3))
M3 = lambda x, y: Matrix([list(x), list(y), list(np.cross(x, y))]).transposed()
FACE_ = (M3(unit(FRONT + UP * .10), unit(UP - FRONT * .10)) @ M3(SN, unit(su - SN * (su @ SN))).transposed()).to_quaternion()


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def plant(a, f):
    w = curve(f, {0: 0, 12: 1, GB + 2: 1, GB + 14: 0, DEF: 0})
    if w > 1e-3:
        q0 = a.d('shield').to_quaternion()
        p_ = a.at('shield', SC)
        sc = 1 + .42 * w
        hop = .16 * sin(pi * min(1, max(0, (f - 2) / 11))) * (f < 13)
        slam = -.02 * math.exp(-max(f - 13, 0) / 2.0) * (f >= 13)
        P1_ = Vector((0, -.58 + .05 * curve(f, {0: 0, 26: 0, 29: 1, 36: 0, DEF: 0}), 1.24 * U * 1.42 + .03 + hop + slam))
        a.put('shield', p_.lerp(P1_, w), q0.slerp(FACE_, w), sc)


K = m.blink({}, 27, 57, shut=.35)
for i in range(NS):
    f0 = 9 + .55 * i
    show(K, f'fx_k{i}', (int(f0), .2), (int(f0) + 3, 1.25), (int(f0) + 6, 1.0), (27, 1.0), (30, 1.12), (34, 1.0), (GB + (NS - i) // 3, 1.0), (GB + 4 + (NS - i) // 3, 0))
show(K, 'fx_halo', (GA - 2, .3), (GA + 4, 1.0), (27, .95), (31, 1.10), (GB, 1.0), (GB + 6, 0))
m.play('defend', DEF, {12: GUARD, 24: GUARD, 29: PUSH, 35: GUARD, GB: GUARD}, K, plant, guard=(GA, GB))

# summon: he kneels over his lance, rises, salutes with the blade of sugar before his visor and sweeps it to his side
SUM = 60
KNEEL = arms(m.fight(1, 1.75, .80, 8, 20, (0, .05)), (.05, -.30, -1), S_(-.36, -.58, 1.16), (.5, .8, 0), S_(.44, -.42, .98), (1, .3, -.4), (-1, .2, .2))
KNEEL['head'] = (20, 0, 0); KNEEL['neck'] = (12, 0, 0)
RISE = arms(m.fight(1, .45, .75, 10, 4, (0, -.10)), (-.10, -.75, -.30), S_(-.52, -.60, 1.40), (.9, .2, -.4), S_(.50, -.30, 1.22), (1, .4, -.5))
SALUTE = arms(m.stand(1, -4, .95, 0), (.0, -.06, 1), S_(-.10, -.56, 1.66), (.6, .8, 0), S_(.52, -.18, 1.20), (1, .5, -.5), (-1, .1, -.7))
SALUTE['chest'] = (-6, 3, 2); SALUTE['head'] = (-6, 0, 0)
SWEEP = arms(m.stand(1, -14, 1.05, 10), (-.85, -.62, .12), S_(-.80, -.46, 1.42), (.2, -.2, -1), S_(.50, -.22, 1.18), (1, .5, -.5))
K = m.blink({}, 7, shut=.25)
K.update({0: {e: dict(scale=(1, .12, 1)) for e in ('eye.L', 'eye.R')}, 10: {e: dict(scale=(1, .12, 1)) for e in ('eye.L', 'eye.R')}, 19: {e: dict(scale=(1.08, 1.35, 1.08)) for e in ('eye.L', 'eye.R')}, 30: {e: dict(scale=1) for e in ('eye.L', 'eye.R')}})
tp = tip_of(SALUTE, .0)[0] - BLOWS[1][1]
show(K, 'fx_star1', (31, .15, tuple(tp)), (35, 1.35, tuple(tp), (0, 0, 0)), (40, .8, tuple(tp), (0, 0, 0)), (44, 0, tuple(tp)))
show(K, 'fx_halo', (30, .35, (0, .25, 0)), (38, .95, (0, .25, 0)), (45, 1.12, (0, .25, 0)), (49, 0, (0, .25, 0)))
m.play('summon', SUM, {0: KNEEL, 11: KNEEL, 22: RISE, 32: SALUTE, 40: SALUTE, 49: SWEEP, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 6), ('body', 155, 8), ('head', 25, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='defend', frame=8, yaw=24, pitch=-1, zoom=1.44, shift=(.03, -.012)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5)
