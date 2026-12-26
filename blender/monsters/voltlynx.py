"""Voltlynx, Grid Runner: a machine in the shape of a great lynx, as tall as a man's chest. Black lacquer shells lie like muscles over a grey frame, a coil hums at
the throat, the mane is a bundle of light fibres, and the long tail ends in three conductors between which a spark is always waiting.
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


class Cat(Monster):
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


TRIS = 110000
m = Cat('voltlynx', 'Voltlynx, Grid Runner', deck='Tech', attribute='LIGHT', type='Machine', level=4, atk=1700, defense=1300, accent='#efff2e', range='melee', reach=3.3,
        lore='It was built to carry a single spark from one end of the dark city to the other. The city has long been lit, and still no one has found the word that tells it to stop.')
W0, W1, W2 = '#07080b', '#14171d', '#2b303a'                                         # the shells: black lacquer, shade to light
SV, SV2 = '#aeb7c6', '#eef2f8'                                                       # polished silver, for the smallest parts only
F0, F1, F2 = '#23272f', '#3d434e', '#646c79'                                         # the frame under them
CU, CU2, CU3 = '#e0a93a', '#8f6420', '#ffe08a'                                       # windings
YE, YP = '#efff2e', '#fdffd8'
GLOW = 'glow:' + YE
EYE, PALE = YE, YP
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


class Skin(Human):
    """The sculpted body as something to tailor on, with the same shell() as the kit's human: fields read c.x c.ax c.y c.z in metres and weights by bone."""

    def __init__(s, g, bones, power=5, U=.25):
        d = s.__dict__
        F = np.array([t for q in g.f for t in ([q[:3], (q[0], q[2], q[3])] if len(q) == 4 else [q])], int)
        d.update(V=g.v.copy(), F=F, U=U, _n=None, _wear=[], names=list(bones), m=m)
        t = g.copy().skin(bones, power)
        w = Monster._weights(m, t)
        W = np.zeros((len(g.v), len(bones)))
        for i, b in enumerate(bones):
            if b in w:
                W[:, i] = w[b]
        s.W = W
        s.E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
        c = Bag(x=g.v[:, 0], y=g.v[:, 1], z=g.v[:, 2])
        c['ax'], c['q'] = np.abs(c.x), np.sign(c.x)
        for i, b in enumerate(bones):
            c[b.replace('.', '_')] = W[:, i].copy()
        s.C = c

    def _put(s, g, W, **kw):
        g.w = ('map', {b: W[:, i] for i, b in enumerate(s.names) if W[:, i].max() > .004}, 0)
        return m.add(g, **kw)

    def _shell(s, field, off, col, trim, trim_r, mat, lift, sink, trim_mat, double, relax, hide):
        U = s.U
        r = s.cut(lambda c: lo(field(c), hide))
        full = s._field(field)
        if not len(r.f):
            print('  a garment is empty or fully covered'); return
        o = off * U + (np.asarray(lift(r.c), float) * U if lift else 0)
        o = np.broadcast_to(o, len(r.v))
        v = r.v + r.n * o[:, None]
        # an even outside: the cloth bridges small hollows of the body
        e = np.unique(np.sort(np.vstack([r.f[:, [0, 1]], r.f[:, [1, 2]], r.f[:, [2, 0]]]), 1), axis=0)
        dg = np.bincount(e.ravel(), minlength=len(v))[:, None]
        rim = np.zeros(len(v), bool)
        for L, _ in r.edge:
            rim[L] = True
        for _ in range(relax):
            m_ = np.zeros_like(v); np.add.at(m_, e[:, 0], v[e[:, 1]]); np.add.at(m_, e[:, 1], v[e[:, 0]])
            v = np.where(rim[:, None], v, v + (m_ / dg - v) * .5)
        v0 = v.copy()
        lines = []
        for L, cl in r.edge:                                         # borders run in long smooth curves, and what lies next to them follows
            q = v[L]
            for _ in range(36):
                m_ = (np.roll(q, 1, 0) + np.roll(q, -1, 0)) / 2
                if not cl:
                    m_[0], m_[-1] = q[0], q[-1]
                q = q + (m_ - q) * .5
            v[L] = q
            lines.append((L, cl))
        mv = v - v0
        for _ in range(14):
            m_ = np.zeros_like(mv); np.add.at(m_, e[:, 0], mv[e[:, 1]]); np.add.at(m_, e[:, 1], mv[e[:, 0]])
            mv = np.where(rim[:, None], v - v0, m_ / dg)
        v = v0 + mv
        n = len(v)
        V, F, W, C = [v], [r.f], [r.w], [r.c]
        k = n
        for L, cl in lines:                                          # the border turns down to the body
            a = v[L]
            down = r.v[L] - r.n[L] * sink * U
            for q in (a - r.n[L] * .008 * U, down):
                V.append(q); W.append(r.w[L]); C.append(r.c.pick(L))
            m_ = len(L)
            i = np.arange(m_ if cl else m_ - 1); j = (i + 1) % m_
            for up, dn in ((L, k + np.arange(m_)), (k + np.arange(m_), k + m_ + np.arange(m_))):
                F.append(np.stack([up[j], up[i], dn[i]], 1)); F.append(np.stack([up[j], dn[i], dn[j]], 1))
            k += 2 * m_
        g = Geo(np.vstack(V), np.vstack(F), mat=mat, sharp=180)
        c = Bag({q: np.concatenate([x[q] for x in C]) for q in r.c})
        s._paint(g, c, col)
        g = s._put(g, np.vstack(W))
        if trim:
            real = np.asarray(field(r.c), float) < .35                      # borders that only come from being covered carry no trim
            runs = []
            for L, cl in lines:
                if real[L].all():
                    runs.append((L, cl)); continue
                if not real[L].any():
                    continue
                L = np.roll(L, -int(np.argmin(real[L]))) if cl else L
                cur = []
                for i in list(L) + [-1]:
                    if i >= 0 and real[i]:
                        cur.append(i)
                    else:
                        if len(cur) > 5:
                            runs.append((np.array(cur), False))
                        cur = []
            for L, cl in runs:
                P, N, Wl = s._smooth_line(v[L], r.n[L], r.w[L], cl)
                t = cord(P + N * trim_r * .35 * U, N, trim_r * U, .85, cl, Wl, trim, 6, trim_mat)
                s._put(t, t.cordw)
        if trim and double:
            s.seam(lambda c_: full - 1.7, None, off + .006, trim, trim_r * .45, trim_mat, lift)
        return g

    def dress(s, edge=.060):
        """As in the kit, but in metres: what lies deeper than edge under a higher shell is left out."""
        todo, s._wear = s._wear, []
        F_ = [np.minimum(s._field(d['field']), 9) for d in todo]
        for i, d in enumerate(todo):
            h = np.full(len(s.V), -9.0)
            for j, e in enumerate(todo):
                if e['level'] > d['level'] and e.get('hides', True):
                    h = np.maximum(h, F_[j])
            s._shell(hide=(edge - h) if i else np.full(len(s.V), 9.0), **{k: v for k, v in d.items() if k not in ('kind', 'level', 'hides')})

    def line(s, field, inside, w=.008, off=.03, col=F0, mat='bone', step=.022):
        """An engraved or lit line: an open strip along the zero line of a field, where inside is positive; off in metres above the body."""
        a = s.cut(field)
        for L, cl in a.edge:
            ok = np.asarray(inside(a.c.pick(L)), float) > 0
            if not ok.any():
                continue
            runs = [(L, cl)] if ok.all() else []
            if not ok.all():
                L = np.roll(L, -int(np.argmin(ok))) if cl else L
                ok = np.asarray(inside(a.c.pick(L)), float) > 0
                cur = []
                for i, k in list(zip(L, ok)) + [(0, False)]:
                    if k:
                        cur.append(i)
                    elif cur:
                        runs.append((np.array(cur), False)); cur = []
            for I, c2 in runs:
                if len(I) < 6:
                    continue
                P, N, Wl = s._smooth_line(a.v[I], a.n[I], a.w[I], c2, 14, step)
                g = band(P, N, w, col, mat, off, c2)
                s._put(g, np.tile(Wl, (3, 1)))
        return s


def lens(p, n, r=.03, bone='head', col=YE, up=None):
    """A lit lens in a dark socket with a white rim."""
    n = unit(n)
    up = up if up is not None else (UP - n * n[2] if abs(n[2]) < .9 else FRONT)
    p_ = lambda g: m.add(g.aim(p, n, up), bone)
    p_(lathe([(0, -.5 * r), (1.45 * r, -.5 * r), (1.55 * r, -.05 * r), (1.40 * r, .22 * r), (1.12 * r, .20 * r), (1.02 * r, .02 * r), (0, 0)], 26, 1, 180).paint(W1).use('metal'))
    p_(lathe([(1.03 * r, .04 * r), (.98 * r, .16 * r), (.80 * r, .10 * r), (0, .08 * r)], 26, 1, 180).paint(F0).use('bone'))
    p_(lathe([(.76 * r, .10 * r), (.66 * r, .30 * r), (.36 * r, .42 * r), (0, .46 * r)], 22, 1, 180).paint(col).tint(YP, lambda v, k: smoothstep(k @ n, .75, 1)).use('glow:' + col))


