"""Rosabriar, Knight of Thorns: a rose knight. Her helmet is a closed bud, red petals folded over one another and held by green sepals, with one fine
line of gold light in it. Armour of polished bark and leaf with gold veins, a cape of overlapping leaves with rose red inside, a rapier grown from a
thorn branch; on the left arm the closed bud of a giant rose, which opens as a shield.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import Form, _helm_shape

m = Human('rosabriar', 'Rosabriar, Knight of Thorns', H=2.5, build='f', skin='#ffe3d2', attribute='EARTH', type='Plant Knight', deck='Garden', lore='She swore to guard a garden that no longer exists. Wherever her blade touches the ground, one rose remembers it.', level=4, atk=1900, defense=1600,
          range='melee', reach=3.2)
m.budget = 120000
U = m.U
G0, G1, G2, G3 = '#0f4526', '#1f7a38', '#55b045', '#cdf08f'            # leaf green, dark to light
IV, IV2, IV3 = '#fff8e8', '#e6d8b8', '#b9a47c'                          # ivory
B0, B1, B2 = '#3a2016', '#74452a', '#b57c4c'                            # polished bark
R0, R1, R2 = '#860c2a', '#dc1f49', '#ff8a9e'                            # the rose
HAIR = ('#5a180e', '#b0421f', '#f7a064')
RED, LIT = '#ff2f5c', '#ffd54a'
INK = '#1d3527'
SIDES = ((1, '.L'), (-1, '.R'))
seen = lambda c: np.arctan2(c.x * c.q - 8.5, -c.y)
_cord, _ring = cord, ring


def ring(R, r, seg=32, sides=8):
    g = _ring(R, r, int(seg * .8), min(sides, 6)); g.sharp = 180
    return g


m.hands(left=130, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the hilt lies where the closed fingers really meet


def stone(at, r, col, bone):
    """A small round stone in a gold ring."""
    p, n, _ = at
    R = r * U
    m.add(ring(R * 1.10, R * .24, 22, 6).aim(p + n * R * .06, n).paint(GOLD).use('metal'), bone)
    g = ball((R, R, R * .62), 14, 8).grad(tuple(np.array(rgb(col)) * .40), tuple(mix(col, '#ffffff', .45)), 'y')
    m.add(g.aim(p, n, UP - n * n[2] if abs(n[2]) < .9 else FRONT).use('gem'), bone)


def vleaf(o, d, nrm, L, W, bend=0, stops=((0, G0), (.55, G1), (1, G2)), bone=None, pairs=3, thick=.03, cup=-.24, curl=20, shape=None, rim=GOLD, vein=GOLD, r=.0085, sides=10, under=None):
    """A full leaf plate, everything in heads: smooth gradient, gold rim, a gold midrib and pairs of fine veins that follow its curve."""
    sh = shape or bud(11, .75, .50, .42)
    n = len(sh[0])
    g = petal(o, d, nrm, L * U, W * U, bend, sh, thick * U, cup, sides, curl, .012 * U)
    tone(g, list(stops), under or stops[0][1], rim, .10)
    m.add(g.use('bone'), bone)
    if not vein:
        return
    G = g.v[:n * sides].reshape(n, sides, 3)
    C = G.mean(1)

    def S(t, u):
        """Point on the outer side: t row, u -1..1 across."""
        a = math.acos(max(-1, min(1, u))) / (2 * pi) * sides
        i, j = min(int(t), n - 2), int(a)
        x, y = t - i, a - j
        q = lambda i_: G[i_, j] * (1 - y) + G[i_, (j + 1) % sides] * y
        return q(i) * (1 - x) + q(i + 1) * x
    N0 = unit(np.cross(S(n * .45, .3) - S(n * .45, -.3), S(n * .6, 0) - S(n * .3, 0)))
    N0 = N0 if N0 @ (S(n * .45, 0) - C[int(n * .45)]) > 0 else -N0
    lines = [([(t, 0) for t in np.linspace(.2, n - 1.8, 8)], r)]
    for k in range(pairs):
        t0 = (n - 1) * (.10 + .52 * (k + .3) / pairs)
        for sg in (1, -1):
            lines.append(([(t0 + (n - 1) * .20 * x ** .8, sg * .74 * x) for x in np.linspace(0, 1, 5)], r * .62))
    for pts, rr in lines:
        P = np.array([S(*p) for p in pts]) + N0 * .003 * U
        m.add(_cord(P, N0, rr * U * np.linspace(1, .45, len(P)), .8, False, None, vein, 4), bone)


def tress(P, D, W, th, seed=0, strands=5, n=22, sheen=.24, cols=HAIR):
    """One lock with fine modelled strands that stays round and smooth in a tight bend; its tip closes softly. W full width, th thickness."""
    rn = np.random.default_rng(seed)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); d /= d[-1]
    t = 1 - (1 - np.linspace(0, 1, n)) ** 1.25
    P, D = (np.stack([np.interp(t, d, X[:, c]) for c in range(3)], 1) for X in (P, D))
    T, S, N = frame_along(P, D)
    k = strands * 2 + 1
    u = np.linspace(-1, 1, k)
    ridge = np.abs(cos(u * strands * pi / 2 + (0 if strands % 2 else pi / 2))) ** .8
    w = W / 2 * (.62 + .38 * smoothstep(t, 0, .25)) * np.maximum(1 - (np.maximum(t - .50, 0) / .50) ** 1.5, 0) ** .85
    w = np.maximum(w, W * .07)
    x = np.concatenate([u, [.6, -.6]])
    rows = []
    for i in range(n):
        h = min(th, w[i] * .9)
        y = np.concatenate([h * (np.sqrt(np.maximum(1 - u ** 2, 0)) * .70 + ridge * .30 * np.sqrt(np.maximum(1 - u ** 4, 0))) - .16 * w[i] * u ** 2, [-h * .40 - .06 * w[i]] * 2])
        rows.append(P[i] + np.outer(x * w[i], S[i]) + np.outer(y, N[i]))
    g = rings(rows, True)
    tone_ = np.repeat(rn.uniform(-.20, .20, strands), 2); tone_ = np.concatenate([tone_, tone_[-1:], [0, 0]])
    rr = np.concatenate([ridge, [0, 0]])
    b = np.clip(.30 + .34 * smoothstep(t, .1, .9)[:, None] + tone_ + .26 * (rr - .5), 0, 1)
    b += (.55 * np.exp(-((t[:, None] - sheen - .10 * tone_) / .075) ** 2) + .25 * np.exp(-((t[:, None] - .70 - .10 * tone_) / .09) ** 2)) * (.4 + .6 * rr)
    c = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], np.clip(b, 0, 1).ravel())
    g.col[:len(c), :3] = c; g.col[len(c):, :3] = rgb(cols[1])
    return g.use('hair').surface('hair')


m.suit(INK, lines=False)

# ---------------------------------------------------------------- the helmet: a closed bud
_hs = _helm_shape(m, keel=.060, muzzle=.050, wide=1.0, brow=.012, top=.60, jaw=.32)


def budshape(az, el):
    """The helmet drawn up to the soft point of a bud, leaning a little back."""
    p = _hs(az, el)
    k = np.exp(-(np.cos(el) / .42) ** 2) * (np.asarray(el) > 0)
    return p + np.multiply.outer(k, A(0, .07, .17)) * U


F = Form(m, budshape, 128, 76)
slit = lambda c: 150.6 + .30 * c.ax - .006 * c.ax ** 2                    # one fine opening, rising to the temples
F.shell(lambda c: c.z - 140.4, .012, '#0b150e', None, mat='bone', relax=1, hides=False)
fold = lambda c: c.x - 1.5 * sin((c.z - 139.5) / 11.5 * pi)              # the lower mask: two leaves, the left one folded over the right
mask_ = lambda c: ramp([(0, G0), (.5, G1), (1, G2)], (c.z - 139) / 12.5)
F.shell(lambda c: lo(slit(c) - .85 - c.z, (1.30 - c.aa) * 9, c.z - 139.5 + .26 * c.ax, 1.4 - fold(c)), .044, lambda c: mask_(c) * .82, None, mat='bone')
F.shell(lambda c: lo(slit(c) - .85 - c.z, (1.30 - c.aa) * 9, c.z - 139.5 + .26 * c.ax, fold(c)), .066, mask_, None, mat='bone')
F.seam(fold, lambda c: lo(slit(c) - 1.3 - c.z, 3 - c.y, c.z - 139.8), .074, GOLD, .013)
F.shell(lambda c: lo(c.z - slit(c) - .85, slit(c) + 4.6 - .16 * c.ax - c.z, (1.30 - c.aa) * 9), .066, lambda c: ramp([(0, G1), (1, G0)], (c.z - 150) / 6), None, mat='bone')       # the brow

def part_(az, w, off_, col, lean=0.0, front=-1.0, trim=GOLD, lift=None, low=None, tr=.010):
    """A petal lying on the head: the middle at the azimuth az, w(z) its half width in cm, lean how it winds round the crown."""
    r_, t_ = A(sin(az), -cos(az)), A(cos(az), sin(az))
    f = lambda c: lo(w(c.z) - np.abs(c.x * t_[0] + c.y * t_[1] - lean * (c.z - 152)), c.x * r_[0] + c.y * r_[1] - front, c.z - (low(c) if low else 0))
    F.shell(f, off_, col, trim, mat='bone', trim_r=tr, relax=4, lift=lift)


rosy = lambda k: (lambda c: ramp([(0, R0), (.55, R1), (1, '#f4476c')], (c.z - 149) / 19 + k))
above = lambda c: np.where(c.aa < 1.25, slit(c) + 2.7 + .10 * c.ax, 147.0)
round_ = lambda z0, z1, W: (lambda z: W * np.sqrt(np.maximum(1 - (np.maximum(z - z0, 0) / (z1 - z0)) ** 2.4, 0)) - 40 * (z > z1))
F.shell(lambda c: c.z - above(c), .040, rosy(-.25), None, mat='bone', relax=3)
for i, (az, W, z1, ln) in enumerate(((2.85, 8.4, 171, .10), (-1.95, 8.2, 171, -.10), (1.85, 8.2, 171, .12), (.80, 7.0, 170, -.18), (-.62, 7.6, 169, .22))):      # five red petals wound over one another
    part_(az, round_(152, z1, W), .056 + .020 * i, rosy(.02 * i - .08), ln, 0, '#ffb0bd', low=above, tr=.009)
sep = lambda z0, z1, W: (lambda z: W * (1 - (np.maximum(z - z0, 0) / (z1 - z0)) ** 1.5) - 40 * (z > z1))
for az, W, z1 in ((pi, 5.4, 163.0), (2.05, 5.0, 160.5), (-2.05, 5.0, 160.5), (1.22, 4.4, 159.5), (-1.22, 4.4, 159.5)):                        # five green sepals hold it, their tips turn out
    part_(az, sep(146.5, z1, W), .150 if abs(az) > 2.5 else .165 if abs(az) < 1.5 else .135, lambda c: ramp([(0, G0), (.5, G1), (1, G2)], (c.z - 143) / 16), 0, 0, GOLD, lambda c, z1=z1: .045 * smoothstep(c.z, z1 - 8, z1) ** 1.3, lambda c: 141.6 + 0 * c.z, .012)
    r_, t_ = A(sin(az), -cos(az)), A(cos(az), sin(az))


def on_form(xs, zs, off):
    S = [F.spot(x, z) for x, z in zip(xs, zs)]
    return np.array([s[0] + s[1] * off * U for s in S]), np.array([s[1] for s in S])


for q, n in SIDES:                                                       # the light in the slit
    c = m.on_face(q * .20, -.10)
    m.bone('eye' + n, c, c + UP * .12 * U, 'head')
    x = np.linspace(.0, 8.0, 26)
    w = .017 + .021 * np.exp(-((x - 4.4) / 1.9) ** 2)
    z = 150.6 + .30 * x - .006 * x ** 2
    for k_, c_, lift, mt in ((1.0, LIT, .058, 'glow:' + LIT), (.30, '#fff6cf', .068, 'glow:#ffffff')):
        P, N = on_form(q * x + .001, z, lift)
        m.add(sweep(P, N, U * w * k_, U * .006, 0, 8).paint(c_).use(mt), 'eye' + n)
for n in ('mouth', 'shout'):
    m.bone(n, m.on_face(0, -.3), m.on_face(0, -.3) + UP * .08 * U, 'head')

# the tail of hair leaves the bud behind through a gold ring
kn = m.HC + A(0, .40, .42) * U
kd = unit(A(0, .85, .55))
m.add(lathe([(.10 * U, -.06 * U), (.165 * U, -.06 * U), (.185 * U, .02 * U), (.165 * U, .09 * U), (.10 * U, .10 * U)], 24, 2, 180).aim(kn, kd, UP).paint(GOLD).use('metal'), 'head')
TP = np.array([kn - kd * .02 * U, kn + kd * .20 * U, kn + A(.02, .52, .16) * U, kn + A(.08, .76, -.30) * U, kn + A(.10, .80, -.95) * U, kn + A(-.04, .84, -1.65) * U, kn + A(.08, 1.04, -2.30) * U, kn + A(.10, 1.40, -2.85) * U])
f_ = spline(TP, 12)
HB = m.chain('tail', [f_[int(i)] for i in np.linspace(0, len(f_) - 1, 6)], 'head')
m.soft.append(dict(bones=HB, w=.42, amp=2.4, phase=.6, most=45))
fine = spline(TP, 6)
T_, S_, N_ = frame_along(fine, A(1, 0, .02))
qf = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]); qf /= qf[-1]
rnd = np.random.default_rng(11)
RT = .235 * U
full = RT * (.55 + .50 * sin(pi / 2 * np.clip(qf / .30, 0, 1))) * (1 - .60 * smoothstep(qf, .50, 1))
m._hang(tube(fine[:-8], np.maximum(full[:-8] * .70, .004), 12, 1, sharp=180).paint(tuple(mix(HAIR[0], HAIR[1], .3))).use('hair').surface('hair'), HB, TP)
for lay, (n, rad, wd, e0) in enumerate(((7, .62, .50, .95), (10, .92, .40, .74))):
    for i in range(n):
        a = 2 * pi * (i + .5 * lay) / n + rnd.uniform(-.10, .10) + .9 * qf
        e = min(1, e0 + .26 * ((i * 5) % n) / n)
        d = S_ * cos(a)[:, None] + N_ * sin(a)[:, None]
        P = fine + d * (full * rad)[:, None] + d * .14 * RT * (sin(qf * 5 + i) * smoothstep(qf, .3, 1))[:, None]
        f = np.linspace(0, e, 44)
        P, D = (np.stack([np.interp(f, qf, X[:, c]) for c in range(3)], 1) for X in (P, d))
        m._hang(tress(P, D, wd * 1.9 * RT, .32 * RT, 70 + 40 * lay + i, 5, 20), HB, TP)

# ---------------------------------------------------------------- trunk: bark below, two folded leaves above
m.gorget((IV3, IV), 2, high=140.6, point=3.4)
bust = lambda c: 131.0 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
barky = lambda c: ramp([(0, B0), (.55, B1), (1, B2)], .45 + .40 * cos(np.arctan2(c.x, -c.y) * 3) * (c.y < 2) + .012 * (c.z - 110))
m.shell(lambda c: lo(c.z - 95.5, 118 - c.z, c.trunk + 1), .024, barky, None, mat='bone', relax=12, lift=lambda c: .022 * np.abs(sin((c.z - 96 + .24 * np.maximum(9 - c.ax, 0) * (c.y < 2)) * pi / 6.8)) ** .7)
for z in (98.8, 105.6):
    m.seam(lambda c, z=z: c.z - z + .24 * np.maximum(9 - c.ax, 0) * (c.y < 2), lambda c: c.trunk + 1, .036, GOLD, .008)
low_ = lambda c: c.z - 110.2 + .055 * np.maximum(10 - c.ax, 0) ** 1.5
breast = lambda c: ramp([(0, G0), (.5, G1), (1, G2)], (c.z - 107) / 25)
line_ = lambda c: c.x - 3.6 * sin((131 - c.z) / 24 * pi) * (c.y < 0)      # where one leaf folds over the other
m.shell(lambda c: lo(bust(c), low_(c), 3.2 - line_(c) + 60 * (c.y > 0), c.trunk + 1.5), .058, breast, GOLD, mat='bone', trim_r=.012, relax=16)
m.shell(lambda c: lo(bust(c) + .2, low_(c) + .8, line_(c), 1 - c.y, c.trunk + 1.5), .088, lambda c: breast(c) * 1.08, GOLD, mat='bone', trim_r=.015, relax=16)
for q, of in ((1, .100), (-1, .070)):                                    # gold veins of both leaves
    m.draw([(q * 3.8, 112.6), (q * 6.4, 118.5), (q * 9.6, 125.5)], off=of, r=.008)
    m.draw([(q * 5.6, 116.6), (q * 8.4, 117.6), (q * 10.6, 119.6)], off=of, r=.0055)
    m.draw([(q * 7.0, 120.2), (q * 9.4, 121.0), (q * 11.2, 122.6)], off=of, r=.0055)
p, nn, w = m.spot(0, 125.0)
nn = unit(nn + A(0, 0, .15))
g = rose(.17 * U, (R0, R1, R2), ((3, 14, .66), (4, 38, .86), (4, 66, 1.08)), 3).aim(p + nn * .085 * U, nn, UP)
m._put(g, np.tile(w, (len(g.v), 1)))

# ---------------------------------------------------------------- arms: bark above, an ivory cuff, leaves on the forearm
m.shell(lambda c: lo((c.up - .22) * 29, (.90 - c.up) * 29, c.arm + 1.5), .030, lambda c: ramp([(0, B2), (.5, B1), (1, B0)], c.up), GOLD, mat='bone', trim_r=.010)
m.shell(lambda c: lo((c.fo - .10) * 24, (1.04 - c.fo) * 24, c.arm), .034, lambda c: ramp([(0, IV3), (.5, IV2), (1, IV)], c.fo), GOLD, mat='bone', trim_r=.012, lift=lambda c: .035 * smoothstep(c.fo, .75, 1.03))
for q_, n_ in SIDES:
    f = m.P['wrist'] * [q_, 1, 1] * .5 + m.P['elbow'] * [q_, 1, 1] * .5
    for k, aa in enumerate((-1.0, 1.0, 0)):
        o = m.limb('fore' + n_, np.array([.90]), np.array([aa]), np.array([.05 * U + .016 * (k == 2)]))[0]
        e = m.limb('fore' + n_, np.array([.14]), np.array([aa]), np.array([.13 * U]))[0]
        if q_ > 0 and k == 2:
            continue                                                     # there the shield sits
        vleaf(o, e - o, o - (m.P['wrist'] * [q_, 1, 1] * .75 + m.P['elbow'] * [q_, 1, 1] * .25), .84 if k == 2 else .70, .30, 4, bone='fore' + n_, pairs=2, thick=.024, curl=14, r=.007)

# ---------------------------------------------------------------- legs: bark cuisses, leaf greaves over tall bark boots
m.shell(lambda c: lo((c.th - .20) * 40 + 5 * cos(seen(c)) - 5, (.84 - c.th) * 40, c.leg + 3), .034, lambda c: ramp([(0, B2), (.5, B1), (1, B0)], c.th), GOLD, mat='bone', double=True, trim_r=.012, relax=8)
m.shoes(B1, B0, shaft=None, toe=None)
m.shell(lambda c: lo((c.sh - .10) * 37, (1.0 - c.sh) * 37, c.leg), .040, lambda c: ramp([(0, B2), (.4, B1), (1, B0)], c.sh), GOLD, mat='bone', trim_r=.014, relax=8, lift=lambda c: .02 * smoothstep(c.sh, .4, .1))
for q_, n_ in SIDES:
    sp = lambda t, a, o: m.limb('shin' + n_, np.array([t]), np.array([a]), np.array([o * U]))[0]
    for aa, t0, L, W, of in ((-1.15, .86, 1.10, .38, .066), (1.15, .86, 1.10, .38, .066), (0, .90, 1.42, .44, .085)):       # three leaves up the shin, the front one over the knee
        o, e = sp(t0, aa, of), sp(.18, aa, of + .035)
        vleaf(o, e - o, unit((o + e) / 2 - (m.P['knee'] + m.P['ankle']) / 2 * [q_, 1, 1]) * [1, 1, 0], L, W, -6, bone='shin' + n_, pairs=3, thick=.034, curl=20 if aa else 26)
    stone((sp(.88, 0, .115), unit(FRONT + UP * .1), None), .060, RED, 'shin' + n_)

# ---------------------------------------------------------------- the coat: dark green outside, ivory inside, with leaves over the hips
NB_ = 12
n0 = len(m.parts)
m.skirt(101.5, 3.45, .85, gap=1.75, pleats=6, col=(G0, G1), inside=IV2, off=.07, deep=.060, nb=NB_, seg=62,
        hem=lambda a: (.66 + .34 * float(smoothstep(abs(a), .85, 1.6)) - .50 * float(smoothstep(abs(a), 1.8, 2.5))))
m._sk[-1] = (*m._sk[-1][:2], 9)
sun = lambda u, q: smoothstep(np.abs(np.hypot(u * 1.15, (q - .60) * 2.3) - .15 - .10 * np.abs(cos(2.5 * np.arctan2(u, (q - .60) * 2)))), .022, .010)
m.panel(0, 99.5, 2.45, .60, (IV2, IV), inside=IV3, off=.13)
for aa, L, W, of in ((-1.90, .95, .62, .10), (1.90, .95, .62, .10), (-1.18, 1.10, .64, .13), (1.18, 1.10, .64, .13), (-.62, .78, .46, .155), (.62, .78, .46, .155)):      # hip leaves, laid like tiles
    o = m.torso(np.array([aa]), 101.8, np.array([of * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    vleaf(o, -UP + r_ * .46, r_, L, W, 10, bone=f'sk{int(round((aa % (2 * pi)) / (2 * pi) * NB_)) % NB_}', pairs=3, thick=.030, curl=26, shape=bud(11, .7, .62, .40))
m.belt(101.4, .11, .100, B1, tilt=0, thick=.036)
f_ = m.torso(np.zeros(1), 101.4, np.array([.165 * U]))[0]
m.add(lathe([(0, .02 * U), (.155 * U, .02 * U), (.185 * U, .0), (.17 * U, -.03 * U)], 28, 2, 180).aim(f_, FRONT, UP).paint(GOLD).use('metal'), 'hips')
m.jewel((f_ + FRONT * .03 * U, FRONT, None), .085, RED, bone='hips')

# ---------------------------------------------------------------- the cape: rose red inside, outside row over row of leaves, a hem of red petals
CL, CW, CF, FOL, CO_ = 4.45, 1.12, 1.12, 5, .24
z1_ = m.M(A(0, 0, 1.315))[2]
yb_ = m.torso(pi, 125.5)[1] + CO_ * U


def cpt(u, q, o=0.0):
    """Point of the cape: u -1..1 across, q 0..1 down (it may run a little past 1), o metres off its middle, outwards."""
    u, q, o = np.broadcast_arrays(*(np.asarray(v, float) for v in (u, q, o)))
    w = (CW * .66 + CF * q ** .8) * U
    y = yb_ + (.10 * q ** .5 + .60 * q ** 1.5) * U - .46 * U * np.abs(u) ** 2.6 * (1 - .6 * np.minimum(q, 1)) + .070 * U * q ** .5 * cos(u * FOL * pi)
    return np.stack([u * w + .55 * o * u, y + o, z1_ - q * CL * U - .10 * U * np.abs(u) ** 1.6 * (1 - np.minimum(q, 1))], -1)


CH = {}
for nm, x in (('capeL', .8), ('capeM', 0), ('capeR', -.8)):
    CH[nm] = m.chain(nm, [cpt(x, v) for v in np.linspace(.04, 1, 5)], 'chest')
    m.soft.append(dict(bones=CH[nm], w=.36, gain=.9, amp=2.0, phase=x, most=45))


def cweights(uu, qq):
    f = np.clip((qq - .04) / .96, 0, 1) * 4
    L = {'capeL': np.clip(uu / .8, 0, 1), 'capeR': np.clip(-uu / .8, 0, 1)}; L['capeM'] = 1 - L['capeL'] - L['capeR']
    w = {'chest': 1 - smoothstep(f, 0, .5)}
    for nm, C in CH.items():
        for i, b in enumerate(C):
            w[b] = (smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)) * (1 - (smoothstep(f, i + .5, i + 1.5) if i < 3 else 0)) * L[nm]
    t = sum(w.values())
    return {b: v / t for b, v in w.items()}


def on_cape(rows_uv, col, mat='cloth', close=True):
    """A skin over rings of (u, q, o) on the cape."""
    g = rings([cpt(*np.array(r).T) for r in rows_uv], close)
    uv = np.vstack([np.array(r)[:, :2] for r in rows_uv])
    if len(g.v) > len(uv):
        uv = np.vstack([uv, np.array(rows_uv[0])[:, :2].mean(0), np.array(rows_uv[-1])[:, :2].mean(0)])
    g.w = ('map', cweights(uv[:, 0], uv[:, 1]), 0)
    g.col[:, :3] = col[:len(g.v)] if len(col) >= len(g.v) else np.vstack([col, col[:1], col[-1:]])
    return g.use(mat)


uu = np.linspace(-1, 1, 41); th = .016 * U
hem_ = lambda u: .955 + .03 * np.abs(cos(u * pi * 3.5))
R_, C_ = [], []
for q in np.linspace(0, 1, 14):
    R_.append([(u, q * hem_(u), th) for u in uu] + [(u, q * hem_(u), -th) for u in uu[::-1]])
    k = .5 + .5 * cos(uu * FOL * pi)
    C_ += [np.tile(rgb(G0), (41, 1)), ramp([(0, R0), (1, R1)], np.clip(.25 + .5 * (1 - k[::-1]) + .35 * q, 0, 1))]
m.add(on_cape(R_, np.vstack(C_)))
P = cpt(uu, hem_(uu))
W_ = cweights(np.concatenate([np.repeat(uu, 6), uu[:1], uu[-1:]]), np.concatenate([np.repeat(hem_(uu), 6), hem_(uu[:1]), hem_(uu[-1:])]))
c = _cord(P, A(0, 1, .1), .012 * U, 1, False, None, GOLD); c.w = ('map', W_, 0); m.add(c)
for s_ in (1, -1):                                                       # a rolled gold edge down both sides
    q = np.linspace(0, 1, 22) * hem_(1.0)
    c = _cord(cpt(s_ * 1.0, q), A(s_, .3, 0), .015 * U, 1, False, None, GOLD); c.w = ('map', cweights(np.full(len(c.v), s_ * 1.0), np.concatenate([np.repeat(q, 6), q[:1], q[-1:]])), 0); m.add(c)
SHP = bud(9, .55, .62, .42)


def tile(u0, q0, L, W, o0, o1, stops, rim, rib, lean=0.0, k=9):
    """One leaf of the cape: root at u0, q0, L long (share of the cape), W wide (share of its width); its tip stands off over the row below."""
    t, w = SHP
    a = np.linspace(-1, 1, k)
    R, C = [], []
    for ti, wi in zip(t, w):
        u = np.clip(u0 + a * wi * W / 2, -1.035, 1.035)
        q = q0 + ti * L + .0 * a
        o = (o0 + (o1 - o0) * ti ** 1.3 + .022 * (1 - a ** 2) + lean * a) * U
        R.append([*zip(u, q, o), *zip(u[-2:0:-2], q[-2:0:-2], o[-2:0:-2] - .020 * U)])
        e = np.maximum(np.abs(a) * smoothstep(ti, .22, .42), smoothstep(ti, .86, 1.0))
        c = np.tile(ramp(stops, ti), (k, 1))
        c = c * (1 - smoothstep(e, .80, .97)[:, None]) + np.array(rgb(rim)) * smoothstep(e, .80, .97)[:, None]
        C.append(np.vstack([c, np.tile(rgb(stops[0][1]), (len(u[-2:0:-2]), 1))]))
    m.add(on_cape(R, np.vstack(C)))
    if rib:
        ts = np.linspace(.04, .90, 8)
        oo = (o0 + (o1 - o0) * ts ** 1.3 + .026) * U
        P = cpt(u0, q0 + ts * L, oo)
        c = _cord(P, A(0, 1, .2), np.linspace(1, .4, 8) * .010 * U, .8, False, None, GOLD, 5)
        c.w = ('map', cweights(np.full(len(c.v), u0), np.concatenate([np.repeat(q0 + ts * L, 5), [q0, q0 + L]])), 0); m.add(c)


ROSY = [(0, R0), (.55, R1), (1, '#f2527a')]
LEAF = lambda k: [(0, tuple(mix(G0, '#062414', .35))), (.6, tuple(mix(G0, G1, .50 + .16 * k))), (1, tuple(mix(G1, G2, .25 + .18 * k)))]
for j, (n, q0, L, W, st, rim, rib) in enumerate(((8, .770, .275, .33, ROSY, '#ffb0bd', False), (7, .590, .315, .37, LEAF(3), GOLD, True), (6, .400, .310, .42, LEAF(2), GOLD, True), (5, .215, .300, .50, LEAF(1), GOLD, True), (4, .0, .315, .62, LEAF(0), GOLD, True))):
    for i in range(n):
        u0 = (i + .5) / n * 2 - 1 if n % 2 else (i - (n - 1) / 2) / (n - 1) * (2 - W * .55)
        u0 = (i - (n - 1) / 2) / (n - 1) * (2 - W * .62)
        tile(u0, q0, L, W * 1.12, .052 + .012 * j, .092 + .012 * j, st, rim, rib, .010 * (1 if i % 2 else -1))

t_ = np.linspace(-1.02, 1.02, 25)                                         # a rolled collar of bark holds the first row
P = cpt(t_, .012, .075 * U)
c = _cord(P, A(0, 1, .3), .070 * U, .8, False, None, B1, 10, 'bone'); c.w = ('map', cweights(np.full(len(c.v), 0.), np.zeros(len(c.v))), 0); m.add(c)
for o_ in (-.04, .04):
    c = _cord(P + A(0, .040, o_) * U, A(0, 1, .3), .012 * U, .8, False, None, GOLD); c.w = ('map', cweights(np.full(len(c.v), 0.), np.zeros(len(c.v))), 0); m.add(c)

# ---------------------------------------------------------------- shoulders: three veined leaves each over a cap of bark; a rose on her left
for q_, n_ in SIDES:
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .03, 0, .075) * U
    g = lathe([(.36 * U * sin(x), .30 * U * cos(x)) for x in np.linspace(0, 1.45, 8)], 26, 1, 180).grad(B0, B2, 'z')
    m.add(g.aim(c + A(q_ * .02, 0, -.10) * U, unit(A(q_ * .62, 0, .78)), FRONT).use('bone'), 'upper' + n_)
    for k, (ang, L, wd, dz) in enumerate(((-62, .66, .52, -.03), (62, .66, .52, -.03), (0, .98, .68, .025))):
        d = unit(A(q_ * cos(math.radians(ang)), sin(math.radians(ang)), -.26))
        vleaf(c - d * (.18 if k == 2 else .06) * U + UP * (.185 + dz) * U, d, UP, L, wd, 50, bone='upper' + n_, pairs=3, thick=.032, cup=-.28, curl=52, shape=bud(12, .75, .55, .42), sides=12, r=.010)
    if q_ > 0:
        m.add(rose(.21 * U, (R0, R1, R2), ((3, 14, .66), (4, 38, .86), (4, 66, 1.08)), 8).aim(c + A(-.06, -.08, .235) * U, (.35, -.5, .85), UP), 'upper.L')
    else:
        stone((c + A(.02, -.03, .245) * U, unit(A(-.1, -.25, .95)), None), .095, RED, 'upper.R')

# ---------------------------------------------------------------- the rapier: a thorn branch; three shoots wind up from the grip and close into the blade
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
F_ = lambda *q: np.array([B(*x) for x in q])
m.bone('sword', B(0, 0, .16), B(0, 0, 3.6), 'hand.R')
m.add(rod(F_((0, 0, -.26), (0, 0, .20)), .038 * U, 12, 3).paint(B0).use('skin'), 'hand.R')
h = np.linspace(0, 1, 44)
m.add(_cord(g_ + np.outer(.042 * U * cos(h * 30), side) + np.outer(.042 * U * sin(h * 30), pn) + np.outer((-.22 + .40 * h) * U, ax), np.outer(cos(h * 30), side) + np.outer(sin(h * 30), pn), .009 * U, 1, False, None, GOLD, 5), 'hand.R')
m.add(rose(.095 * U, (R0, R1, R2), ((3, 20, .8), (4, 55, 1.0)), 4).aim(B(0, 0, -.31), -ax, side), 'hand.R')
z = np.linspace(0, 1, 24)
bl = sweep(np.array([B(.02 * sin(q * 3), 0, .24 + 3.35 * q) for q in z]), pn, U * np.maximum(.064 * (1 - z ** 2.4), .004), U * np.maximum(.030 * (1 - z ** 2), .003), 0, 12, 0, True, .8)
tone(bl, [(0, G2), (.18, '#a9d977'), (.45, IV), (1, '#ffffff')], None, None, .2, G2, .16)
m.add(bl.use('bone'), 'sword')
for k in range(3):                                                       # the shoots of bark, thinning out along the blade
    t = np.linspace(0, 1, 26)
    a = 2 * pi * k / 3 + 6.5 * t; r = (.075 * (1 - t) + .030) * (1 - .25 * t)
    P = np.array([B(r_ * 1.15 * cos(x), r_ * .85 * sin(x), .16 + (1.45 + .35 * k) * q) for r_, x, q in zip(r, a, t)])
    g = tube(P, U * (.027 * (1 - t) ** .8 + .006), 8, 1, sharp=180); g.grad(B1, B2, tuple(ax))
    m.add(g.use('bone'), 'sword')
    for i in (6, 13, 19):
        o_ = unit(P[i] - B(0, 0, .16 + (1.45 + .35 * k) * t[i]))
        m.add(rod(np.array([P[i], P[i] + o_ * .060 * U + ax * .02 * U, P[i] + o_ * .100 * U + ax * .075 * U]), np.array([.024, .016, .006]) * U, 8, 3).paint(GOLD).use('metal'), 'sword')
for k in range(3):                                                      # the basket: three briars that swing from guard to pommel
    b0 = 2 * pi * k / 3 + .5
    P = F_(*[(.30 * sin(pi * q) ** .8 * cos(b0 + 1.5 * q), .30 * sin(pi * q) ** .8 * sin(b0 + 1.5 * q), .24 - .50 * q) for q in np.linspace(0.0, 1, 10)])
    m.add(rod(P, .020 * U, 8, 3).paint(GOLD).use('metal'), 'hand.R')
for k in range(5):
    b0 = 2 * pi * k / 5
    d = side * cos(b0) + pn * sin(b0)
    vleaf(B(0, 0, .20), d + ax * .15, ax, .30, .21, 0, bone='hand.R', pairs=0, thick=.016, cup=.3, curl=30, shape=bud(9, .8, .4, .45), sides=10, r=.007)

# ---------------------------------------------------------------- the bud shield on her left forearm: every petal on its own bone
fw, fe = m.P['wrist'], m.P['elbow']
fd = unit(fw - fe)
SN = unit(np.cross(fd, A(0, 1, 0)) * 1); SN = SN if SN[0] > 0 else -SN      # out from the arm
SC = fe + (fw - fe) * .62 + SN * .17 * U
up_ = -fd
sd = np.cross(up_, SN)
m.bone('shield', SC, SC + SN * .3 * U, 'fore.L')
m.add(lathe([(0, -.07 * U), (.22 * U, -.07 * U), (.27 * U, 0), (.22 * U, .05 * U), (0, .06 * U)], 28, 2, 180).aim(SC, SN, up_).paint(GOLD).use('metal'), 'shield')
PET = []
for j, (n, L, W, a0, nm) in enumerate(((5, .84, .92, .0, 'pi'), (6, 1.04, 1.06, .3, 'po'), (5, 1.14, .74, .1, 'se'))):
    for i in range(n):
        b0 = 2 * pi * i / n + a0
        d = sd * sin(b0) + up_ * cos(b0)
        tn = np.cross(SN, d)
        o = SC + d * (.05 + .03 * j) * U + SN * .03 * U
        b = m.bone(f'{nm}{i}', o, o + d * .4 * U, 'shield')
        PET.append((b, d, nm))
        if nm == 'se':
            vleaf(o, d * .80 + SN * .62, d, L, W * .66, 74, bone=b, pairs=3, thick=.030, cup=-.30, curl=34, shape=bud(12, .85, .5, .40), r=.009)
        else:                                                            # each petal lies a little askew, one edge under its neighbour
            g = petal(o, d * .62 + SN * .80, d + tn * .13, L * U, W * .86 * U, 72 - 6 * j, bud(11, .10, .42, .64), .024 * U, -.36, 12, 24)
            g.col[:, :3] = ramp([(0, R0), (.45, '#b8143a'), (.80, R1), (1, '#f4506f')], g.t)
            g.tint('#ffb3c0', smoothstep(np.maximum(np.abs(g.u) * smoothstep(g.t, .25, .6), smoothstep(g.t, .86, 1.0)), .86, .99) * .85)
            m.add(g.use('cloth'), b)
m.add(rose(.32 * U, (R0, R1, R2), ((3, 10, .8), (5, 36, 1.02)), 6).aim(SC + SN * .02 * U, SN, up_), 'shield')

# ---------------------------------------------------------------- fewer triangles where nobody sees them
m._dress()
for f_ in m._forms:
    f_._dress()


def lighten(g, k, floor=420):
    """Fewer triangles for a garment; every new point takes the weights of the nearest old one."""
    n = sum(len(q) - 2 for q in g.f)
    if n < floor or g.w is None:
        return
    v0, w0 = g.v.copy(), g.w
    g.decimate(int(n * k))
    if w0[0] == 'map':
        kd = KDTree(len(v0))
        for i, p in enumerate(v0):
            kd.insert(p, i)
        kd.balance()
        near = [kd.find(p)[1] for p in g.v]
        g.w = ('map', {b: np.broadcast_to(np.asarray(v, float), len(v0))[near] for b, v in w0[1].items()}, 0)


_count = {}
for g in m.parts:
    n = sum(len(q) - 2 for q in g.f)
    if g.w and g.w[0] == 'skin' and n > 1500:
        lighten(g, .42)
    elif g.w and g.w[0] == 'map' and g.mat in ('skin', 'bone', 'metal'):
        lighten(g, .34 if n > 6000 else dict(skin=.26, bone=.33 if 'head' in g.w[1] else .35, metal=.28)[g.mat], 260)
    _count[g.mat.split(':')[0]] = _count.get(g.mat.split(':')[0], 0) + sum(len(q) - 2 for q in g.f)
print('triangles', _count)
print(sorted(((sum(len(q) - 2 for q in g.f), g.mat[:6], list(g.w[1])[:2]) for g in m.parts), key=lambda x: -x[0])[:16])


# ---------------------------------------------------------------- effects
def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


O = A(-.05, -1.30, 1.50)                                                 # where the thrust leaves the blade
END = A(-.05, -3.2, 1.35)
AX = unit(END - O)
ex, ey = unit(np.cross(AX, UP)), unit(np.cross(np.cross(AX, UP), AX))
for k in range(2):                                                      # two briars that wind round the thrust
    n = fxb(f'fx_vine{k}', O, AX, 1.0)
    q = np.linspace(0, 1, 60)
    R = .05 + .24 * sin(pi * q ** .8) ** .9
    an = 2 * pi * 2.1 * q + pi * k
    P = O + np.outer(q * np.linalg.norm(END - O), AX) + np.outer(R * cos(an), ex) + np.outer(R * sin(an), ey)
    g = tube(P, .040 * (1 - .75 * q ** 2) + .004, 8, 1, sharp=180)
    g.col[:, :3] = ramp([(0, '#2f8f45'), (.6, '#a8ef6a'), (1, '#f4ffd0')], np.concatenate([np.repeat(q, 8), [0, 1]])[:len(g.v)] if len(g.v) <= 482 else np.linspace(0, 1, len(g.v)))
    m.add(g.use('bone'), n)
    for i in range(5, 58, 6):
        o_ = unit(P[i] - (O + AX * ((P[i] - O) @ AX)))
        m.add(rod(np.array([P[i], P[i] + o_ * .07 + AX * .03, P[i] + o_ * .12 + AX * .09]), [.022, .014, .003], 6, 1).paint('#f2ffc8').use('bone'), n)
fxb('fx_tip', O, AX, 1.0)                                                # a long white line of light
m.add(Geo(np.array([O + ex * .10, O + AX * 2.1, O - ex * .10, O - AX * .35]), [(0, 1, 3), (3, 1, 2)], np.array([[1, 1, 1, .9], [1, 1, 1, 0], [1, 1, 1, .9], [1, 1, 1, 0]], float), mat='fx', sharp=180), 'fx_tip')
fxb('fx_rose', END)
m.add(rose(.62, ('#a00c30', '#ff2f58', '#ffc4d0'), ((3, 14, .62), (4, 36, .80), (5, 60, 1.0), (6, 80, 1.15)), 2).use('cloth').aim(END, (0, .85, .5), UP), 'fx_rose')
fxb('fx_star', END)
m.add(star(1.5, 6, .10, '#ffffff', '#ffd2da').aim(END, (0, 1, .55), UP).move(0, .25, .1), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(.95, .16, 64, '#ffffff', '#ff8fa6', 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
FLY = []
rnd = np.random.default_rng(5)
for i in range(10):
    n = fxb(f'fx_petal{i}', END)
    d = unit(A(cos(2 * pi * i / 10 + .3), rnd.uniform(-.2, .7), sin(2 * pi * i / 10 + .3) * .8 + .25))
    FLY.append(d)
    g = petal(END - d * .09, d, unit(np.cross(d, A(.3, 1, .2))), .21, .16, 40, bud(8, .15, .4, .6), .008, -.3, 8, 20)
    g.col[:, :3] = ramp([(0, '#b01238'), (1, '#ff93a6')], g.t)
    m.add(g.use('cloth'), n)
GC = A(.10, -1.00, 1.42)                                                 # the heart of the guarding rose
fxb('fx_halo', GC)
m.add(disc_ring(1.32, .20, 72, '#ffe9a8', '#ff9fb2', .95, 0).aim(GC, FRONT, UP), 'fx_halo')
fxb('fx_halo2', GC)
m.add(disc_ring(1.50, .06, 72, '#ffffff', '#ffd2da', .9, .1).aim(GC, FRONT, UP), 'fx_halo2')
for i in range(6):
    a_ = 2 * pi * i / 6
    fxb(f'fx_mote{i}', GC)
    m.add(ball(.035, 10, 6).move(*GC).paint('#ffe9a0').use('glow:#ffe9a0'), f'fx_mote{i}')


# the ring of roses she wakes in (summon)
RING = []
for i in range(6):
    a_ = 2 * pi * (i + .5) / 6
    c_ = A(1.02 * sin(a_), -1.02 * cos(a_), .02)
    n = fxb(f'fx_bud{i}', c_)
    for cnt, tl, L, wd, ph in ((3, 62, .30, .24, 0), (5, 22, .40, .30, .5)):
        for j in range(cnt):
            b0 = 2 * pi * (j + ph) / cnt
            r_ = A(cos(b0), sin(b0), 0)
            d = r_ * cos(math.radians(tl)) + UP * sin(math.radians(tl))
            g = petal(c_ + UP * .05, d, unit(UP * -cos(math.radians(tl)) + r_ * sin(math.radians(tl))), L, wd, -28, bud(7, .1, .42, .62), .014, .30, 6, 20)
            g.col[:, :3] = ramp([(0, R0), (.5, R1), (1, R2)], g.t)
            m.add(g.use('cloth'), n)
    for j in range(3):
        b0 = 2 * pi * j / 3 + .4
        g = petal(c_, A(cos(b0), sin(b0), .16), UP, .46, .20, 12, bud(7, .85, .5, .4), .014, -.2, 8)
        m.add(tone(g, [(0, G0), (.6, G1), (1, G2)], G0).use('bone'), n)
    RING.append(n)


# ---------------------------------------------------------------- posture and moves
def arms(p, tip, sword, palm=(0, 0, -1), left=None, lpole=(.8, .5, -.6), pole=(-.8, .5, -.7)):
    """The rapier hand at `sword` with the blade along `tip`; the shield hand at `left`."""
    m.hold(p, -1, sword, tip, palm, pole)
    if left is not None:
        m.place(p, 'arm.L', left, lpole)
    return p


READY = arms(m.stand(1, 0, 1.05, -6), (-.20, -.62, -.62), A(-.50, -.42, 1.17), (.9, -.3, 0), A(.46, -.40, 1.24))
m.stance(READY)
BREATH = arms(m.stand(1, 2, 1.05, 4), (-.24, -.60, -.58), A(-.51, -.43, 1.20), (.9, -.3, 0), A(.47, -.41, 1.265))
BREATH['hips']['loc'] = (.11 * U, 0, -.018 * U); BREATH['chest'] = (-1.5, 5, 6); BREATH['head'] = (-4, -2, 6)
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 30, 72), loop=True, step=3)

ATT, HIT = 62, 27
DRAW = arms(m.fight(-1, .30, .85, 20, 2, (0, .75)), (.05, -1, .02), A(-.42, .30, 1.88), (.3, 0, -1), A(.38, -.42, 1.50), (.8, .2, -.8), (-1, .6, .1))
STEP = arms(m.fight(-1, .22, .55, 40, 10, (0, -.60)), (.03, -1, .02), A(-.42, -.50, 1.60), (.2, 0, -1), A(.55, -.30, 1.45), (.8, .4, -.6), (-1, .6, -.2))
LUNGE = arms(m.fight(-1, .95, 1.45, 58, 12, (0, -1.55)), (0, -1, -.02), A(-.06, -1.72, 1.40), (.2, 0, -1), A(.62, .22, 1.42), (.5, .4, .8), (-.7, .2, -.7))
HOLD = arms(m.fight(-1, .90, 1.45, 62, 13, (0, -1.60)), (.02, -1, .03), A(-.05, -1.78, 1.42), (.2, 0, -1), A(.64, .26, 1.40), (.5, .4, .8), (-.7, .2, -.7))
BACK = arms(m.fight(-1, .25, .70, 25, 4, (0, -.35)), (-.35, -.85, .30), A(-.50, -.72, 1.35), (.8, -.2, -.4), A(.50, -.40, 1.32))
K = m.blink({}, 50)
for k in range(2):
    show(K, f'fx_vine{k}', (HIT - 5, (.5, .05, .5)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 9, (1.15, 1, 1.15)), (HIT + 14, (.1, 1, .1)))
show(K, 'fx_tip', (HIT - 5, .3), (HIT - 1, 1.1), (HIT + 5, .0))
show(K, 'fx_rose', (HIT - 1, .1, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.12, (0, 0, 0), (0, 0, 0)), (HIT + 12, 1.0), (HIT + 19, 0, (0, 0, .1), (0, 60, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring', (HIT, .2), (HIT + 6, 1.35), (HIT + 10, 1.6), (HIT + 12, 0))
for i, d in enumerate(FLY):
    s_ = 1.1 + .4 * (i % 3)
    show(K, f'fx_petal{i}', (HIT + 1, .4, (0, 0, 0), (0, 0, 0)), (HIT + 7, 1.3, tuple(d * .8 * s_), (90, 40 * i, 60)), (HIT + 16, 1.2, tuple(d * 1.2 * s_ - A(0, 0, .15)), (200, 40 * i, 160)),
         (HIT + 25, 0, tuple(d * 1.4 * s_ - A(0, 0, .6)), (300, 40 * i, 260)))
m.play('attack', ATT, {11: DRAW, 15: DRAW, 20: STEP, HIT - 1: LUNGE, HIT + 10: HOLD, 49: BACK}, K, hit=HIT)

DEF, GA, GB = 66, 15, 46
RAISE = arms(m.fight(1, .55, 1.05, 30, 10, (0, .15)), (-.55, .35, -.55), A(-.66, .10, 1.10), (0, -.5, -.8), A(.02, -.86, 1.42), (1, 0, -.35))
PUSH = arms(m.fight(1, .68, 1.10, 32, 14, (0, .30)), (-.55, .35, -.58), A(-.66, .18, 1.02), (0, -.5, -.8), A(.02, -.76, 1.38), (1, 0, -.35))
W0 = Matrix([list(SN), list(up_), list(np.cross(SN, up_))]).transposed()
W1 = Matrix([list(unit(FRONT + UP * .12)), list(unit(UP - FRONT * .12)), list(np.cross(unit(FRONT + UP * .12), unit(UP + UP * 0 - FRONT * .12)))]).transposed()
FACE_ = (W1 @ W0.transposed()).to_quaternion()


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def bloom(a, f):
    w = curve(f, {0: 0, 11: 1, GB + 2: 1, GB + 14: 0, DEF: 0})
    if w > 1e-3:
        q0 = a.d('shield').to_quaternion()
        a.turn('shield', q0.slerp(FACE_, w))
        sc = 1 + .75 * curve(f, {0: 0, 7: 0, GA + 1: 1.08, GA + 5: 1, 26: .92, 31: 1.02, GB: 1, GB + 9: 0, DEF: 0})
        p_ = a.at('shield', SC)
        a.put('shield', p_ + Vector(FRONT * .30 * U * w), a.d('shield').to_quaternion(), sc)
    for i, (b, d, nm) in enumerate(PET):
        lag = dict(se=0, po=2, pi=4)[nm]
        o = curve(f, {0: 0, 5 + lag: 0, GA + lag: 1.1, GA + 4 + lag: 1, GB - lag / 2: 1, GB + 10 - lag / 2: 0, DEF: 0})
        a._set(b, Quaternion(Vector(np.cross(SN, d)), math.radians(o * dict(se=80, po=58, pi=20)[nm])))


K = m.blink({}, 27, 56, shut=.35)
show(K, 'fx_halo', (GA - 4, .1), (GA + 4, 1.0, (0, 0, 0), (0, 0, 0)), (26, .92), (31, 1.06), (GB, 1.0, (0, 0, 0), (0, 90, 0)), (GB + 7, 0, (0, 0, 0), (0, 130, 0)))
show(K, 'fx_halo2', (GA, .5), (26, 1.0), (31, 1.25), (34, 0))
for i in range(6):
    a_ = 2 * pi * i / 6
    P_ = lambda t, r_: (r_ * cos(a_ + t), -.05, r_ * sin(a_ + t))
    show(K, f'fx_mote{i}', (GA, 0, P_(0, .4)), (GA + 8, 1.3, P_(.8, 1.35)), (30, 1.0, P_(1.7, 1.42)), (GB, 1.0, P_(2.8, 1.35)), (GB + 8, 0, P_(3.6, .8)))
m.play('defend', DEF, {12: RAISE, 23: RAISE, 27: PUSH, 33: RAISE, GB: RAISE}, K, bloom, guard=(GA, GB))

# ---- summon: she kneels in a ring of roses that close as she wakes; she rises, briars climb the lifted blade and it blooms
SUM, UPR = 62, 34


def kneel(lift=0.0, bow=1.0):
    """One knee on the ground, the rapier planted before her, the bud across the other knee."""
    p = m.stand(1, -8, 1, 0, .4)
    p['hips'] = dict(rot=(7, 0, -10), loc=(0, .10, -(1.84 - lift) * U))
    p['spine'] = (9 * bow, 0, 3); p['chest'] = (9 * bow, 0, 4); p['neck'] = (13 * bow, 0, 0); p['head'] = (17 * bow, 0, 3)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.20, -.40, an), (.25, -1, .3), 8)
    m.place(p, 'leg.R', (-.17, .62, an + .18), (-.15, -1, -.8), quat((58, 0, -6)))
    return arms(p, (-.26, -.30, -.92), A(-.30, -.52, 1.17), (.7, -.5, 0), A(.36, -.46, .98), (.8, .4, -.5), (-.9, .4, -.2))


RAISED = arms(m.stand(-1, 8, 1.15, 0, .5), (.10, -.10, 1), A(-.30, -.42, 1.86), (.7, -.7, 0), A(.50, -.34, 1.28), (.8, .5, -.6), (-1, -.1, -.5))
RAISED['head'] = (-8, 3, RAISED['head'][2]); RAISED['chest'] = (-5, *RAISED['chest'][1:])
K = {}
for f_, v in ((1, .06), (17, .06), (24, 1.2), (36, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
for i, n in enumerate(RING):
    t = i % 3
    show(K, n, (1, 1.0, (0, 0, 0), (0, 0, 0)), (12 + t, (1.08, 1.0, 1.08), (0, 0, 0), (0, 0, 20)), (21 + t, (.42, 1.45, .42), (0, 0, 0), (0, 0, 80)), (28 + t, (.05, .4, .05), (0, 0, -.05), (0, 0, 130)))
show(K, 'fx_halo', (4, .2, (0, 1.0, -1.38), (-90, 0, 0)), (14, .84, (0, 1.0, -1.38), (-90, 0, 0)), (24, .60, (0, 1.0, -1.38), (-90, 0, 0)), (30, 0, (0, 1.0, -1.38), (-90, 0, 0)))
HAND = A(-.27, -.44, 2.02)                                               # where the lifted blade begins
for k_ in range(2):
    at_ = tuple(HAND - O)
    show(K, f'fx_vine{k_}', (UPR - 6, (.42, .05, .42), at_, (-88, 0, 0)), (UPR + 1, (.55, .56, .55), at_, (-88, 0, 0)), (UPR + 7, (.6, .58, .6), at_, (-88, 0, 0)), (UPR + 11, (.25, .04, .25), at_, (-88, 0, 0)))
TOP_ = HAND + A(.10, -.12, 1.12)
show(K, 'fx_rose', (UPR, .1, tuple(TOP_ - END), (0, 0, 0)), (UPR + 5, .52, tuple(TOP_ - END), (0, 0, 0)), (UPR + 10, .46, tuple(TOP_ - END)), (UPR + 15, 0, tuple(TOP_ - END), (0, 40, 0)))
show(K, 'fx_star', (UPR + 1, .1, tuple(TOP_ - END), (0, 0, 0)), (UPR + 4, .62, tuple(TOP_ - END)), (UPR + 9, 0, tuple(TOP_ - END)))
for i, d in enumerate(FLY):
    s_, o_ = .55 + .18 * (i % 3), TOP_ - END
    show(K, f'fx_petal{i}', (UPR + 3, .3, tuple(o_), (0, 0, 0)), (UPR + 9, 1.0, tuple(o_ + d * s_), (90, 40 * i, 60)), (UPR + 17, .9, tuple(o_ + d * s_ * 1.35 - A(0, 0, .45)), (200, 40 * i, 160)),
         (UPR + 25, 0, tuple(o_ + d * s_ * 1.5 - A(0, 0, 1.1)), (300, 40 * i, 260)))
KN = kneel()
m.play('summon', SUM, {0: KN, 14: KN, 21: kneel(.30, .5), UPR: RAISED, UPR + 9: RAISED, SUM: READY}, K)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 5), ('body', 160, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(soft=1, card=dict(clip='attack', frame=19, yaw=24, pitch=-6, zoom=1.24), ao_tint='#5a3a2a', ao=0 if '--draft' in sys.argv else .5)
