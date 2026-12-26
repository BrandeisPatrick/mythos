"""Stills for a possible new deck, SEALED: every guardian is a closed relic that unfolds into its true shape. Nothing for the game here.
  /opt/blender-venv/bin/python blender/decks/new/sealed.py small|medium|ace|closed|opening [--texture=1024]   -> sealed_<name>.webp (the last two into build/new)
  /opt/blender-venv/bin/python blender/decks/new/sealed.py entrance                                           -> sealed_entrance.webp, from closed, opening and ace
The family: ivory plates with gold rims on a black frame, one sun inside, light in every seam. The plates of the open ace ARE the shell of the closed one."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from forge import *
import numpy as np

ROOT_ = os.path.join(HERE, '..', '..', '..')
A = lambda *q: np.array(q, float)
AMBER, HOT = 'glow:#ffb52e', 'glow:#ffe08a'
which = next(a for a in sys.argv[1:] if not a.startswith('-'))
M = Monster('sealed_' + which, 'Sealed', deck='Clockwork', role='medium', attribute='LIGHT', type='Machine', level=4, atk=1500, defense=1500, accent='#ffe6b0', range='melee', reach=3, lore='')
M.bone('root', (0, 0, 0), (0, 0, 1))
PARTS = []


def add(g): PARTS.append(g); return g


def fresh(g): g.p0 = g.v.copy(); return g


def outward(g):
    """Turns the faces so that they look out."""
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[k]], g.v[q[k + 1]])) for q in g.f for k in range(1, len(q) - 1))
    if vol < 0: g.f = [q[::-1] for q in g.f]
    return fresh(g)


def rings(R, sharp=40, closed=False):
    """A skin over rings of points (n rings, k points each)."""
    R = np.asarray(R, float); n, k = R.shape[:2]
    f = [(a * k + b, a * k + (b + 1) % k, ((a + 1) % n) * k + (b + 1) % k, ((a + 1) % n) * k + b) for a in range(n if closed else n - 1) for b in range(k)]
    v = R.reshape(-1, 3)
    if not closed:
        for a in (0, n - 1):
            v = np.vstack([v, R[a].mean(0)]); c = len(v) - 1
            f += [(c, a * k + (b + 1) % k, a * k + b) if a == 0 else (c, a * k + b, a * k + (b + 1) % k) for b in range(k)]
    return outward(Geo(v, f, sharp=sharp))


SOFT = [(math.copysign(abs(math.cos(q)) ** .75, math.cos(q)), math.copysign(abs(math.sin(q)) ** .75, math.sin(q))) for q in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
KEEN = [(1.25, 0), (.62, .62), (.2, .95), (-.4, 1.), (-.9, .7), (-1., 0), (-.9, -.7), (-.4, -1.), (.2, -.95), (.62, -.62)]      # a keen edge on one side


def limb(pts, w, t, sec=SOFT, res=10, sharp=40):
    """A carved piece along a line in the picture plane (x, z): w half its width there, t half its depth; both one number for each point or a number."""
    P = spline([(x, 0, z) for x, z in pts], res); u = np.linspace(0, 1, len(P))
    W, T = (np.full(len(P), q) if np.isscalar(q) else np.interp(u, np.linspace(0, 1, len(q)), q) for q in (w, t))
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 2], 0 * u, d[:, 0]], 1)
    return rings([[P[i] + n[i] * a * W[i] + A(0, b * T[i], 0) for a, b in sec] for i in range(len(P))], sharp)


def roll(at, r, start, way=1, turns=1.6, n=22, end=.16):
    """The line of a scroll in the picture plane; its first point lies at the angle `start` (degrees), way 1 against the clock."""
    q = np.linspace(0, 1, n); a = math.radians(start) + way * q * turns * 2 * math.pi; k = r * (1 - q * (1 - end)) ** 1.0
    return [(at[0] + k[i] * math.cos(a[i]), at[1] + k[i] * math.sin(a[i])) for i in range(n)]


def ivory(t):
    n = t.n[:, 2] * .55 - t.n[:, 1] * .45 + t.noise(.5, 3, 2) * .08
    t.paint(t.ramp(n, [(-.9, '#8d7a72'), (-.2, '#c9b8a4'), (.35, '#f3e8d2'), (.9, '#fffaf0')]))


def gold(t):
    n = t.n[:, 2] * .7 - t.n[:, 1] * .3
    t.paint(t.ramp(n, [(-.9, '#7a4e1c'), (0, '#c8963e'), (.6, '#f0cc7a'), (1.1, '#fff2c8')]))


def coal(t):
    n = t.n[:, 2] * .7 - t.n[:, 1] * .3 + t.noise(.2, 2, 2) * .08
    t.paint(t.ramp(n, [(-.8, '#07070b'), (.2, '#14141c'), (.8, '#2c2c3a'), (1.2, '#5a5a6e')]))


shell = lambda g: add(g.use('bone').surface('smooth').brush(ivory))
black = lambda g: add(g.use('metal').surface('smooth').brush(coal))
brass = lambda g: add(g.use('metal').surface('smooth').brush(gold))
light = lambda g: add(g.use(AMBER).surface('smooth').paint('#ffb040'))
hot = lambda g: add(g.use(HOT).surface('smooth').paint('#ffe08a'))
unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)


def framed(outline, base=None):
    """The painter of a plate: a gold rim, a dark groove beside it, ivory inside."""
    P = np.array(outline, float); Q = np.roll(P, -1, 0)

    def fn(t):
        (base or ivory)(t)
        d = np.full(len(t.x), 9.)
        for p, q in zip(P, Q):
            e = q - p; k = np.clip(((t.x - p[0]) * e[0] + (t.z - p[1]) * e[1]) / max(e @ e, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(t.x - p[0] - k * e[0], t.z - p[1] - k * e[1]))
        t.paint('#d8a648', t.soft(.045 - d, .008)); t.paint('#ffe9b0', t.band(d, .040, .010) * .7)
        t.paint('#4a3a34' if not base else '#050508', t.band(d, .062, .012)); t.paint('#b49a6a' if not base else '#8a6a34', t.band(d, .13, .008) * .8)
    return fn


def put(g, o, X, Z):
    """Sets a part, drawn in the picture plane (x right, z up, face to -y), into space."""
    X, Z = unit(X), unit(Z); Z = unit(Z - X * (Z @ X)); Y = np.cross(Z, X); g.v = np.asarray(o, float) + g.v @ np.array([X, Y, Z]); return g


def panel(outline, o=(0, 0, 0), X=(1, 0, 0), Z=(0, 0, 1), thick=.07, bulge=.06, side=1, back=True, wrap=None, dark=False):
    """An ivory plate with its black back. side -1: its mirror image."""
    P = [(x * side, z) for x, z in outline][::side]
    c = np.mean(P, 0); out = []
    g = fresh(plate(P, thick, bulge, 4)); out.append((g, 'dark' if dark else 'shell', framed(P, coal if dark else None)))
    if back: out.append((fresh(plate([(c[0] + (x - c[0]) * .93, c[1] + (z - c[1]) * .95) for x, z in P], thick * .9, .02, 3)).move(0, thick * .9, 0), 'black', None))
    for g, k, fn in out:
        if wrap: g.v = wrap(g.v)
        put(g, o, X, Z)
        add(g.use('metal' if k == 'dark' else 'bone').surface('smooth').brush(fn)) if k != 'black' else black(g)


def both(fn):
    for k in (1, -1): fn(k)


def glow_line(pts, r=.02): light(tube([tuple(p) for p in pts], r, 8, 4))


# ---------------------------------------------------------------- a wing blade: a shard of the closed shell in two plates, light in the cut between them
SH_L = [(0, -.16), (.10, -.42), (.45, -.50), (.80, -.30), (1, .10)]
SH_R = [(0, .16), (.12, .40), (.40, .50), (.75, .42), (1, .14)]


def shard(L, w, o, X, Z, side=1, cut=.36):
    l = lambda v: float(np.interp(v, *zip(*SH_L))) * w * 2; r = lambda v: float(np.interp(v, *zip(*SH_R))) * w * 2
    o, X, Z = np.asarray(o, float), unit(X), unit(Z); Z = unit(Z - X * (Z @ X)); s = .10 * w * 2 / L                     # the cut runs aslant
    lo = [(l(0), 0), (r(0), 0), (r(.12), .12 * L), (r(cut - s), (cut - s) * L), (l(cut + s), (cut + s) * L), (l(.10), .10 * L)]
    g = .05 / L * 1.6
    hi = [(l(cut + s + g), (cut + s + g) * L), (r(cut - s + g), (cut - s + g) * L), (r(.42), .42 * L), (r(.75), .75 * L), (r(1), .985 * L), (l(1), L), (l(.80), .80 * L), (l(.47), .47 * L)]
    panel(lo, o, X, Z, side=side, dark=True); panel(hi, o, X, Z, side=side)
    Y = np.cross(Z, X); P = lambda x, z, y=0: o + X * x * side + Z * z + Y * y
    light(tube([P(l(cut + s) * .96, (cut + s + g / 2) * L, .02), P(r(cut - s) * .96, (cut - s + g / 2) * L, .02)], .035, 8, 1))
    light(tube([P(0, L * .50, -.095), P(-.01, L * .70, -.09), P(.06 * w, L * .90, -.06)], [.012, .020, .004], 8, 3))
    black(fresh(tube([P(0, -.45, .06), P(0, .0, .06), P(0, .22 * L, .08)], [.10, .13, .05], 14, 3)))
    brass(fresh(ball(.15, 18, 12)).move(*P(0, -.02, .02)))


# ---------------------------------------------------------------- the ace: ten blades, closed as a monolith (t = 0) or open as wings (t = 1)
def guardian(t):
    lift = 0.
    T = lambda i: float(np.clip(t * 1.6 - .12 * i, 0, 1)) if t < 1 else 1.
    ang, Ls = [24, 43, 62, 82, 104], [7.0, 6.5, 5.4, 4.1, 2.9]
    for i in range(5):
        for k in (1, -1):
            a = math.radians(ang[i]); e = T(i); e = e * e * (3 - 2 * e)
            z1 = A(k * math.sin(a), .10 + .05 * i, math.cos(a)); o1 = A(k * (.85 + .13 * i), .75 + .07 * i, 5.75 - .27 * i); x1 = A(math.cos(a), 0, -k * math.sin(a))
            f = math.radians(18 + 36 * i) * k; R = 1.12                         # closed: a bud of ten faces round the core, tips together
            o0 = A(R * math.sin(f), -R * math.cos(f), .9); z0 = unit(A(-math.sin(f) * .16, math.cos(f) * .16, 1)); x0 = A(math.cos(f), math.sin(f), 0)
            z = unit(z0 * (1 - e) + z1 * e + A(k * .25, -.25, 0) * e * (1 - e) * 2); x = unit(x0 * (1 - e) + x1 * e); o = o0 * (1 - e) + o1 * e + A(k * .5, -.3, .2) * e * (1 - e) * 2
            L = 6.0 * (1 - e) + Ls[i] * e
            shard(L, (.47 * (1 - e) + (.52 - .03 * i) * e), o, x, z, side=k)
    if t < 1:
        black(fresh(lathe([(0, .0), (1.05, .0), (1.45, .22), (1.50, .50), (1.32, .74), (1.30, 1.02), (1.05, 1.1), (0, 1.1)], 10, 1, 25)))
        for z, r in ((.50, 1.51), (.98, 1.33)): brass(fresh(ring(r, .05, 60)).move(0, 0, z))
    if t < .05:                                                               # the seal: a heavy foot, a lock ring, a sun behind the seams
        light(fresh(lathe([(0, .9), (.84, .92), (.62, 2.5), (.34, 4.4), (.08, 6.0), (0, 6.1)], 40, 3)))
        brass(fresh(ring(1.02, .09, 60, 12)).move(0, 0, 3.15)); light(fresh(ring(1.06, .04, 60, 10)).move(0, 0, 3.15))
        hot(fresh(ball(.30, 24, 16)).scale(1, .5, 1).move(0, -1.08, 3.15)); brass(fresh(ring(.40, .07, 40, 10)).rot(90).move(0, -1.08, 3.15))
        return
    n0 = len(PARTS)
    # the sword that is its lower body
    up = 0 if t >= 1 else .0
    def half(k):
        q = [(.035, 4.15), (.40, 4.12), (.80, 3.55), (.60, 2.95), (.60, 1.5), (.42, .65), (.035, -.75)]
        P = [(x * k, z) for x, z in q][::k]; g = fresh(plate(P, .10, .13, 5)); add(g.use('bone').surface('smooth').brush(framed(P)))
        P = [(x * .9, z * .97 + .1) for x, z in P]; black(fresh(plate(P, .10, .05, 3)).move(0, .10, 0))
        g = limb([(.28, 3.90), (.80, 4.02), (1.35, 3.92), (1.85, 3.58), (2.25, 3.02)], [.20, .24, .20, .12, .005], [.14, .13, .10, .06, .01], KEEN)
        g.v[:, 0] *= k; shell(outward(g))
        brass(fresh(tube([(k * .42, -.13, 3.94), (k * .80, -.14, 4.02), (k * 1.35, -.11, 3.92), (k * 1.80, -.07, 3.62)], [.03, .03, .024, .008], 8, 6)))
    both(half)
    light(fresh(tube([(0, -.10, 4.1), (0, -.12, 3.0), (0, -.10, .9), (0, -.04, -.45)], [(.05, .05), (.055, .05), (.04, .04), (.006, .006)], 10, 4)))
    # the body: black frame, breast plates that stand open like doors, the sun behind them
    black(fresh(lathe([(0, 3.7), (.26, 3.75), (.24, 4.1), (.30, 4.4), (.52, 4.9), (.60, 5.3), (.50, 5.65), (.20, 5.85), (.15, 6.1), (0, 6.12)], 36, 3)).scale(1.12, .72, 1))
    hot(fresh(ball(.34, 30, 20)).move(0, -.42, 5.02)); brass(fresh(ring(.44, .055, 44, 10)).rot(90).move(0, -.44, 5.02))
    for i in range(3):
        z = 4.52 - .20 * i; w = .36 - .045 * i
        both(lambda k: panel([(.02, -.10), (w, .05), (w * .95, .17), (.02, .06)], (0, -.36 + .035 * i, z), (1, .45 * k, 0), (0, 0, 1), .05, .02, k, False))
    def chest(k):
        panel([(.0, -.42), (.30, -.62), (.78, -.10), (.86, .42), (.40, .62), (.02, .40)], (k * .46, -.52, 5.08), (1, .75 * k, 0), (0, .10, 1), .08, .10, k)
        for j, (s, z, y, a) in enumerate(((1.0, 5.62, -.10, 0), (.78, 5.42, -.30, 14))):      # shoulders, two layers that sweep up
            b = math.radians(a); panel([(q[0] * s, q[1] * s) for q in [(.0, -.30), (.55, -.42), (1.05, -.05), (1.62, .95), (.80, .55), (.10, .32)]], (k * .50, y, z), (math.cos(b), .22 * k, -k * math.sin(b)), (0, .15, 1), .09, .16, k)
    both(chest)
    # the helm: no face, one gaze
    H = A(0, -.16, 6.0)
    black(fresh(ball(.33, 24, 16)).scale(.92, 1, 1.25).move(*(H + A(0, .06, .46))))
    def helm(k):
        wr = lambda v: v + np.stack([0 * v[:, 0], 1.15 * v[:, 0] ** 2 + .16 * np.maximum(0, .42 - v[:, 2]) * 0, 0 * v[:, 0]], 1)
        panel([(.012, -.12), (.14, .02), (.30, .36), (.34, .44), (.012, .32)], H + A(0, -.32, 0), side=k, thick=.05, bulge=.03, back=False, wrap=wr)
        panel([(.012, .44), (.36, .56), (.33, .86), (.012, 1.12)], H + A(0, -.32, 0), side=k, thick=.05, bulge=.04, back=False, wrap=wr)
        for q, w, fn in ((0, (.050, .072, .02), black), (-.05, (.022, .036, .006), lambda g: hot(g))):
            fn(fresh(tube([H + A(k * .02, -.36 + q, .36), H + A(k * .18, -.33 + q, .43), H + A(k * .33, -.24 + q, .53)], w, 10, 4)))
        for a, L, w in ((13, 1.45, .13), (36, 1.15, .12), (60, .85, .10)):
            b = math.radians(a); panel([(-w, 0), (w, 0), (w * .8, L * .55), (0, L), (-w * .7, L * .5)], H + A(k * (.10 + a * .004), .02 + a * .002, .78 - a * .004), (math.cos(b), 0, -k * math.sin(b)), (k * math.sin(b), .12, math.cos(b)), .05, .03, k)
    both(helm)
    brass(fresh(ball(.07, 16, 10)).scale(1, .7, 1.7).move(*(H + A(0, -.36, .98))))
    for g in PARTS[n0:]:                                                      # body and sword outweigh the wings; the helm a little more
        g.v = (g.v - A(0, 0, 5.0)) * 1.28 + A(0, -.12, 4.95)
        if t < 1: g.v = (g.v - A(0, 0, 5.0)) * .86 + A(0, 0, 4.9); g.v[:, 2] = np.maximum(g.v[:, 2], .7)      # still rising out of the foot


def ace(): guardian(1.); return dict(yaw=-16, pitch=-14, zoom=1.1)
def closed(): guardian(0.); return dict(yaw=-16, pitch=2, zoom=.94)
def opening(): guardian(.36); return dict(yaw=-16, pitch=-2, zoom=1.0)


# ---------------------------------------------------------------- small: the cube that opens into a hawk
def small():
    black(fresh(tube([(0, 1.15, -.42), (0, .55, -.22), (0, .0, .0), (0, -.42, .25), (0, -.62, .62)], [(.10, .08), (.26, .24), (.40, .42), (.30, .32), (.20, .22)], 24, 6)))
    # the breast: the open cube with its light
    g = hot(fresh(block((.40, .40, .40), 1, .03)).rot(0, 45, 0).rot(20).move(0, -.52, .02))
    for a in (45, 135, 225, 315):
        b = math.radians(a); d = A(math.cos(b), 0, math.sin(b)); panel([(-.24, 0), (.24, 0), (.30, .26), (.0, .50), (-.30, .26)], A(0, -.44, .02) + d * .30, np.cross(A(0, -1, 0), d) * -1, d + A(0, .75, 0), .06, .04)
    def wing(k):
        P = lambda q: [(x, z) for x, z in q]; o = (0, .08, .12); X = (1, .30 * k, 0); Z = (0, .10, 1)
        for i, q in enumerate(([(.26, -.12), (.98, .22), (1.02, .98), (.34, .56)], [(1.07, .27), (1.80, .72), (1.72, 1.44), (1.10, 1.03)], [(1.86, .78), (2.62, 1.52), (2.86, 2.40), (1.80, 1.50)])):
            panel(q, o, X, Z, .10, .06, k)
        X_, Z_ = unit(X), unit(Z); at = lambda x, z, y=0: A(*o) + X_ * x * k + Z_ * z + A(0, y, 0)
        for a, b in (((1.02, .20), (1.06, 1.02)), ((1.83, .70), (1.76, 1.50))): light(tube([at(*a, .02), at(*b, .02)], .04, 8, 1))
        F = [(.42, -.02, 188, 1.15), (.74, .12, 180, 1.35), (1.10, .32, 171, 1.55), (1.45, .55, 161, 1.75), (1.82, .82, 150, 1.95), (2.16, 1.14, 137, 2.05), (2.45, 1.45, 121, 2.05), (2.66, 1.85, 102, 1.85)]
        for i, (x, z, a, L) in enumerate(F):                                   # long feathers, each a shard
            b = math.radians(a); d = X_ * k * math.sin(b) + Z_ * math.cos(b); s = X_ * k * math.cos(b) * -1 + Z_ * math.sin(b)
            w = .17; panel([(-w * .7, -.05), (w * .7, -.05), (w, L * .45), (w * .5, L * .86), (-w * .3, L), (-w, L * .6)], at(x, z, .10 + .035 * i), s * -k * -1, d, .05, .03, 1, True)
    both(wing)
    for i, a in enumerate((-34, -17, 0, 17, 34)):                              # tail
        b = math.radians(a); d = A(math.sin(b), .75, -math.cos(b)); panel([(-.11, 0), (.11, 0), (.19, .9), (.0, 1.30), (-.19, .9)], A(math.sin(b) * .12, .80 + abs(a) * .002, -.36), (math.cos(b), 0, math.sin(b)), d, .05, .03)
    # the head: a corner of the cube, a hooked beak
    H = A(0, -.72, .78); black(fresh(ball(.25, 22, 14)).scale(.95, 1.15, 1).move(*H))
    def head(k):
        shell(outward(rings([[A(k * a * w, y, z + b * h) + H for a, b in ((.05, 1), (.75, .75), (1.05, .1), (.85, -.12), (.4, .1), (.05, .35))] for y, w, z, h in ((.42, .20, .16, .16), (.10, .30, .06, .24), (-.22, .24, .02, .22), (-.42, .11, -.01, .15))], 30)))
        hot(fresh(tube([H + A(k * .27, -.02, .03), H + A(k * .24, -.20, .00), H + A(k * .14, -.36, -.03)], [.012, .034, .010], 8, 4)))
        g = limb([(.02, .0), (.35, .10), (.70, .22), (1.10, .40)], [.09, .10, .07, .004], .03, KEEN); g.v = np.stack([k * (.16 + g.v[:, 1] + g.v[:, 0] * .16), H[1] + .15 + g.v[:, 0] * .9, H[2] + .14 + g.v[:, 2]], 1); shell(outward(g))
        # talons thrown forward
        a, b, c_ = A(k * .24, -.05, -.38), A(k * .36, -.42, -.72), A(k * .34, -.80, -.98)
        black(fresh(tube([a, b, c_], [.13, .08, .07], 14, 5))); brass(fresh(ball(.09, 14, 10)).move(*b))
        for s in (-1, 0, 1): brass(fresh(tube([c_, c_ + A(s * .13, -.20, .06), c_ + A(s * .20, -.36, -.06), c_ + A(s * .20, -.38, -.24)], [.055, .05, .035, .003], 10, 5)))
        brass(fresh(tube([c_, c_ + A(0, .15, -.04), c_ + A(0, .20, -.20)], [.05, .04, .003], 10, 5)))
    both(head)
    brass(fresh(tube([H + A(0, -.30, -.02), H + A(0, -.50, -.0), H + A(0, -.66, -.10), H + A(0, -.68, -.28)], [(.12, .13), (.10, .11), (.06, .07), (.004, .004)], 16, 6)))
    return dict(yaw=-24, pitch=-4, zoom=1.0)


# ---------------------------------------------------------------- medium: the disc that opens into a beast, its shield becomes the mane
def medium():
    T = lambda p, r, n=20: tube([A(*q) for q in p], r, n, 6)
    black(fresh(fuse([T([(0, -1.05, 1.95), (0, -.55, 1.72), (0, .1, 1.62), (0, .8, 1.66), (0, 1.45, 1.55), (0, 1.75, 1.40)], [(.30, .34), (.50, .62), (.44, .52), (.34, .38), (.42, .46), (.20, .20)])] +
        [T([(k * .36, -.50, 1.62), (k * .56, -.30, 1.02), (k * .54, -.62, .48), (k * .54, -.88, .14)], [.30, .20, .13, .13]) for k in (1, -1)] +
        [T([(k * .30, 1.35, 1.52), (k * .54, 1.00, .98), (k * .50, 1.62, .60), (k * .50, 1.42, .14)], [.36, .25, .12, .13]) for k in (1, -1)], .05, 5, 9000)))
    tail = [(0, 1.70, 1.45), (0, 2.35, 1.22), (0, 3.05, 1.45), (0, 3.45, 2.15), (0, 3.35, 2.95)]
    black(fresh(tube(tail, [.17, .12, .10, .09, .07], 16, 8)))
    P = spline(tail, 8)
    for i in (7, 13, 19, 25): d = unit(P[i + 1] - P[i]); shell(fresh(lathe([(.10, -.17), (.19, -.14), (.16, .10), (.10, .16)], 18).aim(P[i], d))); 
    panel([(-.16, 0), (.12, .0), (.34, .55), (.30, 1.05), (-.10, 1.70), (-.20, .8)], tail[-1], (0, 1, 0), (0, -.45, 1), .07, .05)
    # the back: arched plates, light between them
    for i, (y, z, r, L) in enumerate(((-.42, 1.70, .66, .52), (.10, 1.62, .58, .50), (.60, 1.62, .50, .48), (1.10, 1.58, .50, .50))):
        th = np.linspace(-1.25, 1.25, 15); R = []
        for q, yy, k in ((0, -.5, .94), (.3, -.35, 1.02), (.75, .30, 1.06), (1, .62, 1.10)):
            R.append([A(math.sin(a) * r * k, y + yy * L + .10 * math.cos(a * 1.2), z + math.cos(a) * r * k * 1.08) for a in th] + [A(math.sin(a) * r * k * .92, y + yy * L + .10 * math.cos(a * 1.2), z + math.cos(a) * r * k * 1.0) for a in th[::-1]])
        shell(rings(R, 35)); light(tube([A(*q) + A(0, .02, -.01) for q in R[0][1:14]], .022, 8, 2)); brass(fresh(tube([A(*q) for q in R[3][:15]], .026, 8, 2)))
        panel([(-.05, 0), (.38, .0), (.52, .34), (.12, .22)], (0, y - .15, z + r * 1.02), (0, 1, 0), (0, 0, 1), .07, .02, 1, False)
    # legs in plates
    def legs(k):
        def cuff(a, b, r0, r1):
            a, b = A(*a), A(*b); L = np.linalg.norm(b - a); shell(fresh(lathe([(r0 * .8, 0), (r0, .03), (r0 * 1.08, L * .35), (r1 * 1.05, L * .9), (r1 * .8, L)], 9, 1, 30).aim(a, unit(b - a)))); brass(fresh(lathe([(r0 * .9, -.02), (r0 * 1.12, -.01), (r0 * 1.12, .05), (r0 * .95, .06)], 24).aim(a, unit(b - a))))
        cuff((k * .57, -.40, .90), (k * .54, -.68, .40), .25, .17); cuff((k * .52, 1.48, .72), (k * .50, 1.48, .28), .20, .16)
        panel([(-.42, -.40), (.05, -.62), (.42, -.10), (.36, .42), (-.10, .58), (-.44, .20)], (k * .70, -.45, 1.45), (0, k, 0), (-k * .18, 0, 1), .09, .16, k)
        panel([(-.40, -.52), (.02, -.72), (.36, -.20), (.40, .32), (.0, .52), (-.40, .20)], (k * .66, 1.18, 1.36), (0, k, 0), (-k * .18, 0, 1), .09, .16, k)
        for y in (-.98, 1.32):
            for s in (-1, 0, 1): brass(fresh(tube([(k * .54 + s * .11, y + .06, .16), (k * .54 + s * .13, y - .16, .17), (k * .54 + s * .14, y - .32, .02)], [.08, .07, .004], 12, 5)))
    both(legs)
    # the mane: nine sectors of the disc round one ring of light
    C, Zp = A(0, -.86, 2.12), unit(A(0, .34, 1)); Xp = A(1, 0, 0); n = 9; Yp = np.cross(Zp, Xp)
    for i in range(n):
        a = math.radians(-128 + 256 * i / (n - 1)); d = Xp * math.sin(a) + Zp * math.cos(a); q_ = Xp * math.cos(a) - Zp * math.sin(a); L = 1.02 - .16 * abs(a) / 2.2
        h = math.tan(math.radians(256 / (n - 1) / 2) * .96); r0, r1, r2 = .50, .93, .98; w = r2 * h; b = -np.sign(round(a, 3))
        panel([(-r0 * h, 0), (r0 * h, 0), (r1 * h, r1 - r0), (-r1 * h, r1 - r0)], C + d * r0, q_, d - Yp * .12, .08, .03, dark=True)
        tip = [(w * 1.28, L * .52), (w * .95 * b + (0 if b else 0), L * 1.42), (-w * 1.28, L * .52)] if b == 0 else [(w * 1.30, L * .55), (w * 1.05, L * 1.45), (.1 * w, L * .92), (-w * 1.28, L * .50)]
        q = [(-w, 0), (w, 0)] + tip
        if b < 0: q = [(-x, z) for x, z in q][::-1]
        panel(q, C + d * r2 - Yp * .05, q_, d - Yp * .30, .10, .07)
        g0 = C + d * (r1 + .025) - Yp * .02; light(tube([g0 - q_ * r1 * h * .95, g0 + q_ * r1 * h * .95], .032, 8, 1))
        glow_line([C + d * (r2 + .12) - Yp * .20, C + d * (r2 + L * .75) - Yp * .38], .020)
    Rg = lambda r, w, y, m: m(tube([C + (Xp * math.sin(q) + Zp * math.cos(q)) * r - Yp * y for q in np.linspace(-2.6, 2.6, 60)], w, 10, 1))
    Rg(.46, .060, .10, lambda g: hot(g)); Rg(.55, .040, .10, lambda g: brass(fresh(g))); black(fresh(lathe([(0, -.05), (1.0, -.03), (1.0, .05), (0, .08)], 48).aim(C + Yp * .14, Yp)))
    # the head: a closed helm with one line of light
    H = A(0, -1.42, 2.02)
    ringh = lambda w, h, y, z: [H + A(w * a, y, z + h * b) for a, b in ((0, 1), (.55, .86), (.95, .30), (1, -.10), (.70, -.28), (0, -.30), (-.70, -.28), (-1, -.10), (-.95, .30), (-.55, .86))]
    black(fresh(ball(.36, 22, 14)).scale(1, 1.2, .95).move(*(H + A(0, .15, 0))))
    shell(rings([ringh(.38, .42, .34, .08), ringh(.50, .46, .06, .08), ringh(.42, .38, -.24, .04), ringh(.29, .23, -.42, .0), ringh(.26, .21, -.70, -.03), ringh(.19, .15, -.86, -.05)], 28))
    shell(rings([[H + A(w * a, y, z + h * b) for a, b in ((0, 0), (.8, .1), (1, .3), (.7, -.7), (0, -1), (-.7, -.7), (-1, .3), (-.8, .1))] for w, h, y, z in ((.34, .20, .10, -.24), (.29, .17, -.30, -.40), (.21, .13, -.62, -.52), (.12, .08, -.76, -.55))], 28))
    hot(fresh(ball(.17, 18, 12)).scale(1, 1.6, .8).move(*(H + A(0, -.24, -.18))))
    def face(k):
        for y, z, L, w in ((-.80, -.06, .24, .045), (-.62, -.07, .13, .032), (-.48, -.06, .11, .030)): brass(fresh(tube([H + A(k * w * 3.6, y, z), H + A(k * w * 3.5, y - .02, z - L * .6), H + A(k * w * 3.2, y + .02, z - L)], [w, w * .7, .003], 10, 3)))
        brass(fresh(tube([H + A(k * .13, -.68, -.50), H + A(k * .13, -.72, -.38), H + A(k * .12, -.68, -.29)], [.036, .026, .003], 10, 3)))
        black(fresh(tube([H + A(k * .47, .06, .25), H + A(k * .445, -.10, .21), H + A(k * .40, -.24, .16), H + A(k * .27, -.44, .06)], [.02, .085, .095, .01], 12, 5)))
        hot(fresh(tube([H + A(k * .53, -.04, .21), H + A(k * .485, -.22, .165), H + A(k * .36, -.41, .09)], [.010, .040, .008], 10, 4)))
        g = limb([(0, 0), (.30, .28), (.72, .42), (1.12, .30)], [.10, .11, .08, .004], .05, KEEN); g.v = np.stack([k * (.24 + g.v[:, 1] + g.v[:, 0] * .30), H[1] - .02 + g.v[:, 0] * .95, H[2] + .36 + g.v[:, 2] * .9], 1); shell(outward(g))
    both(face)
    brass(fresh(tube([H + A(0, .06, .55), H + A(0, -.24, .43), H + A(0, -.44, .24), H + A(0, -.84, .12)], [.03, .045, .035, .02], 10, 5)))
    return dict(yaw=44, pitch=3, zoom=1.15)


def real_light():
    """The amber parts are light and nothing else: the camera sees their own colour, the wood around them is lit by them."""
    import battle
    import bpy
    old = battle.lit

    def lit(m):
        if not m.name.startswith('glow:'): return old(m)
        m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
        o, e, p, k = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeLightPath'), N('ShaderNodeMapRange')
        w, x = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB'); w.inputs[0].default_value = .5      # pale in the middle, deep amber at its edge
        c = tuple(rgb(m.name[5:])[:3]); x.color_ramp.elements[0].color, x.color_ramp.elements[1].color = tuple(rgb('#fff0b0' if m.name == AMBER else '#fffbe6')[:3]) + (1,), (c[0] * .95, c[1] * .55, c[2] * .4, 1)
        x.color_ramp.elements[1].position = .85; x.color_ramp.elements.new(.42).color = c + (1,)
        nt.links.new(w.outputs['Facing'], x.inputs[0]); nt.links.new(x.outputs[0], e.inputs[0])
        k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = 4, 1.0
        nt.links.new(p.outputs['Is Camera Ray'], k.inputs[0]); nt.links.new(k.outputs[0], e.inputs[1]); nt.links.new(e.outputs[0], o.inputs[0])
    battle.lit = lit


def entrance():
    """Three steps on one dark ground; it grows from step to step (heights set by eye, not to one scale)."""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    W, H = 1600, 640; y, x = np.mgrid[0:H, 0:W].astype(float); G = 560
    base = np.zeros((H, W, 3)); base[:] = (13, 12, 20)
    base += np.clip(1 - np.abs(y - G) / 420, 0, 1)[..., None] ** 2 * A(16, 14, 24)
    base += (np.clip((y - G) / 80, 0, 1) * 9)[..., None]
    for cx, r, k in ((235, 130, .16), (720, 260, .52), (1275, 330, .34)):        # the light grows from step to step
        base += (np.exp(-((x - cx) / r) ** 2 - ((y - 300) / (r * .9)) ** 2) * k)[..., None] * A(110, 84, 48)
        base += (np.exp(-((x - cx) / (r * .8)) ** 2 - ((y - G - 8) / 22) ** 2) * k)[..., None] * A(190, 145, 70)
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    for name, cx, tall, foot in (('closed', 235, 440, G + 14), ('opening', 715, 500, G + 14), ('ace', 1275, 606, G + 44)):
        p = Image.open(os.path.join(ROOT_, 'build', 'new', 'sealed_' + name, 'sealed_' + name + '_art.png')).convert('RGBA'); p = p.crop(p.getbbox()); k = tall / p.height; p = p.resize((round(p.width * k), tall), Image.LANCZOS)
        at = (cx - p.width // 2, foot - tall)
        a = np.asarray(p).astype(float); hot_ = np.clip((a[..., 0] - 235) / 20, 0, 1) * np.clip((a[..., 0] - a[..., 2] - 50) / 60, 0, 1) * a[..., 3] / 255      # what shines, shines on
        layer = Image.new('L', (W, H)); layer.paste(Image.fromarray((hot_ * 255).astype(np.uint8)), at)
        im.alpha_composite(p, (max(0, at[0]), max(0, at[1])), (max(0, -at[0]), max(0, -at[1])))
        g = np.asarray(im.convert('RGB')).astype(float)
        for s, q in ((5, .55), (22, .9), (60, 1.1)): g = 255 - (255 - g) * (1 - np.clip(np.asarray(layer.filter(ImageFilter.GaussianBlur(s))).astype(float)[..., None] / 255 * q * A(1, .78, .38), 0, 1))
        im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    im.convert('RGB').save(os.path.join(HERE, 'sealed_entrance.webp'), quality=90, method=6)


if __name__ == '__main__':
    if which == 'entrance': entrance(); sys.exit()
    card = {'small': small, 'medium': medium, 'ace': ace, 'closed': closed, 'opening': opening}[which]()
    for g in PARTS: M.add(g, 'root')
    M.clip('idle', 2, {0: {}, 2: {}}, loop=True)
    out = os.path.join(ROOT_, 'build', 'new', M.slug)
    real_light()
    M.finish(card=dict(clip='idle', frame=0, size=1500, **card), out=out)
    from PIL import Image
    im = Image.open(os.path.join(out, M.slug + '_art.png')).convert('RGBA'); print('at the edges', im.getbbox(), im.size)
    im = im.crop(im.getbbox()); im.thumbnail((900, 900), Image.LANCZOS)
    im.save(os.path.join(HERE if which in ('small', 'medium', 'ace') else out, M.slug + '.webp'), quality=90, method=6); print(M.slug, im.size)
