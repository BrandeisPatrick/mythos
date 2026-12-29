"""Blood of Winter: two dragon prows of carved ice have broken up through the frozen floor and hold one burning heart between their open jaws: life is the price, and the more of it is gone,
the harder the north strikes. work: both bite, the heart flares, red light shoots up through the grooves of their necks.
    /opt/blender-venv/bin/python blender/props/relic_norse.py     -> assets/props/relic_norse.glb, relic_norse_sheet.webp"""
from kit_norse import *
from kit_norse import _stitch

m = prop('relic_norse', 6000); m.size = .93
R0, R1, R2 = '#c4122e', '#ff4a4a', '#ffe0cc'                                 # life
W0, W1, W2, W3 = '#153452', '#3a78a8', '#8fc6e6', '#ecf8ff'                  # carved ice
SIDES = ((1, '.L'), (-1, '.R'))
NK = np.array([(.34, .02, -.22), (.62, .02, .06), (.745, .01, .40), (.655, .0, .74), (.47, 0, .93)])
HC = A(0, 0, .70)
m.bone('heart', HC, HC + UP * .2, 'root'); m.bone('ice', (0, 0, 0), (0, .3, 0), 'root')
for q, n in SIDES:
    s = A(q, 1, 1); m.bone('low' + n, NK[0] * s, NK[2] * s, 'root'); m.bone('neck' + n, NK[2] * s, NK[4] * s, 'low' + n); m.bone('head' + n, NK[4] * s, NK[4] * s + A(-q * .3, 0, -.04), 'neck' + n); m.bone('jaw' + n, NK[4] * s + A(-q * .03, 0, -.05), NK[4] * s + A(-q * .3, 0, -.16), 'head' + n)
RN = [.150, .150, .128, .105, .095]
g = tr(NK, [(a, a * .92) for a in RN], 14, 5, up=(0, 1, 0)); LN = float(g._p0()[:, 2].max())


def neck(t):
    a = np.arctan2(t.x, t.y); z = t.z / LN; r = np.interp(z, np.linspace(0, 1, 5), RN); s = np.abs(np.abs(a) - pi / 2) * r                     # the bands lie on the two sides that look to the players
    t.paint(t.ramp(np.clip(z * .75 + .18 * t.n[:, 2], 0, 1), [(0, W0), (.35, W1), (.75, W2), (1, W3)]))
    y = (np.abs(a) - pi / 2) * r; on = t.soft(r * .62 - np.abs(y)) * smoothstep(z, .26, .32) * smoothstep(z, .97, .93); k = plait(t, t.z, y, r * .56, 2, period=.30, w=.026)
    t.paint('#0f2a48', on); t.paint(R0, on * .55 * smoothstep(z, .9, .2)); t.paint(W3, k.m * on).shade(.7, k.cast * on, W0).shade(.35, k.rim * on, W1)
    for e in (1, -1): t.paint(W3, t.band(y, e * r * .66, .014, .004) * smoothstep(z, .26, .32))
    t.shade(.4, t.hollow, W0)


g = m.add(dens(g.paint('#ffffff').use('stone').tile('lacquer', plain=True).brush(neck), 1.), bones=['low.L', 'neck.L', 'head.L'], power=6, mirror=True)
# ================================================================ the head: the carver's beast, long curled lip, one lappet that rolls back
O = NK[4]; D = lambda f, u, y=0.: O + A(-f, y, u)                            # f forwards (to the heart), u up
hp = [ball((.125, .100, .100), 16, 12).move(*D(.02, .01)), tr([D(.04, .015), D(.17, .0), D(.29, .005), D(.35, .035)], [(.092, .080), (.070, .055), (.058, .044), (.050, .040)], 14)]
t_ = np.linspace(0, 1, 9); b_ = -pi * .5 + t_ * pi * 1.65
hp.append(tr([D(.32, .01)] + [D(.365 + .062 * (1 - .5 * c) * math.cos(b), .085 + .062 * (1 - .5 * c) * math.sin(b)) for c, b in zip(t_, b_)], np.interp(np.linspace(0, 1, 10), [0, 1], [.044, .024]).tolist(), 10, 2))      # the nose rolls up
for y in (1, -1):
    hp += [ball((.075, .026, .024), 10, 7).move(*D(.095, .080, y * .058)), tr([D(-.01, .05, y * .07), D(-.12, .10, y * .11), D(-.24, .20, y * .135), D(-.26, .33, y * .13), D(-.19, .38, y * .12)], [.050, .046, .038, .028, .010], 10, 3)]
