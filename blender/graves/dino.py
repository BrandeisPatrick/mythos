"""Dino: a tar pit in the ribs of a giant. The skull watches over it; when something sinks in, the ribs close like a hand."""
from grave import *


def build():
    G = Grave('dino', '#ffab3c'); G.lamp = .55; sand, brown, bone, dirt = '#b98a58', '#6b3d20', '#efe2c4', '#a8895e'
    g = slab([(0, 0), (0, .08), (.025, .13), (.09, .165), (.24, .18), (.34, .20), (.46, .20)], hole=.60); r = np.hypot(g.v[:, 0], (g.v[:, 1] - C[1]) * .85); G.add(g.grad('#5c3a20', sand, 'z', 0, .2), 'sand')
    # the rim of the pit, soft and wet towards the tar
    n = 30; a = np.linspace(0, T, n, endpoint=False); w = 1 + .05 * np.sin(a * 3 + 1) + .035 * np.sin(a * 5); E = lambda k, z: np.c_[C[0] + .80 * k * w * np.cos(a), C[1] - .02 + .92 * k * w * np.sin(a), np.full(n, z) + .014 * np.sin(a * 4)]
    p = forge._stitch([E(1.17, .17), E(1.12, .23), E(1.05, .285), E(.98, .29), E(.93, .255), E(.89, .19), E(.86, .12)], False, 60); p.grad('#22130b', '#c79c68', 'z', .16, .28); G.add(p, 'sand'); G.pool(.225, outline=E(.915, 0)[:, :2])
    # ribs, four on each side, on one hinge each
    def rib(s, y, k): # s: side, y: place along the pit, k: size
        P = [(s * .93, y, .10), (s * 1.07, y + .01, .42 * k), (s * 1.06, y + .02, .80 * k), (s * .86, y + .02, 1.08 * k), (s * .54, y + .01, 1.17 * k), (s * .30, y - .01, 1.10 * k)]; W = [(.095, .075), (.075, .055), (.085, .055), (.085, .05), (.07, .042), (.028, .022)]
        q = tube(P, W, 7, 3, up=(0, 1, 0)); q.grad('#7a5c3a', '#eadfc6', 'z', .1, .8); d = np.abs(q.v[:, 0]); q.tint('#fff6e0', .5 * smoothstep(-d, -.6, -.3)); return q
    for name, s in (('left', -1), ('right', 1)):
        G.node(name, (s * .95, .15, .18), turn=(0, 1, 0, -s * 21), sway=(0, 1, 0, -s * 1.6, 5.0))
        for y, k in ((-.60, .74), (-.20, .93), (.22, 1.0), (.62, .92)): G.add(rib(s, y, k), 'bone', name)
        for y in (-.60, -.20, .22, .62): G.add(ball((.13, .13, .085), 10, 4).move(s * .95, y, .19).paint('#8f6a42'), 'sand')
    # the skull: a brow, a long snout, dark hollows with a spark in them
    c = np.array((0, 1.08, .50)); parts = [ball((.34, .27, .24), 20, 12).move(0, .02, .05), tube([(0, -.02, .02), (0, -.30, -.02), (0, -.56, -.10), (0, -.70, -.15)], [(.26, .19), (.19, .15), (.205, .125), (.17, .10)], 14, 4), ball((.13, .13, .08), 12, 8).rot(y=-24).move(-.225, -.09, .235), ball((.13, .13, .08), 12, 8).rot(y=24).move(.225, -.09, .235), ball((.07, .16, .07), 10, 6).move(0, -.30, .14), ball((.10, .10, .16), 10, 7).move(-.30, .06, -.10), ball((.10, .10, .16), 10, 7).move(.30, .06, -.10)]
    k = fuse(parts, .024, 4, 1050); y = k.v[:, 1].copy(); z = k.v[:, 2].copy(); k.grad('#8c6638', '#ecd9ae', 'z', -.20, .20); k.rot(x=12).move(*c); G.node('skull', (0, 1.2, .5), turn=(1, 0, 0, 13), hop=(.03, 2), sway=(1, 0, 0, 1.2, 4.1)); G.add(k, 'bone', 'skull')
    put = lambda q: q.rot(x=12).move(*c)
    for s in (-1, 1):
        G.add(put(ball((.082, .085, .085), 10, 6).rot(z=s * 20).move(s * .165, -.215, .135)).paint('#1a0e07'), 'soft', 'skull'); G.add(put(ball(.036, 8, 5).move(s * .172, -.283, .185)).paint('#ffb23e'), 'glow:1.8', 'skull'); G.add(put(ball((.034, .055, .026), 8, 5).rot(x=-20, z=s * 12).move(s * .064, -.640, -.050)).paint('#1a0e07'), 'soft', 'skull')
        G.add(put(ball((.05, .085, .06), 8, 5).rot(z=s * 10).move(s * .168, -.415, .015)).paint('#3a2212'), 'soft', 'skull')
        for t, x in ((-.34, .185), (-.45, .20), (-.56, .195), (-.67, .165), (-.76, .075)): G.add(put(tube([(s * x, t, -.09), (s * (x + .035), t - .01, -.15), (s * (x + .015), t - .03, -.235)], [.036, .030, 0], 5, 1)).paint('#fff3d8'), 'bone', 'skull')
    for x, y, r in ((-.92, -1.02, .13), (-.70, -1.16, .075), (.90, -.98, .10)): G.add(ball((r, r * .85, r * .6), 12, 6).move(x, y, .17).paint(sand), 'sand')
    q = [(.52, -1.02, .20), (.70, -1.10, .215), (.92, -1.16, .20)]; G.add(tube(q, [.05, .028, .05], 7, 2).paint(bone), 'bone'); [G.add(ball(.052, 7, 5).move(q[i][0], q[i][1] + d, .205).paint(bone), 'bone') for i in (0, 2) for d in (-.03, .035)]
    G.sign('#7a5230', bone, '#ffc05a', kinds=('sand', 'bone', 'glow:1.5'), at=(0, -1.12, .35))
    return G
