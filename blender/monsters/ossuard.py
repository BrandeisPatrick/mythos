"""Ossuard, Wall of the Fallen: a knight of bone and green old plate who has knelt for so long that his tomb door has become his shield. The
knight carved on it is himself, the hooded ones beside him are those he keeps. A broken sword, and on his back the banner of a company that is gone.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import show as _show
from human import _stitch


class Keeper(Human):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def add(s, geo, *a, **kw):
        """Shells of the helmet and the boots come far denser than their round shapes need."""
        if geo.w and geo.w[0] == 'map' and list(geo.w[1]) == ['head'] and len(geo.f) > 2500:
            geo.decimate(3400 if len(geo.f) > 8000 else 2200)
            geo.rigid('head')
        elif not geo.w and geo.mat == 'skin' and kw.get('bones') == ['shin.L', 'foot.L']:
            geo.decimate(1500)
        return super().add(geo, *a, **kw)

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Keeper('ossuard', 'Ossuard, Wall of the Fallen', H=2.0, build=dict(BUILD['m'], heads=7.5, wide=1.05), deck='Undead', attribute='EARTH', type='Warrior', level=3, role='small',
           atk=800, defense=2100, accent='#6dffc6', range='melee', reach=2.9,
           lore='When the gate was lost, he took the door of his own tomb and knelt down in its place. '
                'The army went home and told its children that the castle had grown a new wall, and that the wall had eyes.')
m.budget = 120000
U = m.U
J0, J1, J2, J3, J4 = '#0f312b', '#2a6a5c', '#559f8c', '#93d2be', '#d5f3e8'         # corroded jade, dark to light
C0, C1 = '#2a6658', '#62b09a'                                                        # cloth
BR, BR2, BR3 = '#c48b43', '#7d4f22', '#efc47c'                                       # old bronze
BONE, BONE1, BONE2 = '#f2ead6', '#d9ccad', '#a8987a'
EYE, PALE = '#7dffcf', '#eafff6'
m.hands(left=215, right=225)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .185 * U, _a, _p)              # where the closed fingers really meet
_g, _a, _p = m.grip[1]
m.grip[1] = (_g - np.cross(_a, _p) * .150 * U - _p * .160 * U, _a, _p)
plate_ = lambda k0, k1, f, k2=None: (lambda c: ramp([(0, k0), (1, k1)] if k2 is None else [(0, k0), (.55, k1), (1, k2)], np.clip(f(c), 0, 1)))


SGN = {}                                                                 # sheets whose outside is the other way round


def cloth(fn, nu, nv, th, wrap=False):
    """A sheet of cloth with two sides and round edges from fn(u, q) -> points (u across -1..1, q 0..1 down). Its outside is where the normal of
    (d/du x d/dq) points. g.u, g.q, g.out for colours and weights."""
    u = np.linspace(-1, 1, nu + 1)[:-1] if wrap else np.linspace(-1, 1, nu)
    q = np.linspace(0, 1, nv)
    G, Q = np.meshgrid(u, q)
    e = 1e-3
    P = fn(G, Q)
    s_ = SGN.get(fn, 1)
    N = s_ * np.cross(fn(G + e, Q) - fn(G - e, Q), fn(G, np.minimum(Q + e, 1)) - fn(G, np.maximum(Q - e, 0)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    taper = np.minimum(1, .45 + np.minimum(Q, 1 - Q) * 14)[..., None]
    if not wrap:
        taper = np.minimum(taper, np.minimum(1, .45 + (1 - np.abs(G)) * 14)[..., None])
    A_, B_ = P + N * th / 2 * taper, P - N * th / 2 * taper
    k = len(u)
    i = np.arange(nv * k).reshape(nv, k)
    j2 = lambda c: (c + 1) % k
    F = []
    for r in range(nv - 1):
        for c in range(k if wrap else k - 1):
            a, b, d, f = i[r, c], i[r, j2(c)], i[r + 1, j2(c)], i[r + 1, c]
            F.append((a, b, d, f)); F.append(tuple(nv * k + x for x in (f, d, b, a)))
    rim = [(i[-1, c], i[-1, j2(c)]) for c in range(k if wrap else k - 1)] + [(i[0, j2(c)], i[0, c]) for c in range(k if wrap else k - 1)]
    if not wrap:
        rim += [(i[r, 0], i[r + 1, 0]) for r in range(nv - 1)] + [(i[r + 1, -1], i[r, -1]) for r in range(nv - 1)]
    F += [(b, a, a + nv * k, b + nv * k) for a, b in rim]
    F = [f[::-1] for f in F] if s_ < 0 else F
    g = Geo(np.vstack([A_.reshape(-1, 3), B_.reshape(-1, 3)]), F, mat='cloth', sharp=180)
    g.u, g.q, g.out = np.tile(G.ravel(), 2), np.tile(Q.ravel(), 2), np.arange(2 * nv * k) < nv * k
    return g


def on_cloth(fn, us, qs, lift):
    """Points a little outside a sheet, and the outward normals there."""
    us, qs = np.asarray(us, float), np.asarray(qs, float)
    e = 1e-3
    N = SGN.get(fn, 1) * np.cross(fn(us + e, qs) - fn(us - e, qs), fn(us, np.minimum(qs + e, 1)) - fn(us, np.maximum(qs - e, 0)))
    N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12
    return fn(us, qs) + N * lift, N


def put(g, w):
    """w: {bone: weights}"""
    g.w = ('map', w, 0)
    return m.add(g)


def hem(fn, us, qs, r, col, wfn, lift=0.0, closed=False, mat='metal', sides=6):
    """A cord along a line (us, qs) of a sheet; wfn(u, q) gives its weights."""
    P, N = on_cloth(fn, us, qs, lift)
    c = cord(P, N, r, 1, closed, None, col, sides, mat)
    uu, qq = np.repeat(us, sides), np.repeat(qs, sides)
    if not closed:
        uu, qq = np.append(uu, [us[0], us[-1]]), np.append(qq, [qs[0], qs[-1]])
    return put(c, wfn(uu, qq))


def gem(p, n, r=.05, tall=1.0, rays=0, bone='head', up=None, col='#54ffc0'):
    n, R = unit(n), r * U
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    p_ = lambda g: m.add(g.aim(p, n, up), bone)
    p_(lathe([(0, -.4 * R), (1.18 * R, -.4 * R), (1.34 * R, 0), (1.20 * R, .24 * R), (1.0 * R, .12 * R)], 20, 1, 180).scale(1, tall, 1).paint(BR).use('metal'))
    g = lathe([(1.02 * R, .06 * R), (.92 * R, .32 * R), (.62 * R, .54 * R), (0, .66 * R)], 20, 1, 180).scale(1, tall, 1)
    p_(g.grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .35)), 'y').use('gem'))
    p_(ball((R * .16, R * .22, R * .05), 8, 4).move(-R * .30, R * .38 * tall, R * .54).paint('#ffffff').use('glow:#ffffff'))
    for i in range(rays):
        a = 2 * pi * i / rays
        p_(ball(R * .17, 8, 5).move(1.58 * R * cos(a), 1.58 * R * tall * sin(a), 0).paint(BR).use('metal'))



def bone_(P, r, N=FRONT, flat=.85, sides=10, bone=None, bones=None, ends=0.0, W=None):
    """A smooth bone along P: r = radius, ends = how much its two heads swell."""
    P = np.asarray(P, float)
    k = np.linspace(0, 1, len(P))
    rr = r * (1 - .18 * sin(pi * k)) * (1 + ends * (np.exp(-(k / .10) ** 2) + np.exp(-((1 - k) / .10) ** 2))) * np.minimum(1, .45 + 9 * np.minimum(k, 1 - k))
    g = cord(P, N, rr, flat, False, W, BONE, sides, 'bone')
    c = np.append(np.repeat(np.abs(2 * k - 1), sides), [1, 1])
    g.tint(BONE1, .8 * c ** 3)
    if W is not None:
        return m._put(g, g.cordw)
    return m.add(g, bone) if bone else m.fit(g)


# ================================================================ body: dark cloth, corroded plate, ribs of bone over it
m.shell(lambda c: lo(c.headless, 140.4 - c.z, (1.04 - c.sh) * 37, hi(c.arm + 3, 98.5 - c.z, c.z - 127)), .006,
        lambda c: ramp([(0, '#1b463d'), (.5, '#24594d'), (1, BONE)], .5 * smoothstep(c.fo, 1.36, 1.42) + .5 * smoothstep(c.fo, 1.36, 1.42)), None, mat='skin', relax=1)
bust = lambda c: 131 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 96, bust(c), c.trunk + 1), .030, plate_(J0, J1, lambda c: (c.z - 96) / 34, J2), BR, mat='bone', relax=10, trim_r=.012)
m.shell(lambda c: lo(bust(c) - 2.4, c.z - 112.5 + .16 * np.maximum(8 - c.ax, 0) ** 1.35 * (c.y < 0), 12.4 - c.ax), .078, plate_(J1, J2, lambda c: (c.z - 108) / 22, J3), BR, mat='bone', relax=16, trim_r=.014, hides=False)
for k in range(4):                                                       # ribs that hold the plate like a hand
    z0 = 119.5 - 4.6 * k
    a = np.linspace(.13, 2.62, 14)
    t = (a - a[0]) / (a[-1] - a[0])
    z = z0 - 4.2 * sin(pi * np.clip(t * 1.25, 0, 1)) * (1 - .1 * k) + 5.6 * t ** 1.4
    of = np.interp(t, [0, .3, .7, 1], [.115, .115, .105, .105]) - (.022 * (k > 1)) - .012 * k
    for q in (1, -1):
        P = m.torso(q * a, z, of * U)
        for _ in range(9):
            P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
        bone_(P, (.043 - .003 * k) * U, (P - A(0, .02, 0)) * [1, 1, 0], .80, 8)
for z_, r_ in ((120.5, .062), (115.6, .056), (111.0, .050), (106.6, .042)):      # the breastbone
    p = m.torso(np.zeros(1), z_, np.array([.118 * U - .010 * U * (z_ < 112)]))[0]
    m.fit(ball((r_ * U, .040 * U, .078 * U), 18, 12).move(*p).paint(BONE).tint(BONE1, lambda v, n: smoothstep(-n[:, 2], 0, 1)))
    m.parts[-1].mat = 'bone'
for i in range(7):                                                       # the spine
    z_ = 130.5 - 4.5 * i
    p = m.torso(np.array([pi]), z_, np.array([.105 * U]))[0]
    g = ball((.070 * U, .055 * U, .062 * U), 12, 8).move(*p)
    g = g + ball((.032 * U, .070 * U, .040 * U), 8, 6).rot(-25).move(*(p + A(0, .055, -.015) * U))
    m.fit(g.paint(BONE).tint(BONE1, lambda v, n: smoothstep(-n[:, 2], -.2, 1)).use('bone'))
n0 = len(m.parts)
m.gorget((J0, J2), 2, BR, high=141.8, wide=1.10, point=2.6)
m.parts[:] = [p_ for i, p_ in enumerate(m.parts) if i not in (n0 + 3, n0 + 7)]                 # without its fine second lines
# arms and legs
m.shell(lambda c: lo((c.up - .30) * 29, (.86 - c.up) * 29, c.arm + 1.5), .034, plate_(J2, J1, lambda c: c.up), BR, mat='bone')
m.shell(lambda c: lo((c.fo - .22) * 24, (1.0 - c.fo) * 24, c.arm), .034, plate_(J3, J1, lambda c: (c.fo - .2) / .8), BR, mat='bone', lift=lambda c: .075 * smoothstep(c.fo, .75, .24), trim_r=.013)
m.shell(lambda c: lo((c.fo - .98) * 24, (1.38 - c.fo) * 24, c.arm), .024, plate_(J2, J1, lambda c: (c.fo - 1) / .4), BR, mat='bone', relax=2, trim_r=.010)
m.shell(lambda c: lo((c.th - .14) * 40, (.86 - c.th) * 40, c.leg + 3), .036, plate_(J2, J1, lambda c: c.th), BR, mat='bone')
m.shell(lambda c: lo((c.sh - .06) * 37 + 5 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.95 - c.sh) * 37, c.leg), .046, plate_(J3, J1, lambda c: c.sh), BR, mat='bone', trim_r=.013)
m.shoes(J1, '#12322c', shaft=.24, trim=BR)
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    # elbows and knees: round heads of bone in a bronze cup
    for b, o, d, r in (('fore' + n_, m.P['elbow'] * [q, 1, 1], unit(A(q * .55, 1, .10)), .155), ('shin' + n_, m.limb('shin' + n_, np.array([.03]), np.array([0.]), np.array([-.05 * U]))[0], unit(A(q * .05, -1, .18)), .200)):
        m.add(lathe([(0, -.02), (r * .95, -.02), (r * 1.06, .03), (r * 1.0, .075), (r * .86, .07)], 28, 2, 180).scale(U).aim(o + d * .02 * U, d, UP).paint(BR if b[0] == 'f' else J2).use('metal' if b[0] == 'f' else 'bone'), b)
        g = lathe([(r * .92, .04), (r * .84, .10), (r * .58, .16), (r * .26, .185), (0, .19)], 28, 2, 180).scale(U)
        m.add(g.aim(o + d * .02 * U, d, UP).paint(BONE if b[0] == 'f' else J2).tint(BONE1 if b[0] == 'f' else J3, lambda v, n: smoothstep(-n[:, 2] if b[0] == 'f' else n[:, 2], -.1, .9)).use('bone'), b)
    # long bones laid along the shin and the forearm, like splints
    for nm, t0, t1, aa, of, r in (('shin', .22, .90, 0., .070, .038), ('fore', .34, .92, pi / 2, .080, .030)):
        t = np.linspace(t0, t1, 12)
        P = m.limb(nm + n_, t, np.full(12, aa), np.full(12, of * U))
        for _ in range(4):
            P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
        c_ = m.limb(nm + n_, np.array([.5]), np.array([aa]), np.array([.3 * U]))[0] - P[6]
        bone_(P, r * U, c_, .8, 10, nm + n_, ends=.75)

# ================================================================ helmet: jade dome, a mask of bone, ribs swept back over the skull
F = m.helm((J0, J1, J2), eye=EYE, trim=BR, slant=.30, slit=1.25, brow_=(BONE1, BONE), visor=lambda c: ramp([(0, BONE2), (.45, BONE1), (1, BONE)], (c.z - 139) / 11), crest=False, holes=False, keel=.045, muzzle=.050, wide=.98, brow=.035, top=.54, jaw=.26)
F._wear[2]['double'] = False
def cut_(pts, r):
    """A dark groove along points (x, z) of the mask."""
    q = spline(np.array(pts, float), 6)
    P = [F.spot(*a) for a in q]
    P = [a for a in P if a is not None]
    p, n = np.array([a[0] for a in P]), np.array([a[1] for a in P])
    k = np.linspace(0, 1, len(P))
    m.add(cord(p + n * .058 * U, n, r * U * np.minimum(1, .4 + 5 * np.minimum(k, 1 - k)), .5, False, None, '#17231f', 6, 'bone'), 'head')


for q in (1, -1):                                                         # long slots that run down to the chin, like the roots of teeth
    for x, z1, z0 in ((1.25, 148.3, 143.4), (3.25, 148.6, 144.9)):
        cut_([(q * x, z1), (q * x * .93, (z0 + z1) / 2), (q * x * .78, z0)], .024)
F.shell(lambda c: lo(150.5 - c.z, (c.aa - 1.52) * 9, c.z - 139.8), .072, (J1, J3), BR, mat='bone', trim_r=.012, lift=lambda c: .10 * smoothstep(c.z, 147, 140))      # a neck guard that flares out
HC = m.HC
for q in (1, -1):
    t = np.linspace(0, 1, 18)                                              # a heavy horn of bone sweeps back from each temple and lifts at its end
    P = HC + np.stack([q * (.47 + .20 * sin(pi * t * .75)), -.08 + .98 * t - .10 * t ** 3, .02 + .16 * t + .52 * t ** 2.6], 1) * U
    rr = U * (.115 * (1 - t) ** .72 + .016) * np.sqrt(np.minimum(1, .12 + 7 * t))
    g = cord(P, A(q, 0, .4), rr, .86, False, None, BONE, 12, 'bone')
    k = np.append(np.repeat(t, 12), [0, 1])
    g.tint(BONE1, .8 * smoothstep(k, .30, 0)); g.tint(BONE2, .55 * smoothstep(k, .72, 1))
    m.add(g, 'head')
    for t0 in (3, 5):                                                     # two bronze rings at its root
        N_ = unit(P[t0 + 1] - P[t0 - 1])
        m.add(ring(rr[t0] * 1.02, .020 * U, 22, 8, sharp=180).aim(P[t0], N_).paint(BR).use('metal'), 'head')
    gem(HC + A(q * .485, -.06, -.02) * U, A(q, -.30, .1), .070)
t = np.linspace(-.10, 2.62, 22)                                            # a comb of bronze and bone from brow to neck
P = HC + np.stack([0 * t, -cos(t) * .515 + .0, sin(t) * .575], 1) * U
m.add(cord(P, P - HC, .034 * U * np.minimum(1, .5 + 6 * np.minimum(np.linspace(0, 1, 22), 1 - np.linspace(0, 1, 22))), 1.2, False, None, BR, 10), 'head')
gem(F.spot(0, 157.4)[0] + A(0, -.075, .02) * U, F.spot(0, 157.4)[1], .066, 1.4)

# ================================================================ shoulders: a round guard with four ribs of bone over it
for q in (1, -1):
    n_ = '.L' if q > 0 else '.R'
    c = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n_, c, c + A(q * .3, 0, 0) * U, 'chest')
    for k in (1, 0):
        R = (.56 - .055 * k) * U
        e = unit(A(q * (.70 + .18 * k), -.05, .72 - .22 * k))
        o = c + A(q * (.03 + .055 * k), 0, -.03 - .165 * k) * U
        a1 = 1.30
        v = np.linspace(0 if k == 0 else .62, a1, 10 if k == 0 else 7)
        pf = [(R * sin(x), R * .80 * cos(x)) for x in v] + [((R - .035 * U) * sin(x), (R - .035 * U) * .80 * cos(x)) for x in v[::-1][:4]]
        g = lathe(pf, 28, 1, 180)
        g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], smoothstep(g.v[:, 2], R * .8 * cos(a1), R * .8))
        m.add(g.aim(o, e, FRONT).use('bone'), pad)
        t = np.linspace(0, 2 * pi, 32, endpoint=False)
        P = np.stack([R * sin(a1) * cos(t), R * sin(a1) * sin(t), np.full(32, R * .80 * cos(a1))], 1)
        m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), .019 * U, 1, True, None, BR).aim(o, e, FRONT), pad)
        if k == 0:
            for j in range(6):
                b0 = 2 * pi * j / 6 + pi / 6
                x = np.linspace(.22, a1 + .10, 12)
                P = np.stack([(R + .030 * U) * sin(x) * cos(b0), (R + .030 * U) * sin(x) * sin(b0), (R + .030 * U) * .80 * cos(x)], 1)
                g = cord(P, P, .036 * U * (1 - .35 * np.linspace(0, 1, 12)) * np.minimum(1, .5 + 5 * np.linspace(1, 0, 12)), .85, False, None, BONE, 8, 'bone')
                m.add(g.tint(BONE1, np.append(np.repeat(np.linspace(0, 1, 12) ** 2, 8), [0, 1]) * .8).aim(o, e, FRONT), pad)
            gem(o + e * (R * .80 + .035 * U), e, .115, 1.0, 0, pad)

# ================================================================ cloth and hip plates
torn = lambda x, n, d: 1 - d * (.5 + .5 * sin(x * n) * cos(x * n * .37 + 1.1))
m.skirt(100.5, 2.75, .72, gap=1.5, pleats=8, col=(C0, C1), inside=J0, trim=BR, off=.08, deep=.055, nb=12, seg=52, hem=lambda a: (.86 + .14 * float(smoothstep(abs(a), 1.0, 2.4))) * torn(a, 6.5, .12))
for i, (aa, L, W_) in enumerate(((-.90, .86, .62), (.90, .86, .62), (-1.75, .92, .66), (1.75, .92, .66), (-2.62, .82, .62), (2.62, .82, .62))):
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    o = m.torso(np.array([aa]), 101.0, np.array([.15 * U]))[0]
    m.add(tone(petal(o, -UP + r_ * .42, r_, L * U, W_ * U, 8, bud(12, .25, .50, .60, .05), .034 * U, -.22, 14, 12, 0), [(0, J1), (.6, J2), (1, J3)], J0, BR, .10).use('bone'), b)
m.belt(101.0, .115, .085, J1, trim=BR, tilt=0, thick=.036, mat='bone')
gem(m.torso(np.zeros(1), 101.0, np.array([.150 * U]))[0], FRONT, .100, 1.2, 0, 'hips')

# ================================================================ the tomb door, his shield. At rest it stands far in front of him
DW, DS, DY, DT = .43, .80, -1.70, .075                                     # half width, where the arch begins, its place, its thickness
DO = A(0, DY, 0)
m.bone('door', DO, DO + UP * .6, 'root')


def arch_top(x, w=DW, zs=DS, c=.22):
    x = np.abs(np.asarray(x, float))
    s = np.sqrt(x * x + (.05 * w) ** 2) - .05 * w * (1 - x / w)              # a softly rounded point
    return zs + np.sqrt(np.maximum((w * (1 + c)) ** 2 - (s + c * w) ** 2, 0))


def arch_line(w, z0, n=22, zs=DS, rc=.05):
    """The outline of the door with half width w from its left foot over the point to the right one: (x, z)."""
    x = w * sin(np.linspace(-pi / 2, pi / 2, 2 * n + 1))
    P = [(-w + rc, z0), (-w + rc * .3, z0 + rc * .3), (-w, z0 + rc)] + [(-w, z) for z in np.linspace(z0 + rc, zs, 8)[1:-1]] + list(zip(x, arch_top(x, w, zs)))
    P += [(w, z) for z in np.linspace(zs, z0 + rc, 8)[1:-1]] + [(w, z0 + rc), (w - rc * .3, z0 + rc * .3), (w - rc, z0)]
    return np.array(P)


TOP_Z = float(arch_top(np.array(0.)))
O_ = arch_line(DW, .0)
k_ = len(O_)
lay_ = lambda s, y: np.stack([O_[:, 0] * s[0], np.full(k_, y), .55 + (O_[:, 1] - .55) * s[1]], 1) + DO
slab = _stitch([np.array([[0, -DT / 2, .55]]) + DO, lay_((.5, .5), -DT / 2), lay_((.93, .965), -DT / 2), lay_((.985, .99), -DT * .42), lay_((1, 1), -DT * .22), lay_((1, 1), DT * .22), lay_((.985, .99), DT * .42), lay_((.93, .965), DT / 2), lay_((.5, .5), DT / 2),
                np.array([[0, DT / 2, .55]]) + DO], False, 180)
slab.col[:, :3] = ramp([(0, J1), (1, J2)], smoothstep(slab.v[:, 2], 0, TOP_Z))
m.add(slab.use('stone'), 'door')
at_y = lambda P, y: np.stack([P[:, 0], np.full(len(P), DY + y), P[:, 1]], 1)
f_ = -DT / 2
fr = arch_line(.375, .062, rc=.03)                                         # the frame: a heavy round moulding between two bronze lines
m.add(cord(at_y(fr, f_ - .006), FRONT, .044, .80, True, None, J2, 12, 'stone').tint(J3, lambda v, n: smoothstep(n[:, 2] - n[:, 1] * .3, .2, 1.1)), 'door')
m.add(cord(at_y(arch_line(DW * .992, .010), 0), np.column_stack([O_[:, 0], 0 * O_[:, 0], O_[:, 1] - .55]), .017, 1, True, None, BR, 8), 'door')
IN_ = arch_line(.322, .118, rc=.012)
m.add(cord(at_y(IN_, f_ - .012), FRONT, .0095, .9, True, None, EYE, 6, 'glow:' + EYE), 'door')
m.add(cord(at_y(arch_line(.337, .100, rc=.02), f_ - .024), FRONT, .0085, .9, True, None, BR3, 6), 'door')


def relief(x, z):
    """Height of the carving in metres: the knight asleep with his sword, four hooded ones in niches beside him. -> height, mask of the figures"""
    dome = lambda cx, cz, rx, rz, h, e=.5: h * np.maximum(1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2, 0) ** e

    def limb_(x0, z0, x1, z1, r0, r1, h):
        d = np.array([x1 - x0, z1 - z0]); t = np.clip(((x - x0) * d[0] + (z - z0) * d[1]) / (d @ d), 0, 1)
        r = r0 + (r1 - r0) * t
        return h * np.sqrt(np.maximum(1 - (np.hypot(x - x0 - d[0] * t, z - z0 - d[1] * t) / r) ** 2, 0))
    ax = np.abs(x)
    f = []
    # robe: a long bell of folds from the belt to the feet
    t = np.clip((.60 - z) / .40, 0, 1)
    w = .082 + .050 * t
    robe = .036 * np.sqrt(np.maximum(1 - (ax / w) ** 2, 0)) * (1 + .16 * cos(ax / w * 9.5) * t) * (z > .195) * (z < .62)
    f += [robe, dome(0, .70, .105, .150, .050), dome(0, .805, .152, .060, .046)]             # chest and shoulders
    for q in (1, -1):
        f += [dome(q * .118, .800, .052, .058, .056), limb_(q * .128, .775, q * .112, .665, .034, .030, .050), limb_(q * .112, .665, q * .018, .690, .030, .024, .060),
              dome(q * .045, .185, .034, .030, .036)]
    f += [dome(0, .925, .066, .083, .066), limb_(0, .960, 0, .885, .012, .008, .076)]       # helmet and its ridge
    sword = np.maximum(limb_(0, .665, 0, .235, .021, .012, .066), limb_(-.062, .640, .062, .640, .014, .014, .066))
    sword = np.maximum(sword, dome(0, .745, .024, .024, .070))
    knight = np.maximum.reduce(f)
    slit = np.exp(-((z - .930) / .0075) ** 2) * (ax < .043)
    knight = knight - .020 * slit * (knight > .02)
    # the others, smaller, each in a niche with a round arch
    for cz in (.30, .60):
        for q in (1, -1):
            cx = q * .232
            nk = np.maximum.reduce([dome(cx, cz + .125, .032, .040, .034), dome(cx, cz + .045, .050, .060, .030),
                                    .026 * np.sqrt(np.maximum(1 - ((x - cx) / (.044 + .016 * np.clip((cz + .06 - z) / .12, 0, 1))) ** 2, 0)) * (z > cz - .085) * (z < cz + .06)])
            nk = nk - .016 * np.exp(-((x - cx) / .016) ** 2 - ((z - cz - .118) / .020) ** 2)
            knight = np.maximum(knight, nk)
    lines = np.zeros_like(x)
    for cz in (.30, .60):
        d = np.hypot(ax - .232, np.maximum(z - (cz + .110), 0))
        lines = np.maximum(lines, .017 * np.exp(-((d - .070) / .0075) ** 2) * (z > cz - .10) * (ax > .1))
        lines = np.maximum(lines, .017 * np.exp(-((z - cz + .100) / .008) ** 2) * (np.abs(ax - .232) < .078))
    d = np.hypot(x, z - .925)                                                # a halo of rays behind his head
    lines = np.maximum(lines, .015 * np.exp(-((d - .135) / .008) ** 2) * (z > .86))
    an = np.arctan2(x, z - .925)
    lines = np.maximum(lines, .013 * np.exp(-(((an / .34 + .5) % 1 - .5) * .34 * d / .0075) ** 2) * (d > .148) * (d < .200) * (z > .905))
    return np.maximum(knight, sword), lines, sword


NX, NZ = 85, 118
ux = np.linspace(-1, 1, NX) * .318
Zt = arch_top(ux * .322 / .318, .322)
S_ = np.linspace(0, 1, NZ)
X = np.tile(ux, (NZ, 1)); Z = .122 + np.outer(S_, Zt - .124 - .003)
kn, ln, sw_ = relief(X, Z)
H_ = np.maximum(kn, ln)
for _ in range(2):                                                       # soft, as worn by many hands
    K_ = np.pad(H_, 1, mode='edge')
    H_ = .5 * H_ + .125 * (K_[:-2, 1:-1] + K_[2:, 1:-1] + K_[1:-1, :-2] + K_[1:-1, 2:])
g = Geo(np.stack([X, DY + f_ - .004 - H_, Z], -1).reshape(-1, 3), [(r * NX + c, r * NX + c + 1, (r + 1) * NX + c + 1, (r + 1) * NX + c) for r in range(NZ - 1) for c in range(NX - 1)], mat='stone', sharp=180)
g.col[:, :3] = ramp([(0, J0), (.4, J1), (1, '#3a7a6b')], smoothstep(Z.ravel(), .1, 1.2))
g.tint(J3, smoothstep(ln, .006, .014).ravel())
fg = smoothstep(kn, .006, .016).ravel()
K_ = H_.copy()
for _ in range(10):
    Q_ = np.pad(K_, 1, mode='edge'); K_ = .25 * (Q_[:-2, 1:-1] + Q_[2:, 1:-1] + Q_[1:-1, :-2] + Q_[1:-1, 2:])
crease = np.clip((K_ - H_) / .006, 0, 1).ravel()                          # what lies deep is darker, so that the figure reads from afar
g.tint(BONE1, fg); g.tint(BONE, (smoothstep(kn, .022, .055).ravel()) * fg)
g.tint('#5d6d5c', crease * fg * .85)
g.tint('#1c2a25', .95 * np.exp(-((Z - .930) / .010) ** 2).ravel() * (np.abs(X.ravel()) < .046))
g.tint(BR, smoothstep(sw_, .02, .045).ravel())
m.add(g.decimate(8700), 'door')
for q in (1, -1):                                                        # bronze straps that end in a round leaf, a stone where they meet the frame
    for z_ in (.235, .74):
        P = np.array([(q * (DW - .005), z_), (q * .39, z_), (q * .345, z_)])
        m.add(cord(np.column_stack([P[:, 0], np.full(3, DY + f_ - .032), P[:, 1]]), FRONT, np.array([.030, .032, .022]), .55, False, None, BR, 10), 'door')
        m.add(ball((.030, .022, .042), 14, 10).move(q * .335, DY + f_ - .030, z_).paint(BR).use('metal'), 'door')
        m.add(ball((.012, .010, .012), 10, 6).move(q * .398, DY + f_ - .056, z_).paint(BR3).use('metal'), 'door')
gem(A(0, DY + f_ - .036, TOP_Z - .070), FRONT, .175, 1.25, 0, 'door')
m.add(block((DW * 2 - .02, DT * 1.35, .075), 1, .018, 3).move(0, DY, .040).paint(BR).tint(BR2, lambda v, n: smoothstep(-n[:, 2], 0, 1)).use('metal'), 'door')      # the bronze shoe
# its back: two bands, a cross brace, and the bar he holds
for z_ in (.22, .66):
    m.add(cord(np.array([(x, DY + DT / 2 + .004, z_) for x in np.linspace(-DW * .97, DW * .97, 9)]), A(0, 1, 0), .034, .45, False, None, BR, 10), 'door')
    for x in (-.30, -.10, .10, .30):
        m.add(ball((.013, .010, .013), 10, 6).move(x, DY + DT / 2 + .020, z_).paint(BR3).use('metal'), 'door')
GRIP = A(0, DY + DT / 2 + .070, .93)
m.add(rod([GRIP + A(0, -.07, -.17), GRIP + A(0, -.01, -.14), GRIP + A(0, 0, -.08), GRIP + A(0, 0, .08), GRIP + A(0, -.01, .14), GRIP + A(0, -.07, .17)], .017, 12, 4).paint(BONE1).use('bone'), 'door')
m.add(cord(at_y(arch_line(.375, .062, rc=.03), DT / 2 + .002), A(0, 1, 0), .016, .8, True, None, BR, 8), 'door')
gem(A(0, DY + DT / 2 + .004, .44), A(0, 1, 0), .15, 1.3, 8, 'door')
KS = .92                                                                 # the whole door a little smaller, so that his eyes clear its top
for p_ in m.parts:
    if list(p_.w[1]) == ['door']:
        p_.v = DO + (p_.v - DO) * KS
GRIP, TOP_Z = DO + (GRIP - DO) * KS, TOP_Z * KS

# ================================================================ the broken sword
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x * U + pn * y * U + ax * z * U
Q = lambda *q: np.array([B(*x) for x in q])
m.bone('sword', B(0, 0, .30), B(0, 0, 2.0), 'hand.R')
m.add(rod(Q((0, 0, -.40), (0, 0, .34)), .046 * U).paint('#1b463d').use('skin'), 'hand.R')
h = np.linspace(0, 1, 40)
m.add(cord(g_ + np.outer(.049 * U * cos(h * 26), side) + np.outer(.049 * U * sin(h * 26), pn) + np.outer((-.36 + .64 * h) * U, ax), np.outer(cos(h * 26), side) + np.outer(sin(h * 26), pn), .010 * U, 1, False, None, BR, 6), 'hand.R')
m.add(ball((.115 * U, .085 * U, .115 * U), 22, 14).aim(B(0, 0, -.48), ax, side).paint(BR).use('metal'), 'hand.R')
gem(B(0, .080, -.48), pn, .055, bone='hand.R', up=ax); gem(B(0, -.080, -.48), -pn, .055, bone='hand.R', up=ax)
P = Q(*[(x, 0, .37 + .10 * abs(x / .52) ** 2) for x in np.linspace(-.52, .52, 15)])                # the guard is a single bone
bone_(P, .062 * U, pn, .8, 12, 'sword', ends=.45)
m.add(lathe([(0, 0), (.10 * U, 0), (.14 * U, .05 * U), (.12 * U, .13 * U), (0, .15 * U)], 24, 2, 180).aim(B(0, 0, .30), ax, side).paint(BR).use('metal'), 'sword')
xs = np.linspace(-1, 1, 17)
teeth = lambda x: 2.05 + .16 * sin(x * 4.2 + .5) + .34 * x
prof = lambda x: .010 + .040 * (1 - abs(x) ** 1.7) ** .8
rows = []
for t in np.linspace(0, 1, 12):
    wd = .185 - .012 * sin(pi * t)
    zz = [.45 + (teeth(x) - .45) * t for x in xs]
    rows.append(np.vstack([[B(x * wd, prof(x), v) for x, v in zip(xs, zz)], [B(x * wd, -prof(x), v) for x, v in zip(xs, zz)][::-1]]))
st = rings(rows, True)
x_ = np.abs((st.v - g_) @ side / U) / .185
st.col[:, :3] = ramp([(0, '#4f9c8a'), (.30, '#8cc7b7'), (.62, '#a9dccb'), (.72, '#e8f8f1'), (1, '#f6fffb')], x_)
m.add(st.tint(EYE, smoothstep((st.v - g_) @ ax / U, 1.75, 2.2) * .7).use('bone'), 'sword')
for s_ in (1, -1):
    m.add(cord(Q(*[(0, s_ * .050, v) for v in np.linspace(.60, 1.62, 10)]), pn * s_, .014 * U * np.minimum(1, .4 + 4 * np.linspace(1, 0, 10)), .8, False, None, BR), 'sword')

# ================================================================ the banner on his back
SP = m.torso(np.array([pi]), 121, np.array([.16 * U]))[0] + A(-.34, .02, 0) * U
PD = unit(A(-.62, .06, 1))
m.bone('pole', SP, SP + PD * .4, 'chest')
PT = SP + PD * 1.28
m.add(rod([SP - PD * .34, SP + PD * .3, SP + PD * .8, PT], [.021, .019, .018, .017], 12, 3).paint(BR2).tint(BR, lambda v, n: smoothstep(n[:, 0] - n[:, 1], -.5, .8)).use('metal'), 'pole')
for t in (.02, .92):
    m.add(ring(.021, .012, 18, 8, sharp=180).aim(SP + PD * t, PD).paint(BR3).use('metal'), 'pole')
m.add(lathe([(0, 0), (.022, .005), (.034, .035), (.020, .065), (.030, .095), (.026, .135), (0, .185)], 20, 3, 180).aim(PT - PD * .01, PD).paint(BR3).use('metal'), 'pole')
CX = unit(A(1, .30, .10))                                                  # the crossbar, hung a little askew
CB = SP + PD * 1.18
BW = .30
bone_([CB + CX * BW * 1.18 * x for x in np.linspace(-1, 1, 15)], .021, UP, 1, 10, 'pole', ends=.5)
BL = .98
BNO = unit(np.cross(UP, CX)) * -1                                          # the banner's front looks the way he looks
BNO = BNO if BNO[1] < 0 else -BNO


def banner(u, q):
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    L = BL * (1 - .20 * (.5 - .5 * cos(u * pi * 3.0)) - .10 * np.abs(u))
    f = .026 * cos(u * pi * 2.5) * smoothstep(q, .05, .9) + .055 * sin(q * 4.2 + u * .8) * q
    return CB + np.multiply.outer(u * BW * (1 - .06 * sin(q * pi)), CX) - np.multiply.outer(q * L + .012, UP) + np.multiply.outer(f, BNO) - np.multiply.outer(.09 * q, A(0, -1, 0)) + np.multiply.outer(.05 * np.cos(u * 0) * q, A(-1, 0, 0))


SGN[banner] = 1
pb = [banner(0., v) for v in (.0, .33, .66, 1.0)]
for i in range(3):
    m.bone(f'flag{i + 1}', pb[i], pb[i + 1], f'flag{i}' if i else 'pole')
m.soft.append(dict(bones=['flag1', 'flag2', 'flag3'], w=.36, gain=.8, amp=3.0, most=40))


def fw(u, q):
    f = np.asarray(q, float) * 3
    a, b, c = smoothstep(f, 0, .7), smoothstep(f, .7, 1.4), smoothstep(f, 1.7, 2.4)
    return {'pole': 1 - a, 'flag1': a * (1 - b), 'flag2': a * b * (1 - c), 'flag3': a * b * c}


g = cloth(banner, 30, 16, .012)
if (g.normals()[g.out] @ BNO).mean() < 0:
    SGN[banner] = -1
    g = cloth(banner, 30, 16, .012)
pl = .5 + .5 * cos(g.u * pi * 2.5)
g.col[:, :3] = ramp([(0, '#2c6b5d'), (.5, '#5fae98'), (1, '#a0d8c6')], np.clip(.55 + .35 * pl - .50 * g.q, 0, 1))
put(g, fw(g.u, g.q))
us = np.linspace(-1, 1, 44)
hem(banner, us, np.ones(44), .0065, BR, fw)
for s_ in (-1, 1):
    hem(banner, np.full(20, s_ * 1.0), np.linspace(0, 1, 20), .0065, BR, fw)
for sgn_ in (1, -1):                                                     # his sign on both sides: a door with a star of light in its middle
    li = sgn_ * .0095
    al = arch_line(.40, .0, 8, .55, .02)
    A_ = lambda k: (al[:, 0] * k, .66 - (al[:, 1]) * .43 * (.5 + .5 * k) + .0)
    x, z = A_(1.0)
    hem(banner, x, z, .0085, BONE, fw, li, True, 'bone')
    x, z = al[:, 0] * .70, .615 - al[:, 1] * .43 * .78
    hem(banner, x, z, .0045, BR3, fw, li, True)
    pq, nq = on_cloth(banner, np.array([0.]), np.array([.48]), li)
    gem(pq[0], nq[0] * sgn_, .125, 1.5, 0, 'flag2')


def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    if y.ndim == 1:
        return lambda f: float(pchip(x, y, float(f)))
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


# ================================================================ posture
FL = lambda x, y, yaw=0, lift=0.0, tilt=0.0: dict(rot=(tilt, 0, yaw), loc=tuple(A(x, y, lift) - DO))


def on_door(d, x):
    """Where a point of the door (as modelled) lies when the door is placed by d = FL(...)."""
    return quat(d['rot']) @ (Vector(x) - Vector(DO)) + Vector(DO) + Vector(d['loc'])


def take(p, d, lp=(.95, .35, -.25)):
    """The left hand on the bar of the door."""
    W = quat(d['rot'])
    p['door'] = d
    m.hold(p, 1, on_door(d, GRIP), W @ Vector(UP), W @ Vector((.15, -1, 0)), lp)
    return p


def kneel(hz=-1.90, lean=6, head=0, turn=-8, sword=A(-.50, -.20, .74), along=(-.30, -.72, .52), palm=(.8, -.4, 0), door=None, bow=0, rp=(-.9, .6, -.3), at=0.0):
    """One knee on the ground, the left foot planted, behind the door."""
    p = m.stand(1, 0, 1.1, 0)
    p['hips'] = dict(rot=(lean * .5, 0, turn), loc=(-.02, .10 * U + at, hz * U))
    p['spine'] = (lean * .6 + bow * .3, 0, -turn * .2); p['chest'] = (lean * .6 + bow * .3, 0, -turn * .2)
    p['neck'] = (-lean * .5 + bow * .4, 0, -turn * .2); p['head'] = (-lean * .9 + head + bow * .5, 0, -turn * .4)
    an = m.P['ankle'][2]
    m.place(p, 'leg.L', (.62 * U, -1.02 * U + at, an), (.30, -.7, 1), 20)
    m.place(p, 'leg.R', (-.52 * U, 2.00 * U + at, an + .34 * U), (-.15, -.9, -1), quat((54, 0, -8)))
    m.hold(p, -1, sword, along, palm, rp)
    return take(p, door or FL(.20, -.67, 13))


READY = kneel()
m.stance(READY)
REST = {n: m._D(READY, 'chest').to_quaternion().inverted() @ m._D(READY, 'upper' + n).to_quaternion() for n in ('.L', '.R')}


def tie(a, f):
    """Every frame: the left hand holds the bar, the shoulder guards take a part of the turn of the arms."""
    D = a.d('door')
    Wd = D.to_quaternion()
    g, ax_, pn_ = m.grip[1]
    al = Wd @ Vector(UP); pm = Wd @ Vector((.15, -1, 0)); pm = (pm - al * pm.dot(al)).normalized()
    M = lambda x, y: Matrix([list(x), list(y), list(Vector(x).cross(Vector(y)))]).transposed()
    W = (M(al, pm) @ M(Vector(unit(ax_)), Vector(unit(pn_ - ax_ * (pn_ @ ax_)))).transposed()).to_quaternion()
    w0 = Vector(m.bones['hand.L'][0])
    a.reach('upper.L', 'fore.L', 'hand.L', D @ Vector(GRIP) - W @ (Vector(g) - w0), (.95, .35, -.25), W)
    for n in ('.L', '.R'):
        q = a.d('chest').to_quaternion().inverted() @ a.d('upper' + n).to_quaternion() @ REST[n].inverted()
        a._set('pad' + n, Quaternion().slerp(q if q.w > 0 else -q, .40))


# ================================================================ effects: doors of light
def show(keys, bone, *k):
    """As in the kit, but a triple (x, y, z) means the figure's own axes for every effect that stands upright; the kit counts along the bone."""
    h, t, _ = m.bones[bone]
    if abs(unit(t - h)[2]) > .99:
        k = [(q[0], (q[1][0], q[1][2], q[1][1]), *q[2:]) if not np.isscalar(q[1]) else q for q in k]
    _show(keys, bone, *k)


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return m.bone(n, p, p + unit(d) * L, 'root')


