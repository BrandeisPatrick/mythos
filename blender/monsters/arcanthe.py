"""Arcanthe, Grimoire of Both Moons: one colossal book in flight and nothing else. The covers are its wings, the gilt corners have grown into talons, the back is a keel
with a ram, and between the two blocks of pages, where other books are glued, stands an open chasm of light. Loose leaves tear up out of it like flames. No face
(decks/magician.py)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from magician import *

m = Book('arcanthe', 'Arcanthe, Grimoire of Both Moons', attribute='DARK', type='Spellcaster', level=8, atk=2700, defense=2700, range='ranged', reach=6.4, role='ace', accent='#ffd98a',
         lore='When the library burned, the books saved each other: each one climbed into the next, until a single volume was left with all the others inside. It has been read twice, once by each moon, and it no longer waits for a third reader to open it.')
m.budget = 70000
V0_, V1_, V2_, V3_ = '#150c2e', '#2a1758', '#4a2a94', '#7448c0'             # a deeper violet than the small ones wear
W, H, T = 1.62, 1.34, .30                                                   # width of a cover, half its height, thickness of the pages on one side
HX, Z0 = .27, 1.55                                                          # hinge: half the width of the back; height of the flight
m.bone('fly', (0, 0, Z0), (0, 0, Z0 + .4), 'root')
m.bone('cov.L', (HX, 0, Z0), (HX + 1, 0, Z0), 'fly'); m.bone('cov.R', (-HX, 0, Z0), (-HX - 1, 0, Z0), 'fly')
N = 4                                                                       # loose leaves on each side
RX = [.13, .17, .21, .25]
LEN = [1.14, 1.38, 1.50, 1.46]
ANG0 = [88, 84, 77, 66]                                                   # they leave the chasm steeply
ANG1 = [72, 56, 44, 34]                                                   # and bend outwards


def path_(i, v):
    """The way of leaf i from the chasm to its fore edge (x, z), v 0..1."""
    q = np.linspace(0, 1, 60); a = np.radians(ANG0[i] + (ANG1[i] - ANG0[i]) * q ** 1.15 + 16 * sin(q * 2 * pi) * (i % 2 - .4))
    X = np.stack([np.concatenate([[0], np.cumsum(cos(a[1:]) / 59)]), np.concatenate([[0], np.cumsum(sin(a[1:]) / 59)])], 1) * LEN[i]
    return RX[i] + np.interp(v, q, X[:, 0]), Z0 + .02 + np.interp(v, q, X[:, 1])


LB = []
for i in range(N):
    for s, q in (('.L', 1), ('.R', -1)):
        pt = [A(q * path_(i, v)[0], .10 + .30 * v, path_(i, v)[1]) for v in (0, .36, .68, 1)]
        LB.append(m.chain(f'lf{i}{s[1]}_', pt, 'fly'))


# ---------------------------------------------------------------- paint
def cover(t):
    """The outside: night leather, a wide gilt frame, a ring of the heavens round the sign of the house. Seen from below and behind."""
    q = np.sign(np.median(t.wx)); u, v = (np.abs(t.wx) - HX - W / 2), t.wy
    w, h = W / 2, H
    out = smoothstep(-t.n[:, 2], .2, .6)
    t.paint(t.ramp(np.hypot(u / w, v / h), [(0, V3_), (.55, V2_), (1.0, V1_), (1.4, V0_)])).shade(.5, t.hollow, V0_)
    e = np.minimum(w - np.abs(u), h - np.abs(v))
    rule_frame(t, u, v, w, h, .12, out, .040)
    t.paint(V0_, t.soft(e - .24) * out * .35); gilt(t, t.band(e, .24, .018) * out)
    chart(t, u, v, .62, out, A1, 4 + int(q), 13, 1.0)
    t.paint(t.ramp(np.hypot(u, v), [(0, V1_), (.33, V0_)]), t.soft(.33 - np.hypot(u, v)) * out)
    star_sign(t, u, v, .44, out)
    for a in (1, -1):                                                        # half moons above and below the ring
        d = np.maximum(np.hypot(u, v - a * .93) - .20, .175 - np.hypot(u + .075 * q, v - a * .93))
        gilt(t, t.soft(-d) * out, .008)
    gilt(t, t.soft(.030 - e) * (1 - out))
    inside = smoothstep(t.n[:, 2], .2, .6)                                   # the margin round the pages: night with one gilt line
    t.paint(t.ramp(e, [(0, V3_), (.25, V1_)]), inside); gilt(t, t.band(e, .085, .034) * inside)


def block_(t):
    """Pages: a night with its moon on the left, a day with its sun on the right; print, a wheel, a big initial; the cut edges fine and warm."""
    q = np.sign(np.median(t.wx)); x = np.abs(t.wx) - HX; y = t.wy; top = smoothstep(t.n[:, 2], .25, .6)
    leaf_(t, .75 + .25 * smoothstep(x, .1, .5))
    e = np.minimum(np.minimum(x - .10, W - .27 - x), H - .21 - np.abs(y))
    u, v = x - .74, y
    r = np.hypot(u, v); th = np.arctan2(v, u)
    print_ = top * t.soft(e - .10) * t.soft(r - .62)
    script(t, u, v, print_, .105, .78, 3 + int(q))
    gilt(t, t.band(e, .055, .020) * top); gilt(t, t.band(e, .022, .009) * top)
    rays = np.abs(((th / (pi / 12)) % 1) - .5) * 2
    if q > 0:                                                                # night
        t.paint(t.ramp(r, [(0, V2_), (.35, V1_), (.60, V0_)]), t.soft(.60 - r) * top)
        chart(t, u, v, .58, top * t.soft(.60 - r), A1, 8, 13, .9)
        mn = np.maximum(r - .30, .255 - np.hypot(u - .12, v - .04))
        t.paint(t.ramp(v, [(-.3, A1), (.3, A2)]), t.soft(-mn) * top).raise_(.010, t.soft(-mn) * top)
    else:                                                                    # day
        t.paint(t.ramp(r, [(0, C2), (.6, '#e9c98a')]), t.soft(.60 - r) * top)
        gilt(t, t.band(r, .585, .030) * top); gilt(t, t.band(r, .53, .010) * top)
        R = .25 + .24 * np.where((np.floor(th / (pi / 12)).astype(int) % 2) == 0, 1, .62) * (1 - rays) ** 1.1
        gilt(t, t.soft(R - r) * top, .010); t.paint(D2, t.band(r, .235, .016) * top)
        t.paint(t.ramp(r, [(0, A2), (.22, A1)]), t.soft(.22 - r) * top)
    for a, b in ((-.40, .86), (.38, -.86)):
        initial(t, u, v, a, b, .30, top, R1 if a * q < 0 else D2)
    side = 1 - top
    edges(t, t.wz, side, .034)
    glow_ = smoothstep(x, .34, .0)                                           # the light of the chasm on the inner margin
    t.paint(t.ramp(x, [(0, '#fff3c0'), (.12, '#ffd070'), (.34, C1)]), glow_ * .9)


def spine_(t):
    a = np.arctan2(t.wx, -(t.wz - Z0)); y = t.wy
    t.paint(t.ramp(np.abs(a), [(0, V3_), (.8, V2_), (1.6, V1_)])).shade(.5, t.hollow, V0_)
    for b in (-.92, -.46, 0, .46, .92):
        gilt(t, t.band(y, b, .15), .010); t.paint(V1_, t.band(y, b, .045))
    for b in (-.69, -.23, .23, .69):
        star_sign(t, a * .30, y - b, .13, 1.0)


def leafp(i, q):
    def fn(t):
        """A loose leaf: inside print within a gilt rule, outside the night as a chart; the fore edge has caught the light."""
        u, v = t.x, t.z / LEN[i]; L = LEN[i]
        night = (q * t.n[:, 0] - t.n[:, 2]) > 0
        w = 1.0 * ~night
        leaf_(t, .55 + .45 * v)
        script(t, u, -t.z, w * t.soft(.80 - np.abs(u)) * t.soft((v - .24) * L) * t.soft((.82 - v) * L) * t.soft(np.hypot(u, t.z - .54 * L) - .46), .088, .70, 11 + i)
        chart(t, u, t.z - .54 * L, .40, w, D2, 30 + i, 10, .95); star_sign(t, u, t.z - .54 * L, .24, w)       # one great wheel on every leaf
        t.paint(t.ramp(v, [(0, V3_), (.45, V2_), (1, V0_)]), 1.0 * night)
        chart(t, u, t.z - .56 * L, .44, 1.0 * night, A1, 20 + i, 11, 1.0)
        star_sign(t, u, t.z - .56 * L, .20, 1.0 * night)
        gilt(t, t.band(np.abs(u), .95, .030) * (v > .06)); gilt(t, t.band((1 - v) * L, .15, .030) * (np.abs(u) < .96))
        t.paint(t.ramp(v, [(.90, '#f3b85a'), (1, A2)]), smoothstep(v, .91, .97) * .9)
        t.paint(t.ramp(v, [(0, '#fff3c0'), (.20, '#ffd980'), (.46, '#f0b050')]), smoothstep(v, .46, .06) * .95)
    return fn


def goldp(t):
    k = np.clip(t.z / max(np.percentile(t.z, 99), 1e-3), 0, 1)
    t.paint(t.ramp(k, [(0, '#94521a'), (.35, '#d28c30'), (.70, '#f0b04a'), (1, '#ffe6a4')])).shade(.6, t.hollow, '#4a1c14')
    a = np.arctan2(t.y, t.x); y = (k * 5 + .5 * np.abs(((a / (pi / 3)) % 1) - .5) * 2) % 1      # old gold, cut with chevrons that fade towards the point
    f = smoothstep(k, .72, .40) * smoothstep(k, .03, .10)
    t.paint('#4a2410', smoothstep(np.abs(y - .5), .09, .03) * f * .8).raise_(-.010, smoothstep(np.abs(y - .5), .09, .03) * f)
    t.paint('#ffd98a', smoothstep(np.abs(y - .36), .05, .01) * f * .5)


# ---------------------------------------------------------------- covers, pages, back
def half(q):
    b = 'cov.L' if q > 0 else 'cov.R'
    g = block((W, 2 * H, .115), bevel=.032, seg=3).use('bone'); g.sharp = 180
    m.add(g.move(q * (HX + W / 2), 0, Z0 - .035).brush(cover), b)
    s = np.linspace(0, 1, 26); w = W - .26                                    # a block of pages that falls away into the chasm and thins to the fore edge
    top = T * (1 - .62 * (1 - smoothstep(s, 0, .22)) ** 1.6) * (1 + .10 * sin(pi * s)) * (1 - .22 * s ** 3)
    y = np.linspace(-1, 1, 11) * (H - .20)
    X = q * (HX + .01 + s * w)
    P = np.stack(np.broadcast_arrays(X[None], y[:, None], (Z0 + .02 + top)[None]), -1); B = np.stack(np.broadcast_arrays(X[None], y[:, None], np.full((1, 26), Z0 + .015)), -1)
    g = sheet(P, B, False, None, 40, 'cloth'); g.p0 = g.v.copy()
    m.add(g.brush(block_), b)
    for f in (1, -1):                                                        # the corners: gilt shoes that run out into talons, the front pair like claws, the back pair like horns
        c = A(q * (HX + W), f * H, Z0 - .03)
        P = np.array([c + A(-q * .50, 0, 0), c + A(-q * .20, f * .05, -.01), c + A(q * .10, f * .13, .0), c + A(q * .30, f * .42 - .04, .06), c + A(q * .34 if f < 0 else q * .52, f * .86, .20)])
        g = tube(P, [(.040, .080), (.080, .098), (.110, .092), (.062, .050), (.003, .003)], 18, 7, sharp=180)
        m.add(g.use('metal').brush(goldp), b)
        P = np.array([c + A(0, -f * .50, 0), c + A(q * .03, -f * .20, -.01), c + A(q * .02, f * .02, 0)])
        m.add(tube(P, [(.045, .080), (.08, .095), (.09, .09)], 16, 6, sharp=180).use('metal').brush(goldp), b)

half(1); half(-1)
a = np.linspace(-pi / 2 - .05, pi / 2 + .05, 25); y = np.linspace(-H - .02, H + .02, 41)
bump = lambda y: sum(np.exp(-((y - b) / .075) ** 4) for b in (-.92, -.46, 0, .46, .92)) * .045


def shell(r, k=1):
    R = r + bump(y)[:, None] * k
    return np.stack(np.broadcast_arrays(R * 1.0 * sin(a)[None], y[:, None], Z0 + .02 - .92 * R * cos(a)[None]), -1)


g = sheet(shell(.345), shell(.245, 0), False, None, 180, 'bone'); g.p0 = g.v.copy()
m.add(g.brush(spine_), 'fly')
for f, L in ((1, 1.0),):                                                     # the rudder behind
    P = np.array([(0, f * (H - .12), Z0 - .13), (0, f * (H + .10), Z0 - .13), (0, f * (H + .10 + L * .45), Z0 - .12 + .02 * f), (0, f * (H + .10 + L), Z0 - .06 + .12 * (f > 0))])
    m.add(tube(P, [(.33, .20), (.27, .175), (.12, .10), (.004, .004)], 24, 8, sharp=180).use('metal').brush(goldp), 'fly')
# in front the back of the book runs on as a neck and lifts a dragon's head: the creature that reads itself
NP = np.array([(0, -(H - .14), Z0 - .13), (0, -(H + .22), Z0 - .15), (0, -(H + .56), Z0 + .02), (0, -(H + .66), Z0 + .48), (0, -(H + .62), Z0 + .96), (0, -(H + .80), Z0 + 1.32)])
nk = m.chain('neck', [NP[1], NP[3], NP[5]], 'fly')
HD = NP[5] + A(0, -.06, .06); m.bone('head', HD, HD + A(0, -.5, -.08), nk[-1])


def neckp(t):
    L = t.z.max(); a = np.arctan2(t.wx, 1e-3 + np.where(t.n[:, 1] < 0, 1, -1) * .12)
    t.paint(t.ramp(t.z / L, [(0, V1_), (.4, V2_), (1, V3_)])).shade(.5, t.hollow, V0_)
    front = smoothstep(-t.n[:, 1] * .8 - t.n[:, 2] * .6, .30, .55)           # the throat: gilt edges of leaves, one above the other
    t.paint(t.ramp((t.z / .115) % 1, [(0, C1), (.75, C2), (1, C0)]), front)
    for b in (.30, .66, 1.02, 1.38, 1.74):                                         # the raised bands of the binding
        gilt(t, t.band(t.z, b, .070) * (1 - front), .012)
    gilt(t, t.band(front, .5, .30))


m.add(tube(NP, [(.33, .20), (.27, .21), (.215, .21), (.175, .185), (.150, .165), (.150, .150)], 26, 8, up=(1, 0, 0), sharp=180).use('bone').surface('smooth').brush(neckp), bones=['fly'] + nk, power=5)
BIG = 1.38
q = lambda x, y, z: HD + A(x, y, z) * BIG
kb = lambda a: tuple(np.array(a) * BIG)
sk_ = fuse([ball(kb((.20, .27, .175)), 26, 16).move(*q(0, -.02, .02)), tube([q(0, -.10, .01), q(0, -.36, -.03), q(0, -.62, -.10), q(0, -.80, -.19)], [kb(a) for a in ((.185, .150), (.140, .115), (.105, .085), (.045, .050))], 20, 6, up=(1, 0, 0)),
            ball(kb((.075, .17, .060)), 14, 9).move(*q(.120, -.17, .095)), ball(kb((.075, .17, .060)), 14, 9).move(*q(-.120, -.17, .095))], .020, 6, 4200)


def skullp(t):
    x, y, z = np.abs(t.wx) / BIG, (t.wy - HD[1]) / BIG, (t.wz - HD[2]) / BIG
    t.paint(t.ramp(z, [(-.25, V1_), (.0, V2_), (.18, V3_)])).shade(.5, t.hollow, V0_)
    e = np.maximum(t.soft(.030 - x) * (t.n[:, 2] > .1), t.soft(-y - .66, .02))      # a gilt ridge down the nose, a gilt beak
    gilt(t, e, .010)
    ml = z + .085 + .19 * np.clip((-y - .10) / .60, 0, 1) ** 1.2
    t.paint(V0_, t.soft(.013 - np.abs(ml)) * (y < -.10) * (np.abs(t.n[:, 0]) > .2))      # the line of the mouth, gilt under it
    gilt(t, t.band(ml + .035, 0, .018) * (y < -.08) * (np.abs(t.n[:, 0]) > .2))


m.add(sk_.paint('#ffffff').use('bone').surface('smooth').brush(skullp), 'head')
for sx in (1, -1):
    ho = tube([q(sx * .10, .06, .10), q(sx * .19, .26, .22), q(sx * .27, .52, .30), q(sx * .30, .80, .50)], [kb(a) for a in ((.075, .075), (.070, .066), (.048, .046), (.003, .003))], 16, 7, sharp=180)
    m.add(ho.use('metal').brush(goldp), 'head')
    m.add(tube([q(sx * .150, -.02, -.04), q(sx * .25, .13, -.05), q(sx * .32, .32, .0)], [kb(a) for a in ((.055, .070), (.045, .055), (.003, .003))], 14, 6, sharp=180).use('metal').brush(goldp), 'head')
    ey = ball(kb((.028, .085, .030)), 16, 10).rot(-14, 0, sx * 14).move(*q(sx * .150, -.235, .030))      # a slit of the same light that stands in the chasm
    m.add(ey.paint('#ffe79a').use('glow:#ffd27a'), 'head')
g = block((.40, 2 * H - .10, .05), bevel=.02, seg=2).move(0, 0, Z0 - .02).use('glow:#ffd27a')      # the light in the chasm
m.add(g.brush(lambda t: t.paint(t.ramp(np.abs(t.wx) + .10 * np.abs(t.wy), [(0, '#fff6d0'), (.10, '#ffdf90'), (.26, '#f0a040')]))), 'fly')
RAY = np.array([(0, -.10, Z0 - .02), (0, -.04, Z0 + .28), (0, .10, Z0 + .78), (0, .46, Z0 + 1.42)])                  # one flame of light, as long as the chasm
m.add(tube(RAY, [(1.08, .10), (.90, .115), (.46, .075), (.004, .004)], 20, 8, up=(1, 0, 0), sharp=180).use('glow:#fff0b8').brush(lambda t: t.paint(t.ramp(t.z, [(0, '#fffbe6'), (.7, '#ffe79a'), (1.45, '#ffb84a')]))), 'fly')

# ---------------------------------------------------------------- the loose leaves
for i in range(N):
    for k, q in enumerate((1, -1)):
        nu, nv = 25, 22

        def fn(u, v, i=i, q=q):
            x, z = path_(i, v)
            hy = 1.13 - .10 * v ** 2 + .05 * (np.abs(u) ** 6) * v               # the wind drives them back and draws the rear corner out
            y = u * hy + .10 * v + .52 * v ** 2.2 * (.55 + .45 * u) - .06 * i * 0
            rip = .035 * sin(3.2 * u + 1.3 * i + 4 * v) * v
            lift = .20 * v ** 2 * u * (1 if i > 2 else .5)
            return np.stack([q * (x + rip), y, z + lift + rip * .5], -1)
        g = cloth(fn, nu, nv, .016, (2 * 1.13, LEN[i]))
        c = LB[2 * i + k]
        m.add(chain_w(m, g, c, g.V * 3).brush(leafp(i, q)), None)

# ---------------------------------------------------------------- a ribbon that trails from the back
P = spline(np.array([(.10, H - .10, Z0 - .05), (.16, H + .34, Z0 - .12), (.02, H + .85, Z0 - .40), (.20, H + 1.30, Z0 - .50), (.08, H + 1.78, Z0 - .82)]), 7)
rb = m.chain('rib', [P[k] for k in (0, 7, 14, 21, 28)], 'fly')
g = sweep(P, A(.15, .3, 1), .125, .010, 0, 10).use('cloth')


def ribbon(t):
    L = t.z.max(); t.paint(t.ramp(t.z / L, [(0, '#7a1a34'), (.3, R1), (1, '#e0485a')])); gilt(t, t.band(np.abs(t.x), .098, .018))
    for a in (.55, 1.05, 1.55):
        star_sign(t, t.x, t.z - a, .075)
    gilt(t, t.soft(t.z - L + .10))


m.add(chain_w(m, g, rb, g.t * 4).brush(ribbon))

# ---------------------------------------------------------------- effects
HIT = 40
C_ = A(0, -1.4, 2.5)
LV = [fx_leaf(m, f'fx_leaf{i}', C_, .38, 1.4) for i in range(7)]
END = A(0, -6.1, 1.4)
fx_moonball(m, 'fx_moon0', (0, 0, 0), .46, '#c98f3c', '#fff2c4'); fx_moonball(m, 'fx_moon1', (0, 0, 0), .46, '#1c0f3c', '#8a5ce6')
fx_solid(m, 'fx_rim', (0, 0, 0), ring(.60, .055, 40, 6).rot(-32, 0, 0), '#ffce5e', '#fff4c8')
fx_ring(m, 'fx_sky0', A(0, -1.2, 2.55), A(0, -1, .25), 1.55, .12, (A2, D2), .75)
fx_star(m, 'fx_ward', A(0, -1.55, 1.85), A(0, -1, .15), 1.6, .75)
fx_ring(m, 'fx_pool', (0, 0, .05), UP, 1.95, .24, (A2, D2), .7)

# ---------------------------------------------------------------- moves
OPEN, TILT = 27, 11                                                         # it lies back almost level: from behind one looks onto its pages, not along their edge


def P_(open_=OPEN, tilt=TILT, bank=0, yaw=0, y=0, z=0, fan=0, wild=0, scale=None):
    """open_: how far the covers stand up from flat (90 = shut). fan > 0 presses the loose leaves outwards, < 0 gathers them upright."""
    p = {'fly': dict(rot=(tilt, bank, yaw), loc=(0, y, z)), 'cov.L': (0, -open_, 0), 'cov.R': (0, open_, 0)}
    if scale:
        p['fly']['scale'] = (scale,) * 3
    up_ = max(0, tilt - TILT)                                                # when the book stands up, the neck bends back and the head goes on looking at the enemy
    p[nk[0]] = (-up_ * .45, 0, -yaw * .34); p[nk[1]] = (-up_ * .40, 0, -yaw * .34); p['head'] = (0, 0, -yaw * .22)      # and it looks round the shut book at him
    for i in range(N):
        for k, q in enumerate((1, -1)):
            c = LB[2 * i + k]; a = fan * (.35 + .16 * i)
            shut = max(0, open_ - 40) / 48
            r0 = q * (a - shut * (90 - ANG0[i]) * .9)
            p[c[0]] = (wild * .25, r0, 0); p[c[1]] = (wild * .5, r0 * .5 - q * shut * (ANG0[i] - ANG1[i]) * .42, 0); p[c[2]] = (wild, r0 * .4 - q * shut * (ANG0[i] - ANG1[i]) * .42, 0)
    return p


m.stance(P_())


def rel(**k):
    """Keys lie on top of the stance."""
    a, b = P_(**k), P_()
    out = {}
    for n, v in a.items():
        w = b[n]
        if isinstance(v, dict):
            out[n] = {kk: tuple(np.subtract(vv, w[kk])) if kk in w else vv for kk, vv in v.items()}
        else:
            out[n] = tuple(np.subtract(v, w))
    return out


SOFT = [dict(bones=nk, w=.22, gain=.25, amp=1.6, phase=.8, most=7)] + [dict(bones=c, w=.30, gain=.45, amp=2.4, phase=i * .55, most=9) for i, c in enumerate(LB)] + [dict(bones=rb, w=.34, gain=.8, amp=5, phase=.4, most=40)]
m.move('idle', 96, {0: rel(), 24: rel(bank=4, z=.07, open_=OPEN + 7, fan=-3, wild=5), 48: rel(z=.14, open_=OPEN - 8, tilt=TILT - 3, fan=11, wild=-3), 72: rel(bank=-4, z=.07, open_=OPEN + 1, fan=3, wild=-6), 96: rel()}, None, SOFT, loop=True, step=3)
# it stands up open, its two moons rise from the chasm and go round it, one flies left, one right; where they meet, the book is shut
K = {0: rel(), 7: rel(open_=20, tilt=26, z=-.12, y=.06, fan=6), 14: rel(open_=50, tilt=60, z=.22, y=.10, fan=-2, wild=5), 21: rel(open_=44, tilt=66, z=.38, y=.12, fan=2, wild=-4), 27: rel(open_=36, tilt=62, z=.44, y=.20, fan=6, wild=4), 32: rel(open_=24, tilt=54, z=.46, y=.34, fan=12, wild=8), 36: rel(open_=22, tilt=70, z=.40, y=.05, fan=10, wild=-12),
     38: rel(open_=56, tilt=78, z=.36, y=-.20, fan=-2, wild=-10), HIT: rel(open_=88, tilt=82, z=.32, y=-.42, fan=-8), 43: rel(open_=86, tilt=80, z=.30, y=-.30, fan=-8), 50: rel(open_=42, tilt=62, z=.28, y=.02, fan=4, wild=4), 58: rel(open_=34, tilt=56, z=.26, y=.06, fan=6, wild=-4), 62: rel(open_=50, tilt=46, z=.12, y=.08, fan=-2, wild=4), 70: rel(open_=OPEN - 4, tilt=TILT, z=-.04), 78: rel()}
CH = A(0, -.55, 2.05)                                                        # in the chasm
for q, n in ((-1, 'fx_moon0'), (1, 'fx_moon1')):
    def at(f, q=q):
        if f <= 32:                                                          # out of the pages, once round behind the book
            k = smoothstep(f, 14, 20); a = radians_(270) * (max(0, f - 15) / 17) ** 1.15
            return CH + (A(q * 2.15 * sin(a), -2.05 * cos(a) + .55, .30 + .55 * sin(a / 2) ** 2) - A(0, 0, 0)) * k
        if f <= HIT:
            k = (f - 32) / (HIT - 32); s0 = at(32)
            return A(s0[0] * cos(k * pi / 2) ** .75, s0[1] + (END[1] - s0[1]) * k ** 1.1, s0[2] + (END[2] - s0[2]) * k + .25 * sin(pi * k))
        if f <= HIT + 4:
            return END
        k = float(smoothstep(f, HIT + 4, 60))                                # and home between the covers
        return END + (CH - END) * k + A(q * .62 * sin(pi * k) ** .7, 0, -.35 * sin(pi * k))
    size = lambda f, q=q: min(1, .12 + (f - 14) * .16) if f < HIT else ((1.25, 1.5, 1.5, 1.4, 1.25)[f - HIT] * (1.05 if q > 0 else .92) if f < HIT + 5 else 1.0 if f < 54 else max(.05, (61 - f) / 7))
    way(K, n, 14, 60, at, size, lambda f, q=q: (-14 * (f - 14), 0, 0))
way(K, 'fx_rim', HIT, HIT + 9, lambda f: END, lambda f: (1.1, 1.55, 1.75, 1.80, 1.75, 1.6, 1.35, 1.0, .6, .2)[f - HIT])
m.move('attack', 78, K, None, SOFT, step=1, hit=HIT)
SH = lambda r=0: rel(open_=87, tilt=0, yaw=82, y=.10 + r * .012, z=-.36, bank=0)             # shut: a wall of board and gilt, turned to the enemy
K = {0: rel(), 6: rel(open_=OPEN - 8, z=.08), 15: SH(), 28: SH(), 32: SH(8), 40: SH(), 49: SH(), 60: rel(open_=48, tilt=22, yaw=30, z=-.08), 72: rel()}
show(K, 'fx_ward', (12, .3, (0, .3, 0)), (18, 1.0), (28, .97), (32, 1.08), (40, 1.0), (49, 1.0), (56, 0)); show(K, 'fx_pool', (9, .3), (17, 1.0), (49, 1.04), (58, 0))
m.move('defend', 72, K, None, SOFT, guard=(15, 49))
K = {0: rel(open_=88, tilt=0, yaw=80, z=4.6), 13: rel(open_=88, tilt=0, yaw=80, z=.05), 17: rel(open_=88, tilt=0, yaw=78, z=-.42), 28: rel(open_=86, tilt=6, yaw=62, z=.18), 42: rel(open_=2, tilt=TILT + 10, z=.42, fan=24), 54: rel(open_=OPEN - 8, tilt=TILT + 3, z=.18, fan=8), 74: rel()}
show(K, 'fx_pool', (13, .3), (22, 1.0), (34, 1.15), (42, 0)); show(K, 'fx_sky0', (34, .2, (0, 1.0, .3)), (44, 1.15, (0, .9, .5)), (56, 1.2, (0, .9, .5)), (63, 0, (0, .9, .5)))
for i, n in enumerate(LV):
    b = 2 * pi * i / 7; o = A(1.6 * cos(b), 1.3 + .9 * sin(b), -.9)
    show(K, n, (34 + i, .3, (0, 1.4, -.8), (0, 0, 0)), (44 + i, .9, tuple(o + UP * .8), (70, 60 * i, 0)), (56 + i, .8, tuple(o * [1.2, 1, 1] + UP * 1.5), (80, 60 * i + 120, 0)), (63 + i, 0, tuple(o * [1.3, 1, 1] + UP * 1.9), (80, 60 * i + 180, 0)))
m.move('summon', 74, K, None, SOFT)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=32, pitch=4, zoom=1.0), ao_tint='#2c1a55', soft=1)
