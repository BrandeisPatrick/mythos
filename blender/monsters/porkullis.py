"""Porkullis: a baked ham that is a boar. The back is scored in diamonds with a clove in every other one, the rump is the cut, and the bone is the tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('porkullis', 'Porkullis, the Glazed Gate', deck='Kitchen', role='normal', attribute='FIRE', type='Beast', level=4,
            atk=1600, defense=1300, accent='#ff6a4d', range='melee', reach=3.2,
            lore='Three hours over the embers, honey twice, one clove for every gate it has broken. It came out of the oven by itself, through the wall.')
F, B = ((.33, -.40, .52), (.42, -.50, .32), (.40, -.44, .15)), ((.36, .50, .52), (.48, .40, .33), (.46, .56, .15))
Zb = .86
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .1, .7), (0, .1, 1.0), 'root')
quad_bones(m, F, B)
m.bone('head', (0, -.62, .92), (0, -1.0, .86), 'hips')
EY = np.array((.205, -.93, 1.06))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'head')
m.bone('ear.L', (.22, -.74, 1.16), (.36, -.70, 1.36), 'head')
m.bone('tail', (0, .84, 1.02), (0, 1.05, 1.25), 'hips')
m.mirror_bones()
m.bone('fx_burst', (0, -2.7, .8), (0, -2.7, 1.1), 'root')
m.bone('fx_ring', (0, -2.7, .9), (0, -2.7, 1.2), 'root')
m.bone('fx_ward', (0, -1.6, 1.0), (0, -1.6, 1.4), 'root')

HY = [(.93, .36), (.92, .47), (.87, .535), (.74, .575), (.40, .60), (.0, .57), (-.34, .50), (-.62, .40), (-.80, .28)]
ham_b = tube([(0, y, Zb + .02 * math.sin((y + .8) * 2)) for y, r in HY], [(r * .94, r) for y, r in HY], 40, 3, cap='flat', sharp=180)


def roast(t):
    a = np.arctan2(t.wx, t.wz - Zb)                                               # 0 on the spine
    q = np.hypot(t.wx / .94, t.wz - Zb)
    cut_ = t.soft(t.n[:, 1] - .80, .06) * t.soft(t.wy - .80, .02)
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, '#ffd9c0'), (-.55, '#ffc0b4'), (-.1, HAM), (.5, '#ff94a2'), (1, '#ffa6a8')]))
    # the scored glaze: diamonds that grow with the ham
    u, v = a * .54, t.wy
    g = t.soft(1.32 - np.abs(a), .05) * t.soft(.80 - t.wy, .02) * t.soft(t.wy + .36, .02)
    e = .235
    p, r = (u + v) / e, (u - v) / e
    pf, rf = p - np.floor(p) - .5, r - np.floor(r) - .5
    d = (.5 - np.maximum(np.abs(pf), np.abs(rf))) * e * .707                       # way to the nearest cut
    t.paint(t.ramp(d / (e * .35), [(0, '#e0607a'), (.30, '#ff8ea0'), (1, '#ffb4b8')]), g)
    c = t.soft(.0125 - d, .005) * g
    t.paint('#c04a50', c).raise_(.016, g * smoothstep(d, .0, .055)).raise_(-.006, c)
    t.light(.4, g * smoothstep(d, .035, .075) * smoothstep(up, .2, .9), '#fff0d0')
    odd = (np.floor(p) + np.floor(r)) % 2 == 0
    q2, an = np.hypot(pf, rf) * e * .707, np.arctan2(pf, rf)
    cl_ = t.soft(.026 * (1 + .35 * np.cos(an * 4)) - q2, .004) * g * odd * t.soft(1.18 - np.abs(a), .05)
    t.shade(.5, t.soft(.046 - q2, .02) * g * odd, '#a83a3e').paint('#5a2413', cl_).raise_(.014, cl_).paint('#b8743a', t.soft(.010 - q2, .003) * cl_)
    rim = t.band(np.abs(a), 1.36, .07, .02) * t.soft(.80 - t.wy, .02) * t.soft(t.wy + .36, .02)
    t.paint('#e8745a', rim * .55)
    # the cut: fat, meat in three muscles, the bone
    ham_(t, q / .535, a * .4, cut_)
    s = t.line([(-.40, Zb + .10), (-.12, Zb + .06), (-.02, Zb - .16), (.06, Zb - .42)], .022, 'back') + t.line([(-.02, Zb + .08), (.18, Zb + .20), (.36, Zb + .26)], .022, 'back')
    t.paint('#ffe9dc', np.clip(s, 0, 1) * cut_)
    b_ = np.hypot(t.wx, t.wz - Zb - .12)
    t.paint(t.ramp(b_ / .13, [(0, '#e8b890'), (.45, '#d98a6a'), (.55, CREAM), (1, '#ffe3cc')]), t.soft(.13 - b_, .006) * cut_)
    t.shade(.35, t.hollow, '#a82a4c')


m.add(wet(ham_b, roast), 'hips')
# the bone: tail and standard
bn = fuse([tube([(0, .80, Zb + .10), (0, .98, Zb + .17), (0, 1.12, Zb + .33)], [.075, .066, .075], 14, 5), ball((.085, .08, .085), 14, 10).move(.065, 1.15, Zb + .39), ball((.085, .08, .085), 14, 10).move(-.065, 1.15, Zb + .39)], .025, 5, 900)
m.add(satin(bn, lambda t: (t.paint(t.ramp(t.wz, [(Zb + .1, '#e8bf98'), (Zb + .35, CREAM)])), t.shade(.4, t.hollow, '#c06a50'))), 'tail')

# the boar's head
hd = fuse([ball((.315, .33, .315), 26, 16).move(0, -.76, .93), tube([(0, -.86, .93), (0, -1.08, .86), (0, -1.28, .82)], [(.24, .23), (.185, .165), (.155, .14)], 22, 6), ball((.12, .13, .10), 14, 10).move(.17, -.90, 1.10), ball((.12, .13, .10), 14, 10).move(-.17, -.90, 1.10)], .035, 7, 2600)


def face(t):
    skin_(.4, 1.35)(t)
    pl = t.soft(-t.wy - 1.285, .015)                                                # the disc of the snout
    t.paint(t.ramp(t.wz, [(.68, '#e86a58'), (.95, '#ffb09a')]), pl)
    for s in (-1, 1):
        n = t.soft(.036 - np.hypot(t.wx - s * .062, (t.wz - .825) * .72), .005) * pl
        t.paint('#6e1420', n).raise_(-.014, n)
    l = t.band(t.wz, .745 + .16 * (t.wy + 1.25) * -1 * 0 + .10 * np.clip(t.wy + 1.25, 0, 1), .026, .005) * t.soft(-t.wy - .86, .03) * t.soft(1.27 + t.wy, .01) * t.soft(.55 - np.abs(t.n[:, 2] + .2), .1)
    t.paint('#6e1420', l).raise_(-.01, l)
    for k in range(3):                                                             # folds over the snout
        y = -1.10 - .065 * k
        t.shade(.35, t.band(t.wy, y, .020, .008) * smoothstep(t.n[:, 2], .45, .8), WINE).raise_(-.008, t.band(t.wy, y, .03, .014) * smoothstep(t.n[:, 2], .45, .8))


m.add(satin(hd, face), 'head')
tk = [tube([(s * .135, -1.12, .745), (s * .225, -1.19, .77), (s * .275, -1.215, .88), (s * .255, -1.20, 1.02)], [.050, .052, .040, 0], 12, 5, sharp=180) for s in (1, -1)]
m.add(wet(join(tk), lambda t: t.paint(t.ramp(t.wz, [(.75, '#eec79a'), (.95, CREAM)]))), 'head')
eye(m, 'head', 'lids', EY, .100, (.42, -1, .0), 24, skin_(.5, 1.35), open_=26)
er = leaf(.34, .25, .045, .02, .45, .25, 6, 180).subdiv(1)
m.add(satin(er, lambda t: (skin_(.8, 1.5)(t), t.paint('#ffc8b0', smoothstep(-t.n[:, 1], .3, .7) * t.soft(.075 - np.abs(t.x) - t.z * .08, .02)))).rot(-8, 38, 0).rot(0, 0, 24).move(.20, -.74, 1.14), 'ear.L', mirror=True)

# the cloth: a collar between ham and head
q_ = np.linspace(0, 2 * np.pi, 25)
col = tube([(math.sin(a) * .465, -.47 + .05 * math.cos(a), Zb + .015 + math.cos(a) * .495) for a in q_], [(.032, .105)] * 25, 10, 2, cap='none', up=(0, 1, 0), sharp=180)
m.add(matt(col, lambda t: (gingham(t, t.z, t.wy + .02, .075), t.shade(.4, t.hollow, WINE))), 'hips')
m.add(knot(.15).rot(-30, 0, 0).rot(0, 0, 100).move(.42, -.46, 1.17), 'hips')
quad(m, F, B, (.17, .20, .150, .115), .165, 2, (6, 12), 0, 1.0, wide=.92, long=1.35)

crumbs(m, 'fx_burst', (0, -2.7, .8), 12, 1.05, .085, ('#ffb48c', HAM, '#f4bd68', CREAM), .9)
m.add(ring(.62, .07, 48, 8).rot(90, 0, 0).move(0, -2.7, .9).paint(CORAL, .85).use('fx'), 'fx_ring', fx=True)
napkin(m, 'fx_ward', (0, -1.6, 1.0), 1.0)

# ---- moves
m.stance({'hips': dict(rot=(-3, 0, -6)), 'head': (7, 0, 8)})
plant(m)
m.clip('idle', 72, {0: {}, 12: both('ear', 0, 0, 0), 16: both('ear', -12, 14, 0), 20: both('ear', 0, 0, 0), 36: {'hips': dict(loc=(0, 0, -.03)), 'head': (4, 0, -3), 'lids': shut(0), 'tail': (0, 0, 14)}, 40: {'lids': shut(1)}, 44: {'lids': shut(0)}, 54: {'tail': (0, 0, -14)}, 72: {}}, loop=True)
D = 1.55
low = {'hips': dict(loc=(0, .24, -.09), rot=(6, 0, 0)), 'head': (26, 0, 0), 'lids': (14, 0, 0), **both('ear', 20, 0, 0)}
hit_ = {'hips': dict(loc=(0, -D, .07), rot=(-15, 0, 0)), 'head': (-34, 0, 0), **both('ear', -20, 0, 0), 'tail': (30, 0, 0)}
m.clip('attack', 62, {
    8: low, 14: merge(low, {'hips': dict(loc=(0, .27, -.10), rot=(7, 0, 0))}), 18: {'hips': dict(loc=(0, -.75, .12), rot=(8, 0, 0)), 'head': (34, 0, 0), **both('ear', 34, 0, 0)}, 22: {'hips': dict(loc=(0, -D + .05, -.07), rot=(8, 0, 0)), 'head': (30, 0, 0)},
    26: hit_, 34: merge(hit_, {'hips': dict(loc=(0, -D, .04), rot=(-11, 0, 0)), 'head': (-28, 0, 0)}), 40: {'hips': dict(loc=(0, -D, -.05)), 'head': (8, 0, 0)},
    47: {'hips': dict(loc=(0, -D * .5, .14), rot=(4, 0, 0)), 'head': (0, 0, 0)}, 54: {'hips': dict(loc=(0, 0, -.05)), 'head': (6, 0, 0), 'lids': (0, 0, 0)}},
       fx=[dict(bone='fx_burst', start=24, peak=34, hold=36, end=45), dict(bone='fx_ring', start=24, peak=32, hold=33, end=41)], hit=25, ik=gallop(D, .34, (14, 21), (40, 51)))
stand_ = lambda y: {'hips': dict(loc=(0, y, -.12), rot=(9, 0, 0)), 'head': (22, 0, 0), 'lids': (16, 0, 0), **both('ear', 26, 0, 0)}
m.clip('defend', 54, {8: stand_(0), 20: stand_(.10), 38: stand_(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=38, end=46)], guard=(8, 40))
m.clip('summon', 56, {0: {'hips': dict(loc=(0, 0, 3.4), rot=(-20, 0, 0)), 'lids': shut(1), 'head': (30, 0, 0)}, 10: {'hips': dict(loc=(0, 0, .05), rot=(0, 0, 0))}, 13: {'hips': dict(loc=(0, 0, -.20)), 'head': (34, 0, 0), 'lids': shut(1), **both('ear', 30, 0, 0), 'tail': (30, 0, 0)},
                      19: {'hips': dict(loc=(0, 0, .07)), 'head': (10, 0, 0), 'tail': (-10, 0, 0)}, 24: {'hips': dict(loc=(0, 0, -.02)), 'head': (18, 0, 0), 'lids': shut(1), **both('ear', 0, 0, 0)}, 30: {'head': (-24, 0, 0), 'lids': (-6, 0, 0), 'hips': dict(rot=(-5, 0, 0))}, 40: {'head': (-18, 0, 0), 'lids': (0, 0, 0)}},
       ik={k: {0: (0, 0, 3.4), 10: (0, 0, .05), 12: (0, 0, 0)} for k in FEET})
side = {'hips': dict(loc=(.14, 0, -.22), rot=(0, 84, 0)), 'head': (10, 12, 0), 'lids': shut(1), **both('fleg1', -26, 0, 0), **both('bleg1', 26, 0, 0), 'tail': dict(loc=(0, .30, 0), rot=(-50, 0, 0))}
loose(m, 'defeat', 48, {8: {'hips': dict(loc=(0, .08, .05), rot=(-10, -8, 0)), 'head': (-20, 0, 0)}, 21: side, 24: merge(side, {'hips': dict(loc=(.16, 0, -.17), rot=(0, 77, 0))}), 29: side, 48: side})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=36, pitch=12, zoom=1.25))