def hub(p, n, r, bone, spokes=6):
    """A joint: dark drum, white cap, a ring of light, bolts."""
    n = unit(n); up = UP - n * n[2]
    p_ = lambda g: m.add(g.aim(p, n, up), bone)
    p_(lathe([(0, -.40 * r), (r, -.40 * r), (1.04 * r, -.1 * r), (.98 * r, .10 * r), (.80 * r, .14 * r), (0, .14 * r)], 34, 1, 180).paint(F1).tint(F2, lambda v, k: smoothstep(k @ n, .3, 1)).use('metal'))
    p_(lathe([(.80 * r, .145 * r), (.755 * r, .175 * r), (.71 * r, .145 * r)], 34, 1, 180).paint(YE).use(GLOW))
    p_(lathe([(.62 * r, .12 * r), (.60 * r, .26 * r), (.42 * r, .36 * r), (0, .40 * r)], 30, 1, 180).paint(W2).tint(W1, lambda v, k: smoothstep(k @ n, .9, .2)).use('bone'))
    for i in range(spokes):
        a = 2 * pi * i / spokes
        p_(ball((.055 * r, .055 * r, .05 * r), 8, 5).move(.89 * r * cos(a), .89 * r * sin(a), .13 * r).paint(SV).use('metal'))


# ================================================================ skeleton
bb = lambda n, h, t, p: m.bone(n, h, t, p)
bb('root', (0, 0, 0), (0, 0, .3), None)
bb('cat', (0, .05, 0), (0, .05, .3), 'root')
bb('body', (0, .20, 1.26), (0, -.12, 1.28), 'cat')
bb('chest', (0, -.10, 1.28), (0, -.50, 1.32), 'body')
bb('loin', (0, .18, 1.28), (0, .60, 1.28), 'body')
bb('neck1', (0, -.50, 1.36), (0, -.665, 1.60), 'chest')
bb('neck2', (0, -.665, 1.60), (0, -.76, 1.84), 'neck1')
HD = A(0, -.80, 1.93)
bb('head', HD, HD + A(0, -.28, -.05), 'neck2')
bb('jaw', HD + A(0, -.10, -.075), HD + A(0, -.26, -.11), 'head')
FL, HL = (A(.165, -.42, 1.20), A(.185, -.25, .88), A(.183, -.36, .40)), (A(.150, .52, 1.16), A(.200, .27, .86), A(.185, .75, .50))
PAW = {'f': A(.183, -.41, .0), 'h': A(.185, .64, .0)}
for q, n_ in SIDES:
    s_ = A(q, 1, 1)
    for f_, (a, b, c), p in (('f', FL, 'chest'), ('h', HL, 'loin')):
        bb(f_ + 'a' + n_, a * s_, b * s_, p); bb(f_ + 'b' + n_, b * s_, c * s_, f_ + 'a' + n_); bb(f_ + 'c' + n_, c * s_, (PAW[f_] + A(0, -.05, .05)) * s_, f_ + 'b' + n_)
    bb('ear' + n_, HD + A(q * .085, .03, .115), HD + A(q * .15, .08, .36), 'head')
TA = np.array([(0, .72, 1.33), (0, .95, 1.24), (0, 1.17, 1.27), (0, 1.33, 1.46), (0, 1.38, 1.72), (0, 1.32, 1.96)])
TAIL = [bb(f'tail{i + 1}', TA[i], TA[i + 1], f'tail{i}' if i else 'loin') for i in range(5)]
m.soft = [dict(bones=TAIL, w=.42, amp=2.6, axis=(0, 1, 0), most=24)]

# ================================================================ the sculpted body: everything else is cut from it
E = lambda c, r, x=0, y=0, z=0: ball(r, 24, 16).rot(x, y, z).move(*c)
T = lambda P, r, k=20: tube(P, r, k, 5, sharp=180)
parts = [E((0, -.36, 1.15), (.205, .33, .335)), E((0, -.60, 1.24), (.13, .15, .17)), E((0, -.02, 1.17), (.178, .36, .265)), E((0, .30, 1.225), (.122, .28, .180)), E((0, .57, 1.25), (.150, .24, .205)),
         T([(0, -.46, 1.30), (0, -.62, 1.52), (0, -.72, 1.72), (0, -.78, 1.90)], [.190, .150, .122, .105]), T([(0, -.45, 1.40), (0, -.10, 1.385), (0, .25, 1.355), (0, .60, 1.39)], [.080, .060, .055, .070], 16)]
limbs = []                                                                # legs are parts of their own, hung on shoulder and hip like the arms of a crane
for q, _ in SIDES:
    s_ = A(q, 1, 1)
    g_ = lambda P: [np.array(p, float) * s_ for p in P]
    parts += [E(A(.075, -.60, 1.14) * s_, (.085, .10, .15)), E(A(.085, -.40, 1.28) * s_, (.090, .17, .15)), E(A(.080, .54, 1.22) * s_, (.095, .19, .18))]
    limbs += [E(A(.140, -.43, 1.27) * s_, (.088, .160, .235), 12, q * -8), E(A(.175, -.49, 1.13) * s_, (.070, .095, .115)), E(A(.178, -.29, 1.04) * s_, (.068, .115, .165), -18),
              T(g_([(.180, -.36, 1.10), (.186, -.26, .90)]), [.085, .074]), T(g_([(.186, -.25, .92), (.190, -.285, .76), (.185, -.33, .56), (.183, -.36, .40)]), [.074, .076, .055, .047]),
              T(g_([(.183, -.36, .42), (.183, -.375, .26), (.183, -.395, .13)]), [.050, .044, .050]), E(A(.183, -.445, .072) * s_, (.074, .105, .062)),
              E(A(.135, .54, 1.18) * s_, (.105, .225, .225), 0, q * -6), E(A(.165, .43, 1.02) * s_, (.090, .165, .200), 26), T(g_([(.175, .38, 1.00), (.200, .275, .87)]), [.105, .082]),
              T(g_([(.200, .275, .88), (.200, .43, .74), (.192, .60, .60), (.185, .745, .505)]), [.080, .082, .056, .040]), T(g_([(.185, .755, .52), (.185, .71, .32), (.185, .66, .12)]), [.044, .040, .046]), E(A(.185, .60, .068) * s_, (.070, .108, .058))]
bodyg, limbg = fuse(parts, .0195, 5, 40000), fuse(limbs, .0185, 5, 40000)
for g in (bodyg, limbg):
    g.v[:, 2] = np.maximum(g.v[:, 2], .006)
S = Skin(bodyg, ['body', 'chest', 'loin', 'neck1', 'neck2', 'head'], 5)
LB = [f_ + k + n_ for f_ in 'fh' for k in 'abc' for _, n_ in SIDES] + ['chest', 'loin']
L_S = Skin(limbg, LB, 7)
up_ = .55 * smoothstep(L_S.V[:, 2], 1.16, 1.42)                             # the top of shoulder and haunch stays half with the trunk
fr_ = L_S.V[:, 1] < .05
L_S.W[:, -2:] = 0
sm_ = L_S.W.sum(1, keepdims=True)
L_S.W = np.where(sm_ > .05, L_S.W / np.maximum(sm_, .05), 0)
L_S.W[:, [LB.index('fa.L'), LB.index('ha.L')]] += ((sm_[:, 0] <= .05) & (L_S.V[:, 0] > 0))[:, None] * np.stack([fr_, ~fr_], 1)
L_S.W[:, [LB.index('fa.R'), LB.index('ha.R')]] += ((sm_[:, 0] <= .05) & (L_S.V[:, 0] <= 0))[:, None] * np.stack([fr_, ~fr_], 1)
L_S.W *= (1 - up_)[:, None]
L_S.W[:, -2], L_S.W[:, -1] = up_ * fr_, up_ * ~fr_
fw = lambda c, *n: sum(c[x + s] for x in n for s in ('_L', '_R'))            # weight of a part of the legs
frame = lambda c: ramp([(0, F0), (.5, F1), (1, F2)], np.clip(.25 + (c.z - .3) * .35, 0, 1))
for X_ in (S, L_S):
    X_.shell(lambda c: 1 + 0 * c.z, .0, frame, None, mat='bone', relax=1, sink=.0)      # the frame

