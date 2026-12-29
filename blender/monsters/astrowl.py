"""Astrowl, Orrery Familiar: a great owl of violet enamel and brass. Its wings are curved shells with star maps engraved, worn like a cloak; two rings
with small planets turn round its head; one eye is a slit of light under a heavy brow, the other a lens. The phases of the moon run over its breast.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

DRAFT = '--draft' in sys.argv

class Owl(Monster):
    """The card has a pose of its own, made after the export: card() below defines the clip 'card'."""
    card_pose = None

    def pose(s, clip, frame):
        if clip == 'card' and 'card' not in s.clips and s.card_pose:
            keep, s.clips = s.clips, {}
            s.card_pose()
            s._make_actions()
            s.clips = {**keep, **s.clips}
        super().pose(clip, frame)


m = Owl('astrowl', 'Astrowl, Orrery Familiar', deck='Magician', role='small', attribute='WIND', type='Winged Beast', level=3, atk=1000, defense=2000,
            accent='#8ff2e2', range='ranged',
            lore='It was built to foretell the ruin of kings, and kept the hour of each to itself out of courtesy. '
                 'When it closes its rings, even the planets are obliged to wait.')
V0, V1, V2, V3 = '#2a1259', '#57309f', '#7d4ccd', '#b596ee'              # violet enamel, dark to light
IV, IV1, IV2 = '#f6f1ff', '#d6cbf2', '#9b8bcb'                          # moon ivory
B0, B1, B2 = '#80551a', '#e0a63c', '#ffe3a0'                            # brass
GL, GLM = '#8ff2e2', 'glow:#6ff0dc'                                     # its light
DK = '#1a0c38'

_flat = flat


def flat(*a, **kw):
    """The kit's thin pillow, shaded round: small stars need no extra bevel."""
    g = _flat(*a, **kw)
    g.sharp = 180
    return g


# ================================================================ skeleton (built with the wings spread)
BC = A(0, .035, .555)                                                    # middle of the body
HC = A(0, -.045, .905)                                                   # middle of the head
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', BC, BC + A(0, 0, .12), 'root')
m.bone('chest', (0, .03, .66), (0, .02, .80), 'body')
m.bone('head', (0, .0, .80), (0, -.01, .95), 'chest')
HIP, HEEL, FOOT = A(.108, .02, .345), A(.124, .085, .170), A(.125, -.005, .050)
for q, n in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    m.bone('thigh' + n, HIP * f, HEEL * f, 'body'); m.bone('shank' + n, HEEL * f, FOOT * f, 'thigh' + n); m.bone('foot' + n, FOOT * f, (FOOT + A(0, -.09, -.03)) * f, 'shank' + n)

# the wing in its states: directions of the two arm bones, of the first, middle and last shell, and where their outer side looks (her left, body axes)
WING = dict(
    OPEN=dict(u=((.90, .22, .42), (.95, .02, .34)), d=((.16, .16, -1), (.72, .12, -.60), (1, .02, .42)), n=((.05, 1, .15), (0, 1, .1), (0, 1, 0))),
    UP=dict(u=((.55, .20, .80), (.45, .05, .90)), d=((.62, .30, -.45), (.92, .18, .35), (.50, .05, 1)), n=((-.1, 1, .2), (-.1, 1, 0), (-.1, 1, 0))),
    SPREAD=dict(u=((.80, .12, .58), (.80, -.05, .60)), d=((.30, .20, -1), (.95, .10, -.16), (.80, -.05, .72)), n=((0, 1, .15), (0, 1, .05), (0, 1, 0))),
    DOWN=dict(u=((.80, .05, -.30), (.75, -.35, -.55)), d=((.10, .10, -1), (.42, -.18, -.90), (.70, -.48, -.62)), n=((.3, 1, .1), (.55, .85, .2), (.6, .75, .2))),
    CLOAK=dict(u=((.50, .62, -.30), (.10, -.97, -.12)), d=((-.16, .30, -1), (.06, .10, -1), (-.12, -.10, -1)), n=((.50, .86, .24), (1, .05, .24), (.74, -.68, .20))),
    GUARD=dict(u=((.66, -.12, -.10), (-.16, -.95, .10)), d=((.12, .12, -1), (.10, -.10, -1), (-.10, -.08, -1)), n=((1, .35, .1), (.82, -.60, .1), (.16, -1, .12))),
)
SHO, UL = A(.165, .045, .765), (.19, .20)
FEA = [(0, .35, .46, .200), (0, .95, .52, .205), (1, .40, .57, .205), (1, .75, .60, .200), (1, 1.05, .57, .180)]      # the long shells: bone, place, length, width
COV = [(0, .0, .30, .24, .06), (0, .85, .34, .24, .46), (1, .62, .35, .23, .84)]                                  # the short ones over them, and their place in the fan
NF, NC = len(FEA), len(COV)


def frame_(d, n):
    d = unit(d); n = np.asarray(n, float); n = unit(n - d * (n @ d))
    return np.stack([np.cross(d, n), d, n], 1)


def wing_frames(name, q):
    """{bone: 3x3 frame (side, along, out)} of one wing in a state."""
    s, f, out = WING[name], A(q, 1, 1), {}
    tri = lambda v, k: unit(A(*[np.interp(k, (0, .5, 1), [unit(x)[i] for x in v]) for i in range(3)]))
    for i in range(2):
        out[f'w{i}'] = frame_(A(*s['u'][i]) * f, tri(s['n'], i * .6 + .1) * f)
    for i in range(NF):
        out[f'f{i}'] = frame_(tri(s['d'], i / (NF - 1)) * f, tri(s['n'], i / (NF - 1)) * f)
    for i, c in enumerate(COV):
        out[f'c{i}'] = frame_(tri(s['d'], c[4]) * f, tri(s['n'], c[4]) * f)
    return out


REST = {q: wing_frames('OPEN', q) for q in (1, -1)}
ORG = {}
for q, n in ((1, '.L'), (-1, '.R')):
    p, J = SHO * [q, 1, 1], []
    for i in range(2):
        e = p + REST[q][f'w{i}'][:, 1] * UL[i]
        m.bone(f'w{i}' + n, p, e, f'w{i - 1}' + n if i else 'chest')
        J.append((p, e)); p = e
    for nm, T in (('f', FEA), ('c', COV)):
        for i, (b, k, L, *_) in enumerate(T):
            o = J[b][0] * (1 - k) + J[b][1] * k
            ORG[nm + str(i) + n] = o
            m.bone(f'{nm}{i}' + n, o, o + REST[q][f'{nm}{i}'][:, 1] * L * .5, f'w{b}' + n)


# ================================================================ plates and engraving
def nrm(fn, u, v):
    e = 1e-3
    n = np.cross(fn(u + e, v) - fn(u - e, v), fn(u, v + e) - fn(u, v - e))
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12)


def plate_on(fn, o, lift, bulge=.012, thick=.014, rows=5, res=5, cen=None, stops=((0, V0), (.5, V1), (1, V2)), axis=2, rim=.0075, bone=None, col=B1, mat='bone', out=None):
    """A smooth shell on a surface fn(u, v): outline o in (u, v), a rolled brass rim, a gentle dome."""
    o = np.asarray(o, float)
    o = spline(np.vstack([o, o[:1]]), res)[:-1]
    c = o.mean(0) if cen is None else np.asarray(cen, float)
    k = len(o)
    R = []
    s0 = None
    for t, h in [(.94, -thick), (1.0, 0)] + [(q, bulge * (1 - q * q)) for q in np.linspace(.94, 0, rows + 1)[:-1]]:
        q = c + (o - c) * t
        P, N = fn(q[:, 0], q[:, 1]), nrm(fn, q[:, 0], q[:, 1])
        if s0 is None:
            mid = fn(c[:1], c[1:])[0]
            s0 = np.sign((N * (P - (BC if out is None else out))).sum(1).sum())
        N = N * s0
        R.append(P + N * (lift + h))
        if t == 1.0:
            E, EN = R[-1], N
    g = _stitch_(R)
    z = g.v[:, axis]
    z0, z1 = R[1][:, axis].min(), R[1][:, axis].max()
    g.col[:, :3] = ramp(stops, (z - z0) / (z1 - z0))
    m.add(g.use(mat).surface('smooth'), bone)
    if rim:
        m.add(cord(E, EN, rim, .9, True, None, col, 6).surface('smooth'), bone)


