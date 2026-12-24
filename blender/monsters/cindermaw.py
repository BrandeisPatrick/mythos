"""Cindermaw, Caldera Wyrm: a towering armoured dragon with a furnace in its chest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

# ---------------------------------------------------------------- palette
OBS, OBS_HI, OBS_DK = '#28161e', '#66343e', '#150b12'
HIDE, HIDE_HI, HIDE_DK = '#b8241f', '#ec5230', '#5c1420'
BELLY, BELLY_DK = '#ff8a3c', '#5c1518'
HOT, EMBER, LAVA = '#ffe27a', '#ff7a1f', '#e8330c'
IVORY = '#f6d9a8'
GLOW = 'glow:#ff6a1f'
A = np.array
rnd = np.random.RandomState(7)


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
FLANK = A([S, (.24, .40, 1.65), (.2, .44, 1.24)])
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
        g.p0 = np.vstack([g.v for g in s.gs])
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


# ---------------------------------------------------------------- body: one hide
def T(path, r, **kw):
    return tube(path, r, sides=kw.pop('sides', 14), **kw)


torso = [T([(0, .30, .96), (0, .22, 1.18), (0, .12, 1.40), (0, .0, 1.66), (0, -.03, 1.90), (0, .06, 2.12)],
           [(.22, .20), (.29, .26), (.27, .25), (.40, .36), (.41, .34), (.24, .25)], sides=20),
         ball((.24, .20, .30)).rot(-12).move(0, -.24, 1.80),                                                 # keel
         T(np.vstack([[(0, -.04, 1.86)], NECK]), [.30, .255, .20, .172, .156, .146, .13], sides=16),
         T(np.vstack([[(0, .18, 1.20)], TAIL]), [.27, .245, .205, .172, .142, .115, .09, .068, .05, .03], sides=14)]
limbs = []
for q in (1, -1):
    X = A([q, 1, 1])
    limbs += [
        T([X * (.2, .08, 1.98), X * (.44, -.02, 1.97), X * (.63, .02, 1.84), X * EL], [.16, .175, .14, .10]),   # upper arm
        ball((.15, .15, .17)).move(q * .55, -.03, 1.92),                                                        # deltoid
        T([X * (.58, -.10, 1.84), X * (.74, -.03, 1.70), X * (.90, .06, 1.55)], [.05, .092, .05]),              # biceps
        T([X * (.60, .13, 1.86), X * (.76, .19, 1.72), X * (.89, .22, 1.58)], [.05, .085, .045]),               # triceps
        T([X * EL, X * (.95, .0, 1.51), X * (.97, -.18, 1.44), X * WR], [.10, .115, .092, .07]),
        T([X * (.95, .10, 1.62), X * (1.03, -.06, 1.53), X * (1.0, -.24, 1.43)], [.05, .075, .035]),            # forearm
        T([X * (.10, .22, 1.8), X * (.20, .33, 1.97), X * (.5, .48, 2.24), X * E], [.15, .15, .115, .078]),     # wing arm
        T([X * (.34, .28, 2.05), X * (.56, .44, 2.32), X * (.80, .56, 2.50)], [.06, .075, .04]),
        T([X * E, X * (1.02, .50, 2.82), X * W], [.078, .082, .05]),
        T([X * (.18, .16, 1.24), X * HIP, X * (.45, -.1, 1.02), X * KNEE], [.22, .26, .215, .14]),               # thigh
        T([X * (.33, -.05, 1.24), X * (.50, -.20, 1.08), X * (.56, -.30, .92)], [.07, .125, .06]),              # quads
        T([X * (.26, -.06, 1.12), X * (.38, -.22, .99), X * (.49, -.30, .88)], [.07, .105, .05]),
        T([X * (.40, .33, 1.12), X * (.53, .16, .95), X * (.58, -.10, .82)], [.08, .12, .06]),                  # hamstring
        T([X * KNEE, X * (.57, -.02, .70), X * HOCK], [.135, .125, .075]),                                      # calf
        T([X * (.61, -.12, .80), X * (.64, .06, .68), X * (.59, .22, .52)], [.05, .088, .035]),
        T([X * (.50, -.10, .78), X * (.51, .07, .67), X * (.54, .22, .52)], [.05, .08, .035]),
        T([X * HOCK, X * (.57, .07, .26), X * BALL], [.085, .075, .10]),
        T([X * (.56, .30, .44), X * (.57, .16, .24), X * (.58, .05, .10)], [.045, .035, .04]),                  # tendon
        T([X * (.08, -.02, 2.02), X * (.15, .14, 2.24), X * (.14, .24, 2.52), X * (.10, .18, 2.82)], [.05, .075, .06, .03]),  # neck cord
    ]
    for t in TOES:
        k1, k2 = BALL * .55 + t * .45 + (0, 0, .062), BALL * .2 + t * .8 + (0, 0, .03)
        limbs.append(T([X * (BALL + (0, .04, .0)), X * (BALL * .8 + t * .2 + (0, 0, .04)), X * k1, X * (k1 * .5 + k2 * .5), X * k2, X * t],
                       [.09, .078, .086, .066, .076, .062], sides=10, res=3))
body = fuse(torso + limbs, voxel=.024, smooth=3, tris=6600, sharp=180)
body.v[:, 2] = np.maximum(body.v[:, 2], 0.0)
tree = lambda g: BVHTree.FromPolygons([tuple(p) for p in g.v], g.f)
bvh = tree(body)

nrm = body.normals()
body.paint(HIDE)
bv = body.v
back = smoothstep(nrm[:, 1] + .35 * nrm[:, 2], -.1, .75)
body.tint(HIDE_HI, smoothstep(-nrm[:, 1] - .1 * nrm[:, 2], .25, .95) * .5)
body.tint(HIDE_DK, back * .85)
body.tint(OBS, (1 - smoothstep(bv[:, 2], .18, .8)) * (bv[:, 1] < .62) * .85)
body.tint(OBS, smoothstep(abs(bv[:, 0]), .76, .98) * (bv[:, 1] < .22) * (bv[:, 2] < 1.8) * .85)
body.tint(OBS, smoothstep(bv[:, 1], 1.0, 2.4) * .85)
body.mottle(HIDE_DK, scale=6, amount=.45, seed=3)
m.add(flesh(body.surface('scales', .8)))
kdc = KDTree(len(bv))
for i, p in enumerate(bv):
    kdc.insert(p, i)
kdc.balance()
hide_col = lambda p: body.col[kdc.find(Vector(p))[1], :3]


# ---------------------------------------------------------------- placing things on the hide
def out_from(c, d, on=None, far=1.2):
    """The hide as seen from inside: point and normal where a ray from c along d leaves the body."""
    on = on or bvh
    h = on.ray_cast(Vector(c), Vector(unit(d)), far)
    if h[0] is None:
        h = on.find_nearest(Vector(c))
    return A(h[0]), A(h[1])


def lay(g, c, n, up, lift=.0, tilt=.0, on=None, reach=.22):
    """Shrink a plate (XZ plane, front -Y) onto the hide at c, facing n, its top towards `up`.
    tilt raises the bottom edge, so that a row of plates overlaps like roof tiles."""
    on = on or bvh
    n = unit(n)
    z = unit(A(up, float) - n * np.dot(up, n))
    x = np.cross(-n, z)
    zz = g.v[:, 2]
    low = (zz.max() - zz) / max(np.ptp(zz), 1e-6)
    out = []
    for (vx, vy, vz), lo in zip(g.v, low):
        p = c + x * vx + z * vz
        h = on.ray_cast(Vector(p + n * reach), Vector(-n), reach * 2.3)
        q, qn = (A(h[0]), A(h[1])) if h[0] is not None else (p - n * .03, n)
        qn = unit(qn * .5 + n)
        out.append(q + qn * (-vy + lift + tilt * lo))
    g.v = A(out)
    return g


def scale_outline(w, h):
    return [(-.5 * w, .30 * h), (-.2 * w, .44 * h), (.2 * w, .44 * h), (.5 * w, .30 * h), (.44 * w, -.16 * h), (0, -.56 * h),
            (-.44 * w, -.16 * h)]


def chipped(o, n=2, seed=0, step=.05):
    """An outline with a few bites broken out of its lower edges."""
    rs = np.random.RandomState(seed)
    o = A(o, float)
    pts = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.linalg.norm(b - a) / step))
        pts += [a + (b - a) * j / k for j in range(k)]
    p, c = A(pts), o.mean(0)
    low = np.nonzero(p[:, 1] < c[1] + .1 * np.ptp(o[:, 1]))[0]
    for j in rs.choice(low, min(n, len(low)), replace=False):
        d = c - p[j]
        p[j] += d / np.linalg.norm(d) * step * rs.uniform(.35, .75)
    return p + rs.uniform(-.04, .04, p.shape) * step


FLAT = [(1, .5, 0), (.93, -.5, 0), (.55, -.5, .7), (0, -.5, 1)]                    # (how far from the centre, thickness, bulge)
CARVED = [(1, .5, 0), (.93, -.5, .1), (.79, -.5, .36), (.755, -.1, .36), (.72, -.5, .45), (0, -.5, 1)]
CHEAP = [(1, .5, 0), (.72, -.5, .6), (0, -.5, 1)]


def slab(o, thick, bulge, prof=FLAT, sharp=38):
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


PLATES, RIMS = Batch('stone', 38, ('cracked', .7)), Batch(GLOW, 180)
PLATES_C, RIMS_C = Batch('stone', 38, ('cracked', .7)), Batch(GLOW, 180)     # on the midline: not mirrored


def armour(c, d, up, outline, thick=.035, bulge=.035, lift=.004, tilt=.03, rim=0, hot=.5, chips=0, carve=False,
           base=OBS, hi=OBS_HI, mirror=False, on=None, at=None, to=None, cheap=False, groove=LAVA):
    """One obsidian plate on the hide; rim > 0 shows molten rock round its edge."""
    p, n = out_from(c, d, on)
    o = A(outline, float)
    ext = np.ptp(o, axis=0) / 2
    if rim:
        cc = o.mean(0)
        u = slab(cc + (o - cc) * (1 + rim / ext), 0, .004, [(1, 0, 0), (.6, 0, 1), (0, 0, 1)])
        lz = u.v[:, 2].copy()
        lay(u, p, n, up, lift + .012, tilt * .5, on)
        u.paint(LAVA).tint(EMBER, 1 - smoothstep(lz, -.2 * ext[1], .6 * ext[1])).tint('#ffc04a', 1 - smoothstep(lz, -1.05 * ext[1], -.45 * ext[1]))
        (to[1] if to else RIMS if mirror else RIMS_C).put(u, p if at is None else at)
    if chips:
        o = chipped(o, chips, seed=int(rnd.randint(1e6)), step=max(ext) * .42)
    g = slab(o, thick, bulge, CARVED if carve else CHEAP if cheap else FLAT)
    z = g.v[:, 2].copy()
    lay(g, p, n, up, lift + thick / 2, tilt, on)
    g.paint(base).tint(hi, (1 - smoothstep(z, -.5 * ext[1], .8 * ext[1])) * rnd.uniform(.55, .85))
    g.tint('#a8697a', (g.t > .88) * (g.t < .97) * .45)
    if hot:
        g.tint(LAVA, (g.t > .97) * hot * (1 - smoothstep(z, -.3 * ext[1], .6 * ext[1])))
    if carve:
        g.tint(groove, (abs(g.t - .755) < .01) * 1.0)
    (to[0] if to else PLATES if mirror else PLATES_C).put(g, p if at is None else at)
    return p, n


def spike(p, d, length, width, thick, lean, mirror=False, c0=OBS_DK, c1=IVORY, at=None, sink=.03, bone=None, side=None, ribs=0, cuff=False):
    """Curved thorn: leaves the hide along d and bends towards lean. ribs: growth rings near the root."""
    d, lean = unit(d), unit(lean)
    a = A(p) - d * sink
    pts = [a, a + d * length * .5 + lean * length * .10, a + d * length * .82 + lean * length * .48]
    up = np.cross(d, lean) if side is None else side
    if ribs:
        g = ringed(pts, A([(width, thick), (width * .66, thick * .66), (0, 0)]), ribs, up=up)
    else:
        g = tube(pts, [(width, thick), (width * .66, thick * .66), (0, 0)], sides=6, res=3, up=up, sharp=28, cap='none')
    ax = unit(A(pts[2]) - A(pts[0]))
    g.grad(c0, c1, ax).use('bone')
    out = [g]
    if cuff:
        for k in range(6):
            an = k * math.pi / 3
            e1 = unit(np.cross(d, lean))
            rd = e1 * math.cos(an) + np.cross(d, e1) * math.sin(an)
            s = leaf(width * 1.5, width * 1.3, .012, .008, tip=.35, seg=3)
            s.aim(A(p) - d * width * .3 + rd * width * .95, d + rd * .25, rd).paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(v @ d, A(p) @ d, A(p) @ d + width * 1.4) * .8)
            out.append(s.use('stone'))
    for g in out:
        if bone:
            m.add(g, bone, mirror=mirror)
        else:
            m.add(ride(g, p if at is None else at), mirror=mirror)


def ringed(pts, r, n, sides=8, res=None, amp=.10, **kw):
    """Horn with growth rings: n ridges that fade towards the tip."""
    res = res or max(4, int(np.ceil(n * 3 / (len(pts) - 1))))
    p, rr = spline(pts, res), np.maximum(spline(r, res), 0)
    u = np.linspace(0, 1, len(p))
    saw = 1 - (u ** .8 * n) % 1.0
    rr = rr * (1 + amp * (saw - .5) * (1 - smoothstep(u, .55, .85)))[:, None]
    rr[-1] = 0
    return forge.tube(p, rr, sides=sides, res=1, sharp=26, cap='none', **kw)


# ---------------------------------------------------------------- spine: plates and thorns from the skull to the tail tip
BACK = spline(np.vstack([NECK[::-1], [(0, .06, 1.78), (0, .1, 1.52), (0, .18, 1.28)], TAIL]), 12)
bl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BACK, axis=0), axis=1))])


def along(s, curve=BACK, dist=bl):
    """Point, direction towards the tail, and dorsal direction at distance s from the skull."""
    f = lambda q: A([np.interp(q, dist, curve[:, k]) for k in range(3)])
    p, t = f(s), unit(f(min(s + .06, dist[-1])) - f(max(s - .06, 0)))
    up = unit(np.cross(t, (1, 0, 0)))
    return p, t, (up if up[1] > 0 or up[2] > 0 and s > 1.6 else -up)


LEN, NL, BL = bl[-1], 1.45, 2.35           # whole curve, end of the neck, end of the back
s, k = .09, 0
while s < LEN - .10:
    p, t, up = along(s)
    r = np.linalg.norm(out_from(p, up)[0] - p)
    if s < NL:
        w, h, angs = r * 1.05, .165, (36, 80)
    elif s < BL:
        w, h, angs = r * .95, .21, (34, 72)
    else:
        w, h, angs = r * 1.10, .08 + r * .75, (40, 86)
    for a in angs:
        p2 = along(min(s + (h * .3 if a > 50 else 0), LEN - .02))[0]
        d = up * math.cos(math.radians(a)) + A([1, 0, 0]) * math.sin(math.radians(a))
        f = 1 if a < 50 else .86
        if NL < s < BL and (a > 50 or s < NL + .3) and s < NL + .45:
            continue                                                             # the wing roots are here
        armour(p2, d, -t, scale_outline(w * f, h * 1.25 * f), thick=.026, bulge=.022, tilt=.032, rim=.011 if a < 50 else 0,
               chips=2 if (k + (a > 50)) % 3 == 0 else 0, mirror=True, cheap=a > 50)
    q, _ = out_from(p, up)
    ln = .15 + .09 * s if s < NL else .29 if s < BL else .27 - .055 * (s - BL)
    spike(q, unit(up + t * .25), ln * (1 if k % 2 == 0 else .72), .28 * ln + .01, .02 + .02 * ln, t, side=(1, 0, 0), c1='#c8562c', ribs=3 if s < BL and k % 2 == 0 else 0)
    s += h * .86
    k += 1

# ---------------------------------------------------------------- throat, belly, underside of the tail
FRONT = spline([hd((0, .05, -.06)), NECK[4] + (0, 0, -.02), NECK[3], NECK[2], NECK[1], (0, .03, 2.02)], 10)
fl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FRONT, axis=0), axis=1))])


def front(s):
    p, t, d = along(s, FRONT, fl)
    return p, t, d if d[1] < 0 else -d


def ribbon(pts, lift=.006, seg=6):
    """Glowing strip on the hide. pts: [(inside point, outward direction, half width)]."""
    v = []
    for c, d, hw in pts:
        q, n = out_from(c, d)
        for k in np.linspace(-1, 1, seg + 1):
            p = q + A([k * hw, 0, 0])
            h = bvh.ray_cast(Vector(p + unit(d) * .2), Vector(-unit(d)), .5)
            v.append((A(h[0]) if h[0] is not None else p) + unit(d) * lift)
    n = seg + 1
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(pts) - 1) for j in range(seg)]
    g = Geo(v, f, sharp=180)
    x = abs(np.tile(np.linspace(-1, 1, n), len(pts)))
    g.paint(HOT).tint(EMBER, smoothstep(x, .1, .75)).tint(LAVA, smoothstep(x, .7, 1.0) * .8)
    return flesh(g.use(GLOW))


BELT = Batch('skin', 38, ('growth', 1.2, .7))


def scute(c, d, up, w, h, k, dip=.35):
    """Wide belly plate, ribbed and worn; pointed in the middle."""
    o = [(-.5 * w, .42 * h), (-.25 * w, .34 * h), (0, .22 * h), (.25 * w, .34 * h), (.5 * w, .42 * h), (.48 * w, -.2 * h), (.24 * w, -.42 * h),
         (0, -.5 * h - dip * h * .4), (-.24 * w, -.42 * h), (-.48 * w, -.2 * h)]
    armour(c, d, up, o, thick=.03, bulge=.022, tilt=.022, base=BELLY_DK, hi=BELLY, hot=0, to=(BELT, RIMS_C))


ss = np.linspace(.10, fl[-1], 26)
m.add(ribbon([(front(s)[0], front(s)[2], .085 + .055 * s / fl[-1]) for s in ss]))
NS = 13
for k in range(NS):
    s = .12 + k * (fl[-1] - .13) / NS
    p, t, d = front(s)
    scute(p, d, -t, .24 + .15 * k / NS, .118, k, 0)
cy = lambda z: float(np.interp(z, [.96, 1.18, 1.40, 1.66, 1.9], [.30, .22, .12, .0, -.03]))
m.add(ribbon([((0, cy(z), z), (0, -1, -.05 if z > 1.15 else -.5), w) for z, w in
              zip(np.linspace(1.62, 1.0, 16), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.16, .17, .09]))]))
for k, (z, w) in enumerate([(1.55, .36), (1.455, .37), (1.36, .37), (1.27, .36), (1.18, .33), (1.09, .28)]):
    scute((0, cy(z), z), (0, -1, -.05 if z > 1.15 else -.4), (0, 0, 1), w, .125, k)
s = BL + .12
while s < LEN - .3:                                                              # under the tail
    p, t, up = along(s)
    r = np.linalg.norm(out_from(p, -up)[0] - p)
    scute(p, -up, -t, r * 1.5, .06 + r * .55, 0, 0)
    s += .05 + r * .45

# ---------------------------------------------------------------- breastplates: chevrons that climb from the furnace heart
CORE = 1.80
for z, w, h, x, tl in ((1.585, .25, .15, .165, .035), (1.70, .31, .175, .195, .04), (1.825, .35, .19, .215, .045), (1.955, .37, .20, .225, .045)):
    armour((x, -.02, z), (.42, -1, .05), (-.36, 0, 1),
           [(-.50 * w, .02 * h), (-.36 * w, .46 * h), (.1 * w, .54 * h), (.52 * w, .50 * h), (.50 * w, -.05 * h), (.12 * w, -.42 * h), (-.34 * w, -.52 * h)],
           thick=.05, bulge=.03, tilt=tl, rim=.014, mirror=True, hot=.75, chips=4, carve=True)
for z, a, w in ((1.52, 58, .20), (1.65, 60, .23), (1.78, 58, .22)):               # ribs under the arms
    d = (math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)
    armour((.12, .02, z), d, (-.25, 0, 1), scale_outline(w, .20), thick=.035, bulge=.03, tilt=.035, rim=.01, chips=2, mirror=True)
armour((0, -.05, 2.03), (0, -1, .55), (0, 0, 1), [(-.17, .06), (0, .02), (.17, .06), (.15, -.03), (0, -.12), (-.15, -.03)],
       thick=.045, bulge=.03, tilt=.03, rim=.014, carve=True)
q, n = out_from((0, -.05, CORE), (0, -1, .05))
HEART = q
core = plate([(0, .19), (.085, .055), (.062, -.07), (0, -.20), (-.062, -.07), (-.085, .055)], .05, .075, rings=4, sharp=20)
core.v += q + A([0, -.035, 0])
core.paint(EMBER).tint(HOT, lambda v, nn: 1 - smoothstep(abs(v[:, 0]) + .45 * abs(v[:, 2] - q[2]), .0, .1))
m.add(core.use(GLOW), 'breast')
halo = plate([(0, .27), (.125, .07), (.095, -.1), (0, -.28), (-.095, -.1), (-.125, .07)], .03, .02, rings=2)
halo.v += q + A([0, -.008, 0])
m.add(halo.paint(OBS_DK).tint(LAVA, .35).use('stone'), 'breast')
lava = slab([(.21 * math.cos(a), .36 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 18, endpoint=False)], 0, .0, [(1, 0, 0), (.7, 0, 1), (.4, 0, 1), (0, 0, 1)])
lava.paint(EMBER).tint(HOT, 1 - smoothstep(lava.t, .35, .75)).tint(LAVA, smoothstep(lava.t, .7, 1))
m.add(flesh(lay(lava, HEART, (0, -1, .05), (0, 0, 1), .012).use(GLOW, 180)))
TILES = Batch('stone', 36, ('cracked', .6))
rq = np.random.RandomState(12)
for r0, r1, k in ((1.25, 1.72, 11), (1.80, 2.35, 14)):                   # broken basalt floating on the lava
    cut = np.cumsum(rq.uniform(.75, 1.25, k))
    cut = cut / cut[-1] * 2 * np.pi + .2
    for a, b in zip(cut, np.roll(cut, -1)):
        b = b + 2 * np.pi if b < a else b
        pt = lambda r, t: (.082 * r * math.cos(t), .150 * r * math.sin(t))
        o = A([pt(r0, a), pt(r0, (a + b) / 2), pt(r0, b), pt(r1 * rq.uniform(.95, 1.05), b), pt(r1 * rq.uniform(.98, 1.08), (a + b) / 2), pt(r1 * rq.uniform(.95, 1.05), a)])
        c = o.mean(0)
        o = c + (o - c) * rq.uniform(.86, .93)
        if abs(c[0]) > .22:
            continue
        g = slab(o - c, .03, .012, CHEAP, 30)
        ho, n_ = out_from((c[0], -.02, HEART[2] + c[1]), (c[0] * .3, -1, .05))
        g.paint(OBS_DK).tint(OBS_HI, (1 - g.t) * .6).tint(LAVA, (g.t > .9) * .8)
        TILES.put(lay(g, ho, n_, (0, 0, 1), .022 + rq.uniform(0, .012), rq.uniform(-.01, .012)), ho)
TILES.done()
for x, z, a, ln in ((.125, .15, -48, 1), (.145, .0, -92, 1.15), (.12, -.15, -132, 1)):   # ribs that clasp the heart
    g = ringed([(0, .02, .07 * ln), (0, -.065, .05 * ln), (0, -.10, -.02), (0, -.095, -.085 * ln)], A([(.034, .030), (.030, .026), (.020, .017), (0, 0)]), 5, sides=7, up=(1, 0, 0))
    g.grad(IVORY, OBS_DK, 'z').use('bone').rot(0, -a, 0).move(q[0] + x, q[1] + .01, q[2] + z)
    m.add(g, 'breast', mirror=True)

# ---------------------------------------------------------------- shoulders, arms, legs: large plates
arm_up = unit(SH - EL)
for k, (c, d, w, h) in enumerate([((.76, .07, 1.70), (.9, -.2, .2), .22, .22), ((.70, .04, 1.77), (.9, -.25, .2), .27, .26),
                                  ((.61, .0, 1.87), (.85, -.35, .45), .33, .29), ((.48, -.02, 1.95), (.55, -.35, .9), .37, .30)]):
    p, n = armour(c, d, arm_up, scale_outline(w, h), thick=.045, bulge=.045, tilt=.055, rim=.014, mirror=True, chips=3, carve=True)
    if k:
        spike(p + n * .05, unit(n + A([.2, .1, .2])), .16 + .07 * k, .035 + .01 * k, .03 + .008 * k, (.2, .3, 1), mirror=True, at=p, ribs=4, cuff=k > 1)
for k, tt in enumerate((.18, .42, .66)):
    c = EL * (1 - tt) + WR * tt
    p, n = armour(c, (.85, .0, .55), unit(EL - WR), scale_outline(.20 - .02 * k, .21), thick=.035, bulge=.03, tilt=.045, rim=.011, mirror=True, chips=2, carve=k < 2)
    spike(p + n * .03, unit(n + (EL - WR)), .15 - .02 * k, .03, .024, (.1, .5, .6), mirror=True, at=p)
spike(EL + (0, .05, 0), unit(EL - WR + A([.1, 0, .1])), .28, .05, .045, (.1, .2, 1), mirror=True, sink=0, ribs=5, cuff=True)
thigh_up = unit(HIP - KNEE + A([0, 0, .3]))
for k, (c, w, h) in enumerate([((.53, -.21, .90), .20, .20), ((.49, -.13, .98), .25, .25), ((.42, -.02, 1.08), .32, .29), ((.33, .09, 1.21), .33, .28)]):
    armour(c, (.9, -.45, .15), thigh_up, scale_outline(w, h), thick=.045, bulge=.045, tilt=.055, rim=.014, mirror=True, chips=3, carve=k > 0)
armour(KNEE, (.25, -1, .25), (0, -.2, 1), scale_outline(.22, .24), thick=.05, bulge=.055, tilt=.04, rim=.012, mirror=True, chips=2, carve=True)
spike(out_from(KNEE, (.2, -1, .35))[0] + (0, -.05, 0), (.15, -1, .4), .21, .045, .04, (0, .1, 1), mirror=True, at=KNEE, ribs=4, cuff=True)
for tt, w in ((.28, .19), (.52, .16), (.76, .13)):
    armour(KNEE * (1 - tt) + HOCK * tt, (.45, -.8, -.3), unit(KNEE - HOCK), scale_outline(w, .19), thick=.032, bulge=.03, tilt=.035, mirror=True, chips=2, rim=.008)
for tt, w in ((.3, .13), (.55, .15), (.8, .17)):
    armour(HOCK * (1 - tt) + BALL * tt, (.1, -.75, .6), unit(HOCK - BALL), scale_outline(w, .15), thick=.03, bulge=.026, tilt=.028, mirror=True, chips=1)
spike(HOCK + (0, .06, 0), (0, .9, .25), .25, .05, .04, (0, .1, 1), mirror=True, at=HOCK + A([0, .02, -.03]), sink=.02, ribs=5, cuff=True)

# ---------------------------------------------------------------- claws
def claw(root, d, down, ln, r, bone, cuff=True):
    """Hooked claw with a ridge along the back and a cuticle of small scales."""
    root, d, down = A(root, float), unit(d), unit(down)
    pts = [root - d * ln * .12, root + d * ln * .38 - down * ln * .04, root + d * ln * .72 + down * ln * .16, root + d * ln * .92 + down * ln * .52]
    side = unit(np.cross(d, down))
    sec = [(0, 1.1), (.72, .55), (.95, -.1), (.55, -.8), (-.55, -.8), (-.95, -.1), (-.72, .55)]
    g = tube(pts, [(r, r), (r * .9, r), (r * .52, r * .62), 0], section=sec, res=3, up=-down, sharp=30, cap='none')
    g.grad(OBS_DK, IVORY, unit(d + down * .4)).use('bone')
    m.add(g, bone, mirror=True)
    if cuff:
        b = Batch('stone', 30)
        for k in range(-2, 3):
            a = math.radians(k * 48)
            rd = -down * math.cos(a) + side * math.sin(a)
            q = leaf(r * (2.0 if k == 0 else 1.6), r * 1.15, r * .25, r * .2, tip=.4, seg=4)
            q.aim(root - d * r * .75 + rd * r * .92, d + rd * .16, rd)
            b.put(q.paint(OBS).tint(OBS_HI, smoothstep((q.v - root) @ d, 0, r)))
        b.done(bone, mirror=True)


tb = Batch('stone', 32)
for k, t in enumerate(TOES):
    d = unit((t - BALL) * (1, 1, 0))
    claw(t + d * .035 + (0, 0, .012), d + (0, 0, .25), (0, 0, -1), .25, .056, f'toe{k + 1}.L')
    for j, u in enumerate((.12, .36, .62, .86)):
        q = BALL * (1 - u) + t * u
        armour(q, (0, 0, 1), -d, scale_outline(.125 - .008 * j, .125), thick=.022, bulge=.022, tilt=.022, mirror=True, to=(tb, RIMS), hot=.0, chips=1)
tb.done(mirror=True)
palm = fuse([ball((.082, .062, .088)).aim(WR + HANDV * .09, HANDV, -HN), T([WR - HANDV * .03, WR + HANDV * .12], [.07, .075], sides=10),
             *[T([WR + HANDV * .05 + (f[0] - WR - HANDV * .15) * .6, f[0]], [.032, .042], sides=8) for f in FINGERS]], voxel=.015, smooth=2, tris=700).surface('scales', .4)
m.add(palm.paint(OBS).tint(HIDE_DK, lambda v, n: smoothstep(-n[:, 2], .2, .9)), 'hand.L', mirror=True)
pb = Batch('stone', 32)
pbv = tree(palm)
for u, w in ((.0, .10), (.07, .115), (.14, .12)):
    armour(WR + HANDV * u, HN, -HANDV, scale_outline(w, .10), thick=.016, bulge=.016, tilt=.018, on=pbv, to=(pb, RIMS), hot=0, chips=1)
pb.done('hand.L', mirror=True)


def digit(pts, r, d, bone, ln):
    """Segmented finger: knotty joints, a plate on the back of every bone, then the claw."""
    q = []
    for a, b in zip(pts, pts[1:]):
        q += [a, a * .62 + b * .38, a * .3 + b * .7]
    q.append(pts[-1])
    rr = np.interp(np.linspace(0, 1, len(q)), [0, 1], [r, r * .8]) * A([1.12 if i % 3 == 0 else .84 for i in range(len(q))])
    g = tube(q, rr, sides=6, res=2).surface('scales', .35)
    m.add(g.paint(OBS).tint(HIDE, lambda v, n: smoothstep(-(n @ HN), .1, .9) * .5), bone, mirror=True)
    t, b = tree(g), Batch('stone', 32)
    for a, c in zip(pts, pts[1:]):
        ax = unit(c - a)
        for f in (.12, .55):
            armour(a * (1 - f) + c * f, HN - ax * np.dot(HN, ax), -ax, scale_outline(r * 1.8, r * 1.7), thick=.01, bulge=.012, tilt=.012, on=t, to=(b, RIMS), hot=0, cheap=True)
    b.done(bone, mirror=True)
    claw(pts[-1], d, -HN, .21 * ln, r * .82, bone)


for k, (a, b, c, e, d, ln) in enumerate(FINGERS):
    digit([a, b, c, e], .040, unit(d * .75 - HN * .65), f'claw{k + 1}.L', ln)
a = WR + HANDV * .05 - HX * .06
b = a + (HANDV * .5 - HX * .75 - HN * .15) * .085
c = b + (HANDV * .8 - HX * .35 - HN * .5) * .07
digit([a, b, c], .038, unit(HANDV - HN * .6), 'hand.L', .85)


# ---------------------------------------------------------------- small scales
def cover_tree():
    ps = [g for g in m.parts if g.mat == 'stone'] + PLATES.gs + PLATES_C.gs + BELT.gs
    ps += [g.copy().mirrored() for g in PLATES.gs]
    b = Batch()
    for g in ps:
        b.put(Geo(g.v, g.f))
    return tree(b.geo())


COVER = cover_tree()
SCALES = Batch('skin', 180, ('smooth', 1))


def scale_geo(w, h, col, bump=.20):
    """One small lizard scale, 18 triangles: dark root, light tip, a keel along the middle."""
    t = .10 * w
    v = [(-.46 * w, 0, .30 * h), (.46 * w, 0, .30 * h), (.47 * w, 0, -.18 * h), (0, 0, -.60 * h), (-.47 * w, 0, -.18 * h), (0, -bump * w, -.10 * h),
         (.47 * w, t, -.20 * h), (0, t, -.63 * h), (-.47 * w, t, -.20 * h)]
    g = Geo(v, [(5, 1, 0), (5, 2, 1), (5, 3, 2), (5, 4, 3), (5, 0, 4), (2, 3, 7, 6), (3, 4, 8, 7)], sharp=30)
    k = A([.42, .42, 1.0, 1.35, 1.0, 1.12, .35, .45, .35])
    g.col[:, :3] = np.clip(col, 0, 1) * k[:, None]
    return g


def limb_scales(path, size, reach, ref, arc=(-180, 180), big=0, on=None, col=None, into=None, skip=None, ratio=1.35, cover=True):
    """Rows of scales round a limb. size and reach: per path point, scale width and the furthest the hide may be from the axis.
    ref: direction of angle 0. big: angle where the scales are largest."""
    curve = spline(path, 10)
    dist = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(curve, axis=0), axis=1))])
    ku = np.linspace(0, dist[-1], len(path))
    s, row = .0, 0
    into = into or SCALES
    n0 = len(into.gs)
    while s <= dist[-1]:
        w0, far = np.interp(s, ku, size), np.interp(s, ku, reach)
        p = A([np.interp(s, dist, curve[:, k]) for k in range(3)])
        t = unit(A([np.interp(min(s + .03, dist[-1]), dist, curve[:, k]) - np.interp(max(s - .03, 0), dist, curve[:, k]) for k in range(3)]))
        e1 = unit(A(ref, float) - t * np.dot(ref, t))
        e2 = np.cross(t, e1)
        a = arc[0] + (row % 2) * math.degrees(w0 / far) * .5
        while a <= arc[1]:
            w = w0 * (.78 + .30 * (.5 + .5 * math.cos(math.radians(a - big)))) * rnd.uniform(.92, 1.08)
            d = e1 * math.cos(math.radians(a)) + e2 * math.sin(math.radians(a))
            h = (on or bvh).ray_cast(Vector(p), Vector(d), far)
            if h[0] is None:
                a += 14
                continue
            q, n = A(h[0]), A(h[1])
            n = n if n @ d > 0 else -n
            a += math.degrees(w * .98 / max(np.linalg.norm(q - p), .02)) / max(n @ d, .5)
            if skip is not None and skip(q):
                continue
            if cover:
                c = COVER.ray_cast(Vector(q + n * .2), Vector(-n), .19)
                if c[0] is not None and COVER.ray_cast(Vector(q - t * w * .4 + n * .2), Vector(-n), .19)[0] is not None:
                    continue
            cc = (hide_col(q) if col is None else col(q)) * rnd.uniform(.88, 1.14)
            g = scale_geo(w * 1.06, w * ratio, cc)
            into.put(lay(g, q, n, -t, .08 * w, .17 * w, on, reach=.08), q)
        s += w0 * ratio * .60
        row += 1
    return len(into.gs) - n0


mid = lambda q: abs(q[0]) < .012
cnt = dict(
    neck=limb_scales(NECK[::-1] * 1.0, [.06, .066, .074, .08, .088, .096], [.2, .22, .24, .26, .32, .42], (1, 0, 0), arc=(-75, 75)),
    thigh=limb_scales([HIP + (-.05, .04, .06), HIP * .5 + KNEE * .5 + (0, .03, 0), KNEE + (0, .04, .03)], [.108, .10, .070], [.42, .32, .24], (1, -.3, 0), skip=lambda q: q[0] < .06),
    calf=limb_scales([KNEE + (0, .06, -.03), KNEE * .5 + HOCK * .5, HOCK], [.078, .078, .060], [.24, .2, .13], (1, 0, 0)),
    meta=limb_scales([HOCK, HOCK * .5 + BALL * .5, BALL + (0, .02, .02)], [.064, .064, .068], [.13, .12, .14], (1, 0, 0)),
    arm=limb_scales([SH + (.06, .02, -.02), SH * .5 + EL * .5 + (0, .02, 0), EL], [.076, .072, .054], [.24, .19, .15], (.6, -.6, .4)),
    fore=limb_scales([EL, EL * .5 + WR * .5, WR], [.066, .07, .056], [.16, .16, .11], (.85, 0, .55)),
    trunk=limb_scales([(0, .06, 1.93), (0, .04, 1.62), (0, .14, 1.36), (0, .24, 1.08)], [.096, .092, .086, .08], [.5, .47, .4, .36], (1, 0, 0), arc=(-62, 62),
                      skip=lambda q: q[0] < .1),
    wing1=limb_scales([S + (.08, .02, .05), S * .5 + E * .5, E], [.098, .088, .074], [.24, .18, .13], (-.1, -.6, .8)),
    tail=limb_scales(TAIL[:7], [.08, .074, .068, .062, .056, .05, .044], [.36, .27, .22, .19, .16, .13, .1], (1, 0, 0), arc=(-52, 40), skip=lambda q: q[0] < .015),
)
have = [A(p) for p in SCALES.at]
fill = 0
for i in np.random.RandomState(3).permutation(len(bv)):                            # patches between the rows
    q, n = bv[i], nrm[i]
    if q[0] < .03 or q[2] < .05 or (n[2] < -.6 and q[2] < .3) or q[1] > 2.2:
        continue
    nm_, w_ = weigh(q)
    b_ = nm_[int(np.argmax(w_[:, 0]))]
    if b_.startswith(('head', 'neck5')):
        continue
    w = float(np.clip(.36 * FAT.get(b_.split('.')[0], .3), .048, .092))
    if np.min(np.linalg.norm(A(have) - q, axis=1)) < w * 1.06:
        continue
    if COVER.ray_cast(Vector(q + n * .25), Vector(-n), .24)[0] is not None:
        continue
    d = unit(m.bones[b_][1] - m.bones[b_][0]) * (-1 if b_.startswith(('neck', 'chest', 'spine', 'hips', 'breast')) else 1)
    if abs(d @ n) > .93:
        continue
    SCALES.put(lay(scale_geo(w * 1.1, w * 1.35, hide_col(q) * rnd.uniform(.88, 1.12)), q, n, -d, .10 * w, .15 * w, reach=.08), q)
    have.append(q)
    fill += 1
print('scales', cnt, sum(cnt.values()), 'fill', fill)
SCALES.done(mirror=True)
BELT.done()


# ---------------------------------------------------------------- lava cracks and scars, drawn over hide and plates
class Surface:
    """Everything built so far as one surface: for a ray it gives point, normal and the weights of what it hit."""

    def __init__(s, parts):
        s.parts = parts
        b = Batch()
        s.owner = []
        for i, g in enumerate(parts):
            b.put(Geo(g.v, g.f))
            s.owner += [(i, f[0]) for f in g.f]
        s.tree, s.cache = tree(b.geo()), {}

    def cast(s, p, n, h=.12):
        r = s.tree.ray_cast(Vector(p + n * h), Vector(-n), h * 2.2)
        return None if r[0] is None else (A(r[0]), A(r[1]) if A(r[1]) @ n > 0 else -A(r[1]), r[2])

    def weights(s, faces):
        out = []
        for f in faces:
            i, v = s.owner[f]
            if i not in s.cache:
                s.cache[i] = m._weights(s.parts[i])
            out.append({b: float(w[v]) for b, w in s.cache[i].items() if w[v] > .02})
        names = sorted({b for o in out for b in o})
        w = A([[o.get(b, 0) for o in out] for b in names])
        return names, w / w.sum(0)


def trail(sf, p, d, n, ln, wob, rs, step=.028):
    """Walk over a surface: points, normals and faces of a jagged line."""
    pts, d = [], unit(d)
    k = max(2, int(ln / step))
    for i in range(k + 1):
        h = sf.cast(p, n)
        if h is None:
            break
        p, n2, f = h
        n = unit(n * .5 + n2)
        pts.append((p, n, f))
        d = unit(d - n * (d @ n))
        a = rs.uniform(-wob, wob)
        s = np.cross(n, d)
        p = p + unit(d * math.cos(a) + s * math.sin(a)) * step * rs.uniform(.7, 1.3)
    return pts


def draw(sf, pts, prof, mat):
    """Turn a walk into a strip. prof(u) -> list of (offset, height, colour) across the line."""
    if len(pts) < 3:
        return
    v, c, fa = [], [], []
    for i, (p, n, f) in enumerate(pts):
        t = unit(pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0])
        s = np.cross(n, t)
        for o, h, col in prof(i / (len(pts) - 1)):
            v.append(p + s * o + n * h)
            c.append(rgb(col))
            fa.append(f)
    k = len(v) // len(pts)
    f = [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(len(pts) - 1) for j in range(k - 1)]
    g = Geo(v, f, mat=mat, sharp=180)
    g.col[:, :3] = c
    nm, w = sf.weights(fa)
    g.w = ('custom', nm, w)
    m.add(g)


def crack(sf, p, d, n, ln, w, rs, depth=0):
    pts = trail(sf, A(p, float), d, A(n, float), ln, .75, rs)
    draw(sf, pts, lambda u: [(-w * (1 - u) ** .7 - .001, .005, LAVA), (0, .008, HOT if u < .45 else EMBER), (w * (1 - u) ** .7 + .001, .005, LAVA)], GLOW)
    if depth < 2:
        for i in range(2, len(pts) - 2):
            if rs.rand() < .30:
                t = unit(pts[i + 1][0] - pts[i][0])
                s = np.cross(pts[i][1], t) * rs.choice([-1, 1])
                crack(sf, pts[i][0], t * .55 + s, pts[i][1], ln * (1 - i / len(pts)) * .75, w * .65, rs, depth + 1)


def scar(sf, p, d, n, ln, w, rs, c='#e08a70'):
    pts = trail(sf, A(p, float), d, A(n, float), ln, .18, rs, step=.022)
    e = lambda u: w * math.sin(math.pi * min(max(u, .03), .97)) ** .6
    draw(sf, pts, lambda u: [(-e(u) * 1.7, .0, HIDE_DK), (-e(u), .009, c), (0, .003, '#3a0a10'), (e(u), .009, c), (e(u) * 1.7, .0, HIDE_DK)], 'skin')


# ---------------------------------------------------------------- head
def hull(stations, res=4, sharp=32):
    """Solid through half cross-sections: [(y, [(x, z) from bottom centre to top centre])]."""
    y = A([s[0] for s in stations], float)
    half = A([s[1] for s in stations], float)
    st = spline(np.concatenate([y[:, None], half.reshape(len(y), -1)], 1), res)
    st[:, 1::2] = np.maximum(st[:, 1::2], 0)
    rings = []
    for r in st:
        h = r[1:].reshape(-1, 2)
        h = np.vstack([np.vstack([h[:-1], (h[:-1] + h[1:]) / 2]).reshape(2, -1, 2).transpose(1, 0, 2).reshape(-1, 2), h[-1:]])
        full = np.vstack([h, (h[1:-1] * (-1, 1))[::-1]])
        rings.append(np.stack([full[:, 0], np.full(len(full), r[0]), full[:, 1]], 1))
    return forge._stitch(rings, True, sharp)


def on_head(g):
    g.v = HEAD + (g.v * HS) @ Rh.T
    return g


#         palate     lip in       lip out       cheek        socket       brow edge    brow top     crest
SKULL = [(.20, [(0, -.03), (.07, -.02), (.11, .00), (.13, .05), (.135, .10), (.12, .15), (.07, .18), (0, .19)]),
         (.09, [(0, -.03), (.13, -.03), (.195, -.03), (.225, .03), (.205, .10), (.18, .17), (.10, .22), (0, .235)]),
         (-.04, [(0, -.03), (.13, -.05), (.20, -.065), (.225, .01), (.175, .09), (.20, .17), (.115, .215), (0, .225)]),
         (-.15, [(0, -.02), (.12, -.05), (.18, -.065), (.195, -.005), (.125, .065), (.175, .135), (.095, .18), (0, .185)]),
         (-.27, [(0, -.01), (.10, -.045), (.148, -.055), (.155, .0), (.105, .055), (.115, .095), (.065, .13), (0, .14)]),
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
MOUTH = '#6a1016'
sk = hull(SKULL)
sk.paint(HIDE)
v = sk.v
sk.tint(OBS, smoothstep(v[:, 2], .09, .17))
sk.tint(HIDE_DK, smoothstep(-v[:, 1], .54, .66) * .5)
sk.tint(HIDE_HI, smoothstep(abs(v[:, 0]) - .12, .0, .08) * (1 - smoothstep(v[:, 2], .0, .05)) * .6)
sk.tint('#1a0508', (np.exp(-((v[:, 1] + .17) / .10) ** 2 - ((v[:, 2] - .07 - .35 * (v[:, 1] + .17)) / .035) ** 2) * 1.8))
roof = lambda v, n: (n[:, 2] < -.6) * (abs(v[:, 0]) < .17) * (v[:, 1] < .03) * 1.0
sk.tint(MOUTH, roof).tint(EMBER, lambda v, n: roof(v, n) * smoothstep(v[:, 1], -.32, -.05) * .8)
jw = hull(JAW)
v = jw.v
jw.paint(HIDE).tint(OBS, 1 - smoothstep(v[:, 2], -.18, -.12)).tint(HIDE_DK, smoothstep(-v[:, 1], .46, .60) * .5)
bed = lambda v, n: (n[:, 2] > .5) * (abs(v[:, 0]) < .14) * 1.0
jw.tint(MOUTH, bed).tint(EMBER, lambda v, n: bed(v, n) * smoothstep(v[:, 1], -.32, -.05) * .8)
sk_t, jw_t = tree(sk), tree(jw)


def colour_of(g):
    kd = KDTree(len(g.v))
    for i, p in enumerate(g.v):
        kd.insert(p, i)
    kd.balance()
    return lambda p: g.col[kd.find(Vector(p))[1], :3]


HSC, JSC, HRM = Batch('skin', 180, ('smooth', .5)), Batch('skin', 180, ('smooth', .5)), Batch(GLOW, 180)
HPL, JPL, HPC = (Batch('stone', 34, ('cracked', .4)) for _ in range(3))
# Plates first: snout shield, cheeks, brow, then scales wherever the plates leave room.
for y, w, h in ((-.555, .085, .11), (-.47, .095, .12), (-.38, .10, .13), (-.285, .115, .14)):
    armour((0, y, 0), (0, 0, 1), (0, 1, .1), scale_outline(w, h), thick=.018, bulge=.018, tilt=.014, on=sk_t, to=(HPC, HRM), hot=0, chips=1, carve=y > -.4, groove=OBS_DK)
armour((0, -.50, .012), (0, -1, -.16), (0, 0, 1), [(-.030, .050), (0, .066), (.030, .050), (.050, .0), (.040, -.045), (.014, -.072), (-.014, -.072), (-.040, -.045), (-.050, .0)],
       thick=.012, bulge=.022, tilt=.006, on=sk_t, to=(HPC, HRM), hot=0, carve=True, groove='#3a0a10', base='#7a1a20', hi='#f0683c')
for y, z, a, w, h in ((.10, .03, 82, .13, .16), (.0, .02, 88, .13, .16), (-.09, -.01, 95, .12, .14)):
    d = (math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
    armour((0, y, z), d, (0, -1, .1), scale_outline(w, h), thick=.026, bulge=.026, tilt=.03, on=sk_t, to=(HPL, HRM), rim=.006, chips=2, mirror=True, carve=True)
for x, y, w, h in ((.05, .09, .11, .13), (.055, -.01, .11, .13), (.05, -.10, .10, .12), (.04, -.19, .08, .11)):
    armour((x, y, .05), (.25, 0, 1), (0, -1, -.1), scale_outline(w, h), thick=.02, bulge=.02, tilt=.02, on=sk_t, to=(HPL, HRM), chips=1, hot=0)
for x, y, z, w in ((.10, .08, -.13, .11), (.10, -.03, -.14, .11), (.08, -.14, -.14, .10)):
    armour((x * .3, y, z), (1, 0, -.35), (0, -1, 0), scale_outline(w, .13), thick=.02, bulge=.02, tilt=.022, on=jw_t, to=(JPL, HRM), chips=2, hot=.3)
b = Batch()
for g in HPL.gs + JPL.gs + HPC.gs:
    b.put(Geo(g.v, g.f))
COVER = tree(b.geo())
no_eye = lambda q: (abs(q[1] + .175) < .12 and abs(q[2] - .075 - .35 * (q[1] + .175)) < .045) or q[2] < -.035 or q[0] < .004
n1 = limb_scales([(0, .18, .06), (0, 0, .06), (0, -.2, .04), (0, -.4, .02), (0, -.62, .0)][::-1], [.020, .026, .032, .040, .046], [.3] * 5, (1, 0, 0), arc=(-100, 95),
                 on=sk_t, col=colour_of(sk), into=HSC, skip=no_eye, ratio=1.2)
n2 = limb_scales([(0, .09, -.12), (0, -.1, -.13), (0, -.3, -.125), (0, -.55, -.125)][::-1], [.022, .028, .034, .042], [.3] * 4, (1, 0, 0), arc=(-95, 95),
                 on=jw_t, col=colour_of(jw), into=JSC, skip=lambda q: q[2] > -.092 or q[0] < .004, ratio=1.2)
for ph, w in ((14, .028), (25, .030), (37, .032), (50, .036), (64, .040)):                                 # the muzzle, seen from the front
    for th in np.arange(25 if ph < 15 else 12 if ph < 30 else 4, 176, math.degrees(w * .95 / (.095 * math.sin(math.radians(ph))))):
        ph_, th_ = math.radians(ph), math.radians(th)
        h = sk_t.ray_cast(Vector((0, -.50, .012)), Vector((math.sin(ph_) * math.sin(th_), -math.cos(ph_), math.sin(ph_) * math.cos(th_))), .4)
        if h[0] is None or COVER.ray_cast(h[0] + h[1] * .1, -h[1], .095)[0] is not None or h[0][2] < -.125:
            continue
        q, n = A(h[0]), A(h[1])
        d = A([math.sin(th_), .5, math.cos(th_)])
        HSC.put(lay(scale_geo(w * 1.05, w * 1.25, colour_of(sk)(q) * rnd.uniform(.85, 1.25)), q, n, -d, .10 * w, .16 * w, sk_t, reach=.05))
print('head scales', n1, n2)


def edge(table, k, y):
    t = sorted(table)
    return A([np.interp(y, [q[0] for q in t], [q[1][k][j] for q in t]) for j in (0, 1)])


y = -.625
while y < .02:                                          # lip shields
    w = .034 + .012 * smoothstep(y, -.6, 0)
    for tab, k, on, bt, dz, up in ((SKULL, 2, sk_t, HSC, .020, 1), (JAW, 2, jw_t, JSC, .012, -1)):
        if tab is JAW and y < -.585:
            continue
        x, z = edge(tab, k, y)
        q, n = out_from((0, y, z + dz), (1, 0, 0), on)
        g = slab([(-.5 * w, .02), (.5 * w, .02), (.48 * w, -.018), (-.48 * w, -.018)], .010, .008, CHEAP, 30)
        g.paint('#7a1a20').tint('#f0683c', smoothstep(-g.v[:, 2], -.01, .02) * .8)
        bt.put(lay(g, q, n, (0, 0, up), .003, .006, on, reach=.05))
    y += w * .96
HSC.done('head', mirror=True, move=on_head)
JSC.done('jaw', mirror=True, move=on_head)
HPL.done('head', mirror=True, move=on_head)
HPC.done('head', move=on_head)
HRM.done('head', mirror=True, move=on_head)
JPL.done('jaw', mirror=True, move=on_head)
m.add(on_head(sk), 'head')
m.add(on_head(jw), 'jaw')
m.add(on_head(ball((.11, .10, .055), 14, 8).move(0, .03, -.06).paint(EMBER).tint(HOT, lambda v, n: smoothstep(-n[:, 1], .1, .8)).use(GLOW)), 'head')   # throat fire
for y, r in ((-.02, .10), (-.075, .105)):                                                                                                            # throat rings
    m.add(on_head(ring(1, .1, 18, 5).scale(r, r * .52, r).rot(90).move(0, y, -.065).paint(MOUTH).tint(EMBER, lambda v, n: smoothstep(n[:, 1], .0, .8))), 'head')
# Forked tongue.
tg = tube([(0, .02, -.105), (0, -.12, -.098), (0, -.26, -.088), (0, -.38, -.080)], [(.055, .018), (.055, .018), (.040, .015), (.026, .012)], sides=10, res=4)
m.add(on_head(tg.paint('#c23a3a').tint('#7a1420', lambda v, n: (abs(v[:, 0]) < .008) * (n[:, 2] > .3) * .8)), 'tongue')
fk = tube([(.006, -.36, -.080), (.018, -.43, -.074), (.036, -.49, -.052), (.040, -.53, -.060)], [(.018, .011), (.013, .009), (.008, .006), 0], sides=7, res=3)
m.add(on_head(fk.paint('#e0523c')), 'tongue', mirror=True)

rt = np.random.RandomState(4)


def tooth(table, k, y, ln, up, bone, side):
    """One tooth. Left and right get different ones, so that no mouth is a neat comb."""
    ln, lean, out = ln * rt.uniform(.75, 1.2), rt.uniform(-.012, .016), rt.uniform(-.006, .008)
    x, z = edge(table, k, y)
    r = .014 + ln * .13
    c = tube([(x - .012, y, z - up * .020), (x - .004 + out, y - .010, z + up * ln * .55), (x - .014 + out, y + lean, z + up * ln)],
             [(r, r * .8), (r * .66, r * .52), 0], sides=5, res=3, sharp=30, up=(1, 0, 0), cap='none')
    c.grad('#e8b878', '#fffdf2', (0, 0, up)).tint('#a8683a', rt.uniform(0, .18)).use('bone').surface('smooth', 1)
    gum = ball((r * 1.35, r * 1.25, .018), 7, 4).move(x - .010, y, z - up * .004).paint('#a8323a').tint('#d85a50', lambda v, n: smoothstep(n[:, 2] * up, -.2, .6) * .6)
    for g in (c, gum):
        m.add(on_head(g.scale(side, 1, 1)), bone)


for side in (1, -1):
    for y, ln in ((-.645, .045), (-.615, .065), (-.555, .17), (-.50, .06), (-.45, .10), (-.405, .055), (-.355, .13), (-.305, .06), (-.26, .09), (-.215, .05), (-.17, .065),
                  (-.125, .04)):
        tooth(SKULL, 2, y, ln, -1, 'head', side)
    for y, ln in ((-.585, .045), (-.545, .07), (-.497, .15), (-.445, .055), (-.40, .085), (-.352, .05), (-.31, .095), (-.262, .05), (-.215, .07), (-.165, .04)):
        tooth(JAW, 3, y, ln, 1, 'jaw', side)
for tab, k, up, bone in ((SKULL, 1, -1, 'head'), (JAW, 4, 1, 'jaw')):                    # gums
    pts = [(edge(tab, k, y)[0] + .018, y, edge(tab, k, y)[1] - up * .004 + (.018 if up > 0 else 0)) for y in np.linspace(-.57, -.05, 8)]
    m.add(on_head(tube(pts, .013, sides=5, res=2).paint('#8a2028').tint('#c84a44', lambda v, n: smoothstep(n[:, 2] * up, .0, .8) * .7)), bone, mirror=True)

DIA = [(1, 0), (0, 1), (-1, 0), (0, -1)]
# Heavy brow with its own row of chipped plates, cheekbone, snout ridges.
brow = tube([(.03, -.43, .100), (.095, -.30, .100), (.180, -.175, .128), (.240, -.03, .205), (.27, .13, .31)],
            [(.02, .02), (.045, .034), (.058, .040), (.05, .04), 0], section=DIA, res=4, sharp=30, cap='flat')
m.add(on_head(brow.copy().paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(n[:, 2], .3, .9) * .7).use('stone')), 'head', mirror=True)
bt, BR = tree(brow), Batch('stone', 30)
for k, u in enumerate((.14, .28, .42, .56, .70)):
    c = spline([(.03, -.43, .100), (.095, -.30, .100), (.180, -.175, .128), (.240, -.03, .205), (.27, .13, .31)], 12)
    i = int(u * (len(c) - 1))
    armour(c[i], (.55, -.35, .8), unit(c[max(i - 4, 0)] - c[min(i + 4, len(c) - 1)]), scale_outline(.062 + .02 * math.sin(math.pi * u), .11), thick=.014, bulge=.014, tilt=.02,
           on=bt, to=(BR, HRM), hot=.35, chips=1)
BR.done('head', mirror=True, move=on_head)
chk = tube([(.115, -.36, -.01), (.175, -.2, -.01), (.225, -.05, .02), (.27, .12, .03), (.33, .30, .0)],
           [(.012, .02), (.03, .034), (.045, .045), (.04, .04), 0], section=DIA, res=4, sharp=30, cap='flat')
m.add(on_head(chk.paint(OBS).tint(HIDE_HI, lambda v, n: (1 - smoothstep(v[:, 1], -.35, -.1)) * .6).use('stone')), 'head', mirror=True)


def thorn(pts, r, bone, mirror=True, n=4, c0=OBS_DK, c1=IVORY):
    g = ringed(pts, A([(r, r), (r * .7, r * .7), (0, 0)]), n, sides=7)
    m.add(on_head(g.grad(c0, c1, unit(A(pts[-1], float) - A(pts[0], float))).use('bone')), bone, mirror=mirror)


thorn([(.17, .05, -.12), (.25, .2, -.17), (.285, .40, -.20)], .036, 'jaw', n=6)           # jaw hooks
thorn([(.10, -.02, -.18), (.14, .1, -.25), (.15, .25, -.32)], .032, 'jaw', n=5)
for y, ln in ((-.12, .10), (-.21, .085), (-.29, .07), (-.37, .055), (-.44, .045)):
    x, z = edge(JAW, 1, y)
    thorn([(x, y, z + .012), (x + ln * .30, y + ln * .35, z - ln * .45), (x + ln * .32, y + ln * .95, z - ln * .75)], .012 + ln * .11, 'jaw', n=3)
thorn([(0, -.55, -.15), (0, -.60, -.23), (0, -.56, -.31)], .030, 'jaw', mirror=False)
thorn([(.030, -.50, -.15), (.045, -.52, -.20), (.05, -.48, -.25)], .018, 'jaw')
thorn([(0, -.50, .09), (0, -.54, .18), (0, -.47, .27)], .036, 'head', mirror=False, n=5)  # nose horn
thorn([(0, -.41, .10), (0, -.42, .15), (0, -.37, .20)], .024, 'head', mirror=False, n=3)
thorn([(.20, .03, .06), (.29, .14, .08), (.33, .28, .05)], .026, 'head', n=4)
# Nostrils: flared rims round a live ember.
nr = ring(1, .36, 14, 6).scale(.023, .012, .020).aim((.093, -.575, .038), (.82, -.45, .35), (0, 1, .4))
m.add(on_head(nr.paint(OBS).tint(HIDE, .45)), 'head', mirror=True)
m.add(on_head(ball((.020, .0095, .008), 10, 6).aim((.091, -.574, .037), (.82, -.45, .35), (0, 1, .4)).paint(LAVA).tint(HOT, lambda v, n: smoothstep(n[:, 0], .75, 1)).use(GLOW)), 'head', mirror=True)
# Eyes: long burning slits that run up and back under the brow, in wrinkled lids.
EYE = A([(.108, -.268, .036), (.135, -.215, .064), (.172, -.150, .086), (.196, -.085, .112)])
eye = tube(EYE, [(.004, .004), (.026, .021), (.028, .022), (.004, .004)], sides=10, res=5, sharp=180)
v = eye.v
eye.paint(HOT).tint(EMBER, np.maximum(smoothstep(-v[:, 1], .215, .262), smoothstep(v[:, 1], -.13, -.09)))
m.add(on_head(eye.use(GLOW)), 'head', mirror=True)
pup = ball((.006, .007, .026), 8, 6).aim((.176, -.188, .078), (-.25, -.1, 1), (.8, -.6, .1))
m.add(on_head(pup.paint('#1a0508')), 'head', mirror=True)
for dz, dx, r, c in ((.026, .004, .011, '#4a1018'), (.040, .002, .008, '#2c0c14'), (-.024, .004, .010, '#7a1a20'), (-.038, .006, .008, '#5a121a'), (-.050, .006, .006, '#7a1a20')):
    b = 1 if dz > 0 else -1
    pts = [EYE[0] + (.0, -.02 - .3 * abs(dz), dz * .3), EYE[1] + (dx, 0, dz), EYE[2] + (dx, 0, dz * 1.05), EYE[3] + (0, .02 + .4 * abs(dz), dz * .5)]
    q = []
    for p in pts:
        h = sk_t.find_nearest(Vector(p))
        q.append(A(h[0]) * .55 + A(p) * .45 if abs(dz) < .03 else A(h[0]))
    m.add(on_head(tube(q, [r * .3, r, r, r * .3], sides=5, res=3).paint(c).tint('#b04038', lambda v, n: smoothstep(n[:, 2], .3, .9) * .5)), 'head', mirror=True)
# The crown of five horns, with growth rings.
STAR = [(math.cos(a) * (1 if k % 2 else .84), math.sin(a) * (1 if k % 2 else .84)) for k, a in enumerate(np.linspace(0, 2 * np.pi, 10, endpoint=False))]


def horn(pts, r, mirror):
    n = 11
    p = spline(pts, 10)
    u = np.linspace(0, 1, len(p))
    rr = r * np.interp(u, [0, .33, .66, 1], [1, .84, .52, 0])
    rr = rr * (1 + .13 * (.5 - (u ** .85 * n) % 1.0) * (1 - smoothstep(u, .6, .85)))
    g = forge.tube(p, rr, section=STAR, res=1, sharp=24, twist=60, cap='none')
    ax = unit(A(pts[-1], float) - A(pts[0], float))
    g.grad(OBS_DK, IVORY, ax, lo=A(pts[0]) @ ax + .10).use('bone')
    m.add(on_head(g), 'head', mirror=mirror)
    d = unit(A(pts[1], float) - pts[0])
    c0 = A(pts[0]) + d * .035
    m.add(on_head(ring(r * 1.02, r * .20, 14, 6).aim(c0, d).paint(EMBER).use(GLOW)), 'head', mirror=mirror)
    b = Batch('stone', 30)                               # collar of scales
    for k in range(8):
        e1 = unit(np.cross(d, (0, 1, .3)))
        a = k * math.pi / 4
        rd = e1 * math.cos(a) + np.cross(d, e1) * math.sin(a)
        q = leaf(r * 1.25, r * 1.0, .010, .008, tip=.4, seg=4).aim(c0 - d * r * .55 + rd * r * 1.02, d + rd * .30, rd)
        b.put(q.paint(OBS).tint(OBS_HI, smoothstep((q.v - c0) @ d, -.3 * r, r * .6) * .9))
    b.done('head', mirror=mirror, move=on_head)


horn([(0, .06, .20), (0, .16, .38), (0, .36, .54), (0, .66, .62)], .052, False)
horn([(.10, .07, .19), (.20, .20, .36), (.27, .42, .50), (.27, .74, .60)], .056, True)
horn([(.17, .09, .11), (.33, .20, .18), (.44, .40, .26), (.46, .68, .38)], .046, True)

# ---------------------------------------------------------------- wings
CROSS, RES = 11, 14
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


SCAL = [.24, .24, .24, .26, .30]


class Wing:
    """The left membrane. (i, t, f): panel, 0..1 across it, 0..1 from the root to its ragged free edge."""

    def __init__(s, seed):
        s.rs = np.random.RandomState(seed)
        s.tears = [[(s.rs.uniform(.15, .85), s.rs.uniform(.05, .22), s.rs.uniform(.03, .06)) for _ in range(s.rs.randint(2, 4))] for _ in range(5)]
        s.holes = [(i, s.rs.uniform(.28, .72), s.rs.uniform(.62, .84), s.rs.uniform(.07, .13), s.rs.uniform(.04, .08)) for i in range(4) for _ in range(s.rs.randint(1, 3))]

    def end(s, i, t):
        e = .97 - SCAL[i] * math.sin(math.pi * t) ** .8
        for c, dep, w in s.tears[i]:
            e -= dep * max(0, 1 - abs(t - c) / w) ** .8
        return e - .012 * abs(math.sin(t * 40 + i)) * (0 < t < 1)

    def at(s, i, t, f):
        f = np.atleast_1d(A(f, float))
        u = f * s.end(i, t)
        p = rib_at(i, u) * (1 - t) + rib_at(i + 1, u) * t
        p[:, 1] += .13 * math.sin(math.pi * t) ** .8 * np.sin(np.pi * np.minimum(u * .95, 1)) * (1 if i < 4 else .85)
        w = np.zeros((len(NAMES), len(u)))
        for j, q in ((i, 1 - t), (i + 1, t)):
            rw = rib_w(RIBS[j][1], u)
            for a, b in enumerate(RIBS[j][1]):
                w[NAMES.index(b)] += rw[a] * q
        return p, w

    def sheet(s):
        tt = [(i, k / CROSS) for i in range(5) for k in range(CROSS)] + [(4, 1.0)]
        ff = np.linspace(0, 1, RES + 1) ** .85
        PF = np.stack([np.stack([np.full(RES + 1, i + t), ff], 1) for i, t in tt])            # parameters, bent round the holes
        gone = np.zeros(PF.shape[:2], bool)
        for hi, ht, hf, rt_, rf in s.holes:
            d = (PF - (hi + ht, hf)) / (rt_, rf)
            an, r = np.arctan2(d[..., 1], d[..., 0]), np.linalg.norm(d, axis=2)
            edge_ = 1 + .22 * np.sin(3 * an + hi) + .12 * np.sin(7 * an)
            r = r / edge_
            inside = r < 1
            gone |= inside & (r < .62)
            near = (r >= .62) & (r < 1)
            k = (1 / np.maximum(r, 1e-3))[..., None]
            PF = np.where(near[..., None], (hi + ht, hf) + d * k * (rt_, rf), PF)
        P, WT = np.zeros((*PF.shape[:2], 3)), []
        for a in range(PF.shape[0]):
            row = []
            for b in range(PF.shape[1]):
                x = PF[a, b, 0]
                i = min(int(x + 1e-9), 4) if tt[a][1] > 0 or tt[a][0] == 0 else tt[a][0]
                p, w = s.at(i, min(max(x - i, 0), 1), PF[a, b, 1])
                P[a, b] = p[0]
                row.append(w[:, 0])
            WT.append(row)
        nc = RES + 1
        q = [(a * nc + b, a * nc + b + 1, (a + 1) * nc + b + 1, (a + 1) * nc + b) for a in range(len(tt) - 1) for b in range(RES)
             if not (gone[a, b] or gone[a, b + 1] or gone[a + 1, b + 1] or gone[a + 1, b])]
        used = np.unique(A(q))
        ix = np.full(P.shape[0] * nc, -1)
        ix[used] = np.arange(len(used))
        g = Geo(P.reshape(-1, 3)[used], [tuple(ix[list(f)]) for f in q], sharp=180)
        W_ = A(WT).reshape(-1, len(NAMES))[used].T
        N = g.normals()
        if N[:, 1].mean() > 0:
            g.f, N = [f[::-1] for f in g.f], -N
        cnt = {}
        for f in g.f:
            for a, b in zip(f, f[1:] + f[:1]):
                cnt[(a, b)] = 1
        rim = [(a, b) for a, b in cnt if (b, a) not in cnt]
        k = len(g.v)
        f2 = g.f + [tuple(a + k for a in f[::-1]) for f in g.f] + [(b, a, a + k, b + k) for a, b in rim]
        out = Geo(np.vstack([g.v + N * .006, g.v - N * .006]), f2, sharp=180)
        u = PF[..., 1].reshape(-1)[used]
        x = PF[..., 0].reshape(-1)[used]
        rb, u = np.tile(abs(np.cos(np.pi * x)), 2), np.tile(u, 2)
        torn = np.zeros(k)
        for a, b in rim:
            torn[a] = 1
        out.paint('#4a0c18').tint('#8c1620', smoothstep(u, .15, .55)).tint('#e2481c', smoothstep(u, .5, .85)).tint('#ff9a35', smoothstep(u, .78, .99))
        out.tint('#3a0a16', smoothstep(rb, .6, 1.0) * .75 * (1 - .5 * smoothstep(u, .7, 1)))
        out.mottle('#5a0f1a', scale=5, amount=.4, seed=5).mottle('#c8381c', scale=9, amount=.25, seed=9)
        out.tint('#ffc05a', np.tile(torn, 2) * .7 * smoothstep(u, .4, .8))
        out.w = ('custom', NAMES, np.hstack([W_, W_]))
        return out.surface('membrane', .8)

    def veins(s):
        """Branching vessels, raised on both faces."""
        gs, ws = [], []

        def run(i, t0, f0, t1, f1, r0, depth):
            k = max(4, int(abs(f1 - f0) * 10 + abs(t1 - t0) * 6))
            tt = t0 + (t1 - t0) * np.linspace(0, 1, k) ** .75
            ff = f0 + (f1 - f0) * np.linspace(0, 1, k)
            tt[1:] += s.rs.uniform(-.018, .018, k - 1)
            ff[1:-1] += s.rs.uniform(-.012, .012, k - 2)
            tt, ff = np.clip(tt, .005, .995), np.clip(ff, .01, .97)
            for hi, ht, hf, rt_, rf in s.holes:                    # stop at a hole
                bad = np.nonzero((hi == i) & (((tt - ht) / rt_) ** 2 + ((ff - hf) / rf) ** 2 < 1.5))[0]
                if len(bad):
                    tt, ff = tt[:bad[0]], ff[:bad[0]]
            if len(tt) < 3:
                return
            pw = [s.at(i, a, b) for a, b in zip(tt, ff)]
            p, w = A([q[0][0] for q in pw]), A([q[1][:, 0] for q in pw])
            r = np.linspace(r0, .0035, len(p))
            g = forge.tube(p, r, sides=3, res=1, cap='none', sharp=180, up=(0, 1, 0))
            g.paint('#4a0d16').tint('#a8301a', np.repeat(smoothstep(ff, .4, .9), 3) * .85)
            gs.append(g)
            ws.append(np.repeat(w, 3, axis=0).T)
            if depth < 2:
                for a in range(1, len(tt) - 1):
                    if s.rs.rand() < (.34 if depth == 0 else .16):
                        sg = s.rs.choice([-1, 1])
                        run(i, tt[a], ff[a], tt[a] + sg * s.rs.uniform(.08, .20), min(ff[a] + s.rs.uniform(.12, .28), .96), r0 * .6, depth + 1)
        for i in range(5):
            for side in (0, 1):
                for f0 in ((.12, .34, .58) if i < 4 else (.15, .45)):
                    f0 += s.rs.uniform(-.05, .05)
                    t1 = s.rs.uniform(.30, .48)
                    run(i, side, f0, t1 if side == 0 else 1 - t1, min(f0 + s.rs.uniform(.32, .5), .96), .0125 - .004 * f0, 0)
        b = Batch('skin', 180)
        b.gs = gs
        g = b.geo()
        g.w = ('custom', NAMES, np.hstack(ws))
        return g


    def root_scales(s):
        """The scaled hide of the back runs out onto the innermost panel, thinning towards the edge."""
        b, ws, pt = Batch('skin', 180), [], lambda t, u: s.at(4, t, u)[0][0]
        for k, u in enumerate((.05, .17, .29, .41, .53, .65)):
            for t in (np.arange(4) + .5 + .5 * (k % 2)) / 4.6 * .62 + .38:
                if s.rs.rand() < (k - 2) * .16:
                    continue
                q, w_ = s.at(4, t, u)
                q = q[0]
                x, z = pt(min(t + .04, 1), u) - pt(max(t - .04, 0), u), pt(t, max(u - .04, 0)) - pt(t, u + .04)
                w = np.linalg.norm(pt(min(t + .067, 1), u) - pt(max(t - .067, 0), u)) * 1.25 * (1 - .08 * k)
                z, n = unit(z), unit(np.cross(z, x))
                n = n if n[1] > 0 else -n
                x = np.cross(-n, z)
                g = scale_geo(w, w * 1.35, A(forge.rgb(HIDE)) * (1 - .10 * k) * s.rs.uniform(.85, 1.1), .24)
                lo = (.30 * w - g.v[:, 2]) / w
                g.v = q + g.v[:, :1] * x + g.v[:, 2:] * z + n * (-g.v[:, 1:2] + .010 + .16 * w * lo[:, None])
                b.gs.append(g)
                ws.append(np.repeat(w_[:, :1], len(g.v), axis=1))
        g = b.geo()
        g.w = ('custom', NAMES, np.hstack(ws))
        return g


for seed, flip in ((11, False), (23, True)):
    wg = Wing(seed)
    for g in (wg.sheet(), wg.veins(), wg.root_scales()):
        m.add(g.mirrored() if flip else g)

RB = Batch('skin', 60)
for i, (c, bs) in enumerate(RIBS[:5]):
    pts, n = list(c), len(c)
    cv, cd = RC[i]
    u = np.linspace(0, 1, 25 if i < 4 else 13)
    p = rib_at(i, u)
    r = np.interp(u, [0, 1], [.050 if i < 4 else .042, .017])
    for j in range(1, n - 1):                             # joints swell
        r = r * (1 + .38 * np.exp(-((u - j / (n - 1)) / .035) ** 2))
    g = forge.tube(p, r, sides=6, res=1, cap='none').surface('scales', .4)
    uu = np.repeat(u, 6)
    g.paint(OBS).tint(HIDE_DK, .3).tint('#a02a1c', smoothstep(uu, .6, 1) * .6)
    g.w = ('custom', bs, rib_w(bs, uu))
    m.add(g, mirror=True)
    d = unit(pts[-1] - pts[-2])
    claw(pts[-1] - d * .02, d, (0, .35, -.6), .24, .030, bs[-1], cuff=False)
    rt_ = tree(g)
    pb = Batch('stone', 34)
    ats = []
    front_ = unit(np.cross(d, (0, 1, 0))) * (1 if i else 1)
    for k, a in enumerate(np.arange(.05, .93, .09 if i == 0 else .125)):
        q = rib_at(i, [a, min(a + .02, 1)])
        ax = unit(q[1] - q[0])
        w = np.interp(a, [0, 1], [.105, .045])
        g2 = slab(scale_outline(w, w * 1.7), .012, .012, CHEAP, 34)
        h = rt_.ray_cast(Vector(q[0]), Vector(unit(A([0, -1, 0]) - ax * -ax[1])), .2)
        lay(g2, A(h[0]), unit(A([0, -1, 0]) - ax * -ax[1]), -ax, .008, .016, rt_, reach=.06)
        g2.paint(OBS).tint(OBS_HI, .55 * (g2.t < .97))
        g2.w = ('custom', bs, np.repeat(rib_w(bs, a), len(g2.v), axis=1))
        m.add(g2.use('stone'), mirror=True)
    for j in range(1, n - 1):                             # a hook and a knuckle plate at every joint
        t_ = unit(pts[j + 1] - pts[j - 1])
        fw = unit(A([0, -1, 0]) + t_ * t_[1])
        up = unit(np.cross(t_, fw))
        up = up if up[2] + up[0] > 0 else -up
        r0 = .058 - .010 * j
        b_ = bs[min(j, len(bs) - 1)]
        spike(pts[j], fw + up * .7, .17 - .025 * j, r0 * .62, r0 * .55, up * .3 + t_, mirror=True, bone=b_, sink=0)
        kp = slab(scale_outline(r0 * 2.4, r0 * 3.0), .016, .02, FLAT, 34)
        kp.paint(OBS).tint(OBS_HI, .7 * (kp.t < .97))
        kp.v = (kp.v @ A([np.cross(-fw, -t_), -fw, -t_])) + pts[j] + fw * r0 * 1.02
        m.add(kp.use('stone'), b_, mirror=True)
# Wrist: a cluster of hooked claws and a knuckle plate.
m.add(ball((.085, .075, .085), 12, 9).move(*W).paint(OBS).use('stone', 30), 'wing2.L', mirror=True)
for d, lean, ln in (((-.25, -.35, 1), (-.2, -.9, .1), .42), ((.35, -.45, .9), (.5, -.8, 0), .27), ((-.75, -.3, .5), (-.6, -.7, 0), .2)):
    spike(W, d, ln, .034 + .045 * ln, .03 + .04 * ln, lean, mirror=True, bone='wing2.L', sink=.0, ribs=3, cuff=ln > .3)
for tt, w in ((.12, .19), (.32, .185), (.52, .17), (.72, .15)):
    armour(E * (1 - tt) + W * tt, (-.2, -1, .15), unit(W - E), scale_outline(w, .22), thick=.03, bulge=.028, tilt=.03, rim=.01, mirror=True, chips=2, carve=tt < .6)
for tt, w in ((.88, .20), (.64, .23), (.40, .25)):
    armour(S * (1 - tt) + E * tt, (-.1, -.6, .8), unit(S - E), scale_outline(w, .26), thick=.032, bulge=.03, tilt=.035, rim=.011, mirror=True, chips=2, carve=True)

# ---------------------------------------------------------------- tail blade
tp, td = TAIL[-1], unit(TAIL[-1] - TAIL[-2])
half = [(.03, -.08), (.07, .02), (.21, -.04), (.135, .12), (.155, .17), (.185, .25), (.15, .29), (.13, .36), (.085, .40), (.07, .47), (0, .68)]
o = A(half + [(-x, z) for x, z in half[-2::-1]])
bl2 = extrude(o, thick=.05, bevel=0)
k = len(o)
core_o = np.stack([o[:, 0] * .55, .06 + (o[:, 1] - .06) * .74], 1)       # sharpened: thick spine, thin edges
v, f = [], []
for sy in (-1, 1):
    v += [(x, sy * .004, z) for x, z in o] + [(x, sy * .034, z) for x, z in core_o] + [(0, sy * .044, z) for _, z in core_o]
for a in (0, 3 * k):
    for j in range(k):
        j2 = (j + 1) % k
        for l in (0, k):
            q = (a + l + j, a + l + j2, a + l + k + j2, a + l + k + j)
            f.append(q if a == 0 else q[::-1])
f += [(j, 3 * k + j, 3 * k + (j + 1) % k, (j + 1) % k) for j in range(k)]
bl2 = Geo(v, f, sharp=25)
t_ = A(([1.0] * k + [.5] * k + [.0] * k) * 2)
bl2.paint(OBS).tint(OBS_HI, (t_ == .5) * .8).tint(IVORY, (t_ == 1) * .9)
parts = [bl2.use('bone')]
for sy in (-1, 1):                                                        # engraved molten lines
    for pts, r in (([(0, .02), (0, .22), (0, .55)], .012), ([(0, .10), (.05, .17), (.085, .27)], .007), ([(0, .22), (.04, .29), (.055, .38)], .006),
                   ([(0, .03), (.06, .055), (.12, .02)], .007)):
        g = tube([(x, sy * (.046 - .19 * x), z) for x, z in pts], [r, r, .002], sides=4, res=4, up=(0, 1, 0), cap='none').paint(EMBER).tint(HOT, lambda v, n: 1 - smoothstep(abs(v[:, 0]), 0, .03))
        parts.append(g.use(GLOW))
        if pts[1][0]:
            parts.append(g.copy().scale(-1, 1, 1))
for g in parts:
    m.add(g.aim(tp - td * .02, td, (1, 0, 0)), 'tail8')
for a in (0, 90, 180, 270):
    e1, e2 = A([1, 0, 0]), np.cross(td, (1, 0, 0))
    rd = e1 * math.cos(math.radians(a + 45)) + e2 * math.sin(math.radians(a + 45))
    spike(tp - td * .05 + rd * .02, rd + td * .6, .16, .022, .02, td, bone='tail8', ribs=3)

for b, mir in ((PLATES, True), (RIMS, True), (PLATES_C, False), (RIMS_C, False)):
    b.done(mirror=mir)

# ---------------------------------------------------------------- cracks and scars
SF = Surface([g for g in m.parts if g.mat in ('stone', 'skin') and not g.fx])
rs = np.random.RandomState(5)
for k, a in enumerate(np.arange(0, 360, 30)):
    d = A([math.cos(math.radians(a)), 0, math.sin(math.radians(a))])
    crack(SF, HEART + d * (.13, 1, .24) + (0, .02, 0), d, (d[0] * .25, -1, .05), rs.uniform(.20, .36), .010, rs)
for sx in (1, -1):
    for p, d, n, ln in (((.66, -.10, 1.86), (.4, 0, -1), (.8, -.5, .3), .26), ((.55, -.25, 1.05), (-.3, 0, -1), (.7, -.7, .1), .30), ((.62, .10, 1.10), (.2, .5, -1), (1, 0, .1), .30),
                        ((1.05, -.05, 1.52), (0, -1, -.2), (.9, 0, .4), .22), ((.16, .30, 2.5), (.3, 0, -1), (1, .3, 0), .3), ((.34, .15, 1.5), (0, .3, -1), (1, -.1, 0), .3),
                        ((.62, -.06, .72), (0, .8, -.6), (1, -.4, 0), .2), ((.12, .95, .75), (0, 1, -.4), (1, 0, .4), .35), ((.10, 1.6, .50), (0, 1, 0), (1, 0, .4), .3)):
        crack(SF, A(p) * (sx, 1, 1), A(d) * (sx, 1, 1), unit(n) * (sx, 1, 1), ln * rs.uniform(.8, 1.2), .008, rs)
for p, d, n, ln, w in (((.40, -.36, 1.02), (.5, 0, -1), (.4, -1, .2), .26, .012), ((.45, -.34, 1.05), (.5, 0, -1), (.4, -1, .2), .22, .010),
                       ((-.34, -.36, 1.10), (-.8, 0, -.6), (-.3, -1, .2), .24, .013), ((-.72, -.12, 1.72), (-.3, 0, -1), (-.5, -1, .2), .16, .010),
                       ((-.66, -.13, 1.75), (-.3, 0, -1), (-.5, -1, .2), .17, .010), ((.13, -.10, 2.42), (.3, 0, -1), (1, -.4, 0), .22, .011)):
    scar(SF, p, d, unit(n), ln, w, rs)
for x in (0, .05, .1):                                                     # three gouges across the breastplate, right side
    scar(SF, (-.17 - x, -.42, 1.93 - x * .4), (-.35, 0, -1), unit((-.3, -1, .1)), .30 - x, .009, rs, c='#c89aa2')
scar(SF, hd((-.12, -.36, .10)), Rh @ A([-.5, .9, -.2]), Rh @ unit([-.7, 0, .7]), .17, .008, rs)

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
fxbone('fx_dome', (0, -.30, .02), 'root')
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
    n = len(pts)
    g = tube(pts, [w * q for q in (.12, .55, .95, 1.0, .95, .8, .62, .4, .12)], sides=5, res=2, cap='none', sharp=180)
    t = np.repeat(np.linspace(0, 1, len(g.v) // 5), 5)
    g.col[:, :3] = mix(c0, c1, smoothstep(g.normals()[:, 2], -.3, .8))
    g.col[:, 3] = a * smoothstep(t, 0, .45)
    return g


# The breath, from the outside in: dark smoke, orange, yellow, white core, spiral sparks.
fx_add(jet(5, .30, .44, 260, '#8a1408', '#ff5a12', .80, .25, res=2), 'fx_orange')
for i in range(16):
    t, a = .08 + .055 * i, i * 2.4
    r = .44 * np.interp(t, [0, .3, .62, .85, 1], [.2, .56, .78, 1.0, .6]) * .8
    rd = A([math.cos(a), 0, math.sin(a)])
    fx_add(flame(MO + rd * r + (0, -t * BEAM, 0), rd * .55 + (0, -1, 0), .45 + .55 * t, .07 + .07 * t, rd * .6 + (0, .55, 0), '#ff8a1c', '#c81e08', .95, .3), 'fx_orange')
fx_add(jet(4, .26, .29, -320, '#ff9a1e', '#ffd84a', .95, .5, .97, res=2), 'fx_yellow')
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
# Defence: a dome of glowing shards, a ground ring and a burst where the blow lands.
DC = A([0, -.30, .9])
for lat in (8, 30, 52, 72):
    k = int(round(15 * math.cos(math.radians(lat)))) + 2
    for i in range(k):
        az = -100 + 200 * (i + .5 * (lat in (30, 72))) / (k - 1 + .5)
        if abs(az) > 101:
            continue
        a, b = math.radians(az), math.radians(lat)
        n = A([math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)])
        w = 200 / (k - 1) * math.pi / 180 * math.cos(b) * 1.75 * .46
        o = A([(-w, .02), (-w * .5, .26), (w * .5, .26), (w, -.02), (w * .5, -.26), (-w * .5, -.26)])
        for sc, c, al in ((1, '#ff5a14', .22), (.86, '#ffb84a', .10)):
            q = o * sc
            rim = np.vstack([q, q * .82])
            g = Geo(np.stack([rim[:, 0], np.zeros(12), rim[:, 1]], 1), [(j, (j + 1) % 6, 6 + (j + 1) % 6, 6 + j) for j in range(6)] if sc == 1 else [tuple(range(6))], sharp=180)
            g.paint(c)
            g.col[:, 3] = ([.95] * 6 + [.15] * 6) if sc == 1 else al
            fx_add(g.aim(DC + n * A([1.75, 1.45, 1.75]), (0, 0, 1) - n * n[2] if lat < 80 else (0, 1, 0), n), 'fx_dome')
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
k20, _, _ = pose({'hips': dict(rot=(-20, 0, -7), loc=(0, .13, .05)), 'tail1': (15, 0, 0), 'tail2': (8, 0, 0), 'tail4': (3, 0, 0), 'spine': (-7, 0, 2), 'chest': (-12, 0, 5), 'breast': dict(scale=(1.22, 1.26, 1.22))}, {**rear, **WIDE, **RB})
def hold(j=0, big=1.32):
    """Breath held to bursting; j shakes it."""
    return pose({'hips': dict(rot=(-24, 0, -7), loc=(0, .17, .06)), 'tail1': (19, 0, 0), 'tail2': (10, 0, 0), 'tail4': (4, 0, 0), 'spine': (-8, 0, 2), 'chest': (-14 + 1.6 * j, 1.2 * j, 5),
                 'breast': dict(scale=(big, big * 1.03, big))},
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
for i in range(11):
    t, a = .16 + .08 * i, i * 2.4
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
fl_ = ((32, .45, .35), (34, 1.15, 1), (36, .92, 1), (38, 1.10, 1.02), (40, .94, 1), (42, 1.08, 1.02), (44, .93, 1), (46, 1.02, 1), (49, .30, 1.0))
fxk(K, 'fx_white', [(f, (w, l * LB, w)) for f, w, l in fl_])
fxk(K, 'fx_yellow', [(f, (w * .98, l * LB, w * .98), (0, 0, 0), (0, 40 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_orange', [(f + (1 if f > 34 else 0), (w * 1.0, l * LB * .99, w), (0, 0, 0), (0, -34 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_spiral', [(f, (w, l * LB, w), (0, 0, 0), (0, 62 * i, 0)) for i, (f, w, l) in enumerate(fl_)])
fxk(K, 'fx_smoke', [(33, (.6, .6, .6)), (37, (.95, .95, .95)), (46, (1.05, 1.0, 1.05), (0, 0, .08)), (50, (1.05, 1.0, 1.05), (0, 0, .20)), (54, (.4, .8, .4), (0, 0, .40))])
for i, f in ((1, 33), (2, 38), (3, 43)):
    fxk(K, f'fx_ring{i}', [(f, .45), (f + 3, 1.0, (0, -1.9, 0)), (f + 6, 1.7, (0, -4.2, 0))])
fxk(K, 'fx_scorch', [(32, .4), (34, .95), (37, 1.05), (40, .9), (43, 1.05), (46, .95), (52, .85), (60, (.6, .25, .6)), (66, (.4, .06, .4))])
fxk(K, 'fx_puff1', [(51, .4), (55, 1.2, (0, -.12, .16)), (61, 1.9, (.10, -.20, .62)), (65, .5, (.12, -.2, .9))])
fxk(K, 'fx_puff2', [(55, .4), (60, 1.2, (-.05, -.16, .22)), (66, 1.8, (-.12, -.2, .72)), (70, .5, (-.12, -.2, 1.0))])
fxk(K, 'fx_puff3', [(60, .4), (64, 1.0, (.03, -.12, .16)), (69, 1.5, (.08, -.18, .55)), (72, .5, (.1, -.2, .75))])
fxk(K, 'fx_ash1', [(31, .5, (0, -.2, -.3)), (40, 1.1, (0, 0, .1)), (55, 1.15, (0, .1, .55)), (68, .6, (0, .1, 1.0))])
whip = [dict(bones=tail, axis='z', amp=11, cycles=1.5, lag=.10), dict(bones=tail, axis='x', amp=5, cycles=2, lag=.12)]
m.clip('attack', 75, K, wave=whip, hit=34,
       ik={'foot.L': {0: (0, 0, 0), 27: (0, 0, 0), 30: (0, -.14, .12), 33: (0, -.26, 0), 54: (0, -.26, 0), 59: (0, -.13, .09), 64: (0, 0, 0)}})

# ---------------------------------------------------------------- defend: the wings close like a furnace door
FOLD = {'wing1.L': (.62, -.52, .30), 'wing2.L': (-.62, -.66, .42), 'f11.L': (-.46, -.36, -.80), 'f12.L': (-.24, -.04, -.97), 'f13.L': (-.04, .14, -.98),
        'f21.L': (-.10, -.36, -.92), 'f22.L': (-.05, -.02, -.99), 'f23.L': (-.02, .16, -.98), 'f31.L': (.20, -.24, -.95), 'f32.L': (.12, .02, -1), 'f33.L': (.08, .42, -.90),
        'f41.L': (.46, -.02, -.88), 'f42.L': (.28, .12, -.95), 'f43.L': (.16, .50, -.85), 'spur.L': (.22, .02, -.96)}
FOLDS = {**FOLD, **mir(FOLD), 'wing1.R': (-.66, -.42, .30), 'wing2.R': (.60, -.62, .42), 'f11.R': (.42, -.22, -.86)}
TUCK = {'neck1': (0, .30, .95), 'neck2': (0, .10, 1), 'neck3': (0, -.45, .9), 'neck4': (0, -.86, .52), 'neck5': (0, -1, .10), 'head': pitch(-3), 'jaw': pitch(3)}
GUARD = sides({'arm1.L': (.62, -.10, -.78), 'arm2.L': (-.62, -.62, .20), 'hand.L': (-.75, -.25, .55)})
d6, _, _ = pose({'hips': dict(rot=(-5, 0, 0), loc=(0, .03, .0)), 'chest': (-6, 0, 0)}, {**WIDE, 'head': pitch(-4), 'jaw': pitch(16)}, **both('arm1', -10, -10, 0))
low = {'hips': dict(rot=(7, 0, -7), loc=(0, .10, -.20)), 'spine': (8, 0, 4), 'chest': (9, 0, 6)}
d12, _, _ = pose(low, {**FOLDS, **TUCK, **GUARD})
d15, _, _ = pose({**low, 'hips': dict(rot=(5, 0, -7), loc=(0, .10, -.17))}, {**FOLDS, **TUCK, **GUARD})
d25, _, _ = pose(low, {**FOLDS, **TUCK, **GUARD})
jolt = {b: tuple(unit(v) + (0, .09, -.02)) if b.startswith(('f', 'wing', 'spur')) else v for b, v in FOLDS.items()}
d28, _, _ = pose({'hips': dict(rot=(-3, 0, -9), loc=(0, .27, -.26)), 'spine': (10, 0, 4), 'chest': (12, 0, 6)}, {**jolt, **TUCK, 'neck2': (0, .35, .95), 'head': pitch(6), 'jaw': pitch(24), **GUARD})
d34, _, _ = pose({**low, 'hips': dict(rot=(8, 0, -7), loc=(0, .06, -.19))}, {**FOLDS, **TUCK, **GUARD})
d46, _, _ = pose(low, {**FOLDS, **TUCK, **GUARD})
d53, _, _ = pose({'hips': dict(rot=(-8, 0, 0), loc=(0, .0, .02)), 'spine': (-3, 0, 0), 'chest': (-7, 0, 0), 'breast': dict(scale=1.1)},
                 {**WIDE, 'neck1': (0, .5, .86), 'neck2': (0, .25, .97), 'neck3': (0, -.3, .95), 'neck4': (0, -.8, .6), 'neck5': (0, -1, .1), 'head': pitch(-5), 'jaw': pitch(26)}, **both('arm1', -8, -14, 0), **both('arm2', -10, 0, 0))
K = {5: d6, 12: d12, 15: d15, 25: d25, 28: d28, 34: d34, 45: d46, 53: d53}
fxk(K, 'fx_dome', [(9, .3), (13, 1.06), (16, 1.0), (24, 1.02), (27, 1.0), (28, 1.12), (30, .93), (34, 1.02), (43, 1.0), (47, .4)])
fxk(K, 'fx_halo', [(8, .4), (13, 1.05), (18, 1.0, (0, 0, 0), (0, 0, 20)), (27, 1.0, (0, 0, 0), (0, 0, 50)), (29, 1.22, (0, 0, 0), (0, 0, 60)), (34, 1.0, (0, 0, 0), (0, 0, 80)), (43, 1.0, (0, 0, 0), (0, 0, 110)), (48, 1.35, (0, 0, 0), (0, 0, 130)), (50, (1.5, .05, 1.5), (0, 0, 0), (0, 0, 135))])
fxk(K, 'fx_burst', [(27, .5), (29, 1.15), (31, 1.35), (34, .3)])
fxk(K, 'fx_ash1', [(26, .5, (0, -.2, -.2)), (32, 1.2, (0, 0, .2)), (44, 1.3, (0, 0, .7)), (54, .6, (0, 0, 1.1))])
fxk(K, 'fx_heart', [(48, .3), (52, 1.1), (55, .8), (58, .2)])
m.clip('defend', 62, K, wave=[dict(bones=tail, axis='z', amp=9, cycles=1.5, lag=.10)], guard=(12, 45))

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
    m.finish(ao=.48, card=dict(clip='attack', frame=34, yaw=38, pitch=4))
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
