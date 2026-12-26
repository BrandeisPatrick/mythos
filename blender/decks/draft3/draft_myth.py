"""Third round, Greek: still drafts for tholodon, cerbaros and asterax. No rig, no clips.   python draft_myth.py <slug>_<a|b> --out=<folder outside assets>"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..'))
from myth import *
from forge import _stitch as stitch

NAME = sys.argv[1]
m = Beast(NAME, NAME, role='medium', attribute='EARTH', type='Rock', level=6, atk=1, defense=1, accent='#ffb52e', range='melee', reach=4, lore='')
m.bone('root', (0, 0, 0), (0, 0, .4))
add = lambda g: m.add(g, 'root')
N0, N1, N2, N3 = '#0a0b15', '#15172a', '#20243c', '#2c3252'
FIRE = [(0, '#fff6cf'), (.30, '#ffdf86'), (.62, '#ffa62e'), (1, '#c84a06')]


def glow(g, ramp=FIRE, key=None):
    return add(g.use(EYE).paint('#ffb52e').brush(lambda t: t.paint(t.ramp(key(t), ramp))))


def tongue(p, L, w, d=UP, seed=0, al=.85):
    """A flame of light: broad at the root, thin and clear at the tip."""
    q = np.linspace(0, 1, 12); d = unit(d); s = unit(np.cross(d, A(.2, 1, .1))); u = np.cross(s, d); rs = np.random.default_rng(seed); ph = rs.uniform(0, 6)
    for k, a_ in ((1, al * .55), (.55, al)):
        an = np.linspace(0, 2 * pi, 10, endpoint=False)
        g = stitch([np.asarray(p) + d * L * v + s * .16 * L * sin(ph + v * 4) * v + u * .10 * L * sin(ph * 2 + v * 5) * v + (np.outer(cos(an), s) + np.outer(sin(an), u)) * w * k * (sin(pi * min(v * .9 + .16, 1)) ** .8 + .01) for v in q], False, 180).use('fx')
        g.col[:, :3] = mix(rgb('#fff0b0'), rgb('#ff6a14'), np.repeat(np.clip(q * 1.2, 0, 1), 10)); g.col[:, 3] = np.repeat(a_ * (1 - q) ** .8, 10); add(g)


def black(t, vein=.55, top=2.7):
    marble(t, -.1, top, 5, vein=vein, deep=N0, mid=N1, light=N2, top=N3, cut=.10)
    t.light(.22, sst(t.n[:, 2], .40, .95) * (1 - t.hollow), '#7f8cc8'); t.shade(.6, sst(t.hollow, .2, .8), '#05060c')


# ================================================================= tholodon a: a warship that carries the temple into battle; its ram is a third of it
def tholodon_a():
    H = Stone()
    K = [(0, -2.6, .78), (0, -1.6, .62), (0, -.2, .55), (0, 1.3, .62), (0, 2.5, 1.0)]
    H.limb(K, [.12, .50, .66, .56, .14], k=.02, res=8, squash=((0, 0, 1), 1.0))
    deck = lambda y: .92 + .075 * y ** 2 * .55
    H._add(lambda P: deck(P[:, 1]) - P[:, 2], (-1, -3.4, .8), (1, 3.4, 2.6), .02, True, '', False)
    H.limb([(0, -2.3, .75), (0, -2.75, 1.05), (0, -2.95, 1.65), (0, -2.62, 2.30), (0, -2.05, 2.42)], [.13, .15, .13, .085, .004], k=.05, squash=((1, 0, 0), .55), res=8)       # stem, curls back like a horn
    H.limb([(0, 2.2, .95), (0, 2.85, 1.45), (0, 3.02, 2.25), (0, 2.55, 2.95), (0, 1.75, 3.02), (0, 1.35, 2.72)], [.15, .16, .15, .13, .08, .004], k=.05, squash=((1, 0, 0), .6), res=8)   # stern

    def hull(t):
        black(t, .0, 2.4)
        u = t.wy; d = deck(u) - t.wz; side = (np.abs(t.n[:, 0]) > .25) * 1.
        ln = t.soft(.006 - np.abs((d / .105 + .5) % 1 - .5) * .105) * side * (d > .16); t.shade(.8, ln, '#04040a').raise_(-.010, ln)
        gold(t, np.maximum.reduce([t.soft(.022 - np.abs(d - .05)), t.soft(.011 - np.abs(d - .135))]) * side * (np.abs(u) < 2.5), .012)
        up_ = sst(t.n[:, 2], .6, .85) * (np.abs(d) < .05); t.paint('#3a2c2a', up_); t.shade(.6, up_ * t.soft(.006 - np.abs((t.wx / .11) % 1 - .5) * .11), '#100a0c')
        gold(t, (t.wz > 1.5) * t.soft(.020 - np.abs(t.wx)) * 1., .008)
        for q in (1, -1):                                                         # an eye of gold on the bow would be a face: a wave runs there instead
            frieze(t, u, d, .29, .15, 'wave', None, side * (np.abs(t.wx) > .05) * (np.abs(u) < 2.3) * (t.wz < 1.4))
    add(H.mesh(.020, 26000, hull))
    R = Stone()
    R.limb([(0, -1.9, .50), (0, -2.8, .44), (0, -3.7, .42), (0, -4.65, .44)], [.24, .235, .17, .03], k=.03, squash=((1, 0, 0), .85), res=6)
    for z, w in ((.60, .8), (.44, 1.), (.28, .8)):                                # three fins, edges like axes
        R.limb([(0, -2.6, z), (0, -3.4, z), (0, -4.45 * (.94 + .06 * w), z)], [.34 * w, .44 * w, .06], k=.012, squash=((0, 0, 1), .13))

    def ram(t):
        k = np.clip((-t.wy - 1.9) / 2.7, 0, 1); lit = t.n[:, 2] * .5 + t.n[:, 0] * .25
        t.paint(t.ramp(k * .55 + lit * .5 + .15, [(0, '#3a2408'), (.35, O0), (.6, O2), (.95, '#fff0b8')])); t.shade(.6, sst(t.hollow, .2, .7), '#2a1604')
        gold(t, t.soft(.02 - np.abs(t.wy + 2.35)), .02)
    add(R.mesh(.016, 9000, ram, 'metal', O2))
    for q in (1, -1):                                                             # oars, all swept back like scythes
        for row in (0, 1):
            for j in range(11):
                y = -1.75 + j * .345 + row * .16; hw = .60 * math.sqrt(max(0, 1 - (abs(y + .1) / 2.75) ** 2.2))
                a = A(q * (hw - .02), y, .62 + .13 * row + .02 * y * y); e = a + A(q * (.95 + .12 * row), .34, -.62 - .10 * row)
                g = tube([a, (a + e) / 2 + UP * .03, e], [.020, .018, .016], 6, 2, sharp=180); add(g.use('bone').paint('#5b4636'))
                add(plate([(0, -.20), (.050, -.10), (.062, .10), (.0, .27), (-.062, .10), (-.050, -.10)], .016, .012, 2, 1, 40).aim(e, e - a, A(q * .3, .2, 1)).use('metal').paint(O2))
    # the temple: six by four columns, light inside
    x0, y0, y1, z0 = .43, -.95, 1.25, 1.02; h_ = .98
    for k in range(2):
        s = 1 + (1 - k) * .16
        g = block((2 * x0 * s + .14, (y1 - y0) + .14 + .30 * (1 - k), .09), bevel=0); add(g.move(0, (y0 + y1) / 2, z0 - .10 + .09 * k).use('stone').paint(M2).brush(lambda t: marble(t, .7, 1.4, 3, .5)))
    glow(block((.44, 1.62, h_ - .02), bevel=0).move(0, (y0 + y1) / 2, z0 + h_ / 2), key=lambda t: (t.wz - z0) / h_ + .06 * t.noise(.3, 3, 1, 'w'))
    P = [(q * x0, y) for q in (1, -1) for y in np.linspace(y0, y1, 6)] + [(q * .145, y) for q in (1, -1) for y in (y0, y1)]
    for x, y in P:
        d = unit(A(x, 0, 0) if abs(x) > .3 else A(0, y - .15, 0))

        def shaft(t, d=d):
            column(t, 10, .3, .07, .0001, 1); t.paint(t.ramp((t.wz - z0) / h_, [(0, '#ffe7a4'), (1, '#e79a2c')]), sst(-(t.n @ d), -.1, .8) * .85); gold(t, np.maximum(t.soft(.022 - t.wz + z0), t.soft(t.wz - z0 - h_ + .05)), .004)
        add(tube([(x, y, z0), (x, y, z0 + h_ * .5), (x, y, z0 + h_)], [.062, .058, .046], section=flutes(10, .13), res=2, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(shaft))
    zt = z0 + h_; W_, L0, L1 = .62, y0 - .16, y1 + .16
    add(block((2 * x0 + .22, y1 - y0 + .24, .16), bevel=0).move(0, (y0 + y1) / 2, zt + .08).use('stone').paint(M2).brush(lambda t: (marble(t, 1, 2.6, 4, .4), frieze(t, np.where(np.abs(t.n[:, 0]) > .5, t.wy, t.wx), t.wz, zt + .08, .10, 'key', None, (np.abs(t.n[:, 2]) < .5) * 1.))))
    V = [(q * W_, y, zt + .16) for y in (L0, L1) for q in (1, -1)] + [(0, y, zt + .62) for y in (L0, L1)]
    rf = Geo(np.array(V, float), [(0, 1, 4), (3, 2, 5), (2, 0, 4, 5), (1, 3, 5, 4), (1, 0, 2, 3)], sharp=20)

    def roof(t):
        marble(t, 1.6, 2.8, 6, .2, cut=0); s = (np.abs(t.n[:, 0]) > .3) * 1.
        t.shade(.6, s * t.soft(.010 - np.abs((t.wy / .15) % 1 - .5) * .15), '#6f5f94').shade(.5, s * t.soft(.008 - np.abs((t.wz / .10) % 1 - .5) * .10), '#6f5f94')
        gold(t, (1 - s) * t.soft(.035 - np.abs((zt + .62 - t.wz) - np.abs(t.wx) * .742 - .03)), .006); gold(t, t.soft(.02 - np.abs(t.wz - zt - .18)), .004)
        capital_on(t, t.wx, t.wz - zt - .29, .095, (1 - s) * (np.abs(t.n[:, 1]) > .5))
    if (np.array(rf.normals()) @ UP).max() <= 0:
        rf.f = [f[::-1] for f in rf.f]
    add(rf.use('stone').paint(M2).brush(roof))
    leaf = [(0, -.35), (.22, -.30), (.52, .05), (.28, .58), (0, 1.10), (-.28, .58), (-.52, .05), (-.22, -.30)]
    for p, k in ((A(0, L0, zt + .66), .20), (A(.60, L0, zt + .24), .13), (A(-.60, L0, zt + .24), .13), (A(0, L1, zt + .66), .20)):
        add(plate(leaf, .26, .14, 3, 1, 180).scale(k).aim(p, UP, A(0, -1, 0)).use('metal').paint(O2).brush(lambda t, k=k: palmette(t, k)))
    return dict(yaw=48, pitch=7, zoom=1.12)


# ================================================================= tholodon b: a column of marble unwinds and strikes
def tholodon_b():
    rows, info = [], []
    n = 760; q = np.linspace(0, 1, n)
    T0_ = 6.1                                                                     # turns until the neck leaves the coil
    ph = q / .70 * T0_ * 2 * pi
    loose = lambda k: sst(k, .52, 1.)
    kk = np.clip(q / .70, 0, 1)
    P_, band, rad_ = .335, None, None
    dz = np.where(kk < 1, P_ * (1 + 1.0 * loose(kk)), 0); z = .42 + np.r_[0, np.cumsum(dz[:-1] * np.diff(np.clip(ph, 0, T0_ * 2 * pi)) / (2 * pi))]
    r = .47 + .30 * loose(kk) ** 1.4 - .03 * kk
    C = np.stack([r * sin(ph), -r * cos(ph), z], 1)
    i0 = int(.70 * n)
    e = C[i0 - 1]; v = unit(C[i0 - 1] - C[i0 - 3])
    NK = [e, e + v * .45 + UP * .22, A(.35, .35, e[2] + .85), A(.05, .32, e[2] + 1.45), A(.0, -.18, e[2] + 1.82), A(0, -.80, e[2] + 1.62)]
    sp = spline(np.array(NK), 24); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(sp, axis=0), axis=1))]; g_ = np.linspace(0, s_[-1], n - i0)
    C[i0:] = np.stack([np.interp(g_, s_, sp[:, j]) for j in range(3)], 1)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    out = np.stack([sin(ph), -cos(ph), 0 * ph], 1); out[i0:] = out[i0 - 1]
    N = np.zeros_like(C); N[0] = out[0]
    for i in range(1, n):
        w = out[i] if i < i0 else N[i - 1]; N[i] = unit(w - T[i] * (w @ T[i]))
    B = np.cross(T, N); B[B[:, 2] < 0] *= 1
    k2 = sst(q, .52, .82)                                                         # from a flat band to a round body
    hh = (.1655 * (1 - k2) + .175 * k2) * (1 - .35 * sst(q, .86, 1)); tt = .085 * (1 - k2) + .165 * k2 * (1 - .30 * sst(q, .86, 1))
    th = np.linspace(0, 2 * pi, 28, endpoint=False)
    for i in range(n):
        p = .28 + .72 * k2[i]
        a, b_ = np.sign(cos(th)) * np.abs(cos(th)) ** p * hh[i], np.sign(sin(th)) * np.abs(sin(th)) ** p * tt[i]
        fl = -.034 * (1 - sst(q[i], .60, .86)) * np.maximum(sin((ph[i] * 16 / (2 * pi) % 1) * pi), 0) ** .8 * (b_ > .3 * tt[i])
        rows.append(C[i] + np.outer(a, B[i]) + np.outer(b_ + fl, N[i]))
    g = stitch(rows, True, 180); g.p0 = np.vstack([np.stack([np.full(28, q[i]), np.sin(th), np.cos(th)], 1) for i in range(n)] + ([np.zeros((len(g.v) - 28 * n, 3))] if len(g.v) > 28 * n else []))
    ph_ = lambda x: x / .70 * T0_ * 16

    def skin(t):
        marble(t, 0, 4.4, 9, .7, cut=0); x = t.x
        fl = 1 - sst(x, .60, .86); inn = sst(-t.y, .2, .7) * (x < .80)
        t.shade(.55, fl * sst(t.y, .2, .6) * np.sin((ph_(x) % 1) * pi) ** 2, '#8676ac')
        t.paint(t.ramp(x, [(0, '#ffd070'), (.6, '#ffbc4a'), (.8, '#d8b8a0')]), inn * .9)       # lit from inside
        sc = sst(x, .60, .78)
        rr, sh, zz = t.scales(np.arctan2(t.y, t.z) * .17, -x * 9.0, .115, 1.1, 3)
        t.shade(.75, sh * sc, '#8676ac').raise_(.012, rr * sc).light(.3, sst(rr, .6, .95) * sc, '#ffffff'); gold(t, sc * (zz > .82) * 1., .004)
        ed = t.soft(.03 - (1 - np.abs(t.z))) * (x < .62); gold(t, ed * sst(x, .30, .42), .003)
        gold(t, t.soft(.0016 - np.abs(x - .705), .0006), .010)
    add(g.use('stone').paint(M2).surface('smooth').brush(skin))
    top = z[i0 - 1]
    lt = lathe([(0, .38), *[(.27 * (1 - .55 * v), .38 + (top + .2 - .38) * v) for v in np.linspace(0, 1, 8)], (0, top + .25)], 24, 1, 180); glow(lt, key=lambda t: np.clip((t.wz - .4) / (top - .2), 0, 1) ** 1.4)
    # foot: two square slabs and a cushion
    for w, z0, z1 in ((1.55, 0, .14), (1.30, .14, .26)):
        add(block((w, w, z1 - z0), bevel=0).move(0, 0, (z0 + z1) / 2).use('stone').paint(M2).brush(lambda t: (marble(t, -.3, .5, 3, .6), frieze(t, np.where(np.abs(t.n[:, 0]) > .5, t.wy, t.wx), t.wz, .07, .085, 'key', None, (np.abs(t.n[:, 2]) < .5) * (t.wz < .14)))))
    add(lathe([(0, .26), (.60, .26), (.655, .31), (.64, .37), (.56, .42), (0, .425)], 48, 2, 180).use('stone').paint(M2).brush(lambda t: (marble(t, 0, .6, 4, .3), gold(t, t.soft(.02 - np.abs(t.wz - .405)), .006))))
    # the head, and the capital of the column as its hood
    f0 = unit(A(0, -1, -.16)); O = C[-1] + f0 * .10; k = .92
    h, f, u, s = looker(O, 0, -10, k); rr = lambda *v: [x * k for x in v]
    H = Stone()
    H.limb([h(-.30, -.02), h(0, .03), h(.30, .0), h(.62, -.07)], rr(.17, .235, .19, .085), k=.04, squash=(u, .72))
    H.limb([h(-.05, .13, .13), h(.20, .13, .16), h(.38, .055, .12)], rr(.05, .055, .02), k=.03, mirror=True)
    H.limb([h(-.10, -.11), h(.18, -.27), h(.50, -.47)], rr(.12, .115, .05), k=.03, squash=(u, .55), tag='jaw')
    H.egg(h(.27, .055, .165), rr(.06, .05, .04), k=.02, cut=True, mirror=True)

    def head(t):
        marble(t, 2.6, 4.6, 8, .4, cut=0); a = (t.w - O) @ f / k; b_ = (t.w - O) @ u / k
        mo = sst(-(t.n @ u), .25, .6) * (a > .08) * (b_ > -.16) + sst(t.n @ u, .25, .6) * (b_ < -.13) * (a > .02) * (S_(t) < .01); t.paint('#4a1c30', np.clip(mo, 0, 1))
        w = np.abs((t.w - O) @ s) / k; gold(t, t.soft(.012 - np.abs(w - .03 - .10 * (a + .1))) * (t.n @ u > .3) * (a < .5), .008)
    S_ = lambda t: H.dist(t.w, 'jaw')
    add(H.mesh(.0125, 9000, head))
    F_ = Stone()
    for q_ in (1, -1):
        F_.limb([h(.53, -.09, q_ * .075), h(.52, -.24, q_ * .080), h(.45, -.38, q_ * .075)], rr(.034, .026, .002), k=.004); F_.limb([h(.40, -.37, q_ * .06), h(.40, -.27, q_ * .06)], rr(.02, .002), k=.004)
        slit(m, H, h(.275, .06, q_ * .19), unit(f * .6 + s * q_ * .8 + u * .15), .085 * k, 'root', up=u, slope=20)
    add(F_.mesh(.007, 1600, None, 'bone', '#fff6e0'))
    V_ = Stone(); c = h(-.42, .10)
    V_.limb([c + s * .52 + u * .10, c + u * .03, c - s * .52 + u * .10], [.17, .15, .17], k=.03, squash=(f, .62))
    for q_ in (1, -1):
        V_.limb([c + s * q_ * .60 - u * .06 - f * .12, c + s * q_ * .60 - u * .06 + f * .12], [.27, .27], k=.02, squash=(f, .5))
    V_.limb([c + s * .72 + u * .27, c - s * .72 + u * .27], [.085, .085], k=.01, squash=(f, 1.6))

    def volute(t):
        marble(t, 2.6, 4.8, 12, .5, cut=0); q0 = t.w - c; y = q0 @ u; x = q0 @ s
        for q_ in (1, -1):
            dx, dy = x * q_ - .60, y + .06; R_ = np.hypot(dx, dy); a = np.arctan2(dy, dx) / (2 * pi)
            sp_ = np.abs(((R_ / .088 - a * 1.) % 1) - .5) * .088; on = (R_ < .262) * (np.abs(t.n @ f) > .5)
            gold(t, t.soft(.013 - sp_) * on, .010); gold(t, t.soft(.040 - R_) * on, .012)
        gold(t, t.soft(.014 - np.abs(y - .20)) * (np.abs(x) < .74), .006)
    add(V_.mesh(.0145, 9000, volute))
    return dict(yaw=34, pitch=1, zoom=.98, shift=(.02, 0))


# ================================================================= the hounds
def hound_head(S, o, yaw, pitch, k, long=.84, wide=1.06, ears=1.):
    h, f, u, s = looker(o, yaw, pitch, k); r = lambda *v: [x * k for x in v]
    war_skull(S, h, f, u, s, k, '', long, wide)
    S.limb([h(.05, .17), h(.30, .115), h(.55, .035), h(.80, -.005)], r(.10, .085, .070, .060), k=.05 * k); S.egg(h(long + .01, -.035), r(.060, .078, .052), k=.020 * k)
    for q in (1, -1):
        S.limb([h(.41, .085, q * .075), h(.345, .150, q * .155), h(.19, .180, q * .250), h(.02, .13, q * .285)], r(.045, .064, .052, .020), k=.055 * k)
        S.limb([h(-.08, -.03, q * .215), h(.10, -.115, q * .225), h(.24, -.165, q * .190)], r(.10, .105, .06), k=.08 * k)
        S.limb([h(.38, -.005, q * .165), h(.56, -.060, q * .150), h(.72, -.120, q * .120)], r(.040, .062, .050), k=.035 * k)
        S.limb([h(-.05, .16, q * .19), h(-.20, .30, q * .285), h(-.45, .42, q * .325), h(-.70, .50 * ears, q * .315)], r(.095, .115, .075, .004), k=.030 * k, squash=(unit(u * .8 + s * q * .6), .42))
    return dict(h=h, f=f, u=u, s=s, k=k, long=long, wide=wide)


def hound_paint(t, S, H):
    h, f, u, s, k, lg, wd = (H[x] for x in ('h', 'f', 'u', 's', 'k', 'long', 'wide'))
    war_mouth(t, h, f, u, s, k, lg, wd)
    for q in (1, -1):
        for j in range(3):
            w = draw3(t, [[h(.70 - .10 * j, .045 + .028 * j, q * .035), h(.64 - .10 * j, .020 + .03 * j, q * .105), h(.60 - .09 * j, -.055 + .02 * j, q * .155)]], .026 * k, on=S); t.shade(.8, w, '#04040a').raise_(-.010, w)


def hound_face(S, H, lit=True):
    h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
    for q in (1, -1):
        if lit: slit(m, S, h(.33, .055, q * .225), unit(f * .66 + s * q * .74 + u * .05), .088 * k, 'root', up=u, slope=22, tall=.42)
    fangs(m, h, f, u, s, k, 'root', 'root', H['long'], H['wide'], col='#f3ead6')


def cerbaros_a():
    """The gate of the underworld, and the three heads that burst through it."""
    S = Stone(); HS = []
    for o, yaw, pit, k, root in ((A(0, -1.95, 1.62), 0, -6, 1.42, A(0, .15, 1.30)), (A(1.22, -1.45, 2.32), 32, 4, 1.16, A(.50, .15, 1.70)), (A(-1.22, -1.45, 2.32), -32, 4, 1.16, A(-.50, .15, 1.70))):
        H = hound_head(S, o, yaw, pit, k); HS.append(H); e = H['h'](-.12, -.10)
        S.limb([root, (root + e) / 2 + UP * .10, e], [.48 * k, .40 * k, .27 * k], k=.12)
        rs = np.random.default_rng(int(abs(yaw)) + 3); ax = unit(e - root); e1 = unit(np.cross(ax, UP)); e2 = np.cross(e1, ax)
        for row in range(3):
            for j in range(10):
                a = 2 * pi * (j + .5 * row) / 10; d = e1 * cos(a) + e2 * sin(a); c = root * (.14 + .24 * row) + e * (.86 - .24 * row); ro = (.24 + .07 * row) * k; l_ = .46 * k * rs.uniform(.8, 1.3)
                S.limb([c + d * ro * .8 + ax * .06, c + d * (ro + .07) - ax * l_ * .3, c + d * (ro + .15 + .08 * max(d[2], 0)) - ax * l_ * .75, c + d * (ro + .22 + .12 * max(d[2], 0)) - ax * l_ * 1.2], [.09, .11, .075, .003], k=.02, tag=f'lock{len(S.locks)}', res=3, squash=(d, .55))
    for q in (1, -1):                                                              # two paws over the sill
        p = A(q * .80, -1.15 - .30 * (q > 0), .02)
        S.limb([(q * .42, .1, 1.0), (q * .74, -.45, 1.02), p + A(0, .14, .42), p + UP * .13], [.30, .23, .17, .15], k=.10); talons(S, p, .25, mirror=False, turn=q * 6)
    LK = [f'lock{i}' for i in range(len(S.locks))]

    def coat(t):
        black(t, .5, 2.9); S.relief(t); talon_paint(t, S)
        fire = sst(t.wy, -.95, .1) * sst(t.n[:, 1] * .7 + .3, .1, .9); t.paint(t.ramp(fire, [(0, '#5a1c08'), (1, '#ff8a28')]), fire * .85)
        for i, H in enumerate(HS):
            hound_paint(t, S, H); joint(t, H['h'](-.25, .05, .1), H['f'] * .5 + H['s'] * .7 + UP * .4, .42, .034, 3 + i)
    add(S.mesh(.0175, 52000, coat))
    for H in HS: hound_face(S, H)
    # the gate
    G = []; dark = lambda t: (bronze(t, 0, 3.6), t.paint(t.ramp(t.wz / 3.6 + .25 * t.n[:, 2], [(0, '#0c0d12'), (.5, '#1b1d26'), (1, '#343846')])), t.shade(.6, sst(t.hollow, .2, .7), '#05060a'))

    def frame(t):
        dark(t); u = np.where(t.wz > 3.05, t.wx, t.wz)
        fr = (t.n[:, 1] < -.6) * 1.
        frieze(t, t.wz, np.abs(t.wx), 1.72, .20, 'key', None, fr * (t.wz < 3.0) * (t.wz > .35)); frieze(t, t.wx, t.wz, 3.27, .20, 'key', None, fr * (t.wz > 3.05))
        gold(t, np.maximum(t.soft(.018 - np.abs(np.abs(t.wx) - 1.47)) * (t.wz < 3.0), t.soft(.018 - np.abs(t.wz - 3.09))) * fr, .008)
    for q in (1, -1):
        add(block((.52, .55, 3.05), bevel=.03).move(q * 1.72, .28, 1.52).use('metal').paint(B0).brush(frame)); add(block((.70, .72, .30), bevel=.03).move(q * 1.72, .26, .15).use('metal').paint(B0).brush(dark))
    add(block((4.3, .70, .42), bevel=.03).move(0, .26, 3.27).use('metal').paint(B0).brush(frame))
    an = math.atan2(.80, 2.35)
    for q in (1, -1):                                                              # two heavy slabs for a roof, a field of bronze under them
        for j in range(8):
            c = A(q * (2.42 - (j + .5) * .305), .24, 3.53 + (j + .5) * .305 * math.tan(an)); g = block((.32, .98, .15), bevel=0).rot(0, q * math.degrees(an), 0)
            add(g.move(*c).use('metal').paint(B0).brush(lambda t: (dark(t), gold(t, t.soft(.05 - np.abs(t.wy + .22)), .01))))
        for j in range(8):
            x = .15 + j * .285; h_ = max((2.35 - x - .14) * math.tan(an), .02); add(block((.29, .30, h_), bevel=0).move(q * x, .22, 3.47 + h_ / 2).use('metal').paint(B0).brush(lambda t: (dark(t), t.paint('#0c0d14', .5))))
    glow(block((2.9, .06, 3.0), bevel=0).move(0, .50, 1.55), key=lambda t: np.hypot(t.wx * .55, (t.wz - 1.3) * .42) + .16 * t.noise(.45, 4, 2, 'w'))
    for q in (1, -1):                                                              # the two leaves, thrown open and torn
        o = [(0, 0), (.70, .05), (.92, .55), (.72, .95), (.98, 1.30), (.80, 1.75), (1.06, 2.15), (.86, 2.55), (.98, 2.95), (0, 2.98)]
        g = extrude([(x - .5, z - 1.5) for x, z in o], .10, 0); a = math.radians(112)
        d = A(-q * cos(a) * 1, -sin(a), 0)

        def leaf(t):
            dark(t); x, z = t.x + .5, t.z + 1.5
            gold(t, np.maximum(t.soft(.016 - np.abs(x - .10)), t.soft(.016 - np.abs((z / .74 + .5) % 1 - .5) * .74)) * (np.abs(t.n[:, 2]) < .5), .010)
            c_ = np.hypot(((x / .36) % 1 - .5) * .36, ((z / .37) % 1 - .5) * .37); gold(t, t.soft(.040 - c_), .022)
            t.paint('#ff8a28', sst(x, .70, 1.0) * .5)
        add(g.aim(A(q * 1.46, -.02, 1.52) + d * .5, UP, np.cross(d, UP) * -q).use('metal').paint(B0).brush(leaf))
    rs = np.random.default_rng(4)
    for i in range(20):
        x = rs.uniform(-1.4, 1.4); tongue((x, rs.uniform(-.25, .3), rs.uniform(.1, 2.5)), rs.uniform(.5, 1.15), rs.uniform(.09, .19), A(x * .25, -.6, 1), i, .8)
    add(block((4.3, 1.5, .12), bevel=0).move(0, -.02, .06).use('stone').paint(N1).brush(lambda t: (black(t, .3, 1), t.paint('#ff9a3a', sst(t.n[:, 2], .5, .9) * np.clip(1 - np.hypot(t.wx * .7, t.wy) / 1.2, 0, 1) * .7))))
    return dict(yaw=26, pitch=-3, zoom=1.10)


def cerbaros_b():
    """One lean racing hound of black marble with three necks; the manes burn away behind it like smoke."""
    S = Stone()
    S.limb([(0, -.95, 1.52), (0, -.45, 1.50), (0, .25, 1.70), (0, .95, 1.62), (0, 1.35, 1.42)], [.30, .37, .20, .235, .20], k=.10, res=6, squash=((1, 0, 0), .78))
    S.egg((0, -.62, 1.34), (.27, .44, .42), (-18, 0, 0), k=.12); S.egg((.13, 1.15, 1.40), (.17, .32, .27), (20, 0, 0), k=.08, mirror=True)

    def leg(P, r): S.limb(P, r, k=.05, res=5)
    for q, P in ((1, [(.17, -.80, 1.40), (.21, -1.35, 1.15), (.20, -1.95, 1.08), (.20, -2.38, .92)]), (-1, [(-.17, -.75, 1.35), (-.21, -1.18, .92), (-.20, -1.72, .70), (-.20, -2.10, .50)])):
        leg(P, [.17, .115, .062, .060]); e = A(*P[-1]); S.limb([e, e + A(0, -.18, -.07), e + A(0, -.30, -.13)], [.065, .075, .03], k=.03)
        for x in (-.05, 0, .05): S.limb([e + A(x, -.26, -.09), e + A(x * 1.3, -.40, -.21)], [.026, .002], k=.008, tag='talon')
    for q, P in ((1, [(.17, 1.20, 1.36), (.22, 1.50, .98), (.21, 2.15, 1.02), (.20, 2.55, .72)]), (-1, [(-.17, 1.15, 1.34), (-.22, 1.30, .92), (-.21, 1.92, .78), (-.20, 2.22, .44)])):
        leg(P, [.23, .140, .060, .058]); e = A(*P[-1]); S.limb([e, e + A(0, .10, -.16), e + A(0, .06, -.27)], [.06, .066, .03], k=.03)
        for x in (-.05, 0, .05): S.limb([e + A(x, .07, -.22), e + A(x * 1.3, .02, -.38)], [.026, .002], k=.008, tag='talon')
    S.limb([(0, 1.40, 1.52), (0, 1.95, 1.72), (0, 2.6, 1.70), (0, 3.25, 1.98)], [.11, .062, .046, .004], k=.06, res=7)
    HS, MN = [], []
    for o, yaw, pit, k, root in ((A(0, -2.12, 2.02), 0, -4, .72, A(0, -.80, 1.62)), (A(.62, -1.72, 2.50), 24, 6, .66, A(.12, -.62, 1.72)), (A(-.62, -1.72, 2.36), -26, -2, .66, A(-.12, -.62, 1.72))):
        H = hound_head(S, o, yaw, pit, k, .98, .92, .7); HS.append(H); e = H['h'](-.12, -.08)
        P = spline(np.array([root, root * .55 + e * .45 + UP * .16, e]), 10); S.limb([root, root * .55 + e * .45 + UP * .16, e], [.25, .175, .165], k=.10, res=6); MN.append((P, H))

    def coat(t):
        black(t, .5, 2.8); S.relief(t); talon_paint(t, S)
        for i in range(5):
            for q in (1, -1): w = draw3(t, [[A(q * .28, -.42 + .17 * i, 1.72), A(q * .32, -.36 + .17 * i, 1.46), A(q * .22, -.34 + .15 * i, 1.24)]], .045, on=S); t.shade(.65, w, '#04040a').raise_(-.014, w)
        joint(t, (.2, -.6, 1.3), (.5, .5, .8), .60, .044, 1); joint(t, (.15, 1.1, 1.4), (.8, -.6, .5), .5, .040, 2); joint(t, (0, .35, 1.7), (.35, 1, .5), .35, .032, 6)
        for H in HS: hound_paint(t, S, H)
    add(S.mesh(.0135, 48000, coat))
    for H in HS: hound_face(S, H)
    rs = np.random.default_rng(8); ML = Stone(); X_ = []
    for P, H in MN:                                                                # smoke with embers in it, torn back by the speed
        for j in range(15):
            b = P[int((.06 + .92 * j / 14) * (len(P) - 1))]; L = rs.uniform(.9, 1.7); sd = rs.uniform(-.16, .16); w = rs.uniform(.10, .16)
            Q = [b, b + A(sd * .3, .22, .20), b + A(sd, .55 * L, .30 + .10 * sin(j)), b + A(sd * 1.6, 1.0 * L, .26 + .16 * sin(j * 1.7)), b + A(sd * 2, 1.45 * L, .42 + .20 * sin(j * 2.3))]
            ML.limb(Q, [w * .8, w * 1.15, w * .95, w * .55, .003], k=.05, res=5, tag=f'lock{len(ML.locks)}', squash=((1, 0, 0), .6)); X_.append(spline(np.array(Q), 6))

    def smoke(t):
        d, k = ways(t, X_, .3); k = np.clip((t.wy + 1.15) / 2.35, 0, 1.1) + .13 * t.noise(.22, 3, 2, 'w')
        t.paint(t.ramp(k, [(0, '#07070d'), (.35, '#1a1420'), (.55, '#6a2008'), (.75, '#e0700e'), (1, '#ffd878')]))
        g = sst(sin(d * 90 + 6 * t.noise(.12, 5, 1, 'w')), .2, .9); t.shade(.5, g * (k < .7), '#040408')
    add(ML.mesh(.0165, 26000, smoke, EYE, '#100c12'))
    return dict(yaw=56, pitch=4, zoom=1.03, shift=(-.05, 0))


# ================================================================= the bulls
def bull(S, LEGS, O, pitch, horns, trunk, k=1., yaw=0):
    """LEGS: four lists of points hip to hoof. horns: path of the left one, in metres from the skull."""
    S.limb(*trunk, k=.12, res=6)
    h, f, u, s = looker(O, yaw, pitch, k); r = lambda *v: [x * k for x in v]
    S.limb([h(-.10, .02), h(.22, .0), h(.52, -.07), h(.72, -.12)], r(.27, .235, .175, .165), k=.05 * k); S.egg(h(.76, -.13), r(.17, .13, .135), k=.05 * k)
    for q in (1, -1):
        S.limb([h(-.02, .20, q * .10), h(.10, .17, q * .22), h(.26, .09, q * .22)], r(.09, .085, .03), k=.05 * k); S.egg(h(.14, -.10, q * .15), r(.13, .16, .17), k=.06 * k)
        S.egg(h(.20, .055, q * .245), r(.06, .05, .04), k=.02 * k, cut=True); S.limb([h(.86, -.10, q * .085), h(.80, -.06, q * .11)], r(.035, .03), k=.02 * k, cut=True)
        S.limb([h(-.06, .08, q * .25), h(-.14, .06, q * .44), h(-.20, -.02, q * .58)], r(.07, .085, .01), k=.03 * k, squash=(u, .5))
    for P, big in LEGS:
        P = [A(*p) for p in P]; S.limb(P[:3], [.27 * big, .20 * big, .115 * big], k=.09, res=5); S.limb(P[2:], [.115 * big] + [.085 * big] * (len(P) - 4) + [.095 * big], k=.04, res=5)
        e = P[-1]; d = unit(P[-1] - P[-2]); S.limb([e + d * .02, e + d * .17], [.088 * big, .138 * big], k=.015, tag='hoof'); S.egg(e + d * (.17 + .33), .32, k=.008, cut=True)
        S.limb([e + d * .20 + FRONT * .16, e + d * .08 + FRONT * .16], [.020, .012], k=.01, cut=True)
    HN = [np.array([h(a, b, q * x) for a, b, x in horns]) for q in (1, -1)]
    return dict(h=h, f=f, u=u, s=s, k=k, HN=HN)


def horn_mesh(HN, r, ring=.62):
    H_ = Stone()
    for P in HN: H_.limb(P, r, k=.004, res=8)
    HS = [spline(P, 8) for P in HN]

    def horn(t):
        d, k = ways(t, HS, .4); lit = t.n[:, 2] * .5 - t.n[:, 1] * .35; L = np.linalg.norm(np.diff(HS[0], axis=0), axis=1).sum()
        t.paint(t.ramp(k + .10 * lit, [(0, '#15130f'), (.30, '#2b2618'), (.58, '#6b4f1c'), (.78, O2), (1.0, '#fff0b4')])); gr = t.soft(.014 - np.abs((k * L / .10) % 1 - .5) * .10, .010) * sst(ring - k, 0, .2)
        t.shade(.8, gr, '#050403').raise_(-.012, gr); t.light(.35, sst(lit, .30, .62), '#ffe9b0')
    add(H_.mesh(.0150, 9000, horn, 'metal', B0))


def bull_face(S, H, col='#241a38'):
    h, f, u, s, k = (H[x] for x in ('h', 'f', 'u', 's', 'k'))
    for q in (1, -1): slit(m, S, h(.22, .060, q * .235), unit(f * .55 + s * q * .8), .075 * k, 'root', up=u, slope=18, tall=.42)


def asterax_a():
    """A bull of marble in full charge; through his flanks runs the labyrinth, and it is lit."""
    S = Stone()
    LEGS = [([(.30, -.75, 1.30), (.36, -1.25, 1.05), (.34, -1.72, 1.08), (.33, -1.86, .78), (.33, -1.70, .56)], 1.), ([(-.30, -.60, 1.25), (-.36, -.62, .82), (-.34, -.95, .52), (-.33, -1.18, .30), (-.33, -1.30, .14)], 1.),
            ([(.28, 1.20, 1.40), (.36, 1.32, .92), (.33, 1.92, .80), (.32, 2.25, .50), (.32, 2.42, .30)], 1.05), ([(-.28, 1.10, 1.36), (-.36, 1.05, .86), (-.33, 1.55, .58), (-.32, 1.72, .32), (-.32, 1.68, .15)], 1.05)]
    H = bull(S, LEGS, A(0, -1.62, 1.36), -30, [(-.02, .16, .16), (.0, .24, .52), (.26, .34, .92), (.80, .42, .90), (1.28, .52, .60)], ([(0, -1.05, 1.50), (0, -.45, 1.62), (0, .30, 1.52), (0, 1.15, 1.52)], [.50, .66, .53, .46]), 1.02)
    S.egg((0, -.55, 1.98), (.34, .56, .34), k=.16); S.limb([(0, -.80, 1.85), (0, -1.25, 1.62), (0, -1.55, 1.42)], [.42, .36, .27], k=.10)
    S.limb([(0, 1.62, 1.72), (0, 1.95, 2.05), (0, 2.45, 2.15), (0, 2.85, 1.98)], [.10, .055, .045, .04], k=.05); S.limb([(0, 2.80, 2.0), (0, 3.05, 1.92), (.0, 3.35, 2.02)], [.05, .11, .004], k=.03)
    # the maze: slots cut right through the shell of the flank, in a grid of .155
    g_ = .165; y0, z0 = -.98, .98; nx, nz = 14, 6                                 # a true maze, grown at random from the shoulder to the rump: no pattern, no spiral
    rs = np.random.default_rng(31); ok = lambda i, j: 0 <= i < nx and 0 <= j < nz and S.dist(np.array([[.05, y0 + i * g_, z0 + j * g_]]))[0] < -.16
    seen, st, SEG = {(5, 2)}, [(5, 2)], []
    while st:
        i, j = st[-1]; nb = [(i + a, j + c) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1)) if ok(i + a, j + c) and (i + a, j + c) not in seen]
        if not nb: st.pop(); continue
        k_ = nb[rs.integers(len(nb))]; seen.add(k_); st.append(k_); SEG.append((min(i, k_[0]), min(j, k_[1]), max(i, k_[0]), max(j, k_[1])))
    for q in (1, -1):
        for a, b_, c, d in SEG:
            P = [A(q * .52, y0 + a * g_, z0 + b_ * g_), A(q * .52, y0 + c * g_, z0 + d * g_)]; lo_, hi_ = np.minimum(*P) - A(.30, .036, .036), np.maximum(*P) + A(.40, .036, .036)
            cc, hh = (lo_ + hi_) / 2, (hi_ - lo_) / 2
            S._add(lambda P_, cc=cc, hh=hh: np.linalg.norm(np.maximum(np.abs(P_ - cc) - hh, 0), axis=1) + np.minimum((np.abs(P_ - cc) - hh).max(1), 0), lo_, hi_, .008, True, 'maze', False)
    MB = lambda t: np.min([np.maximum(np.maximum(np.abs(t.wy - y0 - (a + c) / 2 * g_) - abs(c - a) / 2 * g_, np.abs(t.wz - z0 - (b_ + d) / 2 * g_) - abs(d - b_) / 2 * g_), 0) for a, b_, c, d in SEG], 0)

    def coat(t):
        marble(t, 0, 2.5, 5, .9, cut=.13); S.relief(t)
        d = MB(t); near = (np.abs(t.wx) > .12) * (t.wy > -1.2) * (t.wy < 1.5) * (t.wz > .8) * (t.wz < 2.1)
        inside = near * (d < .036) * (np.abs(t.n[:, 0]) < .75); t.paint('#ffc24a', inside * .9)
        gold(t, t.soft(.010 - np.abs(d - .046)) * near * (np.abs(t.n[:, 0]) > .3), .006); t.light(.35, t.soft(.15 - d, .10) * near * (d > .06), '#ffd890')
        for L in ([(.42, -.95, 1.75), (.55, -.70, 1.45), (.45, -.80, 1.05)], [(.35, 1.0, 1.75), (.47, 1.15, 1.40), (.42, 1.35, 1.05)], [(.30, -1.15, 1.75), (.36, -1.25, 1.45), (.28, -1.2, 1.2)]):
            for q in (1, -1): w = draw3(t, [[A(x * q, y, z) for x, y, z in L]], .07, on=S); t.shade(.45, w, '#8676ac').raise_(-.014, w)
        hf = t.soft(.004 - S.dist(t.w, 'hoof'), .008); gold(t, hf, .003)
        pass
        h, k = H['h'], H['k']
        for q in (1, -1): t.shade(.9, t.soft(.07 * k - np.linalg.norm(t.w - h(.20, .055, q * .25), axis=1), .03), '#2a2040'); t.paint('#1a1020', t.soft(.045 * k - np.linalg.norm(t.w - h(.84, -.09, q * .10), axis=1), .012))
    add(S.mesh(.0165, 60000, coat)); bull_face(S, H); horn_mesh(H['HN'], [.115, .135, .115, .07, .003])
    I_ = Stone(); I_.limb([(0, -.75, 1.45), (0, -.30, 1.50), (0, .30, 1.44), (0, 1.10, 1.46)], [.34, .47, .40, .33], k=.05); add(I_.mesh(.03, 2500, lambda t: t.paint(t.ramp(np.abs(t.wz - 1.45) / .5, FIRE)), EYE, '#ffc850'))
    return dict(yaw=54, pitch=3, zoom=1.02, shift=(-.05, 0))


def asterax_b():
    """The brazen bull: he stands, lowers his horns, and in his chest burns a furnace."""
    S = Stone()
    LEGS = [([(.42, -.72, 1.40), (.50, -1.18, 1.05), (.47, -1.30, .62), (.46, -1.02, .40), (.46, -.90, .30)], 1.12), ([(-.42, -.62, 1.40), (-.52, -.55, .90), (-.50, -.70, .50), (-.50, -.72, .28), (-.50, -.74, .15)], 1.18),
            ([(.34, 1.05, 1.35), (.44, .92, .86), (.42, 1.32, .52), (.41, 1.22, .28), (.41, 1.18, .15)], 1.08), ([(-.34, 1.0, 1.35), (-.44, .75, .86), (-.42, 1.05, .52), (-.41, .95, .28), (-.41, .91, .15)], 1.08)]
    H = bull(S, LEGS, A(0, -1.32, 2.12), -16, [(-.06, .16, .16), (-.10, .22, .62), (.04, .52, 1.05), (.16, 1.05, 1.12), (.42, 1.62, .78)], ([(0, -.72, 1.52), (0, -.25, 1.72), (0, .45, 1.52), (0, 1.05, 1.45)], [.62, .70, .52, .46]), 1.0)
    S.egg((0, -.35, 2.18), (.42, .56, .36), k=.18); S.limb([(0, -.65, 2.05), (0, -1.0, 2.10), (0, -1.28, 2.12)], [.48, .40, .29], k=.10)
    S.limb([(0, 1.48, 1.62), (0, 1.75, 1.35), (.05, 1.80, .80)], [.09, .05, .045], k=.05); S.limb([(.05, 1.80, .85), (.05, 1.86, .60), (.05, 1.84, .35)], [.05, .10, .004], k=.03)
    FC, FN_ = A(0, -1.20, 1.38), unit(A(0, -1, .02)); S.limb([FC + FN_ * .4, FC - FN_ * .32], [.34, .34], k=.03, cut=True)
    for j in range(5): y = .02 + .22 * j; S.limb([(-.10, y, 2.05), (.10, y, 2.05)], [.050, .050], k=.01, cut=True); S.limb([(0, y, 1.75), (0, y, 2.4)], [.055, .055], k=.01, cut=True)

    def coat(t):
        z = t.wz / 2.6; lit = .30 * t.n[:, 2] - .14 * t.n[:, 1]
        t.paint(t.ramp(.55 * z + lit + .16, [(0, '#0f0b0c'), (.35, '#2c1c18'), (.62, '#5e3a1e'), (.95, '#b07a34')])); S.relief(t); t.shade(.7, sst(t.hollow, .15, .7), '#120a0a')
        # plates riveted together
        for c, n, r_ in ((A(0, -.12, 1.7), A(0, 1, .12), 1.2), (A(0, .55, 1.5), A(0, 1, -.05), 1.), (A(0, -.62, 2.1), A(0, 1, -.55), .8)):
            d = np.abs((t.w - c) @ unit(n)); on = (np.linalg.norm(t.w - c, axis=1) < r_) * (t.wz > .95)
            t.shade(.8, t.soft(.008 - d) * on, '#050304').raise_(-.012, t.soft(.010 - d) * on)
            a = np.arctan2(t.wx, t.wz - c[2]); q = np.hypot((((a / .19) % 1) - .5) * .19 * .55, d - .055); t.light(.6, t.soft(.017 - q) * on, '#e8b060').raise_(.014, t.soft(.018 - q) * on)
        R_ = np.linalg.norm((t.w - FC) - np.outer((t.w - FC) @ FN_, FN_), axis=1); fr = (t.wy < -.85) * 1.
        t.paint(t.ramp(R_ / .36, [(0, '#ffe8a0'), (1, '#ff9a2a')]), fr * t.soft(.355 - R_) * (t.wy > -1.30)); gold(t, t.soft(.040 - np.abs(R_ - .41)) * fr * (t.wz < 1.95), .022)
        heat = np.clip(1 - np.linalg.norm((t.w - FC) * [1, .8, 1], axis=1) / 1.05, 0, 1); t.light(.55 * 1, sst(heat, .1, .8) * fr, '#ff8a28')
        for j, (c, n) in enumerate(((A(.35, -.7, 1.35), (.6, .4, .7)), (A(-.4, -.6, 1.5), (.7, .2, .7)), (A(.3, .5, 1.5), (.3, .8, .5)))):    # cracks with fire in them
            c0 = t.col.copy(); jn = joint(t, c, n, .62, .030, 11 + j); t.col = c0; t.paint(t.ramp(t.noise(.1, 3, 1), [(-1, '#ff7a14'), (1, '#ffe08a')]), jn)
        vt = np.min([np.hypot(t.wy - .02 - .22 * j, np.maximum(np.abs(t.wx) - .10, 0)) for j in range(5)], 0) * 1.; t.paint('#ffb040', t.soft(.060 - vt) * (t.wz > 1.6) * (t.wz < 2.16))
        gold(t, t.soft(.004 - S.dist(t.w, 'hoof'), .008), .003); h, k = H['h'], H['k']
        for q in (1, -1): t.shade(.9, t.soft(.07 * k - np.linalg.norm(t.w - h(.20, .055, q * .25), axis=1), .03), '#080406'); t.paint('#ff8a20', t.soft(.045 * k - np.linalg.norm(t.w - h(.84, -.09, q * .10), axis=1), .012))
    add(S.mesh(.0165, 60000, coat, 'metal', '#5e3a1e')); bull_face(S, H); horn_mesh(H['HN'], [.13, .16, .135, .085, .003])
    glow(ball((.30, .26, .30), 24, 16).move(*(FC - FN_ * .10)), key=lambda t: np.linalg.norm(t.w - FC, axis=1) / .42 + .15 * t.noise(.12, 3, 2, 'w'))
    for x in (-.20, -.07, .07, .20): L = math.sqrt(.36 ** 2 - x * x); add(tube([FC + A(x, -.02, -L), FC + A(x, -.12, 0), FC + A(x, -.02, L)], [.026] * 3, 8, 3, sharp=180).use('metal').paint('#2c1c18'))
    for j in range(5): tongue((0, .02 + .22 * j, 1.98 - .03 * j), .55 + .25 * sin(j * 2 + 1), .10, A(0, .55, 1), j, .85)
    for x, z in ((0, 1.62), (.14, 1.5), (-.14, 1.52)): tongue(FC + A(x, -.08, z - 1.42), .52, .09, A(x, -.5, 1), int(x * 50) + 40, .7)
    for q in (1, -1): tongue(H['h'](.90, -.10, q * .10), .42, .05, H['f'] - UP * .3 + H['s'] * q * .4, 60 + q, .5)
    return dict(yaw=32, pitch=-2, zoom=1.08)


# ================================================================= the labyrinth itself
def wall(R, a0, a1, th, lo_, hi_, to, paint, mat='metal'):
    """A piece of ring wall in even cells: a0..a1 in degrees, th thick, lo_..hi_ high; to(P) puts the round, flat maze where it belongs."""
    n = max(int(abs(a1 - a0) / 6), 1); nh = max(int((hi_ - lo_) / .12), 1); a = np.radians(np.linspace(a0, a1, n + 1))
    sec = [(R - th / 2, lo_ + (hi_ - lo_) * j / nh) for j in range(nh + 1)] + [(R + th / 2, hi_ - (hi_ - lo_) * j / nh) for j in range(nh + 1)]; k = len(sec)
    V = np.array([(r * sin(x), r * cos(x), h) for x in a for r, h in sec]); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)]
    for e in (0, n): q = [tuple(e * k + v for v in (j, j + 1, k - 2 - j, k - 1 - j)) for j in range(nh)]; F += q if e == 0 else [f[::-1] for f in q]
    g = Geo(V, F, sharp=35); c = np.array([V[list(f)].mean(0) for f in F]); mid = np.stack([R * c[:, 0] / np.hypot(c[:, 0], c[:, 1]), R * c[:, 1] / np.hypot(c[:, 0], c[:, 1]), np.full(len(c), (lo_ + hi_) / 2)], 1)
    ns = np.array([np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) for f in F]); fl = ((c - mid) * ns).sum(1) < 0; g.f = [f[::-1] if x else f for f, x in zip(F, fl)]
    g.p0 = V.copy(); w = to(V); T_ = to(np.eye(3)) - to(np.zeros((1, 3)))
    if np.linalg.det(T_) < 0: g.f = [f[::-1] for f in g.f]
    g.v = w; return add(g.use(mat).paint(B0).surface('smooth').brush(paint))


BZ = [(0, '#0d0c12'), (.35, '#231d22'), (.65, '#4a3626'), (1, '#8a6434')]


def maze_paint(lo_, hi_, R, th, heat=1.):
    """Dark bronze outside, the passages lit by the fire, a cap of gold."""
    def fn(t):
        r, h = np.hypot(t.x, t.y), (t.z - lo_) / (hi_ - lo_); t.paint(t.ramp(.35 + .30 * t.n[:, 2] - .15 * t.n[:, 1] + .20 * h, BZ)); t.shade(.6, sst(t.hollow, .2, .7), '#08060a')
        inn = t.soft(R - th * .30 - r); k = np.clip(heat * (1.15 - .75 * h), 0, 1); t.paint(t.ramp(1 - k, FIRE), inn * k * .95)
        cap = t.soft(t.z - hi_ + .012); gold(t, cap, .004); ln = t.soft(.010 - np.abs((h * 3 + .5) % 1 - .5) * (hi_ - lo_) / 3) * (1 - inn) * (1 - cap); t.shade(.8, ln, '#050406').raise_(-.008, ln)
        a = np.arctan2(t.x, t.y) * R; rv = np.hypot(((a / .21) % 1 - .5) * .21, t.z - (lo_ + hi_) / 2 - (hi_ - lo_) * .32); t.light(.6, t.soft(.020 - rv) * (1 - inn), '#e8b060').raise_(.014, t.soft(.022 - rv) * (1 - inn))
    return fn


def horn_paint(HS, dark=.45):
    def horn(t):
        d, k = ways(t, HS, .5); lit = t.n[:, 2] * .5 - t.n[:, 1] * .35; L = np.linalg.norm(np.diff(HS[0], axis=0), axis=1).sum()
        t.paint(t.ramp(k + .10 * lit, [(0, '#0d0c12'), (dark, '#2b2220'), (dark + .22, '#6b4f1c'), (dark + .38, O2), (1.0, '#fff0b4')])); gr = t.soft(.016 - np.abs((k * L / .13) % 1 - .5) * .13, .010) * sst(dark + .20 - k, 0, .15) * sst(k, .02, .1)
        t.shade(.8, gr, '#050403').raise_(-.014, gr); t.light(.35, sst(lit, .30, .62), '#ffe9b0')
    return horn


def asterax_c():
    """The labyrinth as a shell of bronze: ring after ring of walls opens like two hands round one fire; the outermost ring runs out into two horns."""
    C = A(0, 0, 2.02); RR = (1.42, 1.06, .72); OP = (34, 24, 13); TH_, DP = (.13, .12, .11), .46
    GP = {0: [(52, 66), (128, 138)], 1: [(84, 98)], 2: [(40, 54), (116, 132)]}; CR = {0: (30, 96, 152), 1: (62, 126)}
    for q in (1, -1):
        for i, R in enumerate(RR):
            o = math.radians(OP[i]); hx = R + .06

            def to(V, q=q, o=o, hx=hx, i=i):                                       # flat maze (x right, y up, z towards us), folded open about its outer edge
                x, y, z = V[:, 0], V[:, 1], V[:, 2] - .22 * (i > 0) * 0; dx = hx - x
                X = hx - dx * cos(o) + z * sin(o) * 1.; Y = z * cos(o) + dx * sin(o)
                return np.stack([q * (X + .05), -Y + .10, y], 1) + C
            lo0, hi0 = .0, DP + .05 * i; x = 5
            for a, b_ in [*GP[i], (175, None)]: wall(R, x, a, TH_[i], lo0, hi0, to, maze_paint(lo0, hi0, R, TH_[i], (.75, .95, 1.)[i])); x = b_
            r1 = RR[i + 1] + .02 if i < 2 else .30                                 # the floor of the passage, glowing
            wall((R + r1) / 2, 5, 175, R - r1, -.05, .0, to, lambda t, R=R, r1=r1: (t.paint(t.ramp((np.hypot(t.x, t.y) - .25) / 1.35, [(0, '#ffe08a'), (.35, '#ff9a2a'), (.75, '#a83a0c'), (1, '#4a1a10')])), t.paint('#141016', (t.z < -.02) * 1.)))
            for a in CR.get(i, ()): wall((R + r1) / 2, a - 3.2 / R, a + 3.2 / R, R - r1 - .06, .0, hi0 - .10, to, maze_paint(lo0, hi0 - .10, R, 9, .8))
    f0 = A(0, -.46, 2.02); glow(ball((.40, .40, .40), 28, 18).move(*f0), key=lambda t: np.linalg.norm(t.w - f0, axis=1) / .6 - .35 + .25 * t.noise(.16, 3, 2, 'w'))
    for j in range(9): a = 2 * pi * j / 9; tongue(f0 + A(sin(a) * .18, -.08, cos(a) * .18), .62 + .25 * (cos(a) > 0), .13, A(sin(a) * .75, -.45, cos(a) + .55), j, .75)
    H_ = Stone(); HS = []
    for q in (1, -1):
        P = [A(q * 1.80 * sin(a), .02, 2.02 + 1.80 * cos(a)) for a in np.radians([181, 158, 132, 106, 80, 56])] + [A(q * 1.22, -.02, 3.42), A(q * 1.28, -.10, 3.92), A(q * 1.72, -.22, 4.36), A(q * 2.34, -.34, 4.52)]
        H_.limb(P, [.17, .19, .205, .22, .23, .225, .20, .155, .095, .004], k=.02, res=6, squash=((0, 1, 0), 1.0)); HS.append(spline(np.array(P), 6))
    add(H_.mesh(.0180, 16000, horn_paint(HS, .40), 'metal', B0))
    return dict(yaw=24, pitch=5, zoom=1.08)


def asterax_d():
    """The labyrinth as a spinning top: stepped rings of walls run down to a point like a drill, fire stands in the shaft, and two horns sweep round it as blades."""
    ax = unit(A(.16, -.34, 1)); e1 = unit(np.cross(A(0, 1, 0), ax)); e2 = np.cross(ax, e1); O = A(0, 0, .02)
    to = lambda V: O + np.outer(V[:, 0], e1) + np.outer(V[:, 1], e2) + np.outer(V[:, 2], ax)
    RR, LO, TOP = (1.62, 1.26, .90, .56), (2.62, 2.10, 1.60, 1.14), 3.20; ST_ = (0, 40, 95, 150)
    for i, (R, lo0) in enumerate(zip(RR, LO)):
        hi0 = TOP - .06 * i
        for j in range(3): a0 = ST_[i] + 120 * j; wall(R, a0, a0 + (106, 104, 100, 92)[i], .12, TOP - .50, hi0, to, maze_paint(TOP - .50, hi0, R, .12, (.55, .75, .95, 1.)[i]))
        wall(R, 0, 360, .12, lo0, TOP - .50, to, maze_paint(lo0, TOP - .50, R, .12, .4))         # the drum below the gaps
        r1 = RR[i + 1] - .02 if i < 3 else .30
        wall((R + r1) / 2, 0, 360, R - r1, TOP - .52, TOP - .47, to, lambda t: t.paint(t.ramp((np.hypot(t.x, t.y) - .3) / 1.3, [(0, '#ffe08a'), (.4, '#ff9a2a'), (.8, '#a83a0c'), (1, '#4a1a10')])))
        wall((R + r1) / 2, 0, 360, R - r1 + .1, lo0 - .03, lo0 + .05, to, maze_paint(lo0 - .03, lo0 + .05, 0, 0, 0))
        for a in ((20, 170, 280), (75, 215, 330), (130, 300))[i] if i < 3 else (): wall((R + r1) / 2, a - 3, a + 3, R - r1 - .05, TOP - .50, hi0 - .10, to, maze_paint(TOP - .50, hi0 - .10, R, 9, .8))
    d = lathe([(0, 0), (.06, .22), (.16, .54), (.30, .88), (.46, 1.10), (.52, 1.20), (0, 1.22)], 28, 2, 180); d.p0 = d.v.copy(); d.v = to(np.asarray(d.v))

    def drill(t):
        a = np.arctan2(t.x, t.y); r = np.hypot(t.x, t.y); t.paint(t.ramp(t.z / 1.2 + .2 * t.n[:, 0], [(0, '#fff0b8'), (.3, O2), (.8, O1), (1, O0)])); g_ = np.abs(((a / (2 * pi) * 3 + t.z * 2.4) % 1) - .5); t.shade(.75, sst(g_, .16, .04), '#2a1604').raise_(-.02, sst(g_, .16, .04))
    add(d.use('metal').paint(O2).surface('smooth').brush(drill))
    f0 = to(np.array([[0, 0, TOP - .38]]))[0]; glow(ball((.32, .32, .36), 24, 16).move(*f0), key=lambda t: np.linalg.norm(t.w - f0, axis=1) / .55 - .3 + .25 * t.noise(.16, 3, 2, 'w'))
    for j in range(8): a = 2 * pi * j / 8; tongue(f0 + e1 * sin(a) * .16 + e2 * cos(a) * .16, .95 + .2 * sin(j * 2), .15, ax + e1 * sin(a) * .25 + e2 * cos(a) * .25, j, .8)
    H_ = Stone(); HS = []
    for q in (0, 1):
        P = [to(np.array([[r * sin(math.radians(a + 180 * q)), r * cos(math.radians(a + 180 * q)), h]]))[0] for a, r, h in ((196, 1.52, 2.88), (214, 1.86, 2.90), (238, 2.28, 2.92), (264, 2.62, 2.96), (290, 2.80, 3.04), (316, 2.72, 3.16))]
        H_.limb(P, [.20, .265, .245, .19, .115, .004], k=.02, res=8); HS.append(spline(np.array(P), 8))
    add(H_.mesh(.0180, 13000, horn_paint(HS, .34), 'metal', B0))
    return dict(yaw=24, pitch=9, zoom=1.08)


card = globals()[NAME]()
m.stance({})
m.move('idle', 10, {0: {}, 10: {}}, loop=True)
m.finish(card=dict(clip='idle', frame=0, **card), ao_tint='#7a6a9a')
