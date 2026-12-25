"""Necrolance, King of the Pale Riders: Hollowmere and Mammorth in one body. The crowned knight rises out of the back of a mammoth of bone and jade
plate; below his cloak nobody can say where one ends and the other begins. A gold ring broken into two halves stands behind his head, and the
lance in his hand burns down to a point of green fire.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import show as _show
from human import _helm_shape, _stitch


def thin(g, tris):
    """Fewer triangles; the weights come from the nearest old points."""
    old, w = g.v.copy(), g.w
    if sum(len(q) - 2 for q in g.f) <= tris:
        return g
    g.decimate(tris)
    if w and w[0] == 'map' and len(g.v) != len(old):
        kd = KDTree(len(old))
        for i, v in enumerate(old):
            kd.insert(v, i)
        kd.balance()
        I = [kd.find_n(v, 3) for v in g.v]
        J = np.array([[k for _, k, _ in q] for q in I]); D = 1 / (np.array([[d for *_, d in q] for q in I]) + 1e-5)
        D /= D.sum(1, keepdims=True)
        w = ('map', {b: (np.broadcast_to(a, len(old))[J] * D).sum(1) for b, a in w[1].items()}, 0)
    g.w = w
    return g


class King(Human):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def add(s, geo, *a, **kw):
        if geo.w and geo.w[0] == 'map' and geo.mat == 'bone' and list(geo.w[1]) == ['head'] and len(geo.f) > 2500:
            thin(geo, 3600 if len(geo.f) > 8000 else 2000)                 # shells of the helmet come far denser than their round shapes need
        return super().add(geo, *a, **kw)

    def slim(s, tris):
        """Leaves out what nobody can ever see, then thins every part by the same share until the whole figure has this many triangles."""
        s._dress()
        for f in s._forms:
            f._dress()
        if getattr(s, 'slimmed', False):
            return
        s.slimmed = True
        body = [p for p in s.parts if not p.fx]
        n0 = sum(len(q) - 2 for p in body for q in p.f)
        v, f, k = [], [], 0
        for p in body:
            v += [tuple(x) for x in p.v]; f += [tuple(i + k for i in q) for q in p.f]; k += len(p.v)
        bvh = BVHTree.FromPolygons(v, f)
        dirs = fib(84)
        for p in body:
            if p.mat in ('cloth', 'hair') or p.mat.startswith('glow') or p.sharp == 181:
                continue
            seen, far = set(), []
            for i, q in enumerate(p.f):                                    # from both sides: some plates are modelled inside out
                c = p.v[list(q)]
                n = np.cross(c[1] - c[0], c[2] - c[0]) if len(q) == 3 else np.cross(c[2] - c[0], c[3] - c[1])
                n = n / (np.linalg.norm(n) + 1e-12)
                h = dirs @ n
                o1, o2 = Vector(c.mean(0) + n * .005), Vector(c.mean(0) - n * .005)
                if any(bvh.ray_cast(o1, Vector(d), 3.0)[0] is None for d in dirs[h > .08]) or any(bvh.ray_cast(o2, Vector(d), 3.0)[0] is None for d in dirs[h < -.08]):
                    seen.update(q)
            keep = [q for q in p.f if any(x in seen for x in q)]            # and one row more, for what moves aside
            if len(keep) < len(p.f):
                use = sorted({i for q in keep for i in q})
                if len(keep) < 4:
                    p.f = []
                    continue
                new = {i: j for j, i in enumerate(use)}
                p.p0 = p._p0()[use]
                n_ = len(p.v)
                p.v, p.col, p.f = p.v[use], p.col[use], [tuple(new[i] for i in q) for q in keep]
                if p.w[0] == 'map':
                    p.w = ('map', {b: np.broadcast_to(a, n_)[use] for b, a in p.w[1].items()}, 0)
        s.parts = [p for p in s.parts if p.f]
        body = [p for p in s.parts if not p.fx]
        cnt = lambda p: sum(len(q) - 2 for q in p.f)
        n1 = sum(map(cnt, body))
        soft_ = [p for p in body if p.mat in ('hair', 'cloth', 'glow:' + EYE) or cnt(p) < 60 or p.sharp == 181]
        rest = [p for p in body if not any(p is x for x in soft_)]
        share = (tris - sum(map(cnt, soft_))) / sum(map(cnt, rest))
        if share < 1:
            for p in rest:
                thin(p, int(cnt(p) * share))
        print(f'  slim: {n0} -> {n1} without the unseen -> {sum(map(cnt, body))}, share {share:.2f}')

    def finish(s, **kw):
        s.slim(110000)
        return super().finish(**kw)

    def preview(s, *a, **kw):
        s.slim(110000)
        return super().preview(*a, **kw)

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = King('necrolance', 'Necrolance, King of the Pale Riders', H=3.0, build='m', deck='Undead', attribute='DARK', type='Warrior', level=8, role='fusion',
         atk=2700, defense=2300, accent='#6dffc6', range='melee', reach=4.2,
         lore='The knight without a grave asked the last mammoth to carry him home. They have been one rider ever since, and every morning one more of the dead falls in behind them.')
m.budget = 120000
U = m.U
J0, J1, J2, J3, J4 = '#0f312b', '#2a6a5c', '#5fae98', '#9ad6c3', '#d5f3e8'         # jade, dark to light
C0, C1, C2 = '#1b5145', '#418a78', '#b4e4d5'                                         # the cloak
GO, GO2, GO3 = '#f2bf55', '#a87a30', '#ffe6a8'                                       # gold
BR = GO
BONE, BONE1, BONE2 = '#f4eddb', '#dccfb0', '#a8987a'
HAIR = ('#8aa8a4', '#d6e6e2', '#ffffff')
EYE, PALE = '#7dffcf', '#eafff6'
FIRE = 'glow:#4dffb4'
SIDES = ((1, '.L'), (-1, '.R'))
G = 2.10 - m.P['hips'][2]                                                  # the king is modelled standing; the mammoth lifts him this high
LOW = A(0, 0, -G)
m.hands(left=105, right=232)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)              # where the closed fingers really meet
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



def flame(P, w, nrm=(0, -1, 0), c=((0, PALE), (.35, '#a4ffd9'), (1, '#2fdc9c')), sides=8, thick=.62):
    """A round lick of cold fire along a path: full near its foot, a soft point at the end."""
    P = spline(np.asarray(P, float), 4)
    q = np.linspace(0, 1, len(P))
    k = np.maximum((np.sin(pi * q ** .62) ** .8 * .98 + .02) * (1 - .25 * q), .03)
    g = sweep(P, nrm, w * k, w * k * thick, 0, sides)
    g.col[:, :3] = ramp(c, g.t)
    return g.use(FIRE)


def leaf_(o, d, nr, L, W, bend=0, curl=0, cols=((0, J1), (.6, J2), (1, J3)), thick=.03, shape=(10, .55, .50, .45, .05), cup=-.22, sides=12, rim=.11, crest=.012):
    """A curved plate with a rolled gold rim."""
    g = tone(petal(o, d, nr, L, W, bend, bud(*shape), thick, cup, sides, curl, crest), cols, J0, GO, rim).use('bone')
    g.sharp = 181                                                          # its painted rim must stay whole: slim() leaves it alone
    return g


# ================================================================ the mammoth. Its measures are those of the finished figure; bst() lowers it to the king
def bb(n, h, t, p):
    return m.bone(n, np.asarray(h, float) + LOW, np.asarray(t, float) + LOW, p)


def bst(g, bone=None, bones=None, power=5, w=None, both_=False):
    g = g.copy().move(*LOW)
    if w is not None:
        return put(g, w)
    return m.add(g, bone, bones=bones, power=power, mirror=both_)


bb('mb', (0, .35, 1.45), (0, -.35, 1.55), 'root')
h_, t_, _ = m.bones['hips']
m.bones['hips'] = (h_, t_, 'mb')                                          # the king grows out of it
bb('mneck', (0, -.62, 1.62), (0, -1.05, 1.78), 'mb')
bb('mhead', (0, -1.05, 1.78), (0, -1.75, 1.30), 'mneck')
TR = np.array([(0, -1.74, 1.24), (0, -1.90, .98), (0, -1.94, .70), (0, -1.98, .45), (0, -2.14, .30), (0, -2.32, .40)])
TRK = [bb(f'trunk{i + 1}', TR[i], TR[i + 1], f'trunk{i}' if i else 'mhead') for i in range(5)]
TL = [bb(f'mtail{i + 1}', a, b, f'mtail{i}' if i else 'mb') for i, (a, b) in enumerate((((0, 1.38, 1.60), (0, 1.56, 1.25)), ((0, 1.56, 1.25), (0, 1.62, .90))))]
LEG = {'f': ((.40, -.52, 1.48), (.47, -.60, .84), (.47, -.52, .27)), 'h': ((.38, 1.00, 1.40), (.46, .86, .80), (.46, 1.02, .27))}
for f_, (a, b, c) in LEG.items():
    for q, n_ in SIDES:
        s_ = A(q, 1, 1)
        bb(f_ + 'a' + n_, a * s_, b * s_, 'mb'); bb(f_ + 'b' + n_, b * s_, c * s_, f_ + 'a' + n_); bb(f_ + 'c' + n_, c * s_, (c + A(0, -.16, -.20)) * s_, f_ + 'b' + n_)
for q, n_ in SIDES:
    bb('ear' + n_, (q * .33, -1.05, 1.98), (q * .78, -.92, 1.55), 'mhead')

# ---- skull
parts = [ball((.36, .42, .37), 26, 18).move(0, -1.20, 1.90), tube([(0, -1.34, 1.88), (0, -1.60, 1.54), (0, -1.76, 1.24)], [.29, .235, .165], 24, 5)]
for q, _ in SIDES:
    parts += [tube([(q * .15, -1.36, 1.72), (q * .20, -1.58, 1.42), (q * .245, -1.74, 1.20)], [.15, .155, .150], 20, 5), ball((.115, .22, .10), 18, 12).move(q * .285, -1.26, 1.60),
              tube([(q * .10, -1.50, 1.93), (q * .24, -1.46, 1.90), (q * .345, -1.30, 1.83)], [.05, .075, .05], 14, 4)]
sk = fuse(parts, .030, 5, 5200)
sk.col[:, :3] = ramp([(0, BONE2), (.45, BONE1), (1, BONE)], smoothstep(sk.v[:, 2], 1.05, 2.0))
SKT = BVHTree.FromPolygons([tuple(v) for v in sk.v], [tuple(f) for f in sk.f])


def seat(p, d):
    """The skull's surface seen from p along d: point, normal."""
    h, n, _, _ = SKT.ray_cast(Vector(p), Vector(unit(d)))
    n = np.array(n)
    return np.array(h), n if n @ np.asarray(d) < 0 else -n


bst(sk.use('bone').surface('smooth'), 'mhead')
def facing(g, n):
    """Turns the faces of a small dish towards n."""
    if (g.normals() @ np.asarray(n, float)).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    return g


