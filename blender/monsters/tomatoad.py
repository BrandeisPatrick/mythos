"""Tomatoad: a ribbed beefsteak tomato with the legs, the mouth and the leap of a tomato frog. The green star of its stalk sits on its back."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('tomatoad', 'Tomatoad, Leaper of the Vine', deck='Kitchen', role='normal', attribute='WATER', type='Beast', level=2,
            atk=1000, defense=1100, accent='#ff6a4d', range='melee', reach=2.8,
            lore='Ripe since the first of July and in a temper ever since. It jumps before it thinks, and it has not had to think yet.')
Zc = .62
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, .05, .40), (0, .05, .62), 'root')
m.bone('body', (0, .05, .62), (0, .05, 1.0), 'hips')
m.bone('jaw', (0, -.10, .52), (0, -.55, .46), 'body')
EY = np.array((.275, -.40, 1.02))
m.bone('lids', (0, EY[1], EY[2]), (0, EY[1], EY[2] + .1), 'body')
m.bone('leaf', (0, .16, 1.04), (0, .16, 1.3), 'body')
HIP, KN, AN = (.42, .30, .42), (.80, -.02, .46), (.72, .36, .13)                 # hind leg folded: knee forward and up
m.chain('leg', [HIP, KN, AN], 'hips', '.L')
m.bone('foot.L', AN, (AN[0] + .05, AN[1] - .3, .04), 'leg2.L')
SH, EL, WR = (.40, -.34, .46), (.60, -.44, .30), (.50, -.60, .12)
m.chain('arm', [SH, EL, WR], 'hips', '.L')
m.bone('hand.L', WR, (WR[0], WR[1] - .2, .04), 'arm2.L')
m.mirror_bones()
m.bone('fx_burst', (0, -2.4, .35), (0, -2.4, .7), 'root')
m.bone('fx_ring', (0, -2.4, .02), (0, -2.4, .3), 'root')
m.bone('fx_ward', (0, -1.15, .8), (0, -1.15, 1.1), 'root')

N = 7                                                                            # ribs
pr = spline([(0, -.36), (.26, -.40), (.50, -.33), (.655, -.13), (.67, .08), (.56, .29), (.36, .405), (.17, .40), (.05, .345), (0, .335)], 4)
b = lathe(pr, 70, sharp=180)
a = np.arctan2(b.v[:, 1], b.v[:, 0])
r = np.hypot(b.v[:, 0], b.v[:, 1])
rib = np.abs(np.cos((a + np.pi / 2) * N / 2)) ** .55
b.v[:, :2] *= (1 - .15 * (1 - rib) * smoothstep(r, .05, .45))[:, None]
b.v[:, 1] *= .95
b.p0 = b.v.copy()
JZ = lambda x: -.045 - .16 * np.clip(np.abs(x) / .55, 0, 1) ** 2 + .05 * np.cos(np.abs(x) * 9) * np.exp(-(x / .30) ** 2)   # the line of the mouth


def tomato(t):
    a = np.arctan2(t.y / .95, t.x)
    v = 1 - np.abs(np.cos((a + np.pi / 2) * N / 2)) ** .55
    q = np.hypot(t.x, t.y)
    t.paint(t.ramp(t.z, [(-.40, '#a8131a'), (-.15, '#d9231a'), (.15, '#ee3420'), (.40, '#ff5a34')]))
    t.shade(.42, smoothstep(v, .45, 1) * smoothstep(q, .08, .3), RED_D)                        # the deep valleys between the ribs
    s = t.stripes(a, .16, .5, .05, .2, 3, .05) * smoothstep(t.z, .02, .40)
    t.paint('#ff7d45', s * .30)                                                               # fine streaks that run from the stalk
    t.paint('#ffb45c', smoothstep(.30 - q, 0, .16) * (t.z > 0) * .8)                             # pale shoulders round the stalk
    p, _ = t.spots(.11, .009, 4, vary=.5, jitter=.95)
    t.light(.45, p * smoothstep(t.n[:, 2], .0, .5), '#ffd49a')
    f = smoothstep(-t.y, .18, .30)
    d = t.z - JZ(t.x)
    chin = t.soft(-d - .01, .008) * f * smoothstep(.60 - np.abs(t.x), 0, .12)
    t.paint(t.ramp(t.z, [(-.40, '#f0b98c'), (-.1, CREAM)]), chin * .95)
    for i in range(3):                                                                       # folds of the throat
        t.shade(.25, t.band(d, -.10 - .075 * i, .018, .010) * chin, '#c8503a').raise_(-.006, t.band(d, -.10 - .075 * i, .03, .015) * chin)
    l = t.band(d, 0, .034 * 1, .005) * f * t.soft(.56 - np.abs(t.x), .03)
    t.paint('#5a0c14', l).raise_(-.014, l)
    t.light(.35, t.band(d, .040, .030, .014) * f * t.soft(.54 - np.abs(t.x), .05), '#ffb08a')
    for s_ in (-1, 1):
        n = t.soft(.020 - np.hypot(t.x - s_ * .055, (t.z - .10) * 1.5), .004) * f
        t.paint('#5a0c14', n).raise_(-.008, n)
    t.shade(.35, t.hollow, RED_D)


T = lambda g: g.rot(8, 0, 0).move(0, .05, Zc)
m.add(T(wet(b, tomato)), 'body')
# bumps under the eyes, of the same skin
bump = lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#b81a1a'), (0, '#e22c1e'), (1, '#ff5a34')])), t.shade(.3, t.hollow, RED_D))
m.add(wet(ball((.175, .19, .16), 20, 12).move(EY[0] - .005, EY[1] + .065, EY[2] - .055), bump), 'body', mirror=True)
eye(m, 'body', 'lids', EY, .150, (.30, -1, .0), 16, lambda t: (t.paint(t.ramp(t.n[:, 2], [(-1, '#b81a1a'), (0, '#e22c1e'), (1, '#ff6a40')])), t.shade(.3, t.hollow, RED_D)), open_=36)


# the star of the stalk: five leaves in one piece that follow the tomato, and the stalk
def star_():
    n, k, up, dn, own = 70, 6, [], [], []
    A = np.linspace(0, 2 * np.pi, n, endpoint=False)
    L = .17 + .40 * np.abs(np.cos(A * 2.5)) ** 2.6 * (1 + .12 * np.sin(A * 2 + 1))
    prz = pr[::-1]
    top = prz[prz[:, 1] > .0]
    for u in np.linspace(0, 1, k):
        q = L * u
        z = np.interp(q, top[:, 0], np.maximum.accumulate(top[::-1, 1])[::-1] * 0 + top[:, 1])
        lift = .022 + .05 * np.clip(q - .34, 0, 1) ** 1.2 * 3 * (.6 + .4 * np.sin(A * 5 / 2 + .5) ** 2)
        c = np.stack([q * np.cos(A), q * np.sin(A) * .95, z + lift], 1)
        w = np.stack([A, np.full(n, u), q], 1)
        up.append(c), own.append(w)
        dn.append(c - (0, 0, .034 * (1 - .7 * u ** 3)))
    v = np.vstack(up + dn[::-1])
    f = []
    R = len(up) * 2
    for i in range(R - 1):
        f += [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for j in range(n)]
    g = Geo(v, f, sharp=180)
    g.p0 = np.vstack(own + own[::-1])
    return g


def green(t):
    t.paint(t.ramp(t.y, [(0, '#2f7d2a'), (.5, '#4fae34'), (1, '#8ed04a')]))
    k = np.abs(((t.x * 5 / 6.2832) + .5) % 1 - .5) * 2
    t.light(.5, t.soft(.10 - k, .03) * smoothstep(t.y, .1, .4), '#d9f08a').raise_(.006, t.soft(.10 - k, .06))
    t.shade(.3, t.stripes(k + t.y * .5, .24, .4, soft=.03) * smoothstep(t.y, .2, .5), '#1f5a34')
    t.shade(.35, t.hollow, '#1f5a34')


stalk = tube([(0, 0, .33), (0, 0, .44), (.02, .02, .54), (.07, .05, .62)], [.075, .05, .046, .058], 12, 4, cap='flat', sharp=180)
m.add(T(satin(star_(), green)), 'leaf')
m.add(T(satin(stalk, lambda t: t.paint(t.ramp(t.z, [(0, '#3d8a2c'), (.24, '#86c044'), (.27, '#d6e59a')])))), 'leaf')

leg_ = skin_(0, .9, belly=lambda t: smoothstep(-t.n[:, 2], .35, .8) * .8)


def leg_p(t):
    leg_(t)
    s = t.stripes(t.z, .17, .42, .02, .2, 4, .008, taper=smoothstep(t.n[:, 2], .0, .6))
    t.shade(.38, s, WINE)


m.add(satin(tube([(.30, .26, .44), HIP, (.64, .16, .50), KN, (.86, .12, .32), (.80, .30, .17), AN], [.17, .20, .19, .125, .10, .085, .075], 16, 4, sharp=180), leg_p), bones=['leg1.L', 'leg2.L'], power=6, mirror=True)
m.add(satin(tube([(.30, -.28, .48), SH, EL, WR], [.13, .135, .10, .075], 14, 4, sharp=180), leg_), bones=['arm1.L', 'arm2.L'], power=6, mirror=True)


def toes(at, n, ln, spread, turn, s=.055):
    """A frog's foot: long toes that end in round pads, one piece."""
    p = [ball((.085, .10, .06), 12, 8).move(at[0], at[1], .065)]
    for i in range(n):
        q = math.radians((i - (n - 1) / 2) * spread + turn)
        d = np.array((math.sin(q), -math.cos(q), 0))
        l = ln * (1 - .12 * abs(i - (n - 1) / 2))
        o = np.array((at[0], at[1], 0))
        p += [tube([o + (0, 0, .07), o + d * l * .55 + (0, 0, .055), o + d * l + (0, 0, .042)], [.055, .036, .034], 10, 3), ball((s, s, s * .72), 12, 8).move(*(o + d * l + (0, 0, .042)))]
    g = fuse(p, .024, 4, 640)
    g.v[:, 2] = np.maximum(g.v[:, 2], 0)

    def fn(t):
        leg_(t)
        for i in range(n):
            q = math.radians((i - (n - 1) / 2) * spread + turn)
            l = ln * (1 - .12 * abs(i - (n - 1) / 2))
            c = t.soft(s * 1.15 - np.hypot(np.abs(t.wx) - at[0] - math.sin(q) * l, t.wy - at[1] + math.cos(q) * l), .008)
            t.paint(CREAM, c * smoothstep(t.n[:, 2], -.4, .1))
    return satin(g, fn)


