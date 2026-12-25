"""The relic of Arcane Rite: a living book that burns its runes. It lies open, one flame of violet light stands in its fold, and three rune stones circle it as fuel;
when the rule works they fall into the flame and it leaps up.
    /opt/blender-venv/bin/python blender/props/relic_magician.py     -> assets/props/relic_magician.glb, relic_magician_sheet.webp"""
from kit_magician import *

m = prop('relic_magician', 6000)
V0_, V1_, V2_, V3_ = '#150c2e', '#2f1a66', '#5a34b0', '#8a5ce0'
F0, F1, F2 = '#7a38ff', '#c89cff', '#fbf2ff'
W, H, T, HX, Z0 = .70, .52, .15, .075, .10
m.bone('book', (0, 0, 0), (0, 0, .3), 'root')
m.bone('cov.L', (HX, 0, Z0), (HX + .3, 0, Z0), 'book'); m.bone('cov.R', (-HX, 0, Z0), (-HX - .3, 0, Z0), 'book')
m.bone('leaf.L', (.05, 0, Z0 + .06), (.05, 0, Z0 + .4), 'book'); m.bone('leaf.R', (-.05, 0, Z0 + .06), (-.05, 0, Z0 + .4), 'book')
m.bone('flame', (0, 0, Z0 + .12), (0, 0, Z0 + .5), 'book')
ZR, RR = .80, .50
m.bone('orbit', (0, 0, ZR), (0, 0, ZR + .3), 'root')
PR = [A(RR * sin(2 * pi * i / 3), -RR * cos(2 * pi * i / 3), ZR) for i in range(3)]
for i, p in enumerate(PR):
    m.bone(f'rune{i}', p, p + A(0, 0, .2), 'orbit')


def cover(t):
    x = np.abs(t.wx) - HX; e = np.minimum(np.minimum(x, W - x), H + .09 - np.abs(t.wy)); out = t.n[:, 2] < -.3
    t.paint(t.ramp(np.hypot((x - W / 2) / W, t.wy / H), [(0, V3_), (.5, V2_), (1, V1_)]))
    gilt(t, t.band(e, .050, .022)); gilt(t, t.soft(.17 - np.abs(W - x) - np.abs(H + .09 - np.abs(t.wy)))); gilt(t, t.soft(.010 - e))
    star_sign(t, x - W / 2, t.wy, .20, out * 1.0)


def pagep(t):
    x, y = np.abs(t.wx) - HX, t.wy; top = smoothstep(t.n[:, 2], .3, .6)
    leaf_(t, .7 + .3 * smoothstep(x, 0, .3)); e = np.minimum(W - .11 - x, H - np.abs(y))
    r = np.hypot(x - .34, y)
    k = np.abs((((y + .02) / .105) % 1) - .5); t.paint('#5a4688', smoothstep(k, .30, .20) * smoothstep(np.abs(np.sin(x * 34 + np.floor((y + .02) / .105) * 2.1)), .10, .25) * t.soft(e - .09) * t.soft(r - .245) * top * .75)
    t.paint(t.ramp(r, [(0, V2_), (.21, V1_)]), t.soft(.215 - r) * top); star_sign(t, x - .34, y, .17, top); gilt(t, t.band(r, .215, .026) * top); gilt(t, t.band(e, .045, .016) * top)
    edges(t, t.wz, 1 - top, .040); t.paint(t.ramp(x, [(0, F1), (.10, '#d8b8f4'), (.24, C1)]), smoothstep(x, .24, .02) * .9 * top)