for q, n_ in SIDES:                                                        # deep sockets, a cold light that leaks backwards out of them, a hard brow
    p, n = seat((q * 1.2, -2.12, 1.80), (-q * .90, .70, .0))
    n = unit(n + A(q * .35, -.75, .0))
    fw_ = unit(A(0, -1, 0) - n * -n[1]); up_ = np.cross(fw_, n) * (1 if np.cross(fw_, n)[2] > 0 else -1)
    E = lambda a, b, l=0.0: p + fw_ * a + up_ * (b - .30 * a) + n * l       # along the head, up, outwards: everything slopes down to the front
    t = np.linspace(0, 2 * pi, 30, endpoint=False)
    rim_ = np.array([E(.142 * cos(v), (.092 if sin(v) < 0 else .070) * sin(v)) for v in t])
    v_ = np.vstack([rim_ + n * .012, p + (rim_ - p) * .6 - n * .012, [p - n * .020]])
    g = Geo(v_, [(k, (k + 1) % 30, 30 + (k + 1) % 30, 30 + k) for k in range(30)] + [(30 + k, 30 + (k + 1) % 30, 60) for k in range(30)], mat='skin', sharp=180)
    bst(facing(g, n).paint('#0b1a16'), 'mhead')
    bst(cord(rim_ + n * .012, n, .022, 1, True, None, BONE1, 8, 'bone'), 'mhead')
    for k_, cc, l in ((1.0, '#2fd79a', .010), (.72, EYE, .020), (.40, PALE, .030)):
        o_ = np.array([E(.004 + .112 * k_ * cos(v), (.054 if sin(v) < 0 else .030) * k_ * sin(v) * (1 - .3 * cos(v)), l) for v in t])
        c_ = E(.004, 0, l + .008)
        bst(facing(Geo(np.vstack([o_, [c_]]), [(k, (k + 1) % 30, 30) for k in range(30)], mat='glow:' + EYE, sharp=180), n).paint(cc), 'mhead')
    a = np.linspace(-.165, .175, 13)
    k = np.linspace(0, 1, 13)
    bst(cord(np.array([E(v, .080 + .018 * (1 - (v / .17) ** 2), .030) for v in a]), n, .044 * np.interp(k, [0, .3, .8, 1], [.35, .8, 1, .55]), .9, False, None, BONE, 10, 'bone'), 'mhead')
# tusks: one great curve each, gold at the root
TK = np.array([(.235, -1.66, 1.30), (.33, -1.90, .98), (.50, -2.14, .84), (.66, -2.36, 1.02), (.68, -2.46, 1.38), (.55, -2.42, 1.74), (.38, -2.30, 1.98)])
g = tube(TK, [.128, .126, .118, .100, .075, .046, .014], 18, 5, sharp=180)
q_ = np.clip(np.array([np.argmin(((TKF := spline(TK, 8)) - v) ** 2 @ np.ones(3)) for v in g.v]) / (len(TKF) - 1), 0, 1)
g.col[:, :3] = ramp([(0, BONE2), (.25, BONE1), (.6, BONE), (1, '#ffffff')], q_)
bst(g.use('bone'), 'mhead', both_=True)
for i, r_ in ((5, .138), (9, .136), (19, .118)):
    P = spline(TK, 6); d = unit(P[i + 1] - P[i - 1])
    bst(lathe([(r_ * .93, -.040), (r_ * 1.10, -.038), (r_ * 1.16, 0), (r_ * 1.10, .038), (r_ * .93, .040)], 26, 1, 180).aim(P[i], d).paint(GO).tint(GO2, lambda v, k: smoothstep(-k[:, 2], 0, 1) * .6).use('metal'), 'mhead', both_=True)
# face plate: a long shield of jade from the crown to the root of the trunk
def chamfron(u, q):
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    w = .215 * (1 - .55 * q ** 1.3) * np.minimum(1, .55 + 2.2 * q)
    sh = u.shape
    X, a = (u * w).ravel(), (-.25 + 1.0 * q).ravel()
    cy, cz = np.interp(q.ravel(), [0, .4, 1], [-1.18, -1.42, -1.70]), np.interp(q.ravel(), [0, .4, 1], [2.22, 1.98, 1.42])
    out = []
    d = unit(A(0, .62, -.78))
    for x, y, z in zip(X, cy, cz):
        h, n, _, _ = SKT.ray_cast(Vector(A(x, y, z) - d * .8), Vector(d))
        out.append(np.array(h) - d * .030 if h is not None else A(x, y, z))
    return np.array(out).reshape(*sh, 3)


CU, CQ = np.linspace(-1, 1, 25), np.linspace(0, 1, 26)
CP = chamfron(*np.meshgrid(CU, CQ))
for _ in range(6):
    K_ = np.pad(CP, ((1, 1), (1, 1), (0, 0)), mode='reflect', reflect_type='odd')
    CP = .5 * CP + .125 * (K_[:-2, 1:-1] + K_[2:, 1:-1] + K_[1:-1, :-2] + K_[1:-1, 2:])


def cham(u, q):
    """The smoothed face plate as a surface."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    x, y = np.clip((u + 1) / 2 * 24, 0, 23.999), np.clip(q * 25, 0, 24.999)
    i, j = x.astype(int), y.astype(int)
    a, b = (x - i)[..., None], (y - j)[..., None]
    P = CP[j, i] * (1 - a) * (1 - b) + CP[j, i + 1] * a * (1 - b) + CP[j + 1, i] * (1 - a) * b + CP[j + 1, i + 1] * a * b
    return P + ((u - np.clip(u, -1, 1))[..., None] * .2 * A(1, 0, 0)) + ((q - np.clip(q, 0, 1))[..., None] * A(0, -.5, -.8))


SGN[cham] = -1
g = cloth(cham, 21, 22, .030)
g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], np.clip(.15 + .8 * (1 - np.abs(g.u)) - .2 * g.q, 0, 1))
bst(g.use('bone'), 'mhead')
bu = np.concatenate([np.linspace(-1, 1, 12), np.ones(16), np.linspace(1, -1, 8), -np.ones(16)]); bq = np.concatenate([np.zeros(12), np.linspace(0, 1, 18)[1:-1], np.ones(8), np.linspace(1, 0, 18)[1:-1]])
P, n = on_cloth(cham, bu * .99, bq, 0)
for _ in range(2):
    P = (np.roll(P, 1, 0) + np.roll(P, -1, 0) + 2 * P) / 4
bst(cord(P, n, .017, 1, True, None, GO), 'mhead')
P, n = on_cloth(cham, np.zeros(14), np.linspace(.30, .97, 14), .018)
bst(cord(P, n, .020 * np.interp(np.linspace(0, 1, 14), [0, .1, .8, 1], [.5, 1, .8, .4]), .9, False, None, GO, 8), 'mhead')


def gem_(p, n, r=.05, tall=1.0, rays=0, bone='mhead', up=None):
    """A stone on the mammoth (measures of the finished figure)."""
    gem(np.asarray(p, float) + LOW, n, r / U, tall, rays, bone, up)


P, n = on_cloth(cham, np.array([0.]), np.array([.17]), .020)
gem_(P[0], n[0], .062, 1.3, 10)
# ears of plate
for q, n_ in SIDES:
    o = A(q * .31, -1.06, 2.02)
    d, nr = unit(A(q * .80, .20, -.48)), unit(A(q * .42, -.86, .30))
    bst(leaf_(o, d, nr, .92, .78, -10, 24, ((0, J0), (.45, J1), (1, J2)), .034, (13, .22, .45, .55, .05), -.16, 18, .085, 0), 'ear' + n_)
    for k, a_ in enumerate((-.40, 0, .40)):                                 # three fine ribs of gold
        e = unit(d * cos(a_) + np.cross(nr, d) * sin(a_))
        t = np.linspace(.12, .70 - .06 * abs(k - 1), 10)
        P = o + np.outer(t, e) + np.outer(.020 + .052 * t ** 2 * 0 + .030 * sin(pi * t), nr)
        bst(cord(P, nr, .011 * np.interp(t, [.12, .2, .6, .7], [.5, 1, .8, .4]), .8, False, None, GO), 'ear' + n_)
    gem_(o + d * .09 + nr * .045, nr, .050, 1, 0, 'ear' + n_)

# ---- trunk: lames of jade that lap over one another, a gold ring now and then
P = spline(TR, 12)
s_ = np.linspace(0, 1, len(P))
NLm = 11
saw = (s_ * NLm) % 1
rad = (.148 - .088 * s_ ** .85) * (1.07 - .15 * saw)
g = tube(P, rad, 18, 1, sharp=180)
i_ = np.argmin(((g.v[:, None] - P[None]) ** 2).sum(-1), 1)
g.col[:, :3] = ramp([(0, J3), (.35, J2), (.85, J1), (1, J0)], saw[i_])
bst(g.use('bone'), bones=['mhead'] + TRK, power=6)
for t in (.02, .5, .97):
    i = int(t * (len(P) - 1)); d = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); r_ = rad[i]
    bst(ring(r_ * 1.02, .020, 26, 8, sharp=180).aim(P[i], d).paint(GO).use('metal'), bones=['mhead'] + TRK, power=6)

# ---- neck in three broad lames
for k in range(3):
    c = A(0, -.58 - .17 * k, 1.60 + .045 * k); d = unit(A(0, -1, .30))
    r_ = .47 - .045 * k
    g = lathe([(r_ * .80, .15), (r_ * .93, .12), (r_ * 1.0, .02), (r_ * 1.02, -.08), (r_ * .97, -.09), (r_ * .80, .06)], 36, 1, 180)
    g.col[:, :3] = ramp([(0, J1), (.6, J2), (1, J3)], smoothstep(g.v[:, 2], -.09, .15))
    bst(g.aim(c, d, UP).use('bone'), bones=['mb', 'mneck', 'mhead'], power=3)
    t = np.linspace(0, 2 * pi, 36, endpoint=False)
    bst(cord(np.stack([r_ * 1.02 * cos(t), r_ * 1.02 * sin(t), 0 * t - .085], 1), np.stack([cos(t), sin(t), 0 * t], 1), .014, 1, True, None, GO).aim(c, d, UP), bones=['mb', 'mneck', 'mhead'], power=3)

# ---- the barrel: green fire inside a house of ribs, plate above
g = ball((.40, .82, .36), 30, 18).move(0, .28, 1.36)
bst(g.grad('#0f5a44', '#2fbf8c', 'z').use(FIRE), 'mb')
for i in range(8):
    y0 = -.38 + .195 * i
    k = 1 - .20 * ((i - 3) / 4.5) ** 2
    a = np.linspace(.15, 2.72, 15)
    P = np.stack([.555 * k * sin(a) ** .85, y0 - .10 * (1 - cos(a)) * .5 + .02, 1.43 + .50 * k * cos(a)], 1)
    for q, _ in SIDES:
        rr = .046 * (1 - .15 * np.linspace(-1, 1, 15) ** 2) * np.interp(np.linspace(0, 1, 15), [0, .9, 1], [1, .85, .4])
        g = cord(P * [q, 1, 1], (P - A(0, y0, 1.43)) * [q, 1, 1], rr, .8, False, None, BONE, 8, 'bone')
        bst(g.tint(BONE1, lambda v, n: smoothstep(v[:, 2], 1.4, 1.0)), 'mb')


def barding(u, q):
    """The plate over its back, from the withers to the croup, with a soft scalloped edge."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    s = np.sqrt(np.maximum(1 - (np.maximum(np.abs(q - .45) - .20, 0) / .72) ** 2, 0))
    a = u * (1.28 + .13 * cos(q * 2 * pi * 4))
    return np.stack([.665 * s * sin(a) * (1 + .05 * np.abs(u) ** 3), -.66 + 1.90 * q, 1.42 + .60 * s * cos(a) - .10 * (q - .4) ** 2], -1)


