"""Steinbjorn, Bearer of the Old Ring: a great bear of the North, whole and nothing but a bear. High hump, low broad head, forelegs like trees and claws as long as a hand; dark steel-blue
fur with frost on it, and round the shoulders the old ring: a pale band that grows in the coat.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('steinbjorn', 'Steinbjorn, Bearer of the Old Ring', deck='Norse', attribute='EARTH', type='Beast', level=5, role='medium', atk=2000, defense=2400, accent='#8fdcff', range='melee', reach=3.8,
          lore='The people of the valley raised the stones on a small round hill, and met there every midwinter. In the ninth year the hill turned over in its sleep. They still meet there. They only have to find out where it is.')
m.aim = 40000
SIDES = ((1, '.L'), (-1, '.R'))
C0, C1, C2, C3 = '#0e1c2c', '#1d3850', '#416a89', '#a4c8dd'             # the coat: steel blue, nearly black on the legs, frost on the tips
bb = m.bone
tr = lambda P, r, s=24: tube(P, r, s, 5, sharp=180)
bb('root', (0, 0, 0), (0, 0, .3)); bb('body', (0, .20, 1.10), (0, -.20, 1.14), 'root'); bb('chest', (0, -.15, 1.14), (0, -.68, 1.16), 'body'); bb('loin', (0, .20, 1.10), (0, .80, 1.05), 'body')
bb('neck', (0, -.70, 1.24), (0, -1.10, 1.26), 'chest'); bb('head', (0, -1.10, 1.26), (0, -1.70, 1.12), 'neck'); bb('jaw', (0, -1.24, 1.12), (0, -1.66, 1.00), 'head')
LEG = {'f': (A(.36, -.62, 1.06), A(.43, -.44, .66), A(.41, -.58, .25), A(.41, -.64, 0)), 'h': (A(.32, .76, 1.00), A(.44, .50, .62), A(.40, .90, .27), A(.40, .82, 0))}
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEG.items():
        bb(f + 'a' + n, a * s, b * s, 'chest' if f == 'f' else 'loin'); bb(f + 'b' + n, b * s, c * s, f + 'a' + n); bb(f + 'c' + n, c * s, (p + A(0, -.1, .06)) * s, f + 'b' + n)
        m.leg(f + n, (f + 'a' + n, f + 'b' + n, f + 'c' + n), p * s, c * s, (q * .10, 1, .05) if f == 'f' else (q * .25, -1, .1))
    bb('ear' + n, (q * .185, -1.10, 1.47), (q * .23, -1.08, 1.60), 'head')
TRUNK = ['chest', 'loin', 'body', 'neck']
# one body: the hump over the shoulders is the highest place, the back falls and rises again to the rump, the belly hangs a little
trunk = fuse([ball((.45, .46, .50), 28, 20).move(0, -.50, 1.08), ball((.34, .56, .27), 26, 18).move(0, -.44, 1.47), ball((.46, .48, .46), 28, 20).move(0, .60, 1.02), ball((.45, .48, .38), 24, 16).move(0, .06, .92),
              tr([(0, -.55, 1.14), (0, -.05, 1.12), (0, .55, 1.08)], [(.42, .47), (.44, .42), (.43, .43)]), tr([(0, -.60, 1.26), (0, -.92, 1.28), (0, -1.16, 1.28)], [(.37, .40), (.31, .33), (.25, .26)]), ball((.10, .10, .10), 12, 8).move(0, 1.10, 1.16)]
             + [tr([(q * .25, y, 1.22), (q * .36, y, .92), (q * .42, y + dy, .70)], [(.20, .29), (.205, .26), (.140, .165)] if y < 0 else [(.21, .32), (.215, .30), (.145, .175)], 18) for q in (1, -1) for y, dy in ((-.60, .12), (.72, -.16))], .034, 6, 5600)
ring_ = lambda y, z: -.40 - y - .42 * (z - 1.25)                         # 0 on the pale ring round the shoulders; it leans with the shoulder blades


def coat_of(t, k=1.):
    """The colour of the bear, everywhere the same rule: dark below, lighter above, frost where it looks up; the old ring."""
    up, z, y = t.n[:, 2], t.wz, t.wy
    t.paint(t.ramp(z + .14 * up, [(0, C0), (.42, C0), (.92, C1), (1.42, C2), (1.95, '#5b87a5')]))
    t.paint(C3, smoothstep(up, .45, .95) * smoothstep(z, 1.25, 1.75) * .55)
    a = np.arctan2(t.wx, z - 1.1)
    r = smoothstep(np.abs(ring_(y, z) + .035 * np.sin(a * 23) * np.sin(a * 7.3 + 1) + .02 * np.sin(a * 51)), .17, .04) * smoothstep(z, .80, 1.10)
    t.paint(ICE3, r * .72 * k)


def comb(t, u, v, k=1., w=.030, seed=0):
    """Combed hair: v runs along it, u across, in metres; long thin strands of three widths, darker and lighter, that part and close again."""
    from brush import _hash
    s = 0 * u
    for i, (a, l, g) in enumerate(((w * 2.6, .42, .45), (w * 1.2, .26, .35), (w * .55, .15, .20))):
        x, y = u / a + .55 * np.sin(v / l * 2.3 + i * 2.1 + u * 3), v / l
        c, q = np.floor(x), np.floor(y)
        fx, fy = x - c, y - q; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        h = lambda p, z: _hash((c + p).astype(np.int32), (q + z).astype(np.int32), 0 * c.astype(np.int32), seed + i * 7)
        s = s + g * ((h(0, 0) * (1 - fx) + h(1, 0) * fx) * (1 - fy) + (h(0, 1) * (1 - fx) + h(1, 1) * fx) * fy)
    s = (s - .5) * 2.4
    t.shade(.62, np.clip(-s, 0, 1) * k, C0).light(.30, np.clip(s, 0, 1) * k, C3).raise_(.003, s * k)
    return s


def pelt(t, u, v, k=1., size=.085, seed=0):
    """Fur in two depths: long pointed tufts, small ones over them, fine hair on everything."""
    w = .22 * size * np.sin(v / size * .9 + 3 * np.sin(u / size * .35))
    coat(t, u + w, v, size, 4.6, .46 * k, seed=seed, strands=5)
    coat(t, u - w + .3 * size, v + .13, size * .52, 5.0, .26 * k, seed=seed + 5, strands=3)
    comb(t, u + w, v, .42 * k, size * .13, seed + 9)


def bear(t):
    coat_of(t)
    side_ = 1 - np.abs(t.n[:, 2])
    u, v = np.arctan2(t.wx, t.wz - .95) * .46, -t.wy
    pelt(t, u + .30 * side_ * t.wy * np.sign(t.wx), v)
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('stone').surface('smooth').tile('fur').brush(bear), bones=TRUNK, power=5)
S = Skin(trunk, far=1.1)


def leg_(t):
    coat_of(t)
    pelt(t, np.arctan2(np.abs(t.wx) - .41, -(t.wy - np.where(t.wy < .1, -.55, .74))) * .17, t.wz, smoothstep(t.wz, .08, .24) * (.55 + .45 * smoothstep(t.wz, .5, 1.)), .070, 3)
    t.shade(.45, smoothstep(t.wz, .16, .02), IR0).shade(.55, t.hollow, NIGHT)


def claw_(t):
    t.paint(t.ramp(t.z, [(0, IR0), (.08, IR2), (.20, '#d9d2c0')])).light(.4, smoothstep(t.n[:, 2], .2, .9), '#fffdf4')


W_, CL = .185, {'f': .20, 'h': .12}
for f, rr in (('f', ((.15, .22), (.200, .245), (.182, .210), (.158, .175), (.146, .156))), ('h', ((.14, .23), (.185, .245), (.160, .185), (.128, .150), (.128, .142)))):
    m.add(dens(paw_leg(*LEG[f], rr, W_, 5, .015, .022, 2100).paint('#ffffff').use('stone').surface('smooth').tile('fur').brush(leg_), .85), bones=[f + 'a.L', f + 'b.L', f + 'c.L'], power=7, mirror=True)
    g = None
    for i in range(5):                                                   # the claws: long, curved, standing off the toes
        x = (i - 2) * .8
        o = LEG[f][3] + A(x * W_ * .53, -W_ * 1.72 + .10 * W_ * abs(x), W_ * .52); l = CL[f] * (1 - .08 * abs(i - 2))
        c = tube([o, o + A(x * .010, -l * .45, .025), o + A(x * .014, -l * .85, -.018), o + A(x * .014, -l * 1.02, -W_ * .50 + .008)], [.031, .028, .018, .003], 9, 3, sharp=180)
        g = c if g is None else g + c
    m.add(dens(g.paint('#ffffff').use('bone').tile('lacquer', plain=True).brush(claw_), .8), f + 'c.L', mirror=True)

# ================================================================ head: broad skull, small round ears, a deep straight muzzle
hp = [ball((.250, .26, .225), 26, 18).move(0, -1.22, 1.31), tr([(0, -1.28, 1.255), (0, -1.46, 1.225), (0, -1.64, 1.205), (0, -1.725, 1.190)], [(.185, .160), (.148, .130), (.128, .108), (.094, .078)], 24)]
for q, _ in SIDES:
    hp += [ball((.115, .19, .150), 20, 14).move(q * .150, -1.20, 1.18), ball((.070, .13, .038), 14, 10).rot(-10, 0, q * 16).move(q * .082, -1.390, 1.372), ball((.070, .10, .055), 14, 10).move(q * .062, -1.60, 1.155),
           ball((.082, .060, .095), 16, 10).move(q * .185, -1.10, 1.475)]
skull = fuse(hp, .0145, 4, 4600); HS = Skin(skull, far=.7)
EY = A(0, -1.452, 1.318)


def face(t):
    x, y, z, up = np.abs(t.wx), t.wy, t.wz, t.n[:, 2]
    t.paint(t.ramp(z + .06 * up, [(1.02, C1), (1.18, C2), (1.34, C2), (1.50, C1)]))
    mz = smoothstep(y, -1.44, -1.56)
    t.paint(t.ramp(z, [(1.08, ICE3), (1.18, C3), (1.27, C2)]), mz * .85)   # a paler muzzle
    pelt(t, np.arctan2(t.wx, z - 1.20) * .23, -y, .25 + .7 * smoothstep(y, -1.56, -1.32), .050, 5)
    k = np.hypot((y - EY[1]) / .062, (z - EY[2]) / .036)
    t.paint(IR0, smoothstep(k, 1.5, .95) * (x > .06) * .95)
    t.shade(.55, smoothstep(np.hypot((y + 1.405) / .10, (z - 1.355) / .030), 1.2, .5) * (up < .45) * (x > .05), NIGHT)      # the shadow under the brow
    ear = smoothstep(np.hypot((x - .200) / .052, (z - 1.505) / .056), 1.05, .75) * (t.n[:, 1] < -.25)
    t.paint(IR0, ear * .9)
    ns = smoothstep(y, -1.705, -1.725) * smoothstep(np.hypot(x / 1.35, z - 1.205), .062, .050)
    t.paint(IR0, ns).light(.35, ns * smoothstep(up, .1, .7), ICE3)
    nl = smoothstep(np.hypot((x - .040) / .016, (z - 1.200) / .012), 1.2, .7) * (y < -1.72)
    t.shade(.9, nl, '#05080c').raise_(-.006, nl)
    lip = smoothstep(z, 1.122, 1.108) * smoothstep(y, -1.34, -1.42)
    t.paint(IR0, lip)
    wr = np.maximum.reduce([t.band(y + .35 * (z - 1.2), c, .012) for c in (-1.545, -1.585, -1.625)]) * smoothstep(np.abs(z - 1.235), .040, .015) * (x > .05)
    t.shade(.5, wr, NIGHT).raise_(-.006, wr)                              # the snarl over the nose
    t.shade(.65, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('stone').surface('smooth').tile('fur').brush(face), 1.7), 'head')
GUM, DEEP = '#4a1f2a', '#1c0a10'
m.add(tr([(0, -1.32, 1.115), (0, -1.50, 1.105), (0, -1.67, 1.105)], [(.115, .030), (.098, .026), (.066, .020)], 18).paint(DEEP).use('skin'), 'head')      # the palate, dark
jaw = fuse([tr([(0, -1.20, 1.085), (0, -1.42, 1.050), (0, -1.62, 1.050), (0, -1.68, 1.060)], [(.165, .075), (.120, .058), (.084, .046), (.058, .032)])], .0145, 3, 1200)


def jaw_(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, C2), (.15, C1), (.40, IR0), (.62, GUM), (1, DEEP)]))
    tg = smoothstep(np.abs(t.wx), .050, .038) * smoothstep(t.n[:, 2], .5, .8) * smoothstep(t.wy, -1.64, -1.60)
    t.paint('#7c3446', tg).raise_(.010, tg).shade(.5, t.band(t.wx, 0, .010) * tg, NIGHT)
    t.shade(.5, t.hollow, NIGHT)


m.add(dens(jaw.paint('#ffffff').use('skin').brush(jaw_), 1.2), 'jaw')


def teeth(rows, up):
    """One row of teeth in one part; rows: (x, y, z, length, thickness)."""
    g = None
    for x, y, z, l, r in rows:
        c = tube([(x, y, z), (x * 1.04, y - .012, z + up * l * .55), (x * .98, y + .010, z + up * l)], [r, r * .8, .002], 8, 2, sharp=180)
        g = c if g is None else g + c
    return g.paint('#f3eedd').use('bone')


m.add(teeth([(q * x, y, 1.115, l, r) for q in (1, -1) for x, y, l, r in ((.068, -1.655, .120, .023), (.026, -1.705, .042, .015), (.094, -1.56, .046, .017), (.106, -1.48, .042, .018))], -1), 'head')
m.add(teeth([(q * x, y, 1.075, l, r) for q in (1, -1) for x, y, l, r in ((.052, -1.625, .098, .020), (.020, -1.665, .032, .012), (.080, -1.54, .038, .016), (.092, -1.46, .036, .016))], 1), 'jaw')
for q, n in SIDES:
    p, nn = HS.ray((q * .05, EY[1], EY[2]), (q, -.80, .12))
    bb('eye' + n, p, p + nn * .06, 'head')
    m.add(eye_(p + nn * .004, nn, (q * .3, 1, .42), .036, .017), 'eye' + n)

# ================================================================ the coat: long pointed locks that lie back, in rows; one part for each region
rnd = np.random.default_rng(5)


def row(y, zc, a0, a1, n_, l, w, back=1., fall=.55, lift=.12, curl=.16, tilt=0.):
    out = []
    for a in np.linspace(a0, a1, n_):
        p, nn = S.ray((0, y + tilt * cos(a), zc), (sin(a), 0, cos(a)))
        d = unit(A(sin(a) * .10, back, -fall * abs(sin(a)) - .05))
        out.append(dict(p=p - nn * .025, n=nn, d=d, l=l * rnd.uniform(.85, 1.15), w=w, th=w * .26, lift=lift, curl=curl, side=rnd.uniform(-.10, .10)))
    return out


def furs(seed):
    def fn(t):                                                           # the same coat as the body: a lock shows by its shadow and its tip, not by another colour
        coat_of(t)
        i, q, u = strandwise(t)
        rr = np.abs(np.sin(i * 12.9898 + seed) * 43758.5453) % 1
        c = np.cos(u * pi * 4 + rr * 6 + q * 2)
        t.shade(.42, smoothstep(q, .55, .05) * .7, C0).light(.42, smoothstep(q, .45, 1.) * (.5 + .5 * rr), C3)
        t.shade(.40, smoothstep(c, -.2, -.9), C0).light(.20, smoothstep(c, .2, .9) * q, C3)
        t.shade(.55, smoothstep(np.abs(u), .70, 1.) * (.3 + q * .4), C0).shade(.5, t.hollow, NIGHT).raise_(.003, c)
    return fn


matt = lambda g: g.use('stone').surface('smooth').tile('fur')            # hair without the wet shine


def two(y, zc, a0, a1, n_, l, w, **k):
    """The same row on both sides; the back between them stays smooth."""
    return row(y, zc, a0, a1, n_, l, w, **k) + row(y, zc, -a1, -a0, n_, l, w, **k)


for j, L in enumerate((two(-1.02, 1.24, .95, 2.75, 9, .36, .125, fall=1.1, lift=.12, curl=.14), two(-.86, 1.20, .85, 2.75, 10, .44, .135, fall=1.1, lift=.12, curl=.14), two(-.62, 1.16, .80, 1.95, 8, .44, .14, fall=1.1, lift=.08, curl=.12),
                       row(.96, 1.02, -1.5, 1.5, 9, .26, .15, .5, 2.2, .06, .10))):
    m.add(dens(matt(locks(L, .34, 6, .40)).brush(furs(j)), .62), bones=TRUNK, power=5)
for f, zz in (('f', (.70, .50)), ('h', (.74, .52))):                      # feathers behind the forelegs, trousers behind the thighs
    a, b, c, p = LEG[f]
    for i, z in enumerate(zz[:1]):
        o = np.array([np.interp(z, [c[2], b[2], a[2]], [c[k], b[k], a[k]]) for k in range(3)])
        L = [dict(p=o + A(.13 * sin(w_), .15 * cos(w_), .03), n=(sin(w_), cos(w_), .1), d=(sin(w_) * .12, cos(w_) * .35, -1), l=.32 * rnd.uniform(.85, 1.15), w=.105, th=.035, lift=.07, curl=.10) for w_ in np.linspace(-1.5, 1.5, 7)]
        m.add(dens(matt(locks(L, .4, 6, .45)).brush(furs(11 + i)), .5), f + ('a' if i == 0 else 'b') + '.L', mirror=True)
CH = []
for q in (1, -1):                                                        # the cheeks
    for i, a in enumerate(np.linspace(.25, 1.15, 4) if q > 0 else np.linspace(1.15, .25, 4)):
        p, nn = HS.ray((0, -1.16, 1.22), (q * cos(a * .9), -.05, .55 - a * .95))
        CH.append(dict(p=p - nn * .015, n=nn, d=(q * .25, 1, -.45 - .3 * a), l=.24, w=.13, th=.035, lift=.16, curl=.14))
m.add(dens(matt(locks(CH, .4, 6, .45)).brush(furs(20)), .7), 'head')

# ================================================================ moves
X = effects(m, hit=(0, -3.6, .5), ward=(0, -2.1, 1.15), R=1.25, big=1.1, ice=7, flakes=5, mouth=(0, -1.70, 1.06), L=1.2)


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, ear=0):
    k = {'body': dict(rot=body, loc=at), 'chest': chest, 'loin': loin, 'neck': neck, 'head': dict(rot=head, scale=1.20), 'jaw': (jaw - 5, 0, 0)}
    for q, n in SIDES:
        k['ear' + n] = (-ear, 0, 0)
    return k


m.stance({})
m.base = {'f.L': A(-.02, -.14, 0), 'f.R': A(.02, .08, 0), 'h.L': A(.0, .10, 0), 'h.R': A(0, -.10, 0)}
STILL = ps(at=(0, 0, -.03))
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 110
    m.move('idle', IDLE, merge({0: STILL, 28: ps(at=(0, 0, -.015), chest=(-1.5, 0, 0), neck=(-2, 0, 6), head=(2, 0, 7), ear=-6), 55: ps(at=(0, 0, -.045), chest=(1.5, 0, 0), neck=(4, 0, 0), head=(2, 0, 0), jaw=4), 82: ps(at=(0, 0, -.015), chest=(-1.5, 0, 0), neck=(-1, 0, -7), head=(2, 0, -8), jaw=2), IDLE: STILL},
                                eyelids((0, 1), (62, 1), (66, .08), (72, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT, LAND = 88, 42, -1.55                                       # two steps, up on the hind legs, and both paws down with the whole hill behind them
    ST = {}
    for l in m.legs:
        i = 1 if l[-1] == 'L' else 0
        if l[0] == 'f':
            t = {0: (0, 0, 0, 0), 6 + i: (0, 0, 0, 0), 12 + i: (0, -.45, .20, 25), 18 + i: (0, -.85, 0, 0), 22: (0, -.88, .05, 15), 30 + i: (0, -1.15, 1.30, 20), 35: (0, -1.40, 1.35, -10), HIT: (0, LAND - .45, 0, 0), 58: (0, LAND - .45, 0, 0)}
            t.update(step_home(LAND - .45, 59, 84, i, .16))
        else:
            t = {0: (0, 0, 0, 0), 10 + i: (0, 0, 0, 0), 15 + i: (0, -.80, .16, 22), 21 + i: (0, LAND + .15, 0, 0), 58: (0, LAND + .15, 0, 0)}
            t.update(step_home(LAND + .15, 59, 84, 1 - i, .14))
        t[ATT] = (0, 0, 0, 0)
        ST[l] = track({f_: v for f_, v in t.items() if f_ <= ATT})
    K = merge({0: STILL, 8: ps(body=(3, 0, 0), at=(0, -.05, -.10), neck=(8, 0, 0), head=(4, 0, 0), ear=14), 19: ps(body=(-4, 0, 0), at=(0, -1.10, -.04), neck=(6, 0, 0), head=(2, 0, 0), ear=18), 31: ps(body=(-48, 0, 0), at=(0, LAND + .20, .52), chest=(-8, 0, 0), loin=(16, 0, 0), neck=(14, 0, 0), head=(22, 0, 0), jaw=26, ear=26),
               36: ps(body=(-46, 0, 0), at=(0, LAND + .05, .54), chest=(-8, 0, 0), loin=(16, 0, 0), neck=(16, 0, 0), head=(20, 0, 0), jaw=32, ear=26), HIT: ps(body=(10, 0, 0), at=(0, LAND, -.18), chest=(6, 0, 0), loin=(-5, 0, 0), neck=(10, 0, 0), head=(-8, 0, 0), jaw=28, ear=30),
               46: ps(body=(8, 0, 0), at=(0, LAND, -.16), chest=(5, 0, 0), neck=(6, 0, 0), head=(-8, 0, 0), jaw=30, ear=28), 57: ps(body=(6, 0, 0), at=(0, LAND, -.12), chest=(4, 0, 0), neck=(4, 0, 0), head=(-4, 0, 0), jaw=14, ear=16), 72: ps(at=(0, LAND * .5, -.04), neck=(2, 0, -5), head=(0, 0, -5)), ATT: STILL},
              eyelids((0, 1), (30, 1.2), (HIT, .5), (50, 1), (ATT, 1)))
    blow(m, K, HIT, stay=20)
    whirl(m, K, 14, 40, 1.1, (0, -1.0, 0))
    m.move('attack', ATT, K, ST, hit=HIT)

    DEF, GA, GB = 70, 16, 50                                             # he lies down behind his own ring
    HIL = lambda k=0: ps(body=(7, 0, 0), at=(0, .12 + .08 * k, -.30 - .03 * k), chest=(6, 0, 0), loin=(-5, 0, 0), neck=(14, 0, 0), head=(12, 0, 0), jaw=4 + 10 * k, ear=26)
    K = merge({0: STILL, 7: ps(body=(-4, 0, 0), at=(0, 0, .02), neck=(-6, 0, 0)), 15: HIL(), 28: HIL(), 33: HIL(1), 41: HIL(), GB: HIL(), 61: ps(at=(0, .02, -.05), neck=(3, 0, 0)), DEF: STILL}, eyelids((0, 1), (15, .7), (33, .3), (43, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 30)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 80                                                             # a small snowy hill with a ring of stones. Then it gets up.
    LOWB = ps(body=(4, 0, 0), at=(0, .05, -.62), chest=(4, 0, 0), loin=(-4, 0, 0), neck=(18, 0, 0), head=(12, 0, 0), ear=30)
    SPL = {l: track({0: (.16 * (1 if l[-1] == 'L' else -1), -.24 if l[0] == 'f' else -.10, 0, 0), 26: (.16 * (1 if l[-1] == 'L' else -1), -.24 if l[0] == 'f' else -.10, 0, 0), 32 + 3 * (l in ('f.L', 'h.R')): (.05, -.10, .10, 12), 38 + 3 * (l in ('f.L', 'h.R')): (0, 0, 0, 0), SUM: (0, 0, 0, 0)}) for l in m.legs}
    K = merge({0: LOWB, 16: LOWB, 26: ps(body=(-3, 0, 0), at=(0, .05, -.42), neck=(4, 0, 0), head=(0, 0, 0), ear=10), 42: ps(at=(0, 0, .02), neck=(4, 0, 0)), 52: ps(body=(-7, 0, 0), at=(0, .06, .02), chest=(-6, 0, 0), neck=(-14, 0, 4), head=(-14, 0, 4), jaw=34, ear=28), 64: ps(body=(-7, 0, 0), at=(0, .06, .02), chest=(-6, 0, 0), neck=(-13, 0, -4), head=(-12, 0, -4), jaw=30, ear=28), SUM: STILL},
              eyelids((0, .05), (16, .05), (24, 1), (52, 1.2), (SUM, 1)))
    MF = m.track(SUM, K, SPL)
    whirl(m, K, 18, 52, 1.4)
    show(m, K, 'fx_ring', (26, .3), (36, 1.6), (43, 2.0), (46, .02))
    frost(m, K, 53, lambda f: MF(f, 'head', X.mouth), (-24, 0, 0), 2, .9)
    m.move('summon', SUM, K, SPL)


def card():                                                               # up on the hind legs, one paw in the air
    p = ps(body=(-50, 0, 0), at=(0, .02, .52), chest=(-6, 0, 2), loin=(27, 0, 0), neck=(30, 0, 6), head=(32, 0, 8), jaw=40, ear=20)
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, {'f.L': lambda f: A(.62, -.34, 2.02, -20), 'f.R': lambda f: A(-.10, -.56, .92, 10), 'h.L': lambda f: A(.06, -.12, 0, 0)}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=36, pitch=-6, zoom=1.12), ao_tint=NIGHT)
