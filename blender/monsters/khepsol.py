"""Khepsol, a real scarab in flight: shell of dark enamel, wing cases thrown open, honey-coloured wings, and the disc of the sun in its fore-legs."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks')]
from egypt import *
from egypt import _seg

m = Insect('khepsol', 'Khepsol, Roller of the Morning', deck='Egypt', role='small', attribute='FIRE', type='Insect', level=3, atk=1200, defense=2100, accent='#ffb347', range='melee', reach=3.6,
         lore='Every night it takes the sun home, and every morning it brings it back cleaner. It has asked twice for a cart.')
TILT = 26.                                                                  # nose up in flight
_c, _s = cos(math.radians(TILT)), sin(math.radians(TILT))
world = lambda v: A(v[0], v[1] * _c - v[2] * _s, v[1] * _s + v[2] * _c)     # a direction of the world, seen from the tilted body


m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, .10, .46), (0, -.20, .48), 'root')
m.bone('head', (0, -.42, .47), (0, -.70, .43), 'body')
for s_, n in ((1, '.L'), (-1, '.R')):
    m.bone('case' + n, (s_ * .10, -.12, .72), (s_ * .20, .45, .68), 'body')
    m.bone('wing' + n, (s_ * .17, -.02, .64), (s_ * .85, .02, .80), 'body')
    m.bone('tip' + n, (s_ * .85, .02, .80), (s_ * 1.55, .20, .86), 'wing' + n)

# ---- under the cases: breast, and an abdomen of seven rings that shows when they open
m.add(beast([ball((.38, .40, .22), 30, 18).move(0, -.02, .44), ball((.30, .30, .20), 24, 16).move(0, -.26, .43)], .026, 6, 2600).brush(lambda t: enamel(t, .25 + .35 * t.n[:, 2])), 'body')


def rings(t):
    k = t.s / .108; f = k - np.floor(k)
    up = t.wz > .46
    t.paint(t.ramp(np.clip(.25 + .75 * f, 0, 1), [(0, '#0a0d1c'), (.6, '#3b2a24'), (1, '#8a5a2c')]), 1.)
    t.paint(t.ramp(f, [(0, INK), (1, '#15304a')]), (~up) * 1.)
    t.raise_(.018, f); t.shade(.7, t.soft(.012 - f * .108), '#02030a')


m.ringed([(0, .02, .47), (0, .22, .475), (0, .45, .47), (0, .66, .44), (0, .82, .40)], [(.36, .20), (.40, .22), (.36, .20), (.24, .14), (.03, .02)], rings, ['body'], 30, 6)

# ---- the wing cases: half a dome each, fine grooves, a hair of gold on the edge
th, sv = np.linspace(0, 1, 15), np.linspace(0, 1, 23)
prof = lambda v: np.sqrt(np.clip(1 - (np.clip(v - .24, -1, 1) / .765) ** 2 * np.where(v > .24, 1, 1.9), 0, 1))
pts, uv = [], []
for a in th:
    A_ = math.radians(1 + 103 * a); r = prof(sv)
    pts.append(np.stack([.475 * r * sin(A_) + .004, -.13 + .98 * sv, .40 + .375 * r * cos(A_)], 1)); uv.append(np.stack([np.full(23, a * .78), sv * .98], 1))


def cased(t):
    u, v = t.x, t.z
    inside = t.y > .5
    enamel(t, .62 - u * .62 + .16 * np.sin(v * 3.1) + .10 * t.noise(.5, 3, 1))
    f = u / .087; g = np.abs(f - np.floor(f) - .5)                          # grooves with small pits, as on the living animal
    on = t.soft(v - .06, .04) * t.soft(.90 - v, .05)
    gr = smoothstep(g, .40, .5) * on; t.shade(.85, gr, INK); t.raise_(-.010, gr)
    t.light(.30, smoothstep(np.abs(g - .18), .10, 0) * on * smoothstep(v, .75, .1), '#6fc4c8')
    e = np.minimum(np.minimum(u, .78 - u), np.minimum(v, .98 - v) + .01)
    gold(t, t.soft(.013 - e)); t.raise_(.006, t.soft(.016 - e, .008))
    t.paint(t.ramp(v, [(0, '#4a2c18'), (1, '#a8713a')]), inside * 1.)       # the inner side, thin horn
    t.shade(.5, inside * smoothstep(g, .42, .5), '#1c0d08')


m.add(sheet(np.array(pts), np.array(uv), .026).brush(cased).tile('lacquer', plain=True), 'case.L', mirror=True)

# ---- the shield of the breast
pr = ball((.460, .300, .315), 40, 26)
pr.v[:, 2] = np.where(pr.v[:, 2] < 0, pr.v[:, 2] * .55, pr.v[:, 2])
pr.v[:, 0] *= 1 - .22 * smoothstep(-pr.v[:, 1], .0, .30)                    # narrower towards the head
pr.p0 = pr.v.copy()


def breast(t):
    x, y, z = t.x, t.y, t.z
    enamel(t, .20 + z * 2.1 + .08 * t.noise(.4, 3, 2))
    mid = t.soft(.009 - np.abs(x)) * (z > 0) * t.soft(y + .20); t.shade(.8, mid, INK); t.raise_(-.010, mid)
    pit = t.soft(.030 - np.hypot(np.abs(x) - .26, y + .02)) * (z > 0); t.shade(.7, pit, INK); t.raise_(-.012, pit)
    rim = t.soft(.011 - np.abs(z + .035)); gold(t, rim); t.raise_(.006, rim)


m.add(pr.use('bone').surface('smooth').brush(breast).tile('lacquer', plain=True).move(0, -.24, .485), 'body')

# ---- the head: a broad shovel with six teeth, two black bead eyes at its sides, feelers with a fan at the end
hb = ball((.215, .19, .115), 28, 16).move(0, -.53, .46)
m.add(hb.use('bone').surface('smooth').brush(lambda t: enamel(t, .30 + (t.wz - .46) * 4.2)).tile('lacquer', plain=True), 'head')
an = np.radians(np.linspace(-98, 98, 49)); rad = np.linspace(0, 1, 7)
lob = .300 + .062 * np.abs(sin(np.linspace(0, 6 * pi, 49))) ** .55
P_ = np.array([[[sin(a) * (.10 + (l - .10) * q), -.53 - cos(a) * (.08 + (l * .86 - .08) * q), .475 - .10 * q ** 2 + .028 * q] for q in rad] for a, l in zip(an, lob)])
U_ = np.array([[[i / 48 * 6, q] for q in rad] for i in range(49)])


def shovel(t):
    k, q = t.x, t.z
    enamel(t, .78 - .55 * q)
    f = np.abs(k - np.floor(k) - .5)
    c = smoothstep(f, .40, .5) * smoothstep(q, .35, .8); t.shade(.75, c, INK); t.raise_(-.010, c)
    gold(t, smoothstep(q, .90, .97), v=.55 + 0 * q)


m.add(sheet(P_, U_, np.array([.05, .05, .046, .038, .028, .020, .008])[None]).brush(shovel).tile('lacquer', plain=True), 'head')
for sx in (1, -1):
    m.add(ball((.038, .050, .038), 16, 10).move(sx * .195, -.505, .490).paint('#0a0508').use('gem'), 'head')
    m.add(tube([(sx * .17, -.62, .43), (sx * .29, -.74, .42), (sx * .36, -.80, .46)], [.013, .011, .012], 8, 5, sharp=180).paint('#3b2a24').use('bone').surface('smooth'), 'head')
    for k in range(3):
        m.add(ball((.014, .050, .026), 10, 8).rot(0, 0, sx * (10 + 26 * k)).move(sx * (.375 + .018 * k), -.835 + .012 * k, .465 + .012 * k).paint('#a8713a').use('bone').surface('smooth'), 'head')

# ---- the sun: a disc of gold, lit from inside, carried above the head
R = .47
DC = A(0, -.20, .47) + world(A(0, -.62, .80)); DN = unit(world(A(0, -1, .10)))
m.bone('sun', DC, DC + DN * .3, 'body')
UPD = unit(world(A(0, .1, 1)))


def rim_(t):
    r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x)
    gold(t, v=.30 + .55 * smoothstep(np.abs(r - R * .88), R * .12, 0))
    f = a / (2 * pi) * 28; f = np.abs(f - np.floor(f) - .5)
    c = t.soft((.5 - f) * .10 - .036, .006) * t.soft(.030 - np.abs(r - R * .875)); t.paint(INK, (1 - t.soft((.5 - f) * .10 - .012, .006)) * t.soft(.032 - np.abs(r - R * .875))); t.raise_(.006, c)


m.add(lathe([(R * .74, -.045), (R * .80, -.055), (R * .97, -.040), (R, 0), (R * .97, .040), (R * .80, .055), (R * .74, .045), (R * .74, -.045)], 64, 1, 180).paint('#ffffff').use('metal').surface('smooth').brush(rim_).aim(DC, DN, UPD), 'sun')
ds = lathe([(0, -.050), (R * .30, -.046), (R * .56, -.036), (R * .77, -.018), (R * .77, .018), (R * .56, .036), (R * .30, .046), (0, .050)], 48, 1, 180)
rr = np.hypot(ds.v[:, 0], ds.v[:, 1]) / R
ds.col[:, :3] = ramp([(0, '#fff6d8'), (.45, '#ffd774'), (1, '#ff9a2e')], rr / .77)
m.add(ds.use('glow:#ffb347').aim(DC, DN, UPD), 'sun')

# ---- six legs, each with thigh, toothed shin, a thin foot of beads and two claws
ex = unit(np.cross(UPD, DN))
grip = DC + ex * R * .80 - UPD * R * .62
LEG = {'a': ([(.20, -.38, .38), tuple(A(.46, -.60, .50)), tuple(grip + ex * .10 - UPD * .20), tuple(grip)], .070),
       'b': ([(.28, -.08, .34), (.66, -.24, .22), (.92, -.02, -.10), (1.02, .10, -.34)], .062),
       'c': ([(.24, .16, .34), (.56, .46, .16), (.72, .84, -.12), (.78, 1.06, -.32)], .066)}
for k, (q, w) in LEG.items():
    q = [A(*x) for x in q]
    m.bone(f'u{k}.L', q[0], q[1], 'body'); m.bone(f'l{k}.L', q[1], q[2], f'u{k}.L'); m.bone(f'f{k}.L', q[2], q[3], f'l{k}.L')
    chitin = lambda t: (enamel(t, .42 + .38 * t.n[:, 2], .3), t.light(.25, smoothstep(np.abs(t.n[:, 2] - .75), .2, 0), '#6fc4c8'))
    m.add(tube([q[0], q[0] * .5 + q[1] * .5, q[1]], [w * .8, w * 1.30, w * .62], 14, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(chitin), f'u{k}.L', mirror=True)
    d = unit(q[2] - q[1]); o = unit(np.cross(d, (0, 1, 0) if k != 'a' else DN)); o = o * np.sign(o[0] + 1e-6)
    m.add(tube([q[1], q[1] * .6 + q[2] * .4, q[2]], [w * .52, w * .78, w * (.98 if k == 'a' else .74)], 12, 5, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(chitin), f'l{k}.L', mirror=True)
    for j, u in enumerate((.42, .68, .94)):                                 # the teeth of the shin
        b = q[1] * (1 - u) + q[2] * u; L_ = w * (1.5 + .5 * j) * (1.15 if k == 'a' else .85)
        m.add(tube([b, b + o * L_ * .6 + d * L_ * .25, b + o * L_ * 1.1 + d * L_ * .8], [w * .46, w * .30, .002], 8, 3, sharp=180).paint(NIGHT).use('bone').surface('smooth'), f'l{k}.L', mirror=True)
    n = 5; u = np.linspace(0, 1, n * 4 + 1); fp = q[2][None] * (1 - u[:, None]) + q[3][None] * u[:, None]
    m.add(tube(fp, w * (.20 + .13 * np.abs(sin(u * n * pi)) ** .8), 8, 1, sharp=180).paint('#2b2230').use('bone').surface('smooth'), f'f{k}.L', mirror=True)
    e = unit(q[3] - q[2])
    for sg in (1, -1):
        m.add(tube([q[3] - e * .01, q[3] + e * .05 + o * .035 * sg, q[3] + e * .10 + o * .015 * sg], [.016, .013, .002], 7, 3, sharp=180).paint(GOLD0).use('bone').surface('smooth'), f'f{k}.L', mirror=True)
m.mirror_bones()

# ---- the wings: honey membrane, dark veins that fan out from the shoulder, folded at the joint like the real ones
S1, V1 = np.linspace(0, 1, 31), np.linspace(0, 1, 9)
X = .15 + 1.62 * S1
Yl = -.03 - .20 * sin(np.clip(S1 / .62, 0, 1) * pi / 2) + .52 * np.clip(S1 - .50, 0, 1) ** 1.6 * 1.9
Z = .645 + .30 * sin(S1 * 1.5) - .05 * S1 ** 2
CH = np.interp(S1, [0, .08, .30, .55, .75, .90, .97, 1], [.10, .34, .62, .70, .62, .42, .22, .02])
WP = np.array([[(x - .10 * v * c, y + c * v, z - .10 * c * v ** 1.5 + .012 * sin(v * 5 * pi) * min(1, c * 2)) for v in V1] for x, y, z, c in zip(X, Yl, Z, CH)])
WU = np.array([[(x, y + c * v) for v in V1] for x, y, c in zip(X, Yl, CH)])
END = [(.62, .52), (.88, .56), (1.12, .52), (1.34, .50), (1.55, .44), (1.70, .34)]


def skin(t):
    x, y = t.x, t.z
    s1 = (x - .15) / 1.62; yl = np.interp(s1, S1, Yl); c = np.interp(s1, S1, CH); v = np.clip((y - yl) / np.maximum(c, .02), 0, 1)
    t.paint(t.ramp(np.clip(.15 + .75 * v + .12 * t.noise(.35, 4, 2), 0, 1), [(0, '#7a4116'), (.35, '#c98232'), (.75, '#efbd6a'), (1, '#f9dda0')]))
    t.paint('#2a6f80', .60 * smoothstep(s1, .62, 1.0))                      # the tip shimmers sea blue
    ve = 0 * x
    for i, (ex_, ey_) in enumerate(END):
        ax, ay = .16 + .12 * i, -.02 - .025 * i
        ve = np.maximum(ve, t.soft(_seg(x, y, ax, ay, ex_, ey_, .008)))
    for i in range(5):
        a_, b_ = END[i], END[i + 1]; f = .52 + .07 * (i % 2)
        P0 = [(.16 + .12 * j) + (END[j][0] - .16 - .12 * j) * f for j in (i, i + 1)]; P1 = [(-.02 - .025 * j) + (END[j][1] + .02 + .025 * j) * f for j in (i, i + 1)]
        ve = np.maximum(ve, t.soft(_seg(x, y, P0[0], P1[0], P0[1], P1[1], .006)))
    lead = t.soft(.030 - (y - yl)); ve = np.maximum(ve, lead)
    t.paint('#241420', ve * .95); t.raise_(.006, ve)
    k = np.exp(-(((x - .92) / .10) ** 2 + ((y - yl - .03) / .05) ** 2)); t.paint('#241420', np.clip(k * 1.3, 0, 1))      # the joint


m.add(sheet(WP, WU, .014).brush(skin), bones=['wing.L', 'tip.L'], power=6, mirror=True)

# ---------------------------------------------------------------- effects
for i in range(2):
    fxbone(m, f'fx_wave{i}'); m.add(sandring(.55 + .12 * i, .42, .22 + .05 * i, 40, i).move(0, 0, .5), f'fx_wave{i}')
fxbone(m, 'fx_sun'); m.add(sunring(.62, .14).move(0, 0, .5), 'fx_sun'); m.add(sunring(.90, .06, al=.7).move(0, 0, .5), 'fx_sun')
for i in range(2):
    fxbone(m, f'fx_grain{i}'); m.add(grains(14, .40, .030, i + 3).move(0, 0, .5), f'fx_grain{i}')

# ---------------------------------------------------------------- movement: always in the air
case = lambda a, o: both('case', a, 0, o)
beat = lambda n, amp=15: [dict(bones=['wing' + d, 'tip' + d], axis='y', amp=amp * (1 if d == '.R' else -1), cycles=n, lag=.10) for d in ('.L', '.R')]
legs = lambda a: {**both('ub', a, 0, 0), **both('uc', a, 0, 0)}
m.stance({'body': dict(rot=(-TILT, 0, 0), loc=(0, .10, .84)), 'head': (10, 0, 0), **case(58, 42), **both('wing', 0, -8, -4)})
m.clip('idle', 90, {0: {}, 45: {'body': dict(loc=(0, 0, .08), rot=(-3, 0, 3)), 'sun': (0, 0, 0), **legs(5), **case(3, 2)}, 90: {}}, wave=beat(6), loop=True)
ATT, HIT = 62, 30
BY = lambda y, z, r, **k: {'body': dict(loc=(0, y, z), rot=(r, 0, 0)), **k}
S_ = lambda a, s=1.0, y=0: dict(rot=(a, 0, 0), scale=s, loc=(0, y, 0))          # a is the rolling, see SPIN
WG = lambda z: both('wing', 0, 0, z)
# it turns the disc on its edge, winds it up, rolls it into him like a wheel, lets it grind there, and with one more push of the wings it goes on over him
K = {0: {'sun': S_(0)}, 9: {**BY(.34, .18, -10), 'head': (-4, 0, 0), **legs(-8), **case(4, 2), 'sun': S_(-50, 1.03, .02)}, 16: {**BY(.62, .30, -17), 'head': (-6, 0, 0), **legs(-14), **case(8, 5), 'sun': S_(-90, 1.06, .05), **WG(8)}, 20: {**BY(.50, .26, -14), 'head': (-6, 0, 0), **legs(-12), **case(8, 5), 'sun': S_(-60, 1.08, .04), **WG(6)},
     25: {**BY(-.80, .02, 10), 'head': (0, 0, 0), **legs(12), **case(8, 5), 'sun': S_(150, 1.12), **WG(-16)}, HIT: {**BY(-1.95, -.12, 23), 'head': (6, 0, 0), **legs(26), **case(9, 6), 'sun': S_(400, 1.18, .06), **WG(-28)}, 32: {**BY(-1.90, -.10, 19), 'head': (4, 0, 0), **legs(22), **case(9, 6), 'sun': S_(520, 1.20, .02), **WG(-22)},
     35: {**BY(-2.02, -.12, 22), 'head': (6, 0, 0), **legs(26), **case(6, 4), 'sun': S_(690, 1.18, .05), **WG(-6)}, 40: {**BY(-2.42, -.14, 27), 'head': (8, 0, 0), **legs(32), **case(11, 7), 'sun': S_(940, 1.16, -.05), **WG(-32)}, 44: {**BY(-2.30, .02, 16), 'head': (4, 0, 0), **legs(18), **case(8, 5), 'sun': S_(1030, 1.10), **WG(-10)},
     52: {**BY(-.95, .24, -10), 'head': (-2, 0, 0), **legs(-6), **case(4, 2), 'sun': S_(1075, 1.04), **WG(4)}, 58: {**BY(-.18, .08, -4), 'sun': S_(1080)}, ATT: {'sun': S_(1080)}}
K = dense(K, ATT)
EDGE = Vector(DN).rotation_difference(Vector((1, 0, 0)))                     # the disc on its edge
up_ = pchip([0, 4, 15, 47, 58, ATT], [0, 0, 1, 1, 0, 0], np.arange(ATT + 1))
for f in range(ATT + 1):
    a = K[f]['sun']['rot'][0]; K[f]['sun']['rot'] = tuple(deg(Quaternion((1, 0, 0), math.radians(a)) @ Quaternion().slerp(EDGE, float(up_[f]))))
fx = {}; HP = A(0, -3.15, .75)
for i in range(2):                                                          # what it grinds off flies up behind the ball, twice
    f0 = HIT + 6 * i; q = 1 - 2 * i
    show(fx, f'fx_grain{i}', (f0, .3, to(HP)), (f0 + 4, 1.1, to(HP + A(.12 * q, .15, .55)), (40, 0, 0)), (f0 + 9, 1.6, to(HP + A(.2 * q, .45, .80)), (90, 0, 0)), (f0 + 16, .05, to(HP + A(.25 * q, .8, .05)), (140, 0, 0)))
m.clip('attack', ATT, merged(K, fx), wave=beat(6, 18), hit=HIT)
DEF, GA, GB = 62, 13, 46                                                    # it shuts its shell and holds the sun before it like a shield
fold = lambda k=.04: both('wing', 0, 10, 60, scale=k)
SHELL = {'body': dict(loc=(0, .06, -.62), rot=(10, 0, 0)), 'head': (8, 0, 0), **case(-58, -42), **fold(), **legs(-14), 'sun': dict(loc=(0, -.22, -.42), rot=(14, 0, 0), scale=1.25), **both('ua', 24, 0, 0)}
HITB = {**SHELL, 'body': dict(loc=(0, .26, -.62), rot=(5, 0, 0))}
fx = {}; SP = A(0, -1.45, .85)
show(fx, 'fx_sun', (GA, .3, to(SP)), (GA + 6, 1.15, to(SP)), (GB - 2, 1.2, to(SP)), (GB + 6, 1.5, to(SP)), (GB + 7, .03, to(SP)))
show(fx, 'fx_wave0', (8, .4, to((0, -.2, .02))), (13, 1.6, to((0, -.2, .02))), (21, (2.2, 2.2, .5), to((0, -.2, .02))), (25, (2.4, 2.4, .03), to((0, -.2, .02))))
m.clip('defend', DEF, merged({GA: SHELL, 27: SHELL, 30: HITB, 37: SHELL, GB: SHELL}, fx), guard=(GA, GB))
SUM = 64
SLEEP = {'body': dict(loc=(0, .10, -.72), rot=(26, 0, 0)), 'head': (10, 0, 0), **case(-58, -42), **fold(.02), 'sun': dict(scale=.10), **legs(-20)}
HIGH = {'body': dict(loc=(0, 0, .40), rot=(-8, 0, 0)), **case(8, 6), 'sun': dict(scale=1.25)}
fx = {}
show(fx, 'fx_wave1', (2, .5, to((0, -.1, .02))), (9, 1.5, to((0, -.1, .02))), (18, (2.0, 2.0, .5), to((0, -.1, .02))), (22, (2.2, 2.2, .03), to((0, -.1, .02))))
show(fx, 'fx_sun', (22, .3, to((0, -.75, 2.30))), (32, 1.3, to((0, -.75, 2.30))), (43, 1.9, to((0, -.75, 2.30))), (47, .03, to((0, -.75, 2.30))))
m.clip('summon', SUM, merged({0: SLEEP, 13: SLEEP, 30: HIGH, 46: HIGH}, fx), wave=beat(5, 12))

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=57, pitch=42, zoom=1.28), ao=0 if '--draft' in sys.argv else .5)
