"""Zephrax, Tempest Roc - an armoured storm eagle."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

m = Monster('zephrax', 'Zephrax, Tempest Roc', attribute='WIND', type='Winged Beast', level=6, atk=2400, defense=1900,
            accent='#8dff5a',
            lore='It nests in the eye of a storm that has never stopped. Sailors count its wing beats, '
                 'for on the ninth the sky comes down.')

NIGHT, EMERALD, TEAL, TURQ, ICE, WHITE = '#06302f', '#0b5a4a', '#10877c', '#2fd3c6', '#a9f5e6', '#f4fff8'
LIME, GOLD0, GOLD1, GOLD2 = '#8dff5a', '#8a4a10', '#e09a22', '#ffe07a'
A3 = lambda *p: np.asarray(p, float)
rad, sin, cos = math.radians, lambda d: math.sin(math.radians(d)), lambda d: math.cos(math.radians(d))
lerp = lambda a, b, t: np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t

# ---------------------------------------------------------------- skeleton
HEAD = A3(0, -.26, 2.46)                     # neck joint; the head is modelled around it, then scaled by HS
HS = 1.1
hd = lambda x, y, z: HEAD + A3(x, y, z) * HS

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .2, 1.2), (0, .1, 1.45), 'root')
m.bone('spine', (0, .1, 1.45), (0, 0, 1.7), 'hips')
m.bone('chest', (0, 0, 1.7), (0, -.03, 2.05), 'spine')
m.bone('neck1', (0, -.03, 2.05), (0, -.14, 2.26), 'chest')
m.bone('neck2', (0, -.14, 2.26), HEAD, 'neck1')
m.bone('head', HEAD, hd(0, -.1, .3), 'neck2')
m.bone('jaw', hd(0, -.08, .035), hd(0, -.34, .0), 'head')
m.bone('crest', hd(0, .02, .22), hd(0, .22, .42), 'head')

S, E, W, T = A3(.38, .14, 1.97), A3(.88, .24, 2.07), A3(1.40, .14, 2.31), A3(1.74, .10, 2.28)
m.chain('arm', [S, E, W, T], 'chest', '.L')
m.bone('pad.L', (.36, .02, 2.02), (.62, -.06, 2.16), 'chest')
NP = 9
PRIM = []                                    # (root, angle below horizontal, length)
for i in range(NP):
    t = i / (NP - 1)
    PRIM.append((lerp(W, T, .02 + .95 * t) + A3(0, 0, -.01), -86 + 76 * t ** 1.05, .94 + .36 * math.sin(math.pi * (.12 + .68 * t))))
ray = lambda a: A3(cos(a), 0, sin(a))
for i, (p, a, l) in enumerate(PRIM):
    m.bone(f'prim{i + 1}.L', p, p + ray(a) * .4, 'arm3.L')
NS = 8
SECO = []
for i in range(NS):
    t = i / (NS - 1)
    SECO.append((lerp(E, W, -.02 + .98 * t) + A3(0, 0, -.02), -104 + 16 * t, .74 + .2 * t))
for i in range(4):
    p, a, l = SECO[2 * i]
    m.bone(f'sec{i + 1}.L', p, p + ray(a) * .35, 'arm2.L')
m.bone('ter.L', lerp(S, E, .5), lerp(S, E, .5) + ray(-104) * .3, 'arm1.L')

KNEE, HOCK, ANK = A3(.33, -.14, 1.02), A3(.35, .24, .62), A3(.38, -.02, .11)
m.chain('leg', [(.23, .12, 1.27), KNEE, HOCK, ANK], 'hips', '.L')
m.bone('foot.L', ANK, ANK + A3(0, -.12, -.04), 'leg3.L')
m.bone('toeF.L', ANK + A3(0, -.06, -.02), ANK + A3(0, -.35, -.04), 'foot.L')
m.bone('toeB.L', ANK + A3(0, .04, -.02), ANK + A3(0, .28, -.04), 'foot.L')

m.bone('tail', (0, .36, 1.12), (0, .7, 1.0), 'hips')
TAIL = [A3(.07, .6, 1.05), A3(.22, 1.05, .86), A3(.44, 1.5, .72), A3(.72, 1.95, .8)]
m.chain('tl', TAIL, 'tail', '.L')
PLUME = [A3(.32, .22, 1.24), A3(.64, .5, 1.24), A3(1.0, .85, 1.05), A3(1.34, 1.25, 1.06)]
m.chain('pl', PLUME, 'hips', '.L')
m.mirror_bones()

BODY = ['hips', 'spine', 'chest', 'neck1', 'neck2', 'head', 'arm1.L', 'arm1.R', 'leg1.L', 'leg1.R', 'leg2.L', 'leg2.R', 'tail']


# ---------------------------------------------------------------- feathers
SHAPES = {   # (t along the feather, half width on the leading side, on the trailing side)
    'blade': [(0, .22, .22), (.07, .5, .5), (.25, .78, .95), (.5, .74, 1), (.515, .74, .74), (.68, .62, .8),
              (.695, .62, .55), (.86, .4, .42), (1, .3, -.3)],
    'notch': [(0, .35, .35), (.2, .8, .85), (.5, .95, 1), (.52, .95, .78), (.78, .8, .85), (1, .15, -.15)],
    'point': [(0, .4, .4), (.3, .85, .85), (.6, 1, 1), (.82, .68, .68), (1, 0, 0)],
    'scale': [(0, .5, .5), (.4, .95, .95), (.66, 1, 1), (.86, .62, .62), (1, 0, 0)],
    'long': [(0, .5, .5), (.35, 1, 1), (.65, .8, .8), (1, 0, 0)],
}


def feather(length, width, shape='point', stops=((0, EMERALD), (1, TURQ)), ridge=.018, thick=.012, sweep=0., curve=0.,
            flat=False):
    """Grows along +Z, front towards -Y, leading edge towards -X. stops: [(t, colour)], close t's make a hard band.
    flat: no ridge on the back, a quarter fewer triangles, for feathers seen from one side."""
    rows = SHAPES[shape]
    ts = sorted({t for t, _, _ in rows} | {t for t, _ in stops if 0 < t < 1})
    tr, lr, rr = zip(*rows)
    st = [t for t, _ in stops]
    sc = np.array([rgb(c) for _, c in stops])
    v, col, f, k = [], [], [], 3 if flat else 4
    for t in ts:
        l, r = np.interp(t, tr, lr) * width / 2, np.interp(t, tr, rr) * width / 2
        x, y, z = sweep * length * t * t, -curve * length * t * t, t * length
        h = ridge * (1 - .85 * t)
        mid = x + (r - l) / 2
        c = np.array([np.interp(t, st, sc[:, q]) for q in range(3)])
        cs = c * (1 - .3 * (1 - t))
        v += [(x - l, y, z), (mid, y - thick / 2 - h, z), (x + r, y, z), (mid, y + thick / 2 + h * .6, z)][:k]
        col += [(*c, 1), (*cs, 1), (*(c * .86), 1), (*cs, 1)][:k]
    for i in range(len(ts) - 1):
        a, b = k * i, k * i + k
        f += [(a + j, a + (j + 1) % k, b + (j + 1) % k, b + j) for j in range(k)]
    f += [tuple(range(k))[::-1]]
    return Geo(v, f, col, sharp=30)


def bands(*q):
    """bands('c0', .5, 'c1', .8, 'c2') -> stops with a short, crisp change at .5 and .8."""
    out = [(0, q[0])]
    for i in range(1, len(q), 2):
        out += [(q[i] - .012, q[i - 1]), (q[i] + .012, q[i + 1])]
    return out + [(1, q[-1])]


def gold(g, lo=GOLD1, hi=GOLD2, axis='z'):
    return g.grad(lo, hi, axis).use('metal')


def gplume(l, w, lo=GOLD0, hi=GOLD2, **kw):
    """A feather of beaten gold, for the armour."""
    return feather(l, w, kw.pop('shape', 'point'), [(0, lo), (.6, GOLD1), (1, hi)], ridge=kw.pop('ridge', .03), thick=.02, **kw).use('metal')


COUNT = {}


def tally(tag):
    n = sum(len(q) - 2 for g in m.parts for q in g.f)
    COUNT[tag] = n - sum(COUNT.values())


# ---------------------------------------------------------------- body
torso = tube([(0, .42, 1.09), (0, .24, 1.2), (0, .1, 1.44), (0, -.05, 1.74), (0, -.02, 2.0), (0, -.12, 2.23), (0, -.26, 2.5)],
             [(.12, .09), (.26, .22), (.33, .31), (.45, .43), (.37, .33), (.17, .18), (.14, .15)], sides=20)
parts = [torso, ball((.2, .22, .3)).rot(-14, 0, 0).move(0, -.36, 1.74)]      # keel
for q in (1, -1):
    parts.append(ball((.2, .2, .22)).move(q * .36, .06, 1.92))              # shoulder
    parts.append(tube([(q * .2, .16, 1.34), (q * .31, -.01, 1.1), (q * .34, .07, .88), (q * .35, .2, .68)],
                      [.2, .235, .175, .08], sides=14))
    parts.append(tube([(q * .3, .12, 1.95), S * [q, 1, 1] + A3(q * .2, .03, .02), E * [q, 1, 1]], [.17, .13, .09]))
body = fuse(parts, voxel=.035, tris=3600)
body.grad(TEAL, NIGHT, 'y', lo=-.3, hi=.3)
body.tint(ICE, lambda v, n: smoothstep(-n[:, 1], .1, .7) * smoothstep(v[:, 2], 1.1, 1.4))
m.add(body, bones=BODY, power=5)
bvh = BVHTree.FromPolygons([tuple(p) for p in body.v], body.f)


def surf(c, d, far=.9, tree=None):
    c, d = Vector(c), Vector(d).normalized()
    hit = (tree or bvh).ray_cast(c + d * far, -d, far)
    if hit[0] is None:
        return None
    n = hit[1] if hit[1].dot(d) > 0 else -hit[1]
    return hit[0], n


def coat(axis, rows, colour, bones=BODY, power=5, shape='scale', keep=lambda p, n: True, lift=.16, seed=1, tree=None):
    """Shingle feathers over a surface. axis: points from the top down. rows: (t, count, half angle, length, width)."""
    ax = spline(axis, 12)
    rs = np.random.RandomState(seed)
    out = None
    for k, (t, n, half, l, w) in enumerate(rows):
        x = t * (len(ax) - 1)
        i = min(int(x), len(ax) - 2)
        c = lerp(ax[i], ax[i + 1], x - i)
        down = Vector(ax[min(i + 3, len(ax) - 1)] - ax[max(i - 2, 0)]).normalized()
        for j in range(n):
            full = half > 179
            a = -half + 2 * half * (j + (.5 + .5 * (k % 2) if full else 0)) / (n if full else max(n - 1, 1))
            d = Vector((sin(a), 0, cos(a))) if abs(down.y) > .8 else Vector((sin(a), -cos(a), 0))
            d = (d - down * d.dot(down)).normalized()
            h = surf(c, d, tree=tree)
            if h is None or not keep(*h):
                continue
            p, nn = h
            tan = (down - nn * down.dot(nn)).normalized()
            jit = rs.uniform(-1, 1)
            g = feather(l * (1 + .08 * jit), w, shape, colour(p, nn), ridge=.02, curve=-.06, flat=True)
            g.aim(p - nn * .004, tan + nn * lift + tan.cross(nn) * jit * .05, nn)
            out = g if out is None else out + g
    out.sharp = 30
    m.add(out, bones=bones, power=power)


def torso_col(p, n):
    f = -n.y
    if f > .35:
        return bands(ICE, .6, WHITE) if p.z > 1.62 else bands(TURQ, .62, ICE)
    if f > -.2:
        return bands(TEAL, .66, TURQ)
    return bands(NIGHT, .7, EMERALD)


coat([(0, -.02, 2.08), (0, -.05, 1.8), (0, .08, 1.5), (0, .22, 1.22), (0, .3, 1.1)],
     [(.12, 14, 180, .28, .21), (.28, 16, 180, .27, .21), (.43, 16, 180, .26, .2), (.58, 14, 180, .25, .19),
      (.72, 13, 180, .24, .18), (.86, 11, 180, .23, .17)],
     torso_col, keep=lambda p, n: not (abs(p.x) > .3 and p.z > 1.78 and n.y > -.6) and not (abs(p.x) > .3 and p.z < 1.32) and p.z < 1.99)
tally('body')
# Neck hackles: long and pointed, standing off a little.
coat([(0, -.3, 2.58), (0, -.19, 2.36), (0, -.08, 2.13), (0, -.03, 1.98)],
     [(.18, 11, 180, .24, .12), (.36, 12, 180, .28, .14), (.55, 13, 180, .32, .16), (.74, 15, 180, .34, .19)],
     lambda p, n: bands(ICE, .5, WHITE) if n.y < .1 else bands(EMERALD, .6, TEAL),
     bones=['chest', 'neck1', 'neck2', 'head'], lift=.3, seed=2, shape='long')
for q in (1, -1):
    coat([(q * .21, .14, 1.38), (q * .31, -.01, 1.1), (q * .34, .07, .88), (q * .35, .19, .68)],
         [(.1, 9, 180, .26, .18), (.28, 11, 180, .26, .18), (.46, 11, 180, .25, .17), (.64, 10, 180, .23, .14), (.8, 9, 180, .22, .11)],
         lambda p, n: bands(TURQ, .62, ICE) if n.y < -.2 else bands(TEAL, .62, TURQ) if n.y < .3 else bands(NIGHT, .6, EMERALD),
         bones=['hips', 'leg1.L', 'leg2.L'] if q > 0 else ['hips', 'leg1.R', 'leg2.R'], power=4, seed=3, lift=.2,
         keep=lambda p, n, q=q: p.x * q > .06)
tally('neck, thighs')

# ---------------------------------------------------------------- wings
for i, (p, a, l) in enumerate(PRIM):
    b, y = f'prim{i + 1}.L', -.012 * (i - 4)
    d = ray(a)
    blade = feather(l, .27, 'blade', bands(EMERALD, .34, TEAL, .56, TURQ, .8, WHITE), ridge=.022, sweep=-.06, curve=.03)
    m.add(blade.rot(0, 0, 7).aim(p + A3(0, y, 0), d), b, mirror=True)
    for s_, c in ((-1, bands(TEAL, .7, TURQ)), (1, bands(NIGHT, .7, EMERALD))):
        cov = feather(l * .48, .21, 'point', c, ridge=.02, flat=True)
        m.add(cov.rot(0, 0, 7).aim(p + A3(0, y + s_ * .035, .015), d + A3(0, -s_ * .03, 0), (0, s_, 0)), b, mirror=True)
for i, (p, a, l) in enumerate(SECO):
    b, y = f'sec{i // 2 + 1}.L', -.012 * (i - 4)
    d = ray(a)
    fe = feather(l, .27, 'notch', bands(EMERALD, .4, TEAL, .68, TURQ, .88, WHITE), ridge=.022, sweep=-.03, curve=.03)
    m.add(fe.rot(0, 0, 7).aim(p + A3(0, y, 0), d), b, mirror=True)
    for s_, c in ((-1, bands(TEAL, .7, TURQ)), (1, bands(NIGHT, .7, EMERALD))):
        cov = feather(l * .56, .23, 'point', c, ridge=.02, flat=True)
        m.add(cov.rot(0, 0, 7).aim(p + A3(0, y + s_ * .045, .02), d + A3(0, -s_ * .03, 0), (0, s_, 0)), b, mirror=True)
for i in range(4):
    p = lerp(S, E, .28 + .22 * i) + A3(0, 0, -.02)
    fe = feather(.62 + .05 * i, .25, 'notch', bands(NIGHT, .5, EMERALD, .8, TEAL), ridge=.022, curve=.03)
    m.add(fe.rot(0, 0, 7).aim(p + A3(0, -.01 * i, 0), ray(-108 + 2 * i)), 'ter.L', mirror=True)
# Small coverts over the arm, front and back, each on the bone it sits on.
ARM = spline([S, E, W, T], 10)
for row, (n, drop, l, w, off) in enumerate([(12, .02, .32, .19, .075), (13, -.05, .25, .18, .1)]):
    for i in range(n):
        x = (.35 + (2.62) * (i + .5 * (row % 2)) / (n - .5)) * 10
        k = min(int(x), len(ARM) - 2)
        p = lerp(ARM[k], ARM[k + 1], x - k)
        b = ['arm1.L', 'arm2.L', 'arm3.L'][min(int(x / 10), 2)]
        a = np.interp(x, [3, 10, 20, 27, 30], [-104, -103, -88, -45, -22])
        for s_, c in ((-1, bands(TURQ, .62, ICE)), (1, bands(EMERALD, .62, TEAL))):
            g = feather(l, w, 'scale', c, ridge=.02, flat=True)
            m.add(g.aim(p + A3(0, s_ * off * .7, .06 - drop), ray(a) + A3(0, s_ * .05, 0), (0, s_, 0)), b, mirror=True)
arm = tube([S, E, W, T, T + A3(.1, -.01, -.04)], [.12, .095, .085, .06, .02], sides=10, res=4).paint(TEAL)
arm.tint(NIGHT, lambda v, n: smoothstep(n[:, 1], -.2, .5))
m.add(arm, bones=['arm1.L', 'arm2.L', 'arm3.L'], power=6, mirror=True)
# Golden bracer and thumb talon on the wrist.
m.add(gold(tube([W + A3(-.02, 0, .03), W + A3(.05, -.05, .19), W + A3(.19, -.1, .31)], [.06, .042, 0], sides=8, res=4)), 'arm3.L', mirror=True)
m.add(gold(tube([W + A3(-.14, .01, -.06), W + A3(-.04, 0, -.01)], [.112, .108], sides=10, res=1, cap='flat', sharp=30)), 'arm2.L', mirror=True)
tally('wings')

# ---------------------------------------------------------------- tail and hip plumes
for i in range(7):
    k = i - 3
    fe = feather(.8 + .12 * abs(k), .25, 'notch', bands(NIGHT, .45, EMERALD, .68, TEAL, .88, TURQ), ridge=.02, curve=-.05)
    m.add(fe.aim((.045 * k, .44, 1.1 - .012 * abs(k)), (.17 * k, 1, -.36 + .02 * abs(k)), (0, .3, 1)), 'tail')


def streamer(path, widths, cols, res=4, up=(0, 0, 1)):
    """A long feather that bends along a chain."""
    g = tube(path, [(w, .02 if w else 0) for w in widths], res=res, section=[(1, 0), (0, 1), (-1, 0), (0, -1)], cap='none', sharp=30, up=up)
    sp = spline(path, res)
    t = np.array([np.argmin(((sp - p) ** 2).sum(1)) for p in g.v]) / (len(sp) - 1)
    st, sc = [a for a, _ in cols], np.array([rgb(c) for _, c in cols])
    g.col[:, :3] = np.stack([np.interp(t, st, sc[:, k]) for k in range(3)], 1)
    return g


SCOL = [(0, NIGHT), (.3, EMERALD), (.55, TEAL), (.7, TURQ), (.8, TURQ), (.86, WHITE), (1, WHITE)]
m.add(streamer(TAIL + [A3(.92, 2.2, .98)], [.06, .1, .11, .15, 0], SCOL, up=(.6, 0, .8)), bones=['tl1.L', 'tl2.L', 'tl3.L'], power=6, mirror=True)
m.add(streamer([A3(.03, .5, 1.07), A3(.09, 1.0, .88), A3(.19, 1.4, .78), A3(.33, 1.74, .82)], [.06, .1, .13, 0], SCOL, up=(.5, 0, .85)),
      bones=['tail', 'tl1.L', 'tl2.L'], power=6, mirror=True)
m.add(streamer(PLUME + [A3(1.54, 1.5, 1.18)], [.05, .08, .085, .14, 0], SCOL, up=(-.6, -.2, .8)), bones=['pl1.L', 'pl2.L', 'pl3.L'], power=6, mirror=True)
for i, (a, e, l) in enumerate([(12, -4, .78), (28, -20, .72), (44, -36, .63), (60, -52, .52)]):
    d = A3(cos(a) * .75, sin(a) + .3, sin(e))
    fe = feather(l, .2, 'blade', bands(EMERALD, .35, TEAL, .6, TURQ, .82, WHITE), ridge=.02, curve=-.04)
    m.add(fe.aim(PLUME[0] + A3(.02, .02, -.02 - .03 * i), d, (.6, -.6, .5)), 'pl1.L', mirror=True)
tally('tail, plumes')

# ---------------------------------------------------------------- legs
SCALE0, SCALE1 = '#a8561a', '#ffb93c'
shin = tube([HOCK + A3(0, 0, .06), HOCK, lerp(HOCK, ANK, .5), ANK], [.07, .09, .07, .09], sides=10, res=4)
m.add(shin.grad(SCALE0, SCALE1, lo=.1, hi=.65).use('bone'), bones=['leg2.L', 'leg3.L', 'foot.L'], power=6, mirror=True)
m.add(ball((.11, .11, .075), 14, 8).move(*(ANK + A3(0, -.01, -.025))).paint(SCALE1).use('bone'), 'foot.L', mirror=True)
for i in range(4):                           # scutes down the back of the shank
    q = lerp(HOCK, ANK, .12 + .22 * i)
    m.add(plate([(-.06, -.07), (.06, -.07), (.07, .03), (0, .09), (-.07, .03)], thick=.015, bulge=.03, rings=2)
          .aim(q + A3(0, .07 - .004 * i, .03), HOCK - ANK, (0, 1, .4)).paint(SCALE1).use('bone'), 'leg3.L', mirror=True)


def toe(root, a, l, bone):
    d = A3(sin(a), -cos(a), 0)
    up = A3(0, 0, 1)
    p = [root, root + d * l * .4 + up * .045, root + d * l * .75 + up * .012, root + d * l + up * .012]
    m.add(tube(p, [.066, .07, .058, .05], sides=8, res=3).grad(SCALE0, SCALE1, lo=0, hi=.15).use('bone'), bone, mirror=True)
    for i, t in enumerate((.35, .62, .88)):  # scutes across the top of the toe
        q = root + d * l * t + up * (.066 - .016 * i)
        m.add(plate([(-.058, -.05), (.058, -.05), (.062, .03), (0, .06), (-.062, .03)], thick=.015, bulge=.022, rings=2)
              .aim(q, d + up * .15, up).paint('#ffd977').use('bone'), bone, mirror=True)
    e = p[-1]
    tal = tube([e - d * .03 + up * .015, e + d * .1 + up * .065, e + d * .22 + up * .03, e + d * .265 - up * .06],
               [.052, .056, .036, 0], sides=8, res=4)
    m.add(gold(tal, GOLD1, '#fff0a8'), bone, mirror=True)


for a, l in ((-34, .29), (0, .36), (34, .29)):
    toe(ANK + A3(sin(a) * .03, -.05, -.05), a, l, 'toeF.L')
toe(ANK + A3(0, .05, -.05), 180, .18, 'toeB.L')

# Greave: a tall pointed shin plate, ridge, side wings and a gem.
gdir, gface = HOCK - ANK, A3(0, -1, -.35)
gpos = lerp(ANK, HOCK, .5) + A3(0, -.06, -.02)
gre = plate([(-.06, -.2), (.06, -.2), (.11, .02), (.095, .17), (0, .36), (-.095, .17), (-.11, .02)], thick=.025, bulge=.05, rings=3).bend_z(.12)
m.add(gold(gre).aim(gpos, gdir, gface), 'leg3.L', mirror=True)
m.add(gold(leaf(.48, .05, .02, .02, tip=.6, seg=5).move(0, -.08, -.18), GOLD2, '#fff6c8').aim(gpos, gdir, gface), 'leg3.L', mirror=True)
for q in (1, -1):
    for l, a, z in ((.34, 22, .06), (.24, 40, -.04)):
        m.add(gplume(l, .09, curve=-.2).rot(0, q * a, 0).move(q * .075, .01, z).aim(gpos, gdir, gface), 'leg3.L', mirror=True)
m.add(ball((.032, .02, .05), 10, 6).move(0, -.1, .03).aim(gpos, gdir, gface).paint(LIME).use('glow:' + LIME), 'leg3.L', mirror=True)
m.add(gold(ring(.095, .024, 16, 6), GOLD1, GOLD2, 'y').aim(ANK + A3(0, .02, .05), gdir), 'leg3.L', mirror=True)
tally('legs')

# ---------------------------------------------------------------- head
skull = fuse([ball((.14, .19, .125)).move(0, -.08, .14), ball((.1, .14, .085)).move(0, -.2, .115),
              ball((.125, .16, .12)).move(0, .04, .09), ball((.05, .09, .04)).move(.08, -.17, .185), ball((.05, .09, .04)).move(-.08, -.17, .185),
              ball((.06, .1, .05)).move(.075, -.13, .06), ball((.06, .1, .05)).move(-.075, -.13, .06)], voxel=.022, tris=1100)
skull.paint(WHITE)
stree = BVHTree.FromPolygons([tuple(p) for p in skull.v], skull.f)
H = lambda g: g.scale(HS).move(*HEAD)
EYE = {}
for q in (1, -1):
    EYE[q] = surf((0, -.2, .15), (q * .95, -.25, .08), .4, stree)
skull.tint(NIGHT, lambda v, n: smoothstep(.075 - np.linalg.norm((v - [0, -.2, .15]) * [0, .8, 1.3], axis=1), 0, .02) * (np.abs(v[:, 0]) > .05))
m.add(H(skull), 'head')
# Small white feathers swept back over cheeks and crown.
out = []
for k, (y, n, half, l, w) in enumerate([(-.12, 9, 130, .16, .1), (-.03, 9, 140, .18, .11), (.07, 9, 150, .2, .12)]):
    for j in range(n):
        a = -half + 2 * half * j / (n - 1)
        h = surf((0, y, .11), (sin(a), 0, cos(a)), .4, stree)
        if h is None or (k == 0 and abs(h[0].z - .15) < .055 and abs(h[0].x) > .05):
            continue
        p, nn = h
        tan = (Vector((0, 1, -.25)) - nn * nn.dot(Vector((0, 1, -.25)))).normalized()
        g = feather(l, w, 'scale', bands(ICE, .55, WHITE) if k < 2 else bands(TEAL, .6, TURQ), ridge=.014, flat=True)
        m.add(H(g.aim(p - nn * .004, tan + nn * .22, nn)), 'head')
BSEC = [(-1, -.5), (-.9, .15), (-.5, .75), (0, 1.05), (.5, .75), (.9, .15), (1, -.5), (.4, -.5), (-.4, -.5)]
beak = tube([(0, -.2, .125), (0, -.33, .13), (0, -.425, .105), (0, -.485, .035), (0, -.478, -.055)],
            [(.078, .074), (.062, .066), (.043, .052), (.021, .03), (0, 0)], section=BSEC, res=4, sharp=35)
beak.grad('#ffc62e', '#6a2c10', 'z', lo=.075, hi=-.045)
m.add(H(beak.use('bone')), 'head')
cere = tube([(0, -.2, .13), (0, -.275, .137)], [(.092, .086), (.078, .078)], section=BSEC, res=2, sharp=35)
m.add(H(gold(cere)), 'head')
low = tube([(0, -.12, .02), (0, -.26, .022), (0, -.385, .035)], [(.068, .03), (.054, .034), (.012, .008)], res=4, sharp=35,
           section=[(-1, .5), (-.8, -.4), (0, -1), (.8, -.4), (1, .5)])
m.add(H(low.grad('#ffc62e', '#c9670f', 'y', lo=-.4, hi=-.15).use('bone')), 'jaw')
m.add(H(ball((.05, .12, .018), 12, 6).move(0, -.22, .037).paint('#7a1524')), 'jaw')
m.add(H(leaf(.2, .045, .015, .01, seg=5).rot(82, 0, 0).move(0, -.16, .055).paint('#ff6f7d')), 'jaw')
# Eyes: slanted, lit from inside, in a dark socket under the brow.
for q in (1, -1):
    p, n = EYE[q]
    n = Vector((q * .9, -.45, .1)).normalized()
    eo = np.array([(-.062, -.03), (-.02, -.036), (.03, -.02), (.062, .03), (.02, .03), (-.04, .004)]) * [q, 1]
    m.add(H(plate(eo * 1.45, thick=.012, bulge=.012, rings=2).aim(p + n * .006, (0, 0, 1), n).paint('#041c1c')), 'head')
    eye = plate(eo, thick=.012, bulge=.022, rings=3).paint('#f4ff8a')
    eye.tint('#7dff3a', smoothstep(np.linalg.norm(eye.v[:, [0, 2]], axis=1), .025, .06))
    m.add(H(eye.aim(p + n * .016, (0, 0, 1), n).use('glow:' + LIME)), 'head')
    m.add(H(ball((.007, .014, .022), 8, 6).move(*(p + n * .036 + Vector((0, 0, -.004)))).paint('#062018')), 'head')
# Brow mask: two heavy ridges that sweep into horns, a forehead plate, cheek guards.
DIA = [(1, 0), (.55, .75), (0, 1), (-.7, .6), (-1, 0), (0, -.8)]
brow = tube([(.012, -.315, .165), (.085, -.275, .19), (.148, -.17, .243), (.19, -.0, .315), (.25, .2, .42)],
            [(.03, .032), (.045, .036), (.045, .04), (.032, .04), (0, 0)], section=DIA, res=4, sharp=35)
m.add(H(gold(brow, GOLD1, GOLD2, 'y')), 'head', mirror=True)
fore = plate([(0, -.15), (.05, -.05), (.08, .08), (0, .2), (-.08, .08), (-.05, -.05)], thick=.02, bulge=.03, rings=3)
m.add(H(gold(fore).aim((0, -.2, .235), (0, .8, .42), (0, -.42, .85))), 'head')
m.add(H(crystal(.03, .055, 6, tip=.5).aim((0, -.21, .25), (0, -.4, .85)).paint(LIME).use('glow:' + LIME)), 'head')
for l, w, d in ((.34, .1, (.3, 1, .02)), (.26, .08, (.34, 1, -.32))):
    m.add(H(gplume(l, w, GOLD1).aim((.1, -.24, .062 if l > .3 else .045), d, (1, -.25, -.1))), 'head', mirror=True)


def bolt(l, w):
    """Lightning-shaped blade growing along +Z."""
    o = [(-.3, 0), (-.24, .3), (-.62, .27), (-.34, .6), (-.62, .57), (.1, 1), (.05, .62), (.36, .65), (.2, .32), (.6, .35), (.34, 0)]
    return [(x * w, z * l) for x, z in o]


for x, l, w, d, fc, tw in ((0, .66, .24, (0, .86, .62), (1, 0, 0), 1), (.05, .6, .22, (.34, .86, .52), (.8, -.45, .35), 0),
                           (.09, .5, .19, (.62, .8, .28), (.6, -.5, .6), 0), (.1, .36, .15, (.74, .7, .0), (.5, -.5, .7), 0)):
    for th, sc, c0, c1, mat in ((.026, 1, EMERALD, TURQ, 'skin'), (.038, .55, LIME, '#eaffd8', 'glow:' + LIME)):
        g = extrude(bolt(l * (1 if sc == 1 else .82), w * sc), th, bevel=0)
        if sc != 1:
            g.move(0, 0, l * .06)
        g.grad(c0, c1).use(mat)
        g.v[:, 0] -= .22 * g.v[:, 2] ** 2 / l * (-1 if x else 1)
        g.aim((x, -.02 + .04 * (x > 0), .2 - .5 * x), d, fc)
        m.add(H(g), 'crest', mirror=x > 0)
tally('head')

# ---------------------------------------------------------------- collar, pauldrons, hip guards
for k, (n, l, w, r, z, half) in enumerate(((13, .36, .2, .4, 2.05, 180), (12, .24, .17, .385, 2.09, 165))):
    for i in range(n):
        a = -half + 2 * half * (i + .5) / n
        p = A3(sin(a) * r, -.045 - cos(a) * r, z + .05 * (1 - cos(a)) / 2)
        nn = A3(sin(a), -cos(a), .5)
        m.add(gplume(l, w, GOLD0 if k == 0 else GOLD1, GOLD2, flat=True, ridge=.035).aim(p - nn * .03, A3(sin(a) * .42, -cos(a) * .42, -1), nn), 'chest')
rim = ring(1, .035, 28, 6)
rim.v = rim.v * [.365, .365, 1] + A3(0, -.045, 0)
rim.v[:, 2] += 2.1 + .07 * (rim.v[:, 1] + .4)
m.add(gold(rim), 'chest')
cen = plate([(-.15, .13), (0, .2), (.15, .13), (.17, -.06), (.08, -.2), (0, -.36), (-.08, -.2), (-.17, -.06)], thick=.03, bulge=.05, rings=3)
CP, CU, CF = A3(0, -.49, 2.0), A3(0, .3, 1), A3(0, -1, .3)
m.add(gold(cen).aim(CP, CU, CF), 'chest')
for q in (1, -1):
    for l, a in ((.34, 62), (.28, 88)):
        m.add(gplume(l, .1, GOLD1).rot(0, q * a, 0).move(q * .06, -.03, .04).aim(CP, CU, CF), 'chest')
m.add(gold(ring(.1, .024, 18, 6), GOLD0, GOLD1).aim(CP + A3(0, -.075, .02), CF, CU), 'chest')
gem = ball((.095, .05, .095), 12, 6, sharp=10).grad('#0c7d4c', '#6dff7e')
m.add(gem.aim(CP + A3(0, -.075, .02), CU, CF).use('gem'), 'chest')
sw = [(.062 * (1 - t) * cos(620 * t) , .062 * (1 - t) * sin(620 * t)) for t in np.linspace(0, .86, 12)]
sw = tube([(x, -.052 + .3 * (x * x + z * z), z) for x, z in sw], np.interp(np.linspace(0, 1, 12), [0, .5, 1], [.003, .011, .008]), sides=5, res=2, up=(0, 1, 0))
m.add(sw.aim(CP + A3(0, -.075, .02), CU, CF).paint('#e6ffc4').use('glow:' + LIME), 'chest')

PP, PU, PF = A3(.5, -.1, 2.08), A3(-.5, .1, .85), A3(.42, -.75, .5)
for l, w, a, y in ((.5, .19, 150, .03), (.54, .2, 172, .02), (.52, .2, 194, .01), (.44, .18, 216, 0)):
    m.add(gplume(l, w, GOLD0, GOLD2, curve=-.12).rot(0, a, 0).move(0, y, 0).aim(PP, PU, PF), 'pad.L', mirror=True)
cap = plate([(-.15, -.14), (0, -.24), (.15, -.14), (.18, .04), (.1, .16), (0, .22), (-.1, .16), (-.18, .04)], thick=.03, bulge=.09, rings=3)
m.add(gold(cap).aim(PP, PU, PF), 'pad.L', mirror=True)
m.add(gold(ring(.05, .016, 14, 6), GOLD0, GOLD1).aim(PP + PF * .125, PF, PU), 'pad.L', mirror=True)
m.add(ball((.045, .045, .03), 10, 6, sharp=10).aim(PP + PF * .125, PF, PU).grad('#0c7d4c', '#6dff7e').use('gem'), 'pad.L', mirror=True)
for r0, l in ((0, .42), (.09, .3)):
    b0 = PP + A3(-.02 + r0, .04, .1 - r0 * .4)
    m.add(gold(tube([b0, b0 + A3(.05, -.01, l * .5), b0 + A3(.19, .03, l)], [.06, .045, 0], sides=6, section=DIA, res=4), GOLD1, '#fff0a8'), 'pad.L', mirror=True)

for k, (a, sc) in enumerate(((14, .8), (40, 1), (66, .9))):
    p = A3(sin(a) * .36, .1 - cos(a) * .36, 1.36)
    m.add(gplume(.36 * sc, .2, GOLD0, GOLD2, flat=True, ridge=.035).aim(p, (.32 * sin(a), -.32 * cos(a), -1), (sin(a), -cos(a), .2)), 'hips', mirror=True)
belt = ring(1, .03, 24, 6)
belt.v = belt.v * [.345, .335, 1] + A3(0, .1, 1.385)
belt.v[:, 2] += .1 * (belt.v[:, 1] - .1)
m.add(gold(belt), 'hips')
m.add(crystal(.05, .07, 6, tip=.5).aim((0, -.24, 1.35), (0, -1, .1)).paint(LIME).use('glow:' + LIME), 'hips')
tally('armour')

# ---------------------------------------------------------------- pose and clips
FOLD = -84


def wing(a1, a2, a3, fold=0., sec=0., q='both'):
    """Left wing pose in absolute angles; fold 0 = fan as modelled, 1 = primaries closed, below 0 = wider."""
    p = {**both('arm1', *a1), **both('arm2', *a2), **both('arm3', *a3), **both('ter', 0, sec * .6, 0),
         **both('pad', a1[0] * .3, a1[1] * .5, a1[2] * .4)}
    for i, (_, a, _) in enumerate(PRIM):
        p.update(both(f'prim{i + 1}', 0, fold * (a - (FOLD + 2.2 * i)), 0))
    for i in range(4):
        p.update(both(f'sec{i + 1}', 0, sec * (1 - .2 * i), 0))
    return p


STANCE = {'hips': dict(loc=(0, 0, -.03), rot=(9, 0, 0)), 'chest': (4, 0, 0), 'neck1': (8, 0, 0), 'neck2': (-4, 0, 0), 'head': (-10, 0, 0), 'jaw': (3, 0, 0),
          **wing((14, -24, 10), (0, -14, -14), (0, 12, -10), -.05)}
m.stance(STANCE)
for q in 'LR':
    m.ik('foot.' + q, ('leg2.' + q, 'leg3.' + q, 'foot.' + q))

m.clip('idle', 72, {}, loop=True)
m.clip('attack', 60, {}, hit=26)
m.clip('defend', 60, {}, guard=(12, 46))

if __name__ == '__main__':
    print('tris', COUNT)
    m.finish(ao=.45, ao_dist=.3, card=dict(clip='attack', frame=26, yaw=35, pitch=6))
