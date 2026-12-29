"""Cairnhound, Warden of the Barrow: a hound as tall as a man's chest, lean and upright, in old jade plate that the moss has begun to take back.
Green fire burns behind his ribs and in the closed helmet; his mane is smoke that has learned to hang like cloth. At his neck, a grave lamp.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import show as _show
from human import _stitch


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


class Hound(Monster):
    """The card has a pose of its own, made after the export: card_pose() defines the clip 'card'."""
    card_pose = None

    def add(s, geo, *a, **kw):
        k = geo.sharp
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)

    def slim(s, tris):
        """Leaves out what nobody can ever see, then thins every part by the same share until the whole figure has this many triangles."""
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
            if p.mat in ('cloth', 'hair', 'skin') or p.mat.startswith('glow') or p.sharp == 181:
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
        s.slim(TRIS)
        return super().finish(**kw)

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


TRIS = 106000
m = Hound('cairnhound', 'Cairnhound, Warden of the Barrow', deck='Undead', attribute='DARK', type='Beast', level=4, role='small', atk=1800, defense=1000, accent='#6dffc6', range='melee', reach=4.0,
          lore='The king under the hill took his gold with him, and his horses, and one dog. '
               'Robbers have come for the gold ever since, and have always met the dog first.')
J0, J1, J2, J3, J4 = '#0f312b', '#2a6a5c', '#5fae98', '#9ad6c3', '#d5f3e8'         # old jade, dark to light
H0, H1 = '#28594d', '#5a9f8d'                                                        # the hide under it
M0, M1, M2 = '#3c6632', '#5f9446', '#9cc76a'                                         # moss
BR, BR2, BR3 = '#c99a4a', '#7d5a26', '#f3d08a'                                       # old bronze
BONE, BONE1, BONE2 = '#f2ead6', '#d9ccad', '#a8987a'
EYE, PALE = '#7dffcf', '#eafff6'
FIRE = 'glow:#4dffb4'
SIDES = ((1, '.L'), (-1, '.R'))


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


def band(P, N, w, col, mat='glow:' + EYE, lift=.006, closed=False):
    """A carved line: one open strip of light or metal along P on a surface with normals N; w = its width."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
    S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-12
    k = np.linspace(0, 1, len(P))
    ww = (np.broadcast_to(np.asarray(w, float), len(P)) * (1 if closed else np.minimum(1, .25 + 6 * np.minimum(k, 1 - k))))[:, None] / 2
    n = len(P)
    v = np.vstack([P + N * lift - S * ww, P + N * (lift + .002), P + N * lift + S * ww])
    F = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(2) for i in range(n if closed else n - 1)]
    g = Geo(v, F, mat=mat, sharp=180).paint(col)
    if (g.normals() * np.vstack([N, N, N])).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    return g


def gem(p, n, r=.02, tall=1.0, rays=0, bone='body', up=None, col='#54ffc0'):
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    p_ = lambda g: m.add(g.aim(p, n, up), bone)
    p_(lathe([(0, -.4 * r), (1.18 * r, -.4 * r), (1.34 * r, 0), (1.20 * r, .24 * r), (1.0 * r, .12 * r)], 20, 1, 180).scale(1, tall, 1).paint(BR).use('metal'))
    g = lathe([(1.02 * r, .06 * r), (.92 * r, .32 * r), (.62 * r, .54 * r), (0, .66 * r)], 20, 1, 180).scale(1, tall, 1)
    p_(g.grad(tuple(np.array(rgb(col)) * .35), tuple(mix(col, '#ffffff', .35)), 'y').use('gem'))
    for i in range(rays):
        a = 2 * pi * i / rays
        p_(ball(r * .17, 8, 5).move(1.58 * r * cos(a), 1.58 * r * tall * sin(a), 0).paint(BR).use('metal'))


# ================================================================ skeleton
bb = lambda n, h, t, p: m.bone(n, h, t, p)
bb('root', (0, 0, 0), (0, 0, .3), None)
bb('body', (0, .20, 1.30), (0, -.15, 1.32), 'root')
bb('chest', (0, -.10, 1.32), (0, -.52, 1.34), 'body')
bb('loin', (0, .20, 1.30), (0, .58, 1.28), 'body')
DH = A(0, -.055, -.215)                                                   # where the head is carried: forward and low, as a hound does
bb('neck1', (0, -.50, 1.32), (0, -.74, 1.54), 'chest')
bb('neck2', (0, -.74, 1.54), (0, -.93, 1.73), 'neck1')
bb('head', A(0, -.88, 1.945) + DH, A(0, -1.40, 1.86) + DH, 'neck2')
bb('jaw', A(0, -1.02, 1.88) + DH, A(0, -1.42, 1.78) + DH, 'head')
FL, HL = (A(.165, -.44, 1.20), A(.190, -.25, .87), A(.185, -.38, .40)), (A(.150, .52, 1.18), A(.200, .26, .88), A(.185, .76, .50))
PAW = {'f': A(.185, -.43, .0), 'h': A(.185, .64, .0)}
for q, n_ in SIDES:
    s_ = A(q, 1, 1)
    for f_, (a, b, c), p in (('f', FL, 'chest'), ('h', HL, 'loin')):
        bb(f_ + 'a' + n_, a * s_, b * s_, p); bb(f_ + 'b' + n_, b * s_, c * s_, f_ + 'a' + n_); bb(f_ + 'c' + n_, c * s_, (PAW[f_] + A(0, -.05, .05)) * s_, f_ + 'b' + n_)
    bb('ear' + n_, A(q * .085, -.96, 2.09) + DH, A(q * .17, -.66, 2.28) + DH, 'head')
TA = np.array([(0, .66, 1.34), (0, .86, 1.28), (0, .99, 1.06), (0, 1.06, .80), (0, 1.17, .58)])
TAIL = [bb(f'tail{i + 1}', TA[i], TA[i + 1], f'tail{i}' if i else 'loin') for i in range(4)]
m.soft = [dict(bones=TAIL, w=.40, amp=3.0, axis=(0, 0, 1), most=26)]

# ================================================================ the hound: hide, legs, paws
tr_ = lambda P, r, s=22: tube(P, r, s, 5, sharp=180)
parts = [ball((.225, .34, .38), 26, 18).move(0, -.40, 1.14), ball((.15, .22, .20), 20, 12).move(0, -.62, 1.22),
         tr_([(0, -.48, 1.24), (0, -.66, 1.42), (0, -.80, 1.58), (0, -.95, 1.72)], [.235, .200, .172, .150]),
         tr_([(0, -.20, 1.36), (0, .15, 1.36), (0, .45, 1.32), (0, .66, 1.26)], [.10, .085, .13, .12]),
         ball((.175, .23, .21), 22, 14).move(0, .50, 1.23)]
for q, _ in SIDES:
    parts += [tr_([(q * .13, -.46, 1.36), (q * .155, -.44, 1.18), (q * .175, -.36, 1.02)], [.10, .125, .10], 18), tr_([(q * .11, .54, 1.30), (q * .145, .47, 1.12), (q * .175, .34, .96)], [.14, .175, .135], 18)]
g = fuse(parts, .026, 6, 8200)
g.grad(H0, H1, 'z', .85, 1.6)
m.add(g.use('skin'), bones=['chest', 'loin', 'body', 'neck1', 'neck2', 'head'], power=5)
for f_, (a, b, c), rr in (('f', FL, (.125, .108, .078, .074, .045)), ('h', HL, (.165, .140, .090, .078, .040))):
    p = PAW[f_]
    pts = [a + (a - b) * .15, (a + b) / 2, b, b + (c - b) * .35, c]
    if f_ == 'h':
        pts[3] = b + (c - b) * .32 + A(0, .03, 0)
    leg = tube(pts, rr, 20, 5, sharp=180)
    m.add(leg.grad(H0, H1, 'z', .85, 1.6).tint(H1, lambda v, n: smoothstep(v[:, 2], .95, .60)).use('skin'), bones=[f_ + 'a.L', f_ + 'b.L', f_ + 'c.L'], power=7, mirror=True)
    pa = [tube([c, (c * .45 + p * .55) + A(0, .012, .02), p + A(0, .01, .085)], [.052, .043, .052], 18, 5, sharp=180), ball((.068, .085, .052), 20, 12).move(*(p + A(0, -.03, .062)))]
    for i in range(4):
        x = (i - 1.5) * .037
        pa.append(ball((.026, .058, .036), 14, 10).move(*(p + A(x * 1.12, -.10 + .012 * abs(i - 1.5) * 1.6, .040))))
    foot = fuse(pa, .0125, 4, 1900)
    big = 1 + .24 * smoothstep(foot.v[:, 2], .16, .09)
    foot.v[:, 0] = p[0] + (foot.v[:, 0] - p[0]) * big; foot.v[:, 1] = p[1] - .02 + (foot.v[:, 1] - p[1] + .02) * big; foot.v[:, 2] *= 1 + .10 * smoothstep(foot.v[:, 2], .16, .09)
    foot.v[:, 2] = np.maximum(foot.v[:, 2], .004)
    m.add(foot.grad(BONE1, BONE, 'z').tint(H1, lambda v, n: smoothstep(v[:, 2], .20, .34)).use('bone'), f_ + 'c.L', mirror=True)
    for i in range(4):                                                    # claws, thick and round
        x = (i - 1.5) * .037 * 1.12
        o = p + A(x * 1.24, -.180 + .023 * abs(i - 1.5), .050)
        m.add(tube([o, o + A(0, -.035, -.004), o + A(0, -.058, -.034)], [.0165, .0130, .0045], 10, 3, sharp=180).paint(J1).tint(J0, lambda v, n, y=o[1]: smoothstep(v[:, 1], y - .03, y)).use('bone'), f_ + 'c.L', mirror=True)

