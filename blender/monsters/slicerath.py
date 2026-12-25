"""Slicerath: a slice of strawberry cheesecake that hunts. The wedge is the whole head: the cake opens along its own layers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#f0283c', '#7c0a22', '#ff7a6e'
m = Monster('slicerath', 'Slicerath, the Missing Piece', deck='Candy', role='medium', attribute='FIRE', type='Beast', level=6,
            atk=2400, defense=1700, accent='#ff9fc8', range='melee', reach=3.6,
            lore='Eleven guests swore that nobody had touched the cake. The twelfth chair was empty, and the slice was already on its way to the next house.')
Z = 1.66                                                       # height of the seam between the jaws
LEN, HALF, TIP = 1.75, math.radians(22), -1.22                 # the slice: its tip, its length, half its angle
HIP, KNEE, ANK = (.34, .28, 1.36), (.50, -.10, .86), (.50, .26, .34)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .3, 1.36), (0, .3, 1.6), 'root')
m.bone('skull', (0, .38, Z), (0, -.4, Z), 'hips')
m.bone('jaw', (0, .30, Z - .08), (0, -.5, Z - .1), 'skull')
tail = m.chain('tail', [(0, .5, 1.42), (0, .85, 1.38), (0, 1.2, 1.45), (0, 1.5, 1.66), (0, 1.68, 1.95)], 'hips')
m.chain('leg', [HIP, KNEE, ANK], 'hips', '.L')
m.bone('foot.L', ANK, (.52, .0, .1), 'leg2.L')
m.mirror_bones()
m.bone('fx_burst', (0, -3.0, 1.3), (0, -3.0, 1.6), 'root')
m.bone('fx_ward', (0, -1.65, 1.5), (0, -1.65, 1.9), 'root')
m.bone('fx_roar', (0, -1.5, 1.75), (0, -1.5, 2.1), 'skull')


def slice_(grow=0., tipr=.10, n=44):
    """Outline of the slice from above, round corners, about the origin of the slice's middle; -Y is the tip."""
    arc_ = [(LEN * math.sin(a), TIP + LEN * math.cos(a)) for a in np.linspace(HALF * .86, -HALF * .86, n)]
    c = lambda s: [(s * LEN * math.sin(HALF) * k, TIP + LEN * math.cos(HALF) * k) for k in np.linspace(.94, .12, 40)]
    e = [(tipr * .55, TIP + .13), (tipr * .25, TIP + .07), (0, TIP + .05), (-tipr * .25, TIP + .07), (-tipr * .55, TIP + .13)]
    o = np.array(arc_ + c(-1) + e[::-1] + c(1)[::-1])
    return o * (1 + grow)


def slab(z0, z1, grow=0., rnd=.035, rows=5):
    """The slice between two heights with rounded edges; own coordinates are those of the slice."""
    o = slice_(grow)
    f = lambda k, z: np.column_stack([o * (1 - k / np.maximum(np.hypot(*o.T), .2))[:, None], np.full(len(o), z)])
    r = [np.array([[0, 0, z0]]), f(.5, z0), f(rnd, z0), f(rnd * .3, z0 + rnd * .3), f(0, z0 + rnd)]
    r += [f(0, z) for z in np.linspace(z0 + rnd, z1 - rnd, rows)[1:]]
    r += [f(rnd * .3, z1 - rnd * .3), f(rnd, z1), f(.5, z1), np.array([[0, 0, z1]])]
    from forge import _stitch
    return _stitch(r, False, 180).surface('smooth').paint('#ffffff')


def flesh(t, up):
    """The inside of the mouth: strawberry, with a ripple of cream along the edge."""
    inner = smoothstep(up, .6, .85)
    t.paint(t.ramp(t.noise(.22, 4, 2), [(-1, '#2c0412'), (.2, '#4a0a1e'), (1, '#6a1228')]), inner)
    r = np.hypot(t.x / .6, (t.y - .3) / 1.4)
    t.light(.10, inner * t.stripes(r, .16, .35, .02, .2), '#ff9fb0').raise_(.008, inner * t.stripes(r, .16, .35, .02, .2))


