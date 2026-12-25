"""Marchipane, the Seven-Tier Castle: a gentle marzipan tortoise that carries a wedding-cake castle.

Sets the look of the Candy deck. Three things make the material: fat glossy frosting with a round lip (`glaze`, `drape`), piping with
turned ridges in even rows (`kiss`, `rope`), and warm sugar-glass windows. Every tier rides on its own bone, so that the cake can
wobble. The motion is written as functions of time and keyed on every frame, the feet are planted by the kit.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

TAU = 2 * math.pi
A = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
ROSE, PINK, SOFT, PALE = '#fb7db0', '#ff95c1', '#ffb0d1', '#ffd3e4'      # glaze, sponge, fondant, light fondant
CREAM0, CREAM1 = '#ffd9d2', '#fffaf2'
DEEP = '#f4629d'                                                          # the poured glaze
RED0, RED1 = '#8c0420', '#e8143c'
WAF0, WAF1, WAF2 = '#c98238', '#eeb868', '#ffdca0'
MINT0, MINT1 = '#3fc7a4', '#a4f2da'
CHOC = '#7a2f4a'
WINDOW = 'glow:#ffc861'


class Cake(Monster):
    def add(s, geo, *a, **kw):
        if geo.surf is None:
            geo.surface('smooth', 1, .5)
        return super().add(geo, *a, **kw)

    def _textures(s, *a, **kw):
        fx = [o for o in bpy.data.objects if o.name.endswith('_fx')]
        for o in fx:
            o.hide_render = True
        super()._textures(*a, **kw)
        for o in fx:
            o.hide_render = False

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Cake('torteron', 'Marchipane, the Seven-Tier Castle', deck='Candy', role='ace', attribute='EARTH', type='Beast', level=8,
         atk=2700, defense=3000, accent='#ff8fc0', range='ranged',
         lore='It was baked for the wedding of two kingdoms that went to war before the cake was cut. It has carried the feast ever since, '
              'and no guest who raised a fork against it has been seen again.')

# ================================================================ tools


def sheet(P, closed=True, out=None, sharp=180):
    """Rows of points -> quads. closed: each row is a loop. out: a point the faces must look away from."""
    P = np.asarray(P, float)
    n, k = P.shape[:2]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k if closed else k - 1)]
    g = Geo(P.reshape(-1, 3), f, sharp=sharp)
    if out is not None:
        q = g.v[np.array(g.f)]
        d = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
        if np.sum(d * (q.mean(1) - np.asarray(out, float))) < 0:
            g.f = [x[::-1] for x in g.f]
    return g


def join(gs):
    o = gs[0].copy()
    for g in gs[1:]:
        o = o + g
    return o


def rowcol(g, cols):
    """One colour for each row of a sheet."""
    c = np.array([rgb(x) for x in cols])
    g.col[:, :3] = np.repeat(c, len(g.v) // len(c), 0)
    return g


class Oval:
    """An ellipse walked at even speed: at(u) for u in 0..1 gives points and outward normals. u = 0 is the front."""

    def __init__(s, rx, ry):
        s.rx, s.ry = rx, ry
        a = np.linspace(0, TAU, 1441)
        p = np.stack([rx * np.sin(a), -ry * np.cos(a)], 1)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        s.len, s.a, s.d = d[-1], a, d / d[-1]

    def at(s, u, off=0.0):
        u = np.asarray(u, float) % 1.0
        a = np.interp(u, s.d, s.a)
        p = np.stack([s.rx * np.sin(a), -s.ry * np.cos(a)], -1)
        n = np.stack([np.sin(a) / s.rx, -np.cos(a) / s.ry], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        return p + n * np.asarray(off, float)[..., None], n

    def put(s, g, u, z, off=0.0, lean=0.0):
        """Stand a part on the wall at u, its front (-Y) looking out. lean tips its top outwards, degrees."""
        p, n = s.at(u, off)
        k = math.radians(lean)
        up = (n[0] * math.sin(k), n[1] * math.sin(k), math.cos(k))
        return g.copy().aim((p[0], p[1], z), up, (n[0], n[1], 0))


def turned(o, prof, seg, cols=None, sharp=180):
    """A lathe on an oval: prof is [(distance out from the oval, z)]."""
    u = np.arange(seg) / seg
    P = []
    for d, z in prof:
        p, _ = o.at(u, d)
        P.append(np.column_stack([p, np.full(seg, z)]))
    g = sheet(P, True, (0, 0, np.mean([z for _, z in prof])), sharp)
    return rowcol(g, cols) if cols else g


def kiss(r=.07, h=.11, k=6, per=2, turn=.55, amp=.13, rows=None):
    """A piped dollop: turned ridges that run into a soft point."""
    n = k * per
    a = np.arange(n) * TAU / n
    P = []
    prof = rows or ((0, .85), (.14, 1.0), (.36, .92), (.60, .60), (.82, .27))
    for t, q in prof:
        rad = r * q * (1 + amp * (1 - .5 * t) * np.cos(k * a))
        b = a + turn * TAU * t / 2
        P.append(np.stack([rad * np.cos(b), rad * np.sin(b), np.full(n, t * h)], 1))
    P.append(np.tile(A(0, 0, h), (n, 1)) + .004 * np.stack([np.cos(a), np.sin(a), 0 * a], 1))
    g = sheet(P, True, (0, 0, h * .35))
    g.col[:, :3] = mix(CREAM0, CREAM1, np.clip(.35 + .5 * np.cos(np.tile(k * a, len(P))) + g.v[:, 2] / h * .4, 0, 1))
    return g.use('bone')


def rope(path, r, lobes=4, turns=10, per=2, closed=False, up=(0, 0, 1), c0=CREAM0, c1=CREAM1, amp=.16):
    """Piping: a cord with ridges wound round it. r: one radius or one for each point."""
    p = np.asarray(path, float)
    n, k = len(p), lobes * per
    r = np.broadcast_to(np.asarray(r, float), n)
    t = (np.roll(p, -1, 0) - np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    if closed:
        side = np.cross(t, np.asarray(up, float))
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        S = side
    else:
        s0 = np.cross(t[0], up)
        s0 = unit(s0) if np.linalg.norm(s0) > 1e-3 else unit(np.cross(t[0], (1, 0, 0)))
        S = []
        for q in t:
            s0 = unit(s0 - q * s0.dot(q))
            S.append(s0)
        S = np.array(S)
    U = np.cross(S, t)
    a = np.arange(k) * TAU / k
    P, C = [], []
    for i in range(n):
        b = a + TAU * turns * i / (n if closed else n - 1)
        w = .5 + .5 * np.cos(lobes * a)
        rad = r[i] * (1 - amp + 2 * amp * w)
        P.append(p[i] + np.outer(np.cos(b) * rad, S[i]) + np.outer(np.sin(b) * rad, U[i]))
        C.append(w)
    if closed:
        # The seam: the cord must come back turned by a whole ridge.
        assert abs(turns * lobes - round(turns * lobes)) < 1e-6
        sh = int(round(turns * k)) % k
        P.append(np.roll(P[0], -sh, 0))
        C.append(np.roll(C[0], -sh))
    g = sheet(P, True)
    mids = np.repeat(np.vstack([p, p[:1]])[:len(P) - 1], k, 0)
    q = g.v[np.array(g.f)]
    if np.sum(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]) * (q.mean(1) - mids)) < 0:
        g.f = [x[::-1] for x in g.f]
    if closed:                                  # weld
        last = (len(P) - 1) * k
        remap = lambda i: (i - last + sh) % k if i >= last else i
        g = Geo(g.v[:last], [tuple(remap(i) for i in x) for x in g.f], g.col[:last], sharp=180)
        C = C[:-1]
    g.col[:, :3] = mix(c0, c1, smoothstep(np.concatenate(C), 0, .7))
    return g.use('bone')


def hoop(o, z, off, r, lobes=4, pitch=.16, n=None, **kw):
    """Piping all round an oval."""
    turns = round(o.len / pitch / lobes * lobes) / lobes
    n = n or int(o.len / pitch * 1.3)
    p, _ = o.at(np.arange(n) / n, off)
    return rope(np.column_stack([p, np.full(n, z)]), r, lobes, turns, closed=True, **kw)


XS = A(0, .15, .27, .345, .5, .655, .73, .85)                              # samples in one pitch of the hem: close where a drop bends


def drops(n, long):
    """A hem of n round drops: places u, and how far each point hangs (0..1)."""
    u = ((np.arange(n)[:, None] + XS) / n).ravel()
    x = np.minimum(XS, 1 - XS)
    b = np.sqrt(np.maximum(1 - (x / .36) ** 2, 0))
    j = np.arange(n)[:, None] + (XS > .5)
    L = np.array([[long[int(q) % n % len(long)] for q in row] for row in j])
    return u, (b * L).ravel(), np.tile(b, n)


def glaze(o, z, n, base, amp, th=.035, inner=.2, long=(1, .55, .8, .5), c=(DEEP, ROSE), skip=None):
    """Frosting poured over the edge of a tier: a flat top, a round shoulder, and drops of even width along the hem."""
    u, l_, b = drops(n, long)
    N = len(u)
    L = base + amp * l_
    if skip is not None:
        L = L * (1 - skip(u)) + base * .6 * skip(u)
    fat = .4 + .6 * b
    rows = [(-inner, .2, 0), (-inner * .5, .8, 0), (-.035, .95, 0), (.35, .55, 0), (.9, -.25, .04), (1, 0, .30), (1.20, 0, .72), (1.10, 0, .93), (.35, 0, 1.0), (-.6, 0, .97)]
    P = []
    for i, (d, up, l) in enumerate(rows):
        if i < 3:
            p, _ = o.at(u, d)
            zz = z + up * th
        else:
            p, _ = o.at(u, d * th * (1 if i < 6 else (.75 + .45 * fat)))
            zz = z + up * th - l * L
        P.append(np.column_stack([p, np.broadcast_to(zz, N)]))
    g = sheet(P, True, (0, 0, z - .2))
    g.col[:, :3] = mix(c[0], c[1], np.repeat([1, 1, 1, .9, .7, .45, .25, .1, 0, 0], N))
    return g.use('gem', 180)


def cherry(r=.2, stem=True, half=False, seg=24):
    """A glazed cherry with a dimple; its stem leans. Origin at its centre (half: at the cut)."""
    t = np.linspace(0 if half else -math.pi / 2 + .001, math.pi / 2, 9 if half else 14)
    rr = np.cos(t) * (1 + .05 * np.sin(2 * t))
    zz = np.sin(t) - .16 * np.exp(-(rr / .28) ** 2) * (t > 0)
    a = np.arange(seg) * TAU / seg
    g = sheet([np.stack([max(x, .004) * r * np.cos(a), max(x, .004) * r * np.sin(a), np.full(seg, z * r)], 1) for x, z in zip(rr, zz)], True, (0, 0, .1 * r))
    g.grad(RED0, RED1, 'z', -r * .9, r * .45).use('gem', 180)
    out = [g]
    if stem:
        s = tube([(0, 0, .80 * r), (.03 * r, .05 * r, 1.25 * r), (.22 * r, .16 * r, 1.75 * r), (.42 * r, .2 * r, 2.05 * r)], [.075 * r, .06 * r, .06 * r, .10 * r], 8, 4)
        out.append(s.grad('#5d8f2e', '#a8d45c').use('bone', 180))
    return out


def arch(w, h, n=7):
    """Outline of a round-headed window: from the lower left, up and over to the lower right."""
    r = w / 2
    a = np.linspace(math.pi, 0, n)
    return np.vstack([[(-r, 0)], [(-r, (h - r) * .5)], np.stack([r * np.cos(a), h - r + r * np.sin(a)], 1), [(r, (h - r) * .5)], [(r, 0)]])


def window(w=.15, h=.26, fr=.018):
    """Sugar glass with light behind it, in a cream frame. Front to -Y, foot at z = 0."""
    o = arch(w, h)
    pane = plate(np.vstack([o, [(0, 0)]]), .02, .018, 2)
    pane.grad('#ff9a3c', '#fff0a8', 'z', 0, h).use(WINDOW)
    q = spline(np.vstack([o[:1] - (0, 0), o, o[-1:]])[1:-1], 1)
    f = tube([(x, -.012, z) for x, z in q], fr, 6, 1, 'flat', up=(0, 1, 0)).paint(CREAM1).use('bone', 180)
    sill = tube([(-w * .68, -.02, 0), (0, -.022, 0), (w * .68, -.02, 0)], fr * 1.35, 6, 1).paint(CREAM1).use('bone', 180)
    bar = tube([(0, -.034, .01), (0, -.036, h * .5), (0, -.026, h - .01)], fr * .55, 4, 1, 'flat').paint(CREAM1).use('bone', 180)
    cross = tube([(-w * .47, -.022, h * .52), (0, -.036, h * .52), (w * .47, -.022, h * .52)], fr * .55, 4, 1, 'flat').paint(CREAM1).use('bone', 180)
    return pane, f + sill + bar + cross


def roll(r, h, lobes=2, turns=2.2, seg=8, rows=14):
    """A rolled wafer: the sheet's edge winds up the outside; the paint follows the mesh, so the border is crisp."""
    n = lobes * seg
    a = np.arange(n) * TAU / n
    q = np.array([1.045, 1.05, 1.05, 1.045, .99, .985, .985, .99])
    c = [WAF2, WAF1, WAF1, WAF2, SOFT, PINK, PINK, SOFT]
    P, C = [], []
    for t in np.linspace(0, 1, rows):
        b = a + TAU * turns * t
        rad = r * np.tile(q, lobes)
        P.append(np.stack([rad * np.cos(b), rad * np.sin(b), np.full(n, h * t)], 1))
        C += c * lobes
    g = sheet(P, True, (0, 0, h / 2))
    g.col[:, :3] = [rgb(x) for x in C]
    return g.use('bone', 180)


