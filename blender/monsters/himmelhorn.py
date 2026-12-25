"""Himmelhorn, Who Carries the Winter Sky: a stag with the northern light hanging in his antlers. The beams are bark of the world tree with iron rings; between the tines hang
folded curtains of green, blue and violet that light his back. A red deer's build: deep neck with a mane, light legs, a straight and quiet way of standing.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *

m = Beast('himmelhorn', 'Himmelhorn, Who Carries the Winter Sky', deck='Norse', attribute='LIGHT', type='Beast', level=6, role='medium', atk=2400, defense=1800, accent='#5fe3e8', range='ranged',
          lore='Every autumn he drops his antlers, as stags do, and for some weeks the nights in the North are quite black. Nobody complains. They all remember the year in which somebody took one home.')
m.aim, m.size = 35000, 1.32
SIDES = ((1, '.L'), (-1, '.R'))
bb = m.bone
tr = lambda P, r, s=22: tube(P, r, s, 5, sharp=180)
bb('root', (0, 0, 0), (0, 0, .3)); bb('body', (0, .15, 1.36), (0, -.15, 1.36), 'root'); bb('chest', (0, -.10, 1.36), (0, -.52, 1.38), 'body'); bb('loin', (0, .15, 1.36), (0, .66, 1.36), 'body')
bb('neck1', (0, -.54, 1.48), (0, -.76, 1.80), 'chest'); bb('neck2', (0, -.76, 1.80), (0, -.90, 2.10), 'neck1'); bb('head', (0, -.90, 2.12), (0, -1.36, 1.92), 'neck2'); bb('jaw', (0, -.96, 1.98), (0, -1.28, 1.86), 'head')
G = .24                                                                  # the rest pose stands this high over the ground: short strong legs, the stance sets him down
LEG = {'f': (A(.215, -.46, 1.16), A(.232, -.50, .80), A(.230, -.45, .22 + G), A(.230, -.50, G)), 'h': (A(.220, .58, 1.24), A(.260, .40, .98), A(.240, .74, .54 + G * .8), A(.240, .67, G))}
for q, n in SIDES:
    s = A(q, 1, 1)
    for f, (a, b, c, p) in LEG.items():
        bb(f + 'a' + n, a * s, b * s, 'chest' if f == 'f' else 'loin'); bb(f + 'b' + n, b * s, c * s, f + 'a' + n); bb(f + 'c' + n, c * s, (p + A(0, -.06, .05)) * s, f + 'b' + n)
        m.leg(f + n, (f + 'a' + n, f + 'b' + n, f + 'c' + n), p * s, c * s, (q * .04, -1, .05))
    bb('ear' + n, (q * .11, -.88, 2.18), (q * .30, -.82, 2.22), 'head')
TRUNK = ['chest', 'loin', 'body', 'neck1', 'neck2']
trunk = fuse([ball((.345, .40, .40), 26, 18).move(0, -.38, 1.32), tr([(0, -.40, 1.38), (0, 0, 1.33), (0, .34, 1.35), (0, .66, 1.38)], [(.305, .335), (.335, .325), (.310, .305), (.260, .27)]), ball((.330, .36, .33), 24, 16).move(0, .54, 1.37),
              tr([(0, -.40, 1.50), (0, -.60, 1.62), (0, -.76, 1.86), (0, -.88, 2.10), (0, -.92, 2.20)], [(.245, .32), (.230, .30), (.185, .225), (.140, .165), (.110, .125)]), tr([(0, .78, 1.46), (0, .90, 1.40), (0, .95, 1.27)], [(.07, .06), (.075, .06), (.03, .03)])]
             + [tr([a * A(q * .85, 1, 1) + A(0, 0, .22), a * A(q, 1, 1), (a * .5 + b * .5) * A(q, 1, 1)], [(.15, .19), (.142, .172), (.108, .122)] if f == 'f' else [(.165, .235), (.168, .225), (.130, .160)], 16) for q in (1, -1) for f, (a, b, c, p) in LEG.items()], .030, 7, 5200)


def deer(t):
    up, x, y, z = t.n[:, 2], np.abs(t.wx), t.wy, t.wz
    t.paint(t.ramp(z + .16 * up, [(.15, ICE0), (.65, ICE1), (1.10, ICE2), (1.50, ICE3), (2.2, ICE3)]))
    t.paint(ICE4, smoothstep(up, -.35, -.75) * .8 + smoothstep(y, .80, .90) * smoothstep(z, 1.55, 1.40))      # belly and mirror
    bk = smoothstep(up, .25, .75) * smoothstep(y, -.52, -.38)
    polar(t2 := t, np.clip((y + .5) / 1.4, 0, 1)) if 0 else None
    t.paint(t.ramp(np.clip((y + .45) / 1.3 + .10 * np.sin(x * 14), 0, 1), AUR), bk * .42)      # the sky shines on his back
    t.paint(ICE0, smoothstep(x, .045, .022) * smoothstep(up, .3, .6) * (y > -.45))
    P_ = Pad(t, t.wx, y, smoothstep(up, .25, .5))                         # one row of marks along the spine, large enough for the table
    for i, y0 in enumerate((-.16, .16, .48)):
        shine(t, mark(t, P_, (3, 0, 2)[i], 0, y0, .24, 0, .028), mark(t, P_, (3, 0, 2)[i], 0, y0, .24, 0, .064), AUR[1][1], '#eafff8')
    coat(t, np.arctan2(t.wx, z - 1.2) * .30, -y - .2 * z, .10, 2.8, .30 * smoothstep(np.abs(y - .1), .25, .6))
    t.shade(.6, t.hollow, NIGHT)


m.add(trunk.paint('#ffffff').use('hair').tile('fur').brush(deer), bones=TRUNK, power=5)
S = Skin(trunk, far=1.2)


def leg_(t):
    z = t.wz - G
    deer(t)
    t.paint(t.ramp(z, [(0, IR1), (.5, ICE0), (.95, ICE1)]), smoothstep(z, 1.02, .80))
    h = smoothstep(z, .115, .108)
    t.paint(t.ramp(z, [(0, IR0), (.09, IR2), (.11, PALE1)]), h).raise_(-.006, t.band(z, .112, .012))
    cl = t.soft(.006 - np.abs(np.abs(t.wx) - np.where(np.abs(t.wy + .5) < .4, .230, .240))) * h * (t.n[:, 1] < -.2)
    t.shade(.8, cl, IR0).raise_(-.008, cl)


for f, (a, b, c, p) in LEG.items():
    if f == 'f':
        P_l, R_l = [a, a * .5 + b * .5, b + A(0, 0, .04), b + A(0, -.004, -.04), b * .5 + c * .5, c, p + A(0, .0, .10)], [(.108, .132), (.086, .104), (.070, .080), (.064, .074), (.050, .058), (.057, .063), (.062, .070)]
    else:
        P_l, R_l = [a + A(0, 0, -.04), a * .5 + b * .5, b, b * .5 + c * .5 + A(0, .015, 0), c + A(0, .008, .02), c * .5 + p * .5 + A(0, .03, .05), p + A(0, .03, .20), p + A(0, 0, .10)], [(.15, .19), (.136, .172), (.110, .130), (.072, .092), (.060, .078), (.050, .059), (.057, .063), (.062, .070)]
    g = fuse([tr(P_l, R_l, 18), lathe([(0, 0), (.102, 0), (.097, .02), (.072, .112), (0, .118)], 20, 2, 180).scale(.92, 1.12, 1).move(*p)], .0165, 3, 1400)
    g.v[:, 2] = np.maximum(g.v[:, 2], G)
    m.add(dens(g.paint('#ffffff').use('hair').tile('fur').brush(leg_), .85), bones=[f + 'a.L', f + 'b.L', f + 'c.L'], power=7, mirror=True)

# ================================================================ head
O = A(0, -.925, 2.115)
FW = unit(A(0, -.86, -.42)); UPH = unit(np.cross(A(1, 0, 0), FW)); UPH = UPH if UPH[2] > 0 else -UPH
loc = lambda x, f, u: O + A(1, 0, 0) * x + FW * f + UPH * u
hp = [tr([loc(0, -.08, 0), loc(0, .08, .01), loc(0, .24, -.005), loc(0, .40, -.02), loc(0, .50, -.03)], [(.105, .115), (.112, .118), (.080, .084), (.058, .062), (.048, .048)], 22)]
for q, _ in SIDES:
    hp += [ball((.042, .10, .085), 16, 10).aim(loc(q * .066, .06, -.055), UPH, -FW), ball((.026, .062, .024), 12, 8).aim(loc(q * .080, .135, .052), UPH, -FW), ball((.044, .044, .060), 12, 8).aim(loc(q * .066, .01, .115), UPH, -FW)]
skull = fuse(hp, .0125, 4, 2800); HS = Skin(skull, far=.6)


def face(t):
    p = np.stack([t.wx, t.wy, t.wz], 1) - O
    f, u, x = p @ FW, p @ UPH, np.abs(t.wx)
    t.paint(t.ramp(f, [(-.05, ICE3), (.2, ICE2), (.40, ICE1), (.46, ICE0)]))
    t.paint(ICE4, smoothstep(u, -.03, -.07)).paint(ICE4, smoothstep(np.hypot((f - .13) / .085, (u - .015) / .055), 1.2, .9) * (x > .05))
    k = np.hypot((f - .145) / .046, (u - .022) / .026)
    t.paint(IR0, smoothstep(k, 1.25, .95) * (x > .04))
    t.paint(IR0, smoothstep(f, .485, .510))
    P_ = Pad(t, t.wx, -f, smoothstep(t.n @ UPH, .3, .6))
    shine(t, mark(t, P_, 1, 0, -.20, .20, 0, .018), mark(t, P_, 1, 0, -.20, .20, 0, .040), AUR[1][1], '#eafff8')
    ml = t.soft(.004 - np.abs(u + .052)) * (f > .30) * (np.abs(t.n[:, 0]) > .2)
    t.shade(.8, ml, NIGHT).shade(.6, t.hollow, NIGHT)


m.add(dens(skull.paint('#ffffff').use('hair').tile('fur').brush(face), 1.7), 'head')
for q, n in SIDES:
    p, nn = HS.ray(loc(q * .04, .148, .024), A(q, 0, 0) + UPH * .22 + FW * .18)
    bb('eye' + n, p, p + nn * .05, 'head')
    m.add(eye_(p + nn * .004, nn, -FW + UPH * .45, .046, .021, UPH), 'eye' + n)
    g = petal((q * .085, -.880, 2.180), (q * 1, .18, .34), (q * .1, .8, -.35), .27, .115, 6, bud(9, .85, .55, .40), .016, -.8, 14)
    g.p0[:, 1] = np.where(g.top, 0, .1)
    m.add(g.paint('#ffffff').use('hair').tile('fur').brush(lambda t: (t.paint(t.ramp(t.z / .27, [(0, ICE2), (.6, ICE3), (1, ICE0)])), t.shade(.55, (t.y < .05) * smoothstep(np.abs(t.x), .05, .01), NIGHT))), 'ear' + n)

# ================================================================ antlers: one tree each, melted together, and the light between the tines
bb('crown', (0, -.885, 2.24), (0, -.885, 2.60), 'head')                    # carries the antlers: laid back over the shoulders in ps()
MAIN = np.array([(.075, -.885, 2.24), (.20, -.76, 2.44), (.44, -.66, 2.70), (.66, -.64, 3.02), (.72, -.72, 3.36), (.62, -.82, 3.62)])
TI = [[(.12, -.84, 2.32), (.17, -1.05, 2.38), (.17, -1.22, 2.56)], [(.32, -.70, 2.57), (.42, -.92, 2.72), (.44, -1.02, 2.94)], [(.56, -.65, 2.86), (.80, -.76, 2.96), (.92, -.84, 3.16)], [(.70, -.66, 3.16), (.92, -.62, 3.34), (1.00, -.66, 3.56)], [(.70, -.74, 3.42), (.74, -.60, 3.62), (.80, -.56, 3.80)]]
ant = fuse([tr(MAIN, [.058, .054, .050, .046, .034, .014], 14)] + [tr(x, [.040, .030, .009], 12) for x in TI], .0155, 2, 3000)


def antler(t):
    p = np.stack([np.abs(t.wx), t.wy, t.wz], 1)
    q = np.clip((t.wz - 2.24) / 1.45, 0, 1)
    g = np.sin((np.arctan2(t.wy + .72, np.abs(t.wx) - .45) * 7 + t.wz * 9 + 1.5 * np.sin(t.wz * 11)) * 2) * .5 + .5
    t.paint(t.ramp(np.clip(.25 + .45 * q + .30 * g, 0, 1), [(0, OAK0), (.5, '#8a6a50'), (1, '#e4d6c0')])).raise_(.007, g)
    d = np.minimum.reduce([np.linalg.norm(p - A(*x[-1]), axis=1) for x in TI] + [np.linalg.norm(p - MAIN[-1], axis=1)])
    t.paint('#eafff8', smoothstep(d, .20, .04))
    for z0 in (2.36,):                                                    # an iron ring at the root
        k = t.soft(.050 - np.abs(np.linalg.norm(p - MAIN[0], axis=1) - .155))
        t.paint(IR1, k).raise_(.010, k)
        e = np.maximum(t.band(np.linalg.norm(p - MAIN[0], axis=1), .115, .014), t.band(np.linalg.norm(p - MAIN[0], axis=1), .195, .014))
        t.paint(PALE, e)
    t.shade(.5, t.hollow, NIGHT)


m.add(dens(ant.paint('#ffffff').use('bone').tile('bark', plain=True).brush(antler), 1.2), 'crown', mirror=True)
for q, n in SIDES:
    bb('sky' + n, (q * .50, -.62, 2.76), (q * .58, -.20, 2.76), 'crown')
C1 = spline(np.array([(.16, -.80, 2.38), (.34, -.69, 2.60), (.58, -.645, 2.90), (.70, -.68, 3.18), (.71, -.72, 3.34)]), 8)      # upper hem: along the beam
nq = 9
V, P0 = [], []
kk = np.linspace(0, 1, len(C1))
for i, k in enumerate(kk):
    fl = .115 * math.sin(k * 5.2 * pi) * (1 if k < 1 else 0)
    for j in range(nq):
        v = j / (nq - 1)
        L_ = .66 + .42 * math.sin(pi * min(1, k * 1.05)) + .10 * math.sin(k * 21)
        L_ *= 1 - .72 * float(smoothstep(k, .70, 1.))                    # it runs out along the beam: no loose rag at the tip
        V.append(C1[i] + A(.10 + fl * v * 1.2, .92, -.42 + .30 * k) * v * L_ + A(fl * v, 0, .07 * math.sin(v * 3 + k * 9) * v))
        P0.append((k, 0, v))
ix = np.arange(len(kk) * nq).reshape(len(kk), nq)
sky = Geo(np.array(V), [(ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]) for i in range(len(kk) - 1) for j in range(nq - 1)], mat='glow:#5fe3e8', sharp=180)
sky.p0 = np.array(P0, float)
n1 = len(sky.v); v_ = sky.p0[:, 2].copy()
sky.solidify(.018)                                                       # two sides: a single sheet would show the ink of its own outline
v_ = np.concatenate([v_, v_]) if len(sky.v) == 2 * n1 else sky.p0[:, 2].copy()


def sky_(t):
    k, v = t.x, t.z
    f = .5 + .5 * np.cos(k * 5.2 * pi * 1.0 + .6)
    t.paint(t.ramp(np.clip(1 - v + (f - .5) * .22, 0, 1), AUR)).shade(.45, (1 - f) * .8, '#0f3a7a').light(.5, f ** 4 * smoothstep(v, .1, .6), '#eafff8')
    t.light(.7, smoothstep(v, .88, .98), '#d8ffee')


k_ = sky.p0[:, 0]; hang = smoothstep(v_, .15, .60) * (1 - .8 * smoothstep(k_, .55, .95))
sky.w = ('map', {'crown': 1 - hang, 'sky.L': hang}, 0)
m.add(sky.paint('#ffffff').brush(sky_), mirror=True)
m.soft = [dict(bones=['sky' + n], w=.34, gain=.9, amp=5, axis=(1, 0, .4), most=34, phase=i * 1.1) for i, (_, n) in enumerate(SIDES)]

# ================================================================ mane, torc, sign
rnd = np.random.default_rng(6)
L = []
for j, (y, zc, l, w, n_) in enumerate(((-.50, 1.50, .52, .34, 7), (-.62, 1.66, .46, .31, 7), (-.74, 1.86, .40, .27, 7))):
    for a in np.linspace(-1.9, 1.9, n_):
        p, nn = S.ray((0, y, zc), (sin(a), -cos(a), .10))
        L.append(dict(p=p - nn * .015, n=nn, d=unit(A(sin(a) * .15, .25 * abs(sin(a)) - .06, -1)), l=l * rnd.uniform(.9, 1.1) * (1.15 - .25 * abs(sin(a))), w=w, lift=.17, curl=.18, side=rnd.uniform(-.07, .07)))
m.add(dens(locks(L).brush(fur(ICE1, ICE3, ICE4)), .75), bones=TRUNK, power=5)
ND = unit(MAIN[0] * 0 + A(0, -.40, .92)); e2 = unit(np.cross(A(1, 0, 0), ND))
col = strap(S, [A(0, -.815, 1.965)] * 18, [A(1, 0, 0) * sin(x) + e2 * cos(x) for x in np.linspace(0, 2 * pi, 18, endpoint=False)], .125, .030, .032, True, 3)
m.add(dens(col.use('metal').brush(lambda t: (iron(t, np.full(len(t.p), .5)), belt(t, t.z, t.x, .061, 3, count=(5, col.long), line=.014, deep=.010))), 1.4), bones=['neck2', 'neck1'], power=4)
p, nn = S.ray((0, -.36, 1.34), (0, -1, .02)); R = .145
m.add(dens(brooch(R).brush(sign(R)).aim(p + nn * .075, unit(nn + A(0, 0, .1)), UP), 1.6), 'chest')

# ================================================================ moves
X = effects(m, hit=(0, -4.6, .8), ward=(0, -1.95, 1.45), R=1.3, big=1.05, ice=6, flakes=7)
lights(m, (0, -4.6, 0), 3, 2.4, 1.7)
for i in range(3):                                                       # three curtains that run over the ground to the rival
    fx_bone(m, f'fx_run{i}', (0, -2.2, .05))
    m.add(curtain(1.5, .9, 1.4, .16, 28, .85, i * 1.7).move((-.55, 0, .55)[i], -2.2, .05), f'fx_run{i}')


def ps(body=(0, 0, 0), at=(0, 0, 0), chest=(0, 0, 0), loin=(0, 0, 0), neck=(0, 0, 0), neck2=None, head=(0, 0, 0), ear=0, sky=0):
    neck2 = neck2 or tuple(.7 * x for x in neck)
    w = 1 - min(max(neck[0] / 26, 0), 1)                                  # at rest the neck reaches forward and the antlers lie back; thrown down, they come forward
    k = {'body': dict(rot=body, loc=(at[0], at[1], at[2] - G)), 'chest': chest, 'loin': loin, 'neck1': (neck[0] + 25 * w, *neck[1:]), 'neck2': (neck2[0] + 15 * w, *neck2[1:]), 'head': (head[0] - 32 * w, *head[1:]), 'crown': (-46 - 37 * w, 0, 0)}
    for q, n in SIDES:
        k['ear' + n] = (0, q * ear, q * ear)
        k['sky' + n] = (34 + 10 * w + sky, 0, 0)
    return k


m.stance({})
m.base = {'f.L': A(0, -.14, -G), 'f.R': A(0, .07, -G), 'h.L': A(0, .10, -G), 'h.R': A(0, -.12, -G)}
STILL = ps(at=(0, 0, -.03))
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 110
    m.move('idle', IDLE, merge({0: STILL, 28: ps(at=(0, 0, -.018), neck=(-2, 0, 6), head=(1, 0, 6), ear=8, sky=6), 55: ps(at=(0, 0, -.038), chest=(1, 0, 0), neck=(2, 0, 3), head=(3, 0, 2), sky=-5), 82: ps(at=(0, 0, -.018), neck=(-1, 0, -6), head=(1, 0, -7), ear=-8, sky=6), IDLE: STILL}, eyelids((0, 1), (60, 1), (64, .08), (69, 1), (IDLE, 1))), loop=True, step=3)

    ATT, HIT = 80, 42                                                    # he lifts the sky, throws the head down, and the light runs over the ground
    ST = {'f.R': track({0: (0, 0, 0, 0), 8: (0, 0, 0, 0), 15: (0, -.20, .42, 40), 24: (0, -.20, .44, 40), 31: (0, -.34, 0, 0), 56: (0, -.34, 0, 0), 62: (0, -.18, .12, 20), 68: (0, 0, 0, 0), ATT: (0, 0, 0, 0)}),
          'f.L': track({0: (0, 0, 0, 0), 26: (0, 0, 0, 0), 30: (0, -.20, .16, 24), 35: (0, -.42, 0, 0), 60: (0, -.42, 0, 0), 66: (0, -.2, .12, 20), 73: (0, 0, 0, 0), ATT: (0, 0, 0, 0)})}
    K = merge({0: STILL, 14: ps(body=(-9, 0, 0), at=(0, .14, .02), chest=(-3, 0, 0), neck=(-12, 0, 0), head=(4, 0, 0), ear=20, sky=-14), 24: ps(body=(-11, 0, 0), at=(0, .18, .03), chest=(-4, 0, 0), neck=(-15, 0, 0), head=(2, 0, 0), ear=22, sky=-24),
               33: ps(body=(8, 0, 0), at=(0, -.30, -.14), chest=(5, 0, 0), neck=(30, 0, 0), neck2=(26, 0, 0), head=(18, 0, 0), ear=26, sky=30), 46: ps(body=(8, 0, 0), at=(0, -.30, -.13), chest=(5, 0, 0), neck=(28, 0, 3), neck2=(24, 0, 0), head=(16, 0, 4), ear=24, sky=12), 57: ps(body=(6, 0, 0), at=(0, -.27, -.10), chest=(4, 0, 0), neck=(20, 0, -2), head=(10, 0, -4), ear=16),
               70: ps(at=(0, -.05, -.03), neck=(-2, 0, 0), sky=8), ATT: STILL}, eyelids((0, 1), (24, 1.2), (33, .7), (60, 1), (ATT, 1)))
    for i in range(3):
        t = 30 + 2 * i
        show(m, K, f'fx_run{i}', (t, (.4, .1, .3), (0, .4, 0)), (t + 4, (.9, 1.0, .9), (0, -.7, 0), (0, 0, 6 * (i - 1))), (t + 9, (1.1, 1, 1.15), (0, -1.8, 0), (0, 0, -6 * (i - 1))), (t + 14, (1.0, 1, .1), (0, -2.4, 0)))
        r = (0, 0, (0, 62, -58)[i]); t = HIT + 1 + 2 * i
        show(m, K, f'fx_light{i}', (t, (.5, .5, .10), (0, 0, 0), r), (t + 6, (1.0, 1.0, 1.1), (0, 0, 0), r), (t + 16, (1.1, 1, 1.0), (0, 0, .1), tuple(A(*r) + A(0, 0, 14))), (t + 23, (1.2, 1, .06), (0, 0, .2), tuple(A(*r) + A(0, 0, 20))))
    blow(m, K, HIT, stay=14)
    m.move('attack', ATT, K, ST, hit=HIT)

    DEF, GA, GB = 68, 15, 48                                             # the crown goes down like a gate
    GATE = lambda k=0: ps(body=(5, 0, 0), at=(0, .10 + .10 * k, -.14 - .03 * k), chest=(4, 0, 0), neck=(20 - 4 * k, 0, 0), neck2=(18, 0, 0), head=(26, 0, 0), ear=26, sky=-10 + 24 * k)
    K = merge({0: STILL, 7: ps(body=(-4, 0, 0), at=(0, .04, .02), neck=(-8, 0, 0), sky=-8), 14: GATE(), 27: GATE(), 31: GATE(1), 38: GATE(), GB: GATE(), 60: ps(at=(0, .02, -.04), neck=(3, 0, 0)), DEF: STILL}, eyelids((0, 1), (14, .7), (31, .35), (40, .8), (DEF, 1)))
    guard_(m, K, GA, GB, 28)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 74                                                             # he walks down out of the sky, step by step, as if there were a stair of light
    UPS = {}
    for l in m.legs:
        i, h = (1 if l[-1] == 'L' else 0), (0 if l[0] == 'f' else 1)
        ph = (i + h) % 2
        t = {0: (0, 2.6, 1.7, 0)}
        for j in range(4):
            a_ = 1 + 11 * j + 5.5 * ph
            y0, y1, z0, z1 = 2.6 * (1 - j / 4), 2.6 * (1 - (j + 1) / 4), 1.7 * (1 - j / 4), 1.7 * (1 - (j + 1) / 4)
            t[a_] = (0, y0, z0, 0); t[a_ + 3] = (0, (y0 + y1) / 2, max(z0, z1) + .06, 24); t[a_ + 6] = (0, y1, z1, 0)
        t[SUM] = (0, 0, 0, 0)
        UPS[l] = track(t)
    K = merge({0: ps(body=(8, 0, 0), at=(0, 2.6, 1.68), neck=(4, 0, 0), sky=8)}, {6 + 6 * j: ps(body=(8 - j, 0, 0), at=(0, 2.6 * (1 - (6 + 6 * j) / 48), 1.7 * (1 - (6 + 6 * j) / 48) + .03 * (j % 2)), neck=(3 + 4 * (j % 2), 0, 0), sky=10 * (-1) ** j) for j in range(7)},
              {50: ps(at=(0, 0, -.05), neck=(6, 0, 0)), 58: ps(body=(-5, 0, 0), at=(0, .05, .0), neck=(-14, 0, 0), head=(-10, 0, 0), ear=20, sky=-18), 66: ps(body=(-4, 0, 0), at=(0, .04, .0), neck=(-12, 0, 0), head=(-8, 0, 0), ear=18, sky=-10), SUM: STILL}, eyelids((0, 1), (58, 1.1), (SUM, 1)))
    for i in range(3):
        d = (0, 4.6 + 1.9 - .8 * i, (.95, .45, .0)[i]); t = 1 + 11 * i
        show(m, K, f'fx_light{i}', (t, (.3, .5, .1), d), (t + 6, (.62, .8, .55), d), (t + 18, (.70, .9, .5), d), (t + 26, (.8, 1, .05), d))
    whirl(m, K, 30, 64, 1.1)
    m.move('summon', SUM, K, UPS)


def card():
    p = ps(body=(-4, 0, 0), at=(0, 0, 0), chest=(-2, 0, 3), neck=(-4, 0, 9), head=(6, 0, 12), ear=8, sky=6)
    m.move('card', 8, {0: p, 4: dict(p), 8: p}, {'f.R': lambda f: A(0, -.16, .34, 40)}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=48, pitch=8, zoom=1.12), ao_tint=NIGHT)
