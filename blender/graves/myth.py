"""Myth: a marble well full of sunlight. Twelve gold rays lie open round it like a sun; when something falls in, they fold over it and the sun sets."""
from grave import *


def build():
    G = Grave('myth', '#ffd978'); marble, shade, gold = '#efe6d6', '#b7a58c', '#e8ac34'; G.lamp = 1.1
    G.add(slab([(0, 0), (0, .07), (.015, .095), (.05, .10), (.14, .10), (.14, .17), (.155, .195), (.19, .20), (.40, .20)]).grad(shade, marble, 'z', 0, .2), 'marble')
    G.add(turned([(.92, .19), (.92, .25), (.89, .285), (.84, .30)], 48).paint(marble), 'marble')
    G.add(turned([(.80, .29), (.785, .34), (.785, .60), (.80, .64)], 72, wave=lambda a, z: 1 - .035 * (np.cos(a * 18) * .5 + .5) ** 2 * (.31 < z < .63)).grad(shade, marble, 'z', .29, .64), 'marble')
    G.add(turned([(.79, .285), (.835, .30), (.835, .325), (.79, .345)], 48).paint(gold), 'metal')
    G.add(turned([(.79, .63), (.88, .655), (.90, .69), (.89, .735), (.85, .75), (.71, .75), (.68, .73), (.665, .66), (.66, .55)], 48).paint(marble), 'marble'); G.add(turned([(.70, .745), (.70, .765), (.66, .768), (.645, .74), (.645, .68)], 48).paint(gold), 'metal'); G.pool(.585, .655)
    def ray_(L, w, z, tip): # a gold ray, thick along its middle, round at the end
        t = np.linspace(0, 1, 9); half = w * np.where(t < .28, .62 + .38 * np.sin(np.pi / 2 * t / .28), np.maximum(np.cos(np.pi / 2 * (t - .28) / .72), 0) ** .75); rows = []
        for q, h in zip(t, half): h = max(h, .012); c = (L * q, .055 * math.sin(math.pi * min(1, q * 1.1 + .12)) + .012); rows.append(np.array([(-h, -c[0], -.012), (-h * .5, -c[0], c[1] * .72), (0, -c[0], c[1]), (h * .5, -c[0], c[1] * .72), (h, -c[0], -.012), (0, -c[0], -.03)]))
        g = forge._stitch(rows, True, 60); g.rot(x=-tip); return g.move(C[0], C[1] - .74, z)
    G.node('ray', on(.74, -60, .775), ring=6, clear=True, turn=(math.cos(math.radians(30)), math.sin(math.radians(30)), 0, -136), wave=.0); G.add(around(ray_(.50, .150, .775, 20), 30).grad('#c98618', '#ffd46a', 'z', .77, .98), 'metal', 'ray')
    G.node('beam', (C[0], C[1] - .74, .775), ring=6, clear=True, turn=(1, 0, 0, -128), late=.5); G.add(ray_(.36, .115, .775, 26).grad('#f6d98a', '#fff3cf', 'z', .77, .95), 'metal', 'beam')
    for x in (-.80, .80):  # two bowls of light on short columns
        c = (x, -1.02); G.add(turned([(.155, .19), (.155, .24), (.115, .26), (.105, .42), (.14, .45), (.15, .47)], 18, at=c).grad(shade, marble, 'z', .19, .47), 'marble'); G.add(turned([(.10, .465), (.17, .52), (.185, .575), (.165, .585), (.14, .55)], 18, at=c).paint(gold), 'metal'); G.add(ball((.13, .13, .085), 14, 7).move(*c, .565).paint('#ffe9a8'), 'glow:1.3')
    G.sign('#7c5a26', gold, '#ffdf8a', kinds=('marble', 'metal', 'glow:1.5'), at=(0, -1.08, .37))
    return G
