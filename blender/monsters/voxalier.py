"""Voxalier, Knight of the Last Continue: a knight of cubes whose blade is one cube longer at the moment it strikes."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('voxalier', 'Voxalier, Knight of the Last Continue', attribute='LIGHT', type='Arcade Knight', level=6, atk=2500, defense=1900,
          accent='#ff3b52', range='melee', reach=3.9,
          lore='He has fallen at the same gate three hundred times and stood up from his own pieces every time. The gate has begun to tire of him.')
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, 1.0), (0, 0, 1.2), 'root')
m.bone('chest', (0, 0, 1.2), (0, 0, 1.7), 'hips')
m.bone('head', (0, 0, 1.8), (0, 0, 2.2), 'chest')
m.bone('arm1.L', (.72, 0, 1.62), (.72, 0, 1.08), 'chest')
m.bone('arm2.L', (.72, 0, 1.08), (.72, 0, .62), 'arm1.L')
m.bone('hand.L', (.72, 0, .66), (.72, 0, .48), 'arm2.L')
m.bone('leg1.L', (.24, 0, 1.0), (.24, -.02, .60), 'hips')
m.bone('leg2.L', (.24, -.02, .60), (.24, 0, .22), 'leg1.L')
m.bone('foot.L', (.24, 0, .22), (.24, -.3, .06), 'leg2.L')
m.mirror_bones()
m.bone('blade', (-.72, 0, .6), (-.72, -.5, .6), 'hand.R')
cape = m.chain('cape', [(0, .36, 1.74), (0, .38, 1.32), (0, .40, .84), (0, .42, .30)], 'chest')

# ---- body
torso = Vox().box((-3, 3), (-2, 2), (11, 14), 'c').box((-4, 4), (-1, 1), (12, 14), 'c').box((-2, 2), (-1, 1), 10, 'k')
torso.box((-2, 2), -3, (12, 14), 'c').box((-2, 2), (-1, 1), 15, 'k')
torso.draw('front', ['wcccw',
                     'cwcwc',
                     'ccwcc'], at=(-2, 14))
torso.draw('back', ['ccccc'], at=(2, 14))
m.part('torso', torso, 'chest', chunks=10)
m.ink('torso', 'front', ['..dddd..', '..dddd..', '..dddd..'], at=(-.5, 11))
hips = Vox().box((-3, 3), (-1, 1), 9, 'w').box((-3, 3), (-1, 1), 8, 'c').box((-1, 1), -2, (7, 9), 'w').box((-1, 1), -2, 6, 'a').box((-3, 3), 2, (7, 9), 'c')
hips.box(0, -2, 9, 'a')
m.part('hips', hips, 'hips', chunks=5)
head = Vox().box((-2, 2), (-3, 2), (16, 20), 'c').box((-1, 1), (-2, 1), 21, 'c').box((-1, 1), -4, (16, 18), 'w')
head.cut(lambda x, y, z: abs(x) == 2 and y in (-3, 2) and z in (16, 20))
head.draw('front', ['ccwcc', 'cwwwc', 'kkkkk', 'cwwwc', 'ckwkc'], at=(-2, 20))
head.draw('side', ['.cccc.', '.wwww.', 'kkkcc.', 'wcccc.', '.cccc.'], at=(-3, 20))
for x in (-1, 1):
    head.c[x, -3, 18] = 'e'
for q in [q for q in head.c if q[1] == -4]:
    del head.c[q]
head.box((-1, 1), -4, (16, 17), 'w').box(0, -4, (18, 20), 'w').box(0, -5, 16, 'w')      # the muzzle of the visor and its ridge
m.part('head', head, 'head', chunks=8)
m.ink('head', 'front', ['xx..'], at=(-1, 18), x='#ffe3e6')
m.ink('head', 'front', ['xx..'], at=(1, 18), x='#ffe3e6')
m.ink('head', 'front', ['k.k.....k.k.', 'k.k.....k.k.', 'k.k.....k.k.', 'k.k.....k.k.'], at=(-1, 17), lift=-.006)
crest = Vox().slab('side', ['..aaaaaa...',
                            '.aaaaaaaaa.',
                            '.aa..aaaaaa',
                            '.......aaaa',
                            '........aaa',
                            '.........aa'], (-4, 23), (0, 0))
crest.cut(lambda x, y, z: (x, y, z) in head.c or (x, y, z) in ((0, -3, 21), (0, -2, 21)))
m.part('crest', crest, 'head', chunks=6)

# ---- limbs: the left ones, then their mirror images
for q, side in ((1, '.L'), (-1, '.R')):
    put = lambda name, v, bone, n: m.part(name + side[1], v if q > 0 else v.mirror(), bone + side, n)
    pad = Vox().box((4, 8), (-2, 2), (13, 15), 'c').box((5, 7), (-1, 1), 16, 'c').cut(lambda x, y, z: x == 8 and (abs(y) == 2 or z == 15))
    pad.swap('w', lambda x, y, z: z == 13).cut(lambda x, y, z: x == 4 and abs(y) < 3 and z < 15)
    put('pad', pad, 'arm1', 4)
    put('up', Vox().box((5, 7), (-1, 1), (9, 12), 'k'), 'arm1', 2)
    fore = Vox().box((5, 7), (-1, 1), (6, 8), 'c').box((5, 7), (-1, 1), 8, 'w')
    put('fore', fore, 'arm2', 2)
    put('hand', Vox().box((5, 7), (-1, 1), (4, 5), 'k').box(7 if q < 0 else 5, (-1, 1), 5, 'k'), 'hand', 1)
    m.joint('arm2' + side, (q * .72, 0, 1.08), size=2.4)
    put('thigh', Vox().box((1, 3), (-1, 1), (5, 7), 'k').box((1, 3), -2, (6, 7), 'c').box(4, (-1, 1), (6, 8), 'c'), 'leg1', 2)
    shin = Vox().box((1, 3), (-1, 1), (2, 4), 'c').box((1, 3), -2, (4, 5), 'w')
    put('shin', shin, 'leg2', 2)
    m.joint('leg2' + side, (q * .24, 0, .60), size=2.3)
    put('foot', Vox().box((1, 3), (-3, 1), 0, 'c').box((1, 3), (-2, 1), 1, 'c').box((1, 3), -3, 0, 'w'), 'foot', 1)
    m.ink('pad' + side[1], 'side', ['aaaaaaaa'], at=(-.5, 14))
m.sign('padL', 'left', (0, 14.5))

# ---- shield (drawn upright, hung on the hanging forearm), sword, cape
S1 = ['wwwwwwwww',
      'wcccwcccw',
      'wcccwcccw',
      'wcccwcccw',
      'wcckkkccw',
      'wwwkkkwww',
      'wcckkkccw',
      'wcccwcccw',
      'wcccwcccw',
      '.wccwccw.',
      '..wcwcw..',
      '...www...']
sh = Vox().slab('left', turned(S1), (-7, 11), (8, 8)).slab('left', turned(['ccc'] * 3), (-3, 8), (9, 9))
m.part('shield', sh, 'arm2.L', chunks=9)
m.ink('shield', 'left', turned([r.replace('a', 'a') for r in SIGN]), at=(-2.5, 7.5), a='#ff3b52')
bl = Vox().slab('side', ['.www........',
                         'wwooooooooww',
                         'wwwooooooooo',
                         '..wwwwwwwwww'][1:], (-15, 5), (-6, -6))
bl = Vox().box(-6, (-14, -4), 4, 'o').box(-6, (-13, -4), 5, 'w').box(-6, (-14, -4), 3, 'w').box(-6, -3, (1, 7), 'a').box((-7, -5), -3, 4, 'a')
bl.box(-6, (2, 3), 4, 'k').box(-6, 4, 4, 'a').box(-6, -2, 4, 'k')
m.part('sword', bl, 'blade', chunks=6)
for i, (y, z, o) in enumerate(((-15, 4, (0, -.20, .0)), (-16, 4, (0, -.46, .05)), (-15, 3, (.0, -.26, -.24)), (-14, 5, (0, -.10, .24)))):
    m.loose(f'tip{i}', Vox({(-6, y, z): 'owaw'[i]}), 'blade', o)
C1 = ['aaaaaaaaa', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'ddddddddd', 'aaaaaaaaa', 'a.aa.aa.a']
for i, (r0, r1) in enumerate(((0, 3), (3, 7), (7, 12))):
    m.part(f'cape{i}', Vox().slab('back', C1[r0:r1], (4, 14 - r0), (3, 3)), cape[i], chunks=4)
big = [''.join(ch * 2 for ch in r) for r in SIGN for _ in (0, 1)]
for i in range(3):
    m.ink(f'cape{i}', 'back', [r.replace('a', 'c') for r in big], at=(1.5, 11.5))
    m.ink(f'cape{i}', 'back', ['w' * 2 + '.' * 32 + 'w' * 2] * 44, at=(4, 13))

# ---- effects
m.bone('fx_cut', (-.2, -1.55, 1.3), (-.2, -1.55, 1.7), 'root')
m.bone('fx_hit', (-.1, -3.3, .25), (-.1, -3.3, .6), 'root')
m.bone('fx_ward', (0, -.95, 1.2), (0, -.95, 1.6), 'root')
m.fx_arc('fx_cut', (-.2, -1.55, 1.3), 1.95, 118, -32, 30, .17)
m.fx_crumbs('fx_hit', (-.1, -3.3, .3), .75, 26, colours=(CYAN, '#ffffff', '#ff3b52'))
m.fx_ring('fx_hit', (-.1, -3.3, .07), .9, 20, .12)
m.fx_ring('fx_ward', (0, 0, .07), 1.5, 32, .13)

READY = {'hips': dict(loc=(0, .02, -.09), rot=(4, 0, -14)), 'chest': (5, 0, -10), 'head': (-6, 0, 22),
         'arm1.L': (-26, -16, 0), 'arm1.R': (6, 26, 0), 'arm2.R': (-58, 0, 0), 'blade': (6, 0, 14),
         'cape1': (8, 0, 0), 'cape2': (6, 0, 0), 'cape3': (6, 0, 0), **m.hovering()}
m.turn_to(READY, 'arm2.L', (-90, 0, 0), (0, 0, -82), (-4, 0, 0))
m.plant(READY, '.L', (.34, -.34), 6)
m.plant(READY, '.R', (-.40, .30), -28)
m.stance(READY)
for q in ('.L', '.R'):
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))
sway = lambda amp, cyc=1: [dict(bones=cape, axis='x', amp=amp, cycles=cyc, lag=.12)]
m.clip('idle', 80, {40: {'hips': dict(loc=(0, 0, -.03)), 'chest': (3, 0, 2), 'head': (-2, 0, -3), 'arm1.L': (-3, 0, 0), 'arm1.R': (3, 0, 0), 'arm2.R': (-4, 0, 0),
                         'tip0': dict(loc=(0, .05, 0)), 'tip1': dict(loc=(0, -.05, .04), rot=(60, 0, 0)), 'tip2': dict(loc=(0, .04, -.05)), 'tip3': dict(loc=(0, -.04, .05), rot=(-45, 0, 0))}},
       wave=sway(3), loop=True)
B = lambda *hips, chest=(0, 0, 0), head=(0, 0, 0), a=(0, 0, 0), b=(0, 0, 0), c=(0, 0, 0), l=(0, 0, 0), l2=(0, 0, 0): {
    'hips': dict(loc=hips[:3], rot=hips[3:]), 'chest': chest, 'head': head, 'arm1.R': a, 'arm2.R': b, 'blade': c, 'arm1.L': l, 'arm2.L': l2}
m.clip('attack', 66, keys({
    8: B(0, .10, -.05, -2, 0, -8, chest=(-6, 0, -10), head=(4, 0, 12), a=(-60, 0, 0), b=(-20, 0, 0), l=(8, 0, 8)),
    17: B(0, .22, -.10, -8, 0, -14, chest=(-14, 0, -16), head=(10, 0, 22), a=(-150, -10, 0), b=(-44, 0, 0), c=(-10, 0, -10), l=(16, 0, 14)),
    20: B(0, -.15, 0, 2, 0, -6, chest=(-10, 0, -8), head=(6, 0, 12), a=(-158, -10, 0), b=(-40, 0, 0), c=(-10, 0, -10), l=(20, 0, 10)),
    24: B(0, -1.0, -.18, 14, 0, 22, chest=(18, 0, 14), head=(-12, 0, -22), a=(-66, -16, 0), b=(38, 0, 0), c=(18, 0, -14), l=(44, -20, 20), l2=(10, 0, 20)),
    27: B(0, -1.12, -.26, 18, 0, 26, chest=(20, 0, 18), head=(-18, 0, -26), a=(-50, -16, 0), b=(42, 0, 0), c=(20, 0, -14), l=(52, -24, 24), l2=(14, 0, 24)),
    36: B(0, -1.12, -.25, 17, 0, 25, chest=(19, 0, 17), head=(-17, 0, -25), a=(-51, -16, 0), b=(41, 0, 0), c=(19, 0, -14), l=(50, -24, 24), l2=(14, 0, 24)),
    50: B(0, -.45, -.04, 4, 0, 6, chest=(4, 0, 4), head=(-4, 0, -4), a=(-20, 0, 0), b=(4, 0, 0), l=(10, 0, 4)),
}, m.click(23, 38)), ik={'foot.L': {17: (0, 0, 0), 20: (0, -.45, .16), 24: (0, -1.0, 0), 38: (0, -1.0, 0), 46: (0, -.5, .12), 54: (0, 0, 0)},
                         'foot.R': {20: (0, 0, 0), 26: (0, -.25, .03), 40: (0, -.25, 0), 48: (0, 0, .06), 54: (0, 0, 0)}},
    wave=sway(12), fx=[dict(bone='fx_cut', start=22, peak=25, hold=27, end=33), dict(bone='fx_hit', start=24, peak=29, hold=32, end=41)], hit=25)
UP = B(0, .10, -.12, -4, 0, 6, chest=(4, 0, 6), head=(6, 0, -10), l=(-22, 0, 4), l2=(-12, 0, -12), a=(10, 0, 0))
body = ('torso', 'hips', 'head', 'crest', 'padL', 'padR', 'upL', 'upR', 'foreL', 'foreR', 'thighL', 'thighR', 'cape0', 'cape1', 'cape2', 'sword')
m.clip('defend', 66, keys({6: UP, 14: UP, 40: UP},
    m.burst(9, 30, 38, body, out=.75, up=.45, stagger=8, centre=(0, 0, .9), most=.62), m.burst(9, 30, 40, ('shield',), out=.5, up=.5, centre=(1.0, -.1, .8), most=.4),
    m.burst(9, 30, 36, ('shinL', 'shinR'), out=.4, up=0, centre=(0, 0, .3))),
    wave=sway(5), fx=[dict(bone='fx_ward', start=7, peak=13, hold=38, end=46)], guard=(10, 40))
m.clip('summon', 66, keys(m.gather(54, body + ('shield', 'shinL', 'shinR'), far=1.35, fly=9),
    {0: B(0, 0, 0, 0, 0, 0), 54: B(0, 0, -.02, 0, 0, 0, a=(-20, 0, 0)), 59: B(0, .02, -.06, 0, 0, 0, chest=(5, 0, 0), a=(-52, 0, 0), b=(-16, 0, 0))}))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=22, yaw=35, pitch=10, zoom=1.12))
