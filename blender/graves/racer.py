"""Racer: a great tyre lies in its pit box. Five lime arms rest on its side; when a car comes in they swing over the middle and make the wheel."""
from grave import *


def build():
    G = Grave('racer', '#c8f03a'); lime, white, rubber = '#b8dc18', '#eef0ea', '#2a2e3a'; G.lamp = .75
    g = slab([(0, 0), (0, .08), (.018, .115), (.055, .13), (.32, .135)]); G.add(g.grad('#2a3042', '#4a5268', 'z', 0, .135), 'soft'); G.add(slab([(.085, .125), (.085, .143), (.15, .143), (.15, .125)], hole=0).paint(white), 'soft')
    # the tyre: a full round side, broad blocks of tread, one lime band
    tread = lambda a, z: 1 + .022 * (np.cos(a * 22) > -.35) * ((z > .19) & (z < .58))
    G.add(turned([(.74, .15), (.90, .135), (1.00, .17), (1.045, .24), (1.055, .36), (1.045, .50), (1.00, .59), (.93, .635), (.84, .640), (.76, .60), (.72, .54), (.715, .42), (.715, .30)], 66, wave=tread, sharp=55).grad('#1c202a', '#3a4052', 'z', .14, .62), 'soft')
    G.add(turned([(.985, .600), (.978, .620), (.930, .643), (.915, .632)], 40).paint(lime), 'satin')
    G.add(turned([(.735, .575), (.742, .612), (.715, .625), (.675, .60), (.665, .54), (.665, .34)], 40).grad('#7c869c', '#dfe4ec', 'z', .34, .62), 'metal'); G.pool(.46, .668)
    # the five arms of the wheel, lying on the side of the tyre
    G.node('arm', (*on(.715, 90, .655),), ring=5, turn=(1, 0, 0, 176), clear=True); y = C[1] + .715
    o = [(-.105, 0), (.105, 0), (.085, .16), (.060, .33), (-.060, .33), (-.085, .16)]; q = extrude(o, .045, .014, 1).rot(x=-90); q.move(0, y - .01, .672); 
    if q.v[:, 1].mean() < y: q.v[:, 1] = 2 * (y - .01) - q.v[:, 1]; q.f = [f[::-1] for f in q.f]
    G.add(q.paint(lime), 'satin', 'arm'); b = block((.055, .20, .012), 1, .004, 1).move(0, y + .16, .700); G.add(b.paint(white), 'satin', 'arm')
    b = block((.055, .20, .012), 1, .004, 1).move(0, y + .16, .644); G.add(b.paint(white), 'satin', 'arm'); G.add(ball(.052, 8, 5).move(0, y - .005, .668).paint('#dfe4ec'), 'metal', 'arm')
    # a small start light behind it
    for s in (-1, 1): G.add(tube([(s * .86, 1.16, .10), (s * .87, 1.17, .80), (s * .80, 1.17, 1.05), (s * .62, 1.17, 1.16)], [.055, .05, .048, .045], 8, 3).paint(white), 'satin')
    G.add(block((1.44, .15, .24), 1, .06, 3).move(0, 1.17, 1.18).paint(rubber), 'satin'); G.node('lamps', (0, 1.17, 1.18), size=1.06)
    for i in range(5): x = (i - 2) * .265; G.add(ring(.082, .016, 14, 5).rot(x=90).move(x, 1.092, 1.18).paint('#aab2c4'), 'metal'); G.add(ball((.070, .035, .070), 10, 6).move(x, 1.088, 1.18).paint('#ccf23c'), 'glow:1.4', 'lamps')
    # two cones at the front corners
    for i, s in enumerate((-1, 1)):
        c = (s * .86, -1.05); n = f'cone{i}'; G.node(n, (*c, .13), hop=(.10, 2), late=i * .3); G.add(block((.36, .36, .045), .96, .02, 1).move(*c, .155).paint(rubber), 'soft', n)
        G.add(turned([(.135, .17), (.105, .28)], 14, at=c).paint(lime), 'soft', n); G.add(turned([(.105, .28), (.075, .39)], 14, at=c).paint(white), 'soft', n); G.add(turned([(.075, .39), (.048, .49), (.035, .50), (1e-6, .505)], 14, at=c).paint(lime), 'soft', n)
    G.sign('#262b3a', lime, '#f0ffc0', kinds=('satin', 'satin', 'glow:1.5'), at=(0, -1.12, .35))
    return G
