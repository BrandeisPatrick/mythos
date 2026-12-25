"""Paladrel, the Knight on Seven Threads - Puppet deck, small. A marionette in the manner of the old knights' theatres: it hangs a hand above the ground."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('paladrel', 'Paladrel, Knight of Six Strings', deck='Puppet', attribute='LIGHT', type='Warrior', level=4, atk=1800, defense=1300, range='melee', reach=3.3, accent='#ffd98a',
           lore='Every night it wins the same battle on the same small stage. When the hall is empty it goes on, because nobody told it that the play is over.')
LO, HI = .13, 1.55
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .70), (0, 0, .86), 'root')
m.bone('chest', (0, 0, .86), (0, 0, 1.14), 'hips')
m.bone('head', (0, 0, 1.17), (0, 0, 1.5), 'chest')
m.bone('cape1', (0, .15, 1.12), (0, .24, .84), 'chest')
m.bone('cape2', (0, .24, .84), (0, .30, .46), 'cape1')
SH, EL, WR = {}, {}, {}
SH['.L'], EL['.L'], WR['.L'] = (.225, 0, 1.07), (.36, .04, .88), (.40, -.17, .87)
SH['.R'], EL['.R'], WR['.R'] = (-.225, 0, 1.07), (-.40, .03, .95), (-.50, -.15, 1.07)
SW = np.array([-.42, -.30, .86]) / np.linalg.norm([-.42, -.30, .86])
for q, sg in (('.L', 1), ('.R', -1)):
    m.bone('arm1' + q, SH[q], EL[q], 'chest')
    m.bone('arm2' + q, EL[q], WR[q], 'arm1' + q)
    d = np.array(WR[q]) - EL[q]
    m.bone('hand' + q, WR[q], np.array(WR[q]) + d / np.linalg.norm(d) * .12, 'arm2' + q)
    m.bone('leg1' + q, (sg * .105, 0, .70), (sg * .125, -.03, .45), 'hips')
    m.bone('leg2' + q, (sg * .125, -.03, .45), (sg * .13, .01, .20), 'leg1' + q)
    m.bone('foot' + q, (sg * .13, .01, .20), (sg * .15, -.16, .15), 'leg2' + q)

# ---- head: one egg of wood; helmet and face are paint, nose and brow are carved
C = (0, -.005, 1.335)
def face(t):
    t.paint(WINE)
    grain(t, 'z', .06, NIGHT, .16)
    chips(t, .034, .22, 4, .3, 'z', (t.wy > -.02) * 1.)
    f = t.shape([(-.105, 1.375), (0, 1.40), (.105, 1.375), (.125, 1.29), (.085, 1.19), (0, 1.155), (-.085, 1.19), (-.125, 1.29)])
    rim = t.shape([(-.105, 1.375), (0, 1.40), (.105, 1.375), (.125, 1.29), (.085, 1.19), (0, 1.155), (-.085, 1.19), (-.125, 1.29)], grow=.018) - f
    t.paint(GOLD, rim).raise_(.006, rim)
    c0 = t.col.copy(); t.paint(IVORY); t.col = c0 * (1 - f[:, None]) + t.col * f[:, None]
    x, y, seen = t._flat('front', 'w')
    for sg in (1, -1):
        t.paint(ROSE, t.soft(.030 - np.hypot(x - sg * .082, y - 1.262), .004) * f * .85)
        t.paint(NIGHT, t.line([(sg * .004, 1.243), (sg * .035, 1.232), (sg * .075, 1.225), (sg * .098, 1.252), (sg * .088, 1.268)], .021, taper=.75) * f)          # the moustache
        t.paint(NIGHT, t.line([(sg * .022, 1.352), (sg * .058, 1.368), (sg * .098, 1.345)], .017, taper=.6) * f)
        t.paint(NIGHT, t.shape([(sg * .018, 1.316), (sg * .052, 1.340), (sg * .098, 1.322), (sg * .060, 1.294)]) * f)
        t.shade(.6, t.line([(sg * .036, 1.213), (sg * .034, 1.160)], .009, res=1) * f, UMBER)                                                                        # the jaw is a piece of its own
    t.paint('#9c2f45', t.line([(-.03, 1.212), (0, 1.207), (.03, 1.212)], .014, taper=.6) * f)
    back = t.soft(t.wy - .01) * S(-np.abs(t.wx), -.021, -.017)
    t.paint(GOLD, back).raise_(.005, back)
    b = t.band(t.wz, 1.415, .034) * (1 - f)
    t.paint(GOLD, b).raise_(.005, b)
    shade_all(t, .2, 1.3, .8, NIGHT)
m.add(lathe([(0, 0), (.055, .008), (.105, .05), (.142, .13), (.158, .22), (.150, .30), (.110, .365), (.05, .395), (0, .40)], 34, 3, sharp=180).scale(1, 1.04, 1).move(0, 0, 1.145).use('bone').brush(face), 'head')
m.add(tube([(0, -.155, 1.335), (0, -.178, 1.295), (0, -.195, 1.262), (0, -.150, 1.247)], [.012, .018, .024, .012], 12, 5, sharp=180).use('bone').brush(wood(lo=.2, hi=1.2)), 'head')
for sg in (1, -1):
    e = ball((.030, .014, .015), 14, 8).rot(0, sg * 10, 0).move(sg * .056, -.150, 1.316)
    m.add(e.paint(LAMP).use(STRING), 'head')
# the plume: one great curl of feathers, wine to ivory
def plume(t):
    t.paint(t.ramp(t.wz, [(1.40, DEEP), (1.56, WINE), (1.70, '#b43a63'), (1.82, IVORY)]))
    u = t.around('z')
    k = np.abs(((t.z * 14 + np.abs(u) * 16) % 1) - .5) * 2
    t.shade(.38, S(k, .62, 1), NIGHT).raise_(.006, 1 - k)
    t.shade(.3, t.hollow, NIGHT)
pl = [tube([(sx * .03, y0, 1.52), (sx * .5, y0 + .05, 1.68), (sx * 1.0, y0 + .20, 1.74), (sx * 1.2, y0 + .35, 1.62), (sx * 1.1, y0 + .37, 1.48)], [(.03, .035), (.085, .06), (.10, .065), (.075, .05), (.02, .02)], 14, 5)
      for sx, y0 in ((.17, 0), (-.17, 0))] + [tube([(0, -.02, 1.52), (0, .0, 1.74), (0, .16, 1.86), (0, .36, 1.78), (0, .44, 1.58)], [(.035, .035), (.09, .07), (.12, .075), (.095, .06), (.02, .02)], 14, 5)]
m.add(velvet(fuse(pl, .018, 3, 2600)).brush(plume), 'head')

# ---- body
def breast(t):
    t.paint(WINE)
    grain(t, 'z', .06, NIGHT, .15)
    sign(t, (0, 1.0), .19)
    k = t.soft(t.wy + .02) * t.band(t.wx, 0, .03)
    t.paint(GOLD, k)
    chips(t, .035, .22, 9, .25, 'z', S(t.wy, -.03, .0))
    for z in (1.118, .872):
        hem(t, t.wz, z - .014, .028)
    shade_all(t, LO, HI - .4, .62, NIGHT)
m.add(lathe([(0, 0), (.115, .0), (.135, .02), (.165, .11), (.185, .20), (.165, .265), (.09, .30), (0, .305)], 30, 3).scale(1.05, .80, 1).move(0, 0, .85).use('bone').brush(breast), 'chest')
m.add(knob((0, 0, 1.155), .052).brush(wood(lo=.3)), 'chest')
def skirt(t):
    u = t.around()
    lozenges(t, u, t.z, .125, .17)
    folds(t, u, .125, .45)
    hem(t, t.z, -.335, .05)
    shade_all(t, LO, HI - .4, .62, NIGHT)
m.add(lathe([(.0, .02), (.125, .015), (.145, -.01), (.185, -.10), (.235, -.22), (.275, -.345), (.262, -.35), (.20, -.20), (.10, -.06), (0, -.05)], 36, 2).scale(1, .82, 1).move(0, 0, .86).use('cloth').tile('fur', plain=True).brush(skirt), 'hips')
def belt(t):
    t.paint(GOLD).shade(.4, t.hollow, UMBER)
m.add(ring(.140, .021, 34, 8).scale(1, .82, 1).move(0, 0, .862).use('metal').brush(belt), 'hips')

# ---- limbs from the lathe
LEG = [(0, .02), (.05, .045), (.35, .058), (.8, .036), (.95, .034), (1, .015)]
def ringed(t):
    t.paint(IVORY)
    grain(t, 'z', .045)
    L = float(t.z.max())
    k = np.maximum(t.band(t.z, L * .84, L * .10), 0)
    t.paint(WINE, k).shade(.5, np.maximum(t.band(t.z, L * .775, .008), t.band(t.z, L * .905, .008)), NIGHT)
    shade_all(t, LO, HI - .5, .72, '#8a3a34')
for q, sg in (('.L', 1), ('.R', -1)):
    for a, b, r in (('arm1', 'arm2', .85), ('leg1', 'leg2', 1.1)):
        h, t_ = m.bones[a + q][:2]
        m.add(turned(h, t_, [(z, w * r) for z, w in LEG], 14, 3).brush(ringed), a + q)
        m.add(knob(t_, .043 * r).brush(wood(every=.03)), a + q)
        h2, t2 = m.bones[b + q][:2]
        if a == 'leg1':                                # greave, lacquered
            def greave(t):
                t.paint(IVORY)
                grain(t, 'z', .05)
                k = t.band(t.wz, .41, .05)
                t.paint(WINE, k)
                t.paint(GOLD, t.band(t.wz, .41, .016))
                shade_all(t, .05, 1., .66, '#8a3a34')
            m.add(turned(h2, t2, [(0, .02), (.05, .05), (.3, .068), (.8, .042), (1, .03)], 16, 3).brush(greave), b + q)
        else:
            def cuff(t):
                t.paint(WINE)
                L = float(t.z.max())
                hem(t, t.z, L * .74, .026)
                shade_all(t, LO, 1., .7, NIGHT)
            m.add(turned(h2, t2, [(0, .02), (.05, .036), (.3, .042), (.8, .058), (.95, .060), (1, .02)], 16, 3).brush(cuff), b + q)
    f = m.bones['foot' + q]
    shoe = tube([(sg * .13, .045, .165), (sg * .132, 0, .175), (sg * .142, -.09, .165), (sg * .152, -.17, .163), (sg * .155, -.215, .20), (sg * .155, -.20, .235)], [(.036, .032), (.05, .048), (.052, .038), (.038, .028), (.022, .02), (.008, .008)], 14, 4, sharp=180)
    m.add(shoe.use('bone').brush(lacquer(DEEP, 'y', 0, 1., share=0)), 'foot' + q)
    def pad(t):
        t.paint(WINE)
        grain(t, 'z', .05, NIGHT, .15)
        chips(t, .028, .15, 6 + sg, .3)
        r = np.hypot(t.x, t.y)
        k = t.soft(r - .098)
        t.paint(GOLD, k).raise_(.005, k)
        shade_all(t, LO, HI - .4, .7, NIGHT)
    m.add(lathe([(0, .075), (.05, .066), (.088, .038), (.112, -.015), (.104, -.02), (.06, .01), (0, .02)], 24, 3).aim(np.array(SH[q]) + (sg * .012, 0, .018), (sg * .62, 0, .8)).use('bone').brush(pad), 'chest')

def knuckle(t):
    t.paint(IVORY)
    grain(t, 'z', .04, amount=.3)
    f = np.abs(((t.z / .026) % 1) - .5) * .026
    k = t.soft(.0032 - f, .002) * S(-t.y, .005, .02)
    t.shade(.6, k, UMBER).raise_(-.004, k)
    shade_all(t, LO, HI - .5, .75, '#8a3a34')
m.add(fist(m.bones['hand.R'][0] + (-.01, -.03, .01), .042, -SW, (0, -1, -.3), 1).brush(knuckle), 'hand.R')
m.add(fist(m.bones['hand.L'][0] + (0, -.03, 0), .042, (0, 0, -1), (0, -1, 0), -1).brush(knuckle), 'hand.L')

# ---- sword of ash wood, painted edge; shield with the sign
G0 = np.array(m.bones['hand.R'][0]) + (-.01, -.03, .01)
side = np.cross(SW, (0, -1, 0)); side /= np.linalg.norm(side)
def blade(t):
    t.paint(t.ramp(t.z, [(0, HONEY), (.5, IVORY), (1, '#fff0d0')]))
    grain(t, 'z', .04, amount=.45)
    w = t.soft(.017 - np.abs(t.x)) * t.soft(.62 - t.z)
    t.paint(WINE, w).raise_(-.004, w)
    e = t.soft(np.abs(t.x) - .052 + S(t.z, .55, .92) * .05)
    t.paint(GOLD, e)
    t.shade(.4, t.hollow, UMBER)
o = [(-.036, 0), (-.050, .25), (-.066, .55), (-.060, .72), (0, .92), (.060, .72), (.066, .55), (.050, .25), (.036, 0)]
m.add(extrude(o, .034, .012, sharp=60).aim(G0 + SW * .075, SW, side + np.array([0, -.6, 0])).use('bone').brush(blade), 'hand.R')
m.add(tube([G0 + SW * .07 - side * .13 + SW * .03, G0 + SW * .07, G0 + SW * .07 + side * .13 + SW * .03], [.018, .024, .018], 12, 4).use('metal').brush(gilt(0, 1)), 'hand.R')
m.add(tube([G0 - SW * .11, G0 + SW * .07], .017, 10, 2).paint(DEEP).use('bone') , 'hand.R')
m.add(ball(.032, 14, 8).move(*(G0 - SW * .125)).use('metal').brush(gilt(0, 1)), 'hand.R')
def shield(t):
    r = np.hypot(t.x, t.y)
    a = np.arctan2(t.x, t.y)
    k = t.soft(np.abs(((a / (np.pi / 4)) % 1) - .5) * (np.pi / 4) * r - .25 * (np.pi / 4) * r, .002)
    t.paint(WINE).paint(IVORY, k)
    grain(t, 'y', .05, HONEY, .35 )
    c = t.soft(.125 - r)
    t.paint(DEEP, c)
    for at in (.128, .213):
        g = t.band(r, at, .022)
        t.paint(GOLD, g).raise_(.006, g)
    t.wx, t.wz = t.x, t.y
    t.w = np.stack([t.x, t.y * 0, t.y], 1)
    n = t.n; t.n = np.tile(np.array([0, -1., 0], np.float32), (len(r), 1))
    sign(t, (0, -.0), .15)
    t.n = n
    chips(t, .032, .2, 12, .25, 'y', t.soft(r - .15))
    t.shade(.4, t.hollow, NIGHT)
SD = np.array([.45, -.86, .22]); SD /= np.linalg.norm(SD)
g = lathe([(0, .055), (.08, .048), (.16, .028), (.215, .004), (.222, -.012), (.205, -.016), (0, .02)], 40, 3)
g.v = g.v[:, [0, 1, 2]]
m.add(g.aim(np.array(WR['.L']) + (.03, -.075, .0), SD, (0, 0, -1)).use('bone').brush(shield), 'hand.L')

# ---- cape: velvet, the sign in gold on the back, where the player sees it
def cape(t):
    t.paint(WINE)
    lozenges(t, t.wx, t.wz, .17, .24, WINE, '#74183f', gold=False, mask=S(t.n[:, 1], 0, .3))
    folds(t, t.wx, .15, .40, 2, fade=.35 + .65 * S(-t.wz, -.95, -.6))
    sign(t, (0, .83), .30, 'back')
    t.paint('#3d0d28', S(-t.n[:, 1], .1, .3))
    hem(t, t.v_, .035, .042)
    shade_all(t, LO, HI - .4, .66, NIGHT)
def cape_(t):
    t.v_ = t.wz - .455 - .02 * np.cos(t.wx * 21)
    cape(t)
rows = []
for z, w, y in ((1.135, .17, .095), (1.10, .235, .15), (.95, .275, .20), (.78, .315, .245), (.60, .36, .285), (.455, .40, .305)):
    x = np.linspace(-1, 1, 11)
    rows.append([(w * a, y - .10 * abs(a) ** 2.2 * (1.2 if z > 1.1 else .8) + .018 * math.cos(a * 9.4) * (1.1 - z) * 2, z + (.02 * math.cos(a * w * 21) if z < .5 else 0)) for a in x])
c = fold_sheet(rows, .02).brush(cape_)
z = c.v[:, 2]
k1, k2 = S(z, 1.02, 1.12), S(-z, -.92, -.76)
m.own(c, ['chest', 'cape1', 'cape2'], np.stack([k1, (1 - k1) * (1 - k2), k2 * (1 - k1)]))

# ---- the cross and the strings
ends = cross_piece(m, (0, .02, 2.02), .58, .021)
for n, ma, box, feet, r in (('hips', 1.6, (.3, .26, .3), [(0, .2, .55), (0, -.2, .55), (.24, 0, .55), (-.24, 0, .55)], .17), ('chest', 1.8, (.32, .26, .3), [(0, -.15, 1.05), (0, .15, 1.05), (.18, 0, 1.08), (-.18, 0, 1.08)], .17),
                            ('head', 1.3, (.3, .4, .5), [(0, -.18, 1.27), (.15, 0, 1.34), (-.15, 0, 1.34), (0, .16, 1.34), (0, .3, 1.82), (0, .4, 1.6)], .17), ('cape1', .15, (.5, .05, .3), [], 0), ('cape2', .18, (.6, .05, .4), [(.36, .25, .47), (-.36, .25, .47), (0, .3, .47)], 0)):
    m.solid(n, ma, box, None, feet, r)
for q, sg in (('.L', 1), ('.R', -1)):
    m.solid('arm1' + q, .35, (.1, .1, .26), None, [EL[q]], .05)
    m.solid('arm2' + q, .35, (.12, .26, .12), None, [WR[q]], .05)
    if q == '.L':
        m.solid('hand.L', .45, (.42, .15, .42), np.array(WR[q]) + (.03, -.06, 0), [np.array(WR[q]) + (.03, -.07, 0) + p for p in ((.2, 0, 0), (-.2, 0, 0), (0, 0, .21), (0, 0, -.21))], .1)
    else:
        m.solid('hand.R', .55, (.35, .3, .8), G0 + SW * .25, [G0 - SW * .14, G0 + SW * .97, G0 + SW * .07 + side * .13, G0 + SW * .07 - side * .13], 0)
    m.solid('leg1' + q, .5, (.12, .12, .27), None, [(sg * .125, -.09, .45)], .06)
    m.solid('leg2' + q, .5, (.12, .12, .27), None, [], .06)
    m.solid('foot' + q, .4, (.1, .26, .08), (sg * .14, -.07, .17), [(sg * .13, .05, .13), (sg * .11, -.16, .13), (sg * .18, -.16, .13)], .05)
    m.link('arm1' + q, 'chest', SH[q], None, 110, 2.2)
    m.link('arm2' + q, 'arm1' + q, EL[q], None, 85, 2.2)
    m.link('hand' + q, 'arm2' + q, WR[q], None, 60, 3.5)
    m.link('leg1' + q, 'hips', (sg * .105, 0, .70), None, 75, .25)
    m.link('leg2' + q, 'leg1' + q, (sg * .125, -.03, .45), 'x', (-12, 110), .2)
    m.link('foot' + q, 'leg2' + q, (sg * .13, .01, .20), 'x', (-35, 35), .4)
m.link('hips', 'chest', (0, 0, .86), None, 35, 1.5)
m.link('head', 'chest', (0, 0, 1.17), None, 50, 1.2)
m.link('cape1', 'chest', (0, .15, 1.12), 'x', (-8, 60), .3)
m.link('cape2', 'cape1', (0, .24, .84), 'x', (-20, 50), .2)
m.thread('head.L', 'head', (.155, 0, 1.385), 'cross', ends[2] * .8 + np.array([0, .02, 2.02]) * .2)
m.thread('head.R', 'head', (-.155, 0, 1.385), 'cross', ends[3] * .8 + np.array([0, .02, 2.02]) * .2)
m.thread('back', 'chest', (0, .02, 1.14), 'cross', (0, .02, 2.02), show=False)
m.thread('hand.L', 'hand.L', np.array(WR['.L']) + (0, -.02, .05), 'cross', ends[0])
m.thread('hand.R', 'hand.R', G0 + SW * .045 + (-.02, 0, .03), 'cross', ends[1])
m.thread('knee.L', 'leg1.L', (.128, -.075, .47), 'cross', ends[0] * .8 + np.array([0, .02, 2.02]) * .2, show=False)
m.thread('knee.R', 'leg1.R', (-.128, -.075, .47), 'cross', ends[1] * .8 + np.array([0, .02, 2.02]) * .2, show=False)

# ---- effects: one calm arc of light where the wooden blade went, a ring under it; the curtain for the guard
m.bone('fx_arc', (0, -2.6, 1.0), (0, -2.6, 1.4), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add(sweep_arc(.72, 1.12, -70, 112, LAMP, .75).rot(0, 0, 78).move(-.1, -2.35, .95), 'fx_arc')
m.add(ripple(.7), 'fx_ring')
drapes(m, 1.75, 1.7, -.72, .05)

m.stance({})
m.hang(pull={'hand.R': {0: -.02}, 'hand.L': {0: -.03}})
m.act('idle', 96, move={'cross': dict(loc={0: (0, 0, 0), 24: (.035, .015, .012), 48: (0, 0, 0), 72: (-.035, .015, .012), 96: (0, 0, 0)}, rot={0: (0, 0, 0), 24: (2, 7, 4), 48: (0, 0, 0), 72: (2, -7, -4), 96: (0, 0, 0)})},
      pull={'hand.L': {0: -.03, 30: -.03, 42: -.16, 56: -.15, 70: -.03, 96: -.03}, 'knee.R': {0: 0, 58: 0, 68: -.10, 78: -.02, 96: 0}}, aim={'head': {0: (0, 0, 0), 22: (0, 0, 14), 40: (0, 0, 12), 60: (0, 0, -16), 78: (0, 0, -12), 96: (0, 0, 0)}}, loop=True)
m.act('attack', 76, move={'cross': dict(loc={0: (0, 0, 0), 10: (.05, .50, .42), 14: (.05, .56, .50), 26: (0, -1.75, -.16), 31: (0, -2.0, -.05), 38: (0, -1.85, .06), 52: (0, -.80, .10), 64: (0, -.05, .02), 70: (0, 0, 0)},
                                        rot={0: (0, 0, 0), 11: (-24, 0, -24), 15: (-24, 0, -24), 26: (16, 0, 22), 32: (4, 0, 14), 46: (-4, 0, 0), 62: (2, 0, 0), 72: (0, 0, 0)})},
      aim={'arm1.R': {0: (0, 0, 0), 11: (-62, 0, 10), 17: (-58, 0, 10), 24: (72, 0, 10), 32: (78, 0, 10), 48: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 12: (-30, 0, 0), 24: (22, 0, 0), 32: (20, 0, 0), 46: (0, 0, 0)},
           'hand.R': {0: (0, 0, 0), 12: (-20, 0, 0), 24: (28, 0, 0), 32: (28, 0, 0), 46: (0, 0, 0)}, 'arm1.L': {0: (0, 0, 0), 12: (-20, 0, 0), 24: (30, 0, 20), 46: (0, 0, 0)}, 'chest': {}, 'head': {0: (0, 0, 0), 24: (-10, 0, -10), 46: (0, 0, 0)}},
      grip={'arm1.R': {0: 1, 8: 10, 34: 10, 50: 1}, 'arm2.R': {0: 1, 8: 10, 34: 10, 50: 1}, 'hand.R': {0: 1, 8: 8, 34: 8, 50: 1}, 'head': {0: 1, 10: 3, 50: 1}},
      pull={'hand.R': {0: -.02, 8: .8, 40: .8, 56: -.02}, 'hand.L': {0: -.03, 24: .1, 50: -.03}}, carry=('cross', {0: .3, 13: .5, 16: .72, 34: .8, 40: .85, 76: .85}), fx=[dict(bone='fx_arc', start=21, peak=26, hold=29, end=38), dict(bone='fx_ring', start=26, peak=33, hold=34, end=44)], hit=26)
def shut(f):
    return draw_drapes(f, (6, 15), (44, 55))
m.act('defend', 66, move={'cross': dict(loc={0: (0, 0, 0), 8: (0, .10, .10), 16: (0, .22, -.10), 26: (0, .20, -.05), 44: (0, .20, -.05), 58: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (-12, 0, -10), 44: (-12, 0, -10), 58: (0, 0, 0)})},
      aim={'arm1.L': {0: (0, 0, 0), 12: (-28, 0, -42), 44: (-28, 0, -42), 57: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 12: (10, 0, 48), 44: (10, 0, 48), 57: (0, 0, 0)}, 'arm2.R': {0: (0, 0, 0), 12: (0, 0, 25), 44: (0, 0, 25), 57: (0, 0, 0)},
           'head': {0: (0, 0, 0), 12: (14, 0, 0), 44: (14, 0, 0), 57: (0, 0, 0)}}, grip={k: {0: 1, 8: 7, 46: 7, 58: 1} for k in ('arm1.L', 'arm1.R', 'arm2.R')},
      pull={'hand.L': {0: -.03, 12: -.22, 44: -.22, 57: -.03}, 'knee.L': {0: 0, 14: -.2, 44: -.2, 56: 0}, 'knee.R': {0: 0, 14: -.12, 44: -.12, 56: 0}, 'hand.R': {0: -.02, 10: .2, 46: .2, 58: -.02}}, bones=shut, guard=(15, 44))
SLACK = {'hand.L': .9, 'hand.R': .9, 'knee.L': .9, 'knee.R': .9, 'head.L': .16, 'head.R': .16}
m.act('summon', 66, move={'cross': dict(loc={0: (0, .1, 2.0), 20: (0, 0, .0), 26: (0, 0, -.16), 34: (0, 0, -.10), 44: (0, 0, .10), 54: (0, 0, 0)}, rot={0: (0, 14, 30), 20: (0, -6, 8), 34: (0, 0, 0)})},
      pull={k: {0: v, 32: v, 42 if 'head' not in k else 48: {'hand.R': -.10, 'hand.L': -.12}.get(k, -.05), 58: {'hand.R': -.02, 'hand.L': -.03}.get(k, 0)} for k, v in SLACK.items()},
      grip={'*': {0: .04, 32: .04, 44: 2, 60: 1}}, limp=60)
m.act('hit', 40, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .28, .06), 14: (0, .16, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-22, 8, 10), 14: (8, -6, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .03, 13: .03, 24: 2, 34: 1}},
      pull={k: {0: {'hand.R': -.02, 'hand.L': -.03}.get(k, 0), 3: v * .5, 12: v * .5, 23: {'hand.R': -.02, 'hand.L': -.03}.get(k, 0)} for k, v in SLACK.items()}, push={'chest': {0: (0, 0, 0), 1: (0, 60, 10), 4: (0, 0, 0)}, 'head': {0: (0, 0, 0), 2: (0, 40, 0), 5: (0, 0, 0)}})
m.act('defeat', 84, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 30: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (0, 12, 0), 30: (0, -8, 0)})}, cut={'hand.R': 8, 'hand.L': 12, 'knee.L': 15, 'knee.R': 17, 'back': 21, 'head.L': 21, 'head.R': 27}, free={'cross': 34},
      grip={'*': {0: 1, 8: .4, 20: .03, 34: 0}}, push={'chest': {0: (0, 0, 0), 36: (0, 0, 0), 40: (9, -3, 0), 52: (0, 0, 0)}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.35, ao_tint=DEEP, card=dict(clip='idle', frame=40, yaw=28, pitch=6, zoom=1.05), soft=1)
