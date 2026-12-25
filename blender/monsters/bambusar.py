"""Bambusar, Lance of the Whispering Grove: a golden bamboo with the green groove (Phyllostachys vivax) that grew into a stag. Every limb is a cane: hollow joints with the double line of the node
and the white bloom beneath it; one looks between the canes of his body. Muzzle and antlers are cut on the slant, as canes are set out at the new year; the husks of the
young shoot cover his shoulders, one great leaf lies over his back, a fan of narrow ones is his tail."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('bambusar', 'Bambusar, Lance of the Whispering Grove', deck='Garden', role='medium', attribute='WIND', type='Plant', level=6, atk=2400, defense=1700, accent='#d9e87a',
            range='melee', reach=4.0, lore='He grew a hand every night and listened to the wind every day. When the storm had broken all the old trees of the valley he was still bowing, and then he stood up.')
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .62, 1.42), (0, .18, 1.46), 'root')
m.bone('chest', (0, .14, 1.46), (0, -.40, 1.54), 'hips')
m.bone('neck', (0, -.42, 1.62), (0, -.70, 2.12), 'chest')
m.bone('head', (0, -.72, 2.16), (0, -1.10, 2.02), 'neck')
LEG = ((1, 'L'), (-1, 'R'))
for q, n in LEG:
    m.bone(f'leg1.{n}', (q * .22, .62, 1.38), (q * .26, .48, .86), 'hips')
    m.bone(f'leg2.{n}', (q * .26, .48, .86), (q * .26, .72, .20), f'leg1.{n}')
    m.bone(f'foot.{n}', (q * .26, .72, .20), (q * .26, .66, .02), f'leg2.{n}')
    m.bone(f'leg1.f{n}', (q * .24, -.38, 1.42), (q * .27, -.30, .82), 'chest')
    m.bone(f'leg2.f{n}', (q * .27, -.30, .82), (q * .27, -.36, .20), f'leg1.f{n}')
    m.bone(f'foot.f{n}', (q * .27, -.36, .20), (q * .27, -.42, .02), f'leg2.f{n}')
A = Actor(m, arms=(), legs=('L', 'R', 'fL', 'fR'))
A.pole0 = {'fL': (0, 1, 0), 'fR': (0, 1, 0)}




GOLD = ('#ffe48e', '#eab63c', '#c9871e', '#8f5514', '#3a1f08', '#2a7a35')      # golden bamboo with the green groove, as it really grows


def put(path, r, nodes, bones, **k):
    ex = k.pop('extra', None)
    g, n = culm(path, r, nodes, **k)
    g = g.paint('#ffffff').use('bone').surface('smooth')
    m.add(g.brush(culmart(n, extra=ex, pal=GOLD)), **({'bone': bones} if isinstance(bones, str) else {'bones': bones, 'power': 8}))
    return g


# ---- the body: five canes side by side, with air between them
def ends(t):
    """The canes of the body are sawn off: a pale ring round a dark hollow."""
    e = smoothstep(np.abs(t.n[:, 1]), .80, .95) * smoothstep(np.abs(t.wy - .16), .55, .62)
    rr = np.hypot(t.x, t.y)
    R = np.where(t.wy > 0, rr[t.wy > 0].max(), rr[t.wy <= 0].max())
    t.paint(t.ramp(rr / R, [(0, '#3a3320'), (.50, '#6a5a30'), (.58, '#f3ecc4'), (.9, '#fff9e0')]), e)


def throat(t):
    ends(t)
    sign(t, np.arctan2(t.wx, -(t.wz - 1.62) * 1.), t.wy + .52, .40, (t.wy < .1) * (t.wz > 1.4) * 1., wide=.62)


put([(0, .88, 1.60), (0, .50, 1.64), (0, .02, 1.60), (0, -.50, 1.70)], [.095, .135, .130, .150], (.18, .46, .74), ['hips', 'chest'], cap='flat', sides=20, extra=throat)
for q, n in LEG:
    put([(q * .15, .84, 1.44), (q * .25, .48, 1.44), (q * .24, .0, 1.42), (q * .23, -.56, 1.50)], [.105, .145, .130, .165], (.24, .52, .80), ['hips', 'chest'], cap='flat', sides=16, extra=ends)
    put([(q * .09, .72, 1.24), (q * .13, .42, 1.18), (q * .13, .0, 1.16), (q * .10, -.52, 1.26)], [.060, .085, .085, .090], (.30, .62), ['hips', 'chest'], cap='flat', sides=14, extra=ends)
    put([(q * .22, .64, 1.52), (q * .27, .58, 1.20), (q * .26, .48, .86)], [.200, .200, .098], (.50,), 'leg1.' + n, cap='round', sides=16)
    put([(q * .26, .47, .88), (q * .26, .64, .56), (q * .26, .72, .16)], [.100, .078, .068], (.12, .58), 'leg2.' + n, cap='round', sides=14)
    put([(q * .23, -.42, 1.58), (q * .28, -.36, 1.20), (q * .27, -.30, .82)], [.215, .185, .100], (.52,), 'leg1.f' + n, cap='round', sides=16)
    put([(q * .27, -.30, .84), (q * .27, -.32, .52), (q * .27, -.36, .16)], [.100, .080, .068], (.12, .58), 'leg2.f' + n, cap='round', sides=14)
    for y, k in ((.72, ''), (-.36, 'f')):                                   # hooves: the foot of a cane, cut on the slant
        g, nn = culm([(q * .265, y - .04, .0), (q * .265, y - .01, .10), (q * .265, y, .22)], [.122, .108, .074], (.80,), sides=16)
        g.warp(lambda v, y=y: np.stack([v[:, 0], v[:, 1] - .10 * smoothstep(-v[:, 2], -.12, 0) * (v[:, 1] < y), np.maximum(v[:, 2], 0)], 1))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(culmart(nn, pal=GOLD, extra=lambda t: t.paint(t.ramp(t.wz, [(0, H0), (.09, H1), (.15, H2)]), smoothstep(-t.wz, -.15, -.10)))), 'foot.' + k + n)

# ---- neck and head
put([(0, -.38, 1.56), (0, -.54, 1.80), (0, -.64, 2.02), (0, -.70, 2.20)], [.150, .125, .110, .115], (.20, .50, .80), ['chest', 'neck'], sides=20, cap='round')
fr = D.Frame(A_(0, -.90, 2.20), .88, -20)
m.bones['head'] = (A_(0, -.66, 2.16), fr(0, .4, .1), 'neck')
m.bone('jaw', fr(0, -.16, -.08), fr(0, .6, -.14), 'head')
SK = [(-.46, .13, (.11, .11), (.17, .00), (.13, -.12), (.08, -.16), -.17), (-.20, .235, (.15, .21), (.245, .05), (.21, -.13), (.13, -.16), -.14), (.04, .245, (.15, .23), (.250, .08), (.215, -.10), (.15, -.12), -.09),
      (.26, .185, (.115, .175), (.185, .07), (.180, -.075), (.12, -.08), -.05), (.50, .150, (.095, .140), (.150, .05), (.150, -.065), (.10, -.07), -.04), (.74, .140, (.095, .130), (.145, .03), (.140, -.08), (.095, -.08), -.05),
      (.90, .125, (.090, .115), (.135, .02), (.125, -.10), (.08, -.105), -.085), (.93, .10, (.07, .09), (.11, .01), (.10, -.09), (.06, -.095), -.08)]
JW = [(-.30, -.05, (.11, -.06), (.150, -.12), (.115, -.20), (.06, -.225), -.23), (-.02, -.09, (.14, -.09), (.185, -.13), (.14, -.22), (.07, -.245), -.25), (.26, -.075, (.11, -.07), (.150, -.105), (.115, -.175), (.06, -.195), -.20),
      (.55, -.065, (.09, -.06), (.130, -.09), (.10, -.155), (.055, -.17), -.175), (.80, -.075, (.08, -.07), (.115, -.095), (.085, -.150), (.05, -.16), -.165), (.87, -.085, (.04, -.085), (.06, -.10), (.04, -.13), (.02, -.135), -.138)]


def helm(t, x, f, z):
    """A mask of husk, violet at its root, with two nodes across the bridge like a cane."""
    ax, up = np.abs(x), smoothstep(t.n @ fr.z + .25 * (t.n @ fr.f), -.25, .10)
    w = np.interp(f, [-.14, .05, .30, .60, .84, .95], [.0, .155, .125, .125, .14, .13])
    e = np.minimum(w - ax, (z + .03) * .9)
    on = up * (f > -.13)
    t.shade(.85, t.soft(e + .020, .006) * on, VOID)
    mk = t.soft(e, .005) * on
    t.paint(t.ramp(f, [(-.12, H0), (.06, H1), (.40, H2), (.92, H3)]), mk).raise_(.012, mk).paint(TRIM0, t.band(e, .014, .009, .003) * on)
    fr_ = np.abs(((x / .022) % 1) - .5)
    t.shade(.22, smoothstep(fr_, .35, .5) * mk * smoothstep(-e, -.03, -.02), H0)
    for q in (.36, .62):
        t.shade(.7, t.band(f, q, .014, .003) * mk, H0).raise_(.010, t.band(f, q + .018, .03, .01) * mk)
    d = np.hypot((ax - .058) / .026, (f - .90) / .040)
    t.paint(VOID, smoothstep(-d, -1.1, -.8))


helmhead(m, fr, SK, JW, over=helm, eye=(.215, .105, .115), eyel=.180, eyeh=.068, fall=22, tris=4000)
HP = lambda *p: fr(*p)
HUSK = lambda b: bladeart(b, (H0, H1, H2, H3), TRIM)
for q in (1, -1):
    m.add(blade([HP(q * .055, .34, .165), HP(q * .165, .20, .205), HP(q * .270, .04, .245), HP(q * .37, -.18, .26), HP(q * .50, -.44, .20)], .055 * fr.k, .042 * fr.k, up=tuple(fr.dir(q * .55, .25, 1)), art=HUSK, prof=(.45, .85, 1.0, .85, 0)), 'head')
    m.add(blade([HP(q * .15, .34, -.10), HP(q * .235, .10, -.125), HP(q * .32, -.14, -.16), HP(q * .44, -.46, -.24)], .080 * fr.k, .032 * fr.k, up=tuple(fr.dir(q, .15, .1))), 'head')
gem(m, HP(0, .08, .275), fr.dir(0, .55, 1), .062, 'head', up=tuple(fr.dir(0, -1, .3)))
# the light in the cage of canes
HB = A_(0, .10, 1.42)
m.bone('heart', HB, HB + UP * .2, 'chest')
hb = tube([HB - A_(0, .34, 0), HB - A_(0, .18, 0), HB, HB + A_(0, .18, 0), HB + A_(0, .34, 0)], [.02, .12, .150, .12, .02], 16, 4)
hb.col[:, :3] = mix('#fff2b8', '#ff9e1c', smoothstep(np.abs(hb.v[:, 1] - HB[1]), .02, .30))
m.add(hb.use('glow:#ffae2a'), 'heart')

# ---- the antlers: canes that branch at their nodes, every end cut on the slant
def tip(g, d, L):
    """Presses the end of a cane onto a slanting plane."""
    e = g.v @ unit(d)
    top = e.max()
    s = unit(np.cross(d, (0, 1, .2)))
    k = e > top - .03
    g.v[k] += np.outer((g.v[k] - g.v[k].mean(0)) @ s * 2.4, unit(d))
    return g


for q, n in LEG:
    beam = [A_(q * .08, -.62, 2.30), A_(q * .42, -.40, 2.56), A_(q * .84, .04, 2.70), A_(q * 1.08, .66, 2.76)]       # swept back and flat, so that they spread for whoever looks from above
    tines = [([A_(q * .16, -.58, 2.38), A_(q * .27, -.95, 2.52), A_(q * .24, -1.24, 2.78)], .050), ([A_(q * .56, -.27, 2.61), A_(q * .94, -.42, 2.78), A_(q * 1.26, -.42, 3.02)], .054), ([A_(q * .84, .04, 2.70), A_(q * 1.24, .06, 2.80), A_(q * 1.54, .22, 3.02)], .050)]
    for P, r, nds in [(beam, [.082, .080, .070, .050], (.16, .42, .70))] + [(P, [r, r * .92, r * .75], (.12, .55)) for P, r in tines]:
        g, nn = culm(P, r, nds, sides=12)
        d = unit(P[-1] - P[-2])
        tip(g, d, 1)
        L_ = Lay(P, (0, 1, 0)).L

        def ant(t, nn=nn, L_=L_):
            culmart(nn, pal=GOLD)(t)
            t.paint(t.ramp(t.z / L_, [(.66, H1), (.80, H3), (1.0, '#fff9e0')]), smoothstep(t.z / L_, .68, .78))
        m.add(g.paint('#ffffff').use('bone').surface('smooth').brush(ant), 'head')


# ---- the leaf over the back, the husks
# one great leaf over the whole back: a calm surface, its midrib along the spine
OL = heart(1.78, 1.52, .16)
BP = [A_(0, -.44, 1.90), A_(0, -.05, 1.83), A_(0, .55, 1.86), A_(0, 1.02, 1.72), A_(0, 1.30, 1.44)]


def blanket(t):
    """Few veins, a wide quiet gradient, a pale rim."""
    x, z, ax = t.x, t.z, np.abs(t.x)
    up = t.soft(t.y, .05)
    t.paint(t.ramp(z / 1.78 + .20 * ax, [(-.1, K0), (.25, K1), (.70, K2), (1.1, K3)]))
    sp = .30
    d = np.abs(((z - .62 * ax - .25 * ax * ax + .10) / sp) % 1 - .5)
    d = (.5 - d) * sp / 1.18
    v = np.maximum(t.soft(.016 * np.clip(1.1 - ax / .8, .2, 1) - d, .003), t.soft(.030 * np.clip(1.15 - z / 1.78, .25, 1) - ax, .003))
    t.shade(.22, np.exp(-(d / .045) ** 2) * up, G0).paint(PALE2, v * .9).raise_(.007, v)
    e = OL(np.arctan2(x, z)) - np.hypot(x, z)
    t.shade(.6, t.soft(.045 - e, .006), K0).paint(TRIM, t.soft(.022 - e, .003)).raise_(.008, t.soft(.022 - e, .008)).paint(PALE2, (1 - up) * .5)
    t.light(.14, np.exp(-((ax - .34) / .12) ** 2) * up)


m.add(disc(OL, BP, UP, 6, 56, .026, cup=-1.75).use('cloth').brush(blanket), bones=['hips', 'chest'], power=5)
HC4 = (H0, H1, H2, H3)
for q, n in LEG:                                                            # husks as plate: shoulder, forearm, hip, shin
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(armour([s_(.10, -.50, 1.88), s_(.34, -.46, 1.84), s_(.50, -.32, 1.56), s_(.56, -.04, 1.20)], s_(.75, -.1, .65), .60, cup=-1.8, thick=.035, cols=HC4), 'leg1.f' + n)
    m.add(armour([s_(.28, -.46, .62), s_(.35, -.38, .82), s_(.36, -.26, 1.02), s_(.34, -.08, 1.24)], s_(1, -.6, 0), .24, cup=-4, thick=.026, cols=HC4), 'leg2.f' + n)
    m.add(armour([s_(.10, .62, 1.78), s_(.30, .72, 1.70), s_(.42, .86, 1.42), s_(.42, 1.06, 1.08)], s_(.75, .1, .65), .52, cup=-2, thick=.03, cols=HC4), 'leg1.' + n)
m.add(armour([(0, -.70, 1.92), (0, -.78, 1.72), (0, -.74, 1.46), (0, -.58, 1.22)], (0, -1, .1), .50, cup=-2.2, thick=.035, cols=HC4), 'chest')
gem(m, (0, -.805, 1.68), (0, -1, .1), .080, 'chest')

# ---- the tail


def fan(p, z, y, specs, W, bone, prefix, bend=.30, lag=0):
    """Narrow leaves from one point; z the way of the middle one, y its upper side."""
    z, y = unit(z), unit(y)
    x = np.cross(y, z)
    for i, (a, L) in enumerate(specs):
        d = z * cos(math.radians(a)) + x * sin(math.radians(a))
        g_ = -UP * bend * L * .5
        P = [p, p + d * L * .33 + y * .03, p + d * L * .70 + g_ * .45, p + d * L + g_ * 1.3]
        c = m.chain(f'{prefix}{i}_', [P[0], (np.array(P[1]) + P[2]) / 2, P[3]], bone)
        A.follow(c, .35, 2.5, 3.5, 'y', phase=i * .9 + lag)
        m.add(strip(P, y, W * L, 'blade', cup=1.2, thick=.012, n=11, k=7).brush(BL(L, W * L)), bones=c, power=3)


fan(A_(0, .92, 1.62), (0, 1, .45), (0, -.45, 1), ((-64, .90), (-22, 1.15), (22, 1.15), (64, .90)), .24, 'hips', 'tal', .60, 1)

# ---- effects: leaves in the wind, the ring of the blow, shoots out of the ground
HITP = A_(0, -3.1, 1.5)
LEAVES = petals_fx(m, 'lf', HITP, 10, .32, .085, BL(.32, .085), 'blade')
fxbone(m, 'fx_hit', HITP); m.add(fxring(.9, .14, '#f6ffd0', '#9fd85a', .8).rot(90, 0, 0).move(*HITP), 'fx_hit')
RING = []
for i in range(8):
    a = 2 * pi * (i + .5) / 8
    p = A_(sin(a) * 1.0, -cos(a) * 1.35 + .1, 0)
    b = fxbone(m, f'fx_shoot{i}', p)
    h = 1.05 + .25 * (i % 3)
    g, nn = culm([p, p + UP * h * .5, p + UP * h], [.085, .070, .014], (.22, .45, .68), sides=10, cap='round')
    m.add(g.paint('#ffffff').use('bone').brush(culmart(nn, pal=GOLD, extra=lambda t, h=h: t.paint(t.ramp(t.z / h, [(.5, H1), (1, H0)]), smoothstep(t.z / h, .5, .62)))), b)
    RING.append(b)

# ---- moves
KN = {'knee.L': (.2, -1, 0), 'knee.R': (-.2, -1, 0), 'knee.fL': (.2, 1, 0), 'knee.fR': (-.2, 1, 0)}
A.ready = {'@hips': (0, 0, -.03), 'hips': (-5, 0, 5), 'chest': (-3, 0, -7), 'neck': (6, 0, -10), 'head': (8, 0, -10), 'jaw': (0, 0, 0), 'foot.L': (.27, .84, .20), 'foot.R': (-.27, .60, .20), 'foot.fL': (.28, -.84, .66), 'foot.fR': (-.30, -.34, .20), '*heart': (1, 1, 1)} | KN
A.play('idle', 104, {26: {'neck': (4, 0, -6), 'head': (9, 0, -4), '*heart': (1.1, 1.1, 1.1)}, 52: {'@hips': (0, 0, -.05), 'chest': (0, 0, -4), 'neck': (3, 0, 2), 'head': (6, 2, 6)}, 78: {'neck': (5, 0, -4), 'head': (9, 0, -4), '*heart': (1.1, 1.1, 1.1)}}, loop=True, blink=(34, 82), step=4)
HIT = 27
low = {'@hips': (0, .26, -.18), 'hips': (6, 0, 0), 'chest': (8, 0, 0), 'neck': (38, 0, 0), 'head': (34, 0, 0), 'foot.L': (.28, .84, .20), 'foot.R': (-.28, .66, .20), 'foot.fR': (-.28, -.44, .62)}
run = {'@hips': (0, -.62, .22), 'hips': (-6, 0, 0), 'chest': (0, 0, 0), 'neck': (42, 0, 0), 'head': (36, 0, 0), 'foot.L': (.27, .62, .52), 'foot.R': (-.27, .46, .44), 'foot.fL': (.27, -1.42, .74), 'foot.fR': (-.27, -1.24, .60)}
ram = {'@hips': (0, -1.22, -.08), 'hips': (6, 0, 0), 'chest': (10, 0, 0), 'neck': (46, 0, 0), 'head': (30, 0, 0), 'foot.L': (.30, -.10, .20), 'foot.R': (-.30, -.38, .20), 'foot.fL': (.30, -1.84, .20), 'foot.fR': (-.30, -1.62, .20)}
toss = ram | {'@hips': (0, -1.24, .06), 'hips': (-6, 0, 0), 'chest': (-10, 0, 0), 'neck': (-16, 0, 0), 'head': (-10, 0, 0)}
K = {}
show(K, 'fx_hit', (HIT, .2), (HIT + 6, 1.0), (HIT + 13, 1.3), (HIT + 17, .02))
fly(K, LEAVES, HIT, HIT + 28, far=1.4, fall=.7, size=1.1)
A.play('attack', 72, {10: low, 15: low, 21: run, HIT: ram, 34: toss, 42: toss, 55: {'@hips': (0, -.55, .04), 'foot.L': (.27, .40, .44), 'foot.R': (-.27, .10, .20), 'foot.fL': (.26, -1.10, .44), 'foot.fR': (-.28, -1.00, .20)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.20), 'hips': (4, 0, 0), 'chest': (6, 0, 0), 'neck': (40, 0, 0), 'head': (30, 0, 0), 'foot.L': (.32, .80, .20), 'foot.R': (-.32, .76, .20), 'foot.fL': (.32, -.46, .20), 'foot.fR': (-.32, -.42, .20)}
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (5 + q, .05), (13 + q, 1.15), (17 + q, 1.05), (46 + q, 1.05), (54 + q, .02, (0, 0, -.1)))
A.play('defend', 64, {12: g_, 20: g_ | {'@hips': (0, .22, -.22)}, 44: g_}, guard=(12, 45), fxkeys=K)
K = {}
for i, b in enumerate(RING):
    q = (i * 3) % 8 // 2
    show(K, b, (q, .05), (11 + q, 1.2), (30 + q, 1.1), (42 + q, .02, (0, 0, -.1)))
fly(K, LEAVES, 32, 62, at=A_(0, -.3, 2.4) - HITP, far=1.1, fall=1.1)
bud = {'*root': .46, 'root': (0, 0, -60), '@hips': (0, 0, -.62), 'hips': (0, 0, 0), 'chest': (10, 0, 0), 'neck': (52, 0, 0), 'head': (30, 0, 0), 'foot.L': (.28, .62, .20), 'foot.R': (-.28, .62, .20), 'foot.fL': (.26, -.46, .20), 'foot.fR': (-.26, -.46, .20)}
A.play('summon', 68, {0: bud, 8: bud | {'*root': .52}, 26: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.44)}, 40: {'*root': 1., '@hips': (0, .10, .06), 'hips': (-12, 0, 0), 'chest': (-14, 0, 0), 'neck': (-14, 0, 0), 'head': (4, 0, 0), 'foot.fL': (.27, -.86, .86), 'foot.fR': (-.27, -.74, .66)}, 47: {'*root': 1., '@hips': (0, .06, .03), 'hips': (-8, 0, 0), 'chest': (-10, 0, 0), 'neck': (-14, 0, 0), 'head': (0, 0, 0), 'foot.fL': (.27, -.80, .60), 'foot.fR': (-.27, -.60, .44)}, 56: {'*root': 1.}, 68: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=38, pitch=-7, zoom=1.2, fov=40), ao_tint='#0c2a24', ao=.5)