def cube(s, c=CREAM1, taper=.94):
    return block((s * 1.7, s * .85, s), taper, s * .2, 1).paint(c).use('bone', 60)


# ================================================================ skeleton
Z = [.80, 1.22, 1.64, 2.00, 2.36, 2.66, 2.92, 3.16]                       # foot of every tier, and the top
OV = [Oval(*q) for q in ((1.32, 1.50), (1.08, 1.21), (.88, .97), (.69, .75), (.52, .55), (.385, .395), (.275, .275))]

m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('body', (0, 0, .62), (0, 0, .95), 'root')
NECK = [A(0, -.95, .86), A(0, -1.42, .94), A(0, -1.76, 1.20), A(0, -1.90, 1.52)]
necks = m.chain('neck', NECK, 'body')
HC = A(0, -2.02, 1.72)                                                     # centre of the skull
m.bone('head', NECK[-1], HC + (0, -.1, .4), 'neck3')
m.chain('tail', [(0, 1.25, .80), (0, 1.62, .74), (0, 1.90, .82), (0, 2.08, 1.02)], 'body')
for q, y, s in (('f', -1, 1), ('b', 1, .96)):
    m.bone(f'{q}leg1.L', (.80, y * .84, .84), (1.12, y * 1.00, .52), 'body')
    m.bone(f'{q}leg2.L', (1.12, y * 1.00, .52), (1.13, y * 1.02, .17), f'{q}leg1.L')
    m.bone(f'{q}foot.L', (1.13, y * 1.02, .17), (1.13, y * 1.02 - .28, .06), f'{q}leg2.L')
par = 'body'
for i in range(7):
    par = m.bone(f'tier{i + 1}', (0, 0, Z[i]), (0, 0, Z[i + 1]), par)
TWU = (.125, .375)                                                         # corner towers, on the first ledge
for n, u in zip('fb', TWU):
    p, _ = OV[0].at(u, -.17)
    m.bone(f'tower_{n}.L', (p[0], p[1], Z[1]), (p[0], p[1], 2.4), 'tier1')
EYE, EYD, ER = HC + (.255, -.255, .085), unit((.62, -.78, .10)), .158
m.bone('lid.L', EYE, EYE + (.1, 0, 0), 'head')
m.bone('brow.L', EYE + (0, 0, .22), EYE + (.1, 0, .22), 'head')
m.mirror_bones()
for i in range(6):
    a = TAU * (i + .5) / 6
    d = A(math.sin(a), -math.cos(a), 0)
    m.bone(f'petal{i}', d * .25 + (0, 0, Z[6] + .02), d * .25 + (0, 0, Z[7]), 'tier7')
m.bone('gun', (0, 0, 2.80), (0, 0, 3.10), 'tier6')
CH = A(0, 0, 3.285)
m.bone('cherry', CH, CH + (0, 0, .2), 'tier7')

# ================================================================ the tortoise: marzipan
SK0, SK1, SK2 = '#fb92bb', '#ffaccd', '#ffe0e6'
parts = [ball((1.10, 1.26, .34), 28, 14).move(0, 0, .80)]
for s in (1, -1):
    for y in (-1, 1):
        parts.append(tube([(s * .74, y * .78, .92), (s * 1.02, y * .95, .66), (s * 1.12, y * 1.01, .36), (s * 1.13, y * 1.02, .14)], [.36, .36, .315, .34], 20, 5))
        parts.append(ball((.375, .40, .20), 20, 12).move(s * 1.13, y * 1.02 - .05, .13))
parts.append(tube([(0, 1.05, .80), (0, 1.62, .74), (0, 1.90, .82), (0, 2.06, 1.00)], [.34, .22, .15, .10], 16, 5))
body = fuse([p.paint(SK1) for p in parts], voxel=.093, smooth=5, tris=10 ** 6)
body.v[:, 2] = np.where(body.v[:, 2] < .05, .05 - .05 * np.tanh((.05 - body.v[:, 2]) / .05), body.v[:, 2])
body.grad(SK0, SK1, 'z', .02, .62)
body.tint(SK2, lambda v, n: smoothstep(-n[:, 2], .3, .8) * smoothstep(v[:, 2], .3, .5))
legs = [f'{q}{b}{s}' for q in 'fb' for b in ('leg1', 'leg2', 'foot') for s in ('.L', '.R')]
m.add(body.use('skin', 180), bones=['body', 'tail1', 'tail2', 'tail3'] + legs, power=5)
m.add(kiss(.17, .30, 7, 2, .8).aim((0, 2.03, .95), (0, .45, 1)), 'tail3')

for y in (-1, 1):
    foot = A(1.13, y * 1.02 - .05, 0)
    for j, a in enumerate((-58, -20, 18, 56)):                             # white chocolate toenails
        d = A(math.sin(math.radians(a + 8)), -math.cos(math.radians(a + 8)), 0)
        n = ball((.096, .070, .105), 10, 8)
        n.grad('#ffe3b8', '#fffdf4', 'z', -.08, .06)
        k = 1 / math.hypot(d[0] / .375, d[1] / .40)
        m.add(n.aim(foot + d * k * .94 + (0, 0, .098), (d[0] * -.25, d[1] * -.25, 1), d).use('bone', 180), f'{"f" if y < 0 else "b"}foot.L', mirror=True)
bv = BVHTree.FromPolygons([tuple(p) for p in body.v], body.f)


def cast(tree, o, d, far=9):
    """From outside at o + d * far back towards o: point and normal on the skin."""
    d = unit(d)
    h = tree.ray_cast(Vector(np.asarray(o, float) + d * far), Vector(-d))
    return (np.array(h[0]), np.array(h[1])) if h[0] is not None else (np.asarray(o, float), d)


# Fondant scales: two even rows of round tiles down the front and side of each leg.
for y in (-1, 1):
    nm = 'f' if y < 0 else 'b'
    for row, (z, cnt, sz) in enumerate(((.62, 3, .115), (.42, 4, .105))):
        ax = A(1.03 + .09 * row, y * (.955 + .055 * row), z)
        for j in range(cnt):
            a = math.radians(48 * (j - (cnt - 1) / 2) + (38 if y < 0 else 105))
            p, n = cast(bv, ax, (math.sin(a), -math.cos(a), .0), .8)
            t = ball((sz, sz * .34, sz * 1.05), 12, 7).paint(PINK).tint(SOFT, lambda v, n_: smoothstep(v[:, 2], -.02, .10))
            m.add(t.aim(p - n * .004, (0, 0, 1), n).use('bone', 180), f'{nm}leg{1 if row == 0 else 2}.L', mirror=True)

# Neck and head: one skin.
skull = [tube([(0, -.70, .86), *NECK[1:3], (0, -1.93, 1.55), HC], [(.34, .30), (.30, .27), (.255, .235), (.25, .24), (.27, .26)], 20, 6),
         ball((.415, .400, .385), 28, 18).move(*HC),
         ball((.315, .275, .220), 24, 14).move(0, HC[1] - .265, HC[2] - .125),
         ball((.20, .15, .13), 20, 12).move(0, HC[1] - .42, HC[2] - .095)]
