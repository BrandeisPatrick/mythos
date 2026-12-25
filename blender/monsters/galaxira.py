"""Galaxira, Scroll-Shooter Pilot: a pilot sealed in a cyan flight suit under white shells, a round helmet with a wide gold visor and two lights behind it.
On the back a starfighter in small: two round engines, two short wings with lamps at the tips. A gun nacelle on each forearm. Never touches the ground.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch

m = Human('galaxira', 'Galaxira, Scroll-Shooter Pilot', H=1.8, build=dict(mix=.40, wide=1.0, legs=1.09, jaw=.2, heads=7.6, arm=.95), deck='Arcade', role='small',
          attribute='WIND', type='Machine Pilot', level=4, atk=1700, defense=1300, accent='#35d0f2', range='ranged',
          lore='The war she was built for scrolled past long ago, and no one told her that it was won. '
               'She still flies the last level every night, and nothing behind her has ever remained standing.')
U, P = m.U, m.P
C0, C1, C2, C3 = '#0a5478', '#1597c9', '#35d0f2', '#b4f4ff'              # cyan, dark to light
J0, J1 = '#1d5f80', '#2f86ab'                                           # joints: a middle tone, no black gaps
W0, W1 = '#a9c9dc', '#eef8ff'
NAVY, NAVY1 = '#152a4c', '#28487a'
G0, G1, G2 = '#8a4a08', '#f0a81e', '#ffe08a'
HOT = '#ffd23a'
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


def bands(prof, zones, seg=40, res=3):
    """A turned part with clean borders between its colours: zones = [(z where the colour ends, colour below, colour above it), ...] from the foot up."""
    q = spline([(r * U, z * U) for r, z in prof], res)
    out, col, k = [q[0]], [zones[0][1]], 0
    top = len(q)
    for a, b in zip(q[:-1], q[1:]):
        while k < len(zones) - 1 and a[1] < zones[k][0] * U <= b[1]:
            t = (zones[k][0] * U - a[1]) / (b[1] - a[1])
            e = a + (b - a) * t
            d = (b - a) / np.linalg.norm(b - a) * .0012
            out += [e - d, e + d]; col += [zones[k][1], zones[k + 1][1]]; k += 1
        out.append(b); col.append(zones[k][1])
    g = _stitch([np.array([[0, 0, z]]) if r < 1e-5 else np.stack([r * cos(A_), r * sin(A_), np.full(seg, z)], 1) for (r, z), A_ in ((x, np.linspace(0, 2 * pi, seg, endpoint=False)) for x in out)], True, 180)
    c = np.concatenate([np.tile(rgb(c), (1 if x[0] < 1e-5 else seg, 1)) for x, c in zip(out, col)])
    g.col[:len(c), :3] = c
    if len(g.v) > len(c):
        g.col[len(c):, :3] = [rgb(col[0]), rgb(col[-1])][:len(g.v) - len(c)]
    g.sharp = 181                                                        # marks a part that must not be thinned
    return g


def bolt(p, n, bone, r=.035, col=G1):
    m.add(turn_([(0, 0), (r, 0), (r, r * .5), (r * .7, r * .9), (0, r)], 14, 1).aim(p, n).paint(col).use('metal'), bone)


def sign(o, n, up, r, bone):
    """The sign of the fleet: a small ship of three gold drops, the middle one ahead."""
    up = unit(up - n * (up @ n)); sd = np.cross(up, n)
    for x, z, w, h in ((0, .10, .26, .82), (.56, -.30, .20, .52), (-.56, -.30, .20, .52)):
        m.add(ball((w * r * U, h * r * U, .16 * r * U), 10, 6).aim(o + (sd * x + up * z) * r * U, n, up).paint(G1).use('metal'), bone)


_ring = ring


def ring(R=1.0, r=.05, seg=32, sides=8, section=None, sharp=180):
    return _ring(R, r, min(seg, 34) if section is None else seg, min(sides, 6), section, sharp)


# ---------------------------------------------------------------- the suit: one cyan garment, white shells over it
m.hands(left=165, right=165)
m.shell(lambda c: lo((c.fo - .70) * 24, hi(c.arm, c.hand)), .006, (J0, J1), None, mat='skin', relax=1)      # gloves
leg_out = lambda c: cos(np.arctan2(c.x * c.q - 8.5, -c.y))
m.shell(lambda c: lo(c.headless, 139.5 - c.z, (1.0 - c.sh) * 37, np.where(c.arm > -3, (.80 - c.fo) * 24, 9)), .030,
        lambda c: ramp([(0, C0), (.45, C1), (1, C2)], .30 + .35 * smoothstep(c.z, 45, 130) + .22 * np.where(c.leg > 0, leg_out(c), -c.y / 14)), None, mat='cloth', relax=18,
        lift=lambda c: .022 * np.exp(-((c.th - .98) / .10) ** 2) * (c.leg > 0) * (1 + cos(c.z * 1.55)) + .012
        + .035 * smoothstep(c.z, 60, 78) * smoothstep(c.z, 101, 90) * (c.arm < 0))
bust = lambda c: 133.5 - c.z - .10 * np.maximum(c.ax - 7, 0) ** 1.35
front = lambda c: smoothstep(-c.y, -4, 6)
low_ = lambda c: 112.8 - 3.2 * np.exp(-(c.ax / 6.0) ** 2) * front(c)
m.shell(lambda c: lo(c.z - low_(c), bust(c), c.trunk + .5), .080, lambda c: ramp([(0, C1), (.6, C2), (1, C2)], (c.z - 110) / 18), W1, mat='bone', trim_r=.022, relax=14)
m.shell(lambda c: lo(c.z - low_(c) - 2.4, bust(c), 4.4 + .24 * np.maximum(c.z - 112, 0) - c.ax, -c.y + 2), .118, lambda c: ramp([(0, W0), (.5, W1), (1, W1)], (c.z - 111) / 12), None, mat='bone', relax=12, hides=False)
for z, h, o_, c in ((109.2, .30, .050, C2), (104.0, .30, .060, C2)):         # two broad waist lames, each a closed band
    m.belt(z, h, o_, c, None, thick=.034, mat='bone')

# ---- the helmet: a white shell that closes over a wide gold visor
F = Form(m, _hs := __import__('human')._helm_shape(m, keel=.030, muzzle=.085, wide=1.04, brow=.035, top=.555, jaw=.02), 84, 48)
up_ = lambda c: 155.4 + .26 * c.ax
dn_ = lambda c: 146.6 + .36 * c.ax + 1.6 * np.exp(-(c.ax / 2.4) ** 2)
vis = lambda c: lo(up_(c) - c.z, c.z - dn_(c), (1.42 - c.aa) * 9)
F.shell(lambda c: vis(c) + 1.4, .026, lambda c: ramp([(0, '#c98a1c'), (.34, '#ffc93c'), (.70, '#ffdf7a'), (1, '#fff6cc')], (c.z - 146) / 12.0), None, mat='metal', relax=6)
cut_ = lambda c: 149.6 + .10 * c.ax - 1.6 * smoothstep(c.aa, 1.6, 2.8)
F.shell(lambda c: lo(-vis(c), c.z - cut_(c)), .072, lambda c: ramp([(0, C1), (.5, C2), (1, C2)], (c.z - 148) / 12), NAVY1, mat='bone', trim_r=.016, relax=4)
F.shell(lambda c: lo(-vis(c), cut_(c) - c.z, c.z - 140.9), .070, lambda c: ramp([(0, W0), (1, W1)], (c.z - 141) / 6), NAVY1, mat='bone', trim_r=.016, relax=4)
F.shell(lambda c: 6 * (1 - ((c.aa / 1.12) ** 4 + ((c.z - up_(c) - 2.0) / 1.9) ** 4) ** .25), .112, lambda c: ramp([(0, C1), (1, C2)], (c.z - 155) / 6), None, mat='bone', relax=3, hides=False, sink=.08)
el_ = np.linspace(.52, pi + .42, 34)                                     # a white keel over the crown, front to back
KP = _hs(np.where(el_ < pi / 2, 0., pi), np.where(el_ < pi / 2, el_, pi - el_))
KP[:, 0] = 0
KN_ = np.cross(np.gradient(KP, axis=0), A(1, 0, 0)); KN_ *= np.sign((KN_ * (KP - m.HC)).sum(1))[:, None]
KN_ /= np.linalg.norm(KN_, axis=1, keepdims=True)
k_ = np.linspace(0, 1, 34)
g = sweep(KP + KN_ * .078 * U, KN_, .155 * U * np.minimum(1, np.sqrt(np.clip(np.minimum(k_, 1 - k_) / .07, .04, 1))), .052 * U, -.16, 20)
m.add(tone(g, [(0, W1), (.6, W1), (1, W0)]).use('bone'), 'head')
F.shell(lambda c: 5 * (1 - ((c.ax / 5.0) ** 4 + ((c.z - 144.6 - .10 * c.ax) / 2.5) ** 4 + 9 * (c.y > 0)) ** .25), .112, lambda c: ramp([(0, C1), (1, C2)], (c.z - 141) / 6), None, mat='bone', relax=3, hides=False, sink=.08)
for x in (-1.9, 0, 1.9):                                                 # three soft slots to breathe through
    P_ = [[F.spot(x + e, 145.0 + 1.1 * k) for e in (-.45, .45)] for k in np.linspace(-1, 1, 7)]
    N_ = np.array([unit(a[0][1] + a[1][1]) for a in P_])
    m.add(cord(np.array([(a[0][0] + a[1][0]) / 2 for a in P_]) + N_ * .120 * U, N_, np.array([.5, .9, 1, 1, 1, .9, .5]) * .022 * U, .6, False, None, NAVY1, 10, 'bone'), 'head')
HC = m.HC


def on_visor(lift):
    def f(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float)
        out = np.zeros(x.shape + (3,))
        for i in np.ndindex(x.shape):
            h = F.spot(x[i] / U * 22.16, 142 + (z[i] - (m.H - U)) / U * 22.16)
            out[i] = h[0] + h[1] * lift * U
        return out
    return f


for q, n in ((1, '.L'), (-1, '.R')):                                     # two slanted lights behind the gold
    ez, ex = m.H - U + (151.2 - 142) / 22.16 * U, q * .205 * U
    c = on_visor(.03)(np.array(ex), np.array(ez))
    m.bone('eye' + n, c, c + A(0, 0, .12 * U), 'head')
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    w, h = .125, .034
    e1, e2 = cos(t) * w, np.where(sin(t) > 0, .62, 1.0) * sin(t) * h * (1 - .42 * cos(t))
    for k, cc, l, mt in ((1.30, '#3a1a02', .030, 'bone'), (1.0, '#8ff2ff', .044, 'glow:#6fe8ff'), (.55, '#ffffff', .058, 'glow:#ffffff')):
        o = np.stack([ex + q * e1 * k * U, ez + (e2 * k + (.44 * e1 * k)) * U], 1)
        g = flat(o, .006 * U, .003 * U, 3)
        m.add(onto(g, on_visor(l), 0).paint(cc).use(mt), 'eye' + n)
for q in (1, -1):                                                        # round ear pods, each with a swept rudder
    o, e = HC + V(q * .455, .06, -.06), unit(A(q, .04, .05))
    m.add(turn_([(0, -.06), (.20, -.06), (.235, 0), (.225, .07), (.18, .10), (.15, .085), (.13, .06), (0, .06)]).aim(o, e, UP).grad(C1, C2, 'z').use('bone'), 'head')
    m.add(ring(.165 * U, .022 * U, 36, 8).aim(o + e * .095 * U, e).paint(G1).use('metal'), 'head')
    m.add(turn_([(0, .02), (.115, .02), (.10, .07), (.05, .09), (0, .095)], 28).aim(o + e * .03 * U, e).paint(C3).use('glow:' + C2), 'head')

# ---- the collar: a thick locking ring for the helmet
nk = P['neck'] + V(0, -.02, .10)
for r_, z_, w_, h_, col, mt in ((.47, -.10, .105, .090, (W0, W1), 'bone'), (.425, .025, .050, .050, (G1, G1), 'metal'), (.34, .06, .09, .10, (J0, J1), 'skin')):
    a = np.linspace(0, 2 * pi, 12, endpoint=False)
    g = ring(1, .1, 48, section=[(w_ * cos(x) / r_, h_ * sin(x)) for x in a], sharp=180).scale(r_ * 1.10, r_ * .98, 1).scale(U)
    g.v[:, 2] += -.05 * U * np.maximum(-g.v[:, 1] / (r_ * U), 0) ** 2
    g.grad(col[0], col[1], 'z')
    m.add(g.move(*(nk + V(0, 0, z_ - .02))).use(mt), 'chest')

# ---- on the chest: a round dial in gold, two bolts, one line of trim
p, nn, w = m.spot(0, 122.5)
o = p + nn * .115 * U
m.add(turn_([(0, 0), (.175, 0), (.19, .03), (.165, .065), (.135, .055), (.12, .035), (0, .035)]).aim(o, nn, UP).paint(G1).use('metal'), 'chest')
m.add(turn_([(0, 0), (.118, 0), (.10, .03), (.05, .048), (0, .052)], 32).aim(o + nn * .032 * U, nn, UP).grad(C1, C3, 'z').use('glow:' + C2), 'chest')
for q in (1, -1):
    for x, z in ((3.6, 130.0), (3.1, 114.4)):
        h = m.spot(q * x, z); bolt(h[0] + h[1] * .118 * U, h[1], 'chest')
# ---- belt and hip pods
m.skirt(98.5, .74, .17, pleats=4, deep=.0, off=.125, col=(C1, C2), trim=W1, inside=J0, line=False, seg=56, thick=.050, hem=lambda a: 1 - .10 * cos(a) + .12 * cos(2 * a))      # the hem of the flight jacket
m.belt(98.5, .17, .105, NAVY1, None, thick=.040, mat='skin')
f_ = m.torso(np.zeros(1), 98.5, np.array([.155 * U]))[0]
m.add(pod((.17 * U, .045 * U, .115 * U), .5).move(*f_).paint(G1).use('metal'), 'hips')
m.add(pod((.105 * U, .045 * U, .055 * U), .5).move(*(f_ + V(0, -.02, 0))).paint(C3).use('glow:' + C2), 'hips')
for q in (1, -1):                                                        # hip guards: a great round plate on each side
    n = 'thigh.L' if q > 0 else 'thigh.R'
    for a_, L, w_, sp, c0, c1, o_ in ((1.52, 1.10, .92, .24, W1, W0, .27),):
        o = m.torso(np.array([q * a_]), 98.0, np.array([o_ * U]))[0]
        r_ = unit(A(q * sin(a_), -cos(a_), 0))
        g = petal(o, -UP + r_ * sp, r_, L * U, w_ * U, 14, bud(20, .06, .30, .5), .060 * U, -.30, 24)
        m.add(tone(g, [(0, c0), (1, c1)], None, C1, .13).use('bone'), n)
        if True:
            d = unit(-UP + r_ * .30)
            m.add(tone(petal(o + r_ * .055 * U + d * .20 * U, d, r_, .62 * U, .28 * U, 14, bud(14, .05, .7, .5), .050 * U, -.2, 16), [(0, C2), (1, C1)]).use('bone'), n)

# ---- shoulders: one great round dome each
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    m.pauldron(q, .50, (C1, C2), 1, None, flat=.86)
    c, e = P['shoulder'] * [q, 1, 1] + V(q * .02, 0, -.10), unit(A(q * .62, 0, .80))
    t = np.linspace(0, 2 * pi, 48, endpoint=False)
    R = .50 * U
    m.add(cord(np.stack([R * sin(1.22) * cos(t), R * sin(1.22) * sin(t), np.full(48, R * .86 * cos(1.22))], 1), np.stack([cos(t), sin(t), 0 * t + .4], 1), .030 * U, 1, True, None, W1, 10, 'bone').aim(c, e, FRONT), 'upper' + n)
    m.add(turn_([(0, 0), (.185, 0), (.20, .025), (.17, .055), (0, .07)], 36).aim(c + e * R * .82, e, FRONT).paint(W1).use('bone'), 'upper' + n)
    sign(c + e * (R * .82 + .062 * U), e, UP, .135, 'upper' + n)
# ---- legs: a white knee, a long white boot
kn = lambda c: np.hypot(c.x * c.q - 9.5, 0 * c.y)
m.shell(lambda c: lo((c.th - .45) * 40, (.78 - c.th) * 40, c.leg + 2), .072, lambda c: ramp([(0, C2), (.5, C2), (1, C1)], c.th), None, mat='bone', relax=8)
m.shell(lambda c: lo((c.sh - .13) * 37, (1.0 - c.sh) * 37, c.leg), .075, lambda c: ramp([(0, C2), (.3, C2), (1, C1)], c.sh), W1, mat='bone', trim_r=.022, relax=8, lift=lambda c: .035 * smoothstep(c.sh, .55, .10) + .03 * smoothstep(c.sh, .75, 1.0))


def cuff(limb, t, off, col, r=.022, flat_=1.0, mat='bone', n=30):
    """A band round a limb on both sides: r half its width, flat_ < 1 a strap."""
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


cuff('thigh', .765, .092, W1, .034)
cuff('shin', .150, .112, W1, .036)
cuff('thigh', .47, .090, NAVY1, .060, .40, 'skin')
for q in (1, -1):                                                        # the strap's buckle, and a slim white plate down the outer thigh
    n = '.L' if q > 0 else '.R'
    o, c_ = (m.limb('thigh' + n, np.array([.47]), np.array([.75]), np.array([v * U]))[0] for v in (.095, 0))
    e = unit(o - c_); d = unit((P['knee'] - P['thigh']) * [q, 1, 1])
    m.add(pod((.075 * U, .085 * U, .035 * U), .5, 20, 8).aim(o, e, d).paint(G1).use('metal'), 'thigh' + n)
k0 = len(m.parts)
m.add(ball(.150 * U, 22, 14).move(*(an_ := P['ankle'])).paint(C1).use('bone'), 'foot.L', mirror=True)
m.shoes(C1, W1, shaft=None, trim=None)
for g in m.parts[k0:]:                                                   # moon boots: fuller than a shoe
    top = smoothstep(g.v[:, 2], .02 * U, .10 * U)
    g.v = g.v + g.normals() * (.045 * U * top)[:, None] + (g.v - g.v.mean(0)) * [.16, .06, 0]
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    o = m.limb('shin' + n, np.array([.0]), np.array([0.]), np.array([.05 * U]))[0]
    e = unit(FRONT + UP * .10)
    m.add(turn_([(0, 0), (.20, 0), (.225, .04), (.20, .10), (.12, .135), (0, .145)]).scale(1, 1, 1).aim(o - e * .03 * U, e, UP).paint(W1).use('bone'), 'shin' + n)
    m.add(ring(.130 * U, .018 * U, 32, 8).aim(o + e * .100 * U, e).paint(C1).use('bone'), 'shin' + n)
    o = m.limb('shin' + n, np.array([.62]), np.array([0.]), np.array([.085 * U]))[0]
    m.add(pod((.055 * U, .030 * U, .30 * U), .7).aim(o, unit(P['knee'] - P['ankle'] + 0 * UP) * [q, 1, 1], FRONT).paint(W1).use('bone'), 'shin' + n)

# ---------------------------------------------------------------- the pack: a starfighter in small
bk = m.torso(np.array([pi]), 122.5, np.array([.06 * U]))[0]
PC = bk + V(0, .20, .04)
m.bone('pack', PC, PC + V(0, .3, 0), 'chest')
g = pod((.40 * U, .25 * U, .62 * U), .62, 36, 18, .72)
g.v[:, 0] *= 1 - .22 * smoothstep(-g.v[:, 2], 0, .62 * U)
m.add(g.move(*PC).grad(W0, W1, 'z').use('bone'), 'pack')
for z, r_ in ((-.20, .255), ):
    pass
SP = [PC + V(0, .16, .66), PC + V(0, .27, .42), PC + V(0, .30, .05), PC + V(0, .27, -.32), PC + V(0, .15, -.64)]      # a cyan spine down the middle
S_ = spline(np.array(SP), 6)
k_ = np.linspace(0, 1, len(S_))
g = sweep(S_, A(0, 1, 0), .150 * U * (1 - .45 * k_) * np.minimum(1, .45 + 5 * np.minimum(k_, 1 - k_)), .050 * U, 0, 22)
m.add(tone(g, [(0, C2), (1, C1)]).use('bone'), 'pack')
sign(PC + V(0, .345, .12), unit(A(0, 1, .08)), UP, .150, 'pack')
ENG = {}
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    e = unit(A(q * .16, -.18, 1))                                          # intake up, nozzle down and back
    o = PC + V(q * .56, .10, .04)
    ENG[q] = (o, e)
    aim = lambda g, o=o, e=e: g.aim(o, e, A(0, 1, 0))
    g = bands([(.20, .22), (.275, .40), (.300, .52), (.335, .555), (.372, .50), (.395, .34), (.400, .10), (.385, -.16), (.335, -.42), (.285, -.58), (.262, -.62), (.240, -.58), (.225, -.40), (.15, -.32)][::-1], [(-.40, C1), (.33, C2), (9, W1)], 40)
    m.add(aim(g).use('bone'), 'pack')
    m.add(aim(ring(.336 * U, .030 * U, 48, 10).move(0, 0, .555 * U)).paint(G1).use('metal'), 'pack')
    m.add(aim(ring(.396 * U, .026 * U, 48, 10).move(0, 0, .02 * U)).paint(W1).use('bone'), 'pack')
    m.add(aim(turn_([(.24, .20), (.23, .22), (0, .22)], 24, 1)).paint(NAVY).use('bone'), 'pack')
    b = m.bone('fan' + n, o + e * .2 * U, o + e * .5 * U, 'pack')
    m.add(aim(turn_([(0, .22), (.10, .24), (.09, .36), (.05, .44), (0, .47)], 24)).paint(G1).use('metal'), b)
    s1 = unit(np.cross(e, UP + A(.3, 0, 0))); s2 = np.cross(e, s1)
    for k in range(8):
        d = s1 * cos(2 * pi * k / 8) + s2 * sin(2 * pi * k / 8)
        g = petal(o + e * .33 * U + d * .05 * U, d, unit(e + np.cross(e, d) * .75), .235 * U, .17 * U, 0, bud(8, .05, .6, .5), .016 * U, .1, 10)
        m.add(tone(g, [(0, J0), (1, C3)]).use('bone'), b)
    m.add(aim(turn_([(0, -.40), (.10, -.41), (.215, -.44), (.215, -.40), (0, -.36)], 32, 1)).paint('#eaffff').use('glow:' + C2), 'pack')
    # the wing: thick, short, swept, round at the tip; its broad side looks up and back
    wb = o + V(q * .30, .06, -.02)
    m.bone('wing' + n, wb, wb + V(q * .8, .2, .2), 'pack')
    WP = spline(np.array([wb - V(q * .10, 0, 0), wb + V(q * .55, .16, .10), wb + V(q * 1.15, .38, .26), wb + V(q * 1.62, .60, .44)]), 9)
    edges = [(.44, W1), (.68, C2), (.745, W1), (.79, C1), (9, W1)]         # clean stripes: a pair of rows at every border
    k_ = np.sort(np.concatenate([np.linspace(0, .86, 14), np.linspace(.88, 1, 10)] + [[x - .003, x + .003] for x, _ in edges[:-1]]))
    WP = np.stack([np.interp(k_, np.linspace(0, 1, len(WP)), WP[:, i]) for i in range(3)], 1)
    N = unit(A(q * -.12, .62, .72))
    hw = U * (.56 - .30 * k_) * np.sqrt(np.clip(1 - (np.maximum(k_ - .86, 0) / .145) ** 2, .02, 1))
    g = sweep(WP, N, hw, U * (.080 - .030 * k_) * np.minimum(1, hw / (.18 * U)), 0, 26, 0, True, .9)
    kk = np.concatenate([np.repeat(k_, 26), [0, 1]])
    for x, c in edges[::-1]:
        g.tint(c, (kk < x) * 1.0)
    g.sharp = 181                                                        # marks a part that must not be thinned
    m.add(g.use('bone'), 'wing' + n)
    T_, S_, N_ = frame_along(WP, N)
    s_ = 1 if S_[5] @ A(0, -.7, .7) > 0 else -1
    m.add(cord(WP[1:-1] + S_[1:-1] * (s_ * hw[1:-1] * .97)[:, None], S_[1:-1] * s_, .036 * U, 1, False, None, G1, 10), 'wing' + n)
    tp = WP[-1] - (WP[-1] - WP[-12]) * .30
    fd = unit(np.cross(unit(WP[-1] - WP[-12]), N)); fd = fd if fd @ A(0, -1, 1) > 0 else -fd
    g = turn_([(0, -.42), (.06, -.38), (.105, -.18), (.120, .06), (.110, .26), (.085, .36), (.06, .39), (0, .39)], 28).grad(C1, C2, 'z')
    m.add(g.aim(tp, fd, N).use('bone'), 'wing' + n)
    m.add(ring(.092 * U, .022 * U, 28, 8).aim(tp + fd * .335 * U, fd).paint(G1).use('metal'), 'wing' + n)
    m.add(ball((.075 * U, .075 * U, .09 * U), 18, 12).aim(tp + fd * .37 * U, fd).paint('#fff3c0').use('glow:' + HOT), 'wing' + n)
    # the flame: a long smooth drop of light under each engine
    fo = o - e * .42 * U
    m.bone('jet' + n, fo, fo - e * .5 * U, 'pack')
    for r_, L, col, gl in ((.225, 1.25, C2, C2), (.150, .86, '#c9faff', C3)):
        g = turn_([(0, .03), (r_ * .86, .01), (r_ * 1.06, -.14 * L), (r_ * 1.04, -.32 * L), (r_ * .80, -.56 * L), (r_ * .42, -.80 * L), (r_ * .13, -.95 * L), (0, -L)], 22, 3)
        g.col[:, :3] = ramp([(0, '#ffffff'), (.35, col), (1, C1 if gl == C2 else C2)], -g.v[:, 2] / (L * U))
        if gl == C3:
            g.v[:, 1] += .0
        m.add(aim(g.move(0, 0, -.42 * U)).use('glow:' + gl), 'jet' + n)

# ---------------------------------------------------------------- a gun nacelle on each forearm
FR = {}
for q in (1, -1):
    n = '.L' if q > 0 else '.R'
    E_, W_ = P['elbow'] * [q, 1, 1], P['wrist'] * [q, 1, 1]
    d = unit(W_ - E_)
    p_ = unit(A(q, 0, .0) - d * (d[0] * q))
    LF = np.linalg.norm(W_ - E_)
    o = E_ + d * LF * .52 + p_ * .30 * U
    m.bone('gun' + n, o, o + d * .4 * U, 'fore' + n)
    FR[q] = (o, d, p_)
    aim = lambda g, o=o, d=d, p_=p_: g.aim(o, d, p_)
    g = bands([(0, -.66), (.10, -.64), (.175, -.52), (.215, -.30), (.232, .0), (.235, .35), (.225, .62), (.235, .80), (.262, .90), (.262, 1.0), (.235, 1.05), (.195, 1.03), (.170, .94), (.160, .80), (0, .78)], [(-.44, W1), (.02, C2), (.16, W1), (.70, C2), (9, W1)], 36)
    m.add(aim(g).use('bone'), 'gun' + n)
    m.add(aim(ring(.232 * U, .030 * U, 44, 10).move(0, 0, 1.03 * U)).paint(G1).use('metal'), 'gun' + n)
    m.add(aim(turn_([(0, .80), (.15, .80), (.155, .86), (.10, .92), (0, .94)], 28)).paint('#d8fbff').use('glow:' + C2), 'gun' + n)
    g = pod((.080 * U, .050 * U, .30 * U), .7)                             # a sight along the top
    m.add(g.aim(o + d * .22 * U + p_ * .245 * U, d, p_).paint(W1).use('bone'), 'gun' + n)
    m.add(ball(.040 * U, 14, 10).move(*(o + d * .50 * U + p_ * .275 * U)).paint('#fff3c0').use('glow:' + HOT), 'gun' + n)
m.shell(lambda c: lo((c.up - .52) * 29, (.70 - c.up) * 29, c.arm + 1), .058, (W0, W1), None, mat='bone', relax=8)
m.shell(lambda c: lo((c.fo - .16) * 24, (.92 - c.fo) * 24, c.arm), .060, lambda c: ramp([(0, W1), (1, W0)], c.fo), C1, mat='bone', trim_r=.016, relax=8)
m.shell(lambda c: lo((c.fo - .86) * 24, (1.16 - c.fo) * 24, hi(c.arm, c.hand)), .035, (C1, C2), None, mat='skin')

# ---------------------------------------------------------------- posture: afloat, one knee drawn up, both guns ready
LIFT = .30                                                                # metres between the soles and the ground
an = P['ankle'][2]


def fly(dz=0.0, turn=20, lean=2, at=(0, 0), L=None, R=None, guns=None, head=(0, 0, 0), knee=1.0, lp=(1, .3, -.4), rp=(-1, .3, -.4), roll=0):
    """The hovering body. dz, at: metres. L, R: wrists in heads. knee: how far the right leg is drawn up."""
    p = {}
    H_ = A(at[0], at[1], LIFT + dz)
    p['hips'] = dict(rot=(lean, roll, turn), loc=tuple(H_))
    p['spine'] = (-lean * .3 - 3, -roll * .3, -turn * .2); p['chest'] = (-2, -roll * .3, -turn * .25)
    p['neck'] = (0, 0, -turn * .2); p['head'] = tuple(A(-lean * .5, 0, -turn * .3) + A(*head))
    r = Matrix.Rotation(deg_(turn), 3, 'Z')
    ft = lambda x, y, z: tuple(A(*(r @ Vector((x, y, z)))) + H_ + A(0, .02, 0))
    m.place(p, 'leg.L', ft(.17 * U, .12 * U + .02 * lean * U, an + .10 * U), (.25, -1, 0), quat((46, 0, turn + 8)))
    m.place(p, 'leg.R', ft(-.30 * U, (.10 + .75 * knee) * U + .02 * lean * U, an + (.12 + 1.0 * knee) * U), (-.35, -1, .15), quat((40 + 30 * knee, 0, turn - 10)))
    m.place(p, 'arm.L', tuple(A(*L) * U + H_), lp); m.place(p, 'arm.R', tuple(A(*R) * U + H_), rp)
    return p


READY = fly(0, 28, -2, L=(.62, -1.75, 5.05), R=(-1.45, -.10, 4.25), head=(5, 3, 0), lp=(1, .5, -.5), rp=(-1, .6, -.1))
m.stance(READY)


# ---------------------------------------------------------------- light: shots, bursts, the four satellites and their ring
REST = A(0, 0, .95)


def fxb(n, d=FRONT, L=.3):
    return m.bone(n, REST, REST + unit(d) * L, 'root')


def drop(r, L, c0, c1, a0=.97, a1=0.0, seg=12):
    """A round bolt of light flying to -Y, its tail drawn out behind."""
    q = np.linspace(0, 1, 13) ** 1.8
    prof = np.minimum(np.sqrt(np.clip(1 - (1 - np.minimum(q / .16, 1)) ** 2, 0, 1)), (1 - np.maximum(q - .16, 0) / .84) ** .9) * r
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    g = _stitch([np.stack([(p + .002) * cos(a), np.full(seg, -r + L * x), (p + .002) * sin(a)], 1) for p, x in zip(prof, q)], False, 180)
    k = np.repeat(q, seg)
    g.col[:, :3] = mix(c0, c1, smoothstep(k, .05, .5)); g.col[:, 3] = a0 + (a1 - a0) * smoothstep(k, .45, 1)
    return g.use('fx')


SHOT, NS = [], 12
for i in range(NS):
    n = fxb(f'fx_shot{i}')
    c = (HOT, C2)[(i // 2) % 2]
    m.add(drop(.085, .80, c, C1 if c == C2 else '#ff8a1a', .80).move(*REST), n)
    m.add(drop(.050, .46, '#ffffff', '#ffffff', 1, .4, 8).move(*REST), n)
    SHOT.append(n)
n = fxb('fx_big')                                                         # the last one: a comet with a gold ring round it
m.add(drop(.34, 2.3, C2, C1, .75, 0, 24).move(*REST), n)
m.add(drop(.22, 1.5, '#ffffff', C3, 1, .1, 20).move(*REST), n)
for y, R_ in ((.10, .52), (.55, .40), (.95, .29)):
    m.add(ring(R_, .028, 32, 6, sharp=180).aim(REST + A(0, y, 0), FRONT).paint(HOT, alpha=.96).use('fx'), n)
BUR = []
for i in range(6):                                                        # a small round burst where each pair lands
    n = fxb(f'fx_pop{i}', UP)
    c = (HOT, C2)[i % 2]
    m.add(star(.46, 6, .30, '#ffffff', c).aim(REST, unit(A(0, 1, .35)), UP), n)
    m.add(star(.46, 6, .30, '#ffffff', c).aim(REST, unit(A(0, .25, 1)), FRONT), n)
    m.add(disc_ring(.40, .09, 32, '#ffffff', c, .95, .1).aim(REST, unit(A(0, .6, .8))), n)
    BUR.append(n)
n = fxb('fx_boom', UP)
for ax_ in (unit(A(0, 1, .25)), unit(A(0, .1, 1))):
    m.add(star(1.45, 8, .28, '#ffffff', C3).aim(REST, ax_, UP if ax_[2] < .5 else FRONT), n)
m.add(ball(.36, 22, 14).move(*REST).paint('#ffffff', alpha=.96).use('fx'), n)
n = fxb('fx_wave', UP)
m.add(disc_ring(1.10, .20, 64, '#ffffff', C2, .95, 0).move(*REST), n)
m.add(disc_ring(.78, .07, 56, HOT, HOT, .95, .2).move(*REST), n)
BITS = []
for i in range(12):
    a = 2 * pi * i / 12
    n = fxb(f'fx_bit{i}', UP)
    m.add(block(.12 - .025 * (i % 3), bevel=.026, seg=2, sharp=180).move(*REST).paint((C2, HOT, '#ffffff')[i % 3], alpha=.97).use('fx'), n)
    BITS.append((n, unit(A(cos(a), .35 * sin(3 * a), .55 + .5 * abs(sin(a)))) * (1 + .3 * (i % 3))))
for q, n in ((1, 'fx_flashL'), (-1, 'fx_flashR')):
    fxb(n)
    m.add(star(.34, 6, .32, '#ffffff', C3).aim(REST, FRONT, UP), n)
    m.add(star(.34, 6, .32, '#ffffff', C3).aim(REST, unit(A(0, -.2, 1)), FRONT), n)
SAT = []
for i in range(4):                                                        # a satellite: a cyan heart with a gold lens, inside two crossed white hoops
    n = fxb(f'fx_sat{i}')
    m.add(ball(.075, 18, 12).move(*REST).grad(C0, C2, 'z').use('bone'), n)
    m.add(ball((.046, .046, .030), 14, 8).aim(REST + A(0, -.062, 0), FRONT).paint('#fff3c0').use('glow:' + HOT), n)
    m.add(ring(.052, .013, 22, 6, sharp=180).aim(REST + A(0, -.060, 0), FRONT).paint(G1).use('metal'), n)
    a = np.linspace(0, 2 * pi, 10, endpoint=False)
    m.add(ring(.128, 1, 36, section=[(.012 * cos(x), .034 * sin(x)) for x in a], sharp=180).aim(REST, FRONT).paint(W1).use('bone'), n)
    m.add(ring(.108, .011, 32, 8, sharp=180).aim(REST, A(1, 0, .5)).paint(G1).use('metal'), n)
    SAT.append(n)
SN_ = unit(A(0, -.88, .48))                                               # the ring leans back, so that it shows from above as well
SX, SY = A(1, 0, 0), unit(np.cross(SN_, A(1, 0, 0)))
SY = SY if SY[2] > 0 else -SY
n = fxb('fx_ring', SN_)
m.add(ring(.92, .022, 56, 6, sharp=180).aim(REST, SN_).paint('#eaffff', alpha=.97).use('fx'), n)
m.add(disc_ring(.90, .26, 72, C2, C2, .62, .0).aim(REST, SN_), n)
m.add(ring(.50, .010, 48, 5, sharp=180).aim(REST, SN_).paint(HOT, alpha=.95).use('fx'), n)
for k in range(4):                                                        # quarter arcs between the satellites
    a = np.linspace(k * pi / 2 + .30, (k + 1) * pi / 2 - .30, 14)
    Q = REST + np.outer(.71 * cos(a), SX) + np.outer(.71 * sin(a), SY)
    m.add(cord(Q, np.tile(SN_, (14, 1)), .030 * sin(pi * np.linspace(.06, .94, 14)) ** .5, .4, False, None, C3, 8, 'fx'), n)
n = fxb('fx_block', SN_)
m.add(star(.85, 8, .22, '#ffffff', C3).aim(REST, SN_, UP), n)
m.add(disc_ring(.62, .10, 48, '#ffffff', HOT, .95, .1).aim(REST + SN_ * .02, SN_), n)

# ---------------------------------------------------------------- moves
to = lambda p: tuple(np.asarray(p, float) - REST)


def spin_fans(L, speed=13):
    w = 45 * round(L * speed / 45) / L

    def live(a, f):
        for q, n in ((1, '.L'), (-1, '.R')):
            a._set('fan' + n, Quaternion(Vector(ENG[q][1]), deg_(w * f * q)))
    return live


def jets(K, *k):
    """(frame, length, width) of both flames."""
    for f, l, w in k:
        for n in ('.L', '.R'):
            K.setdefault(f, {})['jet' + n] = dict(scale=(w, l, w))
    return K


def wings(K, *k):
    """(frame, fold in degrees): 0 open, 100 laid along the back."""
    for f, a in k:
        K.setdefault(f, {}).update({'wing.L': dict(rot=(0, a * .75, a * .55)), 'wing.R': dict(rot=(0, -a * .75, -a * .55))})
    return K


BOB = fly(.075, 30, 0, L=(.60, -1.76, 5.10), R=(-1.50, -.14, 4.32), head=(3, -2, -5), lp=(1, .5, -.5), rp=(-1, .6, -.1), knee=.86, roll=2)
K = jets(m.blink({}, 34, 70), (0, 1, 1), (12, 1.12, 1.02), (22, 1.0, 1), (34, 1.16, 1.03), (45, .92, .98), (56, 1.05, 1), (66, .90, .98), (78, 1.08, 1.01), (90, 1, 1))
wings(K, (0, 0), (45, -7), (90, 0))
m.play('idle', 90, {0: READY, 45: BOB}, K, spin_fans(90), loop=True, step=3)

ATT, HIT = 72, 39
TGT = A(0, -6.1, 1.05)
G_ = dict(L=(.62, -2.05, 5.45), R=(-.62, -2.05, 5.45), lp=(1, .2, -.35), rp=(-1, .2, -.35))
COIL = fly(.34, 40, -12, at=(.10, .30), L=(.75, -.85, 5.35), R=(-.95, -.55, 5.35), head=(8, 0, 0), knee=1.5, lp=(1, .4, -.6), rp=(-1, .6, -.5))
AIM1 = fly(.26, 10, 14, at=(.30, .02), head=(-6, 0, 0), knee=1.0, roll=9, **G_)
AIM2 = fly(.30, -8, 14, at=(-.30, -.08), head=(-6, 0, 0), knee=.8, roll=-9, **G_)
AIM3 = fly(.34, 6, 10, at=(.12, -.02), head=(-4, 0, 0), knee=1.0, roll=5, **G_)
FULL = fly(.36, 0, 4, at=(0, .06), L=(.42, -1.75, 5.55), R=(-.42, -1.75, 5.55), head=(-2, 0, 0), knee=1.3, lp=(1, .2, -.5), rp=(-1, .2, -.5))
KICK = fly(.44, 0, -16, at=(0, .52), L=(.60, -1.55, 5.85), R=(-.60, -1.55, 5.85), head=(12, 0, 0), knee=1.7, lp=(1, .4, -.5), rp=(-1, .4, -.5))
EASE = fly(.16, 18, -2, at=(0, .20), L=(.66, -1.65, 5.20), R=(-1.15, -.75, 4.75), head=(4, 0, 0), knee=1.2, lp=(1, .5, -.5), rp=(-1, .6, -.3))
POSES = {10: COIL, 15: AIM1, 23: AIM2, 30: AIM3, 32: FULL, 35: KICK, 41: KICK, 56: EASE}


def muzzle(p, q):
    o, d, _ = FR[q]
    n = 'gun.L' if q > 0 else 'gun.R'
    return np.array(m._D(p, n) @ Vector(o + d * 1.12 * U))


K = m.blink({}, 52)
jets(K, (0, 1, 1), (6, .7, .9), (10, 1.7, 1.15), (15, 1.2, 1.05), (23, 1.35, 1.08), (31, 1.2, 1), (34, 1.9, 1.25), (42, 1.5, 1.1), (56, 1.1, 1), (ATT, 1, 1))
wings(K, (0, 0), (10, 24), (15, -10), (32, -8), (35, 16), (44, -6), (ATT, 0))
FANOUT = ((1.35, .25), (.75, .95), (1.7, -.15), (.35, 1.15), (1.05, .60), (1.45, .85))      # where each pair opens to, halfway: the pattern
for k in range(6):
    f0 = 15 + 3 * k
    P0 = {0: AIM1, 1: AIM1, 2: AIM2, 3: AIM2, 4: AIM3, 5: AIM3}[k]
    ox, oz = FANOUT[k]
    end = TGT + A(.0, .15 * (k % 2), .22 * (k % 3 - 1))
    for j, q in enumerate((1, -1)):
        a0 = muzzle(P0, q)
        mid = A(q * ox, -3.3, 1.15 + oz * .75)
        fr = [f0, f0 + 2, f0 + 5, f0 + 9]
        pts = [a0, a0 * .45 + mid * .55, mid * .55 + end * .45 + A(q * ox * .25, 0, .05), end]
        ks = []
        for i, (f_, p_) in enumerate(zip(fr, pts)):
            v = unit((pts[min(i + 1, 3)] - pts[max(i - 1, 0)]) * [1, 1, 1])
            ks.append((f_, (.8, .4, .8) if i == 0 else 1.0, to(p_), deg(Vector((0, -1, 0)).rotation_difference(Vector(v)))))
        show(K, SHOT[2 * k + j], *ks)
        K.setdefault(f0 - 1, {})['gun.' + 'LR'[j]] = dict(loc=(0, 0, 0))
        K.setdefault(f0 + 1, {})['gun.' + 'LR'[j]] = dict(loc=tuple(-FR[q][1] * .17 * U))
    show(K, BUR[k], (f0 + 8, .3, to(end)), (f0 + 10, 1.1, to(end)), (f0 + 13, .1, to(end)))
fl = {}
for k in range(6):
    f0, P0 = 15 + 3 * k, (AIM1, AIM1, AIM2, AIM2, AIM3, AIM3)[k]
    for q, n in ((1, 'fx_flashL'), (-1, 'fx_flashR')):
        fl.setdefault(n, []).extend([(f0, .9, to(muzzle(P0, q))), (f0 + 2, .15, to(muzzle(P0, q)))])
for n, q in (('fx_flashL', 1), ('fx_flashR', -1)):
    show(K, n, *fl[n], (33, .4, to(muzzle(FULL, q))), (34, 1.7, to(muzzle(FULL, q))), (38, .1, to(muzzle(KICK, q))))
    K.setdefault(32, {})['gun.' + n[-1]] = dict(loc=(0, 0, 0)); K.setdefault(35, {})['gun.' + n[-1]] = dict(loc=tuple(-FR[q][1] * .30 * U)); K.setdefault(46, {})['gun.' + n[-1]] = dict(loc=(0, 0, 0))
M0 = (muzzle(FULL, 1) + muzzle(FULL, -1)) / 2
RT = deg(Vector((0, -1, 0)).rotation_difference(Vector(unit(TGT - M0))))
show(K, 'fx_big', (33, .35, to(M0 + A(0, -.25, 0)), RT), (35, 1.0, to(M0 * .72 + TGT * .28), RT), (HIT, 1.1, to(TGT), RT), (HIT + 1, (.7, .3, .7), to(TGT), RT))
show(K, 'fx_boom', (HIT - 1, .2, to(TGT)), (HIT + 2, 1.15, to(TGT)), (HIT + 6, .95, to(TGT)), (HIT + 11, .08, to(TGT)))
show(K, 'fx_wave', (HIT, .2, to(TGT - A(0, 0, .55))), (HIT + 6, 1.25, to(TGT - A(0, 0, .75))), (HIT + 12, (1.6, 1, 1.6), to(TGT - A(0, 0, .95))), (HIT + 14, (1.7, .5, 1.7), to(TGT - A(0, 0, .95))))
for i, (n, d) in enumerate(BITS):
    show(K, n, (HIT, .3, to(TGT)), (HIT + 6, 1.3, to(TGT + d * .85), (80, 40 * i, 60)), (HIT + 13, 1.1, to(TGT + d * 1.35 - A(0, 0, .15)), (150, 40 * i, 130)), (HIT + 21, .1, to(TGT + d * 1.6 - A(0, 0, .75)), (230, 40 * i, 200)))
m.play('attack', ATT, POSES, K, spin_fans(ATT, 20), step=1, hit=HIT)

DEF, GA, GB, KN = 64, 12, 46, 27
RC = A(0, -.98, 1.42)                                                      # the heart of the ring
BRACE = fly(-.06, 8, 8, at=(0, .10), L=(.34, -1.35, 5.75), R=(-.34, -1.50, 5.60), head=(0, 0, 0), knee=1.35, lp=(1, -.1, -.8), rp=(-1, -.1, -.8))
SHOVE = fly(-.10, 8, 0, at=(0, .34), L=(.34, -1.20, 5.70), R=(-.34, -1.34, 5.55), head=(4, 0, 0), knee=1.6, lp=(1, -.1, -.8), rp=(-1, -.1, -.8))
K = m.blink({}, 27, 56, shut=.4)
jets(K, (0, 1, 1), (8, 1.35, 1.1), (GA, 1, 1), (26, 1, 1), (29, 1.9, 1.25), (36, 1.1, 1), (GB, 1, 1), (DEF, 1, 1))
wings(K, (0, 0), (10, 40), (26, 40), (29, 58), (35, 40), (GB, 38), (DEF, 0))
for i, n in enumerate(SAT):
    home = PC + A((1 if i % 2 else -1) * .22, .05, LIFT + .25)
    ks = [(3, .2, to(home), (0, 0, 0))]
    for f_ in range(7, 57, 3):
        k = float(smoothstep(f_, 3, GA)) * (1 - float(smoothstep(f_, GB + 1, 56)))
        a = pi / 4 + i * pi / 2 + 4 * pi * (1 - (1 - min(1, (f_ - 3) / 50)) ** 1.35)
        at_ = RC + (SX * cos(a) + SY * sin(a)) * (.92 + (.12 if 27 <= f_ <= 30 else 0)) + A(0, (.12 if 27 <= f_ <= 31 else 0), 0)
        over = A(0, 0, .55 * sin(pi * k)) if k < 1 else 0
        ks.append((f_, 1.0 if k > .3 else .4 + 2 * k, to(home * (1 - k) + at_ * k + over), (28, 0, 0)))
    ks.append((58, .15, to(home), (0, 0, 0)))
    show(K, n, *ks)
show(K, 'fx_ring', (GA - 3, .15, to(RC), (0, 0, 0)), (GA + 2, 1.05, to(RC)), (GA + 5, 1, to(RC)), (26, 1, to(RC)), (28, 1.12, to(RC + A(0, .12, 0))), (33, 1, to(RC)), (GB, 1, to(RC)), (GB + 5, .1, to(RC)))
show(K, 'fx_block', (26, .3, to(RC)), (29, 1.1, to(RC)), (36, .1, to(RC)))
m.play('defend', DEF, {6: fly(.10, 20, -6, at=(0, .08), L=(1.35, -1.2, 5.35), R=(-1.55, -.9, 5.15), knee=1.2, lp=(1, .6, -.3), rp=(-1, .6, -.3)), GA: BRACE, 26: BRACE, 29: SHOVE, 36: BRACE, GB: BRACE}, K, spin_fans(DEF), guard=(GA, GB))


# ---- summon: folded up on one knee; the engines light, a climbing turn, the wings snap open and both guns come round
def spun(p_, a):
    """The same pose, the whole figure turned by a degrees about the upright."""
    r = Matrix.Rotation(deg_(a), 3, 'Z')
    p = {k: (dict(v) if isinstance(v, dict) else v) for k, v in p_.items()}
    x, y, z = p['hips']['rot']
    o = {}
    for l, (t, pl) in p_['_ik'].items():
        en = dict(arm='hand', leg='foot')[l[:3]] + l[3:]
        o[l] = (tuple(r @ Vector(t)), tuple(r @ Vector(pl)), Quaternion((0, 0, 1), deg_(a)) @ m._D(p_, en).to_quaternion())
    p['hips'] = dict(rot=(x, y, z + a), loc=tuple(r @ Vector(p['hips']['loc'])))
    p['_ik'] = {}
    for l, (t, pl, W) in o.items():
        m.place(p, l, t, pl, W)
    return p


def crouch(head):
    p = fly(-.30 - 1.62 * U, 0, 30, L=(.30, -1.35, 4.70), R=(-.32, -1.50, 4.55), lp=(1, .1, -.6), rp=(-1, .1, -.6))
    p['head'] = (head, 0, 0); p['neck'] = (head * .3, 0, 0)
    m.place(p, 'leg.L', (.22 * U + .02, -.62 * U, an), (.35, -1, .1), 10)
    m.place(p, 'leg.R', (-.34 * U, .95 * U, an + .20 * U), (-.25, -1, -.5), quat((58, 0, -6)))
    return p


SUML = 60
TUCK = dict(L=(.30, -1.35, 5.20), R=(-.32, -1.50, 5.05), lp=(1, .1, -.6), rp=(-1, .1, -.6), knee=1.3)
WAKE = crouch(-14)
UP1, UP2, UP3 = (spun(fly(z, 0, 6, **TUCK), a) for z, a in ((-.02, -270), (.22, -180), (.36, -90)))
OPEN = fly(.34, 10, -12, L=(1.75, -.85, 5.35), R=(-1.75, -.65, 5.25), head=(-4, 0, 0), knee=1.4, lp=(.6, 1, -.4), rp=(-.6, 1, -.4))
SET_ = fly(-.06, 26, 4, L=(.62, -1.85, 5.10), R=(-1.40, -.20, 4.30), head=(2, 3, 0), knee=1.1, lp=(1, .5, -.5), rp=(-1, .6, -.1))
K = {}
for f_, v in ((0, .06), (8, .06), (13, 1.25), (24, 1), (SUML, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
jets(K, (0, .06, .3), (9, .06, .3), (14, 1.0, 1.1), (20, 2.0, 1.25), (32, 1.6, 1.15), (42, .9, 1), (50, 1.2, 1.05), (SUML, 1, 1))
wings(K, (0, 100), (30, 100), (38, -14), (45, 5), (SUML, 0))
show(K, 'fx_wave', (12, .3, to((0, .05, .03))), (18, 1.05, to((0, .05, .03))), (25, (1.35, 1, 1.35), to((0, .05, .03))), (28, (1.45, .5, 1.45), to((0, .05, .03))))
for q, n in ((1, 'fx_flashL'), (-1, 'fx_flashR')):
    w_ = A(q * .70, .42, 1.98)
    show(K, n, (36, .3, to(w_)), (38, 1.5, to(w_)), (41, .08, to(w_)))
m.play('summon', SUML, {0: spun(crouch(16), -360), 9: spun(crouch(16), -360), 14: spun(WAKE, -360), 21: UP1, 26: UP2, 31: UP3, 38: OPEN, 42: OPEN, 51: SET_, SUML: READY}, K, spin_fans(SUML, 18), step=1)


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
            slim(g, int(k * (.44 if g.mat in ('skin', 'metal') else .56)))
    return _obj(name, parts)


m._make_object = _lean

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[2] == 'top':
        m.preview(sys.argv[1], [('body', -135, 58), ('body', 45, 58), ('body', 8, -4), ('body', 90, 5)], None, 0, size=640)
    elif len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 20, 3), ('body', 160, 8), ('head', 22, 1), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='summon', frame=42, yaw=26, pitch=-7, zoom=1.08, shift=(.0, -.02)), soft=1, ao_tint='#2a4a6a', ao=0 if '--draft' in sys.argv else .5)
