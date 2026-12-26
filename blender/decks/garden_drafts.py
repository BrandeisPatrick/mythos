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
    g.art = None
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

# ================================================================ helpers for the beasts
def openjaw(m, start, fr, deg):
    """Turns the parts of the lower jaw (added since `start`) round the hinge."""
    a = math.radians(deg); piv = fr(0, -.16, -.08); ax = fr.dir(1, 0, 0)
    for p in m.parts[start:]:
        if p.w and p.w[0] == 'rigid' and p.w[1][0] == 'jaw':
            v = p.v - piv; p.v = piv + v * cos(a) + np.cross(ax, v) * sin(a) + np.outer(v @ ax, ax) * (1 - cos(a))


def tuft(m, p, d, L, r, n=11, col='#ffffff', stalk=True, seed='#5a3a1a'):
    """One dandelion seed: a dark grain, a stalk, a star of white hair. p: the grain, d: the way it flies."""
    p, d = A_(*p), unit(d); x = unit(np.cross(d, (.3, .2, .9))); y = np.cross(d, x); G_ = None
    e = p + d * L
    for i in range(n):
        a = 2 * pi * i / n; u = x * cos(a) + y * sin(a)
        h = tube([e, e + u * r * .55 + d * r * .20, e + u * r + d * r * .22], [.011, .011, .004], 4, 1); G_ = h if G_ is None else G_ + h
    if stalk:
        h = tube([p + d * .05, e], [.008, .008], 4, 1); G_ = G_ + h
        k = tube([p - d * .10, p, p + d * .07], [.004, .026, .006], 6, 2); m.add(k.paint(seed).use('bone').surface('smooth'), 'root')
    m.add(G_.paint(col).use('cloth').surface('smooth'), 'root')


# ================================================================ taraxleon
@draft
def taraxleon_a(m):
    """A whole lion in his leap; his mane is a dandelion clock, and the wind of the leap blows it away."""
    H = A_(0, -1.42, 2.12); HS_ = 1.42
    parts = [tube([(0, 1.40, 1.45), (0, 1.02, 1.56), (0, .40, 1.50), (0, -.30, 1.62), (0, -.72, 1.80), (0, -1.05, 1.96)], [(.20, .22), (.36, .40), (.27, .30), (.42, .52), (.40, .47), (.32, .36)], 24, 6)]
    for q in (1, -1):
        k = .12 * q
        parts += [tube([(q * .20, 1.12, 1.55), (q * .33, 1.42 + k, 1.18), (q * .32, 1.98 + k, .98), (q * .32, 2.42 + k, .60), (q * .32, 2.55 + k, .46)], [.29, .27, .145, .095, .10], 16, 5), ball((.135, .19, .095), 12, 8).move(q * .32, 2.52 + k, .40)]
        parts += [tube([(q * .22, -.50, 1.55), (q * .36, -.92 - k, 1.30), (q * .37, -1.42 - k, 1.24), (q * .36, -1.92 - k, 1.42)], [.29, .235, .150, .125], 16, 5), ball((.175, .23, .135), 14, 10).move(q * .36, -2.02 - k, 1.45)]
    hide_ = ('#0c0603', '#3a2210', '#7e5422', '#c99a4e')

    def coat(t):
        k_ = .5 + .5 * t.n[:, 2]
        t.paint(t.ramp(k_, [(0, hide_[1]), (.45, hide_[2]), (1, hide_[3])]))
        f = t.noise(.045, 4, 2, on=(t.wx * 1.6, t.wy * .35, t.wz * 1.2)); t.shade(.42, smoothstep(f, .05, .7), hide_[0]).light(.20, smoothstep(-f, .1, .7), '#e8c888').raise_(.006, -f)
        t.shade(.6, smoothstep(t.hollow, .25, .9), hide_[0]).shade(.65, smoothstep(t.wy, 1.9, 2.5) + smoothstep(-t.wy, 1.7, 2.1) * (t.wz < 1.8), hide_[0])
    m.add(C(fuse(parts, voxel=.030, smooth=6, tris=9000)).brush(coat), 'root')
    # the head: a real cat's, short and broad, roaring
    q_ = lambda x, y, z: H + A_(x, y, z) * HS_
    hp = [ball((.383, .426, .383), 20, 14).move(*q_(0, 0, .06)), tube([q_(0, -.12, .04), q_(0, -.34, .00), q_(0, -.50, -.03)], [(.284, .241), (.234, .185), (.185, .135)], 18, 4)]
    for q in (1, -1):
        hp += [ball((.149, .185, .121), 12, 8).move(*q_(q * .085, -.44, -.06)), ball((.17, .213, .17), 12, 8).move(*q_(q * .18, -.14, -.04)), tube([q_(q * .04, -.29, .17), q_(q * .16, -.24, .20), q_(q * .25, -.10, .19)], [.071, .088, .057], 10, 3), tube([q_(q * .19, .00, .25), q_(q * .27, .02, .38), q_(q * .28, .04, .44)], [(.142, .071), (.107, .05), .028], 10, 3)]

    def face(t):
        coat(t); x, y, z = t.wx / HS_, (t.wy - H[1]) / HS_, (t.wz - H[2]) / HS_
        t.paint('#e8dcb0', smoothstep(-y, .34, .44) * smoothstep(-z, -.02, .05) * .8)
        t.paint('#1a0c0a', smoothstep(-np.hypot(x / .075, (z - .045) / .045), -1.1, -.8) * smoothstep(-y, .44, .50))
        for q in (1, -1): t.shade(.95, smoothstep(-np.hypot((x - q * .125) / .10, (z - .115) / .055), -1.25, -.75) * smoothstep(-y, .15, .22), '#040302')
        t.shade(.7, smoothstep(-np.abs(x), -.016, -.004) * smoothstep(-y, .42, .46) * (z < .02), '#0a0604')
        t.paint('#3a0a10', smoothstep(-t.n[:, 2], .6, .85) * smoothstep(-y, .05, .15) * (z < -.04))
    m.add(C(fuse(hp, voxel=.020, smooth=4, tris=5200)).brush(face), 'root')
    j = fuse([tube([q_(0, .02, -.14), q_(0, -.18, -.31), q_(0, -.40, -.41)], [(.241, .128), (.213, .107), (.142, .078)], 16, 4)], voxel=.018, smooth=3, tris=1500)
    m.add(C(j).brush(lambda t: (coat(t), t.paint('#4a0c14', smoothstep(t.n[:, 2] - t.n[:, 1] * .4, .55, .85)))), 'root')
    m.add(tube([q_(0, .0, -.14), q_(0, -.18, -.235), q_(0, -.36, -.31)], [(.128, .043), (.121, .04), (.057, .026)], 12, 4).paint('#b83a44').use('cloth').surface('smooth'), 'root')
    IV = dict(cols=('#c8b480', '#fff4d8', '#ffffff'))
    for q in (1, -1):
        thorn(m, q_(q * .078, -.50, -.10), (0, -.12, -1), .263, .037, **IV); thorn(m, q_(q * .072, -.40, -.37), (0, -.25, 1), .213, .031, **IV)
        for i in range(3): thorn(m, q_(q * (.04 + .045 * i), -.515 + .035 * i * i * .4, -.115), (0, -.05, -1), .071, .018, **IV)
        g = tube([q_(q * .075, -.282, .098), q_(q * .125, -.262, .118), q_(q * .178, -.205, .140)], [.005, .031, .005], 8, 4); m.add(g.paint('#ffc23a').use('glow:#ffc23a'), 'root')
    # paws, claws, tail
    for q in (1, -1):
        k = .12 * q
        for x in (-.075, -.025, .025, .075): thorn(m, (q * .36 + x, -2.17 - k, 1.44), (x * 1.5, -1, -.35), .17, .022, bend=(0, 0, -.05), **IV)
    m.add(C(tube([(0, 1.36, 1.50), (.10, 1.80, 1.70), (.18, 2.20, 2.05), (.05, 2.45, 2.55), (-.20, 2.42, 2.98)], [.085, .055, .045, .040, .035], 12, 6)).brush(coat), 'root')
    r = np.random.RandomState(4)
    # the mane: one clean ball of seeds behind the face, open on the lee side
    O = H + A_(0, .40, .06); n = 190
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = A_(math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z)
        if d[1] < -.62 or (d[1] > .70 and d[2] < .2): continue                  # the face stays free, the neck too
        L = .86 + .10 * (i % 3); tuft(m, O + d * .22, d, L - .22, .20, 11, stalk=False)
    m.add(C(ball((.60, .50, .60), 26, 18).move(*(O + A_(0, .10, 0)))).brush(lambda t: (t.paint('#6a5030'), t.shade(.6, smoothstep(t.noise(.07, 3, 2), .0, .6), '#24160a'))), 'root')
    for i in range(34):                                                         # and what the wind has taken
        u = (i + .5) / 34; c = A_(.18 * sin(7 * u) + r.normal(0, .16 + .22 * u), -.75 + 3.3 * u ** .9, 2.75 + .55 * u + .30 * sin(3 * u) + r.normal(0, .14 + .16 * u))
        d = unit(A_(r.normal(0, .3), 1, .45 + r.normal(0, .3))); tuft(m, c, d, .26, .15, 10)