SGN[barding] = 1
g = cloth(barding, 38, 30, .040)
if (g.normals()[g.out][:, 2]).mean() < 0:
    SGN[barding] = -1
    g = cloth(barding, 38, 30, .040)
g.col[:, :3] = ramp([(0, J3), (.55, J2), (1, J1)], np.abs(g.u) ** 1.5)
g.tint(J0, (~g.out) * .9)
bst(g.use('bone'), 'mb')
bu = np.concatenate([np.linspace(-1, 1, 26), np.ones(30), np.linspace(1, -1, 26), -np.ones(30)]); bq = np.concatenate([np.zeros(26), np.linspace(0, 1, 32)[1:-1], np.ones(26), np.linspace(1, 0, 32)[1:-1]])
P, n = on_cloth(barding, bu, bq, 0)
bst(cord(P, n, .021, 1, True, None, GO), 'mb')
for q, _ in SIDES:
    P, n = on_cloth(barding, np.full(34, q * .90), np.linspace(.04, .96, 34), .024)
    bst(cord(P, n, .009, 1, False, None, GO), 'mb')

# ---- legs: pillars of bone in jade greaves
for f_, (a, b, c) in LEG.items():
    a, b, c = A(*a), A(*b), A(*c)
    na, nb, nc = f_ + 'a.L', f_ + 'b.L', f_ + 'c.L'
    g = tube([a + (a - b) * .10, a, (a + b) / 2, b + (a - b) * .12], [.17, .215, .185, .150], 26, 4, sharp=180)          # upper leg
    bst(g.grad(J1, J3, 'z').use('bone'), na, both_=True)
    d = unit(a - b)
    for t, r_ in ((.14, .152),):
        bst(ring(r_, .020, 28, 8, sharp=180).aim(b + (a - b) * t, d).paint(GO).use('metal'), na, both_=True)
    bst(ball((.150, .150, .150), 24, 14).move(*b).paint(BONE).tint(BONE1, lambda v, n: smoothstep(-n[:, 2], -.2, 1)).use('bone'), nb, both_=True)
    fr = unit(A(.25, -1, .1)) if f_ == 'f' else unit(A(.55, -.8, .1))
    bst(lathe([(0, .060), (.055, .052), (.100, .020), (.118, -.03), (.10, -.04), (0, -.03)], 26, 2, 180).aim(b + fr * .125, fr).paint(J2).tint(J3, lambda v, n: smoothstep(n[:, 2], 0, 1)).use('bone'), nb, both_=True)
    t = np.linspace(0, 2 * pi, 26, endpoint=False)
    bst(cord(np.stack([.117 * cos(t), .117 * sin(t), 0 * t - .028], 1), UP, .014, 1, True, None, GO).aim(b + fr * .125, fr), nb, both_=True)
    for q, n_ in SIDES:
        gem_((b + fr * .182) * A(q, 1, 1), fr * A(q, 1, 1), .036, 1, 0, f_ + 'b' + n_)
    d = unit(b - c); L = np.linalg.norm(b - c)
    bst(tube([b, b + (c - b) * .5, c], [.105, .088, .105], 18, 3, sharp=180).paint(BONE1).use('bone'), nb, both_=True)
    g = lathe([(.112, L * .74), (.140, L * .73), (.146, L * .60), (.152, L * .35), (.185, L * .06), (.225, -L * .06), (.215, -L * .08), (.13, L * .10)], 32, 2, 180)       # greave, wide at the foot
    g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], smoothstep(g.v[:, 2], -.05, L * .74))
    bst(g.aim(c, d).use('bone'), nb, both_=True)
    t = np.linspace(0, 2 * pi, 32, endpoint=False)
    for r_, z_, w_ in ((.143, L * .73, .015), (.224, -L * .065, .019)):
        bst(cord(np.stack([r_ * cos(t), r_ * sin(t), 0 * t + z_], 1), np.stack([cos(t), sin(t), 0 * t], 1), w_, 1, True, None, GO).aim(c, d), nb, both_=True)
    f0 = A(c[0], c[1] - .03, 0)
    g = lathe([(0, .012), (.225, .010), (.250, .040), (.246, .10), (.215, .20), (.16, .28), (0, .30)], 32, 2, 180).scale(1, 1.08, 1)
    bst(g.move(*f0).grad(BONE1, BONE, 'z').use('bone'), nc, both_=True)
    for i in range(5):                                                   # round nails
        an = (-1.0 + .5 * i)
        e = A(sin(an), -cos(an), 0)
        bst(ball((.058, .048, .066), 16, 10).aim(f0 + e * A(.222, .240, 0) + UP * .055, UP, e).paint(J2).tint(J3, lambda v, n: smoothstep(n[:, 2], 0, 1)).use('bone'), nc, both_=True)
for q, n_ in SIDES:                                                       # a round shield over each shoulder
    o, e = A(q * .535, -.50, 1.55), unit(A(q, -.22, .20))
    v = np.linspace(0, 1.25, 10)
    g = lathe([(.37 * sin(x), .24 * cos(x)) for x in v] + [(.335 * sin(x), .21 * cos(x)) for x in v[::-1][:4]], 38, 1, 180)
    g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], smoothstep(g.v[:, 2], .07, .24))
    bst(g.aim(o, e).use('bone'), 'fa' + n_)
    t = np.linspace(0, 2 * pi, 38, endpoint=False)
    for x, w_ in ((1.25, .021), (.86, .009)):
        bst(cord(np.stack([.372 * sin(x) * cos(t), .372 * sin(x) * sin(t), 0 * t + .243 * cos(x)], 1), np.stack([cos(t), sin(t), 0 * t + .5], 1), w_, 1, True, None, GO).aim(o, e), 'fa' + n_)
    gem_(o + e * .240, e, .075, 1, 12, 'fa' + n_)
# breast plate of the mammoth, long hair under the armour
for x, L, z0 in ((-.27, .52, 1.42), (.27, .52, 1.42), (0, .66, 1.44)):
    o = A(x, -.80 - .05 * (x == 0), z0)
    bst(leaf_(o, unit(A(x * .2, .10, -1)), unit(A(x * 1.2, -1, .1)), L, .40, 16, 12, thick=.034, shape=(11, .35, .50, .55, .05)), bones=['mb', 'mneck'], power=3)
gem_(A(0, -.905, 1.30), A(0, -1, .1), .055, 1.3, 0, 'mb')
rnd = np.random.default_rng(4)
for q, _ in SIDES:                                                        # long hair hangs from under the plate
    for i in range(8):
        qq = .12 + .108 * i
        o = barding(np.array(q * .93), np.array(qq)) + A(-q * .085, 0, -.03)
        L = .50 + .13 * (i % 2)
        P = np.array([o + A(-q * .04, -.01, .05), o + A(q * .05, 0, -.12), o + A(q * .035, .03, -.30), o + A(-q * .01, .08, -L * .85), o + A(-q * .05, .12, -L)])
        bst(lock(spline(P, 2), A(q, 0, .1), .31, .060, HAIR, 4, 50 + i + (20 if q > 0 else 0), .30, .55, .85), 'mb')
for i in range(6):
    a = (i - 2.5) * .42
    o = A(.40 * sin(a), -.70 - .10 * cos(a), 1.34 - .10 * cos(a))
    P = np.array([o + A(0, .06, .10), o + A(0, -.03, -.10), o + A(0, .0, -.30), o + A(0, .06, -.50 - .10 * cos(a))])
    bst(lock(spline(P, 2), A(sin(a), -cos(a), 0), .28, .06, HAIR, 4, 90 + i, .28, .55, .85), 'mb')
P = spline(np.array([(0, 1.36, 1.62), (0, 1.52, 1.40), (0, 1.60, 1.15), (0, 1.60, .82)]), 4)
for g in bundle(P, A(1, 0, 0), .085, HAIR, 4, 3, .5, .04, strands=3):
    bst(g, bones=['mb'] + TL, power=5)

# ================================================================ the king: cuirass, arms, shoulders
m.shell(lambda c: lo(c.headless, 140.4 - c.z, hi(c.arm + 3, c.z - 127), 60 - c.leg * 99), .006, lambda c: ramp([(0, '#1b463d'), (.5, '#24594d'), (1, BONE)], smoothstep(c.fo, 1.36, 1.42)), None, mat='skin', relax=1)
bust = lambda c: 131 - c.z - .15 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 92, bust(c), c.trunk + 1), .024, plate_(J0, J1, lambda c: (c.z - 92) / 36), None, mat='bone')
m.shell(lambda c: lo(bust(c) - 2.0, c.z - 111.5 + .16 * np.maximum(8 - c.ax, 0) ** 1.35 * (c.y < 0), 13.2 - c.ax), .080, plate_(J1, J2, lambda c: (c.z - 107) / 24, J3), GO, mat='bone', relax=16, trim_r=.013, hides=False)
dipf = lambda c: 2.6 * np.exp(-(c.ax / 6.5) ** 2) * smoothstep(-c.y, -2, 5)
for k in range(3):
    m.shell(lambda c, k=k: lo(c.z - (97.0 + 4.9 * k) + dipf(c), (103.6 + 4.9 * k) - c.z - dipf(c), c.trunk + 2), .030 + .008 * k, plate_(J1, J2, lambda c: .75 - c.y / 26), GO, mat='bone', trim_r=.008, relax=6, hides=False)
p, n, w = m.spot(0, 120.0)
gem(p + n * .095 * U, n + A(0, 0, .15), .105, 1.4, 12, 'chest')
for z_, r_ in ((126.0, .050), (113.6, .055)):
    p, n, w = m.spot(0, z_)
    gem(p + n * .092 * U, n + A(0, 0, .1), r_, 1.2, 0, 'chest')
