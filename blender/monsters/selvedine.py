"""Selvedine, Seamstress of the Last Suit. Her needle is as long as a lance, its thread is light, and she wears a shroud of a hundred patches."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *

m = Folk('selvedine', 'Selvedine, Seamstress of the Last Suit', H=2.05, build='f', deck='Undead', role='small', attribute='DARK', type='Warrior', level=4, atk=1800, defense=1200, accent=TEAL,
         range='melee', reach=3.6, lore='She takes the measurements once, from a distance. The fitting is short, and there have been no complaints about the length.')
U, P = m.U, m.P
m.hands(left=55, right=130)
an, nk = P['ankle'], P['neck']
Z = lambda cm: m.M(A(0, 0, cm / 100))[2]
z0, yw = Z(103), P['waist'][1]
RH = .50


def tape(t, s, v, w=.052, every=.055):
    """A measuring tape: s along it, v across from its middle."""
    b = t.soft(w / 2 - np.abs(v))
    t.paint(BONE3, b)
    k = s / every
    lg = (np.floor(k) % 4 == 0)
    t.paint(INK1, b * t.soft(.006 - np.abs(k - np.floor(k) - .5) * every) * (v > np.where(lg, -w * .30, w * .06)))
    return b


def gown(t):
    u, v = t.x, t.z
    cloth(t, .05, 1.35)
    k = RH * 2 * pi / 18
    pinstripe(t, u, k, .012, k=.55, area=smoothstep(v, .30, .42))
    for z_ in (.10, .30):
        tape(t, u, v - z_, .060, RH * 2 * pi / 52)
    t.paint(TEAL1, t.band(v, .20, .09)).paint(TEAL2, t.band(v, .20, .012) * (np.sin(u / RH * 26) > -.3))      # tacked with thread of light


m.gown([(z0 + .02, .150, .115, yw), (z0 - .12, .205, .18, yw), (z0 - .45, .29, .27, .02), (.40, .39, .38, .03), (.02, RH, RH + .02, .04)], gown, seg=74, pleats=12, deep=.02, nb=8, rows=12, dens_=1.1)


def bodice(t):
    cloth(t, .9, 1.8)
    arm = t.soft(np.abs(t.wx) - .215, .004)
    pinstripe(t, t.wx * (1 - arm) + arm * t.wz, .055, .011, k=.55)
    f = (1 - arm)
    for q in (1, -1):                                                      # the tape hangs round her neck
        x = t.wx - q * np.interp(t.wz, [z0 + .02, Z(120), Z(134)], [.085, .100, .070])
        tape(t, t.wz, x * q, .044, .050) if False else None
        b = f * t.soft(.022 - np.abs(x)) * (t.wy < .0) * (t.wz > z0 + .02)
        t.paint(BONE3, b)
        k = t.wz / .040
        t.paint(INK1, b * t.soft(.005 - np.abs(k - np.floor(k) - .5) * .040) * (x * q > -.004))
    for i in range(5):
        t.paint(TEAL2, f * (t.wy < 0) * t.soft(.012 - np.hypot(t.wx, t.wz - z0 - .06 - .058 * i)))


m.shell(lambda c: lo(hi(lo(c.trunk, c.z - 99), c.arm), 137.5 - c.z, (.72 - c.fo) * 25), .04, brush=bodice, share=.34, relax=6, lift=lambda c: .12 * np.exp(-((c.up - .35) / .28) ** 2) * smoothstep(c.arm, -2, 5))
m.shell(lambda c: lo(c.arm, (c.fo - .52) * 25, (1.12 - c.fo) * 25), .075, brush=lambda t: (t.paint(BONE3), t.shade(.35, t.stripes(t.wx, .045, .25), PLUM), t.shade(.4, t.hollow, PLUM)), share=.5)
m.shell(lambda c: lo(c.hand + 2, (c.fo - .92) * 30), .010, brush=lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM), share=.26, mat='skin')
m.add(dens(ruff(.058, .235, .060, 12, 6, .0, .02).brush(ruff_(TEAL1)), 1.3).move(0, nk[1] - .005, nk[2] + .012), 'neck')
m.add(lathe([(.082, -.03), (.066, 0), (.060, .06), (.064, .12), (.055, .12)], 20, 2, 180).move(0, nk[1] - .005, nk[2] - .015).use('cloth').brush(lambda t: t.paint(BONE2).shade(.5, t.hollow, PLUM)), 'neck')


# ---------------------------------------------------------------- head: a mask of linen, sewn down the middle; on it a pincushion of teal velvet
def face(t, x, z):
    f = porcelain(t, x, z, wide=.115, high=.058, slant=.06)
    k = z / .070
    t.paint(PLUM, f * t.soft((.006 - np.abs(x)) * U))
    t.paint(INK2, f * t.soft((.009 - np.abs(k - np.floor(k) - .5) * .070) * U) * (np.abs(x) < .034))
    t.paint(INK1, f * t.soft((.007 - np.abs(z + .30)) * U) * (np.abs(x) < .10))
    j = x / .040
    t.paint(INK1, f * t.soft((.005 - np.abs(j - np.floor(j) - .5) * .040) * U) * (np.abs(z + .30) < .028) * (np.abs(x) < .10))


head_(m, face)
m.eyes(TEAL2, x=.178, z=.006, w=.074, h=.026, slant=.04, lift=.022)
coif(m, lambda a, e: .05 + .10 * np.exp(-((e - .1) / .5) ** 2) * smoothstep(np.abs(a), .9, 1.7))
PC = m.HC + A(0, .12, .60) * U
a = np.linspace(0, 2 * pi, 48, endpoint=False)
rows = [np.array([[0, 0, .13]])]
for k, z in ((.22, .175), (.45, .20), (.72, .165), (.92, .09), (1., .0), (.94, -.09), (.72, -.15), (.40, -.17)):
    w = 1 - .11 * k * np.abs(np.cos(a * 4)) ** 6
    rows.append(np.stack([.52 * k * w * sin(a), -.50 * k * w * cos(a), np.full(48, z)], 1))
rows.append(np.array([[0, 0, -.16]]))
cu = rings([r * U for r in rows]).paint('#ffffff').use('cloth')


def cushion(t):
    a = np.arctan2(t.x, -t.y)
    r = np.hypot(t.x, t.y) / U
    seam = np.abs(((a / (pi / 4)) + 0) % 1 - .5) * (pi / 4) * r * U * 1.
    seam = np.minimum(np.abs(((a / (pi / 4)) + .5) % 1 - .5) * (pi / 4) * r * U, 9)
    t.paint(t.ramp(t.z / U, [(-.16, TEAL0), (.0, TEAL1), (.16, TEAL)])).shade(.45, t.soft(.020 - seam, .014), VIOLET).paint(BONE2, t.soft(.006 - seam) * (r > .12))
    t.light(.25, smoothstep(t.n[:, 2], .5, 1.) * t.soft(seam - .03, .03), TEAL2)
    t.paint(BONE3, t.soft((.085 - r) * U))


m.add(dens(cu.rot(-8, 6, 0).brush(cushion), 1.4).move(*PC), 'head')
pn = []
for az, el, L_ in ((20, 62, .62), (95, 42, .56), (150, 66, .70), (205, 40, .60), (285, 50, .66), (335, 30, .46)):
    d = A(math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))
    p = PC + d * [.36 * U, .34 * U, .13 * U]
    pn += [tube([p, p + d * L_ * U], .009, 5, 1, sharp=180), ball((.036,) * 3, 10, 6).move(*(p + d * L_ * U))]
m.add(many([x.paint('#ffffff').use('bone') for x in pn]).brush(lambda t: bone(t, t.wz, 1.9, 2.4)), 'head')

# ---------------------------------------------------------------- the shroud: a cloak of patches from the shoulders to the floor
nu, nv = 41, 15
u, q = np.linspace(-1, 1, nu), np.linspace(0, 1, nv)
CZ = Z(133)


def cl(uu, k, o=0.):
    ang = uu * (1.75 + .15 * k)
    r = .205 + .02 * k + .42 * k ** 1.25 + o
    fold = .035 * k ** .7 * np.cos(uu * 6 * pi)
    y = nk[1] + .01 + (r * .92 + fold) * np.cos(ang) + .22 * k ** 2.2
    return np.stack([(r + fold) * np.sin(ang), y, np.full(np.shape(uu), CZ + .02 - k * (CZ - .03)) - .035 * np.abs(uu) * (1 - k)], -1)


rows = [cl(u, k) for k in q]
g = loft(rows, 1, 1); n_ = len(g.v)
g.p0 = np.concatenate([np.column_stack([u, np.zeros(nu), np.full(nu, k)]) for k in q])
i2 = Geo(np.vstack([cl(u, k, -.018) for k in q]), [f[::-1] for f in g.f]); i2.p0 = g.p0 + [0, 1, 0]
g = g + i2
rim = [i * nu for i in range(nv)] + [(nv - 1) * nu + j for j in range(1, nu)] + [i * nu + nu - 1 for i in range(nv - 2, -1, -1)]
g.f += [(rim[i], rim[i + 1], rim[i + 1] + n_, rim[i] + n_) for i in range(len(rim) - 1)]
g.sharp = 180
if (g.normals()[(nv // 2) * nu + nu // 2])[1] < 0:
    g.f = [f[::-1] for f in g.f]


def quilt(t):
    from brush import _hash
    W, Hh = 2.3, CZ - .03
    x, v = t.x * W / 2 * (.35 + .65 * t.z), (1 - t.z) * Hh                 # metres across and above the hem
    s = .235
    i, j = np.floor(t.x * 5.0 + 50).astype(int), np.floor(v / s).astype(int)
    fx, fy = (t.x * 5.0 + 50 - i - .5), (v / s - j - .5)
    k = _hash(i, j, i * 0, 5)
    out = (t.y < .5) * 1.
    t.paint(t.pick(k, [BONE3, BONE2, BONE2, BONE3, BONE1, INK2, BONE2, TEAL1, BONE3]))
    lg = (k > .55) & (k < .66)
    t.paint(INK3, t.stripes(fx, .25, .28) * ((k > .11) & (k < .22)) * .8)
    t.paint(TEAL1, t.soft(.030 - np.hypot(fx, fy) * s * 1.) * ((k > .33) & (k < .45)))
    t.paint(INK3, np.maximum(t.stripes(fx, .33, .2), t.stripes(fy, .33, .2)) * ((k > .67) & (k < .78)) * .7)
    wx = (.35 + .65 * t.z) * W / 2 / 5.0                                  # width of a patch here
    e = np.minimum((.5 - np.abs(fx)) * wx, (.5 - np.abs(fy)) * s)
    t.shade(.45, t.soft(.012 - e, .008), PLUM).raise_(.004, t.soft(e - .010, .010))
    st = t.soft(.0045 - np.abs(e - .026)) * (np.sin((fx * wx + fy * s) * 190) > -.2)
    t.paint(INK2, st * (k < .56) * .8).paint(BONE2, st * (k > .56) * .8)
    b = t.soft(.33 - np.hypot(t.x * W / 2 * (.35 + .65 * t.z), (v - Hh * .56) * .85))
    t.paint(INK1, b).paint(BONE3, t.soft(.010 - np.abs(np.hypot(t.x * W / 2 * (.35 + .65 * t.z), (v - Hh * .56) * .85) - .305)))
    sign(t, -t.x * W / 2 * (.35 + .65 * t.z), v - Hh * .56, .50, area=out)
    t.paint(INK1, t.soft(.030 - v)).paint(TEAL, t.soft(.007 - np.abs(v - .048)))
    t.shade(.35, smoothstep(np.cos(t.x * 6 * pi), .2, -.9) * smoothstep(t.z, .15, .6), VIOLET)
    t.paint(t.ramp(t.z, [(0, INK2), (1, INK0)]), t.y > .5).shade(.4, t.hollow, VIOLET)


for i, x in enumerate((-.8, -.3, .3, .8)):
    m.bone(f'cl{i}', cl(np.array(x), .12), cl(np.array(x), .60), 'chest'); m.bone(f'cl{i}b', cl(np.array(x), .60), cl(np.array(x), 1.), f'cl{i}')
    m.soft.append(dict(bones=[f'cl{i}', f'cl{i}b'], w=.42, gain=.7, amp=1.0, phase=x * 2, most=26))
uu, kk = g.p0[:, 0].copy(), g.p0[:, 2].copy()
top = smoothstep(kk, .06, .30); lowr = smoothstep(kk, .45, .80)
W_ = {'chest': 1 - top}
xs = np.array([-.8, -.3, .3, .8])
for i in range(4):
    h = np.interp(uu, xs, np.eye(4)[i])
    W_[f'cl{i}'] = top * (1 - lowr) * h; W_[f'cl{i}b'] = top * lowr * h
m.add(dens(weigh(g.paint('#ffffff').use('cloth').brush(quilt), **W_), 1.25))

# ---------------------------------------------------------------- the needle, upright in the origin of its bone; its eye is the lancet window
O = A(*m.grip[-1][0])
m.bone('needle', O, O + UP * .5, 'root')
LO_, UP_ = 1.02, 1.12                                                      # point below the hand, eye above it
sh = tube([O - UP * LO_, O - UP * (LO_ - .30), O, O + UP * (UP_ - .32)], [.002, .022, .030, .032], 10, 2, sharp=180)
ey = tube(np.array([(x, 0, z) for x, z in np.array(arch_(.13, .44, 0, 6)[1:] + [(-.065, 0), (0, 0), (.0649, 0)])]) + O + UP * (UP_ - .32), .026, 8, 1, sharp=180)
m.add(dens(many([x.paint('#ffffff').use('metal') for x in (sh, ey)]).brush(lambda t: (t.paint(t.ramp(t.wz - O[2], [(-1., BONE3), (-.4, BONE2), (1.1, BONE3)])), t.paint(INK2, np.maximum.reduce([t.band(t.wz, O[2] + z, .016) for z in (-.12, .13, .72)])), t.paint(TEAL1, np.maximum(t.band(t.wz, O[2] + .165, .024), t.band(t.wz, O[2] - .155, .024))))), 1.2), 'needle')
TH = O + UP * (UP_ - .10)
TP = [TH, TH + A(.10, .16, -.10), TH + A(.14, .34, -.38), TH + A(.10, .44, -.74), TH + A(.16, .52, -1.06)]
ch = m.chain('thr', TP, 'needle')
m.soft.append(dict(bones=ch, w=.50, gain=1., amp=4, lag=.8, axis=(.6, .4, 0), most=55))
m.add(tube(TP, [.013, .013, .012, .011, .004], 6, 5, sharp=180).paint(TEAL2).use('glow:' + TEAL2), bones=ch, power=5)
# shears at her belt
sc = []
for q in (1, -1):
    sc.append(ring(.044, .012, 18, 5, sharp=180).scale(1, 1.25, 1).rot(90, 0, 0).move(q * .045, 0, .0))
    sc.append(tube([(q * .030, 0, -.05), (-q * .008, 0, -.13), (-q * .020, 0, -.34)], [(.014, .008), (.022, .009), (.002, .003)], 6, 2, sharp=180))
m.add(many([x.paint('#ffffff').use('metal') for x in sc]).brush(lambda t: t.paint(BONE2)).rot(-14, 0, -30).move(.17, yw - .17, z0 - .08), 'hips')

m.budget = 45000
effects(m, hit=(0, -3.6, 1.1), ward=(0, -1.0, 0), W=.9, H=1.75, big=.85, ribs=0, clods=0, pit=(1.4, 1.5), wisps=2, windows=1)
HIT = A(0, -3.5, 1.15)
SW = []
for i in range(5):                                                         # five stitches of light close over the rival
    p = HIT + A(-.62 + .31 * i, 0, .10 * (-1) ** i)
    n_ = fx_bone(m, f'fx_st{i}', p); SW.append(n_)
    a = np.linspace(-1, 1, 9)
    c = p + np.stack([.13 * a * 1., -.16 * (1 - a ** 2), .34 * a], 1)
    e = np.minimum(1, 4 * (1 - np.abs(a)) + .15)
    w = np.array([.036, 0, -.014])
    m.add(sheet([c - w, c - w * .3, c + w * .3, c + w], [TEAL, TEAL3, TEAL3, TEAL], [0 * e, e, e, 0 * e], False), n_)
fx_bone(m, 'fx_seam', HIT)
a = np.linspace(-1, 1, 15)
c = HIT + np.stack([.95 * a, -.05 * (1 - a ** 2), .03 * np.sin(a * 6)], 1); e = 1 - a ** 6
m.add(sheet([c - UP * .05, c - UP * .012, c + UP * .012, c + UP * .05], [TEAL, TEAL2, TEAL2, TEAL], [0 * e, e * .9, e * .9, 0 * e], False), 'fx_seam')


# ---------------------------------------------------------------- moves
def pose(at=(-.36, -.30, 1.08), along=(.10, .16, 1), left=(.17, -.31, 1.10), lal=(-.4, -.4, .8), lpalm=(-.6, .7, .1), lean=0, turn=0, go=0., drop=0., head=(0, 0, 0), step=0., palm=(.9, .2, .1), pole=(-.85, .5, -.6)):
    p = {'hips': dict(rot=(lean * .4, 0, turn * .5), loc=(0, go, -.02 - drop)), 'spine': (-2 + lean * .3, 0, turn * .25), 'chest': (1 + lean * .35, 0, turn * .25), 'neck': (2 - lean * .3, 0, -turn * .4), 'head': (-6 - lean * .5 + head[0], head[1], head[2] - turn * .5), 'shout': dict(scale=.001)}
    for q, k in ((1, 'L'), (-1, 'R')):
        m.place(p, 'leg.' + k, (q * .10, .02 + go - q * step, an[2]), (q * .2, -1, 0), q * 8)
    m.hold(p, -1, A(*at) + A(0, go, 0), unit(A(*along)), unit(A(*palm)), pole)
    m.hold(p, 1, A(*left) + A(0, go, 0), unit(A(*lal)), unit(A(*lpalm)), (.9, .4, -.6))
    return p


ND = carried(m, 'needle')
READY = pose()
m.stance(READY)
L = 96
m.play('idle', L, {0: READY, 48: pose(head=(3, 0, -7), at=(-.36, -.30, 1.088)), L: READY}, m.blink({}, 32, 80), ND, loop=True, step=3)
H = 29
K = eyes_({}, (0, 1), (14, .5), (H - 2, .5), (H + 2, 1.4), (75, 1))
BACK_ = pose((-.34, .16, 1.42), (.10, .94, .20), (.16, -.46, 1.30), (-.2, -.9, .3), (-.3, 0, -1), -4, -34, .10, .05, step=.12, palm=(.35, .1, -.9), pole=(-.9, .4, .2))
STAB = pose((-.05, -.66, 1.22), (.03, .985, .10), (.34, .10, 1.10), (.5, .7, .4), (-.2, .4, -1), 12, 30, -1.42, .16, step=.35, palm=(.5, .1, -.85), pole=(-.8, .5, -.2))
for i, n_ in enumerate(SW):
    t = H + 3 + 3 * i
    show(m, K, n_, (t, (.9, .05, .9)), (t + 3, 1.08), (t + 5, 1.), (H + 26, 1.), (H + 32, (.6, .05, .6)))
show(m, K, 'fx_seam', (H, (.05, 1, 1)), (H + 3, (.35, 1, 1)), (H + 14, 1.), (H + 26, 1.), (H + 32, (.02, 1, 1)))
m.play('attack', 78, {12: BACK_, 21: BACK_, H: STAB, H + 14: STAB, 62: pose(go=-.12), 78: READY}, K, ND, hit=H)
K = eyes_({}, (0, 1), (13, .45), (46, .45), (62, 1))
window_(m, K, 13, 46, 28)
GD = lambda y=0.: pose((-.10, -.44, 1.20), (.95, -.05, .32), (.42, -.42, 1.32), (.95, -.05, .32), (0, -1, .1), 3, 0, y, .04, (8, 0, 0), palm=(0, -1, .2), pole=(-.9, .2, -.5))
m.play('defend', 63, {12: GD(), 28: GD(), 31: GD(.10), 38: GD(), 46: GD(), 63: READY}, K, ND, guard=(13, 46))
S = 66
K = eyes_({}, (0, .05), (42, .05), (48, 1.35), (S, 1))
open_grave(m, K, 1, 44)
whisper(m, K, 40, (-.3, -.3, .4), .8, 24)
SL = pose((-.12, -.42, 1.10), (.02, .02, 1), (.12, -.40, 1.16), head=(22, 0, 0), palm=(.7, .6, .1))
m.play('summon', S, {0: SL, 40: SL, 51: pose((-.40, -.36, 1.20), (.16, .10, 1), head=(-5, 0, 0)), S: READY}, K, ND, root={0: (0, 0, -2.8), 5: (0, 0, -2.75), 30: (0, 0, .02), 34: (0, 0, 0), S: (0, 0, 0)})
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.08), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
