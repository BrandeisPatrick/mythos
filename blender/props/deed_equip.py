"""Oathbound Blade as a thing on the field: a great sword appears high over the board, hangs a moment with its point down, falls 1.6 in front of the monster and bites into the floor at
0.55 s; its light runs along the floor to the monster and rises round it, and the sword itself melts into light. The monster stands at 0/0/0, the front is +z in the file.
    /opt/blender-venv/bin/python blender/props/deed_equip.py     -> assets/props/deed_equip.glb, deed_equip_sheet.webp"""
from kit_norse import *
from kit_norse import _stitch

m = prop('deed_equip', 9000)
K0, K1, K2, K3 = '#0a0c14', '#1c2130', '#3c4558', '#8d9bb0'                 # dark metal
IV0, IV = '#b9a88c', '#f3e9d6'                                               # ivory
GO0, GO1, GO2 = '#7a4a18', '#d89a3a', '#ffe2a0'                              # gold
L0, L1, L2 = '#ffb43c', '#ffe08a', '#fffbee'                                 # the light of the oath
Y = -1.6; LB = 3.35                                                          # where it lands; length of the blade
m.bone('sword', (0, Y, 0), (0, Y, .5), 'root'); m.bone('glow', (0, Y, 0), (0, Y, .5), 'root'); m.bone('floor', (0, Y, 0), (0, Y - .4, 0), 'root')
m.bone('way', (0, Y, .05), (0, Y + .5, .05), 'root'); m.bone('ring1', (0, 0, 0), (0, 0, .5), 'root'); m.bone('ring2', (0, 0, 0), (0, 0, .5), 'root')
TIP = -.70                                                                   # so deep it stands in the floor
Z = lambda k: TIP + LB * k                                                   # along the blade, from the point to the guard
KX = [0, .035, .10, .30, .55, .78, .92, 1.0]; KW = [.004, .15, .275, .385, .41, .345, .375, .41]
wide = lambda k: np.interp(k, KX, KW)

# ================================================================ the blade: broad, with a hollow down its middle in which the marks burn
q = np.concatenate([[0, .02, .05, .10], np.linspace(.17, 1, 14)]); rows, p0 = [], []
SEC = [(-1, 0), (-.62, .80), (-.30, .62), (0, .50), (.30, .62), (.62, .80), (1, 0), (.62, -.80), (.30, -.62), (0, -.50), (-.30, -.62), (-.62, -.80)]
for k in q:
    w = float(wide(k)); th = .125 * min(1, w / .28); rows.append(np.array([(u * w, Y + v * th, Z(k)) for u, v in SEC])); p0.append(np.array([(u, v, k) for u, v in SEC]))
g = _stitch(rows, True, 40); g.p0 = np.vstack(p0 + [np.array([[0, 0, 0], [0, 0, 1]])])[:len(g.v)]


def steel(t):
    u, k = np.abs(t.x), t.z; s = np.sign(t.wy - Y)
    t.paint(t.ramp(np.clip(k + .10 * t.noise(.5, 2), 0, 1), [(0, K2), (.35, K1), (.8, K0), (1, K1)]))
    t.paint(t.ramp(k, [(0, '#ffffff'), (.6, '#dfe8f4'), (1, K3)]), smoothstep(u, .70, .76))      # the ground edge, bright
    t.light(.35, t.band(u, .55, .10, .05), K3).shade(.5, t.band(u, .68, .03, .02), K0)
    t.paint(K0, smoothstep(u, .33, .28) * smoothstep(k, .12, .16)); t.paint(GO1, t.band(u, .335, .045, .01) * smoothstep(k, .12, .16))
    P_ = Pad(t, t.wx * -s, t.wz, (u < .5) * 1.); M = W_ = 0 * k                                    # six marks of our own, read upwards
    for i in range(5):
        z0 = Z(.33 + .135 * i); M = np.maximum(M, mark(t, P_, (0, 2, 5, 4, 1)[i], 0, z0, .36, 0, .052)); W_ = np.maximum(W_, mark(t, P_, (0, 2, 5, 4, 1)[i], 0, z0, .36, 0, .125))
    t.paint(L0, W_ * .45).paint(L1, M).paint(L2, M ** 3)
    t.shade(.35, t.hollow, K0)