def strip(P, C, w, stops, al):
    """A flat band of light along the closed line P in the XZ plane, C its middle; stops = [(across 0..1, colour, alpha)], inside to outside."""
    d = P - C
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    k = len(P)
    v = np.vstack([P + d * w * (q - .5) for q, _, _ in stops])
    c = np.vstack([np.tile([*rgb(cc), a * al], (k, 1)) for _, cc, a in stops])
    return Geo(v, [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in range(len(stops) - 1) for i in range(k)], c, mat='fx', sharp=180)


def light_door(O, w, zs, al=1.0, figure=True, pane=1.0):
    """The door again, in light: a bright frame, a fine line, a clear pane, and the sleeper with his sword in outline."""
    O = np.asarray(O, float)
    at_ = lambda L, y=0.0: np.stack([L[:, 0], np.full(len(L), y), L[:, 1]], 1) + O
    H = float(arch_top(np.array(0.), w, zs))
    C = O + UP * H * .45
    out = arch_line(w, .02, 16, zs, .05)
    g = strip(at_(out), C, w * .20, [(0, '#2fd79a', .35), (.35, '#c9ffea', .95), (.65, '#ffffff', 1), (1, '#2fd79a', .25)], al)
    g = g + strip(at_(arch_line(w * .80, .02 + w * .17, 16, zs, .03)), C, w * .045, [(0, '#7dffcf', .9), (1, '#eafff6', .95)], al)
    L = at_(arch_line(w * .90, .02 + w * .08, 16, zs, .04))
    k = len(L)
    v, c = [], []
    for q, cc, a in ((0, '#178263', .16), (.55, '#1d9c76', .26), (1, '#5fe8bb', .46)):
        v.append(C + (L - C) * q + A(0, .012, 0)); c.append(np.tile([*rgb(cc), a * al * pane], (k, 1)))
    g = Geo(np.vstack(v), [(r * k + i, r * k + (i + 1) % k, (r + 1) * k + (i + 1) % k, (r + 1) * k + i) for r in range(2) for i in range(k)], np.vstack(c), mat='fx', sharp=180) + g
    if figure:
        def bar(x0, z0, x1, z1, b, a=.95):
            p0, p1 = O + A(x0 * w, -.014, z0 * H), O + A(x1 * w, -.014, z1 * H)
            t = unit(p1 - p0); n = np.cross(t, A(0, 1, 0)) * b * w
            return Geo(np.array([p0 - t * b * w, p0 + n, p1 + n, p1 + t * b * w, p1 - n, p0 - n]), [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4)], np.array([[*rgb('#f4fffb'), a * al]] * 6), mat='fx', sharp=180)
        g = g + bar(0, .17, 0, .60, .038) + bar(-.24, .52, .24, .52, .034)
        a_ = np.linspace(0, 2 * pi, 25)[:-1]
        P = np.stack([.17 * w * cos(a_), 0 * a_ - .014, .74 * H + .20 * w * sin(a_)], 1) + O
        g = g + strip(P, O + A(0, -.014, .74 * H), w * .05, [(0, '#7dffcf', .8), (.5, '#ffffff', 1), (1, '#7dffcf', .5)], al)
        for j in range(7):                                               # rays round his head
            b0 = math.radians(-15 + 35 * j)
            g = g + bar(.36 * cos(b0), .74 + .36 * sin(b0) * w / H, .48 * cos(b0), .74 + .48 * sin(b0) * w / H, .016, .9)
    return g


