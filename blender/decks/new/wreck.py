"""Three stills for the deck idea Wreck: what sank fights on. Black iron, green copper crust, one amber lamp, a chain on every one.
  python blender/decks/new/wreck.py small|medium|ace --out=build/new/<which>      small: the mine as a morning star, medium: the anchor as a scythe, ace: the lighthouse is a sword."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from kitchen import *

W = next((a for a in sys.argv[1:] if a in ('small', 'medium', 'ace')), 'small')
AMBER, HOT, VERD = '#ff9a1e', '#ffe9a8', '#8ccfae'
m = Monster('wreck_' + W, 'Wreck', deck='Kitchen', role='normal', attribute='WATER', type='Machine', level=dict(small=3, medium=5, ace=8)[W], atk=1000, defense=1000, accent=AMBER, range='melee', reach=3, lore='Draft.')
m.bone('root', (0, 0, 0), (0, 0, .3)); m.bone('hips', (0, 0, 1), (0, 0, 1.3), 'root')


def crusted(t, much=.5, seed=3, more=None):
    """Iron that lay on the sea floor: black, pitted, and copper green where the crust has grown; rust between the two."""
    v = t.noise(.55, seed, 4, on='w') + t.noise(.13, seed + 1, 2, on='w') * .45 + t.n[:, 2] * .28
    t.paint(t.ramp(t.n[:, 2] * .7 - t.n[:, 1] * .3 + t.noise(.2, seed + 7, 2, on='w') * .25, [(-1, '#0c0d11'), (0, '#1d2026'), (.5, '#343a40'), (.85, '#5a6468'), (1, '#454d52')]))
    d, _, k = t.cells(.11, seed + 2, on='w', jitter=.95); t.raise_(-.007, smoothstep(d, .55, .1)); t.shade(.25, smoothstep(d, .4, .1), '#08080a')
    lo = .62 - much
    t.paint('#7a3f1c', smoothstep(v, lo - .22, lo - .02) * .75)                    # rust seeps out from under the crust
    g = smoothstep(v, lo, lo + .07)
    t.paint(t.ramp(v - lo, [(0, '#2c6354'), (.18, '#4c9680'), (.45, VERD), (.9, '#c6ead2')]), g).raise_(.022, g)
    m_, k = t.spots(.13, .030, seed + 5, on='w', vary=.8, jitter=.95); m_ = m_ * g      # small shells in it
    t.light(.5, m_, '#e8f4e0').raise_(.020, m_); c_, _ = t.spots(.13, .012, seed + 5, on='w', vary=.8, jitter=.95); t.paint('#1c3a34', c_ * g)
    if more:
        more(t)
    t.shade(.6, t.hollow, '#07090c')


def old(g, much=.5, seed=3, more=None):
    return satin(g, lambda t: crusted(t, much, seed, more))


def sweep_(path, rad, section, across, res=8):
    """A profile drawn along a curve. rad: (width, thickness) at each point, across: the direction of the thickness. Own coordinates: (width -1..1, thickness -1..1, 0..1 along)."""
    P = spline(np.asarray(path, float), res); R = spline(np.asarray(rad, float), res); R = np.maximum(R, 1e-4); n, sec = len(P), np.asarray(section, float); K = len(sec)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Y = np.asarray(across, float); v, own = [], []
    for i in range(n):
        s = np.cross(Y, T[i]); s /= np.linalg.norm(s); y = np.cross(T[i], s)
        for a, b in sec:
            v.append(P[i] + s * a * R[i, 0] + y * b * R[i, 1]); own.append((a, b, i / (n - 1)))
    f = [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n - 1) for j in range(K)]
    for i, rev in ((0, 1), (n - 1, 0)):
        c = len(v); v.append(P[i]); own.append((0, 0, i / (n - 1))); f += [(i * K + j, i * K + (j + 1) % K, c)[::-1 if rev else 1] for j in range(K)]
    g = Geo(v, f, sharp=40)
    if sum(np.dot(g.v[q[0]], np.cross(g.v[q[1]], g.v[q[2]])) for q in g.f) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = np.array(own); return g


EDGE = [(-1, 0), (-.8, .75), (-.35, 1), (.15, .85), (.55, .5), (1, 0), (.55, -.5), (.15, -.85), (-.35, -1), (-.8, -.75)]          # thick back, one ground edge at +1
SPEAR = [(-1, 0), (-.5, .55), (0, 1), (.5, .55), (1, 0), (.5, -.55), (0, -1), (-.5, -.55)]


def chain(path, size=.17, wire=.045, seed=1, much=.35):
    """Links along a curve, each turned a quarter against the last."""
    P = spline(np.asarray(path, float), 14); D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); step = size * 2.05; n = int(D[-1] / step); out = []
    for i in range(n):
        s = (i + .5) * step; p = np.array([np.interp(s, D, P[:, k]) for k in range(3)]); q = np.array([np.interp(s + .05, D, P[:, k]) for k in range(3)]) - np.array([np.interp(s - .05, D, P[:, k]) for k in range(3)])
        t = q / np.linalg.norm(q); a = np.cross(t, (.21, -.95, .22)); a /= np.linalg.norm(a); b = np.cross(t, a); w = math.radians(45 + 90 * (i % 2) + 6 * math.sin(i * 2.1)); x, z = a * math.cos(w) + b * math.sin(w), b * math.cos(w) - a * math.sin(w)
        g = ring(size, wire, 20, 8); lg = np.argmin(np.ptp(g.v, axis=0)); u, v_ = [k for k in range(3) if k != lg]; c = g.v
        k_ = np.sign(c[:, u]) * size * .52                                       # a stadium, not a circle
        g.v = (c[:, u:u + 1] + k_[:, None] * (np.abs(c[:, u:u + 1]) > size * .12)) * t + c[:, v_:v_ + 1] * .74 * x + c[:, lg:lg + 1] * z + p
        if np.sum([np.dot(g.v[q_[0]] - p, np.cross(g.v[q_[1]] - p, g.v[q_[2]] - p)) for q_ in g.f]) < 0:
            g.f = [q_[::-1] for q_ in g.f]
        g.p0 = g.v.copy(); out.append(g)
    return old(join(out), much, seed)


def shells(spots, seed=2):
    """Barnacles: small open cones in clusters, at (place, direction, size)."""
    out = []
    for p, d, s in spots:
        g = lathe([(1.0, 0), (.86, .45), (.52, .95), (.40, .92), (.30, .45), (0, .35)], 12, 1, 180); g.v *= s; g.p0 = g.v / s; d = np.asarray(d, float) / np.linalg.norm(d)
        out.append(g.aim(np.asarray(p, float), d, (0, -1, .01) if abs(d[1]) < .9 else (0, 0, 1)))
    def fn(t):
        a = np.arctan2(t.y, t.x); t.paint(t.ramp(t.z, [(0, '#4c8a78'), (.5, '#9fd0b6'), (.95, '#e4f2dc')])); t.shade(.45, smoothstep(np.sin(a * 9), .2, .9) * (t.z < .9), '#2a5a4c'); t.paint('#12201e', t.soft(.42 - np.hypot(t.x, t.y), .03) * t.soft(.80 - t.z, .05) * smoothstep(t.n[:, 2], -.6, .2))
    return matt(join(out), fn)


def lamp_(at, r=.24, h=.52, tilt=0, much=.3):
    """A ship's lantern: amber glass in an iron cage. Hangs from `at`."""
    at = np.asarray(at, float); G = lambda g: g.move(0, 0, -h * 1.75).rot(0, tilt, 0).move(*at)
    gl = lathe([(0, 0), (r * .72, 0), (r * .92, h * .25), (r * .92, h * .75), (r * .68, h), (0, h)], 24, 2, 180); gl.paint(HOT).tint(AMBER, np.clip(np.abs(gl.v[:, 2] / h - .45) * 1.9, 0, 1)); m.add(G(gl).use('glow:' + AMBER), 'hips')
    ir = [lathe([(0, -.10), (r * .9, -.10), (r * 1.12, -.04), (r * 1.05, .04), (0, .04)], 24, 1, 40), lathe([(0, h - .02), (r * 1.15, h - .02), (r * 1.20, h + .05), (r * .72, h + .20), (r * .30, h + .30), (r * .16, h + .36), (0, h + .36)], 24, 1, 40), ring(.09, .026, 18, 8).rot(90, 0, 0).move(0, 0, h * 1.75 - .05)]
    ir += [tube([(r * .98 * math.cos(a), r * .98 * math.sin(a), -.02), (r * 1.08 * math.cos(a), r * 1.08 * math.sin(a), h * .5), (r * .98 * math.cos(a), r * .98 * math.sin(a), h)], .022, 8, 4) for a in np.arange(6) * math.pi / 3 + .4]
    m.add(old(G(join(ir)), much, 8), 'hips')


