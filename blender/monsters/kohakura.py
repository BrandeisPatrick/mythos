"""Kohakura, Ninefold Dusk: a fox of nine tails. A lean night-blue body, a pale painted face, a twisted rope round the neck; and nine great tails, on each of
them the same evening sea in brush and ink. Few forms, all the rest is painted (decks/yokai.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from yokai import *

m = Yokai('kohakura', 'Kohakura, Ninefold Dusk', attribute='FIRE', type='Beast', level=7, atk=2600, defense=2300, range='ranged', reach=6.4, role='ace', accent='#ffb45a',
          lore='Every hundred years the evening gave her one more tail, and she thanked it by keeping the night waiting a little longer. The ninth was a farewell present; since then nobody has seen the sun hurry.')

PV, HS = A(0, -.92, 2.00), A(1.80, 1.48, 1.70)                             # the head is modelled small and grown about this point
big = lambda p: (A(*p) - PV) * HS + PV


def grow(g):
    g.p0 = g.v.copy(); g.v = (g.v - PV) * HS + PV
    return g


# ---------------------------------------------------------------- bones: a fox walks on her toes, elbow and knee sit high
m.bone('hips', (0, .74, 1.42), (0, .36, 1.44), 'root')
m.bone('spine', (0, .36, 1.44), (0, -.10, 1.46), 'hips')
m.bone('chest', (0, -.10, 1.46), (0, -.62, 1.56), 'spine')
m.bone('neck', (0, -.62, 1.56), (0, -.86, 1.92), 'chest')
m.bone('head', (0, -.86, 1.94), (0, -1.05, 2.22), 'neck')
m.bone('jaw', big((0, -1.10, 1.99)), big((0, -1.50, 1.90)), 'head')
HE = A(0, -1.04, 2.10)
m.bone('ear.L', big((.15, -.93, 2.26)), big((.25, -.88, 2.70)), 'head')
F = [(.22, -.56, 1.36), (.235, -.36, .93), (.225, -.52, .42), (.225, -.60, .10)]
B = [(.21, .74, 1.36), (.27, .50, .90), (.255, .98, .50), (.25, .86, .10)]
for n, P in (('f', F), ('b', B)):
    for i, q in enumerate(('1', '2', '3')):
        m.bone(f'{n}{q}.L', P[i], P[i + 1], ('chest' if n == 'f' else 'hips') if i == 0 else f'{n}{i}.L')
    m.bone(f'{n}4.L', P[3], np.array(P[3]) + A(0, -.20, -.05), f'{n}3.L')
m.mirror_bones()
NT = 9
TH = np.radians(np.linspace(-74, 74, NT))
TP, TB = [], []
for i, th in enumerate(TH):
    o = 1 if i % 2 else 0                                                  # every other tail stands a little further back and lower
    L = (2.62, 2.02, 2.32)[abs(i - 4) % 3] - .12 * abs(th); bend = A(cos(th), 0, -sin(th)) * (.17 if i % 2 else -.17)
    d = A(sin(th) * .98, 0, cos(th) * .92 + .12)
    b = A(.10 * sin(th), .98, 1.42 + .06 * cos(th))
    pts = [b, b + A(sin(th) * .20, .36, -.02 + .10 * cos(th)), b + d * L * .40 + A(0, .62 + .20 * o, 0) + bend, b + d * L * .74 + A(0, .74 + .28 * o, 0) - bend, b + d * L + A(sin(th) * .06, .44 + .26 * o, .02), b + d * L * 1.10 + A(-sin(th) * .10, .10 + .2 * o, .06)]
    P = spline(np.array(pts), 6); TP.append(P)
    TB.append(m.chain(f't{i}_', [P[k] for k in (2, 9, 16, 23, 30)], 'hips'))


# ---------------------------------------------------------------- paint
def coat(t):
    """The body: night above, pale at breast, belly and toes; locks only on ruff and spine."""
    x, y, z = t.wx, t.wy, t.wz
    wash(t, z, [(0, INK), (.25, N0), (.9, N1), (1.55, N2), (1.9, '#5a57ac')], INK, .6)
    ax = np.interp(y, [-1.1, -.6, 0, .8], [1.95, 1.55, 1.46, 1.42])
    a = np.arctan2(x, z - ax)
    ruff = smoothstep(y, -.42, -.58) * smoothstep(z, .95, 1.2)
    ridge = smoothstep(np.abs(a), 1.0, .4) * smoothstep(z, 1.35, 1.5) * (y > -.7)
    fur(t, a * .36, -y * .9 + z * np.where(y < -.4, .75, .15), .15, 2, INK, N3, .55)
    calm = np.clip(1 - np.maximum(ruff, ridge * .8), 0, 1)
    t.paint(t.ramp(z, [(0, INK), (.25, N0), (.9, N1), (1.5, '#454292')]), calm * .88).shade(.45, t.hollow * calm, INK)
    t.h = t.h * (1 - calm)
    pale = t.edge(-y * .62 - np.abs(x) * .75 + (z - 1.2) * .10, .345, .012, .05, .16, 4) * t.soft(z - 1.02, .04)   # breast: a bib of pale locks
    r, rim, k = t.scales(x + .02 * np.sin(z * 18), z, .17, 1.9, 5)
    t.paint(t.ramp(r, [(0, P0), (.5, P1), (1, P2)]), pale).shade(.4, rim * pale, V0)
    sock = t.edge(z, .40, .01, .05, .10, 7)                                 # dark stockings with a brushed edge
    t.paint(t.ramp(z, [(.0, N0), (.42, N1)]), (1 - sock)).paint(V1, t.band(z + .05 * t.noise(.10, 7, 1), .42, .020))
    for k_ in (-.045, .045):                                                # toes
        t.paint(INK, t.soft(.010 - np.abs(np.abs(x) - .235 - k_)) * t.soft(.10 - z) * (t.n[:, 1] < .3))
    t.light(.34, smoothstep(t.n[:, 2], .3, 1) * calm, N3)
    side = smoothstep(np.abs(t.n[:, 0]), .15, .40)
    moon(t, .30, 1.44, .215, (-y, z, side))                                 # the sign of the family, on both shoulders
    for i in range(3):
        t.paint(P1, stroke(t, [(.34 + .13 * i, 1.48 - .03 * i), (.47 + .13 * i, 1.33 - .02 * i), (.50 + .13 * i, 1.12)], .055, (y, z, side), seed=i, dry=.55) * .9)


def face(t):
    x, y, z = np.abs(t.x), t.y, t.z
    q = -(y + 1.0)                                                          # 0 at the skull, .72 at the nose
    wash(t, z, [(1.86, N1), (2.1, N2), (2.35, '#5a57ac')], INK, .5)
    line = 2.115 + .055 * smoothstep(q, .05, .55) - .30 * np.maximum(.10 - q, 0) - .16 * smoothstep(x, .16, .30)
    pale = t.edge(line - z, 0, .004, .015, .06, 3)                          # the pale mask of muzzle and cheeks
    t.paint(t.ramp(line - z, [(0, P2), (.12, P1), (.30, P0)]), pale).paint(INK, t.band(z, line, .012) * .8)
    s = lambda p, w, sd=0, dry=.5: stroke(t, p, w, (y, z, smoothstep(np.abs(t.n[:, 0]), .1, .3)), seed=sd, dry=dry)
    for i in range(3):                                                      # three strokes on the cheek
        t.paint(V1, s([(-1.20 + .02 * i, 2.035 - .055 * i), (-1.07, 2.015 - .065 * i), (-.93, 2.03 - .085 * i)], .040, i))
    t.paint(V1, s([(-1.42, 2.125), (-1.27, 2.185), (-1.12, 2.255), (-1.0, 2.35)], .060, 5, .35))       # a flame over the eye
    t.paint(INK, s([(-1.40, 2.090), (-1.30, 2.135), (-1.18, 2.175), (-1.06, 2.185)], .050, 6, .3))      # the painted lid
    up = smoothstep(t.n[:, 2], .2, .5)
    f = (t.x, -y, up)
    t.paint(P2, stroke(t, [(0, 1.12), (0, 1.24), (0, 1.36)], .050, f, seed=8, dry=.4)).paint(V1, t.soft(.034 - np.hypot(t.x, y + 1.075)) * up)
    t.paint(INK, t.soft(q - .655, .008))
    t.paint(INK, t.band(z, 1.975 + .03 * smoothstep(q, .3, .6), .012) * (q > .12) * (np.abs(t.n[:, 0]) > .2))


def tail_art(i):
    def fn(t):
        L = t.z.max(); v = t.z / L; u = t.around()
        wash(t, v, [(0, INK), (.18, N0), (.45, N1), (.62, N2), (.70, '#5a57ac')], INK, .5)
        fur(t, u, L - t.z + 3, .19, i, N0, N3, .40 * 1.0)
        calm = smoothstep(v, .22, .32) * .8
        t.paint(t.ramp(v, [(0, N0), (.45, N1), (.62, N2)]), calm); t.h = t.h * (1 - calm)
        at = (.575 + .02 * (i % 3)) * L
        sky = t.ramp(v, [(.53, V1), (.62, '#ef7a4c'), (.71, '#f6cfa0'), (.79, P2), (1, P2)])
        t.paint(sky, t.soft(t.z - at + .08))
        d = surf(t, u, t.z, at, .22, .62, i, N1, P1, P2, lines=5, step=.080, relief=.012)
        t.shade(.40, smoothstep(np.abs(((u / .17 + .6 * np.sin(v * 9 + i)) % 1) - .5), .36, .5) * smoothstep(v, .66, .84), N2)
    return fn


# ---------------------------------------------------------------- body
torso = tube([(0, 1.02, 1.42), (0, .74, 1.42), (0, .32, 1.42), (0, -.12, 1.42), (0, -.52, 1.44), (0, -.74, 1.64), (0, -.88, 1.90)], [(.23, .25), (.39, .41), (.34, .35), (.43, .47), (.50, .55), (.45, .49), (.36, .36)], 28, 5)
ruff = tube([(0, -.76, 1.86), (0, -.86, 1.60), (0, -.80, 1.32), (0, -.66, 1.02)], [(.42, .28), (.56, .44), (.45, .40), (.08, .08)], 24, 5)
legs = []
for q in (1, -1):
    f = [A(*p) * [q, 1, 1] for p in F]; b = [A(*p) * [q, 1, 1] for p in B]
    legs += [tube([f[0] + A(-q * .05, 0, .12), f[0] + A(0, .04, -.14), f[1], (f[1] + f[2]) / 2 + A(0, -.02, 0), f[2], f[3] + A(0, .01, -.02)], [(.22, .27), (.205, .24), (.145, .170), (.098, .110), (.105, .115), (.092, .098)], 18, 4),
             tube([f[3] + A(0, .05, -.015), f[3] + A(0, -.10, -.02), f[3] + A(0, -.19, -.035)], [(.105, .085), (.150, .100), (.125, .066)], 16, 4),
             tube([b[0] + A(-q * .07, .02, .10), b[0] + A(0, -.05, -.16), b[1] + A(0, .02, .04), (b[1] + b[2]) / 2, b[2], (b[2] + b[3]) / 2, b[3] + A(0, .01, -.02)], [(.21, .27), (.225, .29), (.155, .180), (.108, .135), (.098, .118), (.078, .084), (.094, .092)], 18, 4),
             tube([b[3] + A(0, .05, -.015), b[3] + A(0, -.10, -.02), b[3] + A(0, -.19, -.035)], [(.102, .085), (.146, .098), (.122, .066)], 16, 4)]
body = fuse([torso, ruff, *legs], .030, 5, 10500)
body.v[:, 2] = np.maximum(body.v[:, 2], .004)
body.p0 = body.v.copy()
bn = ['hips', 'spine', 'chest', 'neck', 'head'] + [f'{a}{i}{s}' for a in 'fb' for i in (1, 2, 3, 4) for s in ('.L', '.R')]
body.paint('#ffffff').skin(bn, 5)
W = m._weights(body)                                                         # left and right legs never pull at each other; the belly belongs to the trunk
x, z = body.v[:, 0], body.v[:, 2]
for b in W:
    if b[-2:] in ('.L', '.R'):
        W[b] = W[b] * smoothstep(x * (1 if b[-1] == 'L' else -1), -.02, .10) * (1 if b[1] != '1' else smoothstep(z, 1.62, 1.30))
W['spine'] = W['spine'] + 1e-4
tot = sum(W.values()); body.w = ('map', {b: w / tot for b, w in W.items()}, 0)
m.add(body.brush(coat).use('cloth').tile('fur', plain=True))
skull = [ball((.235, .25, .205), 26, 16).move(0, -1.02, 2.12), tube([(0, -1.10, 2.105), (0, -1.32, 2.055), (0, -1.55, 2.015), (0, -1.70, 2.00)], [(.185, .15), (.115, .100), (.075, .066), (.050, .046)], 24, 5)]
for q in (1, -1):
    skull += [tube([(q * .10, -1.16, 2.03), (q * .20, -.98, 2.00), (q * .315, -.76, 1.93)], [(.09, .10), (.11, .12), (.01, .01)], 16, 5), tube([(q * .06, -1.40, 2.085), (q * .125, -1.22, 2.185), (q * .13, -1.04, 2.26)], [.028, .045, .04], 12, 5)]
head = fuse(skull, .016, 5, 5200); grow(head)
m.add(head.paint('#ffffff').brush(face).use('cloth').tile('fur', plain=True), 'head')
jaw = tube([(0, -1.02, 1.95), (0, -1.28, 1.945), (0, -1.50, 1.945), (0, -1.61, 1.955)], [(.13, .06), (.088, .048), (.055, .034), (.030, .022)], 18, 5, sharp=180)
grow(jaw)
m.add(jaw.brush(lambda t: wash(t, t.z, [(1.9, P0), (1.95, P1), (1.98, V0)])), 'jaw')
m.add(ball((.052, .042, .042), 14, 9).move(*big((0, -1.725, 2.020))).paint(INK).use('gem'), 'head')
E_ = A(.128, -1.262, 2.118)
e = eye(.062, .15, iris=.90).rot(0, 0, 0).scale(1.25, 1, .80).scale(1.3).rot(0, -20, 38).move(*big(E_))
m.add(e, 'head', mirror=True)
for g_, col in ((1.0, None),):
    k = np.linspace(0, 1, 13)
    Q = spline(np.array([big(p) for p in ((.135, -.98, 2.22), (.185, -.95, 2.38), (.235, -.93, 2.54), (.262, -.92, 2.68))]), 4)
    g = sweep(Q, A(.45, -1, .1), .165 * np.interp(k, [0, .25, .6, 1], [.80, 1, .66, .03]), .034, .42, 18).use('skin')

    def ear(t):
        v = t.z / t.z.max(); w = np.abs(t.x) / (.165 * np.interp(v, [0, .25, .6, 1], [.80, 1, .66, .03]) + 1e-3)
        front_ = t.y < .05
        wash(t, v, [(0, N1), (.6, N2), (.85, INK)], INK)
        t.paint(t.ramp(v, [(0, V0), (.5, V1), (1, V2)]), front_ * t.soft((.62 - w) * .06) * (v < .84)).paint(P1, front_ * t.soft((w - .62) * .06) * (v < .9) * .8)
    m.add(g.brush(ear), 'ear.L', mirror=True)

for i, P in enumerate(TP):
    k = np.linspace(0, 1, len(P))
    r = np.interp(k, [0, .10, .30, .52, .68, .82, .92, 1], [.10, .13, .19, .29, .285, .19, .095, 0]) * (1 - .05 * (i % 2))
    g = tube(P, [(a * 1.05, a * .80) for a in r], 20, 1, sharp=180, up=A(0, 1, .2))
    g = g.use('skin')
    z = g.p0[:, 2] / g.p0[:, 2].max()
    m.add(chain_w(m, g, TB[i], np.interp(z, [0, .06, 1], [0, 0, 4]) - .0).brush(tail_art(i)).use('cloth').tile('fur', plain=True))

for i in (1, 4, 7):                                                         # her light: a small blue fire at three of the tails
    p = TP[i][-1] + A(0, 0, .16); q_ = np.linspace(0, 1, 11)
    g = tube(p + np.stack([.05 * sin(q_ * 6), 0 * q_, -.10 + q_ * .46], 1), list(.125 * np.sin(pi * np.clip(q_ * .84 + .10, 0, 1)) ** .8 * (1 - q_) ** .6 * (q_ > 0)), 12, 1, sharp=180)
    g.col[:, :3] = ramp([(0, '#dff4ff'), (.4, '#7fc4ff'), (1, '#3f62d8')], smoothstep(g.v[:, 2], p[2] - .1, p[2] + .34))
    m.add(g.use('glow:#7fc4ff'), TB[i][-1])

# ---- the rope with its paper: it says that this one is not to be touched
a = np.linspace(0, 2 * pi, 49)
RP = np.stack([.560 * sin(a), -.84 - .565 * cos(a) + .02, 1.70 + .175 * cos(a) * -1.2 + .03 * cos(2 * a)], 1)
g = tube(RP, .092, 16, 1, cap='none', sharp=180).use('cloth')
chw = {'chest': np.full(len(g.v), .45), 'neck': np.full(len(g.v), .55)}
g.w = ('map', chw, 0)
m.add(g.brush(lambda t: rope(t, P0, P2, .15, line=V1)))


def shide(w, h):
    """A strip of paper folded into lightning, one piece with painted creases."""
    o = [(-.5, 0), (.5, 0), (.5, -.30), (1.0, -.36), (1.0, -.66), (1.5, -.72), (1.5, -1.0), (.5, -.98), (.5, -.70), (0, -.64), (0, -.34), (-.5, -.30)]
    g = extrude([(x * w, z * h) for x, z in o], .012, .003).use('cloth')
    g.v[:, 1] += .035 * np.sin(g.v[:, 2] / h * 2 * pi * 1.5)

    def fn(t):
        wash(t, t.z, [(-h, P0), (-.2 * h, P2)], V0)
        for z in (-.33, -.67):
            fold(t, t.z - z * h + (t.x / w - .3) * .02, .045, .5)
        paper(t, 1, .5)
        t.paint(V1, t.band(t.z, -.955 * h, .05 * h))
    return g.brush(fn)


SH = []
for i, b in enumerate((.42, -.42, 1.15, -1.15)):
    p = np.array([np.interp(b % (2 * pi), a, RP[:, c]) for c in range(3)]) + A(sin(b), -cos(b), -.2) * .070
    n = m.bone(f'paper{i}', p, p + A(0, 0, -.45), 'chest'); SH.append(n)
    m.add(shide(.115 * (1 if i % 2 == 0 else -1), .50).rot(-6, 0, math.degrees(b)).move(*p), n)
kn = RP[0]
m.add(ball((.105, .095, .105), 24, 14).move(*(kn + A(0, -.105, -.115))).use('metal').brush(lambda t: (gold(t, 1 + 0 * t.x, relief=0), t.paint(INK, t.band(t.z, -.018, .018)).raise_(-.006, t.band(t.z, -.018, .02)), t.paint(INK, t.soft(.018 - np.abs(t.x)) * (t.z < -.018) * (t.y < 0)))), 'chest')

# ---------------------------------------------------------------- effects: nine fires of the dusk
HIT = 38
FI = []
C0 = A(0, -1.2, 2.45)
for i in range(NT):
    n = fx_bone(m, f'fx_fire{i}', C0); FI.append(n)
    q = np.linspace(0, 1, 11)
    for r, col, mat, al in ((.15, (V1, '#ff8a4a'), 'fx', .5), (.090, ('#ffae58', '#ffe0a0'), 'glow:#ffb45a', 1)):
        g = tube(C0 + np.stack([.04 * sin(q * 6), 0 * q, -r * 1.0 + q * r * 4.6], 1), list(r * np.sin(pi * np.clip(q * .84 + .10, 0, 1)) ** .8 * (1 - q) ** .6 * (q > 0)), 10, 1, sharp=180)
        g.col[:, :3] = ramp([(0, col[1]), (1, col[0])], smoothstep(g.v[:, 2], C0[2] - .1, C0[2] + .4)); g.col[:, 3] = al
        m.add(g.use(mat), n, fx=True)
END = A(0, -6.2, 1.45)
fx_mist(m, 'fx_burst', END, 1.25, 9, 4, (V0, V1, '#ff9a4a'), .7, .6)
fx_drops(m, 'fx_drops', END, 13, 1.35, .070)
fx_mist(m, 'fx_fog', (0, .2, .15), 1.9, 9, 2, (N1, N2, N3), .55, .14)
fx_moon(m, 'fx_moon', A(0, -1.75, 1.75), A(0, -1, .25), 1.15, .72)

# ---------------------------------------------------------------- moves
m.stance({**{TB[i][0]: (3, 0, 0) for i in range(NT)}, 'hips': dict(loc=(0, 0, -.03)), 'neck': (-4, 0, 0), 'head': (6, 0, 0), 'ear.L': (0, 0, -6), 'ear.R': (0, 0, 6)})
LEG = {(n, s): A(*P[3]) * [1 if s == '.L' else -1, 1, 1] for n, P in (('f', F), ('b', B)) for s in ('.L', '.R')}
HOCK = {(n, s): A(*P[2]) * [1 if s == '.L' else -1, 1, 1] for n, P in (('f', F), ('b', B)) for s in ('.L', '.R')}


def feet(L, off=None):
    """Paws stay where they are; off = {('f', '.L'): {frame: (x, y, z, tip)}} moves one: offset in metres, tip = degrees the foot folds back."""
    tab = {}
    for k, ks in (off or {}).items():
        ks = dict(ks); ks.setdefault(0, (0, 0, 0, 0)); ks.setdefault(L, (0, 0, 0, 0))
        f = sorted(ks); tab[k] = np.stack([pchip(f, [ks[q][i] for q in f], np.arange(L + 1)) for i in range(4)], 1)

    def live(a, f):
        for (n, s), p in LEG.items():
            o = tab[n, s][f] if (n, s) in tab else np.zeros(4)
            h = HOCK[n, s] - p; r = quat((o[3], 0, 0))
            tgt = Vector(p + o[:3]) + r @ Vector(h)
            a.reach(n + '1' + s, n + '2' + s, n + '3' + s, tgt, (0, 1, 0) if n == 'f' else (0, -1, 0), r)
            a.turn(n + '4' + s, quat((o[3] * 1.3, 0, 0)))
    return live


def fan(open_=1.0, fwd=0.0, curl=0.0, lift=0.0, twist=0.0):
    """All tails at once: open_ spreads them (1 as built), fwd leans them over the back, curl rolls the tips forward."""
    P = {}
    for i, th in enumerate(TH):
        s = (open_ - 1) * math.degrees(th)
        P[TB[i][0]] = dict(rot=(fwd * .25, s * .7, twist * .3)); P[TB[i][1]] = dict(rot=(fwd * .45 + curl * .1, s * .3, twist * .3))
        P[TB[i][2]] = dict(rot=(fwd * .30 + curl * .4, 0, 0)); P[TB[i][3]] = dict(rot=(curl * .5, 0, 0))
    return P


SOFT = [dict(bones=TB[i], w=.30, gain=.8, amp=3.2, phase=i * .75, most=34, axis=(1, .6 * np.sign(TH[i]), 0)) for i in range(NT)] + [dict(bones=[n], w=.5, gain=.9, amp=4, phase=i, most=40) for i, n in enumerate(SH)]
blink = lambda f: {}
m.move('idle', 96, {0: {}, 48: {'hips': dict(loc=(0, 0, -.015)), 'chest': (-1.5, 0, 0), 'neck': (-2, 0, 3), 'head': (2, 0, 4), 'ear.L': (0, 4, 0), **fan(1.05, -3)}, 70: {'ear.R': (0, 0, 18)}, 74: {'ear.R': (0, 0, 0)}, 96: {}}, feet(96), SOFT, loop=True, step=3)
K = merge({0: {}, 14: {'hips': dict(loc=(0, .22, -.20), rot=(-5, 0, 0)), 'chest': (10, 0, 0), 'neck': (14, 0, 0), 'head': (-10, 0, 0), 'ear.L': (25, 0, 0), 'ear.R': (25, 0, 0), **fan(.62, -14)},
     22: {'hips': dict(loc=(0, .16, -.02), rot=(-8, 0, 0)), 'chest': (-14, 0, 0), 'neck': (-16, 0, 0), 'head': (6, 0, 0), **fan(1.16, -8, -14)},
     24: {**fan(1.18, -14, -18)},
     27: {'hips': dict(loc=(0, .17, -.04), rot=(-10, 0, 0)), 'chest': (-16, 0, 0), 'neck': (-19, 0, 0), 'head': (4, 0, 0), **fan(1.06, 30, -6)},
     32: {'hips': dict(loc=(0, -.10, -.06), rot=(-2, 0, 0)), 'chest': (-2, 0, 0), 'neck': (2, 0, 0), 'head': (-10, 0, 0), 'jaw': (14, 0, 0), **fan(.86, 84, 52)},                       # the tails start first, their tips are there when the fires are
     35: {'hips': dict(loc=(0, -.26, -.12), rot=(5, 0, 0)), 'chest': (10, 0, 0), 'neck': (18, 0, 0), 'head': (-14, 0, 0), 'jaw': (26, 0, 0), 'ear.L': (28, 0, 0), 'ear.R': (28, 0, 0), **fan(.80, 82, 66)},
     40: {'hips': dict(loc=(0, -.28, -.13), rot=(6, 0, 0)), 'chest': (11, 0, 0), 'neck': (17, 0, 0), 'head': (-14, 0, 0), 'jaw': (24, 0, 0), **fan(.82, 62, 34)},
     47: {'hips': dict(loc=(0, -.20, -.10), rot=(3, 0, 0)), 'chest': (7, 0, 0), 'neck': (11, 0, 0), 'head': (-9, 0, 0), 'jaw': (10, 0, 0), 'ear.L': (18, 0, 0), 'ear.R': (18, 0, 0), **fan(.92, 28, 8)}, 57: {'jaw': (0, 0, 0), **fan(1.06, -6, -4)}, 72: {}})
for i, n in enumerate(FI):
    b = math.radians(-120 + 240 * i / (NT - 1)); home = A(1.55 * sin(b), 1.45, 1.55 * cos(b) + .20)
    st = 14 + i; go = 31 + (i % 3)
    show(K, n, (st, .2, tuple(home * [1, 1, 1] - UP * .5)), (st + 5, 1.0, tuple(home)), (go, 1.25, tuple(home * [.9, 1, .95]), (0, 0, 0)), (go + 2, 1.75, tuple(home * [.8, 1, .85] + A(0, -1.3, .10)), (-68, 0, 0)), (HIT + i % 3 - 1, 1.80, (.50 * sin(b), -4.75, +.45 * cos(b) - .90), (-84, 0, 0)), (HIT + 1 + i % 3, .02, (.3 * sin(b), -5.1, -1.0), (-86, 0, 0)))
show(K, 'fx_burst', (HIT - 1, .2), (HIT + 5, 1.0, (0, 0, 0), (0, 0, 25)), (HIT + 13, 1.15, (0, 0, .1), (0, 0, 50)), (HIT + 19, 0, (0, 0, .3), (0, 0, 80)))
show(K, 'fx_drops', (HIT, .2), (HIT + 7, 1.0), (HIT + 14, 1.12, (0, 0, -.3)), (HIT + 17, 0, (0, 0, -.5)))
m.move('attack', 72, K, feet(72, {('f', '.L'): {14: (0, .10, .16, 40), 22: (0, .06, .34, 60), 29: (0, 0, .36, 60), 35: (0, -.24, 0, 0), 48: (0, -.24, 0, 0), 56: (0, -.10, .12, 20), 64: (0, 0, 0, 0)}}), SOFT, step=1, hit=HIT)
WRAP = {'hips': dict(loc=(0, .16, -.34), rot=(3, 0, 0)), 'chest': (4, 0, 0), 'neck': (26, 0, 0), 'head': (-14, 0, 0), 'ear.L': (30, 0, 0), 'ear.R': (30, 0, 0), **fan(1.0, 88, 46)}
W2 = {**WRAP, 'hips': dict(loc=(0, .27, -.40), rot=(5, 0, 0)), **fan(1.04, 80, 52)}
K = merge({0: {}, 6: {'hips': dict(loc=(0, 0, .03)), **fan(1.12, -10)}, 14: WRAP, 26: WRAP, 30: W2, 38: WRAP, 46: WRAP, 68: {}})
show(K, 'fx_moon', (9, .3, (0, .4, 0)), (16, 1.0, (0, 0, 0)), (28, .97), (32, 1.07), (38, 1.0), (46, 1.0), (54, 0, (0, .2, 0)))
show(K, 'fx_fog', (6, .3), (16, 1.0, (0, 0, 0), (0, 0, 30)), (46, 1.06, (0, 0, 0), (0, 0, 90)), (58, 0, (0, 0, 0), (0, 0, 120)))
m.move('defend', 68, K, feet(68), SOFT, guard=(14, 47))
LOW = {'hips': dict(loc=(0, .10, -.78), rot=(0, 0, 0)), 'chest': (6, 0, 0), 'neck': (48, 0, 0), 'head': (18, 0, 0), 'ear.L': (34, 0, 0), 'ear.R': (34, 0, 0), **fan(.40, 96, 60)}
K = merge({0: LOW, 16: LOW, 26: {'hips': dict(loc=(0, .10, -.40)), 'neck': (20, 0, 0), 'head': (6, 0, 0), **fan(.7, 60, 30)}, 36: {'hips': dict(loc=(0, .04, .02), rot=(-4, 0, 0)), 'chest': (-8, 0, 0), 'neck': (-18, 0, 0), 'head': (-4, 0, 0), 'jaw': (14, 0, 0), **fan(1.16, -14)},
     48: {'chest': (-5, 0, 0), 'neck': (-12, 0, 0), 'jaw': (0, 0, 0), **fan(1.10, -8)}, 68: {}})
for i, n in enumerate(FI):
    b = math.radians(-120 + 240 * i / (NT - 1)); home = A(1.75 * sin(b), 1.5, 1.7 * cos(b) + .35)
    show(K, n, (24 + i, .2, tuple(home - UP * .6)), (31 + i, 1.0, tuple(home)), (46 + i % 4, .9, tuple(home + UP * .1)), (54 + i % 4, 0, tuple(home + UP * .5)))
show(K, 'fx_fog', (2, .4), (16, 1.0, (0, 0, 0), (0, 0, 40)), (34, 1.15, (0, 0, 0), (0, 0, 90)), (50, 0, (0, 0, .1), (0, 0, 150)))
m.move('summon', 68, K, feet(68), SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=5, zoom=1.22), ao_tint='#2a2850', soft=1)
