"""Aurorin, the final form of the hero. One idea: a tall, calm figure in an ivory coat, and a blade longer than he is. The dawn is painted on his cape."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.hero_armour import *
import decks.hero_enter as he

m = Hero('aurorin', 'Aurorin, Final Form', 'final', H=3.35, level=8, atk=3000, defense=2500, reach=4.6,
         build=dict(mix=.80, wide=.98, legs=1.16, jaw=.3, heads=8.4, arm=1.02),
         lore='Six times he fell, and six times he stood up as someone else. The seventh time he stood up as all of them.')
m.budget = 90000
ANG[0] = True
U, P_ = m.U, m.P
IV = ('#b9aed0', '#f1ead9', '#fffdf4')                               # ivory
NV = ('#0b1026', '#1b2650', '#3d4f8c')                               # night blue
GG_ = ('#9a6f2c', '#d9b45a', '#fff0c0')
LINE = '#d9b45a'                                                     # a thin line of gold, nowhere wider than a finger
m.shoe, m.trim_ = NV, LINE
m.c2, m.star = NV, .55
m.body(hands=(135, 150), thigh=False, out=.27, clasp=1.12, scarf=1.0, hand=1.10, slim=.90, yoke=False, wraps=False)
ZN, ZH, ZW = P_['neck'][2], P_['hips'][2], P_['waist'][2]
CY = P_['hips'][1]


def shade(t, k=.45, tint='#5a4a8c'):
    t.shade(k, sstep(t.hollow, .2, .85), tint); return t


def folds(t, a, n, k=.30, tint='#7a6cb0'):
    f = np.cos(a * n); t.shade(k, sstep(-f, .25, 1.), tint); t.light(.14, sstep(f, .7, 1.)); return t


def dawn(t, x, z, z0, R, c, on, stars=()):
    """Light that comes over an edge: a half disc, then rings that grow thinner and wider apart; a few stars that have not gone yet."""
    r = np.hypot(x, z - z0)
    t.paint(c, on * t.soft(R - r))
    for i, w in ((1.16, .050), (1.40, .040), (1.72, .032), (2.14, .025), (2.62, .019)):
        t.paint(c, on * t.soft(w * R - np.abs(r - i * R)))
    for sx, sz, k in stars:
        dx, dz = np.abs(x - sx * U), np.abs(z - sz * U); t.paint(c, on * t.soft((k * U) * .5 - (np.sqrt(np.maximum(dx, 1e-6)) + np.sqrt(np.maximum(dz, 1e-6))) ** 2 * .5))


# ---- the coat: ivory, closed to the neck, a night-blue robe in its opening
def body(t):
    a = m.turned(t, P_['chest'][1]); z = t.wz
    t.paint(tone3(t, IV))
    t.paint(tone3(t, NV), t.soft(.17 * U + .10 * (z - ZW) - np.abs(t.wx)) * (t.wy < 0) * t.soft(z - ZW + .2 * U))             # the opening
    for q in (1, -1):
        t.paint(LINE, t.soft(.022 * U - np.abs(np.abs(t.wx) - .20 * U - .10 * (z - ZW))) * (t.wy < 0) * t.soft(z - ZW + .2 * U))
    t.paint(tone3(t, NV), t.soft(np.abs(t.wx) - .60 * U) * t.soft(z - P_['chest'][2] - .25 * U))
    t.paint(tone3(t, NV), (t.wy > P_['chest'][1]) * t.soft(z - ZW) * 1.)
    s_ = t.band(z, ZW - .10 * U, .52 * U)                              # the sash
    t.paint(tone3(t, NV), s_).raise_(.012, s_); t.paint(LINE, t.band(np.abs(z - ZW + .10 * U), .19 * U, .034 * U))
    shade(t)


def skirt(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH + .3 * U - z) / (ZH + .1 * U), 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, IV[1]), (.35, IV[2]), (1, IV[1])])); folds(t, a, 9)
    t.shade(.20, sstep(q, .55, 1.), '#8c7fc0')
    h = z - .32 * U; e = np.abs(np.abs(a) - .47)                       # hem and front edge: a night-blue border with one gold line
    b = np.maximum(t.soft(.62 * U + .10 * U * np.cos(a * 2) - h), t.soft(.055 - e + .05 * q) * (np.abs(a) < .7))
    t.paint(tone3(t, NV), b); t.paint(LINE, t.soft(.026 * U - np.abs(h - .74 * U - .10 * U * np.cos(a * 2))) * (np.abs(a) > .52))
    for i, s_ in ((.16, .05), (.32, .028)):                           # two calm lines in the border, like water at dawn
        t.paint(LINE, t.soft(s_ * .32 * U - np.abs(h - i * U - .05 * U * np.cos(a * 11 + i * 9))) * b * (np.abs(a) > .55))
    t.paint(NV[1], ~out * 1.); shade(t)


def robe(t):
    a = m.turned(t, CY); z = t.wz; q = np.clip((ZH - z) / ZH, 0, 1); out = t.col[:, 0] > .3
    t.paint(t.ramp(q, [(0, NV[0]), (.5, NV[1]), (1, NV[0])])); t.shade(.4, sstep(-np.cos(a * 7), .25, 1.), '#05060f')
    t.paint(LINE, t.band(z, .62 * U, .03 * U)); t.paint(NV[0], ~out * 1.)


def sleeve(t, S, nm, q):
    t.paint(tone3(t, IV)); t.paint(tone3(t, NV), float(nm == 'upper'))      # under the mantle all is night blue
    if nm == 'fore':
        b = t.soft((S.v - .80) * S.L); t.paint(tone3(t, NV), b); t.paint(LINE, t.band(S.v * S.L, .76 * S.L, .035 * U))
    t.shade(.35, np.exp(-((S.u - .5) / .25) ** 2), '#7a6cb0'); t.light(.25, np.exp(-((S.u + .3) / .12) ** 2)); t.paint(NV[0], 1 - S.out); shade(t)


m.coat_(None, robe, None, length=5.00, flare=.66, gap=0., off=.12, prefix='rb', pleats=7, upper=False, deep=.03)
m.coat_(body, skirt, sleeve, length=4.86, flare=1.20, gap=.95, off=.17, prefix='sk', pleats=9)

# ---- the mantle: night blue, one line, closed round the shoulders; the heart holds it
def mantle(t, S):
    t.paint(tone3(t, NV)); t.shade(.45, np.exp(-((np.abs(S.u) - .5) / .10) ** 2) * S.v, '#05060f')
    t.light(.10, np.exp(-((np.abs(S.u) - .32) / .06) ** 2) * sstep(S.v, .1, .5), '#8ea2e6')
    t.paint(tone3(t, IV), t.soft((S.v - .915) * S.L)); t.paint(LINE, t.band(S.v * S.L, .86 * S.L, .035 * U))
    t.paint(NV[0], 1 - S.out); shade(t, .4, '#05060f')


m.mantle_(mantle, rx=1.58, drop=1.12, tail=.25, lift=.07)

# ---- the head: a smooth ivory helm, a hard brow, one gold line; nothing stuck on it
def cap(u, v):
    au = np.abs(u); phi = 17 + 30 * sstep(au, .0, .62) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 168 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .13 * np.exp(-((v - .02) / .05) ** 2) * (1 - .4 * au) + .035 * np.maximum(1 - au / .10, 0)


def cap_art(t, S):
    t.paint(LINE, t.soft(.020 * U - np.abs(np.abs(S.x) - .10 * U)) * t.soft(S.d - .08 * U)); t.paint(tone3(t, NV), t.soft(.085 * U - np.abs(S.x)) * t.soft(S.d - .08 * U))


m.cap_(cap, m.plate(IV, tw=.045, art=cap_art), nu=22, nv=16)

# ---- the blade: longer than he is, broad as a door plank, ivory steel; one line of light in its middle
STEEL = ('#8f8cb0', '#e4e2ee', '#ffffff')
def blade_art(t, v, y):                                              # night blue laid into the root of the blade, closed by a gold line
    c = v - .20 + .10 * y; t.paint(tone3(t, NV), t.soft(-c * 8 * U) * t.soft((.70 - y) * .3 * U) * t.soft((y - .24) * .3 * U)); t.paint(LINE, t.soft(.035 * U - np.abs(c) * 8 * U) * (y < .80))


m.sword('ar_sword', .60, 8.6, .56, .13, STEEL, prof=[(0, .50), (.035, .92), (.09, .74), (.55, .66), (.90, .50), (1, .01)], art=blade_art, frm=A(-1.4, -1.0, 1.4) * m.H)


def hilt(t):
    z = t.z / U; t.paint(tone3(t, (BLACK_D, BLACK, BLACK_L)))
    w = np.abs((z / .30 + np.arctan2(t.x, t.y) / (2 * pi)) % 1 - .5); t.paint(tone3(t, NV), t.soft((w - .30) * .3 * U)); t.paint(LINE, np.maximum(t.soft((z - .36) * U), t.soft((-1.50 - z) * U)))


m.hand_('ar_sword', pod([(-1.75 * U, .06 * U, .08 * U), (-1.62 * U, .11 * U, .13 * U), (-1.48 * U, .068 * U, .08 * U), (.36 * U, .068 * U, .08 * U), (.42 * U, .13 * U, .20 * U), (.70 * U, .13 * U, .22 * U)], 16, 2.6, 1, .02 * U, sharp=35), hilt)
for s_ in (1, -1):                                                   # the guard: two slim horns of gold that sweep towards the point
    m.hand_('ar_sword', blade(np.array([(0, s_ * .08, .46), (0, s_ * .55, .48), (0, s_ * .98, .78), (0, s_ * 1.22, 1.42)]) * U, (1, 0, 0), [(0, .13 * U), (.4, .12 * U), (1, .01 * U)], th=.075 * U, ridge=.04 * U, nu=6, nv=10, art=m.plate(GG_, trim=IV[1], tw=.03)))
P = m.HC / U + np.array([(0, -.54, .24), (0, -.34, .60), (0, .20, .72), (0, .86, .50)])                # one low keel over the helm
m.shell_('ar_crest', 'head', blade(P * U, (1, 0, 0), [(0, .03 * U), (.4, .07 * U), (1, .01 * U)], [(0, .05 * U), (.4, .15 * U), (1, .01 * U)], th=.09 * U, ridge=.03 * U, nu=6, nv=10, art=m.plate(NV, tw=.03)))
o_, R_ = m.frame(-1)

# ---- the long cape: night blue, and on its hem the sun comes up in ivory
def cape(u, v):
    au = np.abs(u); w = .62 + 1.95 * v ** .85; L = 6.15 - .55 * au ** 2
    y = .74 + .35 * v ** .6 + 1.05 * v ** 1.6 - .62 * au ** 2.4 * (1 - .55 * v) + .15 * v ** .6 * np.cos(u * 4.2 * pi)
    return np.stack([u * w, y, np.maximum(P_['shoulder'][2] / U + .16 - .10 * au * au * (1 - v) - (L - .95) * v ** 1.02, .08)], -1) * U


def cape_art(t, S):
    f = np.cos(S.u * 4.2 * pi)
    t.paint(t.ramp(S.v, [(0, NV[0]), (.45, NV[1]), (1, '#2c3c78')])); t.shade(.45, sstep(-f, .2, 1.) * sstep(S.v, .05, .4), '#05060f'); t.light(.12, sstep(f, .7, 1.), '#8ea2e6')
    o = S.out; h = S.L - S.z
    dawn(t, S.x, h, .62 * U, .98 * U, IV[1], o * t.soft(h - .62 * U), ((-.62, 3.45, .34), (.70, 3.70, .28), (.04, 3.95, .40), (-1.45, 2.55, .24), (1.50, 2.70, .30)))
    for i in range(4):                                               # the sea below it
        t.paint(IV[1], o * t.soft((.040 - .005 * i) * U - np.abs(h - (.50 - .105 * i) * U - .022 * U * np.cos(S.x / U * (3.2 + i) + i * 2))))
    t.paint(LINE, t.band(S.d, .10 * U, .030 * U) * o * (S.v > .04)); t.paint(t.ramp(S.v, [(0, NV[0]), (1, '#24305e')]), 1 - o)


m.cloth_('cape', cape, [-.8, 0, .8], 4, 'chest', cape_art, 28, 15, .020 * U, dict(w=.28, gain=.7, amp=1.8, most=28))
m._grow2 = ['capea1', 'capeb1', 'capec1']
m.lines_(); m.ward_(2.4); m.hit_ring(R=1.0, c=('#fffaf0', '#b9c4ee'))


def sword(p, at, along, left, face=(0, -1, 0), pole=(-1, .6, -.3), lp=(1, .5, -.4)):
    m.wield(p, at, along, face, pole=pole)
    c = m._D(p, 'chest') @ Vector(P_['chest'])
    m.place(p, 'arm.L', c + Vector(left) * U, lp); return p


# he stands: upright, the weight on one leg, the blade let down at his side, the free hand open and low
def ready(b=0.):
    p = m.fight(-1, .02 + .012 * b, .72, 32, -3 + .8 * b)
    sword(p, (-1.62, -.62, 3.95 + .03 * b), (-.60, -.62, -.50), (1.42, -.42, -1.62 + .03 * b), face=(-.5, -.3, .8), lp=(1, .6, 0))
    p['head'] = (-2, 0, -20)
    return p


READY = ready(); m.stance(READY)
m.play('idle', 120, {0: READY, 60: ready(1)}, loop=True, step=3)

# ---- attack: one step, the blade rises behind him in one calm curve, one cut through everything
K, HIT = {}, 34
UPP = sword(m.fight(1, .22, 1.1, -30, -8, (0, .1)), (-.85, .10, 8.05), (-.10, .72, .69), (.75, -1.45, .55), face=(0, -.7, .7))
HOLD = sword(m.fight(1, .34, 1.15, -46, -14, (0, .35)), (-1.0, .55, 8.15), (-.16, .93, .32), (.75, -1.45, .60), face=(0, -.6, .8))
CUT = sword(m.fight(-1, .80, 1.45, 30, 30, (0, -2.4)), (.0, -4.75, 3.75), (.02, -.97, -.21), (1.45, .35, -.55), face=(0, -.1, -1))
LAND = sword(m.fight(-1, .92, 1.5, 36, 36, (0, -3.1)), (.05, -5.35, 3.35), (.04, -.94, -.33), (1.45, .55, -.50), face=(0, -.1, -1))
LIFT = sword(m.fight(-1, .50, 1.3, 26, 10, (0, -2.0)), (-.45, -3.55, 4.75), (-.10, -.80, .59), (1.45, -.35, -.70), face=(0, .1, -1))       # and off him again, point up
BACK = sword(m.fight(-1, .22, 1.0, 32, 4, (0, -1.0)), (-1.4, -2.0, 4.1), (-.40, -.85, -.35), (1.5, -.7, -.9), face=(0, -.3, 1))
for i, (r, w) in enumerate(((9.2, 1.7), (8.0, .8))):
    b = f'fx_arc{i}'; m.bone(b, (0, 0, 0), (0, 0, .2))
    g = crescent(r * U, -58, 58, w * U, ('#ffffff', '#dfe6ff', '#7f92dc') if i == 0 else ('#fff6e0', '#f0d9a0', '#d9b45a'), 40, .75)
    v = g.v.copy(); g.v = np.stack([0 * v[:, 0], -v[:, 1], v[:, 0]], 1); m.add(g.use('fx'), b, fx=True)
ce = A(0, -2.0, 5.0) * U                                                      # the light is the way the blade has come: its lower end stays on the edge, and it is gone when the blade has landed
way = {HIT - 3: -153, HIT - 2: -101, HIT - 1: -64, HIT: -45, HIT + 1: -39, HIT + 2: -36, HIT + 3: -35}
for b, sc, late in (('fx_arc0', 1., 0), ('fx_arc1', 1., 3)):
    show(K, b, *[(f, (1, 1, 1) if f < HIT + 2 else (1, (.99, .97)[f - HIT - 2], (.99, .97)[f - HIT - 2]), tuple(ce), (a_ - late, 0, 0)) for f, a_ in way.items()])
m.play('attack', 82, {17: UPP, 28: HOLD, HIT: CUT, HIT + 4: LAND, HIT + 15: LIFT, 66: BACK}, K, step=1, hit=HIT)

# ---- defend: he sets the blade before him like a wall, the free hand flat on its back
K, GA, GB = {}, 15, 52


def wall(b=0.):
    p = m.fight(-1, .26 + .03 * b, 1.0, 14, 3 + b, (0, .1 * b))
    return sword(p, (-1.55, -1.70 + .06 * b, 6.75), (.80, -.12, -.58), (.75, -1.60, -.10), face=(-.5, -.2, -.85), pole=(-1, .4, .4))


at = tuple(A(0, -2.9, 4.6) * U)
show(K, 'fx_ward', (GA - 2, .3, at, (0, 0, 0)), (GA + 4, .9, at), (32, .94, at), (GB - 1, .9, at), (GB + 5, .3, at))
m.play('defend', 70, {GA: wall(), 30: wall(), 33: wall(2.5), 39: wall(), GB: wall()}, K, step=2, guard=(GA, GB))

# ---- he hangs in the air with his arms out, a light in his breast; everything comes to him at once, from all sides; then he sinks, slowly, and is only there when his foot touches the ground
E = 69
K = {}; he.cloth(K, [*m._grow, *m._grow2], (8, .01), (15, .25), (25, 1.07), (31, 1.)); m.light_up(K, 1, 44); m.ring_floor(K, 25, 1.4); m.ring_floor(K, 51, 1.9)
show(K, 'fx_clasp', (2, .4), (12, 2.4), (22, 3.4), (30, 1.5), (46, 1.))
for n, o, r_ in (('ar_mantle', A(-1.05, -.35, .15), 150), ('ar_crest', A(.9, .5, 1.5), -200), ('ar_sword', A(1.7, -.7, -.3), 240)):
    k_ = .45 if n == 'ar_mantle' else 1                                        # the mantle is wide and would stand before the player's eyes: it comes small, from the front
    he.part(K, n, (3, o * m.H, (0, 0, r_), .35 * k_), (9, o * m.H * .92, (0, 0, r_ * .85), k_), (16, o * m.H * .55, (0, 0, r_ * .5), k_), (24, (0, 0, 0)))
UPz = 1.95
soar = lambda k, z: he.moved(m, he.feet(m, he.arms(m, m.fight(-1, .02, .5, 10, -8 - 6 * k), (2.25, .15, .35 + .75 * k), (-2.25, -.05, .35 + .75 * k), (1, .5, -.8), (-1, .5, -.8)), L=(.24, .10, 0, 52, 6), R=(-.22, -.25, .28, 48, -6)), z=z)
grip_ = lambda z, k: he.moved(m, he.feet(m, sword(m.fight(-1, .02, .55, 20, -6), (-1.75, -.55, 4.6 + .7 * k), (-.35 - .3 * k, -.30, .85 - .3 * k), (1.75, -.05, -.35 + .5 * k)), L=(.24, .15, 0, 50, 8), R=(-.22, -.35, .10, 42, -8)), z=z)
A0, A1, A2 = soar(0, UPz - .35), soar(.5, UPz), soar(1., UPz + .1)
for p_, h_ in ((A0, 14), (A1, -6), (A2, -22)): p_['head'] = (h_, 0, 0)
B1, B2 = grip_(UPz - .25, 1.), grip_(.75, .4); B1['head'], B2['head'] = (-10, 0, -8), (4, 0, -12)
SOFT = sword(m.fight(-1, .22, .85, 30, 6), (-1.60, -.75, 3.95), (-.55, -.62, -.40), (1.50, -.30, -1.30), face=(-.5, -.3, .8), lp=(1, .6, 0)); SOFT['head'] = (8, 0, -14)
m.play('summon', E, {0: A0, 8: A1, 18: A2, 25: B1, 44: B2, 52: SOFT, 61: ready(1), E: READY}, K, step=1)    # the game runs faster through a way from above (comes() in motion.js): so the way down is long
m.defeat(L=66, stag=3)
m.make(dict(clip='idle', frame=0, yaw=24, pitch=-4, zoom=1.10, fov=32))
