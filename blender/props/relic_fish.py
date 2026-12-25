"""relic_fish, Endless Tide: the sharks strike and the wave takes them home. A shark breaks out of a wave that stands round it like a hand; in the water under it is the one light.
idle: it hangs in its leap and sways; work: it strikes, the wave closes over it, it comes back; rise: the wave wells up out of the card and throws it out."""
from deep import *
from shark import CORAL, IVORY, MILK, Hull, Shark, coat, finish_fin, palette, pchip

palette('#1d57a4', '#0b2450', '#66a8dc')


class Relic(Prop, Shark):
    def __init__(s, *a, **k):
        Shark.__init__(s, *a, **k)

    def _weights(s, g):
        return Shark._weights(s, g)


hull = Hull([(-.86, 0, .065, .055, .045, 2), (-.70, 0, .125, .115, .095, 2.1), (-.44, 0, .175, .170, .150, 2.1), (-.12, 0, .180, .180, .160, 2), (.22, 0, .130, .145, .115, 2), (.56, 0, .070, .085, .065, 2), (.90, 0, .035, .045, .035, 2)], nose=.15)
p = Relic('relic_fish', 'Endless Tide', hull, [-.42, -.18, .08, .48, .90], jaw=dict(y0=-.755, y1=-.46, w=.135, fade=.6))
p.body(coat(line=lambda y: -.10 + .06 * np.sin(y * 9), wobble=.10, every=.12, water=0, soft=.05, gill=dict(y=-.34, step=.040, low=-.40, high=.36, width=.016), nose=(-.79, -.25, .03)),
       fine=.060, coarse=.085, cols=24, up=.06, down=.04, inset=.012, chin=.04)
p.teeth((5, 5), (.066, .058), wide=.75, thick=.42, hook=.35, lean=.25)
for side in (1, -1):         # at this size an eye is one dark drop with a spark of coral
    P, n = hull.at(-.60, .34, side)
    p.add(ball((.034, .034, .016), 10, 6).aim(P + n * .002, n, (0, 0, 1)).use('gem').surface('smooth').paint('#04102a').brush(lambda t: t.paint(CORAL, t.soft(.017 - np.hypot(t.x, t.y - .004), .003))), 'head')
fin_ = lambda **k: finish_fin(tip=CORAL, tip_at=.80, **k)
kw = dict(chord=7, res=2)
p.fin('pec', [(.12, -.26, -.07), (.30, -.12, -.13), (.47, .14, -.16)], [(.12, -.02, -.07), (.26, .06, -.12), (.46, .18, -.16)], .040, fin_(under=MILK), mirror=True, **kw)
p.fin('dors', [(0, -.14, .15), (0, .02, .34), (0, .17, .46)], [(0, .14, .13), (0, .12, .28), (0, .20, .45)], .045, fin_(), **kw)
p.fin('fluke', [(0, 1.10, -.24), (0, .92, -.10), (0, .82, .01), (0, .94, .12), (0, 1.10, .26)], [(0, 1.14, -.23), (0, 1.03, -.08), (0, .99, .02), (0, 1.05, .12), (0, 1.13, .25)], .045, fin_(both_ends=True), both_ends=True, spread=.45, **kw)

# ---- the wave: a ring of water, low on the side to which the shark leaps, high behind its tail, where it curls over
HIGH_AT, NA = math.radians(168), 48
p.bone('wave', (0, 0, 0), (0, 0, .3), 'root')
p.bone('light', (0, 0, .02), (0, 0, .3), 'root')


