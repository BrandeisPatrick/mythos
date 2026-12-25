"""Drafts of the Plant deck, third round: two ideas for each monster as still pictures. No rig, no clips; nothing in assets/ is touched.
  /opt/blender-venv/bin/python blender/decks/garden_drafts.py nymphaedra_a [saguardian_b ...]   -> blender/decks/draft3/<name>.webp"""
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..')]
import bpy
import forge
from garden import *
from forge import _stitch

DRAFTS = {}


def draft(f):
    DRAFTS[f.__name__] = f
    return f


def still(name, **card):
    """The parts of a draft become one picture: same shading, surface, light and camera as a card picture."""
    m = Monster(name, name, deck='Garden', role='ace', attribute='EARTH', type='Plant', level=5, atk=0, defense=0, accent=card.pop('accent', '#ffae2a'))
    m.bone('root', (0, 0, 0), (0, 0, .2))
    tint_ = card.pop('tint', '#0a1210')
    DRAFTS[name](m)
    for g in m.parts:                                                           # leaf and thorn are matt, never lacquer
        if g.art and g.mat == 'bone':
            g.mat = 'cloth'
    m.clip('idle', 2, {0: {'root': dict(rot=(0, 0, 0))}, 2: {'root': dict(rot=(0, 0, 0))}}, loop=True)
    D._M[0] = m
    for g in m.parts:                                                           # everything stands on the ground
        g.v[:, 2] = np.maximum(g.v[:, 2], 0)
    m._make_armature()
    body = m._make_object(name + '_body', m.parts)
    forge._bake_ao(body, .5, tint_, .5)
    with forge._slot():
        m._textures(body, 1024 if '--quick' in sys.argv else 2048, tint_, 1.0)
    m._make_actions()
    out = os.path.join(HERE, 'draft3'); os.makedirs(out, exist_ok=True)
    tmp = os.path.join(HERE, '..', '..', 'build', name + '.png')
    with forge._slot():
        forge._card(m, body, None, tmp, **(dict(clip='idle', frame=0, yaw=28, pitch=-6, zoom=.92, fov=36) | card))
    from PIL import Image
    im = Image.open(tmp).convert('RGBA'); w, h = im.size
    b = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    if b[0] <= 1 or b[1] <= 1 or b[2] >= w - 1 or b[3] >= h - 1:
        print('WARNING', name, 'touches the edge', b)
    im = im.crop(b); k = 900 / max(im.size)
    im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS).save(os.path.join(out, name + '.webp'), quality=88, method=6)
    os.remove(tmp)
    print('DRAFT', name, im.size, 'tris', sum(len(p.f) for p in m.parts))


CARD = {}
circ = lambda a, X, Y: X * sin(a) + Y * cos(a)
C = lambda g: g.paint('#ffffff').use('cloth').surface('smooth')


def lit(g, core, rim, at, r):
    """A glowing body: core at `at`, rim at the distance r."""
    g.col[:, :3] = mix(core, rim, smoothstep(np.linalg.norm(g.v - A_(*at), axis=1), 0, r))
    return g.use('glow:' + rim)


def grain(cols, size=.05, stretch=9, axis=2):
    """Bark, root or stem: fibres along the part, dark hollows."""
    def fn(t):
        f = t.noise(size, 3, 2, on=None, stretch=(1, 1, stretch))
        t.paint(cols[1]).light(.35, smoothstep(-f, .1, .8), cols[2]).shade(.75, smoothstep(f, .1, .7), cols[0]).raise_(.012, smoothstep(-f, -.2, .6)).shade(.6, smoothstep(t.hollow, .3, .95), cols[0])
    return fn


def globe(m, O, R, H, N=16, rows=(.40, .78, 1.14, 1.50, 1.88, 2.26, 2.7), L=.62, turn=None, cols=('#030d0a', '#08241b', '#124434', '#2f7352'), hot=0., grow=lambda n: 1.):
    """A ribbed cactus globe with long amber thorns; turn: a rotation of the whole."""
    O = A_(*O); T = np.eye(3) if turn is None else np.asarray(turn)
    NA, NU = N * 7, 34
    rings = []
    for q in np.linspace(.03, pi - .03, NU):
        a = np.linspace(0, 2 * pi, NA, endpoint=False); k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2
        r = (1 - .24 * math.sin(q) ** .7 * smoothstep(k, .10, 1.) ** 1.25) * math.sin(q) ** .86 * R
        rings.append(np.stack([r * np.sin(a), -r * np.cos(a), np.full(NA, H * math.cos(q))], 1))
    g = _stitch([np.array([[0, 0, H]])] + rings + [np.array([[0, 0, -H]])], False, 180)
    if ((g.normals() * g.v).sum(1)).mean() < 0:
        g.f = [q[::-1] for q in g.f]
    g.v = g.v @ T.T + O

    def skin(t):
        p = (np.stack([t.wx, t.wy, t.wz], 1) - O) @ T
        a = np.arctan2(p[:, 0], -p[:, 1]); q = np.arccos(np.clip(p[:, 2] / H, -1, 1)); s_ = np.sin(q)
        k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2
        t.paint(t.ramp(t.n[:, 2], [(-1, cols[1]), (0, cols[2]), (1, cols[3])])).shade(.92, smoothstep(k, .30, .92), cols[0]).light(.34, smoothstep(-k, -.26, -.02) * smoothstep(s_, .1, .4), '#a8d890')
        b = np.abs((q / .075 + .35 * k) % 1 - .5)
        t.shade(.22, smoothstep(b, .36, .5) * (1 - smoothstep(k, .5, .9)), cols[0])
        if hot:
            t.paint('#ff8a1c', smoothstep(k, .90, .99) * smoothstep(s_, .2, .6) * hot)
        i = np.round(a * N / (2 * pi)).astype(int) % N
        dx = (((a * N / (2 * pi)) + .5) % 1 - .5) * 2 * pi / N * R * s_
        for j, q0 in enumerate(rows):
            d = np.hypot(dx, (q - q0) * (R + H) / 2); on = (i % 2 == j % 2); w = np.arctan2(dx, q - q0)
            t.paint('#d8a040', smoothstep(np.cos(w * 7), .55, .85) * smoothstep(-d, -.115 * R / .8, -.05) * on * .9).paint('#ffe6a0', t.soft(.034 - d, .006) * on)
        t.shade(.6, smoothstep(t.hollow, .3, .95), cols[0])
    m.add(C(g).brush(skin), 'root')
    for j, q0 in enumerate(rows):
        for i in range(j % 2, N, 2):
            a = 2 * pi * i / N; s_ = math.sin(q0) ** .86
            n = T @ unit(A_(math.sin(a) * math.sin(q0) / R, -math.cos(a) * math.sin(q0) / R, math.cos(q0) / H))
            p = O + T @ A_(math.sin(a) * s_ * R, -math.cos(a) * s_ * R, H * math.cos(q0))
            thorn(m, p, n, L * (.85 + .3 * ((i * 7 + j * 3) % 5) / 5) * grow(n), .055 * R / .8)


