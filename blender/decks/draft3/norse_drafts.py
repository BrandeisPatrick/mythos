"""Four stills for the owner to choose from; no rig, no clips. Each starts from the finished animal and gives it one danger of its own.
    /opt/blender-venv/bin/python blender/decks/draft3/norse_drafts.py attefax_a|attefax_b|steinbjorn_a|..b|..c|..d [quick]"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.abspath(os.path.join(HERE, '../../..'))
sys.path[:0] = [os.path.join(ROOT_, 'blender'), os.path.join(ROOT_, 'blender/decks')]
WHAT, QUICK = sys.argv[1], 'quick' in sys.argv
sys.argv = [sys.argv[0], '--look'] + (['--texture=1024'] if QUICK else [])
from norse import *
import forge as _kit

tr = lambda P, r, s=16, res=6, **k: tube(P, r, s, res, sharp=180, **k)
AUL = [(0, '#eafff8'), (.18, '#3affc0'), (.45, '#3fb8e8'), (.75, '#5a6cf0'), (1, '#7a3fe0')]


def animal(slug):
    """The names of the finished monster's script, everything built but not yet written."""
    src = open(os.path.join(ROOT_, 'blender/monsters', slug + '.py')).read(); src = src[:src.index("m.card_pose = card")]
    d = {'__name__': 'draft', '__file__': os.path.join(ROOT_, 'blender/monsters', slug + '.py')}; exec(compile(src, slug, 'exec'), d); d['m'].aim = 0; d['m'].budget = 10 ** 6
    return d


def done(d, key, steps, **card):
    m = d['m']; m.move('idle', 8, {0: key, 4: dict(key), 8: key}, steps, base={}, soft=[]); out = os.path.join(ROOT_, 'build/draft', WHAT); m.finish(out=out, card=dict(clip='idle', frame=4, **card), ao_tint=NIGHT)
    from PIL import Image
    a = Image.open(os.path.join(out, m.slug + '_art.png')).convert('RGBA'); b = a.getchannel('A').getbbox(); print('box', b, a.size)
    a = a.crop(b); k = 864 / max(a.size); a = a.resize((round(a.width * k), round(a.height * k)), Image.LANCZOS); o = Image.new('RGBA', (a.width + 36, a.height + 36), (0, 0, 0, 0)); o.paste(a, (18, 18)); o.save(os.path.join(HERE if not QUICK else out, WHAT + '.webp'), quality=88, method=6)


def keep(m, test):
    m.parts[:] = [p for p in m.parts if test(p)]


def bones_of(p):
    return p.w[1] if p.w and not isinstance(p.w[1], dict) else list(p.w[1]) if p.w else []


def place(d, key, steps):
    """Where a point of the resting animal is in the pose of the picture."""
    f = d['m'].track(8, {0: key, 8: key}, steps, {}); return lambda b, p: f(4, b, A(*p))


def wisp(P, w, k0=0., k1=1., flat=.22, up=UP, col=AUL, tip=.004):
    """A long flat stream of northern light along P: swells, then runs out."""
    n = len(P); q = np.linspace(0, 1, n); r = w * np.maximum(np.sin(pi * np.clip(.16 + .84 * q, 0, 1)) ** .8, tip / w)
    g = tube(P, [(a * flat, a) for a in r], 12, 6, sharp=180, up=up); g.v = g.v
    kk = g._p0()[:, 2] / max(g._p0()[:, 2].max(), 1e-6); g.p0 = np.stack([g._p0()[:, 0] / w, g._p0()[:, 1] / w, k0 + (k1 - k0) * kk], 1)

    def fn(t):
        c = np.cos(t.x * 9 + 3 * np.sin(t.z * 7)) * .5 + .5
        t.paint(t.ramp(np.clip(t.z + (c - .5) * .10, 0, 1), col)); t.shade(.45, (1 - c) * .8, '#0c1c50').light(.45, c ** 4 * (1 - t.z), '#eafff8')
    return g.paint('#ffffff').use('glow:#5fe3e8').brush(fn)


def facet(p, tris):
    p.decimate(tris); p.sharp = 1
    return p


def black_ice(core, rad, fire=LIGHT, hot=LIGHT1, seed=0, crack=.30):
    """Black ice in broken planes: every plane its own tone, pale where it faces the sky, a light inside that shows in the cracks round `core`."""
    def fn(t):
        n = t.n; h = np.abs(np.sin(np.round(n[:, 0] * 6) * 12.9 + np.round(n[:, 1] * 6) * 78.2 + np.round(n[:, 2] * 6) * 37.7) * 43758.5) % 1
        k = np.clip(.30 + .42 * n[:, 2] - .16 * n[:, 0] + .30 * (h - .5), 0, 1)
        t.paint(t.ramp(k, [(0, '#03070d'), (.35, '#0a1626'), (.62, '#15344f'), (.85, '#3f86ae'), (1, '#c4ecff')]))
        q = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - A(*core), axis=1); g = np.exp(-(q / rad) ** 2)
        c, rim, _ = t.cells(crack, seed, on=(t.wx, t.wy, t.wz), jitter=.95)
        l = smoothstep(rim, .055, .015)
        t.shade(.7, smoothstep(rim, .11, .03) * (1 - g), '#03070d'); t.paint(fire, g * .55); t.paint(fire, l * smoothstep(g, .03, .30)).paint(hot, smoothstep(rim, .028, .006) * smoothstep(g, .15, .5))
    return fn


