"""Shagrune, Carpet of the Reef: the tasselled wobbegong. A flat, broad rug of a shark with a frill of skin around the chin and a whole reef in flower on its back; it lies still until something swims over its mouth."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#2c74c8', '#174a94', '#7fc0f0')

hull = Hull([(-1.30, .62, .44, .12, .10, 2.7), (-1.05, .62, .60, .185, .125, 2.7), (-.70, .62, .655, .235, .135, 2.6), (-.30, .62, .56, .245, .135, 2.4), (.10, .62, .40, .215, .13, 2.2), (.50, .635, .27, .175, .12, 2),
             (.95, .66, .165, .13, .095, 2), (1.45, .69, .075, .07, .06, 2)], nose=.24)
m = Shark('shagrune', 'Shagrune, Carpet of the Reef', hull, [-.52, -.20, .12, .46, .80, 1.12, 1.45], jaw=dict(y0=-1.24, y1=-.84, w=.46, p=2.6, fade=.42),
          type='Wobbegong', level=3, atk=900, defense=2100, accent='#ff6a3a', range='melee', reach=3.2,
          lore='The reef has a rug before its door. Guests are asked to wipe their feet, and there is always one who does.')
m.style = dict(yaw=5, tail=12, curve=17, droop=-1.5, lag=.6, gape=14, rear=18, lift=.20, fins=dict(pec1=1.6, pec2=2.2), eyes='round')


REEF = ['#ff7d5e', '#ffc65a', '#f48fb4', '#8f6fd6', '#3cc0a4', '#ff9a6a', '#46b6e8', '#b58cf0']


HEADS = [(-.12, -1.00, .125, 0), (.17, -.90, .085, 1), (.02, -.77, .050, 4), (-.33, -.72, .095, 3), (.36, -.66, .110, 2), (-.44, -.36, .080, 1), (.40, -.30, .070, 0), (.46, -.47, .040, 4), (-.31, -.52, .042, 6),
         (.16, -.02, .130, 4), (-.13, .02, .085, 5), (-.30, -.08, .050, 0), (.31, .12, .045, 1), (.02, .20, .060, 2), (-.16, .27, .095, 0), (.15, .38, .070, 3), (.00, .62, .050, 1), (-.11, .82, .060, 4), (.09, .98, .045, 0)]


def net(t, back):
    """The back is a reef in flower: round heads of coral in five colours, from fist to cartwheel, each with a lighter rim and lobes; quiet blue water between them."""
    y, x = t.y, t.wx
    seen = back * smoothstep(t.n[:, 2], .0, .25)
    for i, (hx, hy, r, k) in enumerate(HEADS):
        a = np.arctan2(y - hy, x - hx)
        d = np.hypot(x - hx, y - hy) / (r * (1 + .09 * np.sin(a * (5 + i % 3) + i) + .05 * np.sin(a * 11 + 2 * i)))
        q = t.soft((1 - d) * r) * seen
        t.shade(.6, np.exp(-(np.maximum(d - 1, 0) / .22) ** 2) * seen * (1 - q), PAL['deep'])
        t.paint(REEF[k], q)
        t.shade(.38, np.exp(-((d - .60) / .09) ** 2) * q, '#7a2a5a')
        t.light(.55, np.exp(-((d - .84) / .09) ** 2) * q, '#fff0dc')
        if r > .06:         # folds, like those of a brain coral
            t.shade(.30, smoothstep(np.sin(a * (7 + i % 4)), .3, .9) * (d < .55) * (d > .16) * q, '#7a2a5a')
        t.light(.5, np.exp(-(d / .18) ** 2) * q, '#fff0dc').raise_(.008, smoothstep(1 - d, 0, .4) * q)


skin = coat(line=lambda y: -.34, wobble=.05, every=.2, pattern=net, mark=dict(at=(0, -.36), size=.36), eyes=(*hull.at(-.90, .60)[0], .040), hem='#0f3a86',
            after=lambda t, back: slits(t))


def slits(t):
    """Five gills on the shoulder, and the breathing hole behind the eye."""
    x = np.abs(t.wx)
    for i in range(5):
        d = np.abs(t.y - (-.50 + i * .052) - (x - .50) * .45)
        w = np.sqrt(np.clip(1 - ((x - .50) / .095) ** 2, 0, 1)) * (t.n[:, 2] > 0)
        t.light(.4, np.exp(-((d - .012) / .012) ** 2) * w, '#cfe8ff')
        cut = t.soft(.012 * w - d) * (w > .05)
        t.paint('#3a0a22', cut).raise_(-.012, cut)
        t.paint(CORAL, t.soft(.006 * w - d) * (w > .15))
    q = np.hypot((x - .40) / .062, (t.y + .79) / .030)
    t.paint(INK, t.soft((1 - q) * .03) * (t.n[:, 2] > 0)).light(.45, np.exp(-((q - 1.35) / .22) ** 2) * (t.n[:, 2] > 0), '#cfe8ff')


m.body(skin, fine=.032, coarse=.055, cols=72, up=.075, down=.045, head=-.35, inset=.03, chin=.03)
m.gums(.018, cut=.24)
m.teeth((16, 16), (.055, .050), wide=.5, thick=.4)
m.eye(-.90, .60, .044, sink=.62, brow=10, slit=False, look=(0, -.3, .35), lid=62)


# the frill: one sheet of skin around the head, cut into branched tassels
def frill():
    N, R = 300, 5
    u = np.linspace(-1, 1, N)
    V, O = [], []
    a = np.abs(u)
    # the way around the snout: x and y of the widest line, from one shoulder over the nose to the other
    ys = np.concatenate([hull.rings(.02, .02, 9)[:], []])
    ys = ys[ys < -.46]
    edge = np.array([hull.pos(y, -.10) for y in ys])
    edge = np.vstack([[0, hull.y0 - .002, .62], edge])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    P = np.stack([np.interp(a * d[-1], d, edge[:, k]) for k in range(3)], 1)
    P[:, 0] *= np.sign(u)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    n = np.stack([T[:, 1], -T[:, 0], 0 * u], 1)
    n *= np.sign((n * (P - A(0, -.6, .62))).sum(1))[:, None]
    big = np.abs(np.sin(math.pi * (a * 6.5 + .5))) ** .8             # thirteen tassels
    small = np.abs(np.sin(math.pi * (a * 19.5 + .5)))
    L = (.045 + .175 * big * (.62 + .38 * small)) * (1 - .45 * a ** 3) * smoothstep(1.02 - a, 0, .08)
    for side in (1, -1):
        for r in range(R):
            q = r / (R - 1)
            c = P + n * (L * q - .035 * (r == 0))[:, None]
            c[:, 2] += -.30 * L * q * q + .010 * np.sin(a * 60) * q + side * (.016 * (1 - q) + .004)
            V.append(c)
            O.append(np.stack([np.full(N, q), a, big], 1))
    V, O = np.vstack(V), np.vstack(O)
    F = []
    for s_ in (0, 1):
        for r in range(R - 1):
            for i in range(N - 1):
                q = tuple((s_ * R + r + b) * N + i + c for b, c in ((0, 0), (0, 1), (1, 1), (1, 0)))
                F.append(q if s_ else q[::-1])
    for i in range(N - 1):
        F.append(((R - 1) * N + i, (R - 1) * N + i + 1, (2 * R - 1) * N + i + 1, (2 * R - 1) * N + i)[::-1])
        F.append((i, i + 1, R * N + i + 1, R * N + i))
    g = Geo(V, F, sharp=180)
    vol = np.mean([np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]])[2] for f in F[:200]])
    if vol < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = O
    return g


def tassel(t):
    t.paint(t.ramp(t.x, [(0, '#1a56ac'), (.45, '#3f86dc'), (.72, '#a8d4f6'), (.80, CORAL), (1, '#ff8a5a')]))
    t.shade(.45, (1 - smoothstep(t.z, .25, .6)) * smoothstep(t.x, .05, .3), DEEP)


m.ride(frill().use('bone').surface('smooth').paint(BLUE).brush(tassel))

def spot(t, e):
    mid, _, k = t.cells(.27, 5, on=(t.wx, t.wy, t.wz), jitter=.5)
    r = .055 * (.6 + .8 * ((k * 7.3) % 1))
    q = t.soft(r - mid * .27) * (k > .45) * (t.n[:, 2] > -.2) * (e > .12)
    t.paint(t.pick((k * 13.7) % 1, REEF), q).light(.5, np.exp(-((mid * .27 / r - .8) / .12) ** 2) * q, '#fff0dc')


pec = m.finbones('pec', [(.50, -.28, .60), (.80, -.06, .56), (1.02, .16, .53)], 'chest')
m.fin('pec', [(.40, -.42, .61), (.72, -.36, .575), (.98, -.16, .545), (1.10, .08, .525)], [(.36, .12, .61), (.62, .28, .575), (.86, .34, .545), (1.02, .28, .525)], .075, finish_fin(top='#3279cc', under=MILK, tip=CORAL, tip_at=.90, pattern=spot), pec, mirror=True, chord=13)
m.fin('pelv', [(.24, .26, .61), (.44, .32, .58), (.58, .46, .55)], [(.18, .62, .62), (.36, .68, .59), (.53, .64, .55)], .05, finish_fin(top='#3279cc', under=MILK, tip=CORAL, tip_at=.84, pattern=spot), mirror=True)
fin = finish_fin(top='#3279cc', tip=CORAL, tip_at=.76, pattern=spot)
m.fin('dors', [(0, .42, .80), (0, .54, .97), (0, .69, 1.07)], [(0, .74, .76), (0, .74, .90), (0, .80, 1.05)], .055, fin)
m.fin('dors2', [(0, .82, .78), (0, .93, .91), (0, 1.06, .99)], [(0, 1.10, .74), (0, 1.10, .85), (0, 1.15, .97)], .045, fin)
fl = [m.bone('flukeU', (0, 1.38, .72), (0, 1.76, .84), m.tail[-1]), m.bone('flukeL', (0, 1.38, .67), (0, 1.55, .58), m.tail[-1])]
m.fin('fluke', [(0, 1.44, .53), (0, 1.32, .60), (0, 1.22, .69), (0, 1.38, .80), (0, 1.62, .89), (0, 1.90, .95)], [(0, 1.52, .53), (0, 1.54, .61), (0, 1.60, .67), (0, 1.70, .73), (0, 1.84, .79), (0, 1.95, .89)],
      .065, finish_fin(top='#3279cc', both_ends=True, tip=CORAL, tip_at=.84, pattern=spot), fl, both_ends=True, spread=.40)
m.style['soft'] = [('flukeU', 4.2, 12), ('flukeL', 4.0, 6)]
m.style['hold'] = {'head': (-5, 0, 0)}

pool(m, .95)
m.bone('fx_bite', (0, -2.7, .8), (0, -2.7, 1.1), 'root')
for q in (1, -1):
    m.add(crescent(.66, .98, 20, 160, seg=30).scale(1, .8, q * .72).rot(14 * q, 0, 0).move(0, -2.7, .85), 'fx_bite')
m.bone('fx_wave', (0, -2.4, .03), (0, -2.4, .3), 'root')
m.add(hoop(.95, .20, .09, '#3f9ae8', waves=8, amp=.04, seg=60).move(0, -2.4, .03), 'fx_wave')
m.bone('fx_splash', (0, -2.7, .7), (0, -2.7, 1.), 'root')
m.add(drops(12, .7, (.02, .045), 5, shape=lambda r: (lambda a: A(math.cos(a) * r.uniform(.5, .95), r.uniform(-.4, .1), abs(math.sin(a)) * r.uniform(.3, .9)))(r.uniform(0, 6.28))).move(0, -2.7, .6), 'fx_splash')

m.stance({})
Z = (0, 0, 0)
m.swim('idle', 90, cycles=1, loop=True, bob=.02, scull=7)
H = 27
m.swim('attack', 64, {          # it lies down flat, waits, and is suddenly there
    'body': dict(loc=[(0, Z), (9, (0, .15, -.34)), (18, (0, .28, -.38)), (23, (0, -.7, .28)), (H, (0, -1.35, .16)), (H + 8, (0, -1.35, -.06)), (50, (0, -.5, .04)), (64, Z)],
                 rot=[(0, Z), (9, (3, 0, 0)), (18, (4, 0, 0)), (23, (-38, 0, 0)), (H, (-5, 0, 0)), (H + 6, (9, 0, 0)), (50, (-2, 0, 0)), (64, Z)]),
    'neck': dict(rot=[(0, Z), (18, (2, 0, 0)), (23, (-3, 0, 0)), (H, (4, 0, 0)), (44, Z), (64, Z)]),
    'head': dict(rot=[(0, Z), (9, (5, 0, 0)), (18, (5, 0, 0)), (23, (-10, 0, 0)), (H, (5, 0, 0)), (32, (4, 0, 10)), (37, (4, 0, -9)), (46, Z), (64, Z)]),
    'jaw': dict(rot=[(0, Z), (9, (-6, 0, 0)), (18, (-6, 0, 0)), (23, (31, 0, 0)), (H - 2, (30, 0, 0)), (H, (-7, 0, 0)), (40, (-6, 0, 0)), (64, Z)], loc=[(0, Z), (18, Z), (24, (0, -.05, 0)), (H + 3, (0, -.03, 0)), (40, Z), (64, Z)]),
    **{b: dict(rot=[(0, Z), (9, (3, 0, 0)), (18, (-4, 0, 6 if i < 3 else -8)), (23, (6, 0, -4)), (H, (-7, 0, 0)), (40, (2, 0, 0)), (64, Z)]) for i, b in enumerate(m.tail)},
    'pec1.L': dict(rot=[(0, Z), (9, (0, -9, 0)), (18, (0, -9, 0)), (23, (0, 34, 10)), (H, (0, 6, 14)), (40, (0, -6, 0)), (64, Z)]), 'pec1.R': dict(rot=[(0, Z), (9, (0, 9, 0)), (18, (0, 9, 0)), (23, (0, -34, -10)), (H, (0, -6, -14)), (40, (0, 6, 0)), (64, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 4, 0), (H, 1), (H + 5, 1.1), (H + 9, 0), (64, 0)]),
    'fx_wave': dict(scale=[(0, 0), (H, 0), (H + 8, 1), (H + 16, 1.5), (H + 21, 0), (64, 0)], rot=[(0, Z), (64, (0, 0, 60))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, 1), (H + 10, 1.4), (H + 14, 0), (64, 0)], loc=[(0, Z), (H, Z), (H + 14, (0, 0, -.35)), (64, (0, 0, -.35))]),
}, cycles=2, gain=[(0, 1), (9, .15), (18, .15), (34, .6), (48, 1), (64, 1)], extra=(H,), hit=H)
guard(m, 60, turn=16, roll=26, R=1.15, at=(0, -.55, .75), curl=8, rot=(-24, 0), lift=.14)        # it sets itself up on edge: a shield of skin
rise(m, 62, z=1.8, back=.4)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=36, pitch=38)
