"""Undead: a mossy crypt with a skull on its headstone and two iron doors; cold fire burns below. The doors slam on whoever comes home."""
from grave import *


def build():
    G = Grave('undead', '#4fe0c8'); G.lamp = 1.2; stone, dark, iron, moss = '#7d9694', '#3c4f50', '#3a4548', '#4f7d4a'
    g = slab([(0, 0), (0, .08), (.02, .13), (.07, .155), (.32, .165)]); G.add(g.grad('#2b3a3c', '#5b7374', 'z', 0, .165), 'stone')
    y0, y1, z0, z1 = -.66, .94, .42, .80; top = lambda y: z0 + (z1 - z0) * (y - y0) / (y1 - y0); lean = math.atan2(z1 - z0, y1 - y0)
    def rr(hx, a, b, r, n=5): return np.array([(sx * (hx - r) + r * math.cos(t), (b - r if sy > 0 else a + r) + r * math.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for t in np.linspace(t0, t0 + 1, n) * math.pi / 2])
    O, I = lambda k: rr(.86 - k, y0 + k, y1 - k, .14), lambda k: rr(.50 + k, y0 + .22 - k, y1 - .20 + k, .06)
    at = lambda q, d: np.c_[q, [top(y) + d for _, y in q]]; flat = lambda q, z: np.c_[q, np.full(len(q), z)]
    rows = [flat(O(-.07), .15), flat(O(-.07), .235), flat(O(-.045), .26), flat(O(.02), .28), at(O(.02), -.13), at(O(-.03), -.09), at(O(-.045), -.05), at(O(-.03), -.012), at(O(.02), 0), at(I(.03), 0), at(I(0), -.03), at(I(0), -.32)]
    b = forge._stitch(rows, False, 50); G.add(b.grad(dark, stone, 'z', .15, .7), 'stone'); G.pool(lambda q: np.array([top(y) - .15 for _, y in q]), outline=I(-.002))
    # two leaves of iron, laid open to both sides
    for name, s in (('left', -1), ('right', 1)):
        L, w = (y1 - y0 - .46) / math.cos(lean), .515; o = [(0, 0), (w * .5, 0), (w, 0), (w, L * .5), (w, L), (w * .5, L), (0, L), (0, L * .5)]
        q = extrude([(x, y) for x, y in [(0, 0), (w, 0), (w, L), (0, L)]], .05, .012, 1).rot(x=-90); q.paint(iron); l = [(q, 'dull')]
        for y in (.16, L * .5, L - .16): l.append((block((w * .92, .085, .03), 1, .010, 1).move(w * .5, y, -.036).paint('#566468'), 'dull')); l.append((block((w * .92, .085, .03), 1, .010, 1).move(w * .5, y, .036).paint('#566468'), 'dull')); [l.append((ball((.026, .026, .02), 8, 4).move(x, y, .052).paint('#9fb0b0'), 'dull')) for x in (.09, w - .09)]
        l.append((ring(.075, .014, 16, 5).move(w * .72, L * .30, .06).paint('#b0914a'), 'metal')); hx, hy = s * .53, y0 + .23
        G.node(name, (hx, hy, top(hy) + .035), turn=(0, -s * math.cos(lean), -s * math.sin(lean), 157), late=.0 if s < 0 else .35, clear=True)
        for q, k in l:
            q.v[:, 0] *= s; q.f = q.f if s > 0 else [f[::-1] for f in q.f]; q.rot(y=-s * 23).rot(x=math.degrees(lean)).move(hx, hy, top(hy) + .035); G.add(q, k, name)
    # the headstone, a skull before it
    a = np.linspace(0, math.pi, 12); o = [(.50, -.36)] + [(.50 * math.cos(t), .20 + .44 * math.sin(t)) for t in a] + [(-.50, -.36)]
    G.add(extrude(o, .17, .035).rot(x=-7).move(0, 1.10, .80).grad(dark, '#8fa9a6', 'z', .5, 1.4), 'stone'); i = [(x * .80, z * .80 + .02) for x, z in o]; G.add(extrude(i, .04, .012).rot(x=-7).move(0, 1.02, .80).paint('#43585a'), 'stone')
    S = (0, .95, .98); sk = fuse([ball((.215, .20, .20), 18, 12).move(0, .03, .04), ball((.135, .13, .11), 14, 8).move(0, -.06, -.12), ball((.17, .10, .07), 12, 8).move(0, -.09, -.02)], .022, 4, 900); sk.move(*S).grad('#9c8f70', '#f0e8d0', 'z', S[2] - .2, S[2] + .15); G.add(sk, 'bone')
    for s in (-1, 1): G.add(ball((.056, .05, .062), 12, 8).rot(z=s * 14).move(S[0] + s * .082, S[1] - .170, S[2] - .005).paint('#0d1a1a'), 'soft'); G.add(ball(.026, 8, 5).move(S[0] + s * .080, S[1] - .212, S[2] - .005).paint('#8ffff0'), 'glow:2')
    G.add(plate([(-.022, -.03), (0, .03), (.022, -.03)], .02, .012, 1).move(S[0], S[1] - .20, S[2] - .085).paint('#10201f'), 'soft'); [G.add(block((.032, .03, .055), 1, .008, 1).move(S[0] + x, S[1] - .185 + abs(x) * .25, S[2] - .175).paint('#efe6ca'), 'bone') for x in (-.057, -.019, .019, .057)]
    # moss that has crept over the edges
    rnd = np.random.RandomState(3)
    for x, y, z, r in ((-.84, -.58, .40, .17), (.86, .62, .70, .20), (-.92, .30, .24, .19), (.44, 1.10, 1.30, .12), (.98, -1.06, .17, .20), (-1.0, .86, .18, .22), (-.42, 1.08, .62, .15)):
        q = ball(1, 12, 7); q.v *= (1 + .18 * np.sin(q.v[:, :1] * 5 + q.v[:, 1:2] * 4 + x * 9)); q.scale(r, r * .85, r * .42).move(x, y, z); G.add(q.grad('#1f3a2a', '#567f4e', 'z', z - r * .3, z + r * .42), 'moss')
    for x, h in ((-.70, .20), (-.88, .13), (.72, .15)):  # candles that burn cold
        c = (x, -1.10 if h > .14 else -.98); G.add(turned([(.075, .16), (.07, .19), (.066, .16 + h), (.05, .175 + h), (1e-6, .165 + h)], 12, at=c).paint('#d9dcc4'), 'soft'); G.add(tube([(*c, .17 + h), (*c, .215 + h), (*c, .29 + h)], [.022, .036, 0], 8, 3).paint('#7dfff0'), 'glow:1.8')
    G.sign('#4c6162', '#a9bcb8', '#8ffff0', kinds=('stone', 'dull', 'glow:1.8'))
    return G
