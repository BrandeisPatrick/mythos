"""Racer: the three parts of a racing machine, an engine, a ring and a cockpit. Each of them flies alone as a small unit, and all three return in the ace."""
from racer import *
from racer import _away


def glints(s, tag, p, n=8, size=.26, spread=1., up=.5, seed=1):
    """The sparks of a blow in the light of the deck. Not `glow`: that part takes its colour from the picture of the body, where effects have no place, and turns out white."""
    out, rnd = [], np.random.default_rng(seed)
    for i in range(n):
        a = 2 * math.pi * (i + rnd.uniform(-.2, .2)) / n
        d = A(math.cos(a) * spread, math.sin(a) * spread, up * rnd.uniform(.6, 1.5)); d /= np.linalg.norm(d); b = s.fx(f'{tag}{i}', p)
        s.add(tube(np.array([-d * size * .6, d * 0, d * size * .4]) + np.asarray(p, float), [.004, .034, .010], 6, 2).paint(lit('#8fd8f4') if i % 3 else '#ffcf70', alpha=.95).use('fx'), b, fx=True); out.append((b, d))
    return out


Car.sparks = glints


def plain(t, m=1.):
    """Graphite lacquer, quiet: no seam, no rivet."""
    coat(t, NAVY, m, wear=.03)


def place(c, g, M, at, bone, fn, mat='bone'):
    """A part modelled about its own middle, turned by M, moved to `at` in the flat frame; painted in its own frame."""
    g.p0 = g.v.copy(); g.v = c.at(g.v @ M.T + A(*at)); g.use(mat)
    if mat == 'bone':
        g.surface('smooth').tile('leather', plain=True)
    c.add(g.brush(fn), bone)


