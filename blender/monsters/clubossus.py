"""Clubossus: a club sandwich as a titan knight. Three storeys of toast are his breastplate, two quarters of a club sandwich his shoulders, the pick is
his lance, and the head is a black iron oven helm with gas flame for a crest."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('clubossus', 'Clubossus, the Whole Feast', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad', 'porkullis'], attribute='LIGHT', type='Beast', level=8,
            atk=3100, defense=2700, accent='#ff6a4d', range='melee', reach=4.8,
            lore='Four called for him and all four were in him. While the pick stands he cannot fall apart; so nobody asked what happens when he draws it.')
lids_as_light(m)
HIP, FOOT, SH, EL, WR, H, S = (.46, 1.30), (.62, .36), (1.12, 2.62), (1.66, 2.22), (2.16, 1.86), .33, .36
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, 1.30), (0, 0, 1.55), 'root')
LAY = []
for i, z in enumerate((1.60, 1.70, 1.84, 2.06, 2.28, 2.40, 2.52)):
    LAY.append(m.bone(f'lay{i + 1}', (0, 0, z), (0, 0, z + .10), LAY[-1] if LAY else 'hips'))
TOP = LAY[-1]
m.bone('head', (0, -.16, 2.80), (0, -.16, 3.30), TOP)
biped(m, HIP, FOOT, SH, EL, WR, trunk=TOP, knee=-.10)
m.bone('pad.L', (1.02, 0, 2.70), (1.5, 0, 2.95), TOP)
m.bone('tas.L', (.50, 0, 1.45), (.72, 0, .95), 'hips')
fc = np.array((.115, -.545, 3.13))
m.bone('lids', (0, fc[1], fc[2]), (0, fc[1], fc[2] + .1), 'head')
m.bone('flame', (0, .02, 3.36), (0, .2, 3.7), 'head')
m.chain('cape', [(0, .58, 2.70), (0, .80, 2.05), (0, .95, 1.35), (0, 1.05, .60)], TOP)
m.mirror_bones()
g_ = grip(WR, EL, H) * (-1, 1, 1)
m.bone('lance', g_, g_ + (0, 0, .5), 'hand.R')
m.bone('fx_burst', (0, -4.9, 1.5), (0, -4.9, 2.0), 'root')
m.bone('fx_ring', (0, -4.7, 1.5), (0, -4.7, 2.0), 'root')
m.bone('fx_ward', (0, -2.2, 2.0), (0, -2.2, 2.6), 'root')

# ---- three storeys: narrow at the belt, wide at the shoulders; the filling is the muscle between the plates
def slice_of(w, d):
    return even(np.array(spline(np.array([(0, -d), (.55, -d * .98), (.86, -d * .84), (1, -d * .42), (1.02, d * .1), (1, d * .6), (.80, d), (.4, d * 1.02), (0, d),
                                          (-.4, d * 1.02), (-.80, d), (-1, d * .6), (-1.02, d * .1), (-1, -d * .42), (-.86, -d * .84), (-.55, -d * .98), (0, -d)]) * (w, 1), 6))[:-1], 60)


T1, T2, T3 = slice_of(.66, .50), slice_of(.92, .60), slice_of(1.20, .70)


def toast_plate(o, seed, grill=.30):
    def fn(t):
        q, _ = t._way(t.x, t.y, o, True, 1)
        face = smoothstep(np.abs(t.n[:, 2]), .5, .75)
        toasted(t, o, seed)
        t.paint(t.ramp(t.n[:, 2], [(-.6, DARK), (.1, '#8f4818'), (.6, MID)]), (1 - face) * .85).shade(.30, face, TOAST)
        g = t.stripes(t.x * .8 + t.y, grill, .24, .02, .4, seed, .02) * face * t.soft(q - .10, .04)
        t.paint('#3a180c', g * .85).raise_(-.012, g)
        t.paint(DARK, face * t.soft(.055 - q, .02))
        t.shade(.5, t.hollow, '#3a120c')
    return fn


def storey(o, h, z, bone, seed):
    m.add(matt(cutlet(o, h, .30), toast_plate(o, seed)).move(0, 0, z), bone)


storey(T1, .24, 1.36, 'hips', 5)
mid1 = (T1 + T2) / 2
m.add(lettuce(T1 * 1.06, inner=.6, out=.17, waves=11, amp=.06, droop=.10, seed=2, seg=88, rows=4).move(0, 0, 1.63), 'lay1')
m.add(hamfold(T1 * 1.10, inner=.6, out=.10, waves=8, amp=.04, thick=.085, droop=.02, seed=5, seg=72, rows=4).move(0, 0, 1.70), 'lay2')


def molten(o, h, z, bone, seed, run):
    R = np.hypot(*o.T).max()
    m.add(melt(o, [(0, h), (R * .5, h), (R * .9, h), (R * .97, h * .75), (R, h * .2), (R, -h * .5), (R * .985, -.42)], lambda a: R + .10 + drips(11, 0, run, .09, seed)(a), .040, rows=8).move(0, 0, z), bone)


molten(mid1, .09, 1.74, 'lay2', 3, (.0, .20))
storey(T2, .24, 1.83, 'lay3', 8)
m.add(matt(cutlet((T2 + T3) / 2 * .98, .22, .46, wave=lambda s, k: ((.022 * np.sin(s * 6.283 * 9 + 1) + .012 * np.sin(s * 6.283 * 21)) * (k > .7), 0)), meat).move(0, 0, 2.07), 'lay4')
molten((T2 + T3) / 2 * .99, .08, 2.27, 'lay5', 8, (.0, .24))
tm = [(x, y, .33, -2 * y, 2 * x) for x, y in ((-.72, -.34), (.72, -.34), (-.80, .26), (.80, .26), (-.27, .44), (.27, .44))]
m.add(tomatoes(tm, .11).move(0, 0, 2.35), 'lay5')
m.add(lettuce(T3 * .96, inner=.6, out=.18, waves=13, amp=.06, droop=.09, seed=7, seg=100, rows=4).move(0, 0, 2.50), 'lay6')
storey(T3, .28, 2.52, 'lay7', 11)

# the burner on his breast: an iron ring, a ring of small blue flames, oven light in the middle
bc, bn_ = np.array((0, -.70, 2.13)), (0, -1, .12)
m.add(iron(ring(.235, .055, 32, 10)).aim(bc, bn_, (0, 0, 1)), 'lay4')
m.add(iron(lathe([(0, 0), (.21, 0), (.24, .04), (.22, .10)], 28)).aim(bc + (0, .10, 0), bn_, (0, 0, 1)), 'lay4')
core = ball((.135, .135, .075), 22, 10)
m.add(core.paint(OVEN).tint('#fff2c0', smoothstep(np.hypot(core.v[:, 0], core.v[:, 1]), .10, .0)).aim(bc + (0, -.02, 0), bn_, (0, 0, 1)).use('glow:' + OVEN), 'lay4')
bl = [tube([(.17 * math.cos(a), .17 * math.sin(a), .0), (.185 * math.cos(a), .185 * math.sin(a), .06), (.17 * math.cos(a), .17 * math.sin(a), .13)], [.022, .026, 0], 6, 2, sharp=180) for a in np.linspace(0, 6.283, 12, endpoint=False)]
bf = bl[0]
for x in bl[1:]:
    bf = bf + x
m.add(bf.paint('#3f86ff').aim(bc, bn_, (0, 0, 1)).use('glow:#1f6bff'), 'lay4')

# ---- shoulders: a quarter of a club sandwich each, its point thrown up and back
tri = even(np.array(spline(np.array([(-.52, -.60), (-.30, -.66), (.10, -.44), (.62, -.10), (.92, .10), (.62, .22), (.05, .48), (-.34, .66), (-.54, .58), (-.56, 0), (-.52, -.60)]), 5))[:-1], 48)


def wedge():
    out = []
    for z, sd in ((-.20, 21), (.16, 23)):
        out.append(matt(cutlet(tri, .15, .28), toast_plate(tri, sd, .24)).move(0, 0, z))
    out.append(lettuce(tri * .96, inner=.55, out=.13, waves=9, amp=.045, droop=.06, seed=6, seg=66, rows=4).move(0, 0, -.03))
    out.append(hamfold(tri * .94, inner=.55, out=.09, waves=7, amp=.03, thick=.07, droop=.0, seed=7, seg=56, rows=4).move(0, 0, .04))
    R = np.hypot(*tri.T).max()
    out.append(melt(tri * .97, [(0, .05), (R * .5, .05), (R * .95, .05), (R, .02), (R, -.08), (R * .985, -.30)], lambda a: R + .05 + drips(8, 0, (0, .15), .10, 4)(a), .034, rows=8).move(0, 0, .09))
    # an iron pin holds it, its head a stud
    out.append(iron(join([ball((.10, .10, .07), 14, 8).move(-.10, 0, .33), tube([(-.10, 0, -.26), (-.10, 0, .3)], .04, 8, 2)])))
    return out


for g in wedge():
    m.add(g.rot(0, -27, 0).rot(0, 0, 14).move(1.30, .06, 2.90), 'pad.L', mirror=True)

# ---- helm: a round oven of black iron, a hard brow, a grate over the fire
hz, hy = 3.10, -.24


def helm_warp(v):
    f = smoothstep(-v[:, 1], .05, .30)
    v[:, 1] -= f * .07 * np.exp(-(v[:, 0] / .10) ** 2)                            # a keel down the middle
    return v


hm = lathe([(0, -.32), (.16, -.33), (.235, -.27), (.265, -.10), (.285, .06), (.275, .14), (.235, .24), (.14, .31), (0, .335)], 40, 3).scale(1.0, 1.12, 1.).warp(helm_warp)


def helm_p(t):
    z, x = t.wz - hz, np.abs(t.wx)
    f = smoothstep(-t.n[:, 1], .1, .4)
    d = z - (.035 + .32 * np.clip(x - .02, 0, 1))                                  # the slot falls towards the nose
    s = t.soft(.062 - np.abs(d), .005) * f * t.soft(.225 - x, .01) * t.soft(x - .022, .006)
    t.paint('#0b0508', s).raise_(-.020, s)
    t.paint('#b06a2a', np.clip(t.soft(.078 - np.abs(d), .004) * t.soft(.24 - x, .01) - s, 0, 1) * f * .8)      # a line of brass round it
    for i in range(5):                                                             # the grate of the oven door
        w = t.soft(.017 - np.abs(t.wx - (i - 2) * .072), .004) * f * t.soft(-.085 - z, .008) * t.soft(z + .255, .008)
        t.paint('#ff8a1e', w).paint('#ffd98a', w * t.soft(.007 - np.abs(t.wx - (i - 2) * .072), .003)).raise_(-.016, w)
    for z0 in (.155, -.285):
        b = t.band(z, z0, .030, .004)
        t.paint('#b06a2a', b).raise_(.010, b)


m.add(iron(hm, helm_p).move(0, hy, hz), 'head')
bw = tube([(-.30, .06, .10), (-.23, -.20, .115), (-.10, -.345, .085), (0, -.40, .045), (.10, -.345, .085), (.23, -.20, .115), (.30, .06, .10)], [(.030, .024), (.042, .030), (.046, .032), (.05, .034), (.046, .032), (.042, .030), (.030, .024)], 8, 5, sharp=180)
m.add(iron(bw).move(0, hy, hz + .035), 'head')
hn = tube([(.24, .02, .10), (.42, .06, .17), (.60, .16, .36), (.64, .30, .66), (.56, .42, .92)], [.075, .078, .062, .040, 0], 12, 5, sharp=180)     # two meat hooks as horns
m.add(iron(hn, lambda t: t.paint('#b06a2a', t.band(t.z, .20, .045, .006))).move(0, hy, hz), 'head', mirror=True)
hv = lambda x: hz + .035 + .32 * x
for s in (1, -1):
    e = plate([(-.092, -.042), (-.01, .018), (.105, .064), (.075, .006), (-.02, -.050)], .012, .014, 2, 3, 180)
    e.paint(OVEN).tint('#fff0b8', smoothstep(np.abs(e.p0[:, 0]), .07, .01))
    if s < 0:
        e = e.mirrored()
    m.add(e.rot(0, 0, s * 22).move(s * .115, hy - .305, hv(.115)).use('glow:' + OVEN), 'lids')
fl = flames((0, hy + .06, hz + .28), 7, .80, .10, (0, 1.1), 110, axis='y', seed=3)
m.add(fl, 'flame')
# the ruff behind the head
m.add(lettuce(circle(.36, 60), inner=.4, out=.24, waves=9, amp=.06, droop=-.10, seed=9, seg=76, rows=5).rot(14, 0, 0).move(0, .0, 2.84), TOP)

# ---- limbs: baked crust in rolls, burnt lips, black iron at the ends
def roll_limb(pts, r, bones, lo, hi, n=16):
    L = np.linalg.norm(np.diff(np.array(pts), axis=0), axis=1).sum()
    m.add(satin(tube(pts, r, n, 5, sharp=180), armour(lo, hi, .17, .7)), bones=bones, power=9, mirror=True)


mid = ((HIP[0] + FOOT[0]) / 2, -.10, (HIP[1] + FOOT[1]) / 2)
E3, W3, S3 = np.array((EL[0], .03, EL[1])), np.array((WR[0], 0, WR[1])), np.array((SH[0], 0, SH[1]))
roll_limb([S3 - (.2, 0, -.05), S3, S3 * .5 + E3 * .5, E3], [.20, .235, .215, .14], ['arm1.L'], 1.6, 2.7)
A = lambda t, o=(0, 0, 0): E3 * (1 - t) + W3 * t + np.array(o)
roll_limb([A(-.10), A(.10), A(.38), A(.70), A(.93), A(1.02)], [.14, .235, .275, .235, .20, .16], ['arm2.L'], 1.3, 2.4, 18)
K3, F3, H3 = np.array(mid), np.array((FOOT[0], 0, FOOT[1])), np.array((HIP[0], 0, HIP[1]))
roll_limb([H3 + (-.05, 0, .12), H3, H3 * .5 + K3 * .5, K3 + (0, 0, .06)], [.22, .30, .29, .18], ['leg1.L'], .5, 1.7, 18)
B2 = lambda t: K3 * (1 - t) + F3 * t
roll_limb([B2(-.02), B2(.18), B2(.45), B2(.8), B2(1.05)], [.17, .275, .27, .225, .20], ['leg2.L'], .0, 1.3, 18)
d = (W3 - E3) / np.linalg.norm(W3 - E3)
cuff = lathe([(.17, -.10), (.235, -.06), (.265, .06), (.30, .16), (.27, .155), (.20, .06)], 24, 2)
m.add(iron(cuff, lambda t: t.paint('#b06a2a', t.band(t.z, .13, .035, .005))).rot(180, 0, 0).aim(W3 - d * .10, d, (0, -1, 0)), 'arm2.L', mirror=True)
fs = fist(H)
m.add(iron(fs).aim(W3, d, (0, 0, 1)).mirrored(), 'hand.R')
m.add(iron(closed(H)).aim(W3, d, (0, 0, 1)), 'hand.L')
elb = lathe([(0, .20), (.07, .12), (.15, .05), (.17, -.02), (0, -.02)], 16, 2)     # points at elbow and knee, all sweeping back or out
m.add(iron(elb).aim(E3 + (.02, .10, .02), (.35, .9, .1), (0, 0, 1)), 'arm2.L', mirror=True)
kn = plate([(0, .30), (.17, .10), (.13, -.14), (0, -.26), (-.13, -.14), (-.17, .10)], .05, .11, 3, 2, 180)
m.add(iron(kn, lambda t: t.paint('#b06a2a', t.soft(.030 - (.17 - np.hypot(t.x, t.z * .62)), .006) * 0)).move(K3[0], K3[1] - .22, K3[2] + .06), 'leg2.L', mirror=True)
bt = fuse([tube([(0, 0, .30), (0, .02, .05), (0, .0, -.18)], [.20, .20, .24], 14, 3), tube([(0, .26, -.20), (0, -.10, -.17), (0, -.36, -.23), (0, -.54, -.27)], [(.20, .15), (.27, .21), (.24, .15), (.12, .08)], 14, 4)], .04, 4, 900)
bt.v[:, 2] = np.maximum(bt.v[:, 2], -.36)


def boot_p(t):
    for y in (-.12, -.30, -.46):                                                 # three lames
        k = t.wy - y
        t.shade(.6, t.band(k, 0, .020, .006) * smoothstep(t.n[:, 2], -.1, .3), '#0a0608').light(.25, t.band(k, .022, .018, .006) * smoothstep(t.n[:, 2], .1, .5), '#e8d8d0').raise_(.010, t.soft(k, .01) * t.soft(.16 - k, .01))


m.add(iron(bt, boot_p).move(FOOT[0], 0, FOOT[1]), 'foot.L', mirror=True)
# plates of toast over the hips
ts = cutlet(tri * .62, .11, .28)
m.add(matt(ts, toast_plate(tri * .62, 31, .20)).rot(90, 0, 0).rot(0, 90, 0).rot(8, -10, 24).move(.62, -.24, 1.16), 'tas.L', mirror=True)

# ---- the lance: a pick as long as he is high, a blade of black iron, the olive as pommel
gx, gy, gz = g_


def wood(t):
    t.paint(t.ramp(t.n[:, 0] * .5 + .5, [(0, '#5a2c14'), (.6, '#a5672c'), (1, '#e0ae62')]))
    t.shade(.4, t.stripes(np.arctan2(t.y, t.x) * .06 + t.z * .10, .30, .22, soft=.012), DARK)


m.add(matt(tube([(gx, gy, gz - 1.25), (gx, gy, gz), (gx, gy, gz + 1.7)], [.052, .060, .062], 12, 3), wood), 'lance')
bo = np.array([(0, 1.25), (.10, .86), (.17, .44), (.15, .20), (.26, .02), (.30, -.16), (.13, -.06), (.055, -.14), (0, -.16)])
bo = np.vstack([bo, (bo * (-1, 1))[::-1][1:-1]])


def blade_p(t):
    d_, _ = t._way(t.x, t.z, bo, True, 1)
    t.light(.75, t.soft(.040 - d_, .012), '#fff0e0')
    f = t.soft(.020 - np.abs(t.x), .006) * t.soft(.80 - t.z, .1) * t.soft(t.z - .10, .02)
    t.paint('#ff8a1e', f).raise_(-.012, f)


bd = extrude(bo, .075, .024, 1)
bd.v[:, 1] *= np.interp(np.abs(bd.v[:, 0]), [0, .12, .3], [1.5, .55, .35])
bd.p0 = bd.v.copy()
m.add(iron(bd, blade_p).move(gx, gy, gz + 1.82), 'lance')


def olive(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#2f4208'), (.1, '#6f8f1c'), (.9, '#b8cf4e')]))
    q = np.arccos(np.clip(-t.z / (np.linalg.norm(t.p, axis=1) + 1e-6), -1, 1))
    t.shade(.6, t.band(q, .52, .10, .03), '#2a3408').paint('#d9281c', t.soft(.46 - q, .02))


m.add(wet(ball((.19, .19, .25), 22, 14), olive).move(gx, gy, gz - 1.32), 'lance')
pn = tatter(.05, .20, .62, 8, 8, 2, 1.2, .05, 4, .018)                             # a pennant under the blade
m.add(matt(pn, banner_cloth(.11, .62)).rot(0, -78, 0).move(gx - .05, gy, gz + 1.45), 'lance')

# ---- the cape: his table cloth
cp = tatter(.62, 1.28, 2.25, 26, 14, 5, 2.6, .17, 3, .03)


def fall(v):
    u = np.clip(-v[:, 2] / 2.25, 0, 1)
    v[:, 1] += .62 + .42 * u ** .8 - .20 * (v[:, 0] / 1.28) ** 2
    v[:, 2] += 2.80
    return v


m.add(matt(cp, banner_cloth(.235, 2.25)).warp(fall), bones=['cape1', 'cape2', 'cape3'], power=5)

crumbs(m, 'fx_burst', (0, -4.9, 1.5), 18, 1.6, .13, ('#e3261a', CREAM, '#3f86ff', CHEESE), 1.)
g = ring(1.0, .10, 56, 10).rot(90, 0, 0).move(0, -4.7, 1.5).use('fx')
m.add(g.paint(OVEN, .85), 'fx_ring', fx=True)
napkin(m, 'fx_ward', (0, -2.2, 2.0), 1.9, n=4)

# ---- moves
B = dict(out=(1, .55, -.25), hold=.35)
UP = lambda x, y: ((x, y, 1), (.2, -1, y))
AIM = lambda x, y, z: ((x, y, z), (0, z, 1))
m.stance(P(m, stand(m, {'hips': dict(loc=(0, -.02, -.07), rot=(5, 0, -24)), 'lay3': (3, 0, 0), 'lay7': (4, 2, -6), 'head': (2, 0, 24), 'cape1': (6, 0, 0)}, (.86, -.52, .36), (-.80, .46, .36), (20, -34)),
           L=(1.52, -.95, 1.62), R=(-1.72, -.42, 1.92), lance=UP(-.42, -.22), hand_L=((.2, -.5, -.7), (-.8, -.5, .2)), **B))
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
CW = [dict(bones=['cape1', 'cape2', 'cape3'], axis='x', amp=4, lag=.14)]
HL = ((.2, -.5, -.7), (-.8, -.5, .2))
m.clip('idle', 96, {48: P(m, {'hips': dict(loc=(0, 0, -.045)), 'lay5': (2, 0, 1), 'head': (2, 0, -7), 'flame': dict(scale=1.14), **both('pad', 0, 2, 0)}, L=(1.54, -.97, 1.55), R=(-1.74, -.42, 1.86), lance=UP(-.44, -.20), hand_L=HL, **B),
                    24: {'flame': dict(scale=.92)}, 72: {'flame': dict(scale=.95)}}, loop=True, wave=CW)
thrust = lambda y, z: P(m, {'hips': dict(loc=(0, -.85, -.26), rot=(20, 0, 50)), 'lay5': (8, 0, 14), 'lay7': (0, 0, 8), 'head': (-24, 0, -56)}, L=(1.55, .30, 2.0), R=(-.10, y, z), lance=AIM(.02, -1, -.10), **B)
m.clip('attack', 78, {
    14: P(m, {'hips': dict(loc=(0, .24, -.06), rot=(-6, 0, -26)), 'lay5': (-8, 0, -12), 'head': (6, 0, 36)}, L=(1.20, -1.20, 2.20), R=(-1.45, 1.00, 2.30), lance=AIM(.18, -1, .10), **B),
    19: P(m, {'hips': dict(loc=(0, .27, -.08), rot=(-7, 0, -28)), 'lay5': (-9, 0, -13), 'head': (6, 0, 38), 'flame': dict(scale=1.35)}, L=(1.20, -1.22, 2.22), R=(-1.45, 1.05, 2.32), lance=AIM(.18, -1, .10), **B),
    25: thrust(-2.55, 1.72), 37: thrust(-2.60, 1.68),
    54: P(m, {'hips': dict(loc=(0, -.30, -.04), rot=(4, 0, 6)), 'head': (0, 0, -2), 'flame': dict(scale=1)}, L=(1.45, -1.05, 1.75), R=(-1.55, -.75, 1.95), lance=UP(-.2, -.55), **B),
}, fx=[dict(bone='fx_burst', start=24, peak=36, hold=38, end=48), dict(bone='fx_ring', start=24, peak=33, hold=34, end=43, scale=1.2)], hit=25, wave=CW,
    ik={'foot.R': {17: (0, 0, 0), 21: (0, -.75, .24), 25: (0, -1.45, 0), 44: (0, -1.45, 0), 51: (0, -.75, .20), 59: (0, 0, 0)}, 'foot.L': {40: (0, 0, 0)}})
bar = lambda y: P(m, {'hips': dict(loc=(0, y, -.22), rot=(8, 0, 20)), 'lay5': (6, 0, 2), 'head': (8, 0, -14), 'flame': dict(scale=.8)}, L=(.80, -1.42 + y, 2.10), R=(-.85, -1.42 + y, 2.02), lance=((1, -.05, .16), (0, -1, 0)), hand_L=((-.3, -.2, 1), (0, -1, 0)), **B)
m.clip('defend', 64, {10: bar(0), 24: bar(.14), 46: bar(.02)}, fx=[dict(bone='fx_ward', start=6, peak=13, hold=46, end=55)], guard=(9, 48), wave=CW)
K = {}
last = stack_in(K, LAY, 4, 5, 6, 1.35, .05)
H0 = 1e-6
ARM = [b + s for b in ('arm1', 'pad') for s in ('.L', '.R')]
low = {'hips': dict(loc=(0, 0, -.42), rot=(6, 0, 0)), 'lids': shut(1), 'head': dict(scale=H0), 'cape1': dict(scale=H0), 'flame': dict(scale=H0), **{b: dict(scale=H0) for b in ARM}}
K[0], K[last + 3] = merge(K.get(0, {}), low), merge(K.get(last + 3, {}), low)
K[last + 10] = merge(K.get(last + 10, {}), {'pad.L': dict(scale=1), 'pad.R': dict(scale=1), 'head': dict(scale=1, rot=(26, 0, 0)), 'lids': shut(1)})
K[last + 16] = merge(P(m, {'hips': dict(loc=(0, 0, -.30), rot=(8, 0, 6)), 'head': (26, 0, -4), 'lids': shut(1), 'cape1': dict(scale=1)}, L=(1.05, -1.0, 1.50), R=(-1.15, -.85, 1.60), lance=UP(-.1, -.1), **B), {b: dict(scale=1) for b in ARM})
K[last + 22] = {'flame': dict(scale=H0), 'lids': shut(1)}
K[last + 26] = {'flame': dict(scale=1.5), 'lids': (0, 0, 0)}
K[last + 30] = P(m, {'hips': dict(loc=(0, 0, .04), rot=(-6, 0, 4)), 'lay5': (-7, 0, 0), 'head': (-8, 0, 0)}, L=(1.9, -.55, 2.25), R=(-1.70, -.45, 2.75), lance=UP(-.25, -.05), **B)
K[last + 42] = P(m, {'hips': dict(loc=(0, 0, .03), rot=(-5, 0, 4)), 'lay5': (-6, 0, 0), 'head': (-6, 0, 0), 'flame': dict(scale=1.05)}, L=(1.9, -.55, 2.20), R=(-1.70, -.45, 2.70), lance=UP(-.25, -.05), **B)
m.clip('summon', last + 60, K, wave=[dict(bones=['cape2', 'cape3'], axis='x', amp=4, lag=.14)])
off = lambda q: {'lay7': dict(loc=(-.40 * q, -.10 * q, .02), rot=(3 * q, -16 * q, 10 * q)), 'lay5': dict(loc=(.22 * q, 0, 0), rot=(0, 7 * q, 0)), 'lay4': dict(loc=(-.16 * q, .10 * q, 0), rot=(0, 0, -8 * q)), 'lay3': dict(loc=(.26 * q, .06 * q, 0), rot=(0, 8 * q, -6 * q)), 'lay2': dict(loc=(-.14 * q, 0, 0)), 'lay1': dict(loc=(-.08 * q, 0, 0)),
                 'pad.L': dict(loc=(.15 * q, -.1 * q, -.25 * q), rot=(0, 30 * q, 0)), 'pad.R': dict(loc=(-.12 * q, -.1 * q, -.30 * q), rot=(0, -34 * q, 0))}
down = {'hips': dict(loc=(0, .10, -.62), rot=(12, 0, 4)), 'head': (34, 0, 14), 'flame': dict(scale=.05), 'lids': shut(1), **both('leg1', -52, 0, 8), **both('leg2', 96, 0, 0), **both('foot', -10, 0, 0), **both('arm1', -14, 26, 0), 'cape1': (-14, 0, 0)}
loose(m, 'defeat', 66, {10: {'hips': dict(loc=(0, .05, .02), rot=(-8, 0, 0)), 'head': (-14, 0, 0), 'flame': dict(scale=1.2)}, 24: merge(down, off(.4)), 27: merge(down, {'hips': dict(loc=(0, .10, -.58))}, off(.55)), 38: merge(down, off(1)), 66: merge(down, off(1))})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=8, pitch=-9, zoom=1.32, fov=44, shift=(-.03, 0)))
