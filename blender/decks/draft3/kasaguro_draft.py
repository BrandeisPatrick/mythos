"""Two drafts of Kasaguro, stills only: a = the open umbrella as a red sun of twelve swords, b = the closed umbrella as the scabbard of one long blade.
    python blender/decks/draft3/kasaguro_draft.py a|b        -> build/draft3/<a|b>/kasaguro_art.png"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from yokai import *

W_ = 'b' if 'b' in sys.argv[1:2] else 'a'
m = Yokai('kasaguro', 'Kasaguro, Blade in the Rain', attribute='WATER', type='Warrior', level=4, atk=1800, defense=1000, range='melee', reach=3.2, role='small', accent='#9fe0ff', lore='-')
m.budget = 60000
m.bone('b', (0, 0, .5), (0, 0, 1.0), 'root')
S0, S1, S2 = '#141226', '#4b3d3c', '#b2935f'                                # straw
STEEL = '#eef3ff'


def straw(L, seed=0, c=(S0, S1, S2), at=None):
    """Bundles of straw that hang down: t.x = angle, t.z = metres from the upper edge."""
    def fn(t):
        a, z = t.x, t.z
        if at is not None: a = np.arctan2(t.wx - at[0], -(t.wy - at[1]))          # closed layers: the angle from the place in space, no seam
        u, w = np.sin(a) * .45, np.cos(a) * .45
        n = t.noise(.035, seed, 2, on=(u, w, z), stretch=(1, 1, 12)); n2 = t.noise(.10, seed + 4, 1, on=(u, w, z), stretch=(1, 1, 7))
        t.paint(t.ramp(np.clip(z / L + .22 * n2, 0, 1), [(0, c[0]), (.40, c[1]), (.88, c[2]), (1, c[1])])).shade(.55, t.hollow, INK)
        t.shade(.55, smoothstep(n, .10, .55), c[0]).light(.25, smoothstep(-n, .3, .8), P2).raise_(.012, smoothstep(-n, -.1, .7))
        t.paint(INK, (t.y > .5) * .9)
    return fn


def cloak(rows, wind, seed, tip=.16, n=88, thick=.02, at=(0, 0), open_=0.0):
    """A layer of the rain cloak. rows = (radius x, radius y, height); wind(q) = how far it is blown towards +x; its lower edge is torn into points."""
    a = np.linspace(open_, 2 * pi - open_, n) if open_ else np.linspace(0, 2 * pi, n, endpoint=False); rn = np.random.default_rng(seed); j = rn.uniform(.35, 1.0, n) * np.where(np.arange(n) % 3 == 0, 1.0, .35)
    q = np.linspace(0, 1, 14); K = np.linspace(0, 1, len(rows)); rx, ry, z = (np.interp(q, K, [r[i] for r in rows]) for i in range(3))

    def lay(o):
        R = []
        for i, k in enumerate(q):
            f = 1 + .05 * k * np.sin(a * 9 + seed) + .03 * k * np.sin(a * 17 + 2 * seed)
            x = (rx[i] * f - o) * sin(a); y = -(ry[i] * f - o) * cos(a)
            blow = wind(k) * (.55 + .45 * sin(a)); lift = .28 * wind(k) * np.clip(sin(a), 0, 1) ** 1.5
            R.append(np.stack([at[0] + x + blow, at[1] + y + .10 * wind(k), z[i] + lift - tip * j * smoothstep(k, .80, 1.0)], 1))
        return np.array(R)
    L = rows[0][2] - rows[-1][2] + tip
    uv = np.stack(np.broadcast_arrays(a[None], (rows[0][2] - z)[:, None] + tip * j[None] * smoothstep(q, .8, 1.0)[:, None]), -1)
    if not open_:
        g = sheet(lay(0), lay(thick), True); g.p0 = np.vstack([np.stack([uv[..., 0].ravel(), np.full(uv[..., 0].size, float(k)), uv[..., 1].ravel()], 1) for k in (0, 1)])
    else:
        g = sheet(lay(0), lay(thick), False, uv)
    return g.use('cloth').brush(straw(L, seed, at=None if open_ else at))


def hat(at, R, tilt, crest_=True):
    g = turned([(0, .56 * R), (.06 * R, .545 * R), (.30 * R, .40 * R), (.66 * R, .17 * R), (R, -.02 * R), (R, -.05 * R), (.62 * R, .10 * R), (.30 * R, .20 * R), (0, .22 * R)], 56, 2, 'bone'); g.p0 = g.v.copy()

    def fn(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.x, -t.y); up = t.n[:, 2] > -.1
        wash(t, r / R, [(0, N1), (.6, N0), (1, INK)], INK, .4); k = np.abs(((a / (2 * pi) * 18) % 1) - .5); t.shade(.5, smoothstep(k, .44, .5) * up, INK)
        t.paint(V1, t.soft(r - R + .05 * R) * up); gold(t, t.band(r, .935 * R, .014 * R) * up); gold(t, t.soft(.07 * R - r) * up); t.paint(INK, (~up) * 1.0)
        if crest_: crest(t, 0, -.58 * R, .17 * R, (t.x, t.y, up * 1.0), col=P1)
    m.add(g.rot(*tilt).move(*at).brush(fn), 'b')


def head(at, s=1.0, yaw=0, lights=True):
    at = np.asarray(at, float)
    m.add(ball((.15 * s, .16 * s, .20 * s), 18, 12).move(*at).use('cloth').brush(lambda t: t.paint('#05050c')), 'b')
    if lights:
        for q in (1, -1):
            r = math.radians(yaw + q * 20); g = ball((.040 * s, .014 * s, .011 * s), 14, 8); g.p0 = g.v.copy()
            m.add(g.rot(0, -q * 14, 0).rot(0, 0, yaw + q * 20).move(*(at + A(.155 * s * sin(r), -.163 * s * cos(r), .01 * s))).use('glow:#ffc76a').brush(lambda t: t.paint(t.ramp(np.abs(t.x) / (.04 * s), [(0, '#fff0c4'), (1, '#ffb04a')]))), 'b')


def silk(P, w, up_, c=(V0, V1, V2), cup=.2):
    P = spline(np.asarray(P, float), 7); k = np.linspace(0, 1, len(P)); g = sweep(P, up_, w * np.interp(k, [0, .2, .85, 1], [.55, 1, 1.05, .08]), .008, cup, 12).use('cloth')
    m.add(g.brush(lambda t: (wash(t, t.z / t.z.max(), [(0, c[0]), (.3, c[1]), (1, c[2])], V0), fold(t, t.x - w * .4 * np.sin(t.z * 5), .05, .28, .004), t.paint(P1, t.band(t.z / t.z.max(), .90, .035)))), 'b')


def sword(a, d, flat, L, w=.05, curve=.0, edge=STEEL, guard=True, grip=.32, back=(INK, N0, N1), bow=None):
    """A blade from its guard at a towards d. flat = the way its broad side looks."""
    a, d = np.asarray(a, float), unit(d); flat = unit(np.asarray(flat, float) - d * (np.asarray(flat, float) @ d)); side = np.cross(d, flat)
    k = np.linspace(0, 1, 26); B = a + np.outer(L * k, d) + np.outer(curve * k ** 2, side)
    g = sweep(B, flat, w * np.interp(k, [0, .1, .70, .90, 1], [.90, 1, .92, .52, .01]), np.interp(k, [0, .9, 1], [.014, .010, .001]), 0, 10).use('metal'); s = -1.0 if np.dot(g.v[np.argmax(g.u * (np.abs(g.t - .5) < .06))] - B[13], side) > 0 else 1.0

    def fn(t):
        v = t.x / w * s
        t.paint(t.ramp(v, [(-1, back[0]), (.0, back[1]), (.35, back[2])])); t.paint(t.ramp(v, [(.1, N3), (.7, edge)]), t.soft((v - .28 - .10 * np.sin(t.z * 19) - .05 * np.sin(t.z * 43)) * w, .002))
    m.add(g.brush(fn), 'b')
    if guard:
        m.add(turned([(0, -.014), (.060, -.014), (.070, 0), (.060, .014), (0, .014)], 24, 2, 'metal').aim(a, d, side).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'b')
        m.add(tube([a, a - d * grip * .5, a - d * grip], [.026, .024, .026], 12, 3, sharp=180).use('cloth').brush(lambda t: (wash(t, t.z, [(0, V1), (grip, V0)], V0), t.paint(P1, t.soft(.013 - np.abs(((t.z / .07) % 1) - .5) * .07 - np.abs(t.x) * .45)))), 'b')


def fist(c, ax, back, s=1.0):
    """A closed gauntlet round a shaft: c = middle of the grip, ax = along the shaft, back = where the back of the hand looks."""
    c, ax = np.asarray(c, float), unit(ax); bk = unit(np.asarray(back, float) - ax * (np.asarray(back, float) @ ax)); e = np.cross(ax, bk)
    fs = [ball((.072 * s, .044 * s, .070 * s), 14, 9).aim(c + bk * .050 * s, ax, bk)]
    for z in (.056, .019, -.019, -.056):
        b = np.linspace(-.6, 2.9, 8); fs.append(tube(c + np.outer(.052 * s * cos(b), bk) + np.outer(.052 * s * sin(b), e) + ax * z * s, [.024 * s] * 6 + [.021 * s, .012 * s], 8, 1))
    g = fuse(fs, .010, 2, 1500); g.sharp = 180
    m.add(g.use('bone').brush(lambda t: (wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N2)], INK), )), 'b')


def arm(P, r=(.10, .085, .055), cuff=True):
    P = np.asarray(P, float)
    m.add(tube(P, r, 14, 5, sharp=180).use('cloth').brush(lambda t: wash(t, t.z / t.z.max(), [(0, N0), (1, INK)], INK)), 'b')
    if cuff:
        d = unit(P[-1] - P[-2]); m.add(turned([(.060, 0), (.066, .02), (.074, .14), (.092, .25), (.080, .25), (.058, .10)], 16, 2, 'bone').aim(P[-1] - d * .02, -d, UP).brush(lambda t: (wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N1)], INK), [t.paint(V1, t.band(t.z, z, .028)) for z in (.025, .225)], gold(t, t.band(t.z, .20, .008) + t.band(t.z, .05, .008)))), 'b')


# ================================================================ a: the red sun of twelve swords
def draft_a():
    C = A(0, .42, 1.72); n = unit(A(.0, -1, .10)); X = A(1, 0, 0); Z = np.cross(X, -n) * -1; Z = unit(np.cross(n, X)); Z = Z if Z[2] > 0 else -Z
    N_, R = 12, 1.10; off = pi / 12
    pt = lambda a, r, h: C + np.multiply.outer(r * sin(a), X) + np.multiply.outer(r * cos(a), Z) + np.multiply.outer(h, n)
    na = N_ * 8; a = np.linspace(0, 2 * pi, na, endpoint=False); q = np.linspace(.04, 1, 12); mid = np.abs(sin((a - off) * N_ / 2)) ** 1.3

    def lay(o):
        return np.array([pt(a, k * R * (1 - .085 * mid * k ** 2), .30 * k ** 1.7 - .035 * mid * k - o + 0 * a) for k in q])
    g = sheet(lay(0), lay(.016), True); M = len(q); g.p0 = np.vstack([np.stack([np.tile(a, M), np.full(na * M, float(k)), np.repeat(q, na)], 1) for k in (0, 1)])

    def paint(t):
        p = np.stack([t.wx, t.wy, t.wz], 1) - C; x, z = p @ X, p @ Z; r = np.hypot(x, z); an = np.arctan2(x, z); q_ = r / R
        t.paint(t.ramp(q_, [(0, '#2c0a14'), (.22, '#5a1018'), (.55, V0), (.85, V1), (1, '#f0683c')]))
        k = np.abs((((an - off) / (2 * pi) * N_ + .5) % 1) - .5) * 2 * pi / N_ * r; t.shade(.55, smoothstep(k, .05, 0), '#2c0a14').shade(.25, smoothstep(np.abs(k - np.pi / N_ * r), .06, 0), '#2c0a14')
        for R_, w, c in ((.62, .012, G1), (.655, .005, G1), (.965, .030, P1)): t.paint(c, t.band(r, R_ * R * (1 if c == G1 else .97), w))
        t.paint(INK, (t.y > .5) * 1.0)
    m.add(g.brush(paint), 'b')
    for i in range(N_):                                                      # every rib runs out into a blade
        b = 2 * pi * i / N_ + off; p = [pt(np.array(b), k * R, np.array(.30 * k ** 1.7 + .012)) for k in (.05, .5, .9, 1.0)]; d = unit(p[3] - p[2])
        m.add(tube(p, [.012, .014, .016, .018], 8, 3, sharp=180).use('bone').brush(lambda t: wash(t, t.n[:, 2], [(-1, INK), (1, N1)], INK)), 'b')
        sword(p[3] - d * .10, d * [1, .55, 1], n, .86 if i % 2 == 0 else .72, .062, .06, guard=False)
        m.add(turned([(0, -.03), (.034, -.03), (.044, 0), (.034, .03), (0, .03)], 14, 2, 'metal').aim(p[3] - d * .10, d, n).brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'b')
    # he sits before it: one closed dark shape, the straw, the hat, the scarf
    m.add(cloak([(.17, .15, 1.42), (.34, .28, 1.24), (.52, .46, .82), (.80, .68, .34), (1.04, .90, .13)], lambda k: .05 * k, 3, .13, 96, at=(0, -.30)), 'b')
    m.add(cloak([(.15, .14, 1.47), (.33, .29, 1.32), (.47, .42, 1.08), (.54, .49, .93)], lambda k: .02 * k, 8, .10, 80, at=(0, -.31)), 'b')
    head(A(0, -.33, 1.60), 1.0); hat(A(0, -.33, 1.74), .62, (-5, 0, 0))
    b = np.linspace(0, 2 * pi, 29); m.add(tube(np.stack([.155 * sin(b), -.32 - .15 * cos(b), 1.475 - .03 * cos(b)], 1), [(.045, .075)] * 29, 12, 1, cap='none', sharp=180).use('cloth').brush(lambda t: (wash(t, t.n[:, 2], [(-1, V0), (.1, V1), (1, V2)], V0), fold(t, ((t.wz + np.arctan2(t.wx, -t.wy) * .03) / .05 % 1 - .5) * .05, .018, .25, .004))), 'b')


# ================================================================ b: the umbrella is the scabbard
def draft_b():
    wind = lambda k: 1.15 * k ** 1.6
    for x, y, fx, fy, yw in ((-.02, .02, -.17, -.22, -30), (.16, .10, .32, .24, 26)):       # only the shins come out under the cloak
        P = [A(x, y, 1.30), A(x * .4 + fx * .6, y * .4 + fy * .6 - .08, .72), A(fx, fy, .13)]
        m.add(tube(P, [.11, .092, .055], 14, 5, sharp=180).use('cloth').brush(lambda t: wash(t, t.wz, [(0, INK), (1, N0)], INK)), 'b')
        g = turned([(.072, .10), (.078, .14), (.086, .34), (.104, .60), (.088, .60), (.066, .20)], 16, 2, 'bone'); m.add(g.move(0, 0, -.1).aim(A(fx, fy, .10), unit(P[1] - P[2]), UP).brush(lambda t: (wash(t, t.n[:, 2], [(-1, INK), (0, N0), (1, N1)], INK), t.paint(V1, t.band(t.z, .475, .03)), gold(t, t.band(t.z, .445, .008)))), 'b')
        r = math.radians(yw); f = A(sin(r), -cos(r), 0); m.add(tube([A(fx, fy, .070) - f * .08, A(fx, fy, .075), A(fx, fy, .050) + f * .15, A(fx, fy, .030) + f * .25], [(.052, .050), (.060, .064), (.062, .040), (.034, .020)], 14, 4, sharp=180).use('bone').brush(lambda t: wash(t, t.wz, [(0, INK), (.12, N0)], INK)), 'b')
    m.add(turned([(0, 1.05), (.22, 1.10), (.20, 1.50), (.25, 1.90), (.11, 2.24), (0, 2.26)], 22, 3, 'cloth').scale(1, .78, 1).brush(lambda t: wash(t, t.wz, [(1, INK), (2.2, N1)], INK)), 'b')
    m.add(cloak([(.14, .13, 2.26), (.32, .25, 2.08), (.36, .32, 1.62), (.44, .44, 1.12), (.56, .56, .60)], wind, 3, .26, 100), 'b')
    m.add(cloak([(.14, .13, 2.30), (.35, .28, 2.14), (.44, .39, 1.84), (.50, .45, 1.56)], lambda k: .50 * k ** 1.5, 8, .22, 84), 'b')
    head(A(-.03, -.08, 2.42), .95, -14); hat(A(-.04, -.08, 2.53), .62, (3, -8, 0))
    b = np.linspace(0, 2 * pi, 29); m.add(tube(np.stack([-.02 + .15 * sin(b), -.05 - .145 * cos(b), 2.29 - .03 * cos(b)], 1), [(.045, .08)] * 29, 12, 1, cap='none', sharp=180).use('cloth').brush(lambda t: (wash(t, t.n[:, 2], [(-1, V0), (.1, V1), (1, V2)], V0), fold(t, ((t.wz + np.arctan2(t.wx, -t.wy) * .03) / .05 % 1 - .5) * .05, .018, .25, .004))), 'b')
    silk([(.08, .10, 2.32), (.50, .16, 2.46), (.98, .12, 2.28), (1.42, .22, 2.44), (1.84, .20, 2.30)], .12, A(0, -.55, .8)); silk([(.08, .12, 2.30), (.44, .26, 2.24), (.84, .24, 2.02), (1.22, .34, 2.06)], .095, A(0, -.6, .8))
    # one line through the whole picture: umbrella, blade, grip
    d = unit(A(-.86, -.16, .46)); M0 = A(.26, -.56, 1.30); LB = 1.55; flat = A(.10, -.85, -.2)
    gd = M0 + d * LB; sword(gd, -d, flat, LB + .06, .066, 0, grip=.40, back=('#39427e', '#7d8fd6', '#c3d0fa'), edge='#ffffff')
    fist(gd + d * .18, d, A(.1, -.6, .7), 1.2); fist(M0 - d * .10, d, A(-.1, -.7, .6), 1.2)
    arm([A(-.24, -.06, 2.02), A(-.66, -.34, 1.84), gd + d * .18 + A(.10, .10, -.02)]); arm([A(.44, .02, 1.36), A(.40, -.24, 1.32), M0 - d * .10 + A(.03, .08, .02)], (.080, .070, .052), False)
    U0 = -d; Lu = 1.52; k = np.linspace(0, 1, 15); a = np.linspace(0, 2 * pi, 96, endpoint=False); e1 = unit(np.cross(U0, UP)); e2 = np.cross(e1, U0)      # the closed umbrella: deep folds, wound once round
    rad = np.interp(k, [0, .06, .18, .55, .90, 1], [.045, .070, .150, .125, .060, .030])

    def lay(o):
        R = []
        for i, q in enumerate(k):
            f = np.abs(((a / (2 * pi) * 8 + .35 * q) % 1) - .5) * 2; r = rad[i] * (.62 + .50 * f ** .8) - o; c = M0 + U0 * (.02 + q * Lu)
            R.append(c + np.outer(r * cos(a), e1) + np.outer(r * sin(a), e2))
        return np.array(R)
    g = sheet(lay(0), lay(.010), True); g.p0 = np.vstack([np.stack([np.tile(a, len(k)), np.full(96 * len(k), float(j)), np.repeat(k, 96)], 1) for j in (0, 1)])

    def paint(t):
        c = np.stack([t.wx, t.wy, t.wz], 1) - M0; q = np.clip((c @ U0 - .02) / Lu, 0, 1); p = c - np.outer(c @ U0, U0); an = np.arctan2(p @ e2, p @ e1)
        f = np.abs(((an / (2 * pi) * 8 + .35 * q) % 1) - .5) * 2; t.paint(t.ramp(q, [(0, V1), (.5, V1), (1, V0)])).shade(.75, smoothstep(f, .5, 0), '#2c0a14').light(.22, smoothstep(f, .8, 1), V2)
        t.paint(P1, t.band(q, .16, .022)); t.paint(INK, t.band(q, .60, .030)); gold(t, t.band(q, .60, .008)); gold(t, t.soft((.045 - q) * Lu))
    m.add(g.brush(paint), 'b')
    m.add(tube([M0 + U0 * (Lu - .02), M0 + U0 * (Lu + .10), M0 + U0 * (Lu + .24)], [.028, .022, .002], 12, 2, sharp=180).use('metal').brush(lambda t: gold(t, 1 + 0 * t.x, relief=0)), 'b')


(draft_a if W_ == 'a' else draft_b)()
m.stance({}); m.move('idle', 8, {0: {}, 8: {}}, None, (), loop=True, step=4)
m.finish(card=dict(clip='idle', frame=0, yaw=(12, 16)[W_ == 'b'], pitch=-5, zoom=.94), ao_tint='#2a2850', soft=1, out=os.path.abspath(os.path.join(HERE, '..', '..', '..', 'build', 'draft3', W_)))
