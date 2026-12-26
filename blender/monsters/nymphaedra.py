"""Nymphaedra, Crown of the Black Pond: a black water lily that opens like a crown of jaws. Two rows of ivory fangs stand round one cold light, and the long claws of something
that lives inside feel for the rim. It opens to strike and shuts like a trap."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('nymphaedra', 'Nymphaedra, Crown of the Black Pond', deck='Garden', role='small', attribute='WATER', type='Plant', level=3, atk=1000, defense=2100, accent='#38e8c0',
            range='melee', reach=3.2, lore='Every morning the light in the pond is a little nearer to the gate.')
m.bone('root', (0, 0, 0), (0, 0, .15))
m.bone('pad', (0, 0, .12), (0, 0, .30), 'root')
FC = A_(0, 0, .24)
m.bone('flower', FC, FC + UP * .4, 'root')
A = Actor(m, arms=(), legs=())
GLOW = '#2fe0b8'


def padp(t):
    r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z); u = np.abs((a * 19 / (2 * pi) + .5) % 1 - .5) * r; up = t.soft(t.y, .05)
    t.paint(t.ramp(r, [(0, '#1f6a5a'), (.7, '#0c3230'), (1.5, '#071a20')])).shade(.3, smoothstep(t.noise(.12, 4, 2), .1, .7), '#04100f')
    t.paint('#4fb8a0', t.soft(.012 - u * .33, .004) * .7).raise_(.006, t.soft(.016 - u * .33, .008)).paint('#8a2a5a', t.soft(r - 1.42, .02) * .9)
    t.paint(t.ramp(r, [(0, '#8a3a6a'), (1.5, '#2a0c26')]), 1 - up).raise_(.012, (1 - up) * t.soft(.03 - u * .33, .01))


pad_ = lambda a: 1.48 * (.12 + .88 * smoothstep(pi - np.abs(a), .05, .24)) * (1 + .02 * np.sin(np.abs(a) * 9))
m.add(disc(pad_, Lay([(0, 0, .12), (.5, 1.45, .12)], UP, .10, (.05, 1.1), 0, 3.0), UP, 7, 76, .08).use('cloth').brush(padp), 'pad')

# ---- black petals with a rose rim, two rings
LOT = lambda t: (.40 + .60 * np.sin(pi / 2 * np.clip(t / .50, 0, 1)) ** 1.2) * np.maximum(1 - (np.maximum(t - .50, 0) / .50) ** 2.1, 0) ** .75
for k, (n_, L, W, tl, z, shut) in enumerate(((10, 1.30, .74, 14, .26, 68), (9, 1.12, .70, 27, .32, 54))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * k) / n_; d = A_(sin(a), -cos(a), 0); q = math.radians(tl)
        w0 = unit(d * cos(q) + UP * sin(q)); nn = unit(UP * cos(q) - d * sin(q)); o = d * .30 + UP * z
        P = [o, o + w0 * L * .4 - nn * .06, o + w0 * L * .75 + nn * .02, o + w0 * L + nn * .20]
        b = m.bone(f'pt{k}_{i}', o, P[1], 'flower'); A.hinge[b] = (tuple(np.cross(d, UP)), shut, 'petal', 8)
        m.add(strip(Lay(P, nn, 1.1, None, 0, W), nn, W, LOT, thick=.035, n=13, k=9).use('cloth').brush(armourart(L * 1.02, W, LOT, cols=('#06030c', '#1c0d2c', '#46204e', '#a84a7c'), trim='#f0a8c8', wide=.014, ribs=9, inner=.03)), b)


# ---- the crown of jaws
def fang(b):
    base = bladeart(b, ('#5a0c26', '#c8a890', '#f0e6cc', '#fffaf0'), None)

    def fn(t):
        base(t); f = t.noise(.03, 5, 2, stretch=(1, 1, 9)); t.shade(.25, smoothstep(f, .1, .8), '#9a7a5a').shade(.35, smoothstep(np.abs(((t.z / .11) % 1) - .5), .40, .5) * smoothstep(-t.z, -.9, -.2), '#8a4a44')
    return fn


for k, (n_, r0, h, out, w, ph, shut) in enumerate(((9, .47, 1.72, .60, .150, 0., 24), (9, .37, 1.24, .33, .110, .5, 13))):
    for i in range(n_):
        a = 2 * pi * (i + ph) / n_; d = A_(sin(a), -cos(a), 0); o = d * r0 + UP * .30
        P = [o, o + d * out * .72 + UP * h * .32, o + d * out + UP * h * .62, o + d * out * .55 + UP * h * .90, o - d * .02 + UP * h * 1.06]
        b = m.bone(f'fang{k}_{i}', o, P[1], 'flower'); A.hinge[b] = (tuple(np.cross(d, UP)), shut, 'jaw', 3)
        m.add(blade(P, w, w * .62, up=tuple(d), art=fang, prof=(1.05, 1., .82, .48, 0)).use('cloth'), b)

# ---- the light, and what waits in it
LC = A_(0, 0, .92)
m.bone('light', LC, LC + UP * .2, 'flower')
m.add(alight(ball((.40, .40, .40), 28, 18).move(*LC), '#e8fff6', GLOW, (0, -.2, 1.2), .62), 'light')
CLAWS = []
for j, (a, L, k) in enumerate(((-.5, 1.0, 1), (.35, 1.15, -1), (1.3, .95, 1), (2.6, 1.05, -1), (-1.7, 1.0, 1))):
    d = A_(sin(a), -cos(a), 0); s = A_(cos(a), sin(a), 0) * k
    P = [d * .16 + UP * 1.08, d * .32 + UP * 1.40 + s * .05, d * .62 + UP * 1.52 + s * .10, d * 1.00 + UP * 1.36 + s * .05, d * 1.14 + UP * 1.04]
    c = [m.bone(f'claw{j}a', P[0], P[1], 'light'), m.bone(f'claw{j}b', P[1], P[2], f'claw{j}a'), m.bone(f'claw{j}c', P[2], P[4], f'claw{j}b')]
    for b, an in zip(c, (30, 44, 40)):
        A.hinge[b] = (tuple(np.cross(d, UP)), an, 'claw', 6)
    m.add(matt(tube(P, [.080, .064, .068, .048, .004], 9, 5, sharp=180)).brush(fibre(('#020405', '#0c1418', '#2c4048'), .04)), bones=c, power=5)

# ---- effects
HITP = A_(0, -2.7, 0)
RG = ('#e8fff8', GLOW)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.2, .22, *RG, .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_w1', (0, 0, .03)); m.add(fxring(1.75, .15, *RG, .7).move(0, 0, .03), 'fx_w1')
fxbone(m, 'fx_w2', (0, 0, .035)); m.add(fxring(2.05, .11, *RG, .5).move(0, 0, .035), 'fx_w2')
PET = petals_fx(m, 'pet', HITP + UP * 1.0, 8, .34, .17, petalart(.34, .17, ('#1c0d2c', '#6a2a5a', '#f0a8c8'), lines=4), 'lotus')

# ---- moves: patient; the claws feel, the crown opens, and then it shuts
g = lambda petal=0., jaw=0., claw=0.: {'%petal': (petal, 0, 0), '%jaw': (jaw, 0, 0), '%claw': (claw, 0, 0)}
A.ready = {'@root': (0, 0, 0), 'root': (0, 0, 0), 'pad': (0, 0, 0), 'flower': (4, 0, 0), '@flower': (0, 0, 0), '*light': (1, 1, 1), '@light': (0, 0, 0)} | g()
A.play('idle', 120, {30: {'@root': (0, 0, .02), 'flower': (4, 2, 4), '*light': (1.06, 1.06, 1.06), 'pad': (1, 1, -2)} | g(.04, -.35, -.22), 60: {'flower': (6, 0, 7), 'pad': (0, 0, -4)} | g(-.02, .30, .28), 90: {'@root': (0, 0, .02), 'flower': (4, -2, 4), '*light': (1.06, 1.06, 1.06), 'pad': (-1, -1, -2)} | g(.04, -.30, -.10)}, loop=True, step=4)
HIT = 30
wide = {'@root': (0, .25, .0), 'flower': (-20, 0, 0), '@flower': (0, 0, .10), '*light': (1.25, 1.25, 1.25)} | g(-.10, -2.1, -.9)
over = {'@root': (0, -.95, .55), 'flower': (66, 0, 0), '@flower': (0, -.10, .25), '*light': (1.35, 1.35, 1.35), 'pad': (14, 0, 0)} | g(-.16, -2.5, -1.1)
bite = {'@root': (0, -1.10, .45), 'flower': (80, 0, 0), '@flower': (0, -.15, .25), '*light': (.7, .7, .7), 'pad': (16, 0, 0)} | g(.10, 1.05, .9)
K = {}
show(K, 'fx_ring', (HIT - 1, .25), (HIT + 6, 1.0), (HIT + 14, 1.3), (HIT + 19, .02))
show(K, 'fx_w1', (4, .4), (14, 1.0), (22, 1.2), (27, .02))
fly(K, PET, HIT, HIT + 28, far=1.3, fall=.8)
A.play('attack', 80, {12: wide, 17: wide, 25: over, HIT: bite, 36: bite | {'flower': (76, 0, 5)}, 46: bite | {'flower': (78, 0, -4)}, 62: {'@root': (0, -.15, .05)} | g(.05, -.3)}, hit=HIT, fxkeys=K)
K = {}
show(K, 'fx_w1', (7, .4), (16, 1.0), (32, .95), (52, 1.0), (60, .02)); show(K, 'fx_w2', (10, .4), (20, 1.0), (36, .95), (52, 1.05), (61, .02))
g_ = {'flower': (0, 0, 50), '*light': (.62, .62, .62), '@light': (0, 0, -.12)} | g(1., 1.05, 1.15)
A.play('defend', 72, {12: g_, 22: g_ | {'flower': (3, 0, 58)}, 52: g_ | {'flower': (0, 0, 84)}, 72: {}}, guard=(12, 53), fxkeys=K)
K = {}
show(K, 'fx_w1', (0, .3), (14, 1.0), (24, 1.15), (30, .02)); show(K, 'fx_w2', (34, .4), (46, 1.0), (54, 1.12), (60, .02))
bud = g(1.04, 1.05, 1.3) | {'*light': (.4, .4, .4), '@light': (0, 0, -.15)}
A.play('summon', 78, {0: bud | {'*pad': (.08, .08, .08), '*flower': (.05, .05, .05), 'flower': (0, 0, -170)}, 14: bud | {'*pad': (1, 1, 1), '*flower': (.12, .12, .12), 'flower': (0, 0, -140)}, 34: bud | {'*pad': (1, 1, 1), '*flower': (1.02, 1.02, 1.06), 'flower': (0, 0, -50)}, 41: bud | {'*pad': (1, 1, 1), '*flower': (1, 1, 1), 'flower': (0, 0, -30)},
                      54: g(-.10, -1.6, -1.0) | {'*pad': (1, 1, 1), '*flower': (1, 1, 1), '*light': (1.3, 1.3, 1.3)}, 78: {'*pad': (1, 1, 1), '*flower': (1, 1, 1)}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=24, pitch=20, zoom=1.18, fov=36), ao_tint='#0a1210', ao=.5)