FLY = A(.05, -1.95, .18)                                                  # the blow leaves the door as a door of light
fxb('fx_door', FLY); m.add(light_door(FLY, .50, .80), 'fx_door')
END = A(.05, -2.95, .95)
fxb('fx_star', END); m.add(star(1.30, 6, .10, '#ffffff', '#7dffcf').aim(END, (0, 1, .55), UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_ring{i}', A(0, 0, .03))
    m.add((disc_ring(1.0, .20, 56, '#ffffff', '#35d9a0', .95, 0) + disc_ring(.74, .035, 56, '#d8fff0', '#35d9a0', .85, .2)).move(0, 0, .03 + .012 * i), n)
STONES = []
for i, (x, y, w) in enumerate(((-.78, -2.15, .20), (.86, -2.25, .20), (-1.02, -2.80, .24), (1.10, -2.90, .24), (-.62, -3.35, .22), (.70, -3.40, .22))):
    n = fxb(f'fx_stone{i}', A(x, y, .0))                                    # small doors rise to both sides: the fallen stand up with him
    m.add(light_door(A(x, y, 0), w, w * 1.9, .95, False, 1.5), n)
    STONES.append(n)
GATE = A(.04, -1.02, 0)
fxb('fx_gate', GATE); m.add(light_door(GATE, .74, 1.10, 1.0), 'fx_gate')
fxb('fx_gate2', GATE + A(0, -.10, 0)); m.add(strip(np.stack([arch_line(.90, .02, 16, 1.18, .05)[:, 0], np.zeros(len(arch_line(.90, .02, 16, 1.18, .05))), arch_line(.90, .02, 16, 1.18, .05)[:, 1]], 1) + GATE - A(0, .10, 0), GATE + A(0, -.10, .8), .07, [(0, '#2fd79a', .2), (.6, '#ffffff', 1), (1, '#7dffcf', .4)], .9), 'fx_gate2')

# ================================================================ moves
BREATH = kneel(-1.885, 4, -3, -6, A(-.505, -.205, .755), (-.32, -.70, .54))
m.play('idle', 90, {0: READY, 45: BREATH}, m.blink({}, 36, 80, shut=.12), tie, loop=True, step=3)


def bash(p, d, sword, along, palm=(.8, -.4, 0), rp=(-.9, .6, -.3)):
    m.hold(p, -1, sword, along, palm, rp)
    return take(p, d)


ATT, HIT = 68, 28
COIL = kneel(-1.96, 16, 2, -20, A(-.50, .10, .70), (-.45, -.55, .35), door=FL(.16, -.63, 18, .02, 5))
RISE = bash(m.fight(1, .62, .85, 22, 16, (0, -.9)), FL(.14, -.72, 10, .10, 4), A(-.56, .02, .98), (-.45, .20, .60))
SLAM = bash(m.fight(1, .72, 1.10, -8, 20, (0, -3.7)), FL(.05, -1.66, 2, .16, -5), A(-.62, -.56, 1.02), (-.35, .75, .35))
HOLD = bash(m.fight(1, .76, 1.10, -10, 22, (0, -3.8)), FL(.05, -1.70, 2, .12, -7), A(-.63, -.52, .98), (-.35, .78, .28))
DROP = bash(m.fight(1, .80, .95, 6, 12, (0, -1.6)), FL(.14, -.96, 8, .06, 0), A(-.54, -.40, .90), (-.35, -.30, .60))
K = m.blink({}, 54, shut=.12)
FA = lambda y, z=0.0: (0, y - FLY[1], z)
show(K, 'fx_door', (HIT - 4, .75, FA(-1.55)), (HIT, 1.0, FA(-2.05)), (HIT + 5, 1.28, FA(-2.95, -.10)), (HIT + 10, 1.40, FA(-3.25, -.12)), (HIT + 14, (.05, 1, 1.5), FA(-3.35, -.12)))
show(K, 'fx_star', (HIT + 1, .2), (HIT + 4, 1.15), (HIT + 10, .02))
show(K, 'fx_ring0', (HIT, .2, (0, -1.95, 0)), (HIT + 6, 1.35, (0, -2.4, 0)), (HIT + 13, 1.8, (0, -2.6, 0)), (HIT + 16, .02, (0, -2.6, 0)))
show(K, 'fx_ring1', (HIT + 4, .2, (0, END[1], 0)), (HIT + 11, 1.4, (0, END[1], 0)), (HIT + 17, 1.8, (0, END[1], 0)), (HIT + 20, .02, (0, END[1], 0)))
for i, n in enumerate(STONES):
    t0 = HIT + 1 + 2 * (i // 2)
    show(K, n, (t0, (1, 1, .05)), (t0 + 4, (1.05, 1, 1.15)), (t0 + 7, 1.0), (t0 + 14, 1.0), (t0 + 19, (1, 1, .02)))
m.play('attack', ATT, {9: COIL, 12: COIL, 19: RISE, HIT: SLAM, HIT + 9: HOLD, 52: DROP}, K, tie, hit=HIT)

DEF, GA, GB = 66, 13, 47
TUCK = kneel(-1.96, 20, 0, 4, A(-.42, -.06, .74), (-.35, .15, .90), door=FL(.04, -.67, 0, 0, 3))
SHOVE = kneel(-1.99, 25, 4, 4, A(-.42, .00, .70), (-.35, .20, .88), door=FL(.04, -.64, 0, 0, 6))
K = m.blink({}, 27, 57, shut=.35)
show(K, 'fx_gate', (GA - 5, (1, 1, .03)), (GA + 2, (1.02, 1, 1.07)), (GA + 6, 1.0), (27, .985), (30, 1.07, (0, .06, 0)), (35, 1.0), (GB, 1.0), (GB + 7, (1, 1, .02)))
show(K, 'fx_gate2', (GA, .75), (GA + 6, 1.0), (27, .98), (31, 1.14), (37, 1.0), (GB, 1.0), (GB + 5, (1, 1, .02)))
show(K, 'fx_ring0', (GA - 3, .15), (GA + 4, 1.15), (28, 1.1), (33, 1.35), (GB, 1.15), (GB + 6, .02))
show(K, 'fx_ring1', (29, .3, (0, -.9, 0)), (37, 1.4, (0, -.9, 0)), (42, 1.7, (0, -.9, 0)), (45, .02, (0, -.9, 0)))
for i, n in enumerate(STONES[:4]):
    x, y, k = ((-1.02, -.80, 1.7), (1.10, -.80, 1.7), (-1.45, -.30, 1.15), (1.53, -.30, 1.15))[i]
    lo_ = tuple(A(x, y, 0) - m.bones[n][0])
    t0 = GA + 1 + 3 * (i // 2)
    show(K, n, (t0, (k, 1, .05), lo_), (t0 + 5, (k, 1, k * 1.08), lo_), (t0 + 8, k, lo_), (GB, k, lo_), (GB + 6, (k, 1, .02), lo_))
m.play('defend', DEF, {10: TUCK, 26: TUCK, 30: SHOVE, 36: TUCK, GB: TUCK}, K, tie, guard=(GA, GB))

# ---- summon: he kneels bowed behind the closed door; the lights wake, the banner falls open, he lifts the door and sets it down
SUM = 62
BOW = kneel(-1.96, 14, 0, -4, A(-.44, -.28, .80), (-.10, -.25, -.95), palm=(.8, -.4, 0), door=FL(.10, -.66, 4), bow=34, rp=(-.9, .5, .2))
WAKE = kneel(-1.94, 8, 0, -4, A(-.46, -.27, .82), (-.14, -.28, -.92), palm=(.8, -.4, 0), door=FL(.10, -.66, 4), rp=(-.9, .5, .2))
HEAVE = kneel(-1.62, -4, -4, -10, A(-.58, -.10, 1.02), (-.45, -.20, .80), door=FL(.17, -.62, 10, .30, -4))
DOWN_ = kneel(-1.97, 14, -4, -6, A(-.52, -.18, .72), (-.36, -.68, .50), door=FL(.20, -.67, 13))
K = {}
for f_, v in ((0, .05), (9, .05), (15, 1.5), (23, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
for f_, v in ((0, .22), (17, .22), (27, 1.10), (32, .96), (37, 1.0), (SUM, 1)):
    K.setdefault(f_, {})['flag1'] = dict(scale=(1, v, 1))
for i, n in enumerate(STONES):
    a = 2 * pi * (i + .5) / 6
    lo_ = tuple(A(1.12 * sin(a), 1.12 * cos(a) + .1, 0) - m.bones[n][0])
    show(K, n, (8 + 2 * i, (1.2, 1, .05), lo_), (15 + 2 * i, (1.2, 1, 1.3), lo_), (36, 1.2, lo_), (43, (1.2, 1, .02), lo_))
show(K, 'fx_ring0', (6, .15), (16, 1.30), (36, 1.30), (42, 1.6), (45, .02))
show(K, 'fx_ring1', (37, .2, (.2, -.64, 0)), (44, 1.3, (.2, -.64, 0)), (50, 1.75, (.2, -.64, 0)), (53, .02, (.2, -.64, 0)))
m.play('summon', SUM, {0: BOW, 9: BOW, 18: WAKE, 22: WAKE, 31: HEAVE, 37: DOWN_, 43: DOWN_, SUM: READY}, K, tie)


def card():
    """Seen from low in front of the door: the sword drawn back, the lights of the fallen behind him."""
    p = kneel(-1.88, 3, 0, -26, A(-.60, -.16, 1.04), (-.66, -.10, .74), door=FL(.27, -.66, -22), rp=(-.9, .5, -.6))
    K = {4: {'flag2': (4, -8, 0), 'flag3': (6, -12, 0)}}
    for f in (0, 4, 8):
        K.setdefault(f, {})
        K[f]['fx_ring0'] = dict(scale=.86, loc=(.08, .02, 0))
        for i, (x, y, k) in enumerate(((-.86, .15, 1.15), (.95, .55, 1.6), (.30, 1.05, 1.9))):
            K[f][STONES[i]] = dict(scale=k, loc=tuple(A(x, y, 0) - m.bones[STONES[i]][0]))
    m.play('card', 8, {0: p, 4: p, 8: p}, K, tie, soft=[])


m.card_pose = card

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if clip == 'card':
            card(); fr = ['4']
        v = (('body', 90, 3), ('body', -30, 8), ('head', 22, 3), ('body', 150, 20), ('body', 45, 58), ('body', -135, 58)) if not os.environ.get('V') else eval(os.environ['V'])
        m.preview(sys.argv[1], [('body', -34, 1)] if clip == 'card' else [((A(0, -.9, 1.0), 5.0), 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if len(fr) > 1 else 700)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=-34, pitch=1, zoom=1.24, shift=(.0, -.015)), soft=1, ao_tint='#23554a', ao=0 if '--draft' in sys.argv else .5)