m.add(dens(g.paint('#ffffff').use('metal').tile('brushed', plain=True).brush(steel), 1.25), 'sword')
# ================================================================ guard, grip, pommel: two ivory horns that sweep down over the blade, bound in gold
ZG = Z(1.0)


def horn(t):
    k = np.clip(t.z / HL, 0, 1); t.paint(t.ramp(k, [(0, IV0), (.35, IV), (1, '#ffffff')])).shade(.35, smoothstep(-t.n[:, 2], .1, .9), '#6d5a48')
    for a, w in ((.10, .05), (.20, .022), (.62, .030)): t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, GO0), (.5, GO1), (1, GO2)]), t.band(k, a, w, .008))
    t.shade(.3, t.stripes(t.z, .075, .16) * smoothstep(k, .30, .40) * (k < .58), '#8a765c')


for s in (1, -1):
    P = np.array([(s * .06, Y, ZG + .10), (s * .42, Y, ZG + .22), (s * .86, Y, ZG + .20), (s * 1.24, Y, ZG - .06), (s * 1.42, Y, ZG - .54)]); g = tr(P, [(.15, .18), (.145, .18), (.125, .155), (.090, .110), (.004, .004)], 12, 5); HL = float(g._p0()[:, 2].max())
    m.add(dens(g.paint('#ffffff').use('bone').tile('lacquer', plain=True).brush(horn), 1.), 'sword')
    P = np.array([(s * .10, Y, ZG + .02), (s * .42, Y, ZG - .10), (s * .53, Y, ZG - .36), (s * .43, Y, ZG - .66)]); m.add(tr(P, [(.075, .085), (.070, .080), (.045, .055), (.004, .004)], 10, 4).paint('#ffffff').use('metal').brush(lambda t: t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, GO0), (.5, GO1), (1, GO2)]))), 'sword')
gold = lambda t: t.paint(t.ramp(np.clip(.5 + .45 * t.n[:, 2] - .15 * t.n[:, 0], 0, 1), [(0, GO0), (.5, GO1), (1, GO2)]))


def grip(t):
    z = (t.wz - ZG) / .95; a = np.arctan2(t.wx, t.wy - Y); t.paint(K1); f = ((a / (2 * pi) * 2 + z * 5) % 1); t.paint(K2, smoothstep(np.abs(f - .5), .32, .20)).shade(.7, smoothstep(np.abs(f - .5), .40, .48), K0).raise_(.006, smoothstep(np.abs(f - .5), .5, .2)); t.paint(GO1, t.band(f, .5, .07, .02))


m.add(dens(lathe([(.105, ZG + .16), (.085, ZG + .32), (.100, ZG + .62), (.080, ZG + .92)], 14, 3, 180).move(0, Y, 0).paint('#ffffff').use('skin').brush(grip), .9), 'sword')
m.add(lathe([(0, ZG - .06), (.17, ZG - .02), (.215, ZG + .10), (.17, ZG + .22), (.10, ZG + .27)], 18, 2, 180).scale(1, .8, 1).move(0, Y, 0).paint('#ffffff').use('metal').brush(gold), 'sword')
m.add(lathe([(.08, ZG + .88), (.15, ZG + .94), (.13, ZG + 1.02), (0, ZG + 1.05)], 16, 2, 180).move(0, Y, 0).paint('#ffffff').use('metal').brush(gold), 'sword')
fire = lambda t: t.paint(t.ramp(.5 + .5 * t.n[:, 2], [(0, L0), (.5, L1), (1, L2)]))
m.add(ball((.155, .155, .175), 16, 12).move(0, Y, ZG + 1.17).paint('#ffffff').use('glow:#ffffff').brush(fire), 'sword')                     # the pommel holds the light
for s in (1, -1): m.add(ball((.095, .04, .115), 14, 10).move(0, Y - s * .185, ZG + .10).paint('#ffffff').use('glow:#ffffff').brush(fire), 'sword')