def cheese(t):
    z = t.z
    t.paint(t.ramp(z, [(-.1, '#ff8db8'), (.12, '#ffb6d0'), (.42, '#ffe0e8')]))
    back = smoothstep(t.n[:, 1], .35, .6)
    side = 1 - np.clip(np.abs(t.n[:, 2]) * 1.2, 0, 1)
    cut = side * (1 - back)                                                                                # seen from the side: cheese, berry, white cream, glaze
    t.paint(CREAM, t.soft(z - .10, .005) * cut)
    j = t.band(z, .075, .06, .004) * cut
    t.paint('#d8213f', j).raise_(-.008, j).light(.3, t.band(z, .115, .016, .005) * cut, '#ffffff')
    pores(t, .085, .012, '#c2386c', .5, 6, side)
    b = t.edge(z + .13 * (t.y + .4), .13, .012, .03, .2) * t.band(t.y, -.42, .74, .05) * side                                   # chocolate band for the eyes, below the brow of glaze
    t.paint(CHOC, b)
    t.paint(t.ramp(z, [(-.1, '#a4561f'), (.2, '#dc9a4c'), (.5, '#f0bf74')]), back)                          # baked rim at the back only
    q = t.stripes(t.x, .16, .16, 0) * back
    t.shade(.45, q, '#7a3420').raise_(-.012, q)
    seal(t, (0, Z + .15), .185, 'back', FRUIT)
    t.shade(.4, t.hollow, WINE)
    flesh(t, -t.n[:, 2])


def base(t):
    z = t.z
    t.paint(t.ramp(z, [(-.36, '#9a5522'), (-.22, '#d08c42'), (-.12, '#efbd74')]))
    c, rim, k = t.cells(.075, 5, jitter=.9)                                                                  # crushed biscuit pressed together
    t.shade(.35, k * .8, '#7a3420').light(.25, smoothstep(k, .7, 1)).shade(.5, smoothstep(rim, .12, 0), '#7a3420').raise_(-.007, smoothstep(rim, .14, 0))
    e = t.edge(z, -.165, .006, .03, .16, 3)
    t.paint(t.ramp(z, [(-.2, '#ff8db8'), (-.08, '#ffd0de')]), e).raise_(.008, e)
    t.shade(.35, t.hollow, WINE)
    flesh(t, t.n[:, 2])


OFF = (0, 0, Z)
m.add(slab(-.10, .44, 0, .03, 7).move(*OFF).use('bone').brush(cheese), 'skull')
m.add(slab(-.36, -.115, .0, .03, 4).move(*OFF).use('skin').tile('stone', plain=True).brush(base), 'jaw')


def coulis(t):
    d = np.hypot(t.x * 1.25, (t.y - .02) * .62)
    k = t.edge(-d + .02 * np.sin(np.arctan2(t.x, t.y) * 3 + .6), -.40, .008, 0, .3, 2) * t.soft(t.z - .10, .02)
    rim = k - t.edge(-d + .02 * np.sin(np.arctan2(t.x, t.y) * 3 + .6), -.375, .012, 0, .3, 2) * t.soft(t.z - .10, .02)
    top_ = t.soft(t.z - .10, .02)
    t.shade(.35, top_ * t.edge(-d + .02 * np.sin(np.arctan2(t.x, t.y) * 3 + .6), -.425, .02, 0, .3, 2), WINE)
    t.paint(FRUIT, k).paint('#b40f2c', np.clip(rim, 0, 1)).raise_(.012, k)
    t.light(.55, k * t.soft(.022 - np.abs(np.hypot(t.x + .02, t.y + .02) - .30), .008) * t.soft(-t.x - .06, .03) * t.soft(-t.y, .05), '#ffffff')


e_ = lambda y: (y - TIP) * math.tan(HALF)
O = slice_(.012)
run = [(0, TIP, .36, .10)] + [(q * e_(y), y, l, w) for y, l, w in ((-.80, .22, .075), (.02, .36, .075), (.22, .20, .06), (.40, .30, .06)) for q in (1, -1)]
run += [(q * x, .5, l, w) for x, l, w in ((.46, .30, .07), (.29, .20, .05)) for q in (1, -1)]
run = [(x, y, .56 + l, w) for x, y, l, w in run]
gl = drape([(0, .455), (.4, .455), (.56, .45), (.60, .415), (.605, .34), (.605, .0)], runs(O, run, .66, .02), rows=16, thick=.034, outline=O)
m.add(gl.move(*OFF).paint('#ffffff').brush(glaze(more=coulis)), 'skull')

# eyes on both cut faces, under the glaze
n_ = (math.cos(HALF), -math.sin(HALF), 0)
ey = -.40
ex = (ey - TIP) * math.tan(HALF)
eyes(m, 'skull', (ex + .008, ey, Z + .225), n_, .165, 14, wide=.6, socket=1.3)