def edge_(t, w=.30):
    """The ground edge of a blade out of sweep_()."""
    t.paint('#cfd8d4', t.soft(t.x - (1 - w), .03)).paint('#fbfff6', t.soft(t.x - (1 - w * .35), .03)); t.paint('#07090b', t.band(t.x, 1 - w - .04, .05, .02))


if W == 'small':
    C, R = np.array((-.75, 0, 1.55)), 1.02
    # the shell, torn open on one side; the light sits inside
    ax = np.array((.34, -.92, .20)); ax /= np.linalg.norm(ax); e1 = np.cross((0, 0, 1.), ax); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    rim = lambda a: .40 / np.sqrt(np.cos(a - .65) ** 2 * .42 + np.sin(a - .65) ** 2 * 1.9) + .085 * np.sin(a * 4 + .6) + .045 * np.sin(a * 9 + 2)
    na, nt = 120, 56; A = np.linspace(-np.pi, np.pi, na, endpoint=False); v = []
    for i in range(-2, nt + 1):                                                  # drawn round the wound, so that its rim is clean; two rows go inwards for its thickness
        for a in A:
            th = rim(a) + (np.pi - .01 - rim(a)) * max(i, 0) / nt; v.append((ax * math.cos(th) + (e1 * math.cos(a) + e2 * math.sin(a)) * math.sin(th)) * R * (1 + .045 * min(i, 0)))
    f = [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nt + 2) for j in range(na)] + [tuple(range((nt + 2) * na, (nt + 3) * na))]
    g = Geo(v, f, sharp=60); k = g.f[30 * na]
    if np.dot(g.v[k[0]], np.cross(g.v[k[1]] - g.v[k[0]], g.v[k[2]] - g.v[k[0]])) < 0:
        g.f = [q[::-1] for q in g.f]
    g.p0 = g.v.copy()
    def shell_(t):
        p = np.stack([t.x, t.y, t.z], 1); p = p / np.linalg.norm(p, axis=1)[:, None]; d = np.arccos(np.clip(p @ ax, -1, 1)) - rim(np.arctan2(p @ e2, p @ e1))
        s_ = t.band(t.z, 0, .17, .01); t.shade(.3, s_, '#08090c').raise_(.028, s_); q = (np.arctan2(t.y, t.x) / 6.2832 * 28) % 1 - .5; rv = t.soft(.040 - np.hypot(q * 6.2832 / 28 * R, t.z), .008); t.light(.6, rv, '#a8c4b8').raise_(.03, rv)
        t.paint('#4a1c08', t.soft(.20 - d, .08) * .85).paint('#ff7a14', t.soft(.070 - d, .03)).paint(HOT, t.soft(.020 - d, .015))       # the torn rim still glows
    m.add(old(g.move(*C), .44, 3, shell_), 'hips')
    k = ball(R * .90, 40, 24); q = np.clip(k.v @ ax / (R * .9), 0, 1); k.paint('#d83a04').tint('#ff8a14', smoothstep(q, .70, .90)).tint('#fff0b0', smoothstep(q, .90, 1.)); m.add(k.move(*C).use('glow:' + AMBER), 'hips')
    # horns, long and unequal: the longest lead the blow
    q = [((-.86, -.30, -.42), 1.25), ((-.80, -.25, .55), 1.05), ((-.16, -.45, -.95), 1.10), ((-.30, -.35, .92), .82), ((.62, -.45, -.62), .85), ((.55, .5, -.6), .7), ((-.4, .75, .3), .8), ((-.3, .7, -.6), .8), ((.30, .70, .70), .6), ((-.62, -.86, .02), .95), ((.98, -.2, -.05), .62)]
    for i, (d, L) in enumerate(q):
        d = np.array(d) / np.linalg.norm(d); tr = np.array((.35, 0, .55)); tr = tr - d * (tr @ d)
        m.add(old(lathe([(0, -.06), (.27, -.06), (.27, .05), (.215, .10), (.18, .16), (0, .16)], 20, 1, 40).aim(C + d * R * .985, d, (0, -1, .1) if abs(d[1]) < .9 else (0, 0, 1)), .30, 5 + i), 'hips')
        b = C + d * R; g = sweep_([b, b + d * L * .4 + tr * .02, b + d * L * .75 + tr * .10 * L, b + d * L + tr * .28 * L], [(.150, .150), (.130, .130), (.075, .075), (0, 0)], [(math.cos(x), math.sin(x)) for x in np.arange(12) * math.pi / 6], np.cross(d, (.3, .5, .8)), 6)
        m.add(old(g, .16, 11 + i, lambda t: t.light(.55, smoothstep(t.z, .55, 1.), '#dfe8e2')), 'hips')
    # the chain it is swung on: one long arc
    e = C + np.array((.72, .05, .72)) * R
    m.add(old(ring(.24, .065, 26, 10).rot(90, 0, 0).rot(0, 45, 0).move(*(e + (.12, 0, .12))), .3, 4), 'hips')
    m.add(chain([e + (.30, 0, .28), (1.05, .25, 3.05), (1.95, .45, 3.42), (2.95, .45, 3.05), (3.55, .25, 2.10), (3.60, .0, 1.10)], .235, .068, 6), 'hips')
    r = np.random.RandomState(5); sp = []
    for c in ((.25, -.55, .80), (-.55, -.75, .35), (.45, -.6, -.65), (-.5, -.6, -.6)):
        for i in range(5):
            d = np.array(c) + r.normal(0, .12, 3); d /= np.linalg.norm(d); sp.append((C + d * R * .995, d, r.uniform(.045, .10)))
    m.add(shells(sp), 'hips'); CARD = dict(yaw=-8, pitch=6, zoom=1.12, fov=36)

