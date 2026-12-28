"""Shadow: a black mirror under a silver moon, its lacquer frame torn. A folded fan lies beside it; it snaps open across the mirror and hides who was there."""
from grave import *


def build():
    G = Grave('shadow', '#9a8cff'); lac, deep, silver = '#2f2d66', '#14122c', '#cfd3e6'; G.lamp = .9
    g = slab([(0, 0), (0, .08), (.02, .125), (.06, .145), (.32, .15)]); G.add(g.grad('#0e0d1e', '#2a2850', 'z', 0, .15), 'satin')
    G.add(slab([(.06, .14), (.06, .160), (.085, .160), (.085, .14)], hole=0).paint(silver), 'metal')
    G.add(turned([(.98, .145), (.96, .19), (.90, .22), (.84, .23), (.80, .22), (.785, .17)], 44).grad(deep, '#22204a', 'z', .15, .23), 'gloss'); G.pool(.205, .79)
    # the frame: three pieces of a ring that no longer fit together
    sec = np.array([(-.10, -.05), (-.105, .03), (-.05, .085), (.05, .085), (.105, .03), (.10, -.05)])
    for a0, a1, dz, tip, R in ((-62, 42, .27, 3, .945), (58, 148, .30, -4, .965), (166, 282, .265, 2.5, .94)):
        rows = []
        for i, t in enumerate(np.radians(np.linspace(a0, a1, 15))): k = 1.0 if 0 < i < 14 else .8; q = sec * k; rows.append(np.stack([C[0] + (R + q[:, 0]) * math.cos(t), C[1] + (R + q[:, 0]) * math.sin(t), dz + q[:, 1] + math.sin(t * 2) * .02], 1))
        G.add(forge._stitch(rows, True, 40).grad('#1b1940', '#4a47a0', 'z', dz - .05, dz + .09), 'gloss')
        l = [(C[0] + R * math.cos(t), C[1] + R * math.sin(t), dz + .088 + math.sin(t * 2) * .02) for t in np.radians(np.linspace(a0 + 4, a1 - 4, 14))]; G.add(tube(l, [(.016, .010)] * 14, 6, 1).paint(silver), 'metal')
    # the moon, which walks round the mirror
    G.node('moon', (*C, .40), spin=(0, 0, 1, 7), hop=(.05, 1), bob=(.018, 5)); n = 40; rows = []
    for t in np.linspace(math.radians(-128), math.radians(128), n):
        x = math.cos(t); ro = 1.03; ri_ = -.30 * x + math.sqrt(max(.94 ** 2 - (.30 * math.sin(t)) ** 2, 0)) if True else 0; ri = min(ri_ + .02, ro - .010) ; m, h = (ro + ri) / 2, (ro - ri) / 2; z = .40 + .05 * min(1, h / .12)
        rows.append(np.array([on(ro, math.degrees(t), .385), on(m + h * .55, math.degrees(t), z + .022), on(m, math.degrees(t), z + .034), on(m - h * .55, math.degrees(t), z + .022), on(ri, math.degrees(t), .385), on(m, math.degrees(t), .365)]))
    q = forge._stitch(rows, True, 70); q = around(q, 40); r = np.hypot(q.v[:, 0] - C[0], q.v[:, 1] - C[1]); G.add(q.paint('#e9ecfa').tint('#a9addc', smoothstep(-r, -.84, -.74)), 'pearl', 'moon')
    # the fan: eight leaves on one rivet
    P = (-.60, -.64, .50); L = 1.60; at = (0, .2, .400, .408, .62, .84, .848, .925, .933, 1); bone, one, two, edge = '#0f0e20', '#6d68c8', '#4d49a4', '#e9e6f6'
    for i in range(8):
        node = f'fan{i}'; wide = lambda t: .022 + .175 * max(0, (t - .30) / .70) ** 1.0
        q = loft([[(x * wide(t), t * L + (.030 * L * (1 - x * x) * t if t > .9 else 0), .007 * (1 - abs(x)) * (t > .35)) for x in (-1, 0, 1)] for t in at], 1, 1, .008); y = q.v[:, 1] / L; c = one if i % 2 else two
        q.paint(c); q.tint(bone, 1.0 * (y < .404)); q.tint('#8f8be0', 1.0 * (y > .844) * (y < .929)); q.tint(edge, 1.0 * (y > .929)); q.rot(z=11 + i * .5).move(P[0], P[1], P[2] + i * .021)
        G.node(node, (P[0], P[1], P[2]), turn=(0, 0, 1, -(2 + i * 13.8)), late=(7 - i) * .02, clear=True); G.add(q, 'paper', node)
    G.add(turned([(.045, .49), (.045, .665), (.03, .69), (1e-6, .695)], 12, at=P[:2]).paint(silver), 'metal'); G.add(turned([(.10, .15), (.085, .30), (.055, .42), (.055, .50)], 14, at=P[:2]).paint(deep), 'gloss')
    # strips of paper with a word in ink
    for x, y, a, l in ((.68, -.98, -14, .62), (.95, -.84, 8, .46)):
        w = .125; z = lambda t: .175 + .20 * (1 - t) ** 2 + .015 * math.sin(t * 7); put = lambda g: g.rot(z=a).move(x, y + l * .4, 0)
        G.add(put(loft([[(-w, -l * t, z(t)), (0, -l * t, z(t) + .004), (w, -l * t, z(t))] for t in np.linspace(0, 1, 7)], 1, 1, .010)).paint('#ece7da'), 'paper'); ink = lambda g: G.add(put(g).paint('#a02848'), 'soft')
        ink(tube([(0, -l * t, z(t) + .010) for t in (.18, .38, .6, .82)], [(.020, .006), (.016, .006), (.022, .006), (.006, .004)], 6, 2)); ink(tube([(.012, -l * .34, z(.34) + .010), (.050, -l * .41, z(.41) + .012), (.080, -l * .52, z(.52) + .010)], [(.016, .006), (.018, .006), (.006, .004)], 6, 2)); ink(tube([(-.080, -l * .60, z(.60) + .010), (-.040, -l * .70, z(.70) + .012)], [(.006, .004), (.018, .006)], 6, 1))
    G.sign('#211f48', silver, '#c9c0ff', kinds=('gloss', 'metal', 'glow:1.6'))
    return G
