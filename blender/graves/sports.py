"""Sports: a great cup on the winners' podium, hot from the match, steam in it. It takes what falls with a hop."""
from grave import *


def build():
    G = Grave('sports', '#ffb45a'); orange, white, gold = '#ef6c16', '#f6f1e8', '#eaa52e'
    g = slab([(0, 0), (0, .10), (.02, .15), (.05, .165), (.30, .17)]); G.add(g.paint(white), 'satin')
    G.add(slab([(.075, .16), (.075, .182), (.17, .182), (.17, .16)], hole=0).paint(orange), 'gloss')
    G.add(turned([(.96, .16), (.96, .27), (.935, .30), (.90, .31), (.70, .31), (1e-6, .31)], 44).grad('#c44c0a', '#ff8326', 'z', .16, .31), 'gloss'); G.add(turned([(.965, .195), (.975, .205), (.975, .245), (.965, .255)], 44).paint(white), 'satin')
    G.node('cup', (*C, .31), hop=(.17, 2), size=1.05, turn=(0, 1, 0, 5))
    G.add(turned([(.50, .31), (.50, .40), (.47, .43), (.40, .44), (1e-6, .44)], 32).grad('#1c1512', '#4a3a30', 'z', .31, .44), 'gloss', 'cup')
    G.add(turned([(.38, .435), (.37, .465), (.24, .50), (.14, .55), (.135, .58), (.20, .605), (.20, .635), (.15, .66)], 32).paint(gold), 'metal', 'cup')
    G.add(turned([(.15, .66), (.30, .68), (.48, .76), (.60, .89), (.66, 1.04), (.685, 1.21), (.72, 1.30), (.77, 1.335), (.775, 1.37), (.735, 1.395), (.675, 1.385), (.645, 1.33), (.625, 1.21), (.59, 1.08)], 48).paint(gold), 'metal', 'cup')
    G.add(turned([(.605, .885), (.634, .897), (.690, 1.04), (.708, 1.15), (.690, 1.165)], 48).paint(orange), 'gloss', 'cup')
    for r, z in ((.600, .880), (.686, 1.172)): G.add(ring(r + .012, .020, 44, 6).move(*C, z).paint('#ffd069'), 'metal', 'cup')
    for s in (-1, 1):  # two ears
        P = [(s * .69, C[1], 1.25), (s * .92, C[1], 1.37), (s * 1.13, C[1], 1.26), (s * 1.14, C[1], 1.03), (s * .95, C[1], .85), (s * .60, C[1], .90)]; G.add(tube(P, [(.05, .06), (.052, .07), (.058, .085), (.055, .075), (.045, .055), (.04, .05)], 10, 4, up=(0, 1, 0)).paint(gold), 'metal', 'cup')
    for d in (-90, -52, -128, 90):  # stars on the band
        o = [(( .115 if i % 2 == 0 else .052) * math.sin(i * math.pi / 5), (.115 if i % 2 == 0 else .052) * math.cos(i * math.pi / 5)) for i in range(10)]; q = extrude(o, .03, 0); q.v[:, 1] *= 1; q.rot(x=-16).move(C[0], C[1] - .682, 1.025); G.add(around(q, d + 90).paint(white), 'satin', 'cup')
    G.pool(1.19, .62, node='cup')
    for s in (-1, 1):  # the lower steps left and right, a whistle's worth of trim on them
        G.add(block((.50, .36, .13), .94, .035, 2).move(s * .80, -1.02, .235).paint(orange), 'gloss'); G.add(block((.36, .22, .02), 1, .008, 1).move(s * .80, -1.02, .305).paint(white), 'satin')
    G.sign('#c44c0a', gold, '#fff0c0', kinds=('gloss', 'metal', 'glow:1.5'), at=(0, -1.12, .35))
    return G