for q, b in ((1, 'cov.L'), (-1, 'cov.R')):
    g = block((W, 2 * H + .18, .055), bevel=.016, seg=1).use('bone'); g.sharp = 60; m.add(g.move(q * (HX + W / 2), 0, Z0 - .02).brush(cover), b)
    s = np.linspace(0, 1, 12); top = T * (1 - .72 * (1 - smoothstep(s, 0, .28)) ** 1.5) * (1 + .22 * sin(pi * s)) * (1 - .25 * s ** 3); y = np.linspace(-1, 1, 5) * H; X = q * (HX + .005 + s * (W - .11))
    g = sheet(np.stack(np.broadcast_arrays(X[None], y[:, None], (Z0 + .01 + top)[None]), -1), np.stack(np.broadcast_arrays(X[None], y[:, None], np.full((1, 12), Z0 + .005)), -1), False, None, 40, 'cloth'); g.p0 = g.v.copy(); m.add(g.brush(pagep), b)
    for f in (1, -1):                                                        # corners drawn out into short horns, like the big grimoire of the deck
        c = A(q * (HX + W - .03), f * (H + .06), Z0 - .02); m.add(tube([c, c + A(q * .07, f * .05, .01), c + A(q * .115, f * .115, .07)], [.055, .045, .003], 7, 3, sharp=180).use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), b)
    for i, (a0, a1, L) in enumerate(((74, 26, .60), (84, 50, .52))):            # two loose leaves on each side stand up in the heat
        v = np.linspace(0, 1, 9); a = np.radians(a0 + (a1 - a0) * v); xz = np.concatenate([[[0, 0]], np.cumsum(np.stack([cos(a[1:]), sin(a[1:])], 1) / 8, 0)]) * L; u = np.linspace(-1, 1, 6)
        P = np.stack(np.broadcast_arrays(q * (.05 + .015 * i + xz[:, 0])[:, None], u[None] * (H - .05) * (1 - .06 * v[:, None]) + .10 * v[:, None] ** 2, (Z0 + .07 + xz[:, 1])[:, None] + .05 * u[None] * v[:, None] ** 2), -1)

        def leafp(t):
            v = t.z; leaf_(t, .5 + .5 * v); k = np.abs(((t.z * 7) % 1) - .5); t.paint('#5a4688', smoothstep(k, .24, .14) * smoothstep(np.abs(np.sin(t.x * 30 + np.floor(t.z * 7) * 1.7)), .10, .25) * t.soft(.36 - np.abs(t.x)) * (v > .22) * (v < .86) * .7)
            gilt(t, t.soft(.035 - (1 - v) * .6)); t.paint(t.ramp(v, [(0, F1), (.35, C1)]), smoothstep(v, .35, .02) * .9)
        m.add(sheet(P - A(0, 0, .006), P + A(0, 0, .006), False, np.stack(np.broadcast_arrays(u[None] * H, v[:, None]), -1), 180).brush(leafp), f'leaf.{"L" if q > 0 else "R"}')
a = np.linspace(-pi / 2, pi / 2, 9); y = np.linspace(-H - .07, H + .07, 11); bp = lambda y: sum(np.exp(-((y - b) / .06) ** 4) for b in (-.36, 0, .36)) * .022
R_ = .105 + bp(y)[:, None]; mk = lambda R_: np.stack(np.broadcast_arrays(R_ * sin(a)[None], y[:, None], Z0 + .015 - .85 * R_ * cos(a)[None]), -1)
g = sheet(mk(R_), mk(R_ * .6), False, None, 180, 'bone'); g.p0 = g.v.copy(); m.add(g.brush(lambda t: (t.paint(V1_), [gilt(t, t.band(t.wy, b, .10)) for b in (-.36, 0, .36)])), 'book')

# the flame: three tongues that wind round each other, one light
for i in range(3):
    b = 2 * pi * i / 3 + .5; k = np.linspace(0, 1, 13); L = (.74, .56, .44)[i]; r = .085 * sin(pi * np.minimum(k * 1.05, 1)) ** .8 + .02 * k
    P = np.stack([r * cos(b + 3.4 * k), 1.5 * r * sin(b + 3.4 * k), Z0 + .08 + L * k], 1); w = (.105, .085, .070)[i] * np.maximum(sin(pi * np.clip(k ** .75 * .93 + .07, 0, 1)), 0) ** .9 + .003
    m.add(tube(P, np.stack([w, w], 1), 14, 1, sharp=180).use('glow:#ffffff').brush(lambda t, L=L: t.paint(t.ramp(t.z / L, [(0, F2), (.40, F2), (.70, F1), (1.0, F0)]))), 'flame')