# ---- the open flank: a house of ribs with fire in it
m.add(ball((.125, .30, .185), 26, 16).move(0, .06, 1.16).grad('#0f5a44', '#35c793', 'z').use(FIRE), 'body')
for i, (y, k) in enumerate(((-.10, 1.0), (.015, .98), (.13, .92), (.245, .82), (.355, .68))):
    a = np.linspace(.12, 2.75, 16)
    P = np.stack([.185 * k * sin(a) ** .8, y - .075 * (1 - cos(a)) * .6, 1.40 - .235 * k * (1 - cos(a))], 1)
    for q, _ in SIDES:
        rr = .0235 * np.interp(np.linspace(0, 1, 16), [0, .15, .85, 1], [1.1, 1, .85, .5])
        g = cord(P * [q, 1, 1], (P - A(0, y, 1.18)) * [q, 1, 1], rr, .85, False, None, BONE, 10, 'bone')
        m.add(g.tint(BONE1, lambda v, n: smoothstep(v[:, 2], 1.15, .95)), 'body')
m.add(tube([(0, -.22, .905), (0, .0, .93), (0, .18, 1.02), (0, .30, 1.11)], [.030, .027, .022, .012], 12, 4, sharp=180).paint(BONE1).use('bone'), 'body')      # the breastbone

# ================================================================ plates
def panel_(o, out, up, W, H, bulge, wrap=0.0, shape='stone', lean=0.0):
    """A domed plate as a surface fn(u, q): u across, q from its top to its bottom; out = where it looks. wrap bends its sides back round the body."""
    o, out, up = np.asarray(o, float), unit(out), np.asarray(up, float)
    up = unit(up - out * (up @ out)); sd = np.cross(up, out)

    def fn(u, q):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        if shape == 'stone':                                             # a standing stone: round shoulders above, straight sides, a soft foot
            w = np.sqrt(np.clip(1 - ((.36 - np.minimum(q, .36)) / .37) ** 2.2, .0, 1)) * (1 - .10 * smoothstep(q, .4, 1)) * np.sqrt(np.clip(1 - ((np.maximum(q, .80) - .80) / .215) ** 2.4, 0, 1))
        elif shape == 'leaf':
            w = np.sin(pi * np.clip(q * .94 + .03, 0, 1) ** .8) ** .75
        else:                                                            # 'band'
            w = 1 - .06 * np.cos(q * pi * 2) * 0
        x = u * W * np.maximum(w, .02) + lean * (q - .5)
        d = bulge * (1 - np.abs(u) ** 2.3) * (1 - np.abs(2 * q - 1) ** 3 * .75) - wrap * (u * w) ** 2
        return o + np.multiply.outer(x, sd) + np.multiply.outer((.5 - q) * H, up) + np.multiply.outer(d, out)
    fn.out = out
    return fn


def plate_sheet(fn, nu, nv, th, col, out=None, moss=None):
    """The plate as a closed sheet: col(u, q) -> 0..1 along the jade, moss(u, q) -> 0..1."""
    SGN[fn] = 1
    e = 1e-3
    N = np.cross(fn(e, .5) - fn(-e, .5), fn(0., .5 + e) - fn(0., .5 - e))
    if N @ np.asarray(out if out is not None else fn.out) < 0:
        SGN[fn] = -1
    g = cloth(fn, nu, nv, th)
    g.col[:, :3] = ramp([(0, J0), (.30, J1), (.65, J2), (1, J3)], np.clip(col(g.u, g.q), 0, 1))
    if moss:
        t = np.clip(moss(g.u, g.q), 0, 1) * g.out
        g.tint(M1, smoothstep(t, .30, .60)); g.tint(M2, smoothstep(t, .62, 1.0) * .8); g.tint(M0, np.exp(-((t - .40) / .10) ** 2) * .75)
    g.tint(J0, (~g.out) * .9)
    return g.use('bone')


def border(fn, lift=.0, k=1.0, nu=20, nv=22):
    """Points and normals once round a sheet, a little inside its edge when k < 1."""
    u = np.concatenate([np.linspace(-1, 1, nu), np.ones(nv - 2), np.linspace(1, -1, nu), -np.ones(nv - 2)]) * k
    q = .5 + (np.concatenate([np.zeros(nu), np.linspace(0, 1, nv)[1:-1], np.ones(nu), np.linspace(1, 0, nv)[1:-1]]) - .5) * k
    P, N = on_cloth(fn, u, np.clip(q, .001, .999), lift)
    keep = [0]
    for i in range(1, len(P)):
        if np.linalg.norm(P[i] - P[keep[-1]]) > .008:
            keep.append(i)
    P, N = P[keep], N[keep]
    for _ in range(2):
        P = (np.roll(P, 1, 0) + np.roll(P, -1, 0) + 2 * P) / 4
    return P, N


def spiral(fn, u0, q0, r, asp, turns=2.2, flip=1, start=0.0, w=.013, bone='body', col=EYE, n=46):
    """A carved spiral of light on a plate; asp = how much one step of u is longer than one of q."""
    t = np.linspace(0, 1, n)
    a = start + flip * 2 * pi * turns * t
    R = r * (.10 + .90 * t)
    P, N = on_cloth(fn, u0 + R * cos(a) / asp, q0 + R * sin(a), 0)
    m.add(band(P, N, w, col, lift=.0200), bone)
    return a[-1]


# ---- saddle plates that lap over one another from the withers to the croup, the moss on their backs
BY = [(-.62, .30, .245, 1.18, 1.505, 'chest', 1.02), (-.36, .30, .240, 1.18, 1.470, 'chest', 1.0), (-.10, .27, .225, 1.17, 1.445, 'body', .74), (.12, .27, .220, 1.17, 1.430, 'body', .70), (.34, .30, .225, 1.16, 1.440, 'loin', .96), (.56, .24, .205, 1.17, 1.415, 'loin', 1.0)]
for i, (y0, L, rx, zc, zt, b, an) in enumerate(BY):
    def saddle(u, q, y0=y0, L=L, rx=rx, zc=zc, zt=zt, an=an, i=i):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        a = u * (an + .10 * np.cos((q - .5) * pi))
        k = 1 + .10 * (q - .15) + .05 * np.abs(u) ** 2                     # every plate opens a little towards the tail and covers the next
        return np.stack([rx * k * sin(a) * 1.05, y0 + L * q + .05 * np.abs(u) ** 2 * (1 if i < 3 else -.4), zc + (zt - zc) * k * cos(a) + .010], -1)
    g = plate_sheet(saddle, 30, 9, .022, lambda u, q: 1.05 - .62 * np.abs(u) ** 1.6 - .12 * (1 - q), A(0, 0, 1),
                    lambda u, q, i=i: smoothstep(.62 + .16 * sin(q * 5 + i * 2.1) + .10 * sin(u * 7 + i * 1.7) - np.abs(u + .10 * sin(i * 2.7)) * 1.25, .10, .60) * (.35 + .75 * q))
    m.add(g, b)
    P, N = border(saddle)
    m.add(cord(P, N, .0115, 1, True, None, BR, 6), b)
