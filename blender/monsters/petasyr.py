"""Petasyr, Runner of the Four Winds: the herald, a runner of honey marble who stands on one toe on the wind. A broad travelling hat of bronze carries the
compass of the four winds, a smooth marble mask lies in its shade; winged sandals, a short tunic cut in stone, a cloak with a key hem, and a staff whose long
ribbon of olive always streams with the wind and never touches the ground.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
import myth as Y
from myth import *
from forge import _stitch

m = Statue('petasyr', 'Petasyr, Runner of the Four Winds', tris=24000, H=1.72, build=dict(BUILD['m'], mix=.80, wide=.96, heads=7.2, legs=1.09, arm=.97), role='small', attribute='WIND', type='Warrior', level=4,
          atk=1700, defense=1200, accent='#a9dcff', range='melee', reach=3.6,
          lore='He was sent with a letter in the reign of a king whose name is only known from the envelope. '
               'The four winds have offered to carry it for him, one after another, and each has been told that it is nearly there.')
U, P = m.U, m.P
GL = '#ffb52e'
gs = lambda q, s: np.exp(-(q / s) ** 2)
ZW = lambda z: m.M(A(0, 0, z / 100))[2]
SHO = {q: P['shoulder'] * [q, 1, 1] for q in (1, -1)}
m.hands(left=34, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)
Y.swell(m, .30, .8, .8, .8)


def body_(t):
    Y.marble(t, .05, 1.7, 51, 1.1)
    Y.cracks(t, .40, 53, .015, .55)
    for q in (1, -1):
        Y.sign(t, SHO[q] + A(q * .05, -.02, 0), (q, -.30, .40), .078, depth=.16)
    for q in (1, -1):                                                         # straps of the winged sandals, drawn round the shin
        k, a = P['knee'] * [q, 1, 1], P['ankle'] * [q, 1, 1]
        turn, v, r = Y.about(t, k, a, (0, -1, 0))
        L = np.linalg.norm(a - k)
        x = np.minimum(turn, 1 - turn) * 2
        on = (t.wx * q > 0) * (v > .34 * L) * (v < 1.02 * L)
        z = np.abs((((v / L * 5.0 + x) % 1) - .5)); z2 = np.abs((((v / L * 5.0 - x) % 1) - .5))
        st = np.maximum(t.soft(.0085 - z * L / 5.0), t.soft(.0085 - z2 * L / 5.0)) * on
        t.paint(t.ramp(v / L, [(.3, B2), (1, B1)]), st).raise_(.006, st)
        f = (t.wz < P['ankle'][2] + .01) * (t.wx * q > 0) * 1.
        d = np.abs(((t.wy + .9 * (t.wz)) / .062) % 1 - .5) * .062
        t.paint(B1, np.maximum(t.soft(.010 - d), t.soft(.020 - t.wz)) * f).raise_(.005, t.soft(.010 - d) * f)
        Y.gold(t, t.soft(.010 - np.abs(v - .33 * L)) * (t.wx * q > 0) * (r < .12), .007)


m.shell(lambda c: lo(hi(c.headless, c.neck), 143 - c.z), .004, M2, None, mat='bone', relax=0, brush=body_, keep=1.2)


def tunic(t):
    Y.marble(t, ZW(80), ZW(142), 51, .3)
    f = np.sin(np.arctan2(t.wx, -t.wy + P['chest'][1]) * 13 + 1.0 * t.noise(.22, 3, 1, 'w') + 3 * (t.wz - ZW(110)) * np.sign(t.wx))
    t.shade(.50, sst(f, .2, .95), '#b8701c').raise_(-.008, sst(f, .1, .95)).light(.2, sst(-f, .4, 1))
    n = unit(A(-.60, 0, .80)); v = (t.w - A(0, 0, ZW(117))) @ n; sd = (t.w - A(0, 0, ZW(117))) @ np.cross(n, A(0, 1, 0))
    Y.frieze(t, np.where(t.n[:, 1] < 0, sd, -sd), v, 0, .070, 'key', None, 1.)          # the strap of the letter case


m.shell(lambda c: lo(c.z - 96, 135.4 - c.z - .10 * np.maximum(c.ax - 8, 0) ** 1.3, c.trunk + 1.2), .040, M2, O2, mat='bone', relax=8, trim_r=.018, brush=tunic, lift=lambda c: .03 * smoothstep(c.z, 112, 100))
n0 = len(m.parts)
m.skirt(100.5, 1.30, .50, hem=lambda a: 1 + .05 * cos(a * 3), pleats=15, deep=.045, off=.055, col=(M1, M3), trim=None, line=False, nb=12, thick=.028, seg=105, mat='bone')
z0 = m.torso(0., 100.5)[2]


def drape(t):
    turn, v, r = Y.about(t, (0, P['hips'][1], z0), (0, P['hips'][1], z0 - 1), (0, -1, 0))
    Y.marble(t, z0 - .42, z0 + .15, 51, .3)
    f = cos(turn * 2 * pi * 15)
    t.shade(.55, sst(-f, -.05, .95) * sst(v, .0, .10), '#b8701c').light(.25, sst(f, .5, 1))
    Y.frieze(t, 0, v - (1 + .05 * cos(turn * 6 * pi)) * 1.30 * U * .985, -.046, .066, 'wave', (turn, 1.55))


m.painted(n0, drape)
n0 = len(m.parts)
m.belt(101.6, .22, .075, B2, None, thick=.045, mat='metal')
zb = m.torso(0., 101.6)[2]


def belt(t):
    Y.bronze(t, zb - .04, zb + .04)
    turn, v, r = Y.about(t, (0, P['hips'][1], zb), (0, P['hips'][1], zb + 1), (0, -1, 0))
    Y.frieze(t, 0, v, 0, .044, 'plain', (turn, .95))


m.painted(n0, belt)


def bracer(t):
    Y.bronze(t, t.wz.min(), t.wz.max())
    for q in (1, -1):
        e, w_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
        turn, v, r = Y.about(t, e, w_, (0, -1, 0))
        Y.frieze(t, 0, v, np.linalg.norm(w_ - e) * .56, .066, 'laurel', (turn, .30), (t.wx * q > 0) * 1.)


m.shell(lambda c: lo((c.fo - .22) * 24, (.96 - c.fo) * 24, c.arm), .040, B2, O2, mat='metal', trim_r=.018, relax=8, brush=bracer)

# ---------------------------------------------------------------- the mask: one smooth shell of marble with a keel, two slits of amber
MF = Form(m, lambda az, el: (lambda x, y, z, low, fr: m.HC + np.stack([x * .425 * (1 - .30 * low ** 1.3), y * np.where(y < 0, .475, .47) , z * .525], -1) * U
             - np.stack([0 * x, U * fr * (.075 * np.exp(-(np.asarray(az) / .16) ** 2) * smoothstep(np.asarray(el), -1.1, -.2) + .035 * np.exp(-((np.asarray(el) + .75) / .30) ** 2)), 0 * x], -1))(
    sin(az) * cos(el), -cos(az) * cos(el), sin(np.broadcast_arrays(np.asarray(el, float), np.asarray(az, float))[0]), smoothstep(-sin(np.broadcast_arrays(np.asarray(el, float), np.asarray(az, float))[0]), .0, 1.0), smoothstep(cos(az) * cos(el), .0, .7)), 144, 84)
EZ = lambda c: 151.5 + .26 * (c.ax - 4.6)
hole = lambda c: (np.sqrt(((c.ax - 4.9) / 3.45) ** 2 + ((c.z - EZ(c)) / 1.30) ** 2) - 1) * 1.1
MF.shell(lambda c: lo(hole(c), (1.36 - c.aa) * 9, c.z - 139.0 - .06 * c.ax ** 1.4, 163 - c.z), .040, M2, O2, mat='bone', trim_r=.015, relax=1)


def mask(t):
    t.hollow = t.hollow * .25                                                 # the brim shades it already
    c = m.HC
    Y.marble(t, c[2] - .6 * U, c[2] + .5 * U, 57, .6)
    x, z = np.abs(t.wx) / U, (t.wz - c[2]) / U
    fr = sst(-t.n[:, 1], .0, .3)
    Y.gold(t, t.soft(.0065 - np.abs(t.wx)) * fr * (z > -.45), .006)
    for i in range(3):                                                        # three lines sweep from the slit to the temple, like wind
        d, k = t._way(x, z, np.array([(.09 + .02 * i, -.255 - .075 * i), (.21, -.250 - .08 * i), (.33, -.155 - .07 * i), (.385, -.02 - .06 * i)]), False, 6)
        ln = t.soft((.013 * (1.1 - .7 * k) - d) * U) * fr
        t.paint((B1, O1, B1)[i], ln).raise_(-.004, ln)
    d = t._way(x, z, np.array([(0, -.36), (.05, -.355), (.085, -.365)]), False, 4)[0]
    t.shade(.9, t.soft((.010 - d) * U) * fr, B0)


_sh = MF.__class__._shell


def _fs(*a, **kw):
    n = len(m.parts)
    _sh(MF, *a, **kw)
    m.parts[n].brush(mask); m.parts[n].keep = .8


MF.__dict__['_shell'] = _fs
m.add(ball((.405 * U, .43 * U, .50 * U), 20, 12).move(*(m.HC + A(0, .015, 0) * U)).paint('#1c0c06').use('cloth').surface('smooth', 0, 0), 'head').keep = 0
m.eyes(GL, x=.215, z=(151.5 - 153.08) / 22.16, w=.158, h=.060, slant=.26, lift=.066)
hb = lathe([(.02 * U, .53 * U), (.25 * U, .49 * U), (.42 * U, .30 * U), (.475 * U, .02 * U), (.465 * U, -.22 * U), (.49 * U, -.40 * U), (.55 * U, -.52 * U), (.52 * U, -.535 * U), (.42 * U, -.40 * U)], 40, 2, 180)
hb.v[:, 1] *= 1.04
az_ = np.arctan2(hb.v[:, 0], -hb.v[:, 1])
hb.f = [f for f in hb.f if np.mean(np.abs(az_[list(f)])) > 1.20 or np.mean(hb.v[list(f), 2]) > .32 * U]

use_ = sorted({i for f in hb.f for i in f}); ix_ = {i: j for j, i in enumerate(use_)}
hb = Geo(hb.v[use_], [tuple(ix_[i] for i in f) for f in hb.f], mat='metal', sharp=180)


def back_(t):
    Y.bronze(t, m.HC[2] - .5 * U, m.HC[2] + .5 * U)
    turn, v, r = Y.about(t, m.HC, m.HC - UP, (0, 1, 0))
    Y.frieze(t, 0, v, .42 * U, .055, 'key', (turn, 2 * pi * .50 * U))


m.add(hb.move(*(m.HC + A(0, .02, 0) * U)).use('metal').paint(B2).surface('smooth').brush(back_), 'head').keep = .8

# ---------------------------------------------------------------- the hat: a broad round brim, on it the compass of the four winds, at its sides two small wings
HA = m.HC + A(0, .03, .235) * U
TILT = Matrix.Rotation(math.radians(-7), 3, 'X')
PR = np.array([(0, .400), (.10, .396), (.24, .370), (.36, .300), (.435, .200), (.475, .110), (.53, .055), (.62, .030), (.72, .020), (.84, .006), (.96, -.020), (1.07, -.055), (1.13, -.085)])


def hat(r, a, o=0.0):
    """Point on the upper side of the hat, r in heads from its middle, a round it (0 front)."""
    r, a = np.broadcast_arrays(np.asarray(r, float), np.asarray(a, float))
    z = pchip(PR[:, 0], PR[:, 1], np.clip(r, 0, 1.13).ravel()).reshape(r.shape) + .045 * cos(2 * a) * -1 * np.clip((r - .45) / .68, 0, 1) ** 1.6 + o
    p = np.stack([r * sin(a), -r * cos(a) * 1.02, z], -1) * U
    return HA + p @ np.array(TILT).T


def hatn(r, a):
    e = 1e-3
    d1, d2 = hat(r + e, a) - hat(np.maximum(r - e, 0), a), hat(r, a + e) - hat(r, a - e)
    n = np.cross(d1, d2); n = n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)
    return n * np.where(n[..., 2:3] < 0, -1, 1)


a_ = np.linspace(0, 2 * pi, 56, endpoint=False)
rr = [.0005, .10, .22, .34, .42, .47, .485, .50, .56, .64, .70, .705, .80, .90, .905, .98, 1.06, 1.12]
top = [hat(r, a_) for r in rr]
under = [hat(r, a_, -o) for r, o in ((1.135, .020), (1.115, .042), (.98, .045), (.80, .045), (.60, .045), (.47, .06))]
g = _stitch(top + under, False, 180)
if g.normals()[57][2] < 0:
    g.f = [f[::-1] for f in g.f]
g.p0 = np.concatenate([np.stack([r * sin(a_), -r * cos(a_), 0 * a_ + (1 if k_ < len(rr) else 0)], 1) for k_, r in enumerate(rr + [1.135, 1.115, .98, .80, .60, .47])] + [np.zeros((len(g.v) - 56 * (len(rr) + 6), 3))])


def compass(t):
    """The four winds: four great petals of marble and four small ones of gold between them, a wave that runs round the brim."""
    r, a = np.hypot(t.x, t.y), np.arctan2(t.x, -t.y)
    up = t.soft(t.z - .5)
    Y.bronze(t, m.HC[2] + .1 * U, m.HC[2] + .7 * U)
    t.paint(t.ramp(r, [(0, B3), (.45, B2), (.52, B1), (1.1, B2)]), up)
    k = r * U
    for n, off, r0, r1, wd, c in ((4, .5, .53, .80, .085, 'g'), (4, 0, .52, .90, .150, 'm')):
        b = ((a / (2 * pi) * n + off + .5) % 1 - .5) / n * 2 * pi * r
        q = (r - r0) / (r1 - r0)
        w = wd * np.maximum(np.sin(np.clip(q * .96 + .04, 0, 1) ** .62 * pi), 0) ** .8
        on = t.soft((w - np.abs(b)) * U) * (q > 0) * (q < 1) * up
        if c == 'g':
            Y.gold(t, on, .006)
        else:
            t.paint(t.ramp(q, [(0, M1), (.6, M3)]), on).raise_(.007, on)
            Y.gold(t, np.maximum(t.soft(.005 - np.abs(w - np.abs(b)) * U) * (q > -.02) * (q < 1.02), t.soft(.0045 - np.abs(b) * U) * (q > 0) * (q < .9)) * up, .007)
    Y.frieze(t, 0, k, 1.0 * U, .058, 'wave', ((a / (2 * pi)) % 1, 2 * pi * 1.0 * U), up)
    Y.gold(t, np.maximum(t.soft(.008 - np.abs(k - .495 * U)), t.soft(k - 1.10 * U)), .007)
    d = np.abs(((a / (2 * pi) * 8 + .5) % 1) - .5) / 8 * 2 * pi * k                                        # seams up the crown, the sign on its top
    Y.gold(t, t.soft(.005 - d) * (r > .20) * (r < .47) * up, .005)
    s_ = t.soft(.0055 - meander_square(t.x * U, t.y * U, .090 * U, t.px)) * up
    Y.gold(t, np.maximum(s_, t.soft(.005 - np.abs(k - .17 * U)) * up), .005)
    t.paint(t.ramp(r, [(.4, B0), (1.1, B1)]), (1 - up) * (r < 1.10))


m.add(g.use('metal').paint(B2).surface('smooth').brush(compass), 'head').keep = 1
for q, nm in ((1, '.L'), (-1, '.R')):
    o = hat(np.array(.56), np.array(q * 1.70), .0)
    m.bone('hw' + nm, o, o + A(q * .2, .5, .5) * U, 'head')
    m.add(small_wing(o, A(q * .90, -.25, .30), A(q * .30, .35, .90), 1.25 * U, -q * 62, 5), 'hw' + nm).keep = 1
    o = m.limb('shin' + nm, np.array([.80]), np.array([1.75]), np.array([.030 * U]))[0]
    m.bone('gw' + nm, o, o + A(q * .1, .5, .5) * U, 'shin' + nm)
    m.add(small_wing(o, A(q * .93, .28, .05), A(q * .20, .50, .95), 1.12 * U, -q * 74, 5), 'gw' + nm).keep = 1

# ---------------------------------------------------------------- the letter case on his back, the short cloak
bk = m.torso(np.array([pi]), 103.0, np.array([.26 * U]))[0]
cd = unit(A(1, 0, .22))
CS = lambda prof, seg=20: lathe([(r * U, z * U) for r, z in prof], seg, 2, 180).aim(bk, cd, UP)


def case(t):
    Y.marble(t, bk[2] - .2, bk[2] + .2, 5, .5)
    z = np.abs((t.w - bk) @ cd) / U
    t.paint(t.ramp(t.n[:, 2], [(-1, B1), (1, B3)]), t.soft((z - .48) * U))
    Y.gold(t, np.maximum(t.soft((.028 - np.abs(z - .48)) * U), t.soft((.030 - np.abs(z - .10)) * U)), .006)


m.add(CS([(0, -.74), (.10, -.72), (.165, -.62), (.165, -.50), (.140, -.46), (.140, .46), (.165, .50), (.165, .62), (.10, .72), (0, .74)]).paint(M2).use('bone').surface('smooth').brush(case), 'spine').keep = 1
n0 = len(m.parts)
m.cape((B0, '#8a4a20'), 2.45, .98, .92, 5, None, 132.5, inside=L1, bones=3, off=.20)
CZ, CL = m.M(A(0, 0, 1.325))[2], 2.45 * U


def cloth_(t):
    """The cloak: gold cloth, a key pattern along its hem, a lining of olive."""
    q = (CZ - t.wz) / CL
    t.shade(.25, sst(q, .1, 1.), '#a8480f')
    w = (.98 * .66 + .92 * np.clip(q, 0, 1) ** .8) * U
    out = sst(t.n[:, 1], -.05, .15)
    Y.frieze(t, t.wx, t.wz, CZ - CL * .885, .078, 'key', None, out)
    e = t.soft(.010 - (w - np.abs(t.wx)))
    Y.gold(t, e * out * .8, .004)
    for a_0 in (0,):                                                           # one sprig of olive in the middle of the back
        x, z = t.wx, (CZ - CL * .80) - t.wz
        z = t.wz - (CZ - CL * .76)
        st = t.soft(.006 - np.abs(x - .02 * sin(z * 12))) * (z > 0) * (z < .30)
        lf = np.zeros(len(t.w))
        for i in range(5):
            for s in (1, -1):
                cx, cz = x - s * .042, z - .045 - .055 * i - (.02 if s > 0 else 0)
                a, b = cx * s * .70 + cz * .71, -cx * s * .71 + cz * .70
                lf = np.maximum(lf, t.soft(.013 * (1 - (a / .040) ** 2) - np.abs(b)) * (np.abs(a) < .040))
        Y.gold(t, np.maximum(st, lf) * out, .004)


m.painted(n0, cloth_, .8)

# ---------------------------------------------------------------- the staff of the herald: two serpents wind up it and look at each other
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('staff', B(0, 0, 0), B(0, 0, 2.0), 'hand.R')
S_ = lambda g: m.add(g, 'staff')
SD = lambda prof, sg=16: lathe([(r * U, z * U) for r, z in prof], sg, 2, 180).aim(g_, ax, side)
SB, ST = 3.1, 3.5


def rod_(t):
    z = ((t.w - g_) @ ax) / U
    t.paint(t.ramp(z / 7 + .5, [(0, B0), (1, B2)]))
    for c in (-SB + .25, -.55, .55, 1.05):
        Y.gold(t, t.soft((.075 - np.abs(z - c)) * U), .006)


S_(SD([(0, -SB - .10), (.045, -SB), (.052, -SB + .3), (.050, 0), (.052, 2.4), (.056, ST), (.10, ST + .10), (.13, ST + .22), (.10, ST + .34), (0, ST + .40)]).paint(B1).use('metal').surface('smooth').brush(rod_)).keep = 1
SV = Stone()
VP = []
for s in (0, pi):
    q = np.linspace(0, 1, 26); b = q * 2 * pi * 1.75 + s
    rad = (.075 + .13 * sin(pi * q) ** 1.0 + .10 * q ** 3) * U
    P_ = g_ + np.outer(rad * cos(b), side) + np.outer(rad * sin(b), pn) + np.outer((1.35 + 2.15 * q) * U, ax)
    hd = P_[-1] + (ax * .16 - (P_[-1] - g_ - ax * ((P_[-1] - g_) @ ax)) / U * .35) * U
    P_ = np.vstack([P_, hd])
    SV.limb(P_, np.concatenate([np.interp(q, [0, .3, 1], [.026, .040, .046]), [.036]]) * U, k=.008, res=2)
    SV.egg(P_[-2] * .4 + hd * .6, .068 * U, k=.012)
    VP.append(spline(P_, 2))


def vipers(t):
    d = [np.linalg.norm(t.w[:, None] - p[None], axis=2).min(1) for p in VP]
    for i in (0, 1):
        Y.serpent(t, VP[i], .040 * U, (d[i] <= d[1 - i]) * 1., (O0, O1, O2, O3) if i == 0 else (B0, B1, B2, B3), .026, ax, 9.)


S_(SV.mesh(.0062, 2600, vipers, 'bone', O2)).keep = 0
c = B(0, 0, ST + .26)
for s in (1, -1):
    S_(small_wing(c + side * s * .06 * U, pn, side * s * 1.0 + ax * .30, .98 * U, s * 58, 5)).keep = 1

# ---- the ribbon: it is laid out along the wind (backwards, +Y); live() keeps it there however the staff turns
RT = B(0, 0, ST - .18)
NRB, RL = 8, 2.55
yy = np.linspace(0, 1, 46)
RP = RT + np.column_stack([.16 * sin(yy * 7.0) * yy ** .7, yy * RL, .20 * sin(yy * 9.0 + .3) * yy ** .8 + .30 * yy ** 1.4])
RB = m.chain('rib', [RP[int(i)] for i in np.linspace(0, 45, NRB + 1)], 'staff')


def ribbon(off, w0, ph, L=1.0):
    k = int(45 * L) + 1
    P = RP[:k] + np.column_stack([off * yy[:k], 0 * yy[:k], off * .7 * yy[:k]])
    q = np.linspace(0, 1, k)
    tw = .55 * sin(q * 8 + ph)
    N = np.column_stack([sin(tw) * .9 + .25, 0 * q, cos(tw)])
    w = w0 * np.interp(q, (0, .06, .75, .93, 1), (.45, 1, 1, .72, .10))
    g = sweep(P, N, w, .0055, 0, 12, 0, True, .8)
    g.col[:, :3] = ramp([(0, L0), (.35, L1), (1, L2)], g.t)
    g.tint(O2, smoothstep(np.abs(g.u), .70, .78))
    f = np.clip(g.t * L, 0, 1) * NRB
    W_ = {}
    for i, b in enumerate(RB):
        a = 1 if i == 0 else smoothstep(f, i - .5, i + .5); z = smoothstep(f, i + .5, i + 1.5) if i < NRB - 1 else 0
        W_[b] = a * (1 - z) * np.ones(len(g.v))
    t = sum(W_.values()); g.w = ('map', {b: v / t for b, v in W_.items()}, 0)
    m.add(g.use('cloth'))


ribbon(0, .062, 0); ribbon(.16, .040, 2.0, .72)
S_(ball((.085 * U,) * 3, 16, 10).move(*RT).paint(L1).use('cloth'))


# ---------------------------------------------------------------- posture and moves
HZ = m.bones['hips'][0][2]
AN = m.P['ankle'][2]


def cloak(p, lift=1.0, side=0.0):
    """The wind holds the cloak up."""
    for nm in ('capeL', 'capeM', 'capeR'):
        for i, k in enumerate((20, 16, 12)):
            p[f'{nm}{i + 1}'] = (k * lift, 0, side)
    return p


def staff(p, at, along, palm=(1, -.3, 0), pole=(-.8, .5, -.7), left=None, lpole=(.8, .7, -.4), W=None):
    m.hold(p, -1, at, along, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole, W)
    return p


def toe(z=0.0, turn=8, head=-8, breath=0.0):
    """He stands on the toes of his left foot; the right leg trails behind him, the wind does the rest."""
    p = m.stand(1, turn, 1.0, head)
    p['hips'] = dict(rot=(7, -4, turn - 4), loc=(.10 * U, -.05 * U, (.30 + z) * U))
    p['spine'] = (-2 - breath, 3, 2); p['chest'] = (-3 - breath, 4, 3); p['neck'] = (3, 0, head * .4); p['head'] = (-5, -2, head * .5)
    m.place(p, 'leg.L', (.10 * U, .06 * U, AN + .42 * U + z * .0), (.12, -1, 0), quat((38, 0, 8)))
    m.place(p, 'leg.R', (-.16 * U, 1.30 * U, AN + 1.62 * U + z * U), (-.20, -1, -.25), quat((66, 0, -10)))
    return cloak(p)


READY = staff(toe(), A(-.42, -.02, 1.10), (-.34, -.42, .84), (.9, -.4, 0), left=A(.44, -.30, 1.02), W=quat((-20, 25, -30)))
m.stance(READY)
BREATH = staff(toe(.055, 9, 0, 1.5), A(-.43, -.03, 1.165), (-.35, -.40, .84), (.9, -.4, 0), left=A(.46, -.32, 1.09), W=quat((-24, 25, -30)))


def wind(a, f, amp=1.0, cycles=2, yaw=0.0):
    """The ribbon streams with the wind, whatever the staff does; a wave runs down it."""
    t = 2 * pi * cycles * f / a.L
    a.turn(RB[0], quat((5 * amp * sin(t), 0, yaw + 4 * amp * cos(t))))
    for i, b in enumerate(RB[1:], 1):
        a._set(b, quat(((4 + 1.5 * i) * amp * sin(t - .75 * i), 0, (3 + 1.0 * i) * amp * sin(t * 1 - .9 * i + 1.0))))


# ---------------------------------------------------------------- effects: all of the clear stuff of wind
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


W0_, W1_, W2_ = '#ffe9b0', '#f6cf74', '#c98a2a'


def curl(R0, R1, a0, a1, w, n=44, h=0.0, al=.95):
    """A streak of wind in the plane x, y: from radius R0 to R1, bright in the middle, thin at both ends."""
    a = np.radians(np.linspace(a0, a1, n)); k = np.linspace(0, 1, n); R = R0 + (R1 - R0) * k
    ww = w * sin(pi * np.clip(k, .004, .996) ** .8) ** .8
    v, c = [], []
    for q, col, e in ((-1, W2_, .15), (-.35, W1_, .8), (.15, W0_, 1), (1, W2_, .05)):
        v.append(np.stack([(R + q * ww) * sin(a), -(R + q * ww) * cos(a), np.full(n, h) + 0 * k], 1)); c.append(np.tile(np.append(rgb(col), al * e), (n, 1)))
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(3) for i in range(n - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


def place(g, o, n, up):
    n = unit(n); up = unit(np.asarray(up, float) - n * np.dot(n, up)); x = np.cross(up, n)
    g.v = g.v @ np.array([x, up, n]) + np.asarray(o, float)
    return g


for i in range(4):                                                         # the step on the air: a small whirl under the foot
    o = A(0, 0, .02); n = fxb(f'fx_step{i}', o)
    for k in range(3):
        m.add(curl(.10, .34, 120 * k, 120 * k + 250, .045).move(*o), n)
    m.add(disc_ring(.40, .035, 48, W0_, W1_, .9, .3).move(*o), n)
END = A(0, -3.15, 1.15); LOOK = unit(A(0, .22, 1)); LUP = unit(FRONT - LOOK * (FRONT @ LOOK))
fxb('fx_cut', END, LOOK)                                                   # the blow: a great crescent and what it drags along
m.add(place(crescent(1.35, -100, 100, .42, GF, 56, .8), END + A(0, .55, 0), LOOK, FRONT), 'fx_cut')
m.add(place(crescent(1.05, -80, 85, .16, GF, 44, .9), END + A(0, .50, .10), LOOK, FRONT), 'fx_cut')
for i in range(3):                                                         # a whirl that opens from the point of the blow
    n = fxb(f'fx_whirl{i}', END, LOOK)
    for k in range(4):
        m.add(place(curl(.22 + .1 * i, 1.0 + .22 * i, 90 * k + 30 * i, 90 * k + 30 * i + 190, .095 - .015 * i, 40), END + LOOK * (.16 * i), LOOK, LUP), n)
fxb('fx_star', END, LOOK)
m.add(star(1.3, 8, .11, '#ffe9b0', '#f2b63c').aim(END + LOOK * .12, LOOK, LUP), 'fx_star')
FLY = []
for i in range(10):                                                        # small feathers torn off by the wind
    a = 2 * pi * i / 10 + .25
    FLY.append(unit(A(cos(a), sin(a) * .8, .30 + .4 * (i % 3))))
    n = fxb(f'fx_fea{i}', END)
    g = petal(END - FLY[-1] * .10, FLY[-1], unit(np.cross(FLY[-1], A(.3, 1, .2))), .22, .075, 30, bud(8, .4, .5, .6), .010, -.2, 8, 20)
    m.add(tone(g, [(0, O1), (.4, M2), (1, M3)], None, None).use('bone'), n)
GC = A(0, -.78, 1.12)                                                      # the disc of wind before him
GN = unit(A(0, -1, .20))
for i in range(3):
    n = fxb(f'fx_disc{i}', GC, GN)
    R = (1.02, .78, .52)[i]
    for k in range((5, 4, 3)[i]):
        q = 360 / (5, 4, 3)[i]
        m.add(place(curl(R * .62, R, q * k, q * k + 165, (.125, .105, .085)[i], 40), GC - GN * .05 * i, GN, UP), n)
    m.add(place(disc_ring(R + .06, .05, 72, W0_, W1_, .95, .25), GC - GN * .05 * i, GN, UP), n)
fxb('fx_wave', GC, GN)
m.add(place(disc_ring(1.1, .14, 72, '#ffe9b0', W2_, 1, .1), GC + GN * .1, GN, UP), 'fx_wave')
CC = A(.46, -.36, 1.42)                                                    # the letter of light he brings (a card for his master)
fxb('fx_letter', CC)
for sx, sz, a0_, y in ((.150, .215, .95, 0), (.118, .180, 1.0, -.004)):
    t = np.linspace(0, 2 * pi, 40, endpoint=False)
    o = np.column_stack([np.sign(cos(t)) * np.abs(cos(t)) ** .35 * sx, np.sign(sin(t)) * np.abs(sin(t)) ** .35 * sz])
    v = np.vstack([[0, y, 0], np.column_stack([o[:, 0], np.full(40, y), o[:, 1]])]) + CC
    c = np.vstack([[*rgb('#ffe9b0'), a0_], np.tile([*rgb(W2_ if y == 0 else W1_), a0_], (40, 1))])
    m.add(Geo(v, [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], c, mat='fx', sharp=180), 'fx_letter')
m.add(star(.42, 8, .10, '#ffe9b0', '#f2b63c').aim(CC + A(0, .01, 0), FRONT, UP), 'fx_letter')

# ---------------------------------------------------------------- idle: he hovers a hand above the ground
K = m.blink({}, 34, 72)
for i, (f0, f1) in enumerate(((0, 90),)):
    pt_ = tuple(A(.10 * U, -.02, .015))
    for f, rz, sc in ((0, 0, .72), (45, -180, .62), (90, -360, .72)):
        K.setdefault(f, {})['fx_step0'] = dict(scale=sc, loc=pt_)
m.play('idle', 90, {0: READY, 45: BREATH}, K, lambda a, f: (wind(a, f, 1.0, 2), a._set('fx_step0', quat((0, 0, -360 * f / 90 * 1)))), loop=True, step=2)
HIDE0 = {f: {'fx_step0': dict(scale=sc, loc=tuple(A(.10 * U, -.02, .015)))} for f, sc in ((0, .72),)}


def rest0(K, L, off, on):
    """The little whirl under his foot is there when a clip begins and ends."""
    at = tuple(A(.10 * U, -.02, .015))
    for f, sc in ((0, .72), (off, HIDDEN), (on, HIDDEN), (L, .72)):
        K.setdefault(f, {}).setdefault('fx_step0', {}).update(scale=sc, loc=at)
    return K


# ---------------------------------------------------------------- running on the air
TH = m.P['thigh'][2]


def run(lead, y, z, lean=16, reach_=1.0, yaw=None, x=0.0):
    """One long stride: the lead knee high in front, the other leg stretched out behind."""
    p = m.fight(lead, 0, .5, 10, lean, (0, 0))
    p['hips'] = dict(rot=(lean * .8, 0, (-lead * 10) if yaw is None else yaw), loc=(x, y, z))
    m.place(p, 'leg.L' if lead > 0 else 'leg.R', A(lead * .075 + x, y - .46 * reach_, TH + z - .47), (lead * .1, -1, .5), quat((-14, 0, 0)))
    m.place(p, 'leg.R' if lead > 0 else 'leg.L', A(-lead * .085 + x, y + .62 * reach_, TH + z - .46), (-lead * .1, -1, -.6), quat((78, 0, 0)))
    return cloak(p, 1.15 + lean / 60)


def off(v, y, z, x=0.0):
    return A(v[0] + x, v[1] + y, v[2] + z)


ATT, HIT = 78, 35
LW = quat((-10, 20, -40))
CROUCH = staff(cloak(m.fight(-1, .52, .75, 24, 18, (0, .3)), 1.1), A(-.50, .22, 1.02), (-.30, .55, .70), (.9, -.2, .1), left=A(.40, -.46, 1.16), W=LW)
S1 = staff(run(1, -.55, .26, 20), off(A(-.46, .22, 1.18), -.55, .26), (-.20, .80, .50), (1, 0, .1), (-1, .6, .1), off(A(.34, .30, 1.08), -.55, .26), W=LW)
S2 = staff(run(-1, -1.25, .52, 20), off(A(-.52, .12, 1.22), -1.25, .52), (-.30, .85, .42), (1, 0, .1), (-1, .6, .1), off(A(.36, -.44, 1.18), -1.25, .52), W=LW)
S3 = staff(run(1, -1.95, .46, 18), off(A(-.54, .20, 1.36), -1.95, .46), (-.62, .74, .24), (.8, .4, .1), (-1, .5, .3), off(A(.40, -.36, 1.24), -1.95, .46), W=LW)
CUT = staff(run(1, -2.45, .16, 24, .9, 26), off(A(-.02, -.62, 1.10), -2.45, .16), (.42, -.90, .06), (.2, -.2, -1), (-1, .1, -.5), off(A(.48, .26, 1.04), -2.45, .16), W=LW)
PASS = staff(run(-1, -3.05, .06, 14, .9, 48), off(A(.34, -.40, 1.06), -3.05, .06), (.92, .30, .16), (.2, -.2, -1), (-.6, -.3, -.8), off(A(.46, .30, 1.10), -3.05, .06), W=LW)
SKID = staff(cloak(m.fight(-1, .72, 1.15, 52, 6, (0, -3.05 / U + .2)), 1.2), off(A(.10, -.42, 1.02), -3.05, -.12), (.86, -.30, .40), (.2, -.3, -.9), (-.7, 0, -.8), off(A(.44, .30, 1.02), -3.05, -.10), W=LW)
BACK1 = staff(run(1, -1.75, .85, -6, .75), off(A(-.46, -.22, 1.20), -1.75, .85), (-.10, -.10, 1), (1, -.2, 0), (-1, .5, -.4), off(A(.46, -.28, 1.20), -1.75, .85), W=LW)
BACK2 = staff(run(-1, -.50, .55, -4, .6), off(A(-.44, -.12, 1.14), -.50, .55), (-.24, -.24, .94), (1, -.3, 0), (-1, .5, -.4), off(A(.46, -.28, 1.12), -.50, .55), W=LW)
K = rest0(m.blink({}, 70), ATT, 9, ATT - 9)
for i, (f, y, z, x) in enumerate(((14, -.98, .30, .07), (20, -1.70, .56, -.07), (26, -2.38, .48, .07))):
    n = f'fx_step{i + 1}'
    show(K, n, (f - 2, .3, (x, y, z), (0, 0, 0)), (f + 2, 1.35, (x, y, z), (0, 0, -90)), (f + 7, 1.6, (x, y, z - .03), (0, 0, -170)), (f + 12, 0, (x, y, z - .05), (0, 0, -230)))
show(K, 'fx_cut', (HIT - 3, .35, (0, .35, .05), (0, 0, 80)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.18, (0, -.18, 0), (0, 0, -34)), (HIT + 9, 1.28, (0, -.30, 0), (0, 0, -52)), (HIT + 12, 0, (0, -.34, 0), (0, 0, -60)))
for i in range(3):
    show(K, f'fx_whirl{i}', (HIT - 1 + i, .25, (0, 0, 0), (0, 0, 0)), (HIT + 5 + i, 1.05, (0, 0, .04), (0, 0, -120)), (HIT + 13 + i, 1.30, (0, 0, .12), (0, 0, -235)), (HIT + 19 + i, .2, (0, 0, .3), (0, 0, -330)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.1), (HIT + 7, 0))
for i, d in enumerate(FLY):
    s_ = 1.1 + .35 * (i % 3)
    show(K, f'fx_fea{i}', (HIT, .4, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.3, tuple(d * .9 * s_), (70, 30 * i, 60)), (HIT + 18, 1.2, tuple(d * 1.3 * s_ + A(0, 0, .1)), (140, 30 * i, 150)), (HIT + 28, 0, tuple(d * 1.5 * s_), (210, 30 * i, 240)))
m.play('attack', ATT, {8: CROUCH, 10: CROUCH, 15: S1, 21: S2, 28: S3, 31: S3, HIT: CUT, 40: PASS, 45: SKID, 49: SKID, 58: BACK1, 67: BACK2}, K, lambda a, f: wind(a, f, 1.0 + .7 * sin(pi * f / ATT), 4), step=1, hit=HIT)

# ---------------------------------------------------------------- defend: the staff whirls to a disc of wind
DEF, GA, GB = 68, 14, 48
SET = staff(cloak(m.fight(1, .40, .95, 26, 6, (0, .35)), 1.5), A(-.02, -.46, 1.14), (-.95, .05, .30), (0, -1, 0), (-1, .1, -.7), A(.40, -.30, 1.26), W=quat((-50, 10, -40)))
PUSH = staff(cloak(m.fight(1, .56, 1.0, 28, 12, (0, .55)), 1.9), A(-.02, -.38, 1.08), (-.95, .05, .30), (0, -1, 0), (-1, .1, -.7), A(.40, -.22, 1.20), W=quat((-50, 10, -40)))
AXW = Vector(unit(A(0, -1, .20)))


def spin(a, f):
    """Between the guard times the staff turns in the open hand, 5 full turns."""
    k = float(pchip([0, GA - 4, GA + 4, GB - 6, GB + 5, DEF], [0, 0, .7, 4.3, 5, 5], float(f)))
    if 1e-4 < k < 4.9999:
        a.turn('staff', Quaternion(AXW, 2 * pi * k) @ a.d('staff').to_quaternion())
    wind(a, f, 1.0 + .6 * sin(pi * f / DEF), 3)


K = rest0(m.blink({}, 30, 60, shut=.4), DEF, 9, DEF - 9)
for i in range(3):
    s_ = (-1, 1, -1)[i]
    show(K, f'fx_disc{i}', (GA - 5 + i, .2, (0, 0, 0), (0, 0, 0)), (GA + 2 + i, 1.06, (0, 0, 0), (0, s_ * 130, 0)), (23, 1.0, (0, 0, 0), (0, s_ * 250, 0)), (31, 1.10, (0, .08, 0), (0, s_ * 380, 0)), (39, 1.0, (0, 0, 0), (0, s_ * 510, 0)), (GB, 1.0, (0, 0, 0), (0, s_ * 640, 0)), (GB + 7 - i, .1, (0, 0, 0), (0, s_ * 740, 0)))
show(K, 'fx_wave', (30, .4), (36, 1.3), (41, 1.65), (44, 0))
for i, d in enumerate(FLY):
    b_ = GC - END
    show(K, f'fx_fea{i}', (30, .4, tuple(b_), (0, 0, 0)), (38, 1.1, tuple(b_ + d * A(1, .5, .9) * .9), (70, 30 * i, 60)), (50, 0, tuple(b_ + d * A(1, .6, .9) * 1.4), (160, 30 * i, 170)))
m.play('defend', DEF, {11: SET, 27: SET, 31: PUSH, 38: SET, GB: SET}, K, spin, step=1, guard=(GA, GB))

# ---------------------------------------------------------------- summon: he comes running down the wind and holds up the letter
SUM = 60
D1 = staff(run(1, 1.30, 1.10, 8, .9), off(A(-.48, .10, 1.24), 1.30, 1.10), (-.30, .50, .80), (1, 0, .1), (-1, .5, -.1), off(A(.38, .24, 1.10), 1.30, 1.10), W=LW)
D2 = staff(run(-1, .85, .80, 8, .9), off(A(-.48, .02, 1.22), .85, .80), (-.30, .45, .82), (1, 0, .1), (-1, .5, -.1), off(A(.38, -.40, 1.20), .85, .80), W=LW)
D3 = staff(run(1, .38, .42, 6, .85), off(A(-.48, -.02, 1.18), .38, .42), (-.32, .20, .90), (1, 0, .1), (-1, .5, -.1), off(A(.40, .10, 1.10), .38, .42), W=LW)
LAND = staff(toe(-.10, 6, 0, -5), A(-.44, -.06, 1.00), (-.36, -.42, .84), (.9, -.4, 0), left=A(.44, -.30, 1.05), W=quat((-60, 0, -20)))
SHOW = staff(toe(.06, 4, 6, 5), A(-.46, -.02, 1.16), (-.42, -.40, .82), (.9, -.4, 0), left=A(.40, -.34, 1.34), lpole=(1, .3, -.6), W=quat((-150, 0, -10)))
SHOW['head'] = (-6, 0, 14)
K = rest0(m.blink({}, 52), SUM, 1, 29)
K[0]['fx_step0'] = dict(scale=HIDDEN, loc=(0, 0, .5))
for i, (f, x, y, z) in enumerate(((3, .07, .87, 1.12), (11, -.08, .43, .82), (19, .07, -.04, .44))):
    show(K, f'fx_step{i + 1}', (f, .4, (x, y, z), (0, 0, 0)), (f + 5, 1.4, (x, y, z), (0, 0, -90)), (f + 11, 1.65, (x, y, z - .02), (0, 0, -170)), (f + 16, 0, (x, y, z - .04), (0, 0, -230)))
show(K, 'fx_letter', (31, .1, (0, 0, -.10), (0, 0, 120)), (36, 1.15, (0, 0, .02), (0, 0, 0)), (40, 1.0, (0, 0, .04), (0, 0, -8)), (47, 1.05, (0, 0, .14), (0, 0, 10)), (53, 0, (0, .1, .75), (0, 0, 190)))
for i, d in enumerate(FLY):
    b_ = A(0, 0, .55) - END
    show(K, f'fx_fea{i}', (25, .4, tuple(b_), (0, 0, 0)), (33, 1.0, tuple(b_ + d * .7), (70, 30 * i, 60)), (46, 0, tuple(b_ + d * 1.05), (160, 30 * i, 170)))
m.play('summon', SUM, {0: D1, 4: D1, 11: D2, 19: D3, 27: LAND, 36: SHOW, 46: SHOW, SUM: READY}, K, lambda a, f: wind(a, f, 1.0 + .5 * sin(pi * f / SUM), 3))



if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=-38, pitch=-3, zoom=1.22, shift=(.06, -.03)), ao_tint='#8a3a10')
