"""relic_dino, Crushing Advance: nothing that stands in the way holds. A horned one breaks through the great stone shield that was laid over him: its two halves tip up like a shell that opens, and between them glows old amber.
rise: the whole shield comes up out of the card, bulges and bursts; idle: he breathes and weighs his horns; work: he ducks under and rams, the halves are thrown wide and fall to again.
    /opt/blender-venv/bin/python blender/props/relic_dino.py [try]"""
from deep import *
from dino import (AMBER, BARK, CHESTNUT, CREAM, HORN, HORN2, SAND, TAWNY, UMBER, BRICK, PALE, Body, Dino, Ell, Hide, Limb, V, _only, amber, claw, coat, outward, shield, skin, two, unit)

BARK, CHESTNUT, TAWNY = coat('#57200f', '#9c3c1c', '#c8713a', '#e8b880')
S, C0, TURN = .43, A(0, -1.05, 1.52), 76.                       # size against the grown animal, the middle of his neck, the way he looks: to the right and a little to his owner
q = lambda *p: tuple((A(*p) - C0) * S)
r = lambda *v: [tuple(np.array(x) * S) if np.ndim(x) else x * S for x in v]


class Relic(Prop, Dino):
    pass


p = Relic('relic_dino', 'Crushing Advance')
p.bone('root', (0, 0, 0), (0, 0, .3))
p.bone('body', (0, 0, 0), (0, -.10, .02), 'root')
p.bone('neck', q(0, -1.05, 1.52), q(0, -1.42, 1.72), 'body')
p.bone('head', q(0, -1.42, 1.72), q(0, -2.40, 1.45), 'neck')
p.bone('jaw', q(0, -1.60, 1.40), q(0, -2.50, 1.05), 'head')

# ---- the animal: head, neck and the hump of the shoulders, which goes down into the ground behind the wall
shape = Limb([q(0, -1.50, 1.76), q(0, -1.12, 1.64), q(0, -.78, 1.28), q(0, -.62, .75), q(0, -.62, .20), q(0, -.62, -.30)], r((.35, .30, .32), (.40, .36, .40), (.48, .44, .46), (.56, .52, .52), (.62, .60, .60), (.60, .60, .60)), k=.08, bones=['neck', 'body'])
upper = Limb([q(0, -1.45, 1.76), q(0, -1.82, 1.66), q(0, -2.16, 1.50), q(0, -2.44, 1.33), q(0, -2.66, 1.12), q(0, -2.72, .98)], r((.33, .28, .30), (.29, .26, .24), (.20, .225, .17), (.125, .185, .13), (.062, .110, .08), (.022, .05, .03)), k=.05, bones=['head'], up=(0, -.45, .9))
brow = Limb([q(.16, -2.04, 1.86), q(.285, -1.88, 1.89), q(.31, -1.66, 1.88)], r(.07, .100, .085), k=.03, bones=['head'])
cheek = Limb([q(.20, -1.75, 1.52), q(.34, -1.58, 1.42), q(.43, -1.46, 1.32)], r(.14, .13, .07), k=.05, bones=['head'])
nosb = Ell(q(0, -2.33, 1.58), tuple(S * x for x in (.085, .14, .08)), rot=(28, 0, 0), k=.03, bones=['head'])
gape = Limb([q(0, -1.72, 1.36), q(0, -2.05, 1.255), q(0, -2.40, 1.115), q(0, -2.66, .98)], r((.24, .035, .10), (.20, .035, .10), (.14, .03, .10), (.08, .02, .06)), k=.010, bones=['head'], cut=True, up=(0, -.35, .94))
socket = Ell(q(.285, -1.90, 1.74), tuple(S * x for x in (.07, .10, .055)), rot=(20, 0, 0), k=.012, bones=['head'], cut=True)
cut = lambda x: (A(*q(0, -1.34, 1.7)) - x) @ unit(V(0, 1, -.35))
parts = skin(Body(shape, upper, nosb, *two(brow, cheek), *two(socket), gape), .080, [(.037, (-.4, -.9, -.4), (.4, -.10, .5), lambda x: cut(x) + .02)], tau=.03, rigid=[('head', lambda x: smoothstep(cut(x), -.04, .06))])
parts = [_only(g, np.array([g.v[list(f), 2].min() > -.62 for f in g.f])) for g in parts]      # what lies deep in the ground nobody sees
jaw = Limb([q(0, -1.56, 1.40), q(0, -1.90, 1.25), q(0, -2.25, 1.10), q(0, -2.52, .99)], r((.21, .10, .16), (.165, .055, .13), (.105, .045, .10), (.03, .03, .04)), k=.02, bones=['jaw'], up=(0, -.3, .95))
jparts = skin(Body(jaw), .040, tau=.03)
at_nose = A(*q(0, -2.52, 1.2))


