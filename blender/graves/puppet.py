"""Puppet: the costume trunk of a travelling theatre stands open, a warm light in it. A wooden hand lies over its rim; when a card falls in, the lid comes down."""
from grave import *


def build():
    G = Grave('puppet', '#ffb27a'); wine, deep, ivory, gold, wood = '#8f2450', '#3f1228', '#f2e6cc', '#d9a548', '#8a5a3a'; G.lamp = .85
    g = slab([(0, 0), (0, .07), (.018, .11), (.06, .125), (.32, .13)]); G.add(g.grad('#4a2c20', '#a06e48', 'z', 0, .13), 'wood')
    G.add(slab([(.075, .12), (.075, .138), (.11, .138), (.11, .12)], hole=0).paint(gold), 'metal')
    X, y0, y1, z0, z1 = .97, -.40, .76, .13, .52; yc, hy = (y0 + y1) / 2, (y1 - y0) / 2
    def box(k, z, r=.09, n=4):  # a rounded rectangle, k metres inside the trunk's wall
        a, b, q = X - k, hy - k, max(r - k, .02); return np.array([(sx * (a - q) + q * math.cos(t), yc + sy * (b - q) + q * math.sin(t), z) for sx, sy, s in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in (np.linspace(0, 1, n) + s) * math.pi / 2])
    G.add(forge._stitch([box(.03, z0), box(0, z0 + .04), box(0, z1 - .03), box(.012, z1), box(.07, z1), box(.075, z1 - .04), box(.085, .20)], False, 40).grad(deep, wine, 'z', .13, .46), 'satin')
    for z in (.185, .475): G.add(forge._stitch([box(-.004, z - .03), box(-.020, z - .022), box(-.020, z + .022), box(-.004, z + .03)], False, 40).paint(gold), 'metal')
    G.pool(.30, outline=[tuple(q[:2]) for q in box(.082, 0)])
    for x in (-.52, .52): G.add(block((.13, .03, .34), 1, .01, 1).move(x, y0 - .012, .33).paint('#c08a4a'), 'satin'); G.add(block((.10, .035, .09), 1, .012, 1).move(x, y0 - .032, .40).paint(gold), 'metal')
    for sx in (-1, 1):
        for sy in (y0, y1): G.add(ball((.075, .075, .075), 8, 6).move(sx * (X - .025), sy + (.025 if sy < 0 else -.025), .165).paint(gold), 'metal')
        G.add(tube([(sx * (X + .01), yc - .16, .38), (sx * (X + .07), yc - .13, .33), (sx * (X + .07), yc + .13, .33), (sx * (X + .01), yc + .16, .38)], .022, 6, 2).paint('#c08a4a'), 'satin')
    # the lid, built shut and then thrown open
    H, L, OPEN = (0, y1 - .01, z1 + .01), 2 * hy - .02, 122; t = np.linspace(0, 1, 13); G.node('lid', H, turn=(1, 0, 0, OPEN - 9), hop=(.012, 1), clear=True)
    out = np.stack([-L * t, .035 + .17 * np.sin(math.pi * t) ** .75], 1); inn = np.stack([-.05 - (L - .10) * t, .0 + .15 * np.sin(math.pi * t) ** .75], 1)[::-1]; pr = np.r_[out, inn]
    swing = lambda q: q.move(-H[0], -H[1], -H[2]).rot(x=-OPEN).move(*H)
    def shell(x0, x1, k=0.0): P = pr.copy(); P[:13, 1] += k; return forge._stitch([np.c_[np.full(len(P), x), P[:, 0] + H[1], P[:, 1] + H[2]] for x in (x0, x1)], True, 40)
    q = shell(-X, X); mid = (q.v[:, 2] - H[2]); q.paint(wine); idx = np.arange(len(q.v)) % len(pr) >= 13; q.tint('#f0b9b0', idx * 1.0); G.add(swing(q), 'satin', 'lid')
    for x in (-X, X): e = np.r_[out, [[-L, 0], [0, 0]]]; G.add(swing(forge._stitch([np.c_[np.full(len(e), x + d), e[:, 0] + H[1], e[:, 1] + H[2]] for d in (-.018, .018)], True, 30).paint(wine)), 'satin', 'lid')
    for x in (-.88, -.30, .30, .88): G.add(swing(shell(x - .045, x + .045, .014)).paint(gold), 'metal', 'lid')
    c = (0, H[1] - L / 2, H[2] + .125); s = [((.21 if i % 2 == 0 else .09) * math.sin(i * math.pi / 5), (.21 if i % 2 == 0 else .09) * math.cos(i * math.pi / 5)) for i in range(10)]; G.add(swing(extrude([(x, -z) for x, z in s], .03, .006).rot(x=90).move(*c)).paint('#ffd98a'), 'glow:.7', 'lid')
    # the hand: turned wood, a joint at every knuckle; it hangs over the front rim and does nothing
    hx, hy_ = .40, y0; G.add(tube([(hx - .10, .02, .36), (hx - .05, -.16, .50), (hx, hy_ + .06, .585)], [.075, .062, .058], 10, 3).paint(ivory), 'soft'); G.add(ball((.072, .06, .06), 10, 7).move(hx, hy_ + .05, .59).paint(gold), 'metal'); G.add(ball((.125, .10, .062), 12, 8).move(hx + .005, hy_ - .05, .585).paint(ivory), 'soft')
    for i, (dx, l) in enumerate(((-.095, .16), (-.03, .20), (.038, .19), (.10, .145))): a = [(hx + dx, hy_ - .12, .575), (hx + dx * 1.15, hy_ - .165, .50), (hx + dx * 1.2, hy_ - .16, .50 - l)]; G.add(tube(a[:2], .029, 8, 1).paint(ivory), 'soft'); G.add(ball(.032, 7, 5).move(*a[1]).paint(gold), 'metal'); G.add(tube(a[1:], [.028, .022], 8, 1).paint(ivory), 'soft')
    G.add(tube([(hx - .11, hy_ - .02, .60), (hx - .19, hy_ - .06, .575), (hx - .215, hy_ - .10, .50)], [.03, .028, .022], 8, 2).paint(ivory), 'soft')
    # a ball of string and a control cross on the front corners
    b = (-.78, -.98, .285); G.add(ball(.15, 16, 10).move(*b).paint('#e8cfa0'), 'soft')
    for i in range(5): r = ring(.150, .017, 22, 5); r.rot(x=36 * i + 12, y=52 * i); G.add(r.move(*b).paint('#fff0cf' if i % 2 else '#cfa566'), 'soft')
    G.add(tube([(-.66, -1.05, .17), (-.52, -1.14, .15), (-.40, -1.02, .15), (-.48, -.86, .15), (-.30, -.74, .15)], .015, 5, 4).paint('#fff0cf'), 'soft')
    for deg, l, z in ((28, .66, .165), (118, .42, .215)): G.add(block((l, .085, .05), 1, .016, 1).rot(z=deg).move(.77, -.96, z).paint(wood if deg < 90 else '#a8744a'), 'wood')
    for deg, l in ((28, .29), (208, .29), (118, .175), (298, .175)): G.add(ball(.028, 7, 5).move(.77 + l * math.cos(math.radians(deg)), -.96 + l * math.sin(math.radians(deg)), .20 if deg in (28, 208) else .25).paint(gold), 'metal')
    G.sign(wine, gold, '#ffdca0', kinds=('satin', 'metal', 'glow:1.4'))
    return G
