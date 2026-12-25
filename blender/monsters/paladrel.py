"""Paladrel, the Empty Armour - Puppet deck, cover monster. A tall suit of blackened steel that hangs in its strings. There is nobody inside: helm, cuffs and joints stand open and dark."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('paladrel', 'Paladrel, the Empty Armour', deck='Puppet', attribute='DARK', type='Warrior', level=4, atk=1900, defense=1300, range='melee', reach=3.3, accent='#ffd98a',
           lore='The knight went home when the war was over. The strings had not been told, and the armour took his place in the line.')
STEEL, DARK, EDGE, VOID = '#26303f', '#10151f', '#8fa0b8', '#030306'
CLOTH, CLOTH2 = '#5a0f26', '#2a0712'
LO, HI = .15, 2.2

# ---- it hangs: head a little bowed, shoulders lifted by the strings, the great sword already in its fist
Rb = turn3(5, 0, -16)
WAI = V3(0, .02, 1.40)
at = lambda x, y, z: WAI + Rb @ V3(x, y, z)
NECK = at(0, .0, .50)
Rn = frame3((.06, -1, -.20))
SH = {'.L': at(.27, 0, .40), '.R': at(-.27, 0, .40)}
EL = {'.L': SH['.L'] + V3(.24, .06, -.27), '.R': SH['.R'] + V3(-.26, .03, -.25)}
WR = {'.L': EL['.L'] + V3(.16, -.22, -.21), '.R': EL['.R'] + V3(-.10, -.27, -.03)}
HIP = {'.L': at(.125, 0, -.20), '.R': at(-.125, 0, -.20)}
KN = {'.L': HIP['.L'] + V3(.08, -.16, -.45), '.R': HIP['.R'] + V3(-.06, .03, -.48)}
AN = {'.L': KN['.L'] + V3(.02, .13, -.47), '.R': KN['.R'] + V3(-.03, .17, -.44)}
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', WAI, NECK, 'root')
m.bone('hips', at(0, 0, -.06), at(0, 0, -.30), 'body')
m.bone('head', NECK, NECK + (0, 0, .3), 'body')
for q in ('.L', '.R'):
    m.bone('arm1' + q, SH[q], EL[q], 'body')
    m.bone('arm2' + q, EL[q], WR[q], 'arm1' + q)
    m.bone('hand' + q, WR[q], WR[q] + unit(WR[q] - EL[q]) * .12, 'arm2' + q)
    m.bone('leg1' + q, HIP[q], KN[q], 'hips')
    m.bone('leg2' + q, KN[q], AN[q], 'leg1' + q)
    m.bone('foot' + q, AN[q], AN[q] + V3(0, -.16, -.13), 'leg2' + q)

def steel(flutes=0, rims=(), belt=(), c=STEEL, hi=EDGE, fan=0., extra=None):
    """Blackened steel: one long soft light down the middle of the form, few fluted lines, a fine gilt edge; inside nothing but dark."""
    def make(inner):
        def fn(t):
            a, z = np.arctan2(t.wx, -t.wy), t.wz
            r = np.hypot(t.wx, t.wy)
            t.paint(c)
            t.light(.34, S(np.cos(a - .5), .78, 1.), hi)
            t.light(.10, S(np.cos(a + 1.4), .8, 1.), hi)
            t.shade(.55, S(-np.cos(a), -.2, .9), DARK)
            if flutes:                                    # fluting: ridges that spread upwards like a fan
                k = np.abs(((a / (2 * np.pi) * flutes) % 1) - .5) * 2
                w = S(np.cos(a), .15, .5) * (S(z, *fan) if fan else 1)
                t.light(.30, S(k, .80, .95) * w, hi).shade(.45, S(1 - k, .78, .95) * w, DARK).raise_(.004, k * w)
            for z0, w in rims:
                g = t.soft(w / 2 - np.abs(z - z0))
                t.paint(GOLD, g).raise_(.005, g).shade(.7, t.soft(.004 - np.abs(np.abs(z - z0) - w * .75)), DARK)
            for z0 in belt:
                t.shade(.9, t.soft(.006 - np.abs(z - z0 + .05 * np.cos(a) ** 2)), VOID)
                t.light(.35, t.soft(.006 - np.abs(z - z0 - .013 + .05 * np.cos(a) ** 2)), hi)
            if extra:
                extra(t, a, z)
            t.shade(.45, t.hollow, DARK)
            shade_all(t, LO, HI, .72, DARK, .2)
            t.paint(VOID, inner(t))
        return fn
    return make
def tubeshell(bone, R, o, prof, paint_, thick=.012, seg=30, flat=1., warp=None):
    """An open piece of plate, turned: you can look into it from both ends."""
    g = lathe_shell(prof, thick, seg, 4)
    g.v[:, 1] *= flat
    if warp:
        g.v = warp(g.v)
    p = spline(prof, 4)
    lo, hi = p[:, 1].min(), p[:, 1].max()
    def inner(t):
        """Inside is whatever looks towards the axis."""
        return S(-(t.n[:, 0] * t.wx + t.n[:, 1] * t.wy) / np.maximum(np.hypot(t.wx, t.wy), 1e-4), .15, .4)
    m.add(place(g.use('metal'), R, o, paint_(inner)), bone)
def along(a, c, front=(0, -1, 0)):
    """A frame that hangs from a down to c."""
    d = unit(c - a)
    return frame3(np.cross(d, np.cross(np.asarray(front, float), d)), -d)

# ---- breast and back
def keel(v):
    f = v[:, 1] < 0
    v[:, 1] -= f * .050 * np.clip(1 - np.abs(v[:, 0]) / .13, 0, 1) * S(v[:, 2], .02, .20) * S(-v[:, 2], -.46, -.30)
    return v
def emblem(t, a, z):
    sign(t, (0, .285), .20, 'back', raised=.006)
    l = t.soft(.0045 - np.abs(t.wx)) * (t.n[:, 1] < 0) * (z > .06) * (z < .43)
    t.light(.5, l, '#c9d6ea')
tubeshell('body', Rb, WAI, [(.150, .0), (.146, .05), (.185, .16), (.232, .28), (.236, .37), (.185, .455), (.130, .490)], steel(26, ((.012, .020), (.478, .020)), (), fan=(.05, .20), extra=emblem), .014, 52, .80, keel)
# gorget, wide open above: here one looks down into the dark
tubeshell('body', Rb @ turn3(-4), at(0, .005, .455), [(.150, -.01), (.128, .035), (.118, .085), (.140, .125)], steel(0, ((.112, .018),), (.045,)), .012, 34, .86)
# waist: three lames and a bell, open below
tubeshell('hips', Rb, at(0, 0, -.075), [(.142, .0), (.164, -.055), (.200, -.13), (.232, -.20), (.250, -.265)], steel(0, ((-.250, .022),), (-.07, -.14, -.205)), .012, 44, .84)
for a in (-34, 34):
    r = math.radians(a)
    n, s_ = V3(math.sin(r), -math.cos(r), 0), V3(math.cos(r), math.sin(r), 0)
    c = [[n * .215 + s_ * k * .075 + V3(0, 0, -.235), n * .238 + s_ * k * .092 + V3(0, 0, -.32), n * (.236 - .012 * abs(k)) + s_ * k * .080 + V3(0, 0, -.43), n * .222 + s_ * k * .024 + V3(0, 0, -.52 + .03 * abs(k))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c, .012, 4, 3)
    def tas(t, sh=sh):
        gilded(sh, STEEL, .012, line=False, lo=LO, hi=HI, low=.75)(t)
    m.add(place(sh.use('metal'), Rb, at(0, 0, -.075), lambda t, sh=sh: plate_steel(t, sh)), 'hips')
def plate_steel(t, g, rim=.013):
    u, v = t.x, t.y
    d = np.minimum(np.minimum(u + g.W / 2, g.W / 2 - u), np.minimum(v, g.H - v))
    t.paint(STEEL).light(.34, S(1 - np.abs(u / g.W - .10) * 5, 0, 1), EDGE).shade(.5, S(np.abs(u) / (g.W / 2), .5, 1), DARK)
    t.light(.5, t.soft(.003 - np.abs(u)) * (d > rim * 2), '#c9d6ea')
    k = t.soft(rim - d)
    t.paint(GOLD, k).raise_(.005, k).shade(.7, t.soft(.0035 - np.abs(d - rim * 1.4)), DARK)
    t.shade(.4, t.hollow, DARK)
    shade_all(t, LO, HI, .75, DARK, .2)

# ---- limbs: every piece ends before the next begins
for q, sg in (('.L', 1), ('.R', -1)):
    # shoulder: one great smooth shell with a standing rim, one lame under it
    Rp = frame3(unit((sg * .82, -.56, .05)), (sg * .22, .05, .97))
    for i, (k_, dz) in enumerate(((1., 0), (.86, -.085))):
        c = [[V3(k * .155 * k_, .13 - .045 * abs(k), .085 + dz), V3(k * .205 * k_, .0, .115 - .045 * abs(k) + dz), V3(k * .195 * k_, -.115 + .02 * abs(k), .030 - .045 * abs(k) + dz), V3(k * .135 * k_, -.155 + .04 * abs(k), -.085 + dz + .02 * abs(k))] for k in (-1, -.6, 0, .6, 1)]
        sh = shell(c, .013, 6, 4)
        m.add(place(sh.use('metal'), Rp, SH[q] + V3(sg * .015, 0, .035), lambda t, sh=sh: plate_steel(t, sh)), 'body' if i == 0 else 'arm1' + q)
    a, c = SH[q], EL[q]
    L = np.linalg.norm(c - a)
    tubeshell('arm1' + q, along(a, c), a, [(.062, -.09), (.070, -.15), (.066, -L + .125), (.074, -L + .100)], steel(0, ((-L + .110, .014),)), .010, 24)
    # elbow: only a cup and its wing; behind it one sees through
    c_ = [[V3(k * .058, -.010, .075 - .02 * abs(k)), V3(k * .080, -.060 + .02 * abs(k), .035), V3(k * .088, -.080 + .03 * abs(k), -.010), V3(k * .062, -.045 + .01 * abs(k), -.070 + .02 * abs(k))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c_, .011, 4, 3)
    out = unit((sg * .75, .45, -.10))
    m.add(place(sh.use('metal'), frame3(out, unit(a - c)), c, lambda t, sh=sh: plate_steel(t, sh, .010)), 'arm1' + q)
    a, c = EL[q], WR[q]
    L = np.linalg.norm(c - a)
    tubeshell('arm2' + q, along(a, c), a, [(.066, -.100), (.080, -.14), (.070, -L * .72), (.060, -L * .86), (.062, -L + .03)], steel(0, ((-.108, .013),), ()), .010, 24, 1.)
    # the cuff of the gauntlet opens like a cup: dark inside
    d = unit(c - a)
    Rg = along(a, c)
    tubeshell('hand' + q, Rg, c, [(.105, .125), (.080, .070), (.054, .010), (.052, -.03)], steel(0, ((.112, .016),)), .010, 28)
    a, c = HIP[q], KN[q]
    L = np.linalg.norm(c - a)
    tubeshell('leg1' + q, along(a, c), a, [(.098, -.10), (.112, -.17), (.090, -L * .78), (.080, -L + .055)], steel(14, ((-.112, .015), (-L + .066, .014)), ()), .011, 28)
    c_ = [[V3(k * .055, -.055 + .02 * abs(k), .095 - .02 * abs(k)), V3(k * .088, -.100 + .03 * abs(k), .040), V3(k * .092, -.112 + .035 * abs(k), -.015), V3(k * .055, -.072 + .015 * abs(k), -.095 + .02 * abs(k))] for k in (-1, -.5, 0, .5, 1)]
    sh = shell(c_, .011, 4, 3)
    m.add(place(sh.use('metal'), along(a, AN[q]), c, lambda t, sh=sh: plate_steel(t, sh, .011)), 'leg2' + q)
    a, c = KN[q], AN[q]
    L = np.linalg.norm(c - a)
    def calf(v):
        v[:, 1] += (v[:, 1] > 0) * .030 * np.exp(-((v[:, 2] + .15) / .09) ** 2)
        v[:, 1] -= (v[:, 1] < 0) * .014 * np.clip(1 - np.abs(v[:, 0]) / .04, 0, 1)
        return v
    tubeshell('leg2' + q, along(a, c), a, [(.076, -.10), (.082, -.17), (.066, -L * .72), (.050, -L * .92), (.058, -L + .005)], steel(0, ((-L + .018, .013),), ()), .010, 28, 1., calf)
    # sabaton: long and pointed, hangs down
    Rf = frame3(unit((sg * .10, -.82, -.57)), (0, -.5, .8))
    ft = hull([(-.050, .046, .075, .055, 0), (-.030, .052, .080, .060, .01), (.010, .046, .060, .055, .010), (.045, .040, .040, .045, 0), (.05, .02, .02, .02, 0)], 26, .85, 3)
    ft.v[:, 1] -= .205 * S(-ft.v[:, 1], .02, .085) * S(-ft.v[:, 2], -.04, .02)
    ft.v[:, 0] *= 1 - .80 * S(-ft.v[:, 1], .09, .29)
    def sab(t):
        t.paint(STEEL).light(.35, S(t.n[:, 2], .3, .9), EDGE)
        for y in (-.045, -.090, -.135, -.18):
            t.shade(.9, t.soft(.0045 - np.abs(t.wy - y + .25 * np.abs(t.wx))) * (t.n[:, 2] > -.1), VOID)
        t.paint(VOID, t.soft(t.wz - .040))
        t.shade(.5, t.hollow, DARK)
    m.add(place(ft.use('metal'), Rf, AN[q] + V3(0, -.01, -.045), sab), 'foot' + q)

def gauntlet(q, sg, grip):
    """Closed fist of steel: a block of plates, the fingers four hard steps."""
    d = unit(WR[q] - EL[q])
    R = frame3(d, (0, 0, 1) if q == '.L' else np.cross(grip, d))
    g = block((.105, .130, .088), (.86, .90), .028, 3)
    def fp(t):
        t.paint(STEEL).light(.32, S(t.n[:, 2], .2, .9), EDGE)
        k = np.abs(((t.wx / .0262 + .5) % 1) - .5) * .0262
        fr = S(-t.wy, -.005, .01)
        t.shade(.95, t.soft(.0032 - (.0131 - k)) * fr, VOID)
        for y in (-.012, -.042):
            t.shade(.9, t.soft(.0032 - np.abs(t.wy - y)) * (t.n[:, 2] > .1), VOID)
        t.paint(GOLD, t.soft(.006 - np.abs(t.wy + .024)) * (t.n[:, 2] > .3))
        t.shade(.4, t.hollow, DARK)
    m.add(place(g.use('metal', 180), R, WR[q] + d * .078, fp), 'hand' + q)
    th = tube([V3(-sg * .040, .010, -.02), V3(-sg * .066, -.030, -.022), V3(-sg * .035, -.066, -.036)], [.018, .018, .014], 10, 4, sharp=180).use('metal')
    m.add(place(th, R, WR[q] + d * .078, lambda t: t.paint(STEEL).shade(.4, t.hollow, DARK)), 'hand' + q)
    return WR[q] + d * .078
SWD = unit((-.10, -.60, -.80))                            # the point of the sword hangs forward and down
Rs = frame3(np.cross(SWD, (1, 0, 0)), -SWD)
GP = gauntlet('.R', -1, SWD)
gauntlet('.L', 1, None)

# ---- helm: a tall sallet. In front it is open from brow to chin, and there is only darkness
HO = NECK + V3(0, -.01, .100)
ANG = np.radians(np.linspace(60, 300, 25))
def hprof(z):
    return np.interp(z, [-.06, -.02, .08, .18, .26, .33, .38, .40], [.135, .118, .118, .126, .120, .092, .048, .004]), np.interp(z, [-.06, 0, .15, .30, .40], [.175, .140, .142, .120, .0])
cv = []
for a in ANG:                                             # the skirt of the helm, back and sides, drawn out behind
    c = []
    for z in (-.075, -.03, .04, .12, .19):
        w, b = hprof(z)
        tail_ = S(-math.cos(a), -.2, 1.) * S(-z, -.05, .075)
        c.append(V3(w * math.sin(a), -math.cos(a) * (b if math.cos(a) < 0 else w * 1.12) + .11 * tail_, z - .055 * tail_))
    cv.append(c)
sk = shell(cv, .012, 2, 4)
def hel(t, g):
    plate_steel(t, g, .011)
    n = (t.n @ Rn)
    d = (t.w - HO) @ Rn
    ins = S(-(n[:, 0] * d[:, 0] + n[:, 1] * d[:, 1]) / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-3), .1, .35)
    t.paint(VOID, ins)
m.add(place(sk.use('metal'), Rn, HO, lambda t, g=sk: hel(t, g)), 'head')
dm = hull([(.165, .124, .150, .138, .012), (.20, .127, .152, .138, .014), (.27, .116, .134, .122, .016), (.33, .090, .100, .094, .014), (.375, .052, .058, .054, .008), (.395, .010, .010, .010, 0)], 40)
def dome(t):
    t.paint(STEEL)
    a = np.arctan2(t.wx, -t.wy)
    t.light(.38, S(np.cos(a - .6), .72, 1.) * S(-t.wz, -.36, -.22), EDGE).shade(.5, S(-np.cos(a), -.1, .9), DARK)
    k = np.abs(((a / (2 * np.pi) * 16) % 1) - .5) * 2
    t.light(.26, S(k, .80, .95) * S(t.wz, .20, .25), EDGE).shade(.4, S(1 - k, .8, .95) * S(t.wz, .20, .25), DARK)
    g = t.soft(.011 - np.abs(t.wz - .186))
    t.paint(GOLD, g).raise_(.005, g)
    t.paint(VOID, S(-t.n[:, 2], .6, .8) * (t.wz < .18))
    shade_all(t, .8, HI, .85, DARK, .2)
m.add(place(dm.use('metal'), Rn, HO, dome), 'head')
br = shell([[V3(k * .124, -.164 + .158 * abs(k) ** 1.9, .176 - .016 * (1 - abs(k)) ** 2), V3(k * .128, -.180 + .172 * abs(k) ** 1.9, .206), V3(k * .112, -.146 + .150 * abs(k) ** 1.9, .246)] for k in (-1, -.7, -.35, 0, .35, .7, 1)], .012, 3, 3)
m.add(place(br.use('metal'), Rn, HO, lambda t, g=br: plate_steel(t, g, .010)), 'head')                                               # the hard brow over the opening
ch = shell([[V3(k * .118, -.118 + .120 * abs(k) ** 1.8, -.070), V3(k * .122, -.162 + .152 * abs(k) ** 1.8, -.035), V3(k * .118, -.158 + .150 * abs(k) ** 1.8, .004 + .050 * abs(k) ** 1.5)] for k in (-1, -.7, -.35, 0, .35, .7, 1)], .012, 3, 3)
m.add(place(ch.use('metal'), Rn, HO, lambda t, g=ch: plate_steel(t, g, .010)), 'head')                                               # and the chin piece under it
m.add(place(lathe([(0, 0), (.100, 0), (.100, .012), (0, .012)], 26, 1).move(0, 0, .172).paint(VOID).use('cloth'), Rn, HO), 'head')
# one long plume of dark red horsehair
pl = tube([HO + Rn @ V3(0, .02, .375), HO + Rn @ V3(0, .05, .47), HO + Rn @ V3(0, .20, .50), HO + Rn @ V3(0, .36, .36), HO + Rn @ V3(0, .43, .12), HO + Rn @ V3(0, .44, -.12)], [(.020, .020), (.036, .040), (.054, .062), (.056, .064), (.046, .052), (.006, .006)], 16, 6, sharp=180)
m.bone('plume1', HO + Rn @ V3(0, .10, .47), HO + Rn @ V3(0, .36, .36), 'head')
m.bone('plume2', HO + Rn @ V3(0, .36, .36), HO + Rn @ V3(0, .44, -.12), 'plume1')
def hair(t):
    t.paint(t.ramp(t.z, [(0, CLOTH2), (.3, CLOTH), (.8, '#7e1a34')]))
    k = np.abs(((t.around() / .030 + .3 * np.sin(t.z * 9)) % 1) - .5) * 2
    t.shade(.5, S(k, .55, 1), CLOTH2).raise_(.005, 1 - k)
q_ = pl.p0[:, 2] / pl.p0[:, 2].max()
k1, k2 = S(q_, .10, .34), S(q_, .48, .72)
m.own(velvet(pl).brush(hair), ['head', 'plume1', 'plume2'], np.stack([1 - k1, k1 - k2, k2]))

# ---- the sword: as long as he is tall in the body, plain, with one gold line
sw = blade([V3(0, 0, -.10), V3(0, 0, -.30), V3(0, 0, -.80), V3(0, 0, -1.24), V3(0, 0, -1.42)], [.040, .044, .038, .028, 0], .13, 6, base='#8794a8', edge='#dfe8f4', core=GOLD, lo=-.6, hi=1.2)
def swp(t):
    q = np.abs(t.x) / np.interp(t.z, [0, .2, .7, 1.14, 1.32], [.040, .044, .038, .028, .004])
    t.paint('#6f7d92').light(.4, S(t.x, .0, .03), '#dfe8f4').shade(.4, S(-t.x, .0, .03), DARK)
    t.paint('#e8eff8', S(q, .72, .84))
    g = t.soft(.0055 - np.abs(t.x)) * (t.z < .80)
    t.paint(GOLD, g).raise_(-.003, g)
m.add(place(sw, Rs, GP, None).use('metal').brush(swp), 'hand.R')
cg = tube([V3(-.21, 0, -.125), V3(-.11, 0, -.085), V3(0, 0, -.080), V3(.11, 0, -.085), V3(.21, 0, -.125)], [.010, .017, .024, .017, .010], 12, 5, sharp=180).use('metal')
m.add(place(cg, Rs, GP, lambda t: t.paint(GOLD).shade(.45, t.hollow, UMBER)), 'hand.R')
hl = tube([V3(0, 0, -.08), V3(0, 0, .08), V3(0, 0, .22)], [.019, .017, .015], 12, 3, sharp=180).use('bone')
m.add(place(hl, Rs, GP, lambda t: t.paint(CLOTH2).shade(.6, S(np.abs((((t.wz + t.around() * .5) / .03) % 1) - .5) * 2, .7, 1), VOID)), 'hand.R')
m.add(place(ball((.034, .020, .034), 18, 10).move(0, 0, .245).use('metal'), Rs, GP, lambda t: t.paint(GOLD).shade(.4, t.hollow, UMBER)), 'hand.R')

# ---- a long cloak, torn along the hem, hung on two gold clasps; the inside nearly black
back_, side_ = unit(Rb @ V3(0, 1, 0) * (1, 1, 0)), unit(Rb @ V3(1, 0, 0) * (1, 1, 0))
CT = at(0, .16, .47)
way = spline([CT - back_ * .02, CT + back_ * .07 + V3(0, 0, -.16), CT + back_ * .13 + V3(0, 0, -.55), CT + back_ * .20 + V3(0, 0, -1.02), CT + back_ * .32 + V3(0, 0, -1.50)], 6)
BZ = [0, .33, .66, 1.]
pt = lambda q: np.array([np.interp(q * (len(way) - 1), range(len(way)), way[:, j]) for j in range(3)])
for i in range(3):
    m.bone(f'cape{i + 1}', pt(BZ[i]), pt(BZ[i + 1]), 'body' if i == 0 else f'cape{i}')
NX = 33
tear = np.interp(np.linspace(-1, 1, NX), np.linspace(-1, 1, 14), [.90, .78, .97, .84, 1.0, .74, .93, 1.0, .80, .96, .72, 1.0, .83, .94])
cols = []
for i, a in enumerate(np.linspace(-1, 1, NX)):
    c = []
    for v in np.linspace(0, 1, 13):
        q = v * tear[i]
        w = np.interp(q, [0, .12, .5, 1], [.215, .285, .36, .50])
        c.append(pt(q) + side_ * a * w - back_ * (.13 * abs(a) ** 2.4) + back_ * .040 * S(q, .1, .6) * math.cos(a * 15))
    cols.append(c)
cp = loft(cols, res=1, cross=1, sharp=180)
u_, v_ = np.meshgrid(np.linspace(-1, 1, NX), np.linspace(0, 1, 13), indexing='ij')
cp.p0 = np.stack([u_.ravel(), v_.ravel(), (v_ * tear[:, None]).ravel()], 1)
cp = velvet(cp.solidify(.014))
def cloak(t):
    out_ = S(t.n @ back_, -.05, .1)
    fd = .5 + .5 * np.cos(t.x * 15)
    t.paint(CLOTH).shade(.62, (1 - fd) ** 1.4 * S(t.z, .05, .4), CLOTH2).light(.16, S(fd, .8, 1) * S(t.z, .1, .4), '#d06078')
    e = (1 - t.y) * 1.5
    t.paint(GOLD, t.soft(.007 - np.abs(e - .055)) * out_)
    x, z = t.x * .33, -t.z * 1.5
    w0, n0 = t.w, t.n
    t.w = np.stack([x, x * 0, z], 1).astype(np.float32)
    t.n = np.stack([x * 0, np.where(out_ > .5, 1., -1.), x * 0], 1).astype(np.float32)
    sign(t, (0, -.62), .34, 'back')
    t.w, t.n = w0, n0
    t.paint('#12040a', 1 - out_)
    t.shade(.4, S(t.z, .6, 1.05), CLOTH2)
    t.shade(.3, t.hollow, CLOTH2)
z = cp.p0[:, 2]
b1, b2, b3 = S(z, .03, .16), S(z, .25, .42), S(z, .58, .75)
m.own(cp.brush(cloak), ['body', 'cape1', 'cape2', 'cape3'], np.stack([1 - b1, b1 - b2, b2 - b3, b3]))
for sg in (1, -1):
    m.add(lathe([(0, .014), (.030, .010), (.036, 0), (0, 0)], 20, 2).aim(CT + side_ * sg * .20 - back_ * .035 + V3(0, 0, .015), unit(back_ * .3 + V3(0, 0, 1))).use('metal').paint(GOLD), 'body')

# ---- the stage
C0 = V3(0, .0, 2.98)
ends = cross_piece(m, C0, .86, .029)
def sol(b, mass, box=(.14, .14, .3), feet=(), r=.06):
    m.solid(b, mass, box, None, feet, r)
sol('body', 3.2, (.45, .35, .5), [at(x, y, zz) for x, y, zz in ((.24, 0, .3), (-.24, 0, .3), (0, .2, .3), (0, -.22, .3), (0, .1, .5))], .18)
sol('hips', 1.4, (.45, .4, .3), [at(x, y, -.28) for x, y in ((.24, 0), (-.24, 0), (0, .2), (0, -.2))], .15)
m.solid('head', 1.1, (.27, .35, .45), HO + (0, 0, .18), [HO + V3(*p) for p in ((0, -.18, .1), (.13, 0, .15), (-.13, 0, .15), (0, .2, -.1), (0, 0, .4))], .13)
m.link('hips', 'body', at(0, 0, -.02), None, 30, 6)
m.link('head', 'body', NECK, None, 45, 3.)
for q, sg in (('.L', 1), ('.R', -1)):
    sol('arm1' + q, .6, feet=[EL[q]], r=.05)
    sol('arm2' + q, .5, feet=[WR[q]], r=.05)
    if q == '.L':
        m.solid('hand.L', .4, (.12, .14, .12), WR[q] + unit(WR[q] - EL[q]) * .07, [WR[q] + unit(WR[q] - EL[q]) * .14], .05)
    else:
        m.solid('hand.R', 1.0, (.4, .4, .9), GP + SWD * .35, [GP + SWD * 1.42, GP - SWD * .27], 0)
    m.link('arm1' + q, 'body', SH[q], None, 120, 5.)
    m.link('arm2' + q, 'arm1' + q, EL[q], None, 100, 5.)
    m.link('hand' + q, 'arm2' + q, WR[q], None, 75, 14.)
    sol('leg1' + q, .9, (.16, .16, .42), [KN[q] + V3(0, -.08, 0)], .07)
    sol('leg2' + q, .7, (.14, .14, .42), [], .06)
    m.solid('foot' + q, .5, (.1, .3, .12), AN[q] + V3(0, -.09, -.08), [AN[q] + V3(0, -.24, -.18), AN[q] + V3(.05, .03, -.09), AN[q] + V3(-.05, .03, -.09)], .05)
    m.link('leg1' + q, 'hips', HIP[q], None, 70, 1.2)
    m.link('leg2' + q, 'leg1' + q, KN[q], 'x', (-14, 100), 1.0)
    m.link('foot' + q, 'leg2' + q, AN[q], 'x', (-30, 45), 1.5)
for i in range(3):
    m.solid(f'cape{i + 1}', .16, (.7, .06, .5), None, [m.bones[f'cape{i + 1}'][1]], 0)
    m.link(f'cape{i + 1}', 'body' if i == 0 else f'cape{i}', m.bones[f'cape{i + 1}'][0], None, 48, (.9, .7, .5)[i])
for a, p_, mu in (('plume1', 'head', 7.), ('plume2', 'plume1', 1.2)):
    sol(a, .05, (.08, .08, .3), r=0)
    m.link(a, p_, m.bones[a][0], None, 50, mu)
m.thread('sho.L', 'body', SH['.L'] + V3(.02, .0, .155), 'cross', ends[2], r=.0125, bead=.026)
m.thread('sho.R', 'body', SH['.R'] + V3(-.02, .0, .155), 'cross', ends[3], r=.0125, bead=.026)
m.thread('hand.L', 'arm2.L', WR['.L'] + V3(.01, -.02, .068), 'cross', ends[0], r=.0125, bead=.024)
m.thread('hand.R', 'arm2.R', WR['.R'] + V3(0, -.02, .068), 'cross', ends[1], r=.0125, bead=.024)
m.thread('head', 'head', HO + Rn @ V3(0, -.02, .400), 'cross', C0, r=.0125, bead=.022)
m.thread('knee.L', 'leg1.L', KN['.L'] + V3(0, -.09, .03), 'cross', C0 + V3(.1, -.2, 0), show=False)
m.thread('knee.R', 'leg1.R', KN['.R'] + V3(0, -.09, .03), 'cross', C0 + V3(-.1, -.2, 0), show=False)
m.threads['knee.R']['L'] += .02
m.drag, m.air = 4.5, 1.2

m.bone('fx_arc', (0, -2.7, 1.15), (0, -2.7, 1.6), 'root')
m.bone('fx_ring', (0, -2.7, 0), (0, -2.7, .3), 'root')
m.add(sweep_arc(1.0, 1.42, -25, 165, '#e6ecff', .80).rot(0, 20, 0).rot(0, 0, 60).move(0, -2.6, 1.1), 'fx_arc')
m.add(ripple(.85, .16, '#e6ecff', .6), 'fx_ring')
drapes(m, 1.95, 2.0, -1.1, .05)

m.stance({})
m.hang(200)
m.act('idle', 120, move={'cross': dict(loc={0: (0, 0, 0), 30: (.03, 0, .02), 60: (0, 0, 0), 90: (-.03, 0, .02), 120: (0, 0, 0)}, rot={0: (0, 0, 0), 30: (1, 3, 5), 60: (0, 0, 0), 90: (1, -3, -5), 120: (0, 0, 0)})},
      pull={'hand.L': {0: 0, 34: 0, 56: -.10, 78: -.10, 104: 0, 120: 0}, 'head': {0: 0, 40: -.025, 80: 0, 120: 0}}, aim={'head': {0: (0, 0, 0), 30: (0, 0, 9), 90: (0, 0, -9), 120: (0, 0, 0)}}, loop=True)
H = 'hand.R'
m.act('attack', 78, move={'cross': dict(loc={0: (0, 0, 0), 13: (.08, .46, .34), 18: (.08, .48, .40), 28: (0, -1.70, -.12), 33: (0, -1.95, -.06), 42: (0, -1.75, .06), 58: (0, -.55, .10), 70: (0, 0, 0)}, rot={0: (0, 0, 0), 13: (-14, 0, -28), 18: (-14, 0, -30), 28: (12, 0, 26), 36: (6, 0, 22), 56: (0, 0, 0)})},
      aim={'arm1.R': {0: (0, 0, 0), 13: (-120, 0, -30), 19: (-128, 0, -28), 28: (-34, 0, 34), 36: (-6, 0, 40), 54: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 13: (-50, 0, 0), 28: (6, 0, 0), 54: (0, 0, 0)}, H: {0: (0, 0, 0), 13: (-46, 0, 0), 20: (-50, 0, 0), 28: (-8, 0, 0), 36: (6, 0, 0), 54: (0, 0, 0)},
           'arm1.L': {0: (0, 0, 0), 14: (-20, 0, 20), 28: (26, 0, -10), 52: (0, 0, 0)}, 'head': {0: (0, 0, 0), 14: (-8, 0, 18), 28: (-8, 0, -20), 52: (0, 0, 0)}},
      grip={'arm1.R': {0: 1, 8: 9, 40: 9, 58: 1}, 'arm2.R': {0: 1, 8: 9, 40: 9, 58: 1}, H: {0: 1, 8: 3, 40: 3, 58: 1}}, pull={'hand.R': {0: 0, 8: .9, 44: .9, 62: 0}, 'hand.L': {0: 0, 28: .15, 54: 0}}, carry=('cross', {0: .4, 16: .72, 36: .82, 78: .88}),
      fx=[dict(bone='fx_arc', start=23, peak=28, hold=31, end=41), dict(bone='fx_ring', start=28, peak=36, hold=37, end=48)], hit=28)
m.act('defend', 68, move={'cross': dict(loc={0: (0, 0, 0), 9: (0, .08, .08), 16: (0, .20, -.06), 46: (0, .20, -.06), 60: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-6, 0, 12), 46: (-6, 0, 12), 60: (0, 0, 0)})},
      aim={'arm1.R': {0: (0, 0, 0), 14: (-34, 0, 40), 46: (-34, 0, 40), 60: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 14: (-24, 0, 26), 46: (-24, 0, 26), 60: (0, 0, 0)}, H: {0: (0, 0, 0), 14: (30, 24, 0), 46: (30, 24, 0), 60: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 14: (-26, 0, -34), 46: (-26, 0, -34), 60: (0, 0, 0)}},
      grip={k: {0: 1, 8: 6, 48: 6, 62: 1} for k in ('arm1.R', 'arm2.R', 'arm1.L')}, pull={'hand.R': {0: 0, 10: .3, 48: .3, 62: 0}, 'hand.L': {0: 0, 12: -.12, 46: -.12, 60: 0}}, carry=('cross', {0: .5}), bones=lambda f: draw_drapes(f, (6, 16), (45, 57)), guard=(16, 45))
SL = {'hand.L': .8, 'hand.R': .8, 'head': .30, 'knee.L': .8, 'knee.R': .8, 'sho.L': .10, 'sho.R': .10}
m.act('summon', 74, move={'cross': dict(loc={0: (0, .1, 2.3), 24: (0, 0, 0), 30: (0, 0, -.14), 40: (0, 0, -.08), 52: (0, 0, .08), 62: (0, 0, 0)}, rot={0: (0, 10, 34), 24: (0, -4, 6), 40: (0, 0, 0)})}, pull={k: {0: v, 36: v, 50: -.05, 62: 0} for k, v in SL.items()}, grip={'*': {0: .05, 36: .05, 52: 1.8, 66: 1}, H: {0: 1}}, carry=('cross', {0: .4}), limp=60)
m.act('hit', 42, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .26, .04), 14: (0, .14, -.08), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-16, 6, 8), 14: (6, -4, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .05, 14: .05, 26: 2, 36: 1}, H: {0: 1}}, pull={k: {0: 0, 3: v * .5, 13: v * .5, 25: 0} for k, v in SL.items()}, push={'body': {0: (0, 0, 0), 1: (0, 50, 8), 5: (0, 0, 0)}})
m.act('defeat', 92, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 32: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (0, 8, 0), 32: (0, -6, 0)})}, cut={'hand.L': 7, 'hand.R': 11, 'knee.L': 14, 'knee.R': 15, 'sho.R': 19, 'sho.L': 25, 'head': 30}, free={'cross': 38},
      grip={'*': {0: 1, 8: .5, 24: .03, 40: 0}}, push={'body': {0: (0, 0, 0), 34: (0, 0, 0), 38: (6, 5, 0), 50: (0, 0, 0)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.4, ao_tint=DARK, card=dict(clip='idle', frame=60, yaw=26, pitch=-8, zoom=1.35, shift=(0, -.03), fov=38), soft=0)
