"""Chaptelain, Knight of the Opening Page: a figure folded from one sheet, still fastened to the page it stands on. Pleated tabard, a sharp folded helm, for a shield
the cover of another book, for a lance a rolled leaf with a nib of gilt (decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('chaptelain', 'Chaptelain, Knight of the Opening Page', attribute='LIGHT', type='Warrior', level=4, atk=1600, defense=1700, range='melee', reach=3.6, role='small', accent='#ffe08e',
         lore='He dies in the third chapter, and he has read ahead. Every reader is therefore asked, with great courtesy and a lowered lance, to stay a little longer with the second.')
BW, BD, BH, OY = .66, .50, .13, .08
m.bone('book', (0, OY, 0), (0, OY, .3), 'root')
m.bone('hip', (0, OY, .20), (0, OY, .80), 'book')
m.bone('chest', (0, OY, .82), (0, OY, 1.24), 'hip')
m.bone('head', (0, OY - .02, 1.30), (0, OY - .02, 1.65), 'chest')
SH, EL, WR = A(.27, OY, 1.20), A(.46, OY + .02, .98), A(.50, OY - .24, .92)
m.bone('upper.L', SH, EL, 'chest'); m.bone('fore.L', EL, WR, 'upper.L'); m.bone('hand.L', WR, WR + A(0, -.14, 0), 'fore.L')
m.mirror_bones()
m.bone('plume1', (0, OY + .10, 1.74), (0, OY + .34, 1.92), 'head'); m.bone('plume2', (0, OY + .34, 1.92), (0, OY + .62, 1.78), 'plume1')


def spread_(t):
    u, v = t.x, -t.y; side = np.abs(t.n[:, 2]) < .5; f = (~side) * 1.0
    leaf_(t, 1 - .6 * smoothstep(np.abs(u), .20, 0))
    script(t, u, v, f * t.soft(.23 - np.abs(np.abs(u) - .36)) * t.soft(BD - .07 - np.abs(v)) * (1 - (u < 0) * (v > .12) * 1.0), .085, .72, 9)
    initial(t, u, v, -.46, .27, .25, f); edges(t, t.z, side * 1.0, .036)


def boards_(t):
    board(t, t.x, -t.y, BW + .06, BD + .06, None, 1.0); gilt(t, t.soft(np.abs(t.x) + np.abs(t.y) - BW - BD + .05), .008)


g = block((2 * BW + .12, 2 * BD + .12, .055), bevel=.018, seg=2).use('bone'); g.p0, g.sharp = g.v.copy(), 180
m.add(g.move(0, OY, .030).brush(boards_), 'book')
m.add(pages(BW, BD, BH, .42, 16).move(0, OY, .057).brush(spread_), 'book')
# ---- the tabard: one pleated cone, glued to the page
NP = 14
a = np.linspace(0, 2 * pi, NP * 2, endpoint=False); zz = np.where(np.arange(NP * 2) % 2, 1.0, .80)


def tab(o):
    R = []
    for q in np.linspace(0, 1, 7):
        r = np.interp(q, [0, .35, 1], [.42, .30, .185]); zg = 1 + (zz - 1) * np.interp(q, [0, 1], [1, .35])
        R.append(np.stack([(r * zg - o) * sin(a) * 1.08, OY - (r * zg - o) * cos(a) * .88, 0 * a + .195 + .68 * q], 1))
    return np.array(R)


def tabard(t):
    a_ = np.arctan2(t.wx, -(t.wy - OY)); z = t.wz; q = (z - .195) / .68
    pl = np.floor((a_ / (2 * pi) * NP * 2 + .0)) % 2
    k = np.floor(a_ / (2 * pi) * NP + .5) % 2
    t.paint(t.ramp(q, [(0, D0), (.4, D1), (1, D2)])); leaf_k = k * 1.0
    t.paint(t.ramp(q, [(0, C0), (.4, C1), (1, C2)]), leaf_k)
    t.shade(.30, pl, '#5a2a5a'); script(t, a_ * .35, z, leaf_k * (q > .16) * (q < .80), .080, .6, 5)
    gilt(t, t.band(q, .07, .050) * .9); gilt(t, t.band(q, .96, .05))
    star_sign(t, t.wx, z - .56, .10, (t.wy < OY) * 1.0)
    t.paint(R1, inner(t, (0, OY)) * 1.0)


m.add(sheet(tab(0), tab(.012), True).brush(tabard), 'hip')


# ---- cuirass, shoulders and helm: a few folds each
def armour(t):
    z = t.z
    t.paint(t.ramp(z, [(-.26, D1), (.0, D2), (.22, '#9a66e0')])).shade(.45, t.hollow, INKV)
    t.shade(.12, (t.n[:, 0] > 0) * 1.0, INKV)
    gilt(t, t.band(z, -.215, .030)); star_sign(t, t.x, z - .02, .125, (t.y < 0) * 1.0); star_sign(t, t.x, z - .04, .15, (t.y > 0) * 1.0)
    gilt(t, t.band(np.abs(t.x) - .62 * (.30 - z) * 0 - .215, 0, .018) * (z < .16))


PT = dict(neck=(.075, -.03, .24), nb=(.075, .10, .25), sh=(.285, .01, .20), pit=(.225, .02, -.02), wf=(.13, -.075, -.24), wb=(.13, .11, -.24), keel=(0, -.20, .03), kt=(0, -.09, .22), kw=(0, -.11, -.24), bk=(0, .17, .06), bw=(0, .12, -.24), bt=(0, .11, .25))
FC = ['kt keel sh', 'kt sh neck', 'keel pit sh', 'keel wf pit', 'keel kw wf', 'pit wf wb', 'pit wb bk', 'pit bk sh', 'sh bk nb', 'nb bk bt', 'bk wb bw', "neck sh nb", "kt neck nb", "kt nb bt", "kw bw wf", "wf bw wb"]
g = poly(PT, FC); g.p0 = g.v.copy()
m.add(g.move(0, OY, 1.06).use('cloth').brush(armour), 'chest')
HB = A(0, OY - .02, 1.50)
HP = dict(tip=(0, -.29, -.045), brow=(0, -.17, .075), top=(0, -.03, .215), back=(0, .17, .10), nape=(0, .13, -.14), eye_=(.115, -.10, .055), ear=(.150, .02, .02), jaw=(.085, -.10, -.135), chin=(0, -.21, -.115), crownb=(.075, .10, .15), low=(.095, .07, -.145), sl=(.125, -.085, -.005), nose=(0, -.225, .012))
HF = ['brow top eye_', 'top crownb eye_', 'eye_ crownb ear', 'top back crownb', 'crownb back ear', 'ear back low', 'back nape low', 'brow eye_ sl', 'brow sl nose', 'sl ear jaw', 'eye_ ear sl', 'nose sl jaw', 'nose jaw tip', 'tip jaw chin', 'ear low jaw', "chin jaw low", "chin low nape"]
g = poly(HP, HF); g.p0 = g.v.copy()


def helm(t):
    x, y, z = np.abs(t.x), t.y, t.z
    t.paint(t.ramp(z, [(-.15, C0), (.0, C1), (.2, C2)])).shade(.45, t.hollow, D0).shade(.10, (t.x > 0) * 1.0, D1)
    sd = smoothstep(np.abs(t.n[:, 0]), .05, .2)
    sl = z - .028 + .10 * (y + .10)
    t.paint(INKV, t.soft(.030 - np.abs(sl)) * t.soft(-y - .03) * (z > -.05))
    gilt(t, t.band(sl, .044, .018) * t.soft(-y + .02)); gilt(t, t.band(sl, -.044, .018) * t.soft(-y + .02))
    for i in range(3):
        t.paint(INKV, stroke(t, [(-.20 + .035 * i, -.045), (-.185 + .035 * i, -.095)], .016, (y, z, sd), dry=0, taper=.8))
    t.paint(D2, t.soft(y - .04 + .3 * np.abs(z - .05))); gilt(t, t.band(y - .04 + .3 * np.abs(z - .05), 0, .020)); gilt(t, t.soft(.014 - x) * (t.n[:, 2] > .1))


m.add(g.move(*HB).use('cloth').brush(helm), 'head')
for q in (1, -1):
    m.add(eye(.040, .20, iris=.92).rot(0, 0, q * 46).move(*(HB + A(q * .082, -.128, .036))), 'head')
P = spline(np.array([HB + A(0, .06, .18), HB + A(0, .20, .40), HB + A(0, .46, .44), HB + A(0, .72, .22), HB + A(0, .82, .02)]), 6); k = np.linspace(0, 1, len(P))
g = sweep(P, A(0, .3, 1), .105 * np.interp(k, [0, .2, .7, 1], [.25, .9, 1, .05]), .010, .25, 12).use('cloth')


def plume(t):
    v = t.z / t.z.max()
    t.paint(t.ramp(v, [(0, '#7a1a34'), (.4, R1), (1, '#f07a90')])); gilt(t, t.band(t.x, 0, .018))
    t.shade(.35, smoothstep(np.abs((((t.z - np.abs(t.x) * .9) / .070) % 1) - .5) * 2, .70, .95), D0)


m.add(chain_w(m, g, ['head', 'plume1', 'plume2'], np.interp(g.t, [0, .15, 1], [0, 1, 3])).brush(plume))
dia = [(1, 0), (.35, .8), (-.35, .8), (-1, 0), (-.35, -.8), (.35, -.8)]


def sleeve_(t):
    v = t.z / t.z.max()
    leaf_(t, .3 + .7 * v); t.shade(.16, (t.x > 0) * 1.0, D1); gilt(t, t.band(v, .06, .05)); gilt(t, t.band(v, .95, .05)); t.paint(D2, t.band(v, .5, .10)); gilt(t, t.band(v, .43, .015) + t.band(v, .57, .015))


m.add(facet(chain_w(m, tube([SH + A(-.03, 0, 0), (SH + EL) / 2, EL], [.075, .080, .062], section=dia, res=1, sharp=180), ['upper.L'], 0).use('cloth')).brush(sleeve_), mirror=True)
m.add(facet(chain_w(m, tube([EL, (EL + WR) / 2, WR + A(0, -.02, 0)], [.062, .082, .058], section=dia, res=1, sharp=180), ['fore.L'], 0).use('cloth')).brush(sleeve_), mirror=True)
PD = poly(dict(t=(-.10, 0, .10), f=(.03, -.15, .045), b=(.03, .15, .045), o=(.17, -.05, -.10), o2=(.17, .05, -.10), u=(-.10, -.11, -.02), u2=(-.10, .11, -.02)), ['t f b', 'f o o2', 'f o2 b', 't u f', 't b u2', 'u o f', 'u2 b o2'], mirror=False); PD.p0 = PD.v.copy()
m.add(PD.move(*(SH + A(.05, 0, .06))).use('cloth').brush(lambda t: (t.paint(t.ramp(t.z, [(-.1, D1), (.1, '#9a66e0')])), gilt(t, t.soft(t.x - .125)))), 'upper.L', mirror=True)
m.add(ball((.062, .075, .062), 12, 8).move(*(WR + A(0, -.07, 0))).use('metal').brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'hand.L', mirror=True)
# ---- shield: a cover torn from its book, some leaves still on it
SC = WR + A(.02, -.15, .02)
g = slab(.56, .74, .045, .016)


def shield(t):
    board(t, t.x, t.z, .28, .37, .185, (t.y < 0) * 1.0); leaf_mask = (t.y > .0) * 1.0
    t.paint(D1, leaf_mask)


m.add(g.rot(0, 0, 14).move(*SC).brush(shield), 'hand.L')
g = slab(.50, .67, .05, .006, 'cloth'); m.add(g.rot(0, 0, 14).move(*(SC + A(-.008, .046, 0))).brush(lambda t: (leaf_(t), edges(t, t.y, (np.abs(t.n[:, 1]) < .5) * 1.0, .018), script(t, t.x, t.z, (t.y > .01) * t.soft(.20 - np.abs(t.x)) * t.soft(.28 - np.abs(t.z)), .080, .6, 6))), 'hand.L')
# ---- lance: a leaf rolled to a point
G0_ = WR * [-1, 1, 1] + A(0, -.07, 0); LD = unit(A(.03, -.86, .50))
lp = lambda s: G0_ + LD * s
g = tube([lp(-.50), lp(-.44), lp(-.10), lp(.16), lp(.22), lp(.60), lp(1.30)], [.030, .040, .036, .040, .090, .072, .030], 16, 4, sharp=180).use('cloth')


def lance(t):
    v = t.z; a_ = np.arctan2(t.y, t.x) / (2 * pi)
    leaf_(t, .8 + 0 * v); w = ((v * 2.2 + a_) % 1)
    t.shade(.55, t.soft(.035 - np.abs(w - .5) * .45), D1); t.paint(D2, (w < .30) * (v > .72) * 1.0); gilt(t, t.soft(.020 - np.abs(w - .30) * .45) * (v > .72)); gilt(t, t.soft(.05 - v)); gilt(t, t.band(v, .74, .045))
    t.paint(R1, t.soft(v - .40) * t.soft(.63 - v))


m.add(g.brush(lance), 'hand.R')
nb = tube([lp(1.27), lp(1.33), lp(1.44), lp(1.62)], [.034, .052, .036, .002], 12, 4, sharp=180).use('metal')
m.add(nb.brush(lambda t: gilt(t, 1 + 0 * t.x, 0)), 'hand.R')

# ---------------------------------------------------------------- effects and moves
END = A(0, -3.3, 1.05)
LV = [fx_leaf(m, f'fx_leaf{i}', END, .23, .3) for i in range(5)]
fx_star(m, 'fx_star', END, FRONT + UP * .3, .85, .9)
fx_mist(m, 'fx_burst', END, .8, 7, 5, (D0, D2, D3), .8, .5)
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.05, .18, (A2, D2), .75)
fx_ring(m, 'fx_thrust', A(0, -2.2, 1.05), FRONT, .55, .12, (A2, D3), .8)
fx_star(m, 'fx_ward', A(0, -1.0, 1.0), A(0, -1, .2), .85, .8)
fx_ring(m, 'fx_pool', (0, OY, .03), UP, 1.05, .16, (A2, D2), .7)


def P_(hip=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), L=None, R=None, bk=None, sc=1.0):
    P = {'hip': dict(rot=hip, scale=(1, sc, 1)), 'chest': ch, 'head': hd, 'book': bk or dict(loc=(0, 0, 0), rot=(0, 0, 0))}
    for s, v in (('.L', L), ('.R', R)):
        for b, r in zip(('upper', 'fore', 'hand'), v or ((0, 0, 0),) * 3):
            P[b + s] = r
    return P


J = lambda y, z, r=0, yaw=0: dict(loc=(0, y, z), rot=(r, 0, yaw))
m.stance({'chest': (2, 0, 0), 'upper.L': (0, 0, -10), 'upper.R': (6, -4, 6)})
SOFT = [dict(bones=['plume1', 'plume2'], w=.42, gain=1.0, amp=4, phase=.4, most=45)]
m.move('idle', 84, {0: P_(), 42: P_((-1, 0, 3), (-3, 0, 4), (2, 0, 8), ((3, -3, 0), (0, 0, 0), (0, 0, 0)), ((-3, 3, 0), (0, 0, 0), (0, 0, 0)), sc=1.02), 84: P_()}, None, SOFT, loop=True, step=3)
HIT = 28
LV0 = ((0, 0, 0), (0, 0, 0), (-29, 0, 0))                                    # lance levelled at the rival
K = {0: P_(), 12: P_((-6, 0, -16), (-6, 0, -26), (6, 0, 40), ((0, -6, -24), (0, 0, 0), (0, 0, 0)), ((26, 0, -34), (-26, 0, 0), (29, 0, 0)), J(.16, 0, -4)), 17: P_((-8, 0, -18), (-8, 0, -30), (8, 0, 46), ((0, -6, -24), (0, 0, 0), (0, 0, 0)), ((30, 0, -40), (-30, 0, 0), (32, 0, 0)), J(.18, 0, -5)),
     23: P_((10, 0, 0), (6, 0, 0), (-10, 0, 0), ((0, -6, 0), (0, 0, 0), (0, 0, 0)), ((10, 0, 0), (-10, 0, 0), (12, 0, 0)), J(-.60, .34, -8)), HIT: P_((14, 0, 10), (10, 0, 18), (-18, 0, -26), ((0, -30, 30), (0, 0, 20), (0, 0, 0)), ((-24, 0, 38), (14, 0, -50), (-10, 0, -10)), J(-1.25, .06, 6)),
     34: P_((14, 0, 10), (10, 0, 18), (-18, 0, -26), ((0, -30, 30), (0, 0, 20), (0, 0, 0)), ((-24, 0, 38), (14, 0, -50), (-10, 0, -10)), J(-1.32, 0, 0)), 42: P_((12, 0, 9), (9, 0, 16), (-15, 0, -23), ((0, -26, 26), (0, 0, 16), (0, 0, 0)), ((-20, 0, 34), (12, 0, -45), (-9, 0, -9)), J(-1.32, 0, 0)),
     51: P_((-2, 0, 0), (0, 0, 0), (0, 0, 0), None, None, J(-.65, .22, 6)), 59: P_(bk=J(-.08, 0)), 70: P_()}
show(K, 'fx_thrust', (HIT - 3, .3, (0, .5, 0)), (HIT + 1, 1.0, (0, -.2, 0)), (HIT + 6, 1.35, (0, -.7, 0)), (HIT + 9, 0, (0, -.9, 0)))
show(K, 'fx_star', (HIT - 1, .2), (HIT + 5, 1.0), (HIT + 11, 1.1), (HIT + 14, 0))
for i, n in enumerate(LV):
    b = 2 * pi * i / 5; o = A(cos(b) * .85, .1, sin(b) * .65)
    show(K, n, (HIT, .3), (HIT + 7, 1.0, tuple(o), (60 * i, 40 * i, 0)), (HIT + 17, .9, tuple(o * 1.5 - UP * .2), (60 * i + 90, 40 * i + 70, 0)), (HIT + 23, 0, tuple(o * 1.6 - UP * .5), (60 * i + 120, 40 * i + 90, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0), (HIT + 13, 1.1), (HIT + 17, 0)); show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
m.move('attack', 70, K, None, SOFT, hit=HIT)
G = lambda r=0, y=0: P_((8 + r, 0, 0), (14 + r, 0, 0), (10, 0, 0), ((-18, 0, -52), (0, 0, -50), (10, 0, 62)), ((20, 0, -10), (0, 0, 0), (-30, 0, 0)), J(y, 0), .84)
K = {0: P_(), 5: P_((-4, 0, 0), (-4, 0, 0), sc=1.04), 12: G(), 26: G(), 30: G(5, .14), 38: G(), 46: G(), 64: P_()}
show(K, 'fx_ward', (9, .3, (0, .3, 0)), (15, 1.0), (27, .97), (31, 1.1), (38, 1.0), (46, 1.0), (54, 0)); show(K, 'fx_pool', (9, .3), (16, 1.0), (46, 1.05), (56, 0))
m.move('defend', 64, K, None, SOFT, guard=(12, 47))
# Arrival: he lies flat on the page, as a pop-up does, and is raised by it.
Z = P_((-84, 0, 0), (0, 0, 0), (0, 0, 0), sc=.98)
K = {0: Z, 16: Z, 28: P_((14, 0, 0), (6, 0, 0), (-10, 0, 0)), 34: P_((-7, 0, 0), (-4, 0, 0), (6, 0, 0)), 40: P_((3, 0, 0), (0, 0, 0), (0, 0, 0)), 48: P_((0, 0, 0), (-6, 0, 0), (-6, 0, 0), ((0, -20, 0), (0, 0, 0), (0, 0, 0)), ((40, 34, 10), (0, 0, 0), (30, 0, 0))), 66: P_()}
show(K, 'fx_pool', (2, .3), (14, 1.0), (30, 1.25), (36, 0)); show(K, 'fx_ward', (30, .3, (0, 1.6, .2)), (38, 1.1, (0, 1.6, .3)), (48, 1.12, (0, 1.6, .3)), (55, 0, (0, 1.6, .3)))
m.move('summon', 66, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=6, zoom=1.05), ao_tint='#2c1a55', soft=1)