# moss cushions along the back, where plate meets plate
rnd = np.random.default_rng(8)
for i, (x, y, z, r) in enumerate(((.045, -.35, 1.520, .058), (-.075, -.08, 1.475, .050), (.050, .15, 1.452, .054), (-.035, .37, 1.462, .060), (.060, .57, 1.440, .050), (-.150, -.38, 1.462, .044), (.145, .36, 1.398, .046))):
    c = []
    for j in range(6):
        a = 2 * pi * j / 6 + i
        k = 0 if j == 0 else .75
        c.append(ball((r * (.62 if j else .85),) * 2 + (r * (.40 if j else .55),), 14, 10).move(x + r * k * cos(a) * 1.1, y + r * k * sin(a), z - .010 * (j > 0) - abs(x) * .12 * (cos(a) * np.sign(x) * (j > 0))))
    g = fuse(c, .010, 3, 700)
    g.col[:, :3] = ramp([(0, M0), (.5, M1), (1, M2)], smoothstep(g.v[:, 2], z - r * .35, z + r * .5))
    m.add(g.use('skin'), 'chest' if y < -.2 else 'body' if y < .3 else 'loin')

# ---- the great shoulder stones and the haunch plates, each with a carved spiral of light
for q, n_ in SIDES:
    pad = bb('pad' + n_, FL[0] * A(q, 1, 1), FL[0] * A(q, 1, 1) + A(q * .2, 0, 0), 'chest')
    had = bb('had' + n_, HL[0] * A(q, 1, 1), HL[0] * A(q, 1, 1) + A(q * .2, 0, 0), 'loin')
    for (o, out, up, W, H, bu, wr, b, col) in ((A(q * .268, -.435, 1.20), A(q, -.20, .10), A(0, .10, 1), .185, .60, .055, .055, pad, 0), (A(q * .235, .48, 1.13), A(q, .10, .16), A(0, .22, 1), .165, .48, .055, .050, had, 1)):
        fn = panel_(o, out, up, W, H, bu, wr)
        g = plate_sheet(fn, 26, 30, .030, lambda u, q_: 1.05 - .48 * q_ - .20 * np.abs(u) ** 2, None, lambda u, q_, q=q: smoothstep(.40 + .10 * sin(u * 6 + q) + .06 * sin(u * 13) - q_, .0, .34))
        m.add(g, b)
        P, N = border(fn)
        m.add(cord(P, N, .0145, 1, True, None, BR, 8), b)
        asp = 2 * W / H * .95
        if not col:
            spiral(fn, 0, .50, .165, asp, 2.3, q, .6, .015, b)
            for x_ in (-.40, .40):
                spiral(fn, x_, .76, .080, asp, 1.6, q * np.sign(x_), 2.0, .010, b)
        else:
            spiral(fn, 0, .54, .170, asp, 2.1, -q, .6, .014, b)

# ---- breast plate, legs
fn = panel_(A(0, -.785, 1.09), A(0, -1, .05), A(0, -.05, 1), .185, .44, .040, .115, 'leaf')
m.add(plate_sheet(fn, 22, 18, .028, lambda u, q: .85 - .5 * q + .15 * (1 - np.abs(u))), 'chest')
P, N = border(fn); m.add(cord(P, N, .0130, 1, True, None, BR, 8), 'chest')
P, N = on_cloth(fn, np.zeros(16), np.linspace(.10, .93, 16), .014); m.add(cord(P, N, .010 * np.interp(np.linspace(0, 1, 16), [0, .1, .8, 1], [.5, 1, 1, .4]), .9, False, None, BR, 8), 'chest')
for f_, (a, b, c), z0, z1 in (('f', FL, .16, .80), ('h', HL, .34, .80)):
    d = unit(b - c); L = np.linalg.norm(b - c)
    p0 = c + d * L * (1 - z1)
    out = unit(A(.35, -1, 0) - d * (A(.35, -1, 0) @ d))
    h = L * (z1 - z0)
    g = lathe([(.066, h * 1.0), (.098, h * .97), (.101, h * .84), (.088, h * .55), (.069, h * .18), (.076, 0), (.071, -.006), (.050, h * .1)], 28, 2, 180)
    g.col[:, :3] = ramp([(0, J1), (.5, J2), (1, J3)], smoothstep(g.v[:, 2], 0, h))
    m.add(g.aim(p0 + (A(0, .010, 0) if f_ == 'h' else 0), d, out).use('bone'), f_ + 'b.L', mirror=True)
    t = np.linspace(0, 2 * pi, 28, endpoint=False)
    for z_, r_, w_ in ((h * .965, .099, .011), (.002, .076, .010)):
        m.add(cord(np.stack([r_ * cos(t), r_ * sin(t), 0 * t + z_], 1), np.stack([cos(t), sin(t), 0 * t], 1), w_, 1, True, None, BR, 8).aim(p0 + (A(0, .010, 0) if f_ == 'h' else 0), d, out), f_ + 'b.L', mirror=True)
    o = b + out * .055
    k_ = panel_(o + d * (.010 if f_ == 'h' else -.050) + out * .020, out, d, .082, .235 if f_ == 'h' else .19, .040, .050, 'leaf')
    m.add(plate_sheet(k_, 14, 12, .020, lambda u, q: .95 - .4 * np.abs(2 * q - 1)), f_ + 'b.L', mirror=True)
    P, N = border(k_, nu=12, nv=14); m.add(cord(P, N, .0085, 1, True, None, BR, 6), f_ + 'b.L', mirror=True)
    p = PAW[f_]                                                          # a shell over the back of the paw
    k_ = panel_(p + A(0, -.062, .124), unit(A(0, -.62, 1)), A(0, 1, .62), .082, .185, .024, .040, 'leaf')
    m.add(plate_sheet(k_, 14, 10, .016, lambda u, q: .9 - .3 * q), f_ + 'c.L', mirror=True)
    P, N = border(k_, nu=12, nv=12); m.add(cord(P, N, .0070, 1, True, None, BR, 6), f_ + 'c.L', mirror=True)

# ---- neck: lames over the nape
NK = spline(np.array([(0, -.48, 1.27), (0, -.66, 1.45), (0, -.80, 1.60), (0, -.95, 1.74)]), 10)
NR = np.interp(np.linspace(0, 1, len(NK)), [0, .33, .66, 1], [.240, .208, .180, .158])
for i in range(5):
    k = int(3 + 5.2 * i)
    c, d, r_ = NK[k], unit(NK[min(k + 2, len(NK) - 1)] - NK[k - 2]), NR[k] + .012
    bk = unit(A(0, 1, 0) - d * d[1])

    def lame(u, q, c=c, d=d, r_=r_, bk=bk):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        a = u * 2.35
        R = r_ * (1.10 - .13 * q)
        return c + np.multiply.outer(sin(a) * R, A(1, 0, 0)) + np.multiply.outer(cos(a) * R, bk) + np.multiply.outer(-.048 + .115 * q - .025 * np.abs(u) ** 2, d)
    m.add(plate_sheet(lame, 28, 6, .018, lambda u, q: .85 - .45 * np.abs(u) ** 2 - .2 * q, bk), bones=['neck1', 'neck2', 'chest'] if i < 3 else ['neck1', 'neck2', 'head'], power=4)
    P, N = on_cloth(lame, np.linspace(-1, 1, 26), np.full(26, .02), .004)
    m.add(cord(P, N, .0095, 1, False, None, BR, 6), bones=['neck1', 'neck2', 'chest'] if i < 3 else ['neck1', 'neck2', 'head'], power=4)

# ================================================================ helmet: a long closed snout
S_ = [0, .10, .30, .50, .66, .82, 1]
HP = np.array([(0, -1.425, 1.800), (0, -1.385, 1.808), (0, -1.270, 1.826), (0, -1.155, 1.862), (0, -1.075, 1.930), (0, -.97, 1.985), (0, -.855, 1.975)]) + DH
HW = [.048, .076, .086, .112, .160, .164, .130]
HT = [.044, .064, .068, .082, .146, .150, .116]
HB = [.034, .046, .058, .072, .094, .118, .115]
at_ = lambda s, t: np.interp(np.asarray(s, float), S_, t)


def skull(a, s, off=0.0):
    """Surface of the helmet: a = 0 on top, + her left, pi below; s from the nose (0) to the nape (1)."""
    a, s = np.broadcast_arrays(np.asarray(a, float), np.asarray(s, float))
    C = np.stack([np.interp(s, S_, HP[:, i]) for i in range(3)], -1)
    ca, sa = cos(a), sin(a)
    e = .82
    x = np.sign(sa) * np.abs(sa) ** e * (at_(s, HW) + off)
    z = np.where(ca > 0, np.abs(ca) ** e * (at_(s, HT) + off), -np.abs(ca) ** e * (at_(s, HB) + off))
    ridge = .014 * np.exp(-(a / .20) ** 2) * smoothstep(s, .02, .15)
    return C + np.stack([x, 0 * x, z + ridge], -1)