def thorn(m, p, n, L, r, bend=(0, 0, 0), cols=('#5a1e08', '#f0981e', '#ffe9a8')):
    p, n = A_(*p), unit(n); b = A_(*bend)
    g = tube([p - n * r, p + n * L * .35 + b * .1, p + n * L * .7 + b * .45, p + n * L + b], [r, r * .78, r * .45, .002], 8, 4, sharp=180)
    z = np.clip(np.linalg.norm(g.v - p, axis=1) / L, 0, 1)
    g.col[:, :3] = mix(cols[0], cols[1], smoothstep(z, .04, .36)) * (1 - smoothstep(z, .5, 1.)[:, None]) + rgb(cols[2]) * smoothstep(z, .5, 1.)[:, None]
    m.add(g.use('bone').surface('smooth'), 'root')


BARKD = ('#0d0705', '#33211a', '#7a5a40')
MOON = ('#04060f', '#141a3c', '#4a4f8e', '#c4cdf4')


# ================================================================ nymphaedra
@draft
def nymphaedra_a(m):
    """Lotus as a wheel of blades: three rings of sickle petals turning round a moon."""
    O, N = A_(0, 0, 2.2), unit((-.10, -1, .16))
    X = unit(np.cross(N, (0, 0, 1))); Y = np.cross(X, N); Y = Y if Y[2] > 0 else -Y
    for n_, r0, R, w, adv, off, ph, cols, tr in ((9, .42, 2.05, .27, 1.05, .0, 0., ('#03040c', '#0c1030', '#2a2c66', '#8a90d8'), '#e6ecff'), (9, .40, 1.36, .21, .85, .13, .35, ('#0a0820', '#3a2a6a', '#9a7cc4', '#f0e0fa'), '#ffffff')):
        for i in range(n_):
            a = 2 * pi * i / n_ + ph
            P = [O + circ(a + adv * k ** 1.5, X, Y) * (r0 + (R - r0) * k) + N * (off + .10 * sin(pi * k)) for k in (0, .25, .5, .75, 1.)]
            m.add(blade(P, w, .055, up=tuple(N), art=lambda b, c=cols, t_=tr: bladeart(b, c, t_, wide=.020), prof=(.55, .95, 1., .72, 0)), 'root')
    for i in range(10):                                                         # the heart: small petals still folded over the light
        a = 2 * pi * i / 10; d = circ(a, X, Y)
        P = [O + d * .30 + N * .16, O + d * .50 + N * .30, O + d * .52 + N * .52, O + d * .40 + N * .70]
        m.add(blade(P, .13, .03, up=tuple(d), art=lambda b: bladeart(b, ('#2a1e50', '#8a6cbc', '#e6d4f6', '#ffffff'), '#ffffff', wide=.012), prof=(.6, 1., .8, 0)), 'root')
    m.add(lathe([(0, -.14), (.44, -.12), (.52, 0), (.46, .10), (.30, .12), (0, .12)], 48, 3, 60).aim(O + N * .06, N).paint('#141838').use('metal').surface('smooth'), 'root')
    g = ball((.31, .31, .20), 32, 20).aim(O + N * .30, N); m.add(lit(g, '#ffffff', '#9fd0ff', O + N * .5 + Y * .08 - X * .08, .42), 'root')


@draft
def nymphaedra_b(m):
    """A black water lily that opens like a crown of jaws; long claws of something inside feel for the rim."""
    def padp(t):
        r, a = np.hypot(t.x, t.z), np.arctan2(t.x, t.z); u = np.abs((a * 19 / (2 * pi) + .5) % 1 - .5) * r
        t.paint(t.ramp(r, [(0, '#1f6a5a'), (.8, '#0c3230'), (1.7, '#071a20')])).paint('#4fb8a0', t.soft(.012 - u * .33, .004) * .7).paint('#8a2a5a', t.soft(r - 1.60, .02) * .9)
    f = lambda a: 1.66 * (.12 + .88 * smoothstep(pi - np.abs(a), .05, .24)) * (1 + .02 * np.sin(np.abs(a) * 9))
    ly = Lay([(0, 0, .12), (.5, 1.6, .12)], UP, .10, (.05, 1.1), 0, 3.3)
    m.add(disc(f, ly, UP, 7, 84, .08).use('cloth').brush(padp), 'root')
    LOT = lambda t: (.40 + .60 * np.sin(pi / 2 * np.clip(t / .50, 0, 1)) ** 1.2) * np.maximum(1 - (np.maximum(t - .50, 0) / .50) ** 2.1, 0) ** .75
    for n_, L, W, tl, r0, z in ((10, 1.45, .78, 14, .30, .26), (9, 1.22, .74, 27, .30, .32)):
        for i in range(n_):
            a = 2 * pi * (i + .5 * (tl > 20)) / n_; d = A_(sin(a), -cos(a), 0); q = math.radians(tl)
            w0 = unit(d * cos(q) + UP * sin(q)); nn = unit(UP * cos(q) - d * sin(q)); o = d * r0 + UP * z
            P = [o, o + w0 * L * .4 - nn * .06, o + w0 * L * .75 + nn * .02, o + w0 * L + nn * .20]
            lay = Lay(P, nn, 1.1, None, 0, W)
            m.add(strip(lay, nn, W, LOT, thick=.035, n=14, k=11).use('cloth').brush(armourart(lay.L, W, LOT, cols=('#06030c', '#1c0d2c', '#46204e', '#a84a7c'), trim='#f0a8c8', wide=.014, ribs=9, inner=.03)), 'root')
    FANG = lambda b: bladeart(b, ('#5a0c26', '#c8a890', '#f0e6cc', '#fffaf0'), None)
    for n_, r0, h, out, w, ph in ((9, .52, 1.75, .62, .155, 0.), (9, .40, 1.25, .34, .115, .5)):       # the jaws: two rows, bent outwards and in again
        for i in range(n_):
            a = 2 * pi * (i + ph) / n_; d = A_(sin(a), -cos(a), 0); o = d * r0 + UP * .30
            P = [o, o + d * out * .72 + UP * h * .32, o + d * out + UP * h * .62, o + d * out * .55 + UP * h * .90, o - d * .02 + UP * h * 1.06]
            m.add(blade(P, w, w * .62, up=tuple(d), art=FANG, prof=(1.05, 1., .82, .48, 0)), 'root')
    m.add(lit(ball((.42, .42, .42), 28, 18).move(0, 0, .92), '#e8fff6', '#2fe0b8', (0, -.2, 1.2), .62), 'root')
    CLAW = grain(('#020405', '#0c1418', '#2c4048'), .04)
    for a, L, k in ((-.5, 1.0, 1), (.35, 1.15, -1), (1.3, .95, 1), (2.6, 1.05, -1), (-1.7, 1.0, 1)):           # what waits inside
        d = A_(sin(a), -cos(a), 0); s = A_(cos(a), sin(a), 0) * k
        P = [d * .20 + UP * 1.15, d * .32 + UP * 1.40 + s * .05, d * .62 + UP * 1.52 + s * .10, d * 1.00 + UP * 1.36 + s * .05, d * 1.16 + UP * 1.02]
        m.add(C(tube(P, [.075, .060, .066, .046, .004], 10, 5, sharp=180)).brush(CLAW), 'root')