def hide(t):
    w = t.w.astype(float); at = smoothstep(cut(w), -.03, .04).astype(np.float32); x = np.stack([np.abs(t.wx), t.wy, t.wz], 1)
    n = np.clip(.5 + .5 * t.n[:, 2], 0, 1)
    t.paint(t.ramp(n + t.noise(.12, 3, 2, 'w') * .06, [(0, CREAM), (.22, SAND), (.42, TAWNY), (.62, CHESTNUT), (1, BARK)]))
    mid, rim, k = t.cells(.055, 4, 'w', .5)
    t.shade(.38, 1 - smoothstep(rim, .03, .24), '#3a120a').raise_(.002, smoothstep(rim, 0, .7)).light(.12, smoothstep(k, .6, 1), SAND)
    beak = smoothstep(-t.wy + (A(*q(0, 0, 1.3))[2] - t.wz) * .5, .565, .580) * at
    t.paint(t.ramp(t.wz, [(-.22, HORN2), (-.12, '#7a573c'), (0, HORN)]), beak)
    e = np.linalg.norm((x - A(*q(.285, -1.90, 1.74)).astype(np.float32)) / np.array([.034, .046, .026], np.float32), axis=1)
    t.paint('#1a0805', (1 - smoothstep(e, .95, 1.35)) * at)
    t.shade(.85, (1 - smoothstep(np.linalg.norm(x - A(*q(.13, -2.38, 1.42)).astype(np.float32), axis=1), .010, .022)), '#120604')
    for c, a in ((q(.215, -1.74, 1.93), .062), (q(0, -2.33, 1.62), .042)):
        t.shade(.55, (1 - smoothstep(np.linalg.norm(x - A(*c).astype(np.float32), axis=1), a * .85, a * 1.3)) * at, '#3a120a')


p.hide(parts, hide)
p.hide(jparts, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, CREAM), (0, SAND), (.5, '#4a1c18'), (1, '#4a1c18')])).paint(HORN, smoothstep(-t.wy, .560, .575)))
p.add(ball((.028, .043, .023), 8, 5).rot(20, 0, 0).move(*(A(*q(.285, -1.90, 1.74)) + (-.008, 0, 0))).use('gem').surface('smooth').paint('#ffb12a').brush(lambda t: t.paint('#ffb12a').paint('#160604', smoothstep(-np.abs(t.y), -.009, -.005))), 'head', mirror=True)

# the frill: panes of old amber between dark ribs, a crown of horn points round it
W = 9


def rim(a):
    k = (a + 90) % 360 - 90
    R = 1.10 - .38 * (smoothstep(-k, 5, 80) + smoothstep(k, 185, 260))
    return S * R * (1 + (.15 * abs(math.sin(math.radians((k + 8) / 196 * 180 * W))) ** 1.4 if -8 < k < 188 else 0))


frill = shield(q(0, -1.30, 2.02), (0, -.62, .78), rim, lambda u, a: S * (-.30 * u ** 2 + .16 * u ** 3 + .05 * u ** 2 * math.cos(math.radians(2 * a))), .042, 4, 54)


def pane(t):
    u, a = np.hypot(t.x, t.y) / (S * 1.10), (np.degrees(np.arctan2(t.y, t.x)) + 90) % 360 - 90
    pn = np.abs(((a + 8) / 196 * W) % 1 - .5) * 2                      # 1 between two points of the rim
    amber(t, np.abs(np.sin(np.pi * np.clip((u - .16) / .84, 0, 1))) ** .7 * (1 - .5 * pn ** 3), t.x, t.y, .32, 4, None, 0, AMBER)
    t.paint(UMBER, smoothstep(pn, .72, .88) * smoothstep(u, .25, .40) * .95).paint(BRICK, t.band(u, .80, .045, .02)).paint(CREAM, smoothstep(u, .90, .94)).shade(.45, t.band(u, .895, .02, .02), '#3a120a')


p.add(frill.use('gem').brush(pane), 'head')
BONE = ('#4a2a1a', '#c09a68', '#fff3d6')
p.add(claw([q(.205, -1.70, 1.92), q(.275, -1.88, 2.18), q(.36, -2.26, 2.46), q(.40, -2.72, 2.60), q(.40, -3.20, 2.62)], r(.135, .122, .092, .050, .006), BONE, 8, 3), 'head', mirror=True)
p.add(claw([q(0, -2.30, 1.56), q(0, -2.42, 1.80), q(0, -2.60, 2.02)], r(.095, .070, .006), BONE, 8, 3), 'head')

