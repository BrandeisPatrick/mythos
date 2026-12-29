"""Bunkertoise: the oven, and nothing else. A dome of black brick on four iron wheels, bound with iron, its doors open on the fire."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('bunkertoise', 'Bunkertoise, the Keep of Embers', deck='Kitchen', role='recipe', needs=['loafric', 'porkullis'], attribute='EARTH', type='Beast', level=5,
            atk=1900, defense=2800, accent='#ff8a1e', range='melee', reach=4.2,
            lore='Three armies laid siege to it, and all three went home fed. It closes its doors, waits until it is quiet, and rolls on.')
ZH, R, HT = .78, 1.12, 1.18                                                      # height of the hearth, radius and height of the dome
AW, AS = .43, .40                                                                # the arch: half its width, height of its straight sides
WH = [(.98, -.72, .44), (.98, .74, .44)]                                          # the wheels
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, 0, ZH - .1), (0, 0, ZH + .3), 'root')
YF = -R * .93
m.bone('door.L', (AW + .05, YF - .06, ZH + .3), (AW + .05, YF - .06, ZH + .7), 'hips')
m.bone('wheelF.L', (WH[0][0], WH[0][1], WH[0][2]), (WH[0][0] + .2, WH[0][1], WH[0][2]), 'root')
m.bone('wheelB.L', (WH[1][0], WH[1][1], WH[1][2]), (WH[1][0] + .2, WH[1][1], WH[1][2]), 'root')
m.mirror_bones()
m.bone('fire', (0, -.28, ZH + .06), (0, -.28, ZH + .5), 'hips')
CH_ = np.array((0, .42, ZH + HT * .80))
STP = [CH_ + (0, .02, .95), CH_ + (.03, .05, 1.05), CH_ + (-.04, 0, 1.0)]
for i, p in enumerate(STP):
    m.bone(f'fx_st{i + 1}', p, p + (0, 0, .4), 'root')
m.bone('fx_jet', (0, YF - .05, ZH + .34), (0, YF - .6, ZH + .34), 'root')
m.bone('fx_burst', (0, -4.0, .9), (0, -4.0, 1.4), 'root')
m.bone('fx_ward', (0, 0, .02), (0, 0, .4), 'root')

# ---- the dome
pr = [(0, HT), (.28, HT * .985), (.56, HT * .90), (.80, HT * .73), (.98, HT * .50), (1.08, HT * .26), (1.12, .06), (1.12, 0), (0, 0)]
dm = lathe(spline(np.array(pr[:-2]), 4).tolist() + [(1.12, -.02), (0, -.02)], 64)
an = np.linspace(0, math.pi, 15)
arch = lambda w, h, k=0.: np.array([(w, -.2)] + [(w * math.cos(a), h + (w + k) * math.sin(a) * .92) for a in an] + [(-w, -.2)])
cv = extrude(arch(AW, AS), 1.75, 0, 1).move(0, -.55, 0)
cv = cutout(dm, cv, .030, 9500, 2)


def brick(t):
    q = np.hypot(t.x, t.y)
    el = np.arctan2(t.z / HT, q / R)
    az = np.arctan2(t.x, -t.y)
    out_ = smoothstep(np.hypot(q / R, t.z / HT), .90, .955)
    n = 9
    row = el / (math.pi / 2) * n
    rk = np.floor(row)
    cnt = np.maximum(np.round(26 * np.cos((rk + .5) / n * math.pi / 2)), 3)
    col = az / (2 * math.pi) * cnt + (rk % 2) * .5 + _hash_(rk) * .37
    ck = np.floor(col)
    du = (.5 - np.abs(col - ck - .5)) * 2 * math.pi / cnt * np.maximum(q, .12)
    dv = (.5 - np.abs(row - rk - .5)) * (R + HT) / 2 * math.pi / 2 / n
    d = np.minimum(du, dv) + t.noise(.09, 3, 2) * .008
    k = _B._hash(rk.astype(np.int32), ck.astype(np.int32) % 97, (rk * 0).astype(np.int32), 3)
    t.paint(t.pick(k, ['#4a2416', '#5c2c1a', '#3a1c14', '#5e301c', '#2a1814', '#4a2418']))
    t.shade(.22, smoothstep(t.noise(.18, 5, 3), 0, .8), '#160a08').light(.14, smoothstep(d, .03, .07) * smoothstep(t.n[:, 2], .1, .9), '#e8a070')
    jt = t.soft(.017 - d, .008) * out_
    t.paint('#120a0a', jt).raise_(.020, smoothstep(d, .008, .040) * out_)
    fr = smoothstep(.95 - np.hypot(t.x * .9, (t.y + R) * 1.0), 0, .55) * smoothstep(t.noise(.35, 8, 2), -.35, .25)      # round the mouth the joints glow
    t.paint('#ff6a12', t.soft(.012 - d, .007) * out_ * fr).paint('#ffc24a', t.soft(.005 - d, .004) * out_ * fr)
    st = smoothstep(.62 - np.hypot(t.x, (t.y + R * .55) * .75), 0, .35) * out_ * smoothstep(t.z, .55, .9)
    t.shade(.6, st, '#080506')                                                    # soot above the mouth
    i = 1 - out_
    t.paint(t.ramp(t.z / HT, [(0, '#ff9a2e'), (.18, '#d9500e'), (.45, '#6a1c0a'), (.8, '#200a08')]), i)
    c, r, _ = t.cells(.17, 4, jitter=.5)
    t.shade(.4, t.soft(.10 - r, .05) * i, '#1c0806')
    t.shade(.4, t.hollow * out_, '#0e0506')


_hash_ = lambda r: _B._hash(r.astype(np.int32), (r * 0).astype(np.int32), (r * 0).astype(np.int32), 7)
from kitchen import _B
m.add(matt(cv, brick).move(0, 0, ZH), 'hips')

# ---- the hearth: a slab of stone on an iron chassis
hs = cutlet(pill(1.24, 1.30, 76, 5), .15, .28, 3)


def stone_p(t):
    v = t.noise(.25, 3, 3)
    t.paint(t.ramp(v + t.n[:, 2] * .3, [(-.7, '#1c1719'), (0, '#3c3334'), (.6, '#5c4f4a')]))
    g = smoothstep(.85 - np.hypot(t.x, (t.y + 1.05) * 1.3), 0, .7) * smoothstep(t.n[:, 2], .2, .7)
    t.paint('#ff7a1e', g * .55)
    t.shade(.4, t.hollow, '#0e0808')


m.add(matt(hs, stone_p).move(0, 0, ZH - .15), 'hips')
fr = [slab(pill(1.10, 1.24, 56, 6), [(0, 0, .16), (.95, 0, .16), (1, 0, .14), (1, 0, .02), (.95, 0, 0), (0, 0, 0)]).move(0, 0, ZH - .30)]
for y, z in ((WH[0][1], WH[0][2]), (WH[1][1], WH[1][2])):
    fr.append(tube([(-1.02, y, z), (1.02, y, z)], .060, 10, 1))
    for s in (-1, 1):
        fr.append(plate([(-.20, .16), (.20, .16), (.08, -.14), (-.08, -.14)], .10, .0, 2, 1, 40).rot(0, 0, 90).move(s * .74, y, z + .03))
for s in (-1, 1):                                                                  # a ram of three spikes before the axle
    fr.append(claw(.060, .42, .0, 3).aim((s * .62, -1.24, ZH - .22), (s * .10, -1, -.05), (0, 0, -1)))
fr.append(claw(.080, .58, .0, 3).aim((0, -1.24, ZH - .22), (0, -1, -.05), (0, 0, -1)))


def rivets(t):
    forged(t)
    a = np.arctan2(t.wy, t.wx)
    k = np.abs((a / 6.2832 * 40) % 1 - .5) / 40 * 6.2832 * 1.15
    r = t.soft(.026 - np.hypot(k - .0785 * 0, t.wz - ZH + .22), .005) * smoothstep(np.abs(t.n[:, 2]), .6, .3) * (np.hypot(t.wx, t.wy) > .95)
    t.paint('#b87a3a', r).raise_(.012, r)


m.add(iron(join(fr), rivets), 'hips')

# ---- iron: the arch, three straps over the dome that end in points, the chimney
ar = arch(AW + .015, AS)[1:-1]
v = []
for (x, z) in ar:
    n_ = np.array((x, max(z - AS, 0) * 1.0))
    n_ = n_ / (np.linalg.norm(n_) + 1e-9)
    for o, y in ((0, YF - .16), (.135, YF - .16), (.15, YF - .13), (.15, YF + .22), (0, YF + .22)):
        v.append((x + n_[0] * o, y, ZH + z + n_[1] * o))
ax_ = Geo(v, [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + (j + 1) % 5, i * 5 + (j + 1) % 5) for i in range(len(ar) - 1) for j in range(5)] + [(0, 1, 2, 3, 4), tuple((len(ar) - 1) * 5 + j for j in (4, 3, 2, 1, 0))], sharp=40)
if sum(np.dot(ax_.v[q[0]] - (0, YF, ZH + AS), np.cross(ax_.v[q[1]] - ax_.v[q[0]], ax_.v[q[2]] - ax_.v[q[0]])) for q in ax_.f) < 0:
    ax_.f = [q[::-1] for q in ax_.f]
ps = [block((.17, .38, .46), bevel=.02, seg=1).move(s * (AW + .085), YF + .03, ZH + .20) for s in (-1, 1)]
ky = crystal(.115, .52, 4, .80, .9, 0).rot(0, 0, 45).move(0, YF + .02, ZH + AS + AW + .08)


def arch_p(t):
    forged(t)
    a = np.arctan2(t.wz - ZH - AS, t.wx)
    q = np.hypot(t.wx, t.wz - ZH - AS)
    k = np.abs((a / math.pi * 9) % 1 - .5) / 9 * math.pi * .52
    r = t.soft(.026 - np.hypot(.055 - k + .0, q - .525) * (np.abs(t.n[:, 1]) > .6) - (np.abs(t.n[:, 1]) <= .6) * 9, .005) * (t.wz > ZH + AS)
    t.paint('#b87a3a', r).raise_(.010, r)
    h = t.soft(.475 - q, .02) * (t.wz > ZH + AS)
    t.paint('#ff6a14', h * .6)


m.add(iron(join([ax_] + ps + [ky]), arch_p), 'hips')
st = []
prof = spline(np.array(pr[:-2]), 6)
for b in (math.radians(38), math.radians(142), math.radians(90), math.radians(-90 + 0) if False else math.radians(205), math.radians(-25)):
    c, s = math.cos(b), math.sin(b)
    v, N_ = [], len(prof)
    tg = np.gradient(prof, axis=0)
    nr = np.stack([-tg[:, 1], tg[:, 0]], 1)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    if nr[N_ // 2, 0] < 0:
        nr = -nr
    for i, ((r, z), (nx, nz)) in enumerate(zip(prof, nr)):
        for w, o in ((-.065, -.03), (-.065, .030), (-.045, .045), (.045, .045), (.065, .030), (.065, -.03)):
            w2 = w * min(1, r / .16 + .25)
            v.append(((r + nx * o) * c - w2 * s, (r + nx * o) * s + w2 * c, z + nz * o))
    g = Geo(v, [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + (j + 1) % 6, i * 6 + (j + 1) % 6) for i in range(N_ - 1) for j in range(6)], sharp=40)
    i = (N_ // 2) * 6 + 2
    if g.normals()[i] @ np.array((c, s, .3)) < 0:
        g.f = [q[::-1] for q in g.f]
    st.append(g)


def strap_p(t):
    forged(t)
    q = np.hypot(t.x, t.y)
    k = np.abs((np.arctan2(t.z, q) / .175) % 1 - .5) * .175 * 1.15
    for b in (38, 142, 90, 205, -25):
        b = math.radians(b)
        off = np.abs(-t.x * math.sin(b) + t.y * math.cos(b))
        on = (t.x * math.cos(b) + t.y * math.sin(b)) > .2
        r = t.soft(.024 - np.hypot(k, off), .004) * on
        t.paint('#b87a3a', r).raise_(.010, r)


m.add(iron(join(st), strap_p).move(0, 0, ZH), 'hips')
ch = lathe([(0, -.15), (.215, -.15), (.215, .06), (.185, .10), (.165, .52), (.21, .56), (.225, .62), (.19, .64), (.15, .63), (.14, .50), (0, .48)], 26, 1)
m.add(iron(ch, lambda t: (forged(t), t.paint('#ff7a14', smoothstep(.13 - np.hypot(t.x, t.y), 0, .06) * (t.z > .4)))).move(*CH_), 'hips')
cp = []
for i in range(4):
    a = (i + .5) * math.pi / 2
    cp.append(claw(.030, .34, -.5, 3).rot(0, 0, 0).aim(CH_ + (.20 * math.cos(a), .20 * math.sin(a), .60), (.45 * math.cos(a), .45 * math.sin(a), 1), (math.cos(a), math.sin(a), 0)))
m.add(iron(join(cp)), 'hips')

# ---- the doors: two leaves of iron plate, each half the arch
half = np.array([(0, 0)] + [(0, AS + AW * .92 + .02)] + [(-(AW + .02) + (AW + .02) * math.cos(a) * 1.0, AS + (AW + .02) * math.sin(a) * .92) for a in np.linspace(math.pi / 2, 0, 9)] + [(0 + .0, 0)])
hl = np.array([(-(AW + .02), .0), (0, .0), (0, AS)] + [(-(AW + .02) + (AW + .02) * math.cos(a), AS + (AW + .02) * math.sin(a) * .92) for a in np.linspace(.17, math.pi / 2, 8)])
dl = extrude(hl, .070, .010, 1)


def door_p(t):
    forged(t)
    x, z = -t.x, t.z
    for z0 in (.13, .44):
        b = t.band(z, z0, .085, .006) * t.soft(.40 - x, .01)
        t.raise_(.014, b).light(.15, b, '#a8a0b0')
        for x0 in (.07, .20, .33):
            r = t.soft(.020 - np.hypot(x - x0, z - z0), .004)
            t.paint('#b87a3a', r).raise_(.008, r)
    for i in range(3):                                                             # three slits, the fire behind
        s = t.soft(.018 - np.abs(z - .60 + .0 * x + i * .0 - (i - 1) * .055), .004) * t.soft(.11 - np.abs(x - .20), .006)
        t.paint('#ff7a14', s).paint('#ffd070', s * t.soft(.008 - np.abs(z - .60 - (i - 1) * .055), .004)).raise_(-.014, s)
    t.paint('#ff6a14', smoothstep(t.n[:, 1], .5, .9) * .30)


dl.move(AW + .05, YF - .10, ZH)
dl.p0 = dl.p0 - dl.p0[0] * 0
m.add(iron(dl, door_p), 'door.L', mirror=True)

# ---- wheels: solid iron with eight spokes, spikes on the hub
for (x, y, z), b in zip(WH, ('wheelF.L', 'wheelB.L')):
    w = [ring(z - .055, .055, 36, 8, section=[(-.05, -.105), (.040, -.105), (.060, -.05), (.060, .05), (.040, .105), (-.05, .105)])]
    w += [tube([(0, 0, 0), ((z - .08) * math.cos(a), (z - .08) * math.sin(a), 0)], [.048, .034], 8, 1) for a in np.linspace(0, 2 * np.pi, 6, endpoint=False)]
    w += [lathe([(0, .27), (.030, .17), (.055, .115), (.115, .095), (.13, .03), (.13, -.08), (0, -.08)], 18, 1)]
    m.add(iron(join(w), forged).rot(0, 90, 0).move(x + .11, y, z), b, mirror=True)

# ---- the fire
fire_bed(m, 'fire', (0, -.30, ZH + .06), (.40, .66), 7, 9, (.30, .62), 9)
bk = ball((.60, .30, .52), 22, 12).move(0, .36, ZH + .40)                          # the glow of the back wall
m.add(bk.paint('#4a1004').tint('#b83a08', smoothstep(bk.v[:, 2], ZH + .75, ZH + .05)).use('glow:#7a2006'), 'hips')

# ---- effects
for i, p in enumerate(STP):
    steam(m, f'fx_st{i + 1}', p, 1.3, .12, 15 + i)
jt = None
for r, L, c0, c1, a in ((.44, 3.0, '#ff5a10', '#ff9a2e', .80), (.30, 2.7, '#ff9a2e', '#ffd070', .85), (.16, 2.2, '#ffe090', '#fff4c8', .9)):
    for k in range(3 if r > .4 else 1):
        w = (k - 1) * .16 if r > .4 else 0
        q = tube([(w * .4, YF, ZH + .34), (w, YF - L * .25, ZH + .36), (w * 1.8, YF - L * .55, ZH + .33 + abs(w) * .3), (w * 2.6, YF - L * .82, ZH + .38), (w * 3.0, YF - L, ZH + .46)], [r * .6, r * .8, r, r * .62, 0], 14, 4, sharp=180)
        e = smoothstep(q.v[:, 1], YF, YF - L)
        q.paint(c1).tint(c0, e)
        q.col[:, 3] = a * (1 - .35 * e)
        q.use('fx')
        jt = q if jt is None else jt + q
m.add(jt, 'fx_jet', fx=True)
crumbs(m, 'fx_burst', (0, -4.0, .9), 16, 1.2, .10, ('#ff8a1e', '#ffc24a', '#ff5a10', '#2c2930'), .9)
cloche(m, 'fx_ward', (0, 0, .02), 1.95)

# ---- moves
OPEN = 118
drs = lambda a: {'door.L': (0, 0, a), 'door.R': (0, 0, -a)}
roll = lambda y: {f'wheel{p}{s}': (math.degrees(-y / .44), 0, 0) for p in 'FB' for s in ('.L', '.R')}
F_ = lambda h: {'fire': dict(scale=(1, h, 1))}
m.stance(merge(drs(OPEN), {'root': dict(rot=(0, 0, -24))}))
puff = lambda *t: [dict(bone=f'fx_st{i + 1}', start=s, peak=s + 22, hold=s + 28, end=s + 48) for i, s in t]
m.clip('idle', 108, {0: {}, 13: F_(1.18), 27: merge(F_(.92), drs(-5)), 41: F_(1.15), 54: merge(F_(.95), drs(2)), 68: F_(1.2), 81: merge(F_(.9), drs(-3)), 95: F_(1.12), 108: {}}, loop=True, fx=puff((0, 2), (1, 30), (2, 58)))
at_ = lambda y, z=0., r=0.: merge({'hips': dict(loc=(0, y, z), rot=(r, 0, 0))}, roll(y), {f'wheel{p}{s}': dict(loc=(0, y, 0), rot=(math.degrees(-y / .44), 0, 0)) for p in 'FB' for s in ('.L', '.R')})
K = {7: merge(drs(-OPEN), at_(.10, 0, -1), F_(.5)), 14: merge(drs(-OPEN), at_(.30, -.02, -3), F_(1.6)), 18: merge(drs(-OPEN + 3), at_(.32, -.02, -3), F_(1.9)), 21: merge(drs(14), at_(-.25, .03, 3), F_(1.5)), 25: merge(drs(8), at_(-.05, .02, -2)), 36: merge(drs(6), at_(.12, 0, -1), F_(1.4)), 44: merge(drs(0), at_(.05), F_(1)), 58: at_(0)}
m.clip('attack', 66, K, fx=[dict(bone='fx_jet', start=20, peak=25, hold=33, end=39), dict(bone='fx_burst', start=24, peak=35, hold=37, end=47)] + puff((0, 18)), hit=25)
cl = lambda y: merge(drs(-OPEN), at_(y, -.05, 0), F_(.7))
m.clip('defend', 62, {8: cl(0), 11: cl(.03), 24: cl(.10), 45: cl(.02)}, fx=[dict(bone='fx_ward', start=6, peak=13, hold=45, end=54)] + puff((0, 6)), guard=(8, 47))
K = {0: merge(at_(3.4), drs(-OPEN), F_(.1)), 6: merge(at_(2.9), drs(-OPEN)), 14: at_(1.5, .02, 1), 22: at_(.35, 0, 2), 27: merge(at_(-.10, -.02, 4), drs(-OPEN)), 32: merge(at_(.03, 0, -1), F_(.1)), 36: merge(at_(0), drs(-OPEN)), 40: merge(drs(16), F_(2.0)), 45: merge(drs(-6), F_(1.5)), 52: merge(drs(0), F_(1))}
m.clip('summon', 64, K, fx=puff((0, 12), (1, 13)))
dn = {'hips': dict(loc=(0, 0, -.40), rot=(5, 9, 0)), 'fire': dict(scale=(1, .10, 1)), 'door.L': (0, 0, -20), 'door.R': dict(loc=(-.25, -.45, -.70), rot=(76, 0, -40)), 'wheelF.L': dict(loc=(.42, -.1, -.33), rot=(0, 72, 0)), 'wheelF.R': dict(loc=(-.30, 0, -.22), rot=(0, -52, 0)), 'wheelB.L': dict(loc=(.22, 0, -.16), rot=(0, 42, 0)), 'wheelB.R': dict(loc=(-.40, .15, -.33), rot=(0, -74, 0))}
m.clip('defeat', 58, {9: merge({'hips': dict(loc=(0, 0, .04), rot=(-3, 0, 0))}, F_(1.6)), 22: dn, 25: merge(dn, {'hips': dict(loc=(0, 0, -.36), rot=(5, 8, 0))}), 31: dn, 58: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=2, pitch=7, zoom=1.22, fov=42))
