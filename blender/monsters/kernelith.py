"""Kernelith, the Head in the Press - Puppet deck, a boss. An iron press that walks on three legs much too thin for it. What stands in it is a great blank head, parted at the mouth into two jaws with steel teeth;
a wheel and a screw drive them together, and the only arm the thing has turns the wheel itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('kernelith', 'Kernelith, the Head in the Press', deck='Puppet', attribute='EARTH', type='Machine', level=6, atk=2200, defense=2700, range='melee', reach=3.5, accent='#c86aff',
           lore='It was built to crack nuts for a king who had no teeth. When the nuts were gone, it asked for something else, very politely, by turning the wheel a little.')
LO, HI = 0, 3.6
O = V3(0, .10, 1.24)                                       # the middle of the foot beam
Rb = turn3(6, -4, 8)
at = lambda x, y, z: O + Rb @ V3(x, y, z)
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('body', O, at(0, 0, .5), 'root')
m.bone('dome', at(0, 0, 1.0), at(0, 0, 1.5), 'body')
m.bone('wheel', at(0, 0, 2.535), at(0, 0, 2.8), 'dome')

# ---- the frame of the press
def rivets(t, pts, r=.020):
    for x, z in pts:
        d = np.hypot(t.wx - x, t.wz - z)
        t.paint(STEEL, t.soft(r - d)).raise_(.010, t.soft(r - d))
def beam_(t, w):
    iron(t, -.2, 2.2)
    e = np.abs(np.abs(t.wx) - w)
    fr = S(np.abs(t.n[:, 1]), .6, .8)
    t.paint(LACQ, fr * t.soft(w - .12 - np.abs(t.wx)) * t.soft(.045 - np.abs(t.wz - t.wz.mean())))
def foot(t):
    iron(t, -.4, 2.)
    fr = S(np.abs(t.n[:, 1]), .6, .8)
    p = fr * t.soft(np.minimum(.80 - np.abs(t.wx), .050 - np.abs(t.wz)))
    t.paint(LACQ, p).paint(BRASS, fr * t.soft(.006 - np.abs(np.minimum(.80 - np.abs(t.wx), .050 - np.abs(t.wz)))))
    rivets(t, [(s_ * .90, 0) for s_ in (1, -1)])
m.add(place(block((2.06, .52, .17), 1, .03, 3).use('metal'), Rb, O, foot), 'body')
hd_ = extrude([(-1.04, -.09), (1.04, -.09), (1.04, .05), (.62, .13), (.24, .22), (-.24, .22), (-.62, .13), (-1.04, .05)], .46, .028, res=1)
def head_(t):
    iron(t, -1.8, .5)
    fr = S(np.abs(t.n[:, 1]), .6, .8)
    top = np.interp(np.abs(t.wx), [0, .24, .62, 1.04], [.22, .22, .13, .05])
    d = np.minimum(np.minimum(1.04 - np.abs(t.wx), t.wz + .09), top - t.wz)
    t.paint(LACQ, fr * t.soft(d - .045)).paint(BRASS, fr * t.soft(.006 - np.abs(d - .050)))
m.add(place(hd_.use('metal'), Rb, at(0, 0, 2.035), head_), 'body')
for sx in (1, -1):
    col = lathe([(.085, .06), (.115, .08), (.115, .13), (.070, .17), (.062, .60), (.075, .95), (.062, 1.25), (.070, 1.815), (.110, 1.855), (.110, 1.915), (.08, 1.955)], 20, 3, sharp=50)
    def colp(t):
        iron(t, 0, 1.9)
        for z in (.40, .95, 1.50):
            t.paint(BRASS, t.soft(.012 - np.abs(t.wz - z)))
    m.add(place(col.move(sx * .90, 0, 0).use('metal'), Rb, O, colp), 'body')

# ---- the head: two halves of an empty oval of old bone
NAR = .88                                                  # the head is narrower and longer than a ball
def zl(z):
    return .12 + (z - .12) * 1.28
def zu(z):
    return z + .135 + (z - .95) * .22
def bone_skin(up):
    def fn(t):
        t.wz = (t.wz - .135 + .95 * .22) / 1.22 if up else .12 + (t.wz - .12) / 1.28      # painted on the round ball, then drawn out
        ins = S(-(t.wx * t.n[:, 0] + t.wy * t.n[:, 1] + (t.wz - (1.15 if up else .60)) * t.n[:, 2] * (1.)) , -.02, .08)
        t.paint('#cfc3ae').light(.35, S(t.n[:, 2], .2, .95) * S(-t.n[:, 1], -.4, .5), '#f2eadc').shade(.55, S(t.n[:, 1], -.1, .8), '#3a2c34').shade(.45, S(-t.n[:, 2], .1, .9), '#3a2c34')
        t.shade(.35, S(np.abs(t.n[:, 0]), .55, 1), '#4a3440')
        rim = t.soft(.055 - np.abs(t.wz - (.995 if up else .585)))
        t.paint(GUN, rim).light(.4, rim * S(t.n[:, 2], -.1, .7), STEEL).raise_(.012, rim)
        s_ = t.soft(.005 - np.abs(t.wx)) * (1 - rim)
        t.paint('#4a3a40', s_).raise_(-.006, s_)
        if up:
            crack(t, [(.20, 1.02), (.15, 1.12), (.22, 1.21), (.14, 1.30), (.19, 1.40), (.12, 1.50)], .012)
            crack(t, [(.22, 1.21), (.34, 1.25), (.38, 1.34)], .008)
            crack(t, [(.14, 1.30), (.04, 1.33), (.0, 1.40)], .008)
            crack(t, [(-.40, 1.02), (-.36, 1.12), (-.42, 1.20)], .008)
        else:
            crack(t, [(.20, .55), (.24, .46), (.17, .38), (.20, .30)], .010)
            crack(t, [(-.30, .55), (-.27, .47)], .007)
        t.paint('#16041f', ins).paint('#8a22d0', ins * S((-1 if up else 1) * (t.wz - (1.35 if up else .30)), -.1, .35) * .7)
    return fn
low = lathe([(0, .12), (.24, .135), (.45, .24), (.575, .42), (.61, .60), (.59, .632), (.555, .60), (.52, .44), (.38, .28), (.18, .20), (0, .19)], 44, 3, sharp=60)
top = lathe([(0, 1.35), (.20, 1.33), (.40, 1.23), (.53, 1.10), (.565, .99), (.60, .950), (.625, .99), (.63, 1.13), (.575, 1.34), (.43, 1.53), (.22, 1.635), (0, 1.66)], 44, 3, sharp=60)
for g in (low, top):
    g.v[:, 0] *= NAR
    g.v[:, 1] *= .90 * NAR
low.v[:, 2] = zl(low.v[:, 2])
top.v[:, 2] = zu(top.v[:, 2])
m.add(place(low.use('bone'), Rb, O, bone_skin(0)), 'body')
m.add(place(top.use('bone'), Rb, O, bone_skin(1)), 'dome')
an = np.linspace(-np.pi / 2 + .0, 1.5 * np.pi, 41) + np.pi
for b, z, sg, r, n_, h in (('body', zl(.605), 1, .585 * NAR, 15, .215), ('dome', zu(.985), -1, .592 * NAR, 16, .235)):
    pts = [at(math.cos(a) * r, math.sin(a) * r * .90, z) for a in an]
    m.add(fangs(pts, Rb @ V3(0, 0, sg), lambda q, h=h: h * (.60 + .40 * math.sin(math.pi * ((q + .0) % 1)) ** 2), n_, .024, .05, 1.25), b)
# what lies between the jaws
ht = fuse([ball((.25, .22, .20), 20, 14).move(0, 0, .64), ball((.15, .14, .17), 16, 10).move(.05, 0, .82)], .03, 3, 900)
ht.v = ht.v @ Rb.T + O
ht.paint('#8a22d0').tint('#f4d0ff', S(ht.v[:, 2], O[2] + .54, O[2] + .90))
m.add(ht.use(VIO), 'body')

# ---- the screw and the wheel
def screw(t):
    iron(t, 1.4, 2.6)
    a = np.arctan2(t.wy, t.wx) / (2 * np.pi)
    w = ((t.wz / .062 + a) % 1)
    k = S(np.abs(w - .5), .16, .30) * S(t.wz, 1.68, 1.72) * (1 - S(t.wz, 2.26, 2.29))
    t.shade(.85, k, VOID).raise_(-.018, k)
sc = lathe([(0, 1.60), (.17, 1.60), (.17, 1.68), (.088, 1.70), (.088, 2.28), (.12, 2.30), (.12, 2.42), (.06, 2.48), (0, 2.49)], 28, 3, sharp=50)
m.add(place(sc.use('metal'), Rb, at(0, 0, .235), screw), 'wheel')
Hc = at(0, 0, 2.595)
R0 = .50
wh = [ring(R0, .038, 40, 10)] + [tube([(math.cos(a) * .08, math.sin(a) * .08, 0), (math.cos(a) * .30, math.sin(a) * .30, .02), (math.cos(a) * R0, math.sin(a) * R0, 0)], [.038, .026, .034], 10, 3) for a in np.linspace(0, 2 * np.pi, 5, endpoint=False) + .3]
wh = fuse(wh, .016, 2, 2600)
m.add(place(wh.use('metal'), Rb, Hc, lambda t: iron(t, -.4, .3)), 'wheel')
ga = math.radians(-150)
GR = V3(math.cos(ga) * R0, math.sin(ga) * R0, 0)
hn = lathe([(0, .02), (.030, .02), (.030, .06), (.044, .10), (.050, .17), (.040, .24), (.0, .255)], 16, 3)
m.add(place(hn.move(*GR).use('bone'), Rb, Hc, lambda t: dusk(t.paint(BLOOD).light(.4, S(t.n[:, 0], .2, .9), '#c06080'), -.3, .3)), 'wheel')

# ---- its only arm
SHO = at(-1.10, .02, 1.56)
WRI = Hc + Rb @ (GR + V3(-.13, .02, .19))
E_ = reach(m, 'arm', 'body', SHO, 'wheel', WRI, (-1., .15, -.75), .80, .78)
ball_joint(m, 'body', SHO, .135, (0, 1, 0), 1.6, 3.4)
bone_(m, 'arm1', SHO, E_, .082, .056, 1.15, 1.2, 3.4, (.12, .080), seg=20)
ball_joint(m, 'arm2', E_, .092, (0, 1, 0), 1.6, 3.4)
bone_(m, 'arm2', E_, WRI, .074, .045, 1.22, 1.2, 3.6, (.080, .050), seg=20)
ball_joint(m, 'wheel', WRI, .058, (0, 0, 1), 1.6, 3.6)
long_hand(m, 'wheel', WRI + Rb @ V3(.02, -.01, .0), Rb @ V3(.95, -.12, -.10), Rb @ V3(-.05, -1, 0), 1.05, 11, (20, 52, 60), side=-1, lo=1.6, hi=3.5)

# ---- three legs, too long and much too thin
FEET = {'a': (V3(.60, -.36, .10), (.12, -1, 0)), 'b': (V3(-.66, -.20, .10), (-.30, -1, 0)), 'c': (V3(.05, .74, .10), (.1, -1, 0))}
HIP = {'a': at(.62, -.08, -.17), 'b': at(-.62, -.08, -.17), 'c': at(.0, .16, -.17)}
POL = {'a': (-.75, -1., 0), 'b': (.9, -1, 0), 'c': (.3, 1., 0)}
for k, (T, d) in FEET.items():
    m.bone('foot' + k, T, T + unit(d) * .2, 'root')
    d = unit(d)
    L_ = np.linalg.norm(T - HIP[k])
    K = reach(m, 'leg' + k, 'body', HIP[k], 'foot' + k, T, POL[k], L_ * .54, L_ * .56)
    ball_joint(m, 'body', HIP[k], .115, (0, 1, 0), -.3, 1.6)
    bone_(m, f'leg{k}1', HIP[k], K, .050, .036, 1.12, -.2, 1.4, (.10, .070), seg=16)
    ball_joint(m, f'leg{k}2', K, .080, (1, 0, 0), -.3, 1.4)
    bone_(m, f'leg{k}2', K, T, .044, .028, 1.25, -.4, 1.4, (.070, .045), seg=16)
    ball_joint(m, 'foot' + k, T, .058, (1, 0, 0), -.3, 1)
    ft = tube([T - d * .07 + (0, 0, -.05), T + d * .06 + (0, 0, -.045), T + d * .17 + (0, 0, -.060), T + d * .30 + (0, 0, -.085)], [.040, .052, .044, .004], 14, 4, sharp=180)
    m.add(ft.use('bone').brush(lambda t: dusk(t.paint(LACQ).light(.4, S(t.n[:, 2], .2, .9), STEEL), -.3, 1)), 'foot' + k)

# ---- a torn apron of wine-dark cloth
def apron(t):
    fd = .5 + .5 * np.cos(t.x * 19)
    t.paint('#3a0a1c').paint('#6a1630', S(fd, .55, 1) * .7).shade(.6, (1 - fd) ** 1.4, '#14030c')
    b_ = S(t.y, .72, .735) * (1 - S(t.y, .79, .805))
    t.paint(BRASS, b_ * .8).shade(.5, b_ * (1 - fd), VOID)
    t.paint('#14030c', S(t.n[:, 1], .1, .5) * .7)
rs = np.random.RandomState(8)
U = np.linspace(-1, 1, 41)
tr = np.interp(U, np.linspace(-1, 1, 15), np.where(np.arange(15) % 2, .74 + .1 * rs.rand(15), .92 + .08 * rs.rand(15)))
A0, A1 = at(0, -.275, -.04), at(0, -.275, -.04) + V3(0, -.02, -.80)
m.bone('apron', A0, A1, 'body')
cols = [[at(u * .52, -.272, .0) + V3(u * .10 * v_, -.03 * v_ + .022 * math.cos(u * 19) * S(v_, 0, .2), -.84 * v_ * r_) for v_ in np.linspace(0, 1, 7)] for u, r_ in zip(U, tr)]
torn(m, cols, ['body', 'apron'], lambda u, v, p: np.stack([1 - S(v, .02, .18), S(v, .02, .18)]), apron, .014)

# ---- the stage
sky(m, (0, 0, 5.7))
m.solid('body', 9, (1.8, .8, 1.8), at(0, 0, .8), [], 0, fixed=True)
m.solid('dome', 3, (1, 1, .6), at(0, 0, 1.3), [], 0, fixed=True)
m.solid('wheel', 1, (.8, .8, .2), Hc, [], 0, fixed=True)
m.bodies['dome'].up, m.bodies['wheel'].up = 'body', 'dome'
for k, (T, d) in FEET.items():
    m.solid('foot' + k, 1, (.1, .3, .1), T, [], 0, fixed=True)
m.solid('apron', .3, (.8, .06, .8), None, [A1], 0)
m.link('apron', 'body', A0, None, 50, 1.4)
strand(m, 'cL', 'body', at(.92, 0, 2.115), 1.75, (.06, .12), .012)
strand(m, 'cR', 'body', at(-.92, 0, 2.115), 1.75, (-.06, .12), .012)
strand(m, 'bL', 'body', at(.50, .1, 2.21), 1.6, (.03, .16), .012)
strand(m, 'elbow', 'body', SHO + Rb @ V3(-.02, 0, .13), 2.0, (-.10, .10), .012)
for v_ in m.threads.values():
    v_['L'] += 1.2
cut_light(m, 'ca', 'body', at(1.06, 0, 1.97), (.9, -.1, .3), .62)
m.drag, m.air = 5., 1.8

m.bone('fx_pour', at(0, 0, .02), at(0, 0, .02) + (0, 0, -.5), 'root')          # the light runs out of it while it hangs over him
a_ = np.linspace(0, 2 * np.pi, 20, endpoint=False)
v_, c_, f_ = [], [], []
for z_, r_, al_, co_ in ((0, .30, .80, '#f6dcff'), (-.35, .34, .62, '#d88aff'), (-.7, .40, .38, '#b04cf0'), (-1., .50, 0, '#8a22d0')):
    v_ += [tuple(at(0, 0, .02) + V3(r_ * math.cos(t) * (1 + .10 * math.sin(t * 5)), r_ * .7 * math.sin(t), z_)) for t in a_]; c_ += [(*rgb(co_), al_ * (.55 + .45 * math.sin(t * 5) ** 2)) for t in a_]
f_ = [(i * 20 + j, i * 20 + (j + 1) % 20, (i + 1) * 20 + (j + 1) % 20, (i + 1) * 20 + j) for i in range(3) for j in range(20)]
m.add(Geo(np.array(v_), f_, np.array(c_), mat='fx', sharp=180), 'fx_pour')
m.bone('fx_ring', (0, -1.8, 0), (0, -1.8, .3), 'root')
m.add(ripple(1.25, .24, '#c86aff', .7).move(0, -1.8, 0), 'fx_ring')
dark_drapes(m, 3.4, 3.0, -2.15, .06, n=5)

m.stance({})
m.hang(120)
L, Z = 128, (0, 0, 0)
UPA = Rb @ V3(0, 0, 1)
AX = Vector(UPA)
def press(tab, tail=None):
    """How far the jaws stand apart (1 as they stand, 0 shut); the wheel turns with them: a whole turn from 1 to 0."""
    o = track(tab, 1, 1.)
    fr_ = range(min(tab), max(tab) + 1)
    return {'dome': dict(loc={f: tuple(UPA * .30 * (float(o(f)) - 1)) for f in fr_}), 'wheel': dict(rot={f: (0, 0, 0) for f in fr_})}, o
def spin(o, turns=1.):
    """Keys of the wheel: about its own leaning axis."""
    return lambda f: Quaternion(AX, 2 * math.pi * turns * (1 - float(o(f))))
def act(name, length, tab, move, **kw):
    pr, o = press(tab)
    # the wheel goes round more than half a turn, so its angle is laid down frame by frame in small steps
    q0, rot = None, {}
    for f in range(0, length + 1):
        e = spin(o)(f).to_euler('XYZ', q0) if q0 else spin(o)(f).to_euler('XYZ')
        q0 = e
        rot[f] = tuple(math.degrees(a) for a in e)
    pr['wheel'] = dict(rot=rot)
    return m.act(name, length, move={**pr, **move}, **kw)
def step(k, tab):
    return {'foot' + k: dict(loc=tab)}
act('idle', L, jerks({0: 1, 28: .84, 44: .68, 60: .52, 92: 1.06, 98: 1, L: 1}, 7), {'body': dict(loc=jerks({0: Z, 36: (.05, 0, -.03), 80: (-.04, 0, .02), 110: Z, L: Z}, 7), rot=jerks({0: Z, 36: (0, 3, 0), 80: (0, -3, 2), 110: Z, L: Z}, 7)),
    **step('b', {0: Z, 76: Z, 80: (-.03, -.05, .13), 84: (-.05, -.08, 0), 106: (-.05, -.08, 0), 110: (-.02, -.04, .11), 114: Z, L: Z})}, loop=True)
# It never runs: its strings haul it up over the enemy, its light runs out below, and they let go. It comes down on him with its whole weight and the press shuts; then it swings home on its strings.
DROP = {0: Z, 7: (0, .10, -.12), 16: (0, .02, 1.05), 22: (0, -.80, 1.62), 25: (0, -1.22, 1.45), 28: (0, -1.52, .42), 30: (0, -1.78, -.40), 33: (0, -1.80, -.24), 36: (0, -1.80, -.38), 40: (0, -1.78, -.30), 48: (0, -1.05, .30), 57: (0, .30, .36), 65: (0, -.08, .06), 73: Z}
dr = track(DROP)
def dangle(sx, sy, late):
    """The feet hang below it while it is in the air, a little behind, and stand wide when it lands."""
    out = {}
    for f in range(0, 81):
        x, y, z = dr(max(0, f - late)); on = float(S(f, 27, 30) * (1 - S(f, 40, 45)))
        zz = max(0., z) * .92
        out[f] = (sx * on * .22 , y + sy * on * .16, zz * (1 - on))
    out[80] = Z
    return out
act('attack', 80, {0: 1, 9: .7, 17: 1.85, 26: 1.95, 28: 1.5, 30: 0, 33: .16, 36: 0, 48: 0, 64: 1}, {'body': dict(loc=DROP, rot={0: Z, 7: (4, 0, 0), 16: (9, 0, 3), 22: (-9, 0, -2), 25: (-5, 0, 0), 28: Z, 30: (3, 0, 0), 36: (1, 0, 0), 48: (9, 0, 0), 57: (-11, 0, 0), 65: (4, 0, 0), 73: Z}),
    **{a: b for k, sx, sy, l_ in (('a', 1, -1, 1), ('b', -1, -1, 2), ('c', 0, 1, 2)) for a, b in step(k, dangle(sx, sy, l_)).items()}},
    bones=lambda f: {'fx_pour': dict(loc=dr(f), scale=(1, max(.02, float(S(f, 12, 18)) * (1.0 + max(0, dr(f)[2])) * (1 - float(S(f, 27, 30)))), 1) if 12 < f < 30 else HIDDEN)}, fx=[dict(bone='fx_ring', start=29, peak=36, hold=37, end=47)], step=dense(20, 40, 80), hit=28)
act('defend', 70, {0: 1, 14: 0, 46: 0, 60: 1}, {'body': dict(loc={0: Z, 13: (0, .12, -.22), 46: (0, .12, -.22), 60: Z}, rot={0: Z, 13: (-4, 0, 0), 46: (-4, 0, 0), 60: Z})}, bones=lambda f: draw_drapes(f, (7, 17), (46, 58)), guard=(16, 46))
# summon: it is a screw press, so it screws itself up out of the ground, the wheel first, one and a half turns; then it drops on its feet, stamps them one after the other, and the press lets go of the nut
TURN_ = {f: -520 * (1 - min(f, 35) / 35) ** 1.35 for f in range(0, 36)}
RISE_ = track({0: (0, 0, -4.3), 8: (0, 0, -3.05), 20: (0, 0, -1.25), 30: (0, 0, .12), 34: (0, 0, .40), 37: (0, 0, .10), 39: (0, 0, -.16), 43: (0, 0, 0), 47: (0, 0, .03), 49: (0, 0, -.12), 53: (0, 0, .05), 55: (0, 0, -.12), 60: Z, 69: Z})
def foot_way(k, at_, late=0):
    """Hangs under it and goes round with it; on the ground each is lifted once and stamped."""
    T = np.array(m.bones['foot' + k][0], float) - V3(0, .10, 0); lo_, ro_ = {}, {}
    for f in range(0, 70):
        a = TURN_.get(f, 0.); c_, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); p_ = V3(T[0] * c_ - T[1] * s_, T[0] * s_ + T[1] * c_, T[2]); air = 1 - float(S(f, 36, 39))
        lo_[f] = tuple(p_ - T + V3(0, 0, float(RISE_(max(0, f - late))[2]) * air + .62 * max(0, math.sin(math.pi * float(np.clip((f - at_ + 6) / 6, 0, 1)))))); ro_[f] = (0, 0, a)
    return {'foot' + k: dict(loc=lo_, rot=ro_)}
act('summon', 69, {0: 0, 50: 0, 58: 1.35, 64: 1}, {'body': dict(loc={f: tuple(RISE_(f)) for f in range(0, 70)}, rot={**{f: (0, 0, a) for f, a in TURN_.items()}, 39: (3, 0, 0), 43: Z, 47: (0, 9, 0), 50: (0, -2, 0), 53: (0, -9, 0), 56: (0, 2, 0), 60: Z}),
    **foot_way('a', 49), **foot_way('b', 55), **foot_way('c', 39)}, reel={n_: {0: 0, 34: 0, 40: 1} for n_ in m.threads}, floor=lambda t: -8 * (1 - float(S(t, 22, 32))), limp=16, step=1)
act('hit', 42, {0: 1, 5: 1.4, 14: .5, 26: 1}, {'body': dict(loc={0: Z, 5: (0, .24, -.04), 15: (0, .12, .0), 30: Z}, rot={0: Z, 5: (-13, 5, 5), 15: (5, 0, 0), 30: Z})}, grip={'*': {0: 1, 2: .1, 13: .1, 24: 1}})
act('defeat', 96, {0: 1, 24: 1, 40: 1.3, 58: 1.3, 66: 0, 69: .12, 72: 0}, {'body': dict(loc={0: Z, 10: (0, 0, .05), 26: (0, 0, -.05), 40: (0, 0, -.92), 44: (0, 0, -.88), 48: (0, 0, -.92)}, rot={0: Z, 10: (0, 4, 0), 24: (0, -8, 0), 40: (6, -4, 0), 46: (4, -3, 0)}),
    **step('a', {0: Z, 28: Z, 40: (.45, -.35, 0)}), **step('b', {0: Z, 28: Z, 40: (-.45, -.30, 0)}), **step('c', {0: Z, 28: Z, 40: (.1, .45, 0)})}, cut={'elbow': 8, 'cL': 13, 'bL': 18, 'cR': 23}, grip={'*': {0: 1, 26: .05}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#0a0612', card=dict(clip='idle', frame=8, yaw=18, pitch=-6, zoom=1.12, fov=40), soft=0)
