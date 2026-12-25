"""Medusync, Jellyfish of the Still Field: a white bell that floats over its own core, two rings of glass under it, eight threads of small beads that hang in the field."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Magnet('medusync', 'Medusync, Jellyfish of the Still Field', centre=(0, 0, 1.25), level=3, atk=1100, defense=1900, attribute='WATER', range='ranged',
           lore='It drifts through the server halls at night and sets every clock right as it passes. Nobody has ever heard it, only noticed the quiet.')

# the bell: white outside, black below, a hem of light
m.part('bell', (0, 0, 1.42), (0, 0, 1.66))
g = lathe([(0, 1.44), (.30, 1.43), (.50, 1.38), (.585, 1.355), (.615, 1.40), (.585, 1.54), (.47, 1.74), (.27, 1.875), (0, 1.92)], 44, 4, 180)
g.p0 = g.v.copy()


def bell(t):
    t.paint(t.ramp(t.n[:, 2], WHITE))
    t.shade(.4, t.hollow, '#6a7cc0')
    low = t.soft(-t.n[:, 2] - .05, .05) * t.soft(1.46 - t.z)
    w, r = np.arctan2(t.wx, -t.wy), np.hypot(t.wx, t.wy)
    # eight gores with a scalloped black hem, each with one line of light
    k = np.abs((w / (np.pi / 4)) % 1 - .5) * 2                              # 0 in the middle of a gore, 1 on the seam
    hem = 1.475 + .10 * k ** 2
    t.paint(INK, t.soft(hem - t.z)).paint(CYAN, t.soft(.010 - np.abs(t.z - hem - .012)) * (1 - low))
    t.paint('#b9c5da', t.soft(.006 - (1 - k) * r * np.pi / 8) * t.soft(t.z - hem - .02) * t.soft(r - .22))
    _, rim, _ = t.cells(.17, 5, jitter=.9)
    t.paint('#8ea4c4', t.soft((.045 - rim) * .17, .004) * smoothstep(t.wy, .05, .30) * t.soft(t.z - hem - .03) * t.soft(r - .24) * .7)
    d = t.soft(.225 - r) * t.soft(t.z - 1.7)                               # a black cap with the sign
    t.paint(t.ramp(t.n[:, 2], BLACK), d).paint(CYAN, t.soft(.009 - np.abs(r - .225)) * t.soft(t.z - 1.7))
    mark(t, t.wx, -t.wy, .33, t.soft(t.z - 1.8))
    t.paint(INK, low).paint(CYAN, low * t.soft(.012 - np.abs(r - .36)))


for g_ in (g,):                                                           # it hovers a hand's width over the upper ring
    g_.v[:, 2] += .085
m.put(g.use('bone').surface('smooth').paint('#f2f4f7'), 'bell', art=bell)
m.bone('fx_core', (0, 0, 1.20), (0, 0, 1.4), 'rig'); m.links['fx_core'] = None
m.add(egg((.17, .17, .15), (0, 0, 1.20), 26, 14).use(LIGHT).paint('#dffbff'), 'fx_core')
h = egg(.25, (0, 0, 1.20), 22, 12); h.paint(CYAN); h.col[:, 3] = .22
m.add(h.use('fx'), 'fx_core')

# two rings of black glass round the core; the upper one carries the eyes
for i, (z, R, r) in enumerate(((1.19, .43, .066), (.985, .285, .050))):
    n = f'collar{i}'
    m.part(n, (0, 0, z + .08), (0, 0, z), 'rig', 1. + .3 * i)
    a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
    g = ring(R, 0, 48, section=[(np.cos(q) * r * .8, np.sin(q) * r * 1.25) for q in a], sharp=180)
    g.p0 = g.v.copy()

    def col(t, R=R, z=z, i=i):
        t.paint(t.ramp(t.n[:, 2], BLACK)); shine(t)
        w = np.arctan2(t.wx, -t.wy)
        t.paint(CYAN, t.soft(.008 - np.abs(t.wz - z)) * t.soft((np.abs(w) - .85) * R) * t.soft(np.hypot(t.wx, t.wy) - R))
        k = np.abs((w / (np.pi / 4)) % 1 - .5)
        t.paint(WHITE[3][1], t.soft((k - .39) * R * .78) * t.soft((np.abs(w) - .85) * R))
    m.put(g.use('bone').surface('smooth').move(0, 0, z), n, art=col)
m.eyes((.165, -.448, 1.20), (.36, -1, .05), .085, 14, 'collar0')
m.link('bell', (0, 0, 1.375), (0, 0, 1), .33, 'rig', 'bell', gap=.075, veil=.30)

# eight threads: four long ones of white blades, four short ones of beads; all hang from the lower light
chains = []
for i in range(8):
    a = 2 * np.pi * (i + .5) / 8
    d, long = A(np.sin(a), -np.cos(a), 0), i % 2 == 0
    p, prev, names = 'collar1' if not long else 'collar0', None, []
    R0 = .43 if long else .27
    n = 3
    for k in range(n):
        c = d * (R0 + (.10 if long else .02) * (k + 1) * (1 if k < 2 else .7)) + A(0, 0, (1.00 if long else .80) - k * (.255 if long else .20))
        b = f'thread{i}_{k}'
        j = c + A(0, 0, .13 if long else .10)
        m.part(b, tuple(j), tuple(c), p, .28)
        s_ = (1 - .22 * k)
        if long:
            g = pebble([c + A(0, 0, .085 * s_), c, c - A(0, 0, .085 * s_) + d * .01], [(.050 * s_, .028), (.066 * s_, .034), (.036 * s_, .022)], 2.3, 14, 4, up=tuple(d))
            m.put(g, b, art=ceramic(extra=lambda t, z=c[2], s_=s_: (t.paint(INK, t.soft(z - .045 * s_ - t.wz)), t.paint(CYAN, t.soft(.008 - np.abs(t.wz - z + .036 * s_))))) if k < 2 else glass())
        else:
            m.put(egg((.050 * s_,) * 3, c, 14, 9), b, art=glass() if k % 2 == 0 else ceramic())
        names.append(b); p = b
    chains.append(names)

m.beam('ray', (0, -.35, 1.20), (0, -6.4, 1.45), .13, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
for i in range(3):
    m.halo(f'pulse{i}', (0, -.9, 1.20), .55, c=CYAN, w=.08)
m.halo('hit', (0, -6.4, 1.45), .75, c=CYAN, disc=.30)
m.bubble((1.05, 1.05, 1.10), (0, 0, 1.12))

m.stance({'rig': dict(loc=(0, 0, 0))})
sway = [dict(bones=c, axis='x' if i % 2 else 'y', amp=9, cycles=1, lag=.14, phase=i / 8) for i, c in enumerate(chains)]
bell_ = lambda z, k=1.: {'bell': dict(loc=(0, 0, z)), 'fx_bell': dict(loc=(0, 0, z * .5), scale=k)}
out = lambda a: {c[0]: dict(rot=(-a * np.cos(2 * np.pi * (i + .5) / 8) * -1, a * np.sin(2 * np.pi * (i + .5) / 8) * -1, 0)) for i, c in enumerate(chains)}
m.play('idle', 96, {24: add_pose({'rig': dict(loc=(0, 0, .09))}, bell_(-.05, 1.12), {'collar1': dict(loc=(0, 0, .03))}), 48: add_pose({'rig': dict(loc=(0, 0, .03))}, bell_(.06, .92), {'collar1': dict(loc=(0, 0, -.03))}),
                    72: add_pose({'rig': dict(loc=(0, 0, .08))}, bell_(-.04, 1.1))}, wave=sway, loop=True, light={24: 1.12, 48: .94, 72: 1.1})
fly = lambda i, f: {f: dict(loc=(0, .3, 0), scale=HID), f + 3: dict(loc=(0, .1, 0), scale=.5), f + 14: dict(loc=(0, -5.1, .22), scale=1.25), f + 18: dict(loc=(0, -5.5, .25), scale=HID)}
K = {14: add_pose({'rig': dict(loc=(0, .30, .22), rot=(-14, 0, 0))}, bell_(.20, 1.35), out(26), {'collar1': dict(loc=(0, 0, -.10))}),
     22: add_pose({'rig': dict(loc=(0, .32, .25), rot=(-16, 0, 0))}, bell_(.24, 1.45), out(32), {'collar1': dict(loc=(0, 0, -.12))}),
     28: add_pose({'rig': dict(loc=(0, -.18, .02), rot=(14, 0, 0))}, bell_(-.06, .8), out(-14)),
     38: add_pose({'rig': dict(loc=(0, .02, .08), rot=(4, 0, 0))}, bell_(.06), out(6)), 50: add_pose({'rig': dict(loc=(0, .02, .05))}, bell_(-.02))}
for i in range(3):
    for f, v in fly(i, 25 + 6 * i).items():
        K.setdefault(f, {})[f'fx_pulse{i}'] = v
m.play('attack', 70, K, fxk={'ray': {26: 0, 31: (.6, 1, .6), 38: (1, 1, 1), 46: (.02, 1, .02), 47: 0}, 'hit': {29: 0, 36: 1, 48: 1.2, 58: 0}}, wave=[{**w, 'amp': 6} for w in sway], light={22: 1.3, 30: .9}, hit=31)
m.guard(58, extra=add_pose(bell_(-.10, .9), out(-8)))
m.rise(57, 2)

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='attack', frame=20, yaw=28, pitch=6, zoom=1.15))
