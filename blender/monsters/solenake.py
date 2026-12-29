"""Solenake, Serpent of the Winding: one unbroken snake of dark steel, wound like the wire of an electric coil round a core of light. Before it strikes, light runs up the winding from the tail to the head."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('solenake', 'Solenake, Serpent of the Winding', centre=(0, .1, .9), level=3, atk=1400, defense=1300, attribute='THUNDER', range='melee', reach=3.6,
          lore='Every coil on the station is wound by hand, except one. That one wound itself, in a single night, round the last lamp that was still burning.')
m.info['type'] = 'Magnetic Beast'
R3 = 3.6
# ================================================================ the way of the body: the tail tip, three and a half even turns, then up through the middle and forward to the head
RC, PI_, Z0, TURNS = .66, .335, .16, 3.25
a = np.linspace(0, 2 * np.pi * TURNS, 150)
C0 = A(0, .25, 0)
a0 = np.radians(-90) - a[-1]                                                 # the last turn ends at the front left, so that the neck can leave to the back and rise
coil = np.stack([RC * np.cos(a + a0), RC * np.sin(a + a0), Z0 + PI_ * a / (2 * np.pi)], 1) + C0
tail_ = [coil[0] + A(*(unit(coil[0] - coil[1])[:2] * k), 0) + A(*((coil[0] - C0)[:2] * o), 0) for k, o in ((.78, .62), (.52, .27), (.26, .07))]
e_, d_ = coil[-1], unit(coil[-1] - coil[-2])
neck_ = [e_ + d_ * .30 + A(0, .10, .10), A(.50, .30, e_[2] + .34), A(.24, .62, e_[2] + .62), A(-.06, .50, e_[2] + .92), A(-.08, .12, e_[2] + 1.10), A(0, -.22, e_[2] + 1.10)]
WAY = np.vstack([tail_, coil[::6], coil[-1:], neck_])
P = spline(WAY, 14)
d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
NS = 380
S_ = np.linspace(0, d[-1], NS)
P = np.stack([np.interp(S_, d, P[:, j]) for j in range(3)], 1)
LEN = d[-1]
sc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(coil, axis=0), axis=1))][-1]
S0 = float(S_[np.argmin(np.linalg.norm(P - coil[0], axis=1))])               # where the winding begins
i1 = int(np.argmin(np.linalg.norm(P - coil[-1], axis=1))); S1 = float(S_[i1])   # and where the neck begins
R = np.interp(S_, [0, S0 * .5, S0, S0 + sc * .3, S0 + sc * .75, S1, S1 + (LEN - S1) * .45, LEN - .25, LEN], [.006, .055, .098, .132, .145, .143, .125, .098, .105])
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
U = np.tile(A(0, 0, 1.), (NS, 1))                                            # the back looks up on the winding, and backwards where the neck stands
stand = smoothstep(S_, S1 + .1, S1 + .7)[:, None]
U = U * (1 - stand * .6) + stand * A(0, .8, .35)
U[-60:] = U[-60:] * np.linspace(1, 0, 60)[:, None] + A(0, .15, 1) * np.linspace(0, 1, 60)[:, None]
for _ in range(40):
    U[1:-1] = (U[:-2] + U[1:-1] * 2 + U[2:]) / 4
    U -= (U * T).sum(1, keepdims=True) * T; U /= np.linalg.norm(U, axis=1, keepdims=True)
V_ = np.cross(T, U)


def on(s, q=P):
    x = float(np.interp(s, S_, np.arange(NS))); a = int(min(x, NS - 2))
    return q[a] * (1 - x + a) + q[a + 1] * (x - a)


# ---- bones: the winding hangs on four floors, the neck is a chain
FL = 4
for i in range(FL):
    z = Z0 + PI_ * TURNS * i / (FL - 1)
    m.bone(f'c{i}', C0 + A(0, 0, z), C0 + A(0, 0, z + .2), 'rig')
NN = 8
kn = [S1 - .05 + (LEN - S1 + .05) * i / NN for i in range(NN + 1)]
for i in range(NN):
    m.bone(f'n{i}', on(kn[i]), on(kn[i + 1]), f'n{i - 1}' if i else f'c{FL - 1}')
NECK = [f'n{i}' for i in range(NN)]


def along(s):
    s = np.asarray(s, float)
    W = {}
    f = np.clip((s - S0) / (S1 - S0), 0, 1) * (FL - 1)
    off = smoothstep(s, S1 - .10, S1 + .12)
    for i in range(FL):
        k = np.clip(1 - np.abs(f - i), 0, 1); W[f'c{i}'] = k * k * (3 - 2 * k) * (1 - off)
    x = (s - kn[0]) / (kn[-1] - kn[0]) * NN - .5
    for i in range(NN):
        k = np.clip(1 - np.abs(np.clip(x, 0, NN - 1) - i), 0, 1); W[f'n{i}'] = k * k * (3 - 2 * k) * off
    return W


# ================================================================ the body: overlapping bands of steel, one ivory line along the outside
M_, PL = 26, .125
rows, own = [], []
for i in range(NS):
    s, q = S_[i], (S_[i] / PL) % 1
    r = R[i] * (1 + .05 * q ** 1.5 - .015)
    a = np.linspace(0, 2 * np.pi, M_, endpoint=False)
    rows.append(P[i] + np.outer(np.sin(a) * r, V_[i]) + np.outer(np.cos(a) * r, U[i]))
    own.append(np.stack([np.sin(a), np.full(M_, s), np.cos(a)], 1))
f = [(i * M_ + j, i * M_ + (j + 1) % M_, (i + 1) * M_ + (j + 1) % M_, (i + 1) * M_ + j) for i in range(NS - 1) for j in range(M_)] + [tuple(range(M_)), tuple((NS - 1) * M_ + j for j in range(M_))[::-1]]
g = outward(Geo(np.vstack(rows), f, sharp=180)); g.p0 = np.vstack(own)
SIDE = np.sign(((on(S0 + 1.) - C0) * A(1, 1, 0)) @ on(S0 + 1., V_)) or 1     # which flank of the winding looks outwards


def hide(t):
    s, r = t.y, np.interp(t.y, S_, R)
    w = np.arctan2(t.x * SIDE, t.z)                                          # 0 the back, + outwards, +-pi the belly
    steel(t, [(-1, '#060a13'), (-.4, '#0d1727'), (.1, '#17263d'), (.55, '#2d4a70'), (1, '#5a80aa')])
    aw = np.abs(w)
    belly = t.soft((aw - 2.25) * r)
    t.paint(t.ramp(t.n[:, 2], [(-1, '#22344f'), (-.2, '#4c6a8d'), (.4, '#93abc5'), (1, '#c9d8e6')]), belly)
    k = (s / PL + .45 * np.clip(1 - aw / 1.3, 0, 1)) % 1
    dd = np.minimum(k, 1 - k) * PL
    tone = np.floor(s / PL + .45 * np.clip(1 - aw / 1.3, 0, 1))
    t.shade(.5, t.soft(.035 - k * PL, .02) * (1 - belly), '#040a1c'); t.shade(.18, (tone % 2) * (1 - belly))
    # every fifth band is ivory on the outside: one can count the turns
    band = (tone % 5 == 0) * t.soft((1.0 - np.abs(w - 1.05)) * r) * (1 - belly) * t.soft(s - .6)
    t.paint(t.ramp(t.n[:, 2], IVORY), band)
    t.paint('#050912', t.soft(.0085 - dd)).raise_(-.005, t.soft(.009 - dd))
    t.light(.2, t.soft(.009 - np.abs((1 - k) * PL - .018)) * (1 - belly), '#a9d8ff')
    e = (aw - 2.25) * r
    t.paint('#050912', t.soft(.012 - np.abs(e))); t.paint(CYAN, t.soft(.0048 - np.abs(e)) * t.soft(s - S0))


m.mix(plain_(g), hide, **along(np.repeat(S_, M_)))

# ================================================================ the head of a viper: a flat broad wedge, long hard brows, two folding fangs
HB, HD = P[-1], unit(T[-1] * A(.3, 1, .6))
m.bone('head', HB, HB + HD * .4, NECK[-1]); m.bone('jaw', HB + A(0, -.03, -.03), HB + A(0, -.4, -.07), 'head')
Q = HB + A(0, -.02, .02)
g = melted({'head': [[(Q[0] + x, Q[1] + y, Q[2] + z, a_, b_) for x, y, z, a_, b_ in p] for p in (
    [(0, .10, -.01, .10, .09), (0, -.06, .015, .165, .095), (0, -.24, .015, .155, .085), (0, -.42, -.005, .115, .062), (0, -.54, -.018, .080, .045)],
    [(.12, .02, -.01, .085, .070), (.135, -.12, .00, .070, .062)], [(-.12, .02, -.01, .085, .070), (-.135, -.12, .00, .070, .062)],
    [(.125, -.10, .080, .036, .024), (.110, -.28, .080, .036, .024), (.075, -.42, .050, .025, .018)], [(-.125, -.10, .080, .036, .024), (-.110, -.28, .080, .036, .024), (-.075, -.42, .050, .025, .018)])]}, .0165, 2, 4600)


def skull(t):
    x, y, z = np.abs(t.wx - Q[0]), t.wy - Q[1], t.wz - Q[2]
    steel(t)
    up_ = smoothstep(t.n[:, 2], .15, .4)
    w = np.interp(y, [-.55, -.30, -.05, .12], [.012, .045, .085, .05])
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(w - x) * up_); groove(t, w - x, .007, on=up_)
    groove(t, y + .02 - x * .9, .007, on=up_ * (1 - t.soft(w - x))); groove(t, y + .33 - x * .7, .006, on=1 - t.soft(w - x))
    t.paint('#03060d', t.soft(.035 - np.hypot((y + .27) * .55, z - .042)) * smoothstep(np.abs(t.n[:, 0]), .25, .5))
    t.paint('#03060d', t.soft(.012 - np.hypot(y + .52, z - .012)))
    under = smoothstep(-t.n[:, 2], .5, .75); t.paint('#0a1a30', under)


m.put(plain_(g), 'head', art=skull)
J = [[(x, -.02, -.075, .060, .030), (x * .95, -.22, -.092, .055, .028), (x * .5, -.42, -.088, .050, .024), (x * .2, -.49, -.084, .045, .020)] for x in (.09, -.09)]
g = melted({'jaw': [[(Q[0] + q[0], Q[1] + q[1], Q[2] + q[2] - .012, q[3], q[4]) for q in p] for p in J + [[(0, -.05, -.082, .10, .022), (0, -.36, -.095, .07, .020)]]]}, .0165, 2, 1600)
m.put(plain_(g), 'jaw', art=lambda t: (steel(t, GUNMETAL), t.paint('#0c2036', smoothstep(t.n[:, 2], .5, .7)), t.paint(CYAN, smoothstep(t.n[:, 2], .5, .7) * t.soft(.010 - np.abs(t.wx - Q[0])) * t.soft(-(t.wy - Q[1]) - .1))))
for q in (1, -1):
    F_ = Q + A(q * .062, -.455, -.030)
    m.put(tube([F_, F_ + A(0, -.018, -.065), F_ + A(0, .012, -.135)], [.017, .013, 0], sides=8, res=4, sharp=60).use('bone').surface('smooth').paint('#eef2f4'), 'head', art=lambda t: t.paint(t.ramp(t.n[:, 2] + .3, IVORY)))
m.bone('fx_eye', Q + A(0, -.25, .04), Q + A(0, -.35, .04), 'head'); m.links['fx_eye'] = None
for q in (1, -1):
    m.add(egg((.036, .011, .013), seg=16, rings=8).rot(0, -14 * q, 0).aim(Q + A(q * .148, -.27, .044), (0, .12, 1), (q * .92, -.35, .1)).use(LIGHT).paint('#dffbff'), 'fx_eye')

# ================================================================ the core of the coil: a pillar of light between two steel ends
m.bone('core', C0, C0 + A(0, 0, .5), 'rig')
ZT = Z0 + PI_ * TURNS
g = turned_on([(0, 0), (0, .36), (.05, .40), (.10, .37), (.12, .20), (.12, 0)], C0, (0, 0, 1), 36)
m.put(plain_(g), 'core', art=lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.010 - np.abs(np.hypot(t.x, t.y) - .28)) * smoothstep(t.n[:, 2], .5, .8))))
g = turned_on([(0, 0), (0, .17), (.05, .235), (.12, .235), (.17, .19), (.19, .08), (.19, 0)], C0 + A(0, 0, ZT - .10), (0, 0, 1), 32)
m.put(plain_(g), f'c{FL - 1}', art=lambda t: (steel(t, GUNMETAL), t.paint(t.ramp(t.n[:, 2], IVORY), smoothstep(t.n[:, 2], .6, .8) * t.soft(.15 - np.hypot(t.x, t.y))), t.paint(CYAN, t.soft(.008 - np.abs(t.z - .085)))))
strand(m, 'core', C0 + A(0, 0, .26), C0 + A(0, 0, ZT - .24), 'core', f'c{FL - 1}', r=.155, waist=.85, wind=3, alpha=.30)

# ---- the light that runs up the winding: collars of light, asleep inside the body
RUN = 11
for i in range(RUN):
    s = S0 + .25 + (LEN - .30 - S0 - .25) * i / (RUN - 1)
    b = max(along([s]).items(), key=lambda q: q[1][0])[0]
    p, r = on(s), float(np.interp(s, S_, R))
    m.bone(f'fx_r{i}', p, p + on(s, T) * .1, b)
    pts = [on(s + k) for k in (-.13, -.05, .05, .13)]
    for c, k, al in (('#effcff', 1.09, .95), (CYAN, 1.32, .30)):
        g = tube(pts, [r * k * .82, r * k, r * k, r * k * .82], sides=16, res=2, cap='round', sharp=180).paint(c); g.col[:, 3] = al
        m.add(g.use('fx'), f'fx_r{i}')
run = lambda t0, step, wide=5: {f'r{i}': {max(int(t0 + i * step) - 3, 0): 0, int(t0 + i * step): 1.1, int(t0 + i * step) + wide: .9, int(t0 + i * step) + wide + 4: 0} for i in range(RUN)}
m.halo('hit0', (0, -R3 + .1, 1.35), .62, c=CYAN, disc=.45)
m.bubble((1.25, 1.35, 1.35), (0, .15, 1.15))

# ================================================================ moves
m.stance({'rig': dict(loc=(0, 0, 0))})
N = lambda *v: {b: (x, 0, 0) for b, x in zip(NECK, v)}
Z = lambda a: {b: (0, 0, a) for b in NECK[2:]}
lift = lambda k, tw=0: {f'c{i}': dict(loc=(0, 0, k * i), rot=(0, 0, tw * i)) for i in range(FL)}
H = lambda x=0, jaw=0, z=0: {'head': (x, 0, z), 'jaw': (jaw, 0, 0)}
wv = lambda a, n=1: [dict(bones=NECK[1:], axis='z', amp=a, cycles=n, lag=.10)]
m.play('idle', 120, {30: add_pose(lift(.018), H(1, 3)), 60: add_pose(lift(0), H(0, 0)), 90: add_pose(lift(.018), H(-1, 3))}, wave=wv(3.2), loop=True, light={30: 1.1, 60: .9, 90: 1.1}, fxk=run(24, 5.2, 4))
ND = [unit(A(*m.bones[b][1]) - A(*m.bones[b][0])) for b in NECK]
def far(k, *v):
    """The neck bent by v degrees and drawn out by k metres, every joint a little: like a spring that is let go."""
    return {b: dict(rot=(x, 0, 0), loc=tuple(ND[max(i - 1, 0)] * k / len(NECK) * (1.25 if i > 1 else .4))) for i, (b, x) in enumerate(zip(NECK, v))}
k = add_pose
m.play('attack', 80, {                                                       # the coil never leaves its place: it presses itself down, light climbs it turn by turn, and the neck shoots out of it
    10: k(lift(-.040, 4), far(-.10, 0, -2, -3, -4, -3, 0, 2, 4), H(0, 0)),
    24: k(lift(-.070, 9), far(-.28, 0, -7, -9, -10, -8, 0, 8, 12), H(2, 6), {'rig': dict(loc=(0, .10, 0))}),
    33: k(lift(-.076, 10), far(-.34, 0, -8, -10, -11, -9, 0, 8, 14), H(0, 26), {'rig': dict(loc=(0, .14, 0))}),
    36: k(lift(-.030, 0), far(.55, 6, 10, 14, 16, 12, 4, -12, -18), H(-12, 46), {'rig': dict(loc=(0, -.05, 0))}),
    39: k(lift(-.010, -5), far(1.35, 8, 14, 18, 18, 14, 4, -18, -26), H(-10, 40), {'rig': dict(loc=(0, -.18, 0))}),
    41: k(lift(-.012, -5), far(1.48, 8, 15, 19, 19, 15, 4, -19, -27), H(-4, 2), {'rig': dict(loc=(0, -.20, 0))}),
    46: k(lift(-.020, -2), far(1.05, 6, 11, 15, 16, 13, 4, -14, -20), H(6, 3, 7), {'rig': dict(loc=(0, -.12, 0))}),
    55: k(lift(.030, 2), far(.25, 1, 3, 5, 6, 5, 1, -4, -6), H(-2, 8)),
    66: k(lift(-.010), far(-.05, 0, 0, 1, 1, 0, 0, 0, 0), H(0, 0))},
    fxk=run(8, 2.7, 5) | {'hit0': {38: 0, 41: 1, 46: 1.1, 52: 0}}, light={10: 1.15, 33: 1.5, 40: .7, 60: 1.}, hit=39)
G = add_pose(lift(-.045, 5), N(4, 6, -10, -16, -14, 4, 12, 14), H(4, 0))
m.play('defend', 66, {10: G, 43: G}, fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}} | run(4, 2.2, 5), guard=(9, 43), light={10: 1.4, 43: 1.3})
low = add_pose({f'c{i}': dict(loc=(0, 0, -.045 * i), rot=(0, 0, -150 + 40 * i)) for i in range(FL)}, N(10, 14, 12, 8, 4, 4, 8, 8), H(4, 0))
m.play('summon', 76, {0: add_pose(low, {'rig': dict(loc=(0, 0, -.02), scale=.02)}), 6: add_pose(low, {'rig': dict(scale=1.)}), 30: add_pose(lift(-.02, -8), N(6, 8, 6, 4, 2, 2, 4, 6), H(4, 0)), 44: add_pose(lift(.04, 3), N(-2, -3, -3, -3, -2, 0, 0, 0), H(-6, 30)), 58: add_pose(lift(0), H(-2, 16))},
       light={0: 0, 8: 0, 20: 1., 46: 1.5}, fxk=run(16, 2.6, 5))
lie = add_pose({f'c{i}': dict(loc=(.05 * i, -.10 * i, -.075 * i), rot=(4 * i, 3 * i, 10 * i)) for i in range(FL)}, N(10, 18, 20, 16, 6, -4, -12, -14), H(-4, 0))
m.play('defeat', 50, {0: {}, 8: add_pose(lift(.02), N(0, -4, -5, -5, -4, 0, 0, 0), H(-8, 30)), 18: add_pose(lift(-.02), N(3, 6, 8, 6, 2, 0, -3, -4), H(0, 14)), 30: lie, 34: add_pose(lie, {'head': dict(loc=(0, 0, .03))}), 38: lie, 50: lie}, light={7: 1.4, 12: .4, 15: 0, 50: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=10, yaw=36, pitch=4, zoom=1.0, fov=38))