def blade(p, d, l, w, th=.30, face=(1, 0, 0), bend=.12, seed=0):
    """A long shard of ice: five planes, one point, a slight curve back."""
    d = unit(A(*d)); s = unit(np.cross(d, unit(A(*face)))); u = np.cross(s, d); P = A(*p); rows = []
    for k, r in ((-.10, .70), (.10, 1.), (.55, .74), (1., .012)):
        c = P + d * l * k + s * l * bend * k * k
        rows.append(np.array([c + s * w * r * .5 * a + u * w * th * r * b for a, b in ((-1, 0), (-.25, .5), (.55, .42), (1, 0), (.1, -.5))]))
    g = _kit._stitch(rows, True, 1); q = (g.v - P) @ d / l; g.p0 = np.stack([(g.v - P) @ s / w, q * 0, q], 1)
    return g


def shard_paint(t):
    q = np.clip(t.z, 0, 1); k = np.clip(.16 + .30 * t.n[:, 2] - .20 * t.n[:, 0] + .62 * q, 0, 1)      # dark at the root, pale and thin at the point
    t.paint(t.ramp(k, [(0, '#07111f'), (.35, '#17405f'), (.62, '#4f9fca'), (.85, '#bfeaff'), (1, '#ffffff')]))
    t.light(.8, smoothstep(np.abs(t.x) / np.maximum(1 - .8 * q, .1), .36, .48), '#eafaff')


# ================================================================ A: eight legs made of storm
def attefax_a():
    d = animal('attefax'); m, S, LEGS, ps = d['m'], d['S'], d['LEGS'], d['ps']
    keep(m, lambda p: not p.fx and not any(b[0] in 'fh' and b[1:2] in '123' or b.startswith(('mane', 'tail')) for b in bones_of(p)) and not (p.mat == 'hair'))
    key = ps(body=(-9, 0, 0), at=(0, 0, .55), chest=(-3, 0, 3), neck=(12, 0, 6), head=(-14, 0, 8), ear=20)
    at = place(d, key, {})
    horse = d['horse']; mat_ = d['mat_']

    def leg_(t):                                                         # dark above, the storm shows through towards the hoof
        q = t.z / LG; t.paint(t.ramp(q, [(0, '#13243b'), (.45, '#0d1a2e'), (.70, '#1b5a80'), (.86, '#3fd0d0'), (1, '#eafff8')])).light(.3, smoothstep(-t.n[:, 1], .4, 1.) * (q < .6), '#6f9fc0')
    for q in (1, -1):
        for f, y0, z0, knee, hoof in (('f', -.62, 1.40, (-.60, -.16), (-1.22, -.24)), ('f', -.42, 1.40, (-.36, -.46), (-.62, -1.02)), ('h', .62, 1.46, (.05, -.55), (.62, -1.02)), ('h', .86, 1.50, (.42, -.42), (1.18, -.72))):
            # left and right one bound apart: the off legs are a third of a stride ahead
            s = 0 if q > 0 else (.30 if f == 'f' else .42); x = q * (.20 if y0 in (-.62, .86) else .25)
            h = at('chest' if f == 'f' else 'loin', (x, y0, z0)); k = h + A(q * .03, knee[0] + s * .9, knee[1] - .18 - s * .25); e = h + A(q * .02, hoof[0] + s * 1.15, hoof[1] - .22 - s * .50 * (1 if f == 'f' else -.4))
            P = np.array([h + A(-q * .06, 0, .06), h * .5 + k * .5 + A(0, -.02 if f == 'f' else -.06, .02), k, k * .5 + e * .5 + A(0, .03, 0), e]); g = tr(P, [(.06, .10), (.090, .120), (.062, .072), (.044, .052), (.058, .062)] if f == 'f' else [(.06, .11), (.112, .165), (.066, .084), (.046, .056), (.058, .062)], 18)
            LG = float(g._p0()[:, 2].max()); L_ = LG
            fn = (lambda LL: lambda t: (t.paint(t.ramp(t.z / LL, [(0, '#13243b'), (.45, '#0d1a2e'), (.68, '#1b5a80'), (.86, '#3fd0d0'), (1, '#eafff8')])), t.light(.3, smoothstep(-t.n[:, 1], .4, 1.) * (t.z / LL < .6), '#6f9fc0')))(L_)
            m.add(g.paint('#ffffff').use('stone').surface('smooth').tile('hide', plain=True).brush(fn), 'root')
            v = unit(e - k)
            for j, (a, l, w, up_) in enumerate(((0, 1.15, .13, .16), (.35, .85, .10, .42), (.62, .60, .08, .30))):     # the hoof has no end: it turns into wind
                o = e * (1 - a) + k * a
                m.add(wisp([o - v * .02, o + v * .10 * (j == 0) + A(q * .03, .16, .02), o + A(q * .08, l * .5, up_ * .30), o + A(q * .05, l, up_)], w, 0, .55 + .2 * j, .28, A(1, 0, 0)), 'root')
    rnd = np.random.default_rng(4)
    crest = [(0, -.46, 2.16), (0, -.66, 2.32), (0, -.84, 2.46), (0, -1.00, 2.58), (0, -1.14, 2.68)]
    for i, c in enumerate(crest):                                        # the mane: one great banner of northern light
        for s_ in (-1, 1):
            p = at('neck2' if i > 2 else 'neck1', c); l = 1.55 + .30 * i + rnd.uniform(-.15, .15); x = s_ * (.10 + .05 * i)
            m.add(wisp([p + A(0, .02, -.06), p + A(x, l * .28, .24 + .05 * i), p + A(x * 1.9, l * .62, .16 + .10 * i + .10 * s_), p + A(x * 1.4, l, .38 + .16 * i + .16 * s_)], .20 + .02 * i, 0, 1, .26, A(1, 0, 0)), 'root')
    p = at('head', (0, -1.16, 2.70)); m.add(wisp([p, p + A(.05, .10, .16), p + A(.02, .70, .30), p + A(.10, 1.25, .62)], .10, 0, .8, .3, A(1, 0, 0)), 'root')
    p = at('loin', (0, 1.04, 1.72))
    for i in range(6):
        a = (i - 2.5) / 2.5; l = 2.0 + .35 * math.cos(a * 1.4) + rnd.uniform(-.1, .1)
        m.add(wisp([p, p + A(a * .10, .36, .10 + a * .06), p + A(a * .26, l * .6, .10 + a * .30), p + A(a * .30, l, .34 + a * .62)], .21, 0, 1, .26, A(1, 0, 0)), 'root')
    done(d, key, {l: (lambda f: A(0, 0, .5, 0)) for l in m.legs}, yaw=66, pitch=-2, zoom=1.0)