white = lambda lo_=0, hi_=1.5, k=1.0: (lambda c: ramp([(0, W0), (.45, W1), (1, W2)], np.clip((c.z - lo_) / (hi_ - lo_) * k, 0, 1)))
leg = lambda c: np.maximum(fw(c, 'fa', 'fb', 'fc'), fw(c, 'ha', 'hb', 'hc'))
RIM = '#59616e'
kw = dict(trim=RIM, trim_r=.018, mat='bone', trim_mat='metal', relax=5, sink=.10)
off = lambda x: x / S.U                                                     # metres -> the kit's heads
ell_ = lambda c, y, z, ry, rz, t=0.0: (1 - np.sqrt(((((c.y - y) * cos(t) + (c.z - z) * sin(t)) / ry) ** 2) + ((-(c.y - y) * sin(t) + (c.z - z) * cos(t)) / rz) ** 2)) * min(ry, rz)
side_ = lambda c, x0=.05: c.ax - x0
# shoulder: one great shell from the withers to the arm; ribs: a long flank; haunch: one great shell; a saddle in two parts
L_S.shell(lambda c: lo(ell_(c, -.41, 1.20, .215, .335, .10), side_(c, .062), c.z - .90), off(.030), white(.85, 1.45), **kw)
S.shell(lambda c: lo(c.y + .30, .285 - c.y - .25 * (c.z - 1.12), c.z - 1.035 - .16 * (c.y + .1), 1.345 - c.z, side_(c, .03)), off(.018), white(.95, 1.40), **kw)
L_S.shell(lambda c: lo(ell_(c, .52, 1.10, .235, .300, -.18), side_(c, .055), c.z - .84), off(.028), white(.78, 1.42), **kw)
S.shell(lambda c: lo(c.z - 1.355 + .55 * c.ax + .10 * np.maximum(c.y, 0), .085 - np.abs(c.y + .265) * .55 + .06, .105 - c.ax), off(.034), white(1.2, 1.5), **kw)
S.shell(lambda c: lo(c.z - 1.33 + .55 * c.ax, c.y + .085, .285 - c.y, .095 - c.ax * .9), off(.030), white(1.2, 1.46), **kw)
S.shell(lambda c: lo(c.z - 1.335 + .45 * c.ax, c.y - .325, .74 - c.y, .110 - c.ax), off(.036), white(1.2, 1.5), **kw)
# breast: a keel; neck: throat stays frame, two shells up the nape
S.shell(lambda c: lo(-.435 - c.y - .55 * c.ax, c.z - .93 - .55 * c.ax, 1.345 - c.z + .10 * c.ax, .150 - c.ax), off(.026), white(.9, 1.4), **kw)
nk = lambda c: (c.y + .50) * .46 + (c.z - 1.36) * .89                       # height up the neck
S.shell(lambda c: lo(nk(c) - .135, .280 - nk(c), (c.y + .665 - (1.60 - c.z) * .70) * .9 + .045, c.neck1 + c.neck2 + c.chest - .5), off(.018), white(1.4, 1.8), **kw)
# legs
L_S.shell(lambda c: lo(.905 - c.z + .5 * (c.y + .26), c.z - .455, c.ax - .06, .10 - c.y), off(.019), white(.3, .95), **kw)
L_S.shell(lambda c: lo(.370 - c.z, c.z - .165, c.ax - .06, .10 - c.y), off(.015), white(.05, .42), **kw)
L_S.shell(lambda c: lo(.150 - c.z - .30 * (c.y + .40), c.z - .028, c.ax - .06, -.395 - c.y + .06, .10 - c.y), off(.012), white(.0, .16), **kw)
calf = lambda c: ((c.y - .27) * .80 + (.86 - c.z) * .60)                    # down the shank from the knee
L_S.shell(lambda c: lo(calf(c) - .045, .430 - calf(c), c.ax - .06, c.y - .12, c.z - .50, .90 - c.z + .2 * (c.y - .3)), off(.019), white(.4, .95), **kw)
L_S.shell(lambda c: lo(.445 - c.z, c.z - .165, c.ax - .06, c.y - .3), off(.015), white(.05, .46), **kw)
L_S.shell(lambda c: lo(.145 - c.z - .30 * (c.y - .64), c.z - .028, c.ax - .06, .665 - c.y, c.y - .3), off(.012), white(.0, .16), **kw)
for X_, n_t in ((S, 5200), (L_S, 7000)):
    n0 = len(m.parts)
    X_.dress()
    thin(m.parts[n0], n_t).sharp = 181                                       # the frame stays whole: raised legs open the view on it
# lines: grey joints that follow the muscles, light where the current runs
sh = lambda c: ell_(c, -.41, 1.20, .215, .335, .10)
hq = lambda c: ell_(c, .52, 1.10, .235, .300, -.18)
L_S.line(lambda c: sh(c) - .060, lambda c: lo(c.ax - .10, c.z - 1.04), .011, .0335, YE, GLOW)
L_S.line(lambda c: sh(c) - .085, lambda c: lo(c.ax - .10, c.z - 1.09), .006, .0330, F1)
L_S.line(lambda c: hq(c) - .060, lambda c: lo(c.ax - .09, c.z - .98, .74 - c.y), .011, .0315, YE, GLOW)
L_S.line(lambda c: hq(c) - .085, lambda c: lo(c.ax - .09, c.z - 1.02, .74 - c.y), .006, .0310, F1)
S.line(lambda c: c.z - 1.20 + .10 * sin(c.y * 9 + .9), lambda c: lo(c.ax - .06, c.y + .10, .20 - c.y), .008, .0215, YE, GLOW)
S.line(lambda c: c.y - .062, lambda c: lo(c.ax - .05, c.z - 1.08, 1.31 - c.z), .006, .0210, F1)
for k_ in (0, 1, 2):                                                      # the breast: three fine lines that follow the keel, the middle one lit
    S.line(lambda c, k_=k_: c.z - (1.235 - .085 * k_) - 1.05 * c.ax, lambda c: lo(-.47 - c.y - .55 * c.ax, .118 - .012 * k_ - c.ax), .011 if k_ == 1 else .007, .0315, YE if k_ == 1 else F1, GLOW if k_ == 1 else 'bone')
L_S.line(lambda c: c.y + .285 - .18 * (.80 - c.z), lambda c: lo(c.ax - .19, c.z - .52, .84 - c.z, .0 - c.y), .008, .0235, YE, GLOW)      # down the forearm
L_S.line(lambda c: c.y + .345, lambda c: lo(c.ax - .20, c.z - .205, .335 - c.z, .0 - c.y), .006, .0190, F1)
L_S.line(lambda c: (c.z - .72) * .8 + (c.y - .46) * .62, lambda c: lo(c.ax - .19, c.y - .32, .64 - c.y, c.z - .55), .008, .0235, YE, GLOW)      # and along the shank
L_S.line(lambda c: c.y - .705, lambda c: lo(c.ax - .20, c.z - .205, .420 - c.z), .006, .0190, F1)
S.line(lambda c: c.ax - .045, lambda c: lo(c.z - 1.36, c.y - .36, .68 - c.y), .007, .0415, YE, GLOW)                                        # two lights along the croup
S.line(lambda c: c.ax - .040, lambda c: lo(c.z - 1.34, c.y + .06, .25 - c.y), .006, .0355, F1)
for q, n_ in SIDES:
    hub(A(q * .262, -.375, 1.235), A(q, -.05, .10), .058, 'fa' + n_)
    hub(A(q * .272, .475, 1.115), A(q, .02, .10), .062, 'ha' + n_)
    hub(A(q * .238, .748, .505), A(q, 0, 0), .040, 'hb' + n_, 0)
    hub(A(q * .238, -.355, .405), A(q, 0, 0), .036, 'fb' + n_, 0)
    for i in range(3):                                                    # cooling slots behind the shoulder
        P = np.array([A(q * (.224 - .004 * i), -.105 + .040 * i, 1.255 - .055 * k) for k in np.linspace(0, 1, 6)])
        m.add(band(P, A(q, 0, .15), .013, F0, 'bone', .001), 'chest')
    rod_ = lambda a, b, r, c0, mt, bn: m.add(rod(np.array([A(*a) * A(q, 1, 1), A(*b) * A(q, 1, 1)]), r, 12, 2).paint(c0).use(mt), bn)
    rod_((.185, .800, .54), (.185, .735, .26), .0125, F2, 'metal', 'hc' + n_); rod_((.185, .770, .41), (.185, .735, .26), .0200, SV, 'metal', 'hc' + n_)      # the tendon is a piston
    for f_, p in PAW.items():
        for i in range(4):                                                # toes with their own caps, and claws of light
            x = (i - 1.5) * .040
            y = p[1] - .118 + .014 * abs(i - 1.5) * 1.5
            m.add(ball((.0235, .050, .032), 16, 10).move(q * (p[0] + x), y, .038).paint(W2).tint(W0, lambda v, n: smoothstep(-n[:, 2], -.1, .9)).use('bone'), f_ + 'c' + n_)
            m.add(tube([(q * (p[0] + x), y - .038, .040), (q * (p[0] + x), y - .066, .034), (q * (p[0] + x), y - .084, .010)], [.0115, .0090, .0025], 10, 3, sharp=180).paint(YE).tint(YP, lambda v, n: smoothstep(n[:, 2], 0, 1)).use(GLOW), f_ + 'c' + n_)

# ================================================================ the head of a lynx
hp = lambda x, y, z: HD + A(x, y, z)
parts = [E(hp(0, -.02, .035), (.128, .150, .120)), E(hp(0, -.085, .070), (.098, .095, .070)), T([hp(0, -.09, .085), hp(0, -.17, .045), hp(0, -.245, .000)], [.052, .043, .034], 18), E(hp(0, -.205, -.028), (.062, .076, .043)), E(hp(0, -.250, -.012), (.036, .030, .024)), E(hp(0, .06, .0), (.105, .10, .105))]
for q, _ in SIDES:
    parts += [E(hp(q * .080, -.070, -.018), (.056, .085, .062)), E(hp(q * .034, -.218, -.038), (.036, .050, .030)), T([hp(q * .022, -.150, .085), hp(q * .072, -.120, .098), hp(q * .118, -.050, .095)], [.024, .029, .020], 12)]
hg = fuse(parts, .0100, 4, 16000)
HS = Skin(hg, ['head'], 5)
hc = lambda f: (lambda c: f(Bag(x=c.x, ax=c.ax, q=c.q, y=c.y - HD[1], z=c.z - HD[2])))
HS.shell(lambda c: 1 + 0 * c.z, .0, lambda c: ramp([(0, '#161a22'), (1, '#39404d')], smoothstep(c.z, HD[2] - .06, HD[2] + .14)), None, mat='bone', relax=0, sink=0)      # a dark glass face
kh = dict(trim=RIM, trim_r=.0105, mat='bone', trim_mat='metal', relax=3, sink=.05)
eyez = lambda c: .052 + .34 * (c.ax - .055) + .10 * (c.y + .13)                 # the line of the eyes, rising outwards
HS.shell(hc(lambda c: lo(c.z - eyez(c) - .022 - .10 * np.maximum(c.ax - .06, 0), .115 - c.y, c.z - .01)), off(.013), white(1.95, 2.10), **kh)      # crown and brow
HS.shell(hc(lambda c: lo(.0255 + .040 * (c.y + .24) - c.ax, c.z - .004 - .25 * np.maximum(-.20 - c.y, 0), -.085 - c.y, c.y + .262)), off(.017), white(1.9, 2.05), **kh)     # bridge of the nose
HS.shell(hc(lambda c: lo(eyez(c) - .034 - c.z, c.ax - .036 - .10 * np.maximum(c.y + .20, 0), c.z + .078 + .10 * c.y, .055 - c.y, c.y + .235)), off(.013), white(1.84, 2.02), **kh)   # cheeks
HS.shell(hc(lambda c: lo(-.052 - c.z - .10 * (c.y + .2), -.10 - c.y, .06 - c.ax)), off(.010), white(1.84, 1.93), **kh)                              # chin
HS.dress(.012)
HT = BVHTree.FromPolygons([tuple(v) for v in hg.v], [tuple(f) for f in hg.f])


