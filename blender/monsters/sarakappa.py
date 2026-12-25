"""Sarakappa, Wrestler of the Ford: a water spirit who carries his river in a dish on his head. A broad wrestler's body, the sea painted on a lacquered shell with the
moon in its middle, a rope belt with a painted apron. He strikes with the open hand and guards with his back (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('sarakappa', 'Sarakappa, Wrestler of the Ford', attribute='WATER', type='Aqua', level=4, atk=1600, defense=1700, range='melee', reach=3.3, role='small', accent='#8fd0ff',
          lore='He challenges everyone who wants to cross, and he always bows first, for the water in his dish is polite as well. Bow back and he has already lost; most travellers remember this on the other bank.')

HZ = .74
m.bone('hips', (0, .02, HZ), (0, .02, HZ + .2), 'root')
m.bone('chest', (0, .02, HZ + .2), (0, 0, 1.22), 'hips')
m.bone('head', (0, -.10, 1.27), (0, -.20, 1.62), 'chest')
m.bone('jaw', (0, -.30, 1.34), (0, -.56, 1.28), 'head')
HP, KN, AN = A(.20, .02, .70), A(.43, -.20, .47), A(.42, .02, .13)
SH, EL, WR = A(.36, .0, 1.10), A(.66, .06, .92), A(.80, -.18, .72)
m.bone('thigh.L', HP, KN, 'hips'); m.bone('shin.L', KN, AN, 'thigh.L'); m.bone('foot.L', AN, AN + A(.05, -.24, -.08), 'shin.L')
m.bone('upper.L', SH, EL, 'chest'); m.bone('fore.L', EL, WR, 'upper.L'); m.bone('hand.L', WR, WR + A(.05, -.17, -.06), 'fore.L')
apron = m.chain('apron', [(0, -.36, .74), (0, -.42, .52), (0, -.42, .26)], 'hips')
m.mirror_bones()


def skin(t):
    x, y, z = t.wx, t.wy, t.wz
    wash(t, z, [(0, INK), (.2, N0), (.7, N1), (1.2, N2), (1.55, '#5a57ac')], INK, .55)
    ax = np.abs(x)
    belly = t.edge(-y - .13 - ax * .32 - .35 * np.maximum(z - 1.02, 0), 0, .005, .012, .12, 2) * t.soft(z - .55) * t.soft(1.24 - z) * t.soft(.33 - ax)   # belly: pale plates
    v = (z + .10 * x * x) / .105
    f = v % 1
    t.paint(t.ramp(f, [(0, P0), (.2, P1), (.85, P2), (1, P2)]), belly).shade(.55, smoothstep(np.abs(f - .02), .09, .0) * belly, V0).raise_(-.008, smoothstep(np.abs(f - .02), .08, .0) * belly)
    t.paint(INK, t.band(-y - .13 - ax * .32 - .35 * np.maximum(z - 1.02, 0), 0, .012) * t.soft(z - .55) * t.soft(1.24 - z) * t.soft(.33 - ax) * .8)
    s, k = t.spots(.13, .020, 3, vary=.5)                                   # wet skin: lighter drops on the back of limbs and head
    t.paint(N3, s * smoothstep(t.n[:, 2], .05, .5) * (1 - belly) * (z > .3) * .75).raise_(.004, s * smoothstep(t.n[:, 2], .05, .5) * (1 - belly))
    arm = smoothstep(ax, .44, .50) * (z > .62)                              # the river as a tattoo round the forearm
    d = (ax - .46) / .34
    for i in range(3):
        c = .60 + .055 * i + .018 * np.sin(z * 34 + y * 20)
        t.paint((P1, P1, V1)[i], t.band(ax, c, (.030, .014, .012)[i]) * arm)
    leg = (z < .60) * smoothstep(ax, .2, .26)
    t.paint(P1, t.band(z + .015 * np.sin(np.arctan2(x - np.sign(x) * .42, -y) * 5), .335, .026) * leg).paint(V1, t.band(z, .285, .012) * leg)
    web = t.soft(.055 - z) * (y < -.14)
    t.paint(N3, web * .35)
    t.light(.14, smoothstep(t.n[:, 2], .6, 1) * (1 - belly), N3)


def face(t):
    x, y, z = np.abs(t.wx), t.wy, t.wz
    wash(t, z, [(1.2, N1), (1.45, N2), (1.65, '#5a57ac')], INK, .5)
    b = t.soft(-y - .455 + .55 * np.maximum(z - 1.40, 0), .008)             # the beak: old gold lacquer with an ink border
    t.paint(t.ramp(-y, [(.42, G0), (.58, G1), (.70, G2)]), b).paint(INK, t.band(-y - .455 + .55 * np.maximum(z - 1.40, 0), 0, .018)).raise_(.006, b)
    seen = smoothstep(-t.n[:, 1], .0, .2)
    d = np.hypot((x - .148) / 1.15, z - 1.455)
    t.paint(V1, t.soft(.090 - d) * seen).paint(INK, t.band(d, .092, .015) * seen)
    t.paint(INK, stroke(t, [(.035, 1.500), (.13, 1.545), (.25, 1.585)], .045, (x, z, seen), seed=2, dry=.4))
    for i in range(2):
        t.paint(P1, stroke(t, [(.23, 1.40 - .05 * i), (.29, 1.375 - .06 * i), (.33, 1.33 - .07 * i)], .024, (x, z, 1.0), seed=i, dry=.5))


parts = [ball((.40, .345, .40), 26, 16).move(0, .01, .92), ball((.345, .30, .24), 24, 14).move(0, .02, .68), ball((.42, .27, .20), 24, 12).move(0, .02, 1.12), tube([(0, -.02, 1.12), (0, -.14, 1.34)], [(.21, .19), (.16, .16)], 18, 4)]
for q in (1, -1):
    f = A(q, 1, 1)
    parts += [tube([HP * f + A(-q * .04, 0, .04), (HP + KN) / 2 * f, KN * f, (KN + AN) / 2 * f + A(0, .03, 0), AN * f], [(.20, .20), (.195, .20), (.135, .135), (.120, .125), (.085, .085)], 18, 5),
              tube([AN * f + A(0, .07, -.055), AN * f + A(q * .02, -.08, -.070), AN * f + A(q * .05, -.24, -.090), AN * f + A(q * .06, -.31, -.105)], [(.075, .060), (.110, .058), (.165, .036), (.150, .016)], 20, 4),
              tube([SH * f + A(-q * .06, 0, .0), (SH + EL) / 2 * f, EL * f, (EL + WR) / 2 * f, WR * f], [(.150, .150), (.118, .120), (.095, .095), (.105, .105), (.068, .064)], 18, 5),
              tube([WR * f, WR * f + A(q * .015, -.075, -.025), WR * f + A(q * .035, -.15, -.045), WR * f + A(q * .045, -.225, -.055)], [(.070, .055), (.112, .050), (.135, .034), (.120, .016)], 18, 4, up=(q * .5, 0, 1))]
    for i, (a_, l_) in enumerate(((-34, .13), (-6, .17), (22, .15), (62, .10))):      # fingers that end the web
        r = math.radians(a_) * q; o = WR * f + A(q * .035, -.13, -.042)
        d = unit(A(sin(r) * 1.0 + q * .15, -cos(r), -.22))
        parts.append(tube([o + d * .02, o + d * l_ * .7, o + d * (l_ + .045)], [.036, .031, .022], 10, 3))
body = fuse(parts, .020, 5, 9500)
body.v[:, 2] = np.maximum(body.v[:, 2], .004); body.p0 = body.v.copy()
bn = ['hips', 'chest', 'head'] + [b + s for b in ('thigh', 'shin', 'foot', 'upper', 'fore', 'hand') for s in ('.L', '.R')]
body.paint('#ffffff').skin(bn, 5)
W = m._weights(body); x, z = body.v[:, 0], body.v[:, 2]
for b in W:
    if b[-2:] in ('.L', '.R'):
        W[b] = W[b] * smoothstep(x * (1 if b[-1] == 'L' else -1), -.01, .12)
        if b[:-2] in ('upper', 'fore', 'hand'):
            W[b] = W[b] * smoothstep(np.abs(x), .24, .42)
W['chest'] = W['chest'] + 1e-4
tot = sum(W.values()); body.w = ('map', {b: w / tot for b, w in W.items()}, 0)
m.add(body.brush(skin))

HD = A(0, -.23, 1.46)
head = fuse([ball((.275, .265, .225), 26, 16).move(*HD), ball((.16, .10, .10), 18, 10).move(0, -.36, 1.36), tube([(0, -.36, 1.405), (0, -.52, 1.385), (0, -.64, 1.345), (0, -.705, 1.285)], [(.185, .105), (.150, .070), (.095, .046), (.022, .014)], 24, 5)], .014, 4, 3600)
head.p0 = head.v.copy()
m.add(head.brush(face), 'head')
jaw = tube([(0, -.32, 1.325), (0, -.50, 1.300), (0, -.625, 1.285), (0, -.655, 1.285)], [(.150, .045), (.125, .034), (.070, .022), (.02, .01)], 18, 4, sharp=180)
m.add(jaw.brush(lambda t: (wash(t, -t.wy, [(.3, N1), (.42, G0), (.62, G1)], V0), t.paint(V0, (t.n[:, 2] > .5) * 1.0))), 'jaw')
for q in (1, -1):
    m.add(eye(.066, .18, iris=.86).rot(0, 0, q * 26).rot(-8, 0, 0).move(q * .146, -.425, 1.462), 'head')

# ---- the dish with the river in it, and the hair under its rim
DC = A(0, -.17, 1.64)
nz = 60
a = np.linspace(0, 2 * pi, nz, endpoint=False)
tuft = 1 + .10 * np.abs(sin(a * 6.5))
rows = []
for o in (0, .016):
    R = []
    for r, z_, k in ((.150, .035, 0), (.235, .020, 0), (.300, -.040, .3), (.335, -.125, .8), (.345, -.205, 1)):
        rr = (r - o) * 1.0
        fr = np.maximum(cos(a), 0) ** 2 * k
        R.append(DC + np.stack([rr * sin(a), -rr * cos(a) * (1 + .02 * fr), z_ * (1 + (tuft - 1) * 2.2 * k) + .085 * fr - o * .5], 1))
    rows.append(np.array(R))
hair = sheet(rows[0], rows[1], True, mat='hair')


def locks(t):
    a = np.arctan2(t.wx - DC[0], -(t.wy - DC[1]))
    wash(t, t.wz, [(1.42, '#2b2a5c'), (1.55, N0), (1.68, INK)], INK, .5)
    f = np.abs(((a * 6.5 / pi) % 1) - .5) * 2
    t.shade(.7, smoothstep(f, .80, 1.0), INK).raise_(.010, 1 - f ** 2)
    h = t.noise(.014, 3, 1, on=(a * .33, 0 * a, t.wz), stretch=(1, 1, 12))
    t.paint(N3, smoothstep(h, .35, .8) * .35 * t.band(t.wz, 1.545, .06, .04)).paint(N3, t.band(t.wz, 1.548 + .01 * np.sin(a * 13), .022, .010) * .35)


m.add(hair.brush(locks), 'head')


def porcelain(t):
    r = np.hypot(t.x, t.y); up = t.n[:, 2] > 0
    t.paint(P2).shade(.35, t.hollow, N2)
    a = np.arctan2(t.x, -t.y)
    d = .176 + .012 * np.sin(a * 9)
    t.paint(N2, t.band(r, .205, .016) + t.band(r, d, .010)).paint(N1, t.stripes(a * .2, .0698, .30) * t.band(r, .190, .020))
    fans(t, a * .19, t.z * 1.4 + .3, .040, (~up) * 1.0, N2, .9)
    _, rim, _ = t.cells(.17, 5, jitter=.95)
    gold(t, t.soft((.06 - rim) * .06, .002) * (np.abs(a - 1.9) < .9))


dish = turned([(0, -.020), (.10, -.018), (.165, .005), (.218, .052), (.226, .066), (.214, .070), (.196, .060)], 44, 3)
dish.v = dish.v * 1.0; dish.p0 = dish.v.copy()
tilt = (8, 0, 0)
m.add(dish.rot(*tilt).move(*(DC + A(0, 0, .035))).brush(porcelain), 'head')
water = turned([(0, .046), (.200, .046), (.200, .067), (.10, .069), (0, .069)], 40, 1, 'gem'); water.p0 = water.v.copy()


def river(t):
    r = np.hypot(t.x, t.y)
    t.paint(t.ramp(r, [(0, '#8fd4ea'), (.12, '#4d8fd0'), (.2, N2)]))
    for k in (.055, .105, .150):
        t.paint(P2, t.band(np.hypot(t.x + .02, t.y - .01), k + .004 * np.sin(np.arctan2(t.y, t.x) * 3 + k * 40), .008) * (np.abs((np.arctan2(t.y, t.x) + k * 30 + pi) % (2 * pi) - pi) < 2.2) * .85)


m.bone('water', DC + A(0, 0, .08), DC + A(0, 0, .2), 'head')
m.add(water.rot(*tilt).move(*(DC + A(0, 0, .035))).brush(river), 'water')

# ---- the shell: the family's picture
SC = A(0, .20, .97)


def shell(t):
    x, z = t.wx - SC[0], t.wz - SC[2]
    e = np.sqrt((x / .50) ** 2 + (z / .56) ** 2)
    back = smoothstep(t.n[:, 1], -.1, .15)
    wash(t, z, [(-.6, INK), (-.1, N0), (.5, N1)], INK, .4)
    fans(t, x, z + 3, .098, back * t.soft(.90 - e, .01) * t.soft(np.hypot(x, z - .06) - .265, .01), P1, .80, .006)
    t.paint(t.ramp(z, [(-.5, N0), (.5, N1)]), t.soft(.275 - np.hypot(x, z - .06), .012))
    moon(t, 0, SC[2] + .06, .185, (t.wx, t.wz, back))
    t.paint(t.ramp(t.n[:, 2], [(-.6, V0), (.2, V1), (1, V2)]), t.soft(e - .90, .008)).raise_(.012, t.soft(e - .90, .012))
    gold(t, t.band(e * .53, .90 * .53, .016))
    _, rim, _ = t.cells(.30, 11, jitter=.95)
    gold(t, t.soft((.05 - rim) * .11, .002) * back * smoothstep(np.hypot(x - .24, z + .24), .26, .16))
    t.paint(P1, (1 - back))


g = ball((.50, .335, .56), 40, 26).move(*SC); y = g.v[:, 1]
g.v[:, 1] = np.where(y < SC[1] - .02, SC[1] - .02 + (y - SC[1] + .02) * .16, y)
g.v[:, 1] += .05 * ((g.v[:, 2] - SC[2]) / .5) * -1
g.p0 = g.v.copy()
m.add(g.use('bone').brush(shell), 'chest')

# ---- rope belt and apron
b = np.linspace(0, 2 * pi, 41)
BP = np.stack([.368 * sin(b), .03 - .345 * cos(b), .735 + .015 * cos(b)], 1)
m.add(tube(BP, .056, 14, 1, cap='none', sharp=180).use('cloth').brush(lambda t: rope(t, V0, V2, .11, line=INK)), 'hips')
AW, AH = .40, .50


def cloth_(t):
    u, v = t.x, t.z / AH
    wash(t, v, [(0, N0), (.5, N1), (1, N2)], INK)
    f = t.y < .5
    surf(t, u + .05, -t.z, -.62 * AH, .055, .27, 2, N0, P1, P2, f * 1.0, lines=3, step=.030, relief=.005)
    k = t.soft(.085 - np.hypot(u, t.z - .155)) * f
    t.paint(V1, k); crest(t, 0, -.155, .078, (u, -t.z, f * 1.0), col=P2)
    for s in (-1, 1):
        t.paint(V1, t.band(u, s * (AW / 2 - .018), .030))
    t.paint(G1, t.soft(v - .90) * (np.abs(((u / .028) % 1) - .5) < .36)).paint(V0, t.soft(v - .90) * (np.abs(((u / .028) % 1) - .5) >= .36))
    gold(t, t.band(v * AH, .895 * AH, .012))


g = cloth(lambda u, v: np.stack([u * (AW / 2 + .02 * v), -.375 - .055 * np.sin(v * 2.2) + .05 * u ** 2 + .008 * cos(u * 9) * v, .735 - v * AH], -1), 13, 14, .014, (AW, AH))
m.add(chain_w(m, g, apron, np.interp(g.V, [0, .08, 1], [0, 0, 2])).brush(cloth_))

# ---------------------------------------------------------------- effects: the ford
END = A(0, -3.15, 1.0)
fx_ring(m, 'fx_palm', A(0, -1.9, 1.05), FRONT, .55, .16, ('#eaf6ff', N3), .85)
fx_mist(m, 'fx_burst', END, .9, 8, 5, (N1, '#5a78c8', '#a9c8ea'), .45, .55)
fx_drops(m, 'fx_drops', END, 14, 1.05, .060, col=('#3d5bb0', '#a9c8ea'))
fx_ring(m, 'fx_ring', END * [1, 1, 0] + UP * .04, UP, 1.1, .2, (P1, N2), .75)
fx_ring(m, 'fx_stomp', (0, 0, .03), UP, 1.0, .16, (P1, N2), .75)
fx_drops(m, 'fx_splash', (0, -.2, .15), 13, 1.05, .050, 5, ('#3d5bb0', '#a9c8ea'), (0, 0, .35))
fx_mist(m, 'fx_fog', (0, 0, .10), 1.05, 7, 2, (N1, N2, N3), .5, .14)
fx_ring(m, 'fx_moon', A(0, -1.0, .95), A(0, -1, .2), .80, .20, ('#cfe6fa', N2), .8)
n = fx_bone(m, 'fx_wave', (0, -1.6, .02))                                   # one roll of the sea that runs ahead of the hand
q = np.linspace(-1, 1, 25)
for i, (h, c0, c1, al) in enumerate(((.95, N1, N3, .85), (.70, N0, N2, .8))):
    g = loft([np.stack([q * (1.05 - .2 * i), 0 * q - 1.6 + .55 * (1 - s) ** 1.5 - .20 * s ** 3 + .20 * q ** 2 + .12 * i, .02 + h * s * (1 - .75 * q ** 2) * (1 + .06 * sin(q * 14))], 1) for s in np.linspace(0, 1, 9)])
    zz = np.repeat(np.linspace(0, 1, 9), 25)
    g.col = np.concatenate([ramp([(0, c0), (.7, c1), (.90, c1), (.93, P2), (1, P2)], zz), (al * np.tile(1 - np.abs(q) ** 4, 9))[:, None]], 1)
    m.add(g.use('fx'), n)

# ---------------------------------------------------------------- moves
FT = {s: AN * [1 if s == '.L' else -1, 1, 1] for s in ('.L', '.R')}


def feet(L, yaw=None, off=None, palm=None):
    """The feet stand where they are, turn with the body by yaw = {frame: degrees}, and step by off = {side: {frame: (x, y, z, tip)}}.
    palm = {side: {frame: (weight, x, y, z, tilt)}} brings an open hand to a place in space; weight 0 leaves the arm to the keys."""
    yk = dict(yaw or {}); yk.setdefault(0, 0); yk.setdefault(L, 0); x = sorted(yk); Y = pchip(x, [yk[k] for k in x], np.arange(L + 1))
    T_ = {}
    for s, ks in (off or {}).items():
        ks = dict(ks); ks.setdefault(0, (0, 0, 0, 0)); ks.setdefault(L, (0, 0, 0, 0)); x = sorted(ks)
        T_[s] = np.stack([pchip(x, [ks[k][i] for k in x], np.arange(L + 1)) for i in range(4)], 1)

    H_ = {}
    for s, ks in (palm or {}).items():
        x = sorted(ks); H_[s] = np.stack([pchip(x, [ks[k][i] for k in x], np.arange(L + 1)) for i in range(5)], 1)

    def live(a, f):
        for s, h in H_.items():
            if h[f][0] > .001:
                q0 = a.d('hand' + s).to_quaternion(); w = float(h[f][0])
                a.reach('upper' + s, 'fore' + s, 'hand' + s, a.at('hand' + s, a.h['hand' + s]).lerp(Vector(h[f][1:4]), w), (.9 if s == '.L' else -.9, .3, -.5), q0.slerp(quat((h[f][4], 0, 0)), w))
        r = quat((0, 0, Y[f]))
        for s, p in FT.items():
            o = T_[s][f] if s in T_ else np.zeros(4)
            a.reach('thigh' + s, 'shin' + s, 'foot' + s, r @ Vector(p) + Vector(o[:3]), r @ Vector((.9 if s == '.L' else -.9, -1, .1)), r @ quat((o[3], 0, 0)))
    return live


m.stance({'hips': dict(loc=(0, 0, -.05), rot=(5, 0, 0)), 'chest': (4, 0, 0), 'head': (-6, 0, 0), 'upper.L': (-14, 14, -22), 'upper.R': (-14, -14, 22), 'fore.L': (-10, 0, -20), 'fore.R': (-10, 0, 20), 'hand.L': (-28, 0, 0), 'hand.R': (-28, 0, 0)})
SOFT = [dict(bones=apron, w=.5, gain=.8, amp=2.5, phase=.3, most=45)]
P = lambda hz=0, hy=0, hr=(0, 0, 0), ch=(0, 0, 0), hd=(0, 0, 0), L=None, R=None, jaw=0, hx=0: {'hips': dict(loc=(hx, hy, hz), rot=hr), 'chest': ch, 'head': hd, 'jaw': (jaw, 0, 0), **{b + '.L': v for b, v in zip(('upper', 'fore', 'hand'), L or ((0, 0, 0),) * 3)}, **{b + '.R': v for b, v in zip(('upper', 'fore', 'hand'), R or ((0, 0, 0),) * 3)}}
mir = lambda L: tuple((a, -b, -c) for a, b, c in L)
m.move('idle', 84, {0: P(), 42: P(-.035, 0, (1, 0, 0), (-3, 0, 0), (2, 0, 0), ((3, -4, 0), (0, 0, 0), (6, 0, 0)), mir(((3, -4, 0), (0, 0, 0), (6, 0, 0)))), 84: P()}, feet(84), SOFT, loop=True, step=3)
HIT = 36
BENT = ((10, 30, 10), (-30, 0, -60), (0, 0, 0))
CO = ((24, 8, 60), (-20, 0, -95), (-30, 0, 0))                               # hand drawn back beside the ribs
PU = ((0, -16, -62), (0, 0, 62), (-62, 0, 0))                                 # and thrown forward, open
SH_ = {q: {0: (0, .6 * k, -.3, .8, 0), 9: (1, .62 * k, -.42, .62, -10), 16: (1, .60 * k, -.42, .60, -10), 22: (0, .6 * k, -.3, .8, 0), 70: (0, .6 * k, -.3, .8, 0)} for q, k in (('.L', 1), ('.R', -1))}
K = {0: P(), 11: P(.02, 0, (0, 22, 0), (0, 6, 0), (0, -14, 0), BENT, mir(BENT), hx=.16), 16: P(-.02, 0, (0, 0, 0), (6, 0, 0), (0, 0, 0), BENT, mir(BENT)),
     25: P(-.13, .16, (8, 0, -26), (4, 0, -22), (-2, 0, 40), PU, mir(CO), 0), 33: P(-.12, -.46, (10, 0, 14), (2, 0, 20), (-6, 0, -30), CO, mir(PU), 16),
     HIT: P(-.12, -.80, (10, 0, 26), (2, 0, 34), (-8, 0, -52), CO, mir(PU), 22), 45: P(-.13, -.84, (10, 0, 25), (2, 0, 32), (-8, 0, -50), CO, mir(PU), 16), 56: P(-.03, -.35), 70: P()}
show(K, 'fx_stomp', (15, .2), (21, 1.05), (26, 1.25), (29, 0)); show(K, 'fx_splash', (15, .2), (20, .9), (25, 1.05, (0, 0, -.1)), (28, 0, (0, 0, -.2)))
show(K, 'fx_wave', (28, .25, (0, .9, -.05)), (33, .85, (0, .1, 0)), (HIT + 1, 1.15, (0, -1.0, 0)), (HIT + 6, 1.1, (0, -1.5, -.15)), (HIT + 10, 0, (0, -1.7, -.3)))
show(K, 'fx_palm', (HIT - 3, .3, (0, .4, 0)), (HIT + 2, 1.0, (0, -.3, 0)), (HIT + 7, 1.35, (0, -.7, 0)), (HIT + 10, 0, (0, -.9, 0)))
show(K, 'fx_burst', (HIT, .3), (HIT + 6, 1.0, (0, 0, 0), (0, 0, 40)), (HIT + 14, 1.1, (0, 0, .1), (0, 0, 80)), (HIT + 19, 0, (0, 0, .2), (0, 0, 100)))
show(K, 'fx_drops', (HIT, .2), (HIT + 6, 1.0), (HIT + 12, 1.12, (0, 0, -.3)), (HIT + 15, 0, (0, 0, -.5)))
show(K, 'fx_ring', (HIT + 1, .2), (HIT + 8, 1.05), (HIT + 12, 1.2), (HIT + 15, 0))
STEP = {'.R': {0: (0, 0, 0, 0), 6: (-.10, 0, .16, 10), 11: (-.26, 0, .40, 0), 15: (0, 0, 0, 0), 27: (0, 0, 0, 0), 31: (.06, -.42, .10, 0), 35: (.10, -.78, 0, 0), 48: (.10, -.78, 0, 0), 56: (.05, -.40, .10, 0), 63: (0, 0, 0, 0)},
        '.L': {35: (0, 0, 0, 0), HIT: (0, -.06, 0, 0), 48: (0, -.06, 0, 0), 58: (0, 0, 0, 0)}}
PALM = {'.R': {0: (0, -.6, -.3, .8, 0), 19: (0, -.55, .1, .85, -60), 26: (1, -.55, .20, .85, -60), 30: (1, -.45, -.35, .95, -70), 34: (1, -.30, -2.0, 1.08, -82), 46: (1, -.30, -2.05, 1.05, -82), 58: (0, -.5, -.8, .9, -30), 70: (0, -.6, -.3, .8, 0)},
        '.L': {0: (0, .5, -.6, 1., 0), 18: (0, .45, -.6, 1., -70), 25: (1, .22, -.62, 1.05, -82), 31: (1, .30, -.70, 1.0, -80), 37: (0, .5, -.6, .9, -40), 70: (0, .5, -.6, 1., 0)}}
m.move('attack', 70, K, feet(70, None, STEP, PALM), SOFT, hit=HIT)
# Guard: he turns his back, draws in head and arms, and lets the shell take it.
IN = ((26, 44, -20), (-60, 0, -40), (0, 0, 0))
T = lambda y, z=-.20, d=0: P(z, -.05 + d, (16, 0, y), (20, 0, 0), (34, 0, 0), IN, mir(IN))
K = {0: P(), 12: T(180), 26: T(180), 30: T(180, -.25, .14), 38: T(180), 46: T(180), 62: P(), 66: P()}
show(K, 'fx_moon', (10, .3, (0, .2, 0)), (16, 1.0, (0, 0, 0)), (27, .97), (31, 1.10), (38, 1.0), (46, 1.0), (53, 0))
show(K, 'fx_splash', (28, .3, (0, -.7, .5)), (33, 1.0, (0, -.7, .5)), (39, 1.1, (0, -.7, .2)), (43, 0, (0, -.7, 0)))
show(K, 'fx_fog', (8, .3), (16, 1.0, (0, 0, 0), (0, 0, 40)), (46, 1.05, (0, 0, 0), (0, 0, 120)), (56, 0, (0, 0, 0), (0, 0, 150)))
hop = lambda f0, f1: {f0: (0, 0, 0, 0), (f0 + f1) // 2: (0, 0, .14, 0), f1: (0, 0, 0, 0)}
m.move('defend', 66, K, feet(66, {0: 0, 12: 180, 46: 180, 62: 0}, {'.L': {**hop(2, 10), **hop(48, 56)}, '.R': {**hop(5, 12), **hop(52, 61)}}), SOFT, guard=(12, 47))
# Arrival: the shell lies in the ford like a stone; it turns, he comes up, stamps and spreads his hands.
LIE = P(-.40, 0, (20, 0, 180), (26, 0, 0), (40, 0, 0), IN, mir(IN))
OPENH = {q: {0: (0, .8 * k, -.1, 1.2, 0), 24: (0, .8 * k, -.1, 1.2, -60), 33: (1, .98 * k, -.34, 1.42, -80), 48: (1, .98 * k, -.34, 1.30, -80), 60: (0, .85 * k, -.3, .95, -40), 66: (0, .85 * k, -.3, .9, -30)} for q, k in (('.L', 1), ('.R', -1))}
WIDE = ((0, 0, 0), (0, 0, 0), (0, 0, 0))
K = {0: LIE, 14: LIE, 26: P(-.16, 0, (10, 0, 0), (10, 0, 0), (8, 0, 0), IN, mir(IN)), 32: P(.02, 0, (0, 20, 0), (-4, 6, 0), (-4, -12, 0), WIDE, mir(WIDE), hx=.15), 38: P(-.10, 0, (6, 0, 0), (-6, 0, 0), (-8, 0, 0), WIDE, mir(WIDE), 20), 48: P(-.07, 0, (4, 0, 0), (-4, 0, 0), (-6, 0, 0), WIDE, mir(WIDE), 10), 66: P()}
show(K, 'fx_stomp', (3, .2), (12, .9), (18, 1.2), (22, 0)); show(K, 'fx_ring', (37, .3, (0, 3.15, 0)), (43, 1.05, (0, 3.15, 0)), (48, 1.3, (0, 3.15, 0)), (51, 0, (0, 3.15, 0)))
show(K, 'fx_splash', (37, .3), (42, 1.15), (48, 1.25, (0, 0, -.1)), (52, 0, (0, 0, -.2)))
show(K, 'fx_fog', (2, .5), (16, 1.0, (0, 0, 0), (0, 0, 40)), (34, 1.15, (0, 0, 0), (0, 0, 90)), (48, 0, (0, 0, .1), (0, 0, 130)))
m.move('summon', 66, K, feet(66, {0: 180, 14: 180, 25: 0}, {'.L': hop(15, 22), '.R': {**hop(18, 25), 32: (-.24, 0, .36, 0), 37: (0, 0, 0, 0)}}, OPENH), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=40, yaw=16, pitch=6, zoom=1.15), ao_tint='#2a2850', soft=1)
