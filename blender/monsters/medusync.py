"""Medusync, Jellyfish of the Still Field: one whole deep-sea jellyfish of dark steel. A ribbed bell with a hem of light, four ruffled arms, twelve long threads. No face."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('medusync', 'Medusync, Jellyfish of the Still Field', centre=(0, 0, 2.0), level=3, atk=1100, defense=1900, attribute='WATER', range='ranged',
          lore='It drifts through the server halls at night and sets every clock right as it passes. Nobody has ever heard it, only noticed the quiet.')
Z0, R0 = 1.80, .92                                                          # height and radius of the hem
TAU = 2 * np.pi
m.bone('bell', (0, 0, 2.05), (0, 0, 2.5), 'rig')
m.bone('skirt', (0, 0, 2.0), (0, 0, 2.2), 'bell')
m.bone('heart', (0, 0, 2.05), (0, 0, 1.8), 'bell')

# ---- the bell: twenty-four ribs, a hem in scallops
prof = [(0, 1.93), (.22, 1.92), (.50, 1.86), (.74, 1.79), (.88, 1.745), (.925, 1.775), (.935, 1.86), (.90, 2.03), (.80, 2.24), (.62, 2.42), (.38, 2.53), (.16, 2.565), (0, 2.57)]
g = lathe(prof, 96, 4, 180)
g.p0 = g.v.copy()
w, r = np.arctan2(g.v[:, 0], -g.v[:, 1]), np.hypot(g.v[:, 0], g.v[:, 1])
out = smoothstep(g.v[:, 2], 1.78, 1.95) * smoothstep(r, .2, .55)
hem = smoothstep(r, .70, .93) * (1 - smoothstep(g.v[:, 2], 1.80, 2.0))
swell = np.abs(np.cos(w * 12))
g.v[:, :2] *= (1 + .030 * out * (swell - .5) + .03 * hem * np.abs(np.cos(w * 6)))[:, None]
g.v[:, 2] -= hem * .085 * np.abs(np.cos(w * 6))


def bell(t):
    w, r, z = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y), t.z
    steel(t, [(-1, '#081226'), (-.3, '#0f2040'), (.15, '#183357'), (.55, '#2f5c8a'), (.9, '#6fa6cc'), (1, '#9ccbe4')])
    top_ = t.soft(t.n[:, 2] + .15, .05)
    k12 = np.abs((w / TAU * 24) % 1 - .5) * 2                               # 1 on a rib, 0 in the groove between
    e = (1 - k12) * r * TAU / 48
    on = top_ * t.soft(r - .34) * t.soft(z - 1.86)
    t.shade(.55, t.soft(.030 - e, .02) * on, '#081a44').raise_(-.007, t.soft(.016 - e, .008) * on)
    k = np.abs((w / TAU * 12 + .5) % 1 - .5) / 12 * TAU * r                  # a vein of light in every second rib, that fades upwards
    v = t.soft(.0085 - k) * t.soft(t.wz * 0 + 1) * on * (1 - smoothstep(z, 2.10, 2.40))
    t.paint(CYAN, v)
    # four loops of light in the crown, as in a moon jelly
    a4 = np.abs((w / TAU * 4) % 1 - .5) / 4 * TAU
    loop = np.abs(np.hypot((r - .20) / 1.25, (a4) * .20 * 0 + np.sin(a4) * r) - .078)
    cap = t.soft(z - 2.30)
    t.paint('#0c1c38', t.soft(.40 - r) * cap * .75)
    t.paint(CYAN_LO, t.soft(.026 - loop) * cap).paint(CYAN, t.soft(.013 - loop) * cap).paint(CYAN_HI, t.soft(.005 - loop) * cap)
    groove(t, r - .405, .009, True, cap)
    # the hem: a dark band, one line of light over it, pale below
    h = 1.86 - .05 * np.abs(np.cos(w * 6))
    t.paint('#0a1730', t.soft(h - z) * top_)
    t.paint(CYAN, t.soft(.010 - np.abs(z - h - .012)) * top_).paint(CYAN_HI, t.soft(.004 - np.abs(z - h - .012)) * top_)
    low = t.soft(-t.n[:, 2] - .2, .08) * t.soft(1.95 - z)
    t.paint(t.ramp(r, [(.1, '#3bb9de'), (.45, '#135078'), (.9, '#0a1c3c')]), low)
    t.paint(CYAN, low * t.soft(.008 - k) * t.soft(r - .30))


sk = smoothstep(np.hypot(g.v[:, 0], g.v[:, 1]), .45, .90) * (1 - smoothstep(g.v[:, 2], 1.95, 2.45))
m.mix(g.use('metal').surface('smooth').paint('#1b2b44'), bell, bell=1 - sk, skirt=sk)

# ---- the light inside, low in the bell
m.bone('fx_core', (0, 0, 1.86), (0, 0, 2.0), 'heart'); m.links['fx_core'] = None
m.add(egg((.21, .21, .16), (0, 0, 1.82), 26, 14).use(LIGHT).paint('#dffbff'), 'fx_core')
h = egg((.34, .34, .26), (0, 0, 1.80), 22, 12); h.paint(CYAN); h.col[:, 3] = .20
m.add(h.use('fx'), 'fx_core')

# ---- four broad arms with ruffled edges, one piece each
arms = []
for i in range(4):
    a = TAU * (i + .5) / 4
    d, side = A(np.sin(a), -np.cos(a), 0), A(np.cos(a), np.sin(a), 0)
    P = lambda s: d * (.17 + .05 * np.sin(s * 5 + i)) + A(0, 0, 1.80 - s * 1.30) + side * .05 * np.sin(s * 6 + i * 2)
    n = [m.bone(f'arm{i}_{k}', P(k / 4), P((k + 1) / 4), 'heart' if k == 0 else f'arm{i}_{k - 1}') for k in range(4)]
    arms.append(n)
    S, C_, v, uv = 40, 13, [], []
    for s_ in np.linspace(0, 1, S):
        wide = .155 * np.sin(np.pi * min(s_ * .85 + .14, 1)) ** .7 * (1 - .55 * s_)
        for q in np.linspace(-1, 1, C_):
            ruff = .050 * abs(q) ** 1.6 * np.sin(s_ * 30 + (1.6 if q > 0 else 0) + i) * (1 - .4 * s_)
            v.append(P(s_) + side * q * wide + d * ruff + A(0, 0, .02 * abs(q) ** 2 * np.cos(s_ * 30)))
            uv.append((q * wide, s_, abs(q)))
    f = [(x * C_ + y, x * C_ + y + 1, (x + 1) * C_ + y + 1, (x + 1) * C_ + y) for x in range(S - 1) for y in range(C_ - 1)]
    g = Geo(np.array(v), f, sharp=180); g.p0 = np.array(uv)
    g.solidify(.016)

    def frill(t):
        t.paint(t.ramp(t.y, [(0, '#1c4a74'), (.35, '#4d93bd'), (.8, '#a9dcee'), (1, '#dff6fb')]))
        t.shade(.4, t.soft(.45 - t.z, .15), '#0d2a5a')
        t.paint(CYAN_HI, t.soft((t.z - .90) * .12) * .9)
        t.paint(CYAN, t.soft(.007 - np.abs(t.x)) * t.soft(.85 - t.y))
    m.add(g.use('skin').surface('smooth').brush(frill), bones=n, power=5)

# ---- twelve long threads that hang from the hem, thick at the root, ending in a bead of light
threads = []
for i in range(12):
    a = TAU * (i + .5) / 12
    d, L = A(np.sin(a), -np.cos(a), 0), (1.50, 1.18, 1.36)[i % 3]
    side = A(np.cos(a), np.sin(a), 0)
    P = lambda s: d * (.86 + .13 * np.sin(s * 2.6) - .10 * s) + A(0, 0, 1.79 - s * L) + side * .07 * np.sin(s * 4.5 + i * 1.3)
    n = [m.bone(f'thread{i}_{k}', P(k / 4), P((k + 1) / 4), 'skirt' if k == 0 else f'thread{i}_{k - 1}') for k in range(4)]
    threads.append(n)
    g = tube([P(q) for q in np.linspace(0, 1, 9)], list(np.interp(np.linspace(0, 1, 9), [0, .1, .5, 1], [.034, .040, .024, .010])), sides=9, res=4, sharp=180)

    def cord(t, L=L):
        t.paint(t.ramp(t.z / L, [(0, '#0e1f3e'), (.5, '#235180'), (.85, '#4fa9cf'), (1, '#d8f6fc')]))
        t.paint(CYAN, t.soft(.012 - np.abs(((t.z + .05) / .24) % 1 - .5) * .24) * t.soft(t.z - .12) * t.soft(L * .8 - t.z))
    m.add(g.use('bone').surface('smooth').brush(cord), bones=n, power=6)

# ---- effects
m.beam('ray', (0, -.22, 1.90), (0, -6.4, 1.45), .17, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
for i in range(3):
    m.halo(f'pulse{i}', (0, -1.0, 1.80), .75, c=CYAN, w=.08)
m.halo('hit', (0, -6.4, 1.45), .85, c=CYAN, disc=.30)
m.bubble((1.35, 1.35, 1.30), (0, 0, 1.62))

# ---- moves: it swims, the bell opens and closes, everything below follows
m.stance({'rig': dict(rot=(-7, 5, 0))})
sway = [dict(bones=c, axis='xy'[i % 2], amp=8, cycles=1, lag=.13, phase=i / 12) for i, c in enumerate(threads)] + [dict(bones=c, axis='yx'[i % 2], amp=7, cycles=1, lag=.15, phase=i / 4) for i, c in enumerate(arms)]


def pump(k):
    """k > 0: the bell closes and stretches, k < 0: it opens wide."""
    return {'skirt': dict(scale=(1 - .20 * k, 1 + .10 * k, 1 - .20 * k)), 'bell': dict(scale=(1 - .05 * k, 1 + .10 * k, 1 - .05 * k))}


def flare(a, arm=.5):
    """All threads swing outwards by a degrees (arms by a share of it)."""
    out = {}
    for i, c in enumerate(threads):
        q = TAU * (i + .5) / 12
        for k, s_ in ((0, 1.), (1, .5), (2, .35)):
            out[c[k]] = (-a * s_ * np.cos(q) * 1., -a * s_ * np.sin(q) * 1., 0)
    for i, c in enumerate(arms):
        q = TAU * (i + .5) / 4
        out[c[0]] = (-a * arm * np.cos(q), -a * arm * np.sin(q), 0)
    return out


m.play('idle', 110, {18: add_pose({'rig': dict(loc=(0, 0, .02))}, pump(.75), flare(-5)), 36: add_pose({'rig': dict(loc=(0, 0, .17), rot=(1, -1, 0))}, pump(.1), flare(3)),
                     72: add_pose({'rig': dict(loc=(0, 0, .08), rot=(0, 1, 0))}, pump(-.45), flare(8)), 94: add_pose({'rig': dict(loc=(0, 0, .01))}, pump(-.15), flare(3))}, wave=sway, loop=True, light={18: 1.2, 72: .92})
fly = lambda i, f: {f: dict(loc=(0, .35, 0), scale=HID), f + 1: dict(loc=(0, .2, 0), scale=.45), f + 4: dict(loc=(0, -1.6, -.10), scale=.95), f + 8: dict(loc=(0, -4.7, -.32), scale=1.15), f + 10: dict(loc=(0, -5.2, -.35), scale=HID)}
K = {12: add_pose({'rig': dict(loc=(0, .20, .02), rot=(-10, 0, 0))}, pump(.9), flare(-10)),
     21: add_pose({'rig': dict(loc=(0, .10, .34), rot=(-56, -4, 0))}, pump(-1.), flare(44, .9)),
     25: add_pose({'rig': dict(loc=(0, -.22, .32), rot=(-66, -4, 0))}, pump(.75), flare(-6, -.4)),       # the bell snaps shut and squeezes the ray out of it
     29: add_pose({'rig': dict(loc=(0, .42, .36), rot=(-54, -4, 0))}, pump(.35), flare(66, 1.35)),       # and every arm is thrown back by the shot
     34: add_pose({'rig': dict(loc=(0, .50, .34), rot=(-52, -2, 0))}, pump(-.25), flare(40, .9)),
     41: add_pose({'rig': dict(loc=(0, .24, .24), rot=(-40, 0, 0))}, pump(.45), flare(12, .5)),
     50: add_pose({'rig': dict(loc=(0, .06, .14), rot=(-18, 0, 0))}, pump(-.5), flare(16)), 61: add_pose({'rig': dict(loc=(0, 0, .04))}, pump(.3), flare(-3))}
for i in range(3):
    for f, v in fly(i, 23 + 2 * i + i // 2).items():
        K.setdefault(f, {})[f'fx_pulse{i}'] = v
m.play('attack', 74, K, fxk={'ray': {23: 0, 24: (.5, .15, .5), 28: (1.1, 1, 1.1), 31: (1.35, 1, 1.35), 35: (.8, 1, .8), 37: (.02, 1, .02), 38: 0}, 'hit': {29: 0, 33: 1, 38: 1.15, 44: 0}}, wave=[{**w_, 'amp': 5} for w_ in sway], light={21: 1.5, 28: 1.1}, hit=31)
m.play('defend', 60, {9: add_pose({'rig': dict(loc=(0, .05, -.10))}, pump(1.1), flare(-16)), 18: add_pose({'rig': dict(loc=(0, .05, -.12))}, pump(1.), flare(-15)), 43: add_pose({'rig': dict(loc=(0, .05, -.10))}, pump(1.), flare(-15))},
       fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43), wave=[{**w_, 'amp': 4} for w_ in sway])
lie = add_pose({'rig': dict(loc=(0, .1, -1.40), rot=(7, -5, 0))}, pump(-.8), flare(48, 1.75))
m.play('summon', 62, {0: add_pose({'rig': dict(loc=(0, .5, 1.5), rot=(-10, 0, 0))}, pump(1.), flare(-14)), 16: add_pose({'rig': dict(loc=(0, .3, .70))}, pump(-.8), flare(26)), 30: add_pose({'rig': dict(loc=(0, .1, .10))}, pump(.9), flare(-8)),
                      44: add_pose({'rig': dict(loc=(0, 0, .16))}, pump(-.4), flare(10))}, wave=[{**w_, 'amp': 6} for w_ in sway], light={0: .4, 16: 1.4})
m.play('defeat', 46, {0: {}, 10: add_pose({'rig': dict(loc=(0, 0, .12))}, pump(.6)), 28: lie, 33: add_pose({'rig': dict(loc=(0, 0, .04))}, lie), 38: lie, 46: lie}, light={10: 1., 24: 0, 46: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=36, yaw=28, pitch=-4, zoom=1.2))
