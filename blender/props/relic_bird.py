"""relic_bird, Above the Storm: the small ones fly over whatever stands in their way. A swallow shoots up out of a thundercloud; in the hole it has torn stands the sunlight, the one light.
idle: it hangs over the cloud, beats its wings slowly and leans; work: it gathers itself, one great beat, forward over everything and back; rise: the cloud wells up out of the card, the bird breaks through it and opens its wings.
    /opt/blender-venv/bin/python blender/props/relic_bird.py [try]"""
from deep import *
from bird import DEEP, INK, NAVY, SKY, WHITE, S, pchip, weigh

GOLD, SUN, RUSSET = '#ffc85a', '#fff3cc', '#c8482c'
p = Prop('relic_bird', 'Above the Storm', deck='Bird')
B = A(0, 0, .80)                                             # the bird is built level here, facing the owner; the clips turn it
p.bone('root', (0, 0, 0), (0, 0, .1))
p.bone('cloud', (0, 0, 0), (0, 0, .3), 'root'); p.bone('light', (0, 0, .02), (0, 0, .3), 'root')
p.bone('body', B, B + A(0, -.2, 0), 'root'); p.bone('head', B + A(0, -.20, .02), B + A(0, -.34, .04), 'body'); p.bone('tail', B + A(0, .20, 0), B + A(0, .5, 0), 'body')
p.bone('wing.L', B + A(.05, -.05, .03), B + A(.33, -.13, .03), 'body'); p.bone('hand.L', B + A(.33, -.13, .03), B + A(.80, .14, .03), 'wing.L'); p.mirror_bones()

# ---------------------------------------------------------------- the swallow
trunk = tube([(0, .30, 0), (0, .20, .0), (0, .04, -.005), (0, -.12, .0), (0, -.22, .02)], [(.03, .018), (.066, .052), (.098, .085), (.092, .082), (.070, .066)], 14, 2, sharp=180).move(*B)


def feathers(t):
    """Steel blue above, white below, the border runs from feather to feather."""
    z, y = t.wz - B[2], t.wy
    under = t.soft(-z - .012 + .010 * np.cos(y * 95), .006)
    t.paint(t.ramp(y, [(-.24, '#123a78'), (.0, '#2a7cc4'), (.28, '#174f92')])).light(.35, S(t.n[:, 2], .5, 1), '#9fdcff').paint(WHITE, under).shade(.30, S(-t.n[:, 2], .4, 1) * under, SKY)
    t.paint(NAVY, under * t.band(y, -.135, .035))


p.add(trunk.use('hair').surface('smooth').paint('#2a7cc4').brush(feathers), 'body')
skull = tube([(0, -.17, .012), (0, -.24, .030), (0, -.315, .030), (0, -.355, .022)], [(.062, .058), (.080, .074), (.058, .052), (.020, .018)], 14, 2, sharp=180).move(*B)


def face(t):
    z, y, x = t.wz - B[2], t.wy, np.abs(t.wx)
    t.paint('#123a78').light(.4, S(t.n[:, 2], .5, 1), '#9fdcff')
    t.paint(RUSSET, np.maximum(t.soft(-z + .008, .005), t.soft(-y - .318, .006) * t.soft(z - .036, .005)))
    t.paint(INK, t.soft(.024 - np.hypot(y + .278, (z - .038) * 1.15), .003) * (x > .03)).paint('#ffffff', t.soft(.007 - np.hypot(y + .285, z - .046), .002) * (x > .03))


p.add(skull.use('hair').surface('smooth').paint('#123a78').brush(face), 'head')
p.add(tube([(0, -.335, .024), (0, -.385, .018), (0, -.425, .004)], [(.026, .016), (.014, .010), (.002, .002)], 8, 1, sharp=180).move(*B).use('bone').surface('smooth').paint('#1a2634'), 'head')

NQ, RW = 9, 6                                                # nine quills to a wing, two columns each
lead = pchip([0, 2.6, 5.4, 9], [-.075, -.150, -.080, .165]); span = pchip([0, 3, 9], [.045, .335, .815])
back = pchip([0, 2, 4, 6.5, 8, 9], [.215, .225, .205, .205, .188, .170])


