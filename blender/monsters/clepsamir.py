"""Clepsamir, Serpent of the Last Grain: an hourglass with a snake for its mainspring. The coil is the wound spring, two toothed plates hold the glass, the hood is a dial, and the sand is the venom."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from clockwork import *

c = Clock('clepsamir', 'Clepsamir, Serpent of the Last Grain', H=2.5, role='medium', attribute='DARK', type='Machine Serpent', level=5, atk=2100, defense=2100, accent='#ffcf70', range='ranged',
          lore='Every king was given one glass of sand and told to rule until it ran out. The serpent has kept them all. It says that not one of them came back to ask for more.')
c.bone('body', (0, 0, .40), (0, 0, .9), 'root')
SAND, SAND_HI, SAND_LO = '#f0c46a', '#ffe6a4', '#b87a34'

# ---------------------------------------------------------------- the coil: a snake wound like a mainspring
pts, rad = [], []
n = 34
for i in range(n):
    k = i / (n - 1)
    a = math.radians(200) + 2 * math.pi * 2.15 * k
    r = 1.12 - .66 * k
    pts.append((r * math.sin(a), -r * math.cos(a), .155 + .10 * k ** 3))
    rad.append((.045 + .085 * min(k * 4, 1), .06 + .11 * min(k * 4, 1)))
end = A(*pts[-1])
pts += [tuple(end * [.72, .72, 1] + A(0, 0, .06)), (end[0] * .3, end[1] * .3, .40), (0, 0, .50)]
rad += [(.14, .16), (.15, .15), (.15, .15)]
c.bone('coil', (0, 0, .02), (0, 0, .3), 'root')
c.axes['coil'] = A(0, 0, 1)
tp = [pts[i] for i in (5, 3, 1, 0)]


def scale_(t, belly=True):
    night(t)
    u, v = t.around(), t.z
    r, rim, k = t.scales(u, -v, .105, 1.1)
    top = smoothstep(t.n[:, 2], -.45, -.1)
    t.shade(.75, rim * top, '#1a0a40').light(.07, k * top).light(.10, smoothstep(r, .6, .95) * top).raise_(.010, r * top)
    q = (v / .62) % 1
    b = t.soft(.055 - np.abs(q - .5) * .62) * top                          # brass bands, one every hand's breadth
    t.paint(BRASS, b).raise_(.010, b).light(.35, t.soft(.016 - np.abs(q - .48) * .62) * top)
    t.paint(COPPER, 1 - top)
    return t


body_ = tube(pts, rad, 18, 4)
c.add(body_.use('bone').surface('smooth').brush(scale_), 'coil')
d = unit(A(*pts[0]) - A(*pts[1]))
c.bone('tip', pts[0], A(*pts[0]) + d * .3, 'coil')
d2 = unit(d * [1, 1, 0] + A(0, 0, .62))
c.add(board(hand(.62, 'blade', .05, 1.2, eye=False), A(*pts[0]) - d2 * .03, unit(np.cross(d2, A(0, 0, 1))), d2), 'tip')

# ---------------------------------------------------------------- the glass between two wheels
Z0, Z1 = .60, 1.78
c.gear('low', (0, 0, Z0), (0, 0, 1), .47, 22, 'body', up=(0, -1, 0), thick=.10, solid=True)
c.gear('top', (0, 0, Z1), (0, 0, 1), .47, 22, 'body', up=(0, -1, 0), thick=.10, solid=True)
c.mesh('mid', 'low', 118, 10, spokes=5, thick=.10, metal=copper, inlay=ENAMEL)
c.mesh('mid2', 'top', -62, 10, spokes=5, thick=.10, metal=copper, inlay=ENAMEL)
for q in ('low', 'top'):
    c.wheels[q]['sym'] = 1


def post(t):
    walnut(t, 'z', .7)
    for z in (Z0 + .11, (Z0 + Z1) / 2, Z1 - .11):
        t.paint(BRASS, t.band(t.wz, z, .05)).raise_(.008, t.band(t.wz, z, .05))


zz = [Z0 + .04, Z0 + .12, Z0 + .24, (Z0 + Z1) / 2 - .12, (Z0 + Z1) / 2, (Z0 + Z1) / 2 + .12, Z1 - .24, Z1 - .12, Z1 - .04]
rr = [.036, .040, .030, .046, .036, .046, .030, .040, .036]
c.add(join([tube([(.40 * math.sin(a), -.40 * math.cos(a), z) for z in zz], rr, 12, 3) for a in np.radians([60, 180, 300])]).use('bone').surface('smooth').brush(post), 'body')
ZM = (Z0 + Z1) / 2
bulb = lambda k: [(.17 * k, Z0 + .05), (.265 * k, Z0 + .12), (.31 * k, Z0 + .24), (.275 * k, Z0 + .38), (.14 * k, Z0 + .50), (.040 * k, ZM)]
PROF = bulb(1.) + [(r, 2 * ZM - z) for r, z in bulb(1.)[-2::-1]]
g = lathe(PROF, 36, 5, 180)
g = Geo(g.v, [q for q in g.f if abs(np.mean([g.v[i][2] for i in q]) - ZM) < (Z1 - Z0) / 2 - .06], mat='fx')
nn = g.normals()
g.col[:, 3] = .13 + .10 * (np.abs(nn[:, 2]) > .6)
ang = np.arctan2(g.v[:, 0], -g.v[:, 1])
for a, w, al in ((-2.35, .20, .55), (.78, .20, .55), (-.75, .16, .5), (2.4, .16, .5)):                              # four long lights on the glass, one for every camera
    dd = np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi)
    g.col[:, 3] = np.maximum(g.col[:, 3], al * (dd < w) * (np.abs(np.abs(g.v[:, 2] - ZM) - .33) < .20))
c.add(g.use('fx:#cfe4ff').paint('#cfe4ff'), 'body')


def sand(t):
    v = t.noise(.05, 3, 1, None, (1, 1, .35))
    t.paint(t.ramp(t.wz - (Z0 if t.wz.mean() < ZM else ZM), [(0, SAND_LO), (.22, SAND), (.45, SAND_HI)]))
    t.shade(.16, smoothstep(v, .0, .5), '#8a4a1a').light(.3, smoothstep(t.n[:, 2], .3, .8))


c.bone('heap', (0, 0, Z0 + .05), (0, 0, Z0 + .30), 'body')                # what has run through
c.add(lathe([(0, Z0 + .055), (.165, Z0 + .055), (.25, Z0 + .12), (.292, Z0 + .22), (.283, Z0 + .28), (.14, Z0 + .37), (.03, Z0 + .43), (0, Z0 + .435)], 32, 2).use('skin').surface('smooth').brush(sand).tile('plain'), 'heap')
c.bone('rest', (0, 0, ZM), (0, 0, ZM + .3), 'body')                       # what is still to come
c.add(lathe([(0, ZM + .0), (.030, ZM + .0), (.125, ZM + .10), (.255, ZM + .22), (.26, ZM + .235), (.12, ZM + .20), (0, ZM + .175)], 32, 2).use('skin').surface('smooth').brush(sand).tile('plain'), 'rest')
c.bone('run', (0, 0, ZM), (0, 0, ZM - .1), 'body')
c.add(join([tube([(0, 0, ZM + .05 - .045 * i), (0, 0, ZM + .032 - .045 * i), (0, 0, ZM + .010 - .045 * i)], [.004, .019, .004], 8, 2) for i in range(6)]).use('skin').surface('smooth').brush(lambda t: t.paint(SAND_HI)).tile('plain'), 'run')

# ---------------------------------------------------------------- neck, hood with the dial, head
NK = [(0, 0, 1.80), (0, .14, 2.00), (0, .16, 2.24), (0, .02, 2.46), (0, -.16, 2.56)]
nk = c.chain('neck', NK, 'body')
H0 = A(0, -.36, 2.585)
c.bone('head', NK[-1], NK[-1] + A(0, -.4, .02), nk[-1])
c.bone('jaw', H0 + A(0, .02, -.06), H0 + A(0, -.4, -.09), 'head')
c.add(tube([(0, 0, 1.76)] + NK + [H0], [.15, .145, .135, .13, .125, .125, .13], 20, 6).use('bone').surface('smooth').brush(scale_), bones=nk + ['head'], power=6)
HN = unit((0, -.90, .43))
HC = A(0, .06, 2.24)
hood = [(-.16, -.42), (.16, -.42), (.40, -.20), (.50, .06), (.43, .29), (.22, .43), (-.22, .43), (-.43, .29), (-.50, .06), (-.40, -.20)]


def hoodp(t):
    night(t)
    x, z = t.x, t.z
    b = smoothstep(t.n[:, 1], .2, .5)
    guilloche(t, x, z - .02, b * t.soft(.33 - np.hypot(x, z - .02)), 20, .16, .33, 2.2, .005)
    t.paint(NIGHT_LO, b * t.soft(.15 - np.hypot(x, z - .02)))
    sign(t, x, z - .02, .22, BRASS_HI, b)
    t.paint(BRASS, t.band(np.hypot(x, z - .02), .345, .024) * b).raise_(.006, t.band(np.hypot(x, z - .02), .345, .024) * b)
    d = way(x, z, spline(np.vstack([hood, hood[:1]]), 4))
    t.paint(BRASS, t.soft(.026 - d)).raise_(.006, t.soft(.026 - d))


c.add(board(fresh(plate(hood, .07, .05, 5, 4)), HC, HN).use('bone').surface('smooth').brush(hoodp), nk[2])
c.dial('d', HC + HN * .10 - A(0, 0, .03), HN, .335, nk[2], num=.185, wide=1.4, rim=.12)


def headp(t):
    night(t)
    r, rim, k = t.scales(np.arctan2(t.wx, t.wz - 2.4) * .3, t.wy, .10, 1.1)
    on = smoothstep(t.wy, -.62, -.42) * smoothstep(t.wz, 2.57, 2.62)
    t.shade(.75, rim * on, '#1a0a40').light(.2, k * on).raise_(.008, r * on)
    b = t.soft(.018 - np.abs(t.wz - 2.555 + (t.wy + .4) * .06))
    t.paint(BRASS, b).raise_(.008, b)
    t.paint('#140a2a', t.soft(.020 - np.hypot(np.abs(t.wx) - .055, (t.wy + .80) * .7)))


c.add(tube([H0 + A(0, .16, .0), H0, H0 + A(0, -.16, .015), H0 + A(0, -.34, -.012), H0 + A(0, -.47, -.030)], [(.13, .11), (.205, .135), (.195, .12), (.135, .078), (.055, .035)], 26, 6).use('bone').surface('smooth').brush(headp), 'head')
c.add(tube([H0 + A(0, .06, -.075), H0 + A(0, -.12, -.080), H0 + A(0, -.30, -.075), H0 + A(0, -.43, -.070)], [(.15, .05), (.165, .05), (.11, .036), (.045, .02)], 20, 5).use('metal').surface('smooth').brush(lambda t: copper(t).paint('#7a1f2e', t.soft(t.n[:, 2] - .6, .1))), 'jaw')
fg = [tube([H0 + A(q * .085, -.34, -.03), H0 + A(q * .085, -.365, -.11), H0 + A(q * .08, -.33, -.19)], [.020, .016, .002], 10, 3) for q in (-1, 1)]
c.add(join(fg).use('bone').surface('smooth').brush(lambda t: t.paint(ENAMEL)), 'head')
c.eye(H0 + A(.158, -.165, .075), (.72, -.56, .40), .056, pupil=.25)
c.add(tube([H0 + A(.07, -.27, .105), H0 + A(.15, -.20, .150), H0 + A(.215, -.08, .140), H0 + A(.25, .06, .12)], [(.02, .02), (.030, .026), (.026, .024), (.004, .004)], 10, 5).use('metal').surface('smooth').brush(brass), 'head', mirror=True)
c.key('key', (0, .22, 1.95), (0, .85, -.10), .40, nk[0], long=1.0)

# ---------------------------------------------------------------- light: a rope of sand
v, f, col = [], [], []
for s in range(3):
    m = 40
    for i in range(m + 1):
        k = i / m
        a = 2 * math.pi * (s / 3 + 1.6 * k)
        r, w = .07 + .36 * k, .16 + .24 * k
        for q, al in ((-1, 0), (0, .95), (1, 0)):
            v.append(((r + q * w * .3) * math.sin(a + q * w * 1.1), -k, (r + q * w * .3) * math.cos(a + q * w * 1.1))); col.append((1, 1, 1, al * min(1, k * 8, (1 - k) * 6 + .35)))
    b0 = s * (m + 1) * 3
    f += [(b0 + i * 3 + j, b0 + (i + 1) * 3 + j, b0 + (i + 1) * 3 + j + 1, b0 + i * 3 + j + 1) for i in range(m) for j in (0, 1)]
MOUTH, TARGET = A(0, -1.45, 2.05), A(0, -6.1, 1.4)
c.bone('fx_jet', MOUTH, MOUTH + unit(TARGET - MOUTH) * .5, 'root')
L_ = np.linalg.norm(TARGET - MOUTH)
g = Geo(v, f, np.array(col, float), mat='fx').use('fx:#ffcf70').paint('#ffcf70')
g.v[:, 1] *= L_
g.v = g.v @ np.array([[1, 0, 0], -unit(TARGET - MOUTH), np.cross((1, 0, 0), -unit(TARGET - MOUTH))]) + MOUTH
c.add(g, 'fx_jet')
c.fx_ring('fx_ring', (0, 0, .04), (0, 0, 1), 1.4, .14, up=(0, -1, 0))
c.fx_ring('fx_wall', (0, -1.55, 1.5), (0, -1, 0), 1.2, .15)
c.fx_ring('fx_hit', TARGET, (0, -1, 0), .9, .15)
c.fx_sparks('fx_spark', TARGET, 1.15, 10, .11)
c.ready()

# ================================================================ movement
G, G2 = ['low', 'mid'], ['top', 'mid2']
T = c.loop_teeth(['mid'])
wheels = lambda k, e=3: merge(c.train(G, k, e), c.train(G2, {f: -v for f, v in k.items()}, e))
def grains(L, n):
    """The beads fall by one step and start again, n times."""
    k = {}
    for i in range(n):
        a, b_ = round(L * i / n), round(L * (i + 1) / n) - 1
        k[a], k[b_] = {'run': dict(loc=(0, 0, 0))}, {'run': dict(loc=(0, 0, -.045 * (1 - 1 / max(b_ - a + 1, 1))))}
    k[L] = {'run': dict(loc=(0, 0, 0))}
    return k


sandy = lambda up, lo: {'rest': dict(scale=(up ** .5, up, up ** .5)), 'heap': dict(scale=(lo ** .35, lo, lo ** .35))}
nk_ = lambda x=0, y=0, z=0, h=0, j=0: {**{b: (x / 4, y / 4, z / 4) for b in nk}, 'head': (h, 0, z * .3), 'jaw': (j, 0, 0)}
bd = lambda y=0, z=0, x=0, ry=0, rz=0: {'body': dict(loc=(0, y, z), rot=(x, ry, rz))}
coil = lambda a=0, s=1.: {'coil': dict(rot=(0, 0, a), scale=(s, 1, s))}
c.play('idle', 120, c.ticks('d_m', 120, 6, 60), wheels({0: 0, 120: T}, 5), grains(120, 12),
       {0: {**bd(), **nk_(), **coil(), 'tip': (0, 0, 0)}, 30: {**nk_(4, 6, 14, -3), **coil(3, .985), 'tip': (0, 0, 14)}, 60: {**bd(0, .02), **nk_(-3, 0, 0, 3), 'tip': (0, 0, -10)}, 90: {**nk_(4, -6, -14, -3), **coil(3, .985), 'tip': (0, 0, 14)}, 120: {**bd(), **nk_(), **coil(), 'tip': (0, 0, 0)}}, loop=True)

H, L = 44, 88
c.play('attack', L, c.run('d_m', {0: 0, 10: 60, 34: 1440, 60: 1440, L: 1440}, 2), c.run('d_h', {0: 0, 34: 120, 60: 120, L: 0}), wheels({0: 0, 22: -3, 40: 16, 60: 20, L: 20}, 2), grains(L, 22),
       {0: {**bd(), **nk_(), **coil(), **sandy(1, 1), 'tip': (0, 0, 0)}, 14: {**bd(.12, -.04, -5), **nk_(-26, 0, 8, 18), **coil(14, .90)}, 26: {**bd(.18, -.06, -8), **nk_(-42, 0, 10, 30, 6), **coil(22, .84), **sandy(.95, 1), 'tip': (0, 0, 26)}, 33: {**bd(-.26, .02, 9), **nk_(38, 0, 0, -14, 34), **coil(-10, 1.05)},
        52: {**bd(-.24, .0, 8), **nk_(34, 0, 0, -10, 32), **coil(-8, 1.04), **sandy(.35, 1.22), 'tip': (0, 0, -14)}, 62: {**bd(-.05, .0, 1), **nk_(4, 0, 0, 0, 4), **sandy(.4, 1.2)}, L: {**bd(), **nk_(), **coil(), **sandy(1, 1), 'tip': (0, 0, 0)}},
       {33: {'fx_jet': dict(scale=HIDDEN)}, 34: {'fx_jet': dict(scale=(.35, .08, .35))}, 41: {'fx_jet': dict(scale=(1, 1, 1))}, 50: {'fx_jet': dict(scale=(1.05, 1.02, 1.05))}, 56: {'fx_jet': dict(scale=(.03, 1.02, .03))}, 57: {'fx_jet': dict(scale=HIDDEN)}},
       c.show('fx_hit', (H - 2, .3), (H + 6, 1.2), (H + 13, 1.5), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.2), (H + 16, .5)), hit=H)

c.play('defend', 66, c.run('d_m', {0: 0, 12: -60, 48: -60, 66: 0}), wheels({0: 0, 12: 2, 48: 2, 66: 0}, 4), {0: {'run': dict(loc=(0, 0, 0), scale=1)}, 10: {'run': dict(scale=1)}, 13: {'run': dict(scale=.01)}, 48: {'run': dict(scale=.01)}, 52: {'run': dict(scale=1)}, 66: {'run': dict(loc=(0, 0, 0), scale=1)}},
       {0: {**bd(), **nk_(), **coil()}, 12: {**bd(.10, -.20, 4), **nk_(16, 0, 0, 14), **coil(26, .80)}, 17: {**bd(.10, -.17, 3), **nk_(14, 0, 0, 12), **coil(24, .82)}, 48: {**bd(.10, -.17, 3), **nk_(14, 0, 0, 12), **coil(24, .82)}, 57: {**bd(0, .03, -2), **nk_(-6), **coil(-4, 1.04)}, 66: {**bd(), **nk_(), **coil()}},
       c.show('fx_wall', (10, .2), (15, 1.1), (18, 1.), (47, 1.), (53, .1)), guard=(15, 47))

# wound up with the key: the coil tightens stroke by stroke, then the spring lets go
c.play('summon', 86, c.run('key', {0: 0, 6: 0, 14: 180, 17: 180, 25: 360, 28: 360, 36: 540, 86: 540}), c.run('d_m', {0: -330, 38: -330, 54: 0, 86: 0}, 2), wheels({0: -14, 40: -14, 62: 0, 86: 0}, 3),
       {0: {**bd(0, -.26), **nk_(60, 0, 0, 34), **coil(0, .96), **sandy(.12, 1.25)}, 6: coil(0, .96), 14: coil(34, .86), 17: coil(34, .86), 25: coil(66, .76), 28: coil(66, .76), 36: {**coil(96, .66), **bd(0, -.26), **nk_(60, 0, 0, 34), **sandy(.12, 1.25)}, 42: {**coil(100, .65), **bd(0, -.29), **nk_(64, 0, 0, 34)}, 52: {**coil(-14, 1.10), **bd(0, .08, -4), **nk_(-34, 0, 0, 20, 30), **sandy(1.05, .95)}, 60: {**coil(6, .97), **sandy(1, 1)}, 66: {**coil(0, 1), **bd(0, .03, -3), **nk_(-26, 0, 0, 16, 24)}, 86: {**bd(), **nk_(), **coil(), **sandy(1, 1)}},
       c.show('fx_ring', (52, .4), (64, 1.5), (72, 1.9), (77, .02)))

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=64, yaw=34, pitch=14, zoom=1.12))
