"""Sports: the last team of the league. Eight players in one kit: orange, cream and dark, a number on the back, one crest on the chest, one closed helmet with a polished visor.
Each is told from the others by the outline alone; what they share is here, what makes the position is in the player's own script.

    from team import *
    m = Player('slug', 'Name, Position', 7, H=2.4, build='m', level=..., ...)      # number on the back
    m.hands(left=.., right=..); m.kit(...)                                         # hands first, then the clothes
    READY = m.fig(...); m.stance(READY); m.play(...); m.walk_on(...); m.kneel(...)
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from undead import *
from human import _helm_shape

OG0, OG1, OG2, OG3 = '#6a230a', '#b04a14', '#dc641b', '#f59a50'               # the orange of the deck
CR0, CR1, CR2, CR3 = '#8c7a70', '#cbbba4', '#ede2cd', '#fffaf0'               # cream
DK0, DK1, DK2, DK3 = '#0d0f18', '#1b1e2c', '#2f3447', '#626a84'               # dark
AU0, AU1, AU2 = '#8a5a1c', '#dba545', '#ffe6a0'
LT0, LT1, LT2 = '#2c1710', '#5e3420', '#97613c'                               # leather
WARM, WARM_L = '#ffcf80', '#fff4d8'
SH = '#4a1420'
FPS = 30


def dyed(t, cols, k=1., low=.0, m_=1.):
    """Cloth or plate of one colour: dark below and in the hollows, light where it looks up."""
    t.paint(t.ramp(t.n[:, 2] * .55 + (t.wz - 1.2) * .28 + low, [(-.75, cols[0]), (-.10, cols[1]), (.35, cols[2]), (1.0, cols[3])]), m_)


def au(t, k):
    t.paint(t.ramp(t.n[:, 2], [(-.9, AU0), (0, AU1), (.9, AU2)]), k).raise_(.003, k)


DIGIT = {                                                                      # numbers of our own, drawn with a broad pen in a box 1 wide, 2 high
    '0': [[(.0, .4), (.0, 1.6), (.35, 2), (.65, 2), (1, 1.6), (1, .4), (.65, 0), (.35, 0), (0, .4)]], '1': [[(.12, 1.55), (.55, 2), (.55, 0)]],
    '3': [[(.02, 1.75), (.3, 2), (.75, 2), (1, 1.7), (1, 1.3), (.72, 1.05), (.4, 1.05)], [(.72, 1.05), (1, .8), (1, .35), (.72, 0), (.28, 0), (0, .28)]],
    '4': [[(.78, 0), (.78, 2), (0, .62), (1.08, .62)]], '5': [[(.95, 2), (.12, 2), (.05, 1.15), (.65, 1.2), (1, .9), (1, .35), (.7, 0), (.25, 0), (0, .25)]],
    '7': [[(0, 2), (1, 2), (.38, 0)]], '8': [[(.5, 1.05), (.1, 1.35), (.1, 1.75), (.35, 2), (.65, 2), (.9, 1.75), (.9, 1.35), (.5, 1.05), (0, .7), (0, .3), (.3, 0), (.7, 0), (1, .3), (1, .7), (.5, 1.05)]],
    '9': [[(1, 1.1), (.65, .85), (.3, .85), (0, 1.15), (0, 1.65), (.3, 2), (.7, 2), (1, 1.65), (1, .5), (.68, 0), (.2, 0)]]}


def crest(t, x, y, s, area):
    """The arms of the team: a cream shield, dark field, the eight-rayed star rising over two lanes. s = half its height."""
    P_ = Pad(t, x, y, area)
    O = [(-.80, .95), (0, 1.08), (.80, .95), (.80, .05), (.52, -.60), (0, -1.05), (-.52, -.60), (-.80, .05)]
    f = P_.fill([(a * s, b * s) for a, b in O], 1)
    t.paint(CR2, f).raise_(.006, f)
    i = P_.fill([(a * s * .82, b * s * .82) for a, b in O], 1)
    t.paint(DK1, i)
    a, r = np.arctan2(x, y - .18 * s), np.hypot(x, y - .18 * s) / s
    q = np.abs((a / (2 * np.pi) * 8) % 1 - .5) * 2
    t.paint(OG2, i * t.soft((.18 + .42 * np.clip(q - .4, 0, .6) * 1.6 - r) * s))
    for k in (-.45, -.66):
        t.paint(CR2, i * t.soft((.055 - np.abs(y / s - k)) * s))


class Player(Folk):
    def __init__(s, slug, name, number, H=2.45, build='m', **info):
        b = dict(m=dict(mix=1.0, wide=1.09, legs=1.05, jaw=.4, heads=7.75, arm=1.03), f=dict(mix=.12, wide=1.03, legs=1.07, jaw=.1, heads=7.75, arm=1.0),
                 big=dict(mix=1.12, wide=1.17, legs=1.02, jaw=.8, heads=7.9, arm=1.07)).get(build, build)
        info.setdefault('accent', '#f47b20')
        super().__init__(slug, name, H=H, build=b, deck='Sports', type=info.pop('type', 'Warrior'), **info)
        s.number = str(number)
        zz = np.linspace(0, 1.44, 145)
        s._zz, s._zm = zz * 100, s.M(np.stack([0 * zz, 0 * zz, zz], 1))[:, 2]
        s.xk = 100 / (s.M(A(.1, 0, 1.2))[0] / .1)
        s.an = s.P['ankle'][2]
        s.bone('walk', (0, 0, 0), (0, 0, .3), 'root')
        s.bones['hips'] = (*s.bones['hips'][:2], 'walk')
        s.fx_n = {}

    def _shell(s, **kw):
        g = super()._shell(**kw)
        if g is not None and g.mat == 'cloth':
            g.surface('weave', .45, .45)                                       # fine cloth, not sackcloth
        return g

    def _wrist(s, t):
        """Centimetres past the wrist, along the forearm."""
        e, w = s.P['elbow'], s.P['wrist']
        d = unit(w - e)
        return ((np.abs(t.wx) - w[0]) * d[0] + (t.wy - w[1]) * d[1] + (t.wz - w[2]) * d[2]) * s.xk + 99 * (np.abs(t.wx) < s.P['shoulder'][0])

    def cm(s, t):
        """Centimetres of the 164 cm person: x, y, z."""
        return t.wx * s.xk, t.wy * s.xk, np.interp(t.wz, s._zm, s._zz)

    # ================================================================ the kit
    def kit(s, sleeve=.43, trousers=43, bulk=1., pads=True, shins=True, gloves=(DK0, DK1, DK2, DK3), hem=.62, helmet=True, caps=True, hands=True, band=False, socks=None, jersey=(OG0, OG1, OG2, OG3), yoke=(CR0, CR1, CR2, CR3), pants=(CR0, CR1, CR2, CR3), extra=None):
        U = s.U
        X = s.cm

        def under(t):
            dyed(t, (DK0, DK1, DK2, DK3))
            x, y, z = X(t)
            t.shade(.35, t.stripes(z + .25 * np.abs(x), 1.6, .30) * (np.abs(x) > 18), DK0).shade(.5, t.hollow, DK0)
            arm = np.abs(x) > 60
            if gloves:
                dyed(t, gloves, m_=t.soft((np.abs(x) - 57) / 100) * (z > 60))
            if band:                                                                                # a cream band round each wrist
                q = np.clip(s._wrist(t), -9, 9)
                dyed(t, (CR0, CR1, CR2, CR3), low=.35, m_=t.soft((3.1 - np.abs(q + 4.2)) / 100))
                dyed(t, (OG0, OG1, OG2, OG3), low=.35, m_=t.soft((.8 - np.abs(q + 4.2)) / 100))
        s.shell(lambda c: lo(c.headless, 140.5 - c.z, c.z - 5, 99 if hands else -c.hand - 1.5), .014, brush=under, share=.30, relax=2)

        def shirt(t):
            x, y, z = X(t)
            ax = np.abs(x)
            dyed(t, jersey)
            n = t.noise(.16, 3, 2, stretch=(1, 1, 2.2)) + .5 * t.noise(.07, 8, 1, stretch=(1, 1, 2.5))
            t.shade(.20, smoothstep(n, .15, 1.0), jersey[0]).light(.10, smoothstep(-n, .2, 1.0), jersey[3]).raise_(.012, n)
            side = t.soft((np.abs(t.n[:, 0]) - .80) * .2, .02) * (ax < 19.5) * (z < 121)
            dyed(t, (DK0, DK1, DK2, DK3), m_=side)
            fr = smoothstep(-y, -1.5, 2.5) * smoothstep(ax, 19, 13)
            v = 124.5 + fr * (2.0 + .35 * np.maximum(ax - 5, 0))                                      # the yoke over the shoulders, a point on the breast
            e = (z - v + 5.0 * np.exp(-(ax / 4.5) ** 2) * (y < 0)) / 100
            sl = np.clip((ax - 19) / 28, 0, 1.2)                                                     # 0 at the shoulder, 1 at the hand's end of the sleeve
            ykm = t.soft(e) * (sl < .42)
            dyed(t, yoke, m_=ykm)
            for w, o in ((.0055, 0.), (.0030, -.022)):
                t.paint(DK1, t.soft(w - np.abs(e - o)) * (sl < .42))
            for a_, w in ((.44, .012), (.60, .030)):
                dyed(t, yoke, m_=t.soft(w - np.abs(sl - a_) * .28) * (ax > 22))
            P_ = Pad(t, -x / 100, z / 100, (y > 1) * (t.n[:, 1] > .15) * 1.)                          # the number on the back
            W_ = .062 if len(s.number) > 1 else .080
            HH = .118
            for i, d in enumerate(s.number):
                x0 = (i - (len(s.number) - 1) / 2) * (W_ * 2 + .038) - W_
                for col, w in ((DK1, .050), (CR3, .032)):
                    for ln in DIGIT[d]:
                        k = P_.line([(x0 + a * W_ * 2, 1.000 + b * HH) for a, b in ln], w, res=1 if d in '147' else 4)
                        t.paint(col, k).raise_(.004, k)
            crest(t, (x - 8.2) / 100, (z - 119.5) / 100, .058, (y < 0) * (t.n[:, 1] < -.1) * 1.)
            if extra:
                extra(t, x, y, z)
            t.shade(.55, t.hollow, SH)
        folds = lambda c: .012 * np.sin(c.z * .55 + c.x * .35) * smoothstep(118 - c.z, 0, 12) + .010 * np.sin(c.z * .9 - c.ax * .5) * smoothstep(c.ax - 20, 0, 5)
        shoulders = lambda c: bulk * (.20 * np.exp(-((c.ax - 17.5) / 7.5) ** 2) * smoothstep(c.z, 121, 132) + .05 * smoothstep(c.z, 108, 122) * (c.y < 0)) + folds(c)
        s.shell(lambda c: lo(hi(c.trunk, c.arm) + 3, hi(c.z - 94.5, c.arm), (sleeve - c.ar) * 60 + hi(c.trunk, 0) * 99, 137.0 - c.z, 9 - hi(c.neck, -9)), .070, brush=shirt, share=.42, relax=6, lift=shoulders, dens=1.35)
        if caps:                                                                                    # hard caps over the shoulders
            def cap(t):
                x, y, z = X(t)
                ax = np.abs(x)
                dyed(t, yoke, low=-.12)
                q = np.abs(np.arctan2(z - 127, ax - 20.5) - .75)
                dyed(t, jersey, m_=t.soft((.16 - q) * .10))
                t.paint(DK1, t.soft((.035 - np.abs(q - .20)) * .10))
                t.shade(.5, t.hollow, SH)
            s.shell(lambda c: lo((.235 - c.ar) * 70 + hi(c.trunk, 0) * 9, c.ax - 14.8, c.z - 119.5, 13 + c.trunk * 0), .175, trim=DK1, trim_r=.016, brush=cap, share=.45, mat='bone', relax=10, lift=lambda c: bulk * .20 * np.exp(-((c.ax - 17.5) / 7.5) ** 2) * smoothstep(c.z, 121, 132) - .085 * smoothstep(c.ax, 18.5, 14.5))
        n0 = len(s.parts)
        if hem:
            s.skirt(z0=95, length=hem, flare=.13, pleats=7, deep=.022, off=.125, col=(OG1, OG2), trim=CR2, inside=DK1, line=False, prefix='hm', nb=8, seg=72)
            s._sk[-1] = (*s._sk[-1][:2], 1.)                                                        # it gives way to the thighs at once

            def tail(t):
                x, y, z = X(t)
                dyed(t, jersey, low=.05)
                zb = s._zz[0] + np.interp(s.torso(0., 95)[2] - hem * U, s._zm, s._zz)
                h = (z - zb) / 100
                dyed(t, yoke, m_=t.soft(.013 - np.abs(h - .050)))
                t.paint(DK1, t.soft(.010 - h))
                t.shade(.55, t.hollow, SH)
            for q_ in s.parts[n0:]:
                q_.art, q_.dens = tail, 1.

        def legs(t):
            x, y, z = X(t)
            dyed(t, pants, low=.30)
            n = t.noise(.13, 5, 2, stretch=(1, 1, 2.2))
            t.shade(.20, smoothstep(n, .15, 1.), pants[0]).raise_(.012, n)
            out = t.soft((np.abs(t.n[:, 0]) - .78) * .2, .02) * (np.sign(t.n[:, 0]) == np.sign(x))
            dyed(t, jersey, m_=out)
            t.paint(DK1, t.soft(.010 - np.abs((np.abs(t.n[:, 0]) - .76) * .1)) * (np.sign(t.n[:, 0]) == np.sign(x)) * .9)
            t.paint(DK1, t.soft((trousers + 2.2 - z) / 100))
            t.shade(.55, t.hollow, SH)
        s.shell(lambda c: lo(91 - c.z, c.z - trousers, hi(c.leg, c.trunk) + 3, -c.arm), .060, brush=legs, share=.34, relax=6, lift=lambda c: .020 * np.sin(c.z * .7 + c.x * .4) * smoothstep(80 - c.z, 0, 10) + .03 * smoothstep(c.z, 52, 66))

        def sock(t):
            x, y, z = X(t)
            dyed(t, jersey, low=.55)
            for q in (36.5, 33.5):
                dyed(t, yoke, low=.55, m_=t.soft((.85 - np.abs(z - q)) / 100))
            t.shade(.5, t.hollow, SH)
        s.shell(lambda c: lo(c.leg, (socks or trousers + 4) - c.z, c.z - 9), .030, brush=sock, share=.25)
        if shins:
            def guard(t):
                x, y, z = X(t)
                dyed(t, yoke, low=.50)
                k = np.abs(np.abs(x) - 9.5)
                t.paint(DK1, t.soft((.55 - np.abs(np.abs(z - 27) - 8.2)) / 100)).raise_(-.004, t.soft((.6 - np.abs(np.abs(z - 27) - 8.2)) / 100))
                dyed(t, jersey, low=.5, m_=t.soft((1.5 - k * .9 - np.abs(z - 27) * .22 + .8) / 100))
                t.shade(.5, t.hollow, SH)
            s.shell(lambda c: lo(c.leg, 40 - c.z, c.z - 13.5, 2.2 - c.y), .085, trim=DK2, trim_r=.012, brush=guard, share=.4, mat='bone', relax=8)
        if pads:
            def knee(t):
                x, y, z = X(t)
                hide_(t, (DK0, DK1, DK2, DK3))
                q = np.abs((z / 3.4) % 1 - .5) * 3.4
                t.shade(.6, t.soft((.20 - q) / 100), DK0).raise_(.010, smoothstep(q, 0, 1.2))
            s.shell(lambda c: lo(c.leg, 52.5 - c.z, c.z - 41, 2.6 - c.y), .115, brush=knee, share=.4, mat='skin', relax=8)
        s.boots()
        s.belt(z=97, w=.13, off=.075, col=DK1, trim=AU1, thick=.035)
        if helmet:
            s.helmet(bulk)

    def boots(s, sole=CR2, cleat=True):
        U = s.U
        an, ty = s.P['ankle'], s.P['toe'][1]
        L0 = an[1] - ty + .13 * U
        k = np.linspace(0, 1, 15)
        y = an[1] + .22 * U - k * (L0 + .22 * U + .10 * U)
        w = U * np.interp(k, [0, .10, .30, .60, .80, .93, 1], [.10, .185, .165, .215, .205, .13, .03])
        h = U * np.interp(k, [0, .08, .30, .48, .75, .92, 1], [.24, .42, .44, .34, .20, .14, .07])
        a = np.linspace(0, 2 * pi, 18, endpoint=False)
        xo = np.interp(k, [0, .5, 1], [0, .012 * U, -.03 * U]) + an[0]
        R = [np.stack([xo[i] + w[i] * np.sign(cos(a)) * np.abs(cos(a)) ** .62, np.full(18, y[i]), h[i] / 2 + h[i] / 2 * np.sign(sin(a)) * np.abs(sin(a)) ** .72 + .012], 1) for i in range(15)]
        g = rings(R, True).paint('#ffffff').use('skin')

        def boot(t):
            hide_(t, (DK0, DK1, DK2, DK3))
            q = (t.wy - an[1]) / U
            z = t.wz / U
            t.paint(sole, t.soft((.085 - z) * U)).shade(.35, t.soft((.012 - np.abs(z - .085)) * U), DK0)
            lace = t.soft((.030 - np.abs((q / .085) % 1 - .5) * .085) * U) * (t.n[:, 2] > .35) * (q < -.18) * (q > -.62) * t.soft((.085 - np.abs(np.abs(t.wx) - an[0])) * U)
            t.paint(CR2, lace).raise_(.005, lace)
            st = t.soft((.030 - np.abs(z - .20 - .22 * (q + .25))) * U) * (np.abs(t.n[:, 0]) > .5) * (q < .05) * (q > -.75)
            dyed(t, (OG0, OG1, OG2, OG3), low=.5, m_=st)
            t.shade(.5, t.hollow, DK0)
        s.add(g.brush(boot), 'foot.L', mirror=True)

        def shaft(t):
            x, yy, z = s.cm(t)
            hide_(t, (DK0, DK1, DK2, DK3))
            t.paint(CR2, t.soft((.6 - np.abs(z - 17.4)) / 100))
        s.shell(lambda c: lo(hi(c.leg, c.foot) + 4, 19 - c.z, c.z - 5.5), .075, brush=shaft, share=.35, mat='skin', relax=4)

    def helmet(s, bulk_=1., shell=(OG0, OG1, OG2, OG3), jaw=(CR0, CR1, CR2, CR3), crown=1.):
        """One closed helmet for the whole team: a round shell with a cream stripe over the crown, a jaw guard, a broad dark visor. No eyes."""
        U, HC = s.U, s.HC
        f0 = _helm_shape(s, keel=.030, muzzle=.075, wide=1.04, brow=.050, top=.56, jaw=.10)

        def f(az, el, o=0.):
            p = f0(az, el)
            return HC + (p - HC) * (1.06 + np.asarray(o))[..., None]
        az = np.linspace(-pi, pi, 72, endpoint=False)
        up = lambda a: .34 + .05 * np.cos(a * 1.2)
        dn = lambda a: -.36 + .24 * smoothstep(np.abs(a), .35, 1.25) - .06 * np.exp(-(a / .25) ** 2)
        AZ = 1.24

        def inside(a, e):
            return np.minimum(np.minimum(up(a) - e, e - dn(a)), (AZ - np.abs(a)) * .8)
        G = [f(az, np.full(72, e), 0 * az + .035 * np.exp(-((e - .47) / .10) ** 2) * (np.cos(az) > -.2) * np.clip(np.cos(az) + .2, 0, 1)) for e in np.linspace(-1.30, 1.53, 36)]

        def art(t):
            d = np.stack([(t.wx - HC[0]) / (.435 * 1.04), (t.wy - HC[1]) / .47, (t.wz - HC[2]) / .55], 1) / U
            d = d / np.linalg.norm(d, axis=1, keepdims=True)
            el, a = np.arcsin(np.clip(d[:, 2], -1, 1)), np.arctan2(d[:, 0], -d[:, 1])
            dyed(t, shell, low=-.35)
            x = np.abs(t.wx) / U
            st = t.soft((.085 - x) * U) * ((el > .30) | (np.abs(a) > 1.8)) * (el > -.45)
            dyed(t, jaw, low=-.25, m_=st)
            t.paint(DK1, t.soft((.010 - np.abs(x - .105)) * U) * ((el > .30) | (np.abs(a) > 1.8)) * (el > -.45))
            jl = -.42 + .34 * smoothstep(np.abs(a), .5, 1.7)                                         # the jaw guard
            j = t.soft((jl + .10 - el) * .4 * U) * (np.abs(a) < 2.2)
            dyed(t, jaw, low=-.10, m_=j)
            t.paint(DK1, t.soft((.020 - np.abs(jl + .10 - el)) * .4 * U) * (np.abs(a) < 2.2)).raise_(-.004, t.soft((.03 - np.abs(jl + .10 - el)) * .4 * U) * (np.abs(a) < 2.2))
            for q in (-.17, 0, .17):                                                                # three slots to breathe
                k = t.soft((.030 - np.abs(a - q) * .9) * .45 * U) * t.soft((.085 - np.abs(el + .70)) * .4 * U)
                t.paint(DK0, k).raise_(-.006, k)
            e_ = np.hypot((np.abs(a) - 1.62) * .45, (el + .02) * .45)                                 # a disc over the ear
            au(t, t.soft((.016 - np.abs(e_ - .105)) * U)); t.paint(DK1, t.soft((.092 - e_) * U)); t.paint(OG2, t.soft((.040 - e_) * U))
            v = inside(a, el)
            t.paint(DK0, t.soft((v + .055) * .42 * U))
            au(t, t.soft((.014 - np.abs(v + .062)) * .42 * U))
            t.shade(.5, t.hollow, SH)
        s.add(dens(rings(G, True).paint('#ffffff').use('bone').brush(art), 1.9), 'head')
        uu, vv = np.linspace(-1, 1, 33), np.linspace(0, 1, 13)                                        # the visor: one bowed pane
        Vg = []
        for v_ in vv:
            a = uu * AZ
            e = dn(a) + (up(a) - dn(a)) * v_
            Vg.append(f(a, e, .040 * np.sqrt(np.clip(1 - np.abs(uu) ** 6, 0, 1)) * np.sin(np.pi * np.clip(v_ * .96 + .02, 0, 1)) ** .35 - .005))
        g = loft(Vg, 1, 1, .014 * U)
        g.sharp = 180

        def pane(t):
            z, x = (t.wz - HC[2]) / U, (t.wx - HC[0]) / U
            t.paint(t.ramp(z + .10 * x, [(-.22, '#07090f'), (.0, '#141a2c'), (.16, '#39445f'), (.24, '#8f97a8')]))
            q = x * .75 + z
            t.light(.30, t.soft((.030 - np.abs(q - .17)) * U), '#ffe2c0').light(.18, t.soft((.011 - np.abs(q - .245)) * U), '#ffe2c0')
            t.paint(OG1, t.soft((.012 - np.abs(z + .185 + .0)) * U) * .5)
        s.add(dens(g.paint('#ffffff').use('gem').brush(pane), 1.6), 'head')
        g = lathe([(.28, -.07), (.375, -.085), (.392, -.045), (.355, .005), (.300, .06), (.268, .15), (.225, .16), (.215, .02)], 40, 3, 180).scale(U)          # a padded collar
        g.warp(lambda v: np.stack([v[:, 0] * 1.04, v[:, 1] * 1.04 - .02, v[:, 2] - .20 * np.maximum(-v[:, 1], 0) - .10 * np.maximum(np.abs(v[:, 0]) - .2, 0)], 1))

        def col(t):
            dyed(t, (DK0, DK1, DK2, DK3), low=-.2)
            dyed(t, (OG0, OG1, OG2, OG3), low=-.3, m_=t.soft((t.wz - s.P['neck'][2] - .085 * U)))
            t.shade(.5, t.hollow, DK0)
        s.add(g.move(*(s.P['neck'] + A(0, .0, (.02 + .05 * bulk_) * U))).paint('#ffffff').use('skin').brush(col), bones=['chest', 'neck'], power=5)

    # ================================================================ poses in metres
    def fig(s, low=.05, at=(0, 0), up=0., lean=6, side=0, turn=0, twist=0, head=(0, 0, 0), L=(.20, 0), R=(-.20, 0), hl=None, hr=None):
        """A whole figure. low: how far the hips sink; at: where the hips stand (x, y), up: height of a leap; lean forward, side (to her left), turn of the hips (left shoulder back +), twist: of the
        shoulders against the hips; head: extra (nod, tilt, turn), it looks at the rival by itself. L, R: feet (x, y, yaw=0, lift=0, pitch=0; + = heel up). hl, hr: hands (point, thumb, palm[, elbow]) on the ground of the
        world; the point is taken from the hips (at) and may be given as None: hangs loosely."""
        w = s.P['hips'][2]
        p = {'hips': dict(rot=(lean * .40, side * .6, turn), loc=(at[0], at[1], up - low)), 'spine': (lean * .35, side * .2, twist * .4), 'chest': (lean * .25, side * .2, twist * .6),
             'neck': (-lean * .40, -side * .4, -(turn + twist) * .45), 'head': (-lean * .45 + head[0], -side * .5 + head[1], -(turn + twist) * .50 + head[2]), 'shout': dict(scale=.001)}
        for q, k, f in ((1, 'L', L), (-1, 'R', R)):
            x, y, yaw, lift, pitch = (*f, *(0, 0, q * 10, 0, 0)[len(f):])
            r = quat((pitch, 0, yaw))
            toe = Vector((0, s.P['toe'][1] - s.P['ankle'][1], -s.an))                                  # it rolls over the ball of the foot
            piv = Vector((x, y, s.an)) + quat((0, 0, yaw)) @ toe
            t_ = piv - r @ toe if pitch > 0 else Vector((x, y, s.an))
            kn = quat((0, 0, yaw * .8 + turn * .2)) @ Vector((q * .12, -1, .05))
            s.place(p, 'leg.' + k, t_ + Vector((0, 0, lift)), tuple(kn), r)
        c = s._D(p, 'chest')
        for q, k, h in ((1, 'L', hl), (-1, 'R', hr)):
            if h is None:
                S = c @ Vector(s.bones['upper.' + k][0])
                h = ((S.x - at[0] + q * .16, S.y - at[1] - .10, S.z - .78), (0, -1, .1), (-q, 0, 0), (q * .5, 1, 0))
            pt, th, pm = h[:3]
            s.hold(p, q, A(*pt) + A(at[0], at[1], 0), unit(A(*th)), unit(A(*pm)), h[3] if len(h) > 3 else (q * .8, .45, -.75))
        return p

    # ================================================================ moves the whole team shares
    def tunnel(s, y=2.9):
        """The mouth of the players' tunnel: an arch of warm light behind the one who walks on."""
        W_, H_ = 1.15, 2.95
        pts = [(-W_, 0), (-W_, 1.75)] + [(-W_ * cos(q), 1.75 + (H_ - 1.75) * sin(q)) for q in np.linspace(.15, pi - .15, 15)] + [(W_, 1.75), (W_, 0)]
        n, v, f, c = len(pts), [], [], []
        for k, al in ((1.10, 0.), (1.0, .85), (.90, .30), (0., .10)):
            for x, z in pts:
                v.append((x * k, y, z * (k if k > .5 else 0) + (0 if k > .5 else z * .9))); c.append((*rgb(WARM_L if k == 1 else WARM)[:3], al))
        for i in range(3):
            for j in range(n - 1):
                f.append((i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j))
        s.bone('fx_tunnel', (0, y, 0), (0, y, .4), 'root')
        s.add(Geo(np.array(v, float), f, np.array(c, float), mat='fx', sharp=180), 'fx_tunnel', fx=True)

    def ring(s, name, at, R=1., w=.26, up=True, al=.75, cols=(WARM_L, '#ff9a40')):
        s.bone(name, at, A(*at) + A(0, 0, .3), 'root')
        g = disc_ring(R, w, 56, cols[0], cols[1], 0, 0)
        g.col[:, 3] = np.repeat([0, al, 0], len(g.v) // 3)
        s.add((g.rot(90, 0, 0) if up else g).move(*at), name, fx=True)

    def flash(s, name, at, R=1.):
        """The hit: a star of eight broad rays, the sign of the team."""
        s.bone(name, at, A(*at) + A(0, 0, .3), 'root')
        v, c, f = [(0, 0, 0)], [(1, 1, 1, .95)], []
        for i in range(32):
            q = 2 * pi * i / 32
            r = R * ((1., .30, .16, .30)[i % 4])
            v.append((r * sin(q), 0, r * cos(q))); c.append((*rgb('#ffb050' if i % 4 == 0 else WARM_L)[:3], 0. if i % 4 == 0 else .8))
        f = [(0, i + 1, (i + 1) % 32 + 1) for i in range(32)]
        s.add(Geo(np.array(v, float) + A(*at), f, np.array(c, float), mat='fx', sharp=180), name, fx=True)

    def walk_on(s, ready, L=78, y0=2.75, steps=4, keys=None, live=None, swing=1., own=None, hands=None):
        """summon: out of the light of the tunnel with a player's walk, into the stance. own: {frame: pose} after the last step; hands(phase) may give other arms."""
        n, T0 = steps, 11
        st = y0 / n
        P_ = {}
        for i in range(n + 1):                                                 # contacts; the feet land in turn
            y = y0 - st * i
            q = 1 if i % 2 == 0 else -1
            ft = {q: (q * .12, y - st * .52, q * 7, 0, -14), -q: (-q * .12, y + st * .48, -q * 7, 0, 32)}
            sw = .30 * swing
            arm = lambda k: ((k * .36, (-sw if k != q else sw * .9) - .02, 1.20 + (.10 if k != q else .0)), (0, -1, .35 if k != q else -.2), (-k, 0, 0), (k * .55, 1, -.1))
            a_ = hands(q, True) if hands else {}
            P_[i * T0] = s.fig(.075, (0, y), lean=7, turn=-q * 9, twist=q * 17, side=q * 1.5, L=ft[1], R=ft[-1], hl=a_.get('hl', arm(1)), hr=a_.get('hr', arm(-1)))
            if i < n:                                                          # passing: up over the standing leg, that hip out
                y2 = y - st * .5
                ft = {q: (q * .10, y2, q * 7, 0, 0), -q: (-q * .11, y2 + .10, -q * 7, .10, 22)}
                arm2 = lambda k: ((k * .38, -.04, 1.13), (0, -1, 0), (-k, 0, 0), (k * .55, 1, -.1))
                a_ = hands(q, False) if hands else {}
                P_[i * T0 + 6] = s.fig(.015, (q * .035, y2), lean=5, turn=0, twist=0, side=-q * 3, L=ft[1], R=ft[-1], hl=a_.get('hl', arm2(1)), hr=a_.get('hr', arm2(-1)))
        for f_, p in (own or {}).items():
            P_[n * T0 + f_] = p
        P_[L] = ready
        K = dict(keys or {})
        for f_, sc in ((0, (1, 1, 1)), (12, (1.05, 1, 1.04)), (30, (1, 1, 1)), (44, (.7, 1, 1.02)), (50, HIDDEN)):
            K.setdefault(f_, {})['fx_tunnel'] = dict(scale=sc)
        K.setdefault(L, {})['fx_tunnel'] = dict(scale=HIDDEN)
        s.play('summon', L, P_, K, live)

    def kneel(s, L=66, keys=None, hands=None, live=None):
        """fall: the blow, a step back, down on one knee, the helmet sinks."""
        h = hands or {}
        hit = s.fig(.12, (0, .16), lean=-16, side=5, turn=14, twist=16, head=(-12, 6, 0), L=(.24, -.16, 14, 0, 0), R=(-.24, .42, -26, 0, 24))
        drop = s.fig(.46, (0, .14), lean=20, turn=8, twist=6, head=(16, 0, 0), L=(.24, -.26, 12), R=(-.20, .66, -8, 0, 52), hl=((.32, -.38, .92), (-.3, -.9, .2), (0, -.2, -1)), hr=((-.44, -.25, .66), (.3, -1, 0), (0, .1, -1)))
        kn = s.fig(.655, (0, .16), lean=31, turn=6, twist=6, head=(34, -5, 4), L=(.25, -.27, 12), R=(-.18, .70, -6, 0, 62), hl=((.27, -.40, .74), (-.4, -.9, .1), (0, -.1, -1)), hr=((-.36, -.30, .23), (.3, -1, .05), (0, 0, -1)))
        kn2 = s.fig(.670, (0, .16), lean=34, turn=6, twist=6, head=(38, -5, 4), L=(.25, -.27, 12), R=(-.18, .70, -6, 0, 62), hl=((.27, -.40, .73), (-.4, -.9, .1), (0, -.1, -1)), hr=((-.36, -.30, .22), (.3, -1, .05), (0, 0, -1)))
        s.play('fall', L, {5: hit, 18: drop, 26: kn, 44: kn2, L: kn}, keys, live)


def hide_(t, cols, size=.020):
    """Scuffed leather: grain, soft wear on the edges that look up."""
    dyed(t, cols)
    p = t.cells(size, 5)[0]
    n = t.noise(.05, 7, 2)
    t.raise_(.0030, 1 - p).shade(.20, smoothstep(p, .55, .95), cols[0]).light(.14, smoothstep(n, .5, 1.1) * smoothstep(t.n[:, 2], -.1, .6), cols[3])
    return t.shade(.5, t.hollow, cols[0])


def S(bone, *k):
    """Keys of an effect: (frame, scale[, place]); hidden before the first and after the last."""
    out = {max(k[0][0] - 1, 0): {bone: dict(scale=HIDDEN, loc=k[0][2] if len(k[0]) > 2 else (0, 0, 0))}}
    for q in k:
        out[q[0]] = {bone: dict(scale=q[1], loc=q[2] if len(q) > 2 else (0, 0, 0))}
    out[k[-1][0] + 1] = {bone: dict(scale=HIDDEN, loc=k[-1][2] if len(k[-1]) > 2 else (0, 0, 0))}
    return out


def ball_paint(t):
    """Our ball: twelve panels of light, dark seams."""
    PHI = (1 + 5 ** .5) / 2
    I_ = np.array([unit(q) for a in (1, -1) for b in (PHI, -PHI) for q in ((0, a, b), (a, b, 0), (b, 0, a))])
    d = np.stack([t.x, t.y, t.z], 1)
    d = d / np.linalg.norm(d, axis=1, keepdims=True)
    q = np.sort(d @ I_.T, 1)
    t.paint(t.ramp(q[:, -1], [(.80, '#ff9a34'), (.92, '#ffd98a'), (1, '#fffaf0')])).paint('#7a3208', t.soft(.028 - q[:, -1] + q[:, -2], .012))


def fused_glove(tris=2200):
    """A keeper's glove of thick foam: palm towards +x, fingers up, thumb towards -y, the wrist in the origin; 1 high."""
    F_ = [(-.170, .245, -.13), (-.058, .300, -.035), (.058, .290, .045), (.165, .225, .15)]
    P_ = [ball((.105, .235, .215), 18, 12).move(0, 0, .52), ball((.095, .200, .15), 16, 10).move(0, .0, .41), ball((.075, .10, .13), 12, 8).move(.055, -.11, .46), ball((.10, .16, .16), 14, 10).move(0, 0, .28)]
    for y, L, s_ in F_:
        a = A(0, y, .64); d = unit(A(.05, s_, 1))
        P_.append(tube([a - d * .10, a, a + d * L * .55, a + d * L * .93, a + d * L], [.066, .070, .069, .058, .022], 12, 3))
    P_.append(tube([(.02, -.14, .42), (.045, -.255, .52), (.06, -.325, .62), (.06, -.350, .70), (.06, -.352, .735)], [.080, .076, .068, .056, .02], 12, 3))
    return fuse(P_, voxel=.020, smooth=4, tris=tris), F_


from forge import fuse                                                                                    # noqa: E402