def on_head(x, z, l=.004):
    """The face seen from the front: point and normal at x, z from the middle of the head."""
    h, n, _, _ = HT.ray_cast(Vector(hp(x, -.6, z)), Vector((0, 1, 0)))
    n = np.array(n); n = n if n[1] < 0 else -n
    return np.array(h) + n * l, n


for q, n_ in SIDES:                                                        # narrow eyes, rising outwards, on bones of their own
    x0 = .066
    c0, _ = on_head(q * x0, .050)
    eb = bb('eye' + n_, c0, c0 + A(0, 0, .05), 'head')
    t = np.linspace(-1, 1, 15)
    for hw, ln, cc, l in ((.0165, .044, '#b8c800', .003), (.0125, .040, YE, .006), (.0060, .026, '#ffffff', .009)):
        k = hw * np.sqrt(np.maximum(1 - np.abs(t) ** 2.2, 0))
        pt = lambda x, dz: on_head(q * (x0 + ln * x), .050 + .40 * ln * x + dz, l)[0]
        dn, tp = np.array([pt(x, -y) for x, y in zip(t, k)]), np.array([pt(x, y * .45) for x, y in zip(t, k)])
        v = np.vstack([dn, (dn + tp) / 2 + A(0, -.002, 0), tp])
        g = Geo(v, [(r * 15 + i, r * 15 + i + 1, (r + 1) * 15 + i + 1, (r + 1) * 15 + i) for r in range(2) for i in range(14)], mat=GLOW, sharp=180).paint(cc)
        if g.normals()[:, 1].mean() > 0:
            g.f = [x[::-1] for x in g.f]
        m.add(g, eb)
    P = [on_head(q * (.022 + .014 * v), -.010 - .040 * v ** 1.5, .005) for v in np.linspace(0, 1, 7)]      # the dark line from the nose, as cats have it
    m.add(band(np.array([a for a, _ in P]), np.array([b for _, b in P]), .006, YE, GLOW, .010), 'head')
    for i in range(3):                                                    # whiskers: antennae of wire with a point of light
        o, no = on_head(q * (.040 + .004 * i), -.030 - .011 * i, .012)
        d = unit(A(q * 1.0, -.10 + .22 * i, .10 - .22 * i))
        P = np.array([o, o + d * .07 + A(0, .01, .0), o + d * .15 + A(0, .05, -.012)])
        m.add(tube(P, [.0024, .0019, .0010], 6, 4, sharp=180).paint(SV2).use('metal'), 'head')
        m.add(ball(.0038, 8, 6).move(*P[-1]).paint(YE).use(GLOW), 'head')
    for i in range(4):                                                    # the beard of a lynx: blades of shell at the jaw, each lined with light
        o = hp(q * (.112 - .004 * i), -.045 + .046 * i, .018 - .024 * i + .014 * i * (i > 1))
        d, nr = unit(A(q * (.38 - .05 * i), .52 + .12 * i, -.95 + .12 * i)), unit(A(q, -.30, .22))
        L = .165 - .012 * abs(i - 1)
        g = tone(petal(o, d, nr, L, .070, -10, bud(12, .75, .55, .40, .05), .013, -.24, 14, 24, .003), [(0, W1), (.5, W2), (1, W2)], W0, RIM, .10)
        g.sharp = 181
        m.add(g.use('bone'), 'head')
        k_ = np.linspace(.20, .84, 9)
        P = np.array([g.v[np.argmin(np.abs(g.t - x) + 3 * np.abs(g.u) + 9 * (~g.top))] for x in k_])
        for _ in range(2):
            P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
        m.add(band(P, nr, .0065, YE, GLOW, .0055), 'head')
    # the ear: a tall hollow shell, dark inside, with a tuft of light fibres
    o = hp(q * .078, .030, .100)
    d, nr = unit(A(q * .30, .16, 1)), unit(A(q * .42, -1, .10))
    g = tone(petal(o, d, nr, .300, .150, -6, bud(17, .82, .62, .34, .04), .015, .62, 20, 8, 0), [(0, W1), (.5, W2), (1, W2)], W1, RIM, .09)
    g.sharp = 181
    g.tint('#2b313c', g.top * smoothstep(np.abs(g.u), .86, .74) * smoothstep(g.t, .90, .78))
    m.add(g.use('bone'), 'ear' + n_)
    for sd_ in (-1, 1):
        k_ = np.linspace(.14, .74, 9)
        P = np.array([g.v[np.argmin(np.abs(g.t - x) + 2 * np.abs(g.u - sd_ * .42) + 9 * (~g.top))] for x in k_])
        for _ in range(3):
            P[1:-1] = (P[:-2] + P[2:] + 2 * P[1:-1]) / 4
        m.add(band(P, nr, .0060, YE, GLOW, .006), 'ear' + n_)
    tip = o + d * .290
    rnd = np.random.default_rng(3 + q)
    for i in range(9):
        a = 2 * pi * i / 9
        e = A(cos(a), sin(a), 0)
        L = .115 + .055 * rnd.random()
        P = np.array([tip - d * .030 + e * .003, tip + d * L * .35 + e * .010, tip + d * L * .75 + e * .016 + A(0, .02, 0), tip + d * L + e * .014 + A(0, .055, 0)])
        g = tube(P, [.0042, .0038, .0026, .0008], 5, 3, sharp=180)
        z = (g.v - tip) @ d / L
        m.add(g.paint(F1).tint(YE, smoothstep(z, .0, .45)).tint(YP, smoothstep(z, .75, 1)).use(GLOW), 'ear' + n_)
p, n = on_head(0, .118, .012); lens(p + n * .004, n + A(0, 0, .3), .0165)
m.add(ball((.020, .015, .013), 16, 10).move(*hp(0, -.283, -.004)).paint('#10131a').use('bone'), 'head')

# ---- throat: lames that lap downwards, like the plates of a fuselage
TK = spline(np.array([(0, -.50, 1.36), (0, -.62, 1.52), (0, -.72, 1.72), (0, -.78, 1.90)]), 10)
TR_ = np.interp(np.linspace(0, 1, len(TK)), [0, .33, .66, 1], [.190, .150, .122, .105])
for i in range(5):
    k = int(10 + 4.2 * i)
    c, d, r_ = TK[k], unit(TK[k + 1] - TK[k - 1]), TR_[k] + .016
    fr_ = unit(A(0, -1, 0) - d * -d[1])

    def lame(u, q, c=c, d=d, r_=r_, fr_=fr_):
        u, q = np.broadcast_arrays(np.asarray(u, float), np.asarray(q, float))
        a = u * (.92 - .10 * q)
        R = r_ * (1.0 + .10 * q)
        return c + np.multiply.outer(sin(a) * R, A(1, 0, 0)) + np.multiply.outer(cos(a) * R, fr_) + np.multiply.outer(.050 - .105 * q + .060 * np.abs(u) ** 2, d)
    SGN[lame] = 1
    N = np.cross(lame(1e-3, .5) - lame(-1e-3, .5), lame(0., .501) - lame(0., .499))
    SGN[lame] = 1 if N @ fr_ > 0 else -1
    g = cloth(lame, 20, 7, .014)
    g.col[:, :3] = ramp([(0, W0), (.5, W1), (1, W2)], np.clip(.35 + .55 * (1 - np.abs(g.u)) + .2 * g.q, 0, 1)); g.tint(F0, (~g.out) * .9)
    bn = ['neck1', 'neck2', 'chest'] if i < 2 else ['neck1', 'neck2', 'head']
    m.add(g.use('bone'), bones=bn, power=4)
    P, N = on_cloth(lame, np.linspace(-.92, .92, 16), np.full(16, .84), 0)
    m.add(band(P, N, .0060, YE if i % 2 == 0 else F1, GLOW if i % 2 == 0 else 'bone', .0088), bones=bn, power=4)

