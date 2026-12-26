"""Slicerath: a slice of strawberry cheesecake that hunts. The wedge is the whole head: the cake opens along its own layers, under two horns of chocolate, on the legs of a raptor scaled with wafer."""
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
    t.paint(t.ramp(z, [(-.1, '#d8407c'), (.12, '#ff86b4'), (.42, '#ffc6de')]))
    back = smoothstep(t.n[:, 1], .35, .6)
    side = 1 - np.clip(np.abs(t.n[:, 2]) * 1.2, 0, 1)
    cut = side * (1 - back)                                                                                # seen from the side: cheese, berry, white cream, glaze
    t.paint(CREAM, t.soft(z - .10, .005) * cut)
    j = t.band(z, .075, .06, .004) * cut
    t.paint('#d8213f', j).raise_(-.008, j).light(.3, t.band(z, .115, .016, .005) * cut, '#ffffff')
    pores(t, .085, .012, '#c2386c', .5, 6, side)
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
m.add(gl.move(*OFF).paint('#ffffff').brush(glaze('#5c2228', '#230a12', '#a4584a', more=coulis)), 'skull')

# ---- eyes on both cut faces, under brows that run back into horns
n_ = np.array((math.cos(HALF), -math.sin(HALF), 0))
side_ = lambda y, z, out=0.: np.array((((y - TIP) * math.tan(HALF)), y, Z + z)) + n_ * out
wedge = slab(-.10, .44, 0, .03, 7).move(*OFF)
slits(m, 'skull', wedge, side_(-.46, .205), n_, .145, -15, .38, socket=1.35, out=.010)
m.add(horn([side_(-.84, .26, .0), side_(-.56, .315, .05), side_(-.22, .36, .085), side_(.16, .44, .13), side_(.52, .66, .16), side_(.72, 1.02, .12)], [(.02, .02), (.050, .050), (.080, .075), (.095, .085), (.060, .055), (0, 0)], (.52,), low='#4a1a22'), 'skull', mirror=True)

# ---- one row of teeth along each jaw, from cheek to cheek round the tip
row = lambda z, k: [tuple(side_(y, z, -k)) for y in (.14, -.15, -.45, -.75, -1.0)] + [(0, TIP + .10 + k, Z + z)] + [tuple(side_(y, z, -k) * (-1, 1, 1)) for y in (-1.0, -.75, -.45, -.15, .14)]
bite = lambda k: .085 + .13 * math.exp(-((abs(k - .5) - .10) / .05) ** 2) + .05 * math.exp(-((abs(k - .5) - .27) / .04) ** 2)
m.add(fangs(row(-.085, .045), 21, bite, .075, True), 'skull')
m.add(fangs(row(-.125, .060), 19, lambda k: bite(k) * .75, .070, False), 'jaw')

# ---- the crest: blades of strawberry glass
for y, h, w, a_ in ((-.30, .34, .10, 30), (.02, .50, .13, 34), (.34, .62, .15, 40)):
    b_ = tube([(0, 0, -.10), (0, 0, h * .25), (0, .05, h * .62), (0, .16, h)], [(w * .60, w * 1.1), (w * .70, w * 1.25), (w * .45, w * .85), (0, 0)], 4, 4, section=[(1, 0), (0, 1), (-1, 0), (0, -1)], sharp=20, up=(0, 1, 0))

    def half(t, h=h, w=w):                                                      # a strawberry cut lengthwise: red rim, pale heart
        q = np.abs(t.y - .16 * np.clip(t.z / h, 0, 1) ** 2) / (w * 1.25 * np.sqrt(np.clip(1 - (t.z / h) ** 2, .02, 1)))
        t.paint(t.ramp(q + .35 * np.clip(t.z / h, 0, 1), [(.05, '#ffd9cf'), (.35, '#ff7a80'), (.62, '#ee2f48'), (1, '#9c0a28')])).shade(.4, t.hollow, WET)
    b_.p0 = b_.v.copy()
    m.add(icing(b_, half).rot(-a_).move(0, y, Z + .46), 'skull')

