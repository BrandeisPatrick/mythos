"""Ampulvora, the Bottle: a Klein bottle that is a dragon. Its tail arcs over its back, goes in through its own flank and comes out as its own throat."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('ampulvora', 'Ampulvora, Bottle without Inside', attribute='DARK', level=7, atk=2600, defense=2800, range='ranged',
         lore='It swallowed its tail and found itself on the outside. What it eats is never gone, only on the other side of a skin that has one side.')

S, K, C = .112, 1.30, np.array((0, .15, 1.72))
SLIM, HIGH = .70, 1.35                                         # the bottle drawn out: a slimmer glass, a higher arc of the tail
TIP = turn(-7)


def bottle(u, v):
    """The Klein bottle as a bottle: x = 6 cos u (1 + sin u) + r cos u cos v, y = 16 sin u + r sin u cos v, z = r sin v, r = 4 - 2 cos u, and from u = pi on
    the circles lie flat. It is laid down: y runs back, x up."""
    v = np.where(np.asarray(u) < 0, PI - v, v)                  # the famous step: the end of the tube is glued to its beginning turned over
    u = np.mod(u, TAU)
    r = SLIM * (4 - 2 * np.cos(u))
    q = HIGH * 6 * np.cos(u) * (1 + np.sin(u))
    near = u < PI
    x = q + np.where(near, r * np.cos(u) * np.cos(v), -r * np.cos(v))
    y = 16 * np.sin(u) + np.where(near, r * np.sin(u) * np.cos(v), 0)
    return C + S * np.stack([r * np.sin(v), y, x], -1) @ TIP.T


def heart(u):
    """The middle line."""
    u = np.mod(u, TAU)
    return C + S * np.stack([0 * u, 16 * np.sin(u), HIGH * 6 * np.cos(u) * (1 + np.sin(u))], -1) @ TIP.T


U0, U1 = -PI / 4, 7 * PI / 4                                    # the cut lies deep inside, where nobody sees it
u = np.linspace(U0, U1, 1200)
way = Way(None, heart(u), up=(0, 0, 1))
c_, r_ = heart(u), S * SLIM * (4 - 2 * np.cos(u))
run = lambda d: np.concatenate([[0], np.cumsum(d)])
wayat = run(np.linalg.norm(np.diff(c_, axis=0), axis=1))        # metres along the middle line, for the bones
wayat *= way.L / wayat[-1]
skinat = run(np.sqrt(np.sum(np.diff(c_, axis=0) ** 2, 1) + np.diff(r_) ** 2))      # metres along the skin, for net and paint
LS = skinat[-1]
U = lambda s: np.interp(s, skinat, u)
SAT = lambda q: float(np.interp(q, u, skinat))                  # u -> metres on the skin
WAT = lambda q: float(np.interp(q, u, wayat))                   # u -> metres on the way
rad = lambda s: S * SLIM * (4 - 2 * np.cos(U(s)))

m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 34, 0, way.L)
n, k = 190, 42
ss = np.linspace(0, LS, n)
a = np.linspace(0, TAU, k, endpoint=False)
SS, V = np.meshgrid(ss, a, indexing='ij')
X = bottle(U(SS), V)
f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)]
g = Geo(X.reshape(-1, 3), f, mat='bone', sharp=180).surface('smooth')
g.p0 = np.stack([.3 * np.sin(V), .3 * np.cos(V), SS], -1).reshape(-1, 3)
g.way_s = np.interp(SS.ravel(), skinat, wayat)
cut(g, X, True, piece=1.1, wide=1.7)
base = skin(rad, LS, turns=1.5, phase=PI, half=1.1, every=0.4, around=6, start=SAT(0))
IN, FOLD = SAT(.52), SAT(1.5 * PI)
thin = heart(np.linspace(-.9, 1.2, 60))
thin_r = S * SLIM * (4 - 2 * np.cos(np.linspace(-.9, 1.2, 60)))


def hide(t):
    base(t)
    s = t.z
    d_ = np.full(len(s), 9.)
    for i in range(60):                                         # where the tail goes in, the flank closes round it like a lip
        d_ = np.minimum(d_, np.linalg.norm(t.w - thin[i], axis=1) - thin_r[i])
    lip = (s > SAT(PI * .8)) & (s < FOLD)
    t.shade(.5, np.clip(1 - np.abs(d_) / .16, 0, 1) * lip, '#1a0a3a')
    t.paint(MINT, t.soft(.030 - np.abs(d_ - .02), .004) * lip).raise_(.01, t.soft(.04 - np.abs(d_ - .02), .02) * lip)
    t.paint(NIGHT, (1 - smoothstep(s, SAT(-.42), SAT(-.02))) * .92)      # inside and outside are one skin: near the hole it is dark on both
    deep = np.maximum(smoothstep(s, FOLD - .10, FOLD + .55), 1 - smoothstep(s, SAT(-.68), SAT(-.56)))                # the throat: the net alone is lit
    if deep.max() > 0:
        v = np.arctan2(t.x, t.y)
        r = np.maximum(rad(s), .05)
        lines, *_ = net(t, s, v, .20, TAU / 10, .028, 1., r)
        t.paint('#54123f', smoothstep(s, FOLD - .16, FOLD - .02)).paint(DEEP, deep)
        t.paint(MINT, lines * smoothstep(s, FOLD, FOLD + .25) * .9 * smoothstep(np.cos(v), -.45, -.15))


m.along(g.brush(hide))

rim = heart(np.array([1.5 * PI]))[0]
R = S * 4 * SLIM
HF = TIP @ turn(-13)
m.put_head(rim + TIP @ np.array((0, .01, R * .78)), HF, 'body', K, wears='swept', keen=True, jaw=(0, .20, -.20))

for sx, e in ((1, '.L'), (-1, '.R')):                           # two broad fins at the shoulders, a blade where the tail turns
    q = C + TIP @ np.array((sx * S * 5.6 * SLIM, -.30, -.62))
    P = [q, q + (sx * .30, .02, .12), q + (sx * .68, .20, .20), q + (sx * 1.02, .52, .16), q + (sx * 1.22, .95, .0)]
    m.bone('fin' + e, q, q + (sx * .3, 0, .1), 'body')
    m.add(fin(P, [.20, .30, .31, .20, 0], .04), 'fin' + e)
s0 = WAT(PI * .5)
p, fr = way.at(s0)
q = p + TIP @ np.array((0, S * 3.9 * SLIM, 0))
m.bone('blade', q, q + TIP @ np.array((0, .3, 0)), m.near('s', s0))
m.add(fin([q + TIP @ np.array((0, y, z)) for y, z in ((-.02, 0), (.22, .10), (.48, .24), (.74, .44), (.92, .72))], [.10, .26, .30, .19, 0], .035, up=(0, -.5, 1)), 'blade')

m.stance({'jaw': (26, 0, 0)})
AT = m.spines['s'][1]
soft_ = smoothstep(AT, WAT(-.2), WAT(.4)) * (1 - smoothstep(AT, WAT(PI * .72), WAT(PI * .98)))       # the loop of the tail is free, the bulb is not


def pose(x, gulp=None, size=.16, sway=1.):
    """gulp 0..1: where a mouthful is on its way round, from the bulb back along the tail into the flank."""
    b = 1 + .025 * np.sin(TAU * (x - AT / 3))
    if gulp is not None:
        at = np.interp(gulp, (0, 1), (WAT(PI * 1.35), WAT(.1)))
        b = b + size * np.exp(-((AT - at) / .38) ** 2)
    off = np.zeros((len(AT), 3))
    off[:, 0] = .11 * sway * np.sin(TAU * (x - AT / 5)) * soft_
    off[:, 2] = .05 * sway * np.sin(TAU * (x - .25)) * soft_
    return m.lay_spine('s', AT + .10 * soft_ * np.sin(TAU * x) * sway, off, scale=b)


def idle(f, L=110):
    x = f / L
    k_ = pose(x, (x * 1.0 + .0) % 1, .10 * math.sin(PI * x) ** .5)
    k_['body'] = dict(loc=(0, 0, .06 * math.sin(TAU * x)), rot=(1.6 * math.sin(TAU * x - .6), 0, 0))
    k_['jaw'] = (3 - 3 * math.cos(TAU * x), 0, 0)
    k_['head'] = (-1.5 + 1.5 * math.cos(TAU * x), 0, 2.5 * math.sin(TAU * x))
    return k_ | both('fin', 0, 9 * math.sin(TAU * x - .5), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 10 * math.sin(TAU * x - 1.2))}


HIT = 40


def attack(f, L=78):
    x = f / L
    g_ = np.clip((f - 6) / 24, 0, 1)
    k_ = pose(x, float(g_), .34 * math.sin(PI * float(g_)) ** .6, sway=math.cos(PI * x) ** 2)
    k_['body'] = dict(loc=(0, float(kf(f, (0, 0), (24, .55), (33, -.75), (44, -.5), (74, 0))), float(kf(f, (0, 0), (24, .18), (33, 0), (74, 0)))),
                      rot=(float(kf(f, (0, 0), (24, -13), (33, 7), (44, 3), (74, 0))), 0, 0))
    k_['jaw'] = (float(kf(f, (0, 0), (10, -20), (24, -14), (31, 16), (44, 14), (66, 0))), 0, 0)
    k_['head'] = (float(kf(f, (0, 0), (10, 5), (24, 3), (31, -14), (44, -12), (66, 0))), 0, 0)
    for i in range(3):                                          # three rings leave the throat, one after the other, and open as they fly
        t = (f - 31 - 4 * i) / (HIT + 3 - 31)
        if 0 <= t <= 1.35:
            q = min(t, 1.35)
            k_[f'fx_ring{i}'] = dict(loc=(0, -(4.9 - .35 * i) * q, -.12 * q), rot=(0, 80 * q, 0), scale=max(.25 + .62 * q - .25 * i * q, .05) * float(np.interp(t, (0, .08, 1.1, 1.35), (0.01, 1, 1, .01))))
        else:
            k_[f'fx_ring{i}'] = dict(scale=HIDDEN)
    return k_ | both('fin', 0, 0, float(kf(f, (0, 0), (24, -18), (33, 30), (46, 20), (74, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (24, 18), (40, 18), (70, 0)))) | {'blade': (0, 0, 16 * math.sin(TAU * x))}


HIDDEN = forge.HIDDEN


def defend(f, L=64):
    x, g_ = f / L, float(kf(f, (0, 0), (13, 1), (46, 1), (62, 0)))
    k_ = pose(x, float(np.clip((f - 10) / 40, 0, 1)), .2 * math.sin(PI * float(np.clip((f - 10) / 40, 0, 1))))
    k_['body'] = dict(rot=(-10 * g_, 0, 0), loc=(0, .3 * g_, .08 * g_))
    k_ |= {'jaw': (-30 * g_, 0, 0), 'head': (12 * g_, 0, 0)}
    return k_ | both('fin', 0, 10 * g_, -48 * g_) | both('ear', 0, 0, 22 * g_)


def summon(f, L=74):
    g_ = float(kf(f, (0, 1), (54, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k_ = pose(0, float(np.clip((f - 40) / 34, 0, 1)), .2 * math.sin(PI * float(np.clip((f - 40) / 34, 0, 1))))
    k_['body'] = dict(rot=(0, 0, -300 * g_), loc=(0, 1.0 * g_, 1.8 * g_ * (1 - g_)), scale=1 - .92 * g_ ** 1.4)
    k_['jaw'] = (14 * math.sin(PI * float(np.clip((f - 40) / 30, 0, 1))), 0, 0)
    return k_


MOUTH = rim + TIP @ np.array((0, -.55, -.05))
for i in range(3):
    m.light(f'fx_ring{i}', torus_net(.62, .15, 16, 5, .018) + veil(.62, .55, alpha=.25), MOUTH)
m.light('fx_guard', torus_net(1.35, .30, 22, 6, .020), C + (0, -1.9, .1))

m.bake('idle', idle, 110, 4, loop=True)
m.bake('attack', attack, 78, 2, hit=HIT)
m.bake('defend', defend, 64, 3, guard=(13, 46), fx=[dict(bone='fx_guard', start=7, peak=16, end=56, hold=44)])
m.bake('summon', summon, 74, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='attack', frame=26, yaw=38, pitch=10, zoom=1.3, fov=38, shift=(-.09, 0)))