# ================================================================ the coil at his throat
CO, cd = A(0, -.575, 1.478), unit(A(0, -.50, .86))
x_ = A(1, 0, 0); y_ = np.cross(cd, x_)
bb('coil', CO, CO + cd * .2, 'neck1')
place = lambda g: m.add(g.aim(CO, cd, FRONT), 'coil')
place(ring(.196, .030, 44, 12, sharp=180).paint(F0).use('bone'))
t = np.linspace(0, 2 * pi, 44 * 9 + 1)[:-1]
R_, r_ = .196, .0355
a = t * 44
H_ = np.stack([(R_ + r_ * cos(a)) * cos(t), (R_ + r_ * cos(a)) * sin(t), r_ * sin(a)], 1)
place(cord(H_, H_ - np.stack([R_ * cos(t), R_ * sin(t), 0 * t], 1), .0078, 1, True, None, CU, 5).tint(CU3, lambda v, n: smoothstep(n[:, 2], 0, 1) * .6))
for i in range(6):                                                       # clamps of shell, with a light in each
    a = 2 * pi * i / 6 + pi / 2
    g = ring(.196, .046, 40, 14, sharp=180)
    k = np.arctan2(g.v[:, 1], g.v[:, 0])
    dlt = np.abs((k - a + pi) % (2 * pi) - pi)
    g.f = [f for f in g.f if dlt[list(f)].max() < .24]
    use = sorted({x for f in g.f for x in f}); ix = {x: j for j, x in enumerate(use)}
    g = Geo(g.v[use], [tuple(ix[x] for x in f) for f in g.f], None, 'bone', 180).solidify(.006)
    place(g.paint(W2).tint(W0, lambda v, n: smoothstep(-n[:, 2], 0, 1)).use('bone'))
    e = A(cos(a), sin(a), 0)
    lens(CO + (x_ * e[0] + y_ * -e[1] if False else np.array(ball(.001, 6, 4).move(*(e * .243)).aim(CO, cd, FRONT).v.mean(0)) - CO), np.array(ball(.001, 6, 4).move(*(e)).aim((0, 0, 0), cd, FRONT).v.mean(0)), .0125, 'coil')
for q, _ in SIDES:                                                       # cables from the coil up to the jaw
    for k in range(2):
        P = np.array([A(q * (.060 + .035 * k), -.700 + .012 * k, 1.440 + .02 * k), A(q * (.072 + .030 * k), -.800, 1.560), A(q * (.066 + .022 * k), -.850, 1.720), A(q * (.050 + .018 * k), -.835, 1.850)])
        m.add(tube(P, .0125 - .002 * k, 10, 5, sharp=180).paint(F1 if k else F2).use('bone'), bones=['neck1', 'neck2', 'head'], power=4)

# ================================================================ the mane: light fibres in rows, each a thread that glows towards its end
MC = {}
for nm, x in (('maL', .8), ('maM', 0.), ('maR', -.8)):
    pts = [A(x * .11, -.60, 1.72), A(x * .23, -.40, 1.67), A(x * .29, -.16, 1.56), A(x * .32, .08, 1.46)]
    MC[nm] = [bb(f'{nm}{i + 1}', pts[i], pts[i + 1], f'{nm}{i}' if i else 'neck1') for i in range(3)]
    m.soft.append(dict(bones=MC[nm], w=.40, amp=2.2, axis=(1, 0, 0) if x == 0 else (.7, 0, .7 * np.sign(x)), phase=x * 2, lag=.8, most=24))
NK = spline(np.array([(0, -.50, 1.42), (0, -.62, 1.56), (0, -.71, 1.72), (0, -.77, 1.90), (0, -.755, 2.00)]), 12)
NR = np.interp(np.linspace(0, 1, len(NK)), [0, .3, .6, .85, 1], [.175, .150, .130, .122, .095])
rnd = np.random.default_rng(11)


def fibre(o, d, L, r, nm, root, sag, ph, light):
    k = np.linspace(0, 1, 9)                                              # light has no facets: three sides are enough for a thread
    back = unit(A(d[0] * .42, 1, -.18))
    P = np.zeros((9, 3)); P[0] = o
    for i in range(1, 9):
        P[i] = P[i - 1] + unit(d * (1 - k[i]) ** 1.8 + back * (1 - (1 - k[i]) ** 1.8)) * L / 8
    P[:, 2] += -sag * k ** 1.8 * L + .018 * sin(k * 6 + ph) * k
    P[:, 0] += .016 * sin(k * 5 + ph * 1.7) * k
    g = tube(P, r * np.maximum((1 - k ** 2.4), .10) * (.7 + .3 * np.minimum(1, k * 5)), 3, 1, 'none', sharp=180)
    kk = np.clip(((g.v - o) @ unit(P[-1] - o)) / np.linalg.norm(P[-1] - o), 0, 1)
    g.col[:, :3] = ramp([(0, '#6b5a00'), (.18, '#e0b800'), (.45, '#ffe92a'), (.75, YE), (1, '#ffffe0')] if light else [(0, '#4a3d00'), (.22, '#b08f00'), (.6, '#f0d400'), (1, '#fff68a')], kk)
    f = np.clip(kk * 3.2 - .35, 0, 3)
    w1, w2, w3 = smoothstep(f, 0, .7), smoothstep(f, .8, 1.6), smoothstep(f, 1.8, 2.7)
    ch = MC[nm]
    return put(g.use(GLOW), {root: 1 - w1, ch[0]: w1 * (1 - w2), ch[1]: w1 * w2 * (1 - w3), ch[2]: w1 * w2 * w3})


def under(o, d, L, W, nm, root, sag, seed):
    """A soft lock of yellow fibre under the bright ones, so that the mane has a body."""
    k = np.linspace(0, 1, 9)
    back = unit(A(d[0] * .42, 1, -.18))
    P = np.zeros((9, 3)); P[0] = o
    for i in range(1, 9):
        P[i] = P[i - 1] + unit(d * (1 - k[i]) ** 1.8 + back * (1 - (1 - k[i]) ** 1.8)) * L / 8
    P[:, 2] += -sag * k ** 1.8 * L + .014 * sin(k * 5 + seed) * k
    g = lock(P, unit(d + A(0, 0, .15)), W, .030, ('#8a6c00', '#e6bd00', '#fff04a'), 4, 200 + seed, .30, .40, .7)
    kk = g.t
    g.tint(YE, smoothstep(kk, .62, 1.0) * .75)
    f = np.clip(kk * 3.2 - .35, 0, 3)
    w1, w2, w3 = smoothstep(f, 0, .7), smoothstep(f, .8, 1.6), smoothstep(f, 1.8, 2.7)
    ch = MC[nm]
    return put(g, {root: 1 - w1, ch[0]: w1 * (1 - w2), ch[1]: w1 * w2 * (1 - w3), ch[2]: w1 * w2 * w3})


for i in range(6):
    v = (i + .3) / 6
    j = int((1 - v * .96) * (len(NK) - 1))
    c, r_ = NK[j], NR[j] + .004
    root = 'head' if v < .16 else 'neck2' if v < .50 else 'neck1'
    for a in np.linspace(-1.7, 1.7, 7) + (.12 if i % 2 else -.12):
        nm = 'maM' if abs(a) < .5 else 'maL' if a > 0 else 'maR'
        n_ = unit(A(sin(a), cos(a) * .75, cos(a) * .66))
        under(c + n_ * r_, unit(n_ * .60 + A(0, .70, .06)), (.34 + .36 * v - .10 * abs(a) / 1.75), .135, nm, root, .16 + .18 * abs(sin(a)), i * 7 + int(a * 3))
for i in range(12):                                                      # rows from the crown to the withers
    v = i / 11
    j = int((1 - v * .96) * (len(NK) - 1))
    c, r_ = NK[j], NR[j] + .012
    root = 'head' if v < .16 else 'neck2' if v < .50 else 'neck1'
    for a in np.linspace(-1.80, 1.80, 13):
        a = a + rnd.uniform(-.07, .07)
        nm = 'maM' if abs(a) < .5 else 'maL' if a > 0 else 'maR'
        d = A(sin(a), cos(a) * .75, cos(a) * .66)
        n_ = unit(d)
        light = (i + int((a + 2) * 5)) % 3 != 0
        L = (.34 + .36 * v - .10 * abs(a) / 1.75) * rnd.uniform(.85, 1.15)
        fibre(c + n_ * r_, unit(n_ * .75 + A(0, .62, .10)), L, np.interp(rnd.random(), [0, 1], [.0050, .0080]), nm, root, .16 + .18 * abs(sin(a)), rnd.uniform(0, 6), light)

# ================================================================ the tail and its three conductors
P = spline(TA, 14); k = np.linspace(0, 1, len(P))
rad = lambda t: .052 - .026 * t
m.add(tube(P, rad(k) * .72, 14, 1, sharp=180).paint(F1).use('bone'), bones=['loin'] + TAIL, power=6)
NT = 15
for i in range(NT):
    j = int(1 + (len(P) - 5) * i / (NT - 1)); c, d = P[j], unit(P[min(j + 1, len(P) - 1)] - P[j - 1])
    r_ = rad(k[j]); h = .036
    g = lathe([(r_ * .70, -h * .9), (r_ * 1.02, -h), (r_ * 1.12, -h * .6), (r_ * 1.06, h * .7), (r_ * .92, h * .95), (r_ * .70, h * .8)], 22, 1, 180)
    m.add(g.aim(c, d).paint(W2).tint(W0, lambda v, n: smoothstep(-n[:, 2], -.2, .9)).use('bone'), bones=['loin'] + TAIL, power=10)
    if i % 3 == 1:
        t = np.linspace(0, 2 * pi, 22, endpoint=False)
        m.add(lathe([(r_ * 1.0, h * 1.02), (r_ * 1.05, h * 1.20), (r_ * 1.0, h * 1.38), (r_ * .9, h * 1.2)], 22, 1, 180).aim(c, d).paint(YE).use(GLOW), bones=['loin'] + TAIL, power=10)