# ---- a raptor's body in wafer scales
HIDE = dict(low='#4a1f10', mid='#a05a26', top='#d99a4c')
bod = fuse([tube([(0, -.02, 1.12), (0, .16, 1.12), (0, .44, 1.20), (0, .78, 1.36), (0, 1.15, 1.44), (0, 1.55, 1.62), (0, 1.95, 1.92)], [(.18, .10), (.30, .20), (.32, .26), (.23, .22), (.15, .15), (.095, .095), (.04, .04)], 18, 4),
            tube([(-.34, .26, 1.16), (0, .30, 1.16), (.34, .26, 1.16)], [.20, .22, .20], 14, 3)], .042, 4, 2600)
m.add(dough(bod, noir(.1, 1.7, scale=.12, **HIDE)), bones=['hips', *tail], power=5)
m.add(horn([(0, 1.80, 1.78), (0, 1.98, 1.96), (0, 2.12, 2.22), (0, 2.10, 2.56)], [.075, .10, .07, 0], (.22,)), 'tail4')
for i_, (y, z, w, h, p) in enumerate(((.62, 1.60, .25, .24, -88), (.90, 1.565, .20, .21, -78), (1.17, 1.60, .155, .18, -72))):
    o = np.array([(-w, .3 * h), (-w * .5, h), (0, h * 1.25), (w * .5, h), (w, .3 * h), (w * .7, -h * .5), (0, -h), (-w * .7, -h * .5)])
    m.add(shell(o, .04, .09, .022, rings=3, res=2).rot(0, 0, 180).rot(-p - 180).move(0, y, z - .02), ('hips', 'tail1', 'tail2')[i_])
lg = fuse([tube([(HIP[0] - .06, HIP[1] + .04, HIP[2] - .10), (HIP[0] + .06, HIP[1] - .06, HIP[2] - .22), KNEE], [.25, .28, .155], 16, 3), tube([KNEE, np.add(np.multiply(KNEE, .6), np.multiply(ANK, .4)), ANK, np.add(ANK, (0, -.03, -.06))], [.155, .15, .10, .11], 14, 3)], .04, 4, 1300)
m.add(dough(lg, noir(-.1, 1.6, scale=.11, **HIDE)), bones=['leg1.L', 'leg2.L'], power=8, mirror=True)
to = np.array([(-.20, -.14), (-.23, .10), (-.13, .26), (0, .31), (.14, .25), (.22, .08), (.17, -.16), (0, -.36)])
m.add(shell(to, .05, .11, .024).aim((HIP[0] + .25, HIP[1] + .02, HIP[2] - .21), (.05, .30, 1), (.97, -.12, .16)), 'leg1.L', mirror=True)
so = np.array([(-.11, -.12), (-.13, .06), (0, .30), (.13, .06), (.11, -.12), (0, -.32)])
m.add(shell(so, .04, .08, .022).aim((KNEE[0] + .015, KNEE[1] - .075, KNEE[2] - .10), (0, -.42, .85), (.20, -.92, -.20)), 'leg2.L', mirror=True)
ft, tl_ = paw(.285, 1200, toes=(-30, 0, 30), long=.95)
for q in (dough(ft, noir(-.7, 1.6, scale=.10, **HIDE)), tl_):
    m.add(q.move(*ANK), 'foot.L', mirror=True)

# ---- effects
burst(m, 'fx_burst', (0, -3.0, 1.3), 18, 1.0, .08, (FRUIT, CREAM, PINK))
doily(m, 'fx_ward', (0, -1.65, 1.5), 1.25)
for i, r in enumerate((.35, .6)):
    m.add(ring(r, .018 + .01 * i, 40, 6).rot(90).move(0, -1.5 - .25 * i, 1.75).paint(LIGHT, alpha=.75 - .25 * i).use('fx'), 'fx_roar')

# ---- moves
base_ = stand(m, {'hips': dict(loc=(0, 0, -.05), rot=(2, 0, -8)), 'skull': (-9, 0, 14), 'jaw': (25, 0, 0), 'tail1': (6, 0, 6), 'tail2': (4, 0, 8)},
              (.54, -.16, .34), (-.50, .50, .34), (14, -18), (.25, -1, 0))
