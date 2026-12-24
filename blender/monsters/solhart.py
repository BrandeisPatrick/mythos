"""Solhart, Dawn Paragon: a winged sun knight in layered ivory plate.

The armour is made of `shell` plates: curved patches with a raised gold rim. The motion is written as a few body
controls (hips, hands, sword direction, feet, wings), solved here to bone rotations; cape and tabard are simulated.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import forge
from forge import *

m = Monster('solhart', 'Solhart, Dawn Paragon', attribute='LIGHT', type='Warrior', level=7, atk=2600, defense=2100,
            accent='#ffc93d',
            lore='He swore to stand guard until the longest night was over. When it finally ended, the first sunrise '
                 'chose to wear his armour.')

IVORY = ('#c9b795', '#f3e9d2')
PALE = ('#d8c8a8', '#fbf4e2')
GOLD = ('#b06a10', '#ffc23a')
BLUE, NAVY, SKY = '#2347c4', '#0f1a55', '#3f6cf0'
GLOW = 'glow:#ffc53d'
rnd = np.random.RandomState(7)
V = lambda *a: np.array(a, float)
unit = lambda a: np.asarray(a, float) / (np.linalg.norm(a) + 1e-12)


# ================================================================ armour kit

def shell(fn, nu=6, nv=4, trim=.03, lift=.012, thick=.018, edges='lrbt', col=IVORY, gold=GOLD, wrap=False,
          full=False, inside=None, out=None, mat='metal', sharp=35):
    """Curved plate from fn(u, v) -> points, with a raised gold band along the named edges and a turned-in lip."""
    E = 1.18

    def layout(n, a, b):
        rows = [(0, 0, 1), (0, 1, 1), (0, E, 0)] if a else [(0, 0, 0)]
        for k in range(1, n):
            f = k / n
            rows.append((f, (E * (1 - f) if a else 0) - (E * f if b else 0), 0))
        rows += [(1, -E, 0), (1, -1, 1), (1, 0, 1)] if b else [(1, 0, 0)]
        q = np.array(rows, float)
        return q[:, 0], q[:, 1], q[:, 2] > 0
    if wrap:
        ua, ub, um = np.arange(nu) / nu, np.zeros(nu), np.zeros(nu, bool)
    else:
        ua, ub, um = layout(nu, 'l' in edges, 'r' in edges)
    va, vb, vm = layout(nv, 'b' in edges, 't' in edges)
    s = np.linspace(0, 1, 17)
    span = lambda p: np.linalg.norm(np.diff(p, axis=0), axis=1).sum(0)
    ul = np.array([span(fn(s, np.full(17, a))) for a in np.clip(va + vb * .1, .02, .98)])
    vl = np.array([span(fn(np.full(17, a), s)) for a in np.clip(ua + ub * .1, .02, .98)])
    wu, wv = np.clip(trim / np.maximum(ul, 1e-3), 0, .3), np.clip(trim / np.maximum(vl, 1e-3), 0, .3)
    u = ua[:, None] + ub[:, None] * wu[None]
    v = va[None] + vb[None] * wv[:, None]
    p = fn(u, v)
    h = .01
    uu, vv = (u if wrap else np.clip(u, .02, .98)), np.clip(v, .02, .98)
    n = np.cross(fn(uu + h, vv) - fn(uu - h, vv), fn(uu, vv + h) - fn(uu, vv - h))
    n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12
    ref = np.broadcast_to(np.asarray(out, float), p.shape) if out is not None else p - (
        inside(v) if inside else p.mean((0, 1)))
    flip = (n * ref).sum() < 0
    if flip:
        n = -n
    band = um[:, None] | vm[None]
    top, back = p + n * (lift * band)[..., None], p - n * thick
    a, b = p.shape[:2]
    cc = np.where(band[..., None], mix(*gold, v), mix(*col, v))
    pts, cols, faces = [top.reshape(-1, 3)], [cc.reshape(-1, 3)], []
    ix = lambda i, j: (i % a) * b + j

    def quad(*q):
        q = [k for i, k in enumerate(q) if k != q[i - 1]]
        if len(q) > 2:
            faces.append(tuple(q[::-1] if flip else q))
    ni = a if wrap else a - 1
    for i in range(ni):
        for j in range(b - 1):
            quad(ix(i, j), ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1))
    base = a * b
    pts.append(back.reshape(-1, 3))
    cols.append(cc.reshape(-1, 3) * .55)
    bx = lambda i, j: base + ix(i, j)
    if full:
        for i in range(ni):
            for j in range(b - 1):
                quad(bx(i, j + 1), bx(i + 1, j + 1), bx(i + 1, j), bx(i, j))
    loop = [(i, 0, 1) for i in range(ni)] + [(i, b - 1, -1) for i in range(ni)]
    for i, j, d in loop:
        if d > 0:
            quad(bx(i, 0), bx(i + 1, 0), ix(i + 1, 0), ix(i, 0))
            if not full:
                quad(bx(i, 1), bx(i + 1, 1), bx(i + 1, 0), bx(i, 0))
        else:
            quad(ix(i, j), ix(i + 1, j), bx(i + 1, j), bx(i, j))
            if not full:
                quad(bx(i, j), bx(i + 1, j), bx(i + 1, j - 1), bx(i, j - 1))
    if not wrap:
        for j in range(b - 1):
            quad(bx(0, j), ix(0, j), ix(0, j + 1), bx(0, j + 1))
            quad(ix(a - 1, j), bx(a - 1, j), bx(a - 1, j + 1), ix(a - 1, j + 1))
            if not full:
                quad(bx(1, j), bx(0, j), bx(0, j + 1), bx(1, j + 1))
                quad(bx(a - 1, j), bx(a - 2, j), bx(a - 2, j + 1), bx(a - 1, j + 1))
    vs, cs = np.vstack(pts), np.vstack(cols)
    used = np.unique([i for q in faces for i in q])
    new = np.full(len(vs), -1)
    new[used] = np.arange(len(used))
    return Geo(vs[used], [tuple(new[list(q)]) for q in faces],
               np.hstack([cs[used], np.ones((len(used), 1))]), mat, sharp)


def curve(pts):
    s = spline(pts, 8) if len(pts) > 2 else np.asarray(pts, float)
    t = np.linspace(0, 1, len(s))
    return lambda v: np.stack([np.interp(v, t, s[:, k]) for k in range(s.shape[1])], -1)


def limb(path, r, th=(-180, 180), front=(0, -1, 0), ridge=0, rw=50, lo=None, hi=None, sq=1.0, **kw):
    """Plate wrapped round an axis. th: degrees from the front, positive towards axis x front (+X for an upright one).
    r: radii along the path, numbers or (front, side) pairs. lo/hi(th) push the two rims along the axis, in metres."""
    P = np.asarray(path, float)
    a = unit(P[-1] - P[0])
    F = unit(np.asarray(front, float) - a * np.dot(front, a))
    S = np.cross(a, F)
    C, R = curve(P), curve([(q, q) if np.isscalar(q) else q for q in r])
    none = lambda t: np.zeros_like(t)
    lo, hi = lo or none, hi or none

    def fn(u, v):
        t = th[0] + (th[1] - th[0]) * u
        q, w = np.radians(t), R(v)
        k = 1 + ridge * np.clip(1 - np.abs(t) / rw, 0, 1) ** 1.3
        c, s = np.cos(q), np.sin(q)
        if sq != 1:
            c, s = np.sign(c) * np.abs(c) ** sq, np.sign(s) * np.abs(s) ** sq
        return (C(v) + (c * w[..., 0] * k)[..., None] * F + (s * w[..., 1])[..., None] * S
                + (lo(t) * (1 - v) + hi(t) * v)[..., None] * a)
    kw.setdefault('wrap', th[1] - th[0] >= 359)
    return shell(fn, inside=C, **kw)


def blade(st, cols, th=1.0, curve=0.0, mat='metal', sharp=22):
    """Two-edged blade along +Z, flat to the front. st: rows (z, left width, right width, half thickness)."""
    st = np.asarray(st, float)
    L = st[-1, 0] - st[0, 0]
    rings, col = [], []
    c = [rgb(q) for q in cols]
    for z, wl, wr, t in st:
        y = -curve * L * ((z - st[0, 0]) / L) ** 2
        t *= th
        if wl + wr < 1e-6:
            rings.append(V(0, y, z)[None])
            col.append(c[0])
            continue
        rings.append(np.array([(-wl, y, z), (-wl * .55, y - t * .8, z), (0, y - t, z), (wr * .55, y - t * .8, z),
                               (wr, y, z), (wr * .55, y + t * .8, z), (0, y + t, z), (-wl * .55, y + t * .8, z)]))
        col += [c[0], c[1], c[2], c[1], c[0], c[1], c[2], c[1]]
    g = forge._stitch(rings, True, sharp)
    col = np.array(col + [c[1]] * (len(g.v) - len(col)))
    g.col[:, :3] = col
    g.mat = mat
    return g


def spike(L, w, t=.012, cols=('#ffe07a', '#e79a1c', '#ffc53a'), wide=.3, **kw):
    """Long kite: one sun ray."""
    return blade([(0, w * .55, w * .55, t), (L * wide, w, w, t * 1.3), (L * .7, w * .5, w * .5, t), (L, 0, 0, 0)],
                 cols, **kw)


def sun(r0, r1, n, w, t=.012, alt=.7, phase=0, cols=('#ffe07a', '#d98a16', '#ffc53a')):
    """Ring of rays in the XZ plane, front to -Y."""
    out = None
    for i in range(n):
        L = (r1 - r0) * (1 if i % 2 == 0 else alt)
        g = spike(L, w * (1 if i % 2 == 0 else .8), t, cols).move(0, 0, r0).rot(0, 360 * i / n + phase, 0)
        out = g if out is None else out + g
    return out


def disc(r, bulge, seg=16, thick=.02):
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    return plate(np.stack([r * np.cos(a), r * np.sin(a)], 1), thick, bulge, 2)


def gem(r, c=('#ff9d1e', '#fff6c8')):
    g = ball((r, r * .7, r), 12, 8)
    return g.grad(c[0], c[1], 'z', -r, r * .6).use(GLOW)


gold_ = lambda g, c0=GOLD[0], c1=GOLD[1], ax='z': g.grad(c0, c1, ax).use('metal')
peak = lambda h, w: (lambda t: h * np.clip(1 - np.abs(t) / w, 0, 1))

# ================================================================ skeleton (T-pose)

SH, EL, WR = V(.36, .03, 1.86), V(.75, .03, 1.86), V(1.09, .03, 1.86)
HIP, KN, AN = V(.15, .02, 1.24), V(.17, 0, .69), V(.17, .03, .13)
BALL = V(.17, -.17, .035)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .02, 1.26), (0, .02, 1.38), 'root')
m.bone('waist', (0, .02, 1.38), (0, .02, 1.54), 'hips')
m.bone('chest', (0, .02, 1.54), (0, .02, 1.92), 'waist')
m.bone('neck', (0, .02, 1.95), (0, .0, 2.08), 'chest')
m.bone('head', (0, .0, 2.08), (0, .0, 2.4), 'neck')
m.bone('pad1.L', (.2, .03, 1.93), (.5, .03, 1.98), 'chest')
m.bone('pad2.L', SH, SH + V(.2, 0, -.08), 'chest')
m.bone('arm1.L', SH, EL, 'chest')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, WR + V(.15, 0, 0), 'arm2.L')
m.bone('leg1.L', HIP, KN, 'hips')
m.bone('leg2.L', KN, AN, 'leg1.L')
m.bone('foot.L', AN, BALL, 'leg2.L')
m.bone('toe.L', BALL, BALL + V(0, -.14, 0), 'foot.L')
m.bone('tasF.L', (.1, -.14, 1.35), (.14, -.2, 1.0), 'hips')
m.bone('tasS.L', (.18, .02, 1.35), (.3, .02, 1.0), 'hips')

HUB = V(.11, .33, 1.74)
UP, LOW = (10, 31, 52, 73), (99, 120, 142)
UPL, LOWL = (1.18, 1.42, 1.36, 1.12), (1.02, .86, .66)
TILT = .28


def vdir(al):
    a = math.radians(al)
    return unit(V(math.sin(a), TILT, math.cos(a)))


m.bone('wing1.L', HUB, HUB + V(.2, .06, .2), 'chest')
m.bone('wing2.L', HUB - V(0, 0, .1), HUB + V(.2, .06, -.2), 'chest')
VANES = []
for grp, als, ls in (('wing1.L', UP, UPL), ('wing2.L', LOW, LOWL)):
    for al, L in zip(als, ls):
        n = f'vane{len(VANES) + 1}.L'
        o = m.bones[grp][0] + vdir(al) * .1 + V(0, .03 * (len(VANES) % 4), 0)
        m.bone(n, o, o + vdir(al) * L * .8, grp)
        VANES.append((n, al, L, o))

# Cape: five chains of five bones. Tabard: one chain.
CZ = [1.84, 1.60, 1.26, .92, .58, .24]


def cape_pt(s, v):
    """s across -1..1, v down 0..1 -> rest position of the cape (without folds)."""
    s, v = np.asarray(s, float), np.asarray(v, float)
    w = .30 + .06 * v + .24 * v ** 1.5
    return np.stack([s * w, .235 + .12 * v + .10 * v * v - (.10 - .06 * v) * np.abs(s) ** 2.5, 1.84 - 1.60 * v], -1)


VV = [(1.84 - z) / 1.6 for z in CZ]
m.chain('capeC', [cape_pt(0, v) for v in VV], 'chest')
m.chain('capeA', [cape_pt(.45, v) for v in VV], 'chest', '.L')
m.chain('capeB', [cape_pt(.9, v) for v in VV], 'chest', '.L')
TAB = m.chain('tab', [(0, -.165, 1.34), (0, -.2, 1.14), (0, -.215, .94), (0, -.22, .76)], 'hips')
m.mirror_bones()
m.bone('sword', (-1.17, .03, 1.845), (-1.17, -.4, 1.845), 'hand.R')
SHB = V(.92, .03, 1.86)
m.bone('shield', SHB, SHB + V(0, 0, .3), 'arm2.L')
CAPE = [[f'cape{k}{i}{s}' for i in range(1, 6)] for k, s in (('B', '.R'), ('A', '.R'), ('C', ''), ('A', '.L'), ('B', '.L'))]

# ================================================================ under-suit

suit = lambda g: g.paint(NAVY).tint(BLUE, lambda v, n: .55 * smoothstep(n[:, 2] - n[:, 1], -.4, 1.2)).use('cloth')
m.add(suit(tube([(0, .02, 1.2), (0, .02, 1.34), (0, .02, 1.46), (0, .02, 1.62), (0, .02, 1.8), (0, .02, 1.92), (0, .01, 2.1)],
                [(.17, .14), (.165, .13), (.145, .12), (.2, .15), (.24, .16), (.15, .12), (.085, .085)], 14, 2)),
      bones=['hips', 'waist', 'chest', 'neck'], power=5)
m.add(suit(tube([SH - V(.1, 0, 0), SH + V(.12, 0, 0), EL - V(.05, 0, 0), EL + V(.06, 0, 0), WR + V(.02, 0, 0)],
                [.1, .078, .062, .062, .045], 10, 3)), bones=['chest', 'arm1.L', 'arm2.L'], power=8, mirror=True)
m.add(suit(tube([HIP + V(0, 0, .02), HIP - V(0, 0, .16), KN + V(0, 0, .07), KN - V(0, 0, .07), AN - V(0, 0, .02)],
                [.125, .112, .078, .072, .05], 10, 3)), bones=['hips', 'leg1.L', 'leg2.L'], power=8, mirror=True)

# ================================================================ torso

add = m.add
chest_r = [(.165, .185), (.215, .25), (.25, .315), (.235, .33), (.165, .25)]
chest_p = [(0, .02, 1.50), (0, .02, 1.61), (0, .02, 1.73), (0, .02, 1.85), (0, .02, 1.95)]
add(limb(chest_p, chest_r, (-98, 98), ridge=.09, rw=26, nu=10, nv=6, lo=lambda t: -.10 * np.exp(-(t / 26) ** 2),
         hi=lambda t: -.05 * np.exp(-(t / 40) ** 2)), 'chest')
add(limb(chest_p, [(.15, .18), (.19, .245), (.215, .305), (.205, .32), (.15, .245)], (100, 260), nu=8, nv=5), 'chest')
# Wing-shaped pectoral plates over the breastplate.
for lay, (z0, z1, t0, t1, g) in enumerate(((1.66, 1.80, 14, 86, .018), (1.76, 1.915, 9, 80, .04))):
    r = [(a + g, b + g) for a, b in chest_r[2 - (lay == 0):4 + (lay == 1)]]
    add(limb([(0, .02, z0), (0, .02, (z0 + z1) / 2), (0, .02, z1)], r if len(r) == 3 else r + r[-1:], (t0, t1), nu=6, nv=3,
             trim=.026, lo=lambda t, a=t0, b=t1: -.07 * np.sin(np.pi * np.clip((t - a) / (b - a), 0, 1) ** .7) + .02,
             hi=lambda t, k=lay: (.05 if k == 0 else -.0) * np.clip((t - 40) / 50, 0, 1), col=PALE), 'chest', mirror=True)
# Sun gem.
at = lambda g, y=-.285, z=1.735: g.rot(-6, 0, 0).move(0, y, z)
hug = lambda g: g.warp(lambda v: v + np.stack([0 * v[:, 0], 1.5 * v[:, 0] ** 2, 0 * v[:, 0]], 1))
add(hug(at(sun(.06, .205, 12, .024, .012, .6))), 'chest')
add(at(gold_(ring(.066, .018, 16, 6).rot(90)), -.30), 'chest')
add(at(gem(.055), -.30), 'chest')
# Belly lames, belt, gorget.
for i, (z0, z1, bn, fr, sd) in enumerate(((1.44, 1.56, 'waist', .172, .185), (1.375, 1.475, 'waist', .165, .176),
                                         (1.31, 1.40, 'hips', .168, .182))):
    add(limb([(0, .02, z0), (0, .02, z1)], [(fr + .012, sd + .012), (fr - .012, sd - .01)], (-125, 125), nu=8, nv=2,
             ridge=.08, rw=30, edges='b', trim=.026, lo=peak(-.045, 45)), bn)
add(limb([(0, .02, 1.30), (0, .02, 1.37)], [(.185, .205), (.18, .198)], ridge=.0, nu=20, nv=2, edges='bt', trim=.018,
         col=('#16266e', '#2a4cc0')), 'hips')
buckle = lambda g: g.move(0, -.2, 1.325)
add(buckle(sun(.045, .115, 10, .02, .01, .7)), 'hips')
add(buckle(gold_(disc(.055, .025, 12))), 'hips')
add(buckle(gem(.028).move(0, -.03, 0)), 'hips')
add(limb([(0, .015, 1.90), (0, .012, 1.98), (0, .0, 2.07)], [(.185, .2), (.142, .142), (.17, .172)], nu=20, nv=3,
         edges='bt', trim=.024, ridge=.1, rw=30, hi=lambda t: -.055 * np.exp(-(t / 45) ** 2) + .05 * np.clip(np.abs(t) / 180, 0, 1),
         lo=peak(-.06, 50), full=True), 'chest')
# Cloth mantle rolled over the shoulders, with clasps that hold the cape.
roll = tube([(.15, -.205, 1.90), (.235, -.12, 1.965), (.27, .03, 1.985), (.2, .17, 1.96), (0, .215, 1.93)],
            [.03, .05, .06, .06, .06], 8, 3)
add(roll.grad(NAVY, SKY, 'z', 1.86, 2.04).use('cloth'), 'chest', mirror=True)
clasp = lambda g: g.rot(0, 0, 25).move(.165, -.235, 1.895)
add(clasp(gold_(disc(.045, .02, 10))), 'chest', mirror=True)
add(clasp(sun(.035, .07, 8, .013, .008, 1)), 'chest', mirror=True)
add(clasp(gem(.02).move(0, -.025, 0)), 'chest', mirror=True)

# ================================================================ helmet

HC = V(0, .0, 2.2)
add(ball((.098, .125, .15), 14, 10).move(*HC).paint('#0b1030').use('cloth'), 'head')
skull = lambda t: np.interp(np.abs(t), [0, 14, 40, 75, 100, 130, 180], [-.045, -.004, .012, .022, -.01, -.075, -.085])
add(limb([(0, 0, 2.235), (0, .004, 2.29), (0, .012, 2.345), (0, .02, 2.385), (0, .024, 2.40)],
         [(.15, .124), (.145, .121), (.112, .094), (.055, .046), (.004, .004)], nu=20, nv=4, edges='b', trim=.022,
         ridge=.09, rw=24, lo=skull, col=PALE), 'head')
jaw_hi = lambda t: np.interp(t, [5, 14, 40, 75, 104], [-.028, -.012, .008, .034, .03])
jaw_lo = lambda t: np.interp(t, [5, 30, 70, 104], [-.03, .0, .03, .0])
add(limb([(0, -.012, 2.055), (0, -.004, 2.12), (0, 0, 2.195)], [(.125, .088), (.155, .116), (.158, .13)], (5, 104), nu=6, nv=3,
         trim=.018, lift=.009, lo=jaw_lo, hi=jaw_hi, ridge=.12, rw=60, col=PALE), 'head', mirror=True)
# Three breathing cuts on each cheek.
for i in range(3):
    c = spike(.055 - .008 * i, .007, .004, ('#0b1030',) * 3).rot(0, 62, 0)
    add(c.aim((.052 + .004 * i, -.142 + .006 * i, 2.128 - .024 * i), (.8, .42, -.42 + .1 * i), (.45, -.9, 0)).use('cloth'), 'head', mirror=True)
for z0, z1, k in ((2.03, 2.14, .03), (2.075, 2.18, .012)):
    add(limb([(0, .012, z0), (0, .006, z1)], [(.14 + k, .135 + k), (.128, .124)], (100, 260), nu=7, nv=2, edges='lrb', trim=.018,
             lift=.008), 'head')


def visor(z0, z1, th, rf=.148, rs=.121, **kw):
    """Glowing patch on the inner face, between the plates. z0/z1 are functions of the angle."""
    def fn(u, v):
        t = th[0] + (th[1] - th[0]) * u
        q = np.radians(t)
        return np.stack([np.sin(q) * rs, -np.cos(q) * rf * (1 + .06 * np.clip(1 - np.abs(t) / 26, 0, 1)),
                         z0(t) * (1 - v) + z1(t) * v], -1)
    g = shell(fn, nu=8, nv=2, trim=0, edges='', thick=.006, out=(0, -1, 0), **kw)
    return g.use(GLOW)


eye = visor(lambda t: 2.186 + .00062 * t, lambda t: 2.186 + .00062 * t + .034 * np.clip(1.06 - t / 74, 0, 1) ** .6, (3, 74))
eye.grad('#fffbe0', '#ffb020', 'x', .02, .13)
add(eye, 'head', mirror=True)
slit = visor(lambda t: 2.065 + .0 * t, lambda t: 2.2 + 0 * t, (-3.2, 3.2), .150)
add(slit.grad('#ff9a10', '#fffbe0', 'z', 2.07, 2.19), 'head')
# Ear bosses, helmet wings, sunburst crest.
boss = lambda g: g.rot(0, 0, 90).move(.137, .015, 2.225)
add(boss(gold_(disc(.042, .02, 10))), 'head', mirror=True)
for i, (d, L, w) in enumerate((((.30, .62, .95), .36, .034), ((.36, .85, .62), .31, .031), ((.38, 1.0, .25), .23, .027))):
    f = blade([(0, w * .5, w * .5, .01), (L * .3, w, w * .9, .014), (L * .72, w * .9, w * .55, .01), (L, 0, 0, 0)],
              ('#ffd45a', '#efe2c4', '#ffffff'), curve=-.12)
    add(f.aim((.14 + .008 * i, .02, 2.235 - .012 * i), d, (1, -.2, 0)), 'head', mirror=True)
for i, (a, L) in enumerate(((0, .34), (17, .22), (32, .28), (48, .17), (62, .21))):
    k = math.radians(a)
    g = spike(L, .024 if a else .032, .012, wide=.35)
    g.aim((math.sin(k) * .075, -.135 + .055 * math.sin(k), 2.285 + .055 * math.cos(k)),
          (math.sin(k), .12 + .25 * math.sin(k), math.cos(k)), (math.sin(k) * .4, -1, .1))
    add(g, 'head', mirror=a > 0)
tiara = lambda g: g.rot(-8, 0, 0).move(0, -.155, 2.305)
add(tiara(gold_(disc(.05, .022, 14))), 'head')
add(tiara(gem(.027).move(0, -.03, 0)), 'head')

# ================================================================ shoulders and arms

ax0, ax1 = V(.17, .03, 1.985), V(.62, .03, 1.80)
da = unit(ax1 - ax0)
up = V(.35, 0, 1)
along = lambda t: ax0 + (ax1 - ax0) * t


def pad(t0, t1, r, th=112, lo=None, hi=None, **kw):
    k = [along(t0), along((t0 + t1) / 2), along(t1)]
    return limb(k, r, (-th, th), front=up, lo=lo, hi=hi, **kw)


add(pad(.62, 1.14, [.17, .19, .172], 105, hi=peak(.06, 60), ridge=.05, rw=40, nu=8, nv=3), 'pad2.L', mirror=True)
add(pad(.38, .90, [.19, .222, .205], 110, hi=peak(.07, 60), ridge=.08, rw=40, nu=8, nv=3), 'pad2.L', mirror=True)
add(pad(-.02, .60, [.15, .235, .262], 116, hi=peak(.10, 60), lo=peak(-.03, 80), ridge=.16, rw=45, nu=10, nv=4, trim=.036, col=PALE),
    'pad1.L', mirror=True)
# Raised guard and three gold feathers on the top plate, sun boss at the front.
for i in range(3):
    L = .40 - .075 * i
    f = blade([(0, .03, .03, .014), (L * .35, .05 - .006 * i, .045, .018), (L * .75, .03, .02, .012), (L, 0, 0, 0)],
              ('#ffe07a', '#c97d14', '#ffc53a'), curve=.12)
    add(f.aim(along(.16 + .17 * i) + V(0, .02 + .02 * i, .215 + .02 * i), (.62 + .22 * i, .30, .8 - .2 * i), (0, -1, .2)), 'pad1.L', mirror=True)
bs = lambda g: g.rot(12, 0, 22).move(*(along(.42) + V(.02, -.262, .03)))
add(bs(sun(.04, .115, 8, .022, .01, .65)), 'pad1.L', mirror=True)
add(bs(gold_(disc(.052, .026, 12))), 'pad1.L', mirror=True)

arm = lambda x: V(x, .03, 1.86)
add(limb([arm(.50), arm(.60), arm(.71)], [.096, .1, .086], front=(0, 0, 1), nu=12, nv=2, edges='bt', trim=.02), 'arm1.L', mirror=True)
# Elbow: cop with a spike, on the forearm.
add(limb([arm(.655), arm(.75), arm(.845)], [.088, .112, .088], (-105, 105), front=(0, 1, 0), nu=6, nv=3, trim=.02,
         ridge=.25, rw=50), 'arm2.L', mirror=True)
add(gold_(spike(.17, .034, .02, wide=.2)).aim((.75, .135, 1.86), (.25, 1, .15), (0, 0, 1)), 'arm2.L', mirror=True)
# Gauntlet: flared cuff, ridge plate, wrist lames.
add(limb([arm(.79), arm(.87), arm(.97), arm(1.075)], [.125, .098, .08, .068], front=(0, 0, 1), nu=12, nv=4, edges='bt', trim=.024,
         lo=lambda t: -.05 * np.exp(-((np.abs(t) - 20) / 60) ** 2), col=PALE), 'arm2.L', mirror=True)
rp = blade([(0, .02, .02, .01), (.07, .05, .05, .02), (.2, .036, .036, .018), (.31, 0, 0, 0)], ('#ffd45a', '#efe2c4', '#fff8e4'))
add(rp.rot(0, 180, 0).move(0, 0, .31).aim((.77, .03, 1.958), (1, 0, -.13), (0, 0, 1)), 'arm2.L', mirror=True)
add(limb([arm(1.055), arm(1.12)], [.064, .074], front=(0, 0, 1), nu=10, nv=1, edges='t', trim=.016), 'hand.L', mirror=True)
# Fist, closed round a grip that runs along Y.
FX, FZ = 1.17, 1.845
fist = block((.075, .115, .07), (.9, .9), .015, 1).move(1.135, .03, 1.868)
add(fist.grad('#c9b795', '#f3e9d2').use('metal'), 'hand.L', mirror=True)
kn = block((.05, .13, .022), (.8, .85), .006, 1).move(1.165, .03, 1.905)
add(gold_(kn), 'hand.L', mirror=True)
for i in range(4):
    y = -.022 + .034 * i
    f = tube([(1.165, y, 1.892), (1.212, y, 1.88), (1.222, y, 1.838), (1.196, y, 1.808), (1.16, y, 1.812)], [.02, .021, .019, .018, .013], 6, 1, sharp=20)
    add(f.grad('#b9a582', '#f3e9d2').use('metal'), 'hand.L', mirror=True)
th_ = tube([(1.11, -.01, 1.85), (1.13, -.045, 1.825), (1.17, -.04, 1.803), (1.2, -.02, 1.80)], [.022, .022, .02, .014], 6, 1, sharp=20)
add(th_.grad('#b9a582', '#f3e9d2').use('metal'), 'hand.L', mirror=True)

# ================================================================ hips and legs

# Skirt plates: two lames each, on bones that ride up with the thigh.
for (t0, t1, bn, k) in ((12, 62, 'tasF.L', 0), (56, 122, 'tasS.L', .02)):
    mid = (t0 + t1) / 2
    pt = lambda h, a=t0, b=t1: (lambda t: h * (1 - np.abs((t - (a + b) / 2) / ((b - a) / 2)) ** 1.2))
    add(limb([(0, .02, .98 - k), (0, .02, 1.10), (0, .02, 1.21)], [(.275, .32 + k), (.255, .285 + k), (.225, .25 + k)], (t0 + 3, t1 - 3),
             nu=5, nv=3, trim=.026, lo=pt(-.10), full=True), bn, mirror=True)
    add(limb([(0, .02, 1.13 - k), (0, .02, 1.25), (0, .02, 1.355)], [(.285, .32 + k), (.245, .27 + k), (.19, .2 + k)], (t0, t1),
             nu=5, nv=3, trim=.028, lo=pt(-.07), col=PALE, full=True), bn, mirror=True)
add(limb([(0, .02, 1.08), (0, .02, 1.22), (0, .02, 1.35)], [(.27, .3), (.235, .25), (.18, .2)], (126, 234), nu=7, nv=3, lo=peak(0, 1),
         trim=.026), 'hips')
# Tabard.


def tab(u, v):
    w = .095 + .035 * v
    s = 2 * u - 1
    z = 1.345 - v * (.52 + .10 * (1 - np.abs(s)) + .03 * np.sin(u * 23))
    y = np.interp(z, [.7, .94, 1.14, 1.345], [-.235, -.23, -.215, -.18])
    return np.stack([s * w, y + .02 * np.cos(s * 6) * v, z], -1)


tb = shell(tab, nu=8, nv=7, trim=.02, lift=.004, thick=.012, edges='lrt', col=(SKY, NAVY), gold=('#ffc23a', '#c07a14'), out=(0, -1, 0),
           full=True, mat='cloth', sharp=60)
add(tb, bones=TAB, power=5)
emb = sun(.03, .085, 8, .02, .006, .6).move(0, -.232, 1.08)
add(emb + gold_(disc(.034, .012, 10)).move(0, -.235, 1.08), 'tab2')

leg = lambda z, dy=0: V(np.interp(z, [.13, .69, 1.24], [.17, .17, .15]), np.interp(z, [.13, .69, 1.24], [.03, 0, .02]) + dy, z)
add(limb([leg(.80), leg(.96), leg(1.14)], [(.112, .108), (.14, .13), (.145, .135)], (-140, 140), nu=9, nv=3, ridge=.06, rw=40, trim=.026,
         lo=peak(-.05, 60)), 'leg1.L', mirror=True)
add(limb([leg(.735), leg(.80), leg(.88)], [(.1, .096), (.112, .102), (.112, .104)], (-120, 120), nu=8, nv=2, ridge=.06, rw=40, trim=.02, edges='b',
         lo=peak(-.03, 60)), 'leg1.L', mirror=True)
# Knee: pointed cop with a sun boss and a side fan.
kp = plate([(0, -.15), (.055, -.09), (.098, -.01), (.085, .07), (.04, .1), (0, .17), (-.04, .1), (-.085, .07), (-.098, -.01), (-.055, -.09)],
           .02, .06, 3)
rim = kp.copy().scale(1.17, .72, 1.13).move(0, .012, 0)
add(gold_(rim).move(.17, -.108, .70), 'leg2.L', mirror=True)
add(kp.grad(*PALE).use('metal').move(.17, -.112, .70), 'leg2.L', mirror=True)
add(gold_(spike(.12, .026, .03, wide=.25)).aim((.17, -.18, .69), (0, -1, .35), (0, 0, 1)), 'leg2.L', mirror=True)
for i in range(3):
    f = spike(.15 - .02 * i, .026, .01).aim((.265, .0, .70 - .015 * i), (.4, .75, .75 - .65 * i), (1, -.4, 0))
    add(f, 'leg2.L', mirror=True)
# Greave with an overlapping shin plate.
add(limb([leg(.13), leg(.24, .005), leg(.38, .022), leg(.50, .018), leg(.60, 0)],
         [(.072, .066), (.076, .072), (.098, .094), (.108, .102), (.1, .098)], nu=14, nv=6, edges='bt', trim=.022,
         hi=lambda t: -.06 * np.clip(np.abs(t) / 180, 0, 1) ** 2), 'leg2.L', mirror=True)
add(limb([leg(.20), leg(.34), leg(.48), leg(.60)], [(.092, .08), (.108, .096), (.122, .108), (.118, .106)], (-68, 68), nu=6, nv=4, ridge=.2, rw=50,
         trim=.024, lo=peak(-.07, 60), hi=peak(.03, 50), col=PALE), 'leg2.L', mirror=True)
# Sabaton: heel cup, ankle, three lames, pointed toe, sole.
fx = .17
add(limb([(fx, .035, .03), (fx, .035, .10), (fx, .03, .16)], [.088, .082, .09], (75, 285), nu=7, nv=2, edges='bt', trim=.018), 'foot.L', mirror=True)
add(gold_(spike(.10, .02, .016, wide=.2)).aim((fx, .115, .10), (0, 1, .55), (0, 0, 1)), 'foot.L', mirror=True)
for i, (y0, y1, r0, r1) in enumerate(((-.13, .015, .062, .108), (-.175, -.07, .058, .086))):
    add(limb([(fx, y0, .02), (fx, y1, .025)], [(r0, .072), (r1, .078)], (-92, 92), front=(0, 0, 1), nu=6, nv=2, edges='b', trim=.018, ridge=.1,
             rw=40, lo=peak(-.02, 60)), 'foot.L', mirror=True)
toe = limb([(fx, -.36, .018), (fx, -.29, .015), (fx, -.21, .015), (fx, -.15, .018)], [(.012, .008), (.042, .05), (.056, .072), (.06, .076)], (-92, 92),
           front=(0, 0, 1), nu=6, nv=3, edges='t', trim=.018, ridge=.15, rw=40, col=(PALE[1], PALE[0]))
add(toe, 'toe.L', mirror=True)
sole = lambda y0, y1, w0, w1: Geo([(fx - w0, y0, .002), (fx + w0, y0, .002), (fx + w1, y1, .002), (fx - w1, y1, .002),
                                   (fx - w0, y0, .03), (fx + w0, y0, .03), (fx + w1, y1, .03), (fx - w1, y1, .03)],
                                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]).paint('#2a2030').use('cloth')
add(sole(-.17, .11, .068, .06), 'foot.L', mirror=True)
add(sole(-.31, -.17, .035, .068), 'toe.L', mirror=True)

# ================================================================ wings and cape

for n, al, L, o in VANES:
    w = .078 if al < 90 else .066
    st = [(-.06, .02, .02, .012), (L * .10, w * .75, w * .7, .022), (L * .34, w * 1.05, w, .024), (L * .52, w * .98, w * .62, .02), (L * .56, w * .95, w * .86, .02),
          (L * .74, w * .8, w * .5, .016), (L * .78, w * .76, w * .66, .015), (L, 0, 0, 0)]
    g = blade(st, ('#ffe48c', '#b8720f', '#ffbe32'), curve=-.10)
    g.tint('#7a3f0a', lambda v, n: .55 * (1 - smoothstep(v[:, 2], 0, L * .35)))
    g.tint('#fff3c0', lambda v, n: .75 * smoothstep(v[:, 2], L * .6, L))
    d = vdir(al)
    add(g.aim(o, d, (0, -1, .1)), n, mirror=True)
    inl = blade([(L * .07, .012, .012, .024), (L * .2, w * .4, w * .4, .03), (L * .5, w * .22, w * .22, .025), (L * .62, 0, 0, 0)],
                ('#fff0b0', '#ffc53a', '#fff7d6'), curve=-.10, mat=GLOW)
    inl.grad('#ff9414', '#fff2b8', 'z')
    add(inl.aim(o, d, (0, -1, .1)), n, mirror=True)
for z, r, bn in ((0, .085, 'wing1.L'), (-.1, .07, 'wing2.L')):
    g = ball((r, r * .7, r), 12, 8)
    add(g.grad(*IVORY).use('metal').move(*(HUB + V(.03, 0, z))), bn, mirror=True)
    add(gold_(ring(r * .95, .016, 14, 6).rot(90)).move(*(HUB + V(.03, 0, z))), bn, mirror=True)
med = lambda g: g.rot(0, 0, 180).move(0, .335, 1.70)
add(med(sun(.09, .23, 12, .03, .012, .7)), 'chest')
add(med(gold_(disc(.105, .04, 16, .03))), 'chest')
add(med(gem(.045).move(0, -.05, 0)), 'chest')

nc, nr = 45, 15
S_ = np.linspace(-1, 1, nc)
cut = np.zeros(nc)
for c0, wd, dp in ((3, 2, .16), (8, 3, .30), (14, 2, .14), (18, 2, .22), (24, 3, .12), (28, 2, .33), (33, 3, .17), (38, 2, .26), (42, 2, .12)):
    cut = np.maximum(cut, dp * np.clip(1 - np.abs(np.arange(nc) - c0) / wd, 0, 1))
cut += rnd.uniform(0, .05, nc)
g = (np.repeat(S_[:, None], nr, 1), np.linspace(0, 1, nr)[None] * (1.0 - cut)[:, None])
P = cape_pt(*g)
ph = g[0] * 13 + .8 * np.sin(g[0] * 4)
P[..., 1] += np.sin(ph) * (.012 + .045 * g[1])
P[..., 0] += .012 * np.cos(ph) * g[1]
F = [(i * nr + j, (i + 1) * nr + j, (i + 1) * nr + j + 1, i * nr + j + 1) for i in range(nc - 1) for j in range(nr - 1)]
cape = Geo(P.reshape(-1, 3), F, sharp=180)
fold, down = np.sin(ph).ravel(), g[1].ravel()
cape.paint(BLUE).tint(SKY, .55 * smoothstep(fold, .2, 1)).tint(NAVY, .7 * smoothstep(-fold, .1, 1))
cape.tint('#0b1040', .75 * smoothstep(down, .55, 1.0))
cape.tint('#ffbf38', ((np.abs(g[0]) > .955) & (g[1] < .8)).ravel() * 1.0)
cape.solidify(.014).use('cloth')
add(cape, bones=[b for c in CAPE for b in c], power=5)

# ================================================================ sword (built along +Z, then laid along -Y)

GRIP = V(-1.17, .03, 1.845)
lay = lambda g: g.aim(GRIP, (0, -1, 0), (0, 0, 1))
BL = 1.62   # blade tip, from the grip
sw = lambda g: add(lay(g), 'sword')
sw(blade([(.19, .075, .075, .02), (.26, .062, .062, .026), (.34, .085, .085, .026), (.55, .078, .078, .024), (1.05, .074, .074, .02), (1.32, .094, .094, .018),
          (1.44, .078, .078, .014), (BL, 0, 0, 0)], ('#ffffff', '#b9c4e6', '#eef2ff')))
sw(blade([(.2, .03, .03, .03), (.36, .032, .032, .034), (.9, .022, .022, .029), (1.22, 0, 0, .01)], ('#ffc23a', '#a8630f', '#ffd45a')))
sw(blade([(.24, .01, .01, .038), (.4, .013, .013, .04), (.85, .008, .008, .034), (1.12, 0, 0, .02)], ('#ffb020', '#fff6cc', '#ffffff'), mat=GLOW))
# Guard: a rising sun between two swept wings.
for q in (1, -1):
    for i, (L, a, w) in enumerate(((.27, 78, .032), (.2, 56, .026), (.15, 108, .022))):
        f = blade([(0, w * .7, w * .7, .022), (L * .4, w, w, .022), (L * .75, w * .55, w * .55, .014), (L, 0, 0, 0)], ('#ffe07a', '#c97d14', '#ffc53a'))
        sw(f.rot(0, q * a, 0).move(q * .045, 0, .14))
sw(sun(.06, .13, 12, .02, .014, .7).move(0, 0, .15) + sun(.06, .13, 12, .02, .014, .7).rot(0, 0, 180).move(0, 0, .15))
sw(gold_(ring(.068, .02, 16, 6).rot(90).move(0, 0, .15)))
sw(ball((.056, .05, .056), 14, 10).grad('#ff9414', '#fffbe0', 'z').use(GLOW).move(0, 0, .15))
grip = tube([(0, 0, -.2), (0, 0, .1)], [.021, .023], 8, 9, sharp=180)
grip.paint(BLUE).tint(NAVY, lambda v, n: (np.sin(v[:, 2] * 140 + np.arctan2(v[:, 1], v[:, 0])) > 0) * .8)
sw(grip.use('cloth'))
sw(gold_(lathe([(0, -.26), (.03, -.245), (.042, -.215), (.026, -.19), (.024, -.18)], 10)))
sw(gold_(spike(.09, .018, .014).rot(0, 180, 0).move(0, 0, -.235)))

# ================================================================ shield (built upright, facing -Y)

SHC = SHB + V(0, -.105, -.10)     # middle of the shield face
WID = curve([(.01, 0), (.115, 0), (.21, 0), (.285, 0), (.325, 0), (.335, 0), (.32, 0), (.30, 0), (.315, 0)])


def kite(k=1.0, front=0.0, top=.62, bot=-.74, peak_=.07):
    def fn(u, v):
        s = 2 * u - 1
        w = WID(v)[..., 0] * k
        x = s * w
        z = (bot + (top - bot) * v) * k + v ** 6 * (peak_ * (1 - np.abs(s)) - .02) * k
        return np.stack([x, 1.1 * x * x + .10 * (z - .1) ** 2 - front - .035 * (1 - np.abs(s)), z], -1) + SHC
    return fn


shd = lambda g: add(g, 'shield')
shd(shell(kite(), nu=8, nv=9, trim=.05, lift=.022, thick=.025, out=(0, -1, 0), full=True))
shd(shell(kite(.74, .022), nu=8, nv=8, trim=.02, lift=.01, thick=.012, out=(0, -1, 0), col=('#142270', '#2c55dc')))
on = lambda g, z=.10, y=-.075: g.warp(lambda v: v + np.stack([0 * v[:, 0], .9 * v[:, 0] ** 2, 0 * v[:, 0]], 1)).move(*(SHC + V(0, y, z)))
shd(on(sun(.105, .33, 16, .034, .014, .62)))
shd(on(gold_(disc(.12, .03, 20))))
shd(on(ring(.115, .018, 20, 6).rot(90).grad('#ffd45a', '#fff0b8').use('metal'), y=-.085))
shd(on(gem(.068), y=-.11))
shd(on(blade([(-.62, 0, 0, 0), (-.5, .02, .02, .012), (-.2, .03, .03, .016), (-.02, .016, .016, .012)], ('#ffe07a', '#d98a16', '#ffc53a')), y=-.065))
for q in (1, -1):
    for z in (.44, -.12):
        shd(gold_(ball(.024, 8, 6)).move(*(SHC + V(q * (.262 if z > 0 else .248), .045 if z > 0 else .035, z))))
for z in (-.07, .1):     # straps
    shd(tube([V(z * .9, .03, .19) + SHC, V(z * .9, .19, .1) + SHC, V(z * .9, .03, .01) + SHC], [.018] * 3, 6, 3).paint('#5a3216').use('cloth'))

# ================================================================ motion: controls -> bones

quat = lambda r: Euler([math.radians(a) for a in r], 'XYZ').to_quaternion()
Mq = lambda a: Matrix([list(r) for r in a]).to_quaternion()
HEAD = {b: Vector(h) for b, (h, t, p) in m.bones.items()}
PAR = {b: p for b, (h, t, p) in m.bones.items()}


def frame3(a, b):
    a = unit(a)
    b = unit(b - a * np.dot(a, b))
    return np.stack([a, b, np.cross(a, b)], 1)


class Body:
    """Forward kinematics on rotations given about the monster's axes, as the kit defines them."""

    def __init__(s):
        s.q, s.l, s.R, s.T = {}, {}, {}, {}

    def set(s, b, q, loc=(0, 0, 0)):
        """q: rotation relative to the parent."""
        p = PAR[b]
        R0, T0 = (s.R[p], s.T[p]) if p else (Quaternion(), Vector())
        s.q[b], s.l[b] = q, Vector(loc)
        s.R[b] = R0 @ q
        s.T[b] = T0 + R0 @ (HEAD[b] + Vector(loc)) - s.R[b] @ HEAD[b]

    def aim(s, b, R):
        """R: rotation in the world."""
        p = PAR[b]
        s.set(b, (s.R[p].inverted() if p else Quaternion()) @ R)

    def at(s, b, x):
        return np.array(s.R[b] @ Vector(x) + s.T[b])

    def two(s, up, low, end, target, pole, hinge, sign):
        """Two-bone reach. hinge: rest axis of the joint."""
        P = s.at(PAR[up], HEAD[up])
        u0, f0 = np.array(HEAD[low] - HEAD[up]), np.array(HEAD[end] - HEAD[low])
        a, b = np.linalg.norm(u0), np.linalg.norm(f0)
        d = np.asarray(target, float) - P
        D = np.clip(np.linalg.norm(d), abs(a - b) + .02, (a + b) * .998)
        u = unit(d)
        k = unit(np.asarray(pole, float) - u * np.dot(pole, u))
        x = (a * a + D * D - b * b) / (2 * D)
        K = P + u * x + k * math.sqrt(max(a * a - x * x, 0))
        E = P + u * D
        h = sign * np.cross(u, k)
        hinge = np.asarray(hinge, float)
        s.aim(up, Mq(frame3(K - P, h) @ frame3(u0, hinge).T))
        s.aim(low, Mq(frame3(E - K, h) @ frame3(f0, hinge).T))
        return unit(E - K)


