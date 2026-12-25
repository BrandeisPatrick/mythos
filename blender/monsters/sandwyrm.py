"""Sandwyrm: a black bun, sprung open like a trap round one ball of molten cheese. Two shells of charcoal crust on an iron hinge, saw teeth on both rims,
and strands of cheese that will not let go. It snaps shut to guard, and throws its cheese in long threads to strike."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('sandwyrm', 'Sandwyrm, the Molten Snare', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail', 'tomatoad'], attribute='FIRE', type='Dragon', level=7,
            atk=2800, defense=2200, accent='#ff8a1e', range='ranged',
            lore='It lies open like a gift, and nobody has ever reached for the cheese twice.')
FIRE = '#ff7a12'
R, HY, HZ, UP_A, LOW_A = 1.85, 1.62, 1.50, 67, 15                                 # radius of the bun, the place of the hinge, how far each half stands open
S = np.array((0, -.22, 1.97))                                                     # the molten heart
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('hips', (0, 0, .5), (0, 0, .8), 'root')
m.bone('low', (0, HY, HZ), (0, HY - .6, HZ), 'hips'); m.bone('up', (0, HY, HZ), (0, HY - .4, HZ + .5), 'hips')
m.bone('sun', S, S + (0, 0, .3), 'hips')
TG = [(-.75, -6.1, .75), (.10, -6.4, 1.05), (.80, -6.0, .60)]
for i in range(3):
    m.bone(f'fx_thread{i + 1}', S, S + (0, -.3, 0), 'root')
m.bone('fx_burst', (0, -6.3, .02), (0, -6.3, .4), 'root'); m.bone('fx_ring', (0, -6.3, .02), (0, -6.3, .4), 'root')
m.bone('fx_clap', (0, 0, .86), (0, 0, 1.2), 'root')
own_ = m._weights
m._weights = lambda g: g.w[1] if g.w[0] == 'own' else own_(g)
half = lambda a: (lambda g: g.move(0, -HY, 0).rot(a, 0, 0).move(0, HY, HZ))
UP, LOW = half(-UP_A), half(LOW_A)
SPEAR = [(-1, 0), (-.5, .55), (0, 1), (.5, .55), (1, 0), (.5, -.55), (0, -1), (-.5, -.55)]
dish = lambda q: .34 * (1 - smoothstep(np.asarray(q, float), .30, .90))          # both faces are hollow: closed, the heart has room between them


def sweep_(path, rad, section, across, res=6):
    """A profile drawn along a curve. Own coordinates: (width -1..1, thickness -1..1, 0..1 along)."""
    P = spline(np.asarray(path, float), res); r_ = np.maximum(spline(np.asarray(rad, float), res), 1e-4); n, sec = len(P), np.asarray(section, float); K = len(sec)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; v, own = [], []
    for i in range(n):
        s = np.cross(np.asarray(across, float), T[i]); s /= np.linalg.norm(s); y = np.cross(T[i], s)
        for a, b in sec:
            v.append(P[i] + s * a * r_[i, 0] + y * b * r_[i, 1]); own.append((a, b, i / (n - 1)))
    f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)]
    for i, rev in ((0, 1), (n - 1, 0)):
        c = len(v); v.append(P[i]); own.append((0, 0, i / (n - 1))); f += [(i * K + j, i * K + (j + 1) % K, c)[::-1 if rev else 1] for j in range(K)]
    g = Geo(v, f, sharp=40)
    if sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]])) for q in g.f) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(own); return g


# ---- the two halves: charcoal crust outside, toasted crumb inside
def crust_(t, seed):
    v = t.noise(.6, seed, 3, on='w'); up = np.abs(t.n[:, 2])
    t.paint(t.ramp(v + up * .5, [(-.8, '#140c0a'), (0, '#2c1812'), (.6, '#4a2818'), (1.2, '#6c3c20')]))
    d, rim, _ = t.cells(.46, seed + 2, on='w', jitter=.95); w = smoothstep(t.noise(.9, seed + 4, 2, on='w'), -.25, .35)
    t.paint('#050304', t.soft(.075 - rim, .03) * w).raise_(-.022, t.soft(.09 - rim, .05) * w); t.paint('#e04a08', t.soft(.042 - rim, .02) * w).paint('#ffb43c', t.soft(.016 - rim, .010) * w)
    sesame(t, .21, .052, 3, smoothstep(up + t.noise(.4, 9, 1) * .12, .28, .5) * (1 - t.soft(.10 - rim, .03) * w))


def heart(t, seed):
    q = np.hypot(t.x, t.y) / R; crumb(t, 1., seed, 1.7, '#f0b45a'); w = q + t.noise(.35, seed, 3) * .10
    t.shade(.38, 1., '#a8561c'); t.light(.35, smoothstep(q, .75, .35), '#ffb040'); t.paint('#8a4416', smoothstep(w, .70, .88) * .85); t.paint('#3a180c', smoothstep(w, .90, .98))


def skin(low):
    def fn(t):
        crust_(t, 3); q = np.hypot(t.x, t.y) / R; inn = (t.z - (.84 - dish(q) - .06)) if low else (dish(q) + .06 - t.z)
        k = t.soft(inn, .015) * t.soft(.972 - q, .012); c0, h0 = t.col.copy(), t.h.copy(); heart(t, 4 + low)
        t.col[:] = c0 * (1 - k[:, None]) + t.col * k[:, None]; t.h[:] = h0 * (1 - k) + t.h * k; t.shade(.5, t.hollow, '#0a0404')
    return fn


Q = (0, .15, .30, .42, .54, .66, .78, .90)
lo = lathe([(R * q, .84 - float(dish(q))) for q in Q] + [(R * .96, .845), (R * .99, .80), (R * 1.0, .62), (R * .97, .36), (R * .82, .12), (R * .55, .01), (0, 0)], 80, 2, 180); lo.p0 = lo.v.copy()
m.add(LOW(matt(lo, skin(True)).move(0, 0, -.86)), 'low')
tp = lathe([(0, 1.36), (R * .25, 1.34), (R * .52, 1.24), (R * .80, .98), (R * .97, .62), (R * 1.03, .26), (R * 1.01, .06), (R * .96, -.005)] + [(R * q, float(dish(q))) for q in Q[::-1]], 80, 2, 180); tp.p0 = tp.v.copy()
m.add(UP(matt(tp, skin(False)).move(0, 0, .03)), 'up')

# ---- iron rims with swept saw teeth, the hinge
N = 17
for T_, s, bone in ((UP, 1, 'up'), (LOW, -1, 'low')):
    m.add(T_(iron(ring(R * 1.03, .085, 80, 8), forged).move(0, 0, .05 * s)), bone); te = []
    for i in range(N):
        a = 2 * math.pi * (i + (.5 if s < 0 else 0)) / N
        if math.cos(a - math.pi / 2) > .86:
            continue                                                              # none where the hinge sits
        c, e = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        te.append(sweep_([c * R * 1.05 - e * .02, c * (R + .32) + e * .03, c * (R + .58) + e * .16 - (0, 0, .05 * s), c * (R + .74) + e * .38 - (0, 0, .14 * s)], [(.30, .07), (.22, .06), (.12, .04), (0, 0)], SPEAR, (0, 0, 1), 5))

    def tooth(t):
        e = np.abs(t.x); t.paint('#c9c2c6', t.soft(e - .62, .05) * smoothstep(t.z, .10, .25)).paint('#fff8ee', t.soft(e - .86, .04) * smoothstep(t.z, .12, .3)); t.light(.5, smoothstep(t.z, .7, 1), '#ffffff')
    m.add(T_(iron(join(te), tooth)), bone)
m.add(iron(join([tube([(-.62, HY + .22, HZ), (0, HY + .22, HZ), (.62, HY + .22, HZ)], .17, 16, 2, cap='flat', sharp=40), ball(.20, 14, 9).move(-.64, HY + .22, HZ), ball(.20, 14, 9).move(.64, HY + .22, HZ)]), forged), 'low')

# ---- molten cheese: a pool in each half, the heart between them, and the strands
A_ = np.linspace(0, 2 * np.pi, 72, endpoint=False)


def pool_p(t):
    q = np.hypot(t.x, t.y); t.paint(t.ramp(q, [(.2, '#ffc23a'), (.6, '#ee9414'), (1.0, '#c9640c'), (1.2, '#a84a08')])); t.shade(.3, t.hollow, '#6a2408')


for T_, up, bone, sd in ((UP, 1, 'up', 2), (LOW, 0, 'low', 5)):
    rr = 1.02 + .16 * np.sin(A_ * 5 + sd) + .10 * np.sin(A_ * 9 + sd * 2) + .05 * np.sin(A_ * 17 + sd)
    g = slab(circle(1., 72) * rr[:, None], [(0, 0, .055), (.3, 0, .055), (.55, 0, .055), (.78, 0, .052), (.93, 0, .043), (1, 0, .012), (1, 0, -.03), (.8, 0, -.05), (.5, 0, -.05), (0, 0, -.05)]); d_ = dish(np.hypot(g.v[:, 0], g.v[:, 1]) / R)
    if up:
        g.v[:, 2] = .03 + d_ - g.v[:, 2]; g.f = [x[::-1] for x in g.f]
    else:
        g.v[:, 2] = -.02 - d_ + g.v[:, 2]
    g.p0 = g.v.copy(); m.add(T_(wet(g, pool_p)), bone)

k = ball(.58, 40, 26); d = k.v / .58; k.v *= (1 + .035 * np.sin(d[:, :1] * 6 + 1) * np.cos(d[:, 2:] * 5) + .02 * np.sin(d[:, 1:2] * 11)); q = np.sin(d[:, 0] * 5 + d[:, 2] * 4) * .5 + np.sin(d[:, 2] * 9 - d[:, 0] * 3) * .5
k.paint('#ff9a1c').tint('#ffd860', smoothstep(q, -.2, .8)).tint('#fffbe2', smoothstep(-d[:, 1] * .8 + d[:, 0] * .35 + d[:, 2] * .3, .45, 1.)); m.add(k.move(*S).use('glow:' + FIRE), 'sun')

rs = np.random.RandomState(4); th = {'up': [], 'low': []}; wt = {'up': [], 'low': []}
for i in range(9):
    a = 2 * math.pi * (i + rs.uniform(-.2, .2)) / 9; u = np.array((math.cos(a), math.sin(a), 0)); w = rs.uniform(.045, .10)
    for T_, bone in ((UP, 'up'), (LOW, 'low')):
        r = rs.uniform(.70, .92); z = float(dish(r / R)); e = Geo([tuple(u * r)], []); e.v = e.v + (0, 0, (z - .03) if bone == 'up' else (-z + .04)); p = T_(e).v[0]; b = S + (p - S) / np.linalg.norm(p - S) * .47
        g = tube([p + (p - b) * .10, p * .86 + b * .14, p * .45 + b * .55 - (0, 0, .04), b], [w * 2.6, w * 1.1, w * .55, w * 2.4], 9, 5, sharp=180)
        th[bone].append(g); wt[bone].append(smoothstep(np.clip(((g.v - p) @ (b - p)) / ((b - p) @ (b - p)), 0, 1), .10, .92))
for bone in ('up', 'low'):
    def pull(t):
        t.paint(t.ramp(t.n[:, 2], [(-1, '#d96a0c'), (0, '#f59a18'), (1, '#ffd45a')])); t.light(.4, smoothstep(np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - S, axis=1), 1.1, .65), '#fff0b0')
    m.add(wet(join(th[bone]), pull), bone); k_ = np.concatenate(wt[bone]); m.parts[-1].w = ('own', {'sun': k_, bone: 1 - k_}, 0)

# ---- effects: three thick threads of cheese that shoot out of the heart, and the splash where they land
for i, p in enumerate(TG):
    p = np.array(p); v = p - S; sd = np.array((1., 0, 0)) * (.35, -.25, .30)[i]
    g = tube([S, S + v * .30 + sd + (0, 0, .55), S + v * .65 + sd * .6 + (0, 0, .50), S + v * .93 + (0, 0, .06), p + v * .012], [.17, .085, .075, .20, .06], 12, 9, sharp=180); q = np.linalg.norm(g.v - S, axis=1) / np.linalg.norm(v)
    g.paint('#ffd860').tint('#ff8a14', smoothstep(q, .1, .6)).tint('#fff0b0', smoothstep(q, .82, .98)); m.add(g.use('fx'), f'fx_thread{i + 1}', fx=True)
sp_ = []
for i in range(9):
    a = 2 * math.pi * i / 9; c = np.array((math.cos(a), math.sin(a), 0)); h = (1.15, .75, .95)[i % 3]; b = np.array((0, -6.3, .02))
    sp_.append(tube([b + c * .25, b + c * .62 + (0, 0, h * .35), b + c * 1.0 + (0, 0, h * .85), b + c * 1.32 + (0, 0, h)], [.20, .17, .11, .15], 10, 5, sharp=180))
g = join(sp_); g.paint('#ff8a14').tint('#ffe08a', smoothstep(g.v[:, 2], .1, .9)); m.add(g.use('fx'), 'fx_burst', fx=True)
shock(m, 'fx_ring', (0, -6.3, .02), 1.35, .12, '#ff8a1e')
g = ring(R + .75, .09, 64, 8, section=[(-.20, 0), (-.05, .05), (.12, 0), (-.05, -.05)]); g.paint('#ffb43c'); g.col[:, 3] = .15 + .75 * smoothstep(np.hypot(g.v[:, 0], g.v[:, 1]), R + .55, R + .85); m.add(g.move(0, 0, .86).use('fx'), 'fx_clap', fx=True)


# ---- moves
def gape(k, heart_=1., **more):
    """k: 1 as it stands, 0 shut, above 1 wider."""
    return {'up': dict(rot=(UP_A * (1 - k), 0, 0)), 'low': dict(rot=(-LOW_A * (1 - k), 0, 0)), 'sun': dict(scale=heart_, loc=(0, 0, -.42 * (1 - min(k, 1)))), **more}


H = lambda y=0., z=0., x=0., r=0., t=0.: {'hips': dict(loc=(0, y, z), rot=(x, t, r))}
GND = -.80                                                                        # shut, it lies on the ground with its whole weight; open, it hovers
TURN = 90                                                                         # it stands side on, so that both players see the light in it; to strike it swings round
m.stance({'hips': dict(loc=(0, 0, .16), rot=(0, 0, TURN))})
m.clip('idle', 96, {0: {}, 24: merge(gape(1.07, 1.07), H(0, .05, -1.5, 1.5)), 48: merge(gape(.96, .96), H(0, .0, 1, 0)), 72: merge(gape(1.05, 1.05), H(0, .05, -1.5, -1.5)), 96: {}}, loop=True)
fx_ = [dict(bone=f'fx_thread{i + 1}', start=20 + i, peak=29 + i, hold=36, end=44) for i in range(3)]
m.clip('attack', 70, {8: merge(gape(.42, .80), H(.35, -.02, -7, -TURN * .6)), 15: merge(gape(.34, .72), H(.45, -.02, -9, -TURN)), 20: merge(gape(1.30, 1.30), H(-.35, .06, 8, -TURN)), 24: merge(gape(1.26, 1.22), H(-.42, .04, 9, -TURN)), 30: merge(gape(1.20, .80), H(-.35, .02, 7, -TURN)), 37: merge(gape(1.12, .74), H(-.10, .0, 3, -TURN)),
                      45: merge(gape(.12, .62), H(-.30, .02, 6, -TURN * .9)), 49: merge(gape(.20, .66), H(-.25, .0, 4, -TURN * .75)), 60: merge(gape(1.06, 1.06), H(0, .02, -1))},
       fx=fx_ + [dict(bone='fx_burst', start=29, peak=36, hold=38, end=47), dict(bone='fx_ring', start=30, peak=40, hold=41, end=50, scale=1.2)], hit=31)
shut_ = lambda k, r, x=0.: merge(gape(k, .60), H(0, GND, x, r))
m.clip('defend', 58, {4: merge(gape(1.14, 1.1), H(0, .14, -3)), 9: shut_(0, 0), 12: merge(shut_(.05, 0), H(0, GND + .05)), 15: shut_(0, 0), 26: shut_(.03, 0), 34: shut_(0, 0), 43: shut_(0, 0), 50: merge(gape(1.08, 1.08), H(0, .03, -2))},
       fx=[dict(bone='fx_clap', start=8, peak=15, hold=16, end=24, scale=1.15)], guard=(9, 44))
low_in = lambda z: {'low': dict(rot=(-LOW_A, 0, 0), loc=(0, 0, z))}
up_in = lambda z, a=0.: {'up': dict(rot=(UP_A - a, 0, 0), loc=(0, 0, z))}
cold = lambda z=0.: {'sun': dict(scale=.05, loc=(0, 0, z - .42))}
G = H(0, GND)
m.clip('summon', 74, {0: merge(low_in(4.6), up_in(6.6), cold(4.6), G), 9: merge(low_in(0), cold(), up_in(6.0)), 11: merge(low_in(.10), cold(.10)), 14: merge(low_in(0), cold(), up_in(5.0)), 23: merge(up_in(0), cold(), G), 26: up_in(.14, 6), 29: merge(up_in(0), low_in(0), cold(), G),
                      34: H(0, GND, 0, 0, 3), 37: H(0, GND, 0, 0, -3), 40: merge(gape(0, .30), G), 47: merge(gape(1.30, 1.35), H(0, .18, -5)), 54: merge(gape(.92, .94), H(0, -.04, 1)), 62: merge(gape(1.04, 1.04), H(0, .03))},
       fx=[dict(bone='fx_clap', start=22, peak=30, hold=31, end=39)])
off = lambda k, a: {'up': dict(rot=(-a, 0, 5), loc=(0, 0, 0)), 'low': dict(rot=(-LOW_A, 0, 0)), 'sun': dict(scale=(1.25 * k, .22 * k, 1.25 * k), loc=(0, .10, -.80)), 'hips': dict(loc=(0, 0, GND), rot=(0, 0, 6))}
loose(m, 'defeat', 60, {8: merge(gape(.5, .8), H(0, .1, 0, 0, 7)), 15: merge(gape(1.2, 1.0), H(0, .12, 0, 0, -6)), 26: off(1., 70), 30: off(1.05, 63), 36: off(.95, 69), 60: off(.9, 69)})

if __name__ == '__main__':
    import battle
    battle.soften = lambda *a, **k: None                                             # the teeth stay sharp on the card
    m.finish(card=dict(clip='idle', frame=0, yaw=42, pitch=6, zoom=1.22, fov=36))