m.add(toes(AN, 4, .40, 27, 14), 'foot.L', mirror=True)
m.add(toes(WR, 3, .22, 38, 12, .05), 'hand.L', mirror=True)
# the cloth: a collar under the chin, tied at the back
col = tube([(math.sin(q) * .60, -math.cos(q) * .56 + .06, .345 + .055 * math.cos(q)) for q in np.linspace(0, 2 * np.pi, 25)], [(.030, .085)] * 25, 10, 2, cap='none', sharp=180)
m.add(matt(col, lambda t: (gingham(t, t.z, t.wz + .03, .075), t.shade(.4, t.hollow, WINE))), 'hips')
m.add(knot(.12).rot(0, 0, 150).move(.34, .56, .36), 'hips')

crumbs(m, 'fx_burst', (0, -2.4, .35), 12, .95, .075, (RED, '#ff7d45', '#ffe6a0'), .8)
shock(m, 'fx_ring', (0, -2.4, .02), .85, .06, '#ff6a4d')
napkin(m, 'fx_ward', (0, -1.15, .8), .85)

# ---- moves: it leaps
m.stance({'hips': dict(loc=(0, 0, 0), rot=(-6, 0, -8))})
IK = {'foot.L': ('leg1.L', 'leg2.L', 'foot.L'), 'foot.R': ('leg1.R', 'leg2.R', 'foot.R'), 'hand.L': ('arm1.L', 'arm2.L', 'hand.L'), 'hand.R': ('arm1.R', 'arm2.R', 'hand.R')}
for k, v in IK.items():
    m.ik(k, v)
