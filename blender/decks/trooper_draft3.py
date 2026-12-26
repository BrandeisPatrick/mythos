"""Drafts of the deck Trooper, two for each of pavisard, ordnar and vexillor: only shape, colour and light, one still each, no moves.
      /opt/blender-venv/bin/python blender/decks/trooper_draft3.py pavisard_a --texture=1024 --out=build/draft3      -> build/draft3/pavisard_a_art.png"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper_machines import *

NAME = next(a for a in sys.argv[1:] if not a.startswith('--'))


def start(num, tall, **kw):
    m = Machine(NAME, NAME, num, tall=tall, role='medium', level=5, atk=1, defense=1, range='ranged', **kw); m.hull(1.); return m


def still(m, pose=None, **card):
    if pose: m.stance(pose)
    K = {}; T(K, 'hull', {0: (0, 0, 0), 10: (0, 0, 0)}); m.move('idle', 10, K, loop=True, step=5, roll=False)
    m.make(dict(clip='idle', frame=0, **card))


def sheet(P, nu, nv, th=.08, su=1., sv=1.):
    """A thick bent plate: P(u, v) -> point, u from -1 to 1, v from 0 to 1. Painted as t.x = u su, t.z = v sv, front t.y > 0."""
    U, V_ = np.linspace(-1, 1, nu), np.linspace(0, 1, nv); G = np.array([[P(u, v) for v in V_] for u in U], float)
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    H = np.array([[th(u, v) if callable(th) else th for v in V_] for u in U])[..., None] / 2
    V = np.concatenate([(G + n * H).reshape(-1, 3), (G - n * H).reshape(-1, 3)]); I = lambda s, i, j: s * nu * nv + i * nv + j; F = []
    for i in range(nu - 1):
        for j in range(nv - 1): F += [(I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)), (I(1, i, j), I(1, i, j + 1), I(1, i + 1, j + 1), I(1, i + 1, j))]
        F += [(I(0, i, 0), I(1, i, 0), I(1, i + 1, 0), I(0, i + 1, 0)), (I(0, i, nv - 1), I(0, i + 1, nv - 1), I(1, i + 1, nv - 1), I(1, i, nv - 1))]
    for j in range(nv - 1): F += [(I(0, 0, j), I(0, 0, j + 1), I(1, 0, j + 1), I(1, 0, j)), (I(0, nu - 1, j), I(1, nu - 1, j), I(1, nu - 1, j + 1), I(0, nu - 1, j + 1))]
    g = Geo(V, F, sharp=40); a, b = np.meshgrid(U * su, V_ * sv, indexing='ij'); q = np.stack([a.ravel(), 0 * a.ravel(), b.ravel()], 1); g.p0 = np.concatenate([q + [0, .2, 0], q - [0, .2, 0]]); return g


def lies(g, y=0, z=0, x=0):
    """Something turned about Z is laid down: its top looks forward (-Y)."""
    return g.rot(x=90).move(x, y, z)


ease = lambda v, *p: float(np.interp(v, [q[0] for q in p], [q[1] for q in p]))
sm = lambda P: (lambda v, f=pchip: float(f([q[0] for q in P], [q[1] for q in P], np.array([v]))[0]))
dark = lambda t: metal(t, GREY, 0.)
face = lambda t, size, at=(0, 0): Stencil(t, (at[0], 0, at[1]), (1, 0, 0), (0, 0, 1), size, 'p', 9)


def pavisard_a():
    """Three shields round a burning core: tall blades of armour, open just enough to see the fire."""
    m = start('27', 3.4); W = sm([(0, .03), (.12, .24), (.40, .66), (.68, .86), (.84, .66), (1, .03)]); R = sm([(0, .55), (.25, 1.24), (.55, 1.50), (.8, 1.50), (1, 1.30)])

    def P(u, v):
        a = W(v) * u / 1.30; r = R(v) + .15 * (1 - abs(u)) - .02; return r * sin(a), -r * cos(a), .05 + 4.1 * v

    def paint(t):
        v, F = t.z / 4.1, t.y > 0; w = np.interp(v, np.linspace(0, 1, 40), [W(q) for q in np.linspace(0, 1, 40)]); e = w - np.abs(t.x)
        metal(t, (GRN_D, GRN, GRN_L), .1); iv = t.band(v, .665, .27) * F; t.paint(t.ramp(v, [(.5, IVO_D), (.8, IVO)]), iv)
        for k in (.53, .80, .30): cut(t, t.band(v, k, .006) * F)
        cut(t, t.band(e, .13, .016) * F); t.paint(GUN, (e < .11) * 1. * F); t.paint('#b9c2c2', (e < .045) * 1.)
        N = lambda z, k: Stencil(t, (0, 0, z), (1, 0, 0), (0, 0, 1), k, 'p', 9); t.paint(GRN_D, N(.665 * 4.1, .62).text('27') * iv); t.paint(IVO, N(.40 * 4.1, .40).sign() * F)
        t.paint('#e0a020', t.band(v, .475, .012) * F * (e > .13)); t.paint(GUN, 1. * (1 - F)); t.paint('#ffb43a', (1 - F) * (t.band(e, .20, .03)))
    for i, a in enumerate((59, -70, 175)):
        g = sheet(P, 25, 29, lambda u, v: .03 + .15 * (1 - abs(u) ** 3) * min(1, 5 * v, 5 * (1 - v)), 1, 4.1); q = g.p0; q[:, 0] *= np.interp(q[:, 2] / 4.1, np.linspace(0, 1, 40), [W(k) for k in np.linspace(0, 1, 40)]); g = g.rot(z=a); m.add(turned(g).use('stone').brush(paint), 'hull')
    C = A(0, 0, 2.30)
    m.lit(lathe([(0, 1.10), (.12, 1.32), (.62, 2.16), (.68, 2.36), (.60, 2.56), (.12, 3.3), (0, 3.5)], 8, 1, 20), 'hull', '#fff3c8', '#f08a14', lambda t: np.clip(np.abs(t.wz - 2.36) / .8, 0, 1))
    m.add(lathe([(0, .05), (.05, .35), (.20, 1.05), (.26, 1.28), (.16, 1.52), (0, 1.60)], 24, 1, 35).use('metal').brush(lambda t: (dark(t), t.paint('#e0a020', t.band(t.wz, 1.20, .05)))), 'hull')
    m.add(lathe([(0, 2.96), (.14, 3.00), (.26, 3.14), (.18, 3.36), (.05, 4.0), (0, 4.4)], 24, 1, 35).use('metal').brush(lambda t: (dark(t), t.paint('#e0a020', t.band(t.wz, 3.16, .05)))), 'hull')
    for r, al in ((.80, .20), (1.02, .10)): g = ball((r, r, r * 1.35), 24, 16).move(*C).paint('#ff9a2a').use('fx'); g.col[:, 3] = al; m.add(g, 'hull', fx=True)
    still(m, yaw=26, pitch=-3, zoom=1.05)


def pavisard_b():
    """A breaching tank whose whole front is a drill."""
    m = start('27', 2.6); m.tracks(1.02, .50, (-.95, 2.35), .92, links=38, n=4); ZC, YB, L, R = 1.36, -.75, 3.7, 1.36
    rr = lambda s: R * (1 - s) ** .92 * (1 + .10 * sin(pi * s)) + .012; M = 90; tw = lambda s: 2 * pi * 2.4 * s ** .9 / 3
    fs = [0, .10, .20, .32, .44, .56, .68, .80, .90, .97, .999]; J = [(k, f) for k in range(3) for f in fs]; dep = lambda f: .74 + .26 * f ** .7
    rows = [np.array([(rr(s) * dep(f) * cos(q), rr(s) * dep(f) * sin(q), s * L) for k, f in J for q in [2 * pi * (k + f) / 3 - tw(s)]]) for s in np.linspace(0, 1, M)]
    g = _stitch(rows, True, 34); n0 = M * len(J); q = np.zeros_like(g.v); q[:n0] = np.array([(3 * f, .5 * k, s * L) for s in np.linspace(0, 1, M) for k, f in J]); q[n0:, 2] = g.v[n0:, 2]; g.p0 = q

    def dp(t):
        s = np.clip(t.z / L, 0, 1); f = np.clip(t.x / 3, 0, 1)
        t.paint(t.ramp(f, [(0, '#1f2427'), (.35, '#3d464b'), (.8, '#77838a'), (1, '#dfe6e6')])); t.shade(.35, 1 - smoothstep(t.n[:, 2], -.9, .2), '#15181c')
        t.paint('#eef2f0', t.soft((f - .93) * .5)); t.paint(IVO, t.band(f, .60, .26) * t.soft(.42 - s) * t.soft(s - .06)); t.paint('#d8e0e0', t.soft(s - .93))
    m.add(lies(g, YB, ZC).use('metal').brush(dp), 'hull')
    for k in range(3):                                                     # the fire that sits in the grooves
        S = np.linspace(.03, .90, 70); an = [2 * pi * (k + .05) / 3 - tw(s) for s in S]
        m.add(lies(tube([(rr(s) * .80 * cos(a), rr(s) * .80 * sin(a), s * L) for s, a in zip(S, an)], [.055 * (1 - .75 * s) for s in S], 8, 1), YB, ZC).use('glow:' + AMB), 'hull').brush(lambda t: t.paint('#ffb63c'))
    m.add(lies(hoop([(1.18, -.30), (1.42, -.26), (1.50, -.10), (1.50, .10), (1.40, .20), (1.20, .22)], 60), YB, ZC).use('stone').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), .1), t.paint('#e0a020', t.band(t.z, 0, .16)), t.paint('#15181a', t.band(t.z, 0, .16) * t.stripes(np.arctan2(t.x, t.y) * 1.5 + t.z, .30, .5)))), 'hull')
    h = slab([(-.62, .95, .95, .34, 2.52), (-.20, 1.05, 1.02, .30, 2.46), (.9, 1.05, .92, .34, 2.02), (2.2, .85, .66, .48, 1.42), (2.9, .52, .40, .66, 1.08)], .42, .03, 1)
    def hp(t):
        D = above(t, (0, .86, 2.1)); t.paint(GRN_D, above(t, (0, .28, 2.3), .62).text('27') * t.soft(t.n[:, 2] - .3)); b = D.box(0, -.62, .74, .62, .05); f = b * t.stripes(t.wy, .11, .5); t.paint('#15181a', b); t.paint(GUN, f).raise_(.012, f)
        for q in (1, -1): t.paint(IVO, flank_(t, q, (q * 1., .55, 1.55), .46).sign())
    m.add(h.use('stone').brush(armour(lambda t: t.band(t.wy, .28, .72) * t.soft(t.n[:, 2] - .3), lambda t: [t.band(t.wy, k, .02) for k in (-.08, .64, 1.9)], hp, dirt=.8)), 'hull')
    for q in (1, -1): m.add(pipe([(q * .62, 1.75, 1.45), (q * .72, 2.0, 1.95), (q * .84, 2.45, 2.30)], [.12, .13, .14], 16, 5, cap='flat').use('metal').brush(lambda t: (t.paint(t.ramp(t.wz, [(1.5, '#3b4043'), (1.9, '#5c4a3a'), (2.3, '#1d1b1a')])), cut(t, t.stripes(t.z, .09, .25)))), 'hull')
    still(m, {'hull': dict(rot=(-13, 0, 0), loc=(0, 0, .25))}, yaw=40, pitch=-3, zoom=1.08)


def crescent(R0, R1, a0, a1, cy, cz, n=22):
    """Outline of a sickle that opens upwards, as (y, z)."""
    A_ = np.radians(np.linspace(a0, a1, n)); return [(cy + R1 * cos(a), cz + R1 * sin(a)) for a in A_] + [(cy + R1 * .985 * cos(a), cz + R1 * sin(a) + (R1 - R0) * max(0, -sin(a) - .12) ** .7) for a in A_[::-1]]


def ordnar_a():
    """One siege gun: a barrel twice as long as everything under it, lying in one great sickle."""
    m = start('40', 3.2); m.tracks(.98, .52, (-1.30, 1.75), .84, links=34, n=3)
    m.add(slab([(-1.55, .52, .42, .50, .74), (-1.10, .70, .72, .40, .98), (1.40, .70, .72, .40, .98), (2.05, .50, .42, .54, .80)], .10, .02, 1).use('stone').brush(armour(None, lambda t: [t.band(t.wy, k, .02) for k in (-.8, 1.0)], None, dirt=.7)), 'hull')
    GP = A(0, .55, 2.35); m.bone('gun', GP, GP + A(0, -.5, 0), 'hull')
    for q in (1, -1):
        ol = crescent(.86, 1.62, 186, 354, .35, 2.42)
        def sp(t, q=q):
            r = np.hypot(t.x - .35, t.z - 2.42); metal(t, (GRN_D, GRN, GRN_L), .1); cut(t, t.band(r, 1.52, .016)); t.paint(IVO, t.band(np.arctan2(t.z - 2.42, t.x - .35), -pi / 2, .62) * t.band(r, 1.32, .36))
            t.paint(GRN_D, Stencil(t, (.35, 0, 1.10), (q, 0, 0), (0, 0, 1), .36, 'p', 9).text('40')); worn(t, 1.62 - r, 3, 1.6)
        m.add(side_plate(ol, q * .74, .18, .02).use('stone').brush(sp), 'hull')
    pf = [(0, -1.55), (.34, -1.55), (.52, -1.42), (.60, -1.10), (.60, .55), (.52, .72), (.42, .80), (.42, 2.05), (.36, 2.15), (.33, 2.2), (.27, 5.1), (.27, 5.16), (.40, 5.22), (.42, 5.32), (.42, 6.05), (.38, 6.15), (.24, 6.15), (.21, 5.6), (0, 5.6)]

    def bp(t):
        z, a = t.z, np.arctan2(t.y, t.x); dark(t); G = t.soft(1. - z - .28) * t.soft(z + 1.12); metal_ = G; t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, GRN_D), (.5, GRN), (1, GRN_L)]), metal_)
        t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.6, IVO), (1, '#f6f1e2')]), np.clip(t.band(z, 1.42, .84) + t.band(z, 4.55, .42), 0, 1))
        for k in (-1.12, -.30, .72, 1.0, 1.84, 2.9, 3.7, 4.34, 4.76): cut(t, t.band(z, k, .018))
        for q in (1, -1): t.paint(GRN_D, flank(t, q, 1.42, 1.).text('40') if False else 0 * z)
        for z0 in (5.45, 5.65, 5.85): k = t.band(z, z0, .10) * t.soft(np.abs(np.cos(a)) - .55); t.paint('#ffb43a', k).raise_(-.02, k)
        t.paint('#e0a020', t.band(z, .60, .09)); t.paint('#15181a', t.band(z, .60, .09) * t.stripes(a * .6 + z, .16, .5)); t.paint('#ff9a24', (z > 5.5) * (np.hypot(t.x, t.y) < .285))
    m.add(lies(lathe([(1.22 * a, b) for a, b in pf], 40, 1, 32), GP[1], GP[2]).use('metal').brush(bp), 'gun')
    for q in (1, -1):
        m.add(pipe([(q * .34, GP[1] + .3, GP[2] + .68), (q * .34, GP[1] - 1.9, GP[2] + .54)], .11, 16, 1).use('metal').brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#7f8a8e'), (1, '#dfe6e4')])), t.paint(GRN, t.soft(.9 - t.z)))), 'gun')
        m.add(lathe([(0, 0), (.36, 0), (.40, .05), (.40, .16), (.30, .22), (0, .22)], 32, 1, 35).rot(y=90 * q).move(q * .80, GP[1], GP[2]).use('metal').brush(lambda t: (dark(t), t.paint('#ffb43a', t.band(np.hypot(t.x, t.y), .20, .05)))), 'hull')
        m.add(sheet(lambda u, v, q=q: (q * (.55 + .55 * v), 1.5 + 2.1 * v, .95 + .5 * sin(pi * v) - 1.0 * v ** 2.2 + .16 * u * (1 - .4 * v)), 7, 18, .14, .3, 1).use('stone').brush(armour(None, None, lambda t: t.paint('#e0a020', t.soft(t.z - .82)), low=.1)), 'hull')
    still(m, {'gun': (-27, 0, 0)}, yaw=52, pitch=-3, zoom=1.06)


def ordnar_b():
    """A drum cannon with ten turning barrels: a wheel of muzzles, everything behind it is only there to feed it."""
    m = start('40', 3.); m.tracks(1.28, .50, (-.95, 1.75), .84, links=32, n=3); GP = A(0, .35, 1.95); m.bone('gun', GP, GP + A(0, -.5, 0), 'hull')
    m.add(slab([(-1.2, .92, .62, .40, .84), (-.7, 1.02, .84, .36, 1.02), (1.3, 1.02, .84, .36, 1.02), (1.9, .80, .60, .5, .86)], .10, .02, 1).use('stone').brush(armour(None, lambda t: [t.band(t.wy, k, .02) for k in (-.5, .9)], None, dirt=.7)), 'hull')
    RB, L = .82, 3.6; G = []
    for i in range(10):
        a = 2 * pi * (i + .5) / 10; G.append(lathe([(0, .2), (.150, .2), (.150, 1.1), (.128, 1.2), (.118, L - .42), (.165, L - .38), (.17, L - .02), (.145, L), (.10, L), (.09, L - .4), (0, L - .4)], 18, 1, 34).move(RB * cos(a), RB * sin(a), 0))

    def bp(t):
        z = t.z; dark(t); t.paint(t.ramp(z, [(2.2, '#3a4146'), (2.9, '#6b4a34'), (3.25, '#b5651f')]), t.soft(z - 2.2) * t.soft(3.24 - z)); t.paint(IVO, t.band(z, 1.62, .22)); r = np.hypot(np.hypot(t.x, t.y) - 0, 0)
        t.paint('#ffb43a', t.band(z, L - .30, .05) + t.band(z, L - .18, .05))
    m.add(lies(many(G), GP[1], GP[2]).use('metal').brush(bp), 'gun')
    for i in range(10): a = 2 * pi * (i + .5) / 10; m.lit(lies(lathe([(0, 0), (.095, 0), (.095, .03), (0, .03)], 14, 1, 35).move(RB * cos(a), RB * sin(a), L - .36), GP[1], GP[2]), 'gun', '#fff0c0', '#ff9a24', lambda t: np.hypot(t.x, t.y) / .095 * 0 + .4)
    for z, w, r in ((1.22, .16, 1.05), (2.45, .12, 1.02)):                    # the plates that hold the barrels
        m.add(lies(lathe([(0, z - w / 2), (r - .04, z - w / 2), (r, z - w / 2 + .03), (r, z + w / 2 - .03), (r - .04, z + w / 2), (0, z + w / 2)], 60, 1, 35), GP[1], GP[2]).use('stone').brush(lambda t: (metal(t, (GRN_D, GRN, GRN_L), 0.), t.paint('#e0a020', t.soft(np.hypot(t.x, t.y) - .99)))), 'gun')
    m.add(lies(lathe([(.20, .3), (.20, 3.0), (.30, 3.05), (.30, 3.2), (.12, 3.6), (0, 4.05)], 28, 1, 32), GP[1], GP[2]).use('metal').brush(lambda t: (dark(t), t.paint(IVO, t.band(t.z, 3.12, .07)))), 'gun')
    dr = [(0, -1.55), (.35, -1.55), (.62, -1.40), (.98, -1.05), (1.16, -.75), (1.20, -.60), (1.20, .55), (1.12, .72), (.95, .80), (0, .80)]

    def dp(t):
        z, a = t.z, np.arctan2(t.y, t.x); metal(t, (GRN_D, GRN, GRN_L), .1); t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, IVO_D), (.6, IVO), (1, '#f6f1e2')]), t.band(z, -.05, .74))
        for k in (-.62, -.42, .32, .56): cut(t, t.band(z, k, .02))
        for q in (1, -1): t.paint(GRN_D, Stencil(t, (q * 1.2, GP[1] + .05, GP[2]), (0, q, 0), (0, 0, 1), .66, 'w', 1.0).text('40'))
        t.paint('#e0a020', t.band(z, .44, .12)); t.paint('#15181a', t.band(z, .44, .12) * t.stripes(a * 1.2 + z, .26, .5)); k = t.band(z, -1.0, .30) * t.stripes(a, pi / 12, .4); t.paint('#15181a', k).raise_(-.02, k)
    m.add(lies(lathe(dr, 64, 1, 32), GP[1], GP[2]).use('stone').brush(dp), 'gun')
    for q in (1, -1): m.add(sheet(lambda u, v, q=q: (q * (.98 + .26 * v), .35 + (.62 - .34 * v) * u, .9 + 1.15 * v), 9, 12, .16, .5, 1).use('stone').brush(armour(None, None, None, c=GREY, low=.1)), 'hull')
    P = _sp(np.array([(.95, .95, 1.55), (1.55, 1.25, 2.35), (1.72, 1.75, 1.7), (1.35, 2.25, .85), (.6, 2.45, .75)]), 9); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); S = np.arange(0, d[-1], .135); Q = np.stack([np.interp(S, d, P[:, k]) for k in range(3)], 1)
    m.add(many([lathe([(0, -.24), (.052, -.24), (.052, .10), (.03, .2), (0, .25)], 10, 1, 40).rot(x=90).move(*p) for p in Q]).use('metal').brush(lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#8a5a18'), (1, '#f0b64a')]))), 'hull')
    still(m, {'gun': (-9, 0, 0)}, yaw=34, pitch=-4, zoom=1.06)


def vexillor_a():
    """The drop pod has struck: a spike in the ground, four claws of armour open, and a beam that calls the whole line."""
    m = start('09', 4.); m.bone('pod', (0, 0, .4), (0, 0, 1.), 'hull')
    pr = [(0, -.55), (.12, -.30), (.46, .35), (.80, .92), (.98, 1.30), (1.00, 1.55), (.94, 1.70), (.80, 1.74), (.74, 1.60), (0, 1.55)]
    def pp(t):
        z, a = t.wz, np.arctan2(t.wy, t.wx); metal(t, (GRN_D, GRN, GRN_L), .2); t.paint(GUN, t.soft(.62 - z)); cut(t, t.band(z, .62, .02) + t.band(z, 1.22, .02) + t.stripes(a + pi / 4, pi / 2, .02) * t.soft(1.22 - z)); t.paint('#e0a020', t.band(z, 1.46, .14)); t.paint('#15181a', t.band(z, 1.46, .14) * t.stripes(a * 1. + z, .24, .5)); t.paint('#1d1b1a', .85 * t.soft(.42 + .14 * t.noise(.3, 4, 2) - z))
    m.add(lathe(pr, 56, 1, 32).use('stone').brush(pp), 'pod')
    W = sm([(0, .50), (.25, .66), (.5, .62), (.78, .34), (1, .02)]); Rr = sm([(0, .92), (.25, 1.42), (.5, 1.72), (.75, 1.70), (1, 1.20)]); Zz = sm([(0, 1.60), (.25, 2.35), (.5, 3.20), (.75, 4.10), (1, 5.0)])

    def P(u, v):
        x = W(v) * u; r = Rr(v) - .22 * u * u * (1 - v); return x, -r, Zz(v) + .10 * (1 - u * u) * 0

    def paint(t):
        u, v, F = t.x / .64, t.z / 3.62, t.y > 0; F = F if OUT else ~F; e = (1 - np.abs(u)); metal(t, (GRN_D, GRN, GRN_L), 0.); iv = t.band(v, .42, .30) * F; t.paint(t.ramp(v, [(.2, IVO), (.6, IVO_D)]), iv)
        for k in (.27, .57, .80): cut(t, t.band(v, k, .012) * F)
        t.paint(GRN_D, Stencil(t, (0, 0, .42), (1, 0, 0), (0, 0, 1), .34, 'p', 9).text('09') * 0); t.paint(GRN_D, NUM9(t) * iv); t.paint('#b9c2c2', t.soft(v - .90)); t.paint(GUN, 1. * ~F * (v < .9)); t.paint('#ffb43a', ~F * t.band(np.abs(u), .55, .07) * (v < .84))
    global OUT; OUT = True
    def NUM9(t): c = t.copy() if hasattr(t, 'copy') else t; return Stencil(t, (0, 0, 1.52), (1, 0, 0), (0, 0, 1), .52, 'p', 9).text('09')
    for i in range(4): m.add(turned(sheet(P, 13, 26, lambda u, v: .05 + .13 * (1 - abs(u) ** 3) * (1 - .5 * v), .64, 3.62)).rot(z=45 + 90 * i).use('stone').brush(paint), 'pod')
    m.lit(lathe([(0, 1.6), (.60, 1.6), (.56, 1.75), (.36, 1.95), (0, 2.02)], 40, 1, 60), 'pod', '#fff6d8', '#ff9a24', lambda t: np.hypot(t.wx, t.wy) / .6)
    for r0, r1, c, al in ((.55, .62, '#ff9a2a', .22), (.36, .40, '#ffb84a', .40), (.17, .18, '#fff4d0', .95)):
        z = np.linspace(1.8, 6.2, 14); g = tube([(0, 0, q) for q in z], list(np.linspace(r0, r1, 14)), 28, 1, cap='flat', sharp=180).paint(c).use('fx'); g.col[:, 3] = al * (1 - smoothstep(g.v[:, 2], 3.4, 6.1)); m.add(g, 'pod', fx=True)
    rs = np.random.RandomState(4)
    for i in range(13):                                                    # the ground it has thrown up
        a = 2 * pi * (i + rs.uniform(-.25, .25)) / 13; s = rs.uniform(.30, .55); g = block((s * 1.5, s * .55, s * 1.3), taper=.55, bevel=.03).rot(x=rs.uniform(24, 44), y=rs.uniform(-14, 14)).rot(z=math.degrees(a) + 90).move(1.05 * cos(a), 1.05 * sin(a), .10)
        m.add(g.use('stone').brush(lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#2e2a26'), (.2, '#4c463e'), (1, '#8a7d68')])), t.shade(.3, t.noise(.1, 3, 2) * .5, '#1c1a18'))), 'hull')
    still(m, {'pod': (7, -9, 0)}, yaw=20, pitch=-5, zoom=.93, shift=(0, .045))


def vexillor_b():
    """A radar blade: one clean sickle of a dish, five metres high, that leans over the line like a scythe."""
    m = start('09', 4.4); m.tracks(.78, .46, (-1.55, 1.75), .74, links=38, n=4)
    m.add(slab([(-2.35, .16, .12, .62, .74), (-1.6, .50, .46, .42, .98), (-.3, .54, .52, .36, 1.16), (1.2, .54, .52, .36, 1.16), (2.1, .36, .28, .52, .92)], .10, .02, 1).use('stone').brush(armour(lambda t: t.soft(-t.wy - 1.5), lambda t: [t.band(t.wy, k, .02) for k in (-1.5, -.5, 1.0)], None, dirt=.6)), 'hull')
    m.add(lathe([(.50, 1.10), (.54, 1.16), (.54, 1.30), (.40, 1.42), (.26, 1.60), (0, 1.62)], 40, 1, 35).move(0, .7, 0).use('metal').brush(lambda t: (dark(t), t.paint('#e0a020', t.band(t.wz, 1.23, .06)))), 'hull')
    W = sm([(0, .20), (.22, .62), (.48, .84), (.74, .58), (1, .02)]); Yc = lambda v: .55 + 2.6 * v - 5.6 * v ** 2.6; Zc = lambda v: 1.42 + 4.6 * v - .75 * v ** 3; m.bone('dish', (0, .7, 1.3), (0, .7, 1.8), 'hull')
    P = lambda u, v: (W(v) * u, Yc(v) - .62 * W(v) * u * u, Zc(v)); vs = np.linspace(0, 1, 40); ws = [W(q) for q in vs]

    def dp(t):
        u, v = t.x, t.z; F = t.n[:, 1] < 0; w = np.interp(v, vs, ws); e = (1 - np.abs(u)) * w; x = u * w; z = np.interp(v, vs, [Zc(q) for q in vs])
        t.paint(t.ramp(v, [(0, GUN_D), (.6, GUN), (1, GUN_L)]), 1. * F); t.paint(t.ramp(v, [(0, GRN_D), (.6, GRN), (1, GRN_L)]), 1. * ~F)
        r = np.hypot(x, z - 3.3); g = t.band(np.abs(((r / .30) % 1) - .5) * .30, 0, .018) * F * (e > .16); cut(t, g); cut(t, t.stripes(x + .16, .32, .05) * F * (e > .16)); t.paint(IVO, t.band(e, .075, .15) * (v < .93)); cut(t, t.band(e, .16, .016))
        t.paint('#cfd6d4', t.soft(v - .93)); t.paint('#ffb43a', t.band(x, 0, .05) * F * (v < .93) * (v > .08))
        B = Stencil(t, (0, 1.3, 3.25), (-1, 0, 0), (0, 0, 1), 1.05, 'w', 9); t.paint(IVO, B.sign() * ~F)
    m.add(turned(sheet(P, 27, 40, lambda u, v: .035 + .10 * (1 - u * u) * (1 - .6 * v), 1, 1)).use('stone').brush(dp), 'dish')
    arm = _sp(np.array([(0, .60, 1.45), (0, -.25, 1.62), (0, -.95, 2.15), (0, -1.10, 2.85)]), 8); m.add(pipe(arm, list(np.linspace(.12, .055, len(arm))), 14, 1).use('metal').brush(lambda t: (dark(t), t.paint(IVO, t.band(t.wz, 2.2, .3)))), 'dish')
    m.lit(lathe([(0, -.16), (.10, -.10), (.13, 0), (.05, .50), (0, .85)], 20, 1, 40).rot(x=-24).move(0, -1.10, 2.95), 'dish', '#fff3c8', '#f08a14', lambda t: np.clip(.2 + .9 * (t.wz - 2.95), 0, 1))
    still(m, {'dish': (0, 0, -14)}, yaw=48, pitch=-4, zoom=1.06)


from forge import _stitch
from human import spline as _sp
globals()[NAME]()