sm = lambda x: x
IN = np.linspace(0, 1, 24)
aa = np.linspace(-pi, pi, 36, endpoint=False)
g = rings([skull(aa, v, -.018) for v in IN], True)                          # the dark inside, with a glow deep in the throat
m.add(g.paint('#0a1c17').tint('#2fd79a', lambda v, n: np.exp(-((v[:, 1] + 1.36) / .15) ** 2) * .55).use('skin'), 'head')
JL = 1.98                                                                 # how far down the sides the upper half reaches
up_h = lambda u, q: skull(np.asarray(u) * (JL - .30 * smoothstep(np.asarray(q, float), .52, .25)), np.asarray(q, float) * 1.0, .004)
up_h.out = A(0, 0, 1)
g = plate_sheet(up_h, 44, 34, .016, lambda u, q: .42 + .50 * (1 - np.abs(u)) ** .8 - .10 * np.sin(q * 3), A(0, 0, 1))
m.add(g, 'head')
P, N = border(up_h, nu=30, nv=30); m.add(cord(P, N, .0085, 1, True, None, BR, 8), 'head')


def low_h(u, q):
    """The lower jaw, closed under the snout."""
    u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
    s = .035 + .56 * q
    P = skull(pi + u * 1.38, s, .000)
    return P + np.stack([0 * u, 0 * u, -.018 + .012 * np.abs(u) ** 2 - .016 * sin(pi * q)], -1)


low_h.out = A(0, 0, -1)
g = plate_sheet(low_h, 26, 18, .015, lambda u, q: .3 + 0 * u, A(0, 0, -1))
g.col[:, :3] = np.where(g.out[:, None], ramp([(0, BONE2), (.45, BONE1), (1, BONE)], np.clip(.25 + .8 * np.abs(g.u) ** 1.2, 0, 1)), rgb('#12362e'))
m.add(g, 'jaw')
P, N = border(low_h, nu=18, nv=20); m.add(cord(P, N, .0075, 1, True, None, BR, 8), 'jaw')
for q, n_ in SIDES:
    f = lambda a, s, o=.013: (skull(a, s, .004 + o), unit(skull(a, s, .05) - skull(a, s, 0)))
    for k in range(4):                                                    # breathing slots along the snout, lit from inside
        s_ = np.linspace(.085 + .062 * k, .115 + .062 * k, 7)
        a_ = q * np.linspace(1.02, 1.52, 7)
        P, N = zip(*[f(x, y) for x, y in zip(a_, s_)])
        m.add(band(np.array(P), np.array(N), .012, EYE, lift=.0015), 'head')
    for s1, L in ((.115, .100), (.235, .070)):                             # fangs of bone close over the jaw
        o = skull(q * 1.50, s1, .010)
        m.add(tube([o + A(0, .004, .022), o + A(q * .010, -.006, -L * .45), o + A(q * .004, .010, -L)], [.0165, .0140, .0035], 12, 4, sharp=180).paint(BONE).tint(BONE1, lambda v, n, z=o[2]: smoothstep(v[:, 2], z - .03, z + .02)).use('bone'), 'head')
        m.add(ring(.0165, .0055, 16, 6, sharp=180).move(*(o + A(0, .003, .008))).paint(BR).use('metal'), 'head')
    eb = bb('eye' + n_, skull(q * .92, .545, .01), skull(q * .92, .545, .01) + A(0, 0, .06), 'head')
    # eye: a dark slit under a hard brow, a narrow light in it
    E0 = lambda t, w: skull(q * (.80 + .34 * t), .535 + .060 * t - .30 * w, .015)       # it runs across the face, rising outwards
    t = np.linspace(-1, 1, 15)
    for hw, cc, mt, l in ((.215, '#07130f', 'skin', .004), (.150, '#35d9a0', 'glow:' + EYE, .009), (.085, PALE, 'glow:' + EYE, .013)):
        k = hw * np.sqrt(np.maximum(1 - t ** 2, 0)) ** .9
        dn, tp = np.array([E0(x * (1 if hw > .16 else .84), y * .95 + .06) for x, y in zip(t, k)]), np.array([E0(x * (1 if hw > .16 else .84), -y * .55 + .06) for x, y in zip(t, k)])
        n0 = np.array([unit(np.cross(E0(x + .05, 0) - E0(x - .05, 0), E0(x, .05) - E0(x, -.05))) for x in t]); n0 = n0 * np.sign(n0 @ unit(A(q * .5, -1, .6)))[:, None]
        mdl = (dn + tp) / 2 + n0 * .004
        v = np.vstack([dn + n0 * l, mdl + n0 * l, tp + n0 * l])
        g = Geo(v, [(r * 15 + i, r * 15 + i + 1, (r + 1) * 15 + i + 1, (r + 1) * 15 + i) for r in range(2) for i in range(14)], mat=mt, sharp=180).paint(cc)
        if (g.normals() @ n0[7]).sum() < 0:
            g.f = [x[::-1] for x in g.f]
        m.add(g, eb if hw < .16 else 'head')
    v = np.linspace(-1.35, 1.75, 17); k = np.linspace(0, 1, 17)              # a hard brow of bone over it, low towards the nose, swept up towards the ear
    P = np.array([skull(q * (.80 + .34 * x), .592 + .064 * x + .012 * x * x, .016) for x in v])
    C_ = P - HP[4]
    m.add(cord(P, C_, .029 * np.interp(k, [0, .2, .6, 1], [.45, 1, .95, .30]), .9, False, None, J1, 10, 'bone').tint(J2, lambda v, n: smoothstep(n[:, 2], .1, .9)), 'head')
    P = np.array([skull(q * (.80 + .34 * x), .628 + .064 * x + .012 * x * x, .012) for x in v])
    m.add(cord(P, C_, .0085 * np.interp(k, [0, .2, .8, 1], [.4, 1, 1, .4]), 1, False, None, BR, 8), 'head')
    # ear: a tall blade of plate that sweeps back, hollow in front
    o = skull(q * .72, .84, -.010)
    d = unit(A(q * .42, 1.05, .74)); nr = unit(A(q * .85, -.30, .42))
    g = tone(petal(o, d, nr, .285, .150, -14, bud(15, .80, .55, .36, .04), .022, -.42, 18, -10, 0), [(0, J1), (.6, J2), (1, J3)], '#143a32', BR, .13)
    g.sharp = 181
    m.add(g.use('bone'), 'ear' + n_)
    # cheek plate with a stone, where the jaw hangs
    ck = panel_(skull(q * 1.62, .70, .020), A(q, -.10, -.12), A(0, .35, 1), .078, .185, .020, .02, 'leaf')
    m.add(plate_sheet(ck, 14, 14, .016, lambda u, q: .95 - .5 * q), 'head')
    P, N = border(ck, nu=12, nv=16); m.add(cord(P, N, .0075, 1, True, None, BR, 6), 'head')
    P, N = on_cloth(ck, np.array([0.]), np.array([.46]), .006); gem(P[0], N[0], .021, 1.2, 0, 'head')
k = np.linspace(.03, .97, 26)                                              # a ridge of bronze from nose to nape
P = np.array([skull(0., v, .012) for v in k])
g = cord(P, UP, .0125 * np.interp(k, [0, .1, .6, .97], [.6, 1, 1.25, .5]), 1.1, False, None, BR, 8)
g.sharp = 181
m.add(g, 'head')
p = skull(0., .60, .020); gem(p + A(0, 0, .010), unit(A(0, -.42, 1)), .026, 1.5, 0, 'head', FRONT)
m.add(ball((.030, .030, .022), 16, 10).move(*(HP[0] + A(0, .004, .018))).paint(J1).use('bone'), 'head')

# ================================================================ mane and tail of smoke that hangs like cloth
MC = {}
for nm, x in (('maL', .8), ('maM', 0.), ('maR', -.8)):
    pts = [A(x * .16, -.66, 1.66), A(x * .27, -.42, 1.64), A(x * .32, -.12, 1.58), A(x * .35, .18, 1.52)]
    MC[nm] = [bb(f'{nm}{i + 1}', pts[i], pts[i + 1], f'{nm}{i}' if i else 'neck1') for i in range(3)]
    m.soft.append(dict(bones=MC[nm], w=.36, amp=2.6, axis=(1, 0, 0) if x == 0 else (.7, 0, .7 * np.sign(x)), phase=x * 2, cycles=1, lag=.8, most=24))


