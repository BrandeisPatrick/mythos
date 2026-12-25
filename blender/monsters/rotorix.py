"""Rotorix, Eye above the Level: a drone of cubes, one eye, four rotors, one gun."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('rotorix', 'Rotorix, Eye above the Level', attribute='WIND', type='Arcade Drone', level=4, atk=1700, defense=1300,
          accent='#58f07c', range='ranged',
          lore='It was drawn to hover over one pit and to miss. The pit is long since filled in. In the quiet it has practised.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', c(0, 0, 9), c(0, 0, 12), 'root')
m.bone('gun', c(0, -2, 4.5), c(0, -8, 4.5), 'hips')
R4 = [(7, -6, '.L', 'f'), (7, 7, '.L', 'b'), (-7, -6, '.R', 'f'), (-7, 7, '.R', 'b')]
for x, y, s_, n in R4:
    m.bone(f'arm{n}{s_}', c(math.copysign(3, x), math.copysign(3, y), 9), c(x, y, 10), 'hips')
    m.bone(f'rotor{n}{s_}', c(x, y, 12), c(x, y, 14), f'arm{n}{s_}')

# ---- body: a block with cut corners, white below, one eye like a screen of eight by eight
v = Vox().ball((0, 0, 9), (4.6, 4.6, 4.4), 'c', 5).swap('w', lambda x, y, z: z in (6, 7)).swap('d', lambda x, y, z: z <= 5)
v.box((-3, 3), -5, (6, 12), 'k')
v.draw('front', ['kkkkkkk',
                 'kkeeekk',
                 'keeeeek',
                 'keekeek',
                 'keeeeek',
                 'kkeeekk',
                 'kkkkkkk'], at=(-3, 12))
v.box((-2, 2), 5, (7, 11), 'k').box((-1, 1), (-1, 1), 14, 'k').box(0, 0, (15, 16), 'w').box(0, 0, 17, 'a')
v.draw('top', ['.aaaaa.', 'a.....a', 'a.....a', 'a.....a', 'a.....a', 'a.....a', '.aaaaa.'], at=(-3, 3))
v.draw('side', ['........', '..kkk...', '..kkk...', '........'], at=(-3, 12))
m.part('body', v, 'hips', chunks=13)
m.ink('body', 'front', ['xxxx....', 'xxxx....', 'xxxx....', 'xxxx....'], at=(-1, 11), x='#f2fff4')
m.sign('body', 'back', (0, 9))
m.ink('body', 'side', ['..aa.aa.aa..', '..aa.aa.aa..', '............', '..aa.aa.aa..', '..aa.aa.aa..'], at=(-1, 10.6))

g = Vox().box((-1, 1), (-4, 1), (3, 4), 'k').box(0, (-9, -5), (3, 4), 'w').box((-1, 1), (-10, -9), (3, 4), 'k').box(0, -10, (3, 4), 'e').box((-1, 1), -4, (3, 4), 'a')
m.part('gun', g, 'gun', chunks=2)
for x in (-2, 2):                                                           # two skids
    m.part(f'skid{"LR"[x < 0]}', Vox().box(x * 1 + (1 if x > 0 else -1), (-1, 3), (2, 4), 'd').cut(lambda a, b, z: z > 2 and b in (0, 1, 2)).box(x + (1 if x > 0 else -1), (-2, 4), 2, 'w'), 'hips', 1)

# ---- arms in steps to the corners, a rotor on each
for x, y, s_, n in R4:
    q, r_ = (1 if x > 0 else -1), (1 if y > 0 else -1)
    a = Vox().bar([(4 * q, 3 * r_, 9), (7 * q, (6 if r_ > 0 else 5) * r_, 10)], (2, 2, 2), 'd').box((x - 1, x + 1), (y - 1, y + 1), (9, 11), 'c').box((x - 1, x + 1), (y - 1, y + 1), 9, 'w').box(x, y, 8, 'a')
    a.cut(lambda i, j, k: (i, j, k) in v.c)
    m.part('arm' + n + s_[1], a, f'arm{n}{s_}', 1)
    b = Vox().box(x, y, (12, 13), 'k').box((x - 4, x + 4), y, 13, 'w').box(x, (y - 4, y + 4), 13, 'w').box(x, y, (13, 14), 'k')
    for d in (-4, 4):
        b.c[x + d, y, 13] = b.c[x, y + d, 13] = 'a'
    m.part('rotor' + n + s_[1], b, f'rotor{n}{s_}', 1)
for i, (x, z, o) in enumerate(((-1, 5, (-.2, -.1, .2)), (1, 5, (.2, -.1, .2)), (-1, 2, (-.2, -.1, -.1)), (1, 2, (.2, -.1, -.1)))):
    m.loose(f'bit{i}', Vox({(x, -10, z): 'acca'[i]}), 'gun', o)

# ---- effects: three green cubes fly one after the other
COL = ('#58f07c', '#c2ffd0', '#ffffff')
for i in range(3):
    m.bone(f'fx_shot{i}', (0, -1.15, .5), (0, -1.15, .8), 'root')
    m.cubes_fx(f'fx_shot{i}', [(0, -1.15, .5, .26), (.0, -.93, .5, .16), (.0, -.78, .5, .10), (.16, -1.0, .6, .07), (-.16, -1.0, .4, .07)], colours=COL, seed=i)
m.bone('fx_hit', (0, -6.4, .9), (0, -6.4, 1.3), 'root')
m.fx_crumbs('fx_hit', (0, -6.4, .9), .9, 30, (.07, .16), colours=COL)
m.fx_ring('fx_hit', (0, -6.4, .9), 1.05, 22, .12, tilt=(90, 0, 0), colours=COL)
m.bone('fx_guard', (0, 0, .95), (0, 0, 1.3), 'root')
m.fx_ring('fx_guard', (0, 0, .95), 1.5, 32, .12, colours=COL)

m.stance(m.hovering())
rot = [f'rotor{n}{s_}' for _, _, s_, n in R4]
def turning(L, turns, **more):                                              # the rotors turn on and on: a key at every eighth of a turn, never more than 90 degrees apart
    n = turns * 4
    return keys({int(round(L * k / n)): {b: (0, 0, (90 * k if i in (0, 3) else -90 * k)) for i, b in enumerate(rot)} for k in range(n + 1)}, **more)
Q = lambda x, y, z, rx=0, ry=0, rz=0, gun=(0, 0, 0): {'hips': dict(loc=(x, y, z), rot=(rx, ry, rz)), 'gun': gun}
m.clip('idle', 80, keys(turning(80, 4), {20: Q(.02, 0, .10), 40: Q(0, 0, .02), 60: Q(-.02, 0, -.07), **{30: {f'bit{i}': dict(loc=(0, 0, (.05, -.05)[i % 2])) for i in range(4)}}}), loop=True)
shot = {}
for i in range(3):
    a = 24 + i * 5
    for f, y in ((a, 0), (a + 2, -.4), (a + 9, -5.0), (a + 10, -5.2)):
        shot.setdefault(f, {})[f'fx_shot{i}'] = dict(loc=(0, y, .1 + .06 * -y))
kick = {f: Q(0, y, z, r, 0, 0, (g_, 0, 0)) for f, y, z, r, g_ in ((10, .12, .12, -7, 4), (19, .20, .16, -10, 6), (24, .26, .10, -3, -2), (27, .10, .12, 4, 2), (29, .20, .10, -2, -2), (32, .06, .12, 4, 2), (34, .16, .10, -2, -2), (38, .0, .10, 5, 2), (50, 0, .02, 0, 0))}
m.clip('attack', 62, keys(turning(62, 6), kick, m.click(20, 40), shot),
    fx=[*(dict(bone=f'fx_shot{i}', start=24 + i * 5, peak=26 + i * 5, hold=33 + i * 5, end=34 + i * 5) for i in range(3)), dict(bone='fx_hit', start=33, peak=39, hold=44, end=52)], hit=34)
body = [n for n in m.chunks if n != 'loose']
m.clip('defend', 60, keys(turning(60, 1), {8: Q(0, .1, .12)}, {38: Q(0, 0, .12), 52: Q(0, 0, -.04)},
    m.burst(8, 28, 35, body, out=.6, up=.35, stagger=8, centre=(0, 0, .5), most=.7)), fx=[dict(bone='fx_guard', start=6, peak=12, hold=35, end=43)], guard=(9, 37))
m.clip('summon', 60, keys(m.gather(44, body, far=1.3), {f: p for f, p in turning(60, 4).items() if f >= 40}, {0: Q(0, 0, -.35), 30: Q(0, 0, -.35), 44: Q(0, 0, -.35), 53: Q(0, 0, .14)}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=5, yaw=32, pitch=14))