CARD['nymphaedra_a'] = dict(yaw=24, pitch=-4, accent='#9fd0ff')
CARD['nymphaedra_b'] = dict(yaw=24, pitch=20, accent='#38e8c0')


# ================================================================ saguardian
@draft
def saguardian_a(m):
    """A cactus as a morning star: torn out of the ground, whirled on a chain of its own root."""
    BO = A_(.75, -.75, 2.75)
    globe(m, BO, .82, .80, 16, L=.70, turn=np.array(Euler((.5, .55, .2)).to_matrix()), hot=.9)
    path = spline([A_(-1.55, .55, .10), A_(-1.75, .45, .95), A_(-1.45, .25, 1.75), A_(-.75, -.05, 2.35), A_(.02, -.42, 2.60)], 40)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    n_ = 8
    for i in range(n_):                                                         # links of root, each a grown loop
        q = (i + .5) / n_ * s[-1]; at = A_(*[np.interp(q, s, path[:, k]) for k in range(3)]); t_ = unit(A_(*[np.interp(q + .05, s, path[:, k]) - np.interp(q - .05, s, path[:, k]) for k in range(3)]))
        x = unit(np.cross(t_, (0, 1, .1))); y = np.cross(t_, x); u = x if i % 2 else y
        k = 1 - .02 * i; ha, hb = .34 * k, .205 * k
        P = [at + t_ * ha * cos(b) * (1 + .06 * sin(b * 3 + i)) + u * hb * sin(b) for b in np.linspace(0, 2 * pi, 17)]
        m.add(C(tube(P, .085 * k, 10, 2, sharp=180)).brush(grain(BARKD, .035)), 'root')
        if i % 2 == 0:
            thorn(m, at + u * hb * 1.2, unit(u + t_ * .4), .22, .032)
    m.add(C(tube([BO - unit((1, -.45, .25)) * 1.02, BO - unit((1, -.45, .25)) * .60], [.12, .26], 14, 4)).brush(grain(BARKD, .04)), 'root')
    for a, L in ((0., .9), (1.1, .75), (2.3, .85), (3.4, .7), (4.4, .9), (5.4, .7)):  # the root that still holds the ground
        d = A_(sin(a), -cos(a), 0); o = A_(-1.55, .55, .22)
        m.add(C(tube([o + UP * .10, o + d * L * .3 + UP * .16, o + d * L * .7 + UP * .02, o + d * L - UP * .16], [.15, .115, .07, .012], 10, 4, sharp=180)).brush(grain(BARKD, .04)), 'root')


