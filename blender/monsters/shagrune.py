"""Shagrune, Carpet of the Reef: the tasselled wobbegong, a trap. Flat, dark and broad as a piece of reef, a net of night blues and living coral all over it, a few coral lights in the fringe, a fringe of skin like weed around the head;
and then the reef opens, and it is one enormous mouth."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1d3f6c', '#0a1730', '#3f78ac')
GOLD, SAND, TEAL, RUST = '#4f97cc', '#a9d6ee', '#1c7f8c', '#e0603c'

hull = Hull([(-1.42, .62, .62, .15, .12, 2.8), (-1.10, .62, .80, .21, .155, 2.7), (-.70, .62, .83, .27, .165, 2.6), (-.28, .62, .70, .29, .16, 2.4), (.10, .62, .49, .25, .145, 2.2), (.50, .635, .31, .19, .125, 2),
             (.95, .66, .165, .13, .095, 2), (1.45, .69, .075, .07, .06, 2)], nose=.24)
m = Shark('shagrune', 'Shagrune, Carpet of the Reef', hull, [-.52, -.20, .12, .46, .80, 1.12, 1.45], jaw=dict(y0=-1.37, y1=-.62, w=.70, p=2.7, fade=.42),
          type='Wobbegong', level=3, atk=900, defense=2100, accent='#ff6a3a', range='melee', reach=3.2,
          lore='The reef has a rug before its door. Guests are asked to wipe their feet, and there is always one who does.')
m.style = dict(yaw=5, tail=12, curve=29, droop=-1.5, lag=.6, gape=54, rear=14, lift=.34, fins=dict(pec1=1.6, pec2=2.2), eyes='slit')


def net(t, m=1.):
    """The coat of the wobbegong: dark saddles edged with pale dots, between them a net of gold on brown, and patches where coral has settled on it."""
    x, y = t.wx, t.wy
    warp = t.noise(.22, 3, 2, on='w')
    t.paint('#0c1a36', m)
    big, rim, k = t.cells(.105, 5, on=(x + warp * .05, y + warp * .04, t.wz), jitter=.75)
    t.paint(t.pick(k, ['#1a4070', '#235588', '#143058', '#2f6ba0']), smoothstep(rim, .10, .22) * m)
    t.light(.45, np.exp(-(big / .30) ** 2) * m, SAND)
    s_ = np.sin(y * 11.5 + 1.1 + 1.3 * warp + .9 * np.abs(x))        # the saddles
    dark = smoothstep(s_, .18, .34) * m
    t.paint('#081228', dark * .92)
    d, _, h = t.cells(.052, 8, on=(x, y, t.wz), jitter=.6)
    t.paint(SAND, t.soft((.30 - d) * .052) * np.exp(-((s_ - .22) / .16) ** 2) * m)
    t.paint(GOLD, t.soft((.20 - d) * .052) * (h > .55) * smoothstep(s_, .5, .7) * m)
    a, e, c = t.cells(.20, 12, on=(x + warp * .08, y, t.wz), jitter=.8)     # living coral: flat crusts with a pale growing edge and small open cups
    e = .46 - a + .10 * t.noise(.05, 14, 2, on='w')            # round, with lobed edges
    on = (c > .66) * m
    crust = smoothstep(e, -.01, .02) * on
    t.shade(.6, smoothstep(e, -.12, 0) * on * (1 - crust), '#050b1a')
    t.paint(t.pick((c * 17.3) % 1, [TEAL, '#3a4f9c', '#2392a0', RUST, '#5a58ac']), crust * .92)
    p, _, _ = t.cells(.036, 15, on=(x, y, t.wz), jitter=.35)
    t.shade(.55, np.exp(-(p / .22) ** 2) * crust, '#0c1414').light(.40, np.exp(-((p - .36) / .09) ** 2) * crust, SAND)
    t.light(.55, np.exp(-((e - .04) / .035) ** 2) * crust, SAND).raise_(.012, crust).raise_(.004, smoothstep(rim, .05, .25) * m)


skin = coat(line=lambda y: -.34, wobble=.05, every=.2, pattern=lambda t, back: net(t, back), water=0, belly='#7fa2bd', mark=dict(at=(0, -.30), size=.40, colour='#b4dcf2'), eyes=(*hull.at(-.80, .74)[0], .040), hem='#081228',
            after=lambda t, back: slits(t))


def slits(t):
    """Five gills on the shoulder, and the breathing hole behind the eye."""
    x = np.abs(t.wx)
    for i in range(5):
        d = np.abs(t.y - (-.42 + i * .056) - (x - .60) * .45)
        w = np.sqrt(np.clip(1 - ((x - .60) / .105) ** 2, 0, 1)) * (t.n[:, 2] > 0)
        t.light(.3, np.exp(-((d - .012) / .012) ** 2) * w, SAND)
        cut = t.soft(.012 * w - d) * (w > .05)
        t.paint('#0c0606', cut).raise_(-.012, cut)
        t.paint(RUST, t.soft(.005 * w - d) * (w > .15))
    q = np.hypot((x - .50) / .062, (t.y + .66) / .030)
    t.paint(INK, t.soft((1 - q) * .03) * (t.n[:, 2] > 0)).light(.45, np.exp(-((q - 1.35) / .22) ** 2) * (t.n[:, 2] > 0), SAND)


def gullet(t):
    """Pale lips, then nothing but dark."""
    t.paint(t.ramp(t.z, [(0, '#1a2c50'), (.06, '#6a2c48'), (.22, '#5e1c34'), (.50, '#220a1c'), (1, '#05030a')]))
    t.shade(.45, t.stripes(t.z, .10, .35, soft=.012) * smoothstep(.8 - t.z, 0, .2) * smoothstep(t.z, .08, .2), '#160408')


m.body(skin, fine=.034, coarse=.06, cols=80, up=.13, down=.07, head=-.35, inset=.03, chin=.03, throat=.55, mouth=gullet)
coat_ = m.skin_.art


def lips(t):
    """Dark lips: until it opens nobody sees where the reef ends and the mouth begins."""
    coat_(t)
    q = np.exp(-((m._r(t.wx, np.minimum(t.wy, -.62)) - 1.) / .09) ** 2) * (t.x < -.02) * (t.wy < -.58)
    t.paint('#12294c', np.clip(q * 1.4, 0, 1))


m.skin_.brush(lips)
m.gums(.020, cut=.10, colour='#7a3048')
m.teeth((26, 24), (.150, .135), wide=.34, thick=.34, hook=.30, lean=.10, sizes=(1., .6, .85, .5))
m.eye(-.80, .74, .046, sink=.62, brow=14, look=(0, -.3, .35), lid=66)


# the fringe: one sheet of skin around the head, cut into thin tongues like weed, longest at the corners of the mouth
TIPS = []


def frill(count, long, drop, z, seed):
    r = np.random.RandomState(seed)
    ys = hull.rings(.02, .02, 9)
    ys = ys[ys < -.42]
    edge = np.vstack([[0, hull.y0 - .002, .62], [hull.pos(y, z) for y in ys]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1))])
    way = lambda u: A(math.copysign(1, u), 1, 1) * A(*[np.interp(abs(u) * d[-1], d, edge[:, k]) for k in range(3)])
    V, O, F = [], [], []
    R_, W = 9, 5
    for i in range(count):
        u0 = (2 * (i + .5) / count - 1) * .97
        c = way(u0)
        T = way(u0 + .01) - way(u0 - .01)
        T /= np.linalg.norm(T)
        n = np.cross(T, A(0, 0, 1))
        n /= np.linalg.norm(n)
        n = n if n @ (c - A(0, -.75, .62)) > 0 else -n
        half = d[-1] / count * 1.25
        L = long * (1.0, .52, .80, .42)[i % 4] * r.uniform(.85, 1.15) * (.50 + .50 * float(smoothstep(abs(u0), .08, .45))) * (1 - .45 * abs(u0) ** 4)
        sway, lift = r.uniform(-.45, .45), r.uniform(-.25, .30)
        base = len(V)
        for side in (1, -1):
            for a in range(R_):
                q = a / (R_ - 1)
                for b in range(W):
                    s_ = 2 * b / (W - 1) - 1
                    w = half * ((1 - q) ** .75 * (.62 + .38 * abs(math.cos(math.pi * 1.5 * q))) + .02)          # narrow, with a waist, to a point
                    p = c + n * (L * q - .05) + T * (s_ * w + sway * L * q * q)
                    p[2] += -drop * L * q ** 1.6 + lift * L * q + .035 * math.sin(5 * q + 1.7 * i) * q + side * (.013 * (1 - q) + .004) * (1 - .6 * s_ * s_)
                    V.append(p)
                    O.append((q, s_, i / count))
        TIPS.append((V[base + (R_ - 1) * W + W // 2] + V[base + (2 * R_ - 1) * W + W // 2]) / 2)
        f = lambda sd, a, b: base + sd * R_ * W + a * W + b
        for a in range(R_ - 1):
            for b in range(W - 1):
                F.append((f(0, a, b), f(0, a, b + 1), f(0, a + 1, b + 1), f(0, a + 1, b)))
                F.append((f(1, a, b), f(1, a + 1, b), f(1, a + 1, b + 1), f(1, a, b + 1)))
            F.append((f(0, a, 0), f(0, a + 1, 0), f(1, a + 1, 0), f(1, a, 0)))
            F.append((f(0, a, W - 1), f(1, a, W - 1), f(1, a + 1, W - 1), f(0, a + 1, W - 1)))
        for b in range(W - 1):
            F.append((f(0, R_ - 1, b), f(0, R_ - 1, b + 1), f(1, R_ - 1, b + 1), f(1, R_ - 1, b)))
        if i:           # joined at the root, hidden in the body
            k = base - 2 * R_ * W
            F.append((k + W - 1, base, base + R_ * W, k + R_ * W + W - 1))
    V = np.array(V)
    g = Geo(V, F, sharp=180)
    q = F[0]
    if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])[2] < 0:
        g.f = [x[::-1] for x in g.f]
    g.p0 = np.array(O)
    return g


def weed(t):
    q = t.x + t.noise(.05, 4, 2, on='w') * .10
    t.paint(t.ramp(q, [(0, '#0a1730'), (.35, '#1d4474'), (.70, '#2f6a9e'), (1, '#8cc4e4')]))
    t.shade(.5, np.exp(-(t.y / .16) ** 2) * smoothstep(t.x, .05, .3) * smoothstep(-t.x, -.85, -.5), '#0a1730')
    n_ = np.round(t.z * 58)
    t.paint('#ff7a4a', smoothstep(t.x, .72, .84) * np.isin(n_, (4, 12, 20, 36, 44, 52)))        # the lights sit at the ends of these
    d, _, k = t.cells(.05, 6, on='w', jitter=.6)
    t.paint(TEAL, t.soft((.34 - d) * .05) * (k > .6) * (t.x < .7)).shade(.4, t.hollow, '#050b1a')


m.ride(frill(58, .40, .42, -.10, 3).use('skin').surface('smooth').paint('#1d4474').brush(weed))
for p in [TIPS[i] for i in (4, 12, 20, 36, 44, 52)]:            # the lure: a few small coral lights at the ends of the weed
    m.ride(ball((.011, .011, .013), 10, 6).move(*p).paint('#ff8a5a').use('glow:#ff6a3a'))


def spot(t, e):
    net(t, smoothstep(t.n[:, 2], -.25, .0) if np.ptp(t.wx) > .3 else 1.)
    t.light(.35, smoothstep(e, .86, .96), SAND)


pec = m.finbones('pec', [(.62, -.28, .60), (.95, -.04, .56), (1.20, .20, .53)], 'chest')
m.fin('pec', [(.52, -.42, .61), (.88, -.36, .575), (1.18, -.14, .545), (1.31, .12, .525)], [(.42, .14, .61), (.72, .32, .575), (1.0, .40, .545), (1.21, .34, .525)], .075, finish_fin(top='#1d3f6c', under='#9db9cc', pattern=spot), pec, mirror=True, chord=13)
m.fin('pelv', [(.24, .26, .61), (.44, .32, .58), (.58, .46, .55)], [(.18, .62, .62), (.36, .68, .59), (.53, .64, .55)], .05, finish_fin(top='#1d3f6c', under='#9db9cc', pattern=spot), mirror=True)
fin = finish_fin(top='#1d3f6c', pattern=spot)
m.fin('dors', [(0, .42, .80), (0, .54, .97), (0, .69, 1.07)], [(0, .74, .76), (0, .74, .90), (0, .80, 1.05)], .055, fin)
m.fin('dors2', [(0, .82, .78), (0, .93, .91), (0, 1.06, .99)], [(0, 1.10, .74), (0, 1.10, .85), (0, 1.15, .97)], .045, fin)
fl = [m.bone('flukeU', (0, 1.38, .72), (0, 1.76, .84), m.tail[-1]), m.bone('flukeL', (0, 1.38, .67), (0, 1.55, .58), m.tail[-1])]
m.fin('fluke', [(0, 1.44, .53), (0, 1.32, .60), (0, 1.22, .69), (0, 1.38, .80), (0, 1.62, .89), (0, 1.90, .95)], [(0, 1.52, .53), (0, 1.54, .61), (0, 1.60, .67), (0, 1.70, .73), (0, 1.84, .79), (0, 1.95, .89)],
      .065, finish_fin(top='#1d3f6c', both_ends=True, pattern=spot), fl, both_ends=True, spread=.40)
m.style['soft'] = [('flukeU', 4.2, 12), ('flukeL', 4.0, 6)]
m.style['hold'] = {'head': (-19, 0, 0), 'neck': (-10, 0, 0)}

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
    'head': dict(rot=[(0, Z), (9, (22, 0, 0)), (18, (22, 0, 0)), (23, (-10, 0, 0)), (H, (10, 0, 0)), (32, (9, 0, 10)), (37, (9, 0, -9)), (46, Z), (64, Z)]),
    'jaw': dict(rot=[(0, Z), (9, (-52, 0, 0)), (18, (-52, 0, 0)), (23, (16, 0, 0)), (H - 2, (16, 0, 0)), (H, (-46, 0, 0)), (40, (-44, 0, 0)), (64, Z)], loc=[(0, Z), (18, Z), (24, (0, -.05, 0)), (H + 3, (0, -.03, 0)), (40, Z), (64, Z)]),
    **{b: dict(rot=[(0, Z), (9, (3, 0, 0)), (18, (-4, 0, 6 if i < 3 else -8)), (23, (6, 0, -4)), (H, (-7, 0, 0)), (40, (2, 0, 0)), (64, Z)]) for i, b in enumerate(m.tail)},
    'pec1.L': dict(rot=[(0, Z), (9, (0, -9, 0)), (18, (0, -9, 0)), (23, (0, 34, 10)), (H, (0, 6, 14)), (40, (0, -6, 0)), (64, Z)]), 'pec1.R': dict(rot=[(0, Z), (9, (0, 9, 0)), (18, (0, 9, 0)), (23, (0, -34, -10)), (H, (0, -6, -14)), (40, (0, 6, 0)), (64, Z)]),
    'fx_bite': dict(scale=[(0, 0), (H - 4, 0), (H, 1), (H + 5, 1.1), (H + 9, 0), (64, 0)]),
    'fx_wave': dict(scale=[(0, 0), (H, 0), (H + 8, 1), (H + 16, 1.5), (H + 21, 0), (64, 0)], rot=[(0, Z), (64, (0, 0, 60))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, 1), (H + 10, 1.4), (H + 14, 0), (64, 0)], loc=[(0, Z), (H, Z), (H + 14, (0, 0, -.35)), (64, (0, 0, -.35))]),
}, cycles=2, gain=[(0, 1), (9, .15), (18, .15), (34, .6), (48, 1), (64, 1)], extra=(H,), hit=H)
guard(m, 60, turn=16, roll=26, R=1.15, at=(0, -.55, .75), curl=8, rot=(-24, 0), lift=.14)        # it sets itself up on edge: a shield of skin
rise(m, 62, z=1.8, back=.4)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=34, pitch=27, fill=.88)
