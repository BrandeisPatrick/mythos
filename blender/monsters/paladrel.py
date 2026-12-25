"""Paladrel, the duellist who cut his strings - Puppet deck, cover monster. A knight of carved lacquer with open ball joints; the broken control cross is his double blade,
and the ends of the strings still trail from his wrists and shoulders."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('paladrel', 'Paladrel, Blade of the Broken Cross', deck='Puppet', attribute='LIGHT', type='Warrior', level=4, atk=1900, defense=1300, range='melee', reach=3.3, accent='#ffd98a',
           lore='Every night it won the same battle on the same small stage. One night it looked up, followed the strings to the hand that held them, and cut.')
LO, HI = 0, 1.7
V3 = lambda *a: np.array(a, float)
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
# ---- the stance, a low lunge: everything is modelled in it
YAWH, YAWC = -30, -42                                     # hips and breast turn the left shoulder forward
Rh, Rc = turn3(6, 0, YAWH), turn3(16, -5, YAWC)
HIP, WAI = V3(0, .06, .92), V3(0, .02, 1.04)
NECK = WAI + Rc @ V3(0, -.02, .46)
Rn = frame3((.05, -1, -.16))
L1, L2 = .50, .50
def knee(a, c, out):
    d = c - a
    D = min(np.linalg.norm(d), L1 + L2 - .002)
    x = (L1 * L1 - L2 * L2 + D * D) / (2 * D)
    o = np.asarray(out, float) - unit(d) * (np.asarray(out) @ unit(d))
    return a + unit(d) * x + unit(o) * math.sqrt(max(L1 * L1 - x * x, 0))
J = {}
J['hip.L'], J['hip.R'] = HIP + Rh @ V3(.12, 0, -.04), HIP + Rh @ V3(-.12, 0, -.04)
J['ank.L'], J['ank.R'] = V3(.20, -.50, .11), V3(-.34, .56, .13)
J['kne.L'], J['kne.R'] = knee(J['hip.L'], J['ank.L'], (.30, -1, .1)), knee(J['hip.R'], J['ank.R'], (-.75, -.7, .1))
J['sho.L'], J['sho.R'] = WAI + Rc @ V3(.225, .0, .37), WAI + Rc @ V3(-.225, .0, .37)
J['elb.L'], J['wri.L'] = J['sho.L'] + V3(.24, -.02, -.20), J['sho.L'] + V3(.34, -.30, -.16)
J['elb.R'], J['wri.R'] = J['sho.R'] + V3(-.20, -.06, -.24), J['sho.R'] + V3(-.22, -.38, -.16)
WD = unit((-.80, .16, .58))                               # the way of the double blade

m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', HIP, WAI, 'root')
m.bone('chest', WAI, NECK, 'hips')
m.bone('head', NECK, NECK + (0, 0, .3), 'chest')
for q in ('.L', '.R'):
    m.bone('leg1' + q, J['hip' + q], J['kne' + q], 'hips')
    m.bone('leg2' + q, J['kne' + q], J['ank' + q], 'leg1' + q)
    m.bone('foot' + q, J['ank' + q], J['ank' + q] + (0, -.2, -.05), 'root')
    m.bone('arm1' + q, J['sho' + q], J['elb' + q], 'chest')
    m.bone('arm2' + q, J['elb' + q], J['wri' + q], 'arm1' + q)
    m.bone('hand' + q, J['wri' + q], J['wri' + q] + unit(J['wri' + q] - J['elb' + q]) * .12, 'arm2' + q)

# ---- trunk
def breast(t):
    x, y, z = t.wx, t.wy, t.wz
    fr = S(-t.n[:, 1], -.1, .2)
    t.paint(WINE)
    grain(t, 'z', .07, NIGHT, .14)
    # the hard line of the ribs, plates over a dark belly
    rib = z - (.20 - .30 * np.abs(x)) * fr - .18 * (1 - fr)
    t.paint(JET, t.soft(-rib))
    for i in range(3):
        zz = .035 + i * .055
        l = t.soft(.021 - np.abs(z - zz + .10 * np.abs(x))) * t.soft(-rib - .012)
        t.paint('#6d1539', l).raise_(.009, l)
    g = t.soft(.013 - np.abs(rib))
    t.paint(GOLD, g).raise_(.007, g)
    for sg in (1, -1):                                    # two swept lines over each half of the breast
        for a, w in (([(.015, .235), (.10, .300), (.185, .395)], .017), ([(.05, .215), (.135, .265), (.205, .325)], .011)):
            l = t.line([(sg * p, q) for p, q in a], w, taper=.7)
            t.paint(GOLD, l).raise_(.004, l)
    t.paint(GOLD, t.soft(.014 - np.abs(z - .435)))
    bk = 1 - fr
    t.light(.25, t.soft(.012 - np.abs(x)) * fr * t.soft(rib), '#ff9ab4')
    t.shade(.5, S(np.abs(x), .10, .22) * .7, NIGHT)
    shade_all(t, .5, 1.5, .8, NIGHT, .5)
tr = hull([(-.03, .085, .075, .075, 0), (.05, .098, .088, .085, .01), (.14, .125, .105, .10, .02), (.24, .180, .135, .115, .055), (.33, .215, .145, .125, .06), (.40, .175, .11, .11, .025), (.45, .085, .075, .08, 0)], 40)
m.add(place(tr, Rc, WAI, breast), 'chest')
# the heart: one great lit stone in a gold setting
GO, GR = WAI + Rc @ V3(0, -.200, .292), Rc @ turn3(-10)
def setting(t):
    t.paint(GOLD).shade(.5, t.hollow, UMBER)
m.add(place(plate([(0, -.105), (.070, -.012), (.048, .062), (0, .090), (-.048, .062), (-.070, -.012)], .03, .016, 3).use('metal'), GR, GO, setting), 'chest')
g = gem([(0, -.074), (.047, -.006), (.031, .044), (0, .064), (-.031, .044), (-.047, -.006)], .034)
m.add(place(g.move(0, -.026, 0), GR, GO), 'chest')

def pelvis(t):
    t.paint(JET)
    t.paint(GOLD, t.soft(.026 - np.abs(t.wz - .075))).raise_(.006, t.soft(.026 - np.abs(t.wz - .075)))
    t.shade(.7, t.soft(.005 - np.abs(t.wz - .075)), UMBER)
    shade_all(t, 0, 1.5, .8, NIGHT)
m.add(place(hull([(-.10, .05, .05, .05, 0), (-.06, .115, .09, .10, 0), (.02, .135, .105, .115, 0), (.09, .115, .098, .10, 0), (.12, .09, .08, .08, 0)], 30), Rh, HIP, pelvis), 'hips')
def loz(t, u, v):
    lozenges(t, u, v, .10, .17, '#a3295a', '#3f0c26')
for a, w, L in ((-62, .15, .30), (62, .15, .30), (118, .15, .26), (-118, .15, .26)):       # hanging plates round the hips
    r = math.radians(a)
    n = V3(math.sin(r), -math.cos(r), 0)
    s_ = V3(math.cos(r), math.sin(r), 0)
    c = [[n * .118 + s_ * k * w * .42 + V3(0, 0, .045), n * .160 + s_ * k * w * .52 + V3(0, 0, -.05), n * (.215 - .02 * abs(k)) + s_ * k * w * .50 + V3(0, 0, -.045 - L * .55), n * (.235 - .02 * abs(k)) + s_ * k * w * .34 + V3(0, 0, .02 - L * (1.08 - .22 * abs(k)))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c, .018, 4, 2)
    m.add(place(sh, Rh, HIP, gilded(sh, WINE, .017, lo=.3, hi=1.3)), 'hips')

# ---- legs: lacquered shells over ivory balls
def limb(b, a, c, prof, paint_, out=None):
    d = c - a
    R = frame3(np.cross(unit(d), np.cross(np.asarray(out if out is not None else (0, -1, 0), float), unit(d))) , -d)
    L = np.linalg.norm(d)
    h = hull([(-z * L, w, f_, b_, k) for z, w, f_, b_, k in prof[::-1]], 24, .85, 4)
    m.add(place(h, R, a, paint_(L)), b)
    return R
def shellpaint(ends=(.08, .92), rim=.018, seam=True, colour=WINE):
    def make(L):
        def fn(t):
            q = -t.wz / L
            t.paint(colour)
            grain(t, 'z', .06, NIGHT if colour != IVORY else HONEY, .15)
            t.paint(IVORY, np.maximum(S(-q, -ends[0] - .005, -ends[0]), S(q, ends[1], ends[1] + .005)))
            for e in ends:
                g = t.soft(rim / 2 - np.abs(q - e) * L)
                t.paint(GOLD, g).raise_(.006, g)
            if seam:
                w = np.interp(q, [ends[0], (ends[0] + ends[1]) / 2, ends[1]], [.012, .030, .008])
                l = t.soft(.0045 - np.abs(np.abs(t.wx) - w)) * (t.n[:, 1] < 0) * (q > ends[0]) * (q < ends[1])
                t.paint(GOLD, l)
                t.light(.22, t.soft(.007 - np.abs(t.wx)) * (t.n[:, 1] < 0), '#ff9ab4')
            t.shade(.35, S(np.abs(t.n[:, 0]), .4, 1), NIGHT)
            shade_all(t, LO, HI * .7, .62, NIGHT)
        return fn
    return make
THI = [(.02, .045, .05, .05, 0), (.12, .078, .082, .080, .0), (.35, .084, .092, .085, .012), (.70, .060, .068, .062, .014), (.93, .046, .052, .048, .0), (.98, .03, .03, .03, 0)]
SHI = [(.03, .040, .046, .044, 0), (.12, .058, .062, .066, .018), (.32, .062, .064, .078, .022), (.65, .044, .052, .050, .018), (.90, .040, .050, .042, .010), (.98, .03, .035, .03, 0)]
for q, sg in (('.L', 1), ('.R', -1)):
    out = unit(J['kne' + q] - (J['hip' + q] + J['ank' + q]) / 2)
    limb('leg1' + q, J['hip' + q], J['kne' + q], THI, shellpaint((.13, .86)), out)
    R = limb('leg2' + q, J['kne' + q], J['ank' + q], SHI, shellpaint((.12, .90)), out)
    m.add(knob(J['hip' + q], .070).use('metal').brush(gilt(0, 2.4)), 'leg1' + q)
    m.add(knob(J['kne' + q], .058).use('metal').brush(gilt(0, 2.4)), 'leg1' + q)
    # a knee piece drawn out into a point, and a fin at the calf
    c = [[V3(k * .050, -.050 + .020 * abs(k), .020 - .015 * abs(k)), V3(k * .062, -.092 + .035 * abs(k), .055), V3(k * .050, -.100 + .035 * abs(k), .110), V3(k * .010, -.110, .215 - .02 * abs(k))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c, .014, 4, 2)
    m.add(place(sh, R, J['kne' + q] , gilded(sh, WINE, .013, line=False, lo=0, hi=1.1)), 'leg2' + q)
    fn_ = blade([V3(0, .055, -.10), V3(0, .115, -.13), V3(0, .165, -.03), V3(0, .185, .09)], [.030, .036, .024, 0], .30, 5, fuller=False)
    m.add(place(fn_, R, J['kne' + q], None).use('bone'), 'leg2' + q)
    yaw = 0 if sg > 0 else -44
    Rf = turn3(0, 0, yaw)
    ft = hull([(-.105, .046, .085, .075, 0), (-.095, .056, .10, .085, 0), (-.05, .050, .075, .080, .012), (.0, .044, .050, .055, .010), (.055, .046, .050, .052, 0), (.06, .03, .03, .03, 0)], 24, .85, 3)
    ft.v[:, 1] -= .175 * S(-ft.v[:, 1], .03, .115) * S(-ft.v[:, 2], -.02, .10)                                             # a long pointed toe
    ft.v[:, 0] *= 1 - .62 * S(-ft.v[:, 1], .10, .29)
    def footp(t):
        t.paint(WINE)
        for y in (-.060, -.115, -.17):
            t.paint(GOLD, t.soft(.007 - np.abs(t.wy - y + .3 * np.abs(t.wx))) * (t.n[:, 2] > .05))
        t.paint(GOLD, t.soft(-t.wy - .235))
        t.paint(JET, t.soft(-t.wz - .092))
        t.paint(GOLD, t.soft(.011 - np.abs(t.wz - .040)))
        shade_all(t, -.1, .9, .72, NIGHT)
    m.add(place(ft, Rf, J['ank' + q] * (1, 1, 0) + (0, 0, .108), footp), 'foot' + q)

# ---- arms
UP = [(.02, .035, .038, .038, 0), (.15, .050, .052, .052, 0), (.5, .050, .054, .052, .006), (.9, .036, .038, .038, 0), (.98, .025, .025, .025, 0)]
FO = [(.03, .034, .036, .036, 0), (.14, .050, .052, .052, .012), (.45, .056, .058, .058, .018), (.80, .046, .048, .048, .010), (.95, .055, .055, .055, 0), (.99, .04, .04, .04, 0)]
for q, sg in (('.L', 1), ('.R', -1)):
    out = V3(sg * .8, .3, .4)
    limb('arm1' + q, J['sho' + q], J['elb' + q], UP, shellpaint((.30, .84), .014, colour=WINE), out)
    R = limb('arm2' + q, J['elb' + q], J['wri' + q], FO, shellpaint((.12, .93), .016), out)
    m.add(knob(J['elb' + q], .046).use('metal').brush(gilt(0, 2.4)), 'arm1' + q)
    m.add(place(blade([V3(0, -.045, -.05), V3(0, -.105, -.07), V3(0, -.135, .06), V3(0, -.150, .20)], [.026, .034, .022, 0], .30, 5, fuller=False), R, J['elb' + q]).use('bone'), 'arm2' + q)

# the left hand reaches out, claws open; the right one holds the blade
tipsL = claws(m, 'hand.L', J['wri.L'], (.30, -.86, .22), (.1, .25, .95), 1.35, 20, (16, 24, 34), 1)
GP = J['wri.R'] + unit(J['wri.R'] - J['elb.R']) * .075
def fistp(t):
    t.paint(WINE)
    k = np.abs(((t.wx / .030) % 1) - .5) * .030
    t.shade(.8, t.soft(.0035 - np.abs(k)) * S(-t.n[:, 1], .1, .4), JET)
    t.paint(GOLD, t.soft(.010 - np.abs(t.wz - .026)))
    shade_all(t, 0, 1.4, .8, NIGHT)
Rw = frame3(unit(J['wri.R'] - J['elb.R']), np.cross(WD, unit(J['wri.R'] - J['elb.R'])))
m.add(place(block((.125, .115, .10), (.88, .9), .032, 3).use('bone', 180), Rw, GP, fistp), 'hand.R')

# ---- the broken cross: two long blades, the bar of the old control with its ring, one arm of it snapped off
Rb = frame3(np.cross(WD, (0, 0, 1)), WD)                  # own: z along the weapon, x in the plane of the blade
def bar(t):
    q = t.wz
    t.paint('#6d1539')
    grain(t, 'z', .05, NIGHT, .2)
    k = np.abs((((q + t.around() * .4) / .055) % 1) - .5) * 2
    t.shade(.6, S(k, .7, 1) * (np.abs(q) < .11), JET)
    for z0 in (-.20, -.125, .125, .20):
        g = t.soft(.012 - np.abs(q - z0))
        t.paint(GOLD, g).raise_(.006, g)
m.add(place(tube([V3(0, 0, -.24), V3(0, 0, 0), V3(0, 0, .24)], [.024, .020, .024], 14, 4), Rb, GP, bar), 'hand.R')
cb = tube([V3(-.33, 0, .25), V3(-.15, 0, .22), V3(.0, 0, .20), V3(.15, 0, .182)], [.034, .026, .028, .028], 12, 4).use('bone')
def crossbar(t):
    t.paint('#6d1539')
    grain(t, 'z', .05, NIGHT, .2)
    t.paint(GOLD, t.soft(.052 - t.z))
    e = float(t.z.max())
    t.paint(IVORY, t.soft(t.z - e + .050 + .018 * np.sin(t.around() * 160)))                                      # the raw wood where it broke
m.add(place(cb, Rb, GP, None).brush(crossbar), 'hand.R')
sp_ = blade([V3(.13, 0, .186), V3(.20, .01, .176), V3(.255, 0, .158)], [.022, .015, 0], .5, 3, fuller=False)
m.add(place(sp_, Rb, GP), 'hand.R')
rg = ring(.066, .017, 24, 8).rot(90)
m.add(place(rg.move(0, 0, .20).paint(GOLD).use('metal'), Rb, GP), 'hand.R')
for s_ in (1, -1):
    L_ = 1.06 if s_ > 0 else .90
    pts = [V3(0, 0, .225 * s_), V3(.012 * s_, 0, .36 * s_), V3(.030 * s_, 0, .62 * s_), V3(-.010 * s_, 0, .90 * s_ * L_), V3(-.115 * s_, 0, 1.12 * s_ * L_)]
    b = blade(pts, [.030, .064, .066, .052, 0], .15, 7)
    m.add(place(b, Rb, GP), 'hand.R')
    gd = shell([[V3(k * .032, y, .20 * s_), V3(k * .070, y, .245 * s_), V3(k * .052, y, .31 * s_), V3(k * .022, y, .37 * s_ - .05 * abs(k) * s_)] for k, y in ((-1, 0), (-.5, -.019), (0, -.024), (.5, -.019), (1, 0), (.5, .019), (0, .024), (-.5, .019), (-1, 0))], .008, 2, 1)
    m.add(place(gd.use('metal'), Rb, GP, lambda t: t.paint(GOLD).shade(.45, t.hollow, UMBER)), 'hand.R')

# ---- helm: a closed prow, one dark slit with two lights, three swept fins
def helmp(t):
    x, y, z = t.wx, t.wy, t.wz
    fr = S(-t.n[:, 1], -.25, .05)
    t.paint(WINE)
    grain(t, 'z', .06, NIGHT, .12)
    v = z - (.190 + .42 * np.abs(x))                       # the slit rises to both sides
    sl = t.soft(.024 - np.abs(v)) * t.soft(.125 - np.abs(x)) * fr
    rm = t.soft(.036 - np.abs(v)) * t.soft(.135 - np.abs(x)) * fr - sl
    t.paint(GOLD, rm).raise_(.006, rm).paint('#0c0209', sl).raise_(-.016, sl)
    t.paint(GOLD, t.soft(.0075 - np.abs(x)) * fr * t.soft(-v - .036))
    for i in range(3):                                    # breaths, cut like the drops of the sign
        for sg in (1, -1):
            l = t.line([(sg * (.030 + i * .024), .135 - i * .004), (sg * (.022 + i * .021), .070 + i * .012)], .0085, taper=.6)
            t.paint(JET, l).raise_(-.006, l)
    t.paint(GOLD, t.soft(.011 - np.abs(z - .012)))
    t.light(.22, S(1 - np.abs(x) / .014, 0, 1) * t.soft(v - .04), '#ff9ab4')
    t.shade(.4, S(np.abs(t.n[:, 0]), .45, 1), NIGHT)
    shade_all(t, .9, 1.8, .9, NIGHT, .4)
hm = hull([(-.01, .055, .07, .065, 0, .01), (.02, .078, .085, .085, .03), (.09, .098, .105, .105, .055), (.16, .110, .115, .118, .040), (.23, .110, .108, .122, .020), (.30, .088, .080, .105, .012, .008), (.35, .045, .038, .06, .004, .018), (.365, .01, .01, .015, 0, .02)], 40)
Hd = NECK + V3(0, -.03, .035)
m.add(place(hm, Rn, Hd, helmp), 'head')
m.add(place(slits(1.0, .062, .017, .050, 23, -.122, .211, 32), Rn, Hd), 'head')
bw = shell([[V3(k * .128, -.150 + .125 * abs(k) ** 1.4, .205 + .068 * abs(k)), V3(k * .118, -.128 + .125 * abs(k) ** 1.4, .245 + .062 * abs(k)), V3(k * .100, -.095 + .12 * abs(k) ** 1.4, .285 + .055 * abs(k))] for k in (-1, -.66, -.33, 0, .33, .66, 1)], .014, 3, 3)
m.add(place(bw, Rn, Hd, gilded(bw, '#a3295a', .010, line=False, lo=.6, hi=1.8, low=.9)), 'head')
for x, L_, z0, w in ((0, 1.0, .33, .070), (.070, .74, .28, .050), (-.070, .74, .28, .050)):
    f = blade([V3(x, -.065, z0 - .02), V3(x * 1.2, .03, z0 + .090 * L_), V3(x * 1.7, .24 * L_, z0 + .125 * L_), V3(x * 2.2, .52 * L_, z0 + .050 * L_)], [w * .8, w, w * .62, 0], .22, 6, core=WINE, up=(1, 0, 0) if not x else (.75, 0, 1. if x < 0 else -1.))   # the flat of the fin stands upright
    m.add(place(f, Rn, Hd), 'head')
for sg in (1, -1):                                        # cheek blades
    m.add(place(blade([V3(sg * .090, -.070, .080), V3(sg * .132, -.005, .085), V3(sg * .150, .10, .135)], [.026, .030, 0], .35, 5, fuller=False), Rn, Hd), 'head')
gg = shell([[V3(k * .085, -.085 + .10 * abs(k) ** 1.6, -.085), V3(k * .125, -.115 + .13 * abs(k) ** 1.6, -.040), V3(k * .135, -.105 + .14 * abs(k) ** 1.6, .022 + .035 * abs(k))] for k in (-1, -.66, -.33, 0, .33, .66, 1)], .014, 3, 3)
m.add(place(gg, Rc @ turn3(-10), NECK + V3(0, .0, .02), gilded(gg, WINE, .013, line=False, lo=.6, hi=1.8)), 'chest')

# ---- the great pauldron on the left: three shells and a horn; a small one on the right
Rp = frame3(unit((.62, -.62, -.05)), (.45, -.05, .9))
Pp = J['sho.L'] + V3(.035, -.01, .035)
for i, (s_, dz, dy) in enumerate(((1.0, .0, 0), (.90, -.095, -.015), (.78, -.180, -.045))):
    c = [[V3(k * .175 * s_, .115 - .05 * abs(k), .115 + dz), V3(k * .215 * s_, -.02 + dy, .125 - .055 * abs(k) + dz), V3(k * .205 * s_, -.125 + .03 * abs(k) + dy, .035 - .05 * abs(k) + dz), V3(k * .150 * s_, -.170 + .055 * abs(k) + dy, -.085 + dz + .035 * abs(k))] for k in (-1, -.6, 0, .6, 1)]
    sh = shell(c, .018, 5, 3)
    m.add(place(sh, Rp, Pp, gilded(sh, '#97264f' if i == 0 else WINE, .019, lo=.5, hi=1.7, chip=.026 if i == 0 else 0)), 'arm1.L' if i == 2 else 'chest')
h1 = tube([V3(.03, -.03, .13), V3(.055, -.02, .26), V3(.02, .04, .40), V3(-.07, .11, .50)], [.048, .040, .024, 0], 14, 6, sharp=180).use('bone')
m.add(place(h1, Rp, Pp).brush(hornp(rings=6)), 'chest')
h2 = tube([V3(.115, -.06, .085), V3(.165, -.075, .185), V3(.150, -.04, .29)], [.034, .025, 0], 12, 5, sharp=180).use('bone')
m.add(place(h2, Rp, Pp).brush(hornp(rings=4)), 'chest')
Rq = frame3(unit((-.8, -.35, -.05)), (-.45, 0, .9))
c = [[V3(k * .095, .075, .055), V3(k * .115, -.01, .085 - .03 * abs(k)), V3(k * .105, -.085, .03 - .03 * abs(k)), V3(k * .060, -.12 + .02 * abs(k), -.065)] for k in (-1, -.5, 0, .5, 1)]
sh = shell(c, .016, 4, 3)
m.add(place(sh, Rq, J['sho.R'] + V3(-.01, 0, .02), gilded(sh, WINE, .014, lo=.5, hi=1.7)), 'chest')

# ---- the torn harlequin cape: it blows back from both shoulders
NX = 13
CT = NECK + V3(0, .10, -.055)
side_, back_ = unit(Rc @ V3(1, 0, 0) * (1, 1, 0)), unit(Rc @ V3(0, 1, 0) * (1, 1, 0))
m.bone('cape1', CT, CT + back_ * .22 + V3(0, 0, -.30), 'chest')
m.bone('cape2', CT + back_ * .22 + V3(0, 0, -.30), CT + back_ * .42 + V3(0, 0, -.62), 'cape1')
m.bone('cape3', CT + back_ * .42 + V3(0, 0, -.62), CT + back_ * .68 + V3(0, 0, -.88), 'cape2')
way = spline([CT + back_ * -.02, CT + back_ * .13 + V3(0, 0, -.10), CT + back_ * .24 + V3(0, 0, -.32), CT + back_ * .42 + V3(0, 0, -.62), CT + back_ * .72 + V3(0, 0, -.90)], 5)
wid = np.interp(np.linspace(0, 1, len(way)), [0, .15, .5, 1], [.21, .30, .42, .56])
tear = [.93, .70, 1.0, .80, .62, .94, 1.04, .72, .90, .60, 1.0, .76, .90]
cols = []
for i, a in enumerate(np.linspace(-1, 1, (NX - 1) * 2 + 1)):
    k = np.interp((a + 1) / 2 * (NX - 1), range(NX), tear)
    c = []
    for v in np.linspace(0, 1, 13):
        q = v * k * (len(way) - 1)
        p = np.array([np.interp(q, range(len(way)), way[:, j]) for j in range(3)])
        w = np.interp(q, range(len(way)), wid)
        c.append(p + side_ * a * w - back_ * (.12 * abs(a) ** 2.2 * (1 - .5 * v)) + back_ * .035 * v * math.cos(a * 11) + V3(0, 0, .02 * math.sin(a * 6) * v))
    cols.append(c)
cp = loft(cols, res=1, sharp=180)
u_, v_ = np.meshgrid(np.linspace(-1, 1, len(cols)), np.linspace(0, 1, 13), indexing='ij')
cp.p0 = np.stack([u_.ravel() * .42, v_.ravel() * 1.05 * np.repeat([np.interp((a + 1) / 2 * (NX - 1), range(NX), tear) for a in np.linspace(-1, 1, len(cols))], 13), v_.ravel()], 1)
cp = velvet(cp.solidify(.016))
def cape(t):
    out_ = t.n @ back_ > 0
    t.paint('#8a1f4a')
    lozenges(t, t.x, t.y, .20, .34, '#a3295a', '#3a0a22')
    k = (np.floor(t.x / .20 + t.y / .34) + np.floor(t.x / .20 - t.y / .34)) % 4
    t.shade(.35, .5 - .5 * np.cos(t.x * 26), NIGHT)
    t.paint(JET, (~out_) * 1.)
    t.paint('#6d1539', (~out_) * S(np.cos(t.x * 26), .2, .9) * .6)
    e = 1 - t.z
    h = t.soft(.030 - e * .9)
    t.paint(GOLD, h * out_).shade(.45, S(t.y, .55, 1.05), NIGHT)
    shade_all(t, .1, 1.6, .75, NIGHT, .4)
zz = np.clip(cp.p0[:, 1] / 1.05, 0, 1)
b1, b2, b3 = S(zz, .04, .16), S(zz, .34, .50), S(zz, .66, .82)
m.own(cp.brush(cape), ['chest', 'cape1', 'cape2', 'cape3'], np.stack([1 - b1, b1 - b2, b2 - b3, b3]))
lc = [[HIP + Rh @ (V3(k * w, y + .02 * abs(k), z)) for w, y, z in ((.060, -.115, .05), (.075, -.150, -.10), (.082, -.175, -.28), (.055, -.185, -.47 + .10 * abs(k)))] for k in (-1, -.5, 0, .5, 1)]
m.bone('loin', HIP + Rh @ V3(0, -.12, .04), HIP + Rh @ V3(0, -.18, -.45), 'hips')
sh = shell(lc, .012, 4, 3)
m.add(velvet(sh).brush(gilded(sh, '#a3295a', .014, line=False, pattern=lambda t, u, v: lozenges(t, u, v, .075, .13, '#a3295a', '#3a0a22'), lo=.2, hi=1.2)), 'loin')

# ---- stage: hips and feet are led, the rest follows; the cut strings float
m.solid('hips', 6, (.3, .25, .25), HIP, [HIP + (0, 0, -.12), HIP + (.13, 0, 0), HIP + (-.13, 0, 0)], .15, fixed=True)
m.solid('chest', 4, (.42, .3, .45), WAI + Rc @ V3(0, 0, .24), [WAI + Rc @ V3(x, y, .3) for x, y in ((.22, 0), (-.22, 0), (0, -.2), (0, .15))] + [Pp + (.15, -.1, .1)], .18)
m.link('chest', 'hips', WAI, None, 45, 60)
m.solid('head', 1.2, (.25, .35, .4), Hd + (0, 0, .17), [Hd + (0, -.17, .1), Hd + (.12, 0, .2), Hd + (-.12, 0, .2), Hd + (0, .45, .45)], .13)
m.link('head', 'chest', NECK, None, 50, 40)
for q, sg in (('.L', 1), ('.R', -1)):
    m.solid('leg1' + q, 1., (.15, .15, .5), None, [J['kne' + q] + unit(J['kne' + q] - HIP) * .05], .07)
    m.solid('leg2' + q, .8, (.12, .12, .5), None, [], .06)
    m.solid('foot' + q, 1, (.1, .3, .1), J['ank' + q], [], 0, fixed=True)
    m.link('leg1' + q, 'hips', J['hip' + q], None, 100, .4)
    m.link('leg2' + q, 'leg1' + q, J['kne' + q], None, 130, .4)
    m.links['ankle' + q] = dict(b='leg2' + q, a='foot' + q, at=Vector(J['ank' + q]), turn=None, limit=170, muscle=0, soft=0)
    m.solid('arm1' + q, .7, (.12, .12, .3), None, [J['elb' + q]], .05)
    m.solid('arm2' + q, .6, (.12, .12, .3), None, [J['wri' + q]], .05)
    m.link('arm1' + q, 'chest', J['sho' + q], None, 130, 40)
    m.link('arm2' + q, 'arm1' + q, J['elb' + q], None, 120, 40)
m.solid('hand.L', .3, (.12, .2, .1), J['wri.L'] + (.03, -.08, 0), [tipsL[1], tipsL[3]], .05)
m.solid('hand.R', .8, (.3, .3, .5), GP, [GP + WD * 1.2, GP - WD * 1.05], .0)
for q in ('.L', '.R'):
    m.link('hand' + q, 'arm2' + q, J['wri' + q], None, 100, 40)
for a, p_, mu in (('cape1', 'chest', 1.6), ('cape2', 'cape1', 1.0), ('cape3', 'cape2', .8)):
    m.solid(a, .10, (.6, .05, .34), None, [m.bones[a][1]], 0)
    m.link(a, p_, m.bones[a][0], None, 60, mu)
    m.wind[a] = tuple(back_ * 6.5 + V3(0, 0, 7.6))
m.solid('loin', .08, (.15, .04, .5), None, [], 0)
m.link('loin', 'hips', m.bones['loin'][0], None, 60, 1.)
B3 = back_ * 1.
def tail(name, parent, p, d0, L, dr, n=5, r=.0135):
    pts, d = [np.asarray(p, float)], np.asarray(d0, float)
    for i in range(n):
        d = unit(unit(d) * 1. + unit(dr) * .55)
        pts.append(pts[-1] + d * L / n)
    lightline(m, name, pts, parent, r, .010, tuple(np.asarray(dr) * 1.), muscle=.12)
tail('sa', 'hand.R', GP + WD * -.02 + V3(0, .02, .04), (-.2, .7, .5), 1.05, B3 * 9 + V3(-4, 0, 13))
tail('sb', 'arm2.L', J['wri.L'] + V3(0, .04, .045), (.5, .4, .7), .95, B3 * 9 + V3(3, 0, 14))
tail('sc', 'chest', J['sho.R'] + V3(-.02, .06, .09), (-.2, .6, .9), 1.05, B3 * 8 + V3(-3, 0, 15))
tail('sd', 'chest', Pp + Rp @ V3(-.10, .07, .13), (.1, .7, .9), 1.15, B3 * 9 + V3(3, 0, 14))
m.drag, m.air = 5.0, 2.2

# ---- effects: two crossing arcs of pale light, a ring, the curtain
m.bone('fx_arc', (0, -2.7, 1.05), (0, -2.7, 1.5), 'root')
m.bone('fx_arc2', (0, -2.75, 1.0), (0, -2.75, 1.5), 'root')
m.bone('fx_ring', (0, -2.7, 0), (0, -2.7, .3), 'root')
m.add(sweep_arc(.92, 1.30, -40, 165, LAMP, .85).rot(0, 28, 0).move(0, -2.7, 1.0), 'fx_arc')
m.add(sweep_arc(.86, 1.18, 20, 215, '#ff8fb0', .55).rot(0, -34, 0).move(0, -2.75, 1.0), 'fx_arc2')
m.add(ripple(.8), 'fx_ring')
drapes(m, 1.9, 1.85, -1.15, .04)

m.stance({})
m.hang(90)
step_ = lambda **k: {**{n: dict(loc={0: (0, 0, 0), **k.get(n[0] + n[-1], {})}) for n in ('foot.L', 'foot.R')}}
m.act('idle', 96, move={'hips': dict(loc={0: (0, 0, 0), 24: (.01, -.01, -.022), 48: (0, 0, 0), 72: (-.01, .01, -.022), 96: (0, 0, 0)}, rot={0: (0, 0, 0), 48: (0, 0, 4), 96: (0, 0, 0)})},
      aim={'chest': {0: (0, 0, 0), 24: (2.5, 0, 0), 48: (0, 0, -5), 72: (2.5, 0, 0), 96: (0, 0, 0)}, 'head': {0: (0, 0, 0), 30: (0, 0, 7), 66: (0, 0, -6), 96: (0, 0, 0)}, 'hand.R': {0: (0, 0, 0), 48: (5, 0, 4), 96: (0, 0, 0)}, 'arm2.L': {0: (0, 0, 0), 48: (-7, 0, 5), 96: (0, 0, 0)}}, loop=True)
m.act('attack', 70, move={'hips': dict(loc={0: (0, 0, 0), 10: (0, .22, -.10), 14: (0, .20, -.10), 20: (0, -.85, .28), 26: (0, -1.62, -.02), 34: (0, -1.70, -.10), 44: (0, -1.35, .02), 56: (0, -.25, .05), 64: (0, 0, 0)}, rot={0: (0, 0, 0), 11: (-6, 0, -34), 20: (12, 0, 10), 26: (12, 0, 62), 34: (10, 0, 66), 46: (4, 0, 20), 60: (0, 0, 0)}),
      'foot.L': dict(loc={0: (0, 0, 0), 11: (0, 0, 0), 14: (0, 0, .04), 20: (0, -.95, .42), 26: (0, -1.70, 0), 42: (0, -1.70, 0), 48: (0, -1.0, .16), 55: (0, 0, 0)}, rot={0: (0, 0, 0), 20: (24, 0, 0), 26: (0, 0, 0)}),
      'foot.R': dict(loc={0: (0, 0, 0), 12: (0, 0, 0), 20: (.05, -.75, .36), 27: (.30, -1.55, 0), 46: (.30, -1.55, 0), 54: (.1, -.7, .16), 62: (0, 0, 0)}, rot={0: (0, 0, 0), 20: (40, 0, 10), 27: (0, 0, 20), 46: (0, 0, 20), 62: (0, 0, 0)})},
      aim={'chest': {0: (0, 0, 0), 11: (-10, 0, -30), 20: (6, 0, 6), 25: (16, 0, 46), 34: (14, 0, 50), 50: (0, 0, 0)}, 'head': {0: (0, 0, 0), 12: (4, 0, 38), 25: (-14, 0, -52), 34: (-12, 0, -54), 50: (0, 0, 0)},
           'arm1.R': {0: (0, 0, 0), 11: (-24, 0, -50), 16: (-34, 0, -46), 21: (-20, 0, -10), 26: (0, 0, 16), 34: (4, 0, 26), 50: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 12: (-20, 0, -10), 26: (0, 0, 10), 50: (0, 0, 0)},
           'hand.R': {0: (0, 0, 0), 12: (0, 26, -30), 21: (0, 10, -10), 26: (0, -44, 0), 34: (0, -56, 14), 50: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 12: (-10, 0, 10), 24: (20, 0, 50), 36: (18, 0, 46), 52: (0, 0, 0)}},
      carry=('hips', {0: .9}), fx=[dict(bone='fx_arc', start=20, peak=25, hold=28, end=38), dict(bone='fx_arc2', start=23, peak=28, hold=30, end=41), dict(bone='fx_ring', start=26, peak=33, hold=34, end=45)], hit=25)
m.act('defend', 64, move={'hips': dict(loc={0: (0, 0, 0), 12: (0, .14, -.12), 44: (0, .14, -.12), 57: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (4, 0, 14), 44: (4, 0, 14), 57: (0, 0, 0)}), 'foot.R': dict(loc={0: (0, 0, 0), 8: (0, .06, .06), 12: (0, .12, 0), 46: (0, .12, 0), 51: (0, .06, .05), 56: (0, 0, 0)})},
      aim={'head': {0: (0, 0, 0), 12: (14, 0, 0), 44: (14, 0, 0), 57: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (-26, 0, 30), 44: (-26, 0, 30), 57: (0, 0, 0)}, 'hand.R': {0: (0, 0, 0), 12: (0, 48, 0), 44: (0, 48, 0), 57: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 12: (-26, 0, -34), 44: (-26, 0, -34), 57: (0, 0, 0)}},
      carry=('hips', {0: .9}), bones=lambda f: draw_drapes(f, (6, 15), (43, 54)), guard=(15, 43))
m.act('summon', 66, move={'hips': dict(loc={0: (0, .5, 2.6), 14: (0, .05, .25), 18: (0, 0, -.30), 26: (0, 0, -.34), 44: (0, 0, .03), 56: (0, 0, 0)}, rot={0: (-10, 0, 150), 14: (14, 0, 20), 20: (22, 0, 0), 30: (20, 0, 0), 46: (-3, 0, 0), 58: (0, 0, 0)}),
      'foot.L': dict(loc={0: (0, .5, 2.9), 14: (0, .02, .16), 17: (0, 0, 0)}, rot={0: (30, 0, 0), 16: (0, 0, 0)}), 'foot.R': dict(loc={0: (0, .3, 2.75), 14: (.06, -.10, .20), 18: (0, 0, 0)}, rot={0: (60, 0, 0), 17: (0, 0, 0)})},
      aim={'chest': {0: (20, 0, 0), 20: (24, 0, 0), 30: (22, 0, 0), 46: (-6, 0, 0), 58: (0, 0, 0)}, 'head': {0: (20, 0, 0), 32: (30, 0, 0), 46: (-14, 0, 0), 58: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 20: (-10, 0, -20), 32: (-10, 0, -20), 44: (-50, 0, -30), 58: (0, 0, 0)}, 'hand.R': {0: (0, -90, 0), 30: (0, -20, 0), 45: (0, 70, 0), 58: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 18: (34, 0, 0), 32: (34, 0, 0), 46: (0, 0, 24), 58: (0, 0, 0)}},
      carry=('hips', {0: .9}), limp=1)
m.act('hit', 38, move={'hips': dict(loc={0: (0, 0, 0), 5: (0, .24, -.06), 14: (0, .20, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-10, 4, -8), 28: (0, 0, 0)}), 'foot.R': dict(loc={0: (0, 0, 0), 3: (0, .08, .06), 7: (0, .20, 0), 20: (0, .20, 0), 24: (0, .1, .05), 28: (0, 0, 0)})},
      aim={'chest': {0: (0, 0, 0), 4: (-20, 0, -8), 14: (-6, 0, 0), 26: (0, 0, 0)}, 'head': {0: (0, 0, 0), 5: (-22, 0, 10), 14: (10, 0, 0), 26: (0, 0, 0)}}, grip={'*': {0: 1, 2: .12, 10: .12, 20: 1}}, carry=('hips', {0: .3}))
m.act('defeat', 80, move={'hips': dict(loc={0: (0, 0, 0), 8: (0, .05, -.02), 14: (0, .05, -.08)})}, aim={'chest': {0: (0, 0, 0), 10: (-14, 0, 0)}}, grip={'*': {0: 1, 6: .5, 14: .02, 24: 0}}, free={'hips': 14, 'foot.R': 18, 'foot.L': 18}, push={'hips': {0: (0, 0, 0), 14: (0, 0, 0), 16: (3, 10, 0), 22: (0, 0, 0)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.4, ao_tint=NIGHT, card=dict(clip='idle', frame=20, yaw=24, pitch=-9, zoom=1.42, shift=(.02, .02), fov=38), soft=0)