elif W == 'medium':
    TILT = 34; piv = np.array((0, 0, .2)); T_ = lambda g: g.rot(0, TILT, 0).move(*piv)
    up = lambda *p: np.array(p, float)
    def pos(p):
        a = math.radians(TILT); x, y, z = p; return np.array((x * math.cos(a) + z * math.sin(a), y, -x * math.sin(a) + z * math.cos(a))) + piv
    sq = [(-1, -.55), (-1, .55), (-.55, 1), (.55, 1), (1, .55), (1, -.55), (.55, -1), (-.55, -1)]
    def sh(p, r, s=sq, much=.45, seed=3, more=None, res=8): return old(sweep_([pos(q) for q in p], r, s, (0, 1, 0), res), much, seed, more)
    m.add(sh([(0, 0, .10), (0, 0, 1.2), (0, 0, 2.6), (0, 0, 4.05)], [(.27, .21), (.215, .18), (.175, .15), (.15, .13)], much=.46), 'hips')
    # the arm that became a scythe, and the short one with its fluke
    m.add(sh([(.30, 0, .12), (-.35, 0, -.02), (-1.25, 0, .22), (-2.05, 0, .95), (-2.45, 0, 2.00), (-2.35, 0, 3.05), (-1.80, 0, 3.92)], [(.24, .23), (.33, .24), (.46, .20), (.50, .16), (.42, .12), (.25, .075), (0, 0)], EDGE, .40, 6, lambda t: (edge_(t, .34 * 1), None), 10), 'hips')
    m.add(sh([(-.25, 0, .02), (.35, 0, -.02), (.95, 0, .22), (1.40, 0, .72), (1.62, 0, 1.30)], [(.25, .23), (.25, .22), (.20, .18), (.15, .13), (.06, .06)], much=.46, seed=9), 'hips')
    o = [(0, .82), (.16, .50), (.36, .12), (.40, -.10), (.20, -.26), (0, -.32), (-.20, -.26), (-.40, -.10), (-.36, .12), (-.16, .50)]; oo = np.concatenate([np.linspace(o[i], o[(i + 1) % len(o)], 4)[:-1] for i in range(len(o))])
    g = plate(oo, .09, .05, 5, 1, 40); m.add(old(g.aim(pos((1.44, -.02, .92)), pos((1.72, 0, 1.75)) - pos((1.44, 0, .92)), pos((0, 0, .9)) - pos((1.44, 0, 1.15)) + (0, -.9, 0)), .5, 12), 'hips')
    m.add(old(T_(join([ball((.42, .30, .34), 24, 14).move(0, 0, .10)])), .56, 14), 'hips')
    # stock, ring, chain
    st = tube([(-.55, -1.05, 3.62), (-.28, -.55, 3.60), (0, 0, 3.60), (.28, .55, 3.60), (.55, 1.05, 3.62)], [.07, .105, .125, .105, .07], 14, 4); m.add(old(T_(join([st, ball(.15, 14, 9).move(-.57, -1.09, 3.62), ball(.15, 14, 9).move(.57, 1.09, 3.62), lathe([(0, -.16), (.26, -.16), (.26, .16), (0, .16)], 20, 1, 40).move(0, 0, 3.60)])), .36, 15), 'hips')
    R0 = pos((0, 0, 4.32)); m.add(old(ring(.31, .070, 30, 10).rot(90, 0, 0).move(*R0), .3, 4), 'hips')
    m.add(chain([R0 + (.22, .0, .15), R0 + (.95, .25, .30), R0 + (1.45, .35, -.55), R0 + (1.10, .10, -1.55), R0 + (.30, -.42, -2.15), pos((.0, -.42, 1.70)), pos((-.40, -.10, 1.35)), pos((-.10, .38, 1.05)), pos((.42, .10, .85)), pos((.10, -.40, .66))], .205, .058, 6), 'hips')
    L = pos((-.62, -.20, 3.05)); m.add(old(tube([pos((-.05, -.05, 3.20)), pos((-.30, -.12, 3.32)), L + (0, 0, .02)], [.05, .045, .035], 10, 4), .2, 5), 'hips'); lamp_(L, .30, .62, 8)
    r = np.random.RandomState(4); sp = []
    for c in ((.10, -.30, .22), (.05, -.20, 1.05), (-.05, -.18, 2.35), (.9, -.20, .22)):
        for i in range(6):
            sp.append((pos(np.array(c) + (r.normal(0, .12), 0, r.normal(0, .12))), (r.normal(0, .3), -1, r.normal(.1, .3)), r.uniform(.045, .095)))
    m.add(shells(sp), 'hips'); CARD = dict(yaw=-16, pitch=2, zoom=1.20, fov=36)

