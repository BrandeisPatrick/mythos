"""Tidewrath, Admiral of the Drowned Fleet: the captain and the sea serpent, become one. From the waist up an admiral in full armour, below it a serpent
whose coils carry his coat like the hull of a ship; a serpent's jaw for a hat, a sail of finned spars at his back, an anchor for an axe, and behind
the head the broken ring of the fused, a ship's wheel of gold light. Body on a curve (SHAPES), coat and sails on nets of bones (Net).
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape
from forge import _stitch

m = Human('tidewrath', 'Tidewrath, Admiral of the Drowned Fleet', H=2.72, build=dict(mix=1.02, wide=1.06, legs=1.0, jaw=.8, heads=7.7, arm=1.02), attribute='WATER',
          type='Sea Serpent Lord', deck='Fish', role='fusion', accent='#ffd76a',
          lore='The fleet went down with every lantern lit, and its admiral gave one last order to the thing that had sunk it. It has obeyed him ever since, and the drowned still answer when the bell is struck.',
          level=8, atk=3000, defense=2300, range='melee', reach=3.7)
m.budget = 120000
U = m.U
LIFT = .78                                                               # he rides this high on the serpent: the whole figure moves up before anything is laid on it
_o = A(0, 0, LIFT)
_M = m.M
m.M = lambda p: _M(p) + _o
m.V = m.V + _o
for k_ in list(m.P):
    m.P[k_] = m.P[k_] + _o
m.HC = m.P['head']
m.H += LIFT
m.bones = {k: (h + _o, t + _o, p) if k != 'root' else (h, t, p) for k, (h, t, p) in m.bones.items()}

B0, B1, B2, B3 = '#0d2f74', '#1f63c4', '#4a92ea', '#a6d2ff'              # ocean blue
P0, P1 = '#a9c3e6', '#f3f8ff'                                           # the pale belly
CO0, CO1, CO2 = '#8e1f2c', '#e2483f', '#ff9a7e'                         # coral
IV0, IV1 = '#cbb98f', '#fff8e6'
STEEL0, STEEL1 = '#2a3f68', '#8fb0dc'
HALO = '#ffc63a'
GL = '#7df4ff'
SUIT = '#234079'
mixs = lambda a, b, t: rgb(a) * (1 - t[:, None]) + rgb(b) * t[:, None]

m.hands(left=226, right=228)
for q_ in (1, -1):
    g_, a_, p_ = m.grip[q_]
    m.grip[q_] = (g_ - q_ * np.cross(a_, p_) * .155 * U - p_ * .205 * U, a_, p_)
torso_ = lambda c: c.z - 88
m.shell(lambda c: lo(c.headless, 140.4 - c.z, torso_(c)), .006, SUIT, None, mat='skin', relax=1)


def sheet(fn, nu, nc, th, two=True):
    """Closed skin over a surface fn(u, c), th(u, c) thick. -> part, u, c, True on the outer side."""
    u, c = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nc))
    S = fn(u, c)
    e = 1e-3
    N = np.cross(fn(np.clip(u + e, -1, 1), c) - fn(np.clip(u - e, -1, 1), c), fn(u, np.clip(c + e, 0, 1)) - fn(u, np.clip(c - e, 0, 1)))
    N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12
    if N[nc // 2, nu // 2, 2] < 0:
        N = -N
    h = th(u, c)[..., None]
    n = nu * nc
    ix = lambda i, j: i * nu + j
    f = []
    for i in range(nc - 1):
        for j in range(nu - 1):
            q = (ix(i, j), ix(i, j + 1), ix(i + 1, j + 1), ix(i + 1, j))
            f += [q, tuple(n + k for k in q[::-1])]
    rim = [ix(0, j) for j in range(nu)] + [ix(i, nu - 1) for i in range(1, nc)] + [ix(nc - 1, j) for j in range(nu - 2, -1, -1)] + [ix(i, 0) for i in range(nc - 2, 0, -1)]
    f += [(b, a, n + a, n + b) for a, b in zip(rim, rim[1:] + rim[:1])]
    g = Geo(np.concatenate([(S + N * h).reshape(-1, 3), (S - N * h).reshape(-1, 3)]), f, sharp=180)
    a0, a1, a2 = (g.v[f[2 * (nc // 2 * (nu - 1) + nu // 2)][k]] for k in range(3))
    if np.cross(a1 - a0, a2 - a0) @ N[nc // 2, nu // 2] < 0:
        g.f = [x[::-1] for x in g.f]
    return g, np.tile(u.ravel(), 2), np.tile(c.ravel(), 2), np.arange(2 * n) < n



def lens(p, n, r, bone, col=GL, tall=1.0, setting=GOLD):
    """A lit pearl in a ring."""
    p, n = np.asarray(p, float), unit(n)
    R = r * U
    up = UP - n * n[2] if abs(n[2]) < .9 else FRONT
    m.add(ring(R * 1.08, R * .26, 20, 6, sharp=180).scale(1, tall, 1).aim(p + n * R * .05, n, up).paint(setting).use('metal'), bone)
    g = ball((R, R * tall, R * .55), 16, 7)
    g.col[:, :3] = ramp([(0, '#1b86c9'), (.55, col), (1, '#ffffff')], .5 + .5 * g.v[:, 1] / (R * tall))
    m.add(g.aim(p, n, up).use('glow:' + col), bone)


# ---------------------------------------------------------------- the helmet: a pale closed mask under the upper jaw of a serpent
F = Form(m, _helm_shape(m, keel=.060, muzzle=.055, wide=1.0, brow=.02, top=.52, jaw=.16), 76, 44)
zs = lambda c: 150.6 + .40 * c.ax - .012 * c.ax ** 2
hw = lambda c: .85 + .95 * np.exp(-((c.ax - 5.0) / 3.0) ** 2)
F.shell(lambda c: lo(hi(c.z - zs(c) - hw(c), (c.aa - 1.42) * 9), c.z - 140.2 - 1.0 * cos(c.az * 2)), .035, lambda c: ramp([(0, B0), (1, B1)], (c.z - 141) / 22), GOLD, mat='bone', trim_r=.012)
F.shell(lambda c: lo(zs(c) - hw(c) - c.z, (1.50 - c.aa) * 9 - .20 * np.maximum(150 - c.z, 0), c.z - 137.8 + .25 * c.ax), .060, lambda c: mixs(P0, P1, smoothstep(c.z, 138, 149)), GOLD, mat='bone', trim_r=.013)
for sg in (1, -1):                                                       # a long moustache like the barbels of a sea serpent
    P = np.array([(.03, -.62, -.15), (.17, -.62, -.18), (.30, -.55, -.31), (.37, -.50, -.55), (.34, -.55, -.84), (.42, -.62, -1.04)]) * [sg, 1, 1]
    g = rod(m.HC + P * U, U * np.array([.030, .046, .044, .034, .022, .008]), 10, 5); g.grad(IV0, IV1, 'z'); m.add(g.use('bone'), 'head')
m.add(ball((.060 * U, .035 * U, .045 * U), 14, 8).move(*(m.HC + A(0, -.63, -.15) * U)).paint(GOLD).use('metal'), 'head')
g = rings([m.skull(np.linspace(-pi, pi, 40, endpoint=False), e, .010 * U) for e in np.linspace(-1.35, 1.35, 22)], True)
m.add(g.paint('#071226').use('cloth').surface('smooth', 0, 0), 'head')
m.eyes(GL, x=.200, z=-.040, w=.165, h=.062, slant=.36, F=F, lift=.065)
HC = m.HC
hp = lambda x, y, z: HC + A(x, y, z) * U


def hat(t, a):
    """The serpent's upper jaw worn as a hat: t = 0 nape .. 1 snout, a = 0 her left edge over the top to pi."""
    t, a = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float))
    x = [0, .18, .40, .60, .80, .93, 1.0]
    y = .66 - 1.98 * t
    w = pchip(x, [.30, .52, .57, .45, .270, .195, .07], t.ravel()).reshape(t.shape)
    h = pchip(x, [.36, .64, .73, .57, .375, .29, .16], t.ravel()).reshape(t.shape)
    z0 = pchip(x, [-.02, .11, .24, .27, .21, .13, .08], t.ravel()).reshape(t.shape)
    sa, ca = sin(a), cos(a)
    brow = .07 * np.exp(-((t - .46) / .12) ** 2) * np.exp(-((np.abs(ca) - .66) / .22) ** 2)
    nose = .035 * np.exp(-((t - .92) / .05) ** 2) * np.exp(-((np.abs(ca) - .5) / .25) ** 2)
    return HC + np.stack([w * np.sign(ca) * np.abs(ca) ** .85, y, z0 + (h - z0 + 0) * np.abs(sa) ** .80 + brow + nose], -1) * U


