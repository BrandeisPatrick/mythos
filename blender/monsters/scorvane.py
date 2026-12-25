"""Scorvane, Cliff Drake: a tall, wingless drake of living red sandstone. Cliff bands in wine red, rust, rose and sand run level through body, neck,
legs and tail, worn round by the wind; a small table mountain with dry grass and one hanging root lies on its back. On its brow stands the gatehouse
the masons built: a carved gate between two horned towers.
Attack: it scrapes, lowers the gate and rams. Defend: the gate comes down before it like a portcullis, walls of rock rise layer by layer on both sides.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from forge import _stitch
import bmesh


class Drake(Monster):
    def add(s, geo, *a, **kw):
        k = getattr(geo, 'keep', False)
        geo = geo.copy()
        if geo.mat.startswith('glow'):
            geo.col[:, :3] *= .72                                        # glow keeps its colour in the arena
        elif geo.surf is None and not geo.mat.startswith('fx'):
            geo.surface('smooth')
        out = super().add(geo, *a, **kw)
        out.keep = k
        return out

    def _weights(s, g):
        return g.w[1] if g.w[0] == 'map' else super()._weights(g)


m = Drake('scorvane', 'Scorvane, Cliff Drake', deck='Dragon', role='small', attribute='EARTH', type='Dragon', level=3, atk=1200, defense=1900, accent='#ffb02e', range='melee', reach=3.3,
          lore='The masons counted it as part of the cliff and built the gatehouse against its brow. It let them finish the roof before it stood up.')
m.budget = 120000
WINE, RUST, ROSE, SAND, CREAM, DEEP = '#7a2a2c', '#b45636', '#cd8765', '#dfb180', '#f0d8ac', '#3c141c'      # the bands of the cliff
G0, G1, G2 = '#9a641c', '#e9b244', '#ffe9a6'                            # gold veins
HN0, HN1, HN2 = '#24101a', '#5a2a2c', '#f0c890'                         # horn
SIDES = ((1, '.L'), (-1, '.R'))
gs = lambda q, s: np.exp(-(q / s) ** 2)
ux = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
kp = lambda g: (setattr(g, 'keep', True), g)[1]


def grid(P, N, mat='stone', col=None):
    """An open sheet through P (rows x columns x 3), its front towards N."""
    r, c = P.shape[:2]
    i = np.arange(r * c).reshape(r, c)
    g = Geo(P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), mat=mat, sharp=180)
    if (g.normals() * np.broadcast_to(N, P.shape).reshape(-1, 3)).sum() < 0:
        g.f = [q[::-1] for q in g.f]
    return g if col is None else g.paint(col)


def line(P, N, w, h=.006, col=G1, mat='metal', taper=.25):
    """A flat raised line, open at its back: veins and engraving. w = full width in metres."""
    P, N = np.asarray(P, float), np.broadcast_to(np.asarray(N, float), np.shape(P))
    T = ux(np.gradient(P, axis=0)); N = ux(N - T * (N * T).sum(1, keepdims=True)); Sd = np.cross(T, N)
    n = len(P); k = np.linspace(0, 1, n)
    f = np.minimum(1, taper + 5 * np.minimum(k, 1 - k))
    rows = np.array([P + Sd * (x * w * .5 * f)[:, None] + N * (z * h * f)[:, None] for x, z in ((-1, -.7), (-.55, .8), (.55, .8), (1, -.7))])
    return grid(rows, np.broadcast_to(N, rows.shape), mat, col)


# ================================================================ the cliff: one stack of layers for the whole animal
_r = np.random.default_rng(5)
SEQ = [(WINE, .11, .30), (RUST, .075, .9), (ROSE, .040, .35), (RUST, .090, 1.0), (SAND, .028, .10), (WINE, .085, .75), (ROSE, .060, .9), (CREAM, .016, .05), (RUST, .100, 1.0), (WINE, .050, .20), (ROSE, .050, .7), (SAND, .026, .25)]
BAND, _h = [], -.12                                                     # from, to, colour, how far it stands out, whether a dark joint lies under it
while _h < 3.2:
    for c_, w_, p_ in SEQ:
        w_ *= _r.uniform(.85, 1.25)
        BAND.append((_h, _h + w_, c_, p_, _r.uniform() < .42)); _h += w_
warp = lambda x, y: .10 * y + .022 * np.sin(3.1 * x + 1.7 * y + .6) + .012 * np.sin(6.3 * y + 2.2 * x)      # the layers lie a little aslant


def strata(g, amp=.022, grv=.007, scale=1.0, off=0.0, wf=warp, fine=True, crack=.010, light=.14, calm=0.0, gully=0.0, dust=.45):
    """Cut a stone along the layers and wear it: every layer stands out or falls back as a soft roll, a dark joint between them.
    scale > 1 makes the layers thicker, off shifts them, calm (0..1) draws their colours together,
    gully = depth of the upright gullies that wind and rain have worn into the face,
    dust = how thick the sand lies on what looks up."""
    v = g.v.copy(); w = wf(v[:, 0], v[:, 1]); v[:, 2] = (v[:, 2] - w) / scale + off
    lo_, hi_ = v[:, 2].min(), v[:, 2].max()
    B_ = [b for b in BAND if b[1] > lo_ and b[0] < hi_]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    for f in g.f:
        try:
            bm.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    k = grv / scale
    for h0, h1, *_ in B_:
        for h in ((h0, h0 + k, h1 - k) if fine else (h0, h0 + k)):
            if lo_ < h < hi_:
                bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=.0012, plane_co=(0, 0, h), plane_no=(0, 0, 1))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.verts.index_update()
    V = np.array([p.co[:] for p in bm.verts]); F_ = [tuple(q.index for q in f.verts) for f in bm.faces]
    bm.free()
    h = V[:, 2].copy(); V[:, 2] = (h - off) * scale + wf(V[:, 0], V[:, 1])
    o = Geo(V, F_, mat='stone', sharp=180)
    N = o.normals()
    col, d = np.zeros((len(V), 3)), np.zeros(len(V))
    mean = np.array(rgb(RUST))
    for n_b, (h0, h1, c_, p_, jt) in enumerate(B_):
        i = (h >= h0 - 1e-4) & (h <= h1 + 1e-4)
        top_jt = B_[n_b + 1][4] if n_b + 1 < len(B_) else False
        t = np.clip((h[i] - h0) / (h1 - h0), 0, 1)
        r0, r1 = np.clip((h[i] - h0) / k, 0, 1), np.clip((h1 - h[i]) / k, 0, 1)
        dark = 1 - np.minimum(r0 if jt else r0 * 0 + 1, r1 if top_jt else r1 * 0 + 1)
        roll = np.minimum(r0, r1)
        d[i] = amp * p_ * (.80 + .20 * t) * (.35 + .65 * roll) - crack * dark          # a cliff face: nearly flat, its upper edge stands out a little
        x_, y_ = V[i, 0], V[i, 1]
        fade = np.clip((calm(V[i]) if callable(calm) else calm) + .28 * np.sin(4.1 * x_ + 3.3 * y_ + h0 * 23) * np.sin(2.3 * y_ - 3.7 * x_ + h0 * 11), 0, .9)      # some layers wash out along their way
        c = np.array(rgb(c_)) * (1 - fade[:, None]) + mean * fade[:, None]
        s_ = 1 + light * N[i][:, 2] + .06 * np.sin(9 * x_ + 7 * y_ + h0 * 40)
        col[i] = np.clip(c * s_[:, None], 0, 1) * (1 - dark)[:, None] + np.array(rgb(DEEP)) * dark[:, None]
    if gully:
        u = np.where(np.abs(N[:, 0]) > np.abs(N[:, 1]), V[:, 1], V[:, 0] * 1.1 + .4)
        w_ = np.sin(17 * u + 2.0 * np.sin(4 * V[:, 2] + 3 * u)) * .6 + np.sin(31 * u + 1.3 + 1.5 * np.sin(5 * V[:, 2])) * .4
        gl = smoothstep(w_, .25, .95) * smoothstep(np.abs(N[:, 2]), .75, .35)
        d -= gully * gl
        col = col * (1 - .42 * gl[:, None])
    du = (dust * smoothstep(N[:, 2], .70, .95))[:, None]
    col = col * (1 - du) + np.array(rgb(SAND)) * du
    side = np.sqrt(np.clip(1 - N[:, 2] ** 2, 0, 1))
    o.v = V + N * (d * (.25 + .75 * side))[:, None]
    o.col[:, :3] = col
    return kp(o)


# ================================================================ skeleton
BODY = ['hips', 'spine', 'chest']
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .34, .82), (0, .06, .86), 'root')
m.bone('spine', (0, .06, .86), (0, -.18, .88), 'hips')
m.bone('chest', (0, -.18, .88), (0, -.46, .92), 'spine')
m.bone('neck', (0, -.46, .92), (0, -.70, 1.14), 'chest')
HO = A(0, -.76, 1.22)                                                   # where neck and head meet
m.bone('head', tuple(HO), (0, -1.12, 1.08), 'neck')
m.bone('jaw', tuple(HO + A(0, -.04, -.10)), (0, -1.14, .93), 'head')
TAIL = [(0, .56, .82), (0, .80, .74), (.02, 1.02, .64), (.07, 1.22, .57), (.15, 1.40, .56), (.24, 1.54, .63)]
TB = [m.bone(f'tail{i}', TAIL[i], TAIL[i + 1], f'tail{i - 1}' if i else 'hips') for i in range(5)]
LEG = dict(arm=[(.31, -.35, .86), (.44, -.21, .50), (.42, -.36, .16), (.42, -.54, .05)], leg=[(.28, .40, .84), (.43, .20, .53), (.385, .47, .24), (.40, .36, .06)])
for k, up in (('arm', 'chest'), ('leg', 'hips')):
    J = [np.array(p) for p in LEG[k]]
    m.bone(k + '1.L', J[0], J[1], up); m.bone(k + '2.L', J[1], J[2], k + '1.L'); m.bone(k + '3.L', J[2], J[3], k + '2.L')
m.mirror_bones()

# ================================================================ the body: one worn rock from neck to tail, legs like stone pillars
_u = [-.60, -.50, -.36, -.18, .02, .22, .40, .54, .64]                   # along y
_w = [.20, .29, .345, .350, .315, .300, .325, .27, .17]                  # half width
_h = [.21, .30, .345, .325, .270, .245, .270, .23, .16]                  # half height
_c = [.88, .860, .850, .865, .890, .895, .860, .835, .82]
prof = lambda t, y: pchip(_u, t, np.asarray(y, float))
W_, H_, C_ = (lambda y: prof(_w, y)), (lambda y: prof(_h, y)), (lambda y: prof(_c, y))


def srf(y, a, h=0.0):
    """Point of the trunk at y, a round it (0 = top, + his left), h metres out."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float))
    ca, sa = np.cos(a), np.sin(a)
    p = .84
    x, z = np.sign(sa) * np.abs(sa) ** p, np.sign(ca) * np.abs(ca) ** p
    return np.stack([x * (W_(y) + h), y, C_(y) + z * (H_(y) + h)], -1)


