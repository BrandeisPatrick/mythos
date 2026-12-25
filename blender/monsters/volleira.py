"""Volleira, Spike Ace: a tall, slim captain in orange and white kit, behind the mask of a crane: a long beak, a dark band over the eyes and a crest of
three rows of feathers. Long plumes grow from her sleeves and open like wings when she leaves the floor. The ball comes back down as a comet.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('volleira', 'Volleira, Spike Ace', H=2.0, build=dict(mix=.10, wide=.90, legs=1.10, jaw=0.0, heads=7.9, arm=.93), deck='Sports', role='small',
          attribute='WIND', type='Winged Warrior', level=4, atk=1800, defense=1200, accent='#ffb14a', range='ranged',
          lore='She leaves the floor before the ball is thrown, and those who watch forget to count how long she stays. '
               'What falls out of the light above her has scorched the ground of every court she ever led a team across.')
U, P = m.U, m.P
O0, O1, O2, O3 = '#9c3a08', '#e2640f', '#f88a28', '#ffc887'              # the team orange, dark to light
W0, W1 = '#cfcbd6', '#fffaf2'
INK, INK1, INK2 = '#1b1a2c', '#2f2e48', '#4b4a6c'                       # the one dark trim
G1 = '#f0b23a'
EYE = '#ffd84a'
V = lambda x, y, z: A(x, y, z) * U
deg_ = math.radians


def sq_(v, p):
    return np.sign(v) * np.abs(v) ** p


def pod(r, e=.55, seg=28, n=12, flat_=.8):
    """A smooth pillow: a ball that leans towards a box (e = 1 ball, .3 box)."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    rows = [np.array([[0, 0, -r[2]]])]
    for t in np.linspace(-pi / 2, pi / 2, n + 1)[1:-1]:
        c = sq_(cos(t), flat_)
        rows.append(np.stack([r[0] * c * sq_(cos(a), e), r[1] * c * sq_(sin(a), e), np.full(seg, r[2] * sq_(sin(t), flat_))], 1))
    return _stitch(rows + [np.array([[0, 0, r[2]]])], False, 180)