g, gu, gc, go = sheet(lambda u, c: hat(c, (1 - u) * pi / 2), 25, 28, lambda u, c: .030 * U * np.minimum(1, 8 * (1 - np.abs(u)) + .35) * np.minimum(1, 8 * np.minimum(c, 1 - c) + .35))
g.col[:, :3] = ramp([(0, B1), (.5, B1), (1, B2)], gc)
g.tint(B0, .75 * smoothstep(np.abs(gu), .30, .08) * smoothstep(gc, .95, .6))
g.tint(B3, .8 * smoothstep(np.abs(gu), .86, .97)); g.tint('#132a63', (~go) * .9)
m.add(g.use('bone'), 'head')
for sg in (1, -1):                                                       # the rolled lip in gold, the teeth that frame the brow
    x = np.linspace(.02, .985, 36)
    P = hat(x, np.full(36, 0 if sg > 0 else pi)); m.add(cord(P, np.tile(A(sg, 0, -.3), (36, 1)), .026 * U, 1, False, None, GOLD, 6), 'head')
    for x, L in ((.965, .13), (.90, .22), (.825, .10), (.75, .085), (.675, .085), (.60, .10)):
        p = hat(np.array(x), np.array(0. if sg > 0 else pi)); k = np.linspace(0, 1, 6)
        T_ = p + np.outer(k * L, A(sg * .10, .10, -1)) * U + np.outer(k ** 2 * L * .25, A(-sg * .2, .6, 0)) * U
        g = tube(T_, U * .030 * (1 - .72 * k) * (.7 + 1.6 * L), 9, 2, sharp=180); g.col[:, :3] = ramp([(0, IV0), (.4, IV1), (1, '#ffffff')], (p[2] - g.v[:, 2]) / (L * U)); m.add(g.use('bone'), 'head')
    # the serpent's own eye: a gold ember under a hard brow
    a0 = .56 if sg > 0 else pi - .56; p = hat(np.array(.50), np.array(a0)); e_ = 1e-2
    fd = unit(hat(np.array(.50 + e_), np.array(a0)) - p); n = unit(np.cross(fd, hat(np.array(.50), np.array(a0 + e_)) - p)); n = n if n[0] * sg > 0 else -n; uv = np.cross(n, fd); uv = uv if uv[2] > 0 else -uv
    m.add(ball((.165 * U, .080 * U, .035 * U), 22, 7).paint('#0a1c48').use('skin').aim(p + n * .012 * U, n, -uv), 'head')
    g = ball((.135 * U, .052 * U, .050 * U), 20, 8); g.col[:, :3] = ramp([(0, '#fffbe0'), (.5, HALO), (1, '#e07a1c')], np.hypot(g.v[:, 0] / (.135 * U), g.v[:, 1] / (.052 * U))); m.add(g.aim(p + n * .024 * U, n, -uv).use('glow:' + HALO), 'head')
    k = np.linspace(-1, 1, 18); q = np.sqrt(np.maximum(1.02 - k ** 2, .02))
    P = p + np.outer(k * .26 - .02, fd) * U + np.outer(.070 - .035 * k ** 2 - .030 * k, uv) * U + np.outer(.040 - .045 * k ** 2, n) * U
    g = sweep(P, unit(n + uv * .6), .052 * q * U, .036 * q * U, -.1, 12); m.add(tone(g, [(0, B0), (.5, B1), (1, B1)]).use('bone'), 'head')
    p = hat(np.array(.945), np.array(1.05 if sg > 0 else pi - 1.05)); m.add(ball((.022 * U, .040 * U, .020 * U), 12, 6).move(*p).paint('#0a1c48').use('skin'), 'head')
    # ivory horns that sweep back like antlers
    P = np.array([(.34, -.02, .60), (.44, .22, .86), (.52, .58, 1.06), (.50, .98, 1.36), (.40, 1.20, 1.74)]) * [sg, 1, 1]
    g = rod(HC + P * U, U * np.array([.105, .100, .082, .058, .022]), 12, 5); g.grad(IV0, IV1, 'y', HC[1], HC[1] + .9 * U); m.add(g.use('bone').surface('growth', 1.6, .8), 'head')
    P = np.array([(.515, .50, 1.02), (.66, .72, 1.04), (.76, 1.02, 1.22)]) * [sg, 1, 1]
    g = rod(HC + P * U, U * np.array([.066, .052, .018]), 10, 4); g.grad(IV0, IV1, 'y', HC[1] + .4 * U, HC[1] + 1.0 * U); m.add(g.use('bone'), 'head')
    m.add(ring(.108 * U, .026 * U, 24, 8, sharp=180).aim(HC + A(sg * .345, 0, .615) * U, A(sg * .3, .55, .8), UP).paint(GOLD).use('metal'), 'head')
    # finned brims like the two points of an admiral's hat
    for k, (d, L, W, z) in enumerate(((A(sg * .62, .80, .50), 1.36, .46, .22), (A(sg * .72, .85, .12), 1.12, .42, .10), (A(sg * .70, .90, -.26), .84, .36, -.02))):
        g = petal(HC + A(sg * .50, .10 + .07 * k, z) * U, d, unit(A(sg * .10, -.75, .55)), L * U, W * U, -10, bud(13, .92, .40, .42), .040 * U, -.22, 16)
        tone(g, [(0, B0), (.35, B1), (1, B2)], P0); g.tint(CO1, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .84, 1.0)), .86, .95) * .95)
        g.tint(B3, .7 * smoothstep(np.abs(g.u), .10, .03) * g.top * smoothstep(g.t, .9, .6)); m.add(g.use('bone'), 'head')
HAIR = ('#7f9cc4', '#dbe7f7', '#ffffff')                                 # sea-white hair from under the hat
kn = hp(0, .52, .02)
m._tail('hair', [kn, kn + A(0, .30, -.20) * U, kn + A(.03, .52, -.85) * U, kn + A(-.05, .55, -1.7) * U, kn + A(.05, .72, -2.5) * U, kn + A(-.03, 1.0, -3.1) * U], .27 * U, HAIR, 3, 5)
m.gorget((B0, B1), 1, high=140.2, point=2.0, wide=1.06)

# ---------------------------------------------------------------- the coat and the breastplate that runs down into the belly of the serpent
wide_ = lambda c: 9.2 - 3.4 * smoothstep(c.z, 121, 103) + 1.0 * smoothstep(c.z, 122, 131) - c.ax
trunk = lambda c: lo(c.z - 97.5, 135.5 - c.z, c.trunk + 1)
m.shell(lambda c: lo(trunk(c), hi(-wide_(c), c.y + 1)), .062, lambda c: ramp([(0, B0), (.6, B1), (1, B1)], (c.z - 95) / 36), GOLD, mat='bone', relax=18, trim_r=.016)
m.shell(lambda c: lo(trunk(c), wide_(c) + 2.2, -c.y + 1), .034, lambda c: ramp([(0, P0), (1, P1)], (c.z - 94) / 32), None, mat='bone', relax=18)
for z0 in (120.0, 113.0, 106.0):                                  # broad plates of the serpent's belly
    m.seam(lambda c, z0=z0: c.z - z0 + .030 * c.ax ** 2, lambda c: lo(wide_(c), -c.y), .036, B2, .012, 'bone')
for z0 in (124.5, 117.5, 110.5):                                         # gold buttons in pairs
    for sg in (1, -1):
        x = sg * float(9.2 - 3.4 * smoothstep(z0, 121, 103) + 1.0 * smoothstep(z0, 122, 131) + 1.9)
        a_ = m.spot(x, z0)
        if a_ is not None:
            m.stick(ball((.050 * U, .050 * U, .024 * U), 12, 5).move(0, 0, .070 * U).paint(GOLD).use('metal'), a_)
p, nn, w = m.spot(0, 125.5)
lens(p + nn * .055 * U, unit(nn + A(0, 0, .12)), .110, 'chest', HALO, 1.25)
# sleeves with wide turned cuffs, gauntlets
m.shell(lambda c: lo((c.up - .20) * 29, (1.05 - c.up) * 29 + 3, c.arm + 1.5), .036, lambda c: ramp([(0, B1), (1, B0)], c.up), None, mat='bone', relax=8)
m.shell(lambda c: lo((c.fo + .02) * 24, (.80 - c.fo) * 24, c.arm), .050, lambda c: ramp([(0, B0), (1, B1)], c.fo / .8), None, mat='bone', relax=8)
m.shell(lambda c: lo((c.fo - .30) * 24 + 1.4 * cos(np.arctan2(c.x * c.q, c.y)), (.74 - c.fo) * 24, c.arm), .085, lambda c: ramp([(0, B2), (1, B1)], (c.fo - .3) / .45), GOLD, mat='bone', trim_r=.015, relax=6,
        lift=lambda c: .080 * smoothstep(c.fo, .72, .30))
m.shell(lambda c: lo((c.fo - .62) * 24, c.hand + 14, (1.40 - c.fo) * 24), .034, lambda c: ramp([(0, P1), (1, P0)], (c.fo - .8) / .6), GOLD, mat='bone', trim_r=.010)
# shoulders: two ribbed domes, like scallop shells, each with a rolled gold rim
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    c = m.P['shoulder'] * [q_, 1, 1]
    for k, (R, ou, dz, tl, cl) in enumerate(((.60, .12, -.20, 1.10, (B0, B1)), (.70, .02, .02, .62, (B1, B2)))):
        e = unit(A(q_ * tl, -.06, .80)); a = np.linspace(0, 2 * pi, 36, endpoint=False); v = np.linspace(.12, 1.30, 7)
        rib = 1 + .036 * cos(a * 9)
        rw = lambda x, d: np.stack([(R - d) * U * sin(x) * cos(a) * (1 + (rib - 1) * x), (R - d) * U * sin(x) * sin(a) * 1.10 * (1 + (rib - 1) * x), np.full(36, (R - d) * U * .80 * cos(x))], 1)
        g = rings([rw(x, 0) for x in v] + [rw(1.32, .02)] + [rw(x, .045) for x in v[::-2]], True)
        x_ = np.concatenate([np.repeat(np.concatenate([v, [1.32], v[::-2]]), 36), [0, 0]]); rb = np.concatenate([np.tile(cos(a * 9), 7 + 1 + len(v[::-2])), [0, 0]])
        g.col[:, :3] = ramp([(0, cl[1]), (.5, cl[0]), (1, cl[0])], x_ / 1.3); g.tint(B3, .40 * smoothstep(rb, .3, 1) * smoothstep(x_, .3, 1.0))
        o = c + A(q_ * ou, 0, dz) * U
        m.add(g.aim(o, e, FRONT).use('bone'), 'upper' + n_)
        P = rw(1.30, -.004); m.add(cord(P, P * [1, 1, .3], .026 * U, 1, True, None, GOLD, 6).aim(o, e, FRONT), 'upper' + n_)
        if k:
            lens(o + e * R * .80 * U * .99, e, .12, 'upper' + n_, HALO)

# ---------------------------------------------------------------- the anchor, held like an axe (his right), metres along the grip
def grip(q):
    g_, ax, pn = m.grip[q]
    side = np.cross(ax, pn)
    return (lambda x, y, z: g_ + side * x + pn * y + ax * z), ax, side, pn


B, ax, side, pn = grip(-1)
m.bone('anchor', B(0, 0, .1), B(0, 0, 1.2), 'hand.R')
F_ = lambda *q: np.array([B(*x) for x in q])
AZ = 1.36                                                               # where the arms meet
g = rod(F_((0, 0, -.62), (0, 0, -.2), (0, 0, .5), (0, 0, AZ)), np.array([.036, .036, .046, .060]), 18, 6)
g.col[:, :3] = ramp([(0, STEEL0), (.45, STEEL0), (1, STEEL1)], ((g.v - B(0, 0, -.62)) @ ax) / 2.0); m.add(g.use('metal'), 'anchor')
th = np.radians(np.linspace(-76, 76, 27)); R = .56
P = np.array([B(R * sin(t), 0, AZ + .06 - R * (1 - cos(t))) for t in th]); k = np.abs(th) / th.max()
g = sweep(P, pn, .075 - .030 * k, .062 - .022 * k, 0, 14, 0, True, .85); g.col[:, :3] = ramp([(0, STEEL1), (.5, STEEL0), (1, STEEL1)], np.abs(g.t * 2 - 1)); m.add(g.use('metal'), 'anchor')
for sg in (1, -1):                                                       # broad palms with a gold rim
    p = P[-1 if sg > 0 else 0]; tn = unit(P[-1] - P[-3]) if sg > 0 else unit(P[0] - P[2]); out_ = unit(side * sg)
    g = petal(p - tn * .17, tn, out_ * 1.0 + ax * .15, .46, .30, -6, bud(14, .80, .25, .36), .040, -.16, 16)
    tone(g, [(0, STEEL0), (1, STEEL1)], STEEL0); g.tint(GOLD, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .88, 1)), .78, .90)); m.add(g.use('metal'), 'anchor')