an = np.linspace(0, 2 * pi, 28, endpoint=False)
parts = [rings([srf(np.full(28, y), an) for y in np.linspace(-.595, .635, 16)], True)]
parts.append(ball((.20, .17, .24), 20, 12).move(0, -.50, .80))              # the keel of the chest
parts.append(tube([(0, -.42, .92), (0, -.56, 1.03), (0, -.68, 1.13), (0, -.80, 1.20)], [(.28, .27), (.245, .24), (.205, .20), (.17, .15)], 22, 4))
parts.append(tube([(0, .46, .84), *TAIL], [(.24, .21), (.21, .185), (.155, .145), (.125, .115), (.10, .095), (.085, .08), (.075, .07)], 20, 4))
for q in (1, -1):
    f = A(q, 1, 1)
    a_, l_ = LEG['arm'], LEG['leg']
    parts.append(tube([A(.20, -.35, .93) * f, A(*a_[0]) * f, A(.40, -.28, .68) * f, A(*a_[1]) * f, A(.45, -.27, .32) * f, A(*a_[2]) * f, A(.42, -.40, .06) * f], [.17, .225, .190, .125, .108, .100, .115], 18, 4))
    parts.append(tube([A(.18, .42, .88) * f, A(*l_[0]) * f, A(.38, .30, .69) * f, A(*l_[1]) * f, A(.415, .35, .38) * f, A(*l_[2]) * f, A(.39, .44, .07) * f], [.18, .235, .205, .130, .092, .080, .100], 18, 4))
    for y0, x0 in ((-.44, .42), (.37, .395)):                              # broad paws
        parts.append(ball((.128, .160, .085), 18, 10).move(q * x0, y0, .078))
body = fuse(parts, .026, 6, 10400)
body.v[:, 2] = np.maximum(body.v[:, 2], .004)
body = strata(body, .020, .008, 1.55, .05, calm=lambda v: .18 + .42 * smoothstep(v[:, 2], .62, .40), gully=.017)
LB = [k + str(i) + s for k in ('arm', 'leg') for i in (1, 2, 3) for s in ('.L', '.R')]
m.add(body, bones=[*BODY, 'neck', 'head', *TB, *LB], power=6)
print('body', sum(len(f) - 2 for f in body.f))