# almonds for teeth
for y, h in ((-.98, .20), (-.70, .13), (-.44, .11)):
    x = (y - TIP) * math.tan(HALF) - .055
    m.add(almond(h, h * .6).rot(180).move(x, y, Z - .08), 'skull', mirror=True)
    m.add(almond(h * .8, h * .55).move(x * .94, y + .12, Z - .13), 'jaw', mirror=True)

# cream and the strawberry on the wide end
ro, core = swirl(.31, .26, 1.7, .11, n=6, res=3)
for q in (ro, core):
    m.add(q.move(0, .24, Z + .455).paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(cream(Z + .4, Z + .75, 6, '#ff9cc2', '#fffaf4', .6, '#f0659c')), 'skull')
st = lathe([(0, -.26), (.07, -.22), (.16, -.06), (.185, .06), (.14, .145), (.05, .16), (0, .15)], 28, 4)
at = np.array((0, .24, Z + .86))
m.add(st.rot(18).move(*at).paint(FRUIT).use('bone').surface('smooth').brush(berry(FRUIT, WET, LITE, '#ffd98a', .062)), 'skull')
cal = None
for i in range(6):
    l = leaf(.17, .085, .014, .008, .5, .35, 5).rot(-78).move(0, .01, 0).rot(0, 0, i * 60)
    cal = l if cal is None else cal + l
m.add(cal.move(0, 0, .155).rot(18).move(*at).grad('#4f7d22', '#9ccb4a', 'z').use('bone').surface('smooth'), 'skull')

# hips, tail, legs: piped cream, dipped feet
cr = cream(.5, 1.7, 6)
pel = rope([(0, .06, 1.12), (0, .22, 1.10), (0, .44, 1.14), (0, .66, 1.32)], [(.20, .10), (.33, .17), (.33, .20), (.19, .17)], 8, .06, 20)
m.add(dough(pel, sponge(1.0, 1.7, '#c9772f', '#efb765', '#ffd894')), 'hips')
tl = rope([(0, .5, 1.42), (0, .85, 1.38), (0, 1.2, 1.45), (0, 1.5, 1.66), (0, 1.66, 1.90)], [.19, .155, .12, .095, .075], 6, .2, 160, 8)
m.add(tl.paint('#ffffff').use('skin').surface('smooth').tile('skin', plain=True).brush(cr), bones=tail, power=5)
tp = tube([(0, 1.60, 1.80), (0, 1.68, 1.93), (0, 1.74, 2.08), (0, 1.80, 2.32)], [.085, .125, .11, 0], 18, 5)
m.add(whip(tp, marzipan()), 'tail4')
l = rope([(HIP[0] - .12, HIP[1] + .06, HIP[2] - .24), (HIP[0] + .02, HIP[1] - .02, HIP[2] - .25), KNEE, ANK], [.16, .225, .165, .115], 6, .05, 20)
m.add(dough(l, sponge(.3, 1.4, '#c9772f', '#efb765', '#ffd894')), bones=['leg1.L', 'leg2.L'], power=7, mirror=True)
f = [tube([(0, 0, .10), (0, 0, 0), (0, -.10, -.16), (0, -.16, -.24)], [.115, .12, .125, .13], 14, 3), ball((.15, .15, .10)).move(0, -.18, -.24)]
for a in (-30, 0, 30):
    d = (math.sin(math.radians(a)), -math.cos(math.radians(a)))
    f.append(tube([(d[0] * .05, -.16 + d[1] * .05, -.25), (d[0] * .26, -.16 + d[1] * .26, -.25), (d[0] * .44, -.16 + d[1] * .44, -.29)], [.085, .08, .035], 10, 3))
f.append(tube([(0, -.08, -.24), (0, .16, -.29)], [.075, .035], 10, 3))
ft = fuse(f, voxel=.026, smooth=4, tris=2200)
ft.v[:, 2] = np.maximum(ft.v[:, 2], -.335)
m.add(dough(ft.move(*ANK), cookie()), 'foot.L', mirror=True)
m.add(border(.10, .06, 9).use('skin').tile('skin', plain=True).brush(bordered(9)).move(ANK[0], ANK[1] + .0, ANK[2] + .09), 'leg2.L', mirror=True)