@draft
def saguardian_b(m):
    """A tall desert lancer: coat of cactus ribs, a rosette of agave spears on the back, one thorn twice his height."""
    n = 13
    a = np.linspace(0, 2 * pi, n * 4, endpoint=False); r = 1 - .16 * (1 - np.abs(cos(a * n / 2)) ** .75); sec = np.stack([r * cos(a), r * sin(a)], 1)
    P = [(.10, .10, .02), (.07, .06, .55), (.02, .02, 1.15), (0, 0, 1.62), (0, -.03, 1.95), (0, -.06, 2.22), (0, -.08, 2.42)]

    def coat(t):
        b = np.arctan2(t.y, t.x); k = np.abs(((b * n / (2 * pi)) + .5) % 1 - .5) * 2
        t.paint(t.ramp(t.wz, [(0, '#04140f'), (1.2, '#0d3528'), (2.3, '#1f5a42')])).shade(.9, smoothstep(k, .4, .95), '#020806').light(.32, smoothstep(-k, -.25, 0), '#9ccf90')
        z = (t.wz + (np.round(b * n / (2 * pi)) % 2) * .09) / .18; d = np.hypot((((b * n / (2 * pi)) + .5) % 1 - .5) * .22, (z % 1 - .5) * .18)
        t.paint('#e8b850', t.soft(.016 - d, .004)).paint('#e8b850', smoothstep(np.cos(np.arctan2(((b * n / (2 * pi)) + .5) % 1 - .5, z % 1 - .5) * 6), .7, .9) * smoothstep(-d, -.05, -.02) * .3)
        t.paint('#d8b060', t.band(t.wz, .07, .05, .01)).shade(.6, smoothstep(t.hollow, .3, .95), '#020806')
    m.add(C(tube(P, [.66, .47, .33, .235, .30, .285, .12], res=7, section=sec, sharp=180, cap='flat')).brush(coat), 'root')
    # the head: a hood of rind, nothing in it but two lights
    m.add(C(fuse([ball((.19, .21, .25)).move(0, -.10, 2.62), tube([(0, .02, 2.72), (0, .20, 2.92), (0, .46, 2.98)], [.16, .09, .01], 12, 4)], voxel=.022, smooth=3, tris=2400)).brush(lambda t: (t.paint(t.ramp(t.wz, [(2.4, '#0d3528'), (2.9, '#2f7a56')])), t.shade(.5, smoothstep(t.noise(.03, 3, 2, stretch=(1, 1, 7)), .1, .7), '#04140f'),
                                                      t.paint('#010302', t.shape([(-.13, 2.70), (0, 2.78), (.13, 2.70), (.11, 2.52), (0, 2.42), (-.11, 2.52)], soft=.006) * smoothstep(-t.wy, .12, .16)))), 'root')
    for q in (1, -1):
        g = tube([(q * .035, -.318, 2.612), (q * .070, -.322, 2.628), (q * .108, -.292, 2.650)], [.004, .017, .003], 8, 4); m.add(g.paint('#ffb52a').use('glow:#ffb52a'), 'root')
    AG = lambda b: bladeart(b, ('#04140f', '#0f3f38', '#2f7a70', '#8fc8b0'), '#f0dca0', wide=.012)
    for i in range(11):                                                        # the agave on his back
        b = math.radians(-125 + 25 * i); d = A_(sin(b), .30, cos(b)); L = 1.65 + .35 * cos(b * 1.0) + .12 * (i % 2)
        o = A_(0, .16, 2.02); P = [o + d * .10, o + d * L * .35 - A_(0, .10, 0), o + d * L * .72, o + d * L + A_(0, .16, .06)]
        m.add(blade(P, .165, .05, up=(0, -1, .1), art=AG, prof=(.7, 1., .75, .10)), 'root'); thorn(m, P[-1] - d * .06, unit(d + A_(0, .2, 0)), .26, .026)
    d = unit(A_(.62, -.06, .80)); c_ = A_(-.06, -.70, 1.52)
    for i in range(12):                                                        # the coat: blades that hang from the belt
        b = 2 * pi * (i + .5) / 12; e = A_(sin(b), -cos(b), 0)
        P = [e * .20 + UP * 1.66, e * .40 + UP * 1.22, e * .60 + UP * .66, e * (.92 + .08 * (i % 2)) + UP * .06]
        m.add(blade(P, .185, .035, up=tuple(e), art=lambda b: bladeart(b, ('#020806', '#07261d', '#114a3a', '#3a8a6c'), '#d8b060', wide=.013), prof=(.55, .85, 1., .8, 0)), 'root')
    for q, el, ha in ((1, (.68, -.14, 1.92), tuple(c_ + d * .46)), (-1, (-.72, -.12, 1.62), tuple(c_ - d * .46))):
        sh = (q * .27, -.02, 2.20)
        m.add(C(tube([sh, ((sh[0] + el[0]) / 2, -.04, (sh[2] + el[2]) / 2 + .06), el, ha], [.17, .15, .125, .085], 14, 5)).brush(grain(('#04140f', '#14463a', '#4f9a76'), .05)), 'root')
        m.add(C(fuse(fist(q, (abs(ha[0]), *ha[1:]), (-.15, -.85, -.1), .085, back=(1, 0, .4)), voxel=.012, smooth=1, tris=1200)).brush(grain(BARKD, .03)), 'root')
        m.add(armour([(q * .12, -.06, 2.40), (q * .34, -.08, 2.44), (q * .56, -.06, 2.26), (q * .72, .0, 1.92)], (q * .5, -.2, 1), .46, cup=-2.2, cols=('#04140f', '#0f3f38', '#2f7a70', '#8fc8b0'), trim='#f0dca0'), 'root')
    m.add(C(tube([c_ - d * 1.9, c_ - d * .5, c_ + d * .8, c_ + d * 1.6], [.030, .050, .055, .070], 12, 6)).brush(grain(BARKD, .03)), 'root')
    tipb = c_ + d * 1.55
    thorn(m, tipb, d, 1.95, .125, cols=('#7a2a08', '#f0981e', '#fff2c8'))
    for b in range(4):
        x = unit(np.cross(d, (0, 1, 0))); y = np.cross(d, x); u = x * cos(b * pi / 2 + .4) + y * sin(b * pi / 2 + .4)
        thorn(m, tipb + u * .05, unit(u + d * .8), .46, .045)


CARD['saguardian_a'] = dict(yaw=22, pitch=-6)
CARD['saguardian_b'] = dict(yaw=22, pitch=-5)

# ================================================================ girasolde
SUNB = lambda b: bladeart(b, ('#4a1204', '#d86a0c', '#ffb01e', '#ffe48a'), '#fff0b0', wide=.014)