# ================================================================ the same sword as pure light, into which it melts
rows = [np.array([(u * (float(wide(k)) + .05), Y + v * .15, Z(k)) for u, v in ((-1, 0), (-.5, .8), (.5, .8), (1, 0), (.5, -.8), (-.5, -.8))]) for k in (0, .06, .2, .55, 1.)] + [np.array([(u * w, Y + v * .15, z) for u, v in ((-1, 0), (-.5, .8), (.5, .8), (1, 0), (.5, -.8), (-.5, -.8))]) for w, z in ((.20, ZG + .3), (.16, ZG + 1.0), (.01, ZG + 1.45))]
m.add(_stitch(rows, True, 180).paint('#ffffff').use('glow:#ffffff').brush(lambda t: t.paint(t.ramp(np.abs(t.wx) / .35, [(0, L2), (.6, L1), (1, L0)]))), 'glow')

# ================================================================ the floor it breaks: dark slabs that stand up, light in the cleft
rnd = np.random.default_rng(6)
for i in range(8):
    a = 2 * pi * (i + .5) / 8 + rnd.uniform(-.24, .24); h = (.30, .85, .40, .62, .24, .74, .46, .95)[i]; r = .50 + .10 * (i % 2); w = (.30, .20, .34, .17, .28, .22, .31, .19)[i]; d, e = A(sin(a), cos(a), 0), A(cos(a), -sin(a), 0); o = A(0, Y, 0); rr = []
    for z, k, l in ((-.10, 1.0, 0), (h * .40, .95, .16), (h * .80, .60, .36), (h, .10, .52)): c = o + d * (r + l) + UP * z; rr.append(np.array([c - e * w * k - d * .03, c - e * w * k * .7 + d * .10 * k, c + e * w * k * .7 + d * .10 * k, c + e * w * k - d * .03, c - d * .07 * k]))
    g = _stitch(rr, True, 30)

    def slab(t, d=d):
        ins = smoothstep(-(t.n[:, 0] * d[0] + t.n[:, 1] * d[1]), .1, .6); t.paint(t.ramp(.5 + .5 * t.n[:, 2] + .2 * t.noise(.12, 3), [(0, K0), (.6, K1), (1, K2)])); t.paint(t.ramp(t.wz, [(0, L1), (.12, L0), (.32, K1)]), ins)
    m.add(dens(g.paint('#ffffff').use('stone').tile('stone', plain=True).brush(slab), .7), 'floor')
m.add(ball((.46, .34, .07), 18, 8).move(0, Y, .02).paint('#ffffff').use('glow:#ffffff').brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy - Y), [(0, L2), (.25, L1), (.46, L0)]))), 'floor')

# ================================================================ the light that runs to the monster, and rises round it
P = np.array([(0, Y, .05), (.05, Y * .72, .13), (-.04, Y * .36, .11), (0, .12, .05)]); m.add(tr(P, [(.05, .12), (.10, .26), (.08, .20), (.004, .004)], 10, 5, up=(1, 0, 0)).paint('#ffffff').use('glow:#ffffff').brush(lambda t: t.paint(t.ramp(np.abs(t.wx) / .24, [(0, L2), (.5, L1), (1, L0)]))), 'way')


def crown(R, h, n, w):
    """A ring of light with n tongues that lean the way it turns."""
    a = np.linspace(0, 2 * pi, n * 6, endpoint=False); f = (a / (2 * pi) * n) % 1; top = h * (.22 + .78 * np.maximum(0, 1 - np.abs(f - .62) / .62) ** 1.6 * (f < 1)); V = []
    for r, z in ((R, 0 * a), (R + w, top * .4), (R + w * .3, top), (R - w * .6, top * .4)): V.append(np.stack([r * np.sin(a), r * np.cos(a), z], 1))
    N = len(a); g = Geo(np.vstack(V), [(j * N + i, j * N + (i + 1) % N, ((j + 1) % 4) * N + (i + 1) % N, ((j + 1) % 4) * N + i) for j in range(4) for i in range(N)], mat='glow:#ffffff', sharp=180); g.p0 = np.array(g.v); return facing(g, n * 2, (sin(a[n * 2]), cos(a[n * 2]), 0))


