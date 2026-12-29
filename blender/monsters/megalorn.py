"""Megalorn, Tooth of the First Ocean: the maelstrom shark. A megalodon so old that its blue has gone almost black, scarred, slow and heavy. Its mouth stands open like a gate, the teeth run inwards
in one spiral, and deep in the throat turns a slow whirlpool, the only light it carries. It does not chase; it waits until the sea comes to it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#13294a', '#050d1c', '#3d6d9c')
COLD = '#5cc8ff'


def flesh(P, v, y):
    """The muscles under the skin: brow, cheek, the hump behind the skull, the hard keel before the tail."""
    s_ = np.sign(P[..., 0])
    g = lambda y0, w, v0, h: np.exp(-((y - y0) / w) ** 2 - ((v - v0) / h) ** 2)
    a = g(-2.10, .24, .56, .20)
    keel = np.exp(-((v - .02) / .16) ** 2) * smoothstep(y, 1.5, 2.1) * smoothstep(-y, -2.95, -2.5)
    return P + np.stack([s_ * (.070 * a + .095 * g(-1.50, .30, -.18, .34) - .040 * g(-2.02, .16, .20, .16) + .035 * g(-.62, .34, .30, .30) + .070 * keel), 0 * y,
                         .055 * a + .085 * g(-1.05, .40, 1.0, .40) - .03 * g(-1.66, .22, 1.0, .35)], -1)


hull = Hull([(-2.85, 2.00, .50, .33, .20, 2.5), (-2.35, 1.95, .80, .52, .40, 2.5), (-1.75, 1.88, .95, .68, .62, 2.3), (-1.05, 1.86, .96, .80, .78, 2.15), (-.35, 1.86, .88, .80, .78, 2.05),
             (.5, 1.90, .68, .66, .60, 2), (1.3, 1.95, .44, .46, .38, 2), (2.0, 2.0, .25, .25, .21, 2), (2.55, 2.03, .16, .13, .12, 2), (3.0, 2.05, .12, .08, .08, 2)], nose=.50, warp=flesh)
m = Shark('megalorn', 'Megalorn, Tooth of the First Ocean', hull, [-1.12, -.55, .05, .70, 1.32, 1.90, 2.45, 3.0], jaw=dict(y0=-2.58, y1=-1.30, w=.86, p=2.4, fade=.6),
          type='Megalodon', level=8, atk=3000, defense=2300, accent='#5cc8ff', range='melee', reach=4.6,
          lore='Old charts mark a whirlpool in the open sea and warn of it. On every chart it is in a different place.')
m.style = dict(sweep=.10, waves=.75, nose=.12, gape=50, lift=.30, rear=8, fins=dict(pec1=.9, pec2=1.2))


def scars(t, back):
    """Clouds of grey age, broad bars, and the marks of old fights: three teeth across the snout, long furrows on the shoulder and the flank."""
    y, v = t.y, t.x
    for i in range(5):
        c = -.30 + i * .60
        k = np.clip((v - .04 - .06 * (i % 2)) / .9, 0, 1)
        d = np.abs(y - c + .22 * (1 - v)) - (.150 - .016 * i) * k ** .7 + t.noise(.30, 60 + i, 1, on='w') * .03
        t.shade(.55, t.soft(-d, .020) * (k > 0) * back * smoothstep(k, 0, .35), '#05080f')
    up = smoothstep(t.n[:, 2], -.05, .25)
    for x0, y0, x1, y1, w in ((-.40, -2.50, .06, -2.06, .024), (-.24, -2.60, .20, -2.20, .018), (.36, -2.26, .62, -1.86, .022), (-.62, -.70, -.34, .05, .026), (.30, -.95, .74, -.30, .024), (.22, -1.05, .60, -.48, .016), (.52, -2.46, .72, -2.02, .020), (-.58, -2.40, -.40, -2.02, .018), (-.50, .55, -.16, 1.05, .022)):
        e, l = A(x1 - x0, y1 - y0), math.hypot(x1 - x0, y1 - y0)
        u = np.clip(((t.wx - x0) * e[0] + (y - y0) * e[1]) / l ** 2, 0, 1)
        d = np.hypot(t.wx - x0 - u * e[0] + .02 * np.sin(u * 5), y - y0 - u * e[1])
        t.shade(.45, np.exp(-(d / (w * 1.7)) ** 2) * up, '#05080f')
        q = t.soft(w * np.sin(math.pi * np.clip(u, .02, .98)) ** .6 - d) * up
        t.paint('#8fa3b4', q).raise_(-.012, q)


def old(t, back):
    """The belly is still pale, but grey with age and clouded; it sinks into shadow towards the keel."""
    low = 1 - back
    t.shade(.42, low, '#6f93b4').shade(.40, low * smoothstep(-t.x, .35, 1.), '#24405f')
    t.shade(.32, smoothstep(t.noise(.22, 71, 3, on='w'), .1, .6) * low, '#3d5f82')


skin = coat(line=lambda y: -.10 + .08 * np.sin(y * 3.1 + 1.4) + .10 * smoothstep(y, .4, 2.2) - .10 * smoothstep(-y, 1.6, 2.2), wobble=.16, every=.36, pattern=scars, water=0, hem='#0a1830', after=old,
            gill=dict(y=-1.10, step=.130, low=-.58, high=.42, width=.050, glow='#7fd8ff'), mark=dict(at=(0, -.92), size=.74, colour='#a9cbe4'), eyes=(*hull.at(-2.02, .30)[0], .082), nose=(-2.56, -.30, .10))

def throat(t):
    """The lining: dark at the lips, and further in the cold light that comes up from the whirlpool."""
    t.paint(t.ramp(t.z, [(0, '#24304f'), (.08, '#1c2444'), (.22, '#16284c'), (.42, '#1d5f96'), (.60, '#59bdf0'), (1, '#bff0ff')]))
    a = t.x * 3 + t.z * 9 * np.where(t.y > .5, -1, 1)               # folds that are drawn into the turn
    t.shade(.45, smoothstep(np.sin(a * 5), .1, .9) * smoothstep(t.z, .10, .3), '#0a1838')


m.body(skin, fine=.055, coarse=.11, cols=80, up=.36, down=.18, inset=.05, throat=.45, chin=.26, mouth=throat)
lining = m.parts[-2:]
flesh_ = m.skin_.art


def cold_lips(t):
    """No rosy lips on something so old: dark, with the light of the throat on their edge."""
    flesh_(t)
    q = np.exp(-((m._r(t.wx, np.minimum(t.wy, -1.30)) - 1.) / .055) ** 2) * (t.x < -.02) * (t.wy < -1.28)
    t.paint('#1c2f4e', np.clip(q * 1.5, 0, 1)).light(.45, q ** 3, '#6cc4f0')


m.skin_.brush(cold_lips)
m.gums(.036, colour='#2c2c50')
m.teeth((17, 16), (.35, .30), wide=.62, thick=.38, hook=.42, lean=.32, sizes=(1., .70, .92, .60))
m.eye(-2.02, .30, .068, brow=30, sink=.76)
lamps(m, -1.02, .130, low=-.58, high=.42, r=.013, colour=COLD)
for g in m.parts[-2:]:
    g.paint('#a8e6ff')


def spiral(turns=2.5, first=.13, last=.40, every=.12, big=.25, small=.10):
    """The teeth do not stop at the lips: they go on inwards, along the palate from right to left, along the floor from left to right, round and round, each a little smaller than the one before."""
    halves = []
    for c in lining:
        n = len(np.unique(c.p0[:, 2]))
        ks = np.unique(c.p0[:, 2])
        halves.append((ks, len(c.v) // n, c.v.reshape(n, -1, 3), c.normals().reshape(n, -1, 3), c.w[2].reshape(n, -1, c.w[2].shape[1]), c.w[1]))
    q, half = 0., 0
    H = int(turns * 2)
    for half in range(H):
        ks, m_, V, N, W, names = halves[half % 2]
        V_, F_, O_, W_ = [], [], [], []
        u, count = .06, 0
        while u < .94:
            k = first + (last - first) * (half + u) / H
            size = big + (small - big) * (half + u) / H
            size *= (.62 + .38 * math.sin(math.pi * u)) * (1. if count % 2 == 0 else .74)
            x = (u if half % 2 == 0 else 1 - u) * (m_ - 1)
            i, j = min(int(np.searchsorted(ks, k)) - 1, len(ks) - 2), min(int(x), m_ - 2)
            a, b = (k - ks[i]) / (ks[i + 1] - ks[i]), x - j
            mix_ = lambda M: (M[i, j] * (1 - a) + M[i + 1, j] * a) * (1 - b) + (M[i, j + 1] * (1 - a) + M[i + 1, j + 1] * a) * b
            p, no, w = mix_(V), mix_(N), mix_(W)
            e = V[i, j + 1] - V[i, j]
            e /= np.linalg.norm(e) + 1e-9
            d = no / (np.linalg.norm(no) + 1e-9) + A(0, -.35, 0)
            d /= np.linalg.norm(d)
            o = np.cross(e, d)
            o *= np.sign(o[1]) or 1
            for t, r in ((-.55, .26), (.25, .22), (.7, .10)):
                c = p + d * size * t + o * size * .30 * t * t
                for g in np.linspace(0, 2 * math.pi, 7)[:-1]:
                    V_.append(c + (e * math.cos(g) + o * .6 * math.sin(g)) * size * r)
                    O_.append((0, 0, t))
            V_.append(p + d * size + o * size * .30)
            O_.append((0, 0, 1))
            z = count * 19
            f = [(z + r * 6 + g, z + r * 6 + (g + 1) % 6, z + r * 6 + 6 + (g + 1) % 6, z + r * 6 + 6 + g) for r in range(2) for g in range(6)] + [(z + 12 + g, z + 12 + (g + 1) % 6, z + 18) for g in range(6)]
            v = np.array(V_[z:])
            if sum(np.dot(v[y[0] - z] - p, np.cross(v[y[c] - z] - p, v[y[c + 1] - z] - p)) for y in f for c in range(1, len(y) - 1)) < 0:
                f = [y[::-1] for y in f]
            F_ += f
            W_ += [w] * 19
            count += 1
            u += every * (.62 + .55 * size / big) * (1 + .25 * half / H)
        g = Geo(np.array(V_), F_, sharp=180)
        g.p0 = np.array(O_, float)
        web(g, 19, 6)
        g.use('bone').surface('smooth').paint(IVORY).brush(ivory).tile('bone', plain=True)
        m._put(m.own(g, np.array(W_), names))


spiral()

# ---- the whirlpool in the throat: a dark funnel, four arms of cold light that wind into it, and the eye of the storm
MX = A(0, -1.52, 1.70)
FACE = A(0, -1, -.36) / np.linalg.norm([1, .36])
m.bone('maelstrom', MX, MX - FACE * .5, 'head')
UP = np.cross(FACE, A(1, 0, 0))
DEEPER = lambda r: .46 * (1 - np.clip(r / .56, 0, 1)) ** 1.6              # how far the funnel has sunk at radius r


def onto(r, a, lift=0.):
    return MX + (np.cos(a) * r)[..., None] * A(1, 0, 0) + (np.sin(a) * r)[..., None] * UP - (DEEPER(r) - lift)[..., None] * FACE


def funnel():
    r, a = np.linspace(.03, .56, 10), np.linspace(0, 2 * math.pi, 41)[:-1]
    V = np.vstack([onto(np.full(40, q), a) for q in r])
    F = [(i * 40 + j, i * 40 + (j + 1) % 40, (i + 1) * 40 + (j + 1) % 40, (i + 1) * 40 + j) for i in range(9) for j in range(40)]
    g = Geo(V, F, sharp=180)
    if g.normals()[200] @ FACE < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.column_stack([np.repeat(r, 40), np.tile(a, 10), np.zeros(400)])
    return g


def water(t):
    P = np.stack([t.wx, t.wy, t.wz], -1) - MX
    x, y = P @ A(1, 0, 0), P @ UP
    r, a = np.hypot(x, y), np.arctan2(y, x)
    t.paint(t.ramp(r, [(0, '#d8f8ff'), (.10, '#58c4f4'), (.26, '#1c6cae'), (.42, '#0f2f60'), (.56, '#081530')]))
    w = np.sin(4 * a + 9.5 * np.log(np.maximum(r, .02)))
    t.light(.55, smoothstep(w, .2, .95) * smoothstep(r, .05, .14), '#7fdcff').shade(.45, smoothstep(-w, .3, .95), '#061230')


m.add(funnel().use('skin').surface('smooth').brush(water), 'maelstrom')


def arm(a0, r0=.53, r1=.07, turn=2.2, w=.042, colour='#c8f4ff'):
    k = np.linspace(0, 1, 26)
    r = r0 * (r1 / r0) ** k
    a = a0 - turn * k
    wide = w * np.sin(np.clip(k * .93 + .05, 0, 1) * math.pi) ** .7 * (r / r0) ** .35
    L, H_, M_ = onto(r - wide, a, .012), onto(r + wide, a, .012), onto(r, a, .034)
    n = len(k)
    F = [(o + i, o + i + 1, q + i + 1, q + i) for i in range(n - 1) for o, q in ((0, n), (n, 2 * n))]
    g = Geo(np.vstack([L, M_, H_]), F, sharp=180)
    if g.normals()[n + 5] @ FACE < 0:
        g.f = [q[::-1] for q in g.f]
    return g.paint(colour).use('glow:' + COLD)


for i in range(4):
    m.add(arm(i * math.pi / 2), 'maelstrom')
m.add(ball(.075, 18, 12).move(*(MX - FACE * .40)).paint('#f2fdff').use('glow:#c8f4ff'), 'maelstrom')

pec = m.finbones('pec', [(.66, -.55, 1.6), (1.40, -.05, 1.36), (2.05, .50, 1.18)], 'chest')
m.fin('pec', [(.58, -.92, 1.60), (1.22, -.66, 1.42), (1.90, -.12, 1.22), (2.40, .58, 1.06), (2.56, 1.00, 1.00)], [(.58, .10, 1.60), (1.05, .12, 1.45), (1.66, .44, 1.26), (2.24, .84, 1.08), (2.52, 1.06, 1.00)], .20,
      finish_fin(under='#5d7f9e', rays=1), pec, mirror=True, chord=13)
d = m.finbones('dors', [(0, -.1, 2.6), (0, .34, 3.20), (0, .74, 3.72)], 'chest', '')
m.fin('dors', [(0, -.60, 2.60), (0, -.28, 2.90), (0, -.04, 3.14), (0, .18, 3.37), (0, .42, 3.58), (0, .74, 3.80)],
      [(0, .62, 2.50), (0, .46, 2.72), (0, .40, 2.94), (0, .20, 3.10), (0, .56, 3.30), (0, .79, 3.78)], .22, finish_fin(rays=1), d, chord=13)      # one old bite is missing from it
m.fin('dors2', [(0, 1.72, 2.26), (0, 1.90, 2.44), (0, 2.08, 2.55)], [(0, 2.06, 2.20), (0, 2.02, 2.36), (0, 2.13, 2.54)], .07, finish_fin())
m.fin('pelv', [(.22, .98, 1.56), (.50, 1.18, 1.40), (.66, 1.42, 1.32)], [(.18, 1.46, 1.62), (.42, 1.42, 1.46), (.63, 1.52, 1.32)], .09, finish_fin(under='#5d7f9e'), mirror=True)
fl = [m.bone('flukeU', (0, 3.0, 2.12), (0, 3.62, 3.10), m.tail[-1]), m.bone('flukeL', (0, 3.0, 1.98), (0, 3.44, 1.16), m.tail[-1])]
m.fin('fluke', [(0, 3.60, .84), (0, 3.18, 1.34), (0, 2.80, 1.88), (0, 2.74, 2.16), (0, 3.12, 2.78), (0, 3.84, 3.58)], [(0, 3.70, .86), (0, 3.42, 1.50), (0, 3.28, 1.94), (0, 3.29, 2.18), (0, 3.54, 2.78), (0, 3.96, 3.57)],
      .26, finish_fin(both_ends=True, rays=1), fl, both_ends=True, spread=.5, chord=13)
m.style['soft'] = [('flukeU', 4.0, 8), ('flukeL', 3.8, 6)]

pool(m, 1.9)
m.bone('fx_bite', (0, -5.0, 1.9), (0, -5.0, 2.3), 'root')
m.bone('fx_bite2', (0, -5.0, 1.9), (0, -5.0, 2.3), 'root')
m.bone('fx_wave', (0, -4.2, .04), (0, -4.2, .4), 'root')
m.bone('fx_wave2', (0, -4.2, .04), (0, -4.2, .4), 'root')
m.bone('fx_splash', (0, -4.4, .3), (0, -4.4, .8), 'root')
m.bone('fx_guard', (0, -1.6, 1.8), (0, -1.6, 2.2), 'root')
m.add(crescent(1.05, 1.62, 20, 160, seg=36).rot(14, 0, 0).move(0, -5.0, 1.9), 'fx_bite')
m.add(crescent(1.05, 1.62, 200, 340, seg=36).rot(-14, 0, 0).move(0, -5.0, 1.9), 'fx_bite2')
m.add(hoop(1.5, .34, .16, '#3f9ae8', waves=9, amp=.05, seg=64).move(0, -4.2, .04), 'fx_wave')
m.add(hoop(1.05, .20, .10, '#3f9ae8', waves=7, amp=.04, seg=56).move(0, -4.2, .04), 'fx_wave2')
m.add(drops(22, 1.6, (.035, .085), 8, shape=lambda r: (lambda a, q: A(math.cos(a) * q, math.sin(a) * q * .7, r.uniform(.2, 1.7)))(r.uniform(0, 6.28), r.uniform(.8, 1.7))).move(0, -4.4, .1), 'fx_splash')
m.add(shell(2.2, seg=34, rows=18).move(0, -1.0, 1.8), 'fx_guard')



def pull(R=1.9, r1=.35, arms=5, turn=1.7, w=.20):
    """The sea that is drawn in: arms of water in one great turn before the mouth."""
    out = None
    for i in range(arms):
        k = np.linspace(0, 1, 28)
        r, a = R * (r1 / R) ** k, i * 2 * math.pi / arms - turn * k
        wide = w * np.sin(np.clip(k, 0, 1) * math.pi) ** .8 * (r / R) ** .5
        rows = [np.stack([np.cos(a) * (r + q * wide), .55 * k, np.sin(a) * (r + q * wide)], 1) for q in (-1, .2, 1)]
        al = np.sin(np.clip(k, 0, 1) * math.pi) ** .6 * .8
        C = np.vstack([np.column_stack([np.tile(mix(c, c, 0), (28, 1)), al * q]) for c, q in (('#3f9ae8', 0), ('#d8f6ff', 1), ('#3f9ae8', 0))])
        F = [(o + j, o + j + 1, q + j + 1, q + j) for j in range(27) for o, q in ((0, 28), (28, 56))]
        g = Geo(np.vstack(rows), F, C, mat='fx', sharp=180)
        out = g if out is None else out + g
    return out


m.bone('fx_pull', (0, -3.7, 1.9), (0, -3.7, 2.3), 'root')
m.add(pull().move(0, -3.7, 1.9), 'fx_pull')
m.stance({})
Z = (0, 0, 0)
plain_swim = m.swim


def turning(name, L, tracks=None, quarters=2, spin=None, wide=None, **kw):
    """In every clip the whirlpool turns; it has four arms, so whole quarters bring it back to where it began."""
    T = {}
    spin = spin or [(0, 0), (L, quarters)]
    fr = sorted({*range(0, L, 4), L})
    T['maelstrom'] = dict(rot=[(f, tuple(np.array(FACE) * 0 + A(0, -90. * float(np.interp(f, *zip(*spin))), 0))) for f in fr], scale=wide or [(0, 1), (L, 1)])
    plain_swim(name, L, [*([tracks] if isinstance(tracks, dict) else tracks or ()), T], **kw)


m.swim = turning


m.cruise(None, 46, stroke=.8, amp=1.2, jaw=-30)
# rest: one huge slow wave through the whole of him in more than five seconds; the fins sink late after it, and otherwise he is still
big_ = lambda f, a=0.: math.sin(2 * math.pi * (f / 166 + a))
m.rest(166, [(0, 0), (166, 1)], [(0, 1), (166, 1)], amp=1.55, layers=[m.bend(*((f, 15 * big_(f, -.08)) for f in range(0, 167, 8)), (166, 15 * big_(166, -.08)), lag=0, tail=.2)],
       body=[(f, 0, .02, .30 + .09 * big_(f, .1), -5 + 1.5 * big_(f, .2), 5 * big_(f), 2 * big_(f)) for f in (*range(0, 166, 8), 166)],
       fins=[(f, 7 + 11 * big_(f, -.30), 2) for f in (*range(0, 166, 8), 166)], head=[(0, (-6, 0, 0)), (166, (-6, 0, 0))])
H = 36          # two heavy strokes of the tail drive it up to him; it rolls a little on its side, as they do, so that the wide open mouth gets round him; the gate falls shut, and it shakes what it has, heavy and slow, before it lets go
HIDE = dict(scale=[(0, 0), (84, 0)])
m.swim('attack', 84, [m.bend((0, 0), (23, 0), (27, 34), (32, -40), (H + 1, -8), (H + 5, 0), (H + 9, 58), (H + 15, -58), (H + 21, 40), (H + 27, -8), (H + 33, 0), (84, 0), lag=1.1, front=.85), {
    'body': dict(loc=[(0, Z), (8, (0, .42, -.08)), (14, (0, .20, -.10)), (20, (0, .12, -.12)), (27, (0, -.45, -.12)), (33, (0, -1.25, -.08)), (H, (0, -1.60, -.06)), (H + 5, (0, -1.80, -.16)), (H + 12, (0, -1.85, -.22)), (H + 22, (0, -1.60, -.12)), (74, (0, -.15, 0)), (84, Z)],
                 rot=[(0, Z), (9, (3, -5, 0)), (18, (2, 6, 0)), (26, (-3, 4, -4)), (31, (-7, 18, -11)), (H, (-7, 24, -14)), (H + 5, (1, 20, -12)), (H + 9, (3, 20, -8)), (H + 15, (3, 0, -4)), (H + 21, (2, 6, 0)), (H + 29, Z), (84, Z)]),
    'neck': dict(rot=[(0, Z), (12, (4, 0, 0)), (22, (2, 0, 0)), (28, (-10, 0, 0)), (H + 1, (-11, 0, 0)), (H + 5, (5, 0, 0)), (H + 22, (3, 0, 0)), (74, Z), (84, Z)]),
    'head': dict(rot=[(0, Z), (12, (6, 0, 0)), (22, (0, 0, 0)), (28, (-26, 0, 0)), (H + 1, (-31, 0, 0)), (H + 4, (4, 0, 0)), (H + 6, (9, 0, 0)), (H + 22, (6, 0, 0)), (74, Z), (84, Z)]),
    'jaw': dict(rot=[(0, Z), (10, (-28, 0, 0)), (18, (-26, 0, 0)), (28, (14, 0, 0)), (H + 1, (24, 0, 0)), (H + 4, (-30, 0, 0)), (H + 6, (-36, 0, 0)), (H + 23, (-34, 0, 0)), (74, (-4, 0, 0)), (84, Z)], loc=[(0, Z), (22, Z), (H, (0, -.12, 0)), (H + 5, (0, -.04, .02)), (H + 27, Z), (84, Z)]),
    'gum': dict(loc=[(0, Z), (22, Z), (H, (0, -.14, -.09)), (H + 5, (0, -.04, -.03)), (H + 27, Z), (84, Z)]),
    **{f'pec1.{s_}': dict(rot=[(0, Z), (14, (0, -10 * q, -6 * q)), (24, (0, -8 * q, -4 * q)), (32, (0, 12 * q, 22 * q)), (H + 4, (0, 6 * q, 8 * q)), (H + 10, (0, -14 * q, -10 * q)), (H + 24, (0, -8 * q, -4 * q)), (74, Z), (84, Z)]) for s_, q in (('L', 1), ('R', -1))},
    'fx_pull': HIDE, 'fx_bite': HIDE, 'fx_bite2': HIDE, 'fx_wave': HIDE, 'fx_wave2': HIDE,
    'fx_splash': dict(scale=[(0, 0), (H, 0), (H + 5, .8), (H + 12, 1.0), (H + 18, 0), (84, 0)], loc=[(0, (0, 0, .5)), (H, (0, 0, .5)), (H + 5, (0, 0, .7)), (H + 18, (0, 0, -.3)), (84, (0, 0, -.3))]),
}], strokes=[(0, 0), (6, .25), (18, 1.25), (29, 2.25), (H, 2.6), (H + 24, 3.0), (70, 4.3), (84, 5)], gain=[(0, 1), (8, 1.7), (28, 1.7), (H, .7), (H + 6, .15), (H + 20, .2), (H + 32, 1.1), (84, 1)], extra=range(85), step=1, hit=H, rear=[(0, 1), (10, .5), (22, .1), (H + 18, 0), (H + 31, .3), (74, 1), (84, 1)],
    spin=[(0, 0), (14, .4), (H, 4), (60, 8), (84, 8)], wide=[(0, 1), (14, .8), (H, 1.15), (H + 5, .6), (66, .9), (78, 1), (84, 1)])
m.swim('defend', 66, {
    'body': dict(loc=[(0, Z), (13, (.1, .5, .1)), (28, (.1, .55, .1)), (32, (.1, .85, .12)), (40, (.1, .55, .1)), (50, (.1, .45, .1)), (66, Z)], rot=[(0, Z), (13, (-9, 12, 26)), (50, (-9, 12, 26)), (66, Z)]),
    'head': dict(rot=[(0, Z), (13, (3, 0, -14)), (50, (3, 0, -14)), (66, Z)]), 'neck': dict(rot=[(0, Z), (13, (0, 0, -9)), (50, (0, 0, -9)), (66, Z)]),
    'jaw': dict(rot=[(0, Z), (13, (-15, 0, 0)), (28, (-15, 0, 0)), (32, (6, 0, 0)), (42, (-12, 0, 0)), (66, Z)]),
    **{b: dict(rot=[(0, Z), (13, (0, 0, 9)), (50, (0, 0, 9)), (66, Z)]) for b in m.tail[:5]},
    'pec1.L': dict(rot=[(0, Z), (13, (0, 24, -24)), (50, (0, 24, -24)), (66, Z)]),
    'fx_guard': dict(scale=[(0, 0), (7, 0), (14, 1), (30, 1), (33, 1.08), (39, 1), (50, 1), (56, 0), (66, 0)]),
}, cycles=1, gain=[(0, 1), (13, .4), (50, .4), (66, 1)], guard=(13, 50))
E = 78          # the entrance: a mouth as wide as the card comes up out of the water, the whirl turning in it; two great strokes heave the old one out after it, it shuts its mouth, tips over and falls level
UP = m.along(E, [(0, 4.2), (16, 4.4), (30, 4.6), (42, 3.4), (54, 1.6), (66, .4), (E, 0)], [(0, -78), (30, -76), (43, -48), (55, -13), (64, 3), (72, -1), (E, 0)], out=(28, 64))
m.swim('summon', E, {
    'body': UP,
    'head': dict(rot=[(0, (-14, 0, 0)), (24, (-24, 0, 0)), (34, (-18, 0, 0)), (41, (4, 0, 0)), (52, (3, 0, 0)), (64, Z), (E, Z)]),
    'neck': dict(rot=[(0, (-4, 0, 0)), (24, (-8, 0, 0)), (36, (-4, 0, 0)), (50, (5, 0, 0)), (64, Z), (E, Z)]),
    'jaw': dict(rot=[(0, (4, 0, 0)), (20, (28, 0, 0)), (33, (28, 0, 0)), (40, (-32, 0, 0)), (52, (-30, 0, 0)), (66, (-4, 0, 0)), (E, Z)]),
    **{f'pec1.{s_}': dict(rot=[(0, (0, 14 * q, 26 * q)), (34, (0, 10 * q, 24 * q)), (54, (0, -18 * q, -6 * q)), (66, (0, 6 * q, 0)), (E, Z)]) for s_, q in (('L', 1), ('R', -1))},      # laid back for speed, then spread to brake
    **wet(E, 7, 50, up=30, size=1.05, drops_=1.2, at=m.hole),
}, strokes=[(0, 0), (18, .8), (32, 1.6), (44, 2.3), (60, 2.7), (E, 3)], gain=[(0, 1.3), (42, 1.4), (58, .8), (E, 1)], extra=range(E + 1), step=1, spin=[(0, 0), (30, 4.5), (44, 6), (E, 8)], wide=[(0, .9), (20, 1.25), (34, 1.2), (40, .7), (64, 1), (E, 1)])

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=27, pitch=-7, fill=.88)