m.gorget((J0, J2), 2, GO, high=141.2, wide=1.12, point=4.0)
m.shell(lambda c: lo((c.up - .30) * 29, (.86 - c.up) * 29, c.arm + 1.5), .034, plate_(J2, J1, lambda c: c.up), GO, mat='bone')
m.shell(lambda c: lo((c.fo - .20) * 24, (1.0 - c.fo) * 24, c.arm), .034, plate_(J3, J1, lambda c: (c.fo - .2) / .8), GO, mat='bone', lift=lambda c: .080 * smoothstep(c.fo, .75, .22), trim_r=.013)
m.shell(lambda c: lo((c.fo - .98) * 24, (1.38 - c.fo) * 24, c.arm), .024, plate_(J2, J1, lambda c: (c.fo - 1) / .4), GO, mat='bone', relax=2, trim_r=.010)
for q, n_ in SIDES:
    o, ow = m.P['elbow'] * [q, 1, 1], unit(A(q * .55, 1, .10))
    g = lathe([(0, .185), (.080, .168), (.150, .105), (.180, .020), (.165, -.01), (0, .03)], 28, 2, 180).scale(U)
    m.add(g.aim(o + ow * .02 * U, ow, UP).paint(J2).tint(J3, lambda v, n: smoothstep(n[:, 2], -.1, .9)).use('bone'), 'fore' + n_)
    gem(o + ow * .198 * U, ow, .055, 1, 0, 'fore' + n_)
    for k, aa in enumerate((-.8, .8, 0)):
        a0 = m.limb('fore' + n_, np.array([.92]), np.array([aa + pi / 2]), np.array([.060 * U + .012 * U * (k == 2)]))[0]
        a1 = m.limb('fore' + n_, np.array([.10]), np.array([aa + pi / 2]), np.array([.17 * U]))[0]
        nr = unit(a0 - (m.P['wrist'] * [q, 1, 1] * .85 + m.P['elbow'] * [q, 1, 1] * .15))
        m.add(leaf_(a0, a1 - a0, nr, (.68 + .18 * (k == 2)) * U, .32 * U, 2, 14, thick=.026 * U, shape=(10, .55, .45, .45, .05), crest=.012 * U, rim=.13), 'fore' + n_)
for q, n_ in SIDES:                                                       # shoulders: a deep dome, a lame, and one tusk of bone that rises from each
    c = m.P['shoulder'] * [q, 1, 1]
    pad = m.bone('pad' + n_, c, c + A(q * .3, 0, 0) * U, 'chest')
    for k in (2, 1, 0):
        R = (.62 - .055 * k) * U
        e = unit(A(q * (.70 + .16 * k), -.05, .72 - .20 * k))
        o = c + A(q * (.04 + .055 * k), 0, -.02 - .165 * k) * U
        a1 = 1.30
        v = np.linspace(0 if k == 0 else .62, a1, 10 if k == 0 else 7)
        g = lathe([(R * sin(x), R * .80 * cos(x)) for x in v] + [((R - .035 * U) * sin(x), (R - .035 * U) * .80 * cos(x)) for x in v[::-1][:4]], 32, 1, 180)
        g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], smoothstep(g.v[:, 2], R * .8 * cos(a1), R * .8))
        m.add(g.aim(o, e, FRONT).use('bone'), pad)
        t = np.linspace(0, 2 * pi, 32, endpoint=False)
        for x, w_ in ((a1, .019),) + (((1.02, .008),) if k == 0 else ()):
            P = np.stack([R * sin(x) * cos(t), R * sin(x) * sin(t), np.full(32, R * .80 * cos(x))], 1)
            m.add(cord(P, np.stack([cos(t), sin(t), 0 * t + .5], 1), w_ * U, 1, True, None, GO).aim(o, e, FRONT), pad)
        if k == 0:
            top = o + e * R * .78
            P = top + np.array([(q * -.04, 0, -.06), (q * .20, .02, .12), (q * .42, .06, .34), (q * .50, .10, .66), (q * .44, .12, .92)]) * U
            g = tube(P, U * np.array([.125, .118, .095, .058, .012]), 16, 5, sharp=180)
            m.add(g.paint(BONE).tint(BONE1, lambda v, n, z0=P[0][2]: smoothstep(v[:, 2], z0 + .35 * U, z0)).use('bone'), pad)
            m.add(ring(.125 * U, .026 * U, 26, 8, sharp=180).aim(P[0] + (P[1] - P[0]) * .55, P[1] - P[0]).paint(GO).use('metal'), pad)
            for yaw in (-1, 1):
                d = unit(A(q * .55, yaw, .05))
                m.add(leaf_(top - e * .05 * U + d * .05 * U, d, e, .70 * U, .36 * U, 72, 0, thick=.034 * U, crest=.016 * U, shape=(10, .55, .45, .45, .05), rim=.13), pad)

# ---- helmet: the crowned knight, with two short tusks at the jaw
SH = dict(keel=.075, muzzle=.050, wide=.97, brow=.030, top=.52, jaw=.24)
F = m.helm((J0, J1, J2), eye=EYE, trim=GO, slant=.46, slit=1.15, brow_=(BONE1, BONE), visor=lambda c: ramp([(0, J1), (.5, J2), (1, J3)], (c.z - 139) / 12), crest=False, holes=False, gem=None, **SH)
F._wear[2]['double'] = False
def cut_(pts, r):
    """A dark groove along points (x, z) of the mask."""
    q = spline(np.array(pts, float), 6)
    P = [F.spot(*a) for a in q]
    P = [a for a in P if a is not None]
    p, n = np.array([a[0] for a in P]), np.array([a[1] for a in P])
    k = np.linspace(0, 1, len(P))
    m.add(cord(p + n * .058 * U, n, r * U * np.minimum(1, .4 + 5 * np.minimum(k, 1 - k)), .5, False, None, '#17231f', 6, 'bone'), 'head')


for q in (1, -1):
    cut_([(q * 1.6, 148.4), (q * 1.5, 146.2), (q * 1.25, 143.8)], .020)
    cut_([(q * 3.5, 148.6), (q * 3.2, 147.0), (q * 2.7, 145.2)], .020)
P = [F.spot(0, z_) for z_ in np.linspace(148.6, 141.8, 12)]
P = [a for a in P if a is not None]
k = np.linspace(0, 1, len(P))
PP, NN = np.array([a[0] for a in P]) * [0, 1, 1], np.array([a[1] for a in P]) * [0, 1, 1]
for _ in range(8):
    PP[1:-1] = (PP[:-2] + PP[2:] + 2 * PP[1:-1]) / 4; NN[1:-1] = (NN[:-2] + NN[2:] + 2 * NN[1:-1]) / 4
m.add(cord(PP + NN * .066 * U, NN, .016 * U * np.minimum(1, .4 + 5 * np.minimum(k, 1 - k)), .9, False, None, GO, 8), 'head')
HS, HC = _helm_shape(m, **SH), m.HC
az = np.linspace(-pi, pi, 60, endpoint=False)
cel = lambda a: .44 - .10 * cos(a)
R_ = lambda a: np.stack([sin(a), -cos(a), 0 * a], -1)
B0, B1 = HS(az, cel(az)), HS(az, cel(az) + .24)
band = rings([B0 + R_(az) * .035 * U, B0 + R_(az) * .085 * U, (B0 + B1) / 2 + R_(az) * .098 * U, B1 + R_(az) * .095 * U + UP * .01 * U, B1 + R_(az) * .040 * U], False)
m.add(band.paint(GO).tint(GO3, lambda v, n: smoothstep(n[:, 2], -.2, .9) * .7).use('metal'), 'head')
N_T = 9
for i in range(N_T):                                                    # the crown: tall round-tipped leaves, highest in front
    a = 2 * pi * i / N_T
    c_ = .5 + .5 * cos(a)
    o = HS(np.array(a), np.array(cel(a) + .12)) + R_(np.array(a)) * .088 * U
    r = R_(np.array(a))
    L = (.56 + .48 * c_ ** 2) * U
    m.add(tone(petal(o, unit(UP + r * (.26 - .10 * c_) + A(0, .10, 0)), r, L, .235 * U, -10, bud(11, .55, .62, .40, .06), .034 * U, -.18, 12, 10, .016 * U), [(0, GO2), (.4, GO), (1, GO3)]).use('metal'), 'head')
    gem(o + r * .030 * U + UP * .02 * U, r + UP * .25, .044 if i else .080, 1.45)
m.bone('blaze', HC + A(0, .02, .30) * U, HC + A(0, .06, 1.0) * U, 'head')
for i in range(7):                                                      # cold fire inside it
    a = 2 * pi * i / 6 + .3
    k = 0 if i == 6 else .20 + .05 * (i % 2)
    o = HC + (A(sin(a), -cos(a), 0) * k + A(0, .03, .40)) * U
    h = (.78 + .18 * (i % 3) if k else 1.22) * U
    lean = A(sin(a) * .10, .16 + .05 * (i % 2), 0) * U
    m.add(flame([o, o + UP * h * .33 + lean * .1, o + UP * h * .68 + lean * .9, o + UP * h + lean * 1.2], (.12 if k else .17) * U, (sin(a), -cos(a), .1)), 'blaze')
for q, n_ in SIDES:
    P = HC + np.array([(q * .40, -.08, -.14), (q * .50, -.30, -.36), (q * .46, -.62, -.44), (q * .34, -.80, -.28), (q * .28, -.84, -.08)]) * U
    g = tube(P, U * np.array([.082, .082, .066, .040, .010]), 14, 5, sharp=180)
    m.add(g.paint(BONE).tint(BONE1, lambda v, n, y0=P[0][1]: smoothstep(v[:, 1], y0 - .25 * U, y0)).use('bone'), 'head')
    m.add(ring(.082 * U, .020 * U, 22, 8, sharp=180).aim(P[0] + (P[1] - P[0]) * .45, P[1] - P[0]).paint(GO).use('metal'), 'head')
    for k, (up1, L, wd, y0, z0) in enumerate(((.50, 1.05, .30, .04, .06), (.05, .86, .28, .08, -.08))):
        o = HC + A(q * .425, y0, z0) * U
        m.add(leaf_(o, unit(A(q * .22, 1, up1)), unit(A(q, .10, .22)), L * U, wd * U, -16, 16, ((0, J0), (.5, J1), (1, J2)), .034 * U, (10, .6, .7, .36, .06), -.20, 12, .13, .02 * U), 'head')
    gem(HC + A(q * .475, -.03, -.01) * U, A(q, -.25, .1), .085, 1, 0)
for q, n_ in SIDES:                                                       # white hair falls from under the helmet over his breast
    s_ = HC + A(q * .33, .12, -.34) * U
    pts = np.array([s_, s_ + A(q * .12, -.10, -.32) * U, s_ + A(q * .06, -.66, -.62) * U, s_ + A(q * .0, -.92, -1.15) * U, s_ + A(q * .06, -.96, -1.75) * U])
    f_ = spline(pts, 8)
    C = m.chain('side' + n_[1], [f_[0], f_[9], f_[19], f_[-1]], 'head')
    m.soft.append(dict(bones=C, w=.42, amp=1.6, phase=q))
    for k, (dx, L, W_) in enumerate(((0, 1, .30), (.10, .86, .24), (-.09, .80, .22))):
        P = spline(pts, 3)
        P = P[0] + (P - P[0]) * L + np.outer(np.linspace(0, 1, len(P)), A(q * dx, -.03 * k, 0)) * U
        m._hang(lock(P, A(q * .35, -1, .1), W_ * U, .06 * U, HAIR, 4, 11 + k + (5 if q > 0 else 0), .30, .5, .8), C, pts)

