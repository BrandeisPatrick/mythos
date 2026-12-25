"""Tholodon, the Round Temple: a tholos and nothing else. Three round steps, twelve fluted columns, a roof of marble tiles with a crown of gold; and in the middle, behind the columns, a light that burns
in a cage of bronze. No legs, no face: it threatens with its weight and its light. When it defends, twelve gates of bronze close between the columns."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from forge import _stitch as stitch

m = Beast('tholodon', 'Tholodon, the Wandering Temple', role='small', attribute='EARTH', type='Rock', level=3, atk=1000, defense=2100, accent='#ffd76a', range='melee', reach=2.8,
          lore='Every spring it stands on another hill, and nobody has ever seen it arrive. The steps are always swept, the door is never locked, and the light inside has not gone out once. The pilgrims only wonder who it is burning for.')
N, RC, FL, CH = 12, .84, .42, 1.42                                              # columns, their ring, height of the floor, height of a column
TOP = FL + CH
b = m.bone
b('root', (0, 0, 0), (0, 0, .2)); b('base', (0, 0, 0), (0, 0, .3), 'root'); b('light', (0, 0, FL), (0, 0, FL + .6), 'base'); b('roof', (0, 0, TOP), (0, 0, TOP + .5), 'base')
AN = [2 * pi * (i + .5) / N for i in range(N)]
WARM = [(0, '#fff0b4'), (.5, '#ffc550'), (1, '#d9861a')]

# ---------------------------------------------------------------- the steps
base = lathe([(0, 0), (1.27, 0), (1.30, .02), (1.30, .13), (1.285, .145), (1.17, .15), (1.17, .265), (1.155, .28), (1.04, .285), (1.04, .405), (1.025, FL), (0, FL)], 64, 1, 40)
base.p0 = base.v.copy()


def steps(t):
    r = np.hypot(t.x, t.y); a = (np.arctan2(t.x, -t.y) / (2 * pi)) % 1
    marble(t, -.25, .55, 63, .8, cut=.10)
    side = 1 - sst(t.n[:, 2], .4, .7)
    frieze(t, 0, t.z, .345, .080, 'key', (a, 2 * pi * 1.04), side * (r > 1.0))
    lay = (t.z > .147) * .5 + (t.z > .282) * .25
    w = 2 * pi * r / 20
    ln = t.soft(.007 - np.abs(((a * 20 + lay + .5) % 1) - .5) * w) * (r > 1.0) * (1 - side * (t.z > .285))
    t.shade(.75, ln, '#5d5478').raise_(-.010, ln)
    for z in (.138, .273):                                                        # worn edges, lighter
        t.light(.35, t.soft(.016 - np.abs(t.z - z)) * side, '#ffffff')
    up = sst(t.n[:, 2], .4, .7)
    t.shade(.55, up * t.soft(.05 - np.abs(r - 1.05), .04) * (t.z < .3), '#6f5f94'); t.shade(.55, up * t.soft(.05 - np.abs(r - 1.18), .04) * (t.z < .2), '#6f5f94')
    # the light falls out over the floor between the columns
    ray = sst(cos(a * 2 * pi * N), -.35, .55)
    fl = up * (t.z > .40)
    t.paint(t.ramp((r - .5) / .5, WARM), fl * np.clip(1 - (r - .50) / .52, 0, 1) * (.45 + .55 * ray) * .9)
    st = up * (t.z < .40) * ray * np.clip(1 - (r - 1.02) / .30, 0, 1)
    t.paint('#ffd27a', st * .45)
    joint(t, A(.75, -.80, .2), (.75, .55, .35), .62, .060, 2, 1 - fl); joint(t, A(-1.0, .55, .2), (.5, .9, -.3), .55, .055, 5, 1 - fl)


m.add(base.use('stone').paint(M2).surface('smooth').brush(steps), 'base')

# ---------------------------------------------------------------- the light in its cage of bronze
core = lathe([(0, 0), *[(.50, CH * j / 6) for j in range(7)], (0, CH)], 48, 1, 40)
core.p0 = core.v.copy()


def fire(t):
    a = (np.arctan2(t.x, -t.y) / (2 * pi)) % 1; z = t.z / CH
    f = .10 * sin(a * 2 * pi * 9 + 3 * sin(z * 5)) + .07 * sin(a * 2 * pi * 21 + 8 * z)
    t.paint(t.ramp(z + f, [(0, '#fff6cf'), (.30, '#ffdf86'), (.62, '#ffb02e'), (.95, '#d86a08')]))


m.add(core.move(0, 0, FL).use(EYE).paint('#ffb52e').brush(fire), 'light')
cage = None
for i in range(N):                                                                # twelve pointed bars, each stands behind a column
    s_ = A(cos(AN[i]), sin(AN[i]), 0); o = A(sin(AN[i]), -cos(AN[i]), 0) * .515
    g = tube([o + UP * (FL - .01), o + UP * (FL + CH * .55), o + UP * (TOP + .01)], [(.030, .022)] * 3, 6, 1, up=s_, cap='flat', sharp=30)
    cage = g if cage is None else cage + g
for z, w in ((.045, .05), (1.36, .07)):
    cage = cage + lathe([(.505, z - w), (.548, z - w), (.548, z + w), (.505, z + w)], 48, 1, 30).move(0, 0, FL)
m.add(cage.use('metal').paint(B0).surface('smooth').brush(lambda t: t.paint(t.ramp((t.wz - FL) / CH, [(0, '#5a4a18'), (.3, B0), (1, '#1c2414')]))), 'light')

# ---------------------------------------------------------------- the columns
for i, a in enumerate(AN):
    d = A(sin(a), -cos(a), 0); c = d * RC
    bn = f'col{i}'; b(bn, c + UP * FL, c + UP * (FL + .5), 'base')

    def lit(t, d=d):
        """The side that looks to the middle stands in the light."""
        k = sst(-(t.n @ d), -.25, .75)
        t.paint(t.ramp((t.wz - FL) / CH, [(0, '#ffe7a4'), (.5, '#ffca62'), (1, '#e79a2c')]), k * .88)

    def shaft(t, i=i, lit=lit):
        column(t, 12, .37, .07, .020 if i in (2, 7) else .0001, i)
        z = (t.wz - FL) / CH
        t.shade(.30, sst(z, .30, .0), '#8f7fb0')
        lit(t)
        gold(t, np.maximum(t.soft(.030 - (t.wz - FL)), t.soft(.012 - np.abs(t.wz - TOP + .155))), .004)
        if i in (1, 8):                                                           # two that were broken once and are whole again
            joint(t, d * RC + UP * (FL + (.62, .95)[i == 8]), (.5, .4, .8), .16, .050, i)

    m.add(tube([c + UP * FL, c + UP * (FL + CH * .4), c + UP * (TOP - .10)], [.096, .090, .070], section=flutes(12, .13), res=2, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(shaft), bn)
    cap_ = lathe([(0, 0), (.072, 0), (.082, .022), (.120, .062), (.122, .070), (0, .070)], 16, 1, 60).move(*(c + UP * (TOP - .115)))
    q = .118; e1, e2 = d * q, A(cos(a), sin(a), 0) * q; o = c + UP * (TOP - .048)
    V = np.array([o + e1 * x + e2 * y + UP * z for z in (0, .055) for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    slab = Geo(V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], sharp=30)
    if slab.normals()[4] @ (V[4] - o) < 0:
        slab.f = [f[::-1] for f in slab.f]

    def head(t, lit=lit):
        marble(t, TOP - .3, TOP + .02, 7, .2, cut=0); lit(t); gold(t, t.soft(.007 - np.abs(t.wz - TOP + .050)), .003)
    m.add((cap_ + slab).use('stone').paint(M2).surface('smooth').brush(head), bn)

# ---------------------------------------------------------------- the ring that lies on the columns, and the roof
ring_ = [(.70, 0), (.955, 0), (.955, .110), (.975, .115), (.975, .285), (1.05, .315), (1.095, .33), (1.10, .385)]
cone = [(.92, .490), (.68, .630), (.42, .770), (.20, .870), (.17, .90), (.17, .97), (.12, .99), (0, .99)]
roof = lathe([(0, .04), (.70, .04), *ring_, *cone], 72, 1, 30)
roof.p0 = roof.v.copy()


def tiles(t):
    r = np.hypot(t.x, t.y); a = (np.arctan2(t.x, -t.y) / (2 * pi)) % 1; z = t.z
    marble(t, TOP - .3, TOP + 1.0, 65, .4, cut=0)
    face = (r > .93) * (np.abs(t.n[:, 2]) < .7)
    # the frieze: blocks of olive bronze with three bars, plain fields of marble between them
    v = (a * 24) % 1; x = (v - .5) / 24 * 2 * pi * .975
    fz = face * (z > .118) * (z < .285)
    blk = t.soft(.050 - np.abs(x)) * fz
    t.paint(t.ramp(z, [(.12, B0), (.28, B1)]), blk).raise_(.014, blk)
    bar = t.soft(.007 - np.abs(np.abs(x) - .018)) * fz
    t.shade(.8, bar, '#10140a').raise_(-.010, bar)
    gold(t, np.maximum.reduce([t.soft(.011 - np.abs(z - .114)) * face, t.soft(.010 - np.abs(z - .290)) * face, t.soft(.022 - np.abs(z - .357)) * (r > 1.06)]), .006)
    frieze(t, 0, z, .055, .070, 'wave', (a, 2 * pi * .955), face * (z < .108))
    # rows of tiles that get narrower to the top, ribs over their joints
    top = sst(z, .388, .394) * (r > .175)
    n = 36; w = 2 * pi * r / n
    rw = (1.10 - r) / .105; ru = rw % 1
    t.paint(t.ramp(ru, [(0, '#ffffff'), (.25, M3), (.8, M2), (1, M1)]), top)
    t.shade(.75, t.soft(.013 - np.minimum(ru, 1 - ru) * .105) * top, '#6f5f94').raise_(.018, (1 - ru) * top)
    rib = t.soft(.017 - np.abs(((a * n + .5) % 1) - .5) * w) * top * (r > .24)
    t.shade(.5, t.soft(.030 - np.abs(((a * n + .5) % 1) - .5) * w) * top * (1 - rib), '#8676ac').light(.5, rib, '#ffffff').raise_(.016, rib)
    g12 = t.soft(.022 - np.abs(((a * 8 + .5) % 1) - .5) * 2 * pi * r / 8) * top
    gold(t, g12, .018)
    m_ = t.soft(.17 + .04 * t.noise(.12, 5, 2) - np.hypot((a - .90) * 2 * pi * r, r - .72)) * top     # fell in once, laid again in gold
    gold(t, m_, .006)
    gold(t, (r < .176) * (z > .87) * 1., .004)
    # from below: the ceiling stands in the light
    un = sst(-t.n[:, 2], .4, .7) * (r < .97)
    t.paint(t.ramp((r - .45) / .5, WARM), un * .92)
    inn = (r < .72) * (z < .05)
    t.paint('#ffc862', inn * .9)


m.add(roof.move(0, 0, TOP).use('stone').paint(M2).surface('smooth').brush(tiles), 'roof')
leaf = [(0, -.35), (.22, -.30), (.20, -.05), (.52, .05), (.50, .40), (.28, .58), (.17, .88), (0, 1.10), (-.17, .88), (-.28, .58), (-.50, .40), (-.52, .05), (-.20, -.05), (-.22, -.30)]
for i in range(8):                                                                # gold palmettes stand on the edge of the roof like battlements
    a = 2 * pi * i / 8; d = A(sin(a), -cos(a), 0)
    k = .185
    m.add(plate(leaf, .26, .14, 3, 1, 180).scale(k).aim(d * 1.045 + UP * (TOP + .385 + .33 * k), UP + d * .12, d).use('metal').paint(O2).surface('smooth').brush(lambda t, k=k: palmette(t, k)), 'roof')
for i in range(6):                                                                # the crown: six long leaves round a flame
    a = 2 * pi * (i + .5) / 6; d = A(sin(a), -cos(a), 0)
    m.add(plate([(0, -.10), (.085, .02), (.105, .18), (.06, .36), (0, .56), (-.06, .36), (-.105, .18), (-.085, .02)], .035, .025, 3, 1, 180).aim(d * .135 + UP * (TOP + 1.03), UP + d * .30, d).use('metal').paint(O2).surface('smooth').brush(lambda t: palmette(t, .2)), 'roof')
b('flame', (0, 0, TOP + .96), (0, 0, TOP + 1.2), 'roof')
fl = lathe([(0, 0), (.075, .05), (.100, .16), (.075, .32), (.035, .47), (.002, .62)], 14, 2, 180)
m.add(fl.move(0, 0, TOP + .96).use(EYE).paint('#ffb52e').brush(lambda t: t.paint(t.ramp((t.wz - TOP - .96) / .6, [(0, '#fff6cf'), (.5, '#ffc040'), (1, '#e06a08')]))), 'flame')

# ---------------------------------------------------------------- the gates: at rest they are sunk in the floor
for i in range(N):
    a0 = 2 * pi * i / N; w = pi / N - .085
    an = np.linspace(a0 - w, a0 + w, 7); H_ = CH - .13
    rows = [np.stack([r * sin(an), -r * cos(an), np.full(7, FL + z)], 1) for r, z in ((RC - .03, 0), (RC + .035, 0), (RC + .035, H_), (RC - .03, H_), (RC - .03, 0))]
    V = np.vstack(rows); F = [(j * 7 + k, j * 7 + k + 1, (j + 1) * 7 + k + 1, (j + 1) * 7 + k) for j in range(4) for k in range(6)]
    g = Geo(V, F, sharp=40); d = A(sin(a0), -cos(a0), 0); c = d * RC
    if np.array(g.normals()[10]) @ d < 0:
        g.f = [f[::-1] for f in g.f]

    def gate(t, a0=a0, d=d):
        x = ((np.arctan2(t.wx, -t.wy) - a0 + pi) % (2 * pi) - pi) * RC; z = t.wz - FL
        bronze(t, FL, FL + H_ * 1.2)
        e = np.minimum(w * RC - np.abs(x), np.minimum(z, H_ - z))
        gold(t, np.maximum(t.soft(.020 - e), t.soft(.008 - np.abs(z - H_ * .5)) * (e > .02)), .006)
        for z0 in (.27, .73):
            capital_on(t, x, z - H_ * z0, .095, ground=True)
    b(f'gate{i}', c + UP * FL, c + UP * (FL + .5), 'base')
    m.add(g.use('metal').paint(B1).surface('smooth').brush(gate), f'gate{i}')

# ---------------------------------------------------------------- it moves as one block; the roof lifts, the light breathes, the gates close
m.soft = []


def ps(at=(0, 0, 0), tilt=(0, 0, 0), roof=0., spin=0., light=1., flame=1., gates=0., cols=None):
    p = {'base': dict(rot=tilt, loc=at), 'roof': dict(rot=(0, 0, spin), loc=(0, 0, roof)), 'light': dict(scale=(light, min(light, 1), light)), 'flame': dict(scale=(flame ** .5, flame, flame ** .5))}
    for i in range(N):
        g = gates if np.isscalar(gates) else gates[i]
        p[f'gate{i}'] = dict(scale=(1, max(g, .004), 1))
        if cols is not None:
            p[f'col{i}'] = dict(scale=(1, max(cols[i], .01), 1))
        else:
            p[f'col{i}'] = dict(scale=1)
    return p


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0', 'fx_g1', 'fx_g2'], 1.0, 'ring')
C_ = A(0, -.2, 1.15)
fxb(m, 'fx_beam', C_, A(0, -1, -.28))
D_ = unit(A(0, -1, -.30)); e1 = A(1, 0, 0); e2 = np.cross(D_, e1)
an = np.linspace(0, 2 * pi, 20, endpoint=False)
for r0, r1, al in ((.10, .34, .85), (.22, .62, .38)):
    q = np.linspace(0, 1, 8)
    g = stitch([C_ + D_ * (.75 + 2.6 * v) + (np.outer(cos(an), e1) + np.outer(sin(an), e2)) * (r0 + (r1 - r0) * v) for v in q], False, 180).use('fx')
    g.col[:, :3] = mix(rgb('#fff0b8'), GF[1], np.repeat(q, 20)); g.col[:, 3] = np.repeat(al * np.clip(1.15 - q, 0, 1) ** .8 * sst(q, -.05, .12), 20)
    m.add(g, 'fx_beam')
dust = Dust(m, 'chip', 10, .055, 13)
m.move('idle', 100, {0: ST, 25: ps(roof=.035, light=1.03, flame=1.18), 50: ps(roof=.0, light=.98, flame=.92), 75: ps(roof=.035, light=1.03, flame=1.22), 100: ST}, loop=True, step=3)
AT = A(0, -2.75, 0); t3 = tuple(AT)
K = {0: ST, 12: ps((0, .10, .02), (-5, 0, 0), .14, 0, 1.06, 1.6), 21: ps((0, .16, .34), (-13, 0, 0), .34, 20, 1.14, 2.3), 27: ps((0, -.42, .10), (15, 0, 0), .30, 30, 1.14, 2.4), 30: ps((0, -.45, .12), (15, 0, 0), .26, 30, 1.12, 2.2),
     44: ps((0, -.42, .11), (13, 0, 0), .20, 30, 1.08, 1.8), 56: ps((0, -.12, .10), (-3, 0, 0), .05, 30, 1., 1.), 62: ps((0, 0, -.0), (0, 0, 0), 0, 30, 1., 1.), 72: ps(spin=30)}
show(K, 'fx_beam', (22, .15), (27, 1.0), (40, 1.04), (46, (.12, 1, .12)))
show(K, 'fx_w0', (27, .2, t3), (34, 1.25, t3), (46, 1.5, t3), (52, .05, t3))
for i, n in enumerate(('fx_g0', 'fx_g1')):
    show(K, n, (27 + 5 * i, .2, t3), (38 + 5 * i, 1.8, t3), (44 + 5 * i, .05, t3))
dust.go(K, 27, AT, 18, 1.0, 1.1)
m.move('attack', 72, K, hit=28)
wave_ = lambda f: [float(np.clip((f - 4 - 1.0 * min(i, N - i)) / 6, 0, 1)) for i in range(N)]
G = ps(roof=-.0, gates=1., light=.96, flame=.6)
K = {0: ST, 5: ps(roof=.05, gates=wave_(5)), 8: ps(roof=.05, gates=wave_(8), light=.98), 12: ps(roof=.04, gates=wave_(12), light=.97, flame=.7), 16: ps(roof=.02, gates=wave_(16), flame=.6), 18: G, 26: ps(gates=1., light=.96, flame=.7), 42: G, 50: ps(roof=.04, gates=.35), 55: ps(roof=.04, gates=0.), 62: ST}
show(K, 'fx_w1', (12, .3), (20, 1.62), (40, 1.68), (47, .05)); show(K, 'fx_g2', (15, .4), (24, 1.95), (30, .05))
m.move('defend', 62, K, guard=(17, 42))
# summon: the steps rise out of the ground, the columns grow one after the other, the roof comes down, the light goes on
grow = lambda f: [float(np.clip((f - 10 - 1.1 * min(i, N - i)) / 9, 0, 1)) for i in range(N)]
S0 = lambda f, z, r_, l_, fl_: ps((0, 0, z), (0, 0, 0), r_, 0, l_, fl_, 0., grow(f))
K = {0: S0(0, -.44, .9, .02, .02), 9: S0(9, .03, .9, .02, .02), 12: S0(12, 0, .9, .02, .02), 17: S0(17, 0, .9, .02, .02), 22: S0(22, 0, .9, .02, .02), 27: S0(27, 0, .85, .02, .02), 32: S0(40, 0, .0, .05, .02), 34: S0(40, -.025, .0, .3, .05), 38: S0(40, 0, .05, 1.10, 2.4),
     48: S0(40, 0, .04, 1.05, 1.8), 62: ST}
for f in (0, 9, 12, 17, 22):
    K[f]['roof'] = dict(rot=(0, 0, 0), loc=(0, 0, 1.0 - CH * (f < 9)), scale=.02 if f < 17 else (.3 if f == 17 else .9))
show(K, 'fx_g0', (4, .3), (13, 1.9), (19, .05)); show(K, 'fx_w0', (30, .5), (38, 1.7), (48, 1.95), (54, .05))
dust.go(K, 31, (0, 0, .1), 18, 1.6, .9)
m.move('summon', 62, K)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=25, yaw=30, pitch=-5, zoom=1.02), ao_tint='#7a6a9a')
