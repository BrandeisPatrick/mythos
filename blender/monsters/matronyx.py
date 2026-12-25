"""Matronyx, Keeper of Herself - Puppet deck, medium. A nested doll as a guardian: the strings lift her upper half, and a smaller one looks out."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('matronyx', 'Matronyx, Keeper of Herself', deck='Puppet', attribute='EARTH', type='Warrior', level=5, atk=1900, defense=2600, range='melee', reach=3.4, accent='#ffd98a',
           lore='Whoever breaks her open finds her again, a little smaller and a little more angry. The two that have already climbed out hang on no string.')
LO, HI = 0, 2.6
OUT = [(.0, 0), (.40, .0), (.52, .03), (.66, .25), (.735, .58), (.735, .86), (.70, 1.02), (.60, 1.24), (.485, 1.42), (.462, 1.53), (.505, 1.70), (.500, 1.90), (.40, 2.08), (.20, 2.19), (0, 2.22)]
BELT = 1.02
PATHP = spline(OUT, 6)
def half(lo, hi):
    p = PATHP[(PATHP[:, 1] >= lo - 1e-6) & (PATHP[:, 1] <= hi + 1e-6)]
    r = lambda z: float(np.interp(z, PATHP[8:, 1], PATHP[8:, 0]))
    if lo > .1:
        p = np.vstack([[r(lo), lo], p])
    if hi < 2.1:
        p = np.vstack([p, [r(hi), hi]])
    return p

def doll(main, second, k=1., at=(0, 0, 0), big=False, seam=True):
    """The painter of every one of them, large and small, in the measures of the largest."""
    def fn(t):
        w0 = t.w
        x, y, z = (t.wx - at[0]) / k, (t.wy - at[1]) / k, (t.wz - at[2]) / k
        a = np.arctan2(x, -y)                             # 0 in front
        r = np.interp(z, PATHP[8:, 1], PATHP[8:, 0])
        inside = t.soft((r - .025 - np.hypot(x, y)) * k, .004) * (z > .03)
        u = np.sin(a) * r                                 # as seen from the front
        fr = S(np.cos(a), -.02, .10)
        px = lambda d, s_=None: t.soft(d * k, s_)
        t.paint(main)
        grain(t, 'z', .07 * max(k, .6), NIGHT if main != IVORY else HONEY, .16 if main != IVORY else .4)
        # skirt: lozenges round the lower half, quiet above
        n = 7
        c = a * n / np.pi
        v = (z - .46) / .30
        lz = np.abs(((c + .5) % 1) - .5) * 2 + np.abs(v)
        bd = px(.30 - np.abs(z - .46)) * (1 - inside)
        apron = px((.285 - np.abs(u)) * 1.) * fr * (z < BELT)
        t.paint(second, px((.86 - lz) * .13) * bd * (1 - apron)).paint(GOLD, px((.17 - lz) * .13) * bd * (1 - apron))
        for z0, w_ in ((.075, .06), (.80, .035)):
            g = px(w_ / 2 - np.abs(z - z0))
            t.paint(GOLD, g).raise_(.006, g)
        # the shield before her knees with the sign
        q = np.maximum(np.abs(u) / .285, 0) ** 2.2 + np.where(z > .55, np.maximum((z - .55) / .30, 0) ** 6, ((.55 - z) / .47) ** 2)
        sh = px((1 - q) * .13) * fr * (z < BELT - .03)
        sr = px((1.20 - q) * .13) * fr * (z < BELT - .03) - sh
        t.paint(second if main != WINE else IVORY, sh).paint(GOLD, sr).raise_(.008, np.clip(sh + sr, 0, 1))
        signed(t, u, z, k, (0, .52), .34, sh, WINE if (second if main != WINE else IVORY) != '#97264f' else GOLD)
        # belt with its lock
        b = px(.052 - np.abs(z - BELT))
        t.paint(GOLD, b).raise_(.010, b)
        if seam:
            t.shade(.8, px(.010 - np.abs(z - BELT)), NIGHT)
        lock = px(.085 - np.hypot(u, z - BELT)) * fr
        t.paint(OLD, lock).paint(NIGHT, px(np.maximum(.024 - np.hypot(u, z - BELT - .012), np.minimum(.012 - np.abs(u), .034 - np.abs(z - BELT + .022)))) * fr)
        # crossed forearms in gauntlets
        for sg in (1, -1):
            arm = t._way(u * sg, z, np.array([(.72, 1.30), (.44, 1.17), (.16, 1.20), (-.10, 1.30)]), False, 6)
            s_ = px(.085 - arm[0]) * fr
            t.shade(.55, px(.105 - arm[0]) * fr, NIGHT)
            t.paint(second, s_ * (arm[1] < .52)).paint(IVORY if second != IVORY else '#f7e3bd', s_ * (arm[1] >= .52))
            t.paint(GOLD, s_ * px((.035 - np.abs(arm[1] - .52)) * .8))
            fg = np.abs(((np.where(arm[1] > .82, arm[1], 0) * 18) % 1) - .5)
            t.shade(.5, s_ * (arm[1] > .82) * px((.16 - fg) * .03), UMBER)
        # hood, face, cheeks, long eyes
        f0 = np.hypot(u / .315, (z - 1.79) / .245)
        t.paint(DEEP if main != IVORY else '#a02a52', px((1.62 - f0) * .27) * fr * (z > 1.50))
        t.paint(GOLD, px((1.24 - f0) * .27) * fr).raise_(.008, px((1.24 - f0) * .27) * fr)
        fc = px((1.0 - f0) * .27) * fr
        t.paint(IVORY, fc)
        for sg in (1, -1):
            ey = [(sg * .045, 1.810), (sg * .125, 1.862), (sg * .225, 1.838), (sg * .135, 1.785)]
            e = inside_(t, u, z, ey) * 1.
            t.paint(NIGHT, px(e + .024) * fc)
            t.paint('#ffd25e', px(e - .003) * fc)
            br = t._way(u * sg, z, np.array([(.026, 1.878), (.13, 1.938), (.258, 1.935)]), False, 6)
            t.paint(NIGHT, px(.021 * (1 - .7 * np.abs(br[1] * 2 - 1) ** 2) - br[0]) * fc)
            t.paint(ROSE, px(.048 - np.hypot(u - sg * .205, z - 1.725)) * fc * .85)
        ns = t._way(u, z, np.array([(.012, 1.87), (.020, 1.76), (-.016, 1.735)]), False, 6)
        t.paint(UMBER, px(.007 - ns[0]) * fc * .8)
        t.paint('#8c1d3c', px(inside_(t, u, z, [(-.062, 1.672), (-.02, 1.684), (0, 1.678), (.02, 1.684), (.062, 1.672), (0, 1.640)])) * fc)
        dm = px((.055 - np.abs(u) * .9 - np.abs(z - 2.02) * .75)) * fr
        t.paint(GOLD, px((.080 - np.abs(u) * .9 - np.abs(z - 2.02) * .75)) * fr).paint('#c03a5c', dm)
        if big:                                           # a cloak falls down her back: the sign for the player to see
            back = S(-np.cos(a), -.05, .02)
            signed(t, -np.sin(a) * r, z, k, (0, 1.36), .50, back * (1 - inside), GOLD, .010)
            chips(t, .055, .42, 6, .22, 'z', (z < .8) * (np.abs(u) > .40) * (1 - inside))
        t.paint('#a5305a', inside)
        ic = np.abs(((a * 8 / np.pi) % 1) - .5) * 2
        t.paint('#7d1a42', inside * px((ic - .5) * .13))
        t.shade(.55, inside * S(-z, -1.0, -.1) * (z < BELT), NIGHT)
        shade_all(t, at[2] + LO, at[2] + HI * max(k, .5), .70, NIGHT if main != IVORY else '#8a3a34', .3)
        t.w = w0
    return fn
def inside_(t, x, y, pts):
    q = spline(np.vstack([pts, pts[:1]]), 5)
    d = t._way(x, y, q[:-1], True, 1)[0]
    c = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return np.where(c, d, -d)
def signed(t, u, z, k, at, size, mask, colour, up_=.006):
    c0, h0, w0, n0, px0 = t.col.copy(), t.h.copy(), t.w, t.n, t.px
    t.w = np.stack([u, u * 0, z], 1).astype(np.float32)
    t.n = np.tile(np.array([0, -1., 0], np.float32), (len(u), 1))
    t.px = px0 / k
    sign(t, at, size, colour=colour, raised=up_ * k)
    t.w, t.n, t.px = w0, n0, px0
    q = np.asarray(mask, np.float32)
    t.col = c0 * (1 - q[:, None]) + t.col * q[:, None]
    t.h = h0 * (1 - q) + t.h * q

m.bone('root', (0, 0, 0), (0, 0, .25))
Y0 = .18                                                  # the largest stands a little behind the small ones
m.bone('low', (0, Y0, .02), (0, Y0, .9), 'root')
m.bone('top', (0, Y0, BELT), (0, Y0, 1.9), 'root')
def turned_shell(lo, hi, thick):
    g = lathe_shell(half(lo, hi), thick, 52, 1)
    return g.move(0, Y0, 0)
m.add(turned_shell(-1, BELT, .045).brush(doll(WINE, IVORY, 1, (0, Y0, 0), True)), 'low')
m.add(turned_shell(BELT, 3, .045).brush(doll(WINE, IVORY, 1, (0, Y0, 0), True)), 'top')
m.add(lathe([(.675, BELT - .05), (.675, BELT + .045), (.655, BELT + .045), (.655, BELT - .05)], 52, 1).move(0, Y0, 0).use('bone').brush(wood()), 'low')      # the lip on which the upper half sits
m.add(ball(.075, 18, 12).move(0, Y0, 2.27).use('metal').brush(gilt(0, 2.)), 'top')
# the tall headdress: a half moon of carved wood behind the brow
A = np.linspace(-14, 194, 41)
o = [(.80 * math.cos(math.radians(a)) * (1 + .035 * math.cos(math.radians(a * 12 - 12 * 90))), .72 * math.sin(math.radians(a)) * (1 + .035 * math.cos(math.radians(a * 12 - 12 * 90)))) for a in A]
i_ = [(.44 * math.cos(math.radians(a)), .34 * math.sin(math.radians(a))) for a in np.linspace(194, -14, 21)]
def moon(t):
    x, z = t.x, t.z
    r = np.hypot(x / .80, z / .72)
    a = np.arctan2(z, x)
    t.paint('#7a1a42')
    c = np.abs(((a * 12 / np.pi) % 1) - .5) * 2
    lz = c + np.abs(r - .76) / .13
    t.paint(IVORY, t.soft((.92 - lz) * .10)).paint(GOLD, t.soft((.26 - lz) * .10))
    for q, w in ((.95, .075), (.595, .045)):
        g = t.soft((w / 2 - np.abs(r - q)) * .76)
        g = np.maximum(g, t.soft((r - .925) * .76)) if q > .9 else g
        t.paint(GOLD, g).raise_(.008, g)
    t.shade(.4, t.hollow, NIGHT)
mo = extrude(o + i_, .07, .016, sharp=60).use('bone')
mo.p0 = mo.v.copy()
m.add(mo.rot(-8).move(0, Y0 + .06, 1.90).brush(moon), 'top')
for sg in (1, -1):                                         # her eyes are lit
    e = plate([(sg * a_, b_) for a_, b_ in ((-.088, -.012), (.0, .030), (.092, .010), (.004, -.030))], .012, .008, 3, 4)
    m.add(e.rot(-2, 0, sg * 17).move(sg * .133, Y0 - .487, 1.826).paint(LAMP).use(STRING), 'top')
FAM = {'two': (.655, (0, Y0, .10), IVORY, '#97264f'), 'three': (.42, (.80, -.52, .0), WINE, IVORY), 'four': (.29, (-.70, -.66, .0), IVORY, '#97264f')}
for n, (k, at, c1, c2) in FAM.items():
    m.bone(n, at, (at[0], at[1], at[2] + k), 'root')
    g = lathe(PATHP[::2] if k > .5 else PATHP[::3], 40 if k > .5 else 30, 1, sharp=180).scale(k).move(*at).use('bone')
    m.add(g.brush(doll(c1, c2, k, at, False)), n)
    m.add(ball(.078 * k, 14, 9).move(at[0], at[1], at[2] + 2.265 * k).use('metal').brush(gilt(-1, 1)), n)

# ---- stage
C0 = np.array([0, Y0, 2.96])
LIFT = .60
ends = cross_piece(m, C0, .95, .030)
m.solid('low', 8, (1.4, 1.4, 1), (0, Y0, .5), [], 0, fixed=True)
ring_ = lambda r, z, n=10, c=(0, Y0): [(c[0] + r * math.cos(q), c[1] + r * math.sin(q), z) for q in np.arange(n) * 2 * np.pi / n]
m.solid('top', 2.4, (1.3, 1.1, 1.3), (0, Y0, 1.62), ring_(.70, BELT, 12) + ring_(.50, 1.75, 8) + [(0, Y0, 2.33), (.74, Y0 + .07, 2.05), (-.74, Y0 + .07, 2.05), (0, Y0 + .10, 2.6)], 0)
for n, (k, at, _, _) in FAM.items():
    b = m.solid(n, 3 * k ** 2, (1.2 * k, 1.2 * k, 2.2 * k), (at[0], at[1], at[2] + .85 * k), ring_(.5 * k, at[2], 8, at) + ring_(.735 * k, at[2] + .72 * k, 10, at) + ring_(.5 * k, at[2] + 1.8 * k, 8, at) + [(at[0], at[1], at[2] + 2.3 * k)], 0, fixed=True)
for q, sg, e in (('.L', 1, 2), ('.R', -1, 3)):
    m.thread('top' + q, 'top', (sg * .60, Y0 + .04, 2.40), 'cross', ends[e], r=.017, bead=.036)
m.thread('front', 'top', (0, Y0 - .42, 2.02), 'cross', C0 - (0, .30, 0), show=False)
# the two that have come out of her hang on no string

m.bone('fx_ring', (0, -3.1, 0), (0, -3.1, .3), 'root')
m.bone('fx_ring2', (-.2, -3.6, 0), (-.2, -3.6, .3), 'root')
m.add(ripple(1.0, .2), 'fx_ring')
m.add(ripple(.6, .16, GOLD).move(0, -.5, 0), 'fx_ring2')
m.bone('fx_arc', (0, -1.6, 1.4), (0, -1.6, 1.8), 'root')
m.add(sweep_arc(1.05, 1.42, 24, 156, LAMP, .6).rot(0, 0, 90).move(0, -1.5, .35), 'fx_arc')
drapes(m, 2.5, 2.4, -1.25, .05, n=4)

TOP = dict(loc=(0, .10, LIFT), rot=(-15, 0, 0))
def crossm(loc={}, rot={}):
    """The cross stands higher and a little further back than in the drawing, so that she is open."""
    l = {0: (0, 0, 0), **loc}
    r = {0: (0, 0, 0), **rot}
    return dict(loc={f: tuple(np.array(v) + (0, .20, LIFT)) for f, v in l.items()}, rot={f: tuple(np.array(v) + (-14, 0, 0)) for f, v in r.items()})
m.stance({})
bob = lambda h, L, n, ph=0: {int(f): (0, 0, h * abs(math.sin(math.pi * n * f / L + ph))) for f in range(0, L + 1, 4)}
m.hang(200, move={'cross': crossm()})
L = 108
m.act('idle', L, move={'cross': crossm({27: (.05, 0, .03), 54: (0, 0, 0), 81: (-.05, 0, .03), L: (0, 0, 0)}, {27: (2, 4, 6), 54: (0, 0, 0), 81: (2, -4, -6), L: (0, 0, 0)}),
                       'two': dict(loc={0: (0, 0, 0), 30: (0, 0, .07), 50: (0, 0, .07), 70: (0, 0, .0), L: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (0, 0, 26), 46: (0, 0, 26), 66: (0, 0, -26), 88: (0, 0, -26), L: (0, 0, 0)}),
                       'three': dict(loc={0: (0, 0, 0), 10: (0, 0, 0), 15: (0, 0, .10), 20: (0, 0, 0), L: (0, 0, 0)}, rot={0: (0, 0, 0), 10: (0, 0, 0), 15: (0, 6, -14), 20: (0, 0, -20), 74: (0, 0, -20), 80: (0, -6, -8), 86: (0, 0, 0), L: (0, 0, 0)}),
                       'four': dict(loc={0: (0, 0, 0), 56: (0, 0, 0), 61: (0, 0, .13), 66: (0, 0, 0), 71: (0, 0, .09), 76: (0, 0, 0), L: (0, 0, 0)}, rot={0: (0, 0, 0), 56: (0, 0, 0), 61: (0, -7, 12), 66: (0, 0, 20), 96: (0, 0, 20), L: (0, 0, 0)})}, loop=True)
m.act('attack', 78, move={'cross': crossm({9: (0, .14, -.42), 14: (0, .16, -.46), 19: (0, .20, .55), 30: (0, .20, .60), 44: (0, .10, .30), 60: (0, 0, .02), 68: (0, 0, 0)}, {14: (0, 0, 0), 20: (-14, 0, 0), 40: (-6, 0, 0), 60: (0, 0, 0)}),
      'low': dict(loc={0: (0, 0, 0), 14: (0, .06, 0), 20: (0, .10, 0), 44: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (0, 0, 0), 20: (-6, 0, 0), 30: (2, 0, 0), 38: (0, 0, 0)}),
      'two': dict(loc={0: (0, 0, 0), 14: (0, 0, -.06), 19: (0, -.55, 1.25), 24: (0, -1.95, 1.10), 28: (0, -2.95, -.10), 40: (0, -2.95, -.10), 47: (0, -1.95, .75), 54: (0, -.75, 1.25), 61: (0, 0, .25), 65: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (0, 0, 0), 20: (22, 0, 0), 25: (30, 0, 0), 28: (10, 0, 0), 32: (0, 0, 0), 47: (-14, 0, 0), 56: (-8, 0, 0), 64: (0, 0, 0)}),
      'three': dict(loc={0: (0, 0, 0), 15: (0, .04, 0), 20: (-.15, -.70, .85), 26: (-.10, -2.0, .75), 31: (-.05, -2.75, 0), 41: (-.05, -2.75, 0), 47: (-.05, -1.7, .70), 55: (0, 0, 0), 58: (0, 0, .06), 61: (0, 0, 0)}, rot={0: (0, 0, 0), 22: (26, 0, 0), 31: (0, 0, 0), 47: (-16, 0, 0), 55: (0, 0, 0)}),
      'four': dict(loc={0: (0, 0, 0), 18: (0, .04, 0), 24: (.15, -.90, 1.0), 30: (.12, -2.3, .85), 35: (.10, -3.0, 0), 38: (.10, -3.0, .10), 41: (.10, -3.0, 0), 49: (.05, -1.7, .85), 58: (0, 0, 0), 61: (0, 0, .08), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 26: (28, 0, 0), 35: (0, 0, 0), 49: (-18, 0, 0), 58: (0, 0, 0)})},
      carry=('cross', {0: .4}), fx=[dict(bone='fx_arc', start=18, peak=26, hold=28, end=40), dict(bone='fx_ring', start=27, peak=35, hold=36, end=47), dict(bone='fx_ring2', start=34, peak=41, hold=42, end=52)], hit=28)
DN = (0, -.20, -LIFT)
m.act('defend', 72, move={'cross': crossm({7: (0, .05, .30), 13: (0, .05, .30), 20: DN, 50: DN, 57: (0, 0, .20), 66: (0, 0, 0)}, {7: (-8, 0, 0), 20: (14, 0, 0), 50: (14, 0, 0), 60: (0, 0, 0)}),
      'two': dict(loc={0: (0, 0, 0), 8: (0, 0, -.06), 50: (0, 0, -.06), 60: (0, 0, 0)}),
      'low': dict(rot={0: (0, 0, 0), 20: (0, 0, 0), 23: (3, 0, 0), 27: (-1, 0, 0), 31: (0, 0, 0)}),
      'three': dict(loc={0: (0, 0, 0), 7: (-.35, .15, 1.45), 12: (-.80, .72, .90), 52: (-.80, .72, .90), 57: (-.35, .15, 1.45), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 7: (-20, -20, 0), 14: (0, 0, 0), 57: (10, 10, 0), 64: (0, 0, 0)}),
      'four': dict(loc={0: (0, 0, 0), 2: (0, 0, 0), 9: (.35, .15, 1.65), 14: (.70, .84, .95), 53: (.70, .84, .95), 58: (.35, .15, 1.65), 66: (0, 0, 0)}, rot={0: (0, 0, 0), 9: (-20, 20, 0), 16: (0, 0, 0), 58: (10, -10, 0), 66: (0, 0, 0)})},
      size={n: {0: (1, 1, 1), 8: (1, 1, 1), 14: (.25, .25, .25), 50: (.25, .25, .25), 56: (1, 1, 1)} for n in ('three', 'four')}, carry=('cross', {0: .3}), bones=lambda f: draw_drapes(f, (12, 21), (48, 58)), guard=(21, 48))
UP = 2.5
m.act('summon', 74, move={'cross': crossm({0: (0, -.20, UP - LIFT), 20: (0, -.20, -LIFT), 30: (0, -.20, -LIFT), 40: (0, .05, .28), 50: (0, 0, -.02), 60: (0, 0, 0)}, {0: (14, 0, 0), 30: (14, 0, 0), 41: (-8, 0, 0), 54: (0, 0, 0)}),
      'low': dict(loc={0: (0, 0, UP), 20: (0, 0, 0), 24: (0, 0, .05), 28: (0, 0, 0)}, rot={0: (0, 0, 70), 20: (0, 0, 0)}), 'two': dict(loc={0: (0, 0, UP), 20: (0, 0, 0), 34: (0, 0, 0), 42: (0, 0, .24), 52: (0, 0, 0)}, rot={0: (0, 0, 70), 20: (0, 0, 0), 34: (0, 0, -50), 44: (0, 0, 14), 56: (0, 0, 0)}),
      'three': dict(loc={0: (-.80, .72, UP + .3), 20: (-.80, .72, .5), 36: (-.80, .72, .5), 44: (-.40, .25, 1.55), 52: (0, 0, 0), 55: (0, 0, .08), 58: (0, 0, 0)}, rot={0: (0, 0, 0), 36: (0, 0, 0), 45: (20, 14, 0), 52: (0, 0, 0)}),
      'four': dict(loc={0: (.70, .84, UP + .3), 20: (.70, .84, .5), 40: (.70, .84, .5), 48: (.35, .30, 1.7), 57: (0, 0, 0), 60: (0, 0, .08), 63: (0, 0, 0)}, rot={0: (0, 0, 0), 40: (0, 0, 0), 49: (20, -14, 0), 57: (0, 0, 0)})},
      size={n: {0: (.2, .2, .2), 38: (.2, .2, .2), 46: (1, 1, 1)} for n in ('three', 'four')}, carry=('cross', {0: .9, 24: .3}), limp=30)
m.act('hit', 42, move={'cross': crossm({5: (0, .22, .05), 14: (0, .10, -.14), 28: (0, 0, 0)}, {5: (-10, 8, 10), 14: (6, -6, 0), 28: (0, 0, 0)}), 'low': dict(rot={0: (0, 0, 0), 4: (-9, 0, 0), 10: (5, 0, 0), 16: (-2, 0, 0), 22: (0, 0, 0)}, loc={0: (0, 0, 0), 4: (0, .10, .03), 26: (0, 0, 0)}),
      'two': dict(rot={0: (0, 0, 0), 5: (-10, 8, 0), 12: (6, -6, 0), 20: (0, 0, 0)}, loc={0: (0, 0, 0), 5: (0, .08, -.05), 24: (0, 0, 0)}), 'three': dict(rot={0: (0, 0, 0), 6: (-20, 10, 0), 13: (13, -6, 0), 20: (-6, 0, 0), 26: (0, 0, 0)}, loc={0: (0, 0, 0), 6: (0, .06, .04), 26: (0, 0, 0)}),
      'four': dict(rot={0: (0, 0, 0), 7: (-26, -12, 0), 14: (17, 6, 0), 22: (-7, 0, 0), 28: (0, 0, 0)}, loc={0: (0, 0, 0), 7: (0, .06, .05), 26: (0, 0, 0)})}, push={'top': {0: (0, 0, 0), 1: (10, 40, 10), 4: (0, 0, 0)}})
m.act('defeat', 92, move={'cross': crossm({10: (0, 0, .10), 26: (0, 0, .06)}, {10: (0, 8, 0), 26: (0, -6, 0)}), 'low': dict(rot={0: (0, 0, 0), 26: (0, 0, 0), 30: (4, 4, 0), 36: (-2, -2, 0), 42: (0, 0, 0)}), 'two': dict(loc={0: (0, 0, 0), 20: (0, 0, 0), 26: (0, 0, -.05)})},
      cut={'top.L': 13, 'top.R': 19, 'front': 16}, free={'three': 7, 'four': 10, 'cross': 32, 'two': 60}, push={'three': {0: (0, 0, 0), 7: (22, -8, 0), 11: (0, 0, 0)}, 'four': {0: (0, 0, 0), 10: (-20, -12, 0), 14: (0, 0, 0)}, 'top': {0: (0, 0, 0), 16: (0, 0, 0), 18: (0, 9, 0), 26: (0, 0, 0)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=36, yaw=20, pitch=6, zoom=1.05), soft=0)
