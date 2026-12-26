"""Cubolossus, the Walking Fortress: a whole war mammoth, true to life, built of thousands of cubes; ivory tusks as long as its body."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('cubolossus', 'Cubolossus, the Walking Fortress', attribute='EARTH', type='Arcade Giant', level=7, atk=2700, defense=2700,
          accent='#ffc23a', range='melee', reach=5.0,
          lore='They built the last wall so high that it could see over the edge of the map. It looked for a long time. Then the wall stood up and went to find out.')
m.letter('n', ['#050d24', '#0a1838', '#10264f', '#19376a', '#2d5590'])          # night blue of the long hair
m.letter('i', ['#a88f68', '#cdb68c', '#e8d8b4', '#f7efd8', '#fffdf2'])          # ivory
FX, HX = {'.L': -14, '.R': -8}, {'.L': 9, '.R': 14}
m.bone('root', (0, 0, 0), (0, 0, .4))
m.bone('hips', c(0, 8, 20), c(0, 8, 26), 'root')
m.bone('chest', c(0, 0, 22), c(0, -8, 24), 'hips')
m.bone('head', c(0, -15, 27), c(0, -24, 27), 'chest')
trunk = m.chain('trunk', [c(0, -24, 25), c(0, -28, 18), c(0, -29, 11), c(0, -33, 5), c(0, -38, 4)], 'head')
m.chain('tail', [c(0, 17, 23), c(0, 20, 17), c(0, 21, 10)], 'hips')
for q, s_ in ((1, '.L'), (-1, '.R')):
    f, h = FX[s_], HX[s_]
    m.bone('fore1' + s_, c(6 * q, -10, 20), c(6 * q, f + .5, 11), 'chest')
    m.bone('fore2' + s_, c(6 * q, f + .5, 11), c(6 * q, f + .6, 3), 'fore1' + s_)
    m.bone('paw' + s_, c(6 * q, f + .6, 3), c(6 * q, f - 3, .4), 'fore2' + s_)
    m.bone('leg1' + s_, c(6 * q, 11, 19), c(6 * q, h - 1, 10.5), 'hips')
    m.bone('leg2' + s_, c(6 * q, h - 1, 10.5), c(6 * q, h + .2, 3), 'leg1' + s_)
    m.bone('foot' + s_, c(6 * q, h + .2, 3), c(6 * q, h - 3, .4), 'leg2' + s_)
    m.bone('ear' + s_, c(7 * q, -17, 30), c(9 * q, -13, 24), 'head')

L = {
    'chest': [[(0, -9, 24.5, 9.8, .92), (0, 0, 23.6, 9.6, .96)], [(0, -8, 29.5, 6.2, .85), (0, -3, 28.5, 5.5, .85)]],
    'hips': [[(0, 5, 22.4, 9.2, .96), (0, 11, 20.6, 7.8, .96)]],
    'head': [[(0, -18, 28.4, 6.6, .98), (0, -19, 33.6, 4.8, .9)], [(0, -21, 27, 5.0, .95), (0, -23.5, 24, 3.8, .9)]],
    'trunk1': [[(0, -25.4, 24, 3.1), (0, -28, 18.6, 2.7)]],
    'trunk2': [[(0, -28.3, 17.6, 2.6), (0, -29, 11.6, 2.2)]],
    'trunk3': [[(0, -29.2, 10.6, 2.1), (0, -32.6, 5.8, 1.8)]],
    'trunk4': [[(0, -33.4, 5.2, 1.75), (0, -36.5, 4.6, 1.5), (0, -38.6, 6.4, 1.3)]],
    'tail1': [[(0, 18, 22, 1.4), (0, 20, 17, 1.2)]],
    'tail2': [[(0, 20.2, 16, 1.2), (0, 21, 11, 1.7), (0, 21, 9.4, 1.0)]],
}
for q, s_ in ((1, 'L'), (-1, 'R')):
    f, h = FX['.' + s_], HX['.' + s_]
    L['fore1' + s_] = [[(5.6 * q, -10, 19, 5.2, .82), (6 * q, f + .5, 12, 3.9, .95)]]
    L['fore2' + s_] = [[(6 * q, f + .5, 11, 3.6), (6 * q, f + .5, 4, 3.2)]]
    L['paw' + s_] = [[(6 * q, f + .4, 2.4, 3.3), (6 * q, f - .2, .6, 3.6)]]
    L['leg1' + s_] = [[(5.4 * q, 11, 18, 5.4, .8), (6 * q, h - 1, 11.4, 3.7, .95)]]
    L['leg2' + s_] = [[(6 * q, h - 1, 10.4, 3.4), (6 * q, h + .2, 4, 3.0)]]
    L['foot' + s_] = [[(6 * q, h + .2, 2.4, 3.2), (6 * q, h - .4, .6, 3.5)]]


def coat(x, y, z, n, part):
    """Long hair in curtains: sky on hump, crown and back where the light falls, night in the skirt below; bare trunk and feet."""
    ax = np.abs(x)
    o = np.full(len(x), 'c', dtype='<U1')
    lock = (np.abs(np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), y, x)) % 4).astype(int)
    lock = np.array([0, 1, 2, 1])[lock]                                         # locks of hair, four cubes wide, hang down in points
    if part in ('chest', 'hips'):
        line = np.interp(y, [-18, -8, 2, 17], [24, 22, 20.5, 19])
        o[z < line - lock] = 'd'
        o[z < line - 5 - lock] = 'n'
        o[(ax <= 1) & (z >= 28 - np.clip(y + 3, 0, 20) * .36)] = 'd'              # the mane along the spine
    elif part == 'head':
        o[z >= 35 - lock] = 'd'
        o[(z < 25 - lock * .5) & (y > -23)] = 'd'
    elif part.startswith('trunk'):
        o[:] = 'd'
        o[(z.astype(int) + (y.astype(int) if part[-1] in '34' else 0)) % 4 == 0] = 'n'
    elif part.startswith('tail'):
        o[:] = 'd' if part == 'tail1' else 'n'
    else:
        o[:] = 'd'
        o[z >= 19.5 - lock] = 'c'
        o[z < 15 - lock] = 'n'
        if part[:4] in ('fore', 'leg2', 'foot', 'pawL', 'pawR') and part[:5] != 'fore1':
            o[:] = 'n'
            o[z >= 9 - lock * 0 + 0] = 'n'
        if part[:3] in ('paw', 'foo'):
            o[:] = 'd'
            o[(z <= 1) & (y <= (FX if part[:3] == 'paw' else HX)['.' + part[-1]] - 2) & (ax >= 4) & (ax <= 8) & (n[:, 2] < .8)] = 'i'
    return o


B = sculpt(L, 2.0, coat)
sk = B['chest'], B['hips']
for v in sk:                                                                # the skirt: curtains of hair that end in points
    low = {}
    for x, y, z in v.c:
        low[x, y] = min(z, low.get((x, y), 99))
    for (x, y), z in low.items():
        if 6 <= abs(x) <= 9 and -17 <= y <= 15 and z < 22:
            for k in range(1, 3 + [0, 1, 2, 1][abs(y) % 4]):
                v.c[x, y, z - k] = 'n'
h = B['head']
for q in (1, -1):
    for k, w in (((5, -23), 'n'), ((5, -22), 'n'), ((6, -21), 'n'), ((6, -20), 'n')):
        h.box(k[0] * q, k[1], 30, 'n')
    front = lambda x, z: min(b for a, b, k in h.c if a == x and k == z)
    y5 = front(5 * q, 28)
    h.box((5 * q, 6 * q), (y5 - 0, y5 + 2), (28, 29), 'k').box((4 * q, 6 * q), (y5 - 1, y5 + 1), 30, 'n')
    h.c[5 * q, y5, 28] = h.c[6 * q, y5 + 1, 28] = 'e'
    if (6 * q, y5, 28) in h.c:
        h.c[6 * q, y5, 28] = 'e'
CH = dict(chest=8, hips=6, head=5)
for n in ('trunk1', 'trunk2', 'trunk3', 'trunk4', 'head', 'chest', 'hips', 'tail1', 'tail2'):
    m.part(n, B[n], n, CH.get(n, 1))
for n, v in B.items():
    if n[-1] in 'LR':
        m.part(n, v, n[:-1] + '.' + n[-1], 0 if n[:3] in ('paw', 'foo') else 1)

# ---- tusks: out, down, forward and up again
for q, a in ((1, 'L'), (-1, 'R')):
    t = Vox().bar([(4 * q, -22, 23), (7 * q, -26, 17), (10 * q, -31, 12), (12 * q, -37, 10), (12 * q, -43, 12), (10 * q, -48, 17), (8 * q, -50, 21)],
                  [(4, 4, 4), (4, 4, 4), (4, 4, 4), (3, 3, 3), (3, 3, 3), (2, 2, 3), (1, 1, 2)], 'i')
    t.cut(lambda x, y, z: any((x, y, z) in B[k].c for k in ('head', 'trunk1')))
    m.part('tusk' + a, t, 'head', chunks=3)
    e = Vox().bar([(8 * q, -17, 30), (9 * q, -14, 26), (9 * q, -13, 22)], [(2, 5, 3), (2, 6, 4), (1, 3, 2)], 'd')
    e.cut(lambda x, y, z: (x, y, z) in h.c or (x, y, z) in B['chest'].c)
    m.part('ear' + a, e, 'ear.' + a, 1)
three = [''.join(l * 2 for l in r).replace('a', 'w') for r in SIGN for _ in (0, 1)]
for n in ('chest', 'hips'):
    m.ink(n, 'top', three, at=(-1.5, 5.5), lift=.006)
for i, (x, y, z, l, o) in enumerate(((8, -50, 23, 'i', (0, 0, .2)), (-8, -50, 23, 'i', (0, 0, .2)), (0, 21, 7, 'n', (0, .1, -.1)))):
    m.loose(f'bit{i}', Vox({(x, y, z): l}), 'head' if i < 2 else 'tail2', o)

# ---- effects: where the feet and the tusks come down
COL = ('#ffffff', '#c8f3ff', CYAN, '#f7efd8')
HIT = (0, -4.6)
for n in ('ring', 'wide', 'crumb'):
    m.bone('fx_' + n, (*HIT, .06), (*HIT, .5), 'root')
m.fx_ring('fx_ring', (*HIT, .10), 1.35, 26, .20, colours=COL)
m.fx_ring('fx_wide', (*HIT, .07), 2.1, 40, .12, colours=COL)
m.fx_crumbs('fx_crumb', (*HIT, .5), 1.5, 34, (.10, .24), flat=.55, colours=COL)
m.bone('fx_guard', (0, 0, .06), (0, 0, .4), 'root')
m.fx_ring('fx_guard', (0, -.3, .08), 2.9, 52, .17)

m.stance(m.hovering())
feet = [(k, (a + s_, b + s_, k)) for s_ in ('.L', '.R') for a, b, k in (('fore1', 'fore2', 'paw' + s_), ('leg1', 'leg2', 'foot' + s_))]
for k, ch in feet:
    m.ik(k, ch)
wag = lambda a, n=1: [dict(bones=trunk, axis='x', amp=a, cycles=n, lag=.12), dict(bones=['tail1', 'tail2'], axis='y', amp=a * 1.4, cycles=n, lag=.1)]
H = lambda y=0, z=0, rx=0, chest=0, head=0, hz=0, tr=(0, 0, 0, 0), ears=0: {'hips': dict(loc=(0, y, z), rot=(rx, 0, 0)), 'chest': (chest, 0, 0), 'head': (head, 0, hz),
    **{b: (a, 0, 0) for b, a in zip(trunk, tr)}, 'ear.L': (0, 0, -ears), 'ear.R': (0, 0, ears)}
m.clip('idle', 110, {30: H(0, -.03, 0, .6, 1, 3, ears=8), 58: H(0, -.05, 0, 1, 1.5, 0), 84: H(0, -.02, 0, .4, .5, -3, ears=8)}, wave=wag(4), loop=True)
rear = {k: ({10: (0, 0, 0), 18: (0, .15, .75), 24: (0, -.1, .95), 30: (0, -.9, 0), 46: (0, -.9, 0), 54: (0, -.4, .18), 62: (0, 0, 0)} if k.startswith('paw') else
            {30: (0, 0, 0), 36: (0, 0, 0), 62: (0, 0, 0)}) for k, _ in feet}
m.clip('attack', 76, keys({
    10: H(.12, -.10, 2, 2, 6, 0, (6, 6, 4, 0), 6),
    18: H(.30, .16, -14, -10, -10, 0, (-30, -30, -26, -14), 20),
    24: H(.10, .24, -18, -13, -14, 0, (-44, -40, -34, -20), 26),
    30: H(-.75, -.20, 6, 5, -4, 0, (-20, -6, 4, 6), -6),
    34: H(-.80, -.24, 6, 6, -7, 0, (-26, -10, 2, 6), 4),
    46: H(-.75, -.18, 5, 5, -9, 0, (-14, -4, 0, 4), 6),
    62: H(-.10, -.05, 0, 0, 0, 0, (0, 0, 0, 0), 0)}, m.click(28, 46)), ik=rear, wave=wag(4),
    fx=[dict(bone='fx_ring', start=29, peak=36, hold=40, end=50), dict(bone='fx_wide', start=31, peak=40, hold=43, end=53), dict(bone='fx_crumb', start=29, peak=36, hold=39, end=49)], hit=30)
body = [n for n in m.chunks if n != 'loose']
G = H(.10, -.12, 0, 2, 2, 0, (8, 10, 8, 0), -8)
m.clip('defend', 72, keys({8: G, 14: H(), 46: H(), 60: H(0, -.05)}, m.burst(9, 32, 40, body, out=.34, up=.34, stagger=10, centre=(0, -.4, .4), most=.95)),
    fx=[dict(bone='fx_guard', start=7, peak=14, hold=40, end=49)], guard=(10, 43))
m.clip('summon', 68, keys(m.gather(52, body, far=2.4, fly=10), {0: H(), 50: H(), 58: H(.05, .02, -4, -4, -14, 0, (-40, -36, -30, -16), 24), 62: H(.05, .02, -4, -4, -14, 0, (-38, -34, -28, -16), 20)}))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=40, pitch=4, zoom=1.14, shift=(-.09, 0)))