else:
    TILT = 38; piv = np.array((-1.9, 0, .55)); a_ = math.radians(TILT); H = 3.7
    def pos(p):
        x, y, z = p; return np.array((x * math.cos(a_) + z * math.sin(a_), y, -x * math.sin(a_) + z * math.cos(a_))) + piv
    def T_(g):
        g.p0 = g.v.copy() if g.p0 is None else g.p0; return g.rot(0, TILT, 0).move(*piv)
    # the tower: grip of the sword, torn off below
    n, k_ = 60, 56; v, f = [], []; A = np.linspace(0, 2 * np.pi, k_, endpoint=False); q = .28 * np.sin(A * 3 + .5) + .17 * np.sin(A * 7 + 1) + .10 * np.sin(A * 13)
    for i in range(n + 1):
        u = i / n
        for j, a in enumerate(A):
            z0 = -.35 + q[j]; z = z0 + (H - z0) * u; r = np.interp(z, [-.8, .5, 2.2, H], [.92, .78, .60, .52]); v.append((r * math.cos(a), r * math.sin(a), z))
    f = [(i * k_ + j, i * k_ + (j + 1) % k_, (i + 1) * k_ + (j + 1) % k_, (i + 1) * k_ + j) for i in range(n) for j in range(k_)]; f += [tuple(range(k_))[::-1]]
    g = Geo(v, f, sharp=60); g.p0 = g.v.copy()
    def tower(t):
        a = np.arctan2(t.y, t.x); r = np.hypot(t.x, t.y); row = np.floor(t.z / .20); jn = np.minimum(np.abs((t.z / .20) % 1 - .5) * -1 + .5, 9) * .20; c = (a / 6.2832 * 18 + .5 * (row % 2)) % 1; jv = (.5 - np.abs(c - .5)) * 6.2832 / 18 * r; j_ = np.minimum(jn, jv)
        pale = (np.floor((t.z + .5 * a / 3.1416 + .3) / .86) % 2 == 0).astype(np.float32)                                                   # the painted band winds round it, nearly gone
        v_ = t.noise(.5, 5, 4, on='w'); kk = _B._hash(row.astype(np.int32), np.floor(a / 6.2832 * 18 + .5 * (row % 2)).astype(np.int32), (row * 0).astype(np.int32), 3)
        t.paint(t.ramp(kk + v_ * .4, [(-.2, '#15181d'), (.5, '#272d33'), (1.2, '#3c464b')])); w = smoothstep(v_, -.45, -.10) * pale; t.paint(t.ramp(kk + v_ * .3, [(0, '#8fa79c'), (1, '#cfe0d2')]), w * .92)
        gr = smoothstep(t.noise(.6, 9, 4, on='w') + smoothstep(t.z, 1.2, -.6) * .9 + t.n[:, 2] * .2, .55, .68); t.paint(t.ramp(t.noise(.2, 3, 2, on='w'), [(-1, '#2c6354'), (0, '#5aa88e'), (1, VERD)]), gr).raise_(.02, gr)
        t.paint('#0a0c10', t.soft(.014 - j_, .006) * .9).raise_(-.018, t.soft(.018 - j_, .010)); s_ = t.soft(.05 - np.abs(np.sin(a * 5 + 1)) * .2, .03) * smoothstep(t.noise(.5, 2, 1), .1, .5); t.paint('#6a3518', s_ * .45)
        t.paint('#0a0a0e', smoothstep(t.n[:, 2], -.7, -.95)); t.shade(.55, t.hollow, '#07090c')
    from kitchen import _B
    m.add(matt(T_(g), tower), 'hips')
    for z, a in ((.95, -78), (1.95, -100), (2.85, -72)):                             # lit slits up the stair
        d = np.array((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); r = np.interp(z, [.5, 2.2, H], [.78, .60, .52]); o = [(-.07, -.17), (.07, -.17), (.07, .08), (.035, .16), (0, .19), (-.035, .16), (-.07, .08)]
        e = plate(o, .05, .01, 2, 1, 180); e.paint('#ffcf70'); m.add(e.aim(pos(d * (r + .005) + (0, 0, z)), pos((0, 0, 1)) - pos((0, 0, 0)), pos(d) - pos((0, 0, 0))).use('glow:' + AMBER), 'hips')
    # the gallery: the cross-guard, its two arms are those of an anchor
    m.add(old(T_(join([lathe([(0, H - .42), (.54, H - .42), (.62, H - .25), (.95, H - .06), (1.0, H), (1.0, H + .10), (.92, H + .12), (0, H + .12)], 40, 1, 40), ring(.95, .035, 44, 8).move(0, 0, H + .52), ring(.95, .024, 44, 8).move(0, 0, H + .32)] + [tube([(.95 * math.cos(a), .95 * math.sin(a), H + .05), (.95 * math.cos(a), .95 * math.sin(a), H + .54)], .024, 8, 1) for a in np.arange(14) * math.pi / 7])), .42, 7), 'hips')
    for s in (1, -1):
        m.add(old(sweep_([pos((s * x, 0, H + z)) for x, z in ((.55, -.14), (1.15, -.22), (1.80, .02), (2.25, .62), (2.38, 1.45))], [(.20, .20), (.24, .19), (.25, .15), (.19, .10), (0, 0)], [(q_[0] * s, q_[1]) for q_ in EDGE][::s], (0, 1, 0), 9), .42, 8 + s, lambda t, s=s: (t.paint('#cfd8d4', t.soft(t.x * s - .66, .03)).paint('#fbfff6', t.soft(t.x * s - .88, .03)), None)), 'hips')
    # the lamp room, and out of it the blade
    gl = lathe([(0, H + .10), (.44, H + .10), (.48, H + .30), (.48, H + .85), (.40, H + 1.02), (0, H + 1.02)], 36, 2, 180); gl.paint('#fff0b8').tint(AMBER, smoothstep(np.abs(gl.v[:, 2] - H - .55), .15, .55)); m.add(T_(gl).use('glow:' + AMBER), 'hips')
    cg = [tube([(.49 * math.cos(a), .49 * math.sin(a), H + .10), (.525 * math.cos(a), .525 * math.sin(a), H + .55), (.47 * math.cos(a), .47 * math.sin(a), H + 1.0)], .030, 8, 4) for a in np.arange(8) * math.pi / 4 + .2] + [lathe([(.40, H + .98), (.60, H + .98), (.64, H + 1.05), (.50, H + 1.22), (.36, H + 1.30), (.30, H + 1.24), (.36, H + 1.02)], 36, 1, 40)]
    m.add(old(T_(join(cg)), .3, 9), 'hips')
    z0, LB = H + .95, 5.9
    b = sweep_([pos((0, 0, z0 + LB * u)) for u in (0, .08, .22, .5, .78, .92, 1)], [(.30, .18), (.60, .20), (.66, .19), (.52, .16), (.33, .11), (.17, .06), (0, 0)], [(x * (1 - 0 * abs(x)), y) for x, y in ((-1, 0), (-.66, .34), (-.33, .67), (0, 1), (.33, .67), (.66, .34), (1, 0), (.66, -.34), (.33, -.67), (0, -1), (-.33, -.67), (-.66, -.34))], (0, 1, 0), 10)
    e = np.abs(b.p0[:, 0]); b.paint('#fffbe6').tint('#ffc23c', smoothstep(e, .05, .45)).tint('#f06a04', smoothstep(e, .40, 1.)); m.add(b.use('glow:' + AMBER), 'hips')
    # the chain that could not hold it, and the rock it was torn from
    hx = [pos((( np.interp(z, [-.8, .5, 2.2, H], [.92, .78, .60, .52]) + .10) * math.cos(a), (np.interp(z, [-.8, .5, 2.2, H], [.92, .78, .60, .52]) + .10) * math.sin(a), z)) for z, a in zip(np.linspace(2.75, .25, 22), np.linspace(.6, .6 - 2 * math.pi * 2.1, 22))]
    m.add(chain(hx + [hx[-1] + (.30, -.35, -.55), hx[-1] + (1.0, -.65, -.85), hx[-1] + (1.9, -.55, -.92), hx[-1] + (2.8, -.25, -.95)], .170, .050, 6), 'hips')
    rs = np.random.RandomState(8); rk = []
    for x, y, z, r in ((-2.25, .1, .15, .85), (-1.35, -.35, -.05, .72), (-2.75, -.45, -.10, .60), (-1.75, .65, .0, .75), (-.65, .15, -.20, .55), (-2.05, -.75, -.22, .48), (-3.25, .15, -.25, .42), (-.15, -.30, -.32, .36)):
        g = ball((r * 1.1, r * .95, r * .82), 22, 14); d = g.v / r; g.v *= (1 + .16 * np.sin(d[:, 0:1] * 4 + x * 3) * np.cos(d[:, 1:2] * 5 + y) + .10 * np.sin(d[:, 2:3] * 9 + x) + .07 * np.sin(d[:, :1] * 13 + d[:, 1:2] * 11)); rk.append(g.move(x, y, z))
    def rock(t):
        v_ = t.noise(.5, 3, 4, on='w'); d, rim, k = t.cells(.42, 5, on='w', jitter=.95); t.paint(t.ramp(t.n[:, 2] * .6 + v_ * .5, [(-1, '#0b0d11'), (0, '#1e242a'), (.8, '#3e4a50')])); t.raise_(.03, smoothstep(rim, 0, .25)); t.shade(.5, t.soft(.05 - rim, .03), '#050608')
        g_ = smoothstep(v_ + t.n[:, 2] * .55 + t.noise(.12, 8, 2, on='w') * .4, .55, .70); t.paint(t.ramp(v_, [(-1, '#2c6354'), (0, '#4f9a84'), (1, VERD)]), g_).raise_(.02, g_); t.shade(.55, t.hollow, '#050608')
    m.add(matt(fuse(rk, .06, 2, 9000, 60), rock), 'hips')
    r = np.random.RandomState(6); sp = []
    for z, a in ((.35, -70), (.55, -120), (1.45, -60), (2.3, -115)):
        for i in range(6):
            a2, z2 = math.radians(a + r.normal(0, 11)), z + r.normal(0, .13); rr = np.interp(z2, [-.8, .5, 2.2, H], [.92, .78, .60, .52]); d = np.array((math.cos(a2), math.sin(a2), 0)); sp.append((pos(d * rr + (0, 0, z2)), pos(d) - pos((0, 0, 0)), r.uniform(.05, .10)))
    m.add(shells(sp), 'hips'); CARD = dict(yaw=-6, pitch=0, zoom=1.15, fov=34)

m.clip('idle', 30, {0: {}, 30: {}}, loop=True)
if __name__ == '__main__':
    import battle
    battle.soften = lambda *a, **k: None                                             # ground edges stay sharp
    m.finish(card=dict(clip='idle', frame=0, **CARD), texture=2048)
