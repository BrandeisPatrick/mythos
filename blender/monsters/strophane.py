"""Strophane, the Moebius Band: a body with one side and one edge. Follow the white with a finger and it brings you home on the other side of the skin."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *

m = Topo('strophane', 'Strophane, One-Sided Drake', attribute='WIND', level=5, atk=2200, defense=1700, range='melee', reach=3.4,
         lore='It has no other side to be on. Turn your back to it, walk far enough, and you will be facing it.')

K, R, w, thick, LEAN = .74, .98, .36, .062, 44
C = np.array((0, .22, 1.38))
c, s_ = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
EX, EU, EN = np.array((1., 0, 0)), np.array((0, s_, c)), np.array((0, -c, s_))
Q0 = PI / 2                                                    # the top, where the band shows its face to the front
circle = lambda q: C + R * (np.multiply.outer(np.cos(q), EX) + np.multiply.outer(np.sin(q), EU))
out = lambda q: np.multiply.outer(np.cos(q), EX) + np.multiply.outer(np.sin(q), EU)
face = lambda q: np.cos((q - Q0) / 2)[:, None] * EN + np.sin((q - Q0) / 2)[:, None] * out(q)      # half a turn on the way round
q = np.linspace(Q0 - TAU, Q0 + 2 * TAU, 2400)
PER = TAU * R
way = Way(circle(np.linspace(Q0 - TAU, Q0, 800)), circle(np.linspace(Q0, Q0 + TAU, 800)), circle(np.linspace(Q0 + TAU, Q0 + 2 * TAU, 800)),
          normals=lambda P, T: face(np.interp(np.arange(len(P)), np.linspace(0, len(P) - 1, len(q)), q)))
m.bone('body', C, C + (0, 0, .3), 'root')
m.spine(way, 34, 0, PER)
sec = lambda a_: np.stack([np.sin(a_), np.sign(np.cos(a_)) * np.abs(np.cos(a_)) ** .7], 1)
g = sweep(way, lambda s: np.stack([np.full(len(s), w), np.full(len(s), thick)], 1), 0, PER, 170, 32, section=sec)


def band(t):
    """S runs twice round before it is home, Y from edge to edge: the unrolled band. Every line drawn here closes only after the second round."""
    s, a_ = t.z, np.arctan2(t.x, t.y)
    up = np.cos(a_) >= 0
    y = np.sin(a_) * w
    S, Y = np.where(up, s, s + PER), np.where(up, y, -y)
    bank = w * (.18 - .95 * np.cos(PI * S / PER + .25) + .10 * np.sin(5 * PI * S / PER))
    border = (Y - bank) * .85
    edge = w - np.abs(Y)
    white = t.soft(border, .004)
    lines, i, j, far = net(t, S, Y, PER / 20, w / 1.5, None, 1., 1.)
    near = .5 + .5 * np.cos(TAU * s / PER)                      # full by the neck
    node, halo = beads(t, S, PER / 20, 1., border, .020 + .026 * near, .10, edge > .05)
    lay(t, white, lines * (edge > .03), node, border, tone=.35 + .3 * np.cos(Y / w * 1.4), halo=halo, focus=near)
    t.paint(MINT, t.soft(.015 - edge, .004)).raise_(.004, t.soft(.024 - edge, .01))


m.along(g.brush(band))

j1 = PER * .040                                                # the neck leaves the band here, the tail a little before
p1, f1 = way.at(j1)
H, HD = C + np.array((-.02, -.98, 1.20)), unit((.06, 1, -.22))
neck = Way(np.stack([H - HD * z for z in np.linspace(1.8, 0, 40)]), hermite(H, HD * 1.6, p1, f1[:, 1] * 1.5), smooth=60, end=f1[:, 2])
LN = neck.L
shape = lambda s: np.stack([.150 + (w * .72 - .150) * smoothstep(s, LN * .45, LN), .150 + (.030 - .150) * smoothstep(s, LN * .35, LN * .97)], 1)
m.spine(neck, 14, 0, LN, name='n')
m.along(sweep(neck, shape, -.05, LN, 76, 22, tail=.10).brush(skin(lambda s: shape(np.atleast_1d(s)), LN, turns=0, phase=PI, half=1.1, every=0.3, around=6)), 'n')
P, F = neck.at(0.)
F0 = np.array(F)
m.put_head(P, F, 'body', K, pale=True, wears='ribbon')
lames(m, neck, lambda s: shape(np.atleast_1d(s)).mean(1), .14, 3, .30, name='n')
for side in (PI / 2, -PI / 2):                                  # the one edge, lit: two lines that are one
    seam(m, way, lambda s: np.full(len(s), w), PER, 0, side, 0, 0, PER, sides=(1,), wide=.016)
pair_fins(m, neck, .46, .92, .15, spine='n', name='fin')

j2 = PER * .56                                                  # the tail leaves near the bottom
p2, f2 = way.at(j2)
tip = p2 + f2[:, 1] * .55 + np.array((.35, 1.25, .30))
tail = Way(None, hermite(p2, f2[:, 1] * 1.3, tip, unit((.1, 1, .7)) * 1.0), tip + np.multiply.outer(np.linspace(0, .3, 7), unit((.1, 1, .7))), up=f2[:, 2])
LT = tail.L
ts = lambda s: np.stack([(.24 * (1 - smoothstep(s, 0, LT * .55)) + .085) * (1 - .8 * smoothstep(s, LT * .5, LT)), (.030 + .055 * smoothstep(s, .1, LT * .5)) * (1 - .75 * smoothstep(s, LT * .5, LT))], 1)
m.spine(tail, 10, 0, LT, name='t')
m.along(sweep(tail, ts, 0, LT, 64, 18, nose=.10, tail=.04).brush(skin(lambda s: ts(np.atleast_1d(s)), LT, turns=0, phase=0, half=.95, every=0.3, around=6)), 't')
blade(m, tail, LT - .08, 1.0, 't')

m.stance({'jaw': (0, 0, 0)})
AT, AN, ATT = (m.spines[k][1] for k in 'snt')
hold = 1 - np.exp(-((AT - j1) / .5) ** 2) - np.exp(-((AT - PER - j1) / .5) ** 2) - np.exp(-((AT - j2) / .4) ** 2)     # the band runs fast between the roots of neck and tail


def pose(x, glide=.09, push=0., amp=.05):
    off = np.multiply.outer(amp * np.sin(TAU * (x - AT / PER * 2)) * hold, EN)
    k = m.lay_spine('s', AT + glide * np.sin(TAU * (x - AT / PER)) * hold, None)
    for i in range(len(AT)):
        z = k[f's{i}']
        z['loc'] = tuple(np.array(z['loc']) + off[i])
    e = 1 - smoothstep(AN, 0, LN * .85)
    sg = AN - push * e
    o = np.zeros((len(AN), 3))
    o[:, 0] = .05 * np.sin(TAU * (x - AN / 2)) * e
    k |= m.lay_spine('n', sg, o)
    p, f = neck.at(sg[0])
    k |= m.rigid_key('head', p + o[0], f, F0)
    o = np.zeros((len(ATT), 3))
    o[:, 0] = .15 * np.sin(TAU * (x - ATT / 2.2)) * smoothstep(ATT, .1, LT)
    return k | m.lay_spine('t', ATT, o)


def idle(f, L=100):
    x = f / L
    k = pose(x, .10, .05 * math.sin(TAU * x))
    k['body'] = dict(loc=(0, 0, .06 * math.sin(TAU * x - .7)), rot=(0, 3 * math.sin(TAU * x), 0))
    k['jaw'] = (.8 - .8 * math.cos(TAU * x), 0, 0)
    return k | both('fin', 0, 11 * math.sin(TAU * x - .5), 0) | both('ear', 0, 0, 5 * math.sin(TAU * x)) | {'blade': (0, 0, 13 * math.sin(TAU * x - 1.6))}


def attack(f, L=68):
    """It throws itself over once, round the line of the blow, like a drill."""
    x = f / L
    k = pose(x, .10, float(kf(f, (0, 0), (15, -.22), (28, .80), (36, .75), (62, 0))))
    roll = float(kf(f, (0, 0), (14, -30), (31, 372), (42, 360), (68, 360)))
    k['body'] = dict(rot=(0, roll, 0), loc=(0, float(kf(f, (0, 0), (14, .5), (28, -1.5), (38, -1.4), (64, 0))), float(kf(f, (0, 0), (14, .20), (28, .10), (64, 0)))))
    k['jaw'] = (float(kf(f, (0, 0), (15, 6), (24, 30), (28, 24), (30, -5), (40, -5), (56, 0))), 0, 0)
    return k | both('fin', 0, 0, float(kf(f, (0, 0), (14, -14), (24, 42), (40, 26), (62, 0)))) | both('ear', 0, 0, float(kf(f, (0, 0), (18, 22), (36, 20), (62, 0))))


def defend(f, L=60):
    x, g_ = f / L, float(kf(f, (0, 0), (12, 1), (42, 1), (58, 0)))
    k = pose(x, .10, -.42 * g_)
    k['body'] = dict(rot=(-16 * g_, 0, 0), loc=(0, .2 * g_, .06 * g_))
    twist(k, 'head', (14 * g_, 0, 0))
    return k | both('fin', 0, -20 * g_, -34 * g_) | both('ear', 0, 0, 20 * g_) | {'jaw': (-6 * g_, 0, 0)}


def summon(f, L=70):
    g_ = float(kf(f, (0, 1), (54, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = pose(0, .10, -.3 * g_)
    k['body'] = dict(rot=(0, 360 * g_, 0), loc=(0, .9 * g_, 1.5 * g_ * (1 - g_)), scale=1 - .9 * g_ ** 1.5)
    return k


def strip(R_, w_, n=90):
    """The band as a veil of light, with its one edge drawn round twice."""
    q = np.linspace(0, TAU, n + 1)
    ax = np.stack([np.cos(q), 0 * q, np.sin(q)], 1)
    d = np.cos(q / 2)[:, None] * ax + np.sin(q / 2)[:, None] * np.array((0, -1, 0))
    v = np.concatenate([R_ * ax - d * w_, R_ * ax + d * w_])
    f = [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]
    g = Geo(v, f, mat='fx:' + MINT, sharp=180).paint(MINT, .16)
    return g + tube(np.vstack([v[:n + 1], v[n + 1:]]), .018, 6, 1, cap='none').paint(MINT, .85).use('fx:' + MINT)


for i in range(2):
    m.light(f'fx_ring{i}', strip(.60, .11 - .03 * i), (0, -3.7 - .35 * i, 1.65))
m.light('fx_guard', strip(1.05, .20), C + (0, -1.0, .05))

m.bake('idle', idle, 100, 4, loop=True)
m.bake('attack', attack, 68, 1, hit=29, fx=[dict(bone=f'fx_ring{i}', start=27 + 3 * i, peak=34 + 4 * i, end=47 + 4 * i, hold=39 + 4 * i, scale=1.2 - .3 * i) for i in range(2)])
m.bake('defend', defend, 60, 3, guard=(12, 42), fx=[dict(bone='fx_guard', start=6, peak=14, end=52, hold=40)])
m.bake('summon', summon, 70, 2)

if __name__ == '__main__':
    m.finish(ao=.30, card=dict(clip='idle', frame=30, yaw=30, pitch=16, zoom=1.22, shift=(.03, 0)))