@draft
def taraxleon_b(m):
    """A dandelion as a floating lantern: every seed is a spear, and the first have already flown."""
    O = A_(0, 0, 2.6); n = 96; r = np.random.RandomState(2)
    SP = lambda b: bladeart(b, ('#8a5a1a', '#e8b84a', '#ffeaa8', '#ffffff'), None)

    def spear(p, d, k=1.):
        p, d = A_(*p), unit(d)
        m.add(tube([p, p + d * 1.12 * k], [.017, .014], 6, 1).paint('#2a2414').use('bone').surface('smooth'), 'root')
        x = unit(np.cross(d, (.3, .2, .9)))
        m.add(blade([p + d * 1.02 * k, p + d * 1.14 * k, p + d * 1.28 * k, p + d * 1.56 * k], .060, .028, up=tuple(x), art=SP, prof=(.4, 1., .7, 0), res=3, sides=8), 'root')
        tuft(m, p + d * .60 * k, d, .26 * k, .24, 12, stalk=False)
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = A_(math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z)
        if d @ unit((-.55, -.60, -.35)) > .80 or d[2] < -.90: continue              # a gap where the volley left
        spear(O + d * .30, d)
    for i in range(6):
        d = unit(A_(-.55, -.60, -.35) + r.normal(0, .11, 3)); spear(O + d * (1.35 + .27 * i) + r.normal(0, .26, 3), d, .92)
    m.add(lit(ball(.36, 32, 22).move(*O), '#fffdf0', '#ffb52e', O + A_(-.08, -.16, .1), .46), 'root')
    for i in range(6):                                                         # the cage of sepals that holds the light
        a = 2 * pi * i / 6; d = A_(sin(a), -cos(a), 0)
        m.add(blade([O - UP * .50, O - UP * .36 + d * .34, O + d * .48 - UP * .02, O + d * .40 + UP * .34], .10, .03, up=tuple(d), art=lambda b: bladeart(b, ('#04130d', '#0f3a26', '#2f7040', '#8ab860'), '#e8c060'), prof=(.7, 1., .8, 0)), 'root')
    m.add(C(tube([O - UP * .42, O + A_(.02, .02, -1.0), O + A_(.14, .06, -1.6), O + A_(-.02, .10, -2.05), O + A_(-.26, .06, -2.10), O + A_(-.30, .0, -1.90)], [.10, .066, .060, .052, .040, .006], 14, 7, sharp=180)).brush(grain(('#04130d', '#1c4a2c', '#6a9a50'), .05)), 'root')
    LF = lambda b: bladeart(b, ('#04130d', '#0f3a26', '#2f7040', '#7ab050'), '#e8c060', wide=.013)
    for q, z, L in ((1, -1.05, .95), (-1, -1.28, .80), (1, -1.55, .60)):
        o = O + A_(.03, .03, z); m.add(blade([o, o + A_(q * L * .35, -.05, .20), o + A_(q * L * .75, -.08, .12), o + A_(q * L, -.10, -.22)], .13, .028, up=(0, -.3, 1), art=LF, prof=(.4, 1., .75, 0)), 'root')


CARD['taraxleon_a'] = dict(yaw=52, pitch=-4, accent='#fff0c0')
CARD['taraxleon_b'] = dict(yaw=20, pitch=0, accent='#ffd070')


# ================================================================ bambusar
CANE = ('#030a06', '#0c2416', '#1f5230', '#5a9a4a')


def rod(m, pts, r0, step, cols=CANE, gold='#e8b84a', sides=16, prof=None):
    """A body of bamboo along any curve: joint after joint, a double golden ring at each."""
    P = spline(np.array(pts, float), 40); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = d[-1]
    z = np.unique(np.concatenate([np.linspace(0, L, int(L / .07)), *[np.array([-.05, -.025, -.008, .008, .025, .05]) + n for n in np.arange(step, L - .05, step)]])); z = z[(z >= 0) & (z <= L)]
    n = np.round(z / step) * step; k = np.where((n > .01) & (n < L - .05), np.exp(-((z - n) / .022) ** 2), 0)
    q = z / L; R = r0 * (np.interp(q, *prof) if prof else 1) * (1 + .17 * k) * (1 - .05 * np.sin(pi * ((z / step) % 1)))
    g = tube(np.stack([np.interp(z, d, P[:, i]) for i in range(3)], 1), R, sides, 1, sharp=180)

    def art(t):
        u = (t.z / step) % 1; e = np.abs(((t.z / step) + .5) % 1 - .5) * step; a = np.arctan2(t.y, t.x)
        t.paint(t.ramp(t.n[:, 2] * .35 + .5 + .18 * (.5 - u), [(.1, cols[0]), (.4, cols[1]), (.7, cols[2]), (1, cols[3])]))
        f = t.noise(.05, 7, 2, on=(np.cos(a) * .3, np.sin(a) * .3, t.z), stretch=(1, 1, 9)); t.shade(.35, smoothstep(f, .2, .8), cols[0])
        t.shade(.7, smoothstep(-e, -.10, -.03), cols[0]).paint(gold, smoothstep(-e, -.034, -.024)).shade(.8, smoothstep(-e, -.008, -.003), '#2a1606').shade(.5, smoothstep(t.hollow, .3, .95), cols[0])
    m.add(C(g).brush(art), 'root')
    return P, d