# ---- effects
burst(m, 'fx_burst', (0, -3.0, 1.3), 18, 1.0, .08, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.65, 1.5), 1.25)
for i, r in enumerate((.35, .6)):
    m.add(ring(r, .018 + .01 * i, 40, 6).rot(90).move(0, -1.5 - .25 * i, 1.75).paint(LIGHT, alpha=.75 - .25 * i).use('fx'), 'fx_roar')

# ---- moves
base_ = stand(m, {'hips': dict(loc=(0, 0, -.05), rot=(2, 0, -8)), 'skull': (-9, 0, 14), 'jaw': (25, 0, 0), 'tail1': (6, 0, 6), 'tail2': (4, 0, 8)},
              (.50, -.06, .34), (-.46, .42, .34), (10, -10), (.25, -1, 0))
m.stance(base_)
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
wag = [dict(bones=tail, axis='z', amp=7, cycles=1, lag=.13)]
m.clip('idle', 80, {24: {'jaw': (5, 0, 0)}, 40: {'hips': dict(loc=(0, .02, -.04), rot=(1, 0, 0)), 'skull': (-3, 0, -4), 'jaw': (0, 0, 0)}, 60: {'jaw': (5, 0, 0)}}, wave=wag, loop=True)
m.clip('attack', 62, {
    12: {'hips': dict(loc=(0, .38, -.26), rot=(-6, 0, 0)), 'skull': (-10, 0, 0), 'jaw': (10, 0, 0), 'tail1': (-14, 0, 0)},
    18: {'hips': dict(loc=(0, -.7, .22), rot=(4, 0, 4)), 'skull': (-30, 0, -4), 'jaw': (34, 0, 0), 'tail1': (16, 0, 0)},
    22: {'hips': dict(loc=(0, -1.55, -.08), rot=(14, 0, 6)), 'skull': (-4, 0, -6), 'jaw': (26, 0, 0), 'tail1': (14, 0, 0)},
    24: {'hips': dict(loc=(0, -1.65, -.16), rot=(14, 0, 6)), 'skull': (6, 0, -6), 'jaw': (-24, 0, 0), 'tail1': (4, 0, 0)},
    29: {'hips': dict(loc=(0, -1.62, -.16), rot=(14, 0, 6)), 'skull': (4, 14, -18), 'jaw': (-24, 0, 0)},
    34: {'hips': dict(loc=(0, -1.58, -.14), rot=(12, 0, 6)), 'skull': (2, -12, 8), 'jaw': (-24, 0, 0)},
    48: {'hips': dict(loc=(0, -.6, .05), rot=(0, 0, 0)), 'skull': (-6, 0, 0), 'jaw': (4, 0, 0)},
}, fx=[dict(bone='fx_burst', start=22, peak=31, hold=32, end=41)], wave=[dict(bones=tail, axis='x', amp=8, cycles=2, lag=.13)], hit=24,
    ik={'foot.L': {13: (0, 0, 0), 18: (0, -.8, .42), 22: (0, -1.6, 0), 40: (0, -1.6, 0), 47: (0, -.7, .24), 54: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 19: (0, -.8, .36), 24: (0, -1.5, 0), 36: (0, -1.5, 0), 43: (0, -.8, .24), 50: (0, 0, 0)}})
low = lambda y: {'hips': dict(loc=(0, y, -.30), rot=(12, 0, 0)), 'skull': (20, 0, -6), 'jaw': (-25, 0, 0), 'tail1': (-20, 0, 0), 'tail2': (-14, 0, 0)}
m.clip('defend', 56, {8: low(-.05), 20: low(.12), 40: low(0)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], wave=wag, guard=(8, 42))
flat = {'hips': dict(loc=(0, 0, -.62), rot=(-4, 0, 8)), 'skull': (-2, 0, -14), 'jaw': (-25, 0, 0), 'tail1': (-30, 0, 40), 'tail2': (0, 0, 40), 'tail3': (0, 0, 40)}
roar = lambda k: {'hips': dict(loc=(0, .06, .06), rot=(-10, 0, 0)), 'skull': (-20 + k, 0, -6), 'jaw': (24 - k, 0, 0), 'tail1': (-8, 0, 0)}
m.clip('summon', 64, {0: flat, 14: flat, 27: roar(0), 33: roar(5), 39: roar(0), 45: roar(4)}, fx=[dict(bone='fx_roar', start=26, peak=36, hold=38, end=46)], wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=18, yaw=48, pitch=5, zoom=1.1))
