"""Marchipane: a wedding cake that armed itself. An upright dragon of dark tempered chocolate: the tiers sit on its shoulders and tail as armour,
the cut face of the cake is its belly, the wings are boiled berry sugar in lead, like church glass."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

m = Monster('torteron', 'Marchipane, the Seven-Tier Castle', deck='Candy', role='ace', attribute='EARTH', type='Beast', level=8,
            atk=2700, defense=3000, accent='#ff8fc0', range='ranged',
            lore='It was baked for the wedding of two kingdoms that went to war before the cake was cut. It has carried the feast ever since, and no guest who raised a fork against it has been seen again.')
SP = [(0, .50, 1.42), (0, .36, 1.95), (0, .02, 2.60), (0, -.02, 3.02)]           # pelvis, waist, chest, root of the neck
NK = [(0, -.04, 2.95), (0, .06, 3.32), (0, -.12, 3.66), (0, -.42, 3.86)]
HEAD = np.array((0, -.50, 3.90))
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', SP[0], SP[1], 'root')
m.bone('waist', SP[1], (0, .16, 2.35), 'hips')
m.bone('chest', (0, .16, 2.35), SP[3], 'waist')
neck = m.chain('neck', NK, 'chest')
m.bone('head', HEAD, HEAD + (0, -.6, 0), neck[-1])
m.bone('jaw', HEAD + (0, .06, -.10), HEAD + (0, -.6, -.16), 'head')
TL = [(0, .62, 1.42), (0, 1.16, 1.05), (0, 1.78, .74), (0, 2.40, .66), (0, 2.95, .90), (0, 3.30, 1.38)]
tail = m.chain('tail', TL, 'hips')
LEG = [(.44, .46, 1.46), (.92, -.02, 1.16), (.86, .50, .62), (.90, .16, .32)]
m.chain('leg', LEG[:3], 'hips', '.L')
m.bone('foot.L', LEG[2], LEG[3], 'leg2.L')
ARM = [(.80, .04, 2.78), (1.22, .22, 2.28), (1.20, -.42, 1.98)]
m.chain('arm', ARM, 'chest', '.L')
WD = np.subtract(ARM[2], ARM[1]) / np.linalg.norm(np.subtract(ARM[2], ARM[1]))
m.bone('hand.L', ARM[2], ARM[2] + WD * .3, 'arm2.L')
ROOT, ELB = np.array((.34, .42, 2.86)), np.array((1.36, .98, 4.02))
TIPS = [(1.62, 1.20, 5.62), (3.02, 1.52, 5.10), (3.72, 1.66, 3.72), (3.16, 1.62, 2.34)]
m.bone('wing1.L', ROOT, ELB, 'chest')
m.bone('wing2.L', ELB, np.add(ELB, (1.2, .3, .5)), 'wing1.L')
m.mirror_bones()
for i in range(3):
    m.bone(f'fx_wave{i + 1}', (0, -2.5 - 1.5 * i, 0), (0, -2.5 - 1.5 * i, .5), 'root')
m.bone('fx_burst', (0, -6.0, 1.2), (0, -6.0, 1.7), 'root')
m.bone('fx_ward', (0, -2.0, 1.9), (0, -2.0, 2.5), 'root')

# ---- the body: one skin of dark chocolate
up_ = (0, 1, 0)
trunk = fuse([tube([SP[0], SP[1], (0, .16, 2.35), (0, 0, 2.75), (0, .02, 3.0)], [(.50, .46), (.44, .40), (.62, .50), (.74, .50), (.40, .36)], 24, 4, up=up_),
              tube([(-.86, .06, 2.78), (0, .02, 2.86), (.86, .06, 2.78)], [.28, .40, .28], 18, 4),
              tube([(.10, -.34, 2.62), (.42, -.30, 2.66), (.70, -.12, 2.70)], [.22, .30, .22], 14, 3), tube([(-.10, -.34, 2.62), (-.42, -.30, 2.66), (-.70, -.12, 2.70)], [.22, .30, .22], 14, 3),
              tube([(0, .02, 2.8), *NK[1:], tuple(HEAD + (0, .1, 0))], [.42, .34, .27, .24, .22], 18, 4),
              tube([(0, .4, 1.5), *TL[1:]], [.46, .36, .26, .18, .12, .07], 18, 5)], voxel=.045, smooth=5, tris=4300)
m.add(dough(trunk, noir(.3, 3.2, scale=.15)), bones=['hips', 'waist', 'chest', *neck, *tail], power=6)
BP = [(0, .06, 1.22), (0, -.02, 1.62), (0, -.10, 2.05), (0, -.32, 2.50), (0, -.36, 2.92), (0, -.30, 3.28), (0, -.40, 3.58)]
m.add(cake_belly(BP, [.24, .33, .36, .40, .36, .25, .15], 10, flat=.66), bones=['hips', 'waist', 'chest', *neck], power=6)

# ---- the core of light, held by two plates of the breast
st, ge = gemstone(.17)
for g in (st, ge):
    m.add(g.rot(-8).move(0, -.63, 2.66), 'chest')
br = [(.10, .30), (.52, .36), (.72, .10), (.60, -.26), (.30, -.42), (.12, -.20)]
m.add(shell(br, .06, .12, .034).rot(-14, 0, 24).move(.0, -.50, 2.72), 'chest', mirror=True)

# ---- the tiers: two on each shoulder, three down the tail
def place(gs, at, axis, bone, mirror=False, face=(0, -1, 0)):
    for g in gs:
        m.add(g.aim(at, axis, face), bone, mirror=mirror)


SA = np.array((.78, .04, .62))
SA /= np.linalg.norm(SA)
S0 = np.array((.84, .06, 2.76))
place(storey(.58, .36, 8, seed=3, deep=(.05, .24), width=.17), S0, SA, 'chest', True)
place(storey(.37, .26, 6, (BERRY, BLOOD, '#ff7a98'), 5, (.03, .13), .22, 34), S0 + SA * .34, SA, 'chest', True)
hp = S0 + SA * .57
m.add(horn([hp - SA * .05, hp + SA * .22 + (.02, .02, .06), hp + SA * .46 + (.02, .14, .26), hp + SA * .52 + (-.02, .34, .62)], [.20, .165, .10, 0], (.10,), section=star(5, .16, 4), twist=120), 'chest', mirror=True)
for i, (k, R, h) in enumerate(((0, .60, .26), (1, .45, .24), (2, .33, .22))):
    a, b = np.array(TL[k]), np.array(TL[k + 1])
    d = (b - a) / np.linalg.norm(b - a)
    place(storey(R, h, 9 - i, (PINK, DEEP, '#ffc6de') if i != 1 else (BERRY, BLOOD, '#ff7a98'), 7 + i, (.03, .12), .16, 44 - 6 * i), a + d * (.40 if k == 0 else .30), -d, tail[k], face=(0, 0, 1))

# ---- neck guard: plates that overlap down the back, from the skull to the wings
for i, (k, w, h) in enumerate(((2, .20, .34), (1, .27, .40), (0, .36, .50))):
    a, b = np.array(NK[k]), np.array(NK[k + 1])
    mid = (a + b) / 2
    o = [(-w, .02), (-w * .8, h * .42), (0, h * .62), (w * .8, h * .42), (w, .02), (w * .5, -h * .28), (0, -h * .62), (-w * .5, -h * .28)]
    m.add(shell(o, .05, .13, .028).rot(0, 0, 180).rot(-22 + 14 * i).move(*(mid + (0, .30 + .05 * i, .06))), neck[k])

# ---- the head: a wedge under a brow like a blade
H = lambda x, y, z: tuple(HEAD + (x, y, z))
sk = skull([(.30, .17, .16, .02, -.10, 2, 2), (.14, .27, .27, .04, -.10, 2.2, 3), (-.08, .30, .31, .04, -.06, 2.4, 5), (-.34, .235, .235, .02, -.05, 2.6, 6),
            (-.62, .165, .155, .01, -.05, 2.6, 6), (-.88, .135, .125, .01, -.05, 2.4, 6), (-1.04, .085, .07, .0, -.045, 2, 4)])


def face_(t):
    temper(t, t.n[:, 2] * .75 + .1)
    t.paint('#1c050c', smoothstep(-t.n[:, 2], .55, .85))
    b = t.shape([(-.98, .06), (-.55, .145), (-.30, .235), (-.02, .31), (.2, .28), (-.05, .33)], 'side', on=(t.x, t.y, t.z))
    r = t.soft(.045 + .05 * smoothstep(t.y, -.9, -.1) - np.abs(t.x), .005) * smoothstep(t.n[:, 2], .3, .5)      # a blade of glaze down the ridge of the nose
    t.shade(.5, t.soft(.07 + .05 * smoothstep(t.y, -.9, -.1) - np.abs(t.x), .012) * smoothstep(t.n[:, 2], .3, .5), '#1c0410')
    t.paint(t.ramp(t.y, [(-1, '#ffc6de'), (-.3, PINK), (.2, DEEP)]), r).raise_(.010, r)
    n = t.soft(.032 - np.hypot(t.y + .93, (t.z - .055) * 1.7), .005)
    t.paint('#12030a', n).raise_(-.012, n)
    e = t.band(t.z, -.028, .030, .004) * t.soft(np.abs(t.n[:, 0]) - .15, .1) * t.soft(.05 - t.y, .02)
    t.paint(TRIM, e).raise_(.006, e)


m.add(icing(sk.copy(), face_).move(*HEAD), 'head')
JR = 24
jw = skull([(.16, .19, -.02, -.10, -.20, 5, 2), (-.05, .235, -.02, -.10, -.24, 6, 2.2), (-.34, .19, -.02, -.07, -.18, 6, 2.2), (-.64, .135, -.02, -.06, -.145, 6, 2.2), (-.86, .11, -.02, -.055, -.14, 5, 2), (-.98, .06, -.02, -.05, -.10, 3, 2)])


def chin_(t):
    temper(t, t.n[:, 2] * .5 + np.abs(t.n[:, 0]) * .5 - .1)
    t.paint('#3a0814', smoothstep(t.n[:, 2], .55, .85))
    e = t.band(t.z, -.045, .028, .004) * t.soft(np.abs(t.n[:, 0]) - .15, .1)
    t.paint(TRIM, e).raise_(.006, e)


m.add(dough(jw, chin_).move(*(HEAD + (0, 0, -.045))), 'jaw')
arch = lambda w, y0, z: [(w * a, y0 + b, z) for a, b in ((1.0, .0), (.98, -.18), (.80, -.42), (.60, -.66), (.48, -.86), (.22, -.97), (0, -1.0), (-.22, -.97), (-.48, -.86), (-.60, -.66), (-.80, -.42), (-.98, -.18), (-1.0, .0))]
big = lambda k: .10 + .10 * math.exp(-((abs(k - .5) - .13) / .045) ** 2) + .045 * math.exp(-((abs(k - .5) - .32) / .05) ** 2) - .04 * math.exp(-((k - .5) / .05) ** 2)
m.add(fangs([H(*p) for p in arch(.235, -.02, -.04)], 19, big, .055, True, (0, .18, 0)), 'head')
m.add(fangs([H(*p) for p in arch(.205, -.02, -.065)], 17, lambda k: big(k) * .8, .05, False, (0, .12, 0)), 'jaw')
fc = (.80, -.60, .10)
slits(m, 'head', sk.copy().move(*HEAD), H(.2, -.36, .115), fc, .125, -16, .40)
m.add(horn([H(.085, -.62, .125), H(.185, -.38, .222), H(.275, -.10, .262), H(.40, .24, .36), H(.52, .56, .58)], [(.02, .02), (.045, .045), (.060, .065), (.050, .055), (0, 0)], (.99,), low='#4a1a22'), 'head', mirror=True)          # the brow, which runs out into a horn
m.add(horn([H(.13, .16, .22), H(.24, .42, .50), H(.32, .80, .74), H(.34, 1.12, 1.12), H(.24, 1.24, 1.62)], [.115, .115, .085, .05, 0], (.09, .20), section=star(5, .18, 4), twist=260), 'head', mirror=True)       # the great horns: pulled chocolate
m.add(horn([H(.23, .04, -.06), H(.36, .28, -.08), H(.46, .56, -.02), H(.50, .84, .14)], [(.075, .05), (.075, .045), (.05, .03), (0, 0)], (.12,)), 'head', mirror=True)
m.add(horn([H(.12, -.02, -.24), H(.15, .14, -.36), H(.14, .36, -.44)], [.055, .045, 0]), 'jaw', mirror=True)

# ---- wings of glass
glass_wing(m, ['wing1.L', 'wing2.L'], ROOT, ELB, TIPS, (.55, .62, 2.05), dips=.17, rows=4, ribs=(.10, .062), claw_=.42)

# ---- arms and hands
al = fuse([tube([(.72, .05, 2.80), ARM[0], (1.08, .16, 2.52), ARM[1]], [.24, .27, .23, .18], 16, 3), tube([ARM[1], np.add(ARM[1], WD * .25), np.add(ARM[2], -WD * .02)], [.18, .215, .14], 16, 3)], voxel=.045, smooth=4, tris=1300)
m.add(dough(al, noir(.3, 3.2, scale=.12)), bones=['arm1.L', 'arm2.L'], power=8, mirror=True)
h_, tl_ = claw(.27, 1., 1300)
for g, paint in ((dough(h_, noir(.6, 2.6)), None), (tl_, None)):
    m.add(g.aim(ARM[2], WD, (0, 0, 1)), 'hand.L', mirror=True)
fo = [(-.20, -.20), (-.24, .10), (-.13, .34), (0, .56), (.13, .34), (.24, .10), (.20, -.20), (0, -.30)]
m.add(shell(fo, .05, .13, .030).aim(np.add(ARM[1], WD * .36) + (.13, 0, .10), -WD, (.72, -.10, .69)), 'arm2.L', mirror=True)

# ---- legs of a beast
th = fuse([tube([(.34, .44, 1.52), (.60, .28, 1.40), LEG[1]], [.40, .42, .24], 18, 3), tube([LEG[1], (.90, .24, .92), LEG[2]], [.24, .24, .16], 14, 3), tube([LEG[2], LEG[3]], [.165, .17], 12, 2)], voxel=.05, smooth=4, tris=1500)
m.add(dough(th, noir(.1, 3.0, scale=.14)), bones=['hips', 'leg1.L', 'leg2.L', 'foot.L'], power=8, mirror=True)
ho = [(-.32, -.18), (-.36, .14), (-.22, .38), (0, .46), (.24, .36), (.34, .12), (.26, -.20), (0, -.52)]
m.add(shell(ho, .06, .16, .034).aim((.90, .16, 1.42), (.06, .28, 1), (.86, -.50, .20)), 'leg1.L', mirror=True)
so = [(-.17, -.20), (-.20, .10), (0, .52), (.20, .10), (.17, -.20), (0, -.42)]
m.add(shell(so, .05, .12, .030).aim((.955, -.02, 1.02), (.04, -.45, .75), (.25, -.90, -.30)), 'leg2.L', mirror=True)
f_, ft = paw(.27, 1300)
for g in (dough(f_, noir(-.1, 2.6)), ft):
    m.add(g.move(*LEG[3]), 'foot.L', mirror=True)

# ---- the tip of the tail: a blade of boiled sugar
e_ = np.array(TL[-1]) - np.array(TL[-2])
e_ /= np.linalg.norm(e_)
bl = np.array([(0, -.10), (.13, .02), (.40, .16), (.27, .42), (.20, .78), (0, 1.22), (-.12, .72), (-.24, .40), (-.30, .10), (-.12, .0)])


def glassy(t):
    t.paint(t.ramp(t.z, [(-.1, BLOOD), (.4, BERRY), (1.2, '#ff7a9c')]))


for tn in (90, -90):
    g = shell(bl * (1 if tn > 0 else -1, 1), .03, .07, .034, tone=glassy, rings=3, res=2)
    m.add(g.rot(0, 0, tn).aim(np.array(TL[-1]) - e_ * .06, e_, (0, -1, 0)), tail[-1])


# ---- the sign, on a shield between the wings
def sign(t, d):
    seal(t, (0, .02), .155, 'back', '#d3162f', on=None)


sh = [(-.26, .20), (0, .30), (.26, .20), (.24, -.12), (0, -.42), (-.24, -.12)]
m.add(shell(sh, .05, .07, .030, sign).rot(0, 0, 180).rot(8).move(0, .56, 2.62), 'chest')

# ---- effects: shards of berry sugar break out of the ground, row after row
for i in range(3):
    w, k = None, 1 + .16 * i
    for x, h, tl, r in ((-.95, .75, 24, .17), (-.42, 1.15, 9, .22), (.12, 1.55, -3, .26), (.62, 1.05, -13, .21), (1.08, .70, -26, .16)):
        q = crystal(r * k * .92, h * k * 1.45, 5, .72, 1.0, seed=int(x * 10) + 20 + i).rot(12, tl, 0).move(x * k, .16 * math.sin(x * 9), -.30)
        q.grad('#4a0418', '#ff3d6e', 'z', 0, h * k * 1.15, 1, 1); n_ = q.normals(); q.col[:, :3] *= (.72 + .45 * np.clip(n_[:, 0] * .6 + n_[:, 2] * .5 + .3, 0, 1))[:, None]
        w = q if w is None else w + q
    m.add(w.move(0, -2.5 - 1.5 * i, 0).use('fx'), f'fx_wave{i + 1}')
    root_ = Geo([(-.01, -2.5 - 1.5 * i, -2.9), (.01, -2.5 - 1.5 * i, -2.9), (0, -2.49 - 1.5 * i, -2.9)], [(0, 1, 2)], mat='fx'); root_.col[:, 3] = 0; m.add(root_, f'fx_wave{i + 1}')      # unseen: the game lifts what has its middle in the air, and spikes stand on the floor
burst(m, 'fx_burst', (0, -6.0, 1.2), 10, 1.45, .12, (BERRY, '#ff7a9c', PINK))
doily(m, 'fx_ward', (0, -2.0, 1.9), 2.0, '#ff9ab8', n=16)

# ---- moves
DZ = f_.sole


def plant_(st, L, R):
    return P(m, st, L=L, R=R, out=(.45, -1, .1), chain=('leg1', 'leg2', 'foot'), hold=0)


def flat_(st, a):
    """Feet flat: the foot takes the turn that undoes all above it, then turns out by a degrees."""
    for s, q in zip('LR', a):
        W = fk(m, st)[f'leg2.{s}'][0]
        T = np.array(Matrix.Rotation(math.radians(q), 3, 'Z'))
        st[f'foot.{s}'] = dict(rot=tuple(math.degrees(x) for x in Matrix(W.T @ T).to_euler('XYZ')))
    return st


OFF = LEG[2][2] - (LEG[3][2] - DZ)                                        # height of the ankle when the sole is on the ground
st = {'hips': dict(loc=(.04, -.02, -.10), rot=(4, 0, 10)), 'waist': (4, -3, 4), 'chest': (4, -4, 6), 'neck1': (4, 3, 4), 'neck2': (2, 0, 6), 'neck3': (-2, 0, 6), 'head': (6, 4, 6), 'jaw': (30, 0, 0),
      'tail1': (0, 0, 10), 'tail2': (0, 0, 14), 'tail3': (4, 0, 16), 'tail4': (0, 0, 16), 'tail5': (0, 0, 10), **both('wing1', 0, -4, 0)}
st = flat_(plant_(st, (.98, .02, OFF), (-.96, .74, OFF)), (18, -30))
st = P(m, st, L=(1.52, -.98, 2.16), R=(-1.46, -.38, 1.72), out=(.8, .5, -.5), hold=0)
m.stance(st)
for s in 'LR':
    m.ik('f' + s, (f'leg1.{s}', f'leg2.{s}', f'foot.{s}'))
fly_ = lambda up, back=0: {**both('wing1', 0, -up, back), **both('wing2', 0, -up * .5, back * .6)}      # up: raised, back: folded behind
wag = [dict(bones=tail, axis='z', amp=5, cycles=1, lag=.12)]
m.clip('idle', 110, {55: {'hips': dict(loc=(0, .01, -.035)), 'chest': (-2, 0, 0), 'neck2': (2, 0, -2), 'head': (2, 0, -5), 'jaw': (-6, 0, 0), 'arm1.L': (-3, 0, 0), 'arm1.R': (3, 0, 0), **fly_(-6, 5)}}, wave=wag, loop=True)
rear = {'hips': dict(loc=(0, .22, .08), rot=(-8, 0, -6)), 'waist': (-8, 0, 0), 'chest': (-12, 0, -10), 'neck1': (-8, 0, 0), 'neck3': (10, 0, 0), 'head': (12, 0, 0), 'jaw': (4, 0, 0), 'tail1': (8, 0, 0),
        'arm1.L': (-58, 0, 10), 'arm1.R': (-52, 0, -10), 'arm2.L': (-20, 0, 0), 'arm2.R': (-20, 0, 0), **fly_(20, 6)}
down = {'hips': dict(loc=(0, -.34, -.30), rot=(18, 0, 6)), 'waist': (12, 0, 0), 'chest': (16, 0, 6), 'neck1': (-6, 0, 0), 'neck2': (-8, 0, 0), 'neck3': (-8, 0, 0), 'head': (-16, 0, 0), 'jaw': (14, 0, 0), 'tail1': (-16, 0, 0), 'tail2': (-6, 0, 0),
        'arm1.L': (22, 0, -8), 'arm1.R': (26, 0, 8), 'arm2.L': (16, 0, 0), 'arm2.R': (20, 0, 0), **fly_(-26, -16)}
half = {'hips': dict(loc=(0, -.12, -.10), rot=(7, 0, 0)), 'waist': (2, 0, 0), 'chest': (2, 0, 0), 'neck1': (-6, 0, 0), 'neck2': (-4, 0, 0), 'head': (2, 0, 0), 'jaw': (-16, 0, 0), 'tail1': (-4, 0, 0),
        'arm1.L': (-22, 0, 0), 'arm1.R': (-18, 0, 0), 'arm2.L': (-4, 0, 0), 'arm2.R': (-2, 0, 0), **fly_(4, -4)}
roar = lambda k: {**down, 'hips': dict(loc=(0, -.46, -.36), rot=(20, 0, 4)), 'neck2': (-12, 0, 0), 'neck3': (-10, 0, 0), 'head': (-20, 0, 0), 'jaw': (18 + k, 0, 0), **fly_(-16 + k, 10)}
# Both fists strike the ground: the spikes run row by row to the enemy. He lifts them once more and drives the last and largest one up under him with a roar.
m.clip('attack', 88, {16: rear, 20: rear, 24: down, 27: down, 34: half, 40: roar(2), 43: {**roar(12), 'head': (-26, 0, -9), 'neck2': (-14, 0, -5)}, 46: {**roar(9), 'head': (-24, 0, 9), 'neck2': (-13, 0, 6), **fly_(4, 6)}, 50: {**roar(4), 'hips': dict(loc=(0, -.34, -.24), rot=(14, 0, 3)), **fly_(14, 0)}, 66: {'hips': dict(loc=(0, -.06, .02)), **fly_(4)},
                      35: {'fx_wave3': dict(loc=(0, -.55, 0))}, 41: {'fx_wave3': dict(loc=(0, -.55, 0))}, 48: {'fx_wave3': dict(loc=(0, -.55, 0))}, 58: {'fx_wave3': dict(loc=(0, -.55, 0))}},
       fx=[dict(bone='fx_wave1', start=23, peak=27, hold=33, end=43), dict(bone='fx_wave2', start=29, peak=33, hold=39, end=49), dict(bone='fx_wave3', start=35, peak=41, hold=48, end=58, scale=1.55),
           dict(bone='fx_burst', start=39, peak=50, hold=51, end=61)], wave=wag, hit=40)
shut = lambda y: {'hips': dict(loc=(0, y, -.26), rot=(6, 0, 0)), 'waist': (8, 0, 0), 'chest': (8, 0, 0), 'neck1': (8, 0, 0), 'neck2': (8, 0, 0), 'head': (-10, 0, 0), 'jaw': (-22, 0, 0),
                  'arm1.L': (-26, 0, 30), 'arm1.R': (-46, 0, -26), 'arm2.L': (-30, 0, 22), 'arm2.R': (-20, 0, -30), **both('wing1', 0, 16, -58), **both('wing2', 0, 6, -46)}
m.clip('defend', 66, {10: shut(0), 24: shut(.10), 48: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=48, end=57)], wave=wag, guard=(9, 50))
cake_ = {'hips': dict(loc=(0, .1, -.52), rot=(26, 0, 0)), 'waist': (16, 0, 0), 'chest': (16, 0, 0), 'neck1': (16, 0, 0), 'neck2': (14, 0, 0), 'neck3': (10, 0, 0), 'head': (16, 0, 0), 'jaw': (-28, 0, 0),
         'arm1.L': (-10, 0, 20), 'arm1.R': (-10, 0, -20), **both('wing1', 0, 22, 52), **both('wing2', 0, 10, 40)}
call = lambda k: {'hips': dict(loc=(0, .04, .06), rot=(-6, 0, 0)), 'chest': (-10, 0, 0), 'neck2': (-6, 0, 0), 'head': (-12, 0, 0), 'jaw': (16 - k, 0, 0), 'arm1.L': (6, -16, 0), 'arm1.R': (6, 16, 0), **fly_(16 - k, -4)}
m.clip('summon', 68, {0: cake_, 15: cake_, 33: call(0), 41: call(6), 49: call(0)}, wave=wag)

for i, g in enumerate(m.parts) if '--count' in sys.argv else ():
    print('PART', i, g.mat, sum(len(f) - 2 for f in g.f), np.round(g.v.mean(0), 1))

shrink(m, .845)                                                          # at most six metres from wing to wing

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=-6, zoom=1.20, fov=40, shift=(.03, -.01)))
