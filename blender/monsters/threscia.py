"""Threscia, Scythe of the Shoal: the thresher. Half of the animal is its tail; it brakes with its great breast fins, dips its head and lets the tail come over it like a whip."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from shark import *

palette('#1c72c6', '#134690', '#83cdf2')

hull = Hull([(-1.42, 1.32, .12, .11, .09, 2), (-1.18, 1.30, .20, .19, .17, 2), (-.9, 1.28, .29, .29, .27, 2.05), (-.5, 1.27, .37, .37, .37, 2.05), (-.05, 1.27, .38, .38, .38, 2), (.4, 1.29, .29, .31, .27, 2),
             (.8, 1.33, .165, .19, .15, 2), (1.10, 1.37, .10, .12, .09, 2), (1.40, 1.42, .06, .09, .06, 2)], nose=.24)
m = Shark('threscia', 'Threscia, Scythe of the Shoal', hull, [-.62, -.30, .05, .38, .70, .98, 1.40], jaw=dict(y0=-1.15, y1=-.82, w=.20, fade=.6),
          type='Thresher', level=6, atk=2300, defense=2000, accent='#ff6a3a', range='ranged',
          lore='The herring call it weather. One moment the water is clear, the next there is a sound like a sail tearing, and the shoal is smaller.')
m.style = dict(yaw=5, tail=9, curve=30, droop=2, lag=.5, gape=15, fins=dict(pec1=1, pec2=1.5))


def current(t, back):
    """The current it swims in: broad bands of lighter water that wind once around the back and run together in the tail."""
    for i in range(4):
        a = t.x - (1.02 - .78 * smoothstep(t.y, -.75 + .30 * i, .85 + .22 * i)) - .05 * np.sin(t.y * 6 + i)
        w = (.060 - .006 * i) * smoothstep(t.y, -.80 + .30 * i, -.25 + .30 * i)
        m_ = t.soft(w - np.abs(a), .012) * back * (t.wx * (1 if i % 2 else -1) > -.03)
        m_ = m_ * smoothstep(np.hypot(t.wx, t.y + .40), .19, .24)
        t.paint('#8fdcf2', m_ * .75).raise_(.004, m_)
        t.paint('#f0fbff', t.soft(.011 - np.abs(a - w * .8)) * back * smoothstep(np.hypot(t.wx, t.y + .40), .19, .24) * (w > .02) * (t.wx * (1 if i % 2 else -1) > -.03))


def shimmer(t, back):
    """Flecks of light along the water line, larger below and smaller above, as on a real thresher; a silver patch over the breast fin."""
    v, y = t.x, t.y
    for size, every, seed, lo, hi in ((.030, .16, 4, -.10, .16), (.017, .11, 9, .06, .34)):
        p, k = t.spots(every, size, seed, on=(t.wx * 0, y, v * .42), vary=.6)
        t.light(.62, p * back * (v > lo) * (v < hi) * (k > .25), '#dff0fc')
    current(t, back)
    p = t.soft(.17 - np.hypot((y + .02) * .75, (v + .16) * .42) + t.noise(.12, 5, 1) * .03, .015) * (y > -.42)
    t.light(.8, p, MILK)


skin = coat(line=lambda y: -.06 + .05 * np.sin(y * 6) - .10 * np.exp(-((y - .15) / .2) ** 2), wobble=.09, every=.18, pattern=shimmer, gill=dict(y=-.66, step=.052, low=-.46, high=.26, width=.016),
            mark=dict(at=(0, -.40), size=.34), seam=(-.3, 1.3, .24), eyes=(*hull.at(-1.03, .36)[0], .070), nose=(-1.30, -.30, .045))
m.body(skin, fine=.028, coarse=.055, cols=60, up=.08, down=.05, head=-.5, inset=.018, chin=.06)
m.gums(.014)
m.teeth((14, 12), (.045, .038), wide=.75)
m.eye(-1.03, .36, .070, brow=15, sink=.78, pupil=.30)

pec = m.finbones('pec', [(.30, -.25, 1.12), (.74, .02, 1.00), (1.14, .42, .92), (1.36, .80, .90)], 'chest')
m.fin('pec', [(.23, -.40, 1.13), (.62, -.24, 1.02), (1.03, .10, .93), (1.30, .52, .89), (1.42, .88, .90)], [(.23, .08, 1.12), (.52, .12, 1.03), (.90, .34, .95), (1.22, .68, .90), (1.40, .93, .90)], .085, finish_fin(under=MILK, tip=CORAL, tip_at=.88, rays=1), pec, mirror=True)
d = m.finbones('dors', [(0, .0, 1.60), (0, .16, 1.92), (0, .28, 2.14)], 'chest', '')
m.fin('dors', [(0, -.18, 1.60), (0, .0, 1.82), (0, .15, 2.02), (0, .30, 2.17)], [(0, .30, 1.56), (0, .22, 1.72), (0, .23, 1.94), (0, .34, 2.16)], .085, finish_fin(tip=CORAL, tip_at=.80, rays=1), d)
m.fin('pelv', [(.10, .50, 1.12), (.25, .60, 1.02), (.32, .72, .97)], [(.08, .76, 1.16), (.20, .74, 1.05), (.31, .78, .97)], .04, finish_fin(under=MILK), mirror=True)

# the tail: a scythe of five bones, longer than the body, with bands that grow wider to the tip
pts = [(0, 1.10, 1.42), (0, 1.52, 1.72), (0, 1.98, 2.10), (0, 2.46, 2.42), (0, 2.96, 2.60), (0, 3.42, 2.64)]
whip = m.finbones('whip', pts, m.tail[-1], '')


def water(t):
    """The scythe is a wave that has not yet broken: deep blue where it leaves the body, green light within, a crest of foam along the back edge."""
    c, u = t.x, t.y
    t.paint(t.ramp(u, [(0, PAL['main']), (.22, '#1f7fd0'), (.55, '#3fb4de'), (.85, '#9be6f0'), (1, '#e8fbff')]))
    t.shade(.35, 1 - smoothstep(c, .0, .22), PAL['deep'])
    for i in range(3):          # lines of flow
        t.light(.45, np.exp(-((c - (.25 + .17 * i) - .05 * np.sin(u * 14 + i)) / .022) ** 2) * smoothstep(u, .08, .3), '#dff8ff')
    crest = c - (.80 - .10 * np.abs(np.sin(u * 26)) - .10 * u)
    foam = smoothstep(crest, -.012, .012) * smoothstep(u, .14, .26)
    t.shade(.35, np.exp(-((crest + .03) / .03) ** 2) * smoothstep(u, .14, .26), '#0f5a9c')
    t.paint('#f6fdff', foam).raise_(.005, foam)
    t.shade(.4, t.hollow, PAL['deep'])


def scythe():
    """Broad and flat: it leaves the body upright like any tail, turns over by a quarter and lies as a blade above the back, its point hooked to one side."""
    C = np.array([(0, 1.18, 1.40), (0, 1.52, 1.72), (.03, 1.98, 2.10), (.10, 2.46, 2.42), (.10, 2.96, 2.60), (-.12, 3.36, 2.64), (-.42, 3.62, 2.64)])
    w = np.array([.17, .19, .33, .42, .40, .27, .06])
    turn = np.radians([0, 25, 62, 85, 90, 90, 90])
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.cross(T, A(1, 0, 0))
    d = up * np.cos(turn)[:, None] * -np.sign(up[:, 1:2] * -1 + 1e-9) + A(1, 0, 0) * np.sin(turn)[:, None]
    return C - d * w[:, None], C + d * w[:, None]


m.fin('whip', *scythe(), .13, water, whip, hold=.12, res=7, chord=14, flare=1.4)
m.fin('flukeL', [(0, 1.06, 1.36), (0, 1.26, 1.16), (0, 1.48, 1.02)], [(0, 1.38, 1.38), (0, 1.42, 1.22), (0, 1.55, 1.04)], .07, finish_fin(tip=CORAL, tip_at=.76), hold=.2)
m.style['soft'] = [(b, 3.2 + .45 * i, 4 + 1.2 * i) for i, b in enumerate(whip)]
m.style['lay'] = {b: (r, 0, 0) for b, r in zip(whip, (56, 42, 24, 16, 8))}
m.style['hold'] = {'head': (-4, 0, 0), 'neck': (-3, 0, 0)}

pool(m, 1.1)
SH = [(-5.6, 1.55), (-4.9, 1.15), (-6.2, .95)]
for i, (y, r) in enumerate(SH):          # the wave the whip throws: three upright blades of water that fly one behind the other
    n = f'fx_blade{i + 1}'
    m.bone(n, (0, y, 1.35), (0, y, 1.65), 'root')
    m.add(crescent(r * .62, r, -62, 242 - 180 + 62, colour='#5fb8f4', seg=36).rot(0, -90, 0).rot(0, 0, 90).rot(0, (0, 28, -28)[i], 0).move(0, y, 1.35), n)
m.bone('fx_splash', (0, -6., 1.2), (0, -6., 1.5), 'root')
m.add(drops(16, .9, (.022, .055), 5, shape=lambda r: A(r.uniform(-.9, .9), r.uniform(-.5, .4), r.uniform(-.6, .8))).move(0, -6., 1.3), 'fx_splash')
m.bone('fx_arc', (0, .2, 1.6), (0, .2, 1.9), 'root')
m.add(crescent(2.0, 2.75, 40, 168, seg=36).rot(0, 0, 90).move(0, .2, 1.4), 'fx_arc')

m.stance({})
Z = (0, 0, 0)
m.swim('idle', 90, cycles=1, loop=True)
C, H = 26, 34         # the crack of the whip, and the moment the water arrives
fly = lambda a, i: dict(scale=[(0, 0), (C - 1 + a, 0), (C + 3 + a, .75), (H + a, 1), (H + 5 + a, 1.15), (H + 10 + a, 0), (74, 0)], loc=[(0, (0, 4.2, .5)), (C - 1 + a, (0, 4.2, .5)), (H + a, Z), (H + 10 + a, (0, -.9, 0)), (74, (0, -.9, 0))])
m.swim('attack', 74, {
    'body': dict(loc=[(0, Z), (12, (0, .5, -.1)), (20, (0, -.5, .1)), (C, (0, -.55, .45)), (32, (0, -.5, .42)), (48, (0, -.2, .1)), (74, Z)],
                 rot=[(0, Z), (12, (-12, 0, 0)), (20, (12, 0, 0)), (C, (46, 0, 0)), (32, (42, 0, 0)), (48, (6, 0, 0)), (60, (-4, 0, 0)), (74, Z)]),
    'neck': dict(rot=[(0, Z), (C, (-8, 0, 0)), (34, (-8, 0, 0)), (54, Z), (74, Z)]), 'head': dict(rot=[(0, Z), (C, (-14, 0, 0)), (34, (-14, 0, 0)), (54, Z), (74, Z)]),
    **{b: dict(rot=[(0, Z), (12, (-9, 0, 0)), (19, (-6, 0, 0)), (C, (24, 0, 0)), (32, (14, 0, 0)), (50, (2, 0, 0)), (74, Z)]) for b in m.tail},
    **{b: dict(rot=[(0, Z), (12, (-10 - 3 * i, 0, 0)), (18 + i, (-16 - 2 * i, 0, 0)), (C + i // 2, (20 + 4 * i, 0, 0)), (33 + i, (12, 0, 0)), (50 + i, (-2, 0, 0)), (74, Z)]) for i, b in enumerate(whip)},
    'pec1.L': dict(rot=[(0, Z), (12, (0, 14, 0)), (20, (0, -20, -20)), (34, (0, -22, -22)), (54, (0, 6, 0)), (74, Z)]), 'pec1.R': dict(rot=[(0, Z), (12, (0, -14, 0)), (20, (0, 20, 20)), (34, (0, 22, 22)), (54, (0, -6, 0)), (74, Z)]),
    'fx_arc': dict(scale=[(0, 0), (C - 5, 0), (C, 1), (C + 4, 1.05), (C + 8, 0), (74, 0)]),
    'fx_blade1': fly(0, 0), 'fx_blade2': fly(3, 1), 'fx_blade3': fly(1, 2),
    'fx_splash': dict(scale=[(0, 0), (H - 1, 0), (H + 5, 1), (H + 12, 1.4), (H + 16, 0), (74, 0)], loc=[(0, Z), (H, Z), (H + 16, (0, 0, -.5)), (74, (0, 0, -.5))]),
}, cycles=2, gain=[(0, 1), (12, .4), (34, .3), (54, 1), (74, 1)], extra=(C, C + 1, C - 1), hit=H, rear=[(0, 1), (12, .55), (20, 0), (44, 0), (64, .95), (74, 1)])
guard(m, 60, turn=34, roll=10, R=1.35, at=(0, -.55, 1.25), **{b: dict(rot=[(0, Z), (12, (0, 0, 24)), (45, (0, 0, 24)), (60, Z)]) for b in whip})      # the tail folds round it
rise(m, 68, z=2.8)

if __name__ == '__main__':
    m.done(clip='idle', frame=0, yaw=45, pitch=38)