SQ = lambda x, z: {'body': dict(scale=(x, z, x))}
m.clip('idle', 60, {0: {}, 14: {'hips': dict(loc=(0, 0, .015)), **SQ(1.025, 1.0)}, 28: {'hips': dict(loc=(0, 0, -.015)), **SQ(.99, 1.0), 'lids': shut(0)}, 31: {'lids': shut(1)}, 34: {'lids': shut(0)}, 44: {**SQ(1.025, 1.0), 'leaf': (4, 0, 0)}, 60: {}}, loop=True)


def leap(d, h, f0, f1, f2, back):
    """All four feet leave the ground at f0, are highest at f1 and land at f2; they return in a second hop."""
    b0, b1 = back
    mid = (b0 + b1) // 2
    out = {}
    for k in IK:
        q = .10 if k.startswith('foot') else 0
        out[k] = {f0: (0, 0, 0), f1: (0, -d * .5 + q * 2.5, h + q), f2: (0, -d, 0), b0: (0, -d, 0), mid: (0, -d * .5, h * .42), b1: (0, 0, 0)}
    return out


L_ = 1.55
m.clip('attack', 60, {
    9: {'hips': dict(loc=(0, .10, -.12), rot=(-10, 0, 0)), **SQ(1.09, .86), 'lids': (16, 0, 0)}, 12: {'hips': dict(loc=(0, .10, -.13), rot=(-12, 0, 0)), **SQ(1.10, .84)},
    18: {'hips': dict(loc=(0, -.85, .92), rot=(16, 0, 0)), **SQ(.94, 1.12), 'leaf': (-18, 0, 0)}, 23: {'hips': dict(loc=(0, -L_, -.14), rot=(10, 0, 0)), **SQ(1.17, .72), 'leaf': (14, 0, 0)},
    27: {'hips': dict(loc=(0, -L_, .05), rot=(2, 0, 0)), **SQ(.96, 1.06)}, 31: {'hips': dict(loc=(0, -L_, -.02)), **SQ(1.01, 1.0), 'lids': (0, 0, 0)}, 36: {'hips': dict(loc=(0, -L_, -.09)), **SQ(1.06, .90)},
    43: {'hips': dict(loc=(0, -L_ / 2, .38), rot=(-6, 0, 0)), **SQ(.97, 1.05)}, 50: {'hips': dict(loc=(0, 0, -.08)), **SQ(1.07, .90)}, 55: {'hips': dict(loc=(0, 0, .02)), **SQ(.99, 1.0)}},
       fx=[dict(bone='fx_burst', start=22, peak=32, hold=34, end=42), dict(bone='fx_ring', start=22, peak=31, hold=32, end=40, scale=1.3)], hit=23, ik=leap(L_, .85, 13, 18, 23, (37, 49)))