# ---- the broken ring of gold behind his head
HO = HC + A(0, .62, .16) * U
HR = 1.95 * U
TILT = math.radians(24)
for q, n_ in SIDES:
    m.bone('halo' + n_, HO, HO + A(q * .3, 0, 0), 'chest')
    t = np.linspace(math.radians(9), math.radians(171), 40)
    off = A(q * cos(TILT), 0, -q * sin(TILT) * 1.0) * .055 * U
    er = np.stack([q * sin(t), 0 * t, cos(t)], 1)
    c_, s2 = cos(TILT), sin(TILT)
    er = np.stack([er[:, 0] * c_ + er[:, 2] * s2, er[:, 1], -er[:, 0] * s2 + er[:, 2] * c_], 1)
    P = HO + off + er * HR
    k = np.minimum(1, .35 + 7 * np.minimum(np.linspace(0, 1, 40), 1 - np.linspace(0, 1, 40)))
    g = sweep(P, FRONT, .150 * U * k, .045 * U * k, 0, 14, 0, True, .8)
    g.col[:, :3] = ramp([(0, GO3), (.55, GO), (1, GO2)], np.abs(g.u) ** 2)
    m.add(g.use('metal'), 'halo' + n_)
    for r_, w_, cc, mt in ((.80, .020, '#ffe9a8', 'glow:#ffe08a'), (1.0, .020, GO3, 'metal')):
        P2 = HO + off + er[2:-2] * HR * r_ + (A(0, -.048 * U, 0) if r_ == 1 else 0)
        m.add(cord(P2, FRONT, w_ * U, 1, False, None, cc, 8, mt), 'halo' + n_)
    for j in range(6):                                                   # rays with round ends, longest in the middle
        i = 4 + int(j * 31 / 5)
        L = (.20 + .20 * sin(pi * (j + .5) / 6)) * U
        o = HO + off + er[i] * (HR + .12 * U)
        m.add(tube([o, o + er[i] * L * .5, o + er[i] * L], U * np.array([.050, .040, .012]), 10, 3, sharp=180).paint(GO).tint(GO3, lambda v, n: smoothstep(-n[:, 1], 0, 1) * .6).use('metal'), 'halo' + n_)
        gem(P[i] + FRONT * .040 * U, FRONT, .040, 1, 0, 'halo' + n_) if j in (1, 3, 5) else None

# ---- where he grows out of the mammoth: two rows of plates that lie down over its back, one cloth in front
HZ = m.P['hips'][2]
for row, (n, z0, L, W_, dn, r0) in enumerate(((10, HZ - .02, .62, .42, .62, .22), (8, HZ + .15, .46, .40, .85, .20))):
    for i in range(n):
        a = 2 * pi * (i + .5 * row) / n
        r_ = A(sin(a), -cos(a), 0)
        o = A(0, -.02, z0) + r_ * A(r0 * 1.12, r0, 0)
        d = unit(r_ - UP * dn)
        m.add(leaf_(o, d, unit(UP + r_ * dn), L, W_, 26, 10, ((0, J1), (.6, J2), (1, J3)) if row else ((0, J0), (.6, J1), (1, J2)), .030, (11, .62, .55, .50, .05), -.10), 'mb' if not row else 'hips')
m.belt(101.5, .13, .10, J1, trim=GO, thick=.036, mat='bone')
gem(m.torso(np.zeros(1), 101.5, np.array([.165 * U]))[0], FRONT, .125, 1.2, 12, 'hips')

# ================================================================ the cloak: from his shoulders over the back of the mammoth almost to the ground
yb = m.torso(pi, 126)[1]
ZS = m.M(A(0, 0, 1.34))[2] + G
CK = np.array([(0, yb + .10, ZS), (0, yb + .28, ZS - .26), (0, .48, 2.46), (0, .82, 2.24), (0, 1.18, 2.12), (0, 1.52, 1.80), (0, 1.70, 1.22), (0, 1.86, .62)])
CKS = spline(CK, 12)
_d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(CKS, axis=0), axis=1))]); _d /= _d[-1]
CW = ([0, .12, .3, .5, .7, 1], [.40, .47, .66, .84, .92, 1.06])            # half width along it
CD = ([0, .12, .3, .5, .7, 1], [.12, .20, .62, .84, .62, .24])            # how far its sides hang down
NF = 7


def cloak(u, q):
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    au = np.abs(u)
    qq = np.clip(q * (1 - .06 * (.5 - .5 * cos(u * pi * 5)) * (q > .5) - .05 * au ** 2), 0, 1)
    C = np.stack([np.interp(qq, _d, CKS[:, i]) for i in range(3)], -1)
    w, dr = np.interp(q, *CW), np.interp(q, *CD)
    lie = smoothstep(q, .10, .35)
    x = u * w * (1 - .22 * lie * au ** 2)
    f = cos(u * NF * pi) * (.028 + .040 * smoothstep(q, .45, 1)) * smoothstep(q, .02, .2)
    z = C[..., 2] - dr * au ** 2.4 + f * (1 - .6 * au) * lie
    s_ = np.sqrt(np.maximum(1 - (np.maximum(np.abs((C[..., 1] + .66) / 2.06 - .45) - .20, 0) / .72) ** 2, 0))
    z = np.maximum(z, 1.42 + .60 * s_ * np.sqrt(np.maximum(1 - (x / (.665 * s_ + .02)) ** 2, 0)) + .100 + f * .3 * lie - 3 * smoothstep(C[..., 1], 1.30, 1.55))        # it lies on the plate, never in it
    y = C[..., 1] + f * smoothstep(q, .6, 1) - (.16 * (1 - lie) + .10 * smoothstep(q, .6, 1)) * au ** 2.2
    return np.stack([x + f * .5 * np.sign(u) * au * lie, y, z], -1)


CKB = []
for nm, x in (('ckL', .75), ('ckM', 0.), ('ckR', -.75)):
    pts = [cloak(x, v) for v in (.58, .72, .86, 1.0)]
    for i in range(3):
        CKB.append(bb(f'{nm}{i + 1}', pts[i], pts[i + 1], f'{nm}{i}' if i else 'mb'))
    m.soft.append(dict(bones=CKB[-3:], w=.34, gain=.7, amp=1.6, phase=x * 2, most=34))


def kw(u, q):
    u, q = np.asarray(u, float), np.asarray(q, float)
    a, b = smoothstep(q, .10, .26), smoothstep(q, .56, .68)
    f = np.clip((q - .58) / .42, 0, 1) * 3
    l1, l2 = smoothstep(f, .6, 1.4), smoothstep(f, 1.6, 2.4)
    L = {'ckL': np.clip(u / .75, 0, 1), 'ckR': np.clip(-u / .75, 0, 1)}
    L['ckM'] = 1 - L['ckL'] - L['ckR']
    w = {'chest': 1 - a, 'mb': a * (1 - b)}
    for n, v in L.items():
        w[n + '1'], w[n + '2'], w[n + '3'] = b * v * (1 - l1), b * v * l1 * (1 - l2), b * v * l2
    return w


SGN[cloak] = 1
g = cloth(cloak, 56, 38, .026)
if g.normals()[g.out][:, 2].mean() < 0:
    SGN[cloak] = -1
    g = cloth(cloak, 56, 38, .026)
pl = .5 + .5 * cos(g.u * NF * pi)
g.col[:, :3] = ramp([(0, C0), (1, C1)], np.clip(.25 + .5 * pl * smoothstep(g.q, .02, .3), 0, 1))
g.tint(C2, smoothstep(g.q, .55, 1.02) ** 1.5 * .85)
g.tint('#0c2a25', (~g.out) * .85)
bst(g, w=kw(g.u, g.q))


def rim(us, qs, r, col=GO, lift=0.0, closed=False, mat='metal'):
    P, N = on_cloth(cloak, us, qs, lift)
    c = cord(P, N, r, 1, closed, None, col, 6, mat)
    uu, qq = np.repeat(us, 6), np.repeat(qs, 6)
    if not closed:
        uu, qq = np.append(uu, [us[0], us[-1]]), np.append(qq, [qs[0], qs[-1]])
    return bst(c, w=kw(uu, qq))


us = np.linspace(-1, 1, 62)
rim(us, np.ones(62), .018)
for s_ in (-1, 1):
    rim(np.full(46, s_ * 1.0), np.linspace(0, 1, 46), .018)
    rim(np.full(40, s_ * .90), np.linspace(.12, .95, 40), .008, lift=.018)
rim(us[4:-4] * .985, np.full(54, .955), .008, lift=.018)
E0 = .50                                                                   # his sign, where the player looks: the broken ring and the lance through it
for q in (1, -1):
    t = np.radians(np.linspace(14, 166, 24)); a_ = q * sin(t) * .34; b_ = -cos(t) * .150
    a_, b_ = a_ * cos(.42) - b_ / .44 * sin(.42) * 1.0, (a_ * sin(.42) * .44 + b_ * cos(.42))
    rim(a_ + q * .02, E0 + b_, .020, GO3, .034)
    rim(a_ * .78 + q * .02, E0 + b_ * .78, .008, GO, .034)
rim(np.zeros(12), np.linspace(E0 - .20, E0 + .19, 12), .017, BONE, .038, mat='bone')
P, n = on_cloth(cloak, np.array([0.]), np.array([E0]), .040)
gem_(P[0], n[0], .068, 1.0, 0, 'mb')
# a clasp of fur-white hair over his shoulders hides where it begins
for i in range(9):
    a = (i - 4) * .27
    o = cloak(np.array(a * .80), np.array(.0)) + A(0, -.05, .03)
    r_ = unit(A(a * 1.0, 1, 0))
    P = np.array([o - r_ * .06 - UP * .02, o + r_ * .06 + UP * .05, o + r_ * .15 - UP * .05, o + r_ * .18 - UP * .22, o + r_ * .16 - UP * (.40 - .03 * abs(i - 4))])
    bst(lock(spline(P, 2), r_ + UP * .5, .27, .07, HAIR, 4, 130 + i, .32, .5, .85), 'chest')

# ================================================================ the lance
g_, ax, pn = m.grip[-1]
side = np.cross(ax, pn)
B = lambda x, y, z: g_ + side * x + pn * y + ax * z
Q = lambda *q: np.array([B(*x) for x in q])
m.bone('lance', B(0, 0, .12), B(0, 0, 1.0), 'hand.R')
m.bone('lfire', B(0, 0, .98), B(0, 0, 2.05), 'lance')
one = lambda g, b='lance': m.add(g, b)
one(rod(Q((0, 0, -.92), (0, 0, -.4), (0, 0, .20)), [.026, .028, .030], 14, 3).paint(J1).use('bone'), 'hand.R')
one(lathe([(0, -.09), (.030, -.07), (.052, -.02), (.044, .03), (.026, .06), (0, .06)], 22, 2, 180).aim(B(0, 0, -.94), ax, side).paint(GO).use('metal'), 'hand.R')
for z_ in (-.62, -.30, -.13):
    one(ring(.029, .011, 18, 8, sharp=180).aim(B(0, 0, z_), ax).paint(GO).use('metal'), 'hand.R')