for s in (1, -1):
    skull.append(ball((.17, .18, .16), 16, 10).move(s * .245, HC[1] - .14, HC[2] - .145))      # cheeks
    skull.append(ball((.18, .18, .17), 16, 10).move(s * .225, HC[1] - .185, HC[2] + .10))     # brow and socket
head = fuse([p.paint(SK1) for p in skull], voxel=.049, smooth=5, tris=10 ** 6)
head.grad(SK0, SK1, 'z', .75, 1.5)
head.tint(SK2, lambda v, n: smoothstep(-n[:, 1] - .3 * n[:, 2], .15, .85) * smoothstep(v[:, 2], 1.62, 1.35) * smoothstep(abs(v[:, 0]), .24, .10))
head.tint(SK2, lambda v, n: smoothstep(np.linalg.norm((v - (HC + (0, -.38, -.10))) / (.30, .3, .20), axis=1), 1.0, .55))
for s in (1, -1):
    head.tint('#ff6f9f', lambda v, n: .22 * smoothstep(np.linalg.norm(v - (HC + (s * .36, -.24, -.15)), axis=1), .135, .04))
m.add(head.use('skin', 180), bones=['neck1', 'neck2', 'neck3', 'head'], power=5)
hv = BVHTree.FromPolygons([tuple(p) for p in head.v], head.f)

# The smile, and two nostrils.
MC = HC + (0, -.16, -.14)
q = []
for t in np.linspace(-1, 1, 21):
    a, e = 62 * t, -9 + 3 * abs(t) ** 2 - 5 * abs(t) ** 6
    p, n = cast(hv, MC, (math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))), 1.5)
    q.append(p + n * .001)
m.add(tube(q, [.006] + [.013] * 19 + [.006], 8, 2).paint('#b5336a').use('bone', 180), 'head')
p, n = cast(hv, MC, (.13, -1, .19), 1.5)
m.add(ball((.020, .012, .026), 12, 8).aim(p, (.35, 0, 1), n).paint('#b5336a').use('bone', 180), 'head', mirror=True)

# Eyes: one ball with painted rings, a lid that can close, a fat lower lid.
def eyeball(R):
    th = [0, .20, .36, .47, .50, .60, .74, .82, .86, 1.1, 1.5, 2.0, 2.6]
    co = ['#2a0a1c'] * 4 + ['#ffc24a', '#f08a2e', '#c2481e', '#7a1f1a', '#fffdf8', '#fffdf8', '#fff4ee', '#ffe6e6', '#ffe6e6']
    a = np.arange(24) * TAU / 24
    return rowcol(sheet([np.stack([R * max(math.sin(t), .01) * np.cos(a), R * max(math.sin(t), .01) * np.sin(a), np.full(24, R * math.cos(t))], 1) for t in th], True, (0, 0, 0)), co).use('gem', 180)


def lidcup(R, lip, reach=92, n=24):
    """Half a hollow ball about +Z, with a round lip."""
    th = [2, 18, 36, 54, 70, 82, reach]
    pr = [(R * math.sin(math.radians(t)), R * math.cos(math.radians(t))) for t in th]
    e = math.radians(reach)
    d, u_ = A(math.sin(e), math.cos(e)), A(math.cos(e), -math.sin(e))
    c = d * R
    pr += [tuple(c + d * lip * x + u_ * lip * y) for x, y in ((.55, .15), (.75, .75), (.35, 1.25), (-.35, 1.15), (-.9, .4))]
    a = np.arange(n) * TAU / n
    return sheet([np.stack([r * np.cos(a), r * np.sin(a), np.full(n, z)], 1) for r, z in pr], True, (0, 0, 0))


m.add(eyeball(ER).aim(EYE, EYD, (0, 0, -1)), 'head', mirror=True)
side = unit(np.cross(EYD, (0, 0, 1)))
upv = np.cross(side, EYD)
for x, y, r in ((-.040, .036, .022), (.040, -.046, .011)):
    p = EYD * math.sqrt(ER ** 2 - x * x - y * y) + side * x + upv * y
    m.add(ball(r, 12, 8).scale(1, 1, .5).aim(EYE + p, p).paint('#ffffff').use('glow:#ffffff'), 'head')
    f = A(-1, 1, 1)
    p2 = EYD * f * math.sqrt(ER ** 2 - x * x - y * y) + side * f * -x + upv * y
    m.add(ball(r, 12, 8).scale(1, 1, .5).aim(EYE * f + p2, p2).paint('#ffffff').use('glow:#ffffff'), 'head')
lid = lidcup(ER * 1.10, .020).aim(EYE, unit(upv * .80 - EYD * .34 + side * .42), side)
m.add(lid.paint(SK1).tint(PINK, lambda v, n: smoothstep((v - EYE) @ EYD, .02, .12) * .5).use('skin', 180), 'lid.L', mirror=True)
m.add(lidcup(ER * 1.07, .016).aim(EYE, unit(-upv * .76 - EYD * .66), side).paint(SK1).use('skin', 180), 'head', mirror=True)

# Frosting on the head: it follows the skull and runs down in drops.
def drape(tree, c, hem, rows, th):
    """Frosting over a head: rays from c, polar angle up to hem(a), thickness th, a round lip."""
    a, H = hem()
    H = np.radians(H)
    P = []
    for t, k in rows:
        row = []
        for q, h in zip(a, H):
            e = h * t
            d = A(math.sin(e) * math.sin(q), -math.sin(e) * math.cos(q), math.cos(e))
            p, n = cast(tree, c, d, 1.2)
            row.append(p + (d * .6 + unit(p - c) * .4) * th * k)
        P.append(row)
    return sheet(P, True, c)


def hem():
    u, l_, _ = drops(12, (1.0, .45, .75, .45))
    a = u * TAU
    front = np.exp(-((((a + math.pi) % TAU) - math.pi) / .8) ** 2)
    return a, 50 - 7 * front + 17 * l_ * (1 - .25 * front)


cap = drape(hv, HC + (0, .05, 0), hem, [(.03, 1), (.25, 1), (.5, 1), (.7, 1), (.84, 1.1), (.93, 1.15), (.985, .8), (1.0, .25), (.985, -.5)], .034)
m.add(cap.grad(ROSE, PINK, 'z', HC[2] + .08, HC[2] + .34).use('gem', 180), 'head')
top = cast(hv, HC, (0, .10, 1), 1.2)[0]
for i in range(7):                                                         # a small crown of piping with one drop of gel
    a = TAU * i / 7
    p, n = cast(hv, HC + (0, .04, 0), (.38 * math.sin(a), -.38 * math.cos(a) + .06, 1), 1.2)
    m.add(kiss(.056, .105, 6, 2).aim(p + n * .026, n + A(0, 0, .5)), 'head')
m.add(ball((.075, .075, .07), 18, 12).move(*top + (0, 0, .04)).grad(MINT0, MINT1).use('gem', 180), 'head')
# Piped eyebrows and a little beard: an old gentleman.
q = [EYE + side * x * .20 + upv * (.165 + .055 * math.cos(x * 1.5) - .060 * x) + EYD * (.045 - .045 * x * x) for x in np.linspace(-1, .95, 12)]
m.add(rope(q, .036 * np.array([.35, .7, .95, 1.05, 1.1, 1.1, 1.05, 1, .9, .72, .5, .2]), 4, 1.6), 'brow.L', mirror=True)
for x, r, h in ((0, .070, .20), (.082, .052, .135), (-.082, .052, .135)):
    p, n = cast(hv, MC, (x * 4, -.62, -1), 1.5)
    m.add(kiss(r, h, 6, 2, .9).aim(p - n * .01, (x * 1.6, -.28, -1)), 'head')

# ================================================================ the castle
base = Oval(1.32, 1.50)
# Cake board: a paper doily with a scalloped edge.
N, sc = 34, 4
u = np.arange(N * sc) / (N * sc)
b = np.abs(np.sin(np.pi * u * N)) ** .7
P = []
for d, z, k in ((-.40, .70, 0), (.05, .70, .7), (.09, .725, 1), (.09, .745, 1), (.05, .765, .7), (-.02, .765, 0), (-.20, .765, 0)):
    p, _ = base.at(u, d + .075 * k * b)
    P.append(np.column_stack([p, np.full(len(u), z)]))
m.add(sheet(P, True, (0, 0, .735)).paint(CREAM1).tint('#ffd3df', lambda v, n: smoothstep(-n[:, 2], .1, .6)).use('bone', 180), 'tier1')
p, _ = base.at(np.arange(N) / N + .5 / N, .092)
# Seven round tiers. Sponge walls show a line of cream filling.
WALL = [(SOFT, PINK), (PALE, PALE), (PINK, ROSE), (PALE, PALE), (SOFT, PINK), (PALE, SOFT)]
for i in range(6):
    o, z0, z1 = OV[i], Z[i], Z[i + 1]
    h = z1 - z0
    c1, c0 = WALL[i]
    pr = [(-.06, z0 - .04), (0, z0), (0, z0 + h * .30), (0, z0 + h * .60), (0, z1 - .05), (-.012, z1 - .018), (-.045, z1), (-.16, z1 + .001), (-.30 if i < 5 else -.2, z1 + .002)]
    cs = [c0, c0, mix(c0, c1, .4), mix(c0, c1, .8), c1, c1, c1, c1, c1]
    if i in (0, 2):
        zf = z0 + h * .34
        pr = [(-.06, z0 - .04), (0, z0), (0, zf - .03), (-.004, zf - .022), (.022, zf - .012), (.026, zf + .012), (.022, zf + .034), (-.004, zf + .044), (0, zf + .052), (0, z1 - .05), (-.012, z1 - .018), (-.045, z1), (-.16, z1), (-.30, z1)]
        cs = [c0, c0, c0, c0, CREAM1, CREAM1, CREAM1, c0, c0, c1, c1, c1, c1, c1]
    m.add(turned(o, pr, 72 if i < 3 else 52, cs).use('skin', 180), f'tier{i + 1}')

