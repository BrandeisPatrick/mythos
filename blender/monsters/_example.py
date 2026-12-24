"""A complete small monster that shows how the kit is used. Not part of the game."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *

m = Monster('_example', 'Example Imp', attribute='DARK', type='Fiend', level=1, atk=300, defense=200,
            accent='#b06cff', lore='Shows the kit.')

# Skeleton: root on the ground, then hips up. Only .L side bones are written, mirror_bones adds .R.
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .75), (0, 0, .95), 'root')
m.bone('chest', (0, 0, .95), (0, 0, 1.35), 'hips')
m.bone('head', (0, 0, 1.42), (0, 0, 1.85), 'chest')
m.chain('arm', [(.28, 0, 1.28), (.62, .04, 1.1), (.92, -.05, .92)], 'chest', '.L')
m.chain('leg', [(.16, 0, .75), (.2, -.06, .4), (.2, 0, .06)], 'hips', '.L')
m.bone('foot.L', (.2, 0, .06), (.2, -.22, .04), 'leg2.L')
tail = m.chain('tail', [(0, .15, .8), (0, .5, .7), (0, .85, .85), (0, 1.1, 1.15)], 'hips')
m.mirror_bones()
m.bone('fx_slash', (0, -1.0, 1.0), (0, -1.0, 1.4), 'root')
m.bone('fx_ward', (0, -.7, 1.0), (0, -.7, 1.4), 'root')

# One organic body: overlapping tubes melted together, then painted.
hide, belly, dark = '#6b3fa0', '#d9a7e8', '#2a1745'
torso = tube([(0, .02, .6), (0, 0, .85), (0, -.03, 1.15), (0, 0, 1.4)], [(.2, .17), (.24, .2), (.32, .24), (.14, .13)])
limbs = []
for q in (1, -1):
    limbs.append(tube([(q * .2, 0, 1.28), (q * .62, .04, 1.1), (q * .92, -.05, .92)], [.13, .085, .07]))
    limbs.append(tube([(q * .15, 0, .8), (q * .2, -.06, .4), (q * .2, 0, .08)], [.16, .1, .08]))
    limbs.append(tube([(q * .2, .05, .07), (q * .2, -.2, .06)], [.09, .1]))
tl = tube([(0, .1, .8), (0, .5, .7), (0, .85, .85), (0, 1.1, 1.15)], [.12, .09, .06, .02])
head = ball((.3, .28, .27)).move(0, -.03, 1.62)
body = fuse([torso, *limbs, tl, head], voxel=.03, tris=9000).paint(hide)
body.tint(belly, lambda v, n: smoothstep(-n[:, 1], .55, .8) * smoothstep(v[:, 2], .6, .9) * (abs(v[:, 0]) < .3))
body.mottle(dark, scale=5, amount=.5)
m.add(body, bones=[b for b in m.bones if not b.startswith(('fx', 'root'))], power=5)

# Hard parts ride on one bone each.
horn = tube([(.14, 0, 1.82), (.26, .06, 2.05), (.2, .02, 2.32)], [.07, .045, 0], sides=8, sharp=30)
m.add(horn.grad('#3a2a40', '#f0dcc0').use('bone'), 'head', mirror=True)
m.add(ball((.06, .03, .045)).move(.11, -.3, 1.66).paint('#ffe066').use('glow:#ffcc33'), 'head', mirror=True)
pad = plate([(-.2, -.1), (.2, -.1), (.24, .08), (0, .2), (-.24, .08)], bulge=.08, res=3).bend_z(.25)
m.add(pad.aim((.34, -.02, 1.36), (.35, .1, .9), (.8, -.3, .4)).paint('#c9a24b').use('metal'), 'arm1.L', mirror=True)
for i in range(3):
    c = leaf(.2, .07, .03).paint('#f0dcc0').use('bone')
    m.add(c.aim((.92 + .03 * i, -.05 + .05 * (i - 1), .93), (.5, -.3, -.8)), 'arm2.L', mirror=True)

# Effects: see-through, follow fx_ bones, which stay hidden until a clip turns them on.
sl = arc(.5, 1.0, -60, 150).rot(0, 0, 0).move(0, -1.0, 1.0)
sl.col[:, :3] = rgb('#d9a0ff')
m.add(sl, 'fx_slash')
ward = ring(.75, .03, 40).rot(90, 0, 0).move(0, -.7, 1.0).paint('#d9a0ff', alpha=.8).use('fx')
m.add(ward, 'fx_ward')

m.stance({'hips': dict(loc=(0, 0, -.05)), 'chest': (10, 0, 0), 'head': (-8, 0, 0),
          **both('arm1', 0, 40, -15), **both('arm2', -70, 0, 0), **both('leg1', -22, -6, 0), **both('leg2', 30, 0, 0)})
m.ik('foot.L', ('leg1.L', 'leg2.L', 'foot.L'))
m.ik('foot.R', ('leg1.R', 'leg2.R', 'foot.R'))
wag = [dict(bones=tail, axis='z', amp=12, cycles=1, lag=.14)]
m.clip('idle', 60, {30: {'chest': (3, 0, 0), 'hips': dict(loc=(0, 0, -.03)), **both('arm1', 4)}}, wave=wag, loop=True)
m.clip('attack', 48, {
    12: {'hips': dict(rot=(-6, 0, -25), loc=(0, .15, -.06)), 'chest': (-12, 0, -30), 'head': (0, 0, 40),
         'arm1.R': (-70, -40, 60), 'arm2.R': (-30, 0, 0), 'arm1.L': (-40, 0, 0)},
    18: {'hips': dict(rot=(14, 0, 20), loc=(0, -.4, -.12)), 'chest': (18, 0, 35), 'head': (-14, 0, -40),
         'arm1.R': (-70, 10, -70), 'arm2.R': (30, 0, 0), 'arm1.L': (40, 0, 20)},
    28: {'hips': dict(rot=(14, 0, 24), loc=(0, -.4, -.12)), 'chest': (18, 0, 40), 'head': (-14, 0, -40),
         'arm1.R': (-60, 20, -80), 'arm2.R': (30, 0, 0), 'arm1.L': (40, 0, 20)},
}, fx=[dict(bone='fx_slash', start=15, peak=19, end=28)], wave=wag, hit=18,
    ik={'foot.L': {12: (0, 0, 0), 15: (0, -.3, .12), 18: (0, -.5, 0), 30: (0, -.5, 0), 38: (0, -.2, .08)}})
up = {**both('arm1', -60, 10, -30), **both('arm2', -50, 0, 0)}
m.clip('defend', 48, {
    8: {'hips': dict(loc=(0, .05, -.12)), **up, 'head': (15, 0, 0)},
    18: {'hips': dict(loc=(0, .16, -.18), rot=(-6, 0, 0)), **up, 'head': (20, 0, 0)},
    36: {'hips': dict(loc=(0, .05, -.12)), **up, 'head': (15, 0, 0)},
}, fx=[dict(bone='fx_ward', start=6, peak=11, hold=34, end=42)], wave=wag, guard=(8, 36))

if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=20, yaw=35, pitch=6))
