"""Grandslam, Captain of Champions: a dragon who has won everything. His breast is the cup itself, its two handles are his shoulders, his wings are
the banners of every season on golden poles, and where the heart beats burns the light of the final. Fusion and cover monster of the Sports deck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Champ('grandslam', 'Grandslam, Captain of Champions', role='fusion', attribute='THUNDER', type='Dragon', level=8,
          atk=3100, defense=2000, accent=ORANGE, range='melee', reach=4.4,
          lore='Every season ends, and the cup goes to the best. One year it looked round the hall, found nobody good enough, and went by itself.')
HIP, CH, NB = V3(0, .34, 1.62), V3(0, -.10, 2.42), V3(0, -.26, 2.86)
NK = [NB, V3(0, -.24, 3.22), V3(0, -.34, 3.52), V3(0, -.62, 3.70)]
HD = V3(0, -.80, 3.72)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', HIP, HIP + (0, -.1, .35), 'root')
m.bone('chest', HIP + (0, -.1, .35), NB, 'hips')
neck = m.chain('neck', NK, 'chest')
m.bone('head', NK[-1], HD + (0, -.6, 0), neck[-1])
m.bone('jaw', HD + (0, -.06, -.13), HD + (0, -.66, -.22), 'head')
TL = [HIP + (0, .22, -.02), V3(0, 1.02, 1.36), V3(0, 1.52, 1.02), V3(0, 2.05, .80), V3(0, 2.58, .84), V3(0, 3.02, 1.12), V3(0, 3.28, 1.56)]
tail = m.chain('tail', TL, 'hips')
m.limb('leg', [(.40, .30, 1.60), (.66, -.22, 1.14), (.62, .34, .56), (.62, -.10, .08)], 'hips', (0, -1, .1))
m.limb('arm', [(.70, -.22, 2.60), (1.08, .16, 2.12), (1.02, -.46, 1.84), (1.02, -.76, 1.70)], 'chest', (.5, 1, -.2), foot=False)
WR, WA, WT = V3(.36, .26, 2.86), V3(1.22, .74, 4.02), V3(3.05, 1.10, 3.72)
m.bone('wing1.L', WR, WA, 'chest')
m.bone('wing2.L', WA, V3(2.1, .95, 3.6), 'wing1.L')
m.bone('wing3.L', V3(2.1, .95, 3.6), WT, 'wing2.L')
for n in ('wing1', 'wing2', 'wing3'):
    h, t, p = m.bones[n + '.L']
    m.bone(n + '.R', h * (-1, 1, 1), t * (-1, 1, 1), forge_flip(p))

# ---------------------------------------------------------------- the beast under the armour
P_ = []
P_.append(tube([HIP + (0, .16, -.06), HIP + (0, -.02, .22), CH + (0, .02, -.14), CH + (0, .02, .14), NB + (0, .02, -.02)], [(.33, .30), (.31, .27), (.50, .36), (.56, .36), (.30, .27)], 24, 6))
P_.append(tube([NB + (0, .06, -.12), *NK[1:3], NK[3] + (0, -.06, 0), HD + (0, .02, 0)], [.30, .225, .19, .18, .17], 18, 6))
P_.append(tube([HIP + (0, .02, .02), *TL], [.30, .27, .22, .17, .13, .10, .075, .05], 18, 6))
for q in (1, -1):
    f = V3(q, 1, 1)
    P_.append(tube([V3(.24, .32, 1.72) * f, V3(.50, .08, 1.42) * f, V3(.66, -.20, 1.13) * f], [(.27, .37), (.27, .35), (.19, .20)], 18, 6, up=(0, -1, 0)))
    P_.append(tube([V3(.66, -.20, 1.16) * f, V3(.66, .06, .90) * f, V3(.62, .34, .58) * f], [.20, .19, .115], 16, 6))
    P_.append(tube([V3(.62, .36, .60) * f, V3(.62, .22, .34) * f, V3(.62, .06, .15) * f], [.12, .115, .15], 16, 5))
    P_.append(tube([V3(.40, -.10, 2.60) * f, V3(.74, -.18, 2.62) * f, V3(.94, .0, 2.36) * f, V3(1.08, .14, 2.12) * f], [.27, .25, .17, .13], 16, 6))
    P_.append(tube([V3(1.08, .15, 2.13) * f, V3(1.06, -.14, 2.00) * f, V3(1.02, -.44, 1.85) * f], [.13, .155, .095], 16, 6))
    P_.append(ball((.15, .17, .10), 14, 10).move(*(V3(.62, .02, .11) * f)))
    P_.append(ball((.13, .15, .10), 14, 10).move(*(V3(1.02, -.54, 1.80) * f)))
g = m.melt(P_, voxel=.036, smooth=7, tris=11500)


def hide_(t):
    """Midnight leather, sewn along the flanks, with orange belly straps from throat to tail."""
    x, y, z = t.wx, t.wy, t.wz
    up = t.n[:, 2]
    t.paint(t.ramp(up * .7 + (z - 1.6) * .22, [(-.9, '#0d1226'), (0, '#1d2747'), (.6, '#33426e'), (1.1, '#5a6d9c')]))
    n = t.noise(.10, 4, 2)
    t.shade(.22, smoothstep(n, .1, .9), '#0a0e1c').light(.07, smoothstep(-n, .2, .9), '#a9bce8').raise_(.006, n)
    fr = np.where(y > .75, smoothstep(-up, .15, .5), smoothstep(-t.n[:, 1], .30, .62)) * (np.abs(x) < .26) * ((z > 1.5) | (y > .4))
    s_ = np.where(y > .4, y * .95 + z * .3, z - y * .3)
    k = (s_ / .16) % 1
    t.paint(t.ramp(k, [(0, '#8a3208'), (.3, '#e06a18'), (1, '#ffb869')]), fr).raise_(.018, fr * k).shade(.5, fr * smoothstep(k, .16, 0), '#3a1020')
    d = np.abs(x) - .30
    seam(t, d + .04 * np.sin(z * 4), z + y, on=(z > 1.8) * (np.abs(t.n[:, 1]) > .4) * (y > 0), thread=PEACH, shadow='#0a0e1c')
    t.shade(.55, t.hollow, '#0a0a20')


NAMES = ['hips', 'chest', *neck, 'head', *tail] + [f'{a}{i}.{k}' for a in ('leg', 'arm') for i in (1, 2, 3) for k in 'LR']
m.body(g.paint('#ffffff').use('skin').surface('smooth').tile('hide', plain=True).brush(hide_), NAMES)

# ---------------------------------------------------------------- the cup: breast, belly stem, collar rim, and the handles as shoulders
SUN = lambda t, x, z, r: t.soft(r - np.hypot(x, z), .004)


def cup(t, u, v, e):
    """Engraved: a frieze of laurel under the rim, gadroons rising from the stem."""
    a = u * 9
    gad = np.abs((a % 1) - .5) * 2
    low = smoothstep(v, .52, .40)
    t.shade(.42, low * smoothstep(gad, .72, 1), '#5a1c10').light(.22, low * smoothstep(gad, .45, 0), '#fff0c0').raise_(.014, low * (1 - gad ** 2))
    for b in (.56, .86):
        k = t.band(v, b, .028, .004)
        t.paint('#8a4210', k).raise_(-.010, k)
    k = t.soft(.012 - np.abs(np.abs(v - .71) - .055 - .0 * u), .003) * (np.abs(u) < .95)
    t.paint('#fff0c0', k).raise_(.006, k)
    d = np.abs(((u * 6) % 1) - .5) * .42 + np.abs(v - .71)                       # one row of lozenges between two bright lines
    t.paint(ORANGE, t.soft(.040 - d, .004) * (np.abs(u) > .16)).shade(.5, t.soft(.052 - d, .004) * (1 - t.soft(.040 - d, .004)) * (np.abs(u) > .16), '#5a1c10')


m.wrap(HIP + (0, -.14, .20), NB + (0, .0, .02), (0, -1, .15), lambda v: 58 + 42 * smoothstep(v, .30, .75), forged(GOLD3, GOLD3, .035, pat=cup, light='#fff3c8'), lift=.035, bulge=.05, flare=(.0, .10), thick=.045, n=(20, 32), tip=(.12, 0))
# the rim of the cup stands up as a collar behind the neck
rim = V3(0, .03, 2.86)
co = lathe([(.36, -.16), (.42, -.04), (.50, .12), (.60, .30), (.635, .35), (.62, .375), (.585, .35), (.47, .14), (.38, -.02), (.33, -.14)], 44, 2, 180)
co.warp(lambda v: np.stack([v[:, 0] * 1.05, v[:, 1] * .80, v[:, 2] + .30 * np.clip(v[:, 1] / .6, -.62, 1) - .05], 1))
co.p0 = co.v.copy()


def collar(t):
    gold_ = t.ramp(t.n[:, 2] * .7 + t.z * .6, [(-.8, GOLD3[0]), (.1, GOLD3[1]), (.8, GOLD3[2])])
    t.paint(gold_)
    r = np.hypot(t.x / 1.05, t.y / .80)
    inn = (t.x * t.n[:, 0] + t.y * t.n[:, 1] < 0) * 1.
    t.paint(t.ramp(t.z, [(-.2, '#2a0c14'), (.25, '#8a2a0c'), (.55, '#d8561a')]), inn).shade(.5, t.hollow, '#5a1c10')
    a = np.arctan2(t.x, t.y)
    k = np.abs((a * 14 / np.pi) % 1 - .5)
    t.shade(.4, (1 - inn) * t.soft(k - .42, .03) * (t.z < .5), '#5a1c10')


m.ride(co.move(*rim).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(collar), at=NB + (0, .1, -.05))
gold_ = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-.9, GOLD3[0]), (0, GOLD3[1]), (.9, GOLD3[2])])).shade(.5, t.hollow, '#5a1c10'), None)[1]
# the handles: two great golden arcs that rise from the ribs over the shoulder and end in a point behind it
HN = [V3(.50, -.20, 2.24), V3(.92, -.34, 2.36), V3(1.22, -.30, 2.72), V3(1.22, -.06, 3.10), V3(1.06, .24, 3.40), V3(.98, .52, 3.72)]
hn = tube(HN, [(.055, .055), (.085, .13), (.10, .19), (.095, .17), (.07, .11), (.008, .010)], 14, 5, up=(0, -1, 0), sharp=180)


def handle(t):
    gold_(t)
    k = t.z / 2.2
    t.light(.25, np.exp(-((t.n[:, 2] - .55) / .2) ** 2), '#fff3c8')
    c = np.arctan2(t.y, t.x)
    g_ = np.exp(-((np.abs(np.sin(c)) - .0) / .16) ** 2) * (np.abs(k - .45) < .33)
    t.shade(.5, g_, '#5a1c10').raise_(-.010, g_)


for g in (hn, hn.mirrored()):
    m.ride(g.paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(handle), at=V3(.52 * np.sign(g.v[:, 0].mean()), -.16, 2.56))

# the heart: a round light in a ring, with the seam of a ball across it
C0 = V3(0, -.60, 2.50)
h = m.tree.ray_cast(Vector((0, -2, 2.50)), Vector((0, 1, 0)))
C0 = V3(*h[0]) + (0, -.115, 0)


def heart(t):
    r = np.hypot(t.x, t.z)
    t.paint(t.ramp(r, [(0, '#fff6cf'), (.09, '#ffb23a'), (.155, '#e2480c')]))
    for d in (np.abs(t.x), np.abs(np.hypot(np.abs(t.x) - .17, t.z) - .12)):
        t.paint('#7a1c04', t.soft(.008 - d, .003))


g = ball((.150, .080, .150), 26, 14)
g.p0 = g.v.copy()
m.ride(g.move(*C0).paint('#ffb23a').use('glow:#ff9a2a').brush(heart), at=C0)
m.ride(ring(.165, .034, 44, 12).rot(90, 0, 0).move(*(C0 + (0, -.01, 0))).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: gold_(t)), at=C0)

# ---------------------------------------------------------------- plates of the champion: orange lacquer with a golden edge
OR = forged(ORANGE3, GOLD3, .030, shadow='#5a1420')


def chevron(t, u, v, e):
    d = np.abs(v - .52 - .20 * np.abs(u))
    t.paint(CHALK, t.soft(.045 - d, .004)).paint(INK, t.soft(.030 - np.abs(v - .69 - .20 * np.abs(u)), .004))


ORC = forged(ORANGE3, GOLD3, .032, pat=chevron, shadow='#5a1420')
for q in (1, -1):
    f = V3(q, 1, 1)
    m.wrap(V3(.44, .22, 1.70) * f, V3(.68, -.16, 1.16) * f, V3(.75 * q, -.8, .5), 74, ORC, lift=.03, bulge=.05, tip=(0, .16), flare=(.05, .02), thick=.035, n=(9, 14), mat='bone', tile_='lacquer')     # thigh
    m.wrap(V3(.66, -.10, 1.16) * f, V3(.62, .30, .60) * f, V3(.10 * q, -1, .1), 78, OR, lift=.03, bulge=.03, tip=(.18, .06), flare=(.05, 0), thick=.032, n=(9, 13), mat='bone', tile_='lacquer')        # shin
    m.wrap(V3(1.08, .10, 2.16) * f, V3(1.02, -.40, 1.88) * f, V3(.55 * q, .2, 1), 88, OR, lift=.03, bulge=.03, tip=(.20, .02), flare=(.06, .02), thick=.030, n=(9, 13), mat='bone', tile_='lacquer')   # forearm
    m.wrap(V3(.60, -.16, 2.68) * f, V3(1.00, .02, 2.24) * f, V3(.5 * q, -.1, 1), 96, ORC, lift=.055, bulge=.05, tip=(.04, .14), flare=(.02, .06), thick=.040, n=(11, 15), mat='bone', tile_='lacquer')    # shoulder


# ---------------------------------------------------------------- claws, one part a hand and a foot
def claws(root, ways, size, w=.5, drop=(0, 0, -.35)):
    out = []
    for d, o in ways:
        p = V3(*root) + o
        d = unit(d)
        out.append(tube([p - d * size * .1, p + d * size * .40 + V3(0, 0, size * .16), p + d * size * .80 + V3(0, 0, size * .08), p + d * size + V3(*drop) * size * .55], [size * w * .42, size * w * .40, size * w * .20, size * .02], 10, 4))
    return out


for q in (1, -1):
    f, k = V3(q, 1, 1), 'L' if q > 0 else 'R'
    toe = claws(V3(.62, -.06, .10) * f, [(V3(.42 * q, -1, 0), V3(.09 * q, 0, 0)), (V3(.02 * q, -1, 0), V3(0, -.05, 0)), (V3(-.36 * q, -1, 0), V3(-.09 * q, 0, 0)), (V3(.05 * q, 1, .05), V3(0, .16, -.01))], .34, .58)
    m.add(join(toe).paint('#ffffff').use('bone').surface('smooth').tile('bone', plain=True).brush(lambda t: t.paint(t.ramp(t.z, [(0, '#33426e'), (.12, '#dcbf98'), (.34, '#fffaf0')])).shade(.4, t.hollow, INK)), f'leg3.{k}')
    W0 = V3(1.02, -.60, 1.78) * f
    fg = claws(W0, [(V3(.36 * q, -1, -.10), V3(.08 * q, 0, .02)), (V3(.05 * q, -1, -.02), V3(.01 * q, -.03, .04)), (V3(-.30 * q, -1, -.10), V3(-.07 * q, 0, .02)), (V3(-.75 * q, -.5, -.45), V3(-.09 * q, .06, -.04))], .40, .50, (0, .10, -.75))
    m.add(join(fg).paint('#ffffff').use('bone').surface('smooth').tile('bone', plain=True).brush(lambda t: t.paint(t.ramp(t.z, [(0, '#33426e'), (.14, '#dcbf98'), (.38, '#fffaf0')])).shade(.4, t.hollow, INK)), f'arm3.{k}')

# ---------------------------------------------------------------- the head: a long wedge under a golden helm, horns swept back
at = lambda x, y, z: HD + V3(x, y, z)
sk = [tube([at(0, .16, .02), at(0, -.10, .06), at(0, -.34, .02), at(0, -.62, -.05), at(0, -.84, -.09)], [(.17, .17), (.205, .165), (.165, .125), (.115, .085), (.085, .062)], 20, 7)]
for q in (1, -1):
    sk.append(tube([at(q * .06, -.44, .09), at(q * .15, -.26, .155), at(q * .20, -.04, .16), at(q * .19, .14, .12)], [.035, .062, .066, .05], 10, 5))              # brow
    sk.append(tube([at(q * .13, -.20, -.07), at(q * .20, .0, -.08), at(q * .20, .16, -.03)], [(.05, .06), (.075, .09), (.04, .05)], 10, 4))                        # cheek
    sk.append(ball((.030, .045, .028), 10, 8).move(*at(q * .055, -.84, -.050)))
skull = m_sk = fuse(sk, voxel=.021, smooth=4, tris=4200)


def face(t):
    x, y, z = np.abs(t.wx), t.wy - HD[1], t.wz - HD[2]
    t.paint(t.ramp(t.n[:, 2] * .8 + z * 1.2, [(-.9, '#0d1226'), (0, '#1d2747'), (.7, '#3a4a78'), (1.1, '#6478a8')]))
    # the helm: gold from the crown to a point on the nose, orange at the cheeks
    gl = t.soft(np.minimum(.055 + .13 * smoothstep(y, -.70, -.05) - x, y + .74) , .004) * (t.n[:, 2] > .15)
    ck = t.soft(np.minimum.reduce([.02 - z - .22 * (y + .1), y + .42, z + .16]), .005) * (np.abs(t.n[:, 0]) > .45)
    t.paint(t.ramp(t.n[:, 2], [(-.8, ORANGE3[0]), (.0, ORANGE3[1]), (.8, ORANGE3[2])]), ck).raise_(.010, ck)
    t.paint(t.ramp(t.n[:, 2], [(-.2, GOLD3[0]), (.5, GOLD3[1]), (1, GOLD3[2])]), gl).raise_(.012, gl)
    t.shade(.5, np.exp(-(x / .012) ** 2) * gl * (y < .1), '#5a1c10')
    t.paint('#080b16', 1 - smoothstep(np.hypot((x - .060) / .022, (y + .885) / .030), .7, 1.1))
    so = np.hypot((y + .235) / .15, (z - .062 + .16 * (y + .235)) / .055)
    t.paint('#080b16', (1 - smoothstep(so, .8, 1.15)) * (t.n[:, 2] < .75))
    t.shade(.6, t.hollow, '#0a0a20')


m.add(skull.paint('#ffffff').use('skin').surface('smooth').tile('hide', plain=True).brush(face), 'head')
jw = fuse([tube([at(0, .06, -.17), at(0, -.22, -.19), at(0, -.52, -.17), at(0, -.76, -.155)], [(.155, .06), (.135, .055), (.095, .042), (.062, .034)], 16, 6)], voxel=.02, smooth=3, tris=1300)


def jaw(t):
    t.paint(t.ramp(t.n[:, 2], [(-.9, '#a23a08'), (-.2, '#f47b20'), (.3, '#1d2747')]))
    t.paint('#3a0a14', t.soft(t.n[:, 2] - .62, .06)).shade(.5, t.hollow, '#0a0a20')


m.add(jw.paint('#ffffff').use('skin').surface('smooth').tile('hide', plain=True).brush(jaw), 'jaw')
m.add(tube([at(0, -.05, -.150), at(0, -.34, -.145), at(0, -.60, -.140)], [(.07, .02), (.065, .022), (.03, .012)], 10, 4).paint('#7a1c1c').use('skin').surface('smooth').tile('hide', plain=True), 'jaw')
UP, DN = [], []
for i, y in enumerate((-.82, -.72, -.62, -.52, -.42, -.32)):
    w_ = np.interp(y, (-.84, -.62, -.34), (.045, .092, .130))
    for q in (1, -1):
        UP.append((at(q * w_, y, -.125 + .035 * smoothstep(y, -.7, -.3)), V3(q * .10, 0, -1), (.115, .085, .075, .070, .060, .050)[i]))
        DN.append((at(q * w_ * .86, y + .05, -.150), V3(q * .08, 0, 1), (.085, .070, .065, .060, .050, .045)[i]))
m.add(fang_row(*zip(*UP)), 'head')
m.add(fang_row(*zip(*DN)), 'jaw')
m.slit('head', at(.182, -.235, .062), (.80, -.60, .10), .068, slant=24)
bands = lambda n_: (lambda t: t.paint(t.ramp(t.z / n_, [(0, '#8a5a3c'), (.2, '#dcbf98'), (.6, CHALK), (1, '#ffffff')])).paint(ORANGE, t.band(t.z / n_, .16, .07, .008)).paint(INK, t.band(t.z / n_, .24, .035, .008)).shade(.4, t.hollow, DUSK))
m.horn([at(.13, .06, .14), at(.24, .34, .32), at(.36, .72, .42), at(.44, 1.12, .66)], [.078, .070, .045, .004], 'head', bands(1.22))
m.horn([at(.19, .10, -.02), at(.34, .28, .02), at(.44, .54, .06), at(.50, .78, .20)], [.052, .046, .030, .004], 'head', bands(.84))
m.horn([at(0, -.02, .19), at(0, .10, .34), at(0, .34, .46), at(0, .60, .50)], [(.020, .075), (.020, .085), (.016, .06), (.004, .008)], 'head', lambda t: gold_(t), mirror=False, mat='metal', tile_='brushed')

# ---------------------------------------------------------------- wings: golden poles, and between them the banners of the seasons
RIBS = [[WA, V3(2.10, .96, 4.02), WT], [WA, V3(1.98, 1.06, 3.22), V3(2.86, 1.22, 2.30)], [WA, V3(1.62, 1.06, 2.82), V3(2.06, 1.26, 1.52)], [WA, V3(1.12, .92, 2.76), V3(1.16, 1.12, 1.42)], [WR + (0, .03, 0), V3(.50, .58, 2.46), V3(.56, .86, 1.72)]]
CV = [spline(r, 10) for r in RIBS]
way_ = [np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]) for c in CV]
along = lambda i, u: np.array([np.interp(u * way_[i][-1], way_[i], CV[i][:, k]) for k in range(3)])
rows, own = [], []
NT, NU = 8, 9
for i in range(4):
    for a in range(NT + (i == 3)):
        k = a / NT
        cutp = 1 - .20 * math.sin(math.pi * k) ** .8 - .10 * (1 - abs(2 * abs(k - .5) - .5) * 2) * 0
        row, ow = [], []
        for u in np.linspace(0, 1, NU):
            uu = u * cutp
            p = along(i, uu) * (1 - k) + along(i + 1, uu) * k
            p = p + V3(0, .16 * math.sin(math.pi * k) * uu + .05 * math.sin(k * 9 + uu * 5) * uu, 0)
            row.append(p)
            ow.append((i + k, u, 0))
        rows.append(row)
        own.append(ow)
nr = len(rows)
wg = Geo(np.array(rows).reshape(-1, 3), [(i * NU + j, i * NU + j + 1, (i + 1) * NU + j + 1, (i + 1) * NU + j) for i in range(nr - 1) for j in range(NU - 1)], sharp=180)
wg.p0 = np.array(own, float).reshape(-1, 3)
wg.solidify(.024)
wg.sharp = 180


def banner(t):
    i = np.clip(np.floor(t.x), 0, 3).astype(int)
    k, u = t.x - i, np.clip(t.y, 0, 1)
    wd = np.interp(u, (0, 1), (.10, 1.05))
    c = np.abs(k - .5) * 2
    A_ = (i % 2 == 0)[:, None]
    base = np.where(A_, t.ramp(u, [(0, '#b3440a'), (.35, '#f47b20'), (1, '#ffa24a')]), t.ramp(u, [(0, '#0d1226'), (.4, '#202b4e'), (1, '#3a4a78')]))
    t.paint(base.astype(np.float32))
    ln = np.where(A_, rgb(CHALK), rgb('#f9a04a')).astype(np.float32)
    ch = u - .10 * (1 - c)                                                     # chevrons that hang in the middle
    t.paint(ln, t.soft(.030 - np.abs(ch - .60), .004)).paint(ln, t.soft(.012 - np.abs(ch - .665), .003))
    t.paint(ln, t.soft(.022 - np.abs(c - .84) * .5 * wd, .004) * (u > .06))
    t.paint(t.ramp(u, [(0, GOLD3[0]), (1, GOLD3[1])]), t.soft(u - .955, .006)).raise_(.006, t.soft(u - .955, .006))
    # a crown of five points over a ball, once on each orange banner
    X_, Z_ = (k - .5) * wd / .20, (.40 - u) * 1.7 / .20
    crown = t.soft(np.minimum.reduce([1 - np.abs(X_) * (1.05 - .1 * Z_), Z_ + .45, .62 - Z_ - .55 * np.abs(((X_ * 1.25 + .5) % 1 - .5) * 2) * 1.15]) * .2, .004)
    t.paint(CHALK, crown * (i % 2 == 0)).paint(ORANGE, crown * (i % 2 == 1))
    t.shade(.34, smoothstep(np.cos(k * 2 * np.pi * 2 + .6), .2, 1) * smoothstep(u, .05, .5), '#3a1020').light(.10, smoothstep(-np.cos(k * 2 * np.pi * 2 + .6), .4, 1), '#fff0d8')
    t.shade(.5, smoothstep(c, .90, 1), '#2a0c1c')


WB = ['wing1.L', 'wing2.L', 'wing3.L']


def wingskin(g):
    """Near the arm the cloth goes with it, further out with the fold it hangs from."""
    h2, h3 = m.bones['wing2.L'][0], m.bones['wing3.L'][0]
    x = g.v[:, 0]
    a = smoothstep(x, .55, 1.45)
    b = smoothstep(x, 1.7, 2.6) * a
    g.w = ('map', {'wing1.L': 1 - a, 'wing2.L': a - b, 'wing3.L': b}, 0)
    m.add(g)
    r = g.mirrored()
    r.w = ('map', {'wing1.R': 1 - a, 'wing2.R': a - b, 'wing3.R': b}, 0)
    m.add(r)


wingskin(wg.paint('#ffffff').use('cloth').surface('smooth').tile('weave', plain=True).brush(banner))
arm_ = tube([WR + (-.04, -.10, -.06), WR + (.42, .20, .62), WA], [.115, .095, .085], 14, 6)
poles = [arm_, tube([WA + (-.10, -.05, -.02), *[along(0, u) for u in (.33, .66, .97)], along(0, 1) + unit(along(0, 1) - along(0, .9)) * .42], [.085, .062, .055, .060, .006], 14, 5)]
for i, r in ((1, .040), (2, .036), (3, .032)):
    e_ = along(i, 1) - along(i, .92)
    poles.append(tube([along(i, 0), along(i, .4), along(i, .8), along(i, 1.0), along(i, 1) + unit(e_) * .20], [r * 1.3, r, r * .9, r * 1.2, .005], 10, 4))
wingskin(join(poles).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: gold_(t)))
spike = tube([WA + (-.10, -.06, -.10), WA + (-.02, -.12, .16), WA + (.02, -.05, .42), WA + (.10, .10, .72)], [.10, .11, .07, .006], 12, 5)
wingskin(spike.paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: gold_(t)))

# the tail ends in the head of a standard; two rows of small plates lead there
e_ = TL[-1]
d_ = unit(TL[-1] - TL[-2])
s_ = np.cross(d_, V3(1, 0, 0))
sp = extrude([(-.05, -.10), (.05, -.10), (.06, .04), (.26, .16), (.14, .28), (0, .78), (-.14, .28), (-.26, .16), (-.06, .04)], .060, bevel=.022, res=1)
sp.p0 = sp.v.copy()
m.add(sp.aim(e_, d_, (1, 0, 0)).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: (gold_(t), t.paint(ORANGE, t.soft(.05 - np.abs(t.x) - .12 * np.maximum(t.z - .2, 0), .004) * (t.z > .16)))), tail[-1])
for i, (a, b) in enumerate(((.10, .30), (.34, .52), (.56, .72), (.76, .90))):
    C_ = spline([HIP + (0, .10, .0), *TL], 10)
    p, q = C_[int(a * (len(C_) - 1))], C_[int(b * (len(C_) - 1))]
    m.wrap(p, q, (0, .25, 1), 78 - 6 * i, OR, lift=.025, bulge=.03, tip=(.02, .13), flare=(0, .05), thick=.028, n=(8, 10), mat='bone', tile_='lacquer')

# ---------------------------------------------------------------- light
shock(m, 'fx_floor', (0, -3.6, .05), 1.3)
for i, (r_, tl_) in enumerate(((1.35, -28), (1.15, -28), (.95, -28))):
    cut(m, f'fx_c{i + 1}', (.10 - .1 * i, -3.0 - .12 * i, 1.75), r_, (15, 175), .19, tl_)
m.bone('fx_breath', HD + (0, -.8, -.1), HD + (0, -.8, .3), 'root')
for i in range(5):
    k = i / 4
    g = ball((.20 + .20 * k, .44, .20 + .20 * k), 14, 10).move(*(HD + (0, -1.0 - .62 * i, -.16 - .30 * i)))
    m.add(g.paint(mix('#fff1b0', '#ff6a18', k), alpha=.60 - .28 * k).use('fx'), 'fx_breath')
shock(m, 'fx_aura', (0, 0, .06), 2.0, ('#ffe9b0', '#f47b20'), .5)
m.bone('fx_ward', (0, -1.7, 2.2), (0, -1.7, 2.7), 'root')
rings(m, 'fx_ward', (0, -1.7, 2.2), ((1.5, .05, ORANGE), (1.28, .025, CHALK)))
v = disc_ring(1.5, 1.5, 48, '#ffb869', '#ff8a2a', 0, 0)
v.col[:, 3] = np.repeat([.34, .16, .05], len(v.v) // 3)
m.add(v.rot(90, 0, 0).move(0, -1.7, 2.2), 'fx_ward', fx=True)

m.soft = [dict(bones=tail, w=.34, z=.30, gain=1.0, amp=4, axis=(0, 0, 1), cycles=1, lag=.5, most=34),
          dict(bones=['wing3.L'], w=.5, z=.35, gain=.8, amp=1.5, axis=(0, 1, 0), most=20), dict(bones=['wing3.R'], w=.5, z=.35, gain=.8, amp=1.5, axis=(0, -1, 0), most=20)]
m.ready({'hips': dict(rot=(4, 0, 9)), 'chest': (4, 0, -7), 'neck2': (0, 0, -4), 'head': (12, 0, -14), 'jaw': (20, 0, 0), 'wing1.L': (0, -4, 6), 'wing1.R': (0, 8, -2)},
        {'legL': (.10, -.42, 0), 'legR': (-.10, .20, 0), 'armL': dict(c=(.06, -.24, .20), r=(-8, 0, -10)), 'armR': dict(c=(.02, -.02, -.10), r=(6, 0, 12))})
fold = lambda a, b=0: {**both('wing1', 0, a, b), **both('wing2', 0, a * .7, b * .6)}
m.play('idle', 96, {24: {'hips': dict(loc=(0, 0, -.03)), 'chest': (-2, 0, 1), 'neck1': (2, 0, 0), 'head': (-2, 0, 5), 'jaw': (-3, 0, 0), **fold(-3)}, 48: {'hips': dict(loc=(.03, 0, 0)), 'chest': (0, 0, 2), 'head': (0, 0, 9), **fold(2)},
                    72: {'hips': dict(loc=(.01, 0, -.03)), 'chest': (-2, 0, 0), 'neck1': (2, 0, 0), 'head': (-2, 0, 2), 'jaw': (-3, 0, 0), **fold(-2)}},
       {'armL': {48: dict(c=(0, -.04, .03))}, 'armR': {48: dict(c=(0, .02, .03))}}, loop=True)
AT = {10: {'hips': dict(loc=(0, .30, -.22), rot=(-10, 0, -10)), 'chest': (-14, 0, -16), 'neck1': (-8, 0, 0), 'head': (4, 0, 12), 'jaw': (-14, 0, 0), **fold(-22, 14)},
      17: {'hips': dict(loc=(0, -.45, .42), rot=(4, 0, 0)), 'chest': (-6, 0, -12), 'neck1': (0, 0, 0), 'head': (0, 0, 6), 'jaw': (0, 0, 0), **fold(24, 0)},
      23: {'hips': dict(loc=(0, -1.35, .20), rot=(14, 0, 14)), 'chest': (16, 0, 24), 'neck1': (6, 0, 0), 'head': (-8, 0, -14), 'jaw': (20, 0, 0), **fold(-8, 10)},
      28: {'hips': dict(loc=(0, -1.70, -.26), rot=(16, 0, 16)), 'chest': (18, 0, 26), 'neck1': (4, 0, 0), 'head': (-14, 0, -18), 'jaw': (26, 0, 0), **fold(-16, 12)},
      38: {'hips': dict(loc=(0, -1.66, -.20), rot=(10, 0, 10)), 'chest': (10, 0, 16), 'neck1': (0, 0, 0), 'head': (-10, 0, -10), 'jaw': (18, 0, 0), **fold(-8, 6)},
      50: {'hips': dict(loc=(0, -.70, .20), rot=(-2, 0, 0)), 'chest': (0, 0, 4), 'neck1': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), **fold(18, 0)},
      60: {'hips': dict(loc=(0, .04, -.12), rot=(-2, 0, 0)), 'chest': (0, 0, 0), **fold(-6)}}
step = lambda o: {12 + o: dict(g=(0, 0, 0), w=1), 18 + o: dict(w=0, c=(0, -.10, .16), r=(22, 0, 0)), 24 + o: dict(g=(0, -1.66, 0)), 26 + o: dict(w=1, g=(0, -1.66, 0), c=(0, 0, 0), r=(0, 0, 0)), 42 + o: dict(w=1, g=(0, -1.66, 0)), 50 + o: dict(w=0, c=(0, .04, .12), g=(0, -.8, 0)), 56 + o: dict(g=(0, 0, 0)), 58 + o: dict(w=1, g=(0, 0, 0), c=(0, 0, 0))}
m.play('attack', 72, AT, {'legL': step(0), 'legR': step(3),
       'armR': {10: dict(c=(-.10, .34, .86), r=(-70, 0, 30)), 17: dict(c=(-.10, .10, 1.10), r=(-90, 0, 20)), 23: dict(c=(.40, -.78, .20), r=(0, 0, -10)), 27: dict(c=(1.00, -.62, -.42), r=(30, 0, -30)), 38: dict(c=(.80, -.40, -.30), r=(20, 0, -20)), 52: dict(c=(0, 0, 0), r=(0, 0, 0))},
       'armL': {10: dict(c=(.10, -.10, .20)), 23: dict(c=(.24, .30, .10), r=(0, 0, 20)), 38: dict(c=(.20, .20, .05)), 52: dict(c=(0, 0, 0))}},
       merge(show('fx_c1', (21, .3), (25, 1), (31, 1.08), (34, (1.1, .02, 1.1))), show('fx_c2', (22, .3), (26, 1), (32, 1.08), (35, (1.1, .02, 1.1))), show('fx_c3', (23, .3), (27, 1), (33, 1.08), (36, (1.1, .02, 1.1))),
             show('fx_floor', (27, .2), (36, 1.1), (42, (1.25, .02, 1.25)))), hit=25)
m.play('defend', 66, {8: {'hips': dict(loc=(0, .12, -.20), rot=(4, 0, -4)), 'chest': (10, 0, 6), 'neck1': (10, 0, 0), 'neck2': (8, 0, 0), 'head': (4, 0, 8), 'jaw': (-18, 0, 0), **both('wing1', 0, 14, -52), **both('wing2', 0, 8, -46), **both('wing3', 0, 0, -30)},
                      16: {'hips': dict(loc=(0, .20, -.24), rot=(2, 0, -4)), 'chest': (12, 0, 6), 'neck1': (12, 0, 0), 'neck2': (8, 0, 0), 'head': (4, 0, 8), 'jaw': (-18, 0, 0), **both('wing1', 0, 16, -58), **both('wing2', 0, 8, -50), **both('wing3', 0, 0, -34)},
                      42: {'hips': dict(loc=(0, .12, -.20), rot=(3, 0, -4)), 'chest': (10, 0, 6), 'neck1': (10, 0, 0), 'neck2': (8, 0, 0), 'head': (4, 0, 8), 'jaw': (-18, 0, 0), **both('wing1', 0, 14, -54), **both('wing2', 0, 8, -46), **both('wing3', 0, 0, -30)},
                      52: {'hips': dict(loc=(0, -.02, .04)), 'chest': (-6, 0, 0), 'neck1': (-4, 0, 0), 'head': (-4, 0, 0), 'jaw': (10, 0, 0), **fold(-12)}},
       {'armL': {8: dict(c=(-.42, -.20, .46), r=(-50, 0, 40)), 42: dict(c=(-.42, -.20, .46), r=(-50, 0, 40))}, 'armR': {8: dict(c=(.42, -.36, .40), r=(-50, 0, -40)), 42: dict(c=(.42, -.36, .40), r=(-50, 0, -40))}},
       show('fx_ward', (9, .2), (14, 1), (40, 1), (45, (1.05, 1.05, .02))), guard=(8, 42))
m.play('summon', 66, {0: {'hips': dict(loc=(0, .10, -.62), rot=(16, 0, 0)), 'chest': (22, 0, 0), 'neck1': (18, 0, 0), 'neck2': (16, 0, 0), 'head': (14, 0, 12), 'jaw': (-20, 0, 0), **both('wing1', 0, 34, -40), **both('wing2', 0, 40, -30), **both('wing3', 0, 20, -20)},
                      12: {'hips': dict(loc=(0, .10, -.66), rot=(17, 0, 0)), 'chest': (24, 0, 0), 'neck1': (18, 0, 0), 'neck2': (16, 0, 0), 'head': (14, 0, 12), 'jaw': (-20, 0, 0), **both('wing1', 0, 36, -42), **both('wing2', 0, 42, -30), **both('wing3', 0, 20, -20)},
                      26: {'hips': dict(loc=(0, .06, .06), rot=(-6, 0, 0)), 'chest': (-14, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-6, 0, 0), 'head': (-10, 0, 8), 'jaw': (16, 0, 0), **both('wing1', 0, -20, 16), **both('wing2', 0, -14, 10), **both('wing3', 0, -8, 0)},
                      42: {'hips': dict(loc=(0, .06, .02), rot=(-5, 0, 0)), 'chest': (-12, 0, 0), 'neck1': (-12, 0, 0), 'neck2': (-6, 0, 0), 'head': (-12, 0, 8), 'jaw': (20, 0, 0), **both('wing1', 0, -15, 12), **both('wing2', 0, -10, 8), **both('wing3', 0, -6, 0)},
                      54: {'hips': dict(loc=(0, 0, -.06)), 'chest': (2, 0, 0), 'neck1': (2, 0, 0), 'neck2': (0, 0, 0), 'head': (0, 0, 0), 'jaw': (0, 0, 0), **fold(2)}},
       {'armL': {0: dict(c=(-.30, -.10, .20), r=(-20, 0, 30)), 12: dict(c=(-.30, -.10, .20), r=(-20, 0, 30)), 26: dict(c=(.36, .10, .16), r=(-20, 0, -30)), 42: dict(c=(.30, .08, .12), r=(-16, 0, -26))},
        'armR': {0: dict(c=(.30, -.10, .20), r=(-20, 0, -30)), 12: dict(c=(.30, -.10, .20), r=(-20, 0, -30)), 26: dict(c=(-.36, .10, .16), r=(-20, 0, 30)), 42: dict(c=(-.30, .08, .12), r=(-16, 0, 26))}},
       show('fx_aura', (22, .2), (36, 1.2), (44, (1.4, .02, 1.4))))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=-7, zoom=1.52, shift=(.039, .010)), soft=0)
