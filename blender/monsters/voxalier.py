"""Voxalier, Knight of the Last Continue: a knight of cubes whose blade is one cube longer at the moment it strikes."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('voxalier', 'Voxalier, Knight of the Last Continue', attribute='LIGHT', type='Arcade Knight', level=6, atk=2500, defense=1900,
          accent='#ff3b52', range='melee', reach=3.9,
          lore='He has fallen at the same gate three hundred times and stood up from his own pieces every time. The gate has begun to tire of him.')
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', c(0, 0, 8.5), c(0, 0, 10.5), 'root')
m.bone('chest', c(0, 0, 11), c(0, 0, 16), 'hips')
m.bone('head', c(0, 0, 17.5), c(0, 0, 22), 'chest')
m.bone('arm1.L', c(7, 0, 15), c(7, 0, 11), 'chest')
m.bone('arm2.L', c(7, 0, 11), c(7, -5, 11), 'arm1.L')
m.bone('arm1.R', c(-7, 0, 15), c(-7, 0, 11), 'chest')
m.bone('arm2.R', c(-7, 0, 11), c(-7, -6, 11), 'arm1.R')
m.bone('blade', c(-7, -6, 11), c(-7, -6, 14), 'arm2.R')
for q, f, k in (('.L', -3, -2), ('.R', 3, 0)):                              # a stride: left foot in front, right foot behind
    x = 2 if q == '.L' else -2
    m.bone('leg1' + q, c(x, 0, 9), c(x, k, 5.5), 'hips')
    m.bone('leg2' + q, c(x, k, 5.5), c(x, f, 1.5), 'leg1' + q)
    m.bone('foot' + q, c(x, f, 1.5), c(x, f - 3, .2), 'leg2' + q)
cape = m.chain('cape', [c(0, 3, 17), c(0, 3, 12.5), c(0, 3, 7.5), c(0, 6, 2)], 'chest')

# ---- trunk: a barrel chest under one shell, black belly, white belt with a red buckle
torso = Vox().box((-4, 4), (-2, 2), (13, 17), 'c').box((-3, 3), -3, (13, 16), 'c').box((-2, 2), (-1, 1), (11, 12), 'k').box((-2, 2), (-1, 1), 18, 'k')
torso.draw('front', ['w.....w', 'ww...ww', '.wwwww.', '..www..'], at=(-3, 17), deep=1)
m.part('torso', torso, 'chest', chunks=5)
hips = Vox().box((-3, 3), (-2, 2), (9, 10), 'c').box((-3, 3), (-2, 2), 10, 'w').box((-1, 1), -3, (6, 10), 'w').box((-1, 1), 3, (7, 10), 'c')
hips.box(0, -3, (9, 10), 'a').box((-1, 1), -3, 6, 'a')
m.part('hips', hips, 'hips', chunks=3)

# ---- head: closed helmet, black visor with two lights, white ridge and muzzle, a crest that falls to the neck
head = Vox().box((-2, 2), (-3, 3), (19, 23), 'c').box((-1, 1), (-2, 2), 24, 'c').cut(lambda x, y, z: abs(x) == 2 and y in (-3, 3) and z in (19, 23))
head.draw('front', ['cc.cc', 'wwwww', 'kkkkk', 'wwwww', 'wwwww'], at=(-2, 23)).draw('side', ['.......', '.wwww..', 'kkkk...', 'w......', 'w......'], at=(-3, 23))
head.c[-1, -3, 21] = head.c[1, -3, 21] = 'e'
head.box((-1, 1), -4, (19, 20), 'w').box(0, -4, (21, 24), 'w').box(0, -5, 19, 'w')
m.part('head', head, 'head', chunks=4)
for x in (-1, 1):
    m.ink('head', 'front', ['xx..', 'xx..'], at=(x, 21), x='#ffe9eb')
m.ink('head', 'front', ['.k..............k...', '.k..............k...', '.k..............k...', '.k..............k...', '.k..............k...'], at=(-2, 20.25), lift=-.006)
crest = Vox().slab('side', ['..aaaaaa....',
                            '.aaaaaaaaa..',
                            'aaaa..aaaaa.',
                            '........aaaa',
                            '.........aaa',
                            '.........aaa',
                            '..........aa'], (-4, 27), (0, 0)).cut(lambda x, y, z: (x, y, z) in head.c)
m.part('crest', crest, 'head', chunks=3)

# ---- arms bent, legs in stride
for q, a in ((1, 'L'), (-1, 'R')):
    side = '.' + a
    pad = Vox().ball((7, 0, 15.4), (3, 3.4, 2.9), 'c', 2.8, lambda x, y, z: z >= 14 and x >= 5).swap('w', lambda x, y, z: z == 14)
    m.part('pad' + a, pad if q > 0 else pad.mirror(), 'arm1' + side, 3)
    m.ink('pad' + a, 'side', ['aaaaaaaaaaaa', 'aaaaaaaaaaaa'], at=(-1, 16))
    m.part('up' + a, Vox().box((6 * q, 8 * q), (-1, 1), (11, 13), 'k'), 'arm1' + side)
    fore = Vox().box((6 * q, 8 * q), (-4, -2), (10, 12), 'c').box((6 * q, 8 * q), -2, (10, 12), 'w').box((6 * q, 8 * q), (-7 if q < 0 else -5, -5), (10, 12), 'k')
    m.part('fore' + a, fore, 'arm2' + side, 2)
    m.joint('arm2' + side, c(7 * q, 0, 11), size=2.2)
m.part('thighL', Vox().bar([(2, 0, 8), (2, -2, 6)], (3, 3, 2), 'k').box((1, 3), (-4, -3), (5, 7), 'w'), 'leg1.L')
m.part('thighR', Vox().bar([(-2, 0, 8), (-2, 0, 6)], (3, 3, 2), 'k').box((-3, -1), -2, (5, 7), 'w'), 'leg1.R')
m.part('shinL', Vox().bar([(2, -2, 5), (2, -3, 2)], (3, 3, 1), 'c'), 'leg2.L')
m.part('shinR', Vox().bar([(-2, 0, 5), (-2, 3, 2)], (3, 3, 1), 'c'), 'leg2.R')
for q, a, y in ((1, 'L', -3), (-1, 'R', 3)):
    m.part('foot' + a, Vox().box((q, 3 * q), (y - 3, y + 1), 0, 'c').box((q, 3 * q), (y - 2, y + 1), 1, 'c').box((q, 3 * q), y - 3, 0, 'w'), f'foot.{a}', 0)
    m.joint(f'leg2.{a}', c(2 * q, -2 if a == 'L' else 0, 5.5), size=2.0)

# ---- shield in front of the left arm, the sword upright, the cape in steps
S1 = ['wwwwwwwwwww',
      'wcccckccccw',
      'wcccckccccw',
      'wcccckccccw',
      'wccwwwwwccw',
      'wccwaaawccw',
      'wkkwaaawkkw',
      'wccwaaawccw',
      'wccwwwwwccw',
      'wcccckccccw',
      'wcccckccccw',
      '.wccckcccw.',
      '..wcckccw..',
      '...wwwww...']
m.part('shield', Vox().slab('front', S1, (2, 17), (-7, -6)).cut(lambda x, y, z: y == -6 and (x in (2, 12) or z in (4, 17))), 'arm2.L', chunks=5)
m.sign('shield', 'front', (7, 11))
sw = Vox().box((-8, -6), -6, (15, 25), 'w').box(-7, -6, (15, 26), 'o').box((-10, -4), -6, 14, 'a').box(-7, (-7, -5), 14, 'a').box(-7, -6, (8, 9), 'k').box(-7, -6, 7, 'a').box(-7, -6, 13, 'k')
m.part('sword', sw, 'blade', chunks=4)
for i, (x, z, o) in enumerate(((-8, 26, (-.1, 0, .2)), (-6, 26, (.1, 0, .3)), (-7, 27, (0, 0, .3)), (-7, 28, (0, 0, .5)))):
    m.loose(f'tip{i}', Vox({(x, -6, z): 'wwao'[i]}), 'blade', o)
C1 = ['aaaaaaaaa'] + ['cdddddddc'] * 13 + ['caaaaaaac', 'a.aa.aa.a']
YS = (3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 4, 4, 4, 5, 5, 6)
for i, (r0, r1) in enumerate(((0, 5), (5, 10), (10, 16))):
    v = Vox()
    for r in range(r0, r1):
        v.slab('back', [C1[r]], (4, 17 - r), (YS[r], YS[r]))
        if r + 1 < r1 and YS[r + 1] != YS[r]:
            v.slab('back', [C1[r]], (4, 17 - r), (YS[r], YS[r + 1]))      # a step: both depths, so that the cloth hangs together
    m.part(f'cape{i}', v, cape[i], chunks=2)
big = [''.join(ch * 2 for ch in r).replace('a', 'w') for r in SIGN for _ in (0, 1)]
for i in range(3):
    m.ink(f'cape{i}', 'back', big, at=(1.5, 13.5), lift=.006)

# ---- effects
m.bone('fx_cut', (-.2, -1.55, 1.3), (-.2, -1.55, 1.7), 'root')
m.bone('fx_hit', (-.1, -3.3, .25), (-.1, -3.3, .6), 'root')
m.bone('fx_ward', (0, -.95, 1.2), (0, -.95, 1.6), 'root')
m.fx_arc('fx_cut', (-.2, -1.55, 1.3), 1.95, 118, -32, 30, .17)
m.fx_crumbs('fx_hit', (-.1, -3.3, .3), .75, 26, colours=(CYAN, '#ffffff', '#ff3b52'))
m.fx_ring('fx_hit', (-.1, -3.3, .07), .9, 20, .12)
m.fx_ring('fx_ward', (0, 0, .07), 1.5, 32, .13)

m.stance(m.hovering())                                                    # the pose is drawn, nothing is turned at rest
for q in ('.L', '.R'):
    m.ik('foot' + q, ('leg1' + q, 'leg2' + q, 'foot' + q))
sway = lambda amp, cyc=1: [dict(bones=cape, axis='x', amp=amp, cycles=cyc, lag=.12)]
m.clip('idle', 80, {40: {'hips': dict(loc=(0, 0, -.05)), 'chest': (1.5, 0, 0), 'head': (-1.5, 0, 0), 'arm1.L': dict(loc=(0, 0, .02)), 'arm1.R': dict(loc=(0, 0, .02)),
                         'tip0': dict(loc=(0, 0, .05)), 'tip1': dict(loc=(0, 0, -.08)), 'tip2': dict(loc=(0, 0, .06)), 'tip3': dict(loc=(0, 0, -.05))}}, wave=sway(1.6), loop=True)
B = lambda *hips, chest=(0, 0, 0), head=(0, 0, 0), a=(0, 0, 0), b=(0, 0, 0), c=(0, 0, 0), l=(0, 0, 0), l2=(0, 0, 0): {
    'hips': dict(loc=hips[:3], rot=hips[3:]), 'chest': chest, 'head': head, 'arm1.R': a, 'arm2.R': b, 'blade': c, 'arm1.L': l, 'arm2.L': l2}
m.clip('attack', 66, keys({
    8: B(0, .10, -.05, -2, 0, -10, chest=(-4, 0, -12), head=(4, 0, 14), a=(-34, 0, 0), b=(-20, 0, 0), l=(8, 0, 8)),
    17: B(0, .22, -.10, -7, 0, -16, chest=(-10, 0, -18), head=(8, 0, 26), a=(-88, 0, -8), b=(-34, 0, 0), c=(-14, 0, 0), l=(16, 0, 14)),
    20: B(0, -.15, 0, 2, 0, -8, chest=(-8, 0, -10), head=(4, 0, 14), a=(-96, 0, -8), b=(-30, 0, 0), c=(-18, 0, 0), l=(20, 0, 10)),
    24: B(0, -1.0, -.16, 12, 0, 18, chest=(14, 0, 14), head=(-12, 0, -22), a=(-46, 0, 14), b=(28, 0, 0), c=(70, 0, 0), l=(30, 0, 24), l2=(10, 0, 0)),
    27: B(0, -1.12, -.24, 15, 0, 22, chest=(18, 0, 17), head=(-18, 0, -26), a=(-34, 0, 16), b=(32, 0, 0), c=(78, 0, 0), l=(36, 0, 28), l2=(12, 0, 0)),
    36: B(0, -1.12, -.23, 14, 0, 21, chest=(17, 0, 16), head=(-17, 0, -25), a=(-35, 0, 16), b=(31, 0, 0), c=(77, 0, 0), l=(34, 0, 27), l2=(12, 0, 0)),
    50: B(0, -.45, -.04, 4, 0, 6, chest=(4, 0, 4), head=(-4, 0, -4), a=(-20, 0, 0), b=(4, 0, 0), c=(10, 0, 0), l=(10, 0, 4)),
}, m.click(22, 38)), ik={'foot.L': {17: (0, 0, 0), 20: (0, -.45, .16), 24: (0, -.95, 0), 38: (0, -.95, 0), 46: (0, -.5, .12), 54: (0, 0, 0)},
                         'foot.R': {20: (0, 0, 0), 26: (0, -.55, .05), 40: (0, -.55, 0), 48: (0, -.2, .08), 54: (0, 0, 0)}},
    wave=sway(9), fx=[dict(bone='fx_cut', start=21, peak=25, hold=28, end=34), dict(bone='fx_hit', start=24, peak=29, hold=32, end=41)], hit=25)
UP = B(0, .10, -.12, -3, 0, 5, chest=(3, 0, 5), head=(4, 0, -8), l=(-10, 0, 0))
body = [n for n in m.chunks if n != 'loose' and n[:4] not in ('foot',)]
m.clip('defend', 66, keys({6: UP, 11: {}, 40: B(0, 0, 0, 0, 0, 0)}, {12: B(0, 0, 0, 0, 0, 0)},
    m.burst(9, 30, 38, body, out=.7, up=.45, stagger=8, centre=(0, -.1, .8), most=.7)),
    wave=sway(3), fx=[dict(bone='fx_ward', start=7, peak=13, hold=38, end=46)], guard=(10, 40))
m.clip('summon', 66, keys(m.gather(52, body, far=1.35, fly=9),
    {0: B(0, 0, 0, 0, 0, 0), 53: B(0, 0, 0, 0, 0, 0), 59: B(0, .02, -.08, 0, 0, -4, chest=(-3, 0, -6), head=(-4, 0, 8), a=(-46, 0, 0), b=(-22, 0, 0), l=(-6, 0, 0))}))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=21, yaw=35, pitch=10, zoom=1.12))
