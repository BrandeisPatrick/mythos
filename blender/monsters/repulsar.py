"""Repulsar, Silverback of the Two Hammers: a whole silverback of dark steel. Its forearms end in open coils; its fists hover free in the field in front of them and strike like two hammers."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('repulsar', 'Repulsar, Silverback of the Two Hammers', centre=(0, -.1, 1.35), level=6, atk=2600, defense=2000, attribute='THUNDER', range='melee', reach=4.6,
          lore='It was built to set the anchors of the dock, one blow each. The fists have never touched its arms. When it sleeps, they lie in front of the door.')
m.info['type'] = 'Magnetic Beast'
R3 = 4.6                                                                     # where the hammers come down
m.bone('hips', (0, .70, 1.05), (0, .70, 1.35), 'rig')
m.bone('chest', (0, .35, 1.30), (0, -.15, 1.75), 'hips')
m.bone('head', (0, -.42, 1.98), (0, -.80, 2.05), 'chest')
m.bone('jaw', (0, -.66, 1.90), (0, -.95, 1.78), 'head')
SH, EL, WR, FI = A(.70, -.12, 1.84), A(1.06, -.02, 1.30), A(1.04, -.44, .96), A(1.10, -1.42, .56)
HI, KN, AN = A(.34, .72, .98), A(.58, .30, .66), A(.56, .66, .17)
for q, s in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    m.bone('au' + s, SH * f, EL * f, 'chest'); m.bone('al' + s, EL * f, WR * f, 'au' + s)
    m.bone('fist' + s, FI * f, FI * f + A(0, 0, .3), 'root')
    m.bone('lu' + s, HI * f, KN * f, 'hips'); m.bone('ll' + s, KN * f, AN * f, 'lu' + s); m.bone('ft' + s, AN * f, AN * f + A(0, -.3, -.1), 'll' + s)
    m.ik('ft' + s, ('lu' + s, 'll' + s, 'ft' + s))

# ================================================================ the body, one skin
L = {'hips': [[(0, .92, 1.00, .34, .32), (0, .62, 1.12, .46, .40)], [(0, .55, .95, .40, .28), (0, .30, 1.02, .44, .32)]],
     'chest': [[(0, .40, 1.28, .52, .44), (0, .05, 1.50, .66, .52), (0, -.24, 1.62, .62, .46)], [(.30, -.45, 1.55, .27, .24), (.30, -.36, 1.74, .30, .22)], [(-.30, -.45, 1.55, .27, .24), (-.30, -.36, 1.74, .30, .22)],
               [(.55, .02, 1.92, .24, .20), (0, -.12, 2.02, .34, .20), (-.55, .02, 1.92, .24, .20)]]}
for q, s in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1)
    L['au' + s] = [[(*(SH * f), .31), (*((SH * .5 + EL * .5) * f + A(q * .05, .02, .02)), .27), (*(EL * f), .20)]]
    L['al' + s] = [[(*(EL * f), .20), (*((EL * .55 + WR * .45) * f + A(q * .04, .02, 0)), .275), (*(WR * f), .23)]]
    L['lu' + s] = [[(*(HI * f), .33), (*((HI * .5 + KN * .5) * f), .30), (*(KN * f), .20)]]
    L['ll' + s] = [[(*(KN * f), .195), (*((KN * .5 + AN * .5) * f + A(0, .04, 0)), .185), (*(AN * f), .13)]]
    L['ft' + s] = [[(*(AN * f + A(0, .06, -.04)), .13, .11), (*(AN * f + A(q * .03, -.18, -.07)), .17, .10), (*(AN * f + A(q * .05, -.40, -.09)), .16, .075)]]
g = melted(L, .034, 5, 10500, .10)


def hide(t):
    x, y, z, n = t.wx, t.wy, t.wz, t.n
    ax = np.abs(x)
    steel(t)
    trunk = t.soft(.62 - ax, .06) * t.soft(z - .75)
    # the silver back: a saddle of ivory plates that overlap towards the hips
    u = y + (z - 1.6) * .25                                                  # way along the back
    half = np.interp(y, [-.35, -.10, .35, .80, 1.10], [.16, .40, .47, .34, .16])
    sad = half - ax
    up_ = smoothstep(n[:, 2] + .55 * np.clip(n[:, 1], 0, 1), .30, .42) * t.soft(y + .34) * trunk
    k = ((y + ax * .35 + .10) / .185) % 1
    t.paint(t.ramp(n[:, 2] * .7 + n[:, 1] * .3, IVORY), t.soft(sad) * up_)
    t.shade(.45, t.soft(sad) * up_ * t.soft(.20 - k, .15), '#33507a')
    groove(t, (np.minimum(k, 1 - k)) * .185, .010, on=t.soft(sad) * up_)
    t.paint('#050912', t.soft(.024 - np.abs(sad)) * up_); t.paint(CYAN, t.soft(.010 - np.abs(sad)) * up_)
    groove(t, x, .009, on=t.soft(sad) * up_)
    # chest and belly
    fr = smoothstep(-n[:, 1], .15, .35) * trunk * t.soft(-y + .30)
    pec = z - (1.36 + .10 * np.cos(ax * 5.2))
    groove(t, pec, .016, on=fr * t.soft(.56 - ax)); groove(t, x, .014, on=fr)
    for z0 in (1.22, 1.08, .94):
        groove(t, z - z0 - ax * .12, .012, on=fr * t.soft(.34 - ax))
    t.shade(.35, fr * t.soft(.34 - ax) * t.soft(1.36 - z), '#050912')
    # limbs: one wide band and a joint line each
    arm = 1 - t.soft(.66 - ax, .04)
    p = np.stack([ax, y, z], 1)
    a = (p - SH) @ unit(EL - SH); groove(t, a - .20, .013, on=arm * t.soft(z - 1.35)); groove(t, a - .44, .013, True, on=arm * t.soft(z - 1.22) * t.soft(p[:, 0] - .75))
    b = (p - EL) @ unit(WR - EL); fo = arm * t.soft(1.42 - z) * t.soft(z - .72) * t.soft(.25 - y)
    out = smoothstep(n[:, 0] * np.sign(x) * .8 + n[:, 2] * .5, .25, .45)
    t.paint(t.ramp(n[:, 2], IVORY), fo * out * t.soft(b - .12) * t.soft(.42 - b)); groove(t, b - .12, .012, on=fo * out); groove(t, b - .27, .010, on=fo * out)
    leg = t.soft(.86 - z) * t.soft(y - .02)
    c_ = (p - KN) @ unit(AN - KN); groove(t, c_ - .06, .012, True, on=leg * t.soft(.72 - z) * t.soft(z - .3)); groove(t, c_ - .36, .012, on=leg)
    for x0 in (.50, .58, .66):
        groove(t, ax - x0 - .03, .010, on=t.soft(.16 - z) * t.soft(.42 - y))


m.add(g.brush(hide))
# shoulder shields: two thick shells
for q in (1, -1):
    f = A(q, 1, 1)
    g = egg((.36, .37, .16), seg=30, rings=12, sq=2.5)
    g.v[:, 2] -= .55 * (g.v[:, 0] ** 2 + g.v[:, 1] ** 2)
    g.aim((SH + A(.13, -.02, .20)) * f, (q * .62, -.10, .78), (0, -1, 0))

    def pad(t):
        steel(t); r = np.maximum(np.abs(t.x) / .36, np.abs(t.y) / .37) + 0 * t.x
        r = (np.abs(t.x / .36) ** 2.5 + np.abs(t.y / .37) ** 2.5) ** .4
        top = t.soft(t.z + .12)
        t.paint(t.ramp(t.n[:, 2], STEEL), top); groove(t, (r - .74) * .36, .014, True, on=smoothstep(t.wz, 1.6, 1.8)); bolts(t, np.abs(t.x) - .22, np.abs(t.y) - .22, .020)
    m.put(plain_(g), 'au.L' if q > 0 else 'au.R', art=pad)

# ================================================================ the head: a high crest, a heavy brow, deep small lights, a broad muzzle
HB = A(0, -.42, 1.98)
HS = 1.24                                                                    # drawn at one size, built a quarter larger
hs = lambda q: (*(HB + (A(*q[:3]) - HB) * HS), *(A(*q[3:]) * HS))
hw = lambda t: (np.abs(t.wx) / HS, HB[1] + (t.wy - HB[1]) / HS, HB[2] + (t.wz - HB[2]) / HS)
h = {'head': [[(0, -.36, 2.03, .235, .22), (0, -.58, 2.07, .225, .20)], [(0, -.10, 2.10, .17, .15), (0, -.30, 2.24, .13, .13), (0, -.48, 2.29, .115, .10), (0, -.66, 2.20, .13, .08)],
              [(.19, -.70, 2.115, .070, .058), (0, -.79, 2.135, .085, .058), (-.19, -.70, 2.115, .070, .058)],
              [(0, -.64, 1.95, .205, .13), (0, -.85, 1.915, .17, .115)], [(0, -.76, 2.06, .075, .05), (0, -.925, 1.985, .105, .055)]]}
g = melted({k: [[hs(q) for q in p] for p in v] for k, v in h.items()}, .024, 3, 4600, .1)


def face(t):
    (x, y, z), n = hw(t), t.n
    steel(t)
    w = np.interp(y, [-.80, -.60, -.30, .1], [.02, .055, .075, .11])
    on_ = smoothstep(n[:, 2], .1, .3) * t.soft(z - 2.14)
    t.paint(t.ramp(n[:, 2], IVORY), t.soft(w - x) * on_); t.paint('#050912', t.soft(.016 - np.abs(w - x)) * on_); t.paint(CYAN, t.soft(.006 - np.abs(w - x)) * on_)
    t.paint('#04070e', t.soft(.054 - np.hypot((x - .105) * .8, (z - 2.045) * 1.25)) * t.soft(-y - .58))
    t.paint('#04070e', t.soft(.024 - np.hypot(x - .046, z - 1.975)) * t.soft(-y - .88))
    groove(t, np.hypot(x * .55, z - 1.83) - .200, .010, on=t.soft(-y - .5) * t.soft(2.03 - z)); groove(t, y + .50 - (z - 2) * .3, .011, on=t.soft(2.12 - z))


m.put(plain_(g).brush(face), 'head')
g = melted({'jaw': [[hs(q) for q in p] for p in ([(.07, -.56, 1.855, .125, .085), (.055, -.80, 1.805, .115, .070), (.04, -.86, 1.805, .10, .062)], [(-.07, -.56, 1.855, .125, .085), (-.055, -.80, 1.805, .115, .070), (-.04, -.86, 1.805, .10, .062)])]}, .026, 3, 1700)


def chin(t):
    x, y, z = hw(t)
    steel(t, GUNMETAL); groove(t, x, .009, on=t.soft(-y - .7)); groove(t, y + .70 - x * .4, .009)


m.put(plain_(g), 'jaw', art=chin)
m.bone('fx_eye', hs((0, -.70, 2.05)), hs((0, -.80, 2.05)), 'head'); m.links['fx_eye'] = None
for q in (1, -1):
    g = egg((.050, .016, .016), seg=16, rings=8).rot(0, -14, 0).aim(hs((q * .105, -.765, 2.046)), (0, 0, 1), (q * .30, -.95, 0))
    m.add(g.use(LIGHT).paint('#dffbff'), 'fx_eye')

# ================================================================ the ends of the arms: an open coil with light inside; and the fists, two clean hammers
FD = unit(FI - WR)
for q, s in ((1, '.L'), (-1, '.R')):
    f = A(q, 1, 1); d = FD * f
    g = turned_on([(-.10, .16), (-.10, .245), (-.02, .275), (.14, .275), (.17, .255), (.17, .185), (.06, .165), (.06, 0)], WR * f, d, 40)
    m.put(plain_(g), 'al' + s, art=lambda t: (steel(t, GUNMETAL), t.paint('#050912', t.soft(.013 - np.abs(((t.z + .02) / .053) % 1 - .5) * .053) * t.soft(.13 - t.z) * t.soft(t.z + .02) * t.soft(np.hypot(t.x, t.y) - .25)), t.paint(CYAN, t.soft(.21 - np.hypot(t.x, t.y)) * t.soft(t.z - .05))))
K = 1.18


def finger(t):
    steel(t); L_ = 1.12 * K
    top = t.soft(t.z - .10) * t.soft(.62 - t.z)
    t.paint(t.ramp(t.n[:, 2] * .6 - t.n[:, 1] * .5, IVORY), t.soft(t.z - .27) * t.soft(.66 - t.z) * smoothstep(t.y, -.03, .02) * t.soft(.075 - np.abs(t.x)))
    for z0 in (.24, .69):
        groove(t, t.z - z0, .012)


def slab_(t):
    steel(t); groove(t, t.z - .16, .012); bolts(t, np.abs(t.x) - .27, t.z - .08, .022, smoothstep(t.n[:, 2], .3, .6))
    t.paint(CYAN, t.soft(.012 - np.abs(t.z - .23)) * t.soft(np.abs(t.y) - .24))


for q, s in ((1, '.L'), (-1, '.R')):
    def at_(g):
        g.v = g.v * K
        return g.rot(16, 0, 0).move(*(FI * A(q, 1, 1)))
    b = 'fist' + s
    m.put(plain_(at_(pebble([(0, .34, .02), (0, .20, .03), (0, -.12, .03), (0, -.20, .02)], [(.26, .22), (.37, .29), (.37, .28), (.33, .24)], 4.2, 28, 4))), b, art=slab_)
    for i in range(4):
        x = (-.285 + .19 * i)
        k = (1., 1.04, 1.02, .95)[i if q < 0 else 3 - i]
        g = pebble([(x, .10, .235), (x, -.14, .275 * k), (x, -.34 * k, .19), (x, -.385 * k, -.02), (x, -.31 * k, -.215), (x, -.12, -.235)], [(.080, .070), (.091, .090), (.093, .096), (.092, .094), (.090, .086), (.080, .070)], 3.4, 18, 4)
        m.put(plain_(at_(g)), b, art=finger)
    g = pebble([(-q * .36, .16, -.02), (-q * .42, -.10, -.06), (-q * .33, -.36, -.20), (-q * .10, -.43, -.26)], [(.10, .10), (.105, .105), (.095, .090), (.078, .074)], 3.0, 18, 4)
    m.put(plain_(at_(g)), b, art=lambda t: (steel(t, GUNMETAL), groove(t, t.z - .34, .012)))
    g = turned_on([(-.06, .10), (-.06, .235), (.05, .245), (.09, .22), (.09, .15), (.04, .14), (.04, 0)], (0, .36, .02), (0, 1, 0), 36)
    m.put(plain_(at_(g)), b, art=lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.17 - np.hypot(t.x, t.y)) * t.soft(t.z - .03))))
    back = A(0, .36, .02) * K
    c, s_ = np.cos(np.radians(16)), np.sin(np.radians(16))
    back = A(0, back[1] * c - back[2] * s_, back[1] * s_ + back[2] * c)
    strand(m, 'f' + 'LR'[q < 0], (WR + FD * .06) * A(q, 1, 1), FI * A(q, 1, 1) + back, 'al' + s, b, r=.155, waist=.6)

# ================================================================ where the hammers come down
for n_, at, r, w, d in (('hit0', (0, -R3, .10), 1.25, .10, .30), ('hit1', (0, -R3, .08), 2.1, .06, 0)):
    m.halo(n_, at, r, d=(0, 0, 1), c=CYAN, w=w, disc=d)
m.halo('drum', (0, -1.0, 1.62), .8, c=CYAN, w=.07)
m.bubble((1.75, 1.85, 1.55), (0, -.10, 1.30))
m.stance({'rig': dict(loc=(0, 0, 0))})
B = lambda z=0, y=0, hip=0, ch=0, hd=0, jaw=0, au=0, al=0, fist=(0, 0, 0), fr=0, sp=0, hz=0: {'hips': dict(loc=(0, y, z), rot=(hip, 0, 0)), 'chest': (ch, 0, 0), 'head': (hd, 0, hz), 'jaw': (jaw, 0, 0), 'au.L': (au, -sp, 0), 'au.R': (au, sp, 0), 'al.L': (al, 0, 0), 'al.R': (al, 0, 0),
    'fist.L': dict(loc=fist, rot=(fr, 0, 0)), 'fist.R': dict(loc=(-fist[0], *fist[1:]), rot=(fr, 0, 0))}
m.play('idle', 110, {28: add_pose(B(-.02, 0, 0, .8, -1, 0, hz=5), {'fist.L': dict(loc=(0, 0, .07)), 'fist.R': dict(loc=(0, 0, -.03))}), 55: B(-.045, 0, 0, 1.6, -1, 0, fist=(0, 0, .02)), 82: add_pose(B(-.02, 0, 0, .8, -1, 0, hz=-5), {'fist.L': dict(loc=(0, 0, -.03)), 'fist.R': dict(loc=(0, 0, .07))})}, loop=True, light={28: 1.12, 55: .92, 82: 1.12})
Y = -(R3 - 1.42)
m.play('attack', 78, {
    12: B(-.10, .10, 4, 5, -6, 2, 14, -10, (0, .30, -.05)),
    22: B(.12, .16, -24, -14, 14, 16, -96, -30, (-.10, .75, 2.25), -40),
    26: B(.14, .14, -26, -16, 16, 18, -104, -30, (-.14, .80, 2.35), -46),
    31: B(-.14, -.30, 12, 10, -14, 20, -38, -34, (-.58, Y, .09), 34),
    33: B(-.17, -.32, 14, 11, -15, 18, -34, -34, (-.58, Y, .15), 30),
    44: B(-.15, -.30, 12, 10, -14, 12, -34, -34, (-.58, Y, .11), 32),
    58: B(-.04, -.08, 2, 2, -2, 2, -16, -12, (-.08, -.45, .16), 4)},
    fxk={'hit0': {30: 0, 34: 1, 42: 1.15, 52: 0}, 'hit1': {31: 0, 40: 1, 50: 1.2, 57: 0}}, light={12: 1.3, 26: 1.7, 31: .8, 44: .9, 58: 1.2}, hit=31)
G = add_pose(B(-.16, .10, 4, 5, 6, 0, -34, -30), {'fist.L': dict(loc=(-.62, .42, .60), rot=(-8, 0, 0)), 'fist.R': dict(loc=(.60, .24, 1.14), rot=(-8, 0, 0))})
m.play('defend', 66, {10: G, 43: G}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43), light={10: 1.3, 43: 1.3})
up = lambda z: {'rig': dict(loc=(0, 0, z))}
m.play('summon', 84, {0: add_pose(B(0, 0, 0, 0, 0, 0, fist=(0, 0, 6)), up(7.5)), 11: add_pose(B(fist=(0, 0, 0), fr=0), up(5.2)), 14: add_pose(B(fist=(0, 0, .10)), up(4)), 17: add_pose(B(), up(2.8)), 24: add_pose(B(.0), up(0)), 28: add_pose(B(-.30, 0, 6, 8, 6), up(0)), 38: B(.05, 0, -14, -12, 6, 18, -30, -30, (0, .3, 1.1), -20),
    43: B(.05, 0, -14, -12, 6, 20, -30, -34, (-.66, .68, 1.0), -20), 48: B(.05, 0, -14, -12, 6, 20, -30, -30, (0, .3, 1.15), -20), 53: B(.05, 0, -14, -12, 6, 22, -30, -34, (-.66, .68, 1.0), -20), 60: B(.03, 0, -10, -8, 4, 16, -24, -20, (0, .05, .9), -14)},
    ik={k: {0: 0., 20: 0., 24: 1.} for k in ('ft.L', 'ft.R')}, light={0: 0, 26: 0, 34: 1.4}, fxk={'drum': {42: 0, 45: 1, 49: 0, 52: 0, 55: 1.1, 60: 0}})
lie = B(-.42, -.05, 10, 20, 24, 8, 14, -22, (0, -.02, -.03), 0)
m.play('defeat', 50, {0: {}, 8: B(.03, .05, -5, -5, -10, 14, -8, 0, (0, 0, .15)), 15: B(-.05, 0, 0, 4, 6, 6, 0, -6, (0, 0, -.03)), 18: B(-.10, 0, 2, 7, 10, 6, 4, -8, (0, 0, -.06)), 21: B(-.18, 0, 4, 10, 12, 6, 6, -10, (0, 0, -.03)), 30: lie, 34: add_pose(lie, {'hips': dict(loc=(0, 0, .03))}), 38: lie, 50: lie}, light={7: 1.3, 11: .4, 13: 0, 50: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=28, yaw=50, pitch=2, zoom=1.06, fov=40, shift=(-.06, .02)))
