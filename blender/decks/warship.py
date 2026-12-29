"""The new yard of the Starship deck: plain warships. No face, no eye. Hard-edged armoured hulls, real plating, one core of light, engines lit.

    h = keel([(y, top half width, z), ...])      facet hulls: planes with narrow bevels, no balloon
    slab(plan, z, thick)                         wings, fins, armour plates with a knife edge
    plating(...)                                 the painter: plates in courses, seams, wear on the edges, soot, small amber lights, ivory panels
Painter of a keel: t.x metres round the hull from the top, t.y along (world y), t.z the number of the facet (a fraction only on the bevels)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from starship import *
from starship import Ship, rbox, way
from forge import _stitch

NAVY = [(-1, '#28344e'), (-.4, '#28354f'), (.1, '#2a3957'), (.6, '#33476b'), (1, '#435b84')]
GUN = [(-1, '#2a303a'), (-.4, '#343c48'), (.1, '#465060'), (.6, '#5f6b7c'), (1, '#7a8798')]
IVORY = [(-1, '#8f8c8a'), (-.4, '#aba69e'), (.1, '#cec8bb'), (.6, '#e6e0d2'), (1, '#f2ecde')]
AMBER, ICE, ICE_HI, SOOT = '#ffb861', '#8cc8ff', '#eaf6ff', '#05070b'
HOT = 'glow:#a8d4ff'
WARM = 'glow:#ffb861'


# ================================================================ forms
def _round(poly, a, b):
    """Every corner of a closed outline becomes a narrow bevel (a) with a support point behind it (b), so that the planes stay plane in the light."""
    n, out, tag = len(poly), [], []
    for i in range(n):
        p, q, r = poly[i - 1], poly[i], poly[(i + 1) % n]
        for w, d, m in ((p, b, -.5), (p, a, -.5), (r, a, .5), (r, b, .5)):
            v = w - q
            L = np.linalg.norm(v)
            out.append(q + v / max(L, 1e-9) * min(d, L * .30 if d == a else L * .45))
            tag.append(i + (0 if m < 0 else 1))
    return np.array(out), np.array(tag, float) % n                          # the top plane is facet 0 on both of its edges


def keel(st, a=.010, b=.022, cx=0., soft=.02, cap=True):
    """st: rows (y, [(x, z), ...]) from bow to stern, the right half of the cross-section from the top down; mirrored to a closed ring. cx moves it aside."""
    ys = [s[0] for s in st]
    H = [np.asarray(s[1], float) for s in st]
    pos = [ys[0]]
    for i in range(1, len(ys) - 1):
        d = min(soft, (ys[i] - ys[i - 1]) * .25, (ys[i + 1] - ys[i]) * .25)
        pos += [ys[i] - 2 * d, ys[i] - d, ys[i] + d, ys[i] + 2 * d]
    pos.append(ys[-1])
    full = []
    for i in range(len(pos) - 1):
        n = max(1, int((pos[i + 1] - pos[i]) / .22))
        full += list(np.linspace(pos[i], pos[i + 1], n, endpoint=False))
    full.append(pos[-1])
    rings, own = [], []
    for y in full:
        h = np.stack([[np.interp(y, ys, [q[k][j] for q in H]) for j in range(2)] for k in range(len(H[0]))])
        poly = np.vstack([h, (h * [-1, 1])[::-1]])
        r, tag = _round(poly, a, b)
        per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([r, r[:1]]), axis=0), axis=1))])
        k = per[-1]
        v = np.minimum((per[:-1] - 0) % k, k - (per[:-1] % k))
        rings.append(np.stack([r[:, 0] + cx, np.full(len(r), y), r[:, 1]], 1))
        own.append(np.stack([v, np.full(len(r), y), tag], 1))
    g = _stitch(rings, cap is True, 50, own)
    if cap == 'stern':                                                      # open at the bow, closed behind
        n = len(rings[0])
        f = tuple(range(len(g.v) - n, len(g.v)))
        p = g.v[list(f)]
        g.f.append(f if np.cross(p, np.roll(p, -1, 0)).sum(0)[1] > 0 else f[::-1])
    return g.use('bone').surface('smooth').paint('#1b2840')


def _inset(p, d):
    n, out = len(p), []
    area = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    s = 1 if area > 0 else -1
    for i in range(n):
        a, b, c = p[i - 1], p[i], p[(i + 1) % n]
        u, v = unit(b - a), unit(c - b)
        n1, n2 = np.array([-u[1], u[0]]) * s, np.array([-v[1], v[0]]) * s
        m = n1 + n2
        out.append(b + m / max(m @ m, .35) * 2 * d if m @ m > 1e-6 else b + n1 * d)
    return np.array(out)


def slab(plan, z=lambda x, y: 0 * x, thick=.10, edge=.09):
    """A flat plate from its outline (x, y): a knife edge all round, plane above and below. z(x, y): its height (dihedral). Painter: t.x t.y in the plate, t.z 1 above, -1 below."""
    p = np.asarray(plan, float)
    th = thick if callable(thick) else (lambda x, y: 0 * x + thick)
    lay = [(0, 0), (.12, .12), (.88, .88), (1, 1), (1.16, 1)]
    v, own, f, n = [], [], [], len(p)
    for side in (1, -1):
        for d, h in lay:
            q = _inset(p, edge * d)
            x, y = q[:, 0], q[:, 1]
            v.append(np.stack([x, y, z(x, y) + side * h * th(x, y) / 2], 1)); own.append(np.stack([x, y, np.full(n, side * max(h, .05))], 1))
    k = len(lay)
    area = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    for s in range(2):
        for i in range(k - 1):
            for j in range(n):
                a, b = (s * k + i) * n + j, (s * k + i) * n + (j + 1) % n
                q = (a, b, b + n, a + n)
                f.append(q if (s == 0) == (area > 0) else q[::-1])
        c = tuple((s * k + k - 1) * n + j for j in range(n))
        f.append(c if (s == 0) == (area > 0) else c[::-1])
    g = Geo(np.vstack(v), f, sharp=50)
    g.p0 = np.vstack(own)
    return g.use('bone').surface('smooth').paint('#1b2840')


def upright(g, at, cant=0., side=1):
    """Stands a slab (x = height, y = along) up as a fin: cant degrees outwards."""
    c = np.radians(cant)
    x, y, z = g.v.T
    g.v = np.stack([side * (x * np.sin(c) + z * np.cos(c)), y, x * np.cos(c) - z * np.sin(c)], 1) + A(*at)
    if side < 0:
        pass
    vol = sum(np.dot(g.v[q[0]] - g.v.mean(0), np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])) for q in g.f)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def outward(g):
    """Turns every face outwards (for a closed part)."""
    c = g.v.mean(0)
    if sum(np.dot(g.v[q[0]] - c, np.cross(g.v[q[1]] - g.v[q[0]], g.v[q[2]] - g.v[q[0]])) for q in g.f) < 0:
        g.f = [q[::-1] for q in g.f]
    return g


def rail(path, sec, up=(0, 0, 1), a=.008, b=.018, cap=True):
    """A hard-edged beam along a path: sec is an outline [(side, up), ...] or a function k (0..1) -> outline. side points to the left of the way along the path.
    Painter: t.x metres round the outline, t.y metres along, t.z the number of the facet (fraction on the bevels)."""
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    rings, own = [], []
    for i in range(len(P)):
        s = unit(np.cross(up, T[i]))
        u = np.cross(T[i], s)
        r, tag = _round(np.asarray(sec(L[i] / L[-1]) if callable(sec) else sec, float), a, b)
        per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(r, axis=0), axis=1))])
        rings.append(P[i] + r[:, :1] * s + r[:, 1:] * u)
        own.append(np.stack([per, np.full(len(r), L[i]), tag], 1))
    return outward(_stitch(rings, cap, 50, own)).use('bone').surface('smooth').paint('#1b2840')


def way3(pts, n=24):
    """A smooth way through points."""
    return spline(np.asarray(pts, float), max(2, n // (len(pts) - 1)))


def box(w, h, k=.72):
    """An outline with cut corners for rail: w wide, h high."""
    w, h = w / 2, h / 2
    return [(-w * k, h), (w * k, h), (w, h * k), (w, -h * k), (w * k, -h), (-w * k, -h), (-w, -h * k), (-w, h * k)]


def knife_(w, h):
    """An outline with a sharp edge on both sides."""
    return [(-w / 2, 0), (0, h / 2), (w / 2, 0), (0, -h / 2)]


# ================================================================ paint
def courses(a, b, h=.30, l=.95, seed=0):
    """Plates laid in courses like brickwork with uneven joints -> (metres to the nearest joint, a number 0..1 for each plate, metres behind its front edge)."""
    r = np.floor(b / h)
    fr = lambda q: np.abs(np.sin(q) * 43758.5453) % 1
    off = fr((r + seed) * 12.9898) * l
    c = np.floor((a + off) / l)
    cut = .30 + .40 * fr((c * 7.3 + r * 3.1 + seed) * 4.137)                # most plates are cut once more
    u = (a + off) / l - c
    first = u < cut
    da = np.where(first, np.minimum(u, cut - u), np.minimum(u - cut, 1 - u)) * l
    db = np.minimum(b / h - r, 1 - (b / h - r)) * h
    k = fr((c * 2 + first + r * 57.1 + seed * 3.3) * 78.233)
    return np.minimum(da, db), k, np.where(first, u, u - cut) * l


def steel(t, a, b, scheme=NAVY, ivory=None, gun=None, h=.30, l=.95, seed=0, edge=None, line=.006, soot=None, lights=None, on=1.):
    """The hull in five steps: light from above, plates of slightly different steel, joints, wear and soot, a few small lights."""
    n = t.n[:, 2]
    t.paint(t.ramp(n, scheme))
    d, k, u = courses(a, b, h, l, seed)
    if gun is not None:
        t.paint(t.ramp(n, GUN), np.clip(gun, 0, 1))
    if ivory is not None:
        t.paint(t.ramp(n, IVORY), np.clip(ivory, 0, 1))
    t.shade(.16, (k < .30) * 1., '#1a2030').light(.07, (k > .74) * 1., '#b8c8e8')
    t.light(.10, t.soft(.016 - u) * t.soft(d - line) , '#cfe0ff')             # the front edge of every plate catches light
    t.shade(.62, t.soft(line - d), '#05070c').raise_(-.006, t.soft(line - d))
    m = (k > .50) & (k < .57) * (np.abs(n) > -1)                                               # one plate in ten carries a sunk field with ribs
    rv = t.soft(.0055 - np.hypot(d - .022, ((a + b) / .075 % 1 - .5) * .075))   # rivets along the joints
    t.light(.22, rv, '#cfe0ff')
    r = t.soft(d - .055) * m
    t.shade(.35, r, '#0a0e16').raise_(-.008, r)
    t.light(.20, r * t.soft(.006 - np.abs((a / .040) % 1 - .5) * .040 + .004), '#a8b8d0')
    t.shade(.40, t.hollow, '#0a1024')
    q = np.clip(t.noise(.10, seed + 5, 2, (a, b * 2.2, 0 * a), (6, 1, 1)) * .8 - .1, 0, 1)
    t.shade(.18, q, '#141414')                                              # streaks along the flight
    if soot is not None:
        t.shade(.75, np.clip(soot, 0, 1), '#0a0a0c')
    if edge is not None:                                                    # paint worn off the bevels
        w = np.clip(edge * (.55 + .6 * t.noise(.09, seed + 9, 2)), 0, 1)
        t.paint('#9aa6b8', w * .8)
    if lights is not None:
        t.paint(AMBER, np.clip(lights, 0, 1))
    return t


def bevels(t):
    """1 on the bevels of a keel, 0 on its planes."""
    f = t.z - np.floor(t.z)
    return np.clip(1 - np.abs(f - .5) * 2.05, 0, 1) ** .5


def dots(t, a, b, pitch=.07, r=.010, skip=.35, seed=0):
    """A row of small lights along a at b = 0, some of them dark."""
    i = np.floor(a / pitch)
    k = np.abs(np.sin((i + seed) * 91.17) * 43758.5453) % 1
    return t.soft(r - np.maximum(np.abs((a / pitch - i - .5) * pitch) * .55, np.abs(b))) * (k > skip)


def bronze(t):
    """Bare gun metal with heat at the end."""
    t.paint(t.ramp(t.n[:, 2], GUN))


# ================================================================ the ship
class War(Ship):
    def __init__(s, *a, **kw):
        super().__init__(*a, **kw)
        s.info['accent'] = '#9fd0ff'

    def barrel(s, at, r, L, d=(0, -1, 0), bone='ship', mirror=False, rings=3, seed=0, glow=True):
        """A gun: sleeve, long tube with cooling rings, a heavy muzzle with light deep inside. -> its muzzle."""
        at, d = A(*at), unit(d)
        q = [(0, 0), (r * 1.25, 0), (r * 1.30, .02 * L), (r * 1.30, .22 * L), (r * 1.02, .25 * L)]
        for i in range(rings):
            c = (.34 + .13 * i) * L
            q += [(r * .98, c - .022 * L), (r * 1.16, c - .016 * L), (r * 1.16, c + .016 * L), (r * .98, c + .022 * L)]
        q += [(r * .92, .80 * L), (r * 1.22, .83 * L), (r * 1.28, .86 * L), (r * 1.28, .97 * L), (r * 1.12, L), (r * .74, L), (r * .66, .93 * L), (r * .66, .80 * L), (0, .80 * L)]
        g = lathe([q[0]] + q[1:], 22, 1, 40)
        g.p0 = g.v.copy()

        def art(t):
            t.paint(t.ramp(t.n[:, 2], GUN))
            z = t.z / L
            w = np.degrees(np.arctan2(t.x, -t.y))
            t.shade(.6, t.soft(.006 - np.abs(np.abs((w / 60) % 1 - .5) - .5) * r) * (z < .25), '#05070c')
            t.paint(t.ramp(t.n[:, 2], IVORY), t.band(t.z, .115 * L, .05 * L))
            t.light(.18, (z > .80) * 1., '#cfe0ff').shade(.55, t.soft(.10 * L - (L - t.z)) * .6, '#0a0a0c')
            t.shade(.8, (np.hypot(t.x, t.y) < r * .72) * (z > .78), '#020305')
            t.shade(.4, t.hollow, '#0a1024')
        s.put(g.use('metal').surface('smooth').aim(at, d, (0, 0, 1)), bone, mirror, art)
        if glow:
            e = lathe([(r * .60, .83 * L), (r * .3, .82 * L), (0, .815 * L)], 16, 1, 180)
            s.add(e.use(HOT).paint(ICE).aim(at, d, (0, 0, 1)), bone, mirror=mirror)
        return at + d * L

    def drive(s, at, r, L=None, d=(0, 1, 0), bone='ship', plume=1., mirror=False):
        """An engine of steel petals round a white-blue fire."""
        L = L or r * 1.7
        at, d = A(*at), unit(d)
        g = lathe([(r * .80, 0), (r * 1.02, .04 * L), (r * 1.06, .30 * L), (r * 1.0, .34 * L), (r * 1.0, .48 * L), (r * 1.06, .52 * L), (r * .90, L), (r * .80, L * .985), (r * .86, .55 * L), (r * .70, .34 * L), (r * .66, .22 * L)], 28, 1, 40)
        g.p0 = g.v.copy()

        def art(t):
            t.paint(t.ramp(t.n[:, 2], GUN))
            k = np.arctan2(t.x, -t.y) / (2 * np.pi) * 14
            t.shade(.75, t.soft(.010 - np.abs((k % 1) - .5) * 2 * np.pi * r / 14 * -1 - np.pi * r / 14 + .010) * (t.z > .5 * L), '#05070c')
            e = np.clip((t.z / L - .55) / .45, 0, 1)
            t.paint(t.ramp(e, [(0, '#3a4048'), (.4, '#6b6258'), (.75, '#4a4a66'), (1, '#8fb0d8')]), (t.z > .53 * L) * .75)
            inn = np.hypot(t.x, t.y) < r * (.885 if True else 1) - 0
            t.paint(ICE, inn * (t.z > .3 * L) * .65)
        s.put(g.use('metal').surface('smooth').aim(at, d, (0, 0, 1)), bone, mirror, art)
        e = lathe([(r * .74, .30 * L), (r * .45, .26 * L), (r * .2, .30 * L), (0, .42 * L)], 24, 2, 180)
        q = np.hypot(e.v[:, 0], e.v[:, 1]) / (r * .74)
        e.col[:, :3] = np.stack([np.interp(q, (0, .5, 1), [rgb(c)[i] for c in ('#ffffff', '#d4ebff', '#4f9cff')]) for i in range(3)], 1)
        s.add(e.use(HOT).aim(at, d, (0, 0, 1)), bone, mirror=mirror)
        for side in ((1, -1) if mirror else (1,)):
            q = A(side, 1, 1)
            b = f'fx_jet{len(s.jets)}'
            o = at + d * .45 * L
            s.bone(b, o * q, (o + d * .3) * q, bone)
            for w, ln, c0, c1, a0 in ((.80, 5.2, '#4f9cff', '#2a5cd0', .34), (.52, 3.6, '#a8d8ff', '#4f9cff', .55), (.26, 2.2, '#ffffff', '#c8e6ff', .9)):
                z = np.linspace(0, 1, 8)
                h = lathe([(r * w * (1 - k) ** .75 * (1 + .18 * np.sin(k * 9)), r * ln * plume * k) for k in z[:-1]] + [(0, r * ln * plume)], 16, 1, 180)
                k = np.clip(h.v[:, 2] / (r * ln * plume), 0, 1)
                h.col[:, :3], h.col[:, 3] = mix(c0, c1, k), a0 * (1 - k) ** 1.2
                s.add(h.use('fx').aim(o * q, d * q, (0, 0, 1)), b)
            s.jets.append(b)

    def bubble(s, R, at=None, c='#9fc8f4'):
        k = len(s.parts)
        Ship.bubble(s, R, at, c)
        for g in s.parts[k + 1:]:
            g.col[:, :3] = rgb('#cfe6ff')

    def hoop(s, R, w, th, at, d, paint=None, bone='ship'):
        """A steel hoop with a slightly raised spine."""
        g = lathe([(R, -w), (R + th, -w), (R + th * 1.25, 0), (R + th, w), (R, w), (R, -w)], 36, 1, 30)
        s.put(g.use('metal').surface('smooth').aim(A(*at), unit(d), (0, 0, 1) if abs(unit(d)[2]) < .9 else (0, 1, 0)), bone, art=paint or (lambda t: t.paint(t.ramp(t.n[:, 2], GUN))))

    def core(s, at, R, bone='ship', cage=(0, 60, 120), warm=False, ring=True, d=(0, -1, 0)):
        """The one light of a ship: a sphere in a cage of steel."""
        at = A(*at)
        g = ball(R * .86, 24, 16).use(WARM if warm else HOT).move(*at)
        c = ('#a8541c', '#f0983c', '#ffd08a', '#fff4de') if warm else ('#2a6ad8', '#5aa8ff', '#a4d4ff', '#f4fbff')
        s.put(g, bone, art=lambda t: t.paint(t.ramp(-t.n[:, 1] * .9 + t.n[:, 2] * .25, [(-1, c[0]), (0, c[1]), (.55, c[2]), (.95, c[3])])))
        for a in cage:
            s.hoop(R * .93, R * .042, R * .085, at, (np.cos(np.radians(a)), 0, np.sin(np.radians(a))), None, bone)
        if ring:
            s.hoop(R * 1.02, R * .11, R * .15, at, d, None, bone)

    def turret(s, name, at, k=1., parent='ship', under=False, L=1.):
        """A low armoured house with two barrels on its own bone (turn it with rot z). -> the two muzzles."""
        at, q = A(*at), -1 if under else 1
        s.bone(name, at, at + A(0, -.3 * k, 0), parent)
        g = keel([(-.20, [(.09, .10), (.15, .07), (.16, -.02)]), (-.06, [(.12, .16), (.20, .12), (.22, -.02)]), (.16, [(.11, .15), (.19, .11), (.21, -.02)]), (.24, [(.08, .11), (.14, .08), (.16, -.02)])], a=.008, b=.017)
        g.v = g.v * A(1, 1, q) * k + at
        s.put(outward(g), name, art=lambda t: steel(t, t.y * k, t.x * k, NAVY, t.soft(t.y - .10), None, .3, .5, 41, bevels(t)))
        out = []
        for x in (.075, -.075):
            out.append(s.barrel(at + A(x * k, -.14 * k, .075 * q * k), .030 * k, .52 * k * L, bone=name, rings=1, glow=False))
        return out


def canopy(rows, frames, warm=True, bone='ship', a=.006, b=.012):
    """A faceted cockpit; rows as in keel, frames: y of the dark bars. -> (geometry, painter)"""
    y0, y1 = rows[0][0], rows[-1][0]
    c = [(0, '#ffe9c0'), (.35, '#ffd48e'), (.75, '#eda650'), (1, '#9a5a26')] if warm else [(0, '#f0f9ff'), (.35, '#b4dcff'), (.75, '#5a9cf0'), (1, '#28508c')]

    def glass(t):
        t.paint(t.ramp(np.clip((t.wy - y0) / (y1 - y0), 0, 1), c))
        t.paint('#0a0e16', np.maximum.reduce([t.soft(.011 - np.abs(t.wy - q)) for q in frames] + [bevels(t) ** 2]))
    return keel(rows, a=a, b=b, soft=.01).use(WARM if warm else HOT), glass


def worn(t):
    """The worn edge of a slab."""
    return np.clip(1 - np.abs(t.z) * 1.3, 0, 1) * .8


def glowline(m, pts, r, c='#d8eeff', soft_=2.6, n=60, bone='ship'):
    """A line of light: a hot core and a soft coat."""
    P = way3(pts, n) if len(pts) > 2 else np.asarray(pts, float)
    m.add(tube(P, r, 8, 1).use(HOT).paint(c), bone)
    for k, a in ((soft_ * .8, .22), (soft_ * 1.4, .08)):
        g = tube(P, r * k, 8, 1).use('fx').paint(ICE); g.col[:, 3] = a
        m.add(g, bone)


def through_(keys, frames):
    """Smooth values between keys {frame: (a, b, ...)}, one row for every frame asked for. It never swings past a key."""
    f = np.array(sorted(keys), float)
    y = np.array([np.atleast_1d(keys[q]) for q in sorted(keys)], float)
    h = np.diff(f)[:, None]
    d = np.diff(y, axis=0) / h
    m = np.zeros_like(y)
    if len(f) > 2:
        a, b = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
        same = d[:-1] * d[1:] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            m[1:-1] = np.where(same, (a + b) / (a / d[:-1] + b / d[1:]), 0)
    m[0], m[-1] = d[0], d[-1]
    x = np.asarray(frames, float)
    i = np.clip(np.searchsorted(f, x, 'right') - 1, 0, len(f) - 2)
    t = ((x - f[i]) / h[i, 0])[:, None]
    return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (3 * t ** 2 - 2 * t ** 3) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]


def course(K, L, way, bank=None, turns=0, nose=.7, extra=None, bone='ship', slow=.05, yaw=None):
    """A flown path, a key on every frame: way {frame: (x, y, z)}, bank {frame: degrees}. The nose follows the way (nose: how much of the climb it shows) and has gone
    round `turns` whole circles to its left at the end; where the ship hardly moves (slow, metres a frame) it keeps its heading. yaw {frame: degrees} sets the heading by hand;
    extra {frame: degrees} is added to the pitch, plus = nose down. bank=5 lays it into its own turns, that many degrees for each degree a frame."""
    F = np.arange(L + 1)
    P = through_({0: (0, 0, 0), L: (0, 0, 0), **way}, F)
    B = None if np.isscalar(bank) else through_({0: 0, L: 0, **(bank or {})}, F)[:, 0]
    E = through_({0: 0, L: 0, **(extra or {})}, F)[:, 0]
    V = np.gradient(P, axis=0)
    go = np.linalg.norm(V[:, :2], axis=1)
    if yaw is None:
        q = (go > slow) & (F > 0) & (F < L)
        h = np.unwrap(np.arctan2(V[q, 0], -V[q, 1]))
        h = h - 2 * np.pi * round(h[0] / (2 * np.pi))
        H = np.interp(F, np.r_[0, F[q], L], np.r_[0, h, 2 * np.pi * turns])
    else:
        H = np.radians(through_({0: 0, L: 360 * turns, **yaw}, F)[:, 0])
    X = -np.arctan2(V[:, 2], np.maximum(go, .12)) * nose
    w = np.array([.06, .24, .4, .24, .06])
    ease = lambda v: np.convolve(np.r_[v[0], v[0], v, v[-1], v[-1]], w, 'valid')
    H2, X2 = ease(H), ease(X)
    if B is None:
        B = ease(np.clip(np.degrees(np.gradient(H2)) * bank, -68, 68)) * np.clip(np.minimum(F, L - F) / 4, 0, 1)
    for f in range(1, L):
        K.setdefault(int(f), {})[bone] = dict(loc=tuple(P[f]), rot=(np.degrees(X2[f]) + E[f], B[f], np.degrees(H2[f])))
    return K


def where(m, p, pose, bone='ship'):
    """Where a point of the ship (at rest) lies in a pose dict(rot, loc)."""
    def R(r):
        (a, b, c) = np.radians(r)
        X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
        Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
        Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
        return Z @ Y @ X
    h = A(*m.bones[bone][0])
    return h + A(*pose.get('loc', (0, 0, 0))) + R(pose.get('rot', (0, 0, 0))) @ R(m._stance.get(bone, {}).get('rot', (0, 0, 0))) @ (A(*p) - h)


def look_(d):
    """The turn that points -Y along d."""
    d = unit(A(*d))
    return (np.degrees(np.arctan2(-d[2], np.hypot(d[0], d[1]))), 0, np.degrees(np.arctan2(d[0], -d[1])))


def bolt(m, name, R, L, c=('#f4faff', '#9fd0ff', '#3f7fe0'), parent='root'):
    """A dart of light that flies: its middle is the origin, its point looks along -Y. Send it with send()."""
    m.bone('fx_' + name, (0, 0, 0), (0, -.3, 0), parent)
    for w, l, col, a in ((1., 1., c[2], .42), (.66, .86, c[1], .75), (.34, .66, c[0], .98)):
        z = np.array([-.5, -.42, -.28, -.05, .2, .5]) * L * l - (1 - l) * L * .30
        g = lathe([(max(r, 0) * R * w, q) for r, q in zip((0, .62, 1, .80, .42, 0), z)], 8, 1, 180)
        g.paint(col); g.col[:, 3] = a * (1 - .75 * smoothstep(g.v[:, 2], 0, .5 * L))
        g.v = np.stack([g.v[:, 0], g.v[:, 2], -g.v[:, 1]], 1)
        m.add(g.use('fx'), 'fx_' + name)


def send(K, name, way, size=None):
    """The flight of a bolt, a key on every frame: way {frame: (x, y, z)}; size {frame: scale}, else it is there from the first key to the last."""
    a, b = min(way), max(way)
    F = np.arange(a, b + 1)
    P = through_(way, F)
    V = np.gradient(P, axis=0)
    S = through_(size, F)[:, 0] if size else np.where(F == a, .35, 1.)
    K.setdefault(a - 1, {})['fx_' + name] = dict(loc=tuple(P[0]), rot=look_(V[0]), scale=HID)
    for f, p, v, k in zip(F, P, V, S):
        K.setdefault(int(f), {})['fx_' + name] = dict(loc=tuple(p), rot=look_(v), scale=float(k) or HID)
    K.setdefault(b + 1, {})['fx_' + name] = dict(loc=tuple(P[-1]), rot=look_(V[-1]), scale=HID)


def torn(m, name, at, h, r, n=7, c=('#fff0c8', '#ffb347', '#e0531c'), seed=0):
    """A burst that rises from the ground in torn ribbons of its own fire. Key it with (wide, high, wide)."""
    at = A(*at)
    m.bone('fx_' + name, at, at + A(0, 0, .3), 'root')
    rs = np.random.RandomState(seed)
    for i in range(n):
        a = 2 * np.pi * (i + rs.uniform(-.25, .25)) / n
        d, k = A(np.cos(a), np.sin(a), 0), (1., .62, .84)[i % 3] * rs.uniform(.9, 1.1)
        P = way3([at + d * r * .10, at + d * r * .34 + A(0, 0, h * .30 * k), at + d * r * .72 * k + A(0, 0, h * .72 * k), at + d * r * (1.05 if i % 2 else .62) * k + A(0, 0, h * k)], 7)
        q = np.linspace(0, 1, len(P))
        w = (r * .27 * k * np.sin(np.pi * np.clip(q * .82 + .14, 0, 1)) ** .8 + .004)[:, None]
        side = A(-d[1], d[0], 0)
        v = np.stack([P - side * w, P + d * w * .35, P + side * w], 1).reshape(-1, 3)      # a leaf of fire with a fold down its middle
        g = Geo(v, [(3 * j + e, 3 * j + e + 1, 3 * j + e + 4, 3 * j + e + 3) for j in range(len(P) - 1) for e in (0, 1)], mat='fx', sharp=180).paint(c[0])
        z = np.clip((g.v[:, 2] - at[2]) / h, 0, 1)
        for j in range(3):
            g.col[:, j] = np.interp(z, (0, .35, 1), [rgb(q)[j] for q in c])
        g.col[:, 3] = .95 - .35 * z
        m.add(g, 'fx_' + name)


def enter(m, L, way, more=None, **kw):
    """summon, a way of its own for each ship: way {frame: (y, z, pitch[, bank, yaw])}, how far from home and how it is turned, a key on every frame; more {bone: {frame: (x, y, z, pitch, bank, yaw, size)}}
    the same for parts, from their own place. Pitch: plus = nose down. On frame 0, which nobody sees, it is a speck at home: a clip that begins high up would be played like a fall, ever faster (arrival() in game/motion.js)."""
    pad = lambda v, n, d: tuple(v) + d[len(v):n]
    P = through_({L: (0,) * 5, **{f: pad(v, 5, (0,) * 5) for f, v in way.items()}}, range(L + 1))
    K = {f: {'ship': dict(loc=(0, y, z), rot=(p, b, w))} for f, (y, z, p, b, w) in enumerate(P) if f < L}
    for b, t in (more or {}).items():
        end = (0, 0, 0, 0, 0, 0, 1)
        for f, (x, y, z, p, r, w, k) in enumerate(through_({L: end, **{f: pad(v, 7, end) for f, v in t.items()}}, range(L + 1))):
            K.setdefault(f, {})[b] = dict(loc=(x, y, z), rot=(p, r, w), scale=float(k))
    K[0] = {'ship': dict(scale=.02)}
    m.fly('summon', L, K, **kw)
    return K