for n_, R, h, k in (('ring1', 1.38, 1.30, 5), ('ring2', 1.08, 1.00, 4)): m.add(crown(R, h, k, .07).paint('#ffffff').brush(lambda t, h=h: t.paint(t.ramp(t.wz / h, [(0, L2), (.4, L1), (1, L0)]))), n_)

# ================================================================ one clip: 39 frames, the strike at 0.55 s (between frame 16 and 17)
H = NOTHING; e3 = lambda s: (s, s, s)


def P_(z=0., s=1., turn=0., tilt=0., glow=(H, H, H), floor=(H, H, H), way=(H, H, H), wy=0., r1=(H, H, H), z1=0., t1=0., r2=(H, H, H), z2=0., t2=0., sw=None):
    return {'sword': dict(loc=(0, 0, z), rot=(tilt, 0, turn), scale=sw or e3(s)), 'glow': dict(loc=(0, 0, z), scale=glow), 'floor': dict(scale=floor), 'way': dict(scale=way, loc=(0, wy, 0)), 'ring1': dict(scale=r1, loc=(0, 0, z1), rot=(0, 0, t1)), 'ring2': dict(scale=r2, loc=(0, 0, z2), rot=(0, 0, t2))}


K = {0: P_(4.6, H, -200), 5: P_(3.5, 1.0, -40, 4), 8: P_(3.62, 1.0, -6, 3), 11: P_(3.75, 1.0, 0, 0), 14: P_(2.5, sw=(.96, 1, 1.05)), 16: P_(.18, sw=(.94, 1, 1.08), floor=(.3, .3, .2)),
     17: P_(-.10, sw=(1.03, 1, .97), floor=(1.05, 1.05, 1.2), way=(.6, .05, 1)), 19: P_(.02, 1., 0, 2.2, floor=(1.1, 1.1, 1.0), way=(1.1, .55, 1.2)), 21: P_(0, 1., 0, -1.4, floor=(1.08, 1.08, 1.), way=(1.15, 1.0, 1.3), r1=(.5, .5, .3), t1=0),
     24: P_(0, 1., 0, .4, floor=(1.08, 1.08, 1.), way=(.9, 1.0, 1.), wy=.1, r1=(1.05, 1.05, 1.25), z1=.05, t1=-50, r2=(.5, .5, .3), glow=(.3, .2, .9)), 27: P_(0, sw=(.55, .5, 1.02), floor=(1.05, 1.05, .8), way=(.4, .55, .6), wy=.72, r1=(1., 1., 1.5), z1=.75, t1=-105, r2=(1.1, 1.1, 1.3), z2=.1, t2=40, glow=(1.15, 1.1, 1.02)),
     29: P_(0, sw=(H, H, 1.), floor=(1., 1., .5), way=(H, .2, H), wy=1.2, r1=(.9, .9, 1.5), z1=1.45, t1=-140, r2=(1.05, 1.05, 1.6), z2=.65, t2=80, glow=(.8, .8, 1.12)), 33: P_(.25, sw=(H, H, H), floor=(.9, .9, .1), wy=1.4, r1=(.55, .55, .6), z1=2.6, t1=-200, r2=(.8, .8, 1.2), z2=1.75, t2=140, glow=(.16, .16, 1.35)),
     36: P_(.6, sw=(H, H, H), floor=(H, H, H), wy=1.4, z1=3.0, t1=-220, r2=(.4, .4, .4), z2=2.7, t2=180), 39: P_(.6, sw=(H, H, H), wy=1.4, z1=3.0, t1=-220, z2=3.0, t2=190)}
m.stance({})
m.move('work', 39, K, soft=[], step=1, hit=17)
if __name__ == '__main__':
    ship(m, 1024, [('work', 10), ('work', 17), ('work', 24), ('work', 29)], 260, '0,-.8,2.2', 1.0, .92)