@draft
def bambusar_a(m):
    """A long eastern dragon whose body is one unending bamboo cane, its mane the leaves."""
    PT = [(-2.05, 1.30, 1.25), (-1.50, 1.20, .70), (-.55, 1.00, .50), (.45, .80, .72), (1.15, .55, 1.32), (1.05, .25, 2.05), (.35, .05, 2.45), (-.42, -.05, 2.75), (-.72, -.20, 3.35), (-.35, -.50, 3.90), (-.20, -.95, 4.05), (-.42, -1.35, 3.98)]
    P, d = rod(m, PT, .235, .36, prof=([0, .10, .30, .60, .85, 1.], [.22, .55, .92, 1.08, .92, .74]))
    N_ = len(P); LF = lambda b: bladeart(b, ('#06200f', '#1c5a2c', '#5a9a3c', '#d8e88a'), None)
    at = lambda q: (P[int(q * (N_ - 2))], unit(P[int(q * (N_ - 2)) + 1] - P[int(q * (N_ - 2))]))
    for i in range(30):                                                         # a crest of leaves along the whole back
        q = .05 + .80 * i / 29; p, t_ = at(q); s_ = 1 if i % 2 else -1
        up = unit(UP - t_ * t_[2]) if abs(t_[2]) < .92 else unit(A_(p[0], 0, 0) * -1); sd = np.cross(t_, up) * s_
        r = .235 * np.interp(q, [0, .10, .30, .60, .85, 1.], [.22, .55, .92, 1.08, .92, .74]); L = .40 + .22 * sin(pi * q); o = p + up * r * .75
        m.add(blade([o, o + up * L * .45 - t_ * L * .15 + sd * .06, o + up * L * .72 - t_ * L * .60 + sd * .14, o + up * L * .66 - t_ * L * 1.15 + sd * .18], .075, .02, up=tuple(np.cross(up, t_)), art=LF, prof=(.4, 1., .7, 0), res=4, sides=8), 'root')
    p, t_ = at(0.)
    for k in range(7):                                                          # tail: a fan of long leaves
        a = math.radians(-54 + 18 * k); u = unit(-t_ * cos(a) + unit(np.cross(t_, (0, 1, 0))) * sin(a)); L = 1.05 - .10 * abs(k - 3)
        m.add(blade([p, p + u * L * .4, p + u * L * .75 + UP * .05, p + u * L - UP * .05], .10, .022, up=(0, -1, .1), art=LF, prof=(.35, 1., .7, 0)), 'root')
    fr = D.Frame(A_(-.60, -1.72, 4.10), 1.18, -12, (-.55, -1, 0))
    h0 = len(m.parts); m.bone('head', fr(0, -.1, 0), fr(0, .5, 0), 'root'); m.bone('jaw', fr(0, -.16, -.08), fr(0, .5, -.12), 'root')
    SK = [(-.46, .13, (.11, .11), (.17, .00), (.13, -.12), (.08, -.16), -.17), (-.20, .235, (.15, .21), (.245, .05), (.21, -.13), (.13, -.16), -.14), (.04, .250, (.16, .235), (.255, .08), (.215, -.10), (.15, -.12), -.09),
          (.26, .190, (.125, .18), (.190, .07), (.185, -.075), (.12, -.08), -.05), (.52, .150, (.095, .140), (.145, .05), (.145, -.065), (.09, -.07), -.04), (.80, .165, (.095, .150), (.145, .05), (.135, -.08), (.08, -.08), -.05),
          (.98, .12, (.075, .105), (.105, .01), (.095, -.11), (.05, -.11), -.085), (1.04, .02, (.03, .015), (.04, -.02), (.03, -.09), (.02, -.09), -.085)]
    JW = [(-.30, -.05, (.11, -.06), (.150, -.12), (.115, -.20), (.06, -.225), -.23), (-.02, -.09, (.14, -.09), (.185, -.13), (.14, -.22), (.07, -.245), -.25), (.26, -.075, (.11, -.07), (.150, -.105), (.115, -.175), (.06, -.195), -.20),
          (.60, -.065, (.085, -.06), (.120, -.09), (.09, -.150), (.05, -.165), -.17), (.86, -.075, (.065, -.07), (.095, -.095), (.07, -.145), (.04, -.155), -.16), (.96, -.085, (.03, -.085), (.045, -.10), (.03, -.13), (.02, -.135), -.138)]

    def face(t, x, f, z):
        for q in (.46, .70, .90): t.paint('#e8b84a', smoothstep(-np.abs(f - q), -.022, -.014) * (t.n @ fr.z > .1)).raise_(.012, smoothstep(-np.abs(f - q), -.03, -.01) * (t.n @ fr.z > .1))
    helmhead(m, fr, SK, JW, cols=CANE, over=face, eye=(.225, .115, .120), eyel=.19, eyeh=.070, fall=22, tris=4600, throat=('#6a5a1e', '#c8b060', '#f0e0a0'), mouth='#4a0a14',
             up_teeth=((.88, .15, .026), (.72, .085, .020), (.56, .12, .023), (.40, .07, .018)), low_teeth=((.80, .12, .022), (.60, .075, .018), (.42, .06, .016)))
    openjaw(m, h0, fr, 28)
    HP = lambda *q: fr(*q)
    for q in (1, -1):                                                           # antlers: twigs of cane; whiskers; mane of leaves
        rod(m, [HP(q * .11, -.05, .22), HP(q * .26, -.35, .52), HP(q * .40, -.80, .74), HP(q * .46, -1.25, 1.10)], .062, .20, ('#4a3208', '#a87a24', '#e8c868', '#fff0b8'), '#5a3a10', 10, ([0, 1], [1, .35]))
        rod(m, [HP(q * .29, -.42, .57), HP(q * .46, -.40, .82), HP(q * .52, -.52, 1.14)], .046, .17, ('#4a3208', '#a87a24', '#e8c868', '#fff0b8'), '#5a3a10', 10, ([0, 1], [1, .35]))
        m.add(tube([HP(q * .12, .86, -.02), HP(q * .40, 1.02, .12), HP(q * .62, .70, .34), HP(q * .86, .20, .22), HP(q * 1.10, -.25, .42)], [.030, .024, .018, .012, .003], 8, 6, sharp=180).paint('#e8c868').use('bone').surface('smooth'), 'root')
        for i, (x, z, L) in enumerate(((.10, .20, 1.05), (.20, .10, 1.15), (.25, -.02, 1.10), (.23, -.14, .95), (.15, -.21, .75))):
            m.add(blade([HP(q * x, -.12, z), HP(q * (x + .16), -.40, z + .06), HP(q * (x + .24), -.40 - L * .45, z + .02), HP(q * (x + .20), -.40 - L * .85, z - .16)], .115, .026, up=tuple(fr.dir(q, .1, .6)), art=LF, prof=(.4, 1., .75, 0)), 'root')
    for q, (x_, bk) in ((.60, (1, .0)), (.60, (-1, .1)), (.30, (1, .0)), (.30, (-1, .1))):   # four thin legs that grasp the air
        p, t_ = at(q); sd = A_(0, -x_, 0); o = p + sd * .12 - UP * .08
        K_ = [o, o + sd * .30 + A_(-.22, 0, -.34), o + sd * .42 + A_(.10, -.10, -.66), o + sd * .48 + A_(-.06, -.16, -.86)]
        rod(m, K_, .088, .22, sides=12, prof=([0, 1], [1.1, .7]))
        for k in range(4):
            a = math.radians(-60 + 40 * k); u = unit(A_(sin(a), -cos(a) * .8, -.55)); thorn(m, K_[-1], u, .30, .036, bend=(0, 0, -.10), cols=('#2a1606', '#e8b84a', '#fff4d0'))


