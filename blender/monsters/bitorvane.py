"""Bitorvane, the Double Ring: a surface of genus two, the skin round Bernoulli's lemniscate. A dragon with two holes for wings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('bitorvane', 'Bitorvane, Twice Pierced', attribute='EARTH', level=5, atk=2000, defense=2500, range='ranged',
         lore='You may strike it anywhere. Two blows in three go through, and it has never been where they went.')

K, a, Q, LEAN = .82, 1.02, 1.42, 62                            # Q: the lemniscate is drawn taller by this
C = np.array((0, .18, 1.32))
c, s_ = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
M = np.stack([(1., 0, 0), (0, s_, c), (0, -c, s_)], 1)         # flat (x across, y up, z out) -> the leaning plane
CURL = .17                                                     # the two rings bend forward a little, like held wings
r = .205


def place(p):
    p = np.asarray(p, float)
    return C + (p + np.stack([0 * p[..., 0], 0 * p[..., 0], CURL * p[..., 0] ** 2 - .03], -1)) @ M.T


def field(x, y):
    """|w|^2 - a^4 for w = z^2 - a^2 is nought on the lemniscate; divided by its slope it is the way to it in metres."""
    y = y / Q
    u, v = x * x - y * y - a * a, 2 * x * y
    f = u * u + v * v - a ** 4
    gx, gy = 4 * x * u + 4 * y * v, (-4 * y * u + 4 * x * v) / Q
    return f / np.sqrt(gx * gx + gy * gy + (.50 * a ** 3) ** 2)


F = lambda p: field(p[..., 0], p[..., 1]) ** 2 + p[..., 2] ** 2 - r * r


def nets(F, lo, hi, h):
    """The skin F = 0 as squares: one point in every cell that it crosses, drawn onto it."""
    ax = [np.arange(l, u + h, h) for l, u in zip(lo, hi)]
    G = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    V = F(G)
    s = V < 0
    n = np.array(V.shape) - 1
    cs = [s[i:i + n[0], j:j + n[1], k:k + n[2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    on = np.any(cs, 0) & ~np.all(cs, 0)
    idx = np.full(tuple(n), -1)
    idx[on] = np.arange(on.sum())
    p = G[:-1, :-1, :-1][on] + h / 2
    f = []
    for d in range(3):
        e, g = (d + 1) % 3, (d + 2) % 3
        A, B = np.take(s, range(n[d]), d), np.take(s, range(1, n[d] + 1), d)
        for q in np.argwhere(A != B):
            if q[e] == 0 or q[g] == 0 or q[e] >= n[e] or q[g] >= n[g]:
                continue
            o = [q.copy() for _ in range(4)]
            o[1][e] -= 1
            o[2][e] -= 1
            o[2][g] -= 1
            o[3][g] -= 1
            quad = [idx[tuple(w)] for w in o]
            f.append(quad if A[tuple(q)] else quad[::-1])
    f = np.array(f)
    E = np.unique(np.sort(np.concatenate([f[:, [i, (i + 1) % 4]] for i in range(4)]), 1), axis=0)
    deg = np.bincount(E.ravel(), minlength=len(p))[:, None]

    def onto(p):
        for _ in range(4):
            g = np.stack([(F(p + d) - F(p - d)) / 2e-4 for d in np.eye(3) * 1e-4], -1)
            step = (F(p) / np.maximum((g * g).sum(-1), 1e-6))[:, None] * g
            p = p - step * np.minimum(1, h / np.maximum(np.linalg.norm(step, axis=1, keepdims=True), 1e-9))
        return p
    p = onto(p)
    for _ in range(12):                                         # even squares: slide along the skin
        t = np.zeros_like(p)
        np.add.at(t, E[:, 0], p[E[:, 1]])
        np.add.at(t, E[:, 1], p[E[:, 0]])
        p = onto(p * .5 + t / deg * .5)
    return p, f


W0, H0 = a * math.sqrt(2) + r + .1, a / 2 * Q + r + .1
flat, quads = nets(F, (-W0, -H0, -r - .06), (W0, H0, r + .06), .056)
g = Geo(place(flat), quads, mat='bone', sharp=180).surface('smooth')
g.p0 = flat.copy()

# the middle line, for the bones: x = a sqrt2 cos t / (1 + sin^2 t), y = x sin t
lem = lambda t: np.stack([a * math.sqrt(2) * np.cos(t) / (1 + np.sin(t) ** 2), Q * a * math.sqrt(2) * np.cos(t) * np.sin(t) / (1 + np.sin(t) ** 2), 0 * t], -1)
way = Way(None, place(lem(np.linspace(-PI / 2, 1.5 * PI, 1200))), up=M[:, 2])
way.period = way.L
m.bone('body', C, C + (0, 0, .3), 'root')
N = 28
at = np.arange(N) * way.L / N
P, FR = way.at(at)
for i in range(N):
    m.bone(f's{i}', P[i], P[i] + FR[i][:, 1] * way.L / N * .98, 'body')
m.spines['s'] = (way, at, P, FR)

H, HD = place(np.array((0, .12, .0))) + np.array((0, -.80, .74)), unit((0, 1, -.42))
root = place(np.array((0, -.02, -.02)))
neck = Way(np.stack([H - HD * q for q in np.linspace(.6, 0, 20)]), hermite(H, HD * 1.0, root, unit((0, .75, -.7)) * .9), smooth=30)
rn = lambda s: .150 + .075 * smoothstep(s, neck.L * .35, neck.L)
tip = place(np.array((0, -.40, 0))) + np.array((0, 1.35, .10))
tail = Way(None, hermite(root, unit((0, .55, -.8)) * 1.2, tip, unit((0, .8, .7)) * 1.1), up=(0, 0, 1))
rt = lambda s: .225 * (1 - .88 * smoothstep(s, .1, tail.L) ** .9)
m.spine(neck, 7, 0, neck.L, name='n')
m.spine(tail, 9, 0, tail.L, name='t')


def hide(t):
    """Net of the lemniscate: arg w runs along the rings, the turn about the middle line round them."""
    x, y, z = t.x, t.y / Q, t.z
    u, v = x * x - y * y - a * a, 2 * x * y
    w = np.sqrt(u * u + v * v)
    th = np.arctan2(v, u)                                       # once round each ring
    D = field(t.x, t.y)
    ph = np.arctan2(z, D)
    long = np.clip(w / np.maximum(2 * np.hypot(x, y), .25), .1, 1.2)
    mid = np.exp(-(t.x ** 2 + t.y ** 2) / .20)                  # the crossing stays calm
    d = wrap(ph + PI / 2 - th * np.sign(t.x) + PI)              # the white stream: on the back at the crossing, over the rim to the front at the far end
    border = (1.0 - np.abs(d)) * r / np.sqrt(1 + (r / long) ** 2) - mid * .9
    white = t.soft(border, .004)
    lines, i, j, far = net(t, th, ph, TAU / 14, TAU / 6, None, long, r)
    near = np.exp(-(t.x ** 2 + t.y ** 2) / .9)
    node, halo = beads(t, th, TAU / 14, long, border, .018 + .030 * near, .07, (mid < .25) * (np.abs(D) < r) * (z > -.1))
    lay(t, white, lines * (1 - smoothstep(mid, .25, .7)), node, border, tone=np.clip(z / r, -1, 1) * .5 + .5, halo=halo, focus=near)


g.brush(hide)
bones = [f's{i}' for i in range(N)]
W = m._weights(g.copy().skin(bones, 5))
g.w = ('given', list(W), np.stack([W[n] for n in W], 1))
g.fx = False
m.add(g)
m.along(sweep(neck, rn, -.05, neck.L, 44, 24, tail=.12).brush(skin(rn, neck.L, turns=0, phase=PI, half=1.05, every=0.3, around=6)), 'n')
m.along(sweep(tail, rt, 0, tail.L, 70, 20, nose=.10, tail=.04).brush(skin(rt, tail.L, turns=0, phase=PI, half=1.05, every=0.3, around=6)), 't')
P, FH = neck.at(0.)
F0 = np.array(FH)
m.put_head(P, FH, 'body', K, pale=True, wears='eight')
lames(m, neck, rn, .14, 3, .30, name='n')
blade(m, tail, tail.L - .08, 1.05, 't', flat=2)

m.stance({'jaw': (0, 0, 0)})
AT, AN, ATT = at, m.spines['n'][1], m.spines['t'][1]
X = m.spines['s'][2] - C


def pose(x, glide=.06, flap=0., nod=(0, 0, 0)):
    """The skin flows round both rings, up through the middle and back outside."""
    phase = TAU * (x - AT / way.L * 2)
    off = np.zeros((N, 3))
    side = np.abs(X[:, 0]) / 1.4
    off += np.multiply.outer(.07 * np.sin(TAU * x) * side ** 1.5 + flap * side ** 1.6, M[:, 2])
    k = m.lay_spine('s', AT + glide * np.sin(phase), None, scale=1 + .06 * np.sin(phase + 1))
    for i in range(N):
        q = k[f's{i}']
        q['loc'] = tuple(np.array(q['loc']) + off[i])
    nod = np.asarray(nod, float)
    e = (1 - smoothstep(AN, 0, neck.L * .95))
    k |= m.lay_spine('n', AN, np.multiply.outer(e, nod))
    k |= m.rigid_key('head', neck.at(0.)[0] + nod, F0, F0)
    o = np.zeros((len(ATT), 3))
    o[:, 0] = .16 * np.sin(TAU * (x - ATT / 2.4)) * smoothstep(ATT, .1, tail.L)
    return k | m.lay_spine('t', ATT, o)


def idle(f, L=100):
    x = f / L
    k = pose(x, .07, 0, (.03 * math.sin(TAU * x), 0, .03 * math.sin(TAU * x + 1)))
    k['body'] = dict(loc=(0, 0, .06 * math.sin(TAU * x - .7)), rot=(1.5 * math.sin(TAU * x), 0, 0))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    return k | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 12 * math.sin(TAU * x - 1.6))}


HIT = 38
EYES = [place(np.array((sx * a * .92, 0, 0.))) for sx in (1, -1)]


def attack(f, L=74):
    x = f / L
    g_ = float(kf(f, (0, 0), (22, 1), (32, -.6), (50, -.2), (70, 0)))
    k = pose(x, .07 * math.cos(TAU * x), -.30 * g_, (0, .25 * max(g_, 0) + .35 * min(g_, 0), .05 * g_))
    k['body'] = dict(loc=(0, float(kf(f, (0, 0), (22, .40), (31, -.55), (44, -.4), (70, 0))), float(kf(f, (0, 0), (22, .12), (31, 0), (70, 0)))),
                     rot=(float(kf(f, (0, 0), (22, -11), (31, 13), (44, 6), (70, 0))), 0, 0))
    twist(k, 'head', (float(kf(f, (0, 0), (22, 10), (31, -8), (44, -4), (70, 0))), 0, 0))
    k['jaw'] = (float(kf(f, (0, 0), (22, 4), (31, 22), (44, 18), (62, 0))), 0, 0)
    for i in range(2):                                          # each hole sends out its own ring; they meet at the rival
        sx = 1 if i == 0 else -1
        grow = float(kf(f, (8, 0), (24, 1)))
        t = np.clip((f - 27) / (HIT - 27), 0, 1.25)
        q = min(t, 1.)
        sc = (.30 + .55 * grow - .15 * q) * float(np.interp(f, (8, 10, HIT + 2, HIT + 7), (0, 1, 1, 0)))
        k[f'fx_ring{i}'] = dict(loc=(-sx * .78 * q ** 1.5, -5.6 * t, .15 * q), rot=(0, 90 * grow + 60 * t, -sx * 9 * q), scale=max(sc, forge.HIDDEN))
    return k | both('ear', 0, 0, float(kf(f, (0, 0), (22, 18), (40, 16), (68, 0))))


def defend(f, L=62):
    x, g_ = f / L, float(kf(f, (0, 0), (12, 1), (44, 1), (60, 0)))
    k = pose(x, .07, .28 * g_, (0, .42 * g_, -.16 * g_))        # head behind, both rings before it
    k['body'] = dict(rot=(-22 * g_, 0, 0), loc=(0, .1 * g_, .12 * g_))
    twist(k, 'head', (16 * g_, 0, 0))
    return k | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L=70):
    g_ = float(kf(f, (0, 1), (52, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(0, 0, .5 * g_)
    k['body'] = dict(rot=(0, 0, 360 * g_), loc=(0, .8 * g_, 1.5 * g_ * (1 - g_)), scale=1 - .9 * g_ ** 1.5)
    return k


for i in range(2):
    m.light(f'fx_ring{i}', torus_net(.42, .10, 16, 4, .016) + veil(.42, .5, alpha=.22), EYES[i] + (0, -.10, 0))
t = np.linspace(0, TAU, 161)
m.light('fx_guard', tube((lem(t) * 1.12) @ np.stack([(1., 0, 0), (0, .3, .954), (0, -.954, .3)], 1).T, .022, 6, 1, cap='none').paint(MINT, .85).use('fx:' + MINT), C + (0, -1.0, .1))

m.bake('idle', idle, 100, 4, loop=True)
m.bake('attack', attack, 74, 2, hit=HIT)
m.bake('defend', defend, 62, 3, guard=(12, 44), fx=[dict(bone='fx_guard', start=6, peak=14, end=54, hold=42)])
m.bake('summon', summon, 70, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='idle', frame=20, yaw=30, pitch=18, zoom=1.24, shift=(-.02, 0)))
