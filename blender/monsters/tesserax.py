"""Tesserax, Mage of the Last Tile: a robe and a hat of cubes and no one inside; nine tiles that want to be one picture."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('tesserax', 'Tesserax, Mage of the Last Tile', attribute='DARK', type='Arcade Mage', level=5, atk=2100, defense=1800,
          accent='#b06cff', range='ranged',
          lore='Nine tiles make one picture, and he has carried them for a thousand years. Each time they close he sees it for a moment, and so does whoever stands before him.')
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 0, 5), c(0, 0, 9), 'root')
m.bone('chest', c(0, 0, 11), c(0, 0, 15), 'hips')
m.bone('head', c(0, 0, 16.5), c(0, 0, 20), 'chest')
hat = m.chain('hat', [c(0, 0, 21), c(0, 0, 25), c(0, 3, 29), c(0, 7, 30)], 'head')
m.bone('arm.L', c(5, 0, 14), c(7, -6, 12), 'chest')
m.bone('hand.L', c(7, -6, 12), c(7, -9, 12), 'arm.L')
m.bone('arm.R', c(-5, 0, 14), c(-7, -5, 11), 'chest')
m.bone('staff', c(-7, -7, 11), c(-7, -7, 15), 'arm.R')
hem = [m.bone('hem.L', c(5, 0, 6), c(6, 0, 1), 'hips'), m.bone('hem.R', c(-5, 0, 6), c(-6, 0, 1), 'hips'), m.bone('train', c(0, 4, 8), c(0, 7, 1), 'hips')]

# ---- robe: a bell in steps, open in front over a white gown, a hem laid like a mosaic
def bell(z):
    w = round(np.interp(z, (0, 2, 7, 11), (7, 7, 5, 4)))
    return w, round(np.interp(z, (0, 2, 7, 11), (6, 6, 4, 3)))
rb = Vox()
for z in range(0, 12):
    w, d = bell(z)
    for x in range(-w, w + 1):
        for y in range(-d, d + 1):
            if (abs(x) / (w + .6)) ** 3.2 + (abs(y) / (d + .6)) ** 3.2 <= 1:
                front = y < 0 and abs(x) <= 1 + (z < 8) + (z < 3)
                rb.c[x, y, z] = 'w' if front else 'k' if z == 0 else ('a' if (x + y) % 2 else 'w') if z == 1 else 'k' if z == 2 else 'c'
rb.box((-4, 4), -4, 9, 'k').box((-4, 4), 4, 9, 'k').cut(lambda x, y, z: False)
rb.box(4 + 1, (-2, 2), 9, 'k').box(-5, (-2, 2), 9, 'k').box((-1, 1), -5, (8, 10), 'a')
left = {q: l for q, l in rb.c.items() if q[0] >= 4 and q[2] <= 6}
right = {q: l for q, l in rb.c.items() if q[0] <= -4 and q[2] <= 6}
back = {q: l for q, l in rb.c.items() if q[1] >= 3 and abs(q[0]) < 4 and q[2] <= 8}
core = {q: l for q, l in rb.c.items() if q not in left and q not in right and q not in back}
m.part('robe', Vox(core), 'hips', chunks=5)
m.part('hemL', Vox(left), 'hem.L', chunks=2)
m.part('hemR', Vox(right), 'hem.R', chunks=2)
m.part('train', Vox(back), 'train', chunks=2)

ch = Vox().ball((0, 0, 13.4), (4.6, 3.6, 3), 'c', 3, lambda x, y, z: z >= 12).box((-1, 1), -4, (12, 14), 'w').box((-3, 3), (-3, 3), 16, 'a').box((-4, 4), (-4, 4), 15, 'a')
ch.cut(lambda x, y, z: z == 15 and abs(x) == 4 and abs(y) == 4)
cp = Vox().box((-4, 4), 4, (10, 14), 'd').box((-4, 4), 5, (3, 9), 'd').box((-5, 5), 6, (1, 2), 'd').box((-5, 5), 6, 1, 'a')
m.part('chest', ch, 'chest', chunks=3)
m.part('cape', cp.cut(lambda x, y, z: (x, y, z) in ch.c or (x, y, z) in rb.c), 'chest', chunks=3)
m.ink('cape', 'back', [''.join(l * 2 for l in r).replace('a', 'w') for r in SIGN for _ in (0, 1)], at=(1.5, 9.5), lift=.006)

# ---- head: a dark hollow with two lights under a wide brim; the point of the hat bends back
hd = Vox().box((-3, 3), (-3, 3), (17, 20), 'k').cut(lambda x, y, z: abs(x) == 3 and abs(y) == 3)
hd.box((-3, -2), -3, 18, 'k').draw('front', ['.......', '.ek.ke.', '.ee.ee.', '.......'], at=(-3, 20))
hd.box((-2, 2), 3, (17, 20), 'c').box(3, (-1, 3), (17, 20), 'c').box(-3, (-1, 3), (17, 20), 'c').cut(lambda x, y, z: abs(x) == 3 and y == 3)
m.part('head', hd, 'head', chunks=3)
m.ink('head', 'front', ['xx..', 'xx..'], at=(-2, 18), x='#f6ecff')
m.ink('head', 'front', ['xx..', 'xx..'], at=(1, 18), x='#f6ecff')
br = Vox().ball((0, 0, 21), (7.4, 6.6, .4), 'c', 2.6, lambda x, y, z: z == 21).swap('a', lambda x, y, z: (abs(x) / 6.6) ** 2.6 + (abs(y) / 5.8) ** 2.6 > 1)
br.box((-4, 4), (-4, 4), (22, 23), 'c').cut(lambda x, y, z: z > 21 and abs(x) == 4 and abs(y) == 4).swap('w', lambda x, y, z: z == 22).box((-1, 1), -5, (22, 23), 'a')
br.c[0, -5, 22] = 'o'
m.part('brim', br, hat[0], chunks=4)
m.part('cone', Vox().box((-3, 3), (-2, 4), (24, 25), 'c').box((-2, 2), (-1, 4), (26, 27), 'c'), hat[1], 2)
m.part('tip', Vox().box((-2, 2), (1, 5), (28, 29), 'c').box((-1, 1), (3, 7), (29, 30), 'c').box((-1, 1), (7, 9), (28, 30), 'd').box(0, (9, 10), 28, 'a'), hat[2], 2)

# ---- wide sleeves, white hands, the staff with a lamp of cubes
for q, a in ((1, 'L'), (-1, 'R')):
    sl = Vox().bar([(5.5, -1, 13), (7, -5, 12)], [(3, 3, 3), (5, 2, 5)], 'c').box((5, 9), -6, (9, 14), 'a').cut(lambda x, y, z: x in (5, 9) and z in (9, 14))
    m.part('sleeve' + a, sl if q > 0 else sl.mirror(), 'arm.' + a, 1)
m.part('handL', Vox().box((6, 8), (-9, -7), 12, 'w').box((6, 8), (-10, -9), 13, 'w').box(6, -8, 13, 'w'), 'hand.L', 1)
st = Vox().box((-8, -6), (-8, -7), (10, 12), 'w').box(-7, -7, (0, 9), 'k').box(-7, -7, (13, 22), 'k').box(-7, -7, (12, 13), 'k')
st.box((-9, -5), -7, 23, 'a').box((-9, -5), -7, 28, 'a').box(-9, -7, (23, 28), 'a').box(-5, -7, (23, 28), 'a').cut(lambda x, y, z: (x, z) == (-5, 28)).box((-8, -6), (-8, -6), (25, 26), 'o')
m.part('staff', st, 'staff', chunks=3)

# ---- nine tiles: at rest a slow ring round him, at the blow one picture
T0, Y = 9, -13
GLYPH = [['..ww..', '.w..w.', 'w....w', 'w....w', '.w..w.', '..ww..'], ['w....w', '.w..w.', '..ww..', '..ww..', '.w..w.', 'w....w'], ['wwwwww', 'w....w', 'w....w', 'w....w', 'w....w', 'wwwwww'],
         ['..ww..', '..ww..', 'wwwwww', 'wwwwww', '..ww..', '..ww..'], None, ['ww....', '.ww...', '..ww..', '..ww..', '.ww...', 'ww....'],
         ['w.w.w.', '......', 'w.w.w.', '......', 'w.w.w.', '......'], ['....ww', '...ww.', 'w.ww..', 'www...', '.w....', '......'], ['wwwwww', '......', 'wwwwww', '......', 'wwwwww', '......']]
ring_ = [(-9, 1, 20), (-10, 6, 16), (9, 1, 20), (10, 6, 16), (0, 0, 0), (12, -3, 14), (-12, -2, 13), (6, 10, 18), (-6, 10, 18)]
for i in range(9):
    x, z = (i % 3 - 1) * 3, T0 + (2 - i // 3) * 3
    v = Vox().box((x - 1, x + 1), Y, (z - 1, z + 1), 'a' if i % 2 else 'd')
    if i == 4:
        v = Vox().box((x - 1, x + 1), Y, (z - 1, z + 1), 'w').box(x, Y, z, 'o')
    goal = np.array((0, -9, 16) if i == 4 else ring_[i], float)
    m.loose(f'tile{i}', v, 'hips', (goal - (x, Y, z)) * S)
    if GLYPH[i]:
        twice = [''.join(l * 2 for l in r) for r in GLYPH[i] for _ in (0, 1)]
        m.ink(f'tile{i}', 'front', twice, at=(x - 1, z + 1))
        m.ink(f'tile{i}', 'back', twice, at=(x + 1, z + 1))

# ---- effects: the nine tiles once more, for the throw
COL = ('#b06cff', '#dcc0ff', '#ffffff', CYAN)
MID, HOME = np.array(c(0, Y, T0 + 3)), [np.array(c((i % 3 - 1) * 3, Y, T0 + (2 - i // 3) * 3)) for i in range(9)]


def tile_fx(i):
    a = .145; F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; v, f, col = [], [], []; main = rgb('#e8dcff' if i == 4 else '#9a50f0' if i % 2 else '#2c86cc')

    def sheet(P, colour):
        n = len(v); v.extend(P); f.append((n, n + 1, n + 2, n + 3)); col.extend([(*np.clip(colour, 0, 1), 1.)] * 4)
    B = [np.array((x, y, z)) for z in (-a, a) for x, y in ((-a, -.05), (a, -.05), (a, .05), (-a, .05))]
    for q, k in enumerate(F): sheet([B[j] for j in k], main * (.6, 1.25, 1., .8, .85, .8)[q])
    for r, row in enumerate(GLYPH[i] or ['......', '..ww..', '.wwww.', '.wwww.', '..ww..', '......']):
        for u, l in enumerate(row):
            if l == 'w':
                w = a / 3; x, z = -a + (u + .5) * w, a - (r + .5) * w; h = w * .5; e = rgb('#ffffff' if i != 4 else '#ffb35a')
                sheet([np.array(q) for q in ((x - h, -.056, z - h), (x + h, -.056, z - h), (x + h, -.056, z + h), (x - h, -.056, z + h))], e)
                sheet([np.array(q) for q in ((-x + h, .056, z - h), (-x - h, .056, z - h), (-x - h, .056, z + h), (-x + h, .056, z + h))], e)
    return Geo(np.array(v) + HOME[i], f, np.array(col), mat='fx', sharp=1)


for i in range(9):
    m.bone(f'fx_tile{i}', HOME[i], HOME[i] + (0, 0, .3), 'root'); m.add(tile_fx(i), f'fx_tile{i}')
m.bone('fx_hit', (0, -6.3, 1.1), (0, -6.3, 1.5), 'root')
m.fx_crumbs('fx_hit', (0, -6.3, 1.1), 1.0, 30, (.07, .17), colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_guard', (0, 0, .08), 1.6, 34, .13, colours=COL)

m.stance(m.hovering())
sway = lambda a, n=1: [dict(bones=hat[1:], axis='x', amp=a, cycles=n, lag=.14), dict(bones=['train'], axis='x', amp=a * .6, cycles=n)]
drift = {}
for i in range(9):
    if i != 4:
        drift.setdefault(20 + 5 * (i % 4), {})[f'tile{i}'] = dict(loc=(0, 0, .07 if i % 2 else -.07))
        drift.setdefault(60 + 5 * (i % 4), {})[f'tile{i}'] = dict(loc=(0, 0, -.05 if i % 2 else .05))
A = lambda y=0, z=0, rx=0, chest=(0, 0, 0), head=(0, 0, 0), l=(0, 0, 0), hl=(0, 0, 0), r=(0, 0, 0), st=(0, 0, 0): {
    'hips': dict(loc=(0, y, z), rot=(rx, 0, 0)), 'chest': chest, 'head': head, 'arm.L': l, 'hand.L': hl, 'arm.R': r, 'staff': st}
m.clip('idle', 90, keys({45: A(0, .05, 0, (1, 0, 0), (-1, 0, 0), (-3, 0, 0), (0, 0, 0), (0, 0, 0))}, drift), wave=sway(3), loop=True)

RIM = [0, 1, 2, 5, 8, 7, 6, 3]                                                   # the eight places round the middle, clockwise
BIG, STEP, WALL = 1.5, -.5, np.array((0, -6.1, 1.35))
sm = lambda f, a, b: float(smoothstep(f, a, b))


def tiles():
    """The nine leave the ring round him and lie down in rows of three, two places wrong; two hard steps and the picture is whole; row after row it flies, closes on him from both sides like a wall, and comes back."""
    out = {f: {} for f in range(71)}
    for i in range(9):
        o = m.hover[f'tile{i}']; row = i // 3; go = 28 + row; back = 57 + (i % 3) + row; side = i % 3 - 1
        for f in range(71):
            if f < go or f >= back:                                              # his own tiles
                k = sm(f, 1 + row * 3, 7 + row * 3 + i % 3) if f < go else 1 - sm(f, back + 1, 70)
                at = HOME[i]
                if i != 4 and f < go:
                    n = 2 - sm(f, 16, 18) - sm(f, 20, 22); q = RIM.index(i) + n; a, b = HOME[RIM[int(math.floor(q)) % 8]], HOME[RIM[int(math.ceil(q)) % 8]]; at = a + (b - a) * (q - math.floor(q))
                g = 1 + (BIG - 1) * sm(f, 20, 25) if f < go else 1.
                at = MID + (at - MID) * g + (0, STEP * .0, 0); d = (at - HOME[i]) * k - o * k
                out[f][f'tile{i}'] = dict(loc=tuple(d), scale=1 + (g - 1) * k)
            else:
                out[f][f'tile{i}'] = dict(loc=tuple(-o), scale=.004)
            w0 = MID + (HOME[i] - MID) * BIG + (0, STEP * .8, 0); shut = WALL + (HOME[i] - MID) * BIG; open_ = shut + (side * .85, (.35 if row == 1 else -.15), (1 - row) * .25)
            if f < go or f >= back: q = dict(loc=(0, 0, 0), scale=.001)
            else:
                if f <= 37: u = (f - go) / (37 - go); at = w0 + (open_ - w0) * u; r = (0, 0, 0) if u <= 0 or u >= 1 else (360 * u, 0, 0); g = BIG
                elif f <= 42: u = (0, .45, 1.10, 1.02, 1., 1.)[f - 37]; at = open_ + (shut - open_) * u; r = (0, 0, 0); g = BIG
                else: u = sm(f, 42, back) * .5 + .5 * (f - 42) / (back - 42); at = shut + (HOME[i] - shut) * u + (side * .5 * 4 * u * (1 - u), 0, (1.0 + .3 * (1 - row)) * 4 * u * (1 - u)); r = (-360 * u, 0, 0); g = BIG + (1 - BIG) * u
                q = dict(loc=tuple(at - HOME[i]), rot=r, scale=g)
            out[f][f'fx_tile{i}'] = q
    return out


m.clip('attack', 70, keys({
    8: A(.05, .06, -3, (-3, 0, -5), (2, 0, 4), (-30, 0, 8), (-6, 0, 0), (-14, 0, 0), (10, 0, 0)),
    15: A(.10, .10, -5, (-6, 0, -8), (4, 0, 6), (-46, 0, 12), (-10, 0, 0), (-22, 0, 0), (16, 0, 0)),
    17: A(.10, .10, -5, (-6, 0, -3), (4, 0, 2), (-46, 0, 2), (-4, 0, 0), (-22, 0, 0), (16, 0, 0)), 21: A(.10, .10, -5, (-6, 0, -9), (4, 0, 7), (-46, 0, 16), (-12, 0, 0), (-22, 0, 0), (16, 0, 0)),
    25: A(.26, .10, -11, (-13, 0, -14), (9, 0, 11), (-34, 0, 20), (-26, 0, 0), (-30, 0, 0), (22, 0, 0)),
    29: A(-.52, .02, 13, (16, 0, 13), (-13, 0, -10), (-8, 0, -20), (14, 0, 0), (-6, 0, 0), (-18, 0, 0)),
    34: A(-.55, .02, 12, (15, 0, 11), (-12, 0, -9), (-12, 0, -18), (12, 0, 0), (-8, 0, 0), (-16, 0, 0)),
    39: A(-.58, .0, 14, (18, 0, 4), (-14, 0, -3), (-20, 0, -4), (22, 0, 0), (-18, 0, 0), (-12, 0, 0)),
    47: A(-.30, .05, 4, (4, 0, 0), (-4, 0, 0), (-24, 0, 4), (0, 0, 0), (-12, 0, 0), (0, 0, 0)),
    57: A(.06, .06, -4, (-5, 0, -4), (3, 0, 3), (-30, 0, 8), (-10, 0, 0), (-14, 0, 0), (8, 0, 0))}, tiles()), wave=sway(6),
    fx=[dict(bone='fx_hit', start=38, peak=44, hold=48, end=57)], hit=39)
body = [n for n in m.chunks if n != 'loose']
m.clip('defend', 64, keys({6: A(.08, 0, -3, (4, 0, 0)), 11: A(), 42: A()}, m.burst(8, 29, 37, body, out=.6, up=.42, stagger=8, centre=(0, 0, .5), most=.75)),
    wave=sway(3), fx=[dict(bone='fx_guard', start=6, peak=12, hold=37, end=45)], guard=(9, 39))
m.clip('summon', 64, keys(m.gather(50, body, far=1.4), {0: A(), 50: A(), 57: A(0, .10, -2, (-4, 0, 0), (-3, 0, 0), (-30, 0, 14), (0, 0, 0), (-16, 0, 0), (12, 0, 0))}), wave=sway(4))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=12))
