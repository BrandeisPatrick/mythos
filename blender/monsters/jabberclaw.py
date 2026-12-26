"""Jabberclaw, Bell of the First Round: a siege crane whose wrecking ball is the bell of the ring. Bronze and spikes on a chain, a corner post with its orange pad for a mast,
a beam of oak, a block of iron to balance it. Its danger: it brakes, and the bell flies on. (Winner of the two drafts, sports_drafts.py.)"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('jabberclaw', 'Jabberclaw, Bell of the First Round', H=4.0, role='small', attribute='EARTH', level=3, atk=1300, defense=1900, accent='#f47b20', range='melee', reach=3.5,
          lore='It rings once for every round, and no opponent has yet been there for the second.')
c.bone('body', (0, .95, .50), (0, .95, .9), 'root')
LQ = (LQ_LO, globals()['LQ'], LQ_HI)
bronze = lambda t, m=1.: t.paint(t.ramp(t.n[:, 2] * .75 - t.n[:, 1] * .25, [(-1, '#3f1c0c'), (-.1, '#a3622a'), (.55, '#d8964a'), (1, '#ffdf9e')]), m)


def rod(p, q, r, **k):
    return tube([p, (A(*p) + A(*q)) / 2, q], [r] * 3, 12, 1, sharp=60, **k)


def beam4(p, q, r, up=(1, 0, 0)):
    g = tube([p, A(*p) + (A(*q) - A(*p)) * .5, q], [r] * 3, 4, 1, cap='flat', up=up, section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], sharp=30).bevel(.014, 1).subdiv(2, simple=True)
    g.sharp = 30
    return g


def chain(p, q, r=.055, w=.017):
    """Links from p to q, every other one turned."""
    p, q = A(*p), A(*q)
    d = unit(q - p)
    s = unit(np.cross(d, A(.3, .9, .2)))
    u = np.cross(d, s)
    n = max(2, int(round(np.linalg.norm(q - p) / (r * 2.5))))
    out = []
    for i in range(n):
        c_ = p + (q - p) * (i + .5) / n
        e = s if i % 2 else u
        h = np.linalg.norm(q - p) / n * .5 + w * 1.4
        out.append(tube([c_ + e * r * .75 * math.sin(a) + d * h * math.cos(a) for a in np.linspace(0, 2 * math.pi, 13)], w, 6, 1, sharp=180))
    return join(out)


def pad_(t, col, z0, every):
    hide(t, col)
    k = np.abs(((t.wz - z0) / every) % 1 - .5) * every
    t.shade(.6, t.soft(.008 - k), '#4a1810').raise_(.014, smoothstep(k, 0, .06))
    light(t, .8, '#4a1420', .7, .10)



oakb = lambda al: lambda t: (oak(t, al), light(t, .8, '#4a1420', .6, .08))[0]
Y0 = .95
# a corner of the ring on wheels
for x in (1, -1):
    put(c, beam4((x * .70, Y0 - 1.25, .52), (x * .70, Y0 + 1.25, .52), (.10, .12)), lambda t: (oak(t, 'y'), gold(t, t.soft(np.abs(t.wy - Y0) - 1.12)), light(t, .8, '#4a1420', .6, .08)))
    for y in (Y0 - .85, Y0 + .85):
        g = lathe([(0, -.13), (.13, -.13), (.16, -.09), (.34, -.075), (.38, -.10), (.48, -.10), (.48, .10), (.38, .10), (.34, .075), (.16, .09), (.13, .13), (0, .13)], 40, 1, 50).rot(0, 90, 0).move(x * .96, y, .48)
        def wh(t, y=y):
            r = np.hypot(t.wy - y, t.wz - .48); a = np.arctan2(t.wy - y, t.wz - .48)
            lacquer(t); ivory(t, t.soft(.15 + .20 * np.clip(np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r))
            iron(t, t.soft(r - .405)); gold(t, np.maximum(t.soft(.13 - r), t.soft(.012 - np.abs(r - .39)))); shine(t, .8)
        w = ('wl' if x > 0 else 'wr') + ('f' if y < Y0 else 'b')
        c.bone(w, (x * .96, y, .48), (x * 1.3, y, .48), 'body')
        c.axes[w] = A(1, 0, 0)
        put(c, g, wh, w)
for y in (-.85, 0, .85):
    put(c, beam4((-.70, Y0 + y, .54), (.70, Y0 + y, .54), (.08, .09), (0, 1, 0)), oakb('x'))
# the post stands in the middle, four struts hold it
put(c, tube([(0, Y0, .45), (0, Y0, 1.2), (0, Y0, 2.4), (0, Y0, 3.30)], [.15, .14, .125, .12], 20, 2, sharp=60), solid(iron), mat='metal')
put(c, tube([(0, Y0, .98), (0, Y0, 1.04), (0, Y0, 1.6), (0, Y0, 2.3), (0, Y0, 2.36)], [.20, .27, .27, .27, .20], 28, 3, cap='flat', sharp=60), lambda t: (pad_(t, LQ, 1.0, .33), ivory(t, np.maximum(t.band(t.wz, 1.12, .05), t.band(t.wz, 2.22, .05))))[0], mat='skin')
for x in (1, -1):
    for y in (1, -1):
        put(c, beam4((x * .66, Y0 + y * .82, .56), (x * .07, Y0 + y * .08, 1.75), (.055, .055)), oakb('z'))
# the beam: long in front, short behind, a block of iron at its end
tl = math.radians(20)
J = lambda s, u=0.: A(0, Y0 - s * math.cos(tl) , 3.30 + s * math.sin(tl)) + A(0, math.sin(tl), math.cos(tl)) * u
c.bone('jib', (0, Y0, 3.30), (0, Y0, 3.8), 'body')
def jib(t):
    oak(t, 'y'); s_ = (Y0 - t.wy) / math.cos(tl)
    for q in (-.95, -.32, .32, 1.15, 1.95):
        iron(t, t.band(s_, q, .11)); gold(t, np.maximum(t.band(s_, q - .065, .018), t.band(s_, q + .065, .018)))
    light(t, .9, '#4a1420', .6, .1)
put(c, beam4(tuple(J(-1.15)), tuple(J(2.25)), (.11, .15)), jib, 'jib')
put(c, lathe([(0, -.20), (.19, -.20), (.24, -.15), (.24, .15), (.19, .20), (0, .20)], 28, 1, 50).rot(0, 90, 0).move(0, Y0, 3.30), solid(gold), 'jib', mat='metal')
put(c, tube([J(1.55, .12), J(.0, .80)], .022, 8, 1), solid(iron), 'jib', mat='metal'); put(c, tube([J(-.95, .12), J(.0, .80)], .022, 8, 1), solid(iron), 'jib', mat='metal')
put(c, tube([J(0, .10), J(0, .86)], [.07, .035], 10, 1), solid(gold), 'jib', mat='metal')
c.bone('weight', J(-1.0), J(-1.0) - A(0, 0, .4), 'jib')
W0 = J(-1.0) - A(0, 0, .52)
def weight(t):
    iron(t)
    x, z = t.wx, t.wz - W0[2]
    fr = np.abs(t.n[:, 2]) < .5
    lacquer(t, t.soft(.09 - np.abs(z)) * fr); gold(t, t.soft(.012 - np.abs(np.abs(z) - .105)) * fr)
    shine(t, .95)
put(c, firm(block((.62, .62, .66), .84, .05, 2)).move(*W0), weight, 'weight', mat='metal')
put(c, rod(tuple(W0 + A(0, 0, .3)), tuple(J(-1.0)), .05), solid(gold), 'weight', mat='metal')
put(c, lathe([(0, -.13), (.16, -.13), (.19, -.08), (.13, 0), (.19, .08), (.16, .13), (0, .13)], 28, 1, 50).rot(0, 90, 0).move(*J(2.12, -.12)), solid(gold), 'jib', mat='metal')
# chain and bell, at the height of the swing
T = J(2.12, -.28)
sw = 0.                                                                     # at rest it hangs straight down; the moves swing it
d = A(.0, -math.sin(sw), -math.cos(sw))
Lc, S = 1.05, 1.22
c.bone('swing', T, T + d * .5, 'jib')
put(c, chain(T, T + d * Lc, .085, .027), solid(iron, .95), 'swing', 'metal')
B0 = T + d * (Lc - .05)
c.bone('bell', B0, B0 + d * .5, 'swing')
c.bone('clapper', B0 + d * .42, B0 + d * 1.0, 'bell')
c.axes['bell'] = A(0, 0, 1)
face = tuple(np.cross(d, A(1, 0, 0)))
prof = [(0, -.02), (.10, .0), (.12, .10), (.20, .15), (.40, .24), (.52, .42), (.57, .66), (.63, .88), (.74, 1.02), (.78, 1.08), (.74, 1.13), (.62, 1.10), (.50, .92), (.44, .60), (.30, .36), (0, .30)]

def bell(t):
    z = t.z / S
    bronze(t)
    r, a = np.hypot(t.x, t.y) / S, np.arctan2(t.x, t.y)
    inn = t.soft(((t.n[:, 0] * 0) + np.interp(z, [.24, .42, .66, .88, 1.02], [.34, .46, .51, .57, .66]) - r) * S) * (z > .25)
    for q, w in ((.30, .03), (.36, .015), (.98, .03)):
        gold(t, t.band(z, q, w) * (1 - inn))
    lacquer(t, t.band(z, .60, .22) * (1 - inn))
    u = ((a / (2 * np.pi) * 10) % 1 - .5) * 2 * np.pi / 10 * r
    gold(t, t.soft((.085 - np.abs(u) * .9 - np.abs(z - .60)) * S) * (1 - inn))
    gold(t, np.maximum(t.band(z, .48, .018), t.band(z, .72, .018)) * (1 - inn))
    t.paint(t.ramp(z, [(.3, '#160a08'), (.8, '#3a180c'), (1.1, '#7a3a18')]), inn)
    light(t, .95, '#4a1a10', .7, .1)
put_ = lambda g, fn, mat='metal', bone='bell': c.add(fresh(g).aim(tuple(B0), tuple(d), face).use(mat).surface('smooth').brush(fn), bone)
put_(lathe(prof, 56, 3, 60).scale(S), bell)
SP = []
for n, r, z, L_, w, up in ((10, .72, 1.00, .46, .105, .25), (8, .55, .62, .34, .085, -.05), (6, .36, .24, .26, .07, -.5)):
    for i in range(n):
        q = 2 * math.pi * (i + (.5 if n == 8 else 0)) / n
        o = A(math.cos(q), math.sin(q), 0)
        dr = unit(o + A(0, 0, up))
        p = (o * r + A(0, 0, z)) * S
        SP.append(tube([p - dr * .08, p + dr * .03, p + dr * L_ * S * .45, p + dr * L_ * S], [w * S * 1.1, w * S, w * S * .52, .003], 10, 2, sharp=180))
put_(join(SP), lambda t: light(iron(t), 1., '#2a1010', .6, .25))
put_(lathe([(0, .35), (.045, .35), (.05, .85), (.10, .95), (.17, 1.08), (.17, 1.18), (.10, 1.27), (.045, 1.33), (.04, 1.42), (0, 1.43)], 24, 3, 180).scale(S), lambda t: (iron(t), t.paint(t.ramp(t.z / S, [(1.05, '#ffb050'), (1.3, '#fff0c0')]), t.soft(t.z / S - 1.10)), None)[2], 'metal', 'clapper')

# ---------------------------------------------------------------- the light of the moves
HIT = A(0, -3.7, 2.1)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.25, .26, marks=0)
c.fx_ring('fx_hit2', HIT, (0, -1, 0), .85, .20, marks=0)
c.fx_sparks('fx_spark', HIT, 1.5, 12, .15)
BC = A(0, T[1], 2.0)
for i in range(3):                                                            # one stroke of the bell runs out over the field
    c.fx_ring(f'fx_toll{i}', BC, (0, 0, 1), 1.0, .15, up=(0, -1, 0), marks=0)
c.fx_ring('fx_wall', (0, -2.75, 1.7), (0, -1, 0), 1.5, .22, marks=0)
c.fx_ring('fx_floor', (0, .3, .05), (0, 0, 1), 2.1, .22, up=(0, -1, 0), marks=0)
c.ready()


# ================================================================ movement: the bell is a pendulum; whatever the cart does, it answers later
def cart(k, tip=None):
    """{frame: metres back}: the cart rolls, its four wheels turn exactly as far. tip: {frame: degrees}, the cart rears on its front wheels."""
    e, r = eased(k), eased(tip or {0: 0, max(k): 0})
    fr = sorted(set(range(0, int(max(k)) + 1, 2)) | set(k))
    return merge({f: {'body': dict(loc=(0, e(f), .7 * math.sin(math.radians(max(r(f), 0)))), rot=(r(f), 0, 0))} for f in fr}, *[c.run(w, {f: -math.degrees(y / .48) for f, y in k.items()}, 2) for w in ('wlf', 'wlb', 'wrf', 'wrb')])


swing = lambda k: {f: {'swing': (-v, 0, 0)} for f, v in k.items()}              # degrees forward
bell_ = lambda k: {f: {'bell': (-v, 0, 0)} for f, v in k.items()}
clap = lambda k: {f: {'clapper': (-v, 0, 0)} for f, v in k.items()}
jib_ = lambda k: {f: {'jib': (x, 0, z), 'weight': (-x, 0, 0)} for f, (x, z) in k.items()}
tolls = lambda f0, y=0., big=2.4: merge(*[c.show(f'fx_toll{i}', (f0 + 5 * i, .5, A(0, y, 0)), (f0 + 5 * i + 13, big, A(0, y, 0)), (f0 + 5 * i + 17, (big * 1.1, big * 1.1, .01), A(0, y, 0))) for i in range(3)])

L = 96
c.play('idle', L, {0: {'body': (0, 0, 0)}, L: {'body': (0, 0, 0)}}, swing({f: 8 + 14 * math.sin(2 * math.pi * f / L - .608) for f in range(0, L + 1, 6)}), bell_({f: 5 * (math.sin(2 * math.pi * f / L - 1.3) + math.sin(1.3)) for f in range(0, L + 1, 8)}),
       clap({f: 11 * (math.sin(2 * math.pi * f / L + 2.0) - math.sin(2.0)) for f in range(0, L + 1, 8)}), {f: {'weight': (3 * math.sin(2 * math.pi * f / L + 1), 0, 0)} for f in range(0, L + 1, 8)}, loop=True)

# back for the run-up, forward at full roll, brakes: the bell flies on by itself and strikes, and the stroke rolls out in three rings
H, L = 34, 112
c.play('attack', L, cart({0: 0, 14: .75, 18: .80, 27: -.42, 30: -.50, 44: -.50, 60: -.35, 90: 0, L: 0}, {0: 0, 26: 0, 32: 7, 38: 4, 44: 0, L: 0}),
       jib_({0: (0, 0), 14: (-7, 0), 20: (-8, 0), 30: (5, 0), H: (13, 0), 44: (-3, 0), 56: (2, 0), 72: (0, 0), L: (0, 0)}),
       swing({0: 0, 8: 11, 16: -4, 22: -10, 27: 14, 31: 48, H: 64, 37: 59, 45: 12, 51: -9, 60: 27, 70: -6, 80: 14, 90: -5, 100: 4, L: 0}), bell_({0: 0, 16: 5, 24: -12, 30: -9, H: 14, 39: -10, 48: 8, 60: -7, 74: 4, 90: -2, L: 0}),
       clap({0: 0, 16: 10, 26: -16, H: 20, 38: -20, 46: 18, 56: -15, 66: 12, 78: -8, 92: 5, L: 0}), tolls(H, -2.2),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 14, 1.65), (H + 19, .01)), c.show('fx_hit2', (H + 3, .2), (H + 11, 1.4), (H + 18, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.3), (H + 17, .5)), hit=H)

# the beam sinks and the bell spins on its chain before the crane: a wheel of spikes
L = 70
c.play('defend', L, cart({0: 0, 10: .35, 48: .35, 62: 0, L: 0}), jib_({0: (0, 0), 9: (15, 0), 13: (13, 0), 48: (13, 0), 60: (-2, 0), L: (0, 0)}), swing({0: 0, 9: 24, 14: 17, 30: 19, 48: 17, 60: -4, L: 0}),
       c.run('bell', {0: 0, 12: 220, 46: 1300, 62: 1440, L: 1440}, 2), clap({0: 0, L: 0}), c.show('fx_wall', (10, .2), (16, 1.1), (19, 1.), (48, 1.), (54, .1)), guard=(13, 48))

# it comes rolling out of the dark, brakes, and the bell rings for the first round
L = 104
c.play('summon', L, cart({0: 7.0, 26: .30, 32: -.10, 44: 0, L: 0}, {0: 0, 27: 0, 33: 6, 41: 0, L: 0}), jib_({0: (-4, 0), 26: (-5, 0), 34: (6, 0), 44: (-2, 0), 56: (0, 0), L: (0, 0)}),
       swing({0: -7, 24: -10, 36: 50, 47: -8, 57: 30, 68: -8, 78: 15, 88: -5, 97: 3, L: 0}), bell_({0: -3, 26: -6, 36: 10, 47: -9, 57: 7, 68: -5, 80: 3, L: 0}), clap({0: 0, 28: -14, 38: 20, 48: -18, 58: 15, 69: -11, 82: 6, L: 0}),
       c.show('fx_floor', (31, .3), (43, 1.25), (52, 1.6), (57, .02)), tolls(38, 0, 2.0))
if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=30, yaw=58, pitch=5, zoom=1.17, shift=(-0.010, -0.008)))
