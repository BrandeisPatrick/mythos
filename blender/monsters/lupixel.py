"""Lupixel, Runner of the Side-Scroll: a whole wolf, true to life, seen through big pixels. It prowls: head low, one paw in front."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.pixel import *

m = Pixel('lupixel', 'Lupixel, Runner of the Side-Scroll', attribute='WIND', type='Arcade Beast', level=5, atk=2300, defense=1500,
          accent='#ffc23a', range='melee', reach=4.4,
          lore='It has run from left to right since the first evening, and the world has always been drawn just ahead of its paws. Once it turned round. Nothing was there but the way it had come.')
m.letter('n', ['#050d24', '#0a1838', '#10264f', '#19376a', '#2d5590'])          # night blue of the back
FX = {'.L': (-13.5, 4), '.R': (-7, 4)}                                         # where the front paws stand
HX = {'.L': (9, 4), '.R': (17, 4)}
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', c(0, 10, 18), c(0, 10, 22), 'root')
m.bone('chest', c(0, 0, 18), c(0, -8, 19), 'hips')
m.bone('neck', c(0, -11, 20), c(0, -18, 23), 'chest')
m.bone('head', c(0, -19, 24), c(0, -28, 23), 'neck')
m.bone('jaw', c(0, -23, 22), c(0, -30, 20), 'head')
tail = m.chain('tail', [c(0, 15, 20), c(0, 20, 18.5), c(0, 26, 15), c(0, 33, 13)], 'hips')
for q, s_ in ((1, '.L'), (-1, '.R')):
    f, h = FX[s_][0], HX[s_][0]
    m.bone('fore1' + s_, c(4 * q, -8, 17), c(4 * q, (f - 8) / 2 + 2, 9.5), 'chest')
    m.bone('fore2' + s_, c(4 * q, (f - 8) / 2 + 2, 9.5), c(4 * q, f + 1, 2), 'fore1' + s_)
    m.bone('paw' + s_, c(4 * q, f + 1, 2), c(4 * q, f - 3, .4), 'fore2' + s_)
    m.bone('leg1' + s_, c(4 * q, 11, 17), c(4 * q, h - 4.5, 11), 'hips')
    m.bone('leg2' + s_, c(4 * q, h - 4.5, 11), c(4 * q, h + 2, 5.5), 'leg1' + s_)
    m.bone('foot' + s_, c(4 * q, h + 2, 5.5), c(4 * q, h - 1, .4), 'leg2' + s_)

L = {
    'chest': [[(0, -9, 17.6, 6.0, .86), (0, -3, 18.2, 5.6, .84), (0, 2, 18.8, 4.6, .84)]],
    'hips': [[(0, 4, 18.8, 4.5, .84), (0, 10, 18.6, 4.9, .84), (0, 13, 18.4, 4.2, .86)]],
    'neck': [[(0, -11, 20.4, 5.4, .86), (0, -17, 23.2, 4.7, .88)], [(0, -13, 16, 3.8, .8), (0, -17, 19.5, 3.8, .9)]],
    'head': [[(0, -20, 25, 4.0, 1.0), (0, -22.5, 24.6, 3.4, 1.0)], [(0, -24, 23.8, 2.5, .95), (0, -28.6, 22.9, 1.75, 1.0)]],
    'tail1': [[(0, 15.5, 19.6, 1.8), (0, 20, 18.4, 2.6)]],
    'tail2': [[(0, 21, 18, 2.9), (0, 26, 15.2, 3.0)]],
    'tail3': [[(0, 27, 14.6, 2.8), (0, 34, 12.6, .9)]],
}
for q, s_ in ((1, 'L'), (-1, 'R')):
    f, h = FX['.' + s_][0], HX['.' + s_][0]
    k = (f - 8) / 2 + 2
    L['fore1' + s_] = [[(4.2 * q, -8, 16.5, 3.5, .8), (4 * q, k, 10, 1.9)]]
    L['fore2' + s_] = [[(4 * q, k, 9, 1.7), (4 * q, f + 1, 3, 1.25)]]
    L['paw' + s_] = [[(4 * q, f + 1, 2, 1.35), (4 * q, f - 1.6, .8, 1.45)]]
    L['leg1' + s_] = [[(4.0 * q, 11, 16.4, 4.2, .74), (4 * q, h - 4, 11.6, 2.4, .9)]]
    L['leg2' + s_] = [[(4 * q, h - 3.6, 10.6, 1.9), (4 * q, h + 2, 6, 1.3)]]
    L['foot' + s_] = [[(4 * q, h + 2, 5, 1.25), (4 * q, h + 1, 2, 1.2), (4 * q, h - 1.6, .8, 1.45)]]


def coat(x, y, z, n, part):
    """The coat of a grey wolf in blue: night on the back, sky on the flanks, snow below and in the face."""
    ax, up = np.abs(x), n[:, 2]
    o = np.full(len(x), 'c', dtype='<U1')
    step = (np.abs(x * 3 + y * 5) % 4 == 0) * 1.                               # the edge of the saddle runs in teeth, like fur
    if part in ('chest', 'hips', 'neck'):
        top_ = np.interp(y, [-18, -11, -3, 4, 13], [25.6, 22.6, 20.8, 20.8, 20.4])
        o[z + step >= top_] = 'n'
        low = np.interp(y, [-18, -12, -9, 0, 6, 13], [21, 18.5, 13.4, 14, 15, 14.6])
        o[z - step < low] = 'w'
    elif part.startswith('tail'):
        mid = np.interp(y, [15, 20, 26, 34], [19.6, 18.4, 15.2, 12.6])
        o[z >= mid + .5 + step] = 'n'
        o[z < mid - 1.5] = 'w'
        if part == 'tail3':
            o[y + step * 2 >= 31] = 'n'
    elif part == 'head':
        o[(z >= 26) | (ax <= 1) & (z >= 24)] = 'n'
        o[(z <= 23) | (y >= -23) & (ax >= 3) & (z <= 24)] = 'w'
        o[(y <= -24) & (z >= 24) & (ax >= 1)] = 'c'
    else:
        o[z - step <= 7] = 'w' if part[:3] in ('paw', 'foo') else 'c'
        if part[:4] in ('fore', 'leg2', 'foot', 'pawL', 'pawR'):
            o[(z <= 6)] = 'w'
        if part.startswith('leg1'):
            o[(z + step >= 20)] = 'n'
    return o


B = sculpt(L, 1.7, coat)
h = B['head']
for q in (1, -1):                                                           # ears, brow, eyes, nose, fangs
    h.box((2 * q, 4 * q), (-20, -18), (28, 29), 'n').box((3 * q, 4 * q), (-20, -19), (30, 31), 'n').box(4 * q, (-20, -19), 32, 'n').box(3 * q, -21, (28, 30), 'd')
    h.box((2 * q, 3 * q), -25, 26, 'n').box((2 * q, 3 * q), (-25, -24), 25, 'k').box(3 * q, (-24, -23), 25, 'k').box(4 * q, (-23, -21), 26, 'n')
    h.c[3 * q, -25, 25] = h.c[3 * q, -24, 25] = 'e'
    h.box(q, -29, 21, 'w').box(q, -26, 21, 'w')
h.box((-1, 1), -31, (23, 24), 'k').box((-1, 1), -30, 24, 'k')
h.cut(lambda x, y, z: y <= -24 and z <= 21 and not (abs(x) == 1 and y in (-29, -26)))
j = Vox().box((-1, 1), (-27, -22), 19, 'w').box((-1, 1), (-28, -22), 20, 'w').box(0, (-27, -23), 20, 'k').box((-2, 2), (-23, -21), (20, 21), 'w')
j.cut(lambda x, y, z: (x, y, z) in h.c)
CH = dict(chest=4, hips=3, neck=3, head=3)
for n, v in B.items():
    bone = n if n in m.bones else n[:-1] + '.' + n[-1]
    m.part(n, v, bone, 0 if n[:4] in ('pawL', 'pawR') or n.startswith('foot') else CH.get(n, 1))
    if n == 'head':
        m.part('jaw', j, 'jaw', 1)
for n in ('chest', 'hips'):
    m.sign(n, 'top', (0, 3))
for q in (3, -3):
    m.ink('head', 'front', ['x...'] if q > 0 else ['...x'], at=(q, 25), x='#fff6d8')
for i, (x, y, z, l, o) in enumerate(((0, 35, 13, 'n', (0, .1, 0)), (0, 35, 12, 'c', (0, .3, -.1)), (1, 34, 14, 'n', (.1, .2, .1)))):
    m.loose(f'bit{i}', Vox({(x, y, z): l}), tail[2], o)

# ---- effects: three claw marks of cubes
COL = ('#ffffff', '#c8f3ff', CYAN, '#ffc23a')
Y0 = -4.4
m.bone('fx_claw', (0, Y0, 1.3), (0, Y0, 1.7), 'root')
for i in range(3):
    m.cubes_fx('fx_claw', [(round((-.6 + i * .46 + .7 * t) / .03) * .03, Y0 - .35 * math.sin(math.pi * t), round((2.1 - 1.7 * t) / .03) * .03, .05 + .13 * math.sin(math.pi * min(t * 1.1, 1))) for t in np.linspace(0, 1, 14)], colours=COL, seed=i)
m.bone('fx_crumb', (0, Y0, .4), (0, Y0, .8), 'root')
m.fx_crumbs('fx_crumb', (0, Y0, .5), .9, 24, colours=COL)
m.fx_ring('fx_crumb', (0, Y0, .07), 1.05, 22, .12, colours=COL)
m.bone('fx_guard', (0, .1, .06), (0, .1, .4), 'root')
m.fx_ring('fx_guard', (0, .1, .08), 2.4, 44, .13)

m.stance(m.hovering())
paws = [(k, (a + s_, b + s_, k)) for s_ in ('.L', '.R') for a, b, k in (('fore1', 'fore2', 'paw' + s_), ('leg1', 'leg2', 'foot' + s_))]
for k, ch in paws:
    m.ik(k, ch)
wag = lambda a, n=1, ax='z': [dict(bones=tail, axis=ax, amp=a, cycles=n, lag=.13)]
H = lambda y, z, rx=0, chest=0, neck=0, head=0, jaw=0, rz=0, hz=0, **k: {'hips': dict(loc=(0, y, z), rot=(rx, 0, rz)), 'chest': (chest, 0, 0), 'neck': (neck, 0, hz * .5), 'head': (head, 0, hz), 'jaw': (jaw, 0, 0),
                                                                         **{n.replace('_', '.'): r for n, r in k.items()}}
m.clip('idle', 96, {28: H(0, -.03, 0, 1, 2, -2, 5), 52: H(0, -.05, 0, 1.5, 3, -3, 8, hz=5), 74: H(0, -.02, 0, .5, 1, -1, 3, hz=2)}, wave=wag(5), loop=True)
leap = {}
for k, _ in paws:
    fr = k.startswith('paw')
    leap[k] = {14: (0, 0, 0), 17: (0, -.3 if fr else 0, .3 if fr else 0), 19: .0, 25: .0, 28: 1, 29: (0, -1.7, 0), 40: (0, -1.7, 0), 45: (0, -1.0, .22 if fr else .12), 51: (0, 0, 0)}
m.clip('attack', 62, keys({
    8: H(.18, -.16, 0, 6, 8, -10, 0),
    14: H(.36, -.32, -4, 10, 10, -14, 4),
    20: H(-.6, .55, -20, -8, -12, 10, 26, fore1_L=(-46, 0, 0), fore2_L=(26, 0, 0), fore1_R=(-70, 0, 0), fore2_R=(30, 0, 0), leg1_L=(44, 0, 0), leg1_R=(34, 0, 0), leg2_L=(-10, 0, 0), leg2_R=(-14, 0, 0)),
    25: H(-1.5, .50, 8, 6, 4, -8, 34, fore1_L=(-26, 0, 0), fore2_L=(10, 0, 0), fore1_R=(-40, 0, 0), fore2_R=(4, 0, 0), leg1_L=(40, 0, 0), leg1_R=(24, 0, 0), leg2_L=(-10, 0, 0), leg2_R=(-10, 0, 0)),
    29: H(-1.75, -.20, 8, 7, 12, -14, 0, fore1_L=(0, 0, 0), fore2_L=(0, 0, 0), fore1_R=(0, 0, 0), fore2_R=(0, 0, 0), leg1_L=(0, 0, 0), leg1_R=(0, 0, 0), leg2_L=(0, 0, 0), leg2_R=(0, 0, 0)),
    38: H(-1.72, -.14, 5, 4, 6, -8, 8),
    46: H(-.8, .12, -4, 0, 0, 0, 0), 54: H(0, -.06, 0, 2, 2, -2, 0)}, m.click(24, 36)), ik=leap, wave=wag(9, 1, 'x'),
    fx=[dict(bone='fx_claw', start=23, peak=27, hold=30, end=37), dict(bone='fx_crumb', start=26, peak=31, hold=33, end=41)], hit=26)
body = [n for n in m.chunks if n != 'loose']
m.clip('defend', 60, keys({6: H(.10, -.14, 0, 4, -4, 4), 11: H(0, 0), 40: H(0, 0)},
    m.burst(8, 28, 35, body, out=.42, up=.5, stagger=8, centre=(0, 0, .8), most=.75)), wave=wag(4), fx=[dict(bone='fx_guard', start=6, peak=12, hold=35, end=43)], guard=(9, 37))
m.clip('summon', 62, keys(m.gather(46, body, far=1.6), {0: H(0, 0), 46: H(0, 0), 53: H(.05, -.04, -3, -6, -20, -14, 24), 57: H(.05, -.04, -3, -6, -20, -14, 22)}), wave=wag(5))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=40, pitch=4, zoom=1.2))
