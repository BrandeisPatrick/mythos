"""Porkullis: a ham on the spit, and nothing else. Glazed nearly black, scored in diamonds, run through by a lance of forged iron over a trough of live coals;
the iron that carries it stands like the grate of a gate."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *
from kitchen import _B

m = Monster('porkullis', 'Porkullis, the Glazed Gate', deck='Kitchen', role='normal', attribute='FIRE', type='Beast', level=4,
            atk=1600, defense=1300, accent='#ff8a1e', range='melee', reach=3.6,
            lore='Three hours over the embers, honey twice, one clove for every gate it has broken. It came out of the oven by itself, through the wall.')
ZS = 1.42                                                                        # height of the spit
YF, YB = -1.02, 1.02                                                             # the two gates that carry it
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, .2), (0, 0, .5), 'root')
m.bone('gateF', (0, YF, .3), (0, YF, .8), 'hips')
m.bone('gateB', (0, YB, .3), (0, YB, .8), 'hips')
m.bone('fire', (0, 0, .42), (0, 0, .8), 'hips')
m.bone('slide', (0, .9, ZS), (0, 0, ZS), 'hips')                                  # the lance runs forward on this one and turns on the next
m.bone('spit', (0, .9, ZS), (0, 0, ZS), 'slide')
STP = [(-.25, -.35, 1.95), (.22, .25, 2.05), (.0, .7, 1.85)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, np.array(p) + (0, 0, .4), 'root')
m.bone('fx_burst', (0, -3.3, 1.35), (0, -3.3, 1.8), 'root')
m.bone('fx_ring', (0, -3.1, 1.40), (0, -3.1, 1.8), 'root')
m.bone('fx_ward', (0, 0, .02), (0, 0, .5), 'root')

# ---- the ham: heavy behind, drawn in to the shank in front
HP = [(.74, .16), (.735, .34), (.70, .455), (.60, .535), (.36, .605), (.06, .60), (-.24, .52), (-.50, .385), (-.70, .265), (-.84, .205), (-.92, .19), (-.955, .15)]
ax = lambda y: (.03 * math.sin(y * 2.2), y, ZS + .055 * math.cos(y * 1.8) - .06)
ham_ = tube([ax(y) for y, r in HP], [(r * 1.06, r * .97) for y, r in HP], 60, 4, cap='flat', sharp=180)
W8 = np.array([ax(y) for y in np.linspace(-1, .8, 40)])


def roast(t):
    cx, cz = np.interp(t.wy, W8[:, 1], W8[:, 0]), np.interp(t.wy, W8[:, 1], W8[:, 2])
    a, q = np.arctan2(t.wx - cx, t.wz - cz), np.hypot((t.wx - cx) / 1.06, (t.wz - cz) / .97)
    cut_ = t.soft(t.n[:, 1] - .72, .06) * t.soft(t.wy - .62, .02)
    hot = smoothstep(-t.n[:, 2], -.2, .9)
    v = t.noise(.42, 3, 3, on='w')
    t.paint(t.ramp(v * .5 + t.n[:, 2] * .35, [(-.6, '#3c0f08'), (-.1, '#7a2410'), (.25, '#a8431a'), (.6, '#d0762a')]))
    # diamonds: the fat drew back along every cut and stands up as a golden pad
    n = 13
    e = 2 * math.pi / n
    s = (t.wy + .2) / .29
    p, r = a / e + s * .5, a / e - s * .5
    pf, rf = p - np.floor(p) - .5, r - np.floor(r) - .5
    d = .5 - np.maximum(np.abs(pf), np.abs(rf))
    g = (1 - cut_) * t.soft(.60 - t.wy, .03) * t.soft(t.wy + .62, .05)
    idn = _B._hash(np.floor(p).astype(np.int32) % 13, np.floor(r).astype(np.int32) % 13, np.zeros(len(p), np.int32), 5)
    pad = smoothstep(d, .05, .20) * g
    t.paint(t.ramp(d + (idn - .5) * .12, [(0, '#4a120a'), (.10, '#8a2c10'), (.24, '#c8661e'), (.45, '#f0a844')]), g * .92).raise_(.030, pad)
    t.paint('#240806', t.soft(.045 - d, .022) * g)
    t.paint('#ff6a12', t.soft(.018 - d, .012) * g * hot).light(.35, smoothstep(d, .22, .42) * g * smoothstep(t.n[:, 2], .1, .8), '#ffe0a0')
    c, an = np.hypot(pf, rf), np.arctan2(pf, rf)
    cl = t.soft(.070 * (1 + .30 * np.cos(an * 4)) - c, .012) * g * (idn > .35)
    t.shade(.6, t.soft(.12 - c, .05) * g * (idn > .35), '#3c0f08').paint('#1c0a06', cl).raise_(.014, cl)
    t.paint('#1c0806', smoothstep(hot * .8 + v * .5, .75, 1.15) * .75)                 # charred where the fire licks it
    # the cut face: crust, a rim of fat, rose meat in three muscles, the bone
    k = q / .52
    t.paint(t.ramp(k + t.noise(.18, 3, 2) * .05, [(0, '#c8606a'), (.6, '#b84a52'), (.80, '#a03a40'), (.835, '#f4d8b0'), (.93, '#e8b878'), (.97, '#6a2410')]), cut_)
    l = np.clip(t.line([(-.42, ZS + .06), (-.12, ZS + .04), (-.02, ZS - .18), (.05, ZS - .44)], .026, 'back') + t.line([(-.02, ZS + .06), (.18, ZS + .20), (.40, ZS + .24)], .026, 'back'), 0, 1)
    t.paint('#f4d8b0', l * cut_).raise_(-.006, l * cut_)
    f = np.abs(t.noise(.11, 8, 2))
    t.light(.4, t.soft(.05 - f, .035) * cut_ * t.soft(.78 - k, .03), '#ffdcc8')
    t.shade(.5, t.hollow, '#2a0808')


m.add(wet(ham_, roast), 'spit')
# the shank bone beside the iron, and rosemary tucked under a cord
bn = fuse([tube([(.05, -.86, ZS - .06), (.07, -1.02, ZS - .075), (.09, -1.14, ZS - .09)], [.080, .066, .078], 12, 4), ball((.075, .06, .07), 12, 8).move(.145, -1.17, ZS - .06), ball((.070, .06, .07), 12, 8).move(.04, -1.18, ZS - .13)], .022, 4, 700)
m.add(satin(bn, lambda t: (t.paint(t.ramp(t.wy, [(-1.2, '#ecd2a0'), (-.9, '#8a4a22')])), t.shade(.5, t.hollow, '#4a1a0c'))), 'spit')

# ---- the lance: forged square iron, twisted, a blade in front, a crank wheel behind
L0, L1 = -2.30, 1.52
sh = tube([(0, y, ZS) for y in np.linspace(-1.75, L1, 12)], .052, 4, 3, section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], twist=900, sharp=40)
m.add(iron(sh), 'spit')
bo = np.array([(0, .86), (.075, .58), (.145, .26), (.165, .08), (.115, -.02), (.21, -.13), (.05, -.10), (0, -.10)])
bo = np.vstack([bo, (bo * (-1, 1))[::-1][1:-1]])


def head_p(t):
    d_, _ = t._way(t.x, t.z, bo, True, 1)
    t.light(.75, t.soft(.034 - d_, .010), '#fff0e0')
    f = t.soft(.62 - t.z, .06) * t.soft(t.z - .02, .02)
    t.paint('#ff6a12', t.soft(.022 - np.abs(t.x), .008) * f).paint('#ffc24a', t.soft(.009 - np.abs(t.x), .004) * f)


for tw in (0, 90):                                                                # four edges, like a war arrow
    bd = extrude(bo, .060, 0, 1)
    bd.v[:, 1] *= np.interp(np.abs(bd.v[:, 0]), [0, .10, .2], [1.4, .5, .22])
    bd.p0 = bd.v.copy()
    m.add(iron(bd.scale(1 if tw == 0 else .62, 1, 1 if tw == 0 else .9), head_p).rot(90, 0, 0).rot(0, tw, 0).move(0, -1.80, ZS), 'spit')
fk = [tube([(x, .90, ZS + z), (x * 1.0, .74, ZS + z * 1.0), (x * .9, .50, ZS + z * .9)], [.024, .024, 0], 8, 2, sharp=180) for x, z in ((.20, .06), (-.20, .06), (.0, .22), (0, -.20))]      # the fork that holds the ham
m.add(iron(join(fk + [tube([(-.22, .90, ZS + .06), (0, .92, ZS), (.22, .90, ZS + .06)], .028, 8, 3), tube([(0, .90, ZS + .23), (0, .92, ZS), (0, .90, ZS - .21)], .028, 8, 3)])), 'spit')
wl = [ring(.40, .034, 36, 8)] + [tube([(0, 0, 0), (.39 * math.cos(b), .39 * math.sin(b), 0)], [.036, .026], 8, 2) for b in np.linspace(0, 2 * np.pi, 6, endpoint=False)]
wl += [claw(.032, .20, .0, 2).rot(0, 90, 0).rot(0, 0, math.degrees(b)).move(.41 * math.cos(b), .41 * math.sin(b), 0) for b in np.linspace(0, 2 * np.pi, 6, endpoint=False)]
wl.append(ball((.085, .085, .07), 14, 8))
m.add(iron(join(wl)).rot(90, 0, 0).move(0, 1.48, ZS), 'spit')


# ---- the gates: two frames of black iron, their bars drawn to points like a portcullis
def gate(y, k):
    p = [tube([(s * .66, y, .06), (s * .62, y, .5), (s * .46, y, 1.0), (s * .13, y, ZS - .14)], [.060, .052, .048, .050], 8, 4, sharp=180) for s in (-1, 1)]
    p += [tube([(s * .13, y, ZS - .15), (s * .17, y, ZS + .02), (s * .27, y, ZS + .22), (s * .44, y, ZS + .52 * k)], [.052, .050, .040, 0], 8, 4, sharp=180) for s in (-1, 1)]
    p += [tube([(-.15, y, ZS - .15), (0, y, ZS - .13), (.15, y, ZS - .15)], .055, 8, 3, sharp=180)]
    p += [tube([(-.62, y, .50), (.62, y, .50)], .034, 8, 1), tube([(-.50, y, .90), (.50, y, .90)], .030, 8, 1)]
    for x in (-.36, -.12, .12, .36):
        t_ = 1.17 - abs(x) * .55
        p.append(tube([(x, y, .0), (x, y, .10), (x, y, .15), (x, y, .60), (x, y, t_ - .14), (x, y, t_ - .13), (x, y, t_)], [0, .040, .026, .026, .026, .036, 0], 6, 1))
    return p


def gate_p(t):
    d_, _, k_ = t.cells(.12, 4, jitter=.9)
    t.light(.12, smoothstep(d_, .5, .1), '#a8a0b0')
    t.paint('#7a2a0e', smoothstep(.62 - t.wz, 0, .5) * smoothstep(-t.n[:, 1] * np.sign(t.wy), .1, .8) * .5)      # firelight on the inner sides


for y, b, k in ((YF, 'gateF', 1.0), (YB, 'gateB', 1.0)):
    m.add(iron(join(gate(y, k)), gate_p), b)
ft = []
for sx in (-1, 1):                                                                # the runners it stands on
    ft.append(tube([(sx * .66, -1.50, .22), (sx * .66, -1.36, .075), (sx * .66, -1.0, .055), (sx * .66, 1.0, .055), (sx * .66, 1.36, .075), (sx * .66, 1.50, .22)], [0, .050, .055, .055, .050, 0], 8, 4, sharp=180))
m.add(iron(join(ft)), 'hips')

# ---- the trough and its coals: the one light
tr = even(np.array([(-.50, -.84), (.50, -.84), (.56, -.76), (.56, .76), (.50, .84), (-.50, .84), (-.56, .76), (-.56, -.76)]), 56)
tb = slab(tr, [(0, 0, .30), (.6, 0, .30), (.86, 0, .34), (.93, 0, .50), (1.02, 0, .52), (1.04, 0, .49), (.98, 0, .30), (.86, 0, .16), (.5, 0, .13), (0, 0, .13)])


def trough_p(t):
    in_ = t.soft(.93 - np.maximum(np.abs(t.x) / .56, np.abs(t.y) / .84), .03) * smoothstep(t.n[:, 2], -.5, 0)
    for y in np.linspace(-.6, .6, 5):                                             # slits in the wall, fire behind
        w = t.soft(.075 - np.abs(t.y - y), .006) * t.soft(.032 - np.abs(t.z - .36 - .0 * t.y), .005) * smoothstep(np.abs(t.n[:, 0]), .5, .7)
        t.paint('#ff7a14', w).paint('#ffd070', w * t.soft(.016 - np.abs(t.z - .36), .006)).raise_(-.016, w)
    t.paint('#5a1c0a', in_ * .8)


m.add(iron(tb, trough_p), 'hips')
rs, co, gl = np.random.RandomState(4), [], []
bed = slab(tr * .90, [(0, 0, .46), (.5, 0, .455), (.85, 0, .43), (1, 0, .40), (.98, 0, .34), (0, 0, .33)])
bed.paint('#ff5a0c').tint('#ffc23a', smoothstep(np.sin(bed.v[:, 0] * 13) * np.sin(bed.v[:, 1] * 11 + 1), -.2, .8))
m.add(bed.use('glow:#ff7a14'), 'fire')
for i in range(18):
    x, y = rs.uniform(-.42, .42), -.70 + 1.40 * (i + .5) / 18
    r = rs.uniform(.085, .14)
    c = crystal(r, r * 1.5, 6, .3, .8, i).rot(rs.uniform(0, 180), rs.uniform(0, 180), rs.uniform(0, 360)).bevel(r * .14, 1, 20)
    co.append(c.move(x, y, .47 + rs.uniform(0, .05)))


def coal(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#ff8a1e'), (-.4, '#c8380a'), (.1, '#3a1210'), (.7, '#2a2024'), (1, '#6a5c5c')]))
    d_, r_, _ = t.cells(.07, 3, jitter=.9)
    t.paint('#ff7a14', t.soft(.07 - r_, .04) * smoothstep(t.noise(.16, 5, 1), -.2, .3))


m.add(matt(join(co), coal), 'fire')
fl = None
for i in range(10):
    x, y, h = rs.uniform(-.40, .40), -.66 + 1.32 * (i + .5) / 10, rs.uniform(.26, .52)
    w = rs.uniform(.05, .085)
    k = tube([(x, y, .44), (x + rs.uniform(-.03, .03), y, .44 + h * .35), (x + rs.uniform(-.05, .05), y + rs.uniform(-.05, .05), .44 + h * .72), (x + rs.uniform(-.10, .10), y + rs.uniform(-.08, .08), .44 + h)], [w * .8, w, w * .5, 0], 8, 3, sharp=180)
    k.paint('#ff6a10').tint('#ffd864', smoothstep(k.v[:, 2], .44 + h * .75, .46))
    fl = k if fl is None else fl + k
m.add(fl.use('glow:#ff8a1e'), 'fire')

# ---- effects
for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.1, .08, 8 + i)
crumbs(m, 'fx_burst', (0, -3.3, 1.35), 16, 1.1, .085, ('#ff8a1e', '#ffc24a', '#a8431a', '#f0a844'), 1.)
m.add(ring(.62, .06, 48, 8).rot(90, 0, 0).move(0, -3.1, 1.40).paint('#ff9a3a', .85).use('fx'), 'fx_ring', fx=True)
cloche(m, 'fx_ward', (0, 0, .02), 1.95)

# ---- moves: the spit never stops turning
m.stance({'hips': dict(rot=(0, 0, -22))})
turn = lambda a: {'spit': (0, a, 0)}
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 20, hold=s + 24, end=s + 42) for i, s in t]
L = 144
m.clip('idle', L, {**{int(L * i / 8): merge(turn(45 * i), {'fire': dict(scale=(1, 1.10 if i % 2 else .94, 1))}) for i in range(1, 8)}}, loop=True, fx=puff((0, 4), (1, 44), (2, 86)))
R_ = lambda f: f * 24                                                             # it spins up and drives the lance out of the gate
K = {0: {}, 6: turn(20), 12: merge(turn(75), {'slide': dict(loc=(0, .34, 0)), 'fire': dict(scale=(1, 1.35, 1)), 'hips': dict(loc=(0, .10, 0))})}
for f, a in ((14, 130), (16, 215), (18, 310), (20, 410), (22, 520), (24, 630), (26, 740), (28, 840), (31, 940), (35, 1030), (40, 1110), (47, 1180), (56, 1250), (66, 1330)):
    K[f] = turn(a)
K[18] = merge(K[18], {'slide': dict(loc=(0, .36, 0)), 'fire': dict(scale=(1, 1.7, 1))})
K[22] = merge(K[22], {'slide': dict(loc=(0, -1.10, 0)), 'hips': dict(loc=(0, -.55, 0)), 'gateF': (-9, 0, 0)})
K[31] = merge(K[31], {'slide': dict(loc=(0, -1.12, 0)), 'hips': dict(loc=(0, -.56, 0)), 'gateF': (3, 0, 0)})
K[35] = merge(K[35], {'gateF': (0, 0, 0), 'fire': dict(scale=(1, 1.2, 1))})
K[47] = merge(K[47], {'slide': dict(loc=(0, .06, 0)), 'hips': dict(loc=(0, -.10, 0))})
K[56] = merge(K[56], {'slide': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, 0)), 'fire': dict(scale=1)})
m.clip('attack', 72, {f: k for f, k in K.items() if f}, fx=[dict(bone='fx_burst', start=21, peak=31, hold=33, end=42), dict(bone='fx_ring', start=21, peak=29, hold=30, end=38, scale=1.2)], hit=22)
side = lambda y, a, s: merge(turn(a), {'hips': dict(loc=(0, y, 0), rot=(0, 0, 100)), 'fire': dict(scale=(1.03, s, 1))})
m.clip('defend', 60, {5: turn(30), 10: side(0, 70, 1.9), 22: side(.10, 160, 2.1), 34: side(.04, 230, 1.9), 44: side(0, 290, 2.0), 52: turn(330)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=43, end=52)], guard=(9, 45))
H0 = 1e-6
up = {'slide': dict(loc=(0, 0, 2.9))}
K = {0: merge(up, {'hips': dict(loc=(0, 0, 0)), 'gateF': dict(loc=(0, 0, 3.4)), 'gateB': dict(loc=(0, 0, 4.2)), 'fire': dict(scale=(1, .08, 1))}),
     4: {'gateF': dict(loc=(0, 0, 3.4))}, 10: {'gateF': dict(loc=(0, 0, 0)), 'gateB': dict(loc=(0, 0, 3.4))}, 12: {'hips': dict(loc=(0, 0, .03))}, 14: {'gateB': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, 0))},
     17: merge(up, turn(-300)), 24: merge({'slide': dict(loc=(0, 0, -.05))}, turn(-220)), 27: {'slide': dict(loc=(0, 0, .05)), 'fire': dict(scale=(1, .08, 1))}, 30: merge({'slide': dict(loc=(0, 0, 0))}, turn(-150)),
     33: {'fire': dict(scale=(1.05, 2.3, 1.05))}, 38: turn(-70), 42: {'fire': dict(scale=(1, 1.3, 1))}}
m.clip('summon', 60, K, fx=puff((0, 14)))
fl_ = merge({'gateF': dict(loc=(0, -.10, -.24), rot=(76, 0, 0)), 'gateB': (0, 0, 0), 'slide': dict(loc=(0, -.12, -.30), rot=(27, 0, 0)), 'fire': dict(scale=(1, .10, 1))}, turn(150))
m.clip('defeat', 58, {8: merge(turn(30), {'fire': dict(scale=(1, 1.5, 1))}), 14: merge(turn(60), {'gateF': (-10, 0, 0)}), 24: fl_, 28: merge(fl_, {'slide': dict(loc=(0, -.12, -.25), rot=(24, 0, 0))}), 33: fl_, 58: fl_})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=5, zoom=1.08, fov=36, shift=(-.095, -.04)))