one(lathe([(.030, .30), (.060, .285), (.115, .20), (.180, .12), (.200, .095), (.188, .085), (.10, .165), (.030, .22)], 36, 2, 180).aim(B(0, 0, 0), ax, side).paint(J2).tint(J3, lambda v, n: smoothstep(n @ ax, 0, 1)).use('bone'))      # the guard
t = np.linspace(0, 2 * pi, 36, endpoint=False)
one(cord(np.stack([.199 * cos(t), .199 * sin(t), 0 * t + .094], 1), np.stack([cos(t), sin(t), 0 * t], 1), .013, 1, True, None, GO).aim(B(0, 0, 0), ax, side))
z = np.linspace(.26, 1.12, 26)                                             # the cone: bone, wound with a band of gold
one(tube(np.array([B(0, 0, v) for v in z]), .062 - .030 * (z - .26) / .86, 18, 1, sharp=180).paint(BONE).tint(BONE1, lambda v, n: smoothstep((v - g_) @ ax, .7, .3)).use('bone'))
h = np.linspace(0, 1, 60)
r_ = .064 - .030 * h
one(cord(g_ + np.outer(r_ * cos(h * 2 * pi * 3.5), side) + np.outer(r_ * sin(h * 2 * pi * 3.5), pn) + np.outer(.28 + .82 * h, ax), np.outer(cos(h * 2 * pi * 3.5), side) + np.outer(sin(h * 2 * pi * 3.5), pn), .011, 1, False, None, GO))
for s_ in (1, -1):                                                         # two halves of a small ring hold the fire
    t = np.radians(np.linspace(18, 162, 18))
    one(sweep(np.array([B(s_ * (.02 + .15 * sin(v)), 0, 1.10 - .15 * cos(v)) for v in t]), pn, .026 * np.sin(t) ** .4, .014, 0, 10).paint(GO).use('metal'))
t = np.linspace(0, 1, 28)
w_ = .098 * (sin(pi * np.clip(t, 0, 1) ** .55) ** .85) * (1 - .15 * t) + .002
g = sweep(np.array([B(.016 * sin(v * 9) * v, 0, 1.00 + 1.12 * v) for v in t]), pn, w_, w_ * .55, 0, 14)
g.col[:, :3] = ramp([(0, '#ffffff'), (.35, PALE), (.75, '#7fffd0'), (1, '#4dffb4')], np.abs(g.u) * .75 + .25 * g.t)
one(g.use(FIRE), 'lfire')
for i in range(6):
    a = i * 2.4
    d = side * cos(a) + pn * sin(a)
    v = 1.02 + .12 * i
    one(flame([B(0, 0, v) + d * .05, B(0, 0, v + .14) + d * .125, B(0, 0, v + .30) + d * .13, B(0, 0, v + .50) + d * .07], .040, d, ((0, '#b4ffe2'), (.4, '#6affc6'), (1, '#2fd79a')), 8, .6), 'lfire')


def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    if y.ndim == 1:
        return lambda f: float(pchip(x, y, float(f)))
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


# ================================================================ posture
def king(hips=(3, 0, -4), spine=(-2, 0, 2), chest=(-3, 0, 4), head=(-4, 0, 2), mb=(0, 0, 0), at=(0, 0, 0), neck=(2, 0, 0), mneck=(0, 0, 0), mhead=(0, 0, 0), trunk=0, ear=0, lance=None, left=None, hloc=(0, 0, 0)):
    """The whole figure. mb, at: turn and shift of the mammoth's body; lance = (place, direction, palm, elbow); left = (place, elbow, hand turn)."""
    p = dict(root=dict(loc=(0, 0, G)), mb=dict(rot=mb, loc=at), mneck=mneck, mhead=mhead, hips=dict(rot=hips, loc=hloc), spine=spine, chest=chest, neck=neck, head=head, shout=dict(scale=.001))
    for i, b in enumerate(TRK):
        p[b] = (trunk * (.5 + .25 * i), 0, 0)
    for q, n_ in SIDES:
        p['ear' + n_] = (0, 0, -q * ear)
        for l in ('leg',):                                              # he has no legs; the kit wants to know where they would be
            D = m._D(p, 'hips')
            m.place(p, l + n_, D @ (Vector(m.P['ankle'] * [q, 1, 1]) + Vector((0, -.05, .06))), (q * .2, -1, 0))
    m.hold(p, -1, *lance[:3], lance[3] if len(lance) > 3 else (-.9, .5, -.5))
    m.place(p, 'arm.L', left[0], left[1])
    p['hand.L'] = left[2] if len(left) > 2 else (0, 0, 0)
    return p


REINS = (A(.44, -.30, 2.50), (1, .45, .0), (10, 50, -30))
READY = king(lance=(A(-.72, -.52, 2.44), (-.20, -.52, .83), (.9, -.2, 0)), left=REINS)
m.stance(READY)
REST = {n: m._D(READY, 'chest').to_quaternion().inverted() @ m._D(READY, 'upper' + n).to_quaternion() for n in ('.L', '.R')}
FOOT = {l + n_: A(*LEG[l][2]) * A(q, 1, 1) for l in LEG for q, n_ in SIDES}


def stride(steps=None):
    """live(): the four feet stand (or step along steps[leg] = track of offsets), the shoulders follow the arms."""
    def live(a, f):
        for l in LEG:
            for q, n_ in SIDES:
                T = FOOT[l + n_].copy()
                pitch = 0.0
                if steps and l + n_ in steps:
                    o = steps[l + n_](f)
                    T = T + o[:3]; pitch = o[3] if len(o) > 3 else 0.0
                a.reach(l + 'a' + n_, l + 'b' + n_, l + 'c' + n_, T, (q * .15, -1 if l == 'f' else -1, .1), quat((pitch, 0, 0)))
        for n in ('.L', '.R'):
            q = a.d('chest').to_quaternion().inverted() @ a.d('upper' + n).to_quaternion() @ REST[n].inverted()
            a._set('pad' + n, Quaternion().slerp(q if q.w > 0 else -q, .42))
    return live


# ================================================================ effects
def show(keys, bone, *k):
    """As in the kit, but a triple (x, y, z) means the figure's own axes for every effect that stands upright; the kit counts along the bone."""
    h, t, _ = m.bones[bone]
    if abs(unit(t - h)[2]) > .99:
        k = [(q[0], (q[1][0], q[1][2], q[1][1]), *q[2:]) if not np.isscalar(q[1]) else q for q in k]
    _show(keys, bone, *k)


def fxb(n, p, d=UP, L=.4):
    """An effect bone; places are those of the finished figure."""
    p = np.asarray(p, float) + LOW
    return m.bone(n, p, p + unit(d) * L, 'root')


def fxa(g, n):
    return m.add(g.move(*LOW), n)


def tongue(P, w, sides=8):
    """Fire that stands on the ground: broad at its foot, a soft point at the top."""
    P = spline(np.asarray(P, float), 4)
    q = np.linspace(0, 1, len(P))
    k = np.maximum((1 - q ** 1.5) ** .85 * (1 + .16 * sin(q * 9)), .03)
    g = sweep(P, (0, -1, .1), w * k, w * k * .6, 0, sides)
    g.col[:, :3] = ramp([(0, '#1fae7c'), (.30, '#6dffc6'), (.65, '#eafff6'), (1, '#4dffb4')], g.t)
    g.col[:, 3] = .95 * smoothstep(g.t, -.05, .16)
    return g.use('fx')


def half_ring(R, w, q, gap=9, cols=('#fff6d8', '#ffd76a', '#e0a83a'), al=.97, n=40, tilt=24):
    """Half of the broken ring, in light, in the XZ plane about the origin: q = 1 her left half, -1 the right."""
    t = np.radians(np.linspace(gap, 180 - gap, n)); k = np.linspace(0, 1, n)
    er = np.stack([q * sin(t), 0 * t, cos(t)], 1)
    c_, s_ = cos(math.radians(tilt)), sin(math.radians(tilt))
    er = np.stack([er[:, 0] * c_ + er[:, 2] * s_, 0 * t, -er[:, 0] * s_ + er[:, 2] * c_], 1)
    e = np.minimum(1, .25 + 7 * np.minimum(k, 1 - k))
    v, c = [], []
    for u, cc, a in ((-1, cols[2], 0), (-.35, cols[1], .8), (.0, cols[0], 1), (.40, cols[1], .95), (.55, cols[2], .8), (.60, cols[2], 0), (.80, cols[1], 0), (.86, cols[0], .9), (1, cols[1], .5)):
        v.append(er * (R + w * u * e)[:, None]); c.append(np.tile([*rgb(cc), a * al], (n, 1)))
    f = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(8) for i in range(n - 1)]
    return Geo(np.vstack(v), f, np.vstack(c), mat='fx', sharp=180)


HAND_ = A(-.42, -2.95, 2.18)                                              # hand and point of the lance at the blow
END = A(-.36, -4.75, 1.92)
AXL = unit(END - HAND_)
fxb('fx_cone', HAND_ + AXL * .5, AXL, 1.0)                                # the air breaks round the lance: three hoops and long lines of light
g = None
for k, (d, R) in enumerate(((.55, .30), (1.05, .46), (1.55, .66))):
    h = disc_ring(R, .13 + .03 * k, 48, '#ffffff', '#35d9a0', .95 - .08 * k, 0).aim(HAND_ + AXL * (2.25 - d), AXL, UP)
    g = h if g is None else g + h
for i in range(8):
    a = 2 * pi * i / 8 + .2
    x_, y_ = unit(np.cross(AXL, UP)), unit(np.cross(np.cross(AXL, UP), AXL))
    e = x_ * cos(a) + y_ * sin(a); tn = np.cross(AXL, e)
    a0, a1, w = HAND_ + AXL * 2.15 + e * .06, HAND_ + AXL * (.1 + .25 * (i % 2)) + e * .78, .030
    md = (a0 + a1) / 2
    g = g + Geo(np.array([a0, md + tn * w, a1, md - tn * w]), [(0, 1, 3), (1, 2, 3)], np.array([[*rgb('#ffffff'), 1], [*rgb('#9dffdc'), .8], [*rgb('#35d9a0'), 0], [*rgb('#9dffdc'), .8]]), mat='fx', sharp=180)