# The ready stance. Hands are measured from the hips' rest place, so they travel with the body.
STANCE = dict(
    hips=(0, .06, -.115, 0, 0, -20), waist=(-2, 0, -4), chest=(-3, 0, 2), head=(6, 0, 4),
    hr=(-.66, -.06, 1.42), pr=(-.8, .7, -.1), sd=(-.62, -.62, -.60),
    hl=(.50, -.36, 1.45), pl=(.9, .5, -.6), sh=(-4, 0, 16),
    fl=(.07, -.26, 0, 12, 0), fr=(-.13, .24, 0, -48, 0), kl=(.25, -1, 0), kr=(-.75, -.8, 0),
    wu=(0, 0, 1), wd=(0, 0, 1), flex=(0, 0))


def solve(c, ref=None):
    """One frame of controls -> Body. ref: the solved stance, for parts that follow others only in part."""
    B = Body()
    B.set('root', Quaternion())
    hl = np.array(c['hips'][:3])
    B.set('hips', quat(c['hips'][3:]), hl)
    B.set('waist', quat(c['waist']))
    B.set('chest', quat(c['chest']))
    H = quat(c['head'])
    N = B.R['chest'].slerp(H, .45)
    B.aim('neck', N)
    B.aim('head', H)
    f = B.two('arm1.R', 'arm2.R', 'hand.R', hl + c['hr'], c['pr'], (0, 0, 1), -1)
    d = unit(c['sd'])
    e = np.asarray(c['se'], float) if 'se' in c and np.linalg.norm(c['se']) > .05 else f
    e = unit(e - d * np.dot(e, d))
    B.aim('hand.R', Mq(np.stack([-e, -d, np.cross(e, d)], 1)))
    B.set('sword', Quaternion())
    B.two('arm1.L', 'arm2.L', 'hand.L', hl + c['hl'], c['pl'], (0, 0, 1), 1)
    B.set('hand.L', Quaternion())
    B.aim('shield', quat(c['sh']))
    for q, s in (('.L', 1), ('.R', -1)):
        x, y, z, yaw, pitch = c['fl' if s > 0 else 'fr']
        F = quat((pitch, 0, yaw))
        ball = np.array(HEAD['toe' + q]) + (x, y, z)
        an = ball + np.array(F @ (HEAD['foot' + q] - HEAD['toe' + q]))
        B.two('leg1' + q, 'leg2' + q, 'foot' + q, an, c['kl' if s > 0 else 'kr'], (1, 0, 0), -1)
        B.aim('foot' + q, F)
        B.aim('toe' + q, quat((min(pitch, 0) if z < .02 else pitch * .6, 0, yaw)))
        # Skirt plates ride on the thigh.
        t = np.array(B.q['leg1' + q] @ (HEAD['leg2' + q] - HEAD['leg1' + q]))
        fwd, out = math.degrees(math.atan2(-t[1], -t[2])), math.degrees(math.atan2(s * t[0], -t[2]))
        B.set('tasF' + q, quat((-max(fwd - 6, 0) * .95 + max(-fwd, 0) * .1, -s * max(out - 4, 0) * .5, 0)))
        B.set('tasS' + q, quat((-fwd * .45, -s * max(out - 2, 0) * .95, 0)))
        A = B.q['arm1' + q]
        D = A @ ref.q['arm1' + q].inverted() if ref else Quaternion()
        B.set('pad1' + q, Quaternion().slerp(D, .30))
        B.set('pad2' + q, Quaternion().slerp(D, .62))
        # Wings: sweep (+ back), lift (+ down), spread, and a flex that runs out along the fan.
        for w, k, als in (('wing1', 'wu', UP), ('wing2', 'wd', LOW)):
            sw_, li, sp = c[k]
            B.set(w + q, quat((0, s * li, s * sw_)))
            for i, al in enumerate(als):
                j = i + 1 + (4 if w == 'wing2' else 0)
                fl = c['flex'][0] * math.sin(c['flex'][1] - .55 * j)
                B.set(f'vane{j}{q}', quat((fl * .7, s * ((sp - 1) * (al - als[0]) + fl), 0)))
    return B


