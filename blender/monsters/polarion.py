"""Polarion, Dragon of Two Poles: no body, only one great core of light, and round it, held by three rings, everything a dragon needs: breast plates, a neck and a tail
of beads, a head, two wings of five blades each, two claws. In the attack all of it is thrown outwards, the core stands bare for a moment, then it snaps shut and sends one lance."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

C = A(0, .10, 1.72)
lines(1.7)
m = Magnet('polarion', 'Polarion, Dragon of Two Poles', centre=tuple(C), level=8, atk=3000, defense=2600, attribute='LIGHT', range='ranged',
           lore='The dock keeps a chart of the sky with a hole in the middle, where every compass on the station points. Once a year the hole looks back.')

# the core and its rings
m.bone('fx_core', C, C + A(0, 0, .3), 'rig'); m.links['fx_core'] = None
g = egg(.40, C, 32, 18)
k = np.clip(-g.p0[:, 1] / .40 * .5 + .5, 0, 1)
g.col[:, :3] = mix('#9aeeff', '#ffffff', smoothstep(k, .1, .75))
m.add(g.use(LIGHT), 'fx_core')
for q, al in ((.49, .34), (.58, .16)):                                    # two veils: the light stands out into the open body
    h = egg(q, C, 26, 14); h.paint('#8fe9fc'); h.col[:, 3] = al
    m.add(h.use('fx'), 'fx_core')
for i, (R, r, d) in enumerate(((.60, .020, (.25, .35, 1)), (.68, .016, (1, .25, .30)), (.76, .013, (-.35, 1, .35)))):
    b = f'fx_orbit{i}'
    m.bone(b, C, C + unit(d) * .3, 'rig'); m.links[b] = None
    m.add(ring(R, r, 52, 6, sharp=180).use(LIGHT).paint('#8cecff').aim(C, d), b)
    m.add(egg(r * 3.1, C + unit(np.cross(d, (0, 0, 1))) * R, 12, 7).use(LIGHT).paint('#e6fcff'), b)


def shellplate(a0, a1, e0, e1, R, th=.09, sq=1., N=20, K=12):
    """A piece of a hollow ball round the core: azimuth a0..a1 (0 = front, 90 = its left), elevation e0..e1, corners rounded. Painter: t.x along, t.y up (metres from its middle), t.z 1 outside."""
    am, em, aw, ew = (a0 + a1) / 2, (e0 + e1) / 2, (a1 - a0) / 2, (e1 - e0) / 2
    outer, inner, po, pi_ = [], [], [], []
    for i in range(N + 1):
        for j in range(K + 1):
            u, v = 2 * i / N - 1, 2 * j / K - 1
            x, y = u * np.sqrt(1 - .42 * v * v), v * np.sqrt(1 - .42 * u * u)    # a square drawn onto a soft cushion
            a, e = np.radians(am + x * aw * 1.2), np.radians(em + y * ew * 1.2)
            d = A(np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))
            f = max(0, 1 - max(abs(u), abs(v)) ** 5)
            outer.append(C + d * (R + th * f ** .5)); inner.append(C + d * R)
            q = A(np.radians(x * aw) * R * np.cos(np.radians(em)), np.radians(y * ew) * R, 1)
            po.append(q); pi_.append(q * A(1, 1, -1))
    n, W, f = len(outer), K + 1, []
    for i in range(N):
        for j in range(K):
            p, q = i * W + j, (i + 1) * W + j
            f += [(p, q, q + 1, p + 1), (n + p, n + p + 1, n + q + 1, n + q)]
        f += [(i * W, n + i * W, n + (i + 1) * W, (i + 1) * W), (i * W + K, (i + 1) * W + K, n + (i + 1) * W + K, n + i * W + K)]
    for j in range(K):
        f += [(j, j + 1, n + j + 1, n + j), (N * W + j, n + N * W + j, n + N * W + j + 1, N * W + j + 1)]
    g = Geo(np.array(outer + inner), f, sharp=180)
    c = g.f[0]
    if np.cross(g.v[c[1]] - g.v[c[0]], g.v[c[2]] - g.v[c[0]]) @ (g.v[c[0]] - C) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(po + pi_)
    return g.use('bone').surface('smooth').paint(WHITE[3][1])


def inside(t):
    m_ = t.soft(-t.z - .0)                                                 # the side that faces the core: black, lit from it
    t.paint(INK, m_ * .9).paint(CYAN_LO, m_ * .6)


def breast(t):
    inside(t)
    o = t.soft(t.z)
    warn(t, t.x, t.y + .02, .19, o * t.soft(-t.wx * 9 - 9 + 9 * 2))
    t.paint(INK, t.soft(np.abs(t.y) - .235) * o); t.paint(CYAN, t.soft(.012 - np.abs(np.abs(t.y) - .225)) * o)


def back(t):
    inside(t)
    mark(t, -t.x, t.y - .02, .62, t.soft(t.z))


PL = dict(breast=((-39, 39, -26, 20), .92, ceramic(crackle=lambda t: smoothstep(t.y, .05, .25) * (t.z > 0), size=.24, extra=breast)),
          back=((136, 224, -8, 44), .94, glass(extra=back)),
          keel=((-40, 40, -84, -40), .88, glass(extra=inside)))
for n, ((a0, a1, e0, e1), R, art) in PL.items():
    g = shellplate(a0, a1, e0, e1, R)
    m.part(n, tuple(C + (g.v.mean(0) - C) * .8), tuple(g.v.mean(0)), 'rig', 1.1)
    m.put(g, n, art=art)
for q in (1, -1):
    s = '.L' if q > 0 else '.R'
    g = shellplate(*((60, 118, -30, 12) if q > 0 else (-118, -60, -30, 12)), .92)
    mid = g.v.mean(0)
    m.bone('flank' + s, C + (mid - C) * .8, mid, 'rig'); m.par['flank' + s], m.weight['flank' + s] = 'rig', 1.1
    m.put(g, 'flank' + s, art=ceramic(crackle=lambda t: smoothstep(-t.y, .02, .3) * (t.z > 0), size=.24, extra=lambda t: (inside(t), t.paint(INK, t.soft(t.y - .17) * t.soft(t.z)), t.paint(CYAN, t.soft(.012 - np.abs(t.y - .16)) * t.soft(t.z)))))


# neck and tail: beads, black and white in turn, a ring in every gap
def beads(name, P, art, parent, w):
    prev = None
    for i, (x, y, z, r, l) in enumerate(P):
        p = A(x, y, z)
        nx = A(*P[i + 1][:3]) if i + 1 < len(P) else p + (p - A(*P[i - 1][:3]))
        d = unit(nx - (prev if prev is not None else p - (nx - p)))
        j = p - d * l * .75 if prev is None else (prev + p) / 2
        b = f'{name}{i}'
        m.part(b, tuple(j), tuple(p), parent, w)
        g = bead(r, l * .54, p, d, 26, 16, 2.4)
        m.put(g, b, art=art(i, g, r))
        if prev is not None:
            m.link(b, tuple(j), d, r * .92, parent, b, gap=.05, veil=.30, r=.016)
        parent, prev = b, p
    return parent


top_line = lambda i, g, r: glass(g.L, (0, 1), r * .8, extra=lambda t: t.paint(CYAN, t.soft(.010 - np.abs(t.wx)) * smoothstep(t.n[:, 2], .5, .8))) if i % 2 == 0 else \
    ceramic(g.L, (), r * .8, extra=lambda t: (t.paint(INK, t.soft(.05 - np.abs(t.wx)) * smoothstep(t.n[:, 2], .3, .5)), t.paint(CYAN, t.soft(.010 - np.abs(t.wx)) * smoothstep(t.n[:, 2], .5, .8))))
NK = [(0, -.92, 2.20, .265, .30), (0, -1.18, 2.52, .235, .27), (0, -1.36, 2.88, .205, .25)]
beads('neck', NK, top_line, 'rig', .55)
TLP = [(0, 1.08, 1.42, .250, .32), (.02, 1.44, 1.16, .205, .29), (.10, 1.78, .96, .165, .26), (.26, 2.08, .84, .130, .23), (.48, 2.30, .84, .100, .20)]
last = beads('tail', TLP, top_line, 'rig', .45)
m.part('sting', (.62, 2.42, .90), (.78, 2.56, 1.0), last, .5)
g = wing([(.66, 2.45, .92), (.86, 2.58, 1.04), (1.06, 2.62, 1.26)], [(.13, .13), (.11, .11), (.02, .02)], [.075, .06, .03], along=(.5, -.6, .6), tip=.15, root=.2, N=16, K=9)
m.put(g, 'sting', art=ceramic(extra=lambda t: (t.paint(INK, t.soft(.05 - t.x) + t.soft(t.x - .40)), t.paint(CYAN, t.soft(.011 - np.abs(t.x - .39))))))

# the head: one long skull of black glass, a white jaw, a white crest of two blades that sweep back
m.part('head', (0, -1.48, 3.14), (0, -1.78, 3.30), 'neck2', .7)
g = pebble([(0, -1.44, 3.36), (0, -1.68, 3.38), (0, -1.98, 3.26), (0, -2.32, 3.12)], [(.20, .175), (.285, .225), (.190, .150), (.108, .088)], 2.8, 32, 7)
m.put(g, 'head', art=glass(g.L, (0,), .16, extra=lambda t: (circuit(t, t.wx, -(t.wy + 1.58), .075, .017, smoothstep(t.n[:, 2], .3, .6)))))
m.eyes((.198, -1.90, 3.365), (.75, -1, .25), .115, 22)
m.part('jaw', (0, -1.55, 3.14), (0, -1.90, 3.04), 'head', .5)
g = pebble([(0, -1.60, 3.12), (0, -1.90, 3.02), (0, -2.22, 2.94)], [(.180, .070), (.150, .064), (.080, .048)], 2.8, 24, 6)
m.put(g, 'jaw', art=ceramic(extra=lambda t: t.paint(INK, t.soft(-t.wy - 2.10))))
m.link('neckhead', (0, -1.46, 3.12), (0, -.55, .85), .165, 'neck2', 'head', gap=.07, r=.016)
m.part('horn', (.14, -1.52, 3.55), (.24, -1.25, 3.72), 'head', .5, mirror=True)
g = wing([(.17, -1.62, 3.61), (.24, -1.36, 3.74), (.29, -.98, 3.80), (.32, -.62, 3.80)], [(.075, .075), (.085, .085), (.06, .06), (.012, .012)], [.07, .075, .055, .02], along=(1, .2, -.3), tip=.1, root=.12, N=24, K=10)
m.put(g, 'horn.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(t.x - .62)), t.paint(CYAN, t.soft(.012 - np.abs(t.x - .605))))))

# the wings: five blades each, opened like a hand; every one hangs alone in the field
m.bone('fan.L', (.62, .30, 2.35), (1.1, .4, 2.7), 'rig'); m.bone('fan.R', (-.62, .30, 2.35), (-1.1, .4, 2.7), 'rig')
FAN = [((.98, -.02, 2.50), (1.62, -.30, 2.98), (2.30, -.42, 3.20), .27), ((1.02, .16, 2.44), (1.72, .16, 2.84), (2.44, .24, 2.98), .26), ((1.00, .36, 2.36), (1.66, .60, 2.62), (2.32, .86, 2.70), .24),
       ((.94, .56, 2.27), (1.52, 1.06, 2.40), (2.10, 1.58, 2.42), .225), ((.86, .72, 2.17), (1.24, 1.32, 2.20), (1.58, 1.98, 2.18), .20)]
for i, (a, b, c, w) in enumerate(FAN):
    a, b, c = A(*a), A(*b), A(*c)
    V = np.array(Euler((0, -np.radians(27 - 3 * i), 0)).to_matrix()) * 1.30    # raised in a V and a third larger than drawn above
    b, c, w = a + V @ (b - a), a + V @ (c - a), w * 1.30
    n = f'blade{i}'
    m.part(n, tuple(a), tuple(b), 'fan.L', .8 + .1 * i, mirror=True)
    side = unit(np.cross(unit(c - a), (0, 0, 1))) * -1
    L = np.linalg.norm(b - a) + np.linalg.norm(c - b)
    g = wing([a, b, c], [(w * .50, w * .50), (w * .86, w * .86), (w * .14, w * .14)], [.08, .09, .035], along=side if side[1] > 0 else -side, tip=.12, root=.10, N=26, K=10)

    def black(t, L=L):
        coat_ = t.soft(L * .20 - t.x)                                       # the white cuff at the root, the gate of light, then quiet glass
        t.paint(t.ramp(t.n[:, 2], WHITE), coat_)
        t.paint(CYAN, t.soft(.014 - np.abs(t.x - L * .215)))
        trace(t, t.y, t.x, [(0, L * .27), (0, L * .72)], .018)
        t.paint(CYAN, t.soft(t.x - L * .965))

    def white(t, L=L):
        t.paint(INK, t.soft(L * .20 - t.x)); t.paint(CYAN, t.soft(.014 - np.abs(t.x - L * .215)))
        t.paint(INK, t.soft(t.x - L * .80)); t.paint(CYAN, t.soft(.012 - np.abs(t.x - L * .785)))
        warn(t, t.y, t.x - L * .36, .13, on=(t.z > 0) * 1.) if L > 1.4 else None
    m.put(g, n + '.L', True, glass(extra=black) if i % 2 == 0 else ceramic(extra=white))
    m.link(n, tuple(a - unit(b - a) * .10), b - a, w * .40, 'fan.L', n + '.L', gap=.06, r=.015, mirror=True, veil=.0)

# two claws under the breast: a white palm, three black talons grown together into one form each
m.part('claw', (.50, -.62, 1.02), (.56, -.86, .80), 'rig', 1., mirror=True)
m.put(egg((.155, .17, .115), (.55, -.80, .88), 26, 14, 2.4), 'claw.L', True, ceramic(extra=lambda t: (t.paint(INK, t.soft(-t.y - .085)), t.paint(CYAN, t.soft(.011 - np.abs(t.y + .072))))))
for j, (dx, dy) in enumerate(((-.10, -.02), (0, -.07), (.10, -.02))):
    m.part(f'talon{j}', (.55 + dx, -.97 + dy, .86), (.55 + dx * 1.2, -1.10 + dy, .76), 'claw.L', .35, mirror=True)
    g = tube([(.55 + dx, -.99 + dy, .885), (.55 + dx * 1.25, -1.13 + dy, .80), (.55 + dx * 1.2, -1.17 + dy, .62)], [.052, .046, .006], 14, 6)
    m.put(g.use('bone').surface('smooth').paint(INK), f'talon{j}.L', True, glass())
m.link('claw', (.44, -.56, 1.10), (.2, -.6, -.7), .13, 'rig', 'claw.L', gap=.07, mirror=True)

# effects
MOUTH = A(0, -2.42, 3.02)
m.beam('lance', tuple(MOUTH), (0, -7.0, 1.55), .24, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
m.bone('fx_seed', MOUTH, MOUTH + A(0, -.3, 0), 'root')
for r, c, a in ((.36, '#2fa9d6', .25), (.25, '#7fe6fb', .55), (.15, '#f2fdff', .95)):
    m.add(ball(r, 20, 12).move(*MOUTH).use('fx').paint(c, alpha=a), 'fx_seed')
m.halo('g0', tuple(MOUTH + A(0, -.15, -.05)), .55, d=(0, -1, -.3), c=CYAN, w=.09)
m.halo('hit', (0, -6.9, 1.55), 1.0, c='#8fe6fb', disc=.32)
m.halo('hit2', (0, -6.8, 1.55), 1.5, c=CYAN, w=.05, a=.6)
m.bubble((2.2, 2.4, 2.0), (0, -.10, 2.15), c='#8fe6ff')

SPIN = lambda k: {'fx_orbit0': (0, 0, 120 * k), 'fx_orbit1': (120 * k, 0, 0), 'fx_orbit2': (0, 120 * k, 0)}
m.stance({'rig': dict(loc=(0, 0, .02))})
tail_ = [f'tail{i}' for i in range(5)]
wv = [dict(bones=tail_, axis='z', amp=6, cycles=1, lag=.13), dict(bones=['neck0', 'neck1', 'neck2'], axis='z', amp=3, cycles=1, lag=.15)]
beat = lambda a, k=0.: add_pose(both('fan', 0, a, 0), *[both(f'blade{i}', 0, a * .25, k * (i - 2)) for i in range(5)])
m.play('idle', 120, {30: add_pose({'rig': dict(loc=(0, 0, .06)), 'head': (2, 0, 6)}, beat(-6, 1.5), SPIN(1), m.burst(.02, ('breast', 'back', 'keel', 'flank'), 1.)),
                     60: add_pose({'rig': dict(loc=(0, 0, .0)), 'jaw': (4, 0, 0)}, beat(5, -1), SPIN(2)), 90: add_pose({'rig': dict(loc=(0, 0, .05)), 'head': (-2, 0, -6)}, beat(-3, 1), SPIN(3), m.burst(.02, ('breast', 'back', 'keel', 'flank'), 1.)),
                     120: SPIN(3.0 + 0)}, wave=wv, loop=True, light={30: 1.05, 60: .96, 90: 1.05})
m.play('attack', 92, {
    14: add_pose({'rig': dict(loc=(0, .30, .10), rot=(-8, 0, 0)), 'neck0': (-10, 0, 0), 'neck1': (-10, 0, 0), 'head': (16, 0, 0)}, beat(-26, 3), m.burst(-.04, ring=1.), SPIN(1)),
    26: add_pose({'rig': dict(loc=(0, .25, .22), rot=(-6, 0, 0)), 'neck0': (-12, 0, 0), 'neck1': (-10, 0, 0), 'head': (20, 0, 0)}, beat(-30, 5), m.burst(.36, ring=1.35), SPIN(2.1)),
    33: add_pose({'rig': dict(loc=(0, .25, .24), rot=(-6, 0, 0)), 'neck0': (-12, 0, 0), 'neck1': (-10, 0, 0), 'head': (20, 0, 0)}, beat(-32, 6), m.burst(.40, ring=1.4), SPIN(3.2)),
    40: add_pose({'rig': dict(loc=(0, -.12, .02), rot=(6, 0, 0)), 'neck0': (4, 0, 0), 'neck1': (4, 0, 0), 'head': (4, 0, 0), 'jaw': (24, 0, 0)}, beat(20, -2), m.burst(-.05, ring=1.), SPIN(4.2)),
    46: add_pose({'rig': dict(loc=(0, .08, .05), rot=(2, 0, 0)), 'head': (2, 0, 0), 'jaw': (26, 0, 0)}, beat(10), SPIN(5)),
    62: add_pose({'rig': dict(loc=(0, .05, .04), rot=(1, 0, 0)), 'jaw': (20, 0, 0)}, beat(2), m.burst(.02, ring=1.), SPIN(6)),
    76: add_pose({'rig': dict(loc=(0, 0, .02))}, beat(-5), SPIN(7)), 84: SPIN(8), 92: SPIN(9)},
    fxk={'seed': {30: 0, 38: 1., 42: 1.2, 58: .9, 66: 0}, 'g0': {34: 0, 43: 1.1, 56: .8, 64: 0}, 'lance': {37: 0, 42: (.75, 1, .75), 50: (1, 1, 1), 57: (.9, 1, .9), 65: (.02, 1, .02), 66: 0},
         'hit': {40: 0, 47: 1, 58: 1.1, 68: 0}, 'hit2': {43: 0, 53: 1, 65: 1.15, 72: 0}}, light={26: 1.15, 33: 1.2, 40: .95}, hit=42)
m.guard(66, extra=add_pose(beat(30, -7), both('fan', 0, 0, -38), {'neck0': (12, 0, 0), 'neck1': (14, 0, 0), 'head': (-18, 0, 0)}))
m.rise(66, 7)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=60, yaw=38, pitch=30, zoom=1.25))
