"""Chaptelain, Knight of the Opening Page: a suit of armour folded from paper, and nobody in it. It kneels on one great leaf, holds a lance three times as long as itself
is wide, and light falls out of the only slit in its helm. A mantle of pages lies behind it on the floor (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('chaptelain', 'Chaptelain, Knight of the Opening Page', attribute='LIGHT', type='Warrior', level=4, atk=1600, defense=1700, range='melee', reach=3.8, role='small', accent='#ffe08e',
         lore='There was never anyone inside. The page was folded once, then forty times more, and when the last crease was pressed flat the armour went down on one knee, as armour does when it has finally been given an order.')
m.budget = 45000
V0_, V1_, V2_, V3_, V4_ = '#120a26', '#27144f', '#452788', '#7549bd', '#a884e6'
LY = .05                                                                    # the leaf it kneels on
HIP, CH, NK, HB = A(0, .10, .84), A(0, .02, 1.22), A(0, -.05, 1.60), A(0, -.10, 1.80)
LEG = {'.L': (A(.17, .08, .84), A(.26, -.50, .94), A(.27, -.42, .20), A(.28, -.74, .10)), '.R': (A(-.17, .12, .82), A(-.26, -.10, .24), A(-.27, .54, .20), A(-.28, .74, .10))}
ARM = {'.L': (A(.37, .0, 1.50), A(.56, -.14, 1.20), A(.33, -.50, 1.14)), '.R': (A(-.37, .0, 1.50), A(-.66, .22, 1.26), A(-.56, -.16, 1.12))}
LD = unit(A(0, -.66, .75)); LG = ARM['.R'][2] + A(-.02, -.07, -.02)                  # the lance: direction, and where the hand holds it
m.bone('leaf', (0, 0, 0), (0, 0, .2), 'root')
m.bone('suit', (0, 0, LY), (0, 0, LY + .3), 'root')
m.bone('hips', HIP, CH, 'suit'); m.bone('chest', CH, NK, 'hips'); m.bone('head', NK, HB + UP * .2, 'chest')
for s in ('.L', '.R'):
    a, b, c, d = LEG[s]
    m.bone('thigh' + s, a, b, 'hips'); m.bone('shin' + s, b, c, 'thigh' + s); m.bone('foot' + s, c, d, 'shin' + s)
    a, b, c = ARM[s]
    m.bone('upper' + s, a, b, 'chest'); m.bone('fore' + s, b, c, 'upper' + s); m.bone('hand' + s, c, c + unit(c - b) * .15, 'fore' + s)
m.bone('lance', LG, LG + LD * .5, 'suit')


# ---------------------------------------------------------------- paper that has been folded: plain faces, each a tone of its own, a gilt edge at the end of every plate
def plate_(c=(V1_, V2_, V3_), ends=(1, 1), n=6, mark=False):
    def fn(t):
        L = t.z.max(); v = t.z / L; a = np.arctan2(t.x, t.y); f = np.floor((a / (2 * pi) * n)) % 2
        t.paint(t.ramp(v, [(0, c[0]), (.5, c[1]), (1, c[2])])).shade(.42, t.hollow, V0_).shade(.20, f, V0_).light(.10, 1 - f, '#d8c0ff')
        if ends[0]:
            gilt(t, t.soft(.030 - t.z))
        if ends[1]:
            gilt(t, t.soft(t.z - L + .030))
        x = (a / (2 * pi) * n) % 1; r = np.hypot(t.x, t.y)
        t.paint(V4_, t.soft(.008 - np.minimum(x, 1 - x) * 2 * pi / n * r) * .7)     # the creases, worn pale
    return fn


def fold_tube(P, R, bone_, art, n=6, up=(0, 1, 0), sharp=14):
    g = tube(P, R, n, 1, cap='flat', up=up, sharp=sharp).use('cloth')
    m.add(g.brush(art), bone_)
    return g


def kite(o, d, nrm, L, W, bone_, c=(V1_, V2_, V3_), ridge=.09, wide=.42, back=.02, leafy=False):
    """One folded plate: a long kite with a ridge down its middle. o root, d where it points, nrm its outer side."""
    d = unit(d); nrm = unit(np.asarray(nrm, float) - d * (d @ np.asarray(nrm, float))); s = np.cross(d, nrm)
    pt = lambda x, y, z: np.asarray(o, float) + s * x * W + nrm * y * L + d * z * L
    top = [pt(0, ridge * .5, 0), pt(-.24, 0, 0), pt(-.5, 0, wide), pt(0, -ridge * .4, 1), pt(.5, 0, wide), pt(.24, 0, 0), pt(0, ridge, wide)]
    bot = [p - nrm * (back + .01 * (i == 6)) for i, p in enumerate(top)]
    F = [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)]
    fl = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
    V_ = np.array(top + bot)
    g = Geo(V_, F + [tuple(i + 7 for i in f[::-1]) for f in F] + [(a, a + 7, b + 7, b) for a, b in fl], mat='cloth', sharp=14)
    if g.normals()[6] @ nrm < 0:
        g.f = [f[::-1] for f in g.f]
    q = [(0, 0), (-.24, 0), (-.5, wide), (0, 1), (.5, wide), (.24, 0), (0, wide)]
    g.p0 = np.array([(x * W, i, z * L) for i in (0, 1) for x, z in q])

    def fn(t):
        z = t.z / L; w = np.interp(z, [0, wide, 1], [.24, .5, 0]) * W; e = w - np.abs(t.x); out = t.y < .5
        if leafy:
            leaf_(t, .4 + .6 * z); script(t, t.x, -t.z, out * t.soft(e - .06) * (z > .12) * (z < .8), .085, .7, 3)
        else:
            t.paint(t.ramp(z, [(0, c[0]), (.5, c[1]), (1, c[2])]))
        t.shade(.24, (t.x > 0) * out, V0_).shade(.35, t.hollow, V0_); t.paint(V1_ if not leafy else C1, 1.0 * ~out)
        gilt(t, t.soft(.020 + .012 * W - e * .8) * out); t.paint(V4_, t.soft(.007 - np.abs(t.x)) * out * .8)
    m.add(g.brush(fn), bone_)


# legs and feet
for s, q in (('.L', 1), ('.R', -1)):
    h, k, a, t_ = LEG[s]
    fold_tube([h, h + (k - h) * .30, k - (k - h) * .10], [.135, .170, .118], 'thigh' + s, plate_(), up=(1, 0, 0))
    fold_tube([k + (a - k) * .04, k + (a - k) * .34, a + (a - k) * .02], [.118, .150, .088], 'shin' + s, plate_((V3_, V2_, V1_)), up=(1, 0, 0))
    kd = unit(unit(k - h) + unit(k - a)); m_ = unit(np.cross(k - h, a - k))
    kite(k + kd * .06 - unit(a - k) * .16, unit(a - k) + kd * .16, kd, .46, .30, 'shin' + s, (V2_, V3_, V4_), .10, .36)
    f = unit((t_ - a) * [1, 1, 0])
    fold_tube([a - f * .07 + UP * .02, a + f * .10 - UP * .03, a + f * .26 - UP * (.075 if s == '.L' else .06), a + f * .44 - UP * (.115 if s == '.L' else .08)], [(.095, .10), (.105, .09), (.085, .055), (.010, .010)], 'foot' + s, plate_((V1_, V2_, V3_), (1, 0)), up=(0, 0, 1))
# trunk
fold_tube([A(0, .11, .76), A(0, .10, .90), A(0, .07, 1.02)], [(.225, .185), (.215, .17), (.165, .135)], 'hips', plate_((V1_, V1_, V2_), (0, 0), 8), 8, (0, -1, 0))
SEC = [(sin(a), cos(a)) for a in np.arange(8) * pi / 4 + pi / 8]


def cuirass(t):
    plate_((V1_, V2_, V3_), (1, 1), 8)(t)
    star_sign(t, t.wx, t.wz - 1.33, .135, (t.n[:, 1] < -.2) * 1.0)


g = tube([A(0, .06, 1.00), A(0, .02, 1.16), A(0, -.03, 1.38), A(0, -.03, 1.52), A(0, -.05, 1.62)], [(.175, .145), (.225, .180), (.345, .225), (.315, .185), (.125, .115)], 8, 1, cap='flat', up=(0, -1, 0), sharp=14).use('cloth')
m.add(g.brush(cuirass), 'chest')
for i, a in enumerate((0, 58, -58, 122, -122)):                              # the skirt: folded leaves, print turned outwards on every second one
    r = math.radians(a); n = A(sin(r), -cos(r), 0)
    kite(A(0, .10, .92) + n * [.19, .155, 1], n * (.62 if abs(a) < 90 else .50) + A(0, 0, -1), n + UP * .4, .56 if a else .62, .36, 'hips', (V1_, V2_, V3_), .07, .45, leafy=(a != 0 and abs(a) < 90))
# shoulders: two wings of paper on each side, sweeping up and back
for s, q in (('.L', 1), ('.R', -1)):
    S0 = ARM[s][0]
    kite(S0 + A(-q * .13, .0, .06), A(q * 1, .30, .52), A(-q * .35, -.55, .9), .78, .50, 'chest', (V2_, V3_, V4_), .10, .40)
    kite(S0 + A(-q * .04, .0, -.05), A(q * .80, .12, -.62), A(q * .5, -.55, .55), .46, .32, 'upper' + s, (V1_, V1_, V2_), .10, .42)
    a, b, c = ARM[s]
    fold_tube([a + (b - a) * .10, a + (b - a) * .55, b - (b - a) * .02], [.085, .100, .072], 'upper' + s, plate_((V1_, V2_, V2_)))
    fold_tube([b + (c - b) * .02, b + (c - b) * .40, c - (c - b) * .06], [.074, .112, .078], 'fore' + s, plate_((V3_, V2_, V1_)))
    e = unit(unit(b - a) + unit(b - c)); kite(b + e * .04 + unit(c - b) * .12, -unit(c - b) + e * .35, e, .34, .20, 'fore' + s, (V2_, V3_, V4_), .10, .36)
    d = unit(c - b) if s == '.R' else unit(A(-.05, -.7, -.62))
    fold_tube([c - d * .07, c + d * .04, c + d * .15, c + d * (.17 if s == '.R' else .27)], [(.068, .062), (.090, .075), (.082, .070), (.040, .040)], 'hand' + s, plate_((V1_, V2_, V3_), (1, 0)))
# ---------------------------------------------------------------- the helm: two sheets that do not quite meet, light in between
HP = dict(f1=(.020, -.215, -.19), f2=(.024, -.255, .06), f3=(.020, -.150, .30), ap=(0, .03, .47), tm=(.180, -.02, .08), ck=(.150, -.02, -.19), bt=(0, .20, .14), bk=(.085, .16, -.18), nt=(0, .19, -.19), hi=(.095, .03, .30))
HF = ['f1 f2 ck', 'f2 tm ck', 'f2 f3 hi', 'f2 hi tm', 'f3 ap hi', 'hi ap bt', 'hi bt tm', 'tm bt bk', 'tm bk ck', "bt nt bk"]
Rh = np.array(Euler((math.radians(13), 0, 0)).to_matrix())
g = poly(HP, HF); g.p0 = g.v.copy(); g.sharp = 14


def helm(t):
    x, y, z = np.abs(t.x), t.y, t.z
    t.paint(t.ramp(z, [(-.19, V2_), (.08, V3_), (.45, '#c2a4f2')])).shade(.38, t.hollow, V0_).shade(.16, (t.x > 0) * 1.0, V0_)
    fr_ = t.soft(-y - .06)
    gilt(t, t.soft(.050 - x) * fr_ * (z < .32)); gilt(t, t.soft(-.155 - z)); gilt(t, t.band(z - .06 + .5 * (y + .25), .0, .022) * smoothstep(np.abs(t.n[:, 0]), .1, .3) * (y < -.02))
    for i in range(4):                                                       # breaths, cut with a knife
        t.paint(V0_, t.soft(.009 - np.abs(z + .035 + .035 * i + .35 * (x - .10))) * t.soft(.030 - np.abs(x - .095)) * fr_)


g.v = g.v @ Rh.T
m.add(g.move(*HB).brush(helm), 'head')
g = block((.10, .05, .46), bevel=.01, seg=1).move(0, -.170, .04).use('glow:#ffe08a'); g.v = g.v @ Rh.T
m.add(g.move(*HB).brush(lambda t: t.paint(t.ramp(t.wz, [(1.62, '#ffb84a'), (1.84, '#fff6cc'), (2.0, '#ffc85a')]))), 'head')
fold_tube([HB + A(0, .02, -.30), HB + A(0, .0, -.12)], [.10, .115], 'head', plate_((V0_, V0_, V1_), (0, 0)), 8)
for i, (a, L) in enumerate(((26, 1.05),)):                                     # the crest: one long page that sweeps back from the peak
    r = math.radians(a)
    kite(HB + Rh @ A(0, .04 + .05 * i, .40 - .10 * i), A(0, cos(r), sin(r)), A(0, -sin(r), cos(r)), L, .24, 'head', (V2_, V3_, V4_), .05, .42, .018)

# ---------------------------------------------------------------- the lance
g = tube([LG - LD * 1.32, LG - LD * .30, LG + LD * .30, LG + LD * 2.05], [.030, .040, .040, .026], 8, 3, sharp=40).use('cloth')


def shaft(t):
    a = np.arctan2(t.x, t.y) / (2 * pi); y = (t.z / .42 + a) % 1
    t.paint(t.ramp(t.z / 3.9, [(0, V1_), (1, V3_)])); t.paint(C1, t.soft((.5 - np.abs(y - .5) - .24) * .42)); gilt(t, t.band(np.abs(y - .5) * .42, .26 * .42, .020))


m.add(g.brush(shaft), 'lance')
g = tube([LG + LD * .16, LG + LD * .22, LG + LD * .66], [.17, .185, .036], 8, 1, cap='flat', sharp=14).use('cloth'); m.add(g.brush(plate_((V1_, V2_, V3_), (1, 1), 8)), 'lance')
g = tube([LG + LD * 1.92, LG + LD * 2.10, LG + LD * 2.92], [(.030, .030), (.105, .045), (.003, .003)], 4, 1, sharp=20).use('metal')
m.add(g.brush(lambda t: (gilt(t, 1 + 0 * t.x, 0), t.light(.5, smoothstep(t.z, .5, 1.0)))), 'lance')
RP = spline(np.array([LG + LD * 1.86, LG + LD * 1.80 + A(-.04, .18, -.10), LG + LD * 1.70 + A(-.16, .42, -.12), LG + LD * 1.62 + A(-.06, .68, -.26), LG + LD * 1.5 + A(-.18, .92, -.30)]), 6)
rb = m.chain('rib', [RP[k] for k in (0, 6, 12, 18, 24)], 'lance')
g = sweep(RP, A(1, .2, .4), .075 * np.interp(np.linspace(0, 1, len(RP)), [0, .1, .9, 1], [.35, 1, 1, .05]), .008, 0, 8).use('cloth')
m.add(chain_w(m, g, rb, g.t * 4).brush(lambda t: (t.paint(t.ramp(t.z / t.z.max(), [(0, '#7a1a34'), (.3, R1), (1, '#e0485a')])), gilt(t, t.band(np.abs(t.x), .060, .012)))))

# ---------------------------------------------------------------- the mantle: one pleated sheet, night outside, print inside
CL = spline(np.array([(.12, 1.54), (.30, 1.36), (.50, .98), (.74, .52), (1.04, .17), (1.40, .10), (1.72, .085)]), 5); cv = np.linspace(0, 1, len(CL))
cp = m.chain('cape', [A(0, np.interp(v, cv, CL[:, 0]), np.interp(v, cv, CL[:, 1])) for v in (0, .25, .5, .75, 1.0)], 'chest')
NPL = 9


def mantle(u, v):
    x = (u + 1) / 2 * NPL; zig = np.abs(x % 1 - .5) * 2 - .5
    end = 1 - .17 * np.abs((x % 1) - .5) * 2
    k = v * end
    y, z = np.interp(k, cv, CL[:, 0]), np.interp(k, cv, CL[:, 1])
    w = np.interp(k, [0, .12, .45, 1], [.32, .50, .92, 1.62])
    amp = np.interp(k, [0, .3, .6, 1], [.02, .07, .10, .045])
    ty, tz = np.interp(k, cv, np.gradient(CL[:, 0], cv)), np.interp(k, cv, np.gradient(CL[:, 1], cv)); n = np.hypot(ty, tz)
    return np.stack([u * w, y - tz / n * zig * amp - .30 * u ** 2 * np.interp(k, [0, .5, 1], [.3, 1, .7]), np.maximum(z + ty / n * zig * amp + .02, .075)], -1)


uu, vv = np.linspace(-1, 1, NPL * 4 + 1), 26
g = cloth(mantle, NPL * 4 + 1, vv, .014, (1.9, 2.2)); g.sharp = 16


def mant(t):
    v = t.z / 2.2; x = (t.x / 1.9 + .5) * NPL; f = x % 1; c = np.floor(x)
    out = (t.y > .5) if OUT else (t.y < .5)
    t.paint(t.ramp(v, [(0, V1_), (.5, V2_), (1, V3_)])).shade(.40, t.hollow, V0_).shade(.22, f > .5, V0_)
    chart(t, t.x * 1.15, t.z - 1.05, .56, 1.0 * out, A1, 9, 13, 1.0); star_sign(t, t.x * 1.15, t.z - 1.05, .26, 1.0 * out)
    inn = 1.0 * ~out
    t.paint(t.ramp(v, [(0, C0), (1, C2)]), inn); script(t, t.x, -t.z, inn * (v > .1) * (v < .8), .10, .6, 8)
    e = (1 - v) * 2.2
    pg = smoothstep(v, .80, .82) * out; t.paint(C1, pg * .0); gilt(t, t.band(e, .035, .045)); gilt(t, t.band(e, .16, .014) * out)
    t.paint(V4_, t.soft(.006 - np.abs(((f + .25) % .5) - .25) * 1.9 / NPL) * .55 * out)


nn = g.normals(); OUT = bool(nn[len(nn) * 3 // 4 - 8][1] + nn[len(nn) * 3 // 4 - 8][2] > 0)
m.add(chain_w(m, g, ['chest', *cp], np.interp(g.V, [0, .06, 1], [.4, 1, 5])).brush(mant))
# ---------------------------------------------------------------- the leaf on the floor
LW, LH = 1.12, 1.20


def leaf_floor(u, v):
    w = v * 2 - 1; c = np.clip(np.abs(u) + np.abs(w) - 1.42, 0, 1)
    return np.stack([u * LW - np.sign(u) * c * .30, -w * LH + .05 + np.sign(w) * c * .30, .020 + 0.52 * c ** 1.4 * (1 + .35 * u * w) + .008 * sin(5 * u + 3 * w)], -1)


g = cloth(leaf_floor, 41, 41, .018, (2 * LW, 2 * LH))


def floorp(t):
    x, z = t.x, LH - t.z; r = np.hypot(x, z)
    leaf_(t, .75 + .25 * np.cos(r))
    e = np.minimum(LW - np.abs(x), LH - np.abs(z))
    script(t, x, z, t.soft(r - 1.02) * t.soft(e - .16), .105, .75, 6)
    for a, w in ((.96, .034), (.88, .012), (.60, .016)):
        t.paint(D1, t.band(r, a, w))
    chart(t, x, z, .86, t.soft(.88 - r), D1, 12, 15, .75)
    gilt(t, t.band(e, .075, .026)); gilt(t, t.band(e, .035, .010))
    initial(t, x, z, -.93, 1.0, .26)
    t.paint(t.ramp(r, [(0, '#ffe9a8'), (.7, C1)]), smoothstep(r, .75, .1) * .7)


m.add(g.brush(floorp), 'leaf')

# ---------------------------------------------------------------- effects
HIT = 32
TIP = LG + LD * 2.9
END = A(0, -3.3, 1.2)
fx_star(m, 'fx_star', END, A(0, .9, .3), .95, .95); fx_ring(m, 'fx_ring', END, A(0, 1, .1), 1.0, .16, (A2, D2), .8)
LV = [fx_leaf(m, f'fx_leaf{i}', END, .24, .8) for i in range(6)]
fx_star(m, 'fx_ward', A(0, -1.15, 1.25), A(0, -1, .12), 1.2, .75); fx_ring(m, 'fx_pool', (0, .05, .07), UP, 1.5, .2, (A2, D2), .7)

# ---------------------------------------------------------------- moves
legs = {'L': ('thigh.L', 'shin.L', 'foot.L', LEG['.L'][2]), 'R': ('thigh.R', 'shin.R', 'foot.R', LEG['.R'][2])}
feet = leg_ik(m, legs, {'L': (.10, -1, .55), 'R': (-.10, -1, -.75)})
WL0, G2 = ARM['.L'][2], LG - LD * .42


def live(L, off=None, both_=None):
    """Planted feet; the right hand is where the lance is; the left one rests on the knee, or takes the lance as well (both_: {frame: 0..1})."""
    ft = feet(L, off); x = sorted(both_ or {0: 0, L: 0}); B_ = pchip(x, [(both_ or {0: 0, L: 0})[k] for k in x], np.arange(L + 1))

    def go(a, f):
        ft(a, f)
        a.reach('upper.R', 'fore.R', 'hand.R', a.at('lance', Vector(LG + (ARM['.R'][2] - LG))), a.d('chest').to_quaternion() @ Vector((-.7, 1, .05)))
        k = float(B_[f]); p = a.at('shin.L', Vector(WL0)); q = a.at('lance', Vector(G2 + A(.05, .04, .05)))
        a.reach('upper.L', 'fore.L', 'hand.L', p.lerp(q, k), a.d('chest').to_quaternion() @ Vector((1, .25 + .3 * k, -.45)))
    return go


m.stance({})
SOFT = [dict(bones=cp[1:3], w=.3, gain=.4, amp=.8, most=10), dict(bones=rb, w=.34, gain=.8, amp=6, phase=.4, most=40)]


def P_(y=0, z=0, lean=0, ch=0, hd=0, turn_=0, ly=0, lz=0, lx=0, la=0, lyaw=0):
    return {'hips': dict(loc=(0, y, z), rot=(lean, 0, turn_)), 'chest': (ch, 0, turn_ * .6), 'head': (hd, 0, -turn_), 'lance': dict(loc=(lx, ly, lz), rot=(la, 0, lyaw)), 'cape1': (-(lean + ch) * .5, 0, 0)}


m.move('idle', 96, {0: P_(), 48: P_(0, .025, -2, -3, -5, 2, 0, .012, 0, -1.2), 96: P_()}, live(96), SOFT, loop=True, step=3)
K = {0: P_(), 13: P_(.20, .10, -8, -8, -8, -14, .42, .02, 0, 16), 20: P_(.24, .12, -9, -9, -8, -18, .56, .04, 0, 34), 27: P_(-.52, .22, 14, 8, -20, 12, -.72, .10, .16, 45), 32: P_(-.60, .22, 16, 9, -22, 14, -.86, .10, .18, 46),
     42: P_(-.52, .20, 13, 7, -18, 10, -.74, .10, .14, 44), 56: P_(-.10, .08, 2, 0, -4, 0, -.10, .03, 0, 14), 70: P_()}
ST = {'L': {0: (0, 0, 0, 0), 20: (0, 0, 0, 0), 24: (0, -.36, .10, -8), 28: (0, -.62, 0, 0), 46: (0, -.62, 0, 0), 53: (0, -.30, .09, 0), 60: (0, 0, 0, 0)}, 'R': {0: (0, 0, 0, 0), 22: (0, 0, 0, 0), 28: (0, -.06, .03, 10), 46: (0, -.06, .03, 10), 58: (0, 0, 0, 0)}}
show(K, 'fx_star', (HIT - 1, .2, (0, 0, 0), (0, 0, 0)), (HIT + 5, 1.0, (0, 0, 0), (0, 20, 0)), (HIT + 11, 1.05, (0, 0, 0), (0, 36, 0)), (HIT + 15, 0, (0, 0, 0), (0, 45, 0))); show(K, 'fx_ring', (HIT, .3), (HIT + 8, 1.05), (HIT + 13, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(cos(b), -.3, sin(b))
    show(K, n, (HIT, .2, (0, 0, 0), (0, 0, 0)), (HIT + 6, 1.0, tuple(o * .85), (0, 60 * i, 0)), (HIT + 14, .8, tuple(o * 1.25 - UP * .2), (30, 60 * i + 80, 0)), (HIT + 19, 0, tuple(o * 1.4 - UP * .35), (40, 60 * i + 120, 0)))
m.move('attack', 70, K, live(70, ST, {0: 0, 12: 0, 20: 1, 46: 1, 58: 0, 70: 0}), SOFT, hit=HIT)
UPR = math.degrees(math.atan2(.66, .75))
G_ = lambda r=0: {**P_(-.04 + r * .02, .02, 4, 6, 8, 34, -.36 + r * .02, .10, .40, -UPR + 6), 'cape1': (-4, 0, 30), 'cape2': (0, 0, 22), 'cape3': (0, 0, 14)}            # the lance stands before it like the bar of a gate
K = {0: P_(), 14: G_(), 28: G_(), 32: G_(4), 40: G_(), 48: G_(), 68: P_()}
show(K, 'fx_ward', (11, .3, (0, .3, 0)), (17, 1.0), (28, .97), (32, 1.08), (40, 1.0), (48, 1.0), (55, 0)); show(K, 'fx_pool', (9, .3), (17, 1.0), (48, 1.04), (57, 0))
m.move('defend', 68, K, live(68, None, {0: 0, 14: 1, 48: 1, 62: 0, 68: 0}), SOFT, guard=(14, 48))
F_ = lambda k, w=1: {'suit': dict(scale=(w, k, w))}                              # a flat sheet, then forty-one folds
K = {0: {**F_(.02), 'leaf': dict(scale=(.05, 1, .05)), 'lance': dict(loc=(0, 0, 0))}, 14: {**F_(.02), 'leaf': dict(scale=(1.04, 1, 1.04))}, 19: {**F_(.02), 'leaf': dict(scale=(1, 1, 1))}, 26: F_(.10), 32: F_(.62), 38: F_(.55), 46: {**F_(1.08), **P_(0, 0, -3, -4, -8)}, 54: {**F_(.97), **P_(0, 0, 1, 2, 4)}, 62: F_(1.01), 74: F_(1)}
K[0]['suit'] = dict(scale=(.05, .02, .05)); K[14]['suit'] = dict(scale=(.7, .02, .7)); K[19]['suit'] = dict(scale=(1, .02, 1))
show(K, 'fx_pool', (16, .3), (28, 1.0), (40, 1.15), (48, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 6; o = A(1.1 * cos(b), 3.75 + 1.0 * sin(b), -1.0)
    show(K, n, (22 + i, .3, tuple(o), (0, 0, 0)), (34 + i, 1.0, tuple(o + UP * .8), (70, 60 * i, 0)), (46 + i, .8, tuple(o + UP * 1.5), (80, 60 * i + 120, 0)), (53 + i, 0, tuple(o + UP * 1.8), (80, 60 * i + 180, 0)))
m.move('summon', 74, K, None, SOFT[1:])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=44, pitch=4, zoom=1.08), ao_tint='#2c1a55', soft=0)
