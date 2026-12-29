"""Pulled Strings: a great hand of black lacquer stands up out of the floor, its fingers arch forward, and before its palm a small pale figure hangs on lines of violet light and dances as the fingers like.
    /opt/blender-venv/bin/python blender/props/relic_puppet.py     -> assets/props/relic_puppet.glb, relic_puppet_sheet.webp"""
from kit_puppet import *

m = Prop('relic_puppet', 'Pulled Strings', 6000, '#c86aff')
WR = V3(0, .265, .13)
HD, UPV = unit((0, .10, 1)), V3(0, 1, -.1)                   # it stands on its wrist, the palm looks to the front
m.bone('root', (0, 0, 0), (0, 0, .1))
m.bone('hand', (0, .245, .0), WR + HD * .3, 'root')
n0 = len(m.parts)
CU = [(14, 30, 36), (6, 28, 40), (8, 28, 40), (16, 32, 34), (2, 30, 34)]
TIP = long_hand(m, 'hand', WR, HD, UPV, 3.35, 15, side=1, lo=-.4, hi=1.5, curls=CU)
fg = m.parts.pop()                                          # the fingers get bones of their own
nf = len(fg.v) // 5
fg.v = fg.v + fg.normals() * .015                          # a little stronger than those of the deck's giants
W_ = np.zeros((6, len(fg.v)))
for i in range(5):
    c = slice(i * nf, (i + 1) * nf)
    z = fg.p0[c, 2]
    k = S(z / z.max(), .0, .30)
    a = fg.v[c][:9].mean(0)
    m.bone(f'f{i}', a, a + HD * .25, 'hand')
    W_[0, c], W_[i + 1, c] = 1 - k, k
m.own(fg, ['hand'] + [f'f{i}' for i in range(5)], W_)
m.add(lathe([(.235, -.12), (.225, .0), (.200, .10), (.17, .15), (0, .17)], 14, 2, sharp=60).scale(1, .62, 1).move(0, .25, 0).use('metal').brush(lambda t: iron(t, -.4, .5)), 'hand')
# the cuff: wine-dark cloth, thrown open on the floor
N = 29
cols = []
for u in np.linspace(0, 2 * np.pi, N):
    z = .5 + .5 * math.cos(u * 7)
    cols.append([V3(math.sin(u) * r * 1.18, .25 - math.cos(u) * r * .92, h) for r, h in ((.20, .13), (.27, .085), (.36 + .02 * z, .04 + .03 * z), (.43 + .09 * z, .012 + .02 * (1 - z)))])
g = loft(cols, res=1, cross=1, sharp=180)
k_ = len(g.v) // N
g.p0 = np.stack([np.repeat(np.linspace(0, 1, N), k_), np.tile(np.linspace(0, 1, k_), N), np.zeros(len(g.v))], 1)
if g.normals()[k_ * 4 + 2][2] < 0:
    g.f = [f[::-1] for f in g.f]
m.add(velvet(g).brush(lambda t: (t.paint('#7a1838').shade(.65, .5 - .5 * np.cos(t.x * 2 * np.pi * 7), '#22050f'), t.paint('#d09a44', S(t.y, .80, .84)))), 'root')

# ---- the small one: pale, no face, every limb hangs in its joint
O = V3(0, -.335, .05)
K = 1.36
J = {n: O + V3(*p) * K for n, p in dict(h=(.0, -.005, .455), n=(0, 0, .395), w=(0, 0, .26), sl=(.062, 0, .372), el=(.150, -.01, .345), al=(.205, -.03, .435), sr=(-.062, 0, .372), er=(-.150, -.01, .375), ar=(-.200, -.03, .470), hl=(.034, 0, .225), kl=(.085, -.045, .125), fl=(.062, .005, .012), hr=(-.034, 0, .225), kr=(-.050, -.030, .115), fr=(-.066, .012, .005)).items()}
m.bone('fig', J['w'], J['n'], 'root')
for q in ('l', 'r'):
    m.bone('arm' + q, J['s' + q], J['a' + q], 'fig')
    m.bone('leg' + q, J['h' + q], J['f' + q], 'fig')
def pale(t):
    t.paint('#d9cdb8').light(.5, S(t.n[:, 2], .1, .9), '#fff6e6').shade(.55, S(-t.n[:, 2], 0, .9), '#4a3450')
def join(*gs):
    g = gs[0]
    for q in gs[1:]:
        g = g + q
    return g
def limb(a, b, r):
    return tube([a, a * .55 + b * .45, b], [r * .8, r, r * .62], 7, 2, sharp=180)
k = K
m.add(join(tube([J['n'] + (0, 0, .015), J['n'] * .75 + J['w'] * .25, J['w'], O + V3(0, 0, .215) * k], np.array([.026, .072, .040, .056]) * k, 10, 3, sharp=180)).use('bone').brush(lambda t: (t.paint('#241a30').light(.5, S(t.n[:, 2], .1, .9), '#6a5a80'), t.paint('#c060ff', t.soft(.013 - np.abs(t.wx - O[0]) - .5 * np.abs(t.wz - J['n'][2] + .07)) * (t.n[:, 1] < 0)))), 'fig')
hd = lathe([(0, -.050), (.024, -.044), (.036, -.010), (.034, .022), (.018, .048), (0, .053)], 14, 2, sharp=180)
m.add(join(hd.scale(k * 1.38).move(*J['h'])).use('bone').brush(pale), 'fig')
for q in ('l', 'r'):
    m.add(join(limb(J['s' + q], J['e' + q], .027 * k), limb(J['e' + q], J['a' + q], .024 * k), ball(.029 * k, 7, 4).move(*J['e' + q]), ball(.029 * k, 7, 4).move(*J['a' + q])).use('bone').brush(pale), 'arm' + q)
    m.add(join(limb(J['h' + q], J['k' + q], .035 * k), limb(J['k' + q], J['f' + q], .029 * k), ball(.034 * k, 7, 4).move(*J['k' + q]), tube([J['f' + q] + (0, .012, .01), J['f' + q] + (0, -.02, .006), J['f' + q] + (0, -.06, -.004)], [.024 * k, .028 * k, .004], 7, 1, sharp=180)).use('bone').brush(pale), 'leg' + q)

