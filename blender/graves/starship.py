"""Starship: the engine of a ship lies on its back in a cradle, blue fire deep in it. When a card falls in, the leaves of the bell close and the fire takes it."""
from grave import *


def build():
    G = Grave('starship', '#6cc8ff'); pearl, blue, orange, steel, sun = '#f1eee8', '#1f3a72', '#f0802a', '#8b97aa', '#ffd890'; G.lamp = .9
    g = slab([(0, 0), (0, .08), (.02, .12), (.06, .135), (.32, .14)]); G.add(g.grad('#142650', '#34528e', 'z', 0, .14), 'satin')
    G.add(slab([(.075, .13), (.075, .146), (.115, .146), (.115, .13)], hole=0).paint(orange), 'satin')
    # two shoulders of the hull on the front corners, each with a light of the runway
    for s in (-1, 1):
        o = [(.34, -1.25), (.96, -1.25), (1.03, -1.18), (1.03, -.80), (.95, -.70), (.84, -.72), (.42, -1.02), (.34, -1.12)]; q = extrude([(s * x, y) for x, y in o], .10, .035, 1).rot(x=-90); q.move(0, 0, .19); G.add(q.paint(pearl), 'gloss')
        G.add(turned([(.105, .232), (.105, .252), (.085, .262), (.075, .25)], 18, at=(s * .84, -1.03)).paint(blue), 'satin'); G.add(turned([(.076, .245), (.068, .275), (.04, .295), (1e-6, .302)], 14, at=(s * .84, -1.03)).paint(sun), 'glow:1.3')
    # the barrel: one long pearl curve, the orange collar with its four sets of vents, a dark seam
    G.add(turned([(.98, .13), (1.03, .17), (1.075, .25), (1.09, .33), (1.075, .40), (1.045, .435)], 48, sharp=60).grad('#b9c4d8', pearl, 'z', .13, .30), 'gloss')
    G.add(turned([(1.045, .43), (1.055, .445), (1.03, .515), (.995, .555), (.955, .575)], 48, sharp=50).paint(orange), 'gloss'); G.add(turned([(.958, .57), (.945, .585), (.90, .585), (.86, .56), (.80, .50), (.745, .42), (.70, .33), (.68, .27)], 48, sharp=60).grad('#1a2030', '#5b6884', 'z', .27, .58), 'metal'); G.pool(.32, .70)
    for a0 in (45, 135, 225, 315):
        for i in range(4): G.add(around(block((.045, .070, .022), 1, .008, 1).rot(x=-52).move(C[0], C[1] + 1.03, .492), a0 - 90 + (i - 1.5) * 5.6).paint('#2a2230'), 'satin')
    # portholes: one row of windows all round, fewer behind the sign
    for i in range(22):
        a = 360 / 22 * (i + .5)
        if abs((a - 270 + 180) % 360 - 180) < 30: continue
        G.add(around(ball((.034, .014, .034), 8, 4).move(C[0], C[1] + 1.088, .325), a - 90).paint(sun if i % 5 else '#33486e'), 'glow:1.0' if i % 5 else 'gloss')
    # the bell: twelve leaves of tinted metal, straw to violet to blue; they lean in when it shuts
    G.node('leaf', on(.905, 90, .575), ring=12, turn=(1, 0, 0, 58), hop=(.012, 1)); a = np.radians(np.linspace(90 - 13.6, 90 + 13.6, 7)); rows = []; H = [(.915, .565, 1.0), (.885, .66, 1.0), (.872, .75, .97), (.880, .83, .90), (.896, .865, .80)]
    for r, z, w in H: rows.append(np.array([on(r, 90 + math.degrees(q - math.pi / 2) * w, z) for q in a]))
    back = [np.array([on(r - .030, 90 + math.degrees(q - math.pi / 2) * w, z) for q in a[::-1]]) for r, z, w in H]; q = forge._stitch([np.r_[x, y] for x, y in zip(rows, back)], True, 45); q.grad('#ffdc9e', '#e88e58', 'z', .57, .69); q.tint('#a880e6', smoothstep(q.v[:, 2], .67, .77)); q.tint('#74aefa', smoothstep(q.v[:, 2], .77, .85)); G.add(q, 'metal', 'leaf')
    G.node('ring', (*C, .43), move=(0, 0, .05), size=.82, bob=(.02, 3.0)); G.add(ring(.60, .016, 44, 6).move(*C, .43).paint('#a8e0ff'), 'glow:1.8', 'ring')
    # a fuel line round the back and a small fin: the way the ship flew
    G.add(tube([(*on(1.10, 38)[:2], .13)] + [on(1.125, t, .21) for t in (44, 67, 90, 113, 136)] + [(*on(1.10, 142)[:2], .13)], .034, 7, 2).paint(steel), 'metal')
    G.sign(blue, pearl, '#ffcf8a', kinds=('satin', 'gloss', 'glow:1.5'))
    return G
