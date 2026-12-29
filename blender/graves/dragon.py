"""Dragon: a bowl of black lava on a hoard, held by three claws that grip what falls in."""
from grave import *


def build():
    G = Grave('dragon', '#ff6a1c'); ink, red, deep = '#241d20', '#b3231f', '#5e0f14'
    g = slab([(0, 0), (0, .08), (.02, .13), (.08, .16), (.30, .17), (.36, .17)]); G.add(g.grad('#1a1517', '#3a3033', 'z', 0, .17), 'slate')
    G.add(slab([(.035, .125), (.03, .16), (.055, .185), (.085, .185), (.10, .16)], hole=0).paint('#c98a2e'), 'metal')
    # the bowl: cooled lava, still open in cracks
    b = turned([(.62, .14), (.80, .20), (.93, .34), (.97, .48), (.93, .62), (.90, .68), (.86, .725), (.80, .73), (.75, .69), (.72, .60), (.70, .50)], 40, 1); G.add(b.grad('#17110f', '#3b2a28', 'z', .2, .72), 'lava:ff5a14')
    G.pool(.56, .725)
    # a claw: a finger of scales over the rim, plates on its back, a black nail
    p = [(1.02, 0, .12), (1.10, 0, .42), (1.09, 0, .74), (.96, 0, .98), (.80, 0, 1.03)]; w = [(.20, .20), (.17, .17), (.175, .185), (.15, .15), (.125, .125)]
    P = [on(r, 90, z) for r, _, z in p]; f = tube(P, w, 12, 3, up=(1, 0, 0)); f.grad(deep, red, 'z', .1, .8); G.node('claw', on(1.02, 90, .2), ring=3, turn=(1, 0, 0, 27)); G.add(f, 'scale', 'claw')
    N = [on(r, 90, z) for r, z in ((.86, 1.05), (.70, 1.035), (.56, .93), (.475, .76))]; n = tube(N, [.13, .115, .078, .018], 10, 3); n.grad('#0c0a0c', '#41363a', 'z', .76, 1.05); G.add(n, 'horn', 'claw')
    q = spline(P, 4); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True)
    for i, (k, s) in enumerate(((3, 1.0), (6, 1.05), (9, 1.12), (12, .95), (15, .8))):  # plates along its back, overlapping towards the nail
        out = np.cross(t[k], (1, 0, 0)); c = q[k] + out * .115; a = plate([(-.13, -.02), (-.10, .13), (0, .21), (.10, .13), (.13, -.02), (.07, -.10), (-.07, -.10)], .03, .075, 2, 2).scale(s); a.aim(c, t[k] + out * .28, out); G.add(a.grad('#7a1417', '#e0483a', 'z', c[2] - .1, c[2] + .2), 'horn', 'claw')
    # the hoard at its foot
    rnd = np.random.RandomState(4)
    for x, y, z, tx, ty in ((-.74, -.86, .20, 8, -6), (-.55, -1.0, .19, -5, 10), (-.63, -.80, .25, 14, 12), (-.90, -.66, .19, 5, -8), (.70, -.94, .20, 10, 8), (.88, -.72, .20, -6, -10), (.76, -.80, .255, -12, 16)):
        G.add(lathe([(0, .022), (.098, .03), (.13, .014), (.13, -.014)], 14).rot(tx, ty).move(x, y, z).paint('#e8a93a'), 'metal')
    G.sign('#2a2023', '#d79a38', '#ff8a30')
    return G