def wing():
    V, O, F = [], [], []
    for side in (1, -1):
        for i in range(2 * NQ + 1):
            q = i / 2; x, l = float(span(q)), float(lead(q)); b = float(back(q)) - (.032 if i % 2 == 0 and 0 < i < 2 * NQ - 2 else 0)
            for j in range(RW):
                v = j / (RW - 1); y = l + (b - l) * v
                z = .034 + .035 * math.sin(math.pi * min(1, q / 7)) - .05 * v * v + side * .011 * (1 - v) ** .7 * (1 - .6 * q / NQ)
                V.append((x, y, z)); O.append((q, v, side))
    n = (2 * NQ + 1) * RW
    for s_ in (0, 1):
        for i in range(2 * NQ):
            for j in range(RW - 1):
                a = s_ * n + i * RW + j; f = (a, a + RW, a + RW + 1, a + 1); F.append(f if s_ == 0 else f[::-1])
    for i in range(2 * NQ): a = i * RW; F.append((a + RW, a, a + n, a + RW + n))                                                       # the front edge is closed
    g = Geo(np.array(V) + B, F, sharp=180); g.p0 = np.array(O)
    if g.normals()[RW * 6 + 2][2] < 0: g.f = [f[::-1] for f in g.f]
    return g


def quills(t):
    q, v, up = t.x, t.y, t.z > 0; T = up * 1.; f = q % 1; wide = .085
    t.paint(t.ramp(v, [(0, '#1c5fa8'), (.45, '#4aa9e8'), (.75, '#2a80cc'), (1, '#0f3468')])).paint(t.ramp(v, [(0, '#ffffff'), (.5, '#dcebf6'), (1, '#6f9fc8')]), 1 - T)
    t.light(.14, S(f, .5, .62) * S(-f, -.95, -.7) * S(v, .3, .5), '#c8ecff').shade(.7, t.soft(.010 - np.minimum(f, 1 - f) * wide, .004) * S(v, .30, .42), INK)
    row = .52 + .05 * np.cos((q * 2 % 1 - .5) * 5)                                                                                        # the coverts, and on them the sign of the family
    k = t.soft((row - v) * .3, .003); t.shade(.45, S(-(v - row), -.10, 0) * (1 - k), INK).paint(t.ramp(v, [(.1, '#123f80'), (.5, '#2f8ad2')]), k * T)
    band = k * T * t.soft((v - .20) * .3, .003) * t.soft((1.55 - np.abs(q - 4.4)) * wide, .004); t.paint(WHITE, band)
    for c in (3.45, 4.4, 5.35): t.paint(DEEP, band * t.soft((.20 - np.abs(q - c)) * wide, .003))
    t.light(.5, S(-v, -.10, 0) * T, '#dff4ff')


w = wing(); weigh(w, w.p0[:, 0], ['wing.L', 'hand.L'], [(2.2, 4.2)])
w.use('hair').surface('smooth').paint('#3f9fe0').brush(quills); w.fx = False; p.parts.append(w); h = w.mirrored(); h.fx = False; p.parts.append(h)


def fork():
    """The two long streamers and the short feathers between them: one sheet."""
    X = [-.175, -.145, -.085, -.055, -.025, 0, .025, .055, .085, .145, .175]; Y = [.62, .575, .42, .40, .385, .385, .385, .40, .42, .575, .62]; V, O, F, m = [], [], [], 6
    for side in (1, -1):
        for i, (x, y) in enumerate(zip(X, Y)):
            for j in range(m):
                v = j / (m - 1); V.append((x * (.22 + .78 * v ** .9), .20 + (y - .20) * v, side * .008 * (1 - v) - .015 * v * v + .02 * abs(x) / .17 * v)); O.append((i, v, side))
    n = len(X) * m
    for s_ in (0, 1):
        for i in range(len(X) - 1):
            for j in range(m - 1): a = s_ * n + i * m + j; f = (a, a + m, a + m + 1, a + 1); F.append(f if s_ == 0 else f[::-1])
    g = Geo(np.array(V) + B, F, sharp=180); g.p0 = np.array(O)
    if g.normals()[m * 4 + 2][2] < 0: g.f = [f[::-1] for f in g.f]
    return g


