"""Soufflara, the Flame Patissiere: the grand master of the kitchen. A sealed mask with ember eyes under a crown that rises like a souffle out of
its own oven light, a long double-breasted armoured coat, fluted baking moulds as shoulders, ribbons of caramel glass that spread from her back,
and a whisk as tall as she is with fire caged in its wires.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *

m = Human('soufflara', 'Soufflara, the Flame Patissiere', H=2.95, build='f', skin='#ffe3d2', deck='Candy', role='ace', attribute='FIRE', type='Spellcaster',
          level=7, atk=2800, defense=2300, accent='#ffa83c', range='ranged',
          lore='Kings have knelt at her table and generals have wept at it. She has never raised her voice, only the heat.')
U = m.U
P0, P1, P2, P3 = '#c04c86', '#ff88ba', '#ffb4d5', '#ffdcea'            # the coat, dark to light
K0, K1, K2 = '#2a0c18', '#5a1d36', '#a34a6c'                            # dark chocolate lacquer
IV, IV2 = '#fff6ea', '#eccfc0'
C0, C1, C2, C3 = '#a8440a', '#f08a18', '#ffc04a', '#fff0b8'            # caramel, dark to light
INK, FIRE, HOT = '#241018', '#ffa02c', '#ffe9a8'
glz = lambda c0=P0, c1=P1, c2=P2: [(0, c0), (.5, c1), (1, c2)]
ang = lambda c: np.arctan2(c.x, -c.y)


# ---------------------------------------------------------------- pieces
def fluted(prof, lobes, amp, n=None, turn=0.0, cols=None, sharp=180, lean=(0, 0)):
    """Rings round +Z: prof = [(radius, height, depth of the flutes 0..1)]. turn: how far the flutes wind, in radians over the height."""
    n = n or lobes * 6
    a = np.arange(n) * 2 * pi / n
    z0, z1 = prof[0][1], prof[-1][1]
    R, W = [], []
    for r, z, d in prof:
        q = (z - z0) / (z1 - z0 + 1e-9)
        w = np.abs(cos(lobes * a / 2)) ** .75
        rr = r * (1 - amp * d + amp * d * 1.6 * w)
        b = a + turn * q
        R.append(np.stack([rr * cos(b) + lean[0] * q * q, rr * sin(b) + lean[1] * q * q, np.full(n, z)], 1)); W.append(w * d + (1 - d) * .6)
    g = rings(R, True, sharp)
    k = np.concatenate([*W, [.6, .6]])
    t = np.concatenate([np.repeat([(z - z0) / (z1 - z0 + 1e-9) for _, z, _ in prof], n), [0, 1]])
    if cols:
        g.col[:, :3] = ramp(cols, np.clip(.18 + .5 * k + .32 * t, 0, 1))
    g.k, g.t = k, t
    return g


def flame(h, r, turns=.8, lobes=4, bend=.08, cols=((0, FIRE), (.55, C2), (1, '#fffbe6')), n=14, per=4):
    """A tongue of fire along +Z: a drop with ridges that wind up into a bent tip."""
    t = np.linspace(0, 1, n)
    k = lobes * per
    a = np.arange(k) * 2 * pi / k
    rad = r * np.maximum(sin(pi * np.minimum(t * .96 + .04, 1) ** .62) ** .9, .02)
    R = []
    for q, x in zip(t, rad):
        w = .5 + .5 * cos(lobes * a)
        b = a + 2 * pi * turns * q
        rr = x * (.92 + .12 * w)
        R.append(np.stack([rr * cos(b) + bend * h * sin(q * 4.2) * q, rr * sin(b), np.full(k, q * h)], 1))
    g = rings(R, True)
    g.col[:, :3] = ramp(cols, 1 - np.concatenate([np.repeat(t, k), [0, 1]]))
    return g


# ---------------------------------------------------------------- the woman
m.hands(left=28, right=232, spread=.4)
_g, _a, _p = m.grip[-1]
m.grip[-1] = (_g + np.cross(_a, _p) * .155 * U - _p * .205 * U, _a, _p)       # the shaft lies where the closed fingers really meet
m.suit(INK)
m.HAIRC = (C0, C1, C2)
F = m.helm((P0, P1, P2), eye='#ffb648', slant=.52, brow_=(IV2, IV), crest=False, gem=None, keel=.060, muzzle=.045, jaw=.26, wide=.96)
at = lambda x, y, z: m.HC + A(x, y, z) * U
# the crown: a fluted gold-rimmed dish, a ring of oven light, and the souffle that has risen out of it
hat = lambda g: g.scale(U).rot(-9, 0, 0).move(*at(0, .07, .16))
dish = fluted([(.40, .0, .0), (.455, .02, .3), (.470, .10, 1), (.490, .30, 1), (.515, .52, 1), (.530, .60, .4), (.535, .64, 0), (.50, .66, 0), (.44, .60, 0)], 22, .055, 132, 0, [(0, K0), (.55, K1), (1, K2)])
m.add(hat(dish).use('bone'), 'head')
for r_, z, th in ((.462, .015, .026), (.540, .635, .028), (.505, .105, .010), (.545, .535, .010)):
    m.add(hat(ring(r_, th, 40, 6)).paint(GOLD).use('metal'), 'head')
m.add(hat(lathe([(0, .60), (.475, .60), (.485, .70), (.44, .78), (0, .80)], 48, 2, 180)).paint(FIRE).use('glow:' + FIRE), 'head')
puff = fluted([(.36, .70, .2), (.47, .725, .8), (.585, .80, 1), (.665, .92, 1), (.690, 1.06, 1), (.660, 1.22, 1), (.585, 1.38, 1), (.470, 1.52, .9), (.32, 1.62, .7), (.15, 1.68, .4), (.04, 1.69, 0)], 9, .075, 108, .55,
              [(0, P0), (.35, P1), (.75, P2), (1, P3)], lean=(.02, .10))
m.add(hat(puff).use('bone'), 'head')
PR = spline(np.array([(.50, .735), (.60, .80), (.672, .92), (.695, 1.06), (.665, 1.22), (.590, 1.38), (.474, 1.52), (.325, 1.62), (.17, 1.675)]), 2)
for i in range(9):                                                       # the fire inside shows in every fold
    q = (PR[:, 1] - .70) / .99
    b = (i + .5) * 2 * pi / 9 + .55 * q
    rr = PR[:, 0] * .935
    P = np.stack([rr * cos(b) + .02 * q * q, rr * sin(b) + .10 * q * q, PR[:, 1]], 1)
    m.add(hat(tube(P, .030 * sin(pi * np.linspace(.12, .97, len(P))) ** .6, 6, 1, sharp=180)).paint(FIRE).use('glow:' + FIRE), 'head')
m.add(hat(lathe([(0, 1.66), (.10, 1.66), (.125, 1.70), (.085, 1.76), (.045, 1.80), (.075, 1.86), (.06, 1.93), (0, 1.96)], 24, 2, 180).move(.02, .10, 0)).paint(GOLD).use('metal'), 'head')
m.add(hat(ring(.135, .030, 32, 8).move(.02, .10, 1.675)).paint(GOLD).use('metal'), 'head')
o = at(0, -.425, .42)
d = unit(A(0, -1, .10))
for i, (an_, L, w) in enumerate(((-52, .34, .15), (52, .34, .15), (-27, .46, .17), (27, .46, .17), (0, .62, .20))):      # a badge of flames on the dish
    q = math.radians(an_)
    dd = UP * cos(q) + A(1, 0, 0) * sin(q)
    m.add(tone(petal(o - UP * .06 * U + d * .010 * (i + 1) * U, dd, d, L * U, w * U, -14, bud(12, .85, .5, .35), .022 * U, -.22, 12, 14 * np.sign(an_), .012), [(0, C0), (.5, C1), (1, C2)], C0, GOLD, .13, C3, .06).use('gem'), 'head')
m.jewel((o + d * .085 * U - UP * .07 * U, d, None), .070, '#ff5a2a', GOLD, 0, bone='head')
for q_ in (1, -1):                                                       # flame plates swept back from the temples, a stone on each
    for k, (up1, L, wd) in enumerate(((.70, .84, .24), (.22, .74, .22), (-.25, .56, .19))):
        o = at(q_ * .40, .02 + .05 * k, .04 - .11 * k)
        m.add(tone(petal(o, unit(A(q_ * .30, 1, up1)), unit(A(q_, .10, .15)), L * U, wd * U, -18, bud(13, .85, .55, .40), .026 * U, -.22, 14, 26, .014), [(0, P0), (.5, P1), (1, P2)], P0, GOLD, .12, P3, .05).use('bone'), 'head')
    m.jewel((at(q_ * .455, -.04, -.02), unit(A(q_, -.25, .1)), None), .090, FIRE, rays=0, bone='head')
# a high collar that stands open round the jaw, over a gorget
m.gorget((K0, K2), 2, high=140.4, point=3.0)
a = np.linspace(-2.45, 2.45, 64) + pi                                    # open in front
rows = []
for q, o_ in ((0, 0), (0, .03), (.25, .03), (.5, .03), (.75, .03), (.97, .035), (1, .015), (.97, -.005), (.75, 0), (.5, 0), (.25, 0), (0, 0)):
    r = (.40 + .30 * q ** 1.4) + o_
    hgt = (.10 + .72 * q) * (.55 + .45 * smoothstep(np.abs(np.abs(a - pi)), 2.5, 1.2))
    rows.append(np.stack([r * 1.10 * sin(a) * U, m.P['neck'][1] + .03 * U - r * cos(a) * U, m.P['neck'][2] - .16 * U + hgt * U], 1))
g = loft(rows)
v = np.array(rows)
if (g.normals() * (g.v - m.P['neck']) * [1, 1, 0])[64 * 2:64 * 4].sum() < 0:
    g.f = [x[::-1] for x in g.f]
g.sharp = 180
g.col[:, :3] = ramp([(0, P0), (1, P1)], np.repeat([0, 0, .3, .6, .8, 1, 1, .2, .1, 0, 0, 0], 64))
g.tint(K1, np.repeat([0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1], 64) * 1.0)
m.add(g.use('bone'), 'chest')
E_ = np.vstack([v[1:6, 0], v[6], v[1:6, -1][::-1]])
m.add(cord(E_, (E_ - m.P['neck']) * [1, 1, .1], .020 * U, 1, False, None, GOLD, 8), 'chest')

# ---- the coat: pink over dark plate, double-breasted, two rows of gold buttons
bust = lambda c: 132.0 - c.z - .16 * np.maximum(c.ax - 8, 0) ** 1.3
m.shell(lambda c: lo(c.z - 88, bust(c), c.trunk + 1), .020, lambda c: ramp(glz(), (c.z - 90) / 42), GOLD, mat='cloth', relax=6)
front = lambda c: lo(6.6 + .16 * np.maximum(c.z - 104, 0) - c.ax, bust(c) - 1.0, c.z - 98.5, -c.y + 1)
m.shell(front, .050, lambda c: ramp([(0, P1), (1, P3)], (c.z - 98) / 34), GOLD, mat='bone', double=True, relax=12)
m.shell(lambda c: lo(c.z - 97.0 - .20 * np.maximum(9 - c.ax, 0) * (c.y < 0) * 0 + 1.2 * cos(ang(c) * 2), 108.5 - c.z + 1.8 * cos(ang(c) * 2), c.trunk + 2), .066, lambda c: ramp([(0, K0), (.5, K1), (1, K2)], .5 - c.y / 24), GOLD, mat='bone', double=True, relax=10)
for z in (126.5, 120.5, 114.5):
    for x in (4.6 + .10 * (z - 104) * .8, -4.6 - .10 * (z - 104) * .8):
        p_, n_, w_ = m.spot(x, z)
        m.stick(lathe([(0, -.03 * U), (.050 * U, -.03 * U), (.060 * U, 0), (.045 * U, .022 * U), (.020 * U, .014 * U), (0, .012 * U)], 14, 2, 180).paint(GOLD).use('metal'), (p_ + n_ * .062 * U, n_, w_))
m.scroll(4.0, 103.0, 1.7, 160, 1.2, 1, mirror=True, off=.105, r=.0085)
m.scroll(10.6, 118.0, 1.9, -70, 1.2, 1, mirror=True, off=.045, r=.008)
p_, n_, w_ = m.spot(0, 103.2)
m.jewel((p_ + n_ * .095 * U, n_, w_), .085, '#ff7a24', GOLD, 10, 1.2)
# sleeves with deep turned-back cuffs
m.shell(lambda c: lo((c.up - .24) * 29, (.90 - c.up) * 29, c.arm + 1.5), .036, lambda c: ramp(glz(), 1 - c.up), GOLD, mat='cloth')
m.shell(lambda c: lo((c.fo - .10) * 24, (.80 - c.fo) * 24, c.arm), .030, lambda c: ramp(glz(), 1 - c.fo), None, mat='cloth', lift=lambda c: .05 * smoothstep(c.fo, .2, .9))
m.shell(lambda c: lo((c.fo - .50 - .10 * cos(np.arctan2(c.x * c.q - 45, -c.y))) * 24, (1.02 - c.fo) * 24, c.arm), .070, lambda c: ramp([(0, K2), (.5, K1), (1, K0)], c.fo), GOLD, mat='bone', double=True, lift=lambda c: .10 * smoothstep(c.fo, 1.0, .5))
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('fore' + n_, np.array([.76]), np.array([1.2]), np.array([.150 * U]))[0]
    c_ = m.P['elbow'] * [q_, 1, 1] * .24 + m.P['wrist'] * [q_, 1, 1] * .76
    m.jewel((o, unit(o - c_), None), .055, FIRE, GOLD, 0, bone='fore' + n_)
# legs: dark plate and pink greaves
m.shoes(K1, '#160810', shaft=.20)
m.shell(lambda c: lo((c.th - .20) * 40, (.86 - c.th) * 40, c.leg + 3), .028, lambda c: ramp([(0, K2), (1, K0)], c.th), GOLD, mat='bone')
m.shell(lambda c: lo((c.sh - .04) * 37 + 6 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.93 - c.sh) * 37, c.leg), .044, lambda c: ramp(glz(), 1 - c.sh), GOLD, mat='bone')
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    o = m.limb('shin' + n_, np.array([.10]), np.array([0.]), np.array([.060 * U]))[0]
    for k, (aa, L) in enumerate(((-.50, .40), (.50, .40), (0, .56))):
        dd = UP * cos(aa) + A(1, 0, 0) * sin(aa)
        m.add(tone(petal(o - UP * .06 * U - FRONT * (.012 * (k < 2)), dd, FRONT, L * U, .24 * U, -10, bud(12, .9, .5, .42), .022 * U, -.24, 12, 26, .010), [(0, C0), (.6, C1), (1, C2)], C0, GOLD, .13, C3, .05).use('gem'), 'shin' + n_)
    m.jewel((o + FRONT * .045 * U, unit(FRONT + UP * .1), None), .050, '#ff5a2a', bone='shin' + n_)

# ---- shoulders: fluted baking moulds, enamelled pink, a fire in the middle of each
for q_ in (1, -1):
    n_ = '.L' if q_ > 0 else '.R'
    m.pauldron(q_, .47, (K0, K2), 1)
    c = m.P['shoulder'] * [q_, 1, 1] + A(q_ * .13, 0, -.10) * U
    e = unit(A(q_ * .74, -.08, .68))
    g = fluted([(.50, .06, 0), (.555, .07, .6), (.560, .13, 1), (.535, .24, 1), (.470, .37, 1), (.375, .46, 1), (.27, .49, .7), (.19, .455, .4), (.165, .36, 0), (.16, .28, 0)], 11, .115, 88, .40, [(0, P0), (.5, P1), (1, P3)]).scale(.92 * U)
    m.add(g.aim(c, e, FRONT).use('gem'), 'upper' + n_)
    for r_, z, th in ((.560, .062, .024), (.182, .455, .020)):
        m.add(ring(r_ * .92 * U, th * U, 48 if r_ > .3 else 28, 8).move(0, 0, z * .92 * U).aim(c, e, FRONT).paint(GOLD).use('metal'), 'upper' + n_)
    m.add(flame(.34 * U, .125 * U, .7, 4, .05).move(0, 0, .30 * U).aim(c, e, FRONT).use('glow:' + C2), 'upper' + n_)

# ---- the long split coat, a dark apron with the sign of the flame, tassets
m.skirt(101.0, 4.55, 1.28, gap=1.25, pleats=9, col=(P0, P1), inside=K1, off=.085, deep=.060, nb=12, seg=88,
        hem=lambda a: (.86 + .20 * float(smoothstep(abs(a), .9, 2.4))))
m.panel(0, 100.0, 3.35, .74, (K0, K1), inside=K0, off=.15, tip=.55)
FLM = np.array([(0, -.95), (.50, -.72), (.66, -.22), (.42, .22), (.44, .62), (.12, .36), (.02, .98), (-.26, .42), (-.62, .10), (-.62, -.42), (-.42, -.78), (0, -.95)])
IN_ = np.array([(0, -.62), (.24, -.44), (.20, -.10), (.02, .30), (-.20, -.08), (-.26, -.40), (0, -.62)])


def applique(bones, at, R, r=.012, back=False, off=.014, lines=(FLM, IN_)):
    """Raised gold line work on cloth, with that cloth's own weights."""
    from mathutils.bvhtree import BVHTree
    g = next(x for x in m.parts if x.w[0] == 'map' and bones in x.w[1] and x.mat == 'cloth')
    tr = BVHTree.FromPolygons([tuple(v) for v in g.v], g.f)
    y = 1 if back else -1
    for L in lines:
        P, N, I = [], [], []
        for a, b in spline(L, 4)[:-1]:
            h, n, i, _ = tr.ray_cast(Vector((at[0] + a * R, y * 5, at[1] + b * R)), Vector((0, -y, 0)))
            if h is None:
                break
            n = np.array(n); n = n if n[1] * y > 0 else -n
            P.append(np.array(h) + n * off * U); N.append(n); I.append(int(min(g.f[i], key=lambda k: np.linalg.norm(g.v[k] - np.array(h)))))
        else:
            c_ = cord(np.array(P), np.array(N), r * U, .8, True, None, GOLD, 6)
            I_ = np.repeat(I, 6)
            c_.w = ('map', {b: np.asarray(v)[I_] for b, v in g.w[1].items()}, 0)
            m.add(c_.use('metal'))


