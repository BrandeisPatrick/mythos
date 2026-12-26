"""Clockwork: a furnace hatch of copper and brass. Eight curved blades turn shut over whatever falls in, and the wheels run faster."""
from grave import *


def cog(R, h, n, k=.5, off=0.0): return [((R - h if q in (0, 3) else R) * math.cos(a), (R - h if q in (0, 3) else R) * math.sin(a)) for i in range(n) for q, d in enumerate((-.30, -.17, .17, .30)) for a in [(i + d * 2 * k + off) * T / n]]
def wheel(R, h, n, z0, z1, hole, ch=.018, off=0.0):
    """A toothed ring round the origin, with rounded upper edges."""
    o = np.array(cog(R, h, n, .5, off)); d = o / np.linalg.norm(o, axis=1, keepdims=True); f = lambda q, z: np.c_[q, np.full(len(q), z)]
    return forge._stitch([f(o, z0), f(o, z1 - ch), f(o - d * ch, z1), f(d * (hole + ch), z1), f(d * hole, z1 - ch), f(d * hole, z0)], False, 30)


def build():
    G = Grave('clockwork', '#ffa24a'); copper, brass, dark, iron = '#c8744e', '#dba24a', '#3a231a', '#4c4642'
    g = slab([(0, 0), (0, .08), (.018, .12), (.055, .135), (.32, .14)]); G.add(g.grad('#2a1c17', '#5e4032', 'z', 0, .14), 'dull')
    G.add(slab([(.045, .13), (.045, .155), (.075, .155), (.075, .13)], hole=0).paint(brass), 'metal')
    for i in range(14):  # rivets along the edge
        P = arch(.13); q = P[int(i * len(P) / 14 + 3) % len(P)]; G.add(ball((.036, .036, .026), 7, 3).move(q[0], q[1], .14).paint(brass), 'metal')
    G.add(turned([(.90, .135), (.90, .22), (.94, .26), (.94, .40), (.90, .43), (.84, .44)], 40).grad(dark, copper, 'z', .13, .44), 'metal')
    G.node('gear', (*C, .45), spin=(0, 0, 1, 5)); q = wheel(1.10, .09, 22, .36, .47, .86); G.add(q.move(C[0], C[1], 0).grad('#8a5a26', brass, 'z', .36, .47), 'metal', 'gear')
    G.add(turned([(.965, .465), (.97, .52), (.94, .56), (.88, .575), (.80, .57), (.755, .545), (.74, .51), (.75, .49)], 40).paint(copper), 'metal'); G.add(turned([(.725, .43), (.735, .30), (.70, .26)], 40).grad('#1a100c', '#4a2e22', 'z', .26, .43), 'dull')
    for i in range(12):  # the hours
        b = block((.030 if i % 3 else .055, .115 if i % 3 else .135, .018), 1, .005, 1).move(C[0], C[1] + .868, .577); G.add(around(b, -30 * i).paint('#ffe7b0' if i % 3 else '#fff3d0'), 'metal')
    G.pool(.30, .715)
    # a blade: a crescent on a pin under the collar; turned about it, its belly closes the mouth
    p = np.array(on(.80, 90)[:2]); a = np.radians(np.linspace(84, 206, 15)); s = np.linspace(0, 1, 15); w = .10 + .34 * np.sin(math.pi * np.clip(s * .90 + .06, 0, 1)) ** .8; up = lambda t: .425 + .085 * t
    rows = [np.array([(*on(.84, math.degrees(t))[:2], up(k)), (*on(.84, math.degrees(t))[:2], up(k) + .010), (*on(.84 - v * .5, math.degrees(t))[:2], up(k) + .022), (*on(.84 - v, math.degrees(t))[:2], up(k) + .010), (*on(.84 - v, math.degrees(t))[:2], up(k))]) for t, k, v in zip(a, s, w)]; b = forge._stitch(rows, True, 40)
    r = np.hypot(b.v[:, 0] - C[0], b.v[:, 1] - C[1]); b.paint('#b98a4a'); b.tint('#f0c678', smoothstep(-r, -.62, -.50)); c, q = math.cos(math.radians(-10)), math.sin(math.radians(-10)); x, y = b.v[:, 0] - p[0], b.v[:, 1] - p[1]; b.v[:, 0], b.v[:, 1] = p[0] + x * c - y * q, p[1] + x * q + y * c
    G.node('blade', (p[0], p[1], .43), ring=8, clear=True, turn=(0, 0, 1, 33)); G.add(b, 'metal', 'blade')
    # two wheels on the front corners, driven by the great one
    for name, x, y, R, n, sp, col in (('cog1', -.80, -.93, .30, 11, -11.8, copper), ('cog2', .82, -.96, .26, 9, -14.4, brass)):
        G.node(name, (x, y, .2), spin=(0, 0, 1, sp)); q = wheel(R, .062, n, .15, .235, .085, .014); G.add(q.move(x, y, 0).grad(dark, col, 'z', .13, .235), 'metal', name)
        q = turned([(.20, .232), (.20, .20), (.115, .20), (.115, .245), (.10, .262)], 20, at=(x, y)); G.add(q.paint(brass if col == copper else copper), 'metal', name); G.add(turned([(.075, .15), (.075, .285), (.055, .31), (1e-6, .315)], 12, at=(x, y)).paint('#ece2cf'), 'metal')
    # a steam pipe round the back, with a gauge
    q = [on(1.02, t, .24 + .03 * math.sin(math.radians(t * 2))) for t in (28, 55, 90, 125, 152)]; G.add(tube([(*on(1.02, 24)[:2], .13)] + q + [(*on(1.02, 156)[:2], .13)], .058, 7, 2).paint(copper), 'metal')
    for t in (48, 132): G.add(forge.tube([on(1.0, t - 3.5, .262), on(1.0, t + 3.5, .262)], .082, 10, 1, cap='flat').paint(brass), 'metal')
    G.add(turned([(.055, .25), (.05, .62), (.085, .66), (.095, .74), (.07, .80), (1e-6, .82)], 14, at=on(1.04, 90)[:2]).paint(brass), 'metal'); G.add(turned([(.022, .80), (.022, .87), (.045, .885), (.03, .91), (1e-6, .915)], 10, at=on(1.04, 90)[:2]).paint('#c0392b'), 'gloss')
    G.sign('#5a3022', brass, '#ffc070', kinds=('dull', 'metal', 'glow:1.6'))
    return G