p.add(fork().use('hair').surface('smooth').paint('#1f6fb8').brush(lambda t: (t.paint(t.ramp(t.y, [(0, '#2a7cc4'), (.6, '#1a559a'), (1, '#0f3468')])), t.paint(WHITE, t.band(t.y, .62, .10) * (np.abs(t.x - 5) < 3.4)),
                                                                              t.shade(.6, t.soft(.10 - np.abs((t.x + .5) % 1 - .5), .05) * S(t.y, .3, .5) * (np.abs(t.x - 5) < 3.6), INK))), 'tail')

# ---------------------------------------------------------------- the thundercloud: round heaps, a hole torn into its top
r_ = np.random.RandomState(4)
LUMPS = [(.43 * math.cos(a), .38 * math.sin(a), .10 + .05 * (i % 2), .25 + .035 * (i % 3)) for i, a in enumerate(2 * math.pi * (np.arange(8) + .3) / 8)] + [(.315 * math.cos(a), .285 * math.sin(a), .30 + .05 * (i % 2), .165 + .02 * (i % 3 == 0)) for i, a in enumerate(2 * math.pi * np.arange(6) / 6 + .2)]
LUMPS += [(x + r * .80 * math.cos(b) * k, y + r * .80 * math.sin(b) * k, z + r * .52, r * .50) for i, (x, y, z, r) in enumerate(LUMPS[:8]) for b, k in ((math.atan2(y, x) + (.75 if i % 2 else -.6), 1.),)]
NA, NE, O0 = 72, 18, A(0, 0, .10)


def reach(d):
    out = .20
    for x, y, z, r in LUMPS:
        c = A(x, y, z) - O0; b = d @ c; e = b * b - c @ c + r * r
        if e > 0: out = max(out, b + math.sqrt(e))
    return out


V = []
for i in range(NA):
    a = 2 * math.pi * i / NA
    for j in range(NE):
        e = math.radians(-14 + 74 * j / (NE - 1)); d = A(math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)); V.append(O0 + d * reach(d))
    V.append((.19 * math.cos(a), .19 * math.sin(a), .22))                    # and down into the hole
m_ = NE + 1
g = Geo(np.array(V), [(i * m_ + j, (i + 1) % NA * m_ + j, (i + 1) % NA * m_ + j + 1, i * m_ + j + 1) for i in range(NA) for j in range(m_ - 1)], sharp=180)
if g.normals()[4] @ (g.v[4] - O0) < 0: g.f = [f[::-1] for f in g.f]


def storm(t):
    r = np.hypot(t.wx, t.wy); n = t.n
    lit = np.clip(.66 * n[:, 2] + .50 * (t.wz / .5) - .10, 0, 1)
    t.paint(t.ramp(lit, [(0, '#080f22'), (.30, '#12213f'), (.50, '#26416c'), (.75, '#446694'), (1, '#93b3d4')])).shade(.7, t.hollow, '#050a1a')
    t.light(.9, S(-r, -.36, -.20) * S(t.wz, .20, .34), GOLD)                  # the sun from below catches the torn edge


p.add(g.use('skin').surface('smooth').paint('#4c78ac').brush(storm), 'cloud')
p.add(lathe([(.235, .235), (.15, .262), (.08, .275), (0, .28)], 24, 1, sharp=180).paint(GOLD).use('glow:' + GOLD).brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(0, '#fffdf2'), (.09, SUN), (.17, GOLD), (.22, '#e08a2c')]))), 'light')


