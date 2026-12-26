"""Racer: a pit bay for racers that fly. A great hover ring floats over its lit socket; five lime arms rest on it and swing over the middle when one comes home."""
from grave import *


def build():
    G = Grave('racer', '#c8f03a'); lime, white, rubber = '#b8dc18', '#eef0ea', '#2a2e3a'; G.lamp = .75
    g = slab([(0, 0), (0, .08), (.018, .115), (.055, .13), (.32, .135)]); G.add(g.grad('#2a3042', '#4a5268', 'z', 0, .135), 'soft'); G.add(slab([(.085, .125), (.085, .143), (.15, .143), (.15, .125)], hole=0).paint(white), 'soft')
    # the hover ring: a smooth white shell over a dark socket, light in the gap between them
    G.add(turned([(.98, .13), (.97, .19), (.90, .225), (.72, .23)], 36).grad('#1c202a', '#3a4052', 'z', .13, .23), 'soft'); G.add(turned([(.86, .228), (.875, .245), (.875, .285), (.86, .30)], 36).paint('#c8f03a'), 'glow:1.5')
    G.add(turned([(.74, .30), (.90, .285), (1.00, .315), (1.06, .39), (1.06, .47), (1.01, .56), (.93, .625), (.84, .640), (.76, .60), (.72, .54), (.715, .42), (.715, .30)], 46, sharp=60).grad('#aeb8cc', '#f6f8f4', 'z', .29, .56), 'satin')
    G.add(turned([(1.058, .40), (1.075, .41), (1.075, .455), (1.058, .465)], 36).paint(rubber), 'satin')
    G.add(turned([(.985, .600), (.978, .620), (.930, .643), (.915, .632)], 40).paint(lime), 'satin')
    G.add(turned([(.735, .575), (.742, .612), (.715, .625), (.675, .60), (.665, .54), (.665, .34)], 40).grad('#7c869c', '#dfe4ec', 'z', .34, .62), 'metal'); G.pool(.46, .668)
    # the five arms of the wheel, lying on the side of the tyre
    G.node('arm', (*on(.715, 90, .655),), ring=5, turn=(1, 0, 0, 176), clear=True); y = C[1] + .715
    o = [(-.105, 0), (.105, 0), (.085, .16), (.060, .33), (-.060, .33), (-.085, .16)]; q = extrude(o, .045, .014, 1).rot(x=-90); q.move(0, y - .01, .672); 
    if q.v[:, 1].mean() < y: q.v[:, 1] = 2 * (y - .01) - q.v[:, 1]; q.f = [f[::-1] for f in q.f]
    G.add(q.paint(lime), 'satin', 'arm'); b = block((.055, .20, .012), 1, .004, 1).move(0, y + .16, .700); G.add(b.paint(white), 'satin', 'arm')
    b = block((.055, .20, .012), 1, .004, 1).move(0, y + .16, .644); G.add(b.paint(white), 'satin', 'arm'); G.add(ball(.052, 8, 5).move(0, y - .005, .668).paint('#dfe4ec'), 'metal', 'arm')
    # a small start light behind it, on the arch of the bay
    for s in (-1, 1): G.add(tube([(s * .86, 1.16, .10), (s * .87, 1.17, .80), (s * .80, 1.17, 1.05), (s * .62, 1.17, 1.16)], [.055, .05, .048, .045], 8, 3).paint(white), 'satin')
    G.add(block((1.44, .15, .24), 1, .06, 3).move(0, 1.17, 1.18).paint(rubber), 'satin'); G.node('lamps', (0, 1.17, 1.18), size=1.06)
    for i in range(5): x = (i - 2) * .265; G.add(ring(.082, .016, 14, 5).rot(x=90).move(x, 1.092, 1.18).paint('#aab2c4'), 'metal'); G.add(ball((.070, .035, .070), 10, 6).move(x, 1.088, 1.18).paint('#ccf23c'), 'glow:1.4', 'lamps')
    # two small spare rings hover at the front corners
    for i, s in enumerate((-1, 1)):
        c = (s * .84, -1.03); n = f'spare{i}'; G.add(turned([(.19, .13), (.18, .175), (.12, .19), (1e-6, .19)], 18, at=c).paint(rubber), 'satin'); G.add(turned([(.10, .188), (.09, .20), (1e-6, .20)], 14, at=c).paint('#c8f03a'), 'glow:1.2')
        G.node(n, (*c, .32), bob=(.025, 2.8 + .5 * i), hop=(.08, 2), late=i * .3); G.add(ring(.135, .042, 20, 8).move(*c, .32).paint(white), 'satin', n)
    G.sign('#262b3a', lime, '#f0ffc0', kinds=('satin', 'satin', 'glow:1.5'), at=(0, -1.12, .35))
    return G
