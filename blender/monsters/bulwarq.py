"""Bulwarq, Gate Sentry: a black guard machine, low and wide on four legs. Its back is two great curved shield shells that hinge at the rear like
the wing cases of a beetle; between them sits one round amber eye. Open it looks at you, shut it is a smooth dome with one line of light.

The shells are pieces of one ellipsoid (`Half`), so that they meet exactly when they close. All moves run through states of the whole machine
(`S`): how low it stands, how far the shells are open, where the eye looks, where each foot is; `live` turns a state into bones.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import human
from human import *
from human import _stitch
from forge import Monster

m = Monster('bulwarq', 'Bulwarq, Gate Sentry', attribute='EARTH', type='Machine', deck='Tech', role='small', level=3, atk=900, defense=2100, range='ranged',
            accent='#ffab2e',
            lore='The gate it was built for fell to dust an age ago, and the wall went after it. '
                 'It still stands in the same place, and nothing has passed.')
K0, K1, K2, K3 = '#0d0f13', '#15181e', '#262b34', '#3c4450'               # black shells, shaded to lit
MID, MID2 = '#3d4653', '#5b6675'                                         # the frame between them: a calm dark grey
STEEL, ETCH = '#7a8699', '#4a5463'                                       # rims and engraved lines
AM, HOT = '#ffa21f', '#fff0c4'                                           # amber light and its heart
GL = 'glow:' + AM
black = lambda k: ramp([(0, K0), (.5, K1), (1, K2)], k)
HALF = {}


def put(g, bone, mirror=False, surf='smooth'):
    if g.mat.startswith('glow'):
        g.col[:, :3] *= .80
    elif g.mat != 'fx':
        g.surface(surf)
    return m.add(g, bone, mirror=mirror)


def turned(pf, seg=40, res=2):
    seg = max(12, int(seg * .85))
    return lathe(pf, seg, res, 180)


# ---------------------------------------------------------------- skeleton
Z0 = .37                                                                 # how much lower it lies when it is shut
C, R = A(0, .02, .80), A(.90, .98, .73)                                  # the dome
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', (0, 0, .62), (0, 0, .95), 'root')
E0 = A(0, -.44, .93)                                                     # the eye ball
m.bone('eye', E0, E0 + A(0, -.3, 0), 'body')
m.bone('lidu', E0, E0 + A(0, 0, .3), 'eye')
m.bone('lidd', E0, E0 - A(0, 0, .3), 'eye')
HG = A(.10, .84, .86)                                                    # the hinges
HAX = unit(A(.30, .10, 1))
m.bone('shell.L', HG, HG + HAX * .3, 'body')
LEG = {}
for n, sy in (('F', -1), ('B', 1)):
    h, k, f = A(.36, sy * .36, .60), A(.70, sy * .70, .74), A(.98, sy * .92, .13)
    m.bone(f'thigh{n}.L', h, k, 'body'); m.bone(f'shin{n}.L', k, f, f'thigh{n}.L'); m.bone(f'foot{n}.L', f, f - UP * .12, f'shin{n}.L')
    LEG[n] = (h, k, f)
m.mirror_bones()


# ---------------------------------------------------------------- the two shells
class Half:
    """The left half of the dome. s = 0 at its middle (looking outwards), 1 at its border; f = the way round it (0 front, 90 up, 180 behind)."""
    cut = .40                                                            # the dome ends this far below its middle

    def __init__(h, n=108):
        f = np.radians(np.linspace(-180, 180, 721)[:-1])
        th = np.full(len(f), math.radians(89.7))
        dn = np.maximum(-sin(f), 1e-4)
        low = np.arcsin(np.clip(h.cut / R[2] / dn, 0, 1))
        k = 34.0
        lim = -np.log(np.exp(-k * th) + np.exp(-k * np.where(dn > 1e-3, low, 9))) / k      # round corners where seam and hem meet
        h.f0, h.b0 = f, np.minimum(lim, th)
        P = h.raw(h.b0, f)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
        q = np.linspace(0, d[-1], n, endpoint=False)
        h.f = np.interp(q, d, np.append(f, pi)); h.b = np.interp(h.f, f, h.b0, period=2 * pi)
        h.n = n

    def raw(h, th, f, off=0.0):
        d = np.stack([cos(th), -sin(th) * cos(f), sin(th) * sin(f)], -1)
        P = C + R * d
        N = d / R; N = N / np.linalg.norm(N, axis=-1, keepdims=True)
        return P + N * np.asarray(off, float)[..., None]

    def at(h, s, f, off=0.0):
        s, f, off = np.broadcast_arrays(np.asarray(s, float), np.asarray(f, float), np.asarray(off, float))
        return h.raw(s * np.interp(f, h.f0, h.b0, period=2 * pi), f, off)

    def inset(h, i, f=None):
        """The parameter s of the line i metres inside the border."""
        f = h.f if f is None else f
        b = np.interp(f, h.f0, h.b0, period=2 * pi)
        return np.maximum(1 - np.asarray(i) / (b * .92), 0)


H = Half()
T_ = .060                                                                # thickness
rows, tag = [], []


def row(s, off, k):
    rows.append(H.at(s, H.f, np.full(H.n, off))); tag.extend([k] * H.n)


for x in (.13, .32, .52, .72, .88):
    row(x * H.inset(.10), -T_, 'u')
row(H.inset(.10), -T_, 'u')
for i, o in ((.055, -T_), (.020, -T_ * .97), (.005, -T_ * .75), (0, -T_ * .45), (.004, -T_ * .20), (.018, -.004), (.045, .004)):      # a rolled rim
    row(H.inset(i), o, 'r')
for i, o, k in ((.082, .003, 't'), (.094, -.007, 'g'), (.106, -.007, 'g'), (.118, .002, 't')):      # one groove for the light
    row(H.inset(i), o, k)
for x in (.93, .85, .75, .64, .52, .39, .25, .11):
    row(x * H.inset(.118), .006, 't')
g = _stitch(rows, True, 180)
tag = np.array(tag + ['u', 't'])
z = (g.v[:, 2] - .40) / 1.13
g.col[:, :3] = black(np.clip(z * 1.1 - .05, 0, 1))
g.tint(MID, (tag == 'u') * 1.0); g.tint(K3, (tag == 'r') * .55); g.tint(K0, (tag == 'g') * 1.0)
fr = lambda v: np.arctan2((v[:, 2] - C[2]) / R[2], -(v[:, 1] - C[1]) / R[1])
put(g.use('bone'), 'shell.L', True)


def onshell(s, f, r, col=ETCH, mat='bone', off=.005, flat=.35, inner=False, sides=6):
    """A line on the shell through (s, f in degrees)."""
    s, f = np.asarray(s, float), np.radians(np.asarray(f, float))
    if len(s) < 14:
        c = spline(np.stack([s, f], 1), 10); s, f = c.T
    P = H.at(s, f, np.full(len(s), -T_ - off if inner else off)); N = unit_(P - C) * (-1 if inner else 1)
    k = np.linspace(0, 1, len(s))
    put(cord(P, N, r * np.minimum(1, .2 + 8 * np.minimum(k, 1 - k)), flat, False, None, col, sides, mat), 'shell.L', True)


unit_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
f = np.radians(np.linspace(3, 171, 84))                                # the line of light beside the seam, from the front hem over the top to the hinge
onshell(H.inset(.100, f), np.degrees(f), .0105, AM, GL, .000, .8, sides=8)
f = np.radians(np.linspace(-158, -22, 40))
onshell(H.inset(.100, f), np.degrees(f), .0075, ETCH, 'bone', -.004, .6)
for q, a, b in ((.72, 28, 152), (.60, 36, 144)):                          # two engraved lines that follow the form, and a second tone between them
    onshell(np.full(40, q), np.linspace(a, b, 40), .0065)
o = H.at(0, 0, .006); n = A(1, 0, 0)                                      # the boss in the middle of the shield
put(turned([(0, -.03), (.235, -.03), (.250, .012), (.232, .040), (.196, .052), (.176, .040), (.168, .024), (.100, .030), (0, .034)], 56).aim(o, n, UP).paint(K2).tint(K1, lambda v, nn: smoothstep(-nn[:, 2], -.2, .8)).use('bone'), 'shell.L', True)
put(ring(.150, .0105, 52, 8, None, 180).move(0, 0, .030).aim(o, n, UP).paint(AM).use(GL), 'shell.L', True)
put(turned([(0, .02), (.092, .024), (.098, .044), (.078, .060), (.040, .066), (0, .067)], 40).aim(o, n, UP).paint(STEEL).use('metal'), 'shell.L', True)
for k in range(6):                                                       # bolts round it
    a = math.radians(60 * k + 30)
    put(turned([(0, .058), (.011, .057), (.016, .050), (.017, .040)], 14).aim(o + A(0, cos(a), sin(a)) * .213 - n * .008, n, UP).paint(STEEL).use('metal'), 'shell.L', True)
for a in (35, 90, 145):                                                  # ribs and one lit strip on the inner side, seen when it stands open
    onshell(np.linspace(.10, .90, 20), np.full(20, float(a)), .022, MID2, 'bone', .003, .7, True, 10)
onshell(np.full(50, .52), np.linspace(-25, 200, 50), .020, MID2, 'bone', .003, .7, True, 10)
f = np.radians(np.linspace(-8, 100, 44))
onshell(H.inset(.135, f), np.degrees(f), .011, AM, GL, .002, .8, True, 8)

# hinges: a stout post behind, a knuckle for each shell
put(turned([(0, -.30), (.075, -.30), (.100, -.27), (.105, -.10), (.105, .16), (.090, .20), (0, .21)], 36).aim(A(0, .86, .80), A(0, .06, 1), FRONT).paint(MID2).use('bone'), 'body')
for zz in (-.12, .04):
    put(ring(.106, .010, 36, 8, None, 180).aim(A(0, .86 + zz * .06, .80 + zz), A(0, .06, 1)).paint(STEEL).use('metal'), 'body')
put(tube([HG + HAX * .16, HG - HAX * .20], [.078, .078], 28, 4, sharp=180).paint(MID2).use('bone'), 'shell.L', True)
put(tube([HG + HAX * .05 + A(0, .02, 0), HG + A(.16, .02, .03), HG + A(.30, -.10, .05)], [.062, .058, .045], 22, 6, sharp=180).paint(MID2).use('bone'), 'shell.L', True)
put(turned([(0, 0), (.050, 0), (.055, .014), (.040, .028), (0, .030)], 28).aim(HG + HAX * .195, HAX, FRONT).paint(STEEL).use('metal'), 'shell.L', True)

# ---------------------------------------------------------------- the hull: one round body, a deck with a turning ring, cooling slots behind
BR, BC = A(.52, .60, .34), A(0, .04, .72)


def hull(az, el, off=0.0):
    """Round body, a little boxy. az 0 front, + its left."""
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    pw = lambda v, p: np.sign(v) * np.abs(v) ** p
    d = np.stack([pw(cos(el), .75) * pw(sin(az), .85), -pw(cos(el), .75) * pw(cos(az), .85), pw(sin(el), .80)], -1)
    return BC + (BR + off) * d


a = np.linspace(-pi, pi, 60, endpoint=False)
g = rings([hull(a, np.full(60, e)) for e in np.linspace(-1.5, 1.5, 22)], True)
g.col[:, :3] = ramp([(0, K1), (.6, MID), (1, MID)], np.clip((g.v[:, 2] - .4) / .6, 0, 1))
put(g.use('bone'), 'body')
g = rings([hull(a, np.full(60, e), o) for e, o in ((-.30, .0), (-.28, .030), (-.20, .050), (0, .056), (.22, .050), (.32, .030), (.34, 0))])      # one black belt round it
g.col[:, :3] = black(np.repeat(np.linspace(.2, 1, 7), 60))
put(g.use('bone'), 'body')
P = hull(a, np.zeros(60), .058)
put(cord(P, P - BC, .0090, .6, True, None, ETCH, 6, 'bone'), 'body')
top_ = A(0, .16, BC[2] + BR[2] - .012)                                    # the deck between the shells: this is what is seen from above
put(turned([(0, -.02), (.300, -.02), (.312, .020), (.292, .046), (.256, .052), (.238, .040), (.232, .022), (.150, .026), (0, .030)], 60).move(*top_).paint(K2).tint(K1, lambda v, n: smoothstep(-n[:, 2], -.6, .2)).use('bone'), 'body')
put(ring(.212, .0115, 60, 8, None, 180).move(*(top_ + UP * .028)).paint(AM).use(GL), 'body')
put(turned([(0, .02), (.142, .022), (.150, .050), (.128, .074), (.086, .080), (.074, .064), (.040, .066), (0, .068)], 48).move(*top_).paint(MID2).use('metal'), 'body')
put(ball((.060, .060, .030), 26, 12).move(*(top_ + UP * .066)).paint(AM).use(GL), 'body')
for k in range(8):
    b = 2 * pi * k / 8 + pi / 8
    put(turned([(0, .012), (.010, .011), (.015, .004), (.016, -.008)], 14).move(*(top_ + A(cos(b) * .274, sin(b) * .274, .050))).paint(STEEL).use('metal'), 'body')

# ---------------------------------------------------------------- the eye: a deep ring, a ball of amber light behind glass, two heavy lids
F_ = A(0, -1, 0)
put(tube([A(0, -.20, .88), A(0, -.36, .92), E0 + A(0, .02, 0)], [.24, .27, .29], 40, 5, 'none', sharp=180).paint(MID).use('bone'), 'body')
sock = [(.270, -.02), (.352, .02), (.372, .075), (.362, .135), (.330, .168), (.298, .165), (.284, .140), (.280, .060), (.270, -.02)]
put(_stitch([np.stack([r * cos(a), r * sin(a), np.full(60, z)], 1) for r, z in spline(np.array(sock), 3)], False, 180).aim(E0, F_, UP).paint(K1).tint(K3, lambda v, n: smoothstep(n[:, 2], .1, .9) * .9).use('bone'), 'body')
put(ring(.334, .0095, 64, 8, None, 180).move(0, 0, .168).aim(E0, F_, UP).paint(AM).use(GL), 'body')
for k in range(12):
    b = 2 * pi * k / 12 + pi / 12
    put(turned([(0, .010), (.007, .009), (.011, .003), (.012, -.008)], 12).move(cos(b) * .366, sin(b) * .366, .105).aim(E0, F_, UP).paint(STEEL).use('metal'), 'body')
RB = .262


def cap(r0, r1, h=0.0, n=8, col=AM, mat=GL, dome=RB, seg=56):
    """A ring zone of the eye ball from radius r0 to r1 (metres across the view)."""
    b = np.linspace(0, 2 * pi, seg, endpoint=False)
    rs = np.linspace(r1, max(r0, 1e-5), n)
    rw = [np.stack([r * cos(b), r * sin(b), np.full(seg, math.sqrt(max((dome + h) ** 2 - r * r, 0)))], 1) if r > 1e-4 else np.array([[0, 0, dome + h]]) for r in rs]
    return _stitch(rw, False, 180).aim(E0, F_, UP).paint(col).use(mat)


g = ball(RB, 40, 22).move(*E0).paint(K0)
put(g.use('gem'), 'eye')
g = cap(.092, .205, .004, 10)
d = np.linalg.norm((g.v - E0)[:, [0, 2]], axis=1)
g.col[:, :3] = ramp([(0, HOT), (.35, '#ffc24a'), (1, '#f07a08')], (d - .092) / .113)
put(g.use(GL), 'eye')
for r, w in ((.212, .010), (.148, .0045)):                                # fine rings give it depth
    put(ring(r, w, 60, 8, None, 180).move(0, 0, math.sqrt(RB ** 2 - r * r) + .002).aim(E0, F_, UP).paint(K1).use('bone'), 'eye')
for k in range(24):                                                      # an iris of short spokes
    b = 2 * pi * k / 24
    q = np.linspace(.158, .200, 5)
    P = np.array([[r * cos(b), r * sin(b), math.sqrt((RB + .005) ** 2 - r * r)] for r in q])
    put(cord(P, P, .0042, .5, False, None, '#a84c04', 6, 'bone').aim(E0, F_, UP), 'eye')
put(cap(0, .094, .006, 7, K0, 'bone'), 'eye')                              # the pupil, with one hot point
put(cap(0, .020, .009, 5, HOT, 'glow:#ffffff'), 'eye')
put(ring(.052, .0035, 40, 6, None, 180).move(0, 0, math.sqrt(RB ** 2 - .052 ** 2) + .006).aim(E0, F_, UP).paint(AM).use(GL), 'eye')


def lid(up, bone):
    """Half a shell round the ball; it turns about the axis through both sides. Its edge is a rolled lip."""
    n1, n2 = 36, 10
    ro, ri = RB + .034, RB + .010
    th = np.linspace(0, pi, n1)                                          # from side to side
    def pt(r, ph):                                                       # ph: 0 = edge (level, in front), up over the top
        return np.stack([cos(th) * r, -sin(th) * cos(ph) * r, up * sin(th) * sin(ph) * r], 1)
    rw = [pt(ri, p) for p in np.linspace(1.75, .03, 8)] + [pt(ri + (ro - ri) * k, p) for k, p in ((.2, 0), (.5, -.02), (.8, 0))] + [pt(ro, p) for p in np.linspace(.04, 1.75, n2)]
    v = np.vstack(rw); k = len(rw)
    f = [(i * n1 + j, i * n1 + j + 1, (i + 1) * n1 + j + 1, (i + 1) * n1 + j) for i in range(k - 1) for j in range(n1 - 1)]
    g = Geo(v, f, sharp=180)
    if (g.normals()[-n1 * 4 + 20] @ v[-n1 * 4 + 20]) < 0:
        g.f = [q[::-1] for q in g.f]
    g.v += E0
    g.col[:, :3] = black(np.clip(.5 + .5 * up * (g.v[:, 2] - E0[2]) / RB, 0, 1))
    g.tint(K3, np.repeat([0] * 8 + [1, 1, 1] + [.4] + [0] * (n2 - 1), n1) * .9)
    put(g.use('bone'), bone)
    P = pt(ro + .001, .16)[5:-5] + E0
    put(cord(P, P - E0, .0065, .5, False, None, ETCH, 6, 'bone'), bone)


lid(1, 'lidu'); lid(-1, 'lidd')

# ---------------------------------------------------------------- four legs: a ball joint, a round thigh, one long shin shell, a broad foot
for n, (h, k, f) in LEG.items():
    sy = -1 if n == 'F' else 1
    out = unit(A(1, sy, 0))
    put(ball(.125, 30, 18).move(*h).paint(MID).use('bone'), f'thigh{n}.L', True)
    d = unit(k - h)
    up_ = unit(UP - d * d[2])
    q = np.linspace(0, 1, 22)
    P = h + np.outer(.05 + q * (np.linalg.norm(k - h) - .02), d) + np.outer(.030 * sin(pi * q), up_)
    g = sweep(P, up_, .135 * (1 - .10 * q) * np.sqrt(np.clip(1.02 - np.abs(2 * q - 1) ** 6, .05, 1)), .098 * np.sqrt(np.clip(1.02 - np.abs(2 * q - 1) ** 6, .05, 1)), 0, 30, 0, True, .85)
    g.col[:, :3] = black(np.clip(.5 + (g.v[:, 2] - P[:, 2].mean()) / .2, 0, 1))
    put(g.use('bone'), f'thigh{n}.L', True)
    ax = unit(np.cross(d, UP))                                           # the knee turns about this
    put(tube([k - ax * .135, k + ax * .135], [.092, .092], 34, 4, 'flat', sharp=180).paint(MID2).use('bone'), f'shin{n}.L', True)
    for s_ in (1, -1):
        put(turned([(0, 0), (.086, 0), (.092, .016), (.078, .032), (.062, .034), (.054, .024), (.030, .026), (0, .028)], 34).aim(k + ax * s_ * .130, ax * s_, UP).paint(K2).use('bone'), f'shin{n}.L', True)
        put(ring(.058, .0062, 30, 8, None, 180).move(0, 0, .026).aim(k + ax * s_ * .130, ax * s_, UP).paint(AM).use(GL), f'shin{n}.L', True)
    d2 = unit(f - k)
    nrm = unit(out - d2 * (out @ d2))
    L2 = np.linalg.norm(f - k)
    put(tube([k + d2 * .05, k + d2 * L2 * .5, f + UP * .02], [.066, .058, .062], 24, 5, sharp=180).paint(MID2).use('bone'), f'shin{n}.L', True)
    q = np.linspace(0, 1, 30)                                            # one long shell in front of the shin
    P = k + np.outer(-.085 + q * (L2 + .055), d2) + np.outer(.066 + .040 * sin(pi * q ** .8), nrm)
    w = .178 * (1 - .10 * q) * np.sqrt(np.clip(1.015 - np.clip(np.abs(2 * q - 1), 0, 1) ** 4.5, .03, 1))
    g = sweep(P, nrm, w, .038, -.50, 30, .012)
    g.col[:, :3] = black(1 - g.t * .8); g.tint(K3, smoothstep(np.abs(g.u), .86, .99) * .8); g.tint(MID, (~g.top) * 1.0)
    put(g.use('bone'), f'shin{n}.L', True)
    TT, SS, NN = frame_along(P, nrm)
    c = P + NN * .086
    put(cord(c[5:-6], NN[5:-6], .0098 * np.minimum(1, .3 + 6 * np.minimum(np.linspace(0, 1, 19), np.linspace(1, 0, 19))), .7, False, None, AM, 8, GL), f'shin{n}.L', True)
    # the foot: a round cup on a broad pad, its edge rolled
    put(ball(.082, 26, 16).move(*f).paint(MID2).use('bone'), f'shin{n}.L', True)
    o = f * [1, 1, 0]
    put(turned([(0, .008), (.190, .004), (.222, .018), (.228, .046), (.196, .082), (.140, .108), (.112, .146), (.084, .150), (0, .13)], 54).move(*o).paint(K1).tint(K3, lambda v, nn: smoothstep(nn[:, 2], .2, .9) * .8).use('bone'), f'foot{n}.L', True)
    put(ring(.182, .0085, 52, 8, None, 180).move(0, 0, .092).move(*o).paint(AM).use(GL), f'foot{n}.L', True)

# ---------------------------------------------------------------- effects stand in the world
def fxb(n, p, d=UP, L=.3):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L)


def fx(g, n):
    m.add(g, n, fx=True)


EY = A(0, -.72, .93)                                                     # where the beam leaves; the eye looks up a little when it fires
TG = A(0, -6.35, 1.45)                                                   # where it strikes
BD = unit(TG - EY)
for i in range(3):                                                       # rings that gather before the eye
    n = fxb(f'fx_ch{i}', EY + BD * (.10 + .16 * i)); o = EY + BD * (.10 + .16 * i)
    fx(disc_ring(.40 - .07 * i, .055, 56, HOT, AM, 1, .0).aim(o, BD, UP), n)
n = fxb('fx_glow', EY + BD * .06)
fx(star(.52, 8, .34, '#ffffff', '#ffb02e', .95).aim(EY + BD * .06, BD, UP), n)
fx(disc_ring(.17, .17, 36, '#ffd27a', '#ffffff', .15, 1).aim(EY + BD * .07, BD, UP), n)
MOTE = []
for i in range(8):
    b = 2 * pi * i / 8 + .3
    o = EY + BD * .05
    n = fxb(f'fx_mo{i}', o); MOTE.append(A(cos(b) * .85, -.45 - .1 * (i % 2), sin(b) * .75))
    g = ball(.026 + .008 * (i % 2), 12, 8).move(*o); g.col[:] = [*rgb(HOT), 1]; fx(g.use('fx'), n)
LBM = float(np.linalg.norm(TG - EY))
fxb('fx_beam', EY, BD)                                                   # the bone runs along the beam: its y scale is the length
q = np.linspace(0, 1, 24)
SX = unit(np.cross(BD, UP)); SZ = np.cross(SX, BD)
for k in range(4):                                                       # four crossed ribbons: white in the middle, amber, and a soft orange border
    e = SX * cos(pi * k / 4) + SZ * sin(pi * k / 4)
    P = EY + np.outer(q * LBM, BD); w = .23 * (.30 + .70 * smoothstep(q, 0, .10))
    u = np.array([-1, -.62, -.34, -.16, 0, .16, .34, .62, 1])
    v = np.vstack([P + np.outer(w * x, e) for x in u])
    c = np.vstack([np.tile([*rgb(cc), al], (24, 1)) for cc, al in (lambda h: h + h[-2::-1])([('#ff5a00', 0.0), ('#ff7a08', .42), ('#ffab2a', .85), ('#fff0c0', 1.0), ('#ffffff', 1.0)])])
    fx(Geo(v, [(a_ * 24 + i, a_ * 24 + i + 1, (a_ + 1) * 24 + i + 1, (a_ + 1) * 24 + i) for a_ in range(8) for i in range(23)], c, 'fx', 180), 'fx_beam')
for i in range(3):                                                       # rings that run along it
    o = EY + BD * .4
    n = fxb(f'fx_run{i}', o); fx(disc_ring(.36, .07, 48, '#ffffff', AM, .95, 0).aim(o, BD, UP), n)
n = fxb('fx_hit', TG); o = TG
fx(star(1.05, 6, .18, '#ffffff', '#ffa21f').aim(o + A(0, .06, 0), -BD, UP), n)
n = fxb('fx_hring', TG)
fx(disc_ring(1.0, .16, 64, '#ffffff', AM, 1, 0).aim(o + A(0, .04, 0), -BD, UP), n)
FLAME = []
for i in range(9):                                                       # what it burns: tongues of fire round the place it strikes
    b = 2 * pi * i / 9
    e = A(cos(b), 0, sin(b)); L_ = .92 + .20 * (i % 3)
    n = fxb(f'fx_fl{i}', TG, e)
    FLAME.append(e)
    for L2, w, c0, c1, al, dy in ((L_, .30, '#ff5a08', '#ffae2a', .85, 0), (L_ * .66, .17, '#ffb02e', '#fff0c4', .95, .03)):
        k = np.linspace(0, 1, 16)
        P = TG + A(0, dy, 0) + np.outer(k * L2, e) + np.outer(.12 * L2 * sin(k * 5), np.cross(e, F_))
        ww = w / 2 * sin(pi * np.clip(k * .82 + .18, 0, 1)) ** .8 + .002
        S_ = np.cross(e, F_)
        v = np.vstack([P - S_ * ww[:, None], P, P + S_ * ww[:, None]])
        c = np.zeros((48, 4)); c[:, :3] = np.tile(ramp([(0, c1), (1, c0)], k), (3, 1)); c[:, 3] = al * np.concatenate([.25 * (1 - k), 1 - k ** 3, .25 * (1 - k)])
        fx(Geo(v, [(j * 16 + i2, j * 16 + i2 + 1, (j + 1) * 16 + i2 + 1, (j + 1) * 16 + i2) for j in range(2) for i2 in range(15)], c, 'fx', 180), n)
SPK = []
for i in range(8):
    b = 2 * pi * i / 8 + .4
    n = fxb(f'fx_sp{i}', TG); SPK.append(A(cos(b), .35 - .2 * (i % 3), .55 + .7 * sin(b)))
    g = ball((.022, .022, .050), 10, 8).move(*TG); g.col[:] = [*rgb('#ffcf6a'), 1]; fx(g.use('fx'), n)
# the wall: a second dome of light with a pattern of gate bars, and a ring on the ground
DC = A(0, .02, .43)
fxb('fx_dome', (0, .02, 0))
b = np.linspace(0, 2 * pi, 48, endpoint=False)
dome = lambda az, el, k=1.0: DC + np.stack([sin(az) * cos(el) * 1.16 * k, -cos(az) * cos(el) * 1.24 * k, sin(el) * .98 * k], -1)
g = rings([dome(b, np.full(48, e)) for e in np.linspace(-.42, 1.52, 14)])
el = np.repeat(np.linspace(-.42, 1.52, 14), 48)
g.col[:, :3] = rgb('#ffb23a'); g.col[:, 3] = .10 + .12 * (1 - smoothstep(el, -.4, .9))
fx(g.use('fx'), 'fx_dome')


def band(P, N, w, al, c0='#fff0c4'):
    T, S, N = frame_along(P, N)
    k = len(P)
    v = np.vstack([P - S * w, P, P + S * w]); c = np.zeros((3 * k, 4)); c[:, :3] = rgb(AM); c[k:2 * k, :3] = rgb(c0); c[:, 3] = np.concatenate([np.zeros(k), np.full(k, al), np.zeros(k)])
    return Geo(v, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(2) for i in range(k - 1)], c, 'fx', 180)


for i in range(12):
    e = np.linspace(-.42, 1.30, 26); P = dome(np.full(26, 2 * pi * i / 12 + pi / 12), e, 1.004)
    fx(band(P, P - DC, .020, .85), 'fx_dome')
for e in (-.10, .32, .76):
    P = dome(np.linspace(0, 2 * pi, 65), np.full(65, e), 1.004); fx(band(P, P - DC, .020, .85), 'fx_dome')
n = fxb('fx_ground', (0, 0, .03)); fx(disc_ring(1.42, .16, 72, '#ffffff', AM, 1, 0, .03), n)
n = fxb('fx_blow', dome(np.array(0.), np.array(.34), 1.03)); o = dome(np.array(0.), np.array(.34), 1.05)
fx(disc_ring(.70, .13, 56, '#ffffff', AM, 1, 0).aim(o, A(0, -1, .35), UP), n)
fx(star(.60, 6, .16, '#ffffff', '#ffb02e').aim(o + A(0, -.03, 0), A(0, -1, .5), UP), n)

# ---------------------------------------------------------------- moves
BASE = dict(drop=0.0, x=0.0, y=0.0, roll=0.0, pitch=0.0, yaw=0.0, open=25.0, ex=0.0, ez=0.0, lu=12.0, ld=25.0, tuck=0.0, fl=0.0, fr=0.0, bl=0.0, br=0.0, wide=0.0)
KEYS = list(BASE)
S = lambda **k: tuple({**BASE, **k}[n] for n in KEYS)
m.stance({})


def live_of(states, L):
    x = sorted(states); y = np.array([states[k] for k in x], float)
    tab = np.stack([pchip(x, list(y[:, i]), np.arange(L + 1)) for i in range(y.shape[1])], 1)

    def live(a, f):
        s = dict(zip(KEYS, tab[f]))
        a._set('body', quat((s['pitch'], s['roll'], s['yaw'])), Vector((s['x'], s['y'], -s['drop'])))
        for n, q in (('.L', 1), ('.R', -1)):
            a._set('shell' + n, Quaternion(Vector(HAX * [q, 1, 1]), math.radians(s['open'] * q)))
        a._set('eye', quat((s['ex'], 0, s['ez'])))
        a._set('lidu', quat((-s['lu'], 0, 0))); a._set('lidd', quat((s['ld'], 0, 0)))
        for n, (h, k, ft) in LEG.items():
            for e, q in (('.L', 1), ('.R', -1)):
                t = ft * [q, 1, 1]
                c = 1 - .85 * s['tuck'] + .10 * s['wide']
                lift = s[('f' if n == 'F' else 'b') + ('l' if q > 0 else 'r')]
                t = A(t[0] * c, t[1] * c, t[2] + lift)
                pole = unit(A(q * 1.0, -1 if n == 'F' else 1, 0)) * (.9 - 1.9 * s['tuck']) + UP * 1.0
                a.reach(f'thigh{n}{e}', f'shin{n}{e}', f'foot{n}{e}', t, pole, Quaternion())
    return live


def play(name, L, states, K=None, loop=False, step=2, **ev):
    states = {0: S(), L: S(), **states}
    m.clip(name, L, Act(m, L, K or {}, live_of(states, L), (), loop, step).done(), loop=loop, **ev)


play('idle', 90, {14: S(ez=0, drop=.008), 24: S(ez=17, ex=2, drop=.018, open=26.5, yaw=2), 40: S(ez=17, ex=2, drop=.026, open=27.5, yaw=2), 52: S(ez=-15, ex=-3, drop=.022, open=27, yaw=-2),
                  61: S(ez=-15, ex=-3, drop=.014, yaw=-2), 64: S(ez=-13, lu=-2, ld=4, drop=.012, yaw=-2), 68: S(ez=-9, drop=.010, yaw=-1), 78: S(drop=.004)}, loop=True, step=2)

ATT, HIT = 66, 31
CH = dict(drop=.10, y=.06, wide=.8, open=52, pitch=-3)
K = {}
for i in range(3):
    show(K, f'fx_ch{i}', (9 + 3 * i, 1.9), (16 + 3 * i, .75), (23, .62), (25, 1.25), (28, 0))
show(K, 'fx_glow', (10, .15, (0, 0, 0), (0, 0, 0)), (20, .75, (0, 0, 0), (0, 50, 0)), (25, .60, (0, 0, 0), (0, 80, 0)), (28, 1.35, (0, 0, 0), (0, 95, 0)), (38, 1.10, (0, 0, 0), (0, 130, 0)), (44, 0, (0, 0, 0), (0, 150, 0)))
for i, v in enumerate(MOTE):
    show(K, f'fx_mo{i}', (7 + i, .2, tuple(v)), (10 + i, 1.0, tuple(v * .85)), (18 + i // 2, .8, tuple(v * .15)), (20 + i // 2, 0, (0, 0, 0)))
show(K, 'fx_beam', (27, (.7, .05, .7)), (30, (1.15, 1, 1.15)), (32, (1, 1, 1)), (34, (1.18, 1, 1.18)), (36, (.95, 1, .95)), (38, (1.12, 1, 1.12)), (41, (.8, 1, .8)), (45, (.03, 1, .03)))
for i in range(3):
    d = BD * 5.0
    show(K, f'fx_run{i}', (28 + 3 * i, .5, (0, 0, 0)), (35 + 3 * i, 1.15, tuple(d)), (37 + 3 * i, 0, tuple(d * 1.1)))
show(K, 'fx_hit', (HIT - 1, .3, (0, 0, 0), (0, 0, 0)), (HIT + 2, 1.15, (0, 0, 0), (0, 12, 0)), (HIT + 6, .95, (0, 0, 0), (0, 24, 0)), (HIT + 9, 1.1, (0, 0, 0), (0, 36, 0)), (HIT + 15, 0, (0, 0, 0), (0, 60, 0)))
show(K, 'fx_hring', (HIT, .2), (HIT + 5, 1.0), (HIT + 10, 1.5), (HIT + 12, 0))
for i, e in enumerate(FLAME):
    j = i % 3
    show(K, f'fx_fl{i}', (HIT + j, .2), (HIT + 4 + j, 1.05), (HIT + 9 + j, .85), (HIT + 13 + j, 1.0, (0, 0, .06)), (HIT + 20 + j, 0, (0, 0, .30)))
for i, v in enumerate(SPK):
    show(K, f'fx_sp{i}', (HIT + 1, .6, (0, 0, 0), (0, 0, 0)), (HIT + 8, 1.2, tuple(v * .8), (90, 40 * i, 0)), (HIT + 16, .9, tuple(v * 1.15 - A(0, 0, .2)), (200, 60 * i, 0)), (HIT + 21, 0, tuple(v * 1.25 - A(0, 0, .55)), (260, 70 * i, 0)))
play('attack', ATT, {6: S(drop=.05, y=-.02, open=16, lu=6, ld=14), 13: S(**{**CH, 'open': 58}, lu=40, ld=44), 24: S(**CH, lu=44, ld=48, ex=0), 27: S(**{**CH, 'drop': .14, 'y': .02}, lu=38, ld=42, ex=-5),
                     31: S(**{**CH, 'drop': .07, 'y': .20, 'pitch': -7, 'open': 64}, lu=48, ld=50, ex=-1), 40: S(**{**CH, 'drop': .08, 'y': .17, 'pitch': -6, 'open': 60}, lu=46, ld=48, ex=-1),
                     47: S(drop=.10, y=.08, open=34, lu=10, ld=18, pitch=1), 56: S(drop=.02, open=22, lu=18, ld=26)}, K, hit=HIT)

DEF, GA, GB = 66, 13, 48
SHUT = dict(drop=.375, open=0, tuck=1, lu=-1, ld=1)
K = {}
show(K, 'fx_ground', (10, .5), (13, 1.0), (17, 1.18), (20, 0))
show(K, 'fx_dome', (12, .72), (17, 1.03), (20, 1.0), (27, 1.0), (31, .965), (36, 1.0), (GB - 2, 1.0), (GB + 2, 1.05), (GB + 5, 0))
show(K, 'fx_blow', (27, .2), (30, 1.0), (34, 1.4, (0, 0, 0), (0, 20, 0)), (38, 0, (0, 0, 0), (0, 30, 0)))
play('defend', DEF, {5: S(drop=-.03, open=34, lu=14, ld=20), 10: S(**{**SHUT, 'drop': .34, 'open': 3}), 12: S(**{**SHUT, 'drop': .385}), 15: S(**SHUT), 27: S(**SHUT), 31: S(**{**SHUT, 'y': .10}, pitch=-2), 37: S(**{**SHUT, 'y': .02}), GB: S(**SHUT),
                     55: S(drop=.10, open=14, tuck=.15, lu=8, ld=16), 60: S(drop=-.01, open=28)}, K, guard=(GA, GB))

SUM = 60
K = {}
show(K, 'fx_ground', (16, .6), (21, 1.0), (27, 1.25), (30, 0))
show(K, 'fx_glow', (31, .3), (35, .85, (0, 0, 0), (0, 40, 0)), (41, 0, (0, 0, 0), (0, 80, 0)))
play('summon', SUM, {0: S(**SHUT), 11: S(**SHUT), 15: S(**{**SHUT, 'open': 7}), 18: S(**{**SHUT, 'open': 6}), 25: S(drop=.10, open=20, tuck=0, lu=-1, ld=1), 29: S(drop=-.02, open=50, lu=2, ld=6), 34: S(drop=.03, open=60, lu=44, ld=48, wide=.4),
                     40: S(open=54, lu=30, ld=38, ez=16, yaw=4), 47: S(open=36, lu=24, ld=34, ez=-14, yaw=-3), SUM: S()}, K)


def shots(path, views, clip=None, frame=0, size=560):
    """A quick contact sheet through the kit's preview."""
    m.U, m.H, m._forms, m._dress = .36, 1.6, [], lambda: None
    Human.preview(m, path, views, clip, frame, size=size)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        V = dict(big=(('body', 30, 8), ('body', 150, 25), ('body', -45, 58), ('body', 45, 58)), near=((tuple(E0 + A(0, -.1, 0)), 1.0), (tuple(A(.6, -.6, .5)), 1.1), (tuple(A(0, .3, 1.0)), 1.3)))
        if clip == 'near':
            shots(sys.argv[1], [(V['near'][0], 20, 5), (V['near'][1], 40, 10), (V['near'][2], 180, 40), (V['near'][0], 50, 10)], size=600)
        elif fr:
            shots(sys.argv[1], [('body', 35, 14)] * len(fr), clip, [int(x) for x in fr], 460)
        else:
            shots(sys.argv[1], V['big'], size=600)
    else:
        c = dict(zip(('frame', 'yaw', 'pitch', 'zoom'), map(float, os.environ['CARD'].split(',')))) if 'CARD' in os.environ else {}
        m.finish(card=dict(clip='attack', frame=33, yaw=34, pitch=19, zoom=1.14, shift=(-.02, .0)) | c, ao=0 if '--draft' in sys.argv else .4, ao_tint='#20242c', soft=1)
