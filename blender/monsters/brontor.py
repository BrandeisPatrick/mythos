"""Brontor, Smith under the Mountain: a cyclops, a giant in a smith's leather apron. His helm is one closed bell of bronze with a single round eye; his club is a fluted temple column on a bronze shaft."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from mathutils.bvhtree import BVHTree

m = Statue('brontor', 'Brontor, Smith under the Mountain', tris=44000, H=3.15, build=dict(BUILD['big'], wide=1.42, heads=7.3, arm=1.16, legs=.93), role='ace', attribute='EARTH', type='Warrior', level=7, atk=2700, defense=2500,
           accent='#ffb52e', range='melee', reach=4.8,
           lore='He made the lightning, one bolt at a time, and was never told what it was for. When he heard, he put out the forge, pulled a column from the nearest temple, and went up the mountain to ask.')
U, P, HC = m.U, m.P, m.HC
m.hands(left=205, right=215)
swell(m, .72, .9, .85, .45)
SHO = {q: P['shoulder'] * [q, 1, 1] for q in (1, -1)}
ZW = lambda z: m.M(A(0, 0, z / 100))[2]
MUS = anatomy(m)


def body(t):
    marble(t, .1, 3.0, 23, 1.15)
    muscle(t, MUS, .044, .55, .014)
    cracks(t, .72, 25, .028, .60, relief=.010)
    sign(t, SHO[-1] + A(-.12, -.03, -.03), (-1, -.25, .35), .175, depth=.30)


m.shell(lambda c: lo(hi(c.headless, c.neck), 143 - c.z), .004, M2, None, mat='bone', relax=0, brush=body, keep=1.25)


def greave(t):
    bronze(t, ZW(4), ZW(46))
    for q in (1, -1):
        k, a = P['knee'] * [q, 1, 1], P['ankle'] * [q, 1, 1]
        w = (t.wx * q > 0) * 1.
        turn, v, r = about(t, k, a, (0, -1, 0))
        L = np.linalg.norm(a - k)
        frieze(t, 0, v, L * .84, .125, 'key', (turn, .78), w)
        gold(t, t.soft(.013 - np.abs(v - L * .08 - .05 * cos(turn * 2 * pi) * U)) * w, .008)
        x = ((turn + .5) % 1 - .5) * .78
        d = t._way(np.abs(x), v - L * .42, np.array([(0, -.16), (.05, -.10), (.075, 0), (.05, .10), (0, .16)]), False, 5)[0]
        gold(t, t.soft(.012 - d) * w * (np.abs(x) < .2), .008)


m.shell(lambda c: lo((c.sh + .10 - .08 * smoothstep(c.y, 2, 8)) * 37, c.leg, (.93 - c.sh) * 37), .050, B2, O2, mat='metal', trim_r=.022, relax=6, brush=greave)


def bracer(t):
    bronze(t, t.wz.min(), t.wz.max())
    for q in (1, -1):
        e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
        turn, v, r = about(t, e, w_, (0, -1, 0))
        L = np.linalg.norm(w_ - e)
        on = (t.wx * q > 0) * 1.
        frieze(t, 0, v, L * .60, .135, 'wave', (turn, .72), on)


m.shell(lambda c: lo((c.fo - .22) * 24, (.96 - c.fo) * 24, c.arm + 2), .055, B2, O2, mat='metal', trim_r=.022, relax=5, brush=bracer)

# ---- kilt of cloth, apron of leather, belt
BZ = 99
cy = m.torso(np.array([0., pi / 2]), BZ, 0)[1][1]
z0 = m.torso(0., BZ)[2]
n0 = len(m.parts)
m.skirt(BZ, 1.45, .44, hem=lambda a: 1 + .02 * cos(a * 14), pleats=14, deep=.035, off=.10, col=(M0, M2), trim=None, inside=B0, line=False, nb=10, thick=.035, seg=112, mat='cloth')


def kilt(t):
    turn, v, r = about(t, (0, cy, z0), (0, cy, z0 - 1), (0, -1, 0))
    t.paint(t.ramp(v / (1.45 * U), [(0, '#f0d9a6'), (1, '#c98f45')]))
    f = cos(turn * 2 * pi * 14)
    t.shade(.6, sst(-f, -.1, .95), '#8a430c').light(.2, sst(f, .5, 1))
    frieze(t, 0, v, 1.45 * U - .125, .15, 'wave', (turn, 2 * pi * .62), 1.)


m.painted(n0, kilt)
n0 = len(m.parts)
m.panel(0, BZ + 1, 2.05, 1.02, (B0, B2), None, off=.13, flare=.30, tip=.25, inside=B0, mat='skin', thick=.04)


def apron(t):
    v = (z0 - t.wz); L = 2.05 * U
    x = t.wx
    t.paint(t.ramp(v / L + .1 * t.noise(.3, 4, 2, 'w'), [(0, B2), (.5, B1), (1.1, B0)]))
    w = np.interp(v, [0, L], [.51 * U, .66 * U]) - .02
    e = np.abs(x) - w
    t.light(.25, np.exp(-(x / (.25 * U)) ** 2) * sst(v, .7 * L, .1), '#e8a860')
    gold(t, t.soft(.010 - np.abs(e + .055)), .007)
    y = v - .50 * L                                                               # hammer and tongs crossed in a wreath: the mark of his trade
    r = np.hypot(x, y)
    m_ = np.maximum(t.soft(.011 - np.abs(r - .200)), 0)
    a, b_ = (x + y) / 2 ** .5, (x - y) / 2 ** .5
    m_ = np.maximum(m_, t.soft(.016 - np.abs(b_)) * (np.abs(a) < .15))
    m_ = np.maximum(m_, t.soft(.034 - np.abs(a + .115)) * (np.abs(b_) < .075))
    m_ = np.maximum(m_, t.soft(.010 - np.abs(np.abs(a) - .026)) * (np.abs(b_) < .15))
    gold(t, m_, .008)


m.painted(n0, apron)
n0 = len(m.parts)
m.belt(BZ, .34, .075, B2, None, thick=.06, mat='metal')


def belt(t):
    bronze(t, z0 - .08, z0 + .08)
    turn, v, r = about(t, (0, cy, z0), (0, cy, z0 + 1), (0, -1, 0))
    frieze(t, 0, v, 0, .135, 'key', (turn, 2 * pi * .52), 1.)


m.painted(n0, belt)

# ---- one shoulder of bronze, held by a strap across the chest that is painted on the marble
o = SHO[1] + A(.15, 0, .13) * U
PK = 1.30 * U
pd = lathe([(0, .44 * PK), (.20 * PK, .41 * PK), (.36 * PK, .29 * PK), (.45 * PK, .10 * PK), (.47 * PK, -.06 * PK), (.445 * PK, -.06 * PK), (.41 * PK, .10 * PK), (.32 * PK, .25 * PK), (0, .39 * PK)], 40, 2, 180)


def dome(t):
    r = np.hypot(t.x, t.y); z = t.z / U
    bronze(t, t.wz.min(), t.wz.max())
    a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    frieze(t, 0, t.z, .055 * PK, .13, 'laurel', (a, 2 * pi * .45 * PK), (r > .38 * PK) * 1.)
    c = o + unit(A(.75, -.12, .75)) * .43 * PK
    sign(t, c, (.75, -.12, .75), .165, depth=.25)
    for k in range(10):                                                           # hammered rays between sign and frieze
        d = np.abs(((a * 10 + .5) % 1) - .5) / 10 * 2 * pi * r
    t.shade(.4, t.soft(.007 - d) * (r > .20 * PK) * (r < .37 * PK), B0).raise_(-.006, t.soft(.014 - d, .01) * (r > .2 * PK) * (r < .37 * PK))


m.add(pd.aim(o, (.75, -.12, .75), FRONT).paint(B2).use('metal').surface('smooth').brush(dome), 'upper.L').keep = 1

# ---------------------------------------------------------------- the helm: a closed bell with one round eye
HZ = HC + A(0, -.02, .16) * U
prof = [(0, 1.06), (.05, 1.03), (.15, .86), (.28, .58), (.385, .28), (.435, .02), (.455, -.20), (.50, -.36), (.60, -.47), (.625, -.52), (.60, -.55), (.47, -.47), (.40, -.30), (.30, .30), (0, .60)]
bell = lathe([(r * U, z * U) for r, z in prof], 56, 3, 180)                       # the smith's felt cap, the pilos, cast in bronze
bell.v[:, 1] *= 1.08
bell.rot(4, 0, 0)
EA, ER = .075 * U, .185 * U                                                      # the eye: height over HZ, radius of its rim


def helm(t):
    q = t.w - HZ
    x, z = q[:, 0], q[:, 2]
    r = np.hypot(x, z - EA)
    bronze(t, HZ[2] - .55 * U, HZ[2] + 1.0 * U)
    fr = sst(-t.n[:, 1], -.05, .25)
    a = np.arctan2(x, z - EA)
    turn = (np.arctan2(x, -q[:, 1]) / (2 * pi)) % 1
    # rays of a sun round the eye, a grille over the mouth, key pattern on the rim, seams that run up to the point
    k = 14
    da = np.abs(((a / (2 * pi) * k + .5) % 1) - .5) / k * 2 * pi * r
    long = 1.95 + .45 * (np.floor(a / (2 * pi) * k + .5) % 2)
    ray = t.soft(.028 * U * 1.6 * (1 - np.clip((r / ER - 1.28) / (long - 1.28), 0, 1)) - da) * (r > ER * 1.28) * (r < ER * long)
    gold(t, ray * fr, .009)
    sl = t.soft(.013 - np.abs(((x / .052 + .5) % 1) - .5) * .052) * (np.abs(x) < .20 * U) * (z < -.235 * U) * (z > -.40 * U + .35 * np.abs(x)) * fr
    t.paint('#1a0a05', sl).raise_(-.012, sl)
    frieze(t, 0, z, -.485 * U, .11, 'key', (turn, 2 * pi * .56 * U), (np.hypot(x, q[:, 1]) > .47 * U) * 1.)
    d = np.abs(((turn * 8 + .5) % 1) - .5) / 8 * 2 * pi * np.hypot(x, q[:, 1])
    seam_ = (z > .40 * U) * (z < .98 * U)
    gold(t, t.soft(.010 - d) * seam_, .008)
    gold(t, np.maximum(t.soft(.014 - np.abs(z - .40 * U)), t.soft(z - .93 * U)), .009)
    on = (z > .46 * U) * (z < .80 * U)                                            # a leaf in every field between the seams
    d2 = (.5 - np.abs(((turn * 8 + .5) % 1) - .5)) / 8 * 2 * pi * np.hypot(x, q[:, 1])
    v = (z - .46 * U) / (.34 * U)
    lf = t.soft(.055 * np.sin(np.clip(v, 0, 1) * pi) ** .8 * (1 - .5 * v) - d2) * on
    t.paint(t.ramp(v, [(0, L0), (1, L1)]), lf * .8); gold(t, t.soft(.006 - np.abs(.055 * np.sin(np.clip(v, 0, 1) * pi) ** .8 * (1 - .5 * v) - d2)) * on, .006)


m.add(bell.move(*HZ).paint(B2).use('metal').surface('smooth').brush(helm), 'head').keep = 1
bv = BVHTree.FromPolygons([tuple(v) for v in bell.v], [tuple(q) for q in bell.f])
hit = bv.ray_cast(Vector((0, HZ[1] - 3, HZ[2] + EA)), Vector((0, 1, 0)))
EC = np.array(hit[0]); EN = np.array(hit[1]); EN = EN if EN[1] < 0 else -EN
m.add(ring(ER * 1.10, .042 * U, 36, 10).aim(EC + EN * .006, EN, UP).paint(O2).use('metal'), 'head').keep = 0
m.bone('eye', EC, EC + A(0, 0, .1), 'head')


def iris(t):
    q = t.w - EC
    x, z = q[:, 0], q @ unit(UP - EN * EN[2])
    r, a = np.hypot(x, z) / ER, np.arctan2(x, z)
    t.paint(t.ramp(r, [(0, '#fff0b8'), (.45, '#ffc648'), (.75, '#f08a14'), (1.0, '#6a2404')]))
    t.shade(.35, sst(cos(a * 16), .3, 1) * sst(r, .35, .7), '#c04a08')
    t.paint('#200a04', t.soft((.30 - r) * .15)).paint('#fff3d0', t.soft((.10 - np.hypot(x / ER + .22, z / ER - .26)) * .15))


m.add(ball((ER, ER, ER * .55), 28, 16).aim(EC - EN * .01, EN, UP).use(EYE).paint('#ffb52e').brush(iris), 'eye').keep = 0

# ---------------------------------------------------------------- the column
gp, gx, gn = m.grip[-1]
gx, gn = unit(gx), unit(gn - unit(gx) * (gn @ unit(gx)))
m.bone('club', gp, gp + gx * 1.2, 'hand.R')
W = lambda z: gp + gx * z


def shaft(t):
    t.paint(t.ramp(t.z / t.z.max(), [(0, B0), (1, B1)]))
    s = ((t.around() / .24 + t.z / .22) % 1)
    gold(t, t.soft(.010 - np.abs(s - .5) * .16), .006)


m.add(tube([W(-.75), W(0), W(.62)], [.058, .058, .062], 16, 5, sharp=180).use('metal').paint(B1).surface('smooth').brush(shaft), 'club')
m.add(ball(.10, 16, 10).move(*W(-.80)).paint(O2).use('metal'), 'club')
NF = 14
an = np.linspace(0, 2 * pi, NF * 6, endpoint=False)
fl = 1 - .10 * np.abs(cos(an * NF / 2)) ** .8 * 0 - .085 * np.sin(np.abs((an * NF / (2 * pi)) % 1) * pi) ** .8
sec = np.stack([fl * cos(an), fl * sin(an)], 1)
zc = [.46, .50, .60, 1.0, 1.4, 1.74, 1.78]
rc = [.150, .185, .200, .194, .184, .176, .165]
LC = zc[-1] - zc[0]


def column(t):
    marble(t, 0, 1, 31, .8)
    t.paint(t.ramp(t.z / LC + .08 * t.noise(.3, 3, 2), [(0, M0), (.35, M2), (1, M3)]))
    a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    s = np.sin(((a * NF) % 1) * pi)
    t.shade(.62, s ** 2.2, '#b4691c').light(.4, sst(s, .25, .0))
    cracks(t, .45, 33, .024, .75, relief=.010)
    for z, k in ((.13, 'key'), (LC - .12, 'laurel')):
        frieze(t, 0, t.z, z, .125, k, (a, 2 * pi * .19), 1.)


m.add(tube([W(z) for z in zc], rc, section=sec, res=3, cap='flat', sharp=180).use('bone').paint(M2).surface('smooth').brush(column), 'club')


def cap_(t):
    marble(t, 0, 1, 37, .8)
    t.paint(t.ramp(t.n[:, 2] * .3 + .6, [(0, M1), (1, M3)]))
    a = (np.arctan2(t.y, t.x) / (2 * pi)) % 1
    frieze(t, 0, np.hypot(t.x, t.y), .245, .095, 'tongue', (a, 2 * pi * .25), (t.z < .125) * 1.)
    e = np.maximum(np.abs(t.x), np.abs(t.y))
    frieze(t, np.where(np.abs(t.x) > np.abs(t.y), t.y, t.x), t.z, .185, .10, 'key', None, sst(e, .30, .315) * (t.z > .12))
    sq = np.maximum(t.soft(.011 - meander_square(t.x, t.y, .11, t.px)), t.soft(.010 - np.abs(np.hypot(t.x, t.y) - .20)))
    gold(t, sq * (t.z > .235), .008)


ec = lathe([(0, 0), (.17, 0), (.20, .02), (.27, .075), (.30, .115), (.29, .13), (0, .13)], 32, 2, 180)
ab = block((.66, .66, .12), 1.0, .018, 3).move(0, 0, .185)
ec2 = ec + ab
ec2.p0 = ec2.v.copy()
m.add(ec2.aim(W(1.76), gx, gn).use('bone').paint(M2).surface('smooth').brush(cap_), 'club')

# ---------------------------------------------------------------- moves
H = lambda x, y, z: A(x * U, y * U, z * m.H)


def club(p, at, along, palm=(1, 0, 0), left=None, pole=None, lp=None):
    al = unit(along)
    m.hold(p, -1, at, al, palm, pole)
    if np.isscalar(left):
        m.hold(p, 1, A(*at) + al * left, al, tuple(-np.asarray(palm, float)), lp or (.9, .3, -.6))
    elif left is not None:
        m.place(p, 'arm.L', left, lp or (.9, .6, -.5))
    return p


def nod(p, h_=0, y=0, n=0):
    a = p.get('head', (0, 0, 0)); p['head'] = (a[0] + h_, a[1], a[2] + y)
    b_ = p.get('neck', (0, 0, 0)); p['neck'] = (b_[0] + n, b_[1], b_[2])
    return p


def ready(b=0.):
    """The column lies on his right shoulder; the left fist hangs heavy."""
    p = nod(m.stand(1, 0, 1.6, 4), 4 + b, 0, 6)
    p['chest'] = (5 - b, 2, 2)
    return club(p, H(-1.30, -1.40, .600 + .004 * b), (-.42, .72, .62), (1, .1, .4), H(1.75, -.55, .425 + .005 * b), (-.9, .2, -.8))


READY = ready()
m.stance(READY)
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1'], 1.0, 'ring')
fxb(m, 'fx_arc', (0, -1.6, 1.25))
m.add(sweep_arc(2.45, 95, 265, .80).move(0, -1.3, 1.15), 'fx_arc')
fxb(m, 'fx_shield', (0, -1.7, 1.6), (0, -1, 0))
m.add((wreath(1.45, 30, .20, .8) + disc_ring(1.33, 1.24, 56, GF[1], GF[2], .30, .05)).aim((0, -1.75, 1.6), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 14, .095, 17)
m.play('idle', 100, {0: READY, 50: ready(1.6)}, {f: {'eye': dict(scale=(1, 1, k))} for f, k in ((0, 1), (30, 1), (33, .12), (37, 1), (100, 1))}, loop=True, step=3)
# attack: a stride, and the column sweeps from his right to his left like a gate
WIND = nod(m.fight(1, .25, 1.05, -38, 6, (0, -.3)), 0, 30)
club(WIND, H(-1.45, -.35, .56), (-.80, .62, .18), (.3, .3, 1), -.42, (-1, .4, -.2), (.6, -.3, -.8))
MID = nod(m.fight(1, .50, 1.25, 0, 12, (0, -2.0)), -4)
club(MID, H(-.75, -3.7, .43), (-.72, -.70, .02), (.0, .1, 1), -.42, (-1, .4, -.3), (.9, .3, -.5))
HIT = nod(m.fight(1, .60, 1.3, 26, 15, (0, -2.5)), -6)
club(HIT, H(-.10, -4.7, .42), (.06, -1, .02), (.05, .0, 1), -.42, (-1, .4, -.3), (.9, .3, -.5))
THRU = nod(m.fight(1, .55, 1.3, 58, 12, (0, -2.5)), -4, -14)
club(THRU, H(1.15, -4.1, .47), (.94, -.10, .28), (.1, .2, 1), -.42, (-.7, .1, -.7), (.9, .3, -.5))
BACK = nod(m.fight(1, .12, 1.0, 15, 4, (0, -1.0)), 2)
club(BACK, H(-1.0, -2.6, .62), (-.25, .2, .95), (1, .2, 0), -.38, (-.9, .3, -.7))
AT = A(0, -3.9, 0)
K = {}
show(K, 'fx_arc', (20, .8, (0, -.9, 0), (0, 0, -40)), (26, 1, (0, -1.0, 0), (0, 0, 0)), (31, 1.03, (0, -1.0, 0), (0, 0, 25)), (36, .5, (0, -1.0, 0), (0, 0, 35)))
show(K, 'fx_w0', (25, .2, tuple(AT)), (32, 1.35, tuple(AT)), (45, 1.6, tuple(AT)), (52, .05, tuple(AT))); show(K, 'fx_g0', (25, .2, tuple(AT)), (34, 2.0, tuple(AT)), (40, .05, tuple(AT)))
dust.go(K, 25, AT + A(0, 0, .7), 20, 1.2, 1.3)
m.play('attack', 76, {13: WIND, 21: MID, 25: HIT, 32: THRU, 41: THRU, 60: BACK}, K, hit=25)
G = nod(m.fight(1, .45, 1.15, 12, 6), 6)
club(G, H(-1.15, -1.55, .37), (.08, -.05, 1), (1, .1, 0), .78, (-.9, .3, -.6), (.9, .2, -.5))
G2 = nod(m.fight(1, .55, 1.15, 12, 8, (0, .15)), 10)
club(G2, H(-1.15, -1.45, .35), (.08, -.05, 1), (1, .1, 0), .78, (-.9, .3, -.6), (.9, .2, -.5))
K = {}
show(K, 'fx_shield', (12, .2), (19, 1), (39, 1.03), (46, .05)); show(K, 'fx_w1', (12, .3), (21, 1.5), (39, 1.55), (46, .05))
m.play('defend', 66, {11: G, 24: G2, 40: G}, K, guard=(15, 41))
# summon: he kneels like Atlas under the mountain, the column across his back; the eye opens, he stands up under it
KN = nod(m.fight(1, .98, .85, 0, 34), 26)
club(KN, H(-1.35, -.85, .40), (.99, .05, .05) if 0 else (-.96, .10, .22), (0, -.4, 1), H(.55, -1.45, .20), (-.9, .5, -.7))
UPR = nod(m.stand(1, 0, 1.6, 4), -16)
UPR['chest'] = (-8, 2, 2)
club(UPR, H(-1.55, -1.0, .80), (-.15, .25, .95), (1, .2, 0), H(1.85, -.45, .52), (-.9, .4, -.6))
K = {f: {'eye': dict(scale=(1, 1, k))} for f, k in ((0, .05), (12, .05), (18, 1), (68, 1))}
show(K, 'fx_w0', (2, .5), (13, 1.5), (34, 1.65), (46, 2.1), (52, .05)); show(K, 'fx_g1', (42, .3), (54, 2.3), (59, .05))
dust.go(K, 18, (0, -.2, .2), 22, 1.6, 1.9)
m.play('summon', 68, {0: KN, 14: KN, 34: UPR, 46: UPR, 68: READY}, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=17, yaw=30, pitch=-2, zoom=1.12), ao_tint='#8a3a10')
