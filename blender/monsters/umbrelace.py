"""Umbrelace, the Dragon Cut from Light - Puppet deck, medium. A shadow puppet: flat sheets of dyed, pierced hide, riveted at the joints and carried on strings.
The sheets stand like a folding screen, so that no camera of the game sees all of them from the edge."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('umbrelace', 'Umbrelace, Dragon Cut from Light', deck='Puppet', attribute='DARK', type='Dragon', level=6, atk=2400, defense=1800, range='ranged', accent='#ffc45e',
           lore='It is as thin as a page and has no far side. Whoever puts out the lamp behind it learns that the shadow was never on the wall.')
m.bone('root', (0, 0, 0), (0, 0, .25))
HIDE, RED, AMBER, INKY = '#5a1034', '#e0483c', '#ffb23e', '#22081c'

# The way of the dragon: (place along its own plane u, height z), drawn flat; then the plane is folded in plan: u -> (x, y).
PATH = spline([(-1.42, 1.20), (-1.20, .74), (-.86, .72), (-.50, 1.18), (-.14, 1.55), (.24, 1.28), (.52, .88), (.82, .92), (1.0, 1.27)], 16)
LEN = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PATH, axis=0), axis=1))])
TOT = LEN[-1]
def way(a):
    return np.array([np.interp(a, LEN, PATH[:, 0]), np.interp(a, LEN, PATH[:, 1])])
def along(a):
    d = way(min(a + .02, TOT)) - way(max(a - .02, 0))
    return d / np.linalg.norm(d)
N = 6
HS = 1.30                                                  # size of the head
CUT = np.linspace(0, TOT, N + 1)
# heading of each sheet in plan, degrees from straight ahead (-Y) towards its right (-X); it zigzags like a screen
HEAD = [50, 16, 46, 14, 42, 16]
P3 = [None] * (N + 1)
P3[N] = np.array([-.46, -.62, 0])
for i in range(N - 1, -1, -1):
    du = way(CUT[i + 1])[0] - way(CUT[i])[0]
    h = math.radians(HEAD[i])
    P3[i] = P3[i + 1] - np.array([-math.sin(h), -math.cos(h), 0]) * du
shift = np.mean(P3, 0) * (1, 1, 0)
P3 = [p - shift * .9 for p in P3]
HH = 26                                                    # the head
def put(i, u, z, off=0.):
    """A point of sheet i (N = the head) -> the room."""
    if i >= N:
        h, o, u0 = math.radians(HH), P3[N], way(CUT[N])[0]
    else:
        h, o, u0 = math.radians(HEAD[i]), P3[i], way(CUT[i])[0]
    f, s_ = np.array([-math.sin(h), -math.cos(h), 0]), np.array([math.cos(h), -math.sin(h), 0])
    return o + f * (u - u0) + s_ * off + (0, 0, z)

def wide(a):
    """Half the height of the body along its length."""
    q = a / TOT
    return float(np.interp(q, [0, .10, .3, .55, .75, .9, 1], [.06, .12, .225, .30, .28, .225, .19]))

def sheet(i, outline, art, bone, off=0., res=1, light=True):
    """One flat piece: dark hide with a rim, and the lit, painted faces on both sides of it. Outline in (u, z)."""
    o = np.asarray(outline, float)
    if res > 1:
        o = spline(np.vstack([o, o[:1]]), res)[:-1]
    out = []
    for g, core in ((extrude(o, .030, .006), True), (None, False)):
        if core:
            g.use('skin').paint(HIDE).brush(lambda t: t.paint(HIDE).light(.15, S(t.n[:, 2], .3, 1)))
            g.sharp = 60
        else:
            c = o - o.mean(0)
            n = np.roll(o, -1, 0) - np.roll(o, 1, 0)
            n = np.stack([n[:, 1], -n[:, 0]], 1) / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            A = np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1])
            q = o - n * (.014 if A > 0 else -.014)
            g = extrude(q, .038, 0).use('glow:#ffb040').brush(art)
        g.v = np.array([put(i, x, z, off + y) for x, y, z in g.v])
        m.add(g, bone)
        out.append(g)
    return out

def dyed(t, u, z, lit):
    """Dark translucent hide with the lamp behind it: lit = where it is cut through."""
    t.paint(t.ramp(t.noise(.5, 3, 1, on=(u, z, u * 0)), [(-.6, HIDE), (.6, '#7d1a3c')]))
    return t

def lamp(t, mask, z, a=AMBER, b='#ffe9b0'):
    t.paint(t.ramp(t.noise(.45, 9, 1), [(-.5, a), (.5, b)]), mask)

def body_art(i):
    def fn(t):
        u, z = t.x, t.z
        a, d, r = near(u, z)
        dyed(t, u, z, None)
        w = np.interp(a / TOT, [0, .10, .3, .55, .75, .9, 1], [.06, .12, .225, .30, .28, .225, .19])
        q = d / w                                          # -1 belly .. 1 back
        # rows of cut scales in the middle of the body, larger ones where it is thick
        s_ = .215
        row = np.clip((a % s_) / s_, 0, 1)
        for lo, hi, k0 in ((-.30, .16, 0), (.18, .64, .5)):
            v = (q - (lo + hi) / 2) / (hi - lo) * 2
            f = ((a / s_ + k0) % 1) - .5
            cres = np.maximum(t.soft((.42 - np.hypot(f * 1.05, v * .42)) * s_), 0) * (1 - t.soft((.40 - np.hypot((f - .20) * 1.1, v * .46)) * s_))
            lamp(t, cres, z, '#ffa23c', '#ffe08a')
        # belly: long slits; back: one clean gold seam
        f = np.abs(((a / .15) % 1) - .5) * .15
        belly = t.soft(-(q + .42)) * t.soft(q + .84)
        lamp(t, belly * t.soft(.036 - f), z)
        t.paint('#ffce6a', t.band(q * w, .70 * w, .016))
        t.paint(RED, t.soft(q - .80))
        t.paint('#ffce6a', t.band(q * w, -.35 * w, .012))
        if i == 3:
            pass
    return fn

PQ = spline([(p[0], p[1], 0) for p in PATH[::4]], 5)[:, :2]
PL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PQ, axis=0), axis=1))])
def near(u, z):
    """Place along the dragon, height over its middle line (positive towards the back), distance."""
    best, at, side = np.full(len(u), 9., np.float32), np.zeros(len(u), np.float32), np.zeros(len(u), np.float32)
    for k in range(len(PQ) - 1):
        a, e = PQ[k], PQ[k + 1] - PQ[k]
        n = np.hypot(*e)
        q = np.clip(((u - a[0]) * e[0] + (z - a[1]) * e[1]) / (n * n), 0, 1)
        x, y = u - a[0] - q * e[0], z - a[1] - q * e[1]
        d = np.hypot(x, y)
        c = d < best
        best, at, side = np.where(c, d, best), np.where(c, PL[k] + q * n, at), np.where(c, (y * e[0] - x * e[1]) / n, side)
    return at, side, best

# ---- body: six sheets, each a fold of the screen, with flames of the mane along the back
up = 'root'
for i in range(N - 1, -1, -1):
    a0, a1 = CUT[i], CUT[i + 1]
    m.bone(f's{i}', put(i, *way(a1)), put(i, *way(a0)), up)
    up = f's{i}'
for i in range(N):
    a0, a1 = CUT[i], CUT[i + 1]
    top, low = [], []
    n = 4 if i else 5
    for k in range(n * 4 + 1):
        a = a0 - (.045 if i else 0) + (a1 - a0 + (.045 if i else 0) + .03) * k / (n * 4)
        a = min(max(a, 0), TOT)
        p, d = way(a), along(a)
        nn = np.array([-d[1], d[0]])
        w = wide(a)
        q = (k % 4) / 4
        crest = (.105 * (w / .25) + .02) * (1 - q) ** 1.4 if k < n * 4 else 0
        tip = p + nn * (w * (.90 + 0) + crest) - d * crest * .9
        if not top or ((tip - top[-1]) @ d > .006 and near(np.array([tip[0]]), np.array([tip[1]]))[2][0] > w * .86):                # where the neck bends up, no point may lie behind the last
            top.append(tip)
        low.append(p - nn * w * .92)
    sheet(i, top + low[::-1], body_art(i), f's{i}', off=.022 * (1 if i % 2 else -1))

# ---- the tail plume
e = way(0); d = -along(0)
ang = math.atan2(d[1], d[0])
fl = [(0, .05), (.12, .13), (.20, .30), (.27, .13), (.40, .16), (.62, .34), (.52, .10), (.74, .02), (.50, -.05), (.44, -.16), (.30, -.08), (.16, -.12), (0, -.05)]
R2 = np.array([[math.cos(ang), math.sin(ang)], [-math.sin(ang), math.cos(ang)]])
tailp = np.array(fl) * .85 @ R2 + e
def flame_art(o, scale=1.):
    c = np.asarray(o).mean(0)
    def fn(t):
        dyed(t, t.x, t.z, None)
        x, y = (t.x - e[0]) * math.cos(ang) + (t.z - e[1]) * math.sin(ang), -(t.x - e[0]) * math.sin(ang) + (t.z - e[1]) * math.cos(ang)
        for pts in ([(.08, 0), (.30, .02), (.58, .0)], [(.12, .05), (.32, .10), (.50, .24)], [(.10, .07), (.17, .15), (.19, .23)], [(.12, -.04), (.28, -.05), (.42, -.12)]):
            q = t._way(x, y, np.array(pts, float), False, 6)
            lamp(t, t.soft(.030 * (1 - np.abs(q[1] * 2 - 1) ** 1.6 * .8) - q[0]), t.z, RED, AMBER)
    return fn
m.bone('tail', put(0, *e), put(0, *(e + d * .5)), 's0')
sheet(0, tailp, flame_art(tailp), 'tail', off=.03, res=4)

# ---- the head: profile with open jaw, horn, beard; the only place with a large light
H0 = way(TOT)
def hp(pts, k=HS):
    return np.array(pts, float) * k + H0
skull = hp([(-.16, -.10), (-.20, .10), (-.36, .28), (-.30, .32), (-.50, .52), (-.18, .40), (-.30, .74), (-.02, .42), (.05, .40), (.16, .43), (.26, .33), (.42, .30), (.52, .36), (.62, .30), (.62, .20), (.55, .13), (.50, .05), (.45, .13), (.38, .06), (.33, .12), (.24, .06), (.10, .02), (.02, -.10)])
jaw = hp([(-.06, .02), (.10, -.03), (.26, -.03), (.32, .06), (.36, -.03), (.44, .04), (.50, -.02), (.46, -.12), (.30, -.16), (.34, -.30), (.18, -.18), (.12, -.34), (.04, -.17), (-.08, -.12)])
def rel(t, k=HS):
    return (t.x - H0[0]) / k, (t.z - H0[1]) / k
def inside(t, x, y, pts):
    """How far inside a drawn outline, below 0 outside."""
    q = spline(np.vstack([pts, pts[:1]]), 5)
    d = t._way(x, y, q[:-1], True, 1)[0]
    k = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        k ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return np.where(k, d, -d)
def head_art(t):
    x, y = rel(t)
    dyed(t, t.x, t.z, None)
    cut = lambda pts, w, a=.8: t.soft((w * (1 - np.abs(t._way(x, y, np.array(pts, float), False, 6)[1] * 2 - 1) ** 2 * a) - t._way(x, y, np.array(pts, float), False, 6)[0]) * HS)
    lamp(t, cut([(-.10, .30), (-.18, .46), (-.25, .62)], .024), t.z, AMBER)                      # horn
    lamp(t, cut([(-.18, .27), (-.30, .36), (-.42, .46)], .022), t.z, RED, '#ff8a4a')
    lamp(t, cut([(-.12, .12), (-.20, .20), (-.30, .28)], .018), t.z, RED, '#ff8a4a')
    lamp(t, cut([(-.10, -.04), (-.02, .06), (-.03, .18), (-.10, .24)], .020), t.z)              # cheek
    lamp(t, cut([(.24, .17), (.36, .13), (.50, .16)], .016), t.z, RED, '#ff8a4a')               # lip
    lamp(t, cut([(.47, .25), (.53, .29), (.57, .24)], .018), t.z)                                # nostril
    lamp(t, cut([(.02, .37), (.14, .375), (.24, .30)], .016), t.z, AMBER)                        # brow
    lid = [(-.01, .185), (.05, .262), (.15, .285), (.285, .205), (.18, .175), (.08, .165)]                         # a long eye under a heavy brow
    e_ = inside(t, x, y, lid)
    t.paint('#ffce6a', t.soft(e_ + .040)).paint(INKY, t.soft(e_ + .026)).paint('#fff0c0', t.soft(e_ - .004))
    t.paint('#ff8a36', t.soft(np.minimum(e_ - .004, .048 - np.hypot(x - .150, y - .225))))
    t.paint(INKY, t.soft(np.minimum(e_ - .004, .040 - np.hypot((x - .150) * 2.6, y - .225))))
def jaw_art(t):
    x, y = rel(t)
    dyed(t, t.x, t.z, None)
    cut = lambda pts, w: t.soft((w * (1 - np.abs(t._way(x, y, np.array(pts, float), False, 6)[1] * 2 - 1) ** 2 * .8) - t._way(x, y, np.array(pts, float), False, 6)[0]) * HS)
    lamp(t, cut([(.0, -.05), (.18, -.085), (.42, -.07)], .020), t.z, RED, '#ff8a4a')
    lamp(t, cut([(.05, -.12), (.10, -.18), (.11, -.27)], .016), t.z)
    lamp(t, cut([(.22, -.13), (.27, -.18), (.31, -.25)], .016), t.z)
m.bone('neck', put(N, *H0), put(N, H0[0] - .02, H0[1] + .4), up_ := f's{N - 1}')
m.bones['head'] = m.bones.pop('neck')
m.bone('jaw', put(N, H0[0] + .02, H0[1] + .02), put(N, H0[0] + .4, H0[1] - .05), 'head')
sheet(N, skull, head_art, 'head', off=.0, res=3)
sheet(N, jaw, jaw_art, 'jaw', off=.034, res=3)
# whisker: one long ribbon of hide from the nose
wk = [put(N, H0[0] + u, H0[1] + z, o) for u, z, o in ((.62, .34, .0), (.86, .52, .05), (.98, .44, .10), (1.08, .52, .14), (1.14, .50, .16))]
m.add(tube(wk, [(.020, .020), (.018, .018), (.016, .016), (.012, .012), (.005, .005)], 8, 6, sharp=180).paint('#ffce6a').use('skin'), 'head')

# ---- four legs, two pieces each, riveted
def leg(name, i, a, side, fwd):
    w = wide(a)
    p, d = way(a), along(a)
    n = np.array([-d[1], d[0]])
    hip = p - n * w * .35
    q = (hip[1] - .13) / .57                               # the feet reach the floor wherever the body arches
    knee = hip + (-.10 * fwd - .06, -.30 * q)
    foot = knee + (.16, -.27 * q)
    off = side * .075
    thigh = [hip + (.02, .16), hip + (.14, .04), hip + (.10, -.12), knee + (.085, .02), knee + (.02, -.075), knee + (-.07, -.02), knee + (-.13, .12), hip + (-.16, -.08), hip + (-.13, .09)]
    shin = [knee + (-.07, .03), knee + (.0, .075), knee + (.075, .02), knee + (.10, -.12), foot + (.07, .06), foot + (.17, .085), foot + (.27, .02), foot + (.30, -.055), foot + (.20, -.02), foot + (.16, -.085), foot + (.10, -.02), foot + (.02, -.085), foot + (-.01, -.0),
            foot + (-.09, -.05), foot + (-.05, .07), knee + (-.02, -.14)]
    def art(c, k):
        def fn(t):
            dyed(t, t.x, t.z, None)
            x, y = t.x - c[0], t.z - c[1]
            if k == 0:
                r, th = np.hypot(x, y), np.arctan2(y, x)
                q = r - .035 - .012 * th
                lamp(t, np.maximum(t.soft(.013 - np.abs(((q / .052) % 1) - .5) * .052) * t.soft(.105 - r), 0), t.z, RED, AMBER)
            else:
                e_ = foot - knee
                s_ = (x * e_[0] + y * e_[1]) / (e_ @ e_)
                for z_ in (.28, .50, .72):
                    lamp(t, t.soft(.013 - np.abs(s_ - z_) * np.hypot(*e_)) * t.soft(.05 - np.abs(x * e_[1] - y * e_[0]) / np.hypot(*e_)), t.z)
                for u_, z_ in ((.20, .02), (.13, -.045), (.04, -.045)):
                    pass
                t.paint('#ffce6a', t.soft(.026 - np.hypot(t.x - foot[0] - .02, t.z - foot[1])))
        return fn
    m.bone('th_' + name, put(i, *hip, off), put(i, *knee, off), f's{i}')
    m.bone('sh_' + name, put(i, *knee, off), put(i, *foot, off), 'th_' + name)
    sheet(i, thigh, art(hip, 0), 'th_' + name, off, 3)
    sheet(i, shin, art(knee, 1), 'sh_' + name, off + side * .034, 2)
    for q in (hip, knee):
        m.add(knob((0, 0, 0), .034).scale(1, 1, 1).move(*put(i, *q, off + side * .035)).paint(GOLD).use('metal'), 'th_' + name)
    return hip, knee, foot, off
LG = {'fl': leg('fl', 4, CUT[4] + .22, 1, 1), 'fr': leg('fr', 4, CUT[4] + .06, -1, -1), 'bl': leg('bl', 2, CUT[2] + .10, 1, 1), 'br': leg('br', 1, CUT[1] + .50, -1, -1)}
WHERE = {'fl': 4, 'fr': 4, 'bl': 2, 'br': 1}
for i in range(1, N + 1):
    q = put(min(i, N - 1), *way(CUT[i] if i < N else TOT))
    m.add(ball(.040, 14, 8).scale(1, 1, 1).move(*q).paint(GOLD).use('metal'), f's{min(i, N - 1)}')

# ---- the bar above it, and the strings
bar0, bar1 = put(1, *way(CUT[1] + .35)) * (1, 1, 0) + (0, 0, 2.22), put(5, *way(CUT[5] + .2)) * (1, 1, 0) + (0, 0, 2.22)
mid = (bar0 + bar1) / 2
m.bone('cross', mid, mid + (0, 0, .15), 'root')
def barart(t):
    L = float(np.linalg.norm(bar1 - bar0))
    t.paint(WINE)
    k = S(np.abs(t.z - L / 2), L * .435, L * .438)
    t.paint(GOLD, k)
m.add(turned(bar0, bar1, [(0, 0), (.01, .036), (.05, .036), (.065, .021), (.5, .030), (.935, .021), (.95, .036), (.99, .036), (1, 0)], 12, 2).brush(barart), 'cross')
d3 = (bar1 - bar0) / np.linalg.norm(bar1 - bar0)
sd = np.cross(d3, (0, 0, 1))
yk = bar1 - d3 * .28
m.add(turned(yk - sd * .26, yk + sd * .26, [(0, 0), (.03, .033), (.14, .033), (.18, .019), (.82, .019), (.86, .033), (.97, .033), (1, 0)], 12, 2).brush(lambda t: t.paint(WINE).paint(GOLD, S(np.abs(t.z - .26), .17, .175))), 'cross')
m.add(ring(.062, .017, 22, 8).move(*(mid + (0, 0, .03))).paint(GOLD).use('metal'), 'cross')
m.solid('cross', .8, (1.2, 1.2, .06), mid, [bar0, bar1, yk + sd * .26, yk - sd * .26], .1, fixed=True)
MS = [.12, .3, .5, .55, .5, .45]
for i in range(N - 1, -1, -1):
    a, b = put(i, *way(CUT[i])), put(i, *way(CUT[i + 1]))
    c = (a + b) / 2
    w = wide((CUT[i] + CUT[i + 1]) / 2)
    m.solid(f's{i}', MS[i], (.3, np.linalg.norm(b - a), .36), c, [c + (0, 0, w), c - (0, 0, w), a, b], .0)
    if i < N - 1:
        m.link(f's{i}', f's{i + 1}', b, None, 42, 1.3)
m.bones['s5'] = (*m.bones['s5'][:2], 'root')
m.solid('tail', .06, (.1, .5, .4), None, [put(0, *(e + d * .6))], 0)
m.link('tail', 's0', put(0, *e), None, 40, .8)
hc = put(N, H0[0] + .1, H0[1] + .2)
m.solid('head', .45, (.2, .6, .5), hc, [put(N, *q) for q in (hp([(.60, .25)])[0], hp([(-.3, .7)])[0], hp([(-.15, -.1)])[0])], .12)
m.link('head', 's5', put(N, *H0), None, 45, 3.)
m.solid('jaw', .1, (.1, .4, .2), None, [put(N, *hp([(.46, -.12)])[0])], 0)
m.link('jaw', 'head', put(N, H0[0] + .02, H0[1] + .02), None, 32, 3.)
for n, (hip, knee, foot, off) in LG.items():
    i = WHERE[n]
    m.solid('th_' + n, .12, (.1, .2, .3), None, [put(i, *knee, off)], 0)
    m.solid('sh_' + n, .12, (.1, .2, .3), None, [put(i, *foot, off), put(i, *(foot + (.2, 0)), off)], 0)
    m.link('th_' + n, f's{i}', put(i, *hip, off), None, 45, 1.5)
    m.link('sh_' + n, 'th_' + n, put(i, *knee, off), None, 45, 1.5)
on = lambda k: bar0 + (bar1 - bar0) * k
def back(i, k):
    a = CUT[i] + (CUT[i + 1] - CUT[i]) * k
    p, d_ = way(a), along(a)
    return put(i, *(p + np.array([-d_[1], d_[0]]) * wide(a) * .86), .0)
m.thread('tail', 's0', back(0, .85), 'cross', on(.03), r=.013)
m.thread('mid', 's2', back(2, .9), 'cross', on(.42), r=.013)
m.thread('rear', 's1', back(1, .4), 'cross', on(.18), show=False)
m.thread('neck', 's4', back(4, .5), 'cross', on(.75), show=False)
m.thread('head.L', 'head', put(N, *hp([(.02, .40)])[0], .02), 'cross', yk - sd * .24, r=.013)
m.thread('head.R', 'head', put(N, *hp([(-.02, .40)])[0], -.02), 'cross', yk + sd * .24, r=.013)
m.thread('foot', 'sh_fl', put(4, *(LG['fl'][2] + (.02, 0)), LG['fl'][3]), 'cross', bar1 - d3 * .03, r=.013)

# ---- effects: its breath is a flock of cut-out flames of light that fly flat through the air; the curtain
m.bone('fx_b0', (-.5, -1.2, 1.5), (-.5, -1.2, 1.9), 'root')
fl0 = np.array([(0, .10), (.14, .16), (.24, .34), (.32, .16), (.52, .22), (.78, .04), (.52, -.06), (.44, -.24), (.28, -.12), (.10, -.14)])
def flame(k, c0, c1, turn=0):
    o = fl0 * k
    g = extrude(o, .02, 0, res=4).use('fx')
    g.v = g.v @ np.array([[0, 0, 0], [1, 0, 0], [0, 0, 1]], float).T if False else np.stack([g.v[:, 1], -g.v[:, 0], g.v[:, 2]], 1)
    x = -g.v[:, 1] / (.78 * k)
    g.col[:, :3] = mix(c0, c1, S(x, 0, .9))
    g.col[:, 3] = .92
    g.f = [q[::-1] for q in g.f]
    return g.rot(0, turn, 0)
FL = [(0., 0., 1.25, -35), (.24, .16, 1.0, 30), (-.26, -.12, 1.0, -70), (.12, -.30, .85, 65), (-.12, .30, .8, 5)]
HEADAT = put(N, *hp([(.55, .05)])[0])
for i, (x, z, k, tr) in enumerate(FL):
    p = HEADAT + (x * .3, 0, z * .3)
    m.bone(f'fx_f{i}', p, p + (0, 0, .3), 'root')
    m.add(flame(k * 1.05, RED, '#ffe08a', tr).move(*p), f'fx_f{i}')
m.bone('fx_ring', (0, -6.0, 1.3), (0, -6.0, 1.6), 'root')
m.add(ripple(.85, .22, AMBER, .7).rot(90, 0, 0).move(0, -6.0, 1.3), 'fx_ring')
drapes(m, 3.0, 2.1, -1.25, .05, n=5)
if 'fx_b0' in m.bones:
    del m.bones['fx_b0']

# ---- the lamp behind it throws the cut-outs on the floor: a coloured shadow that is always there
nu, nv = 64, 18
gu, gz = (q.ravel() for q in np.meshgrid(np.linspace(-1.9, 1.75, nu), np.linspace(.15, 2.1, nv), indexing='ij'))
a_, d_, _ = near(gu, gz)
inb = S(np.interp(a_ / TOT, [0, .3, .55, .8, 1], [.08, .225, .30, .27, .22]) + .05 - np.abs(d_), -.04, .10) * S(gu, -1.6, -1.3) * (1 - S(gu, .95, 1.15))
k_ = np.maximum(inb, S(.42 - np.hypot((gu - H0[0] - .12) * .85, gz - H0[1] - .18), -.05, .15))
th = math.radians(33)
xy = np.outer(gu, [-math.sin(th), -math.cos(th)]) + np.outer((gz - 1.15) * .85, [math.cos(th), -math.sin(th)])
fs = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
g = Geo(np.column_stack([xy, np.full(len(gu), .015)]), [q for q in fs if max(k_[list(q)]) > .01], np.column_stack([mix('#ff6a30', '#ffc860', .5 + .5 * np.sin(a_ * 15 + d_ * 6)), k_ * .50]), mat='fx', sharp=180)
m.bone('fx_floor', (0, 0, 0), (0, 0, .3), 'root')
m.add(g, 'fx_floor')
def floor_light(W):
    p = spot(W, 's3', m.bones['s3'][0]) - Vector(m.bones['s3'][0])
    return {'fx_floor': dict(loc=(p.x, p.y, 0), scale=1 if W['cross'][1].z > 1.2 else HIDDEN)}
m.hooks.append(floor_light)

m.stance({})
m.hang(220)
sway = {'cross': dict(loc={0: (0, 0, 0), 27: (.05, .0, .03), 54: (0, 0, 0), 81: (-.05, 0, .03), 108: (0, 0, 0)}, rot={0: (0, 0, 0), 27: (3, 3, 4), 54: (0, 0, 0), 81: (-3, -3, -4), 108: (0, 0, 0)})}
wag = {f's{i}': {0: (0, 0, 0), 27: (0, 0, 7 * (-1) ** i), 54: (0, 0, 0), 81: (0, 0, -7 * (-1) ** i), 108: (0, 0, 0)} for i in range(N - 1)}
m.act('idle', 108, move=sway, aim={**wag, 'jaw': {0: (0, 0, 0), 40: (0, 0, 0), 52: (0, 0, 0)}}, pull={'foot': {0: 0, 60: 0, 72: -.14, 84: -.12, 98: 0, 108: 0}}, loop=True)
def breath(f):
    out = {}
    for i, (x, z, k, tr) in enumerate(FL):
        t0, t1 = 25 + i * 1.5, 40 + i * 1.5
        if t0 < f < t1 + 7:
            q = (f - t0) / (t1 - t0)
            y = -(6.0 + HEADAT[1]) * min(q, 1.1200)
            sc = float(S(q, 0, .3) * (1 - S(f, t1, t1 + 7)))
            out[f'fx_f{i}'] = dict(loc=((x * 1.6 - HEADAT[0]) * min(q, 1), y, (z * 1.6 + 1.35 - HEADAT[2]) * min(q, 1) + .10 * math.sin(q * 9 + i)), scale=max(sc, HIDDEN), rot=(0, 40 * q, 0))
        else:
            out[f'fx_f{i}'] = dict(scale=HIDDEN)
    return out
m.act('attack', 74, move={'cross': dict(loc={0: (0, 0, 0), 12: (.10, .55, .34), 18: (.10, .60, .30), 27: (-.05, -.75, -.06), 38: (-.05, -.80, .0), 58: (0, -.05, .04), 68: (0, 0, 0)}, rot={0: (0, 0, 0), 12: (-20, 0, -16), 18: (-20, 0, -16), 27: (14, 0, 14), 38: (8, 0, 10), 56: (0, 0, 0)})},
      aim={'head': {0: (0, 0, 0), 14: (-28, 0, -8), 26: (16, 0, 10), 38: (12, 0, 8), 54: (0, 0, 0)}, 'jaw': {0: (0, 0, 0), 14: (-16, 0, 0), 24: (26, 0, 0), 38: (26, 0, 0), 50: (0, 0, 0)}, **{f's{i}': {0: (0, 0, 0), 14: (0, 0, 16 * (-1) ** i), 27: (0, 0, -12 * (-1) ** i), 50: (0, 0, 0)} for i in range(N - 1)}},
      grip={'head': {0: 1, 10: 5, 40: 5, 54: 1}, 'jaw': {0: 1, 10: 12, 44: 12, 56: 1}}, carry=('cross', {0: .35, 20: .6, 74: .8}), bones=breath, fx=[dict(bone='fx_ring', start=39, peak=46, hold=48, end=58)], hit=40)
m.act('defend', 66, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, .30, .16), 18: (0, .35, .0), 44: (0, .35, .0), 58: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-10, 0, 10), 44: (-10, 0, 10), 58: (0, 0, 0)})},
      aim={'head': {0: (0, 0, 0), 14: (22, 0, 0), 44: (22, 0, 0), 57: (0, 0, 0)}, **{f's{i}': {0: (0, 0, 0), 14: (0, 0, 20 * (-1) ** i), 44: (0, 0, 20 * (-1) ** i), 57: (0, 0, 0)} for i in range(N - 1)}}, pull={'foot': {0: 0, 14: -.2, 44: -.2, 56: 0}},
      carry=('cross', {0: .5}), bones=lambda f: draw_drapes(f, (6, 15), (44, 55)), guard=(15, 44))
SL = {'head.L': .55, 'head.R': .55, 'foot': 1., 'tail': .5, 'neck': .35, 'mid': .1, 'rear': .3}
m.act('summon', 70, move={'cross': dict(loc={0: (0, .3, 2.1), 22: (0, 0, .0), 28: (0, 0, -.12), 44: (0, 0, .10), 56: (0, 0, 0)}, rot={0: (0, 10, 24), 24: (0, -5, -6), 40: (0, 0, 0)})}, pull={k: {0: v, 30: v, 40 + 3 * i: -.05, 60: 0} for i, (k, v) in enumerate(SL.items())},
      grip={'*': {0: .08, 30: .08, 46: 1.6, 62: 1}}, limp=60)
m.act('hit', 40, move={'cross': dict(loc={0: (0, 0, 0), 5: (0, .34, .06), 14: (0, .16, -.10), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-14, 6, 8), 14: (6, -4, 0), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .05, 13: .05, 24: 2, 34: 1}},
      pull={k: {0: 0, 3: v * .5, 12: v * .5, 23: 0} for k, v in SL.items()}, push={'head': {0: (0, 0, 0), 1: (0, 50, 10), 4: (0, 0, 0)}}, carry=('cross', {0: .3}))
m.act('defeat', 84, move={'cross': dict(loc={0: (0, 0, 0), 10: (0, 0, .10), 30: (0, 0, .06)}, rot={0: (0, 0, 0), 10: (4, 6, 0), 30: (-3, -4, 0)})}, cut={'foot': 6, 'tail': 9, 'rear': 14, 'mid': 18, 'neck': 24, 'head.L': 24, 'head.R': 30}, free={'cross': 38},
      grip={'*': {0: 1, 8: .5, 24: .05, 40: 0}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.3, ao_tint=DEEP, card=dict(clip='idle', frame=20, yaw=42, pitch=6, zoom=1.05), soft=0)