def turn_(prof, seg=32, res=2):
    return lathe([(r * U, z * U) for r, z in prof], seg, res, 180)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=6, section=None, sharp=180):
    return _ring(R, r, min(seg, 36), min(sides, 6), section, sharp)


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides."""
    for q_ in ('.L', '.R'):
        a = np.linspace(0, 2 * pi, n, endpoint=False)
        Q, c_ = m.limb(limb + q_, np.full(n, t), a, off * U), m.limb(limb + q_, np.full(n, t), a, 0)
        mid = np.median(c_, 0)
        d_ = np.linalg.norm(Q - mid, axis=1)                             # a ray may meet the other leg: keep the ring on its own
        Q = mid + (Q - mid) * np.minimum(1, 1.15 * np.median(d_) / d_)[:, None]
        for _ in range(3):
            Q = (np.roll(Q, 1, 0) + Q * 2 + np.roll(Q, -1, 0)) / 4
        N = Q - Q.mean(0)
        m.add(cord(Q, N / np.linalg.norm(N, axis=1, keepdims=True), r * U, flat_, True, None, col, 8, mat), limb + q_)


def plume(o, d, nr, L, W, cols, tip=None, bend=14, cup=-.16, thick=.026, tipat=.76, n=12, sides=12):
    """One big feather with a round end: colour along its length, a dark or pale tip with a clean border, a raised shaft."""
    t, w = bud(n, .30, .42, .60)
    if tip:                                                              # a pair of rows where the tip begins
        x = np.array([tipat - .004, tipat + .004])
        w = np.concatenate([w, np.interp(x, t, w)]); t = np.concatenate([t, x])
        i = np.argsort(t); t, w = t[i], w[i]
    g = petal(o, d, nr, L * U, W * U, bend, (t, w), thick * U, cup, sides, 0, .020 * U)
    k = np.concatenate([np.repeat(t, sides), [0, 1]])
    g.col[:, :3] = ramp([(0, cols[0]), (.45, cols[1]), (1, cols[2])], k)
    g.tint(tuple(mix(cols[2], '#ffffff', .4)), .75 * (np.abs(g.u) < .06) * g.top)
    if tip:
        g.tint(tip, (k > tipat) * 1.0)
    g.sharp = 181                                                        # marks a part that must not be thinned
    return g.use('skin')


FO, FW = (O0, O1, O2), (W0, W1, W1)

# ---------------------------------------------------------------- the kit
m.hands(left=62, right=26, spread=.5)
m.shell(lambda c: lo((c.fo - .60) * 24, hi(c.arm, c.hand)), .006, (INK1, INK2), None, mat='skin', relax=1)
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
m.shell(lambda c: lo(c.headless, 139.8 - c.z, (1.0 - c.sh) * 37, np.where(c.arm > -3, (1.0 - c.fo) * 24, 9)), .026,
        lambda c: ramp([(0, O0), (.5, O1), (1, O2)], .34 + .30 * smoothstep(c.z, 40, 130) + .22 * np.where(c.leg > 0, leg_out(c), -c.y / 14)), None, mat='cloth', relax=14,
        lift=lambda c: .010 + .025 * smoothstep(c.z, 60, 78) * smoothstep(c.z, 101, 90) * (c.arm < 0) + .012 * np.exp(-((c.up - .98) / .10) ** 2) * (c.arm > 0) * (1 + cos(c.up * 60)))
front = lambda c: smoothstep(-c.y, -4, 6)
low_ = lambda c: 111.0 - 2.4 * np.exp(-(c.ax / 6.0) ** 2) * front(c)
top_ = lambda c: 133.8 - c.z - .10 * np.maximum(c.ax - 7, 0) ** 1.35
yoke = lambda c: 124.0 + .55 * np.maximum(c.ax - 3, 0) * front(c) + 4.6 * (1 - front(c))
m.shell(lambda c: lo(c.z - low_(c), top_(c), c.trunk + .5), .066, lambda c: ramp([(0, O1), (.6, O2), (1, O2)], (c.z - 108) / 18), W1, mat='bone', trim_r=.018, relax=14)
m.shell(lambda c: lo(c.z - yoke(c), top_(c) + .4, c.trunk + .5), .100, (W0, W1), INK1, mat='bone', trim_r=.014, relax=8, hides=False)
for z, h, o_, c in ((107.6, .24, .046, INK1), (103.2, .24, .056, O2)):
    m.belt(z, h, o_, c, None, thick=.030, mat='bone')
m.skirt(98.5, .66, .15, pleats=4, deep=.0, off=.105, col=(O1, O2), trim=W1, inside=INK1, line=True, seg=56, thick=.044, hem=lambda a: 1 - .10 * cos(a) + .14 * cos(2 * a))      # the long hem of the jersey
m.belt(98.8, .16, .088, W1, None, thick=.038, mat='skin')

# ---- the captain's number, in front and large on the back
def number(o, n, up, s, bone):
    up = unit(up - n * (up @ n)); sd = np.cross(up, n)
    k = lambda g, z: g.aim(o + n * z * U, n, up)
    for grow, h, col in ((.055, .030, INK1), (0, .062, W1)):               # stem, flag and foot, white with a dark edge
        for a0, L, w, x, y in ((0, .66, .150, .04, 0), (44, .30, .130, -.17, .42), (90, .36, .115, .04, -.60)):
            d = up * cos(deg_(a0)) + sd * sin(deg_(a0))
            m.add(pod(((w + grow) * s * U, h * U, (L + grow) * s * U), .45, 20, 8, .45).aim(o + (sd * x + up * y) * s * U, d, n).paint(col).use('bone'), bone)


p, nn, w = m.spot(0, 116.6)
number(p + nn * .070 * U, unit(nn), UP, .34, 'chest')
p, nn, w = m.spot(0, 118.5, True)
number(p + nn * .078 * U, unit(nn), UP, .54, 'chest')

# ---- a high dark collar in two rolls, like the throat of the bird
a = np.linspace(0, 2 * pi, 48, endpoint=False)
zc = lambda z: m.M(A(0, 0, z / 100))[2]
R_ = [np.stack([r_ * 1.06 * U * sin(a), P['neck'][1] - r_ * .95 * U * cos(a) - .02 * U, zc(z_) - dp * U * np.maximum(cos(a), 0) ** 2], 1)
      for r_, z_, dp in ((.30, 143.5, 0), (.345, 143.8, 0), (.36, 143.0, 0), (.355, 141.0, 0), (.375, 138.8, .02), (.44, 136.6, .06), (.54, 134.8, .12), (.56, 133.9, .14), (.50, 133.6, .14))]
g = rings(R_)
g.col[:, :3] = ramp([(0, INK2), (.5, INK1), (1, INK)], np.repeat(np.linspace(0, 1, 9), 48))
cw = smoothstep(np.repeat(np.arange(9.), 48), 1.5, 5)
g.w = ('map', {'chest': cw, 'neck': 1 - cw}, 0)
m.add(g.use('skin'))
m.add(cord(R_[7], np.stack([sin(a), -cos(a), 0 * a], 1), .030 * U, 1, True, None, W1, 8, 'bone'), 'chest')

# ---------------------------------------------------------------- the mask of the crane
HS = _helm_shape(m, keel=.045, muzzle=.045, wide=.94, brow=.018, top=.545, jaw=.26)
F = Form(m, HS, 90, 52)
HC = m.HC
band = lambda c: 1.0 - ((c.z - 150.9 - .30 * c.ax - .012 * c.ax ** 2) / (2.9 - 1.5 * smoothstep(c.aa, .3, 1.5))) ** 2 - np.maximum(c.aa / 1.62, 0) ** 6
F.shell(lambda c: c.z - 140.6, .050, lambda c: ramp([(0, W0), (.5, W1), (1, W1)], (c.z - 141) / 12), None, mat='bone', relax=3)
F.shell(lambda c: lo(145.4 + .20 * c.ax + 1.6 * smoothstep(c.aa, .8, 2.4) - c.z, c.z - 140.8), .070, (INK1, INK1), None, mat='bone', relax=3, hides=False, sink=.05)
F.shell(lambda c: 3.0 * band(c), .078, (INK, INK1), None, mat='bone', relax=3, hides=False, sink=.06)
F.shell(lambda c: lo(c.z - 155.4 - .38 * c.ax * front(c) + 2.2 * np.exp(-(c.ax / 1.5) ** 2) * front(c) + 5.0 * (1 - front(c)), 9), .086, lambda c: ramp([(0, O1), (.5, O2), (1, O2)], (c.z - 152) / 12), G1, mat='bone', trim_r=.013, relax=3, hides=False, sink=.06)


def on_mask(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        out = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            out[i] = h[0] + h[1] * lift * U
        return out
    return f


for q, n in ((1, '.L'), (-1, '.R')):                                     # two narrow amber lights in the dark band
    ez, ex = m.H - U + (152.0 - 142) / 22.16 * U, q * .200 * U
    c = on_mask(.08)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    w, h = .112, .036
    e1, e2 = cos(t) * w, np.where(sin(t) > 0, .55, 1.0) * sin(t) * h * (1 - .42 * cos(t))
    for k, cc, l, mt in ((1.25, O1, .082, 'glow:' + O1), (1.0, EYE, .096, 'glow:' + EYE), (.52, '#ffffff', .110, 'glow:#ffffff')):
        o = np.stack([ex + q * e1 * k * U, ez + (e2 * k + .44 * e1 * k) * U], 1)
        m.add(onto(flat(o, .006 * U, .003 * U, 3), on_mask(l), 0).paint(cc).use(mt), 'eye' + n)

# the beak: long, slender, a little bent, with the line of the mouth
bk = spline(np.array([HC + V(0, -.40, -.115), HC + V(0, -.62, -.150), HC + V(0, -.98, -.225), HC + V(0, -1.34, -.325), HC + V(0, -1.58, -.420)]), 7)
k_ = np.linspace(0, 1, len(bk))
rw, rh = .140 * (1 - k_) ** .85 + .012, .130 * (1 - k_) ** .78 + .012
g = tube(bk, np.stack([rw, rh], 1) * U, 22, 1, up=(0, 0, 1), sharp=180)
kk = np.clip((HC[1] - .40 * U - g.v[:, 1]) / (1.18 * U), 0, 1)
g.col[:, :3] = ramp([(0, '#c07a16'), (.40, '#f2b540'), (.66, '#d9861c'), (1, INK1)], kk)
m.add(g.use('metal'), 'head')
for q in (1, -1):
    m.add(cord(bk[2:-2] + np.outer(q * rw[2:-2] * U * .99, A(1, 0, 0)) - A(0, 0, .012 * U), np.tile(A(q, 0, 0), (len(bk) - 4, 1)), .010 * U * (1 - .6 * k_[2:-2]), .8, False, None, INK1, 6, 'bone'), 'head')
    h = bk[6] + V(q * .088, 0, .062)
    m.add(ball((.012 * U, .042 * U, .014 * U), 10, 6).move(*h).paint(INK).use('bone'), 'head')
m.add(cord(bk[1] + np.stack([.143 * cos(a), 0 * a - .02 * sin(a), .134 * sin(a)], 1) * U, np.stack([cos(a), 0 * a, sin(a)], 1), .020 * U, 1, True, None, INK, 8, 'bone'), 'head')
for q in (1, -1):                                                        # round gold studs where the crest is held
    o, e = HC + V(q * .415, .06, .02), unit(A(q, .02, .10))
    m.add(turn_([(0, -.04), (.115, -.04), (.130, .01), (.105, .045), (.075, .035), (0, .030)]).aim(o, e, UP).paint(W1).use('bone'), 'head')
    m.add(ball((.070 * U, .070 * U, .045 * U), 18, 10).aim(o + e * .03 * U, e).paint(G1).use('metal'), 'head')

# the crest: three rows of feathers that lie back from the crown
for j, (n, th, sp, el, L, W, cols, tip, bend) in enumerate(((5, 1.14, .60, -.12, 1.12, .32, FW, INK1, 10), (5, .84, .56, .20, 1.42, .33, FO, W1, 16), (5, .52, .50, .56, 1.70, .33, FW, INK1, 26))):
    b = m.bone(f'crest{j}', HC + V(0, .30, .20 + .12 * j), HC + V(0, 1.10, .25 + .35 * j), 'head')
    m.soft.append(dict(bones=[b], w=.50, gain=.8, amp=1.8, phase=j * .9, most=26))
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        f_ = (i - (n - 1) / 2) / ((n - 1) / 2) * sp
        o = m.scalp(pi + f_, th, .050 * U)
        d = unit(A(sin(pi + f_) * (.62 + .06 * j), -cos(pi + f_), el))
        k = 1 - .30 * (f_ / sp) ** 2
        m.add(plume(o - d * .10 * U + UP * .012 * U * (i % 2), d, unit(unit(o - HC) + UP * .5), L * k, W, cols, tip, bend), b)

b = m.bone('crest3', HC + V(0, -.05, .50), HC + V(0, .45, .85), 'head')      # two short rows that begin on the brow and lie over the dome
m.soft.append(dict(bones=[b], w=.55, gain=.35, amp=.8, phase=2.4, most=12))
for n, th, sp, el, L, W, cols, tip, bend in ((5, .02, 1.0, .62, .84, .32, FO, INK1, 30), (4, .42, .62, .92, .74, .29, FW, O1, 46)):
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        f_ = (i - (n - 1) / 2) / ((n - 1) / 2)
        o = m.skull(np.array(f_ * .62 * sp), np.array(1.30 - th - .10 * f_ ** 2), .085 * U)
        d = unit(A(f_ * .42, 1, el))
        m.add(plume(o, d, unit(unit(o - HC) + UP * .6), L * (1 - .16 * f_ ** 2), W, cols, tip, bend, -.24, tipat=.74), b)

# ---------------------------------------------------------------- shoulders: a small round cap over a fan of short feathers
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    c = P['shoulder'] * [q, 1, 1] + V(q * -.01, 0, .06)
    for j, (cnt, L, W, cols, tip, dz) in enumerate(((5, .74, .30, FW, INK1, .0), (4, .52, .28, FO, None, .06))):
        for i in range(cnt):
            b0 = deg_(-68 + 136 * i / (cnt - 1))
            d = unit(A(q * cos(b0), sin(b0), -.62))
            m.add(plume(c + V(0, 0, .10 + dz) + d * .06 * U, d, unit(UP + d * .5), L * (1 - .10 * abs(sin(b0))), W, cols, tip, 26, -.2, tipat=.70, n=9), 'upper' + n)
    e = unit(A(q * .45, 0, 1))
    m.add(turn_([(0, .18), (.13, .165), (.225, .09), (.255, .0), (.235, -.03), (0, -.03)], 32).aim(c + V(q * .02, 0, .14), e, FRONT).grad(O1, O2, 'z').use('bone'), 'upper' + n)
    m.add(ring(.250 * U, .020 * U).aim(c + V(q * .02, 0, .145), e, FRONT).paint(W1).use('bone'), 'upper' + n)

# ---------------------------------------------------------------- arms: long sleeves, a smooth guard, and the plumes that open like a wing
m.shell(lambda c: lo((c.fo - .10) * 24, (.92 - c.fo) * 24, c.arm), .058, lambda c: ramp([(0, W1), (1, W0)], c.fo), None, mat='bone', relax=8)
cuff('fore', .125, .070, O1, .026); cuff('fore', .905, .064, O1, .026)
m.shell(lambda c: lo((c.up - .46) * 29, (.60 - c.up) * 29, c.arm + 1), .048, (W0, W1), None, mat='bone', relax=8)
NF, WAX = 6, {}
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    E_, W_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_); p_ = unit(A(q, 0, 0) - d * (d[0] * q)); b_ = unit(np.cross(d, p_)); b_ = b_ if b_[1] > 0 else -b_
    ax = np.cross(-d, b_)                                                # turning about it opens the fan
    WAX[q] = unit(ax)
    for i in range(NF):
        t = .04 + .84 * i / (NF - 1)
        o = E_ + (W_ - E_) * t + b_ * .095 * U + p_ * (.035 - .012 * i) * U
        th = deg_(34 + 9 * i)
        fd = -d * cos(th) + b_ * sin(th)
        bn = m.bone(f'wf{i}{n}', o, o + fd * .5 * U, 'fore' + n)
        L = (.78, 1.00, 1.20, 1.36, 1.45, 1.40)[i]
        m.add(plume(o - fd * .06 * U, fd, p_ + b_ * .05, L, .33, FW if i % 2 == 0 else (O1, O2, O2), INK1 if i % 2 == 0 else W1, 8, -.10, n=11), bn)

# ---------------------------------------------------------------- legs: a white blade down the thigh, great round knee guards, long guards on the shins
for q in (1, -1):                                                        # a white stripe down the outside of each leg
    n = '.L' if q > 0 else '.R'
    t_ = np.linspace(.10, .86, 14)
    Q = m.limb('thigh' + n, t_, np.full(14, -1.45), .046 * U); C_ = m.limb('thigh' + n, t_, np.full(14, -1.45), 0)
    Q[1:-1] = (Q[:-2] + Q[1:-1] * 2 + Q[2:]) / 4
    g = sweep(Q, Q - C_, .110 * U * np.minimum(1, .4 + 6 * np.minimum(np.linspace(0, 1, 14), 1 - np.linspace(0, 1, 14))), .028 * U, -.20, 16)
    m.add(g.paint(W1).tint(INK1, smoothstep(np.abs(g.u), .84, .90)).use('bone'), 'thigh' + n)
m.shell(lambda c: lo((c.sh - .17) * 37, (.95 - c.sh) * 37, c.leg), .058, lambda c: ramp([(0, W1), (.7, W1), (1, W0)], c.sh), None, mat='bone', relax=8, lift=lambda c: .030 * smoothstep(c.sh, .5, .15))
cuff('shin', .185, .098, O1, .030); cuff('shin', .925, .064, O1, .028)
k0 = len(m.parts)
m.shoes(O1, W1, shaft=None, trim=None)
for g in m.parts[k0:]:                                                   # court shoes, fuller than the kit's
    g.v = g.v + g.normals() * (.026 * U * smoothstep(g.v[:, 2], .02 * U, .10 * U))[:, None]
m.add(ball(.128 * U, 20, 12).move(*P['ankle']).paint(INK2).use('bone'), 'foot.L', mirror=True)
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n, np.array([.01]), np.array([0.]), np.array([.03 * U]))[0]
    e = unit(FRONT + UP * .08)
    for r_, z_, col in ((.285, .0, (INK, INK1)), (.250, .055, (W0, W1))):
        m.add(turn_([(0, .11), (.45 * r_, .10), (.82 * r_, .06), (r_, -.01), (.93 * r_, -.05), (0, -.05)], 30).scale(1, 1.22, 1).aim(o + e * z_ * U, e, UP).grad(col[0], col[1], 'z').use('bone'), 'shin' + n)
    m.add(pod((.055 * U, .030 * U, .15 * U), .7, 18, 10).aim(o + e * .150 * U, UP - e * e[2], e).paint(O2).use('bone'), 'shin' + n)
    o = m.limb('shin' + n, np.array([.56]), np.array([0.]), np.array([.066 * U]))[0]
    m.add(pod((.050 * U, .026 * U, .36 * U), .7, 18, 10).aim(o, unit(P['knee'] - P['ankle']) * [q, 1, 1], FRONT).paint(O1).use('bone'), 'shin' + n)

# ---------------------------------------------------------------- the tail of the bird: long feathers from the belt, over the back
TF = (0, .52, -.52, 1.0, -1.0)
for i, f_ in enumerate(TF):
    aa = pi + f_
    r_ = A(sin(aa), -cos(aa), 0)
    o = m.torso(np.array([aa]), 98.0, np.array([(.17 + .015 * (i % 2)) * U]))[0]
    L = 2.05 - .42 * abs(f_)
    d = unit(-UP + r_ * .34)
    pts = [o, o + d * L * .5 * U, o + d * L * U]
    m.bone(f'tf{i}', pts[0], pts[1], 'hips'); m.bone(f'tf{i}b', pts[1], pts[2], f'tf{i}')
    m.soft.append(dict(bones=[f'tf{i}', f'tf{i}b'], w=.50, gain=.6, amp=1.8, phase=i * .8, axis=(cos(aa), sin(aa), 0), most=28))
    for dz, L_, W_f, cols, tip in ((0, L, .46, FW, INK1), (.05, L * .58, .40, FO, W1)):
        g = plume(o + r_ * dz * U, d, r_, L_, W_f, cols, tip, 10, -.18, .030, .78, 16, 14)
        t_ = g.t * L_ / L
        u, u2 = smoothstep(t_, .02, .22), smoothstep(t_, .34, .66)
        g.w = ('map', {'hips': 1 - u, f'tf{i}': u * (1 - u2), f'tf{i}b': u * u2}, 0)
        m.add(g)
m._sk.append(('tf', [pi + f_ for f_ in TF], 8))


# ---------------------------------------------------------------- the ball: eighteen cushioned panels, three to a side
def volley(R):
    out = {}
    for f in range(6):
        ax = np.eye(3)[f % 3] * (1 if f < 3 else -1)
        e1 = np.eye(3)[(f + 1) % 3]; e2 = np.cross(ax, e1)
        for s in range(3):
            nu, nv = 10, 6
            u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij')
            x = u * .985; y = (-1 + (2 * s + 1) / 3 + v * (1 / 3 - .015))
            d = ax + e1 * np.tan(x * pi / 4)[..., None] + e2 * np.tan(y * pi / 4)[..., None]
            d /= np.linalg.norm(d, axis=-1, keepdims=True)
            e = np.maximum(np.abs(u) ** 10, np.abs(v) ** 5)
            V_ = (d * (R * (1 - .045 * e))[..., None]).reshape(-1, 3)
            i = np.arange(nu * nv).reshape(nu, nv)
            Fc = [(i[a_, b], i[a_ + 1, b], i[a_ + 1, b + 1], i[a_, b + 1]) for a_ in range(nu - 1) for b in range(nv - 1)]
            g = Geo(V_, Fc, sharp=180)
            if (g.normals() * V_).sum() < 0:
                g.f = [q[::-1] for q in g.f]
            out.setdefault((s + f % 3) % 3 == 1, []).append(g)
    parts = [many(v).paint(O1 if k else W1).use('bone') for k, v in out.items()]
    for g in parts:
        g.sharp = 181
    return parts + [ball(R * .968, 24, 16).paint(INK1).use('skin')]


BR = .50 * U
BC = A(1.8, 0, 1.0)                                                      # where it is modelled: apart, so that it bakes no shade on her
m.bone('ball', BC, BC + UP * BR, 'root')
for g in volley(BR):
    m.add(g.surface('smooth').move(*BC), 'ball')
g_, ax_, pn_ = m.grip[1]


# ---------------------------------------------------------------- posture. Lengths in heads of her own.
def body(hips, rot, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0)):
    return dict(hips=dict(loc=tuple(A(*hips) * U), rot=rot), spine=spine, chest=chest, neck=neck, head=head)


def feet(p, L, R):
    """(x, y, height, yaw, heel lift) of each foot, heads and degrees; knees look where the toes look."""
    for n, (x, y, z, yaw, lift, *k) in (('leg.L', L), ('leg.R', R)):
        W = quat((0, 0, yaw)) @ quat((lift, 0, 0))
        w = deg_(yaw)
        m.place(p, n, A(x * U, y * U, P['ankle'][2] + z * U), k[0] if k else (sin(w), -cos(w), .25), W)
    return p


def arms(p, L=None, R=None, lp=(.8, .5, -.9), rp=(-.8, .5, -.9)):
    if L is not None:
        m.place(p, 'arm.L', A(*L) * U, lp)
    if R is not None:
        m.place(p, 'arm.R', A(*R) * U, rp)
    return p


def wing(p, L=0.0, R=0.0):
    """How far the plumes of each sleeve stand open: 0 at rest along the arm, 1 a full wing."""
    for q, n, k in ((1, '.L', L), (-1, '.R', R)):
        for i in range(NF):
            p[f'wf{i}{n}'] = deg(Quaternion(Vector(WAX[q]), deg_(-20 - 5.0 * i + k * (30 + 13 * i))))
    return p


def carry(p, at, along=(0, -.35, 1), palm=(-1, -.10, -.15), pole=(.8, .9, -.3)):
    return m.hold(p, 1, A(*at) * U, along, palm, pole)


def ready(b=0.0):
    p = body((.12, 0, -.045 + .010 * b), (1, -6, -18), (-4 - b, 5, 3), (-4 - 1.5 * b, 5, 8), (4, 0, 3), (4 + 1.5 * b, -4, 10 + 4 * b))
    feet(p, (.16, .06, 0, 10, 0), (-.40, -.40, .17, -26, 30))
    carry(p, (1.55, -.12, 3.88 + .03 * b))
    arms(p, None, (-1.42, .16, 3.90 + .04 * b), rp=(-.8, .9, .1))
    return wing(p, .12, .42 + .10 * b)


READY = ready()
m.stance(READY)


palm = lambda a_: np.array(a_.at('hand.L', g_ + pn_ * (BR + .015 * U)))
SPIN = 4


def ball_idle(a_, f):
    a_.put('ball', palm(a_), quat((0, 0, SPIN * f)))


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 66), ball_idle, loop=True, step=3)

# ---------------------------------------------------------------- light: a comet of fire, its burst, loose feathers, a wheel of plumes
REST = A(0, 0, 1.0)
to = lambda p: tuple(np.asarray(p, float) - REST)
F0, F1, F2, F3 = '#fffbe0', '#ffd23f', '#ff8a1c', '#e8380c'


def fxb(n, d=FRONT, L=.4):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def fire(g, al=.95, fade=1.6, cols=(F0, F1, F2, F3)):
    """A plume of flame: white at the root, red at the tip, thin at the end."""
    g.col[:, :3] = ramp([(0, cols[0]), (.30, cols[1]), (.65, cols[2]), (1, cols[3])], g.t)
    g.col[:, 3] = al * (1 - .85 * g.t ** fade)
    return g.use('fx')


def cone(R, L, a0, c0, c1, twist=0.0, n=32, k=15, lobes=0, deep=.0):
    """A veil of light behind the ball: round in front, drawn out to nothing. Travels to -Y."""
    t = np.linspace(0, 1, k) ** 2.0
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rows = [np.stack([(q := R * (math.sqrt(1 - (1 - min(1, x / .16)) ** 2) * (1 - max(0, x - .1) / .9) ** 1.1 + .004) * (1 + deep * cos(lobes * a + twist * x))) * cos(a), 0 * a + L * (x - .14), q * sin(a)], 1) for x in t]
    g = _stitch(rows, False, 180)
    q = np.repeat(t, n)
    g.col[:, :3] = mix(c0, c1, q); g.col[:, 3] = a0 * (1 - smoothstep(q, .55, 1))
    return g.use('fx').move(*REST)


fxb('fx_comet')
m.add(cone(BR * 1.32, 2.3, .85, F1, F3, 5, 36, 16, 5, .08), 'fx_comet')
m.add(cone(BR * 1.75, 2.9, .38, F2, F3, 7, 36, 16, 4, .14), 'fx_comet')
for k in range(6):                                                       # flame feathers that stand off from the comet like a crest
    b0 = 2 * pi * k / 6
    e = A(cos(b0), 0, sin(b0))
    m.add(fire(petal(REST + e * BR * .95 + A(0, .10, 0), unit(e * .42 + A(0, 1, 0)), e, 1.55 if k % 2 else 1.15, .30, 16, bud(12, .5, .4, .45), .02, -.2, 10), .92), 'fx_comet')
fxb('fx_smack')                                                          # the hand meets the ball
m.add(star(.78, 8, .14, '#ffffff', F1).aim(REST, FRONT, UP), 'fx_smack')
m.add(disc_ring(.55, .12, 48, '#ffffff', F2, 1, 0).aim(REST + A(0, .05, 0), FRONT, UP), 'fx_smack')
for i, R_ in enumerate((.55, .78, 1.0)):                                 # rings of heat it leaves behind
    fxb(f'fx_hoop{i}')
    m.add(disc_ring(R_, .20, 48, F0, F2, .92, 0).aim(REST, FRONT, UP), f'fx_hoop{i}')
fxb('fx_boom', UP)                                                       # it bursts on the floor: a crown of burning plumes round a white heart
for i in range(16):
    b0 = 2 * pi * i / 16
    d = A(cos(b0), sin(b0), 0)
    L, up1, W_ = ((1.30, .45, .36), (.98, 1.15, .32))[i % 2]
    m.add(fire(petal(REST + d * .12, unit(d + UP * up1), unit(UP - d * .5), L, W_, 34, bud(11, .45, .4, .45), .02, .25, 10), .95), 'fx_boom')
m.add(ball(.34, 20, 12).paint(F0, alpha=.96).use('fx').move(*REST), 'fx_boom')
fxb('fx_floor', UP)
m.add(disc_ring(1.30, .24, 64, F0, F2, .95, 0).move(*REST), 'fx_floor')
m.add(disc_ring(.90, .10, 56, F1, F3, .9, .1).move(*REST), 'fx_floor')
fxb('fx_gust', UP)                                                       # the air under her when she leaves the floor
m.add(disc_ring(.95, .22, 56, '#ffffff', O3, .85, 0).move(*REST), 'fx_gust')
LOOSE = []
for i in range(8):                                                       # real feathers that come loose and float down
    n = fxb(f'fx_down{i}', UP)
    g = plume(REST - UP * .15, UP, FRONT, .30 / U, .10 / U, FW if i % 2 else FO, INK1 if i % 2 else W1, 26, -.15, .012 / U, .74, 8, 8)
    m.add(g, n)
    LOOSE.append(n)
SN_ = unit(A(0, -.90, .42))                                              # the guard leans back a little, so that it shows from above
fxb('fx_wheel', SN_)
SX = A(1, 0, 0); SY = unit(np.cross(SN_, SX)); SY = SY if SY[2] > 0 else -SY
for i in range(24):                                                      # a wheel of slender plumes of light in two lengths
    b0 = 2 * pi * i / 24
    d = SX * cos(b0) + SY * sin(b0)
    lg = i % 2 == 0
    g = petal(REST + d * .30 + SN_ * .014 * lg, d, SN_, .92 if lg else .66, .185 if lg else .160, 0, bud(12, .42, .40, .62), .010, -.12, 8)
    g.col[:, :3] = ramp([(0, '#ffffff'), (.40, '#fff0cf'), (.70, O2 if lg else '#ffffff'), (.80, F3 if lg else O3), (1, '#8a1c06' if lg else O2)], g.t)
    g.col[:, 3] = .30 + .55 * g.t ** 1.4
    m.add(g.use('fx'), 'fx_wheel')
for R_, w_, c0, al in ((1.26, .035, '#ffffff', .97), (.34, .060, F1, .97)):
    m.add(disc_ring(R_, w_, 64, c0, F1, al, .4).aim(REST, SN_, UP), 'fx_wheel')
fxb('fx_hit', SN_)
m.add(star(.80, 8, .20, '#ffffff', F1).aim(REST, SN_, UP), 'fx_hit')
m.add(disc_ring(.62, .09, 48, '#ffffff', F2, 1, 0).aim(REST, SN_, UP), 'fx_hit')

# ---------------------------------------------------------------- moves
SH = P['shoulder'][2] / U
LG = .42                                                                 # her legs are longer than the average: more room to crouch
wide = lambda p, k=1.0, kr=None: wing(p, k, k if kr is None else kr)

ATT, SM, HIT = 76, 37, 43
TOSS0 = wide(carry(feet(arms(body((.05, 0, -.48), (10, 0, -6), (6, 0, 0), (6, 0, 2), (-4, 0, 0), (-12, 0, 2)), None, (-1.15, .45, SH - 2.4), rp=(-1, .8, 0)), (.42, -.42, 0, 16, 0), (-.42, .34, 0, -26, 0)), (1.05, -1.10, SH - 2.35), (1, -.2, 0), (0, 0, 1)), .2)
TOSS1 = wide(arms(feet(body((.02, -.12, .04), (-4, 0, 6), (-6, 0, 0), (-9, 0, 0), (-6, 0, 0), (-14, 0, -4)), (.40, -.42, 0, 16, 0), (-.40, .30, .10, -20, 26)), (.55, -1.05, SH + 1.35), (-1.2, .40, SH - 1.9), (.9, .3, -.6)), .5)
RUN1 = wide(arms(feet(body((0, -.95, -.30), (18, 0, -14), (8, 0, 4), (4, 0, 8), (-8, 0, 2), (-22, 0, 4)), (.22, -.10, .55, 6, 52), (-.22, -1.75, 0, -6, 0)), (.80, .35, SH - 1.75), (-.80, -1.75, SH - 1.75), (.8, 1, 0), (-.9, .6, -.3)), .35)
RUN2 = wide(arms(feet(body((0, -1.95, -.42), (18, 0, 12), (8, 0, -3), (4, 0, -6), (-8, 0, -2), (-24, 0, -4)), (.24, -2.85, 0, 6, 0), (-.22, -1.05, .60, -6, 58)), (.95, -1.60, SH - 2.2), (-.95, -.75, SH - 2.4), (.8, 1, 0), (-.9, .6, -.3)), .55)
PLANT = wide(arms(feet(body((0, -2.75, -1.12), (28, 0, -6), (14, 0, 2), (8, 0, 2), (-14, 0, 0), (-34, 0, 2)), (.36, -3.20, 0, 0, 0), (-.36, -2.62, 0, -16, 6)), (1.25, -1.00, SH - 2.5), (-1.25, -.95, SH - 2.5), (.5, 1, .6), (-.5, 1, .6)), 1)
LEAP = wide(arms(feet(body((0, -3.20, 1.90), (-10, 0, -10), (-8, 0, -4), (-10, 0, -6), (0, 0, 4), (2, 0, 12)), (.24, -2.90, 1.25, 0, 60), (-.26, -2.45, 1.70, -8, 72)), (1.05, -4.2, SH + 3.6), (-1.35, -3.0, SH + 3.4), (.9, .5, -.3), (-.9, .5, .2)), .8)
HANG = wide(arms(feet(body((0, -3.50, 3.00), (-22, 0, -30), (-14, 0, -8), (-15, 0, -12), (4, 0, 14), (12, 0, 32)), (.26, -2.55, 2.45, 0, 70), (-.34, -1.75, 4.05, -14, 100)), (1.35, -4.75, SH + 3.85), (-1.45, -2.35, SH + 3.95), (.9, .3, -.5), (-1, .1, .5)), 1)
SMASH = wide(arms(feet(body((0, -3.70, 2.85), (20, 0, 20), (16, 0, 6), (18, 0, 12), (-8, 0, -8), (-14, 0, -20)), (.32, -4.05, 2.95, 4, 20), (-.34, -2.80, 3.15, -8, 66)), (1.35, -3.2, SH + 1.7), (-.30, -5.50, SH + 4.05), (.9, .8, .2), (-.9, -.2, .9)), 1, .7)
THRU = wide(arms(feet(body((0, -3.90, 1.90), (28, 0, 32), (18, 0, 8), (20, 0, 14), (-10, 0, -10), (-24, 0, -26)), (.34, -4.55, 1.65, 6, 8), (-.34, -3.25, 2.00, -8, 50)), (1.65, -3.0, SH + .9), (.35, -5.55, SH - .1), (.9, .8, .2), (-.9, .2, .5)), 1, .4)
LAND = wide(arms(feet(body((0, -4.05, -1.25 - LG), (26, 0, 14), (14, 0, 2), (10, 0, 4), (-12, 0, -2), (-34, 0, -10)), (.58, -4.85, 0, 20, 0), (-.46, -3.05, .12, -26, 46)), (1.75, -3.6, SH - 2.3), (-.80, -5.0, SH - 4.0), (.8, .8, .4), (-.9, .5, .2)), 1, .7)
HOLD = wide(arms(feet(body((0, -4.00, -.98 - LG), (18, 0, 18), (6, 0, 2), (4, 0, 4), (-6, 0, -4), (-20, 0, -14)), (.58, -4.85, 0, 20, 0), (-.46, -3.05, .10, -26, 42)), (1.95, -3.7, SH - 1.4), (-1.70, -3.4, SH - 2.2), (.8, .8, .3), (-.9, .7, .2)), 1, 1)
STEP = wide(arms(feet(body((0, -1.95, -.22), (4, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (-4, 0, 0)), (.40, -2.50, 0, 20, 0), (-.30, -1.35, .30, -16, 34)), (1.45, -1.9, SH - 2.2), (-1.3, -1.6, SH - 2.4)), .4)


def up(p, dz):
    """The same pose, dz heads higher."""
    ik = {l: (t, pl, m._D(p, dict(arm='hand', leg='foot')[l[:3]] + l[3:]).to_quaternion()) for l, (t, pl) in p['_ik'].items()}
    p['hips']['loc'] = tuple(A(*p['hips']['loc']) + V(0, 0, dz))
    for l, (t, pl, W) in ik.items():
        m.place(p, l, tuple(A(*t) + V(0, 0, dz)), pl, W)
    return p


LEAP, HANG, SMASH, THRU = up(LEAP, .7), up(HANG, 1.5), up(SMASH, 1.5), up(THRU, .8)
SPOT = A(-.26, -6.05, SH + 5.75) * U                                     # where hand and ball meet
END = A(-.05, -6.1, .70)                                                 # where the comet lands


def ball_att(a_, f):
    h = palm(a_)
    if f <= 6:
        a_.put('ball', h, quat((0, 0, SPIN * f))); a_.p0 = h
    elif f <= SM:                                                        # the toss: a clean parabola from palm to hand
        q = (f - 6) / (SM - 6)
        p_ = a_.p0 * (1 - q) + SPOT * q
        p_[2] += 4 * .80 * q * (1 - q)
        a_.put('ball', p_, quat((-25 * (f - 6), 0, 0)))
    elif f <= HIT:
        q = (f - SM) / (HIT - SM)
        a_.put('ball', SPOT * (1 - q) + END * q, quat((-60 * f, 0, 0)), (.86, 1.20, .86) if f < HIT else 1.0)
    elif f < 62:
        a_.put('ball', END, None, .0011)
    else:                                                                # a new one waits in her hand
        a_.put('ball', h, quat((0, 0, SPIN * (f - ATT))), max(.0011, min(1, (f - 61) / 5)))


K = m.blink({}, 60)
RT = deg(Vector((0, -1, 0)).rotation_difference(Vector(unit(END - SPOT))))
way = lambda f: SPOT + (END - SPOT) * (f - SM) / (HIT - SM)
G0_ = to((0, -2.9 * U, .03))
show(K, 'fx_gust', (23, .3, G0_), (28, 1.4, G0_), (34, 1.7, G0_), (37, .05, G0_))
show(K, 'fx_smack', (SM - 1, .5, to(SPOT), RT), (SM + 1, 1.3, to(SPOT), RT), (SM + 5, .05, to(SPOT), RT))
show(K, 'fx_comet', (SM, (.7, .3, .7), to(way(SM)), RT), (SM + 2, (1, .8, 1), to(way(SM + 2)), RT), (HIT - 1, (1.1, 1.1, 1.1), to(way(HIT - 1)), RT), (HIT + 1, (.8, .4, .8), to(END), RT), (HIT + 3, .05, to(END), RT))
for i in range(3):
    f0 = (SM + 1, SM + 3, SM + 4)[i]
    show(K, f'fx_hoop{i}', (f0, .25, to(way(f0)), RT), (f0 + 4, 1.0, to(way(f0)), RT), (f0 + 9, .05, to(way(f0)), RT))
E0 = A(END[0], END[1], .05)
show(K, 'fx_boom', (HIT - 1, .2, to(E0), (0, 0, 0)), (HIT + 3, 1.2, to(E0), (0, 0, 14)), (HIT + 9, 1.3, to(E0), (0, 0, 28)), (HIT + 15, (.9, .1, .9), to(E0), (0, 0, 36)))
show(K, 'fx_floor', (HIT, .2, to(E0)), (HIT + 6, 1.3, to(E0)), (HIT + 12, 1.6, to(E0)), (HIT + 16, .05, to(E0)))
rnd = np.random.default_rng(4)
for i, n in enumerate(LOOSE):                                            # they leave her sleeves at the top and sink through the picture
    q = 1 if i % 2 else -1
    a0 = A(q * (.40 + .16 * (i % 4)), -.85 + .10 * i, 3.05 - .08 * i)
    dr = A(q * rnd.uniform(.1, .5), rnd.uniform(-.3, .5), 0)
    show(K, n, (32 + i % 3, .3, to(a0), (0, 0, 40 * i)), (39 + i % 3, 1.0, to(a0 + dr * .5 - A(0, 0, .25)), (40, 50 * q, 40 * i)), (50, 1.0, to(a0 + dr + A(q * .12, 0, -.85)), (70, -50 * q, 40 * i + 60)),
         (61, .9, to(a0 + dr * 1.3 + A(-q * .10, 0, -1.55)), (80, 40 * q, 40 * i + 120)), (67, .05, to(a0 + dr * 1.4 - A(0, 0, 1.85)), (80, 20 * q, 40 * i + 140)))
m.play('attack', ATT, {6: TOSS0, 11: TOSS1, 15: RUN1, 19: RUN2, 23: PLANT, 28: LEAP, 32: HANG, 34: HANG, SM: SMASH, SM + 3: THRU, 46: LAND, 54: HOLD, 65: STEP}, K, ball_att, step=1, hit=HIT)

DEF, GA, GB, KN = 66, 13, 47, 27


def dig(z=0.0, lean=0, out=0.0):
    """One knee on the floor, both forearms joined and level."""
    p = feet(body((0, .10 - out * .4, -1.86 - LG + z), (16 + lean, 0, 0), (10, 0, 0), (6, 0, 0), (-8, 0, 0), (-24 - lean, 0, 0)), (.50, -.92, 0, 14, 0), (-.40, 1.10, .20, -12, 60, (-.18, -1, -.5)))
    return wing(arms(p, (.115, -1.72 - out, SH - 3.05 + z * 1.4), (-.115, -1.72 - out, SH - 3.05 + z * 1.4), (.7, .2, -1), (-.7, .2, -1)), .9, .9)


SINK = wide(carry(feet(arms(body((0, 0, -.75), (14, 0, 4), (6, 0, 0), (4, 0, 0), (-6, 0, 0), (-16, 0, -4)), None, (-1.1, -.75, SH - 2.6), rp=(-1, .7, 0)), (.55, -.75, 0, 18, 0), (-.42, .60, .14, -16, 34)), (1.05, -1.25, SH - 2.5), (1, -.2, 0), (0, 0, 1)), .5)
DIG, LIFT = dig(), dig(.22, -6, .10)
BD = lambda h: A(0, -1.45 * U, h * U)
HK = SH - 3.05 + .72


def ball_def(a_, f):
    h = palm(a_)
    if f <= 6:
        a_.put('ball', h, quat((0, 0, SPIN * f))); a_.q0 = h
    elif f <= KN:                                                        # it jumps from her palm high up and drops on both forearms
        q = (f - 6) / (KN - 6)
        p_ = a_.q0 * (1 - q) + BD(HK) * q
        p_[2] += 4 * .80 * q * (1 - q)
        a_.put('ball', p_, quat((-20 * (f - 6), 0, 0)))
    elif f <= 56:
        q = (f - KN) / (56 - KN)
        p_ = BD(HK) * (1 - q) + h * q
        p_[2] += 4 * 1.05 * q * (1 - q)
        a_.put('ball', p_, quat((22 * (f - KN) * (1 - q), 0, 0)))
    else:
        a_.put('ball', h, quat((0, 0, SPIN * (f - DEF))))


K = m.blink({}, KN, 59, shut=.4)
GC = to(A(0, -1.12, 1.30))
tw = lambda a: deg(Quaternion(Vector(SN_), deg_(a)))
show(K, 'fx_wheel', (GA - 5, .12, GC, tw(0)), (GA + 2, 1.05, GC, tw(35)), (GA + 5, 1, GC, tw(45)), (KN - 1, 1, GC, tw(70)), (KN + 2, 1.12, tuple(A(*GC) + A(0, .10, 0)), tw(82)), (KN + 8, 1, GC, tw(100)), (GB, 1, GC, tw(135)), (GB + 6, .06, GC, tw(165)))
show(K, 'fx_hit', (KN - 1, .4, GC), (KN + 2, 1.3, GC), (KN + 8, .05, GC))
m.play('defend', DEF, {6: SINK, GA: DIG, KN - 1: DIG, KN + 3: LIFT, 37: DIG, GB: DIG}, K, ball_def, guard=(GA, GB))

# ---- summon: on one knee, wrapped in her own wings; she rises on one leg, the wings open, and the ball comes down to her hand
SUML, TK = 64, 50


def wrapped(head, z=0.0):
    p = feet(body((0, .06, -1.86 - LG + z), (24, 0, 0), (16, 0, 0), (14, 0, 0), (8, 0, 0), (head, 0, 0)), (.46, -.92, 0, 14, 0), (-.40, 1.10, .20, -12, 60, (-.18, -1, -.5)))
    return wing(arms(p, (-.42, -1.35, SH - 2.35 + z), (.42, -1.50, SH - 2.55 + z), (1, -.2, -.1), (-1, -.2, -.1)), .55, .55)


W0_, W1_ = wrapped(20), wrapped(-26, .05)
CRANE = wide(arms(feet(body((.12, .05, .02), (-2, -3, -8), (-5, 3, 2), (-7, 3, 4), (2, 0, -10), (6, -2, -26)), (.12, .06, 0, 6, 0), (-.30, -.75, 2.25, -14, 40, (-.35, -1, .5))), (2.55, -.15, SH + 1.05), (-2.55, -.05, SH + 1.05), (.3, .8, -.6), (-.3, .8, -.6)), 1.05)
OPEN = wide(arms(feet(body((.10, .02, -.20), (4, -2, -4), (0, 1, 1), (0, 1, 2), (0, 0, 0), (-4, 0, 2)), (.14, .02, 0, 6, 0), (-.28, -.55, 1.55, -14, 46, (-.35, -1, .4))), (1.9, -1.0, SH - .4), (-1.9, -.9, SH - .4), (.5, .8, -.5), (-.5, .8, -.5)), .8)
TAKE = wide(carry(feet(arms(body((.10, 0, -.10), (0, -4, -12), (-5, 3, 2), (-6, 3, 5), (2, 0, 2), (-10, 0, 14)), None, (-1.75, .10, SH - 1.2), rp=(-.8, .9, .1)), (.16, .06, 0, 10, 0), (-.40, -.40, .30, -26, 34)), (1.85, -.75, SH - .10), (1, -.2, 0), (0, 0, 1)), .7, .7)


def ball_sum(a_, f):
    h = palm(a_)
    if f >= TK:
        a_.put('ball', h, quat((0, 0, SPIN * (f - SUML))))
        return
    q = max(0, (f - 40) / (TK - 40))
    p_ = h + A(0, 0, 2.0 * (1 - q ** 1.6)) + A(-.25, -.2, 0) * (1 - q)
    p_ = h if f < 40 else p_
    a_.put('ball', p_, quat((0, 0, 16 * (f - TK) + SPIN * (TK - SUML))), .0011 if f < 40 else min(1, (f - 39) / 4))


K = {}
for f_, v in ((0, .06), (10, .06), (15, 1.2), (26, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
show(K, 'fx_gust', (15, .3, to((0, .05, .03))), (24, 1.2, to((0, .05, .03))), (33, 1.65, to((0, .05, .03))), (37, .05, to((0, .05, .03))))
show(K, 'fx_floor', (25, .2, to((0, .05, .04))), (32, .8, to((0, .05, .04))), (39, 1.05, to((0, .05, .04))), (43, .05, to((0, .05, .04))))
for i, n in enumerate(LOOSE):                                            # feathers rise round her as the wings open, then sink
    b0 = 2 * pi * (i + .5) / 8
    pt = lambda r_, z_, t_: to(A(r_ * cos(b0 + t_), r_ * sin(b0 + t_), z_))
    show(K, n, (18 + i % 3, .3, pt(.45, .3, 0), (0, 0, 45 * i)), (27 + i % 2, 1, pt(.85, 1.1, .8), (30, 30, 45 * i + 60)), (38, 1, pt(1.08, 1.70 - .62 * (i % 3), 1.9), (60, -30, 45 * i + 120)), (50, .9, pt(1.12, .95, 2.2), (80, 30, 45 * i + 180)), (58, .05, pt(1.15, .30, 2.5), (85, 0, 45 * i + 210)))
m.play('summon', SUML, {0: W0_, 10: W0_, 16: W1_, 25: OPEN, 33: CRANE, 41: CRANE, TK: TAKE, SUML: READY}, K, ball_sum, step=1)


# ---------------------------------------------------------------- fewer triangles where nobody sees them
def slim(g, n):
    v0, w0 = g.v.copy(), g.w
    g.decimate(n)
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, v in enumerate(v0):
            kd.insert(v, i)
        kd.balance()
        ix = np.array([kd.find(v)[1] for v in g.v])
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), len(v0))[ix] for b, x in w0[1].items()}, 0)


_obj = m._make_object


def _lean(name, parts):
    for g in parts:
        k = sum(len(f) - 2 for f in g.f)
        if not g.fx and list(g.w[1])[0][:2] != 'fx' and k > 1650 and g.sharp != 181:
            slim(g, int(k * (.62 if g.mat in ('skin', 'metal') else .90)))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        m.preview(sys.argv[1], (((A(0, 0, 4 * U), 8.8 * U), 20, 3), ((A(0, 0, 4 * U), 8.8 * U), 160, 8), ('head', 30, 1), ('chest', 20, 4)), None, 0, size=700)
    else:
        m.finish(card=dict(clip='summon', frame=38, yaw=20, pitch=-5, zoom=1.27), soft=1, ao_tint='#5a2a2a', ao=0 if '--draft' in sys.argv else .5)
