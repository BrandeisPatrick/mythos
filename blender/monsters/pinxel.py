"""Pinxel, Low-Tide Raider: a crab of cubes with one claw as large as itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('pinxel', 'Pinxel, Low-Tide Raider', attribute='EARTH', type='Arcade Crab', level=4, atk=1800, defense=1200,
          accent='#ff9a1f', range='melee', reach=3.1,
          lore='On every map the shore was only drawn as a border. It has walked along that line since the first day, and whoever touches the line meets the claw.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', c(0, 1, 5), c(0, 1, 8), 'root')
m.bone('eye.L', c(3, -3, 9), c(3, -3, 13), 'hips')
m.bone('eye.R', c(-3, -3, 9), c(-3, -3, 13), 'hips')
m.bone('arm.L', c(6, -3, 6), c(10, -6, 8), 'hips')
m.bone('claw.L', c(11, -7, 8), c(11, -12, 9), 'arm.L')
m.bone('pinch.L', c(11, -9, 11), c(11, -15, 13), 'claw.L')
m.bone('arm.R', c(-6, -3, 5), c(-9, -6, 5), 'hips')
m.bone('claw.R', c(-9, -7, 5), c(-9, -11, 5), 'arm.R')
LEG = ((-1, -2), (2, 2), (5, 6))                                            # where each leg leaves the shell and where it stands
for q, side in ((1, '.L'), (-1, '.R')):
    for i, (y, f) in enumerate(LEG):
        m.bone(f'leg{i}a{side}', c(6 * q, y, 5), c(9.5 * q, f, 7.5), 'hips')
        m.bone(f'leg{i}b{side}', c(9.5 * q, f, 7.5), c(12 * q, f, 1.5), f'leg{i}a{side}')
        m.bone(f'leg{i}c{side}', c(12 * q, f, 1.5), c(12.6 * q, f, 0), f'leg{i}b{side}')

# ---- shell: one flat dome with a bright rim, white below, a dark field with the sign on top
v = Vox().ball((0, 1, 5.5), (7.6, 5.7, 3.6), 'c', 2.8).ball((0, 1, 4.2), (6.4, 4.7, 2.2), 'w', 2.8)
v.swap('w', lambda x, y, z: z <= 4).swap('a', lambda x, y, z: z == 5 and (abs(x) == 7 or y in (-4, 6)))
v.box((-5, 5), -5, (4, 7), 'c').box((-3, 3), -5, 4, 'w')
v.draw('front', ['...........', '.kkkkkkkkk.', '.kwkkwkkwk.', '...........'], at=(-5, 7))
v.draw('top', ['kkkkkk.'[:5]] * 5, at=(-2, 4)).draw('top', ['aa...aa', 'a.....a'], at=(-3, 6))
m.part('shell', v, 'hips', chunks=12)
m.sign('shell', 'top', (0, 2))
for q, a in ((1, 'L'), (-1, 'R')):
    e = Vox().box((2 * q, 3 * q), -3, (9, 10), 'd').box((2 * q, 4 * q), (-4, -2), (11, 13), 'k').box((2 * q, 4 * q), (-3, -2), 14, 'c')
    e.draw('front', ['kke', 'kee', 'kee'] if q > 0 else ['ekk', 'eek', 'eek'], at=(2 if q > 0 else -4, 13))
    m.part('eye' + a, e, 'eye.' + a, 1)
    m.ink('eye' + a, 'front', ['xx', 'xx'], at=(3 if q > 0 else -3, 12), x='#fff2dc')

# ---- the great claw on its left, a small one on its right
arm = Vox().bar([(7, -3, 6), (10, -6, 8)], (3, 3, 3), 'd')
m.part('armL', arm, 'arm.L', 1)
palm = Vox().slab('side', ['.............',
                           '........ccc..',
                           '......cccccc.',
                           '....ccccccccc',
                           'ww..wcccccccc',
                           'aww.ccccccccc',
                           'aacccccccccc.',
                           '.ccccccccccc.',
                           '..cccccccc...'], (-18, 13), (9, 13))
palm.cut(lambda x, y, z: x in (9, 13) and (z in (5, 12) or y == -6 or y <= -17)).swap('d', lambda x, y, z: z == 5)
palm.box(14, (-12, -9), (7, 10), 'a')
m.part('palm', palm, 'claw.L', chunks=4)
m.ink('palm', 'left', ['..wwwwwwww..', '.w........w.', 'w..........w'], at=(-11.5, 11.5))
top_ = Vox().slab('side', ['..aaaaa.....',
                           'aaacccccc...',
                           'aaccccccccc.',
                           'aw..wccccccc',
                           'w.....cccccc',
                           '........cccc'], (-18, 17), (10, 12))
top_.cut(lambda x, y, z: (x, y, z) in palm.c)
m.part('pinch', top_, 'pinch.L', chunks=2)
small = Vox().slab('side', ['..ccc..', 'accccc.', 'a.wcccc', 'a..cccc', 'accccc.'], (-14, 7), (-10, -8)).cut(lambda x, y, z: x in (-10, -8) and z in (3, 7))
m.part('armR', Vox().bar([(-7, -3, 5), (-9, -7, 5)], (2, 3, 2), 'd').cut(lambda x, y, z: (x, y, z) in small.c), 'arm.R', 1)
m.part('clawR', small, 'claw.R', 1)

# ---- six legs in steps
for q, a in ((1, 'L'), (-1, 'R')):
    for i, (y, f) in enumerate(LEG):
        up = Vox().bar([(7, y, 5), (9, f, 7)], (2, 2, 2), 'c')
        low = Vox().bar([(10, f, 7), (11, f, 3)], (2, 2, 1), 'c').swap('d', lambda x, y, z: z <= 4)
        tip = Vox().bar([(12, f, 2), (12, f, 0)], (1, 2, 1), 'k')
        for name, w, b, n in ((f'leg{i}a', up, 'a', 1), (f'leg{i}b', low, 'b', 1), (f'leg{i}c', tip, 'c', 0)):
            m.part(name + a, w if q > 0 else w.mirror(), f'leg{i}{b}.{a}', n)
for i, (x, y, z, l, o) in enumerate(((11, -19, 16, 'a', (0, -.2, 0)), (11, -19, 15, 'a', (0, -.4, -.1)), (10, -19, 7, 'a', (0, -.2, 0)), (12, -19, 7, 'w', (.1, -.3, -.1)))):
    m.loose(f'bit{i}', Vox({(x, y, z): l}), 'pinch.L' if z > 10 else 'claw.L', o)

m.bone('fx_ring', (.5, -3.0, .06), (.5, -3.0, .4), 'root')
m.bone('fx_crumb', (.5, -3.0, .2), (.5, -3.0, .6), 'root')
m.bone('fx_guard', (0, .1, .06), (0, .1, .4), 'root')
COL = ('#ff9a1f', '#ffd28a', CYAN, '#ffffff')
m.fx_ring('fx_ring', (.5, -3.0, .08), 1.1, 24, .14, colours=COL)
m.fx_crumbs('fx_crumb', (.5, -3.0, .35), .9, 24, colours=COL)
m.fx_ring('fx_guard', (0, .1, .08), 1.7, 34, .13)

m.stance(m.hovering())
legs = [(f'leg{i}a{s}', f'leg{i}b{s}', f'leg{i}c{s}') for i in range(3) for s in ('.L', '.R')]
for a, b, k in legs:
    m.ik(k, (a, b, k))
H = lambda x, y, z, rx=0, ry=0, rz=0, **k: {'hips': dict(loc=(x, y, z), rot=(rx, ry, rz)), **{n.replace('_', '.'): r for n, r in k.items()}}
m.clip('idle', 72, {18: {**H(0, 0, -.05), 'eye.L': (0, 0, 10), 'eye.R': (0, 0, 10), 'pinch.L': (-9, 0, 0)}, 36: {'eye.L': (0, 0, 0), 'eye.R': (0, 0, 0), 'pinch.L': (0, 0, 0)},
                    54: {**H(0, 0, .03), 'eye.L': (0, 0, -8), 'eye.R': (0, 0, -8), 'pinch.L': (-6, 0, 0), 'claw.R': (6, 0, 0)}}, loop=True)
step = lambda y, a, b: {a: (0, 0, 0), (a + b) // 2: (0, y / 2, .16), b: (0, y, 0)}
walk = {k[2]: {**step(-1.25, 14 + i % 3, 21 + i % 3), **{41: (0, -1.25, 0)}, **{45 + i % 3: (0, -.6, .14), 51 + i % 3: (0, 0, 0)}} for i, k in enumerate(legs)}
m.clip('attack', 60, keys({
    9: H(0, .15, -.10, -4, 0, -8, arm_L=(-20, 0, 0), claw_L=(-16, 0, 0), pinch_L=(-14, 0, 0), arm_R=(10, 0, 0)),
    16: H(0, .22, .02, -12, 0, -12, arm_L=(-46, 0, 6), claw_L=(-44, 0, 0), pinch_L=(-34, 0, 0), arm_R=(16, 0, 0), eye_L=(12, 0, 0), eye_R=(12, 0, 0)),
    20: H(0, -.6, .22, -8, 0, -4, arm_L=(-50, 0, 4), claw_L=(-46, 0, 0), pinch_L=(-36, 0, 0)),
    24: H(0, -1.25, -.12, 10, 0, -24, arm_L=(16, 0, -4), claw_L=(20, 0, 0), pinch_L=(-20, 0, 0), eye_L=(-14, 0, 0), eye_R=(-14, 0, 0)),
    27: H(0, -1.28, -.16, 11, 0, -26, arm_L=(18, 0, -4), claw_L=(22, 0, 0), pinch_L=(12, 0, 0)),
    36: H(0, -1.27, -.14, 10, 0, -25, arm_L=(17, 0, -4), claw_L=(21, 0, 0), pinch_L=(10, 0, 0), arm_R=(0, 0, 0)),
    48: H(0, -.3, .03, 0, 0, 0, arm_L=(-8, 0, 0), claw_L=(-4, 0, 0), pinch_L=(-8, 0, 0), eye_L=(0, 0, 0), eye_R=(0, 0, 0))}, m.click(23, 38)), ik=walk,
    fx=[dict(bone='fx_ring', start=23, peak=29, hold=32, end=40), dict(bone='fx_crumb', start=23, peak=28, hold=31, end=40)], hit=24)
body = [n for n in m.chunks if n != 'loose']
G = H(0, 0, -.10, arm_L=(0, 0, -14), claw_L=(0, 0, -10), pinch_L=(8, 0, 0), arm_R=(0, 0, 14))
m.clip('defend', 60, keys({6: G, 11: H(0, 0, 0, arm_L=(0, 0, 0), claw_L=(0, 0, 0), pinch_L=(0, 0, 0), arm_R=(0, 0, 0)), 40: H(0, 0, 0)},
    m.burst(8, 28, 35, body, out=.55, up=.85, stagger=8, centre=(0, .1, .3), most=.75)), fx=[dict(bone='fx_guard', start=6, peak=12, hold=35, end=43)], guard=(9, 37))
m.clip('summon', 60, keys(m.gather(46, body, far=1.3), {0: H(0, 0, 0), 47: H(0, 0, 0, arm_L=(0, 0, 0), claw_L=(0, 0, 0), pinch_L=(0, 0, 0)),
    52: H(0, 0, .04, -5, 0, 0, arm_L=(-24, 0, 0), claw_L=(-22, 0, 0), pinch_L=(-30, 0, 0)), 56: H(0, 0, -.04, arm_L=(-20, 0, 0), claw_L=(-18, 0, 0), pinch_L=(8, 0, 0))}))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=14, yaw=30, pitch=16))
