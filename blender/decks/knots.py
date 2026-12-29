"""What the dragons of one line do: how they come, how they strike, how two become one. Every one its own way, all from the shape of its knot (docs/STYLE.md, docs/STORIES.md).

  roll    one loop: it bites its tail, stands up on its edge and rolls the rival down
  cuff    two loops: the second ring is thrown over the rival and snaps shut, then the head bites
  noose   three loops: the line runs out round the rival and pulls tight, the simplest knot there is
  rotor   four loops: flat and spinning it drives into the rival, four blades
  star    five loops: the star lies down round the rival, and its five points close
  unravel seven loops: the great knot runs out, winds itself twice round the rival, and crushes

Entrances: the simplest and the greatest tie themselves out of the card, head first, the body follows it through its own knot, and when the tail reaches the neck the ring is closed (the greatest winds itself
round its light on the way up). So do the two rings and the four loops; how='whole': tied already, in one piece, as Catenyx, Tetranyx and Nodurath come. A flat loop twisted up, a ball of rope that bounces open and a star that opens like a flower come in ways of their own. Fusions: head first, always.
"""
from trail import *
import forge


class Knots:
    way = None

    # -- helpers
    def placed(s, body):
        """What a key of `body` does to points and directions."""
        R, t = s.key_body(body or {})
        return lambda P: (np.asarray(P, float) - s.C) @ R.T + s.C + t, R

    def lies(s, loop, out=(0, 0, 0), dip=0., tuck=0., inside=-.9, over=.35, long=None):
        """The neck: raised, or by `tuck` laid down along its own loop, ahead of itself. inside, over: in thicknesses, towards the middle and out of the plane."""
        root = loop.at(0.)
        if tuck <= 0:
            return s.neck_way(root, out, dip)
        up = s.neck_way(root, out, dip)
        q = np.linspace(0, 1, 40)
        a = up.at(q * up.L)[0]
        n = long or up.L
        x = -(1 - q) * n
        P, F = loop.at(x % loop.L)
        away = smoothstep(1 - q, 0, .45)[:, None] * s.r
        b = P + F[:, :, 0] * away * inside + F[:, :, 2] * away * over
        return Neck(mix(a, b, tuck), mix((0, 0, 1), s.E3, tuck))

    def pulse(s, trail, x, size, body=None):
        """The spark that runs along the line."""
        if size <= .02:
            return {'fx_spark0': dict(scale=forge.HIDDEN)}
        go, R = s.placed(body)
        P, F = trail.at(x)
        P0, G = s.spark0[0]
        return {'fx_spark0': dict(rot=euler_(R @ F @ G.T), loc=tuple(go(P) - P0), scale=size)}

    def sparks(s):
        s.spark0 = []
        for i in range(len(s.curves)):
            P, F = s.loops[i].at(0.)
            s.spark0.append((P, F))
            q = np.linspace(-1, 1, 11)                                    # a stretch of the line lights up, fading at both ends
            g = tube([P + F[:, 1] * .42 * z for z in q], [s.r * 1.10 + .004] * 11, 16, 1, cap='none', up=F[:, 2], sharp=180).paint(MINT).use('fx:' + MINT)
            z = (g.v - P) @ F[:, 1] / .42
            g.col[:, 3] = .62 * np.clip(1 - z * z, 0, 1) ** 1.3
            s.bone(f'fx_spark{i}', P, P + (0, 0, .3), 'root')
            s.add(g, f'fx_spark{i}')

    def burst(s, at, R, flat=True, n=2):
        """Rings of light where the blow lands. -> fx entries for the bake, made with .at(HIT)."""
        for i in range(n):
            g = hoop(R, .030 - .008 * i) + veil(R, .72)
            s.light(f'fx_ring{i}', g.rot(90) if flat else g, np.asarray(at, float) + (0, 0, .28 * i if flat else 0) + (0, 0 if flat else -.3 * i, 0))
        return lambda hit: [dict(bone=f'fx_ring{i}', start=hit - 1 + 3 * i, peak=hit + 5 + 4 * i, hold=hit + 9 + 4 * i, end=hit + 17 + 4 * i, scale=1.25 - .2 * i) for i in range(n)]

    # -- how they come --------------------------------------------------------------------------------------------------------------------------
    def from_card(s, loop):
        """The way from the loop back to the middle of the card, and down through it."""
        P, F = loop.at(0.)
        foot = np.array((0, -.15, 0.))
        d = np.linalg.norm(P - foot)
        q = hermite(P, F[:, 1] * 1.9 * d, foot, np.array((0, 0, -1.)) * 1.9 * d)
        return curve(q), foot

    def wound(s, loop):
        """The same way, but round and round: from the loop down a winding about the light in the middle, and through the floor."""
        P, F = loop.at(0.)
        a0 = math.degrees(math.atan2(P[1] - .15, P[0]))
        c = coil((0, .15, P[2] - .45), (1.75, 1.15), 1.35, a0 + 75, 1, -(P[2] + 1.1))
        d = np.linalg.norm(c[0] - P)
        return curve(hermite(P, F[:, 1] * 1.3 * d, c[0], unit(c[1] - c[0]) * 1.3 * d), c), c[-1]

    def arrive(s, LS, corners=0, turns=0., other=False, light=False, loose=.10, how=None, round_it=False, wait=0., even=False, **way_):
        """Out of the card, through the knot, and closed. corners: it draws its figure in so many strokes; turns: quarters by which the figure turns while it is tied.
        round_it: it comes up round the light in the middle, and the light comes first, wait = by which share of the clip. even: at an even pace from beginning to end, and it closes without a jerk. how: another way altogether, see come_linked and the others."""
        if how:
            return getattr(s, 'come_' + how)(LS, **way_)
        E = int(round(LS * .84))                                          # closed; the rest is the last breath
        base = s.loop(0, size=1 + loose)
        from_ = s.wound if round_it else s.from_card
        way, foot = from_(base)
        gone = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])[-1]
        neck0 = s.neck_way(base.at(0.))
        full_ = base.L + gone + neck0.L + 1.0 * s.K                       # the head is still below the floor
        first = neck0.L * .75 + 1.05 * s.K                                # it looks out

        def off(f):
            a = float(smoothstep(f, wait * LS, (.20 + wait) * LS))
            t = (f - (.12 + wait) * LS) / (E - (.12 + wait) * LS)
            b = bow(t, 1.22 if even else 1.75)
            if corners:                                                   # a stroke, a turn, a stroke
                b = b - .62 / (TAU * corners) * math.sin(TAU * corners * b)
            return full_ - first * a - (full_ - first) * b

        def key(f):
            d = off(f)
            tight = float(kf(f, (0, 1), (.70 * LS, 1), (.90 * LS, 0 if even else -.35), (LS - 2, 0)))
            loop = s.loop(0, size=1 + loose * tight)
            if turns:                                                     # the figure turns while it is tied; the way out of the card stays where it is
                left = float(np.sum([1 - smoothstep(f, (.20 + .20 * i) * LS, (.36 + .20 * i) * LS) for i in range(int(turns))])) * 90
                Q = spin(s.E3, left)
                loop = Loop_((loop.P[:-1] - s.C) @ Q.T + s.C, s.E3)
            back = curve(from_(loop)[0], foot + np.array((0, 0, -(s.loops[0].L + 9.))))
            late = 1 - float(smoothstep(f, .74 * LS, .97 * LS))
            neck = s.neck_way(loop.at(0.), (0, .22 * late, -.20 * late * s.rise), dip=float(kf(f, (0, 0), (.78 * LS, -8), (.90 * LS, 7), (LS - 1, 0))))
            jaw = float(kf(f, (0, 0), (.10 * LS, 16), (.24 * LS, 0), (.80 * LS, 0), (.90 * LS, 20 if s.K > .9 else 10), (LS - 1, 0)))
            body = dict(loc=(0, 0, float(kf(f, (0, .10), (.7 * LS, .16), (.88 * LS, -.05), (LS - 1, 0)))), rot=(0, 0, 0))
            more = {}
            if other:                                                     # the second ring is there first, and the dragon flies through it
                up = float(smoothstep(f, 0, .30 * LS))
                more = s.lay(1, 0., s.loop(1, size=(1 + loose * tight) * (.55 + .45 * up), drop=1.9 * (1 - up), lean=-150 * (1 - up)), 1 + .045 * np.sin(TAU * (f / LS - 2 * s.spines['b'][1] / s.loops[1].L)))
            h = float(kf(f, (0, .0), (.10 * LS, .75), (.7 * LS, .8), (.9 * LS, 1.18), (LS - 1, 1))) if light else 1.
            k = s.fly(d, loop, neck, back=back, jaw=jaw, ear=float(kf(f, (0, -16), (.6 * LS, -16), (.9 * LS, 10), (LS, 0))), body=body, heart=h, x=f / LS, others=more)
            if round_it and 'heart' in k:                                 # the light rises out of the card, and waits for him
                k['heart']['loc'] = (0, 0, -(s.C[2] + .5) * (1 - float(smoothstep(f, 0, .15 * LS))))
            p = (f - .84 * LS) / (.14 * LS)                               # closed: a spark runs once round
            tr = Trail(loop, neck)
            k |= s.pulse(tr, bow(p, 1.4) * loop.L * .999, float(np.interp(p, (0, .12, .8, 1), (0, 1, 1, 0))), body)
            return k
        s.bake('summon', key, LS, 1)

    def moved(s, loop, R=None, by=(0, 0, 0), about=None, E=None):
        """A loop turned about a point (its own middle) and carried off."""
        P = loop.P[:-1]
        c = P.mean(0) if about is None else np.asarray(about, float)
        R = np.eye(3) if R is None else R
        return Loop_((P - c) @ R.T + c + np.asarray(by, float), R @ (s.E3 if E is None else E))

    def bowed(s, loop, tuck, E, out=(0, 0, 0), dip=0., inside=-1.0, over=.45):
        """The neck, by `tuck` laid down along its own loop, whichever way that loop is turned just now."""
        if tuck <= 0:
            return s.neck_way(loop.at(0.), out, dip)
        up = s.neck_way(loop.at(0.), out, dip)
        q = np.linspace(0, 1, 40)
        P, F = loop.at((-(1 - q) * up.L) % loop.L)
        away = smoothstep(1 - q, 0, .45)[:, None] * s.r
        return Neck(mix(up.at(q * up.L)[0], P + F[:, :, 0] * away * inside + F[:, :, 2] * away * over, tuck), mix((0, 0, 1), E, tuck))

    def done_(s, k, f, a, b, loop, neck, body=None):
        """The knot stands: the spark runs once round it."""
        p = (f - a) / (b - a)
        return k | s.pulse(Trail(loop, neck), bow(p, 1.4) * loop.L * .999, float(np.interp(p, (0, .12, .8, 1), (0, 1, 1, 0))), body)

    def come_linked(s, LS):
        """Two rings fall out of the sky, one after the other. The first lies and wobbles like a coin; the second is still open, slips over it, and shuts with a click."""
        T1, T2, IN, CLICK = 14, 25, 33, 38
        fall = lambda f, a, T, h, b: h * (1 - ((f - a) / (T - a)) ** 2) if f < T else b * math.sin(math.pi * (f - T) / 7) if f < T + 7 else 0.
        n = s.loops[0].L

        def key(f):
            f_ = max(f, 1)
            jolt = float(np.interp(f, (CLICK - 1, CLICK + 1, CLICK + 6, CLICK + 12, CLICK + 18), (0, -.10, .09, -.03, 0)))
            tb = 26 * (1 if f < T1 else math.exp(-(f - T1) / 7)) * (1 - float(smoothstep(f, 32, 40)))
            Rb = spin(np.array((math.cos(f * .75), math.sin(f * .75), 0)), tb)
            B = s.moved(s.loop(1, wide=1 + jolt * 1.4), Rb, (0, 0, fall(max(f, 0), -2, T1, 4.6, .40)))
            go = float(smoothstep(f, T2 - 1, IN))
            Ra = spin((0, 1, 0), 30 * (1 - go)) @ spin((1, 0, 0), float(kf(f, (0, -70), (T2, -18), (IN, 0))))
            A = s.moved(s.loop(0, wide=1 + jolt * 1.4), Ra, (-.95 * (1 - go), 0, fall(max(f, 7), 7, T2, 5.4, .30) + .34 * math.sin(math.pi * go)))
            g = float(kf(f, (0, .56), (IN - 1, .56), (CLICK, 1)))
            tuck = float(kf(f, (0, 1), (CLICK + 1, 1), (LS - 9, 0)))
            neck = s.bowed(A, tuck, Ra @ s.E3)
            far = .85 / n
            full = lambda u: 1. + 1e-5 if g >= 1 else np.clip((g * (1 + far) - u) / far, 0, 1) ** .7 + 1e-4
            k = s.fly(0., A, neck, close=1., thick=full, jaw=float(kf(f, (0, 0), (CLICK + 2, 0), (CLICK + 10, 22), (LS - 4, 0))), ear=float(kf(f, (0, -14), (CLICK, -14), (CLICK + 10, 14), (LS, 0))), x=f / LS,
                      others=s.lay(1, 0., B, 1.), body=dict(loc=(0, 0, float(kf(f, (0, 0), (CLICK, 0), (CLICK + 7, .16), (LS - 6, 0)))), rot=(0, 0, 0)))
            return s.done_(k, f, CLICK - 1, LS - 5, A, neck)
        s.bake('summon', key, LS, 1)

    def come_whole(s, LS, rounds=0., small=.6, deep=2.4, shut=1., lean=0., low=0.):
        """The knot is tied already: it rises out of the card in one piece, head first, the line running through its loops, and grows to its size on the way. It keeps its shape.
        rounds: how often it goes round, slowly, while it rises; small: its size at the beginning; deep: how far below it begins; shut: how narrow the loops are drawn before they open; lean: degrees by which it lies back at first;
        low: metres by which the head is carried lower at first; it looks at the enemy from the beginning, whichever way the knot is turned, and lifts itself last, slowly and heavily."""
        n = s.loops[0].L

        def key(f):
            up, g = float(1 - (1 - min(1, f / (.70 * LS))) ** 1.7), float(smoothstep(f, .04 * LS, (.90 if low else .66) * LS))
            z = -deep * (1 - up) + .16 * math.sin(math.pi * float(smoothstep(f, .58 * LS, .98 * LS)))
            go = 1 - float(bow(f / (.94 * LS), 1.35))                         # the way that is left
            wide = shut + (1 - shut) * float(smoothstep(f, .34 * LS, .84 * LS))
            size = small + (1 - small) * g
            duck = 1 - float(smoothstep(f, .40 * LS, .95 * LS))
            k = s.now(-.35 * n * go * (0 if low else 1), f / LS, out=(0, .10 * (1 - g) - .10 * low * duck, -.12 * (1 - g) - low * duck), dip=float(kf(f, (0, -6), (.5 * LS, -6), (.80 * LS, 5), (LS - 1, 0))), jaw=float(kf(f, (0, 0), (.62 * LS, 0), (.80 * LS, 15), (LS - 2, 0))),
                         ear=float(kf(f, (0, -14), (.55 * LS, -14), (.82 * LS, 9), (LS, 0))), wide=wide, body=dict(loc=(0, 0, z), rot=(-lean * (1 - g), 0, -360 * rounds * go), scale=size)) | {'fx_spark0': dict(scale=forge.HIDDEN)}
            return twist(k, 'head', (0, 0, 360 * rounds * go * .8)) if low else k
        s.bake('summon', key, LS, 1)

    def come_twisted(s, LS):
        """A thin loop lies flat on the card. Then it is twisted like a wet cloth: it winds itself up off the ground, thicker and higher with every turn, and the three loops spring out of it."""
        A0, A1, A2 = .17 * LS, .62 * LS, .80 * LS

        def key(f):
            g = float(smoothstep(f, A0, A1)) ** 1.15
            spring = float(kf(f, (0, 0), (A1 - 5, 0), (A1 + 3, 1), (A2 + 3, -.35), (LS - 3, 0)))
            t = min(1., max(0., (f - .10 * LS) / (A1 + 2 - .10 * LS)))
            R = spin(s.E3, -1080 * (1 - bow(t, 1.8)))
            lean = 14 * (1 - g)
            E = turn(x=-lean) @ s.E3
            raw = s.loop(0, size=.52 + .48 * g + .10 * spring, wide=.22 + .78 * g ** 1.6 + .10 * spring, high=.16 + .84 * g, lean=lean)
            th = .34 + .66 * g
            low = raw.P[:, 2].min() - s.r * th
            lie = float(kf(f, (0, -.45), (.12 * LS, .02), (A0, .02)))
            loop = s.moved(raw, R, (0, 0, (lie - low) * (1 - g) + 1.05 * math.sin(math.pi * float(smoothstep(f, A0, A2)))), about=s.C, E=E)
            tuck = float(kf(f, (0, 1), (A1 - 2, 1), (A2 + 5, 0)))
            neck = s.bowed(loop, tuck, R @ E, inside=-1.0 * th, over=.45 * th)
            k = s.fly(0., loop, neck, close=1., thick=lambda u: th * (1 + .045 * np.sin(TAU * (f / LS - 2 * u))), jaw=float(kf(f, (0, 0), (A1, 0), (A2, 22), (LS - 3, 0))), ear=float(kf(f, (0, -16), (A1, -16), (A2, 12), (LS, 0))), x=f / LS)
            hd = float(kf(f, (0, .42), (A0, .42), (A1, 1)))
            return s.small(s.done_(k, f, A2, LS - 1, loop, neck), hd)
        s.bake('summon', key, LS, 1)

    def small(s, k, hd):
        """Neck and head of a dragon that is still thinner than he will be."""
        for q in range(len(s.spines['n'][1])):
            k[f'n{q}']['scale'] = (hd, 1., hd)
        k['head']['scale'] = hd
        return k

    def come_ball(s, LS):
        """A ball of rope jumps out of the card, comes down and bounces twice; with every bounce it is looser, and at the third it springs open to its whole size."""
        B = (0, .30 * LS, .47 * LS, .59 * LS)
        H_ = (2.3, 1.15, .45)

        def key(f):
            i = 0 if f < B[1] else 1 if f < B[2] else 2 if f < B[3] else 3
            hop = 0.
            if i < 3:
                q = (f - B[i]) / (B[i + 1] - B[i])
                hop = 4 * H_[i] * q * (1 - q) if i else -1.9 * (1 - q) ** 3 + 4 * H_[0] * q * (1 - q)
            size = float(kf(f, (0, .36), (B[1], .36), (B[1] + 6, .50), (B[2], .47), (B[2] + 6, .72), (B[3], .66), (B[3] + .15 * LS, 1.10), (B[3] + .27 * LS, .97), (LS - 2, 1)))
            th = float(kf(f, (0, .55), (B[1], .55), (B[2], .72), (B[3] + .12 * LS, 1)))
            flat = float(np.exp(-min(abs(f - b) for b in B[1:]) / 1.6)) * (1 if f < B[3] + 5 else 0)
            ang = float(np.interp(f, (0, B[1], B[2], B[3], B[3] + .10 * LS), (-900, -500, -250, -70, 0)))
            R = spin((1, 0, 0), ang) @ spin((0, 0, 1), ang * .4)
            raw = s.loop(0, size=size, high=float(kf(f, (0, 1.5), (B[2], 1.4), (B[3] + .15 * LS, 1))))
            loop = s.moved(raw, R, about=s.C)
            free = float(smoothstep(f, B[3], B[3] + .22 * LS))
            low = loop.P[:, 2].min() - s.r * th
            loop = s.moved(loop, None, (0, 0, (hop + .03 - low) * (1 - free) + .55 * math.sin(math.pi * free)), E=R @ s.E3)
            if flat > .02:                                                # it is soft: it gives way where it meets the ground
                P = loop.P[:-1]; z0 = P[:, 2].min()
                P = np.column_stack([P[:, :2] * (1 + .13 * flat) - np.array((0, .15)) * .13 * flat, z0 + (P[:, 2] - z0) * (1 - .24 * flat)])
                loop = Loop_(P, R @ s.E3)
            tuck = float(kf(f, (0, 1), (B[3] + 2, 1), (B[3] + .24 * LS, 0)))
            neck = s.bowed(loop, tuck, R @ s.E3, inside=-.9 * th, over=.35 * th)
            k = s.fly(0., loop, neck, close=1., thick=lambda u: th * (1 + .045 * np.sin(TAU * (f / LS - 2 * u))), jaw=float(kf(f, (0, 0), (B[3] + 4, 0), (B[3] + .22 * LS, 22), (LS - 3, 0))), ear=float(kf(f, (0, -20), (B[3], -20), (B[3] + .2 * LS, 14), (LS, 0))), x=f / LS)
            return s.small(s.done_(k, f, B[3] + .18 * LS, LS - 1, loop, neck), float(kf(f, (0, .40), (B[2], .46), (B[3] + .16 * LS, 1))))
        s.bake('summon', key, LS, 1)

    def come_flower(s, LS):
        """A bud pushes up out of the card, five points shut over one another; then they fall open, one after the other round the star, and out of the last one rises the head."""
        n = s.curves[0].loops
        order = sorted(range(n), key=lambda j: ((2 * j / n) % 1 - 1e-6) % 1)          # as they lie side by side, the one with the neck last
        A0, ST = .27 * LS, .075 * LS
        u = np.arange(1200) / 1200
        W = [np.cos(np.pi * np.minimum(np.abs((u - j / n + .5) % 1 - .5) * n, 1) / 2) ** 2 for j in range(n)]

        def key(f):
            shut, fold = np.zeros(1200), np.zeros(1200)
            for i, j in enumerate(order):
                a = A0 + i * ST
                shut += W[j] * float(kf(f, (0, 1), (a, 1), (a + .13 * LS, -.16), (a + .20 * LS, .04), (a + .26 * LS, 0)))
                fold += W[j] * float(kf(f, (0, 1), (a, 1), (a + .12 * LS, 0)))
            up = float(kf(f, (0, -3.1), (.05 * LS, -2.7), (.24 * LS, .10), (A0 + 2, 0)))
            all_ = float(kf(f, (0, 0), (A0, 0), (A0 + n * ST + .1 * LS, 1)))
            sw = float(kf(f, (0, 0), (A0 + n * ST, .10), (A0 + n * ST + .10 * LS, .10), (LS - 3, 0)))
            c = s.curves[0]
            P = s.world(c, u, size=(.52 + .48 * all_) * (1 + sw * .6), wide=1 - .84 * fold, high=1., claw=1.7 * shut * (.9 + .1 * all_))
            R = spin(s.E3, -200 * (1 - float(smoothstep(f, 0, .62 * LS))))
            loop = s.moved(Loop_(P, s.E3), R, (0, 0, up), about=s.C)
            last = A0 + (n - 1) * ST
            tuck = float(kf(f, (0, 1), (last, 1), (last + .20 * LS, 0)))
            neck = s.bowed(loop, tuck, R @ s.E3)
            k = s.fly(0., loop, neck, close=1., thick=lambda q: (.80 + .20 * all_) * (1 + .045 * np.sin(TAU * (f / LS - 2 * q))), jaw=float(kf(f, (0, 0), (last + 4, 0), (last + .22 * LS, 24), (LS - 3, 0))), ear=float(kf(f, (0, -20), (last, -20), (last + .2 * LS, 14), (LS, 0))), x=f / LS)
            return s.done_(k, f, last + .12 * LS, LS - 1, loop, neck)
        s.bake('summon', key, LS, 1)

    # -- two become one, one comes apart ---------------------------------------------------------------------------------------------------------
    def round_(s, loop, R, rounds, high):
        """A wide winding about the knot that ends in the loop, behind the tail."""
        P, F = loop.at(0.)
        T = F[:, 1]
        a0 = math.degrees(math.atan2(P[1] - .15, P[0]))
        c = coil((0, .15, high), R, rounds, a0 + 75, 1, .25)
        d = np.linalg.norm(c[0] - P)
        t = unit(c[1] - c[0])
        return curve(hermite(P, T * 1.3 * d, c[0], t * 1.3 * d), c)

    def tied(s, LT, other=False):
        far = max(np.linalg.norm(s.loops[0].P[:, :2] - (0, .15), axis=1)) + .35

        def key(f):
            t = f / LT
            loop = s.loop(0, size=1 + float(kf(f, (0, .16), (.55 * LT, .16), (.84 * LT, -.05), (LT - 1, 0))))
            neck = s.neck_way(loop.at(0.), (0, .15 * (1 - t), -.15 * (1 - t)))
            d = (loop.L * .72 + 1.2) * (1 - bow((t + .10) / .90, 1.6)) / (1 - bow(.10 / .90, 1.6))
            back = s.round_(loop, far, 1 + s.loops[0].L / (TAU * far), 1.1)
            p = (t - .80) / .20
            body = dict(loc=(0, 0, float(kf(f, (0, .15), (.84 * LT, -.04), (LT - 1, 0)))), rot=(0, 0, 0))
            more = s.lay(1, 0., s.loop(1, size=1 + float(kf(f, (0, .8), (.7 * LT, 0))), lean=float(kf(f, (0, 60), (.7 * LT, 0)))), 1.) if other else {}
            k = s.fly(d, loop, neck, back=back, cut=float(kf(f, (0, loop.L * .55), (.6 * LT, loop.L + 2))), ear=-10 * (1 - t), jaw=float(kf(f, (0, 0), (.8 * LT, 0), (.9 * LT, 14), (LT - 1, 0))), body=body, x=t, others=more,
                      heart=float(kf(f, (0, .05), (.5 * LT, .4), (.86 * LT, 1.12), (LT - 1, 1))))
            return k | s.pulse(Trail(loop, neck), bow(p, 1.4) * loop.L * .999, float(np.interp(p, (0, .15, .8, 1), (0, 1, 1, 0))), body)
        s.bake('tie', key, LT, 1)

        def apart(f):                                                     # head first as well: the ring opens and he flies out of his own knot
            t = f / LT
            loop, g = s.loop(0, size=1 + .16 * float(smoothstep(t, 0, .5))), float(smoothstep(t, 0, .5))
            neck = s.neck_way(loop.at(0.), (0, -.1 * g, -.1 * g))
            H = neck.at(0.)[0]
            c = coil((0, .15, 1.2), far, 2 + s.loops[0].L / (TAU * far), -30, 1, .3)
            d = np.linalg.norm(c[0] - H)
            ahead = curve(hermite(H, -neck.at(0.)[1][:, 1] * 1.2 * d, c[0], unit(c[1] - c[0]) * 1.2 * d), c)
            more = s.lay(1, 0., s.loop(1, size=1 + .8 * g, lean=60 * g), 1.) if other else {}
            return s.fly(-(loop.L * .75) * bow(t, 1.7), loop, neck, ahead=ahead, ear=12 * g, x=t, others=more, heart=1 - .95 * g, body=dict(loc=(0, 0, .15 * g), rot=(0, 0, 0))) | {'fx_spark0': dict(scale=forge.HIDDEN)}
        s.bake('untie', apart, LT, 1)

    # -- how they strike -------------------------------------------------------------------------------------------------------------------------
    def roll(s, L=70, HIT=33):
        r = s.info['reach']
        R = max(np.linalg.norm(s.loops[0].P - s.C, axis=1)) + s.r
        axis = np.cross(s.E3, (1, 0, 0))
        fx = s.burst((0, -r - .1, 1.0), .75, flat=False)
        marks = [(q, *s.loops[0].at(q * s.loops[0].L)) for q in (.22, .47, .72)]        # three bands of light on the ring, so that one sees it turn
        for i, (_, P, F) in enumerate(marks):
            s.bone(f'fx_mark{i}', P, P + (0, 0, .3), 'root')
            for z, w in ((-.10, .045), (.10, .045)):
                g = tube([P + F[:, 1] * (z + w * u) for u in np.linspace(-1, 1, 2)], [s.r * 1.10 + .004] * 2, 12, 1, cap='none', up=F[:, 2], sharp=180).paint('#d6fff0').use('fx:' + MINT)
                g.col[:, 3] = .85
                s.add(g, f'fx_mark{i}')

        def key(f):
            tip = float(kf(f, (0, 0), (4, -.05), (13, 1), (44, 1), (59, 0)))
            tuck = float(kf(f, (0, 0), (11, 1), (45, 1), (60, 0)))
            turn_ = float(kf(f, (0, 0), (13, -50), ease=smoothstep) if f <= 13 else -50 + 530 * ((f - 13) / (HIT - 13)) ** 1.6 if f <= HIT else 480 - 120 * smoothstep(f, HIT, 56))     # it rolls as far as it goes, one round and a half, and off the blow it rolls back
            y = float(kf(f, (0, 0), (13, .55)) if f <= 13 else .55 - (.55 + r - R + .15) * ((f - 13) / (HIT - 13)) ** 1.6 if f <= HIT else kf(f, (HIT, -(r - R + .15)), (56, .10), (L - 4, 0)))
            hop = .22 * math.sin(math.pi * min(1, f / 13)) + (1.15 * math.sin(math.pi * (f - HIT) / 23) if HIT < f < HIT + 23 else 0)       # it springs back off the blow
            Q = spin((1, 0, 0), turn_) @ spin(axis, 90 * tip)
            hit = float(np.interp(f, (HIT - 1, HIT, HIT + 5), (0, 1, 0)))
            loop = s.loop(0, size=1 - .10 * hit)
            body = dict(loc=(0, y, (R - s.C[2] + .02) * max(0, tip) + hop), rot=euler_(Q))
            neck = s.lies(loop, tuck=tuck, inside=-1.5, over=.2, long=s.neck.L * .95)
            k = s.fly(0., loop, neck, body=body, ear=26 * tuck, jaw=float(kf(f, (0, 0), (6, 24), (11, 6), (48, 0))), x=f / L)
            tr, go = Trail(loop, neck), s.placed(body)
            for i, (q, P0, G) in enumerate(marks):
                P, F = tr.at(q * loop.L); z = float(np.interp(f, (9, 14, 46, 54), (0, 1, 1, 0)))
                k[f'fx_mark{i}'] = dict(rot=euler_(go[1] @ F @ G.T), loc=tuple(go[0](P) - P0), scale=max(z, forge.HIDDEN))
            return k | s.pulse(tr, .97 * loop.L, float(np.interp(f, (10, 16, HIT, HIT + 3, 44, 52), (0, 1, 1.25, 1, .9, 0))), body)      # and one spark that goes round with it
        s.bake('attack', key, L, 1, hit=HIT, fx=fx(HIT))

    def cuff(s, L=74, HIT=35):
        r = s.info['reach']
        fx = s.burst((0, -r, .5), 1.15)
        d, R0 = .47, .74
        c0 = s.C + s.E1 * d
        e1, e2 = s.E1 * R0, (s.E2 - .42 * s.E3) * R0

        def ring(f):                                                      # up, over the rival, down round him, shut
            t = float(kf(f, (0, 0), (12, -.10), ease=smoothstep) if f <= 12 else -.10 + 1.10 * bow((f - 12) / (HIT - 6 - 12), 1.5) if f <= HIT - 6 else kf(f, (HIT - 6, 1), (HIT + 12, 1), (L - 9, 0)))
            wide = float(kf(f, (0, 1), (12, .95), (HIT - 10, 1.95), (HIT - 5, 1.95), (HIT, 1.30), (HIT + 9, 1.36), (HIT + 17, 1.75), (L - 9, 1)))
            lift = 2.0 * math.sin(math.pi * min(1, max(0, t))) if f <= HIT - 6 else 1.7 * math.sin(math.pi * min(1, max(0, 1 - t)))
            goal = np.array((0, -r, .62 + .05 * math.sin(f * 1.1) * (HIT < f < HIT + 10)))
            c = mix(c0, goal, t) + (0, 0, lift)
            u = lambda a: a * TAU + PI / 2
            a, b = mix(e1, (R0, 0, 0), max(0, t)) * wide, mix(e2, (0, R0, 0), max(0, t)) * wide
            q = u(np.arange(500) / 500)[:, None]
            return Loop_(c + np.cos(q) * a + np.sin(q) * b, unit(np.cross(a, b))), c, wide * R0, t

        def key(f):
            b, c, Rb, t = ring(f)
            go = max(0, t)
            # the first ring stays in the second: its front edge hangs in the other's rear edge
            y = min(0., c[1] + Rb + R0 * .55 - s.C[1]) * go + float(kf(f, (0, 0), (12, .30), (20, 0)))
            stand = float(kf(f, (0, 0), (12, 8), (HIT - 6, -34), (HIT + 12, -30), (L - 9, 0)))
            loop = s.loop(0, lean=stand)
            bite = float(kf(f, (0, 0), (HIT - 9, -.35), (HIT, 1), (HIT + 5, .92), (HIT + 9, 1), (HIT + 16, .4), (L - 12, 0)))
            neck = s.neck_way(loop.at(0.), (0, -1.05 * max(bite, 0) - .7 * min(bite, 0), -.38 * max(bite, 0) - .25 * min(bite, 0)), dip=30 * max(bite, 0) + 12 * min(bite, 0))
            body = dict(loc=(0, y, .45 * go + float(kf(f, (0, 0), (12, .1), (16, 0)))), rot=(0, 0, 0))
            back = lambda P: P - np.array(body['loc'])                    # the thrown ring goes its own way, not the body's
            own = Loop_(back(b.P[:-1]), b.N[0])
            k = s.fly(0., loop, neck, body=body, jaw=float(kf(f, (0, 0), (HIT - 9, 30), (HIT, 2), (HIT + 6, 6), (HIT + 14, 0))), ear=float(kf(f, (0, 0), (12, 14), (HIT, 24), (L - 9, 0))), x=f / L,
                      others=s.lay(1, 0., own, 1 + .12 * float(np.interp(f, (HIT - 2, HIT, HIT + 8), (0, 1, 0)))))
            return k | {'fx_spark0': dict(scale=forge.HIDDEN)} | s.second(own, body, ((f - 12) * .32) % own.L, float(np.interp(f, (10, 15, HIT + 2, HIT + 8), (0, 1, 1.15, 0))))
        s.bake('attack', key, L, 1, hit=HIT, fx=fx(HIT))

    def second(s, loop, body, x, size):
        if size <= .02:
            return {'fx_spark1': dict(scale=forge.HIDDEN)}
        go, R = s.placed(body)
        P, F = loop.at(x)
        P0, G = s.spark0[1]
        return {'fx_spark1': dict(rot=euler_(R @ F @ G.T), loc=tuple(go(P) - P0), scale=size)}

    def noose(s, L=88, HIT=42, rounds=1.2, R=(1.75, 1.12), high=(1.5, .95), rise=.55, arc=.22, crown=0., tidy=0.):
        """The line runs out of its knot round the rival and pulls tight; then it slips off over his head and runs home."""
        r = s.info['reach']
        fx = s.burst((0, -r, .25), R[1] + .35)
        out, home = 11, L - 12                                            # crown: the head does not end in the ring, it rises so many metres over the rival and bites down on him; tidy: how far the rest of the knot is smoothed while the line is out

        def key(f):
            wide = float(kf(f, (0, R[0]), (HIT - 7, R[0]), (HIT, R[1]), (HIT + 9, R[1] * 1.04), (HIT + 18, R[0] * 1.15), (L, R[0] * 1.15)))
            z = float(kf(f, (0, high[0]), (HIT - 8, high[1] + .25), (HIT, high[1]), (HIT + 9, high[1]), (HIT + 22, high[0] + 1.7), (L, high[0] + 1.7)))
            coil_up = float(kf(f, (0, 0), (9, 1), (15, 0)))                # drawn back, like a snake
            tight = float(kf(f, (0, 0), (9, -.05), (HIT - 6, .06), (HIT, -.10), (HIT + 12, -.04), (L - 8, 0)))
            away = float(kf(f, (0, 0), (out + 2, 0), (out + 14, 1), (HIT + 12, 1), (home - 2, 0)))
            loop = s.loop(0, size=(1 + tight) * (1 - .10 * tidy * away), wide=1 - tidy * away, high=1 - .7 * tidy * away)
            body = dict(loc=(0, float(kf(f, (0, 0), (9, .35), (18, -.15), (HIT, .10), (HIT + 9, .14), (L - 8, 0))), 0), rot=(float(kf(f, (0, 0), (9, -8), (18, 5), (HIT, -4), (L - 8, 0))), 0, 0))
            neck = s.neck_way(loop.at(0.), (0, .40 * coil_up, .10 * coil_up), dip=-8 * coil_up)
            H, T = neck.at(0.)[0], -neck.at(0.)[1][:, 1]
            hub = np.array((0, -r, z)) - body['loc']
            c = coil(hub, wide, rounds + 1.5, 62, 1, rise * (rounds + 1.5))
            d = np.linalg.norm(c[0] - H)
            bridge = hermite(H, T * 1.45 * d + (0, 0, arc * d), c[0], unit(c[1] - c[0]) * 1.45 * d)
            run = lambda p: np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1))
            there, down = run(bridge) + TAU * wide * rounds, 0.
            if crown:                                                     # out of the winding, up behind him, and over his head down again
                c = c[:int(rounds * 48)]
                T1 = unit(c[-1] - c[-2]); over = hub + (0, 0, crown); in_ = unit(hub - c[-1] * (1, 1, 0) - hub * (0, 0, 1))
                top = hermite(c[-1], T1 * 2.4, over - in_ * wide * .75 + (0, 0, .35), in_ * 1.1 + (0, 0, .5))
                fall = hermite(top[-1], unit(top[-1] - top[-2]) * 1.0, over + in_ * wide * .10 - (0, 0, .75), np.array((0, 0, -1.6)))
                c = curve(c, top, fall); there = run(bridge) + run(c); down = run(fall)
            ahead = curve(bridge, c)
            if crown:                                                     # it stands over him for a moment, and the blow is the bite
                go = there - down
                x = go * bow((f - out) / (HIT - 6 - out), 1.35) if f < HIT - 6 else go + down * float(np.clip((f - HIT + 5) / 5, 0, 1)) ** 1.7 if f < HIT + 9 else there * (1 - bow((f - HIT - 9) / (home - HIT - 9), 1.5))
                t = x / there
            else:
                t = bow((f - out) / (HIT - 5 - out), 1.35) if f < HIT + 9 else 1 - bow((f - HIT - 9) / (home - HIT - 9), 1.5)
            soft = float(np.clip(there * t / 1.6, 0, 1))
            k = s.fly(-there * t, loop, neck, ahead=ahead, soft=soft, body=body, ear=float(kf(f, (0, 0), (9, 18), (HIT, 22), (home, 0))), jaw=float(kf(f, (0, 0), (9, 14), (HIT - 5, 22), (HIT, 3), (home, 0))), x=f / L,
                      heart=float(kf(f, (0, 1), (10, 1.3), (HIT - 6, .75), (HIT, 1.35), (HIT + 14, .9), (L - 6, 1))), thick=lambda u: 1 + .05 * np.sin(TAU * (f / L - 2 * u)))
            tr = Trail(loop, neck, ahead, soft=soft)
            p = (f - (HIT - 21)) / 23                                     # the spark catches up with the head at the blow
            return k | s.pulse(tr, mix(loop.L * .55, -neck.L - there * t + .5, bow(p, 1.3)), float(np.interp(p, (0, .1, .9, 1.15), (0, 1.1, 1.3, 0))), body)
        s.bake('attack', key, L, 1, hit=HIT, fx=fx(HIT))

    def rotor(s, L=78, HIT=36, rounds=3):
        r = s.info['reach']
        R = max(np.linalg.norm(s.loops[0].P - s.C, axis=1))
        fx = s.burst((0, -r + .3, 1.05), 1.15, flat=False)
        flat = np.degrees(math.acos(min(1, s.E3[2])))                     # so far it lies from level

        def key(f):
            up = float(kf(f, (0, 0), (13, 1), (HIT + 20, 1), (L - 9, 0)))
            tuck = float(kf(f, (0, 0), (12, 1), (L - 26, 1), (L - 8, 0)))
            a = float(kf(f, (0, 0), (10, -40)) if f <= 10 else -40 + (360 * rounds * .62 + 40) * ((f - 10) / (HIT - 10)) ** 1.55 if f <= HIT else 360 * rounds * (.62 + .38 * (1 - (1 - (f - HIT) / (L - 10 - HIT)) ** 2.4)) if f < L - 10 else 360 * rounds)
            y = float(kf(f, (0, 0), (12, .5)) if f <= 12 else .5 - (.5 + r - R * .62) * ((f - 12) / (HIT - 12)) ** 1.7 if f <= HIT else kf(f, (HIT, -(r - R * .62)), (HIT + 7, -(r - R * .5)), (L - 14, .05), (L - 5, 0)))
            tip = float(kf(f, (0, 0), (12, -26), (HIT - 9, -24), (HIT, 24), (HIT + 7, 18), (HIT + 22, -10), (L - 9, 0)))     # the front edge up, so that all four blades are seen; then it chops down
            Q = spin((1, 0, 0), tip * up + flat * up * -1.) @ spin(s.E3, -a)
            loop = s.loop(0, size=1 + .10 * up * (HIT - 12 < f), wide=1 + .10 * float(np.interp(f, (12, HIT, HIT + 20), (0, 1, 0))), high=1 - .35 * up)
            body = dict(loc=(0, y, .25 * up + float(kf(f, (0, 0), (HIT, 0), (HIT + 10, .55), (HIT + 28, 0)))), rot=euler_(Q))
            neck = s.lies(loop, tuck=tuck, inside=.2, over=1.9, long=s.neck.L)
            k = s.fly(0., loop, neck, body=body, ear=24 * tuck, jaw=float(kf(f, (0, 0), (8, 22), (14, 12), (HIT, 24), (HIT + 6, 4), (L - 10, 0))), x=f / L)
            return k | s.pulse(Trail(loop, neck), (loop.L * .999 - (f - 10) * .9) % loop.L, float(np.interp(f, (10, 16, HIT, HIT + 6), (0, .9, 1.2, 0))), body)
        s.bake('attack', key, L, 1, hit=HIT, fx=fx(HIT))

    def star(s, L=92, HIT=46):
        r = s.info['reach']
        flat = np.degrees(math.acos(min(1, s.E3[2])))
        fx = s.burst((0, -r, .12), 1.9)

        def key(f):
            over = float(kf(f, (0, 0), (11, -.07)) if f <= 11 else -.07 + 1.07 * bow((f - 11) / 20, 1.5) if f <= 31 else kf(f, (31, 1), (HIT + 13, 1), (L - 10, 0)))
            level = max(0, over)
            arc = (1.55 if f <= 31 else 1.9) * math.sin(math.pi * min(1, level))
            shut = float(kf(f, (0, 0), (HIT - 11, 0), (HIT, 1), (HIT + 9, .92), (HIT + 17, 0)))
            size = float(kf(f, (0, 1), (11, .86), (27, 1.30), (HIT - 11, 1.34), (HIT, 1.04), (HIT + 9, 1.06), (HIT + 17, 1.30), (L - 12, 1)))
            loop = s.loop(0, size=size, wide=1 - .30 * shut, high=1 - .3 * level, claw=2.15 * shut)
            low = min(loop.P[:, 2]) - s.r                                 # it lies on the ground, whatever its size
            body = dict(loc=(0, (-r - s.C[1]) * over, arc + float(kf(f, (0, 0), (11, .25), (24, 0))) - level * .22), rot=euler_(spin((1, 0, 0), -flat * level) @ spin(s.E3, -72 * float(smoothstep(f, 12, 32)) - 288 * float(smoothstep(f, HIT + 12, L - 12)))))
            bite = float(kf(f, (0, 0), (HIT - 11, -.5), (HIT, 1), (HIT + 8, .9), (HIT + 16, 0)))
            b_ = max(0, bite) * level; P0, F0_ = loop.at(0.)
            H0 = P0 + np.array((-F0_[:, 1][0] * .34, -s.ahead, s.rise)) + (0, .25 * min(0, bite) * level, .35 * level)
            jaws = s.C + s.E3 * 2.05 + s.E2 * .55                         # over the middle of the star: there it comes down on him
            neck = s.neck_way(loop.at(0.), (0, .25 * min(0, bite) * level, .35 * level) + (jaws - H0) * b_, dip=float(kf(f, (0, 0), (30, 6), (HIT - 6, 12), (HIT, 62), (HIT + 8, 58), (L - 14, 0))))
            k = s.fly(0., loop, neck, body=body, ear=float(kf(f, (0, 0), (11, 16), (HIT, 24), (L - 10, 0))), jaw=float(kf(f, (0, 0), (HIT - 9, 30), (HIT, 4), (L - 20, 0))), x=f / L)
            p, q = (f - 24) / (HIT - 24), (f - HIT - 7) / (L - 18 - HIT)  # follow the line, and it draws you a star; and once more while it opens
            p, w = (p, float(np.interp(p, (0, .08, .95, 1.15), (0, 1.1, 1.3, 0)))) if q <= 0 else (q, float(np.interp(q, (0, .1, .88, 1), (0, 1.1, 1.0, 0))))
            return k | s.pulse(Trail(loop, neck), min(.999, max(0, p)) * loop.L, w, body)
        s.bake('attack', key, L, 1, hit=HIT, fx=fx(HIT))

    def unravel(s, L=112, HIT=56):
        s.noose(L, HIT, rounds=1.75, R=(2.35, 1.55), high=(1.7, .55), rise=.62, arc=.55, crown=3.3, tidy=.62)


def euler_(R):
    return tuple(math.degrees(a) for a in Matrix(np.asarray(R).tolist()).to_euler('XYZ'))


Loop_ = None                                                              # set by line.py: a closed curve by points and the way its plane looks