GATE = lambda u, w=.052: smoothstep(abs((np.asarray(u) - .5 + .5) % 1 - .5), w * 1.25, w)
# 1: deep frosting with long drops, a fat shell border at its foot, sugar cubes along its edge.
m.add(glaze(OV[0], Z[1], 22, .10, .17, .038, .20, skip=GATE), 'tier1')
n = 40
for i in range(n):
    if abs(i / n - .5) > .045:
        m.add(OV[0].put(kiss(.108, .15, 6, 2), i / n, Z[0] - .025, .030, 24), 'tier1')
# 2: windows between wafer pillars, battlements on top.
def merlons(o, z, n, s, bone, off=-.055, c=CREAM1):
    for i in range(n):
        m.add(o.put(cube(s, c), (i + .5) / n, z + s * .44, off), bone)


m.add(hoop(OV[1], Z[1] + .035, .030, .050, pitch=.20), 'tier2')
n = 16
for i in range(n):
    u = i / n
    near = min(abs((u - t + .5) % 1 - .5) for t in (*TWU, *(1 - q for q in TWU), .5))
    if near < .03:
        continue
    for g in window(.17, .235):
        m.add(OV[1].put(g, u, Z[1] + .11, .010), 'tier2')
for i in range(n):
    u = (i + .5) / n
    near = min(abs((u - t + .5) % 1 - .5) for t in (*TWU, *(1 - q for q in TWU)))
    if near < .035:
        continue
    w = block((.062, .05, .30), 1, .014, 2).grad(WAF1, WAF2).use('bone', 60)
    m.add(OV[1].put(w, u, Z[1] + .215, .012), 'tier2')
m.add(turned(OV[1], [(-.02, Z[2] - .075), (.030, Z[2] - .070), (.052, Z[2] - .045), (.052, Z[2] - .015), (.034, Z[2] + .012), (-.01, Z[2] + .020), (-.12, Z[2] + .020), (-.24, Z[2] + .018)], 96).grad(ROSE, PINK).use('gem', 180), 'tier2')
merlons(OV[1], Z[2] + .02, 18, .130, 'tier2', -.075)
# 3: garlands of piping with a drop of gel at every knot.
m.add(hoop(OV[2], Z[2] + .035, .026, .044, pitch=.18), 'tier3')
n = 10
for i in range(n):
    for dz, sag, r in ((0, .125, .036),):
        t = np.linspace(0, 1, 11)
        p, _ = OV[2].at((i + t) / n, .012 + .022 * np.sin(np.pi * t))
        q = np.column_stack([p, Z[3] - .085 + dz - sag * np.sin(np.pi * t) ** .9])
        m.add(rope(q, r * (.75 + .35 * np.sin(np.pi * t)), 4, 2), 'tier3')
    m.add(OV[2].put(ball((.054, .044, .054), 14, 9).grad(MINT0, MINT1).use('gem', 180), i / n, Z[3] - .08, .024), 'tier3')
m.add(glaze(OV[2], Z[3], 14, .035, .03, .030, .17, long=(1,)), 'tier3')
for i in range(18):
    m.add(OV[2].put(kiss(.076, .11, 6, 2), (i + .5) / 18, Z[3] + .012, -.065), 'tier3')
# 4: small windows, battlements.
m.add(hoop(OV[3], Z[3] + .03, .024, .040, pitch=.16), 'tier4')
n = 10
for i in range(n):
    for g in window(.150, .195, .017):
        m.add(OV[3].put(g, i / n, Z[3] + .09, .008), 'tier4')
m.add(turned(OV[3], [(-.02, Z[4] - .062), (.026, Z[4] - .058), (.044, Z[4] - .036), (.044, Z[4] - .012), (.028, Z[4] + .010), (-.01, Z[4] + .016), (-.12, Z[4] + .016), (-.2, Z[4] + .014)], 72).grad(ROSE, PINK).use('gem', 180), 'tier4')
merlons(OV[3], Z[4] + .014, 14, .100, 'tier4', -.055)
# 5: frosting with drops.
m.add(hoop(OV[4], Z[4] + .028, .022, .036, pitch=.15), 'tier5')
m.add(glaze(OV[4], Z[5], 12, .055, .125, .030, .15), 'tier5')
# 6: pleats of fondant and a crown of piping round the lid.
k = 24
u = np.arange(k * 4) / (k * 4)
w = .5 + .5 * np.cos(TAU * k * u)
P = []
for d, z, q in ((.0, Z[5] + .02, .3), (.012, Z[5] + .05, 1), (.012, Z[5] + .11, 1), (.010, Z[6] - .05, 1), (0, Z[6] - .02, .3)):
    p, _ = OV[5].at(u, d + .026 * w * q)
    P.append(np.column_stack([p, np.full(len(u), z)]))
g = sheet(P, True, (0, 0, Z[5] + .1))
g.col[:, :3] = mix(PINK, PALE, np.tile(w, len(P)))
m.add(g.use('bone', 180), 'tier6')
m.add(hoop(OV[5], Z[5] + .026, .020, .034, pitch=.14), 'tier6')
for i in range(14):
    m.add(OV[5].put(kiss(.066, .10, 6, 2), i / 14, Z[6] - .015, -.030, 14), 'tier6')
# 7: the lid, six leaves of sugar paste that close under the cherry.
for i in range(6):
    a0 = TAU * (i + .5) / 6
    W = math.pi / 6 - .018
    for shell_, rows in ((0, [(.262, .0, 1), (.285, .05, 1), (.292, .11, 1), (.272, .175, .97), (.215, .225, .9), (.135, .250, .72), (.075, .254, .35)]),):
        t = np.linspace(-1, 1, 9)
        outer = [[A(r * math.sin(a0 + x * W * k), -r * math.cos(a0 + x * W * k), Z[6] + z) for x in t] for r, z, k in rows]
        inner = [[A((r - .032) * math.sin(a0 + x * W * k * .97), -(r - .032) * math.cos(a0 + x * W * k * .97), Z[6] + z - (.02 if z > .16 else 0)) for x in t] for r, z, k in rows]
        g = sheet([o_ + i_[::-1] for o_, i_ in zip(outer, inner)], True)
        ends = [tuple(range(18)), tuple(range(18 * 6 + 17, 18 * 6 - 1, -1))]
        # Fill both ends with quads.
        for r0, fl in ((0, False), (18 * 6, True)):
            for j in range(8):
                f = (r0 + j, r0 + 17 - j, r0 + 16 - j, r0 + j + 1)
                g.f.append(f[::-1] if fl else f)
        c = np.mean(g.v, 0)
        q = g.v[np.array(g.f)]
        if np.sum(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]) * (q.mean(1) - c)) < 0:
            g.f = [x[::-1] for x in g.f]
        g.sharp = 60
        g.grad(ROSE, SOFT, 'z', Z[6], Z[7])
        m.add(g.use('bone', 60), f'petal{i}')
for g in cherry(.175, seg=28):
    m.add(g.move(*CH), 'cherry')
m.add(rope(np.column_stack([.092 * np.cos(np.arange(20) * TAU / 20), .092 * np.sin(np.arange(20) * TAU / 20), np.full(20, CH[2] - .125)]), .036, 4, 3, closed=True), 'cherry')

# Corner towers: rolled wafers with a window, a collar of piping and half a cherry for a dome.
for n, u in zip('fb', TWU):
    p, nn = OV[0].at(u, -.17)
    at = A(p[0], p[1], Z[1])
    H = 1.00
    bn = f'tower_{n}.L'
    add = lambda g: m.add(g.move(*at), bn, mirror=True)
    add(roll(.165, H).move(0, 0, .0))
    ro = Oval(.17, .17)
    add(hoop(ro, .045, .030, .046, lobes=4, pitch=.15, n=20))
    add(turned(ro, [(-.02, H - .14), (.028, H - .13), (.055, H - .09), (.060, H - .03), (.045, H + .01), (-.02, H + .02), (-.17, H + .02)], 24).grad(ROSE, PINK).use('gem', 180))
    for j in range(7):
        add(ro.put(kiss(.074, .100, 5, 2), j / 7, H - .005, .010, 16))
    for g in cherry(.185, True, True, 20):
        add(g.move(0, 0, H + .03))
    for g in window(.135, .23, .015):
        m.add(g.aim(at + A(nn[0], nn[1], 0) * .172 + (0, 0, .42), (0, 0, 1), (nn[0], nn[1], 0)), bn, mirror=True)
# Gumdrops on the first ledge.
for u in (.03, .25, .44):
    gd = lathe([(.085, 0), (.095, .02), (.085, .08), (.055, .125), (.02, .14), (0, .142)], 18, 2, 180).grad(MINT0, MINT1).use('gem', 180)
    for v in ((u, -u) if u != .03 else (u,)):
        if u != .03:
            m.add(OV[0].put(gd, v, Z[1] + .03, -.125), 'tier1')

# The gate at the back: wafer doors in a cream arch, over two tiers, with steps of fondant.
def gate():
    out = []
    o = arch(.40, .56, 11)
    d = plate(np.vstack([o, [(0, 0)]]), .05, .02, 3).grad(WAF0, WAF1).use('bone', 60)
    out.append(d)
    for x in (-.10, 0, .10):
        out.append(tube([(x, -.052, .02), (x, -.056, .30), (x, -.044, .50 if x == 0 else .46)], .016, 8, 3).paint(WAF2).use('bone', 180))
    for z in (.12, .26, .40):
        out.append(tube([(-.18, -.040, z), (0, -.060, z), (.18, -.040, z)], .016, 8, 4).paint(WAF2).use('bone', 180))
    q = spline(np.vstack([arch(.45, .59, 9)]), 3)
    out.append(rope([(x, -.035, z) for x, z in q], .040, 4, 9, up=(0, 1, 0)))
    out.append(ball((.05, .045, .05), 16, 10).move(0, -.075, .60).grad(MINT0, MINT1).use('gem', 180))
    return out


m.add(OV[0].put(extrude(np.vstack([arch(.50, .62, 11)]), .30, .03, 1).paint(PINK).use('bone', 60), .5, Z[0] + .06, -.12), 'tier1')
for g in gate():
    m.add(OV[0].put(g, .5, Z[0] + .07, .035), 'tier1')
for j in range(2):
    m.add(OV[0].put(block((.56 - .08 * j, .20 - .07 * j, .06), .96, .02, 2).paint((PINK, SOFT)[j]).use('bone', 60), .5, Z[0] - .01 + .055 * j, .11 - .03 * j), 'tier1')

