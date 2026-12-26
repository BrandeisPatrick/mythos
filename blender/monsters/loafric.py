"""Loafric: the bread guillotine, and nothing else. A black loaf with the oven still in its cracks lies under a slanting blade whose edge has not cooled;
the slices it has cut are the shield."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('loafric', 'Loafric, Shield of the First Oven', deck='Kitchen', role='normal', attribute='EARTH', type='Warrior', level=2,
            atk=700, defense=1700, accent='#ff8a1e', range='melee', reach=3.0,
            lore='The first loaf out of the first oven was given to the hungry, slice by slice. The blade that cut it has never been taken down, and the loaf has never ended.')
YB_, XU, ZB = -.20, .62, 1.52                                                    # where the blade falls, half the way between the posts, height of the edge
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, .1), (0, 0, .5), 'root')
m.bone('frame', (0, YB_, .25), (0, YB_, .8), 'hips')
m.bone('blade', (0, YB_, ZB), (0, YB_, ZB + .4), 'frame')
m.bone('loaf', (0, .9, .6), (0, .2, .6), 'hips')
SL = [(-.36, 4, 0, .0), (-.56, 13, 3, -.012), (-.82, 30, -5, -.045), (-1.10, 62, 7, -.165)]    # the slices: y, lean, turn, how far they sank
for i, (y, a, b, z) in enumerate(SL):
    m.bone(f'cut{i + 1}', (0, y, .27), (0, y, .7), 'hips')
STP = [(-.12, -.1, 1.05), (.14, .35, 1.1)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, np.array(p) + (0, 0, .4), 'root')
for i in range(3):
    m.bone(f'fx_slice{i + 1}', (0, -1.0, .75), (0, -1.0, 1.05), 'root')
m.bone('fx_burst', (0, -2.9, .8), (0, -2.9, 1.2), 'root')
m.bone('fx_ward', (0, -.1, .02), (0, -.1, .4), 'root')

H_ = .355


def tin(w=.375, h=H_, n=64):
    return even(np.array(spline(np.array([(0, -h), (.72, -h), (.90, -h * .92), (.93, -h * .3), (.91, h * .10), (1.05, h * .36), (1.09, h * .62), (.92, h * .88), (.50, h), (0, h * 1.03),
                                          (-.50, h), (-.92, h * .88), (-1.09, h * .62), (-1.05, h * .36), (-.91, h * .10), (-.93, -h * .3), (-.90, -h * .92), (-.72, -h), (0, -h)]) * (w, 1), 5))[:-1], n)


O_ = tin()
ZL = .235 + H_


def crumb_face(t, x, z, face, seed=5):
    """The cut: dark crust, a caramel line, cream crumb that turns to glowing gold in the middle, still hot."""
    q, _ = t._way(x, z, O_, True, 1)
    t.paint(t.ramp(q, [(0, '#2a100a'), (.030, '#6a3112'), (.055, '#b8692a'), (.095, '#e8b468'), (.18, '#f6d494')]), face)
    c = np.hypot(x / .30, (z - .02) / .27)
    t.paint('#ffb84a', face * smoothstep(-c, -1.0, -.1) * .70).paint('#ffe08a', face * smoothstep(-c, -.55, 0) * .6)
    a, _ = t.spots(.075, .010, seed, vary=.7, jitter=.95)
    b, _ = t.spots(.16, .026, seed + 3, vary=.6, jitter=.95)
    p = np.maximum(a, b) * face * t.soft(q - .062, .012)
    t.shade(.7, p, '#a8541c').raise_(-.009, p)


def crust_p(t, y0=None):
    z, x = t.wz - ZL, t.wx
    v = t.noise(.30, 3, 3, on='w')
    t.paint(t.ramp(z / H_ * .55 + v * .35 + t.n[:, 2] * .15, [(-.8, '#4a200c'), (-.3, '#8a4518'), (.1, '#9c5420'), (.45, '#6a3012'), (.85, '#3a170b')]))
    m_, _ = t.spots(.08, .010, 4, on='w', vary=.8, jitter=.95)
    t.light(.30, m_, '#e0a050').raise_(.004, m_)
    e = t.noise(.10, 6, 2, on='w') * .020
    up = smoothstep(z, .20, .28)
    s = t.soft(.055 - np.abs(x + e), .008) * up                                    # the burst along the crown, coals inside
    t.paint('#1c0806', t.soft(.085 - np.abs(x + e), .012) * up)
    t.paint('#ff6a12', s).paint('#ffc850', t.soft(.028 - np.abs(x + e), .012) * up).raise_(-.030, s)
    lp = t.band(np.abs(x + e), .098, .026, .008) * up
    t.paint('#d98f3e', lp).raise_(.014, lp)
    for i in range(6):
        yy = .06 + i * .17
        for sg in (-1, 1):
            d = t.wy - yy - .16 * (.3 - z)
            w = smoothstep(np.abs(x), .15, .20) * smoothstep(z, -.08, .02) * (x * sg > 0)
            t.paint('#1c0806', t.soft(.028 - np.abs(d), .008) * w).paint('#ff7a14', t.soft(.012 - np.abs(d), .005) * w * smoothstep(z, .0, .2)).raise_(-.010, t.soft(.020 - np.abs(d), .01) * w)
            l = t.band(d, .036, .018, .006) * w
            t.paint('#c98238', l).raise_(.008, l)
    t.shade(.5, t.hollow, '#1c0806')


def loaf_p(t):
    crust_p(t)
    crumb_face(t, t.wx, t.wz - ZL, smoothstep(-t.n[:, 1], .6, .85) * t.soft(YB_ + .10 - t.wy, .02))


Y0, Y1 = YB_ + .045, 1.08
pr = [(0, 0, -Y0), (.5, 0, -Y0), (.85, 0, -Y0), (.97, 0, -Y0), (1, 0, -Y0 - .015)] + [(1, .008 * math.sin(k * 5), -y) for k, y in enumerate(np.linspace(Y0 + .08, Y1 - .12, 7))] + [(1, -.03, -Y1 + .05), (1, -.09, -Y1 + .008), (.6, 0, -Y1), (0, 0, -Y1)]
m.add(wet(slab(O_, pr).rot(90, 0, 0).move(0, 0, ZL), loaf_p), 'loaf')
for i, (y, a, b, z) in enumerate(SL):
    sl = cutlet(O_, .085, .22, 3).rot(90, 0, 0)                                    # face to -y, back to +y

    def slice_p(t, i=i):
        x, zz = t.x, t.y
        t.paint(t.ramp(t.noise(.2, 3 + i, 2), [(-.6, '#4a200c'), (0, '#8a4518'), (.6, '#a8602a')]))
        f = t.soft(np.abs(t.z - .0425) - .034, .004)
        crumb_face(t, x, zz, np.clip(f, 0, 1), 5 + i)
        t.shade(.45, t.hollow, '#3a120a')
    sl.move(0, .0425, H_)                                                          # its foot on the ground of its bone
    m.add(matt(sl, slice_p).rot(a, 0, 0).rot(0, 0, b).move(0, y, .235 + max(0, math.sin(math.radians(a)) * .04) + z * 0), f'cut{i + 1}')


# ---- the block: one slab of oak in iron bands
bk = block((1.08, 2.62, .165), bevel=.03, seg=2)
m.add(satin(bk, lambda t: oak(t, 1)).move(0, -.16, .150), 'hips')
bd = []
for y in (-1.22, -.62, .36, .92):
    bd.append(block((1.13, .10, .195), bevel=.012, seg=1).move(0, y, .150))
bd.append(block((1.52, .36, .225), bevel=.03, seg=1).move(0, YB_ + .06, .150))         # the foot the posts stand in
for sx in (-1, 1):
    bd.append(claw(.055, .24, .1, 2).aim((sx * .74, YB_ + .06, .15), (sx, 0, .10), (0, 0, -1)))
    for y in (-1.26, .94):
        bd.append(lathe([(0, -.075), (.055, -.075), (.075, -.03), (.055, .02), (.075, .05), (0, .06)], 10, 1).move(sx * .44, y, .075))
        bd.append(claw(.040, .20, .1, 2).aim((sx * .53, y, .15), (sx, 0, .15), (0, 0, -1)))


def band_p(t):
    forged(t)
    for s in (-1, 1):
        d = np.hypot(t.wx - s * .40, (t.wy + .62) * ((np.abs(t.wy + .62) < .1)) + (np.abs(t.wy + .62) >= .1) * 9)
        r = t.soft(.024 - d, .004) * (t.n[:, 2] > .5)
        t.paint('#b87a3a', r).raise_(.008, r)


m.add(iron(join(bd), band_p), 'hips')

# ---- the frame: two posts drawn up to spears, a crown between them
fr = []
for s in (-1, 1):
    fr.append(block((.115, .15, 2.18), taper=(.85, .8), bevel=.016, seg=1).move(s * XU, YB_, .24 + 1.09))
    fr.append(tube([(s * XU, YB_, 2.38), (s * (XU + .01), YB_, 2.52), (s * (XU + .02), YB_, 2.66), (s * (XU + .03), YB_, 2.98)], [.075, .050, .072, 0], 4, 1, sharp=30))
    fr.append(tube([(s * XU, YB_ + .62, .24), (s * XU, YB_ + .30, .75), (s * XU, YB_ + .05, 1.28)], [.045, .040, .036], 8, 3, sharp=180))
    fr.append(claw(.045, .34, .5, 3).aim((s * (XU + .04), YB_, 2.12), (s * 1, 0, .75), (s * .2, -1, 0)))
    fr.append(claw(.040, .28, .5, 3).aim((s * (XU + .04), YB_, 1.62), (s * 1, 0, .75), (s * .2, -1, 0)))
fr.append(block((1.36, .17, .13), bevel=.016, seg=1).move(0, YB_, 2.32))
fr.append(plate([(-.42, 0), (-.30, .16), (-.12, .20), (0, .46), (.12, .20), (.30, .16), (.42, 0)], .10, .02, 2, 1, 40).move(0, YB_, 2.36))


def post_p(t):
    forged(t)
    g = t.soft(.022 - np.abs(t.wy - YB_), .004) * smoothstep(-np.abs(t.n[:, 1]), -.4, -.1) * t.soft(2.2 - t.wz, .02) * t.soft(t.wz - .3, .02)       # the groove in which the blade runs
    t.paint('#0a0608', g).raise_(-.012, g)


m.add(iron(join(fr), post_p), 'frame')

# ---- the blade: heavy, slanting, its edge still red
bx = XU - .035
zlo = lambda x: -.17 * (x / bx) * 1.0                                               # lower on its right side
xs = np.linspace(-bx, bx, 21)
ks = np.array([0, .05, .12, .22, .36, .5, .65, .8, .93, 1.])
v = [(x, 0, zlo(x) + (.56 - zlo(x)) * k) for x in xs for k in ks]
bl = Geo(v, [(i * 10 + j, (i + 1) * 10 + j, (i + 1) * 10 + j + 1, i * 10 + j + 1) for i in range(20) for j in range(9)], sharp=40).solidify(.070)
e_ = bl.v[:, 2] - zlo(bl.v[:, 0])
bl.v[:, 1] *= np.interp(e_, [0, .10, .13], [.06, .75, 1.])
bl.p0 = bl.v.copy()


def edge_p(t):
    e = t.z - zlo(t.x)
    t.paint(t.ramp(e, [(0, '#c8c0c8'), (.10, '#8a8490'), (.13, '#38343c'), (.56, '#221f26')]))
    d_, _, k_ = t.cells(.14, 4, jitter=.9)
    t.light(.15, smoothstep(d_, .5, .1) * smoothstep(e, .13, .16), '#a8a0b0').raise_(-.005, smoothstep(d_, .6, .1) * smoothstep(e, .13, .16))
    h = smoothstep(.105 - e + t.noise(.2, 3, 2) * .03, 0, .10)
    t.paint('#ff5a10', h * .9).paint('#ffb83a', smoothstep(.045 - e, 0, .035)).paint('#fff0b0', smoothstep(.016 - e, 0, .012))
    for x, z in ((-.40, .44), (0, .44), (.40, .44)):
        r = t.soft(.030 - np.hypot(t.x - x, t.z - z), .004)
        t.paint('#b87a3a', r).raise_(.010, r)


m.add(iron(bl, edge_p).move(0, YB_, ZB), 'blade')
m.add(iron(join([block((bx * 2 - .02, .14, .20), bevel=.020, seg=1).move(0, YB_, ZB + .60), block((.30, .16, .10), bevel=.02, seg=1).move(0, YB_, ZB + .73)]), forged), 'blade')      # the weight that drives it

# ---- effects: its slices fly
for i in range(3):
    g = cutlet(O_, .08, .25, 2).rot(90, 0, 0).rot(-20, 0, 0).move(0, -1.0, .75)
    q = np.hypot(g.p0[:, 0], g.p0[:, 1])
    g.paint('#ffd890', 1.).tint('#6a3112', smoothstep(q, .26, .33))
    m.add(g.use('fx'), f'fx_slice{i + 1}', fx=True)
for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.0, .08, 12 + i)
crumbs(m, 'fx_burst', (0, -2.9, .8), 14, 1.0, .080, ('#ffd890', '#ff8a1e', '#6a3112'), .9)
cloche(m, 'fx_ward', (0, -.1, .02), 1.75)

# ---- moves
m.stance({'hips': dict(rot=(0, 0, -26)), 'root': dict(loc=(0, 0, 0))})
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 20, hold=s + 24, end=s + 42) for i, s in t]
m.clip('idle', 96, {0: {}, 24: {'blade': dict(loc=(0, 0, .035))}, 48: {'blade': dict(loc=(0, 0, -.02))}, 60: {'blade': dict(loc=(0, 0, -.05))}, 78: {'blade': dict(loc=(0, 0, .02))}, 96: {}}, loop=True, fx=puff((0, 4), (1, 46)))
DROP = -(ZB - .17 - .245)
J = lambda z, r=0.: {f'cut{i + 1}': dict(loc=(0, 0, z * (1 - .15 * i)), rot=(r * (1 + .4 * i), 0, 0)) for i in range(4)}
K = {9: {'blade': dict(loc=(0, 0, .13)), 'frame': (3, 0, 0)}, 13: {'blade': dict(loc=(0, 0, .15)), 'loaf': dict(loc=(0, 0, 0))}, 17: merge({'blade': dict(loc=(0, 0, DROP)), 'frame': (-3, 0, 0), 'hips': dict(loc=(0, 0, 0)), 'loaf': dict(loc=(0, 0, 0))}, J(0)),
     19: merge({'frame': (1.5, 0, 0), 'hips': dict(loc=(0, 0, .05)), 'loaf': dict(loc=(0, 0, .05))}, J(.16, 9)), 23: merge({'frame': (0, 0, 0), 'hips': dict(loc=(0, 0, 0)), 'loaf': dict(loc=(0, 0, 0)), 'blade': dict(loc=(0, 0, DROP))}, J(0)), 32: {'blade': dict(loc=(0, 0, DROP))}, 50: {'blade': dict(loc=(0, 0, .04))}}
FXG = []
for i, st in enumerate((17, 19, 21)):
    fr_ = (st, st + 2, st + 8, st + 10)
    fly(K, f'fx_slice{i + 1}', fr_, (0, 0, .05), (.34 * (i - 1), -1.95, .05), .22)
    for f, a in zip(fr_, (0, 100, 230, 330)):
        K[f][f'fx_slice{i + 1}']['rot'] = (0, 0, a) if i % 2 else (-a, 0, 0)
    FXG.append(dict(bone=f'fx_slice{i + 1}', start=fr_[0], peak=fr_[1], hold=fr_[2], end=fr_[3]))
m.clip('attack', 62, K, fx=FXG + [dict(bone='fx_burst', start=24, peak=34, hold=36, end=45)], hit=25)
# defend: the slices rise and stand edge to edge before the blade
AT = [(-.30, .30, .55), (.0, .42, .75), (.30, .36, .60), (.0, .20, 1.10)]
wl = lambda k: {f'cut{i + 1}': dict(loc=(x, y - SL[i][0] - 1.02 + .0, z * k), rot=(-SL[i][1], 0, 0)) for i, (x, y, z) in enumerate(((-.40, 0, .16), (.40, -.02, .16), (0, -.12, .22), (0, -.02, .86)))}
m.clip('defend', 58, {9: merge(wl(1), {'blade': dict(loc=(0, 0, -.45))}), 22: merge(wl(1.12), {'blade': dict(loc=(0, 0, -.42))}), 42: merge(wl(1.04), {'blade': dict(loc=(0, 0, -.45))})}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=42, end=50)], guard=(8, 44))
sk = {f'cut{i + 1}': dict(loc=(0, -y + YB_ + .10 + .087 * (0), .0), rot=(-a, 0, 0)) for i, (y, a, b, z) in enumerate(SL)}
sk = {k: {**v, 'loc': (0, v['loc'][1] - .085 * i - .05, 0)} for i, (k, v) in enumerate(sk.items())}                                        # not cut yet: they stand close before the loaf
K = {0: merge({'hips': dict(loc=(0, 0, 2.6)), 'frame': dict(loc=(0, 0, 3.0))}, sk), 8: merge({'hips': dict(loc=(0, 0, 0))}, sk), 10: {'hips': dict(loc=(0, 0, .05)), 'frame': dict(loc=(0, 0, 3.0))}, 12: {'hips': dict(loc=(0, 0, 0))}, 17: {'frame': dict(loc=(0, 0, 0)), 'blade': dict(loc=(0, 0, .12))},
     19: {'frame': dict(loc=(0, 0, .05))}, 21: {'frame': dict(loc=(0, 0, 0))}, 27: merge({'blade': dict(loc=(0, 0, .14))}, sk), 31: merge({'blade': dict(loc=(0, 0, DROP)), 'loaf': dict(loc=(0, 0, 0))}, sk), 33: {'loaf': dict(loc=(0, 0, .05))}, 36: {'loaf': dict(loc=(0, 0, 0)), 'blade': dict(loc=(0, 0, DROP))},
     41: {f'cut{i + 1}': dict(loc=(0, 0, 0), rot=(0, 0, 0)) for i in range(4)}, 43: J(.03), 46: J(0), 56: {'blade': dict(loc=(0, 0, .03))}}
m.clip('summon', 66, K, fx=puff((0, 18), (1, 20)))
fl = {'frame': dict(loc=(0, .05, -.05), rot=(-64, 0, 6)), 'blade': dict(loc=(0, 0, DROP * .75)), 'loaf': dict(loc=(.34, .10, .02), rot=(0, 28, 10)), 'cut1': dict(loc=(-.2, -.16, 0), rot=(70, 0, 20)), 'cut2': dict(loc=(.22, -.15, .02), rot=(66, 0, -30)), 'cut3': dict(loc=(-.28, -.05, .0), rot=(52, 0, 30)), 'cut4': dict(loc=(.25, -.10, 0), rot=(20, 0, -20))}
m.clip('defeat', 54, {8: {'frame': (7, 0, 0), 'blade': dict(loc=(0, 0, .10))}, 12: {'blade': dict(loc=(0, 0, DROP * .75)), 'frame': (4, 0, 0)}, 24: fl, 27: merge(fl, {'frame': dict(loc=(0, .05, -.05), rot=(-59, 0, 6))}), 32: fl, 54: fl})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=14, pitch=2, zoom=1.12, fov=38))
