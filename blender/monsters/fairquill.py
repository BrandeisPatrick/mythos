"""Fairquill, Terror of the Back Nine: a siege engine whose beam is one gigantic golf club. A frame of lacquered oak, a counterweight with the dimples of a ball, a winch, and on a
strip of real turf the ball on its tee. Its boast: it needs a single stroke."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('fairquill', 'Fairquill, Terror of the Back Nine', H=3.0, role='small', attribute='EARTH', level=3, atk=1200, defense=2000, accent='#f47b20', range='ranged',
          lore='The ninth hole lay behind a castle wall, and the club would not move it. So the members built this. The wall is gone, and the score still stands at one under.')
AX = A(0, .25, 1.98)                                                         # the axle
LEN = 1.80                                                                   # from the axle to the sole of the club
c.bone('body', (0, .25, .3), (0, .25, .7), 'root')
c.bone('arm', AX, AX - A(0, 0, .6), 'body')
c.axes['arm'] = A(1, 0, 0)


def wood(t):
    oak(t, 'z')
    light(t, .78, '#4a1420', .6, .08)


# ---------------------------------------------------------------- the frame
def beam_(p, q, r=(.085, .075), cap_=True):
    g = tube([p, A(*p) + (A(*q) - A(*p)) * .5, q], [r, r, r], 4, 1, cap='flat', up=(1, 0, 0), section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], sharp=30).bevel(.014, 1).subdiv(2, simple=True)
    g.sharp = 30
    return g


def framep(t):
    wood(t)
    for z in (.42, 1.62):
        k = t.band(t.wz, z, .075)
        lacquer(t, k)
        gold(t, np.maximum(t.band(t.wz, z - .045, .016), t.band(t.wz, z + .045, .016)))


for x in (1, -1):
    G = [beam_((x * .98, y, .16), (x * .60, .25 + (y - .25) * .06, 2.06)) for y in (-.62, 1.12)]
    G.append(beam_((x * .855, -.33, .80), (x * .855, .83, .80), (.06, .06)))
    put(c, join(G), framep)
    put(c, beam_((x * .98, -1.35, .11), (x * .98, 1.45, .11), (.10, .11)), lambda t: (oak(t, 'y'), gold(t, t.soft(np.abs(t.wy - .05) - 1.30)), light(t, .9, '#4a1420', .6, .08)))
    put(c, lathe([(0, -.12), (.15, -.12), (.19, -.08), (.19, .06), (.15, .10), (.07, .12), (.05, .17), (0, .18)], 28, 2, 60).rot(0, 90 * x, 0).move(x * .60, .25, 1.98), solid(gold), 'body', 'metal')
for y in (-1.02, 1.18):
    put(c, beam_((-.98, y, .13), (.98, y, .13), (.075, .075)), lambda t: (oak(t, 'x'), light(t, .9, '#4a1420', .6, .08)))
put(c, tube([(-.62, .25, 1.98), (.62, .25, 1.98)], .062, 14, 1), solid(iron), 'body', 'metal')


def turf(t):
    n = t.noise(.05, 4, 2)
    s = np.floor((t.wy + 10) / .22) % 2
    t.paint(t.ramp(n * .35 + s * .8, [(-.3, '#1c4a2c'), (.4, '#2f6b38'), (1.2, '#4f8f45')])).raise_(.010, t.noise(.02, 5, 1))
    t.paint('#4a2c1c', t.soft(.095 - t.wz)).shade(.4, t.hollow, '#0a1a2a')


put(c, firm(block((1.36, 2.02, .13), 1., .05, 2)).move(0, .06, .105), turf, 'body', 'hair')

# ---------------------------------------------------------------- the club: grip and counterweight above, the great head below. Modelled hanging straight down
z_ = lambda q: AX[2] - q


def shaft(t):
    q = AX[2] - t.wz
    iron(t)
    t.light(.25, smoothstep(np.abs(t.n[:, 0]), .5, .1), '#dfe8ff')
    for s in (.34, .74, 1.10):
        gold(t, t.band(q, s, .035))
    lacquer(t, t.soft(q - 1.24))
    gold(t, np.maximum(t.band(q, 1.24, .022), t.band(q, 1.36, .014)))
    shine(t, .95)


put(c, tube([(0, .25, z_(-.42)), (0, .25, z_(0)), (0, .25, z_(.8)), (0, .25, z_(1.30)), (.02, .25, z_(1.55))], [.062, .064, .052, .050, .060], 14, 3, sharp=180), shaft, 'arm', 'metal')
put(c, lathe([(.0, -.13), (.115, -.13), (.13, -.09), (.13, .09), (.115, .13), (0, .13)], 28, 1, 60).move(0, .25, AX[2]), solid(gold), 'arm', 'metal')


def dimples(t):
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    n = 210
    i = np.arange(n) + .5
    ph, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    P = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1).astype(np.float32)
    q = np.concatenate([(d[k:k + 60000].astype(np.float32) @ P.T).max(1) for k in range(0, len(d), 60000)])
    r = np.arccos(np.clip(q, -1, 1))
    ivory(t)
    t.shade(.34, smoothstep(.088 - r, .0, .03), '#6a5a78').raise_(-.010, smoothstep(.095 - r, 0, .05)).light(.25, np.exp(-((r - .098) / .012) ** 2), '#ffffff')
    return d


def weight(t):
    d = dimples(t)
    k = np.abs(d[:, 2])
    lacquer(t, t.soft((.13 - k) * .4))
    gold(t, t.soft((.018 - np.abs(k - .15)) * .4))
    a = np.arctan2(d[:, 0], -d[:, 1])
    u = np.abs((a / (2 * np.pi) * 10) % 1 - .5) * 2 * np.pi / 10
    gold(t, t.soft((.085 - u - k * 1.1) * .4))
    light(t, .95, '#2a1a50', .6, .06)


put(c, tube([(0, .25, z_(-.38)), (0, .25, z_(-.56))], .105, 16, 1), solid(gold), 'arm', 'metal')
g = ball(.40, 36, 24)
g.p0 = g.v.copy()
c.add(g.move(0, .25, z_(-.86)).use('bone').surface('smooth').brush(weight), 'arm')


def clubhead(t):
    """A driver: dark lacquer, a golden sole, one ivory line round the crown; its face looks at the enemy."""
    x, y, z = t.wx, t.wy - .25, t.wz - z_(1.66)
    lacquer(t)
    t.light(.12, np.exp(-((z - .10) / .05) ** 2), '#ffc890')
    r = np.hypot((x + .17) / .40, (y - .10) / .40)
    ivory(t, t.soft((.028 - np.abs(r - .74)) * .3) * (z > .02))
    gold(t, t.soft((.012 - np.abs(r - .80)) * .3) * (z > .02))
    gold(t, t.soft(-.070 - z))
    k = np.abs(np.hypot((x + .17), (y - .12)) - .0)
    s = t.soft(.025 + .13 * np.abs(np.cos(np.arctan2(x + .17, y - .12) * 2)) ** 5 - k) * (z > .05)
    gold(t, s)
    shine(t, .95)


def facep(t):
    gold(t)
    z = t.wz - z_(1.66)
    k = np.abs((z / .040) % 1 - .5) * .040
    on = t.soft(.33 - np.abs(t.wx + .17)) * t.soft(.105 - np.abs(z))
    t.shade(.7, t.soft(.0065 - k) * on, '#4a2008').raise_(-.006, t.soft(.007 - k) * on)
    light(t, .95, '#5a2a10', .5, .1)


g = ball(1., 40, 24)
v = g.v
v[:, 0] = np.sign(v[:, 0]) * np.abs(v[:, 0]) ** .88 * .46 - .17
fr = v[:, 1] < 0
v[:, 1] = np.where(fr, v[:, 1] * .13, v[:, 1] * .46)
v[:, 2] = np.where(v[:, 2] < 0, -np.abs(v[:, 2]) ** .7 * .135, v[:, 2] * .175)
put(c, g.move(0, .25, z_(1.66)), clubhead, 'arm', 'bone')
o = [(-.60, -.02), (-.55, .09), (-.36, .150), (-.06, .150), (.16, .09), (.24, -.01), (.18, -.10), (-.10, -.135), (-.40, -.135), (-.56, -.10)]
put(c, plate(o, .07, .012, rings=3, res=3).move(0, .25 - .125, z_(1.66)), facep, 'arm', 'metal')
put(c, tube([(.03, .25, z_(1.40)), (.02, .25, z_(1.62))], [.070, .085], 16, 1), solid(gold), 'arm', 'metal')

# ---------------------------------------------------------------- the winch at its side
c.gear('win', (1.10, .54, .80), (1, 0, 0), .34, 14, 'body', thick=.10, spokes=6)
c.mesh('pin', 'win', -60, 8, spokes=0, thick=.10, metal=copper)

# ---------------------------------------------------------------- the ball
TEE = A(-.17, -.04, .17)
BALL = TEE + A(0, 0, .235)
put(c, lathe([(0, 0), (.022, .0), (.026, .05), (.050, .10), (.066, .115), (.0, .10)], 16, 2, 180).move(*TEE), solid(lacquer), 'body', 'bone')
c.bone('ball', BALL, BALL + A(0, 0, .2), 'body')


def shot(t):
    dimples(t)
    t.paint(t.ramp(t.z, [(-.14, '#ffc45a'), (.0, '#fff0c0'), (.14, '#ffffff')]), .6)


g = ball(.135, 26, 18)
g.p0 = g.v.copy()
c.add(g.move(*BALL).use('glow:#ffdc90').surface('smooth').brush(shot), 'ball')

# ---------------------------------------------------------------- light of the moves
HIT = A(0, -6.2, 1.2)
c.comet(r=.30, L=3.2)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.2, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.5, 11, .15)
c.fx_ring('fx_tee', BALL, (0, -1, .3), .75, .2, marks=0)
c.fx_ring('fx_wall', (0, -1.7, 1.2), (0, -1, 0), 1.35, .2, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 1.7, .2, up=(0, -1, 0), marks=0)
R0 = 128                                                                    # degrees that the club is drawn back at rest
c.base = {'arm': (R0, 0, 0)}
c.ready()
# ================================================================ movement
arm = lambda k: c.run('arm', {f: v for f, v in k.items()}, 1)
gears = lambda k: c.train(['win', 'pin'], k, 2)
ball_ = lambda k: {f: {'ball': dict(scale=s)} for f, s in k.items()}
b = lambda x=0, y=0, z=0: {'body': dict(rot=(x, 0, 0), loc=(0, y, z))}
c.play('idle', 96, arm({0: 0, 48: 3.5, 96: 0}), gears({0: 0, 48: .5, 96: 0}), ball_({0: 1, 24: 1.07, 48: 1, 72: 1.07, 96: 1}), loop=True)
H, L = 42, 104
M = BALL + A(0, -.1, .05)
c.play('attack', L, arm({0: 0, 18: 24, 24: 26, 30: -110, 32: -R0 - 12, 36: -R0 - 105, 41: -R0 - 128, 52: -R0 - 112, 60: -R0 - 116, 92: 3, 98: -1, L: 0}), gears({0: 0, 18: 4, 24: 4, 34: -14, 41: -17, 60: -16, 94: 0, L: 0}),
       {0: b(), 18: b(2, .03), 24: b(2.5, .03), 31: b(-3, -.10), 37: b(-6, -.16, .02), 44: b(2), 54: b(), L: b()},
       ball_({0: 1, 18: 1.15, 30: 1.2, 31: HIDDEN, 80: HIDDEN, 90: 1.2, 96: 1, L: 1}),
       c.show('fx_tee', (31, .3), (37, 1.2), (42, 1.5), (46, .01)), c.show('fx_comet', (31, .7, M), (36, 1.15, M + (HIT - M) * .5 + A(0, 0, .75)), (H, 1.5, HIT), (H + 2, .1, HIT)),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 14, 1.6), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)
# the club comes round and stands before the frame, its broad head up
c.play('defend', 68, arm({0: 0, 9: -R0 - 30, 14: -R0 - 78, 17: -R0 - 72, 46: -R0 - 72, 62: 3, 68: 0}), gears({0: 0, 14: -12, 46: -12, 62: 0, 68: 0}), {0: b(), 12: b(3, .06), 46: b(3, .06), 68: b()},
       c.show('fx_wall', (12, .2), (18, 1.1), (21, 1.), (46, 1.), (52, .1)), guard=(15, 46))
# frame first, then the club swings down out of the sky, twice round, and the winch takes hold of it
L = 90
c.play('summon', L, {0: b(0, 0, 5.2), 16: b(0, 0, 0), 20: b(0, 0, .12), 25: b(), L: b()}, arm({0: 560, 16: 470, 40: 110, 54: -14, 62: 5, 70: 0, L: 0}), gears({0: 30, 40: 10, 60: 0, L: 0}), ball_({0: HIDDEN, 58: HIDDEN, 68: 1.4, 76: 1, L: 1}),
       c.show('fx_floor', (16, .3), (28, 1.2), (36, 1.5), (41, .02)))
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=52, pitch=8, zoom=1.12, shift=(-.040, -.077)))