# ================================================================ the cannon: a twisted sugar trumpet, hidden under the lid
GL = 1.05
GK = 4                                                                     # colours: rose, cream, amber, cream
seg = 24
a = np.arange(seg) * TAU / seg
GP = [(0, .13), (.04, .19), (.12, .215), (.24, .20), (.40, .17), (.56, .155), (.70, .160), (.82, .185), (.92, .225), (1.0, .285), (1.03, .300)]
pr = spline(GP, 2)
P, C = [], []
for t, r in pr:
    b = a + TAU * .62 * t
    ridge = np.cos(a * seg / 6)
    P.append(np.stack([r * (1 + .035 * ridge) * np.cos(b), r * (1 + .035 * ridge) * np.sin(b), np.full(seg, t * GL)], 1))
    C += [(ROSE, ROSE, PINK, '#fff4ea', '#fff4ea', '#fff4ea')[q % 6] for q in range(seg)]
for t, r in ((1.02, .27), (.90, .19), (.70, .125)):
    P.append(np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, t * GL)], 1))
    C += ['#d9487f'] * seg
g = sheet(P, True)
mid = np.repeat([(0, 0, 0)], len(g.f), 0)
q = g.v[np.array(g.f)]
nn_ = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
if np.sum((nn_ * (q.mean(1) * (1, 1, 0)))[:seg * 10]) < 0:
    g.f = [x[::-1] for x in g.f]
g.col[:, :3] = [rgb(x) for x in C]
GUN0 = A(0, 0, 2.80)
m.add(ball((.215, .215, .20), 20, 12).move(*GUN0).grad(CREAM0, CREAM1).use('bone', 180), 'gun')
m.add(g.move(*GUN0).use('gem', 180), 'gun')
for t, r, w in ((1.03, .300, .042), (.10, .215, .038)):
    n = 34
    b = np.arange(n) * TAU / n
    m.add(rope(np.column_stack([r * np.cos(b), r * np.sin(b), np.full(n, t * GL)]), w, 4, 11 if r > .25 else 8, closed=True, c0='#ffb347', c1='#ffe9a8').move(*GUN0).use('gem', 180), 'gun')

# ================================================================ effects
FXH = {}


def fxbone(name, k=1.0):
    """An effect bone parked behind the monster. k: how much its bone enlarges the parts."""
    at = A(0, 5 + 1.6 * len(FXH), 1)
    FXH[name] = (at, k)
    m.bone('fx_' + name, at, at + A(0, 0, .3), 'root')

    def add(gs):
        for g in gs if isinstance(gs, (list, tuple)) else [gs]:
            m.add(g.scale(1 / k).move(*at), 'fx_' + name)
    return add


def annulus(rs, cols, als, n=64, a0=0, a1=360, y=0.0):
    """Flat rings in the upright plane, faded between radii."""
    t = np.radians(np.linspace(a0, a1, n + 1))
    v = np.vstack([np.stack([np.sin(t) * r, 0 * t + y, np.cos(t) * r], 1) for r in rs])
    g = Geo(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(len(rs) - 1) for i in range(n)], sharp=180)
    g.col[:, :3] = np.vstack([np.tile(rgb(c), (n + 1, 1)) for c in cols])
    g.col[:, 3] = np.concatenate([np.broadcast_to(q, n + 1) for q in als])
    return g.use('fx')


def ribbon(p, side, w, al, c0, c1):
    """See-through band of spun sugar with a crisp edge."""
    p, side = np.asarray(p, float), np.asarray(side, float)
    side = side / np.linalg.norm(side, axis=1, keepdims=True)
    n = len(p)
    v = np.stack([p + side * (w * q)[:, None] for q in (-1, -.8, .8, 1)], 1)
    g = Geo(v.reshape(-1, 3), [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in range(3)], sharp=180)
    g.col[:, :3] = np.tile(np.array([rgb(c1), rgb(c1), rgb(c0), rgb(c0)]), (n, 1))
    g.col[:, 3] = (np.asarray(al)[:, None] * np.array([.0, 1, 1, .0])).ravel()
    return g.use('fx')


# The shot: a great cherry, two cords of spun sugar round its path.
K = 3.0
add = fxbone('shot', K)
add(cherry(.46, True, seg=24))
add = fxbone('trail', K)
for k in range(3):
    s = np.linspace(0, 1, 26)
    a = TAU * k / 3 + s * 1.5 * TAU
    rr = np.interp(s, [0, .12, .5, 1], [.42, .46, .34, .10])
    pth = np.stack([rr * np.sin(a), s * 2.6, rr * np.cos(a)], 1)
    add(rope(pth, .062 * np.interp(s, [0, .1, .6, 1], [.3, 1, .7, .05]), 3, 7, c0=(ROSE, CREAM0, '#ffb347')[k], c1=(SOFT, CREAM1, '#ffe9a8')[k]))
# Threads of sugar drawn into the muzzle.
add = fxbone('gather')
for k in range(6):
    s = np.linspace(0, 1, 26)
    a = TAU * k / 6 + s * 2.4
    q = .95 * (1 - s) ** 1.1 + .06
    c = np.stack([q * np.sin(a), -.55 * (1 - s) ** 1.4, q * np.cos(a)], 1)
    add(ribbon(c, np.stack([np.sin(a), .5 + 0 * a, np.cos(a)], 1), .055 * np.sin(np.pi * np.clip(s * .93 + .035, 0, 1)) ** .7, np.minimum(1, 4 * np.sin(np.pi * np.clip(s * .9 + .05, 0, 1))), '#fff6ea', (SOFT, '#ffd27a')[k % 2]))
# Puff of cream at the muzzle: a wreath of round clouds.
add = fxbone('puff', K)
for i in range(9):
    a = TAU * i / 9
    add(ball((.20, .16, .20), 10, 7).move(.40 * math.sin(a), 0, .40 * math.cos(a)).paint(CREAM1).use('bone', 180))
add([annulus([.55, .78, .84], ['#ffd27a', '#fff3c4', '#fff3c4'], [0, .9, 0], 48)])
# The strike: a crown of cream, about +Z, with round drops on its points.
add = fxbone('crown', K)
nt = 12
N = nt * 7
u = np.arange(N) / N
w = (.5 + .5 * np.cos(TAU * nt * u)) ** 1.6
lg = np.where(np.round(u * nt) % 2 == 0, 1.0, .68)
rows = [(.62, .0), (.80, .10), (.90, .30), (.99, .55), (1.10, .80), (1.22, 1.0)]
P, Q_ = [], []
for r, t in rows:
    hh = (.42 + .62 * w * lg) * t
    rr = 1 * r + .16 * w * t * t
    P.append(np.stack([rr * np.sin(TAU * u), -rr * np.cos(TAU * u), hh], 1))
    Q_.append(np.stack([(rr - .075 * (1.25 - t * .75)) * np.sin(TAU * u), -(rr - .075 * (1.25 - t * .75)) * np.cos(TAU * u), hh + .01], 1))
g = sheet(P + Q_[::-1], True)
c_ = np.array([(0, 0, .3)])
q = g.v[np.array(g.f)]
half = len(P) - 1
d = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])
if np.sum(d[:half * N] * (q.mean(1)[:half * N] * (1, 1, 0))) < 0:
    g.f = [x[::-1] for x in g.f]
g.grad('#ffb3cf', CREAM1, 'z', 0, .5)
add(g.use('bone', 180))
for i in range(nt):
    a, l = TAU * i / nt, (1.0 if i % 2 == 0 else .68)
    rr = 1.22 + .16 - .03
    add(ball((.092, .092, .10), 10, 7).move(rr * math.sin(a), -rr * math.cos(a), .42 + .62 * l).paint(CREAM1).use('bone', 180))
# A border piped round the target, in three beats.
for b in range(3):
    add = fxbone(f'pipe{b}', K)
    for i in range(6):
        a = TAU * (i * 3 + b) / 18
        add(kiss(.24, .42, 6, 2).move(1.55 * math.sin(a), -1.55 * math.cos(a), 0))
# Drops of cherry gel, thrown out.
add = fxbone('gel', K)
for i in range(12):
    a, e = i * 2.39996, math.asin(-.35 + 1.3 * (i + .5) / 12)
    d = A(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))
    r = (.13, .085, .105)[i % 3]
    q = tube([d * (.95 - r * 1.7), d * (.95 - r * .7), d * .95], [0, r * .62, r], 8, 3)
    add(q.grad(RED0, RED1, d).use('gem', 180))
add = fxbone('flash')
add(ball(.42, 12, 7).paint('#fff8e0', alpha=1).use('fx'))
for i in range(10):
    a = TAU * i / 10
    d = A(math.sin(a), 0, math.cos(a))
    add(tube([d * .36, d * (.62 if i % 2 else .78), d * (.86 if i % 2 else 1.18)], [.05, .10, .125 if i % 2 else .15], 7, 2).grad('#fff3c4', '#ffb3d2' if i % 2 else '#ffd27a', d).use('fx'))
add = fxbone('wave')
add([annulus([.62, .90, .97, 1.0], ['#ff9fc8', '#ffc4dc', '#ffffff', '#ffffff'], [0, .6, .95, 0], 72).rot(90, 0, 0)])

# Defence: frosting poured over the whole castle. Rings of the dome ride on bones that slide down its profile.
DN = 13
DRX, DRY, DZ, DP = 1.91, 2.13, 2.86, 2.7


def dome(s):
    """Profile: s = 0 at the crown, 1 at the ground -> (part of the full radius, height)."""
    q = math.pi / 2 * (1 - s)
    return max(math.cos(q), 0) ** (2 / DP), max(math.sin(q), 0) ** (2 / DP) * DZ


RS = [.035, .10, .18, .27, .36, .46, .56, .66, .76, .85, .92, .97, 1.0]
DH = []
for i, s in enumerate(RS):
    r, z = dome(s)
    at = A(0, 0, z)
    DH.append((r, z))
    m.bone(f'fx_d{i}', at + (0, 40, 0), at + (0, 40, .2), 'root')
ND = 128


