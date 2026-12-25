"""Grandslam: a trophy that came alive as a dragon. The cup is the trunk, its handles carry wings of pennants, neck and tail are strings of
every ball there is, and it breathes the torch."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from sports import *

m = Monster('grandslam', 'Grandslam, Captain of Champions', deck='Sports', role='fusion', attribute='THUNDER', type='Dragon', level=8,
            atk=3100, defense=2000, accent=ORANGE, range='melee', reach=4.4,
            lore='Every season ends, and the cup goes to the best. One year it looked round the hall, found nobody good enough, and went by itself.')
GOLD, GOLDD, GOLDL = '#e8981c', '#7a3408', '#ffd873'
Y0 = .12
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, Y0, 1.10), (0, Y0, 1.6), 'root')
m.bone('cup', (0, Y0, 1.60), (0, Y0, 2.4), 'hips')
NK = [(0, .02, 2.46), (0, -.10, 2.92), (0, -.34, 3.28), (0, -.66, 3.50), (0, -.98, 3.56)]
neck = m.chain('neck', NK, 'cup')
HEAD = np.array((0, -1.14, 3.58))
m.bone('head', HEAD, HEAD + (0, -.5, 0), neck[-1])
m.bone('jaw', HEAD + (0, .06, -.10), HEAD + (0, -.5, -.16), 'head')
TL = [(0, .50, 1.12), (0, .98, .86), (0, 1.42, .66), (0, 1.84, .68), (0, 2.18, .92), (0, 2.36, 1.28)]
tail = m.chain('tail', TL, 'hips')
WR = np.array((1.16, Y0 + .10, 2.52))
m.bone('wing1.L', WR, WR + (.72, .16, .72), 'cup')
m.bone('wing2.L', WR + (.72, .16, .72), WR + (1.66, .36, .86), 'wing1.L')
LEG = {'l': [(.42, Y0, 1.14), (.60, -.16, .70), (.58, .06, .26)]}
quad(m, LEG)
m.mirror_bones()
m.bone('fx_ward', (0, -2.1, 2.0), (0, -2.1, 2.6), 'root')
m.bone('fx_burst', (0, -4.4, 1.1), (0, -4.4, 1.6), 'root')
m.bone('fx_ring', (0, -4.4, .06), (0, -4.4, .5), 'root')


def gold(t, by=None):
    tone(t, GOLDD, GOLD, GOLDL, '#5a1c10', by)


def metal_(g, fn):
    return g.paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(fn)


# ---- the cup
prof = [(0, .92), (.30, .93), (.46, 1.02), (.50, 1.16), (.44, 1.30), (.33, 1.42), (.30, 1.50), (.36, 1.58), (.33, 1.66), (.46, 1.76), (.70, 1.92), (.86, 2.12), (.93, 2.34), (.95, 2.50),
        (1.02, 2.58), (1.03, 2.63), (.98, 2.65), (.90, 2.60), (.84, 2.46), (.55, 2.34), (0, 2.30)]
cup = lathe(spline(prof, 2), 56)
cup.p0 = cup.v.copy()


def trophy(t):
    x, y, z = t.x, t.y, t.z
    r, a = np.hypot(x, y), np.arctan2(x, -y)
    gold(t, t.n[:, 2] * .55 + (z - 1.75) * .55)
    # gadroons rise from the stem; a lacquer band in team orange carries sign and number
    k = .5 + .5 * np.cos(a * 16)
    g = t.soft(z - 1.70, .02) * t.soft(1.70 + .30 * k ** .5 + .02 - z, .008)
    t.shade(.40, g * smoothstep(k, .45, .0), GOLDD).light(.25, g * smoothstep(k, .7, 1), '#fff0c0').raise_(.012, g * k)
    out = t.soft(r - .80 + (z < 2.2) * .5, .01)
    b = t.band(z, 2.25, .36, .005) * out * t.soft(.97 - r, .01)
    t.paint(t.ramp(z, [(2.05, RUST), (2.25, ORANGE), (2.45, PEACH)]), b)
    for q in (2.06, 2.44):
        t.paint(CHALK, t.band(z, q, .030, .004) * out).paint(INK, t.band(z, q + (.026 if q > 2.2 else -.026), .018, .003) * out)
    inn = t.soft(.93 - r, .01) * t.soft(z - 2.27, .01) * smoothstep(t.n[:, 2], -.2, .3)
    t.paint(t.ramp(r, [(0, '#070a14'), (.9, STEEL)]), inn).paint(ORANGE, inn * t.band(r, .70, .05, .005)).paint(CHALK, inn * t.band(r, .655, .018, .004))
    t.shade(.5, t.hollow, '#5a1c10')
    on = (x, y, z)
    # the ribbon of a medal and the sign as the medal itself
    for s in (1, -1):
        for w, c in ((.10, INK), (.074, CHALK), (.030, ORANGE)):
            t.paint(c, t.line([(s * .34, 2.62), (s * .02, 2.24)], w, 'front', on=on, res=1) * out * (y < 0))
    kickoff(t, (0, 2.16), .24, 'front', on=on)
    number(t, '9', (0, 2.25), .33, 'back', on=(-x, y, z))


m.add(metal_(cup.move(0, Y0, 0), trophy), bones=['hips', 'cup'], power=5)
hn = tube([(.80, 0, 1.96), (1.12, 0, 1.92), (1.36, 0, 2.14), (1.36, 0, 2.44), (1.16, 0, 2.60), (.94, 0, 2.54)], [.050, .066, .078, .080, .070, .05], 14, 5).move(0, Y0, 0)
m.add(metal_(hn, lambda t: gold(t)), 'cup', mirror=True)

# ---- wings: a pole with five pennants, each a triangle of cloth
N_ = 5
rib = spline([WR, WR + (.30, .06, .52), WR + (.78, .17, .92), WR + (1.36, .29, 1.02), WR + (1.92, .44, .74)], 10)
way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(rib, axis=0), axis=1))])
at = lambda s: np.array([np.interp(s * way[-1], way, rib[:, i]) for i in range(3)])
cols, own = [], []
n_ = N_ * 8
for i in range(n_ + 1):
    s = i / n_
    f = (s * N_) % 1 if i < n_ else 1.
    tri = 1 - abs(f - .5) * 2                                                 # 0 between two pennants, 1 at a point
    a = at(s)
    length = (1.30 - .34 * s) * (.46 + .54 * tri)
    d = np.array((.16 - .50 * s, 1.05, -.72))
    d /= np.linalg.norm(d)
    cols.append([a + d * length * u + np.array((0, .07 * math.sin(u * 3 + s * 9) * u, 0)) for u in np.linspace(0, 1, 8)])
    own.append([(s * N_, u * length, length) for u in np.linspace(0, 1, 8)])
wg = Geo(np.array(cols).reshape(-1, 3), [(i * 8 + j, i * 8 + j + 1, (i + 1) * 8 + j + 1, (i + 1) * 8 + j) for i in range(n_) for j in range(7)], sharp=180)
wg.p0 = np.array(own, float).reshape(-1, 3)
wg.solidify(.028)


def bunting(t):
    k = np.minimum(np.floor(t.x), N_ - 1).astype(int)
    f = np.abs(t.x - k - .5) * 2
    u = np.clip(t.y / np.maximum(t.z, .05), 0, 1)
    c = np.array([rgb(q) for q in (ORANGE, CHALK, INK, ORANGE, CHALK)], np.float32)[k]
    t.paint(c)
    t.light(.22, smoothstep(u, .5, 0) * (k != 2)).shade(.28, smoothstep(u, .4, 1), DUSK)
    t.shade(.25, .5 + .5 * np.sin(t.x * 9 + t.y * 3), DUSK)
    e = np.minimum(1 - f, 1.) * .21                                              # metres to the slit between two pennants
    ln = np.array([rgb(q) for q in (CHALK, ORANGE, CHALK, INK, ORANGE)], np.float32)[k]
    t.paint(ln, t.soft(.030 - e, .004)).paint(ln, t.soft(t.y - t.z + .045, .005)).paint(ln, t.band(t.y, .085, .03, .004))
    t.paint(ln, t.band(t.y, .34, .07, .005))


m.add(cloth_(wg, bunting), bones=['wing1.L', 'wing2.L'], power=4, mirror=True)
pl = tube([tuple(q) for q in rib[::5]] + [tuple(rib[-1])], [.066] + [.056] * (len(rib[::5]) - 2) + [.045, .038], 12, 3)
m.add(metal_(pl, lambda t: gold(t)), bones=['wing1.L', 'wing2.L'], power=4, mirror=True)
m.add(metal_(ball(.075, 12, 8).move(*rib[-1]), lambda t: gold(t)), 'wing2.L', mirror=True)

# ---- neck and tail: every ball there is
core = tube([(0, Y0, 2.32), *NK, tuple(HEAD)], [.24, .24, .21, .18, .16, .16, .16], 14, 4)
m.add(cloth_(core, rubber()), bones=['cup', *neck], power=6)
KINDS = (basket, soccer, volley, curve_ball, lambda r: curve_ball(r, ORANGE, CHALK, False))
mid = lambda a, b, k=.5: np.array(a) * (1 - k) + np.array(b) * k


def string(r, kind, at_, turn, bone):
    m.add(hide(_placed(r, turn, at_), kind(r)), bone)


def _placed(r, turn, at_):
    g = ball(r, 26, 17)
    g.p0 = g.v.copy()
    return g.rot(*turn).move(*at_)


for i, (r, k, at_, tn) in enumerate(((.43, 0, mid(NK[0], NK[1], .30), (20, 0, 24)), (.37, 1, mid(NK[1], NK[2], .32), (34, 10, 0)), (.32, 2, mid(NK[2], NK[3], .40), (60, 20, 0)), (.28, 3, mid(NK[3], NK[4], .55), (70, 0, 20)))):
    string(r, KINDS[k], at_, tn, neck[i])
tcore = tube([(0, Y0, 1.12), *TL], [.20, .16, .13, .12, .10, .08, .06], 12, 4)
m.add(cloth_(tcore, rubber()), bones=['hips', *tail], power=6)
for i, (r, k) in enumerate(((.34, 2), (.29, 3), (.25, 1), (.215, 4), (.185, 0))):
    string(r, KINDS[k], mid(TL[i], TL[i + 1], .45), (20 * i, 30, 40 * i), tail[i])
# the torch on the end of the tail
tdir = np.array(TL[-1]) - TL[-2]
tdir /= np.linalg.norm(tdir)
tc = lathe(spline([(0, -.10), (.05, -.08), (.062, .10), (.085, .26), (.15, .42), (.165, .46), (.13, .465), (0, .44)], 2), 24)


def torch_(t):
    gold(t)
    t.paint(ORANGE, t.band(t.z, .19, .12, .005)).paint(CHALK, t.band(t.z, .265, .022, .003) + t.band(t.z, .115, .022, .003))


m.add(metal_(tc.aim(TL[-1], tdir, (0, 1, 0)), torch_), tail[-1])


def flame(h, w):
    return join([tube([(0, 0, 0), (.02 * h, 0, h * .22), (-.04 * h, 0, h * .55), (.05 * h, 0, h)], [w * .55, w, w * .55, 0], 14, 5),
                 tube([(w * .5, .02, h * .05), (w * .95, .02, h * .28), (w * .9, 0, h * .62)], [w * .3, w * .42, 0], 10, 4),
                 tube([(-w * .5, -.02, h * .05), (-w * .9, -.02, h * .22), (-w * 1.05, 0, h * .50)], [w * .3, w * .38, 0], 10, 4)])


fl = flame(.62, .135)
fl.grad('#ff7a18', '#ffe9a0', 'z', .45, .05)
m.add(fl.use('glow:#ff9a2a').aim(np.array(TL[-1]) + tdir * .42, tdir * .4 + (0, 0, .8), (0, 1, 0)), tail[-1])

# ---- the head
first = len(m.parts)


def loaf(z0, z1, wide):
    p = [(0, .34, 0), (0, .26, 0), (0, .10, 0), (0, -.14, 0), (0, -.40, 0), (0, -.60, 0), (0, -.70, 0)]
    r = [.13, .23, .285, .275, .225, .19, .11]
    g = tube(p, [(a * wide, a) for a in r], 26, 4)
    k = 1 + .26 * np.exp(-((g.v[:, 1] + .02) / .17) ** 2)
    g.v[:, 2] = np.where(g.v[:, 2] > 0, g.v[:, 2] * z1 / .27 * k, g.v[:, 2] * -z0 / .27)
    g.p0 = g.v.copy()
    return g


def skull(t):
    x, y, z = t.x, t.y, t.z
    tone(t, by=t.n[:, 2] * .8 + .1)
    t.paint(CHALK, t.soft(.090 - np.abs(x), .004) * t.soft(y + .30, .01) * t.soft(z - .1, .01)).paint(INK, t.soft(.055 - np.abs(x), .004) * t.soft(y + .29, .01) * t.soft(z - .1, .01))
    s = t.soft(-y - .36 - .25 * z, .005)                                        # the snout dipped in gold
    t.paint(t.ramp(t.n[:, 2], [(-1, GOLDD), (0, GOLD), (1, GOLDL)]), s).paint(CHALK, t.band(-y - .25 * z, .345, .024, .004))
    t.paint(INK, t.shape([(-.31, .07), (-.30, .16), (-.12, .225), (.10, .20), (.14, .10), (-.08, .055)], 'side', on=(x, y, z)))
    n = t.soft(.026 - np.hypot(y + .62, (z - .085) * 1.2), .005)
    t.paint(INK, n).raise_(-.01, n)
    t.paint(CHALK, t.band(z, .020, .028, .004) * t.soft(np.abs(t.n[:, 0]) - .2, .1))
    t.paint('#4a1010', smoothstep(-t.n[:, 2], .6, .8)).shade(.4, t.hollow, DUSK)


def chin(t):
    tone(t, GOLDD, GOLD, GOLDL, '#5a1c10')
    i = smoothstep(t.n[:, 2], .6, .8)
    t.paint('#4a1010', i).paint('#e8562c', i * t.soft(.09 - np.abs(t.x), .02))


hd = HEAD + (0, -.04, .02)
sk = loaf(-.03, .27, 1.0).move(*hd)
m.add(shell_(sk, skull), 'head')
m.add(metal_(loaf(-.16, .03, .92).move(*(hd + (0, .01, -.075))), chin), 'jaw')
fc = (.84, -.50, .10)
ep, en = land(sk, hd + (.2, -.13, .135), fc)
eyes(m, 'head', ep + en * .003, tuple(en * .9 + np.array(fc) * .1), .115, 16, socket=1.02)
bw = tube([tuple(hd + q) for q in ((.12, -.36, .205), (.225, -.20, .262), (.275, .04, .275))], [.02, .042, .02], 10, 4)
m.add(metal_(bw, lambda t: gold(t)), 'head', mirror=True)
hr = tube([tuple(hd + q) for q in ((.15, .10, .22), (.24, .30, .36), (.32, .58, .42), (.36, .84, .60))], [.085, .078, .055, .008], 14, 5)


def horn(t):
    t.paint(t.ramp(t.z, [(0, '#c9b8a4'), (.35, CHALK), (.8, '#ffffff')]))
    for z, w in ((.30, .08), (.43, .04)):
        t.paint(ORANGE, t.band(t.z, z, w, .004))


m.add(shell_(hr, horn), 'head', mirror=True)
for y, x, h in ((-.58, .110, .15), (-.40, .165, .10)):
    m.add(shell_(almond(h, h * .6).rot(180).move(*(hd + (x, y, -.01))), lambda t: t.paint(CHALK)), 'head', mirror=True)
    m.add(shell_(almond(h * .7, h * .55).move(*(hd + (x * .92, y + .08, -.06))), lambda t: t.paint(CHALK)), 'jaw', mirror=True)
for p in m.parts[first:]:
    p.v = HEAD + (p.v - HEAD) * 1.32

# ---- legs
for k, p in LEG.items():
    l = rope([np.add(p[0], (-.16, 0, .06)), p[0], p[1], p[2]], [.24, .335, .235, .185], 6, 0, 0)
    m.add(cloth_(l, sock(.26, 1.35, CHALK, ORANGE, (.34, .50))), bones=[f'{k}1.L', f'{k}2.L'], power=8, mirror=True)
    m.add(cleat(.26, 1.75).move(*p[2]), f'{k}3.L', mirror=True)

# ---- moves
FT = {'l': ((.62, -.22, .26), (-.58, .30, .26))}
m.stance(plant(m, {'hips': dict(loc=(0, 0, -.05), rot=(3, 0, -8)), 'cup': (2, 0, 0), 'neck1': (-4, 0, 2), 'neck3': (4, 0, 4), 'head': (6, 0, 8), 'jaw': (12, 0, 0)}, FT, (.2, -1, 0), 14))
pin(m, LEG)
flap = lambda up, back=0: {**both('wing1', 0, -up, back), **both('wing2', 0, -up * .5, back * .5)}
wag = [dict(bones=tail, axis='z', amp=8, cycles=1, lag=.11)]
m.clip('idle', 96, {24: {'jaw': (-5, 0, 0), **flap(-5, 4)}, 48: {'hips': dict(loc=(0, 0, -.035)), 'neck2': (4, 0, -3), 'head': (-2, 0, -5), 'jaw': (2, 0, 0), **flap(5, -3)}, 72: {'jaw': (-5, 0, 0), **flap(-3, 4)}}, wave=wag, loop=True)
draw = {'hips': dict(loc=(0, .24, -.12), rot=(-8, 0, 0)), 'cup': (-6, 0, 0), 'neck1': (-12, 0, 0), 'neck2': (-16, 0, 0), 'neck3': (-10, 0, 0), 'neck4': (8, 0, 0), 'head': (20, 0, -6), 'jaw': (-8, 0, 0), **flap(26, 22)}
fire = {'hips': dict(loc=(0, -.42, -.10), rot=(8, 0, 0)), 'cup': (6, 0, 0), 'neck1': (10, 0, 0), 'neck2': (16, 0, 0), 'neck3': (14, 0, 0), 'neck4': (0, 0, 0), 'head': (-10, 0, -8), 'jaw': (26, 0, 0), **flap(-16, -34)}
W_, o_ = fk(m, fire)['head']
mouth = o_ + W_ @ (np.array((0, -.62, -.10)) * 1.32)
AIM_ = np.array((0, -4.6, .75)) - mouth
FAR = np.linalg.norm(AIM_)
AIM_ /= FAR
m.bone('fx_fire', mouth, mouth + (0, 0, .4), 'root')
jets = []
for w, s, c0, c1, al in ((.42, 1.0, '#ff6a10', '#ffb63a', .72), (.24, .84, '#ffb63a', '#fff0b8', .9)):
    j = tube([(0, 0, z * FAR * s) for z in (0, .12, .35, .62, .85, 1.08)], [.03, w * .42, w * .78, w, w * .72, 0], 18, 5)
    j.v[:, :2] *= (1 + .10 * np.sin(j.v[:, 2] * 5 + np.arctan2(j.v[:, 1], j.v[:, 0]) * 3))[:, None]
    j.grad(c0, c1, 'z', 0 if s == 1 else FAR, FAR if s == 1 else 0)
    j.col[:, 3] = al
    m.add(j.aim(mouth, AIM_, (0, 0, 1)).use('fx'), 'fx_fire')
burst(m, 'fx_burst', (0, -4.4, 1.1), 20, 1.35, .11, CONFETTI + ('#ffb63a',))
rings(m, 'fx_ring', (0, -4.4, .06), ((1.10, .08, ORANGE), (1.50, .05, CHALK)), flat=True)
net(m, 'fx_ward', (0, -2.1, 2.0), 3.6, 3.2, (11, 9))
half_ = lambda p, f: {b: {q: tuple(x * f for x in w) for q, w in (v if isinstance(v, dict) else {'rot': v}).items()} for b, v in p.items()}
sweep_ = {**fire, 'neck2': (16, 0, 5), 'head': (-10, 0, -2)}
m.clip('attack', 84, {16: draw, 22: half_(draw, 1.06), 27: fire, 42: sweep_, 58: half_(fire, .3)},
       fx=[dict(bone='fx_fire', start=25, peak=31, hold=41, end=48), dict(bone='fx_burst', start=30, peak=43, hold=44, end=55), dict(bone='fx_ring', start=30, peak=42, hold=43, end=51)], wave=wag, hit=31,
       ik={'lL': {17: (0, 0, 0), 23: (0, -.28, .18), 27: (0, -.48, 0), 48: (0, -.48, 0), 55: (0, -.22, .14), 62: (0, 0, 0)}})
shut = lambda y: {'hips': dict(loc=(0, y, -.18), rot=(6, 0, 0)), 'cup': (6, 0, 0), 'neck1': (-14, 0, 0), 'neck2': (-14, 0, 0), 'neck3': (10, 0, 0), 'neck4': (20, 0, 0), 'head': (14, 0, -4), 'jaw': (-12, 0, 0), **both('wing1', 0, 24, -66), **both('wing2', 0, 6, -34)}
m.clip('defend', 64, {10: shut(0), 24: shut(.14), 46: shut(.02)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=46, end=55)], wave=wag, guard=(9, 48))
cup_ = {'hips': dict(loc=(0, 0, -.40), rot=(0, 0, 6)), 'neck1': dict(rot=(4, 0, 0), loc=(0, .04, -.30)), 'neck2': dict(rot=(34, 0, 0), loc=(0, 0, -.12)), 'neck3': (30, 0, 0), 'neck4': (10, 0, 0), 'head': (-6, 0, -6), 'jaw': (-12, 0, 0), 'tail1': (0, 0, 40), 'tail2': (0, 0, 30), 'tail3': (0, 0, 24),
        **both('wing1', 0, 66, 40), **both('wing2', 0, 20, 30)}
hail = lambda k: {'hips': dict(loc=(0, .04, .05), rot=(-5, 0, 0)), 'cup': (-5, 0, 0), 'neck2': (-8, 0, 0), 'neck4': (-8, 0, 0), 'head': (-16 + k, 0, -4), 'jaw': (18 - k, 0, 0), **flap(20 - k, -10)}
m.clip('summon', 66, {0: cup_, 15: cup_, 32: hail(0), 39: hail(6), 46: hail(0), 52: hail(4)}, wave=wag)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=30, pitch=6, zoom=1.12))
