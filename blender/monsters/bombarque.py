"""Bombarque, Bomber of the Dawn Yard: one broad boomerang with a round belly that opens. Three engines, a bay with three lamps; in the attack it climbs, tips over
and lets three warm globes sail down."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from starship import *

m = Ship('bombarque', 'Bombarque, Bomber of the Dawn Yard', centre=(0, .1, 1.18), level=4, atk=1900, defense=1000, attribute='FIRE',
         lore='It carries three small suns and is gentle with every one of them, right up to the end. The crews say it hums on the way home.')

h = hull([(-.66, .30, 1.10, .22, .30), (-.25, .42, 1.12, .29, .42), (.25, .42, 1.17, .27, .40), (.72, .28, 1.25, .18, .22)], nose=.3, tail=.12, n=2.2, m=1.8, N=48, K=28, B=16)


def deck(t):
    on = (t.x > 0) * 1.
    vents(t, t.y - .40, t.x - .30, .11, 4, .038, on)
    d = rbox(t.y + .02, t.x + .34, .46, .36, .08) * (t.x < 0)              # the doors of the bay
    coat(t, t.soft(d) * (t.x < 0))
    seam(t, t.soft(.007 - np.abs(d)) * (t.x < 0) + t.band(t.z, 0, .014) * t.soft(d) * (t.x < 0))


m.put(h, art=livery(win=(-.22, .44, .135, .036, .074), frames=(.52,), spine=(-.4, .56, .19, .19), mark=(-.02, .34), extra=deck, coatfn=chevron(.98, 1.2, (.09,), .04)))
m.eye((0, -.50, 1.14), .29, pitch=22, lid=17, low=22, mood=14, stern=True, hood=.58)

# the boomerang
w = wing([(.22, -.06, 1.14), (.58, .10, 1.17), (.96, .38, 1.21), (1.22, .74, 1.33), (1.32, 1.02, 1.56), (1.35, 1.26, 1.82)],
         [(.36, .50), (.32, .36), (.25, .27), (.18, .19), (.13, .13), (.07, .07)], [.24, .17, .11, .08, .055, .035], tip=.12, N=50, K=18)
X, FRONT = (.22, .58, .96, 1.22, 1.35), (-.42, -.22, .13, .56, 1.1)


def span(t):
    pearl(t)
    x, y, see = flat(t, 'top')
    ax = np.abs(t.wx)
    e = t.wy - np.interp(ax, X, FRONT)   # metres behind the front edge
    coat(t, t.soft(t.wz - 1.42 + t.wy * .10))
    coat(t, t.soft(.020 - np.abs(t.wz - 1.34 + t.wy * .10)))
    coat(t, t.soft(.055 - e) * t.soft(1.2 - ax))
    seam(t, t.band(e, .055, .012), .5)
    b = np.interp(ax, X, (.30, .34, .54, .84, 1.3))
    seam(t, t.soft(.0065 - np.abs(t.wy - b)) * t.soft(1.0 - ax), .5)
    number(t, x - .90 * np.sign(x), y + .34, .19, '03', BLUE, on=see * t.soft(.26 - np.abs(ax - .90)))
    hatch(t, ax - .60, t.wy - .02, .12, .10, on=(t.z > 0) * 1.)


m.put(w, mirror=True, art=span)
m.engine((.56, .56, 1.25), .165, .56, mirror=True, nose=True)
m.gun((.80, .06, 1.17), .85, mirror=True)
m.engine((0, .76, 1.26), .17, .46)
# the bay: three lamps under the belly
bay = tube([(0, -.20, .70), (0, .26, .72)], [(.17, .07), (.17, .07)], 28, 8).use('metal').surface('smooth').paint(STEEL)


def bayart(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#5a6078'), (1, '#a9acbc')]))
    for q in (-.10, .03, .16):
        seam(t, t.band(t.wy, q + .065, .012))


m.put(bay, art=bayart)
for i, y in enumerate((-.12, .03, .18)):
    m.add(ball((.062, .055, .05), 18, 10).move(0, y, .655).use(GLOW).paint('#ffc060'), 'ship')
for i, x in enumerate((0, .55, -.55)):
    c = (0, -.12 + .15 * i, .52)
    m.bone(f'fx_bomb{i}', c, A(*c) + A(0, -.2, 0), 'root')
    for r, col, a in ((.20, '#ff8a2c', .28), (.145, '#ffb050', .6), (.09, '#fff0c8', .98)):
        m.add(ball(r, 20, 12).move(*c).use('fx').paint(col, alpha=a), f'fx_bomb{i}')
    m.halo(f'hit{i}', (x * 1.3, -5.7 - .35 * i, .75), .72, d=(0, 0, 1), c='#ffcf90', disc=.4)
    m.halo(f'wave{i}', (x * 1.3, -5.7 - .35 * i, .66), 1.05, d=(0, 0, 1), c='#ffa050', w=.05, a=.6)
m.bubble((1.62, 1.45, 1.0), (0, .18, 1.18))

m.stance({'ship': dict(rot=(-3, 0, 0))})
m.idle(100, 5, .06)
bomb = lambda i, f, x: {f'fx_bomb{i}': {f: dict(loc=(0, 0, .15), scale=HID), f + 3: dict(loc=(0, -.35, .05), scale=1.), f + 9: dict(loc=(x * .7, -3.1 - .25 * i, .62), scale=1.15),
                                       f + 15: dict(loc=(x * 1.3, -5.58 - .50 * i, .24), scale=1.3), f + 18: dict(loc=(x * 1.3, -5.58 - .50 * i, .22), scale=HID)}}
K = {12: {'ship': dict(rot=(-22, 30, -20), loc=(.10, .50, .42))}, 22: {'ship': dict(rot=(18, -8, 4), loc=(0, -.10, .55))}, 30: {'ship': dict(rot=(14, 0, 0), loc=(0, -.45, .48))},
     40: {'ship': dict(rot=(-6, 0, 0), loc=(0, -.30, .55))}, 54: {'ship': dict(rot=(-8, -10, 4), loc=(0, .16, .20))}}
for i, (f, x) in enumerate(((19, 0), (23, .55), (27, -.55))):
    for b, t in bomb(i, f, x).items():
        for fr, v in t.items():
            K.setdefault(fr, {})[b] = v
m.fly('attack', 74, K, jet={12: 1.5, 22: .6, 34: 1.6, 54: .8}, lid={12: 10, 22: 14, 36: -6, 56: 0}, look={12: (-6, 10), 22: (12, 0), 40: (12, 0), 58: (0, 0)},
      fxk={**{f'hit{i}': {33 + 4 * i: 0, 38 + 4 * i: 1, 46 + 4 * i: 1.2, 54 + 4 * i: 0} for i in range(3)}, **{f'wave{i}': {35 + 4 * i: 0, 43 + 4 * i: 1, 51 + 4 * i: 1.2, 58 + 4 * i: 0} for i in range(3)}}, hit=35)
m.guard(58)
m.arrive(56)

if __name__ == '__main__':
    m.finish(ao=.4, card=dict(clip='attack', frame=9, yaw=32, pitch=20, zoom=1.03, shift=(.055, -.03)))