@draft
def girasolde_a(m):
    """The sunflower as a sun cannon: black lens, gold blades, a barrel of stem on claws of root."""
    F = unit((0, -1, .20)); X = A_(1, 0, 0); Y = np.cross(X, F); Y = Y if Y[2] > 0 else -Y
    M = A_(0, -1.05, 1.95)
    prof = [(0, -3.05), (.20, -3.02), (.34, -2.80), (.40, -2.55), (.34, -2.30), (.46, -2.10), (.50, -1.80), (.43, -1.45), (.40, -1.0), (.43, -.55), (.55, -.25), (.70, -.05), (.76, .06), (.68, .14), (.50, .10), (.42, -.10), (.38, -.9), (0, -.92)]

    def barrel(t):
        a = np.arctan2(t.y, t.x); k = np.abs((a * 9 / pi) % 1 - .5) * 2
        t.paint(t.ramp(t.z, [(-3, '#04130d'), (-1.2, '#0c3222'), (-.2, '#1c5a36')])).shade(.85, smoothstep(k, .62, 1), '#020705').light(.25, smoothstep(-k, -.25, 0), '#8ab860')
        for z in (-2.42, -1.98, -1.62, -.72):
            t.paint('#d89a2c', t.band(t.z, z, .06, .006)).raise_(.02, t.band(t.z, z, .08, .02))
        slot = smoothstep(-np.abs(t.z + 1.17), -.27, -.24) * smoothstep(-k, -.42, -.32) * (t.n[:, 2] > -.9)
        t.shade(.8, smoothstep(-np.abs(t.z + 1.17), -.30, -.27) * smoothstep(-k, -.56, -.44), '#020705').paint('#ff9a1c', slot)
        t.shade(.6, smoothstep(t.hollow, .3, .95), '#020705')
    m.add(C(lathe(prof, 54, 3, 60)).brush(barrel).aim(M, F, tuple(Y)), 'root')
    fl = lathe([(.43, .10), (.52, .16), (.64, .18), (.72, .12)], 54, 3, 180).aim(M, F, tuple(Y))
    m.add(C(fl).brush(lambda t: (florets(.74)(t), t.shade(.35, 1., '#0a0402'))), 'root')
    m.add(lit(lathe([(0, -.62), (.36, -.60), (.40, -.30), (.30, -.34), (0, -.40)], 36, 2, 180).aim(M, F, tuple(Y)), '#fff2c0', '#ff8a14', M - F * .5, .5), 'root')
    m.add(lit(ball(.40, 32, 22).move(*(M + F * .42)), '#fffbe6', '#ffa01e', M + F * .55 + A_(.1, 0, .1), .55), 'root')      # the sun it is about to fire
    for n_, L, w, tl, ph, r0 in ((15, .98, .165, .62, 0, .66), (15, .66, .13, 1.05, .5, .64)):
        for i in range(n_):
            a = 2 * pi * (i + ph) / n_; d = circ(a, X, Y); o = M + d * r0 + F * .06; w_ = unit(d + F * tl)
            P = [o, o + w_ * L * .38 + F * .05, o + w_ * L * .74 + F * .03, o + w_ * L * 1.0 - F * .10]
            m.add(blade(P, w, .035, up=tuple(F), art=SUNB, prof=(.62, 1., .82, 0)), 'root')
    LG = lambda b: bladeart(b, ('#020906', '#0a2c1e', '#1c5a38', '#5a9a4c'), '#e0b858', wide=.018)
    B = A_(0, .45, 1.60)                                                       # the mount: one twisted trunk that forks round the barrel
    tw = np.stack([(1 - .13 * (1 - np.abs(cos(a * 2.5)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 30, endpoint=False)]], 1)
    m.add(C(tube([A_(0, .62, 0), A_(0, .55, .45), A_(0, .48, .92)], [.42, .30, .36], 16, 6, section=tw, twist=120, sharp=180)).brush(grain(BARKD, .06)), 'root')
    for q in (1, -1):
        m.add(C(tube([A_(q * .10, .48, .80), A_(q * .46, .46, 1.05), A_(q * .60, .45, 1.52), A_(q * .56, .44, 1.98)], [.25, .20, .16, .05], 12, 6, sharp=180)).brush(grain(BARKD, .06)), 'root')
        m.add(C(ball((.13, .16, .16), 14, 10).move(q * .60, .45, 1.60)).brush(grain(BARKD, .06)), 'root')
        m.add(blade([B + A_(q * .56, .10, -.30), B + A_(q * .84, .28, .30), B + A_(q * .90, .66, .92), B + A_(q * .74, 1.20, 1.36)], .27, .045, up=(q, -.2, .2), art=LG, prof=(.6, 1., .8, 0)), 'root')
    for a_, L in ((.5, 1.05), (1.7, .95), (2.75, 1.25), (3.6, 1.25), (4.6, .95), (5.75, 1.05)):
        d = A_(sin(a_), -cos(a_), 0); o = A_(0, .60, .20); g = tube([o, o + d * L * .4 + UP * .10, o + d * L * .8 - UP * .10, o + d * L - UP * .22], [.26, .18, .10, .012], 10, 4, sharp=180); g.v[:, 2] = np.maximum(g.v[:, 2], 0)
        m.add(C(g).brush(grain(BARKD, .06)), 'root')


@draft
def girasolde_b(m):
    """A black cobra, reared to strike; its hood is the open sunflower."""
    K_ = [(1.55, 1.05, .10), (1.20, .10, .12), (.35, -.42, .15), (-.70, -.25, .17), (-1.10, .55, .18), (-.45, 1.20, .19), (.50, 1.05, .22), (.80, .42, .36), (.35, .10, .62), (-.12, .22, 1.05), (-.20, .40, 1.62), (-.08, .30, 2.22), (0, -.05, 2.66), (0, -.42, 2.78)]
    R_ = [.02, .09, .135, .165, .185, .20, .205, .205, .20, .20, .20, .19, .165, .13]
    g = tube(K_, R_, 24, 7, sharp=180); Ln = [None]

    def skin(t):
        a = np.arctan2(t.y, t.x); up = np.arctan2(np.hypot(t.n[:, 0], t.n[:, 1]) * 0 + t.n[:, 2], 1)
        r, rim, n, rib = leafscales(t, a * 12 / (2 * pi), t.z / .115)
        t.paint(t.ramp(t.n[:, 2], [(-1, '#020403'), (.2, '#0a1a12'), (1, '#1c3c26')])).shade(.7, rim, '#010202').light(.22, smoothstep(r, .55, .95), '#7aa860').raise_(.008, r)
        b = np.abs((t.z / .46) % 1 - .5) * 2; t.paint('#e8a024', smoothstep(b, .80, .86) * (r > .15) * .95)
        fr_ = smoothstep(-(t.n[:, 1]), .30, .55) * smoothstep(t.wz, .75, 1.0); y = (t.z / .13) % 1
        t.paint(t.ramp(y, [(0, '#8a5a14'), (.2, '#e8c878'), (1, '#fff0c0')]), fr_).shade(.5, smoothstep(y, .9, 1) * fr_, '#3a2408')
        t.shade(.6, smoothstep(t.hollow, .3, .95), '#010202')
    m.add(C(g).brush(skin), 'root')
    S_ = A_(-.05, .34, 2.10); N = unit((0, -1, .10)); X = A_(1, 0, 0); Y = np.cross(X, N); Y = Y if Y[2] > 0 else -Y
    d_ = lathe([(0, -.10), (.40, -.09), (.52, 0), (.46, .07), (.2, .08), (0, .08)], 48, 3, 180); d_.v[:, 1] *= 1.45
    m.add(C(d_.aim(S_, N, tuple(Y))).brush(lambda t: florets(.60)(t)), 'root')
    for ring_, (n_, w, tl) in enumerate(((17, .165, .06), (17, .13, .32))):     # a hood, not a wheel: wide at the shoulders, narrow below
        for i in range(n_):
            a = 2 * pi * (i + .5 * ring_) / n_; c = cos(a)
            L = (1.02 + .42 * math.exp(-((abs(math.sin(a)) - .92) / .32) ** 2) * (1 if c > -.35 else .5) - .42 * max(0, -c)) * (1 if not ring_ else .70)
            d = circ(a, X, Y); o = S_ + X * sin(a) * .40 + Y * c * .62 + N * (.02 + .05 * ring_); w_ = unit(d + N * tl)
            m.add(blade([o, o + w_ * L * .36 + N * .06, o + w_ * L * .74 + N * .12, o + w_ * L + N * .02], w, .032, up=tuple(N), art=SUNB, prof=(.6, 1., .8, 0)), 'root')
    fr = D.Frame(A_(0, -.66, 2.86), .92, -16)
    SK = [(-.46, .06, (.14, .05), (.20, .00), (.17, -.08), (.10, -.12), -.13), (-.20, .150, (.20, .13), (.30, .02), (.26, -.10), (.15, -.13), -.12), (.06, .175, (.19, .155), (.285, .05), (.24, -.09), (.15, -.11), -.09),
          (.32, .150, (.145, .135), (.215, .05), (.20, -.07), (.13, -.08), -.06), (.56, .110, (.115, .10), (.165, .03), (.16, -.065), (.10, -.07), -.05), (.74, .06, (.08, .05), (.115, .00), (.11, -.07), (.07, -.075), -.065), (.80, .00, (.04, -.005), (.05, -.02), (.04, -.06), (.02, -.065), -.062)]
    JW = [(-.30, -.05, (.13, -.06), (.19, -.10), (.15, -.16), (.08, -.18), -.185), (0, -.08, (.16, -.08), (.21, -.115), (.16, -.18), (.08, -.195), -.20), (.30, -.07, (.13, -.065), (.175, -.095), (.13, -.15), (.07, -.165), -.17), (.58, -.07, (.09, -.065), (.125, -.09), (.09, -.13), (.05, -.14), -.145), (.70, -.08, (.04, -.08), (.05, -.095), (.04, -.12), (.02, -.125), -.126)]

    def face(t, x, f, z):
        w = np.interp(f, [-.4, .0, .4, .8], [.03, .09, .055, .01])
        t.paint('#e8a024', smoothstep(w - np.abs(x), -.01, .01) * smoothstep(t.n @ fr.z, .1, .4) * .95)
    parts0 = len(m.parts)
    m.bone('head', fr(0, -.1, 0), fr(0, .5, 0), 'root'); m.bone('jaw', fr(0, -.16, -.08), fr(0, .5, -.12), 'root')
    helmhead(m, fr, SK, JW, cols=('#020403', '#0a1a12', '#143222', '#2c5a38'), over=face, eye=(.235, .20, .085), eyel=.17, eyeh=.062, fall=20, tris=4200, throat=('#8a5a14', '#d8b868', '#fff0c0'), mouth='#5a0a18')
    a = math.radians(48); piv = fr(0, -.16, -.08); ax = fr.dir(1, 0, 0)          # the jaw falls wide open
    for p in m.parts[parts0:]:
        if p.w == ('rigid', ('jaw',)) or (p.w and p.w[0] == 'rigid' and p.w[1][0] == 'jaw'):
            v = p.v - piv; p.v = piv + v * cos(a) + np.cross(-ax, v) * sin(a) * -1 + np.outer(v @ ax, ax) * (1 - cos(a))
    for q in (1, -1):
        thorn(m, fr(q * .10, .60, -.05), fr.dir(q * .05, .10, -1), .34, .026, bend=tuple(-fr.f * .10), cols=('#d8b868', '#fff0d0', '#ffffff'))


CARD['girasolde_a'] = dict(yaw=58, pitch=-2, accent='#ffb030')
CARD['girasolde_b'] = dict(yaw=24, pitch=-4, accent='#ffb030')


# ================================================================ nepelikar
WINE = ('#0c0206', '#2c0614', '#5c0e24', '#8c2434')
ACID = '#b8ff2a'


def lipart(t):
    a = np.arctan2(t.wy, t.wx)
    k = np.abs((t.z / .055) % 1 - .5) * 2
    t.paint('#7a1428').light(.45, smoothstep(-k, -.4, 0), '#f08a4a').shade(.7, smoothstep(k, .55, 1), '#1c0208').raise_(.01, 1 - k)


def jug(m, top, s, lean=(0, 0), open_=55, yaw=0.):
    """One hanging pitcher: belly, ribbed lip with thorns, lid, and acid that shines through the skin."""
    T = np.array(Euler((lean[0], lean[1], yaw)).to_matrix()); top = A_(*top); Q = lambda p: top + T @ (A_(*p) * s)
    prof = [(0, -2.02), (.10, -2.0), (.26, -1.86), (.43, -1.52), (.50, -1.12), (.44, -.70), (.34, -.34), (.345, -.12), (.41, .0), (.37, .02), (.31, -.10), (.30, -.34), (.34, -.62), (.0, -.64)]
    g = lathe(prof, 36, 3, 180)
    g.v[:, 1] += .16 * smoothstep(-g.v[:, 2], 1.0, 2.0) ** 2 * 1.6; g.v[:, 2] += -.12 * g.v[:, 1] * (g.v[:, 2] > -.4) * 1.5
    g.p0 = g.v.copy(); g.v = (g.v * s) @ T.T + top

    def skin(t):
        z, a = t.z, np.arctan2(t.y, t.x); k = np.abs((a * 7 / pi) % 1 - .5) * 2
        t.paint(t.ramp(z, [(-2, WINE[2]), (-1.2, WINE[1]), (-.3, WINE[2]), (0, WINE[3])])).shade(.6, smoothstep(k, .7, 1), WINE[0])
        n = t.noise(.22, 5, 2, stretch=(1, 1, 1.6)); v = 1 - smoothstep(np.abs(n), .02, .12)
        lv = smoothstep(-z, .66, .80) * smoothstep(z, -1.95, -1.6)
        t.paint('#7ac81e', lv * .55 * (1 - v)).paint('#d8ff5a', lv * smoothstep(-np.abs(z + 1.25), -.45, -.1) * .55 * (1 - v)).shade(.7, v * smoothstep(-z, .1, .6), WINE[0])
        t.paint('#e8ff8a', t.band(z, -.70, .035, .01) * .9)
        ins = smoothstep(-np.hypot(t.x, t.y), -.335, -.31) * (z > -.66) * (z < .01) * (t.n[:, 0] * t.x + t.n[:, 1] * t.y < 0)
        t.paint('#6a9a14', ins).shade(.5, smoothstep(t.hollow, .4, 1) * (1 - ins), WINE[0])
    m.add(C(g).brush(skin), 'root')
    m.add(lit(ball((.31 * s, .31 * s, .06 * s), 24, 10).aim(Q((0, 0, -.42)), T @ UP), '#f8ffd0', ACID, Q((0, -.05, -.38)), .3 * s), 'root')
    rim = [Q((.40 * cos(b), .40 * sin(b), .02 - .19 * sin(b) * .40 / .4 * .4)) for b in np.linspace(0, 2 * pi, 33)]
    m.add(C(tube(rim, .085 * s, 12, 1, sharp=180)).brush(lipart), 'root')
    for i in range(13):
        b = 2 * pi * i / 13; c = .02 - .076 * sin(b); d = T @ A_(cos(b), sin(b), 0)
        thorn(m, Q((.43 * cos(b), .43 * sin(b), c + .04)), unit(d * .55 + T @ UP * 1.), .30 * s, .035 * s, bend=tuple(-d * .10 * s))
    q = math.radians(open_); LD = [Q((0, .38, .0)), Q((0, .38 - .20 * cos(q), .10 + .42 * sin(q))), Q((0, .38 - .62 * cos(q), .18 + .70 * sin(q))), Q((0, .38 - 1.02 * cos(q), .06 + .74 * sin(q)))]
    lay = Lay(LD, T @ A_(0, -.2, 1), -.8 / s, None, 0, .86 * s); LS = lambda t: np.sin(pi * np.clip(t * .94 + .06, 0, 1) ** .9) ** .6
    m.add(strip(lay, T @ A_(0, -.2, 1), .86 * s, LS, thick=.05 * s, n=13, k=11).use('cloth').brush(armourart(lay.L, .86 * s, LS, cols=WINE, trim='#e8a050', wide=.02 * s, ribs=5, inner=.04 * s)), 'root')
    b0 = Q((0, .235, -2.0))
    return Q


@draft
def nepelikar_a(m):
    """Three pitchers full of acid hang from one great thorn like lamps from a gallows."""
    P = [A_(-.55, .55, 0), A_(-.95, .60, 1.0), A_(-1.15, .55, 2.1), A_(-.75, .45, 3.25), A_(.35, .30, 3.85), A_(1.45, .10, 3.45), A_(1.85, -.10, 2.75)]
    m.add(C(tube(P, [.30, .22, .20, .185, .17, .11, .004], 16, 8, section=np.stack([(1 - .12 * (1 - np.abs(cos(a * 2.5)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 30, endpoint=False)]], 1), twist=160, sharp=180)).brush(grain(('#080504', '#241a16', '#6a5240'), .05)), 'root')
    S_ = spline(np.array(P), 20)
    for i, k in enumerate((14, 26, 38, 50, 63, 78, 92)):
        t_ = unit(S_[k + 1] - S_[k - 1]); n = unit(np.cross(t_, (0, 1, 0)) * -1); thorn(m, S_[k] + n * .13, unit(n + t_ * .35), .62 - .03 * i, .085, bend=tuple(t_ * .12), cols=('#241a16', '#a8642c', '#ffe0a0'))
    for a, L in ((0., 1.0), (1.0, .85), (2.1, .95), (3.2, .8), (4.2, .95), (5.3, .85)):
        d = A_(sin(a), -cos(a), 0); o = P[0] + UP * .22; g = tube([o, o + d * L * .4 + UP * .08, o + d * L * .8 - UP * .16, o + d * L - UP * .24], [.22, .15, .08, .012], 10, 4, sharp=180); g.v[:, 2] = np.maximum(g.v[:, 2], 0)
        m.add(C(g).brush(grain(('#080504', '#241a16', '#6a5240'), .05)), 'root')
    for hk, top, s, ln, yw in ((A_(-.30, .38, 3.62), (-.28, .05, 1.95), .74, (.04, .06), .2), (A_(.55, .28, 3.82), (.55, -.25, 2.55), 1.02, (-.04, -.05), -.1), (A_(1.38, .12, 3.50), (1.50, .0, 1.62), .62, (.05, -.08), .15)):
        Q = jug(m, top, s, ln, 58, yw)
        b = Q((0, .40, -.02)); e = Q((0, .72, .75))
        m.add(C(tube([hk, hk * .55 + e * .45 + A_(.05, .05, 0), e, Q((0, .60, .20)), b], [.05, .036, .036, .045, .06], 10, 6, sharp=180)).brush(grain(('#0c0206', '#3a0a18', '#a04a40'), .03)), 'root')
        for dz, r in ((-2.18, .075), (-2.48, .045)):                            # acid sweats through the tip and drips
            p = Q((0, .22, dz)); m.add(lit(ball((r * s, r * s, r * 1.7 * s), 12, 8).move(*p), '#f8ffd0', ACID, p, r * 1.6 * s), 'root')


@draft
def nepelikar_b(m):
    """One pitcher as tall as a gate, open like an iron maiden: thorns inside, acid light behind them."""
    zz = np.array([0, .12, .45, .95, 1.5, 2.0, 2.45, 2.75, 2.95]); rr = np.array([.42, .62, .84, .95, .92, .80, .68, .66, .74])
    R = lambda z: np.interp(z, np.linspace(0, 2.95, 60), spline(np.stack([zz, rr], 1), 12)[:, 1][np.searchsorted(spline(np.stack([zz, rr], 1), 12)[:, 0], np.linspace(0, 2.95, 60)).clip(0, 96)])

    def shell(a0, a1, th=.10, n=22, nz=24, lo=0., hi=2.95, hot=1.):
        """A piece of the wall between two angles, thick, with closed edges. 0 looks at the enemy."""
        A2, Z = np.linspace(a0, a1, n), np.linspace(lo, hi, nz); V, F0, f = [], [], []
        for sd, off in ((1, 0.), (-1, -th)):
            for z in Z:
                r = R(z) + off; V.append(np.stack([r * np.sin(A2), -r * np.cos(A2), np.full(n, z)], 1)); F0.append(np.stack([A2, np.full(n, float(sd)), np.full(n, z)], 1))
        N1 = n * nz
        for j in range(nz - 1):
            for i in range(n - 1):
                a = j * n + i; f += [(a, a + 1, a + n + 1, a + n), (N1 + a, N1 + a + n, N1 + a + n + 1, N1 + a + 1)]
            for i, fl in ((0, 1), (n - 1, -1)):
                a = j * n + i; f.append((a, a + n, N1 + a + n, N1 + a)[::fl])
        for j, fl in ((0, -1), (nz - 1, 1)):
            for i in range(n - 1):
                a = j * n + i; f.append((a, a + 1, N1 + a + 1, N1 + a)[::fl])
        g = Geo(np.vstack(V), f, sharp=50); g.p0 = np.vstack(F0)
        k = (nz // 2) * n + n // 2
        if g.normals()[k] @ (g.v[k] * [1, 1, 0]) < 0: g.f = [q[::-1] for q in g.f]
        return C(g).brush(lambda t: wall(t, hot))

    def wall(t, hot=1.):
        a, inn, z = t.x, smoothstep(-t.y, -.2, .2), t.z
        k = np.abs((a * 8 / pi) % 1 - .5) * 2; n = t.noise(.30, 5, 2, on=(a * .8, a * 0, z), stretch=(1, 1, 1.6)); v = 1 - smoothstep(np.abs(n), .02, .10)
        t.paint(t.ramp(z, [(0, WINE[1]), (1.0, WINE[2]), (2.2, WINE[1]), (2.95, WINE[3])])).shade(.75, smoothstep(k, .72, 1), WINE[0]).shade(.6, v, WINE[0]).light(.18, smoothstep(-k, -.25, 0), '#f08a5a').raise_(.012, 1 - v)
        for q in (.32, 1.45, 2.55):
            t.paint('#c8883a', t.band(z, q, .075, .008) * (1 - inn)).raise_(.02, t.band(z, q, .1, .02))
        t.paint(t.ramp(z, [(0, '#d8ff5a'), (1.0, '#86cc1e'), (2.6, '#2a5210')]) if hot else t.ramp(z, [(0, '#5a7a1a'), (.7, '#2c2010'), (2.8, '#1c0810')]), inn).shade(.5, inn * smoothstep(k, .6, 1), '#0a1404').shade(.6, smoothstep(t.hollow, .3, .95) * (1 - inn), WINE[0])
    op = .80
    m.add(shell(op, 2 * pi - op, n=60), 'root')
    TH = dict(cols=('#3a2408', '#e8c070', '#fffbe0'))
    for q in (1, -1):
        g = shell(0., q * op, n=14, lo=.10, hi=2.82, hot=0) if q > 0 else shell(-op, 0., n=14, lo=.10, hi=2.82, hot=0)
        H = A_(q * math.sin(op) * .80, -math.cos(op) * .80, 0); b = q * math.radians(104); M_ = np.array(Matrix.Rotation(b, 3, 'Z'))
        g.v = (g.v - H) @ M_.T + H; m.add(g, 'root')
        for i, z in enumerate((.45, .80, 1.15, 1.50, 1.85, 2.20, 2.52)):
            for a in ((.18, .55) if i % 2 else (.36, .68)):
                r = R(z) - .08; p = (A_(q * math.sin(a) * r, -math.cos(a) * r, z) - H) @ M_.T + H; n = M_ @ A_(-q * math.sin(a), math.cos(a), 0)
                thorn(m, p, n, .40, .05, **TH)
    for i, z in enumerate((.62, 1.0, 1.38, 1.76, 2.14, 2.5)):
        for a in np.radians((180, 140, 220) if i % 2 else (160, 200, 122, 238)):
            r = R(z) - .08; thorn(m, (math.sin(a) * r, -math.cos(a) * r, z), (-math.sin(a), math.cos(a), 0), .50, .055, **TH)
    m.add(lit(ball((.66, .60, .30), 28, 16).move(0, .05, .22), '#fbffd8', ACID, (0, -.2, .45), .75), 'root')
    m.add(lit(ball((.46, .16, 1.05), 28, 22).move(0, .60, 1.35), '#fbffe0', '#9ade2a', (0, .5, 1.2), .95), 'root')
    lipr = [A_(math.sin(b) * .78, -math.cos(b) * .78, 2.98) for b in np.linspace(op, 2 * pi - op, 40)]
    m.add(C(tube(lipr, .13, 14, 1, sharp=180)).brush(lipart), 'root')
    for i in range(14):
        b = op + (2 * pi - 2 * op) * (i + .5) / 14; d = A_(math.sin(b), -math.cos(b), 0); thorn(m, d * .82 + UP * 3.04, unit(d * .6 + UP), .46, .055, bend=tuple(-d * .14))
    LD = [A_(0, .82, 2.98), A_(0, .74, 3.62), A_(0, .18, 4.02), A_(0, -.72, 3.98)]; LS = lambda t: np.sin(pi * np.clip(t * .92 + .08, 0, 1) ** .9) ** .55
    lay = Lay(LD, (0, .3, 1), -.42, (.03, .8), 0, 1.75)
    m.add(strip(lay, (0, .3, 1), 1.75, LS, thick=.09, n=16, k=13).use('cloth').brush(armourart(lay.L, 1.75, LS, cols=WINE, trim='#c8883a', wide=.035, ribs=6, inner=.07)), 'root')
    for x, y in ((0, -.35), (.34, -.12), (-.34, -.12), (.20, .22), (-.20, .22)):
        thorn(m, (x, y, 3.90 - .12 * abs(x)), (0, -.05, -1), .42, .055, **TH)
    for i in range(7):
        a = 2 * pi * (i + .5) / 7; d = A_(sin(a), -cos(a), 0); o = d * .35 + UP * .22; g = tube([o, o + d * .45 + UP * .10, o + d * .80 - UP * .10, o + d * 1.05 - UP * .24], [.20, .15, .09, .012], 10, 4, sharp=180); g.v[:, 2] = np.maximum(g.v[:, 2], 0)
        m.add(C(g).brush(grain(('#080504', '#241a16', '#6a5240'), .05)), 'root')


CARD['nepelikar_a'] = dict(yaw=18, pitch=-2, accent=ACID)
CARD['nepelikar_b'] = dict(yaw=16, pitch=4, accent=ACID)

if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if not a.startswith('--')]:
        t0 = time.time(); still(n, **CARD.get(n, {})); print(f'{time.time() - t0:.0f} s')
