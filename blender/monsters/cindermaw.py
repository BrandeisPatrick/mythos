"""Cindermaw, Caldera Wyrm: a towering armoured dragon with a furnace in its chest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

# ---------------------------------------------------------------- palette
OBS, OBS_HI, OBS_DK = '#2c1a26', '#6b3a48', '#150b12'
HIDE, HIDE_HI, HIDE_DK = '#96191f', '#d23a2a', '#3a0f1a'
BELLY, BELLY_DK = '#d8602c', '#7a1c1c'
HOT, EMBER, LAVA = '#ffe27a', '#ff7a1f', '#e8330c'
IVORY = '#f6d9a8'
GLOW = 'glow:#ff6a1f'
A = np.array


def tube(path, r, **kw):
    """forge.tube, but numbers and (side, up) pairs may be mixed in r."""
    if not np.isscalar(r):
        r = [(q, q) if np.isscalar(q) else tuple(q) for q in r]
    return forge.tube(path, r, **kw)


_tint = Geo.tint
Geo.tint = lambda s, c, mask: _tint(s, c, np.full(len(s.v), float(mask)) if np.isscalar(mask) else mask)


class Wyrm(Monster):
    """Monster plus hand-made weights: g.w = ('custom', bone names, array bones x vertices)."""

    def add(s, geo, bone=None, **kw):
        n = len(s.parts)
        super().add(geo, bone, **kw)
        for g in s.parts[n:]:
            f = sys._getframe(1)
            while f.f_code.co_name != '<module>':
                f = f.f_back
            g.src = f.f_lineno

    def _weights(s, g):
        if g.w[0] != 'custom':
            return super()._weights(g)
        return {n: g.w[2][i] for i, n in enumerate(g.w[1]) if g.w[2][i].max() > 0.004}


m = Wyrm('cindermaw', 'Cindermaw, Caldera Wyrm', attribute='FIRE', type='Dragon', level=8, atk=2900, defense=2300,
         accent='#ff6a1f',
         lore='It slept in the throat of a dead volcano until its heartbeat woke the mountain. '
              'Every breath it holds is an eruption waiting for a name.')

# ---------------------------------------------------------------- skeleton
NECK = A([(0, .02, 2.16), (0, .14, 2.40), (0, .17, 2.65), (0, .09, 2.88), (0, -.06, 3.03), (0, -.24, 3.08)])
TAIL = A([(0, .32, 1.12), (0, .66, .88), (0, 1.02, .67), (0, 1.40, .52), (0, 1.78, .44), (0, 2.14, .45),
          (0, 2.47, .55), (0, 2.76, .72), (0, 3.0, .95)])
HEAD = NECK[-1]
S, E, W = A([.24, .34, 2.10]), A([.82, .55, 2.60]), A([1.22, .32, 3.20])       # wing shoulder, elbow, wrist
FING = [A([W, (1.74, .30, 3.47), (2.22, .40, 3.36), (2.62, .60, 2.98)]),
        A([W, (1.80, .42, 2.98), (2.28, .52, 2.56), (2.56, .72, 1.98)]),
        A([W, (1.60, .46, 2.68), (1.90, .56, 2.08), (2.02, .76, 1.46)]),
        A([W, (1.33, .50, 2.58), (1.42, .60, 1.98), (1.36, .80, 1.40)])]
SPUR = A([E, (.86, .74, 1.95), (.78, .86, 1.30)])
FLANK = A([S, (.24, .40, 1.75), (.2, .42, 1.32)])
SH, EL, WR = A([.50, -.02, 2.0]), A([.88, .16, 1.64]), A([.94, -.32, 1.44])     # arm
HIP, KNEE, HOCK, BALL = A([.30, .14, 1.20]), A([.52, -.26, .84]), A([.54, .24, .42]), A([.56, -.10, .11])
HANDV = A([-.10, -.80, -.50]) / np.linalg.norm([-.10, -.80, -.50])

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .16, 1.15), (0, .12, 1.42), 'root')
m.bone('spine', (0, .12, 1.42), (0, .06, 1.75), 'hips')
m.bone('chest', (0, .06, 1.75), NECK[0], 'spine')
m.bone('breast', (0, -.02, 1.92), (0, -.36, 1.92), 'chest')
neck = m.chain('neck', NECK, 'chest')
HP, HS = 8, .92                                     # head pitch and size
Rh = A(Euler((math.radians(HP), 0, 0)).to_matrix())
hd = lambda p: HEAD + Rh @ (A(p, float) * HS)       # head space (nose = -Y) -> model space
m.bone('head', HEAD, hd((0, -.6, 0)), 'neck5')
m.bone('jaw', hd((0, .04, -.05)), hd((0, -.56, -.12)), 'head')
tail = m.chain('tail', TAIL, 'hips')
m.chain('leg', [HIP, KNEE, HOCK], 'hips', '.L')
m.bone('foot.L', HOCK, BALL, 'leg2.L')
m.bone('toe.L', BALL, BALL + A([.01, -.36, -.05]), 'foot.L')
m.chain('arm', [SH, EL, WR], 'chest', '.L')
m.bone('hand.L', WR, WR + HANDV * .17, 'arm2.L')
m.bone('claw.L', WR + HANDV * .17, WR + HANDV * .42, 'hand.L')
m.bone('wing1.L', S, E, 'chest')
m.bone('wing2.L', E, W, 'wing1.L')
for i, f in enumerate(FING):
    m.chain('f%d' % (i + 1), f, 'wing2.L', '.L')
m.bone('spur.L', SPUR[0], SPUR[2], 'wing1.L')
m.mirror_bones()

# How thick the body is round each bone, so that weights follow the volume and not only the distance.
FAT = {'hips': .30, 'spine': .30, 'chest': .42, 'neck1': .24, 'neck2': .21, 'neck3': .19, 'neck4': .17, 'neck5': .16,
       'head': .15, 'leg1': .21, 'leg2': .13, 'foot': .10, 'toe': .11, 'arm1': .13, 'arm2': .11, 'hand': .09,
       'wing1': .10, 'wing2': .075, **{f'tail{i + 1}': .26 - .028 * i for i in range(8)}}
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
    br = smoothstep(-p[:, 1], .02, .26) * smoothstep(p[:, 2], 1.55, 1.8) * (1 - smoothstep(p[:, 2], 2.12, 2.36)) \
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


# ---------------------------------------------------------------- body: one hide
def T(path, r, **kw):
    return tube(path, r, sides=kw.pop('sides', 14), **kw)


torso = [T([(0, .26, .98), (0, .19, 1.22), (0, .10, 1.50), (0, .02, 1.80), (0, .0, 2.05), (0, .08, 2.30)],
           [(.22, .20), (.30, .27), (.27, .25), (.40, .34), (.40, .32), (.22, .23)], sides=20),
         T(np.vstack([[(0, .0, 2.0)], NECK]), [.30, .255, .21, .182, .165, .152, .13], sides=16),
         T(np.vstack([[(0, .16, 1.24)], TAIL]), [.27, .245, .205, .172, .142, .115, .09, .068, .05, .03], sides=14)]
limbs = []
for q in (1, -1):
    X = A([q, 1, 1])
    limbs += [
        ball((.25, .17, .21)).rot(0, 0, q * 14).move(q * .20, -.23, 1.96),                              # pectorals
        T([X * (.2, .1, 2.08), X * (.44, .0, 2.06), X * (.62, .03, 1.92), X * EL], [.16, .185, .165, .105]),    # upper arm
        T([X * EL, X * (.93, .0, 1.58), X * (.95, -.18, 1.5), X * WR], [.10, .125, .10, .072]),
        T([X * (.10, .22, 1.9), X * (.20, .32, 2.08), X * (.5, .46, 2.34), X * E], [.15, .15, .115, .078]),     # wing arm
        T([X * E, X * (1.0, .45, 2.88), X * W], [.078, .085, .05]),
        T([X * (.18, .12, 1.28), X * HIP, X * (.44, -.1, 1.02), X * KNEE], [.22, .27, .235, .15]),               # thigh
        T([X * KNEE, X * (.56, .0, .67), X * HOCK], [.145, .15, .078]),                                          # calf
        T([X * HOCK, X * (.55, .06, .24), X * BALL], [.085, .08, .10]),
    ]
    for tip, r in (((.35, -.44, .06), .072), ((.57, -.54, .06), .08), ((.79, -.42, .06), .07)):
        t = A(tip)
        limbs.append(T([X * (BALL + (0, .04, .0)), X * (BALL * .45 + t * .55 + (0, 0, .055)), X * t], [.09, .088, r], sides=10))
body = fuse(torso + limbs, voxel=.034, smooth=4, tris=12500, sharp=180)
body.v[:, 2] = np.maximum(body.v[:, 2], 0.0)
bvh = BVHTree.FromPolygons([tuple(p) for p in body.v], body.f)

nrm = body.normals()
body.paint(HIDE)
bv = body.v
back = smoothstep(nrm[:, 1] + .35 * nrm[:, 2], -.1, .75)
body.tint(HIDE_HI, smoothstep(-nrm[:, 1] - .1 * nrm[:, 2], .25, .95) * .55)
body.tint(HIDE_DK, back * .85)
body.tint(OBS, smoothstep(bv[:, 2], .75, .25) * (bv[:, 1] < .6) * .9 if False else (1 - smoothstep(bv[:, 2], .18, .8)) * (bv[:, 1] < .62) * .85)
body.tint(OBS, smoothstep(abs(bv[:, 0]), .72, .95) * (bv[:, 1] < .22) * (bv[:, 2] < 1.9) * .85)
body.tint(OBS, smoothstep(bv[:, 1], 1.0, 2.4) * .85)
body.mottle(HIDE_DK, scale=6, amount=.45, seed=3)
m.add(flesh(body))


# ---------------------------------------------------------------- placing things on the hide
def unit(v):
    v = A(v, float)
    return v / np.linalg.norm(v)


def out_from(c, d):
    """The hide as seen from inside: point and normal where a ray from c along d leaves the body."""
    h = bvh.ray_cast(Vector(c), Vector(unit(d)), 1.2)
    if h[0] is None:
        h = bvh.find_nearest(Vector(c))
    return A(h[0]), A(h[1])


def lay(g, c, n, up, lift=.0, tilt=.0, wrap=1.0):
    """Shrink a plate (XZ plane, front -Y) onto the hide at c, facing n, its top towards `up`.
    tilt raises the bottom edge, so that a row of plates overlaps like roof tiles."""
    n = unit(n)
    z = unit(A(up, float) - n * np.dot(up, n))
    x = np.cross(-n, z)
    zz = g.v[:, 2]
    low = (zz.max() - zz) / max(np.ptp(zz), 1e-6)
    out = []
    for (vx, vy, vz), lo in zip(g.v, low):
        p = c + x * vx + z * vz
        h = bvh.ray_cast(Vector(p + n * .22), Vector(-n), .5)
        q, qn = (A(h[0]), A(h[1])) if h[0] is not None else (p - n * .03, n)
        q = p * (1 - wrap) + q * wrap
        qn = unit(qn * .5 + n)
        out.append(q + qn * (-vy + lift + tilt * lo))
    g.v = A(out)
    return g


def scale_outline(w, h):
    return [(-.5 * w, .30 * h), (-.2 * w, .44 * h), (.2 * w, .44 * h), (.5 * w, .30 * h), (.44 * w, -.16 * h), (0, -.56 * h),
            (-.44 * w, -.16 * h)]


def armour(c, d, up, outline, thick=.035, bulge=.035, rings=3, lift=.004, tilt=.03, rim=0, hot=.55, res=1,
           at=None, base=OBS, hi=OBS_HI, mirror=False, mat='stone', direct=False):
    """One obsidian plate on the hide; rim > 0 shows molten rock round its edge."""
    p, n = (A(c, float), unit(d)) if direct else out_from(c, d)
    o = A(outline, float)
    parts = []
    if rim:
        cc = o.mean(0)
        ext = np.ptp(o, axis=0) / 2
        u = plate(cc + (o - cc) * (1 + rim / ext), .012, .004, rings=2, res=res)
        lay(u, p, n, up, lift + .004, tilt * .45)
        u.grad(HOT, EMBER, 'z').use(GLOW)
        parts.append(u)
    g = plate(o, thick, bulge, rings=rings, res=res, sharp=38)
    loc = g.v.copy()
    lay(g, p, n, up, lift + thick / 2, tilt)
    cc = loc[:, [0, 2]].mean(0)
    ext = np.ptp(loc[:, [0, 2]], axis=0) / 2 + 1e-6
    e = np.linalg.norm((loc[:, [0, 2]] - cc) / ext, axis=1)
    g.paint(base).tint(hi, smoothstep(loc[:, 2] / (ext[1] * 2), .3, -.45) * .8 if False else (1 - smoothstep(loc[:, 2], -.5 * ext[1], .8 * ext[1])) * .75)
    if hot:
        g.tint(LAVA, smoothstep(e, .8, 1.15) * hot * (1 - smoothstep(loc[:, 2], -.3 * ext[1], .6 * ext[1])))
    g.use(mat)
    parts.append(g)
    for k in parts:
        ride(k, p if at is None else at)
        m.add(k, mirror=mirror)
    return p, n


def spike(p, d, length, width, thick, lean, mirror=False, c0=OBS, c1=IVORY, at=None, sink=.03, bone=None, mat='bone', side=None):
    """Curved thorn: leaves the hide along d and bends towards lean."""
    d, lean = unit(d), unit(lean)
    a = A(p) - d * sink
    pts = [a, a + d * length * .5 + lean * length * .10, a + d * length * .82 + lean * length * .48]
    up = np.cross(d, lean) if side is None else side
    g = tube(pts, [(width, thick), (width * .66, thick * .66), (0, 0)], sides=6, res=3, up=up, sharp=28, cap='flat')
    ax = unit(A(pts[2]) - A(pts[0]))
    g.grad(c0, c1, ax).use(mat)
    if bone:
        m.add(g, bone, mirror=mirror)
    else:
        m.add(ride(g, p if at is None else at), mirror=mirror)
    return g


# The spine as one curve from the skull to the tail tip.
BACK = spline(np.vstack([NECK[::-1], [(0, .06, 1.9), (0, .1, 1.6), (0, .16, 1.32)], TAIL]), 12)
bl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BACK, axis=0), axis=1))])


def along(s):
    """Point, direction towards the tail, and dorsal direction at distance s from the skull."""
    f = lambda q: A([np.interp(q, bl, BACK[:, k]) for k in range(3)])
    p, t = f(s), unit(f(min(s + .06, bl[-1])) - f(max(s - .06, 0)))
    up = unit(np.cross(t, (1, 0, 0)))
    return p, t, (up if up[1] > 0 or up[2] > 0 and s > 1.6 else -up)


LEN = bl[-1]
s_neck, s_body, s_tail = 1.12, 1.12, 2.3

# Rows of shingle plates: neck and tail all round, crest along the top.
i, s = 0, .10
while s < LEN - .12:
    p, t, up = along(s)
    r = np.linalg.norm(out_from(p, up)[0] - p)
    if s < 1.2:
        w, h, angs = r * 1.05, .20, (38, 84)
    elif s < 2.35:
        w, h, angs = r * .95, .25, (36,)
    else:
        w, h, angs = r * 1.15, .10 + r * .85, (42, 92)
    for a in angs:
        off = h * .3 if a in (84, 92) else 0
        p2 = along(min(s + off, LEN - .02))[0]
        d = up * math.cos(math.radians(a)) + A([1, 0, 0]) * math.sin(math.radians(a))
        armour(p2, d, -t, scale_outline(w, h * 1.18), thick=.028, bulge=.02, rings=2, tilt=.03, rim=.012 if a < 50 else 0,
               hot=.5, mirror=True)
    q, _ = out_from(p, up)
    if s < 1.2:
        ln = .15 + .10 * s
    elif s < 2.35:
        ln = .30
    else:
        ln = .28 - .06 * (s - 2.35)
    spike(q, unit(up + t * .25), ln, .30 * ln + .01, .022 + .02 * ln, t, side=(1, 0, 0), c0=OBS_DK, c1='#b8492a')
    s += h * .78
    i += 1

# Throat and belly: wide scutes over a river of magma.
FRONT = spline([hd((0, .05, -.06)), NECK[4] + (0, 0, -.02), NECK[3], NECK[2], NECK[1], (0, .03, 2.2)], 10)
fl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(FRONT, axis=0), axis=1))])


def front(s):
    f = lambda q: A([np.interp(q, fl, FRONT[:, k]) for k in range(3)])
    p, t = f(s), unit(f(min(s + .05, fl[-1])) - f(max(s - .05, 0)))
    d = np.cross(t, (1, 0, 0))
    return p, t, unit(d if d[1] < 0 else -d)


def ribbon(pts, width, lift=.006, seg=6):
    """Glowing strip on the hide. pts: [(inside point, outward direction, half width)]."""
    v, f = [], []
    for c, d, hw in pts:
        q, n = out_from(c, d)
        for k in np.linspace(-1, 1, seg + 1):
            p = q + A([k * hw, 0, 0])
            h = bvh.ray_cast(Vector(p + unit(d) * .2), Vector(-unit(d)), .5)
            b = A(h[0]) if h[0] is not None else p
            v.append(b + unit(d) * lift)
    n = seg + 1
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(pts) - 1) for j in range(seg)]
    g = Geo(v, f, sharp=180)
    x = abs(np.tile(np.linspace(-1, 1, n), len(pts)))
    g.paint(HOT).tint(EMBER, smoothstep(x, .1, .75)).tint(LAVA, smoothstep(x, .7, 1.0) * .8)
    return flesh(g.use(GLOW))


ss = np.linspace(.10, fl[-1], 22)
m.add(ribbon([(front(s)[0], front(s)[2], .085 + .05 * s / fl[-1]) for s in ss], 0))
NS = 9
for k in range(NS):
    s = .13 + k * (fl[-1] - .16) / NS
    p, t, d = front(s)
    w = .25 + .13 * k / NS
    armour(p, d, -t, [(-.5 * w, .055), (0, .07), (.5 * w, .055), (.46 * w, -.03), (.2 * w, -.066), (-.2 * w, -.066), (-.46 * w, -.03)],
           thick=.03, bulge=.02, rings=2, tilt=.02, base=BELLY_DK, hi=BELLY, hot=.0, mat='skin')
bel = [(1.70, .36), (1.58, .36), (1.46, .35), (1.34, .34), (1.22, .31), (1.10, .26)]
cy = lambda z: float(np.interp(z, [.98, 1.22, 1.5, 1.8, 2.05], [.26, .19, .10, .02, 0]))
m.add(ribbon([((0, cy(z), z), (0, -1, -.05 if z > 1.2 else -.5), w) for z, w in
              zip(np.linspace(1.80, 1.02, 14), np.interp(np.linspace(0, 1, 14), [0, .5, 1], [.16, .17, .09]))], 0))
for z, w in bel:
    armour((0, cy(z), z), (0, -1, -.05 if z > 1.2 else -.35), (0, 0, 1),
           [(-.5 * w, .06), (-.2 * w, .05), (0, .035), (.2 * w, .05), (.5 * w, .06), (.47 * w, -.03), (.2 * w, -.055), (0, -.075), (-.2 * w, -.055), (-.47 * w, -.03)],
           thick=.034, bulge=.025, rings=2, tilt=.02, base=BELLY_DK, hi=BELLY, hot=0, mat='skin')

# Breastplates round the furnace heart.
pec = [(-.17, .16), (.02, .20), (.20, .15), (.235, .0), (.15, -.15), (-.03, -.205), (-.15, -.12), (-.095, .0)]
armour((.23, -.05, 1.985), (.18, -1, .12), (-.12, 0, 1), pec, thick=.05, bulge=.05, rings=4, tilt=.03, rim=.018, mirror=True, res=2)
armour((.17, -.0, 2.17), (.12, -1, .75), (-.35, 0, 1), [(-.13, .06), (.0, .09), (.17, .05), (.16, -.05), (.0, -.09), (-.12, -.05)],
       thick=.04, bulge=.03, rings=3, tilt=.035, rim=.012, mirror=True)
q, n = out_from((0, -.05, 1.97), (0, -1, .05))
core = plate([(0, .165), (.075, .05), (.055, -.06), (0, -.17), (-.055, -.06), (-.075, .05)], .05, .07, rings=3, sharp=20)
core.v += q + A([0, -.03, 0])
core.paint(EMBER).tint(HOT, lambda v, nn: 1 - smoothstep(abs(v[:, 0]) + .5 * abs(v[:, 2] - q[2]), .0, .09))
m.add(core.use(GLOW), 'breast')
halo = plate([(0, .22), (.11, .06), (.085, -.08), (0, -.23), (-.085, -.08), (-.11, .06)], .03, .02, rings=2)
halo.v += q + A([0, -.005, 0])
m.add(halo.paint(LAVA).use(GLOW), 'breast')

# Shoulders, forearms, thighs and shins.
for k, (c, d, w, h) in enumerate([((.70, .06, 1.84), (.9, -.25, .15), .25, .26), ((.60, .02, 1.97), (.85, -.35, .45), .31, .28),
                                  ((.47, .0, 2.05), (.55, -.35, .9), .33, .27)]):
    p, n = armour(c, d, unit(A(SH) - EL), scale_outline(w, h), thick=.045, bulge=.045, rings=3, tilt=.06, rim=.016, mirror=True)
    if k:
        spike(p + n * .05, unit(n + A([.2, .1, .2])), .22 + .05 * k, .055, .045, (.2, .3, 1), mirror=True, at=p)
for k, tt in enumerate((.3, .62)):
    c = EL * (1 - tt) + WR * tt
    p, n = armour(c, (.85, .0, .55), unit(EL - WR), scale_outline(.19 - .02 * k, .24), thick=.035, bulge=.03, rings=3, tilt=.045, rim=.012, mirror=True)
spike(EL + (0, .05, 0), unit(EL - WR + A([.1, 0, .1])), .26, .05, .045, (.1, .2, 1), mirror=True, sink=0)
for k, (c, w, h) in enumerate([((.50, -.16, .93), .24, .26), ((.43, -.03, 1.08), .32, .30), ((.33, .06, 1.24), .32, .28)]):
    p, n = armour(c, (.9, -.55, .15), unit(HIP - KNEE + A([0, 0, .3])), scale_outline(w, h), thick=.045, bulge=.045, rings=3, tilt=.06,
                  rim=.016, mirror=True)
armour(KNEE, (.25, -1, .25), (0, -.2, 1), scale_outline(.24, .24), thick=.05, bulge=.06, rings=3, tilt=.04, rim=.014, mirror=True)
spike(out_from(KNEE, (.2, -1, .35))[0] + (0, -.05, 0), (.15, -1, .4), .2, .05, .045, (0, .1, 1), mirror=True, at=KNEE)
for tt, w in ((.35, .2), (.72, .15)):
    armour(KNEE * (1 - tt) + HOCK * tt, (.45, -.8, -.3), unit(KNEE - HOCK), scale_outline(w, .24), thick=.035, bulge=.035, rings=3, tilt=.04, mirror=True)
armour(HOCK * .45 + BALL * .55, (.1, -.75, .6), unit(HOCK - BALL), scale_outline(.17, .24), thick=.035, bulge=.03, rings=3, tilt=.03, mirror=True)
spike(HOCK + (0, .06, 0), (0, .9, .25), .24, .05, .04, (0, .1, 1), mirror=True, at=HOCK + A([0, .02, -.03]), sink=.02)

# Claws.
for tip in ((.35, -.44, .06), (.57, -.54, .06), (.79, -.42, .06)):
    t = A(tip)
    d = unit((t - BALL) * (1, 1, 0))
    c = tube([t + (0, 0, .015), t + d * .10 + (0, 0, .055), t + d * .19 + (0, 0, .0), t + d * .235 + (0, 0, -.055)],
             [(.058, .052), (.05, .055), (.028, .034), 0], sides=8, res=3, sharp=40)
    m.add(c.grad(OBS_DK, IVORY, d).use('bone'), 'toe.L', mirror=True)
palm = fuse([ball((.075, .06, .085)).aim(WR + HANDV * .09, HANDV), T([WR - HANDV * .03, WR + HANDV * .12], [.07, .075], sides=10)],
            voxel=.025, smooth=2, tris=400)
m.add(palm.paint(OBS).tint(HIDE_DK, lambda v, n: smoothstep(-n[:, 2], .2, .9)), 'hand.L', mirror=True)
hx = unit(np.cross(HANDV, (0, 0, 1)))        # across the hand (towards +X or -X)
hx = hx if hx[0] > 0 else -hx
hn = unit(np.cross(hx, HANDV))
hn = hn if hn[2] > 0 else -hn                # back of the hand
kn = WR + HANDV * .15
for off, fan, ln in ((-.055, -.42, .95), (0, -.02, 1.1), (.055, .40, 1.0)):
    a = kn + hx * off
    d = unit(HANDV + hx * fan * .7)
    b = a + (d + hn * .35) * .10 * ln
    c = b + (d - hn * .55) * .10 * ln
    m.add(tube([a, b, c], [.036, .036, .028], sides=8, res=3).paint(OBS).tint(OBS_HI, .25), 'claw.L', mirror=True)
    m.add(tube([c - d * .015, c + (d - hn * .5) * .10 * ln, c + (d * .75 - hn * 1.25) * .17 * ln], [.032, .025, 0], sides=8, res=3, sharp=40)
          .grad(OBS_DK, IVORY, unit(d - hn)).use('bone'), 'claw.L', mirror=True)
a = WR + HANDV * .06 - hx * .06
b = a + (HANDV * .5 - hx * .7 - hn * .4) * .12
m.add(tube([a, b], [.036, .028], sides=8).paint(OBS), 'hand.L', mirror=True)
m.add(tube([b, b + (HANDV * .8 - hx * .3 - hn * .5) * .08, b + (HANDV * .9 + hx * .1 - hn * .9) * .14], [.03, .022, 0], sides=8, res=3)
      .grad(OBS_DK, IVORY, unit(HANDV - hn)).use('bone'), 'hand.L', mirror=True)


# ---------------------------------------------------------------- head
def hull(stations, res=3, sharp=32):
    """Solid through half cross-sections: [(y, [(x, z) from bottom centre to top centre])]."""
    y = A([s[0] for s in stations], float)
    half = A([s[1] for s in stations], float)
    st = spline(np.concatenate([y[:, None], half.reshape(len(y), -1)], 1), res)
    st[:, 1::2] = np.maximum(st[:, 1::2], 0)
    rings = []
    for r in st:
        h = r[1:].reshape(-1, 2)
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
         (-.15, [(0, -.025), (.12, -.05), (.18, -.065), (.195, -.005), (.125, .065), (.175, .135), (.095, .18), (0, .185)]),
         (-.27, [(0, -.02), (.10, -.045), (.148, -.055), (.155, .0), (.105, .055), (.115, .095), (.065, .13), (0, .14)]),
         (-.40, [(0, -.02), (.08, -.045), (.12, -.05), (.122, .0), (.10, .045), (.08, .078), (.045, .098), (0, .108)]),
         (-.52, [(0, -.03), (.07, -.055), (.105, -.065), (.112, -.01), (.10, .045), (.082, .088), (.045, .108), (0, .10)]),
         (-.61, [(0, -.05), (.05, -.08), (.078, -.095), (.085, -.035), (.072, .02), (.055, .06), (.03, .078), (0, .072)]),
         (-.665, [(0, -.09), (.018, -.125), (.03, -.135), (.04, -.07), (.035, -.02), (.026, .02), (.014, .032), (0, .03)])]
JAW = [(.10, [(0, -.17), (.12, -.17), (.195, -.11), (.17, -.04), (.10, -.08), (0, -.09)]),
       (-.05, [(0, -.20), (.115, -.19), (.19, -.125), (.175, -.075), (.11, -.10), (0, -.105)]),
       (-.20, [(0, -.185), (.085, -.175), (.152, -.12), (.142, -.075), (.10, -.10), (0, -.11)]),
       (-.35, [(0, -.165), (.065, -.155), (.118, -.108), (.112, -.07), (.08, -.095), (0, -.10)]),
       (-.49, [(0, -.17), (.055, -.16), (.098, -.115), (.092, -.078), (.06, -.10), (0, -.105)]),
       (-.575, [(0, -.165), (.032, -.155), (.06, -.125), (.056, -.095), (.035, -.11), (0, -.112)]),
       (-.605, [(0, -.15), (.012, -.145), (.026, -.13), (.024, -.112), (.012, -.115), (0, -.118)])]
sk = hull(SKULL)
sk.paint(HIDE)
v = sk.v
sk.tint(OBS, smoothstep(v[:, 2], .06, .16))
sk.tint(OBS, smoothstep(-v[:, 1], .45, .62) * .8)
sk.tint(HIDE_HI, smoothstep(abs(v[:, 0]) - .12, .0, .08) * (1 - smoothstep(v[:, 2], .0, .05)) * .6)
sk.tint('#1a0508', (np.exp(-((v[:, 1] + .16) / .085) ** 2 - ((v[:, 2] - .07) / .035) ** 2) * 1.6))     # eye socket
mouth = lambda v, n: (n[:, 2] < -.75) * (abs(v[:, 0]) < .19) * (v[:, 1] < .02) * 1.0
sk.tint('#5a0d12', mouth)
m.add(on_head(sk), 'head')
jw = hull(JAW)
v = jw.v
jw.paint(HIDE).tint(OBS, 1 - smoothstep(v[:, 2], -.17, -.10)).tint(OBS, smoothstep(-v[:, 1], .42, .58) * .8)
jw.tint('#5a0d12', lambda v, n: (n[:, 2] > .6) * (abs(v[:, 0]) < .13) * 1.0)
m.add(on_head(jw), 'jaw')
m.add(on_head(ball((.10, .12, .05), 12, 8).move(0, .02, -.055).paint(EMBER).tint(HOT, .5).use(GLOW)), 'head')     # throat fire
tg = tube([(0, .02, -.10), (0, -.18, -.085), (0, -.36, -.075), (0, -.47, -.055)], [(.06, .02), (.062, .02), (.045, .016), 0], sides=8, res=3)
m.add(on_head(tg.paint('#e0452c').grad('#a01c1c', '#ff7a3a', (0, -1, 0))), 'jaw')


def edge(table, k, y):
    t = sorted(table)
    return A([np.interp(y, [q[0] for q in t], [q[1][k][j] for q in t]) for j in (0, 1)])


for y, ln in ((-.61, .085), (-.55, .15), (-.485, .085), (-.42, .075), (-.355, .10), (-.29, .07), (-.225, .06), (-.165, .05)):
    x, z = edge(SKULL, 2, y)
    c = tube([(x - .012, y, z + .02), (x - .006, y - .008, z - ln * .5), (x - .016, y + .012, z - ln)], [.02 + ln * .07, .015 + ln * .05, 0], sides=6, res=2, sharp=40)
    m.add(on_head(c.grad('#c98a5a', '#fff2d8', (0, 0, -1)).use('bone')), 'head', mirror=True)
for y, ln in ((-.565, .10), (-.50, .13), (-.44, .06), (-.38, .07), (-.32, .06), (-.26, .055), (-.20, .045)):
    x, z = edge(JAW, 3, y)
    c = tube([(x - .012, y, z - .015), (x - .004, y - .004, z + ln * .5), (x - .008, y + .01, z + ln)], [.018 + ln * .07, .014 + ln * .05, 0], sides=6, res=2, sharp=40)
    m.add(on_head(c.grad('#c98a5a', '#fff2d8', (0, 0, 1)).use('bone')), 'jaw', mirror=True)

DIA = [(1, 0), (0, 1), (-1, 0), (0, -1)]
# Heavy brow, cheekbone and snout ridges.
brow = tube([(.035, -.40, .105), (.10, -.27, .125), (.185, -.155, .158), (.235, -.02, .215), (.25, .10, .29)],
            [(.02, .02), (.042, .036), (.055, .044), (.045, .04), 0], section=DIA, res=4, sharp=30, cap='flat')
m.add(on_head(brow.paint(OBS).tint(OBS_HI, lambda v, n: smoothstep(n[:, 2], .3, .9) * .7).use('stone')), 'head', mirror=True)
chk = tube([(.115, -.36, -.01), (.175, -.2, -.01), (.225, -.05, .02), (.27, .12, .03), (.33, .30, .0)],
           [(.012, .02), (.03, .034), (.045, .045), (.04, .04), 0], section=DIA, res=4, sharp=30, cap='flat')
m.add(on_head(chk.paint(OBS).tint(HIDE_HI, lambda v, n: (1 - smoothstep(v[:, 1], -.35, -.1)) * .6).use('stone')), 'head', mirror=True)
for (a, b, c), r in ((((.17, .05, -.12), (.25, .2, -.17), (.285, .38, -.20)), .035), (((.10, -.02, -.18), (.14, .1, -.25), (.15, .24, -.31)), .03)):
    m.add(on_head(tube([a, b, c], [r, r * .7, 0], sides=6, res=3, sharp=30).grad(OBS, IVORY, (0, 1, 0)).use('bone')), 'jaw', mirror=True)
m.add(on_head(tube([(0, -.55, -.15), (0, -.60, -.22), (0, -.57, -.29)], [.03, .02, 0], sides=6, res=3).grad(IVORY, OBS, 'z').use('bone')), 'jaw')
m.add(on_head(tube([(0, -.50, .09), (0, -.53, .17), (0, -.47, .25)], [(.028, .045), (.02, .03), 0], sides=6, res=3, up=(1, 0, 0)).grad(OBS, IVORY, 'z').use('bone')), 'head')
m.add(on_head(ball((.02, .028, .014), 8, 6).rot(0, 35, 25).move(.075, -.575, .045).paint(LAVA).use(GLOW)), 'head', mirror=True)
# Eyes: burning slits deep under the brow.
eye = ball((.052, .02, .024), 12, 8).warp(lambda v: np.stack([v[:, 0], v[:, 1], v[:, 2] - .25 * v[:, 0] - 5 * np.maximum(v[:, 2], 0) ** 2], 1))
eye.paint(HOT).tint(EMBER, lambda v, n: smoothstep(abs(v[:, 0]), .02, .05))
eye.aim((.146, -.185, .076), (-.18, .1, 1), (.72, -.66, .10))
m.add(on_head(eye.use(GLOW)), 'head', mirror=True)
pup = ball((.007, .008, .02), 6, 6).aim((.160, -.200, .076), (-.1, .1, 1), (.72, -.66, .10))
m.add(on_head(pup.paint('#1a0508')), 'head', mirror=True)
# The crown of five horns.
STAR = [(math.cos(a) * (1 if k % 2 else .82), math.sin(a) * (1 if k % 2 else .82)) for k, a in enumerate(np.linspace(0, 2 * np.pi, 12, endpoint=False))]


def horn(pts, r, mirror):
    g = tube(pts, [r, r * .86, r * .55, 0], section=STAR, res=5, sharp=25, twist=70, cap='flat')
    ax = unit(A(pts[-1], float) - A(pts[0], float))
    g.grad(OBS_DK, IVORY, ax, lo=A(pts[0]) @ ax + .10)
    m.add(on_head(g.use('bone')), 'head', mirror=mirror)
    b = ring(r * 1.02, r * .24, 12, 6).aim(A(pts[0]) + (A(pts[1]) - A(pts[0])) * .16, A(pts[1]) - A(pts[0]))
    m.add(on_head(b.paint(EMBER).use(GLOW)), 'head', mirror=mirror)


horn([(0, .06, .20), (0, .16, .38), (0, .36, .54), (0, .66, .62)], .052, False)
horn([(.10, .07, .19), (.20, .20, .36), (.27, .42, .50), (.27, .74, .60)], .056, True)
horn([(.17, .09, .11), (.33, .20, .18), (.44, .40, .26), (.46, .68, .38)], .046, True)

# ---------------------------------------------------------------- wings
CROSS, RES = 6, 12


def rib_at(c, u):
    c = spline(c, 12)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    return np.stack([np.interp(np.asarray(u) * d[-1], d, c[:, j]) for j in range(3)], -1)


def rib_w(bones, u):
    """Weights along a rib made of several bones: soft at each joint."""
    n = len(bones)
    x = np.asarray(u, float) * n - .5
    w = np.zeros((n, len(x)))
    lo = np.clip(np.floor(x).astype(int), 0, n - 1)
    hi = np.minimum(lo + 1, n - 1)
    t = smoothstep(np.clip(x - lo, 0, 1), .15, .85)
    for j in range(len(x)):
        w[lo[j], j] += 1 - t[j]
        w[hi[j], j] += t[j]
    return w


RIBS = [(FING[0], ['f11.L', 'f12.L', 'f13.L']), (FING[1], ['f21.L', 'f22.L', 'f23.L']), (FING[2], ['f31.L', 'f32.L', 'f33.L']),
        (FING[3], ['f41.L', 'f42.L', 'f43.L']), (SPUR, ['spur.L']), (FLANK, ['chest', 'spine', 'hips'])]
NAMES = [b for _, bs in RIBS for b in bs]
rows, wts, cols = [], [], []
SCAL = [.24, .24, .24, .26, .30]
for i in range(5):
    (ca, ba), (cb, bb) = RIBS[i], RIBS[i + 1]
    for k in range(CROSS + (i == 4)):
        t = k / CROSS
        s = math.sin(math.pi * t) ** .8
        u = np.linspace(0, 1, RES + 1) * (.97 - SCAL[i] * s)
        p = rib_at(ca, u) * (1 - t) + rib_at(cb, u) * t
        p[:, 1] += .13 * s * np.sin(np.pi * np.minimum(u * .85, 1)) * (1 if i < 4 else .3)
        w = np.zeros((len(NAMES), len(u)))
        for bs, q in ((ba, 1 - t), (bb, t)):
            rw = rib_w(bs, u)
            for j, b in enumerate(bs):
                w[NAMES.index(b)] += rw[j] * q
        rows.append(p)
        wts.append(w)
        cols.append(np.stack([u, np.full(len(u), abs(math.cos(math.pi * t))), np.full(len(u), i + t)], 1))
P, WT, UU = np.concatenate(rows), np.concatenate(wts, 1), np.concatenate(cols)
nr, nc = len(rows), RES + 1
q = [(i * nc + j, i * nc + j + 1, (i + 1) * nc + j + 1, (i + 1) * nc + j) for i in range(nr - 1) for j in range(nc - 1)]
sheet = Geo(P, q, sharp=180)
N = sheet.normals()
if N[:, 1].mean() > 0:
    sheet.f, N = [f[::-1] for f in sheet.f], -N
k = len(P)
border = [(i * nc + nc - 1, (i + 1) * nc + nc - 1) for i in range(nr - 1)]
f2 = sheet.f + [tuple(a + k for a in f[::-1]) for f in sheet.f]
for a, b in border:
    f2.append((a, b, b + k, a + k))
wing = Geo(np.vstack([P + N * .007, P - N * .007]), f2, sharp=180)
u, rb, ii = np.tile(UU, (2, 1)).T
wing.paint('#4a0c18').tint('#8c1620', smoothstep(u, .15, .55)).tint('#e2481c', smoothstep(u, .5, .85)).tint('#ff9a35', smoothstep(u, .78, .99))
wing.tint('#3a0a16', smoothstep(rb, .6, 1.0) * .75 * (1 - .5 * smoothstep(u, .7, 1)))
wing.mottle('#5a0f1a', scale=5, amount=.35, seed=5)
wing.w = ('custom', NAMES, np.hstack([WT, WT]))
m.add(wing, mirror=True)
for i, (c, bs) in enumerate(RIBS[:5]):
    pts = [c[0], *c[1:]] if len(c) == 4 else list(c)
    n = len(pts)
    g = tube(pts, np.interp(np.linspace(0, 1, n), [0, 1], [.05 if i < 4 else .04, .017]), sides=8, res=5)
    L = np.linalg.norm(np.diff(A(pts), axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(L)]) / L.sum()
    pl = spline(pts, 12)
    kd = KDTree(len(pl))
    for j, p in enumerate(pl):
        kd.insert(p, j)
    kd.balance()
    uu = A([kd.find(p)[1] / (len(pl) - 1) for p in g.v])
    g.w = ('custom', bs, rib_w(bs, uu))
    g.paint(OBS).tint(HIDE_DK, .3).tint('#a02a1c', smoothstep(uu, .6, 1) * .6)
    m.add(g, mirror=True)
    d = unit(A(pts[-1]) - A(pts[-2]))
    tip = A(pts[-1])
    cl = tube([tip - d * .05, tip + d * .07, tip + d * .17 + (0, .02, -.05)], [.026, .021, 0], sides=6, res=3, sharp=35)
    m.add(cl.grad(OBS_DK, IVORY, d).use('bone'), bs[-1], mirror=True)
    for j in range(1, n - 1):                        # knuckles
        m.add(ball(.052 - .012 * j, 8, 6).move(*pts[j]).paint(OBS_HI).tint(OBS, .4), bs[min(j, len(bs) - 1)], mirror=True)
# Wrist: a cluster of hooked claws and a knuckle plate.
m.add(ball((.085, .075, .085), 10, 8).move(*W).paint(OBS).use('stone', 30), 'wing2.L', mirror=True)
for d, lean, ln in (((-.25, -.35, 1), (-.2, -.9, .1), .40), ((.35, -.45, .9), (.5, -.8, 0), .26)):
    spike(W, d, ln, .05, .045, lean, mirror=True, bone='wing2.L', sink=.0, c0=OBS_DK)
for tt, w in ((.25, .2), (.6, .17)):
    armour(E * (1 - tt) + W * tt, (-.2, -1, .15), unit(W - E), scale_outline(w, .3), thick=.03, bulge=.03, rings=2, tilt=.03, rim=.01, mirror=True)
armour(S * .45 + E * .55, (-.1, -.6, .8), unit(S - E), scale_outline(.24, .34), thick=.035, bulge=.03, rings=2, tilt=.04, rim=.012, mirror=True)

# ---------------------------------------------------------------- tail blade
tp, td = TAIL[-1], unit(TAIL[-1] - TAIL[-2])
bl2 = extrude([(0, .62), (.06, .40), (.17, .24), (.13, .12), (.20, -.02), (.07, .02), (.03, -.08), (-.03, -.08), (-.07, .02), (-.20, -.02), (-.13, .12), (-.17, .24), (-.06, .40)],
              thick=.05, bevel=.016)
bl2.v[:, 1] *= np.interp(abs(bl2.v[:, 0]), [0, .18], [1.6, .25])
bl2.paint(OBS).tint(IVORY, smoothstep(abs(bl2.v[:, 0]) + .5 * np.maximum(bl2.v[:, 2] - .2, 0), .09, .22) * .85)
rg = extrude([(0, .44), (.028, .2), (0, .02), (-.028, .2)], thick=.095, bevel=0).paint(EMBER).tint(HOT, lambda v, n: 1 - smoothstep(v[:, 2], .02, .35))
for g in (bl2.use('bone'), rg.use(GLOW)):
    m.add(g.aim(tp - td * .02, td, (1, 0, 0)), 'tail8')

# ---------------------------------------------------------------- stance and clips
m.stance({})
m.clip('idle', 80, {}, loop=True)
m.clip('attack', 70, {}, hit=30)
m.clip('defend', 60, {}, guard=(12, 44))

if '--tally' in sys.argv:
    import collections
    tl = collections.Counter()
    for g in m.parts:
        tl[(g.src, g.mat)] += sum(len(f) - 2 for f in g.f)
    for k_, n_ in tl.most_common(40):
        print(n_, k_)
    sys.exit()

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=34, yaw=38, pitch=4))