TT, TD = P[-1], unit(P[-1] - P[-4])
bb('tip', TT, TT + TD * .3, 'tail5')
tp = lambda g: m.add(g.aim(TT, TD, FRONT), 'tip')
tp(lathe([(0, -.05), (.036, -.048), (.056, -.02), (.062, .015), (.050, .048), (.030, .062), (0, .066)], 30, 2, 180).paint(W2).tint(W0, lambda v, n: smoothstep(-(n @ TD), -.2, .9)).use('bone'))
tp(lathe([(.0625, .004), (.0665, .014), (.0625, .024)], 30, 1, 180).paint(YE).use(GLOW))
tp(ball((.026, .026, .026), 18, 12).move(0, 0, .105).paint(YP).use(GLOW))
CT = []
for i in range(3):
    a = 2 * pi * i / 3 + pi / 2
    e = A(cos(a), sin(a), 0)
    Q = np.array([e * .030 + UP * .035, e * .105 + UP * .075, e * .138 + UP * .185, e * .110 + UP * .300, e * .060 + UP * .385])
    g = sweep(spline(Q, 6), e, np.interp(np.linspace(0, 1, 25), [0, .25, .7, 1], [.017, .031, .025, .008]), np.interp(np.linspace(0, 1, 25), [0, .3, 1], [.013, .013, .005]), -.15, 14)
    g.col[:, :3] = ramp([(0, W1), (.5, W2), (1, W2)], g.t); g.tint(W0, (~g.top) * .8)
    g.p0 = g.v.copy()
    L_ = spline(Q, 6)[4:-3]
    tp(g.use('bone'))
    b = band(L_, e, .0085, YE, GLOW, .0125)
    tp(b)
    tp(tube([Q[-1] - UP * .012, Q[-1] + UP * .030, Q[-1] + UP * .062 - e * .012], [.0095, .0080, .0020], 10, 3, sharp=180).paint(YE).tint(YP, lambda v, n: n[:, 2] * .5 + .5).use(GLOW))
    for j in range(4):                                                    # insulators at the root of each
        q_ = spline(Q, 8)[3 + 2 * j]
        tp(ball((.0245, .0245, .0075), 14, 6).aim(q_, unit(spline(Q, 8)[4 + 2 * j] - q_)).paint(F0 if j % 2 else CU).use('metal'))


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
        for b, k in (('maL1', .55), ('maM1', .55), ('maR1', .55)):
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
    return live


def track(t):
    x = sorted(t)
    y = np.array([np.asarray(t[k], float) for k in x])
    if y.ndim == 1:
        return lambda f: float(pchip(x, y, float(f)))
    return lambda f: np.array([float(pchip(x, y[:, i], float(f))) for i in range(y.shape[1])])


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


# ================================================================ effects: nothing but light that jumps
def show(keys, bone, *k):
    """As in the kit, but a triple (x, y, z) means the figure's own axes for every effect that stands upright; the kit counts along the bone."""
    h, t, _ = m.bones[bone]
    if abs(unit(t - h)[2]) > .99:
        k = [(q[0], (q[1][0], q[1][2], q[1][1]), *q[2:]) if not np.isscalar(q[1]) else q for q in k]
    _show(keys, bone, *k)


def fxb(n, p, d=UP, L=.4, par='root'):
    p = np.asarray(p, float)
    return bb(n, p, p + unit(d) * L, par)


def jag(P0, P1, n, amp, seed, across=None, bow=None):
    """A lightning path from P0 to P1 in n even leaps, thrown to both sides in turn; bow = a curve added on the way."""
    rnd = np.random.default_rng(seed)
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    d = unit(P1 - P0)
    a = unit(np.asarray(across, float)) if across is not None else unit(np.cross(d, UP))
    b = np.cross(d, a)
    k = np.linspace(0, 1, n + 1)
    sg = np.where(np.arange(n + 1) % 2, 1, -1) * rnd.uniform(.55, 1.0, n + 1) * np.minimum(1, 6 * np.minimum(k, 1 - k))
    P = P0 + np.outer(k, P1 - P0) + np.outer(sg * amp, a) + np.outer(rnd.uniform(-.45, .45, n + 1) * amp * np.minimum(1, 6 * np.minimum(k, 1 - k)), b)
    return P if bow is None else P + np.outer(np.sin(pi * k), bow)


def bolt(P, w, nrm=(UP,), al=1.0, ends=(.25, .25)):
    """Lightning along a path of corners: a broad yellow sheet and a white one on it, mitred so that no corner tears; one for each normal."""
    P = np.asarray(P, float); n = len(P); k = np.linspace(0, 1, n)
    e = np.minimum(1, np.minimum(ends[0] + 5 * k, ends[1] + 5 * (1 - k)))
    out = None
    for N in nrm:
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
        S_ = np.cross(T, np.broadcast_to(np.asarray(N, float), P.shape)); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-12
        for ww, stops in ((w, ((-1, '#ffd800', 0), (0, '#ffff70', .95), (1, '#ffd800', 0))), (w * .34, ((-1, '#ffffe0', .7), (0, '#ffffff', 1), (1, '#ffffe0', .7)))):
            v = np.vstack([P + S_ * (ww * u * e)[:, None] + np.asarray(N, float) * (.004 if ww < w else 0) for u, _, _ in stops])
            col = np.vstack([np.tile([*rgb(cc), a * al], (n, 1)) for _, cc, a in stops])
            g = Geo(v, [(q * n + i, q * n + i + 1, (q + 1) * n + i + 1, (q + 1) * n + i) for q in range(len(stops) - 1) for i in range(n - 1)], col, mat='fx', sharp=180)
            out = g if out is None else out + g
    return out


fork = lambda P, i, d, L, w, seed, nrm: bolt(jag(P[i], P[i] + unit(d) * L, 5, L * .10, seed), w, nrm, .9, (.6, .05))
WAY = [A(0, -.45, .95), A(1.05, -1.10, .75), A(-.95, -1.85, 1.05), A(.10, -2.30, 1.10)]      # he runs as a streak: three legs of a zigzag
LEGS = []
for i in range(3):
    a, b = WAY[i], WAY[i + 1]
    n = fxb(f'fx_run{i}', a, b - a, .8)
    P = jag(a, b, 9, .11, 20 + i, UP)
    g = bolt(P, .20, (UP, unit(np.cross(b - a, UP))))
    g = g + bolt(jag(a + A(0, .08, -.28), b + A(0, .05, -.24), 8, .08, 30 + i, UP), .085, (UP, unit(np.cross(b - a, UP))), .9) + bolt(jag(a + A(0, .06, .30), b + A(0, .04, .26), 8, .09, 40 + i, UP), .075, (UP, unit(np.cross(b - a, UP))), .85)
    for j, s_ in ((3, 1), (6, -1)):
        g = g + fork(P, j, unit(b - a) * .8 + UP * .7 * s_ + A(0, .3, 0), .42, .07, 50 + i * 3 + j, (UP, unit(np.cross(b - a, UP))))
    m.add(g, n)
    LEGS.append(n)
HB = A(0, -2.05, .95)
fxb('fx_back', HB, A(0, 1, 0), .8)                                        # and home again in one leap
m.add(bolt(jag(HB, A(0, .10, .95), 12, .13, 61, UP), .18, (UP, A(1, 0, 0))) + bolt(jag(HB - UP * .3, A(0, .10, .68), 10, .09, 62, UP), .08, (UP, A(1, 0, 0)), .9), 'fx_back')
TG = A(0, -3.15, 1.12)
CLAW = []
for i, (a0, a1) in enumerate((((-.72, .78), (.62, -.70)), ((.74, .74), (-.60, -.74)), ((0, 1.02), (0, -.86)))):       # three strokes, each of four claws of lightning
    n = fxb(f'fx_claw{i}', TG)
    p0, p1 = TG + A(a0[0], .10, a0[1]), TG + A(a1[0], .22, a1[1])
    d = unit(p1 - p0); sd = np.cross(d, A(0, 1, 0))
    g = None
    for j in range(4):
        o = sd * (j - 1.5) * (.20 if i < 2 else .26)
        k_ = 1 - .16 * abs(j - 1.5)
        P = jag(p0 + o + d * .10 * abs(j - 1.5), p1 + o * .75 - d * .16 * abs(j - 1.5), 11, .042, 70 + 9 * i + j, sd, A(0, -.42, 0) + sd * .16)
        h_ = bolt(P, (.125 if i < 2 else .15) * k_, (A(0, -1, 0),), 1.0, (.06, .06))
        g = h_ if g is None else g + h_
    m.add(g, n)
    CLAW.append(n)
fxb('fx_star', TG); m.add(star(1.45, 8, .09, '#ffffff', '#fff21a').aim(TG + A(0, .05, 0), (0, 1, .35), UP), 'fx_star')


def spark_ring(R, w, amp, n, seed, z=0.0, al=1.0):
    """A ring of current, level with the ground."""
    rnd = np.random.default_rng(seed)
    a = np.linspace(0, 2 * pi, n + 1)
    rr = R + np.where(np.arange(n + 1) % 2, 1, -1) * amp * rnd.uniform(.5, 1, n + 1); rr[-1] = rr[0]
    P = np.stack([rr * cos(a), rr * sin(a), np.full(n + 1, z)], 1)
    return bolt(P, w, (UP,), al, (1, 1))


for i in range(2):
    n = fxb(f'fx_ring{i}', A(0, 0, .03))
    m.add(spark_ring(1.0, .085, .035, 48, 5 + i, .03 + .01 * i) + disc_ring(.93, .20, 48, '#fff21a', '#ffd800', .26, 0, .025), n)
