"""The Topology ladder: every dragon is one endless line, and its loops are its rank (docs/STORIES.md).

One line for all: the same thickness, the same two colours split along its length by one seam of light, the same scales, the same neck and the same head.
What differs is only the curve, so that whoever looks at two of them counts the loops and knows which is the greater.

* rosette    the curves: a ring, the trefoil, the star, the great braid. All lie in one plane and rise and sink just enough to pass each other.
* figure8    the true figure-eight knot in its form with four equal loops (textbooks draw it with three): turned by a quarter and mirrored it is itself.
* Loop       a closed curve with frames that close as well. Everything on the line may run round it for ever.
* Line       the monster: body, neck, head, rig and the clips, which all come from the line.
"""
from topology import *
from topology import _Ops  # noqa: F401
from trail import Trail
import knots

THICK = .170                                                    # metres: every line is as thick as every other
LEAN = 76                                                       # how far the plane lies back: both players look into the loops from the table's camera


def rosette(w, n, R, a, h, zf=None, start=None, b=0., cup=0.):
    """w rounds, n loops at the outer edge. The parameter runs 0..1; at 0 the line is at the top of its highest loop, and it runs counter-clockwise.
    cup: metres by which the outer ends of the loops rise out of the plane, like the petals of a flower."""
    zf = zf or n
    ph = PI / 2 if start is None else start

    def f(u, size=1., wide=1., high=1., claw=0.):
        t = TAU * np.asarray(u, float)
        q = size * (1 + wide * (a * np.cos(n * t) + b * np.cos(2 * n * t)))
        up = (cup + claw) * (.5 + .5 * np.cos(n * t)) ** 1.2
        return np.stack([R * q * np.cos(w * t + ph), R * q * np.sin(w * t + ph), high * h * np.sin(zf * t) + up], -1)
    f.loops = n
    return f


def figure8(R=1.15):
    """The figure-eight knot with the symmetry S4: x + iy = q(t) e^(3it), z changes its sign with every quarter. Found by search: the strands stay 3.2 thicknesses apart."""
    def f(u, size=1., wide=1., high=1.):
        t = TAU * np.asarray(u, float)
        q = size * (1 + wide * (.721 * np.cos(4 * t) + .085 * np.cos(8 * t)))
        return np.stack([R * q * np.cos(3 * t + PI / 2), R * q * np.sin(3 * t + PI / 2), high * R * (.488 * np.sin(2 * t + 2.383) + .08 * np.sin(6 * t + .868))], -1)
    f.loops = 4
    return f


def link(side, R=.80, d=.52):
    """One of two rings that hang in each other, side by side; each leans a little, so that it passes over the other here and under it there."""
    def f(u, size=1., wide=1., high=1.):
        t = TAU * np.asarray(u, float) + PI / 2
        x, y = R * np.cos(t), R * np.sin(t)
        return np.stack([size * (x + side * d * wide), size * y, -side * y * .42 * high], -1)
    f.loops = 1
    return f


class Loop:
    """A closed curve by arc length. N looks out of the plane (E3), B to the outside of a line that runs counter-clockwise. half: half turns of the frame on one round."""

    def __init__(s, P, E3, half=0):
        n = len(P)
        Q = np.vstack([P, P[:1]])
        s.d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        s.L, s.P, s.half = float(s.d[-1]), Q, half
        T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
        N = unit(E3 - T * (T @ E3)[:, None])
        s.T, s.N = np.vstack([T, T[:1]]), np.vstack([N, N[:1]])

    def at(s, x):
        """x: metres; it may run past the end as often as it likes. -> points, frames with the columns side, along, up"""
        x = np.asarray(x, float)
        m = np.mod(x, s.L)
        g = lambda a: np.stack([np.interp(m, s.d, a[:, k]) for k in range(3)], -1)
        P, T, N = g(s.P), unit(g(s.T)), g(s.N)
        N = unit(N - T * np.sum(N * T, -1, keepdims=True))
        B = np.cross(T, N)
        if s.half:
            y = x / s.L                                                   # the half turn lies in the lower loop, where everybody sees it
            q = (PI * s.half * (np.floor(y) + smoothstep(np.mod(y, 1.), .34, .66)))[..., None]
            N, B = N * np.cos(q) + B * np.sin(q), B * np.cos(q) - N * np.sin(q)
        return P, np.stack([B, T, N], -1)