# ================================================================ B: a mane of ice blades
def attefax_b():
    d = animal('attefax'); m, LEGS, ps = d['m'], d['LEGS'], d['ps']
    keep(m, lambda p: not p.fx and p.mat != 'hair')
    core = (0, -.52, 1.52); big = black_ice(core, .52, seed=3)
    for p in m.parts:
        n = sum(len(q) - 2 for q in p.f)
        if p.mat.startswith('glow'): continue
        b = bones_of(p); facet(p, 520 if n > 5000 else 330 if 'head' in b else 40 if any(x.startswith('ear') for x in b) else 190); p.mat, p.grain, p.art = 'gem', 0, big
    rnd = np.random.default_rng(7)
    for i, (c, n_) in enumerate((((0, -.30, 2.02), .62), ((0, -.44, 2.14), .82), ((0, -.58, 2.26), 1.00), ((0, -.72, 2.37), 1.12), ((0, -.86, 2.48), 1.14), ((0, -.99, 2.58), 1.02), ((0, -1.10, 2.66), .80))):
        for s_ in (-1, 0, 1):
            g = blade(A(*c) + A(s_ * .05, 0, -.10), (s_ * .34, .86 - .05 * i, .62 + .07 * i - .12 * abs(s_)), n_ * (1.55 if s_ == 0 else 1.05) * rnd.uniform(.88, 1.1), .27 if s_ == 0 else .19, .34, (1, 0, 0), .10)
            m.add(g.paint('#ffffff').use('gem').brush(shard_paint), 'neck2' if i > 3 else 'neck1')
    for i in range(9):
        a = (i - 4) / 4; g = blade((a * .05, 1.02 + .02 * abs(a), 1.70), (a * .42, .95, -.10 - .50 * (1 - abs(a)) + .34 * (i % 2)), 1.35 * rnd.uniform(.85, 1.1), .20, .34, (1, 0, 0), -.16); m.add(g.paint('#ffffff').use('gem').brush(shard_paint), 'loin')
    for f, (a, b, c, p) in LEGS.items():                                 # edges broken off at shoulder, elbow and hock; the hooves are points
        for i in range(5):
            w = -1.9 + i * .95; g = blade(d['FET'][f] + A(.02 * sin(w), .02 * cos(w), .05), (sin(w) * .55, cos(w) * .75 + .35, .70), .30 * rnd.uniform(.8, 1.2), .085, .4, (sin(w), cos(w), .1), .1); m.add(g.paint('#ffffff').use('gem').brush(shard_paint), f + '3.L', mirror=True)
        q = c if f == 'h' else b
        g = blade(q + A(0, .02 if f == 'h' else .05, .02), (.10, .90, .42), .42 if f == 'h' else .30, .12, .4, (1, 0, 0), .12); m.add(g.paint('#ffffff').use('gem').brush(shard_paint), f + '2.L', mirror=True)
    key = ps(body=(-44, 0, 0), at=(0, .22, .50), chest=(-7, 0, 5), loin=(13, 0, 0), neck=(10, 0, 6), head=(16, 0, 10), ear=20)
    st = {'f.L': (0, -.62, 1.62, 40), 'f.R': (0, -.42, 1.30, 72), 'h.L': (0, -.05, 0, 0), 'h.R': (0, .22, 0, 0)}
    done(d, key, {k: (lambda f, v=v: A(*v)) for k, v in st.items()}, yaw=52, pitch=-6, zoom=1.0)