def wall(a):
    """The cross-section at the angle a: from the foot outside over the crest to the water inside."""
    q = (.5 + .5 * math.cos(a - HIGH_AT)) ** 1.5
    claw = (1 - abs(math.sin(4 * a + .4))) ** 1.3                                       # eight fingers of foam that reach up and inward
    h = .13 + .50 * q + (.05 + .13 * q) * claw
    r = .55 + .04 * math.sin(3 * a + 1)
    c = .07 + .15 * q + (.05 + .10 * q) * claw
    return [(r + .15, 0), (r + .10, .12 * h), (r + .045, .42 * h), (r + .01, .74 * h), (r - .35 * c, .98 * h), (r - .75 * c, 1.0 * h), (r - c, .86 * h),
            (r - .70 * c, .80 * h), (r - .10 - .04 * q, .50 * h), (r - .15, .20 * h + .02), (r - .27, .06), (.15, .045)]


V, O = [], []
for i in range(NA):
    a = 2 * math.pi * i / NA
    prof = wall(a)
    for j, (r, z) in enumerate(prof):
        V.append((r * math.cos(a), r * math.sin(a), z))
        O.append((a, j / (len(prof) - 1), z))
ns = len(prof)
F = [(i * ns + j, ((i + 1) % NA) * ns + j, ((i + 1) % NA) * ns + j + 1, i * ns + j + 1) for i in range(NA) for j in range(ns - 1)]
g = Geo(np.array(V), F, sharp=180)
if g.normals()[2] @ (g.v[2] * A(1, 1, 0)) < 0:
    g.f = [f[::-1] for f in g.f]
g.p0 = np.array(O)


def sea(t):
    """Dark at the foot, clear blue towards the crest, a broad edge of foam with fingers; inside it is lit from below."""
    a, k = np.arctan2(t.wy, t.wx), t.y
    top = 6 / 11
    out = k < top
    t.paint(t.ramp(k, [(0, '#0a2246'), (.16, '#12407a'), (.34, '#2a78b8'), (.46, '#7cc0e4'), (.54, '#e8f8fe'), (.60, '#4fa4d4'), (.72, '#1c6098'), (.86, '#1a6ca4'), (1, '#6fd0f4')]))
    w = np.sin(a * 16 + 5 * k + 1.0 * np.sin(a * 3))                          # the water is drawn up in long bands
    t.shade(.42, smoothstep(-w, .25, .9) * smoothstep(np.abs(k - top), .05, .16), '#071a3a').light(.40, np.exp(-((w - .72) / .13) ** 2) * smoothstep(k, .06, .3), '#d4f0fc')
    foam = smoothstep(k + .06 * np.cos(8 * a + .8) + .03 * np.sin(a * 23 + 1), .37, .40) * smoothstep(-k, -.66, -.62)
    t.paint('#f6fcff', foam).shade(.25, foam * smoothstep(np.sin(a * 17 + 2), .2, .9), '#7cb4d8')


p.add(g.use('skin').surface('smooth').paint('#2a78b8').brush(sea), 'wave')


def glow(t):
    r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(r, [(0, '#f0fdff'), (.10, '#a4ecff'), (.24, '#3fb4ea'), (.34, '#1a6cb0')])).light(.5, smoothstep(np.sin(3 * a + 9 * np.log(np.maximum(r, .03))), .3, .9), '#e8fbff')


p.add(lathe([(.36, .052), (.24, .070), (.10, .082), (0, .085)], 24, 1, sharp=180).paint('#a4ecff').use('glow:#8fe4ff').brush(glow), 'light')

Z = (0, 0, 0)


def leap(turn=0., pitch=0., at=(0, 0, 0), jaw=0., arch=0., size=1., sway=0., wave=1., wide=1., roll=0., light=1.):
    """The shark hangs in its leap to the right, seen from the side by both players."""
    return {'body': dict(rot=(-55 + pitch, 14 + roll, 72 + turn), loc=(.10 + at[0], -.02 + at[1], .58 + at[2]), scale=max(size, 1e-4) * .97),
            'chest': dict(rot=(8 + arch, 0, sway * .5)), 'neck': dict(rot=(9 + arch, 0, sway * .5)), 'head': dict(rot=(3 + arch, 0, sway * .5)), 'jaw': dict(rot=(30 + jaw, 0, 0)),
            'tail1': dict(rot=(-22 - arch, 0, -sway)), 'tail2': dict(rot=(-30 - arch, 0, -sway * 1.6)),
            'wave': dict(scale=(wide, max(wave, 1e-3), wide)), 'light': dict(scale=max(light, 1e-4))}          # a bone's own y is its length: here the height