def stone_(t):
    """A rune: dark stone, a gilt rim, one small constellation (the same on both sides)."""
    r = np.hypot(t.x, t.y); t.paint(t.ramp(r / .165, [(0, V1_), (.75, V0_)])); gilt(t, t.band(r, .140, .030)); gilt(t, 1.0 * (np.abs(t.n[:, 2]) < .5) * (r > .15))
    pts = [(-.075, -.03), (-.02, .055), (.045, .010), (.065, .070)]; d, _ = t._way(t.x, t.y, pts, False, 1); d2, _ = t._way(t.x, t.y, [(.045, .010), (.015, -.075)], False, 1)
    t.paint('#d9bcff', t.soft(.011 - np.minimum(d, d2)))
    for p in pts + [(.015, -.075)]:
        t.paint(F2, t.soft(.023 - np.hypot(t.x - p[0], t.y - p[1])))


for i, p in enumerate(PR):                                                  # they lean outwards, so that one reads them from above on every side
    g = lathe([(0, -.030), (.145, -.030), (.168, -.012), (.168, .012), (.145, .030), (0, .030)], 20, 1, 40).use('stone'); g.p0 = g.v.copy(); g = g.rot(38, 0, 0).rot(0, 0, math.degrees(2 * pi * i / 3)); m.add(g.move(*p).brush(stone_), f'rune{i}')

# ---------------------------------------------------------------- clips
OPEN = 14


def P_(o=OPEN, leaf=0, fl=(1, 1, 1), tw=0, orb=0, rr=1., rz=0., rs=1., sc=1., bz=0):
    P = {'book': dict(scale=(sc,) * 3, loc=(0, 0, bz)), 'cov.L': (0, -o, 0), 'cov.R': (0, o, 0), 'leaf.L': (0, leaf, 0), 'leaf.R': (0, -leaf, 0), 'flame': dict(scale=fl, rot=(0, 0, tw)), 'orbit': (0, 0, orb)}
    for i, p in enumerate(PR):
        P[f'rune{i}'] = dict(scale=(rs,) * 3, loc=(p[0] * (rr - 1), p[1] * (rr - 1), rz + p[2] * 0))
    return P


m.stance({})
O_ = .02
m.move('rise', 18, {0: P_(86, -40, (O_, O_, O_), 0, -110, .2, -.45, O_, O_, .35), 5: P_(86, -40, (O_, O_, O_), 0, -100, .2, -.45, O_, 1.06, 0), 7: P_(80, -30, (O_, O_, O_), 0, -80, .2, -.4, .05), 12: P_(2, 12, (1.15, 1.35, 1.15), 60, -26, 1.12, .06, 1.1), 18: P_()}, None, (), step=1)
N = 120
m.move('idle', N, {f: P_(OPEN + 2.5 * sin(2 * pi * f / N), 6 * sin(2 * pi * f / N + 1), (1 + .05 * sin(4 * pi * f / N), 1 + .09 * sin(4 * pi * f / N + .8), 1 + .05 * sin(4 * pi * f / N)), 14 * sin(2 * pi * f / N), -120 * f / N, 1, .035 * sin(2 * pi * f / N)) for f in range(0, N + 1, 5)}, None, (), loop=True, step=5)
m.move('work', 24, {0: P_(), 5: P_(OPEN - 6, -8, (.85, .75, .85), 0, -30, 1.16, .14), 9: P_(OPEN + 6, 8, (1.0, .9, 1.0), 40, -120, .22, -.05, .55), 10: P_(OPEN + 8, 10, (1.3, 1.2, 1.3), 60, -140, .1, -.12, O_), 13: P_(OPEN - 12, 26, (1.45, 1.42, 1.45), 100, -180, .1, -.1, O_), 16: P_(OPEN - 6, 14, (1.1, 1.12, 1.1), 60, -200, .5, .10, .5), 24: P_(orb=-240)}, None, (), step=1, hit=13)
if __name__ == '__main__':
    ship(m, 512, [('rise', 8), ('idle', 0), ('work', 8), ('work', 13)], 90, '0,0,.55', 1.7)
