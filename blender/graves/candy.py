"""Candy: a cake on a stand, syrup turning in its middle, under a glass dome that lifts for a guest and comes down again with a ring."""
from grave import *


def build():
    G = Grave('candy', '#ff8cc8'); pink, rose, cream, bis = '#ff9fc8', '#e8609c', '#fff3ea', '#d89a5a'; G.lamp = .9
    g = slab([(0, 0), (0, .05), (.012, .075), (.05, .085), (.30, .09)]); G.add(g.grad('#a9662e', bis, 'z', 0, .09), 'soft')
    # icing that runs over the edge of the biscuit
    A, n = arch(.02, 15), len(arch(.02, 15)); A = np.concatenate([A + (np.roll(A, -1, 0) - A) * t for t in (0, .5)], 1).reshape(-1, 2); n = len(A); s = np.cumsum(np.linalg.norm(A - np.roll(A, 1, 0), axis=1)); m = np.array(C); out = (A - m) / np.linalg.norm(A - m, axis=1, keepdims=True); d = .030 + .042 * np.maximum(0, np.sin(s * 9.2) + .3 * np.sin(s * 4.1))
    ring_ = lambda k, z: np.c_[A - out * k, np.broadcast_to(z, n)]; ic = forge._stitch([ring_(.0, .115 - d), ring_(-.022, .115 - d * .6), ring_(-.018, .135), ring_(.015, .165), ring_(.07, .175), np.c_[m + out * .4, np.full(n, .175)]], False, 180); G.add(ic.grad('#3a1a14', '#74402e', 'z', .05, .17), 'gloss')
    # the stand
    G.add(turned([(.50, .17), (.47, .20), (.26, .23), (.17, .28), (.16, .33), (.24, .38), (.5, .405)], 32).paint(cream), 'gloss')
    G.add(turned([(.50, .385), (1.02, .425), (1.045, .455), (1.02, .47), (.90, .45), (.60, .445)], 48, wave=lambda a, z: 1 + .035 * np.cos(a * 12) * (z > .41) * (z < .48)).paint(cream), 'gloss'); G.add(ring(.90, .014, 36, 4).move(*C, .455).paint(pink), 'gloss')
    # the cake: a ring of sponge, icing with noses, dollops of cream and cherries
    G.add(turned([(.84, .445), (.86, .50), (.855, .60), (.82, .66)], 40).grad('#c98a4e', '#f0c48a', 'z', .45, .66), 'sand')
    a = np.linspace(0, T, 50, endpoint=False); q = turned([(.872, .60), (.888, .625), (.88, .67), (.84, .715), (.76, .735), (.67, .715), (.625, .66), (.60, .56)], 50); k = len(q.v) // 50; w = .045 * np.maximum(0, np.sin(a * 11) + .35 * np.sin(a * 5 + 1)); q.v[:50, 2] -= w * 1.9; q.v[50:100, 2] -= w; G.add(q.grad(rose, '#ffb6d6', 'z', .5, .73), 'gloss'); G.pool(.60, .625)
    G.node('dollop', on(.755, 67.5, .72), ring=8); c = on(.755, 67.5, .0); G.add(turned([(.098, .705), (.112, .735), (.10, .77), (.075, .79), (.078, .81), (.06, .835), (.035, .85), (.022, .88), (1e-6, .895)], 10, at=c[:2], wave=lambda a, z: 1 + .07 * np.cos(a * 5 + z * 40)).paint('#fffaf4'), 'soft', 'dollop')
    G.node('cherry', on(.755, 45, .72), ring=8); c = on(.755, 45, .765); G.add(ball(.060, 9, 6).move(*c).paint('#c81838'), 'gloss', 'cherry')
    # the dome
    G.node('dome', (*C, .46), lift=(0, -.10, .46), hop=(.07, 2)); R, H = .985, .82; pr = [(R, .47), (R, .60)] + [(R * math.cos(t) ** .75, .60 + (H - .14) * math.sin(t)) for t in np.linspace(.15, math.pi / 2, 9)[:-1]] + [(1e-6, .46 + H)]; G.add(turned(pr, 28).paint('#fff0f8'), 'glass', 'dome')
    G.add(ring(R, .022, 36, 6).move(*C, .478).paint('#ffe3ef'), 'gloss', 'dome'); G.add(turned([(.055, .455 + H), (.045, .485 + H), (.075, .525 + H), (.085, .565 + H), (.06, .605 + H), (1e-6, .62 + H)], 12).paint(pink), 'gloss', 'dome')
    for x, y, r, col in ((-.82, -1.04, .13, '#ff7ab4'), (.80, -1.08, .12, '#8fe0d0'), (1.0, -.82, .085, '#ffe08a'), (-.98, -.78, .08, '#b9a2ff')): # sweets
        G.add(ball((r, r, r * .78), 12, 7).move(x, y, .175 + r * .7).paint(col), 'gloss')
    G.sign('#d64d8c', cream, '#ffd0ea', kinds=('gloss', 'gloss', 'glow:1.4'))
    return G