def smoke(o, dr, L, W, nr, ph, chain, root, seed=0, cols=((0, '#24594d'), (.28, '#4f9c88'), (.62, '#a5dccb'), (1, '#f2fffa')), rise=.10):
    """One long strip of smoke-cloth: it leaves along dr, streams backwards in slow waves, and ends in a soft, split point."""
    k = np.linspace(0, 1, 20)
    back = unit(A(dr[0] * .35, 1, .05))
    P = np.zeros((20, 3)); P[0] = o
    for i in range(1, 20):
        d = unit(np.asarray(dr) * (1 - k[i]) ** 2.2 + back * (1 - (1 - k[i]) ** 2.2))
        P[i] = P[i - 1] + d * L / 19
    P[:, 2] += (.040 * sin(k * 7.5 + ph) * k ** .7 + rise * k ** 1.6) * (L / .8)
    P[:, 0] += .040 * sin(k * 5.5 + ph * 1.7) * k * (L / .8)
    w = W / 2 * (.50 + .50 * sin(pi / 2 * np.clip(k / .30, 0, 1))) * np.maximum(1 - (np.maximum(k - .30, 0) / .70) ** 1.5, .03) * (1 + .10 * sin(k * 15 + ph))
    N = np.asarray(nr, float) + np.outer(sin(k * 6 + ph) * .55, A(1, 0, 0))
    g = sweep(P, N, np.maximum(w, .004), np.minimum(.0085, w * .5), .35 * sin(k * 5 + ph), 12)
    f = .5 + .5 * cos(g.u * 6.5 + ph)
    g.col[:, :3] = ramp(cols, np.clip(g.t * .92 + .16 * (f - .5), 0, 1))
    f = np.clip(g.t * 3.2 - .35, 0, 3)
    w1, w2, w3 = smoothstep(f, 0, .7), smoothstep(f, .8, 1.6), smoothstep(f, 1.8, 2.7)
    ww = {root: 1 - w1}
    ww[chain[0]], ww[chain[1]], ww[chain[2]] = w1 * (1 - w2), w1 * w2 * (1 - w3), w1 * w2 * w3
    return put(g.use('cloth'), ww)


rnd = np.random.default_rng(5)
for i in range(8):                                                       # a ruff in rows: short behind the ears, long over the shoulders
    v = i / 7
    k = int((1 - v * .92) * (len(NK) - 1))
    c = NK[k]; r_ = NR[k]
    root = 'neck2' if v < .45 else 'neck1'
    for a, nm, L, ph in ((.0, 'maM', .50 + .46 * v, 1.9), (.62, 'maL', .50 + .44 * v, .7), (-.62, 'maR', .50 + .44 * v, 2.6), (1.30, 'maL', .46 + .36 * v, 3.1), (-1.30, 'maR', .46 + .36 * v, 5.0), (1.95, 'maL', .40 + .16 * v, 4.2), (-1.95, 'maR', .40 + .16 * v, .3)):
        if abs(a) > 1.9 and i % 2:
            continue
        d = A(sin(a), cos(a) * .72, cos(a) * .70)
        n_ = unit(d)
        smoke(c + n_ * r_ * .92, unit(n_ * .62 + A(0, .85, -.10 - .30 * abs(sin(a)))), L + .07 * ((i + int(abs(a) * 3)) % 2), .175, n_, i * 1.7 + ph, MC[nm], root, rise=-.06 - .16 * abs(sin(a)) - .05 * v)
P = spline(TA, 10); k = np.linspace(0, 1, len(P))
m.add(tube(P, .062 - .040 * k, 16, 1, sharp=180).grad(H1, H0, 'z').use('skin'), bones=['loin'] + TAIL, power=6)
for i in range(6):                                                       # lames over the tail
    j = int(2 + 5.5 * i); c, d = P[j], unit(P[j + 1] - P[j - 1])
    r_ = .070 - .040 * k[j]
    g = lathe([(r_ * .80, -.045), (r_ * 1.02, -.040), (r_ * 1.10, 0), (r_ * 1.20, .050), (r_ * 1.13, .054), (r_ * .85, .02)], 20, 1, 180)
    g.col[:, :3] = ramp([(0, J1), (1, J3)], smoothstep(g.v[:, 2], -.04, .05))
    m.add(g.aim(c, d).use('bone'), bones=['loin'] + TAIL, power=8)
    t = np.linspace(0, 2 * pi, 20, endpoint=False)
    m.add(cord(np.stack([r_ * 1.18 * cos(t), r_ * 1.18 * sin(t), 0 * t + .051], 1), np.stack([cos(t), sin(t), 0 * t], 1), .0070, 1, True, None, BR, 6).aim(c, d), bones=['loin'] + TAIL, power=8)
for i in range(5):
    a = 2 * pi * i / 5
    j = int(26 + 2.5 * i)
    k2 = np.linspace(0, 1, 16)
    o = P[min(j, len(P) - 1)]
    d0 = unit(P[min(j + 1, len(P) - 1)] - P[min(j, len(P) - 1) - 1])
    r_ = A(sin(a), cos(a) * .6, cos(a) * .5)
    Q_ = o + np.outer(k2 * .46, d0 + A(0, .30, -.05)) + np.outer(.05 * sin(k2 * 6 + i) * k2 + .035 * k2, r_)
    w = .070 * np.maximum(np.minimum(1, .4 + 3 * k2) * (1 - np.maximum(k2 - .4, 0) ** 1.6 / .44), .04)
    g = sweep(Q_, r_ + A(0, 0, .3), w, np.minimum(.008, w * .5), .3, 12)
    g.col[:, :3] = ramp([(0, '#2f7565'), (.5, '#7cc4ae'), (1, '#e6fbf3')], g.t)
    m.add(g.use('cloth'), 'tail4')

# ================================================================ the chain and the grave lamp
CO = A(0, -.685, 1.475); cd = unit(A(0, -.70, .72))
t = np.linspace(0, 2 * pi, 40, endpoint=False)
g = rings([np.stack([(.226 + o) * 1.02 * cos(t), (.226 + o) * sin(t), 0 * t + h], 1) for o, h in ((-.02, -.030), (.012, -.032), (.022, 0), (.012, .032), (-.02, .030))])
m.add(g.paint(BR).tint(BR3, lambda v, n: smoothstep(n[:, 2], 0, 1) * .5).use('metal').aim(CO, cd, FRONT), 'neck1')
x_ = A(1, 0, 0); y_ = np.cross(cd, x_)
for i in range(10):
    a = 2 * pi * i / 10 + .314
    r_ = x_ * cos(a) + y_ * sin(a)
    m.add(ball((.013, .013, .013), 10, 6).move(*(CO + r_ * .248)).paint(BR3).use('metal'), 'neck1')
LA = CO + unit(A(0, -.72, -.70)) * .246 + A(0, -.050, -.020)
LL = [LA - A(0, .02 * i / 5, .047 * i) for i in range(6)]
bb('lamp1', LA, LL[3], 'neck1'); bb('lamp2', LL[3], LL[5] - UP * .22, 'lamp1')
m.soft.append(dict(bones=['lamp1', 'lamp2'], w=.45, amp=3.0, axis=(0, 1, 0), most=40))
for i in range(5):
    c = (LL[i] + LL[i + 1]) / 2
    g = tube(np.array([[.0165 * sin(a), 0, -.027 * cos(a) - .009 * np.sign(cos(a)) * abs(cos(a)) ** .5] for a in np.linspace(0, 2 * pi, 15)[:-1]]), .0070, 6, 1, 'none', up=(0, 1, 0), sharp=180)
    g.f += [(13 * 6 + j, 13 * 6 + (j + 1) % 6, (j + 1) % 6, j) for j in range(6)]
    if i % 2:
        g.rot(z=90)
    m.add(g.move(*c).paint(BR if i % 2 else BR3).use('metal'), 'lamp1' if i < 3 else 'lamp2')
LO = LL[5] - UP * .150                                                     # the lamp: a round house of bronze with a pointed roof, one flame
put_ = lambda g: m.add(g.move(*LO), 'lamp2')
put_(ring(.020, .0065, 20, 8, sharp=180).rot(90).move(0, 0, .150).paint(BR3).use('metal'))
put_(lathe([(0, .132), (.012, .128), (.022, .112), (.040, .088), (.074, .064), (.088, .054), (.084, .046), (0, .046)], 32, 2, 180).paint(BR).tint(BR3, lambda v, n: smoothstep(n[:, 2], .2, 1) * .5).use('metal'))
put_(lathe([(0, -.082), (.052, -.082), (.074, -.074), (.080, -.062), (.070, -.050), (0, -.050)], 32, 2, 180).paint(BR).use('metal'))
put_(lathe([(.058, -.052), (.064, -.02), (.064, .02), (.058, .048)], 28, 2, 180).paint('#2fbf8c').tint(PALE, lambda v, n: np.exp(-(v[:, 2] / .03) ** 2) * .8).use('glow:' + EYE))
for i in range(6):
    a = 2 * pi * i / 6
    e = A(cos(a), sin(a), 0)
    put_(rod(np.array([e * .070 - UP * .056, e * .074, e * .072 + UP * .052]), .0070, 8, 3).paint(BR).use('metal'))