def pillow(n, k=4.):
    """A soft-edged plate, -1..1 on every side."""
    g = ball(1., n, max(10, n * 2 // 3)); g.v = g.v / (np.abs(g.v) ** k).sum(1, keepdims=True) ** (1 / k)
    return g


def breath(c, K, L, wide, step=2):
    """The gills of every engine open and close: wide(f) from 0 to 1, about 40 degrees."""
    for f in range(0, L + 1, step):
        for b, ax in c.gills:
            K.setdefault(f, {})[b] = dict(rot=tuple(math.degrees(v) for v in Quaternion(ax, math.radians(42) * float(wide(f))).to_euler('XYZ')))
    return K


def over(*steps):
    """A soft curve through (frame, value)."""
    return pchip([a for a, _ in steps], [b for _, b in steps])


def engine(c, at, s=1., bone='hips', spin='wheelFL', num=None, tag='e', flame=1.25, rich=False, blades=9, gills=0, rake=0., nose=0):
    """One short fat tube, one turbine, one flame. It looks along -Y. gills: plates round its waist that lift when it breathes, light under them; rake: how far the upper lip reaches forward."""
    E = euler(-90)                                                            # its axis: z of the part becomes y, z = 0 in front
    P = [(.505, .38), (.505, .10), (.525, .03), (.57, .02), (.62, .14), (.655, .42), (.655, .78), (.60, 1.16), (.49, 1.46), (.43, 1.52), (.385, 1.46), (.36, 1.20), (0, 1.16)]
    g = lathe([(r * s, (z - .75) * s) for r, z in P], 48, 3, 180)

    if rake:
        g.v[:, 2] += rake * s * (g.v[:, 1] / s / .57) * (1 - smoothstep(g.v[:, 2] / s + .75, .1, .75))
    def fn(t):
        r, a, z = np.hypot(t.x, t.y) / s, np.arctan2(t.y, t.x), t.z / s + .75
        out = t.soft(r - .47)
        plain(t); coat(t, GUN, t.soft(z - 1.02, .004) * out, .03)
        t.paint('#02050a', t.band(z, 1.02, .075) * out); t.paint(ICE, t.band(z, 1.02, .040) * out)
        t.paint(ICE, t.soft(.515 - r) * t.soft(.42 - z)); 
        t.paint(t.ramp(r / .39, [(0, '#ffffff'), (.6, ICE), (1, DEEP)]), t.soft(.40 - r) * t.soft(z - 1.0))
        if rich:                                                               # on the ace the same tube wears the finish of the ace
            seam(t, t.band(z, .30, .014) * out); seam(t, t.band(z, 1.24, .014) * out)
            seam(t, t.band(np.abs(((a / (2 * math.pi) * 6) % 1) - .5) * r, 0, .014) * t.soft(z - .30) * t.soft(1.0 - z) * out)
            dots(t, a * .62, z - .22, .13, .012, out, '#9fb4c8'); dots(t, a * .62, z - 1.12, .13, .012, out, '#9fb4c8')
        if gills:                                                              # the lung: light behind the plates
            t.paint(t.ramp((z - .30) / .72, [(0, DEEP), (.25, ICE), (.7, ICE1), (1, ICE)]), t.band(z, .66, .70) * out); t.paint('#02050a', t.band(z, .285, .05) * out)
        if num and not gills:                                                              # read from both sides, and from above
            q = np.sign(t.x); V = View(t, (z - .62) * q, -t.y / s, smoothstep(np.abs(t.n[:, 0]), .25, .5)); k = V.text(num, (0, .02), .40, .28, .19)
            t.paint(ICE1, k)
    place(c, g, E, at, bone, fn)
    for i in range(gills):
        a_, w = math.radians(90 + 360 * i / gills), math.pi / gills * .965; u, tan = A(math.cos(a_), 0, math.sin(a_)), None; b = f'gill{tag}{i}'
        h = A(*at) + A(0, -.44 * s, 0) + u * .635 * s; c.bone(b, c.at(*h), c.at(*(h + A(0, .5 * s, 0))), bone); ax = Vector(c.Rot @ np.cross(A(0, 1, 0), u)); c.gills = getattr(c, 'gills', []) + [(b, ax)]
        q = pillow(26); v = q.v.copy(); x = (v[:, 1] + 1) / 2; k = 1 - .30 * x ** 2.2; r_ = (.668 + .035 * np.sin(x * math.pi) - .085 * x ** 2 + v[:, 2] * .034) * s; th = a_ - v[:, 0] * w * k   # a scale: broad at its hinge, narrow and round behind
        q.v = np.stack([r_ * np.cos(th), (-.455 + .76 * x) * s, r_ * np.sin(th)], 1); q.p0 = v; q.v = c.at(q.v + A(*at)); q.use('bone').surface('smooth').tile('leather', plain=True)

        def scale(t, i=i):
            x, y, z = t.x, (t.y + 1) / 2, t.z
            coat(t, NAVY, 1., .04); edge = np.maximum(np.abs(x), np.abs(t.y)); t.paint(DEEP, t.soft(-.45 - z)); t.paint(ICE, t.soft(-.55 - z) * t.soft(.80 - edge))
            t.paint(ICE, t.band(y, .93, .028) * t.soft(.80 - np.abs(x)) * (z > 0)); dots(t, x * .5, y - .09, .16, .016, (z > .2) * 1., '#9fb4c8')
            coat(t, GUN, t.soft(np.abs(x) - .80, .01) * (z > 0), .03)
            if num and i == 0:
                t.paint(ICE1, View(t, -x * w * .66, -y * .76, (z > .1) * 1.).text(num, (0, -.40), .30, .21, .2))
        c.add(q.brush(scale), b)
        for o_ in (-.52, .52):                                                 # two knuckles: one sees what the plate turns on
            t_ = np.cross(A(0, 1, 0), u); e_ = a_ - o_ * w; ue, te = A(math.cos(e_), 0, math.sin(e_)), A(-math.sin(e_), 0, math.cos(e_)); mid_ = A(*at) + A(0, -.455 * s, 0) + ue * .672 * s
            k_ = tube([tuple(mid_ - te * .085 * s), tuple(mid_ - te * .05 * s), tuple(mid_ + te * .05 * s), tuple(mid_ + te * .085 * s)], .046 * s, 12, 1); k_.v = c.at(k_.v)
            c.add(k_.use('metal').brush(lambda t: coat(t, IRON)), bone)
    d = lathe([(0, .02), (.07, .05), (.125, .14), (.15, .30), (.445, .335), (.468, .20), (.478, .085), (.490, .085), (.480, .37), (0, .37)], 40, 2, 50); d.v = (d.v - A(0, 0, .75)) * s

    def fan(t):
        fan_light(t, .445 * s, blades, core=.34); r = np.hypot(t.x, t.y) / s; z = t.z / s + .75
        t.paint(t.ramp(1 - (z - .02) / .28, [(0, '#0a0c10'), (.6, '#1b1e24'), (1, '#4a525e')]), t.soft(.149 - r)); t.paint(ICE, t.band(r, .155, .022)); t.paint(t.ramp(z, [(.08, lit('#0f5a88')), (.22, lit('#2a96cc')), (.33, ICE)]), t.soft(r - .447) * t.soft(.33 - z)); t.paint(ICE, t.band(r, .43, .03) * t.soft(z - .32))
    place(c, d, E, at, spin, fan, 'glow:' + ICE)
    if nose:                                                                  # a pointed cone in the turbine, with the white curl that warns the crew; 2: three straight vanes hold it
        g_ = lathe([(0, -.20), (.05, -.12), (.105, .0), (.150, .15), (.165, .30), (0, .31)], 36, 3, 60); g_.v = (g_.v - A(0, 0, .75)) * s
        place(c, g_, E, at, spin, lambda t: (lambda r, a, z: (coat(t, GUN, 1., .03), t.paint('#f4f8e8', t.soft(.16 - np.abs(((a / (2 * math.pi) + z * 2.6) % 1) - .5), .03) * t.soft(.26 - z))))(np.hypot(t.x, t.y), np.arctan2(t.y, t.x), t.z / s + .75))
        if nose == 2:
            for i in range(5):
                a_ = math.radians(90 + 72 * i); u = A(math.cos(a_), 0, math.sin(a_)); p_ = [A(*at) + A(0, -.60 * s, 0) + u * r * s for r in (.10, .28, .47)]; k_ = tube([tuple(q) for q in p_], [(.026 * s, .055 * s)] * 3, 14, 2, up=(0, 1, 0)); k_.v = c.at(k_.v); c.add(k_.use('metal').brush(lambda t: coat(t, NAVY)), bone)
    c.jets.append(c.plasma(tag, (at[0], at[1] + .62 * s, at[2]), (0, 1, .02), flame * s, .36 * s, bone=bone))


def halo(c, at, M, R=.82, r=.20, bone='hips', spin='wheelFL', core=.34, blades=11, rich=False, hub=True):
    """One round ring, and light inside. Flat on its back; M turns it."""
    g = ring(R, r, 64, 20, sharp=180); r0 = R - r * .72

    def fn(t):
        q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
        plain(t); t.paint(ICE, t.soft(r0 + .035 - q)); t.paint('#02050a', t.band(t.z, 0, .070) * t.soft(q - R)); t.paint(ICE, t.band(t.z, 0, .036) * t.soft(q - R))
        if rich:
            coat(t, GUN, t.soft(np.abs(((a / (2 * math.pi) * 8) % 1) - .5) - .25, .004) * t.soft(q - r0 - .05) * (1 - t.soft(.05 - np.abs(t.z)) * t.soft(q - R)))
            seam(t, t.band(np.abs(((a / (2 * math.pi) * 8) % 1) - .5) * q, .25 * q, .012) * t.soft(q - r0 - .04)); dots(t, a * R, np.abs(t.z) - r * .55, .12, .010, t.soft(q - R), '#9fb4c8')
    place(c, g, M, at, bone, fn)
    b = r0 * core
    d = lathe([(0, .09), (b * .6, .08), (b, .03), (r0 * 1.02, .016), (r0 * 1.02, -.016), (b, -.03), (b * .6, -.08), (0, -.09)] if hub else [(0, .016), (r0 * 1.02, .016), (r0 * 1.02, -.016), (0, -.016)], 44, 1, 60)
    place(c, d, M, at, spin, lambda t: (fan_light(t, r0, blades, core=core), t.paint(ICE, t.band(np.hypot(t.x, t.y), r0 * .97, r0 * .07))), 'glow:' + ICE)


def glassy(c, w, base, z, y0, y1, bones, bows=(), gloss=True):
    """The drop of glass, lit from inside."""
    g = c.shell(lambda y: [(w(y) * 1.03, base(y) - .06), (w(y), base(y) + (z(y) - base(y)) * .30), (w(y) * .70, base(y) + (z(y) - base(y)) * .78), (0, z(y))], y0, y1, 34, nose=(.05, 2., base(y0)), tail=(.05, 2., base(y1)), res=5, sharp=180)

    def fn(t):
        k = (t.z - base(t.y)) / np.maximum(z(t.y) - base(t.y), .02); u = (t.y - y0) / (y1 - y0) + (t.z - base(t.y)) * .6
        t.paint(t.ramp(k, [(-.1, ICE1), (.0, ICE), (.16, ICE), (.60, lit('#1c86c4')), (1, lit('#0d3658'))]))
        t.light(.5, t.band(u, .62, .050) + t.band(u, .70, .018), '#ffffff')
        for q in bows:
            t.paint('#04070c', t.band(t.y, q, .034))
    c.put(g.use('glow:' + ICE), bones=list(bones), paint=fn)


def solo(y, z):
    """Where the one turbine of a small unit turns."""
    return dict(yf=y, track=(0, .3), info_h=(z, z), lean=((90, 0, 0), (0, 0, 0)))


def unit(slug, name, num, **k):
    k = dict(dict(yf=-.4, yr=.4, track=(.4, .4), R=(.3, .3), info_h=(.8, .8), pitch=4, rise=.30, number=num, lean=((0, 0, 0), (0, 0, 0)), head=-.6, hip=((.2, -.2, .8), (.2, .2, .8)), level=3), **k)
    c = Flyer(slug, name, **k)
    c.cardfx = False
    return c


def puffs(K, bones, *steps):
    """What the jets do, frame by frame: (frame, length). A cough is a long one after none."""
    for b in bones:
        for f, x in steps:
            K.setdefault(int(f), {})[b] = dict(scale=(.55 + .45 * min(x, 1.6), max(x, .05), .55 + .45 * min(x, 1.6)))
    return K


def turn(c, K, bone, L, turns, at=None, step=2, axis=(0, 1, 0)):
    """A bone that turns about the length of the machine: turns(f) in full turns, at(f) where it is meanwhile (x, y, z, size)."""
    ax = Vector(c.Rot @ A(*axis))
    for f in range(0, L + 1, step):
        x, y, z, g = at(f) if at else (0, 0, 0, 1)
        K.setdefault(f, {})[bone] = dict(rot=tuple(math.degrees(v) for v in Quaternion(ax, 2 * math.pi * turns(f)).to_euler('XYZ')), loc=(x, y, z), scale=max(g, HIDDEN))
    return K


class Shifted:
    """The painter's view of a part whose zero lies somewhere else, in the size of the small one."""
    def __init__(s, t, o, k=1.): s.t, s.x, s.y, s.z = t, t.x / k + o[0], t.y / k + o[1], t.z / k + o[2]
    def __getattr__(s, k): return getattr(s.t, k)


def cabin(c, at, s=1., bone='hips', head='head', num=None, long=2.05, stalk=True, inside=0):
    """A round nose that thins out behind, and a visor of glass on it, like a helmet: it opens (bone visor), and under it a lamp stands on a stalk (bone lamp)."""
    at = A(*at); Y = lambda q: -.95 + long * q; W = lambda *p: at + A(*p) * s
    rad = lambda q: .47 * np.sqrt(np.clip(1 - ((q - .40) / .40) ** 2, 0, 1)) if q < .40 else .47 - .24 * ((q - .40) / .60) ** 1.5
    q_ = np.concatenate([.40 * (1 - np.cos(np.linspace(0, math.pi / 2, 14))), np.linspace(.46, 1, 12)]); e = Y(1)
    P = [(float(rad(q)), Y(q)) for q in q_] + [(.20, e + .02), (.17, e - .02), (.15, e - .30), (0, e - .32)]
    g = lathe([(r * s, z * s) for r, z in P], 48, 1, 180); one = lambda t: Shifted(t, (0, 0, 0), s)

    def skin(t_):
        t = one(t_); r = np.hypot(t.x, t.y); plain(t); z = -t.y; k = t.soft(r - .20)          # its own frame: z runs back, -y is up
        t.paint('#02050a', t.band(z, -.02, .070) * k); t.paint(ICE, t.band(z, -.02, .036) * k)
        coat(t, GUN, t.soft(t.z - .74) * k, .03); t.paint('#02050a', t.band(t.z, .74, .070) * k); t.paint(ICE, t.band(t.z, .74, .036) * k)
        if num:
            q = np.sign(t.x); V = View(t, (t.z - .28) * q, z, smoothstep(np.abs(t.n[:, 0]), .25, .5)); n_ = V.text(num, (0, -.02), .27, .19, .2); t.paint('#15161a', V.poly([(-.30, -.20), (.30, -.20), (.30, .16), (-.30, .16)])); t.paint(ICE1, n_)
        s_ = t.soft(.055 - np.abs(np.abs(t.x) - .10)) * (t.z < -.35) * t.soft(-t.y + .12); t.paint(ICE1, s_ * k)          # two stripes over the nose
        t.paint('#02050a', t.soft(.19 - np.hypot(t.x, t.y - .06)) * (t.z < -.5))
        t.paint(t.ramp(r / .2, [(0, '#ffffff'), (.7, ICE), (1, DEEP)]), t.soft(.205 - r) * t.soft(t.z - .5))
    place(c, g, euler(-90), at, bone, skin)
    TILT, SEAT = euler(-7), W(0, -.10, .30); HINGE = SEAT + TILT @ A(0, .52, .02) * s
    c.bone('visor', c.at(*HINGE), c.at(*(HINGE + A(0, -.5, .1) * s)), head)
    AN = np.radians(np.linspace(0, 90, 18)); sh = [(math.sin(a), math.cos(a)) for a in AN] + [(math.sin(a) * .91, math.cos(a) * .90) for a in AN[::-1]]; sh[0], sh[-1] = (0, 1), (0, .90)
    b = lathe(sh, 48, 1, 60); b.v = (b.v * A(.365, .605, .36) - A(0, .52, .02)) * s

    def glass(t_):
        t = Shifted(t_, (0, .52, .02), s); k = t.z / .36; v = t.y / 1.2 + t.z * .7; inner = t.soft(.955 - np.sqrt((t.x / .365) ** 2 + (t.y / .605) ** 2 + (t.z / .36) ** 2), .01)
        t.paint(t.ramp(k, [(-.2, ICE), (.05, ICE), (.18, lit('#38a8e0')), (.60, lit('#1c78b0')), (1, lit('#0b2f4e'))])); t.light(.45, t.band(v, .30, .060) + t.band(v, .40, .022), '#ffffff')
        t.paint(t.ramp(k, [(0, ICE1), (.2, ICE), (.7, lit('#1c86c4')), (1, lit('#0f4f78'))]), inner)
        for q in (-.30, .04):                                                   # two dark bows: from in front it is a cabin and not a ball
            t.paint('#0b0d11', t.band(t.y, q, .050))
        t.paint('#0b0d11', t.band(t.x, 0, .034) * t.soft(-.30 - t.y)); t.paint('#0b0d11', t.soft(.045 - t.z)); t.paint(ICE1, t.band(t.z, .012, .016) * t.soft(.2 - t.y))
    place(c, b, TILT, HINGE, 'visor', glass, 'glow:' + ICE)
    rim = lathe([(.86, -.09), (1.10, -.07), (1.13, .0), (1.08, .055), (.985, .05), (.95, .02), (.80, .10), (.5, .165), (0, .19)], 48, 1, 40); rim.v = rim.v * A(.36, .60, 1) * s      # the frame the visor shuts on, dark inside

    def frame(t_):
        t = one(t_); r = np.hypot(t.x / .36, t.y / .60); coat(t, GUN, 1., .03); t.paint('#06080c', t.soft(.97 - r)); t.paint(ICE, t.band(r, .83, .05)); dots(t, np.arctan2(t.y / .6, t.x / .36) * .5, r - 1.04, .13, .016, (t.n[:, 2] > .2) * 1., '#9fb4c8')
        for q in (-.55, .0, .55):                                               # three small lines of instruments
            t.paint(lit('#1c86c4'), t.band(t.x / .36, q, .05) * t.soft(.62 - r) * t.soft(r - .35))
    place(c, rim, TILT, SEAT, head, frame)
    if stalk:
        c.bone('lamp', c.at(*W(0, .06, .44)), c.at(*W(0, .06, .70)), head)
        k_ = lathe([(.10, 0), (.05, .04), (.045, .14), (0, .15)], 20, 1, 60); k_.v = k_.v * s; place(c, k_, euler(0), W(0, .06, .44), 'lamp', lambda t: coat(t, IRON))
        g_ = ball(1., 32, 22); g_.v = g_.v * A(.235, .17, .235) * s

        def bulb(t_):
            t = one(t_); r = np.hypot(t.x, t.z); coat(t, GUN, 1., .03); f_ = t.soft(.03 - t.y); t.paint(t.ramp(r / .21, [(0, ICE), (.6, ICE), (1, lit('#2a96cc'))]), t.soft(.198 - r) * f_); t.paint('#02050a', t.soft(.100 - r) * f_); t.paint('#ffffff', t.soft(.022 - np.hypot(t.x + .05, t.z - .06)) * f_); t.paint(ICE, t.band(t.y, .075, .02))
        place(c, g_, euler(-6), W(0, .02, .66), 'lamp', bulb, 'glow:' + ICE)
    if inside == 1:                                                           # an empty seat and a small wheel to steer: nobody is at home
        b_ = pillow(20); b_.v = b_.v * A(.15, .05, .12) * s; place(c, b_, euler(-14), W(0, .16, .47), head, lambda t: (coat(t, NAVY, 1., .04), t.paint(ICE, t.band(np.abs(t.x), .10 * s, .022 * s))))
        b_ = pillow(20); b_.v = b_.v * A(.17, .15, .045) * s; place(c, b_, euler(0), W(0, .03, .40), head, lambda t: coat(t, NAVY, 1., .04))
        r_ = ring(.115 * s, .022 * s, 32, 10); place(c, r_, euler(52), W(0, -.24, .50), head, lambda t: coat(t, IRON)); k_ = tube([tuple(W(0, -.24, .50)), tuple(W(0, -.36, .38))], .022 * s, 8, 1); k_.v = c.at(k_.v); c.add(k_.use('metal').brush(lambda t: coat(t, IRON)), head)
    if inside == 2:                                                           # under the cover sits a second little engine: it comes up for air
        c.bone('lamp', c.at(*W(0, 0, .44)), c.at(*W(0, 0, .74)), head); c.bone('fan', c.at(*W(0, 0, .50)), c.at(*W(0, 0, .80)), 'lamp')
        g_ = lathe([(.205, -.06), (.205, .10), (.225, .15), (.26, .14), (.265, .02), (.25, -.08)], 40, 2, 60); g_.v = g_.v * s; place(c, g_, euler(-10), W(0, 0, .56), 'lamp', lambda t: (coat(t, GUN, 1., .03), t.paint(ICE, t.band(t.z / s, .055, .03))))
        d_ = lathe([(0, .10), (.045, .08), (.07, .04), (.21, .03), (.21, .0), (0, .0)], 36, 1, 50); d_.v = d_.v * s; place(c, d_, euler(-10), W(0, 0, .56), 'fan', lambda t: fan_light(t, .21 * s, 7, core=.36), 'glow:' + ICE)
    if inside:                                                                # in front no lamp: two slots for the air
        for q in (-1, 1):
            k_ = tube([tuple(W(q * .07, -.915, -.06)), tuple(W(q * .20, -.86, -.055))], [.030 * s, .024 * s], 12, 2); k_.v = c.at(k_.v); c.add(k_.use('metal').brush(lambda t: coat(t, GUN)), bone)
        return
    n_ = lathe([(0, -.045), (.08, -.04), (.13, -.012), (.135, .03), (0, .03)], 28, 2, 180); n_.v = n_.v * s
    place(c, n_, euler(-90), W(0, -.925, -.06), bone, lambda t: t.paint(t.ramp(np.hypot(t.x, t.y) / (.135 * s), [(0, ICE1), (.4, ICE), (1, lit('#1c78b0'))])), 'glow:' + ICE)


def wheel(c, at, R, H, bone, spin, r0=None, blades=19, core=.34, plates=10):
    """The giant ring: plates, seams, rivets, a band of chequers in front, and a turbine of light in it."""
    r0 = r0 or R * .79; M = euler(90); prof = [(r0, -H * .40), (R * .84, -H * .56), (R * .97, -H * .30), (R * 1.03, 0), (R * .97, H * .34), (R * .84, H * .56), (r0, H * .40), (r0 * .985, 0)]

    def giant(t):
        r, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x); q = np.abs(((a / (2 * math.pi) * plates) % 1) - .5); out = t.soft(r - R * .81)
        coat(t, GUN); coat(t, NAVY, t.soft(q - .16, .004) * out); seam(t, t.band(q * r * 2 * math.pi / plates, .16 * r * 2 * math.pi / plates, .016) * out)
        face = smoothstep(np.abs(t.n[:, 2]), .25, .5); k = (np.floor(a / (2 * math.pi) * 60) + (r > R * .905)) % 2; band = t.soft(.055 * R - np.abs(r - R * .905)) * face * t.soft(-t.z)
        t.paint('#02050a', band); t.paint(ICE, band * k)
        dots(t, a * R, t.z - H * .22, .16, .012, t.soft(r - R * .95), '#9fb4c8'); dots(t, a * R, t.z + H * .22, .16, .012, t.soft(r - R * .95), '#9fb4c8')
        t.paint('#02050a', t.band(t.z, 0, .075) * t.soft(r - R * .95)); t.paint(ICE, t.band(t.z, 0, .036) * t.soft(r - R * .95)); t.paint(ICE, t.soft(r0 * 1.03 - r))
    place(c, ring(0, 1, 84, section=creased(prof + prof[:1], .02), sharp=40), M, at, bone, giant)
    place(c, lathe([(0, .012), (r0 * 1.01, .012), (r0 * 1.01, -.012), (0, -.012)], 60, 1, 60), M, at, spin, lambda t: (fan_light(t, r0, blades, core=core), t.paint(ICE, t.band(np.hypot(t.x, t.y), r0 * .972, r0 * .07)), t.paint(lit('#0f4f78'), .38 * t.soft(np.hypot(t.x, t.y) - r0 * .3))), 'glow:' + ICE)