g = ball((.11, .11, .11), 18, 10); m.add(g.aim(B(0, 0, AZ + .05), ax, pn).paint(GOLD).use('metal'), 'anchor')
for sg in (1, -1):
    lens(B(0, sg * .105, AZ + .05), pn * sg, .17, 'anchor', GL)
m.add(rod(F_((-.22, 0, .60), (0, 0, .62), (.22, 0, .60)), np.array([.024, .036, .024]), 14, 5).paint(GOLD).use('metal'), 'anchor')
for sg in (1, -1):
    m.add(ball(.042, 14, 9).move(*B(sg * .235, 0, .60)).paint(GOLD).use('metal'), 'anchor')
for z in (.20, -.22, -.58):
    m.add(ring(.052, .016, 24, 8, sharp=180).aim(B(0, 0, z), ax, side).paint(GOLD).use('metal'), 'anchor')
m.add(ring(.085, .022, 28, 10, sharp=180).aim(B(0, 0, -.70), pn, ax).paint(GOLD).use('metal'), 'anchor')
CH = m.chain('chain', [B(0, 0, -.78), B(0, 0, -.98), B(0, 0, -1.18), B(0, 0, -1.38)], 'anchor')
for k in range(9):                                                       # a short end of chain
    g = ring(.036, .012, 14, 5, sharp=180).scale(1, 1.45, 1).aim(B(0, 0, -.80 - .068 * k), pn if k % 2 else side, ax)
    m.add(g.paint(STEEL1).use('metal'), CH[min(k // 3, 2)])
m.soft.append(dict(bones=CH, w=.45, z=.25, amp=4, phase=.4, most=80))

# ---- the sabre: a blade of clear water in a coral guard (his left)
B, ax, side, pn = grip(1)
m.bone('sabre', B(0, 0, .1), B(0, 0, 1.3), 'hand.L')
F_ = lambda *q: np.array([B(*x) for x in q])
m.add(rod(F_((0, 0, -.13), (0, 0, .12)), .026, 16).paint(B0).use('skin'), 'sabre')
m.add(ball(.044, 16, 10).move(*B(0, 0, -.16)).paint(GOLD).use('metal'), 'sabre')
m.add(lathe([(0, -.02), (.10, -.01), (.125, .015), (.10, .035), (0, .04)], 30, 3, 180).aim(B(0, 0, .13), ax, side).paint(GOLD).use('metal'), 'sabre')
for k, (a_, r_) in enumerate(((-.5, .017), (.0, .021), (.5, .017))):      # coral branches guard the fist
    Q = [B(.13 * cos(a_) * x, .13 * sin(a_) * x, z) for x, z in ((.55, .14), (1.25, .06), (1.35, -.05), (.75, -.15), (.2, -.16))]
    g = rod(np.array(Q), r_ * np.array([1, 1, .9, .8, .7]), 9, 4); g.grad(CO0, CO2, 'z'); m.add(g.use('bone'), 'sabre')
z = np.linspace(0, 1, 26)
P = np.array([B(-.02 - .30 * q ** 2.0, 0, .15 + 1.52 * q) for q in z])
g = sweep(P, pn, .062 * np.sqrt(np.maximum(1 - z ** 5, .002)) * (1 + .25 * sin(pi * z ** 1.5)), .017 * np.sqrt(np.maximum(1 - z ** 4, .01)), 0, 16, 0, True, .9)
g.col[:, :3] = ramp([(0, '#2f7fd8'), (.35, '#6fc6f5'), (1, '#f2fdff')], g.t); g.tint('#ffffff', smoothstep(-g.u, .45, .9) * .9); g.tint('#3f9fe6', smoothstep(np.abs(g.u - .15), .22, .08) * .55)
m.add(g.use('bone').surface('smooth'), 'sabre')

# ---------------------------------------------------------------- the serpent: a curve from the tail (0) to the hips (1)
ND = 260
SS = np.linspace(0, 1, ND)
rad = lambda s: np.interp(s, np.linspace(0, 1, 60), pchip([0, .08, .28, .50, .74, .90, 1.0], [.045, .13, .30, .36, .355, .325, .285], np.linspace(0, 1, 60)))
HIPZ = m.P['hips'][2]
HIPS = m.P['hips'].copy()


def path(pts):
    f = spline(np.array(pts, float), 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))])
    x = np.linspace(0, d[-1], ND)
    P = np.stack([np.interp(x, d, f[:, k]) for k in range(3)], 1)
    for _ in range(6):
        P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    return P


def coil(R1, R2, top, neck, turns=1.62, start=1.42, tail=.75):
    """The coils end at the back; then the points `neck` up to the hips. The tail lifts off the ground outside."""
    n = int(turns * 12) + 1
    out = []
    for i in range(n):
        t = i / (n - 1)
        th = math.radians(196 - 360 * turns * (1 - t))
        k = float(smoothstep(t, .40, .72))
        R = R1 * (1 - k) + R2 * k + (start - 1) * R1 * (1 - float(smoothstep(t, .05, .30)))
        z = (.16 + .20 * float(smoothstep(t, 0, .25))) * (1 - k) + top * k + tail * max(0, 1 - t / .16) ** 1.6
        out.append((R * sin(th), -R * cos(th), z))
    return path(out + list(neck))


def rise(hip, back=(.0, .10), lean=0.0):
    """The last stretch: from the coil at the back up into the hips."""
    x, y, z = hip
    return [(-.40, .56, 1.12 + .10 * (z - 2.2)), (-.17 + x * .3, .30 + back[1] + .25 * y, 1.16 + .30 * (z - 1.16)), (x * .7, .08 + back[1] * .6 + .62 * y, 1.16 + .66 * (z - 1.16)), (x, y + lean * .5, z - .14), (x, y, z + .13)]


H0 = (0, float(HIPS[1]), float(HIPZ))
TOPS = dict(idle=H0, rear=(.0, .42, HIPZ + .22), strike=(-.10, -1.22, 1.62), guard=(.0, .16, HIPZ - .34), curl=(.0, .10, HIPZ - .74), high=(.0, .10, HIPZ + .16))
SHAPES = dict(idle=coil(1.03, .84, .97, rise(TOPS['idle'])), rear=coil(1.03, .84, .97, rise(TOPS['rear'], (0, .22))), high=coil(1.03, .84, .97, rise(TOPS['high'])),
              strike=coil(1.06, .86, .95, [(-.44, .62, 1.10), (-.36, .22, 1.36), (-.22, -.30, 1.62), (-.14, -.82, 1.70), (-.10, -1.12, 1.66), (-.10, -1.34, 1.60)]),
              guard=coil(.98, .80, .95, rise(TOPS['guard'])), curl=coil(.96, .78, .92, rise(TOPS['curl']), start=1.25, tail=.35))


def frames(P):
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out = P * [1, 1, 0]; q = np.linalg.norm(out, axis=1, keepdims=True); out = out / (q + .15)
    k = (1 - smoothstep(SS, .66, .84))[:, None]
    ref = A(0, 0, 1) + out * .75 * k + np.outer(np.maximum(T[:, 2], 0) * 2.4 * (1 - k[:, 0]), A(0, 1, 0))
    D = ref - T * (ref * T).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True)
    return T, np.cross(T, D), D


NB = 26
SN = np.linspace(0, 1, NB) ** .92
Q0 = SHAPES['idle']
T0, S0, D0 = frames(Q0)
at_ = lambda X, s: np.stack([np.interp(s, SS, X[:, k]) for k in range(3)], -1)
un = lambda X: X / np.linalg.norm(X, axis=-1, keepdims=True)
BM = []
for i, s in enumerate(SN):
    p, t, d = at_(Q0, s), unit(at_(T0, s)), at_(D0, s); d = unit(d - t * (d @ t))
    BM.append(np.stack([t, np.cross(t, d), d], 1)); m.bone(f'b{i}', p, p + t * .15, 'root')


def bw(s):
    f = np.interp(np.asarray(s, float), SN, np.arange(NB)); W = {}
    for i in range(NB):
        d = np.clip(1 - np.abs(f - i), 0, 1)
        if d.max() > 0:
            W[f'b{i}'] = .5 * d + .5 * smoothstep(d, 0, 1)
    t = sum(W.values())
    return {k: v / t for k, v in W.items()}


def lay(g, s):
    g.w = ('map', bw(s), 0)
    return m.add(g)


def on(s, b, off=0.0):
    """Point and normal of the serpent's skin: s along, b radians round from the ridge of its back."""
    s, b, off = np.broadcast_arrays(*(np.asarray(v, float) for v in (s, b, off)))
    p, si, d = at_(Q0, s), un(at_(S0, s)), un(at_(D0, s))
    n = si * sin(b)[..., None] + d * cos(b)[..., None]
    return p + n * (rad(s) + off)[..., None], n


LEN = np.linalg.norm(np.diff(Q0, axis=0), axis=1).sum()
ns, nb_ = 144, 28
s = np.linspace(0, 1, ns); b = np.linspace(-pi, pi, nb_, endpoint=False)
NP = 36                                                                 # belly plates
saw = lambda s, b: .016 * (((s * NP) % 1) ** .8 - .5) * smoothstep(np.abs(b), 2.05, 2.25)
G = [on(np.full(nb_, x), b, saw(np.full(nb_, x), b))[0] for x in s]
g = rings(G, True)
sv, bv = np.concatenate([np.repeat(s, nb_), [0, 1]]), np.concatenate([np.tile(b, ns), [pi, pi]]); ab = np.abs(bv)
g.col[:, :3] = ramp([(0, B0), (.22, B0), (.50, B1), (.63, B2), (.665, B2), (.69, P1), (1, P1)], ab / pi)
g.tint(P0, .85 * smoothstep(ab, 2.0, 2.25) * smoothstep((sv * NP) % 1, .30, .02)); g.tint(P0, .85 * smoothstep(ab, 2.0, 2.25) * smoothstep((sv * NP) % 1, .92, 1))
sd_ = (sv * 20) % 1; g.tint(B2, .50 * smoothstep(np.abs(sd_ - .5 - .10 * cos(ab * 2)), .42, .10) * smoothstep(ab, 1.75, 1.2) * smoothstep(ab, .25, .8))      # broad pale bands across the flank
g.p0 = np.stack([bv * .34, sv * LEN, 0 * sv], 1)
lay(g.use('skin').surface('smooth'), sv)
q = np.linspace(.06, .97, 96)
for sg in (1, -1):                                                       # a gold line between back and belly
    p, n = on(q, np.full(96, sg * 2.09), .004); lay(cord(p, n, .013 * np.minimum(1, rad(q) / .2), .8, False, None, GOLD, 5), np.concatenate([np.repeat(q, 5), [q[0], q[-1]]]))
