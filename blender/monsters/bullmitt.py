"""Bullmitt: a catcher's mitt that is all mouth. The fingers are the upper jaw, the heel the lower one, two baseballs the eyes."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('bullmitt', 'Bullmitt, Croak behind the Plate', deck='Sports', role='small', attribute='WATER', type='Beast', level=4,
            atk=1600, defense=1600, accent=ORANGE, range='ranged',
            lore='In nineteen seasons he let nothing pass. Nothing came back out either, and the umpires have learned to throw underarm and run.')
C = np.array((0, .02, .72))                                                  # the middle of the crease
A, B_, DN, UP = .72, .68, .46, .40                                           # half width, half length, depth below, height above
HG = np.array((0, .50, .80))                                                 # the hinge
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .10, .50), (0, .10, .9), 'root')
m.bone('lid', HG, HG + (0, -.6, .1), 'hips')
m.bone('eye.L', (.34, -.02, 1.18), (.34, -.1, 1.5), 'lid')
LEG = {'f': [(.46, -.30, .50), (.62, -.42, .32), (.58, -.52, .13)], 'b': [(.52, .34, .52), (.88, .06, .66), (.82, .44, .14)]}
quad(m, LEG)
m.mirror_bones()
m.bone('fx_ball', (0, -1.3, 1.0), (0, -1.3, 1.4), 'root')
m.bone('fx_burst', (0, -6.0, 1.1), (0, -6.0, 1.5), 'root')
m.bone('fx_ring', (0, -6.0, 1.1), (0, -6.0, 1.5), 'root')
m.bone('fx_ward', (0, -1.7, 1.0), (0, -1.7, 1.4), 'root')

INNER = ('#5a1c08', '#a84a14', '#c8682a')


def pocket(t, on, up):
    """The inside: darker, worn smooth, with the ring that ten thousand balls have left."""
    x, y = t.wx, t.wy + .06
    r = np.hypot(x, y)
    t.paint(t.ramp(r, [(0, INNER[2]), (.3, INNER[1]), (.62, INNER[0])]), on)
    t.shade(.5, on * t.band(r, .27, .05, .025), INNER[0]).light(.18, on * t.band(r, .20, .05, .03), '#ffd0a0')
    if up:
        for q in (-.36, 0, .36):
            t.shade(.55, on * t.soft(.012 - np.abs(x - q * (1 - .35 * t.wy)), .006) * t.soft(-y + .15, .03), '#2a0c04')


def half(lower):
    g = ball((A, B_, 1), 52, 24)
    z = g.v[:, 2]
    a = np.arctan2(g.v[:, 0], -g.v[:, 1])
    if lower:
        g.v[:, 2] = np.where(z < 0, z * DN, .0 - .045 * (1 - (np.hypot(g.v[:, 0] / A, g.v[:, 1] / B_)) ** 2))
    else:
        # four padded fingers run from the wrist to the front edge
        x = g.v[:, 0] / A
        rid = np.abs(np.cos((x * 2.0) * math.pi / 1.0 + math.pi / 2 * 0 + math.pi / 2)) ** .55
        front = smoothstep(-g.v[:, 1], -.35, .45)
        g.v[:, 2] = np.where(z > 0, z * UP * (1 - .20 * front * (1 - rid)), .04 * (1 - (np.hypot(g.v[:, 0] / A, g.v[:, 1] / B_)) ** 2))
        g.v[:, 1] -= np.where(z >= -.35, front * rid * .10 * (1 - np.abs(x) ** 3), 0)
    return g.move(*C)


def heel(t):
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    tone(t)
    on = smoothstep(t.n[:, 2], .6, .85) * t.soft(z + .06, .02)
    a = np.arctan2(x, -y)
    t.paint(CHALK, t.band(z, -.055, .05, .004)).paint(INK, t.band(z, -.092, .02, .003))      # piping along the lip
    seam(t, z + .17 + .03 * np.cos(a * 2), a * .66, 1 - on)
    number(t, '5', (0, .53), .26, 'front')
    t.shade(.45, t.hollow, DUSK)
    pocket(t, on, False)


def fingers(t):
    x, y, z = t.wx - C[0], t.wy - C[1], t.wz - C[2]
    tone(t)
    on = smoothstep(-t.n[:, 2], .6, .85) * t.soft(.07 - z, .02)
    g = np.min([np.abs(x / A - q) for q in (-.5, 0, .5)], axis=0) * A          # the gaps between the fingers
    f = smoothstep(-y, -.30, -.05) * (1 - on)
    t.shade(.55, t.soft(.03 - g, .02) * f, DUSK).paint('#3a1206', t.soft(.009 - g, .004) * f)
    for yy in (-.40, -.52):                                                     # one lace runs through all of them
        b = t.band(y + .10 * (x / A) ** 2, yy, .032, .004) * smoothstep(t.n[:, 2] - t.n[:, 1] * .5, .1, .4) * t.stripes(x, .18, .72, soft=.006) * (1 - on)
        t.shade(.4, t.band(y + .10 * (x / A) ** 2, yy - .012, .06, .014) * (1 - on) * smoothstep(t.n[:, 2], .1, .4), DUSK).paint(CHALK, b).raise_(.012, b)
    w = t.soft(y - .30, .004) * (1 - on)                                        # the wrist strap
    t.paint(INK, w).paint(CHALK, t.band(y, .315, .03, .004) * (1 - on))
    t.shade(.45, t.hollow, DUSK)
    kickoff(t, (0, -.10), .17, 'top')
    pocket(t, on, True)


m.add(hide(half(True), heel), 'hips')
m.add(hide(half(False), fingers), 'lid')
# the strap's button, and the web: a lattice of leather between thumb and fingers on his left
m.add(cloth_(ball((.10, .04, .10), 16, 10).rot(-30).move(0, .60, .98), lambda t: tone(t)), 'lid')

# ---- the eyes: two balls with curved seams
for s in 'L':
    E = np.array((.36, -.10, 1.17))
    e = ball(.205, 28, 18)

    def base_(t):
        x, y, z = t.x, t.y, t.z
        t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (0, CHALK), (1, '#ffffff')])).shade(.4, t.hollow, DUSK)
        for q in (1, -1):
            d = np.hypot(np.hypot(x - q * .235, z * .8) - .165, 0)
            on = t.soft(y + .02, .02)
            t.paint(ORANGE, t.soft(.010 - d, .003) * on)
            a = np.arctan2(z, x - q * .235)
            t.paint(ORANGE, t.soft(.032 - d, .003) * t.stripes(a * .165, .052, .30, soft=.004) * on)
        b = t.soft(-y - .05, .004) * t.soft(.085 - np.abs(z - .01), .004)
        t.paint(INK, b)
    e.p0 = e.v.copy()
    m.add(hide(e.rot(4, 0, 12).move(*E), base_), 'eye.L', mirror=True)
fc = (.24, -1, .10)
gl_ = ball(.205, 20, 14).move(*E)
ep, en = land(gl_, E + (.03, -.1, .015), fc)
eyes(m, 'eye.L', ep + en * .002, tuple(en), .105, -20, socket=1.02, wide=.5)
for p in m.parts[-4:]:                                                         # eyes() mirrors on the same bone: give the right one its own
    if p.v[:, 0].mean() < 0:
        p.w = (p.w[0], ['eye.R'], p.w[2])
lid_ = tube([(E[0] - .19, E[1] - .10, E[2] + .10), (E[0], E[1] - .17, E[2] + .145), (E[0] + .19, E[1] - .06, E[2] + .175)], [.03, .055, .03], 12, 4)
m.add(hide(lid_, lambda t: tone(t)), 'eye.L', mirror=True)

# ---- the tongue: a lace-up tab, and the ball it holds ready
tn = loft([[(x * w, y, C[2] - .02 + z) for x in (-1, -.5, 0, .5, 1)] for w, y, z in ((.13, .22, .02), (.15, -.05, .035), (.155, -.32, .03), (.13, -.48, .02), (.07, -.60, .015))], 3, 3, .045, sharp=180)
m.add(cloth_(tn, lambda t: (tone(t, '#a82c1c', '#d8482c', '#f07a50', '#5a1010'), t.shade(.35, t.soft(.012 - np.abs(t.wx), .008), '#5a1010'))), 'hips')

# ---- legs: folded at the back, short at the front
for k, p in LEG.items():
    r = [.14, .17, .115, .085] if k == 'b' else [.11, .125, .095, .08]
    m.add(cloth_(rope([np.add(p[0], (-.12, 0, .02)), p[0], p[1], p[2]], r, 6, 0, 0), sock(.10, .72, CHALK, ORANGE, (.34, .52) if k == 'b' else (.45,))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    f = [tube([(0, 0, .05), (0, 0, -.03), (0, -.03, -.075)], [.082, .095, .10], 12, 3)]
    big = 1.25 if k == 'b' else 1
    for an in (-34, 0, 34):
        d = (math.sin(math.radians(an)), -math.cos(math.radians(an)))
        f.append(tube([(d[0] * .04, d[1] * .04, -.08), (d[0] * .2 * big, d[1] * .2 * big, -.085), (d[0] * .32 * big, d[1] * .32 * big, -.09)], [.055, .045, .066], 10, 3))
    ft = fuse(f, .022, 4, 1000)
    z_ = -.13 if k == 'f' else -.14
    ft.v[:, 2] = np.maximum(ft.v[:, 2], z_ + .002)
    m.add(cloth_(ft.move(*p[2]), rubber()), f'{k}3.L', mirror=True)

# ---- effects: he throws it back
s0 = np.array((0, -1.3, 1.0))
bb = ball(.15, 18, 12)
bb.paint(CHALK, 1.).tint(ORANGE, smoothstep(np.abs(np.hypot(np.abs(bb.v[:, 0]) - .17, bb.v[:, 2]) - .12), .025, .008))
m.add(bb.move(*s0).use('fx'), 'fx_ball')
for i in range(3):
    m.add(ring(.18 - .035 * i, .016, 26, 6).rot(90).move(*(s0 + (0, .24 + .2 * i, 0))).paint(PEACH, alpha=.65 - .15 * i).use('fx'), 'fx_ball')
burst(m, 'fx_burst', (0, -6.0, 1.1), 16, 1.05, .08, CONFETTI)
rings(m, 'fx_ring', (0, -6.0, 1.1))
net(m, 'fx_ward', (0, -1.7, 1.0), 2.4, 1.6)

FT = {'f': ((.58, -.56, .13), (-.58, -.48, .13)), 'b': ((.84, .38, .14), (-.84, .48, .14))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, .0), rot=(-9, 0, -5)), 'lid': (-26, 0, 0), 'eye.L': (14, 0, 0), 'eye.R': (14, 0, 0)}, FT, {'f': (.6, -.6, .6), 'b': (.6, -1, .8)}, 24))
pin(m, LEG)
gape = lambda a: {'lid': (-a, 0, 0), 'eye.L': (a * .7, 0, 0), 'eye.R': (a * .7, 0, 0)}      # the eyes keep looking ahead
m.clip('idle', 76, {24: {'hips': dict(loc=(0, 0, -.03)), **gape(-9)}, 38: {'hips': dict(loc=(0, 0, .02)), **gape(4)}, 58: {'hips': dict(loc=(0, 0, -.02)), **gape(-5)}}, loop=True)
P0 = np.array((0, -.5, 1.12)) - s0
m.clip('attack', 64, fly({12: {'hips': dict(loc=(0, .16, -.16), rot=(-8, 0, 3)), **gape(-25)}, 18: {'hips': dict(loc=(0, .20, -.18), rot=(-12, 0, 3)), **gape(-26)}, 23: {'hips': dict(loc=(0, -.30, .16), rot=(16, 0, 3)), **gape(30)},
                          31: {'hips': dict(loc=(0, -.28, .06), rot=(12, 0, 3)), **gape(24)}, 44: {'hips': dict(loc=(0, -.05, -.05)), **gape(-12)}}, 'fx_ball', (21, 23, 33, 35), P0, np.array((0, -5.8, 1.1)) - s0, .12),
       fx=[dict(bone='fx_ball', start=21, peak=23, hold=33, end=35), dict(bone='fx_burst', start=33, peak=42, hold=43, end=51), dict(bone='fx_ring', start=33, peak=40, hold=41, end=47)], hit=34)
shut = lambda y: {'hips': dict(loc=(0, y, -.16), rot=(10, 0, 3)), 'lid': (27, 0, 0), 'eye.L': (-4, 0, 0), 'eye.R': (-4, 0, 0)}
m.clip('defend', 54, {8: shut(0), 20: shut(.12), 38: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
hop = {f'{k}{s}': {0: 0, 9: 0, 13: 1, 22: 1, 25: (0, 0, 0)} for k in LEG for s in 'LR'}
m.clip('summon', 60, {0: {'hips': dict(loc=(0, .5, .9), rot=(-24, 0, 0)), **gape(-20)}, 6: {'hips': dict(loc=(0, .3, .6), rot=(0, 0, 0)), **gape(-22)}, 13: {'hips': dict(loc=(0, .04, -.22), rot=(12, 0, 0)), **gape(-26)}, 20: {'hips': dict(loc=(0, 0, -.12), rot=(6, 0, 0)), **gape(-24)},
                      29: {'hips': dict(loc=(0, 0, .06), rot=(-8, 0, 0)), **gape(30)}, 36: {'hips': dict(loc=(0, 0, .05), rot=(-7, 0, 0)), **gape(18)}, 43: {'hips': dict(loc=(0, 0, .05), rot=(-7, 0, 0)), **gape(28)}},
       ik={f'{k}{s}': {0: 0, 8: 0, 13: 1} for k in LEG for s in 'LR'})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=10, zoom=1.15))
