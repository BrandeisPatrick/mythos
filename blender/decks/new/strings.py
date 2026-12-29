"""Stills for a possible new deck, STRINGS: a dark orchestra, instruments that are weapons already. No people, nothing for the game here.
  /opt/blender-venv/bin/python blender/decks/new/strings.py small|medium|ace [--texture=1024]     -> blender/decks/new/strings_<name>.webp
The family: violin varnish, nearly black; amber light in strings, f-holes and mouths; every end rolls up into a scroll; thin old gold."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from forge import *
import numpy as np

ROOT_ = os.path.join(HERE, '..', '..', '..')
A = lambda *q: np.array(q, float)
AMBER, HOT = 'glow:#ff8c12', 'glow:#ffc64a'
which = next(a for a in sys.argv[1:] if not a.startswith('-'))
TILT = [0., 0., 0.]
M = Monster('strings_' + which, 'Strings', deck='Clockwork', role='medium', attribute='DARK', type='Machine', level=4, atk=1500, defense=1500, accent='#ff9a40', range='melee', reach=3, lore='')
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


def varnish(t):
    """Old violin varnish: nearly black, red brown where it looks at the light, a trace of flamed maple."""
    v = t.noise(.10, 4, 2, None, (1, 1, 6)); s = t.noise(.05, 9, 2, None, (7, 1, 1))
    n = t.n[:, 2] * .55 - t.n[:, 1] * .45 + v * .18 + s * .10
    t.paint(t.ramp(n, [(-.9, '#070305'), (-.1, '#130506'), (.45, '#2a0a06'), (.95, '#54190a'), (1.3, '#9a4416')]))


def ebony(t):
    n = t.n[:, 2] * .7 - t.n[:, 1] * .3 + t.noise(.06, 2, 2, None, (6, 1, 1)) * .1
    t.paint(t.ramp(n, [(-.8, '#070405'), (.2, '#150d0e'), (.8, '#2e1e1c'), (1.2, '#604438')]))


def gold(t):
    n = t.n[:, 2] * .7 - t.n[:, 1] * .3
    t.paint(t.ramp(n, [(-.9, '#4a2810'), (0, '#a87028'), (.6, '#d9a24a'), (1.1, '#ffe0a0')]))


def bone(t):
    n = t.n[:, 2] * .7 - t.n[:, 1] * .4
    t.paint(t.ramp(n, [(-.8, '#6a5444'), (.0, '#c9b594'), (.7, '#f4ead2')]))


wood = lambda g: add(g.use('metal').surface('smooth').brush(varnish))
black = lambda g: add(g.use('metal').surface('smooth').brush(ebony))
brass = lambda g: add(g.use('metal').surface('smooth').brush(gold))
ivory = lambda g: add(g.use('bone').surface('smooth').brush(bone))
light = lambda g: add(g.use(AMBER).surface('smooth').paint('#ff7206'))
hot = lambda g: add(g.use(HOT).surface('smooth').paint('#ffa21e'))
wire = lambda a, b, r=.012: light(tube([a, b], r, 8, 1))


def eff(at, X, Y, s, lift, flip=1, r=.030):
    """An f-hole of light. at: its middle; X, Y: right and up on the wood; lift(x, y): how far the wood stands out there."""
    q = [(.34, .74), (.38, .88), (.27, 1.0), (.10, .96), (.0, .76), (.02, .40), (.0, .0), (-.02, -.40), (.0, -.76), (-.10, -.96), (-.27, -1.0), (-.38, -.88), (-.34, -.74)]
    N = np.cross(X, Y); P = lambda x, y: at + X * x * flip * s + Y * y * s + N * lift(x * flip * s, y * s)
    light(tube([P(*k) for k in q], [r * k for k in (.5, .55, .6, .7, .9, 1.2, 1.4, 1.2, .9, .7, .6, .55, .5)], 10, 4))
    for x, y in ((q[0]), (q[-1])): light(ball(r * 1.7, 14, 10).move(*P(x, y)))
    light(tube([P(-.15, .04), P(.15, -.04)], r * .5, 8, 1))


# ---------------------------------------------------------------- small: the violin that is a crossbow, aimed over its own scroll
def small():
    # the body: z of the drawing runs along the instrument (0 the tail, 2 the neck); built lying down, belly up, aiming at -y
    Y0 = 1.35                                                                  # the tail lies about here, the scroll towards -y
    Z = np.array([0, .015, .06, .16, .32, .50, .64, .74, .80, .815, .86, .95, 1.06, 1.18, 1.27, 1.32, 1.335, 1.40, 1.52, 1.68, 1.82, 1.92, 1.98, 2.0])
    W = np.array([.05, .22, .42, .60, .72, .74, .69, .66, .70, .72, .56, .47, .44, .46, .52, .60, .62, .55, .57, .56, .46, .32, .16, .05])
    zz, ww = [], []
    for a, b in ((0, 10), (9, 17), (16, 24)):                                  # three clean curves that meet in the four corners
        q = spline([(Z[i], 0, W[i]) for i in range(a, b)], 8); zz += list(q[:-1, 0]); ww += list(q[:-1, 2])
    zz, ww = np.array(zz + [2.0]), np.array(ww + [.05]); z = np.unique(np.concatenate([np.linspace(0, 2, 120), [.815, 1.335]])); o = np.argsort(zz); w = 1.36 * np.interp(z, zz[o], ww[o]); L = 1.0
    G = 1.30; yy = lambda q: Y0 - 1.0 - (q - 1.0) * (G if q < 1 else 1.0)      # the lower half is longer
    core = np.clip(np.minimum(z, 2 - z) / .5, 0, 1); arch = .20 * np.sin(core * math.pi / 2) ** 1.2
    S = np.concatenate([[-1, -.97, -.90], np.linspace(-.8, .8, 17), [.90, .97, 1]])
    dome = lambda s: np.where(np.abs(s) > .9, .02, .02 + (1 - (np.abs(s) / .9) ** 2) ** 1.3 * 1.)
    R = []
    for i in range(len(z)):
        top = [(s * w[i], yy(z[i]), .15 + arch[i] * float(dome(np.array(s)))) for s in S]
        low = [(s * w[i] * .985, yy(z[i]), -.15 - .6 * arch[i] * float(dome(np.array(s)))) for s in S[::-1]]
        side = [(w[i] * .93, yy(z[i]), .10), (w[i] * .93, yy(z[i]), -.10)]
        R.append(top + side + low + [(-a, b, c) for a, b, c in side[::-1]])
    wood(rings(R, 50))
    for k in (1, -1):                                                          # purfling: a gold thread just inside the edge
        brass(fresh(tube([(k * max(w[i] - .045, .01), yy(z[i]), .165 + arch[i] * float(dome(np.array(min(1, (w[i] - .045) / w[i]))))) for i in range(3, len(z) - 3)], .010, 6, 1)))
    skin = lambda x, q: .15 + np.interp(q, z, arch) * float(dome(np.array(min(1, abs(x) / float(np.interp(q, z, w))))))
    for k in (1, -1):
        eff(A(k * .43, yy(.98), 0), A(1, 0, 0), A(0, 1, 0), .36, lambda x, y, k=k: skin(k * .43 + x, .98 - y / (G if y > 0 else 1)) + .012, k, .026)
    # tail piece, bridge (here the string is held), finger board, neck, scroll
    black(fresh(tube([(0, yy(0) + .03, .20), (0, yy(0) - .12, .36), (0, Y0 - .50, .43)], [(.05, .03), (.09, .035), (.13, .03)], 14, 4)))
    ivory(fresh(extrude([(-.24, 0), (-.20, .16), (-.10, .24), (0, .26), (.10, .24), (.20, .16), (.24, 0), (.13, 0), (.08, .08), (-.08, .08), (-.13, 0)], .05, .008)).move(0, Y0 - 1.0, .31))
    black(fresh(tube([(0, Y0 - 1.25, .46), (0, -1.95, .40)], [(.13, .035), (.085, .03)], 14, 3)))
    wood(fresh(tube([(0, Y0 - 1.88, .10), (0, Y0 - 2.1, .24), (0, -1.6, .28), (0, -2.0, .26)], [(.16, .20), (.09, .10), (.085, .08), (.11, .13)], 16, 5)))
    s = limb([(0, .26), (.28, .24)] + roll((.42, .10), .22, 110, -1, 1.7, end=.12), [.13, .13, .12] + [.115 - .09 * q for q in np.linspace(0, 1, 21)], [.12] * 8 + [.15] * 8 + [.19] * 7)
    s.v = np.stack([s.v[:, 1], -1.98 - s.v[:, 0], s.v[:, 2]], 1); wood(outward(s))
    for y, k in ((-1.98, 1), (-2.06, -1), (-2.16, 1), (-2.24, -1)): black(fresh(tube([(0, y, .24), (k * .24, y, .25), (k * .28, y, .25), (k * .40, y, .26)], [(.025, .025), (.022, .022), (.05, .02), (.06, .018)], 10, 2)))
    # the bow of the crossbow: two great limbs, far too wide, their ends rolled up
    for k in (1, -1):
        g = limb([(0, .0), (.55, .06), (1.15, -.10), (1.72, -.52), (2.10, -.86)] + [(2.10 + .23 + .23 * math.cos(q) * (1 - i * .035), -.80 + .23 * math.sin(q) * (1 - i * .035)) for i, q in enumerate(np.linspace(math.radians(200), math.radians(560), 16))], [.17, .165, .15, .12, .085] + [.07 - .003 * i for i in range(16)], [.10, .10, .085, .07, .06] + [.055] * 16, KEEN)
        g.v = np.stack([k * g.v[:, 0], -1.72 - g.v[:, 2], .12 + g.v[:, 1]], 1); wood(outward(g))
        brass(fresh(tube([(k * x, -1.72 - y, .225 - .02 * x) for x, y in ((.2, .05), (.55, .07), (1.15, -.09), (1.72, -.51))], [.016, .016, .013, .006], 6, 6)))
        for x in (-.05, .0, .05): wire((k * 2.08, -.86 + x, .13), (k * .035, Y0 - .92 + x, .60), .011)
    brass(fresh(tube([(-.16, -1.72, .13), (.16, -1.72, .13)], [(.20, .15), (.20, .15)], 16, 1)))
    for x in (-.055, .055): wire((x, Y0 - .55, .42), (x, Y0 - 1.0, .575), .008); wire((x, Y0 - 1.0, .575), (x * .6, -1.95, .455), .008)
    # the bolt
    black(fresh(tube([(0, Y0 - .92, .60), (0, -2.60, .53)], [.030, .022], 12, 1)))
    hot(fresh(lathe([(0, 0), (.055, .03), (.11, .16), (.05, .20), (.0, .72)], 4, 1, 20).scale(1, .55, 1).rot(90).move(0, -2.62, .53)))
    for a in (0, 120, 240): light(fresh(extrude([(.0, .0), (.13, .10), (.13, .34), (.0, .46)], .012, .002)).rot(90).rot(0, a).move(0, -1.02, .575))
    return dict(yaw=-28, pitch=6, zoom=1.15), [(90, 0, 0), (0, 131, 0)]


# ---------------------------------------------------------------- medium: the harp as a giant bow, drawn
def medium():
    h = 2.15
    pil = [(-2.05, 4.95), (-1.72, 4.62), (-1.25, 4.25), (-.92, 3.75), (-.98, 3.0), (-1.18, 2.15), (-1.08, 1.35), (-.80, .70), (-.95, .22), (-1.35, -.12), (-1.85, -.30)]
    wood(limb(pil, [.01, .09, .16, .21, .22, .20, .22, .24, .19, .11, .01], [.02, .07, .12, .16, .17, .16, .17, .18, .14, .08, .02], [(-a, b) for a, b in KEEN], 8))
    brass(fresh(tube([(x + .02, -.165 + .03 * abs(z - 2.2) / 2, z) for x, z in spline([(q[0], q[1], 0) for q in pil[3:8]], 6)[:, :2]], .014, 6, 1)))
    neck = [(-.95, 3.72), (-.45, 3.62), (.10, 3.28), (.62, 3.18), (1.12, 3.42), (1.55, 3.70), (1.95, 3.70)]
    r = roll((1.98, 3.42), .28, 88, -1, 1.6)
    wood(limb(neck[:-1] + r, [.22, .20, .17, .16, .16, .15] + [.13 - .10 * q for q in np.linspace(0, 1, 22)], [.13] * 12 + [.17] * 16, SOFT, 6))
    box = [(-.86, .48), (-.10, .72), (.75, 1.38), (1.32, 2.28), (1.62, 3.10), (1.70, 3.62)]
    g = wood(limb(box, [.30, .36, .33, .26, .18, .11], [.34, .42, .37, .28, .19, .12], SOFT, 10))
    P = spline([(x, 0, z) for x, z in box], 10)
    # the belly line of the box, where the strings are held, and the holes of light in its side
    B = spline([(x, 0, z) for x, z in box], 24); d = np.gradient(B, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.stack([-d[:, 2], 0 * d[:, 0], d[:, 0]], 1)
    u = np.linspace(0, 1, len(B)); bw = np.interp(u, np.linspace(0, 1, 6), [.30, .36, .33, .26, .18, .11]); F = B + N * bw[:, None]
    brass(fresh(tube(F[8:-14], .022, 8, 1)))
    for q, s in ((.33, .30), (.58, .24)):
        i = int(q * (len(B) - 1)); T = np.interp(u[i], np.linspace(0, 1, 6), [.34, .42, .37, .28, .19, .12]); eff(B[i] - N[i] * .02, N[i] * -1, d[i], s * 1.15, lambda x, y, T=T, w=bw[i]: T * (1 - min(.9, abs(x) / w) ** 2.6) ** .4 + .014, 1, .028)
    Nk = spline([(x, 0, z) for x, z in neck], 24)
    nock = A(.62, 0, h)
    for i, x in enumerate(np.linspace(-.62, 1.32, 13)):
        a = Nk[np.argmin(abs(Nk[:, 0] - x))] - A(0, 0, .10); k = np.argmin(abs(F[:, 0] - x)); b = F[k]
        y = -.02
        brass(fresh(lathe([(0, 0), (.035, .01), (.03, .10), (.05, .12), (.0, .14)], 10)).rot(90).move(a[0], -.10, a[2] + .10))
        if x < .55 and b[2] < h - .2:
            wire(a + A(0, y, 0), nock + A(0, y, .012 * (6 - i)), .017 - .0005 * i); wire(nock + A(0, y, -.012 * (6 - i)), b + A(0, y, 0), .017 - .0005 * i)
        else: wire(a + A(0, y, 0), b + A(0, y, 0), .012)
    # the arrow: a lance as long as the harp is high
    black(fresh(tube([(.70, -.02, h), (-1.0, -.02, h), (-2.74, -.02, h)], [.045, .055, .05], 12, 2)))
    hot(fresh(lathe([(0, 0), (.09, .02), (.20, .22), (.07, .30), (.045, .55), (0, 1.15)], 4, 1, 20).scale(1, .5, 1).rot(0, -90)).move(-2.75, -.02, h))
    brass(fresh(lathe([(.05, 0), (.10, .02), (.10, .12), (.05, .14)], 16)).rot(0, -90).move(-2.62, -.02, h))
    for a in (30, 150, 270): light(fresh(extrude([(.0, .0), (.22, .10), (.22, .42), (.0, .60)], .014, .002)).rot(0, 0, a).rot(0, -90).move(.52, -.02, h))
    brass(fresh(ring(.115, .035, 24)).rot(0, 0, 90).move(-1.18 - .18, -.02, h))
    return dict(yaw=-24, pitch=4, zoom=1.12), [(0, 7, 0)]


# ---------------------------------------------------------------- ace: the organ, a wave of pipes that bend forward and are cannons
def ace():
    C = A(0, 3.1, 0)                                                           # everything stands on arcs around a point behind it... the player's side looks at -y
    def arc_(q, r, z): return A(C[0] + r * math.sin(q), C[1] - r * math.cos(q), z)
    prof = [(2.35, .0), (3.70, .0), (3.74, .10), (3.62, .20), (3.40, .30), (3.34, .86), (3.40, .96), (3.98, 1.06), (4.02, 1.18), (3.95, 1.24), (3.36, 1.26), (3.30, 1.62), (3.42, 1.72), (3.46, 1.84), (3.36, 1.92), (2.45, 1.92)]
    Q = np.linspace(math.radians(-44), math.radians(44), 60)
    wood(rings([[arc_(q, r, z) for r, z in prof] for q in Q], 35))
    for r, z in ((3.74, .11), (4.03, 1.12), (3.47, 1.80)): brass(fresh(tube([arc_(q, r, z) for q in Q], .026, 8, 1)))
    # keys, in one bend
    n = 44
    for i in range(n):
        q = math.radians(-38 + 76 * (i + .5) / n)
        g = block((.092, .50, .05), 1, .008); ivory(fresh(g).rot(0, 0, math.degrees(q)).move(*arc_(q, 3.68, 1.275)))
        if i % 7 not in (2, 6):
            q = math.radians(-38 + 76 * (i + 1) / n); black(fresh(block((.05, .30, .07), 1, .008)).rot(0, 0, math.degrees(q)).move(*arc_(q, 3.58, 1.33)))
    for k in (1, -1):                                                          # f-holes in the case, and the scrolls at its ends
        for dq in (13,):
            q = math.radians(k * dq); eff(arc_(q, 3.365, .58), A(math.cos(q), math.sin(q), 0), A(0, 0, 1), .26, lambda x, y: .012, -k, .024)
        q = math.radians(k * 45.5); X = A(math.cos(q), math.sin(q), 0); D = A(math.sin(q), -math.cos(q), 0)
        g = limb([(-.1, .05), (.15, .5), (.28, 1.1), (.42, 1.75)] + roll((.80, 2.0), .40, 200, -1, 1.7, end=.1), [.16, .20, .22, .20] + [.17 - .13 * w for w in np.linspace(0, 1, 22)], [.16] * 8 + [.19] * 10 + [.26] * 8)
        g.v = np.array([arc_(q, 3.1, 0) + D * v[0] + X * k * (v[1]) + A(0, 0, v[2]) for v in g.v]); wood(outward(g))
    # the pipes: one long crescendo, every mouth looks at us
    def pipe(q, r0, h, r, lean):
        d = A(math.sin(q), -math.cos(q), 0); b = arc_(q, r0, 1.85); s = A(math.sin(lean), 0, 0)
        up = lambda z, f: b + s * (z - 1.85) + d * f + A(0, 0, z - 1.85)
        k = min(1., r / .24) * .95 + .1
        path = [up(1.85, 0), up(2.15, 0), up(2.2 + (h - 2.2) * .5, -.05), up(h - .75 * k, -.04), up(h - .28 * k, .10), up(h - .04 * k, .42 * k), up(h, .95 * k)]
        g = tube(path, [r * .35, r * .98, r, r, r, r, r * 1.02], 24, 7, cap='flat'); black(fresh(g))
        e, f = A(*path[-1]), A(*path[-1]) - A(*path[-2]); f /= np.linalg.norm(f)
        w = lathe([(r * .74, -.02), (r * .80, .16), (r * .98, .21), (r * 1.26, .20), (r * 1.30, .12), (r * 1.10, .0), (r * 1.02, -.08)], 32, 1).aim(e, f); brass(fresh(w))
        light(fresh(lathe([(0, .055), (r * .80, .05)], 28).aim(e, f))); hot(fresh(ball(r * .42, 18, 10).move(*(e + f * .06))))
        m = up(2.42, 0) + d * r * .93; X = A(math.cos(q), math.sin(q), 0)       # the lip near the foot
        light(fresh(tube([m - X * r * .55, m + d * .03, m + X * r * .55], [.02, .045, .02], 8, 4)))
        for z in (.66,): c = path[1] * (1 - z) + path[3] * z; brass(fresh(ring(r * 1.03, .020, 28)).move(*c))
    big = [5.1, 5.75, 5.95, 5.65, 5.15, 4.6, 4.1, 3.65, 3.3]
    for i, h in enumerate(big): x = i / 8; pipe(math.radians(-37 + 74 * x), 2.72, h + .25, .285 - .115 * x, math.radians(-13 + 24 * x))
    low = [3.9, 4.15, 4.1, 3.8, 3.5, 3.2, 2.95, 2.75]
    for i, h in enumerate(low): x = i / 7; pipe(math.radians(-32 + 65 * x), 3.14, h + .1, .185 - .06 * x, math.radians(-10 + 19 * x))
    for g in PARTS:                                                            # the case stands on a slim swept foot, not on a box
        z = np.clip(g.v[:, 2] / 1.0, 0, 1); k = np.where(z < .16, .50, .50 + .50 * np.clip((z - .16) / .84, 0, 1) ** 1.7)
        g.v[:, 0] *= k; g.v[:, 1] = -.05 + (g.v[:, 1] + .05) * (.55 + .45 * k)
    return dict(yaw=-24, pitch=5, zoom=1.12), []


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
        c = tuple(rgb(m.name[5:])[:3]); x.color_ramp.elements[0].color, x.color_ramp.elements[1].color = tuple(rgb('#ffe48c' if m.name == AMBER else '#fff2c0')[:3]) + (1,), (c[0] * .95, c[1] * .55, c[2] * .4, 1)
        x.color_ramp.elements[1].position = .85; x.color_ramp.elements.new(.42).color = c + (1,)
        nt.links.new(w.outputs['Facing'], x.inputs[0]); nt.links.new(x.outputs[0], e.inputs[0])
        k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = 5, 1.0
        nt.links.new(p.outputs['Is Camera Ray'], k.inputs[0]); nt.links.new(k.outputs[0], e.inputs[1]); nt.links.new(e.outputs[0], o.inputs[0])
    battle.lit = lit


card, turn = {'small': small, 'medium': medium, 'ace': ace}[which]()
for g in PARTS:
    for q in turn: g.rot(*q)
    M.add(g, 'root')
M.clip('idle', 2, {0: {}, 2: {}}, loop=True)
if __name__ == '__main__':
    out = os.path.join(ROOT_, 'build', 'new', which)
    real_light()
    M.finish(card=dict(clip='idle', frame=0, size=1500, **card), out=out)
    from PIL import Image
    im = Image.open(os.path.join(out, M.slug + '_art.png')).convert('RGBA'); print('at the edges', im.getbbox(), im.size)
    im = im.crop(im.getbbox()); im.thumbnail((900, 900), Image.LANCZOS)
    im.save(os.path.join(HERE, M.slug + '.webp'), quality=90, method=6); print(M.slug, im.size)
