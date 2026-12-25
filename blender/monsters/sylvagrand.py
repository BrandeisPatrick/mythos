"""Sylvagrand, Heart of the Old Forest: an old horse chestnut (Aesculus hippocastanum). The trunk stands up and walks: bark in long plates with moss on every shoulder,
a crown like a cloud with its leaves of seven fingers painted on, upright candles of flowers, and on the crown, in an open husk, the one shining nut."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *
from brush import _hash

m = Monster('sylvagrand', 'Sylvagrand, Heart of the Old Forest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=8, atk=2800, defense=2900, accent='#ffc83a',
            range='ranged', lore='The old forest had one heart, and in the year of the axes it stood up and walked. Where it slept there are villages now, and none of them owns a saw.')
A = rig(m, hip=1.42, waist=1.62, chest=2.40, neck=2.86, head=3.02, top=3.6, sh=.70, armz=2.62, elbow=(1.24, .06, 2.06), hand=(1.52, -.16, 1.42), fist=(1.60, -.22, 1.18), leg=.40, knee=.82, ankle=.24, foot=.45)
m.bone('crown', (0, 0, 3.52), (0, 0, 4.3), 'head')
B0, B1, B2, B3 = '#150f0c', '#3a2b22', '#665140', '#9a8562'
LIT = '#ffc83a'

# ---- the trunk
parts = [tube([(0, 0, 1.22), (0, 0, 1.45), (0, 0, 1.80), (0, -.02, 2.20), (0, -.02, 2.58), (0, -.04, 2.84), (0, -.10, 3.06), (0, -.10, 3.34), (0, -.06, 3.62)], [(.42, .38), (.47, .42), (.43, .37), (.60, .48), (.62, .47), (.42, .36), (.37, .36), (.385, .375), .30], 26, 5)]
for q in (1, -1):
    parts += [tube([(q * .30, 0, 2.58), (q * .70, 0, 2.66), (q * .98, .04, 2.42), (q * 1.24, .06, 2.06), (q * 1.40, -.06, 1.74), (q * 1.52, -.16, 1.42)], [.30, .325, .235, .200, .255, .170], 18, 5)]
    parts += [tube([(q * .28, 0, 1.52), (q * .39, -.02, 1.16), (q * .40, -.03, .80), (q * .42, .02, .50), (q * .40, 0, .24)], [.37, .345, .250, .275, .200], 18, 5)]
    parts += rootfoot(q, .40, 0, .24, .60, .165, toes=(-12, 24, 60))
    parts += [tube([(q * .02, -.44, 3.355), (q * .15, -.46, 3.42), (q * .30, -.36, 3.52), (q * .40, -.20, 3.58)], [.05, .085, .08, .03], 12, 4)]       # the brow, a grown ridge
EX, EZ, EW, EH = .162, 3.235, .240, .092
HEART, HN = A_(0, .34, 4.30), unit(A_(0, -.42, 1))                          # the nut lies in a nest on the crown, where everybody looks
HU_, HV_ = A_(1, 0, 0), np.cross(HN, (1, 0, 0))


def barkart(t):
    """Long plates that part along the grain, light on their faces, dark between; moss where rain stays."""
    arm = smoothstep(np.abs(t.wx), .72, .95)
    # along the grain: straight up on trunk and legs, down the slope on the arms
    along = t.wz + arm * (-.55) * (np.abs(t.wx) - .8)
    u = t.wx * 1.0 + arm * np.sign(t.wx) * .75 * (t.wz - 2.0)
    on = (u + t.noise(.35, 5, 1) * .035, t.wy + 0 * u, along)
    f1, rim, k = t.cells(.17, 3, on=on, jitter=.85, stretch=(1, 1, 3.4))
    t.paint(t.ramp(t.wz, [(0, B1), (.9, '#4d3b2e'), (2.4, B2), (3.5, B3)]))
    t.paint(mix(B2, '#7f9a58', .5), (k > .55) * .35)
    crack = 1 - smoothstep(rim, .03, .20)
    t.shade(.80, crack, B0).light(.24, smoothstep(rim, .20, .55), '#f0e6bd').raise_(.016, smoothstep(rim, .02, .30))
    fib = t.noise(.045, 6, 2, on=on, stretch=(1, 1, 12))
    t.shade(.28, smoothstep(fib, .15, .8), B0)
    t.shade(.55, smoothstep(t.hollow, .25, .9), B0)
    mo = t.n[:, 2] + t.noise(.22, 8, 2) * .42 + .22 * smoothstep(t.wy, -.1, .5)          # moss: above, and more on the back
    e = t.soft((mo - .34) * .12, .006)
    t.shade(.5, t.soft((mo - .28) * .12, .012) * (1 - e), B0)
    sp, kk = t.spots(.05, .017, 4, vary=.5)
    t.paint(t.ramp(mo, [(.3, K0), (.7, K1), (1.2, K2)]), e).light(.26, sp * e, K3).raise_(.010, e)
    t.paint(BARK0, smoothstep(-t.wz, -.16, .02) * .6)
    d = np.sqrt((t.wx / .55) ** 2 + ((t.wz - 2.28) / .70) ** 2) + 9 * (t.wy > 0)      # light from the core runs out along the cracks
    lit = crack * smoothstep(-d, -1, -.25)
    t.paint(t.ramp(d, [(0, '#ffd45a'), (.45, '#ff9a1c'), (1, '#a83c08')]), lit)
    eyeseat(t, EX, EZ, EW, EH, 15, col='#140d0a', grow=1.75, on=smoothstep(-t.wy, .2, .3))


body = fuse(parts, voxel=.040, smooth=5, tris=9500).paint('#ffffff').use('cloth').surface('smooth')
m.add(body.brush(barkart), bones=CORE, power=5)
eyes(m, Skin(body), EX, EZ, EW, EH, slant=22, lift=.012, col=AMB1)


def fistart(t):
    fib = t.noise(.05, 6, 2, on=(t.wx, t.wy, t.wz), stretch=(1, 1, 7))
    t.paint(t.ramp(t.wz, [(.95, B1), (1.5, B2)])).shade(.65, smoothstep(t.hollow, .25, .9), B0).shade(.35, smoothstep(fib, .1, .7), B0).light(.18, smoothstep(-fib, .2, .7), '#f0e6bd')
    mo = t.n[:, 2] + t.noise(.14, 8, 2) * .4
    t.paint(t.ramp(mo, [(.4, K0), (.9, K1)]), t.soft((mo - .55) * .12, .006))


talon(m, (1.52, -.16, 1.42), (.32, -.24, -.92), (-.9, -.25, -.3), .255, cols=(B0, B1, B2), curl=.8)
BK = (B0, B1, B2, B3)
for q, n in ((1, '.L'), (-1, '.R')):                                        # bark as plate: shoulder, forearm, thigh
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(armour([s_(.34, -.10, 2.98), s_(.80, -.10, 3.04), s_(1.18, -.04, 2.70), s_(1.44, .04, 2.22)], s_(.5, -.25, .8), 1.05, cup=-1.5, thick=.06, cols=BK, wide=.026, inner=.05), 'arm1' + n)
    m.add(armour([s_(1.14, .16, 2.30), s_(1.46, .06, 2.04), s_(1.68, -.14, 1.70), s_(1.80, -.30, 1.30)], s_(.8, .1, .5), .58, cup=-3, thick=.045, cols=BK, wide=.02, inner=.04), 'arm2' + n)
    m.add(armour([s_(.22, -.40, 1.62), s_(.42, -.50, 1.40), s_(.54, -.48, 1.08), s_(.56, -.36, .72)], s_(.5, -.9, .3), .56, cup=-2.6, thick=.045, cols=BK, wide=.02, inner=.04), 'leg1' + n)
    m.add(blade([s_(.02, -.49, 3.375), s_(.20, -.50, 3.475), s_(.44, -.36, 3.62), s_(.74, -.20, 3.86), s_(.92, -.06, 4.30)], .105, .085, up=(0, -1, .4), art=RIND, prof=(.6, 1., 1., .75, 0)), 'head')
CP, CN = Skin(body).hit((0, -5, 2.28), (0, 1, 0))
gem(m, CP + CN * .03, CN, .165, 'chest')

# ---- the heart: a green husk with soft thorns, sprung open in three, the nut in it
m.bone('heart', HEART, HEART + HN * .15, 'crown')
HU = lambda t: np.sin(pi * np.clip(.10 + .90 * t, 0, 1) ** .8) ** .7


def huskart(t):
    up = t.soft(t.y, .05)
    s, _ = t.spots(.060, .012, 4, on=(t.x, t.z, t.z * 0), vary=.3)
    t.paint(t.ramp(t.z, [(0, '#d9c46a'), (.15, G2), (.36, G3)])).shade(.4, t.spots(.060, .022, 4, on=(t.x, t.z, t.z * 0), vary=.3)[0] * (1 - s) * (1 - up), G0)
    t.paint('#e9d68a', s * (1 - up)).raise_(.014, s * (1 - up))
    t.paint('#fff3cf', up)


for i in range(3):
    a = 2 * pi * i / 3 + pi
    o = HU_ * sin(a) + HV_ * cos(a)
    P = [HEART + o * .14 - HN * .10, HEART + o * .38 - HN * .02, HEART + o * .52 + HN * .12, HEART + o * .60 + HN * .20]
    b = m.bone(f'husk{i}', P[0], P[1], 'crown')
    A.hinge[b] = (tuple(np.cross(o, HN)), 62, 'husk', 0)
    m.add(strip(P, HN - o * .5, .50, HU, cup=1.7, thick=.05, n=11, k=9).brush(huskart), b)


def nutart(t):
    a = np.arctan2(t.x, t.z)
    t.paint(t.ramp(t.z, [(-.19, '#5a1c0a'), (0, '#a8420e'), (.19, '#e8821e')]))
    w = t.noise(.10, 2, 2, stretch=(1, 1, .5))
    ln = np.abs(((t.z * 14 + w * 1.4) % 1) - .5) * 2
    t.shade(.28, smoothstep(ln, .5, 1), '#3a0e06').light(.22, smoothstep(-ln, -.4, 0), '#ffb85a')
    t.paint('#f6dfae', t.soft(-.095 - t.z + .02 * np.cos(t.x * 24), .006))
    t.light(.9, np.exp(-((t.x + .07) ** 2 + (t.z - .09) ** 2) / .0016) * (t.y < 0), '#ffffff')


nut = ball((.185, .15, .19), 28, 18).paint('#ffffff').use('gem').surface('smooth').brush(nutart).tile('lacquer', plain=True)
nut.v = HEART + HN * .10 + (nut.v[:, :1] * HU_ + nut.v[:, 2:] * HV_ - nut.v[:, 1:2] * HN) * 1.62
m.add(nut, 'heart')
gl = ring(.325, .032, 40, 8).aim(HEART + HN * .03, HN).paint(LIT).use('glow:' + LIT)
m.add(gl, 'heart')

# ---- the crown: one cloud of leaves
CC = A_(0, .42, 3.86)
blobs = [ball(r_, 24, 16).move(*p) for r_, p in (((.62, .52, .50), (0, .86, 3.78)), ((.52, .54, .44), (.66, .44, 3.70)), ((.52, .54, .44), (-.66, .44, 3.70)), ((.46, .42, .40), (.34, .28, 4.04)), ((.46, .42, .40), (-.34, .28, 4.04)))]


def foliage(t, size=.60, seed=0):
    """Chestnut leaves painted over one another: seven fingers from one point, veined, each leaf in its own green with a shadow under it."""
    p = np.stack([t.wx, t.wy, t.wz], 1)
    n = t.n
    g = size * .80
    c = np.floor(p / g).astype(np.int32)
    best, tone = np.full(len(p), -1., np.float32), np.zeros(len(p), np.float32)
    shade, vein, along = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
    out = unit((p - (CC - A_(0, 0, .25))) * [1, 1, .45])
    down = unit(out * [1, 1, 0] + A_(0, 0, -.75))
    sp = 2 * pi / 8.6
    for i in range(-2, 3):
        for j in range(-2, 3):
            for k in range(-2, 3):
                q = c + [i, j, k]
                h = [_hash(q[:, 0], q[:, 1], q[:, 2], seed + e) for e in range(5)]
                o = (q + .5 + (np.stack(h[:3], 1) - .5) * .8) * g
                d = p - o
                hi = np.abs((d * n).sum(1))
                near = hi < g * .52
                if not near.any():
                    continue
                d = d - n * (d * n).sum(1)[:, None]
                dn = down + (np.stack(h[2:5], 1) - .5) * .9
                dn = unit(dn - n * (dn * n).sum(1)[:, None])
                s = np.cross(n, dn)
                x, z = (d * s).sum(1), (d * dn).sum(1) + size * .10
                a, r = np.arctan2(x, z), np.hypot(x, z)
                f = np.clip(np.round(a / sp), -3, 3)
                da = a - f * sp
                L = size * (1 - .085 * np.abs(f)) * .92
                al, ac = r * np.cos(da) / L, np.abs(r * np.sin(da))
                w = np.where((al > 0) & (al < 1), np.sin(pi * np.clip(al, 0, 1) ** 1.5) ** .8, 0) * size * .165
                edge = w - ac
                inside = near & (edge > 0) & (np.abs(da) < 1.2)
                pr = h[3] + .001
                sh = near & (edge > -.050) & (np.abs(da) < 1.2) & ~inside & (pr > best)
                shade = np.where(sh, np.maximum(shade, 1 + edge / .050), shade)
                win = inside & (pr > best)
                best, tone = np.where(win, pr, best), np.where(win, h[4], tone)
                ph = np.abs(((al * 7 - ac / size * 14) % 1) - .5)
                v = np.maximum(smoothstep(.008 - ac, 0, .003), .55 * smoothstep(.012 - edge, 0, .005))
                vein, along, shade = np.where(win, v, vein), np.where(win, al, along), np.where(win, smoothstep(.010 - edge, 0, .010) * .25, shade)
    return best > 0, tone, vein, along, np.clip(shade, 0, 1)


def crownart(t):
    q = np.clip((t.wz - 3.5) / 1.05, 0, 1)
    on, tone, vein, al, sh = foliage(t)
    t.paint(t.ramp(q, [(0, '#0c3019'), (1, '#1a5426')]))
    k = np.clip(.12 + q * .55 + (tone - .5) * .75 + .35 * (al - .4), 0, 1)
    t.paint(t.ramp(k, [(0, K0), (.35, K1), (.72, K2), (1, K3)]), on * 1.)
    t.shade(.80, sh, '#08301c').light(.20, vein * on, PALE).raise_(.009, on * (.5 + .5 * al) - sh * .5)
    t.shade(.5, smoothstep(t.hollow, .35, 1), '#08301c').light(.14, smoothstep(t.n[:, 2], .5, .95), '#f4ffb0')


crown = fuse(blobs, voxel=.045, smooth=5, tris=3400).paint('#ffffff').use('cloth').surface('smooth')
m.add(crown.brush(crownart), 'crown')
csk = Skin(crown)
for q in (1, -1):                                                           # old branches break out of the leaves and sweep back like antlers
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    for P_, w in (([(.50, .30, 3.86), (.86, .28, 4.22), (1.30, .42, 4.46), (1.62, .70, 4.92)], .105), ([(.96, .30, 4.27), (1.02, .16, 4.56), (.92, .14, 4.92)], .068), ([(.24, .74, 4.10), (.40, .92, 4.52), (.66, 1.20, 4.86), (.78, 1.56, 5.26)], .090)):
        m.add(blade([s_(*p) for p in P_], w, w * .9, up=(0, -1, .3), art=lambda b: bladeart(b, (B1, B2, IVO0, IVO1), None), prof=(1, .95, .7, 0)), 'crown')
wood = tube([(0, -.06, 3.40), (0, .04, 3.62), (0, .24, 3.86)], [.31, .35, .46], 18, 3).paint('#ffffff').use('cloth').surface('smooth')


def candle(H, R, seg=14, tiers=6):
    """An upright spray: florets in tiers that grow smaller, each tier a soft swelling with lobes."""
    z = np.linspace(0, 1, tiers * 5 + 1)
    e = np.minimum(1, z / .10) ** .6 * (1 - z) ** .72 * R * (.90 + .26 * np.abs(np.sin(pi * z * tiers)) ** .8)
    g = lathe([(max(r, 0) if 0 < i < len(z) - 1 else 0, q * H) for i, (r, q) in enumerate(zip(e, z))], seg, 1, 180)
    a = np.arctan2(g.v[:, 1], g.v[:, 0])
    k = np.floor(g.v[:, 2] / H * tiers)
    g.v[:, :2] *= (1 + .09 * np.cos(a * 5 + k * pi))[:, None]
    g.p0 = g.v.copy()
    return g


def candleart(H):
    def fn(t):
        q = t.z / H
        a = np.arctan2(t.y, t.x)
        k = np.floor(q * 6)
        t.paint(t.ramp(q, [(0, '#c98a2a'), (.4, '#f3dc9a'), (1, '#fff6d8')])).paint(G2, 1 - smoothstep(q, .02, .07))
        v = np.abs((q * 6) % 1 - .02)
        t.shade(.55, 1 - smoothstep(np.minimum(v, 1 - v), .0, .16), '#7a3a0c')
        c = np.angle(np.exp(1j * (a * 5 + k * pi))) / 5                      # one floret on every lobe: a yellow and red eye, petals round it
        x, z = c * np.hypot(t.x, t.y), ((q * 6) % 1 - .48) * H / 6
        r_, b_ = np.hypot(x, z) / (H / 6), np.arctan2(x, z)
        t.shade(.38, smoothstep(np.abs(((b_ * 5 / (2 * pi)) % 1) - .5), .36, .5) * (r_ > .16) * (r_ < .48), '#a85a1a')
        t.paint('#b0480c', 1 - smoothstep(r_, .17, .22)).paint('#ffcf3a', 1 - smoothstep(r_, .09, .13)).raise_(.012, 1 - smoothstep(r_, .1, .5))
    return fn


CAN = []
for i, (x, y, H) in enumerate(((.74, .30, .50), (-.74, .30, .50), (.46, .84, .46), (-.46, .84, .46), (0, 1.06, .42))):
    p, n_ = csk.hit((x, y, 9), (0, 0, -1))
    d = unit(UP + n_ * .35)
    b = m.bone(f'can{i}', p - d * .05, p + d * .2, 'crown')
    CAN.append(b)
    g = candle(H, .135)
    m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(candleart(H)).aim(p - d * .04, d), b)
A.ready_can = {f'*{b}': (1, 1, 1) for b in CAN}


# ---- the big leaves: seven fingers
def fingers(L, n=7, sp=.60):
    pk = [(k - n // 2) * sp for k in range(n)]

    def f(a):
        r = np.full(np.shape(a), .10 * L)
        for b in pk:
            l = L * (1 - .10 * abs(b) / sp)
            d = np.abs(np.angle(np.exp(1j * (a - b))))
            # the outline of a finger seen from the stalk: the angle it covers at a distance
            x = np.linspace(.12, 1, 90)
            w = np.sin(pi * x ** 1.5) ** .8 * .150 * L + .004
            an = np.arctan2(w, x * l)
            far = np.interp(d, np.maximum.accumulate(an[::-1]), (np.hypot(x * l, w))[::-1], right=0)
            r = np.maximum(r, far)
        return r
    return f, pk


def fingerart(L, pk):
    def fn(t):
        a, r = np.arctan2(t.x, t.z), np.hypot(t.x, t.z)
        dd = np.stack([np.abs(np.angle(np.exp(1j * (a - b)))) for b in pk])
        da = dd.min(0)
        al, ac = r * np.cos(da) / L, r * np.sin(da)
        up = t.soft(t.y, .05)
        t.paint(t.ramp(al, [(0, K0), (.35, K1), (.75, K2), (1.05, K3)]))
        ph = np.abs(((al * 11 - ac / L * 13) % 1) - .5)
        t.shade(.42, smoothstep(ph, .30, .5), G0).light(.14, smoothstep(-ph, -.18, 0) * up, '#efffb0').raise_(.007, 1 - smoothstep(ph, .2, .5))
        v = np.maximum(t.soft(.012 * np.clip(1.3 - al, .3, 1) - ac, .003), smoothstep(ph, .46, .5) * .55)
        t.paint(PALE2, v * .9)
        t.paint(TRIM, (1 - up) * .8)
        w = np.sin(pi * np.clip(al, 0.001, 1) ** 1.5) ** .8 * .150 * L
        t.shade(.4, t.soft(.018 - (w - ac), .008) * (al > .2) * (al < .96), G0)
    return fn


def bigleaf(L, path, nrm, bones, seg=98, rings=4, **k):
    o, pk = fingers(L)
    m.add(disc(o, path, nrm, rings, seg, .030, **({'cup': -.5} | k)).use('cloth').brush(fingerart(L, pk)), bones=bones, power=3)


for q, n in ((1, '.L'), (-1, '.R')):
    p = A_(q * .52, .02, 2.98)
    P = [p, p + A_(q * .30, -.02, .10), p + A_(q * .66, -.04, -.02), p + A_(q * .92, -.05, -.34)]
    c = [m.bone(f'slv{k}{n}', a, b, par) for k, a, b, par in ((1, P[0], P[2], 'arm1' + n), (2, P[2], P[3], f'slv1{n}'))]
    bigleaf(.96, P, UP + A_(q * .3, 0, 0), c, cup=-.55)
    A.follow(c, .3, 3, 2, 'y', phase=1)
for i, (x, z, L) in enumerate(((0, 2.92, 1.30),)):
    P = [A_(x, .40, z), A_(x, .66, z - .02), A_(x, .84, z - .55), A_(x, .92, z - 1.20)]
    c = m.chain(f'back{i}_', [P[0], (P[1] + P[2]) / 2, P[3]], 'chest')
    bigleaf(L, P, (0, .7, .7), c, cup=-.45)
    A.follow(c, .4, 3, 2, 'x')
for i, a in enumerate((74, -74, 128, -128, 180)):                       # and some that hang out of the crown
    r_ = A_(sin(math.radians(a)), -cos(math.radians(a)), 0)
    p = CC + r_ * [.98, .82, 1] - UP * .10
    b = m.bone(f'hang{i}', p, p + r_ * .3 - UP * .2, 'crown')
    A.follow([b], .5, 3, 3, 'x', phase=i)
    bigleaf(.66, [p, p + r_ * .22 + UP * .03, p + r_ * .40 - UP * .20, p + r_ * .46 - UP * .50], UP + r_, [b], seg=84, rings=3, cup=-.6)
m.add(wood.brush(barkart), bones=['head', 'crown'], power=6)

# ---- effects: roots that run under the ground and break out one after another, and the great candle at the end
HITP = A_(0, -6.0, .0)
ROOT = []


def rootfx(t):
    fib = t.noise(.06, 3, 2, on=None, stretch=(1, 1, 8))
    t.paint(t.ramp(t.wz, [(0, B0), (.3, B1), (.7, B2)])).shade(.4, smoothstep(fib, .1, .7), B0)
    mo = t.n[:, 2] + t.noise(.2, 8, 1) * .3
    t.paint(G1, t.soft((mo - .5) * .1, .006))


for i in range(6):
    y = -1.7 - .72 * i
    s = 1 if i % 2 else -1
    o = A_(s * .14, y, 0)
    b = fxbone(m, f'fx_root{i}', o)
    g = tube([o + A_(-s * .30, .52, -.12), o + A_(-s * .12, .25, .26), o + A_(s * .10, -.10, .34 + .05 * i), o + A_(s * .22, -.45, .02), o + A_(s * .25, -.60, -.15)], [.05, .11, .125, .09, .04], 12, 5)
    m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(rootfx), b)
    ROOT.append(b)
fxbone(m, 'fx_spear', HITP)
H = 2.5
g = candle(H, .52, 20)
m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(lambda t: (candleart(H)(t), t.paint(t.ramp(t.z, [(0, G1), (.4, G2)]), t.soft(.16 - t.z, .03)))).move(*HITP), 'fx_spear')
for i in range(5):
    a = 2 * pi * i / 5
    d = A_(sin(a), -cos(a), 0)
    b = fxbone(m, f'fx_base{i}', HITP + d * .1)
    p = HITP + d * .12
    o, pk = fingers(.95)
    m.add(disc(o, [p, p + d * .4 + UP * .30, p + d * .92 + UP * .22], UP - d * .3, 2, 70, .02, cup=.4).use('cloth').brush(fingerart(.95, pk)), b)
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.5, .28, '#fff3c4', LIT, .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_wall', (0, 0, .04)); m.add(fxring(1.9, .22, '#fff3c4', LIT, .75).move(0, 0, .04), 'fx_wall')
PET = petals_fx(m, 'pet', HITP + UP * 1.6, 12, .26, .14, petalart(.26, .14, ('#c8781a', '#ffe09a', '#fff6d8'), lines=5), 'petal')
WALL = []
for i in range(7):                                                          # the living wall: roots that rise and bend inwards
    a = 2 * pi * (i + .5) / 7
    d = A_(sin(a), -cos(a), 0)
    o = d * 1.45
    b = fxbone(m, f'fx_wall{i}', o)
    t_ = A_(cos(a), sin(a), 0)
    h = 1.9 + .3 * (i % 2)
    g = tube([o - UP * .1, o + d * .16 + UP * h * .35, o + d * .06 + t_ * .12 + UP * h * .70, o - d * .32 + t_ * .20 + UP * h], [.17, .14, .10, .01], 12, 5)
    m.add(g.paint('#ffffff').use('cloth').surface('smooth').brush(rootfx), b)
    p = o + d * .16 + UP * h * .45
    f_, pk = fingers(.52)
    m.add(disc(f_, [p, p + d * .22 + UP * .14, p + d * .50], UP - d * .2, 1, 56, .018, cup=.4).use('cloth').brush(fingerart(.52, pk)), b)
    WALL.append(b)

# ---- moves
CO = lambda k: {f'*{b}': (v := max(.05, min(1.15, k - .08 * (i % 3) * (k < 1))), v, v) for i, b in enumerate(CAN)}
A.ready = {'@hips': (0, 0, -.08), 'hips': (2, 0, -9), 'chest': (4, 0, -6), 'neck': (-2, 0, 4), 'head': (-5, 0, 9), 'crown': (0, 0, 0), 'hand.L': (1.42, -.56, 1.50), 'hand.R': (-1.50, -.32, 1.38), 'pole.L': (1, .6, 0), 'pole.R': (-1, .6, 0),
           'foot.L': (.54, -.26, .24), 'foot.R': (-.58, .24, .24), 'sole.L': (0, 0, 12), 'sole.R': (0, 0, -30), 'knee.L': (.5, -1, 0), 'knee.R': (-.8, -1, 0), '*heart': (1, 1, 1)} | CO(1.)
A.play('idle', 108, {27: {'*heart': (1.06, 1.06, 1.06), 'crown': (0, 1.5, 0)}, 54: {'@hips': (.02, 0, -.11), 'chest': (1, 0, -4), 'head': (-8, 1, 5), 'hand.L': (1.44, -.56, 1.55), 'hand.R': (-1.52, -.32, 1.43), '%husk': (-.12, 0, 0)}, 81: {'*heart': (1.06, 1.06, 1.06), 'crown': (0, -1.5, 0)}}, loop=True, blink=(36, 86), step=4)
HIT = 44
lift = {'@hips': (0, .22, .02), 'hips': (-8, 0, 0), 'chest': (-14, 0, 0), 'neck': (-4, 0, 0), 'head': (-6, 0, 0), 'hand.L': (.95, -.10, 3.30), 'hand.R': (-.95, -.06, 3.26), 'pole.L': (1, .5, 0), 'pole.R': (-1, .5, 0), '%husk': (-.35, 0, 0), '*heart': (1.15, 1.15, 1.15)}
plant = {'@hips': (0, -.35, -.40), 'hips': (24, 0, 0), 'chest': (30, 0, 0), 'neck': (-14, 0, 0), 'head': (-20, 0, 0), 'crown': (-6, 0, 0), 'hand.L': (.62, -1.46, .62), 'hand.R': (-.62, -1.46, .62), 'pole.L': (1, 0, .4), 'pole.R': (-1, 0, .4), 'foot.L': (.60, -.50, .24), 'foot.R': (-.60, .16, .24)}
K = {}
for i, b in enumerate(ROOT):
    f0 = 25 + i * 3
    show(K, b, (f0, .1, (0, 0, -.2)), (f0 + 4, 1.12), (f0 + 7, 1.0), (62 + i, 1.0), (70 + i, .3, (0, 0, -.4)))
show(K, 'fx_spear', (HIT - 4, (.4, .05, .4)), (HIT + 2, (1.05, 1.12, 1.05)), (HIT + 6, 1.0), (HIT + 24, 1.0, (0, 0, 0), (0, 0, 20)), (HIT + 33, (.4, .05, .4), (0, 0, -.2), (0, 0, 40)))
for i in range(5):
    show(K, f'fx_base{i}', (HIT - 3 + i % 3, .1), (HIT + 5 + i % 3, 1.1), (HIT + 23, 1.0), (HIT + 32, .05, (0, 0, -.1)))
show(K, 'fx_ring', (HIT - 2, .2), (HIT + 6, 1.0), (HIT + 16, 1.35), (HIT + 22, .02))
fly(K, PET, HIT + 2, HIT + 34, far=1.5, fall=1.6)
A.play('attack', 92, {14: lift, 19: lift, 26: plant, 58: plant | {'@hips': (0, -.35, -.36)}, 74: {'@hips': (0, -.05, -.02), 'foot.L': (.55, -.34, .34)}}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.24), 'hips': (6, 0, 0), 'chest': (16, 0, 0), 'neck': (4, 0, 0), 'head': (12, 0, 0), 'hand.L': (.36, -.98, 2.20), 'hand.R': (-.38, -.96, 2.10), 'pole.L': (1, -.2, -.4), 'pole.R': (-1, -.2, -.4), '%husk': (1, 0, 0), '*heart': (.85, .85, .85)} | CO(.55)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 7 // 2
    show(K, b, (4 + q, (.5, .05, .5)), (14 + q, (1.05, 1.1, 1.05)), (19 + q, 1.0), (52 + q, 1.0), (61 + q, (.4, .05, .4), (0, 0, -.2)))
show(K, 'fx_wall', (8, .4), (18, 1.0), (32, .94), (52, 1.0), (61, .02))
A.play('defend', 74, {14: g_, 23: g_ | {'@hips': (0, .26, -.28)}, 52: g_}, guard=(14, 53), fxkeys=K)
K = {}
for i, b in enumerate(WALL):
    q = (i * 3) % 7 // 2
    show(K, b, (0 + q, (.5, .1, .5)), (12 + q, (1.05, .9, 1.05)), (28 + q, 1.0), (40 + q, (.5, .1, .5), (0, 0, -.2)))
show(K, 'fx_wall', (26, .3), (36, 1.0), (47, 1.2), (52, .02))
bud = {'*root': .46, 'root': (0, 0, -60), '@hips': (0, 0, -.60), 'hips': (6, 0, 0), 'chest': (24, 0, 0), 'neck': (8, 0, 0), 'head': (20, 0, 0), '*crown': (.55, .55, .55), 'hand.L': (.46, -.86, 1.30), 'hand.R': (-.46, -.86, 1.24), 'pole.L': (1, 0, -.2), 'pole.R': (-1, 0, -.2), '%husk': (1, 0, 0)} | CO(.05)
A.ready |= {'*crown': (1, 1, 1)}
A.play('summon', 78, {0: bud, 9: bud | {'*root': .52}, 30: bud | {'*root': 1.02, 'root': (0, 0, 4), '@hips': (0, 0, -.48), '*crown': (.62, .62, .62)}, 46: {'*root': 1., 'root': (0, 0, 0), '@hips': (0, 0, .0), 'chest': (-12, 0, 0), 'head': (-10, 0, 0), '*crown': (1.07, 1.07, 1.07), 'hand.L': (1.60, -.16, 2.60), 'hand.R': (-1.60, -.12, 2.60), 'pole.L': (.4, .5, -1), 'pole.R': (-.4, .5, -1), '%husk': (.8, 0, 0)} | CO(.12),
                      57: {'*root': 1., 'chest': (-8, 0, 0), 'head': (-8, 0, 0), 'hand.L': (1.56, -.20, 2.46), 'hand.R': (-1.56, -.16, 2.46), 'pole.L': (.4, .5, -1), 'pole.R': (-.4, .5, -1), '%husk': (-.3, 0, 0), '*heart': (1.15, 1.15, 1.15)} | CO(1.12), 78: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.budget = 70000
    m.finish(soft=0, card=dict(clip='idle', frame=54, yaw=28, pitch=-8, zoom=1.06, fov=42), ao_tint='#0c1a16', ao=.5)