for x in np.linspace(.17, .79, 10):                                      # a few lights along the flank
    for sg in (1, -1):
        p, n = on(x, sg * 1.30); t2 = unit(at_(T0, x)); r = .030 + .10 * float(rad(x)) * .35
        for gg in (ring(1.0, .17, 16, 5, sharp=180).scale(r * 1.12, r * 1.6, r).paint(GOLD).use('metal').aim(p + n * .004, n, -t2),):
            lay(gg, np.full(len(gg.v), x))
        gg = ball((r, r * 1.5, .022), 14, 5); gg.col[:, :3] = ramp([(0, '#ffffff'), (.45, '#d6fbff'), (1, '#35b4e0')], np.hypot(gg.v[:, 0] / r, gg.v[:, 1] / r / 1.5)); gg.aim(p + n * .004, n, -t2).use('glow:' + GL); lay(gg, np.full(len(gg.v), x))
nf = 84                                                                 # the fin along the ridge: scalloped between rays, coral at the edge
q = np.linspace(.02, .74, nf); hf = .21 * smoothstep(q, 0, .12) * smoothstep(q, .75, .60) * (.80 + .20 * np.abs(cos(q * pi * 24)) ** .8) + .01; rows = []
for sd in (1, -1):
    for k in np.linspace(0, 1, 5) if sd > 0 else np.linspace(1, 0, 5):
        rows.append(on(q, sd * .009 * (1.15 - k) / (rad(q) + hf * k), -.02 + (hf + .02) * k)[0])
g = _stitch([r for r in np.array(rows).transpose(1, 0, 2)], True, 180)
kk = np.concatenate([np.tile(np.concatenate([np.linspace(0, 1, 5), np.linspace(1, 0, 5)]), nf), [0, 0]]); qq = np.concatenate([np.repeat(q, 10), [q[0], q[-1]]])
g.col[:, :3] = ramp([(0, B0), (.3, B1), (.80, B2), (.88, CO1), (1, CO1)], kk); g.tint(B3, .5 * smoothstep(np.abs(cos(qq * pi * 24)), .86, 1) * smoothstep(kk, .8, .6)); lay(g.use('skin'), qq)
p, t, d = at_(Q0, .004), unit(at_(T0, .02)), at_(D0, .02); sd = unit(np.cross(t, d))         # the fluke
for sg in (1, -1):
    for k, (sp, L, W) in enumerate(((.95, .78, .40), (.30, .56, .30))):
        g = petal(p + t * .06, -t * .8 + sd * sg * sp, d, L, W, 12, bud(14, .82, .35, .45), .040, -.20, 16)
        tone(g, [(0, B0), (.4, B1), (1, B2)], P0); g.tint(CO1, smoothstep(np.maximum(np.abs(g.u), smoothstep(g.t, .82, 1)), .80, .93)); g.tint(B3, .6 * smoothstep(np.abs(g.u), .10, .03) * g.top); lay(g.use('skin'), np.zeros(len(g.v)))
m.add(ring(.065, .020, 24, 8, sharp=180).aim(p + t * .06, t, d).paint(GOLD).use('metal').copy(), 'b0')

def hats(x, nodes):
    f = np.clip(np.interp(x, nodes, np.arange(len(nodes))), 0, len(nodes) - 1)
    out = []
    for i in range(len(nodes)):
        d = np.clip(1 - np.abs(f - i), 0, 1)
        out.append(.5 * d + .5 * smoothstep(d, 0, 1))
    return np.array(out) / np.sum(out, 0)




# ---------------------------------------------------------------- nets: cloth and sails on a grid of bones that is laid into any mixture of shapes
class Net:
    """shapes: {name: fn(a, r) -> points in the rest space of the parent}; a, r run 0..1 over the sheet. hold: how much each shape follows the lean of the body."""

    def __init__(n, name, shapes, NA, NR, parent, pivot, hold, sway=.05, heavy=.42):
        n.name, n.shapes, n.NA, n.NR, n.parent, n.pivot, n.hold, n.sway, n.heavy = name, shapes, np.array(NA), np.array(NR), parent, np.asarray(pivot, float), hold, sway, heavy
        n.rest, n.mem = next(iter(shapes)), {}
        n.nodes = {}
        for i, a in enumerate(NA):
            for j, r in enumerate(NR):
                p, dr, da = n.node(n.rest, a, r)
                n.nodes[m.bone(f'{name}{i}{j}', p, p + dr * .12, parent)] = (a, r, np.stack([dr, da, np.cross(dr, da)], 1))

    def node(n, k, a, r):
        if (k, a, r) not in n.mem:
            fn, e = n.shapes[k], .02
            dr = unit(fn(a, min(r + e, 1)) - fn(a, max(r - e, 0))); da = fn(min(a + e, 1), r) - fn(max(a - e, 0), r)
            n.mem[k, a, r] = fn(a, r), dr, unit(da - dr * (da @ dr))
        return n.mem[k, a, r]

    def weights(n, a, r):
        ha, hr = hats(np.asarray(a, float), n.NA), hats(np.asarray(r, float), n.NR)
        return {f'{n.name}{i}{j}': ha[i] * hr[j] for i in range(len(n.NA)) for j in range(len(n.NR))}

    def add(n, g, a, r):
        g.w = ('map', {b: v for b, v in n.weights(a, r).items() if v.max() > .003}, 0)
        return m.add(g)

    def line(n, a, r, rad_, col, off=0.0, sides=6, mat='metal', flat_=.85):
        """A cord laid on the sheet along (a, r)."""
        a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float)); fn = n.shapes[n.rest]; e = .01
        N = np.cross(fn(a, np.clip(r + e, 0, 1)) - fn(a, np.clip(r - e, 0, 1)), fn(np.clip(a + e, 0, 1), r) - fn(np.clip(a - e, 0, 1), r)); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        N *= n.side
        c = cord(fn(a, r) + N * off, N, rad_, flat_, False, None, col, sides, mat)
        return n.add(c, np.concatenate([np.repeat(a, sides), [a[0], a[-1]]]), np.concatenate([np.repeat(r, sides), [r[0], r[-1]]]))

    def skin_(n, na, nr, th, paint, side=1):
        """The sheet itself; paint(a, r, outer) -> colours. side: which way is out."""
        n.side = side
        g, u, c, o = sheet(lambda u, c: n.shapes[n.rest]((u + 1) / 2, c), na, nr, lambda u, c: th((u + 1) / 2, c))
        a = (u + 1) / 2; k = len(g.v) // 2; A0 = g.v[:k] - g.v[k:]; fn = n.shapes[n.rest]; e = .01
        N = np.cross(fn(a[:k], np.clip(c[:k] + e, 0, 1)) - fn(a[:k], np.clip(c[:k] - e, 0, 1)), fn(np.clip(a[:k] + e, 0, 1), c[:k]) - fn(np.clip(a[:k] - e, 0, 1), c[:k])) * side
        first = (A0 * N).sum() > 0
        g.col[:, :3] = paint(a, c, o if first else ~o)
        return n.add(g.use('cloth').surface('smooth'), a, c)

    def live(n, mix_, L, ripple=0.0, loop=False):
        x = sorted(mix_); ks = {k for v in mix_.values() for k in v}; st = {}

        def run(a, f):
            w = {k: float(pchip(x, [mix_[t].get(k, 0) for t in x], float(f))) if len(x) > 1 else mix_[x[0]].get(k, 0) for k in ks}
            t = sum(w.values()); w = {k: v / t for k, v in w.items() if v > 1e-4}
            C = a.d(n.parent); q0 = C.to_quaternion(); fwd = q0 @ Vector((0, -1, 0)); q1 = Quaternion((0, 0, 1), math.atan2(fwd.x, -fwd.y)); base = C @ Vector(n.pivot)
            hold = sum(v * n.hold.get(k, .5) for k, v in w.items())
            for b, (u, r, M0) in n.nodes.items():
                P = D1 = D2 = 0
                for k, v in w.items():
                    p, dr, da = n.node(k, u, r); P, D1, D2 = P + v * p, D1 + v * dr, D2 + v * da
                ph = 2 * pi * (f / L if loop else f / 50) - 2.4 * r - 1.1 * u + (.5 if n.name.endswith('R') else 0)
                N = np.cross(D1, D2); N /= np.linalg.norm(N) + 1e-9; amp = (n.sway + (ripple(f) if callable(ripple) else ripple)) * r ** 1.3
                P = P + N * amp * sin(ph); D1 = unit(D1 - N * cos(ph) * 1.6 * amp); D2 = unit(D2 - D1 * (D2 @ D1))
                qt = q0.slerp(q1, float(smoothstep(r, 0, .35) * (1 - hold)))
                T = base + qt @ (Vector(P) - Vector(n.pivot))
                if not loop:
                    if b not in st or f == 0:
                        st[b] = (T.copy(), Vector((0, 0, 0)))
                    else:
                        pos, vel = st[b]; k_ = float(1.25 - n.heavy * 1.9 * r)
                        for _ in range(4):
                            vel = vel + (k_ * k_ * (T - pos) - 2 * .62 * k_ * vel) / 4; pos = pos + vel / 4
                        st[b] = (pos, vel)
                    T = T.lerp(st[b][0], float(smoothstep(L - f, 0, 10)))
                a.put(b, T, qt @ Matrix((np.stack([D1, D2, np.cross(D1, D2)], 1) @ M0.T).tolist()).to_quaternion())
        return run


# ---- the coat: it spreads over the coils like the hull of a ship, in four lapped strakes
WZ = float(m.M(A(0, 0, 1.035))[2]); WY = float(m.torso(pi, 103)[1] + m.torso(0., 103)[1]) / 2
LAP = 4


def hull(zh, Rh, gap0=.80, gap1=1.75, back=.10, drag=(0, 0), tight=1.0):
    def fn(a, r):
        a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
        gp = gap0 + (gap1 - gap0) * r ** .8
        th = gp / 2 + a * (2 * pi - gp)
        R = .325 + (Rh - .325) * (.58 * r + .42 * r ** 2.2 + .13 * sin(pi * np.clip(r, 0, 1)) * np.maximum(-cos(th), 0) ** 1.5) + .030 * cos(th * 7) * smoothstep(r, .25, 1)
        z = WZ + (zh - WZ) * (1.30 * r - .30 * r ** 3) + .10 * r * np.cos(th) * 1.0 + .10 * r ** 3 * (np.abs(2 * a - 1) ** 6)      # the bow edges sheer up like a prow
        return np.stack([R * sin(th) * 1.0, WY - R * cos(th) * (.92 + .10 * r) + back * r + drag[0] * r ** 1.2, z + drag[1] * r ** 1.4], -1)
    return fn


COAT = Net('coat', dict(idle=hull(1.14, 1.40), trail=hull(WZ - .62, 1.05, .9, 1.9, .1, (1.15, .10)), close=hull(1.56, 1.42, .6, 1.0), low=hull(1.96, 1.44, .6, 1.2), flare=hull(1.36, 1.62, .8, 2.0)), np.linspace(0, 1, 7), (.03, .5, 1.0), 'hips', (0, WY, WZ),
           dict(idle=.15, trail=.85, close=.1, low=.1, flare=.2), .030, .40)