skull = fuse(hp, .0135, 3, 1050)


def face(t):
    f, u, y = O[0] - np.abs(t.wx), t.wz - O[2], np.abs(t.wy)
    t.paint(t.ramp(np.clip(.52 + .30 * t.n[:, 2] + u * .8, 0, 1), [(0, W1), (.5, W2), (1, W3)]))
    P_ = Pad(t, f, u, (np.abs(t.n[:, 1]) > .15) * 1.); l = np.maximum(P_.line([(-.02, -.02), (.10, .03), (.22, .02), (.34, .05)], .020, taper=.4), P_.line([(-.02, .06), (-.12, .11), (-.22, .20), (-.24, .31)], .018, taper=.4)); t.paint(W0, l).raise_(-.005, l)
    e = np.hypot((f - .115) / .046, (u - .043) / .023); t.paint('#0b1c30', smoothstep(e, 1.6, 1.15) * (y > .03)).paint(R1, smoothstep(e, 1.0, .8) * (y > .03)).paint(R2, smoothstep(e, .55, .3) * (y > .03))
    t.paint(R0, smoothstep(-t.n[:, 2], .55, .9) * smoothstep(f, .08, .14) * (u < .03) * .85).shade(.4, t.hollow, W0)


def jaw_(t):
    t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, W2), (.5, W1), (.8, R0), (1, R1)]))


m.add(dens(skull.paint('#ffffff').use('stone').tile('lacquer', plain=True).brush(face), 1.3), 'head.L', mirror=True)
m.add(tr([D(.02, -.045), D(.14, -.080), D(.27, -.085), D(.335, -.060)], [(.070, .032), (.052, .026), (.040, .020), (.012, .008)], 10, 3, up=(0, 0, 1)).paint('#ffffff').use('stone').tile('lacquer', plain=True).brush(jaw_), 'jaw.L', mirror=True)
for y in (1, -1):                                                          # fangs, large enough for the table
    for f, l in ((.29, .085), (.20, .055)): m.add(tube([D(f, -.018, y * .040), D(f - .004, -.018 - l * .6, y * .043), D(f + .004, -.018 - l, y * .038)], [.017, .012, .001], 6, 1, sharp=180).paint(W3).use('bone').brush(lambda t: t.paint(W3)), 'head.L', mirror=True)

# ================================================================ the heart: the one place that glows
a = np.linspace(0, 2 * pi, 30, endpoint=False); o = np.stack([16 * np.sin(a) ** 3, 13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)], 1) / 17 * .245
g = plate([tuple(x) for x in o], .05, .125, rings=3, sharp=180); g.v = g.v + HC - A(0, 0, .02)


def heart(t):
    r = np.hypot(t.wx / 1.05, t.wz - HC[2]) / .26; t.paint(t.ramp(r, [(0, R2), (.35, '#ff8a6a'), (.7, R1), (1, R0)])); t.light(.8, smoothstep(np.hypot(t.wx + .085, t.wz - HC[2] - .085) , .055, .02), '#ffffff')


m.add(g.paint('#ffffff').use('glow:#ffffff').brush(heart), 'heart')

