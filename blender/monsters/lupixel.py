"""Lupixel, Runner of the Side-Scroll: a wolf of cubes in full stride."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('lupixel', 'Lupixel, Runner of the Side-Scroll', attribute='WIND', type='Arcade Beast', level=5, atk=2300, defense=1500,
          accent='#ffd23a', range='melee', reach=3.9,
          lore='It has run from left to right since the first evening, and the world has always been drawn just ahead of its paws. Once it turned round. Nothing was there but the way it had come.')
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 6, 13), c(0, 6, 16), 'root')
m.bone('chest', c(0, 0, 14), c(0, -5, 15), 'hips')
m.bone('neck', c(0, -8, 16), c(0, -12, 19), 'chest')
m.bone('head', c(0, -12, 19), c(0, -18, 20), 'neck')
m.bone('jaw', c(0, -16, 17.6), c(0, -22, 17), 'head')
tail = m.chain('tail', [c(0, 10, 15), c(0, 13, 18), c(0, 17, 21), c(0, 23, 23)], 'hips')
# front foot and hind foot of each side: a trot, the crossed pair in front together
F, B_ = {'.L': (-9, -12), '.R': (-5, -1)}, {'.L': (8, 12), '.R': (5, 4)}      # (knee, paw) along y
for q, s_ in ((1, '.L'), (-1, '.R')):
    k, p = F[s_]
    m.bone('fore1' + s_, c(3 * q, -5, 13), c(3 * q, k, 7), 'chest')
    m.bone('fore2' + s_, c(3 * q, k, 7), c(3 * q, p, 1.5), 'fore1' + s_)
    m.bone('paw' + s_, c(3 * q, p, 1.5), c(3 * q, p - 3, .3), 'fore2' + s_)
    k, p = B_[s_]
    m.bone('leg1' + s_, c(3 * q, 8, 12), c(3 * q, k - 2, 7), 'hips')
    m.bone('leg2' + s_, c(3 * q, k - 2, 7), c(3 * q, p, 1.5), 'leg1' + s_)
    m.bone('foot' + s_, c(3 * q, p, 1.5), c(3 * q, p - 3, .3), 'leg2' + s_)

# ---- trunk: deep chest, narrow loin, dark saddle with the sign, light belly
v = Vox().ball((0, -4, 14), (4.4, 5.4, 4.8), 'c', 2.8).bar([(0, 0, 14), (0, 8, 14)], [(7, 3, 7), (7, 3, 7)], 'c').ball((0, 8, 13.6), (3.9, 3.9, 3.9), 'c', 3)
v.swap('w', lambda x, y, z: z <= 11 and abs(x) <= 2 or y <= -8 and z <= 15 and abs(x) <= 2)
v.box((-2, 2), (-1, 5), (17, 18), 'k').cut(lambda x, y, z: z == 18 and (abs(x) == 2 and y in (-1, 5)))
fr = Vox({q: l for q, l in v.c.items() if q[1] <= 1})
bk = Vox({q: l for q, l in v.c.items() if q[1] > 1})
m.part('front', fr, 'chest', chunks=6)
m.part('back', bk, 'hips', chunks=5)
for n in ('front', 'back'):
    m.sign(n, 'top', (0, 2))
    m.ink(n, 'side', ['aaaaaaaaaaaaaaaaaaaaaaaa........', '.......................aa.......', '........................aa......', '.........................aaaaaaa'], at=(0, 15))

# ---- mane: one thick ruff, bright at the tips behind
r = Vox().ball((0, -8, 17), (5.2, 3.4, 5.4), 'c', 3).cut(lambda x, y, z: z < 13 or (x, y, z) in v.c)
r.swap('w', lambda x, y, z: y <= -9 and abs(x) <= 2 and z <= 16).swap('a', lambda x, y, z: y >= -6 and z >= 19 or abs(x) >= 5 and y >= -7)
r.box((-1, 1), (-7, -4), (21, 22), 'a').box((-1, 1), (-5, -2), (19, 20), 'a').box(0, (-3, -1), 21, 'a')
m.part('mane', r, 'neck', chunks=5)

# ---- head
h = Vox().box((-3, 3), (-17, -11), (18, 23), 'c').cut(lambda x, y, z: abs(x) == 3 and (z == 23 or y == -11)).box((-2, 2), (-19, -18), (18, 21), 'c')
h.box((-1, 1), (-22, -20), (18, 20), 'c').box((-2, 2), (-20, -19), (18, 19), 'c').swap('w', lambda x, y, z: z == 18 or y <= -18 and z == 19)
h.box((-1, 1), -23, (19, 20), 'k').box((-3, -3), (-16, -13), (18, 19), 'w').box((3, 3), (-16, -13), (18, 19), 'w')
for q in (1, -1):
    h.box((2 * q, 3 * q), (-13, -12), (24, 26), 'd').box((2 * q, 3 * q), -14, (24, 25), 'a').box(3 * q, (-13, -12), 27, 'd')
    h.box((2 * q, 3 * q), -17, 22, 'k').box(3 * q, (-17, -15), (21, 22), 'k')
    h.c[3 * q, -17, 21] = h.c[3 * q, -16, 21] = 'e'
    h.c[2 * q, -21, 17] = h.c[2 * q, -21, 18] = 'w'
    h.c[2 * q, -19, 17] = 'w'
m.part('head', h, 'head', chunks=4)
m.ink('head', 'side', ['xx', 'xx'], at=(-17, 21), x='#fffbe6')
m.part('jaw', Vox().box((-1, 1), (-21, -16), 16, 'w').box((-1, 1), (-21, -16), 17, 'k').box((-2, 2), (-17, -14), (16, 17), 'c').cut(lambda x, y, z: abs(x) == 1 and y == -21), 'jaw', 1)

# ---- legs: strong above, slim and dark below, white paws
for q, a in ((1, 'L'), (-1, 'R')):
    put = lambda n, x, b, k=1: m.part(n + a, x if q > 0 else x.mirror(), f'{b}.{a}', k)
    k, p = F['.' + a]
    put('fup', Vox().bar([(3, -5, 13), (3, k + .5, 7)], [(3, 5, 2), (3, 3, 2)], 'c'), 'fore1')
    put('flow', Vox().bar([(3, k, 6), (3, p, 2)], (3, 3, 1), 'd'), 'fore2')
    put('paw', Vox().box((2, 4), (p - 3, p + 1), (0, 1), 'w').cut(lambda x, y, z: z == 1 and y < p - 1), 'paw', 0)
    k, p = B_['.' + a]
    put('thigh', Vox().bar([(3, 8, 13), (3, k - 2, 7)], [(3, 6, 3), (3, 4, 2)], 'c'), 'leg1')
    put('hock', Vox().bar([(3, k - 1.5, 6), (3, p, 2)], (3, 3, 1), 'd'), 'leg2')
    put('foot', Vox().box((2, 4), (p - 3, p + 1), (0, 1), 'w').cut(lambda x, y, z: z == 1 and y < p - 1), 'foot', 0)

# ---- tail: a plume that dissolves into loose cubes
t0 = Vox().bar([(0, 11, 15), (0, 13, 18)], [(3, 2, 3), (3, 3, 3)], 'c')
t1 = Vox().bar([(0, 14, 18), (0, 17, 21)], [(5, 3, 4), (5, 4, 5)], 'c')
t2 = Vox().bar([(0, 18, 22), (0, 22, 24)], [(5, 3, 4), (3, 2, 3)], 'c').swap('a', lambda x, y, z: y + z >= 45 + (x % 2))
for i, w in enumerate((t0, t1, t2)):
    m.part(f'tail{i}', w, tail[i], 1)
for i, (x, y, z, l, o) in enumerate(((0, 24, 25, 'a', (0, .1, .1)), (1, 24, 24, 'c', (.1, .3, .1)), (-1, 24, 25, 'a', (-.1, .4, .3)), (0, 25, 25, 'c', (0, .5, .5)))):
    m.loose(f'bit{i}', Vox({(x, y, z): l}), tail[2], o)

# ---- effects: three claw marks of cubes
COL = ('#ffd23a', '#fff0b0', '#ffffff', CYAN)
m.bone('fx_claw', (0, -3.8, 1.2), (0, -3.8, 1.6), 'root')
for i in range(3):
    pts = []
    for k in range(13):
        t = k / 12
        pts.append((round((-.55 + i * .42 + .62 * t) / .03) * .03, -3.8 - .35 * math.sin(math.pi * t), round((1.95 - 1.5 * t) / .03) * .03, .05 + .12 * math.sin(math.pi * min(t * 1.1, 1))))
    m.cubes_fx('fx_claw', pts, colours=COL, seed=i)
m.bone('fx_crumb', (0, -3.8, .4), (0, -3.8, .8), 'root')
m.fx_crumbs('fx_crumb', (0, -3.8, .5), .9, 24, colours=COL)
m.fx_ring('fx_crumb', (0, -3.8, .07), 1.0, 22, .12, colours=COL)
m.bone('fx_guard', (0, .1, .06), (0, .1, .4), 'root')
m.fx_ring('fx_guard', (0, .1, .08), 1.9, 36, .13)

m.stance(m.hovering())
paws = [(k, (a + s_, b + s_, k)) for s_ in ('.L', '.R') for a, b, k in (('fore1', 'fore2', 'paw' + s_), ('leg1', 'leg2', 'foot' + s_))]
for k, ch in paws:
    m.ik(k, ch)
wag = lambda a, n=1, ax='z': [dict(bones=tail, axis=ax, amp=a, cycles=n, lag=.13)]
H = lambda y, z, rx=0, chest=0, neck=0, head=0, jaw=0, rz=0, **k: {'hips': dict(loc=(0, y, z), rot=(rx, 0, rz)), 'chest': (chest, 0, 0), 'neck': (neck, 0, 0), 'head': (head, 0, 0), 'jaw': (jaw, 0, 0),
                                                                    **{n.replace('_', '.'): r for n, r in k.items()}}
m.clip('idle', 76, {38: {**H(0, -.05, 0, 1.5, 3, -3, 7), **{f'bit{i}': dict(loc=(0, .05 * (i % 2), (.05, -.05)[i % 2])) for i in range(4)}}}, wave=wag(5), loop=True)
leap = {}
for k, _ in paws:
    fr = k.startswith('paw')
    leap[k] = {14: (0, 0, 0), 17: (0, -.3 if fr else 0, .3 if fr else 0), 19: .0, 25: .0, 28: 1, 29: (0, -1.75, 0), 40: (0, -1.75, 0), 45: (0, -1.0, .22 if fr else .12), 51: (0, 0, 0)}
m.clip('attack', 62, keys({
    8: H(.18, -.16, 0, 6, 8, -10, 0),
    14: H(.36, -.30, -4, 12, 10, -16, 4),
    20: H(-.6, .55, -22, -10, -14, 12, 24, fore1_L=(-60, 0, 0), fore2_L=(26, 0, 0), fore1_R=(-74, 0, 0), fore2_R=(30, 0, 0), leg1_L=(44, 0, 0), leg1_R=(56, 0, 0), leg2_L=(-10, 0, 0), leg2_R=(-14, 0, 0)),
    25: H(-1.5, .55, 8, 6, 4, -10, 40, fore1_L=(-46, 0, 0), fore2_L=(10, 0, 0), fore1_R=(-30, 0, 0), fore2_R=(4, 0, 0), leg1_L=(30, 0, 0), leg1_R=(44, 0, 0), leg2_L=(-10, 0, 0), leg2_R=(-10, 0, 0)),
    29: H(-1.8, -.20, 10, 8, 16, -20, -4, fore1_L=(0, 0, 0), fore2_L=(0, 0, 0), fore1_R=(0, 0, 0), fore2_R=(0, 0, 0), leg1_L=(0, 0, 0), leg1_R=(0, 0, 0), leg2_L=(0, 0, 0), leg2_R=(0, 0, 0)),
    38: H(-1.78, -.14, 6, 5, 8, -12, 6),
    46: H(-.8, .12, -4, 0, 0, 0, 0), 54: H(0, -.06, 0, 2, 2, -2, 0)}, m.click(24, 36)), ik=leap, wave=wag(10, 1, 'x'),
    fx=[dict(bone='fx_claw', start=23, peak=27, hold=30, end=37), dict(bone='fx_crumb', start=26, peak=31, hold=33, end=41)], hit=26)
body = [n for n in m.chunks if n != 'loose']
m.clip('defend', 60, keys({6: H(.10, -.14, 0, 4, -4, 4), 11: H(0, 0), 40: H(0, 0)},
    m.burst(8, 28, 35, body, out=.5, up=.6, stagger=8, centre=(0, 0, .8), most=.75)), wave=wag(4), fx=[dict(bone='fx_guard', start=6, peak=12, hold=35, end=43)], guard=(9, 37))
m.clip('summon', 62, keys(m.gather(46, body, far=1.4), {0: H(0, 0), 46: H(0, 0), 53: H(.05, -.04, -3, -6, -22, -14, 28), 57: H(.05, -.04, -3, -6, -22, -14, 26)}), wave=wag(5))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=20, yaw=48, pitch=10))
