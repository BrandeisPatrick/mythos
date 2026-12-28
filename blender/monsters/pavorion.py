"""Pavorion, King of a Hundred Eyes - the peacock of the Bird deck: a wheel of painted eyes behind a blue neck."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from bird import *

GOLD, MOSS, COPPER = '#e6cf5a', '#5f8f3a', '#b8642a'
m = Bird('pavorion', 'Pavorion, King of a Hundred Eyes', deck='Bird', attribute='LIGHT', type='Winged Beast', level=7, atk=2700, defense=2500, range='ranged',
         accent=GOLD, lore='Each eye closed once, for a single blink, and in that blink a kingdom went missing. Since then they take turns.')

sp = Spine([(.80, 1.22), (.52, 1.32), (.14, 1.48), (-.14, 1.72), (-.27, 2.00), (-.29, 2.28), (-.30, 2.50), (-.38, 2.63), (-.55, 2.64)])
Z = lambda y, z: sp.near(y, z)
m.rig(sp, [('hips', 0), ('chest', Z(.10, 1.5)), ('neck1', Z(-.22, 1.86)), ('neck2', Z(-.29, 2.22)), ('head', Z(-.31, 2.53))],
      tail=[(0, .70, 1.20), (0, .95, 1.02), (0, 1.20, .84)],
      wing=[(.22, -.02, 1.74), (.60, .05, 1.74), (1.06, -.07, 1.74), (1.46, -.21, 1.74)],
      leg=[(.19, .12, 1.22), (.21, .27, .72), (.23, .05, .10)], jaw=[(0, -.52, 2.59), (0, -.72, 2.57)])
m.fold.update(R1=(9, -20, 42), R2=(0, 0, 32), R3=64, scale=.66, loc=(0, .10, .02))

# ---- body
trunk = tube([(0, .86, 1.18), (0, .64, 1.27), (0, .32, 1.39), (0, .04, 1.55), (0, -.15, 1.78), (0, -.26, 2.04), (0, -.29, 2.30), (0, -.30, 2.48)],
             [(.12, .10), (.25, .20), (.34, .31), (.335, .32), (.245, .24), (.155, .155), (.112, .112), (.108, .108)], 28, 6)
skull = tube([(0, -.19, 2.58), (0, -.29, 2.635), (0, -.42, 2.645), (0, -.55, 2.63), (0, -.62, 2.615)], [(.07, .07), (.125, .118), (.125, .112), (.082, .076), (.045, .042)], 24, 6)


def coat_(t, s, a, g):
    y, z, x = t.wy, t.wz, np.abs(t.wx)
    head = S(s, Z(-.30, 2.46), Z(-.31, 2.54)).astype(np.float32)
    # the scaled saddle of the back: gold-green feathers with a copper heart and a dark rim
    sad = (1 - S(s, .95, 1.10)) * (1 - S(a, 66, 84))
    t.paint(t.ramp(g['y'], [(.2, MOSS), (.6, '#a9b84a'), (.95, GOLD)]), sad)
    t.paint(COPPER, sad * S(np.hypot(g['x'] * 1.3, g['y'] - .62), .26, .16)).paint('#17467a', sad * S(np.hypot(g['x'] * 1.3, g['y'] - .60), .15, .09))
    t.shade(.6, sad * (1 - S(np.where(g['on'], 1, -g['d']), 0, .016)), INK)
    # the neck shimmers: every feather has a bright end that turns to turquoise in front
    nk = S(s, .95, 1.25) * (1 - head)
    t.paint('#5fd0f0', nk * S(g['y'], .66, .98) * .55).light(.18, nk * S(t.n[:, 0] * np.sign(t.wx), .3, .9), '#d8f4ff')
    # the white face: one patch above, one below the eye, a dark stripe through it
    up_ = t.shape([(-.60, 2.668), (-.48, 2.725), (-.36, 2.715), (-.31, 2.685), (-.42, 2.690), (-.52, 2.675)], 'side', soft=.004) * head
    dn = t.shape([(-.55, 2.612), (-.46, 2.620), (-.36, 2.628), (-.30, 2.600), (-.36, 2.555), (-.47, 2.555)], 'side', soft=.004) * head
    st = t.shape([(-.66, 2.640), (-.54, 2.662), (-.42, 2.678), (-.29, 2.668), (-.28, 2.640), (-.42, 2.632), (-.54, 2.624), (-.66, 2.622)], 'side', soft=.004) * head
    t.paint(INK, st).paint(WHITE, np.maximum(up_, dn)).raise_(.004, np.maximum(up_, dn))


body = coat(sp, [(0, DEEP), (.8, '#2a78ba'), (1.2, '#1f6fd0'), (1.9, '#2a8be0')], [(0, NAVY), (.45, DEEP), (.75, '#1f6fd0'), (1.05, '#1f6fd0'), (1.9, '#2a8be0')], 104, size=.10, long=1.9, point=1.5,
            show=lambda s, a: .3 + .7 * S(s, .3, .5) * (1 - .4 * S(s, 1.8, 2.0)), after=coat_)
m.trunk([trunk, skull], body, voxel=.022, tris=11000, blend=.11)

# ---- beak, eyes, crest
sec = [(math.cos(a) * (1 if math.sin(a) < 0 else 1 - .2 * math.sin(a)), math.sin(a)) for a in np.linspace(0, 2 * np.pi, 16, endpoint=False)]
up = tube([(0, -.55, 2.622), (0, -.66, 2.622), (0, -.755, 2.598), (0, -.80, 2.552)], [(.056, .042), (.042, .036), (.024, .025), (.003, .004)], res=6, section=sec, sharp=180)
lo = tube([(0, -.55, 2.588), (0, -.66, 2.580), (0, -.75, 2.566)], [(.048, .022), (.034, .018), (.004, .004)], 14, 6, sharp=180)
m.add(up.use('bone').surface('smooth').brush(horn_paint([(0, '#8aa3b8'), (.12, '#d8dfe4'), (.27, '#a89a80')])), 'head')
m.add(lo.use('bone').surface('smooth').brush(horn_paint([(0, '#8aa3b8'), (.2, '#c8c2b0')])), 'jaw')
m.add(slit((.108, -.478, 2.650), (.90, -.42, .02), .044, .018, 20), 'head', mirror=True)
crest = m.bone('crest', (0, -.36, 2.74), (0, -.22, 3.02), 'head')
cr = Quills(7, [(0, -.035, 0), (7, .035, 0)], [(0, -52), (7, 52)], [(0, .40), (3.5, .54), (7, .40)], thick=.010, camber=.05, cols=4, rows=8)


def spoon(t):
    v, f = t.y, (t.x % 1) - .5
    t.paint(t.ramp(v, [(0, '#dcefff'), (.55, '#a5d8f8'), (.68, DEEP), (.9, '#2a8be0'), (1, '#7fd8f0')]))
    t.paint(GOLD, S(.10 - np.hypot(f * .8, v - .84), 0, .02)).paint(NAVY, S(.055 - np.hypot(f * .8, v - .84), 0, .02))


for i in range(7):
    g = cr.finger(i, wide=.150, start=.02, lift=.004 * (i % 2), cols=4, rows=10, prof=[(0, .13), (.5, .12), (.62, .3), (.74, .85), (.86, 1), (1, .8)])
    m.add(g.use('hair').surface('smooth').brush(spoon).rot(72).move(0, -.36, 2.735), 'crest')

# ---- wings: barred white and blue, dark hand
N, A = 14, 8
w = Quills(N, *plan(N, A, .84, .30, .60, .92, last=72), thick=[(0, .06), (A, .045), (N, .018)], notch=[(0, .06), (A, .08), (N, .24)], camber=.12, arch=.03, power=4)


def barred(t, q, v, m_, T):
    t.paint(DEEP, t.stripes(m_, .115, .40, .02, .12, 3, .006) * T * (1 - S(q, 7.4, 8.6)) * S(v, .3, .4))


m.wings(w, 4, A, quill_paint(w, [(0, SKY), (.5, '#b9dff6'), (1, WHITE)], [(0, WHITE), (.5, '#a5d0ee'), (1, '#4a8fc4')], bars=lambda t, q, v, m_, T: (barred(t, q, v, m_, T), t.paint(t.ramp(v, [(.3, DEEP), (1, NAVY)]), S(q, 7.4, 8.8))),
                             rows=[dict(end=[(0, .58), (N, .46)], c=[(0, DEEP), (1, SKY)], u=[(0, WHITE)]), dict(end=[(0, .37), (N, .30)], per=1.5, c=[(0, NAVY), (.6, DEEP), (1, '#58aee6')], u=[(0, '#dcecf7')])],
                             sign=(4.6, 5.2, 0), size=.075))

# ---- the armour of the court: royal blue enamel and gold
ROYAL = ('#0b2158', '#1f5cc0', '#8fd0f8')
m.add(shell([(0, -.665, 2.615), (0, -.57, 2.64), (0, -.44, 2.650), (0, -.31, 2.632), (0, -.21, 2.57)], [(.056, .056), (.096, .094), (.140, .132), (.142, .134), (.112, .106)],
            [42, 62, 84, 112, 72], thick=.022, vee=(-.05, .36), ridge=.12, rim=.013, nu=14, nv=16, steel=ROYAL), 'head')
for g in core((0, -.545, 2.752), (0, -.55, .8), .030, up=(0, 1, .6)):
    m.add(g, 'head')
chest = shell([(0, -.30, 2.06), (0, -.245, 1.88), (0, -.11, 1.69), (0, .08, 1.53), (0, .28, 1.43)], [(.190, .180), (.250, .240), (.322, .305), (.368, .345), (.36, .33)], [76, 88, 76, 46, 10],
              centre=180, thick=.034, vee=(-.12, .30), ridge=.05, rim=.026, feather=.105, nu=16, nv=15, steel=ROYAL)
m.add(m.along(chest, .11))
at_, to_ = chest.spot(0, .40)
for g in core(at_ + to_ * .01, to_, .068):
    m.add(m.along(g, .11))
m.add(shell([(0, -.300, 2.45), (0, -.300, 2.37), (0, -.294, 2.29)], [(.142, .142), (.134, .134), (.150, .150)], [150, 142, 150], centre=180, up=(0, 1, .05), thick=.022, vee=(-.10, .22), ridge=.10, rim=.014, nu=16, feather=.075, steel=('#7a4a14', '#d8a83a', '#fff0b8')), 'neck2')
m.add(shell([(.13, -.06, 1.74), (.34, .0, 1.79), (.55, .04, 1.78), (.70, .04, 1.74)], [(.15, .09), (.235, .135), (.205, .105), (.10, .05)], [80, 88, 84, 60], thick=.026, vee=(0, .30), ridge=.10, rim=.020, feather=.095, steel=ROYAL), 'wing1.L', mirror=True)
m.add(shell([(.212, .262, .70), (.220, .180, .46), (.227, .095, .23)], [(.092, .092), (.080, .080), (.090, .090)], [84, 76, 86], up=(0, -1, .4), thick=.020, vee=(-.12, .14), ridge=.16, rim=.014, steel=ROYAL), 'leg2.L', mirror=True)
m.add(spike([(.222, .155, .37), (.224, .27, .35), (.226, .36, .38), (.226, .42, .47)], [.038, .032, .020, .002], [(0, '#22354c'), (.5, '#8aa3b8'), (1, '#fff2d2')], res=5, sides=10), 'leg2.L', mirror=True)

# ---- the wheel
RISE = 30                                                                       # degrees the wheel stands steeper than it once did: from behind one sees a wheel, not its edge
F, R_, HALF, TILT = 25, 1.95, 104, 46 + RISE
root = np.array([0, .60, 1.34])
fan = Quills(F, [(0, -.16, .0), (F / 2, 0, .06), (F, .16, .0)], [(0, -HALF), (F, HALF)], [(0, R_ * .86), (3, R_ * .95), (F / 2, R_), (F - 3, R_ * .95), (F, R_ * .86)],
             thick=.05, notch=.075, camber=.035, cols=5, rows=16, power=2.2)
ROWS = [(.885, .0, 1.0), (.735, .5, 1.0), (.585, .0, .98), (.44, .5, .95), (.31, .0, .9)]      # where the eyes stand, their shift, their size


def wheel(t):
    q, v, top = np.clip(t.x, 0, F - 1e-3), np.clip(t.y, 0, 1), (t.z > 0).astype(np.float32)
    L, mq = fan.len(q).astype(np.float32), fan.width(q, v).astype(np.float32)
    m_, f = v * L, q % 1
    x = (f - .5) * mq
    # ground: deep at the root, sky blue outwards, a white fringe at the rim
    t.paint(t.ramp(v, [(0, NAVY), (.25, '#17508c'), (.55, '#2f88cc'), (.85, '#5fb8ea'), (.97, '#cfeaf8'), (1, WHITE)]))
    back = 1 - top
    t.paint(t.ramp(v, [(0, INK), (.3, NAVY), (.65, '#1a5a9c'), (.9, '#3a94d4'), (1, WHITE)]), back)
    # herring-bone barbs on both sides of every shaft, blue and gold-green in turn
    c = m_ - np.abs(x) * 1.7
    b = np.abs((c / .085) % 1 - .5) * 2
    t.shade(.36, S(b, .55, .85) * (.35 + .65 * top), NAVY).paint('#a9c85a', S(1 - b, .62, .9) * top * S(v, .12, .3) * .42).raise_(-.003, S(b, .55, .85))
    gap = np.minimum(f, 1 - f) * mq
    t.shade(.6, t.soft(.008 - gap, .005) * S(v, .1, .2), NAVY).raise_(-.005, t.soft(.010 - gap, .006))
    # the shafts, ivory; bold on the back, where they carry the wheel
    sh = t.soft(.008 * (1.3 - .7 * v) * (1 + 1.2 * back) - np.abs(x), .003)
    t.paint('#fff6dc', sh * (.85 * top + back)).raise_(.005, sh)
    # the eyes
    for r, off, size in ROWS:
        u = q + off
        cx = np.floor(u) + .5 - off
        rad = .43 * size * fan.width(np.clip(cx, 0, F - .01), np.full(len(q), r, np.float32))
        dx, dy = (q - cx) * mq / rad, (m_ - r * L) / rad
        dy = dy * np.where(dy < 0, .80, 1.0)                                    # egg-shaped, the point towards the bird
        d = np.hypot(dx, dy)
        ok = (cx > 0) & (cx < F)
        e = lambda z: S(z - d, -.045, .045).astype(np.float32) * ok
        k = top * 0 + 1.
        t.shade(.5, S(1.32 - d, 0, .3) * ok * k * (1 - e(1.0)), NAVY)
        for z, colour in ((1.0, '#e9f2b0'), (.90, '#8fae3e'), (.80, GOLD), (.70, COPPER), (.56, '#4fd0ea'), (.42, '#1a4fb0')):
            t.paint(colour, e(z) * k)
        heart = S(.30 - np.hypot(dx, dy + .02) + .10 * S(.12 - np.abs(dx), 0, .12) * (dy > 0) * -1, -.03, .03) * ok      # the dark heart, notched above
        t.paint('#0c1c48', heart * k)
        t.light(.7, S(.10 - np.hypot(dx + .30, dy - .34), -.02, .04) * ok * k, '#ffffff')
        t.raise_(.008, S(1.0 - d, 0, .5) * ok * k)
    st, _ = stars(t, x + q * .31, m_, .19, 4, .020)                             # and between them the stars
    t.paint('#fff6dc', st * back * S(v, .2, .3) * (1 - S(v, .93, .97)) * .9)
    t.light(.25, S(v, .93, 1.), '#ffffff')


g = fan.sheet().use('hair').surface('smooth').brush(wheel)
g.rot(TILT).move(*root)
U = np.array([0, math.cos(math.radians(TILT)), math.sin(math.radians(TILT))])
NORMAL = Vector((0, -math.sin(math.radians(TILT)), math.cos(math.radians(TILT))))
m.bone('train', root + (0, -.12, -.02), root + (0, .10, .0), 'hips')
ANG = [-90, -60, -30, 0, 30, 60, 90]
ribs = [m.bone(f'rib{i}', root, root + (np.array([1, 0, 0]) * math.sin(math.radians(a)) + U * math.cos(math.radians(a))) * 1.2, 'train') for i, a in enumerate(ANG)]
at = np.clip((fan.angle(g.p0[:, 0]) + 90) / 30, 0, 6)
W = np.array([np.clip(1 - np.abs(at - i), 0, 1) for i in range(7)])
g.w = ('own', ribs, W)
m.add(g)
# the short stiff tail that props the wheel from behind
tl = Quills(9, [(0, -.12, 0), (9, .12, 0)], [(0, -58), (9, 58)], [(0, .62), (4.5, .78), (9, .62)], thick=.03, notch=.10, camber=.04, cols=5, rows=7)
h = tl.sheet().use('hair').surface('smooth').brush(quill_paint(tl, [(0, NAVY), (1, DEEP)], [(0, '#9cc6e4'), (.6, SKY), (1, WHITE)], size=.08))
h.rot(TILT - 16).move(*(root + (0, .10, -.06)))
m.add(h, 'train')


def wheel_pose(open_, lean, shiver=None):
    """open_, lean: {frame: value}; open 0..1, lean: degrees the wheel tips forward (+) or lies down behind (-). shiver: (from, to, degrees)."""
    o, l = pchip(list(open_), list(open_.values())), pchip(list(lean), list(lean.values()))

    def go(f):
        a_ = float(l(f)); a_ -= RISE * min(1, abs(a_) / 40)                       # the great moves end where they always ended
        out = {'train': dict(rot=(a_, 0, 0))}
        k = .10 + .90 * float(o(f))
        for i, a in enumerate(ANG):
            d = a * k - a
            if shiver and shiver[0] < f < shiver[1]:
                d += shiver[2] * math.sin(f * 1.5 + i * 1.9) * math.sin(math.pi * (f - shiver[0]) / (shiver[1] - shiver[0]))
            q = Quaternion(NORMAL, -math.radians(d))
            out[ribs[i]] = dict(rot=tuple(math.degrees(e) for e in q.to_euler('XYZ')))
        return out
    return go


# ---- legs
thigh = tube([(.16, .08, 1.36), (.19, .17, 1.08), (.208, .26, .84), (.21, .27, .69)], [(.18, .20), (.155, .17), (.085, .09), (.054, .054)], 20, 7, sharp=180)


def breeches(t):
    k = tiles(t.around(), t.z, .11, 2.2, 1.45)
    t.paint(t.ramp(t.wz, [(.68, NAVY), (.95, DEEP), (1.35, '#2a8be0')])).shade(.4, t.hollow, NAVY)
    t.shade(.30, 1 - S(np.where(k['on'], 1, -k['d']), 0, .018), DEEP).raise_(.005, k['y'])


m.add(thigh.use('hair').surface('smooth').brush(breeches), bones=['hips', 'leg1.L'], power=3, mirror=True)
m.feet(toe=.29, r=.048, leg=(.058, .052), claw=.62, paint='#5d7690', dark='#14253a', scute=.075, horn='#10151f', talon=True)

# ---- effects: eight eyes leave the wheel and look at the enemy
def eye_fx(r):
    v, f, cl = [], [], []
    rings = [(1.25, SKY, 0.), (1.0, '#e9f2b0', .75), (.8, GOLD, .9), (.62, COPPER, .9), (.5, '#4fd0ea', .95), (.34, '#1a4fb0', 1.), (.22, '#0c1c48', 1.), (0., '#0c1c48', 1.)]
    n = 20
    for k, c, al in rings:
        for a in np.linspace(0, 2 * np.pi, n, endpoint=False):
            v.append((r * k * math.cos(a), 0, r * k * (1.15 if math.sin(a) > 0 else 1.0) * math.sin(a)))
            cl.append((*rgb(c), al))
    for j in range(len(rings) - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    return Geo(np.array(v), f, np.array(cl), mat='fx')


shots = []
EYES = [(-1.45, 1.9), (1.45, 1.9), (-1.15, 2.45), (1.15, 2.45), (-.62, 2.88), (.62, 2.88), (0, 3.15), (0, 2.25)]
for i, (x, z) in enumerate(EYES):                                             # one after another, left and right in turn; the first one is there when the blow falls
    b = m.bone(f'fx_eye{i}', (x, .2, z), (x, .2, z + .4), 'root')
    m.add(eye_fx(.60 if i < 7 else .72).move(x, .2, z), b)
    k, e = 31 + 1.6 * i, 48 + 1.6 * i
    shots.append(fly(b, (k, e + 7), y={k: -.05, k + 3: -.55, e: -6.3, e + 7: -6.6}, x={k: 0, k + 4: x * .10, e: -x * .80, e + 7: -x * .72}, z={k: 0, k + 4: .16, e: 1.42 - z, e + 7: 1.42 - z}, grow={k: .35, k + 4: 1.0, e: 1.0, e + 2: 1.18, e + 7: 0}))
m.bone('fx_ring', (0, 0, .03), (0, 0, .5), 'root')
m.add(ripple(1.3, .22, WHITE, .6) + ripple(1.8, .18, GOLD, .4), 'fx_ring')

m.headsize = 1.18
m.tuckway = (0, .35, .45)
m.settle = True
m.ready = {'pitch': 3, 'neck': 20, 'head': -16, 'chesty': 6, 'necky': 8, 'fy.L': -.42, 'fz.L': .40, 'frot.L': 18, 'toes.L': 34, 'fy.R': .02, 'z': -.03, 'x': -.03, 'open': .30, 'flap': 8, 'twist': 20}      # a step towards the rival, wings let down like a rooster before the fight
m.act('idle', 110, {'heady': {20: 0, 30: 26, 50: 26, 60: -22, 80: -22, 92: 0}, 'necky': {20: 0, 32: 10, 50: 10, 62: -10, 80: -10, 94: 0}},
      loop=True, wave={'chest': (1.4, 2, 0), 'neck': (2.4, 2, .1), 'z': (.012, 2, .25)}, bones=lambda f: wheel_pose({0: 1}, {0: 0})(f) | {'train': (2.0 * math.sin(2 * math.pi * f / 110), 0, 1.6 * math.sin(4 * math.pi * f / 110))})
def tremble(f):                                                                # the crown trembles with the wheel
    a = 9 * math.sin(f * 1.7) * math.sin(math.pi * min(1, max(0, (f - 12) / 40)))
    return {'crest': dict(rot=(a * .8, 0, a))}


m.act('attack', 78, {
    'z': {10: -.16, 22: .08, 31: .12, 38: -.10, 48: -.12, 60: 0}, 'y': {10: .22, 22: .16, 31: -.06, 38: -.30, 48: -.26, 62: 0}, 'pitch': {10: -8, 24: -12, 31: 0, 38: 16, 48: 12, 62: 0}, 'neck': {10: -10, 24: -12, 31: 0, 38: 22, 48: 16, 62: 0}, 'head': {10: 10, 24: 6, 38: -14, 48: -10, 62: 0}, 'jaw': {22: 0, 31: 22, 48: 14, 56: 0},
    'open': {8: 0, 20: .85, 50: .85, 64: 0}, 'flap': {8: 0, 22: 44, 30: 40, 38: -12, 50: 6, 64: 0}, 'twist': {8: 0, 22: 40, 32: 60, 48: 30, 62: 0}},
    bones=together(wheel_pose({0: 1, 10: .84, 20: .80, 29: 1.08, 50: 1.05, 66: 1, 78: 1}, {0: 0, 10: 6, 24: -30, 34: -34, 41: -12, 50: -16, 66: 0, 78: 0}, (10, 58, 4.2)), tremble, *shots), step=1, hit=48)
# the wheel bends over the bird, the wings close below it
m.act('defend', 72, {'hug': {4: 0, 15: 1, 52: 1, 66: 0}, 'z': {14: -.24, 21: -.30, 52: -.24, 66: 0}, 'y': {14: .06, 20: .20, 28: .12, 52: .10, 66: 0}, 'pitch': {14: 6, 20: -2, 28: 4, 52: 4, 66: 0},
                     'neck': {15: 18, 52: 18, 66: 0}, 'head': {15: -8, 52: -8, 66: 0}}, guard=(15, 52), bones=wheel_pose({0: 1, 72: 1}, {0: 0, 15: 52, 21: 44, 28: 50, 52: 50, 66: 0, 72: 0}))
# he does not fly: he walks on, step by step, the long train closed behind him, and on the third step the wheel goes up over him; he stands, looks round and shakes it
WAY = {0: 1.95, 8: 1.66, 18: 1.06, 28: .46, 37: .04}
m.act('summon', 69, {
    'y': {**WAY, 46: 0}, 'z': {0: -.02, 4: -.10, 9: .02, 14: -.10, 19: .02, 24: -.10, 29: .02, 34: -.09, 42: -.03, 50: None}, 'x': {0: .001, 4: .04, 14: -.05, 24: .05, 36: 0, 46: None}, 'pitch': {0: 6, 34: 6, 44: -3, 52: None}, 'roll': {0: .001, 4: 3, 14: -3, 24: 3, 36: 0},
    # the head stays behind and catches up with every step
    'neck': {0: 2, 4: 22, 9: -2, 14: 22, 19: -2, 24: 22, 29: -2, 36: 14, 46: -8, 58: None}, 'head': {0: 2, 4: -16, 9: 4, 14: -16, 19: 4, 24: -16, 29: 4, 36: -10, 46: 6, 58: None}, 'necky': {0: .001, 36: .001, 41: 22, 47: -14, 58: None}, 'heady': {36: 0, 41: 18, 47: -14, 56: 0}, 'chesty': {0: .001, 40: .001, 56: None},
    'jaw': {46: 0, 52: 22, 58: 0}, 'open': {0: .001, 29: .001, 43: .52, 62: None}, 'flap': {0: .001, 29: .001, 43: 26, 62: None}, 'twist': {0: .001, 29: .001, 43: 40, 62: None},
    'fy.L': {0: 1.20, 9: 1.20, 19: .20, 29: .20, 40: None}, 'fz.L': {0: .001, 9: .001, 14: .46, 19: .001, 29: .001, 40: None}, 'frot.L': {0: .001, 9: .001, 12: 34, 19: .001, 29: .001, 40: None}, 'toes.L': {0: .001, 9: .001, 13: 44, 18: .001, 29: .001, 40: None},
    'fy.R': {0: 1.95, 9: .72, 19: .72, 29: None}, 'fz.R': {0: .20, 4: .46, 9: .001, 19: .001, 24: .46, 29: .001}, 'frot.R': {0: 30, 9: .001, 19: .001, 22: 34, 29: .001}, 'toes.R': {0: 40, 8: .001, 19: .001, 23: 44, 28: .001}}, step=1,
    bones=wheel_pose({0: 0, 20: 0, 25: .12, 32: .52, 41: 1.05, 48: .99, 69: 1}, {0: -46, 19: -48, 27: -30, 38: 6, 45: 10, 55: 0, 69: 0}, (36, 68, 5.0)))

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=NAVY, ao_dist=.7, card=dict(clip='attack', frame=26, yaw=30, pitch=-4, zoom=1.12), soft=1)