# ================================================================ the ice they came through: slabs that stand up, red light in the cleft
rnd = np.random.default_rng(9)
for i in range(10):
    b = 2 * pi * i / 10 + .16; h = rnd.uniform(.16, .30); d, e = unit(A(sin(b) * .78, cos(b) * .50, 0)), None; c0 = A(.66 * sin(b), .44 * cos(b), 0); d = unit(d); e = A(d[1], -d[0], 0); w = rnd.uniform(.13, .19); rr = []
    for z, k, l in ((-.06, 1., 0), (h * .5, .9, .05), (h, .25, .13)): c = c0 + d * l * .8 + UP * z; rr.append(np.array([c - e * w * k - d * .02, c - e * w * k * .6 + d * .07 * k, c + e * w * k * .6 + d * .07 * k, c + e * w * k - d * .02, c - d * .05 * k]))
    g = _stitch(rr, True, 25)

    def slab(t, d=d):
        ins = smoothstep(-(t.n[:, 0] * d[0] + t.n[:, 1] * d[1]), .1, .6); t.paint(t.ramp(np.clip(.5 + .5 * t.n[:, 2] + t.wz, 0, 1), [(0, W0), (.5, W1), (1, W3)])); t.paint(t.ramp(t.wz, [(0, '#7a1838'), (.07, W0), (.22, W1)]), ins)
    m.add(dens(g.paint('#ffffff').use('stone').tile('lacquer', plain=True).brush(slab), .7), 'ice')
g = ball((.60, .40, .05), 20, 6); g.v[:, 2] = np.maximum(g.v[:, 2], -.01); m.add(g.paint('#ffffff').use('stone').tile('lacquer', plain=True).brush(lambda t: t.paint(t.ramp(np.hypot(t.wx / .60, t.wy / .40), [(0, '#ff7a5a'), (.22, R0), (.48, '#4a1030'), (.75, '#12243e'), (1, W0)]))), 'ice')

# ================================================================ moves
H = NOTHING


def ps(low=0., neck=0., head=0., jaw=0., heart=1., hz=0., tw=0., sink=0., ice=1., iz=0.):
    """All angles for the left one, the right one is its mirror. low, neck, head + = down towards the heart; jaw + = open."""
    k = {'heart': dict(scale=heart, loc=(0, 0, hz), rot=(0, 0, tw)), 'ice': dict(scale=(ice, ice, ice), loc=(0, 0, iz))}
    for q, n in SIDES: k['low' + n] = dict(rot=(0, -q * low, 0), loc=(0, 0, -sink)); k['neck' + n] = (0, -q * neck, 0); k['head' + n] = (0, -q * head, 0); k['jaw' + n] = (0, -q * jaw, 0)
    return k


OPEN = dict(jaw=16)
REST = ps(**OPEN)
m.stance({})
m.move('rise', 18, {0: ps(low=0, neck=4, head=-20, heart=H, sink=2.4, ice=.2, iz=-.5), 6: ps(low=-4, neck=-8, head=-22, heart=H, sink=.55, jaw=30, ice=1.06), 10: ps(low=6, neck=4, head=-10, heart=H, hz=-.45, sink=-.05, jaw=34), 14: ps(low=-3, neck=-4, head=3, heart=1.22, hz=.05, jaw=20), 18: REST}, soft=[], step=1)
L = 120
m.move('idle', L, {0: REST, 30: ps(low=-2, neck=-3, head=3, jaw=13, heart=1.07, hz=.018, tw=14), 60: ps(low=0, neck=0, head=0, jaw=17, heart=.97, hz=0, tw=0), 90: ps(low=2, neck=2.5, head=-2, jaw=12, heart=1.07, hz=-.014, tw=-14), L: REST}, loop=True, soft=[], step=5)
m.move('work', 24, {0: REST, 5: ps(low=-9, neck=-14, head=-12, jaw=40, heart=.90, hz=-.02), 9: ps(low=2, neck=3, head=4, jaw=-2, heart=.60, hz=-.01), 12: ps(low=-1, neck=-2, head=-2, jaw=14, heart=1.42, hz=.03), 16: ps(low=-6, neck=-7, head=-6, jaw=30, heart=1.30, hz=.04), 24: REST}, soft=[], step=1)
if __name__ == '__main__':
    ship(m, 512, [('rise', 8), ('idle', 0), ('work', 5), ('work', 12)], 90, '0,0,.55', 1.0, 1.75)