# ---- the shield: a round stone, broken in two. x is measured from the middle outwards, each half turns on its outer rim
RAD, THICK, HINGE = .66, .13, .60
CRACK = [(.05, -1.0), (.13, -.74), (.05, -.50), (.17, -.27), (.11, 0.), (.20, .22), (.07, .46), (.14, .72), (.04, 1.0)]            # the break: how far from the middle, how far along (parts of the radius)


def half(sg, seed):
    name = 'half' + ('.L' if sg > 0 else '.R'); p.bone(name, (sg * HINGE, 0, .02), (sg * HINGE, 0, .32), 'root')
    e = [(sg * RAD * a * (1 if sg > 0 else .8) + (0 if sg > 0 else .02), RAD * b * math.sqrt(1 - (a * .9) ** 2)) for a, b in CRACK]; a0 = math.atan2(e[-1][1], sg * e[-1][0]); arc = [(sg * RAD * math.cos(a), RAD * math.sin(a)) for a in np.linspace(a0, -a0, 13)[1:-1]]
    out = np.array(e + arc); n = len(out); inner = np.array([0.] * len(e) + [1.] * len(arc)); dome = lambda x, y: .10 * (1 - (x * x + y * y) / RAD ** 2)
    m, V_, F, Q = out.mean(0), [], [], []
    for z, k in ((0, .93), (.03, 1.), (THICK - .03, 1.), (THICK, .94), (THICK, .62), (THICK, .30)):       # from the foot over the soft edge to the middle of the top
        for x, y in m + (out - m) * k: V_.append((x, y, z + (dome(x, y) if z >= THICK - .03 else 0))); Q.append((x, y, z))
    for a in range(5): F += [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for i in range(n)]
    V_.append((*m, THICK + dome(*m))); Q.append((*m, THICK)); F += [(5 * n + i, 5 * n + (i + 1) % n, 6 * n) for i in range(n)]; V_.append((*m, 0)); Q.append((*m, 0)); F += [((i + 1) % n, i, 6 * n + 1) for i in range(n)]
    g = outward(Geo(np.array(V_, float), F, sharp=50)); g.p0 = np.array(Q, float); g.dense = 1.2; line = np.array(e)

    def stone(t):
        d = np.full(len(t.x), 9., np.float32)
        for a_, b_ in zip(line[:-1], line[1:]):
            v = b_ - a_; k = np.clip(((t.x - a_[0]) * v[0] + (t.y - a_[1]) * v[1]) / (v @ v), 0, 1); d = np.minimum(d, np.hypot(t.x - a_[0] - k * v[0], t.y - a_[1] - k * v[1]))
        u = np.hypot(t.x, t.y) / RAD
        t.paint(t.ramp(t.noise(.30, seed, 3, 'w') * .5 + .5, [(0, '#4c3a30'), (.5, '#75594a'), (1, '#927460')])).shade(.40, smoothstep(t.noise(.08, seed + 2, 3, 'w'), .15, .8), '#2a1a14')
        up = smoothstep(t.n[:, 2], .3, .8)
        t.paint('#c99a52', t.band(u, .86, .050, .012) * up).light(.4, t.band(u, .875, .016, .01) * up, CREAM).shade(.6, (t.band(u, .80, .012, .01) + t.band(u, .92, .012, .01)) * up, '#1c0e0a').raise_(.006, t.band(u, .86, .050, .02) * up)      # a ring of old bronze
        c = t.cells(.24, seed + 5, 'w', .7)[1]; t.shade(.55, (1 - smoothstep(c, .01, .06)) * (u < .78), '#1c0e0a').shade(.45, 1 - smoothstep(t.wz, 0, .10), '#22120c')
        hot = 1 - smoothstep(d + t.noise(.06, 3, 2, 'w') * .02, .010, .075); t.paint(t.ramp(d, [(.0, '#ffd070'), (.020, '#ff9a24'), (.045, '#c2480e'), (.08, '#4a1a0c')]), hot)
    p.add(g.paint('#ffffff').use('skin').brush(stone), name)
    V_, Q = [], []                                                 # the amber in the break
    for i, (x, y) in enumerate(e):
        for w, a in ((.010, -.012), (.045, -.022), (.085, -.022), (THICK - .012, -.012), (THICK - .03, .05), (.03, .05)): V_.append((x + sg * a, y * .95, w + dome(x, y) * w / THICK)); Q.append((i / (len(e) - 1), w / THICK, 0))
    g = outward(Geo(np.array(V_, float), [(6 * i + j, 6 * i + (j + 1) % 6, 6 * i + 6 + (j + 1) % 6, 6 * i + 6 + j) for i in range(len(e) - 1) for j in range(6)] + [tuple(range(5, -1, -1)), tuple(range(6 * len(e) - 6, 6 * len(e)))], sharp=180))
    g.p0 = np.array(Q); p.add(g.paint('#ffb43c').use('glow:#ff9a28').surface('smooth').brush(lambda t: t.paint(t.ramp(t.y, [(0, '#e8601a'), (.45, '#ffb43c'), (1, '#ffe6a0')]))), name)


