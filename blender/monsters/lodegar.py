"""Lodegar, the Running Blade: a sighthound of dark steel in full gallop. Brow, neck, back and tail are one single edge, forged in one piece; it cuts by running past."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('lodegar', 'Lodegar, the Running Blade', centre=(0, .15, 1.15), level=4, atk=1800, defense=1200, attribute='EARTH', range='melee', reach=4.4,
          lore='It was forged in one piece, from the brow to the tip of the tail, and it has not stood still since. Those it has passed notice it only when the wind follows.')
m.info['type'] = 'Magnetic Beast'
R3 = 4.4
m.bone('hips', (0, .45, 1.30), (0, .85, 1.22), 'rig')
m.bone('chest', (0, .20, 1.33), (0, -.45, 1.27), 'hips')
m.bone('neck', (0, -.58, 1.34), (0, -.98, 1.60), 'chest')
m.bone('head', (0, -1.02, 1.62), (0, -1.60, 1.52), 'neck')
m.bone('jaw', (0, -1.16, 1.55), (0, -1.60, 1.47), 'head')
TW = [A(0, .92, 1.24), A(0, 1.30, 1.12), A(0, 1.70, 1.02), A(0, 2.10, 1.02), A(0, 2.52, 1.16)]
tail = m.chain('tail', TW, 'hips')
# the legs at full stretch: the left fore leg leads, the right hind leg trails
F = {'.L': [A(.13, -.50, 1.12), A(.155, -.80, .90), A(.145, -1.30, .86), A(.14, -1.56, .90)], '.R': [A(.13, -.50, 1.12), A(.155, -.72, .84), A(.145, -1.16, .66), A(.14, -1.42, .66)]}
B_ = {'.L': [A(.13, .78, 1.14), A(.175, .92, .80), A(.15, 1.38, .72), A(.14, 1.66, .44)], '.R': [A(.13, .78, 1.14), A(.175, 1.02, .82), A(.15, 1.50, .84), A(.14, 1.84, .62)]}
LG = {}
for q, s in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    for n, W, par in (('f', F[s], 'chest'), ('h', B_[s], 'hips')):
        w = [p * f for p in W]
        for i, k in enumerate('ulp'):
            m.bone(n + k + s, w[i], w[i + 1], par if i == 0 else n + 'ul'[i - 1] + s)
        LG[n + s] = w

# ================================================================ the body, one skin: deep keel of a chest, a waist like a wasp, long dry legs
L = {'chest': [[(0, .16, 1.32, .095, .125), (0, -.10, 1.24, .150, .215), (0, -.36, 1.19, .165, .255), (0, -.56, 1.24, .130, .190)], [(0, .05, 1.42, .06, .05), (0, -.55, 1.44, .06, .05)]],
     'hips': [[(0, .20, 1.33, .095, .115), (0, .50, 1.29, .115, .125), (0, .78, 1.22, .135, .150), (0, .93, 1.22, .070, .080)]],
     'neck': [[(0, -.58, 1.33, .100, .150), (0, -.80, 1.48, .075, .105), (0, -1.00, 1.60, .070, .085)]]}
for s in ('.L', '.R'):
    w, h, q = LG['f' + s], LG['h' + s], (1 if s == '.L' else -1)
    L['fu' + s] = [[(*(w[0] + A(0, .02, .04)), .075, .125), (*((w[0] + w[1]) / 2), .070, .100), (*w[1], .046, .056)]]
    L['fl' + s] = [[(*w[1], .046, .054), (*(w[1] * .6 + w[2] * .4), .044, .050), (*w[2], .031, .034)]]
    L['fp' + s] = [[(*w[2], .031, .033), (*(w[2] * .4 + w[3] * .6), .036, .030), (*w[3], .042, .028)]]
    L['hu' + s] = [[(*(h[0] + A(0, .0, .02)), .085, .165), (*((h[0] + h[1]) / 2), .088, .145), (*h[1], .055, .072)]]
    L['hl' + s] = [[(*h[1], .052, .068), (*(h[1] * .65 + h[2] * .35), .052, .064), (*h[2], .028, .034)]]
    L['hp' + s] = [[(*h[2], .030, .036), (*(h[2] * .4 + h[3] * .6), .030, .032), (*h[3], .043, .030)]]
g = melted(L, .021, 3, 13500, .07)


def hide(t):
    x, y, z, n = np.abs(t.wx), t.wy, t.wz, t.n
    steel(t)
    trunk = t.soft(.20 - x, .02) * t.soft(z - .93) * t.soft(1.02 - y) * t.soft(y + 1.05)
    # long joints that follow the run: along the ribs, over the haunch, down the neck
    side = smoothstep(np.abs(n[:, 0]), .25, .5)
    c1 = z - np.interp(y, [-1.05, -.6, -.3, .1, .45, .8, 1.0], [1.55, 1.27, 1.22, 1.30, 1.31, 1.25, 1.24])
    groove(t, c1, .009, True, on=trunk * side)
    for k in range(5):                                                       # five gills of light between the ribs: the core shows through
        yy = -.42 + k * .105
        d = np.abs(y - yy - (z - 1.15) * .55); on_ = t.soft(z - 1.05 - k * .012) * t.soft(1.195 - z) * side * trunk
        t.paint('#04070e', t.soft(.022 - d) * on_).raise_(-.008, t.soft(.022 - d) * on_); t.paint(CYAN, t.soft(.010 - d) * on_)
    belly = smoothstep(-n[:, 2], .35, .55) * trunk
    t.paint(t.ramp(n[:, 2], [(-1, '#22344f'), (0, '#4c6a8d'), (1, '#93abc5')]), belly)
    for s in ('.L', '.R'):
        on_s = t.soft(t.wx * (1 if s == '.L' else -1))
        p = np.stack([t.wx, t.wy, t.wz], 1)
        for n_, a, b, ks in (('f', 0, 1, (.20,)), ('f', 1, 2, (.06, .40)), ('h', 0, 1, (.24,)), ('h', 1, 2, (.10, .42)), ('f', 2, 3, (.05,)), ('h', 2, 3, (.06,))):
            w = LG[n_ + s]; d = unit(w[b] - w[a]); u = (p - w[a]) @ d; r = np.linalg.norm(p - w[a] - np.outer(u, d), axis=1)
            near = t.soft(.135 - r) * on_s * t.soft(u + .02) * t.soft(np.linalg.norm(w[b] - w[a]) + .02 - u) * (1 - trunk * .0)
            if (a, b) == (1, 2):                                             # shins in ivory
                t.paint(t.ramp(n[:, 2], IVORY), near * t.soft(u - ks[0]) * t.soft(ks[1] - u) * t.soft(.09 - r))
            for k in ks:
                groove(t, u - k, .008, on=near * t.soft(.12 - r))


m.add(g.brush(hide))
# toes: three short claws on every foot
for n_ in ('f', 'h'):
    for s in ('.L', '.R'):
        w = LG[n_ + s]; d = unit(w[3] - w[2])
        for a in (-1, 0, 1):
            c0 = w[3] + d * .012 + A(a * .026, 0, 0)
            dn = np.cross((1, 0, 0), d); dn = dn if dn[2] < 0 else -dn
            m.put(tube([c0, c0 + d * .045 + dn * .004, c0 + d * .085 + dn * .030], [.017, .014, 0], sides=8, res=3, sharp=60).use('bone').surface('smooth').paint('#eef2f4'), n_ + 'p' + s, art=lambda t: t.paint(t.ramp(t.n[:, 2] + .3, IVORY)))

# ================================================================ the edge: one blade from the brow over neck and back to the tip of the tail
WAY = [A(0, -1.03, 1.655), A(0, -.80, 1.555), A(0, -.52, 1.440), A(0, -.10, 1.425), A(0, .40, 1.395), A(0, .90, 1.275), *TW[1:]]
CH = [(.03, .03), (.06, .135), (.07, .190), (.07, .165), (.07, .145), (.07, .140), (.060, .130), (.075, .140), (.080, .140), (.004, .015)]
TH = [.030, .050, .055, .055, .055, .055, .058, .048, .036, .006]
g = wing(WAY, CH, TH, up=(1, 0, 0), along=(0, 0, 1), tip=.0, N=110, K=8, power=1.0)
D_ = spline(WAY, 24); d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D_, axis=0), axis=1))]
yw = lambda s: np.interp(s, d_, D_[:, 1])                                    # way along the blade -> where it lies on the hound
LB = d_[-1]


def edge(t):
    s = np.clip(t.x / LB, 0, 1)
    ch = np.interp(t.x, np.linspace(0, LB, len(CH)), [c[1] for c in CH])
    up_ = t.y / np.maximum(ch, .01)
    t.paint(t.ramp(up_ + .25 * t.n[:, 2], [(-.6, '#17263d'), (.10, '#3b5a82'), (.45, '#aebdd0'), (.8, '#eef0ee'), (1.1, '#ffffff')]))
    t.paint('#050912', t.soft(.006 - np.abs(t.y - ch * .34))); t.paint(CYAN, t.soft(.0045 - np.abs(t.y - ch * .34)) * t.soft(t.x - .25) * t.soft(LB - .12 - t.x))
    groove(t, t.y - ch * .72, .004)


s_ = g._p0()[:, 0] if callable(getattr(g, '_p0', None)) else g.p0[:, 0]
yv = yw(s_)
K_ = [('head', -1.12), ('neck', -.82), ('chest', -.30), ('hips', .55), ('tail1', 1.12), ('tail2', 1.50), ('tail3', 1.90), ('tail4', 2.30)]
W = {}
for i, (b, c) in enumerate(K_):
    lo, hi = (K_[i - 1][1] if i else -9), (K_[i + 1][1] if i + 1 < len(K_) else 9)
    k = np.clip(np.where(yv < c, (yv - lo) / (c - lo), (hi - yv) / (hi - c)), 0, 1)
    if i == 0:
        k = np.where(yv < c, 1, k)
    if i == len(K_) - 1:
        k = np.where(yv > c, 1, k)
    W[b] = k * k * (3 - 2 * k)
m.mix(plain_(g), edge, **W)

# ================================================================ the head: a needle, one narrow slit of light, ears laid back like two small blades
HB = A(0, -1.02, 1.62)
g = melted({'head': [[(0, -.99, 1.625, .070, .075), (0, -1.12, 1.625, .080, .078), (0, -1.28, 1.590, .060, .058), (0, -1.50, 1.548, .042, .040), (0, -1.70, 1.518, .030, .028)],
                     [(.050, -1.14, 1.665, .022, .016), (.040, -1.32, 1.625, .018, .013)], [(-.050, -1.14, 1.665, .022, .016), (-.040, -1.32, 1.625, .018, .013)]]}, .0125, 2, 3600)


def skull(t):
    x, y, z, n = np.abs(t.wx), t.wy, t.wz, t.n
    steel(t)
    w = np.interp(y, [-1.72, -1.45, -1.10, -.95], [.010, .014, .030, .024]); up_ = smoothstep(n[:, 2], .2, .4)
    t.paint(t.ramp(n[:, 2], IVORY), t.soft(w - x) * up_); groove(t, w - x, .005, on=up_)
    t.paint('#04070e', t.soft(.028 - np.hypot((y + 1.215) * .5, z - 1.618)) * smoothstep(np.abs(n[:, 0]), .3, .6))
    groove(t, z - np.interp(y, [-1.72, -1.2, -1.0], [1.500, 1.555, 1.585]), .005, on=smoothstep(np.abs(n[:, 0]), .1, .3))
    t.paint('#04070e', t.soft(.022 - np.hypot(y + 1.722, z - 1.525)))
    groove(t, y + 1.07 - (z - 1.6) * .5, .006, on=1 - t.soft(w - x))


m.put(plain_(g), 'head', art=skull)
g = pebble([(0, -1.10, 1.550), (0, -1.30, 1.522), (0, -1.50, 1.500), (0, -1.655, 1.488)], [(.045, .026), (.040, .022), (.030, .017), (.020, .012)], 2.4, 16, 5)
m.put(plain_(g), 'jaw', art=lambda t: steel(t, GUNMETAL))
m.bone('fx_eye', (0, -1.2, 1.62), (0, -1.3, 1.62), 'head'); m.links['fx_eye'] = None
for q in (1, -1):
    m.add(egg((.036, .008, .0085), seg=14, rings=8).rot(0, -10 * q, 0).aim((q * .073, -1.215, 1.618), (0, .22, 1), (q * .95, -.25, .1)).use(LIGHT).paint('#dffbff'), 'fx_eye')
    g = wing([(q * .045, -1.06, 1.680), (q * .085, -.93, 1.715), (q * .110, -.72, 1.700)], [(.030, .035), (.030, .035), (.004, .006)], [.020, .016, .004], up=(q * .8, 0, .6), along=(0, .3, -1), tip=.1, root=.2, N=18, K=6)
    m.put(plain_(g), 'head', art=lambda t: (steel(t), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - .22))))

# ================================================================ the cut it leaves in the air, and the wind behind it
def streak(name, pts, h, th, c, al, y0):
    m.bone('fx_' + name, (0, y0, 1.35), (0, y0 - .4, 1.35), 'root')
    for k, col, a in ((1., c, al * .45), (.42, '#effcff', al)):
        g = wing(pts, [(p * h * k, p * h * k) for p in (.05, .6, 1, .8, .02)], th, up=(1, 0, 0), along=(0, 0, 1), tip=0, N=40, K=5).paint(col)
        g.col[:, 3] = a
        m.add(g.use('fx'), 'fx_' + name)


streak('cut', [(0, 1.6, 1.42), (0, -.4, 1.46), (0, -2.6, 1.40), (0, -4.6, 1.28), (0, -6.6, 1.10)], .20, .016, CYAN, .95, -4.4)
for q in (1, -1):
    streak('w' + 'LR'[q < 0], [(q * .45, 2.9, .75), (q * .42, 1.9, .80), (q * .38, .9, .85), (q * .34, 0, .85), (q * .32, -.8, .82)], .030, .010, CYAN, .55, 2.9)
m.halo('hit0', (0, -R3, 1.30), .85, d=(.35, -1, .1), c=CYAN, disc=.30); m.halo('hit1', (0, -R3, 1.30), 1.5, d=(.35, -1, .1), c=CYAN, w=.05, a=.6)
m.bubble((2.0, 1.75, 1.45), (0, -.05, 1.15))

# ================================================================ moves: at rest it runs, slowly, a hand above the floor
m.stance({'rig': dict(loc=(0, 0, 0))})
def pose(g, z=0, y=0, pitch=0, hd=0, jaw=0, lead=0):
    """g: 0 at full stretch, 1 gathered under the body, a little over 1 or below 0 is allowed; lead: how far the pairs are apart."""
    p = {'hips': dict(loc=(0, y, z), rot=(pitch - 13 * g, 0, 0)), 'chest': (26 * g, 0, 0), 'neck': (-12 * g, 0, 0), 'head': (4 * g + hd, 0, 0), 'jaw': (jaw, 0, 0), 'tail1': (-14 * g, 0, 0), 'tail2': (-8 * g, 0, 0)}
    for s, d in (('.L', lead), ('.R', -lead)):
        p |= {'fu' + s: (66 * g + d, 0, 0), 'fl' + s: (26 * g + d, 0, 0), 'fp' + s: (34 * g, 0, 0), 'hu' + s: (-78 * g + d, 0, 0), 'hl' + s: (-6 * g - d, 0, 0), 'hp' + s: (-26 * g, 0, 0)}
    return p


wag = lambda a, n=1: [dict(bones=tail, axis='x', amp=a, cycles=n, lag=.12), dict(bones=tail[1:], axis='z', amp=a * .7, cycles=n, lag=.12, phase=.25)]
m.play('idle', 56, {14: pose(.62, .22, 0, 2, 0, 0, 7), 28: pose(1.0, .18, 0, 0, 2, 3, 0), 42: pose(.42, .22, 0, -3, 0, 0, -7)}, wave=wag(3), loop=True, light={28: 1.15}, fxk={'wL': {0: .55, 28: 1., 56: .55}, 'wR': {0: 1., 28: .55, 56: 1.}})
Y = -R3
m.play('attack', 70, {
    12: pose(1.05, .20, .55, 4, -4, 0), 18: pose(1.15, -.06, .75, 6, -6, 0),
    23: add_pose(pose(-.10, .30, -1.2, 0, 0, 18), {'rig': dict(rot=(0, 10, 0))}), 28: add_pose(pose(-.14, .10, Y + .2, 2, 4, 26), {'rig': dict(rot=(0, 24, 0))}),
    33: add_pose(pose(.15, .12, Y - 1.1, 0, 0, 4), {'rig': dict(rot=(0, 10, 0))}), 42: pose(1.0, .20, Y - .5, 0, 0, 0), 52: pose(.25, .28, -1.9, 0, 0, 0, 5), 61: pose(.8, .24, -.4, 0, 0, 0)},
    fxk={'cut': {22: 0, 23: (1, .15, 1), 30: (1, 1.1, 1), 38: (.8, 1.1, .8), 47: (.02, 1.1, .02), 48: 0}, 'hit0': {27: 0, 31: 1, 38: 1.2, 45: 0}, 'hit1': {28: 0, 36: 1, 44: 1.15, 50: 0}, 'wL': {0: .55, 10: 0, 58: 0, 70: .55}, 'wR': {0: 1., 10: 0, 58: 0, 70: 1.}},
    light={18: 1.4, 28: 1.8, 45: 1.}, hit=28, wave=wag(3))
G = add_pose(pose(.72, .19, .15, 0, 6, 0), {'rig': dict(rot=(0, 0, 58)), 'neck': (-6, 0, -26), 'head': (0, 0, -24)})
m.play('defend', 64, {10: G, 43: G}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}, 'wL': {0: .55, 8: 0, 50: 0, 64: .55}, 'wR': {0: 1., 8: 0, 50: 0, 64: 1.}}, guard=(9, 43), light={10: 1.4, 43: 1.3}, wave=wag(3))
m.play('summon', 62, {0: add_pose(pose(-.1), {'rig': dict(loc=(0, 9.5, .3))}), 8: add_pose(pose(1.0), {'rig': dict(loc=(0, 6.6, .3))}), 16: add_pose(pose(-.1), {'rig': dict(loc=(0, 3.4, .25))}), 24: add_pose(pose(1.05), {'rig': dict(loc=(0, .7, .30))}),
                      31: add_pose(pose(.6, .28, -.45, 6, 0), {'rig': dict(loc=(0, 0, 0))}), 42: pose(.5, .24, -.1, -10, -8, 26, 6), 50: pose(.4, .20, -.05, -7, -6, 20, 6)},
       fxk={'wL': {0: 0, 13: 0, 19: 1.6, 26: 1.4, 34: 0, 48: 0, 62: .55}, 'wR': {0: 0, 13: 0, 19: 1.6, 26: 1.4, 34: 0, 48: 0, 62: 1.}}, light={24: 1.4, 42: 1.7}, wave=wag(4))
lie = add_pose(pose(0, -.78, -.35, 0, 0, 4), {'neck': (30, 0, 6), 'head': (-10, 0, 6), 'fu.L': (-2, 0, 0), 'fu.R': (-12, 0, 0), 'hu.L': (34, 0, 0), 'hu.R': (24, 0, 0), 'tail1': (4, 0, 0), 'tail3': (-4, 0, 0)})
m.play('defeat', 50, {0: {}, 8: pose(.5, .26, 0, -6, -10, 26), 17: pose(.42, .16, -.15, 6, 4, 10), 27: add_pose(lie, {'hips': dict(loc=(0, .1, .05))}), 32: lie, 38: lie, 50: lie}, light={7: 1.3, 12: .4, 15: 0, 50: 0}, fxk={'wL': {0: .55, 10: 0, 50: 0}, 'wR': {0: 1., 10: 0, 50: 0}})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=0, yaw=34, pitch=0, zoom=1.19, fov=42, shift=(-.115, .03)))