K = {}
for f in range(0, 121, 4):
    q = 2 * math.pi * f / 120
    k = leap(at=(0, 0, .03 * math.sin(q)), sway=5 * math.sin(q), jaw=3 * math.sin(q + 1), roll=4 * math.sin(q + .5), wave=1 + .05 * math.sin(q + 2), light=1 + .05 * math.sin(q))
    k['wave']['rot'] = (0, 0, 5 * math.sin(q + .8))
    K[f] = k
p.clip('idle', 120, K, loop=True)
start = K[0]


def meet(k, w):
    """Blend towards the first frame of the idle, so that the clips join."""
    out = {}
    for b in start:
        out[b] = {}
        for n in ('rot', 'loc', 'scale'):
            d = {'rot': Z, 'loc': Z, 'scale': 1.}[n]
            a, c = k.get(b, {}).get(n, d), start[b].get(n, d)
            if np.isscalar(a) and np.isscalar(c):
                out[b][n] = a * (1 - w) + c * w
            else:
                a, c = np.broadcast_to(np.asarray(a, float), 3), np.broadcast_to(np.asarray(c, float), 3)
                out[b][n] = tuple(a * (1 - w) + c * w)
    return out


p.clip('rise', 18, {f: meet(leap(at=(key(f, (0, -.10), (7, -.12), (14, .03), (18, 0)), 0, key(f, (0, -.95), (6, -.90), (13, .08), (18, 0))), pitch=key(f, (0, -26), (7, -24), (14, 6), (18, 0)), jaw=key(f, (0, -26), (8, -24), (13, 14), (18, 0)),
                                 size=key(f, (0, .02), (5, .45), (12, 1.03), (18, 1)), wave=key(f, (0, .01), (7, 1.35), (13, .90), (18, 1)), wide=key(f, (0, .30), (7, 1.05), (12, 1), (18, 1)), light=key(f, (0, .2), (7, 1.25), (18, 1))), key(f, (0, 0), (13, 0), (18, 1))) for f in range(19)})
p.clip('work', 24, {f: meet(leap(at=(key(f, (0, 0), (4, -.10), (9, .04), (12, .02), (16, -.08), (18, -.08), (24, 0)), 0, key(f, (0, 0), (4, -.14), (9, .12), (12, -.04), (16, -.98), (18, -.98), (24, 0))),
                                 pitch=key(f, (0, 0), (4, -10), (9, 34), (12, 30), (16, 10), (18, -20), (24, 0)), arch=key(f, (0, 0), (4, -5), (9, 5), (13, 9), (18, 0), (24, 0)), jaw=key(f, (0, 0), (4, 6), (7, 16), (9, -30), (17, -30), (24, 0)),
                                 size=key(f, (0, 1), (12, 1), (16, .55), (18, .55), (24, 1)), wave=key(f, (0, 1), (5, .85), (10, 1.0), (15, 1.42), (18, 1.25), (24, 1)), wide=key(f, (0, 1), (10, 1.02), (15, .84), (18, .94), (24, 1)),
                                 light=key(f, (0, 1), (9, 1.3), (16, 1.5), (24, 1))), max(key(f, (0, 1), (3, 0), (24, 0)), key(f, (0, 0), (20, 0), (24, 1)))) for f in range(25)}, hit=9)

if __name__ == '__main__':
    p.done(512, [('rise', .33), ('idle', 0.), ('work', .30), ('work', .44)], (90, 118 / 420), (0, 0, .55), 1.05, ao_dist=.2, box=.72)