half(1, 3)
half(-1, 8)
p.bone('light', (0, 0, .012), (0, 0, .3), 'root')
p.add(lathe([(.44, .010), (.32, .020), (.16, .026), (0, .028)], 20, 1, sharp=180).paint('#ff9a28').use('glow:#ff9a28').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy), [(0, '#ffe6a0'), (.16, '#ffb43c'), (.30, '#d84c0c'), (.44, '#4a1404')]))), 'light')

# ================================================================ motion
Z = (0, 0, 0)


def pose(go=0., up=0., nod=0., side=0., jaw_=0., tilt=0., open_=0., size=1., sink=0., light=1.):
    """go: metres forward, up: metres higher; open_: how far the halves are tipped up beyond their rest (degrees); sink: how deep the shield still lies in the card."""
    c, s_ = math.cos(math.radians(TURN)), math.sin(math.radians(TURN))
    return {'body': dict(rot=(0, 0, TURN), loc=(-.21 + go * s_, .02 - go * c, .485 + up), scale=max(size, 1e-3)), 'neck': dict(rot=(-6 + nod * .4, 0, side * .4)), 'head': dict(rot=(-13 + nod * .6, tilt, side * .6)), 'jaw': dict(rot=(8 + jaw_, 0, 0)),
            'half.L': dict(rot=(0, max(20 + open_, 0), 0), loc=(0, 0, -sink)), 'half.R': dict(rot=(0, -max(40 + open_, 0), 0), loc=(0, 0, -sink)), 'light': dict(scale=max(light, 1e-3))}


K = {}
for f in range(0, 121, 4):
    w = 2 * math.pi * f / 120
    K[f] = pose(go=.015 * math.sin(w), up=.016 * math.sin(w - .6), nod=4 * math.sin(w - .8), side=7 * math.sin(w + .4), tilt=5 * math.sin(w), jaw_=4 * math.sin(w - 1), open_=2 * math.sin(w - .6), light=1 + .04 * math.sin(w))
p.clip('idle', 120, K, loop=True)
start = K[0]


def meet(k, w):
    out = {}
    for b in start:
        out[b] = {}
        for n in ('rot', 'loc', 'scale'):
            d = {'rot': Z, 'loc': Z, 'scale': 1.}[n]; a, c = k.get(b, {}).get(n, d), start[b].get(n, d)
            out[b][n] = a * (1 - w) + c * w if np.isscalar(a) and np.isscalar(c) else tuple(np.broadcast_to(np.asarray(a, float), 3) * (1 - w) + np.broadcast_to(np.asarray(c, float), 3) * w)
    return out


p.clip('rise', 18, {f: meet(pose(sink=key(f, (0, .30), (6, 0), (18, 0)), open_=key(f, (0, -40), (8, -40), (12, 22), (18, 0)), go=key(f, (0, -.10), (8, -.10), (12, .05), (18, 0)), up=key(f, (0, -1.25), (7, -1.05), (12, .10), (18, 0)), size=key(f, (0, .5), (8, .8), (12, 1.0), (18, 1)),
                                 nod=key(f, (0, -20), (8, -20), (13, -16), (18, 0)), jaw_=key(f, (0, -8), (9, -8), (13, 16), (18, 0)), light=key(f, (0, .02), (8, .6), (12, 1.25), (18, 1))), key(f, (0, 0), (13, 0), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: meet(pose(go=key(f, (0, 0), (6, -.10), (10, .15), (13, .13), (24, 0)), up=key(f, (0, 0), (6, -.17), (10, .06), (24, 0)), nod=key(f, (0, 0), (6, 24), (9, 16), (11, -18), (15, -12), (24, 0)), jaw_=key(f, (0, 0), (6, -8), (11, 16), (24, 0)),
                                 open_=key(f, (0, 0), (6, -14), (8, -10), (11, 32), (15, 24), (21, -2), (24, 0)), tilt=key(f, (0, 0), (11, 6), (24, 0)), light=key(f, (0, 1), (6, .8), (11, 1.2), (24, 1))), max(key(f, (0, 1), (3, 0), (24, 0)), key(f, (0, 0), (20, 0), (24, 1)))) for f in range(25)}, hit=10)

if __name__ == '__main__':
    p.done(512, [('rise', .33), ('idle', 0.), ('work', .20), ('work', .36)], (90, 118 / 420), (0, 0, .50), 1.05, ao_dist=.2, box=.72)