zt = m.torso(np.zeros(1), 100.0, np.zeros(1))[0][2]
applique('pn1x0', (0, zt - 2.15 * U), .25 * U, .013)
applique('sk6b', (0, zt - 2.7 * U), .62 * U, .024, True, .032)
for i, aa in enumerate((-.98, .98, -1.62, 1.62, -2.30, 2.30)):
    o = m.torso(np.array([aa]), 101.0, np.array([.13 * U]))[0]
    r_ = A(sin(aa), -cos(aa), 0)
    b = f'sk{int(round((aa % (2 * pi)) / (2 * pi) * 12)) % 12}'
    m.add(tone(petal(o, -UP + r_ * .46, r_, (.78 if i < 2 else .92) * U, .54 * U, 6, bud(13, .30, .75, .55), .030 * U, -.22, 20, 18, .010), [(0, K0), (.5, K1), (1, K2)], K0, GOLD, .10).use('bone'), b)
    if i < 4:
        m.jewel((o - UP * .13 * U + r_ * .075 * U, unit(r_ + UP * .3), None), .042, FIRE, bone=b)
m.belt(100.6, .10, .085, '#4a1626', tilt=0, thick=.034)

# ---------------------------------------------------------------- ribbons of caramel glass, spread from a gold rosette on her back
bk = m.torso(np.array([pi]), 121.0, np.array([.06 * U]))[0]
BKN = unit(A(0, 1, .12))
for i in range(10):
    aa = 2 * pi * i / 10
    d = A(sin(aa), 0, cos(aa))
    m.add(tone(petal(bk + BKN * .04 * U, d, BKN, .42 * U, .21 * U, 10, bud(9, .75, .4, .5), .022 * U, -.25, 8, 14, .012), [(0, C0), (.6, C1), (1, C2)], C0, GOLD, .14, C3, .06).use('gem'), 'chest')
