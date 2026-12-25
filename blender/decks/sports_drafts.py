"""Sports, two drafts each for jabberclaw and volanta: real shape, colour and light as one still picture, no rig, no clips. Nothing is written into assets/.
    /opt/blender-venv/bin/python blender/decks/sports_drafts.py jabberclaw_a --out=build/draft/jabberclaw_a      # then build/draft/jabberclaw_a/jabberclaw_art.png"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sports_things import *

LQ = (LQ_LO, globals()['LQ'], LQ_HI)
bronze = lambda t, m=1.: t.paint(t.ramp(t.n[:, 2] * .75 - t.n[:, 1] * .25, [(-1, '#3f1c0c'), (-.1, '#a3622a'), (.55, '#d8964a'), (1, '#ffdf9e')]), m)


def thing(slug, H):
    c = Thing(slug, slug, H=H, role='small', attribute='EARTH', level=3, atk=0, defense=0, accent='#f47b20', range='melee', reach=3.5, lore='')
    c.bone('body', (0, 0, .5), (0, 0, 1), 'root')
    return c


def rod(p, q, r, **k):
    return tube([p, (A(*p) + A(*q)) / 2, q], [r] * 3, 12, 1, sharp=60, **k)


def beam4(p, q, r, up=(1, 0, 0)):
    g = tube([p, A(*p) + (A(*q) - A(*p)) * .5, q], [r] * 3, 4, 1, cap='flat', up=up, section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], sharp=30).bevel(.014, 1).subdiv(2, simple=True)
    g.sharp = 30
    return g


def chain(p, q, r=.055, w=.017):
    """Links from p to q, every other one turned."""
    p, q = A(*p), A(*q)
    d = unit(q - p)
    s = unit(np.cross(d, A(.3, .9, .2)))
    u = np.cross(d, s)
    n = max(2, int(round(np.linalg.norm(q - p) / (r * 2.5))))
    out = []
    for i in range(n):
        c_ = p + (q - p) * (i + .5) / n
        e = s if i % 2 else u
        h = np.linalg.norm(q - p) / n * .5 + w * 1.4
        out.append(tube([c_ + e * r * .75 * math.sin(a) + d * h * math.cos(a) for a in np.linspace(0, 2 * math.pi, 13)], w, 6, 1, sharp=180))
    return join(out)


def pad_(t, col, z0, every):
    hide(t, col)
    k = np.abs(((t.wz - z0) / every) % 1 - .5) * every
    t.shade(.6, t.soft(.008 - k), '#4a1810').raise_(.014, smoothstep(k, 0, .06))
    light(t, .8, '#4a1420', .7, .10)


# ================================================================ jabberclaw A: a siege ram; its head is a bronze boxing fist
def jabberclaw_a():
    c = thing('jabberclaw', 2.8)
    ZR = 1.52
    wood = lambda al: lambda t: (oak(t, al), light(t, .78, '#4a1420', .6, .08))[0]
    # chassis and four solid wheels
    for x in (1, -1):
        put(c, beam4((x * .72, -1.15, .62), (x * .72, 1.75, .62), (.10, .12)), lambda t: (oak(t, 'y'), gold(t, t.soft(np.abs(t.wy - .3) - 1.30)), light(t, .8, '#4a1420', .6, .08)))
        for y in (-.72, 1.30):
            g = lathe([(0, -.13), (.13, -.13), (.16, -.09), (.40, -.075), (.44, -.10), (.55, -.10), (.55, .10), (.44, .10), (.40, .075), (.16, .09), (.13, .13), (0, .13)], 44, 1, 50).rot(0, 90, 0).move(x * .98, y, .55)

            def wh(t, y=y):
                r = np.hypot(t.wy - y, t.wz - .55)
                lacquer(t)
                a = np.arctan2(t.wy - y, t.wz - .55)
                s = np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2
                ivory(t, t.soft(.17 + .24 * np.clip(s - .45, 0, .55) * 1.8 - r))
                iron(t, t.soft(r - .475))
                gold(t, np.maximum(t.soft(.15 - r), t.soft(.012 - np.abs(r - .46))))
                stud = t.soft(.016 - np.hypot(((a / (2 * np.pi) * 16) % 1 - .5) * 2 * np.pi / 16 * r, r - .515))
                gold(t, stud)
                shine(t, .8)
            put(c, g, wh)
    for y in (-.72, 1.30):
        put(c, rod((-1.0, y, .55), (1.0, y, .55), .06), solid(iron), mat='metal')
        put(c, beam4((-.72, y + .32, .62), (.72, y + .32, .62), (.08, .08), (0, 1, 0)), wood('x'))
    # four ring posts with pads, the ropes on both sides, a crown of beams
    for i, (x, y) in enumerate(((.72, -.98), (.72, 1.55), (-.72, 1.55), (-.72, -.98))):
        put(c, lathe([(0, .66), (.10, .66), (.105, .72), (.066, .78), (.062, 2.42), (.10, 2.46), (.105, 2.56), (.05, 2.62), (.075, 2.72), (.03, 2.82), (0, 2.84)], 20, 1, 60).move(x, y, 0), solid(gold), mat='metal')
        q = A(0, -1 if y > 0 else 1, 0)
        put(c, tube([(0, 0, .98), (0, 0, 1.02), (0, 0, 1.55), (0, 0, 2.18), (0, 0, 2.22)], [(.12, .08), (.155, .11), (.155, .11), (.155, .11), (.12, .08)], 18, 3, cap='flat', up=(0, 1, 0), sharp=60).move(x, y + q[1] * .08, 0),
            lambda t, i=i: pad_(t, LQ if i % 2 == 0 else (IV_LO, IV, IV_HI), 1.0, .30), mat='skin')
    for x in (1, -1):
        for z in (1.10, 1.42, 1.74, 2.06):
            put(c, tube([(x * (.72 + .05 * math.sin(math.pi * k)), -.98 + 2.53 * k, z - .05 * math.sin(math.pi * k)) for k in np.linspace(0, 1, 13)], .030, 7, 1, sharp=180),
                lambda t, z=z: light((lacquer if round((z - 1.1) / .32) % 2 else ivory)(t).shade(.45, smoothstep(np.abs((t.wy / .07 + t.wz * 9) % 1 - .5) * 2, .7, 1), '#4a2a28'), .85), mat='cloth')
        put(c, beam4((x * .72, -1.12, 2.50), (x * .72, 1.70, 2.50), (.055, .07)), solid(lacquer), mat='metal')
    for y in (-.62, 1.12):
        put(c, beam4((-.74, y, 2.55), (.74, y, 2.55), (.06, .07), (0, 1, 0)), solid(lacquer), mat='metal')
        for x in (.22, -.22):
            put(c, chain((x * 1.4, y, 2.48), (x, y - .22, ZR + .16), .05, .016), solid(iron), mat='metal')
    # the ram: a trunk with bands of iron
    def trunk(t):
        oak(t, 'y')
        a = np.arctan2(t.wx, t.wz - ZR)
        for y in (-.84, -.05, .90, 1.75):
            k = t.band(t.wy, y, .15)
            iron(t, k); t.raise_(.012, k)
            gold(t, np.maximum(t.band(t.wy, y - .085, .022), t.band(t.wy, y + .085, .022)))
            gold(t, t.soft(.020 - np.hypot(((a / (2 * np.pi) * 10) % 1 - .5) * 2 * np.pi / 10 * .24, t.wy - y)))
        light(t, .85, '#4a1420', .6, .1)
    put(c, tube([(0, 2.15, ZR), (0, 2.05, ZR), (0, 1.0, ZR), (0, 0, ZR), (0, -1.05, ZR)], [.20, .235, .245, .25, .26], 24, 3, cap='flat', sharp=60), trunk)
    # the fist
    k = 1.12
    F0 = A(0, -1.98, ZR)
    E = lambda r, at: ball(tuple(q * k for q in r), 26, 18).move(*(F0 + A(*at) * k))
    parts = [E((.60, .66, .66), (0, -.10, .0)), E((.58, .44, .56), (0, -.36, -.06)), E((.46, .40, .46), (0, .42, 0)),
             tube([F0 + A(*q) * k for q in ((.10, .52, .34), (.12, .34, .62), (.13, .04, .80), (.12, -.30, .78), (.10, -.52, .62))], [.15 * k, .20 * k, .21 * k, .19 * k, .13 * k], 18, 5, sharp=180)]
    g = fuse(parts, voxel=.030, smooth=5, tris=9000)

    def glove(t):
        x, y, z = [(q - o) / k for q, o in zip((t.wx, t.wy, t.wz), F0)]
        bronze(t)
        n = t.noise(.10, 3, 2)
        t.shade(.22, smoothstep(n, .1, .9), '#5a2a14')
        s = np.abs(z - .44 + .10 * y) + 9 * (y > .30) + 9 * (np.abs(x - .11) > .5)          # the seam under the thumb; the mitt itself stays plain
        t.shade(.7, t.soft((.014 - s) * k), '#2a0e06').raise_(-.012, t.soft((.018 - s) * k))
        q = np.abs(z + .30) + 9 * (y > .5)                                     # a sewn seam low round the mitt; no disc on its cheek, that would be an eye
        t.shade(.7, t.soft((.011 - q) * k), '#2a0e06').raise_(-.010, t.soft((.015 - q) * k))
        gold(t, t.soft((.008 - np.abs(q - .036)) * k) * t.soft((.28 - np.abs((np.arctan2(x, -y) / .11) % 1 - .5)) * .05))
        light(t, .85, '#4a1a10', .7, .12)
    put(c, g, glove, mat='metal')
    for x in (-.40, -.135, .135, .40):                                          # brass knuckles: a bar with four studs
        put(c, lathe([(0, .17), (.06, .155), (.105, .10), (.125, .0), (.125, -.10), (0, -.12)], 24, 3, 180).scale(k).aim(tuple(F0 + A(x, -.775 + .45 * x * x, .10) * k), (x * .7, -1, .12), (0, 0, 1)), solid(gold, .95), mat='metal')
    put(c, tube([F0 + A(q, -.76 + .45 * q * q, .10) * k for q in np.linspace(-.54, .54, 11)], [(.05, .13)] * 11, 12, 1, up=(0, 1, 0), sharp=60), solid(gold, .9), mat='metal')
    g = lathe([(.30, .0), (.44, .0), (.50, .05), (.47, .12), (.43, .30), (.46, .42), (.53, .50), (.50, .56), (.30, .56)], 44, 3, 60).scale(k).rot(-90, 0, 0).move(0, -1.60, ZR)

    def cuff(t):
        hide(t, LQ, .03)
        y = t.wy + 1.60
        gold(t, np.maximum(t.band(y, .05 * k, .09), t.band(y, .51 * k, .10)))
        a = np.arctan2(t.wx, t.wz - ZR) * .47 * k
        z = np.abs((y / .10) % 1 - .5) * .10
        m = np.abs(np.abs(a) - .09 + .0) + 0
        ivory(t, t.soft(.016 - np.abs(np.abs(a) - np.abs(((y / .10) % 2) - 1) * .13)) * (y > .12 * k) * (y < .44 * k))
        light(t, .85, '#4a1420', .7, .1)
    put(c, g, cuff, mat='skin')
    return c, dict(yaw=52, pitch=8)


# ================================================================ jabberclaw B: the ring bell as a wrecking ball
def jabberclaw_b():
    c = thing('jabberclaw', 4.0)
    oakb = lambda al: lambda t: (oak(t, al), light(t, .8, '#4a1420', .6, .08))[0]
    Y0 = .95
    # a corner of the ring on wheels
    for x in (1, -1):
        put(c, beam4((x * .70, Y0 - 1.25, .52), (x * .70, Y0 + 1.25, .52), (.10, .12)), lambda t: (oak(t, 'y'), gold(t, t.soft(np.abs(t.wy - Y0) - 1.12)), light(t, .8, '#4a1420', .6, .08)))
        for y in (Y0 - .85, Y0 + .85):
            g = lathe([(0, -.13), (.13, -.13), (.16, -.09), (.34, -.075), (.38, -.10), (.48, -.10), (.48, .10), (.38, .10), (.34, .075), (.16, .09), (.13, .13), (0, .13)], 40, 1, 50).rot(0, 90, 0).move(x * .96, y, .48)
            def wh(t, y=y):
                r = np.hypot(t.wy - y, t.wz - .48); a = np.arctan2(t.wy - y, t.wz - .48)
                lacquer(t); ivory(t, t.soft(.15 + .20 * np.clip(np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2 - .45, 0, .55) * 1.8 - r))
                iron(t, t.soft(r - .405)); gold(t, np.maximum(t.soft(.13 - r), t.soft(.012 - np.abs(r - .39)))); shine(t, .8)
            put(c, g, wh)
    for y in (-.85, 0, .85):
        put(c, beam4((-.70, Y0 + y, .54), (.70, Y0 + y, .54), (.08, .09), (0, 1, 0)), oakb('x'))
    # the post stands in the middle, four struts hold it
    put(c, tube([(0, Y0, .45), (0, Y0, 1.2), (0, Y0, 2.4), (0, Y0, 3.30)], [.15, .14, .125, .12], 20, 2, sharp=60), solid(iron), mat='metal')
    put(c, tube([(0, Y0, .98), (0, Y0, 1.04), (0, Y0, 1.6), (0, Y0, 2.3), (0, Y0, 2.36)], [.20, .27, .27, .27, .20], 28, 3, cap='flat', sharp=60), lambda t: (pad_(t, LQ, 1.0, .33), ivory(t, np.maximum(t.band(t.wz, 1.12, .05), t.band(t.wz, 2.22, .05))))[0], mat='skin')
    for x in (1, -1):
        for y in (1, -1):
            put(c, beam4((x * .66, Y0 + y * .82, .56), (x * .07, Y0 + y * .08, 1.75), (.055, .055)), oakb('z'))
    # the beam: long in front, short behind, a block of iron at its end
    tl = math.radians(20)
    J = lambda s, u=0.: A(0, Y0 - s * math.cos(tl) , 3.30 + s * math.sin(tl)) + A(0, math.sin(tl), math.cos(tl)) * u
    def jib(t):
        oak(t, 'y'); s_ = (Y0 - t.wy) / math.cos(tl)
        for q in (-.95, -.32, .32, 1.15, 1.95):
            iron(t, t.band(s_, q, .11)); gold(t, np.maximum(t.band(s_, q - .065, .018), t.band(s_, q + .065, .018)))
        light(t, .9, '#4a1420', .6, .1)
    put(c, beam4(tuple(J(-1.15)), tuple(J(2.25)), (.11, .15)), jib)
    put(c, lathe([(0, -.20), (.19, -.20), (.24, -.15), (.24, .15), (.19, .20), (0, .20)], 28, 1, 50).rot(0, 90, 0).move(0, Y0, 3.30), solid(gold), mat='metal')
    put(c, tube([J(1.55, .12), J(.0, .80)], .022, 8, 1), solid(iron), mat='metal'); put(c, tube([J(-.95, .12), J(.0, .80)], .022, 8, 1), solid(iron), mat='metal')
    put(c, tube([J(0, .10), J(0, .86)], [.07, .035], 10, 1), solid(gold), mat='metal')
    W0 = J(-1.0) - A(0, 0, .52)
    def weight(t):
        iron(t)
        x, z = t.wx, t.wz - W0[2]
        fr = np.abs(t.n[:, 2]) < .5
        lacquer(t, t.soft(.09 - np.abs(z)) * fr); gold(t, t.soft(.012 - np.abs(np.abs(z) - .105)) * fr)
        shine(t, .95)
    put(c, firm(block((.62, .62, .66), .84, .05, 2)).move(*W0), weight, mat='metal')
    put(c, rod(tuple(W0 + A(0, 0, .3)), tuple(J(-1.0)), .05), solid(gold), mat='metal')
    put(c, lathe([(0, -.13), (.16, -.13), (.19, -.08), (.13, 0), (.19, .08), (.16, .13), (0, .13)], 28, 1, 50).rot(0, 90, 0).move(*J(2.12, -.12)), solid(gold), mat='metal')
    # chain and bell, at the height of the swing
    T = J(2.12, -.28)
    sw = math.radians(36)
    d = A(.0, -math.sin(sw), -math.cos(sw))
    Lc, S = 1.05, 1.22
    put(c, chain(T, T + d * Lc, .085, .027), solid(iron, .95), mat='metal')
    B0 = T + d * (Lc - .05)
    face = tuple(np.cross(d, A(1, 0, 0)))
    prof = [(0, -.02), (.10, .0), (.12, .10), (.20, .15), (.40, .24), (.52, .42), (.57, .66), (.63, .88), (.74, 1.02), (.78, 1.08), (.74, 1.13), (.62, 1.10), (.50, .92), (.44, .60), (.30, .36), (0, .30)]

    def bell(t):
        z = t.z / S
        bronze(t)
        r, a = np.hypot(t.x, t.y) / S, np.arctan2(t.x, t.y)
        inn = t.soft(((t.n[:, 0] * 0) + np.interp(z, [.24, .42, .66, .88, 1.02], [.34, .46, .51, .57, .66]) - r) * S) * (z > .25)
        for q, w in ((.30, .03), (.36, .015), (.98, .03)):
            gold(t, t.band(z, q, w) * (1 - inn))
        lacquer(t, t.band(z, .60, .22) * (1 - inn))
        u = ((a / (2 * np.pi) * 10) % 1 - .5) * 2 * np.pi / 10 * r
        gold(t, t.soft((.085 - np.abs(u) * .9 - np.abs(z - .60)) * S) * (1 - inn))
        gold(t, np.maximum(t.band(z, .48, .018), t.band(z, .72, .018)) * (1 - inn))
        t.paint(t.ramp(z, [(.3, '#160a08'), (.8, '#3a180c'), (1.1, '#7a3a18')]), inn)
        light(t, .95, '#4a1a10', .7, .1)
    put_ = lambda g, fn, mat='metal': c.add(fresh(g).aim(tuple(B0), tuple(d), face).use(mat).surface('smooth').brush(fn), 'body')
    put_(lathe(prof, 56, 3, 60).scale(S), bell)
    SP = []
    for n, r, z, L_, w, up in ((10, .72, 1.00, .46, .105, .25), (8, .55, .62, .34, .085, -.05), (6, .36, .24, .26, .07, -.5)):
        for i in range(n):
            q = 2 * math.pi * (i + (.5 if n == 8 else 0)) / n
            o = A(math.cos(q), math.sin(q), 0)
            dr = unit(o + A(0, 0, up))
            p = (o * r + A(0, 0, z)) * S
            SP.append(tube([p - dr * .08, p + dr * .03, p + dr * L_ * S * .45, p + dr * L_ * S], [w * S * 1.1, w * S, w * S * .52, .003], 10, 2, sharp=180))
    put_(join(SP), lambda t: (iron(t), gold(t, t.soft(.0)) if False else None, light(t, 1., '#2a1010', .6, .25))[0])
    put_(lathe([(0, .35), (.045, .35), (.05, .85), (.10, .95), (.17, 1.08), (.17, 1.18), (.10, 1.27), (.045, 1.33), (.04, 1.42), (0, 1.43)], 24, 3, 180).scale(S), lambda t: (iron(t), t.paint(t.ramp(t.z / S, [(1.05, '#ffb050'), (1.3, '#fff0c0')]), t.soft(t.z / S - 1.10)), None)[2], 'metal')
    return c, dict(yaw=58, pitch=5)


# ================================================================ the shuttlecock, as a part: nose at s = 0, feathers behind it along +z
def cock(c, at0, D_, S=1., N=16, tip=True, spread=1., long=1.):
    at0, D_ = A(*at0), unit(D_)
    face = tuple(unit(A(0, 0, 1) - D_ * D_[2]))
    lay = lambda g, fn, mat='bone': c.add(fresh(g).aim(tuple(at0), tuple(D_), face).use(mat).surface('smooth').brush(fn), 'body')
    def nose(t):
        a, r, z = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y) / S, t.z / S
        hide(t, (IV_LO, IV, IV_HI), .030)
        lacquer(t, t.band(z, .60, .16))
        gold(t, np.maximum(t.band(z, .51, .025), t.band(z, .69, .025)))
        k = np.abs(((a / (2 * np.pi) * 14) % 1) - .5) * 2 * np.pi / 14 * r + np.abs(z - .60)
        gold(t, t.soft((.040 - k) * S))
        light(t, .85, '#4a1420', .6, .06)
    lay(lathe([(0, 0), (.16, .02), (.31, .10), (.415, .24), (.45, .42), (.445, .60), (.42, .72), (.36, .75), (0, .75)], 44, 3, 180).scale(S), nose, 'skin')
    if tip:                                                                    # a bolt needs a point
        lay(lathe([(0, -.62), (.035, -.50), (.10, -.22), (.20, -.02), (.27, .07), (.24, .12), (0, .12)], 4, 1, 25).scale(S), solid(iron, 1.), 'metal')
        lay(lathe([(.18, -.01), (.30, .055), (.34, .12), (.28, .13), (.18, .08)], 36, 2, 60).scale(S), solid(gold), 'metal')
    R0, R1, S0, S1 = .37, .37 + .74 * spread, .70, .70 + 1.72 * long
    LV = math.hypot(R1 - R0, S1 - S0)
    zz, kw = [0, .40, .50, .62, .78, .90, .97, 1.], [.028, .030, .085, .150, .200, .195, .135, .04]
    def feather(t):
        x, z = t.x / S, t.z / S / LV
        v = (t.z / S - np.abs(x) * 1.15) / .040
        f = np.abs(v - np.floor(v) - .5) * 2
        t.paint(t.ramp(z, [(.25, IV_LO), (.45, IV), (.8, IV_HI)])).shade(.30, smoothstep(f, .72, 1.0), '#8a7068').raise_(.004, 1 - f)
        lacquer(t, t.soft((z - .84) * LV * S)); gold(t, t.soft((.012 - np.abs(z - .84) * LV) * S))
        q = t.soft((.024 - np.abs(x)) * S)
        t.paint(t.ramp(z, [(0, '#c79a55'), (.4, IV_HI), (1, IV)]), q).raise_(.006, q)
    F_ = []
    for i in range(N):
        v, f = [], []
        for z in np.linspace(0, 1, 13):
            w = np.interp(z, zz, kw)
            for u in (-1, -.5, 0, .5, 1):
                v.append((u * w, .05 * u * u * w / .25 - (.018 if u == 0 else 0), z * LV - .05 * u * u * (z > .9)))
        for j in range(12):
            for k in range(4):
                a = j * 5 + k; f.append((a, a + 1, a + 6, a + 5))
        g = Geo(np.array(v) * S, f, sharp=180).solidify(.016 * S); g.p0 = g.v.copy()
        q = 2 * math.pi * i / N; o = A(math.sin(q), -math.cos(q), 0); up = unit(o * (R1 - R0) + A(0, 0, S1 - S0))
        F_.append(board(g.rot(0, 0, 14), (o * (R0 + .02 * (i % 2)) + A(0, 0, S0)) * S, unit(o - up * (o @ up)), up))
    g = join(F_).aim(tuple(at0), tuple(D_), face)
    c.add(g.use('hair').surface('smooth').brush(feather), 'body')
    for s in (1.06, 1.36):
        R = R0 + (R1 - R0) * (s - S0) / (S1 - S0) + .012
        lay(unlid(lathe([(R, s - .034), (R + .040, s - .030), (R + .048, s), (R + .044, s + .030), (R + .006, s + .034), (R, s - .034)], 64, 1, 50), 64).scale(S), solid(gold, .9), 'metal')
    lay(lathe([(0, .74), (.33, .80), (.34, 1.0), (.22, 1.06), (0, 1.5)], 28, 3, 180).scale(S), lambda t: t.paint(t.ramp(t.z / S, [(.8, '#fffdf0'), (1.1, '#ffe39a'), (1.5, '#ff9a30')])), 'glow:#ffdc90')


# ================================================================ volanta A: a crossbow; the bow is two rackets, the bolt a shuttlecock
def volanta_a():
    c = thing('volanta', 2.9)
    el = math.radians(9)
    D_ = A(0, math.cos(el), -math.sin(el))                                       # backwards along the stock, which points a little up
    O = A(0, 0, 1.72)
    at = lambda y, up=0., x=0.: O + D_ * y + A(0, math.sin(el), math.cos(el)) * up + A(x, 0, 0)
    def stock(t):
        lacquer(t)
        s = (A(t.wx, t.wy, t.wz).T - O) @ D_
        gold(t, np.maximum.reduce([t.band(s, q, .07) for q in (-1.02, -.25, .62, 1.45)]))
        ivory(t, t.soft(.030 - np.abs(t.wx)) * (t.n[:, 2] < .5) + t.soft(.022 - np.abs((t.wz - O[2] + s * math.sin(el)) + .10)) * (np.abs(t.wx) > .1))
        shine(t, .85)
    put(c, tube([at(-1.15, -.16), at(-.9, -.16), at(.4, -.16), at(1.2, -.18), at(1.9, -.30), at(2.35, -.42)], [(.14, .11), (.17, .13), (.17, .14), (.16, .14), (.14, .21), (.12, .27)], 4, 5, cap='flat', up=(1, 0, 0), section=[(1, 1), (-1, 1), (-1, -1), (1, -1)], sharp=35), stock)
    # the bow: two rackets, handle to handle
    for x in (1, -1):
        H0, H1, HC = at(-.95, -.10, x * .10), at(-1.02, -.04, x * .78), at(-.52, .06, x * 1.76)
        ax = unit(HC - H1)
        n0 = A(0, -.42, .91); n0 = unit(n0 - ax * (n0 @ ax))                    # the rackets lie like the arms of a bow, a little turned to the front
        up = np.cross(n0, ax)
        nrm = np.cross(ax, up) * x
        RA, RB = .98, .74
        def grip(t):
            hide(t, (LE_LO, LE, LE_HI), .02)
            k = np.abs((t.z / .075 + np.arctan2(t.x, t.y) / (2 * np.pi)) % 1 - .5) * 2
            t.shade(.5, smoothstep(k, .7, 1), '#2a0e08').raise_(.006, 1 - k)
            light(t, .9, '#4a1420', .6, .1)
        put(c, tube([H0, (H0 + H1) / 2, H1], [.085, .080, .070], 14, 3, sharp=180), grip, mat='skin')
        nk = HC - ax * RA
        put(c, tube([H1 - ax * .05, H1 + ax * .03], .10, 14, 1), solid(gold), mat='metal')
        for q in (1, -1):                                                        # the open throat
            put(c, tube([H1, (H1 + nk) / 2 + up * q * .04, HC + ax * RA * math.cos(math.radians(152)) + up * q * RB * math.sin(math.radians(152))], [.050, .045, .045], 10, 4, sharp=180), solid(lacquer), mat='metal')
        def frame_(t):
            lacquer(t)
            p = A(t.wx, t.wy, t.wz).T - HC
            a = np.arctan2(p @ up / RB, p @ ax / RA)
            gold(t, t.soft((np.cos(a * 1) - .80) * .3) + t.soft((np.abs(np.sin(a)) - .965) * .3))
            ivory(t, t.soft(.012 - np.abs(p @ nrm)) * 1.)
            shine(t, .9)
        put(c, tube([HC + ax * RA * math.cos(q) + up * RB * math.sin(q) for q in np.linspace(0, 2 * math.pi, 65)], [(.060, .075)] * 65, 10, 1, up=tuple(nrm), sharp=60), frame_, mat='bone')
        net = []
        for i in np.linspace(-.84, .84, 10):
            h = RB * math.sqrt(1 - i * i) * .97; net.append(tube([HC + ax * RA * i - up * h, HC + ax * RA * i + up * h], .0105, 5, 1, sharp=180))
        for i in np.linspace(-.80, .80, 7):
            w = RA * math.sqrt(1 - i * i) * .97; net.append(tube([HC + up * RB * i - ax * w + nrm * .012, HC + up * RB * i + ax * w + nrm * .012], .0105, 5, 1, sharp=180))
        put(c, join(net), lambda t: light(ivory(t), .95), mat='cloth')
        tipx = HC + ax * (RA + .03)
        put(c, tube([tipx - ax * .06, tipx + ax * .10, tipx + ax * .30 + A(0, .12, 0)], [.11, .085, .01], 10, 3, sharp=180), solid(gold), mat='metal')
        put(c, tube([tipx - ax * .03, at(1.28, .10, x * .03)], .032, 7, 1, sharp=180), lambda t: t.paint('#fff0c8'), mat='glow:#ffdc90')    # the string, drawn and alight
    put(c, tube([at(-1.25, -.10), at(-.72, -.10)], [(.20, .17)] * 2, 20, 1, cap='flat', sharp=40), solid(gold), mat='metal')
    cock(c, at(-1.62, .20), D_, S=.74, spread=.62, long=.85)
    put(c, lathe([(0, -.11), (.16, -.11), (.19, -.07), (.19, .07), (.16, .11), (0, .11)], 28, 1, 50).rot(0, 90, 0).move(*at(1.32, -.02)), solid(gold), mat='metal')
    put(c, tube([at(1.05, -.28), at(1.15, -.46), at(1.42, -.56)], [.035, .035, .028], 8, 4, sharp=180), solid(gold), mat='metal')
    # the carriage: two wheels and a tail of oak
    YW, RWH = .35, .66
    for x in (1, -1):
        rim = unlid(lathe([(.52, -.055), (.585, -.055), (.59, -.065), (.66, -.065), (.66, .065), (.59, .065), (.585, .055), (.52, .055), (.52, -.055)], 52, 1), 52)
        P_ = [rim, lathe([(0, -.15), (.07, -.15), (.13, -.09), (.14, 0), (.13, .09), (.07, .15), (0, .15)], 24, 2, 180)]
        for i in range(8):
            q = 2 * math.pi * i / 8; e = A(math.sin(q), math.cos(q), 0)
            P_.append(tube([e * .10, e * .30, e * .55], [(.040, .044), (.028, .034), (.036, .036)], 8, 3, up=(0, 0, 1)))
        def wheelp(t):
            r = np.hypot(t.wy - YW, t.wz - RWH)
            lacquer(t); iron(t, t.soft(r - .60)); gold(t, np.maximum(t.soft(.15 - r), t.soft(.010 - np.abs(r - .595)))); shine(t, .85)
        g = join(P_); g.sharp = 60
        put(c, g.rot(0, 90, 0).move(x * .56, YW, RWH), wheelp)
        put(c, beam4((x * .30, YW - .05, RWH + .02), (x * .13, YW - .10, 1.42), (.06, .075)), lambda t: (oak(t, 'z'), light(t, .85, '#4a1420', .6, .1))[0])
        put(c, beam4((x * .28, YW - .10, RWH), (x * .07, 2.35, .10), (.055, .08)), lambda t: (oak(t, 'y'), gold(t, t.soft(t.wy - 2.12)), light(t, .85, '#4a1420', .6, .1))[0])
    put(c, rod((-.56, YW, RWH), (.56, YW, RWH), .055), solid(iron), mat='metal')
    put(c, rod((-.24, YW - .10, 1.48), (.24, YW - .10, 1.48), .09), solid(gold), mat='metal')
    return c, dict(yaw=46, pitch=32)


# ================================================================ volanta B: a comet that drills; its feathers are blades
def volanta_b():
    c = thing('volanta', 3.0)
    ti = math.radians(33)
    D_ = A(0, math.cos(ti), math.sin(ti)); O = A(0, -1.75, .62); face = (0, -math.sin(ti), math.cos(ti))
    lay = lambda g, fn, mat='metal': c.add(fresh(g).aim(tuple(O), tuple(D_), face).use(mat).surface('smooth').brush(fn), 'body')
    # the drill
    nz, na, LD = 60, 72, 1.55
    V = [(0, 0, -.02)]
    prof = lambda k: .62 * k ** .82
    for i in range(1, nz + 1):
        k = i / nz
        for j in range(na):
            a = 2 * math.pi * j / na
            q = (a / (2 * math.pi) * 3 + 2.3 * k ** .8) % 1
            r = prof(k) * (.70 + .34 * (q ** 1.6 if q < .9 else (1 - q) / .1 * .9 ** 1.6))
            V.append((r * math.cos(a), r * math.sin(a), k * LD))
    F = [(0, 1 + (j + 1) % na, 1 + j) for j in range(na)] + [(1 + i * na + j, 1 + i * na + (j + 1) % na, 1 + (i + 1) * na + (j + 1) % na, 1 + (i + 1) * na + j) for i in range(nz - 1) for j in range(na)]
    g = Geo(np.array(V), F, sharp=48)
    if (g.normals()[na * 20 + 5] @ A(*V[na * 20 + 5][:2], 0)) < 0:
        g.f = [q[::-1] for q in g.f]
    def drill(t):
        k = np.clip(t.z / LD, 1e-3, 1)
        a = np.arctan2(t.y, t.x)
        q = (a / (2 * np.pi) * 3 + 2.3 * k ** .8) % 1
        iron(t)
        t.light(.30, smoothstep(q, .55, .85) * (q < .9), '#fff0dc')
        gold(t, smoothstep(q, .80, .84) * (q < .93))
        t.paint(t.ramp(k, [(0, '#fff0b8'), (.5, '#ffa23c'), (1, '#d8521a')]), smoothstep(.13 - q, .0, .06) + (q > .96) * 1.)     # red hot in the grooves
        light(t, .98, '#2a1010', .5, .15)
    lay(g, drill)
    def collar(t):
        z = t.z
        hide(t, (IV_LO, IV, IV_HI), .03)
        a, r = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y)
        u = np.abs((a / (2 * np.pi) * 6) % 1 - .5) * 2 * np.pi / 6 * r
        t.shade(.6, t.soft(.007 - u), '#5a3a3a')
        gold(t, t.soft(1.60 - z) + t.soft(z - 1.98))
        light(t, .9, '#4a1420', .6, .08)
    lay(lathe([(.50, 1.48), (.71, 1.49), (.75, 1.55), (.71, 1.61), (.70, 1.78), (.66, 1.97), (.60, 2.06), (.40, 2.08), (0, 2.08)], 52, 3, 60), collar, 'skin')
    # behind it a turbine of fourteen scimitars on golden quills, tied with two hoops: the skirt of a shuttlecock, forged
    N, LV = 14, 2.0
    ks, kw = [0, .30, .42, .60, .80, .93, 1], [.035, .035, .13, .22, .20, .11, .004]
    F_ = []
    def blade(t):
        z = t.z / LV
        w = np.interp(z, ks, kw)
        u = (t.x - .55 * np.clip(z - .25, 0, 1) ** 2) / np.maximum(w, 1e-3)
        lacquer(t); t.shade(.5, smoothstep(z, .62, .36), LQ_LO)
        iron(t, t.soft((u - .10) * w) * (z > .36)); t.light(.7, t.soft((u - .62) * w) * (z > .40), '#fff6e8')
        iron(t, t.soft((z - .80) * LV)); t.light(.35, t.soft((z - .80) * LV), '#fff0e0')
        gold(t, t.soft(.010 - np.abs(u - .10) * w) * (z > .36) * (z < .80)); gold(t, t.soft(.012 - np.abs(z - .80) * LV)); gold(t, t.soft(.36 - z, .03))
        light(t, .98, '#2a1010', .5, .12)
    zs = np.linspace(0, 1, 19)
    for i in range(N):
        v, f = [], []
        for z in zs:
            w = np.interp(z, ks, kw)
            for u in (-1, -.5, .1, .6, 1):
                v.append((u * w + .55 * max(z - .25, 0) ** 2, (-.040 if abs(u - .1) < .01 else -.020 if abs(u) < 1 else .004) * min(1, w / .1), z * LV))
        for j in range(18):
            for k in range(4):
                a = j * 5 + k; f.append((a, a + 1, a + 6, a + 5))
        g = Geo(np.array(v), f, sharp=50).solidify(.022); g.p0 = g.v.copy()
        q = 2 * math.pi * i / N; o = A(math.sin(q), -math.cos(q), 0); up = unit(o * .50 + A(0, 0, 1))
        F_.append(board(g.rot(0, 0, 26), o * .52 + A(0, 0, 1.94), unit(o - up * (o @ up)), up))
    c.add(join(F_).aim(tuple(O), tuple(D_), face).use('metal').surface('smooth').brush(blade), 'body')
    for s_ in (2.24, 2.50):
        r = .52 + .50 * (s_ - 1.94) + .02
        lay(unlid(lathe([(r, s_ - .036), (r + .045, s_ - .03), (r + .05, s_ + .03), (r + .006, s_ + .036), (r, s_ - .036)], 60, 1, 50), 60), solid(gold, .9))
    lay(lathe([(0, 2.04), (.34, 2.06), (.42, 2.4), (.40, 3.0), (.30, 3.7), (.14, 4.4), (0, 5.0)], 28, 3, 180), lambda t: t.paint(t.ramp(t.z, [(2.05, '#fffdf0'), (3.0, '#ffd27a'), (4.0, '#ff8a28'), (4.9, '#c8400e')])), 'glow:#ffc060')
    c.beam('fx_jet', O + D_ * 2.1, D_, 3.6, .55, .85, '#ff9a3a', .60, 'body')
    return c, dict(yaw=54, pitch=4)


if __name__ == '__main__':
    n = sys.argv[1]
    c, cam = globals()[n]()
    c.ready()
    c.play('idle', 24, {0: {'body': (0, 0, 0)}, 24: {'body': (0, 0, 0)}}, loop=True)
    o = dict(a.split('=')[0][2:].split(':') if False else (a[2:].split('=')[0], a.split('=')[1]) for a in sys.argv if a.startswith('--') and '=' in a)
    c.finish(card=dict(clip='idle', frame=0, zoom=float(o.get('zoom', .95)), shift=(float(o.get('sx', 0)), float(o.get('sy', 0))), **cam))