m.stance(base_)
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
wag = [dict(bones=tail, axis='z', amp=7, cycles=1, lag=.13)]
m.clip('idle', 80, {24: {'jaw': (5, 0, 0)}, 40: {'hips': dict(loc=(0, .02, -.04), rot=(1, 0, 0)), 'skull': (-3, 0, -4), 'jaw': (0, 0, 0)}, 60: {'jaw': (5, 0, 0)}}, wave=wag, loop=True)
grip_ = lambda y, z, side, tip: {'hips': dict(loc=(side * -.005, y, z), rot=(13, 0, 6 + side * .22)), 'skull': (2, tip, -6 + side), 'jaw': (-24, 0, 0), 'tail1': (4, 0, -side * .7), 'tail2': (0, 0, -side * .5)}
# It crouches at once, leaps, bites, and shakes what it has between its teeth three times to and fro before it lets go.
m.clip('attack', 66, {
    8: {'hips': dict(loc=(0, .40, -.30), rot=(-6, 0, 0)), 'skull': (-12, 0, 0), 'jaw': (6, 0, 0), 'tail1': (-16, 0, 0)},
    13: {'hips': dict(loc=(0, .44, -.32), rot=(-8, 0, 0)), 'skull': (-14, 0, 0), 'jaw': (14, 0, 0), 'tail1': (-18, 0, 0)},
    18: {'hips': dict(loc=(0, -.7, .22), rot=(4, 0, 4)), 'skull': (-30, 0, -4), 'jaw': (34, 0, 0), 'tail1': (16, 0, 0)},
    22: {'hips': dict(loc=(0, -1.55, -.08), rot=(14, 0, 6)), 'skull': (-4, 0, -6), 'jaw': (26, 0, 0), 'tail1': (14, 0, 0)},
    24: {'hips': dict(loc=(0, -1.65, -.16), rot=(14, 0, 6)), 'skull': (6, 0, -6), 'jaw': (-24, 0, 0), 'tail1': (4, 0, 0)},
    28: grip_(-1.60, -.10, 30, 16), 33: grip_(-1.56, -.10, -30, -18), 38: grip_(-1.58, -.08, 26, 14), 42: grip_(-1.56, -.06, -16, -10),
    45: {'hips': dict(loc=(0, -1.45, .02), rot=(2, 0, 2)), 'skull': (-22, 0, 0), 'jaw': (12, 0, 0), 'tail1': (-6, 0, 0)},
    54: {'hips': dict(loc=(0, -.6, .05), rot=(0, 0, 0)), 'skull': (-6, 0, 0), 'jaw': (4, 0, 0)},
}, fx=[dict(bone='fx_burst', start=22, peak=31, hold=32, end=41)], wave=[dict(bones=tail, axis='x', amp=8, cycles=2, lag=.13)], hit=24,
    ik={'foot.L': {13: (0, 0, 0), 18: (0, -.8, .42), 22: (0, -1.6, 0), 45: (0, -1.6, 0), 51: (0, -.7, .24), 57: (0, 0, 0)},
        'foot.R': {14: (0, 0, 0), 19: (0, -.8, .36), 24: (0, -1.5, 0), 41: (0, -1.5, 0), 48: (0, -.8, .24), 54: (0, 0, 0)}})
low = lambda y: {'hips': dict(loc=(0, y, -.30), rot=(12, 0, 0)), 'skull': (20, 0, -6), 'jaw': (-25, 0, 0), 'tail1': (-20, 0, 0), 'tail2': (-14, 0, 0)}
m.clip('defend', 56, {8: low(-.05), 20: low(.12), 40: low(0)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], wave=wag, guard=(8, 42))
flat = {'hips': dict(loc=(0, 0, -.62), rot=(-4, 0, 8)), 'skull': (-2, 0, -14), 'jaw': (-25, 0, 0), 'tail1': (-30, 0, 40), 'tail2': (0, 0, 40), 'tail3': (0, 0, 40)}
roar = lambda k: {'hips': dict(loc=(0, .06, .06), rot=(-10, 0, 0)), 'skull': (-20 + k, 0, -6), 'jaw': (24 - k, 0, 0), 'tail1': (-8, 0, 0)}
m.clip('summon', 64, {0: flat, 14: flat, 27: roar(0), 33: roar(5), 39: roar(0), 45: roar(4)}, fx=[dict(bone='fx_roar', start=26, peak=36, hold=38, end=46)], wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=18, yaw=48, pitch=-6, zoom=1.12, fov=42))
