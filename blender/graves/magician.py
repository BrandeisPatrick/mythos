"""Magician: a font of violet marble that floats over its foot, a pool of night in it, and the gold rings of an astrolabe turning round it."""
from grave import *


def build():
    G = Grave('magician', '#a673ff'); gold, stone, pale = '#d9a441', '#4a2c86', '#8a5fd0'
    g = slab([(0, 0), (0, .08), (.02, .13), (.07, .155), (.30, .165)]); G.add(g.grad('#231542', '#3d2570', 'z', 0, .16), 'marble')
    G.add(slab([(.045, .13), (.04, .165), (.06, .185), (.085, .185), (.10, .16)], hole=0).paint(gold), 'metal')
    # the foot: a star of eight gold points under a low cone
    G.add(turned([(.74, .15), (.72, .20), (.52, .24), (.34, .31), (.24, .40), (.20, .42), (1e-6, .42)], 32).grad('#3a2370', pale, 'z', .15, .42), 'marble')
    G.add(turned([(.30, .345), (.335, .365), (.30, .39)], 28).paint(gold), 'metal')
    # the font, floating
    G.node('font', (*C, .5), bob=(.028, 4.6), hop=(.10, 1), late=0)
    b = turned([(1e-6, .47), (.14, .475), (.34, .52), (.56, .62), (.72, .76), (.80, .90), (.82, .965), (.80, 1.0), (.735, 1.0), (.70, .95), (.655, .84)], 44); b.grad('#2f1a63', pale, 'z', .47, 1.0); G.add(b, 'marble', 'font')
    G.add(turned([(.822, .925), (.865, .95), (.872, .985), (.84, 1.018), (.775, 1.025), (.735, 1.0)], 44).paint(gold), 'metal', 'font'); G.add(turned([(.60, .636), (.632, .652), (.625, .680)], 40).paint(gold), 'metal', 'font')
    for i in range(8):  # drops of gold round the belly
        a = i * 45 + 22.5; G.add(tube([on(.40, a, .545), on(.60, a, .655), on(.755, a, .84)], [.004, .034, .010], 7, 3).paint(gold), 'metal', 'font')
    G.add(ball(.075, 14, 8).move(*C, .455).paint('#c9a2ff'), 'glow:1.4', 'font'); G.pool(.90, .69, node='font')
    # the rings of the astrolabe: each a band with a planet on it
    def hoop(R, w, h, tilt, about, n=52): r = ring(R, 1, n, 8, section=[(-w, -h), (w, -h), (w * 1.5, 0), (w, h), (-w, h), (-w * 1.5, 0)]); r.rot(**{about: tilt}).move(*C, .80); return r
    G.node('outer', (*C, .80), spin=(0, 0, 1, 14), turn=(1, 0, 0, -16)); G.add(hoop(1.10, .026, .055, 16, 'x').paint('#e3b04c'), 'metal', 'outer')
    G.node('inner', (*C, .80), spin=(0, 0, 1, -21), turn=(0, 1, 0, 21)); G.add(hoop(.985, .022, .044, -21, 'y').paint('#c98f38'), 'metal', 'inner')
    def star_on(R, deg, tilt, about, r, col, kind, node):
        q = ball(r, 14, 8).move(R * math.cos(math.radians(deg)), R * math.sin(math.radians(deg)), 0).rot(**{about: tilt}).move(*C, .80); G.add(q.paint(col), kind, node)
    star_on(1.10, 235, 16, 'x', .125, '#7a45c8', 'gloss', 'outer'); star_on(1.10, 35, 16, 'x', .085, '#f4e2b0', 'metal', 'outer'); star_on(.985, 140, -21, 'y', .095, '#d8c2ff', 'glow:1.2', 'inner'); star_on(.985, 310, -21, 'y', .070, '#e6b24e', 'metal', 'inner')
    for x in (-.86, .86):  # two candle pillars of crystal on the front corners
        G.add(turned([(.13, .16), (.13, .20), (.085, .235), (.075, .30)], 14, at=(x, -1.06)).paint(gold), 'metal'); c = forge.crystal(.075, .34, 6, .45, .8, 3).move(x, -1.06, .27); c.sharp = 30; G.add(c.grad('#5a2fb0', '#e2ccff', 'z', .27, .6), 'glow:.9')
    G.sign('#2d1a58', gold, '#c9a2ff')
    return G
