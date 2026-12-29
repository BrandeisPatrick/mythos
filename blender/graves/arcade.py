"""Arcade: a cabinet laid on its back. The fallen drop through its screen, the stick jerks, the buttons go down: game over."""
from grave import *

HEART = ('.XX.XX.', 'XXXXXXX', 'XXXXXXX', '.XXXXX.', '..XXX..', '...X...')


def build():
    G = Grave('arcade', '#ff5ad0'); cyan, deep, ink, pink = '#35d0f2', '#1388b4', '#171433', '#ff4fc0'; G.lamp = .8
    g = slab([(0, 0), (0, .08), (.018, .12), (.055, .135), (.32, .14)]); G.add(g.grad('#0f0d26', '#2c2760', 'z', 0, .14), 'satin'); G.add(slab([(.06, .13), (.06, .15), (.085, .15), (.085, .13)], hole=.6).paint(pink), 'glow:1.0')
    y0, y1, z0, z1 = -.56, .98, .42, .74; top = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0); lean = math.degrees(math.atan2(z1 - z0, y1 - y0))
    def rr(hx, a, b, r, n=5): return np.array([(sx * (hx - r) + r * math.cos(t), (b - r if sy > 0 else a + r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in np.linspace(t0, t0 + 1, n) * math.pi / 2])
    at = lambda q, d: np.c_[q, [top(y) + d for _, y in q]]; I = lambda k: rr(.66 + k, y0 + .19 - k, y1 - .22 + k, .12 + k * .5)
    # the bezel round the screen, two tubes of light in it
    O = rr(.90, y0, y1, .05); G.add(forge._stitch([np.c_[O, np.full(len(O), .13)], at(O, -.02), at(rr(.88, y0 + .02, y1 - .02, .05), 0), at(I(.075), 0), at(I(.055), -.022), at(I(.02), -.03), at(I(0), -.05), at(I(0), -.20)], False, 40).grad('#141128', '#37327a', 'z', .2, .7), 'satin')
    def loop(k, d, r, col, power): q = at(I(k), d); q = np.vstack([q, q[:1]]); G.add(tube(q, r, 6, 1, cap='none').paint(col), f'glow:{power}')
    loop(.092, .010, .022, pink, 1.7); loop(.140, .008, .012, '#7ff0ff', 1.3); G.pool(lambda q: np.array([top(y) - .07 for _, y in q]), outline=I(-.002))
    # the sides, one thick curve each
    S = [(-1.20, .13), (-1.24, .26), (-1.20, .36), (-1.02, .42), (-.72, .47), (-.40, .58), (.10, .69), (.60, .82), (.86, .98), (.98, 1.16), (1.12, 1.22), (1.25, 1.17), (1.28, 1.02), (1.24, .60), (1.20, .13)]
    for s in (-1, 1):
        q = extrude(spline(S, 2), .155, .035, 1); q.rot(z=90).move(s * .985, 0, 0); q.grad(deep, cyan, 'z', .15, .9); G.add(q, 'gloss'); w = [(s * 1.066, y, z - .115) for y, z in S[3:10]]; G.add(tube(w, .024, 6, 3).paint('#ffe14a'), 'glow:.9')
    # the head, with the heart of the deck in lights
    H = [(.92, .60), (.86, .86), (.93, 1.06), (1.04, 1.13), (1.17, 1.10), (1.21, .98), (1.20, .60)]; q = extrude(H, 1.84, .03, 2); q.rot(z=90); G.add(q.grad(deep, '#4fdcf8', 'z', .6, 1.1), 'gloss')
    G.node('head', (0, .9, .95), size=1.10, hop=(.04, 2)); n = np.array((0, -math.cos(math.radians(20)), math.sin(math.radians(20)))); m = np.array((0, .885, .95)); u = np.array((0, math.sin(math.radians(20)), math.cos(math.radians(20))))
    for r, row in enumerate(HEART):
        for c, ch in enumerate(row):
            if ch == 'X': p = m + n * .045 + np.array(((c - 3) * .062, 0, 0)) + u * (2.6 - r) * .062; q = block((.052, .05, .052), .92, 0); q.rot(x=-20).move(*p); G.add(q.paint('#ff6ad0' if r > 1 or c not in (1,) else '#ffd6f4'), 'glow:1.7', 'head')
    for s in (-1, 1): G.add(ring(.085, .018, 18, 6).rot(x=70).move(s * .52, .885, .95).paint('#ffe14a'), 'glow:1.1')
    # the desk: stick and buttons
    D = [(-1.22, .13), (-1.22, .22), (-1.17, .27), (-.60, .40), (-.55, .40), (-.55, .13)]; q = extrude(D, 1.84, .022, 1); q.rot(z=90); G.add(q.grad('#1a9cc8', '#5fe2fa', 'z', .13, .4), 'gloss'); dz = lambda y: .27 + (y + 1.17) * .228
    b = (-.62, -.86); G.add(turned([(.135, dz(b[1]) - .02), (.13, dz(b[1]) + .035), (.10, dz(b[1]) + .05), (.05, dz(b[1]) + .055)], 20, at=b).paint(ink), 'satin'); G.node('stick', (*b, dz(b[1]) + .03), turn=(1, .6, 0, 30), sway=(0, 1, 0, 3, 3.3)); G.add(tube([(*b, dz(b[1])), (*b, dz(b[1]) + .20)], .030, 9, 1).paint('#d8deea'), 'metal', 'stick'); G.add(ball(.098, 18, 11).move(*b, dz(b[1]) + .27).paint('#f0284a'), 'gloss', 'stick')
    for i, (x, y, col) in enumerate(((.44, -.93, '#ffd93a'), (.66, -.80, '#ff4fa8'), (.76, -1.02, '#6af07a'))):
        z = dz(y); G.add(turned([(.105, z - .02), (.105, z + .022), (.085, z + .03)], 18, at=(x, y)).paint(ink), 'satin'); G.node(f'key{i}', (x, y, z), move=(0, 0, -.035), late=i * .3); G.add(turned([(.076, z), (.076, z + .05), (.06, z + .066), (1e-6, z + .07)], 16, at=(x, y)).paint(col), 'glow:.55', f'key{i}')
    G.sign('#1a1740', '#dff8ff', pink, kinds=('satin', 'gloss', 'glow:1.7'), at=(0, -1.13, .42), k=1.15)
    return G
