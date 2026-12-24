"""Blockard, Stack Builder: a grim giant who wears his fortress. Cyan armour of great fitted blocks, a helmet built like a keep with a crown of
battlements over two narrow amber eyes, a portcullis of steel for a beard, a tower on each shoulder, a heavy mantle, and a war hammer whose head
is one huge cube. He strikes the ground, and a tower stands where his rival stood.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('blockard', 'Blockard, Stack Builder', H=2.7, build='big', attribute='EARTH', type='Arcade Warrior', deck='Arcade', level=6, atk=2400, defense=2000,
          range='melee', reach=3.4, accent='#ffc53a',
          lore='He raised the last fortress of a world that was switched off. When no one came to storm it, he went looking.')
U = m.U
C0, C1, C2, C3 = '#063f5c', '#0b7aa6', '#22c0ea', '#7be6ff'              # cyan in clear steps
K0, K1, K2 = '#0a0d13', '#171d28', '#333e50'
ST, ST2 = '#c3d0de', '#5f7086'                                          # pale steel
AM, AM2 = '#ffb81f', '#fff0b8'
GL = 'glow:' + AM

m.hands(left=135, right=135)
m.suit(K1)
rnd = np.random.default_rng(4)


# ---------------------------------------------------------------- blocks
def cube(size, col=C2, plates='', inset=.70, light=None, bev=None):
    """One bevelled block about the origin; plates: faces that carry a raised panel, out of 'xXyYzZ' (capital = positive side)."""
    sx, sy, sz = np.broadcast_to(np.asarray(size, float), 3) * U
    b = bev * U if bev else .11 * min(sx, sy, sz)
    dark, lit = tuple(mix(col, C0 if col != ST else ST2, .60)), tuple(mix(col, '#ffffff', .06))
    g = block((sx, sy, sz), 1, b, 2, sharp=50)
    g.grad(dark, lit, 'z')
    out = [g.use('bone').surface('smooth')]
    S = (sx, sy, sz)
    for f in plates:
        k = 'xyz'.index(f.lower())
        s = 1 if f.isupper() else -1
        d = [q * inset for q in S]
        d[k] = .06 * U
        p = [0, 0, 0]
        p[k] = s * (S[k] / 2 + .004 * U)
        q = block(d, 1, .022 * U, 2, sharp=50).move(*p)
        if light and f in light:
            out.append(q.grad(AM, AM2, 'z').use(GL))
        else:
            out.append(q.grad(tuple(mix(col, C0 if col != ST else ST2, .25)), tuple(mix(col, '#ffffff', .16)), 'z').use('bone').surface('smooth'))
    return out


def put(parts, bone, at, up=UP, face=FRONT, **kw):
    """Stand a block at a point: its top along `up`, its front (-y) to `face`."""
    for g in parts:
        m.add(g.aim(at, unit(up), face), bone, **kw)


def merlons(bone, at, up, hx, hy, w, h, n=3, col=C2, face=FRONT, bev=.030):
    """Battlements round the rim of a square tower top: n blocks on every side."""
    z = unit(up); y = -(np.asarray(face, float) - z * (np.asarray(face, float) @ z)); y = unit(y); x = np.cross(y, z)
    k = np.linspace(-1, 1, n)
    spots = {(round(a_, 3), round(b_, 3)) for a_ in k for b_ in k if max(abs(a_), abs(b_)) > .99}
    for a_, b_ in sorted(spots):
        put(cube((w, w, h), col, bev=bev), bone, np.asarray(at) + (x * a_ * (hx - w / 2) + y * b_ * (hy - w / 2) + z * h / 2) * U, up, face)


# ---------------------------------------------------------------- the helmet: a keep with a crown of battlements
F = m.helm((C0, C1, C2), eye=AM, trim=ST2, slant=.42, slit=1.0, crest=False, holes=False, brow_=(C0, C1), visor=lambda c: ramp([(0, K0), (1, K2)], (c.z - 139) / 12), wide=1.02)
H = m.HC
h_ = lambda x, y, z: H + A(x, y, z) * U
TL = A(0, -.05, 1)
put(cube((1.08, 1.16, .135), C2, bev=.045), 'head', h_(0, -.045, .225), TL)                            # the overhang that throws the shadow
put(cube((.96, 1.04, .10), C0, bev=.03), 'head', h_(0, -.03, .125), TL)
put(cube((.96, 1.04, .30), C1, 'xXY', .74, bev=.05), 'head', h_(0, -.02, .43), TL)
put(cube((1.06, 1.14, .12), C2, bev=.04), 'head', h_(0, -.02, .62), TL)
merlons('head', h_(0, -.02, .665), TL, .53, .57, .22, .20, 3, C2)
put(cube((.62, .70, .12), C0, bev=.04), 'head', h_(0, -.02, .70), TL)
for x, w, h in ((0, .085, .20), (.26, .060, .15), (-.26, .060, .15)):       # lit loopholes
    put([block((w * U, .05 * U, h * U), 1, .022 * U, 2, sharp=50).grad(AM, AM2, 'z').use(GL)], 'head', h_(x, -.548, .43), TL)
for q_ in (1, -1):                                                       # cheek walls down to the jaw
    put(cube((.17, .62, .62), C1, 'X' if q_ > 0 else 'x', .70, bev=.045), 'head', h_(q_ * .475, .06, -.20))
    put(cube((.19, .22, .70), C2, bev=.045), 'head', h_(q_ * .455, -.27, -.24), A(q_ * .05, 0, 1))
for x, L, w in ((0, .92, .150), (.165, .80, .135), (-.165, .80, .135), (.318, .62, .120), (-.318, .62, .120)):       # the beard: a portcullis
    y = -.515 + .16 * abs(x)
    put(cube((w, .13, L), ST, bev=.036), 'head', h_(x, y - .035, -.20 - L / 2), A(0, -.10, 1))
    put(cube((w * .74, .10, .11), ST2, bev=.030), 'head', h_(x, y - .035 + L * .10, -.20 - L - .045), A(0, -.10, 1))
for z, w in ((-.235, .84), (-.52, .72)):
    for q_ in (1, -1):
        put(cube((w / 2 + .02, .11, .105), ST2, bev=.030), 'head', h_(q_ * w / 4, -.578 + .035 * (z < -.4) + .035, z), A(0, -.10, 1), unit(FRONT + A(q_ * .17, 0, 0)))
    put(cube((.13, .10, .13), ST, bev=.030), 'head', h_(0, -.610 + .035 * (z < -.4), z), A(0, -.10, 1))

# ---------------------------------------------------------------- body: a wall of few, large, fitted blocks
m.shell(lambda c: lo(c.z - 94, 132 - c.z - .12 * np.maximum(c.ax - 11, 0) ** 1.3, c.trunk + 1.5), .045, lambda c: ramp([(0, C0), (1, C1)], (c.z - 95) / 36), None, mat='bone', relax=10)


def on(a, z, off):
    p = m.torso(np.array([float(a)]), float(z), np.array([off * U]))[0]
    n = A(sin(a), -cos(a), 0)
    return p, n


CH = m.P['chest']
zc = lambda z: float(m.M(A(0, 0, z / 100))[2])
yf, yb = on(0, 121, .02)[0][1], on(pi, 121, .02)[0][1]
for q_ in (1, -1):                                                       # collar walls: they carry the head like a gate house
    put(cube((.24, .92, .30), C1, 'X' if q_ > 0 else 'x', .7, bev=.045), 'chest', A(q_ * .50 * U, (yf + yb) / 2, zc(134.5)), A(q_ * -.10, 0, 1))
    p = A(q_ * .375 * U, yf - .10 * U, zc(122.8))
    put(cube((.735, .30, .56), C2, 'y', .74, bev=.060), 'chest', p, A(0, .12, 1), unit(FRONT + A(q_ * .20, 0, 0)))
    put(cube((.30, .62, .50), C1, 'X' if q_ > 0 else 'x', .7, bev=.05), 'chest', A(q_ * .735 * U, (yf + yb) / 2 - .02 * U, zc(119.5)), A(q_ * .06, 0, 1))
put(cube((1.12, .20, .22), C0, bev=.045), 'chest', A(0, yf - .02 * U, zc(131.2)), A(0, .25, 1))
put(cube((1.16, .20, .30), C1, 'Y', .74, bev=.045), 'chest', A(0, yb + .05 * U, zc(132.4)), A(0, -.18, 1))
put(cube((.21, .16, .40), K2, 'y', .66, 'y', bev=.04), 'chest', A(0, yf - .27 * U, zc(122.6)), A(0, .12, 1))   # the lit keystone
for i, (z, w, col) in enumerate(((112.6, .60, C1), (105.6, .56, C2))):      # two courses of belly blocks, broken bond
    y0 = on(0, z, .0)[0][1]
    xs = ((-.5, w), (.5, w)) if i == 0 else ((0, w), (-1, w * .80), (1, w * .80))
    for x, ww in xs:
        k = abs(x) * w
        put(cube((ww - .012, .24, .325), col if x else C2 if i == 0 else C1, 'y' if i == 0 else '', .74, bev=.042), 'spine', A(x * (w if i == 0 else w * .90) * U, y0 - .055 * U + .19 * k ** 2 * U, zc(z)), UP, unit(FRONT + A(x * .42, 0, 0)))
    for q_ in (1, -1):
        p, n = on(q_ * 1.45, z, .05)
        put(cube((.52, .20, .325), C0 if i else C1, bev=.042), 'spine', p, UP, n)
        p, n = on(q_ * 2.60, z, .06)
        put(cube((.56, .20, .325), C1 if i else C0, bev=.042), 'spine', p, UP, n)

# ---------------------------------------------------------------- shoulders: a tower on each side, the hammer side higher
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    s_ = m.P['shoulder'] * [q_, 1, 1]
    big = 1.16 if q_ < 0 else 1.04
    up_ = unit(A(q_ * .20, 0, 1))
    b = lambda x, y, z: s_ + (A(q_, 0, 0) * x + A(0, 1, 0) * y + up_ * z) * U
    X = 'X' if q_ > 0 else 'x'
    sx, sy = .84 * big, .98 * big
    put(cube((sx * 1.08, sy * 1.06, .16), ST2, bev=.045), 'upper' + n_, b(.31, 0, -.21), up_)
    put(cube((sx, sy, .52 * big), C2, X + 'yY', .74, bev=.060), 'upper' + n_, b(.31, 0, .14), up_)
    zt = .14 + .26 * big
    put(cube((sx * 1.10, sy * 1.08, .13), C1, bev=.045), 'upper' + n_, b(.31, 0, zt + .05), up_)
    merlons('upper' + n_, b(.31, 0, zt + .10), up_, sx * .55, sy * .54, .235 * big, .20 * big, 3, C2)
    put(cube((sx * .62, sy * .66, .10), K2, 'Z', .60, 'Z', bev=.03), 'upper' + n_, b(.31, 0, zt + .12), up_)       # a signal fire inside the battlements
    put([block((.05 * U, .10 * U, .26 * U), 1, .022 * U, 2, sharp=50).grad(AM, AM2, 'z').use(GL)], 'upper' + n_, b(.31 + sx / 2 + .035, 0, .14), up_)
    # upper arm, forearm
    e_, w_ = m.P['elbow'] * [q_, 1, 1], m.P['wrist'] * [q_, 1, 1]
    d = unit(e_ - s_)
    f = unit(FRONT - d * (FRONT @ d))
    put(cube((.66, .68, .42), C1, 'yY', .72, bev=.055), 'upper' + n_, s_ + (e_ - s_) * .66, d, f)
    d = unit(w_ - e_)
    f = unit(FRONT - d * (FRONT @ d))
    L = np.linalg.norm(w_ - e_) / U
    put(cube((.56, .58, .34), K2, bev=.06), 'fore' + n_, e_, d, f)
    put(cube((.72, .72, .18), C0, bev=.05), 'fore' + n_, e_ + (w_ - e_) * .20, d, f)
    put(cube((.66, .66, L * .60), C2, 'xXyY', .72, bev=.055), 'fore' + n_, e_ + (w_ - e_) * .55, d, f)
    put(cube((.72, .72, .14), ST, bev=.045), 'fore' + n_, e_ + (w_ - e_) * .90, d, f)
    o_ = np.cross(d, f); o_ = o_ if o_[0] * q_ > 0 else -o_
    put([block((.08 * U, .05 * U, .26 * U), 1, .022 * U, 2, sharp=50).grad(AM, AM2, 'z').use(GL)], 'fore' + n_, e_ + (w_ - e_) * .55 + o_ * .385 * U, d, o_)

# ---------------------------------------------------------------- mantle, long split coat, a kilt of fitted plates
step = lambda u: 1 - .075 * (int(np.floor((u + 1) * 3.5 + 1e-6)) % 2)
m.cape((C0, C1), 4.35, 1.62, .80, 5, ST, 131.5, inside=K1, hem=step, off=.34)
c0, c1, _ = m.bones['capeM2']                                            # a seal of blocks that rides on the mantle: the back is what the player sees
c_ = (c0 + c1) / 2 + A(0, .15, .10) * U
nb_ = unit(A(0, 1, .22))
for x, z, w, h, col, lt in ((0, 0, .34, .34, K2, 'y'), (0, .40, .98, .19, ST, None), (0, -.40, .98, .19, ST, None), (.40, 0, .19, .58, ST2, None), (-.40, 0, .19, .58, ST2, None)):
    put(cube((w, .15, h), col, 'y' if lt else '', .70, lt, .040), 'capeM2', c_ + (A(x, 0, 0) + unit(UP - nb_ * nb_[2]) * z) * U, unit(UP - nb_ * nb_[2]), nb_)
CL, CF = 2.70, .92
m.skirt(100, CL, CF, gap=1.05, pleats=7, col=(C0, C1), inside=K1, off=.05, deep=.045, trim=ST, nb=12, seg=88)
for aa, wd in ((.42, .50), (-.42, .50), (1.18, .62), (-1.18, .62), (1.98, .66), (-1.98, .66), (2.78, .66), (-2.78, .66)):
    b = int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12
    p0, n = on(aa, 100, .0)
    for i, col in enumerate((C1, C2, C1)):
        d_ = .20 + .350 * i
        out_ = CF * 1.06 * (1 - (1 - d_ / CL / 1.3) ** 1.7) + .115
        put(cube((wd + .055 * i, .17, .335), col, 'y' if i == 1 else '', .72, None, .045), f'sk{b}' if d_ < 1.0 else f'sk{b}b', p0 + n * out_ * U - UP * (d_ - .06) * U, UP + n * .20, n)
m.panel(0, 99.0, 2.30, .50, (K0, K1), ST, off=.17, tip=0, flare=.06, inside=K0)
m.belt(100.8, .20, .085, K1, ST2, thick=.040)
p, n = on(0, 100.8, .17)
put(cube((.50, .19, .36), C2, 'y', .70, 'y', .05), 'hips', p)
for q_ in (1, -1):
    p, n = on(q_ * .62, 100.8, .15)
    put(cube((.24, .15, .28), ST, bev=.045), 'hips', p, UP, n)

# ---------------------------------------------------------------- legs like pillars, heavy square boots
m.shoes(K2, K0, shaft=.55, trim=None)
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    kn, an = m.P['knee'] * [q_, 1, 1], m.P['ankle'] * [q_, 1, 1]
    th = m.P['thigh'] * [q_, 1, 1]
    d = unit(an - kn)
    L = np.linalg.norm(an - kn) / U
    at = lambda t: kn + (an - kn) * t + A(0, .02, 0) * U
    put(cube((.60, .62, L * .60), C2, 'yY' + ('X' if q_ > 0 else 'x'), .74, bev=.060), 'shin' + n_, at(.50), -d)
    put(cube((.70, .72, .17), C0, bev=.050), 'shin' + n_, at(.84), -d)
    put(cube((.68, .70, .15), C1, bev=.050), 'shin' + n_, at(.17), -d)
    put(cube((.46, .22, .40), C2, 'y', .70, bev=.050), 'shin' + n_, kn + A(0, -.25, .06) * U, -d)
    t_ = unit(kn - th)
    put(cube((.58, .58, .50), C1, 'y' + ('X' if q_ > 0 else 'x'), .74, bev=.055), 'thigh' + n_, th + (kn - th) * .62 + A(q_ * .01, -.02, 0) * U, -t_)
    f = unit((m.P['toe'] - m.P['ankle']) * [q_, 1, 0])
    fo = an * [1, 1, 0]
    put(cube((.56, 1.14, .20), C1, bev=.055), 'foot' + n_, fo + f * .38 * U + UP * .125 * U, UP, f)
    put(cube((.52, .58, .30), C2, 'Z', .64, bev=.060), 'foot' + n_, fo + f * .26 * U + UP * .32 * U, UP, f)
    put(cube((.52, .24, .17), ST, bev=.045), 'foot' + n_, fo + f * .90 * U + UP * .115 * U, UP, f)

# ---------------------------------------------------------------- the hammer, built along the grip of the right hand
g_, ax, pn = m.grip[-1]
side = unit(np.cross(ax, pn))
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
m.bone('hammer', B(0, 0, 0), B(0, 0, 1.2), 'hand.R')
DN, UPZ, HD = -4.20, 2.05, 1.42                                          # shaft down and up from the hand, side of the head
m.add(rod(np.array([B(0, 0, DN), B(0, 0, -1), B(0, 0, UPZ)]), .080 * U, 16, 6).paint(K2).use('bone'), 'hammer')
for z, r, h, col in ((DN, .125, .17, ST), (-1.62, .100, .10, ST), (.42, .100, .10, ST), (-.60, .092, .07, ST), (1.02, .130, .20, C1)):
    put(cube((r * 2, r * 2, h), col, bev=.03), 'hammer', B(0, 0, z), ax, pn)
HC = B(0, 0, UPZ + .10)
hq = lambda g: [m.add(x.aim(HC, ax, pn), 'hammer') for x in g]
hq(cube((HD, HD, HD), C2, 'zZ', .60, bev=.13))
for f_, (x, y) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):           # every face of the great cube: a deep frame, a square of light
    o = np.array([x, y, 0]) * (HD / 2 + .012) * U
    nrm = A(x, y, 0)
    for w, t, col, mt in ((.98, .07, C1, 'bone'), (.66, .10, K2, 'bone'), (.40, .13, None, GL)):
        g = block((w * U, t * U, w * U), 1, .030 * U, 2, sharp=50)
        g = g.grad(AM, AM2, 'z') if col is None else g.grad(tuple(mix(col, '#000000', .15)), tuple(mix(col, '#ffffff', .18)), 'z')
        g = g.use(mt)
        m.add((g.rot(0, 0, math.degrees(math.atan2(x, -y))).move(*o)).aim(HC, ax, pn), 'hammer')
for x in (1, -1):                                                        # steel corners
    for y in (1, -1):
        for z in (1, -1):
            g = block((.32 * U,) * 3, 1, .055 * U, 2, sharp=50).grad(ST2, ST, 'z').move(*(A(x, y, z) * (HD / 2 - .115) * U))
            m.add(g.use('bone').aim(HC, ax, pn), 'hammer')


# ---------------------------------------------------------------- effects: real blocks, dust, squares of light
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def square(R, w, c0, c1, a0=1.0, a1=0.0, k=8):
    """A flat square ring with soft corners in the XY plane."""
    a = np.linspace(0, 2 * pi, 4 * k * 2, endpoint=False)
    s = lambda r: np.stack([r * np.sign(cos(a)) * np.abs(cos(a)) ** .32, r * np.sign(sin(a)) * np.abs(sin(a)) ** .32, 0 * a], 1)
    n = len(a)
    v = np.vstack([s(R), s(R - w * .25), s(R - w)])
    c = np.vstack([np.tile([*rgb(c0), a0], (2 * n, 1)), np.tile([*rgb(c1), a1], (n, 1))])
    return Geo(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)], c, 'fx', 180)


TG = A(0, -3.30, 0)                                                     # where the tower rises
z, TOW = 0, []
for i, (s, h, t) in enumerate(((1.10, .62, 0), (.92, .60, 9), (.76, .56, -7), (.60, .50, 11), (.42, .42, -5))):
    n = fxb(f'fx_tow{i}', TG + UP * z)
    for g in cube((s / U, s / U, h / U), (C1, C2, C1, C2, C3)[i], 'xXyY' + ('Z' if i == 4 else ''), .62, 'xXyY' if i in (1, 3) else None, .06 / U):
        m.add(g.rot(0, 0, t).move(*(TG + UP * (z + h / 2))), n)
    TOW.append(z); z += h
fxb('fx_sq', TG + UP * .04)
m.add(square(1.25, .40, '#fff3c4', AM).move(*(TG + UP * .04)), 'fx_sq')
SM = A(-.02, -1.72, .03)                                                 # where the hammer lands
fxb('fx_smash', SM)
m.add(square(1.0, .34, '#ffffff', '#35d0f2').move(*SM), 'fx_smash')
m.add(star(1.05, 6, .16, '#ffffff', '#ffe08a').move(*(SM + UP * .05)), 'fx_smash')
fxb('fx_line', SM)                                                       # the crack of light that runs from the hammer to the tower
g = Geo(np.array([[-.10, 0, .03], [.10, 0, .03], [.16, -.8, .03], [-.05, -.9, .03], [.05, -1.65, .03], [-.13, -1.65, .03]]), [(0, 3, 2, 1), (3, 5, 4, 2)], np.array([[*rgb('#fff3c4'), .95]] * 6), 'fx', 180)
m.add(g.move(*(SM * [1, 1, 0])), 'fx_line')
BIT = []
for i in range(10):
    a = 2 * pi * i / 10 + .2
    n = fxb(f'fx_bit{i}', TG + UP * .12)
    s = .10 + .05 * (i % 3)
    for g in cube((s / U,) * 3, (C2, C1, C3, AM)[i % 4] if i % 4 < 3 else ST, bev=.014 / U):
        m.add(g.move(*(TG + UP * .12)), n)
    BIT.append(A(cos(a), sin(a), 0) * (1.0 + .35 * (i % 3)) + UP * (1.0 + .4 * (i % 2)))
WY, WAL = -1.28, []                                                      # the wall: three rows, broken bond
BW, BH = .60, .52
for r in range(3):
    nc = 4 if r % 2 == 0 else 5
    for c in range(nc):
        half = r % 2 and c in (0, 4)
        w = BW / 2 if half else BW
        x = ((c - 1.5) * BW) if r % 2 == 0 else (-2 * BW + BW * c + (BW / 4 if c == 0 else -BW / 4 if c == 4 else 0))
        o = A(x, WY + .10 * x * x, r * BH)
        n = fxb(f'fx_w{r}{c}', o)
        col = (C2, C1, C2, C3)[(r * 2 + c) % 4] if not half else C0
        for g in cube(((w - .02) / U, .36 / U, (BH - .015) / U), col, 'yY', .66, 'y' if (r, c) in ((1, 2),) else None, .045 / U):
            m.add(g.rot(0, 0, math.degrees(math.atan(.20 * x))).move(*(o + UP * BH / 2)), n)
        WAL.append((n, r, c, x))
fxb('fx_hit', A(0, WY - .28, .95))
m.add(square(.95, .26, '#ffffff', AM).aim(A(0, WY - .28, .95), FRONT, UP), 'fx_hit')
m.add(star(.8, 4, .16, '#ffffff', '#ffe08a').aim(A(0, WY - .30, .95), FRONT + UP * .4, UP), 'fx_hit')


# ---------------------------------------------------------------- posture and moves
def grip(p, at, along, two=True, palm=(0, 0, -1), pole=(-.8, .4, -.7), lpole=(.8, .3, -.7), gap=1.15, lpalm=None):
    """Right hand at a point with the hammer head along `along`; the left takes the shaft below it."""
    al = unit(along)
    m.hold(p, -1, at, al, palm, pole)
    if two:
        m.hold(p, 1, np.asarray(at, float) - al * gap * U, al, lpalm or tuple(-np.asarray(palm, float)), lpole)
    return p


def rest(turn=6, lift=0.0, chest=(-2, 3, 5), head=-4):
    """The hammer stands beside him like a standard; the left fist hangs heavy."""
    p = m.stand(1, turn, 1.25, head, arms=.62)
    p['chest'] = chest
    p['neck'] = (8, 0, 0)
    p['hips']['loc'] = tuple(np.array(p['hips']['loc']) + A(0, 0, lift * U))
    m.hold(p, -1, A(-1.26, -.44, 3.71 * U), (0, 0, 1), (.35, -1, 0), (-1, .5, -.5))
    m.place(p, 'arm.L', np.array(m._D(p, 'chest') @ Vector(m.P['shoulder'])) + A(1.10, -.42, -1.80) * U, (.9, .8, -.1))
    p['hand.L'] = (-6, 8, 0)
    return p


READY = rest()
m.stance(READY)
BREATH = rest(5, .028, (-5, 3, 6), -7)
m.play('idle', 96, {0: READY, 48: BREATH}, m.blink({}, 36, 80), loop=True, step=3)

ATT, HIT = 76, 36
LIFT = grip(m.fight(1, .30, 1.0, 18, 4, (0, .10)), A(-.42, -.52, 1.62), (-.35, .10, 1), palm=(.2, -1, 0))
HIGH = grip(m.fight(1, .22, 1.05, 12, -10, (0, .20)), A(-.16, -.06, 2.42), (-.05, .90, .50), palm=(0, .5, -.9), pole=(-1, -.2, .2), lpole=(1, -.3, .2), gap=1.0)
HIGH['head'] = (6, 0, 4)
DOWN = grip(m.fight(1, .92, 1.25, 10, 26, (0, -.75)), A(-.06, -1.06, .70), (.02, -.64, -.77), palm=(0, .6, -.8), pole=(-1, .2, .1), lpole=(1, .2, .1), gap=1.0)
DOWN['head'] = (-34, 0, 4)
PULL = grip(m.fight(1, .40, 1.05, 16, 8, (0, -.15)), A(-.38, -.66, 1.38), (-.30, -.42, .85), palm=(.2, -1, -.2))
K = m.blink({}, 60)
show(K, 'fx_smash', (27, .3), (30, 1.25), (34, 1.55, (0, 0, 0)), (39, 0))
show(K, 'fx_line', (28, (1, .05, 1)), (31, (1, 1, 1)), (40, (1, 1, 1)), (46, (.05, 1, 1)))
K['x'] = 0; del K['x']
show(K, 'fx_sq', (29, .4), (33, 1.1), (44, 1.0), (50, 1.4), (54, 0))
for i in range(5):                                                      # block on block shoots up; later the tower sinks back, top first
    t = 30 + i * 1.5
    t0 = int(round(t))
    zz = -TOW[i] - .02
    show(K, f'fx_tow{i}', (t0, (1.05, .06, 1.05), (0, 0, zz)), (t0 + 2, (1.0, 1.12, 1.0), (0, 0, .06)), (t0 + 4, 1, (0, 0, 0)), (54 - i, 1, (0, 0, 0)), (62 - i, (1, .05, 1), (0, 0, zz)))
for i, d in enumerate(BIT):
    show(K, f'fx_bit{i}', (31, .5, (0, 0, 0), (0, 0, 0)), (38, 1.2, tuple(d * [.65, .65, 1.15]), (120, 50 * i, 60)), (46, 1.1, tuple(d * [1.0, 1.0, .75]), (250, 90 * i, 130)), (54, .9, tuple(d * [1.2, 1.2, 0] - A(0, 0, .04)), (360, 120 * i, 180)), (60, 0, tuple(d * [1.25, 1.25, 0] - A(0, 0, .04)), (360, 120 * i, 180)))
m.play('attack', ATT, {9: LIFT, 18: HIGH, 22: HIGH, 27: DOWN, 42: DOWN, 58: PULL}, K, hit=HIT)

DEF, GA, GB = 68, 18, 48


def brace(at, lean=8, z=1.46):
    p = m.fight(1, .62, 1.18, 18, lean, at)
    grip(p, A(-.30, -.58, z), (-.42, -.12, 1), palm=(.2, -1, 0), gap=1.05)
    return p


UPW, SHOVE = brace((0, .05)), brace((0, .22), 13, 1.42)
K = m.blink({}, 30, 60, shut=.35)
for n, r, c, x in WAL:
    t = 7 + 3 * r + (c * 7 + r * 3) % 4
    kick = .13 * math.exp(-(x / .7) ** 2) * (1 if r else .5)
    show(K, n, (t, 1, (0, 0, 2.3)), (t + 4, 1, (0, 0, -.0)), (t + 5, 1, (0, 0, .05), (0, 0, 0)), (t + 7, 1, (0, 0, 0)), (28, 1, (0, 0, 0)), (31, 1, (0, kick, 0), (-3 * kick * 20, 0, 0)), (37, 1, (0, 0, 0), (0, 0, 0)),
         (GB + 2 * (2 - r), 1, (0, 0, 0), (0, 0, 0)), (GB + 6 + 2 * (2 - r), .9, (x * .25, -.10, .30), (20, 30 * (c - 1.5), 0)), (GB + 11 + 2 * (2 - r), 0, (x * .4, -.15, .1), (50, 60 * (c - 1.5), 0)))
show(K, 'fx_hit', (27, .3), (31, 1.15), (36, 1.5), (38, 0))
m.play('defend', DEF, {9: LIFT, 16: UPW, 27: UPW, 31: SHOVE, 37: UPW, GB: UPW}, K, guard=(GA, GB))

# summon: he kneels over the buried hammer, tears it out of the ground, and plants it beside him; his eyes light up at the blow
SUM = 63
BURY = grip(m.fight(1, .98, .95, 8, 24, (0, .10)), A(-.06, -.66, 1.02), (.02, -.45, -.89), palm=(0, .85, -.5), pole=(-1, .2, .1), lpole=(1, .2, .1), gap=.95)
BURY['head'] = (14, 0, 0)
TEAR = grip(m.fight(1, .30, 1.0, 14, -4, (0, .05)), A(-.30, -.62, 1.62), (-.40, -.05, 1), palm=(.2, -1, 0))
ALOFT = rest(6, .02, (-7, 2, 4), -8)
m.hold(ALOFT, -1, A(-1.26, -.44, 4.72 * U), (0, .06, 1), (.35, -1, 0), (-1, .5, -.5))
SLAM = rest(6, -.05, (3, 3, 5), 0)
dim = dict(scale=(1, .12, 1))
K = {0: {'eye.L': dim, 'eye.R': dim}, 38: {'eye.L': dim, 'eye.R': dim}, 42: {'eye.L': dict(scale=(1.05, 1.5, 1)), 'eye.R': dict(scale=(1.05, 1.5, 1))}, 50: {'eye.L': dict(scale=1), 'eye.R': dict(scale=1)}}
back = SM * -1 + A(-1.26, -.44, .03)
show(K, 'fx_smash', (39, .25, tuple(back)), (43, 1.2, tuple(back)), (48, 1.7, tuple(back)), (53, 0, tuple(back)))
for i, d in enumerate(BIT):                                              # rubble that leaps up when the hammer comes free
    o = -TG + A(-.02, -1.05, -.05)
    show(K, f'fx_bit{i}', (13, .4, tuple(o), (0, 0, 0)), (20, 1.1, tuple(o + d * [.45, .45, 1.0]), (100, 50 * i, 60)), (28, 1.0, tuple(o + d * [.75, .75, .6]), (220, 90 * i, 120)), (35, .8, tuple(o + d * [.9, .9, 0]), (300, 110 * i, 160)), (41, 0, tuple(o + d * [.95, .95, 0]), (300, 110 * i, 160)))
m.play('summon', SUM, {0: BURY, 11: BURY, 22: TEAR, 33: ALOFT, 36: ALOFT, 40: SLAM, 46: SLAM, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 25, 5), ('body', 155, 25), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=-5, zoom=1.15), ao=0 if '--draft' in sys.argv else .4, ao_tint='#0a3a52')
