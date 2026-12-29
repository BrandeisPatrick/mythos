"""Strixaspis, the Watch on the Wall: an owl whose face is a round shield. The shield is olive bronze with the two great eyes of a guard painted and burning in it; behind it a body of white marble
feathers, a crest of gold like that of a helmet. It sits on the capital of a column that no longer stands."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *

m = Beast('strixaspis', 'Strixaspis, the Watch on the Wall', role='small', attribute='WIND', type='Winged Beast', level=4, atk=1600, defense=1500, accent='#ffd76a', range='melee', reach=3.6,
          lore='The guard fell asleep on the wall and left his shield leaning against the stones, facing the dark. By morning nothing had come over the wall, and something behind the shield turned its head all the way round and looked at him.')
CZ = .36                                                                             # top of the capital
S = Stone()
S.egg((0, .10, CZ + .52), (.34, .33, .46), (-10, 0, 0), k=.06)
S.egg((0, -.02, CZ + .62), (.33, .27, .34), k=.08)
S.egg((0, -.03, CZ + 1.08), (.33, .28, .30), k=.07)
S.limb([(.15, .0, CZ + .30), (.17, -.06, CZ + .17), (.17, -.08, CZ + .09)], [.15, .115, .07], k=.05, mirror=True)
S.limb([(0, .30, CZ + .34), (0, .44, CZ + .10), (0, .52, CZ - .14)], [.20, .17, .10], k=.06, squash=((0, 1, .2), .5))
HC = A(0, -.03, CZ + 1.08)


def plumage(t):
    marble(t, CZ - .1, CZ + 1.4, 71, .4, cut=0)
    S.relief(t)
    a = np.arctan2(t.wx, -(t.wy - .06)); u_ = a * .34
    r, sh, k = t.scales(u_, t.wz, .125, 1.15, 4)
    br = sst(-t.n[:, 1], -.15, .25) * (t.wz < CZ + .95)
    t.shade(.08, k, '#a592c4').shade(.62, sh, '#8676ac').light(.3, sst(r, .6, .95)).raise_(.012, r)
    ins = sst(r, .55, .85) * br * (k > .62)                                          # on the breast each second feather carries a drop of olive
    t.paint(t.ramp(t.wz, [(CZ, B1), (CZ + .9, B2)]), ins * .85)
    legs = (t.wz < CZ + .20) * (t.wy < .16)
    t.paint(M3, legs * .8)
    joint(t, A(.18, .05, CZ + .55), (.55, .2, .8), .42, .048, 1); joint(t, A(-.20, .2, CZ + .75), (.3, .6, -.9), .34, .044, 2)


SHD = A(0, -.30, CZ + 1.10)                                                          # middle of the shield; it looks a little down
SN = unit(A(0, -1, -.05)); R = .52
prof = [(0, .150), (.16, .142), (.32, .110), (.42, .070), (.455, .040), (.52, .034), (.525, .012), (.50, -.004), (.44, .010), (.30, .060), (0, .10)]
sh_ = lathe(prof, 60, 2, 180)
sh_.p0 = sh_.v.copy()


def shield(t):
    x, y, z = t.p.T
    r = np.hypot(x, y); a = np.arctan2(x, y)
    fr = (t.n @ SN > -.1) * 1.
    bronze(t, SHD[2] - R, SHD[2] + R)
    t.paint(t.ramp(r / R, [(0, B2), (.8, B1), (.9, B0)]), fr)
    frieze(t, 0, r, .475, .098, 'key', ((a / (2 * pi)) % 1, 2 * pi * .475), fr)
    X = np.abs(x) - .185; v = y - .035
    e = np.hypot(X, v)
    # the face of an owl: two discs of white rays round the eyes, a gold brow like open wings, the beak between
    d = t.soft(.205 - e) * fr * t.soft(np.abs(x) - .012)
    an = np.arctan2(X, v)
    ray = sst(np.cos(an * 22), -.3, .4)
    t.paint(t.ramp(e, [(.08, M3), (.2, M2)]), d).shade(.5, (1 - ray) * d * sst(e, .11, .14), '#8676ac').raise_(.006, d * ray)
    gold(t, np.maximum(t.soft(.012 - np.abs(e - .205)), t.soft(.011 - np.abs(e - .120))) * fr * t.soft(np.abs(x) - .008), .008)
    q, k = t._way(np.abs(x), y, np.array([(.012, -.02), (.05, .13), (.16, .245), (.30, .305), (.40, .26)]), False, 6)
    gold(t, t.soft(.034 * (1.05 - .75 * k) - q) * fr, .014)
    for i in range(3):                                                               # three laurel leaves on the forehead
        c = np.array([(-.07, .30), (0, .335), (.07, .30)][i]); ta = (-.5, 0, .5)[i]
        p, w = (x - c[0]) * cos(ta) - (y - c[1]) * sin(ta), (x - c[0]) * sin(ta) + (y - c[1]) * cos(ta)
        t.paint(L2, t.soft(.026 * (1 - (w / .07) ** 2) - np.abs(p)) * (np.abs(w) < .07) * fr)
    cr = [(.10, -.44), (.13, -.33), (.08, -.24), (.16, -.17)]                        # an old blow, healed with gold
    q, k = t._way(x, y, np.array(cr), False, 1); gold(t, t.soft(.016 * (1.1 - .6 * k) - q + .006 * t.noise(.05, 4, 1)) * fr, .010)
    t.paint(B0, (1 - fr) * .8)


b = m.bone
b('root', (0, 0, 0), (0, 0, .2)); b('perch', (0, .02, 0), (0, .02, .3), 'root')
b('body', (0, .10, CZ + .30), (0, .0, CZ + .85), 'root'); b('head', (0, .02, CZ + .88), (0, .0, CZ + 1.3), 'body')
TL = m.chain('tail', [A(0, .30, CZ + .34), A(0, .44, CZ + .10), A(0, .52, CZ - .14)], 'body')
b('leg.L', (.16, -.02, CZ + .28), (.17, -.08, CZ + .05), 'body'); b('claw.L', (.17, -.08, CZ + .06), (.17, -.26, CZ + .02), 'leg.L')
W0, W1, W2 = A(.30, .02, CZ + .90), A(.58, .12, CZ + .66), A(.52, .36, CZ + .12)
b('wing1.L', W0, W1, 'body'); b('wing2.L', W1, W2, 'wing1.L')
m.mirror_bones()
m.add(S.mesh(.0125, 9000, plumage), bones=['body', 'head', *TL, 'leg.L', 'leg.R'], power=5)
m.add(sh_.aim(SHD - SN * .03, SN, A(0, 0, -1)).use('metal').paint(B2).surface('smooth').brush(shield), 'head')
for q, n in SIDES:
    c = SHD + A(q * .185, 0, .035) + SN * .108
    b('eye' + n, c, c + A(0, 0, .1), 'head')
    eye(m, c, unit(SN + A(q * .28, 0, 0)), .098, 'eye' + n, up=A(-q * .25, 0, 1), tall=.90)
bk = tube([SHD + SN * .11 + A(0, 0, .03), SHD + SN * .20 + A(0, 0, -.03), SHD + SN * .185 + A(0, 0, -.15), SHD + SN * .14 + A(0, 0, -.21)], [(.050, .035), (.055, .048), (.038, .034), (.003, .003)], 14, 5, sharp=180)
m.add(bk.use('metal').paint(O2).surface('smooth').brush(lambda t: gold(t, 1., 0)), 'head')
# the crest: one fan of horsehair in gold from the forehead to the nape
g_ = np.linspace(-.52, 2.05, 34)
rows = []
for q_, w in ((0, .055), (.35, .075), (.75, .062), (1, .012)):
    rad = .30 + q_ * (.25 + .07 * np.sin(np.clip((g_ + .52) / 2.57, 0, 1) * pi) + .025 * np.abs(np.sin(g_ * 7)) * q_)
    rows.append((rad, w))
P = lambda rad, sx: np.stack([np.full(34, sx), HC[1] + .02 + rad * np.sin(g_) * .92, HC[2] + .02 + rad * np.cos(g_)], 1)
rg = [P(r_, w) for r_, w in rows] + [P(r_, -w) for r_, w in rows[::-1]]
V = np.array(rg); n1, n2 = V.shape[:2]; ix = np.arange(n1 * n2).reshape(n1, n2)
F = [(ix[i, j], ix[(i + 1) % n1, j], ix[(i + 1) % n1, j + 1], ix[i, j + 1]) for i in range(n1) for j in range(n2 - 1)] + [tuple(ix[:, 0])[::-1], tuple(ix[:, -1])]
cr = Geo(V.reshape(-1, 3), F, mat='bone', sharp=180)
if (cr.normals()[ix[1, 15]] @ A(1, 0, 0)) < 0:
    cr.f = [x[::-1] for x in cr.f]


def crest(t):
    y, z = t.wy - HC[1] - .02, t.wz - HC[2] - .02
    r = np.hypot(y / .92, z); a = np.arctan2(y / .92, z)
    t.paint(t.ramp((r - .3) / .32, [(0, O0), (.4, O1), (.8, O2), (1, O3)]))
    d = np.abs(((a / .105 + .10 * (r - .3) / .32) % 1) - .5) * .105 * r
    t.shade(.6, t.soft(.010 - d, .006), '#8a5008').raise_(-.008, t.soft(.012 - d, .008))
    frieze(t, a * .34, r, .325, .050, 'plain')


m.add(cr.paint(O2).surface('smooth').brush(crest), 'head')
# wings: folded along the body, one sheet each
LEAD = spline([W0 + A(-.06, -.02, .04), W0 + A(.14, .03, -.04), W1 + A(.03, -.04, .02), (W1 + W2) / 2 + A(.06, -.05, .0), W2 + A(.05, -.02, -.02)], 8)
TIP = spline([A(.22, .36, CZ + .62), A(.30, .48, CZ + .34), A(.38, .56, CZ + .10), A(.46, .58, CZ - .10), A(.52, .46, CZ - .16)], 8)


def wing(t):
    quills(t, .15, .46, .84, 3, .52, back=(M1, M2))
    f_, y = t.x, t.z
    frieze(t, f_ * .15, y * .46, .045, .085, 'wave')
    t.paint(t.ramp(t.wz, [(CZ, B0), (CZ + .9, B2)]), y < .015)
    joint(t, A(.55, .25, CZ + .45), (.2, .5, 1), .30, .040, 3)


m.add(wing_sheet(LEAD, TIP, 6, -.05, (1, -.3, 0), .035, .15, 55, 9, wing), bones=['wing1.L', 'wing2.L'], power=5, mirror=True)
for q, n in SIDES:                                                                   # feet: three gold talons each, one form
    T = Stone()
    c = A(q * .17, -.09, CZ + .055)
    T.egg(c, (.062, .062, .05), k=.03)
    for a in (-.55, 0, .55):
        d = A(sin(a), -cos(a), 0)
        T.limb([c, c + d * .10 + UP * .025, c + d * .175 + UP * .0, c + d * .205 - UP * .055], [.040, .034, .028, .004], k=.02)
    m.add(T.mesh(.008, 700, lambda t: (t.paint(O2), gold(t, 1., 0)), 'metal', O2), 'claw' + n)
# the capital of an Ionic column: two scrolls, a cushion, a slab
sl = block((.86, .62, .085), 1.0, .015, 3).move(0, 0, CZ - .045); st = lathe([(0, 0), (.27, 0), (.27, .10), (.235, .14), (.235, .20), (0, .20)], 40, 1, 40)
cu = block((.78, .50, .12), 1.0, .03, 3).move(0, 0, CZ - .14)


def slab(t):
    marble(t, -.2, .5, 81, .4, cut=.12)
    e = np.maximum(np.abs(t.wx) / .43, np.abs(t.wy) / .31)
    frieze(t, np.where(np.abs(t.wx) / .43 > np.abs(t.wy) / .31, t.wy, t.wx), t.wz, CZ - .045, .075, 'tongue', None, sst(e, .96, .98) * (t.wz > CZ - .09))
    chip(t, A(.43, .30, CZ - .04), .13, 5)


def drum(t):
    a = (np.arctan2(t.wx, -t.wy) / (2 * pi)) % 1; r = np.hypot(t.wx, t.wy)
    marble(t, -.2, .5, 83, .4, cut=.12)
    s_ = np.sin(((a * 16) % 1) * pi) * (t.wz < .11) * (r > .24)
    t.shade(.5, s_ ** 2, '#8676ac').raise_(-.014, s_)
    frieze(t, 0, t.wz, .165, .055, 'laurel', (a, 2 * pi * .235), (r > .22) * 1.)


m.add(sl.use('stone').paint(M2).surface('smooth').brush(slab), 'perch'); m.add(cu.use('stone').paint(M2).surface('smooth').brush(lambda t: marble(t, -.2, .5, 82, .4, cut=.12)), 'perch')
m.add(st.use('stone').paint(M2).surface('smooth').brush(drum), 'perch')


def scroll(t):
    x, z = (t.wx - np.sign(t.wx) * .37), t.wz - (CZ - .20)
    marble(t, -.2, .5, 84, .4, cut=0)
    r = np.hypot(x, z); a = np.arctan2(z, x * np.sign(t.wx))
    sp = np.abs((((r / .052) + a / (2 * pi)) % 1) - .5) * .052
    end = sst(np.abs(t.n[:, 1]), .6, .8)
    gold(t, np.maximum(t.soft(.0095 - sp), t.soft(.026 - r)) * end, .008)
    gold(t, t.soft(.014 - np.abs(np.abs(t.wy) - .0)) * (1 - end), .008)


m.add(lathe([(0, -.27), (.125, -.27), (.135, -.24), (.105, 0), (.135, .24), (.125, .27), (0, .27)], 32, 2, 50).rot(90, 0, 0).move(.37, 0, CZ - .20).use('stone').paint(M2).surface('smooth').brush(scroll), 'perch', mirror=True)


def ps(at=(0, 0, 0), body=0, turn=0, head=0, yaw=0, tilt=0, open_=0, flap=0, sweep=0, tail=0, leg=0, claw=0, eye=1., perch=0):
    """open_ 0..1 spreads the wings; flap in degrees, + = up; yaw turns the shield, as only an owl can."""
    p = {'body': dict(rot=(body, 0, turn), loc=at), 'head': (head, tilt, yaw), TL[0]: (tail, 0, 0), 'eye.L': dict(scale=(1, 1, eye)), 'eye.R': dict(scale=(1, 1, eye))}
    p.update(both('wing1', -30 * open_, -62 * open_ - flap, -(20 * open_ + sweep))); p.update(both('wing2', -30 * open_, -48 * open_ - flap * .5, -10 * open_))
    p.update(both('leg', -leg)); p.update(both('claw', claw))
    for n in ('wing1.L', 'wing1.R', 'wing2.L', 'wing2.R'):
        p[n]['scale'] = 1 + .22 * open_
    return p


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g1'], 1.0, 'ring')
fxb(m, 'fx_shield', (0, -1.15, 1.35), (0, -1, 0))
m.add((wreath(1.0, 24, .22, .8) + disc_ring(.92, .85, 48, GF[1], GF[2], .30, .05)).aim((0, -1.15, 1.35), (0, -1, .05)), 'fx_shield')
dust = Dust(m, 'chip', 9, .05, 23)
m.move('idle', 110, {0: ST, 20: ps(head=2, yaw=-4), 30: ps(yaw=-46, tilt=-8), 48: ps(yaw=-46, tilt=-8), 52: ps(yaw=-46, tilt=-8, eye=.1), 56: ps(yaw=-44, tilt=-6), 68: ps(yaw=38, tilt=10), 84: ps(yaw=38, tilt=10), 96: ps(yaw=0, head=-2), 110: ST}, loop=True, step=3)
# its stone is its weapon: it grips it, carries it up with two heavy beats, swings and lets go; then it follows, lands on it and brings it home
def st(y=0, z=0, r=(0, 0, 0)):
    return {'perch': dict(loc=(0, y, z), rot=r)}


W_ = lambda flap, **k: dict(open_=1., flap=flap, **k)
K = {0: {**ST, **st()}, 5: {**ps((0, .02, -.10), 8, head=6, open_=.45, flap=12), **st()}, 9: {**ps((0, .0, -.05), 0, head=2, leg=-4, claw=8, **W_(36)), **st()}, 13: {**ps((0, .04, .56), 4, head=4, tail=8, leg=-4, claw=8, **W_(-30)), **st(.04, .60, (4, 0, 0))}, 16: {**ps((0, .12, .72), -6, head=8, leg=-4, claw=8, **W_(34)), **st(.12, .76, (-4, 0, 4))},
     20: {**ps((0, .22, .92), -8, head=10, tail=6, leg=-4, claw=8, **W_(-26)), **st(.24, .96, (-12, 0, 6))}, 23: {**ps((0, .10, .94), -14, head=14, leg=8, claw=6, **W_(24)), **st(.14, .98, (-16, 0, 6))}, 25: {**ps((0, -.75, .86), -4, head=8, leg=26, claw=4, **W_(10, sweep=-6)), **st(-.92, .84, (18, 8, 8))}, 27: {**ps((0, -1.38, .74), -20, head=18, leg=54, claw=-14, tail=-12, **W_(30, sweep=10)), **st(-1.95, .90, (40, 22, 14))},
     30: {**ps((0, -1.52, .76), -28, head=22, leg=50, claw=-20, tail=-20, **W_(38, sweep=16)), **st(-2.75, .80, (62, 34, 22))}, 32: {**ps((0, -1.62, .90), -20, head=20, leg=40, claw=-16, tail=-16, **W_(8, sweep=8)), **st(-2.86, .62, (50, 26, 24))}, 35: {**ps((0, -1.85, 1.05), -10, head=18, leg=24, tail=-6, **W_(-26)), **st(-2.80, .30, (24, 12, 26))}, 38: {**ps((0, -2.10, 1.10), -8, head=16, leg=16, **W_(24)), **st(-2.76, .0, (0, 0, 27))}, 40: {**ps((0, -2.30, 1.06), -6, head=14, leg=14, **W_(28)), **st(-2.76, .05, (-4, -2, 27))},
     42: {**ps((0, -2.46, .96), -4, head=12, leg=10, tail=6, **W_(-10)), **st(-2.76, .0, (0, 0, 27))}, 47: {**ps((0, -2.70, .56), -6, head=10, leg=8, claw=-10, turn=16, **W_(30)), **st(-2.76, .0, (0, 0, 27))}, 52: {**ps((0, -2.76, -.05), 8, head=4, claw=8, turn=22, **W_(16)), **st(-2.76, .0, (0, 0, 27))}, 55: {**ps((0, -2.70, .04), 0, claw=8, turn=18, **W_(36)), **st(-2.70, .06, (0, 0, 22))}, 59: {**ps((0, -2.0, .74), 6, claw=8, turn=10, tail=8, **W_(-26)), **st(-2.0, .76, (6, 0, 12))}, 63: {**ps((0, -1.15, .80), -2, claw=8, turn=4, **W_(30)), **st(-1.15, .82, (-4, 0, 5))},
     68: {**ps((0, -.32, .40), -8, claw=8, tail=4, **W_(-16)), **st(-.32, .42, (-6, 0, 0))}, 73: {**ps((0, 0, -.05), 3, open_=.5, flap=14), **st()}, 78: {**ST, **st()}}
dust.go(K, 30, A(0, -3.05, .95), 17, 1.0, .9)
m.move('attack', 78, K, step=1, hit=30)
G = ps((0, .02, -.16), 16, head=4, open_=.55, flap=-10, sweep=64, eye=.6)
K = {0: ST, 11: G, 24: ps((0, .04, -.18), 17, head=4, open_=.55, flap=-10, sweep=66, eye=.55), 38: G, 50: ps(open_=.2), 60: ST}
show(K, 'fx_shield', (11, .2), (17, 1), (37, 1.03), (44, .05)); show(K, 'fx_w1', (11, .3), (19, 1.1), (37, 1.15), (44, .05))
m.move('defend', 60, K, guard=(14, 39))
# summon: only a shield leans there. It opens its eyes, lifts itself, and an owl unfolds behind it
Z0 = ps((0, .02, -.20), 26, head=22, eye=.02)
K = {0: Z0, 14: Z0, 19: ps((0, .02, -.20), 26, head=20), 27: ps((0, .02, -.18), 22, head=8, yaw=30, tilt=10), 38: ps((0, 0, .10), -12, head=-6, open_=1., flap=26), 45: ps((0, 0, .04), -8, head=-4, open_=1., flap=-8), 52: ps((0, 0, 0), 0, open_=.5), 62: ST}
show(K, 'fx_w0', (3, .3), (14, .95), (34, 1.1), (45, 1.5), (51, .05)); show(K, 'fx_g1', (36, .3), (47, 1.6), (52, .05))
dust.go(K, 34, (0, -.1, .4), 18, 1.0, 1.0)
m.move('summon', 62, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=39, yaw=24, pitch=2, zoom=1.0), ao_tint='#7a6a9a')