# ================================================================ the table mountain on its back
def ledge(cx, cy, rx, ry, z0, z1, col, seed, tilt=.10, bulge=.03, n=56, top_=None, wob=1.0):
    """One layer of rock seen from above: an uneven round outline, a worn rolling edge, a flat top."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    j = 1 + wob * (.050 * np.sin(2 * a + seed) + .045 * np.sin(3 * a + seed * 2.3) + .026 * np.sin(5 * a + seed * 1.7) + .012 * np.sin(9 * a + seed))
    R_ = lambda e, z: np.stack([cx + np.sin(a) * (rx * j + e), cy - np.cos(a) * (ry * j + e), np.full(n, z) + tilt * (cy - np.cos(a) * ry)], 1)
    h = z1 - z0
    rows = [R_(-.09, z0), R_(-.010, z0), R_(bulge * .45, z0 + h * .16), R_(bulge * .62, z0 + h * .60), R_(bulge, z0 + h * .84), R_(bulge * .55, z1), R_(-.050, z1 + .006)]
    g = rings([r for r in rows] + [(rows[-1] - rows[-1].mean(0)) * .5 + rows[-1].mean(0) + UP * .008], True, 180)
    c = np.array(rgb(col)); t_ = np.array(rgb(top_ or col))
    k = np.repeat([.35, .50, .86, .96, 1.10, 1.16, 1.10, 1.04], n)
    cc = np.clip(np.concatenate([c * k[:, None], [c * .4, t_]]), 0, 1)
    if top_:
        cc[n * 5: n * 8] = t_ * np.repeat([1.0, 1.0, .95], n)[:, None]
    g.col[:, :3] = cc
    return kp(g.use('stone'))


MESA = [(0, .02, .315, .50, 1.05, 1.145, WINE, 1.0, None), (.0, .00, .300, .455, 1.135, 1.190, ROSE, 2.1, None), (.010, -.02, .245, .405, 1.180, 1.275, RUST, 3.4, SAND),
        (-.02, -.05, .185, .300, 1.265, 1.300, CREAM, 4.0, None), (-.015, -.075, .190, .285, 1.295, 1.375, WINE, 5.2, ROSE)]
for cx, cy, rx, ry, z0, z1, c_, sd, tp in MESA:
    m.add(ledge(cx, cy, rx, ry, z0, z1, c_, sd, top_=tp), bones=BODY, power=4)


def tuft(o, d, n=9, L=.13, seed=0, spread=.75):
    """Dry grass: broad single blades that bend over; flat, their fronts up and out, so that the ink line does not swallow them."""
    r = np.random.default_rng(seed); out = []
    d = unit(d); x = unit(np.cross(d, A(.3, .9, .2))); y = np.cross(d, x)
    for i in range(n):
        b = 2.4 * i; k = math.sqrt((i + .6) / n)
        e = x * math.cos(b) + y * math.sin(b); l_ = 1.25 * L * r.uniform(.75, 1.15)
        t = np.linspace(0, 1, 6)
        P = o + np.outer(k * .025 + spread * k * l_ * t ** 1.7, e) + np.outer(l_ * (t - .28 * k * t ** 3) - .012, d)
        N = ux(np.outer(1.0 - .5 * t, e) + np.outer(.35 + t, d)); w = .017 * np.array([.8, 1, 1, .85, .55, .06])
        sd = unit(np.cross(d, e))
        g = grid(np.array([P - np.outer(w, sd), P + N * .006, P + np.outer(w, sd)]), np.broadcast_to(N, (3, 6, 3)))
        g.col[:, :3] = ramp([(0, '#8a6428'), (.5, '#d9b252'), (1, '#fbeab0')], np.clip(np.tile(t, 3) + .12 * math.sin(i * 1.9), 0, 1))
        out.append(g)
    return kp(many(out).use('stone'))


for i, (x, y, z, L, n) in enumerate(((.07, -.22, 1.355, .15, 13), (-.10, .10, 1.375, .12, 10), (.20, .22, 1.290, .13, 11), (-.24, -.18, 1.245, .10, 9), (.29, -.12, 1.165, .10, 8), (-.17, .38, 1.215, .11, 9))):
    m.add(tuft(A(x, y, z), A(x * .8, .15, 1), n, L, i), bones=BODY, power=4)

# cracks in the flanks, a few of them mended with gold
from mathutils.bvhtree import BVHTree
SKIN = BVHTree.FromPolygons([tuple(v) for v in body.v], body.f)


def vein(pts, side, w=.018, col=G1, mat='metal', bones=(*BODY, *LB), h=.008):
    """A crack over the hide: points (y, z) seen from the side (side = 1 his left, -1 his right)."""
    c = spline(np.array([(a, b, 0) for a, b in pts], float), 5); P, N = [], []
    for y, z, _ in c:
        hit = SKIN.ray_cast(Vector((side * 1.2, y, z)), Vector((-side, 0, 0)))
        if hit[0] is not None:
            P.append(hit[0][:]); N.append(hit[1][:])
    if len(P) > 5:
        P, N = np.array(P), ux(np.array(N) + A(side * .6, 0, 0))
        for _ in range(3):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4; N[1:-1] = (N[:-2] + N[1:-1] * 2 + N[2:]) / 4
        m.add(kp(line(P + N * .004, N, w, h, col, mat, .15)), bones=list(bones), power=6)


for q in (1, -1):
    y0 = 0 if q > 0 else .05
    vein([(-.30 + y0, 1.02), (-.36 + y0, .92), (-.31 + y0, .83), (-.37 + y0, .72)], q)
    vein([(-.31 + y0, .83), (-.24 + y0, .77), (-.25 + y0, .70)], q, .014)
    vein([(.30 + y0, .98), (.37 + y0, .88), (.32 + y0, .78), (.36 + y0, .69)], q)
    vein([(.37 + y0, .88), (.44 + y0, .84)], q, .014) if q > 0 else vein([(.37, .88), (.45, .85), (.47, .78)], q, .014)
    vein([(.06, .98), (.02, .90), (.08, .80), (.04, .70)], q, .020, DEEP, 'stone', h=.003)
    vein([(-.42, .62), (-.36, .55), (-.38, .46)], q, .016, DEEP, 'stone', h=.003)

# the root: it hangs from the ledge on his left, down over the flank behind
RT = [A(.10, .30, 1.21), A(.24, .375, 1.205), A(.345, .43, 1.12), A(.405, .455, .97), A(.420, .47, .82), A(.405, .50, .68)]
RB = [m.bone(f'vine{i}', tuple(RT[i + 2]), tuple(RT[i + 3]), f'vine{i - 1}' if i else 'hips') for i in range(3)]


def rootw(P, r, up_=UP):
    g = tube(P, r, 7, 4, sharp=180)
    g.col[:, :3] = ramp([(0, '#4a2c1c'), (.5, '#8a5c3a'), (1, '#c89a68')], np.clip(.45 + .4 * np.sin(g.v[:, 2] * 60 + g.v[:, 0] * 40) * .4 + .3 * g.normals()[:, 2], 0, 1))
    return kp(g.use('stone'))


m.add(rootw(RT, [.022, .034, .034, .027, .020, .006]), bones=['hips', *RB], power=8)
for a_, b_, c_, r in ((RT[2], A(.40, .36, 1.03), A(.43, .335, .90), .018), (RT[3], A(.445, .52, .90), A(.455, .56, .80), .014), (RT[1], A(.20, .47, 1.17), A(.22, .56, 1.07), .018), (RT[4], A(.44, .43, .74), A(.43, .40, .66), .010)):
    m.add(rootw([a_, b_, c_], [r, r * .8, r * .2]), bones=['hips', *RB], power=8)

# ================================================================ claws, spurs, the tail end
def horn(P, r, n=12, res=4, tip=.55, flat_=.92, k0=0.0):
    """Dark horn with a pale polished tip."""
    P = np.asarray(P, float)
    r = [(a, a * flat_) for a in r]
    g = tube(P, r, n, res, sharp=180)
    c = spline(P, 6); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    t = s[np.argmin(((g.v[:, None] - c[None]) ** 2).sum(-1), 1)] / s[-1]
    g.col[:, :3] = ramp([(0, HN0), (tip * .8, HN1), (tip + .18, '#b8743c'), (1, HN2)], np.clip(t + k0, 0, 1))
    return kp(g.use('bone'))


for q, s_ in SIDES:
    for bone, x0, yb in (('arm3', .42, -.44), ('leg3', .395, .37)):
        for i in range(3):
            a = (i - 1) * .52 + q * .10
            d = A(np.sin(a), -np.cos(a), 0)
            o = A(x0 * q, yb, .080) + d * .118
            b = ball((.046, .054, .046), 14, 9).move(*o)
            m.add(strata(b, .004, .005, .9, fine=False), bone + s_)
            m.add(horn([o + d * .01 + UP * .012, o + d * .062 + UP * .018, o + d * .112 - UP * .018, o + d * .138 - UP * .062], [.036, .034, .022, .005], 10, 3, .35), bone + s_)
    for bone, o, d in (('arm2', A(.445, -.13, .52), A(.25, 1, .35)), ('leg2', A(.40, .545, .27), A(.10, 1, .55))):      # a spur behind elbow and hock
        o = o * A(q, 1, 1); d = unit(d * A(q, 1, 1))
        m.add(horn([o - d * .05, o + d * .03, o + d * .12 + UP * .03], [.040, .034, .006], 10, 3, .3), bone + s_)
EN, ED = A(*TAIL[-1]), unit(A(*TAIL[-1]) - A(*TAIL[-2]))
club = fuse([ball((.150, .175, .130), 20, 12).move(*(EN + ED * .03)), ball((.105, .11, .09), 16, 10).move(*(EN + ED * .13 + UP * .05)), ball((.10, .10, .08), 16, 10).move(*(EN - ED * .10 - UP * .01))], .02, 5, 1300)
m.add(strata(club, .018, .0065), 'tail4')
ex = unit(np.cross(ED, UP)); ey = np.cross(ex, ED)
for i, (a, k, L) in enumerate(((0, 1, .24), (pi, 1, .24), (pi / 2, .75, .21))):
    d = unit(ED * .75 + (ex * np.cos(a) + ey * np.sin(a)) * k)
    o = EN + ED * .03 + (ex * np.cos(a) * .10 + ey * np.sin(a) * .07)
    m.add(horn([o, o + d * L * .5, o + d * L * .85 + ED * .04, o + d * L + ED * .10], [.052, .046, .026, .005], 12, 4), 'tail4')

# ================================================================ the head: a long wedge of stone, the eyes deep under the gate
HP = math.radians(20)


def hd(P):
    """Head space (x left, y forward is minus, z up, origin at the joint) -> world: the snout points down a little."""
    P = np.asarray(P, float); c, s = np.cos(HP), np.sin(HP)
    return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * s, P[..., 1] * s + P[..., 2] * c], -1) + HO


def hg(g):
    g.v = hd(g.v); return g


hn = lambda n: hd(np.asarray(n, float)) - HO


def loft_(st, n=36, close=True, dz=0.0):
    """Boxy rings along the head: st = rows of (y, half width, top, bottom, squareness)."""
    a = np.linspace(0, 2 * pi, n, endpoint=False)
    rows = []
    for y, w, t, b_, e in spline(np.array(st, float), 3):
        ca, sa = np.cos(a), np.sin(a)
        rows.append(np.stack([np.sign(sa) * np.abs(sa) ** e * w, np.full(n, -y), np.where(ca > 0, np.abs(ca) ** e * t, -np.abs(ca) ** e * b_) + dz], 1))
    return rings(rows, close, 180)


hwarp = lambda x, y: .04 * y + .010 * np.sin(9 * x + 5 * y)
SK = [(-.06, .130, .120, .10, .85), (.03, .180, .150, .09, .80), (.12, .205, .150, .085, .76), (.20, .182, .118, .075, .74), (.28, .140, .088, .066, .76), (.37, .118, .076, .062, .76), (.45, .108, .070, .060, .78), (.505, .072, .036, .045, .84)]
g = loft_(SK)
lx, ly, lz = g.v.T
sock = gs(np.abs(lx) - .168, .040) * gs(ly + .215, .062) * gs(lz - .060, .034)
nos = gs(np.abs(lx) - .058, .018) * gs(ly + .482, .024) * gs(lz - .026, .020)
g.v[:, 0] -= np.sign(lx) * .034 * sock; g.v[:, 1] += .020 * nos
g = strata(g, .009, .0045, .80, .03, hwarp, crack=.005)
lx, ly, lz = g.v.T
sock = gs(np.abs(lx) - .155, .045) * gs(ly + .215, .070) * gs(lz - .060, .036)
nos = gs(np.abs(lx) - .058, .020) * gs(ly + .475, .028) * gs(lz - .026, .022)
g.tint('#1c0710', np.clip(1.05 * sock + 1.1 * nos, 0, 1))
g.tint('#2a0710', smoothstep(-g.normals()[:, 2], .6, .85) * smoothstep(np.abs(lx), .13, .11) * smoothstep(-ly, .08, .12))
m.add(kp(hg(g)), 'head')
JW = [(-.02, .115, .02, .085, .80), (.06, .165, .012, .105, .74), (.15, .176, .010, .100, .70), (.24, .150, .012, .086, .70), (.33, .122, .014, .074, .70), (.41, .108, .016, .070, .70), (.465, .086, .012, .058, .74), (.490, .058, .004, .040, .8)]
g = strata(loft_(JW, dz=-.078), .008, .0045, .80, .03, hwarp, crack=.005)
lx, ly, lz = g.v.T
g.tint('#2a0710', smoothstep(g.normals()[:, 2], .55, .85) * smoothstep(np.abs(lx), .15, .12) * smoothstep(-ly, .06, .10))
m.add(kp(hg(g)), 'jaw')
t = np.linspace(0, 1, 8)
g = sweep(np.stack([0 * t, -.08 - .32 * t, -.070 + .020 * np.sin(pi * t)], 1), UP, .070 * np.sqrt(np.clip(1 - t ** 3, .02, 1)), .014, .15, 12)
m.add(hg(g.paint('#7a2438').tint('#b84a5a', .7 * np.exp(-(g.u / .35) ** 2)).use('skin')), 'jaw')
for q, s_ in SIDES:
    for y, h_, r in ((.455, .078, .019), (.395, .034, .012), (.340, .054, .016), (.275, .028, .012)):      # teeth, up and down
        o = A(q * float(np.interp(y, (.26, .38, .46), (.130, .108, .088))), -y, -.046)
        m.add(hg(tube([o + UP * .02, o - UP * h_ * .5, o - UP * h_ + A(0, .006, 0)], [r, r * .85, r * .2], 8, 3, sharp=180).grad('#fff0da', '#c9a07c', 'z').use('bone')), 'head')
    for y, h_, r in ((.425, .058, .015), (.368, .030, .011), (.308, .038, .012)):
        o = A(q * float(np.interp(y, (.26, .38, .46), (.128, .104, .084))), -y, -.074)
        m.add(hg(tube([o - UP * .02, o + UP * h_ * .5 + A(q * .006, 0, 0), o + UP * h_ + A(q * .006, .006, 0)], [r, r * .85, r * .2], 8, 3, sharp=180).grad('#c9a07c', '#fff0da', 'z').use('bone')), 'jaw')
    # brow ledge, cheek ledge, a swept horn behind the jaw
    P = hd([(q * .050, -.345, .092), (q * .105, -.290, .112), (q * .172, -.205, .124), (q * .215, -.095, .140), (q * .235, .02, .165)])
    c = spline(P, 6); k = np.linspace(0, 1, len(c))
    g = sweep(c, hn(A(q * .5, -.2, 1)), np.interp(k, (0, .25, .6, .85, 1), (.020, .044, .054, .040, .012)), np.interp(k, (0, .3, .7, 1), (.014, .026, .026, .010)), -.18, 14)
    m.add(kp(g.paint(WINE).tint(RUST, smoothstep(g.normals()[:, 2], .1, .7)).tint(DEEP, (~g.top) * .8).use('stone')), 'head')
    m.add(horn(hd([(q * .130, -.03, -.085), (q * .225, .01, -.100), (q * .315, -.03, -.125), (q * .375, -.14, -.135)]), [.058, .050, .032, .006], 14, 5, .45), 'jaw')
    # the eye: a narrow slit of gold in the dark socket
    c0, n = hd(A(q * .152, -.222, .058)), unit(hn(A(q * 1, -.72, .16)))
    m.bone('eye' + s_, tuple(c0), tuple(c0 + UP * .08), 'head')
    sx = unit(np.cross(UP, n)); su = np.cross(n, sx)
    t = np.linspace(0, 2 * pi, 22, endpoint=False)
    for kk, col, l_, mt in ((1.25, '#1c0710', .004, 'bone'), (1.0, '#ffb02e', .010, 'glow:#ffb02e'), (.62, '#ffe9a0', .013, 'glow:#ffe08a')):
        ex_ = np.cos(t) * .046 * kk; ez_ = np.where(np.sin(t) > 0, .45, 1.0) * np.sin(t) * .021 * kk * (1 + .25 * np.cos(t) * -q) + q * .30 * ex_
        P = c0 + np.outer(ex_, sx) + np.outer(ez_, su) + n * l_
        g = Geo(np.vstack([P, P.mean(0) + n * .008]), [(i, (i + 1) % 22, 22) for i in range(22)], sharp=180)
        if (g.normals() @ n).sum() < 0:
            g.f = [f[::-1] for f in g.f]
        m.add(kp(g.paint(col).use(mt)), 'eye' + s_)
    m.add(kp(line(c0 + n * .021 + np.outer(np.linspace(-.016, .011, 5), su), n, .010, .003, '#1a0510', 'bone', .2)), 'eye' + s_)
m.add(horn(hd([(0, -.40, .055), (0, -.435, .105), (0, -.445, .165), (0, -.425, .215)]), [.042, .034, .020, .004], 12, 4, .4), 'head')

# ================================================================ the gate on its brow
# Gate space: x to its left, z up from the sill, d out to the front. S scales it, it is bent back at the sides and leans back.
GS, GL = .86, math.radians(20)
GO = hd(A(0, -.115, .112))
m.bone('gate', tuple(GO), tuple(GO + UP * .3), 'head')


def gp(P):
    P = np.asarray(P, float) * GS
    x, d, z = P[..., 0], P[..., 1], P[..., 2]
    y = -d + .34 * x ** 2
    c, s = np.cos(GL), np.sin(GL)
    return np.stack([x, y * c + z * s, -y * s + z * c], -1) + GO


def gg(g):
    """A part modelled as (x, -d, z) goes to its place on the brow."""
    P = g.v * A(1, -1, 1); g.v = gp(P); return kp(g)


def oline(pts, n):
    """Half an outline from the sill's middle up to the top -> n points all round, even steps, starting at the middle of the sill."""
    p = np.array(pts, float)
    c = np.vstack([p, (p * [-1, 1])[::-1][1:-1]])
    c = np.vstack([c, c[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    q = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(q, s, c[:, i]) for i in range(2)], 1)


NG = 88
OUT = oline([(0, 0), (.30, .01), (.52, .02), (.585, .06), (.61, .20), (.62, .45), (.60, .68), (.55, .84), (.45, .96), (.30, 1.045), (.15, 1.085), (0, 1.10)], NG)
INN = oline([(0, .035), (.18, .035), (.27, .035), (.275, .05), (.275, .20), (.275, .42), (.262, .52), (.215, .635), (.14, .72), (.07, .765), (0, .785)], NG)
for _ in range(3):
    OUT = (np.roll(OUT, 1, 0) + 2 * OUT + np.roll(OUT, -1, 0)) / 4
mixo = lambda k: OUT * (1 - k) + INN * k
row = lambda o, d: np.stack([o[:, 0], np.full(len(o), -d), o[:, 1]], 1)
cen = lambda o, k: (o - [0, .5]) * k + [0, .5]
# the wall: thick, its layers run through
rows = [row(cen(OUT, .55), -.135), row(cen(OUT, .86), -.130), row(cen(OUT, .97), -.105), row(cen(OUT, 1.0), -.055), row(cen(OUT, 1.0), .02), row(cen(OUT, .985), .062), row(mixo(.06), .085), row(mixo(.30), .100), row(mixo(.62), .098), row(mixo(.66), -.02)]
wall = _stitch(rows, True, 180)
gwarp = lambda x, y: .018 * np.sin(4 * x + 1.0) + .010 * np.sin(11 * x)
wall = strata(wall, .016, .008, 1.5, .33, gwarp, crack=.012, calm=.12, gully=.014)
wall.tint(SAND, .34 * smoothstep(wall.v[:, 1], .02, .10))                # its back is seen most, and lies in the shade
m.add(gg(wall), 'gate')
# the arch: three stepped mouldings and the door
AR = [(.50, .080, RUST), (.505, .150, RUST), (.53, .166, ROSE), (.63, .168, ROSE), (.655, .154, RUST), (.66, .110, DEEP), (.68, .108, DEEP), (.685, .138, WINE), (.70, .148, RUST), (.79, .148, RUST), (.81, .136, WINE), (.815, .090, DEEP), (.84, .088, DEEP), (.845, .112, SAND), (.86, .122, CREAM), (.93, .120, SAND), (.955, .106, ROSE), (.965, .045, DEEP), (.995, .040, DEEP)]
rows = [row(mixo(k), d) for k, d, _ in AR] + [row(cen(INN, .93), .052)]
g = _stitch(rows, False, 180)
if (g.normals()[NG * 9: NG * 10, 1]).mean() > 0:
    g.f = [f[::-1] for f in g.f]
c = np.repeat(np.array([rgb(c_) for *_, c_ in AR] + [rgb(WINE)]), NG, 0)
g.col[:, :3] = np.clip(c * (1 + .10 * np.sin(np.tile(np.arange(NG), len(rows)) * 1.9))[:, None], 0, 1)
blk = (np.tile(np.arange(NG), len(rows)) % 6 == 0) & np.isin(np.repeat(np.arange(len(rows)), NG), (2, 3, 8, 9))      # joints between the arch stones
blk &= np.tile(INN[:, 1] > .10, len(rows))
g.v[blk, 1] += .012; g.tint(DEEP, blk * .8)
m.add(gg(g.use('stone')), 'gate')
o = cen(INN, .93)
P = np.vstack([row(o, .052), row(cen(INN, .5), .058), [[0, -.060, .42]]])
f = [(i, (i + 1) % NG, NG + (i + 1) % NG, NG + i) for i in range(NG)] + [(NG + i, NG + (i + 1) % NG, 2 * NG) for i in range(NG)]
g = Geo(P, f, mat='stone', sharp=180)
if g.normals()[:, 1].mean() > 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = ramp([(0, '#4a1420'), (1, '#8a2c2a')], g.v[:, 2] / .78)
m.add(gg(g), 'gate')
R_ = lambda g_: m.add(gg(g_), 'gate')
F_N = A(0, -1, 0)
# the relief: a sun over the pass, two drakes that rise to it from the sill
SC = A(0, -.062, .535)
for i in range(12):
    a = 2 * pi * i / 12; d = A(np.sin(a), 0, np.cos(a))
    P = np.array([SC + d * r for r in np.linspace(.088, .150 if i % 2 == 0 else .125, 5)])
    R_(line(P, F_N, .026, .020, CREAM if i % 2 == 0 else SAND, 'stone', .1))
b = np.linspace(0, 2 * pi, 32, endpoint=False)
rows = [np.stack([SC[0] + np.sin(b) * r, np.full(32, -d), SC[2] + np.cos(b) * r], 1) for r, d in ((.082, .05), (.080, .085), (.070, .092), (.060, .086), (.056, .072), (.050, .074), (.034, .092), (.012, .098))]
g = _stitch(rows, True, 180)
if g.normals()[32 * 6: 32 * 7, 1].mean() > 0:
    g.f = [q[::-1] for q in g.f]
g.col[:, :3] = np.vstack([np.repeat(np.array([rgb(x) for x in (WINE, G0, G2, G1, G0, G0, G1, G2)]), 32, 0), [rgb(G0), rgb(G2)]])
R_(g.use('metal'))
for q in (1, -1):
    P = np.array([(q * .025, -.060, .085), (q * .120, -.060, .070), (q * .200, -.060, .120), (q * .205, -.062, .205), (q * .130, -.064, .255), (q * .070, -.064, .305), (q * .095, -.066, .375), (q * .165, -.066, .410), (q * .195, -.066, .485), (q * .160, -.066, .560)])
    g = tube(P, [.010, .018, .025, .029, .030, .029, .026, .022, .020, .015], 10, 5, sharp=180)
    g.col[:, :3] = ramp([(0, WINE), (.45, ROSE), (1, CREAM)], np.clip((-.045 - g.v[:, 1]) / .045, 0, 1))
    R_(g.use('stone'))
    h0 = P[-1]
    R_(tube([h0 + A(q * .012, 0, -.004), h0 + A(-q * .018, -.008, .012), h0 + A(-q * .052, -.004, -.002)], [.020, .023, .008], 10, 4, sharp=180).paint(CREAM).use('stone'))
    R_(tube([h0 + A(q * .004, -.006, .012), h0 + A(q * .030, -.010, .040), h0 + A(q * .034, -.010, .075)], [.010, .008, .002], 7, 3, sharp=180).paint(CREAM).use('stone'))
    for i, (x, z, a, L) in enumerate(((.232, .165, .5, .05), (.165, .275, -1.0, .05), (.052, .345, 1.2, .045), (.205, .455, .8, .045))):      # fins of the drakes
        d = A(q * np.cos(a), 0, np.sin(a)) * L
        o_ = A(q * x, -.066, z)
        R_(line(np.array([o_ - d * .4, o_ + d * .3, o_ + d + A(0, 0, .012)]), F_N, .028, .014, SAND, 'stone', .15))
# towers to both sides: round, banded, a cap ledge, a slit, and a great horn on each
for q in (1, -1):
    x0 = q * .500
    b = np.linspace(0, 2 * pi, 30, endpoint=False)
    pr = [(.090, -.045), (.150, -.030), (.158, .03), (.140, .10), (.128, .30), (.122, .60), (.124, .86), (.120, .93)]
    rows = [np.stack([x0 + np.sin(b) * r, -.075 - np.cos(b) * r * .95, np.full(30, z)], 1) for r, z in pr]
    R_(strata(_stitch(rows, True, 180), .013, .0075, 1.35, .16, gwarp, crack=.010, calm=.1))
    for z0, z1, r0, c_, tp in ((.915, .970, .150, SAND, None), (.965, 1.045, .172, RUST, ROSE), (1.040, 1.085, .140, WINE, None)):
        g = ledge(x0, -.075, r0, r0, z0, z1, c_, z0 * 9 + q, 0.0, .014, 36, tp, .45)
        R_(g)
    P = [(x0, -.075, 1.04), (x0 + q * .035, -.085, 1.17), (x0 + q * .115, -.060, 1.30), (x0 + q * .150, .02, 1.44), (x0 + q * .110, .11, 1.56)]
    R_(horn(P, [.108, .094, .070, .040, .006], 18, 5, .50))
    for i in range(2):                                                  # rings of growth at the foot of the horn
        c = np.array(P[0]) + (np.array(P[1]) - P[0]) * (.35 + .42 * i); r = .104 - .009 * i
        R_(tube([c + A(np.cos(x) * r, np.sin(x) * r * .92, 0) for x in np.linspace(0, 2 * pi, 17)], .010, 6, 1, sharp=180).paint('#7a4030').use('bone'))
    R_(line(np.array([(x0, -.205, .44), (x0, -.207, .52), (x0, -.205, .60)]), F_N, .034, .005, '#1c0710', 'stone', .5))
    R_(line(np.array([(x0 - q * .0, -.200, .635), (x0, -.205, .66)]), F_N, .070, .014, SAND, 'stone', .8))
# battlements along the top, worn, one broken off
for i, (x, h_, w_) in enumerate(((-.285, .115, .115), (-.095, .135, .120), (.095, .070, .115), (.285, .120, .115))):
    z = float(np.interp(abs(x), (0, .15, .30, .45), (1.10, 1.085, 1.045, .96)))
    a = np.linspace(0, 2 * pi, 20, endpoint=False)
    sq = lambda v, e=.55: np.sign(v) * np.abs(v) ** e
    j = 1 + .05 * np.sin(3 * a + i)
    rows = [np.stack([x + sq(np.sin(a)) * (w_ * .62 + e) * j, -.0 - sq(np.cos(a)) * (.085 + e) * j, np.full(20, z + zz) + (.035 * np.sin(a) if i == 2 and zz > .03 else 0)], 1)
            for e, zz in ((-.01, -.09), (0, -.02), (.008, .02), (.004, h_ * .55), (.012, h_ * .62), (.016, h_ * .85), (.004, h_), (-.03, h_ + .008))]
    g = _stitch(rows, True, 180)
    c = np.repeat(np.array([rgb(q_) for q_ in (DEEP, WINE, RUST, RUST, SAND, ROSE, ROSE, SAND)]), 20, 0)
    g.col[:, :3] = np.vstack([c, [rgb(DEEP), rgb(SAND)]])
    R_(g.use('stone'))
# the teeth of the portcullis under the sill
for i, x in enumerate((-.38, -.23, -.08, .08, .23, .38)):
    L = .105 if abs(x) > .3 else .085
    R_(horn([(x, -.066, -.012), (x, -.076, -.03), (x, -.078, -.02 - L * .6), (x, -.070, -.02 - L)], [.044, .042, .026, .004], 10, 3, .30))
R_(line(np.array([(x, -.105, .012 + .004 * np.sin(20 * x)) for x in np.linspace(-.46, .46, 19)]), F_N + A(0, 0, .3), .020, .012, G1, 'metal', .3))
# gold in the cracks
for v in ([(-.40, .90), (-.33, .84), (-.345, .76), (-.27, .69), (-.255, .62)], [(-.345, .76), (-.40, .70), (-.395, .62)], [(.36, .20), (.33, .28), (.37, .36), (.335, .45), (.35, .52)], [(.33, .28), (.295, .33)], [(.12, .99), (.17, .92), (.145, .86), (.20, .80)]):
    c = spline(np.array([(a, b, 0) for a, b in v], float), 4)
    R_(line(np.stack([c[:, 0], np.full(len(c), -.126), c[:, 1]], 1), F_N, .024, .014, G1))
# the back of the gate: two buttresses, grass on the wall
for q in (1, -1):
    P = [(q * .22, .125, .98), (q * .235, .165, .75), (q * .22, .205, .45), (q * .17, .23, .15), (q * .12, .20, -.02)]
    g = tube(P, [.045, .062, .078, .085, .07], 14, 4, sharp=180)
    g = strata(g, .012, .0075, 1.4, .10, gwarp, crack=.009)
    R_(g.tint(SAND, np.full(len(g.v), .25)))
for i, (x, z, d) in enumerate(((.19, 1.075, -.03), (-.19, 1.07, .0), (.40, .99, -.08), (.0, 1.105, -.06))):
    o = gp(A(x, d, z))
    m.add(tuft(o, A(x * .4, .25, 1), 9, .12 if i else .15, 20 + i), 'gate')

# ================================================================ effects
FAR = A(0, 9, .5)
loc = lambda p: tuple(np.asarray(p, float) - FAR)


def fxnew(n, parts, d=UP):
    m.bone(n, FAR, FAR + unit(d) * .4, 'root')
    for g in parts:
        m.add(g.move(*FAR), n)
    return n


def slab(rx, ry, h, seed, al=1.0, cols=(WINE, ROSE, RUST)):
    """A flat broken piece of layered rock: three layers, corners knocked off."""
    r = np.random.default_rng(seed)
    n = 7
    a = np.sort(np.arange(n) * 2 * pi / n + r.uniform(-.3, .3, n)); k = r.uniform(.75, 1.1, n)
    base_ = np.stack([np.cos(a) * rx * k, np.sin(a) * ry * k], 1)
    v, f, c = [], [], []
    z = -h / 2
    for j, cl in enumerate(cols):
        z1 = z + h / 3; e0, e1 = (.92, 1.0, .86)[j], (.98, .95, .80)[j]
        for i in range(n):
            i1 = (i + 1) % n; q = len(v)
            v += [(*base_[i] * e0, z), (*base_[i1] * e0, z), (*base_[i1] * e1, z1), (*base_[i] * e1, z1)]
            t = .80 + .35 * (.5 + .5 * np.cos(a[i] - 2.2)); c += [np.clip(np.array(rgb(cl)) * t * x, 0, 1) for x in (.75, .75, 1.05, 1.05)]
            f.append((q, q + 1, q + 2, q + 3))
        z = z1
    for zz, e, cl, up_ in ((-h / 2, .92, DEEP, False), (h / 2, .80, ROSE, True)):
        q = len(v); v += [(*b * e, zz) for b in base_]; c += [np.array(rgb(cl)) * 1.05] * n
        f.append(tuple(range(q, q + n)) if up_ else tuple(range(q + n - 1, q - 1, -1)))
    return Geo(np.array(v), f, np.concatenate([np.clip(np.array(c), 0, 1), np.full((len(v), 1), al)], 1), mat='fx', sharp=180)


def fan(n, L, W, c, up=0.0, al=(1, .95, .5), a0=0.0, a1=2 * pi, alt=.62):
    o = []
    for i in range(n):
        b = a0 + (a1 - a0) * i / n; d = A(np.cos(b), np.sin(b), up); k = 1 if i % 2 == 0 else alt
        g = petal(d * .14 * L, d, UP, L * k, W, -8, bud(7, .85, .30, .40), .06 * W, 0, 6)
        g.col[:, :3] = ramp([(0, c[0]), (.5, c[1]), (1, c[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), al)
        o.append(g.use('fx'))
    return o


def wisp(r0, r1, a0, a1, z, w, seed=0, al=.55, cols=('#fff0d8', '#e9b98c', '#c98262')):
    """Blown sand: a thin curling veil, open at its ends, never a ball."""
    t = np.linspace(0, 1, 16); a = a0 + (a1 - a0) * t; r = r0 + (r1 - r0) * t
    P = np.stack([np.cos(a) * r, np.sin(a) * r, z * np.sin(pi * t * .9) + .04 + .03 * np.sin(6 * t + seed)], 1)
    out = ux(np.stack([np.cos(a), np.sin(a), 0 * a + .8], 1))
    ww = w * np.sin(pi * np.clip(t * .94 + .03, 0, 1)) ** .7
    R = [P + out * (k * ww)[:, None] + UP * (.03 * k * k) for k in (-.5, -.2, .15, .5)]
    g = grid(np.array(R), np.broadcast_to(UP, (4, 16, 3)), 'fx')
    k = np.repeat([0, .35, .7, 1], 16)
    g.col[:, :3] = ramp([(0, cols[2]), (.5, cols[1]), (1, cols[0])], k)
    g.col[:, 3] = al * np.interp(k, (0, .35, .7, 1), (.10, .8, 1, .25)) * np.tile(np.sin(pi * np.clip(t * .96 + .02, 0, 1)) ** .6, 4)
    return g


Y0, Y1, Y2 = '#fff6da', '#ffcf74', '#e08a34'
fxnew('fx_ring', [disc_ring(1.0, .15, 56, Y0, '#d98a5c', .95, .1), disc_ring(1.14, .04, 56, ROSE, RUST, .9, .5)])
fxnew('fx_ring2', [disc_ring(1.0, .12, 56, Y0, '#d98a5c', .9, .1)])
crk = []                                                                # the ground splits: broken lines that fork, a little gold in their depth
_q = np.random.default_rng(3)


def crack(a, R, w, depth=0):
    n = 7; r = np.linspace(.0 if not depth else .02, 1, n) * R
    b = a + np.concatenate([[0], np.cumsum(_q.uniform(.10, .20, n - 1) * np.where(np.arange(n - 1) % 2, 1, -1))]) * (1.0 if depth else .9)
    return np.stack([np.cos(b) * r, np.sin(b) * r, 0 * r + .02], 1)


for i in range(8):
    a = -pi / 2 + (i - 3.5) * .62 + .1 * np.sin(i * 3)
    P = crack(a, 1.0 + .3 * (i % 2), .07); L_ = [(P, .075)]
    if i % 2:
        L_.append((P[3] + (crack(a + .75, .42, .05, 1) - A(0, 0, .02)), .045))
    for P_, w_ in L_:
        P_ = np.repeat(P_, 2, 0) + 0; t_ = np.linspace(0, 1, 7); t2 = np.linspace(0, 1, 14)
        P_ = np.stack([np.interp(t2, t_, P_[::2, k]) for k in range(3)], 1)
        T_ = ux(np.gradient(P_, axis=0)); sd = np.stack([-T_[:, 1], T_[:, 0], 0 * t2], 1)
        for w, c, h, a_ in ((w_ * 1.7, '#2a0e14', 0, .92), (w_ * .45, '#ffb648', .008, .8)):      # wide where it begins, a hair at its end
            ww = (w * .5 * (1 - t2) ** .8 * (1 + .25 * np.sin(t2 * 23 + i)))[:, None]
            g = grid(np.array([P_ - sd * ww, P_ + sd * ww]) + UP * h, np.broadcast_to(UP, (2, 14, 3)), 'fx', c)
            g.col[:, 3] = np.tile(a_ * (np.interp(t2, (0, .8, 1), (1, 1, .4)) if not h else np.interp(t2, (0, .45), (1, 0))), 2); crk.append(g)
fxnew('fx_crack', crk)
fxnew('fx_star', fan(14, 1.25, .26, (Y0, Y1, Y2), .0) + [disc_ring(.34, .34, 28, Y1, '#fffdf2', .9, 1, .01)])                   # the blow (turned upright in the clip)
fxnew('fx_star2', fan(9, .75, .22, ('#ffffff', Y0, Y1), .5))
for i in range(12):                                                     # flying slabs of layered rock
    s_ = .8 + .25 * (i % 3)
    fxnew(f'fx_slab{i}', [slab(.125 * s_, .095 * s_, .085 * s_, i)])
for i in range(8):                                                      # veils of sand
    fxnew(f'fx_sand{i}', [wisp(.10, .55, -.5, .9, .16, .26, i), wisp(.02, .40, .5, 2.2, .10, .18, i + 3, .42)])
for i in range(5):                                                      # ledges that break out of the ground under the enemy
    k = 1.15 - .16 * abs(i - 2)
    P_ = []
    for x, y, rx, ry, z0, z1, sd_, cl in ((0, 0, .27, .17, -.12, .34, 0, (WINE, RUST, SAND)), (.03, .02, .21, .13, .33, .62, 1, (ROSE, RUST, ROSE)), (.0, .04, .145, .095, .61, .90, 2, (WINE, RUST, SAND)), (-.22, -.09, .13, .10, -.10, .26, 3, (WINE, ROSE, RUST)), (.24, -.06, .11, .09, -.10, .38, 4, (RUST, WINE, ROSE))):
        g = slab(rx * k, ry * k, (z1 - z0) * k, 30 + 7 * i + sd_, cols=cl)
        P_.append(g.move(x * k, y * k, (z0 + z1) / 2 * k))
    fxnew(f'fx_reef{i}', P_)
for i in range(2):                                                      # wind lines of the charge
    P = np.stack([np.full(12, 0.), np.linspace(-.5, .9, 12), .05 * np.sin(np.linspace(0, 4, 12) + i)], 1)
    g = line(P, A(1, 0, .5), .09, .004, Y0, 'fx', .05); g.col[:, 3] = np.tile(np.linspace(.75, .0, 12), 4)
    fxnew(f'fx_wind{i}', [g])
for i, (q, _) in enumerate(SIDES):                                      # light in the arrow slits, and in the sun on the door
    n = f'fx_slit{i}'
    c = gp(A(q * .5, .212, .52)); m.bone(n, tuple(c), tuple(c + UP * .2), 'gate')
    g = Geo(np.array([(q * .5 + x, -.216 + abs(x) * .3, .52 + z) for x, z in ((0, .13), (.026, .06), (.026, -.06), (0, -.13), (-.026, -.06), (-.026, .06))]), [(0, 5, 4, 3, 2, 1)], mat='fx', sharp=180)
    if g.normals()[0, 1] > 0:
        g.f = [f[::-1] for f in g.f]
    m.add(gg(g.paint('#ffd070', alpha=.98)), n)
c = gp(A(0, .110, SC[2]))
m.bone('fx_sun', tuple(c), tuple(c + UP * .2), 'gate')
sg = many(fan(12, .24, .055, (Y0, Y1, Y2), 0.0, (.95, .8, .2)) + [disc_ring(.075, .075, 28, Y0, '#ffffff', .85, 1, .004)])
sg.v = np.stack([sg.v[:, 0], np.full(len(sg.v), -.118) - sg.v[:, 2] * .2, sg.v[:, 1] + SC[2]], 1)
if sg.normals()[:, 1].mean() > 0:
    sg.f = [f[::-1] for f in sg.f]
m.add(gg(sg), 'fx_sun')

# walls of living rock left and right of the gate: per side four layers that rise out of one another
WN = []


def wall_(q, k, seed):
    """Layer k of the wall on side q: a curved block of cliff round the flank, thinner and shorter towards the top, uneven at its ends."""
    z0, z1 = ((-.02, .34), (.32, .62), (.60, .88), (.86, 1.10))[k]
    th = (.30, .25, .21, .16)[k]
    a0, a1 = math.radians((38, 41, 45, 50)[k] + 2 * np.sin(seed)), math.radians((140, 131, 118, 101)[k] + 4 * np.sin(seed * 2))
    nb = (6, 5, 4, 3)[k]                                                # blocks with upright joints, each set a little apart from its neighbour
    r = np.random.default_rng(int(seed * 100))
    cut = np.linspace(0, 1, nb + 1); cut[1:-1] += r.uniform(-.05, .05, nb - 1)
    o_, h_ = r.uniform(-.055, .075, nb), r.uniform(-.075, .060, nb)
    t, out_, hh = [], [], []
    for b in range(nb):
        for e, dent in ((.0, .045), (.09, .0), (.5, -.012), (.91, .0), (1.0, .045)):
            t.append(cut[b] + (cut[b + 1] - cut[b]) * e); out_.append(o_[b] - dent); hh.append(h_[b] - dent * .6)
    n = len(t); t, out_, hh = np.array(t), np.array(out_), np.array(hh)
    a = a0 + (a1 - a0) * t
    C0 = np.stack([np.sin(a) * 1.04, .05 - np.cos(a) * 1.36], 1); no = ux(np.stack([np.sin(a) / 1.04, -np.cos(a) / 1.36], 1))
    end = np.where((t < .01) | (t > .99), .55, 1.0)
    outl = np.vstack([C0 + no * (th * .5 * end + out_)[:, None], (C0 - no * (th * .5 * end + out_ * .3)[:, None])[::-1]])
    ce = np.vstack([C0, C0[::-1]])
    top_ = np.concatenate([hh, hh[::-1]])
    rows = [np.column_stack([ce + (outl - ce) * e, np.full(2 * n, z) + top_ * w]) for e, z, w in ((.94, z0, 0), (1.0, z0 + .03, 0), (.97, z0 + (z1 - z0) * .5, .4), (1.05, z1 - .040, 1), (.97, z1 - .004, 1), (.45, z1 + .010, 1))]
    N_ = 2 * n
    g = _stitch(rows, False, 180)
    b_ = len(g.f)
    v0 = N_ * 5
    g.f += [(v0 + i, v0 + i + 1, v0 + N_ - 2 - i, v0 + N_ - 1 - i) for i in range(n - 1)]
    if (g.normals()[N_ * 2: N_ * 2 + n, :2] * no).sum() < 0:
        g.f = [f[::-1] for f in g.f]
    g.v[:, 0] *= q
    if q < 0:
        g.f = [f[::-1] for f in g.f]
    g = strata(g, .026, .009, 1.7, .10 + .23 * k, lambda x, y: .03 * np.sin(2.4 * y + x), crack=.012, calm=.25, dust=.85)
    return g


for i, (q, _) in enumerate(SIDES):
    for k in range(4):
        n = f'fx_wall{i}{k}'
        z0 = (-.02, .32, .60, .86)[k]
        m.bone(n, (q * 1.0, 0, max(z0, 0)), (q * 1.0, 0, max(z0, 0) + .3), 'root'); WN.append((n, i, k))
        m.add(wall_(q, k, 1.3 * i + k * 2.1), n)
        if k in (1, 2, 3):                                              # a vein of gold, and grass on the ledges
            a = math.radians((66, 74, 80)[k - 1]); zt = (.62, .88, 1.10)[k - 1]
            m.add(tuft(A(q * np.sin(a) * 1.08, .05 - np.cos(a) * 1.41, zt), A(q * .3, 0, 1), 8, .13, 40 + k + 4 * i), n)

# ================================================================ moves
m._stance = {}
FEET = {k + s: np.array(m.bones[k + '3' + s][0]) for k in ('arm', 'leg') for s in ('.L', '.R')}


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


GDOWN = A(0, -1.16, .115)                                               # where the sill of the gate stands when it is down


def play(name, L, poses, feet=None, keys=None, down=None, wall=None, loop=False, step=2, **ev):
    """poses: {frame: {bone: rot or dict}}; feet: {frame: {'arm.L': (dx, dy, dz, pitch)}}, planted where nothing is said;
    down(f) 0..1: the gate comes off the brow and stands upright on the ground before it; wall(f, i, k) 0..1: how far a layer has risen."""
    K = {f: dict(p) for f, p in poses.items()}
    for f, p in (keys or {}).items():
        K.setdefault(f, {}).update(p)
    ft = {0: {}, L: {}}; ft.update(feet or {})
    fr = sorted(ft)
    tab = {l: np.array([ft[f].get(l, (0, 0, 0, 0)) for f in fr], float) for l in FEET}

    def live(a, f):
        for l, p0 in FEET.items():
            k, s = l[:3], l[3:]; q = 1 if s == '.L' else -1
            d = np.array([float(pchip(fr, list(tab[l][:, i]), float(f))) for i in range(4)])
            a.reach(k + '1' + s, k + '2' + s, k + '3' + s, p0 + d[:3] * [q, 1, 1], (q * .5, 1.2, .2) if k == 'arm' else (q * .6, -1.2, .2), quat((d[3], 0, 0)))
        c = down(f) if down else 0
        if c > 1e-3:
            p = a.at('gate', m.bones['gate'][0]); W = a.d('gate').to_quaternion()
            jolt = curve(f, down.jolt) if hasattr(down, 'jolt') else 0
            tgt = Vector(GDOWN + A(0, jolt, 0)); lift = Vector((0, -.46, .12)) * math.sin(pi * min(c, 1))      # it swings out over the snout on its way
            a.put('gate', p.lerp(tgt, min(c, 1)) + lift, W.slerp(Quaternion((1, 0, 0), math.radians(20 - 3)), min(c, 1)))
        for n, i, k in WN if wall else ():
            z = wall(f, i, k)
            if z > .01:
                a._set(n, None, Vector((0, 0, -.27 * (1 - z) if k else 0)), (.90 + .10 * z, .90 + .10 * z, max(z, .02)) if not k else (.86 + .14 * z, .86 + .14 * z, 1))
    soft = [dict(bones=TB, w=.55, gain=.55, amp=2.4 if loop else 1.2, axis=(0, 0, 1), cycles=1, lag=.6, most=20),
            dict(bones=RB, w=.40, gain=.8, amp=4.0, axis=(0, 1, 0), cycles=2 if loop else 1, lag=.8, most=34)]
    m.clip(name, L, Act(m, L, K, live, soft, loop, step).done(), loop=loop, **ev)


def blink(K, *fr):
    for f in fr:
        for g, k in ((f - 3, 1), (f, .12), (f + 4, 1)):
            for e in ('eye.L', 'eye.R'):
                K.setdefault(g, {})[e] = dict(scale=(1, k, 1))
    return K


K = blink({}, 33, 74)
for i, (f0, x, y) in enumerate(((8, .26, .30), (50, -.24, -.10))):       # now and then sand trickles from a ledge
    show(K, f'fx_sand{i}', (f0, .15, loc(A(x, y, 1.16)), (0, 60 * np.sign(x), 0)), (f0 + 9, .42, loc(A(x * 1.45, y, 1.02)), (0, 75 * np.sign(x), 10)), (f0 + 24, .5, loc(A(x * 1.7, y, .72)), (0, 85 * np.sign(x), 24)), (f0 + 33, 0, loc(A(x * 1.75, y, .55)), (0, 90 * np.sign(x), 30)))
play('idle', 90, {0: {}, 22: dict(hips=dict(loc=(.012, 0, .004), rot=(0, 1, 0)), neck=(0, 0, 3), head=(0, -2, 5)), 45: dict(hips=dict(loc=(0, 0, -.022)), chest=(-2, 0, 0), neck=(4, 0, 0), head=(-3, 0, -2), jaw=(5, 0, 0)),
                  68: dict(hips=dict(loc=(-.012, 0, .004), rot=(0, -1, 0)), head=(0, 2, -6), neck=(0, 0, -3))}, keys=K, loop=True, step=3)

# attack: it roars, scrapes the ground, lowers the gate and rams with all its weight; the cliff breaks out under the enemy
ATT, HIT, RUN = 74, 38, -1.72
LOW = dict(neck=(34, 0, 0), head=(26, 0, 0), jaw=(0, 0, 0))
B = lambda y, z, p, **k: dict(hips=dict(loc=(0, y, z), rot=(p, 0, 0)), **k)
P = {6: B(.12, .03, -7, neck=(-12, 0, 0), head=(-10, 0, 0), jaw=(28, 0, 0), chest=(-4, 0, 0)), 11: B(.22, -.05, -2, neck=(8, 0, 0), head=(8, 0, 0), jaw=(8, 0, 0)),
     17: B(.32, -.13, 3, chest=(3, 0, 0), **LOW), 22: B(.02, .00, -5, **LOW), 27: B(-.62, -.06, 5, chest=(3, 0, 0), **LOW), 32: B(-1.22, .01, -4, **LOW), 36: B(-1.70, -.06, 3, chest=(4, 0, 0), **LOW),
     HIT: B(-1.94, -.05, 0, neck=(20, 0, 0), head=(16, 0, 0)), HIT + 3: B(-1.86, .04, -6, chest=(-4, 0, 0), neck=(2, 0, 0), head=(0, 0, 0), jaw=(20, 0, 0)),
     HIT + 8: B(-1.80, -.04, -2, neck=(0, 0, 0), head=(2, 0, 0), jaw=(10, 0, 0)), 50: B(-1.72, -.02, 0, neck=(3, 0, 0), head=(3, 0, 0)), 59: B(-.80, -.02, 0, neck=(3, 0, 2), head=(3, 0, 3)), 70: B(-.02, -.02, 0)}
# steps of each foot: (frame, y, height, pitch)




ST_ = dict(
    zip(('arm.L', 'arm.R', 'leg.L', 'leg.R'), (
        [(8, 0, 0, 0), (11, -.16, .12, 10), (14, .18, .02, -14), (19, .18, 0, 0), (22, -.30, .20, 16), (25, -.77, 0, 0), (28, -.77, 0, 0), (31, -1.3, .20, 16), (34, RUN - .05, 0, 0), (47, RUN - .05, 0, 0), (50, -1.3, .12, -10), (53, -.86, 0, 0), (57, -.86, 0, 0), (60, -.4, .12, -10), (63, 0, 0, 0)],
        [(18, 0, 0, 0), (21, -.35, .20, 16), (24, -.67, 0, 0), (27, -.67, 0, 0), (30, -1.2, .20, 16), (33, RUN + .10, 0, 0), (52, RUN + .10, 0, 0), (55, -1.2, .12, -10), (58, -.86, 0, 0), (62, -.86, 0, 0), (65, -.4, .12, -10), (68, 0, 0, 0)],
        [(21, 0, 0, 0), (24, -.35, .18, 16), (27, -.72, 0, 0), (30, -.72, 0, 0), (33, -1.2, .20, 16), (36, RUN + .10, 0, 0), (52, RUN + .10, 0, 0), (55, -1.2, .12, -10), (58, -.86, 0, 0), (62, -.86, 0, 0), (65, -.4, .12, -10), (68, 0, 0, 0)],
        [(22, 0, 0, 0), (25, -.35, .18, 16), (28, -.62, 0, 0), (32, -.62, 0, 0), (35, -1.2, .20, 16), (HIT, RUN + .25, 0, 0), (47, RUN + .25, 0, 0), (50, -1.2, .12, -10), (53, -.86, 0, 0), (57, -.86, 0, 0), (60, -.4, .12, -10), (63, 0, 0, 0)])))
fr_ = sorted({0, ATT} | {k[0] for t in ST_.values() for k in t})
F_ = {f: {l: (0, *(float(pchip([0] + [k[0] for k in t] + [ATT], [0] + [k[j] for k in t] + [0], float(f))) for j in (1, 2, 3))) for l, t in ST_.items()} for f in fr_}
K = blink({}, 64)
TG = A(0, -3.30, 0); c_ = A(0, -3.20, .80)
for i, (f, x, y) in enumerate(((13, .42, -.2), (25, .42, -1.1), (27, -.40, .0), (33, -.42, -1.9))):      # sand under the feet
    show(K, f'fx_sand{i}', (f, .4, loc(A(x, y, .03))), (f + 4, 1.0, loc(A(x * 1.2, y + .15, .06)), (0, 0, 20)), (f + 9, .8, loc(A(x * 1.4, y + .35, .16)), (0, 0, 40)), (f + 12, 0, loc(A(x * 1.5, y + .4, .2)), (0, 0, 50)))
for i, q in enumerate((1, -1)):
    show(K, f'fx_wind{i}', (24, .6, loc(A(q * .62, -.9, 1.0))), (29, (1, 1.3, 1), loc(A(q * .66, -1.5, 1.0))), (35, (1, 1.5, 1), loc(A(q * .68, -2.2, .95))), (HIT, 0, loc(A(q * .70, -2.4, .95))))
show(K, 'fx_star', (HIT - 1, .3, loc(c_), (80, 0, 0)), (HIT + 1, 1.15, loc(c_), (80, 0, 10)), (HIT + 4, .9, loc(c_), (80, 0, 22)), (HIT + 8, 0, loc(c_), (80, 0, 30)))
show(K, 'fx_star2', (HIT - 1, .4, loc(c_), (80, 0, 0)), (HIT + 2, 1.2, loc(c_), (80, 0, -14)), (HIT + 6, 0, loc(c_), (80, 0, -24)))
show(K, 'fx_ring', (HIT, .3, loc(TG + UP * .03)), (HIT + 5, 1.2, loc(TG + UP * .03)), (HIT + 9, 1.6, loc(TG + UP * .03)), (HIT + 12, 0, loc(TG + UP * .03)))
show(K, 'fx_crack', (HIT - 1, (.3, .3, 1), loc(A(0, -2.7, .005))), (HIT + 3, 1.15, loc(A(0, -2.7, .005))), (HIT + 17, 1.15, loc(A(0, -2.7, .005))), (HIT + 23, (1.1, .1, 1), loc(A(0, -2.7, .005))), (HIT + 24, 0, loc(A(0, -2.7, .005))))
for i in range(5):                                                      # the reef: ledges in a half ring, leaning outwards
    b = -pi / 2 + (i - 2) * .62; p = loc(TG + A(np.cos(b) * .72, np.sin(b) * .55 + .10, 0)); r_ = (-12 * np.sin(b) * -1, 12 * np.cos(b), math.degrees(b) + 90)
    t0 = HIT + abs(i - 2)
    show(K, f'fx_reef{i}', (t0, (.6, .6, .1), p, r_), (t0 + 3, (1.1, 1.1, 1.25), p, r_), (t0 + 6, 1.05, p, r_), (t0 + 15, 1.05, p, r_), (t0 + 21, (.8, .8, .05), p, r_), (t0 + 22, 0, p, r_))
for i in range(12):
    b = 2 * pi * i / 12 + .2; d = A(np.cos(b), np.sin(b) * .8, 0); z = .35 + .30 * (i % 3)
    show(K, f'fx_slab{i}', (HIT, .5, loc(c_ - UP * .2)), (HIT + 5, 1.1, loc(c_ + d * (.95 + .25 * (i % 2)) + UP * z), (70, 40, 60 * (i % 3))), (HIT + 12, 1.0, loc(c_ + d * (1.45 + .3 * (i % 2)) + UP * (z - .55)), (170, 90, 110 * (i % 3))), (HIT + 17, .9, loc(c_ + d * (1.65 + .3 * (i % 2)) - UP * .74), (180, 100, 130 * (i % 3))), (HIT + 24, 0, loc(c_ + d * 1.7 - UP * .78), (180, 100, 130 * (i % 3))))
for i in range(4, 8):
    b = pi / 2 * (i - 4) + .5; d = A(np.cos(b), np.sin(b), 0)
    show(K, f'fx_sand{i}', (HIT, .5, loc(TG + d * .3), (0, 0, math.degrees(b))), (HIT + 6, 1.7, loc(TG + d * .8 + UP * .05), (0, 0, math.degrees(b) + 25)), (HIT + 14, 1.8, loc(TG + d * 1.15 + UP * .15), (0, 0, math.degrees(b) + 50)), (HIT + 20, 0, loc(TG + d * 1.3 + UP * .2), (0, 0, math.degrees(b) + 60)))
play('attack', ATT, P, F_, K, step=1, hit=HIT)

# defend: the gate drops before it like a portcullis, the cliff rises layer by layer on both sides, light stands in the slits
DEF, GA, GB = 68, 13, 46
TUCK = dict(hips=dict(loc=(0, .16, -.20), rot=(2, 0, 0)), chest=(4, 0, 0), neck=(16, 0, 0), head=(2, 0, 0), tail0=(8, 0, 16), tail1=(0, 0, 22), tail2=(0, 0, 24), tail3=(0, 0, 22))
IN = {**{l: (.05, .06, 0, 0) for l in ('arm.L', 'arm.R')}, **{l: (.05, .0, 0, 0) for l in ('leg.L', 'leg.R')}}
P = {4: dict(hips=dict(loc=(0, .03, .04), rot=(-6, 0, 0)), neck=(-10, 0, 0), head=(-8, 0, 0), jaw=(16, 0, 0)), GA - 2: TUCK, 26: TUCK, 28: dict(TUCK, root=dict(loc=(0, .05, 0))), 33: dict(TUCK, root=dict(loc=(0, .01, 0))), 38: TUCK, GB: TUCK,
     GB + 10: dict(hips=dict(loc=(0, 0, .02), rot=(-4, 0, 0)), neck=(-6, 0, 0), head=(-6, 0, 0), jaw=(14, 0, 0))}


def dn(f):
    return curve(f, {0: 0, 3: 0, 10: 1.0, GB + 1: 1.0, GB + 9: 0, DEF: 0})


dn.jolt = {0: 0, 26: 0, 28: .09, 32: .0, DEF: 0}
rise = lambda f, i, k: curve(f, {0: 0, 5 + 2 * k: 0, 9 + 2 * k: 1.05, 11 + 2 * k: 1, GB + 2 - 2 * k + 6: 1, GB + 9 - 2 * k + 6: 0, DEF: 0})
K = {}
gr = A(0, -1.05, .03); h_ = A(0, -1.55, .72)
show(K, 'fx_ring2', (9, .4, loc(gr)), (13, 1.1, loc(gr)), (17, 1.45, loc(gr)), (20, 0, loc(gr)))
show(K, 'fx_star', (26, .3, loc(h_), (82, 0, 0)), (28, .95, loc(h_), (82, 0, 12)), (32, .7, loc(h_), (82, 0, 24)), (36, 0, loc(h_), (82, 0, 30)))
for i in range(2):
    show(K, f'fx_slit{i}', (11, .3), (15, 1.0), (26, 1.0), (28, 1.5), (33, 1.0), (GB, 1.0), (GB + 4, 0))
show(K, 'fx_sun', (25, .2), (28, 1.25), (34, .9), (GB - 2, .75), (GB + 3, 0))
for i in range(8):
    b = -pi / 2 + (i - 3.5) * .80; d = A(np.cos(b) * 1.0, np.sin(b) * 1.3, 0)
    show(K, f'fx_sand{i}', (6 + i % 3, .5, loc(d * .9 + UP * .02), (0, 0, math.degrees(b))), (13 + i % 3, 1.25, loc(d * 1.15 + UP * .05), (0, 0, math.degrees(b) + 20)), (22 + i % 3, 1.1, loc(d * 1.35 + UP * .10), (0, 0, math.degrees(b) + 40)), (28 + i % 3, 0, loc(d * 1.45 + UP * .15), (0, 0, math.degrees(b) + 50)))
for i in range(8):
    b = -pi / 2 + (i - 3.5) * .30; d = A(np.cos(b), np.sin(b), 0); o = A(0, -.55, .75)
    show(K, f'fx_slab{i}', (27, .3, loc(o + d * .9)), (31, .7, loc(o + d * 1.35 + UP * (.25 + .15 * (i % 3))), (60, 50, 40 * i)), (38, .6, loc(o + d * 1.75 + UP * (-.25 + .1 * (i % 3))), (150, 90, 60 * i)), (43, .5, loc(o + d * 1.9 - UP * .70), (180, 120, 70 * i)), (48, 0, loc(o + d * 1.9 - UP * .72), (180, 120, 70 * i)))
play('defend', DEF, P, {GA - 2: IN, GB + 1: IN, GB + 9: {}}, K, dn, rise, step=1, guard=(GA, GB))

# summon: a piece of cliff with a gate in it. Light wakes in the slits, the walls fall back, it rises, rears and stamps
SUM, STP = 66, 42
P = {0: TUCK, 16: TUCK, 24: dict(hips=dict(loc=(0, .10, -.10), rot=(-2, 0, 0)), neck=(4, 0, 0), head=(2, 0, 0)), 31: B(.12, -.10, 3, neck=(10, 0, 0), head=(8, 0, 0)), 37: B(.22, .12, -20, chest=(-6, 0, 0), neck=(-4, 0, 0), head=(4, 0, 0), jaw=(10, 0, 0), tail0=(14, 0, 0)),
     STP: B(.00, -.10, 4, chest=(3, 0, 0), neck=(12, 0, 0), head=(6, 0, 0), jaw=(6, 0, 0)), STP + 5: B(.02, -.02, -4, chest=(-4, 0, 0), neck=(-12, 0, 0), head=(-10, 0, 0), jaw=(30, 0, 0)), STP + 13: B(.02, -.01, -4, chest=(-4, 0, 0), neck=(-11, 0, 4), head=(-9, 0, 4), jaw=(27, 0, 0)), 60: dict(neck=(2, 0, 0), head=(2, 0, 0)), SUM: {}}
F_ = {0: IN, 17: IN, 24: {}, 32: {}, 37: {l: (-.03, -.06, .46, 24) for l in ('arm.L', 'arm.R')}, STP: {}, SUM: {}}
d2 = lambda f: curve(f, {0: 1, 16: 1, 26: 0, SUM: 0})
fall = lambda f, i, k: curve(f, {0: 1, 13 + 2 * (3 - k): 1, 21 + 2 * (3 - k): 0, SUM: 0})
K = {}
for i in range(2):
    show(K, f'fx_slit{i}', (4, .2), (8, 1.1), (11, .8), (15, 1.3), (22, 0))
show(K, 'fx_sun', (6, .2), (14, 1.15), (19, .9), (25, 0))
o2 = A(0, -.62, .03)
show(K, 'fx_ring', (STP - 1, .3, loc(o2)), (STP + 4, 1.2, loc(o2)), (STP + 8, 1.6, loc(o2)), (STP + 11, 0, loc(o2)))
show(K, 'fx_crack', (STP - 1, (.3, .3, 1), loc(A(0, -.62, .005))), (STP + 3, 1.0, loc(A(0, -.62, .005))), (STP + 12, 1.0, loc(A(0, -.62, .005))), (STP + 17, (1, .1, 1), loc(A(0, -.62, .005))), (STP + 18, 0, loc(A(0, -.62, .005))))
for i in range(8):
    b = -pi / 2 + (i - 3.5) * .80; d = A(np.cos(b), np.sin(b) * 1.25, 0)
    show(K, f'fx_sand{i}', (16 + i % 3, .5, loc(d * .9 + UP * .02), (0, 0, math.degrees(b))), (23 + i % 3, 1.4, loc(d * 1.2 + UP * .05), (0, 0, math.degrees(b) + 20)), (31 + i % 3, 1.1, loc(d * 1.5 + UP * .10), (0, 0, math.degrees(b) + 40)), (36 + i % 3, 0, loc(d * 1.6 + UP * .15), (0, 0, math.degrees(b) + 50)))
for i in range(12):
    b = -pi / 2 + (i - 5.5) * .42; d = A(np.cos(b), np.sin(b), 0); o = A(0, -.55, .05)
    show(K, f'fx_slab{i}', (STP, .3, loc(o + d * .4)), (STP + 5, .8, loc(o + d * .9 + UP * (.35 + .18 * (i % 3))), (60, 50, 40 * i)), (STP + 11, .7, loc(o + d * 1.25 + UP * .04), (180, 90, 60 * i)), (STP + 18, 0, loc(o + d * 1.3), (180, 90, 60 * i)))
play('summon', SUM, P, F_, K, d2, fall, step=1)
def cull(near=.10, rays=16):
    """Leave out faces that lie close under other parts, whatever the pose: the dome under the hat, the suit under the plates. Cloth that swings,
    the ship and the weapon never count as cover."""
    from mathutils.bvhtree import BVHTree
    loose = ('jaw', 'eye', 'arm2', 'arm3', 'leg2', 'leg3', 'tail', 'vine', 'gate', 'fx')
    names = lambda g: list(g.w[1])
    still = lambda g: not g.fx and not any(b.startswith(loose) for b in names(g))
    V, F_, n = [], [], 0
    for g in m.parts:
        if still(g):
            V.append(g.v); F_ += [tuple(i + n for i in f) for f in g.f]; n += len(g.v)
    tree = BVHTree.FromPolygons([tuple(v) for v in np.vstack(V)], F_)
    D = fib(rays * 2)
    for g in m.parts:
        if not still(g) or g.mat.startswith('glow') or getattr(g, 'keep', False):
            continue
        open_ = np.zeros(len(g.v), bool)
        N = g.normals()
        for i, (v, nn) in enumerate(zip(g.v, N)):
            o = Vector(v + nn * .004)
            for d in D[D @ nn > .12]:
                if tree.ray_cast(o, Vector(d), near)[0] is None:
                    open_[i] = True
                    break
        keep = [f for f in g.f if open_[list(f)].any()]
        if len(keep) == len(g.f) or not keep:
            continue
        use = np.unique(np.concatenate([list(f) for f in keep]))
        re_ = -np.ones(len(g.v), int); re_[use] = np.arange(len(use))
        g.p0 = g._p0()[use]
        g.f = [tuple(int(re_[i]) for i in f) for f in keep]
        g.v, g.col = g.v[use], g.col[use]
        if g.w[0] == 'map':
            g.w = ('map', {b: np.asarray(w)[use] for b, w in g.w[1].items()}, 0)


def thin(g, ratio):
    """Fewer triangles for a dense part, the form kept (Blender's edge collapse); colour and weights come from the nearest old point."""
    import bpy
    from mathutils.kdtree import KDTree
    me = bpy.data.meshes.new('thin')
    me.from_pydata([tuple(map(float, v)) for v in g.v], [], [list(map(int, f)) for f in g.f])
    ob = bpy.data.objects.new('thin', me)
    bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = ratio
    out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    V, F_ = np.array([v.co[:] for v in out.vertices]), [tuple(p.vertices) for p in out.polygons]
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    kd = KDTree(len(g.v))
    for i, v in enumerate(g.v):
        kd.insert(v, i)
    kd.balance()
    N, M = g.normals(), Geo(V, F_).normals()
    near = []
    for v, n in zip(V, M):                                                # the nearest point of the same side: thin cloth has two colours
        c = kd.find_n(v, 10)
        near.append(min(c, key=lambda x: x[2] + .06 * (1 - float(N[x[1]] @ n)))[1])
    near = np.array(near)
    g.p0 = g._p0()[near] + (V - g.v[near])
    g.v, g.f, g.col = V, F_, g.col[near]
    if g.w[0] == 'map':
        g.w = ('map', {b: np.asarray(w)[near] for b, w in g.w[1].items()}, 0)


def dress():
    """Everything the kit adds late, then the cuts that keep the count in budget."""
    cull()
    count = lambda g: sum(len(f) - 2 for f in g.f)
    cloth = lambda g: g.mat == 'cloth' and any(x.startswith(('cape',)) for x in g.w[1]) and count(g) > 2000
    free = [g for g in m.parts if not (g.fx or getattr(g, 'keep', False) or any(x.startswith('fx') for x in g.w[1]) or cloth(g) or count(g) < 170)]
    rest, most = sum(count(g) for g in m.parts) - sum(count(g) for g in free), sum(count(g) for g in free)
    share = lambda g: 1.1 if count(g) > 2600 and g.mat == 'skin' and 'hand.L' in g.w[1] else .45 if count(g) > 2600 else .75 if count(g) > 1300 else 1.0 if count(g) > 420 else 1.6      # calm cloth gives most, small round things least
    a, b = 0, 1
    for _ in range(30):                                                  # find the measure that meets the budget
        r = (a + b) / 2
        a, b = (a, r) if rest + sum(count(g) * min(1, r * share(g)) for g in free) > m.budget - 1200 else (r, b)
    print('thin', round(r, 2), 'fixed', rest, 'free', most, sorted(((count(g), g.mat, list(g.w[1])[0]) for g in free), key=lambda x: -x[0])[:30])
    for g in free:
        if r * share(g) < 1:
            thin(g, r * share(g))


import battle

_lit = battle.lit


def _matt(mat):
    """Sandstone does not shine: the card picture gives its stone no highlight either."""
    out = _lit(mat)
    if mat.name.startswith('stone') and mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                for k, v in (('Specular IOR Level', 0.0), ('Roughness', 1.0), ('Coat Weight', 0.0), ('Sheen Weight', 0.0)):
                    n.inputs[k].default_value = v
    return out


battle.lit = _matt
CARD = dict(clip='idle', frame=45, yaw=33, pitch=-1, zoom=1.30, shift=(-.045, -.005))
if __name__ == '__main__':
    args = [x for x in sys.argv[1:] if not x.startswith('--')]
    dress()
    if 'sizes' in args:
        L = sorted(((sum(len(q) - 2 for q in g.f), g.mat, list(g.w[1])[0]) for g in m.parts), key=lambda x: -x[0])
        D = {}
        for n_, mt, b in L:
            D[b.split('.')[0][:5]] = D.get(b.split('.')[0][:5], 0) + n_
        print(sorted(D.items(), key=lambda x: -x[1]))
        print(sum(x[0] for x in L), 'fx', sum(x[0] for x in L if x[2].startswith('fx')), L[:40])
    elif args and args[0].endswith('.png'):
        clip, *fr = args[1:] or ['']
        V = dict(body=(('body', 20, 3), ('body', -135, 58), ('body', 45, 58), ('body', 160, 8)), close=(('head', 20, 2), ('head', 75, 4), ('chest', 20, 4), ('chest', 170, 15)))
        if clip in V:
            v, clip = V[clip], ''
        else:
            v = V['body']
        m.U, m.H, m._dress, m._forms = .50, 1.6, lambda: None, []
        Human.preview(m, args[0], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=520 if fr else 760)
    else:
        m.finish(card=eval(os.environ['CARD']) if 'CARD' in os.environ else CARD, ao_tint='#4a2028', ao=0 if '--draft' in sys.argv else .45, soft=1)
