"""Drafts of Masquerin and Alarin, stills only: python blender/decks/draft3/hero.py <slug>_<a|b> --out=build/draft/<slug>_<a|b> [--texture=1024]
The body takes its pose; whatever flies or stands round it is built in place, on one bone of its own that lies far away at rest (so no false shadows)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import decks.hero_armour as K_
WHO = sys.argv.pop(1)
DK = ('#0b0b14', '#1b1b2a', '#4a4a64') if WHO[0] == 'm' else ('#0a1226', '#16294d', '#4d74b0')
K_.WHITE_D, K_.WHITE, K_.WHITE_L = DK                                # no white face, no white gloves
K_.FORM['base'] = K_.FORM['wing'] = DK
from decks.hero_armour import *
from forge import Geo

rnd = np.random.RandomState(5)
OFF = A(0, 40, 0)
wing = WHO[0] == 'a'
m = Hero(WHO.replace('_', ''), WHO, 'wing' if wing else 'base', H=2.3, build=dict(mix=.80, wide=1.0, legs=1.15, jaw=.28, heads=8.0, arm=1.04))
m.budget = 200000
U, P_ = m.U, m.P
ST = ('#101c3a', '#3a66a8', '#e8f6ff')                               # steel of the wings
IV = ('#a08f7c', '#efe4cf', '#fffaf0')
GD = ('#6e4a16', '#c89a3c', '#ffe6a0')
m.shoe, m.trim_, m.c2, m.star = DK, ('#9fd4ff' if wing else MAG), DK, .55
m.body(hands=(150, 150), thigh=False, out=.20, clasp=1.15, scarf=0, hand=1.08, slim=.92, yoke=False, wraps=False)
m.bone('set', (0, 0, 0), (0, 0, .2))
at_ = lambda p, b, v: np.array(m._D(p, b) @ Vector(np.asarray(v, float)))


def put(g):
    g.v = g.v + OFF; return m.add(g, 'set')


def still(p, yaw, pitch, **kw):
    p['set'] = dict(loc=tuple(-OFF)); m.stance(p) if hasattr(m, 'stance') else None
    m.play('idle', 2, {0: p, 2: p}, step=1)
    m.finish(card=dict(clip='idle', frame=0, yaw=yaw, pitch=pitch, zoom=.98, fov=32, **kw), ao_tint=HOLLOW, ao=.35)


def steel(t, S, c=None, hot='#bfe6ff'):
    """One sword of a wing: dark along the back, a ground edge that catches the light, a thin line of cold light at the root."""
    c = c or ST
    t.paint(t.ramp(S.v, [(0, c[0]), (.35, c[0]), (.8, c[1]), (1, c[1])])); t.light(.22, sstep(S.u, -.1, .1) * .8, c[2])
    t.paint(c[2], t.soft(.045 * U - S.d) * sstep(S.v, .10, .3)); t.paint(hot, t.soft((.055 - np.abs(S.u)) * .3 * U) * (S.v < .55) * (1 - S.v * 1.6))


def armour(low=None):
    m.cuirass(DK, c_low=low or DK); m.collar_(DK, h=.46)
    for q in (1, -1):
        m.leg_(q, DK, c_top=low or DK); m.vambrace_(q, DK, elbow=.95, w=.26)


def cap(u, v):
    au = np.abs(u); phi = 14 + 32 * sstep(au, .0, .60) * (1 - v) - 40 * sstep(au, .60, .98) * (1 - v) + 170 * v
    az, el = m.over(u * (1.26 - .10 * v), phi)
    return az, el, .055 + .17 * np.exp(-((v - .02) / .05) ** 2) * (1 - .6 * au) + .06 * np.maximum(1 - au / .12, 0)


def cloak(c, a0, a1, R, tips, lining, out=('#07070d', '#14131d', '#2b2938'), fwd=1.6, wave=.30, turn=0.):
    """A cloak torn open by the wind: a fan of cloth round the nape c, from angle a0 to a1 (degrees, 0 = his left, 90 = up), its hem in points."""
    ct, st = cos(np.radians(turn)), sin(np.radians(turn))

    def fn(u, v):
        w = (u + 1) / 2; a = np.radians(a0 + (a1 - a0) * w); k = w * tips
        r = .30 + (R(w) * (.93 + .05 * np.cos(k * 2 * pi + .6) + .035 * np.cos(k * 5.3 * pi)) - .30) * v; edge = np.abs(u)
        x, z = cos(a) * r, sin(a) * r; y = .55 + .35 * v - fwd * edge ** 2.5 * v ** 1.3 + wave * np.cos(k * 2 * pi) * v ** .8 * .8 - .25 * sin(v * 5 + w * 6) * v
        return np.stack([c[0] / U + x * ct - y * st, c[1] / U + x * st + y * ct, c[2] / U + z], -1) * U

    def art(t, S):
        w = (S.u + 1) / 2 * tips; f = np.cos(w * 2 * pi); inn = S.out
        t.paint(t.ramp(S.v, [(0, lining[2]), (.30, lining[1]), (.75, lining[0]), (1, '#12040c')])); t.shade(.55, sstep(f, .0, 1.) * sstep(S.v, .05, .4), '#16020e'); t.light(.25, sstep(-f, .75, 1.) * (1 - S.v), lining[2])
        t.paint(t.ramp(S.v, [(0, out[1]), (1, out[0])]), 1 - inn); t.light(.2, (1 - inn) * sstep(f, .7, 1), out[2]); t.paint(out[1], t.soft(.10 * U - S.d))
    put(slate(outward(fn, (0, -1, 0)), 16 * tips, 18, .03 * U, art, bevel=.004, sharp=180, mat='cloth'))


def frame_to(n, roll=0.):
    """Axes of a thing that looks along n: its right, its up, n; rolled in its own plane."""
    n = unit(n); x = unit(np.cross(A(0, 0, 1), n)); y = np.cross(n, x); r = np.radians(roll)
    return np.array([x * cos(r) + y * sin(r), y * cos(r) - x * sin(r), n])


def mask(c, n, s, roll, col, mood):
    """A mask without anyone behind it: long, its chin a blade, two burning cuts for eyes. mood: how the eyes slant and whether it has a mouth."""
    R = frame_to(n, roll); c = np.asarray(c, float)
    w = lambda v: np.interp(v, [0, .10, .34, .62, .85, 1], [.015, .13, .40, .52, .47, .20])

    def fn(u, v):
        x = u * w(v) * 1.0; z = -1.02 + 1.75 * v + .16 * np.abs(u) ** 2 * (v > .8) * (v - .8) * 5
        y = .42 * np.sqrt(np.maximum(1 - .80 * u * u, 0)) * (.35 + .65 * sin(pi * np.clip(v * .8 + .15, 0, 1))) + .10 * np.exp(-(u / .16) ** 2) * np.exp(-((v - .50) / .13) ** 2)
        return c + (x[..., None] * R[0] + z[..., None] * R[1] + y[..., None] * R[2]) * s * U
    g = slate(outward(fn, R[2]), 18, 22, .035 * s * U, None, bevel=.05, sharp=60); loc = lambda t: (np.stack([t.wx, t.wy, t.wz], 1) - OFF - c) @ R.T / (s * U)

    def art(t, S):
        q = loc(t); x, z = q[:, 0], q[:, 1]; ax = np.abs(x); px = s * U
        t.paint(t.ramp(z, [(-1, col[0]), (-.2, col[1]), (.5, col[2])])); t.shade(.35, sstep(ax, .25, .5), '#2a1030')
        d = z - (.10 + mood[0] * (ax - .24)); e = t.soft((.085 * np.sqrt(np.maximum(1 - ((ax - .25) / .17) ** 2, 0)) - np.abs(d)) * px)
        t.paint('#08040a', t.soft((.15 * np.sqrt(np.maximum(1 - ((ax - .25) / .23) ** 2, 0)) - np.abs(d)) * px)); t.paint(LIT, e); t.paint('#ffd0e8', t.soft((.035 * np.sqrt(np.maximum(1 - ((ax - .25) / .12) ** 2, 0)) - np.abs(d)) * px))
        if mood[1]:
            y = z + .50 - mood[1] * ax * ax; t.paint('#08040a', t.soft((.045 - np.abs(y)) * px) * (ax < .26))
        t.paint(MAG, t.soft((.028 - np.abs(x)) * px) * (z > .38)); t.paint('#0c0810', 1 - S.out)
    g.brush(lambda t: art(t, Sheet(t, g))); put(g)


if WHO == 'masquerin_a':                                             # the cloak flies open, and out of it comes a storm of masks
    armour(); m.cap_(cap, m.plate(DK, trim=MAG, tw=.05), nu=22, nv=16)
    p = m.fight(-1, .75, 1.45, 14, 12, (0, 0)); c = at_(p, 'chest', P_['chest'])
    m.place(p, 'arm.L', Vector(c + A(2.05, -.35, 1.55) * U), (1, .4, -.6)); m.place(p, 'arm.R', Vector(c + A(-1.15, -2.0, -.10) * U), (-1, .3, -.5)); p['head'] = (-6, 0, -4)
    nk = at_(p, 'chest', P_['neck'])
    cloak(nk, 96, -168, lambda w: np.interp(w, [0, .12, .3, .5, .72, .9, 1], [6.9, 7.3, 6.4, 5.5, 5.3, 4.2, 2.6]), 8, ('#4a0630', '#b0145c', '#ff5aa0'), fwd=1.9, turn=12)
    pal = (IV, IV, ('#0b0b14', '#23222f', '#5a5872'), IV, GD, IV, ('#5a0a34', '#c01a68', '#ff7ab8'))
    C = spline(np.array([(2.6, .2, 3.9), (1.9, -.6, 3.2), (.4, -1.0, 2.7), (-1.5, -1.3, 1.6), (-3.0, -1.9, -.3), (-3.3, -2.6, -2.2)]), 20)
    n, had = 19, []                                                           # they pour out of the lining over his head, and the stream comes down towards us and widens
    for i in range(n):
        k = i / (n - 1); s_ = .36 + .74 * k ** 1.3
        for _ in range(400):                                         # room between them, and his face and heart stay free
            q = c / U + C[int(k ** .85 * (len(C) - 1))] + rnd.uniform(-1, 1, 3) * A(1.5, .5, 1.5) * (.35 + .95 * k); h = q - c / U; e_ = A(h[0] * .92 - h[1] * -.4, 0, h[2])
            if q[2] > .9 and np.hypot(e_[0], h[2] - 1.5) > .75 + s_ * .8 and np.hypot(e_[0], h[2]) > .8 + s_ * .8 and all(np.hypot(e_[0] - b_[0], e_[2] - b_[2]) > .78 * (s_ + w_) for b_, w_ in had): break
        had.append((e_, s_)); mask(q * U, A(rnd.uniform(-.3, .9), -1.2, rnd.uniform(-.3, .45)), s_, -38 + rnd.uniform(-38, 38), pal[i % 7], ((.75, 0), (.45, -1.6), (-.35, 1.4), (.9, 1.6))[i % 4])
    still(p, 24, 4)

if WHO == 'masquerin_b':                                             # half of him is here, the other half is a mirror that bursts, and every piece shows another form
    from PIL import Image
    armour(); m.cap_(cap, m.plate(DK, trim=MAG, tw=.05), nu=22, nv=16)
    p = m.fight(-1, .40, 1.25, 20, 8, (0, 0)); c = at_(p, 'chest', P_['chest'])
    m.place(p, 'arm.R', Vector(c + A(-1.75, -1.35, .55) * U), (-1, .4, -.7)); p['head'] = (-4, 0, -6)
    for b in ('upper.L', 'fore.L', 'hand.L', 'thigh.L', 'shin.L', 'foot.L'): p[b] = dict(rot=p.get(b, (0, 0, 0)) if not isinstance(p.get(b), dict) else p[b].get('rot', (0, 0, 0)), scale=.002)
    pic = []
    for s_, bx in (('aurorin', (.42, .0, 1., .55)), ('cinderin', (.2, .02, .85, .62)), ('galerin', (.1, .1, .9, .75)), ('lancerin', (.2, .1, .95, .8)), ('murarin', (.1, .05, .9, .7))):
        im = Image.open(os.path.join(os.path.dirname(K_.__file__), '..', '..', 'assets', 'monsters', s_, s_ + '_art.png')).convert('RGBA'); b = im.getchannel('A').point(lambda v: 255 * (v > 200)).getbbox() or (0, 0, *im.size); im = im.crop(b)
        bg = Image.new('RGBA', im.size, '#24163e'); bg.alpha_composite(im); q = np.asarray(bg.convert('RGB'), np.float32) / 255; pic.append(np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4).astype(np.float32))
    FY = ((.70, .15), (.51, .23), (.49, .13), (.66, .17), (.37, .18))    # where the face is in each picture
    N = 15; ctr = A(1.62, -.55, 4.2); seeds = []                      # cells round the middle, small near the break, large outside
    while len(seeds) < N:
        q = A(rnd.uniform(-1.3, 3.4), rnd.uniform(-4.2, 5.0))
        if all(np.hypot((q - s)[0] * 1.9, (q - s)[1]) > 1.62 for s in seeds): seeds.append(q)

    def cell(i):
        a = np.linspace(0, 2 * pi, 40, endpoint=False); poly = np.stack([2.35 * np.sign(cos(a)) * np.abs(cos(a)) ** .6 + 1.05, 4.55 * np.sign(sin(a)) * np.abs(sin(a)) ** .75 + .4], 1)
        for j, s in enumerate(seeds):
            if j == i: continue
            d = s - seeds[i]; h = d @ (s + seeds[i]) / 2; out = []
            for a_, b_ in zip(poly, np.roll(poly, -1, 0)):
                fa, fb = a_ @ d - h, b_ @ d - h
                if fa <= 0: out.append(a_)
                if fa * fb < 0: out.append(a_ + (b_ - a_) * fa / (fa - fb))
            poly = np.array(out)
            if len(poly) < 3: return None
        keep = [q for q, r in zip(poly, np.roll(poly, -1, 0)) if np.hypot(*(q - r)) > .06]; return np.array(keep)
    for i in range(N):
        pg = cell(i)
        if pg is None or len(pg) < 3: continue
        mid = pg.mean(0); far = np.clip((mid[0] + .7) / 3.6, 0, 1); loc = pg - mid
        R = frame_to(A(.40 + .5 * far * rnd.uniform(-.6, 1), -1, rnd.normal(0, .06 + .26 * far)), rnd.normal(0, 1 + 15 * far) - 16 * far * np.sign(mid[1]))
        pos = ctr + A(mid[0] * (1 + .50 * far), -.35 - 1.1 * far * rnd.uniform(.2, 1.2) + .9 * far, mid[1] * (1 + .22 * far) + .30 * far); pos[2] = max(pos[2], -loc[:, 1].min() + .15)
        th, n_ = .10, len(loc); L2 = loc * .93
        ring_ = [np.c_[loc, np.zeros(n_)], np.c_[L2, np.full(n_, th * .5)], np.c_[loc, np.full(n_, -th)]]
        V = np.vstack([*ring_, [[0, 0, th * .5]], [[0, 0, -th]]]); F = []
        for j in range(n_):
            j2 = (j + 1) % n_; F += [(j, j2, n_ + j2, n_ + j), (2 * n_ + j, 2 * n_ + j2, j2, j), (n_ + j, n_ + j2, 3 * n_), (2 * n_ + j2, 2 * n_ + j, 3 * n_ + 1)]
        g = Geo((V @ R + pos) * U, F, mat='bone', sharp=20); im = pic[i % 5]

        def art(t, i=i, R=R, pos=pos, im=im, mid=mid, pg=pg, th=th):
            q = (np.stack([t.wx, t.wy, t.wz], 1) - OFF) @ R.T / U - R @ pos; h_, w_ = im.shape[:2]
            zoom = 5.2; y = FY[i % 5][1] - q[:, 1] / zoom; x = FY[i % 5][0] + q[:, 0] / zoom * h_ / w_
            c_ = im[np.clip((y * h_).astype(int), 0, h_ - 1), np.clip((x * w_).astype(int), 0, w_ - 1)]; ok = (x > 0) * (x < 1) * (y > 0) * (y < 1)
            t.paint('#24163e'); t.paint(c_ * np.array([.80, .72, 1.0], np.float32), ok * 1.); gl = np.exp(-(((q[:, 0] + q[:, 1] * .6 + mid[0]) % 1.7 - .8) / .12) ** 2); t.light(.35, gl, '#cfe4ff')
            t.paint('#ff7ab8', (q[:, 2] < th * .42) * (q[:, 2] > -th * .9)); t.paint('#1b1030', (q[:, 2] <= -th * .9) * 1.)
        put(g.brush(art))
    still(p, 20, 3)

if wing:
    armour(); m.cap_(cap, m.plate(DK, trim='#9fd4ff', tw=.05), nu=22, nv=16); ANG[0] = True


def swords(root, arm, tipdirs, lens, nrm, w=.34):
    """A wing of swords: arm = points of its bent arm, from the back outwards; one long blade for each direction."""
    root = np.asarray(root, float) / U; C = spline(np.array(arm, float), 12); n = len(tipdirs)
    put(blade((C[::3] + root) * U, nrm, [(0, .22 * U), (.5, .30 * U), (1, .10 * U)], th=.13 * U, ridge=.12 * U, nu=8, nv=18, art=m.plate(DK, trim='#9fd4ff', tw=.07)))
    for i, (d, l) in enumerate(zip(tipdirs, lens)):
        k = i / max(n - 1, 1); q = C[int(round(k * (len(C) - 1)))] + root + unit(nrm) * (-.10 - .05 * (i % 2)); d = unit(d)
        P = np.array([q - d * .15, q + d * l * .5 + unit(nrm) * .10, q + d * l])
        put(blade(P * U, nrm, [(0, w * .55 * U), (.08, w * U), (.72, w * .82 * U), (1, .01 * U)], [(0, w * .55 * U), (.08, w * U), (.86, w * .70 * U), (1, .01 * U)], th=.06 * U, ridge=.07 * U, nu=6, nv=16, art=steel))


def lance(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); n = unit(np.cross(d, A(0, 0, 1))); up = np.cross(n, d); L = np.linalg.norm(b - a)
    for nn in (n, up): put(blade(np.array([b - d * .42 * L, b - d * .2 * L, b]) * U, nn, [(0, .05 * U), (.16, .34 * U), (.5, .20 * U), (1, .008 * U)], th=.10 * U, ridge=.10 * U, nu=6, nv=16, art=steel))
    g = pod([(0, .07 * U, .07 * U), (.03 * L * U, .11 * U, .11 * U), (.06 * L * U, .075 * U, .075 * U), (.62 * L * U, .085 * U, .085 * U)], 14, 2., 1, .02 * U); B = np.array([n, up, d]); g.v = g.v @ B + a * U
    put(g.brush(lambda t: t.paint(tone3(t, DK)).paint('#9fd4ff', t.band(t.z, .06 * L * U, .05 * U))))


if WHO == 'alarin_a':                                                # he dives, lance first, and every feather is a sword
    p = {}; lean, turn = 58, -8
    p['hips'] = dict(rot=(lean, 0, turn), loc=(0, 0, 2.6 * U)); p['chest'] = (-6, 0, 0); p['neck'] = (-24, 0, 0); p['head'] = (-26, 0, 8); p['shout'] = dict(scale=.001)
    hp = m._D(p, 'hips')
    for n, q, o, w in (('leg.R', -1, (-.10, 3.05, 1.05), 100), ('leg.L', 1, (.10, 1.65, .45), 85)): m.place(p, n, hp @ Vector(P_['thigh'] * [q, 1, 1]) + Vector(o) * U, (q * .3, -.6, -1), quat((w, 0, 0)))
    c = at_(p, 'chest', P_['chest']) / U; d = unit(A(.06, -.86, -.50)); g0 = c + A(-.55, -1.25, -.95)
    m.hold(p, -1, g0 * U, d, A(1, 0, 0), (-1, .4, .3)); m.hold(p, 1, (g0 + d * -1.15 + A(.05, 0, 0)) * U, d, A(-1, 0, 0), (1, .6, .3))
    lance(g0 - d * 3.0, g0 + d * 5.0); bk = at_(p, 'chest', P_['chest'] + A(0, .75, .55) * U)
    for q in (1, -1):
        dirs = [A(q * cos(a), .30 + .55 * k, sin(a)) for k, a in ((i / 8, np.radians(58 - 88 * i / 8)) for i in range(9))][::-1]
        swords(bk, [(q * .25, 0, 0), (q * 1.3, .15, 1.15), (q * 2.7, .35, 1.75), (q * 3.6, .55, 1.65)], dirs, np.linspace(2.5, 5.0, 9), A(q * .12, -.9, .35))
    still(p, 20, -4)

if WHO == 'alarin_b':                                                # he has landed on one knee: one wing a wall of swords before him, the other still up like a crest
    p = m.kneel(20, 24, 1., 4); bk = at_(p, 'chest', P_['chest'] + A(0, .75, .55) * U)
    c = at_(p, 'chest', P_['chest']) / U
    m.place(p, 'arm.R', Vector((c + A(-1.25, -.95, -.55)) * U), (-1, .4, -.4))
    dirs = [A(-.95 + .13 * i, .32, .30 + .16 * i) for i in range(9)]
    swords(bk, [(-.25, 0, 0), (-1.0, .25, 1.0), (-.95, .4, 2.1), (-.2, .5, 2.7)], dirs, np.linspace(3.6, 5.6, 9), A(.15, -1, .15), .36)
    J = [(bk / U + A(.25, 0, 0)), (bk / U + A(1.5, .1, 1.1)), A(2.75, -.45, 5.3), A(2.3, -2.0, 4.0), A(1.2, -2.8, 3.0)]
    n = 8; D = spline(np.array(J[1:]), 12)                           # the other wing bent forward round him: its swords spread and stand with their points in the ground
    for i in range(n):
        k = i / (n - 1); a = np.radians(128 - 158 * k); q = A(sin(a) * 3.5 + .1, -cos(a) * 3.3 - .2, .02); h = D[int(k * (len(D) - 1))]; nr = unit(A(sin(a), -cos(a), .25) + A(0, 0, 0)); h = h + nr * .06 * (i % 2)
        P = np.array([h, (h + q) / 2 + nr * .28, q])
        put(blade(P * U, nr, [(0, .20 * U), (.10, .36 * U), (.70, .32 * U), (1, .01 * U)], [(0, .20 * U), (.10, .36 * U), (.84, .27 * U), (1, .01 * U)], th=.06 * U, ridge=.07 * U, nu=6, nv=16, art=steel))
    put(blade(np.array(J) * U, A(.7, -.5, .5), [(0, .20 * U), (.45, .32 * U), (1, .06 * U)], th=.14 * U, ridge=.12 * U, nu=8, nv=26, art=m.plate(DK, trim='#9fd4ff', tw=.07)))
    still(p, 30, 4)
