"""Helikar, Thrower of the Falling Star: a master of the fencing hall, tall and calm, in a quilted ivory jacket and a long orange coat, behind a closed mask of mesh.
Beside him stands one javelin, taller than he is; its head is the star he throws. Cover monster of the Sports deck; replaces goalgrim and bullmitt (same values)."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

IV0, IV1, IV2, IV3 = '#8b7a78', '#c9baa6', '#ece2cf', '#fffaf0'
LQ0, LQ1, LQ2, LQ3 = '#5c1d08', '#b04813', '#d8621a', '#f39a54'                    # the orange of the deck
GO0, GO1, GO2 = '#8a5a1c', '#dba545', '#ffe6a0'
ICE, ICE_L = '#6fc4ff', '#e8fbff'
LE0, LE1, LE2 = '#33160f', '#6a3320', '#a35d38'
DK = '#4a1420'
m = Folk('helikar', 'Helikar, Thrower of the Falling Star', H=2.5, build='m', deck='Sports', role='small', attribute='WATER', type='Warrior', level=4, atk=1600, defense=1600, accent='#8fd4ff', range='ranged',
         lore='He has thrown it once in every generation, and each time it took years to come back. Those who saw it go by called it a comet and made a wish.')
U, P, HC = m.U, m.P, m.HC
m.hands(left=125, right=42)
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
an, nk = P['ankle'], P['neck']
RH = .50


def gold(t, k):
    t.paint(t.ramp(t.n[:, 2], [(-.9, GO0), (0, GO1), (.9, GO2)]), k).raise_(.004, k)


def dye(t, lo_=0., hi_=2.1):
    t.paint(t.ramp((t.wz - lo_) / (hi_ - lo_) + t.n[:, 2] * .15, [(0, LQ0), (.5, LQ1), (1, LQ2), (1.2, LQ3)]))
    return t.shade(.55, t.hollow, DK)


# ---------------------------------------------------------------- the jacket: ivory canvas, quilted, buttoned at the side
def jacket(t):
    t.paint(t.ramp((t.wz - .9) / 1.2 + t.n[:, 2] * .2, [(0, IV1), (.5, IV2), (1.1, IV3)]))
    arm = t.soft(np.abs(t.wx) - .262, .004)
    f = (t.wy < 0) * (1 - arm)
    a, b = (t.wx + t.wz) / .098, (t.wx - t.wz) / .098
    q = np.minimum(np.abs(a - np.round(a)), np.abs(b - np.round(b))) * .098
    on = (1 - arm) * t.soft(Z(133) - t.wz)
    t.shade(.42, t.soft(.0045 - q) * on, '#7a5a5a').raise_(.004, smoothstep(q, 0, .030) * on)
    e = t.wx + .055 + .30 * np.clip(t.wz - Z(118), 0, 1)                      # the closing runs from the throat down his side
    gold(t, t.soft(.0055 - np.abs(e)) * f)
    k = np.abs((t.wz / .085) % 1 - .5) * .085
    gold(t, t.soft(.015 - np.hypot(e - .030, k)) * f)
    z_ = np.abs(t.wz * .7 - np.abs(t.wx) * .7 - .0)
    for w in (.60, .66, .72):                                                 # rings of stitching on the sleeves
        t.shade(.35, arm * t.soft(.004 - np.abs((t.wz - .2 * np.abs(t.wx)) % .09 - .045)), '#7a5a5a')
        break
    t.shade(.55, t.hollow, PLUM)


def glove(t):
    t.paint(t.ramp(t.n[:, 2] * .6 + t.noise(.05, 3, 2) * .2, [(-.8, LE0), (.1, LE1), (1, LE2)])).shade(.5, t.hollow, LE0)


def trousers(t):
    dye(t, 0, 1.6)


m.shell(lambda c: lo(c.leg, 98 - c.z, c.z - 7), .02, brush=trousers, share=.3)
m.shell(lambda c: lo(hi(c.trunk, c.arm), hi(c.z - 98, c.arm), 137.5 - c.z, (1.74 - c.fo * .82) * 25 - 25, 9 - hi(c.neck, -9)), .070, brush=jacket, share=.36, relax=7)
m.shell(lambda c: lo(c.arm, (c.fo - .50) * 25, (1.06 - c.fo) * 25), .105, trim=GO1, trim_r=.018, brush=glove, share=.5, mat='skin', lift=lambda c: .07 * np.clip((.95 - c.fo) / .45, 0, 1))
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .020, brush=glove, share=.3, mat='skin')
shoe(m, length=.42, width=.18, high=.13, sole=IV2)


# ---------------------------------------------------------------- the coat: orange, open in front, round its hem the lanes of the track
def skirt(t):
    u, v = t.x, t.z
    a = np.abs(u) / RH
    dye(t, 0, 1.5)
    w = np.interp(v, [0, .3, 1.55], [.42, .30, .15])
    p = t.soft((w - a) * .5)
    t.paint(t.ramp(v, [(0, IV1), (.7, IV2), (1.5, IV3)]), p).shade(.5, p * t.soft(.06 - (w - a) * .5, .05), DK)
    gold(t, t.soft(.011 - np.abs(a - w) * .5))
    b = (1 - p)
    for i, z_ in enumerate((.075, .125, .175, .225)):                          # four white lanes and one of gold
        t.paint(IV2, t.soft(.0055 - np.abs(v - z_)) * b)
    gold(t, t.soft(.013 - np.abs(v - .285)) * b)
    x = u / (RH * 2 * pi) * 28
    t.paint(IV2, t.soft(.006 - np.abs(x - np.round(x)) * RH * 2 * pi / 28) * (v > .075) * (v < .225) * b * (np.round(x) % 4 == 0))
    gold(t, t.soft(.016 - np.abs(v - .030)))


m.gown([(z0 + .03, .205, .160, yw), (z0 - .10, .245, .205, yw), (z0 - .5, .33, .295, .01), (.55, .42, .39, .02), (.02, RH + .03, RH + .01, .04)], skirt, seg=80, pleats=9, deep=.024, nb=8, rows=13, tail=.12, dens_=1.15, from_=.30)
m.belt(z=101.5, w=.17, off=.085, col=LQ1, trim=GO1, thick=.05)

# ---------------------------------------------------------------- shoulders: two broad domes of blue steel with a golden rim
for q in (1, -1):
    m.pauldron(q, r=.56, cols=(LQ1, LQ2), layers=2, trim=GO1, mat='metal', flat=.72)

# ---------------------------------------------------------------- the mask: an egg of dark mesh in a golden frame, ivory behind it, a stiff bib below. No eyes


def egg(az, el, off=0.):
    az, el = np.broadcast_arrays(np.asarray(az, float), np.asarray(el, float))
    x, y, z = sin(az) * cos(el), -cos(az) * cos(el), sin(el)
    fr = smoothstep(-y, -.1, .9)
    r = np.stack([x * (.440 - .06 * smoothstep(-z, .1, 1)) * U, y * (.52 + .05 * fr) * U, z * .60 * U], -1)
    r[..., 1] -= .035 * U * np.exp(-(az / .22) ** 2) * fr
    return HC + A(0, -.01 * U, .01 * U) + r * (1 + off / (.5 * U))


def edge(az, el):
    """Radians inside the mesh window of the mask."""
    return .98 - np.sqrt((az / 1.18) ** 2 * .96 + ((el + .06) / 1.02) ** 2 * .96)


G = [egg(np.linspace(-pi, pi, 64, endpoint=False), e, .0) for e in np.linspace(-1.45, 1.53, 34)]


def mask(t):
    d = np.stack([(t.wx - HC[0]) / (.440 * U), (t.wy - HC[1]) / (.54 * U), (t.wz - HC[2] - .01 * U) / (.60 * U)], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    el, az = np.arcsin(np.clip(d[:, 2], -1, 1)), np.arctan2(d[:, 0], -d[:, 1])
    e = edge(az, el)
    t.paint(t.ramp(d[:, 2] + t.n[:, 2] * .2, [(-.9, IV1), (0, IV2), (.9, IV3)]))
    seam_ = t.soft(.004 - np.abs(np.abs(az) - 2.1) * .2) * (e < 0)
    t.shade(.4, seam_, PLUM)
    k = t.soft(e * .25)
    x, z = az * .5, el * .5
    s = .030
    a, b = (x + z) / s, (x - z) / s
    wire = np.maximum(t.soft(.0042 - np.abs(a - np.round(a)) * s, .003), t.soft(.0042 - np.abs(b - np.round(b)) * s, .003))
    t.paint(t.ramp(d[:, 2], [(-.6, '#05070f'), (.3, '#0a1024'), (.9, '#182350')]), k)
    t.paint(t.ramp(d[:, 2] + .4 * d[:, 0], [(-.8, '#1c2546'), (.2, '#3a4a80'), (.8, '#9db4ea')]), wire * k * .85).raise_(.004, wire * k)
    gold(t, t.soft(.0125 - np.abs(e + .02) * .25))
    r = t.soft(.010 - np.abs(az) * .25) * k                                     # one golden bar down the middle
    gold(t, r)
    t.shade(.5, t.hollow, PLUM)


m.add(dens(rings(G, True).paint('#ffffff').use('bone').brush(mask), 1.8), 'head')


def bib(t):
    t.paint(t.ramp(t.n[:, 2], [(-.8, IV1), (.1, IV2), (1, IV3)])).shade(.5, t.hollow, PLUM)
    a = np.arctan2(t.wx, -(t.wy - nk[1]))
    t.shade(.4, t.soft(.004 - np.abs((a / .16) % 1 - .5) * .16 * .3), '#7a5a5a').raise_(.006, np.abs(np.cos(a / .16 * pi)))
    gold(t, t.soft(nk[2] - .035 - t.wz, .006) * (t.n[:, 2] > -.9))


g = lathe([(.105, .115), (.128, .10), (.172, .045), (.232, -.025), (.255, -.055), (.235, -.062), (.17, .0), (.105, .06)], 48, 3, 180)
g.warp(lambda v: np.stack([v[:, 0], v[:, 1] * .92 - .02, v[:, 2] - .10 * np.clip(-v[:, 1] - .10, 0, 1) - .16 * np.maximum(np.abs(v[:, 0]) - .16, 0)], 1))
m.add(dens(g.move(0, nk[1], nk[2]).paint('#ffffff').use('cloth').brush(bib), 1.3), bones=['chest', 'neck'], power=5)

# ---------------------------------------------------------------- the cape: orange outside, ivory inside, from shoulder to shoulder down to the floor
CZ = Z(134.5)


def cpos(u, k, o):
    a_ = u * (1.58 + .10 * k)
    r = .285 + .03 * k + .38 * k ** 1.2 + o
    f = .034 * k ** .7 * np.cos(u * 6 * pi)
    return np.stack([(r + f) * np.sin(a_) * 1.06, nk[1] + .015 + (r * .88 + f) * np.cos(a_) + .24 * k ** 2.2, CZ - k * (CZ - .03) - .035 * np.abs(u) * (1 - k)], -1)


def capep(t):
    W = .35 + .65 * t.z
    x, z = t.x * 1.12 * W, (1 - t.z) * (CZ - .03)
    out = (t.y < .5) * 1.
    t.paint(t.ramp(t.z, [(0, LQ2), (.5, LQ1), (1, LQ0)]))
    c = 1.12                                                                    # on his back the falling star: seven rays and a long tail
    r, a = np.hypot(x, z - c), np.arctan2(x, z - c)
    ray = t.soft(.15 * np.clip(np.abs(np.cos(a * 3.5)), 0, 1) ** 5 + .035 - r)
    for q, w in ((0, .020), (-.075, .013), (.075, .013)):
        k = np.clip((c - .12 - z) / (.62 if q == 0 else .42), 0, 1)
        gold(t, t.soft(w * (1 - k) - np.abs(x - q)) * (z < c - .12) * (k < 1) * out)
    gold(t, ray * out)
    t.paint(IV3, t.soft(.030 - r) * out)
    e = np.minimum(z, (1 - np.abs(t.x)) * 1.12 * W)
    gold(t, t.soft(.010 - np.abs(e - .055)) * out + t.soft(.012 - e))
    t.paint(t.ramp(t.z, [(0, IV1), (1, IV2)]), 1 - out)
    t.shade(.45, smoothstep(np.cos(t.x * 6 * pi), .2, -.9) * smoothstep(t.z, .12, .6), DK).shade(.4, t.hollow, DK)


cg = leaf_sheet(cpos, 41, 14, .018)
m.add(dens(hang(m, cg.brush(capep), cpos, 'chest', name='cl', most=24, amp=.8), 1.2))

# ---------------------------------------------------------------- the javelin, modelled upright with his grip in the origin
O = A(*m.grip[1][0])
m.bone('spear', O, O + UP * .5, 'root')
LO_, NECK, TIP = 1.36, .98, 2.12
hp = lambda x, z, y=0.: O + A(x, y, z)


def shaft(t):
    z = t.wz - O[2]
    t.paint(t.ramp(t.n[:, 0] * .6 - t.n[:, 1] * .3, [(-.8, LQ0), (0, LQ1), (.8, LQ3)]))
    on = t.soft(.24 - np.abs(z))                                                 # leather cord round the grip
    a = np.arctan2(t.wx - O[0], t.wy - O[1])
    w = np.abs((z / .026 + a / (2 * pi)) % 1 - .5) * 2
    t.paint(t.ramp(w, [(0, LE2), (.6, LE1), (1, LE0)]), on).raise_(.004, on * (1 - w))
    for q, w_ in ((.27, .05), (-.27, .05), (.62, .025), (.68, .025), (-.75, .03), (-LO_ + .09, .18)):
        gold(t, t.band(z, q, w_))


m.add(dens(tube([hp(0, -LO_), hp(0, -LO_ + .10), hp(0, -LO_ + .20), hp(0, -.5), hp(0, 0), hp(0, .6), hp(0, NECK)], [.003, .026, .024, .030, .034, .031, .028], 12, 3, sharp=180).paint('#ffffff').use('metal').brush(shaft), 1.1), 'spear')


def head_p(t):
    x, z = t.wx - O[0], t.wz - O[2]
    n = t.noise(.09, 3, 3)
    t.paint(t.ramp((z - NECK) / (TIP - NECK) + n * .25, [(0, '#3f9cf0'), (.4, '#a8e0ff'), (.8, '#ffffff'), (1.1, '#fff0c0')]))
    t.paint('#ffffff', t.soft(.011 - np.abs(x)))


w_ = [(0, NECK + .02), (.055, NECK + .10), (.150, NECK + .30), (.165, NECK + .42), (.120, NECK + .68), (.052, NECK + .94), (0, TIP)]
ol = [(x, z) for x, z in w_] + [(-x, z) for x, z in w_[-2:0:-1]]
g = plate(ol, .035, .060, rings=4, res=3)
m.add(dens(g.move(*O).paint('#ffffff').use('glow:#9fdcff').brush(head_p), 1.4), 'spear')
horns_ = [tube([hp(0, NECK - .10), hp(q * .10, NECK - .03), hp(q * .215, NECK + .12), hp(q * .245, NECK + .34), hp(q * .19, NECK + .56)], [(.034, .034), (.036, .030), (.032, .024), (.022, .016), (.002, .002)], 8, 5, sharp=180) for q in (1, -1)]
horns_.append(lathe([(.030, -.16), (.052, -.14), (.060, -.08), (.045, -.03), (.056, .03), (.040, .09), (.0, .12)], 20, 2, 180).move(*hp(0, NECK)))
m.add(many([h.paint('#ffffff').use('metal') for h in horns_]).brush(lambda t: gold(t.paint(GO1).shade(.5, t.hollow, GO0), 1.)), 'spear')


def ribbon_(turns, r, w, al, cols, ph=0., n=52, long=1.75):
    """Light that runs from the head of the javelin down round its shaft and thins out: the tail of the comet."""
    v, f, c = [], [], []
    for i, k in enumerate(np.linspace(0, 1, n)):
        a = ph + k * turns * 2 * pi
        R_ = r * (.35 + .65 * np.sin(np.clip(k * 1.25, 0, 1) * pi) ** .8) * (1 + .5 * k)
        p = hp(R_ * cos(a), TIP - .30 - long * k, R_ * sin(a))
        ww = w * (1 - k) ** .8 * min(1, k * 7 + .1)
        for u, q in ((-1, 0.), (-.3, 1.), (.3, 1.), (1, 0.)):
            v.append(p + UP * u * ww); c.append((*mix(cols[0], cols[1], k), al * q * (1 - k) ** .7))
    for i in range(n - 1):
        for j in range(3):
            f.append((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4))
    return Geo(np.array(v), f, np.array(c), mat='fx', sharp=180)


m.bone('fx_tail', O, O + UP * .4, 'spear')
for q in (ribbon_(1.35, .34, .10, .85, ('#e8fbff', '#4a9cf0')), ribbon_(1.35, .30, .05, .8, ('#fff0c0', '#8fd0ff'), pi)):
    m.add(q, 'fx_tail', fx=True)

# ---------------------------------------------------------------- light of the throw
FL = A(0, -1.6, 1.75)
m.bone('fx_star', FL, FL + A(0, 0, .3), 'root')
g = plate([(x * 1.1, -(z - NECK)) for x, z in ol], .03, .05, rings=2, res=2)     # the head itself, lying in the air
m.add(g.rot(90, 0, 0).move(*(FL + A(0, .55, 0))).rot(0, 0, 0).paint('#f4fcff', alpha=.95).use('fx'), 'fx_star', fx=True)
for i, (r_, L_, al, c_) in enumerate(((.30, 3.2, .42, ('#dff4ff', '#4a9cf0')), (.14, 3.8, .8, ('#ffffff', '#bfe6ff')), (.09, 2.6, .7, ('#ffe9b0', '#8fd0ff')))):
    g = tube([FL, FL + A(0, L_ * .3, .02), FL + A(0, L_ * .7, .05), FL + A(0, L_, .08)], [r_, r_ * .7, r_ * .35, .004], 12, 5, cap='none')
    k = np.clip((g.v[:, 1] - FL[1]) / L_, 0, 1)
    g.col[:, :3] = mix(c_[0], c_[1], k)
    g.col[:, 3] = al * (1 - k)
    m.add(g.use('fx'), 'fx_star', fx=True)
HP = A(0, -6.6, 1.35)


def ring3(R_, w, al, at, up=True):
    g = disc_ring(R_, w, 60, ICE_L, ICE, 0, 0)
    g.col[:, 3] = np.repeat([0, al, 0], len(g.v) // 3)
    return (g.rot(90, 0, 0) if up else g).move(*at)


WP = A(0, -1.25, 1.35)
for n, p, rs, up in (('fx_hit0', HP, [(.95, .28, .75)], True), ('fx_hit1', HP, [(.60, .20, .75)], True), ('fx_floor', A(0, -.1, .04), [(1.25, .42, .55)], False), ('fx_ward', WP, [(1.30, .22, .8), (1.05, .10, .6)], True)):
    m.bone(n, p, p + A(0, 0, .3), 'root')
    for R_, w, al in rs:
        m.add(ring3(R_, w, al, p, up), n, fx=True)
g = disc_ring(1.25, 1.25, 48, '#9fdcff', '#4a9cf0', 0, 0)
g.col[:, 3] = np.repeat([.26, .12, .05], len(g.v) // 3)
m.add(g.rot(90, 0, 0).move(*WP), 'fx_ward', fx=True)


def S(bone, *k):
    out = {max(k[0][0] - 1, 0): {bone: dict(scale=HIDDEN, loc=k[0][2] if len(k[0]) > 2 else (0, 0, 0))}}
    for q in k:
        out[q[0]] = {bone: dict(scale=q[1], loc=q[2] if len(q) > 2 else (0, 0, 0))}
    out[k[-1][0] + 1] = {bone: dict(scale=HIDDEN, loc=k[-1][2] if len(k[-1]) > 2 else (0, 0, 0))}
    return out


# ---------------------------------------------------------------- moves
def pose(at=(.60, -.16, 1.36), along=(.05, .03, 1), palm=(-.92, -.25, .1), pole=(.9, .4, -.7), right=None, ralong=(.55, -.45, .55), rpalm=(.35, .92, .1), rpole=(-.95, .35, -.6), lean=0, turn=0, head=(0, 0, 0), go=0., low=0., step=0.):
    """at, along: the hand on the javelin and where its head points; right: the free hand, at rest on his belt. step: his feet apart, one foot forward."""
    p = {'hips': dict(rot=(lean * .35, 2, 6 + turn * .4), loc=(-.03, go, -.02 - low)), 'spine': (-2 + lean * .3, -2, 4 + turn * .25), 'chest': (-2 + lean * .35, -1, 6 + turn * .35), 'neck': (2, 0, 0),
         'head': (-6 - lean * .6 + head[0], 2 + head[1], -14 - turn * .85 + head[2])}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .12, .02 + go + q * step, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, 1, A(*at) + A(0, go, 0), unit(A(*along)), palm, pole)
    r = A(-.15, -.30, 1.33) if right is None else A(*right)
    m.hold(p, -1, r + A(0, go, 0), unit(A(*ralong)), unit(A(*rpalm)), rpole)
    return p


ga, ax_, _ = m.grip[1]


def held(a, f):
    """The javelin stands in his left hand and points along the thumb."""
    R = a.d('hand.L').to_quaternion()
    z = (R @ Vector(unit(ax_))).normalized()
    a.put('spear', a.at('hand.L', ga), Vector((0, 0, 1)).rotation_difference(z), a.P['spear'][2] if 'spear' in a.P else None)


ON = {'spear': dict(scale=1), 'fx_tail': dict(scale=1)}
OFF = {'spear': dict(scale=HIDDEN), 'fx_tail': dict(scale=HIDDEN)}
READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(at=(.60, -.16, 1.372), lean=1.5, head=(2, 0, 7)), L: READY}, {0: ON, 24: {'fx_tail': dict(scale=1, rot=(0, 0, 90))}, 48: {'fx_tail': dict(scale=1.06, rot=(0, 0, 180))}, 72: {'fx_tail': dict(scale=1, rot=(0, 0, 270))}, L: {'spear': dict(scale=1), 'fx_tail': dict(scale=1, rot=(0, 0, 360))}}, held, loop=True, step=3)

UPP = dict(palm=(-.2, .1, 1), pole=(.8, .5, -.5))
LIFT = pose((.60, .02, 1.85), (.0, -.75, .75), palm=(-.6, .2, .6), pole=(.9, .4, -.6), right=(-.30, -.62, 1.55), ralong=(.2, -.6, .6), rpalm=(.2, -.2, -1), turn=34, lean=-6, step=.04)
DRAW = pose((.55, .52, 1.98), (-.06, -1, .13), right=(-.28, -.80, 1.72), ralong=(.3, -.5, .7), rpalm=(.1, -.4, -1), turn=62, lean=-13, low=.03, step=-.07, go=.08, **UPP)
REL = pose((.26, -.72, 2.02), (-.02, -1, .02), right=(-.52, .02, 1.22), ralong=(.1, -.8, .3), rpalm=(.9, .1, .2), turn=-22, lean=15, low=.03, step=.07, go=-.30, **UPP)
THRU = pose((-.05, -.78, 1.32), (-.3, -.8, -.4), palm=(-.6, .2, -.6), pole=(.8, .1, -.3), right=(-.60, .10, 1.16), ralong=(.1, -.8, .3), rpalm=(.9, .1, .2), turn=-46, lean=24, low=.04, step=.08, go=-.34)
EMPTY = pose((.52, -.36, 1.46))
H = 34
m.play('attack', 80, {0: READY, 11: LIFT, 20: DRAW, 24: DRAW, 28: REL, 33: THRU, 46: THRU, 62: EMPTY, 80: READY},
       merge({0: ON, 20: {'fx_tail': dict(scale=1.25)}, 27: {'spear': dict(scale=1), 'fx_tail': dict(scale=1.3)}, 28: OFF, 60: OFF, 61: {'spear': dict(scale=.05), 'fx_tail': dict(scale=HIDDEN)}, 70: {'spear': dict(scale=1.04), 'fx_tail': dict(scale=.6)}, 80: ON},
             S('fx_star', (28, .8, (.05, -.35, .30)), (31, 1.05, (0, -2.4, .12)), (H, 1.2, (0, -4.6, -.35)), (H + 2, (.4, .4, .4), (0, -5.0, -.4))), S('fx_hit0', (H, .2), (H + 8, 1.15), (H + 13, (1.35, 1.35, .02))), S('fx_hit1', (H + 2, .2), (H + 10, 1.2), (H + 15, (1.4, 1.4, .02)))), held, hit=H)

GD = lambda b=0.: pose((.12, -.58 + b, 1.36), (-.03, .02, 1), right=(-.14, -.56 + b, 1.62), ralong=(.1, -.05, 1), rpalm=(.9, -.3, .1), rpole=(-.9, .1, -.6), lean=4, turn=-6, head=(4, 0, 4), go=b * .5)
m.play('defend', 63, {0: READY, 10: GD(), 28: GD(), 31: GD(.08), 38: GD(), 46: GD(), 63: READY}, merge({0: ON, 12: {'fx_tail': dict(scale=1.25)}, 46: {'fx_tail': dict(scale=1.25)}, 63: ON}, S('fx_ward', (9, .2), (15, 1), (45, 1), (50, (1.1, 1.1, .02)))), held, guard=(12, 46))

# he waits with an open hand; the star falls out of the sky, and he catches it
T0 = 72
WAIT = pose((.50, -.16, 1.24), lean=5, head=(14, 0, 4))
REACH = pose((.56, -.22, 2.16), right=None, lean=-6, head=(-16, 0, 10), palm=(-.7, -.6, .1), pole=(.9, .3, -.3))
CATCH = pose((.58, -.18, 1.20), lean=4, low=.07, head=(6, 0, 4))
m.play('summon', T0, {0: WAIT, 10: WAIT, 24: REACH, 29: REACH, 36: CATCH, 52: pose((.60, -.16, 1.42), lean=-3, head=(-4, 0, 0)), T0: READY},
       merge({0: OFF, 28: OFF, 29: {'spear': dict(scale=.6), 'fx_tail': dict(scale=HIDDEN)}, 32: {'spear': dict(scale=1), 'fx_tail': dict(scale=.1)}, 44: {'fx_tail': dict(scale=1.35)}, T0: ON},
             {17: {'fx_star': dict(scale=HIDDEN, rot=(90, 0, 0), loc=(.62, 1.35, 6.4))}, 18: {'fx_star': dict(scale=1, rot=(90, 0, 0), loc=(.62, 1.35, 6.2))}, 28: {'fx_star': dict(scale=1, rot=(90, 0, 0), loc=(.62, 1.35, .75))}, 30: {'fx_star': dict(scale=(.3, .3, .3), rot=(90, 0, 0), loc=(.62, 1.35, .60))}, 31: {'fx_star': dict(scale=HIDDEN, rot=(90, 0, 0), loc=(.62, 1.35, .60))}},
             S('fx_floor', (30, .2), (44, 1.2), (52, (1.4, 1.4, 1.4)))), held)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=2, zoom=0.96, shift=(-0.005, 0.000)), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