# ================================================================ A: the mountain itself wakes up
def rock_(t, runes=True):
    n = t.n; k = np.clip(.35 + .45 * n[:, 2] - .15 * n[:, 0] + .25 * t.noise(.5, 3, 3), 0, 1)
    t.paint(t.ramp(k, [(0, '#10161f'), (.4, '#25303d'), (.75, '#4a5a69'), (1, '#8496a3')]))
    t.shade(.35, smoothstep(np.abs(np.sin(t.wz * 7 + 2 * t.noise(.8, 5))), .25, .0), '#0a0f16')
    t.paint('#eef6fb', smoothstep(n[:, 2], .55, .80) * smoothstep(t.wz + .3 * t.noise(.4, 8), 1.6, 2.2))
    d, rim, _ = t.cells(.62, 4, on=(t.wx, t.wy, t.wz), jitter=.95); near = np.exp(-(np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - A(0, .05, 1.35), axis=1) / 1.05) ** 2)
    t.shade(.8, smoothstep(rim, .10, .02), '#05080c').paint('#3affc0', smoothstep(rim, .050, .015) * smoothstep(near, .10, .45)).paint('#eafff8', smoothstep(rim, .022, .005) * smoothstep(near, .25, .6))


def steinbjorn_a():
    d = animal('steinbjorn'); m, ps = d['m'], d['ps']
    keep(m, lambda p: not p.fx and not any(b.startswith('h') and b[1:2] in 'abc' for b in bones_of(p)))
    pelt_ = {}
    for p in m.parts:                                                    # the coat turns to stone towards the rock
        if p.art and p.mat == 'stone':
            def art(t, fn=p.art):
                fn(t); c = [t.wx, t.wy, t.wz]; k = smoothstep(t.wy + .20 * t.noise(.35, 6), -.42, .02)
                rock_part(t, k)
            p.art = art

    def rock_part(t, k):
        q = np.clip(.4 + .4 * t.n[:, 2] + .2 * t.noise(.4, 3), 0, 1); d_, rim, _ = t.cells(.42, 9, on=(t.wx, t.wy, t.wz), jitter=.95)
        t.paint(t.ramp(q, [(0, '#141c26'), (.5, '#33414f'), (1, '#7d8f9c')]), k); e = smoothstep(t.wy, -.95, -.30) * smoothstep(t.wy, .9, .2)
        t.shade(.8, smoothstep(rim, .10, .02) * k, '#05080c').paint('#3affc0', smoothstep(rim, .052, .015) * e * smoothstep(k, .15, .6)).paint('#eafff8', smoothstep(rim, .022, .005) * e * smoothstep(k, .3, .8))
    m.size = 1.; key = ps(body=(-24, 0, 0), at=(0, -.32, .82), chest=(-4, 0, 6), neck=(16, 0, 10), head=(8, 0, 14), jaw=38, ear=22)
    # the cliff: a few huge broken blocks, a wall that leans back and a ledge under his paws
    rnd = np.random.default_rng(12)

    def block(c, s, r, seed, tris=46):
        g = ball((1, 1, 1), 20, 14); q = np.random.default_rng(seed); N = q.normal(size=(15, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); h = q.uniform(.62, .86, 15)
        for _ in range(2):
            for n_, a in zip(N, h): x = g.v @ n_ - a; g.v = g.v - np.outer(np.maximum(x, 0), n_)
        return g.scale(*s).rot(*r).move(*c)
    blocks = [((.10, 1.05, 1.45), (1.25, .95, 1.75), (-10, 0, 8), 1), ((-.85, .75, .95), (.85, .85, 1.35), (6, -10, 30), 2), ((1.05, .85, .80), (.85, .90, 1.15), (0, 12, -20), 3), ((.35, 1.35, 2.55), (.70, .62, 1.10), (-14, 6, 20), 4), ((-.55, 1.25, 2.15), (.60, .60, 1.00), (-6, -14, 0), 5),
              ((0, -.15, .32), (1.30, 1.25, .66), (0, 0, 10), 6), ((-.60, -1.15, .34), (.78, .70, .56), (0, 0, 40), 7), ((.75, -.75, .20), (.75, .60, .40), (0, 0, -25), 8), ((-.72, -1.95, .72), (.66, .72, 1.12), (4, 0, 15), 9), ((-.20, -1.45, .42), (.78, .70, .74), (0, 0, -30), 10)]
    R = fuse([block(*b) for b in blocks], .045, 0, 3000); R.v = R.v * [.82, .82, .84] + [0, .06, 0]; R.v[:, 2] = np.maximum(R.v[:, 2], 0); R.decimate(420); R.sharp = 1
    m.add(dens(R.paint('#ffffff').use('stone').tile('stone', plain=True).brush(rock_), 1.), 'root')
    S = Skin(R, far=4)
    for i, (x, z, s, w) in enumerate(((1.02, 1.10, .50, 0), (.62, 1.95, .46, 4), (.30, .62, .36, 3))):      # our own marks, cut into the wall and full of light
        p, n_ = S.ray((x * .7, .9, z), (x, -1.0, .1)); e = unit(np.cross(UP, n_)); u = np.cross(n_, e)
        for l in MARKS[w][0]:
            Q = [p + e * (a * s) + u * ((b - .5) * s) + n_ * .012 for a, b in (l if len(l) > 2 else [l[0], tuple(np.mean(l, axis=0)), l[1]])]
            m.add(tr(Q, [.024] * len(Q), 8, 4).paint('#8fffe0').use('glow:#3affc0'), 'root')
    st = {'f.L': (.30, -1.05, 1.62, -26), 'f.R': (-.10, -.78, .86, 4), 'h.L': (0, 0, .4, 0), 'h.R': (0, 0, .4, 0)}
    done(d, key, {k: (lambda f, v=v: A(*v)) for k, v in st.items()}, yaw=36, pitch=0, zoom=1.0)


# ================================================================ B: a burning rune for a heart
def steinbjorn_b():
    d = animal('steinbjorn'); m, ps, S = d['m'], d['ps'], d['S']
    FIRE, HOT = '#ff7a1e', '#ffe9b0'; core = (0, -.38, .60)
    keep(m, lambda p: not p.fx and not (p.w and p.grain and len(p.v) and p._p0()[:, 1].max() > 1.5 and p.mat == 'stone' and 'head' not in bones_of(p) and False))
    ink = black_ice(core, .42, FIRE, HOT, 5, .26); out = []
    for p in m.parts:
        b = bones_of(p); n = sum(len(q) - 2 for q in p.f)
        if p.mat.startswith('glow'): p.col[:, :3] = p.col[:, :3] * 0 + np.array(rgb('#ffd890')); p.mat = 'glow:#ff9a3c'; out.append(p); continue
        if p.mat == 'bone' and any(x.startswith('fc') for x in b): continue
        if p.mat != 'stone': out.append(p); continue
        if p.w[0] != 'map' and n < 1700 and 'head' not in b and not any(x[1:2] in 'abc' and x[0] in 'fh' for x in b): continue      # no locks of fur on ice
        if n < 1000 and 'head' in b: continue
        if n < 700: continue
        facet(p, 620 if n > 4500 and 'head' not in b else 460 if 'head' in b else 230); p.mat, p.grain, p.art = 'gem', 0, ink; out.append(p)
    m.parts[:] = out
    rnd = np.random.default_rng(3)
    for i, y in enumerate(np.linspace(-.86, .80, 8)):                    # the back: a ridge of ice like a mountain range, highest over the shoulders
        for s_ in (-1, 0, 1):
            h, n_ = S.ray((0, y, 1.1), (s_ * .62, 0, 1)); l = (1.05 * math.exp(-((y + .38) / .55) ** 2) + .34) * (1 if s_ == 0 else .72) * rnd.uniform(.88, 1.12)
            m.add(blade(h - n_ * .06, n_ * .8 + A(s_ * .12, .75, .10), l, .30 if s_ == 0 else .24, .42, (1, 0, 0), .10).paint('#ffffff').use('gem').brush(shard_paint), 'chest' if y < -.1 else 'body' if y < .3 else 'loin')
    L = d['LEG']['f']
    for i in range(4):                                                   # forearms: broken edges
        z = .34 + .13 * i; o = A(.44, -.50 + .03 * i, z); m.add(blade(o, (.35, .85, .55), .40 + .06 * i, .15, .42, (1, 0, 0), .1).paint('#ffffff').use('gem').brush(shard_paint), 'fb.L', mirror=True)
    for i in range(5):                                                   # claws like sickles
        x = (i - 2) * .8; o = L[3] + A(x * .185 * .53, -.30, .10); m.add(blade(o, (x * .06, -1, -.45), .50 - .04 * abs(i - 2), .085, .5, (1, 0, 0), .30).paint('#ffffff').use('gem').brush(shard_paint), 'fc.L', mirror=True)
    p, n_ = S.ray((0, -.30, 1.0), (0, -.30, -1)); e = A(1, 0, 0); u = unit(np.cross(n_, e)); u = u if u[2] > 0 else -u; s = .80      # the rune in the open chest
    for l in MARKS[0][0]:
        Q = [S.near(p + e * (a * s) + u * ((b - .5) * s))[0] + n_ * .035 for a, b in (l if len(l) > 2 else [l[0], tuple(np.mean(l, axis=0)), l[1]])]
        m.add(tr(Q, [.034] * len(Q), 10, 4).paint('#ffd48a').use('glow:#ff8a2a'), 'chest')
    m.add(ball((.075, .05, .075), 14, 10).move(*(p + n_ * .04)).paint('#fff2cc').use('glow:#ffb84a'), 'chest')
    key = ps(body=(-54, 0, 0), at=(0, .10, .54), chest=(-8, 0, 0), loin=(22, 0, 0), neck=(27, 0, 6), head=(28, 0, 8), jaw=40, ear=22)
    st = {'f.L': (.78, -.50, 1.62, -18), 'f.R': (-.50, -.62, 1.05, -10), 'h.L': (.14, -.10, 0, 0), 'h.R': (-.14, .06, 0, 0)}
    done(d, key, {k: (lambda f, v=v: A(*v)) for k, v in st.items()}, yaw=20, pitch=-6, zoom=1.0)


# ================================================================ C and D: no bear any more
def bare_():
    m = Beast('steinbjorn', 'Steinbjorn', deck='Norse', attribute='EARTH', type='Rock', level=5, role='medium', atk=2000, defense=2400, accent='#3affc0', range='melee', reach=3.8, lore='.'); m.aim, m.budget = 0, 10 ** 6
    m.bone('root', (0, 0, 0), (0, 0, .3)); m.stance({})
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))): m.move(n, 10, {0: {}, 10: {}}, soft=[], **e)
    return dict(m=m)