put_(ball((.012, .012, .016), 12, 8).move(0, 0, -.092).paint(BR3).use('metal'))


# ================================================================ stance and steps
FOOT = {}
for f_, (a, b, c) in (('f', FL), ('h', HL)):
    for q, n_ in SIDES:
        FOOT[f_ + n_] = (PAW[f_] * A(q, 1, 1), (c - PAW[f_]) * A(q, 1, 1))
STAGGER = {'f.L': A(.02, -.10, 0), 'f.R': A(-.02, .06, 0), 'h.L': A(.02, .10, 0), 'h.R': A(-.02, -.12, 0)}                # he stands, he does not pose for a drawing


def hang(a, b, share):
    """Bone b gives back a share of all the turning its parents did: it hangs."""
    q = a.d(m.bones[b][2]).to_quaternion()
    w = q.slerp(Quaternion() if q.w > 0 else Quaternion((-1, 0, 0, 0)), share)
    a._set(b, q.inverted() @ w @ a.P[b][0] if b in a.P else q.inverted() @ w)


def stride(steps=None, base=STAGGER):
    """live(): paws stand at base, or go along steps[leg](f) = (x, y, z, pitch) from there; pitch lifts the heel (+) or the toes (-)."""
    def live(a, f):
        for b, k in (('lamp1', .95), ('maL1', .62), ('maM1', .62), ('maR1', .62)):
            hang(a, b, k)
        for l, (p, up) in FOOT.items():
            q = 1 if l[-1] == 'L' else -1
            T, pitch = p + base[l], 0.0
            if steps and l in steps:
                o = steps[l](f)
                T = T + o[:3]; pitch = o[3]
            R = quat((pitch, 0, 0))
            h = Vector(T) + R @ Vector(up)
            F, n_ = l[0], l[1:]
            a.reach(F + 'a' + n_, F + 'b' + n_, F + 'c' + n_, h, (q * .05, 1, .05) if F == 'f' else (q * .15, -1, .1), R)
            for pd, b in (('pad', 'fa'), ('had', 'ha')):
                if b[0] == F:
                    k = a.d(m.bones[b + n_][2]).to_quaternion().inverted() @ a.d(b + n_).to_quaternion()
                    a._set(pd + n_, Quaternion().slerp(k if k.w > 0 else -k, .50))
    return live


def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    if y.ndim == 1:
        return lambda f: float(pchip(x, y, float(f)))
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


def mouth(L, keys, live):
    """Where his mouth is on every frame, so that the fire comes out of it."""
    a = Act(m, L, keys, live)

    def at_f(f):
        a.P = a.poses[int(round(min(max(f, 0), L)))]; a.D = {}
        return np.array(a.at('head', skull(pi * .9, .06, .0)))
    return at_f


def move(name, L, keys, live=None, loop=False, step=2, soft=None, **ev):
    m.clip(name, L, Act(m, L, keys, live or stride(), m.soft if soft is None else soft, loop, step).done(), loop=loop, **ev)


# ================================================================ effects
def show(keys, bone, *k):
    """As in the kit, but a triple (x, y, z) means the figure's own axes for every effect that stands upright; the kit counts along the bone."""
    h, t, _ = m.bones[bone]
    if abs(unit(t - h)[2]) > .99:
        k = [(q[0], (q[1][0], q[1][2], q[1][1]), *q[2:]) if not np.isscalar(q[1]) else q for q in k]
    _show(keys, bone, *k)


def fxb(n, p, d=UP, L=.4):
    p = np.asarray(p, float)
    return bb(n, p, p + unit(d) * L, 'root')


def tongue(P, w, sides=8):
    """Fire that stands on the ground: broad at its foot, a soft point at the top."""
    P = spline(np.asarray(P, float), 4)
    q = np.linspace(0, 1, len(P))
    k = np.maximum((1 - q ** 1.5) ** .85 * (1 + .16 * sin(q * 9)), .03)
    g = sweep(P, (0, -1, .1), w * k, w * k * .6, 0, sides)
    g.col[:, :3] = ramp([(0, '#1fae7c'), (.30, '#6dffc6'), (.65, '#eafff6'), (1, '#4dffb4')], g.t)
    g.col[:, 3] = .95 * smoothstep(g.t, -.05, .16)
    return g.use('fx')


MO, MD = A(0, -3.30, 1.42), unit(A(0, -1, -.16))                          # the mouth at the blow, and where the fire goes
mx, my = unit(np.cross(MD, UP)), unit(np.cross(np.cross(MD, UP), MD))
JETS = []
for j in range(3):                                                        # the fire comes in three gusts, each a sheaf of long tongues
    n = fxb(f'fx_jet{j}', MO, MD, 1.0)
    for i in range(6 - j):
        a = 2 * pi * i / (6 - j) + j * .55
        e = mx * cos(a) + my * sin(a)
        L, sp = 1.95 - .22 * j - .16 * (i % 2), .30 + .10 * j
        k = np.linspace(0, 1, 16)
        P = MO + np.outer(k * L, MD) + np.outer(sp * k ** 1.35 + .05 * sin(k * 9 + i), e)
        w = (.030 + .150 * k ** .8) * np.maximum(1 - k ** 3.2, 0) ** .8 + .003
        g = sweep(P, e, w, w * .55, .15, 8)
        g.col[:, :3] = ramp([(0, '#ffffff'), (.35, '#d9fff0'), (.65, '#6dffc6'), (1, '#1fae7c')], g.t)
        g.col[:, 3] = .96 * (1 - .75 * smoothstep(g.t, .75, 1.0))
        m.add(g.use('fx'), n)
    JETS.append(n)
END = MO + MD * 1.25
fxb('fx_star', END); m.add(star(1.25, 6, .10, '#ffffff', '#7dffcf').aim(END, (0, 1, .5), UP), 'fx_star')
for i in range(2):
    n = fxb(f'fx_ring{i}', A(0, 0, .03))
    m.add((disc_ring(1.0, .18, 56, '#ffffff', '#35d9a0', .95, 0) + disc_ring(.76, .035, 56, '#d8fff0', '#35d9a0', .85, .2)).move(0, 0, .03 + .012 * i), n)
