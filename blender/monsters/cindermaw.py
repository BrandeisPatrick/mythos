"""Cindermaw, Caldera Wyrm: a towering armoured dragon with a furnace in its chest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

# ---------------------------------------------------------------- palette
OBS, OBS_HI, OBS_DK = '#650e1c', '#b8222c', '#2a0810'       # plates: deep crimson lacquer
HIDE, HIDE_HI, HIDE_DK = '#c8302c', '#e04a3a', '#86161f'     # crimson hide
TRIM = '#e08a48'                                             # copper edges
BELLY, BELLY_DK = '#ffb060', '#d2582c'
HOT, EMBER, LAVA, FLAME = '#ffe27a', '#ff7a1f', '#e8330c', '#ff8a3a'
IVORY, ROOT = '#fbe2b4', '#3c1a1c'                         # horn: tip, root
GLOW = 'glow:#ff6a1f'
GOLDEN = '#ffcb66'                                           # rims of the belly bands
A = np.array
rnd = np.random.RandomState(7)


# ---------------------------------------------------------------- his own surfaces, painted into the textures: they cost no triangles
def _scars(p, scale=1.4):
    """1 on a few long, wandering old scars, 0 elsewhere."""
    return (p.noise(scale, 1, (1, 1, 2.4)) + -.5).abs().step(.020, .008) * p.noise(scale * 1.7, 1).step(.54, .59)


def _wyrm(p):
    """Hide: calm scales as broad as a hand, a fine grain of small ones on them, scars across."""
    e, _ = p.cells(10, 'DISTANCE_TO_EDGE', (1, 1, .72))
    d, q = p.cells(10, 'F1', (1, 1, .72))
    f, _ = p.cells(34, 'DISTANCE_TO_EDGE', (1, 1, .72))
    seam, fine, sc = e.step(.02, .20), f.step(.02, .22), _scars(p)
    return seam * .8 + fine * .12 + sc * -.35, (seam * .62 + .30 + q * .20) * (fine * .26 + .76) * (sc * .9 + 1), .014


def _lacquer(p):
    """Plates: lines of growth that follow the lower edge, nicks from old fights."""
    line = (((p.z + p.x * p.x * -1.9) * 118).sin() * .5 + .5).step(.04, .42)
    nick = (p.noise(5, 1, (1, 1, .35)) + -.5).abs().step(.022, .008) * p.noise(7, 1).step(.60, .64)
    return line * .7 + nick * -.6, (line * .46 + .62) * (nick * -.55 + 1), .008


def _wingskin(p):
    """Wing skin in its own measure (x: panels, y: root to edge): a tree of veins, finer towards the hem."""
    a, q = p.cells(1.5, 'DISTANCE_TO_EDGE', (2.6, 1.5, 1), wobble=.30, wscale=2.6)
    b, _ = p.cells(4.6, 'DISTANCE_TO_EDGE', (2.4, 1.6, 1), wobble=.12, wscale=5)
    v, w = a.step(.022, .085), b.step(.01, .10)
    return v * .8 + w * .2, (v * .58 + .42) * (w * .28 + .76) * (p.noise(2.2, 1) * .3 + .85), .006


forge.SURFACES.update(wyrm=_wyrm, lacquer=_lacquer, wingskin=_wingskin)
forge.CALM.update(wyrm=(1, .8), lacquer=(1, .7), wingskin=(1, .7))


# ---------------------------------------------------------------- small additions to the kit
def tube(path, r, **kw):
    """forge.tube, but numbers and (side, up) pairs may be mixed in r."""
    if not np.isscalar(r):
        r = [(q, q) if np.isscalar(q) else tuple(q) for q in r]
    return forge.tube(path, r, **kw)


_stitch0 = forge._stitch


def _stitch(rings, close, sharp, *more):
    """forge decides which side is out by volume about the world origin; for open tubes far from it that can be wrong."""
    g = _stitch0(rings, close, sharp, *more)
    c = g.v.mean(0)
    q = A([(f[0], f[j], f[j + 1]) for f in g.f for j in range(1, len(f) - 1)])
    a, b, d = (g.v[q[:, i]] - c for i in range(3))
    if np.einsum('ij,ij', a, np.cross(b, d)) < 0:
        g.f = [f[::-1] for f in g.f]
    return g


forge._stitch = _stitch
_tint = Geo.tint
Geo.tint = lambda s, c, mask: _tint(s, c, np.full(len(s.v), float(mask)) if np.isscalar(mask) else mask)


def unit(v):
    v = A(v, float)
    return v / np.linalg.norm(v)


class Wyrm(Monster):
    """Monster plus hand-made weights: g.w = ('custom', bone names, array bones x vertices)."""

    def add(s, geo, bone=None, **kw):
        n = len(s.parts)
        super().add(geo, bone, **kw)
        f = sys._getframe(1)
        while f.f_code.co_name != '<module>':
            f = f.f_back
        for g in s.parts[n:]:
            g.src = f.f_lineno

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        return {n: g.w[2][i] for i, n in enumerate(g.w[1]) if g.w[2][i].max() > 0.004}


m = Wyrm('cindermaw', 'Cindermaw, Caldera Wyrm', attribute='FIRE', type='Dragon', deck='Dragon', range='ranged', level=8, atk=2900, defense=2300,
         accent='#ff6a1f',
         lore='It slept in the throat of a dead volcano until its heartbeat woke the mountain. '
              'Every breath it holds is an eruption waiting for a name.')

# ---------------------------------------------------------------- skeleton
NECK = A([(0, .0, 2.0), (0, .19, 2.21), (0, .29, 2.49), (0, .25, 2.79), (0, .05, 3.02), (0, -.22, 3.09)])
TAIL = A([(0, .34, 1.10), (0, .66, .87), (0, 1.02, .67), (0, 1.40, .52), (0, 1.78, .44), (0, 2.14, .45),
          (0, 2.47, .55), (0, 2.76, .72), (0, 3.0, .95)])
HEAD = NECK[-1]
S, E, W = A([.24, .36, 1.98]), A([.84, .60, 2.50]), A([1.25, .36, 3.14])       # wing shoulder, elbow, wrist
FING = [A([W, (1.78, .33, 3.44), (2.28, .43, 3.33), (2.68, .64, 2.90)]),
        A([W, (1.84, .45, 2.92), (2.33, .55, 2.48), (2.60, .76, 1.86)]),
        A([W, (1.63, .49, 2.60), (1.93, .60, 1.98), (2.04, .81, 1.32)]),
        A([W, (1.36, .53, 2.50), (1.45, .64, 1.88), (1.38, .86, 1.26)])]
SPUR = A([E, (.88, .78, 1.85), (.78, .92, 1.18)])
FLANK = A([S, (.22, .47, 1.62), (.14, .64, 1.18)])
SH, EL, WR = A([.50, -.04, 1.90]), A([.90, .16, 1.55]), A([.97, -.34, 1.38])     # arm
HIP, KNEE, HOCK, BALL = A([.30, .16, 1.16]), A([.54, -.28, .86]), A([.56, .26, .46]), A([.58, -.10, .11])
TOES = [A([.35, -.44, .06]), A([.59, -.55, .06]), A([.82, -.42, .06])]
HANDV = unit([-.10, -.80, -.50])
HX = unit(np.cross(HANDV, (0, 0, 1)))        # across the hand, outwards
HX = HX if HX[0] > 0 else -HX
HN = unit(np.cross(HX, HANDV))
HN = HN if HN[2] > 0 else -HN                # back of the hand
FINGERS = []                                 # (knuckle, joint 1, joint 2, claw root, direction, length factor)
for off, fan, ln in ((-.058, -.46, .95), (0, -.04, 1.12), (.058, .40, 1.0)):
    a = WR + HANDV * .15 + HX * off
    d = unit(HANDV + HX * fan * .7)
    b = a + (d + HN * .45) * .085 * ln
    c = b + (d - HN * .35) * .085 * ln
    FINGERS.append((a, b, c, c + (d * .8 - HN * .8) * .05 * ln, d, ln))

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .20, 1.10), (0, .14, 1.36), 'root')
m.bone('spine', (0, .14, 1.36), (0, .05, 1.62), 'hips')
m.bone('chest', (0, .05, 1.62), NECK[0], 'spine')
m.bone('breast', (0, -.02, 1.80), (0, -.40, 1.80), 'chest')
neck = m.chain('neck', NECK, 'chest')
HP, HS = 8, .98                                     # head pitch and size
Rh = A(Euler((math.radians(HP), 0, 0)).to_matrix())
hd = lambda p: HEAD + Rh @ (A(p, float) * HS)       # head space (nose = -Y) -> model space
m.bone('head', HEAD, hd((0, -.6, 0)), 'neck5')
m.bone('jaw', hd((0, .04, -.05)), hd((0, -.56, -.12)), 'head')
m.bone('tongue', hd((0, -.10, -.09)), hd((0, -.50, -.06)), 'jaw')
tail = m.chain('tail', TAIL, 'hips')
m.chain('leg', [HIP, KNEE, HOCK], 'hips', '.L')
m.bone('foot.L', HOCK, BALL, 'leg2.L')
for i, t in enumerate(TOES):
    m.bone(f'toe{i + 1}.L', BALL, t, 'foot.L')
m.chain('arm', [SH, EL, WR], 'chest', '.L')
m.bone('hand.L', WR, WR + HANDV * .17, 'arm2.L')
for i, f in enumerate(FINGERS):
    m.bone(f'claw{i + 1}.L', f[0], f[3], 'hand.L')
m.bone('wing1.L', S, E, 'chest')
m.bone('wing2.L', E, W, 'wing1.L')
for i, f in enumerate(FING):
    m.chain('f%d' % (i + 1), f, 'wing2.L', '.L')
m.bone('spur.L', SPUR[0], SPUR[2], 'wing1.L')
m.mirror_bones()

# How thick the body is round each bone, so that weights follow the volume and not only the distance.
FAT = {'hips': .30, 'spine': .30, 'chest': .42, 'neck1': .24, 'neck2': .21, 'neck3': .19, 'neck4': .17, 'neck5': .16,
       'head': .15, 'leg1': .21, 'leg2': .13, 'foot': .10, 'toe1': .09, 'toe2': .09, 'toe3': .09, 'arm1': .13, 'arm2': .11,
       'hand': .09, 'wing1': .10, 'wing2': .075, **{f'tail{i + 1}': .26 - .028 * i for i in range(8)}}
SKIN = [b for b in m.bones if b.split('.')[0] in FAT]


def weigh(p, names=SKIN, power=5):
    """Smooth weights for points on the body: array bones x points. The breast takes over part of the chest front."""
    p = np.atleast_2d(p)
    d = []
    for n in names:
        a, b, _ = m.bones[n]
        ab = b - a
        t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
        d.append(np.linalg.norm(p - (a + t[:, None] * ab), axis=1) / FAT[n.split('.')[0]])
    d = A(d) + 1e-3
    w = (d.min(0) / d) ** power
    out = names + ['breast']
    br = smoothstep(-p[:, 1], .02, .26) * smoothstep(p[:, 2], 1.42, 1.66) * (1 - smoothstep(p[:, 2], 1.98, 2.2)) \
        * (1 - smoothstep(abs(p[:, 0]), .34, .56))
    i = names.index('chest')
    w = np.vstack([w, w[i] * br])
    w[i] *= 1 - br
    w = np.where(w >= np.sort(w, axis=0)[-4], w, 0)
    w = np.where(w < .03, 0, w)
    return out, w / w.sum(0)


def flesh(g, **kw):
    """Smooth skinning for a soft part."""
    n, w = weigh(g.v, **kw)
    g.w = ('custom', n, w)
    return g


def ride(g, at):
    """Every vertex follows the body at one point: plates stay rigid and never leave the hide."""
    n, w = weigh(A(at, float))
    g.w = ('custom', n, np.repeat(w, len(g.v), axis=1))
    return g


class Batch:
    """Many small pieces in one mesh part. Each piece follows the body at one point, or all follow one bone."""

    def __init__(s, mat='skin', sharp=35, surf=None):
        s.gs, s.at, s.mat, s.sharp, s.surf = [], [], mat, sharp, surf

    def put(s, g, at=(0, 0, 0)):
        s.gs.append(g)
        s.at.append(A(at, float))
        return g

    def geo(s):
        n = np.cumsum([0] + [len(g.v) for g in s.gs])
        g = Geo(np.vstack([g.v for g in s.gs]), [tuple(i + k for i in f) for g, k in zip(s.gs, n) for f in g.f],
                np.vstack([g.col for g in s.gs]), s.mat, s.sharp)
        g.p0 = np.vstack([q._p0() + (0, 3.7 * i, 0) for i, q in enumerate(s.gs)])          # each piece keeps its own measure
        return g.surface(*s.surf) if s.surf else g

    def done(s, bone=None, mirror=False, move=None):
        g = s.geo()
        if move:
            move(g)
        if bone:
            return m.add(g, bone, mirror=mirror)
        nm, w = weigh(A(s.at))
        g.w = ('custom', nm, np.repeat(w, [len(q.v) for q in s.gs], axis=1))
        m.add(g, mirror=mirror)


# ---------------------------------------------------------------- body: one smooth hide
def T(path, r, **kw):
    return tube(path, r, sides=kw.pop('sides', 16), **kw)


torso = [T([(0, .30, .96), (0, .22, 1.18), (0, .12, 1.40), (0, .0, 1.66), (0, -.03, 1.90), (0, .06, 2.12)],
           [(.22, .20), (.29, .26), (.27, .25), (.40, .36), (.41, .34), (.24, .25)], sides=24),
         ball((.24, .20, .30)).rot(-12).move(0, -.24, 1.80),                                                 # keel
         T(np.vstack([[(0, -.04, 1.86)], NECK]), [.30, .255, .20, .172, .156, .146, .13], sides=20),
         T(np.vstack([[(0, .18, 1.20)], TAIL]), [.27, .245, .205, .172, .142, .115, .09, .068, .05, .03], sides=20)]
limbs = []
for q in (1, -1):
    X = A([q, 1, 1])
    limbs += [
        T([X * (.2, .08, 1.98), X * (.44, -.02, 1.97), X * (.63, .02, 1.84), X * EL], [.17, .185, .15, .10]),   # upper arm
        ball((.155, .155, .18)).move(q * .55, -.03, 1.92),                                                      # deltoid
        T([X * (.58, -.08, 1.84), X * (.74, -.02, 1.70), X * (.90, .06, 1.55)], [.05, .088, .05]),              # biceps
        T([X * (.60, .12, 1.86), X * (.76, .17, 1.72), X * (.89, .21, 1.58)], [.05, .080, .045]),               # triceps
        T([X * EL, X * (.95, .0, 1.51), X * (.97, -.18, 1.44), X * WR], [.10, .122, .096, .07]),
        T([X * (.10, .22, 1.8), X * (.20, .33, 1.97), X * (.5, .48, 2.24), X * E], [.16, .155, .118, .080]),    # wing arm
        T([X * E, X * (1.02, .50, 2.82), X * W], [.080, .084, .055]),
        T([X * (.18, .16, 1.24), X * HIP, X * (.45, -.1, 1.02), X * KNEE], [.22, .265, .225, .14]),              # thigh
        T([X * (.33, -.05, 1.24), X * (.50, -.18, 1.08), X * (.56, -.29, .92)], [.07, .125, .06]),              # quads
        T([X * (.40, .33, 1.12), X * (.53, .16, .95), X * (.58, -.10, .82)], [.08, .12, .06]),                  # hamstring
        T([X * KNEE, X * (.57, -.02, .70), X * HOCK], [.135, .140, .078]),                                      # calf
        T([X * HOCK, X * (.57, .07, .26), X * BALL], [.088, .080, .10]),
        T([X * (.08, -.02, 2.02), X * (.15, .14, 2.24), X * (.14, .24, 2.52), X * (.10, .18, 2.82)], [.05, .075, .06, .03]),  # neck cord
    ]
    for t in TOES:
        k1, k2 = BALL * .55 + t * .45 + (0, 0, .055), BALL * .2 + t * .8 + (0, 0, .025)
        limbs.append(T([X * (BALL + (0, .04, .0)), X * (BALL * .8 + t * .2 + (0, 0, .04)), X * k1, X * (k1 * .5 + k2 * .5), X * k2, X * t],
                       [.09, .080, .084, .072, .074, .062], sides=12, res=3))
body = fuse(torso + limbs, voxel=.022, smooth=12, tris=10400, sharp=180)
body.v[:, 2] = np.maximum(body.v[:, 2], 0.0)
tree = lambda g: BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
bvh = tree(body)

nrm = body.normals()
bv = body.v
body.paint(HIDE)
body.tint(HIDE_HI, smoothstep(-nrm[:, 1] - .1 * nrm[:, 2], .1, 1.0) * .55)
body.tint(HIDE_DK, smoothstep(nrm[:, 1] + .35 * nrm[:, 2], .1, 1.1) * .75)
body.tint(OBS, (1 - smoothstep(bv[:, 2], .10, .72)) * (bv[:, 1] < .62) * 1.0)
body.tint(OBS, smoothstep(abs(bv[:, 0]), .82, 1.02) * (bv[:, 1] < .22) * (bv[:, 2] < 1.8) * 1.0)
body.tint(OBS, smoothstep(bv[:, 1], 1.7, 3.0) * .8)
m.add(flesh(body.surface('wyrm')))


# ---------------------------------------------------------------- placing things on the hide
def out_from(c, d, on=None, far=1.2):
    """The hide as seen from inside: point and normal where a ray from c along d leaves the body."""
    on = on or bvh
    h = on.ray_cast(Vector(c), Vector(unit(d)), far)
    if h[0] is None:
        h = on.find_nearest(Vector(c))
    return A(h[0]), A(h[1])


def lay(g, c, n, up, lift=.0, tilt=.0, on=None, reach=.22):
    """Fit a plate (XZ plane, front -Y) over the hide at c, facing n, its top towards `up`. The plate takes the shape of the
    smoothest curved patch over the muscles below it, so its edges stay clean. tilt raises the lower end, for rows that overlap."""
    on = on or bvh
    n = unit(n)
    z = unit(A(up, float) - n * np.dot(up, n))
    x = np.cross(-n, z)
    u, w = g.v[:, 0], g.v[:, 2]
    big = max(np.ptp(u), np.ptp(w)) / 2
    dep, wt = np.zeros(len(u)), np.zeros(len(u))
    for i in range(len(u)):
        h = on.ray_cast(Vector(c + x * u[i] + z * w[i] + n * reach), Vector(-n), reach * 2.3)
        if h[0] is not None:
            dep[i] = (A(h[0]) - c) @ n
            wt[i] = 1 if dep[i] > -.75 * big else .05
    M = np.stack([np.ones(len(u)), u / big, w / big, (u / big) ** 2, u * w / big ** 2, (w / big) ** 2], 1)
    W_ = M * wt[:, None]
    k = np.linalg.solve(W_.T @ M + np.diag([0, .01, .01, .05, .2, .05]), W_.T @ dep)
    k[3:] = np.minimum(k[3:], [.02 * big, 9, .06 * big])
    fit = M @ k
    fit += np.clip(np.max(np.where(wt == 1, dep - fit, 0) * (np.hypot(u, w) < .8 * big), initial=0), 0, .03)
    du, dw = (k[1] + 2 * k[3] * u / big + k[4] * w / big) / big, (k[2] + k[4] * u / big + 2 * k[5] * w / big) / big
    nn = n - x * du[:, None] - z * dw[:, None]
    nn /= np.linalg.norm(nn, axis=1)[:, None]
    lo = (w.max() - w) / max(np.ptp(w), 1e-6)
    g.v = c + x * u[:, None] + z * w[:, None] + n * fit[:, None] + nn * (-g.v[:, 1] + lift + tilt * lo)[:, None]
    return g


def even(ctl, n, res=10):
    """n points at equal distances along a smooth closed curve that has one sharp corner, at its first point."""
    c = spline(ctl, res)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    s = np.linspace(0, d[-1], n, endpoint=False)
    return np.stack([np.interp(s, d, c[:, k]) for k in range(2)], 1)


def shield(w, h, n=14):
    """Outline of a plate: an egg with a soft point at its lower end."""
    r = [(0, -.53), (.23, -.44), (.42, -.18), (.48, .14), (.35, .41), (0, .50)]
    return even([(x * w, z * h) for x, z in r + [(-x, z) for x, z in r[-2::-1]]], n)


# (how far from the centre, thickness, bulge): a rounded edge, a raised trim band, then a smooth dome
BIG = [(1, .5, 0), (1, -.1, 0), (.965, -.5, .04), (.87, -.5, .17), (.855, -.24, .18), (.5, -.24, .72), (0, -.24, 1)]
CLEAN = [(1, .5, 0), (.975, -.42, .02), (.86, -.5, .17), (.845, -.26, .18), (.5, -.26, .74), (0, -.26, 1)]
SMALL = [(1, .5, 0), (.95, -.5, .05), (.85, -.24, .2), (.5, -.24, .74), (0, -.24, 1)]
MINI = [(1, .5, 0), (.92, -.5, .1), (.5, -.5, .75), (0, -.5, 1)]


def slab(o, thick, bulge, prof=CLEAN, sharp=46):
    """Domed plate without a back, which nobody sees. Sets g.t: 1 at the rim, 0 in the middle."""
    o = A(o, float)
    if np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]) < 0:
        o = o[::-1]
    c, k = o.mean(0), len(o)
    v, t = [], []
    for r, th, b in prof:
        q = c + (o - c) * r if r else c[None]
        v.append(np.stack([q[:, 0], np.full(len(q), th * thick - b * bulge), q[:, 1]], 1))
        t += [r] * len(q)
    f = []
    for a in range(len(prof) - 2):
        f += [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for j in range(k)]
    a = (len(prof) - 2) * k
    f += [(a + j, a + (j + 1) % k, a + k) for j in range(k)]
    g = Geo(np.vstack(v), f, sharp=sharp)
    g.t = A(t)
    return g


SLEEK, LACQ = ('smooth', 1), ('lacquer', 1, 1)
PLATES, RIMS = Batch('stone', 46, LACQ), Batch(GLOW, 180)
PLATES_C, RIMS_C = Batch('stone', 46, LACQ), Batch(GLOW, 180)     # on the midline: not mirrored


def armour(c, d, up, w, h, thick=.03, bulge=.035, lift=.004, tilt=.03, rim=0, n=24, prof=None, base=OBS, hi=OBS_HI, trim=TRIM,
           mirror=False, on=None, at=None, to=None, outline=None):
    """One polished plate on the hide; rim > 0 shows a clean line of fire round its edge."""
    p, nn = out_from(c, d, on)
    prof = prof or (BIG if n > 16 else CLEAN)
    o = shield(w, h, n) if outline is None else A(outline, float)
    ext = np.ptp(o, axis=0) / 2
    if rim:
        cc = o.mean(0)
        u = slab(cc + (o - cc) * (1 + rim / ext), 0, .004, [(1, 0, 0), (.7, 0, 1), (0, 0, 1)])
        lay(u, p, nn, up, lift + .010, tilt * .7, on)
        u.paint(EMBER)
        (to[1] if to else RIMS if mirror else RIMS_C).put(u, p if at is None else at)
    g = slab(o, thick, bulge, prof)
    z = g.v[:, 2].copy()
    lay(g, p, nn, up, lift + thick / 2, tilt, on)
    g.paint(base).tint(hi, 1 - smoothstep(z, -.9 * ext[1], .7 * ext[1]))
    if trim:
        g.tint(trim, (g.t > (.95 if prof is MINI else .90 if prof is SMALL else .858)) * 1.0)
    (to[0] if to else PLATES if mirror else PLATES_C).put(g, p if at is None else at)
    return p, nn


def spike(p, d, length, width, thick, lean, mirror=False, c0=ROOT, c1=IVORY, at=None, sink=.03, bone=None, side=None, collar=False, sides=9, res=4):
    """Smooth curved thorn: leaves the hide along d and bends towards lean, out of a neat collar."""
    d, lean = unit(d), unit(lean)
    a = A(p) - d * sink
    pts = [a, a + d * length * .5 + lean * length * .10, a + d * length * .82 + lean * length * .48]
    up = np.cross(d, lean) if side is None else side
    g = tube(pts, [(width, thick), (width * .68, thick * .68), (0, 0)], sides=sides, res=res, up=up, sharp=180, cap='none')
    ax = unit(A(pts[2]) - A(pts[0]))
    out = [g.grad(c0, c1, ax).use('bone').surface(*SLEEK)]
    if collar:
        out.append(ring(1, .24, 16, 6).scale(width * 1.02, width * 1.02, thick * 1.02 if side is None else width).aim(A(p) + d * width * .1, d, up).paint(TRIM).use('bone').surface(*SLEEK))
    for g in out:
        if bone:
            m.add(g, bone, mirror=mirror)
        else:
            m.add(ride(g, p if at is None else at), mirror=mirror)


def seam(pts, w, res=8, mirror=True, taper=.5):
    """An inlaid line of fire in a dark border that follows the muscles. pts: [(inside point, outward direction)]."""
    c, d = spline([A(p, float) for p, _ in pts], res), spline([unit(q) for _, q in pts], res)
    h = [out_from(p, q) for p, q in zip(c, d)]
    q, n = A([a for a, _ in h]), A([b for _, b in h])
    ease = lambda a: np.vstack([a[:1], (a[:-2] + 2 * a[1:-1] + a[2:]) / 4, a[-1:]])
    for _ in range(4):
        q, n = ease(q), ease(n)
    n /= np.linalg.norm(n, axis=1)[:, None]
    for i in range(len(q)):
        r = bvh.ray_cast(Vector(q[i] + n[i] * .1), Vector(-n[i]), .2)
        q[i] = A(r[0]) if r[0] is not None else q[i]
    q = ease(q)
    t = np.gradient(q, axis=0)
    s = np.cross(n, t)
    s /= np.linalg.norm(s, axis=1)[:, None]
    hw = w * np.maximum(np.sin(np.pi * np.linspace(0, 1, len(q))), 0) ** taper + .001
    for off, mat, cols in ((((-2.0, .001), (-1.2, .007), (-.9, .007)), 'bone', (OBS_DK,) * 3), (((.9, .007), (1.2, .007), (2.0, .001)), 'bone', (OBS_DK,) * 3),
                           (((-.95, .006), (0, .012), (.95, .006)), GLOW, (EMBER, HOT, EMBER))):
        v = np.stack([q + s * (hw * o)[:, None] + n * l for o, l in off], 1).reshape(-1, 3)
        f = [(i * 3 + j, (i + 1) * 3 + j, (i + 1) * 3 + j + 1, i * 3 + j + 1) for i in range(len(q) - 1) for j in range(2)]
        g = Geo(v, f, mat=mat, sharp=180)
        if (g.normals() * np.repeat(n, 3, axis=0)).sum() < 0:
            g.f = [a[::-1] for a in g.f]
        g.col[:, :3] = A([rgb(x) for x in cols] * len(q))
        m.add(flesh(g if mat == GLOW else g.surface(*SLEEK)), mirror=mirror)


# ---------------------------------------------------------------- spine: an ordered row of plates, each with its fin, from skull to tail tip
BACK = spline(np.vstack([NECK[::-1], [(0, .06, 1.78), (0, .1, 1.52), (0, .18, 1.28)], TAIL]), 12)
bl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BACK, axis=0), axis=1))])


def along(s, curve=BACK, dist=bl):
    """Point, direction towards the tail, and dorsal direction at distance s from the skull."""
    f = lambda q: A([np.interp(q, dist, curve[:, k]) for k in range(3)])
    p, t = f(s), unit(f(min(s + .06, dist[-1])) - f(max(s - .06, 0)))
    up = unit(np.cross(t, (1, 0, 0)))
    return p, t, (up if up[1] > 0 or up[2] > 0 and s > 1.6 else -up)


LEN, NL, BL = bl[-1], 1.45, 2.35           # whole curve, end of the neck, end of the back
size = lambda s: np.interp(s, [0, NL, 1.9, BL, LEN], [.25, .34, .42, .38, .13])       # one even swell from head to tail
s = .10
while s < LEN - .12:
    p, t, up = along(s)
    h = size(s)
    r = np.linalg.norm(out_from(p, up)[0] - p)
    armour(p, up, -t, min(h * 1.10, r * 1.9), h * 1.10, thick=.034, bulge=.10 * h, tilt=.11 * h, n=22)      # calm hide on both sides
    q, _ = out_from(p, up)
    ln = np.interp(s, [0, NL, 1.9, BL, LEN], [.20, .32, .36, .30, .09])
    spike(q + up * .03 + t * h * .12, unit(up + t * .35), ln, .28 * ln, .020 + .045 * ln, t, side=(1, 0, 0), c0=OBS, c1=FLAME, at=p, sides=9, res=3)
    s += h * (.72 + .30 * math.exp(-((s - 1.62) / .30) ** 2))                        # the back is hollow there: more room
flank = lambda s, a: (along(s)[0], along(s)[2] * math.cos(math.radians(a)) + A([1, 0, 0]) * math.sin(math.radians(a)))
seam([flank(s, a) for s, a in ((.20, 96), (.5, 94), (.85, 92), (1.2, 88), (1.42, 80))], .014)
seam([flank(s, a) for s, a in ((2.15, 84), (2.5, 92), (2.9, 92), (3.3, 92), (3.7, 92), (4.05, 90))], .014, res=6)

# ---------------------------------------------------------------- throat, belly, underside of the tail: broad smooth bands
FRONT = spline([hd((0, .05, -.06)), NECK[4] + (0, 0, -.02), NECK[3], NECK[2], NECK[1], (0, .03, 2.02)], 10)
fl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FRONT, axis=0), axis=1))])


def front(s):
    p, t, d = along(s, FRONT, fl)
    return p, t, d if d[1] < 0 else -d


BELT = Batch('skin', 60, LACQ)


def scute(c, d, up, w, h, dip=.0, fire=True):
    """Wide belly band with a softly curved lower edge."""
    r = [(0, -.50 - dip), (.24, -.47 - dip * .6), (.45, -.32), (.50, .05), (.42, .42), (0, .46)]
    armour(c, d, up, w, h, thick=.022, bulge=.020, tilt=.030, base='#5e1216', hi='#d4552c', trim=GOLDEN, rim=.012 * fire, to=(BELT, RIMS_C),
           prof=[(1, .5, 0), (.97, -.5, .05), (.872, -.5, .20), (.850, -.28, .22), (.5, -.28, .74), (0, -.28, 1)],
           outline=even([(x * w, z * h) for x, z in r + [(-x, z) for x, z in r[-2::-1]]], 18))


NS = 8
for k in range(NS):
    s = .12 + k * (fl[-1] - .10) / NS
    p, t, d = front(s)
    scute(p, d, -t, .27 + .17 * k / NS, .205)
cy = lambda z: float(np.interp(z, [.96, 1.18, 1.40, 1.66, 1.9], [.30, .22, .12, .0, -.03]))
for z, w in ((1.54, .41), (1.38, .42), (1.22, .39), (1.08, .33)):
    scute((0, cy(z), z), (0, -1, -.05 if z > 1.15 else -.35), (0, 0, 1), w, .225, .06)
s = BL + .12
while s < LEN - .3:                                                              # under the tail
    p, t, up = along(s)
    r = np.linalg.norm(out_from(p, -up)[0] - p)
    scute(p, -up, -t, r * 1.5, .12 + r * .80, fire=False)
    s += .085 + r * .60

# ---------------------------------------------------------------- breast: three broad pairs of plates that sweep back from the furnace heart
CORE = 1.80
for z, w, h, x, tl in ((1.60, .40, .23, .175, .035), (1.76, .47, .26, .205, .042), (1.925, .50, .27, .225, .045)):
    r = [(-.52, -.10), (-.30, -.42), (.10, -.44), (.42, -.18), (.52, .16), (.34, .44), (-.10, .46), (-.42, .26)]
    armour((x, -.02, z), (.42, -1, .05), (-.36, 0, 1), w, h, thick=.045, bulge=.024, tilt=tl, rim=.013, mirror=True, prof=BIG,
           outline=even([(a * w, b * h) for a, b in r + r[:1]], 24))
r = [(0, -.13), (.10, -.085), (.19, .0), (.20, .065), (.10, .055), (0, .05)]
armour((0, -.05, 2.04), (0, -1, .55), (0, 0, 1), 0, 0, thick=.040, bulge=.03, tilt=.03, rim=.013, prof=BIG, outline=even(r + [(-x, z) for x, z in r[-2::-1]], 24))
q, n = out_from((0, -.05, CORE), (0, -1, .05))
HEART = q
eye_ = lambda w, h: even([(0, -h), (.55 * w, -.52 * h), (w, 0), (.55 * w, .52 * h), (0, h), (-.55 * w, .52 * h), (-w, 0), (-.55 * w, -.52 * h), (0, -h)], 28)
core = slab(eye_(.098, .205), .05, .085, [(1, .5, 0), (1, -.3, 0), (.90, -.5, .25), (.68, -.5, .58), (.36, -.5, .88), (0, -.5, 1)], 180)
core.paint(EMBER).tint(HOT, 1 - smoothstep(core.t, .25, .95))
core.v += q + A([0, -.045, 0])
m.add(core.use(GLOW), 'breast')
bez = slab(eye_(.158, .275), .05, .02, [(1, .5, 0), (1, -.2, 0), (.93, -.5, .1), (.82, -.5, .1), (.80, -.1, .1), (0, -.1, .1)], 46)      # its bezel
bez.v += q + A([0, -.012, 0])
m.add(bez.paint(OBS).tint(TRIM, (bez.t < .94) * (bez.t > .81)).use('stone').surface(*SLEEK), 'breast')
for z, a, ln in ((.15, -50, 1), (.0, -90, 1.12), (-.15, -130, 1)):   # three pairs of ribs that clasp the heart
    x = .150 if a == -90 else .130
    g = tube([(0, .02, .07 * ln), (0, -.070, .05 * ln), (0, -.110, -.02), (0, -.098, -.085 * ln)], [(.036, .032), (.032, .028), (.021, .018), 0], sides=8, res=4, up=(1, 0, 0), sharp=180, cap='none')
    g.grad(IVORY, ROOT, 'z').use('bone').surface(*SLEEK).rot(0, -a, 0).move(q[0] + x, q[1] + .01, q[2] + z)
    m.add(g, 'breast', mirror=True)
seam([((0, .02, 1.60), (.80, -.62, 0)), ((0, .06, 1.48), (.90, -.44, 0)), ((0, .12, 1.36), (.97, -.22, 0))], .014)

# ---------------------------------------------------------------- shoulders, arms, legs: a few large plates in graded rows
arm_up = unit(SH - EL)
for k, (c, d, w, h) in enumerate([((.755, .06, 1.71), (.9, -.2, .2), .33, .36), ((.57, .0, 1.91), (.70, -.28, .8), .46, .42)]):
    p, n = armour(c, d, arm_up, w, h, thick=.045, bulge=.060, tilt=.055, rim=.013 * k, mirror=True, n=24)
    if k:
        spike(p + n * .06, unit(n + A([.2, .1, .3])), .32, .064, .056, (.2, .35, 1), mirror=True, at=p, collar=True, sides=14)
armour(EL * .52 + WR * .48, (.85, .0, .55), unit(EL - WR), .235, .44, thick=.034, bulge=.034, tilt=.030, mirror=True, n=24)        # one long bracer
spike(EL + (0, .04, 0), unit(EL - WR + A([.1, 0, .1])), .30, .052, .046, (.1, .2, 1), mirror=True, sink=0, collar=True)
thigh_up = unit(HIP - KNEE + A([0, 0, .3]))
for k, (c, w, h) in enumerate([((.485, -.13, .99), .34, .36), ((.36, .05, 1.17), .46, .44)]):
    armour(c, (.9, -.45, .15), thigh_up, w, h, thick=.045, bulge=.060, tilt=.055, rim=.013 * k, mirror=True, n=24)
seam([(HIP * .85 + KNEE * .15 + (0, .02, .02), (.78, .62, .15)), (HIP * .65 + KNEE * .35, (.80, .60, .1)), (HIP * .35 + KNEE * .65 + (0, .06, 0), (.86, .50, 0)), (HIP * .15 + KNEE * .85 + (0, .07, 0), (.92, .40, 0))], .014)
armour(KNEE, (.25, -1, .25), (0, -.2, 1), .27, .30, thick=.045, bulge=.060, tilt=.03, mirror=True, n=24)
spike(out_from(KNEE, (.2, -1, .35))[0] + (0, -.05, 0), (.15, -1, .4), .20, .046, .042, (0, .1, 1), mirror=True, at=KNEE, collar=True)
armour(KNEE * .5 + HOCK * .5, (.45, -.8, -.3), unit(KNEE - HOCK), .235, .42, thick=.034, bulge=.034, tilt=.030, mirror=True, n=24)      # one long greave
armour(HOCK * .60 + BALL * .40, (.1, -.75, .6), unit(HOCK - BALL), .215, .36, thick=.030, bulge=.030, tilt=.026, mirror=True, n=24)
spike(HOCK + (0, .06, 0), (0, .9, .25), .27, .050, .044, (0, .1, 1), mirror=True, at=HOCK + A([0, .02, -.03]), sink=.02, collar=True)


# ---------------------------------------------------------------- claws
def claw(root, d, down, ln, r, bone, collar=True):
    """Smooth hooked claw that grows out of a neat ring."""
    root, d, down = A(root, float), unit(d), unit(down)
    pts = [root - d * ln * .12, root + d * ln * .38 - down * ln * .04, root + d * ln * .72 + down * ln * .16, root + d * ln * .92 + down * ln * .52]
    g = tube(pts, [(r * .95, r * 1.05), (r * .84, r), (r * .50, r * .62), 0], sides=9, res=3, up=-down, sharp=180, cap='none')
    g.grad(ROOT, IVORY, unit(d + down * .4)).use('bone').surface(*SLEEK)
    m.add(g, bone, mirror=True)
    if collar:
        m.add(ring(r * 1.02, r * .26, 20, 8).aim(root - d * ln * .02, d, -down).paint(TRIM).use('bone').surface(*SLEEK), bone, mirror=True)


tb = Batch('stone', 46, LACQ)
for k, t in enumerate(TOES):
    d = unit((t - BALL) * (1, 1, 0))
    claw(t + d * .035 + (0, 0, .012), d + (0, 0, .25), (0, 0, -1), .25, .058, f'toe{k + 1}.L')
    armour(BALL * .42 + t * .58, (0, 0, 1), -d, .135, .27, thick=.024, bulge=.028, tilt=.016, mirror=True, to=(tb, RIMS), n=22)
tb.done(mirror=True)
palm = fuse([ball((.082, .062, .088)).aim(WR + HANDV * .09, HANDV, -HN), T([WR - HANDV * .03, WR + HANDV * .12], [.07, .075], sides=12),
             *[T([WR + HANDV * .05 + (f[0] - WR - HANDV * .15) * .6, f[0]], [.034, .044], sides=10) for f in FINGERS]], voxel=.012, smooth=8, tris=1100).surface('wyrm', .7)
m.add(palm.paint(OBS).tint(HIDE_DK, lambda v, n: smoothstep(-n[:, 2], .2, .9)), 'hand.L', mirror=True)
pb = Batch('stone', 46, LACQ)
armour(WR + HANDV * .09, HN, -HANDV, .205, .235, thick=.024, bulge=.034, tilt=.014, on=tree(palm), to=(pb, RIMS), n=24)
pb.done('hand.L', mirror=True)


def digit(pts, r, d, bone, ln):
    """Plain smooth finger with soft joints, then the claw."""
    q = []
    for a, b in zip(pts, pts[1:]):
        q += [a, a * .5 + b * .5]
    q.append(pts[-1])
    rr = np.interp(np.linspace(0, 1, len(q)), [0, 1], [r * 1.08, r * .92]) * A([1.05 if i % 2 == 0 else .96 for i in range(len(q))])
    g = tube(q, rr, sides=12, res=2, sharp=180).surface(*SLEEK)
    m.add(g.paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(n @ HN, .0, 1) * .7), bone, mirror=True)
    claw(pts[-1], d, -HN, .22 * ln, r * .86, bone)


for k, (a, b, c, e, d, ln) in enumerate(FINGERS):
    digit([a, b, c, e], .042, unit(d * .75 - HN * .65), f'claw{k + 1}.L', ln)
a = WR + HANDV * .05 - HX * .06
b = a + (HANDV * .5 - HX * .75 - HN * .15) * .085
c = b + (HANDV * .8 - HX * .35 - HN * .5) * .07
digit([a, b, c], .040, unit(HANDV - HN * .6), 'hand.L', .85)
BELT.done()

# ---------------------------------------------------------------- head: smooth skull and jaw, then a few designed plates
def hull(stations, res=5, cross=3, sharp=60):
    """Solid through half cross-sections, smooth both ways: [(y, [(x, z) from bottom centre to top centre])]."""
    y = A([s[0] for s in stations], float)
    half = A([s[1] for s in stations], float)
    st = spline(np.concatenate([y[:, None], half.reshape(len(y), -1)], 1), res)
    rings = []
    for r in st:
        h = spline(r[1:].reshape(-1, 2), cross)
        h[:, 0] = np.maximum(h[:, 0], 0)
        full = np.vstack([h, (h[1:-1] * (-1, 1))[::-1]])
        rings.append(np.stack([full[:, 0], np.full(len(full), r[0]), full[:, 1]], 1))
    return forge._stitch(rings, True, sharp)


def on_head(g):
    g.v = HEAD + (g.v * HS) @ Rh.T
    return g


#         palate     lip in       lip out       cheek        socket       brow edge    brow top     crest
SKULL = [(.20, [(0, -.03), (.07, -.02), (.11, .00), (.13, .05), (.135, .10), (.12, .15), (.07, .18), (0, .19)]),
         (.09, [(0, -.03), (.13, -.03), (.195, -.03), (.225, .03), (.205, .10), (.17, .17), (.10, .22), (0, .235)]),
         (-.04, [(0, -.03), (.13, -.05), (.20, -.065), (.225, .01), (.182, .09), (.172, .17), (.115, .215), (0, .225)]),
         (-.15, [(0, -.02), (.12, -.05), (.18, -.065), (.195, -.005), (.142, .065), (.138, .140), (.095, .18), (0, .185)]),
         (-.27, [(0, -.01), (.10, -.045), (.148, -.055), (.155, .0), (.112, .055), (.096, .098), (.065, .13), (0, .14)]),
         (-.40, [(0, -.01), (.08, -.045), (.12, -.05), (.122, .0), (.10, .045), (.08, .078), (.045, .098), (0, .108)]),
         (-.52, [(0, -.02), (.07, -.055), (.105, -.065), (.112, -.01), (.10, .045), (.082, .088), (.045, .108), (0, .10)]),
         (-.61, [(0, -.05), (.05, -.08), (.078, -.095), (.085, -.035), (.072, .02), (.055, .06), (.03, .078), (0, .072)]),
         (-.665, [(0, -.09), (.018, -.125), (.03, -.135), (.04, -.07), (.035, -.02), (.026, .02), (.014, .032), (0, .03)])]
JAW = [(.10, [(0, -.17), (.12, -.17), (.195, -.11), (.17, -.04), (.10, -.08), (0, -.09)]),
       (-.05, [(0, -.20), (.115, -.19), (.19, -.125), (.175, -.075), (.11, -.11), (0, -.115)]),
       (-.20, [(0, -.185), (.085, -.175), (.152, -.12), (.142, -.075), (.10, -.11), (0, -.125)]),
       (-.35, [(0, -.165), (.065, -.155), (.118, -.108), (.112, -.07), (.08, -.10), (0, -.115)]),
       (-.49, [(0, -.17), (.055, -.16), (.098, -.115), (.092, -.078), (.06, -.10), (0, -.115)]),
       (-.575, [(0, -.165), (.032, -.155), (.06, -.125), (.056, -.095), (.035, -.11), (0, -.115)]),
       (-.605, [(0, -.15), (.012, -.145), (.026, -.13), (.024, -.112), (.012, -.115), (0, -.118)])]
MOUTH = '#7a1420'
sk, jw = hull(SKULL), hull(JAW)
sk_t, jw_t = tree(sk), tree(jw)
v = sk.v
sk.paint(HIDE).tint(HIDE_HI, smoothstep(abs(v[:, 0]) - .10, .0, .10) * (1 - smoothstep(v[:, 2], .0, .06)) * .6)
sk.tint(OBS, smoothstep(v[:, 1], -.06, .10) * smoothstep(v[:, 2], .06, .14))
sk.tint('#1a0508', (np.exp(-((v[:, 1] + .17) / .10) ** 2 - ((v[:, 2] - .07 - .35 * (v[:, 1] + .17)) / .035) ** 2) * 1.8))
roof = lambda v, n: (n[:, 2] < -.6) * (abs(v[:, 0]) < .17) * (v[:, 1] < .03) * 1.0
sk.tint(MOUTH, roof).tint(EMBER, lambda v, n: roof(v, n) * smoothstep(v[:, 1], -.32, -.05) * .8)
v = jw.v
jw.paint(HIDE).tint(HIDE_HI, smoothstep(v[:, 2], -.14, -.09) * .4).tint(OBS, 1 - smoothstep(v[:, 2], -.165, -.135))
bed = lambda v, n: (n[:, 2] > .5) * (abs(v[:, 0]) < .14) * 1.0
jw.tint(MOUTH, bed).tint(EMBER, lambda v, n: bed(v, n) * smoothstep(v[:, 1], -.32, -.05) * .8)
m.add(on_head(sk.copy().surface('wyrm', .75)), 'head')
m.add(on_head(jw.copy().surface('wyrm', .75)), 'jaw')

HPL, JPL, HPC = (Batch('stone', 46, LACQ) for _ in range(3))
HRM = Batch(GLOW, 180)
armour((0, -.33, 0), (0, 0, 1), (0, 1, .1), .150, .36, thick=.020, bulge=.024, tilt=.010, on=sk_t, to=(HPC, HRM), n=24)          # one long plate down the snout
armour((0, -.50, .005), (0, -1, .22), (0, .2, 1), .112, .135, thick=.016, bulge=.020, tilt=.006, on=sk_t, to=(HPC, HRM), n=24, prof=BIG, base=OBS_HI, hi='#d8403a')      # beak
armour((0, .02, .05), (0, 0, 1), (0, 1, .1), .250, .34, thick=.024, bulge=.030, tilt=.020, on=sk_t, to=(HPC, HRM), n=24)            # crown
armour((0, .04, .02), (1, 0, .06), (0, -1, .1), .22, .30, thick=.026, bulge=.034, tilt=.026, on=sk_t, to=(HPL, HRM), rim=.008, n=24, mirror=True)      # cheek
armour((.03, -.03, -.14), (1, 0, -.35), (0, -1, 0), .16, .36, thick=.020, bulge=.024, tilt=.020, on=jw_t, to=(JPL, HRM), n=24, mirror=True)      # jaw


def edge(table, k, y):
    t = sorted(table)
    return A([np.interp(y, [q[0] for q in t], [q[1][k][j] for q in t]) for j in (0, 1)])


HPL.done('head', mirror=True, move=on_head)
HPC.done('head', move=on_head)
HRM.done('head', mirror=True, move=on_head)
JPL.done('jaw', mirror=True, move=on_head)
m.add(on_head(ball((.11, .10, .055), 16, 10).move(0, .03, -.06).paint(EMBER).tint(HOT, lambda v, n: smoothstep(-n[:, 1], .1, .8)).use(GLOW)), 'head')   # throat fire
# Forked tongue.
tg = tube([(0, .02, -.105), (0, -.12, -.098), (0, -.26, -.088), (0, -.38, -.080)], [(.055, .018), (.055, .018), (.040, .015), (.026, .012)], sides=12, res=5, sharp=180)
m.add(on_head(tg.paint('#d8483e').tint('#a02a30', lambda v, n: (abs(v[:, 0]) < .008) * (n[:, 2] > .3) * .6)), 'tongue')
fk = tube([(.006, -.36, -.080), (.018, -.43, -.074), (.036, -.49, -.052), (.040, -.53, -.060)], [(.018, .011), (.013, .009), (.009, .008), 0], sides=8, res=3, sharp=180)
m.add(on_head(fk.paint('#e0523c')), 'tongue', mirror=True)


def tooth(table, k, y, ln, up, bone, dx=0):
    """One clean curved tooth."""
    x, z = edge(table, k, y)
    x += dx
    r = .015 + ln * .13
    c = tube([(x - .012, y, z - up * .020), (x - .002, y - .008, z + up * ln * .50), (x - .010, y + .012, z + up * ln)], [(r, r * .85), (r * .66, r * .56), 0], sides=8, res=3, sharp=180, up=(1, 0, 0), cap='none')
    m.add(on_head(c.grad('#f0cf9a', '#fffdf4', (0, 0, up)).use('bone').surface(*SLEEK)), bone, mirror=True)


for y, ln in ((-.632, .065), (-.568, .175), (-.487, .085), (-.412, .115), (-.340, .085), (-.268, .110), (-.200, .070)):
    tooth(SKULL, 2, y, ln, -1, 'head')
for y, ln in ((-.518, .140), (-.446, .070), (-.374, .085), (-.302, .065), (-.235, .070)):
    tooth(JAW, 3, y, ln, 1, 'jaw', -.022)
for tab, k, up, bone in ((SKULL, 1, -1, 'head'), (JAW, 4, 1, 'jaw')):                    # gums
    pts = [(edge(tab, k, y)[0] + .018, y, edge(tab, k, y)[1] - up * .004 + (.018 if up > 0 else 0)) for y in np.linspace(-.59, -.05, 8)]
    m.add(on_head(tube(pts, .015, sides=6, res=2, sharp=180).paint('#a82c34').tint('#e0605a', lambda v, n: smoothstep(n[:, 2] * up, .0, .8) * .7)), bone, mirror=True)

# Brow blades, swept back into points, with a line of trim; cheekbones.
BROW = [(.030, -.42, .100), (.072, -.31, .126), (.122, -.19, .172), (.195, -.04, .232), (.285, .16, .33)]
brow = tube(BROW, [(.014, .014), (.026, .024), (.034, .032), (.042, .038), 0], sides=12, res=5, sharp=180, cap='round')
m.add(on_head(brow.copy().paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(n[:, 2], .2, .95)).use('bone').surface(*SLEEK)), 'head', mirror=True)
bt = tree(brow)
ln_ = []
for p in spline(BROW, 6)[3:-3]:
    h = bt.ray_cast(Vector(p), Vector((.80, -.45, -.12)), .3)
    if h[0] is not None:
        ln_.append(A(h[0]) + unit((.80, -.45, -.12)) * .002)
m.add(on_head(tube(ln_, list(np.linspace(.008, .010, len(ln_) - 1)) + [.004], sides=6, res=1, sharp=180).paint(TRIM).use('bone').surface(*SLEEK)), 'head', mirror=True)
chk = tube([(.115, -.36, -.01), (.175, -.2, -.012), (.225, -.05, .015), (.27, .12, .03), (.34, .33, .0)], [(.012, .02), (.030, .034), (.045, .045), (.040, .040), 0], sides=12, res=5, sharp=180)
m.add(on_head(chk.paint(HIDE_HI).tint(OBS, lambda v, n: smoothstep(v[:, 1], -.24, -.02)).tint(IVORY, lambda v, n: smoothstep(v[:, 1], .16, .33)).use('bone').surface(*SLEEK)), 'head', mirror=True)


def thorn(pts, r, bone, mirror=True, c0=ROOT, c1=IVORY, sides=10):
    g = tube(pts, [(r, r), (r * .72, r * .72), (0, 0)], sides=sides, res=5, sharp=180, cap='none')
    m.add(on_head(g.grad(c0, c1, unit(A(pts[-1], float) - A(pts[0], float))).use('bone').surface(*SLEEK)), bone, mirror=mirror)


thorn([(.17, .05, -.12), (.25, .2, -.17), (.285, .42, -.19)], .038, 'jaw')               # jaw hooks, in one graded sweep
thorn([(.10, -.03, -.18), (.14, .1, -.245), (.16, .27, -.30)], .033, 'jaw')
thorn([(.085, -.18, -.17), (.105, -.09, -.225), (.115, .03, -.265)], .027, 'jaw')
thorn([(0, -.53, -.15), (0, -.58, -.23), (0, -.53, -.32)], .034, 'jaw', mirror=False)
thorn([(0, -.52, .09), (0, -.565, .19), (0, -.48, .30)], .040, 'head', mirror=False)     # nose horn
# Nostrils: smooth rims round a live ember.
nr = ring(1, .36, 18, 8).scale(.023, .013, .020).aim((.093, -.575, .038), (.82, -.45, .35), (0, 1, .4))
m.add(on_head(nr.paint('#8a1f22')), 'head', mirror=True)
m.add(on_head(ball((.020, .0095, .008), 12, 8).aim((.091, -.574, .037), (.82, -.45, .35), (0, 1, .4)).paint(EMBER).use(GLOW)), 'head', mirror=True)
# Eyes: long burning slits that run up and back under the brow, between clean lids.
EYE = A([(.108, -.290, .050), (.138, -.225, .084), (.172, -.140, .112), (.200, -.055, .140)])
eye = tube(EYE, [(.005, .005), (.036, .032), (.038, .034), (.005, .005)], sides=14, res=6, sharp=180)
v = eye.v
eye.paint(HOT).tint(EMBER, np.maximum(smoothstep(-v[:, 1], .230, .285), smoothstep(v[:, 1], -.11, -.06)))
m.add(on_head(eye.use(GLOW)), 'head', mirror=True)
pup = ball((.010, .012, .032), 12, 8).aim((.180, -.190, .117), (-.70, -.05, .70), (.7, -.2, .7))
m.add(on_head(pup.paint('#1a0508')), 'head', mirror=True)
for dz, r, c in ((.040, .011, OBS), (-.038, .011, HIDE_DK)):
    b = 1 if dz > 0 else -1
    pts = [EYE[0] + (.0, -.02, dz * .3), EYE[1] + (.004, 0, dz), EYE[2] + (.004, 0, dz * 1.05), EYE[3] + (0, .025, dz * .5)]
    q = [A(sk_t.find_nearest(Vector(p))[0]) * .5 + A(p) * .5 for p in pts]
    m.add(on_head(tube(q, [r * .4, r, r, r * .4], sides=6, res=4, sharp=180).paint(c)), 'head', mirror=True)


# The crown of five horns: smooth, with a collar of trim and a line of fire at the root.
def horn(pts, r, mirror):
    p = spline(pts, 10)
    u = np.linspace(0, 1, len(p))
    ridge = 1 + .075 * np.where(np.arange(len(p)) % 3 == 0, 1, -.35) * smoothstep(u, .86, .60) * (u > .03)        # rings, as on a ram's horn
    rr = r * np.interp(u, [0, .33, .66, 1], [1, .86, .55, .05]) * ridge
    g = forge.tube(p, rr, sides=14, res=1, sharp=180)
    ax = unit(A(pts[-1], float) - A(pts[0], float))
    g.grad(ROOT, IVORY, ax, lo=A(pts[0]) @ ax + .04)
    k = np.minimum(np.arange(len(g.v)) // 14, len(p) - 1)
    g.tint('#2a0f12', (k % 3 != 0) * .42 * smoothstep(u[k], .86, .55)).use('bone').surface(*SLEEK)
    m.add(on_head(g), 'head', mirror=mirror)
    d = unit(A(pts[1], float) - pts[0])
    c0 = A(pts[0]) + d * .040
    m.add(on_head(ring(r * 1.04, r * .15, 16, 5).aim(c0 + d * r * .38, d).paint(EMBER).use(GLOW)), 'head', mirror=mirror)
    m.add(on_head(ring(r * 1.10, r * .30, 16, 6).aim(c0, d).paint(TRIM).use('bone').surface(*SLEEK)), 'head', mirror=mirror)


horn([(0, .06, .20), (0, .16, .38), (0, .36, .54), (0, .68, .62)], .056, False)
horn([(.10, .07, .19), (.20, .20, .36), (.27, .42, .50), (.27, .76, .60)], .060, True)
horn([(.17, .09, .11), (.33, .20, .18), (.44, .40, .26), (.46, .70, .38)], .050, True)

# ---------------------------------------------------------------- wings: whole membranes with a smooth scalloped edge
CROSS, RES = 12, 11
RIBS = [(FING[0], ['f11.L', 'f12.L', 'f13.L']), (FING[1], ['f21.L', 'f22.L', 'f23.L']), (FING[2], ['f31.L', 'f32.L', 'f33.L']),
        (FING[3], ['f41.L', 'f42.L', 'f43.L']), (SPUR, ['spur.L']), (FLANK, ['chest', 'spine', 'hips'])]
NAMES = [b for _, bs in RIBS for b in bs]
RC = []
for c, _ in RIBS:
    c = spline(c, 14)
    RC.append((c, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])))


def rib_at(i, u):
    c, d = RC[i]
    return np.stack([np.interp(np.asarray(u) * d[-1], d, c[:, j]) for j in range(3)], -1)


def rib_w(bones, u):
    """Weights along a rib made of several bones: soft at each joint."""
    n = len(bones)
    x = np.atleast_1d(A(u, float)) * n - .5
    w = np.zeros((n, len(x)))
    lo = np.clip(np.floor(x).astype(int), 0, n - 1)
    hi = np.minimum(lo + 1, n - 1)
    t = smoothstep(np.clip(x - lo, 0, 1), .15, .85)
    for j in range(len(x)):
        w[lo[j], j] += 1 - t[j]
        w[hi[j], j] += t[j]
    return w


FF = np.append(np.linspace(0, .965, RES) ** .9, 1.0)          # samples from root to edge; the last one is the bright hem
SCAL = [.24, .24, .24, .26, .30]
TEAR = {(0, 4): .13, (0, 9): .06, (1, 7): .20, (1, 8): .08, (2, 3): .07, (2, 9): .15, (3, 5): .11, (3, 10): .05, (4, 4): .16, (4, 8): .06}      # old wounds in the hem: (panel, column): depth


class Wing:
    """The left membrane. (i, t, f): panel, 0..1 across it, 0..1 from the root to its free edge."""

    def at(s, i, t, f):
        u = np.atleast_1d(A(f, float)) * (.97 - SCAL[i] * math.sin(math.pi * t) ** .9 - TEAR.get((i, round(t * CROSS, 3)), 0))
        p = rib_at(i, u) * (1 - t) + rib_at(i + 1, u) * t
        p[:, 1] += .13 * math.sin(math.pi * t) ** .8 * np.sin(np.pi * np.minimum(u * .95, 1)) * (1 if i < 4 else .6)
        w = np.zeros((len(NAMES), len(u)))
        for j, q in ((i, 1 - t), (i + 1, t)):
            rw = rib_w(RIBS[j][1], u)
            for a, b in enumerate(RIBS[j][1]):
                w[NAMES.index(b)] += rw[a] * q
        return p, w

    def sheet(s):
        tt = [(i, k / CROSS) for i in range(5) for k in range(CROSS)] + [(4, 1.0)]
        ff = FF
        cols = [s.at(i, t, ff) for i, t in tt]
        P, W_ = np.vstack([c[0] for c in cols]), np.hstack([c[1] for c in cols])
        nc = RES + 1
        q = [(a * nc + b, a * nc + b + 1, (a + 1) * nc + b + 1, (a + 1) * nc + b) for a in range(len(tt) - 1) for b in range(RES)]
        g = Geo(P, q, sharp=180)
        N = g.normals()
        if N[:, 1].mean() > 0:
            g.f, N = [f[::-1] for f in g.f], -N
        k = len(P)
        rim = [a * nc + RES for a in range(len(tt))]
        f2 = g.f + [tuple(a + k for a in f[::-1]) for f in g.f]
        for a, b in zip(rim, rim[1:]):
            e = (a, b, b + k, a + k)
            f2.append(e if np.dot(np.cross(P[b] - P[a], N[a] * -.012), P[a] - P[a - 1]) > 0 else e[::-1])
        out = Geo(np.vstack([P + N * .006, P - N * .006]), f2, sharp=180)
        u = np.tile(np.tile(ff, len(tt)), 2)
        rb = np.tile(np.repeat([abs(math.cos(math.pi * t)) for _, t in tt], nc), 2)
        out.paint('#7a1220').tint('#d02a2c', smoothstep(u, .05, .55)).tint('#e6452a', smoothstep(u, .60, .92)).tint('#ff8a35', smoothstep(u, .88, .99))
        out.tint('#5a0e1c', smoothstep(rb, .70, 1.0) * .7 * (1 - smoothstep(u, .6, .95)))
        out.tint('#ffd070', (u > .99) * 1.0)
        out.w = ('custom', NAMES, np.hstack([W_, W_]))
        at = A([(i + t, f, 0) for i, t in tt for f in ff])
        out.p0 = np.vstack([at, at])
        return out.surface('wingskin')

    def struts(s):
        """Two smooth folds in every panel fan out from the root and run to the edge."""
        b, ws = Batch('skin', 180, SLEEK), []
        for i in range(5):
            for t in (1 / 3, 2 / 3):
                p, w = s.at(i, t, FF[1:-1])
                b.put(forge.tube(p, np.concatenate([[.002, .010], np.linspace(.015, .012, RES - 4), [.004]]), sides=6, res=1, cap='none', sharp=180, up=(0, 1, 0)).paint('#7a1220').tint('#e0501c', lambda v, n: smoothstep(np.linalg.norm(v - W, axis=1), .4, 1.4)))
                g = b.gs[-1]
                near = np.argmin(np.linalg.norm(g.v[:, None] - p[None], axis=2), axis=1)
                ws.append(w[:, near])
        g = b.geo()
        g.w = ('custom', NAMES, np.hstack(ws))
        return g


wg = Wing()
for g in (wg.sheet(), wg.struts()):
    m.add(g, mirror=True)

for i, (c, bs) in enumerate(RIBS[:5]):
    pts, n = list(c), len(c)
    nn = 29 if i < 4 else 15
    u = np.linspace(0, 1, nn)
    p = rib_at(i, u)
    r = np.interp(u, [0, 1], [.052 if i < 4 else .044, .020])
    for j in range(1, n - 1):                             # joints swell softly
        r = r * (1 + .30 * np.exp(-((u - j / (n - 1)) / .045) ** 2))
    g = forge.tube(p, r, sides=10, res=1, cap='none', sharp=180)
    uu = np.repeat(u, 10)
    g.paint(OBS).tint(OBS_HI, smoothstep(uu, .0, .5) * .6).tint('#c8302c', smoothstep(uu, .55, 1) * .8)
    g.w = ('custom', bs, rib_w(bs, uu))
    m.add(g.use('bone').surface(*SLEEK), mirror=True)
    d = unit(pts[-1] - pts[-2])
    claw(pts[-1] - d * .02, d, (0, .35, -.6), .26, .032, bs[-1])
    for j in range(1, 2 if i == 0 else 1):                # one hook, on the leading finger
        t_ = unit(pts[j + 1] - pts[j - 1])
        fw = unit(A([0, -1, 0]) + t_ * t_[1])
        up = unit(np.cross(t_, fw))
        up = up if up[2] + up[0] > 0 else -up
        r0 = .060 - .010 * j
        spike(pts[j], fw + up * .7, .20 - .03 * j, r0 * .66, r0 * .60, up * .3 + t_, mirror=True, bone=bs[min(j, len(bs) - 1)], sink=0, sides=8)
m.add(ball((.088, .080, .088), 18, 12).move(*W).paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(n[:, 2], 0, 1)).use('bone').surface(*SLEEK), 'wing2.L', mirror=True)
for d, lean, ln in (((-.25, -.35, 1), (-.2, -.9, .1), .48), ((.45, -.45, .8), (.5, -.8, 0), .30)):
    spike(W, d, ln, .036 + .045 * ln, .032 + .04 * ln, lean, mirror=True, bone='wing2.L', sink=.0, collar=ln > .4)
for tt, w in ((.72, .20), (.34, .235)):                          # graded plates along the leading edge, down to the shoulder
    armour(E * (1 - tt) + W * tt, (-.2, -1, .15), unit(W - E), w, .42, thick=.032, bulge=.036, tilt=.034, mirror=True, n=24)
for tt, w in ((.92, .265), (.56, .30)):
    armour(S * (1 - tt) + E * tt, (-.1, -.6, .8), unit(E - S), w, .42, thick=.034, bulge=.040, tilt=.036, mirror=True, n=24)
seam([(E * .86 + W * .14, (-.55, .80, .1)), (E * .5 + W * .5, (-.55, .80, .1)), (E * .12 + W * .88, (-.55, .80, .1))], .013)

# ---------------------------------------------------------------- tail blade
tp, td = TAIL[-1], unit(TAIL[-1] - TAIL[-2])
BZ = [-.12, -.06, .0, .07, .15, .27, .42, .58, .70, .75]                   # a smooth spade: one lens section from collar to tip
bw = lambda z: spline(np.stack([BZ, [.036, .050, .130, .205, .205, .165, .115, .062, .018, .0]], 1), 8)[:, 1] if z is None else np.interp(z, spline(A(BZ)[:, None], 8)[:, 0], bw(None))
bh = lambda z: np.interp(z, [-.12, .0, .15, .5, .75], [.040, .050, .050, .032, .0])
face_ = lambda x, z: bh(z) * (1 - np.clip(abs(x) / np.maximum(bw(z), 1e-4), 0, 1) ** 1.6)
bz, bs_ = np.concatenate([np.linspace(-.12, .70, 24), [.725, .742]]), A([1, .97, .87, .858, .55, .28, 0, -.28, -.55, -.858, -.87, -.97])
rings = []
for z in bz:
    x = np.concatenate([bs_, -bs_]) * bw(z)
    rings.append(np.stack([x, np.concatenate([np.ones(12), -np.ones(12)]) * face_(x, z), np.full(24, z)], 1))
rings.append(A([[0, 0, .75]]))
bl2 = forge._stitch(rings, True, 180)
q = np.append(np.tile(abs(np.concatenate([bs_, bs_])), len(bz)), [1.] * (len(bl2.v) - 24 * len(bz)))
bl2.paint(OBS).tint(OBS_HI, smoothstep(q, .8, .1) * .7).tint(IVORY, (q > .865) * 1.0)
parts = [bl2.use('bone').surface(*SLEEK)]
for sy in (-1, 1):                                                        # one inlaid line of fire on each side
    z = np.linspace(.02, .60, 12)
    g = forge.tube(np.stack([0 * z, sy * (bh(z) - .001), z], 1), .014 * np.sin(np.linspace(.12, np.pi - .05, 12)) ** .6, sides=8, res=1, up=(0, 1, 0), cap='none', sharp=180)
    parts.append(g.paint(EMBER).tint(HOT, .6).use(GLOW))
parts.append(ring(.052, .016, 18, 8).aim((0, 0, -.09), (0, 0, 1)).paint(TRIM).use('bone').surface(*SLEEK))
for g in parts:
    m.add(g.aim(tp - td * .02, td, (1, 0, 0)), 'tail8')
for a in (0, 180):
    rd = A([1, 0, 0]) * math.cos(math.radians(a))
    spike(tp - td * .14 + rd * .03, rd + td * .5, .20, .028, .026, td, bone='tail8')

for b, mir in ((PLATES, True), (RIMS, True), (PLATES_C, False), (RIMS_C, False)):
    b.done(mirror=mir)

# ---------------------------------------------------------------- effects
FX = {}
MO = hd((0, -.34, -.135))                                 # inside the open mouth
BEAM = 5.7


def fxbone(name, head, parent, d=(0, 0, .3)):
    m.bone(name, head, A(head, float) + d, parent)


for n in ('orange', 'yellow', 'white', 'spiral', 'flare', 'charge', 'suck'):
    fxbone('fx_' + n, MO, 'head', (0, -.4, 0))
fxbone('fx_smoke', (0, -4, 1.9), 'root')
for i in (1, 2, 3):
    fxbone(f'fx_puff{i}', MO + (0, -.10, .02), 'head')
    fxbone(f'fx_ring{i}', MO, 'head', (0, -.3, 0))
fxbone('fx_heart', HEART + (0, -.10, 0), 'breast', (0, -.2, 0))
fxbone('fx_scorch', (0, -5.6, .02), 'root')
fxbone('fx_halo', (0, -.15, .03), 'root')
fxbone('fx_burst', (0, -1.15, 1.55), 'root', (0, -.3, 0))
fxbone('fx_ash1', (0, -.5, .2), 'root')
fxbone('fx_ash2', (0, .1, 1.2), 'root')
ry = np.random.RandomState(21)


def fx_add(g, bone, rgb0=None, alpha=None):
    if rgb0 is not None:
        g.paint(rgb0, alpha)
    m.add(g.use('fx'), bone)


def lobed(k, amp, n=None):
    """Closed outline with k soft points, for twisted flames."""
    a = np.linspace(0, 2 * np.pi, n or k * 3, endpoint=False)
    r = 1 - amp + amp * (.5 + .5 * np.cos(a * k)) ** 1.5 * 2
    return np.stack([r * np.cos(a), r * np.sin(a)], 1), r


def jet(k, amp, rad, twist, c_in, c_out, a0, a1, end=1.0, res=3, start=0.0):
    """One layer of the breath: a twisted, lobed jet from the mouth along -Y with a rounded, ragged head."""
    sec, r = lobed(k, amp)
    ts = A([0, .06, .16, .30, .46, .62, .78, .90, .97, 1.0])
    R_ = rad * np.interp(ts, [0, .06, .3, .62, .85, .97, 1], [.22, .34, .56, .78, 1.0, .72, .0])
    g = forge.tube([MO + (0, -start - t * BEAM * end, 0) for t in ts], R_, section=sec, res=res, twist=twist, cap='none', up=(0, 0, 1), sharp=180)
    n = len(sec)
    t = np.clip((MO[1] - start - g.v[:, 1]) / (BEAM * end), 0, 1)
    rr = np.concatenate([np.tile(r, len(g.v) // n), [1] * (len(g.v) % n)])
    g.col[:, :3] = mix(c_in, c_out, smoothstep(rr, r.min(), r.max()))
    g.col[:, 3] = np.interp(t, [0, .05, .7, 1], [a0, a0, a0, a1])
    return g


def flame(base, d, ln, w, bend, c0, c1, a0=1.0, a1=.2):
    """Curling tongue of fire, three-sided."""
    d, bend = unit(d), A(bend, float)
    pts = [base, A(base) + d * ln * .35 + bend * ln * .06, A(base) + d * ln * .7 + bend * ln * .24, A(base) + d * ln + bend * ln * .55]
    g = tube(pts, [(w * .5, w * .3), (w, w * .5), (w * .55, w * .3), 0], sides=3, res=2, cap='none', sharp=180, up=bend)
    t = np.clip((g.v - A(base)) @ d / ln, 0, 1)
    g.col[:, :3], g.col[:, 3] = mix(c0, c1, t), a0 + (a1 - a0) * t ** 2
    return g


def star(c, n, r0, r1, seed, c0, c1, a0=1.0, a1=.3, face=(0, -1, 0), long=None):
    """Comic-book burst: a flat jagged star with n uneven points, facing `face`."""
    rs_ = np.random.RandomState(seed)
    v, al = [(0, 0, 0)], [0]
    for i in range(2 * n):
        a = (i + rs_.uniform(-.25, .25) * (long is None)) * math.pi / n
        r = r0 if i % 2 else (r1 * rs_.uniform(.62, 1.1) if long is None else long[i // 2 % len(long)])
        v.append((r * math.cos(a), 0, r * math.sin(a)))
        al.append(0 if i % 2 else 1)
    g = Geo(v, [(0, 1 + j, 1 + (j + 1) % (2 * n)) for j in range(2 * n)], sharp=180)
    al = A(al, float)
    g.col[:, :3], g.col[:, 3] = mix(c0, c1, al), a0 + (a1 - a0) * al
    return g.aim(c, (0, 0, 1) if abs(face[2]) < .9 else (0, 1, 0), face)


def ember(p, r, c, alpha=1.0):
    g = Geo(A([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.7), (0, 0, -1.7)]) * r, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], sharp=180)
    return g.rot(*ry.uniform(0, 90, 3)).move(*p).paint(c, alpha).use('fx')


def wisp(c, d, side, ln, w, c0='#33222a', c1='#806460', a=.66):
    """A curl of smoke: runs along d, then rolls up towards `side` like a fern."""
    c, d = A(c, float), unit(d)
    e = unit(A(side, float) - d * np.dot(side, d))
    pts = [c, c + d * ln * .30 - e * ln * .07, c + d * ln * .62 + e * ln * .02]
    r, mid_ = ln * .20, c + d * ln * .74 + e * ln * .22
    for k in range(6):
        f = math.radians(-60 + 68 * k)
        pts.append(mid_ + (d * math.cos(f) + e * math.sin(f)) * r * (1 - .13 * k))
    c_ = spline(pts, 4)
    n = len(c_)
    k = np.linspace(0, 1, n)
    wd = w * 2.6 * np.interp(k, [0, .15, .4, .7, 1], [.25, .8, 1.0, .75, .15])
    t_ = np.gradient(c_, axis=0)
    t_ /= np.linalg.norm(t_, axis=1)[:, None]
    b = unit(np.cross(d, e))
    v, col, f = [], [], []
    for l, (tw, al) in enumerate(((0, 1), (55, .7))):          # two thin sheets, turned against each other, clear at their edges
        nn = np.cross(t_, b) * math.cos(math.radians(tw)) + b * math.sin(math.radians(tw))
        for q, x, y in ((-1, 0, .0), (-.35, .5, 1), (.35, 1, .8), (1, 1, 0)):
            v.append(c_ + nn * (wd * q)[:, None])
            col.append(np.column_stack([mix(c0, c1, np.full(n, float(x))), a * al * y * smoothstep(k, 0, .3) * smoothstep(k, 1.02, .7)]))
        f += [((l * 4 + q) * n + i, (l * 4 + q) * n + i + 1, (l * 4 + q + 1) * n + i + 1, (l * 4 + q + 1) * n + i) for q in range(3) for i in range(n - 1)]
    g = Geo(np.vstack(v), f, sharp=180)
    g.col[:] = np.vstack(col)
    return g


# The breath, from the outside in: dark smoke, orange, yellow, white core, spiral sparks.
fx_add(jet(5, .30, .44, 260, '#8a1408', '#ff5a12', .80, .25, res=4), 'fx_orange')
for i in range(16):
    t, a = .08 + .055 * i, i * 2.4
    r = .44 * np.interp(t, [0, .3, .62, .85, 1], [.2, .56, .78, 1.0, .6]) * .8
    rd = A([math.cos(a), 0, math.sin(a)])
    fx_add(flame(MO + rd * r + (0, -t * BEAM, 0), rd * .55 + (0, -1, 0), .45 + .55 * t, .07 + .07 * t, rd * .6 + (0, .55, 0), '#ff8a1c', '#c81e08', .95, .3), 'fx_orange')
fx_add(jet(4, .26, .29, -320, '#ff9a1e', '#ffd84a', .95, .5, .97, res=4), 'fx_yellow')
fx_add(jet(3, .12, .155, 200, '#fff2b8', '#ffffff', 1, .9, .93, res=2), 'fx_white')
for q in (0, math.pi):
    for i in range(20):
        t = .06 + .045 * i
        a = q + i * .62
        r = np.interp(t, [0, 1], [.14, .62])
        fx_add(ember(MO + (r * math.cos(a), -t * BEAM, r * math.sin(a)), .016 + .018 * t, HOT if i % 3 else '#ffffff'), 'fx_spiral')
# Muzzle flare: jagged stars across the jet, and petals of flame.
for sd_, r0, r1, c0, c1, al, dy in ((31, .22, .52, '#ff7a1c', '#e8330c', .85, .36), (32, .16, .38, '#ffd24a', '#ff9a2a', .95, .39), (33, .10, .24, '#ffffff', '#fff0b0', 1, .42)):
    fx_add(star(MO + (0, -dy, 0), 11, r0, r1, sd_, c0, c1, al, .35), 'fx_flare')
for i in range(7):
    a = i * 2 * math.pi / 7 + .3
    rd = A([math.cos(a), 0, math.sin(a)])
    fx_add(flame(MO + rd * .12 + (0, -.1, 0), rd * .8 + (0, -.7, 0), .62, .07, (0, -.4, 0), HOT, '#ff4a10', 1, .1), 'fx_flare')
# Charge: orb in the jaws, and streaks that rush in while it breathes in.
for fc in ((0, -1, 0), (1, 0, 0)):
    fx_add(star(MO + (0, -.12, 0), 12, .13, .24, 61, '#ff8a1c', '#ff4a10', .85, .0, face=fc), 'fx_charge')
    fx_add(star(MO + (0, -.12, 0), 4, .03, 0, 0, '#fff6cf', '#ffc04a', 1, .0, face=fc, long=(.34, .52)), 'fx_charge')
for r, c, a in ((.12, '#ff9a2a', .6), (.08, '#fff3c0', 1)):
    fx_add(ball(r, 12, 7).move(*(MO + (0, -.12, 0))), 'fx_charge', c, a)
for i in range(16):
    a, r = i * 2.4, ry.uniform(.5, 1.05)
    e1 = MO + A([r * math.cos(a), -ry.uniform(.25, .9), r * math.sin(a)])
    e0 = MO + (e1 - MO) * .32
    g = tube([e0, (e0 + e1) / 2 + ry.uniform(-.06, .06, 3), e1], [.013, .008, 0], sides=4, res=2, cap='none', sharp=180)
    t = np.linalg.norm(g.v - MO, axis=1) / np.linalg.norm(e1 - MO)
    g.col[:, :3], g.col[:, 3] = mix(HOT, '#ff5a14', t), 1 - t * .8
    fx_add(g, 'fx_suck')
    if i % 2:
        fx_add(ember(e1, .018, HOT), 'fx_suck')
for i in (1, 2, 3):                                        # shock rings that run down the jet
    g = ring(.30, .05, 28, section=[(-.05, 0), (.0, .035), (.09, 0), (.0, -.035)]).rot(90).move(*MO)
    d = np.hypot(g.v[:, 0] - MO[0], g.v[:, 2] - MO[2])
    g.col[:, :3], g.col[:, 3] = mix('#fff0a8', '#ff6a18', smoothstep(d, .26, .37)), np.interp(d, [.25, .30, .39], [.5, .95, .1])
    fx_add(g, f'fx_ring{i}')
    for k in range(2):
        a = i * 2.2 + k * 2.6
        sd_ = A([math.cos(a), .4 * math.sin(a), 0])
        fx_add(wisp(MO + (.04 * math.cos(a), -.10, .02), sd_ * .35 + (0, -.25, 1), sd_, .55 + .12 * k, .055), f'fx_puff{i}')
HC = HEART + A([0, -.17, 0])                               # the heart flares: a long glint in a soft disc
fx_add(star(HC, 14, .20, .30, 41, '#ffb03a', '#ff5a14', .75, .0), 'fx_heart')
fx_add(star(HC + (0, -.01, 0), 4, .055, 0, 0, '#fff6cf', '#ffb84a', 1, .0, long=(.28, .50)), 'fx_heart')
# Scorched ground under the end of the jet.
SC = A([0, -5.6, .025])
for r, w, c, a, k in ((1.5, .85, '#c81e08', .45, 40), (1.05, .6, '#ff6a18', .7, 32), (.55, .32, '#ffe89a', .95, 24)):
    an = np.linspace(0, 2 * np.pi, k, endpoint=False)
    q = 1 + .16 * np.sin(an * 7 + r) + ry.uniform(-.08, .08, k)
    v = [SC] + [SC + (w * x * math.cos(b), r * x * math.sin(b), 0) for b, x in zip(an, q)]
    g = Geo(v, [(0, 1 + j, 1 + (j + 1) % k) for j in range(k)], sharp=180)
    g.paint(c)
    g.col[:, 3] = [a] + [a * .15] * k
    fx_add(g.move(0, 0, .004 * (1.6 - r)), 'fx_scorch')
for i in range(12):                                        # fire that licks up from it
    a = i * 2.4
    r = .25 + .07 * i
    fx_add(flame(SC + (r * .55 * math.cos(a), r * math.sin(a), 0), (math.cos(a) * .3, math.sin(a) * .3, 1), .28 + .62 * ry.rand(), .06 + .05 * ry.rand(), (-math.sin(a) * .8, math.cos(a) * .8, 0), HOT, '#e8330c', .95, .15), 'fx_scorch')
# The throat glows when he breathes in: soft sheets of light over the neck bands, one for each bone, so that the fire can climb.
fs = [np.linalg.norm(FRONT - NECK[k], axis=1).argmin() for k in range(6)]
for k in range(1, 6):
    s1, s0 = fl[fs[k]], fl[fs[k - 1]] if k > 1 else fl[-1]
    s1 = min(s1, s0 - .12)
    fxbone(f'fx_thr{k}', NECK[k - 1], f'neck{k}')
    v, col = [], []
    for a_ in np.linspace(0, 1, 9):
        p, t, d = front(s0 + (s1 - s0) * (a_ * 1.24 - .12))
        sd_ = np.cross(t, d)
        for b_ in np.linspace(-1, 1, 11):
            f = math.radians(74) * b_
            dd = d * math.cos(f) + sd_ * math.sin(f)
            q, _ = out_from(p, dd)
            v.append(q + dd * (.078 - .03 * abs(b_)))
            c_ = math.cos(b_ * math.pi / 2) ** .8 * math.sin(math.pi * a_) ** .5
            col.append((*mix('#ff3c0c', '#ffc038', c_ ** 1.5), .94 * c_))
    g = Geo(v, [(i * 11 + j, i * 11 + j + 1, i * 11 + j + 12, i * 11 + j + 11) for i in range(8) for j in range(10)], sharp=180)
    g.col[:] = A(col)
    fx_add(g, f'fx_thr{k}')

# Defence: a wall of slag. Seven glowing cores; black plates lie on them with gaps, so the fire stays in the cracks; a melt of
# see-through sheets covers each one while it is hot and sinks into it as it cools.
WC, WR_, WN = A([0, -.25, 0]), 2.05, 7
SLAG, WB = [], A([0, -2.3, 1.1])
rw = np.random.RandomState(5)
for i in range(WN):
    a = math.radians(-66 + 22 * i)
    rd, sd_ = A([math.sin(a), -math.cos(a), 0]), A([math.cos(a), math.sin(a), 0])
    o, h = WC + rd * (WR_ + (.0, .10, -.06, .06, -.05, .10, .0)[i]), (1.18, 1.78, 1.50, 2.25, 1.72, 2.0, 1.25)[i]
    SLAG.append((o, rd))
    lean = sd_ * (.10, .16, -.14, .05, .18, -.12, -.10)[i]
    pts = [o, o + (0, 0, h * .3) + rd * .10, o + (0, 0, h * .62) + rd * .05 + lean * .6, o + (0, 0, h * .88) - rd * .06 + lean, o + (0, 0, h) - rd * .10 + lean * 1.2]
    rad = [.46, .43, .36, .25, .12]
    core = tube(pts, rad, sides=12, res=3, sharp=180, up=rd)
    core.v[:, 2] = np.maximum(core.v[:, 2], 0)
    core.paint('#ff6a18').tint(HOT, 1 - smoothstep(core.v[:, 2], 0, h * .35)).tint(LAVA, smoothstep(core.v[:, 2], h * .4, h))
    fxbone(f'fx_slag{i}', o, 'root')
    fxbone(f'fx_melt{i}', o, 'root')
    ct, axis_ = tree(core), spline(pts, 8)
    m.add(core.use(GLOW), f'fx_slag{i}')
    wb = Batch('stone', 180, ('cracked', .55, 1))
    for q in range(16):                                     # plates in a spiral, as scales on a cone: no rows, narrow cracks
        z = .09 + .85 * q / 15
        k = int(z * (len(axis_) - 1))
        f = 2.399963 * q + i
        d = rd * math.cos(f) + sd_ * math.sin(f)
        w, hh = np.interp(z, [0, .5, 1], [.74, .62, .40]) * rw.uniform(.9, 1.08), np.interp(z, [0, .5, 1], [.66, .62, .44]) * rw.uniform(.9, 1.1)
        an = np.linspace(0, 2 * np.pi, 11, endpoint=False) + rw.uniform(0, .5)
        rr = 1 + rw.uniform(-.13, .08, 11)
        ol = np.stack([np.sign(np.cos(an)) * abs(np.cos(an)) ** .75 * rr * w / 2, np.sign(np.sin(an)) * abs(np.sin(an)) ** .75 * rr * hh / 2], 1)
        armour(axis_[k], d, (0, 0, 1) + sd_ * rw.uniform(-.25, .25), 0, 0, thick=.05, bulge=.045, tilt=.02 + .03 * rw.rand(), base='#171114', hi='#4a3a3e', trim=None, on=ct, to=(wb, None), outline=ol,
               prof=[(1, .8, -.3), (.92, -.40, .10), (.45, -.45, .85), (0, -.45, 1)])
    for g in wb.gs:
        g.v[:, 2] = np.maximum(g.v[:, 2], 0)
    wb.put(ball((.16, .15, .11), 12, 7).move(*pts[-1]).paint('#2a2024'))
    wb.done(f'fx_slag{i}')
    sec, rl = lobed(5, .16, 20)
    g = forge.tube([q + (0, 0, .03 * j) for j, q in enumerate(pts)], [x * 1.34 for x in rad[:4]] + [.02], section=sec, res=3, twist=40 * (1 if i % 2 else -1), cap='none', up=rd, sharp=180)
    t = np.clip(g.v[:, 2] / h, 0, 1)
    rr = np.concatenate([np.tile(rl, len(g.v) // 20), [1] * (len(g.v) % 20)])
    g.paint('#fff2b0').tint('#ff9a24', smoothstep(t, 0, .5)).tint('#d8280c', smoothstep(t, .5, 1) * .8 + .2 * smoothstep(rr, rl.min(), rl.max()))
    g.col[:, 3] = np.interp(t, [0, .75, 1], [.95, .90, .45])
    fx_add(g, f'fx_melt{i}')
    for q in range(4):                                      # it spits a little fire
        f = 1.57 * q + i
        dd = rd * math.cos(f) + sd_ * math.sin(f)
        fx_add(flame(axis_[int((.45 + .14 * q) * (len(axis_) - 1))] + dd * .30, dd * .55 + (0, 0, 1), .42, .07, dd * .3 + (0, 0, .5), HOT, '#e8330c', .95, .05), f'fx_melt{i}')


def shard_(c, r, seed):
    """A broken piece of slag: flat, round-edged, black, still hot on its inner side."""
    q = np.random.RandomState(seed)
    kk = 11
    an = np.linspace(0, 2 * np.pi, kk, endpoint=False)
    ol = np.stack([np.cos(an), .72 * np.sin(an)], 1) * (r * (1 + q.uniform(-.22, .14, kk)))[:, None]
    up_, dn = (slab(ol, .3 * r, .12 * r, [(1, 0, 0), (.90, -.5, .1), (.55, -.6, .6), (0, -.6, 1)]) for _ in range(2))
    dn.v[:, 1] *= -1
    dn.f = [x[::-1] for x in dn.f]
    up_.paint('#241a1e').tint('#57454a', 1 - up_.t)
    dn.paint('#241a1e').tint('#ff8a2a', 1 - smoothstep(dn.t, .45, .9))
    g = Geo(np.vstack([up_.v, dn.v]), up_.f + [tuple(x + len(up_.v) for x in f) for f in dn.f], np.vstack([up_.col, dn.col]), 'stone', 180)
    return g.rot(*q.uniform(0, 360, 3)).move(*c).surface('cracked', .5, 1)


CHUNK = []
for j in range(9):
    a = math.radians(-64 + 16 * j)
    rd = A([math.sin(a), -math.cos(a), 0])
    o = WC + rd * WR_ + (0, 0, (.7, 1.35, .95)[j % 3])
    fxbone(f'fx_chunk{j}', o, 'root')
    CHUNK.append((o, rd))
    for k in range(3):
        m.add(shard_(o + rw.uniform(-.22, .22, 3), (.20, .14, .10)[k], 40 + 3 * j + k), f'fx_chunk{j}')

# Entrance: the ground splits. A ragged hole of molten light with cracks that run out of it, broken floor at its edge, light that stands in it.
RC_ = A([0, -.10, .03])
fxbone('fx_rift', RC_, 'root')
fxbone('fx_rise', RC_, 'root')
k = 28
an = np.linspace(0, 2 * np.pi, k, endpoint=False)
jag = 1 + rw.uniform(-.10, .10, k) + .10 * np.sin(an * 5 + 1)
v, col = [RC_ + (0, 0, .0)], [(*rgb('#fff6cf'), 1)]
for q, c, al in ((.55, '#ffd04a', 1), (.86, '#ff7a1c', .98), (1.0, '#a81a08', .95), (1.10, '#3a0a08', .0)):
    v += [RC_ + (1.25 * q * x * math.cos(b), 1.05 * q * x * math.sin(b), 0) for b, x in zip(an, jag)]
    col += [(*rgb(c), al)] * k
f = [(0, 1 + j, 1 + (j + 1) % k) for j in range(k)] + [(1 + r_ * k + j, 1 + (r_ + 1) * k + j, 1 + (r_ + 1) * k + (j + 1) % k, 1 + r_ * k + (j + 1) % k) for r_ in range(3) for j in range(k)]
g = Geo(v, f, sharp=180)
g.col[:] = A(col)
fx_add(g, 'fx_rift')
for i in range(9):                                          # cracks
    a = 2 * math.pi * (i + rw.uniform(-.2, .2)) / 9
    d, sd_ = A([math.cos(a), math.sin(a), 0]), A([-math.sin(a), math.cos(a), 0])
    ln, n = rw.uniform(1.0, 1.7), 8
    mid = [RC_ + d * (.95 + ln * j / (n - 1)) + sd_ * rw.uniform(-.09, .09) * (j > 0) + (0, 0, .004) for j in range(n)]
    v, col = [], []
    for j, p in enumerate(mid):
        w = .11 * (1 - j / (n - 1)) ** .8 + .004
        for x, c, al in ((-2.0, '#3a0a08', 0), (-1, '#e8400c', .95), (0, '#ffe48a', 1), (1, '#e8400c', .95), (2.0, '#3a0a08', 0)):
            v.append(p + sd_ * w * x)
            col.append((*rgb(c), al))
    g = Geo(v, [(j * 5 + q, j * 5 + q + 1, j * 5 + q + 6, j * 5 + q + 5) for j in range(n - 1) for q in range(4)], sharp=180)
    g.col[:] = A(col)
    fx_add(g, 'fx_rift')
for i in range(11):                                         # sheets of light that lean out of the hole
    a = 2 * math.pi * i / 11
    d, sd_ = A([math.cos(a), .85 * math.sin(a), 0]), A([-math.sin(a), math.cos(a), 0])
    h, w = rw.uniform(1.3, 2.5), rw.uniform(.26, .44)
    v, col = [], []
    for z in np.linspace(0, 1, 6):
        for x in (-1, -.4, .4, 1):
            v.append(RC_ + d * (1.02 + .30 * z) + sd_ * w * x * (1 - .35 * z) + (0, 0, h * z))
            col.append((*mix('#ffb03a', '#ff4a10', min(1, z * 1.6)), .72 * (1 - z) ** 1.2 * (abs(x) < .5)))
    g = Geo(v, [(j * 4 + q, j * 4 + q + 1, j * 4 + q + 5, j * 4 + q + 4) for j in range(5) for q in range(3)], sharp=180)
    g.col[:] = A(col)
    fx_add(g, 'fx_rise')
RIM = []
for j in range(10):
    a = 2 * math.pi * (j + .3 + (-.22, .20, -.05, .24, -.18, .10, .22, -.24, .05, -.12)[j]) / 10
    d = A([math.cos(a), .85 * math.sin(a), 0])
    big = (1.25, .70, 1.0, .62, 1.3, .85, .6, 1.15, .75, 1.05)[j]
    o = RC_ + d * (1.38 + .16 * big)
    fxbone(f'fx_floe{j}', o, 'root')
    RIM.append(d)
    kk = 12
    an = np.linspace(0, 2 * np.pi, kk, endpoint=False)
    ol = big * np.stack([np.sign(np.cos(an)) * abs(np.cos(an)) ** .6 * .40, np.sign(np.sin(an)) * abs(np.sin(an)) ** .6 * .29], 1) * (1 + rw.uniform(-.14, .10, kk))[:, None]
    parts = []
    for sg in (1, -1):
        q = slab(ol, .12, .015, [(1, 0, 0), (.94, -.5, .1), (.5, -.5, .8), (0, -.5, 1)])
        if sg < 0:
            q.v[:, 1] *= -1
            q.f = [x[::-1] for x in q.f]
        parts.append(q.paint('#4a4048' if sg > 0 else '#ff7a22').tint('#2a2228', smoothstep(q.t, .7, 1)))
    g = Geo(np.vstack([q.v for q in parts]), parts[0].f + [tuple(x + len(parts[0].v) for x in f) for f in parts[1].f], np.vstack([q.col for q in parts]), 'stone', 180)
    m.add(g.surface('cracked', .6, 1).aim(o + (0, 0, .10), unit(d * .82 + (0, 0, (.12, .62, .34, .75, .18, .45, .8, .25, .5, .3)[j])), (0, 0, 1)), f'fx_floe{j}')
g = ring(1.75, .05, 56, section=[(-.12, 0), (0, .02), (.12, 0)]).move(0, -.30, .03)
d = np.hypot(g.v[:, 0], g.v[:, 1] + .30)
g.col[:, :3], g.col[:, 3] = mix(HOT, '#ff4a10', smoothstep(d, 1.6, 1.87)), np.interp(d, [1.63, 1.75, 1.87], [.9, .9, .2])
fx_add(g, 'fx_halo')
for i in range(24):
    a = i * 2 * math.pi / 24 + ry.uniform(-.06, .06)
    rd = A([math.cos(a), math.sin(a), 0])
    fx_add(flame(rd * 1.75 + (0, -.30, .02), rd * .25 + (0, 0, 1), ry.uniform(.22, .72), ry.uniform(.05, .10), rd * .15 + (-rd[1] * .9, rd[0] * .9, 0), HOT, '#e8330c', .95, .15), 'fx_halo')
BU = A([0, -1.15, 1.55])
for sd_, r0, r1, c0, c1, al, dy in ((54, .30, 1.05, '#ff5a14', '#e8330c', .8, 0), (55, .20, .72, '#ffc03a', '#ff8a1c', .9, .04)):   # tilted up, for the camera above
    fx_add(star(BU + (0, -dy, dy), 11, r0, r1, sd_, c0, c1, al, .6, face=(0, -.45, .9)), 'fx_burst')
for sd_, r0, r1, c0, c1, al, dy in ((51, .42, 1.25, '#ff5a14', '#e8330c', .9, 0), (52, .32, .92, '#ffc03a', '#ff8a1c', .95, .04), (53, .20, .56, '#ffffff', '#fff0b0', 1, .08)):
    fx_add(star(BU + (0, -dy, 0), 13, r0, r1, sd_, c0, c1, al, .7), 'fx_burst')
for i in range(18):
    a = i * 2.4
    rd = A([math.cos(a), 0, math.sin(a)])
    fx_add(ember(BU + rd * ry.uniform(.7, 1.35) + (0, -.6 * ry.rand(), 0), ry.uniform(.02, .045), HOT if i % 3 else '#ffffff'), 'fx_burst')
for n, c, R_, h, k in (('fx_ash1', (0, -.3, .3), 1.5, 1.8, 26), ('fx_ash2', (0, .1, 1.2), 1.1, 1.6, 26)):   # drifting embers and ash
    for i in range(k):
        a, r = i * 2.4, R_ * (.35 + .65 * ry.rand())
        fx_add(ember(A(c) + (r * math.cos(a), r * .8 * math.sin(a), ry.uniform(0, h)), ry.uniform(.010, .024), (HOT, EMBER, '#4a2a2a')[i % 3], .95), n)

# ---------------------------------------------------------------- posing tools
_norm = forge._norm
Qd = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
deg = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
STANCE = {}


def solve(keys, aims=None, rest=False):
    """Turn world directions into keys. aims: {bone: direction, or Quaternion for a full world rotation}, solved from the
    root out, with whatever `keys` does to the bones before them. Returns (keys, world rotations, joint positions)."""
    out, Wq, Pq = _norm(keys), {}, {}
    aims = aims or {}
    for b, (h, t, par) in m.bones.items():
        st = {} if rest else STANCE.get(b, {})
        ks = Qd(st.get('rot', (0, 0, 0)))
        wp = Wq[par] if par else Quaternion()
        if b in aims:
            a = aims[b]
            if isinstance(a, Quaternion):
                wb = a
            else:
                wb = (wp @ Vector(unit(t - h))).rotation_difference(Vector(unit(a))) @ wp
            k = wp.inverted() @ wb
            out.setdefault(b, {})['rot'] = deg(k @ ks.inverted())
        else:
            k = Qd(out.get(b, {}).get('rot', (0, 0, 0))) @ ks
        Wq[b] = wp @ k
        lo = Vector(out.get(b, {}).get('loc', (0, 0, 0))) + Vector(st.get('loc', (0, 0, 0)))
        h0 = m.bones[par][0] if par else A([0, 0, 0])
        Pq[b] = (Pq[par] if par else Vector((0, 0, 0))) + wp @ (Vector(h - h0) + lo)
    return out, Wq, Pq


def step(hips, side, off, yaw):
    """Leg directions that put a foot flat on the ground at its rest place + off, turned by yaw."""
    _, w, p = solve(hips, rest=True)
    s = 1 if side == '.L' else -1
    X = A([s, 1, 1])
    H = w['hips'] @ Vector(HIP * X - m.bones['hips'][0]) + p['hips']
    Tt = Vector(HOCK * X + A(off, float))
    a, b = np.linalg.norm(KNEE - HIP), np.linalg.norm(HOCK - KNEE)
    d = Tt - H
    D_ = min(d.length, (a + b) * .998)
    u = d.normalized()
    pole = Vector((.35 * s, -1, .1))
    pole = (pole - u * pole.dot(u)).normalized()
    x = (a * a + D_ * D_ - b * b) / (2 * D_)
    K = H + u * x + pole * math.sqrt(max(a * a - x * x, 0))
    return {'leg1' + side: tuple(K - H), 'leg2' + side: tuple(Tt - K), 'foot' + side: Quaternion((0, 0, 1), math.radians(yaw))}


def mir(d):
    """The same directions for the right side."""
    return {k[:-2] + '.R': (-v[0], v[1], v[2]) for k, v in d.items()}


def pitch(x, y=0, z=0):
    return Qd((x, y, z))


NK = ['neck1', 'neck2', 'neck3', 'neck4', 'neck5']

# ---------------------------------------------------------------- stance
base = {'hips': dict(rot=(9, 0, 7), loc=(0, .06, -.12)), 'spine': (-3, 0, -4), 'chest': (-8, 2, -8)}
aims = {**step(base, '.L', (.07, -.26, 0), 14), **step(base, '.R', (-.05, .20, 0), -20),
        'neck1': (-.02, .55, .85), 'neck2': (.0, .22, .97), 'neck3': (.03, -.22, .97), 'neck4': (.03, -.74, .67), 'neck5': (.0, -.98, .18),
        'head': pitch(3, 0, 3), 'jaw': pitch(13, 0, 3),
        'arm1.L': (.80, -.10, -.60), 'arm2.L': (.02, -.93, -.10), 'hand.L': (-.12, -.86, -.50),
        'arm1.R': (-.86, -.08, -.36), 'arm2.R': (.10, -.82, .48), 'hand.R': (.10, -.95, -.10)}
st, _, _ = solve(base, aims, rest=True)
for k, z in enumerate((4, 7, 9, 11, 12, 13, 13, 12)):
    st[tail[k]] = dict(rot=((-3, -2, 0, 0, -2, -4, -5, -6)[k], 0, z))
st.update(_norm({**both('wing1', 0, -8, -8), **both('wing2', 4, -3, -6), **both('f11', 0, -3, -4), **both('f31', 0, 2, -3), **both('f41', 0, 4, -4),
                 **both('claw1', -8), **both('claw3', -6)}))
m.stance(st)
STANCE = _norm(st)
for sd in ('.L', '.R'):
    m.ik('foot' + sd, ('leg1' + sd, 'leg2' + sd, 'foot' + sd))
_, W0, P0 = solve({})
WS = lambda b, q: Qd(q) @ W0[b]                             # the stance's world rotation, turned further


def rel(b, x=0, y=0, z=0):
    """World direction of a bone in the stance, turned by the given degrees."""
    h, t, _ = m.bones[b]
    return tuple(Qd((x, y, z)) @ (W0[b] @ Vector(unit(t - h))))


# ---------------------------------------------------------------- idle: heavy breathing
sway = [dict(bones=tail, axis='z', amp=9, cycles=1, lag=.11), dict(bones=tail, axis='x', amp=3, cycles=2, lag=.13)]
m.clip('idle', 90, {
    40: {'hips': dict(rot=(-1, 0, 0), loc=(0, .01, .015)), 'chest': (-5, 0, 0), 'breast': dict(scale=(1.09, 1.08, 1.09)), 'neck1': (-3, 0, 0), 'neck2': (-2, 0, 0),
         'neck4': (3, 0, 0), 'head': (4, 0, -3), 'jaw': (-5, 0, 0), **both('wing1', 0, -9, 5), **both('wing2', 0, -6, 4), **both('f11', 0, -7, 3), **both('f21', 0, -3, 2),
         **both('f41', 0, 5, 0), **both('spur', 0, 4, 0), **both('arm1', 2, -4, 0), **both('arm2', -5, 0, 0)},
    52: {'chest': (-5, 0, 0), 'breast': dict(scale=(1.10, 1.09, 1.10)), 'jaw': (-5, 0, 0)},
    72: {'hips': dict(rot=(1, 0, 0), loc=(0, 0, -.03)), 'chest': (3, 0, 0), 'breast': dict(scale=.98), 'neck1': (2, 0, 0), 'neck3': (2, 0, 0), 'head': (-1, 0, 2),
         'jaw': (6, 0, 0), 'tongue': (-6, 0, 0), **both('wing1', 0, 5, -5), **both('wing2', 0, 3, -5), **both('f11', 0, 4, -4), **both('f21', 0, 2, -3), **both('arm1', -2, 3, 0),
         **both('arm2', 4, 0, 0)},
}, wave=sway, fx=[dict(bone='fx_ash2', start=6, peak=30, hold=55, end=84), dict(bone='fx_puff1', start=58, peak=68, end=82, scale=.7)], loop=True)


IDLE0 = {b: (3 * math.sin(-2 * math.pi * .13 * i), 0, 9 * math.sin(-2 * math.pi * .11 * i)) for i, b in enumerate(tail)}    # the tail as idle begins: every clip ends so


def throat(keys, on, off, big=1.0):
    """The fire climbs the throat from the breast to the jaw between two frames, then goes out."""
    for i in range(1, 6):
        a = on + (i - 1) * 2
        fxk(keys, f'fx_thr{i}', [(a, .75), (a + 3, 1.0 * big), (off - 2, 1.02 * big), (off + 1, .80)])


def fxk(keys, bone, seq):
    """Effect track: [(frame, scale or (across, along, across), loc, rot)], hidden before the first and after the last entry."""
    for f, sc, *more in seq:
        k = dict(scale=(sc, sc, sc) if np.isscalar(sc) else sc)
        if more:
            k['loc'] = more[0]
        if len(more) > 1:
            k['rot'] = more[1]
        keys.setdefault(f, {})[bone] = k
    for f, e in ((seq[0][0] - 1, seq[0]), (seq[-1][0] + 1, seq[-1])):
        keys.setdefault(f, {})[bone] = dict(scale=HIDDEN, **({'loc': e[2]} if len(e) > 2 else {}), **({'rot': e[3]} if len(e) > 3 else {}))


HIDDEN = forge.HIDDEN


def pose(base, aims, **more):
    k, w, p = solve(base, aims)
    k.update(_norm(more))
    return k, w, p


def sides(d):
    """Directions given for the left; the right side gets the mirror image."""
    return {**d, **mir(d)}


# ---------------------------------------------------------------- attack: inhale, hold, blast, recoil, smoke
WIDE = sides({'wing1.L': (.62, .38, .68), 'wing2.L': (.46, .02, .88), 'f11.L': (.74, .10, .66), 'f12.L': (.94, .20, .26), 'f13.L': (.92, .30, -.25),
              'f21.L': (.84, .20, .28), 'f22.L': (.86, .28, -.32), 'f23.L': (.62, .38, -.70), 'f31.L': (.66, .26, -.40), 'f32.L': (.52, .32, -.80), 'f33.L': (.28, .40, -.88),
              'f41.L': (.34, .28, -.88), 'f42.L': (.18, .30, -.94), 'f43.L': (.0, .40, -.92), 'spur.L': (.12, .5, -.86)})
SWEPT = sides({'wing1.L': (.66, .66, .36), 'wing2.L': (.50, .34, .80), 'f11.L': (.80, .46, .38), 'f12.L': (.86, .50, .04), 'f13.L': (.76, .52, -.40),
               'f21.L': (.76, .58, .02), 'f22.L': (.70, .60, -.42), 'f23.L': (.48, .56, -.70), 'f31.L': (.56, .56, -.56), 'f32.L': (.42, .54, -.76), 'f33.L': (.22, .52, -.84),
               'f41.L': (.28, .52, -.84), 'f42.L': (.12, .50, -.88), 'f43.L': (.0, .50, -.88), 'spur.L': (.10, .62, -.80)})
half = lambda a, b, t: {k: tuple(A(a[k]) * (1 - t) + A(b[k]) * t) for k in a}
flat = lambda b: rel(b)

k8, _, _ = pose({'hips': dict(rot=(5, 0, 0), loc=(0, .03, -.09)), 'spine': (3, 0, 0), 'chest': (6, 0, 0), 'breast': dict(scale=.96)},
                {'neck1': (0, .10, 1), 'neck2': (0, -.25, .95), 'neck3': (0, -.55, .8), 'neck4': (0, -.85, .5), 'neck5': (0, -1, .1), 'head': pitch(14), 'jaw': pitch(16)},
                **both('wing1', 0, 10, -10), **both('wing2', 0, 4, -10), **both('arm1', -8, 6, 0), **both('arm2', 8, 0, 0))
RB = sides({'arm1.L': (.80, .42, -.42), 'arm2.L': (.42, -.72, .50), 'hand.L': (.12, -.92, .30)})
rear = {'neck1': (0, .84, .56), 'neck2': (0, .66, .75), 'neck3': (0, .08, 1), 'neck4': (0, -.74, .68), 'neck5': (0, -1, .02), 'head': pitch(-2), 'jaw': pitch(24)}
k20, _, _ = pose({'hips': dict(rot=(-20, 0, -7), loc=(0, .13, .05)), 'tail1': (15, 0, 0), 'tail2': (8, 0, 0), 'tail4': (3, 0, 0), 'spine': (-7, 0, 2), 'chest': (-12, 0, 5), 'breast': dict(scale=(1.08, 1.14, 1.10))}, {**rear, **WIDE, **RB})
def hold(j=0, big=1.32):
    """Breath held to bursting; j shakes it."""
    return pose({'hips': dict(rot=(-24, 0, -7), loc=(0, .17, .06)), 'tail1': (19, 0, 0), 'tail2': (10, 0, 0), 'tail4': (4, 0, 0), 'spine': (-8, 0, 2), 'chest': (-14 + 1.6 * j, 1.2 * j, 5),
                 'breast': dict(scale=(1 + .4 * (big - 1), big * .90, 1 + .5 * (big - 1)))},
                {**rear, 'neck3': (.03 * j, .20, 1), 'neck4': (0, -.62, .78), 'head': pitch(6 + 2 * j, 2 * j), 'jaw': pitch(18 + 4 * j), **WIDE, **RB})[0]


k28 = hold()
hipsB = {'hips': dict(rot=(13, 0, -4), loc=(0, -.24, -.12)), 'tail1': (-6, 0, 0), 'tail2': (-2, 0, 0), 'tail4': (4, 0, 0), 'spine': (6, 0, 0), 'chest': (5, 0, 5), 'breast': dict(scale=.94)}
thrust = {'neck1': (0, -.30, .95), 'neck2': (0, -.62, .78), 'neck3': (0, -.88, .48), 'neck4': (0, -.97, .24), 'neck5': (0, -1, .04)}
AB = sides({'arm1.L': (.80, .50, -.34), 'arm2.L': (.62, -.30, -.72), 'hand.L': (.40, -.80, -.45)})
AIMP = Vector((0, -7.0, 1.5))
th = 10.0
for _ in range(6):                                          # turn the head until the jet points at the rival
    kB, wB, pB = pose(hipsB, {**thrust, 'head': pitch(th), 'jaw': pitch(th + 36), 'tongue': pitch(th + 30), **SWEPT, **AB})
    mo = pB['head'] + wB['head'] @ Vector(MO - HEAD)
    th = math.degrees(math.atan2(mo.z - AIMP.z, mo.y - AIMP.y))
LB = (AIMP - mo).length / BEAM
jd = A(AIMP - mo) / (AIMP - mo).length
n0 = len(m.parts)
for i in range(7):
    t, a = .18 + .125 * i, i * 2.4
    r = np.interp(t, [0, 1], [.22, .56])
    rd = A([math.cos(a), 0, .35 + math.sin(a)])
    c = A(mo) + jd * t * LB * BEAM + rd * r
    fx_add(wisp(c, jd * .9 + rd * .7, rd - jd * .5, .55 + .65 * t, .04 + .06 * t), 'fx_smoke')
n1 = next(i for i, g in enumerate(m.parts) if g.mat == 'fx')    # drawn first, so that the fire burns over the smoke
m.parts[n1:] = m.parts[n0:] + m.parts[n1:n0]
print('mouth at the blast', [round(x, 2) for x in mo], 'pitch', round(th, 1), 'jet', round(LB * BEAM, 2))
k40, _, _ = pose({**hipsB, 'hips': dict(rot=(11, 0, -4), loc=(0, -.19, -.13))}, {**thrust, 'neck2': (0, -.55, .83), 'head': pitch(th), 'jaw': pitch(th + 39), 'tongue': pitch(th + 33), **half(SWEPT, WIDE, .25), **AB})
k46, _, _ = pose({**hipsB, 'hips': dict(rot=(9, 0, -4), loc=(0, -.14, -.12))}, {**thrust, 'neck1': (0, -.15, .98), 'neck2': (0, -.50, .86), 'head': pitch(th - 1), 'jaw': pitch(th + 36), 'tongue': pitch(th + 28), **half(SWEPT, WIDE, .4), **AB})
k53, _, _ = pose({'hips': dict(rot=(-9, 0, 0), loc=(0, .07, -.06)), 'tail1': (9, 0, 0), 'tail2': (3, 0, 0), 'tail4': (0, 0, 0), 'spine': (-3, 0, 0), 'chest': (-7, 0, 0), 'breast': dict(scale=1.03)},
                 {'neck1': (0, .45, .9), 'neck2': (0, .35, .95), 'neck3': (0, -.05, 1), 'neck4': (0, -.55, .82), 'neck5': (0, -.90, .45), 'head': pitch(-24), 'jaw': pitch(-6), 'tongue': pitch(-4),
                  **half(WIDE, {b: rel(b, 0, 0, 0) for b in WIDE}, .5)}, **both('arm1', -14, -8, 0), **both('arm2', -10, 0, 0))
k62, _, _ = pose({'hips': dict(rot=(3, 0, 0), loc=(0, .01, -.05)), 'spine': (1, 0, 0), 'chest': (4, 0, 0), 'breast': dict(scale=.98)},
                 {'neck1': (0, .30, .95), 'neck2': (0, -.02, 1), 'neck3': (0, -.40, .92), 'neck4': (0, -.80, .6), 'neck5': (0, -.99, .1), 'head': pitch(11), 'jaw': pitch(27), 'tongue': pitch(24)},
                 **both('wing1', 0, 8, -6), **both('wing2', 0, 3, -6), **both('arm1', 3, 2, 0), **both('arm2', 4, 0, 0))
K = {8: k8, 20: k20, 22: hold(-1, 1.26), 24: hold(1, 1.30), 26: hold(-1, 1.33), 28: k28, 33: kB, 40: k40, 47: k46, 53: k53, 62: k62}
fxk(K, 'fx_suck', [(9, 1.45), (13, 1.0, (0, 0, 0), (0, 50, 0)), (18, .22, (0, 0, 0), (0, 110, 0)), (20, 1.35, (0, 0, 0), (0, 150, 0)), (27, .2, (0, 0, 0), (0, 260, 0))])
fxk(K, 'fx_heart', [(12, .3), (20, .95), (22, .8), (25, 1.15), (28, 1.0), (31, 1.5), (34, .4)])
fxk(K, 'fx_charge', [(15, .2), (21, .7), (23, .6), (26, 1.0), (28, .9), (31, 1.25)])
fxk(K, 'fx_flare', [(32, .6), (34, 1.25), (36, .85, (0, 0, 0), (0, 15, 0)), (38, 1.05), (40, .8, (0, 0, 0), (0, 15, 0)), (43, 1.0), (46, .75, (0, 0, 0), (0, 15, 0)), (48, .4)])
fl_ = ((32, .45, .35), (34, 1.15, 1), (36, .92, 1), (38, 1.10, 1.02), (40, .94, 1), (42, 1.08, 1.02), (43, .95, 1), (45, 1.0, 1), (47, .22, 1.0))
fxk(K, 'fx_white', [(f, (w, l * LB, w)) for f, w, l in fl_])
fxk(K, 'fx_yellow', [(f, (w * .98, l * LB, w * .98), (0, 0, 0), (0, 40 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_orange', [(f + (1 if f > 34 else 0), (w * 1.0, l * LB * .99, w), (0, 0, 0), (0, -34 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_spiral', [(f, (w, l * LB, w), (0, 0, 0), (0, 62 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_smoke', [(33, (.6, .6, .6)), (37, (.95, .95, .95)), (46, (1.05, 1.0, 1.05), (0, 0, .08)), (48, (1.0, 1.0, 1.0), (0, 0, .15)), (52, (.35, .7, .35), (0, 0, .35))])
for i, f in ((1, 33), (2, 38), (3, 43)):
    fxk(K, f'fx_ring{i}', [(f, .45), (f + 3, 1.0, (0, -1.9, 0)), (f + 6, 1.7, (0, -4.2, 0))])
fxk(K, 'fx_scorch', [(32, .4), (34, .95), (37, 1.05), (40, .9), (43, 1.05), (46, .95), (52, .85), (60, (.6, .25, .6)), (66, (.4, .06, .4))])
fxk(K, 'fx_puff1', [(51, .4), (55, 1.2, (0, -.12, .16)), (61, 1.9, (.10, -.20, .62)), (65, .5, (.12, -.2, .9))])
fxk(K, 'fx_puff2', [(55, .4), (60, 1.2, (-.05, -.16, .22)), (66, 1.8, (-.12, -.2, .72)), (70, .5, (-.12, -.2, 1.0))])
fxk(K, 'fx_puff3', [(60, .4), (64, 1.0, (.03, -.12, .16)), (69, 1.5, (.08, -.18, .55)), (72, .5, (.1, -.2, .75))])
fxk(K, 'fx_ash1', [(31, .5, (0, -.2, -.3)), (40, 1.1, (0, 0, .1)), (55, 1.15, (0, .1, .55)), (68, .6, (0, .1, 1.0))])
whip = [dict(bones=tail, axis='z', amp=11, cycles=1.5, lag=.10), dict(bones=tail, axis='x', amp=5, cycles=2, lag=.12)]
throat(K, 13, 34)
K[75] = IDLE0
m.clip('attack', 75, K, wave=whip, hit=34,
       ik={'foot.L': {0: (0, 0, 0), 27: (0, 0, 0), 30: (0, -.14, .12), 33: (0, -.26, 0), 54: (0, -.26, 0), 59: (0, -.13, .09), 64: (0, 0, 0)}})

# ---------------------------------------------------------------- defend: he breathes the ground to slag, it rises, cools and stands
DEF = 72
MANTLE = {k: tuple(A(half(WIDE, SWEPT, .45)[k]) + (0, 0, .12 if k.startswith(('wing', 'f1')) else 0)) for k in WIDE}
LOW_ARMS = sides({'arm1.L': (.86, .10, -.50), 'arm2.L': (.35, -.80, -.48), 'hand.L': (.10, -.95, -.30)})
d6, _, _ = pose({'hips': dict(rot=(-16, 0, -5), loc=(0, .12, .04)), 'tail1': (12, 0, 0), 'tail2': (6, 0, 0), 'spine': (-6, 0, 2), 'chest': (-10, 0, 4), 'breast': dict(scale=(1.08, 1.14, 1.10))}, {**rear, **WIDE, **RB})
SPEW = {'neck1': (0, -.05, 1), 'neck2': (0, -.42, .91), 'neck3': (0, -.84, .54), 'neck4': (0, -.98, -.12), 'neck5': (0, -.84, -.54)}


def spew(x=0):
    """The head hangs far forward and pours fire on the ground; x swings it to the sides."""
    return pose({'hips': dict(rot=(9, 0, -4), loc=(0, .02, -.10)), 'tail1': (-5, 0, 0), 'spine': (4, 0, 0), 'chest': (4, 0, 3 + x * .3), 'breast': dict(scale=.95)},
                {**{k: (x * .008 * i, v[1], v[2]) for i, (k, v) in enumerate(SPEW.items())}, 'head': pitch(56, 0, x), 'jaw': pitch(92, 0, x), 'tongue': pitch(80, 0, x), **SWEPT, **AB})[0]


BEHIND = {'neck1': (0, .28, .96), 'neck2': (0, .04, 1), 'neck3': (0, -.48, .88), 'neck4': (0, -.88, .48), 'neck5': (0, -1, .02), 'head': pitch(10), 'jaw': pitch(20)}
low = {'hips': dict(rot=(4, 0, -7), loc=(0, .16, -.14)), 'spine': (4, 0, 4), 'chest': (5, 0, 6)}
stand_ = lambda j=0: pose({**low, 'hips': dict(rot=(4 - 3 * j, 0, -7), loc=(0, .16 + .16 * j, -.14 - .05 * j))},
                          {**{k: tuple(unit(v) + (0, .10 * j, 0)) if k.startswith(('f', 'wing', 'spur')) else v for k, v in MANTLE.items()}, **BEHIND, 'head': pitch(10 - 6 * j), 'jaw': pitch(20 + 16 * j), **LOW_ARMS})[0]
d55, _, _ = pose({'hips': dict(rot=(-8, 0, 0), loc=(0, .0, .02)), 'spine': (-3, 0, 0), 'chest': (-7, 0, 0), 'breast': dict(scale=1.1)},
                 {**WIDE, 'neck1': (0, .5, .86), 'neck2': (0, .25, .97), 'neck3': (0, -.3, .95), 'neck4': (0, -.8, .6), 'neck5': (0, -1, .1), 'head': pitch(-5), 'jaw': pitch(30), **RB})
K = {5: d6, 10: spew(-16), 14: spew(6), 18: spew(18), 23: stand_(), 26: stand_(), 29: stand_(1), 35: stand_(), 47: stand_(), 54: d55, DEF: IDLE0}
throat(K, 1, 11)
sp_ = [(9, .35, .30), (11, .80, .46), (13, .95, .45), (15, .85, .47), (17, .95, .45), (19, .55, .47), (20, .15, .30)]
fxk(K, 'fx_white', [(f, (w, l, w)) for f, w, l in sp_])
fxk(K, 'fx_yellow', [(f, (w, l, w), (0, 0, 0), (0, 40 * i, 0)) for i, (f, w, l) in enumerate(sp_)])
fxk(K, 'fx_orange', [(f, (w, l, w), (0, 0, 0), (0, -34 * i, 0)) for i, (f, w, l) in enumerate(sp_)])
for i in range(WN):
    a = 11 + i                                              # it rises where the fire has passed
    fxk(K, f'fx_slag{i}', [(a, (.6, .05, .6)), (a + 5, (1, 1.08, 1)), (a + 8, 1.0), (27, 1.0), (29, (1.03, .96, 1.03)), (33, 1.0), (49, 1.0), (51, (1.10, 1.04, 1.10)), (53, (1.25, .10, 1.25))])
    b = 24 + i
    fxk(K, f'fx_melt{i}', [(a - 1, (.6, .05, .6)), (a + 4, (1.08, 1.12, 1.08)), (a + 8, 1.0), (b, (.96, .98, .96)), (b + 5, (.72, .90, .72)), (b + 7, (.45, .6, .45))])
at_ = lambda p: tuple(WB - BU + p)
fxk(K, 'fx_burst', [(27, .3, at_((0, -.35, 0))), (29, .62, at_((0, -.35, 0))), (32, .2, at_((0, -.35, 0))), (33, HIDDEN, at_((0, 0, 0))), (50, .4, at_((0, 0, 0))), (52, 1.25, at_((0, 0, 0))), (56, .3, at_((0, 0, 0)))])
for j, (o, rd) in enumerate(CHUNK):
    v, w = rd * (1.5 + .35 * (j % 3)) + (0, 0, 1.5 + .4 * ((j * 2) % 3)), 90 + 40 * (j % 4)
    fly = lambda t: tuple(v * t - A([0, 0, 2.6]) * t * t)
    fxk(K, f'fx_chunk{j}', [(51, .7), (54, 1.1, fly(.28), (w * .3, w * .2, 0)), (59, 1.0, fly(.66), (w * .8, w * .5, 40)), (64, .35, fly(.98), (w * 1.2, w * .7, 70))])
fxk(K, 'fx_ash1', [(24, .5, (0, -1.6, -.2)), (32, 1.1, (0, -1.7, .2)), (44, 1.2, (0, -1.7, .7)), (52, 1.4, (0, -1.5, .9)), (62, .6, (0, -1.4, 1.5))])
m.clip('defend', DEF, K, wave=[dict(bones=tail, axis='z', amp=9, cycles=1.5, lag=.10)], guard=(17, 49))

# ---------------------------------------------------------------- summon: the ground splits, he climbs out of the light, spreads the wings and roars
SUM = 66
HIGH = sides({'wing1.L': (.62, .30, .76), 'wing2.L': (.52, -.06, .92), 'f11.L': (.76, .02, .72), 'f12.L': (.94, .10, .36), 'f13.L': (.95, .22, -.12),
              'f21.L': (.90, .12, .36), 'f22.L': (.92, .20, -.20), 'f23.L': (.70, .32, -.62), 'f31.L': (.78, .20, -.24), 'f32.L': (.62, .28, -.70), 'f33.L': (.36, .38, -.84),
              'f41.L': (.42, .24, -.84), 'f42.L': (.24, .28, -.92), 'f43.L': (.04, .38, -.92), 'spur.L': (.12, .5, -.86)})
TIGHT = sides({'wing1.L': (.22, .62, .60), 'wing2.L': (.10, .42, .90), **{f'f{a}{b}.L': (.10 + .05 * a, .55, -.80 - .05 * b) for a in (1, 2, 3, 4) for b in (1, 2, 3)}, 'spur.L': (.06, .5, -.86)})
HANG = {t: (.04 * k, .42 - .02 * k, -.90) for k, t in enumerate(tail)}      # the tail follows him out of the hole
LEGS_ = sides({'leg1.L': (.22, -.30, -.93), 'leg2.L': (.04, .42, -.90), 'foot.L': (.0, -.45, -.89)})


def climb(z, lean, arms, y=0, up=-20, wing=TIGHT, tail_=HANG, legs=LEGS_, jaw=16):
    return pose({'hips': dict(rot=(lean, 0, 0), loc=(0, y, z)), 'spine': (lean * .2, 0, 0), 'chest': (lean * .2, 0, 0)},
                {'neck1': (0, .02, 1), 'neck2': (0, -.12, 1), 'neck3': (0, -.40, .92), 'neck4': (0, -.72, .70), 'neck5': (0, -.95, .32), 'head': pitch(up), 'jaw': pitch(up + jaw), **wing, **sides(arms), **tail_, **legs})[0]


def roar(j=0, up=1.0):
    """Reared up, wings at their widest, the head thrown up and forward; j shakes it."""
    return pose({'hips': dict(rot=(-15 * up, 0, -5), loc=(0, .06, .05)), 'tail1': (12, 0, 0), 'tail2': (6, 0, 0), 'tail4': (3, 0, 0), 'spine': (-6, 0, 2), 'chest': (-10 + j, j, 4),
                 'breast': dict(scale=(1.05, 1.10, 1.07))},
                {'neck1': (0, .55, .84), 'neck2': (0, .22, .97), 'neck3': (.02 * j, -.32, .95), 'neck4': (0, -.70, .72), 'neck5': (0, -.92, .40), 'head': pitch(-22 + 1.5 * j, 2 * j), 'jaw': pitch(28 + 3 * j),
                 'tongue': pitch(8 + 4 * j), **HIGH, **RB})[0]


HALF = half(TIGHT, WIDE, .55)
K = {0: climb(-2.95, -4, {'arm1.L': (.45, -.45, .77), 'arm2.L': (.15, -.45, .88), 'hand.L': (.0, -.6, .8)}, up=-34),
     8: climb(-2.25, -4, {'arm1.L': (.62, -.35, .70), 'arm2.L': (.22, -.90, .20), 'hand.L': (.05, -.85, -.50)}, up=-30, jaw=26),
     11: climb(-2.20, 0, {'arm1.L': (.70, -.38, .60), 'arm2.L': (.18, -.95, -.10), 'hand.L': (.05, -.80, -.60)}, up=-22),
     18: climb(-1.30, 10, {'arm1.L': (.88, -.25, .05), 'arm2.L': (.05, -.42, -.90), 'hand.L': (.05, -.92, -.30)}, up=-8),
     25: climb(-.52, 20, {'arm1.L': (.84, -.25, -.45), 'arm2.L': (.02, -.30, -.95), 'hand.L': (.05, -.92, -.30)}, y=.05, up=6, wing=half(TIGHT, WIDE, .2), tail_={t: (.05 * k, .85, -.40 + .06 * k) for k, t in enumerate(tail)}),
     31: pose({'hips': dict(rot=(10, 0, -4), loc=(0, .02, -.20)), 'spine': (5, 0, 0), 'chest': (6, 0, 2)}, {**HALF, 'neck1': (0, .1, 1), 'neck2': (0, -.2, .98), 'neck3': (0, -.62, .78), 'neck4': (0, -.92, .38), 'neck5': (0, -1, .0),
          'head': pitch(18), 'jaw': pitch(28), **AB})[0],
     38: roar(), 42: roar(1), 46: roar(-1), 50: roar(1), 53: roar(0, .9), SUM: IDLE0}
fxk(K, 'fx_rift', [(1, (.10, 1, .30)), (5, (.55, 1, .75)), (10, (1.05, 1, 1.05)), (14, 1.0), (33, 1.0), (42, (.85, 1, .60)), (50, (.60, 1, .06))])
fxk(K, 'fx_rise', [(4, (.6, .2, .6)), (10, (1, 1.15, 1)), (16, (1, .85, 1)), (22, (1, 1.1, 1)), (30, (1.05, .8, 1.05)), (38, (1.1, .12, 1.1))])
for j, d in enumerate(RIM):
    a = 4 + (j * 3) % 5
    fxk(K, f'fx_floe{j}', [(a, .35, tuple(-d * .15)), (a + 5, 1.1, (0, 0, .06)), (a + 8, 1.0), (34 + j % 4, 1.0), (43 + j % 4, (.9, .12, .9), (0, 0, -.06))])
for j, (o, rd) in enumerate(CHUNK):                        # pieces of the floor fly up with him
    a = 2 * math.pi * j / 9
    d = A([math.cos(a), math.sin(a), 0])
    s0, v = RC_ + d * .8 - o, d * (1.3 + .3 * (j % 3)) + (0, 0, 2.6 + .5 * ((j * 2) % 3))
    fly = lambda t: tuple(s0 + v * t - A([0, 0, 3.0]) * t * t)
    f0, w = 7 + (j % 3) * 2, 100 + 45 * (j % 4)
    fxk(K, f'fx_chunk{j}', [(f0, .3, fly(0)), (f0 + 4, .85, fly(.3), (w * .4, w * .2, 0)), (f0 + 10, .8, fly(.66), (w, w * .6, 40)), (f0 + 15, .3, fly(.93), (w * 1.5, w * .8, 60))])
fxk(K, 'fx_halo', [(33, .55), (38, 1.15, (0, 0, 0), (0, 0, 20)), (44, 1.6, (0, 0, 0), (0, 0, 42)), (49, (1.85, .06, 1.85), (0, 0, 0), (0, 0, 55))])
fxk(K, 'fx_ash1', [(8, .5, (0, -.2, -.3)), (22, 1.0, (0, 0, .1)), (38, 1.35, (0, 0, .7)), (52, .6, (0, 0, 1.3))])
fxk(K, 'fx_heart', [(30, .3), (36, 1.15), (43, .9), (50, 1.05), (57, .2)])
throat(K, 27, 52)
m.clip('summon', SUM, K, ik={'foot.L': {0: 0, 17: 0, 25: 1, SUM: 1}, 'foot.R': {0: 0, 21: 0, 29: 1, SUM: 1}})

# ---------------------------------------------------------------- the texture belongs to him: wall, floor and flying pieces get a small share
class _Via:
    """Stands in for a module and replaces a few of its names."""

    def __init__(s, real, **own):
        s.__dict__.update(own, _real=real)

    def __getattr__(s, n):
        return getattr(s._real, n)


def unwrap(**kw):
    import bmesh
    bpy.ops.uv.smart_project(**kw)
    ob = bpy.context.edit_object
    side = {g.index for g in ob.vertex_groups if g.name.startswith('fx')}
    bm = bmesh.from_edit_mesh(ob.data)
    dl, uv = bm.verts.layers.deform.active, bm.loops.layers.uv.active
    for f in bm.faces:
        if any(k in side for k in f.verts[0][dl].keys()):
            for l in f.loops:
                l[uv].uv *= .30
    bmesh.update_edit_mesh(ob.data)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, margin_method='ADD', margin=1.2 / 2048)


forge.bpy = _Via(bpy, ops=_Via(bpy.ops, uv=_Via(bpy.ops.uv, smart_project=unwrap)))

if '--tally' in sys.argv:
    import collections
    tl = collections.Counter()
    for g in m.parts:
        tl[(g.src, g.mat)] += sum(len(f) - 2 for f in g.f)
    print('TOTAL', sum(tl.values()))
    for k_, n_ in tl.most_common(45):
        print(n_, k_[0], k_[1])
    sys.exit()

if __name__ == '__main__':
    m.finish(ao=.30, ao_dist=.20, card=dict(clip='attack', frame=34, yaw=-32, pitch=6, zoom=1.22, shift=(-.09, 0)))
    if '--check' in sys.argv:                               # lowest point and foot drift through every clip
        ob = bpy.data.objects['cindermaw_body']
        for c_ in m.clips:
            low_, feet = [], []
            for f in range(0, m.clips[c_]['length'] + 1, 3):
                m.pose(c_, f)
                e_ = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
                co = np.empty(len(e_.data.vertices) * 3)
                e_.data.vertices.foreach_get('co', co)
                co = co.reshape(-1, 3)
                i_ = int(np.argmin(co[:, 2]))
                low_.append((f, round(float(co[i_, 2]), 2), [round(float(x), 1) for x in co[i_, :2]]))
                feet.append([m.arm.pose.bones[b_].matrix.translation.copy() for b_ in ('foot.L', 'foot.R')])
            print(c_, 'lowest', [q for q in low_ if q[1] < -.02], 'drift L/R', [round(max((q[k_] - feet[0][k_]).length for q in feet), 3) for k_ in (0, 1)])