def coat_paint(a, r, o):
    k = (r * LAP) % 1
    c = ramp([(0, B0), (.35, B1), (1, B1)], r) * (1 - .28 * smoothstep(k, .22, .0)[:, None] * (r > .1)[:, None])
    c = c * (1 - .55 * smoothstep(k, .7, 1)[:, None]) + rgb(B2) * .55 * smoothstep(k, .7, 1)[:, None]
    i = ramp([(0, CO0), (.6, CO1), (1, CO1)], r)
    return np.where(o[:, None], c, i)


COAT.skin_(57, 17, lambda a, r: .5 * (.030 + 0 * a), coat_paint, 1)
u = np.linspace(0, 1, 66)
if (np.cross(COAT.shapes['idle'](.5, .52) - COAT.shapes['idle'](.5, .48), COAT.shapes['idle'](.52, .5) - COAT.shapes['idle'](.48, .5)))[1] < 0:
    COAT.side = -1
COAT.line(u, 1.0, .028, GOLD, 0, 7)
COAT.line(u, .748, .013, GOLD, .020, 5)
for e in (0, 1):
    COAT.line(np.full(34, e), np.linspace(.01, 1, 34), .024, GOLD, 0, 7)
    COAT.line(np.full(30, .035 if e == 0 else .965), np.linspace(.05, .93, 30), .009, GOLD, .020)
for x in np.linspace(.09, .91, 9):                                      # lanterns of the drowned fleet, like lit ports in the hull
    p, dr, da = COAT.node('idle', x, .872); n_ = np.cross(dr, da) * COAT.side; rr = .052
    for gg in (ring(rr * 1.12, rr * .24, 16, 5, sharp=180).aim(p + n_ * .022, n_, -dr).paint(GOLD).use('metal'), ball((rr, rr, .026), 14, 5)):
        if gg.mat == 'skin':
            gg.col[:, :3] = ramp([(0, '#fffbe6'), (.5, '#ffdf8a'), (1, '#f09a2c')], np.hypot(gg.v[:, 0], gg.v[:, 1]) / rr); gg.aim(p + n_ * .020, n_, -dr).use('glow:#ffd98a')
        COAT.add(gg, np.full(len(gg.v), x), np.full(len(gg.v), .872))
# the sign of the fleet on the back: an anchor inside a broken ring, in raised gold
E_ = lambda x, y: (np.clip(.5 + np.asarray(x) * .115, 0, 1), np.clip(.405 - np.asarray(y) * .30, 0, 1))
t = np.linspace(0, 1, 23)
for sg in (1, -1):
    COAT.line(*E_(sg * .95 * sin(pi * (.06 + .88 * t)), .95 * cos(pi * (.06 + .88 * t))), .021, GOLD, .022, 5)
    COAT.line(*E_(sg * .52 * sin(pi / 2 * t[::2]), -.10 - .42 * cos(pi / 2 * t[::2])), .018 * (1 - .4 * t[::2]) * 1.4, GOLD, .022, 5)
COAT.line(*E_(0 * t, .62 - 1.14 * t), .026, GOLD, .022, 5); COAT.line(*E_(.30 * (2 * t - 1), .34 + 0 * t), .021, GOLD, .022, 5)
# a sash of coral red and a belt over the seam
for z0, col in ((101.5, CO0), (99.2, CO1)):
    a_ = np.linspace(-pi, pi, 44, endpoint=False); P = m.torso(a_, z0 + 1.0 * sin(a_), .125 * U); N = P - P.mean(0); N[:, 2] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True)
    m.add(cord(P, N, .080 * U, .55, True, None, col, 8, 'cloth'), 'hips')
fp = m.torso(0., 100.5, .19 * U); lens(fp, FRONT, .15, 'hips', GL, 1.0)
# a tabard of the fleet over the belly, and one end of the sash beside it
for k, (dx, L, wd, col, off) in enumerate(((0, .80, .185, (B0, B1, B1), .0), (.25, .58, .070, (CO0, CO1, CO1), .02))):
    b0 = m.torso(math.asin(min(dx / .36, .9)), 99.5, .150 * U)
    m.bone(f'sash{k}', b0, b0 + A(0, -.02, -L * .5), 'hips'); m.bone(f'sash{k}b', b0 + A(0, -.02, -L * .5), b0 + A(0, -.04, -L), f'sash{k}')
    m.soft.append(dict(bones=[f'sash{k}', f'sash{k}b'], w=.7, amp=2.0, phase=k, most=14))
    q = np.linspace(0, 1, 18); P = b0 + np.stack([dx * .35 * q, -.05 * sin(pi * q * .7) - .02, -L * q], 1)
    w = wd * (.78 + .30 * q) * (np.sqrt(np.maximum(1 - np.maximum((q - .74) / .26, 0) ** 2.2, .004)) if k == 0 else 1)
    g = sweep(P, FRONT, w, .011, -.16, 20); g.col[:, :3] = ramp([(0, col[0]), (.4, col[1]), (1, col[2])], g.t); W2_ = lambda t: (lambda u2: {f'sash{k}': 1 - u2, f'sash{k}b': u2})(smoothstep(t, .35, .7))
    if k:
        g.tint(GOLD, smoothstep(g.t, .93, .95))
    g.w = ('map', W2_(g.t), 0); m.add(g.use('cloth'))
    if not k:
        for f_, rr in ((1.0, .015), (.80, .007)):
            e = 18 if f_ == 1 else 16; zf = lambda x: FRONT * (.012 + .16 * w * (x * x - .5) * 1.0)[:, None] * np.array(1.0)
            Lp = P - np.outer(w * f_, [1, 0, 0]) + np.outer(.013 - (-.16) * w * -(f_ ** 2 - .5), FRONT); Rp = P + np.outer(w * f_, [1, 0, 0]) + np.outer(.013 - (-.16) * w * -(f_ ** 2 - .5), FRONT)
            Q = np.vstack([Lp[:e], Rp[:e][::-1]]); t_ = np.concatenate([q[:e], q[:e][::-1]]); c = cord(Q, FRONT, rr, 1, False, None, GOLD, 6); c.w = ('map', W2_(np.concatenate([np.repeat(t_, 6), [0, 0]])), 0); m.add(c)
        o = P[9] + FRONT * .030                                          # the broken ring once more, small, round a drop of light
        for sg in (1, -1):
            t = np.linspace(.35, pi - .35, 14); c = cord(o + np.stack([sg * .085 * sin(t), 0 * t, .085 * cos(t)], 1), FRONT, .011, 1, False, None, GOLD, 6); c.w = ('map', {f'sash{k}': np.full(len(c.v), .6), f'sash{k}b': np.full(len(c.v), .4)}, 0); m.add(c)
        g = ball((.034, .012, .048), 12, 7).move(*o); g.col[:, :3] = ramp([(0, '#37b6e6'), (1, '#e8ffff')], (g.v[:, 2] - o[2]) / .096 + .5); g.w = ('map', {f'sash{k}': np.full(len(g.v), .6), f'sash{k}b': np.full(len(g.v), .4)}, 0); m.add(g.use('glow:' + GL))

# ---- the sail at his back: five spars a side with a skin between them
SZ, SY = float(m.M(A(0, 0, 1.30))[2]), float(m.torso(pi, 128)[1])
SPAN = [1.08, 1.42, 1.62, 1.46, 1.02]


def sail(q, a0, a1, back=.35, curl=.25, scale=1.0, front=0.0):
    def fn(a, r):
        a, r = np.broadcast_arrays(np.asarray(a, float), np.asarray(r, float))
        ln = np.interp(a, np.linspace(0, 1, 41), pchip([0, .25, .5, .75, 1], SPAN, np.linspace(0, 1, 41))) * scale
        dip = .17 * sin(pi * ((a * 4) % 1)) ** 2 * smoothstep(r, .2, 1)
        R = .06 + ln * r * (1 - dip)
        th = np.radians(a0 + (a1 - a0) * a) - curl * r ** 1.6 * (.4 + .6 * a)
        x = R * cos(th); y = back * (.35 * r + .65 * r ** 2) * ln + .07 * sin(pi * ((a * 4) % 1)) * r
        if front:                                                        # folded round before the body
            an = x / .95 * front; x, y = .95 * sin(an) + .25 * r, y * (1 - front) + .95 * (cos(an) - 1) * 1.45 - .25 * r * front
        return np.stack([q * (.10 + .10 * a + x), SY + .10 + y, SZ + .16 - .42 * a + R * sin(th)], -1)
    return fn


def sail_paint(a, r, o):
    k = np.abs(((a * 4) % 1) - .5) * 2                                    # 1 on a spar
    c = ramp([(0, B0), (.38, B1), (.76, B2), (.90, B2), (.945, CO1), (1, CO1)], r)
    c = c * (1 - .35 * smoothstep(k, .8, .2)[:, None] * smoothstep(r, .85, .5)[:, None]) + rgb(B2) * .35 * smoothstep(k, .8, .2)[:, None] * smoothstep(r, .85, .5)[:, None]
    return c


SAIL = {}
for q_, s_ in ((1, 'L'), (-1, 'R')):
    S_ = SAIL[s_] = Net('sail' + s_, dict(idle=sail(q_, 78, -14), wide=sail(q_, 74, -26, .18, .08, 1.06), fold=sail(q_, 74, 30, .95, .35, .92), wrap=sail(q_, 48, -44, .10, .10, 1.02, 1.0)), (0, .25, .5, .75, 1), (.05, .5, 1.0), 'chest', (0, SY + .10, SZ),
                        dict(idle=.75, wide=.85, fold=.6, wrap=.6), .035, .36)
    S_.skin_(45, 14, lambda a, r: .5 * (.022 - .010 * r), sail_paint, 1)
    for i in range(5):                                                   # spars of ivory, gold at the root, round at the tip
        rr = np.linspace(.0, 1.0, 17); fn = S_.shapes['idle']; P = fn(np.full(17, i / 4), rr); tip = P[-1] + unit(P[-1] - P[-3]) * .11; P = np.vstack([P, tip])
        g = tube(P, np.append(.034 * (1 - .55 * rr), .008), 8, 1, sharp=180); g.col[:, :3] = ramp([(0, IV0), (.4, IV1), (1, IV1)], np.clip(np.linalg.norm(g.v - P[0], axis=1) / 1.5, 0, 1))
        rv = np.clip(np.linalg.norm(g.v - P[0], axis=1) / np.linalg.norm(P[-2] - P[0]), 0, 1); S_.add(g.use('bone'), np.full(len(g.v), i / 4), rv)
        rg = ring(.040, .013, 14, 5, sharp=180).aim(P[3], unit(P[4] - P[2]), UP).paint(GOLD).use('metal'); S_.add(rg, np.full(len(rg.v), i / 4), np.full(len(rg.v), .2))
    for i in range(4):                                                   # one great eye in every field, as on the fins of the serpent
        p, dr, da = S_.node('idle', (i + .5) / 4, .60)
        for sd in (1, -1):
            n_ = np.cross(dr, da) * sd; rr = .075 if i in (1, 2) else .058
            for gg in (ring(rr * 1.15, rr * .16, 18, 4, sharp=180).aim(p + n_ * .024, n_, dr).paint(GOLD).use('metal'), ball((rr, rr, .020), 16, 4)):
                if gg.mat == 'skin':
                    gg.col[:, :3] = ramp([(0, '#eaffff'), (.45, GL), (1, '#1f8fd0')], np.hypot(gg.v[:, 0], gg.v[:, 1]) / rr); gg.aim(p + n_ * .020, n_, dr).use('glow:' + GL)
                S_.add(gg, np.full(len(gg.v), (i + .5) / 4), np.full(len(gg.v), .60))

