"""Kitchen: a sandwich tin on a small board; a slice of toast in two halves falls shut over the crumbs, a pickle on a stick and a tomato stand by."""
from grave import *


def build():
    G = Grave('kitchen', '#ffb06a'); coral, deep, cream = '#e2583e', '#a83428', '#f0e0c0'
    # the board with a pale rim, and a checked cloth that hangs over its front
    g = slab([(0, 0), (0, .07), (.015, .11), (.05, .135), (.30, .14)]); G.add(g.grad('#8a5432', '#cc9258', 'z', 0, .13), 'wood')
    n = 8; w = 2.0 / n
    for i in range(n):
        for j in range(3): x, y = -1.0 + (i + .5) * w, -1.27 + j * .25; q = block((w, .25, .018), 1, .002, 1).move(x, y, .150); G.add(q.paint(('#f2e6d0', '#ec9c84', '#d85e48')[(i + j) % 2 + (i % 2) * (j % 2)]), 'soft')
    # the tin: a round box of enamel, a cream band, a rolled rim
    G.add(turned([(.80, .14), (.86, .17), (.875, .24), (.875, .50), (.90, .53), (.89, .57), (.84, .575), (.80, .54), (.78, .40), (.77, .28)], 44).grad(deep, coral, 'z', .14, .50), 'gloss'); G.add(turned([(.880, .29), (.892, .30), (.892, .41), (.880, .42)], 44).paint(cream), 'gloss'); G.pool(.40, .80)
    # the lid is a slice of toast cut in two, each half hinged at its own side
    co = lambda sx, sy, a0: [(.44 + .30 * math.cos(math.radians(a)), sy * .46 + .30 * math.sin(math.radians(a))) for a in np.linspace(a0, a0 + 90, 6)]
    P = np.array([(.012, -.76)] + co(1, -1, -90) + co(1, 1, 0) + [(.012, .76)]); I = np.array([(.055, -.66)] + [(x - .06, y * .87) for x, y in P[1:-1]] + [(.055, .66)]); h = (C[0] + .84, C[1], .60); up = 112
    crust = extrude(P, .13, .03).rot(x=-90); crust.v[:, 2] -= crust.v[:, 2].min(); crumb = extrude(I, .17, .02).rot(x=-90); crumb.v[:, 2] -= crumb.v[:, 2].mean() - .065
    G.node('toast', h, ring=2, clear=True, turn=(0, 1, 0, -up), sway=(0, 1, 0, 1.6, 4.2), hop=(.04, 2))
    for q, c0, c1, kind in ((crust, '#a85c28', '#dc9444', 'soft'), (crumb, '#ecc888', '#fbeac0', 'sand')): lo, hi = q.v[:, 2].min(), q.v[:, 2].max(); G.add(q.grad(c0, c1, 'z', lo, hi).move(C[0], C[1], .575).move(-h[0], -h[1], -h[2]).rot(y=up).move(*h), kind, 'toast')
    # what waits beside it: half a tomato, a pickle on a stick, a leaf of salad
    x, y = .86, -.92; G.node('tomato', (x, y, .15), hop=(.08, 2), late=.3); b = ball((.225, .225, .20), 18, 10).move(x, y, .335); G.add(b.grad('#a82820', '#ec5440', 'z', .15, .5), 'gloss', 'tomato')
    for i in range(5): G.add(leaf(.13, .06, .012, .008, .5, .5, 4).rot(x=8).rot(z=i * 72 + 10).move(x, y, .535).paint('#5ca040'), 'soft', 'tomato')
    x, y = -.86, -.90; G.node('pickle', (x, y, .15), sway=(0, 1, 0, 2.2, 3.4), hop=(.09, 2)); G.add(tube([(x - .20, y, .27), (x - .13, y, .25), (x, y, .245), (x + .13, y, .26), (x + .20, y, .285)], [.07, .115, .125, .115, .07], 12, 2).grad('#3c6c28', '#8cbc48', 'z', .14, .36), 'gloss', 'pickle'); G.add(tube([(x, y, .30), (x + .02, y, .80)], .018, 7, 1).paint('#e8c890'), 'satin', 'pickle'); G.add(ball(.052, 10, 7).move(x + .022, y, .83).paint(coral), 'gloss', 'pickle')
    G.sign('#c8442e', '#f4e2c0', '#fff6dc', kinds=('satin', 'satin', 'glow:1.3'))
    return G
