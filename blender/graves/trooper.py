"""Trooper: a drop capsule sunk into scorched sand, its hatch open to the sky. Three doors fold in over who comes home; a pennant stands watch."""
from grave import *


def door(deg, r0=.86, z0=.56, long=.42, tilt=62, half=34):
    """One petal of the hatch, open: it leans outwards from the rim. Rows from the hinge to the tip."""
    s_, c_ = math.sin(math.radians(tilt)), math.cos(math.radians(tilt)); rows = []
    for u in np.linspace(0, 1, 7):
        h = half * (1 - .50 * u ** 1.5) * (1 if u < .99 else .86); bulge = .07 * math.sin(u * math.pi * .9); t = np.radians(deg + np.linspace(-h, h, 9)); a, b = [], []
        for d, l in ((.0, a), (.075, b)): r, z = r0 + u * long * s_ + (bulge + d) * c_, z0 + u * long * c_ - (bulge + d) * s_; l += [(C[0] + r * math.cos(q), C[1] + r * math.sin(q), z) for q in t]
        rows.append(np.array(a + b[::-1]))
    return forge._stitch(rows, True, 45), rows


def build():
    G = Grave('trooper', '#ffb84a'); olive, dark, bone, yellow = '#8a9440', '#4c5220', '#e6dabc', '#f0b41c'; G.lamp = .8
    g = slab([(0, 0), (0, .08), (.02, .12), (.06, .14), (.32, .15)]); G.add(g.grad('#6a5236', '#b08a58', 'z', 0, .15), 'sand')
    wave = lambda a, z: 1 + (.045 * np.sin(a * 3 + .6) + .03 * np.sin(a * 5 + 2)) * (z < .36)  # the sand it has pushed up
    G.add(turned([(1.10, .13), (1.08, .20), (1.02, .29), (.95, .33), (.86, .34)], 44, wave=wave).grad('#a07a4a', '#dcb480', 'z', .13, .34), 'sand')
    G.add(turned([(.98, .20), (.99, .36), (.97, .47), (.92, .55), (.86, .585)], 44).grad(dark, olive, 'z', .24, .58), 'soft')
    G.add(turned([(.975, .385), (1.005, .395), (1.0, .455), (.965, .465)], 44).paint(yellow), 'soft')
    G.add(turned([(.87, .575), (.86, .61), (.81, .625), (.76, .61), (.735, .57), (.73, .46), (.72, .36)], 44).grad('#26241c', '#5a5848', 'z', .36, .62), 'dull'); G.pool(.47, .728)
    G.add(turned([(.752, .612), (.748, .632), (.728, .626)], 44).paint('#ffc868'), 'glow:1.1')
    # three doors: olive outside, pale inside, a yellow edge; hinges between them
    G.node('door', (*on(.86, 90, .58),), ring=3, turn=(1, 0, 0, 138), clear=True); q, rows = door(90); q.paint(bone); m = np.r_[np.ones(9), np.zeros(9)]; inner = np.resize(m, len(q.v)); inner[126:] = .5; q.tint(olive, 1 - inner); G.add(q, 'soft', 'door')
    e = [np.array(r[4]) + (0, 0, .012) for r in rows[1:6]]; w = lambda k: [np.array(r[4 + k]) * .62 + np.array(r[4]) * .38 + (0, -.010, .016) for r in rows[1:6]]
    for k in (-3, 3): G.add(tube(w(k), .020, 6, 2).paint(yellow), 'soft', 'door')
    for d in (30, 150, 270): G.add(around(block((.34, .15, .16), .9, .04, 2).move(C[0], C[1] + .90, .60), d - 90).paint('#4a483c'), 'dull'); G.add(around(block((.16, .03, .05), 1, .01, 1).move(C[0], C[1] + .978, .61), d - 90).paint('#ffc868'), 'glow:1.3')
    # the pennant, planted at the back
    x, y = -.92, 1.02; G.add(tube([(x, y, .1), (x, y, 1.42)], [.030, .022], 8, 1).paint('#5a5848'), 'dull'); G.add(ball(.045, 10, 7).move(x, y, 1.44).paint(yellow), 'soft'); G.node('flag', (x, y, 1.2), sway=(0, 0, 1, 9, 3.6))
    n = 9; rows = []
    for i, u in enumerate(np.linspace(0, 1, n)): px = x + .03 + .62 * u; py = y - .035 * math.sin(u * 5.2) * (.3 + u); h = .19 * (1 - .55 * u); rows.append(np.array([(px, py - .012, 1.20 + h), (px, py - .012, 1.20 - h), (px, py + .012, 1.20 - h), (px, py + .012, 1.20 + h)]))
    f = forge._stitch(rows, True, 60); f.grad('#565e24', '#8a9440', 'z', 1.0, 1.4); G.add(f, 'soft', 'flag'); b = forge._stitch([np.array([(p[0][0], p[0][1] - .008, 1.2 + (p[0][2] - 1.2) * .30), (p[1][0], p[1][1] - .008, 1.2 + (p[1][2] - 1.2) * .30), (p[2][0], p[2][1] + .008, 1.2 + (p[2][2] - 1.2) * .30), (p[3][0], p[3][1] + .008, 1.2 + (p[3][2] - 1.2) * .30)]) for p in rows[:-1]], True, 60); G.add(b.paint(yellow), 'soft', 'flag')
    for s in (-1, 1): G.add(block((.46, .30, .15), .9, .045, 2).move(s * .76, -1.08, .215).paint('#c4b698'), 'stone'); G.add(block((.47, .31, .045), .97, .01, 1).move(s * .76, -1.08, .215).paint(yellow), 'soft')
    G.sign(dark, bone, '#ffd070', kinds=('soft', 'satin', 'glow:1.6'), at=(0, -1.12, .35))
    return G
