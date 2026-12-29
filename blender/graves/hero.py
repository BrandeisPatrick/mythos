"""Hero: the clasp of the hero, let into the roof like a round hatch. Six plates of armour rest on its rim, a lamp of another form beside each; they slide together over the one who has fallen. A scarf still waves on its post."""
from grave import *

FORMS = ('#b4de2e', '#2f5fe0', '#7f55ee', '#1fc3d0', '#f2701c', '#eab13c')


def build():
    G = Grave('hero', '#ff5aa8'); mag, suit, white = '#e6207e', '#2a2536', '#ece8f2'; G.lamp = .75
    g = slab([(0, 0), (0, .08), (.018, .12), (.055, .135), (.32, .14)]); G.add(g.grad('#4c4468', '#7a6c98', 'z', 0, .14), 'stone'); G.add(slab([(.075, .13), (.075, .15), (.115, .15), (.115, .13)], hole=0).paint(mag), 'satin')
    # the housing: a dark drum, a white ring, a thin band of light
    G.add(turned([(1.02, .13), (1.02, .30), (.98, .37), (.90, .39)], 48).grad('#1c1828', '#40385a', 'z', .13, .39), 'satin'); G.add(turned([(1.02, .20), (1.045, .21), (1.045, .27), (1.02, .28)], 48).paint(mag), 'glow:.9')
    G.add(turned([(.98, .36), (.97, .44), (.92, .485), (.80, .485), (.745, .455), (.735, .40), (.73, .30)], 48).grad('#1c1828', '#4a4266', 'z', .34, .48), 'gloss'); G.pool(.36, .732)
    # six plates that lie on the rim and slide in; between them a lamp in the colour of each form
    G.node('plate', (*on(.86, 90, .52),), ring=6, move=(0, -.40, -.02), late=.25)
    o = [(-.13, -.14), (0, -.20), (.13, -.14), (.30, .13), (.24, .19), (-.24, .19), (-.30, .13)]; q = extrude(o, .075, .022, 2).rot(x=-90); q.v[:, 1] -= q.v[:, 1].mean(); q.v[:, 2] -= q.v[:, 2].mean(); q.move(C[0], C[1] + .88, .535); G.add(q.paint(white), 'gloss', 'plate')
    b = extrude([(-.05, -.10), (.05, -.10), (.05, .13), (-.05, .13)], .03, .008, 1).rot(x=-90); b.v[:, 1] -= b.v[:, 1].mean(); b.v[:, 2] -= b.v[:, 2].mean(); G.add(b.move(C[0], C[1] + .885, .578).paint(mag), 'satin', 'plate')
    for i, c in enumerate(FORMS): G.add(turned([(.062, .47), (.062, .50), (.045, .525), (1e-6, .535)], 14, at=on(.875, 60 + i * 60)[:2]).paint(c), 'glow:.9')
    # the post with the scarf
    x, y = .86, 1.10; G.add(tube([(x, y, .1), (x, y, 1.34)], [.034, .026], 8, 1).paint('#6a6088'), 'dull'); G.add(ball(.05, 10, 7).move(x, y, 1.36).paint(white), 'gloss'); G.node('scarf', (x, y, 1.18), sway=(0, 0, 1, 10, 3.8))
    for k, (dz, long) in enumerate(((.05, .92), (-.09, .66))):
        rows = []
        for u in np.linspace(0, 1, 11): px, py = x - .03 - long * u, y + .05 * math.sin(u * 6 + k) * (.3 + u) - .03 * k; h = .075 + .055 * u; z = 1.2 + dz - .10 * u * u - .10 * k * u; rows.append(np.array([(px, py - .013, z + h), (px, py - .013, z - h), (px, py + .013, z - h), (px, py + .013, z + h)]))
        f = forge._stitch(rows, True, 60); f.paint('#b01460' if k else mag); f.tint(white, ((f.v[:, 0] < x - .03 - long * .82) & (f.v[:, 0] > x - .03 - long * .96)).astype(float)); G.add(f, 'soft', 'scarf')
    for s in (-1, 1): G.add(block((.44, .28, .13), .9, .04, 2).move(s * .76, -1.08, .205).paint(suit), 'satin'); G.add(tube([(s * .62, -1.08, .275), (s * .90, -1.08, .275)], .018, 6, 1).paint(mag), 'glow:.9')
    G.sign(suit, white, '#ffc0dc', kinds=('satin', 'gloss', 'glow:1.5'), at=(0, -1.12, .35))
    return G
