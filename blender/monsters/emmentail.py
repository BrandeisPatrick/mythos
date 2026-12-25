"""Emmentail: a wedge of holey cheese that is a mouse. The point is the snout, the rind is the back, and it charges point first."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('emmentail', 'Emmentail, Thief of the Cellar', deck='Kitchen', role='normal', attribute='WIND', type='Beast', level=3,
            atk=1300, defense=900, accent='#ff6a4d', range='melee', reach=3.0,
            lore='The cheese was left alone with the mouse for a hundred years. When the cellar was opened there was only one of them, and it would not say which.')
F, B = ((.27, -.34, .40), (.37, -.42, .24), (.36, -.38, .115)), ((.40, .34, .40), (.54, .28, .25), (.52, .40, .115))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .1, .42), (0, .1, .7), 'root')
quad_bones(m, F, B)
EY = np.array((.225, -.45, .885))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'hips')
m.bone('ear.L', (.32, .02, .98), (.48, .02, 1.25), 'hips')
m.chain('tail', [(0, .62, .52), (.02, .92, .50), (.05, 1.18, .66), (.04, 1.30, .98), (-.02, 1.22, 1.28)], 'hips')
m.mirror_bones()
m.bone('fx_burst', (0, -2.6, .6), (0, -2.6, .9), 'root')
m.bone('fx_ward', (0, -1.35, .8), (0, -1.35, 1.1), 'root')

# the wedge
H0, Z0 = .60, .34
o = even(np.array(spline(np.array([(0, -.98), (.09, -.93), (.20, -.68), (.36, -.24), (.50, .16), (.60, .46), (.59, .56), (.42, .63), (0, .67), (-.42, .63), (-.59, .56), (-.60, .46), (-.50, .16), (-.36, -.24), (-.20, -.68), (-.09, -.93), (0, -.98)]), 6))[:-1], 72)
TOP = lambda y: np.interp(y, [-1.0, -.6, .1, .7], [.50, .62, .72, .76])              # height of the wedge above its floor
BOT = lambda y: np.interp(y, [-1.0, -.5, .1, .7], [.16, .05, 0, 0])
w = cutlet(o, 1., .10, 4)
w.v[:, 2] = BOT(w.v[:, 1]) + w.v[:, 2] * (TOP(w.v[:, 1]) - BOT(w.v[:, 1]))
HOLES = [(.16, .30, .80, .165), (-.24, .02, .76, .115), (.05, -.30, .73, .085), (-.27, .44, .84, .10), (.62, .22, .30, .150), (-.60, .16, .40, .125), (.47, -.08, .14, .085), (-.42, -.18, .16, .100), (.70, .50, .62, .10), (-.66, .52, .14, .10)]
w = carve(w, HOLES, *((.012, 60000, 14) if '--art' in sys.argv else (.019, 5900, 6)))     # its card is painted from a finer mesh: run with --art --out=build/emm, then copy the picture


def emmental(t):
    up = t.n[:, 2]
    k = (t.z - .0) / .75
    t.paint(t.ramp(k + up * .18, [(-.15, '#e88f1c'), (.3, '#ffb827'), (.75, CHEESE), (1.15, '#ffe07a')]))
    t.light(.22, smoothstep(t.noise(.28, 3, 2), .1, .9), '#fff0a8')
    for x, y, z, r in HOLES:                                                     # the holes: smooth, deep amber, their rim lit
        d = np.sqrt((t.x - x) ** 2 + (t.y - y) ** 2 + (t.z - z) ** 2) - r
        i = t.soft(.010 - np.abs(d), .006) * smoothstep(-((t.n[:, 0] * (t.x - x) + t.n[:, 1] * (t.y - y) + t.n[:, 2] * (t.z - z)) / r), .1, .4)
        t.paint(t.ramp((t.z - z) / r + (up * .4), [(-1, '#e08a18'), (0, '#c96a14'), (.8, '#9c4410')]), i * .9)
        t.light(.45, t.soft(.030 - np.abs(d - .014), .012) * (1 - i), '#fff3b0')
    a, _ = t.spots(.15, .020, 6, vary=.65, jitter=.9)
    t.shade(.55, a, '#b8560f').raise_(-.010, a)
    rind = t.soft(t.n[:, 1] - .62, .10) * t.soft(t.y - .40, .02)
    t.paint(t.ramp(t.z / .75, [(0, '#a8561c'), (.6, '#d07a2a'), (1, '#e8a04a')]), rind)
    t.shade(.25, t.stripes(t.z, .13, .16, .01, .2, 2, .008) * rind, '#7a3414')
    f = t.soft(-t.y - .60, .03)                                                   # the snout: rosy, a mouth, the nose is a ball of its own
    s = smoothstep(np.abs(t.n[:, 0]), .2, .5)
    l = t.band(t.z, .235 + .42 * (t.y + .96), .026, .004) * t.soft(-t.y - .62, .03) * t.soft(.6 - np.abs(up), .1)
    t.paint('#8a2a14', l).raise_(-.010, l)
    # the cloth round the middle, over the holes
    v = t.y - .02 * np.cos(t.x * 5)
    u = np.where(np.abs(up) > .6, t.x, t.z)
    sash(t, u + .035, v, .06 - .30, .155, .062, 1.)
    t.shade(.35, t.hollow, '#b0501c')


PL = lambda g: g.move(0, 0, Z0)
m.add(PL(satin(w, emmental)), 'hips')
m.add(knot(.115).rot(0, 0, 90).move(.36, -.24, Z0 + .50), 'hips')
m.add(wet(ball((.088, .075, .07), 18, 12).move(0, -.985, Z0 + .38), lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#b8323a'), (.2, CORAL), (1, '#ffb09a')])))), 'hips')
tt = [plate([(-.036, .02), (.036, .02), (.034, -.10), (-.030, -.105)], .03, .012, 2, 3, 180).move(x, -.925, Z0 + .20) for x in (-.036, .036)]
m.add(satin(join(tt), lambda t: t.paint(t.ramp(t.wz, [(.42, '#f2d6ac'), (.55, CREAM)]))), 'hips')
eye(m, 'hips', 'lids', EY, .125, (.42, -1, -.03), 20, lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#e8921c'), (0, '#ffb827'), (1, '#ffd95e')])), t.shade(.3, t.hollow, '#b0501c')), open_=30)


# ears: two thin slices cut from the same cheese, rind and all, each with a bite out of its rim
def ear(t):
    q = np.hypot(t.x / .84, t.z)
    t.paint(t.ramp(t.z, [(-.25, '#ffb827'), (.2, '#ffdc6a')]))
    inn = smoothstep(-t.n[:, 1], .2, .5) * t.soft(.150 - q, .012)
    t.paint(t.ramp(q / .150, [(0, LIGHT), (1, CORAL)]), inn).shade(.35, inn * smoothstep(t.z, -.12, .10) * smoothstep(q, .06, .15), WINE)
    t.paint('#c8722a', t.soft(np.hypot(t.x / .84, t.z) - .222, .008))


er = lathe([(0, -.030), (.10, -.032), (.19, -.020), (.238, .004), (.245, .026), (.225, .040), (.16, .030), (0, .020)], 40, 1, 180).rot(90, 0, 0)
q_ = np.arctan2(er.v[:, 2], er.v[:, 0])
er.v *= (.84, 1, 1)
er.p0 = er.v.copy()
bite = .30 * np.exp(-((q_ - .55) / .24) ** 2) * smoothstep(np.hypot(er.v[:, 0] / .84, er.v[:, 2]), .12, .22)
er.v[:, [0, 2]] *= (1 - bite)[:, None]
m.add(satin(er, ear).rot(-14, 30, 0).rot(0, 0, 16).move(.42, .07, 1.225), 'ear.L', mirror=True)
quad(m, F, B, (.10, .125, .095, .072), .125, 3, (8, 16), 0, .75, long=1.5)
m.add(satin(tube([(0, .55, .50), (0, .70, .49), (.02, .92, .50), (.05, 1.16, .64), (.05, 1.30, .94), (-.02, 1.22, 1.28), (-.09, 1.10, 1.38)], [.095, .085, .068, .055, .046, .036, 0], 14, 6, sharp=180), skin_(.2, 1.5)), bones=['tail1', 'tail2', 'tail3', 'tail4'], power=5)

crumbs(m, 'fx_burst', (0, -2.6, .6), 12, .9, .075, (CHEESE, '#ffe07a', '#e8921c'), .8)
napkin(m, 'fx_ward', (0, -1.35, .8), .85)

# ---- moves
m.stance({'hips': dict(loc=(0, 0, .0), rot=(-3, 0, -6)), 'tail1': (0, 0, 8), 'tail2': (0, 0, 8)})
plant(m)
W = [dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='z', amp=10, lag=.1)]
m.clip('idle', 60, {0: {}, 10: both('ear', 0, 0, 0), 14: both('ear', -14, 6, 0), 18: both('ear', 0, 0, 0), 30: {'hips': dict(loc=(0, 0, -.025), rot=(2, 0, 0)), 'lids': shut(0)}, 33: {'lids': shut(1)}, 36: {'lids': shut(0)}, 60: {}}, loop=True, wave=W)
D = 1.75
E_ = both('ear', 38, 0, 0)
stab = {'hips': dict(loc=(0, -D, -.03), rot=(9, 0, 0)), **E_, 'tail1': (-18, 0, 0), 'tail2': (-20, 0, 0), 'tail3': (-30, 0, 0)}
m.clip('attack', 56, {
    9: {'hips': dict(loc=(0, .26, -.10), rot=(-7, 0, 0)), **both('ear', 24, 0, 0), 'lids': (16, 0, 0), 'tail1': (16, 0, 0)}, 12: {'hips': dict(loc=(0, .28, -.11), rot=(-8, 0, 0))},
    15: {'hips': dict(loc=(0, -.70, .22), rot=(-10, 0, 0)), **both('ear', 44, 0, 0)}, 19: stab, 23: merge(stab, {'hips': dict(loc=(0, -D + .06, .02), rot=(5, 0, 0))}), 29: merge(stab, {'hips': dict(loc=(0, -D, -.05), rot=(0, 0, 0))}),
    36: {'hips': dict(loc=(0, -D * .5, .20), rot=(8, 0, 0)), **both('ear', -16, 0, 0), 'tail1': (10, 0, 0)}, 43: {'hips': dict(loc=(0, 0, -.06), rot=(-4, 0, 0)), **both('ear', 10, 0, 0), 'lids': (0, 0, 0)}},
       fx=[dict(bone='fx_burst', start=18, peak=27, hold=29, end=37)], hit=19, ik=gallop(D, .42, (11, 18), (30, 40)))
crouch = lambda y: {'hips': dict(loc=(0, y, -.15), rot=(6, 0, 10)), **both('ear', 46, 0, 0), 'lids': (18, 0, 0), 'tail1': (14, 0, 30), 'tail2': (0, 0, 40)}
m.clip('defend', 52, {8: crouch(0), 20: crouch(.08), 37: crouch(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=37, end=45)], guard=(8, 39), wave=W)
m.clip('summon', 54, {0: {'hips': dict(loc=(0, .1, 3.2), rot=(70, 0, 40)), 'lids': shut(1), **both('ear', 50, 0, 0)}, 10: {'hips': dict(loc=(0, 0, .06), rot=(0, 0, 4)), **both('ear', -10, 0, 0)}, 13: {'hips': dict(loc=(0, 0, -.17)), **both('ear', 40, 0, 0), 'lids': shut(1)},
                      19: {'hips': dict(loc=(0, 0, .16), rot=(-6, 0, 0)), **both('ear', -14, 0, 0)}, 25: {'hips': dict(loc=(0, 0, -.05)), **both('ear', 16, 0, 0), 'lids': shut(1)}, 30: {'lids': (-6, 0, 0), **both('ear', -6, 0, 0)}, 38: {'lids': (0, 0, 0)}},
       ik={k: {0: (0, .1, 3.2), 10: (0, 0, .05), 12: (0, 0, 0), 15: (0, 0, 0), 19: (0, 0, .14), 23: (0, 0, 0)} for k in FEET}, wave=W)
side = {'hips': dict(loc=(.10, 0, .02), rot=(0, 86, 8)), 'lids': shut(1), **both('ear', 30, 10, 0), **both('fleg1', -20, 0, 0), **both('bleg1', 20, 0, 0), 'tail1': (-20, 0, 20), 'tail3': (-30, 0, 0)}
loose(m, 'defeat', 46, {7: {'hips': dict(loc=(0, .1, .10), rot=(-14, -6, 0)), **both('ear', -20, 0, 0)}, 19: side, 22: merge(side, {'hips': dict(loc=(.12, 0, .06), rot=(0, 80, 8))}), 27: side, 46: side})

if __name__ == '__main__':
    if '--art' in sys.argv:                                                      # rounding the mesh once more would tear the paint along its seams
        import battle
        battle.soften = lambda *a, **k: None
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=14, zoom=1.2))