fxa(g, 'fx_cone')
fxb('fx_star', END)
fxa(star(1.75, 6, .10, '#ffffff', '#7dffcf').aim(END, (0, 1, .5), UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_ring{i}', A(0, 0, .03))
    fxa((disc_ring(1.0, .20, 60, '#ffffff', '#35d9a0', .95, 0) + disc_ring(.74, .035, 60, '#d8fff0', '#35d9a0', .85, .2)).move(0, 0, .03 + .012 * i), n)
RIDERS = []
for i in range(4):                                                        # the pale riders: lances of light that charge beside him
    n = fxb(f'fx_rider{i}', A(0, 0, 1.2), (0, -1, 0))
    t = np.linspace(0, 1, 20)
    P = np.stack([0 * t, .9 - 2.1 * t, 1.2 + 0 * t], 1)
    g = None
    for nr in ((0, 0, 1), (1, 0, 0)):                                     # two crossed blades of light, a long soft tail
        for w, cc, al in ((.105, '#2fd79a', .55), (.045, '#ffffff', 1)):
            ww = w * np.where(t > .80, (1 - t) / .20, (t / .80) ** 1.6) + .001
            sd = np.cross(A(0, -1, 0), A(*nr))
            v = np.vstack([P - np.outer(ww, sd), P + np.outer(ww, sd)])
            c = np.tile(np.column_stack([np.tile(rgb(cc), (20, 1)), al * np.minimum(1, t * 1.6)]), (2, 1))
            h = Geo(v, [(j, j + 1, 21 + j, 20 + j) for j in range(19)], c, mat='fx', sharp=180)
            g = h if g is None else g + h
    fxa(g, n)
    RIDERS.append(n)
WALL = []
for i in range(6):                                                        # cold fire along the track
    q = 1 if i % 2 else -1
    y = -1.5 - .62 * i
    x = q * (.95 + .10 * (i % 3))
    n = fxb(f'fx_fire{i}', A(x, y, .02))
    h_ = 1.10 + .12 * (i % 3)
    o = A(x, y, 0)
    for x2, s_ in ((0, 1.0), (-.22, .62), (.24, .72)):
        fxa(tongue([o + A(x2 * .8, 0, 0), o + A(x2 * 1.2, .04, h_ * s_ * .35), o + A(x2 * 1.25 + .06, .12, h_ * s_ * .70), o + A(x2 * 1.6, .30, h_ * s_)], .16 * s_ + .02), n)
    WALL.append(n)
GC = A(0, -2.35, 1.72)                                                    # the guard: his ring, large, its halves close when the blow falls
for q, n_ in SIDES:
    fxb('fx_half' + n_, GC); fxa(half_ring(1.62, .16, q).move(*GC), 'fx_half' + n_)
    n = fxb('fx_tusk' + n_, A(q * 1.25, -2.30, 0))                         # two tusks of light rise from the ground and cross before him
    t = np.linspace(0, 1, 26)
    P = spline(np.array([(q * 1.25, -2.30, -.05), (q * 1.62, -2.42, .75), (q * 1.45, -2.48, 1.65), (q * .75, -2.50, 2.45), (q * -.22, -2.48, 2.92)]), 7)
    t = np.linspace(0, 1, len(P))
    T, S, N = frame_along(P, A(0, -1, 0))
    w = .20 * (1 - t) ** .62 + .004
    v, c = [], []
    for u, cc, al in ((-1, '#2fd79a', .35), (-.55, '#8dffd6', .85), (0, '#ffffff', .97), (.55, '#8dffd6', .85), (1, '#2fd79a', .35)):
        v.append(P + S * (w * u)[:, None] + N * (w * .35 * (1 - u * u))[:, None]); c.append(np.column_stack([np.tile(rgb(cc), (len(P), 1)), al * np.minimum(1, t * 9 + .1)]))
    k = len(P)
    fxa(Geo(np.vstack(v), [(r * k + i, r * k + i + 1, (r + 1) * k + i + 1, (r + 1) * k + i) for r in range(4) for i in range(k - 1)], np.vstack(c), mat='fx', sharp=180), n)
fxb('fx_pane', GC)
a_ = np.linspace(0, 2 * pi, 57)[:-1]
v, c = [], []
for q, cc, al in ((0, '#1d9c76', .10), (.6, '#1d9c76', .20), (.92, '#35d9a0', .36), (1, '#8dffd6', .50)):
    v.append(GC + np.stack([1.44 * q * cos(a_), 0 * a_ + .05 - .16 * (1 - q * q), 1.44 * q * sin(a_)], 1)); c.append(np.tile([*rgb(cc), al], (56, 1)))
fxa(Geo(np.vstack(v), [(r * 56 + i, r * 56 + (i + 1) % 56, (r + 1) * 56 + (i + 1) % 56, (r + 1) * 56 + i) for r in range(3) for i in range(56)], np.vstack(c), mat='fx', sharp=180), 'fx_pane')

# ================================================================ moves
wob = lambda f, a, b, P=15: a * math.sin(2 * pi * f / P + b)


def burn(K, L, lance=None, crown=None):
    """The fires never stand still. lance, crown: tracks of their size."""
    for f in range(0, L + 1, 3):
        a, b = (lance(f) if lance else 1), (crown(f) if crown else 1)
        K.setdefault(f, {})
        K[f]['lfire'] = dict(scale=(a * (1 + wob(f, .08, 2)), a * (1 + wob(f, .06, 0)), a * (1 + wob(f, .08, 2))))
        K[f]['blaze'] = dict(scale=(b * (1 + wob(f, .06, 0)), b * (1 + wob(f, .13, 1)), b * (1 + wob(f, .06, 0))))
    return K


def life(K, L, w=1.0):
    """Trunk, ears, tail and the two halves of the ring, each with its own slow time."""
    for f in range(0, L + 1, 6):
        e = w * (1 if L == 96 else math.sin(pi * f / L))
        x = 2 * pi * f / L
        K.setdefault(f, {})
        for i, b in enumerate(TRK):
            K[f][b] = (e * 4 * math.sin(x - .7 * i), e * 3.5 * math.sin(x + 1 - .6 * i), 0)
        for q, n_ in SIDES:
            K[f]['ear' + n_] = (0, 0, e * q * (4 * math.sin(2 * x + .4) - 3))
            K[f]['halo' + n_] = (0, e * 2.5 * math.sin(x + (0 if q > 0 else pi)), 0)
        for i, b in enumerate(TL):
            K[f][b] = (0, e * 7 * math.sin(2 * x - .8 * i), 0)
    return K


LANCE = (A(-.72, -.52, 2.44), (-.20, -.52, .83), (.9, -.2, 0))
IDLE = 96
BREATH = king(hips=(2, 0, -5), chest=(-5, 0, 6), head=(-5, 0, 8), mb=(-.8, 0, 0), at=(0, 0, .022), mhead=(4, 2, -5),
              lance=(A(-.73, -.53, 2.475), (-.21, -.51, .83), (.9, -.2, 0)), left=(A(.44, -.31, 2.525), (1, .45, .0), (10, 50, -30)))
m.play('idle', IDLE, {0: READY, 48: BREATH}, burn(life(m.blink({}, 40, 86, shut=.12), IDLE), IDLE), stride(), loop=True, step=3)

# ---- attack: he rears, comes down into the charge, the lance lowers, the pale riders charge with him
ATT, HIT = 78, 40
RUNY = track({0: 0, 9: .12, 17: .06, 21: -.30, HIT: -2.05, HIT + 6: -2.18, 54: -2.12, ATT - 3: 0, ATT: 0})
AMP = track({0: 0, 18: 0, 23: 1, HIT - 3: 1, HIT + 3: 0, 52: 0, 57: .55, ATT - 8: .55, ATT - 2: 0, ATT: 0})
REARF = track({0: 0, 5: 0, 11: 1, 14: 1, 19: 0, ATT: 0})
PH = {'f.L': 0, 'f.R': .9, 'h.L': 3.3, 'h.R': 4.2}


def paw(leg):
    def at_(f):
        ph = PH[leg] + 2 * pi * (f - 18) / (9.5 if f < 50 else 13)
        a, r_ = AMP(f), REARF(f) if leg[0] == 'f' else 0
        up_ = max(0, math.sin(ph)) * a
        return A(0, RUNY(f) + a * .36 * math.cos(ph) - .34 * r_, .36 * up_ + (.62 if leg[-1] == 'R' else .46) * r_, -38 * up_ - 30 * r_)
    return at_


STEP = {k: paw(k) for k in PH}
at_run = lambda f, z=0.0: (0, RUNY(f), z)
low_ = lambda y, z=2.30, d=(.02, -1, -.10): (A(-.52, y, z), d, (.9, 0, -.3), (-.9, .7, -.1))
REAR = king(hips=(12, 0, -10), chest=(4, 0, -6), head=(-2, 0, 8), mb=(-15, 0, 0), at=at_run(11, .16), mhead=(-14, 0, 0), trunk=-26, ear=26, lance=(A(-.78, -.12, 2.98), (-.10, -.55, .80), (.9, -.2, 0)), left=(A(.50, -.52, 2.74), (.9, .5, -.4), (-20, 30, 0)))
CROUCH = king(hips=(8, 0, -14), chest=(5, 0, -10), head=(-9, 0, 14), mb=(4, 0, 0), at=at_run(20, -.10), mhead=(10, 0, 0), trunk=10, ear=-8, lance=(A(-.72, -.55, 2.42), (-.02, -.92, .34), (.9, 0, -.2), (-.9, .6, -.3)), left=(A(.48, -.95, 2.30), (.9, .5, -.4), (-20, 30, 0)))
RUN = king(hips=(12, 0, -8), chest=(8, 0, -4), head=(-15, 0, 8), mb=(-3, 0, 0), at=at_run(29, .02), mhead=(4, 0, 0), trunk=-12, ear=20, lance=low_(-1.62, 2.34), left=(A(.48, -1.78, 2.34), (.9, .5, -.4), (-20, 30, 0)))
STRIKE = king(hips=(17, 0, 10), chest=(10, 0, 12), head=(-20, 0, -14), mb=(5, 0, 0), at=at_run(HIT, -.06), mhead=(-10, 0, 0), trunk=-24, ear=24, lance=(A(-.42, -2.95, 2.18), tuple(AXL), (.9, 0, -.3), (-.9, .7, -.1)), left=(A(.62, -2.45, 2.30), (.9, .5, -.4), (-20, 30, 0)))
AFTER = king(hips=(15, 0, 8), chest=(8, 0, 10), head=(-17, 0, -10), mb=(3, 0, 0), at=at_run(HIT + 9, -.03), mhead=(-6, 0, 0), trunk=-16, ear=8, lance=(A(-.44, -2.98, 2.24), (.04, -.99, .0), (.9, 0, -.3), (-.9, .7, -.1)), left=(A(.60, -2.55, 2.32), (.9, .5, -.4), (-20, 30, 0)))
HOME = king(hips=(4, 0, -2), chest=(-1, 0, 2), head=(-6, 0, 2), mb=(-1, 0, 0), at=at_run(63, .02), mhead=(4, 0, 0), lance=(A(-.70, RUNY(63) - .55, 2.58), (-.14, -.55, .82), (.9, -.2, 0)), left=(A(.50, RUNY(63) - .64, 2.37), (.9, .5, -.4), (-20, 30, 0)))
K = burn(m.blink({}, 62, shut=.12), ATT, track({0: 1, 12: 1.05, 22: 1.25, HIT: 1.45, HIT + 9: 1.25, 58: 1, ATT: 1}), track({0: 1, 11: 1.35, 22: 1, HIT: 1.25, 58: 1, ATT: 1}))
show(K, 'fx_cone', (HIT - 11, (.45, .75, .45), (0, 1.35, .12)), (HIT - 4, (.8, 1, .8), (0, .55, .05)), (HIT, 1.0, (0, 0, 0)), (HIT + 4, (1.35, 1.05, 1.35), (0, -.25, 0)), (HIT + 8, (1.7, .5, 1.7), (0, -.5, 0)), (HIT + 10, (.05, .3, .05), (0, -.6, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 2, 1.2), (HIT + 9, .02))
for i, n in enumerate(WALL):
    t0 = HIT - 13 + 3 * i
    show(K, n, (t0, (.3, .3, .08)), (t0 + 4, (1.05, 1.05, 1.2)), (t0 + 11, .95), (t0 + 18, (.05, .05, .02)))
for i, n in enumerate(RIDERS):
    x, z, t0 = ((-1.35, .30, -6), (1.05, .10, -7), (-1.75, -.42, -2), (1.55, -.35, -3))[i]
    t0 += HIT
    show(K, n, (t0, (.6, .3, .6), (x, -.6, z)), (t0 + 3, 1.1, (x, -1.9, z)), (t0 + 9, 1.15, (x * .82, -4.2, z)), (t0 + 13, 1.0, (x * .66, -5.2, z)), (t0 + 16, (.05, .4, .05), (x * .6, -5.7, z)))
show(K, 'fx_ring0', (HIT, .2, (END[0], END[1], 0)), (HIT + 7, 1.8, (END[0], END[1], 0)), (HIT + 14, 2.6, (END[0], END[1], 0)), (HIT + 17, .02, (END[0], END[1], 0)))
show(K, 'fx_ring1', (15, .2, (0, -.6, 0)), (22, 1.5, (0, -.6, 0)), (28, 2.0, (0, -.6, 0)), (31, .02, (0, -.6, 0)))
m.play('attack', ATT, {11: REAR, 14: REAR, 20: CROUCH, 29: RUN, HIT: STRIKE, HIT + 9: AFTER, 63: HOME}, K, stride(STEP), step=2, hit=HIT)

# ---- defence: the mammoth sets its feet and lowers its brow, tusks of light cross before it, the broken ring closes on the blow
DEF, GA, GB = 68, 14, 48
SET = king(hips=(4, 0, 4), chest=(2, 0, 4), head=(-6, 0, -6), mb=(5, 0, 0), at=(0, .06, -.14), mhead=(16, 0, 0), trunk=16, ear=-10, lance=(A(-.52, -.84, 2.42), (.86, -.50, .06), (.3, -.5, -.8), (-.9, .3, -.5)), left=(A(.50, -.55, 2.26), (.9, .5, -.4), (-20, 30, 0)))
BEAR = king(hips=(8, 0, 4), chest=(5, 0, 4), head=(-9, 0, -6), mb=(7, 0, 0), at=(0, .16, -.22), mhead=(19, 0, 0), trunk=20, ear=-14, lance=(A(-.52, -.76, 2.36), (.86, -.50, .06), (.3, -.5, -.8), (-.9, .3, -.5)), left=(A(.50, -.46, 2.20), (.9, .5, -.4), (-20, 30, 0)))
K = burn(m.blink({}, 27, 58, shut=.35), DEF, None, track({0: 1, GA: 1.3, GB: 1.2, DEF: 1}))
for q, n_ in SIDES:
    d_ = lambda o: (q * o * cos(math.radians(24)), 0, -q * o * sin(math.radians(24)))
    show(K, 'fx_half' + n_, (GA - 5, .55, d_(1.0), (0, 40 * q, 0)), (GA + 3, 1.0, d_(.16), (0, 0, 0)), (27, 1.0, d_(.13)), (30, 1.0, d_(-.035)), (34, 1.06, d_(-.035)), (39, 1.0, d_(.05)), (GB, 1.0, d_(.10), (0, 0, 0)), (GB + 7, .5, d_(.9), (0, 30 * q, 0)))
    show(K, 'fx_tusk' + n_, (GA - 6, (1, 1, .04), (0, 0, -.1), (0, 14 * q, 0)), (GA + 2, (1.02, 1, 1.05), (0, 0, 0), (0, -2 * q, 0)), (GA + 6, 1.0, (0, 0, 0), (0, 0, 0)), (27, 1.0), (31, 1.05, (0, 0, 0), (0, -4 * q, 0)), (36, 1.0, (0, 0, 0), (0, 0, 0)), (GB, 1.0), (GB + 7, (1, 1, .03), (0, 0, -.1), (0, 10 * q, 0)))
show(K, 'fx_pane', (GA - 1, .15), (GA + 5, 1.0), (28, .97), (31, 1.08), (36, 1.0), (GB, 1.0), (GB + 6, .02))
show(K, 'fx_ring0', (29, .3, (0, -1.6, 0)), (37, 1.9, (0, -1.6, 0)), (43, 2.4, (0, -1.6, 0)), (46, .02, (0, -1.6, 0)))
show(K, 'fx_ring1', (GA - 4, .2, (0, -.3, 0)), (GA + 5, 1.75, (0, -.3, 0)), (GB, 1.75, (0, -.3, 0)), (GB + 6, .02, (0, -.3, 0)))
m.play('defend', DEF, {11: SET, 26: SET, 30: BEAR, 37: SET, GB: SET}, K, stride(), guard=(GA, GB))

# ---- summon: curled round the closed ring of light, brow to the ground; the ring breaks in two, and he opens to his full height
SUM = 66
CURL = king(hips=(26, 0, 0), spine=(14, 0, 0), chest=(16, 0, 0), head=(26, 0, 0), neck=(12, 0, 0), mb=(6, 0, 0), at=(0, .18, -.62), mneck=(12, 0, 0), mhead=(30, 0, 0), trunk=26, ear=-34, lance=(A(-.42, -1.02, 1.92), (.72, -.62, .30), (.3, -.5, -.8), (-.9, .2, -.2)), left=(A(.36, -1.10, 1.86), (.9, .1, -.2), (-20, 30, 0)))
STIR = king(hips=(22, 0, 0), spine=(12, 0, 0), chest=(14, 0, 0), head=(6, 0, 0), neck=(4, 0, 0), mb=(5, 0, 0), at=(0, .14, -.56), mneck=(10, 0, 0), mhead=(22, 0, 0), trunk=22, ear=-26, lance=(A(-.46, -.98, 2.00), (.60, -.68, .42), (.3, -.5, -.8), (-.9, .2, -.2)), left=(A(.38, -1.06, 1.92), (.9, .1, -.2), (-20, 30, 0)))
OPEN = king(hips=(-3, 0, -6), spine=(-5, 0, 0), chest=(-9, 0, -4), head=(-12, 0, 4), mb=(-6, 0, 0), at=(0, .02, .05), mneck=(-6, 0, 0), mhead=(-18, 0, 0), trunk=-34, ear=30, lance=(A(-.92, -.30, 3.12), (-.30, -.16, .94), (.9, -.2, 0), (-1, .2, -.2)), left=(A(.98, -.44, 2.72), (.8, .4, -.7), (-30, 40, 0)))
K = burn({}, SUM, track({0: .02, 26: .02, 36: 1.4, 46: 1.15, SUM: 1}), track({0: .05, 14: .05, 26: .6, 36: 1.4, SUM: 1}))
for f_, v in ((0, .05), (11, .05), (18, 1.5), (26, 1.0), (SUM, 1)):
    K.setdefault(f_, {}).update({'eye.L': dict(scale=(1, v, 1)), 'eye.R': dict(scale=(1, v, 1))})
S0 = A(0, -1.55, 1.42) - GC                                                # the ring he sleeps round, and where it goes
S1 = HO - LOW + A(0, .02, .06) - GC
for q, n_ in SIDES:
    d_ = lambda o, b: tuple(b + A(q * o * cos(math.radians(24)), 0, -q * o * sin(math.radians(24))))
    show(K, 'fx_half' + n_, (0, .62, d_(-.022, S0)), (14, .66, d_(-.022, S0)), (18, .70, d_(-.022, S0)), (23, .74, d_(.16, S0 + A(0, .0, .15)), (0, 0, 0)), (32, .60, d_(.10, (S0 + S1) / 2 + A(0, -.3, 1.0))), (38, .47, d_(.03, S1)), (43, .45, d_(.02, S1)), (47, .02, d_(.02, S1)))
    for f_, v in ((0, .01), (34, .01), (42, 1.06), (47, 1.0), (SUM, 1)):
        K.setdefault(f_, {})['halo' + n_] = dict(scale=v)
show(K, 'fx_pane', (0, .56, tuple(S0)), (16, .60, tuple(S0)), (22, .66, tuple(S0 + A(0, 0, .1))), (27, .02, tuple(S0 + A(0, 0, .3))))
show(K, 'fx_star', (18, .1, tuple(A(0, -1.75, 1.45) - END)), (22, .95, tuple(A(0, -1.75, 1.5) - END)), (29, .02, tuple(A(0, -1.75, 1.7) - END)))
show(K, 'fx_ring0', (20, .2, (0, -.6, 0)), (29, 2.0, (0, -.4, 0)), (38, 2.4, (0, -.2, 0)), (42, .02, (0, -.2, 0)))
show(K, 'fx_ring1', (36, .3), (46, 2.0), (52, 2.4), (55, .02))
for i, n in enumerate(WALL):
    a = 2 * pi * (i + .5) / 6
    lo_ = tuple(A(1.7 * sin(a), .2 - 1.9 * cos(a), .02) - (m.bones[n][0] - LOW))
    show(K, n, (24 + i, (.4, .4, .06), lo_), (31 + i, (.95, .95, 1.0), lo_), (44, (.9, .9, .9), lo_), (53, (.05, .05, .02), lo_))
m.play('summon', SUM, {0: CURL, 11: CURL, 20: STIR, 37: OPEN, 45: OPEN, SUM: READY}, K, stride())


def card():
    """He reins the mammoth up, one foot lifted, the lance high, the wind in cloak and hair."""
    p = king(hips=(6, 0, -10), chest=(-4, 0, -8), head=(-2, 0, 12), mb=(-7, 0, 0), at=(0, .05, .06), mhead=(-4, 0, -8), trunk=-30, ear=22, lance=(A(-.78, -.46, 2.86), (-.30, -.44, .84), (.9, -.2, 0)), left=(A(.46, -.28, 2.66), (1, .45, .0), (10, 50, -30)))
    K = {4: {}}
    for n, a_ in (('ckL', 9), ('ckM', 8), ('ckR', 7)):
        for i in range(3):
            K[4][f'{n}{i + 1}'] = (12, 0, -a_)
    for f in (0, 4, 8):
        K.setdefault(f, {})
        K[f]['fx_ring0'] = dict(scale=1.9, loc=(0, -.1, 0))
        for i, (x, y, k) in enumerate(((-1.25, .55, .8), (1.35, .1, .95), (1.15, 1.25, 1.1), (-1.0, 1.45, 1.0))):
            K[f][WALL[i]] = dict(scale=k, loc=tuple(A(x, y, .02) - (m.bones[WALL[i]][0] - LOW)))
    m.play('card', 8, {0: p, 4: p, 8: p}, K, stride({'f.R': lambda f: A(0, -.30, .42, -26)}), soft=[])


m.card_pose = card

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        if clip == 'card':
            card(); fr = ['4']
        v = (('body', 25, 5), ('body', 90, 5), ('body', 160, 12), ('head', 22, 3), ((A(0, -1.5, 1.5), 2.2), 35, 5), ('body', 45, 58), ('body', -135, 58)) if not os.environ.get('V') else eval(os.environ['V'])
        m.preview(sys.argv[1], [('body', 34, -3)] if clip == 'card' else [((A(0, -1.4, 1.7), 7.5), 40, 14)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if len(fr) > 1 else 700)
    else:
        m.finish(card=dict(clip='card', frame=4, yaw=34, pitch=-3, zoom=1.2), soft=1, ao_tint='#23554a', ao=0 if '--draft' in sys.argv else .5)
