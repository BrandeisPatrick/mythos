"""Tech: a white chamber in which a fallen machine is dissolved into light: three jaws of a collar close in, a ring of light runs up through what is left."""
from grave import *


def build():
    G = Grave('tech', '#8fe6ff'); white, ink, grey = '#eef1f5', '#14161b', '#8b95a3'; G.lamp = .8
    g = slab([(0, 0), (0, .09), (.018, .125), (.06, .14), (.32, .145)]); G.add(g.grad('#0e1014', '#262a32', 'z', 0, .145), 'satin')
    G.add(slab([(.075, .135), (.075, .150), (.10, .150), (.10, .135)], hole=0).paint('#8fe6ff'), 'glow:1.1')
    for s in (-1, 1):  # two white shoulders on the front corners
        o = [(.30, -1.27), (.98, -1.27), (1.05, -1.20), (1.05, -.78), (.92, -.66), (.80, -.68), (.40, -1.02), (.30, -1.14)]
        q = extrude([(s * x, y) for x, y in o], .10, .03, 1).rot(x=-90); q.move(0, 0, .185); G.add(q.paint(white), 'gloss')
        G.add(tube([(s * .52, -1.12, .24), (s * .90, -1.12, .24)], .022, 8, 1).paint('#8fe6ff'), 'glow:1.5')
    G.add(turned([(1.0, .14), (1.0, .20), (.95, .27), (.88, .31), (.86, .34)], 48).grad('#1b1e25', '#30353f', 'z', .14, .34), 'satin')
    G.add(turned([(.86, .335), (.875, .345), (.875, .375), (.86, .385)], 48).paint('#8fe6ff'), 'glow:1.6')
    G.add(turned([(.86, .38), (.90, .40), (.90, .44), (.84, .47), (.76, .47), (.735, .44), (.73, .36), (.72, .30)], 48).grad('#101216', '#2b3038', 'z', .3, .47), 'gloss'); G.pool(.36, .735)
    # the jaws: thick white shells, dark inside, that float over the drum
    G.node('jaw', (*on(.92, 90, .62),), ring=3, move=(0, -.215, -.03), turn=(1, 0, 0, 9), bob=(.012, 3.4)); a = np.radians(np.linspace(40, 140, 19)); w = np.minimum(1, (1 - np.abs(np.linspace(-1, 1, 19))) * 6 + .34) ** .5
    sec = np.array([(.775, .52), (.765, .60), (.79, .70), (.86, .775), (.95, .785), (1.045, .73), (1.085, .63), (1.075, .545), (1.01, .505), (.88, .50)]); mid = np.array([.925, .64]); rings = []
    for t, k in zip(a, w): q = mid + (sec - mid) * (k, k); rings.append(np.stack([C[0] + q[:, 0] * math.cos(t), C[1] + q[:, 0] * math.sin(t), q[:, 1]], 1))
    j = forge._stitch(rings, True, 60); r = np.hypot(j.v[:, 0] - C[0], j.v[:, 1] - C[1]); j.paint(white); j.tint('#20242c', smoothstep(-r, -.80, -.785) * (j.v[:, 2] < .74)); G.add(j, 'gloss', 'jaw')
    def lay(r0, r1, z, a0, a1, n=12, up=.012): t = np.radians(np.linspace(a0, a1, n)); return forge._stitch([np.array([on(r0, math.degrees(q), z - .01), on(r0, math.degrees(q), z + up), on(r1, math.degrees(q), z + up), on(r1, math.degrees(q), z - .01)]) for q in t], True, 40)
    G.add(lay(.885, .905, .788, 52, 128, 14).paint('#8fe6ff'), 'glow:1.7', 'jaw'); G.add(tube([on(1.0, 90, .755), on(1.0, 90, .80)], [.045, .03], 12, 1).paint(ink), 'gloss', 'jaw')
    for d in (74, 106): G.add(around(block((.05, .11, .02), 1, .008, 1).move(C[0], C[1] + 1.0, .772), d - 90).paint(grey), 'metal', 'jaw')
    # three dark struts carry them, and the ring that scans
    G.node('strut', (*on(1.0, 30, .2),), ring=3); G.add(tube([on(1.02, 30, .14), on(1.06, 30, .36), on(1.02, 30, .58), on(.93, 30, .68)], [(.085, .06), (.07, .05), (.06, .045), (.04, .03)], 10, 3).paint('#23272f'), 'satin', 'strut'); G.add(ball(.035, 10, 6).move(*on(1.055, 30, .47)).paint('#8fe6ff'), 'glow:1.8', 'strut')
    G.node('scan', (*C, .52), move=(0, 0, .62), size=.86, bob=(.035, 2.8)); G.add(ring(.70, .018, 48, 6).move(*C, .52).paint('#c8f4ff'), 'glow:2.2', 'scan')
    G.sign('#1a1d23', white, '#a8ecff', kinds=('satin', 'gloss', 'glow:1.8'))
    return G