APEX = A(0, .86, 2.58)                                                    # the cage hangs from his own tail
CAGE = []
for i in range(3):
    n = fxb(f'fx_cage{i}', A(0, .05, 0), UP, 1.0)
    g = None
    for j in range(4):
        a = 2 * pi * (j * 3 + i) / 12 + .26
        e = A(sin(a), -cos(a), 0)
        k = np.linspace(0, 1, 17)
        rnd = np.random.default_rng(90 + i * 7 + j)
        base = np.outer(1 - k ** 2.6, e * A(1.28, 1.45, 0)) * 1.0 + np.outer(k ** 2.6, APEX * [1, 1, 0]) + np.outer(k ** .92, UP * APEX[2]) + np.outer(.10 * sin(pi * k), e)
        sd = np.cross(e, UP)
        P = base + np.outer(np.where(np.arange(17) % 2, 1, -1) * rnd.uniform(.5, 1, 17) * .055 * np.minimum(1, 6 * (1 - k)), sd)
        h_ = bolt(P, .085, (e,), 1.0, (1, .5))
        g = h_ if g is None else g + h_
    m.add(g, n)
    CAGE.append(n)
fxb('fx_belt', A(0, .05, 0), UP, 1.0)
for R, z in ((1.40, .85), (1.27, 1.55)):
    P = spark_ring(1.0, .075, .030, 44, int(z * 10)); P.v[:, 0] *= R; P.v[:, 1] = P.v[:, 1] * R * 1.10 + .10; P.v[:, 2] = z
    k = np.linspace(0, 2 * pi, 45)
    rr = R + np.where(np.arange(45) % 2, 1, -1) * .035; rr[-1] = rr[0]
    Q = np.stack([rr * cos(k), rr * 1.10 * sin(k) + .10, np.full(45, z) + np.where(np.arange(45) % 2, 1, -1) * .02], 1); Q[-1] = Q[0]
    m.add(bolt(Q, .070, (UP, ), .95, (1, 1)) + bolt(Q, .070, (np.stack([cos(k), sin(k), 0 * k], 1),), .95, (1, 1)), 'fx_belt')
SKY = TT + TD * .35
fxb('fx_sky', SKY, UP, 1.0)
P = jag(SKY, SKY + A(.25, .1, 3.6), 14, .16, 77, A(1, 0, 0))
m.add(bolt(P, .22, (A(0, -1, 0), A(1, 0, 0))) + fork(P, 5, A(.8, 0, .6), .8, .09, 78, (A(0, -1, 0),)) + fork(P, 8, A(-.9, 0, .5), .9, .09, 79, (A(0, -1, 0),)), 'fx_sky')
fxb('fx_hit', SKY); m.add(star(.75, 8, .10, '#ffffff', '#fff21a').aim(SKY, (0, -1, 0), UP) + star(.75, 8, .10, '#ffffff', '#fff21a').aim(SKY, (1, 0, 0), UP), 'fx_hit')
SPK = []
for i in range(2):                                                       # the spark that lives between the conductors
    n = fxb(f'fx_spark{i}', TT + TD * .10, TD, .3, 'tip')
    g = None
    R0 = Geo(np.array([[.126 * cos(2 * pi * j / 3 + pi / 2), .126 * sin(2 * pi * j / 3 + pi / 2), .20 + .09 * i] for j in range(3)] + [[0, 0, .105]]), []).aim(TT, TD, FRONT).v
    for j in range(3):
        for a_, b_ in ((R0[3], R0[j]), (R0[j], R0[(j + 1) % 3])):
            h_ = bolt(jag(a_, b_, 7, .022, 100 + 10 * i + j, TD), .022, (A(0, -1, 0), A(1, 0, 0)), 1, (.5, .5))
            g = h_ if g is None else g + h_
    m.add(g, n)
    SPK.append(n)

# ================================================================ moves
def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), jaw=0, ear=0, tail=(0, 0, 0), run=None):
    """One moment of the whole cat: turns in degrees on top of the way he stands. ear > 0 lays the ears back; run moves him over the ground."""
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck1': neck, 'neck2': neck2 or tuple(.5 * x for x in neck), 'head': head, 'jaw': (jaw, 0, 0)}
    if run is not None:
        k['cat'] = dict(loc=(0, run, 0))
    for q, n_ in SIDES:
        k['ear' + n_] = (-ear, 0, 0)
    for i, b in enumerate(TAIL):
        k[b] = tuple(x * (1 + .10 * i) for x in tail)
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


