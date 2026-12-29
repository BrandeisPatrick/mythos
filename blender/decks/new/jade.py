"""Three stills for the deck idea "jade": creatures of polished jade and razor obsidian, green light inside. Our own inventions, no real deity, no real signs.
  /opt/blender-venv/bin/python blender/decks/new/jade.py small|medium|ace [--draft-look]      -> blender/decks/new/jade_<name>.webp
small:  a hummingbird whose beak is longer than its body.   medium: a jaguar, a leap of black glass.   ace: a serpent whose back opens into blades."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.join(HERE, '..', '..', '..')
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from egypt import *
from forge import Monster

J0, J1, J2, J3 = '#00140f', '#004a30', '#0a7d50', '#7fe0ae'
LIGHT = '#4dffa6'


def jade(t, v, cloud=.8):
    """Polished jade: deep green, milky clouds under the skin, light where it is thin."""
    t.paint(t.ramp(np.clip(v + .22 * (t.noise(.7, 5, 3) - .5), 0, 1), [(0, J0), (.42, J1), (.78, J2), (1, '#35b57c')]))
    t.light(.32 * cloud, smoothstep(t.noise(.45, 11, 3, stretch=(1, 1, 2.2)), .56, .80), '#a8f0cc')
    return t.shade(.6, t.hollow, '#00100c')


def scaled_(t, u, v, size, on=1., long=1.3, deep=.012):
    """Overlapping scales as relief: each darker at its root, a fine pale rim at its end. u across, v along (tip towards +v), metres."""
    r = np.floor(v / size); best = np.zeros(len(u)); rim = np.zeros(len(u))
    for k in (1, 0, -1):                                                    # the rows further up lie on top
        q = r - k; f = v / size - q; x = u / size + .5 * (q % 2); x = x - np.floor(x) - .5
        end = long * np.sqrt(np.clip(1 - (2 * np.abs(x)) ** 2.4, 0, 1)); d = (end - f) * size
        m = (d > 0) & (f >= 0) & (best == 0); best = np.where(m, .15 + .85 * np.clip(f / long, 0, 1), best); rim = np.where(m, smoothstep(d, size * .16, size * .03), rim)
    t.shade(.62, on * smoothstep(best, .55, .10), J0); t.light(.50, on * rim, '#9ff0c6'); t.raise_(deep, on * best)


def blade(o, d, n, L, W, curve=0., seed=0, thick=.16, rows=9, wide=.32, tint='#1f8a5e'):
    """A blade of volcanic glass, struck by hand: flat scars, a crooked ridge, edges so thin that green light comes through."""
    g = np.random.RandomState(seed); o, d = np.asarray(o, float), unit(d); n = unit(np.asarray(n, float) - d * (np.asarray(n, float) @ d)); s = np.cross(d, n)
    V, C = [], []
    for i in range(rows):
        k = i / (rows - 1); w = W / 2 * (np.interp(k, [0, wide, 1], [.45, 1, .02]) if k < 1 else .01) * (1 + .10 * g.normal() * (0 < i < rows - 1)); a = curve * k * k
        c = o + d * (L * (k - .16 * curve * curve * k ** 3)) + n * (L * a * .55); h = W * thick * np.interp(k, [0, .3, 1], [.8, 1, .04]); j = lambda q: 1 + q * g.normal()
        ring_ = [(-1, 0), (-.45 * j(.25), .75 * j(.25)), (.12 * g.normal(), 1.15), (.45 * j(.25), .75 * j(.25)), (1, 0), (.45 * j(.25), -.75 * j(.25)), (.12 * g.normal(), -1.15), (-.45 * j(.25), -.75 * j(.25))]
        for x, y in ring_:
            V.append(c + s * w * x + n * h * y); e = abs(x) > .9; C.append(np.array(rgb(tint)[:3]) * (.95 if e else .16 * (.6 + .8 * g.rand())) + np.array(rgb('#070b0d')[:3]) * (.1 if e else .9))
    F = [(i * 8 + a, i * 8 + (a + 1) % 8, (i + 1) * 8 + (a + 1) % 8, (i + 1) * 8 + a) for i in range(rows - 1) for a in range(8)]
    F = [q for (a, b, c_, e) in F for q in ((a, b, c_), (a, c_, e))] + [tuple(range(8))[::-1], tuple((rows - 1) * 8 + a for a in range(8))]
    b = Geo(np.array(V), F, np.hstack([np.array(C), np.ones((len(C), 1))]), 'gem', 5)
    m_ = b.v.mean(0); f0 = b.f[0]; p = b.v[list(f0)]
    if np.cross(p[1] - p[0], p[2] - p[0]) @ (p.mean(0) - b.v[:8].mean(0)) < 0:
        b.f = [q[::-1] for q in b.f]
    return b


def start(name, title):
    m = Monster('jade_' + name, title, deck='Egypt', role='boss', attribute='EARTH', type='Beast', level=8, atk=0, defense=0, accent=LIGHT, range='melee', lore='')
    m.bone('root', (0, 0, 0), (0, 0, .5)); m.stance({}); m.clip('idle', 30, {0: {}, 30: {}}, loop=True); return m


def still(m, name, **card):
    from PIL import Image
    out = os.path.join(ROOT_, 'build', 'new'); look = '--draft-look' in sys.argv
    m.finish(card=dict(clip='idle', frame=0, **card), out=out, texture=1024 if look else 2048, ao=.35)
    im = Image.open(os.path.join(out, m.slug + '_art.png')); a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(a)
    k = 900 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); im.save(os.path.join(out if look else HERE, f'jade_{name}.webp'), quality=88); print(name, im.size, a)


# ------------------------------------------------------------------ small: the needle
def small():
    m = start('small', 'jade small')
    P = [(0, 1.02, .98), (0, .72, 1.10), (0, .30, 1.34), (0, -.10, 1.62), (0, -.36, 1.88), (0, -.50, 2.08)]
    bd = beast([tube(P, [.05, .17, .33, .37, .25, .19], 26, 7, sharp=180), ball((.235, .275, .225), 26, 18).move(0, -.60, 2.16), tube([(0, -.72, 2.14), (0, -1.0, 2.10)], [.12, .040], 14, 4, sharp=180)], .022, 5, 9000)
    ax = unit(A(0, -.50, 2.08) - A(0, 1.02, .98))

    def coat(t):
        p = np.stack([t.wx, t.wy, t.wz], 1); v = -(p @ ax); a = np.arctan2(t.wx, (p - A(0, .3, 1.40)) @ unit(np.cross(ax, (1, 0, 0)))) * .34
        up = t.n[:, 2] * .5 - t.n[:, 1] * .2; jade(t, .46 + .42 * up); body = t.soft(t.wy + .62, .10); scaled_(t, a, v + 5, .105, .30 + .70 * body, 1.35, .013)
        thr = np.exp(-(((t.wx) / .24) ** 2 + ((t.wy + .47) / .24) ** 2 + ((t.wz - 1.84) / .26) ** 2)) * smoothstep(-t.n[:, 2] - t.n[:, 1] * .8, .0, .5); t.paint('#59ffb0', np.clip(thr * 1.5, 0, 1) * .9)      # the throat burns green
        e = np.hypot((t.wy + .66) / .17, (t.wz - 2.20) / .085); t.shade(.95, smoothstep(e, 1.1, .8) * (np.abs(t.wx) > .10), '#00110c')
    m.add(bd.brush(coat).tile('lacquer', plain=True), 'root')
    for sx in (1, -1):
        m.add(ball((.048, .062, .056), 18, 12).move(sx * .200, -.655, 2.205).paint('#02110c').use('gem'), 'root'); m.add(ball(.017, 10, 8).move(sx * .243, -.685, 2.225).paint('#eafff4').use('glow:' + LIGHT), 'root')
    # ---- the needle: longer than all the rest of the bird
    B0, BD = A(0, -.93, 2.11), unit(A(0, -1, -.16)); BL = 2.75; q = np.linspace(0, 1, 15)
    pts = B0 + np.outer(q * BL, BD) + np.outer(-.10 * sin(q * pi), (0, 0, 1)); nd = tube(pts, np.interp(q, [0, .12, .8, 1], [.070, .046, .026, .002]), 8, 1, sharp=5)
    nd.col[:, :3] = np.where((np.arange(len(nd.v)) % 3 == 0)[:, None], np.array(rgb('#123f31')[:3]), np.array(rgb('#070b0d')[:3])); m.add(nd.use('gem'), 'root')
    m.add(tube(pts[11:] + A(0, 0, .0), [.030, .024, .015, .003], 10, 1, sharp=180).paint('#c8ffe4').use('glow:' + LIGHT), 'root')
    # ---- wings: a jade arm, and nine blades each that open like a fan
    for sx in (1, -1):
        W0, W1, W2 = A(sx * .24, -.10, 1.84), A(sx * .72, .10, 2.46), A(sx * 1.12, -.12, 3.02)
        m.add(tube([W0, W0 * .5 + W1 * .5, W1, W2], [.13, .105, .085, .045], 14, 6, sharp=180).paint('#ffffff').use('bone').surface('smooth').brush(lambda t: jade(t, .5 + .35 * t.n[:, 2])).tile('lacquer', plain=True), 'root')
        for i in range(10):
            k = i / 9; o = W0 * (1 - k) ** 1.0 + W2 * k + A(sx * .10, .03, 0) * sin(k * pi); a = np.radians(np.interp(k, [0, .5, 1], [-18, 28, 66]))
            d = A(sx * (.42 + .30 * sin(a)), .95 * cos(a) ** 1.2 + .10, .05 + .95 * sin(a)); L = np.interp(k, [0, .35, .8, 1], [.85, 1.45, 2.15, 2.25])
            m.add(blade(o - unit(d) * .06, d, A(sx * .75, -.25, -.65), L, .31, -.10, i + 20 * (sx > 0), .12), 'root')
            m.add(blade(o + A(sx * -.02, -.02, .03), d + A(0, .05, .03), A(sx * .75, -.25, -.65), L * .42, .20, -.05, i + 50, .22, 7, .4, '#59ffb0').paint(J2), 'root') if i % 1 == 0 else None
    # ---- the tail: five blades, the outer two long and swept
    for i, (x, L) in enumerate(((0, 1.0), (.26, 1.25), (-.26, 1.25), (.52, 1.9), (-.52, 1.9))):
        m.add(blade((x * .10, .92, 1.02), (x * .75, 1, -.52 + .10 * abs(x)), (0, .4, 1), L, .23, -.25 if abs(x) > .4 else 0, 80 + i, .14), 'root')
    still(m, 'small', yaw=52, pitch=2, zoom=1.12)


# ------------------------------------------------------------------ medium: the leap
def shards(g, n, seed, gap=.10, lift=.0):
    """Breaks a skin into n shells with a gap between them (what lies inside shines through)."""
    r = np.random.RandomState(seed); T = [q for f in g.f for q in ([f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])])]; c = np.array([g.v[list(f)].mean(0) for f in T])
    s = [r.randint(len(c))]
    for _ in range(n - 1):
        d = np.min([np.linalg.norm((c - c[k]) * (1, .75, 1), axis=1) for k in s], 0); s.append(r.choice(len(c), p=d ** 3 / np.sum(d ** 3)))
    own = np.argmin([np.linalg.norm((c - c[k]) * (1, .75, 1), axis=1) for k in s], 0); N = g.normals(); out = []
    for k in range(n):
        F = [T[i] for i in np.nonzero(own == k)[0]]
        if len(F) < 2:
            continue
        idx = sorted({v for f in F for v in f}); at = {v: i for i, v in enumerate(idx)}; V = g.v[idx]; m_ = V.mean(0); d = V - m_; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6
        V = V - d / L * np.minimum(gap * .5, L * .35) + N[idx] * (lift + .012 * r.normal())
        x = r.rand(len(idx)); col = np.array(rgb('#06090b')[:3]) * (1 - .30 * x[:, None]) + np.array(rgb('#1d6a4e')[:3]) * .30 * x[:, None]
        out.append(Geo(V, [tuple(at[v] for v in f) for f in F], np.hstack([col, np.ones((len(idx), 1))]), 'gem', 4))
    return out


def medium():
    m = start('medium', 'jade medium'); T = lambda P, R, s=16: tube(P, R, s, 6, sharp=180)
    parts = [T([(0, 1.18, 1.42), (0, .78, 1.66), (0, .22, 1.80), (0, -.42, 1.86), (0, -.90, 1.96), (0, -1.30, 2.20)], [(.24, .28), (.33, .36), (.28, .30), (.36, .43), (.31, .35), (.21, .23)], 22),
             ball((.285, .27, .245), 22, 16).move(0, -1.50, 2.30), ball((.19, .17, .125), 18, 12).move(0, -1.74, 2.25), ball((.10, .07, .06), 12, 8).move(0, -1.87, 2.30), T([(0, -1.46, 2.12), (0, -1.66, 1.95), (0, -1.78, 1.87)], [(.17, .10), (.14, .075), (.08, .05)], 14)]
    for sx in (1, -1):
        r = sx > 0                                                          # fore-legs thrown out, hind legs pushed off
        parts += [T([(sx * .22, -.72, 1.78), (sx * .31, -1.02, 1.36 + .10 * r), (sx * .30, -1.62, 1.34 + .30 * r), (sx * .29, -2.02, 1.22 + .42 * r)], [.21, .145, .095, .085]), ball((.150, .19, .100), 14, 10).move(sx * .29, -2.12, 1.18 + .43 * r),
                  T([(sx * .20, .92, 1.52), (sx * .31, .88, .98 + .06 * r), (sx * .30, 1.52, .78 - .04 * r), (sx * .29, 1.94, .34 + .06 * r)], [.28, .175, .090, .075]), ball((.140, .12, .17), 14, 10).move(sx * .29, 2.02, .24 + .06 * r),
                  ball((.095, .050, .105), 12, 8).rot(0, sx * 28, 0).move(sx * .215, -1.36, 2.50), ball((.075, .10, .07), 12, 8).move(sx * .105, -1.82, 2.20)]
    full = beast(parts, .030, 5, 5200); core = full.copy(); core.v = core.v - core.normals() * .035
    core.art = None; core.col[:, :3] = ramp([(0, '#0b8f58'), (.6, '#38f09a'), (1, '#c4ffe0')], smoothstep(np.linalg.norm(core.v - A(0, -.5, 1.9), axis=1), 2.4, .2)); core.surf = None; m.add(core.use('glow:' + LIGHT), 'root')
    skin = full.copy(); skin.art = None; skin.decimate(2100)
    for g in shards(skin, 40, 11, .040, .012):
        m.add(g, 'root')
    for sx in (1, -1):
        m.add(ball((.030, .062, .024), 12, 8).rot(-14, 0, sx * 24).move(sx * .150, -1.715, 2.395).paint('#eafff4').use('glow:' + LIGHT), 'root')
        for y, z, L, d in ((-1.84, 2.17, .23, (0, -.05, -1)), (-1.74, 1.92, .16, (0, -.10, 1))):
            m.add(blade((sx * .070, y, z), d, (0, -1, 0), L, .075, 0, 3, .4, 5, .1, '#d8ffec').paint('#cfeede'), 'root')
        for (px, py, pz), front in (((sx * .29, -2.20, 1.15 + .43 * (sx > 0)), 1), ((sx * .29, 2.03, .15 + .06 * (sx > 0)), 0)):
            for q in (-1, 0, 1):
                m.add(blade((px + q * .065, py, pz), (q * .18, -1 if front else .25, -.42 if front else -1), (0, .3, 1) if front else (0, 1, 0), .30 if front else .20, .085, -.35, 9 + q, .35, 6, .2), 'root')
    # ---- one crest of blades from the brow to the hip, raked back, longest over the shoulders
    SP = spline(np.array([(0, -1.46, 2.50), (0, -1.12, 2.36), (0, -.62, 2.27), (0, -.05, 2.12), (0, .50, 2.05), (0, 1.02, 1.86)]), 10); n = 10
    for i in range(n):
        k = i / (n - 1); o = SP[int(k * (len(SP) - 1))]; L = np.interp(k, [0, .30, .60, 1], [.50, 1.55, 1.35, .60]); x = (-1) ** i
        m.add(blade(o + A(x * .05, 0, -.10), (x * .20, 1.0, np.interp(k, [0, .4, 1], [.42, .46, .26])), (1, 0, 0), L, .33 * np.interp(k, [0, .3, 1], [.7, 1.1, .7]), 0, 30 + i, .16), 'root')
    # ---- the tail: a long whip that ends in a scythe
    TP = [(0, 1.16, 1.50), (0, 1.62, 1.62), (0, 2.10, 1.98), (0, 2.42, 2.52), (0, 2.42, 3.06), (0, 2.14, 3.42)]
    tl = tube(TP, [.13, .105, .090, .080, .070, .055], 10, 6, sharp=5); cr = tl.copy(); cr.v = cr.v - cr.normals() * .040; m.add(cr.paint('#38f09a').use('glow:' + LIGHT), 'root')
    for g in shards(tl, 11, 3, .040, .010):
        m.add(g, 'root')
    sc = spline(np.array([(0, 2.24, 3.30), (0, 1.86, 3.66), (0, 1.26, 3.78), (0, .66, 3.56), (0, .28, 3.12)]), 6); sw = np.interp(np.linspace(0, 1, len(sc)), [0, .25, .6, 1], [.09, .23, .17, .004])
    BT, BS, BN = frame_along(sc, (1, 0, 0)); BS = BS if np.sum(BS * np.gradient(BT, axis=0)) > 0 else -BS; g_ = np.random.RandomState(4); V, C = [], []
    for i, (p, w) in enumerate(zip(sc, sw)):
        for x, y in ((1, 0), (.25 + .1 * g_.normal(), .9), (-.6, .8), (-1, 0), (-.6, -.8), (.25 + .1 * g_.normal(), -.9)):
            V.append(p + BS[i] * w * x + BN[i] * w * .22 * y); C.append(rgb('#35e895')[:3] if x == 1 else np.array(rgb('#070b0d')[:3]) * .8 + np.array(rgb('#1d6a4e')[:3]) * .25 * g_.rand())
    F = [(i * 6 + a, i * 6 + (a + 1) % 6, (i + 1) * 6 + (a + 1) % 6, (i + 1) * 6 + a) for i in range(len(sc) - 1) for a in range(6)] + [tuple(range(6))[::-1], tuple((len(sc) - 1) * 6 + a for a in range(6))]
    sg = Geo(np.array(V), F, np.hstack([np.array(C), np.ones((len(C), 1))]), 'gem', 5)
    if (np.cross(sg.v[F[0][1]] - sg.v[F[0][0]], sg.v[F[0][2]] - sg.v[F[0][0]]) @ (sg.v[list(F[0])].mean(0) - sg.v[:12].mean(0))) < 0:
        sg.f = [q[::-1] for q in sg.f]
    m.add(sg, 'root')
    still(m, 'medium', yaw=62, pitch=-4, zoom=1.12)


# ------------------------------------------------------------------ ace: the serpent that opens
def ace():
    m = start('ace', 'jade ace')
    K = np.array([(1.55, 1.55, .20), (.75, 2.25, .24), (-.65, 2.15, .30), (-1.55, 1.05, .36), (-1.25, -.25, .42), (.05, -.72, .48), (1.25, -.10, .66), (1.45, .95, 1.30), (.70, 1.42, 2.25), (-.10, 1.05, 3.20), (-.25, .25, 3.92), (-.10, -.62, 4.02), (-.02, -1.20, 3.70)], float)
    P = spline(K, 12); n = len(P); u = np.linspace(0, 1, n); S_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); LN = S_[-1]
    R = np.interp(u, [0, .10, .35, .60, .80, .92, 1], [.02, .15, .33, .42, .40, .31, .26])
    # the back: upwards on the ground, outwards where the body rises
    wantN = np.stack([0 * u, smoothstep(u, .50, .70) * 1.0, 1 - .55 * smoothstep(u, .50, .70) + .5 * smoothstep(u, .84, 1)], 1) + smoothstep(u, .45, .60)[:, None] * (1 - smoothstep(u, .66, .80))[:, None] * A(.8, .3, 0)
    TT, SS, NN = frame_along(P, wantN); a = np.linspace(0, 2 * pi, 29); V, U, F = [], [], []
    for i in range(n):
        for b in a:
            V.append(P[i] + R[i] * (NN[i] * cos(b) * .96 + SS[i] * sin(b))); U.append(((b - pi), 0, S_[i]))
    F = [(i * 29 + k, i * 29 + k + 1, (i + 1) * 29 + k + 1, (i + 1) * 29 + k) for i in range(n - 1) for k in range(28)]
    g = Geo(np.array(V), F, None, 'bone', 180); g.p0 = np.array(U, float)
    if g.normals()[(n // 2) * 29 + 14] @ (g.v[(n // 2) * 29 + 14] - P[n // 2]) < 0:
        g.f = [q[::-1] for q in g.f]

    def skin(t):
        r = np.interp(t.z, S_, R); b = np.abs(t.x); side_ = b * r            # 0 at the belly line, pi r at the back
        jade(t, .30 + .30 * b / pi + .22 * t.n[:, 2]); bel = t.soft(.62 - b, .06)
        scaled_(t, t.x * r, LN - t.z + 5, .185, 1 - bel, 1.35, .024)
        f = t.z / .17; f = f - np.floor(f); t.paint(t.ramp(f, [(0, '#0a5c3c'), (.8, '#8fe6bb'), (1, '#c8f7de')]), bel * .85); t.raise_(.020, bel * (1 - f)); gl = t.soft(.018 - np.minimum(f, 1 - f) * .17) * bel; t.paint('#7dffc0', gl)
    m.add(g.surface('smooth').brush(skin).tile('lacquer', plain=True), 'root')
    # ---- green light runs along both flanks, in the seam between belly and scales
    for sg in (1, -1):
        c = [P[i] + (R[i] * 1.0) * (NN[i] * cos(pi - .64) * .96 + SS[i] * sin(sg * (pi - .64))) for i in range(6, n - 4)]
        m.add(tube(c, [.004] + [.020] * (len(c) - 2) + [.004], 6, 1, sharp=180).paint('#8dffc8').use('glow:' + LIGHT), 'root')
    # ---- the head: long, flat, a hard brow; the mouth stands open and is lit from inside
    HO = P[-1]; HD = unit(A(-.05, -1, -.16)); HU = unit(A(0, 0, 1) - HD * HD[2]); HX = np.cross(HD, HU); q = lambda x, f, z: HO + HX * x + HD * f + HU * z; JD = lambda x, f, z: q(x, f * .88 + z * .47, z * .88 - f * .47)
    top = [ball((.30, .36, .25), 24, 16).move(*q(0, .10, .04)), tube([q(0, .10, .10), q(0, .52, .10), q(0, .92, .05), q(0, 1.12, .02)], [(.30, .22), (.25, .165), (.17, .110), (.06, .05)], 20, 6, up=HX, sharp=180)]
    top += [tube([q(sx * .10, .82, .15), q(sx * .19, .46, .24), q(sx * .28, .06, .30), q(sx * .30, -.24, .30)], [.050, .095, .105, .03], 10, 5, sharp=180) for sx in (1, -1)]
    head = lambda t: (jade(t, .46 + .40 * t.n[:, 2]), t.shade(.85, smoothstep(-(np.stack([t.wx, t.wy, t.wz], 1) - HO) @ HU, .10, .20), '#00120d'))
    m.add(beast(top, .026, 5, 5200).brush(head).tile('lacquer', plain=True), 'root')
    jaw = [tube([JD(0, -.02, -.12), JD(0, .42, -.16), JD(0, .82, -.13), JD(0, .98, -.10)], [(.24, .10), (.20, .080), (.13, .060), (.05, .035)], 18, 6, up=HX, sharp=180)]
    m.add(beast(jaw, .022, 4, 2200).brush(lambda t: jade(t, .44 + .3 * t.n[:, 2])).tile('lacquer', plain=True), 'root')
    m.add(ball((.13, .20, .085), 16, 12).move(*q(0, .06, -.17)).paint('#3fe597').use('glow:' + LIGHT), 'root')
    for sx in (1, -1):
        m.add(ball((.026, .105, .022), 14, 10).rot(-16, 0, sx * 14).move(*q(sx * .238, .40, .135)).paint('#eafff4').use('glow:' + LIGHT), 'root')
        for f, L in ((.94, .34), (.74, .17), (.58, .13)):
            m.add(blade(q(sx * np.interp(f, [.5, .95], [.19, .105]), f, -.02), -HU + HD * -.12, HD, L, .085, .15, int(f * 50), .4, 6, .1).paint('#d3f2e2'), 'root')
        m.add(blade(JD(sx * .085, .84, -.09), HU + HD * .35, HD, .22, .07, .1, 5, .4, 6, .1).paint('#d3f2e2'), 'root')
    # ---- the back opens: feathers of jade, and behind each a blade of glass, longest behind the neck
    i0, i1, N_ = int(.40 * n), n - 3, 30
    for j in range(N_):
        k = j / (N_ - 1); i = int(i0 + (i1 - i0) * k); L = np.interp(k, [0, .35, .72, .92, 1], [.45, 1.35, 2.75, 2.35, 1.45]); lean = np.interp(k, [0, .5, .85, 1], [1.5, 1.0, .85, 1.05])
        for x in ((-1) ** j,) if k < .45 else (1, -1):
            d = unit(NN[i] * 1.0 - TT[i] * lean + SS[i] * x * np.interp(k, [0, .45, .8, 1], [.10, .30, .62, .55])); fl = np.cross(d, TT[i]); o = P[i] + (NN[i] * .80 + SS[i] * x * .30) * R[i]
            m.add(blade(o, d, fl, L, .34 * np.interp(k, [0, .7, 1], [.75, 1.15, .9]), .10, 100 + 2 * j + (x > 0), .12, 10, .42), 'root')
            f_ = petal(o + fl * .03, d, fl, L * .62, .30 * np.interp(k, [0, .7, 1], [.8, 1.1, .9]), -6, bud(14, .7, .55, .5), .045, .22, 10)

            def quill(t, LL=L * .62):
                e = ((t.z - np.abs(t.x) * 1.3) / .085) % 1; jade(t, .40 + .55 * t.z / LL); t.shade(.55, smoothstep(np.abs(e - .5), .30, .5), J0); t.light(.7, t.soft(.012 - np.abs(t.x)), '#c8ffe2')
            m.add(f_.paint('#ffffff').use('bone').surface('smooth').brush(quill).tile('lacquer', plain=True), 'root')
    still(m, 'ace', yaw=34, pitch=-5, zoom=1.10)


if __name__ == '__main__':
    for a_ in [x for x in sys.argv[1:] if not x.startswith('-')]:
        {'small': small, 'medium': medium, 'ace': ace}[a_]()