def domegeo():
    u, l_, b = drops(ND // 8, (1.0, .5, .8, .45))
    a = TAU * u
    P, W = [], []
    for i in range(DN):
        r, z = DH[i]
        hz = np.zeros(ND)
        k = smoothstep(RS[i], .60, 1.0)
        hz = k * (1 - l_) * .30                            # the hem ends in drops
        rr = np.full(ND, r) + .018 * smoothstep(RS[i], .8, .97) * b
        P.append(np.stack([DRX * rr * np.sin(a), -DRY * rr * np.cos(a), np.full(ND, z) + hz], 1))
        W.append(i)
    P.append(P[-1] * (.965, .965, 1) + (0, 0, -.035))
    P.append(P[-1] * (.965, .965, 1) + (0, 0, .035))
    P.append(P[-1] * (.99, .99, 1) + (0, 0, .25))
    W += [DN - 1] * 3
    g = sheet(P, True, (0, 0, 1))
    g.col[:, :3] = mix(PINK, ROSE, np.repeat(smoothstep(np.array([RS[i] for i in W]), .35, 1.0), ND))
    return g, np.repeat(W, ND)


g, w = domegeo()
idx = w.copy()
g.move(0, 40, 0)
g.w = ('map', {f'fx_d{i}': (idx == i).astype(float) for i in range(DN)}, 0)
_add = Monster.add


def addmap(g):
    g = g.copy()
    g.fx = False
    if g.surf is None:
        g.surface('smooth', 1, .5)
    m.parts.append(g)


addmap(g.use('gem', 180))
# White icing drizzled over it in two even waves; it rides on the same rings.
RSA = np.array(RS)


def onring(p, s):
    """Weights of a point at place s of the profile, between its two rings."""
    i = int(np.clip(np.searchsorted(RSA, s) - 1, 0, DN - 2))
    t = float(np.clip((s - RSA[i]) / (RSA[i + 1] - RSA[i]), 0, 1))
    return i, t


def drizzle(s0, amp, n, r, col, phase=0):
    M = n * 9
    u = np.arange(M) / M
    s = s0 + amp * np.sin(TAU * n * u + phase)
    pts = []
    for q, x in zip(u, s):
        i, t = onring(None, x)
        rz = np.array(DH[i]) * (1 - t) + np.array(DH[i + 1]) * t
        pts.append((DRX * rz[0] * math.sin(TAU * q) * 1.008, -DRY * rz[0] * math.cos(TAU * q) * 1.008, rz[1]))
    g = tube(pts + pts[:1], r, 6, 1, 'none').paint(col).use('bone', 180)
    k = 6
    W = np.zeros((DN, len(g.v)))
    for v in range(len(g.v)):
        i, t = onring(None, s[(v // k) % M])
        W[i, v], W[i + 1, v] = 1 - t, t
    g.move(0, 40, 0)
    g.w = ('map', {f'fx_d{i}': W[i] for i in range(DN)}, 0)
    addmap(g)


drizzle(.26, .045, 10, .030, CREAM1)
drizzle(.47, .050, 14, .034, CREAM1, math.pi)
t = np.linspace(0, TAU, 19)[:-1]
HEART = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], 1) / 34
for j in range(12):                                                        # fondant hearts between the waves and the hem
    if j == 0:
        continue
    i = 7
    rz, r2 = DH[i], DH[i + 1]
    q = TAU * j / 12
    pt = A(DRX * rz[0] * math.sin(q), -DRY * rz[0] * math.cos(q), rz[1])
    dn = A(DRX * r2[0] * math.sin(q), -DRY * r2[0] * math.cos(q), r2[1]) - pt
    nn_ = unit(np.cross(unit(dn), A(math.cos(q) * DRX, math.sin(q) * DRY, 0)))
    nn_ = nn_ if nn_ @ A(math.sin(q), -math.cos(q), 0) > 0 else -nn_
    g = plate(HEART * .42, .05, .045, 2).aim(pt + nn_ * .012, -dn, nn_).paint(CREAM1).use('bone', 60).move(0, 40, 0)
    g.w = ('map', {f'fx_d{i}': np.ones(len(g.v))}, 0)
    addmap(g)
# A border round its foot, in two beats, and the glint that runs over it.
for b in range(2):
    add = fxbone(f'hem{b}', 2.0)
    o = Oval(DRX + .08, DRY + .08)
    for i in range(b, 34, 2):
        if min(i, 34 - i) > 2 and i != 17:
            add(o.put(kiss(.170, .27, 6, 2), i / 34, 0.0))
add = fxbone('crest')                                                       # the wreath the cherry sits in
for i in range(8):
    a = TAU * i / 8
    add(kiss(.13, .20, 6, 2).rot(0, 0, 40 * i).aim((.27 * math.sin(a), -.27 * math.cos(a), -.03), (.35 * math.sin(a), -.35 * math.cos(a), 1)))
add = fxbone('collar')
b = np.arange(28) * TAU / 28
add(rope(np.stack([.44 * np.cos(b), 0 * b, .42 * np.sin(b)], 1), .075, 4, 8, closed=True, up=(0, 1, 0)))
add = fxbone('ripple')
add([annulus([.80, .94, .985, 1.0], ['#ff9fc8', '#ffd3e4', '#ffffff', '#ffffff'], [0, .5, .95, 0], 72).rot(90, 0, 0)])

# ================================================================ motion
for q in 'fb':
    for s in ('.L', '.R'):
        m.ik(f'{q}foot{s}', (f'{q}leg1{s}', f'{q}leg2{s}', f'{q}foot{s}'))


def pchip(keys, f):
    """keys {frame: value or vector}: smooth, without overshoot."""
    fr = sorted(keys)
    y = np.array([np.atleast_1d(np.asarray(keys[q], float)) for q in fr])
    if len(fr) == 1 or f <= fr[0]:
        r = y[0]
    elif f >= fr[-1]:
        r = y[-1]
    else:
        x = np.array(fr, float)
        h, g = np.diff(x), np.zeros_like(y)
        d = np.diff(y, axis=0) / h[:, None]
        for i in range(1, len(x) - 1):
            p, q = d[i - 1], d[i]
            ok = p * q > 0
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            g[i] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, p, 1) + w2 / np.where(ok, q, 1)), 0)
        i = int(np.searchsorted(x, f, 'right')) - 1
        t = (f - x[i]) / h[i]
        r = ((1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h[i] * g[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h[i] * g[i + 1])
    return float(r[0]) if np.ndim(keys[fr[0]]) == 0 else r


deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
Q = lambda x=0, y=0, z=0: Euler([math.radians(a) for a in (x, y, z)], 'XYZ').to_quaternion()
ss_ = lambda f, a, b: float(smoothstep(f, a, b))
LIDAX = {'.L': Vector(side), '.R': Vector(side * (1, -1, -1))}


def fxkey(P, name, sc, at, q=None):
    h, k = FXH[name]
    # sc is given along the monster's x, y, z; an upright bone calls them x, z, y
    s = tuple(max(sc[j] * k, HIDDEN) for j in (0, 2, 1)) if not np.isscalar(sc) else max(sc * k, HIDDEN)
    P['fx_' + name] = dict(scale=s, loc=tuple(np.asarray(at, float) - h), rot=deg(q) if q is not None else (0, 0, 0))


def wobble(fn, L, k=.22, damp=.80, gain=1.0):
    """The cake as a row of soft springs: tier i follows the tilt and lift of the one below it, a moment later."""
    lean, lift = [np.zeros((L + 1, 7)) for _ in range(2)]
    x, v, z, vz = [np.zeros(7) for _ in range(4)]
    b = np.array([fn(f)['loc'] for f in range(-1, L + 2)], float)
    r = np.array([fn(f)['rot'][0] for f in range(-1, L + 2)], float)
    for f in range(L + 1):
        acc = b[f + 2] - 2 * b[f + 1] + b[f]
        push = np.zeros(7)
        push[0] = acc[1] * 26 * gain - (r[f + 1] - r[f]) * .10
        pz = acc[2] * -1.1 * gain
        for _ in range(2):
            prev = np.concatenate([[0], x[:-1]])
            v = (v + (prev * .9 - x) * k / 2 + push * (1 if _ == 0 else 0) + (np.concatenate([[0], push[:-1]]) if _ else 0)) * damp ** .5
            x = x + v / 2
            pzv = np.concatenate([[0], z[:-1]])
            vz = (vz + (pzv * .8 - z) * k / 2 + (pz if _ == 0 else 0)) * damp ** .5
            z = z + vz / 2
        e = ss_(f, 0, 4) * (1 - ss_(f, L - 12, L))
        lean[f], lift[f] = np.clip(x, -5, 5) * e, np.clip(z, -.05, .05) * e
    return lean, lift


def assemble(f, c, W=None):
    """One frame from its controls."""
    P = {'body': dict(loc=tuple(c['loc']), rot=tuple(c['rot']))}
    for i in range(3):
        P[f'neck{i + 1}'] = dict(rot=tuple(np.asarray(c['neck'], float)), loc=tuple(c['pull']) if i == 0 else (0, 0, 0))
    P['head'] = dict(rot=tuple(c['head']))
    for s in ('.L', '.R'):
        k = 1 if s == '.L' else -1
        P['lid' + s] = dict(rot=deg(Quaternion(LIDAX[s], math.radians(-c['lid'] * 48))))
        P['brow' + s] = dict(rot=(0, k * c['brow'] * -8, 0), loc=(0, 0, .035 * c['brow']))
    for i in range(3):
        P[f'tail{i + 1}'] = dict(rot=(c['tail'][1] * 1.0, 0, c['tail'][0] * (1 - .1 * i) if i == 0 else c['tail'][0 if i == 1 else 2] * 1.1))
    ln, lf = (W[0][f], W[1][f]) if W else (np.zeros(7), np.zeros(7))
    sq = c['sq']                                                           # how far the tiers sit down into each other
    for i in range(7):
        prev = ln[i - 1] if i else 0
        P[f'tier{i + 1}'] = dict(rot=(ln[i] - prev * .4 + c['nod'][i], 0, c['sway'][i]), loc=(0, 0, lf[i] - sq[i]))
    for n, dx in (('f', 1), ('b', .7)):
        for s in ('.L', '.R'):
            P[f'tower_{n}{s}'] = dict(rot=(ln[2] * 1.6 * dx, 0, 0), loc=(0, 0, lf[2] * 1.5 - c['tw']))
    for i in range(6):
        a = TAU * (i + .5) / 6
        P[f'petal{i}'] = dict(rot=deg(Quaternion((math.cos(a), math.sin(a), 0), math.radians(c['lidt'] * 46))), scale=1 - .12 * c['lidt'])
    P['gun'] = dict(scale=max(c['gun'], .02), rot=(c['aim'], 0, 0), loc=(0, c['kick'] * .9, c['rise'] + c['kick'] * .25))
    P['cherry'] = dict(loc=tuple(c['cherry'][:3]), scale=max(c['cherry'][3], HIDDEN), rot=(c['cherry'][4], 0, 0))
    for n in FXH:
        P['fx_' + n] = dict(scale=HIDDEN, loc=tuple(A(0, 0, 1.3) - FXH[n][0]))
    for i in range(DN):
        P[f'fx_d{i}'] = dict(scale=HIDDEN, loc=(0, -40, 1.3 - DH[i][1]))
    return P


REST = dict(loc=(0, 0, 0), rot=(0, 0, 0), neck=(0, 0, 0), pull=(0, 0, 0), head=(0, 0, 0), lid=0.0, brow=0.0, tail=(0, 0, 0), sq=[0.0] * 7, nod=[0.0] * 7, sway=[0.0] * 7,
            tw=0.0, lidt=0.0, gun=.24, aim=0.0, kick=0.0, rise=0.0, cherry=(0, 0, 0, 1, 0))


def track(tb, f):
    c = dict(REST)
    for n, k in tb.items():
        c[n] = pchip(k, f)
    return c


IL = 90


def idle(f):
    t = f / IL
    s, k = math.sin(TAU * t), (1 - math.cos(TAU * t)) / 2
    c = dict(REST)
    c.update(loc=(0, 0, -.030 * k), rot=(.4 * k, 0, 0), neck=(1.8 * s, 0, 2.6 * s), head=(-2.2 * math.sin(TAU * t - .5) - 2.2 * math.sin(.5), 2.2 * s, 4.0 * s), tail=(7 * math.sin(TAU * 2 * t), 3 * k, 9 * (math.sin(TAU * 2 * t - 1) + math.sin(1)) * k),
             sq=[.010 * (math.sin(TAU * t - .5 * i) + math.sin(.5 * i)) for i in range(7)], nod=[.35 * (math.sin(TAU * t - .4 * i) + math.sin(.4 * i)) for i in range(7)],
             lid=.10 * k + max(math.exp(-((f - 52) / 2.2) ** 2), math.exp(-((f - 60) / 2.0) ** 2) * .9), brow=.4 * k)
    return assemble(f, c)


AL, HIT, FIRE = 82, 38, 31
MUZ = A(0, -1.10, 3.36)                                                   # where the shot leaves, solved below
GOAL = A(0, -6.55, 1.45)
CEN = A(0, -6.75, 0)
AT = dict(
    loc={0: (0, 0, 0), 9: (0, .05, -.12), 16: (0, .02, .03), 27: (0, .10, -.10), 31: (0, .04, -.09), 33: (0, .34, -.13), 38: (0, .24, -.04), 48: (0, .05, 0), 58: (0, 0, -.02), 82: (0, 0, 0)},
    rot={0: (0, 0, 0), 9: (3, 0, 0), 16: (-2, 0, 0), 27: (2, 0, 0), 31: (1, 0, 0), 33: (-6.5, 0, 0), 38: (-4, 0, 0), 48: (0, 0, 0), 82: (0, 0, 0)},
    neck={0: (0, 0, 0), 10: (5, 0, 0), 17: (-4, 0, 0), 27: (4, 0, 0), 31: (5, 0, 0), 34: (1, 0, 0), 44: (0, 0, 0), 82: (0, 0, 0)},
    head={0: (0, 0, 0), 10: (-10, 0, 0), 18: (-6, 0, 0), 27: (-8, 0, 0), 31: (-6, 0, 0), 34: (-8, 0, 0), 42: (-2, 0, 0), 56: (-16, 0, 0), 66: (-14, 0, 0), 82: (0, 0, 0)},
    lid={0: 0, 8: .5, 13: -.15, 22: -.1, 27: .05, 30: .75, 32: 1.0, 35: .9, 39: -.2, 52: -.1, 62: .6, 70: .55, 82: 0},
    brow={0: 0, 10: -.5, 16: 1, 28: -.7, 33: -1, 39: 1.3, 52: .9, 82: 0},
    tail={0: (0, 0, 0), 10: (0, 14, 0), 20: (14, 6, 8), 30: (0, 16, 0), 34: (-6, 26, -8), 42: (12, 4, 10), 52: (-10, 4, -10), 62: (8, 2, 8), 82: (0, 0, 0)},
    lidt={0: 0, 6: 0, 12: 1.08, 15: 1, 52: 1, 60: 0, 82: 0},
    gun={0: .24, 9: .24, 15: 1.42, 18: 1.3, 20: 1.2, 27: 1.22, 30: 1.12, 32: 1.44, 36: 1.28, 40: 1.3, 49: 1.3, 56: .24, 82: .24},
    aim={0: 0, 19: 0, 26: 79, 28: 74, 30: 74, 32: 70, 36: 76, 46: 74, 53: 0, 82: 0},
    rise={0: 0, 9: 0, 15: .43, 48: .43, 55: 0, 82: 0},
    kick={0: 0, 30: 0, 32: .26, 37: .07, 44: 0, 82: 0})


def cherry_path(f, muz):
    """The cherry on top jumps, drops into the muzzle, and a new one grows at the end."""
    if f <= 8:
        return (0, 0, -.03 * ss_(f, 2, 8), 1, 0)
    if f <= 20:                                                            # straight up, and down into the barrel
        t = (f - 8) / 12
        end = muz[2] - CH[2] - .35
        return (muz[0] * t, muz[1] * t, end * t + 1.55 * 4 * t * (1 - t), 1 + .3 * math.sin(math.pi * min(t * 1.2, 1)), 360 * t)
    if f < 60:
        return (0, 0, 0, 0, 0)
    s = pchip({60: .02, 65: 1.22, 68: .90, 71: 1.06, 74: 1, 82: 1}, f)
    return (0, 0, .04 * max(math.sin((f - 60) / 14 * math.pi * 2), 0) * (f < 74), s, 0)


def attack_c(f):
    c = track(AT, min(max(f, 0), AL))
    j = pchip({0: 0, 9: 1, 16: -.35, 27: 1.1, 31: 1.2, 33: -.5, 38: .5, 44: -.15, 50: 0, 82: 0}, f)
    c['sq'] = [.028 * j * (1 + .12 * i) for i in range(6)] + [0]
    c['tw'] = .05 * j
    return c


def gunpoint(c, t):
    """A point on the cannon's axis, t metres up the barrel; the tiers' own wobble is small enough to leave out."""
    B = Q(*c['rot'])
    piv = A(0, 0, .62)
    o = GUN0 + A(0, c['kick'] * .9, c['rise'] + c['kick'] * .25 - sum(c['sq'][:6]))
    a = math.radians(c['aim'])
    p = o + A(0, -math.sin(a), math.cos(a)) * t * c['gun']
    return np.array(B @ Vector(p - piv)) + piv + A(*c['loc'])


ATW = wobble(attack_c, AL)


def attack(f):
    c = attack_c(f)
    m24 = gunpoint(attack_c(20), GL)
    c['cherry'] = cherry_path(f, m24)
    P = assemble(f, c, ATW)
    mz = gunpoint(c, GL * 1.05)
    ax = Quaternion((1, 0, 0), math.radians(c['aim'] - 90))                # effect axis -Y along the barrel
    spin = lambda a: Quaternion((0, 1, 0), math.radians(a))
    if 22 <= f <= 31:
        u = (f - 22) / 9
        fxkey(P, 'gather', math.sin(math.pi * min(u * .8 + .12, 1)) ** .8 * 1.15 * (1 - .3 * u), mz, ax @ spin(300 * u ** 1.3))
    if FIRE <= f <= FIRE + 8:
        u = (f - FIRE) / 8
        p0 = gunpoint(attack_c(FIRE), GL * 1.05)
        fxkey(P, 'puff', pchip({0: .55, .25: 1.15, .5: 1.3, 1: .02}, u), p0 + A(0, -.35, -.05) * (.3 + u), Q(-15) @ spin(20 * u))
    if FIRE <= f <= HIT:
        u = (f - FIRE) / (HIT - FIRE)
        p0 = gunpoint(attack_c(FIRE), GL * 1.05)
        path = lambda t: p0 * (1 - t) + GOAL * t + A(0, 0, .45 * 4 * t * (1 - t))
        p, d = path(u), unit(path(min(u + .02, 1.02)) - path(u - .02))
        sc = .55 + .55 * min(u * 1.6, 1)
        q = Vector((0, -1, 0)).rotation_difference(Vector(d))
        if f < HIT:
            fxkey(P, 'shot', sc, p, q @ Q(-300 * u))
        ln = np.linalg.norm(p - p0) / 2.6
        fxkey(P, 'trail', (sc, max(min(ln, 1.15), .05), sc), p, q @ spin(70 * (f - FIRE)))
    if HIT < f <= HIT + 4:
        k = 1 - (f - HIT) / 5
        p0 = gunpoint(attack_c(FIRE), GL * 1.05)
        q = Vector((0, -1, 0)).rotation_difference(Vector(unit(GOAL - p0 - A(0, 0, 1.6))))
        fxkey(P, 'trail', (k, 1.1 * k, k), GOAL, q @ spin(70 * (f - FIRE)))
    if HIT <= f <= HIT + 5:
        fxkey(P, 'flash', (1.0, 1.5, 1.2, .8, .4, .1)[f - HIT], GOAL, Q(-38) @ spin(12 * (f - HIT)))
    if HIT <= f <= HIT + 14:
        u = (f - HIT) / 14
        r = pchip({0: .55, .25: 1.35, .6: 1.75, 1: 1.95}, u)
        s = pchip({0: .9, .4: 1, .75: .9, 1: .02}, u)
        fxkey(P, 'gel', r * min(s * 1.2, 1) if u < .99 else 0, GOAL + A(0, 0, .1 + .7 * u - 1.9 * u * u), Q(0, 0, 25 * u))
    if HIT <= f <= HIT + 26:
        u = f - HIT
        r = pchip({0: .35, 2: .85, 5: 1.05, 12: 1.12, 17: 1.08, 26: .03}, u)
        h = pchip({0: .30, 2: 1.15, 5: 1.55, 9: 1.35, 15: .72, 20: .40, 26: .04}, u)
        fxkey(P, 'crown', (r, r, h), CEN)
    if HIT <= f <= HIT + 12:
        u = (f - HIT) / 12
        fxkey(P, 'wave', (.6 + 1.9 * (1 - (1 - u) ** 2)) * min(1, (1 - u) * 3), CEN + A(0, 0, .04))
    for b in range(3):
        u = f - HIT - 4 - 2 * b
        if 0 <= u and f <= HIT + 34:
            s = pchip({0: .1, 3: 1.18, 5: .94, 7: 1, HIT + 27 - HIT - 4 - 2 * b: 1, 30 - 2 * b: .02}, u)
            fxkey(P, f'pipe{b}', (.8 + .2 * min(s, 1),) * 2 + (s,), CEN) if s > .12 else None
    return P


DL, G0, G1 = 74, 16, 54
DF = dict(
    loc={0: (0, 0, 0), 5: (0, -.02, .04), 12: (0, .04, -.25), 32: (0, .04, -.25), 34: (0, .11, -.27), 40: (0, .04, -.25), 55: (0, .04, -.25), 65: (0, 0, .02), 74: (0, 0, 0)},
    rot={0: (0, 0, 0), 74: (0, 0, 0)},
    neck={0: (0, 0, 0), 5: (-3, 0, 0), 12: (6, 0, 0), 55: (6, 0, 0), 65: (-2, 0, 0), 74: (0, 0, 0)},
    pull={0: (0, 0, 0), 4: (0, 0, 0), 12: (0, -.04, -.70), 59: (0, -.04, -.70), 69: (0, 0, 0), 74: (0, 0, 0)},
    head={0: (0, 0, 0), 5: (-8, 0, 0), 12: (-18, 0, 0), 32: (-18, 0, 0), 35: (-14, 0, 0), 40: (-18, 0, 0), 55: (-18, 0, 0), 65: (-4, 0, 0), 74: (0, 0, 0)},
    lid={0: 0, 5: -.2, 12: .35, 30: .3, 33: 1.0, 37: 1.0, 41: .2, 47: .15, 50: 1, 53: .1, 65: 0, 74: 0},
    brow={0: 0, 5: 1, 13: -.2, 31: 0, 34: -1, 41: 1.2, 54: .5, 74: 0},
    tail={0: (0, 0, 0), 10: (0, -14, 0), 55: (0, -14, 0), 66: (8, 6, 8), 74: (0, 0, 0)},
    tw={0: 0, 5: -.03, 13: .46, 55: .46, 66: -.03, 74: 0})


def defend_c(f):
    c = track(DF, min(max(f, 0), DL))
    j = pchip({0: 0, 5: -.25, 13: 1, 55: 1, 66: -.2, 74: 0}, f)
    c['sq'] = [.0] + [.065 * j] * 5 + [0]
    up = pchip({0: 0, 5: 0, 9: 1, 55: 1, 59: 0, 74: 0}, f)
    c['cherry'] = (0, 0, up * (DZ + .13 - (CH[2] + c['loc'][2] - sum(c['sq']))), 1 + .25 * up, 0)
    return c


DFW = wobble(defend_c, DL, gain=.7)
COLLAR = A(0, -2.10, .70)
FLOW = {4: 0, 7: .20, 10: .46, 13: .74, 16: 1.0, 74: 1.0}
MELT = {0: 0, 54: 0, 58: .30, 62: .66, 66: .93, 68: 1.0, 74: 1}


def defend(f):
    c = defend_c(f)
    k = pchip({0: 0, 5: 0, 9: 1, 55: 1, 59: 0, 74: 0}, f)
    c['cherry'] = (0, 0, max(c['cherry'][2] - k * float(sum(DFW[1][f])), 0), c['cherry'][3], 0)      # never down into the lid
    P = assemble(f, c, DFW)
    if 4 < f < 68:
        fl, me = pchip(FLOW, f), pchip(MELT, f)
        hit = math.exp(-max(f - 32, 0) / 5) * math.sin((f - 32) * 1.05) * (f >= 32)
        set_ = math.exp(-max(f - 16, 0) / 4) * math.sin((f - 16) * .9) * (f >= 16)
        for i, s in enumerate(RS):
            r0, z0 = DH[i]
            t = min(max(s, me), fl)
            r, z = dome(t)
            lag = max(s - t, 0)                                            # rings that still wait hang just below the front
            wob = 1 + .030 * hit * math.sin(math.pi * s) + .02 * set_ * math.sin(math.pi * s)
            zs = 1.0 if fl >= s else max(.25, 1 - 1.6 * lag)
            if me > 0:
                zs = 1 - .9 * me
                z = z * (1 - .15 * me)
            k = r / r0 * wob
            P[f'fx_d{i}'] = dict(scale=(k, zs, k), loc=(0, -40, z - z0 - lag * .10 + .03 * hit * math.cos(math.pi * s / 2)), rot=(0, 0, 0))
    for b in range(2):
        u = f - 14 - 3 * b
        if 0 <= u and f <= 66:
            s = pchip({0: .1, 3: 1.2, 5: .93, 7: 1, 40 - 3 * b: 1, 50 - 3 * b: .02}, u)
            if s > .12:
                fxkey(P, f'hem{b}', (.9 + .1 * min(s, 1),) * 2 + (s,), (0, 0, 0))
    if 8 <= f <= 58:
        g = pchip({8: .1, 11: 1.2, 14: .95, 16: 1, 54: 1, 58: .02}, f)
        fxkey(P, 'crest', g, (0, 0, DZ + .05 * math.exp(-max(f - 32, 0) / 5) * math.sin((f - 32) * 1.05) * (f >= 32)))
    if 15 <= f <= 61:
        fxkey(P, 'collar', pchip({15: .2, 19: 1.08, 22: 1, 57: 1, 61: .02}, f), COLLAR, Q(-8))
    if 32 <= f <= 42:
        u = (f - 32) / 10
        fxkey(P, 'ripple', (2.0 + .9 * u) * min(1, (1 - u) * 3), (0, 0, .05))
    # The cherry stays on top of the dome.
    return P


every = lambda fn, L: {f: fn(f) for f in range(L + 1)}
P0 = idle(0)
m.stance({b: {k: v for k, v in q.items() if k == 'scale'} for b, q in P0.items() if b == 'gun'})
m.clip('idle', IL, every(idle, IL), loop=True)
m.clip('attack', AL, every(attack, AL), hit=HIT)
m.clip('defend', DL, every(defend, DL), guard=(G0, G1))

# ---- summon: the castle has folded into the shell; tier after tier rises, the towers shoot up, the head comes out, the cherry falls into place
SL = 64
ST = dict(loc={0: (0, 0, -.26), 8: (0, 0, -.28), 30: (0, 0, -.06), 38: (0, 0, .035), 48: (0, 0, 0), 50: (0, 0, -.05), 56: (0, 0, .01), SL: (0, 0, 0)},
          rot={0: (3, 0, 0), 26: (2, 0, 0), 36: (-4, 0, 0), 48: (0, 0, 0), SL: (0, 0, 0)},
          pull={0: (0, .46, -.42), 16: (0, .46, -.42), 32: (0, -.03, .02), 40: (0, 0, 0), SL: (0, 0, 0)},
          neck={0: (12, 0, 0), 16: (12, 0, 0), 32: (-7, 0, 0), 44: (-3, 0, 0), SL: (0, 0, 0)},
          head={0: (14, 0, 0), 18: (14, 0, 0), 33: (-14, 0, 0), 46: (-12, 0, 0), 52: (3, 0, 0), SL: (0, 0, 0)},
          lid={0: 1, 27: 1, 34: -.25, 46: 0, 50: .5, 54: 0, SL: 0}, brow={0: -.6, 26: -.6, 35: 1, 50: -.4, SL: 0},
          tail={0: (0, -8, 0), 30: (0, 12, 0), 42: (9, 4, 8), 53: (-7, 6, -6), SL: (0, 0, 0)})
SINK = [0, .36, .36, .32, .30, .26, .22]


def summon(f):
    c = track(ST, f)
    c['sq'] = []
    for i, d in enumerate(SINK):
        a = 5 + 4.2 * i
        c['sq'].append(d * pchip({0: 1, a: 1, a + 6: -.16, a + 10: .05, a + 14: 0, SL + 1: 0}, f) + .012 * math.exp(-max(f - 49, 0) / 4) * math.cos((f - 49) * .9 - .5 * i) * (f >= 49) * (1 - ss_(f, 58, SL)))
    if f < 37:
        c['cherry'] = (0, 0, 2.4, 0, 0)
    else:                                                                  # it drops, bounces once and sits
        z = 2.4 * (1 - ((f - 37) / 11) ** 2) if f <= 48 else .30 * 4 * ((f - 48) / 8) * (1 - (f - 48) / 8) if f < 56 else 0
        c['cherry'] = (0, 0, z, min(1, .3 + (f - 37) / 5), 360 * min((f - 37) / 11, 1))
    P = assemble(f, c)
    for n, a in (('f', 12), ('b', 19)):
        for s in ('.L', '.R'):
            u = pchip({0: 0, a: 0, a + 8: 1.12, a + 12: .96, a + 16: 1, SL + 1: 1}, f)
            P[f'tower_{n}{s}'] = dict(loc=(0, 0, -1.02 * (1 - u)), scale=(.45 + .55 * min(u, 1), max(.10, u), .45 + .55 * min(u, 1)))
    if 34 <= f <= 48:                                                      # a ring of light on the ground when he stands
        u = (f - 34) / 14
        fxkey(P, 'ripple', (1.6 + 1.5 * u) * min(1, (1 - u) * 3), (0, 0, .05))
    if 49 <= f <= 56:                                                      # and a wreath of cream where the cherry lands
        u = (f - 49) / 7
        fxkey(P, 'crest', (.5 + .8 * math.sin(math.pi * min(u, 1))) * (1 - u) ** .4 if u < 1 else 0, (0, 0, CH[2] - .05))
    return P


m.clip('summon', SL, {**every(summon, SL - 1), SL: idle(0)})

if __name__ == '__main__':
    if os.environ.get('TRIS'):
        tally = {}
        for g in m.parts:
            k = (next(iter(g.w[1])), g.mat.split(':')[0])
            tally[k] = tally.get(k, 0) + sum(len(q) - 2 for q in g.f)
            if np.isnan(g.v).any():
                print('NAN', k, len(g.v))
        print(sum(tally.values()), sorted(((n, *k) for k, n in tally.items()), reverse=True)[:45])
        sys.exit()
    m.finish(ao=0 if os.environ.get('FAST') else .34, ao_dist=.3, ao_tint='#8a2a5c', card=dict(clip='attack', frame=26, yaw=32, pitch=13, zoom=1.17, shift=(-.02, .035)))