m.add(lathe([(0, -.03), (.15, -.03), (.20, .0), (.17, .035), (.10, .05), (0, .055)], 28, 2, 180).aim((0, SY + .13, SZ - .04), (0, 1, .1), UP).paint(GOLD).use('metal'), 'chest'); lens((0, SY + .18, SZ - .035), (0, 1, .1), .22, 'chest', GL)
# ---------------------------------------------------------------- the broken ring of the fused: two halves of a ship's wheel in gold light
HR = .66
HO = HC + A(0, .52, .10) * [1, U, 1] * [1, 1, 1]
for sg, s_ in ((1, 'L'), (-1, 'R')):
    m.bone('halo' + s_, HO, HO + A(0, 0, .2), 'chest')
    th = np.radians(np.linspace(8, 172, 36)); C_ = lambda R, t: HO + np.stack([sg * R * sin(t), 0 * t, R * cos(t)], -1)
    N_ = np.stack([sg * sin(th), 0 * th, cos(th)], -1); e = np.minimum(1, .30 + 6 * np.minimum(np.linspace(0, 1, 36), np.linspace(1, 0, 36)))
    m.add(cord(C_(HR, th), N_, .021 * e, 1, False, None, HALO, 8, 'glow:' + HALO), 'halo' + s_)
    m.add(cord(C_(HR * .86, th), N_, .015 * e, 1, False, None, GOLD, 7, 'metal'), 'halo' + s_)
    for d in (26, 58, 90, 122, 154):
        t = np.radians(d); o = A(sg * sin(t), 0, cos(t))
        m.add(rod(HO + np.outer([HR * .84, HR, HR * 1.12, HR * 1.24, HR * 1.30], o), np.array([.014, .024, .016, .030, .012]), 7, 2).paint(GOLD).use('metal'), 'halo' + s_)
C_REST = {}


# ---------------------------------------------------------------- effects
W0, W1, W2 = '#ffffff', '#8fe9ff', '#2b86e6'


def fxb(n, p=(0, 0, 0), d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def water(rows, al, foam=.16, c=(W0, W1, W2), closed=False):
    """A sheet of water: rows from its crest (0) to its foot (1); white crisp crest, clear body. al(t, k) -> alpha along t and down k."""
    R = np.asarray(rows, float)
    n, k = R.shape[:2]
    K, T_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k), indexing='ij')
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    cl = ramp([(0, c[0]), (foam, c[0]), (foam + .10, c[1]), (1, c[2])], K.ravel())
    return Geo(R.reshape(-1, 3), f, np.column_stack([cl, np.clip(al(T_.ravel(), K.ravel()), 0, 1)]), mat='fx', sharp=180)


def crown(n, R, H_, seed=0, tilt=.62):
    """A splash about +Z: one ring of water whose lip rises in n rounded tongues, tall and short, and leans outwards."""
    k = n * 6
    a = np.linspace(0, 2 * pi, k, endpoint=False)
    w = np.abs(cos(a * n / 2))
    rnd = np.random.default_rng(seed)
    tall = np.array([.72, 1.0, .62, .9])[(np.round(a * n / (2 * pi)).astype(int)) % 4] * (1 + .10 * np.interp(a, np.linspace(0, 2 * pi, 7), rnd.uniform(-1, 1, 7)))
    h = H_ * (.36 + .64 * tall * w ** 2)
    rows = []
    for q in np.linspace(1, 0, 7):
        z = h * q * (1 - .20 * q ** 3)
        rr = R + h * tilt * q ** 1.8
        rows.append(np.stack([rr * cos(a), rr * sin(a), z], 1))
    return water(rows, lambda T_, K: np.where(K < .14, 1, .82 - .62 * K), .13, closed=True)



END = A(-.12, -3.62, 0)
cv = crescent(1.0, -50, 128, .30, (W0, W1, W2), 44)                       # the path of the anchor through the water
ARC = A(-.18, -1.75, 1.95)
fxb('fx_arc', ARC); cv.v = np.stack([.0 * cv.v[:, 0], cv.v[:, 0], cv.v[:, 1]], 1) * 1.95 + ARC; m.add(cv, 'fx_arc')
for sg in (1, -1):
    c2 = crescent(1.0, -30, 122, .16, (W0, HALO, '#ff9a4a'), 36); c2.v = np.stack([sg * .10 + 0 * c2.v[:, 0], c2.v[:, 0], c2.v[:, 1]], 1) * 1.80 + ARC; m.add(c2, 'fx_arc')


def big_anchor(k=1.0):
    """An anchor of light, crown down, its lowest point at the origin."""
    out = []
    S = lambda P, r, n=9: tube(np.array(P, float) * k, np.array(r) * k, n, 2, sharp=180)
    out.append(S([(0, 0, .10), (0, 0, 1.2), (0, 0, 2.3)], [.11, .09, .07]))
    t = np.radians(np.linspace(-72, 72, 11)); out.append(tube(np.stack([.95 * sin(t), 0 * t, .95 - .95 * cos(t)], 1) * k + A(0, 0, .02), (.12 - .05 * np.abs(t) / t.max()) * k, 10, 3, sharp=180))
    for sg in (1, -1):
        out.append(petal(A(sg * .80, 0, .55) * k, A(sg * .22, 0, 1), A(-sg, 0, .1), .62 * k, .46 * k, 0, bud(11, .85, .3, .36), .05, 0, 12))
    out.append(S([(-.50, 0, 2.02), (0, 0, 2.06), (.50, 0, 2.02)], [.05, .07, .05])); out.append(ring(.19 * k, .045 * k, 26, 8, sharp=180).rot(90).move(0, 0, 2.48 * k))
    g = out[0]
    for o in out[1:]:
        g = g + o
    return g


fxb('fx_anchor', END)
g = big_anchor(); z = g.v[:, 2].copy(); fr = np.abs(g.normals()[:, 1])
g.col = np.column_stack([ramp([(0, '#ffe9a6'), (.3, '#fff6d6'), (1, W1)], z / 2.7), np.clip(.92 - .22 * z / 2.7 - .25 * fr, .3, 1)]); m.add(g.use('fx').move(*END), 'fx_anchor')
fxb('fx_splash', END); m.add(crown(14, .42, 1.45, 2, .80).move(*END), 'fx_splash')
fxb('fx_splash2', END); m.add(crown(15, .95, .80, 5, .65).move(*END), 'fx_splash2')
fxb('fx_star', END); m.add(star(2.1, 8, .09, W0, HALO).aim(END + A(0, .1, .35), (0, 1, .9), UP), 'fx_star')
for j in range(3):
    fxb(f'fx_ring{j}', END); m.add(disc_ring(1.5, .24, 72, W0, W2 if j else HALO, 1, 0, .03 + .02 * j).move(*END), f'fx_ring{j}')
fxb('fx_eddy', END)
for k0 in range(5):
    q = np.linspace(0, 1, 32); an = 2 * pi * k0 / 5 + 2.6 * q; rr = 1.7 * (1 - q) ** .75 + .14
    t_ = np.stack([rr * cos(an), rr * sin(an), .05 + 1.15 * q ** 1.4 + .26 * sin(pi * q)], 1); l_ = np.stack([(rr + .12) * cos(an), (rr + .12) * sin(an), .02 + 1.0 * q ** 1.7], 1)
    rows = [t_ * (1 - x) + l_ * x + END for x in (0, .14, .5, 1)]
    m.add(water(rows, lambda T_, K: (1 - .95 * K) * np.minimum(1, T_ * 6) * np.minimum(1, (1 - T_) * 5)), 'fx_eddy')
DR = []
for i in range(9):
    fxb(f'fx_drop{i}', END); an = 2 * pi * i / 9; DR.append(A(cos(an) * (1 + .3 * (i % 3)), sin(an) * (1 + .3 * (i % 2)), 1.1 + .35 * (i % 3)))
    m.add(ball(.055 + .02 * (i % 3), 10, 6).grad('#7fd4f5', '#ffffff').move(*END).use('fx'), f'fx_drop{i}')
# round himself: a pool, a rising collar, a wheel of water that closes the ring
fxb('fx_pool'); m.add(disc_ring(1.85, .24, 64, W0, W1, 1, 0, .03), 'fx_pool'); m.add(disc_ring(1.52, .06, 64, HALO, HALO, .9, .2, .03), 'fx_pool')
fxb('fx_surge'); m.add(crown(16, 1.48, 1.15, 3, .38), 'fx_surge')
for k in range(2):
    fxb(f'fx_sick{k}'); m.add(crescent(1.95, -75 + 180 * k, 75 + 180 * k, .46, (W0, W1, W2), 30).move(0, 0, 1.2 + .7 * k), f'fx_sick{k}')
SC = A(0, -1.62, 2.05)                                                    # the middle of the guarding wheel
fxb('fx_seal', SC, FRONT)
rows = [np.stack([SC[0] + R * cos(np.linspace(0, 2 * pi, 72, endpoint=False)), np.full(72, SC[1] + .16 * (1 - (R / 1.2) ** 2) * -1), SC[2] + R * sin(np.linspace(0, 2 * pi, 72, endpoint=False))], 1) for R in np.linspace(1.18, .02, 12)]
g = water(rows, lambda T_, K: .62 - .30 * K + .25 * (np.abs(((K * 4) % 1) - .5) > .40), .05, closed=True); m.add(g, 'fx_seal')


# ---- fewer triangles where a shell is plain: the kit cuts garments from the full body mesh, twice as fine as they need to be
def slim(g, share):
    """Thin a part and give every point the weights of the old point next to it."""
    old, W = g.v.copy(), g.w
    g.decimate(int(sum(len(f) - 2 for f in g.f) * share))
    kd = KDTree(len(old))
    for i, v in enumerate(old):
        kd.insert(v, i)
    kd.balance(); near = [kd.find(v)[1] for v in g.v]
    g.w = ('map', {b: np.broadcast_to(w, len(old))[near] for b, w in W[1].items()}, 0)


