"""Voxalier, Knight of the Last Continue: a tall calm knight in a cloak that reaches the ground. His sword, as long as he is to the chin, stands planted before him; its core is the last light left on."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('voxalier', 'Voxalier, Knight of the Last Continue', attribute='LIGHT', type='Arcade Knight', level=6, atk=2500, defense=1900,
          accent='#ff3b52', range='melee', reach=4.3,
          lore='When the last coin is gone and the lamps go out, one blade still burns beside the gate. He does not ask whether you want to go on. He makes room.')
m.letter('n', ['#050d24', '#0a1838', '#10264f', '#19376a', '#2d5590'])          # night blue of the cloak
m.letter('i', ['#a88f68', '#cdb68c', '#e8d8b4', '#f7efd8', '#fffdf2'])          # ivory
m.letter('r', ['#3a0512', '#5e0a1c', '#8a1228', '#b01c36', '#d84a5c'])          # lining
m.letter('s', ['#0e1a2e', '#1a2f4e', '#2a476f', '#43699a', '#86a8cd'])          # dark steel
GR = (0, -8, 24)                                                             # the grip, where both hands lie
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 0, 15), c(0, 0, 18), 'root')
m.bone('chest', c(0, 0, 20), c(0, 0, 28), 'hips')
m.bone('head', c(0, 0, 32), c(0, 0, 38), 'chest')
m.bone('blade', c(*GR), c(0, -8, 28), 'hips')
for q, s_ in ((1, '.L'), (-1, '.R')):
    m.bone('arm1' + s_, c(7 * q, 0, 28), c(9 * q, -2, 22.5), 'chest')
    m.bone('arm2' + s_, c(9 * q, -2, 22.5), c(2 * q, -7.6, 23.5), 'arm1' + s_)
    m.bone('hand' + s_, c(2 * q, -7.6, 23.5), c(0, -8, 23.5), 'arm2' + s_)
    m.bone('leg1' + s_, c(3 * q, 0, 15), c(3 * q, -1, 8), 'hips')
    m.bone('leg2' + s_, c(3 * q, -1, 8), c(3 * q, 0, 2), 'leg1' + s_)
    m.bone('foot' + s_, c(3 * q, 0, 2), c(3 * q, -3, .4), 'leg2' + s_)
cape = m.chain('cape', [c(0, 2, 31), c(0, 4, 21), c(0, 5, 11), c(0, 6, 0)], 'chest')

# ---- breastplate, belt, long tabard
torso = Vox()
for z in range(18, 32):
    a, b = np.interp(z, [18, 21, 27, 31], [3.6, 4.2, 6.0, 4.6]), np.interp(z, [18, 21, 27, 31], [2.4, 2.6, 3.4, 2.6])
    for x in range(-7, 8):
        for y in range(-5, 5):
            if (abs(x) / a) ** 2.6 + (abs(y) / b) ** 2.6 <= 1:
                torso.c[x, y, z] = 'k' if z <= 19 else 's'
f_ = lambda v, x, z: min([b for a, b, k in v.c if a == x and k == z] or [0])
for z in range(20, 32):                                                     # ivory lines: collar, middle ridge, rim of the breastplate
    for x in range(-6, 7):
        if (x, f_(torso, x, z), z) in torso.c and (x == 0 or z == 31 or z == 20 + abs(x) // 3):
            torso.c[x, f_(torso, x, z), z] = 'i'
m.part('torso', torso, 'chest', chunks=2)
hips = Vox().ball((0, 0, 16), (4.4, 3, 2.6), 's', 2.8).box((-4, 4), (-3, 2), 18, 'a').box((-1, 1), -4, (17, 19), 'i').box(0, -4, 18, 'a')
hips.box((-2, 2), -4, (5, 16), 'i').box((-2, 2), 3, (9, 16), 'n')
for x in range(-2, 3):
    hips.c[x, -4, 4 + (abs(x) + 1) // 2] = 'a'
m.part('hips', hips, 'hips', chunks=1)
m.sign('hips', 'front', (0, 9), 's')

# ---- great helm: one block, a black slit with two lights, an ivory cross over face and crown
head = Vox()
for z in range(32, 41):
    a = np.interp(z, [32, 34, 38, 40], [2.9, 3.4, 3.4, 2.4])
    for x in range(-4, 5):
        for y in range(-4, 5):
            if (abs(x) / a) ** 3.2 + (abs(y + .2) / (a + .3)) ** 3.2 <= 1:
                head.c[x, y, z] = 's'
for x in range(-3, 4):
    y = f_(head, x, 36)
    for k, l in ((37, 'i'), (36, 'k'), (35, 'i')):
        if (x, f_(head, x, k), k) in head.c:
            head.c[x, f_(head, x, k), k] = l
    if abs(x) == 2:
        head.c[x, f_(head, x, 36), 36] = 'e'
for z in range(32, 41):
    head.c[0, f_(head, 0, z), z] = 'i'
ridge = {(y + b, z + e) for (x, y, z) in head.c if x == 0 for b, e in ((-1, 0), (1, 0), (0, 1), (-1, 1), (1, 1)) if z >= 33 and (0, y + b, z + e) not in head.c}
for y, z in ridge:                                                          # a comb that lies close round the helmet
    if y < 2 or z > 35:
        head.c[0, y, z] = 'i'
m.part('head', head, 'head', chunks=1)

# ---- arms: broad shoulders, both hands on the grip
for q, a in ((1, 'L'), (-1, 'R')):
    side = '.' + a
    pad = Vox().ball((8, 0, 28.6), (3.6, 4.2, 3.2), 's', 2.6, lambda x, y, z: z >= 26)
    pad.swap('i', lambda x, y, z: z == 26); pad.box((6, 9), (-1, 0), 32, 'i')
    m.part('pad' + a, pad if q > 0 else pad.mirror(), 'arm1' + side, 2)
    up = Vox().bar([(8, -.5, 26), (9, -2, 22)], (3, 3, 2), 'k').cut(lambda x, y, z: (x, y, z) in pad.c)
    m.part('up' + a, up if q > 0 else up.mirror(), 'arm1' + side)
    fore = Vox().bar([(9, -2.4, 22), (5, -6, 23)], (3, 3, 3), 's').bar([(5, -6, 23), (4, -7, 23)], (2, 4, 4), 'i')
    m.part('fore' + a, fore if q > 0 else fore.mirror(), 'arm2' + side)
    m.joint('arm2' + side, c(9 * q, -2, 22.5), size=2.6)
    z = 24 if q > 0 else 21                                                  # one hand above the other
    hand = Vox().box((1, 3), (-9, -7), (z - 1, z + 1), 'k').box((-1, 1), -10, (z - 1, z + 1), 'k').box((2, 3), -9, (z, z + 1), 'i')
    m.part('hand' + a, hand if q > 0 else hand.mirror(), 'blade', 1)
# ---- legs in greaves, mostly under the cloak
for q, a in ((1, 'L'), (-1, 'R')):
    m.part('thigh' + a, Vox().bar([(3 * q, 0, 14), (3 * q, -1, 9)], (3, 3, 2), 'k'), 'leg1.' + a)
    m.part('shin' + a, Vox().bar([(3 * q, -1, 8), (3 * q, 0, 3)], (4, 4, 2), 's').box((2 * q, 4 * q), -3, (7, 9), 'i'), 'leg2.' + a)
    m.part('foot' + a, Vox().box((2 * q, 4 * q), (-3, 2), (0, 1), 's').box((2 * q, 4 * q), -4, 0, 'i').box((2 * q, 4 * q), (-1, 1), 2, 's'), 'foot.' + a, 0)

# ---- the sword: guard at the belt, a broad blade with a core of light, its point in the ground
sw = Vox().box((-2, 2), -8, (3, 17), 'w').box((-1, 1), -8, (1, 2), 'w').box(0, -8, 0, 'w').box(0, -8, (2, 17), 'o').box((-1, 1), (-9, -7), (5, 17), 'w').box(0, (-9, -7), (4, 17), 'o')
sw.box((-7, 7), -8, 18, 'i').box((-6, 6), (-9, -7), 18, 'i').box((-7, -6), -8, (17, 18), 'i').box((6, 7), -8, (17, 18), 'i').box((-8, -8), -8, 17, 'a').box((8, 8), -8, 17, 'a').box((-1, 1), (-9, -7), 19, 'i').box(0, -8, (20, 26), 'k').box((-1, 1), (-9, -7), (27, 28), 'i').box(0, -8, 29, 'a').box(0, -10, 18, 'a')
m.part('sword', sw, 'blade', chunks=1)

# ---- the cloak: one bell of cloth in deep folds, open in front, red inside
CL = [Vox(), Vox(), Vox()]
for z in range(0, 33):
    w = np.interp(z, [0, 8, 20, 27, 30, 32], [15, 13, 10.4, 10.2, 8.0, 5.2]); d = np.interp(z, [0, 8, 20, 27, 30, 32], [9.5, 8, 6.2, 5.2, 4.4, 3.8])
    gap = np.interp(z, [0, 10, 20, 26, 29, 32], [8.6, 7.4, 6.4, 6.8, 6.4, 2.6])
    for x in range(-18, 19):
        for y in range(-13, 15):
            a = math.atan2((y - 1) / d, x / w)
            fc = math.cos(a * 10); fold = fc * np.interp(z, [0, 12, 26, 30], [.075, .055, .015, 0])
            e = math.hypot(x / w, (y - 1) / d) - fold
            th = 2.0 / min(w, d)
            if 1 - th < e <= 1 and not (y < 0 and abs(x) < gap) and y >= -6:
                inner = e < 1 - th * .5
                l = 'r' if inner else 'i' if z == 1 else 's' if fc > .72 and z < 25 and not (y > 0 and abs(x) < 8) else 'n'
                if y <= 0 and abs(x) < gap + 1.4 and z > 1:
                    l = 'i'                                                 # ivory hem along the opening
                CL[0 if z > 20 else 1 if z > 10 else 2].c[x, y, z] = l
taken = lambda q: any(q in v for v in (torso.c, head.c))
for i, v in enumerate(CL):
    v.cut(lambda x, y, z: (x, y, z) in torso.c or (x, y, z) in head.c or (z >= 26 and abs(x) >= 5 and y < 4 and abs(x) > 5 and z < 32 and ((abs(x) - 8) / 3.6) ** 2 + (y / 4.2) ** 2 + ((z - 28.6) / 3.2) ** 2 < 1.0))
    whole(v)
    for (x, y, z), l in list(v.c.items()):                                  # red only where cloth lies outside of it
        if l == 'r' and ((x + (1 if x >= 0 else -1), y, z) not in v.c or (y > 0 and (x, y + 1, z) not in v.c)) and z != 1:
            v.c[x, y, z] = 'n'
    m.part(f'cape{i}', v, cape[i], chunks=(2, 4, 4)[i])
big = [''.join(ch * 2 for ch in r).replace('a', 'i') for r in SIGN for _ in (0, 1)]
m.ink('cape1', 'back', big, at=(1.5, 18.5), lift=.006)

# ---- effects
COL = (CYAN, '#ffffff', '#c8f3ff', '#ff3b52')
Y0 = -4.3
m.bone('fx_cut', (0, -1.6, 2.2), (0, -1.6, 2.6), 'root'); m.fx_arc('fx_cut', (0, -1.6, 2.2), 2.65, 125, -38, 36, .19)
m.bone('fx_hit', (0, Y0, .25), (0, Y0, .6), 'root'); m.fx_crumbs('fx_hit', (0, Y0, .4), 1.0, 30, colours=COL); m.fx_ring('fx_hit', (0, Y0, .07), 1.2, 26, .13, colours=COL)
m.bone('fx_ward', (0, -.8, .06), (0, -.8, .4), 'root'); m.fx_ring('fx_ward', (0, -.2, .08), 2.1, 42, .14)
m.bone('fx_plant', (0, -.8, .06), (0, -.8, .4), 'root'); m.fx_ring('fx_plant', (0, -.8, .07), 1.0, 26, .12, colours=COL)

m.stance(m.hovering())
for q in ('.L', '.R'):
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))
    m.ik('hand' + q, ('arm1' + q, 'arm2' + q, 'hand' + q), follow='blade', at=c(2 * (1 if q == '.L' else -1), -7.6, 23.5))
sway = lambda a, n=1: [dict(bones=cape[1:], axis='x', amp=a, cycles=n, lag=.14)]
K = lambda y=0, z=0, rx=0, ch=0, hd=0, by=0, bz=0, br=0, cp=0, rz=0: {'hips': dict(loc=(0, y, z), rot=(rx, 0, rz)), 'chest': (ch, 0, 0), 'head': (hd, 0, 0), 'blade': dict(loc=(0, by, bz), rot=(br, 0, 0)), 'cape1': (cp, 0, 0), 'cape2': dict(loc=(0, 0, max(0, -z) + max(0, rx + ch) * .009), rot=(cp - max(0, rx + ch) * .5, 0, 0))}
m.clip('idle', 100, {25: K(0, 0, 0, .8, 1.5), 50: K(0, 0, 0, 1.2, 3), 75: K(0, 0, 0, .6, 1)}, wave=sway(1.3), loop=True)
step = {'foot.L': {17: (0, 0, 0), 20: (0, -.5, .16), 25: (0, -1.15, 0), 44: (0, -1.15, 0), 51: (0, -.5, .12), 58: (0, 0, 0)}, 'foot.R': {22: (0, 0, 0), 27: (0, -.5, .05), 46: (0, -.5, 0), 53: (0, -.2, .08), 58: (0, 0, 0)}}
m.clip('attack', 74, keys({
    6: K(0, 0, 0, 0, 0, -.10, .45, -25), 11: K(.05, 0, -2, -3, -2, -.25, .85, -90, 1), 16: K(.12, 0, -4, -8, -6, -.05, 1.35, -160, 3), 20: K(.15, .02, -5, -11, -8, .15, 1.45, -200, 4),
    23: K(-.5, -.05, 2, -2, 0, -.15, 1.30, -160, -6), 26: K(-1.15, -.10, 9, 9, 2, -.55, .25, -95, -12), 28: K(-1.25, -.12, 11, 12, 2, -.50, -.50, -68, -10),
    40: K(-1.25, -.12, 10, 11, 2, -.50, -.47, -69, -2), 50: K(-.6, -.05, 3, 3, 0, -.30, .30, -50, 4), 60: K(0, 0, 0, 0, 0, -.05, .30, -12, 1)}, m.click(24, 42)), ik=step, wave=sway(2),
    fx=[dict(bone='fx_cut', start=22, peak=27, hold=29, end=36), dict(bone='fx_hit', start=27, peak=32, hold=36, end=46)], hit=28)
body = [n for n in m.chunks if n != 'loose' and not n.startswith(('hand', 'sword'))]
G = K(.05, -.04, 1, 2, 6)
m.clip('defend', 66, keys({7: G, 12: G, 42: G, 54: K()}, settle(m, m.burst(8, 30, 38, [n for n in body if n.startswith('cape')], out=.40, up=.25, stagger=8, centre=(0, .2, 1.4), most=.7))), wave=sway(1),
       fx=[dict(bone='fx_ward', start=6, peak=12, hold=37, end=45)], guard=(9, 40))
m.clip('summon', 72, keys(settle(m, m.gather(46, body + [n for n in m.chunks if n.startswith(('hand', 'sword'))], far=1.8)), {0: K(), 44: K(), 52: K(0, 0, 0, -4, -6, -.05, .55, 0), 55: K(0, 0, 0, -4, -6, -.05, .58, 0), 58: K(0, -.04, 0, 3, 6, 0, 0, 0)}), wave=sway(1.5),
       fx=[dict(bone='fx_plant', start=57, peak=61, hold=63, end=70)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=0, zoom=1.0))