ROCK = [(0, '#0b1118'), (.35, '#1d2834'), (.65, '#3c4c5a'), (.88, '#71838f'), (1, '#a9bac4')]


def basalt(core, rad, size=.50, seed=1, fire='#3affc0', hot='#eafff8', snow=9.):
    """Dark broken rock: every plane its own tone, fine grain, chipped pale edges; the light of `core` shows in the cracks, strongest near it."""
    def fn(t):
        n = t.n; h = np.abs(np.sin(np.round(n[:, 0] * 5) * 12.9 + np.round(n[:, 1] * 5) * 78.2 + np.round(n[:, 2] * 5) * 37.7) * 43758.5) % 1; g3 = t.noise(.10, 7, 3)
        t.paint(t.ramp(np.clip(.34 + .34 * n[:, 2] - .12 * n[:, 0] + .22 * (h - .5) + .10 * g3 + .12 * t.noise(.6, 2), 0, 1), ROCK)).raise_(.010, g3)
        t.paint('#eef7fc', smoothstep(n[:, 2] + .25 * g3, .62, .85) * smoothstep(t.wz, snow, snow + .3))
        q = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - A(*core), axis=1); g = np.exp(-(q / rad) ** 2)
        d, rim, _ = t.cells(size, seed, on=(t.wx + .10 * t.noise(.25, 4), t.wy, t.wz + .10 * t.noise(.25, 5)), jitter=.95); w = .018 + .035 * g
        c = rim / w
        t.shade(.85, smoothstep(c, 2.6, .8), '#04070b').raise_(-.02, smoothstep(c, 2.2, 1.)).paint(fire, smoothstep(c, 1., .35) * smoothstep(g, .06, .30)).paint(hot, smoothstep(c, .45, .1) * smoothstep(g, .2, .6)).light(.30, smoothstep(c, 5., 1.) * g, fire)
        t.shade(.5, t.hollow, '#04070b')
    return fn