# ---- four lines of light, each held by a finger and by a limb: they stretch with both
order = sorted(range(4), key=lambda i: TIP[i][0])
for i, (j, b) in zip(order, (('ar', 'armr'), ('h', 'fig'), ('h', 'fig'), ('al', 'arml'))):
    tip = TIP[i]
    e = J[j] + (((-.02 if i == order[1] else .02), 0, .053 * k * 1.38) if j == 'h' else (0, 0, .025))
    g = tube([tip, e], [.0190, .0085], 5, 1, cap='flat', sharp=180)
    q = g.p0[:, 2] / g.p0[:, 2].max()
    m.own(lit(g, '#d070ff'), [f'f{i}', b], np.stack([1 - q, q]))
    m.add(lit(ball(.046, 8, 5).move(*tip), '#f0c4ff'), f'f{i}')

# ---------------------------------------------------------------- clips
Z = (0, 0, 0)
def P_(root=0, hand=Z, fi=(0, 0, 0, 0, 0), fig=Z, loc=Z, al=Z, ar=Z, ll=Z, lr=Z, sc=1.):
    """fi: how far each finger bends down beyond its place, from the right of the picture's figure to the left, the thumb last."""
    P = {'root': dict(loc=(0, 0, root), scale=sc), 'hand': hand, 'fig': dict(rot=fig, loc=loc), 'arml': al, 'armr': ar, 'legl': ll, 'legr': lr}
    for i, a in zip(order + [4], fi):
        P[f'f{i}'] = (a, 0, 0)
    return P
m.stance({})
print('SIZE', np.round(np.min([p.v.min(0) for p in m.parts], 0), 2), np.round(np.max([p.v.max(0) for p in m.parts], 0), 2))
LIMP = dict(fig=(34, 0, 26), loc=(0, -.02, -.16), al=(0, 105, 0), ar=(0, -105, 0), ll=(-50, 0, 0), lr=(-40, 0, 0))
FIST = (40, 46, 46, 40, 34)
m.move('rise', 18, {0: P_(-1.55, fi=FIST, sc=.02, **LIMP), 1: P_(-1.50, fi=FIST, **LIMP), 7: P_(-.06, (8, 0, 0), FIST, **LIMP), 9: P_(.03, (6, 0, 0), FIST, **LIMP),
                    13: P_(0, (-8, 0, 0), (-16, -14, -14, -16, -12), (-4, 0, -18), (0, 0, .12), (0, -26, 0), (0, 26, 0), (18, 0, 0), (24, 0, 0)), 18: P_()}, step=1)
A = 120
m.move('idle', A, {0: P_(), 15: P_(0, (1, 0, 2), (10, 2, -6, -12, 3), (0, 5, 10), (.012, 0, .02), (0, -30, 0), (0, -20, 0), (-24, 0, 0), (10, 0, 0)), 30: P_(0, (0, 1, 4), (0, 6, 2, -4, 0), (0, 7, 20), (.02, 0, .0), (0, -10, 0), (0, -4, 0), (6, 0, 0), (-8, 0, 0)),
                  45: P_(0, (1, 0, 2), (-8, 0, 6, 8, 3), (0, 2, 8), (.01, 0, .03), (0, 16, 0), (0, 22, 0), (4, 0, 0), (-22, 0, 0)), 60: P_(), 75: P_(0, (1, 0, -2), (-12, -6, 2, 10, 3), (0, -5, -10), (-.012, 0, .02), (0, 20, 0), (0, 30, 0), (10, 0, 0), (-24, 0, 0)),
                  90: P_(0, (0, -1, -4), (-4, 2, 6, 0, 0), (0, -7, -20), (-.02, 0, 0), (0, 4, 0), (0, 10, 0), (-8, 0, 0), (6, 0, 0)), 105: P_(0, (1, 0, -2), (8, 6, 0, -8, 3), (0, -2, -8), (-.01, 0, .03), (0, -22, 0), (0, -16, 0), (-22, 0, 0), (4, 0, 0)), A: P_()}, loop=True)
# the yank: the fingers snatch, and the small one is whirled right round
W = {0: P_(), 3: P_(0, (6, 0, 0), (20, 22, 22, 20, 16), (8, 0, -24), (0, 0, -.04), Z, Z, (-14, 0, 0), (-14, 0, 0))}
for f, a, z in ((6, 60, .10), (8, 150, .15), (10, 240, .16), (12, 320, .12), (14, 375, .05)):
    W[f] = P_(0, (-9, 0, 5), (-20, -18, -18, -20, -14), (-6, 0, a), (0, 0, z), (0, 42, 0), (0, -42, 0), (-14, -26, 0), (-8, 26, 0))
W[18] = P_(0, (2, 0, -1), (5, 4, 4, 5, 2), (4, 0, 352), (0, 0, -.02))
W[24] = P_(fig=(0, 0, 360))
m.move('work', 24, W)
if __name__ == '__main__':
    ship(m, 512, [('rise', 8), ('idle', 0), ('work', 8), ('work', 12)], 90, '0,-.05,.50', 2.7)