WALL = []
for i in range(6):                                                        # where the fire falls, the ground burns
    q = 1 if i % 2 else -1
    x, y = q * (.22 + .16 * (i // 2)), -3.95 - .42 * (i // 2)
    n = fxb(f'fx_fire{i}', A(x, y, .02))
    h_ = .82 - .08 * (i // 2)
    o = A(x, y, 0)
    for x2, s_ in ((0, 1.0), (-.16, .62), (.18, .72)):
        m.add(tongue([o + A(x2 * .8, 0, 0), o + A(x2 * 1.2, .03, h_ * s_ * .35), o + A(x2 * 1.25 + .05, .08, h_ * s_ * .70), o + A(x2 * 1.6, .20, h_ * s_)], .125 * s_ + .015), n)
    WALL.append(n)
STONE = []


def menhir(o, w, h, lean, seed, yaw):
    """A standing stone of the barrow, with moss on its head and a spiral of light cut into its face."""
    out = A(sin(math.radians(yaw)), -cos(math.radians(yaw)), 0)
    sd = np.cross(UP, out)
    k = np.concatenate([np.linspace(0, .74, 8), 1 - .26 * (1 - np.linspace(0, 1, 9)[1:]) ** 1.8])
    a = np.linspace(0, 2 * pi, 22, endpoint=False)
    W = lambda k: w * (1.08 - .20 * k + .07 * sin(k * 5 + seed)) * np.sqrt(np.maximum(1 - (np.maximum(k - .78, 0) / .2205) ** 2.6, 0))
    C = lambda k: o + UP * (h * k - .06) + sd * (lean * h * k ** 1.3)
    rows = [C(v) + np.outer(np.sign(cos(a)) * np.abs(cos(a)) ** .8 * max(W(v), .004), sd) + np.outer(np.sign(sin(a)) * np.abs(sin(a)) ** .8 * max(W(v), .004) * .52, out) for v in k]
    g = _stitch(rows, True, 180)
    z = (g.v[:, 2] - o[2]) / h
    g.col[:, :3] = ramp([(0, '#1f4a40'), (.5, '#4c8d7c'), (1, '#8cc9b6')], np.clip(z + .25 * (g.normals() @ out), 0, 1))
    g.tint(M1, smoothstep(z + .10 * sin(np.arctan2(g.v[:, 1] - o[1], g.v[:, 0] - o[0]) * 3 + seed), .82, 1.0) * .9); g.tint(M2, smoothstep(g.normals()[:, 2], .45, .95) * smoothstep(z, .75, .9) * .8)
    g = g.use('fx')
    t = np.linspace(0, 1, 44)
    an = 2 * pi * 2.3 * t + seed
    R = w * .52 * (.10 + .90 * t)
    kz = np.clip(.52 + R * sin(an) / h, 0, .98)
    P = np.array([C(b) + sd * (x_) + out * (W(b) * .52 * max(1 - (abs(x_) / max(W(b), .01)) ** 2.5, 0) ** .4 + .004) for b, x_ in zip(kz, R * cos(an))])
    b = band(P, out, .030 * w / .2, '#eafff6', 'fx', .008)
    return g, b


for i, (ang, w, h, ln) in enumerate(((0, .34, 1.70, .02), (-34, .30, 1.36, -.06), (35, .31, 1.46, .06), (-68, .27, 1.02, -.10), (70, .27, 1.10, .10))):
    a = math.radians(ang)
    o = A(1.42 * sin(a), .10 - 1.72 * cos(a), 0)
    n = fxb(f'fx_stone{i}', o)
    for g in menhir(o, w, h, ln, i * 1.3 + .4, ang):
        m.add(g, n)
    STONE.append((n, o))

# ================================================================ moves
def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), jaw=0, ear=0, tail=(0, 0, 0)):
    """One moment of the whole hound: turns in degrees on top of the way he stands. ear > 0 lays the ears back."""
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': neck, 'neck2': neck2 or tuple(.5 * x for x in neck), 'head': head, 'jaw': (jaw, 0, 0)}
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 - .15 * i) for x in tail)
    return k


def lids(K, *ks):
    for f, v in ks:
        for e in ('eye.L', 'eye.R'):
            K.setdefault(f, {})[e] = dict(scale=(1, v, 1))
    return K


def merge(*ds):
    K = {}
    for d in ds:
        for f, p in d.items():
            K.setdefault(f, {}).update(p)
    return K


STILL = ps()
IDLE = 96
K = merge({0: STILL, 22: ps(chest=(-1.5, 0, 0), at=(0, 0, .008), neck=(-1, 0, 5), head=(1, 0, 6), jaw=1, tail=(0, 0, 6)), 48: ps(at=(0, 0, .014), chest=(-2.5, 0, 0), neck=(-3, 0, 9), head=(3, 0, 10), jaw=2, ear=-4, tail=(2, 0, -4)),
           74: ps(at=(0, 0, .004), chest=(-.5, 0, 0), neck=(1, 0, -4), head=(0, 0, -6), jaw=0, ear=5, tail=(0, 0, -7)), IDLE: STILL}, lids({}, (0, 1), (34, 1), (37, .08), (41, 1), (84, 1), (87, .08), (91, 1), (IDLE, 1)))
move('idle', IDLE, K, loop=True, step=3)

ATT, HIT = 78, 37
back_ = lambda t0, n, y0, side: {t0: (0, y0, 0, 0)}


def walk(y0, f0, f1, first):
    """Two steps home from y0, as keys for one paw; first = 0 or 1, which pair goes first."""
    d = (f1 - f0) / 4
    out = {f0: (0, y0, 0, 0)}
    for j in range(2):
        a = f0 + d * (2 * j + first)
        y_a, y_b = y0 * (1 - j / 2), y0 * (1 - (j + 1) / 2)
        out[a] = (0, y_a, 0, 0); out[a + d * .5] = (0, (y_a + y_b) / 2, .13, 22); out[a + d] = (0, y_b, 0, 0)
    out[f1 + 1] = (0, 0, 0, 0)
    return out


LAND = -1.98
ST = {}
for l in FOOT:
    i = 1 if l[-1] == 'L' else 0
    if l[0] == 'f':
        t = {0: (0, 0, 0, 0), 5: (0, 0, 0, 0), 10: (0, -.06, 0, 0), 15: (0, -.10, .10, 25), 20: (0, -.95, .62, 52), 25: (0, -1.95, .55, 18), 30 + i: (0, LAND - .16, 0, -4), 33 + i: (0, LAND - .16, 0, 0), 52: (0, LAND - .16, 0, 0)}
        t.update(walk(LAND - .16, 53, 75, i))
    else:
        t = {0: (0, 0, 0, 0), 12: (0, 0, 0, 0), 17: (0, .02, .02, 34), 21: (0, -.32, .52, 80), 26: (0, -1.20, .66, 66), 32 - i: (0, LAND + .02, .05, 10), 35 - i: (0, LAND + .02, 0, 0), 52: (0, LAND + .02, 0, 0)}
        t.update(walk(LAND + .02, 53, 75, 1 - i))
    t[ATT] = (0, 0, 0, 0)
    ST[l] = track(t)
K = merge({0: STILL, 8: ps(body=(5, 0, 0), at=(0, .16, -.27), chest=(3, 0, 0), loin=(-5, 0, 0), neck=(20, 0, 0), head=(-24, 0, 0), ear=22, tail=(10, 0, 0)), 12: ps(body=(6, 0, 0), at=(0, .18, -.30), chest=(3, 0, 0), loin=(-6, 0, 0), neck=(22, 0, 0), head=(-26, 0, 0), ear=26, tail=(14, 0, 0)),
           17: ps(body=(-24, 0, 0), at=(0, -.34, .18), chest=(-4, 0, 0), loin=(6, 0, 0), neck=(14, 0, 0), head=(8, 0, 0), ear=20, tail=(-14, 0, 0)), 23: ps(body=(-8, 0, 0), at=(0, -1.18, .56), chest=(-3, 0, 0), loin=(5, 0, 0), neck=(16, 0, 0), head=(-10, 0, 0), jaw=8, ear=20, tail=(-26, 0, 0)),
           28: ps(body=(9, 0, 0), at=(0, -1.72, .20), chest=(2, 0, 0), neck=(4, 0, 0), head=(-8, 0, 0), jaw=12, ear=14, tail=(-20, 0, 0)), 33: ps(body=(8, 0, 0), at=(0, LAND + .02, -.20), chest=(3, 0, 0), loin=(-5, 0, 0), neck=(-6, 0, 0), head=(4, 0, 0), jaw=8, ear=18),
           HIT: ps(body=(7, 0, 0), at=(0, LAND - .06, -.18), chest=(2, 0, 0), loin=(-4, 0, 0), neck=(26, 0, 0), head=(-22, 0, 0), jaw=30, ear=30, tail=(-12, 0, 0)), HIT + 11: ps(body=(7, 0, 0), at=(0, LAND - .04, -.17), chest=(2, 0, 0), loin=(-4, 0, 0), neck=(24, 0, 3), head=(-20, 0, 2), jaw=27, ear=28, tail=(-8, 0, 5)),
           54: ps(at=(0, LAND * .98, -.05), neck=(6, 0, 0), head=(-4, 0, 0), jaw=2, ear=6), 64: ps(at=(0, LAND * .50, -.02), neck=(3, 0, -5), head=(0, 0, -5), tail=(0, 0, 8)), 75: ps(at=(0, 0, -.01)), ATT: STILL}, lids({}, (0, 1), (10, .7), (HIT, 1.35), (HIT + 12, 1.2), (60, 1), (ATT, 1)))
MF = mouth(ATT, K, stride(ST))
at_m = lambda f, k=0.0: tuple(MF(f) - MO + MD * k)
for j, n in enumerate(JETS):
    t0 = HIT - 2 + 4 * j
    show(K, n, (t0, (.35, .10, .35), at_m(t0)), (t0 + 2, (.7, .6, .7), at_m(t0 + 2)), (t0 + 4, (.95, 1.0, .95), at_m(t0 + 4)), (t0 + 8, (1.12, 1.08, 1.12), at_m(t0 + 8)), (t0 + 11, (1.0, .85, 1.0), at_m(t0 + 11, .35)), (t0 + 13, (.30, .15, .30), at_m(t0 + 13, 1.5)))
