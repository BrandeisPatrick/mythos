"""Bunkertoise: a hamburger that carries itself. The bun is the shell, the layers are its rim, and under the bottom bun walks a tortoise."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('bunkertoise', 'Bunkertoise, the Walking Counter', deck='Kitchen', role='recipe', needs=['loafric', 'porkullis'], attribute='EARTH', type='Beast', level=5,
            atk=1900, defense=2800, accent='#ff6a4d', range='melee', reach=3.0,
            lore='Armies have broken their teeth on him and gone home fed. He closes the bun, waits until it is quiet, and walks on.')
# from below: bottom bun, lettuce, patty, cheese, tomato, sauce, top bun
Z = dict(low=.56, leaf=.86, patty=.90, cheese=1.16, tom=1.20, top=1.32)
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .1, .56), (0, .1, .8), 'root')
LAY = []
for i, (n, z) in enumerate((('lay1', .84), ('lay2', .92), ('lay3', 1.16), ('lay4', 1.22), ('lay5', 1.34))):
    m.bone(n, (0, .1, z), (0, .1, z + .15), LAY[-1] if LAY else 'hips')
    LAY.append(n)
m.chain('neck', [(0, -.72, .66), (0, -1.10, .80), (0, -1.38, .98)], 'hips')
m.bone('head', (0, -1.38, .98), (0, -1.75, .98), 'neck2')
m.bone('jaw', (0, -1.42, .90), (0, -1.75, .84), 'head')
EY = np.array((.205, -1.60, 1.12))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
m.chain('tail', [(0, 1.02, .62), (0, 1.42, .60), (0, 1.80, .86)], 'hips')
FX, FY, BX, BY = .86, -.66, .84, .86
for p, x, y, k in (('f', FX, FY, .06), ('b', BX, BY, -.08)):
    m.chain(p + 'leg', [(x * .70, y * .78, .64), (x, y + k, .44), (x * 1.04, y, .20)], 'hips', '.L')
    m.bone(p + 'foot.L', (x * 1.04, y, .20), (x * 1.04, y - .25, .08), p + 'leg2.L')
m.mirror_bones()
m.bone('fx_shock', (0, -2.4, .02), (0, -2.4, .4), 'root')
m.bone('fx_burst', (0, -2.5, .5), (0, -2.5, .9), 'root')
m.bone('fx_ward', (0, -2.0, 1.1), (0, -2.0, 1.6), 'root')
C = (0, .1)
at = lambda g, z: g.move(C[0], C[1], z)
base = circle(1.0, 84) * (1, 1.06)

# ---- the layers
lo = bun_low(base * .97, .30)


def bottom(t):
    in_ = smoothstep(t.n[:, 2], .6, .85)
    crust(t, 1 - in_, 1.1)
    crumb(t, in_)


m.add(at(satin(lo, bottom), Z['low']), 'hips')
m.add(at(lettuce(base * 1.0, inner=.55, out=.20, waves=11, amp=.075, droop=.10, seed=4, seg=150, rows=8), Z['leaf'] + .03), 'lay1')
m.add(at(matt(cutlet(base * .985, .25, .46, wave=lambda s, k: ((.022 * np.sin(s * 6.283 * 7 + 1) + .014 * np.sin(s * 6.283 * 16)) * (k > .7), 0)), meat), Z['patty']), 'lay2')
q = square(1.93, turn=22)
ch = melt(base * .985, [(0, .25), (.6, .25), (.90, .25), (.97, .20), (1.0, .10), (1.0, 0), (.985, -.10), (.95, -.26)],
          lambda a: q(a) + drips(9, 0, (.02, .17), .10, 5)(a) * .9, .040, rows=13)
m.add(at(ch, Z['patty'] + .012), 'lay3')
tm = [(.575 * math.cos(a), .62 * math.sin(a), .485, 3 * math.sin(a), -3 * math.cos(a)) for a in np.radians((-30, 60, 150, 240))]
m.add(at(tomatoes(tm, .10), Z['tom']), 'lay4')
sc = drape([(0, .1), (.6, .1), (.93, .1), (.975, .06), (.985, 0), (.985, -.14)], lambda a: .80 + drips(6, .02, (.12, .40), .13, 9)(a), 100, 10, .034)
sc.v[:, 1] *= 1.05
m.add(at(wet(sc, sauce()), Z['tom'] + .022), 'lay4')
top = bun_top(base * 1.02, .80, lip=.10)


def dome(t):
    q = np.hypot(t.x, t.y / 1.06)
    under = t.soft(-t.n[:, 2] - .75, .1) * t.soft(.99 - q, .02)
    crust(t, bake=1.1, dust=0)
    t.paint(t.ramp(t.z, [(.0, '#ffe3a6'), (.13, '#f0bd6c')]), t.soft(.115 + .02 * t.noise(.3, 2, 2) - t.z, .03) * .85)      # the pale tear line of a bun
    t.light(.22, smoothstep(t.n[:, 2], .55, 1), '#ffe2a0')
    crumb(t, under)
    # the cloth, tied over the shell like a saddle strap
    a = np.arctan2(t.x, t.z + .0)
    band = 1 - smoothstep(np.abs(t.y - .30), .19, .20)
    sesame(t, .185, .044, 3, smoothstep(t.n[:, 2], .38, .6) * (1 - t.soft(.235 - np.abs(t.y - .30), .01)))
    sash(t, a * 1.0, t.y, .30, .40, .10, 1 - under)


m.add(at(satin(top, dome), Z['top']), 'lay5')
m.add(knot(.20).rot(-14, 0, 0).rot(0, 0, 90).move(1.055, .1 + .30, Z['top'] + .30), 'lay5')

# ---- the tortoise
bl = lambda t: smoothstep(-t.n[:, 2], .1, .5)
sk = skin_(0, 1.15, belly=bl)
neck = tube([(0, -.55, .66), (0, -.85, .69), (0, -1.12, .80), (0, -1.36, .96)], [(.34, .20), (.32, .21), (.27, .22), (.26, .22)], 28, 7, sharp=180)


def wrinkled(t):
    sk(t)
    f = smoothstep(.62 - np.abs(t.n[:, 2] + .1), 0, .5)
    for y in (-.80, -.92, -1.04):
        d = t.wy - y - .05 * np.abs(t.wx) / .3
        t.shade(.35, t.band(d, 0, .022, .008), WINE).raise_(-.008, t.band(d, 0, .03, .016))


m.add(satin(neck, wrinkled), bones=['neck1', 'neck2', 'head'], power=5)
skull = fuse([ball((.285, .34, .235), 28, 18).move(0, -1.50, 1.01), ball((.235, .26, .165), 24, 16).move(0, -1.76, .965), ball((.13, .15, .13), 16, 12).move(.18, -1.55, 1.09), ball((.13, .15, .13), 16, 12).move(-.18, -1.55, 1.09),
              tube([(0, -1.84, 1.05), (0, -1.985, .97), (0, -2.00, .87)], [.13, .09, .03], 14, 4)], .035, 7, 3600)


def face(t):
    skin_(.7, 1.3, belly=lambda t: t.soft(.875 - t.wz, .02) * 0)(t)
    beak = t.soft(-t.wy - 1.885 - 1.6 * t.wx ** 2 + .55 * (1.0 - t.wz), .012)
    t.paint(t.ramp(t.wz, [(.84, '#e6b184'), (1.05, CREAM)]), beak)
    t.shade(.4, t.band(-t.wy - 1.885 - 1.6 * t.wx ** 2 + .55 * (1.0 - t.wz), 0, .022, .008), WINE)
    for s in (-1, 1):
        n = t.shape([(-.022, 0), (0, .014), (.022, 0), (0, -.014)], 'front', at=(s * .06, 1.03), res=4)
        t.paint(WINE, n).raise_(-.01, n)
    t.light(.25, smoothstep(t.n[:, 2], .5, 1), '#ffd2b8')


m.add(satin(skull, face), 'head')
jaw = fuse([tube([(0, -1.36, .87), (0, -1.60, .835), (0, -1.86, .845)], [(.235, .085), (.215, .075), (.10, .05)], 22, 6), ball((.08, .06, .05), 12, 8).move(0, -1.89, .855)], .03, 5, 900)
m.add(satin(jaw, skin_(.5, 1.0, belly=lambda t: np.ones(len(t.x), np.float32) * .9)), 'jaw')
eye(m, 'head', 'lids', EY, .135, (.50, -1, -.02), 20, skin_(.8, 1.3), open_=30)
for p, x, y, k in (('f', FX, FY, .06), ('b', BX, BY, -.08)):
    leg(m, [p + 'leg1.L', p + 'leg2.L'], [(x * .55, y * .70, .60), (x * .74, y * .80, .58), (x, y + k, .43), (x * 1.04, y, .22)], [.18, .215, .215, .185], (x * 1.04, y, .215), .235, p + 'foot.L', toes=3, turn=12 if p == 'f' else 22, long=1.45)
m.add(satin(tube([(0, .92, .66), (0, 1.14, .62), (0, 1.42, .60), (0, 1.66, .70), (0, 1.80, .86)], [.22, .19, .14, .105, .09], 16, 4, sharp=180), sk), bones=['tail1', 'tail2'])


def gherkin(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#3f6d1e'), (0, '#6f9f2c'), (1, '#a5c948')]))
    d, _ = t.spots(.085, .015, 4, vary=.5, jitter=.9)
    t.light(.4, d, '#e4f09a').raise_(.010, d)
    t.shade(.3, t.hollow, '#1f5a34')


m.add(wet(tube([(0, 1.74, .80), (0, 1.86, .93), (0, 1.92, 1.12), (0, 1.88, 1.30), (0, 1.82, 1.38)], [.09, .135, .15, .11, .04], 18, 4, sharp=180), gherkin), 'tail2')

shock(m, 'fx_shock', (0, -2.4, .02), 1.25, .10)
crumbs(m, 'fx_burst', (0, -2.5, .5), 16, 1.1, .10, ('#f4bd68', LEAF, RED, CREAM))
napkin(m, 'fx_ward', (0, -2.0, 1.1), 1.25)

# ---- moves
NK = lambda a, b, h, z=0: {'neck1': (a, 0, z * .5), 'neck2': (b, 0, z * .5), 'head': (h, 0, z)}
lean = lambda x, y=0.: {b: (x / 5, y / 5, 0) for b in LAY}
m.stance({'hips': dict(loc=(0, 0, .02), rot=(-3, 0, -4)), **NK(-10, -6, 14, 5), 'jaw': (4, 0, 0), 'tail1': (0, 0, 10), 'tail2': (0, 0, 12)})
for p in ('fleg', 'bleg'):
    for s in ('.L', '.R'):
        m.ik(p + s, (p + '1' + s, p + '2' + s, p[0] + 'foot' + s))
m.clip('idle', 84, {0: {}, 21: {**lean(0, 2.5)}, 42: {'hips': dict(loc=(0, 0, -.035)), **NK(-3, 3, 2, -4), **lean(0, 0), 'lids': shut(0)}, 46: {'lids': shut(1)}, 50: {'lids': shut(0)}, 63: {**lean(0, -2.5)}, 84: {}}, loop=True,
       wave=[dict(bones=['tail1', 'tail2'], axis='z', amp=9)])
rear = {'hips': dict(loc=(0, .30, .34), rot=(-26, 0, 0)), **NK(-14, -10, 30), 'jaw': (14, 0, 0), **lean(10)}
slam = {'hips': dict(loc=(0, -.62, -.12), rot=(9, 0, 0)), **NK(16, 4, -16), 'jaw': (22, 0, 0), **lean(-13), 'tail1': (24, 0, 0)}
up_ = {f: (0, .12, .72) for f in (15, 19)}
m.clip('attack', 66, {7: {'hips': dict(loc=(0, .10, -.10), rot=(4, 0, 0)), **NK(8, 4, -8), **lean(-4)}, 16: rear, 20: merge(rear, {'hips': dict(loc=(0, .28, .37), rot=(-28, 0, 0))}), 26: slam, 29: merge(slam, {'hips': dict(loc=(0, -.60, -.06), rot=(6, 0, 0)), **lean(5)}),
                      33: merge(slam, lean(-3)), 48: {'hips': dict(loc=(0, -.2, .03)), **lean(1)}},
       fx=[dict(bone='fx_shock', start=25, peak=36, hold=37, end=46, scale=1.25), dict(bone='fx_burst', start=25, peak=35, hold=37, end=46)], hit=26,
       ik={**{'fleg' + s: {7: (0, 0, 0), 15: (0, .10, .74), 20: (0, -.10, .80), 26: (0, -.66, 0), 37: (0, -.66, 0), 44: (0, -.3, .16), 50: (0, 0, 0)} for s in ('.L', '.R')},
           'bleg.L': {28: (0, 0, 0), 33: (0, -.2, .08), 38: (0, -.35, 0), 48: (0, -.35, 0), 53: (0, -.15, .08), 58: (0, 0, 0)}, 'bleg.R': {38: (0, 0, 0), 48: (0, 0, 0)}})
tuck = lambda q: {'hips': dict(loc=(0, .05, -.27 + q)), 'neck1': dict(loc=(0, .52, -.02), rot=(10, 0, 0)), 'neck2': dict(rot=(-14, 0, 0), loc=(0, .10, 0)), 'head': (6, 0, 0), 'lids': (16, 0, 0), 'tail1': dict(loc=(0, -.3, .1)), **{b: dict(loc=(0, 0, -.012)) for b in LAY}}
m.clip('defend', 60, {9: tuck(0), 20: tuck(.02), 42: tuck(0)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=43, end=52)], guard=(9, 44))
K = {}
hid = {**tuck(0), 'lids': shut(1)}
hid = {b: k for b, k in hid.items() if b not in LAY}
last = stack_in(K, LAY, 3, 5, 6, 1.5)
K[0], K[last + 4] = merge(K.get(0, {}), hid), merge(K.get(last + 4, {}), hid)
K[last + 14] = merge(K.get(last + 14, {}), {'hips': dict(loc=(0, 0, .06)), **NK(4, 0, -6), 'lids': shut(1)})
K[last + 18] = merge(K.get(last + 18, {}), {'lids': shut(1)})
K[last + 22] = merge(K.get(last + 22, {}), {'hips': dict(loc=(0, 0, -.02)), **NK(-8, -6, 8), 'jaw': (10, 0, 0), 'lids': (-8, 0, 0)})
m.clip('summon', last + 34, K)
off = lambda q: {'lay5': dict(loc=(-.55 * q, .25 * q, .10 * q), rot=(-6 * q, -34 * q, 10 * q)), 'lay4': dict(loc=(.30 * q, -.15 * q, 0), rot=(0, 9 * q, 0)), 'lay3': dict(loc=(-.10 * q, 0, 0), rot=(0, -4 * q, 0)), 'lay2': dict(loc=(.16 * q, .10 * q, 0), rot=(0, 6 * q, 0))}
flat = {'hips': dict(loc=(0, 0, -.46)), **NK(22, 10, -20, 14), 'lids': shut(1), 'jaw': (4, 0, 0), **both('fleg1', 0, -38, -20), **both('bleg1', 0, -38, 20)}
loose(m, 'defeat', 56, {8: {'hips': dict(loc=(0, 0, .06)), **NK(-12, -6, 6), 'lids': (10, 0, 0), **off(0)}, 20: merge(flat, off(.55)), 23: merge(flat, {'hips': dict(loc=(0, 0, -.42))}, off(.7)), 30: merge(flat, off(1)), 56: merge(flat, off(1))})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=10, zoom=1.4))
