"""Snaptrix, Countess of the Flytraps: a Venus flytrap (Dionaea muscipula) and nothing else. One colossal trap on one thick stem: two dark crimson jaws, long amber thorns
that lock into one another, and deep in the throat the light of its nectar. No face, no arms; the open trap is the threat."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('snaptrix', 'Snaptrix, Countess of the Flytraps', deck='Garden', role='medium', attribute='EARTH', type='Plant', level=5, atk=2000, defense=2300, accent='#ff5a4a',
            range='ranged', reach=5.9, lore='At court it is known for its patience, its collar of thorns and its appetite. Invitations to its table are written in nectar, and it is considered rude to have plans for the following day.')
R0, R1, R2, R3 = '#140207', '#3f0612', '#861128', '#c03a44'
S0, S1, S2, S3 = '#05170f', '#0b2d1e', '#1a4f2e', '#4a7f40'
AMB = '#ffb02a'
m.bone('root', (0, 0, 0), (0, 0, .2))
SP = [(0, .10, 0), (0, .52, .46), (0, .86, 1.06), (0, .78, 1.70), (0, .32, 2.16)]
ST = m.chain('stem', SP, 'root')
O = A_(0, .02, 2.36)                                                           # the hinge of the jaws
m.bone('trap', SP[-1], O, ST[-1])
A = Actor(m, arms=(), legs=())
XD = A_(1, 0, 0)


def jaw(O, D_, Nn, W, D, B, nt, tl, off=0., nu=33, nv=13, th=.075):
    """One lobe: hinge along x through O, reaching along D_, hollow towards Nn. -> (the lobe, its thorns as one piece)."""
    D_, Nn = unit(D_), unit(Nn)
    s = np.linspace(-1, 1, nu)
    phi = s * 1.72                                                             # the rim runs round from one end of the hinge to the other
    rim = np.stack([W * np.sin(phi) * (1 + .05 * np.cos(phi)), D * (.36 + .64 * np.cos(phi))], 1)
    hin = np.stack([s * W * .50, 0 * s - .02], 1)
    V, F = [], []

    def P(i, v, side):
        q = hin[i] * (1 - v) + rim[i] * v
        bowl = -B * (np.sin(pi * min(v, 1) ** .85 * .84) ** .9) * (1 - .55 * abs(s[i]) ** 2.5) + B * .10 * smoothstep(np.array(v), .86, 1.)
        n_ = th * (1 - .75 * v ** 5) * .5 * side
        rib = .016 * math.cos(s[i] * pi * 7) * math.sin(pi * v) * (side < 0)       # low ribs on the outside
        return O + XD * q[0] + D_ * q[1] + Nn * (bowl + n_ - rib * 1.)
    vs = np.linspace(0, 1, nv) ** .92
    for side in (1, -1):
        for v in vs:
            for i in range(nu):
                V.append(P(i, float(v), side)); F.append((s[i], side, v))
    V, F = np.array(V), np.array(F, float)
    f = []
    n1 = nu * nv
    for j in range(nv - 1):
        for i in range(nu - 1):
            a = j * nu + i
            f += [(a, a + 1, a + nu + 1, a + nu), (n1 + a, n1 + a + nu, n1 + a + nu + 1, n1 + a + 1)]
    e = [(nv - 1) * nu + i for i in range(nu)]                                 # rim, hinge, the two ends
    f += [(e[i], e[i + 1], n1 + e[i + 1], n1 + e[i]) for i in range(nu - 1)] + [(i + 1, i, n1 + i, n1 + i + 1) for i in range(nu - 1)]
    for c in (0, nu - 1):
        f += [(j * nu + c, (j + 1) * nu + c, n1 + (j + 1) * nu + c, n1 + j * nu + c)[::1 if c == 0 else -1] for j in range(nv - 1)]
    g = Geo(V, f, sharp=180); g.p0 = F
    mid = (nv // 2) * nu + nu // 2
    if g.normals()[mid] @ Nn < 0:
        g.f = [q[::-1] for q in g.f]
    T = None
    for k in range(nt):                                                        # thorns: long in the middle, short at the ends
        u = (k + .5 + off) / nt * 2 - 1
        if abs(u) > .97:
            continue
        ph = u * 1.62
        r = np.array([W * math.sin(ph) * (1 + .05 * math.cos(ph)), D * (.36 + .64 * math.cos(ph))])
        d = unit(XD * math.sin(ph) * .75 + D_ * (math.cos(ph) * .9 + .12))
        p = O + XD * r[0] + D_ * r[1]
        L = tl * (.55 + .45 * math.cos(ph * .9)) * (1. if k % 2 else .84)
        h = tube([p - d * .05 - Nn * .01, p + d * L * .36 + Nn * L * .06, p + d * L * .72 + Nn * L * .24, p + d * L * .98 + Nn * L * .58], [tl * .072, tl * .056, tl * .032, .001], 8, 4, sharp=180)
        z = np.clip(np.linalg.norm(h.v - p, axis=1) / L, 0, 1)
        h.col[:, :3] = mix('#5a1a08', '#f09a20', smoothstep(z, .04, .34)) * (1 - smoothstep(z, .5, 1.)[:, None]) + rgb('#ffe9a8') * smoothstep(z, .5, 1.)[:, None]
        T = h if T is None else T + h
    return g.paint('#ffffff').use('cloth').surface('smooth').brush(lobeart), T.use('bone').surface('smooth')


def lobeart(t):
    """Inside: nearly black at the hinge, crimson velvet with veins that fan out, a hot rim. Outside: deep green, red towards the rim."""
    s, side, v = t.x, t.y, t.z
    inn = smoothstep(side, -.2, .2)
    k = np.abs((s * 9 + .5) % 1 - .5)
    kk = np.abs((s * 18 + .5) % 1 - .5) + 2 * (v < .45)
    t.paint(t.ramp(v, [(0, S0), (.35, S1), (.72, S2), (.93, S3), (1, '#8a7a3a')]))
    t.shade(.5, smoothstep(k, .30, .5), S0).light(.16, smoothstep(-k, -.14, 0) * smoothstep(v, .1, .4), '#b8d880')
    t.paint(R2, smoothstep(v, .86, .99) * (1 - inn) * .6)
    t.paint(t.ramp(v, [(0, R0), (.30, R1), (.66, R2), (.92, R3), (1, '#e8904a')]), inn)
    vein = np.maximum(smoothstep(-k, -.055, -.015), smoothstep(-kk, -.07, -.02) * .8)
    t.shade(.62, vein * inn * smoothstep(-v, -.95, -.7), R0).raise_(.012, vein * inn)
    n, q_ = t.spots(.13, .022, 5, vary=.8)
    t.paint('#ff9a5a', n * inn * smoothstep(v, .34, .5) * smoothstep(-v, -.90, -.82) * .75).raise_(.012, n * inn)      # glands with a drop of nectar
    t.light(.22, np.exp(-((v - .74) / .10) ** 2) * inn, '#ff8a7a')
    t.shade(.6, smoothstep(t.hollow, .35, 1), R0)


# ---- the trap: wide open; the upper jaw stands over the lower like a wave
UPD, UPN = A_(0, -.30, 1.), A_(0, -1., -.30)
LOD, LON = A_(0, -1., -.06), A_(0, -.06, 1.)
m.bone('up', O, O + UPD * .5, 'trap'); m.bone('lo', O, O + LOD * .5, 'trap')
for b, d, n, w, l_, off in (('up', UPD, UPN, 1.42, 1.62, 0.), ('lo', LOD, LON, 1.34, 1.50, .5)):
    g, T = jaw(O, d, n, w, l_, .46, 15 if not off else 14, .86, 0.)
    m.add(g, b); m.add(T, b)


def knuckle(t):
    a = np.arctan2(t.wy - O[1], t.wz - O[2])
    k = np.abs((t.wx * 6) % 1 - .5)
    t.paint(t.ramp(np.abs(t.wx), [(0, S1), (.8, S2)])).shade(.5, smoothstep(k, .3, .5), S0).paint(R1, smoothstep(-(t.wy - O[1]), .04, .14) * .9).shade(.5, smoothstep(t.hollow, .3, .95), S0)


kn = tube([O + XD * x + A_(0, .03, 0) for x in (-.80, -.45, 0, .45, .80)], [.07, .17, .23, .17, .07], 16, 5)
m.add(kn.paint('#ffffff').use('cloth').surface('smooth').brush(knuckle), 'trap')
HC = O + unit(UPD + LOD) * .30                                                 # the light in the throat: one great drop of nectar
m.bone('heart', HC, HC + UP * .2, 'trap')
hb = tube([HC + XD * x + (O - HC) * (.10 + .5 * abs(x) ** 1.5) for x in (-.74, -.50, -.22, 0, .22, .50, .74)], [.01, .065, .095, .11, .095, .065, .01], 14, 4)      # it lies along the hinge like embers in a furnace
hb.col[:, :3] = mix('#ffe08a', '#ff7a10', smoothstep(np.abs(hb.v[:, 0]), .05, .62))
m.add(hb.use('glow:' + AMB), 'heart')

# ---- the stem: thick, ribbed, wound a little, red below the trap; thorns up its back
sec = np.stack([(1 - .10 * (1 - np.abs(cos(a * 4)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 32, endpoint=False)]], 1)
stem = tube([A_(*p) for p in SP] + [O + A_(0, .06, -.02)], [.44, .33, .28, .25, .27, .22], res=7, section=sec, twist=70, sharp=180, cap='flat')
stem.v[:, 2] = np.maximum(stem.v[:, 2], 0)


def stemp(t):
    a = np.arctan2(t.y, t.x)
    t.paint(t.ramp(t.wz, [(0, S0), (.5, S1), (1.5, S2), (2.1, R1), (2.4, R1)]))
    t.shade(.6, smoothstep(np.abs(sin(a * 4)), .7, 1), S0).light(.22, smoothstep(np.abs(cos(a * 4)), .9, 1), '#a8c870')
    n = t.noise(.05, 5, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 8))
    t.shade(.25, smoothstep(n, .1, .8), S0).shade(.5, smoothstep(t.hollow, .3, .95), S0)


m.add(stem.paint('#ffffff').use('cloth').surface('smooth').brush(stemp), bones=[*ST, 'trap'], power=5)
THORN = lambda b: bladeart(b, ('#3a1206', '#a84c0c', '#f0a024', '#ffe9a8'), None)
for i, (p, d, L, b) in enumerate((((0, .92, .56), (0, 1, .1), .42, ST[1]), ((0, 1.12, 1.06), (0, 1, .4), .50, ST[1]), ((0, 1.06, 1.60), (0, .9, .75), .50, ST[2]), ((0, .74, 2.04), (0, .75, 1), .44, ST[3]))):
    p, d = A_(*p), unit(d)
    m.add(blade([p - d * .08, p + d * L * .5, p + d * L * .85 + UP * L * .28, p + d * L + UP * L * .62], .085, .06, up=(1, 0, 0), art=THORN, prof=(1., .9, .55, 0), res=4, sides=8), b)

# ---- the rosette: seven winged leaves flat on the ground, dark, with a crimson rim
WG = lambda t: np.clip(.26 + .74 * smoothstep(t, .12, .55), 0, 1) * np.maximum(1 - (np.maximum(t - .60, 0) / .40) ** 1.7, 0) ** .8
for i in range(7):
    a = 2 * pi * (i + .5) / 7
    d = A_(sin(a), -cos(a), 0); o = A_(0, .14, .06); L = 1.62 + .18 * cos(a * 2)
    P = [o + d * .16 + UP * .06, o + d * L * .40 + UP * .34, o + d * L * .78 + UP * .20, o + d * L - UP * .03]
    b = m.bone(f'leaf{i}', P[0], P[1], 'root')
    A.hinge[b] = (tuple(np.cross(d, UP)), -66, 'leaf', 6)
    lay = Lay(P, UP, .7, (.03, .6), 0, .78)
    m.add(strip(lay, UP, .78, WG, thick=.032, n=14, k=9).use('cloth').brush(armourart(lay.L, .78, WG, cols=(S0, S1, S2, S3), trim='#a8283a', ribs=6, wide=.020, inner=.04)), b)

# ---- effects: a drop of nectar flies, and where it lands a trap comes out of the ground and shuts
HITP = A_(0, -5.9, 0)
fxbone(m, 'fx_drop', HC, (0, -1, 0))
g = ball((.21, .27, .21), 18, 12).move(*HC); g.col[:, :3] = mix('#fff0b8', '#ff9a1c', smoothstep(np.linalg.norm(g.v - HC - A_(-.05, -.1, .07), axis=1), .04, .28))
m.add(g.use('glow:' + AMB), 'fx_drop')
FO = HITP + UP * .10
for b, s in (('fx_a', 1), ('fx_b', -1)):
    fxbone(m, b, FO)
    g, T = jaw(FO, (0, s * .10, 1), (0, -s, .10), 1.05, 1.30, .36, 11, .60, 0., 23, 9)
    m.add(g, b); m.add(T, b)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.5, .26, '#ffe9c4', '#e8502a', .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(1.75, .20, '#ffe9c4', '#e8502a', .7).move(0, .2, .04), 'fx_guard')
PET = petals_fx(m, 'pet', HITP + UP * 1.2, 8, .26, .12, petalart(.26, .12, (R1, R2, '#ff9a5a'), lines=4), 'petal')

# ---- moves: patient; then very fast
st = lambda a, b, c, d, t=0, z=0: {'stem1': (a, 0, z), 'stem2': (b, 0, z), 'stem3': (c, 0, z), 'stem4': (d, 0, z), 'trap': (t, 0, z)}
jw = lambda u, l=0: {'up': (u, 0, 0), 'lo': (-l, 0, 0)}                       # + shuts
A.ready = st(0, 0, 0, 0, 0, 3) | jw(0) | {'*heart': (1, 1, 1), '%leaf': (0, 0, 0), 'root': (0, 0, 0)}
A.play('idle', 108, {27: st(1, -1, 1, 0, 1, 1) | jw(5, 3) | {'*heart': (1.08, 1.08, 1.08)}, 54: st(1, -2, 2, 1, 3, -4) | jw(-3, -2), 81: st(0, -1, 1, 1, 1, 0) | jw(6, 3) | {'*heart': (1.08, 1.08, 1.08)}}, loop=True, step=4)
HIT = 40
K = {}
f0 = 22
way = HITP + UP * .3 - HC
show(K, 'fx_drop', (f0 - 6, .15, (0, .3, .1)), (f0, 1.15, (0, -.2, .2)), (f0 + 5, 1.0, tuple(way * .42 + UP * 1.0)), (f0 + 10, .95, tuple(way * .86 + UP * .55)), (f0 + 12, .5, tuple(way)), (f0 + 14, .02, tuple(way)))
for b, s in (('fx_a', 1), ('fx_b', -1)):
    show(K, b, (HIT - 9, .1, (0, 0, -.1), (-s * 78, 0, 0)), (HIT - 4, 1.0, (0, 0, 0), (-s * 66, 0, 0)), (HIT, 1.06, (0, 0, .05), (s * 3, 0, 0)), (HIT + 4, 1.0, (0, 0, 0), (-s * 3, 0, 0)), (HIT + 24, 1.0, (0, 0, 0), (0, 0, 0)), (HIT + 34, .05, (0, 0, -.2), (0, 0, 0)))
show(K, 'fx_ring', (HIT - 1, .2), (HIT + 6, 1.0), (HIT + 14, 1.3), (HIT + 19, .02))
fly(K, PET, HIT + 1, HIT + 30, far=1.3, fall=1.0)
back = st(-8, -10, -12, -10, -14) | jw(-16, -8) | {'*heart': (1.3, 1.3, 1.3)}
throw = st(5, 8, 8, 5, 0) | jw(-10, -6) | {'*heart': (.5, .5, .5)}
snap = st(6, 10, 12, 8, 4) | jw(62, 30) | {'*heart': (.6, .6, .6)}
A.play('attack', 88, {12: back, 18: back, 24: throw, 32: throw, HIT: snap, 58: snap, 74: st(-1, -2, -2, -1) | jw(4)}, hit=HIT, fxkeys=K)
K = {}
show(K, 'fx_guard', (9, .4), (18, 1.0), (32, .94), (52, 1.0), (60, .02))
g_ = st(-10, 8, 18, 16, -14, 0) | jw(66, 32) | {'*heart': (.6, .6, .6), '%leaf': (.75, 0, 0)}
A.play('defend', 72, {13: g_, 22: g_ | st(-11, 6, 16, 14, -12, 0), 52: g_}, guard=(13, 53), fxkeys=K)
K = {}
show(K, 'fx_guard', (22, .3), (34, 1.0), (46, 1.25), (52, .02))
bud = st(-26, 22, 28, 22, -30) | jw(66, 32) | {'*heart': (.4, .4, .4), '%leaf': (1., 0, 0)}
A.play('summon', 78, {0: bud | {'*root': .12, 'root': (0, 0, -120)}, 12: bud | {'*root': .55, 'root': (0, 0, -70)}, 28: bud | {'*root': 1., 'root': (0, 0, 0), '%leaf': (.3, 0, 0)}, 42: st(-4, -4, -6, -4, 0) | jw(64, 30) | {'*root': 1., '*heart': (.6, .6, .6)}, 50: back | {'*root': 1.}, 58: back | {'*root': 1.}, 66: st(2, 2, 2, 2, 2) | jw(8, 4) | {'*root': 1.}, 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=24, pitch=-4, zoom=1.24, fov=40), ao_tint='#12060c', ao=.5)