m.jewel((bk + BKN * .07 * U, BKN, None), .120, '#ff7a24', GOLD, 12, bone='chest')


def ribbon(nm, pts, W, cols, bones=4, w=.34, ph=0.0):
    """A band of pulled sugar: it hangs on its own row of bones and swings."""
    P = spline(np.array(pts), 9)
    n = len(P)
    q = np.linspace(0, 1, n)
    out = unit(P[n // 2] - bk)
    N = np.cross(np.gradient(P, axis=0), A(0, 1, 0)); N[np.linalg.norm(N, axis=1) < 1e-6] = UP
    N = N / np.linalg.norm(N, axis=1, keepdims=True)
    N = N * cos(q * 1.5)[:, None] + A(0, 1, 0) * sin(q * 1.5)[:, None]        # it turns slowly from edge-on to flat
    wd = W / 2 * np.clip(.40 + 1.6 * q, 0, 1) * np.where(q > .70, np.sqrt(np.maximum(1 - ((q - .70) / .30) ** 2, 0)), 1)
    g = sweep(P, N, np.maximum(wd, .010 * U), .020 * U, -.10, 10, .02 * U)
    g.col[:, :3] = ramp(cols, g.t)
    g.tint(C3, .85 * smoothstep(np.abs(g.u), .80, .96)); g.tint(cols[0][1], .25 * smoothstep(np.abs(g.u), .45, .05))
    ks = [int(x) for x in np.linspace(0, n - 1, bones + 1)]
    ch = m.chain(nm, [P[k] for k in ks], 'chest')
    f = g.t * bones
    wt = {'chest': 1 - smoothstep(f, 0, .5)}
    for i, b in enumerate(ch):
        a_ = smoothstep(f, 0, .5) if i == 0 else smoothstep(f, i - .5, i + .5)
        e_ = smoothstep(f, i + .5, i + 1.5) if i < bones - 1 else 0
        wt[b] = a_ * (1 - e_)
    g.w = ('map', wt, 0)
    m.add(g.use('gem'))
    m.soft.append(dict(bones=ch, w=w, gain=.9, amp=2.6, phase=ph, axis=(0, 1, 0), most=38, lag=.8))


CAR = [(0, C0), (.35, C1), (.75, C2), (1, P3)]
ROS = [(0, P0), (.4, P1), (1, P3)]
B_ = lambda *p: bk + A(*p) * U
for q_, s_ in ((1, 'L'), (-1, 'R')):
    ribbon('rbA' + s_, [B_(q_ * .10, .05, .12), B_(q_ * .75, .42, .95), B_(q_ * 1.65, .72, 1.10), B_(q_ * 2.35, .95, .35), B_(q_ * 2.55, 1.15, -.75), B_(q_ * 2.95, 1.25, -1.55)], .50 * U, CAR, ph=0)
    ribbon('rbB' + s_, [B_(q_ * .12, .05, .0), B_(q_ * .85, .50, .28), B_(q_ * 1.65, .85, .02), B_(q_ * 2.0, 1.10, -1.0), B_(q_ * 1.95, 1.30, -2.1), B_(q_ * 2.35, 1.45, -2.95)], .46 * U, ROS, ph=1.3)
    ribbon('rbC' + s_, [B_(q_ * .08, .05, -.12), B_(q_ * .55, .55, -.35), B_(q_ * 1.05, .95, -1.05), B_(q_ * 1.05, 1.25, -2.2), B_(q_ * .85, 1.55, -3.2), B_(q_ * 1.15, 1.85, -4.05)], .44 * U, CAR, ph=2.5)

# ---------------------------------------------------------------- the whisk
g_, ax, pn = m.grip[-1]
sd_ = np.cross(ax, pn)
B = lambda x, y, z: g_ + sd_ * x * U + pn * y * U + ax * z * U
ZB, ZT = -2.75, 2.35                                                     # butt and collar, in heads from the grip
WH = 1.78                                                                # height of the wires
m.bone('staff', B(0, 0, .3), B(0, 0, ZT), 'hand.R')
z = np.linspace(ZB, ZT, 26)
k = 12
a = np.arange(k) * 2 * pi / k
rows = [np.array([B(.052 * (1 + .10 * cos(3 * x)) * cos(x + zz * 2.6), .052 * (1 + .10 * cos(3 * x)) * sin(x + zz * 2.6), zz) for x in a]) for zz in z]
g = rings(rows, True)
g.col[:, :3] = ramp([(0, K0), (1, K2)], np.concatenate([np.tile(.5 + .5 * cos(3 * a), len(z)), [.5, .5]]))
m.add(g.use('bone'), 'hand.R')
OF = lambda prof, seg=20: lathe([(r * U, zz * U) for r, zz in prof], seg, 2, 180).aim(g_, ax, pn)
for prof in ([(0, ZB - .20), (.055, ZB - .17), (.10, ZB - .06), (.085, ZB + .05), (.062, ZB + .10), (.085, ZB + .16), (.06, ZB + .22), (0, ZB + .22)],
             [(0, -.42), (.070, -.42), (.085, -.38), (.070, -.34), (0, -.34)], [(0, .36), (.070, .36), (.085, .40), (.070, .44), (0, .44)],
             [(0, ZT - .42), (.06, ZT - .42), (.095, ZT - .36), (.075, ZT - .28), (.085, ZT - .15), (.135, ZT - .02), (.150, ZT + .05), (.12, ZT + .11), (0, ZT + .11)]):
    m.add(OF(prof).paint(GOLD).use('metal'), 'hand.R')
for i in range(5):                                                       # a calyx of flames holds the wires
    aa = 2 * pi * i / 5
    d = sd_ * cos(aa) + pn * sin(aa)
    m.add(tone(petal(B(0, 0, ZT - .02) + d * .09 * U, ax + d * .55, d, .50 * U, .22 * U, -24, bud(12, .85, .45, .45), .020 * U, -.25, 12, 34, .012), [(0, P0), (.5, P1), (1, P3)], P0, GOLD, .13, P3, .06).use('gem'), 'hand.R')
t = np.linspace(0, 1, 27)
for i in range(6):                                                       # six loops of gold wire
    aa = pi * i / 6
    d = sd_ * cos(aa) + pn * sin(aa)
    x = sin(2 * pi * t) * .5 * (1 - .0 * t)
    hh = (1 - cos(2 * pi * t)) / 2
    rr = np.sign(x) * .46 * np.sin(pi * np.clip(hh, 0, 1) ** .80 * .5 + 0) ** .9 * np.where(hh > .62, np.sqrt(np.maximum(1 - ((hh - .62) / .38) ** 2, 0)), 1)
    P = np.array([B(0, 0, ZT + .08 + WH * h_) + d * r_ * U for h_, r_ in zip(hh, rr)])
    m.add(tube(P, .0175 * U, 6, 1, 'none', sharp=180).paint(GOLD).use('metal'), 'hand.R')
fl = flame(1.38 * U, .30 * U, 1.1, 5, .035, n=20)
m.add(fl.aim(B(0, 0, ZT + .14), ax, pn).use('glow:' + FIRE), 'hand.R')
hw = np.linspace(0, 1, 22)
for i in range(3):                                                       # caramel threads wind round the fire
    an_ = 2 * pi * (1.3 * hw + i / 3)
    R_ = .37 * sin(pi * np.clip(hw * .9 + .06, 0, 1)) ** .8
    P = np.array([B(r_ * cos(x), r_ * sin(x), ZT + .25 + 1.15 * h_) for r_, x, h_ in zip(R_, an_, hw)])
    m.add(tube(P, .030 * U * sin(pi * np.clip(hw * .94 + .03, 0, 1)) ** .5, 6, 1, sharp=180).grad(C1, C3, tuple(ax)).use('gem'), 'hand.R')
# a flame rides over her open left hand
gl, al, pl = m.grip[1]
m.bone('spark', gl + pl * .22 * U, gl + pl * .60 * U, 'hand.L')
m.add(flame(.50 * U, .125 * U, .9, 4, .06).aim(gl + pl * .20 * U, pl, al).use('glow:' + FIRE), 'spark')

# ---------------------------------------------------------------- posture
k_ = m.H / 2.5
S_ = lambda *p: A(*p) * k_


def arms(p, along, grip, palm, left=None, lalong=(.3, -1, .15), lpalm=(-.15, .1, 1), pole=(-.8, .5, -.7), lpole=(.9, .4, -.7)):
    m.hold(p, -1, grip, along, palm, pole)
    if left is not None:
        m.hold(p, 1, left, lalong, lpalm, lpole)
    return p


READY = arms(m.stand(1, -6, 1.05, 6, arms=.6), (-.06, -.05, 1), S_(-.70, -.34, 1.18), (.9, -.3, 0), S_(.50, -.58, 1.72))
READY['head'] = tuple(A(*READY['head']) + A(-4, 0, 0))
m.stance(READY)
BR = arms(m.stand(1, -3, 1.05, 12, arms=.6), (-.09, -.08, 1), S_(-.71, -.35, 1.20), (.9, -.3, 0), S_(.51, -.60, 1.76))
BR['hips']['loc'] = (.11 * U, 0, -.018 * U); BR['chest'] = (-1.5, 5, 6); BR['head'] = (-8, -2, 9)

ATT, HIT = 82, 42
UPG = S_(-.36, -.30, 1.98)
lean = lambda a, k=.42: (k * cos(a), k * sin(a), 1)
f1 = lambda deep, wide, turn, ln, y: m.fight(-1, deep, wide, turn, ln, (0, y))
SW = [arms(f1(.18 + .05 * i, .75, 14, -4, .25), lean(-pi / 2 + i * pi / 2 * 1.0), UPG + A(.10 * cos(-pi / 2 + i * pi / 2), .10 * sin(-pi / 2 + i * pi / 2), 0), (.6, -.7, 0),
           S_(.72, -.55 + .06 * i, 1.95), (.5, -.6, .7), (-.3, .3, 1)) for i in range(5)]
WIND = arms(f1(.45, .85, 30, -8, .55), (.05, .62, .80), S_(-.42, .10, 2.02), (.5, 0, -1), S_(.36, -.86, 1.72), (.1, -.6, 1), (0, -1, 0), (-1, .5, .2))
CAST = arms(f1(.80, 1.30, 48, 12, -.70), (.04, -1, .06), S_(-.16, -1.12, 1.62), (.2, 0, -1), S_(.80, .05, 1.70), (.8, .2, .5), (0, -.2, 1), (-.8, .2, -.7))
CAST2 = arms(f1(.76, 1.30, 50, 13, -.78), (.04, -1, .09), S_(-.15, -1.16, 1.65), (.2, 0, -1), S_(.82, .08, 1.72), (.8, .2, .5), (0, -.2, 1), (-.8, .2, -.7))
BACK = arms(f1(.25, .80, 18, 2, -.25), (-.06, -.30, 1), S_(-.62, -.52, 1.32), (.8, -.3, 0), S_(.54, -.62, 1.62))


def on_staff(p, z):
    return np.array(m._D(p, 'hand.R') @ Vector(B(0, 0, z)))


# ---------------------------------------------------------------- effects: caramel, modelled small and enlarged by its bone
KF = {}


def fxb(n, p, d=UP, k=1.0):
    p = np.asarray(p, float)
    KF[n] = (p, k)
    return m.bone(n, p, p + unit(d) * .4, 'root')


def fxa(g, n):
    p, k = KF[n]
    g = g.copy()
    g.v = p + (g.v - p) / k
    m.add(g, n)


def sh(K, n, *keys):
    """show(), with the bone's own enlargement."""
    k = KF[n][1]
    show(K, n, *[(q[0], tuple(np.array(q[1]) * k) if not np.isscalar(q[1]) else q[1] * k, *q[2:]) for q in keys])


def rope(P, r, c0, c1, sides=7, mat='gem'):
    g = tube(P, r, sides, 1, sharp=180)
    q = np.repeat(np.linspace(0, 1, len(P)), sides)
    q = np.concatenate([q, np.linspace(0, 1, len(g.v) - len(q))]) if len(q) <= len(g.v) else q[:len(g.v)]
    g.col[:, :3] = ramp([(0, c0), (1, c1)], q)
    return g.use(mat)


STC = A(-.40, -.35, 3.55)                                                # the storm turns round the head of the whisk
for i in range(4):
    n = fxb(f'fx_storm{i}', STC, UP, 4)
    q = np.linspace(0, 1, 30)
    a_ = 2 * pi * (1.15 * q + i / 4)
    R_ = .30 + 1.15 * q ** 1.2
    P = STC + np.stack([R_ * cos(a_), R_ * sin(a_), -.25 + .95 * q + .10 * sin(6 * q)], 1)
    fxa(rope(P, .088 * sin(pi * np.clip(q * .95 + .03, 0, 1)) ** .7 + .006, C0, (C2, P2)[i % 2], 6), n)
    P = STC + np.stack([(R_ * .92) * cos(a_ + .42), (R_ * .92) * sin(a_ + .42), -.10 + .95 * q], 1)
    fxa(rope(P, .045 * sin(pi * np.clip(q * .95 + .03, 0, 1)) ** .7 + .004, HOT, FIRE, 5, 'glow:' + FIRE), n)
fxb('fx_eye', STC)
m.add(disc_ring(1.50, .24, 64, '#fff0c0', '#ff9a30', .95, 0).move(*(STC + A(0, 0, .35))), 'fx_eye')
O = on_staff(CAST, ZT + WH * .9)
END = A(0, -6.35, 1.45)
AX = unit(END - O); LN = np.linalg.norm(END - O)
ex = unit(np.cross(AX, UP)); ey = np.cross(ex, AX)
for i in range(3):                                                       # the throw: three cords of hot caramel twist into one
    n = fxb(f'fx_cord{i}', O, AX, 4)
    q = np.linspace(0, 1, 46)
    a_ = 2 * pi * (2.3 * q + i / 3)
    R_ = .05 + .30 * sin(pi * q ** .85) ** .8
    P = O + np.outer(q * LN, AX) + np.outer(R_ * cos(a_), ex) + np.outer(R_ * sin(a_), ey)
    fxa(rope(P, .105 * np.minimum(1, .35 + q * 1.4) * np.where(q > .9, np.sqrt(np.maximum(1 - ((q - .9) / .1) ** 2, .02)), 1), (C1, C2, P1)[i], (C3, '#ffffff', P3)[i], 7), n)
n = fxb('fx_core', O, AX, 4)
q = np.linspace(0, 1, 30)
fxa(rope(O + np.outer(q * LN, AX), .10 * sin(pi * np.clip(q * .9 + .08, 0, 1)) ** .6, HOT, FIRE, 9, 'glow:' + HOT), n)
CEN = A(0, -6.55, 0)
n = fxb('fx_crown', CEN, UP, 5)                                          # the splash: a crown with round drops on its points
nt = 11
N_ = nt * 6
u = np.arange(N_) / N_
w = (.5 + .5 * cos(2 * pi * nt * u)) ** 1.5
lg = np.where(np.round(u * nt) % 2 == 0, 1.0, .66)
Po, Pi = [], []
for r_, t_ in ((.66, .0), (.84, .10), (.95, .32), (1.05, .58), (1.17, .82), (1.32, 1.0)):
    hh, rr = (.45 + .85 * w * lg) * t_, r_ + .20 * w * t_ * t_
    Po.append(np.stack([rr * sin(2 * pi * u), -rr * cos(2 * pi * u), hh], 1))
    ri = rr - .085 * (1.25 - t_ * .75)
    Pi.append(np.stack([ri * sin(2 * pi * u), -ri * cos(2 * pi * u), hh + .01], 1))
g = rings(Po + Pi[::-1])
g.col[:, :3] = ramp([(0, C0), (.35, C1), (.8, C2), (1, C3)], np.clip(g.v[:, 2] / 1.1, 0, 1))
g.move(*CEN)
fxa(g.use('gem'), n)
for i in range(nt):
    a_, l = 2 * pi * i / nt, (1.0 if i % 2 == 0 else .66)
    fxa(ball((.105, .105, .12), 8, 6).move(*(CEN + A(1.49 * sin(a_), -1.49 * cos(a_), .45 + .85 * l))).paint(C3).use('gem'), n)
for k_i in range(2):                                                     # flames that stand up out of it, in two beats
    n = fxb(f'fx_fire{k_i}', CEN, UP, 4)
    for i in range(6):
        a_ = 2 * pi * (i + .5 * k_i) / 6
        d = A(sin(a_), -cos(a_), 0)
        rr = (1.02, .46)[k_i]
        fxa(flame((1.45, 2.15)[k_i], (.25, .30)[k_i], .8, 4, .07, n=11, per=3).rot(0, 0, 57 * i).aim(CEN + d * rr, UP + d * (.30, .10)[k_i], d).use('glow:' + FIRE), n)
n = fxb('fx_drops', END, UP, 4)
for i in range(11):
    a_, e_ = i * 2.39996, math.asin(-.25 + 1.2 * (i + .5) / 11)
    d = A(cos(a_) * cos(e_), sin(a_) * cos(e_), sin(e_))
    r_ = (.14, .09, .115)[i % 3]
    fxa(tube([END + d * (1 - r_ * 1.9), END + d * (1 - r_ * .7), END + d], [.004, r_ * .62, r_], 7, 2, sharp=180).grad(C0, C2, tuple(d)).use('gem'), n)
fxb('fx_star', END)
m.add(star(2.3, 6, .12, '#ffffff', '#ffc860').aim(END, (0, .75, .65), UP).move(0, .3, .3), 'fx_star')
fxb('fx_ring', END)
m.add(disc_ring(1.5, .24, 72, '#fff6d8', '#ff9a30', 1, 0).aim(END, (0, 1, .5), UP), 'fx_ring')
fxb('fx_wave', CEN)
m.add(disc_ring(1.0, .16, 72, '#ffffff', '#ffb050', .95, 0).move(*(CEN + A(0, 0, .04))), 'fx_wave')

# the silver dome: polished, a pink enamel band with gold flames, a gold rim and a handle
DR, DH = 1.74, 3.22
DC = A(0, 0, 0)
n = fxb('fx_dome', DC, UP, 6)
q = np.linspace(0, 1, 17)
pf = [(DR * cos(x * pi / 2) ** .72 if x < 1 else 0, .10 + DH * sin(x * pi / 2) ** .80) for x in q]
g = lathe([(DR + .10, .0), (DR + .13, .05), (DR + .09, .10), *pf], 56, 1, 180)
g.v += DC
fxa(g.grad('#aeb9cc', '#f6f9ff').use('metal'), n)
rz = lambda z: float(np.interp(z, [b for _, b in pf], [a for a, _ in pf]))
b_ = [(rz(z) + o_, z) for z, o_ in ((.62, .0), (.63, .030), (.80, .036), (1.00, .036), (1.17, .030), (1.18, .0))]
g = rings([np.stack([r_ * cos(np.linspace(0, 2 * pi, 56, endpoint=False)), r_ * sin(np.linspace(0, 2 * pi, 56, endpoint=False)), np.full(56, z)], 1) for r_, z in b_])
fxa(g.paint(P1).use('gem'), n)
for z, th, o_ in ((.62, .030, .02), (1.18, .030, .02), (.055, .055, .10), (2.45, .026, .01)):
    fxa(ring(rz(max(z, .11)) + o_, th, 56, 6).move(0, 0, z).paint(GOLD).use('metal'), n)
for i in range(12):
    a_ = 2 * pi * i / 12
    d = A(sin(a_), -cos(a_), 0)
    o_ = d * (rz(.72) + .035) + A(0, 0, .72)
    for k_i, (an_, L) in enumerate(((-32, .22), (32, .22), (0, .36))):
        dd = UP * cos(math.radians(an_)) + np.cross(d, UP) * sin(math.radians(an_))
        fxa(petal(o_ + d * .008 * k_i, dd, d, L, .14, 4, bud(6, .85, .5, .38), .03, -.2, 6, 0).paint(GOLD).use('metal'), n)
g = lathe([(0, 0), (.20, 0), (.22, .05), (.10, .10), (.07, .20), (.16, .30), (.20, .42), (.14, .54), (0, .58)], 32, 2, 180).move(0, 0, .10 + DH - .02)
fxa(g.paint(GOLD).use('metal'), n)
fxb('fx_dring', DC)
m.add(disc_ring(2.35, .34, 80, '#ffffff', '#ffb050', .95, 0).move(0, 0, .05), 'fx_dring')
fxb('fx_shine', A(0, 0, 1.9))
m.add(star(1.0, 4, .10, '#ffffff', '#ffe9b0').aim(A(0, 0, 0), (0, 0, 1), FRONT).move(0, 0, 3.7), 'fx_shine')

# ---------------------------------------------------------------- moves
m.play('idle', 90, {0: READY, 45: BR}, m.blink({0: {'spark': (0, 0, 0)}, 22: {'spark': dict(scale=(1.08, 1.22, 1.08), rot=(0, 0, 25))}, 48: {'spark': dict(scale=(.95, .92, .95))}, 70: {'spark': dict(scale=(1.06, 1.15, 1.06), rot=(0, 0, -25))}}, 32, 74),
       loop=True, step=3)
K = m.blink({}, 64)
for i in range(4):
    sh(K, f'fx_storm{i}', (12 + i, .10, (0, 0, -.25), (0, 0, 0)), (17 + i, .55, (0, 0, -.1), (0, 0, -100)), (22, .95, (0, 0, 0), (0, 0, -230)), (28, 1.15, (0, 0, .05), (0, 0, -430)), (33, 1.0, (-.05, .25, .15), (0, 0, -620)),
       (36, (.55, .7, .55), tuple((O - STC) * .5), (35, 0, -760)), (39, .08, tuple(O - STC), (70, 0, -860)))
sh(K, 'fx_eye', (20, .3), (26, .95), (31, 1.15), (36, .5), (38, 0))
for i in range(3):
    sh(K, f'fx_cord{i}', (HIT - 3, (.5, .04, .5)), (HIT - 2, (.8, .35, .8)), (HIT, (1, 1, 1), (0, 0, 0), (0, 0, 0)), (HIT + 8, (1.1, 1, 1.1)), (HIT + 13, (.5, 1, .5)), (HIT + 16, (.05, 1, .05)))
sh(K, 'fx_core', (HIT - 3, (.6, .04, .6)), (HIT - 2, (1.2, .35, 1.2)), (HIT, (1.5, 1, 1.5)), (HIT + 7, (1.0, 1, 1.0)), (HIT + 12, (.05, 1, .05)))
sh(K, 'fx_star', (HIT - 1, .3), (HIT + 2, 1.2), (HIT + 6, .8), (HIT + 9, 0))
sh(K, 'fx_ring', (HIT, .3), (HIT + 6, 1.3), (HIT + 10, 1.6), (HIT + 12, 0))
sh(K, 'fx_wave', (HIT, .6), (HIT + 6, 1.9), (HIT + 12, 2.4), (HIT + 14, 0))
sh(K, 'fx_crown', (HIT, (.35, .25, .35)), (HIT + 3, (.9, 1.25, .9)), (HIT + 7, (1.08, 1.45, 1.08)), (HIT + 14, (1.15, .95, 1.15)), (HIT + 21, (1.0, .35, 1.0)), (HIT + 27, (.1, .03, .1)))
for k_i in range(2):
    f = HIT + 2 + 3 * k_i
    sh(K, f'fx_fire{k_i}', (f, (.6, .10, .6), (0, 0, 0), (0, 0, 0)), (f + 5, (1.05, 1.25, 1.05)), (f + 10, (1, .95, 1), (0, 0, 0), (0, 0, 20)), (f + 15, (.95, 1.1, .95)), (f + 24, (.5, .05, .5), (0, 0, 0), (0, 0, 45)))
sh(K, 'fx_drops', (HIT, .5, (0, 0, 0), (0, 0, 0)), (HIT + 4, 1.35, (0, 0, .15)), (HIT + 10, 1.8, (0, 0, .05), (0, 0, 20)), (HIT + 17, 1.7, (0, 0, -.9), (0, 0, 35)), (HIT + 19, 0))
m.play('attack', ATT, {8: SW[0], 14: SW[1], 19: SW[2], 24: SW[3], 29: SW[4], 34: WIND, HIT - 3: CAST, HIT + 12: CAST2, 66: BACK}, K, hit=HIT)

DEF, GA, GB = 74, 18, 52
LIFT = arms(m.fight(1, .20, .75, 12, -6, (0, 0)), (.0, -.05, 1), S_(-.46, -.42, 1.72), (.9, -.3, 0), S_(.40, -.50, 2.22), (.2, -.4, 1), (0, -.6, .8), lpole=(1, .3, -.3))
KNEE = arms(m.fight(1, 1.55, .85, 20, 14, (0, .10)), (-.03, .02, 1), S_(-.50, -.42, 1.02), (.9, -.3, 0), S_(.36, -.62, 1.12), (.3, -.7, .6), (0, -.8, .5))
DUCK = arms(m.fight(1, 1.70, .88, 20, 18, (0, .14)), (-.03, .02, 1), S_(-.50, -.42, 1.00), (.9, -.3, 0), S_(.36, -.58, 1.04), (.3, -.7, .6), (0, -.8, .5))


def curve(f, t):
    x = sorted(t)
    return float(pchip(x, [t[k] for k in x], float(f)))


def furl(a, f):
    """The ribbons draw in before the dome comes down."""
    w = curve(f, {0: 0, 5: 0, 12: 1, GB + 3: 1, GB + 14: 0, DEF: 0})
    if w > 1e-3:
        for c in 'ABC':
            for q_, s_ in ((1, 'L'), (-1, 'R')):
                b = f'rb{c}{s_}1'
                a._set(b, Quaternion(Vector((0, 1, 0)), math.radians(q_ * w * dict(A=62, B=30, C=8)[c])) @ a.P.get(b, [Quaternion()])[0], None, 1 - w * dict(A=.52, B=.55, C=.50)[c])


K = m.blink({}, 34, 62, shut=.35)
sh(K, 'fx_dome', (7, .22, (0, 0, 4.6), (0, 0, 0)), (10, .62, (0, 0, 3.6), (0, 0, 20)), (15, (1, 1, 1), (0, 0, 0), (0, 0, 45)), (17, (1.03, .95, 1.03), (0, 0, 0)), (20, (1, 1, 1), (0, 0, 0)), (32, (1, 1, 1), (0, 0, 0), (0, 0, 45)),
   (34, (1.04, .95, 1.04), (0, .06, 0)), (37, (.99, 1.02, .99), (0, 0, 0)), (41, (1, 1, 1), (0, 0, 0)), (GB, (1, 1, 1), (0, 0, 0), (0, 0, 45)), (GB + 5, (.92, .95, .92), (0, 0, 2.4), (0, 0, 60)), (GB + 10, .30, (0, 0, 4.6), (0, 0, 90)), (GB + 12, .03, (0, 0, 4.9)))
sh(K, 'fx_dring', (15, .7), (20, 1.0), (32, .95), (36, 1.18), (42, 1.0), (GB, 1.0), (GB + 5, 0))
sh(K, 'fx_shine', (19, .1, (0, 0, 0), (0, 0, 0)), (22, 1.0, (0, 0, 0), (0, 0, 40)), (26, 0, (0, 0, 0), (0, 0, 80)))
m.play('defend', DEF, {6: LIFT, 13: KNEE, 30: KNEE, 35: DUCK, 41: KNEE, GB + 1: KNEE, GB + 9: LIFT}, K, furl, guard=(GA, GB))

# summon: the silver dome lifts, and there she kneels; the ribbons unfurl, the whisk goes up and takes fire
SUM = 66
RISE = arms(m.fight(1, .35, .75, 14, 0, (0, -.05)), (-.02, -.10, 1), S_(-.52, -.45, 1.45), (.9, -.3, 0), S_(.40, -.62, 1.45), (.3, -.8, .5), (0, -.6, .8))
HAIL = arms(m.stand(1, -4, 1.0, 0, arms=.6), (.03, -.05, 1), S_(-.40, -.36, 2.12), (.8, -.5, 0), S_(.78, -.30, 1.72), (.7, -.6, .4), (0, -.2, 1), (-.7, .4, .2))
HAIL['chest'] = (-8, 4, 4); HAIL['head'] = (-9, 0, 0)
BOW_ = dict(KNEE); BOW_['head'] = (16, 0, 0)


def unfurl(a, f):
    w = curve(f, {0: 1, 22: 1, 36: -.10, 44: 0, SUM: 0})
    if abs(w) > 1e-3:
        for c in 'ABC':
            for q_, s_ in ((1, 'L'), (-1, 'R')):
                b = f'rb{c}{s_}1'
                a._set(b, Quaternion(Vector((0, 1, 0)), math.radians(q_ * w * dict(A=62, B=30, C=8)[c])) @ a.P.get(b, [Quaternion()])[0], None, 1 - max(w, 0) * dict(A=.52, B=.55, C=.50)[c])


E2 = ('eye.L', 'eye.R')
K = {0: {e: dict(scale=(1, .12, 1)) for e in E2}, 22: {e: dict(scale=(1, .12, 1)) for e in E2}, 31: {e: dict(scale=(1.08, 1.3, 1.08)) for e in E2}, 42: {e: dict(scale=1) for e in E2},
     36: {'spark': dict(scale=.05)}, 46: {'spark': dict(scale=1.45)}, 54: {'spark': dict(scale=1)}}
K[0]['spark'] = dict(scale=.05)
sh(K, 'fx_dome', (0, 1, (0, 0, 0), (0, 0, 0)), (10, 1, (0, 0, 0), (0, 0, 0)), (13, (1.03, .95, 1.03), (0, 0, 0), (0, 0, 0)), (20, (.95, 1.0, .95), (0, 0, 2.2), (0, 0, 30)), (27, .45, (0, 0, 4.6), (0, 0, 70)), (30, .03, (0, 0, 5.2), (0, 0, 90)))
sh(K, 'fx_dring', (11, .75), (18, 1.05), (25, 1.25), (30, 0))
hd = on_staff(HAIL, ZT + .5) - STC
sh(K, 'fx_eye', (37, .15, tuple(hd)), (42, .60, tuple(hd)), (48, .85, tuple(hd)), (52, 0, tuple(hd)))
sh(K, 'fx_storm1', (36, .06, tuple(hd), (0, 0, 0)), (42, .42, tuple(hd), (0, 0, -170)), (47, .50, tuple(hd), (0, 0, -330)), (52, .04, tuple(hd), (0, 0, -480)))
sh(K, 'fx_storm3', (37, .06, tuple(hd), (0, 0, 0)), (43, .42, tuple(hd), (0, 0, -170)), (48, .50, tuple(hd), (0, 0, -330)), (53, .04, tuple(hd), (0, 0, -480)))
m.play('summon', SUM, {0: BOW_, 17: BOW_, 29: RISE, 41: HAIL, 49: HAIL, SUM: READY}, K, unfurl)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1].endswith('.png'):
        clip, *fr = sys.argv[2:] or ['']
        v = (('body', 22, 4), ('body', 155, 8), ('head', 22, 3), ('chest', 20, 4))
        m.preview(sys.argv[1], [('body', 35, 12)] * len(fr) if fr else v, clip or None, [int(x) for x in fr] or 0, size=560 if fr else 700)
    else:
        m.finish(card=dict(clip='attack', frame=28, yaw=24, pitch=1, zoom=1.2, shift=(-.01, .035)), ao_tint='#7a2a4a', ao=0 if '--draft' in sys.argv else .5)