def crackle(K, *spans):
    """The spark between the conductors: on in the given spans, jumping from one shape to the other."""
    for a, b in spans:
        for i, n in enumerate(SPK):
            keys = [(f, (.9 + .25 * ((f // 3 + i) % 2)) if (f // 3 + i) % 2 else .02) for f in range(a, b + 1, 3)]
            show(K, n, *((f, v, (0, 0, 0)) for f, v in keys))
    return K


STILL = ps()
IDLE = 96
K = merge({0: STILL, 24: ps(chest=(-1.5, 0, 0), at=(0, 0, .007), neck=(-1, 0, 5), head=(1, 0, 8), tail=(0, 4, 0)), 48: ps(at=(0, 0, .012), chest=(-2.2, 0, 0), neck=(-2, 0, 8), head=(3, 0, 12), tail=(3, -2, 0)),
           74: ps(at=(0, 0, .004), chest=(-.5, 0, 0), neck=(1, 0, -5), head=(0, 0, -9), tail=(-2, -5, 0)), IDLE: STILL}, lids({}, (0, 1), (30, 1), (33, .08), (37, 1), (80, 1), (83, .08), (87, 1), (IDLE, 1)),
          {0: {'coil': (0, 0, 0)}, IDLE: {'coil': (0, 0, 0)}})
for f, (l, r_) in {0: (0, 0), 14: (0, 0), 17: (16, 0), 21: (-4, 2), 25: (0, 0), 56: (0, 0), 59: (0, 18), 62: (3, -3), 66: (0, 0), IDLE: (0, 0)}.items():
    K.setdefault(f, {}).update({'ear.L': (-l, 0, -l), 'ear.R': (-r_, 0, r_)})
crackle(K, (9, 18), (42, 54), (72, 78))
move('idle', IDLE, K, loop=True, step=3)

ATT, HIT = 76, 37
RUN = -1.72
gone = lambda *ks: {f: {'cat': dict(scale=v)} for f, v in ks}
ST = {}
for l in FOOT:
    q = 1 if l[-1] == 'L' else -1
    if l[0] == 'f':
        first = q < 0                                                     # the right paw strikes first
        t = {0: (0, 0, 0, 0), 13: (0, 0, 0, 0), 15: (0, 0, .3, 0), 22: (0, RUN - .2, 1.3, -30), 25: (q * .10, RUN - .22, 1.72, -40)}
        if first:
            t.update({28: (-q * .32, RUN - .72, .92, -78), 31: (q * .02, RUN - .30, 1.30, -40), 34: (q * .02, RUN - .24, 1.86, -30)})
        else:
            t.update({28: (q * .12, RUN - .20, 1.70, -40), 32: (-q * .32, RUN - .72, .92, -78), 34: (q * .02, RUN - .26, 1.80, -30)})
        t.update({HIT: (-q * .02, RUN - .74, .80, -70), HIT + 4: (0, RUN - .42, .0, 0), 52: (0, RUN - .42, 0, 0), 54: (0, RUN - .2, .2, 0), 60: (0, 0, .2, 0), 62: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})
    else:
        t = {0: (0, 0, 0, 0), 13: (0, 0, 0, 0), 15: (0, 0, .2, 0), 22: (0, RUN + .10, 0, 0), 52: (0, RUN + .10, 0, 0), 54: (0, RUN, .2, 0), 60: (0, 0, .1, 0), 62: (0, 0, 0, 0), ATT: (0, 0, 0, 0)}
    ST[l] = track(t)
REARED = dict(chest=(-6, 0, 0), loin=(24, 0, 0), run=RUN)
K = merge({0: ps(run=0), 7: ps(body=(5, 0, 0), at=(0, .14, -.27), chest=(3, 0, 0), loin=(-6, 0, 0), neck=(18, 0, 0), head=(-20, 0, 0), ear=30, tail=(14, 0, 0), run=0), 12: ps(body=(6, 0, 0), at=(0, .18, -.31), chest=(3, 0, 0), loin=(-7, 0, 0), neck=(22, 0, 0), head=(-24, 0, 0), ear=38, tail=(18, 0, 0), run=0),
           15: ps(at=(0, 0, -.2), run=0), 22: ps(body=(-34, 0, 0), at=(0, 0, .02), neck=(10, 0, 0), head=(14, 0, 0), jaw=16, ear=30, tail=(9, 0, 0), **REARED),
           25: ps(body=(-40, 0, 6), at=(0, .02, .06), neck=(12, 0, 0), head=(16, 0, 0), jaw=22, ear=30, tail=(9, 0, 0), **REARED), 28: ps(body=(-32, 0, 14), at=(0, -.08, .02), neck=(14, 0, -4), head=(10, 0, -8), jaw=22, ear=34, tail=(8, 0, -9), **REARED),
           32: ps(body=(-34, 0, -14), at=(0, -.08, .03), neck=(14, 0, 4), head=(10, 0, 8), jaw=22, ear=34, tail=(8, 0, 9), **REARED), 34: ps(body=(-44, 0, 0), at=(0, .02, .08), neck=(8, 0, 0), head=(18, 0, 0), jaw=26, ear=34, tail=(10, 0, 0), **REARED),
           HIT: ps(body=(-14, 0, 0), at=(0, -.12, -.10), chest=(-2, 0, 0), loin=(10, 0, 0), neck=(12, 0, 0), head=(2, 0, 0), jaw=30, ear=38, tail=(8, 0, 0), run=RUN), HIT + 5: ps(body=(7, 0, 0), at=(0, -.08, -.24), chest=(3, 0, 0), loin=(-5, 0, 0), neck=(8, 0, 0), head=(-12, 0, 0), jaw=20, ear=30, tail=(16, 0, 0), run=RUN),
           50: ps(body=(5, 0, 0), at=(0, 0, -.20), neck=(8, 0, 0), head=(-10, 0, 0), jaw=4, ear=20, tail=(10, 0, 0), run=RUN), 54: ps(at=(0, 0, -.1), run=RUN), 59: ps(body=(4, 0, 0), at=(0, 0, -.22), neck=(10, 0, 0), head=(-10, 0, 0), ear=20, tail=(7, 0, 0), run=0), 66: ps(at=(0, 0, .02), neck=(-5, 0, 0), head=(2, 0, 0), tail=(6, 0, 0), run=0), ATT: ps(run=0)},
          gone((0, 1), (12, 1), (14, .00002), (21, .00002), (24, 1.02), (26, 1), (52, 1), (54, .00002), (58, .00002), (61, 1.02), (63, 1), (ATT, 1)), lids({}, (0, 1), (10, 1.2), (HIT, 1.4), (50, 1.1), (ATT, 1)))
for i, n in enumerate(LEGS):
    t0 = 12 + 3 * i
    show(K, n, (t0, (.6, .08, .6)), (t0 + 2, (1.1, .75, 1.1)), (t0 + 3, (1.2, 1, 1.2)), (t0 + 6, (.85, 1, .85)), (t0 + 9, (.12, 1, .12)))
show(K, 'fx_ring0', (6, .25, (0, -.05, 0)), (11, 1.25, (0, -.05, 0)), (13, 1.4, (0, -.05, 0)), (16, .02, (0, -.05, 0)))
for i, n in enumerate(CLAW):
    t0 = (27, 31, HIT - 1)[i]
    big = 1.18 if i == 2 else 1
    show(K, n, (t0, (.55 * big, .5, .45 * big), (0, .30, .16)), (t0 + 2, big, (0, 0, 0)), (t0 + 6, 1.05 * big, (0, -.12, -.03)), (t0 + (10 if i == 2 else 7), (big, .1, big), (0, -.2, -.05)))
show(K, 'fx_star', (HIT, .2), (HIT + 3, 1.15), (HIT + 10, .02))
show(K, 'fx_ring1', (HIT + 1, .2, (0, TG[1], 0)), (HIT + 8, 1.45, (0, TG[1], 0)), (HIT + 14, 1.9, (0, TG[1], 0)), (HIT + 17, .02, (0, TG[1], 0)))
show(K, 'fx_back', (52, (.6, .08, .6)), (55, (1.15, .85, 1.15)), (57, (1.1, 1, 1.1)), (60, (.7, 1, .7)), (63, (.08, 1, .08)))
crackle(K, (3, 9), (39, 48), (64, 70))
move('attack', ATT, K, stride(ST), step=1, hit=HIT)

DEF, GA, GB = 68, 14, 48
HIGH = ps(body=(-2, 0, 0), at=(0, 0, .015), chest=(-4, 0, 0), neck=(-6, 0, 0), head=(4, 0, 0), ear=-4, tail=(6, 0, 0))
HELD = ps(body=(-1, 0, 0), at=(0, .06, -.03), chest=(-2, 0, 0), neck=(-2, 0, 0), head=(-1, 0, 0), ear=16, tail=(5, 0, 0))
K = merge({0: STILL, 7: ps(at=(0, .02, -.06), neck=(5, 0, 0), head=(-3, 0, 0), tail=(-4, 0, 0)), 13: HIGH, 27: HIGH, 30: HELD, 37: HIGH, GB: HIGH, DEF: STILL}, lids({}, (0, 1), (12, 1.25), (GB, 1.1), (DEF, 1)))
for i, n in enumerate(CAGE):
    y_ = lambda d: (0, 0, d + 9 * i)
    show(K, n, (GA - 6 + i, (1, 1, .04), (0, 0, 0), y_(0)), (GA + i, (1.02, 1.02, 1.03), (0, 0, 0), y_(10)), *[(f, 1.0 + .035 * ((f // 3 + i) % 3 - 1), (0, 0, 0), y_(10 + (f - GA) * .9)) for f in range(GA + 4 + i, GB - 1, 4) if abs(f - 31) > 3], (30, 1.0, (0, 0, 0), y_(26)), (32, 1.10, (0, 0, 0), y_(28)), (GB + 1, 1.0, (0, 0, 0), y_(42)), (GB + 7, (1, 1, .03), (0, 0, 0), y_(46)))
show(K, 'fx_belt', (GA - 1, (.5, .5, .8)), (GA + 5, 1.0, (0, 0, 0), (0, 0, 0)), (28, .98, (0, 0, 0), (0, 0, 30)), (32, 1.14, (0, 0, 0), (0, 0, 40)), (37, 1.0, (0, 0, 0), (0, 0, 50)), (GB, 1.0, (0, 0, 0), (0, 0, 74)), (GB + 6, (.3, .3, .9), (0, 0, 0), (0, 0, 84)))
show(K, 'fx_ring0', (GA - 5, .2), (GA + 3, 1.42), (GB, 1.42), (GB + 6, .02))
show(K, 'fx_ring1', (30, .6, (0, -.2, 0)), (37, 1.8, (0, -.2, 0)), (42, 2.1, (0, -.2, 0)), (45, .02, (0, -.2, 0)))
crackle(K, (9, 51))
move('defend', DEF, K, guard=(GA, GB))

# ---- summon: a machine without current lies on the ground; lightning finds the conductors, the mane lights up, he stands
SUM = 64
LIE = {'f.L': (.02, -.30, 0, 0), 'f.R': (-.02, -.40, 0, 0), 'h.L': (.06, -.18, 0, 0), 'h.R': (-.06, -.12, 0, 0)}
UPS = {l: track({0: v, 22 + 2 * i: v, 26 + 2 * i: tuple(x * .5 for x in v[:2]) + (.10, 16), 31 + 2 * i: (0, 0, 0, 0), SUM: (0, 0, 0, 0)}) for i, (l, v) in enumerate(LIE.items())}
OFF = ps(body=(3, 0, 0), at=(0, .02, -.62), chest=(2, 0, 0), neck=(30, 0, 8), neck2=(14, 0, 5), head=(12, 0, 3), ear=34, tail=(0, 0, 0))
PROUD = ps(body=(-3, 0, 0), at=(0, 0, .03), chest=(-6, 0, 0), neck=(-12, 0, 0), neck2=(-6, 0, 0), head=(4, 0, 0), jaw=14, ear=-6, tail=(-8, 0, 0))
K = merge({0: OFF, 13: OFF, 16: ps(body=(1, 0, 0), at=(0, .02, -.58), neck=(6, 0, 0), head=(-14, 0, 0), ear=-10, tail=(-6, 0, 0)), 22: ps(body=(2, 0, 0), at=(0, .02, -.58), neck=(12, 0, 0), head=(-8, 0, 0), ear=4, tail=(4, 0, 0)), 34: ps(body=(-2, 0, 0), at=(0, 0, -.03), neck=(4, 0, 0), head=(0, 0, 0)), 41: PROUD, 49: PROUD, SUM: STILL},
          lids({}, (0, .04), (14, .04), (17, 1.6), (26, 1), (SUM, 1)))
for f, v in ((0, .12), (15, .12), (21, 1.12), (27, .97), (33, 1), (SUM, 1)):
    for b in ('maL1', 'maM1', 'maR1'):
        K.setdefault(f, {})[b] = dict(scale=(v, v, v))
at_ = A(0, .10, -.74)
show(K, 'fx_sky', (11, (.5, .5, .15), tuple(at_ + A(0, 0, 1.5))), (13, (1.2, 1.2, 1.0), tuple(at_)), (16, (.9, .9, 1.0), tuple(at_)), (18, (1.25, 1.25, 1.0), tuple(at_)), (21, (.08, .08, 1.0), tuple(at_)))
show(K, 'fx_hit', (12, .3, tuple(at_)), (15, 1.2, tuple(at_)), (22, .02, tuple(at_)))
show(K, 'fx_ring0', (14, .2, (0, .1, 0)), (21, 1.5, (0, .1, 0)), (28, 1.9, (0, .1, 0)), (31, .02, (0, .1, 0)))
show(K, 'fx_ring1', (39, .3), (46, 1.6), (52, 1.95), (55, .02))
crackle(K, (15, 51))
move('summon', SUM, K, stride(UPS))


def card():
    """He has stopped for a moment, one paw lifted, and looks at whoever stands in his way."""
    p = ps(body=(-3, 0, 0), at=(0, .01, .01), chest=(-3, 0, 5), neck=(2, 0, 12), neck2=(5, 0, 8), head=(15, 0, 13), jaw=0, ear=-3, tail=(2, 10, 0))
    K = merge({0: p, 4: dict(p), 8: p})
    for nm, a_ in (('maL', 10), ('maM', 8), ('maR', 6)):
        for i in range(3):
            K[4][f'{nm}{i + 1}'] = (-6 - 2 * i, 0, -a_)
    for f in (0, 4, 8):
        K[f]['fx_ring0'] = dict(scale=1.10, loc=(0, .10, 0))
        K[f]['fx_spark0'] = dict(scale=1.1); K[f]['fx_spark1'] = dict(scale=1.1)
    move('card', 8, K, stride({'f.R': lambda f: A(-.02, -.20, .34, 34)}), soft=[])


m.card_pose = card

if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=36, pitch=-1, zoom=1.16, shift=(-.02, 0)), soft=1, ao_tint='#5a6480', ao=0 if '--draft' in sys.argv else .5)