def _stitch_(R):
    import forge
    g = forge._stitch(R, True, 180)
    return g


def lineon(fn, pts, lift, r, bone, col=B2, mat='metal', closed=False, res=4, out=None, taper=True, sides=5):
    """An engraved line on a surface fn(u, v)."""
    q = np.asarray(pts, float)
    q = spline(q, res) if len(q) > 2 and res > 1 else (np.array([q[0] + (q[1] - q[0]) * t for t in np.linspace(0, 1, 6)]) if len(q) == 2 else q)
    if closed and len(pts) > 2:
        q = spline(np.vstack([pts, pts[:1]]), res)[:-1] if res > 1 else q
    P, N = fn(q[:, 0], q[:, 1]), nrm(fn, q[:, 0], q[:, 1])
    N = N * np.sign((N * (P - (BC if out is None else out))).sum(1, keepdims=True))
    k = np.linspace(0, 1, len(P))
    w = r if closed or not taper else r * np.minimum(1, .4 + 6 * np.minimum(k, 1 - k))
    m.add(cord(P + N * lift, N, w, .8, closed, None, col, sides, mat).surface('smooth'), bone)


def dot(p, n, r, bone, col=B2, mat='metal', flat_=.5, seg=10):
    m.add(ball((r, r, r * flat_), seg, max(6, seg // 2 + 1)).aim(p, n, UP if abs(np.asarray(n)[2]) < .9 else FRONT).paint(col).use(mat), bone)


def staron(p, n, r, bone, col=B2, mat='metal', up=UP, pts=4):
    """A small four-pointed star with soft flanks."""
    a = np.linspace(0, 2 * pi, pts * 4, endpoint=False)
    rr = r * np.tile([1, .46, .28, .46], pts)
    n = unit(n)
    u_ = np.asarray(up, float); u_ = u_ - n * (u_ @ n)
    m.add(flat(np.stack([rr * sin(a), rr * cos(a)], 1), r * .10, r * .16, 2).rot(-90, 0, 0).scale(1, 1, 1).aim(p, n, -unit(u_)).paint(col).use(mat), bone)


# ================================================================ the body: an egg under a few large shells
def body_(az, el, o=0.0):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    k = 1 + .10 * sin(el)
    return BC + np.stack([sin(az) * cos(el) * (.232 * k + o), -cos(az) * cos(el) * (.208 * k + o), sin(el) * (.315 + o)], -1)


def egg(fn, nu, nv, bone, c0, c1, mat='bone', **kw):
    a = np.linspace(-pi, pi, nu, endpoint=False)
    g = rings([fn(a, np.full(nu, e)) for e in np.linspace(-1.5, 1.5, nv)], True).grad(c0, c1)
    m.add(g.use(mat).surface('smooth'), bone, **kw)


egg(body_, 34, 18, None, V0, V1, bones=['body', 'chest'], power=3)
# breast shield, with the phases of the moon
SH = [(-.98, .10), (-.90, .62), (-.45, .86), (0, .92), (.45, .86), (.90, .62), (.98, .10), (.72, -.38), (.34, -.66), (0, -.78), (-.34, -.66), (-.72, -.38)]
plate_on(body_, SH, .012, .018, .022, 6, 5, (0, .05), ((0, IV2), (.45, IV1), (1, IV)), rim=.0095, bone='chest')
lineon(body_, [(u * .88, v * .88 + .008) for u, v in SH], .0215, .0036, 'chest', B1, closed=True, res=4)
sh_ = lambda o: (lambda a, e: body_(a, e, o))


def moon(u0, v0, r, phase, bone, fn, lift):
    """One phase: 1 full, 0 half ... -1 thin crescent; sign of r gives the side."""
    s_ = np.sign(r); r = abs(r)
    a = np.linspace(-pi / 2, pi / 2, 9)
    ou = [(cos(x), sin(x)) for x in a]; inn = [(-phase * cos(x), sin(x)) for x in a[::-1]][1:-1]
    o = np.array(ou + inn) * r * [s_, 1]
    p, n = fn(np.array([u0]), np.array([v0]))[0], nrm(fn, np.array([u0]), np.array([v0]))[0]
    n = n if n @ (p - BC) > 0 else -n
    g = flat(o, .007, .006, 3)
    x, y, z = g.v.T
    su, sv = np.linalg.norm(fn(np.array([u0 + .01]), np.array([v0]))[0] - p) / .01, np.linalg.norm(fn(np.array([u0]), np.array([v0 + .01]))[0] - p) / .01
    uu, vv = u0 + x / su, v0 + z / sv
    N = nrm(fn, uu, vv); N *= np.sign((N * (fn(uu, vv) - BC)).sum(1, keepdims=True))
    g.v = fn(uu, vv) + N * (lift - y)[:, None]
    m.add(g.paint(V1).use('bone'), bone)


for u, v, r, ph in ((-.74, .37, -.036, -.50), (-.415, .24, -.040, .10), (.415, .24, .040, .10), (.74, .37, .036, -.50)):
    moon(u, v, r, ph, 'chest', body_, .0265)
p = body_(0, .20, .030); n = unit(A(0, -1, .22))
m.add(lathe([(0, -.02), (.056, -.018), (.066, -.002), (.060, .012), (.050, .013), (.046, .006), (0, .004)], 36, 2, 180).aim(p, n).paint(B1).use('metal'), 'chest')
m.add(lathe([(.047, .004), (.040, .018), (.022, .026), (0, .028)], 28, 2, 180).aim(p, n).grad('#2fae9e', '#d8fff6', 'z').use('bone'), 'chest')
m.add(ring(.052, .0045, 36, 6, sharp=180).aim(p + n * .013, n).paint(GL).use(GLM), 'chest')
lineon(body_, [(-.88, .16), (-.55, -.02), (-.25, -.10), (0, -.13), (.25, -.10), (.55, -.02), (.88, .16)], .0275, .0045, 'chest')
lineon(body_, [(-.80, .60), (-.45, .60), (-.2, .58), (0, .57), (.2, .58), (.45, .60), (.80, .60)], .0275, .0045, 'chest')
lineon(body_, [(0, -.56), (0, -.36)], .0285, .0045, 'chest', B1)            # a plumb line with a star, down to the point
lineon(body_, [(-.20, -.30), (-.13, -.42), (-.05, -.52)], .0285, .0040, 'chest', B1); lineon(body_, [(.20, -.30), (.13, -.42), (.05, -.52)], .0285, .0040, 'chest', B1)
P_ = body_(np.array([0.]), np.array([-.27]))[0]; N_ = unit((P_ - BC) / A(.232, .208, .315) ** 2)
staron(P_ + N_ * .0335, N_, .026, 'chest', V1, 'bone')
# the belly: two rows of broad round feathers under the shield
for row, (el, n_, w, lf) in enumerate(((-.98, 5, .58, .004), (-.66, 6, .56, .008), (-.34, 7, .56, .012))):
    for j in range(n_):
        a = (j - (n_ - 1) / 2) * w * (.92 if row else 1.0)
        if row == 2 and abs(a) < .8:
            continue
        o = [(a - w * .52, el + .20), (a, el + .30), (a + w * .52, el + .20), (a + w * .42, el - .10), (a, el - .25), (a - w * .42, el - .10)]
        plate_on(body_, o, lf, .010, .012, 3, 4, (a, el), ((0, IV2), (.6, IV1), (1, IV)) if (j + row) % 2 == 9 else ((0, V2), (1, V1)), rim=.0055, bone='body')
# the back: one long shell with a star map, seen most of all
BK = [(pi - .78, .20), (pi - .60, .70), (pi, .98), (pi + .60, .70), (pi + .78, .20), (pi + .60, -.42), (pi + .26, -.86), (pi, -1.02), (pi - .26, -.86), (pi - .60, -.42)]
plate_on(body_, BK, .014, .020, .022, 6, 6, (pi, .02), ((0, V0), (.5, V1), (1, V2)), rim=.0095, bone='body')
bk = lambda x, y: (pi + x / .205, .12 + y / .300)
ringp = lambda r, k=22: [bk(r * cos(t), r * sin(t)) for t in np.linspace(0, 2 * pi, k, endpoint=False)]
lineon(body_, ringp(.120, 14), .0325, .0062, 'body', B2, closed=True, res=3); lineon(body_, ringp(.090, 12), .0345, .0040, 'body', B2, closed=True, res=3)
for i in range(12):
    t = 2 * pi * i / 12
    lineon(body_, [bk(.094 * cos(t), .094 * sin(t)), bk(.114 * cos(t), .114 * sin(t))], .0335, .0036, 'body', B1)


def chart(fn, nodes, edges, lift, bone, r=.0032, big=.017, col=B2, out=None, up=UP):
    """A constellation: lines between stars on a surface."""
    P = [np.asarray(q, float) for q in nodes]
    for i, j in edges:
        a, b = P[i][:2], P[j][:2]
        lineon(fn, [a + (b - a) * .10, a + (b - a) * .90], lift, r, bone, col, out=out, sides=4)
    for q in P:
        p, n = fn(q[:1], q[1:2])[0], nrm(fn, q[:1], q[1:2])[0]
        n = n if n @ (p - (BC if out is None else out)) > 0 else -n
        s_ = q[2] if len(q) > 2 else 1
        if s_ > 1.1:
            staron(p + n * lift, n, big * s_, bone, GL if s_ > 1.6 else col, GLM if s_ > 1.6 else 'metal', up)
        else:
            dot(p + n * lift, n, big * .27 * s_, bone, col)


chart(body_, [(*bk(-.045, .050), 1), (*bk(.030, .062), 1), (*bk(.0, .0), 1.8), (*bk(.055, -.020), 1), (*bk(-.040, -.055), 1.2)], [(0, 2), (1, 2), (2, 3), (2, 4)], .036, 'body', .0042, .021)
chart(body_, [(*bk(0, -.165), 1.4), (*bk(-.035, -.205), .9), (*bk(.030, -.225), .9)], [(0, 1), (0, 2)], .033, 'body')

# ================================================================ tail: three broad shells
def scute(n=15, base=.10, wide=.55, tip=.35):
    """(t, width) of a wing shell: round at the root, widest at `wide`, a soft point at the end. Rows gather at both ends."""
    x = np.linspace(0, 1, n)
    t = .35 * x + .65 * (1 - cos(pi * x)) / 2
    a = base + (1 - base) * np.sqrt(np.maximum(1 - (1 - np.clip(t / wide, 0, 1)) ** 2.2, 0))
    y = np.clip((t - wide) / (1 - wide), 0, 1)
    b = (1 - tip) * np.sqrt(np.maximum(1 - y ** 2, 0)) + tip * (1 - y ** 1.6) ** 1.15
    return t, np.maximum(np.where(t < wide, a, b), .02)


def shellpetal(o, d, n_, L, W, bend, bone, shape=None, thick=.016, cup=-.26, sides=18, cols=(V0, V1, V2), rim=.0070, under=IV2, crest=0.0, rib=False):
    """A long curved shell with a rolled brass rim. -> fn(u, t): a point on its outer face (u -1..1 across, t 0..1 along)."""
    shape = shape or bud(14, .35, .58, .60)
    g = petal(o, d, n_, L, W, bend, shape, thick, cup, sides, 0, crest)
    k = (len(g.v) - 2) // sides
    G = g.v[:k * sides].reshape(k, sides, 3)
    tone(g, [(0, cols[0]), (.45, cols[1]), (1, cols[2])], under)
    m.add(g.use('bone').surface('smooth'), bone)
    h = sides // 2
    if rib:                                                               # a rib on the inner side, seen when the wings are open
        b_ = G[1:k - 1, h + h // 2]
        w_ = np.linspace(0, 1, len(b_))
        m.add(cord(b_, -np.asarray(n_, float), .0052 * np.minimum(1, 1.25 - w_), .8, False, None, B1, 5).surface('smooth'), bone)
    top = G[:, :h + 1]                                                    # from her left edge to the other over the outer side
    ts = np.asarray(shape[0])
    ua = cos(np.linspace(0, pi, h + 1))

    def fn(u, t):
        u, t = np.atleast_1d(np.asarray(u, float)), np.atleast_1d(np.asarray(t, float))
        i = np.interp(t, ts, np.arange(k)); j = np.interp(-u, -ua, np.arange(h + 1))
        i0, j0 = np.clip(i.astype(int), 0, k - 2), np.clip(j.astype(int), 0, h - 1)
        a, b = (i - i0)[:, None], (j - j0)[:, None]
        return (top[i0, j0] * (1 - a) + top[i0 + 1, j0] * a) * (1 - b) + (top[i0, j0 + 1] * (1 - a) + top[i0 + 1, j0 + 1] * a) * b
    fn.out = o - np.asarray(n_, float) * 5
    if rim:
        s = 0
        E = np.vstack([G[s:, 0], G[-1:, h // 2], G[s:, h][::-1]])
        C = G.mean(1)
        N = np.vstack([np.cross(np.gradient(C, axis=0), G[:, h] - G[:, 0])[s:]])
        N = N * np.sign((N @ np.asarray(n_, float)).sum())
        m.add(cord(E, np.vstack([N, N[-1:], N[::-1]]), rim, .9, False, None, B1, 6).surface('smooth'), bone)
    return fn


m.bone('tail', (0, .19, .40), (0, .30, .22), 'body')
for q_ in (1, -1, 0):
    d = unit(A(q_ * .34, .62, -.80))
    f_ = shellpetal(A(q_ * .045, .165 + .012 * (q_ == 0), .40), d, unit(A(q_ * .25, .8, .62)), .34, .17, 8, 'tail')
    lineon(f_, [(0, .15), (0, .5), (0, .78)], .003, .0040, 'tail', B1, out=f_.out)
    p = f_(0, .84)[0]
    staron(p + unit(A(q_ * .25, .8, .62)) * .004, A(q_ * .25, .8, .62), .020, 'tail', B2, up=-d)

# ================================================================ wings: long shells under short ones, each with its own piece of the sky
MAPS = [([(-.35, .30, 1), (.20, .42, 1.3), (-.10, .60, 1), (.30, .74, 1), (-.05, .86, 1.2)], [(0, 1), (1, 2), (2, 3), (2, 4)]),
        ([(.30, .34, 1), (-.25, .46, 1), (.10, .60, 1.7), (-.30, .74, 1), (.18, .84, 1)], [(0, 2), (1, 2), (2, 3), (2, 4)]),
        ([(0, .30, 1.3), (.32, .46, 1), (.05, .58, 1), (-.32, .68, 1), (.0, .85, 1.3)], [(0, 1), (1, 2), (2, 3), (3, 4)]),
        ([(-.30, .34, 1), (.05, .48, 1.8), (.36, .58, 1), (-.16, .72, 1), (.16, .86, 1)], [(0, 1), (1, 2), (1, 3), (3, 4)]),
        ([(.25, .32, 1), (0, .50, 1.3), (-.30, .62, 1), (.20, .74, 1), (0, .87, 1)], [(0, 1), (1, 2), (1, 3), (3, 4)])]
for q, n in ((1, '.L'), (-1, '.R')):
    for i, (b, k, L, W) in enumerate(FEA):
        F_ = REST[q][f'f{i}']
        o = ORG[f'f{i}' + n] + F_[:, 2] * (.006 + .013 * i) - F_[:, 1] * .06
        fn = shellpetal(o, F_[:, 1], F_[:, 2], L, W, 14, f'f{i}' + n, scute(15, .10, .52, .42), .017, -.24, 18, (V0, V1, V2) if i % 2 == 0 else (V0, '#4a2690', '#6c3fbb'), rib=True)
        nodes, edges = MAPS[i]
        chart(fn, [(x * .8 * q, y, s) for x, y, s in nodes], edges, .0028, f'f{i}' + n, .0034, .0260, B2, fn.out, F_[:, 1])
        lineon(fn, [(-.72 * q, .50), (-.62 * q, .78), (0, .945), (.62 * q, .78), (.72 * q, .50)], .002, .0026, f'f{i}' + n, B1, out=fn.out)
    for i, (b, k, L, W, _) in enumerate(COV):
        F_ = REST[q][f'c{i}']
        o = ORG[f'c{i}' + n] + F_[:, 2] * (.050 + .010 * i) - F_[:, 1] * .085
        fn = shellpetal(o, F_[:, 1], F_[:, 2], L, W, 26, f'c{i}' + n, scute(14, .12, .50, .15), .018, -.30, 18, (V1, V2, V3), .0080)
        lineon(fn, [(0, .18), (0, .45), (0, .62)], .002, .0042, f'c{i}' + n, B1, out=fn.out)
        p = fn(0, .74)[0]
        staron(p + F_[:, 2] * .003, F_[:, 2], .026, f'c{i}' + n, B2, up=F_[:, 1])
    # the shoulder: a round guard over the joint
    c = SHO * [q, 1, 1]
    e_ = unit(A(q * .82, .02, .60)); k_ = np.linspace(0, 1.18, 9); R_ = .150
    g = lathe([(R_ * sin(v), R_ * .72 * cos(v)) for v in k_] + [((R_ - .012) * sin(v), (R_ - .012) * .72 * cos(v)) for v in k_[::-1]], 32, 1, 180)
    zz = g.v[:, 2] / (R_ * .72)
    g.col[:, :3] = ramp([(.35, V1), (1, V3)], zz)
    so = c - e_ * .022 + A(q * .030, -.004, .004)
    m.add(g.aim(so, e_, FRONT).use('bone').surface('smooth'), 'chest')
    m.add(ring(R_ * sin(1.18), .0085, 32, 7, sharp=180).move(0, 0, R_ * .72 * cos(1.18)).aim(so, e_, FRONT).paint(B1).use('metal'), 'chest')
    m.add(ring(R_ * sin(.62), .0045, 28, 5, sharp=180).move(0, 0, R_ * .72 * cos(.62) + .001).aim(so, e_, FRONT).paint(B2).use('metal'), 'chest')
    staron(so + e_ * R_ * .725, e_, .034, 'chest', B2, up=FRONT)
    F_ = REST[q]['w0']
    m.add(ball((.082, .082, .070), 16, 9).move(*c).paint(V1).use('bone').surface('smooth'), 'w0' + n)
    m.add(tube([m.bones['w0' + n][0], m.bones['w0' + n][1], m.bones['w1' + n][1]], [.058, .050, .036], 14, 4, sharp=180).paint(V1).use('bone').surface('smooth'), bones=['w0' + n, 'w1' + n], power=6)

# ================================================================ legs: smooth feathered thighs, brass claws
for q, n in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    g = tube([(HIP + A(0, .0, .05)) * f, (HIP * .55 + HEEL * .45) * f, (HEEL + A(0, -.01, -.02)) * f], [(.100, .110), (.094, .100), (.046, .048)], 22, 6, sharp=180)
    m.add(g.grad(V1, V2).use('bone').surface('smooth'), 'thigh' + n)
    m.add(ring(.046, .010, 24, 8, sharp=180).aim((HEEL + A(0, -.012, -.022)) * f, (HEEL - HIP) * f).paint(B1).use('metal'), 'thigh' + n)
    m.add(tube([HEEL * f, (HEEL * .5 + FOOT * .5) * f, (FOOT + A(0, 0, .01)) * f], [.030, .025, .032], 16, 5, sharp=180).grad(B0, B1).use('metal'), 'shank' + n)
    m.add(ball((.042, .046, .034), 18, 10).move(*(FOOT * f)).paint(B1).use('metal'), 'foot' + n)
    for k, (an, L) in enumerate(((-34, .115), (0, .130), (34, .115), (180, .085))):
        a = math.radians(an + q * 8)
        d = A(sin(a), -cos(a), 0)
        o = FOOT * f + A(0, 0, -.004)
        P = [o, o + d * L * .5 + UP * .012, o + d * L + UP * -.012]
        m.add(tube(P, [.026, .023, .021], 11, 4, sharp=180).paint(B1).use('metal'), 'foot' + n)
        m.add(ring(.0225, .0055, 14, 5, sharp=180).aim(o + d * L * .92 + UP * -.006, d).paint(B2).use('metal'), 'foot' + n)
        e = o + d * L + UP * -.010
        m.add(tube([e, e + d * .034 + UP * .012, e + d * .066 - UP * .006, e + d * .080 - UP * .034], [.019, .017, .011, .0035], 10, 3, sharp=180).grad(IV2, IV, tuple(-d)).use('bone').surface('smooth'), 'foot' + n)


# ================================================================ the head
def head_(az, el, o=0.0):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    return HC + np.stack([x * (.222 + o) * (1 - .10 * smoothstep(-z, 0, 1)), y * (np.where(y < 0, .178, .190) + o), z * (.178 + o)], -1)


egg(head_, 40, 22, 'head', V0, V2)
m.add(ring(.150, .020, 40, 10, sharp=180).scale(1.12, 1, 1).move(0, .005, .765).paint(B1).use('metal'), 'chest')              # collar
m.add(ring(.158, .009, 40, 8, sharp=180).scale(1.12, 1, 1).move(0, .005, .742).paint(B2).use('metal'), 'chest')
EYE = {}
for q, n in ((1, '.L'), (-1, '.R')):                                     # the two dishes of the face
    d = unit(A(q * .44, -1, .02))
    c = HC + A(q * .098, -.142, -.008)
    EYE[q] = (c, d)
    R = .112
    at = lambda g: g.scale(1, 1.10, 1).aim(c, d, UP)
    g = lathe([(R * 1.02, -.050), (R * 1.09, -.010), (R * 1.04, .010), (R * .96, .012), (R * .72, -.004), (R * .42, -.016), (0, -.020)], 44, 3, 180)
    r_ = np.hypot(g.v[:, 0], g.v[:, 1])
    g.col[:, :3] = ramp([(0, V0), (.40, V1), (.70, IV1), (.99, IV), (1.02, V2), (1.2, V1)], r_ / R)
    m.add(at(g).use('bone').surface('smooth'), 'head')
    m.add(at(ring(R * 1.045, .0085, 44, 8, sharp=180).move(0, 0, .010)).paint(B1).use('metal'), 'head')
    for i in range(16):                                                  # fine rays that lead to the eye
        a = 2 * pi * i / 16
        r0 = np.linspace(.60, .93, 5) * R
        z_ = np.interp(r0 / R, (.42, .72, .96), (-.016, -.004, .012)) + .001
        P = np.stack([r0 * cos(a), r0 * sin(a) * 1.10, z_], 1)
        g = cord(P, UP, np.array([.3, 1, 1.2, 1, .3]) * .0028, .8, False, None, V2, 5, 'bone')
        m.add(g.aim(c, d, UP), 'head')
# its right eye: a lit iris under the brow
c, d = EYE[-1]
c = c - UP * .016
m.bone('eye', c, c + A(0, 0, .08), 'head')
m.add(lathe([(.060, -.020), (.062, -.004), (.055, .003), (.050, -.006), (0, -.010)], 32, 2, 180).aim(c, d, UP).paint(B1).use('metal'), 'head')
m.add(ball((.050, .050, .026), 26, 12).aim(c - d * .012, d, UP).paint(DK).use('bone'), 'head')
g = lathe([(.041, 0), (.034, .010), (.018, .018), (0, .021)], 28, 2, 180).aim(c + d * .009, d, UP)
g.paint(GL)
m.add(g.use(GLM), 'eye')
m.add(ball((.0085, .030, .006), 12, 8).aim(c + d * .0285, d, UP).paint(DK).use('bone'), 'eye')
# its left eye: a lens in a brass barrel that moves in and out
c, d = EYE[1]
c = c - UP * .010
m.bone('lens', c, c + d * .10, 'head')
m.add(lathe([(.070, -.020), (.074, -.002), (.068, .010), (.058, .010), (.056, -.01)], 36, 2, 180).aim(c, d, UP).paint(B1).use('metal'), 'head')
m.add(lathe([(.050, -.03), (.056, -.02), (.056, .030), (.060, .034), (.060, .044), (.054, .048), (.050, .044), (.048, .030), (0, .026)], 36, 2, 180).aim(c, d, UP).grad(B1, B2, tuple(d)).use('metal'), 'lens')
for i in range(14):                                                      # the milled ring of the barrel
    a = 2 * pi * i / 14
    m.add(tube([(.0575 * cos(a), .0575 * sin(a), .000), (.0575 * cos(a), .0575 * sin(a), .024)], .0050, 6, 1, sharp=180).aim(c, d, UP).paint(B0).use('metal'), 'lens')
m.add(ring(.040, .0055, 32, 8, sharp=180).aim(c + d * .031, d).paint(GL).use(GLM), 'lens')
m.add(lathe([(.049, .030), (.040, .046), (.022, .054), (0, .057)], 30, 2, 180).aim(c, d, UP).grad('#0f5f66', '#c9fff6', 'z').use('bone'), 'lens')
m.add(ball((.012, .012, .010), 12, 8).aim(c + d * .052, d).paint(GL).use(GLM), 'lens')
m.add(ball((.008, .012, .003), 8, 6).aim(c + d * .052 + A(-.016, 0, .016), d, UP).paint('#ffffff').use('glow:#ffffff'), 'lens')
# the beak: a heavy brass hook
P = HC + np.array([(0, -.150, .030), (0, -.205, .012), (0, -.235, -.030), (0, -.232, -.075), (0, -.205, -.108)])
g = tube(P, [(.022, .026), (.036, .036), (.033, .034), (.021, .022), (.005, .006)], 22, 7, up=(1, 0, 0), sharp=180)
m.add(g.grad(B0, B2, 'z').use('metal'), 'head')
# the brows run out into two horns of feathers: this is where the glare comes from
for q in (1, -1):
    P = spline(HC + np.array([(q * .008, -.200, -.004), (q * .060, -.226, .034), (q * .138, -.196, .088), (q * .212, -.100, .165), (q * .275, .015, .290)]), 7)
    e_ = 1 - (1 - np.linspace(0, 1, 26)) ** 1.5
    P = np.stack([np.interp(e_, np.linspace(0, 1, len(P)), P[:, x]) for x in range(3)], 1)
    t = e_
    N = np.stack([q * (.10 + .15 * t), -.62 + .25 * t, .75 - .1 * t], 1)
    w = pchip((0, .25, .55, .82, .95, 1), (.022, .046, .052, .034, .016, .0045), t)
    g = sweep(P, N, w, np.minimum(.017, w * .42), -.20, 18, .012 * np.minimum(1, w / .03))
    g.col[:, :3] = ramp([(0, V0), (.4, V1), (1, V3)], g.t)
    k = (len(g.v) - 2) // 18
    G = g.v[:k * 18].reshape(k, 18, 3)
    m.add(g.use('bone').surface('smooth'), 'head')
    m.add(cord(np.vstack([G[:-1, 0], G[-1:].mean(1), G[:-1, 9][::-1]]), np.vstack([N, N[:-1][::-1]]), .0070, .9, False, None, B1, 6).surface('smooth'), 'head')
    P2 = spline(HC + np.array([(q * .120, -.120, .130), (q * .175, -.040, .165), (q * .235, .070, .255)]), 7)       # a second, smaller tuft behind
    t2 = np.linspace(0, 1, len(P2)); w2 = pchip((0, .4, .8, .94, 1), (.022, .038, .022, .011, .004), t2)
    g = sweep(P2, A(q * .4, -.3, .9), w2, np.minimum(.013, w2 * .42), -.2, 16)
    k2 = (len(g.v) - 2) // 16; G2 = g.v[:k2 * 16].reshape(k2, 16, 3)
    m.add(cord(np.vstack([G2[:-1, 0], G2[-1:].mean(1), G2[:-1, 8][::-1]]), A(q * .4, -.3, .9), .0055, .9, False, None, B1, 6).surface('smooth'), 'head')
    g.col[:, :3] = ramp([(0, V0), (1, V2)], g.t)
    m.add(g.use('bone').surface('smooth'), 'head')
# the crown: one shell from the brow to the nape, seen from above
CRN = [(-.30, 1.02), (-.02, .80), (.30, 1.02)]


def crown_(x, s_):
    """x across in metres, s_ from the brow (0) over the crown to the nape (1)."""
    x, s_ = np.broadcast_arrays(np.asarray(x, float), np.asarray(s_, float))
    a = np.radians(52 + 128 * s_)                                          # 90 is the top
    r = np.sqrt(np.maximum(1 - (x / .222) ** 2, .05))
    return HC + np.stack([x, -cos(a) * np.where(a < pi / 2, .178, .190) * r, sin(a) * .178 * r], -1)


plate_on(crown_, [(0, -.06), (.050, .10), (.082, .34), (.088, .60), (.060, .88), (0, 1.02), (-.060, .88), (-.088, .60), (-.082, .34), (-.050, .10)], .010, .014, .016, 5, 5, (0, .48),
         ((0, V1), (1, V3)), rim=.0075, bone='head', out=HC)
for row, (el, n_, w, lf) in enumerate(((-.34, 5, .62, .004), (.02, 4, .62, .010))):      # round feathers on the nape
    for j in range(n_):
        a = pi + (j - (n_ - 1) / 2) * w
        plate_on(head_, [(a - w * .50, el + .16), (a, el + .26), (a + w * .50, el + .16), (a + w * .40, el - .14), (a, el - .30), (a - w * .40, el - .14)], lf, .010, .012, 3, 4, (a, el),
                 ((0, V2), (1, V1)), rim=.0052, bone='head', out=HC)
p, n = crown_(0, .36), None
n = unit(p - HC)
m.add(lathe([(0, -.01), (.030, -.010), (.035, 0), (.031, .008), (.025, .008), (0, .003)], 28, 2, 180).aim(p + n * .022, n, FRONT).paint(B1).use('metal'), 'head')
m.add(ball((.024, .024, .016), 20, 10).aim(p + n * .028, n, FRONT).paint(GL).use(GLM), 'head')
lineon(crown_, [(0, .52), (0, .70), (0, .88)], .024, .0042, 'head', out=HC)
for q in (1, -1):
    lineon(crown_, [(q * .034, .46), (q * .046, .64), (q * .030, .82)], .022, .0034, 'head', out=HC)

# ================================================================ the orrery: two rings with planets round the head
OC = HC + A(0, .01, .035)
m.bone('orr', OC, OC + UP * .15, 'head')
RINGS = ((.405, (27, 7, 0)), (.500, (-25, -8, 0)))
RB = []
for i, (R, tilt) in enumerate(RINGS):
    b = m.bone(f'ring{i}', OC, OC + UP * (.1 + .02 * i), 'orr')
    RB.append(b)
    g = ring(R, 0, 72, section=[(-.004, -.016), (.004, -.016), (.0075, -.010), (.0075, .010), (.004, .016), (-.004, .016), (-.0075, .010), (-.0075, -.010)], sharp=180)
    m.add(g.move(*OC).grad(B1, B2, 'x').use('metal').surface('smooth'), b)
    for k in range(24):                                                  # its degrees
        a = 2 * pi * k / 24
        d = A(cos(a), sin(a), 0)
        L = .012 if k % 6 == 0 else .007
        m.add(tube([OC + d * (R + .0075) - UP * L, OC + d * (R + .0075) + UP * L], .0030, 5, 1, sharp=180).paint(V1).use('bone').surface('smooth'), b)
PLAN = []
for i, (r_, a, R, c0, c1, sat) in enumerate(((0, 0, .046, '#1b8f8a', '#a8fff0', 0), (0, 2.25, .032, '#b0483a', '#ffc49a', 0), (0, 4.1, .038, '#d8cfee', '#ffffff', 0),
                                              (1, .9, .056, '#c98a2a', '#ffe8a8', 1), (1, 3.3, .036, '#5a2fb0', '#c9a6ff', 0), (1, 4.9, .044, '#2a5fc0', '#a8d8ff', 0))):
    d = A(cos(a), sin(a), 0)
    c = OC + d * RINGS[r_][0]
    b = m.bone(f'pl{i}', c, c + UP * .06, f'ring{r_}')
    g = ball(R, 20, 11)
    z = g.v[:, 2] / R
    g.col[:, :3] = ramp([(0, c0), (.5, tuple(mix(c0, c1, .55))), (1, c1)], np.clip(.5 + .5 * z + .10 * sin(z * 11), 0, 1))
    m.add(g.move(*c).use('bone').surface('smooth'), b)
    if sat:
        g = lathe([(R * 1.30, -.003), (R * 1.75, -.003), (R * 1.80, 0), (R * 1.75, .003), (R * 1.30, .003), (R * 1.25, 0), (R * 1.30, -.003)], 40, 1, 180)
        m.add(g.rot(22, 10, 0).move(*c).paint(B2).use('metal'), b)
    PLAN.append((b, r_, a, R, c, c1))

# ================================================================ driving: everything is placed from a few curves
BASE = dict(p=(0, 0, 0), rot=(4, 0, 0), rol=(0,), hd=(4, 0, 0), air=(0,), fl=(0,), tail=(0,), foot=(0, 0), lens=(0,), sp=(0, 0), rs=(1, 1), t0=(27, 7, 0), t1=(-25, -8, 0), oc=(0, 0, 0, 0))
curve = lambda f, t: float(pchip(sorted(t), [t[k] for k in sorted(t)], float(f)))


def tracks(keys, L):
    tr = {}
    for n, b in BASE.items():
        t = {0: b, L: b}
        t.update({f: k[n] for f, k in keys.items() if n in k})
        x = sorted(t)
        tr[n] = (x, np.array([np.atleast_1d(np.asarray(t[f], float)) for f in x]))
    return lambda f: {n: A(*[pchip(x, list(y[:, i]), float(f)) for i in range(y.shape[1])]) for n, (x, y) in tr.items()}


def wing_track(keys, L):
    """Turns of every wing bone, from its built direction, between the named states."""
    t = {0: 'CLOAK', L: 'CLOAK'}; t.update(keys)
    x, out = sorted(t), {}
    for q, n_ in ((1, '.L'), (-1, '.R')):
        fr = [wing_frames(t[f], q) for f in x]
        for b, R0 in REST[q].items():
            Q = [Matrix((F[b] @ R0.T).tolist()).to_quaternion() for F in fr]
            for i in range(1, len(Q)):
                if Q[i].dot(Q[i - 1]) < 0:
                    Q[i] = -Q[i]
            out[b + n_] = np.array([[*z] for z in Q])
    return lambda f, lag: {b: Quaternion([pchip(x, list(y[:, i]), max(0.0, min(float(L), float(f) - (lag * (.6 * int(b[1]) if b[0] == 'f' else 0))))) for i in range(4)]).normalized() for b, y in out.items()}


ORDER = ['w0', 'w1'] + [f'f{i}' for i in range(NF)] + [f'c{i}' for i in range(NC)]


def drive(L, keys, wings, extra=None, lag=1.0, tick=None):
    T, W = tracks(keys, L), wing_track(wings, L)

    def live(a, f):
        c = T(f)
        if tick:
            tick(f, c)
        Q = quat(c['rot']) @ quat((0, float(c['rol'][0]), 0))
        a.put('body', BC + c['p'], Q)
        a.turn('chest', Q)
        a.turn('head', quat(c['hd']))
        a._set('lens', None, Vector(EYE[1][1]) * float(c['lens'][0]))
        a._set('tail', quat((float(c['tail'][0]), 0, 0)))
        w = W(f, lag * (0 if f > L - 4 else 1))
        for q, n_ in ((1, '.L'), (-1, '.R')):
            F = Q @ Quaternion(Vector((0, 1, 0)), math.radians(-q * float(c['fl'][0])))
            for b in ORDER:
                a.turn(b + n_, F @ w[b + n_])
        k = float(c['air'][0])
        for q, n_ in ((1, '.L'), (-1, '.R')):
            g = (FOOT + A(c['foot'][0], 0, 0)) * [q, 1, 1] + A(0, c['foot'][1], 0)
            t = Vector(a.at('body', A(.10 * q, .06, .20)))
            a.reach('thigh' + n_, 'shank' + n_, 'foot' + n_, Vector(g).lerp(t, k), Q @ Vector((q * .1, 1, .1)), Quaternion().slerp(Q @ quat((50, 0, 0)), k))
        # the orrery floats: it follows the place of the head, not its turning; oc = (x, y, z, how far it leaves the head)
        h = Vector(a.at('head', OC)).lerp(Vector(c['oc'][:3]), float(c['oc'][3]))
        a.put('orr', h, Quaternion())
        for i, b in enumerate(RB):
            a.put(b, h, quat(c[f't{i}']) @ quat((0, 0, float(c['sp'][i]))), max(float(c['rs'][i]), 1e-3))
        if extra:
            extra(a, f, c)
    return live


def clip(name, L, keys, wings, fx=None, extra=None, loop=False, step=1, lag=1.0, tick=None, **ev):
    a = Act(m, L, fx or {}, drive(L, keys, wings, extra, lag, tick), (), loop, step)
    m.clip(name, L, a.done(), loop=loop, **ev)


a_ = Act(m, 2, {}, drive(2, {}, {}), (), False, 1)
m.stance({b: dict(rot=deg(q), loc=tuple(lo)) for b, (q, lo, sc) in a_.poses[0].items() if not b.startswith('fx')})


# ================================================================ effects
FAR = A(0, 0, .60)
at_ = lambda p: tuple(np.asarray(p, float) - FAR)


def fxnew(n, parts):
    m.bone(n, FAR, FAR + UP * .3, 'root')
    for g in parts:
        m.add(g.move(*FAR), n)


def rays(n, L, W, cols, up=.0):
    """A burst of soft flames in the XY plane; up lifts them into a cone."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n
        d = A(cos(a), sin(a), up)
        g = petal(d * .10 * L, d, UP, L * (1 if i % 2 == 0 else .62), W, -14, bud(8, .75, .30, .42), .05 * W, 0, 8)
        g.col[:, :3] = ramp([(0, cols[0]), (.5, cols[1]), (1, cols[2])], g.t); g.col[:, 3] = np.interp(g.t, (0, .6, 1), (1, .90, .35))
        out.append(g.use('fx'))
    return out


WHT, MINT, TEAL, VIO, AMB = '#ffffff', '#bafff0', '#3fd8c4', '#9a63ff', '#ffd98a'
fxnew('fx_gate', [disc_ring(.80, .22, 56, MINT, VIO, .85, .0), disc_ring(.84, .03, 56, WHT, MINT, 1, .5)])
TR = []
for i, (b, r_, a, R, c, c1) in enumerate(PLAN):                           # a tail of light for every planet
    n = f'fx_tail{i}'
    P = np.array([(0, -.05, 0), (0, .10, 0), (0, .45, 0), (0, 1.25, 0)])
    g = tube(P, [R * .6, R * 1.5, R * .95, .004], 8, 3, sharp=180); k_ = np.clip(g.v[:, 1] / 1.25, 0, 1)
    g.col[:, :3] = ramp([(0, WHT), (.3, c1), (1, VIO)], k_); g.col[:, 3] = .50 * (1 - k_) ** .8
    h = tube(P * [1, .7, 1], [R * .3, R * .75, R * .45, .003], 7, 2, sharp=180).paint(WHT); h.col[:, 3] = .85 * (1 - np.clip(h.v[:, 1] / .9, 0, 1))
    fxnew(n, [h.use('fx'), g.use('fx')]); TR.append(n)
fxnew('fx_boom', rays(16, 1.55, .32, (WHT, MINT, TEAL), .22))
fxnew('fx_boom2', rays(12, .90, .26, (WHT, AMB, '#ff9a4a'), .7) + [ball(.27, 16, 10).paint(WHT, alpha=.95).use('fx')])
hoopf = lambda R, r, c=GL, s=48: ring(R, r, s, 7, sharp=180).paint(c).use(GLM)
for i in range(3):                                                        # the orbits that burst out of the blow
    fxnew(f'fx_orb{i}', [hoopf(1.0, .020, (GL, B2, MINT)[i]), disc_ring(1.0, .16, 48, (MINT, AMB, MINT)[i], VIO, .55, 0), ball(.075, 12, 8).move(1.0, 0, 0).paint(WHT).use(GLM)])


def spark(r):
    """A star with six slender points, the same from every side."""
    g = ball(1.0, 8, 6)
    k = np.abs(g.v).max(1)
    g.v *= (r * (.20 + .80 * smoothstep(k, .80, 1.0)))[:, None]
    return g


for i in range(8):
    fxnew(f'fx_star{i}', [spark(.15).paint((GL, B2)[i % 2]).use(('glow:#6ff0dc', 'glow:#ffdf80')[i % 2])])
fxnew('fx_gust', [disc_ring(.80, .16, 48, WHT, MINT, .8, 0), disc_ring(1.0, .05, 48, MINT, MINT, .8, .2)])
fxnew('fx_wave', [disc_ring(1.0, .10, 52, WHT, TEAL, 1, .2), disc_ring(1.22, .04, 52, MINT, TEAL, .9, .5)])
fxnew('fx_hit', rays(12, .66, .13, (WHT, MINT, TEAL)) + [ball(.15, 14, 9).paint(WHT, alpha=.95).use('fx')])
# the sphere: a dark glass sky with its lines of latitude, held between the brass rings
SC, SR = A(0, -.02, .735), .765
g = ball(1.0, 36, 20).paint(VIO); g.col[:, 3] = .17
z = g.v[:, 2]; g.col[:, :3] = ramp([(0, V1), (.5, VIO), (1, MINT)], z * .5 + .5)
sky = [g.use('fx')]
for lat in (-52, -26, 0, 26, 52):
    sky.append(ring(cos(math.radians(lat)), .008 if lat else .013, 36, 4, sharp=180).move(0, 0, sin(math.radians(lat))).paint(GL).use(GLM))
for k in range(2):
    sky.append(ring(1.0, .008, 32, 4, sharp=180).rot(90, 0, 90 * k).paint(GL).use(GLM))
rnd = np.random.default_rng(4)
for i, d in enumerate(fib(20, .4)):
    if abs(d[2]) < .86:
        sky.append(spark(.050 + .035 * (i % 3 == 0)).aim(d, d, UP).paint(WHT if i % 2 else B2).use('glow:#ffdf80'))
fxnew('fx_sky', sky)

# ---- idle: the rings turn; the head moves in short clean steps, as owls do; the lens runs in and out
IDLE = 120
K = {}
for f in (34, 88):
    for g_, k_ in ((f - 2, 1), (f, .10), (f + 3, 1)):
        K.setdefault(g_, {})['eye'] = dict(scale=(1, 1, k_))
clip('idle', IDLE, {0: dict(sp=(0, 0)), IDLE: dict(sp=(360, -360)), 18: dict(hd=(4, 0, 0)), 22: dict(hd=(7, 5, 26), lens=(.012,)), 32: dict(lens=(.030,)), 44: dict(hd=(7, 5, 26), lens=(.030,)), 48: dict(hd=(2, -9, -14), lens=(.004,)),
                    72: dict(hd=(2, -9, -14), lens=(.0,)), 76: dict(hd=(4, 0, 0)), 30: dict(p=(0, 0, .010), rot=(2, 0, 0), fl=(4,)), 60: dict(p=(0, 0, 0), rot=(4, 0, 0), fl=(0,), tail=(4,)), 90: dict(p=(0, 0, .010), rot=(2, 0, 0), fl=(4,))},
     {}, K, loop=True, step=2)

# ---- attack: the rings swing before it like the bore of a gun; one after the other the planets leave them
ATT, HIT = 78, 38
END = A(0, -6.2, 1.25)
GATE = A(0, -.62, 1.08)
GO = [25, 27, 26, 29, 28, 30]


def fire(a, f, c):
    for i, (b, r_, an, R, c0, c1) in enumerate(PLAN):
        g0, hit = GO[i], HIT + (i % 3)
        if f <= g0:
            continue
        if f <= hit:
            t = (f - g0) / (hit - g0)
            q = t ** 1.25
            s0 = np.array(a.at(f'ring{r_}', c0))
            al = an + t * 5.0 + i
            wd = .62 * sin(pi * min(1, t * 1.02)) ** .8
            pos = lambda t_: None
            p = s0 * (1 - q) + END * q + A(cos(al), 0, sin(al)) * wd * (1 - .3 * q)
            a.put(b, p, quat((0, 0, 200 * t)), 1 + .9 * t)
            if t > .08:
                q2 = max(t - .08, 0) ** 1.25; al2 = an + (t - .08) * 5.0 + i
                p2 = s0 * (1 - q2) + END * q2 + A(cos(al2), 0, sin(al2)) * .62 * sin(pi * min(1, max(t - .08, .001) * 1.02)) ** .8 * (1 - .3 * q2)
                d = Vector(p2 - p)
                a.put(TR[i], p, Vector((0, 1, 0)).rotation_difference(d), min(1.5, .5 + 1.5 * t))
        else:
            k = float(smoothstep(f, 56 + 1.5 * i, 63 + 1.5 * i)) * (1 + .25 * math.exp(-((f - 63 - 1.5 * i) / 2) ** 2))
            a._set(b, None, None, max(k, 1e-3))


ed = at_(END)
K = {}
gt = at_(GATE + A(0, .02, 0))
show(K, 'fx_gate', (17, .2, gt, (90, 0, 0)), (22, .62, gt, (90, 60, 0)), (30, .70, gt, (90, 200, 0)), (36, .60, gt, (90, 300, 0)), (41, 0, gt, (90, 340, 0)))
for i in range(6):
    p = at_(GATE)
show(K, 'fx_wave', (25, .25, at_(GATE + A(0, -.1, 0)), (90, 0, 0)), (29, .70, at_(GATE + A(0, -.6, 0)), (90, 0, 0)), (33, .95, at_(GATE + A(0, -1.1, 0)), (90, 0, 0)), (35, 0, at_(GATE + A(0, -1.3, 0)), (90, 0, 0)))
show(K, 'fx_boom', (HIT - 1, .2, ed, (62, 0, 0)), (HIT + 2, 1.0, ed, (62, 0, 14)), (HIT + 6, 1.18, ed, (62, 0, 30)), (HIT + 11, .7, ed, (62, 0, 44)), (HIT + 15, 0, ed, (62, 0, 56)))
show(K, 'fx_boom2', (HIT - 1, .5, ed, (62, 0, 0)), (HIT + 2, 1.3, ed, (62, 0, -16)), (HIT + 7, .9, ed, (62, 0, -34)), (HIT + 12, 0, ed, (62, 0, -44)))
for i, (r, s_) in enumerate((((14, 10, 0), 1.15), ((74, 0, 40), 1.45), ((78, 0, -50), 1.30))):
    sh = lambda v: (r[0], r[1], r[2] + v)
    show(K, f'fx_orb{i}', (HIT + i, .15, ed, sh(0)), (HIT + 5 + i, s_ * .9, ed, sh(70)), (HIT + 12 + i, s_, ed, sh(150)), (HIT + 18 + i, 0, ed, sh(210)))
for i in range(8):
    a = 2 * pi * i / 8 + .3
    d = A(cos(a), .3 * (-1) ** i, sin(a) * .8 + .25)
    show(K, f'fx_star{i}', (HIT + 1, .4, ed, (0, 0, 0)), (HIT + 7, 1.4, at_(END + d * 1.05), (0, 90, 20)), (HIT + 15, 1.1, at_(END + d * 1.5), (0, 190, 40)), (HIT + 22, 0, at_(END + d * 1.65 + A(0, 0, -.3)), (0, 260, 60)))
F0 = dict(t0=(90, 0, 0), t1=(90, 0, 0), oc=(*GATE, 1))
clip('attack', ATT, {
    7: dict(p=(0, .05, -.075), rot=(12, 0, 0), hd=(12, 0, 0), lens=(0,), sp=(60, -60), t0=(16, 8, 0), tail=(8,)),
    15: dict(p=(0, .02, .02), rot=(-8, 0, 0), hd=(-4, 0, 0), sp=(300, -300), lens=(.034,)),
    18: dict(**F0, rs=(1.0, 1.0)),
    23: dict(p=(0, .07, .0), rot=(-13, 0, 0), hd=(-3, 0, 0), sp=(700, -700), tail=(-12,), **F0, rs=(1.16, 1.12)),
    27: dict(p=(0, -.09, -.03), rot=(17, 0, 0), hd=(4, 0, 0), lens=(.040,), tail=(12,), rs=(.92, .92)),
    33: dict(p=(0, -.07, -.02), rot=(13, 0, 0), sp=(1320, -1320), rs=(1.08, 1.08)),
    46: dict(p=(0, -.05, -.02), rot=(9, 0, 0), hd=(3, 0, 0), sp=(1500, -1500), lens=(.036,), **F0, rs=(1, 1)),
    60: dict(oc=(*GATE, 0), t0=BASE['t0'], t1=BASE['t1'], lens=(0,), rot=(4, 0, 0), p=(0, 0, 0)),
    ATT: dict(sp=(1800, -1800))},
     {8: 'CLOAK', 16: 'OPEN', 23: 'UP', 28: 'DOWN', 45: 'DOWN', 62: 'CLOAK'}, K, fire, hit=HIT)

# ---- defend: the wings shut, the rings grow and close round it into a sphere of dark sky
DEF, GA, GB = 68, 15, 47


def small(a, f, c):
    """The planets keep their size when the rings grow."""
    for i, (b, r_, an, R, c0, c1) in enumerate(PLAN):
        a._set(b, None, None, 1 / max(1.0, float(c['rs'][r_])) ** .55)


K = {}
sc_, gd = at_(SC), lambda y: at_(A(0, y, .03))
show(K, 'fx_sky', (8, .25, sc_, (0, 0, -60)), (GA, SR * 1.05, sc_, (0, 0, -20)), (GA + 4, SR, sc_, (0, 0, -8)), (26, SR, sc_, (0, 0, 10)), (29, SR * .95, sc_, (0, 0, 16)), (33, SR * 1.02, sc_, (0, 0, 24)), (GB, SR, sc_, (0, 0, 60)), (GB + 8, 0, sc_, (0, 0, 100)))
h1 = at_(SC + A(0, -SR - .04, .12))
show(K, 'fx_hit', (26, .4, h1, (80, 0, 0)), (28, 1.2, h1, (80, 0, 14)), (33, 0, h1, (80, 0, 24)))
show(K, 'fx_wave', (27, .25, h1, (80, 0, 0)), (32, .80, h1, (80, 0, 0)), (36, 1.05, h1, (80, 0, 0)), (39, 0, h1, (80, 0, 0)))
show(K, 'fx_gust', (GA - 3, .4, gd(0)), (GA + 4, 1.0, gd(0)), (GA + 10, 0, gd(0)))
r0, r1 = SR / RINGS[0][0], SR / RINGS[1][0]
shut = dict(p=(0, .0, -.045), rot=(8, 0, 0), hd=(14, 0, 0), foot=(-.01, 0), t0=(90, 0, 45), t1=(90, 0, -45), oc=(*SC, 1), rs=(r0, r1), tail=(10,))
clip('defend', DEF, {5: dict(p=(0, 0, .015), rot=(-6, 0, 0), hd=(-2, 0, 0), sp=(20, -20)), GA: {**shut, 'sp': (300, -300), 'rs': (r0 * 1.05, r1 * 1.05)}, GA + 4: {**shut, 'sp': (380, -380)}, 26: shut,
                     29: {**shut, 'p': (0, .05, -.065), 'rot': (2, 0, 0), 'rs': (r0 * .95, r1 * .95)}, 33: {**shut, 'rs': (r0 * 1.02, r1 * 1.02)}, 37: shut, GB: {**shut, 'sp': (640, -640)}, GB + 14: dict(oc=(*SC, 0), t0=BASE['t0'], t1=BASE['t1'], rs=(1, 1)),
                     DEF: dict(sp=(720, -720))},
     {6: 'OPEN', GA: 'GUARD', GB: 'GUARD', GB + 13: 'CLOAK'}, K, small, guard=(GA, GB))

# ---- summon: a closed sphere of rings stands on the card; it spins open, and the owl unfolds inside it
SUMN = 64
S0 = {**shut, 'rs': (r0 * .86, r1 * .86), 'oc': (*(SC - A(0, 0, .06)), 1), 'hd': (40, 0, 0), 'rot': (16, 0, 0), 'p': (0, .02, -.09), 'lens': (-.004,)}
K = {}
for f_, v in ((0, .04), (24, .04), (28, 1.25), (34, 1)):
    K.setdefault(f_, {})['eye'] = dict(scale=(1, 1, v))
s1 = at_(SC - A(0, 0, .06))
show(K, 'fx_sky', (1, SR * .84, s1, (0, 0, 0)), (12, SR * .84, s1, (0, 0, 60)), (18, SR * .74, s1, (0, 0, 140)), (24, SR * 1.25, sc_, (0, 0, 220)), (28, 0, sc_, (0, 0, 250)))
show(K, 'fx_gust', (20, .3, gd(0)), (26, 1.2, gd(0)), (33, 0, gd(0)))
show(K, 'fx_wave', (22, .4, at_(SC)), (28, 1.05, at_(SC)), (33, 0, at_(SC)))
for i in range(8):
    a = 2 * pi * i / 8
    d = A(cos(a), .5 * sin(a), .30 + .55 * abs(sin(a * 1.5)))
    show(K, f'fx_star{i}', (21, .3, at_(SC), (0, 0, 0)), (28, 1.1, at_(SC + d * .85), (0, 90, 20)), (38, .9, at_(SC + d * 1.10), (0, 190, 40)), (47, 0, at_(SC + d * 1.15 + A(0, 0, -.2)), (0, 260, 60)))
clip('summon', SUMN, {0: {**S0, 'sp': (0, 0)}, 10: {**S0, 'sp': (120, -120)}, 18: {**S0, 'sp': (520, -520), 'rs': (r0 * .76, r1 * .76)},
                      25: dict(rs=(r0 * 1.15, r1 * 1.12), oc=(*SC, 1), t0=(120, 0, 45), t1=(60, 0, -45), sp=(900, -900), p=(0, 0, -.02), rot=(-4, 0, 0), hd=(10, 0, 0), foot=(0, 0), tail=(0,)),
                      30: dict(p=(0, .02, .03), rot=(-13, 0, 0), hd=(-9, 0, 0), lens=(.036,), tail=(-10,)), 39: dict(p=(0, .02, .025), rot=(-11, 0, 0), hd=(-7, 0, 0), lens=(.036,), oc=(*SC, 0), t0=BASE['t0'], t1=BASE['t1'], rs=(1.1, 1.1), sp=(1290, -1290)),
                      50: dict(rs=(1, 1), rot=(9, 0, 0), p=(0, 0, -.025), hd=(8, 0, 0), lens=(0,)), SUMN: dict(sp=(1440, -1440))},
     {0: 'GUARD', 19: 'GUARD', 28: 'OPEN', 32: 'UP', 39: 'OPEN', 52: 'CLOAK'}, K, small)


def card():
    """Wings lifted, the planets wide about it, the glare on the rival."""
    k = dict(p=(0, 0, .01), rot=(-6, 0, 0), hd=(3, 0, 10), lens=(.02,), sp=(205, -80), t0=(37, 9, 0), t1=(-20, -13, 0), rs=(.98, 1.04), tail=(-8,), foot=(.012, 0))
    clip('card', 8, {0: k, 4: k, 8: k}, {0: 'SPREAD', 4: 'SPREAD', 8: 'SPREAD'}, lag=0)


m.card_pose = card
CARD = dict(clip='card', frame=4, yaw=24, pitch=-5, zoom=1.24, shift=(.035, -.02))
if __name__ == '__main__':
    if '--count' in sys.argv:
        C_ = {}
        for p_ in m.parts:
            k_ = ('fx ' if str(p_.w[1][0]).startswith('fx') else '') + str(p_.w[1][0])[:5] + ' ' + p_.mat
            C_[k_] = C_.get(k_, 0) + sum(len(x) - 2 for x in p_.f)
        print(sum(C_.values()), sorted(C_.items(), key=lambda x: -x[1])[:22]); sys.exit()
    m.finish(card=CARD if 'CARD' in globals() else None, ao_tint='#2a1a55', ao=0 if DRAFT else .5, soft=1)