puff = lambda y: {'hips': dict(loc=(0, y, -.03), rot=(-4, 0, 6)), **SQ(1.20, 1.10), 'lids': (30, 0, 0), 'leaf': (10, 0, 0)}
m.clip('defend', 52, {8: puff(0), 20: puff(.08), 37: puff(.02)}, fx=[dict(bone='fx_ward', start=5, peak=11, hold=37, end=45)], guard=(8, 39))
m.clip('summon', 54, {0: {'hips': dict(loc=(0, 0, 3.4), rot=(0, 0, -160)), **SQ(.95, 1.08), 'lids': shut(1)}, 10: {'hips': dict(loc=(0, 0, .0), rot=(0, 0, -20)), **SQ(1.0, 1.0)}, 12: {'hips': dict(loc=(0, 0, -.14), rot=(0, 0, 0)), **SQ(1.18, .70), 'lids': shut(1)},
                      18: {'hips': dict(loc=(0, 0, .30)), **SQ(.95, 1.12)}, 24: {'hips': dict(loc=(0, 0, -.08)), **SQ(1.08, .88), 'lids': shut(1)}, 29: {'hips': dict(loc=(0, 0, .02)), **SQ(.99, 1.02)}, 33: {**SQ(1.0, 1.0), 'lids': (-6, 0, 0)}, 40: {'lids': (0, 0, 0)}},
       ik={k: {0: (0, 0, 3.4), 10: (0, 0, .05), 12: (0, 0, 0), 14: (0, 0, 0), 18: (0, 0, .30), 23: (0, 0, 0)} for k in IK})
sp = {'hips': dict(loc=(0, .15, .10), rot=(-172, 0, 24)), **SQ(1.08, .92), 'lids': shut(1), **both('leg1', 12, 0, -24), **both('leg2', -40, 0, 0), **both('arm1', -30, 20, 0), 'leaf': dict(loc=(.55, -.5, -.02), rot=(-10, 30, 40))}
loose(m, 'defeat', 46, {6: {'hips': dict(loc=(0, .05, .10), rot=(-20, 0, 0)), 'leaf': dict(loc=(0, 0, .15))}, 13: {'hips': dict(loc=(0, .12, .75), rot=(-100, 0, 12)), 'leaf': dict(loc=(.1, 0, .7), rot=(0, 20, 10))}, 20: merge(sp, SQ(1.18, .75)), 25: merge(sp, SQ(1.02, 1.0)), 30: sp, 46: sp})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=12, zoom=1.2))
