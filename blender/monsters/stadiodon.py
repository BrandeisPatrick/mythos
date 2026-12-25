"""Stadiodon: an elephant that carries its home ground. Stands, pitch and roof are its back, the floodlights are its tusks, two flags its ears."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('stadiodon', 'Stadiodon, the Home Ground', deck='Sports', role='ace', attribute='EARTH', type='Beast', level=8,
            atk=2800, defense=2900, accent=ORANGE, range='ranged',
            lore='Every team dreams of playing at home. This one brings it along, eleven gates, forty thousand seats and all, and it has never once been the visitor.')
Y0, SY = .55, 1.22                                                           # the middle of the ground, and how much longer than wide it is
R0, R1, R2, ZB, ZR = 1.20, 1.62, .86, 1.75, 2.98                             # foot, rim, pitch; height of the foot and of the rim
ZP = 2.30
HC = np.array((0, -1.86, 2.52))
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .9, 1.5), (0, .9, 2.0), 'root')
m.bone('chest', (0, -.2, 1.7), (0, -.8, 1.9), 'hips')
m.bone('neck', (0, -1.0, 2.1), (0, -1.5, 2.35), 'chest')
m.bone('head', HC + (0, .3, -.05), HC + (0, -.3, -.05), 'neck')
TR = [HC + (0, -.48, -.12), HC + (0, -.74, -.44), HC + (0, -.84, -.86), HC + (0, -.86, -1.28), HC + (0, -.96, -1.62), HC + (0, -1.18, -1.78)]
trunk = m.chain('trunk', [tuple(q) for q in TR], 'head')
m.bone('ear.L', HC + (.42, .12, .18), HC + (1.1, .3, .1), 'head')
m.bone('ear2.L', HC + (.85, .24, .12), HC + (1.4, .4, .0), 'ear.L')
tail = m.chain('tail', [(0, 2.20, 1.95), (0, 2.46, 1.75), (0, 2.55, 1.42), (0, 2.56, 1.10)], 'hips')
LEG = {'f': [(.68, -.36, 1.50), (.76, -.46, .90), (.76, -.38, .30)], 'b': [(.68, 1.46, 1.50), (.76, 1.34, .90), (.76, 1.52, .30)]}
quad(m, {'f': LEG['f']}, 'chest')
quad(m, {'b': LEG['b']}, 'hips')
m.mirror_bones()
m.bone('fx_ball', (0, -3.2, 2.0), (0, -3.2, 2.4), 'root')
m.bone('fx_burst', (0, -6.3, 1.3), (0, -6.3, 1.8), 'root')
m.bone('fx_ring', (0, -6.3, 1.3), (0, -6.3, 1.8), 'root')
m.bone('fx_ward', (0, -3.7, 1.7), (0, -3.7, 2.3), 'root')

# ---- the ground: outside arches, a roof ring, stands that fall to the pitch
prof = [(0, ZB - .22), (.55, ZB - .20), (R0 - .12, ZB - .10), (R0, ZB + .02), (R0 + .12, ZB + .30), (R1 - .16, ZB + .74), (R1 - .02, ZR - .16), (R1 + .05, ZR - .02), (R1 + .02, ZR + .06), (R1 - .16, ZR + .04),
        (R1 - .20, ZR - .06), (R2 + .36, ZP + .30), (R2 + .06, ZP + .06), (R2, ZP), (.4, ZP), (0, ZP)]
gr = lathe(spline(np.array(prof), 2), 80).scale(1, SY, 1)
gr.p0 = gr.v.copy()


def ground_(t):
    x, y, z = t.x, t.y / SY, t.z
    a, r, up = np.arctan2(y, x), np.hypot(x, y), t.n[:, 2]
    rin = R2 + (z - ZP) * .95                                               # anything well inside the wall is a stand
    inside = t.soft(R1 - .17 - (ZR - z) * .10 - r, .01) * t.soft(z - ZP + .02, .01)
    outer = 1 - inside
    # outside: orange, with tall ink arches between chalk ribs
    t.paint(t.ramp(z, [(ZB - .2, '#8a340a'), (ZB + .4, ORANGE), (ZR, PEACH)]))
    n = 16
    u = ((a / (2 * np.pi) * n) % 1 - .5) * 2 * np.pi * r / n                   # metres from the middle of an arch
    w, z0, z1 = .15, ZB + .16, ZB + .74
    sd = np.maximum(np.abs(u) - w, z0 - z)
    arc_ = np.where(z > z1, np.hypot(u, z - z1) - w, sd)
    side = t.soft(.75 - np.abs(up), .15) * outer
    t.shade(.45, t.soft(.05 - arc_, .02) * side, DUSK)
    t.paint(CHALK, t.soft(.035 - arc_, .004) * side).paint(t.ramp(z, [(z0, '#0c1122'), (z1 + .1, STEEL)]), t.soft(-arc_, .004) * side).raise_(-.014, t.soft(-arc_, .012) * side)
    b = t.band(z, ZB + 1.02, .13, .005) * outer
    t.paint(INK, b)
    t.paint(CHALK, (t.band(z, ZB + 1.105, .028, .004) + t.band(z, ZB + .935, .028, .004)) * outer)
    t.paint(CHALK, t.soft(z - ZR + .06, .008) * t.soft(r - R1 + .22, .01)).light(.4, t.soft(z - ZR + .0, .01) * smoothstep(up, .5, 1), '#ffffff')      # the roof
    t.shade(.5, t.soft(ZB - .02 - z, .05), INK)
    # inside: stands in blocks of colour, aisles between them, a gangway half way up
    m_ = 20
    k = np.floor(a / (2 * np.pi) * m_ + .5)
    f = ((a / (2 * np.pi) * m_ + .5) % 1 - .5) * 2 * np.pi * r / m_
    tone_ = np.array([(k_ * 7) % 5 for k_ in (k + 100)]) / 5
    seat = np.where((tone_ < .55)[:, None], rgb(ORANGE), np.where((tone_ < .75)[:, None], rgb(CHALK), rgb('#33406a'))).astype(np.float32)
    t.paint(seat, inside)
    t.shade(.30, inside * t.stripes(z, .085, .30, soft=.010), INK)              # rows
    t.paint('#c9bfae', inside * t.soft(.026 - (np.pi * r / m_ - np.abs(f)), .004))
    t.paint('#c9bfae', inside * t.band(z, ZP + .34, .045, .005)).shade(.35, inside * smoothstep(z, ZR - .1, ZP), INK)
    # the pitch
    p = t.soft(R2 + .01 - r, .008) * t.soft(up - .5, .1)
    t.paint('#4f9a3a', p).paint('#63b049', p * t.stripes(t.y, .34, .5, soft=.008))
    L, W = .72 * SY, .56
    line = lambda d: t.soft(.013 - np.abs(d), .004) * p
    box = np.maximum(np.abs(t.x) - W, np.abs(t.y) - L)
    t.paint('#fbfff2', line(box) + line(np.hypot(t.x, t.y) - .19) + line(t.y) * t.soft(-box, .004) + t.soft(.03 - np.hypot(t.x, t.y), .004) * p)
    for s in (-1, 1):
        t.paint('#fbfff2', line(np.maximum(np.abs(t.x) - .27, np.abs(t.y - s * L) - .19)) * t.soft(-box + .013, .004))
    t.shade(.45, t.hollow * outer, DUSK)
    # sign and number on the wall
    col = t.col.copy()
    kickoff(t, (0, ZB + .62), .27, 'back', on=(-t.x, t.y, z))
    t.col = t.col * outer[:, None] + col * inside[:, None]                      # only on the wall


m.add(cloth_(gr.move(0, Y0, 0), ground_), bones=['hips', 'chest'], power=2)

# ---- the elephant under it: belly, shoulders, legs in socks
bl = tube([(0, -.98, 1.86), (0, -.45, 1.66), (0, .5, 1.58), (0, 1.45, 1.66), (0, 2.10, 1.86)], [(.46, .44), (.86, .56), (.98, .56), (.88, .54), (.40, .36)], 30, 4)


def jersey(t):
    tone(t, '#10162a', INK, STEEL, '#0a0e1c')
    t.paint(ORANGE, t.band(t.wy, -.62, .05, .005) + t.band(t.wy, 1.72, .05, .005)).paint(CHALK, t.band(t.wy, -.72, .05, .005) + t.band(t.wy, 1.82, .05, .005))


m.add(cloth_(bl, jersey), bones=['hips', 'chest'], power=3)
for k, p in LEG.items():
    l = rope([np.add(p[0], (-.10, 0, .22)), p[0], p[1], p[2], np.add(p[2], (0, 0, .0001 - .05))], [.30, .38, .32, .30, .24], 6, 0, 0, 5)
    m.add(cloth_(l, sock(.20, 1.55, CHALK, ORANGE, (.36, .50))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    f = lathe([(0, .10), (.30, .10), (.335, .04), (.37, -.12), (.39, -.24), (.37, -.30), (0, -.30)], 30, 2)

    def foot(t):
        tone(t, '#10162a', INK, STEEL, '#0a0e1c')
        a = np.arctan2(t.x, -t.y)
        for q in (-.62, 0, .62):                                             # three nails, painted as studs
            d = np.hypot((a - q) * .37, (t.z + .20) * 1.0) - .085
            t.paint(CHALK, t.soft(-d, .005)).raise_(.010, t.soft(-d, .01))
        t.paint(ORANGE, t.band(t.z, .045, .05, .004))
    f.p0 = f.v.copy()
    m.add(cloth_(f.move(*p[2]), foot), f'{k}3.L', mirror=True)

# ---- neck and head: leather panels like a ball
nk = tube([(0, -.86, 1.74), (0, -1.16, 1.98), (0, -1.58, 2.32)], [(.50, .34), (.50, .42), (.50, .48)], 28, 4)
m.add(cloth_(nk, lambda t: (tone(t, '#10162a', INK, STEEL, '#0a0e1c'), t.paint(CHALK, t.band(t.wy, -1.28, .06, .005)), t.paint(ORANGE, t.band(t.wy, -1.17, .06, .005)))), bones=['chest', 'neck', 'head'], power=5)
hd = fuse([ball((.60, .56, .60), 26, 18).move(0, .04, .08), ball((.32, .34, .30), 18, 12).move(.22, .06, .46), ball((.32, .34, .30), 18, 12).move(-.22, .06, .46),
           tube([(0, -.10, .0), (0, -.42, -.10), (0, -.66, -.34)], [(.46, .42), (.36, .34), (.25, .24)], 22, 4), ball((.40, .34, .30), 18, 12).move(0, -.10, -.34)], .05, 6, 5200).move(*HC)


def hide_(t):
    x, y, z = t.wx, t.wy - HC[1], t.wz - HC[2]
    tone(t)
    seam(t, x, y * .8 + z, smoothstep(t.n[:, 2] - t.n[:, 1] * .4, .1, .4))
    seam(t, z - .02 + .55 * np.clip(y + .1, -.6, .0) * -.4, y, smoothstep(np.abs(t.n[:, 0]), .4, .6) * t.soft(y - .02, .02))
    b = t.shape([(-.62, -.06), (-.60, .16), (-.36, .27), (-.12, .20), (-.10, .04), (-.30, -.06)], 'side', on=(x, y, z))
    t.paint(INK, b)
    kickoff(t, (0, .22), .18, 'front', on=(x, y, z))
    t.light(.22, smoothstep(t.n[:, 2], .85, 1), '#fff0d0')


m.add(hide(hd, hide_), 'head')
fc = (.80, -.60, .04)
ep, en = land(hd, HC + (.42, -.34, .10), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .85 + np.array(fc) * .15), .155, 16, socket=1.02)
brw = tube([(.20, HC[1] - .60, HC[2] + .22), (.40, HC[1] - .44, HC[2] + .285), (.545, HC[1] - .16, HC[2] + .27)], [.035, .062, .03], 12, 4)
m.add(cloth_(brw, lambda t: t.paint(t.ramp(t.n[:, 2], [(-1, '#b8a79a'), (.2, CHALK), (1, '#ffffff')]))), 'head', mirror=True)

# ---- the trunk: the ribbed tube through which teams come out
n_, S_ = 15, spline([tuple(q) for q in TR], 10)
way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1))])
s = np.linspace(0, way[-1], n_ * 4 + 1)
rr = np.interp(s / way[-1], [0, .3, .7, 1], [.25, .205, .16, .15]) * (1 - .13 * (.5 + .5 * np.cos(np.arange(len(s)) / 4 * 2 * np.pi)))
tr = tube(np.stack([np.interp(s, way, S_[:, i]) for i in range(3)], 1), rr, 20, 1, 'flat', sharp=180)
PIT = way[-1] / n_


def tunnel(t):
    k = t.z / PIT
    i = np.floor(k)
    v = k % 1
    t.paint(ORANGE).paint(CHALK, t.soft(((i % 4) == 3) - .5, .01) * 1.)
    up = -t.n[:, 1]
    t.shade(.45, smoothstep(np.abs(v - .5), .30, .5), DUSK).light(.25, smoothstep(up, .5, 1) * smoothstep(np.abs(v - .5), .3, .1), '#fff0d0').shade(.3, smoothstep(up, .1, -.9), DUSK)
    end = t.soft(t.z - way[-1] + .015, .004)
    t.paint(INK, end)


m.add(cloth_(tr, tunnel), bones=['head', *trunk], power=6)

# ---- tusks: chalk masts, each with a panel of six lamps
q0 = HC + (.30, -.42, -.34)
P_ = [q0 + (-.05, .14, .10), q0, q0 + (.16, -.40, -.20), q0 + (.27, -.82, -.10), q0 + (.30, -1.12, .22)]
tk = tube([tuple(q) for q in P_], [.10, .115, .092, .072, .055], 16, 5)


def mast(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#a8968c'), (0, CHALK), (1, '#ffffff')]))
    t.paint(ORANGE, t.band(t.z, .30, .11, .005)).paint(INK, t.band(t.z, .385, .025, .004) + t.band(t.z, .215, .025, .004))


m.add(shell_(tk, mast), 'head', mirror=True)
top, dr = P_[-1], np.array((.10, -.93, .36))
dr = dr / np.linalg.norm(dr)
pn = block((.44, .10, .32), 1, .03)
m.add(cloth_(pn, rubber()).aim(top + dr * .02, (0, .36, .93), dr), 'head', mirror=True)
lm = join([ball((.058, .035, .058), 12, 8).move(x, -.055, z) for x in (-.135, 0, .135) for z in (-.072, .072)])
m.add(lm.paint('#fff6d0').use('glow:#ffe9a0').aim(top + dr * .02, (0, .36, .93), dr), 'head', mirror=True)

# ---- ears: two club flags
us, vs = np.linspace(0, 1, 11), np.linspace(-1, 1, 9)
cv = []
for u in us:
    h = .40 + .42 * math.sin(math.pi * min(u * .85 + .12, 1)) - .10 * u
    cv.append([(u * 1.22, .16 * u + .10 * math.sin(u * 5.2) * u, v * h - .20 * u - .08 * u * abs(v)) for v in vs])
er = loft(cv, thick=.05, sharp=180)
er.p0 = er.v.copy()


def flag(t):
    x, z = t.x, t.z + .20 * t.x
    t.paint(t.ramp(t.z, [(-.9, RUST), (0, ORANGE), (.8, PEACH)]))
    h = .40 + .42 * np.sin(np.pi * np.minimum(x / 1.22 * .85 + .12, 1)) - .10 * x / 1.22
    e = np.maximum(np.abs(z) - h + .09, x - 1.12)
    t.paint(CHALK, t.soft(e, .005)).paint(INK, t.band(e, -.012, .024, .004))
    f = .5 + .5 * np.sin(x / 1.22 * 5.2 + 2.2)
    t.shade(.28, f, DUSK)
    u, v = x - .62, z + .02                                                     # a ball with its seams, no number: two equal numbers read as one
    r = np.hypot(u, v)
    t.paint(INK, t.soft(.30 - r, .005)).paint(CHALK, t.soft(.262 - r, .005))
    on = t.soft(.262 - r, .005)
    for d in (np.abs(u), np.abs(v), np.abs(np.hypot(u - .36, v) - .235), np.abs(np.hypot(u + .36, v) - .235)):
        t.paint(INK, on * t.soft(.016 - d, .004))


g = cloth_(er, flag)
m.add(g.copy().rot(0, 0, 14).move(*(HC + (.44, .10, .22))), bones=['ear.L', 'ear2.L'], power=3, mirror=True)
for s_ in (1, -1):
    m.add(cloth_(rod(HC + (.45 * s_, .08, -.28), HC + (.45 * s_, .08, .76), .05), lambda t: t.paint(CHALK).paint(ORANGE, t.band(t.wz, HC[2] + .70, .10, .004))), 'ear.' + 'LR'[s_ < 0])

# ---- tail: a corner flag's pole and cloth
tl = tube([(0, 2.10, 1.98), (0, 2.46, 1.75), (0, 2.55, 1.42), (0, 2.56, 1.10)], [.10, .062, .05, .045], 10, 4)
m.add(cloth_(tl, rubber()), bones=['hips', *tail], power=5)
m.add(cloth_(tube([(0, 2.55, 1.20), (0, 2.58, .98), (0, 2.60, .66)], [.05, .12, .008], 12, 4), lambda t: tone(t)), tail[-1])

# ---- effects: the ball is shot from the trunk
bb = ball(.30, 20, 14).move(0, -3.2, 2.0)
bb.paint(CHALK, 1.).tint(ORANGE, smoothstep(np.sin((bb.v[:, 0]) * 21) * np.sin((bb.v[:, 2] - 2.0) * 21), .25, .45))
m.add(bb.use('fx'), 'fx_ball')
for i, r in enumerate((.34, .26, .18)):
    m.add(ring(r, .022, 28, 6).rot(90).move(0, -2.85 + i * .26, 2.0).paint(PEACH, alpha=.65 - .15 * i).use('fx'), 'fx_ball')
burst(m, 'fx_burst', (0, -6.3, 1.3), 22, 1.45, .12, CONFETTI)
rings(m, 'fx_ring', (0, -6.3, 1.3), ((.85, .09, ORANGE), (1.18, .05, CHALK)))
net(m, 'fx_ward', (0, -3.7, 1.7), 3.9, 2.9, (11, 8))

# ---- moves
FT = {'f': ((.78, -.50, .30), (-.78, -.24, .30)), 'b': ((.78, 1.40, .30), (-.78, 1.66, .30))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, -.02), rot=(-2, 0, -3)), 'neck': (0, 0, 4), 'head': (2, 0, 5), 'trunk3': (-6, 0, 0), 'trunk4': (-10, 0, 0), 'trunk5': (-14, 0, 0)}, FT, (.2, -1, 0), 8))
pin(m, LEG)
ears = lambda a: both('ear', 0, 0, a)
sway = [dict(bones=trunk, axis='y', amp=4, cycles=1, lag=.12), dict(bones=tail, axis='y', amp=9, cycles=2, lag=.12)]
m.clip('idle', 100, {25: ears(12), 50: {'hips': dict(loc=(0, 0, -.035)), 'neck': (2, 0, -2), 'head': (2, 0, -3), **ears(-6)}, 75: ears(10)}, wave=sway, loop=True)
curl = lambda f: {f'trunk{i + 1}': (a * f, 0, 0) for i, a in enumerate((-14, -26, -34, -38, -36))}
draw = {'hips': dict(loc=(0, .26, -.02), rot=(-5, 0, 0)), 'neck': (-12, 0, 0), 'head': (-16, 0, -2), **{f'trunk{i + 1}': (a, 0, 0) for i, a in enumerate((24, 30, 26, 20, 16))}, **ears(-34)}
shoot = {'hips': dict(loc=(0, -.34, -.08), rot=(4, 0, 0)), 'neck': (8, 0, 0), 'head': (-4, 0, -4), **{f'trunk{i + 1}': (a, 0, 0) for i, a in enumerate((-26, -20, -10, 4, 14))}, **ears(26)}
less = lambda p, f: {b: {q: tuple(x * f for x in w) for q, w in (v if isinstance(v, dict) else {'rot': v}).items()} for b, v in p.items()}
W_, o_ = fk(m, shoot)[trunk[-1]]
mouth = o_ + W_ @ (np.array(TR[-1]) - TR[-2])
org = np.array((0, -3.2, 2.0))
m.clip('attack', 84, fly({17: draw, 23: less(draw, 1.06), 28: shoot, 36: less(shoot, .95), 54: less(shoot, .25)}, 'fx_ball', (27, 29, 40, 42), mouth - org + (0, -.1, 0), np.array((0, -6.0, 1.35)) - org, .55),
       fx=[dict(bone='fx_ball', start=27, peak=29, hold=40, end=42), dict(bone='fx_burst', start=40, peak=51, hold=52, end=62), dict(bone='fx_ring', start=40, peak=49, hold=50, end=57)],
       wave=[dict(bones=tail, axis='y', amp=8, cycles=2, lag=.12)], hit=41,
       ik={'fL': {8: (0, 0, 0), 16: (0, .02, .42), 23: (0, .02, .46), 28: (0, -.34, 0), 46: (0, -.34, 0), 52: (0, -.16, .12), 59: (0, 0, 0)}})
shut = lambda y: {'hips': dict(loc=(0, y, -.14), rot=(3, 0, 0)), 'neck': (10, 0, 0), 'head': (12, 0, 0), **curl(-.55), **ears(-62), **both('ear2', 0, 0, -26)}
m.clip('defend', 64, {10: shut(0), 24: shut(.15), 46: shut(.03)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=46, end=55)], wave=[dict(bones=tail, axis='y', amp=8, cycles=2, lag=.12)], guard=(9, 48))
rest = {'hips': dict(loc=(0, 0, -.55), rot=(2, 0, 0)), 'neck': (16, 0, 0), 'head': (14, 0, 0), 'trunk1': (6, 0, 0), 'trunk2': (-16, 0, 0), 'trunk3': (-34, 0, 0), 'trunk4': (-30, 0, 0), 'trunk5': (-20, 0, 0), **ears(48)}
call = lambda k: {'hips': dict(loc=(0, .06, .05), rot=(-6, 0, 0)), 'neck': (-12, 0, 0), 'head': (-18 + k, 0, 0), **{f'trunk{i + 1}': (a, 0, 0) for i, a in enumerate((-36, -44, -40, -26 + k, 6))}, **ears(-30 + k * 3)}
m.clip('summon', 66, {0: rest, 15: rest, 32: call(0), 38: call(6), 44: call(0), 50: call(5)}, wave=[dict(bones=tail, axis='y', amp=8, cycles=2, lag=.12)])

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=34, pitch=16, zoom=1.08))
