"""Shagrune, Auger of the Deep: the cookiecutter shark, which bites round holes, grown into what it does. A slim dark body, and in front of the eyes the snout is a drill: one tooth, wound in two threads
to a single point, embers in the groove. It always turns a little. When it strikes it turns so fast that the water winds up around it, and it goes in and through."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#17304f', '#060d1a', '#3f6f9c')
AX = 1.2                                            # height of the drill's axis
hull = Hull([(-1.15, AX, .30, .30, .30, 2), (-.85, AX, .37, .37, .36, 2), (-.3, AX, .41, .42, .40, 2), (.3, AX, .34, .36, .33, 2), (.9, 1.22, .20, .23, .19, 2), (1.5, 1.25, .09, .12, .09, 2), (1.95, 1.27, .05, .07, .05, 2)], nose=.10)
m = Shark('shagrune', 'Shagrune, Auger of the Deep', hull, [-.72, -.30, .10, .50, .90, 1.30, 1.95],
          type='Cookiecutter', level=3, atk=900, defense=2100, accent='#ff6a3a', range='melee', reach=4.9,
          lore='It leaves round holes: in whales, in hulls, and once in an island.')
m.style = dict(yaw=3, tail=11, curve=21, droop=3, lag=.6, rear=-13, lift=.18, bank=-8, fins=dict(pec1=1.2))


def old_cuts(t, back):
    """Fine pale scratches that run back from the drill: what it goes through scrapes along its flanks."""
    for i, (v, y0, long) in enumerate(((.62, -.86, .34), (.70, -.76, .52), (.40, -.18, .40), (.30, -.10, .30), (.80, .06, .44))):
        u = (t.y - y0) / long
        d = np.abs(t.x - v - .05 * u) - .011 * np.maximum(np.sin(math.pi * np.clip(u, 0, 1)), 0) ** .7
        t.light(.6, t.soft(-d, .006) * (u > 0) * (u < 1) * back, '#b9d8ec')


m.body(coat(line=lambda y: -.30 + .05 * np.sin(y * 5), wobble=.07, every=.22, water=0, belly='#8fb0c6', hem='#081222', pattern=old_cuts, mark=dict(at=(0, -.62), size=.34, colour='#a9cbe4'),
            gill=dict(y=-.62, step=.075, low=-.40, high=.46, width=.026), eyes=(*hull.at(-.80, .34)[0], .05)), fine=.034, coarse=.06, cols=64)
lamps(m, -.60, .075, low=-.40, high=.46, r=.008, colour='#ff6a3a')
m.eye(-.80, .34, .050, brow=34, sink=.78, lid=66)

# ---- the drill, on a bone of its own that turns round the long axis
Y0, Y1, R0, TURNS, STARTS = -1.02, -3.25, .37, 3.1, 2
rad = lambda k: R0 * (1 - k) ** .92 + .004
m.bone('drill', (0, Y0, AX), (0, Y1, AX), 'head')
core = lathe([(rad(k) * .86, k) for k in np.linspace(0, 1, 26)], 40, 1, sharp=180)
core.v = np.stack([core.v[:, 0], Y0 + (Y1 - Y0) * core.v[:, 2], AX + core.v[:, 1]], 1)
q = len(core.v) // 3
if core.normals()[q] @ (core.v[q] - A(0, core.v[q][1], AX)) < 0:
    core.f = [f[::-1] for f in core.f]


def bore(t):
    k = (t.wy - Y0) / (Y1 - Y0)
    a = np.arctan2(t.wz - AX, t.wx)
    w = np.cos(STARTS * (a - 2 * math.pi * TURNS * np.clip(k, 0, 1) ** .85))
    t.paint(t.ramp(w, [(-1, '#ffa060'), (-.93, '#ff5a26'), (-.75, '#5a1412'), (-.5, '#140a14'), (.3, '#0c1626'), (1, '#1c3350')]))
    t.shade(.4, smoothstep(t.noise(.05, 5, 3, on='w', stretch=(1, 2.5, 1)), .1, .6) * (w > -.7), '#050a14')


def thread(t):
    """One tooth: dark at the root, ivory at the cutting edge, with fine lines of growth."""
    t.paint(t.ramp(t.x, [(0, '#101c30'), (.30, '#3a4a60'), (.52, '#c9b48e'), (.75, '#f6ecd6'), (1, '#ffffff')]))
    t.shade(.28, t.stripes(t.x, .16, .3, soft=.03) * (t.x > .4), '#8a6a48')


m.add(core.use('skin').surface('smooth').brush(bore), 'drill')
for s_ in range(STARTS):
    N = 420
    k = np.linspace(0, .985, N)
    a = 2 * math.pi * (TURNS * k ** .85 + s_ / STARTS)
    saw = (k * 40 * (1 + .4 * k)) % 1                       # its edge is cut into teeth that all point the way it turns
    h = (.26 * (1 - k) ** .75 + .012) * (.62 + .38 * (1 - saw) ** .8) * smoothstep(k, -.01, .05)
    rows, own = [], []
    for q, side in ((-.15, 1), (.35, 1), (.75, 1), (1, 1), (1, -1), (.75, -1), (.35, -1), (-.15, -1)):
        r = rad(k) * .92 + h * q
        th = .036 * (1 - k) ** .6 * (1 - max(q, 0)) + .003
        rows.append(np.stack([r * np.cos(a), Y0 + (Y1 - Y0) * k - .55 * h * max(q, 0) + side * th, AX + r * np.sin(a)], 1))
        own.append(np.column_stack([np.full(N, max(q, 0)), k, k * 0]))
    F = [(i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j) for i in range(7) for j in range(N - 1)]
    g = Geo(np.vstack(rows), F, sharp=180)
    if g.normals()[N + 60] @ A(0, 1, 0) < 0:
        g.f = [x[::-1] for x in g.f]
    g.p0 = np.vstack(own)
    m.add(g.use('bone').surface('smooth').paint(IVORY).brush(thread), 'drill')
m.add(tube([A(.355 * math.cos(q), Y0 + .02, AX + .355 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)], .045, 10, 1, sharp=180).use('skin').surface('smooth').paint('#0e1a2e'), 'head')

# ---- fins
fin_ = lambda **k: finish_fin(rays=1, tip=CORAL, tip_at=.93, **k)
pec = m.finbones('pec', [(.30, -.20, 1.07), (.80, .12, .94), (1.20, .62, .83)], 'chest')
m.fin('pec', [(.26, -.42, 1.08), (.66, -.18, .96), (1.06, .28, .86), (1.34, .86, .82)], [(.26, .10, 1.08), (.56, .24, .98), (.92, .54, .88), (1.32, .92, .82)], .08, fin_(under='#8fb0c6'), pec, mirror=True)
m.fin('dors', [(0, -.30, 1.54), (0, -.02, 1.84), (0, .30, 2.10), (0, .66, 2.26)], [(0, .32, 1.50), (0, .34, 1.70), (0, .48, 1.96), (0, .70, 2.25)], .08, fin_())
fl = [m.bone('flukeU', (0, 1.92, 1.32), (0, 2.55, 2.0), m.tail[-1]), m.bone('flukeL', (0, 1.92, 1.20), (0, 2.45, .72), m.tail[-1])]
m.fin('fluke', [(0, 2.62, .52), (0, 2.14, .82), (0, 1.80, 1.16), (0, 1.80, 1.36), (0, 2.18, 1.80), (0, 2.80, 2.28)], [(0, 2.66, .54), (0, 2.34, .92), (0, 2.12, 1.22), (0, 2.12, 1.32), (0, 2.42, 1.80), (0, 2.85, 2.27)],
      .10, fin_(both_ends=True), fl, both_ends=True, spread=.5)
m.style['soft'] = [('flukeU', 4.2, 9), ('flukeL', 4.0, 6)]
m.style['hold'] = {'head': (5, 0, 0)}

# ---- water that the drill winds up, and what flies off where it goes in
pool(m, 1.35)
m.bone('fx_bore', (0, -2.1, AX), (0, -2.1, AX + .3), 'head')


def wound(turns=1.6, r0=.34, r1=1.05, y0=-3.2, y1=-.7, w=.13):
    out = None
    for s_ in range(3):
        k = np.linspace(0, 1, 56)
        a = 2 * math.pi * (turns * k + s_ / 3)
        r, y = r0 + (r1 - r0) * k ** .8, y0 + (y1 - y0) * k
        rows = [np.stack([np.cos(a) * r, y + e * w * np.sin(k * math.pi) ** .7, AX + np.sin(a) * r], 1) for e in (-1, .1, 1)]
        al = np.sin(k * math.pi) ** .7 * .9
        C = np.vstack([np.column_stack([np.tile(mix(c, c, 0), (56, 1)), al * e]) for c, e in (('#3f9ae8', 0), ('#e4f8ff', 1), ('#3f9ae8', 0))])
        g = Geo(np.vstack(rows), [(o + j, o + j + 1, p + j + 1, p + j) for j in range(55) for o, p in ((0, 56), (56, 112))], C, mat='fx', sharp=180)
        out = g if out is None else out + g
    return out


m.add(wound(), 'fx_bore')
AT = -4.9                                           # where the point is at the hit
for n in ('fx_hole', 'fx_hole2'):
    m.bone(n, (0, AT, 1.05), (0, AT, 1.35), 'root')
m.add(hoop(.62, .16, .08, '#3f9ae8', waves=6, amp=.05, seg=56).rot(90, 0, 0).move(0, AT, 1.05), 'fx_hole')
m.add(hoop(.95, .10, .06, '#ff8a4a', rim='#ffe0b8', waves=9, amp=.04, seg=60).rot(90, 0, 0).move(0, AT + .1, 1.05), 'fx_hole2')
m.bone('fx_splash', (0, AT, 1.05), (0, AT, 1.35), 'root')
m.add(drops(18, 1., (.03, .075), 5, shape=lambda r: (lambda a, q: A(math.cos(a) * q, r.uniform(-.1, .6), math.sin(a) * q))(r.uniform(0, 6.28), r.uniform(.45, 1.25))).move(0, AT, 1.05), 'fx_splash')

m.stance({})
Z = (0, 0, 0)
plain_swim = m.swim


def turning(name, L, tracks=None, spin=None, **kw):
    """The drill turns in every clip. spin: [(frame, half turns)]; it has two threads, so whole halves bring it back to where it began."""
    T = dict(tracks or {})
    spin = spin or [(0, 0), (L, 2)]
    T['drill'] = dict(rot=[(f, (0, 180. * float(pchip([q[0] for q in spin], [q[1] for q in spin], f)), 0)) for f in range(L + 1)])
    plain_swim(name, L, T, step=1, **kw)


m.swim = turning
m.swim('idle', 90, cycles=1, loop=True, bob=.03, spin=[(0, 0), (90, 2)])
H = 27
m.swim('attack', 72, {          # it draws back and spins up, shoots forward, goes in, bores, and pulls itself out
    'body': dict(loc=[(0, Z), (10, (0, .55, .10)), (18, (0, .80, .14)), (H, (0, -1.45, .02)), (H + 6, (0, -1.72, -.02)), (H + 14, (0, -1.95, -.02)), (56, (0, -.5, .06)), (72, Z)],
                 rot=[(0, Z), (10, (-4, 0, 0)), (18, (-5, 0, 0)), (H, (1, 0, 0)), (H + 14, (1, 0, 0)), (56, (-2, 0, 0)), (72, Z)]),
    'chest': dict(rot=[(0, Z), (H, Z)] + [(H + i, (0, 1.6 * (-1) ** (i // 2), 1.4 * (-1) ** (i // 2))) for i in range(2, 14, 2)] + [(H + 16, Z), (72, Z)]),
    **{b: dict(rot=[(0, Z), (12, (4, 0, 7)), (18, (3, 0, 9)), (H, (-3, 0, 0)), (H + 14, (-2, 0, 0)), (56, (2, 0, 0)), (72, Z)]) for b in m.tail},
    'pec1.L': dict(rot=[(0, Z), (14, (0, -16, 6)), (H, (0, 14, 30)), (H + 14, (0, 12, 28)), (56, (0, -8, 0)), (72, Z)]), 'pec1.R': dict(rot=[(0, Z), (14, (0, 16, -6)), (H, (0, -14, -30)), (H + 14, (0, -12, -28)), (56, (0, 8, 0)), (72, Z)]),
    'fx_bore': dict(scale=[(0, 0), (8, 0), (16, .85), (H, 1.05), (H + 13, 1.1), (H + 18, 0), (72, 0)], rot=[(f, (0, 32 * f, 0)) for f in range(73)]),
    'fx_hole': dict(scale=[(0, 0), (H - 1, 0), (H + 4, 1), (H + 12, 1.5), (H + 17, 0), (72, 0)], rot=[(0, Z), (72, (0, 170, 0))]),
    'fx_hole2': dict(scale=[(0, 0), (H + 3, 0), (H + 8, .8), (H + 15, 1.35), (H + 19, 0), (72, 0)], rot=[(0, Z), (72, (0, -170, 0))]),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 4, .8), (H + 13, 1.4), (H + 18, 0), (72, 0)], loc=[(0, Z), (H, Z), (H + 18, (0, .5, -.25)), (72, (0, .5, -.25))]),
}, cycles=3, gain=[(0, 1), (12, .7), (H, .5), (H + 14, .5), (72, 1)], extra=(H,), hit=H, spin=[(0, 0), (8, .6), (18, 5), (H, 11), (H + 14, 20), (56, 23.6), (72, 24)], rear=[(0, 1), (12, .5), (20, 0), (H + 14, 0), (62, .95), (72, 1)])
# it holds the turning drill before itself: whoever comes, comes into the spiral
m.bone('fx_guard', (0, -2.6, 1.2), (0, -2.6, 1.5), 'root')
m.add(shell(1.55).move(0, -.95, .75), 'fx_guard')
hold_ = lambda v: dict(rot=[(0, Z), (12, v), (45, v), (60, Z)])
m.swim('defend', 60, {
    'body': dict(loc=[(0, Z), (12, (0, .55, .22)), (26, (0, .6, .22)), (30, (0, .95, .24)), (38, (0, .6, .22)), (45, (0, .5, .22)), (60, Z)], rot=[(0, Z), (12, (-24, 0, 0)), (45, (-24, 0, 0)), (60, Z)]),
    **{b: hold_((-4, 0, 6)) for b in m.tail}, 'pec1.L': hold_((0, 20, 16)), 'pec1.R': hold_((0, -20, -16)),
    'fx_bore': dict(scale=[(0, 0), (6, 0), (14, 1), (44, 1), (52, 0), (60, 0)], rot=[(f, (0, 26 * f, 0)) for f in range(61)]),
    'fx_guard': dict(scale=[(0, 0), (6, 0), (13, 1), (26, 1), (29, 1.1), (35, 1), (45, 1), (51, 0), (60, 0)]),
}, cycles=1, gain=[(0, 1), (12, .4), (45, .4), (60, 1)], guard=(12, 45), spin=[(0, 0), (12, 3), (45, 15), (60, 16)])
plain_rise = m.swim
m.swim = lambda name, L, T, **kw: plain_rise(name, L, T, spin=[(0, 0), (30, 9), (46, 12.6), (L, 14)], **kw)      # it comes up through the table like a drill
rise(m, 64, z=3.4, back=.6, splash=1.1)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=60, pitch=17, fill=.92)
