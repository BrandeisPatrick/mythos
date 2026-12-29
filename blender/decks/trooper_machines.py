"""The machine park of the deck Trooper: hard armour, tracks, wheels, light and dust for things without a face. Drawn from bastigon.py, which the owner called cool.

    from decks.trooper_machines import *
    m = Machine('slug', 'Name', num='47', tall=3.4, role=.., level=.., atk=.., defense=.., range=.., lore=..)
    m.tracks(x, width, (front y, rear y), height, side=...)     # links, wheels that turn, a skirt with the number
    m.add(slab([...]).use('stone').brush(armour(...)), 'hull')
    K = {}; T(K, 'turret', {0: (0, 0, 0), 20: (0, 0, 30)}); m.move('attack', 72, K, way={0: 0, 20: 1.}, hit=33)
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *
from forge import _stitch
from human import spline as _sp
import decks.trooper as shop

GUN, GUN_D, GUN_L = '#48525b', '#272d34', '#7d8992'                          # gunmetal
GRN, GRN_D, GRN_L = '#33413a', '#1f2925', '#53645a'                          # dark green
IVO, IVO_D = '#e9e2ce', '#b3aa90'
AMB = '#ffb52e'


# ---------------------------------------------------------------- hard shapes with clean chamfers

def slab(st, cut=.10, bev=.022, fine=0):
    """A long armoured body along Y: st = [(y, half width low, half width high, z low, z high)], eight-sided, its edges broken once.
    fine=1 or 2 splits large flat sides, so that the rounding of the card picture does not bend what is painted on them."""
    rows = []
    for y, a, b, z0, z1 in st:
        h = z1 - z0; c = min(cut, .42 * h, .42 * min(a, b))
        rows.append(np.array([(-a + c, y, z0), (a - c, y, z0), (a, y, z0 + c), (b, y, z1 - c), (b - c, y, z1), (-b + c, y, z1), (-b, y, z1 - c), (-a, y, z0 + c)]))
    g = _stitch(rows, True, 30)
    g = g.bevel(bev, 2, 24) if bev else g
    return g.subdiv(fine, simple=True) if fine else g


def hoop(prof, seg=48, sharp=40):
    """A turned ring that is open in the middle: prof = [(radius, z)], closed by itself."""
    g = lathe(list(prof) + [prof[0]], seg, 1, sharp); g.f = [f for f in g.f if len(f) == 4 and max(f) < seg * (len(prof) + 1) and len({i // seg for i in f}) > 1]
    return g


def wheel(r, w, seg=26):
    return lathe([(0, -w / 2), (r * .30, -w / 2 - .02), (r * .36, -w / 2 + .03), (r * .74, -w / 2 + .03), (r * .80, -w / 2 - .01), (r, -w / 2 + .02), (r, w / 2 - .02), (r * .80, w / 2 + .01), (r * .74, w / 2 - .03), (r * .36, w / 2 - .03), (r * .30, w / 2 + .02), (0, w / 2)], seg, 1, 35).rot(y=90)


def metal(t, c=(GUN_D, GUN, GUN_L), low=.35):
    """Worn paint on steel: light above, dark and dusty below."""
    t.paint(t.ramp(np.clip(t.n[:, 2] * .55 + .45, 0, 1), [(0, c[0]), (.5, c[1]), (1, c[2])]))
    t.shade(.45, smoothstep(t.hollow, .25, .85), '#23242a')
    t.shade(low, 1 - smoothstep(t.wz / shop.TALL[0], .05, .75), '#2a2c28')
    return t


def cut(t, m_, d=.007):
    t.shade(.68, m_, '#14171a').raise_(-d, m_)


def bolts(t, S, pts, r=.017):
    for x, y in pts:
        a = S.disc(x, y, r * 1.6); t.shade(.4, a, '#14171a')
        a = S.disc(x, y, r); t.light(.35, a).raise_(.006, a)


def worn(t, d, seed=0, w=1.):
    """Bare steel along an edge at distance d (metres)."""
    n = .6 * t.noise(.14, seed, 2) + .4 * t.noise(.05, seed + 3, 1)
    t.paint('#a9b0b0', t.soft(.012 + .016 * n * w - d) * .9)



def armour(ivory=None, cuts=None, more=None, c=None, dirt=0., low=.35, edge=None):
    """The coat of every plate: dark green (or c), an ivory field (mask), cuts (masks), dirt up to a height, bare steel along an edge."""
    def fn(t):
        metal(t, c or (GRN_D, GRN, GRN_L), low)
        if ivory is not None:
            iv = np.clip(ivory(t), 0, 1); t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.7, IVO), (1, '#f6f1e2')]), iv)
        for k in (cuts(t) if cuts else ()):
            cut(t, k)
        if more:
            more(t)
        if edge is not None:
            worn(t, edge(t), 5, 1.5)
        if dirt:
            t.paint('#7b6a4c', .6 * (1 - smoothstep(t.wz + .10 * t.noise(.3, 8, 2, 'w'), dirt * .45, dirt)))
    return fn


GREY = (GUN_D, GUN, GUN_L)
flank_ = lambda t, q, at, size=1., deep=.6: Stencil(t, at, (0, q, 0), (0, 0, 1), size, 'w', deep)          # on a side wall, seen from there
above = lambda t, at, size=1., deep=.4: Stencil(t, at, (-1, 0, 0), (0, -1, 0), size, 'w', deep)           # on a deck, read by the player behind
stern = lambda t, at, size=1., deep=.6: Stencil(t, at, (-1, 0, 0), (0, 0, 1), size, 'w', deep)
nose_ = lambda t, at, size=1., deep=.6: Stencil(t, at, (1, 0, 0), (0, 0, 1), size, 'w', deep)


def turned(g):
    """Faces outwards after a part was laid on its side."""
    vol = sum(np.dot(g.v[f[0]], np.cross(g.v[f[j]], g.v[f[j + 1]])) for f in g.f for j in range(1, len(f) - 1))
    if vol < 0:
        g.f = [f[::-1] for f in g.f]
    return g


def panel(ol, thick=.07, bev=.018, cell=.26):
    """A flat plate like extrude(), but a clean net of squares, so that the card picture does not break it.
    ol = [(x, z)]: every upright line may cross the outline only twice."""
    o = np.array(ol, float); xs = np.unique(np.round(o[:, 0], 4)); xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > .012]

    def span(x):
        x = min(max(x, o[:, 0].min() + 1e-6), o[:, 0].max() - 1e-6)
        z = [a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(o, np.roll(o, -1, 0)) if abs(a[0] - b[0]) > 1e-9 and min(a[0], b[0]) <= x <= max(a[0], b[0])]
        return min(z), max(z)
    for e, n in ((0, 1), (-1, -2)):                                         # a pointed end is cut blunt
        lo, hi = span(xs[e])
        if hi - lo < .03:
            xs[e] += .15 * (xs[n] - xs[e])
    X = np.concatenate([np.linspace(a, b, max(1, int(np.ceil((b - a) / cell))), endpoint=False) for a, b in zip(xs[:-1], xs[1:])] + [[xs[-1]]])
    S = [span(x) for x in X]; nz = max(2, int(np.ceil(max(b - a for a, b in S) / cell))); nx = len(X); T_ = np.linspace(0, 1, nz + 1)
    V = [(x, y, a + (b - a) * u) for y in (-thick / 2, thick / 2) for x, (a, b) in zip(X, S) for u in T_]
    I = lambda s_, i, j: s_ * nx * (nz + 1) + i * (nz + 1) + j
    F = [(I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)) for i in range(nx - 1) for j in range(nz)]
    F += [(I(1, i, j), I(1, i, j + 1), I(1, i + 1, j + 1), I(1, i + 1, j)) for i in range(nx - 1) for j in range(nz)]
    F += [f for i in range(nx - 1) for f in ((I(0, i, 0), I(1, i, 0), I(1, i + 1, 0), I(0, i + 1, 0)), (I(0, i, nz), I(0, i + 1, nz), I(1, i + 1, nz), I(1, i, nz)))]
    F += [f for j in range(nz) for f in ((I(0, 0, j), I(0, 0, j + 1), I(1, 0, j + 1), I(1, 0, j)), (I(0, nx - 1, j), I(1, nx - 1, j), I(1, nx - 1, j + 1), I(0, nx - 1, j + 1)))]
    return Geo(V, F, sharp=30).bevel(bev, 1, 40)


def side_plate(ol, x, thick=.07, bev=.018):
    """A flat plate drawn as (y, z), standing at x. Its painter sees t.x = y, t.z = z."""
    g = panel(ol, thick, bev); g.p0 = g.v.copy(); v = g.v
    g.v = np.stack([x + v[:, 1], v[:, 0], v[:, 2]], 1)
    return turned(g)


def pipe(P, r, seg=14, res=4, **kw):
    return tube(P, r, seg, res, **kw)


def T(K, bone, tr):
    """Keys of one part: {frame: (rx, ry, rz[, x, y, z])} on top of its rest."""
    for f, v in tr.items():
        K.setdefault(f, {})[bone] = dict(rot=tuple(v[:3]), loc=tuple(v[3:6]) if len(v) > 3 else (0, 0, 0))
    return K


class Machine(Monster):
    dust, puff, shockring, round_, fly = Trooper.dust, Trooper.puff, Trooper.shockring, Trooper.round_, Trooper.fly

    def __init__(s, slug, name, num, tall=2.4, lore='', **info):
        base = dict(attribute='EARTH', type='Trooper', deck='Trooper', accent=AMB); base.update(info)
        super().__init__(slug, name, lore=lore, **base)
        s.num, s.budget, s.U, s.wheels = num, 60000, 1., []
        shop.TALL[0] = tall
        s.bone('root', (0, 0, 0), (0, 0, .4))

    def add(s, geo, *a, **kw):
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .8
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        return super().add(geo, *a, **kw)

    def lit(s, g, bone, c0='#ffe3a0', c1='#ee9a1c', by=None):
        """Light: by(t) -> 0 in the middle .. 1 at the rim."""
        return s.add(g.use('glow:' + AMB), bone).brush(lambda t: t.paint(t.ramp(by(t) if by else 0 * t.x, [(0, c0), (1, c1)])))

    def tracks(s, x, w, ys, h, links=36, n=4, side=True, bone='hull', ivory=None, tag='', skirt_top=None):
        """A pair of tracks from ys = (front, rear), height h, their middle at +-x; n road wheels, and a skirt with number and sign."""
        a, b = ys; L = b - a
        LOOP = [(a, .57 * h), (a + .035 * L, .23 * h), (a + .11 * L, .07 * h), (a + .45 * L, .042 * h), (b - .13 * L, .042 * h), (b - .05 * L, .21 * h), (b, .58 * h), (b - .03 * L, .87 * h), (b - .10 * L, h), (a + .6 * L, .93 * h), (a + .25 * L, .93 * h), (a + .11 * L, .95 * h), (a + .03 * L, .83 * h)]
        q = _sp(np.array(LOOP + LOOP[:1], float), 6)
        dd = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        u = np.linspace(0, dd[-1], links * 4, endpoint=False)
        base = np.stack([np.interp(u, dd, q[:, k]) for k in (0, 1)], 1)
        tan = np.roll(base, -1, 0) - np.roll(base, 1, 0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        nor = np.stack([tan[:, 1], -tan[:, 0]], 1)
        if ((base - base.mean(0)) * nor).sum() < 0:
            nor = -nor
        pad_ = np.tile([0., 1., 1., 0.], links)
        r0 = .40 * h
        WH = [(a + .13 * L, .55 * h, .35 * h)] + [(a + L * (.13 + .74 * (i + 1) / (n + 1)), .40 * h, .32 * h) for i in range(n)] + [(b - .125 * L, .56 * h, .36 * h)]
        for q_, nm in ((1, '.L'), (-1, '.R')):
            sec = [(-w / 2, 0), (-w / 2, 1), (w / 2, 1), (w / 2, 0), (w / 2, -1), (-w / 2, -1)]
            rows = []
            for xx, k in sec:
                o = np.where(k == 1, .015 * h + .042 * h * pad_, np.where(k == 0, -.01 * h, -.055 * h))
                P = base + nor * np.broadcast_to(o, len(base))[:, None]
                rows.append(np.stack([np.full(len(P), q_ * x + xx), P[:, 0], P[:, 1]], 1))
            k_, nn = 6, len(base)
            V = np.stack(rows, 1).reshape(-1, 3)
            F = [(i * k_ + j, i * k_ + (j + 1) % k_, ((i + 1) % nn) * k_ + (j + 1) % k_, ((i + 1) % nn) * k_ + j) for i in range(nn) for j in range(k_)]
            g = Geo(V, F, sharp=30)
            if (g.normals()[1::k_][:, 1:] * nor).sum() < 0:
                g.f = [f[::-1] for f in g.f]
            g.p0 = np.stack([np.tile([c[0] for c in sec], nn), np.tile([c[1] for c in sec], nn) * .1, np.repeat(u, k_)], 1)

            def track(t):
                t.paint(t.ramp(t.n[:, 2], [(-1, '#2a2d30'), (1, '#565c60')]))
                t.paint('#3a3a37', t.soft(.30 * w - np.abs(t.x)) * (t.y > .05) * .7); cut(t, t.band(np.abs(t.x), .33 * w, .02) * (t.y > .05))
                worn(t, w / 2 - np.abs(t.x), 2)
                t.paint('#7b6a4c', .55 * (1 - smoothstep(t.wz + .06 * t.noise(.2, 5, 2, 'w'), .02, .40 * h)))
            s.add(g.use('metal').brush(track), bone)
            for i, (y, z, r) in enumerate(WH):
                s.wheel_(f'wheel{tag}{i}{nm}', A(q_ * x, y, z), r, w * .86, bone)
            if side:
                t1 = skirt_top or 1.10 * h
                ol = [(a + .055 * L, .87 * h), (a + .10 * L, t1), (b - .075 * L, t1), (b - .02 * L, .92 * h), (b - .05 * L, .62 * h), (b - .19 * L, .47 * h), (a + .18 * L, .47 * h), (a + .09 * L, .60 * h)]
                iv = ivory or (a + .42 * L, a + .72 * L)

                def sk(t, q_=q_):
                    y, z, c = t.x, t.z, .78 * h
                    metal(t, (GRN_D, GRN, GRN_L)); m_ = t.band(y, sum(iv) / 2, iv[1] - iv[0]); t.paint(t.ramp(z, [(.45 * h, IVO_D), (h, IVO)]), m_)
                    ks = [iv[0], iv[1], a + .22 * L, b - .16 * L]
                    for k in ks:
                        cut(t, t.band(y, k, .020))
                    D = lambda yy, size: Stencil(t, (yy, 0, c), (q_, 0, 0), (0, 0, 1), size, 'p', 9)
                    t.paint(GRN_D, D(sum(iv) / 2, .36 * h).text(s.num)); t.paint(IVO, D((iv[0] + a + .22 * L) / 2, .30 * h).sign())
                    bolts(t, Stencil(t, (0, 0, c), (q_, 0, 0), (0, 0, 1), 1., 'p', 9), [(q_ * (k + e), v_ * h) for k in ks for e in (-.07, .07) for v_ in (.22, -.22)], .015)
                    worn(t, np.minimum(z - .47 * h, t1 - z), 6, 1.5)
                    t.paint('#7b6a4c', .7 * (1 - smoothstep(z + .10 * t.noise(.3, 8, 2), .45 * h, .82 * h)))
                s.add(side_plate(ol, q_ * (x + w / 2 + .05)).use('stone').brush(sk), bone)

    def wheel_(s, b, c, r, w, bone='hull', tyre=False):
        s.bone(b, c, A(*c) + A(0, 0, r * .6), bone); s.wheels.append((b, r))
        if tyre:
            g = lathe([(0, -w * .30), (r * .22, -w * .34), (r * .52, -w * .20), (r * .535, -w * .26), (r * .595, -w * .42), (r * .62, -w * .45), (r * .78, -w * .5), (r * .96, -w * .42), (r, -w * .30), (r, w * .30), (r * .96, w * .42), (r * .78, w * .5), (r * .62, w * .45), (r * .595, w * .42), (r * .535, w * .26), (r * .52, w * .20), (r * .22, w * .34), (0, w * .30)], 40, 1, 35).rot(y=90)
        else:
            g = wheel(r - .04, w)

        def fn(t):
            a_, rr = np.arctan2(t.y, t.z), np.hypot(t.y, t.z) / r
            metal(t, (GRN_D, GRN, GRN_L), 0.)
            if tyre:
                k = t.soft((rr - .60) * r); t.paint(t.ramp(rr, [(.6, '#33363a'), (1, '#24272a')]), k)
                tr = t.soft((rr - .955) * r) * t.stripes(a_ * r + np.abs(t.x) * .7, .115 * r / .42, .34); t.paint('#101214', tr).raise_(-.016, tr)
                t.paint(IVO, t.band(rr, .565, .045)); t.paint('#7b6a4c', .45 * t.soft((rr - .80) * r))
            else:
                t.paint('#26282a', t.soft((rr - .80) * r)); t.paint(IVO, t.band(rr, .73, .05))
            for k in range(6):
                h_ = t.soft(.12 * r - r * np.hypot(rr * np.cos(a_ - k * pi / 3) - .40, rr * np.sin(a_ - k * pi / 3)) - .03 * r); t.paint('#14171a', h_).raise_(-.010, h_)
            t.paint(GUN_L, t.soft((.17 - rr) * r))
        s.add(g.move(*c).use('stone' if tyre else 'metal').brush(fn), b)

    def hull(s, z=.9):
        s.bone('hull', (0, 0, z), (0, 0, z + .5), 'root')

    def flash(s, at, parent, r=.24, long=.8, name='muzzle'):
        b = 'fx_' + name; at = A(*at); s.bone(b, at, at + A(0, -.2, 0), parent)
        for k, l, c, al in ((.82, .60, '#ff9d2a', .10), (.62, .74, '#ffab38', .20), (.42, .88, '#ffc860', .45), (.22, 1., '#fff0c8', .95)):
            R_, lo_ = r * 1.4 * k, long * 1.3 * l
            g = tube([(0, 0, 0), (0, -.25 * lo_, 0), (0, -.6 * lo_, 0), (0, -lo_, 0)], [.45 * R_, R_, .66 * R_, 0], 16, 4, sharp=180).paint(c).use('fx')
            g.col[:, 3] = al * (1 - smoothstep(-g.v[:, 1], .4 * lo_, lo_) * .8); s.add(g.move(*at), b, fx=True)
        return b

    def move(s, name, L, K=None, way=None, live=None, soft=(), loop=False, step=2, roll=True, **ev):
        """A clip. way {f: metres driven forward} carries the machine and turns its wheels."""
        K = K or {}

        def go(a, f):
            if way:
                fr = sorted(way); y = float(pchip(fr, [way[q] for q in fr], np.array([f]))[0])
                a._set('root', None, Vector((0, -y, 0)))
                for b, r in s.wheels if roll else ():
                    a._set(b, quat((((math.degrees(y / r) + 180) % 360) - 180, 0, 0)))
            if live:
                live(a, f)
        s.clip(name, L, Act(s, L, K, go, soft, loop, step).done(), loop=loop, **ev)

    def make(s, card):
        s.finish(card=card, ao_tint='#23242a', ao=0 if '--draft' in sys.argv else .5)


def impact(m, K, f, at, R=1.3, n=9, first=0):
    """The hit on the ground: two rings and dust. Needs dust(), shockring('ring'), shockring('ring2')."""
    e = (*at[:2], .04)
    show(K, 'fx_ring', (f, .2, e), (f + 6, R, e), (f + 15, R * 1.35, e), (f + 16, .01, e))
    show(K, 'fx_ring2', (f + 3, .2, e), (f + 9, R * .68, e), (f + 18, R * .9, e), (f + 19, .01, e))
    m.puff(K, f, (*at[:2], .1), R * .95, n, 22, .7, 1.1, first=first)


# ---- bent plates and laid-down turned parts (since the winners of the two-draft round)
def sheet(P, nu, nv, th=.08, su=1., sv=1.):
    """A thick bent plate: P(u, v) -> point, u from -1 to 1, v from 0 to 1. Painted as t.x = u su, t.z = v sv, front t.y > 0."""
    U, V_ = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); G = np.array([[P(u, v) for v in V_] for u in U], float)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    H = np.array([[th(u, v) if callable(th) else th for v in V_] for u in U])[..., None] / 2
    V = np.concatenate([(G + n * H).reshape(-1, 3), (G - n * H).reshape(-1, 3)]); I = lambda s, i, j: s * nu * nv + i * nv + j; F = []
    for i in range(nu - 1):
        for j in range(nv - 1): F += [(I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)), (I(1, i, j), I(1, i, j + 1), I(1, i + 1, j + 1), I(1, i + 1, j))]
        F += [(I(0, i, 0), I(1, i, 0), I(1, i + 1, 0), I(0, i + 1, 0)), (I(0, i, nv - 1), I(0, i + 1, nv - 1), I(1, i + 1, nv - 1), I(1, i, nv - 1))]
    for j in range(nv - 1): F += [(I(0, 0, j), I(0, 0, j + 1), I(1, 0, j + 1), I(1, 0, j)), (I(0, nu - 1, j), I(1, nu - 1, j), I(1, nu - 1, j + 1), I(0, nu - 1, j + 1))]
    g = Geo(V, F, sharp=40); a, b = np.meshgrid(U * su, V_ * sv, indexing='ij'); q = np.stack([a.ravel(), 0 * a.ravel(), b.ravel()], 1); g.p0 = np.concatenate([q + [0, .2, 0], q - [0, .2, 0]]); return g


def lies(g, y=0, z=0, x=0):
    """Something turned about Z is laid down: its top looks forward (-Y)."""
    return g.rot(x=90).move(x, y, z)


def cv(P):
    """A smooth curve through {place: value}, as a function."""
    k = sorted(P); return lambda v: float(pchip(k, [P[q] for q in k], np.array([min(max(v, k[0]), k[-1])]))[0])


def dense(prof, most=.35):
    """Extra rings on long stretches of a turned part, so that the card picture does not tear what is painted there."""
    o = [prof[0]]
    for a, b in zip(prof[:-1], prof[1:]):
        n = max(1, int(np.ceil(math.hypot(b[0] - a[0], b[1] - a[1]) / most))); o += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return o


def fade(g, c, al):
    """Light seen through: one colour, al = number or alpha(points)."""
    g = g.paint(c).use('fx'); g.col[:, 3] = al(g.v) if callable(al) else al; return g


IVORY = lambda t: t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.6, IVO), (1, '#f6f1e2')])


# ---- what flies and what bursts, for the attacks (light of the war: amber; earth: the ground of planet 27)
FIRE_, EARTH_, SMOKE_ = ('#fff0c8', '#ffb23c', '#d8501a'), ('#c9b48c', '#94805c', '#5f5140'), ('#b9b2a4', '#8b857a', '#57534d')


def tracer(m, name, R, L, c=('#fff6dc', '#ffb93c', '#e2661a')):
    """A round that is seen: its middle is the origin, its point looks along -Y. Send it with send()."""
    b = 'fx_' + name; m.bone(b, (0, 0, 0), (0, -.2, 0))
    for w, l, col, a in ((1., 1., c[2], .55), (.62, .84, c[1], .85), (.32, .62, c[0], 1.)):
        z = np.array([-.5, -.42, -.28, -.05, .2, .5]) * L * l - (1 - l) * L * .30
        g = lathe([(max(r, 0) * R * w, q) for r, q in zip((0, .62, 1, .80, .42, 0), z)], 8, 1, 180).paint(col).use('fx')
        g.col[:, 3] = a * (1 - .75 * smoothstep(g.v[:, 2], 0, .5 * L)); g.v = np.stack([g.v[:, 0], g.v[:, 2], -g.v[:, 1]], 1); m.add(g, b, fx=True)


def send(K, name, way, size=1.):
    """Its flight, a key on every frame: way {frame: (x, y, z)}."""
    a, b = min(way), max(way); fr = sorted(way); F = np.arange(a, b + 1)
    P = np.stack([pchip(fr, [way[f][i] for f in fr], F.astype(float)) for i in range(3)], 1); V = np.gradient(P, axis=0)
    rot = lambda d: (math.degrees(math.atan2(-d[2], math.hypot(d[0], d[1]))), 0, math.degrees(math.atan2(d[0], -d[1])))
    show(K, 'fx_' + name, *((int(f), size * (.4 if f == a else 1.), tuple(p), rot(v)) for f, p, v in zip(F, P, V)))


def torn(m, name, h, r, n=7, c=FIRE_, seed=0, lean=.62):
    """A burst from the ground in torn ribbons instead of round clouds; its foot is the origin. Key it with (wide, high, wide)."""
    b = 'fx_' + name; m.bone(b, (0, 0, 0), (0, 0, .3)); rs = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * pi * (i + rs.uniform(-.25, .25)) / n; d, k = A(cos(a), sin(a), 0), (1., .62, .84)[i % 3] * rs.uniform(.9, 1.1)
        P = _sp(np.array([d * r * .12, d * r * .36 + A(0, 0, h * .32 * k), d * r * .74 * k + A(0, 0, h * .74 * k), d * r * (1.05 if i % 2 else lean) * k + A(0, 0, h * k)]), 2)
        q = np.linspace(0, 1, len(P)); w = (r * .25 * k * np.sin(np.pi * np.clip(q * .82 + .14, 0, 1)) ** .8 + .004)[:, None]; side = A(-d[1], d[0], 0)
        v = np.stack([P - side * w, P + d * w * .35, P + side * w], 1).reshape(-1, 3)
        g = Geo(v, [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(len(P) - 1) for e in (0, 1)], mat='fx', sharp=180).paint(c[0]); z = np.clip(g.v[:, 2] / h, 0, 1)
        for j in range(3): g.col[:, j] = np.interp(z, (0, .4, 1), [rgb(x)[j] for x in c])
        g.col[:, 3] = .95 - .45 * z; m.add(g, b, fx=True)


def burst(K, name, f, at, size=1., life=18):
    """It shoots up, stands no moment, thins out."""
    show(K, 'fx_' + name, (f, (.35 * size, .15 * size, .35 * size), at), (f + 2, (.8 * size, .75 * size, .8 * size), at), (f + 5, size, at), (f + int(life * .6), (1.12 * size, 1.1 * size, 1.12 * size), at), (f + life, (.5 * size, 1.15 * size, .5 * size), at))