def pchip(x, y, q):
    """Monotone cubic through the keys: no overshoot, and a held value stays held."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h, dl = np.diff(x), np.diff(y, axis=0) / np.diff(x)[:, None]
    g = np.zeros_like(y)
    for i in range(1, len(x) - 1):
        w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
        ok = dl[i - 1] * dl[i] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            g[i] = np.where(ok, (w1 + w2) / (w1 / dl[i - 1] + w2 / dl[i]), 0)
    i = int(np.clip(np.searchsorted(x, q, 'right') - 1, 0, len(x) - 2))
    t = (q - x[i]) / h[i]
    return (y[i] * (1 + 2 * t) * (1 - t) ** 2 + g[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t)
            + g[i + 1] * h[i] * t * t * (t - 1))


def controls(keys, L, extra=None):
    """keys {frame: {control: value}} -> fn(frame) -> controls. Starts and ends in the stance."""
    tr = {}
    for k, v in STANCE.items():
        t = {0: v, L: v}
        t.update({f: p[k] for f, p in keys.items() if k in p})
        fr = sorted(t)
        tr[k] = (fr, [t[f] for f in fr])

    def fn(f):
        c = {k: pchip(fr, v, f) for k, (fr, v) in tr.items()}
        return extra(f, c) if extra else c
    return fn


# ---------------------------------------------------------------- cloth

REST = [np.array([cape_pt(s, v) for v in VV]) for s in (-.9, -.45, 0, .45, .9)]
TREST = [np.array([np.array(m.bones[b][0]) for b in TAB] + [m.bones[TAB[-1]][1]])]


class Cloth:
    """Chains of points under gravity, wind and drag, held apart sideways and kept off the legs and the floor."""

    def __init__(s, rest, bone, wind, pins=1, stiff=.0):
        s.rest, s.bone, s.wind, s.pins, s.stiff = np.array(rest), bone, wind, pins, stiff
        s.x = s.rest.copy()
        s.p = s.x.copy()
        s.len = np.linalg.norm(np.diff(s.rest, axis=1), axis=2)
        s.side = np.linalg.norm(np.diff(s.rest, axis=0), axis=2) if len(rest) > 1 else None

    def step(s, R, T, caps, t, dt):
        goal = s.rest @ np.array(R).T + T
        a = np.array([0, 0, -9.8]) + s.wind(t, s.x)
        v = (s.x - s.p) * .965
        s.p = s.x.copy()
        s.x = s.x + v + a * dt * dt
        n = s.x.shape[1]
        w = s.stiff * np.linspace(1, 0, n)[None, :, None] ** 2
        s.x = s.x + (goal - s.x) * w
        for _ in range(5):
            s.x[:, :s.pins] = goal[:, :s.pins]
            if s.side is not None:
                d = s.x[1:] - s.x[:-1]
                L = np.linalg.norm(d, axis=2) + 1e-9
                k = np.clip(L, s.side * .72, s.side * 1.12)
                f = d * ((L - k) / L * .5)[..., None]
                s.x[:-1] += f
                s.x[1:] -= f
            for A, Bb, r in caps:
                ab = Bb - A
                q = np.clip(((s.x - A) @ ab) / (ab @ ab), 0, 1)
                d = s.x - (A + q[..., None] * ab)
                L = np.linalg.norm(d, axis=2) + 1e-9
                s.x += d * (np.maximum(r - L, 0) / L)[..., None]
            s.x[..., 2] = np.maximum(s.x[..., 2], .05)
            for i in range(1, n):
                d = s.x[:, i] - s.x[:, i - 1]
                s.x[:, i] = s.x[:, i - 1] + d * (s.len[:, i - 1] / (np.linalg.norm(d, axis=1) + 1e-9))[:, None]
        s.x[:, :s.pins] = goal[:, :s.pins]


def capsules(B):
    out = [(B.at('hips', (0, .03, 1.2)), B.at('chest', (0, .03, 1.75)), .21)]
    for q, s in (('.L', 1), ('.R', -1)):
        h, k, a = (B.at(b + q, HEAD[b + q]) for b in ('leg1', 'leg2', 'foot'))
        out += [(h, k, .175), (k, a, .15)]
    return out


def cloth_pose(B, x, rest, names, par, side):
    """Chain points -> bone rotations."""
    for c, row in enumerate(names):
        a, b = max(c - 1, 0), min(c + 1, len(names) - 1)
        for i, n in enumerate(row):
            sv = lambda p: (p[b, i] + p[b, i + 1] - p[a, i] - p[a, i + 1]) if b > a else np.array(B.R[par] @ Vector((1, 0, 0)))
            s0 = (rest[b, i] - rest[a, i]) if b > a else V(1, 0, 0)
            R = frame3(x[c, i + 1] - x[c, i], sv(x)) @ frame3(rest[c, i + 1] - rest[c, i], s0).T
            B.aim(n, Mq(R))


SETTLED = {}


def bake(fn, L, loop=False, step=2, fine=(0, 0), gust=lambda f: 0.0, breeze=1.0):
    """Solve every frame, run the cloth, and return clip keys on top of the stance."""
    T0 = 80.0

    def wind(t, x):
        w = 2 * math.pi * t / (L if loop else T0)
        k = 1 if loop else 1.0
        a = np.zeros_like(x)
        ph = x[..., 0] * 2.5 - x[..., 2] * 2.2
        a[..., 1] = breeze * (3.0 + 1.3 * np.sin(w * k + ph) + .8 * np.sin(2 * w * k + ph * 1.7)) + gust(t)
        a[..., 0] = breeze * (1.0 * np.sin(w * k + 1.3 + x[..., 2] * 2) + .6)
        return a
    stance = STANCE if ref is None else None
    body = [solve(fn(f), ref) for f in range(L + 1)]
    cl = {'cape': Cloth(REST, 'chest', wind, 1, .004), 'tab': Cloth(TREST, 'hips', lambda t, x: wind(t, x) * .12, 1, .02)}
    if SETTLED:
        for k, c in cl.items():
            c.x, c.p = SETTLED[k][0].copy(), SETTLED[k][1].copy()
    sub, dt = 4, 1 / 30 / 4
    pos = {k: [] for k in cl}
    runs = 4 if loop else 1
    for r in range(runs):
        for k in pos:
            pos[k] = [cl[k].x.copy()]
        for f in range(L):
            A, Bn = body[f], body[f + 1]
            ca, cb = capsules(A), capsules(Bn)
            for j in range(1, sub + 1):
                t = j / sub
                caps = [(a0 * (1 - t) + a1 * t, b0 * (1 - t) + b1 * t, rr) for (a0, b0, rr), (a1, b1, _) in zip(ca, cb)]
                for k, c in cl.items():
                    R = A.R[c.bone].slerp(Bn.R[c.bone], t).to_matrix()
                    T = np.array(A.T[c.bone].lerp(Bn.T[c.bone], t))
                    c.step(R, T, caps, f + t, dt)
            for k in pos:
                pos[k].append(cl[k].x.copy())
    if loop:
        for k, c in cl.items():
            SETTLED[k] = (pos[k][0].copy(), pos[k][0] - (c.x - c.p))
    for k in pos:
        for f in range(L + 1):
            if loop:
                pos[k][f] = pos[k][f] + (pos[k][0] - pos[k][L]) * (f / L) ** 1 if f else pos[k][0]
            else:
                w = float(smoothstep(f, L - 18, L))
                pos[k][f] = pos[k][f] * (1 - w) + SETTLED[k][0] * w
    out = []
    for f, B in enumerate(body):
        cloth_pose(B, pos['cape'][f], np.array(REST), CAPE, 'chest', None)
        cloth_pose(B, pos['tab'][f], np.array(TREST), [TAB], 'hips', None)
        out.append(B)
    keep = sorted({f for f in range(0, L + 1, step)} | set(range(*fine)) | {L})
    return out, keep


def keys_of(bodies, keep, st):
    e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
    return {f: {b: dict(rot=e(bodies[f].q[b] @ st.q[b].inverted()), loc=tuple(bodies[f].l[b] - st.l[b])) for b in st.q if b != 'root'}
            for f in keep}


# ---------------------------------------------------------------- idle

ref = None
ref = solve({k: np.array(v, float) for k, v in STANCE.items()})
IDLE = 80


def breathe(f, c):
    w = 2 * math.pi * f / IDLE
    s, l = math.sin(w), math.sin(w - .7)
    up_ = (1 - math.cos(w)) / 2
    c['hips'] = c['hips'] + (.006 * s, 0, -.016 * up_, .6 * s, 0, 0)
    c['chest'] = c['chest'] + (-2.4 * up_, .5 * s, 0)
    c['head'] = c['head'] + (1.2 * l, 0, 2.0 * s)
    c['hr'] = c['hr'] + (-.012 * up_, 0, .02 * up_)
    c['sd'] = c['sd'] + (0, .02 * s, .04 * l)
    c['hl'] = c['hl'] + (.008 * up_, -.008 * up_, .018 * up_)
    c['sh'] = c['sh'] + (.8 * l, .8 * s, 0)
    c['wu'] = c['wu'] + (4 * s, -2.5 * up_, .07 * up_)
    c['wd'] = c['wd'] + (4 * l, 2.0 * up_, .07 * up_)
    c['flex'] = np.array((1.6, w))
    return c


idle, keep = bake(controls({}, IDLE, breathe), IDLE, True, 4)
ST = idle[0]
_e = lambda q: tuple(math.degrees(a) for a in q.to_euler('XYZ'))
m.stance({b: dict(rot=_e(ST.q[b]), loc=tuple(ST.l[b])) for b in ST.q if b != 'root'})
m.clip('idle', IDLE, keys_of(idle, keep, ST), loop=True)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '_solhart_wip.py')).read()) if os.path.exists(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '_solhart_wip.py')) else None

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=30, yaw=35, pitch=6), ao=.5, ao_tint='#4a3a70')
