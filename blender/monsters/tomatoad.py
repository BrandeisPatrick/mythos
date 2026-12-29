"""Tomatoad: a cauldron of tomatoes at the moment it boils over, and nothing else. Black iron on a chain between three spears, coals below, the brew itself the light."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('tomatoad', 'Tomatoad, the Boiling Over', deck='Kitchen', role='normal', attribute='WATER', type='Beast', level=2,
            atk=1000, defense=1100, accent='#ff8a1e', range='melee', reach=3.0,
            lore='Ripe since the first of July and on the fire ever since. Nobody stirs it any more. It has begun to stir by itself.')
ZP, ZT, PS = 1.06, 2.32, 1.25                                                    # middle of the pot, the crossing of the spears, how big kettle and brew are
big = lambda g: g.move(0, 0, -ZP).scale(PS, PS, PS).move(0, 0, ZP)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, ZT), (0, 0, ZT + .3), 'root')
m.bone('pot', (0, 0, ZT - .10), (0, 0, ZT - .5), 'hips')                          # it swings from the crossing
m.bone('brew', (0, 0, ZP + .38), (0, 0, ZP + .7), 'pot')
m.bone('fire', (0, 0, .10), (0, 0, .4), 'root')
STP = [(-.25, -.1, 1.68), (.25, .1, 1.63)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, np.array(p) + (0, 0, .4), 'root')
for i in range(3):
    m.bone(f'fx_glob{i + 1}', (0, -.75, 1.5), (0, -.75, 1.8), 'root')
m.bone('fx_burst', (0, -2.9, .5), (0, -2.9, .9), 'root')
m.bone('fx_shock', (0, -2.9, .02), (0, -2.9, .3), 'root')
m.bone('fx_ward', (0, 0, .02), (0, 0, .4), 'root')

pt = lathe([(0, -.46), (.22, -.45), (.42, -.36), (.545, -.14), (.56, .04), (.50, .20), (.445, .27), (.455, .315), (.525, .345), (.535, .375), (.49, .385), (.435, .355), (.42, .28), (.40, .22), (0, .20)], 46, 2)


def pot_p(t):
    forged(t)
    q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    for z, w in ((-.02, .030), (.16, .022)):
        b = t.band(t.z, z, w, .006) * t.soft(q - .4, .02)
        t.raise_(.012, b).light(.25, t.band(t.z, z + w * .4, .010, .004) * t.soft(q - .4, .02), '#d8d0dc')
    n = 14                                                                        # a cast frieze: flames, our own
    k = (a / 6.2832 * n) % 1 - .5
    f = t.soft(.038 * (1 - np.clip((t.z - .02) / .115, 0, 1)) ** .7 - np.abs(k * 6.2832 / n * .55 + .012 * np.sin((t.z - .02) * 40)), .004) * t.soft(t.z - .022, .004) * t.soft(.135 - t.z, .004) * t.soft(q - .4, .02)
    t.paint('#8a4a20', f * .8).raise_(.010, f)
    h = smoothstep(-t.z, .10, .45)                                                # the bottom glows with heat
    t.paint('#8a1c06', h * .8).paint('#ff5a10', smoothstep(-t.z + t.noise(.2, 3, 2) * .06, .34, .50) * .85)


m.add(big(iron(pt, pot_p).move(0, 0, ZP)), 'pot')
# the brew: a boiling dome that runs over the lip in long tongues
br = drape([(0, .06), (.18, .055), (.34, .03), (.45, .02), (.515, .0), (.555, -.045), (.545, -.10), (.50, -.17), (.53, -.27), (.575, -.38), (.575, -.52), (.50, -.70)], lambda a: .44 + drips(9, 0, (.05, .62), .16, 6)(a), 84, 13, .036)
br.v[:, 2] += (np.hypot(br.v[:, 0], br.v[:, 1]) < .42) * (.030 * np.sin(br.v[:, 0] * 17 + 1) * np.sin(br.v[:, 1] * 15))


def brew_p(t):
    q = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#3c0608'), (0, '#8a1410'), (.6, '#b8261a'), (1, '#d23a1e')]))
    s = np.arctan2(t.y, t.x) + q * 7
    w = t.noise(.13, 4, 2, on=(np.cos(s) * q, np.sin(s) * q, q * 0))
    top = t.soft(.42 - q, .04)
    t.paint('#ff6a14', smoothstep(w, .15, .75) * top).paint('#ffc24a', smoothstep(w, .55, 1.) * top)      # fire seen through the swirl
    t.light(.35, t.band(t.z, .05, .024, .016), '#ffb08a')
    m_, k = t.spots(.11, .018, 5, vary=.7, jitter=.95)
    t.light(.35, t.band(m_, .5, .5, .1) * top, '#ffd9a0').raise_(.012, m_ * top)
    t.shade(.4, t.hollow, '#2a0406')


m.add(big(wet(br, brew_p).move(0, 0, ZP + .385)), 'brew')
hf = []
for x, y, r, tx, ty in ((-.20, -.16, .165, -24, -20), (.20, -.10, .15, -10, 26), (.02, .20, .155, 26, 4), (-.27, .13, .10, 10, -30)):      # halves of tomato, cut side out
    pr = [(0, .0), (r * .6, .0), (r * .97, -.004), (r, -.03), (r * .92, -.09), (r * .6, -.15), (0, -.17)]
    g = lathe(pr, 26, 2)
    q = g.v / (r, r, 1)
    g.rot(tx, ty, 0).move(x, y, ZP + .47)
    g.p0 = q
    hf.append(g)


def half_p(t):
    q = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.z, [(-.17, '#4a0a0a'), (0, '#a81c14')]))
    tomato_cut(t, t.x * .16, t.y * .16, .16, t.soft(t.z + .012, .006) * t.soft(.97 - q, .02), 6)
    t.shade(.25, 1., '#5a0a10')
    t.paint('#2a0806', t.band(q, .93, .10, .03) * t.soft(t.z + .012, .006) * .5)


m.add(big(wet(join(hf), half_p)), 'brew')
bb = [ball(r, 14, 8).move(x, y, ZP + .43 + z) for x, y, z, r in ((.05, -.27, .02, .075), (-.06, .02, .05, .095), (.30, .14, .0, .065), (-.36, -.02, .0, .055), (.13, .05, .06, .05))]
b0 = bb[0]
for x in bb[1:]:
    b0 = b0 + x
m.add(big(b0.paint('#ff5a12').tint('#ffd070', smoothstep(b0.normals()[:, 2], .1, 1)).use('glow:#ff7a1e')), 'brew')
# the bail and the chain
bl = tube([(.65, 0, ZP + .42), (.62, 0, ZP + .68), (.36, 0, ZP + .91), (0, 0, ZP + .98), (-.36, 0, ZP + .91), (-.62, 0, ZP + .68), (-.65, 0, ZP + .42)], .032, 8, 5, sharp=180)
ln = []
zz = ZP + .965
for i in range(3):
    k = ring(.050, .019, 14, 6).scale(1, 1.5, 1).rot(90, 0, 0).rot(0, 0, 90 * (i % 2)).move(0, 0, zz + .055 + i * .083)
    ln.append(k)
m.add(iron(join([bl] + ln + [ball(.058, 10, 6).move(s * .65, 0, ZP + .42) for s in (1, -1)])), 'pot')
# a ladle, left where the last cook stood
ld = tube([(.16, .16, ZP + .42), (.30, .27, ZP + .72), (.42, .36, ZP + 1.0), (.47, .38, ZP + 1.09), (.44, .35, ZP + 1.12)], [.020, .017, .019, .017, .012], 8, 4, sharp=180)
m.add(big(iron(ld)), 'pot')

# ---- three spears, crossed, their heads up
rgs = []
for i, a in enumerate(np.radians((-90, 30, 150))):
    f = np.array((1.08 * math.cos(a), 1.08 * math.sin(a), 0))
    t_ = np.array((0, 0, ZT))
    b = a + math.radians(14)
    d = (t_ - f) / np.linalg.norm(t_ - f)
    off = np.array((-math.sin(a), math.cos(a), 0)) * .068
    m.add(iron(tube([f + off, (f + t_) / 2 + off, t_ + off, t_ + off + d * .30], [.050, .047, .044, .041], 8, 2, sharp=180), forged), 'hips')
    hdp = np.array([(0, .46), (.055, .28), (.085, .12), (.06, .02), (.105, -.05), (.028, -.03), (0, -.03)])
    hdp = hdp * 1.22
    hdp = np.vstack([hdp, (hdp * (-1, 1))[::-1][1:-1]])
    h = extrude(hdp, .052, 0, 1)
    h.v[:, 1] *= np.interp(np.abs(h.v[:, 0]), [0, .05, .1], [1.5, .7, .3])
    h.p0 = h.v.copy()

    def tip_p(t, o=hdp):
        d_, _ = t._way(t.x, t.z, o, True, 1)
        t.light(.75, t.soft(.018 - d_, .006), '#fff0e0')
    m.add(iron(h, tip_p).aim(t_ + off + d * .30, d, (math.cos(a + 1.2), math.sin(a + 1.2), 0)), 'hips')
    m.add(iron(claw(.047, .19, .2, 3)).aim(f + off + (0, 0, .03), f / np.linalg.norm(f) + (0, 0, .25), (0, 0, -1)), 'hips')
rp = [ring(.124, .030, 20, 7).scale(1, 1, 1.3).move(0, 0, ZT + z) for z in (-.058, .0, .058)]
m.add(iron(join(rp)), 'hips')
rg = [ring(.80, .036, 44, 7).move(0, 0, .40)]
m.add(iron(join(rg), forged), 'hips')

fire_bed(m, 'fire', (0, 0, .055), (.44, .44), 9, 17, (.28, .48), 6)
rs = np.random.RandomState(2)                                                    # a ring of black hearth stones round the coals
st = [ball((rs.uniform(.085, .12), rs.uniform(.075, .10), rs.uniform(.065, .095)), 10, 6).rot(0, 0, i * 27.7).move(.50 * math.cos(i * .4833), .50 * math.sin(i * .4833), .05) for i in range(13)]


def stone(t):
    t.paint(t.ramp(t.n[:, 2] + t.noise(.1, 3, 2) * .3, [(-.8, '#141014'), (.2, '#332c30'), (1, '#5c5250')]))
    t.paint('#ff6a14', smoothstep(.47 - np.hypot(t.wx, t.wy), -.03, .05) * .75)


m.add(matt(join(st), stone), 'root')

for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.1, .08, 5 + i)
for i, (r, h) in enumerate(((.22, .7), (.17, .55), (.13, .4))):
    g = tube([(0, h * .75, .05), (0, h * .3, .02), (0, -.10, 0), (0, -.22, 0)], [0, r * .55, r, 0], 14, 5, sharp=180).move(0, -.75, 1.5)
    g.paint('#b8261a', 1.).tint('#ff9a2e', smoothstep(g.v[:, 2], 1.5, 1.5 + r))
    m.add(g.use('fx'), f'fx_glob{i + 1}', fx=True)
crumbs(m, 'fx_burst', (0, -2.9, .5), 14, 1.05, .085, ('#b8261a', '#ff6a14', '#ffc24a'), .8)
shock(m, 'fx_shock', (0, -2.9, .02), .85, .07, '#d23a1e')
cloche(m, 'fx_ward', (0, 0, .02), 1.4)

# ---- moves
m.stance({'pot': (6, 3, 0), 'root': dict(loc=(0, 0, .055), rot=(0, 0, -24))})
F_ = lambda h, b=1.: {'fire': dict(scale=(1, h, 1)), 'brew': dict(scale=(1, b, 1))}
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 20, hold=s + 24, end=s + 42) for i, s in t]
m.clip('idle', 96, {0: {}, 12: F_(1.15, 1.10), 24: merge({'pot': (-6, -3, 0)}, F_(.92, .94)), 36: F_(1.12, 1.14), 48: merge({'pot': (-12, 0, 0)}, F_(.95, .96)), 60: F_(1.18, 1.10), 72: merge({'pot': (-6, 3, 0)}, F_(.9, .92)), 84: F_(1.1, 1.12), 96: {}}, loop=True, fx=puff((0, 4), (1, 48)))
K = {10: merge({'pot': (38, 0, 0)}, F_(1.5, 1.3)), 14: merge({'pot': (42, 0, 0)}, F_(1.6, 1.5)), 21: merge({'pot': (-74, 0, 0)}, F_(1.2, 1.6)), 25: merge({'pot': (-70, 0, 0)}, F_(1.1, .9)), 36: merge({'pot': (22, 0, 0)}, F_(1, 1)), 47: {'pot': (-16, 0, 0)}, 57: {'pot': (5, 0, 0)}}
FXG = []
for i, st in enumerate((18, 20, 22)):
    fr = (st, st + 2, st + 7, st + 9)
    fly(K, f'fx_glob{i + 1}', fr, (0, -.15, .10), (.28 * (i - 1), -2.1, -.95), .75)
    FXG.append(dict(bone=f'fx_glob{i + 1}', start=fr[0], peak=fr[1], hold=fr[2], end=fr[3]))
m.clip('attack', 66, K, fx=FXG + [dict(bone='fx_burst', start=24, peak=34, hold=36, end=45), dict(bone='fx_shock', start=24, peak=34, hold=35, end=44, scale=1.3)], hit=25)
bl_ = lambda h: merge({'pot': (-6, -3, 0)}, F_(h, 1.35))
m.clip('defend', 54, {8: bl_(2.1), 20: bl_(2.4), 30: bl_(2.1), 38: bl_(2.3)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
K = {0: {'hips': dict(loc=(0, 0, 3.2)), 'pot': dict(loc=(0, 0, 1.4), rot=(0, 0, 0)), 'fire': dict(scale=(1, .1, 1)), 'brew': dict(scale=(1, .3, 1))}, 9: {'hips': dict(loc=(0, 0, 0))}, 11: {'hips': dict(loc=(0, 0, .06)), 'pot': dict(loc=(0, 0, 1.4))}, 13: {'hips': dict(loc=(0, 0, 0))},
     18: {'pot': dict(loc=(0, 0, 0), rot=(0, 0, 0))}, 22: {'pot': dict(loc=(0, 0, .04), rot=(16, 0, 0)), 'fire': dict(scale=(1, .1, 1))}, 27: {'fire': dict(scale=(1, 2.2, 1)), 'pot': (-22, 0, 0), 'brew': dict(scale=(1, .3, 1))}, 33: {'brew': dict(scale=(1, 1.7, 1)), 'fire': dict(scale=(1, 1.2, 1)), 'pot': (8, 0, 0)}, 39: {'brew': dict(scale=(1, .9, 1))}, 45: {'brew': dict(scale=(1, 1.1, 1))}}
m.clip('summon', 58, K, fx=puff((0, 14), (1, 15)))
fl = {'hips': dict(loc=(0, .25, -1.05), rot=(0, 24, 0)), 'pot': dict(loc=(-.25, -.45, -.12), rot=(-66, -20, 0)), 'fire': dict(scale=(1, .12, 1)), 'brew': dict(scale=(1, .5, 1))}
fl = {'hips': dict(loc=(0, 0, 0), rot=(0, 0, 0)), 'pot': dict(loc=(.32, -.40, -1.32), rot=(-64, 0, 20)), 'fire': dict(scale=(1, .10, 1)), 'brew': dict(scale=(1.05, .45, 1.05))}
m.clip('defeat', 52, {8: merge({'pot': (24, 0, 0)}, F_(1.5, 1.4)), 14: {'pot': (-30, 0, 0)}, 21: fl, 24: merge(fl, {'pot': dict(loc=(.32, -.42, -1.26), rot=(-58, 0, 22))}), 29: fl, 52: fl})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=20, pitch=2, zoom=1.08, fov=38))
