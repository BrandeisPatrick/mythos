"""Cinema: old film machines whose pictures break out. Three stills, nothing for the game (no rig, no clips).
    /opt/blender-venv/bin/python blender/decks/new/cinema.py small|medium|ace [--texture=1024]     -> blender/decks/new/cinema_<which>.webp
Black crackle enamel, silver edges, screen ivory, frames that burn. What all three share is the film itself: strip() with real holes and pictures that glow and melt."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from decks.dragon import *

duel()
IVORY, EMBERS = '#f3ecd2', ('#fff6d8', '#ffc45a', '#f0701c', '#7a1e08')
SILVER = ('#5c6068', '#b4b8c0', '#eef0f2')
LEAD = dict(k0='#2a2c32', k1='#7c8088', k2='#c8ccd2', k3='#f6f6f0', eye='#fff0c0', deep='#0a0a0c')


def enamel(line=None):
    """Black crackle enamel: a fine net of raised wrinkles, worn to grey metal at the edges."""
    def fn(t):
        t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, '#08080a'), (.6, '#16161a'), (1, '#2c2c32')]))
        a, r, k = t.cells(.042, 3, jitter=.9)
        t.light(.035, sm(r, .30, .05)).raise_(.0022, sm(r, .35, .0)).shade(.5, sm(t.hollow, .3, .9), '#000000')
        if line:
            line(t)
    return fn


def silver(t):
    t.paint(t.ramp(t.n[:, 2] * .55 + .45 + t.noise(.5, 4, 2) * .05, [(0, SILVER[0]), (.5, SILVER[1]), (1, SILVER[2])])).shade(.6, sm(t.hollow, .3, .9), '#1a1a22')


def hard(g, mat='bone', art=None):
    return g.use(mat).surface('smooth').tile('lacquer' if mat == 'bone' else 'brushed', plain=True).brush(art or (silver if mat == 'metal' else enamel()))


def strip(m, P, N, W, heat=lambda k: 0., res=9, seed=1, frame=1.0, bone='root', cup=0., light=1.):
    """Film along P (N = where the pictures look, W = width, a number or one a point): real holes on both edges, one glowing picture after the other.
    heat(k), k 0..1 along: how far the pictures there have melted."""
    P, N = spline(np.asarray(P, float), res), spline(np.asarray(N, float), res)
    W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, np.size(W)) if np.size(W) > 1 else [0, 1], W if np.size(W) > 1 else [W, W])
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); s_ = np.concatenate([[0], np.cumsum(d / ((W[1:] + W[:-1]) / 2))])     # counted in widths
    per = .19; n = int(s_[-1] / per); u = np.concatenate([[(i + f) * per for f in (0, .26, .74)] for i in range(n)] + [[n * per]])
    at = lambda Y: np.stack([np.interp(u, s_, Y[:, i]) for i in range(3)], 1)
    Q, NN, w = at(P), at(N), np.interp(u, s_, W)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); NN -= T * (NN * T).sum(1, keepdims=True); NN /= np.linalg.norm(NN, axis=1, keepdims=True); S = np.cross(T, NN)
    x = np.array([-1, -.92, -.76, -.66, -.33, 0, .33, .66, .76, .92, 1.])
    V = np.concatenate([Q + S * (w * .5 * a)[:, None] + NN * (w * cup * (a * a - .4))[:, None] for a in x]).reshape(len(x), len(u), 3)
    own = np.stack(np.broadcast_arrays(x[:, None] * 1., 0., u[None] * 1.), -1)
    idx = np.arange(len(x) * len(u)).reshape(len(x), len(u)); F0, F1 = [], []
    fr = max(4, int(round(4 * frame)))
    for i in range(len(x) - 1):
        for j in range(len(u) - 1):
            if i in (1, 8) and j % 3 == 1: continue
            f = (idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]); c = (j // 3) % fr
            (F1 if 3 <= i <= 6 and not (c == 0 and j % 3 == 0) else F0).append(f)
    K = u[-1]
    def back(t):
        t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#0c0b0c'), (1, '#2e2a2a')]))
        h = np.array([heat(k) for k in np.linspace(0, 1, 60)]); q = np.interp(t.z / K, np.linspace(0, 1, 60), h)
        t.paint(t.ramp(q, [(.5, '#3a1408'), (1, '#e8601a')]), sm(q, .55, 1.0) * sm(np.abs(t.x), .55, .75) * .8)
    def picture(t):
        """Ivory light with a moving grey picture; where it is hot a hole melts open: brown rim, orange, white."""
        z = t.z / (per * fr); j = np.floor(z); y = (z - j) * 2 - 1; r = np.hypot(t.x / .66 * .9, y)
        t.paint(t.ramp(r + t.noise(.5, 5, 2, on=(t.x, 0 * t.x, t.z)) * .20, [(.1, '#f6edd0'), (.75, '#d8bf8e'), (1.25, '#6a4a2a')]))
        ln = np.abs(np.hypot(t.x / .66, y) - .62); t.shade(.55, np.maximum(sm(ln, .05, .025), np.maximum(sm(np.abs(t.x), .022, .010), sm(np.abs(y), .034, .016)) * (r < 1)), '#3a2412')     # the circle and cross of a film leader
        h = np.interp(t.z / K, np.linspace(0, 1, 60), [heat(k) for k in np.linspace(0, 1, 60)])
        g = h * 1.55 - np.hypot(t.x / .66 - .3 * np.sin(j * 2.1 + seed), y - .35 * np.cos(j * 3.3)) + t.noise(.22, 7 + seed, 3, on=(t.x, 0 * t.x, t.z)) * .30
        t.shade(.42, 1. + 0 * r, '#1a0c04')
        t.paint(t.ramp(g, [(-.34, '#6a3412'), (-.18, '#3a1206'), (-.06, '#9a2c04'), (.05, '#d86a10'), (.24, '#f0a63c'), (.55, '#ffe2a4')]), sm(g, -.40, -.20))
    ref = V.reshape(-1, 3)
    for F, mat, art in ((F0, 'bone', back), (F1, 'glow:' + IVORY, picture)):
        g = Geo(ref.copy(), F, mat='skin', sharp=180); g.p0 = own.reshape(-1, 3).copy(); used = np.unique(np.concatenate([list(f) for f in F])); mp = np.full(len(g.v), -1); mp[used] = np.arange(len(used))
        g = Geo(ref[used], [tuple(int(mp[i]) for i in f) for f in F], mat='skin', sharp=180); g.p0 = own.reshape(-1, 3)[used]
        if light != 1. and mat != 'bone': g.paint(IVORY)
        g.use(mat).surface('smooth').brush(art)
        if mat == 'bone': g.tile('lacquer', plain=True)
        m.add(g, bone)
    return Q, NN, T, w


def fire(m, o, d, L, r, seed=0, bend=(0, 0, 1), bone='root'):
    """One licking flame: white at the foot, orange, dark red at the point, always curling upwards."""
    o, d, b = np.asarray(o, float), unit(d), np.asarray(bend, float); s = 1 if seed % 2 else -1; e = unit(np.cross(d, A(.3, 1, .2)))
    P = [o - d * r * .4, o + d * L * .28 + e * s * L * .07, o + d * L * .60 - e * s * L * .10 + b * L * .14, o + d * L * .88 + e * s * L * .05 + b * L * .40]
    g = tube(P, [r * .7, r, r * .52, .004], 9, 6, sharp=180); k = g.p0[:, 2] / g.p0[:, 2].max()
    g.col[:, :3] = human.ramp([(0, '#f4b45a'), (.20, '#e88a1c'), (.52, '#b84a06'), (1, '#4a1002')], k)
    m.add(g.use('glow:#ff9030').surface('smooth'), bone)


def flames(m, Q, T, side, w, ks, L=.5, r=.09, seed=0, bend=(0, 0, 1)):
    """Flames along one edge of a strip at the places ks (0..1)."""
    for i, k in enumerate(ks):
        j = int(k * (len(Q) - 1)); S = side[j]
        fire(m, Q[j] + S * w[j] * .5, unit(S + UP * .8 + T[j] * .3), L * (.7 + .5 * ((i * 7 + seed) % 5) / 4) * w[j], r * w[j] * 1.1, i + seed, bend)


def new(slug):
    m = Wyrm(slug, slug, deck='Dragon', role='ace', attribute='FIRE', type='Machine', level=8, atk=0, defense=0, accent='#ffb040', lore='')
    m.bone('root', (0, 0, 0), (0, 0, .3)); return m


def shoot(m, which, **card):
    from PIL import Image
    m.clip('idle', 4, {0: {}, 4: {}}); out = os.path.join(HERE, '..', '..', '..', 'build', 'cinema'); m.budget = 400000
    m.finish(card=dict(clip='idle', frame=0, **card), ao_tint='#1a1008', out=out)
    im = Image.open(os.path.join(out, m.slug + '_art.png')).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())
    k = 900 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); im.save(os.path.join(HERE, f'cinema_{which}.webp'), quality=88, method=6); print('still', im.size)


# ---------------------------------------------------------------- the clapperboard: its arm is the blade of a guillotine
def small():
    m = new('cinema_small')
    stripes = lambda t, u, v: sm(np.abs(((u * 1.0 - v * .9) / .62) % 1 - .5), .235, .255)
    # the slate: a black shield with one melting picture in it
    OUT = [(-1.30, .76), (2.45, .76), (2.05, .42), (1.20, -.05), (.30, -.62), (-.62, -.98), (-1.16, -.60), (-1.42, .10)]
    e_ = lambda x, z: np.min([((z - a[1]) * (b[0] - a[0]) - (x - a[0]) * (b[1] - a[1])) / math.hypot(b[0] - a[0], b[1] - a[1]) * -1 for a, b in zip(OUT, OUT[1:] + OUT[:1])], 0)
    def slate(t):
        enamel()(t); e = e_(t.wx, t.wz); f = np.abs(t.n[:, 1]) > .3
        t.paint(t.ramp(t.n[:, 2], [(-1, SILVER[1]), (1, SILVER[2])]), sm(e, .085, .07)).raise_(.012, sm(e, .085, .07))
        t.paint(t.ramp(e, [(.0, '#f6f6f2'), (.05, '#8a9098')]), sm(e, .05, .04) * f)
    m.add(hard(plate(OUT, .13, .05, 5, 1), art=slate), 'root')
    def hole(t):
        r = np.hypot(t.wx + .32, (t.wz + .06) * 1.05); g = .47 - r + t.noise(.30, 5, 3) * .13
        ln = np.minimum(np.abs(r - .30), np.where(r < .40, np.minimum(np.abs(t.wx + .32), np.abs(t.wz + .06)), 9)); t.paint(t.ramp(g, [(-.10, '#2a0c04'), (-.02, '#a83008'), (.05, '#d86a10'), (.13, '#f0a63c'), (.22, '#d8c898')])).shade(.6, sm(ln, .020, .010) * sm(g, .10, .16), '#3a2412')
    m.add(plate([(-.32 + (.50 + .05 * math.sin(5 * a) + .03 * math.sin(9 * a + 1)) * cos(a), -.06 + (.48 + .05 * math.sin(4 * a + 2)) * sin(a)) for a in np.linspace(0, 2 * pi, 40, endpoint=False)], .05, .03, 4, 1).move(0, -.105, 0).paint(IVORY).use('glow:' + IVORY).surface('smooth').brush(hole), 'root')
    # the fixed jaw: striped bar with a row of small steel teeth
    def bar(t):
        q = stripes(t, t.wx, t.wz); t.paint('#121216').paint(t.ramp(t.n[:, 2], [(-1, '#c8bc98'), (1, '#fbf6e2')]), q)
        e = np.minimum(t.wz - .80, 1.20 - t.wz); t.paint(SILVER[2], sm(e, .045, .03)).raise_(.008, sm(e, .045, .03))
    m.add(hard(plate([(-1.36, .80), (2.62, .80), (3.05, .98), (2.30, 1.18), (-1.36, 1.22)], .20, .03, 3, 1), art=bar), 'root')
    # the blade: from the hinge far beyond the board, curved like a sickle, a striped back and a bright edge
    H = A(-1.22, -.02, 1.14); an = math.radians(47); q = np.linspace(0, 1, 40); L = 3.75
    cen = np.stack([L * q, 0 * q, .62 * np.sin(q * pi * .62) * q], 1); hi_ = .24 + .06 * np.sin(q * pi) ; lo__ = .22 + .62 * np.sin(np.clip(q * 1.02, 0, 1) * pi) ** .9; tip = 1 - sm(q, .72, 1.0)
    up_, dn = cen + np.outer(hi_ * tip + .02, UP), cen - np.outer(lo__ * tip, UP); c, s_ = cos(an), sin(an); R = np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]]).T
    V, F, own = [], [], []
    for side in (-1, 1):
        for j, f in enumerate(np.linspace(0, 1, 9)):
            th = .115 * (1 - f) ** .55 * (.35 + .65 * tip) + .003  # one number for each place along the blade
            for i in range(40): V.append(up_[i] * (1 - f) + dn[i] * f + A(0, side * th[i], 0)); own.append((q[i] * L, f, side))
    ix = lambda k, j, i: k * 360 + j * 40 + i
    for k in (0, 1):
        for j in range(8):
            for i in range(39): a = (ix(k, j, i), ix(k, j, i + 1), ix(k, j + 1, i + 1), ix(k, j + 1, i)); F.append(a if k else a[::-1])
    for i in range(39): F += [(ix(0, 0, i), ix(0, 0, i + 1), ix(1, 0, i + 1), ix(1, 0, i)), (ix(1, 8, i), ix(1, 8, i + 1), ix(0, 8, i + 1), ix(0, 8, i))]
    F += [(ix(1, j, 0), ix(1, j + 1, 0), ix(0, j + 1, 0), ix(0, j, 0)) for j in range(8)]
    g = Geo(np.array(V) @ R.T + H, F, mat='skin', sharp=35); g.p0 = np.array(own, float) * [1, 1, .1]
    def blade(t):
        u, f = t.x, t.y; q = sm(np.abs(((u + f * .55) / .62) % 1 - .5), .235, .255)
        t.paint('#121216').paint(t.ramp(t.n[:, 2], [(-1, '#c8bc98'), (1, '#fbf6e2')]), q)
        ed = sm(f, .40, .425); t.paint(t.ramp(f, [(.42, '#23262e'), (.52, '#5a606c'), (.62, '#c4cad2'), (.68, '#6a707c'), (.86, '#9aa2ac'), (.90, '#f4f6f8'), (1, '#ffffff')]), ed).shade(.7, sm(np.abs(f - .41), .022, .010), '#000000').raise_(.012, 1 - ed)
        t.light(.35, sm(np.abs((u * .8 + f * 1.4) % 1.7 - .8), .16, .02) * ed, '#ffffff').paint('#ff9a3a', sm(f, .955, .985) * sm(u, 2.9, .2) * .85)
    m.add(hard(g, 'bone', blade), 'root')
    m.add(hard(lathe([(.0, .21), (.17, .20), (.25, .14), (.27, .0), (.27, -.14), (0, -.14)], 32, 1, 40).aim(H + A(0, -.10, 0), A(0, -1, 0), UP), 'metal'), 'root'); m.add(hard(lathe([(0, .30), (.07, .29), (.09, .2), (.09, 0)], 6, 1, 20).aim(H + A(0, -.10, 0), A(0, -1, 0), UP)), 'root')
    # the film it has bitten through whirls away behind it
    P = np.array([(1.5, .10, .98), (.6, .30, .86), (-.6, .55, .55), (-1.75, .60, .55), (-2.45, .25, 1.15), (-2.35, .0, 2.0), (-1.75, .1, 2.55)]); N = np.array([(0, -.2, 1), (0, -.4, 1), (-.2, -.8, .8), (-.3, -1, .3), (-.7, -1, 0), (-.6, -1, .1), (-.3, -1, .3)])
    Q, NN, T, w = strip(m, P, N, [.62, .62, .62, .60, .56, .50, .40], lambda k: sm(k, .45, 1.) * 1.05, seed=3); S = np.cross(T, NN)
    flames(m, Q, T, S, w, (.70, .80, .88, .95), .95, .13, 1); fire(m, Q[-1], T[-1] + UP * .4, .85, .15, 2); fire(m, Q[-1] - S[-1] * .1, T[-1] + UP, .6, .11, 3)
    for x, L_, k in ((2.55, .62, 1), (2.20, .42, 2), (1.9, .30, 3)): fire(m, A(x, -.04, 1.16), A(.45, -.1, 1), L_, .075, k)
    shoot(m, 'small', yaw=16, pitch=-6, zoom=1.0)


# ---------------------------------------------------------------- the camera: a gun whose shells are pictures
def medium():
    m = new('cinema_medium'); up = math.radians(13); f = A(0, -cos(up), sin(up)); z = A(0, sin(up), cos(up)); O = A(0, 0, 2.15)
    at = lambda a, b=0., x=0.: O + f * a + z * b + A(x, 0, 0)
    def rings_(*zs):
        def fn(t):
            for a, b in zs: k = t.band(t.z, a, b, .006); t.shade(.8, t.band(t.z, a, b + .05, .006), '#000000').paint(t.ramp(t.n[:, 2], [(-1, SILVER[0]), (.2, SILVER[1]), (1, SILVER[2])]), k).raise_(.012, k)
        return enamel(fn)
    # barrel: a lens that never ends
    pr = [(0, -.2), (.40, -.2), (.44, 0), (.44, .50), (.36, .62), (.36, 1.30), (.43, 1.42), (.43, 1.85), (.54, 2.00), (.84, 2.45), (.98, 2.55), (.98, 2.72), (.88, 2.74), (.70, 2.45), (0, 2.42)]
    m.add(hard(lathe(pr, 48, 1, 32).aim(at(.55), f, UP), art=rings_((.08, .09), (.44, .07), (.72, .05), (.92, .05), (1.12, .05), (1.50, .08), (1.78, .06), (2.64, .20))), 'root')
    def lens(t):
        r = np.hypot(t.x, t.y); t.paint(t.ramp(r, [(0, '#fff6dc'), (.16, '#ffd890'), (.30, '#e08a24'), (.46, '#9a3808'), (.62, '#240a04')])).shade(.6, sm(np.minimum(np.abs(r - .30), np.abs(r - .47)), .018, .008), '#7a2a08')
    m.add(lathe([(0, .30), (.3, .25), (.55, .12), (.72, -.06), (0, -.07)], 40, 1, 180).aim(at(2.98), f, UP).paint('#fff3c8').use('glow:#fff0c0').surface('smooth').brush(lens), 'root')
    # housing: one slim keel of enamel that sweeps back into a point
    prof_ = [(1.10, .50), (.70, .78), (-.55, .82), (-1.25, .66), (-1.72, .30), (-1.40, -.05), (-.95, -.52), (.35, -.62), (1.10, -.44)]     # the housing seen from the side
    c_ = np.mean(prof_, 0)
    V = []; k_ = len(prof_); qs = [(.0, .0), (.40, .90), (.44, 1.0)]
    for sg, q in ((-1, .55), (-1, .93), (-1, 1.0), (1, 1.0), (1, .93), (1, .55)):
        x = .46 if q < .99 else .38
        V.append([at(*(c_ + (np.array(v) - c_) * q), sg * x) for v in prof_])
    def shell_(t):
        enamel()(t); d = t.w - O; b = d @ z; a_ = d @ f; sd = np.abs(t.n[:, 0]) > .7
        t.paint(t.ramp(t.n[:, 2], [(-1, SILVER[1]), (1, SILVER[2])]), sm(np.abs(t.wx), .385, .40) * sm(np.abs(t.wx), .452, .445) * 1.)                          # worn silver edge all round
        for r_, w_ in ((.36, .016), (.30, .010)): t.paint(SILVER[1], sm(np.abs(np.hypot(a_ + .15, b - .12) - r_), w_, w_ * .5) * sd)
        t.paint(SILVER[1], sm(np.abs(b + .30 - .10 * a_), .016, .008) * sd * (a_ < .9))
    m.add(hard(rings([np.array(v) for v in V], True, 32), art=shell_), 'root')
    # two reels, their rims ground to saw blades; the pictures glow through the openings
    def reel(c, R, x, n=16, tilt=0):
        ax = unit(A(1, 0, 0) + z * tilt); a = np.linspace(0, 2 * pi, n * 6, endpoint=False); fr_ = (a / (2 * pi) * n) % 1; rr = R * (1 + .16 * np.where(fr_ < .78, fr_ / .78, (1 - fr_) / .22))
        for sg in (1, -1):
            rows = [np.stack([rr * k * cos(a) if k > .9 else R * k * cos(a), rr * k * sin(a) if k > .9 else R * k * sin(a), 0 * a + h], 1) for k, h in ((.70, .0), (.70, .035), (.86, .040), (.93, .030), (1., .0), (.93, -.0))]
            m.add(hard(rings_geo(rows).aim(c + ax * sg * .13 * R / .8, ax * sg, UP), 'metal', saw(R)), 'root')
            for i in range(5):
                b = 2 * pi * i / 5 + .3; e = unit(np.cross(ax, UP)) * cos(b) + np.cross(ax, unit(np.cross(ax, UP))) * sin(b)
                m.add(hard(tube([c + ax * sg * .135 * R / .8 + e * R * .12, c + ax * sg * .135 * R / .8 + e * R * .45, c + ax * sg * .135 * R / .8 + e * R * .78], [(.15 * R, .022), (.075 * R, .020), (.13 * R, .022)], 10, 3, up=tuple(ax), sharp=180), 'metal'), 'root')
            m.add(hard(lathe([(0, .10), (.10 * R, .09), (.22 * R, .03), (.24 * R, 0), (0, 0)], 26, 1, 40).aim(c + ax * sg * .135 * R / .8, ax * sg, UP)), 'root')
        def roll(t):
            r = np.hypot(t.x, t.y) / R; t.paint(t.ramp(r, [(.2, '#ffe9b0'), (.45, '#f3c878'), (.72, '#c86a24'), (.88, '#3a1206')])).shade(.6, sm(np.abs((r * 22) % 1 - .5), .20, .06), '#4a1a08')
        m.add(lathe([(0, .10 * R / .8), (R * .88, .10 * R / .8), (R * .88, -.10 * R / .8), (0, -.10 * R / .8)], 48, 1, 30).aim(c, ax, UP).paint('#f3c878').use('glow:#ffd890').surface('smooth').brush(roll), 'root')
    def saw(R):
        def fn(t):
            silver(t); r = np.hypot(t.x, t.y) / R; t.paint('#121216', sm(np.abs(r - .80), .06, .05)).raise_(-.004, sm(np.abs(r - .80), .06, .05)).paint('#ffffff', sm(r, 1.02, 1.12) * .8)
        return fn
    c1, c2 = at(.42, 1.66), at(-1.38, 1.86); reel(c1, .86, 0, 15); reel(c2, 1.16, 0, 20)
    # a tripod whose legs are lances
    hub = at(-.10, -.78); m.add(hard(lathe([(0, .26), (.30, .22), (.40, .10), (.40, -.02), (.24, -.16), (.12, -.30), (0, -.32)], 30, 1, 40).move(*hub), 'metal'), 'root')
    for a, L in ((-52, 1.45), (52, 1.45), (180, 1.60)):
        r = math.radians(a); e = A(sin(r), -cos(r), 0); p0 = hub + e * .22 - UP * .05; p1 = p0 * [1, 1, 0] + e * L; d = p1 - p0
        m.add(hard(tube([p0, p0 + d * .06, p0 + d * .46, p0 + d * .50], [.085, .125, .105, .06], 12, 2, sharp=60), art=enamel()), 'root')
        m.add(hard(tube([p0 + d * .44, p0 + d * .80, p1], [.062, .058, .004], 10, 2, sharp=180), 'metal'), 'root')
        m.add(hard(lathe([(.0, .07), (.12, .06), (.145, 0), (.12, -.06), (0, -.07)], 18, 1, 40).aim(p0 + d * .47, d, e), 'metal'), 'root')
    # crank
    k0 = at(-.15, .12, .45); m.add(hard(tube([k0, k0 + A(.22, 0, 0)], [.10, .08], 14, 1, sharp=40), 'metal'), 'root'); k1 = k0 + A(.22, 0, 0); k2 = k1 - z * .34 - f * .34; m.add(hard(tube([k1, k2], [.055, .045], 10, 1, sharp=60), 'metal'), 'root'); m.add(hard(tube([k2, k2 + A(.30, 0, 0)], [.07, .075], 12, 2, sharp=60)), 'root')
    # film from the reels through the body and out behind it, on fire
    P = np.array([c2 - f * .98 + z * .1, c2 - f * 1.25 - z * .75, at(-2.5, .15), at(-3.35, .10, .12), at(-4.15, .62, .1), at(-4.55, 1.45, -.1)]); N = np.array([-f - z * .1, -f - z * .3 + A(.4, 0, 0), z * .8 + A(1, 0, 0), z * .7 + A(1, 0, 0), f * .5 + z * .3 + A(1, 0, 0), f + A(.9, 0, 0)])
    Q, NN, T, w = strip(m, P, N, [.42, .52, .62, .62, .56, .40], lambda k: sm(k, .35, 1.) * 1.05, seed=2); S = np.cross(T, NN)
    flames(m, Q, T, S, w, (.60, .70, .78, .85, .92), .95, .13, 1); fire(m, Q[-1], T[-1] + UP * .5, .85, .15, 2); fire(m, Q[-1], T[-1] - f * .5 + UP * .3, .6, .11, 3)
    # the shot: the film itself bursts out of the lens, grows, and burns
    P = np.array([at(2.95, .0), at(3.7, .02, .02), at(4.7, .12, .10), at(5.7, .55, .05), at(6.5, 1.35, -.10), at(6.85, 2.35, -.15)]); n_ = A(1, 0, 0) - f * .15
    N = np.array([n_, n_, n_ + z * .15, n_ + z * .1, n_ - z * .1, n_ - f * .25])
    Q, NN, T, w = strip(m, P, N, [.34, .60, .92, 1.12, 1.02, .70], lambda k: .10 + sm(k, .25, 1.) * 1.0, seed=8, frame=1.); S = np.cross(T, NN); S = S * np.where(S @ (z - f * .3) > 0, 1, -1)[:, None]
    flames(m, Q, T, S, w, (.42, .52, .61, .70, .79, .87), .80, .11, 1); fire(m, Q[-1], T[-1] + UP * .3, 1.2, .20, 2); fire(m, Q[-1] - S[-1] * .2, T[-1] + UP * .8 - f * .2, .85, .14, 3)
    shoot(m, 'medium', yaw=40, pitch=-4, zoom=1.0)


def rings_geo(rows):
    return rings(rows, False, 30)


# ---------------------------------------------------------------- the strip itself
def ace():
    m = new('cinema_ace'); W0 = 1.02
    # it stands on its edge in the coil, so that the pictures look outwards, then climbs in an S and looks down
    a = np.linspace(-pi * 3.9, -pi * .5, 30); k = np.linspace(0, 1, 30); r = 2.75 - 1.55 * k ** .85
    coil = np.stack([r * cos(a), .25 + r * .92 * sin(a), .56 + .95 * k ** 1.5 + .10 * np.sin(a * 1.0 + .6)], 1); Nc = np.stack([cos(a), sin(a), .10 + .22 * k], 1)
    tail = np.array([(-3.95, .75, 1.75), (-3.30, .05, .95)]); Nt = np.array([(-.4, -1, .3), (-.6, -.9, .1)])
    neck = np.array([(.75, -.80, 1.70), (1.30, -.62, 2.35), (1.18, -.20, 3.20), (.30, .20, 3.85), (-.42, .20, 4.55), (-.36, -.32, 5.25), (.0, -1.00, 5.50)])
    Nn = np.array([(.1, -1, .25), (.35, -1, .25), (.35, -.95, -.05), (.1, -1, -.25), (-.1, -1, -.1), (0, -.8, -.75), (0, -.35, -1)])
    P, N = np.vstack([coil, neck]), np.vstack([Nc, Nn]); W = np.concatenate([np.linspace(.62, W0, 10), np.full(20, W0), np.linspace(W0, .60, 7)])
    heat = lambda q: float(np.clip(1.15 - q * 7.5, 0, 1.1) + .62 * np.exp(-((q - .60) / .05) ** 2) + .55 * np.exp(-((q - .83) / .035) ** 2) + .15)
    W = W * 1.08; Q, NN, T, w = strip(m, P, N, W, heat, res=7, seed=4, cup=.08); S = np.cross(T, NN); S = S * np.where((S @ UP > 0) | (np.abs(S @ UP) < .3), 1, -1)[:, None]; n = len(Q)
    # the body behind the pictures: a black spine that gives the ribbon the strength of a snake
    m.add(hard(sweep(Q[::4] - NN[::4] * w[::4, None] * .235, -NN[::4], w[::4] * .34, w[::4] * .10, 0, 14), art=enamel()), 'root')
    KW = dict(el=LEAD, cols=('#08080a', '#141418', '#2a2a30', '#5a5c64'), trim=SILVER[2], bend=16, curl=26, n=9, sides=10)
    for i in range(int(n * .70), int(n * .985), max(1, int(n * .034))):                         # silver-edged scutes climb the back of the neck
        m.add(scute(Q[i] - NN[i] * w[i] * .20, unit(-NN[i] * .75 - T[i] * .8), -NN[i], .62 * w[i] + .10, .42 * w[i], thick=.035, **KW), 'root')
    flames(m, Q, T, S, w, (.0, .03, .06, .095, .14), .95, .13, 1); flames(m, Q, T, S, w, (.60, .635), .70, .10, 3); flames(m, Q, T, S, w, (.80, .835, .865), .75, .11, 2)
    fire(m, Q[0], -T[0] + UP * .5, 1.1, .17, 2); fire(m, Q[0] - S[0] * .2, -T[0] + UP, .8, .13, 3)
    # head: black enamel and silver, fire in the throat
    fr = Frame(A(0, -1.10, 5.52), 1.42, -14)
    black = ('#050507', '#101014', '#1e1e24', '#44464e')
    m.bone('head', A(0, -1, 5.5), fr(0, .5, .1), 'root'); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
    head(m, fr, el=dict(LEAD, eye='#fff0b0'), cols=black, wide=1.02, high=1.04, tris=6000, throat=('#5c6068', '#9a9ea6', '#d8dce0'), plate_cols=('#060608', '#121216', '#2a2a32', '#6a6c74'), trim=SILVER[2], blades=1.15)
    jr = math.radians(34)
    for g in m.parts:                                                                          # the jaw drops
        if g.w and g.w[0] == 'rigid' and g.w[1][0] == 'jaw':
            o = fr(0, -.12, -.06); d = g.v - o; ff, zz = d @ fr.f, d @ fr.z; g._p0(); p0 = g._p0().copy(); g.v = o + np.outer(d @ fr.x, fr.x) + np.outer(ff * cos(jr) + zz * sin(jr), fr.f) + np.outer(-ff * sin(jr) + zz * cos(jr), fr.z)
    SH_ = horn(('#17171b', '#4a4c54', '#a8acb4', '#f4f4f0'), 6)
    for q in (1, -1):
        m.add(curve_horn([fr(q * .15, -.12, .18), fr(q * .30, -.50, .46), fr(q * .44, -1.05, .60), fr(q * .46, -1.62, .98)], .100 * fr.k, 13, 6).brush(SH_), 'head')
        m.add(curve_horn([fr(q * .23, -.18, .0), fr(q * .44, -.48, .0), fr(q * .58, -.90, .10)], .060 * fr.k, 10, 5).brush(SH_), 'head')
        # its mane: two loose ends of film that stream back and burn
        P = np.array([fr(q * .16, -.30, .12), fr(q * .62, -.85, .40), fr(q * 1.25, -1.45, .25), fr(q * 1.95, -1.70, .55), fr(q * 2.45, -1.55, 1.20)]); N = np.array([fr.z + fr.x * q * .3, fr.z + fr.x * q * .2 + fr.f * .5, fr.z * .6 + fr.f, fr.f + fr.z * .2, fr.f - fr.x * q * .4])
        Q2, N2, T2, w2 = strip(m, P, N, [.40, .56, .60, .54, .36], lambda k: .12 + sm(k, .35, 1.) * .95, seed=6 + q, bone='head'); S2 = np.cross(T2, N2); S2 = S2 * np.where(S2 @ UP > 0, 1, -1)[:, None]
        flames(m, Q2, T2, S2, w2, (.58, .70, .80, .90), 1.0, .14, 2 + q); fire(m, Q2[-1], T2[-1] + UP * .4, .75, .13, 2 + q); fire(m, Q2[-1], T2[-1] + UP + fr.x * q * .3, .5, .10, 3)
    for i, (x, L, e_) in enumerate(((0, .95, -.42), (.06, .70, -.30), (-.06, .74, -.56))): fire(m, fr(x, .10, -.20), fr.dir(x * 3, 1, e_), L, .085, i, bend=(0, 0, .15))
    # an empty silver reel lies under it: it has left it
    a = np.linspace(0, 2 * pi, 72, endpoint=False); R = 3.0; ring_ = lambda r0, r1: [np.stack([q * cos(a), .25 + q * .94 * sin(a), 0 * a + h], 1) for q, h in ((r0, .0), (r0, .07), (r0 + .06, .09), (r1 - .06, .09), (r1, .06), (r1, .0))]
    m.add(hard(rings_geo(ring_(R - .52, R)), 'metal', lambda t: (silver(t), t.paint('#101014', sm(np.abs(np.hypot(t.wx, (t.wy - .25) / .94) - (R - .26)), .10, .085)))), 'root')
    for i in range(5):
        b = 2 * pi * i / 5 + .35; e = A(cos(b), .94 * sin(b), 0); m.add(hard(tube([A(0, .25, .045) + e * .2, A(0, .25, .045) + e * 1.2, A(0, .25, .045) + e * (R - .40)], [(.42, .045), (.20, .04), (.40, .045)], 12, 3, sharp=180), 'metal'), 'root')
    shoot(m, 'ace', yaw=22, pitch=2, zoom=1.0)


if __name__ == '__main__':
    {'small': small, 'medium': medium, 'ace': ace}[sys.argv[1]]()
