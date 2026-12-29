"""Mantamelt: a manta ray, whole and real, baked to a dark crust. It glides on the heat of the ovens, and molten cheese runs from the trailing edge of its wings."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from kitchen import *

m = Monster('mantamelt', 'Mantamelt, the Molten Glide', deck='Kitchen', role='recipe', needs=['loafric', 'emmentail'], attribute='WIND', type='Beast', level=5,
            atk=2200, defense=1700, accent='#ff8a1e', range='melee', reach=3.6,
            lore='It rises when the edges turn gold and not one breath sooner. Whoever stands under it is warm for the last time.')
Z0, SPAN, LIFT = 1.45, 2.05, .78
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .1, Z0), (0, .1, Z0 + .3), 'root')
m.bone('body', (0, .45, Z0), (0, -.55, Z0), 'hips')
lift = lambda x: LIFT * (np.abs(x) / SPAN) ** 1.75
WX = [.40, .95, 1.50, SPAN]
lead = lambda x: np.interp(np.abs(x), [0, .25, .45, .8, 1.2, 1.6, 1.9, SPAN], [-.98, -.95, -.78, -.52, -.22, .16, .52, .78])      # the leading edge, swept, its tip drawn back
trail = lambda x: np.interp(np.abs(x), [0, .20, .45, .8, 1.2, 1.6, 1.9, SPAN], [.92, .88, .66, .46, .42, .54, .70, .80])
mid = lambda x: (lead(x) + trail(x)) / 2
m.chain('wing', [(x, float(mid(x)), Z0 + float(lift(x))) for x in WX], 'body', '.L')
m.bone('lobe.L', (.27, -.92, Z0 - .02), (.36, -1.38, Z0 - .06), 'body')
m.chain('tail', [(0, .86, Z0), (0, 1.30, Z0 + .03), (0, 1.80, Z0 + .10), (0, 2.35, Z0 + .22), (0, 2.95, Z0 + .42)], 'body')
m.mirror_bones()
WB = ['wing1', 'wing2', 'wing3']
m.bone('fx_burst', (0, -3.0, .8), (0, -3.0, 1.2), 'root')
m.bone('fx_shock', (0, -3.0, .02), (0, -3.0, .3), 'root')
m.bone('fx_ward', (0, 0, .02), (0, 0, .4), 'root')
smooth = lambda f, x, h=.10: (f(x - h) + 2 * f(x) + f(x + h)) / 4                # rounds the corners of the outline

# ---- the body: one skin from wing tip to wing tip
NX, NY = 72, 17
xs = SPAN * np.sin(np.linspace(-np.pi / 2, np.pi / 2, NX + 1)) * .55 + SPAN * np.linspace(-1, 1, NX + 1) * .45
v = []
for sg in (1, -1):
    for x in xs:
        a, b = float(smooth(lead, x)), float(smooth(trail, x))
        th = .030 + .245 * math.exp(-(x / .42) ** 2) + .060 * math.exp(-(x / 1.0) ** 2)
        for j in range(NY + 1):
            u = .5 - .5 * math.cos(math.pi * j / NY)
            f = (u ** .55) * (1 - u) ** .80 * 1.75 * (1 + .25 * (1 - u))
            z = sg * th * f * (1.0 if sg > 0 else .74)
            z += -.05 * math.exp(-(x / .3) ** 2) * (1 - u) ** 2
            v.append((x, a + (b - a) * u, Z0 + float(lift(x)) + z))
n1, K = (NX + 1) * (NY + 1), NY + 1
f = [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(NX) for j in range(NY)]
f = [q[::-1] for q in f] + [tuple(k + n1 for k in q) for q in f]
bd = Geo(v, f, sharp=180)
if bd.normals()[(NX // 2) * K + 8][2] < 0:
    bd.f = [q[::-1] for q in bd.f]
for i in range(NX + 1):                                                           # the rims are one line
    for j in (0, NY):
        p = (bd.v[i * K + j] + bd.v[n1 + i * K + j]) / 2
        bd.v[i * K + j] = p + (0, 0, .004)
        bd.v[n1 + i * K + j] = p - (0, 0, .004)
bd.p0 = np.column_stack([bd.v[:, 0], bd.v[:, 1], np.concatenate([np.ones(n1), -np.ones(n1)])])


def back(t):
    x, y = np.abs(t.x), t.y
    top = smoothstep(t.z, -.2, .2)
    v = t.noise(.5, 3, 3)
    sp = x / SPAN
    t.paint(t.ramp(v * .35 + sp * .5, [(-.3, '#2a100a'), (.05, '#3a170b'), (.35, '#5c2812'), (.65, '#8a451a')]))
    # crust burst along lines that run from the shoulders to the wing tip, as muscles run under the skin
    a, b = lead(x), trail(x)
    u = np.clip((y - a) / np.maximum(b - a, .05), 0, 1)
    n_ = 6
    w = u * n_ + .22 * np.sin(x * 3.1) + t.noise(.30, 6, 2) * .22
    k = np.abs(w % 1 - .5) * (b - a) / n_
    on = smoothstep(x, .34, .60) * smoothstep(SPAN - x, .05, .5) * smoothstep(u, .06, .16) * smoothstep(u, .97, .88)
    ln = t.soft(.027 * (1.1 - sp * .5) - k, .008) * on
    t.light(.22, smoothstep(k, .06, .015) * on * (1 - ln), '#ffb060').raise_(.014, smoothstep(k, .02, .07) * on)
    t.paint('#160706', t.soft(.044 * (1.1 - sp * .5) - k, .010) * on).raise_(-.016, ln)
    hot = smoothstep(t.noise(.6, 9, 2), -.6, .1)
    t.paint('#ff7a14', ln * hot).paint('#ffd070', t.soft(.012 - k, .006) * on * hot)
    # the pale shoulder marks of a real manta, here two fields of gold crust
    sh = t.soft(.17 - np.hypot((x - .50) * .62, (y + .46 + .42 * (x - .5)) * 1.55) + t.noise(.14, 4, 2) * .035, .03)
    t.paint('#d98f3e', sh * .85).paint('#f0bd6c', sh * smoothstep(t.noise(.14, 5, 2), .0, .7) * .6)
    c, r, i_ = t.cells(.15, 5, jitter=.95)
    mz = smoothstep(.42 - x, 0, .14)                                              # along the spine the crust broke into small plates
    t.shade(.5, t.soft(.10 - r, .05) * mz, '#100504').raise_(.008, smoothstep(c, .7, .2) * mz)
    t.light(.16, smoothstep(c, .4, .1) * mz, '#ffb060')
    e = smoothstep(u, .90, 1.)
    t.paint('#b8692a', e * .7)
    t.light(.25, t.soft(.030 - (y - a), .015), '#e0904a')
    # below: pale crumb, five gill slits on each side with fire behind them, the wide mouth of a filter feeder
    lo = 1 - top
    t.paint(t.ramp(v * .3 + sp, [(-.1, '#f0d29a'), (.35, '#e0b270'), (.7, '#a8622a'), (1, '#6e3414')]), lo)
    p_, _ = t.spots(.15, .014, 7, vary=.8, jitter=.95)
    t.shade(.5, p_ * lo * smoothstep(1.2 - x, 0, .4), '#a8622a').raise_(-.006, p_ * lo)
    for i in range(5):
        yy = -.50 + .125 * i
        d = y - yy - (x - .24) ** 2 * 1.2
        g = t.soft(.020 - np.abs(d), .006) * t.soft(.115 - np.abs(x - .25 + .012 * i), .02) * lo
        t.paint('#3a120a', t.soft(.034 - np.abs(d), .010) * t.soft(.135 - np.abs(x - .25 + .012 * i), .02) * lo)
        t.paint('#ff7a14', g).paint('#ffd070', g * t.soft(.008 - np.abs(d), .005)).raise_(-.012, g)
    mo = t.soft(.030 - np.abs(y + .90 - .10 * x ** 2 * 4), .010) * t.soft(.21 - x, .02) * lo
    t.paint('#1c0806', mo)
    t.shade(.45, t.hollow, '#1c0806')


ALL = ['body'] + [b + s for b in WB for s in ('.L', '.R')]
m.add(satin(bd, back), bones=ALL, power=5)

# ---- the lobes before the head, rolled like blades
lb = tube([(.20, -.80, Z0 - .01), (.275, -.96, Z0 - .01), (.345, -1.16, Z0 - .03), (.335, -1.36, Z0 - .07), (.255, -1.50, Z0 - .10)], [(.050, .085), (.042, .105), (.030, .110), (.022, .080), (0, 0)], 14, 5, sharp=180)


def dark(t):
    t.paint(t.ramp(t.n[:, 2], [(-1, '#d9a45c'), (-.3, '#8a451a'), (.2, '#3a170b'), (1, '#2a100a')]))
    t.light(.2, smoothstep(np.abs(t.n[:, 2]), .5, 0) * smoothstep(-t.wy, .9, 1.4), '#ffb060')
    t.shade(.4, t.hollow, '#1c0806')


m.add(satin(lb, dark), bones=['body', 'lobe.L'], power=6, mirror=True)
# the eye sits on the side of the head, small and dark
for s in (1, -1):
    def eye_p(t, s=s):
        q = t.p / (np.linalg.norm(t.p, axis=1, keepdims=True) + 1e-9)
        a = np.arccos(np.clip(q @ np.array((s * .85, -.45, .28), np.float32), -1, 1))
        t.paint(t.ramp(a, [(0, '#0a0404'), (.36, '#0a0404'), (.42, '#ffb52e'), (.62, '#c85a14'), (.72, '#1c0806'), (2, '#1c0806')]))
    m.add(satin(ball((.075, .15, .058), 16, 10).move(s * .345, -.78, Z0 + .035 + float(lift(.355))), dark), 'body')
    m.add(wet(ball(.040, 16, 10), eye_p).move(s * .392, -.835, Z0 + .040 + float(lift(.4))), 'body')


# ---- the whip of the tail, a small fin at its root
tl = tube([(0, .70, Z0), (0, .92, Z0 + .005), (0, 1.30, Z0 + .03), (0, 1.80, Z0 + .10), (0, 2.35, Z0 + .22), (0, 2.80, Z0 + .37), (0, 3.15, Z0 + .52)], [.085, .070, .050, .038, .028, .017, 0], 12, 5, sharp=180)


def whip_(t):
    dark(t)
    k = (t.z / .115) % 1
    t.shade(.4, t.soft(.10 - np.abs(k - .5), .06), '#0e0504').raise_(-.004, t.soft(.10 - np.abs(k - .5), .06))
    h = smoothstep(t.wy, 2.2, 3.0)
    t.paint('#ff7a14', h * .8).paint('#ffd070', smoothstep(t.wy, 2.8, 3.1))


m.add(satin(tl, whip_), bones=['tail1', 'tail2', 'tail3', 'tail4'], power=5)
fn = extrude([(0, 0), (.24, .02), (.30, .20), (.20, .15), (.08, .09)], .03, 0, 3).rot(0, 0, 90).move(0, .74, Z0 + .055)
m.add(satin(fn, dark), 'body')

# ---- the cheese: a sheet under the rim that runs off the trailing edge
n, k = 150, 7
rs = np.random.RandomState(6)
c = np.sort(rs.uniform(-1.86, 1.86, 17))
ln_, wd = rs.uniform(.10, .46, 17), rs.uniform(.045, .085, 17)
xs2 = np.linspace(-1.96, 1.96, n + 1)
v, ow = [], []
for x in xs2:
    L = .085 + .030 * math.sin(x * 7) + float((ln_ * np.exp(-(np.abs(x - c) / wd) ** 2.6)).max())
    L *= min(1, (1.99 - abs(x)) / .25) * (.45 + .55 * smoothstep(abs(x), .10, .30)) + .02
    y0, z0 = float(smooth(trail, x)), Z0 + float(lift(x))
    for sg in (1, -1):
        for j in range(k + 1):
            u = j / k if sg > 0 else 1 - j / k
            s = -.16 + (L + .16) * u                                              # way over the rim: first along the back, then down
            yy = y0 + min(s, .045) + (.10 * max(s - .045, 0))
            zz = z0 + (.020 - .018 * min(max(s, 0) / .045, 1)) - max(s - .045, 0) * .97 + (.030 * min(1, -s / .06) * .5 if s < 0 else 0)
            tk = .021 * math.sqrt(max(1 - u ** 5, 0)) * (min(1, u / .12 + .15))
            v.append((x, yy + sg * tk * (1 if s > .03 else .2), zz + sg * tk * (0 if s > .05 else 1)))
            ow.append((x, 0, (1 - u) * (L + .16)))
K = 2 * (k + 1)
ch = Geo(v, [(i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j) for i in range(n) for j in range(K)], sharp=180)
if ch.normals()[(n // 3) * K + 1][2] < 0:
    ch.f = [q[::-1] for q in ch.f]
ch.p0 = np.array(ow)
hot_ = lambda t: t.paint('#ffd266', smoothstep(t.z, .10, .01) * .5)
m.add(satin(ch, amber(hot_)), bones=ALL, power=5)

crumbs(m, 'fx_burst', (0, -3.0, .8), 16, 1.25, .10, ('#ffb52a', '#ff8a1e', '#6a3112', '#ffd070'), .8)
shock(m, 'fx_shock', (0, -3.0, .02), 1.15, .09, '#ff9a3a')
cloche(m, 'fx_ward', (0, 0, .02), 2.1)


# ---- moves
def flap(a, b, c_, pose=None):
    """Both wings, from the root to the tip, degrees upwards."""
    return merge({**both('wing1', 0, -a, 0), **both('wing2', 0, -b, 0), **both('wing3', 0, -c_, 0)}, pose or {})


m.stance(flap(4, 2, 0, {'hips': dict(rot=(-6, 7, -10)), 'tail1': (0, 0, 7), 'tail2': (0, 0, 8)}))
W = [dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='z', amp=8, lag=.12)]
m.clip('idle', 90, {0: {}, 18: flap(8, -2, -12, {'hips': dict(loc=(0, 0, -.05), rot=(0, -3, 0))}), 40: flap(6, 9, 10, {'hips': dict(loc=(0, 0, .0), rot=(1, -5, 0)), **both('lobe', 0, 0, 5)}), 64: flap(-14, -4, 8, {'hips': dict(loc=(0, 0, .09), rot=(0, -2, 0))}), 90: {}}, loop=True, wave=W)
m.clip('attack', 68, {
    12: flap(22, 18, 14, {'hips': dict(loc=(0, .5, .85), rot=(-24, -7, 0))}), 17: flap(28, 24, 20, {'hips': dict(loc=(0, .45, 1.0), rot=(-22, -7, 0))}),
    23: flap(10, 18, 26, {'hips': dict(loc=(0, -.9, .30), rot=(32, -7, 4))}), 27: flap(-40, -26, -14, {'hips': dict(loc=(0, -1.95, -.42), rot=(14, -7, 6)), **both('lobe', 0, 0, 16)}),
    35: flap(-30, -26, -22, {'hips': dict(loc=(0, -2.2, -.38), rot=(2, -7, 6))}), 45: flap(20, 2, -10, {'hips': dict(loc=(0, -1.4, .35), rot=(-14, -4, 4))}), 57: flap(-12, 2, 10, {'hips': dict(loc=(0, -.3, .12), rot=(-3, 0, 0))})},
       fx=[dict(bone='fx_burst', start=26, peak=36, hold=38, end=47), dict(bone='fx_shock', start=26, peak=35, hold=36, end=45, scale=1.25)], hit=27, wave=[dict(bones=['tail1', 'tail2', 'tail3', 'tail4'], axis='x', amp=12, lag=.12)])
fold = lambda y, z=0.: flap(30, 26, 24, {'hips': dict(loc=(0, y, z), rot=(-40, -7, 0))})
m.clip('defend', 56, {9: fold(0), 22: fold(.12, .05), 40: fold(.03)}, fx=[dict(bone='fx_ward', start=6, peak=12, hold=40, end=48)], guard=(9, 42), wave=W)
m.clip('summon', 66, {0: flap(34, 30, 24, {'hips': dict(loc=(-1.6, 3.4, 3.6), rot=(26, -30, -24))}), 12: flap(6, 14, 20, {'hips': dict(loc=(-.7, 1.6, .9), rot=(12, -26, -14))}), 22: flap(-26, -14, -4, {'hips': dict(loc=(0, .2, -.45), rot=(-8, -7, 0))}),
                      32: flap(30, 12, -4, {'hips': dict(loc=(0, 0, .42), rot=(-20, -4, 0))}), 42: flap(-18, -4, 8, {'hips': dict(loc=(0, 0, .18), rot=(-6, 0, 0))}), 53: flap(8, 2, -6, {'hips': dict(loc=(0, 0, -.03))})}, wave=W)
G = -Z0 + .16
dn = flap(-19, -17, -14, {'hips': dict(loc=(0, -.05, G), rot=(6, -7, 14)), 'tail1': (-4, 0, 10), 'tail3': (-14, 0, 14), 'tail4': (-14, 0, 14)})
m.clip('defeat', 54, {9: flap(22, 14, 8, {'hips': dict(loc=(0, .10, .22), rot=(-16, 0, 0))}), 23: dn, 26: merge(dn, flap(-12, -14, -16, {'hips': dict(loc=(0, -.05, G + .09))})), 32: dn, 54: dn})

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=28, pitch=30, zoom=1.25, fov=40))