@draft
def bambusar_b(m):
    """An organ gun: nine bamboo barrels spread like a fan, a lance ready in every one."""
    O, F = A_(0, .55, 1.15), unit((0, -.62, 1)); X = A_(1, 0, 0); U = np.cross(X, F); U = U if U[2] > 0 else -U
    GOLDC = ('#3a2208', '#8a5a1a', '#d8a03a', '#ffe48a')
    for ring_, (n_, sp, L, r, off) in enumerate(((9, 14.5, 2.75, .125, 0.), (8, 14.5, 1.85, .105, -.26))):
        for i in range(n_):
            a = math.radians(sp * (i - (n_ - 1) / 2)); d = unit(F * cos(a) + X * sin(a)); o = O + U * off + d * .30; l_ = L * (1 - .10 * abs(i - (n_ - 1) / 2) / 4)
            rod(m, [o, o + d * l_ * .5, o + d * l_], r, .36, CANE, '#e8b84a', 16, ([0, .08, 1], [.8, 1.05, .92]))
            e = o + d * l_; x = unit(np.cross(d, UP)); y = np.cross(d, x)
            m.add(C(ring(r * .80, r * .22, 24, 8).aim(e, d)).brush(lambda t: t.paint('#f0d890')), 'root')
            m.add(lit(lathe([(0, .02), (r * .74, .015), (r * .74, -.02)], 20, 1, 180).aim(e + d * .012, d), '#e8fff0', '#4dffa0', e, r * .9), 'root')
            m.add(blade([e, e + d * .16, e + d * .34, e + d * .74], .088 * r / .125, .040, up=tuple(U), art=lambda b: bladeart(b, ('#6a7a5a', '#c8d0b8', '#f0f4e4', '#ffffff'), '#4dffa0', wide=.012), prof=(.35, 1., .75, 0), res=4, sides=8), 'root')
    tw = np.stack([(1 - .13 * (1 - np.abs(cos(a * 2.5)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 30, endpoint=False)]], 1)
    for k in range(4):                                                          # rope round the breech
        m.add(C(ring(.36, .062, 40, 10).aim(O + F * (.02 + .115 * k) + U * .10, F)).brush(lambda t: (t.paint('#5a3424'), t.shade(.8, smoothstep(np.abs(((np.arctan2(t.y, t.x) * 14 / (2 * pi)) + t.z * 6) % 1 - .5), .28, .5), '#140806'))), 'root')
    m.add(C(ball((.40, .44, .42), 20, 14).move(*(O - F * .08 + U * .08))).brush(grain(('#0d0705', '#3a241a', '#7a5a40'), .05)), 'root')
    for q in (1, -1):                                                           # trestle of crossed canes
        rod(m, [O + A_(q * .20, .05, .05), O + A_(q * .62, -.35, -.55), O + A_(q * .98, -.70, -1.13)], .105, .30, CANE, sides=14)
        rod(m, [O + A_(q * .20, .0, .0), O + A_(q * .50, .50, -.55), O + A_(q * .78, 1.0, -1.13)], .105, .30, CANE, sides=14)
        HK = lambda b: bladeart(b, ('#1c0f1e', '#4a2c40', '#94683e', '#e8c878'), '#ffe8a8', wide=.014)
        m.add(blade([O + A_(q * .30, -.10, -.10), O + A_(q * .72, -.25, .05), O + A_(q * 1.10, -.05, .10), O + A_(q * 1.45, .35, .42)], .26, .04, up=(0, -.6, .8), art=HK, prof=(.5, 1., .8, 0)), 'root')


CARD['bambusar_a'] = dict(yaw=8, pitch=0, accent='#ffe08a')
CARD['bambusar_b'] = dict(yaw=22, pitch=4, accent='#4dffa0')


# ================================================================ cucurbaron
RIND_ = ('#050303', '#140c0a', '#2e1c14', '#6a4028')


def pumpkin(m, O, R, H, N=12, holes=None, cols=RIND_, hot='#ff7a12', na=12, nu=40):
    """A dark ribbed pumpkin. holes(a, z): True where the shell is cut open and the fire inside shows."""
    O = A_(*O); NA = N * na; a = np.linspace(0, 2 * pi, NA, endpoint=False); V = []
    for q in np.linspace(.10, pi - .10, nu):
        k = np.abs(((a * N / (2 * pi)) + .5) % 1 - .5) * 2; r = (1 - .20 * math.sin(q) ** .6 * smoothstep(k, .15, 1.) ** 1.6) * math.sin(q) ** .72 * R
        V.append(np.stack([r * np.sin(a), -r * np.cos(a), np.full(NA, H * math.cos(q) - .10 * H * math.exp(-(q / .4) ** 2))], 1))
    V = np.array(V); f = []
    for j in range(nu - 1):
        for i in range(NA):
            i2 = (i + 1) % NA; am = a[i] + pi / NA; zm = (V[j][i][2] + V[j + 1][i][2]) / 2
            if holes and holes((am + pi) % (2 * pi) - pi, zm / H): continue
            f.append((j * NA + i, (j + 1) * NA + i, (j + 1) * NA + i2, j * NA + i2))
    g = Geo(V.reshape(-1, 3) + O, f, sharp=180); g.p0 = V.reshape(-1, 3).copy()
    if ((g.normals() * V.reshape(-1, 3)).sum(1)).mean() < 0: g.f = [q[::-1] for q in g.f]

    def skin(t):
        b = np.arctan2(t.x, -t.y); k = np.abs(((b * N / (2 * pi)) + .5) % 1 - .5) * 2; n = t.noise(.16, 6, 3)
        t.paint(t.ramp(t.n[:, 2], [(-1, cols[0]), (0, cols[1]), (1, cols[2])])).light(.4, smoothstep(-k, -.35, 0) * smoothstep(t.n[:, 2], -.5, .8), cols[3]).shade(.9, smoothstep(k, .5, 1), cols[0]).shade(.3, smoothstep(n, .1, .7), cols[0])
        t.paint(hot, smoothstep(k, .90, .985) * smoothstep(-np.abs(t.z / H), -.80, -.5))
    m.add(C(g).brush(skin), 'root')
    c = ball((R * .86, R * .86, H * .88), 36, 24).move(*O)
    c.col[:, :3] = mix('#fff0a0', hot, smoothstep(np.abs(c.v[:, 2] - O[2] + H * .35) / H, .0, .9)); m.add(c.use('glow:' + hot), 'root')


@draft
def cucurbaron_a(m):
    """A black pumpkin as a coach on wheels of thorn; fire inside, and nobody drives."""
    O = A_(0, .10, 1.72)
    arch = lambda b, z, c, w, lo, hi: np.abs(b - c) < w * (1 if z < hi - .18 else math.sqrt(max(0, 1 - ((z - hi + .18) / .18) ** 2))) and lo < z < hi

    def holes(b, z):
        for c in (-pi / 2, pi / 2):
            if arch(b, z, c, .30, -.42, .46) and abs(b - c) > .030 and abs(z + .02) > .028: return True
            for e in (-.80, .80):
                if arch(b, z, c + e, .17, -.05, .42) and abs(b - c - e) > .024: return True
        return arch(b, z, 0, .24, -.05, .42) and abs(b) > .024
    pumpkin(m, O, 1.10, .92, 12, holes, na=26, nu=120)
    VN = ('#050805', '#16241a', '#4a6a3c')
    m.add(C(tube([O + UP * .78, O + A_(0, .04, 1.05), O + A_(.10, .20, 1.32), O + A_(.34, .42, 1.42), O + A_(.44, .56, 1.24), O + A_(.30, .50, 1.12)], [.21, .125, .10, .075, .05, .01], 14, 6, sharp=180)).brush(grain(VN, .05)), 'root')
    for i in range(12):
        a = 2 * pi * (i + .5) / 12; d = A_(sin(a), -cos(a), 0); thorn(m, O + d * .46 + UP * .80, unit(d * .8 + UP), .42, .055, bend=tuple(UP * .10), cols=('#140c0a', '#c85a14', '#ffd890'))
    TW = dict(cols=('#140c0a', '#8a4a1c', '#ffd890'))
    for y, R in ((-1.12, .70), (1.18, .98)):                                    # the wheels: bent vines, thorns outside
        for q in (1, -1):
            C_ = A_(q * 1.18, y, R + .02); P = [C_ + A_(q * .03 * sin(5 * b), sin(b), cos(b)) * [1, R * .86, R * .86] for b in np.linspace(0, 2 * pi, 49)]
            m.add(C(tube(P, .070, 10, 1, sharp=180)).brush(grain(VN, .04)), 'root')
            m.add(C(tube([p + (p - C_) * .07 + A_(q * .05 * sin(9 * i), 0, 0) for i, p in enumerate(P)], .036, 8, 1, sharp=180)).brush(grain(VN, .04)), 'root')
            m.add(C(ball((.13, .15, .15), 14, 10).move(*(C_ + A_(q * .03, 0, 0)))).brush(grain(VN, .04)), 'root')
            m.add(lit(ball((.05, .075, .075), 12, 8).move(*(C_ + A_(q * .14, 0, 0))), '#fff0a0', '#ff7a12', C_ + A_(q * .19, 0, 0), .09), 'root')
            for i in range(8):
                b = 2 * pi * i / 8; e = A_(0, sin(b), cos(b)); m.add(C(tube([C_ + e * .10, C_ + e * R * .45 + A_(0, cos(b), -sin(b)) * .06, C_ + e * R * .84], [.050, .034, .044], 8, 4)).brush(grain(VN, .04)), 'root')
            for i in range(14):
                b = 2 * pi * (i + .5) / 14; e = A_(0, sin(b), cos(b)); t_ = A_(0, cos(b), -sin(b)); thorn(m, C_ + e * R * .92, unit(e + t_ * .35), .24, .040, bend=tuple(t_ * .05), **TW)
        m.add(C(tube([A_(-1.18, y, R + .02), A_(-.5, y, R + .06), A_(.5, y, R + .06), A_(1.18, y, R + .02)], [.06, .08, .08, .06], 10, 3)).brush(grain(VN, .05)), 'root')
    for q in (1, -1):                                                           # the frame: vines that carry the fruit, curled in front
        m.add(C(tube([A_(q * .42, 1.55, 1.30), A_(q * .50, 1.15, .92), A_(q * .56, .20, .74), A_(q * .50, -.85, .72), A_(q * .42, -1.55, 1.02), A_(q * .36, -1.85, 1.52), A_(q * .34, -1.62, 1.82), A_(q * .34, -1.44, 1.62), A_(q * .34, -1.56, 1.50)], [.05, .10, .115, .11, .095, .075, .055, .035, .008], 12, 7, sharp=180)).brush(grain(VN, .05)), 'root')
        L_ = A_(q * .62, -1.34, 1.62); m.add(C(tube([A_(q * .42, -1.50, 1.05), A_(q * .60, -1.44, 1.55), A_(q * .66, -1.36, 1.92), L_ + UP * .20], [.045, .036, .028, .018], 8, 5)).brush(grain(VN, .04)), 'root')
        pumpkin(m, L_, .17, .15, 8, lambda b, z: abs(((b * 8 / (2 * pi)) + .5) % 1 - .5) < .28 and abs(z) < .55, na=8, nu=16)


@draft
def cucurbaron_b(m):
    """A tall scarecrow in a long torn coat; in the hood only embers, in his hands a scythe taller than himself."""
    CT = ('#050304', '#170f10', '#33221e', '#6a4632')
    body = tube([(.05, .10, .05), (.04, .06, .7), (0, .02, 1.4), (0, 0, 2.0), (0, -.02, 2.45), (0, -.05, 2.72)], [(.40, .34), (.34, .30), (.25, .21), (.26, .20), (.33, .22), (.14, .13)], 24, 6)

    def cloth(t):
        f = t.noise(.05, 4, 2, stretch=(1, 1, 8)); t.paint(t.ramp(t.wz, [(0, CT[1]), (2.7, CT[2])])).shade(.6, smoothstep(f, .05, .7), CT[0]).light(.25, smoothstep(-f, .2, .8), CT[3]).shade(.6, smoothstep(t.hollow, .3, .95), CT[0])
    m.add(C(body).brush(cloth), 'root')
    W_ = A_(.42, .26, 0)                                                        # the wind
    PN = lambda b: bladeart(b, (CT[1], CT[1], CT[2], '#4a3026'), '#c8641c', wide=.010)
    for rg, (n_, z0, r0, r1, w, L) in enumerate(((11, 1.95, .22, .70, .21, 1.90), (10, 2.62, .24, .62, .22, 1.05))):
        for i in range(n_):
            a = 2 * pi * (i + .5 * rg) / n_; d = A_(sin(a), -cos(a), 0); k = .92 + .12 * ((i * 5) % 4) / 3
            if rg == 0 and abs(math.atan2(sin(a), cos(a))) < .25: continue
            P = [d * r0 + UP * z0, d * (r0 * .5 + r1 * .5) + UP * (z0 - L * .36 * k), d * r1 * .92 + UP * (z0 - L * .72 * k) + W_ * .35, d * (r1 + .18) + UP * max(z0 - L * k, .05) + W_ * (1.0 if rg == 0 else .55)]
            m.add(blade(P, w, .026, up=tuple(d), art=PN, prof=(.65, 1., .95, .7, .06)), 'root')
    # the hood, deep and empty
    hd = fuse([ball((.25, .27, .30), 18, 12).move(0, -.08, 3.00), tube([(0, .05, 3.18), (.03, .26, 3.36), (.12, .52, 3.36), (.24, .74, 3.18)], [.19, .12, .07, .01], 12, 5)], voxel=.024, smooth=3, tris=2600)
    HO = [(-.17, 3.10), (-.10, 3.22), (0, 3.27), (.10, 3.22), (.17, 3.10), (.15, 2.90), (0, 2.76), (-.15, 2.90)]
    m.add(C(hd).brush(lambda t: (cloth(t), t.paint('#c8641c', t.shape(HO, soft=.006, grow=.018) * smoothstep(-t.wy, .12, .18)), t.paint('#020101', t.shape(HO, soft=.006) * smoothstep(-t.wy, .12, .18)))), 'root')
    r = np.random.RandomState(3)
    for q in (1, -1):
        g = tube([(q * .035, -.352, 3.005), (q * .078, -.350, 3.030), (q * .120, -.322, 3.062)], [.004, .020, .003], 8, 4); m.add(g.paint('#ff9a2a').use('glow:#ff9a2a'), 'root')
    for i in range(9):                                                          # a broad collar of withered pumpkin leaf
        a = 2 * pi * (i + .5) / 9; d = A_(sin(a), -cos(a), 0)
        m.add(armour([d * .10 + UP * 2.80, d * .32 + UP * 2.80, d * .54 + UP * 2.62, d * .74 + UP * 2.34], d * .5 + UP, .40, cup=-2.2, thick=.022, cols=('#140a04', '#4a2208', '#9a4a10', '#e08a24'), trim='#ffc860', n=10, k=9), 'root')
    d = unit(A_(.30, -.05, 1)); c_ = A_(-.62, -.62, 1.85)                        # the scythe
    hands_ = (c_ + d * .52, c_ - d * .42)
    for q, el, ha in ((1, (.52, -.34, 2.18), hands_[0]), (-1, (-.62, -.05, 2.02), hands_[1])):
        sh = (q * .27, -.02, 2.52); m.add(C(tube([sh, el, ha], [.155, .125, .115], 14, 5)).brush(cloth), 'root')
        u = unit(ha - A_(*el))
        for k in range(9):
            b = 2 * pi * k / 9; x = unit(np.cross(u, UP)); y = np.cross(u, x); e = x * cos(b) + y * sin(b); o = ha - u * .16 + e * .08
            m.add(tube([o, o + u * .16 + e * .05, o + u * .28 + e * .12], [.014, .012, .003], 5, 2).paint('#d8a84a').use('bone').surface('smooth'), 'root')
        m.add(C(ball((.085, .095, .085), 12, 8).move(*ha)).brush(grain(('#1a0f08', '#5a3a1e', '#b8864a'), .03)), 'root')
    m.add(C(tube([c_ - d * 1.75, c_ - d * .8 + A_(-.05, 0, 0), c_ + d * .4 + A_(.03, 0, 0), c_ + d * 1.95], [.040, .046, .050, .060], 12, 7)).brush(grain(BARKD, .03)), 'root')
    T_ = c_ + d * 1.88
    SC = lambda b: bladeart(b, ('#0a0606', '#2a1a16', '#6a4a3a', '#d8b890'), '#ff8a1c', wide=.045)
    m.add(blade([T_ + A_(.16, .02, .02), T_ + A_(-.35, -.05, .16), T_ + A_(-.95, -.10, .02), T_ + A_(-1.45, -.12, -.36), T_ + A_(-1.78, -.12, -.92)], .24, .035, up=(0, -1, .05), art=SC, prof=(.55, .95, 1., .72, 0)), 'root')
    m.add(C(ball((.11, .11, .13), 14, 10).move(*T_)).brush(grain(BARKD, .03)), 'root')
    L_ = A_(.50, -.42, 1.45); m.add(C(tube([(.20, -.20, 1.98), (.42, -.36, 1.86), L_ + UP * .24], [.016, .016, .014], 8, 4)).brush(grain(BARKD, .03)), 'root')
    pumpkin(m, L_, .27, .23, 9, lambda b, z: abs(((b * 9 / (2 * pi)) + .5) % 1 - .5) < .27 and abs(z) < .58, na=8, nu=18)


CARD['cucurbaron_a'] = dict(yaw=52, pitch=6, accent='#ff9a3a')
CARD['cucurbaron_b'] = dict(yaw=16, pitch=-5, accent='#ff9a3a')

# ================================================================ fourth round: C and D
def star_(m, p, d, r, n=9, w=.10, col='#fff6da', glow=None):
    """The hair of a seed as one flat star, light enough for the game: two triangles a ray."""
    p, d = A_(*p), unit(d); x = unit(np.cross(d, (.31, .22, .92))); y = np.cross(d, x); V_, f = [p], []
    for i in range(n):
        a = 2 * pi * i / n; u = x * cos(a) + y * sin(a); v = -x * sin(a) + y * cos(a); k = len(V_)
        V_ += [p + u * r * .45 + v * r * w, p + u * r * .45 - v * r * w, p + u * r + d * r * .22]; f += [(0, k, k + 2, k + 1), (0, k + 1, k + 2, k)]
    g = Geo(np.array(V_), f, sharp=180).paint(col); m.add(g.use('glow:' + glow) if glow else g.use('cloth').surface('smooth'), 'root')


DG = ('#020806', '#08241a', '#154a34', '#3f8a5a')


@draft
def taraxleon_c(m):
    """The lion's tooth itself: toothed leaves chase one another as a saw blade round one sun."""
    O, F = A_(0, 0, 2.35), unit((-.05, -1, .14)); X = unit(np.cross(F, UP)); Y = np.cross(X, F); Y = Y if Y[2] > 0 else -Y
    LF = lambda b: bladeart(b, DG, '#f0d890', ribs=5, wide=.018); TT = lambda b: bladeart(b, (DG[1], DG[1], DG[2], '#8ac07a'), '#f0d890', wide=.016)
    n = 7
    for i in range(n):
        a0 = 2 * pi * i / n; at = lambda k, r: O + around(a0 + k * 1.34, X, Y) * r + F * (.16 * sin(pi * k) - .10 * k)
        m.add(blade([at(k, 1.22 + .16 * sin(pi * k) + .20 * k ** 3) for k in (0, .2, .4, .6, .8, 1)], .30, .085, up=tuple(F), art=LF, prof=(.35, .9, 1., .95, .7, 0), res=5), 'root')
        for k, L in ((.24, .72), (.46, .84), (.68, .74)):                       # the teeth: big hooks that all look the same way
            p, q = at(k, 1.40 + .1 * k), around(a0 + k * 1.34, X, Y); t_ = around(a0 + k * 1.34 + pi / 2, X, Y)
            m.add(blade([p - q * .16, p + q * L * .42 + t_ * L * .10, p + q * L * .74 + t_ * L * .42, p + q * L * .84 + t_ * L * .98], .235, .060, up=tuple(F), art=TT, prof=(1., .95, .62, 0)), 'root')
    for k_, (nr, r0, L, w, z) in enumerate(((22, .52, .52, .080, .05), (22, .46, .40, .070, .16), (16, .36, .28, .060, .26))):        # the sun: a dense yellow flower round the light
        for i in range(nr):
            a = 2 * pi * (i + .5 * (k_ % 2)) / nr; q = around(a, X, Y); o = O + q * r0 * .7 + F * z
            m.add(blade([o, o + q * L * .5 + F * .05, o + q * L * .85 + F * (.06 + .05 * k_), o + q * L + F * (.02 + .10 * k_)], w, .022, up=tuple(F), art=lambda b: bladeart(b, ('#7a2c04', '#e88a10', '#ffc62a', '#fff0a0'), None), prof=(.6, 1., .95, .4), res=3, sides=8), 'root')
    m.add(lit(ball((.36, .36, .24), 30, 18).aim(O + F * .22, F), '#fffce0', '#ffbe2a', O + F * .44 + Y * .06, .40), 'root')


@draft
def taraxleon_d(m):
    """A dark bud just opened; in it stands a ball of glowing seeds, ready to go."""
    O = A_(0, 0, 2.75)
    SB = lambda b: bladeart(b, DG, '#f0d890', ribs=6, wide=.020)
    for n_, r1, h, w, out, ph in ((6, 1.12, 1.30, .40, .52, .5), (6, .98, .98, .42, .26, 0.)):              # the bracts that hold the ball
        for i in range(n_):
            a = 2 * pi * (i + ph) / n_ + .35; d = A_(sin(a), -cos(a), 0); b = O - UP * 1.05
            m.add(blade([b + d * .16, b + d * .78 + UP * .28, b + d * r1 + UP * .86, b + d * (r1 + .02) + UP * h * .92, b + d * (r1 + out) + UP * h * 1.18], w, .070, up=tuple(d), art=SB, prof=(.42, .95, 1., .62, 0)), 'root')
    for i in range(8):                                                         # the outer ones already bent back, as on every dandelion
        a = 2 * pi * (i + .5) / 8; d = A_(sin(a), -cos(a), 0); b = O - UP * 1.02
        m.add(blade([b + d * .16, b + d * .62 + UP * .02, b + d * 1.02 - UP * .20, b + d * 1.10 - UP * .62], .175, .045, up=(0, 0, 1), art=SB, prof=(.6, 1., .8, 0)), 'root')
    B_ = O + UP * .34
    m.add(lit(ball(.66, 36, 24).move(*B_), '#fff8d0', '#ffae24', B_ + A_(-.1, -.35, .38), .85), 'root')
    N_ = 96
    for i in range(N_):
        z = 1 - 2 * (i + .5) / N_; a = i * 2.39996; d = A_(math.sqrt(1 - z * z) * cos(a), math.sqrt(1 - z * z) * sin(a), z)
        if d[2] < -.45: continue
        star_(m, B_ + d * 1.00, d, .25, 9, .11, '#fffbe8', '#fff0c0'); m.add(tube([B_ + d * .60, B_ + d * 1.00], [.016, .012], 4, 1).paint('#a85a14').use('bone').surface('smooth'), 'root')
    tw = np.stack([(1 - .10 * (1 - np.abs(cos(a * 3)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 36, endpoint=False)]], 1)
    m.add(matt(tube([A_(.02, .12, 0), A_(-.10, .10, .55), A_(-.04, .02, 1.15), O - UP * 1.12, O - UP * .92], [.34, .24, .21, .25, .34], 16, 6, section=tw, twist=60, sharp=180, cap='flat')).brush(fibre((DG[0], DG[1], '#3a6a48'), .06)), 'root')
    TT = lambda b: bladeart(b, DG, '#f0d890', ribs=4, wide=.018)
    for i in range(6):                                                         # the rosette: few leaves, each with two big teeth on both sides
        a = 2 * pi * i / 6 + .3; d = A_(sin(a), -cos(a), 0); s_ = A_(cos(a), sin(a), 0); L = 1.45
        P = [d * .18 + UP * .10, d * L * .4 + UP * .40, d * L * .78 + UP * .24, d * L + UP * .04]; m.add(blade(P, .17, .045, up=(0, 0, 1), art=TT, prof=(.5, 1., .85, 0)), 'root')
        for k, w_ in ((.45, .36), (.72, .30)):
            for q in (1, -1):
                p = d * L * k + UP * (.40 if k < .5 else .29); m.add(blade([p, p + s_ * q * w_ * .6 - d * .04 - UP * .03, p + s_ * q * w_ - d * .20 - UP * .12], .13, .03, up=(0, 0, 1), art=TT, prof=(1., .8, 0), res=4, sides=8), 'root')


CARD['taraxleon_c'] = dict(yaw=20, pitch=-2, accent='#ffd060')
CARD['taraxleon_d'] = dict(yaw=20, pitch=-2, accent='#ffd070')

SHE = ('#0a0610', '#24142a', '#4a2c40', '#a8784a')


@draft
def bambusar_c(m):
    """One bamboo shoot as tall as a tower; its dark sheaths peel off, and inside it is only light."""
    H_ = 4.7
    prof = [(0, 0), (.44, .02), (.50, .5), (.46, 1.4), (.38, 2.4), (.26, 3.4), (.12, 4.15), (0, 4.55)]
    zs = np.unique(np.concatenate([np.linspace(0, 4.55, 40), *[np.array([-.05, -.02, .0, .02, .05]) + q for q in np.arange(.55, 4.3, .52)]]))
    nd = np.max([np.exp(-((zs - q) / .03) ** 2) for q in np.arange(.55, 4.3, .52)], 0); rz = np.interp(zs, [q[1] for q in prof], [q[0] for q in prof]) * (1 + .10 * nd); rz[[0, -1]] = 0
    g = lathe(list(zip(rz, zs)), 30, 1, 180); u = np.max([np.exp(-((g.v[:, 2] - q) / .045) ** 2) for q in np.arange(.55, 4.3, .52)], 0)
    c = mix('#6fcf5a', '#f8ffe6', smoothstep(g.v[:, 2], .0, 3.0)); g.col[:, :3] = c * (1 - .75 * u[:, None]) + rgb('#2f8a3a') * .75 * u[:, None]; m.add(g.use('glow:#a8ef74'), 'root')
    SH_ = lambda t: (.86 + .14 * np.sin(pi * np.clip(t, 0, 1))) * np.maximum(1 - (np.maximum(t - .34, 0) / .66) ** 1.55, 0) ** .92
    R = lambda z: np.interp(z, [q[1] for q in prof[1:]], [q[0] for q in prof[1:]])
    n, F_ = 15, math.radians(22)
    for i in range(n):                                                         # sheath over sheath, left, right and behind: in front the light stands free like a blade
        z0 = .02 + 3.20 * (i / (n - 1)) ** .95; a = F_ + math.radians((84, -84, 180)[i % 3]); d = A_(sin(a), -cos(a), 0); k = 1 - i / (n - 1); r = R(z0) + .09 + .03 * k; L = 1.40 - .34 * (i / n)
        out = .20 + .62 * k ** .8
        P = [d * r * .92 + UP * z0, d * (r + .07) + UP * (z0 + L * .34), d * (r + .10 + out * .34) + UP * (z0 + L * .70), d * (r + out) + UP * (z0 + L * .98), d * (r + out * 1.42) + UP * (z0 + L * 1.04)]
        W = 2.05 * (r + .05); lay = Lay(P, d, -1 / (r + .22), None, 0, W)
        m.add(strip(lay, d, W, SH_, thick=.06, n=15, k=13).use('cloth').brush(armourart(lay.L, W, SH_, cols=SHE, trim='#f0cc7a', wide=.028, ribs=9, inner=.05)), 'root')
    for a in (F_ + 1.75, F_ - 1.75, F_ + pi):                                   # the point: three last sheaths, nearly shut
        d = A_(sin(a), -cos(a), 0); m.add(blade([d * .20 + UP * 3.35, d * .22 + UP * 3.95, d * .10 + UP * 4.5, d * .06 + UP * 5.05], .24, .05, up=tuple(d), art=lambda b: bladeart(b, SHE, '#f0cc7a', wide=.018), prof=(.8, 1., .6, 0)), 'root')
    g = roots(m, (0, 0, 0), 'root', 8, 1.15, .20, .2)


@draft
def bambusar_d(m):
    """A giant bamboo bent into a bow; nobody draws it, and on it lies an arrow of light."""
    CN = ('#04100a', '#0e2c1c', '#236040', '#6aa85a')
    B = [(0, .95, .10), (0, .30, .55), (0, -.42, 1.25), (0, -.78, 2.30), (0, -.42, 3.35), (0, .30, 4.05), (0, 1.02, 4.42)]
    rod(m, B, .215, .42, CN, '#e8b84a', 18, ([0, .14, .5, .86, 1], [.92, 1., 1.08, .74, .30]))
    for dx in (.20, -.20):                                                     # two slimmer canes lashed to its back
        rod(m, [(dx * .8, .12, .72), (dx, -.52, 1.42), (dx, -.86, 2.30), (dx, -.52, 3.18), (dx * .8, .10, 3.86)], .115, .36, CN, '#e8b84a', 14, ([0, .5, 1], [.6, 1., .6]))
    for z0, k in ((2.30, 6), (1.18, 3), (3.42, 3)):                            # rope where the hand would be, and twice more
        c = A_(0, np.interp(z0, [q[2] for q in B], [q[1] for q in B]), z0); T = unit(A_(0, np.interp(z0 + .1, [q[2] for q in B], [q[1] for q in B]) - np.interp(z0 - .1, [q[2] for q in B], [q[1] for q in B]), .2))
        for i in range(k):
            m.add(matt(ring(.35 if k > 3 else .30, .052, 34, 9).scale(1.05, .82, 1).aim(c + T * (i - (k - 1) / 2) * .10 - A_(0, .02, 0), T)).brush(lambda t: (t.paint('#5a3424'), t.shade(.8, smoothstep(np.abs(((np.arctan2(t.y, t.x) * 14 / (2 * pi)) + t.z * 6) % 1 - .5), .28, .5), '#140806'))), 'root')
    NK_ = A_(0, 2.05, 2.30)                                                    # the string, drawn back
    for e in (A_(0, .72, .34), A_(0, .98, 4.40)):
        m.add(tube([e, NK_], .022, 6, 1).paint('#f4ffd8').use('glow:#c8ff8a'), 'root')
    TP = A_(0, -2.25, 2.30)
    g = tube([NK_, A_(0, .4, 2.30), TP + A_(0, .5, 0)], [.050, .060, .066], 12, 4); m.add(lit(g, '#fbffe8', '#b4f56a', (0, 0, 2.30), 2.2), 'root')
    for q in range(4):                                                         # head and feathers of the same light
        a = pi / 4 + q * pi / 2; x = A_(cos(a), 0, sin(a))
        m.add(lit(blade([TP + A_(0, .62, 0), TP + A_(0, .52, 0) + x * .13, TP + A_(0, .22, 0) + x * .07, TP - A_(0, .32, 0)], .15, .05, up=tuple(np.cross(x, (0, 1, 0)))), '#fbffe8', '#b4f56a', TP, .7), 'root')
        m.add(lit(blade([NK_ - A_(0, .75, 0), NK_ - A_(0, .48, 0) + x * .22, NK_ - A_(0, .10, 0) + x * .30, NK_ + A_(0, .26, 0) + x * .24], .12, .02, up=tuple(np.cross(x, (0, 1, 0)))), '#e8ffc0', '#8fd84a', NK_, .8), 'root')
    LF = lambda b: bladeart(b, ('#04180e', '#0f3f26', '#2f7a3e', '#a8d86a'), '#f0dc90', wide=.012)
    for o, dr in ((A_(0, 1.02, 4.42), 1), (A_(0, -.12, 3.72), 1)):
        for k in range(4):
            a = math.radians(-50 + 34 * k); u = unit(A_(sin(a) * .8, .55, cos(a) * .55)); L = .95 - .1 * (k % 2); m.add(blade([o, o + u * L * .4 + UP * .06, o + u * L * .78, o + u * L - UP * .16], .10, .024, up=(1, -.3, .3), art=LF, prof=(.35, 1., .75, 0)), 'root')
    roots(m, (0, 1.02, 0), 'root', 6, 1.05, .22, .3)


CARD['bambusar_c'] = dict(yaw=22, pitch=2, accent='#c8ff8a', fov=30)
CARD['bambusar_d'] = dict(yaw=62, pitch=-2, accent='#c8ff8a')

BLK = ('#040203', '#120a0a', '#2c1812', '#7a4220')


def ribart(L, W, f):
    """One rib of a black pumpkin: matt, furrowed, a hot edge; the inner side burns."""
    zz = np.linspace(0, 1, 60); ww = np.maximum(f(zz), .02) * W / 2

    def fn(t):
        q, ax, out = t.z / L, np.abs(t.x), t.soft(t.y, .05); e = np.interp(q, zz, ww) - ax; k = ax / (np.interp(q, zz, ww) + .01)
        n = t.noise(.10, 6, 3); t.paint(t.ramp(t.n[:, 2], [(-1, BLK[0]), (.1, BLK[1]), (1, BLK[2])])).light(.42, smoothstep(-k, -.45, 0) * smoothstep(t.n[:, 2], -.4, .8), BLK[3]).shade(.35, smoothstep(n, .1, .7), BLK[0])
        t.shade(.7, smoothstep(np.abs(k - .55), -.02, .10) * 0 + smoothstep(-np.abs(k - .58), -.10, -.02) * .6, BLK[0])
        t.paint(t.ramp(q, [(0, '#ffcf4a'), (.5, '#ff8a1c'), (1, '#b83a08')]), 1 - out).shade(.35, smoothstep(np.abs(((t.x / .10) % 1) - .5), .3, .5) * (1 - out), '#7a1c04').paint('#ff9a2a', t.soft(.022 - e, .008))
    return fn


RBS = lambda t: np.maximum(np.sin(pi * np.clip(t * .90 + .10, 0, 1) ** .85), 0) ** .72


def fire(m, O, h, r, bone='root'):
    """One flame, three tongues wound into each other."""
    for i in range(3):
        b = 2 * pi * i / 3 + .5; k = np.linspace(0, 1, 13); L = h * (1., .78, .60)[i]; q = r * .42 * np.sin(pi * np.minimum(k * 1.05, 1)) ** .8 + .03 * k
        P = np.stack([O[0] + q * np.cos(b + 3.2 * k), O[1] + q * np.sin(b + 3.2 * k), O[2] + L * k], 1); w = r * (.62, .52, .44)[i] * np.maximum(np.sin(pi * np.clip(k ** .72 * .92 + .08, 0, 1)), 0) ** .9 + .004
        g = tube(P, w, 14, 1, sharp=180); g.col[:, :3] = mix('#fff6b8', '#ff7a12', smoothstep((g.v[:, 2] - O[2]) / h, .15, .85)); m.add(g.use('glow:#ff9a2a'), bone)


def hornstalk(m, P, r):
    sec = np.stack([(1 - .16 * (1 - np.abs(cos(a * 2.5)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 40, endpoint=False)]], 1)
    m.add(matt(tube(P, r, 16, 6, section=sec, twist=150, sharp=180)).brush(fibre(('#060a06', '#1c2c1c', '#5a7044'), .05)), 'root')


@draft
def cucurbaron_c(m):
    """A black pumpkin hangs in the air; its ribs have let go below and spread like claws round the fire."""
    T = A_(0, 0, 3.55); n = 8
    for i in range(n):
        a = 2 * pi * (i + .5) / n + math.radians(16); d = A_(sin(a), -cos(a), 0)
        P = [T + d * .16 + UP * .02, T + d * .86 - UP * .02, T + d * 1.50 - UP * .58, T + d * 1.86 - UP * 1.42, T + d * 1.92 - UP * 2.20, T + d * 1.62 - UP * 2.86]
        lay = Lay(P, d + UP * .4, -1.05, None, 0, .92); m.add(strip(lay, d + UP * .4, .92, RBS, thick=.20, n=18, k=11).use('cloth').brush(ribart(lay.L, .92, RBS)), 'root')
    hornstalk(m, [T - UP * .10, T + UP * .34, T + A_(.10, .06, .74), T + A_(.42, .18, 1.02), T + A_(.86, .24, .92), T + A_(.98, .22, .58), T + A_(.76, .20, .44)], [.46, .25, .20, .165, .12, .07, .01])
    for i in range(5):
        a = 2 * pi * i / 5 + .3; d = A_(sin(a), -cos(a), 0); m.add(blade([T + d * .12 + UP * .10, T + d * .52 + UP * .20, T + d * .92 + UP * .02, T + d * 1.12 - UP * .24], .17, .05, up=(0, 0, 1), art=lambda b: bladeart(b, ('#060a06', '#1c2c1c', '#3f5a34', '#8a9a5a'), '#ff9a2a', wide=.012), prof=(.7, 1., .7, 0)), 'root')
    fire(m, A_(0, 0, 1.02), 2.05, .70)                                         # one flame that needs no lamp


@draft
def cucurbaron_d(m):
    """One thorn vine wound into a great hook, almost a ring; in it hangs the pumpkin as a burning lantern."""
    O, R = A_(0, 0, 2.55), 1.98
    A0, A1 = math.radians(196), math.radians(196 + 292); K = np.linspace(0, 1, 15)
    ang = lambda k: A0 + (A1 - A0) * k; pt = lambda k: O + A_(math.sin(ang(k)), 0, math.cos(ang(k))) * R * (1.02 - .13 * k ** 2) + A_(0, .16 * math.sin(k * 7), 0)
    sec = np.stack([(1 - .13 * (1 - np.abs(cos(a * 2.5)))) * q(a) for q in (np.cos, np.sin) for a in [np.linspace(0, 2 * pi, 30, endpoint=False)]], 1)
    BR = ('#050806', '#18241a', '#4a5c3a')
    m.add(matt(tube([pt(k) for k in K], .235 * np.interp(K, [0, .12, .6, .88, 1], [1.12, 1.05, .92, .62, .02]), 16, 4, section=sec, twist=420, sharp=180)).brush(fibre(BR, .05)), 'root')
    m.add(matt(tube([pt(k) + A_(0, .13 * math.cos(k * 26), 0) + unit(pt(k) - O) * .20 * math.sin(k * 26) for k in np.linspace(.03, .84, 44)], np.interp(np.linspace(0, 1, 44), [0, 1], [.095, .040]), 9, 2, sharp=180)).brush(fibre(BR, .04)), 'root')
    for i, k in enumerate(np.linspace(.07, .90, 12)):
        e = unit(pt(k) - O); t_ = unit(pt(min(k + .02, 1)) - pt(k - .02)); thorn_ = dict(cols=('#18241a', '#c86a1c', '#ffe0a0'))
        thorn(m, pt(k) + e * .16, unit(e + t_ * .55), .70 - .28 * k, .115 - .05 * k, bend=tuple(t_ * .16), **thorn_)
    k_ = .515; H_ = pt(k_) - UP * .10; C_ = O - UP * .28                       # the lantern
    PR = .98
    m.add(lit(ball((PR * .84, PR * .84, PR * .76), 34, 24).move(*C_), '#fff2a8', '#ff7a12', C_ + A_(-.1, -.6, -.1), 1.15), 'root')
    n = 10; RB = lambda t: np.maximum(np.sin(pi * np.clip(t, .02, .98)), 0) ** .62
    for i in range(n):
        a = 2 * pi * (i + .5) / n; d = A_(sin(a), -cos(a), 0)
        P = [C_ + d * PR * 1.04 * math.sin(q) ** .80 + UP * PR * .90 * math.cos(q) for q in np.linspace(.12, pi - .10, 9)]; W = PR * .50
        lay = Lay(P, d, -1.5, None, 0, W); m.add(strip(lay, d, W, RB, thick=.15, n=17, k=9).use('cloth').brush(ribart(lay.L, W, RB)), 'root')
    hornstalk(m, [C_ + UP * .72, C_ + UP * 1.02, C_ + A_(.03, 0, 1.24), H_ + UP * .10], [.34, .17, .115, .10])
    for i in range(5):
        a = 2 * pi * i / 5 + .3; d = A_(sin(a), -cos(a), 0); T = C_ + UP * .86; m.add(blade([T + d * .08, T + d * .34 + UP * .10, T + d * .62 - UP * .04, T + d * .76 - UP * .22], .13, .04, up=(0, 0, 1), art=lambda b: bladeart(b, BR + ('#8a9a5a',), '#ff9a2a', wide=.010), prof=(.7, 1., .7, 0)), 'root')
    roots(m, (pt(0)[0], 0, 0), 'root', 7, 1.15, .24, .2, BR)


CARD['cucurbaron_c'] = dict(yaw=16, pitch=-8, accent='#ff9a3a')
CARD['cucurbaron_d'] = dict(yaw=16, pitch=-2, accent='#ff9a3a')

if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if not a.startswith('--')]:
        t0 = time.time(); still(n, **CARD.get(n, {})); print(f'{time.time() - t0:.0f} s')