_dress0 = m._dress


def _dress():
    n0 = len(m.parts); _dress0()
    for f in m._forms:
        f._dress()
    for g in m.parts[n0:]:
        if g.w[0] == 'map' and g.mat == 'metal' and len(g.f) > 300:
            slim(g, .5)
        if g.w[0] == 'map' and g.mat in ('bone', 'skin') and len(g.f) > 500:
            slim(g, .32)
    for g in m.parts:
        if g.mat == 'hair' and len(g.f) > 200:
            slim(g, .42)
        if g.mat.startswith('glow') and g.w[1][0][:3] == 'eye' if g.w[0] == 'rigid' else False:
            g.sharp = 180


m._dress = _dress


# ---------------------------------------------------------------- posture: hips on the serpent, no legs to stand on
def pose(top, hr=(0, 0, 0), sp=(0, 0, 0), ch=(0, 0, 0), nk=(0, 0, 0), hd=(0, 0, 0)):
    p = dict(hips=dict(rot=hr, loc=tuple(np.array(TOPS[top]) - np.array(H0))), spine=sp, chest=ch, neck=nk, head=hd, shout=dict(scale=.001))
    D = m._D(p, 'hips')
    for n, sg in (('leg.L', 1), ('leg.R', -1)):
        m.place(p, n, D @ Vector(m.P['ankle'] * [sg, 1, 1] + A(0, 0, .02)), D.to_quaternion() @ Vector((0, -1, 0)), 0)
    return p


def arm(p, right=None, left=None):
    """right, left = (hand, along the weapon, palm[, elbow])."""
    if right:
        m.hold(p, -1, A(*right[0]), right[1], right[2], right[3] if len(right) > 3 else (-.9, .5, -.6))
    if left:
        m.hold(p, 1, A(*left[0]), left[1], left[2], left[3] if len(left) > 3 else (.9, .5, -.6))
    return p


def halo(track_):
    """{frame: (share, centre, scale, turn, gap)}: takes the two halves from behind his head to a place of their own. share 0 = behind the head."""
    x = sorted(track_); val = lambda f, g_: float(pchip(x, [g_(track_[t]) for t in x], float(f))) if len(x) > 1 else g_(track_[x[0]])

    def run(a, f):
        w = val(f, lambda k: k[0]); C = a.d('chest')
        for sg, s_ in ((1, 'L'), (-1, 'R')):
            sp = 4 + 1.5 * sin(2 * pi * f / 90)                            # behind the head the halves stand a little apart and tilted
            q0 = C.to_quaternion() @ Quaternion((0, 1, 0), math.radians(9)); p0 = C @ Vector(HO) + q0 @ Vector((sg * .055, 0, sg * .05))
            c = Vector([val(f, lambda k, i=i: k[1][i]) for i in range(3)]); g_ = val(f, lambda k: k[4]); q1 = Quaternion((0, 1, 0), math.radians(val(f, lambda k: k[3])))
            a.put('halo' + s_, p0.lerp(c + q1 @ Vector((sg * g_, 0, 0)), w), q0.slerp(q1, w), 1 + (val(f, lambda k: k[2]) - 1) * w)
    return run


def body(mix_, L, loop=False):
    """The serpent below: shares of SHAPES over time, its top always in the hips."""
    x = sorted(mix_); ks = {k for v in mix_.values() for k in v}

    def run(a, f):
        w = {k: float(pchip(x, [mix_[t].get(k, 0) for t in x], float(f))) if len(x) > 1 else mix_[x[0]].get(k, 0) for k in ks}; t = sum(w.values())
        P = sum(v / t * SHAPES[k] for k, v in w.items())
        tail = smoothstep(SS, .24, 0)[:, None]; ph = 2 * pi * f / (L if loop else 60)
        P = P + tail ** 1.5 * np.stack([.16 * sin(ph - 2 * SS), .06 * cos(ph), .07 * sin(ph + 1.2)], -1) if False else P + tail ** 1.5 * np.stack([.16 * np.sin(ph - 2 * SS), 0 * SS + .06 * math.cos(ph), 0 * SS + .07 * math.sin(ph + 1.2)], 1)
        # the last stretch follows the hips exactly
        hip = np.array(a.d('hips') @ Vector(HIPS + A(0, 0, .13))); k = smoothstep(SS, .74, 1.0)[:, None]; P = P + (hip - P[-1]) * k
        T, _, D = frames(P)
        up = np.array(a.d('hips').to_quaternion() @ Vector((0, 0, 1))); bk = np.array(a.d('hips').to_quaternion() @ Vector((0, 1, 0))); k = smoothstep(SS, .93, 1.0)[:, None]; T = un(T * (1 - k) + up * k); D = D * (1 - k) + bk * k
        br = 1 + .010 * math.sin(ph)
        for i, s in enumerate(SN):
            p, t_, d = at_(P, s), unit(at_(T, s)), at_(D, s); d = unit(d - t_ * (d @ t_))
            a.put(f'b{i}', p, Matrix((np.stack([t_, np.cross(t_, d), d], 1) @ BM[i].T).tolist()).to_quaternion(), (br, 1, br))
    return run


def move(name, L, poses, keys, ser, coat, sails, hal, ripple=0.0, loop=False, step=2, sailR=None, **ev):
    fs = [body(ser, L, loop), COAT.live(coat, L, ripple, loop), SAIL['L'].live(sails, L, ripple, loop), SAIL['R'].live(sailR or sails, L, ripple, loop), halo(hal)]
    m.play(name, L, poses, keys, lambda a, f: [g_(a, f) for g_ in fs], loop=loop, step=step, **ev)


