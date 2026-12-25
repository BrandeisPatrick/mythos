"""Rotorix, Talon above the Level: a whole falcon, true to life, in the moment it brakes above its prey: wings flung open, tail fanned, talons forward. The tips of its feathers go up in single pixels."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('rotorix', 'Rotorix, Talon above the Level', attribute='WIND', type='Arcade Beast', level=4, atk=1700, defense=1300,
          accent='#58f07c', range='melee', reach=4.2,
          lore='It was drawn to circle far up in the corner, too small to matter. It has used the time to watch every jump. It knows now where you will land.')
m.letter('n', ['#050d24', '#0a1838', '#10264f', '#19376a', '#2d5590'])          # night blue of hood and back
m.letter('y', ['#7a4a08', '#b87a14', '#e6a828', '#ffc84a', '#ffe7a0'])          # beak and feet
SHO, WRI, HAN = (4, 1, 25), (11, 0, 32), (16, -1, 34.5)
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 1, 18), c(0, 0, 22), 'root')
m.bone('head', c(0, -2, 26), c(0, -4, 30), 'hips')
m.bone('tail', c(0, 1, 13), c(0, -2, 5), 'hips')
for q, s_ in ((1, '.L'), (-1, '.R')):
    f = A_(q, 1, 1)
    m.bone('wing1' + s_, c(*(A_(*SHO) * f)), c(*(A_(*WRI) * f)), 'hips')
    m.bone('wing2' + s_, c(*(A_(*WRI) * f)), c(*(A_(*HAN) * f)), 'wing1' + s_)
    m.bone('leg' + s_, c(2.6 * q, -1, 15), c(3 * q, -5, 12.5), 'hips')
    m.bone('foot' + s_, c(3 * q, -5.5, 12.5), c(3.4 * q, -10, 12), 'leg' + s_)

# ---- body, head, thighs: one skin
L = {'hips': [[(0, .6, 24, 4.7), (0, .2, 20, 4.3), (0, 0, 16, 3.0), (0, 0, 12.5, 1.9)], [(3, 1.2, 25, 2.3), (-3, 1.2, 25, 2.3)]],
     'head': [[(0, -1.6, 27, 3.1), (0, -2.6, 30, 3.45), (0, -3.6, 30.4, 3.0)]]}
for q, s_ in ((1, 'L'), (-1, 'R')):
    L['leg' + s_] = [[(2.4 * q, -1.6, 16, 2.5), (3 * q, -4.6, 13, 1.5)]]


def coat(x, y, z, n, part):
    ax, o = np.abs(x), np.full(len(x), 'w', dtype='<U1')
    if part == 'head':
        o[(z >= 29) | (y >= -1)] = 'n'
        o[(ax >= 2) & (y >= -5) & (y <= -3) & (z >= 27)] = 'n'                # the moustache of a falcon
        o[(ax >= 3) & (y >= -2) & (y <= -1) & (z <= 29)] = 'w'
    else:
        back = y >= np.interp(z, [12, 16, 24], [1, 1, 3])
        bar = (z % 3 == 0) & (np.abs(x + (z // 3) % 2) % 3 == 0) & (z <= 22) & (y < 2)
        o[bar] = 'd'
        if part.startswith('leg'):
            o[:] = 'w'; o[(z % 3 == 0) & (np.abs(x) % 2 == 0)] = 'd'
        else:
            o[back] = 'n'
    return o


B = sculpt(L, 1.5, coat)
h = B['head']
front = lambda x, z: min([b for a, b, k in h.c if a == x and k == z] or [-6])
for q in (1, -1):
    y3 = front(3 * q, 30)
    h.box(3 * q, (y3, y3 + 1), (30, 31), 'k').box(2 * q, (front(2 * q, 32) - 1, front(2 * q, 32)), 32, 'n').box(3 * q, (y3 - 1, y3 + 1), 32, 'n')
    h.c[3 * q, y3, 31] = 'e'
    h.c[2 * q, front(2 * q, 31), 31] = 'e'
y0 = front(0, 29)
h.box((-1, 1), (y0 - 1, y0), (29, 30), 'y').box(0, (y0 - 2, y0 - 1), (28, 30), 'y').box(0, y0 - 2, 27, 'k').box(0, y0 - 2, 28, 'k')
m.part('body', B['hips'], 'hips', chunks=3)
m.part('head', h, 'head', chunks=1)
for s_ in 'LR':
    m.part('leg' + s_, B['leg' + s_], 'leg.' + s_, 1)

# ---- shank and open talons, reaching forward
for q, s_ in ((1, 'L'), (-1, 'R')):
    t = Vox().bar([(3 * q, -5, 13), (3 * q, -8, 12)], (2, 1, 2), 'y')
    t.box((2 * q, 4 * q), -9, (11, 12), 'y')
    for dx, dz in ((-2, 1), (0, 2), (2, 1), (0, -2)):                         # three toes up and out, one below: the hand is open
        x, z = 3 * q + dx, 12 + dz
        t.bar([(3 * q + (dx > 0) - (dx < 0), -9, 12 + (dz > 0) - (dz < 0)), (x, -11, z)], (1, 1, 1), 'y')
        t.box(x, (-12, -11), z, 'y').box(x, -13, z - (1 if dz > 0 else -1) * 1, 'k').box(x, -12, z - (1 if dz > 0 else -1) * 0, 'k').box(x, -13, z, 'k')
    m.part('foot' + s_, t, 'foot.' + s_, 1)


# ---- feathers: long narrow strips along a line, each laid a little over the next
def feather(v, a, d, ln, w, y, dark=False, tip=2., bend=0., lean=0., l0='c'):
    a, d = np.asarray(a, float), np.asarray(d, float) / np.linalg.norm(d)
    for i in range(int(a[0] - 26), int(a[0] + 27)):
        for k in range(int(a[1] - 22), int(a[1] + 20)):
            p = A_(i, k) - a; u = p @ d; s = p @ A_(-d[1], d[0]) - bend * (u / ln) ** 2
            if 0 <= u <= ln and abs(s) <= w * min(1, (ln - u + .8) / tip) + .01:
                yy = y - round(.16 * max(abs(i) - 6, 0) + lean * u)
                l = 'n' if u > ln - 2.6 else 'w' if ln - 4.2 < u else l0
                v.c[i, yy, k] = l
    return v


W1, W2 = Vox(), Vox()
line = lambda t: A_(SHO[0], SHO[2] - .5) * (1 - t) + A_(WRI[0], WRI[2]) * t
for i in range(5):                                                          # arm feathers, from the body outwards
    t = i / 4
    feather(W1, line(t * .9) + (0, 0), (.18 + .36 * t, -1), 12.5 + 2 * t, 1.3, 2 + i % 2, l0='cd'[i % 2])
ang = np.radians([-56, -40, -25, -10, 5, 19])
for i, g in enumerate(ang):                                                 # hand feathers, fanned
    t = i / 5
    feather(W2, A_(WRI[0], WRI[2]) * (1 - t) + A_(HAN[0], HAN[2]) * t, (np.cos(g), np.sin(g)), (14.5, 15, 15, 14.5, 13.5, 12)[i], 1.3, 2 + i % 2, tip=3.4, l0='dc'[i % 2])
lead = [(SHO[0] - 1, SHO[2]), (WRI[0] * .5 + 2, 28.2), (WRI[0], WRI[2] + 1), (HAN[0], HAN[2] + 1), (HAN[0] + 5, HAN[2] + 2.6)]
for (a, b), (e, f) in zip(lead[:-1], lead[1:]):                             # the leading edge and two rows of short feathers before the long ones
    for t in np.linspace(0, 1, 24):
        x, z = a + (e - a) * t, b + (f - b) * t
        for k in range(-5 if x < WRI[0] else -3, 1):
            i, zz = int(round(x)), int(round(z)) + k
            if x > HAN[0] and k < -1:
                continue
            v = W1 if i < WRI[0] else W2
            for y in ((1, 2) if k < -2 else (0, 1, 2)):
                v.c[i, y - round(.16 * max(i - 6, 0)), zz] = 'n' if k >= -1 else 'd'
        i = int(round(x))
W1.cut(lambda x, y, z: (x, y, z) in B['hips'].c or (x, y, z) in W2.c)
for v in (W1, W2):
    whole(v)
for q, s_ in ((1, 'L'), (-1, 'R')):
    m.part('arm' + s_, W1 if q > 0 else W1.mirror(), 'wing1.' + s_, 2)
    m.part('hand' + s_, W2 if q > 0 else W2.mirror(), 'wing2.' + s_, 2)
    m.sign('arm' + s_, 'front', (7 * q, 26))

# ---- the tail, fanned
T = Vox()
for i, a in enumerate((-34, -20, -7, 7, 20, 34)):
    g = np.radians(a)
    feather(T, (np.sin(g) * 1.5, 13.5), (np.sin(g), -np.cos(g)), 12 - abs(a) * .03, 1.35, 1 + i % 2, tip=2.2, lean=.22, l0='cddddc'[i] if i in (0, 5) else 'dc'[i % 2])
T.cut(lambda x, y, z: (x, y, z) in B['hips'].c)
whole(T)
m.part('tail', T, 'tail', 1)
for i, (x, y, z, l, o) in enumerate(((29, -2, 39, 'n', (.12, 0, .10)), (31, -2, 38, 'c', (.16, 0, .12)), (32, -2, 40, 'e', (.20, 0, .22)))):
    for q, s_ in ((1, 'L'), (-1, 'R')):
        m.loose(f'bit{s_}{i}', Vox({(x * q, y, z): l}), 'wing2.' + s_, (o[0] * q, o[1], o[2]))

# ---- effects
COL = ('#ffffff', '#c8ffd4', '#58f07c', CYAN)
Y0 = -4.2
m.bone('fx_claw', (0, Y0, 1.3), (0, Y0, 1.7), 'root')
for i in range(3):
    m.cubes_fx('fx_claw', [(round((-.65 + i * .5 + .5 * t) / .03) * .03, Y0 - .3 * math.sin(math.pi * t), round((2.2 - 1.8 * t) / .03) * .03, .05 + .13 * math.sin(math.pi * min(t * 1.1, 1))) for t in np.linspace(0, 1, 14)], colours=COL, seed=i)
m.bone('fx_crumb', (0, Y0, .4), (0, Y0, .8), 'root')
m.fx_crumbs('fx_crumb', (0, Y0, .6), 1.0, 26, colours=COL); m.fx_ring('fx_crumb', (0, Y0, .07), 1.15, 24, .12, colours=COL)
m.bone('fx_guard', (0, .1, .06), (0, .1, .4), 'root'); m.fx_ring('fx_guard', (0, 0, .08), 2.2, 42, .13, colours=COL)

m.stance(m.hovering())
def P(y=0, z=0, rx=0, w1=(0, 0, 0), w2=(0, 0, 0), tail=0, head=0, leg=0, foot=0, hz=0, rz=0):
    """w1, w2: arm and hand of the left wing (turn about x, y, z); the right one follows as in a mirror."""
    M = lambda r: (r[0], -r[1], -r[2])
    return {'hips': dict(loc=(0, y, z), rot=(rx, 0, rz)), 'wing1.L': w1, 'wing1.R': M(w1), 'wing2.L': w2, 'wing2.R': M(w2), 'tail': (tail, 0, 0), 'head': (head, 0, hz), 'leg.L': (leg, 0, 0), 'leg.R': (leg, 0, 0), 'foot.L': (foot, 0, 0), 'foot.R': (foot, 0, 0)}


m.clip('idle', 72, {9: P(0, .10, 1, (0, 9, 6), (0, 8, 5), 3, -1), 18: P(0, .16, 2, (0, 16, 10), (0, 12, 8), 5, -2, 3, 0, 5), 27: P(0, .06, 0, (0, -4, -4), (0, -10, -6), 0, 0),
                    36: P(0, 0, 0), 45: P(0, .10, 1, (0, 9, 6), (0, 8, 5), 3, -1), 54: P(0, .16, 2, (0, 16, 10), (0, 12, 8), 5, -2, 3, 0, -5), 63: P(0, .06, 0, (0, -4, -4), (0, -10, -6), 0, 0)}, loop=True)
fold = ((0, 28, 58), (0, 20, 34))
m.clip('attack', 66, keys({
    8: P(.25, .25, -8, (0, -10, -8), (0, -8, -6), 6, 4), 14: P(.5, .95, -4, (0, -16, -10), (0, -10, -8), 8, 10, 20),
    19: P(-.4, 1.05, 48, *fold, 6, -30, 40, 20), 24: P(-2.3, .45, 58, *fold, 4, -40, 30, 10),
    27: P(-3.1, .05, -8, (0, -8, -14), (0, -10, -12), -22, 6, -22, -14), 30: P(-3.2, -.05, -14, (0, -12, -16), (0, -14, -14), -28, 10, -28, -18),
    38: P(-3.05, .10, -10, (0, 12, 4), (0, 10, 4), -18, 8, -20, -10), 46: P(-2.2, .55, -4, (0, -12, -8), (0, -8, -6), 4, 0), 56: P(-.7, .35, 2, (0, 12, 8), (0, 8, 6), 6, -2)}, m.click(24, 38)),
    fx=[dict(bone='fx_claw', start=25, peak=29, hold=32, end=39), dict(bone='fx_crumb', start=27, peak=32, hold=34, end=43)], hit=28)
body = [n for n in m.chunks if n != 'loose']
G = P(.12, -.1, 4, (0, 6, -38), (0, 14, -34), 6, 10, 10)
m.clip('defend', 62, keys({7: G, 12: P(), 40: P(), 50: P(0, .08, 1, (0, 9, 6), (0, 8, 5))}, settle(m, m.burst(8, 28, 36, body, out=.42, up=.4, stagger=8, centre=(0, 0, 2.2), most=.8))),
       fx=[dict(bone='fx_guard', start=6, peak=12, hold=35, end=43)], guard=(9, 37))
m.clip('summon', 64, keys(settle(m, m.gather(46, body, far=1.8)), {0: P(), 46: P(), 53: P(0, .22, -6, (0, -18, -10), (0, -14, -10), -8, 14, -14, -8), 58: P(0, .10, 2, (0, 14, 8), (0, 10, 6), 4, 0)}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=-4, zoom=1.02, shift=(.05, 0)))
