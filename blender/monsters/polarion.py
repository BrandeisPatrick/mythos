"""Axivorn, Dragon of Two Poles: a slim dragon of dark steel in one long curve. Its head is one pole, the tip of its tail the other; an arc of light leaps between them and closes the ring."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from tech import *

m = Whole('polarion', 'Axivorn, Dragon of Two Poles', centre=(0, .3, 1.8), level=8, atk=3000, defense=2600, attribute='LIGHT', range='ranged',
          lore='The dock keeps a chart of the sky with a hole in the middle, where every compass on the station points. Once a year the hole looks back.')
# ================================================================ the curve, from the nape of the neck round over the ground and up to the tip of the tail
WAY = [(0, -1.28, 2.05), (.04, -1.12, 1.66), (.22, -.98, 1.20), (.50, -.72, .84), (.74, -.22, .70), (.78, .42, .68), (.52, 1.04, .74), (.02, 1.46, 1.04), (-.42, 1.62, 1.62), (-.60, 1.52, 2.32),
       (-.52, 1.16, 3.00), (-.30, .54, 3.48), (-.12, -.12, 3.70), (-.02, -.62, 3.66), (0, -.92, 3.52)]
RAD = [.215, .215, .235, .285, .325, .330, .310, .285, .255, .225, .195, .165, .135, .108, .088]
C0, NB = A(0, .22, 2.1), 20                                                  # the middle of the ring: backs turn towards it, bellies away
P = spline(WAY, 24)
d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
S_ = np.linspace(0, d_[-1], 300)
P = np.stack([np.interp(S_, d_, P[:, j]) for j in range(3)], 1)
R = np.interp(S_, np.interp(np.arange(len(WAY)) * 24, np.arange(len(d_)), d_), RAD)
LEN = d_[-1]
T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
up_ = (C0 - P) * A(.35, 1, 1) + A(0, 0, .5) * np.clip(1.2 - P[:, 2:3], 0, 1)
U = up_ - (up_ * T).sum(1, keepdims=True) * T; U /= np.linalg.norm(U, axis=1, keepdims=True)
for _ in range(30):                                                          # no sudden turns of the back
    U[1:-1] = (U[:-2] + U[1:-1] * 2 + U[2:]) / 4
    U -= (U * T).sum(1, keepdims=True) * T; U /= np.linalg.norm(U, axis=1, keepdims=True)
V_ = np.cross(T, U)
idx = lambda s: np.interp(s, S_, np.arange(300))
def on(s, q=P):
    i = idx(s); a = int(min(i, 298)); k = i - a
    return q[a] * (1 - k) + q[a + 1] * k


# ---- bones along it: the body rests on bone number BASE, neck and tail grow from there
KN = [LEN * i / NB for i in range(NB + 1)]
BASE = 7
m.bone('hips', on(KN[BASE]), on(KN[BASE]) + A(0, 0, .3), 'rig')
for i in range(BASE - 1, -1, -1):
    m.bone(f's{i}', on(KN[i + 1]), on(KN[i]), 'hips' if i == BASE - 1 else f's{i + 1}')
for i in range(BASE, NB):
    m.bone(f's{i}', on(KN[i]), on(KN[i + 1]), 'hips' if i == BASE else f's{i - 1}')
NECK, TAIL = [f's{i}' for i in range(BASE - 1, -1, -1)], [f's{i}' for i in range(BASE, NB)]


def along(s):
    """Soft weights by the way along the body: every point belongs to the two bones it lies between."""
    x = np.asarray(s) / LEN * NB - .5
    a = np.clip(np.floor(x).astype(int), 0, NB - 1); b = np.clip(a + 1, 0, NB - 1); k = np.clip(x - a, 0, 1); k = k * k * (3 - 2 * k)
    W = np.zeros((NB, len(x)))
    np.add.at(W, (a, np.arange(len(x))), 1 - k); np.add.at(W, (b, np.arange(len(x))), k)
    return {f's{i}': W[i] for i in range(NB)}


# ================================================================ the body: plates that overlap towards the tail, a ribbed belly
PLATE = .205
M_ = 36
rows, own = [], []
for i in range(300):
    s = S_[i]
    f = (s / PLATE) % 1
    r = R[i] * (1 + .045 * f ** 1.5 - .012)
    a = np.linspace(0, 2 * np.pi, M_, endpoint=False)
    back = np.exp(-(np.angle(np.exp(1j * a)) / .55) ** 2)
    rows.append(P[i] + np.outer(np.sin(a) * r * .93, V_[i]) + np.outer(np.cos(a) * r * (1 + .10 * back), U[i]))
    own.append(np.stack([np.angle(np.exp(1j * a)), np.full(M_, s), np.full(M_, R[i])], 1))
v = np.vstack(rows)
f = [(i * M_ + j, i * M_ + (j + 1) % M_, (i + 1) * M_ + (j + 1) % M_, (i + 1) * M_ + j) for i in range(299) for j in range(M_)] + [tuple(range(M_)), tuple(299 * M_ + j for j in range(M_))[::-1]]
g = outward(Geo(v, f, sharp=180)); g.p0 = np.vstack(own)


def hide(t):
    a, s, r = t.x, t.y, t.z                                                  # a: angle from the back; near the seam under the belly it jumps, so only |a| is used
    w = np.abs(a)
    steel(t, [(-1, '#060a13'), (-.4, '#0d1727'), (.1, '#17263d'), (.55, '#2d4a70'), (1, '#5a80aa')])
    q = (s / PLATE) % 1
    side = t.soft((2.05 - w) * r)
    belly = 1 - side
    # belly: narrow ribs of blue-white steel
    rib = np.abs((s / (PLATE / 2)) % 1 - .5) * PLATE / 2
    t.paint(t.ramp(t.n[:, 2], [(-1, '#22344f'), (-.2, '#4c6a8d'), (.4, '#93abc5'), (1, '#c9d8e6')]), belly)
    t.paint('#0a1424', belly * t.soft(rib - PLATE / 4 + .010)).raise_(-.006, belly * t.soft(rib - PLATE / 4 + .012))
    e = (w - 2.05) * r
    t.paint('#050912', t.soft(.020 - np.abs(e))).paint(CYAN, t.soft(.007 - np.abs(e)) * t.soft(.42 - np.abs(q - .5)))
    # back: big plates whose rims bend towards the head on the spine; the light lies under the rims
    k = (s / PLATE + .55 * np.clip(1 - w / 1.2, 0, 1)) % 1
    d = np.minimum(k, 1 - k) * PLATE
    t.shade(.55, side * t.soft(.05 - k * PLATE, .03), '#040a1c')
    t.paint('#050912', side * t.soft(.011 - d)).raise_(-.007, side * t.soft(.012 - d))
    t.light(.22, side * t.soft(.012 - np.abs((1 - k) * PLATE - .024)), '#a9d8ff')
    tone = np.floor(s / PLATE + .55 * np.clip(1 - w / 1.2, 0, 1))
    t.shade(.16, side * (tone % 2))
    t.paint(CYAN, side * t.soft(.0065 - np.abs(k * PLATE - .001) * 1.) * t.soft((.50 - np.abs(w - 1.35)) * r))
    # white flank plates at the shoulder and at the root of the tail pole
    sh = t.soft((.42 - np.abs(w - 1.30)) * r) * (np.abs(s / LEN - .245) < .055)
    t.paint(t.ramp(t.n[:, 2], IVORY), sh * t.soft(d - .012))
    pole = np.maximum(t.soft(s - LEN + .50), t.soft(.20 - s))
    t.paint(t.ramp(t.n[:, 2], GUNMETAL), pole)
    z = np.minimum(np.abs(((s - LEN) / .085) % 1 - .5) * .085, 9)
    t.paint(CYAN, t.soft(.010 - z) * t.soft(s - LEN + .47))                  # the last hand's breadths are wound like a coil


m.mix(plain_(g), hide, **along(np.repeat(S_, M_)))

# ================================================================ one crest along the back: low, long, cut into swept points
cr, cu, cs, n = [], [], [], 300
s = np.linspace(LEN * .015, LEN * .93, n)
h_ = np.interp(s / LEN, [0, .04, .20, .50, .80, 1], [.02, .22, .30, .22, .15, .02])
tooth = 1 - ((s / .29) % 1)
h_ = h_ * (.40 + .60 * tooth ** .8)
for i in range(n):
    p, u, w, tt, r = on(s[i]), on(s[i], U), on(s[i], V_), on(s[i], T), np.interp(s[i], S_, R)
    b = p + u * r * .98
    tip = b + u * h_[i] + tt * h_[i] * .55
    mid = b * .45 + tip * .55
    for q, th in ((b, .030), (mid, .017), (tip, .003)):
        cr += [q + w * th, q - w * th]
    cu += [(0, s[i], 0)] * 2 + [(.55, s[i], h_[i])] * 2 + [(1, s[i], h_[i])] * 2
    cs += [s[i]] * 6
o = [0, 2, 4, 5, 3, 1]
f = [(i * 6 + o[j], i * 6 + o[(j + 1) % 6], (i + 1) * 6 + o[(j + 1) % 6], (i + 1) * 6 + o[j]) for i in range(n - 1) for j in range(6)] + [tuple(o), tuple((n - 1) * 6 + j for j in o)[::-1]]
g = outward(Geo(np.array(cr), f, sharp=60)); g.p0 = np.array(cu)


def crest(t):
    t.paint(t.ramp(t.x, [(0, '#0d1a30'), (.45, '#1f4a78'), (.85, '#4fb4dc'), (1, '#d2f4fc')]))
    t.paint('#081226', t.soft(.012 - np.abs((t.y / .29) % 1) * .29))
    t.paint(CYAN_HI, t.soft(t.x - .90, .04))


m.mix(plain_(g), crest, **along(np.array(cs)))

# ================================================================ the head: a long wedge, brows that sweep back into horns, a jaw a hand's breadth open
HB = A(0, -1.30, 2.12)
m.bone('head', HB, HB + A(0, -.6, .02), 's0')
m.bone('jaw', HB + A(0, -.12, -.10), HB + A(0, -.8, -.20), 'head')
rows_ = [(-.98, .045, .045, .030, .015), (-.90, .095, .050, .060, .030), (-.70, .125, .055, .075, .040), (-.46, .160, .065, .105, .050), (-.26, .215, .080, .160, .060), (-.02, .250, .085, .200, .085), (.18, .215, .070, .185, .120), (.36, .130, .040, .120, .110)]
g = hull(rows_, nose=.06, tail=.10, n=2.6, m=1.5, lip=.03, N=56, K=28, B=14)


def skull(t):
    x, y, z = t.wx - HB[0], t.wy - HB[1], t.wz - HB[2]
    ax = np.abs(x)
    steel(t, [(-1, '#060a13'), (-.4, '#0d1727'), (.1, '#17263d'), (.55, '#2d4a70'), (1, '#5a80aa')])
    up2 = smoothstep(t.n[:, 2], .1, .35)
    w = np.interp(y, [-.95, -.60, -.20, .20, .36], [.015, .040, .055, .10, .06])
    d = w - ax
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(d) * up2); groove(t, d, .008, on=up2)
    for y0, sl in ((-.62, .5), (-.40, .7), (.12, .4)):
        groove(t, y - y0 - ax * sl, .008, on=1 - t.soft(d) * up2)
    t.paint('#03060d', t.soft(.020 - np.hypot((y + .87) * .8, (ax - .060))) * up2)
    t.shade(.6, t.soft(.030 - np.abs(z - .070 - (y + .3) * .12)) * t.soft(.02 - y) * t.soft(y + .42) * smoothstep(np.abs(t.n[:, 0]), .2, .5), '#02040a')


m.put(plain_(g.move(*HB)), 'head', art=skull)
rows_ = [(-.90, .035, -.055, .012, .025), (-.82, .080, -.060, .015, .045), (-.60, .108, -.070, .018, .060), (-.36, .140, -.080, .020, .080), (-.12, .175, -.085, .022, .100), (.06, .150, -.085, .02, .090)]
g = hull(rows_, nose=.08, tail=.12, n=2.6, m=1.5, lip=.02, N=40, K=18, B=18)


def jaw_(t):
    steel(t, GUNMETAL)
    y, ax = t.wy - HB[1], np.abs(t.wx)
    inside = smoothstep(t.n[:, 2], .3, .6)
    t.paint('#081428', inside); t.paint(CYAN, inside * t.soft(.012 - ax) * t.soft(-y - .15) * t.soft(y + .74))
    groove(t, y + .44 - ax * .5, .008, on=1 - inside)


m.put(plain_(g.move(*HB)), 'jaw', art=jaw_)
for k, (y, x, L, z, b) in enumerate([(-.90, .060, .105, .035, 'head'), (-.80, .100, .075, .035, 'head'), (-.70, .112, .055, .040, 'head'), (-.60, .125, .045, .045, 'head'), (-.50, .140, .038, .050, 'head'), (-.84, .058, -.080, -.050, 'jaw'), (-.74, .082, -.055, -.055, 'jaw'), (-.64, .092, -.042, -.060, 'jaw')]):
    p = HB + A(x, y, z)
    g = tube([p, p + A(0, .012, -L * .55), p + A(0, .035, -L)], [.017 * (1 + abs(L) * 2), .012, 0], sides=8, res=3, sharp=60)
    m.put(g.use('bone').surface('smooth').paint('#eef2f4'), b, True, lambda t: t.paint(t.ramp(t.n[:, 2], IVORY)))
# eyes: one narrow slit of light under a hard brow
m.bone('fx_eye', HB + A(0, -.2, .1), HB + A(0, -.3, .1), 'head'); m.links['fx_eye'] = None
g = egg((.070, .016, .020), seg=18, rings=8).rot(0, 17, 0)
for q in (1, -1):
    h = g.copy().aim(HB + A(.178, -.300, .128), (.12, .10, 1), (.92, -.36, .10))
    m.add((h if q > 0 else h.mirrored()).use(LIGHT).paint('#dffbff'), 'fx_eye')


def horn(t, L):
    t.paint(t.ramp(t.n[:, 2] * .5 + t.x / L * .9 - .4, [(-1, '#0a1322'), (0, '#1d3350'), (.3, '#5c7fa3'), (.6, '#d5dee6'), (1, '#f6f5ef')]))
    k = np.abs((t.x / .075) % 1 - .5) * .075
    t.shade(.5, t.soft(.010 - k) * t.soft(L * .5 - t.x), '#04102a')


for pts, ch, th in ((((.120, -.34, .165), (.215, -.10, .245), (.300, .34, .330), (.330, .82, .560)), [(.055, .060), (.060, .060), (.045, .045), (.008, .008)], [.060, .072, .052, .010]),
                    (((.215, -.02, .080), (.290, .22, .080), (.350, .52, .160)), [(.075, .060), (.055, .050), (.008, .008)], [.045, .036, .008]),
                    (((.190, .02, -.050), (.255, .22, -.110), (.300, .44, -.120)), [(.065, .055), (.045, .042), (.008, .008)], [.038, .030, .008])):
    w = [HB + A(*q) for q in pts]
    L = sum(np.linalg.norm(b - a) for a, b in zip(w[:-1], w[1:]))
    g = wing(w, ch, th, up=(.55, 0, .85), along=(.8, .25, -.55), tip=.05, root=.12, N=26, K=9)
    m.put(plain_(g), 'head', True, lambda t, L=L: horn(t, L))

# ---- the pole on the brow: a pearl of light in a claw between the horns
HP = HB + A(0, .10, .42)
def claw3(c, d, r, bone, n=3, a0=0.):
    d = unit(d); e = unit(np.cross(d, (1, 0, 0))); k = np.cross(d, e)
    for i in range(n):
        q = 2 * np.pi * i / n + a0
        o = e * np.cos(q) + k * np.sin(q)
        g = wing([c - d * r * 2.0 + o * r * .5, c - d * r * .6 + o * r * 1.35, c + d * r * .5 + o * r * 1.40, c + d * r * 1.5 + o * r * .75], [(.030, .030), (.036, .036), (.028, .028), (.006, .006)], [.034, .034, .026, .006], up=tuple(o), along=tuple(np.cross(d, o)), tip=.05, root=.1, N=20, K=7)
        m.put(plain_(g), bone, art=lambda t: (steel(t, GUNMETAL), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - .20)), t.paint(CYAN, t.soft(.007 - np.abs(t.x - .19)))))


claw3(HP, (0, .15, 1), .088, 'head', 3, .5)
g = turned_on([(0, 0), (0, .10), (.06, .085), (.14, .05), (.16, 0)], HP - A(0, .02, .27), (0, .08, 1), 24)
m.put(plain_(g), 'head', art=lambda t: (steel(t, GUNMETAL), t.paint(CYAN, t.soft(.008 - np.abs(t.z - .055)))))
# ---- the pole on the tail: two prongs like the ends of a horseshoe magnet, the light between them
TT, TD = P[-1], T[-1]
TP = TT + TD * .20
for q in (1, -1):
    s2 = A(1, 0, 0) * q
    g = wing([TT - TD * .10 + s2 * .03, TT + TD * .10 + s2 * .145, TT + TD * .30 + s2 * .150, TT + TD * .50 + s2 * .075], [(.050, .050), (.060, .060), (.048, .048), (.010, .010)], [.060, .060, .046, .010], up=tuple(s2), along=tuple(np.cross(TD, s2)), tip=.05, root=.1, N=24, K=8)
    m.put(plain_(g), TAIL[-1], art=lambda t: (steel(t, GUNMETAL), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(t.x - .34)), t.paint(CYAN, t.soft(.008 - np.abs(t.x - .325)))))
for name, c, b, r in (('p0', HP, 'head', .080), ('p1', TP, TAIL[-1], .090)):
    m.bone('fx_' + name, c, c + A(0, 0, .2), b); m.links['fx_' + name] = None
    m.add(egg(r, c, 22, 13).use(LIGHT).paint('#effcff'), 'fx_' + name)
    h = egg(r * 1.75, c, 20, 11); h.paint(CYAN); h.col[:, 3] = .22
    m.add(h.use('fx'), 'fx_' + name)

# ---- the arc: one strong thread and two thin ones that wind round it; one half hangs on each pole
m.bone('fx_a0', HP, HP + A(0, 0, .2), 'head'); m.bone('fx_a1', TP, TP + A(0, 0, .2), TAIL[-1])
m.links['fx_a0'] = m.links['fx_a1'] = None
bow = lambda k: HP * (1 - k) + TP * k + A(0, -.30, 0) * np.sin(np.pi * k)
ks = np.linspace(0, 1, 15)
def thread(off, r, colour, alpha=None, seg=9):
    pts = [bow(k) + off(k) * np.sin(np.pi * k) ** .7 for k in ks]
    g = tube(pts, [r * (.55 + .45 * abs(2 * k - 1)) for k in ks], sides=seg, res=4, sharp=180)
    k = np.clip(((g.v - HP) @ (TP - HP)) / ((TP - HP) @ (TP - HP)), 0, 1)
    k = smoothstep(k, .15, .85)
    g.paint(colour)
    if alpha:
        g.col[:, 3] = alpha
    m.mix(g.use('fx'), fx_a0=1 - k, fx_a1=k).fx = True                       # no ink line: when it goes out nothing may stay


jag = lambda k: A(.030 * np.sin(k * 23), .034 * np.sin(k * 17 + 1), 0)
thread(jag, .030, '#effcff')
thread(jag, .085, CYAN, .26, 12)
for q in (0, np.pi):
    thread(lambda k, q=q: A(.095 * np.cos(k * 15 + q), .095 * np.sin(k * 15 + q), .03 * np.sin(k * 31 + q)), .011, '#9fefff')

# ================================================================ four short strong legs with real claws
FEET = [('fl', 1, .19, (.62, -.62), (.95, -.86)), ('fr', -1, .24, (.40, -.52), (.02, -.62)), ('hl', 1, .40, (1.02, .66), (1.22, .36)), ('hr', -1, .445, (.40, .86), (.10, .62))]
for n_, q, s0, _, foot in FEET:
    s1 = LEN * s0
    root_ = on(s1) + on(s1, V_) * q * (1 if (on(s1, V_) * q)[0] * q > 0 else -1) * np.interp(s1, S_, R) * .55 - A(0, 0, .02)
    k = int(s1 / LEN * NB)
    an = A(foot[0], foot[1] + .10, .13)
    kn = (root_ + an) / 2 + A(q * .16, (.16 if n_[0] == 'f' else -.18), .10)
    up1, lo1, ft = n_ + 'u', n_ + 'l', n_ + 'f'
    m.bone(up1, root_, kn, f's{k}'); m.bone(lo1, kn, an, up1); m.bone(ft, an, an + A(0, -.2, -.05), lo1)
    m.ik(ft, (up1, lo1, ft))
    g = pebble([root_, root_ * .5 + kn * .5, kn], [(.185, .215), (.160, .180), (.105, .112)], 2.6, 22, 6)
    m.put(plain_(g), up1, art=lambda t: (steel(t), t.paint(CYAN, t.soft(.008 - np.abs(t.z - .27)))))
    g = pebble([kn, kn * .5 + an * .5, an], [(.105, .112), (.088, .096), (.074, .078)], 2.6, 20, 6)
    m.put(plain_(g), lo1, art=lambda t, L=g.L: (steel(t, GUNMETAL), t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(-t.n[:, 1] - .15, .1) * t.soft(t.z - .05) * t.soft(L - .04 - t.z))))
    g = pebble([an + A(0, .05, -.01), an + A(0, -.06, -.045), an + A(0, -.15, -.07)], [(.086, .074), (.112, .066), (.096, .042)], 2.8, 20, 5)
    m.put(plain_(g), ft, art=lambda t: steel(t, GUNMETAL))
    for a in (-32, 0, 32, 180):
        d = A(np.sin(np.radians(a)), -np.cos(np.radians(a)), 0)
        c0 = an + A(0, -.07 if a != 180 else .03, -.06) + d * .06
        g = tube([c0, c0 + d * .10 + A(0, 0, .015), c0 + d * .19 + A(0, 0, -.055)], [.036, .030, 0], sides=10, res=4, sharp=80)
        m.put(g.use('bone').surface('smooth').paint('#eef2f4'), ft, art=lambda t: t.paint(t.ramp(t.n[:, 2] + .2, [(-1, '#31435c'), (0, '#8fa4bb'), (1, '#f6f5ef')])))

# ================================================================ light of the breath
GAP = A(0, -1.93, 2.66)
m.beam('ray', tuple(GAP), (0, -7.0, 1.4), .28, parent='root', c=('#f2fdff', '#7fe6fb', '#2fa9d6'))
MID = bow(.5)                                                                # the ball grows in the middle of the arc and goes with the head
m.bone('fx_ball', MID, MID + A(0, 0, .2), 'head')
m.add(egg(.24, MID, 24, 14).use('fx').paint('#effcff'), 'fx_ball')
h = egg(.40, MID, 22, 12); h.paint(CYAN); h.col[:, 3] = .30
m.add(h.use('fx'), 'fx_ball')
m.halo('gate', tuple(GAP), .62, c=CYAN, w=.09)
m.halo('hit0', (0, -6.6, 1.4), 1.0, c=CYAN, disc=.30)
m.halo('hit1', (0, -6.5, 1.4), 1.7, c=CYAN, w=.05, a=.6)
m.bubble((1.9, 2.2, 2.2), (0, .1, 1.95))

# ================================================================ moves
m.stance({'rig': dict(loc=(0, 0, 0))})
X = lambda bones, a, ax=0: {b: tuple(a if i == ax else 0 for i in range(3)) for b in bones}
neck = lambda a, z=0: {b: (a, 0, z) for b in NECK[3:]}
tail = lambda a, z=0: {b: (a, 0, z) for b in TAIL[4:]}                        # + bows the tail further over the head
w_ = lambda a, c=1: [dict(bones=TAIL[3:], axis='z', amp=a, cycles=c, lag=.09), dict(bones=TAIL[3:], axis='x', amp=a * .5, cycles=c, lag=.09, phase=.25)]
hd = lambda rx=0, rz=0, jaw=0: {'head': (rx, 0, rz), 'jaw': (jaw, 0, 0)}
m.play('idle', 130, {32: add_pose({'hips': dict(loc=(0, 0, .02))}, neck(.8, .8), hd(0, 3, 3)), 65: add_pose({'hips': dict(loc=(0, 0, -.03))}, neck(-.6), hd(1, 0, 0)), 98: add_pose({'hips': dict(loc=(0, 0, .02))}, neck(.6, -.8), hd(0, -3, 3))},
       wave=w_(1.6), loop=True, light={32: 1.15, 65: .9, 98: 1.15})
feet = [f'{n_}f' for n_, *_ in FEET]
m.play('attack', 88, {
    14: add_pose({'hips': dict(loc=(0, .18, -.10), rot=(-3, 0, 0))}, neck(-3), tail(-1.4), hd(6, 0, -2)),
    26: add_pose({'hips': dict(loc=(0, .24, -.12), rot=(-4, 0, 0))}, neck(-4), tail(-1.8), hd(8, 0, 6)),
    36: add_pose({'hips': dict(loc=(0, .20, -.10), rot=(-3, 0, 0))}, neck(-3.4), tail(-1.4), hd(6, 0, 12)),
    41: add_pose({'hips': dict(loc=(0, -.26, -.08), rot=(4, 0, 0))}, neck(2.4), tail(1.6), hd(-4, 0, 22)),
    54: add_pose({'hips': dict(loc=(0, -.22, -.07), rot=(3, 0, 0))}, neck(2.0), tail(1.3), hd(-3, 0, 18)),
    70: add_pose({'hips': dict(loc=(0, -.02, .01))}, neck(-.4), tail(-.2), hd(0, 0, 2))},
    fxk={'ball': {12: 0, 24: .7, 36: 1.25, 40: 1.5, 48: .8, 56: 0}, 'gate': {39: 0, 43: 1.5, 51: 0}, 'ray': {38: 0, 41: (1, 1, 1), 50: (.9, 1, .9), 58: (.02, 1, .02), 59: 0},
         'hit0': {40: 0, 45: 1, 56: 1.2, 64: 0}, 'hit1': {42: 0, 52: 1, 63: 1.15, 70: 0}}, light={14: 1.3, 26: 1.6, 38: 1.9, 44: .5, 58: .7, 72: 1.1}, hit=42, wave=w_(1.2))
m.play('defend', 66, {10: add_pose({'hips': dict(loc=(0, .10, -.14))}, neck(-3), tail(2.0), hd(10, 0, -2)), 43: add_pose({'hips': dict(loc=(0, .10, -.14))}, neck(-3), tail(2.0), hd(10, 0, -2))},
       fxk={'shield': {4: 0, 11: 1.03, 15: 1., 28: 1.015, 41: 1., 48: 0}}, guard=(9, 43), light={10: 1.3, 43: 1.3}, wave=w_(1.))
m.play('summon', 66, {0: add_pose({'rig': dict(loc=(0, 1.6, 3.2), rot=(24, 0, 0))}, neck(4, 2), tail(-3.4, 2), hd(0, 0, 0)), 18: add_pose({'rig': dict(loc=(0, .7, 1.4), rot=(12, 0, 0))}, neck(1, -2), tail(-2.6, -2)),
                      32: add_pose({'rig': dict(loc=(0, 0, 0)), 'hips': dict(loc=(0, 0, -.14))}, neck(-2), tail(-1.6), hd(4, 0, 0)), 45: add_pose({'hips': dict(loc=(0, 0, .04))}, neck(-2.6), tail(.8), hd(-14, 0, 22)), 54: add_pose(neck(-1.6), hd(-8, 0, 16))},
       light={0: 0, 32: 0, 41: .3, 47: 1.8}, ik={k: {0: 0., 24: 0., 31: 1.} for k in feet}, wave=w_(2.))
lie = add_pose({'hips': dict(loc=(0, .05, -.36))}, X(NECK[1:], 9.5), X(TAIL[:6], -19), {b: (-7.5, 0, 5) for b in TAIL[6:]}, hd(-22, 0, 4))
m.play('defeat', 50, {0: {}, 9: add_pose(neck(-2.5), hd(-10, 0, 14)), 20: add_pose({'hips': dict(loc=(0, 0, -.18))}, X(NECK[1:], 4), X(TAIL[:6], -7), X(TAIL[6:], -3), hd(0, 6, 6)), 32: lie, 37: add_pose(lie, {'hips': dict(loc=(0, 0, .02))}), 41: lie, 50: lie}, light={7: 1.3, 11: .5, 13: 0, 50: 0})

if __name__ == '__main__':
    m.finish(ao=.3, card=dict(clip='idle', frame=32, yaw=-58, pitch=2, zoom=1.0, fov=38))
