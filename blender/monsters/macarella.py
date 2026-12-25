"""Macarella: a duchess of four macarons. Skirt, bodice and head are whole macarons, her eyes look out of the filling; two fans of lime."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

FRUIT, WET, LITE = '#8cc92e', '#3f6a12', '#d2f07a'
m = Monster('macarella', 'Macarella, Duchess of Layers', deck='Candy', role='medium', attribute='LIGHT', type='Spellcaster', level=5,
            atk=2000, defense=2200, accent='#c8fff2', range='ranged',
            lore='At her court nobody has ever seen a blade drawn. They have only heard the fan close, and counted the empty chairs.')
SH, EL, WR, H = (.46, 1.70), (.80, 1.56), (1.12, 1.48), .115
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, .30), (0, 0, .66), 'root')
m.bone('skirt', (0, 0, .62), (0, 0, 1.0), 'hips')
m.bone('waist', (0, 0, 1.02), (0, 0, 1.36), 'skirt')
m.bone('body', (0, 0, 1.40), (0, 0, 1.72), 'waist')
m.bone('head', (0, 0, 1.86), (0, 0, 2.20), 'body')
m.bone('curl', (0, .02, 2.32), (0, .10, 2.62), 'head')
m.chain('arm', [(SH[0], 0, SH[1]), (EL[0], .03, EL[1]), (WR[0], 0, WR[1])], 'body', '.L')
d = np.subtract(WR, EL) / np.linalg.norm(np.subtract(WR, EL))
m.bone('hand.L', (WR[0], 0, WR[1]), (WR[0] + d[0] * .2, 0, WR[1] + d[1] * .2), 'arm2.L')
g = grip(WR, EL, H)
m.bone('fan.L', g, g + (0, 0, .3), 'hand.L')
m.mirror_bones()
for s_, x in (('A', .55), ('B', -.55)):
    m.bone('fx_disc' + s_, (x, -1.2, 1.7), (x, -1.2, 2.0), 'root')
m.bone('fx_burst', (0, -6.2, 1.4), (0, -6.2, 1.8), 'root')
m.bone('fx_ring', (0, -6.2, 1.4), (0, -6.2, 1.8), 'root')
m.bone('fx_ward', (0, -1.35, 1.45), (0, -1.35, 1.9), 'root')

# ---- the macarons
low = macaron(.86, .66, .16, .15, 80, 1)


def court(t):
    """Only the lower skirt carries a pattern: swags of piped cream with a pearl where they meet."""
    a = np.arctan2(t.y, t.x)
    u, r = a * .70, np.hypot(t.x, t.y)
    span = 2 * np.pi * .70 / 8
    w = (u / span) % 1 - .5
    on = t.soft(t.n[:, 2], .05)
    at_ = .715 + .075 * (1 - 4 * w * w)
    k = t.band(r, at_, .034, .005) * on
    t.shade(.4, t.band(r, at_ + .02, .06, .02) * on, WINE).paint(CREAM, k).raise_(.012, k)
    c = np.round(u / span - .5) + .5
    q = np.hypot((u - c * span) * r / .70, r - .700)
    p = t.soft(.036 - q, .004) * on
    t.shade(.4, t.soft(.048 - q, .01) * on, WINE).paint(FRUIT, p).raise_(.012, p)
    t.light(.6, t.soft(.012 - np.hypot(u - c * span + .01, r - .690), .004) * on, '#ffffff')


m.add(whip(low, shell_and_foot(low.size, '#c03f7c', '#f58fba', '#ffbcd8', jam=FRUIT, more=court)).move(0, 0, .36), 'hips')
mid = macaron(.60, .50, .17, .16, 68, 3)
m.add(whip(mid, shell_and_foot(mid.size, '#5fa58c', '#a5dcc4', '#d4f5e6', jam=FRUIT)).rot(3, 3).move(0, 0, .90), 'skirt')
wa, wc = swirl(.33, .36, 2.0, .125, n=7, res=3)
cr = cream(1.0, 1.9, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')
for q in (wa, wc):
    m.add(whip(q, cr).move(0, 0, 1.10), 'waist')


def bust(t):
    z = t.wz
    seal(t, (0, 1.645), .15, 'front', FRUIT)
    seal(t, (0, 1.645), .17, 'back', FRUIT)


chest = lathe([(0, 1.36), (.18, 1.38), (.33, 1.46), (.43, 1.58), (.455, 1.69), (.40, 1.80), (.24, 1.86), (.13, 1.90), (0, 1.92)], 48, 3).scale(1, .80, 1)


def shell_(t):
    up = t.n[:, 2]
    t.paint(t.ramp(up, [(-1, DEEP), (-.1, PINK), (.9, '#ffc4de')]))
    f = t.band(t.wz, 1.72, .10, .01)
    c, rim, k = t.cells(.055, 4, jitter=.95, stretch=(1, 1, .55))
    t.paint('#ffd9e8', f).shade(.45, f * smoothstep(rim, .28, 0), '#c23a78').raise_(-.008, f * smoothstep(rim, .28, 0)).raise_(.012, f)
    t.shade(.4, t.band(t.wz, 1.662, .02, .008), WINE)
    t.shade(.45, t.hollow, WINE)
    bust(t)


m.add(whip(chest, shell_), 'body')

# ---- head: the filling is the slit of her visor
hm = macaron(.385, .54, .30, .15, 60, 5)


def veil(t):
    fr = smoothstep(-t.n[:, 1], .1, .4) * t.soft(hm.size[2] * .98 - np.abs(t.z), .005) * t.soft(np.hypot(t.x, t.y) - .385 * .8, .01)
    t.paint(CHOC, fr).light(.12, fr * smoothstep(t.z, .02, .09), PINK)


m.add(whip(hm, shell_and_foot(hm.size, more=veil)).rot(-4).move(0, -.02, 2.10), 'head')
eyes(m, 'head', (.145, -.355, 2.125), (.40, -1, .06), .098, -14, socket=1.0, wide=.5)
m.add(whip(kiss(.285, .62, 7, 190, (0, .20)), cream(2.3, 2.8, 7, '#ff9cc2', '#fffaf4', .6, '#f0659c')).move(0, .02, 2.355), bones=['head', 'curl'], power=6)

# ---- arms and the fans of lime
a = rope([(SH[0] - .16, 0, SH[1]), (SH[0], 0, SH[1]), (EL[0], .03, EL[1]), (WR[0], 0, WR[1])], [.06, .10, .072, .060], 6, .18, 80)
m.add(whip(a, cream(1.2, 1.9, 6, '#ff9cc2', '#fffaf4', .5, '#f0659c')), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)
m.add(whip(border(.075, .062, 9), bordered(9)).aim((WR[0] - d[0] * .05, 0, WR[1] - d[1] * .05), (d[0], 0, d[1]), (0, 0, 1)), 'arm2.L', mirror=True)
m.add(whip(fist(H), marzipan()).aim((WR[0], 0, WR[1]), (d[0], 0, d[1]), (0, 0, 1)), 'hand.L', mirror=True)


def lime(t):
    x, z = t.x, t.z
    citrus(t, x, z, .50, 14)
    t.paint(WET, t.soft(np.hypot(x, z) - .488, .004))


n_ = 40
a_ = np.linspace(math.radians(4), math.radians(176), n_)
o = np.vstack([np.stack([.50 * np.cos(a_), .50 * np.sin(a_)], 1), [(-.42, -.03), (-.2, -.035), (0, -.04), (.2, -.035), (.42, -.03)]])
fan = extrude(o, .05, .016).move(0, 0, 0)
fan.p0 = fan.v.copy()
m.add(icing(fan, lime).use('gem').tile('lacquer', plain=True).move(*(g + (0, 0, .10))), 'fan.L', mirror=True)

# ---- effects: two macarons fly
for s_, x in (('A', .55), ('B', -.55)):
    q = macaron(.24, .20, .2, .17, 24, 2)
    z, r = np.abs(q.v[:, 2]), np.hypot(q.v[:, 0], q.v[:, 1])
    q.paint(PINK, 1.).tint('#ffd3e6', smoothstep(q.v[:, 2], 0, .1)).tint(CREAM, (z < .03) * (r > .2))
    m.add(q.rot(16).move(x, -1.2, 1.7).use('fx'), 'fx_disc' + s_)
    m.add(arc(.27, .40, 20, 200, 20).rot(90).rot(16).move(x, -1.2, 1.7).paint(LITE).use('fx'), 'fx_disc' + s_)
burst(m, 'fx_burst', (0, -6.2, 1.4), 18, 1.1, .085, (FRUIT, CREAM, PINK))
m.add(ring(.85, .045, 56, 8).rot(90).move(0, -6.2, 1.4).paint(LITE, alpha=.75).use('fx'), 'fx_ring')
doily(m, 'fx_ward', (0, -1.35, 1.45), 1.4, '#ffd3e6', n=18)

# ---- moves
UP = lambda s, a=0., f=-1.: ((s * math.sin(math.radians(a)), -.12, math.cos(math.radians(a))), (s * -.12, f, 0))
B = dict(out=(.7, .25, -.6), hold=.35)
m.stance(P(m, {'hips': (0, 0, -10), 'waist': (3, 0, -4), 'body': (-6, 0, 2), 'head': (5, 0, 12)}, L=(.72, -.58, 1.34), R=(-.86, -.20, 1.98), fan_L=UP(1, 62), fan_R=UP(-1, 26), **B))
sway = [dict(bones=['skirt', 'waist', 'body'], axis='y', amp=2, cycles=1, lag=.12)]
m.clip('idle', 84, {42: P(m, {'waist': (2, 0, 0), 'hips': dict(loc=(0, 0, .03))}, L=(.70, -.62, 1.42), R=(-.88, -.20, 1.92), fan_L=UP(1, 50), fan_R=UP(-1, 34), **B)}, wave=sway, loop=True)
W = lambda z, p, lt, rt, fl, fr: P(m, {'hips': dict(rot=(p, 0, z), loc=(0, -.02 * p, .02)), 'waist': (p * .5, 0, 8), 'body': (p * .5, 0, 6)}, L=lt, R=rt, fan_L=fl, fan_R=fr, **B)


def spun(z, reach, h, p=0.):
    """A pirouette: hips turned by z, both arms held out from the turned body."""
    c, s = math.cos(math.radians(z)), math.sin(math.radians(z))
    at_ = lambda x, y: (x * c - y * s, x * s + y * c)
    l, r = at_(reach, -.25), at_(-reach, -.25)
    up = lambda q: ((q[0] * .8, q[1] * .8, .45), (-s, -c, 0))
    pose = {'hips': dict(rot=(0, 0, z), loc=(0, 0, .06)), 'body': (p, 0, 0)}
    return P(m, pose, L=(*l, h), R=(*r, h), fan_L=up(l), fan_R=up(r), out=(c * .1, .2, -1), hold=.3)


m.clip('attack', 70, fly(fly({
    10: spun(-70, .80, 1.55), 15: spun(20, 1.02, 1.62), 20: spun(130, 1.05, 1.66), 25: spun(240, 1.05, 1.66), 30: spun(345, .95, 1.64),
    34: P(m, {'hips': dict(rot=(7, 0, 366), loc=(0, -.06, .02)), 'body': (6, 0, 0), 'head': (-8, 0, 0)}, L=(.42, -1.02, 1.62), R=(-.42, -1.02, 1.66), fan_L=((.5, -.9, .3), (0, -.3, -1)), fan_R=((-.5, -.9, .3), (0, -.3, -1)), **B),
    46: P(m, {'hips': dict(rot=(5, 0, 364), loc=(0, -.05, .02)), 'body': (5, 0, 0), 'head': (-6, 0, 0)}, L=(.50, -.95, 1.55), R=(-.50, -.95, 1.62), fan_L=((.6, -.9, .4), (0, -.3, -1)), fan_R=((-.6, -.9, .4), (0, -.3, -1)), **B),
    70: {'hips': dict(rot=(0, 0, 360))}},
    'fx_discA', (27, 30, 41, 43), (.2, .2, 0), (-.40, -4.7, -.25), .35), 'fx_discB', (30, 33, 43, 45), (-.2, .2, 0), (.40, -4.7, -.35), .30),
    fx=[dict(bone='fx_discA', start=27, peak=30, hold=41, end=43), dict(bone='fx_discB', start=30, peak=33, hold=43, end=45),
        dict(bone='fx_burst', start=41, peak=51, hold=52, end=60), dict(bone='fx_ring', start=41, peak=49, hold=50, end=56)], wave=[dict(bones=['curl'], axis='x', amp=5, cycles=3)], hit=42)
shut = lambda y: P(m, {'hips': dict(loc=(0, y, -.04), rot=(4, 0, 6)), 'waist': (5, 0, 0), 'body': (6, 0, 0), 'head': (6, 0, 0)}, L=(.20, -.72 + y, 1.66), R=(-.20, -.80 + y, 1.62),
                   fan_L=((.5, -.1, 1), (0, -1, 0)), fan_R=((-.5, -.1, 1), (0, -1, 0)), **B)
m.clip('defend', 56, {9: shut(0), 21: shut(.12), 40: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=40, end=48)], wave=sway, guard=(8, 42))
curt = P(m, {'hips': dict(loc=(0, 0, -.03), rot=(10, 0, 0)), 'waist': (18, 0, 0), 'body': (20, 0, 0), 'head': (16, 0, 0)}, L=(.92, .10, 1.10), R=(-.40, -.75, 1.20), fan_L=((.9, .2, .3), (0, -1, 0)), fan_R=((.4, -.3, 1), (0, -1, 0)), **B)
rise = lambda k: P(m, {'hips': dict(loc=(0, 0, .04), rot=(-3, 0, 4)), 'body': (-8, 0, 0), 'head': (-6, 0, -4)}, L=(.95, -.25, 1.98 - k), R=(-.95, -.25, 1.98 - k), fan_L=UP(1, 30), fan_R=UP(-1, 30), **B)
m.clip('summon', 62, {0: curt, 15: curt, 32: rise(0), 45: rise(.04)}, wave=sway)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=26, pitch=7, zoom=1.12))
