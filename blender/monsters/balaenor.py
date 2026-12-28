"""Balaenor, Marsh Sentinel - the shoebill of the Bird deck: a statue with a wooden shoe for a beak."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *
from bird import _Mirror

STRAW, HORN, BROWN = '#f0cf86', '#e9c98a', '#8a5a30'
m = Bird('balaenor', 'Balaenor, Marsh Sentinel', deck='Bird', attribute='WATER', type='Winged Beast', level=5, atk=2000, defense=2500, range='melee', reach=3.5,
         accent=HORN, lore='It has stood in the reeds since morning and has not decided anything yet. Those who mistake that for sleep are the reason it is so well fed.')

sp = Spine([(.66, 1.12), (.46, 1.24), (.16, 1.48), (-.06, 1.78), (-.14, 2.06), (-.17, 2.28), (-.26, 2.44), (-.44, 2.46)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.14, 1.5)), ('neck1', Z(-.11, 1.94)), ('head', Z(-.17, 2.26))],
      tail=[(0, .62, 1.13), (0, .86, .98), (0, 1.12, .82)],
      wing=[(.24, .02, 1.88), (.66, .10, 1.88), (1.18, -.04, 1.88), (1.64, -.20, 1.88)],
      leg=[(.20, .12, 1.22), (.22, .26, .72), (.24, .04, .10)], jaw=[(0, -.40, 2.30), (0, -.80, 2.20)])
m.fold.update(R1=(9, -46, 40), R2=(0, 0, 31), R3=64, scale=.70, loc=(0, .10, .03))
m.lag = 2.6
m.settle, m.fine = True, False
m.ready = {'open': 1, 'flap.L': 30, 'flap.R': 20, 'flap': 25, 'sweep': 24, 'twist': 40, 'cup': 40, 'pitch': 17, 'neck': 16, 'head': -16, 'z': -.13, 'fy.L': -.36, 'fy.R': .14, 'necky': 5}

trunk = tube([(0, .74, 1.06), (0, .54, 1.18), (0, .28, 1.36), (0, .05, 1.62), (0, -.08, 1.88), (0, -.14, 2.10), (0, -.17, 2.30)],
             [(.10, .08), (.25, .20), (.37, .34), (.395, .36), (.30, .275), (.205, .20), (.19, .19)], 28, 6)
skull = tube([(0, .02, 2.42), (0, -.12, 2.485), (0, -.30, 2.49), (0, -.46, 2.45), (0, -.54, 2.42)], [(.10, .10), (.215, .19), (.235, .205), (.20, .17), (.14, .12)], 26, 6)
brow = [tube([(q * .09, -.50, 2.565), (q * .20, -.40, 2.605), (q * .235, -.24, 2.59)], [.022, .042, .02], 12, 5) for q in (1, -1)]
tuft = tube([(0, -.06, 2.62), (0, .06, 2.70), (0, .18, 2.70), (0, .28, 2.64)], [(.055, .06), (.048, .045), (.034, .028), (.006, .006)], 14, 6)


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    head = S(s, Z(-.17, 2.24), Z(-.20, 2.34)).astype(np.float32)
    # long pointed feathers that hang on the breast, each with a dark shaft
    br = S(a, 110, 140) * S(s, Z(.14, 1.5), Z(.0, 1.7)) * (1 - S(s, Z(-.13, 2.0), Z(-.16, 2.2)))
    b = tiles(t.wx + 3, z, .115, 2.6)
    t.shade(.5, br * (1 - S(np.where(b['on'], 1, -b['d']), 0, .016)), NAVY)
    t.paint(DEEP, br * t.soft(.007 - np.abs(b['x']) * .115, .003) * .85).light(.25, br * S(b['y'], .6, 1), '#ffffff').raise_(.005, br * b['y'])
    # a pale streak over the eye, dark skin around it
    d = np.hypot((y + .405) / 1.25, z - 2.525)
    t.paint('#2f6ea8', head * (1 - S(d, .085, .125)) * S(x, .10, .14) * .9)
    k = t.shape([(-.52, 2.585), (-.40, 2.635), (-.22, 2.625), (-.08, 2.575), (-.22, 2.595), (-.40, 2.605)], 'side', soft=.012) * head
    t.paint(WHITE, k * .8)
    t.paint(DEEP, S(-y, -.03, -.10) * S(z, 2.60, 2.64) * head * .7)


body = coat(sp, [(0, '#8cc6ec'), (.35, '#dcedf8'), (.9, WHITE), (1.45, '#e8f3fa'), (1.75, '#4aa3df'), (2, '#7cbfe8')], [(0, WHITE), (.4, '#dcebf6'), (.8, '#b3d8f0'), (1.3, '#c8e3f4'), (2, '#a9d3ef')], 108, size=.115,
            show=lambda s, a: .3 + .7 * S(s, .5, .8) * (1 - .5 * S(s, 1.35, 1.6)), after=coat_)
m.trunk([trunk, skull, tuft, *brow], body, voxel=.024, tris=8500, blend=.11)

# ---- the beak: a clog of horn, broad as the head, keeled above, with a nail at the end
def shoe(pts, res=7, seg=26):
    """pts: (y, z of the cutting edge, half width, height). An upside-down boat: flat below, round above with a keel."""
    c = spline(pts, res)
    a = np.linspace(0, np.pi, seg // 2 + 1)
    ring = [(math.copysign(abs(math.cos(q)) ** .72, math.cos(q)), math.sin(q) ** .85 + .10 * math.exp(-((q - np.pi / 2) / .16) ** 2)) for q in a]
    ring += [(x, -.10) for x in np.linspace(-.9, .9, seg // 2 - 2)]
    v, f, own, k = [], [], [], len(ring)
    for y, z, w_, h in c:
        for x, u in ring:
            v.append((x * w_, y, z + u * h))
    n = len(c)
    for i in range(n - 1):
        for j in range(k):
            f.append((i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j))
    f += [tuple(range(k))[::-1], tuple(range((n - 1) * k, n * k))]
    g = Geo(np.array(v), f, sharp=180)
    vol = sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]]) + np.cross(g.v[q[2]], g.v[q[3]])) for q in f if len(q) == 4)
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    return g


up = shoe([(-.36, 2.375, .16, .22), (-.50, 2.355, .205, .195), (-.68, 2.325, .225, .175), (-.86, 2.300, .205, .165), (-.99, 2.270, .150, .155), (-1.07, 2.215, .075, .150), (-1.09, 2.130, .028, .120), (-1.085, 2.075, .006, .02)])
lo = shoe([(-.36, 2.365, .15, -.10), (-.50, 2.345, .192, -.105), (-.68, 2.315, .212, -.105), (-.86, 2.290, .190, -.085), (-.98, 2.268, .120, -.05), (-1.03, 2.262, .03, -.01)])


def clog(t):
    y, z = t.wy, t.wz
    t.paint(t.ramp(y, [(-1.09, '#b98a4a'), (-.98, STRAW), (-.75, '#f3dca6'), (-.55, HORN), (-.42, '#a9b8c4')]))
    # smoky streaks that run along the horn, and growth lines at the root
    k = S(t.noise(.055, 4, 2, stretch=(1, 7, 1)), .15, .75)
    t.paint('#6f7f90', k * .50 * (1 - S(np.abs(t.wx), .19, .23) * .5))
    b = S(t.noise(.09, 9, 2, stretch=(1, 3, 1)), .5, .95)
    t.paint(BROWN, b * .55)
    keel = S(.022 - np.abs(t.wx), 0, .012) * S(t.n[:, 2], .1, .5)
    t.light(.5, keel, '#fff6dc').raise_(.004, keel)
    edge = np.interp(-y, [.36, .50, .68, .86, .99, 1.07, 1.09], [2.375, 2.355, 2.325, 2.300, 2.270, 2.215, 2.13])
    lip = t.soft(.016 - np.abs(z - edge - .012), .004) * (y > -1.03)
    t.paint('#c79a52', lip * .8).raise_(.004, lip)
    nail = S(-y, .985, 1.01)
    t.paint('#7a4a26', nail * .75).light(.35, nail * S(t.n[:, 1], -.4, -.95), '#ffe6b0')
    slot = t.line([(-.565, 2.50), (-.625, 2.475)], .014, 'side')
    t.shade(.9, slot, '#201008').raise_(-.005, slot)
    t.shade(.35, S(y, -.47, -.40), NAVY)


m.add(up.use('bone').surface('smooth').brush(clog), 'head')
m.add(lo.use('bone').surface('smooth').brush(lambda t: (clog(t), t.shade(.22, 1., BROWN))), 'jaw')
ax = (.80, -.60, .05)
m.eyes((.183, -.405, 2.525), .066, ax, eye_paint(('#fff3c0', '#f0c040'), ax, pupil=.27, wide=.66), flat=.72)

def mist(t, q, v, m_, T):
    """Morning mist: three long soft banks that lie across the dark quills; the back itself is all white with it."""
    up = T * S(v, .02, .06)
    with _Mirror(t):
        x, y = t.w[:, 0] - .24, t.w[:, 1]
        for y0, x0, x1, w in ((.32, .95, 1.75, .060), (.56, .55, 1.50, .072), (.80, 1.05, 2.15, .060)):
            along = np.clip((x - x0) / (x1 - x0), 0, 1)
            wide = w * np.sqrt(np.clip(4 * along * (1 - along), 0, 1)) * (1 + .22 * np.sin(x * 17 + y0 * 20))
            bank = t.soft(wide - np.abs(y - y0 - .03 * np.sin(x * 7)), .010)
            t.paint('#e6f3fb', bank * up * .88)


# ---- wings: broad boards
N, A = 16, 8
w = Quills(N, *plan(N, A, .94, .36, .74, 1.16, last=74), thick=[(0, .075), (A, .055), (N, .022)], notch=[(0, .055), (A, .08), (11, .16), (N, .40)], camber=.11, arch=.04, cols=5, rows=9)
m.wings(w, 4, A, quill_paint(w, [(0, NAVY), (.5, '#1c5792'), (1, '#12365f')], [(0, WHITE), (.35, '#cfe4f3'), (.7, '#7fb0d6'), (1, '#3a6f9e')], tip=('#12365f', .78),
                             rows=[dict(end=[(0, .60), (N, .46)], c=[(0, NAVY), (1, '#4aa3df')], u=[(0, '#e4f0f9')]), dict(end=[(0, .38), (N, .30)], per=1.5, c=[(0, '#a5d0ee'), (.7, '#dcedf8'), (1, WHITE)], u=[(0, WHITE)])],
                             sign=(4.6, 5.4, 0), size=.09, over=mist))
tl = Quills(7, [(0, -.13, 0), (7, .13, 0)], [(0, -16), (7, 16)], [(0, .50), (3.5, .56), (7, .50)], thick=.026, notch=.08, camber=.05, cols=6, rows=8)
g = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, '#5fb0e4'), (1, DEEP)], [(0, WHITE), (1, '#9cc6e4')], tip=(NAVY, .72), rows=[dict(end=.38, c=[(0, DEEP), (1, '#7cbfe8')])], size=.08))
g.rot(-32).move(0, .58, 1.14)
y = g.v[:, 1]
g.w = ('own', ['hips', 'tail1', 'tail2'], np.stack([1 - S(y, .62, .74), S(y, .62, .74) * (1 - S(y, .80, 1.0)), S(y, .80, 1.0)]))
m.add(g)

# ---- legs: thin and dark, with very long toes for floating reeds
thigh = tube([(.17, .07, 1.36), (.20, .16, 1.10), (.218, .25, .84), (.22, .26, .70)], [(.19, .21), (.165, .18), (.09, .095), (.055, .055)], 20, 7, sharp=180)


def breeches(t):
    g_ = tiles(t.around(), t.z, .10, 1.6)
    t.paint(t.ramp(t.wz, [(.7, '#3b90cc'), (1.0, '#8cc6ec'), (1.35, '#cfe4f3')])).shade(.4, t.hollow, NAVY)
    t.shade(.32, 1 - S(np.where(g_['on'], 1, -g_['d']), 0, .018), DEEP).light(.2, S(g_['y'], .6, 1), '#ffffff').raise_(.005, g_['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.40, r=.045, leg=(.055, .050), claw=.20, back=.7, paint='#4f7ea8', dark='#17314f', scute=.075)

# ---- effects: the clap of the beak, water rings of the marsh
m.bone('fx_clap', (0, -2.55, 1.0), (0, -2.55, 1.4), 'root')
m.bone('fx_ring', (0, -2.3, .03), (0, -2.3, .4), 'root')
m.bone('fx_drops', (0, -2.4, .05), (0, -2.4, .5), 'root')
m.add(gust(.55, .85, 200, 340, WHITE, .8).move(0, -2.55, 1.0) + gust(.55, .85, 20, 160, '#fff0c8', .8).move(0, -2.55, 1.0), 'fx_clap')
m.add(ripple(.7, .16, WHITE, .7).move(0, -2.3, .02) + ripple(1.1, .14, SKY, .55).move(0, -2.3, .015), 'fx_ring')
m.add(drops(14, 9, .6, .055).move(0, -2.4, .05), 'fx_drops')

m.tuckway = (0, .3, .4)
# it stands like a statue; only the head tilts, and once the beak claps
m.act('idle', 120, {'headr': {24: 0, 40: 20, 64: 20, 76: 0}, 'heady': {24: 0, 40: 10, 64: 10, 76: 0}, 'head': {84: 0, 90: -10, 100: -4, 110: 0}, 'jaw': {86: 0, 89: 14, 92: 1, 95: 13, 98: 0}},
      loop=True, wave={'chest': (1.2, 2, 0), 'z': (.010, 2, .25), 'neck': (1.0, 2, .1)})
# the collapse: the whole bird falls forward on its prey, wings out, beak first
m.act('attack', 78, {
    'z': {12: -.16, 21: .14, 26: .10, 31: -.10, 34: -.22, 40: -.16, 50: -.06, 66: 0}, 'y': {12: .20, 21: -.02, 26: -.45, 31: -1.02, 35: -1.12, 41: -.98, 52: -.45, 66: 0}, 'pitch': {12: -10, 21: -16, 26: 2, 31: 30, 35: 38, 41: 28, 52: 6, 66: 0},
    'neck': {12: -8, 21: -20, 26: -10, 31: 26, 35: 30, 41: 18, 50: 4, 64: 0}, 'head': {12: 14, 21: 6, 26: -18, 31: -34, 35: -24, 50: 0, 64: 0}, 'headr': {35: 0, 38: 18, 42: -18, 46: 10, 51: 0}, 'jaw': {14: 0, 22: 30, 29: 38, 31: 0, 44: 0, 47: 16, 50: 0, 53: 14, 56: 0},
    'open': {8: 0, 17: 1, 46: 1, 64: 0}, 'flap': {8: 0, 19: 60, 25: 52, 31: -10, 35: 6, 41: 44, 48: 30, 64: 0}, 'twist': {14: 0, 24: 22, 31: 8, 41: 24, 48: 10, 62: 0}, 'sweep': {22: 0, 31: 24, 46: 10, 60: 0},
    'fan': {16: 1.5, 44: 1.5, 62: 1}, 'tail': {22: 16, 31: -20, 38: 6, 46: 0},
    'fy.R': {16: 0, 23: -.45, 29: -.90, 44: -.90, 52: -.45, 60: 0}, 'fz.R': {16: 0, 23: .30, 29: 0, 44: 0, 52: .22, 60: 0}, 'fy.L': {30: 0, 60: 0}}, step=1, hit=31)
m.act('defend', 72, {'hug': {4: 0, 15: 1, 52: 1, 66: 0}, 'z': {14: -.20, 21: -.25, 52: -.20, 66: 0}, 'y': {14: .06, 20: .16, 28: .10, 52: .08, 66: 0}, 'pitch': {14: 6, 20: -3, 28: 3, 52: 3, 66: 0},
                     'neck': {15: -6, 52: -6, 66: 0}, 'necky': {15: 14, 52: 14, 66: 0}, 'heady': {15: 40, 52: 40, 66: 0}, 'head': {15: 16, 52: 16, 66: 0}}, guard=(15, 52))
# too heavy to land well: the great bird comes in low, touches down, has to run it off in four long steps with the wings beating backwards, nearly falls over its own beak and stands up again as if nothing had been
fl = {0: 1.05, 9: .84, 15: .84, 22: .20, 27: .20, 34: None}
fr = {0: 1.20, 9: 1.06, 16: .52, 21: .52, 28: None}
m.act('summon', 68, {
    'y': {0: 1.45, 6: 1.18, 10: .96, 16: .64, 22: .32, 28: .02, 33: -.20, 38: -.24, 46: .06, 56: None}, 'z': {0: 1.05, 5: .55, 9: .08, 12: -.24, 16: -.08, 19: -.26, 22: -.09, 25: -.27, 29: -.13, 35: -.40, 45: -.05, 56: None},
    'pitch': {0: 8, 6: -18, 10: -6, 16: 22, 22: 27, 28: 34, 34: 50, 38: 48, 46: 2, 56: None}, 'roll': {0: 0, 12: 7, 18: -7, 24: 7, 31: -5, 40: 0}, 'neck': {0: 6, 10: 26, 20: 4, 34: -14, 46: 26, 58: None}, 'head': {0: -8, 20: -24, 34: -34, 46: -4, 58: None},
    'jaw': {28: 0, 34: 26, 42: 4, 48: 18, 52: 0}, 'open': {0: 1}, **{'flap' + sd: {0: 30, 5: 58, 9: -12, 13: 54, 17: -8, 21: 52, 25: -6, 29: 58, 36: 70, 46: 40, 56: None} for sd in ('', '.L', '.R')}, 'sweep': {0: 6, 8: -14, 30: -14, 36: -24, 48: None}, 'twist': {0: 10, 7: 46, 32: 44, 48: None}, 'cup': {0: 4, 34: 4, 50: None},
    'fan': {0: 1.4, 8: 2.2, 34: 2, 50: None}, 'tail': {0: 6, 8: 34, 20: 14, 35: -26, 46: 18, 56: 0},
    'air': {0: 1, 8: 1, 9: 0}, 'tuck': {0: .4, 6: 0}, 'fy.L': fl, 'fz.L': {0: .001, 15: .001, 18: .36, 22: .001, 27: .001, 30: .28, 34: .001}, 'fy.R': fr, 'fz.R': {0: .30, 9: .30, 12: .36, 16: .001, 21: .001, 24: .36, 28: .001},
    'toes': {0: 30, 6: -24, 12: 0}, 'necky': {0: .001, 36: .001, 48: 26, 56: None}}, step=1)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, card=dict(clip='attack', frame=24, yaw=38, pitch=2, zoom=1.1), soft=1)
