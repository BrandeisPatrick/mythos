"""Drafts of December 25 (third round): two ideas each for shagrune and threscia, only as stills. The one the owner picks is built properly in blender/monsters.
    /opt/blender-venv/bin/python blender/decks/shark_drafts.py threscia_a --out=<folder>   ->  <folder>/<slug>_art.png"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shark import *

ICE = '#7fdcff'


def shot(m, pose, **card):
    """One still pose instead of clips. pose: {bone: (x, y, z) degrees}."""
    m.stance({})
    k = {b: dict(rot=r) for b, r in pose.items()} | {b: dict(scale=1) for b in m.bones if b.startswith('fx')}
    m.clip('idle', 2, {0: k, 1: k, 2: k}, loop=True)
    m.done(clip='idle', frame=1, **card)


# ------------------------------------------------------------------ shagrune
def shagrune_a():
    """A slim dark torpedo whose snout is a drill: a cone of teeth, wound in three threads to one point."""
    palette('#17304f', '#060d1a', '#3f6f9c')
    hull = Hull([(-1.15, 1.2, .30, .30, .30, 2), (-.85, 1.2, .37, .37, .36, 2), (-.3, 1.2, .41, .42, .40, 2), (.3, 1.2, .34, .36, .33, 2), (.9, 1.22, .20, .23, .19, 2), (1.5, 1.25, .09, .12, .09, 2), (1.95, 1.27, .05, .07, .05, 2)], nose=.10)
    m = Shark('shagrune', 'draft a', hull, [-.72, -.30, .10, .50, .90, 1.30, 1.95], type='', level=3, atk=0, defense=0, accent='#ff6a3a')
    m.body(coat(line=-.30, wobble=.05, every=.25, water=0, belly='#8fb0c6', hem='#081222', gill=dict(y=-.62, step=.075, low=-.40, high=.46, width=.026), eyes=(*hull.at(-.80, .34)[0], .05)), fine=.035, coarse=.06, cols=64)
    lamps(m, -.60, .075, low=-.40, high=.46, r=.008, colour='#ff6a3a')
    m.eye(-.80, .34, .050, brow=34, sink=.78, lid=66)
    # the drill
    Y0, Y1, R0 = -1.02, -3.25, .37
    rad = lambda k: R0 * (1 - k) ** .92 + .004
    core = lathe([(rad(k) * .86, k) for k in np.linspace(0, 1, 26)], 40, 1, sharp=180)
    core.v = np.stack([core.v[:, 0], Y0 + (Y1 - Y0) * core.v[:, 2], 1.2 + core.v[:, 1]], 1)
    core.f = [f[::-1] for f in core.f] if core.normals()[len(core.v) // 3] @ (core.v[len(core.v) // 3] - A(0, core.v[len(core.v) // 3][1], 1.2)) < 0 else core.f
    turns, starts = 3.1, 2

    def bore(t):
        k = (t.wy - Y0) / (Y1 - Y0)
        a = np.arctan2(t.wz - 1.2, t.wx)
        w = np.cos(starts * (a - 2 * math.pi * turns * k ** .85))
        t.paint(t.ramp(w, [(-1, '#ffa060'), (-.93, '#ff5a26'), (-.75, '#5a1412'), (-.5, '#140a14'), (.3, '#0c1626'), (1, '#1c3350')]))
    m.add(core.use('skin').surface('smooth').brush(bore), 'head')
    def thread(t):          # one tooth that winds round to the point: dark at the root, ivory at the cutting edge
        t.paint(t.ramp(t.x, [(0, '#101c30'), (.30, '#3a4a60'), (.52, '#c9b48e'), (.75, '#f6ecd6'), (1, '#ffffff')]))
    for s_ in range(starts):
        N = 560
        k = np.linspace(0, .985, N)
        a = 2 * math.pi * (turns * k ** .85 + s_ / starts)
        saw = (k * 46 * (1 + .5 * k)) % 1                       # its edge is cut into teeth that all point the way it turns
        h = (.25 * (1 - k) ** .75 + .012) * (.60 + .40 * (1 - saw) ** .8) * smoothstep(k, -.01, .05)
        rows, own = [], []
        for q, side in ((-.15, 1), (.35, 1), (.75, 1), (1, 1), (1, -1), (.75, -1), (.35, -1), (-.15, -1)):
            r = rad(k) * .92 + h * q
            th = .034 * (1 - k) ** .6 * (1 - max(q, 0)) + .003
            rows.append(np.stack([r * np.cos(a), Y0 + (Y1 - Y0) * k - .55 * h * max(q, 0) + side * th, 1.2 + r * np.sin(a)], 1))
            own.append(np.column_stack([np.full(N, max(q, 0)), k, k * 0]))
        F = [(i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j) for i in range(7) for j in range(N - 1)]
        g = Geo(np.vstack(rows), F, sharp=180)
        if g.normals()[N + 60] @ A(0, 1, 0) < 0:
            g.f = [x[::-1] for x in g.f]
        g.p0 = np.vstack(own)
        m.add(g.use('bone').surface('smooth').paint(IVORY).brush(thread), 'head')
    m.add(tube([A(.355 * math.cos(q), Y0 + .02, 1.2 + .355 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40)], .045, 10, 1, sharp=180).use('skin').surface('smooth').paint('#0e1a2e'), 'head')
    f = lambda **k: finish_fin(rays=1, tip='#ff6a3a', tip_at=.93, **k)
    m.fin('pec', [(.26, -.42, 1.08), (.66, -.18, .96), (1.06, .28, .86), (1.34, .86, .82)], [(.26, .10, 1.08), (.56, .24, .98), (.92, .54, .88), (1.32, .92, .82)], .08, f(under='#8fb0c6'), mirror=True)
    m.fin('dors', [(0, -.30, 1.54), (0, -.02, 1.84), (0, .30, 2.10), (0, .66, 2.26)], [(0, .32, 1.50), (0, .34, 1.70), (0, .48, 1.96), (0, .70, 2.25)], .08, f())
    m.fin('fluke', [(0, 2.62, .52), (0, 2.14, .82), (0, 1.80, 1.16), (0, 1.80, 1.36), (0, 2.18, 1.80), (0, 2.80, 2.28)], [(0, 2.66, .54), (0, 2.34, .92), (0, 2.12, 1.22), (0, 2.12, 1.32), (0, 2.42, 1.80), (0, 2.85, 2.27)], .10, f(both_ends=True), both_ends=True, spread=.5)
    shot(m, {'body': (12, -22, 0), 'tail1': (3, 0, 9), 'tail2': (3, 0, 13), 'tail3': (3, 0, 16), 'tail4': (2, 0, 14)}, yaw=48, pitch=20, fill=.92)


def rgb_(c):
    return tuple(mix(c, c, 0))


def shagrune_b():
    """A flat black blade that lies on the sea floor: two crescent wings, a fan of spines set up along the back, two lines of cold light."""
    palette('#0f1e33', '#04080f', '#2c5576')
    hull = Hull([(-1.75, .60, .10, .05, .045, 2.2), (-1.35, .60, .30, .12, .09, 2.2), (-.85, .60, .46, .18, .12, 2.2), (-.30, .60, .46, .20, .12, 2.1), (.25, .60, .30, .17, .11, 2), (.9, .62, .13, .11, .08, 2), (1.8, .66, .05, .05, .04, 2), (2.6, .70, .025, .025, .02, 2)], nose=.35)
    m = Shark('shagrune', 'draft b', hull, [-.95, -.45, .05, .55, 1.05, 1.55, 2.05, 2.6], type='', level=3, atk=0, defense=0, accent=ICE)

    def rough(t, back):
        d, _, k = t.cells(.06, 4, on='w', jitter=.7)
        t.light(.22, np.exp(-(d / .25) ** 2) * (k > .55) * back, '#6fa8cc')
    m.body(coat(line=-.45, wobble=.04, every=.2, water=0, belly='#5f86a6', hem='#04080f', pattern=rough, eyes=(*hull.at(-1.20, .62)[0], .04)), fine=.03, coarse=.06, cols=64)
    m.eye(-1.20, .62, .046, brow=26, sink=.72, lid=64, look=(0, -.4, .2))

    def wing(t, e):
        c = t.x
        t.paint(t.ramp(c, [(0, '#0b1626'), (.4, '#0f2036'), (1, '#1d4468')]))
        q = t.stripes(c * .0 + e, .085, .16, soft=.015) * smoothstep(c, .10, .5)
        t.shade(.5, q, '#03060c').light(.35, smoothstep(c, .93, .98), '#8fd0f0')
    pf = finish_fin(pattern=wing)
    m.fin('wing', [(.18, -1.10, .60), (.72, -.86, .60), (1.36, -.34, .62), (1.92, .42, .70), (2.22, 1.42, .84)], [(.18, .55, .60), (.62, .40, .60), (1.12, .56, .62), (1.66, .92, .70), (2.20, 1.50, .84)], .13, pf, mirror=True, chord=15, res=8)
    m.fin('pelv', [(.10, .72, .62), (.40, .90, .60), (.66, 1.36, .62)], [(.08, 1.20, .62), (.34, 1.18, .60), (.64, 1.42, .62)], .05, pf, mirror=True)
    m.fin('fluke', [(0, 2.35, .72), (0, 2.62, .98), (0, 3.05, 1.26)], [(0, 2.75, .68), (0, 2.82, .92), (0, 3.09, 1.24)], .04, pf)

    def blade_(t):
        c, s = t.x, t.y
        t.paint(t.ramp(s, [(0, '#0b1626'), (.45, '#1f3f5e'), (.80, '#8fb8d2'), (1, '#f0fbff')]))
        t.light(.6, smoothstep(-c, -.14, -.02) * smoothstep(s, .1, .5), '#c8f0ff')
    for i in range(8):
        k = i / 7
        y = -.98 + 1.95 * k
        h = 1.12 * math.sin(math.pi * (.20 + .72 * k)) ** 1.1 + .10
        z = float(hull.pos(y, math.pi / 2)[2]) - .03
        w = .13 * (.5 + h * .55)
        lean = .34 + .40 * k
        le = [(0, y - w, z), (0, y - w * .55 + lean * h * .25, z + h * .42), (0, y + lean * h * .72, z + h * .78), (0, y + lean * h * 1.30, z + h)]
        te = [(0, y + w, z), (0, y + w * .60 + lean * h * .25, z + h * .38), (0, y + w * .30 + lean * h * .74, z + h * .74), (0, y + .012 + lean * h * 1.30, z + h - .01)]
        m.fin(f'spine{i}', le, te, .055, lambda t: blade_(t), flare=1.3)
    # the lights: a row on each side, from the snout to the root of the tail, large in the middle
    for side in (1, -1):
        for i in range(17):
            k = i / 16
            y = -1.42 + 2.75 * k
            v = .66
            P, n = hull.at(y, v, side)
            r = .010 + .016 * math.sin(math.pi * k) ** .8
            g = ball((r, r * 2.0, r * .7), 12, 6).aim(P + n * .003, n / np.linalg.norm(n), (0, -1, 0)).paint('#d8f8ff').use('glow:' + ICE)
            m.ride(g)
    shot(m, {'body': (-10, -5, 0), 'tail1': (3, 0, 7), 'tail2': (5, 0, 10), 'tail3': (7, 0, 12), 'tail4': (8, 0, 12), 'tail5': (8, 0, 12)}, yaw=42, pitch=30, fill=.92)


# ------------------------------------------------------------------ threscia
def steel(t):
    """The scythe: dark at its back, forged clouds in the middle, one bright ground edge."""
    c, s = t.x, t.y
    t.paint(t.ramp(c, [(0, '#0a1526'), (.10, '#1c3654'), (.13, '#2c5478'), (.45, '#4d7ea6'), (.70, '#83b2d0'), (.74, '#f4fcff'), (1, '#ffffff')]))
    g = t.noise(.10, 7, 3, on='w', stretch=(1, 2.2, 2.2))
    t.shade(.16, np.clip(g, 0, 1) * (c < .72), '#12284a').light(.14, np.clip(-g, 0, 1) * (c < .72), '#c8e8fa')
    t.shade(.8, t.band(c, .72, .016, .005), '#0e1c34').shade(.7, t.band(c, .13, .014, .005), '#060d1a')


def threscia_a():
    """The tail is a scythe: a forged blade as large as the shark, raised over the head like the sting of a scorpion."""
    palette('#14284a', '#060d1c', '#3d6a98')
    hull = Hull([(-1.70, 1.0, .10, .08, .07, 2), (-1.42, 1.0, .20, .18, .15, 2), (-1.05, 1.0, .29, .28, .25, 2), (-.55, 1.0, .35, .35, .32, 2), (0, 1.0, .32, .33, .29, 2), (.55, 1.03, .20, .23, .19, 2), (1.05, 1.08, .11, .14, .11, 2), (1.55, 1.14, .075, .10, .075, 2)], nose=.30)
    m = Shark('threscia', 'draft a', hull, [-.85, -.42, .02, .40, .78, 1.16, 1.55], jaw=dict(y0=-1.48, y1=-1.02, w=.21, fade=.6), type='', level=6, atk=0, defense=0, accent='#9fdcff')
    m.body(coat(line=-.18, wobble=.08, every=.2, water=0, belly='#a9c4d6', hem='#081428', gill=dict(y=-.86, step=.060, low=-.42, high=.34, width=.018), eyes=(*hull.at(-1.26, .34)[0], .055), nose=(-1.58, -.25, .04)),
           fine=.028, coarse=.055, cols=60, up=.08, down=.05, head=-.7, inset=.018, chin=.07)
    m.gums(.012, colour='#2c2c50')
    m.teeth((13, 12), (.092, .076), wide=.55, thick=.38, hook=.42, lean=.32, sizes=(1., .74, .90, .66))
    m.eye(-1.26, .32, .052, brow=34, sink=.80, lid=64)
    f = lambda **k: finish_fin(rays=1, **k)
    m.fin('pec', [(.22, -.58, .88), (.66, -.34, .78), (1.12, .10, .72), (1.52, .78, .74)], [(.22, -.08, .88), (.56, .02, .80), (.98, .32, .74), (1.50, .84, .74)], .08, f(under='#a9c4d6'), mirror=True)
    m.fin('dors', [(0, -.30, 1.28), (0, -.10, 1.50), (0, .14, 1.66)], [(0, .14, 1.26), (0, .08, 1.42), (0, .18, 1.65)], .07, f())
    m.fin('pelv', [(.10, .62, .90), (.30, .76, .80), (.42, .98, .76)], [(.08, .92, .94), (.24, .94, .84), (.41, 1.02, .76)], .035, f(under='#a9c4d6'), mirror=True)
    # the shaft: the stem of the tail bends straight up; on it, at a hard angle, sits the blade and reaches forward over the head
    way = [A(0, 1.30, 1.11), A(0, 1.62, 1.18), A(0, 1.96, 1.44), A(0, 2.16, 1.90), A(0, 2.24, 2.42), A(0, 2.20, 2.92)]

    def shaft(t):
        t.paint(t.ramp(t.n[:, 1], [(-1, '#1f3f66'), (.2, '#14284a'), (1, '#0a1428')])).light(.2, np.abs(t.n[:, 0]), '#5f9ccc')
    m.add(tube(way, np.array([.085, .092, .088, .080, .078, .085]), 16, 6, sharp=180).use('skin').surface('smooth').brush(shaft), 'tail4')
    back = [(0, 2.52, 2.74), (0, 2.34, 3.16), (0, 1.72, 3.52), (0, .90, 3.62), (0, .05, 3.48), (0, -.80, 3.10), (0, -1.55, 2.48), (0, -2.02, 1.86)]
    edge = [(0, 2.30, 2.46), (0, 1.98, 2.46), (0, 1.46, 2.76), (0, .80, 2.98), (0, .06, 2.98), (0, -.72, 2.76), (0, -1.48, 2.31), (0, -2.01, 1.84)]
    m.fin('scythe', back, edge, .13, steel, chord=19, res=8, flare=1.0, mat='bone')
    e = spline(edge, 8)
    m.add(tube(e, .016 * np.sin(np.linspace(.35, math.pi - .1, len(e))) ** .5, 6, 1, sharp=180).paint('#e8faff').use('glow:' + ICE), 'tail4')
    m.fin('heel', [(0, 1.42, 1.16), (0, 1.68, .92), (0, 2.02, .70), (0, 2.36, .62)], [(0, 1.70, 1.22), (0, 1.88, 1.02), (0, 2.10, .82), (0, 2.37, .64)], .07, steel, mat='bone')
    shot(m, {'body': (-4, 0, 0), 'head': (4, 0, -8), 'neck': (3, 0, -8), 'chest': (0, 0, -5), 'tail1': (0, 0, 3), 'tail2': (0, 0, 4), 'jaw': (27, 0, 0)}, yaw=56, pitch=8, fill=.92)


def threscia_b():
    """The whole shark is one thin crescent, from the snout to the point of the tail; its outer edge cuts a glowing arc through the water."""
    palette('#122a50', '#050c1c', '#3f74a8')
    hull = Hull([(-2.60, 0, .05, .05, .04, 2), (-2.25, 0, .13, .13, .11, 2), (-1.75, 0, .21, .24, .20, 2), (-1.10, 0, .26, .34, .28, 2), (-.40, 0, .26, .37, .30, 2), (.35, 0, .22, .33, .26, 2), (1.05, 0, .16, .25, .20, 2), (1.75, 0, .10, .17, .14, 2), (2.45, 0, .06, .12, .10, 2)], nose=.55)
    J = [-1.75, -1.25, -.75, -.35, .05, .45, .85, 1.25, 1.65, 2.05, 2.45]
    m = Shark('threscia', 'draft b', hull, J, jaw=dict(y0=-2.34, y1=-1.86, w=.135, fade=.6), type='', level=6, atk=0, defense=0, accent='#9fdcff')
    m.body(coat(line=-.20, wobble=.05, every=.25, water=0, belly='#b4d0e2', hem='#081428', gill=dict(y=-1.62, step=.062, low=-.42, high=.40, width=.018), nose=(-2.44, -.2, .03)),
           fine=.032, coarse=.05, cols=60, up=.06, down=.04, head=-1.4, inset=.014, chin=.04)
    m.gums(.010, colour='#2c2c50')
    m.teeth((13, 12), (.066, .054), wide=.55, thick=.38, hook=.42, lean=.32, sizes=(1., .74, .90, .66))
    m.eye(-2.02, .34, .044, brow=30, sink=.80, lid=62)
    f = lambda **k: finish_fin(rays=1, **k)
    m.fin('pec', [(.17, -1.20, -.10), (.46, -.94, -.16), (.80, -.44, -.18), (1.05, .26, -.12)], [(.17, -.74, -.10), (.38, -.56, -.15), (.68, -.14, -.17), (1.03, .32, -.12)], .06, f(under='#b4d0e2'), mirror=True)
    m.fin('dors', [(0, -.66, .33), (0, -.40, .56), (0, -.06, .70)], [(0, -.20, .33), (0, -.18, .48), (0, -.03, .69)], .05, f())
    # the tail runs on into a blade
    L = 3.3
    u = np.linspace(0, 1, 13)
    y = 1.55 + L * u
    up = .080 * (1 - smoothstep(u, .35, 1.)) * (1 - u) ** .5 + .004
    dn = (.072 + .20 * smoothstep(u, .06, .34)) * (1 - u) ** .8 + .004

    def edge(t):
        c, s = t.x, t.y
        t.paint(t.ramp(c, [(0, PAL['deep']), (.35, PAL['main']), (.70, '#3f74a8'), (.80, '#c8ecff'), (1, '#ffffff')]))
        t.shade(.5, t.band(c, .765, .03, .008), '#081428')
        t.paint(PAL['main'], smoothstep(-s, -.10, .0) * .6)
    m.fin('whip', [(0, a, b) for a, b in zip(y, up)], [(0, a, -b) for a, b in zip(y, dn)], .12, edge, res=6, chord=15, flare=1.0)
    # one clean arc: everything is laid round a circle, back inside, belly and edge outside
    TURN = 212.
    RAD = (2.6 + 1.55 + L) / math.radians(TURN)

    def lay(P):
        P = np.asarray(P, float)
        a = P[..., 1] / RAD
        return np.stack([P[..., 0], (RAD - P[..., 2]) * np.sin(a), RAD - (RAD - P[..., 2]) * np.cos(a)], -1)
    for g in m.parts:
        g._p0()
        g.p0 = g._p0().copy()
        g.v = lay(g.v)
    m.bones = {b: (lay(h), lay(t), p) for b, (h, t, p) in m.bones.items()}
    for i, (r0, r1, a0, a1, al) in enumerate(((RAD + .10, RAD + .46, 206, 346, 1.), (RAD + .54, RAD + .62, 222, 332, .7))):
        m.add(crescent(r0, r1, a0, a1, colour='#2f9cf0', seg=70, alpha=al).rot(0, 0, 90).move(0, 0, RAD), m.bone(f'fx_arc{i}', (0, 0, 0), (0, 0, .3), 'body'))
    shot(m, {'body': (-14, -10, 0), 'jaw': (20, 0, 0)}, yaw=72, pitch=8, fill=.80)


if __name__ == '__main__':
    globals()[sys.argv[1]]()