def rocky(g, tris, fn, k=1.):
    g.decimate(tris); g.sharp = 1
    return dens(g.paint('#ffffff').use('stone').tile('stone', plain=True).brush(fn), k)


def lump(c, s, r, seed):
    g = ball((1, 1, 1), 20, 14); q = np.random.default_rng(seed); N = q.normal(size=(15, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); h = q.uniform(.62, .86, 15)
    for _ in range(2):
        for n_, a in zip(N, h): x = g.v @ n_ - a; g.v = g.v - np.outer(np.maximum(x, 0), n_)
    return g.scale(*s).rot(*r).move(*c)


def steinbjorn_c():
    """A stone bear's paw as large as a house strikes up out of the ground and comes down on us; five blades for claws."""
    d = bare_(); m = d['m']; core = (0, -.05, 2.10); pa = [tr([(0, 1.05, -.45), (0, 1.12, .45), (0, .92, 1.35), (0, .48, 2.05), (0, -.08, 2.42)], [(1.02, .92), (.88, .78), (.80, .68), (.84, .58), (.92, .48)], 24)]
    pa.append(ball((.98, .52, .46), 24, 16).rot(-30, 0, 0).move(0, -.30, 2.38)); TO = []
    for i in range(5):                                                   # toes: thick knuckles, spread like a fan
        x = (i - 2) * .47; y = -.62 + .10 * abs(i - 2) ** 1.4; z = 2.50 - .10 * abs(i - 2)
        pa += [ball((.27, .40, .30), 18, 12).rot(-18, 0, -(i - 2) * 9).move(x, y, z), ball((.20, .27, .22), 16, 10).rot(20, 0, -(i - 2) * 11).move(x * 1.12, y - .36, z - .10)]
        TO.append(A(x * 1.15, y - .50, z - .12))
    paw = fuse(pa, .040, 3, 9000); paw.v[:, 2] = np.maximum(paw.v[:, 2], 0)
    m.add(rocky(paw, 1500, basalt(core, .95, .52, 3)), 'root')
    for i, o in enumerate(TO):                                           # the claws: long sickles of black steel with a bright edge
        w = .20; l = 1.75 - .18 * abs(i - 2); a = (i - 2) * .10; q = np.linspace(0, 1, 15); C = np.stack([o[0] + l * a * q, o[1] + .10 - l * (.62 * np.sin(q * 1.35)), o[2] + .06 + l * (.10 * np.sin(q * 3) - .95 * q ** 1.9)], 1); T, S_, N_ = frame_along(C, np.tile(A(1, 0, 0), (15, 1)))
        rows = []
        for j in range(15):
            r = w * (1 - q[j] ** 2.2) ** .75 + .003; rows.append(np.array([C[j] + A(1, 0, 0) * .32 * r * u + unit(np.cross(T[j], A(1, 0, 0))) * r * v for u, v in ((0, 1.), (.8, .35), (.55, -.55), (0, -1.15), (-.55, -.55), (-.8, .35))]))
        g = _kit._stitch(rows, True, 25); g.p0 = np.stack([np.concatenate([np.tile([1, .35, -.55, -1.15, -.55, .35], 15), [0, 0]])[:len(g.v)], 0 * g.v[:, 0], np.concatenate([np.repeat(q, 6), [0, 1]])[:len(g.v)]], 1)

        def claw(t):
            v = t.x; t.paint(t.ramp(np.clip(.30 + .30 * t.n[:, 2] + .35 * t.z - .1 * t.n[:, 0], 0, 1), [(0, '#070c12'), (.5, '#273441'), (1, '#6c8292')]))
            e = np.maximum(smoothstep(v, -.72, -1.02), smoothstep(v, .86, .98) * .5); t.paint('#e9f6fd', e).light(.5, smoothstep(t.z, .75, 1.), '#ffffff').shade(.4, t.band(v, -.55, .05, .05), '#04070b')
            t.paint('#3affc0', smoothstep(t.z, .16, .02) * .8)
        m.add(dens(g.paint('#ffffff').use('metal').tile('brushed', plain=True).brush(claw), 1.3), 'root')
    G = []                                                               # the ground breaks: slabs stand up all round the arm
    rnd = np.random.default_rng(5)
    for i in range(11):
        a = 2 * pi * i / 11 + .2; r = 1.42 + .25 * rnd.random(); h = rnd.uniform(.50, 1.0) * (1.15 if cos(a) > 0 else .75); G.append(lump((r * sin(a), .95 + r * .92 * cos(a), h * .30), (.40, .24, h), (0, 0, 0), i + 3).move(0, -.95 - r * .92 * cos(a), 0).move(-r * sin(a), 0, 0).rot(24, 0, -math.degrees(a)).move(r * sin(a), .95 + r * .92 * cos(a), 0))
    G.append(lump((0, .95, -.05), (1.95, 1.85, .30), (0, 0, 0), 40))
    g = fuse(G, .045, 0, 4000); g.v[:, 2] = np.maximum(g.v[:, 2], 0); m.add(rocky(g, 620, basalt((0, .95, .15), 1.15, .60, 8)), 'root')
    done(d, {}, None, yaw=27, pitch=3, zoom=1.0)


def steinbjorn_d():
    """The old ring itself: seven standing stones that open like a shell round one cold light."""
    d = bare_(); m = d['m']; core = A(0, 0, 1.55); n = 7
    for i in range(n):
        a = 2 * pi * i / n; f = .5 + .5 * cos(a - pi)               # f 1: the stones towards us, lower and further open
        H = 3.10 - 1.35 * f + .16 * math.sin(i * 2.7); W0 = .53; lean = 23 + 20 * f; sk = (-1) ** i * .16; q = np.linspace(0, 1, 15); rows = []
        wd = np.interp(q, [0, .10, .35, .80, .93, 1], [.30, .55, .95, .92, .74, .34]) * W0; th = np.interp(q, [0, .15, .6, 1], [.12, .24, .24, .13]); z = q * H
        out_ = .30 + np.tan(np.radians(lean)) * z * (1 - .46 * q ** 1.6) ; wob = np.random.default_rng(i).uniform(-.03, .03, (15, 8))
        for j in range(15):
            c = [(-1, .10), (-.72, .85), (0, 1.15), (.72, .85), (1, .10), (.72, -.45), (0, -.30), (-.72, -.45)]
            rows.append(np.array([(u * wd[j] * (1 + wob[j, k]), out_[j] + v * th[j] + wob[j, k] * .5 + .10 * (u * wd[j]) ** 2 * -1, z[j] + wob[j, (k + 3) % 8] * .7 + sk * u * smoothstep(q[j], .72, 1.)) for k, (u, v) in enumerate(c)]))
        g = _kit._stitch(rows, True, 24); g.subdiv(1, True) if False else None; p0 = g.v.copy(); g.rot(0, 0, -math.degrees(a)); g.move(0, 0, .22); g.p0 = p0
        ink = basalt(core, .62, .62, i + 2)

        def stone_(t, H=H, i=i, W0=W0):
            ink(t); x, z_ = t.x, t.z; ax = np.interp(z_, [0, H], [0, 0]); rr = np.hypot(t.wx, t.wy); nin = -(t.n[:, 0] * t.wx + t.n[:, 1] * t.wy) / np.maximum(rr, .01)
            ins = smoothstep(nin, .05, .45); dd = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - core, axis=1)
            t.paint(t.ramp(np.clip(dd / 1.9, 0, 1), [(0, '#eafff8'), (.35, '#5fe9d8'), (.65, '#1d7f98'), (1, '#0f2c44')]), ins * .85)                   # the inner side lies in the light
            out = 1 - smoothstep(nin, -.35, .05); P_ = Pad(t, x, z_, out)
            e = P_.line([(-W0 * .50, H * .22), (-W0 * .74, H * .45), (-W0 * .68, H * .70), (0, H * .82), (W0 * .66, H * .72), (W0 * .74, H * .45), (W0 * .50, H * .22)], .034); t.paint(PALE1, e).raise_(-.012, e)
            shine(t, mark(t, P_, i, 0, H * .52, H * .36, 0, .052), mark(t, P_, i, 0, H * .52, H * .36, 0, .13), '#3affc0', '#eafff8', -.02)
        m.add(dens(g.paint('#ffffff').use('stone').tile('stone', plain=True).brush(stone_), 1.), 'root')
    rg = lathe([(.44, .34), (.60, .30), (.66, .42), (.70, .60), (.64, .76), (.52, .80), (.46, .60)], 48, 3, 180)                                  # one iron ring holds them, with the endless line on it
    g = rg

    def ring_i(t):
        iron(t, np.full(len(t.p), .5)); a = np.arctan2(t.wx, t.wy); belt(t, (a / (2 * pi) + .5) * 2 * pi * .68, t.wz - .555, .125, 3, line=.022, deep=.018, count=(8, 2 * pi * .68), area=smoothstep(np.hypot(t.wx, t.wy), .60, .63))
    m.add(dens(g.paint('#ffffff').use('metal').brush(ring_i), 1.5), 'root')
    m.add(rocky(fuse([lump((0, 0, .20), (.70, .70, .50), (0, 0, 0), 5)], .04, 0, 800), 90, basalt(core, .9, .4, 6)), 'root')
    m.add(ball((.40, .40, .40), 28, 20).move(*core).paint('#f4fffc').use('glow:#8ffbe8'), 'root')
    for r, tl in ((.62, (24, 14)), (.78, (-30, -22))):                    # two thin rings of light turn round it
        t_ = np.linspace(0, 2 * pi, 49); P = np.stack([r * np.cos(t_), r * np.sin(t_), 0 * t_], 1); g = tube(P, [.020] * 49, 8, 1, sharp=180).rot(tl[0], tl[1], 0).move(*core); m.add(g.paint('#8ffbe8').use('glow:#3affc0'), 'root')
    done(d, {}, None, yaw=0, pitch=13, zoom=1.0)


globals()[WHAT]()