# ---------------------------------------------------------------- moves
def fly(at=(0, 0, 0), pitch=0., yaw=0., roll=0., flap=0., fold=0., sweep=0., head=0., tail=0., size=1., cloud=1., wide=1., light=1., turn=0.):
    """flap: degrees the wings are lifted; fold: 0 open .. 1 swept back along the body."""
    d = {'body': dict(rot=(-20 + pitch, -9 + roll, 146 + yaw), loc=(.10 + at[0], .06 + at[1], -.07 + at[2]), scale=max(size, 1e-3) * 1.08), 'head': dict(rot=(14 + head, 0, 0)), 'tail': dict(rot=(-6 + tail, 0, 0)),
         'cloud': dict(scale=(wide * .94, max(cloud, 1e-3), wide * .94), rot=(0, 0, turn)), 'light': dict(scale=max(light, 1e-3))}
    for n, q in (('L', 1), ('R', -1)): d['wing.' + n] = dict(rot=(0, -q * (11 + flap) * (1 - .6 * fold), q * (sweep + 52 * fold))); d['hand.' + n] = dict(rot=(0, -q * flap * .45 * (1 - fold), q * (sweep * .6 + 58 * fold)))
    return d


K = {}
for f in range(0, 121, 4):
    q = 2 * math.pi * f / 120; b = 2 * q                      # two slow beats while it leans once to each side
    K[f] = fly(at=(0, 0, -.022 * math.cos(b) + .012 * math.sin(q)), flap=13 * math.sin(b), sweep=4 * math.sin(b + 1), roll=6 * math.sin(q), yaw=4 * math.sin(q + .6), pitch=2.5 * math.sin(b + 2), tail=5 * math.sin(b - 1), head=-3 * math.sin(b + 2),
               cloud=1 + .035 * math.sin(q + 1), turn=5 * math.sin(q), light=1 + .05 * math.sin(q))
p.clip('idle', 120, K, loop=True)
start = K[0]


def meet(k, w):
    """Blend into the first frame of the idle, so that the clips join."""
    out = {}
    for b in start:
        out[b] = {}
        for n in start[b]:
            a, c = k[b][n], start[b][n]
            out[b][n] = a * (1 - w) + c * w if np.isscalar(a) else tuple(A(*a) * (1 - w) + A(*c) * w)
    return out


p.clip('rise', 18, {f: meet(fly(at=(key(f, (0, -.10), (6, -.10), (13, .03), (18, 0)), key(f, (0, -.10), (6, -.10), (13, .03), (18, 0)), key(f, (0, -.80), (5, -.72), (12, .07), (18, 0))), pitch=key(f, (0, -50), (7, -50), (14, 6), (18, 0)), fold=key(f, (0, 1), (8, 1), (13, 0), (18, 0)), flap=key(f, (0, 0), (9, 30), (15, -10), (18, 0)),
                                size=key(f, (0, .02), (4, .35), (11, 1), (18, 1)), cloud=key(f, (0, .01), (6, 1.22), (11, .92), (18, 1)), wide=key(f, (0, .2), (6, 1.04), (11, 1), (18, 1)), light=key(f, (0, .02), (6, .4), (10, 1.12), (18, 1)), turn=key(f, (0, -40), (12, 2), (18, 0))), key(f, (0, 0), (13, 0), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: meet(fly(at=(key(f, (0, 0), (5, -.08), (10, .13), (14, .12), (24, 0)), key(f, (0, 0), (5, -.12), (10, .24), (14, .22), (24, 0)), key(f, (0, 0), (5, -.10), (10, .06), (14, .08), (24, 0))), pitch=key(f, (0, 0), (5, -16), (10, 16), (14, 8), (24, 0)), flap=key(f, (0, 0), (5, 22), (10, -34), (13, -30), (18, 14), (24, 0)), sweep=key(f, (0, 0), (5, -8), (10, 16), (24, 0)),
                                roll=key(f, (0, 0), (10, 10), (24, 0)), cloud=key(f, (0, 1), (5, 1.05), (10, .84), (16, 1.06), (24, 1)), wide=key(f, (0, 1), (10, 1.05), (17, .99), (24, 1)), light=key(f, (0, 1), (10, 1.15), (24, 1))),
                            max(key(f, (0, 1), (3, 0), (24, 0)), key(f, (0, 0), (18, 0), (24, 1)))) for f in range(25)}, hit=10)

if __name__ == '__main__':
    p.done(512, [('rise', .30), ('idle', 0.), ('work', .17), ('work', .34)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.72)