class Line(knots.Knots, Topo):
    """curves: one or two functions (u) -> plane coordinates. flat: (side, back) of the section, for a line drawn flat like a ribbon."""

    def __init__(s, slug, name, curves, lift=None, half=0, flat=(1., 1.), lean=LEAN, rise=.80, ahead=.62, thick=THICK, head=.70, grown=1., wears='swept', open_=0., heart=None, way=None, coming=None, **info):
        super().__init__(slug, name, **info)
        s.coming = coming or {}
        s.way = way                                                       # how it strikes: see knots.py
        s.r, s.K, s.grown, s.wears, s.open = thick, head, grown, wears, open_
        STYLE['line'], STYLE['scales'] = .026, True             # one hand draws all of them
        l = math.radians(lean)
        s.E1, s.E2, s.E3 = np.array((1., 0, 0)), np.array((0, math.sin(l), math.cos(l))), np.array((0, -math.cos(l), math.sin(l)))
        s.curves, s.half, s.flat = curves, half, flat
        s.C = np.zeros(3)
        low = min((s.world(c, np.linspace(0, 1, 400)))[:, 2].min() for c in curves)
        s.C = np.array((0, .15, -low + s.r + (.16 if lift is None else lift)))
        s.bone('body', s.C, s.C + (0, 0, .3), 'root')
        s.loops, s.ats = [], []
        s.rise, s.ahead = rise, ahead
        for i, c in enumerate(curves):
            s._body(i, s.loop(i))
        s._neck()
        if heart:
            s._heart(*heart)

    def world(s, c, u, lean=0., drop=0., **kw):
        """lean: degrees by which the plane lies further back; drop: metres down."""
        p = c(u, **kw)
        q = turn(x=-lean)
        return s.C - (0, 0, drop) + (p[:, :1] * s.E1 + p[:, 1:2] * s.E2 + p[:, 2:] * s.E3) @ q.T

    def loop(s, i, m=1200, **kw):
        """The line i at this moment. size, wide, high: numbers or functions of the place u, that change the curve there."""
        u = np.arange(m) / m
        for n in ('size', 'wide', 'high'):
            if callable(kw.get(n)):
                kw[n] = kw[n](u)
        return Loop(s.world(s.curves[i], u, **kw), turn(x=-kw.get('lean', 0.)) @ s.E3, s.half)

    # -- the body: a tube without beginning, on a ring of bones
    def _body(s, i, w):
        s.loops.append(w)
        nm, L = 'ab'[i], w.L
        turn_ = np.linalg.norm(np.diff(w.T, axis=0), axis=1).sum()       # radians in all: a bone at least every 25 degrees
        n = int(max(L / .42, turn_ / math.radians(25)) if L < 30 else max(L / .50, turn_ / math.radians(30)))
        at = np.arange(n) * L / n
        P, F = w.at(at)
        for k in range(n):
            s.bone(f'{nm}{k}', P[k], P[k] + F[k][:, 1] * .12, 'body')
        for q, k in (('E', 0), ('F', 1), ('Z', n - 1)):
            s.bone(f'{nm}{q}', P[k], P[k] + F[k][:, 1] * .12, 'body')
        s.spines[nm] = (w, at, P, F)
        squares = int(round(L / .34 / 3)) * 3                             # the net: whole squares, so that the line may run on by three of them and look the same
        s.step = getattr(s, 'step', []) + [3 * L / squares]
        rx, ry = s.r * s.flat[0], s.r * s.flat[1]
        rings_ = int(L / .105)
        g = sweep(w, lambda q: np.stack([np.full(len(q), rx), np.full(len(q), ry)], 1), 0, L, rings_, 18)
        g.way_s = g.p0[:, 2].copy()
        s.round(g.brush(s.skin(L / squares, i)), nm)
        # the seam of light, a thin inlay on the back; on a flat line on both of its faces
        for v0 in (0, PI) if s.half else (0,):
            q = np.linspace(0, L, int(L / .085))
            P, F = w.at(q)
            rows = []
            for e, up in ((-1, -.003), (0, .008), (1, -.003)):
                b = v0 + e * .013 / rx
                rows.append(P + F[:, :, 0] * (np.sin(b) * (rx + up))[..., None] + F[:, :, 2] * (np.cos(b) * (ry + up))[..., None])
            X = np.stack(rows, 1)
            k = len(q)
            g = Geo(X.reshape(-1, 3), [(a * 3 + j, a * 3 + j + 1, (a + 1) * 3 + j + 1, (a + 1) * 3 + j) for a in range(k - 1) for j in (0, 1)], mat='glow:' + MINT, sharp=180).paint(MINT)
            if np.mean(np.sum(g.normals() * (g.v - np.repeat(P, 3, 0)), 1)) < 0:
                g.f = [z[::-1] for z in g.f]
            g.way_s = np.repeat(q, 3)
            s.round(cut(g, X, False, piece=2.), nm)

    def round(s, g, nm):
        """Skins a part to the ring of bones, every place to three of them, so softly that a stretch built in a bend lies perfectly straight when the line is drawn out.
        The line begins at bone 0 and ends beyond the last one: its end has bones of its own (E, F: they rest where 0 and 1 are; Z: before 0, where the last one is), so that it can also run open."""
        w, at = s.spines[nm][:2]
        n = len(at)
        x = np.asarray(g.way_s) / w.L * n
        return s.soft(g, x, [f'{nm}Z'] + [f'{nm}{q}' for q in range(n)] + [f'{nm}E', f'{nm}F'], 1)

    def soft(s, g, x, names, first=0):
        c = np.floor(x + .5).astype(int)
        t = x - c
        W = np.zeros((len(x), len(names)))
        r = np.arange(len(x))
        for d, v in ((-1, .5 * (.5 - t) ** 2), (0, .75 - t * t), (1, .5 * (.5 + t) ** 2)):
            np.add.at(W, (r, np.clip(c + d + first, 0, len(names) - 1)), v)
        use = W.max(0) > 1e-6
        g.w = ('given', [q for q, u in zip(names, use) if u], W[:, use])
        return s.add(g)

    def along(s, g, name='s', where=None):
        if name != 'n':
            return super().along(g, name, where)
        at = s.spines[name][1]
        x = np.clip(np.interp(g.way_s if where is None else where, at, np.arange(len(at))), 0, len(at) - 1)
        return s.soft(g, x, [f'n{q}' for q in range(len(at))])

    def bake(s, name, fn, L, step=2, extra=(), **kw):
        def whole(f):                                                     # where nobody says otherwise the line is closed: its end lies on its beginning
            k = fn(f)
            for nm in s.spines:
                if nm in 'ab' and f'{nm}0' in k and f'{nm}E' not in k:
                    n = len(s.spines[nm][1])
                    k |= {f'{nm}E': k[f'{nm}0'], f'{nm}F': k[f'{nm}1'], f'{nm}Z': k[f'{nm}{n - 1}']}
            return k
        super().bake(name, whole, L, step, extra, **kw)

    def skin(s, e, i=0, neck=False):
        """Outside white, inside violet, between them the seam of light. The scales are large and smooth, the lines of the net quiet."""
        def fn(t):
            a, v = t.z, np.arctan2(t.x, t.y)
            y = v * s.r                                                 # metres from the seam, the outside is positive
            if s.half:
                y = np.where(np.abs(v) < PI / 2, v, (wrap(v - PI))) * s.r * 1.2      # both faces alike, so that it closes after half a turn
            if i == 1:
                y = -y                                                    # the second ring has the colours of the first the other way round
            white = t.soft(y, .004)
            d = np.abs(y)
            under = np.clip(-np.cos(v), 0, 1)
            dark = t.ramp(np.clip(d / .34, 0, 1), [(0, '#5a45b0'), (.25, '#3d2d80'), (.7, VIOLET), (1, NIGHT)])
            pale = t.ramp(np.clip(d / .34, 0, 1), [(0, WHITE), (.45, '#efeaff'), (.8, '#c3b6f0'), (1, '#8f7fd2')])
            t.paint(dark).paint(pale, white)
            rel, rim, k_ = t.scales(y, a, e / 2.2)
            t.shade(.34, rim * (1 - white), '#0b0719').light(.16, smoothstep(rel, .5, .95) * (1 - white), '#a090f8')
            t.shade(.13, rim * white, '#4b3a92').raise_(.006, rel)
            lines = t.soft(.010 - np.abs(a / e - np.round(a / e)) * e, .003)
            t.paint('#7f6be0', lines * (1 - white) * .45).paint('#9a87e2', lines * white * .45)
            t.shade(.50, t.hollow, '#1a0a3a').shade(.25, under * .8, '#1a0f40')
            t.paint(DEEP, t.soft(.026 - d, .004) * (1 - under) * .85)                # the seam lies in a dark groove
            t.paint(MINT, t.soft(.013 - d, .003) * (np.cos(v) > 0 if not s.half else 1))
        return fn

    # -- neck and head: they grow out of the line at the top of its highest loop, the same for all
    def neck_way(s, root=None, out=(0, 0, 0), dip=0.):
        """out: metres the head is further; dip: degrees it looks down."""
        P, F = (s.loops[0].at(0.) if root is None else root)
        T = F[:, 1]                                                       # the line runs on along T; the neck leaves it against that, upwards and to the front
        H = P + np.array((-T[0] * .34, -s.ahead, s.rise)) + out
        HD = unit(turn(x=dip) @ unit(np.array((-T[0] * -.10, 1., -.12))))                      # from the skull into the neck
        far = max(.8, min(1.7, np.linalg.norm(H - P) / 1.03))
        body = hermite(H, HD * 1.25 * far, P + T * .42 - F[:, 2] * .02, unit(T + np.array((0, 0, -.10))) * 2.0 * far)
        return Way(np.stack([H - HD * q for q in np.linspace(1.2, 0, 30)]), body, smooth=40)

    def _neck(s):
        w = s.neck = s.neck_way()
        L = w.L
        s.spine(w, 12, 0, L - .02, name='n')
        rad = lambda q: s.r * (.90 + .14 * np.exp(-((q - L * .45) / .4) ** 2)) * (1 + .22 * min(1, s.K - .5) * smoothstep(q, L * .2, L * .6)) * (1 - .60 * smoothstep(q, L - .55, L))
        s.neck_rad = rad
        s.along(sweep(w, rad, -.05, L, int(L / .08), 18, tail=.10).brush(s.skin(.34, neck=True)), 'n')
        if s.grown > .4:                                                  # the young have no collar yet
            lames(s, w, rad, .10, 2 if s.grown < .8 else 3 if s.grown < 1.3 else 4, .43 * s.K, name='n', size=1.15 * s.K)
        P, F = w.at(0.)
        s.F0 = np.array(F)
        s.put_head(P, F, 'body', s.K, wears=s.wears, keen=True, pale=True, grown=s.grown)
        s.stance({'jaw': (s.open, 0, 0)})

    def _heart(s, R, up):
        """The point at rest: a ball of light that every loop goes round."""
        at = s.C + s.E3 * up
        s.bone('heart', at, at + (0, 0, .3), 'body')

        def ember(t):
            lon, lat = np.arctan2(t.y, t.x), np.arcsin(np.clip(t.z / R, -1, 1))
            lines, *_ = net(t, lon, lat, TAU / 8, PI / 4, .030, R * np.cos(lat), R)
            t.paint(t.ramp(t.z, [(-R, '#0fae86'), (0, MINT), (R, '#d2fff0')])).paint('#0b6f66', lines)
        g = ball(R, 24, 16).use('glow:' + MINT, 180).brush(ember)
        g.p0 = g.v.copy()
        s.add(g.move(*at), 'heart')

    def lay(s, i, glide=0., loop=None, thick=None):
        """Keys for the ring of bones i, `glide` metres further along its line (or on another loop, by shares of its length)."""
        nm = 'ab'[i]
        w, at, P0, F0 = s.spines[nm]
        v = loop or w
        P, F = v.at(at / w.L * v.L + glide)
        out = {}
        for k in range(len(at)):
            e = Matrix((F[k] @ F0[k].T).tolist()).to_euler('XYZ')
            q = dict(rot=tuple(math.degrees(a) for a in e), loc=tuple(P[k] - P0[k]))
            if thick is not None:
                z = float(np.asarray(thick).flat[k] if np.ndim(thick) else thick)
                q['scale'] = (z, min(1., z / .1), z)                       # an end that runs out is shorter as well, or a sliver of the bent tube stays
            out[f'{nm}{k}'] = q
        return out

    # -- the life of the line ---------------------------------------------------------------------------------------------------------------
    def now(s, glide=0., x=0., out=(0, 0, 0), dip=0., jaw=0., ear=0., body=None, thick=None, drawn=None, head=1., heart=1., **curve):
        """One moment. glide: metres the line has run on; x: the beat of its breath; thick(u): how full it is; drawn: the share of the line that is there (summon, tie)."""
        k, tips = {}, drawn if isinstance(drawn, (list, tuple)) else [drawn] * len(s.curves)
        for i in range(len(s.curves)):
            w = s.loop(i, **curve)
            at = s.spines['ab'[i]][1]
            u = at / s.loops[i].L
            full = 1 + .045 * np.sin(TAU * (x - 2 * u)) if thick is None else thick(u) * np.ones(len(u))
            g = tips[i]
            if g is not None and g < 1:                                   # not yet closed: the line lies where it will lie, and runs out into nothing at its end
                far = .95 / s.loops[i].L                                  # its point is 95 cm long, longer than from bone to bone
                full = full * np.clip((g * (1 + far) - u) / far, 0, 1) ** .7 + 1e-5
            k |= s.lay(i, 0. if g is not None else glide * (-1) ** i, w, full)
            if i == 0:
                root = w.at(0.)
        n = s.neck_way(root, out, dip)
        nm, at, P0, F0 = s.neck, *s.spines['n'][1:]
        k |= m_lay(at / nm.L * n.L, n, at, P0, F0, max(head, 1e-3))
        P, F = n.at(0.)
        k |= s.rigid_key('head', P, F, s.F0)
        k['head']['scale'] = max(head, 1e-3)
        k['jaw'] = (jaw * (.5 if s.open else 1.), 0, 0)
        k |= both('ear', 0, 0, ear)
        if body:
            k['body'] = body
        if 'heart' in s.bones:
            k['heart'] = dict(rot=(0, 0, 90 * x), scale=max((.94 + .06 * math.sin(TAU * x)) * heart, 1e-3))       # an eighth of a turn is the same as none
        return k

    def fly(s, off, loop, neck, ahead=None, back=None, cut=None, close=None, jaw=0., ear=0., body=None, thick=None, heart=1., glow=0., x=0., others=None, soft=0.):
        """One moment of a dragon on its way, head first (see trail.py). off: metres by which it lies behind its place (less than 0: ahead of it).
        cut: metres behind the head after which there is nothing yet; close: 0 the tail runs out, 1 the ring is whole. others: keys of the second ring."""
        t = Trail(loop, neck, ahead, back, soft)
        w, at, P0, F0 = s.spines['a']
        n = len(at)
        gap = w.L / n
        names = [f'a{i}' for i in range(n)] + ['aE', 'aF', 'aZ']
        P0, F0 = np.vstack([P0, P0[[0, 1, n - 1]]]), np.concatenate([F0, F0[[0, 1, n - 1]]])
        run = np.concatenate([at, [w.L, w.L + gap, -gap]])
        b = run / w.L * t.L
        P, F = t.at(b + off)
        c = 1 - smoothstep(abs(off), .05, 1.1) if close is None else close
        thin = min(3.2, t.L * .34)
        full = 1 + .045 * np.sin(TAU * (x - 2 * run / w.L)) if thick is None else thick(run / w.L) * np.ones(n + 3)
        tail = np.clip((t.L - b) / thin, 0, 1) ** .55
        full = full * (tail + (1 - tail) * c) * (1 - .15 * (1 - c) * (1 - smoothstep(b, 0, .9)))      # in front as thick as the neck that comes out of it
        deep = .42 * (1 - c)                                              # flying, the neck sits deeper in the body, so that no edge is seen
        if cut is not None:
            full = full * np.clip((cut - b) / 1.6, 0, 1) ** .55
        P[-1] = P[-1] * (1 - c) + P[n - 1] * c                            # closed, what lies before the beginning is the end
        F[-1], full[-1] = F[-1] if c < .5 else F[n - 1], full[0] * (1 - c) + full[n - 1] * c
        k = {}
        for i, q in enumerate(names):
            z = max(float(full[i]), 1e-3)
            k[q] = dict(rot=knots.euler_(F[i] @ F0[i].T), loc=tuple(P[i] - P0[i]), scale=(z, min(1., z / .1), z))
        nm, an, Pn, Fn = s.neck, *s.spines['n'][1:]
        P, F = t.at((an - nm.L) * neck.L / nm.L + off + deep, True)
        for i in range(len(an)):
            k[f'n{i}'] = dict(rot=knots.euler_(F[i] @ Fn[i].T), loc=tuple(P[i] - Pn[i]))
        P, F = t.at(-neck.L + off + deep, True)
        k |= s.rigid_key('head', P, F, s.F0)
        k['jaw'] = (jaw * (.5 if s.open else 1.), 0, 0)
        k |= both('ear', 0, 0, ear)
        if body:
            k['body'] = body
        if 'heart' in s.bones:
            k['heart'] = dict(rot=(0, 0, 90 * x), scale=max((.94 + .06 * math.sin(TAU * x)) * heart, 1e-3))
        if others:
            k |= others
        return k

    def life(s, beat=1., reach=1.6, seconds=5.):
        """All clips. beat: how heavy he is (1 the light ones, above 1 the great ones are slower)."""
        bump = lambda u, c, w: np.exp(-((((u - c + .5) % 1) - .5) / w) ** 2)
        S = s.step[0]
        N = len(s.curves)
        fr = lambda q: int(round(q * beat / 2)) * 2
        sin = lambda q: math.sin(TAU * q)
        # idle: the line runs on through its own loops, for ever
        LI = int(round(seconds * beat * 30 / 5)) * 5

        def idle(f):
            x = f / LI
            return s.now(S * x, x, out=(.07 * sin(x), .05 * sin(x + .2), .06 * sin(2 * x)), dip=3 * sin(x + .1), jaw=1.5 - 1.5 * math.cos(TAU * x), ear=5 * sin(x),
                         size=1 + .018 * sin(x), body=dict(loc=(0, 0, .05 * sin(x - .15)), rot=(1.6 * sin(x), 1.2 * sin(x + .25), 0)))
        s.bake('idle', idle, LI, 5, loop=True)

        def stance(f):                                                    # on guard: drawn together, turned to the enemy, still running
            x = f / LI
            return s.now(S * x, x, out=(.03 * sin(x), .26, -.16 + .03 * sin(2 * x)), dip=-16 + 2 * sin(x), ear=14, size=.90 + .012 * sin(x), wide=.94,
                         body=dict(loc=(0, .1, .16 + .03 * sin(x)), rot=(24 + 1.5 * sin(x), 0, 0)))
        s.bake('stance', stance, LI, 5, loop=True)

        if s.way:
            s.sparks()
            getattr(s, s.way)()
        else:
            s._bite(fr, reach)

        # guard: the knot pulls tight and stands up before its head like a shield
        LG = 60

        def defend(f):
            g = float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
            jolt = float(kf(f, (0, 0), (10, 0), (15, 1), (24, 0)))
            return s.now(float(kf(f, (0, 0), (14, .5 * S), (40, .5 * S), (LG, 0))), f / LG, out=(0, .42 * g, -.30 * g), dip=-30 * g, ear=20 * g, size=1 - .17 * g - .03 * jolt, wide=1 - .06 * g,
                         thick=lambda u: 1 + .07 * g + .05 * jolt, body=dict(loc=(0, -.10 * g, .30 * g), rot=(40 * g, 0, 0)))
        ways = [tube((c(np.linspace(0, 1, 120 if N == 1 else 60)) * (.95, .95, 1)) @ np.array([(1, 0, 0), (0, 0, 1), (0, -1, 0)]), .024, 5, 1, cap='none').paint(MINT, .8).use('fx:' + MINT) for c in s.curves]
        g = ways[0]
        for q in ways[1:]:
            g = g + q
        if 'heart' in s.bones:                                            # his would be too much of a tangle: two calm rings
            g = hoop(1.55, .030) + hoop(1.15, .022) + veil(1.55, .74, alpha=.25)
        s.light('fx_guard', g, s.C + (0, -1.25 - .5 * s.K * (s.K > 1.3), .55))                     # the knot itself, drawn in light
        s.bake('defend', defend, LG, 2, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])

        s.arrive(fr(s.coming.get('long', 72)), **{k: v for k, v in s.coming.items() if k != 'long'}, other=N > 1)
        s.tied(fr(60), other=N > 1)

        # defeat: the knot slips open and the line comes to rest on the floor
        floor = s.C[2] - s.r * 1.05 - max(np.abs(c(np.linspace(0, 1, 400))[:, 2]).max() for c in s.curves)

        def defeat(f):
            g, late = float(kf(f, (0, 0), (30, 1))), float(kf(f, (4, 0), (38, 1)))
            return s.now(.9 * S * late, 0., lean=(90 - LEAN) * g, drop=floor * float(kf(f, (0, 0), (6, -.06), (26, 1), (31, .95), (36, 1))), size=1 + .13 * late, wide=1 - .35 * late,
                         thick=lambda u: 1 - .06 * late, heart=1 - .75 * late, out=(0, -.30 * late, -(s.rise - .10) * late), dip=float(kf(f, (0, 0), (6, -16), (28, 14), (38, 6))), jaw=float(kf(f, (0, 0), (8, 14), (30, 4))), ear=-18 * late)
        s.bake('defeat', defeat, 40, 2)

    def _bite(s, fr, reach):
        bump = lambda u, c, w: np.exp(-((((u - c + .5) % 1) - .5) / w) ** 2)
        S, N = s.step[0], len(s.curves)
        # attack: a wave of light and muscle runs once round the line, each loop pulls tight as it passes, and then the head shoots out
        LA, A0, A1, HIT = fr(68), fr(3), fr(26), fr(31)
        wave = lambda f: float(np.interp(f, (A0, A1), (0., 1.)))
        go = lambda f: float(kf(f, (0, 0), (A0, 1), (A1, 1), (fr(33), 0)))

        def attack(f):
            c, on = wave(f), go(f)
            tight = float(kf(f, (0, 0), (A1, 1), (fr(36), .85), (LA, 0)))
            shoot = float(kf(f, (0, 0), (fr(12), -.32), (fr(24), -.40), (HIT, 1), (fr(38), .92), (LA - 4, 0)))
            passed = lambda u: tight * smoothstep(c - u, -.03, .05) if f < A1 else tight * np.ones_like(u)
            return s.now(float(kf(f, (0, 0), (HIT, .9 * S), (LA, 0))), f / LA, out=(0, -reach * max(shoot, 0) - .9 * min(shoot, 0), -.30 * max(shoot, 0) - .3 * min(shoot, 0)),
                         dip=float(kf(f, (0, 0), (fr(22), -10), (HIT, 9), (LA - 6, 0))), jaw=float(kf(f, (0, 0), (fr(24), 4), (fr(28), 26), (HIT + 1, 0), (LA, 0))),
                         ear=float(kf(f, (0, 0), (fr(22), 16), (HIT, 24), (LA - 6, 0))), thick=lambda u: 1 + .42 * on * bump(u, c, .045) + .045 * np.sin(TAU * (f / LA - 2 * u)),
                         size=lambda u: 1 - .13 * passed(u) + .05 * on * bump(u, c, .06), wide=1.,
                         body=dict(loc=(0, float(kf(f, (0, 0), (fr(20), .35), (HIT, -.95), (fr(38), -.9), (LA - 2, 0))), float(kf(f, (0, 0), (fr(20), .12), (HIT, .06), (LA - 4, 0)))),
                                   rot=(float(kf(f, (0, 0), (fr(20), -9), (HIT, 15), (fr(40), 10), (LA - 2, 0))), 0, 0)))

        def spark(f, i):
            c = wave(f)
            if not A0 < f < A1:
                return dict(scale=forge.HIDDEN)
            tight = float(kf(f, (0, 0), (A1, 1)))
            w = s.loop(i, size=lambda u: 1 - .13 * tight * smoothstep(c - u, -.03, .05) + .05 * bump(u, c, .06))
            P, F = w.at(c * w.L)
            r = Matrix((F @ s.spark0[i][1].T).tolist()).to_euler('XYZ')
            b = s.key_body(attack_body(f))
            P = b[0] @ (P - s.C) + s.C + b[1]
            r = Matrix((b[0] @ F @ s.spark0[i][1].T).tolist()).to_euler('XYZ')
            return dict(rot=tuple(math.degrees(q) for q in r), loc=tuple(P - s.spark0[i][0]), scale=float(np.interp(c, (0, .06, .92, 1), (.2, 1, 1.15, .3))))
        attack_body = lambda f: attack(f)['body']
        s.spark0 = []
        for i in range(N):
            P, F = s.loops[i].at(0.)
            s.spark0.append((P, F))
            q = np.linspace(-1, 1, 9)
            g = tube([P + F[:, 1] * .34 * z for z in q], [.03 + .235 * math.sqrt(max(0, 1 - z * z)) for z in q], 14, 1, cap='none', up=F[:, 2], sharp=180).paint('#b8ffe9').use('fx:' + MINT)
            z = (g.v - P) @ F[:, 1] / .34
            g.col[:, 3] = .80 * (1 - z * z)
            m_fx = f'fx_spark{i}'
            s.bone(m_fx, P, P + (0, 0, .3), 'root')
            s.add(g, m_fx)

        def attack_all(f):
            k = attack(f)
            for i in range(N):
                k[f'fx_spark{i}'] = spark(f, i)
            return k
        mouth = s.neck.at(0.)[0] + (0, -reach - 2.1, -.45)
        for i in range(2):
            s.light(f'fx_ring{i}', hoop(.55, .030 - .008 * i) + veil(.55, .7), mouth + (0, -.3 * i, 0))
        s.bake('attack', attack_all, LA, 1, hit=HIT, fx=[dict(bone=f'fx_ring{i}', start=HIT - 1 + 3 * i, peak=HIT + 5 + 4 * i, end=HIT + 17 + 4 * i, hold=HIT + 9 + 4 * i, scale=1.2 - .3 * i) for i in range(2)])

    def key_body(s, b):
        return np.array(Euler([math.radians(q) for q in b.get('rot', (0, 0, 0))], 'XYZ').to_matrix()), np.array(b.get('loc', (0, 0, 0)), float)


def m_lay(sigma, way, at, P0, F0, size=1.):
    P, F = way.at(sigma)
    out = {}
    for k in range(len(at)):
        e = Matrix((F[k] @ F0[k].T).tolist()).to_euler('XYZ')
        out[f'n{k}'] = dict(rot=tuple(math.degrees(a) for a in e), loc=tuple(P[k] - P0[k]), scale=(size, 1., size))
    return out


def done(m, beat=1., reach=1.6, **card):
    m.life(beat, reach)
    out = os.path.join(forge.ROOT, 'build', 'line') if '--try' in sys.argv else None
    m.finish(ao=.35, ao_dist=.45, texture=1024 if out else 2048, out=out, card=None if out else dict(dict(clip='idle', frame=0, yaw=16, pitch=34, zoom=1.10, fov=36), **card))


knots.Loop_ = Loop
