"""marionette - the second look of the Puppet deck: machines in human shape. Black lacquer, gunmetal, bone, wine-red cloth and one cold magenta-violet light.
Big ball joints, limbs a little too long, no faces, one part of the body is a device. The strings are thin lines of light that come out of the dark above.
Only the stage (rigid pieces, joints, strings, floor) and a few shapes come from puppet.py; Hobbarion goes on using that file's own colours."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puppet import *  # noqa
import puppet

LACQ, SHEEN, GUN, STEEL, BONE = '#101018', '#4a4e62', '#3c414d', '#8d95a6', '#c6b9a4'
BLOOD, CLOTH, BRASS, VOID = '#5a1028', '#1b0c17', '#a07a3a', '#020104'
VIO, VIOLET, PALE = 'glow:#b52cff', '#c044ff', '#f0b4ff'


def jerks(keys, fast=4):
    """Dead still, then a jerk: each value is held until shortly before the next."""
    out, fr = {}, sorted(keys)
    for a, b in zip(fr[:-1], fr[1:]):
        out[a] = keys[a]
        if b - a > fast + 1:
            out[b - fast] = keys[a]
    out[fr[-1]] = keys[fr[-1]]
    return out


# ---------------------------------------------------------------- surfaces
def dusk(t, lo=0., hi=3., low=.6, hollow=.45):
    k = 1 - S(getattr(t, 'gz', t.wz), lo, lo + (hi - lo) * .75)
    t.shade((1 - low) * .8, k, '#0a0612').shade(hollow, t.hollow, '#0a0612')
    return t


def black(t, a=None, at=.7, lo=0., hi=3., base=LACQ):
    """Black lacquer: deep, with one long cold light along the form and a faint violet one on the other side."""
    a = np.arctan2(t.wx, -t.wy) if a is None else a
    t.paint(base)
    t.paint(SHEEN, S(np.cos(a - at), .80, 1.) * .62)
    t.paint('#9aa0b8', S(np.cos(a - at), .965, 1.) * .55)
    t.paint('#5a2a7a', S(np.cos(a + 2.1), .80, 1.) * .42)
    return t


def iron(t, lo=0., hi=3., base=GUN):
    t.paint(base).light(.30, S(t.n[:, 2], .2, .95), STEEL).shade(.45, S(-t.n[:, 2], 0, .9), '#0a0612')
    return dusk(t, lo, hi, .7)


def crack(t, pts, width, view='front', core=PALE, glow=VIOLET):
    """A crack with the light behind it."""
    a = t.line(pts, width * 3.4, view, on=None, res=1, taper=.75)
    b = t.line(pts, width, view, on=None, res=1, taper=.75)
    t.paint('#4a1070', a * .75).paint(glow, t.line(pts, width * 1.7, view, on=None, res=1, taper=.75)).paint(core, b).raise_(-.006, a)


# ---------------------------------------------------------------- limbs of a mannequin
def ball_joint(m, bone, p, r, axis=(1, 0, 0), lo=0., hi=3.):
    """A great ball of gunmetal with a slot, a pin of brass on each side."""
    R = frame3(np.cross(unit(axis), (0, .05, 1)), (0, 0, 1)) if abs(unit(axis)[2]) < .9 else np.eye(3)

    def fn(t):
        iron(t, lo, hi)
        d = np.abs(t.wx)
        s_ = t.soft(r * .10 - d)
        t.paint(VOID, s_).raise_(-r * .10, s_)
        t.paint(STEEL, t.soft(r * .035 - np.abs(d - r * .16)) * .7)
        t.paint(BRASS, t.soft(r * .24 - np.hypot(t.wy, t.wz)) * (d > r * .7)).paint(VOID, t.soft(r * .06 - np.abs(t.wz)) * (d > r * .7) * t.soft(r * .2 - np.abs(t.wy)))
    m.add(place(ball(r, 22, 14).use('metal'), R, p, fn), bone)


def bone_(m, bone, a, c, r0, r1, belly=1.12, lo=0., hi=3., gap=(.0, .0), front=(0, -1, 0), seam=True, cuff=True, base=LACQ, seg=24):
    """One turned limb of black lacquer from a to c, thick r0 above and r1 below, with gunmetal collars; gap: how much is left free for the balls."""
    d = c - a
    L = np.linalg.norm(d)
    R = frame3(np.cross(unit(d), np.cross(np.asarray(front, float), unit(d))), -d)
    z0, z1 = -gap[0], -L + gap[1]
    l = z0 - z1
    prof = [(r1 * .62, z1), (r1 * .92, z1 + l * .02), (r1, z1 + l * .10), (r1 * 1.0, z1 + l * .22), ((r0 + r1) / 2 * belly * .98, z1 + l * .52), (r0 * belly, z1 + l * .76), (r0, z1 + l * .92), (r0 * .90, z1 + l * .985), (r0 * .60, z0)]

    def fn(t):
        q = (t.wz - z1) / l
        a_ = np.arctan2(t.wx, -t.wy)
        black(t, a_, .7, lo, hi, base)
        if cuff:
            for e, w in ((.085, .11), (.925, .10)):
                g = t.soft((w / 2 - np.abs(q - e)) * l)
                t.paint(GUN, g).light(.45, g * S(np.cos(a_ - .7), .75, 1), STEEL).raise_(.004, g)
                t.shade(.9, t.soft(.0045 - np.abs(np.abs(q - e) - w / 2) * l), VOID)
        if seam:
            s_ = t.soft(.0035 * (1 + r0 * 6) - np.abs(np.abs(t.wx))) * (np.abs(t.n[:, 1]) > .3) * (q > .15) * (q < .86)
            t.paint(VOID, s_).raise_(-.004, s_)
        dusk(t, lo, hi, .72)
    g = lathe(prof, seg, 4, sharp=70).use('bone')
    m.add(place(g, R, a, fn), bone)
    return R


def long_hand(m, bone, P, d, up, k=1., spread=14, curl=(8, 14, 18), side=1, lo=0., hi=3., thumb=True, curls=None):
    """A hand with fingers that are too long, each knuckle a bead. -> the finger tips."""
    d, up = unit(d), np.asarray(up, float)
    R = frame3(d, up)
    loc = lambda v: np.asarray(P) + R @ (np.asarray(v, float) * k)
    palm = hull([(-.026, .026, .02, .04, 0), (-.016, .042, .085, .02, 0), (.008, .046, .092, .010, 0), (.024, .034, .080, .0, 0), (.032, .010, .03, 0, 0)], 20, .8, 3)
    palm.v *= k

    def pp(t):
        black(t, None, .5, lo, hi).light(.25, S(t.n[:, 2], .5, 1), STEEL)
        for j in range(3):
            t.shade(.9, t.soft((.0022 - np.abs(t.wx / k - (j - 1) * .022)) * k) * (t.wy < -.03 * k) * (t.n[:, 2] > .2), VOID)
        dusk(t, lo, hi)
    m.add(place(palm, R, P, pp), bone)
    out, tips, n = None, [], 0
    fs = [(-.036, -.082, -spread * 1.1, .92), (-.012, -.096, -spread * .35, 1.06), (.013, -.094, spread * .4, 1.0), (.036, -.078, spread * 1.25, .84)] + ([(side * -.042, -.020, side * -46, .72)] if thumb else [])
    for i, (x, y, s_, L) in enumerate(fs):
        th, ang = math.radians(s_), 4
        pts = [np.array([x, y, .004])]
        for c, q in zip((curls[i] if curls else curl), (.082, .070, .072)):
            pts.append(pts[-1] + V3(math.sin(th) * math.cos(math.radians(ang)), -math.cos(th) * math.cos(math.radians(ang)), -math.sin(math.radians(ang))) * q * L)
            ang += c
        w = [loc(p) for p in pts]
        path, r = [w[0]], [.0135]
        for a, b, r0 in zip(w[:-1], w[1:], (.0115, .0100, .0085)):       # bead, thin shaft, bead
            path += [a * .86 + b * .14, a * .5 + b * .5, a * .16 + b * .84, b]
            r += [r0, r0 * .72, r0, r0 * 1.38 if b is not w[-1] else 0]
        g = tube(path, np.array(r) * k, 9, 2, sharp=180)
        g.p0[:, 0] = (np.array([L]) * .224 * k)[0]
        out = g if out is None else out + g
        tips.append(w[-1])

    def fp(t):
        q = t.z / np.maximum(t.x, 1e-4)
        t.paint(LACQ).light(.40, S(t.n[:, 2], .2, .9), STEEL)
        for e in (0, .366, .68):
            t.paint(GUN, S(1 - np.abs(q - e) / .055, 0, .5)).light(.35, S(1 - np.abs(q - e) / .03, 0, 1), STEEL)
        t.paint(STEEL, S(q, .84, .95))
        dusk(t, lo, hi, .75)
    m.add(out.use('bone').brush(fp), bone)
    return tips


def blank_head(m, bone, R, o, k=1., cracks=(), lo=0., hi=3., face=LACQ):
    """An empty oval of lacquer, taller than a head should be; a hinge line round it, and cracks with light behind."""
    g = lathe([(0, -.195), (.045, -.188), (.088, -.140), (.112, -.05), (.118, .04), (.104, .125), (.066, .185), (.022, .205), (0, .207)], 40, 4, sharp=180)
    g.v[:, 1] *= 1.16
    f = g.v[:, 1] < 0
    g.v[:, 1] -= f * .016 * np.clip(1 - np.abs(g.v[:, 0]) / .06, 0, 1) * S(g.v[:, 2], -.16, 0) * S(-g.v[:, 2], -.16, -.05)
    g.v *= k

    def fn(t):
        if face == LACQ:
            black(t, None, .75, lo, hi)
        else:                                               # a mask of old bone
            t.paint(face).light(.35, S(-t.n[:, 1], .5, 1) * S(t.n[:, 2], -.3, .5), '#efe6d6').shade(.55, S(t.wy / k, -.05, .02), '#3a2c34')
            t.paint(LACQ, S(t.wy / k, .020, .024))
        s_ = t.soft((.0035 - np.abs(t.wy / k - .022)) * k)     # the mask is a piece of its own
        t.paint(VOID, s_).raise_(-.006 * k, s_)
        t.paint(GUN, t.soft((.0035 - np.abs(t.wy / k - .032)) * k))
        dusk(t, lo, hi, .85, .3)
        for c in cracks:
            crack(t, [(x * k, z * k) for x, z in c], .0042 * k)
    m.add(place(g.use('bone'), R, o, fn), bone)


def long_blade(m, bone, path, wide, side, lo=0., hi=3., flat=.13, res=5, light=(.10, .72), thick=1., base='#4a5060', shine=.30, cut=(.62, .74), ground='#dfe6f4'):
    """A thin blade of steel along a path with a line of light in its middle; side: the way its flat looks."""
    w = np.asarray(wide, float)
    g = tube(path, np.stack([w, np.maximum(w * flat, .0005)], 1), section=[(1, 0), (.42, 1), (0, 1.15), (-.42, 1), (-1, 0), (-.42, -1), (0, -1.15), (.42, -1)], res=res, sharp=25, cap='flat', up=side).use('metal')
    a, b = light

    def fn(t):
        q = t.z / float(t.z.max())
        e = np.abs(t.x) / (np.interp(q, np.linspace(0, 1, len(w)), w) + 1e-4)
        t.paint(base).light(shine, S(t.y, 0, .012), STEEL).shade(.5, S(e, .1, .5) * (1 - S(e, .5, .62)), '#0a0612')
        t.paint(ground, S(e, *cut))
        k = S(q, a, a + .06) * (1 - S(q, b, b + .1))
        t.paint('#4a1070', t.soft(.012 * thick - np.abs(t.x)) * k * .8).paint('#e79cff', t.soft(.0050 * thick - np.abs(t.x)) * k)
        dusk(t, lo, hi, .85, .2)
    m.add(g.brush(fn), bone)


# ---------------------------------------------------------------- light
def strand(m, name, bone, at, high=1.4, lean=(0, 0), r=.0085, slack=0., show=True, own='sky'):
    """A string: a thin line of light that comes out of the dark above and ends at `at`. own: the unseen hand that holds it."""
    at = np.asarray(at, float)
    top = at + V3(lean[0], lean[1], high)
    m.threads[name] = dict(b=bone, a=own, at=Vector(at), top=Vector(top), L=float(np.linalg.norm(top - at)) + slack, show=show, tip=own)
    if show:
        n = 'str_' + name
        m.bone(n, top, at, 'root')
        g = tube([top, top * .75 + at * .25, top * .35 + at * .65, at], [0, r * .55, r, r], 6, 2, cap='flat', sharp=180).paint('#d27cff')
        g.tint(PALE, S(g.p0[:, 2], high * .3, high * .9))
        m.add(g.use(VIO), n)
        m.add(ball(r * 2.0, 8, 6).move(*at).paint(PALE).use(VIO), bone)


def sky(m, o, name='sky'):
    """The hand above that nobody sees."""
    o = np.asarray(o, float)
    m.bone(name, o, o + (0, 0, .15), 'root')
    m.solid(name, 1, (.5, .5, .1), o, [], 0, fixed=True)


def cut_light(m, name, parent, p, d0, L, drift=(0, 0, 0), n=5, r=.008):
    """The end of a cut string."""
    pts, d = [np.asarray(p, float)], np.asarray(d0, float)
    for _ in range(n):
        d = unit(unit(d) + unit(np.asarray(drift, float) + V3(0, 0, -9.8)) * .45)
        pts.append(pts[-1] + d * L / n)
    names = lightline(m, name, pts, parent, r, .010, drift, muscle=.10)
    g = m.parts[-1]
    g.paint('#d27cff').use(VIO)
    return names


# ---------------------------------------------------------------- cloth
def torn(m, cols, bones, weights, paint_, thick=.014, res=1):
    """A hanging cloth from columns of points (top to hem). p0: across -1..1, down 0..1."""
    n, k = len(cols), len(cols[0])
    g = loft(cols, res=res, cross=1, sharp=180)
    nu, nv = len(g.v) // ((k - 1) * res + 1), (k - 1) * res + 1
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij')
    g.p0 = np.stack([u.ravel(), v.ravel(), v.ravel() * 0], 1)
    g = velvet(g.solidify(thick))
    m.own(g.brush(paint_), bones, weights(g.p0[:, 0], g.p0[:, 1], g.v))
    return g


def hood(m, bone, R, o, k=1., low=.34, flare=.40, lo=0., hi=3., seed=2, tip=(.10, .10), edge=VIOLET):
    """A hood with nothing inside."""
    rs = np.random.RandomState(seed)
    zs = np.array([-low, -low * .55, -.10, .02, .14, .25, .34, .405, .44])
    r_ = np.array([flare, flare * .80, .215, .158, .162, .158, .125, .070, .004])
    op = np.radians([16, 20, 30, 40, 42, 38, 27, 12, 2])        # half the opening in front
    N = 45
    tear = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, 15), rs.rand(15))
    cols = []
    for i, u in enumerate(np.linspace(0, 1, N)):
        c = []
        for z, r, h in zip(zs, r_, op):
            a = h + u * (2 * np.pi - 2 * h)
            q = S(z, .20, .44)
            f = 1 + .07 * math.cos(a * 9) * S(-z, -.02, .20)
            y = -math.cos(a) * r * 1.12 * f - .055 * q * (1 - q) * 4 * (math.cos(a) > 0) + tip[1] * q
            zz = z - (.16 * low / .34 * tear[i] if z == zs[0] else 0) + .02 * (math.cos(a) > .6) * S(z, .2, .3)
            c.append(V3(math.sin(a) * r * f + tip[0] * q * q, y, zz) * k)
        cols.append(c[::-1])
    g = loft(cols, res=1, cross=2, sharp=180)
    nv = len(zs)
    g.p0 = g.v.copy()
    g = velvet(g.solidify(.016 * k))

    def fn(t):
        a = np.arctan2(t.wx, -t.wy)
        ins = S(-(t.n[:, 0] * np.sin(a) - t.n[:, 1] * np.cos(a)), -.05, .25)
        fd = .5 + .5 * np.cos(a * 9)
        t.paint(CLOTH).paint('#3a1428', S(fd, .55, 1) * S(-t.wz, -.1 * k, .15 * k) * .8)
        t.paint('#4a2a44', S(t.n[:, 2], .1, .9) * .55)
        t.shade(.5, (1 - fd) ** 1.5 * S(-t.wz, -.05 * k, .15 * k), VOID)
        t.paint(VOID, ins)
        dusk(t, lo, hi, .8, .3)
    m.add(place(g, R, o, fn), bone)
    m.add(place(ball((.125 * k, .115 * k, .19 * k), 16, 10).move(0, .035 * k, .13 * k).paint(VOID).use('cloth'), R, o), bone)      # the dark in it


def dark_drapes(m, *a, **kw):
    n = len(m.parts)
    drapes(m, *a, **kw)
    for g in m.parts[n:]:
        c = g.col[:, :3]
        gold = (c[:, 1] > c[:, 2] * 1.6) & (c[:, 1] > .06)
        c[:] = np.where(gold[:, None], rgb('#7a2cb0') * (.4 + c[:, :1] * 1.2), c * np.array([.40, .45, .60]))


def violet_arc(r0, r1, a0, a1, alpha=.85, c='#d06aff'):
    return sweep_arc(r0, r1, a0, a1, c, alpha)


# ---------------------------------------------------------------- limbs that reach for a place
def bend(A, T, pole, l1, l2):
    """Where the elbow lies between A and T."""
    d = np.asarray(T, float) - A
    n = float(np.linalg.norm(d))
    u, n = d / n, min(n, (l1 + l2) * .995)
    a = (l1 ** 2 - l2 ** 2 + n * n) / (2 * n)
    p = pole - u * (pole @ u)
    return A + u * a + unit(p) * math.sqrt(max(l1 ** 2 - a * a, 0))


def reach(m, name, own, A, end, T, pole, l1, l2):
    """Two bones, <name>1 and <name>2, from a point A of the bone `own` to a point T of the bone `end`; they follow both in every clip. -> the elbow."""
    A, T, pole = np.asarray(A, float), np.asarray(T, float), np.asarray(pole, float)
    E = bend(A, T, pole, l1, l2)
    m.bone(name + '1', A, E, 'root')
    m.bone(name + '2', E, T, 'root')

    def follow(W):
        a, t = np.array(spot(W, own, A)), np.array(spot(W, end, T))
        e = bend(a, t, np.array(W[own][0] @ Vector(pole)), l1, l2)
        out = {}
        for n_, p0, p1, q0, q1 in ((name + '1', A, E, a, e), (name + '2', E, T, e, t)):
            d0, d = Vector(p1 - p0), Vector(q1 - q0)
            out[n_] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(q0 - p0), scale=(1, d.length / d0.length, 1))
        return out
    m.hooks.append(follow)
    return E


def fangs(pts, up, high, n, thick=.02, base=.05, power=1.):
    """A band of steel along a line, its upper edge cut into n teeth: one half of a trap. up: which way the teeth look; high: their length (a number, or fn(share of the way))."""
    p = spline(np.asarray(pts, float), 8)
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s_ /= s_[-1]
    q = np.linspace(0, 1, n * 4 + 1)
    c = np.stack([np.interp(q, s_, p[:, k]) for k in range(3)], 1)
    up = np.asarray(up, float)
    h = np.array([1 - abs(((x * n) % 1) * 2 - 1) if i < len(q) - 1 else 0 for i, x in enumerate(q)]) ** power
    hi = np.array([high(x) if callable(high) else high for x in q])
    t = np.gradient(c, axis=0)
    out = np.cross(t, up)
    out /= np.linalg.norm(out, axis=1)[:, None]
    lay = [(-base, thick), (0, thick), (None, thick * .10)]
    v, f = [], []
    for z, w in lay:
        for sg in (1, -1):
            e = (hi * h + .004)[:, None] if z is None else z
            v.append(c + up * e + out * sg * w * (1 if z is not None else .1 + .9 * (1 - h)[:, None]))
    N = len(q)
    v = np.concatenate(v)
    R = lambda k, i: k * N + i                              # rows: 0/1 low out/in, 2/3 middle, 4/5 tips
    for i in range(N - 1):
        for a, b in ((0, 2), (2, 4), (4, 5), (5, 3), (3, 1), (1, 0)):
            f.append((R(a, i), R(a, i + 1), R(b, i + 1), R(b, i)))
    for i in (0, N - 1):
        g_ = [R(k, i) for k in (0, 2, 4, 5, 3, 1)]
        f.append(tuple(g_ if i else g_[::-1]))
    g = Geo(v, f, sharp=25)
    g.p0 = np.stack([np.tile(q, 6), np.concatenate([np.full(N, 0.), np.full(N, 0.), np.full(N, 1.), np.full(N, 1.), 1 + h, 1 + h]), np.zeros(6 * N)], 1)

    def fn(t_):
        iron(t_, 0, 3)
        k = S(t_.y, 1.05, 1.9)
        t_.paint(STEEL, k).paint('#e6ebf6', S(t_.y, 1.5, 2.) * .7)
        t_.shade(.6, t_.soft(.03 - np.abs(t_.y - 1.), .02), VOID)
    return g.use('metal').brush(fn)
