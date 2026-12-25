"""Mantamelt: a grilled cheese sandwich turned on its corner is the outline of a manta ray. Two toasts, and the cheese runs out at the trailing edge."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('mantamelt', 'Mantamelt, the Molten Glide', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail'], attribute='WIND', type='Beast', level=5,
            atk=2200, defense=1700, accent='#ff6a4d', range='melee', reach=3.6,
            lore='It rises when the edges turn gold and not one breath sooner. Whoever stands under it is warm for the last time.')
Zm = 1.45
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .1, Zm), (0, .1, Zm + .3), 'root')
SPAN, LIFT = 1.62, .52
lift = lambda x: LIFT * (np.abs(x) / SPAN) ** 1.7
SETS = ('a', 'b', 'c')                                                           # lower toast, cheese, upper toast: each with its own back and wings
for i, q in enumerate(SETS):
    z = Zm + .10 * i
    m.bone(q, (0, .35, z), (0, -.35, z), 'hips' if i == 0 else SETS[i - 1])
    m.bone(q + 'w1.L', (.35, .05, z + lift(.35)), (.95, .08, z + lift(.95)), q)
    m.bone(q + 'w2.L', (.95, .08, z + lift(.95)), (SPAN, .16, z + lift(SPAN)), q + 'w1.L')
m.bone('tie', (0, -.60, Zm + .1), (0, -.90, Zm + .1), 'a')
m.bone('head', (0, -.70, Zm), (0, -1.15, Zm), 'a')
EY = np.array((.335, -.97, Zm + .155))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
m.chain('horn', [(.24, -1.10, Zm - .02), (.33, -1.38, Zm - .06), (.22, -1.62, Zm - .02)], 'head', '.L')
m.chain('tail', [(0, .75, Zm), (0, 1.10, Zm + .02), (0, 1.50, Zm + .10), (0, 1.92, Zm + .26), (0, 2.34, Zm + .52)], 'a')
m.mirror_bones()
m.bone('fx_burst', (0, -3.1, .9), (0, -3.1, 1.3), 'root')
m.bone('fx_ring', (0, -3.1, .02), (0, -3.1, .4), 'root')
m.bone('fx_ward', (0, -2.0, 1.4), (0, -2.0, 1.9), 'root')

o = even(np.array(spline(np.array([(0, -1.02), (.18, -.95), (.62, -.60), (1.10, -.20), (1.50, .06), (SPAN, .16), (1.50, .27), (1.02, .42), (.55, .66), (.20, .93), (0, 1.0),
                                   (-.20, .93), (-.55, .66), (-1.02, .42), (-1.50, .27), (-SPAN, .16), (-1.50, .06), (-1.10, -.20), (-.62, -.60), (-.18, -.95), (0, -1.02)]), 8))[:-1], 104)
up_ = lambda g, z: g.warp(lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], lift(v[:, 0]) + z], 1))


def slice_(h, r):
    a = np.linspace(.15, 1.5, 3)
    p = [(0, 0, h)] + [(k, 0, h) for k in (.22, .44, .64, .80)] + [(.93, -r * .4, h)] + [(1, -r + r * math.sin(q), h - r + r * math.cos(q)) for q in a]
    p += [(1, -r + r * math.cos(q), r - r * math.sin(q)) for q in np.linspace(.07, 1.42, 3)] + [(.93, -r * .4, 0)] + [(k, 0, 0) for k in (.80, .64, .44, .22)] + [(0, 0, 0)]
    return slab(o, p)


def grilled(top):
    def fn(t):
        q, _ = t._way(t.x, t.y, o, True, 1)
        face = smoothstep(np.abs(t.n[:, 2]), .45, .7)
        crust(t, 1 - face, 1.2, 4, up=t.n[:, 2] * .5 + .05, dust=0)
        crumb(t, face, 4, 1.6, '#f4c678')
        t.paint('#dc9340', face * smoothstep(t.noise(.45, 6, 3), -.4, .7) * .65)
        t.paint('#b5642a', face * smoothstep(t.noise(.45, 6, 3), .35, 1.1) * .5)
        if top:                                                                   # the bars of the grill run along the wings, like the marks of a ray
            v = t.y + .62 * np.abs(t.x) * .55
            g = t.stripes(v, .235, .30, .018, .4, 3, .016) * face * t.soft(q - .13, .04) * t.soft(np.abs(t.x) - .10, .05)
            t.shade(.25, t.stripes(v, .235, .46, .018, .4, 3, .03) * face * t.soft(q - .11, .05), BURNT)
            t.paint('#6e3013', g * .88).raise_(-.012, g)
            t.light(.35, t.band(q, .075, .05, .02) * face, '#ffe6a4')
        t.paint(t.ramp(q, [(0, '#8f4818'), (.05, '#bd6c2c')]), face * t.soft(.045 - q, .015))
        t.shade(.4, t.hollow, BURNT)
    return fn


B_ = lambda q: [q, q + 'w1.L', q + 'w2.L', q + 'w1.R', q + 'w2.R']
m.add(up_(matt(slice_(.15, .06), grilled(False)), Zm - .07), bones=B_('a'), power=5)
R = np.hypot(*o.T).max()
an = np.arctan2(o[:, 1], o[:, 0])
aft = smoothstep(o[:, 1], .10, .45)                                              # it runs out behind, hardly in front
dr_ = drips(21, 0, (.04, .40), .070, 8)(an % (2 * np.pi))
ch = melt(o * .985, [(0, .02), (R * .3, .02), (R * .55, .02), (R * .8, .02), (R * .965, .015), (R, -.03), (R * 1.0, -.14), (R * .985, -.55)], R * 1.0 + .03 + aft * (.05 + dr_) + (1 - aft) * dr_ * .22, .055, rows=14)
m.add(up_(ch, Zm + .085), bones=B_('b'), power=5)
m.add(up_(matt(slice_(.15, .06), grilled(True)), Zm + .125), bones=B_('c'), power=5)

# the ray itself: belly, head with its two horns, tail
belly = lambda t: smoothstep(-t.n[:, 2], -.05, .35)
sk = skin_(.6, 1.9, belly=belly)


def under(t):
    sk(t)
    for s in (-1, 1):
        for i in range(4):
            g = t.line([(s * (.13 + .02 * i), -.34 + .15 * i), (s * (.24 + .02 * i), -.38 + .15 * i), (s * (.33 + .01 * i), -.34 + .15 * i)], .030, 'top', on=(t.wx, t.wy, t.wz)) * 0
            d = np.hypot((np.abs(t.wx) - .26) * .32, t.wy + .32 - .16 * i - (np.abs(t.wx) - .26) ** 2)
            t.shade(.30, t.soft(.020 - d, .008) * (t.n[:, 2] < -.3), CORAL).raise_(-.008, t.soft(.020 - d, .008) * (t.n[:, 2] < -.3))


bd = ball((.52, .80, .20), 30, 14).move(0, -.02, Zm - .08)
m.add(satin(bd, under), 'a')
hd = fuse([ball((.40, .40, .20), 28, 16).move(0, -.86, Zm + .02), ball((.32, .20, .145), 24, 12).move(0, -1.12, Zm), ball((.14, .15, .13), 14, 10).move(.30, -.92, Zm + .11), ball((.14, .15, .13), 14, 10).move(-.30, -.92, Zm + .11)], .035, 7, 2800)


def face(t):
    sk(t)
    x = np.abs(t.wx)
    l = t.band(t.wz, Zm - .015 + .30 * x ** 2, .030, .006) * t.soft(-t.wy - 1.02, .04) * t.soft(.34 - x, .02)
    t.paint('#6e1420', l).raise_(-.012, l)
    for s in (-1, 1):
        n = t.soft(.020 - np.hypot(t.wx - s * .07, t.wz - Zm - .062), .005) * t.soft(-t.wy - 1.1, .03)
        t.paint('#6e1420', n)


m.add(satin(hd, face), 'head')
eye(m, 'head', 'lids', EY, .130, (.50, -1, -.02), 20, skin_(1.0, 1.75), open_=26)
hn = tube([(.17, -1.00, Zm - .01), (.25, -1.14, Zm - .03), (.345, -1.36, Zm - .06), (.30, -1.56, Zm - .05), (.18, -1.68, Zm)], [(.10, .10), (.06, .115), (.042, .115), (.032, .08), (0, 0)], 16, 5, sharp=180)
m.add(satin(hn, skin_(.6, 1.9, belly=lambda t: smoothstep(-t.n[:, 2], .3, .7) * .8)), bones=['head', 'horn1.L', 'horn2.L'], power=5, mirror=True)
tl = tube([(0, .55, Zm - .06), (0, .80, Zm - .02), (0, 1.10, Zm + .02), (0, 1.50, Zm + .10), (0, 1.92, Zm + .26), (0, 2.20, Zm + .42), (0, 2.42, Zm + .58)], [.17, .13, .095, .070, .055, .062, 0], 16, 5, sharp=180)


def tail_(t):
    skin_(.6, 1.9, belly=lambda t: smoothstep(-t.n[:, 2], .3, .7) * .8)(t)
    c = t.edge(t.wy, 1.52, .008, .05, .10, 3)                                       # its end was dipped in the cheese
    t.paint(t.ramp(t.n[:, 2], [(-1, '#f0a020'), (.5, CHEESE), (1, '#ffe07a')]), c).raise_(.016, t.edge(t.wy, 1.52, .02, .05, .10, 3))
    t.shade(.4, t.band(t.wy, 1.50, .05, .02) * (1 - c), WINE)


m.add(satin(tl, tail_), bones=['tail1', 'tail2', 'tail3', 'tail4'], power=5)
# the cloth: a kerchief round the neck, over the upper toast's nose
a_ = np.linspace(0, 2 * np.pi, 25)
kc = tube([(math.sin(q) * .44, -.60 + .10 * math.cos(q), Zm + .075 + math.cos(q) * .285) for q in a_], [(.030, .095)] * 25, 10, 2, cap='none', up=(0, 1, 0), sharp=180)
m.add(matt(kc, lambda t: (gingham(t, t.z, t.wy + .02, .075), t.shade(.4, t.hollow, WINE))), 'tie')
m.add(knot(.14).rot(-90, 0, 0).rot(0, 0, 0).move(.0, -.38, Zm + .385), 'tie')

crumbs(m, 'fx_burst', (0, -3.1, .9), 18, 1.25, .10, (CHEESE, '#ffe07a', '#e8921c', CREAM), .8)
shock(m, 'fx_ring', (0, -3.1, .02), 1.15, .085, CHEESE)
napkin(m, 'fx_ward', (0, -2.0, 1.4), 1.25)

# ---- moves
def flap(u, v, pose=None):
    """Both wings: u raises the inner half, v the tip, degrees."""
    out = {}
    for q in SETS:
        out.update({**both(q + 'w1', 0, -u, 0), **both(q + 'w2', 0, -v, 0)})
    return merge(out, pose or {})


m.stance(flap(6, 4, {'hips': dict(rot=(-4, 0, -6)), 'tail1': (0, 0, 6), 'tail2': (0, 0, 8)}))
W = [dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='z', amp=9, lag=.12)]
m.clip('idle', 80, {0: flap(0, 0), 20: flap(9, -8, {'hips': dict(loc=(0, 0, -.05))}), 40: flap(4, 12, {'hips': dict(loc=(0, 0, .0)), 'lids': shut(0)}), 44: {'lids': shut(1)}, 48: {'lids': shut(0)}, 60: flap(-12, 8, {'hips': dict(loc=(0, 0, .07))}), 80: flap(0, 0)}, loop=True, wave=W)
m.clip('attack', 66, {
    12: flap(26, 26, {'hips': dict(loc=(0, .45, .75), rot=(-28, 0, 0)), 'head': (18, 0, 0), 'lids': (16, 0, 0)}), 16: flap(30, 34, {'hips': dict(loc=(0, .45, .85), rot=(-30, 0, 0)), 'head': (20, 0, 0)}),
    22: flap(4, 24, {'hips': dict(loc=(0, -1.0, .25), rot=(30, 0, 0)), 'head': (-10, 0, 0)}), 26: flap(-46, -34, {'hips': dict(loc=(0, -2.0, -.45), rot=(8, 0, 0)), 'head': (-16, 0, 0), **both('horn1', 0, 0, 18)}),
    34: flap(-34, -30, {'hips': dict(loc=(0, -2.1, -.42), rot=(2, 0, 0)), 'head': (-8, 0, 0)}), 44: flap(22, 0, {'hips': dict(loc=(0, -1.2, .30), rot=(-14, 0, 0))}), 54: flap(-14, 14, {'hips': dict(loc=(0, -.2, .12), rot=(-4, 0, 0)), 'lids': (0, 0, 0)})},
       fx=[dict(bone='fx_burst', start=25, peak=35, hold=37, end=46), dict(bone='fx_ring', start=25, peak=34, hold=35, end=44, scale=1.25)], hit=26, wave=[dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='x', amp=14, lag=.12)])
fold = lambda y, z=0.: flap(38, 30, {'hips': dict(loc=(0, y, -.10 + z), rot=(-38, 0, 0)), 'head': (30, 0, 0), 'lids': (18, 0, 0)})
m.clip('defend', 56, {9: fold(0), 22: fold(.12, .03), 40: fold(.03)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=40, end=48)], guard=(9, 42), wave=W)
K, G = {}, -Zm + .22                                                              # it is stacked on the ground
last = stack_in(K, ['b', 'c'], 5, 7, 6, 1.7, .03)
hid = {'tie': dict(scale=1e-6), 'head': dict(scale=1e-6, loc=(0, .5, 0)), 'tail1': dict(scale=1e-6), 'lids': shut(1)}
flat = flap(-19, -22, {'hips': dict(loc=(0, 0, G), rot=(0, 0, 0))})
K[0], K[last + 6] = merge(K.get(0, {}), flat, hid), merge(K.get(last + 6, {}), flat, hid)
K[last + 14] = merge(K.get(last + 14, {}), flap(-30, -10, {'hips': dict(loc=(0, 0, G + .10)), 'head': dict(scale=1, loc=(0, 0, 0)), 'tail1': dict(scale=1), 'tie': dict(scale=1)}))
K[last + 24] = flap(22, 4, {'hips': dict(loc=(0, 0, .20), rot=(-10, 0, 0)), 'lids': shut(1)})
K[last + 30] = {'lids': (-6, 0, 0)}
K[last + 36] = flap(-10, 12, {'hips': dict(loc=(0, 0, .04)), 'lids': (0, 0, 0)})
m.clip('summon', last + 48, K, wave=[dict(bones=['tail2', 'tail3', 'tail4'], axis='z', amp=9, lag=.12)])   # a waved bone keeps the size it starts with: not tail1
dn = flap(-24, -20, {'hips': dict(loc=(0, -.05, G + .02), rot=(2, 0, 8)), 'head': (14, 0, 0), 'lids': shut(1), 'c': dict(loc=(.42, .28, .02), rot=(0, 7, 24)), 'b': dict(loc=(-.12, .06, 0), rot=(0, 0, -7)), 'tail1': (-6, 0, 0), 'tail3': (-14, 0, 20), 'tail4': (-14, 0, 20)})
loose(m, 'defeat', 54, {9: flap(24, 20, {'hips': dict(loc=(0, .10, .22), rot=(-16, 0, 0)), 'lids': (20, 0, 0)}), 23: merge(dn, {'c': dict(loc=(.15, .1, .05), rot=(0, 2, 8))}), 26: merge(dn, flap(-14, -16, {'hips': dict(loc=(0, -.05, G + .08))})), 32: dn, 54: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=24, zoom=1.2))
