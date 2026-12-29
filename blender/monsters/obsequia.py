"""Obsequia, Headmistress of the Last Bell. Her dress is a chapel: an arcade of lancet windows round the hem, the parapet of a tower for a crown, and in her hand, on a long staff,
the rose window. She is the tallest of them and moves the least."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('obsequia', 'Obsequia, Headmistress of the Last Bell', H=3.10, build='f', deck='Undead', role='ace', attribute='DARK', type='Spellcaster', level=8, atk=2800, defense=2500, accent=TEAL,
         range='ranged', lore='Nobody has ever left her academy early. A few have left it late, and she wrote each of them a very good reference.')
U, P = m.U, m.P
m.hands(left=45, right=125)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
RH, NW = .82, 14


def tracery(t, x, v, w, h, area=1., stone=BONE2, glass=INK0, lit=1.):
    """One tall chapel window: x from its middle, v from its sill. Two small lancets with a flame behind each, and a plain round stone above them."""
    P_ = Pad(t, x, v, area)
    A0 = arch_(w, h, 0, 9)
    o = P_.fill(A0, 1)
    fr = np.maximum(P_.line(A0, w * .13, close=True, res=1), 0)
    t.paint(glass, o)
    s_ = h * .60
    for q in (1, -1):
        a_ = [(p[0] + q * w * .235, p[1] + h * .035) for p in arch_(w * .40, s_, 0, 7)]
        i = P_.fill(a_, 1)
        t.paint(INK1, i)
        r = np.hypot((x - q * w * .235) / (w * .20), (v - h * .20) / (h * .26))
        t.paint(TEAL, i * np.exp(-r ** 2) * .85 * lit).paint(TEAL2, P_.fill([(q * w * .235 + c * w * .42, h * .20 + d * w * .52) for c, d in FLAME], 4) * lit)
        fr = np.maximum(fr, P_.line(a_, w * .055, close=True, res=1))
    d = np.hypot(x, v - h * .765)
    t.paint(TEAL1, area * t.soft(w * .125 - d)).paint(TEAL2, area * t.soft(w * .125 - d) * np.exp(-((d + .3 * (h * .765 - v)) / (w * .10)) ** 2))  # a plain round stone, undivided
    t.paint(INK1, area * t.soft(w * .022 - np.abs(d - w * .135)))         # its dark rim
    fr = np.maximum(fr, area * t.soft(w * .018 - np.abs(d - w * .175)))
    t.paint(t.ramp(v / h, [(0, BONE1), (.5, stone), (1, BONE3)]), fr).raise_(.006, fr)
    return np.maximum(o, fr)


# ---------------------------------------------------------------- the dress
def gown(t):
    u, v = t.x, t.z
    cloth(t, .0, 2.2)
    w = RH * 2 * pi / NW
    x = u - np.round(u / w) * w
    lace(t, u, v, .13, w / 2)
    t.paint(BONE2, t.band(v, .185, .022))
    tracery(t, x, v - .23, w * .70, 1.02, area=(v > .20) * (v < 1.34) * 1.)
    x2 = np.abs(u - (np.floor(u / w) + .5) * w)                            # a slim pier between two windows, ending in a small spire
    t.paint(BONE1, t.soft(.010 - x2) * (v > .2) * (v < 1.22)).paint(BONE3, t.soft(np.interp(v, [1.20, 1.22, 1.44], [0, .028, 0]) - x2) * (v > 1.205))
    damask(t, u, v, w, INK3, area=smoothstep(v, 1.42, 1.55) * (1 - smoothstep(v, 1.75, 1.95)), k=.55)


m.gown([(z0 + .03, .215, .160, yw), (z0 - .12, .275, .235, yw), (z0 - .55, .40, .375, .01), (.90, .55, .53, .02), (.40, .69, .68, .03), (.02, RH, RH, .05)], gown, seg=NW * 6, pleats=NW, deep=.022, nb=8, rows=15, tail=.24, dens_=1.25, from_=.28)


def bodice(t):
    cloth(t, 1.3, 2.7)
    arm = t.soft(np.abs(t.wx) - .33, .004)
    f = (t.wy < 0) * (1 - arm)
    for q in (0, 1, -1):
        t.paint(BONE2, f * t.soft(.0065 - np.abs(t.wx - q * np.interp(t.wz, [z0, Z(130)], [.075, .150]))))
    k = t.wz / .10
    t.paint(BONE3, f * t.soft(.015 - np.hypot(t.wx, (k - np.floor(k) - .5) * .10)))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 98), c.arm), 137.5 - c.z, (1.02 - c.fo) * 25), .045, brush=bodice, share=.36, relax=7, lift=lambda c: .30 * smoothstep(c.fo, .30, 1.0) ** 1.4 * smoothstep(c.arm, -1, 4))
m.shell(lambda c: lo(c.arm, (c.fo - .92) * 25, (1.13 - c.fo) * 25), .20, brush=lambda t: (t.paint(BONE3), t.shade(.4, t.hollow, PLUM)), share=.5, relax=2)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')

# ---------------------------------------------------------------- head: a still mask under black silk, a wide crown on it like the parapet of a tower


def face(t, x, z):
    f = porcelain(t, x, z, wide=.112, high=.056, slant=.10)
    ln = lambda d, w: t.soft((w - np.abs(d)) * U)
    t.paint(INK1, f * ln(z - .116 - .06 * (np.abs(x) - .17), .0075) * (np.abs(np.abs(x) - .175) < .10))
    t.paint(INK1, f * t.soft((.056 - np.abs(x)) * U) * t.soft((.020 * (1 - (x / .060) ** 2) - np.abs(z + .285)) * U))


head_(m, face, mat='face')
m.eyes(TEAL2, x=.178, z=.006, w=.076, h=.024, slant=.08, lift=.022)
coif(m, lambda a, e: .040 + .05 * np.exp(-((e + .1) / .6) ** 2) * smoothstep(np.abs(a), .8, 1.6), cols=(INK0, INK1, INK2), line=lambda a: np.interp(a, [0, .55, .85, 1.05, 1.2, 3.2], [.50, .42, .14, -.35, -1.15, -1.15]), comb=.11)
a = np.linspace(-pi, pi, 48, endpoint=False)
rows = []                                                                  # the wimple falls over neck and shoulders in soft folds
for i, (r, z) in enumerate(((.33 * U, .23), (.30 * U, .155), (.34 * U, .08), (.52 * U, .01), (.80 * U, -.055), (1.02 * U, -.15), (1.08 * U, -.245), (1.04 * U, -.25), (.70 * U, -.06))):
    k = smoothstep(i, 2, 6)
    w = 1 + .035 * k * np.cos(a * 9)
    rows.append(np.stack([r * w * np.sin(a) * (1 + .16 * k), nk[1] - .01 - r * w * np.cos(a) * (1 - k * np.where(np.cos(a) > 0, .22, -.10)), nk[2] + z - .03 * k * np.cos(a) ** 2 * (np.cos(a) > 0)], 1))
g = rings(rows)


def wimple(t):
    a = np.arctan2(t.wx, nk[1] - t.wy)
    t.paint(t.ramp(t.wz, [(nk[2] - .26, INK1), (nk[2] + .1, INK2)])).shade(.38, smoothstep(np.cos(a * 9), .1, -.95) * smoothstep(t.wz, nk[2] + .05, nk[2] - .1), VIOLET)
    d = t.wz - nk[2] + .245 + .03 * np.cos(a) ** 2 * (np.cos(a) > 0)
    lace(t, a * .42, d, .085, .42 * 2 * pi / 27, area=(np.hypot(t.wx, t.wy - nk[1]) > .22) * 1.)
    t.paint(BONE2, t.soft(.004 - np.abs(d - .105))).shade(.45, t.hollow, PLUM)


kk = np.repeat(np.linspace(0, 1, len(rows)), 48)
weigh(g, head=np.clip(1 - kk * 5, 0, 1), neck=np.clip(1 - np.abs(kk * 5 - 1), 0, 1), chest=np.clip(kk * 5 - 1, 0, 1))
m.add(dens(g.paint('#ffffff').use('cloth').brush(wimple), 1.3))
br = plate(arch_(.13, .205, 0, 6), .03, .012, 3).use('bone', 180).brush(lambda t: sign(t, t.x, t.z - .10, .18, frame=BONE3))
m.add(dens(br.rot(-24, 0, 0).move(0, nk[1] - .325, nk[2] - .235), 2.), 'chest')
# the crown: eight walls that lean outwards, a window in each, a small spire on every corner; open above
SB = m.HC + A(0, .06, .27) * U
SD = unit(A(0, .20, 1))
SH = .98 * U
nc = 48
bc = np.linspace(0, 2 * pi, nc, endpoint=False)
c8 = 2 * pi / 8
fc = (bc / c8 - np.floor(bc / c8) - .5) * c8                               # 0 in the middle of a wall
octo = np.cos(c8 / 2) / np.cos(fc)                                         # a true octagon, corners at the full radius
cor = np.clip(1 - (c8 / 2 - np.abs(fc)) / (c8 / nc * 8 * 1.0), 0, 1)        # 1 on a corner
mid = np.clip(1 - np.abs(fc) / (c8 * .36), 0, 1)
topz = 1. + .34 * cor + .10 * mid
rows = []
for h, r, k in ((0, .445, 0), (.05, .47, 0), (.13, .45, 0), (.17, .485, 0), (.45, .555, 0), (.75, .635, 0), (1., .70, 1), (1., .655, 1), (.72, .58, 0), (.32, .47, 0), (.28, .0, 0)):
    rr = r * U * octo * (1 + .05 * cor * k)
    zz = np.where(k, topz, h) * SH
    rows.append(np.stack([rr * np.sin(bc), -rr * np.cos(bc), zz + 0 * bc], 1) if r else np.array([[0, 0, h * SH]]))
st = rings(rows)


def crown(t):
    x = np.stack([t.wx, t.wy, t.wz], 1) - SB
    ex, ey = A(1, 0, 0), np.cross(SD, A(1, 0, 0))
    h = (x @ SD) / SH
    a = np.arctan2(x @ ex, -(x @ ey))
    f = (a / c8 - np.floor(a / c8) - .5) * c8
    r = np.hypot(x @ ex, x @ ey) / U
    out = r > np.interp(h, [0, .17, .45, .75, 1.34], [.38, .43, .50, .58, .66]) * np.cos(c8 / 2) / np.cos(f)
    t.paint(t.ramp(h, [(0, INK1), (.6, INK2), (1.2, INK3)]))
    e = r * U * np.abs(np.abs(f) - c8 / 2)
    t.paint(BONE2, out * t.soft(.011 - e) * (h > .15)).paint(BONE3, h > 1.17)
    t.paint(BONE2, out * (h < .15)).paint(INK2, out * t.soft(.008 - np.abs(h - .08) * SH))
    w = np.interp(h, [.2, 1.], [.36, .50]) * U
    P_ = Pad(t, r * np.sin(f) * U, (h - .26) * SH, out * 1.)
    for ar, c in ((arch_(.31 * U, .66 * SH, 0, 9), None),):
        t.paint(BONE2, P_.fill(ar, 1, grow=.013)).paint(INK0, P_.fill(ar, 1))
        for q in (1, -1):
            i = P_.fill([(p[0] + q * .070 * U, p[1] + .012) for p in arch_(.115 * U, .40 * SH, 0, 7)], 1)
            t.paint(TEAL1, i).paint(TEAL2, i * np.exp(-((h - .40) / .10) ** 2))
        t.paint(BONE2, t.soft(.006 - np.abs(np.hypot(r * np.sin(f) * U, (h - .26) * SH - .52 * SH) - .035)) * out).paint(TEAL2, t.soft(.022 - np.hypot(r * np.sin(f) * U, (h - .26) * SH - .52 * SH)) * out)
    ed = np.interp(np.abs(f), [0, c8 * .36, c8 * .40, c8 * .5], [1.10, 1.0, 1.02, 1.34])
    t.paint(BONE2, out * t.soft(.012 - np.abs(ed - h) * SH)).shade(.5, (~out) * 1., VIOLET)


st = st.aim(SB, SD, FRONT)
m.add(dens(st.paint('#ffffff').use('cloth').brush(crown), 1.6), 'head')

# ---------------------------------------------------------------- the cloak: ivory linen with a long train; on it the plan of the rose window, drawn in ink
CZ = Z(133)
WC, LC_ = 1.50, CZ - .03


def cpos(u, k, o):
    a_ = u * (1.55 + .08 * k)
    r = .30 + .04 * k + .60 * k ** 1.25 + o
    f = .040 * k ** .7 * np.cos(u * 6 * pi)
    return np.stack([(r + f) * np.sin(a_) * 1.05, nk[1] + .02 + (r * .92 + f) * np.cos(a_) + .52 * k ** 3, CZ - k * LC_ - .05 * np.abs(u) * (1 - k)], -1)


def linen(t):
    W = .32 + .68 * t.z
    x, z = t.x * WC * W, (1 - t.z) * LC_
    out = (t.y < .5) * 1.
    t.paint(t.ramp(t.z, [(0, BONE1), (.25, BONE2), (.7, BONE3), (1, BONE2)]))
    keep, c, R = t.col.copy(), 1.08, .60
    lead = rosewindow(t, x, z - c, R)
    r = np.hypot(x, z - c)
    t.col = keep
    d = t.soft(R - r) * out
    t.paint(INK1, d * lead)
    t.paint(TEAL1, d * (1 - lead) * t.soft(.090 - r)).paint(BONE3, t.soft(.010 - np.abs(r - R * .945)) * out).raise_(.004, d * lead)
    e = np.minimum(z, (1 - np.abs(t.x)) * WC * W)
    t.paint(INK1, t.soft(.060 - e)).paint(TEAL, t.soft(.008 - np.abs(e - .082)))
    t.shade(.32, smoothstep(np.cos(t.x * 6 * pi), .2, -.9) * smoothstep(t.z, .12, .6), VIOLET)
    t.paint(t.ramp(t.z, [(0, INK2), (1, INK0)]), 1 - out).shade(.4, t.hollow, VIOLET)


cg = leaf_sheet(cpos, 41, 15, .022)
m.add(dens(hang(m, cg.brush(linen), cpos, 'chest', name='cl', most=20, amp=.6), 1.25))

# ---------------------------------------------------------------- the staff with the rose window; modelled upright, her grip in the origin
O = A(*m.grip[-1][0])
m.bone('staff', O, O + UP * .5, 'root')
LOW, TOP, RW = 1.875, 1.02, .50
WC_ = O + UP * (TOP + RW)
m.bone('window', WC_, WC_ - A(0, .3, 0), 'staff')
sp = [tube([O - UP * LOW, O - UP * (LOW - .10), O, O + UP * (TOP - .16), O + UP * (TOP - .10), O + UP * (TOP - .04)], [.012, .034, .030, .030, .052, .034], 10, 2, sharp=180)]
m.add(many([s.paint('#ffffff').use('bone') for s in sp]).brush(lambda t: (bone(t, t.wz, .4, 3.4), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .06) for z in (-.95, -.20, .20, .70)])), t.paint(TEAL, np.maximum.reduce([t.band(t.wz, O[2] + z, .015) for z in (-.95, -.20, .20, .70)])))), 'staff')
fr = ring(RW, .1, 56, section=[(-.030, -.034), (.014, -.046), (.042, -.024), (.042, .024), (.014, .046), (-.030, .034)], sharp=180).use('bone')
fr = fr + tube([(0, RW + .02, 0), (0, RW + .10, 0), (0, RW + .30, 0)], [(.050, .028), (.040, .024), (0, 0)], 6, 2, 'none', sharp=180)      # one spire on top of the wheel
m.add(dens(fr.rot(90, 0, 0).move(*WC_).brush(lambda t: bone(t, t.wz, WC_[2] - RW, WC_[2] + RW)), 1.1), 'staff')
disc = lathe([(0, .013), (RW * .5, .013), (RW * .985, .013), (RW * .985, -.013), (RW * .5, -.013), (0, -.013)], 44, 1, 180).use('glow:' + TEAL)
m.add(dens(disc.brush(lambda t: rosewindow(t, t.x, t.y, RW)).rot(90, 0, 0).move(*WC_), 1.7), 'window')

m.budget = 60000
effects(m, hit=(0, -6.2, 1.2), ward=(0, -1.75, 0), W=1.15, H=2.6, big=1.45, ribs=0, clods=6, pit=(2.1, 2.3), wisps=2, windows=3)
crack(m, 7, -1.55, -5.2, .24)
cage(m, (0, -6.1, 0), 6, 1.2, 3.1, .16)

# ---------------------------------------------------------------- moves


def pose(at=(-.68, -.22, 1.92), along=(-.07, .02, 1), left=(.11, -.36, 1.78), lal=(-.55, -.35, .65), lpalm=(-.25, .95, .1), lean=0, turn=0, go=0., head=(0, 0, 0), lpole=(.95, .3, -.6)):
    """One hand on the staff, the other at rest before her."""
    p = {'hips': dict(rot=(lean * .4, -2, -5 + turn * .5), loc=(.03, go, -.02)), 'spine': (-3 + lean * .3, 2, -3 + turn * .25), 'chest': (1 + lean * .35, 1, -5 + turn * .25), 'neck': (2 - lean * .2, 0, -turn * .3), 'head': (-6 - lean * .5 + head[0], -1 + head[1], 11 + head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .12, .02 + go, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*at) + A(0, go, 0), unit(A(*along)), (.92, -.2, .1), (-.9, .4, -.6))
    m.hold(p, 1, A(*left) + A(0, go, 0), unit(A(*lal)), unit(A(*lpalm)), lpole)
    return p


def staff(tr, L):
    """The staff in her hand; tr: how far the window has turned in its frame (degrees)."""
    ks = {0: 0., L: 0., **tr}
    x = sorted(ks); v = pchip(x, [float(ks[i]) for i in x], np.arange(L + 1))
    c = carried(m, 'staff')

    def live(a, f):
        c(a, f)
        a._set('window', Quaternion(Vector((0, -1, 0)), math.radians(v[f])))
    return live


READY = pose()
m.stance(READY)
L = 100
m.play('idle', L, {0: READY, 50: pose(at=(-.68, -.22, 1.928), lean=1.5, head=(2, 0, -6)), L: READY}, m.blink({}, 34, 82), staff({}, L), loop=True, step=3)
H = 38


def ram(at, along, lean=0, turn=0, go=0., head=(0, 0, 0), foot=0.):
    """Both hands on the staff; her left foot goes out in front."""
    p = pose(at, along, lean=lean, turn=turn, go=go, head=head)
    m.place(p, 'leg.L', (.14, .02 + go - foot, an[2]), (.2, -1, 0), 8)
    al = unit(A(*along))
    m.hold(p, 1, A(*at) + A(0, go, 0) - al * .52, al, (-.5, .8, .1), (.95, -.1, -.6))
    return p


# She lifts the whole staff, swings its foot forward and rams it into the floor: from there the split runs to him. Then she twists it and pulls, and the hand of ribs closes and sinks.
K = eyes_({}, (0, 1), (14, .6), (H - 10, .6), (H - 6, 1.4), (H + 14, 1.2), (84, 1))
cracks(m, K, 29, H - 1, H + 12)
caged(m, K, (H - 5, 0, -16), (H - 1, .80, -20), (H + 1, 1, 4), (H + 3, 1, 1), (H + 7, .98, 6), (H + 11, .92, 11), (H + 22, 0, 14))
UPS = ram((-.34, -.42, 2.62), (.10, .10, 1), lean=-7, turn=-6, head=(-8, 0, 0))
OVR = ram((-.26, -.40, 2.74), (.06, .62, .80), lean=-9, turn=-10, go=.10, head=(-2, 0, 0))
DWN = ram((-.22, -.98, 1.66), (.03, .40, .92), lean=20, turn=8, go=-.25, head=(-6, 0, 0), foot=.30)
SNK = ram((-.22, -.99, 1.60), (.03, .38, .92), lean=23, turn=9, go=-.27, head=(-6, 0, 0), foot=.30)
PUL = ram((-.30, -.66, 1.66), (.05, .14, 1), lean=8, turn=-8, go=-.10, head=(4, 0, 0), foot=.30)
OUT = ram((-.40, -.44, 1.98), (.0, .05, 1), lean=2, turn=-4, go=0, head=(2, 0, 0), foot=.08)
m.play('attack', 84, {11: UPS, 20: OVR, 24: OVR, 29: DWN, 33: SNK, H: SNK, H + 6: PUL, H + 12: PUL, H + 24: OUT, H + 34: pose((-.62, -.28, 1.95)), 84: READY}, K,
       staff({8: 0, 22: -60, 29: 0, H - 1: 0, H + 7: 90, H + 13: 90, 72: 360, 84: 360}, 84), step=1, hit=H)
K = eyes_({}, (0, 1), (14, .5), (48, .5), (64, 1))
window_(m, K, 14, 48, 30)
GD = lambda y=0., b=0.: pose((-.16, -.60, 1.70), (.03, -.10, 1), (.02, -.52, 1.36), (.0, -.10, 1), (-.8, -.2, .1), 4 + b, 4, y, (8, 0, 0))
m.play('defend', 66, {12: GD(), 29: GD(), 32: GD(.09, 4), 39: GD(), 48: GD(), 66: READY}, K, staff({}, 66), guard=(14, 48))
# summon: she alone still rises in the green fire, slowly, higher than the ground, hangs there, and comes down onto the foot of her staff
S = 72
K = eyes_({}, (0, .1), (38, .1), (46, 1.35), (S, 1))
open_grave(m, K, 1, 50)
crumbs(m, K, 13, (0, 0, .05), 1.6, .7)
whisper(m, K, 40, (-.6, -.4, .4), .9, 25)
ring_(m, K, 54, (-.6, -.3, 0), 1.6, 16)
SL = pose((-.40, -.44, 1.92), (.0, .0, 1), lean=3, head=(20, 0, -6))
m.play('summon', S, {0: SL, 34: SL, 44: pose((-.66, -.30, 2.04), lean=-3, head=(-12, 0, 0)), 52: pose((-.66, -.28, 2.00), lean=-2, head=(-8, 0, 0)), 57: pose((-.68, -.24, 1.84), lean=3, head=(5, 0, 0)), S: READY}, K, staff({0: 0, 30: 0, 56: 360, S: 360}, S),
       root={0: (0, 0, -4.6), 3: (0, 0, -4.5), 36: (0, 0, .30), 45: (0, 0, .62), 50: (0, 0, .50), 56: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-14, pitch=-2, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
