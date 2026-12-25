"""Snaptrix, Countess of the Flytraps: the hunting flower as a lady of the court. Tall and narrow in the waist, a gown of layered pitcher leaves, deep green outside and
wine red within; before her face a smooth, eyeless mask of dark red lacquer with one seam of gold; behind it a high collar that is a trap, half closed, its veins
lit from inside. Two smaller traps on slender stems look about behind her like hounds, and a train of roots follows her over the ground.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
import human as _hk

_ring0 = ring


def torus(*a, **k):
    g = _ring0(*a, **k); g.sharp = 180
    return g


m = Human('snaptrix', 'Snaptrix, Countess of the Flytraps', H=2.32, build='f', deck='Garden', role='medium', attribute='EARTH', type='Plant', level=5, atk=2000, defense=2300,
          accent='#ffb545', range='ranged', reach=5.9,
          lore='At court she is known for her manners, her collar and her appetite. Invitations to her table are written in nectar, and it is considered rude to have plans for the following day.')
m.budget = 120000
_add = m.add


def add(g, *a, **k):
    if g.mat not in ('metal', 'gem') and g.sharp < 180:
        g = g.copy(); g.sharp = 180
    if g.w and g.w[0] == 'map':
        g.w = ('map', {b: np.broadcast_to(np.asarray(x, float), (len(g.v),)).copy() for b, x in g.w[1].items()}, *g.w[2:])
    return _add(g, *a, **k)


m.add = add
U = m.U
G0, G1, G2, G3 = '#0e3020', '#1c5a34', '#34804a', '#86bd7c'             # deep green, dark to light
R0, R1, R2, R3 = '#3a0a1c', '#741530', '#a92c4a', '#e08a94'             # wine red
AM, AM1, GO, GO2 = '#ffb23e', '#ffe3a0', '#e2b04a', '#87601f'
IV, INK = '#f4ecd2', '#16281f'
L0, L1, L2 = '#fff6d8', '#ffd070', '#f08a2a'
m.hands(left=32, right=24, spread=.6)
m.suit(INK, lines=False)
_sl = Human._smooth_line
Human._smooth_line = lambda s, P, N, W, closed, n=10, step=None: _sl(s, P, N, W, closed, n, step or (.070 if isinstance(s, _hk.Form) else .110) * U)
HP = lambda x, y, z: m.HC + A(x, y, z) * U
neckz = m.M(A(0, 0, 1.375))[2]


# ---------------------------------------------------------------- one half of a trap
def lobe(O, ex, eo, en, R, bone, W=.95, D=.34, nu=22, nt=9, out=(G0, G1, G2), inn=(R1, R2, R3), teeth=15, tl=.52, veins=7, lit=False, hairs=True, dew=True, tr=1.0, fan=0.0):
    """O: middle of the hinge, ex: along the hinge, eo: from the hinge to the rim, en: the outer side. R: half the length of the hinge.
    Two skins, each wound for its own side; a rolled rim, long fine teeth, veins, and hairs with a drop of amber dew within."""
    O, ex, eo, en = (np.asarray(v, float) for v in (O, ex, eo, en))
    S = lambda u: R * W * np.maximum(1 - np.abs(u) ** 2.7, 0) ** .52 + .012 * R

    def pos(u, t, off=0.0):
        u, t = np.broadcast_arrays(np.asarray(u, float), np.asarray(t, float))
        s = S(u)
        h = D * s * sin(pi * np.clip(t, 0, 1) ** .92) ** .85 + off
        return O + np.multiply.outer(R * u, ex) + np.multiply.outer(t * s, eo) + np.multiply.outer(h, en)
    put = lambda g, mt: m.add(g.use(mt), bone)
    uu = sin(np.linspace(-pi / 2, pi / 2, nu)); tt = np.linspace(0, 1, nt)
    a, b = np.meshgrid(uu, tt); a, b = a.ravel(), b.ravel()
    F = [(i * nu + j, i * nu + j + 1, (i + 1) * nu + j + 1, (i + 1) * nu + j) for i in range(nt - 1) for j in range(nu - 1)]
    for s_ in (1, -1):
        g = Geo(pos(a, b, (.010 if s_ > 0 else -.010) * R), F, sharp=180)
        if (g.normals() @ en).mean() * s_ < 0:
            g.f = [q[::-1] for q in g.f]
        c = out if s_ > 0 else inn
        g.col[:, :3] = ramp([(0, c[0]), (.55, c[1]), (1, c[2])], b if s_ > 0 else np.clip(b * .9 + .1 * np.abs(a), 0, 1))
        put(g, 'skin')
    x = np.linspace(-.995, .995, 2 * nu)
    P = pos(x, 1.0)
    put(cord(P, eo, .022 * R, 1, False, None, out[2] if not lit else GO, 6), 'metal' if lit else 'skin')
    for i, u in enumerate(np.linspace(-.90, .90, teeth)):
        o = pos(u, .99)
        d = unit(eo * (1 - .55 * u * u) + ex * u * .95)
        L = tl * R * (.72 + .28 * cos(u * 1.5)) * (1 if i % 2 else .86)
        k = np.linspace(0, 1, 5)
        P = o + np.outer(k * L, d) - np.outer(.42 * L * k ** 2, en)
        g = sweep(P, en, R * .021 * tr * (1 - k ** 1.8) + .0022, R * .021 * tr * (1 - k ** 1.8) + .0022, 0, 6)
        put(tone(g, [(0, out[2]), (.18, G3), (.45, IV), (1, '#ffffff')]), 'bone')
    for i, u in enumerate(np.linspace(-.74, .74, veins)):
        t = np.linspace(.03, .95, 9)
        for s_ in (1, -1):
            P = pos(np.clip(u * (.86 + .14 * t) + fan * (t ** 1.7 - .35), -.96, .96), t, s_ * .0145 * R)
            w = R * .014 * (1 - .65 * t) + .001
            if s_ > 0:
                put(sweep(P, en, w * 1.15, w * .5, 0, 5).paint(AM if lit else out[2]), 'glow:#ffae3a' if lit else 'skin')
            else:
                put(sweep(P, -en, w, w * .5, 0, 5).paint(inn[0]), 'skin')
    if lit:                                                              # each vein forks before the rim
        for u in np.linspace(-.74, .66, veins):
            t = np.linspace(.42, .90, 6); x = (t - .42) / .48
            P = pos(np.clip(u * (.86 + .14 * t) + fan * (t ** 1.7 - .35) - .085 * x ** .8, -.96, .96), t, .0145 * R)
            put(sweep(P, en, R * .0085 * (1 - .75 * x) + .0008, R * .005 * (1 - .6 * x) + .0005, 0, 5).paint(AM), 'glow:#ffae3a')
    if hairs:
        for u, t in ((-.12, .62), (.20, .44), (.52, .58)):
            o = pos(u, t); d = unit(-en + ex * u * .4)
            put(rod(np.array([o + d * .016 * R, o + d * .13 * R, o + d * .25 * R + eo * .03 * R]), np.array([.020, .013, .009]) * R, 7, 4).paint(R3), 'skin')
            if dew:
                put(ball((.024 * R, .024 * R, .034 * R), 10, 7).move(*(o + d * .26 * R + eo * .03 * R)).paint(AM), 'glow:#ffb040')
    return pos


HINGE = {}


def hinge(b, O, ex, parent):
    """A bone at the hinge and the axis it turns about."""
    m.bone(b, O, np.asarray(O) + unit(ex) * .12, parent)
    HINGE[b] = Vector(unit(ex))
    return b


# ---------------------------------------------------------------- the head: a mask without eyes, sepals swept back over the skull
def face_(az, el):
    p = m.skull(az, el, .040 * U)
    c = m.HC
    return c + (p - c) * [1.0, 1.05, 1.03]


F = Form(m, face_, 104, 60)
F.shell(lambda c: lo((1.36 - c.aa - .16 * np.maximum(c.el, 0)) * 9, c.z - 140.8 - .02 * c.ax ** 2), .020, lambda c: ramp([(0, '#36070f'), (.45, '#640d18'), (1, '#861a24')], (c.z - 141) / 21), GO, mat='bone', trim_r=.013, relax=2)
P = []
for x in np.linspace(-1, 1, 23):                                         # the seam of gold where a mouth would be
    P.append(face_(np.array(x * .40), np.array(-.560 - .045 * x * x)))
P = np.array(P); N_ = P - m.HC; k = np.linspace(0, 1, 23)
m.add(cord(P + N_ / np.linalg.norm(N_, axis=1, keepdims=True) * .024 * U, N_, .0125 * U * (.22 + .78 * sin(pi * k)), .8, False, None, GO), 'head')
for s_ in (1, -1):                                                       # two fine lines run down where eyes would weep
    e = np.linspace(-.12, -.44, 12); a = s_ * (.44 + .05 * np.linspace(0, 1, 12) ** 2)
    P = face_(a, e); N_ = P - m.HC
    m.add(cord(P + N_ / np.linalg.norm(N_, axis=1, keepdims=True) * .022 * U, N_, .0065 * U * sin(pi * (np.linspace(0, 1, 12) * .8 + .15)), .8, False, None, GO), 'head')
br = face_(np.array(0.), np.array(.62)); bn = unit(br - m.HC)
m.add(tone(sweep(np.array([br + bn * .02 * U + UP * .09 * U, br + bn * .04 * U, br + bn * .045 * U - UP * .07 * U, br + bn * .03 * U - UP * .15 * U]), bn, U * A(.010, .050, .052, .006), U * A(.008, .030, .034, .005), 0, 14), [(0, AM1), (.5, AM), (1, AM1)]).use('glow:#ffb040'), 'head')
m.add(torus(.075 * U, .011 * U, 26, 8).scale(.86, 1.25, 1).aim(br + bn * .016 * U - UP * .02 * U, bn, UP).paint(GO).use('metal'), 'head')
g = ball((.415 * U, .47 * U, .505 * U), 24, 14).move(*HP(0, .06, .02))
m.add(g.paint(G0).use('skin'), 'head')
KD_ = unit(A(0, .62, .80))
hairline = lambda a: .66 - .62 * (abs(a) / 2.0) ** 1.6


def dirpt(d, off):
    d = unit(d)
    p_ = face_(np.array(math.atan2(d[0], -d[1])), np.array(math.asin(np.clip(d[2], -1, 1))))
    return p_ + d * off * U


for i in range(29):                                                      # hair: long dark tendrils combed back from the brow to a high knot
    a = (i - 14) / 14 * 2.5
    e = hairline(a)
    d0 = A(math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))
    om = math.acos(np.clip(d0 @ KD_, -1, 1)); x = np.linspace(0, 1, 10)
    D_ = [(math.sin((1 - y) * om) * d0 + math.sin(y * om) * KD_) / math.sin(om) for y in x * .97]
    P = np.array([dirpt(d, .030 + .055 * math.sin(pi * y) ** .8 + .05 * y + .008 * (i % 3)) for d, y in zip(D_, x)])
    w = U * np.interp(x, [0, .06, .3, .8, 1], [.020, .043, .069, .042, .022])
    m.add(tone(sweep(P, np.array([unit(p_ - m.HC) for p_ in P]), w, w * .68, 0, 7), [(0, '#1d4a30' if i % 4 else R1), (.5, '#12301f' if i % 4 else R0), (1, '#1d4a30' if i % 4 else R1)]).use('skin'), 'head')
kn = m.HC + KD_ * .66 * U
x = np.linspace(0, 1, 44); b = x * 2 * pi * 2.6
KX, KY = A(1, 0, 0), np.cross(KD_, A(1, 0, 0))
for h_ in (0, pi):
    r = (.215 - .150 * x) * U
    P = kn + np.outer(r * cos(b + h_), KX) + np.outer(r * sin(b + h_), KY) + np.outer((x * .30 - .04) * U, KD_)
    w = .062 * U * (.45 + .55 * sin(pi * np.clip(x * 1.05 + .02, 0, 1)) ** .5)
    m.add(tone(sweep(P, KD_, w, w, 0, 7), [(0, '#12301f'), (.5, '#1d4a30'), (1, G2)] if h_ else [(0, R0), (.5, R1), (1, R1)]).use('skin'), 'head')
m.add(torus(.225 * U, .022 * U, 30, 8).aim(kn - KD_ * .06 * U, KD_).paint(GO).use('metal'), 'head')
for q in (1, -1):                                                        # long thorns hold the knot
    for k_, (sp, L) in enumerate(((.42, .82), (.95, .74))):
        d = unit(A(q * sp, .16, .80 - .25 * k_)); o = kn - d * .10 * U + KD_ * .06 * U
        x = np.linspace(0, 1, 8)
        m.add(tone(sweep(o + np.outer(x * L * U, d) + np.outer(x ** 2 * .10 * U, UP), FRONT, .024 * U * (1 - x ** 2) + .002, .024 * U * (1 - x ** 2) + .002, 0, 8), [(0, GO), (.35, IV), (1, '#ffffff')]).use('bone'), 'head')
a = np.linspace(-1.9, 1.9, 41)                                           # a thin circlet lies along the hair
P = np.array([dirpt(A(math.sin(y) * math.cos(hairline(y) - .02), -math.cos(y) * math.cos(hairline(y) - .02), math.sin(hairline(y) - .02)), .040) for y in a])
m.add(cord(P, P - m.HC, .020 * U, .9, False, None, GO), 'head')

# ---------------------------------------------------------------- the collar: the greatest trap she wears, half closed
CO, CX = HP(0, .66, .28), unit(A(0, .20, 1))
CT = math.radians(60)
for q, b in ((1, 'colL'), (-1, 'colR')):
    f0 = unit(FRONT - CX * (FRONT @ CX)); x0 = A(1, 0, 0) * q
    hinge(b, CO, CX, 'chest')
    lobe(CO, CX, f0 * cos(CT) + x0 * sin(CT), x0 * cos(CT) - f0 * sin(CT), .56, b, W=.98, D=.30, nu=26, nt=9, teeth=21, tl=.50, veins=9, lit=True, hairs=True, tr=.80, fan=.26)
m.add(sweep(np.array([CO + CX * k for k in (.55, .575, .61, .65, .71)]), FRONT, A(.006, .026, .034, .022, .003), A(.006, .026, .034, .022, .003), 0, 12).paint(AM).use('glow:#ffb040'), 'chest')
P = np.array([CO + CX * .56 * k for k in np.linspace(-1.02, 1.02, 11)])
m.add(sweep(P, A(0, 1, 0), .040 * U + .030 * U * sin(np.linspace(0, pi, 11)), .045 * U, 0, 12).paint(G1).use('skin'), 'chest')
for i in range(5):                                                       # a ruff of leaves holds it up
    a = (i - 2) / 2 * 1.15 + pi
    r_ = A(sin(a), -cos(a), 0)
    o = A(0, m.P['neck'][1], neckz) + r_ * [1.15, 1, 0] * .40 * U - UP * .16 * U
    g = petal(o, unit(UP * .8 + r_ * .75), -r_ + UP * .5, (1.00 - .22 * abs(i - 2) / 2) * U, .44 * U, -18, bud(12, .6, .5, .5), .034 * U, .24, 14, -26)
    m.add(tone(g, [(0, G0), (.5, G1), (1, G2)], R1, GO, .10, G3, .05).use('bone'), 'chest')

# ---------------------------------------------------------------- body: a bodice of long leaves, a narrow waist
m.gorget((G0, G1), 1, GO, 140.2, .92)
m.shell(lambda c: lo(c.trunk + 3, c.z - 97, 134.0 - c.z - .10 * np.maximum(c.ax - 9, 0) ** 1.3), .030, lambda c: ramp([(0, R0), (1, R1)], (c.z - 97) / 36), None, mat='bone', relax=8)
for k_, (x0, w0) in enumerate(((0, 4.2), (7.2, 3.4), (13.0, 3.2))):       # leaves that run up from the waist, wine red shows between them
    for s_ in ((1, -1) if k_ else (1,)):
        m.shell(lambda c, x0=x0 * s_, w0=w0: lo((w0 - np.abs(c.x - x0 * (.62 + .38 * smoothstep(c.z, 99, 118)))) * smoothstep(c.z, 134 - .35 * abs(x0), 120) + 1.2 * smoothstep(c.z, 118, 100) - .3, c.z - 97, c.trunk + 2, (-c.y + 5)), .082 - .012 * k_, lambda c: ramp([(0, G0), (.6, G1), (1, G2)], (c.z - 97) / 34), GO, mat='bone', trim_r=.010, relax=6)
m.shell(lambda c: lo(c.trunk + 2, c.z - 97, 131 - c.z, c.y - 3.0), .050, lambda c: ramp([(0, G0), (1, G1)], (c.z - 97) / 34), GO, mat='bone', trim_r=.010, relax=8)
p, n, w_ = m.spot(0, 124.5)
m.jewel((p + n * .095 * U, unit(n + UP * .2), w_), .075, '#d8800f', GO, 0, 1.35)
m.add(sweep(np.array([p + n * .125 * U + unit(UP - n * (UP @ n)) * q * U for q in (-.082, -.05, 0, .05, .082)]), n, U * A(.010, .046, .060, .046, .010), U * A(.006, .024, .032, .024, .006), 0, 14).paint(AM).use('glow:#ffb040'), 'chest')
m.belt(98.5, .22, .070, R1, GO, thick=.045)
f_ = m.torso(np.zeros(1), 98.5, np.array([.150 * U]))[0]
m.jewel((f_, FRONT, None), .100, '#d8800f', GO, 8, 1, 'hips')
for k_, (e_, l_) in enumerate(((.50, .058), (.30, .100))):                # leaf shoulders, two layers, scalloped
    m.shell(lambda c, e_=e_: lo((e_ + .07 * np.abs(cos(1.5 * (c.ar - .2))) - c.up) * 29, c.arm + 2.5, c.ax - 14.5), l_, lambda c: ramp([(0, G0), (.5, G1), (1, G2)], c.up * 2.2 + .15), GO, mat='bone', trim_r=.012, relax=6, lift=lambda c, k_=k_: .030 * smoothstep(c.up, .05, .30))

# ---------------------------------------------------------------- long gloves of wine-dark skin, stitched with thorns
m.shell(lambda c: lo((c.up - .34) * 29, c.arm + 1, (1.03 - c.fo) * 24), .018, lambda c: ramp([(0, R0), (.5, R1), (1, R0)], c.ar), GO, mat='skin', trim_r=.014, relax=4)
m.shell(lambda c: lo(c.hand + 1, (c.fo - .97) * 24), .012, R0, None, mat='skin', relax=1)
m.shell(lambda c: lo((c.fo - .16) * 24, (.98 - c.fo) * 24, c.arm), .040, lambda c: ramp([(0, G2), (.4, G1), (1, G0)], c.fo), GO, mat='bone', trim_r=.011, lift=lambda c: .055 * smoothstep(c.fo, .55, .16))
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    for part, t0 in ([('upper', t) for t in (.50, .66, .82)] + [('fore', t) for t in (.24, .38, .52, .66, .80)]):
        o = m.limb(part + n_, np.array([t0]), np.array([1.75 * 1.0]), np.array([(.030 if part == 'upper' else .058) * U]))[0]
        o2 = m.limb(part + n_, np.array([t0]), np.array([1.75]), np.array([.40 * U]))[0]
        d = unit(o2 - o)
        T_ = unit((m.P['wrist'] if part == 'fore' else m.P['elbow']) * [q, 1, 1] - (m.P['elbow'] if part == 'fore' else m.P['shoulder']) * [q, 1, 1])
        x = np.linspace(0, 1, 5)[:, None]
        m.add(tone(sweep(o - d * .02 * U + d * x * .125 * U - T_ * x ** 2 * .055 * U, T_, U * A(.040, .030, .019, .010, .003), U * A(.032, .025, .016, .009, .003), 0, 8), [(0, R1), (.5, GO), (1, IV)]).use('bone'), part + n_)

# ---------------------------------------------------------------- the gown
m.skirt(97.5, 4.05, .92, gap=0, pleats=13, col=(R0, R1), inside=R0, trim=GO, off=.06, deep=.075, nb=10, seg=78, line=True)
m.shoes(R0, INK, trim=None)
LEN, FL = 4.05, .92


def gown_at(a, q, off):
    r_ = A(sin(a), -cos(a), 0)
    return m.torso(np.array([a]), 97.5, np.array([.06 * U]))[0] - UP * q * LEN * U + r_ * (FL * (1 - (1 - q / 1.3) ** 1.7) * 1.06 + off) * U, r_


def sk_w(a, q):
    f = (a / (2 * pi) * 10) % 10
    j, r = int(f), f % 1
    u, u2 = smoothstep(q, .02, .40), smoothstep(q, .40, .72)
    w = {'hips': 1 - u}
    for i, h in ((j, 1 - r), ((j + 1) % 10, r)):
        w[f'sk{i}'] = u * (1 - u2) * h; w[f'sk{i}b'] = u * u2 * h
    return ('map', w, 0)


rn = np.random.default_rng(12)
for j, (n, q0, q1, W_, off, a0) in enumerate(((9, .40, .985, .86, .10, .0), (9, .19, .74, .78, .19, .5), (8, -.01, .46, .74, .27, .0))):         # pitcher leaves: narrow at the root, they swell and roll out at the lip
    for i in range(n):
        a = 2 * pi * (i + a0 + (.5 if j == 2 else 0)) / n
        fa = abs((a + pi) % (2 * pi) - pi)
        if fa < (.50, .42, .30)[j]:                                      # open in front: the wine red gown shows
            continue
        q1_ = q1 + .02 * math.sin(i * 2.1)
        t = 1 - (1 - np.linspace(0, 1, 9)) ** 1.25
        P, R_ = [], None
        for x in t:
            p_, R_ = gown_at(a, q0 + (q1_ - q0) * x, off * (.22 + .78 * smoothstep(x, 0, .4)) + .13 * sin(pi * min(x * 1.05, 1)) + .30 * max(x - .74, 0) / .26 * max(x - .74, 0) / .26)
            P.append(p_)
        P = np.array(P)
        w = W_ / 2 * U * np.interp(t, [0, .18, .55, .80, .93, 1], [.42, .62, .95, 1.0, .86, .40])
        g = sweep(P, R_, w, .020 * U, -.34, 10)
        g.col[:, :3] = ramp([(0, G0), (.55, G1), (.86, G2), (1, G2)], g.t)
        g.tint(R1, (~g.top) * 1.0); g.tint(R3, (~g.top) * smoothstep(np.abs(((g.u * 3.5 + g.t * 2) % 1) - .5), .42, .5) * .35)
        g.tint(G3, smoothstep(np.abs(g.u), .07, .03) * g.top * smoothstep(g.t, .97, .8) * .8)
        qv = q0 + (q1_ - q0) * g.t
        g.w = sk_w(a, qv); m.add(g.use('bone'))
        T_, S_, N_ = frame_along(P, R_)
        cu = -.34 * w * .5
        rim = np.vstack([P + S_ * w[:, None] + N_ * cu[:, None], (P - S_ * w[:, None] + N_ * cu[:, None])[::-1]])
        c = cord(rim, R_, .012 * U, 1, False, None, GO if j != 1 else R2, 3, 'metal' if j != 1 else 'skin')
        tq = np.concatenate([t, t[::-1]])
        c.w = sk_w(a, q0 + (q1_ - q0) * np.concatenate([np.repeat(tq, 3), [0, 0]])); m.add(c)
        for s_ in (1, -1):                                               # veins
            for k in range(2 if j == 0 else 1):
                i0 = 1 + 2 * k
                x = np.linspace(0, 1, 5)
                idx = i0 + x * 4
                Q = np.stack([np.interp(idx, np.arange(9), (P + N_ * .024 * U)[:, c_]) for c_ in range(3)], 1) + np.stack([np.interp(idx, np.arange(9), (S_ * w[:, None])[:, c_]) for c_ in range(3)], 1) * (s_ * .62 * x ** .8)[:, None] + np.outer(np.interp(idx, np.arange(9), -.34 * w) * ((.62 * x ** .8) ** 2 - .5) + .17 * np.interp(idx, np.arange(9), w) * 0, R_)
                g = sweep(Q, R_, .009 * U * (1 - .7 * x), .006 * U, 0, 3); g.w = sk_w(a, q0 + (q1_ - q0) * t[i0 + 2]); m.add(g.paint(G2).use('skin'))
        if j == 0 or i % 2:                                              # a drop of dew on the lip
            e = P[-1] + R_ * .03 * U
            g = ball((.034 * U, .034 * U, .046 * U), 10, 8).move(*(e - UP * .03 * U)).paint(AM); g.w = sk_w(a, q1_); m.add(g.use('glow:#ffb040'))

for i, (a, L, w_) in enumerate(((-1.75, .74, .34), (1.75, .74, .34), (-1.05, .92, .42), (1.05, .92, .42), (-.38, 1.10, .46), (.38, 1.10, .46))):     # a bow of leaves at the small of the back, the stems come from under it
    d = unit(A(sin(a), .55, -cos(a) * .9))
    m.add(tone(petal(A(0, .235, 1.315) + A(sin(a) * .03, 0, 0), d, A(sin(a) * .3, 1, .55), L * U, w_ * U, 30, bud(9, .7, .5, .5), .030 * U, -.28, 12, 40), [(0, G0), (.6, G1), (1, G2)], R1, GO, .10, G3, .05).use('bone'), 'hips')
g = ball((.052, .042, .052), 14, 9).move(0, .300, 1.31)
m.add(g.paint(AM).use('glow:#ffb040'), 'hips')
m.add(torus(.054, .010, 24, 7).aim(A(0, .308, 1.31), A(0, 1, .1)).paint(GO).use('metal'), 'hips')

# ---------------------------------------------------------------- the train of roots
m.bone('train', (0, .10, .05), (0, .60, .05), 'root')
for i, (a, L) in enumerate(((-1.10, .80), (-.72, .98), (-.40, .92), (-.13, 1.10), (.16, .98), (.45, 1.08), (.78, .88), (1.14, .82))):
    t = np.linspace(0, 1, 16)
    d = A(sin(a), cos(a), 0); s_ = A(cos(a), -sin(a), 0)
    P = d * .18 + np.outer(t * L, d) + np.outer(.13 * sin(t * 6.5 + i * 1.7) * t, s_) + np.outer(.055 + .16 * (1 - t) ** 3 + .045 * np.abs(sin(t * 7 + i)) * (1 - t), UP)
    r = .052 * (1 - t) ** .8 + .007
    g = sweep(P, UP, r, r * .85, 0, 7)
    m.add(tone(g, [(0, G0), (.4, '#2c3a22'), (1, '#6b4a2e')]).use('skin'), 'train')
    for k in (5, 9):
        x = np.linspace(0, 1, 8)
        e = unit(d + s_ * (1 if (i + k) % 2 else -1) * .9)
        Q = P[k] + np.outer(x * .24 * L, e) + np.outer(.03 * sin(x * 5) - .8 * r[k] * x, UP); Q[:, 2] = np.maximum(Q[:, 2], .012)
        m.add(tone(sweep(Q, UP, r[k] * .6 * (1 - x) + .004, r[k] * .5 * (1 - x) + .004, 0, 7), [(0, '#2c3a22'), (1, '#7d5a38')]).use('skin'), 'train')

# ---------------------------------------------------------------- the two hounds
HD = {}
for q, n_ in ((1, 'L'), (-1, 'R')):
    C = np.array([(.05, .00, 1.22), (.34, .50, 1.26), (.72, .72, 1.52), (.98, .62, 1.94), (1.02, .34, 2.22), (.98, .08, 2.22)] if q > 0 else [(-.05, .00, 1.14), (-.36, .50, 1.14), (-.78, .74, 1.34), (-1.02, .48, 1.50), (-.98, .10, 1.42), (-.86, -.12, 1.20)])
    C = spline(C, 6)
    d_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); d_ /= d_[-1]
    at = lambda s: np.stack([np.interp(s, d_, C[:, k]) for k in range(3)], -1)
    ch = m.chain('hd' + n_, [at(x) for x in np.linspace(0, 1, 6)], 'hips')
    hb = 'hh' + n_; f0 = unit(A(-.10 * q, -1, -.12)); m.bone(hb, C[-1], C[-1] + f0 * .15, ch[-1])
    s_ = np.linspace(0, 1, 24); P = at(s_)
    r = .046 - .020 * s_ + .014 * np.exp(-((s_ - 1) / .08) ** 2)
    g = sweep(P, A(1, 0, 0), r, r, 0, 12)
    f = g.t * 5
    w = {b: np.clip(1 - np.abs(f - i), 0, 1) for i, b in enumerate(ch + [hb])}
    g.w = ('map', w, 0)
    m.add(tone(g, [(0, G0), (.5, G1), (1, G2)]).use('skin'))
    for i, x in enumerate((.22, .40, .58, .76)):                         # small leaves on the stem
        o = at(x); T_ = unit(at(x + .02) - at(x - .02)); dr = unit(np.cross(T_, A(0, 1, .3)) * (1 if i % 2 else -1) + A(0, .3, 0))
        g = tone(petal(o, unit(dr + T_ * .7), unit(T_ - dr * .4), .20, .080, 20, bud(9, .85, .4, .42), .010, -.25, 10, 24), [(0, G0), (.6, G1), (1, G2)], R1, None, .1, G3, .06).use('bone')
        i_ = min(int(x * 5), 4); g.w = ('map', {ch[i_]: 1 - (x * 5 - i_), (ch + [hb])[i_ + 1]: x * 5 - i_}, 0); m.add(g)
    H_ = P[-1]; f0 = unit(A(-.10 * q, -1, -.12)); hx = A(1, 0, 0); hx = unit(hx - f0 * (hx @ f0)); hu = np.cross(hx, f0); hu = hu if hu[2] > 0 else -hu
    HO = H_ + f0 * .03
    for s2, b in ((1, 'ju' + n_), (-1, 'jd' + n_)):
        th = math.radians(34)
        hinge(b, HO, hx, hb)
        lobe(HO, hx, f0 * cos(th) + hu * s2 * sin(th), hu * s2 * cos(th) - f0 * sin(th), .200, b, W=1.12, D=.40, nu=14, nt=6, teeth=11, tl=.50, veins=5, hairs=s2 < 0, tr=1.25)
    for i in range(5):                                                   # a little ruff where the head begins
        b = 2 * pi * i / 5 + .3
        dr = hx * cos(b) + hu * sin(b)
        m.add(tone(petal(H_ - f0 * .02, unit(dr - f0 * .55), unit(f0 + dr * .5), .15, .075, -30, bud(8, .8, .5, .45), .010, .2, 8, 20), [(0, G1), (1, G2)], R1).use('bone'), hb)
    HD[n_] = (ch, hb, f0)


def slim(g, keep):
    w = g.w
    if w[0] == 'map':
        side = sum((np.asarray(x) * (1 if b.endswith('.L') else -1) for b, x in w[1].items() if b[-2:] in ('.L', '.R')), np.zeros(len(g.v)))
        g.p0 = g.v + np.outer(side, [2.0, 0, 0]); old = g.p0.copy()
    g.decimate(int(sum(len(f) - 2 for f in g.f) * keep))
    if w[0] == 'map':
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        ix, iw = [], []
        for v in g.p0:
            n = kd.find_n(v, 4)
            ix.append([x[1] for x in n]); iw.append([1 / (x[2] ** 2 + 1e-8) for x in n])
        ix, iw = np.array(ix), np.array(iw); iw /= iw.sum(1, keepdims=True)
        g.w = ('map', {b: (np.asarray(x)[ix] * iw).sum(1) for b, x in w[1].items()}, 0)
        g.p0 = g.v.copy()


_dress = m._dress


def dress():
    if not m._wear:
        return _dress()
    k0 = len(m.parts)
    _dress()
    for f in m._forms:
        f._dress()
    for g in m.parts[k0:]:
        n = sum(len(f) - 2 for f in g.f)
        if n > 900 and g.mat in ('skin', 'cloth', 'bone'):
            slim(g, .27 if n > 3500 else .385)
    for g in m.parts[:k0]:
        n = sum(len(f) - 2 for f in g.f); b = list(g.w[1])[0]
        if b.startswith('shin') and n > 2000:
            slim(g, .22)
        elif n == 864 and (b in ('hips', 'chest')):                      # settings of the stones
            slim(g, .34)


m._dress = dress


# ---------------------------------------------------------------- the living parts: a few numbers a frame
VS = dict(col=0.0, jL=0.0, jR=0.0, yL=0.0, yR=0.0, pL=0.0, pR=0.0, roots=1.0)
LIVE = []


def garden(tr, L, loop=False):
    tab = {}
    for k, b in VS.items():
        ks = dict(tr.get(k, {})); ks.setdefault(0, b); ks.setdefault(L, b)
        x = sorted(ks); tab[k] = pchip(x, [ks[i] for i in x], np.arange(L + 1))

    def live(a, f):
        p = {k: float(v[f]) for k, v in tab.items()}
        w = 2 * pi * f / L
        if loop:
            p['col'] += 5 * math.sin(w); p['jL'] += 5 * math.sin(2 * w); p['jR'] += 5 * math.sin(2 * w + 2)
        for b, s_ in (('colL', -1), ('colR', 1)):                        # col > 0: the collar opens
            a._set(b, Quaternion(HINGE[b], math.radians(-s_ * p['col'])))
        for n_ in ('L', 'R'):
            q = 1 if n_ == 'L' else -1
            ch, hb, f0 = HD[n_]
            for b in ch:
                y_ = .1 * f if not loop else 2 * w
                i = ch.index(b)
                a._set(b, quat((1.5 * math.sin(y_ - .7 * i + q), 0, 1.7 * math.sin((w if loop else .06 * f) - .6 * i + 2 * q))))
            a.turn(hb, quat((p['p' + n_], 0, 0)) @ Quaternion((0, 0, 1), math.radians(p['y' + n_])))                # the head looks where it wants
            for b, s2 in (('ju' + n_, 1), ('jd' + n_, -1)):
                a._set(b, Quaternion(HINGE[b], math.radians(-s2 * p['j' + n_])))
        a._set('train', None, None, (max(p['roots'], .001),) * 3)
        for b in ['fx_maw'] + [f'fx_s{i}' for i in range(7)]:           # what is not in use waits in her breast
            a.put(b, a.at('chest', (0, .02, 1.95)), None, _hk.HIDDEN)
        for fn in LIVE:
            fn(a, f, p)
    return live


def ready(b=0.0):
    p = m.stand(1, -10, .9, 6, .5)
    p['head'] = (2 + b, -5, p['head'][2]); p['chest'] = (p['chest'][0] - 3 - 1.5 * b, *p['chest'][1:])
    m.place(p, 'arm.L', A(.40, -.48, 1.52 + .015 * b), (.9, .3, -.6)); p['hand.L'] = (-26, 10, 30)
    m.place(p, 'arm.R', A(-.74, -.36, 1.36 + .01 * b), (-.8, .8, -.1)); p['hand.R'] = (-30, 10, -10)
    return p


READY = ready()
m.stance(READY)
# ================================================================ effects
def fxb(n, p, d=UP, L=.4, parent=None):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, parent)


def rgba(g, c, al):
    g.col = np.concatenate([np.broadcast_to(np.atleast_2d(c), (len(g.v), 3)), np.broadcast_to(np.asarray(al, float), (len(g.v),))[:, None]], 1)
    return g.use('fx')


V3 = lambda v: np.array([v[0], v[1], v[2]], float)
bez = lambda B, t: ((1 - t) ** 3 * B[0] + 3 * (1 - t) ** 2 * t * B[1] + 3 * (1 - t) * t * t * B[2] + t ** 3 * B[3])
dbez = lambda B, t: 3 * ((1 - t) ** 2 * (B[1] - B[0]) + 2 * (1 - t) * t * (B[2] - B[1]) + t * t * (B[3] - B[2]))

# the third trap, the greatest; it is built with its jaws half open, straight ahead
MO, MR, MT = A(0, -.45, 1.6), .66, math.radians(34)
fxb('fx_maw', MO, FRONT, .3); fxb('fx_mc', MO, FRONT, .3, 'fx_maw')
TL = {}
for s2, b in ((1, 'fx_mu'), (-1, 'fx_md')):
    hinge(b, MO, A(1, 0, 0), 'fx_maw')
    eo_, en_ = FRONT * cos(MT) + UP * s2 * sin(MT), UP * s2 * cos(MT) - FRONT * sin(MT)
    TL[s2] = (b, eo_, en_, lobe(MO, A(1, 0, 0), FRONT * cos(MT) + UP * s2 * sin(MT), UP * s2 * cos(MT) - FRONT * sin(MT), MR, b, W=1.10, D=.40, nu=22, nt=8, teeth=15, tl=.52, veins=7, lit=True, hairs=True, tr=1.1, fan=0))
for i in range(6):
    b = 2 * pi * i / 6 + .2
    dr = A(cos(b), 0, sin(b))
    m.add(tone(petal(MO - FRONT * .16, unit(dr - FRONT * .9), unit(FRONT + dr * .5), .42, .22, -30, bud(8, .8, .5, .45), .022, .2, 10, 20), [(0, G1), (1, G2)], R1).use('bone'), 'fx_mc')
NS, SL = 7, .22                                                           # its stem: seven links, bent and stretched along a curve
x = np.linspace(0, 1, 29)
g = sweep(np.array([MO + UP * 0 - FRONT * (NS * SL * (1 - y)) for y in x]), UP, .075 - .015 * x, .075 - .015 * x, 0, 10)
f = g.t * NS; w = {}
for i in range(NS):
    b = fxb(f'fx_s{i}', MO - FRONT * (NS - i) * SL, FRONT, SL)
    w[b] = (smoothstep(f, i - .35, i + .35) if i else 1.0) * (1 - (smoothstep(f, i + .65, i + 1.35) if i < NS - 1 else 0))
g.w = ('map', w, 0)
m.add(tone(g, [(0, G0), (.5, G1), (1, G2)]).use('skin'))

# two small traps, for her rising
for n_, q in (('a', 1), ('b', -1)):
    O_ = A(q * .30, 0, 0)
    fxb('fx_v' + n_, O_, UP, .3)
    for s2, b in ((1, 'fx_v%sl' % n_), (-1, 'fx_v%sr' % n_)):
        hinge(b, O_ + UP * .72 + A(0, .28, 0), UP, 'fx_v' + n_)
        lobe(O_ + UP * .72 + A(0, .28, 0), UP, FRONT * cos(.10) + A(s2, 0, 0) * sin(.10), A(s2, 0, 0) * cos(.10) - FRONT * sin(.10), .60, b, W=1.0, D=.42, nu=14, nt=6, teeth=9, tl=.42, veins=5, hairs=False, tr=1.4)
    x = np.linspace(0, 1, 7)
    m.add(tone(sweep(O_ + np.stack([0 * x, .12 + .16 * x, .20 * x], 1), FRONT, .09 - .03 * x, .09 - .03 * x, 0, 10), [(0, G0), (1, G1)]).use('skin'), 'fx_v' + n_)

# the pitcher: six great leaves that close to a bell round her
PZ = np.linspace(0, 1, 13)
PR = np.interp(PZ, [0, .10, .30, .50, .72, .88, .96, 1], [1.06, 1.16, 1.33, 1.38, 1.20, 1.14, 1.26, 1.46])
PH_ = 3.12 * PZ
NP = 6
for i in range(NP):
    a0 = 2 * pi * (i + .5) / NP
    r0 = A(sin(a0), -cos(a0), 0)
    tn = A(cos(a0), sin(a0), 0)
    b = 'fx_p%d' % i
    O_ = r0 * 1.02 + UP * .02
    m.bone(b, O_, O_ + UP * .4, None); HINGE[b] = Vector(tn)
    cu = np.linspace(-1, 1, 9)
    hw = pi / NP * 1.045
    dr_ = .022 * (i % 2)

    def wall(c, k, off):                                                 # c: -1..1 across, k: index along the height (may be broken)
        c, k = np.broadcast_arrays(np.asarray(c, float), np.asarray(k, float))
        r = np.interp(k, np.arange(13), PR) + off + dr_ + .05 * (1 - np.abs(c) ** 4)
        up_ = np.clip((k - 9) / 3, 0, 1) ** 1.5
        z = np.interp(k, np.arange(13), PH_) - .16 * up_ + .50 * up_ * (1 - np.abs(c) ** 1.5)
        r = r + .16 * up_ * (1 - np.abs(c) ** 1.5)
        return np.stack([r * sin(a0 + c * hw), -r * cos(a0 + c * hw), z], -1)
    F_ = [(k * 9 + j, k * 9 + j + 1, (k + 1) * 9 + j + 1, (k + 1) * 9 + j) for k in range(12) for j in range(8)]
    kk, cc = np.meshgrid(np.arange(13), cu, indexing='ij'); kk, cc = kk.ravel(), cc.ravel()
    for s_ in (1, -1):
        g = Geo(wall(cc, kk, .012 * s_), F_, sharp=180)
        if (g.normals() @ r0).mean() * s_ < 0:
            g.f = [q[::-1] for q in g.f]
        g.col[:, :3] = ramp([(0, G0), (.35, G1), (.68, G2), (.86, R1), (1, R2)] if s_ > 0 else [(0, R0), (.7, R1), (1, R2)], kk / 12)
        m.add(g.use('skin'), b)
    kx = np.linspace(0, 12, 22)
    for c_ in (-1, 1):
        if c_ > 0:
            m.add(cord(wall(c_, kx, .012), r0, .030, .8, False, None, GO, 6), b)
    m.add(cord(wall(np.linspace(-1, 1, 11), 12.0, 0), r0, .062, 1, False, None, R2, 9, 'skin'), b)        # the rolled lip
    for c_ in (-.55, 0, .55):                                            # wine veins climb and fork
        kz = np.linspace(.8, 11.7, 10)
        P = wall(c_ * (.60 + .40 * kz / 12), kz, .022)
        m.add(sweep(P, r0, .026 * (1.15 - kz / 14), .008, 0, 4).paint(R1).use('skin'), b)
        for q in (1, -1):
            for k0 in (4.2, 7.2):
                x = np.linspace(0, 1, 5); kz = k0 + 3.4 * x
                P = wall(c_ * (.60 + .40 * kz / 12) + q * .22 * x ** .75, kz, .021)
                m.add(sweep(P, r0, .014 * (1.2 - x), .005, 0, 3).paint(R1).use('skin'), b)

LZ = 3.02
fxb('fx_lid', (0, 0, LZ))                                                # its lid is light
nn = 48; a = np.linspace(0, 2 * pi, nn, endpoint=False)
rr = [0, .13, .42, .88, 1.30]; hh = [1.15, .78, .46, .22, 0]; al = [.72, .50, .40, .62, .95]; cl = [L0, L1, L2, L1, L0]
g = Geo(np.vstack([np.stack([r * cos(a), r * sin(a), np.full(nn, LZ + h)], 1) for r, h in zip(rr, hh)]), [(k * nn + j, k * nn + (j + 1) % nn, (k + 1) * nn + (j + 1) % nn, (k + 1) * nn + j) for k in range(4) for j in range(nn)], sharp=180)
m.add(rgba(g, np.repeat([rgb(c) for c in cl], nn, 0), np.repeat(al, nn)), 'fx_lid')
for i in range(12):                                                      # veins of the lid
    y = 2 * pi * i / 12; d = A(cos(y), sin(y), 0)
    x = np.linspace(0, 1, 7)
    P = np.outer(.03 + 1.27 * x, d) + np.outer(LZ + .025 + np.interp(.03 + 1.27 * x, rr, hh), UP)
    m.add(rgba(sweep(P, UP, .016 * (1.2 - x), .006, 0, 4), rgb(L0), .95), 'fx_lid')
for i in range(3):                                                       # the blow rings on the bell
    fxb('fx_r%d' % i, (0, 0, .95 + .75 * i))
    m.add(disc_ring(1.62, .20, 56, L0, L2, .95, 0).move(0, 0, .95 + .75 * i), 'fx_r%d' % i)
    m.add(disc_ring(1.70, .08, 56, L1, L1, 0, .6).move(0, 0, .95 + .75 * i), 'fx_r%d' % i)
fxb('fx_hitr', (0, -1.62, 1.45), FRONT)
m.add(disc_ring(.72, .14, 56, L0, L2, 1, 0).aim(A(0, -1.62, 1.45), unit(A(.15, -1, .1)), UP), 'fx_hitr')
fxb('fx_floor', (0, 0, .02))
m.add(disc_ring(1.95, 1.90, 64, L2, L1, 0, .60).move(0, 0, .02), 'fx_floor')

# the bite: teeth of light, and rings where it closes
REACH, HZ = 5.95, 1.50
HP_ = A(0, -REACH, HZ)
for s2, b in ((1, 'fx_tu'), (-1, 'fx_td')):                              # they grow out of the real ones and cross when the jaws meet
    pr, eo_, en_, ps = TL[s2]
    fxb(b, MO, FRONT, .4, pr)
    for i in range(13):
        u = -.90 + 1.80 * i / 12
        o = ps(np.array(u), 1.0); d = unit(eo_ * (1 - .45 * u * u) + A(u * .80, 0, 0))
        x = np.linspace(0, 1, 9); L = 1.15 * MR * (.75 + .25 * cos(u * 1.5)) * (1 if i % 2 else .84)
        P = o + np.outer(x * L, d) - np.outer(.50 * L * x ** 2, en_)
        for k, (c, al) in enumerate(((L0, 1.0),)):
            w = MR * (.042 + .034 * k) * (1 - x ** 1.7) * np.minimum(1, .4 + 4 * x) + .001
            m.add(rgba(sweep(P, en_, w, w, 0, 5), rgb('#ffe7a6' if i % 2 else L0), al), b)
fxb('fx_bite', HP_, FRONT)
m.add(disc_ring(1.10, .22, 72, L0, L2, 1, 0).aim(HP_, UP), 'fx_bite')
m.add(disc_ring(1.20, .10, 72, L1, L1, 0, .6).aim(HP_, UP), 'fx_bite')
fxb('fx_flash', HP_ - FRONT * -.25, FRONT)
m.add(star(1.5, 8, .16, '#ffffff', L1, 1.0).aim(HP_ + FRONT * .5, FRONT, UP).use('fx'), 'fx_flash')
rn = np.random.default_rng(5)
DROPS = []
for i in range(10):                                                      # dew thrown out by the bite, drawn out to threads
    y = 2 * pi * (i + .3 * rn.random()) / 10; d = unit(A(cos(y), .25, sin(y) * .8 + .25))
    b = fxb('fx_d%d' % i, HP_, d); DROPS.append((b, d))
    x = np.linspace(0, 1, 8)
    P = HP_ + np.outer(.30 + .42 * x, d)
    m.add(rgba(sweep(P, FRONT, .034 * sin(pi * x ** 1.8) + .002, .034 * sin(pi * x ** 1.8) + .002, 0, 6), rgb(L0 if i % 2 else L1), .95), b)
for n_, q in (('L', 1), ('R', -1)):                                      # the way each hound went
    c = A(q * .95, -5.55, 1.45)
    b = fxb('fx_c' + n_, c)
    for j, (R_, wd, cs, al) in enumerate(((.95, .24, (L0, L1, L2), .85), (.97, .04, (L0, L0, L1), 1.0))):
        g = crescent(R_, -62, 62, wd, cs, 36, al); g.v = g.v * [1, -1, 1]
        m.add(g.aim(c - FRONT * .9 + UP * .02 * j, unit(A(q * .9, 0, .55)), FRONT).use('fx'), b)


REST = {n_: [V3(m.bones[b][0]) for b in HD[n_][0]] + [V3(m.bones['hh' + n_][0])] for n_ in 'LR'}


def lead(a, n_, B, k, aim=FRONT):
    """Blend the stem of a hound towards the curve B; its head looks along aim."""
    ch, hb, f0 = HD[n_]
    if k <= 0:
        return
    k = float(k)
    cur = [(V3(a.at(b, a.h[b])), a.d(b).to_quaternion()) for b in ch + [hb]]
    t = np.linspace(0, 1, 6)
    for i, b in enumerate(ch + [hb]):
        d0 = Vector(unit(REST[n_][i + 1] - REST[n_][i])) if i < 5 else Vector(f0)
        d1 = Vector(unit(bez(B, min(t[i] + .1, 1)) - bez(B, t[i] + .1 - .1))) if i < 5 else Vector(unit(aim))
        W = d0.rotation_difference(d1)
        a.put(b, cur[i][0] * (1 - k) + bez(B, t[i]) * k, cur[i][1].slerp(W, k))


def stem(a, B, r):
    """Lay the seven links along the curve, from her collar to the trap."""
    t = np.linspace(0, 1, NS + 1)
    P = [bez(B, y) for y in t]
    for i in range(NS):
        v = P[i + 1] - P[i]; L = max(np.linalg.norm(v), 1e-4)
        q = Vector(FRONT).rotation_difference(Vector(v / L))
        a.put(f'fx_s{i}', P[i], q, (r, max(L / SL, 1e-3), r))


ptab = lambda d, L: (lambda x: pchip(x, [d[i] for i in x], np.arange(L + 1)))(sorted(d))
keep = lambda d, L: {**{0: d[min(d)], L: d[max(d)]}, **d}
K = {}

m.play('idle', 96, {0: READY, 48: ready(1.0)}, None, garden(dict(yL={20: 22, 40: 22, 62: -14, 80: 0}, yR={14: 0, 34: -7, 56: -7, 78: 5}, pL={20: 8, 62: -6}, pR={34: 4, 78: -2}, jL={50: 0, 54: 16, 60: 0}, jR={26: 0, 30: 14, 36: 0}), 96, True), loop=True, step=3)

# ---------------------------------------------------------------- attack
ATT, HIT = 80, 43
T_L = {k: ptab(keep(v, ATT), ATT) for k, v in dict(
    kL={5: 0, 11: .85, 15: 1, 22: 1, 34: 0}, kR={11: 0, 18: .85, 23: 1, 29: 1, 41: 0},
    eL={8: 0, 15: 1, 20: 1, 31: 0}, eR={15: 0, 23: 1, 27: 1, 38: 0},
    rise={22: 0, 33: 1}, shoot={35: 0, HIT: 1, 53: 1, 68: 0}, size={21: .001, 24: .25, 33: 1.0, HIT: 1.28, 53: 1.22, 66: .5, 71: .001},
    jaw={22: -30, 27: -24, 34: 18, HIT - 2: 34, HIT + 1: -31, 47: -27, 50: -31, 71: -31}).items()}


def strike(a, f, p):
    v = {k: float(x[f]) for k, x in T_L.items()}
    for n_, q in (('L', 1), ('R', -1)):
        e = v['e' + n_]
        base = V3(a.at(HD[n_][0][0], a.h[HD[n_][0][0]]))
        head = (1 - e) * A(q * 1.05, .10, 2.15) + e * A(q * .95, -5.05, 1.55) + UP * .5 * math.sin(pi * e)
        aim = unit(A(-q * .16 * e, -1, -.10))
        lead(a, n_, [base, base + A(q * .9, .5 * (1 - e) - .4 * e, .5), head - aim * (.7 + 1.0 * e) + UP * .15 + A(q * .5 * e, 0, 0), head], v['k' + n_], aim)
    if v['size'] < .01:
        return
    s = v['shoot']; r_ = v['rise'] if f < HIT else 1 - smoothstep(np.array(float(f)), 62, 71)
    base = V3(a.at('chest', CO)) + A(0, .02, -.10)
    top = base + A(0, .02, .15) + (A(0, .10, 2.95) + A(0, 0, .22) * (f < HIT) - base) * r_
    end = A(0, -REACH + .55, HZ)
    head = top * (1 - s) + end * s + UP * .35 * math.sin(pi * s)
    if HIT + 1 < f < 53:
        head = head + A(.07 * math.sin((f - HIT) * 1.9), .05 * math.sin((f - HIT) * 1.3), .05 * math.sin((f - HIT) * 2.3))
    aim = unit(A(0, -1, -.12 - .25 * r_ * (1 - s)))
    D = np.linalg.norm(head - base)
    stem(a, [base, base + UP * (.25 + .85 * r_), head - aim * (.35 + .42 * D * s) + UP * .25 * s, head - aim * .10 * v['size']], max(.35, min(v['size'], 1.1)))
    a.put('fx_maw', head, Vector(FRONT).rotation_difference(Vector(aim)), v['size'])
    a._set('fx_mc', None, None, 1.0)
    for b, s2 in (('fx_mu', 1), ('fx_md', -1)):
        a._set(b, Quaternion(HINGE[b], math.radians(-s2 * v['jaw'])), None, 1.0)


def pose(tw, bend, crouch, y, armL, armR, hl=(-26, 10, 30), hr=(-30, 10, -10), head=0):
    p = m.stand(1, -10, crouch, 6, .5)
    p['hips'] = dict(p['hips'], loc=tuple(np.array(p['hips'].get('loc', (0, 0, 0))) + A(0, y, 0))) if isinstance(p['hips'], dict) else p['hips']
    p['chest'] = (p['chest'][0] + bend, p['chest'][1], p['chest'][2] + tw); p['head'] = (p['head'][0] - bend * .6 + head, -3, -tw * .6)
    m.place(p, 'arm.L', A(*armL), (.95, .2, -.4)); p['hand.L'] = hl
    m.place(p, 'arm.R', A(*armR), (-.95, .3, -.4)); p['hand.R'] = hr
    return p


BACK = pose(0, -6, .9, .05, (.52, -.34, 1.70), (-.52, -.34, 1.70))
CALL_L = pose(-16, 4, .92, -.04, (.42, -.70, 1.72), (-.56, -.20, 1.45))
CALL_R = pose(16, 4, .92, -.04, (.56, -.20, 1.45), (-.42, -.70, 1.72))
WIDE = pose(0, -9, .88, .08, (.74, -.28, 2.02), (-.74, -.28, 2.02), (10, 0, 30), (10, 0, -30))
BITE = pose(0, 9, .90, -.12, (.10, -.78, 1.64), (-.10, -.76, 1.50), (-10, 0, 80), (-10, 0, -80))
show(K, 'fx_cL', (12, (.5, .5, .5)), (15, 1.0), (19, 1.06), (22, 0))
show(K, 'fx_cR', (20, (.5, .5, .5)), (23, 1.0), (27, 1.06), (30, 0))
for b in ('fx_tu', 'fx_td'):
    show(K, b, (HIT - 7, .4), (HIT - 3, .9), (HIT, 1.0), (HIT + 8, 1.0), (HIT + 12, 0))
show(K, 'fx_bite', (HIT, .5), (HIT + 5, 1.5), (HIT + 9, 1.9), (HIT + 12, 0))
show(K, 'fx_flash', (HIT - 1, .3), (HIT + 1, 1.1), (HIT + 5, .8), (HIT + 8, 0))
for i, (b, d) in enumerate(DROPS):
    v = d * (1.3 + .2 * (i % 3))
    show(K, b, (HIT, .4, (0, 0, 0)), (HIT + 6, 1.1, tuple(v * .8)), (HIT + 11 + i % 3, .7, tuple(v - UP * .25)), (HIT + 16 + i % 3, 0, tuple(v - UP * .6)))
LIVE[:] = [strike]
m.play('attack', ATT, {7: BACK, 14: CALL_L, 23: CALL_R, 34: WIDE, HIT: BITE, 52: BITE, 65: BACK}, K,
       garden(dict(col={14: 0, 22: 6, 33: 42, 60: 40, 72: 0}, jL={7: 0, 12: 24, 15: -31, 21: -31, 30: 0}, jR={15: 0, 20: 24, 23: -31, 28: -31, 37: 0}), ATT), hit=HIT)

# ---------------------------------------------------------------- defend
DEF, GA, GB, BLOW = 70, 15, 46, 30
OPEN = ptab({0: 1.0, 5: 1.0, GA: 0, GB: 0, 60: 1.0, DEF: 1.0}, DEF)
GROW = ptab({0: 0.001, 2: 0.001, 8: 1.0, 54: 1.0, 64: 0.001, DEF: .001}, DEF)


def bell(a, f, p):
    for n_, q in (('L', 1), ('R', -1)):
        k = float(smoothstep(np.array(float(f)), 3, 13) * (1 - smoothstep(np.array(float(f)), 57, 69)))
        base = V3(a.at(HD[n_][0][0], a.h[HD[n_][0][0]]))
        lead(a, n_, [base, base + A(q * .55, .35, .2), A(q * .80, .50, 1.45), A(q * .72, .12, 1.75)], k, unit(A(-q * .1, -1, -.1)))
    ring_ = 0 if f < BLOW else math.exp(-(f - BLOW) / 5) * math.cos((f - BLOW) * 1.5)
    for i in range(NP):
        b = f'fx_p{i}'; j = max(f - (i % 3), 0) if f < 30 else min(f + (i % 3), DEF)
        o = float(OPEN[j]); g = float(GROW[j])
        if g < .002:
            continue
        a._set(b, Quaternion(HINGE[b], math.radians(-88 * o + (1.8 if i % 2 else -1.8) * ring_ * (o < .01))), None, (g * (1 + .035 * ring_), g * (1 + .012 * ring_), g * (1 + .035 * ring_)))


SHUT = pose(0, 6, .88, 0, (.16, -.46, 1.50), (-.16, -.44, 1.40), (-10, 0, 70), (-10, 0, -70), 8)
SHOCK = pose(0, 12, .84, .06, (.16, -.42, 1.46), (-.16, -.40, 1.36), (-10, 0, 70), (-10, 0, -70), 10)
K = {}
show(K, 'fx_lid', (GA - 3, .2, (0, 0, .7)), (GA + 1, 1.0, (0, 0, 0)), (BLOW - 1, 1.0), (BLOW + 1, (1.10, 1.5, 1.10), (0, 0, .05)), (BLOW + 6, 1.0), (GB, 1.0), (GB + 6, 0, (0, 0, .5)))
show(K, 'fx_floor', (GA - 6, .3), (GA + 1, 1.0), (BLOW, 1.0), (BLOW + 3, 1.18), (BLOW + 9, 1.0), (GB, 1.0), (GB + 8, 0))
for i in range(3):
    show(K, f'fx_r{i}', (BLOW + 2 * abs(i - 1), .99), (BLOW + 5 + 2 * abs(i - 1), 1.22), (BLOW + 10 + 2 * abs(i - 1), 1.42), (BLOW + 13 + 2 * abs(i - 1), 0))
show(K, 'fx_hitr', (BLOW - 1, .3), (BLOW + 3, 1.2), (BLOW + 7, 1.7), (BLOW + 9, 0))
LIVE[:] = [bell]
m.play('defend', DEF, {12: SHUT, BLOW - 1: SHUT, BLOW + 2: SHOCK, BLOW + 9: SHUT, GB: SHUT}, K, garden(dict(roots={3: 1, 10: .001, 50: .001, 63: 1}, col={3: 0, 12: -26, GB: -26, 60: 0}, jL={3: 0, 12: -28, GB + 4: -28, 62: 0}, jR={3: 0, 12: -28, GB + 4: -28, 62: 0}), DEF), guard=(GA, GB))

# ---------------------------------------------------------------- summon: three closed traps rise and open; she stands in the middle one
SUM = 66
S_ = {k: ptab(keep(v, SUM), SUM) for k, v in dict(ga={2: .001, 12: 1.06, 15: 1, 46: 1, 58: .001}, gb={5: .001, 15: 1.06, 18: 1, 46: 1, 58: .001}, oa={14: 0, 22: 70, 46: 78, 55: 20}, ob={19: 0, 27: 70, 46: 78, 55: 20},
      g={7: .001, 19: 1.03, 22: 1.0, 40: 1.0, 56: .40}, o={24: -32, 27: -34, 38: 26, 48: 22, 56: 26}, home={38: 0, 56: 1}).items()}


def rising(a, f, p):
    v = {k: float(x[f]) for k, x in S_.items()}
    for n_ in 'ab':
        if v['g' + n_] > .002:
            a.put('fx_v' + n_, (2.2 if n_ == 'a' else -2.2, -.35, 0), Quaternion((0, 0, 1), math.radians(-14 if n_ == 'a' else 14)), 1.2 * v['g' + n_])
            for b, s2 in ((f'fx_v{n_}l', 1), (f'fx_v{n_}r', -1)):
                a._set(b, Quaternion(HINGE[b], math.radians(s2 * v['o' + n_])), None, 1.0)
    if v['g'] > .002 and f < 57:
        h = v['home']; S0 = 1.70 / MR
        co = V3(a.at('chest', CO))
        pos = A(0, .92, 1.24) * v['g'] * (1 - h) + (co + A(0, .10, 0)) * h
        W = Quaternion((0, 1, 0), math.radians(90))
        s = S0 * v['g'] * (1 - h) + 1.0 * h
        fat = 1.55 * (1 - h) + h
        a.put('fx_maw', pos, W, s)
        B = a.basis('fx_maw')
        up_ = [abs(B.col[i][2]) for i in range(3)]; ax = int(np.argmax(up_))
        sc = [s, s, s]; sc[ax] *= fat * (1 - .35 * float(smoothstep(np.array(v['o']), -30, 30)))
        a.put('fx_maw', pos, W, tuple(sc))
        for b, s2 in (('fx_mu', 1), ('fx_md', -1)):
            a._set(b, Quaternion(HINGE[b], math.radians(-s2 * v['o'])), None, 1.0)
    for n_, q in (('L', 1), ('R', -1)):
        k = 0 if f < 21 else 1 - float(smoothstep(np.array(float(f)), 34 + (4 if q < 0 else 0), 56 + (4 if q < 0 else 0)))
        base = V3(a.at(HD[n_][0][0], a.h[HD[n_][0][0]]))
        lead(a, n_, [base, base + A(q * .30, .25, .1), A(q * .55, .45, 1.45), A(q * .48, .22, 1.70)], k, unit(A(0, -1, -.1)))


hid = lambda p: (p.__setitem__('hips', dict(p['hips'], scale=.001) if isinstance(p['hips'], dict) else dict(rot=p['hips'], scale=.001)), p)[1]
SLEEP = lambda: pose(0, 8, .84, 0, (.14, -.38, 1.50), (-.14, -.36, 1.38), (-10, 0, 70), (-10, 0, -70), 14)
WAKE = pose(0, -4, .94, 0, (.62, -.34, 1.42), (-.62, -.34, 1.42), (-10, 10, 20), (-10, 10, -20), -4)
K = {}
show(K, 'fx_floor', (20, .3), (30, 1.1), (40, 1.0), (50, 0))
LIVE[:] = [rising]
m.play('summon', SUM, {0: hid(SLEEP()), 18: hid(SLEEP()), 21: SLEEP(), 29: SLEEP(), 42: WAKE, SUM: READY}, K,
       garden(dict(col={0: -30, 32: -30, 46: 10, 58: 0}, jL={0: -28, 44: -28, 54: 14, 60: 0}, jR={0: -28, 48: -28, 58: 14, 63: 0}, roots={0: .001, 28: .001, 48: 1}), SUM))

if '--parts' in sys.argv:
    import re
    sys.argv.remove('--parts')
    m._dress()
    G_ = {}
    for p_ in m.parts:
        k = (re.sub(r'\d.*|\..*', '', list(p_.w[1])[0]), p_.mat[:5]); G_[k] = G_.get(k, 0) + sum(len(x) - 2 for x in p_.f)
    for k, v in sorted(G_.items(), key=lambda x: -x[1])[:32]:
        print(v, k)
    for v, i, b, mt in sorted(((sum(len(x) - 2 for x in p_.f), i, list(p_.w[1])[0], p_.mat) for i, p_ in enumerate(m.parts)), reverse=True)[:44]:
        print(v, i, b, mt)
    print('total', sum(G_.values()))
    sys.exit()
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=18, pitch=-6, zoom=1.15), ao_tint='#2a3a2a', ao=0 if '--draft' in sys.argv else .5, soft=1)