show(K, 'fx_star', (HIT, .2), (HIT + 4, 1.1), (HIT + 11, .02))
show(K, 'fx_ring0', (30, .2, (0, LAND - .4, 0)), (37, 1.15, (0, LAND - .4, 0)), (42, 1.5, (0, LAND - .4, 0)), (45, .02, (0, LAND - .4, 0)))
show(K, 'fx_ring1', (HIT + 3, .2, (0, END[1], 0)), (HIT + 11, 1.4, (0, END[1], 0)), (HIT + 17, 1.8, (0, END[1], 0)), (HIT + 20, .02, (0, END[1], 0)))
for i, n in enumerate(WALL):
    t0 = HIT + 2 + 3 * (i // 2)
    show(K, n, (t0, (.3, .3, .08)), (t0 + 4, (1.05, 1.05, 1.15)), (t0 + 12, .95), (t0 + 19, (.05, .05, .02)))
move('attack', ATT, K, stride(ST), step=2, hit=HIT)

DEF, GA, GB = 68, 15, 48
DG = {'f.L': {0: (0, 0, 0, 0), 2: (0, -.10, .16, 20), 5: (0, .10, 0, 10), 7: (0, -.08, .13, 20), 10: (0, .06, 0, 6), 12: (0, -.04, 0, 0), 54: (0, -.04, 0, 0), 58: (0, -.02, .07, 12), 62: (0, 0, 0, 0), DEF: (0, 0, 0, 0)},
      'f.R': {0: (0, 0, 0, 0), 3: (0, 0, 0, 0), 5: (0, -.12, .15, 20), 8: (0, .08, 0, 10), 10: (0, -.08, .12, 18), 13: (0, -.06, 0, 0), 50: (0, -.06, 0, 0), 54: (0, -.03, .07, 12), 58: (0, 0, 0, 0), DEF: (0, 0, 0, 0)}}
LOWK = ps(body=(9, 0, 0), at=(0, .12, -.30), chest=(4, 0, 0), loin=(-6, 0, 0), neck=(26, 0, 0), head=(-32, 0, 0), jaw=8, ear=26, tail=(12, 0, 0))
HITK = ps(body=(10, 0, 0), at=(0, .20, -.35), chest=(5, 0, 0), loin=(-7, 0, 0), neck=(31, 0, 0), head=(-36, 0, 0), jaw=12, ear=34, tail=(16, 0, 0))
K = merge({0: STILL, 6: ps(body=(7, 0, 0), at=(0, .08, -.18), chest=(3, 0, 3), neck=(30, 0, 4), head=(-10, 0, 0), ear=14), 13: LOWK, 27: LOWK, 31: HITK, 38: LOWK, GB: LOWK, 60: ps(at=(0, .02, -.04), neck=(4, 0, 0), head=(-4, 0, 0)), DEF: STILL}, lids({}, (0, 1), (13, .75), (GB, .75), (60, 1), (DEF, 1)))
for i, (n, o) in enumerate(STONE):
    t0 = 7 + 2 * ((i + 1) // 2)
    d_ = lambda z: (0, 0, z)
    show(K, n, (t0, (1, 1, .05), d_(0)), (t0 + 5, (1.02, 1.02, 1.08), d_(0)), (t0 + 8, 1.0, d_(0)), (28, 1.0, d_(0), (0, 0, 0)), (31, (1.03, 1.03, 1.02), (o[0] * .02, .05, 0), (3, 0, 0)), (35, 1.0, d_(0), (-1, 0, 0)), (39, 1.0, d_(0), (0, 0, 0)), (GB, 1.0, d_(0)), (GB + 8, (1, 1, .03), d_(0)))
show(K, 'fx_ring0', (6, .2, (0, -.2, 0)), (GA + 2, 1.75, (0, -.2, 0)), (GB, 1.75, (0, -.2, 0)), (GB + 6, .02, (0, -.2, 0)))
show(K, 'fx_ring1', (29, .3, (0, -1.3, 0)), (37, 1.5, (0, -1.3, 0)), (43, 1.9, (0, -1.3, 0)), (46, .02, (0, -1.3, 0)))
move('defend', DEF, K, stride({k: track(v) for k, v in DG.items()}), guard=(GA, GB))

# ---- summon: he lies among the stones of the barrow; the light comes back into him, he stands, and calls once with fire in his throat
SUM = 64
LIE = {'f.L': (.02, -.34, 0, 0), 'f.R': (-.02, -.44, 0, 0), 'h.L': (.06, -.20, 0, 0), 'h.R': (-.06, -.14, 0, 0)}
UPS = {l: track({0: v, 20 + 2 * i: v, 24 + 2 * i: tuple(x * .5 for x in v[:2]) + (.10, 16), 29 + 2 * i: (0, 0, 0, 0), SUM: (0, 0, 0, 0)}) for i, (l, v) in enumerate(LIE.items())}
DOWN_ = ps(body=(3, 0, 0), at=(0, .02, -.64), chest=(2, 0, 0), neck=(32, 0, 10), neck2=(16, 0, 6), head=(4, 0, 4), ear=30, tail=(18, 0, 14))
CALL = ps(body=(-4, 0, 0), at=(0, .04, .02), chest=(-6, 0, 0), neck=(-16, 0, 0), neck2=(-12, 0, 0), head=(-26, 0, 0), jaw=30, ear=34, tail=(-8, 0, 0))
K = merge({0: DOWN_, 12: DOWN_, 19: ps(body=(3, 0, 0), at=(0, .02, -.60), chest=(1, 0, 0), neck=(12, 0, 2), neck2=(6, 0, 0), head=(-8, 0, 0), ear=-4, tail=(14, 0, 8)), 32: ps(body=(-3, 0, 0), at=(0, .03, -.05), neck=(4, 0, 0), head=(2, 0, 0), ear=8), 39: CALL, 49: CALL, SUM: STILL},
          lids({}, (0, .04), (11, .04), (18, 1.4), (26, 1), (SUM, 1)))
for i, (n, o) in enumerate(STONE):
    a = 2 * pi * (i + .5) / 5
    lo_ = lambda z: tuple(A(1.25 * sin(a), .10 - 1.45 * cos(a), z) - o)
    show(K, n, (0, .62, lo_(0)), (17 + 2 * i, .64, lo_(0)), (28 + 2 * i, (.62, .62, .02), lo_(0)))
show(K, 'fx_ring0', (13, .2, (0, -.1, 0)), (22, 1.5, (0, -.1, 0)), (30, 1.7, (0, -.1, 0)), (34, .02, (0, -.1, 0)))
show(K, 'fx_ring1', (40, .3), (48, 1.7), (54, 2.0), (57, .02))
MF = mouth(SUM, K, stride(UPS))
for j, n in enumerate(JETS):
    t0 = 38 + 3 * j
    at_2 = lambda f, k=0.0: tuple(MF(f) - MO + A(0, -.5, .86) * k)
    show(K, n, (t0, (.2, .05, .2), at_2(t0), (-50, 0, 0)), (t0 + 2, (.36, .28, .36), at_2(t0 + 2), (-50, 0, 0)), (t0 + 4, (.50, .48, .50), at_2(t0 + 4), (-50, 0, 0)), (t0 + 7, (.55, .54, .55), at_2(t0 + 7), (-50, 0, 0)), (t0 + 10, (.15, .06, .15), at_2(t0 + 10, .8), (-50, 0, 0)))
move('summon', SUM, K, stride(UPS))


def card():
    """One paw on a stone of the barrow, the head turned to whoever comes too near."""
    p = ps(body=(-6, 0, 0), at=(0, .02, .03), chest=(-2, 0, 4), neck=(4, 0, 12), neck2=(6, 0, 8), head=(8, 0, 10), jaw=12, ear=8, tail=(-14, 0, -12))
    K = merge({0: p, 4: dict(p), 8: p})
    for f in (0, 4, 8):
        K[f]['fx_ring0'] = dict(scale=1.06, loc=(0, -.02, 0))
        for i, x, y, k in ((4, -.24, -.60, (1.20, 1.30, .30)), (0, .50, 1.20, .98), (2, -.78, .80, .86)):
            n, o = STONE[i]
            K[f][n] = dict(scale=k if np.isscalar(k) else (k[0], k[2], k[1]), loc=tuple(A(x, y, 0) - o), rot=(0, 0, -70 if i == 4 else 0))
    move('card', 8, K, stride({'f.R': lambda f: A(-.03, -.16, .30, -4)}), soft=[])


m.card_pose = card

if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=36, pitch=0, zoom=1.17), soft=1, ao_tint='#23554a', ao=0 if '--draft' in sys.argv else .5)
