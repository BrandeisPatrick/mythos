"""Amanitor, Duellist of the Fairy Ring: a death cap (Amanita phalloides). The silky olive green cap with dark fibres running to the rim is his hat and his blade,
white gills below it; the torn ring hangs from his throat like a short mantle, the sac he grew from hangs round his hips."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('amanitor', 'Amanitor, Duellist of the Fairy Ring', deck='Garden', role='small', attribute='EARTH', type='Plant', level=4, atk=1800, defense=1300, accent='#dff08a',
            range='melee', reach=3.6, lore='The ring in the grass is the mark he paced out for his duels. He bows before each one. Nobody has yet been polite enough to bow twice.')
IV0, IV1, IV2 = '#8aa05c', '#d5dba4', '#f1f0cd'
A = rig(m, hip=.62, waist=.74, chest=1.02, neck=1.20, head=1.32, top=1.72, sh=.19, armz=1.12, elbow=(.42, .03, .90), hand=(.60, -.06, .70), fist=(.67, -.09, .60), leg=.115, knee=.35, ankle=.10, foot=.18)
m.bone('cap', (0, 0, 1.56), (0, 0, 1.95), 'head')

# ---- the body: a pale stem with the greenish zigzag of the real one
parts = [tube([(0, 0, .56), (0, 0, .68), (0, 0, .84), (0, -.01, 1.02), (0, 0, 1.14), (0, 0, 1.26), (0, -.01, 1.40), (0, -.01, 1.54), (0, 0, 1.66)], [(.15, .135), (.17, .15), (.135, .12), (.185, .145), (.15, .13), .105, (.155, .150), (.150, .145), .11], 20, 5)]
for q in (1, -1):
    parts += [tube([(q * .10, 0, 1.11), (q * .20, 0, 1.13), (q * .31, .02, 1.02), (q * .42, .03, .90), (q * .52, -.02, .79), (q * .60, -.06, .70)], [.075, .092, .068, .056, .070, .048], 14, 4)]
    parts += [tube([(q * .09, 0, .66), (q * .12, -.01, .50), (q * .115, -.02, .35), (q * .12, .01, .22), (q * .115, 0, .10)], [.115, .100, .068, .078, .050], 14, 4)]
    parts += rootfoot(q, .115, 0, .10, .22, .055, toes=(-20, 14, 50))
EX, EZ, EW, EH = .066, 1.475, .098, .040


def bodyart(t):
    a = np.arctan2(t.wx, -t.wy)
    ax = np.abs(t.wx)
    limb = smoothstep(np.maximum(ax - .20, 0) + smoothstep(-t.wz, -.60, -.50), .0, .10)
    pale = t.ramp(t.wz, [(.55, IV0), (.85, IV1), (1.3, IV2)])
    green = t.ramp(t.wz, [(.1, G0), (.6, G1), (1.1, G2)])
    t.paint(green).paint(pale, 1 - limb)
    u = (t.wx + t.wy) * 14
    zz = np.abs(((t.wz + .022 * np.abs((u % 2) - 1) * 2) / .075) % 1 - .5)       # rows of zigzag, broken up
    k = smoothstep(zz, .30, .40) * smoothstep(t.noise(.10, 3, 1), -.5, .3)
    t.paint(mix('#8ea353', G3, .3), k * (1 - limb) * .60 * (t.wz < 1.30)).paint(G3, k * limb * .35)
    t.shade(.34, smoothstep(t.hollow, .3, .95), '#3f5a2a')
    hood = smoothstep(t.wz, 1.52, 1.60)
    t.shade(.6, hood, G0)
    eyeseat(t, EX, EZ, EW, EH, 16)
    t.paint(BARK1, smoothstep(-t.wz, -.17, -.03) * .75)
    for z in (.36, .17):
        t.paint(PALE2, t.band(t.wz, z, .02, .003)).raise_(.006, t.band(t.wz, z, .04, .012))


body = fuse(parts, voxel=.016, smooth=5, tris=9000).paint('#ffffff').surface('smooth')
m.add(body.brush(bodyart), bones=[b for b in CORE], power=5)
hands(m, (.60, -.06, .70), (.5, -.2, -.85), .072, back=(.9, .2, .5))
eyes(m, Skin(body), EX, EZ, EW, EH, slant=16, lift=.006)

# ---- the cap
RC = .50
prof = [(0, 1.60), (.13, 1.598), (.16, 1.615), (.30, 1.645), (.42, 1.632), (.478, 1.600), (RC, 1.592), (RC + .010, 1.612), (.488, 1.67), (.42, 1.765), (.31, 1.85), (.17, 1.908), (.07, 1.93), (0, 1.935)]


def capart(t):
    r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    top = np.maximum(t.soft(t.n[:, 2] - .02, .06), t.soft(r - .489, .003))
    t.paint(t.ramp(r, [(0, '#1d4a1e'), (.12, '#2a6e2a'), (.30, '#439a36'), (.44, '#7db944'), (.51, '#d7e88e')]))
    f = t.noise(1., 3, 2, on=(np.cos(a) * 9, np.sin(a) * 9, r * 1.6))
    fine = np.abs((a * 60 / (2 * pi) + f * .5) % 1 - .5)
    t.shade(.45, smoothstep(f, .15, .8) * smoothstep(-r, -.48, -.2), '#12391c').shade(.42, smoothstep(fine, .32, .5) * smoothstep(r, .10, .25), '#12391c').light(.20, smoothstep(-f, .3, .9), '#e6f59a')
    t.raise_(.003, smoothstep(-f, -.2, .6) * top)
    t.light(.30, np.exp(-((r - .37) / .04) ** 2) * top * .7, '#f4ffc8')                      # the silky shine on its shoulder
    # a scrap of the veil he broke through, in the form of the family's leaf
    sign(t, np.arctan2(t.x, -t.y), r - .06, .27, top)
    # below: gills
    g = np.abs((a * 58 / (2 * pi)) % 1 - .5) * 2
    low = 1 - top
    t.paint(t.ramp(r, [(.1, '#c9cf9a'), (.3, IV2), (.5, IV1)]), low)
    t.shade(.62, smoothstep(g, .45, 1) * low, '#5a6a38').raise_(.010, (1 - smoothstep(g, .4, 1)) * low * smoothstep(r, .14, .2))
    t.shade(.4, smoothstep(-r, -.30, -.12) * low, '#4a5a30')


cap = lathe(prof, 56, 3, 180)
cap.warp(lambda v: v + np.stack([0 * v[:, 0], 0 * v[:, 0], .022 * np.sin(np.arctan2(v[:, 1], v[:, 0]) * 3 + .6) * smoothstep(np.hypot(v[:, 0], v[:, 1]), .3, .6)], 1))
m.add(cap.paint('#ffffff').use('bone').surface('smooth').brush(capart), 'cap')


# ---- the ring at the throat, with the sign; the torn sac at the hips
def veil(R0, R1, z0, z1, n, torn, seg=60, thick=.014, steps=7, slit=0., sw=.7):
    """A hanging skin about the stem, pleated, its hem torn into n soft tongues."""
    a = np.linspace(0, 2 * pi, seg, endpoint=False)
    R, F = [], []
    for sd in (1, -1):
        for q in (np.linspace(0, 1, steps) if sd > 0 else np.linspace(1, 0, steps)):
            L = 1 - torn * (.5 - .5 * np.cos(a * n)) - slit * np.exp(-((np.angle(np.exp(1j * (a + pi / 2)))) / .35) ** 2)
            z = z0 + (z1 - z0) * q * L
            r = R0 + (R1 - R0) * (q * L) ** sw + .010 * np.cos(a * n * 2) * q + thick / 2 * sd
            R.append(np.stack([r * cos(a), r * sin(a) * .92, z], 1)); F.append(np.stack([a / (2 * pi) * 3, np.full(seg, float(sd)), np.full(seg, q)], 1))
    from forge import _stitch
    g = _stitch(R + [R[0]], False, 180, F + [F[0]])
    return g.paint('#ffffff').use('bone').surface('smooth')


def ringart(t):
    q = np.clip((1.262 - t.wz) / .26, 0, 1)
    a = np.arctan2(t.wx, -t.wy)
    out = smoothstep(t.wx * t.n[:, 0] + t.wy * t.n[:, 1], -.02, .02)
    t.paint(t.ramp(q, [(0, G1), (.55, G2), (1, '#9fce62')]))
    s = np.abs((a * 45 / (2 * pi)) % 1 - .5) * 2
    t.shade(.35, smoothstep(s, .5, 1), G0).raise_(.004, 1 - smoothstep(s, .5, 1))
    sign(t, a, 1.262 - t.wz, .235, out)
    t.paint(PALE, t.soft(q - .93, .02) * .8)
    t.shade(.5, (1 - out), G0)


def sacart(t):
    q = np.clip((.80 - t.wz) / .42, 0, 1)
    a = np.arctan2(t.wx, -t.wy)
    t.paint(t.ramp(q, [(0, IV0), (.4, IV1), (1, IV2)]))
    s = np.abs((a * 24 / (2 * pi) + t.noise(.1, 5, 1) * .5) % 1 - .5) * 2
    t.shade(.35, smoothstep(s, .55, 1), '#7d8f4e').raise_(.005, 1 - smoothstep(s, .5, 1)).shade(.30, smoothstep(-q, -.35, 0), '#5f7a34')
    t.paint(G2, t.band(q, .10, .05, .01) * .8)


m.add(veil(.105, .43, 1.275, 1.00, 6, .22, sw=.62).brush(ringart), bones=['chest', 'neck'], power=3)
SK = []
for i, a_ in enumerate((0, 72, 144, 216, 288)):
    r_ = A_(sin(math.radians(a_)), -cos(math.radians(a_)), 0)
    SK.append(m.bone(f'sac{i}', r_ * .17 + UP * .74, r_ * .29 + UP * .42, 'hips'))
    A.follow([SK[-1]], .5, 2.5, 2.5, 'x', phase=i)
m.add(veil(.135, .30, .81, .39, 5, .34, steps=8).rot(0, 0, 0).brush(sacart), bones=['hips'] + SK, power=4)

# ---- effects: spores that drift off, the fairy ring itself, the line his cap cuts
HITP = A_(0, -2.6, .95)
SP = []
rn = np.random.default_rng(4)
for i in range(10):
    b = fxbone(m, f'fx_spore{i}', HITP)
    m.add(ball(.026 + .012 * (i % 3), 10, 6).move(*HITP).paint('#e9f7a0').use('glow:#dff08a'), b)
    a = 2 * pi * i / 10
    SP.append((b, A_(cos(a), .3 * sin(a * 2), .55 * sin(a) + .35)))
fxbone(m, 'fx_cut', HITP); g = fxring(.95, .20, '#fbffd8', '#b9dc5a', .85).rot(12, 0, 0).move(*HITP); m.add(g, 'fx_cut')
fxbone(m, 'fx_ring', (0, 0, .03)); m.add(fxring(1.05, .13, '#fbffd8', '#b9dc5a', .8).move(0, 0, .03), 'fx_ring')
SMALL = []
for i in range(7):                                                          # the ring of small mushrooms
    a = 2 * pi * (i + .5) / 7
    p = A_(sin(a), -cos(a), 0) * .98
    b = fxbone(m, f'fx_shroom{i}', p)
    h = .20 + .06 * (i % 3)
    g = lathe([(0, 0), (.030, 0), (.024, h * .7), (.022, h * .8), (.085, h * .78), (.105, h * .80), (.09, h * .98), (.05, h * 1.10), (0, h * 1.13)], 16, 2, 180).move(*p)
    m.add(g.paint('#ffffff').brush(lambda t, h=h: t.paint(t.ramp(t.z / h, [(0, IV1), (.76, IV2), (.80, '#9fce62'), (1.1, G1)]))), b)
    SMALL.append(b)

# ---- moves
A.ready = {'@hips': (0, .02, -.055), 'hips': (2, 0, 22), 'chest': (3, 0, 12), 'neck': (0, 0, -14), 'head': (4, 0, -14), 'cap': (-9, -7, 0), 'hand.L': (.34, -.48, .98), 'hand.R': (-.44, .14, .80), 'pole.L': (.9, .3, -.6), 'pole.R': (-.8, .8, .1),
           'foot.L': (.13, -.26, .10), 'foot.R': (-.18, .20, .10), 'sole.L': (0, 0, 6), 'sole.R': (0, 0, -52), 'knee.L': (.2, -1, 0), 'knee.R': (-.8, -.8, 0)}
A.play('idle', 84, {42: {'@hips': (0, .01, -.075), 'chest': (0, 0, 10), 'cap': (-11, -5, 0), 'hand.L': (.31, -.50, 1.05), 'hand.R': (-.43, .12, .85)}}, loop=True, blink=(24, 64), step=4)
HIT = 30
bow = {'@hips': (0, .10, -.12), 'hips': (10, 0, 10), 'chest': (26, 0, 4), 'neck': (8, 0, 0), 'head': (12, 0, 0), 'cap': (6, 0, 0), 'hand.L': (.56, .10, .92), 'hand.R': (-.12, -.36, .92)}
coil = {'@hips': (0, .06, -.16), 'hips': (4, 0, 60), 'chest': (4, 0, 40), 'neck': (0, 0, -36), 'head': (0, 0, -40), 'hand.L': (.10, .42, 1.0), 'hand.R': (-.24, -.36, 1.0), 'foot.L': (.13, -.26, .10)}
spin = lambda a, y, z, t=30: {'@root': (0, y, z), 'root': (0, 0, a), '@hips': (0, 0, -.02), 'hips': (t, 0, 0), 'chest': (10, 0, 0), 'neck': (4, 0, 0), 'head': (4, 0, 0), 'cap': (8, 0, 0), 'hand.L': (.74, -.1, 1.02), 'hand.R': (-.74, -.1, 1.02), 'pole.L': (0, .3, -1), 'pole.R': (0, .3, -1),
                              'foot.L': (.12, .12, .16), 'foot.R': (-.12, .22, .20), 'sole.L': (30, 0, 0), 'sole.R': (34, 0, 0), 'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0)}
land = {'@root': (0, -1.55, 0), 'root': (0, 0, -720), '@hips': (0, -.10, -.17), 'hips': (14, 0, -26), 'chest': (16, 0, -24), 'neck': (0, 0, 14), 'head': (4, 0, 16), 'cap': (16, 0, 0), 'hand.L': (.55, -.42, .95), 'hand.R': (-.50, .30, 1.15), 'foot.L': (.20, -.38, .10), 'foot.R': (-.22, .26, .10)}
K = {}
show(K, 'fx_cut', (HIT - 2, .4), (HIT + 4, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 11, 1.25), (HIT + 15, .02))
for i, (b, d) in enumerate(SP):
    show(K, b, (HIT, .2, d * .15), (HIT + 8, 1.2, d * .65), (HIT + 20, .9, d * .85 + UP * .15), (HIT + 30, .02, d * 1.0 + UP * .35))
A.play('attack', 72, {8: bow, 12: bow, 17: coil, 21: spin(-180, -.5, .18, 14), 25: spin(-380, -1.15, .30), HIT: spin(-620, -1.55, .16, 34), 34: land, 42: land,
                      56: {'@root': (0, -.55, .10), 'root': (0, 0, -720), 'foot.L': (.13, -.26, .14)}, 66: {'@root': (0, 0, 0), 'root': (0, 0, -720), '@hips': (0, .02, -.09)}, 72: {'@root': (0, 0, 0), 'root': (0, 0, -720)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .08, -.24), 'hips': (16, 0, 0), 'chest': (20, 0, 0), 'neck': (8, 0, 0), 'head': (14, 0, 0), 'cap': (30, 0, 0), '@cap': (0, -.10, -.10), 'hand.L': (.22, -.36, .92), 'hand.R': (-.22, -.34, .90), 'pole.L': (1, 0, -.4), 'pole.R': (-1, 0, -.4)}
K = {}
show(K, 'fx_ring', (8, .3), (15, 1.0), (26, .94), (42, 1.0), (50, .02))
for i, b in enumerate(SMALL):
    show(K, b, (7 + i, .05), (14 + i, 1.25), (18 + i, 1.1), (43 + i % 3, 1.1), (50 + i % 3, .02))
A.play('defend', 60, {11: g_, 19: g_ | {'@hips': (0, .15, -.27)}, 41: g_}, guard=(11, 42), fxkeys=K)
K = {}
show(K, 'fx_ring', (2, .3), (12, 1.0), (34, 1.0), (42, 1.2), (46, .02))
for i, b in enumerate(SMALL):
    show(K, b, (0 + i, .05), (9 + i, 1.25), (13 + i, 1.1), (42 + i % 3, 1.1), (52 + i % 3, .02))
bud = {'*root': .42, 'root': (0, 0, -140), '@hips': (0, 0, -.30), 'hips': (0, 0, 0), 'chest': (12, 0, 0), 'neck': (0, 0, 0), 'head': (4, 0, 0), 'cap': (0, 0, 0), '*cap': (.62, 1.05, .62), '@cap': (0, 0, -.12), 'hand.L': (.13, -.28, .92), 'hand.R': (-.13, -.28, .90), 'pole.L': (1, 0, -.4), 'pole.R': (-1, 0, -.4)}
A.ready |= {'*cap': (1, 1, 1), '@cap': (0, 0, 0)}
A.play('summon', 62, {0: bud, 8: bud | {'*root': .5}, 24: bud | {'*root': 1.04, 'root': (0, 0, -10), '@hips': (0, 0, -.04), '*cap': (.66, 1.05, .66)}, 34: {'*root': 1.0, 'root': (0, 0, 0), '@hips': (0, 0, .0), 'chest': (-8, 0, 0), 'head': (-8, 0, 0), 'cap': (-6, 0, 0), '*cap': (1.10, .92, 1.10), 'hand.L': (.62, -.14, 1.20), 'hand.R': (-.62, -.14, 1.20)},
                      44: bow | {'*root': 1., '*cap': (1, 1, 1)}, 50: bow | {'*root': 1., '*cap': (1, 1, 1)}, 62: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='summon', frame=36, yaw=26, pitch=0, zoom=1.35), ao_tint='#2a4a2a', ao=.45)
