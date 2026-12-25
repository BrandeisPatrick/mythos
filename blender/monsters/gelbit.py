"""Gelbit, Guardian of the Save Point: a slime of cubes that has swallowed the last saved game."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('gelbit', 'Gelbit, Keeper of the Save Point', attribute='WATER', type='Arcade Slime', level=3, atk=1100, defense=1900,
          accent='#ff4f9a', range='melee', reach=3.0,
          lore='It swallowed the last saved game of a world that was about to end, and has guarded it ever since. Whoever cuts it to pieces only makes it load again.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .02), (0, 0, .5), 'root')
m.bone('crown', (0, 0, 1.3), (0, 0, 1.5), 'hips')

v = Vox().ball((0, 0, 3), (7.4, 6.4, 9.6), 'c', 2.7, lambda x, y, z: z >= 0)
v.ball((0, 0, 0), (8.6, 7.6, 1.6), 'd', 2.6, lambda x, y, z: z == 0)
v.swap('d', lambda x, y, z: z <= 1)
for x, y, z in ((-6, -4, 3), (6, -3, 4), (-7, 2, 4), (7, 1, 3), (-7, -1, 2), (7, -2, 2), (4, 6, 3), (-4, 6, 4), (-5, 5, 2), (5, 5, 5)):     # drops that ran down
    v.swap('d', lambda i, j, k: i == x and j == y and k <= z)
# the face lies on one flat front, a picture of squares: slanted eyes in black sockets, a wide mouth with two teeth
v.box((-5, 5), (-6, -4), (2, 10), 'c')
v.draw('front', ['kk.......kk',
                 'kkkk...kkkk',
                 'kkee...eekk',
                 'kkee...eekk',
                 'kkkk...kkkk',
                 '...........',
                 '.kkkkkkkkk.',
                 '.kwkkkkkwk.',
                 '...kkkkk...'], at=(-5, 10))
# the saved game: a lit block behind a black frame, in the back, with the sign of the family
v.box((-3, 3), (4, 6), (3, 9), 'k').draw('back', ['.......', '.aaaaa.', '.aaaaa.', '.aaaaa.', '.aaaaa.', '.aaaaa.', '.......'], at=(3, 9))
m.part('body', v, 'hips', chunks=30)
for x in (-3, 2):
    m.ink('body', 'front', ['xxx.....', 'xxx.....', 'xxx.....'], at=(x, 8), x='#fff4fa')
m.ink('body', 'back', [''.join(ch * 2 for ch in r).replace('a', 'w') for r in SIGN for _ in (0, 1)], at=(1.5, 7.5), lift=.006)

top = max(z for x, y, z in v.c)
crown = Vox().slab('front', ['a.a.a', 'aaaaa'], (-2, top + 2), (-2, 2)).cut(lambda x, y, z: abs(x) < 2 and abs(y) < 2 or z == top + 2 and y in (-1, 1))
crown.box(0, -2, (top + 2, top + 3), 'w')
m.part('crown', crown, 'crown', chunks=3)
for i, (x, y, z, o) in enumerate(((-8, 0, 5, (-.3, 0, .3)), (8, -1, 6, (.3, 0, .3)), (8, 1, 3, (.5, .2, .1)), (-8, 2, 4, (-.5, .2, 0)))):
    m.loose(f'bit{i}', Vox({(x, y, z): 'cadc'[i]}), 'hips', o)

m.bone('fx_ring', (0, -2.5, .06), (0, -2.5, .4), 'root')
m.bone('fx_crumb', (0, -2.6, .1), (0, -2.6, .5), 'root')
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_ring', (0, -2.5, .08), 1.25, 28, .16)
m.fx_ring('fx_ring', (0, -2.5, .07), .95, 22, .09, colours=('#ff4f9a', '#ffd0e4'))
rs = np.random.RandomState(3)
m.cubes_fx('fx_crumb', [(math.cos(a) * r, -2.6 + math.sin(a) * r, h, q) for a, r, h, q in zip(rs.uniform(0, 6.28, 26), rs.uniform(.5, 1.2, 26), rs.uniform(.1, .9, 26), rs.uniform(.06, .13, 26))],
           colours=(CYAN, '#9af1ff', '#ff4f9a'))
m.fx_ring('fx_guard', (0, 0, .07), 1.3, 30, .13)

m.stance(m.hovering())
sq = lambda x, z: (x, z, x)                                             # the bone points up: its y is the height
wob = {'crown': dict(loc=(0, 0, -.02))}
m.clip('idle', 72, {18: {'hips': dict(scale=sq(1.035, .95)), 'crown': dict(loc=(0, 0, -.03), rot=(3, 0, 0))},
                    54: {'hips': dict(scale=sq(.975, 1.045)), 'crown': dict(loc=(0, 0, .03), rot=(-2, 0, 0))},
                    **{36: {f'bit{i}': dict(loc=(0, 0, (.08, -.08, .07, -.06)[i])) for i in range(4)}}}, loop=True)
J = lambda y, z, rx=0, s=(1, 1, 1): dict(loc=(0, y, z), rot=(rx, 0, 0), scale=s)
m.clip('attack', 62, keys({
    10: {'hips': J(.12, 0, -4, sq(1.16, .70)), 'crown': dict(loc=(0, 0, -.05))},
    14: {'hips': J(.05, .15, -10, sq(.88, 1.24)), 'crown': dict(loc=(0, 0, .02))},
    20: {'hips': J(-1.4, 1.5, 6, sq(.95, 1.1)), 'crown': dict(loc=(0, 0, .16), rot=(-10, 0, 0))},
    23: {'hips': J(-2.1, 1.35, 16, sq(1, 1)), 'crown': dict(loc=(0, 0, .22), rot=(-10, 0, 0))},
    27: {'hips': J(-2.5, 0, 0, sq(1.32, .52)), 'crown': dict(loc=(0, 0, .1))},
    31: {'hips': J(-2.5, 0, 0, sq(1.24, .62)), 'crown': dict(loc=(0, 0, -.06))},
    36: {'hips': J(-2.45, 0, 0, sq(.94, 1.1)), 'crown': dict(loc=(0, 0, .05))},
    40: {'hips': J(-2.4, 0, 0, sq(1.1, .82))},
    47: {'hips': J(-1.1, .7, -6, sq(.94, 1.08))},
    54: {'hips': J(0, 0, 0, sq(1.12, .84)), 'crown': dict(loc=(0, 0, .04))},
    58: {'hips': J(0, 0, 0, sq(.97, 1.04))}}, m.click(26, 40)),
    fx=[dict(bone='fx_ring', start=26, peak=32, hold=34, end=42), dict(bone='fx_crumb', start=26, peak=31, hold=33, end=42)], hit=27)
m.clip('defend', 62, keys({
    6: {'hips': J(.05, 0, -3, sq(1.1, .84))}, 12: {'hips': J(0, 0, 0, sq(1, 1))}, 46: {'hips': J(0, 0, 0)},
    54: {'hips': J(0, 0, 0, sq(1.08, .9))}, 58: {'hips': J(0, 0, 0, sq(.98, 1.03))}},
    m.burst(7, 28, 36, ('body',), out=.62, up=.7, stagger=9), m.burst(7, 28, 44, ('crown',), out=1.0, up=0, lift=.8, stagger=5)),
    fx=[dict(bone='fx_guard', start=6, peak=13, hold=36, end=44)], guard=(9, 38))
m.clip('summon', 60, keys(m.gather(46, ('body',), far=1.25), m.gather(53, ('crown',), far=1.1, first=40, seed=5),
    {48: {'hips': J(0, 0, 0)}, 51: {'hips': J(0, 0, 0, sq(1.1, .86))}, 55: {'hips': J(0, 0, 0, sq(.96, 1.06))}, 60: {'hips': J(0, 0, 0)}}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=16, zoom=1.02))