OFF = (0, (0, 0, 2), 1, 0, 0)
READY = arm(pose('idle', (0, 0, 6), (2, 0, -4), (-2, -2, -6), (2, 0, 1), (1, 2, 3)), ((-.88, -.36, 2.42), (-.20, -.22, 1), (.9, -.5, 0)), ((.84, -.44, 2.18), (.52, -.72, -.30), (-.6, -.3, -.7)))
BREATH = arm(pose('idle', (0, 0, 7), (1, 0, -4), (-5, -2, -6), (2, 0, 1), (2, 1, 5)), ((-.89, -.36, 2.45), (-.21, -.21, 1), (.9, -.5, 0)), ((.85, -.44, 2.21), (.54, -.72, -.26), (-.6, -.3, -.7)))
m.stance(READY)
move('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 34, 78), {0: dict(idle=1)}, {0: dict(idle=1)}, {0: dict(idle=1)}, {0: OFF}, loop=True, step=3)


# ---- attack: the serpent draws back, the anchor goes up; the serpent throws him forward and the anchor falls
ATT, HIT = 70, 27
REAR = arm(pose('rear', (-9, 0, -16), (-7, 0, -8), (-9, 0, -12), (4, 0, 10), (8, 0, 14)), ((-.52, .52, 3.86), (-.10, .62, .78), (.9, .35, 0), (-1, .3, .3)), ((.58, -.62, 2.92), (.10, -1, .12), (-.6, .2, -.75)))
OVER = arm(pose('high', (12, 0, 2), (6, 0, 4), (6, 0, 8), (-2, 0, -4), (-4, 0, -6)), ((-.40, -.62, 3.95), (-.05, -.10, 1), (.95, .1, 0), (-1, -.2, .2)), ((.80, -.30, 2.70), (.55, .35, .45), (-.4, -.6, -.6)))
STRK = arm(pose('strike', (40, 0, 12), (14, 0, 7), (12, 0, 10), (-12, 0, -9), (-22, 0, -12)), ((-.22, -2.74, 1.58), (.06, -.62, -.78), (.95, .15, 0), (-1, -.1, .5)), ((.92, -1.50, 2.30), (.55, .70, .40), (-.3, -.5, -.8), (.8, .8, .2)))
HOLD = arm(pose('strike', (42, 0, 13), (15, 0, 7), (13, 0, 10), (-12, 0, -9), (-24, 0, -12)), ((-.22, -2.76, 1.52), (.06, -.60, -.80), (.95, .15, 0), (-1, -.1, .5)), ((.94, -1.46, 2.26), (.55, .72, .36), (-.3, -.5, -.8), (.8, .8, .2)))
LIFTB = arm(pose('high', (10, 0, 4), (4, 0, 0), (2, 0, -2), (0, 0, 1), (-3, 0, 2)), ((-.80, -.78, 2.75), (-.22, -.55, .80), (.9, -.4, 0)), ((.86, -.48, 2.36), (.55, -.60, .0), (-.6, -.3, -.7)))
K = m.blink({}, 58)
show(K, 'fx_arc', (HIT - 4, (1, .6, .6), (0, 0, 0), (-50, 0, 0)), (HIT, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 5, (1, 1.05, 1.05), (0, 0, 0), (10, 0, 0)), (HIT + 9, (.2, 1.1, 1.1), (0, 0, 0), (16, 0, 0)))
show(K, 'fx_anchor', (14, .25, (0, 0, 3.6), (0, 0, 60)), (20, 1.0, (0, 0, 3.3), (0, 0, 20)), (HIT - 3, 1.05, (0, 0, 2.9), (0, 0, 5)), (HIT, 1.12, (0, 0, -.12), (0, 0, 0)), (HIT + 8, (1.05, .98, 1.05), (0, 0, -.12)), (HIT + 14, (.10, 1.25, .10), (0, 0, -.1)))
show(K, 'fx_splash', (HIT - 1, .15), (HIT + 4, 1.05), (HIT + 10, (1.35, .95, 1.35)), (HIT + 16, (1.7, .04, 1.7)))
show(K, 'fx_splash2', (HIT + 1, (.5, .3, .5)), (HIT + 7, 1.05), (HIT + 13, (1.5, .55, 1.5)), (HIT + 18, (1.8, .04, 1.8)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.15), (HIT + 8, 0))
show(K, 'fx_ring0', (HIT, .2), (HIT + 6, 1.1), (HIT + 12, 1.6), (HIT + 15, 0)); show(K, 'fx_ring1', (HIT + 3, .3), (HIT + 10, 1.3), (HIT + 16, 1.7), (HIT + 18, 0)); show(K, 'fx_ring2', (HIT + 9, 1.5), (HIT + 20, .5), (HIT + 26, 0))
show(K, 'fx_eddy', (HIT + 3, (.5, .1, .5), (0, 0, 0), (0, 0, 0)), (HIT + 10, (1.05, 1.1, 1.05), (0, 0, 0), (0, 0, 100)), (HIT + 20, (.8, 1.35, .8), (0, 0, 0), (0, 0, 240)), (HIT + 28, (.12, 1.5, .12), (0, 0, 0), (0, 0, 360)), (HIT + 30, 0, (0, 0, 0), (0, 0, 380)))
for i, d in enumerate(DR):
    show(K, f'fx_drop{i}', (HIT, .4, (0, 0, .2)), (HIT + 7, 1.2, tuple(d * [.8, .8, 1])), (HIT + 14, 1.0, tuple(d * [1.15, 1.15, .75])), (HIT + 18, .7, tuple(d * [1.3, 1.3, .3])), (HIT + 20, 0, tuple(d * [1.35, 1.35, .1])))
move('attack', ATT, {12: REAR, 17: REAR, 23: OVER, HIT: STRK, HIT + 11: HOLD, 53: LIFTB}, K,
     {0: dict(idle=1), 12: dict(rear=1), 17: dict(rear=1), 23: dict(high=1), HIT: dict(strike=1), HIT + 11: dict(strike=1), 53: dict(high=1), 65: dict(idle=1)},
     {0: dict(idle=1), 13: dict(idle=.6, flare=.4), 18: dict(idle=.6, flare=.4), HIT: dict(trail=1), HIT + 10: dict(trail=1), 52: dict(flare=.5, idle=.5), 64: dict(idle=1)},
     {0: dict(idle=1), 12: dict(wide=1), 18: dict(wide=1), HIT: dict(fold=1), HIT + 8: dict(fold=.6, idle=.4), 46: dict(wide=.7, idle=.3), 62: dict(idle=1)}, {0: OFF}, lambda f: .06 * float(smoothstep(f, 8, 14) * smoothstep(f, 50, 40)), hit=HIT)

# ---- defend: the coils close, the sails fold round before him, and the two halves of the ring meet as a wheel of water
DEF, GA, GB = 68, 15, 48
GUARD = arm(pose('guard', (5, 0, -6), (7, 0, -3), (7, 0, -4), (4, 0, 2), (2, 0, 4)), ((-.30, -.80, 2.02), (.16, -.10, 1), (.7, .6, 0), (-1, .2, -.4)), ((.40, -.82, 2.08), (-.62, -.12, .76), (-.5, .7, -.3), (1, .2, -.4)))
BRACE = arm(pose('guard', (9, 0, -6), (9, 0, -3), (8, 0, -4), (4, 0, 2), (0, 0, 4)), ((-.30, -.76, 1.96), (.16, -.06, 1), (.7, .6, 0), (-1, .2, -.4)), ((.40, -.78, 2.02), (-.62, -.10, .76), (-.5, .7, -.3), (1, .2, -.4)))
K = m.blink({}, 29, 58, shut=.4)
show(K, 'fx_seal', (GA - 3, .1, (0, 0, 0), (0, 0, 0)), (GA + 2, 1.05, (0, 0, 0), (0, 30, 0)), (27, 1.0, (0, 0, 0), (0, 70, 0)), (31, 1.10, (0, .08, 0), (0, 80, 0)), (GB, 1.0, (0, 0, 0), (0, 130, 0)), (GB + 6, .1, (0, 0, 0), (0, 170, 0)))
show(K, 'fx_pool', (GA - 7, .3), (GA + 1, 1.02), (28, 1.0), (32, 1.12), (GB, 1.0), (GB + 8, 1.25), (GB + 10, 0))
show(K, 'fx_surge', (GA - 5, (1, .08, 1)), (GA + 3, (1.05, 1.05, 1.05)), (GA + 8, (1.05, .62, 1.05)), (28, (1.05, .6, 1.05)), (32, (1.12, 1.0, 1.12)), (38, (1.08, .6, 1.08)), (GB, (1.05, .55, 1.05)), (GB + 8, (1.2, .04, 1.2)))
for k in range(2):
    show(K, f'fx_sick{k}', (3, .5, (0, 0, -.6), (0, 0, -160)), (10, 1.0, (0, 0, 0), (0, 0, -40)), (18, 1.06, (0, 0, .2), (0, 0, 80)), (23, 0, (0, 0, .3), (0, 0, 140)))
SCt = tuple(SC)
move('defend', DEF, {GA - 2: GUARD, 25: GUARD, 30: BRACE, 36: GUARD, GB: GUARD}, K, {0: dict(idle=1), GA - 1: dict(guard=1), GB: dict(guard=1), 62: dict(idle=1)},
     {0: dict(idle=1), GA: dict(close=1), GB: dict(close=1), 60: dict(idle=1)}, {0: dict(idle=1), 8: dict(wide=1), GA + 1: dict(wrap=1), GB: dict(wrap=1), GB + 7: dict(wide=.8, idle=.2), 63: dict(idle=1)},
     {0: (0, SCt, 1.8, 0, 0), 5: (0, SCt, 1.8, 0, 0), GA: (1, SCt, 1.92, 90, 0), 28: (1, SCt, 1.86, 130, 0), 32: (1, tuple(SC + A(0, .08, 0)), 2.02, 140, 0), GB: (1, SCt, 1.86, 190, 0), GB + 12: (0, SCt, 1.4, 360, 0), DEF: (0, SCt, 1.4, 360, 0)}, .01, guard=(GA, GB))

# ---- summon: curled round one whole ring of light; it breaks in two, he rises between the halves and they come to rest behind his head
SUM, BRK = 65, 21
RC = A(0, -.80, 1.98)
CURL = arm(pose('curl', (16, 0, 0), (22, 0, 0), (20, 0, 0), (16, 0, 0), (18, 0, 0)), ((-.66, -.86, 1.82), (.30, .30, .90), (.8, .5, 0), (-1, .3, .1)), ((.66, -.86, 1.86), (-.45, .20, .86), (-.8, .5, 0), (1, .3, .1)))
WAKE = arm(pose('idle', (6, 0, 0), (6, 0, 0), (6, 0, 0), (6, 0, 0), (4, 0, 0)), ((-.88, -.74, 2.30), (-.10, -.10, 1), (.9, -.3, 0)), ((.86, -.74, 2.30), (.30, -.25, .85), (-.8, -.4, -.3)))
CROWN = arm(pose('high', (-6, 0, 0), (-5, 0, 3), (-7, 0, 5), (4, 0, -3), (7, 0, -4)), ((-.80, -.30, 3.78), (-.22, -.10, 1), (.95, -.2, 0), (-1, .2, .1)), ((1.02, -.36, 2.72), (.80, -.40, .42), (-.3, -.7, -.6)))
K = {}
for f_, v in ((0, .06), (BRK - 2, .06), (BRK + 4, 1.3), (44, 1.1), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, 1, v)), 'eye.R': dict(scale=(1, 1, v))})
show(K, 'fx_pool', (2, .3, (0, 0, 0), (0, 0, 0)), (10, .92, (0, 0, 0), (0, 0, 90)), (BRK, .85, (0, 0, 0), (0, 0, 200)), (BRK + 8, 1.35, (0, 0, 0), (0, 0, 260)), (BRK + 16, 1.7, (0, 0, 0), (0, 0, 300)), (BRK + 18, 0))
for k in range(2):
    show(K, f'fx_sick{k}', (3, .5, (0, 0, -1.0), (0, 0, 0)), (13, .92, (0, 0, -.5), (0, 0, 150)), (BRK, .85, (0, 0, .1), (0, 0, 290)), (BRK + 6, 1.15, (0, 0, .4), (0, 0, 390)), (BRK + 11, 0, (0, 0, .5), (0, 0, 450)))
show(K, 'fx_surge', (BRK - 3, (.7, .08, .7)), (BRK + 4, (1.05, 1.55, 1.05)), (BRK + 10, (1.25, 1.1, 1.25)), (BRK + 18, (1.5, .03, 1.5)))
show(K, 'fx_star', (BRK - 1, .2, tuple(RC - END - A(0, .1, .35))), (BRK + 2, 1.1, tuple(RC - END - A(0, .1, .35))), (BRK + 8, 0, tuple(RC - END - A(0, .1, .35))))
for i, d in enumerate(DR):
    b_ = A(d[0] * 1.1, d[1] * 1.1, .5) - END
    show(K, f'fx_drop{i}', (BRK + 1, .4, tuple(b_)), (BRK + 9, 1.2, tuple(b_ + d * [.5, .5, 1.5])), (BRK + 18, 1.0, tuple(b_ + d * [.75, .75, 1.2])), (BRK + 23, .7, tuple(b_ + d * [.85, .85, .4])), (BRK + 25, 0, tuple(b_ + d * [.9, .9, .1])))
RCt = tuple(RC)
move('summon', SUM, {0: CURL, 15: CURL, BRK + 4: WAKE, 35: CROWN, 45: CROWN, SUM: READY}, K, {0: dict(curl=1), 15: dict(curl=1), 34: dict(high=1), 45: dict(high=1), 60: dict(idle=1)},
     {0: dict(low=1), 15: dict(low=1), 33: dict(flare=1), 44: dict(flare=.6, idle=.4), 60: dict(idle=1)}, {0: dict(wrap=1), 15: dict(wrap=1), BRK + 3: dict(wrap=.35, wide=.65), 33: dict(wide=1), 45: dict(wide=1), 61: dict(idle=1)},
     {0: (1, RCt, 1.12, 0, 0), 14: (1, RCt, 1.20, 150, 0), BRK - 2: (1, RCt, 1.12, 180, 0), BRK + 3: (1, tuple(RC + A(0, .1, .3)), 1.5, 180, .55), BRK + 9: (.75, tuple(RC + A(0, .9, 1.1)), 1.5, 270, .45), 38: (0, tuple(RC + A(0, 1.2, 1.4)), 1.2, 360, .2), SUM: (0, tuple(RC), 1, 360, 0)},
     lambda f: .05 * float(smoothstep(f, 22, 30) * smoothstep(f, 54, 42)))

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        V = dict(body=('body', 25, 5), back=('body', 155, 10), up1=('body', -135, 58), up2=('body', 45, 58), side=('body', 90, 5), left=('body', -35, 5), head=((A(0, -.1, 3.45), 1.5), 25, 4), front=((A(0, -.1, 3.45), 1.5), 0, 0), headb=((A(0, 0, 3.45), 2.0), 150, 12),
                 chest=((A(0, 0, 2.8), 1.5), 15, 4), low=((A(0, 0, 1.6), 2.2), 15, 8), hand=((A(-.88, -.36, 2.6), 1.3), -10, 4), handl=((A(.84, -.44, 2.2), 1.2), 20, 4))
        a = sys.argv[2:]; clip_ = next((x for x in a if x in m.clips), 'idle'); fr = [int(x) for x in a if x.isdigit()]; v = [V[x] for x in a if x in V] or [V['body']]
        m.preview(sys.argv[1], [v[0]] * len(fr) if len(fr) > 1 else v, clip_, fr if len(fr) > 1 else (fr or [0])[0], size=800)
    else:
        m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=5, zoom=1.22), ao_tint='#1a2a5e', ao=0 if '--draft' in sys.argv else .5, soft=1)
