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

THICK = .170                                                    # metres: every line is as thick as every other
LEAN = 70                                                       # how far the plane lies back: both players look into the loops from the table's camera


def rosette(w, n, R, a, h, zf=None, start=None, b=0.):
    """w rounds, n loops at the outer edge. The parameter runs 0..1; at 0 the line is at the top of its highest loop, and it runs counter-clockwise."""
    zf = zf or n
    ph = PI / 2 if start is None else start

    def f(u, a=a, h=h, R=R):
        t = TAU * np.asarray(u, float)
        q = 1 + a * np.cos(n * t) + b * np.cos(2 * n * t)
        return np.stack([R * q * np.cos(w * t + ph), R * q * np.sin(w * t + ph), h * np.sin(zf * t)], -1)
    f.loops = n
    return f


def figure8(R=1.15):
    """The figure-eight knot with the symmetry S4: x + iy = q(t) e^(3it), z changes its sign with every quarter. Found by search: the strands stay 3.2 thicknesses apart."""
    def f(u, a=.721, h=.488, R=R):
        t = TAU * np.asarray(u, float)
        q = 1 + a * np.cos(4 * t) + .085 * np.cos(8 * t)
        return np.stack([R * q * np.cos(3 * t + PI / 2), R * q * np.sin(3 * t + PI / 2), R * (h * np.sin(2 * t + 2.383) + .08 * np.sin(6 * t + .868))], -1)
    f.loops = 4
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


class Line(Topo):
    """curves: one or two functions (u) -> plane coordinates. flat: (side, back) of the section, for a line drawn flat like a ribbon."""

    def __init__(s, slug, name, curves, lift=None, half=0, flat=(1., 1.), lean=LEAN, rise=.80, ahead=.62, **info):
        super().__init__(slug, name, **info)
        STYLE['line'], STYLE['scales'] = .026, True             # one hand draws all of them
        l = math.radians(lean)
        s.E1, s.E2, s.E3 = np.array((1., 0, 0)), np.array((0, math.sin(l), math.cos(l))), np.array((0, -math.cos(l), math.sin(l)))
        s.curves, s.half, s.flat = curves, half, flat
        s.C = np.zeros(3)
        low = min((s.world(c, np.linspace(0, 1, 400)))[:, 2].min() for c in curves)
        s.C = np.array((0, .15, -low + THICK + (.16 if lift is None else lift)))
        s.bone('body', s.C, s.C + (0, 0, .3), 'root')
        s.loops, s.ats = [], []
        s.rise, s.ahead = rise, ahead
        for i, c in enumerate(curves):
            s._body(i, s.loop(i))
        s._neck()

    def world(s, c, u, **kw):
        p = c(u, **kw)
        return s.C + p[:, :1] * s.E1 + p[:, 1:2] * s.E2 + p[:, 2:] * s.E3

    def loop(s, i, m=1600, **kw):
        return Loop(s.world(s.curves[i], np.arange(m) / m, **kw), s.E3, s.half)

    # -- the body: a tube without beginning, on a ring of bones
    def _body(s, i, w):
        s.loops.append(w)
        nm, L = 'ab'[i], w.L
        turn_ = np.linalg.norm(np.diff(w.T, axis=0), axis=1).sum()       # radians in all: a bone at least every 25 degrees
        n = int(max(L / .42, turn_ / math.radians(25)))
        at = np.arange(n) * L / n
        P, F = w.at(at)
        for k in range(n):
            s.bone(f'{nm}{k}', P[k], P[k] + F[k][:, 1] * .12, 'body')
        s.spines[nm] = (w, at, P, F)
        squares = int(round(L / .34 / 3)) * 3                             # the net: whole squares, so that the line may run on by three of them and look the same
        s.step = getattr(s, 'step', []) + [3 * L / squares]
        rx, ry = THICK * s.flat[0], THICK * s.flat[1]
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
        """Skins a part to the ring of bones; the last bone is the neighbour of the first."""
        w, at = s.spines[nm][:2]
        n = len(at)
        x = np.asarray(g.way_s) / w.L * n
        i = np.floor(x).astype(int)
        f = x - i
        W = np.zeros((len(x), n))
        r = np.arange(len(x))
        W[r, i % n] += 1 - f
        W[r, (i + 1) % n] += f
        use = W.any(0)
        g.w = ('given', [f'{nm}{q}' for q in np.nonzero(use)[0]], W[:, use])
        return s.add(g)

    def skin(s, e, i=0, neck=False):
        """Outside white, inside violet, between them the seam of light. The scales are large and smooth, the lines of the net quiet."""
        def fn(t):
            a, v = t.z, np.arctan2(t.x, t.y)
            y = v * THICK                                                 # metres from the seam, the outside is positive
            if s.half:
                y = np.where(np.abs(v) < PI / 2, v, (wrap(v - PI))) * THICK * 1.2      # both faces alike, so that it closes after half a turn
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
    def neck_way(s, root=None):
        P, F = (s.loops[0].at(0.) if root is None else root)
        T = F[:, 1]                                                       # the line runs on along T; the neck leaves it against that, upwards and to the front
        H = P + np.array((-T[0] * .34, -s.ahead, s.rise))
        HD = unit(np.array((-T[0] * -.10, 1., -.12)))                      # from the skull into the neck
        body = hermite(H, HD * 1.25, P + T * .42 - F[:, 2] * .02, unit(T + np.array((0, 0, -.10))) * 2.0)
        return Way(np.stack([H - HD * q for q in np.linspace(1.2, 0, 30)]), body, smooth=40)

    def _neck(s):
        w = s.neck = s.neck_way()
        L = w.L
        s.spine(w, 12, 0, L - .02, name='n')
        rad = lambda q: THICK * (.90 + .14 * np.exp(-((q - L * .45) / .4) ** 2)) * (1 - .60 * smoothstep(q, L - .55, L))
        s.neck_rad = rad
        s.along(sweep(w, rad, -.05, L, int(L / .08), 18, tail=.10).brush(s.skin(.34, neck=True)), 'n')
        lames(s, w, rad, .10, 3, .30, name='n', size=.8)
        P, F = w.at(0.)
        s.F0 = np.array(F)
        s.put_head(P, F, 'body', .70, wears='swept', keen=True, pale=True)
        s.stance({'jaw': (0, 0, 0)})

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
                q['scale'] = (z, 1., z)
            out[f'{nm}{k}'] = q
        return out


def draft(m, **card):
    """A look at the figure before it has its clips."""
    m.clip('idle', 10, {0: {}, 10: {}}, loop=True)
    m.finish(ao=.35, ao_dist=.45, texture=1024, out=os.path.join(forge.ROOT, 'build', 'line'), card=None)
