"""Nebula: beasts whose body is a night sky, held together by black glass armour with edges of rose gold. Stills only (no rig, no clips).
    /opt/blender-venv/bin/python blender/decks/new/nebula.py small|medium|ace|spear|burst|entrance [--texture=1024]   -> blender/decks/new/nebula_<which>.webp
night() is the skin of all of them: no light falls on it, one looks through it into star clouds. entrance puts spear, burst and ace side by side."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from decks.dragon import *

duel()
OUT = os.path.join(HERE, '..', '..', '..', 'build', 'nebula')
ROSE, PALE = '#ffc4b0', '#fff0e6'
NEB = dict(k0='#4a2030', k1='#c87a5a', k2=ROSE, k3='#ffe4d8', eye='#ffe0cc', deep='#08060e')
GLASS = ('#040308', '#0b0914', '#1b1628', '#40364e')


def sky(t, seed=1, scale=1.0, bright=1.0, heat=0.):
    """Star clouds: black blue, violet, magenta, rose; dust lanes; stars of three sizes. heat 0..1 (may be an array) = how near the core."""
    n = t.noise(1.5 * scale, seed, 4); d = t.noise(.55 * scale, seed + 7, 3); k = .5 + .5 * n + .22 * d + .55 * heat
    t.paint(t.ramp(k, [(.22, '#04030c'), (.42, '#100a2c'), (.58, '#33185e'), (.72, '#84306e'), (.86, '#d86a72'), (1.0, '#f8a888'), (1.25, '#ffe2cc')]))
    t.shade(.65, sm(np.abs(t.noise(.8 * scale, seed + 3, 3)), .10, .0) * (1 - .8 * np.clip(heat, 0, 1)), '#04030c')
    for size, r, share, col in ((.16, .09, .45, '#ffd8cc'), (.36, .075, .60, '#ffffff'), (.80, .055, .55, '#ffffff')):
        f1, _, i = t.cells(size * scale, seed + 11, jitter=.9); s_ = (i > share)
        t.paint('#ff9a88', sm(f1, r * 2.6, r * .6) * s_ * .45).paint(col, sm(f1, r, r * .55) * s_)
    t.shade(1 - bright, 1. + 0 * k, '#000000')
    return k


def night(seed=1, scale=1.0, core=None, reach=2., bright=.62, edge=.55, dim=0.):
    """The skin. core: the place the light comes from; edge: a rose rim on what looks up, so that the form stays readable."""
    def fn(t):
        h = 0. if core is None else np.exp(-(np.linalg.norm(t.w - np.asarray(core), axis=1) / reach) ** 2) * .9
        sky(t, seed, scale, bright, h - dim)
        t.light(edge, sm(t.n[:, 2], .55, .98), '#ff9a8a').shade(.45, sm(t.n[:, 2], -.1, -.9), '#02020a')
    return fn


def dark_glass(line=None):
    def fn(t):
        t.paint(t.ramp(.5 + .5 * t.n[:, 2] + t.noise(.6, 4, 2) * .06, [(0, GLASS[0]), (.55, GLASS[1]), (.85, GLASS[2]), (1, GLASS[3])]))
        if line: line(t)
    return fn


def glassy(g, art=None):
    return g.use('gem').surface('smooth').tile('crystal', plain=True).brush(art or dark_glass())


def lit_(g, art, col=ROSE):
    return g.paint(col).use('glow:' + col).surface('smooth').brush(art)


def shard(o, d, n, L, W, **kw):
    """A plate of black glass, edged with rose gold."""
    kw = {**dict(cols=GLASS, trim=ROSE, bend=14, curl=20, thick=.06 * L ** .5, line=.040, crest=.24), **kw}
    return scute(o, d, n, L, W, NEB, **kw).use('gem').tile('crystal', plain=True)


def galaxy(m, c, n, R, up=UP, turn=.0, arms=2, bone='root', bulge=.20):
    """A spiral of stars: a thin disc, its arms wound tightly, a white heart that stands out of it."""
    c, n = np.asarray(c, float), unit(n)
    def disc(t):
        r = np.hypot(t.x, t.y) / R; a = np.arctan2(t.y, t.x); w = np.cos(arms * (a - turn) - 7.5 * np.log(r + .10)); q = t.noise(.22 * R, 3, 3)
        b = (w * .5 + .5 + q * .30) * sm(r, 1.02, .55) + 1.25 * np.exp(-(r / .20) ** 2) + .15
        t.paint(t.ramp(b, [(.05, '#06041a'), (.30, '#2a1452'), (.52, '#9a3a74'), (.72, '#ee8a78'), (.92, '#ffc8a8'), (1.3, '#fff6ea')]))
        f1, _, i = t.cells(.075 * R, 5, jitter=.9); t.paint('#ffffff', sm(f1, .17, .08) * (i > .55) * sm(b, .3, .8)); t.shade(.25, 1. + 0 * r, '#000000')
    prof = [(0, .055 * R), (.5 * R, .04 * R), (R, .004 * R), (R, -.004 * R), (0, -.03 * R)]
    m.add(lit_(lathe(prof, 72, 3, 180).aim(c, n, up), disc), bone)
    m.add(lit_(ball((bulge * R, bulge * R, bulge * .62 * R), 24, 14).aim(c + n * .03 * R, n, up), lambda t: t.paint(t.ramp(np.abs(t.z) / (bulge * .62 * R), [(0, '#ffb898'), (1, '#fff4e4')]))), bone)


def star(m, c, R, seed=0, bone='root', pts=4):
    """A bright star with four long rays."""
    for i in range(pts):
        a = pi * i / pts * 2 + .15 * seed; d = A(cos(a), -.05, sin(a)) if pts > 2 else A(1, 0, 0)
        g = tube([np.asarray(c), np.asarray(c) + d * R * .25, np.asarray(c) + d * R * (1 if i % 2 else 1.5)], [R * .16, R * .07, .003], 8, 3, sharp=180); m.add(g.paint(PALE).use('glow:' + PALE), bone)


def new(slug):
    m = Wyrm('nebula_' + slug, slug, deck='Dragon', role='ace', attribute='DARK', type='Dragon', level=8, atk=0, defense=0, accent='#ffb8a4', lore=''); return m


def shoot(m, which, size=900, folder=HERE, **card):
    from PIL import Image
    if 'root' not in m.bones: m.bone('root', (0, 0, 0), (0, 0, .3))
    m.clip('idle', 4, {0: {}, 4: {}}); m.budget = 500000
    m.finish(card=dict(clip='idle', frame=0, **card), ao_tint='#08040e', out=OUT)
    im = Image.open(os.path.join(OUT, m.slug + '_art.png')).convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 * (v > 8)).getbbox())
    k = size / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(os.path.join(folder, f'nebula_{which}.' + ('webp' if folder == HERE else 'png')), **(dict(quality=88, method=6) if folder == HERE else {})); print('still', im.size)


# ---------------------------------------------------------------- the star fox: it runs, and its tail is a comet
def small():
    m = new('small'); m.bone('root', (0, 0, 0), (0, 0, .3))
    SP = np.array([(0, 1.62, 1.62), (0, 1.18, 1.62), (0, .62, 1.70), (0, .02, 1.66), (0, -.52, 1.62), (0, -.92, 1.80), (0, -1.22, 2.06)])
    SR = np.array([(.10, .10), (.23, .24), (.25, .26), (.24, .27), (.30, .34), (.22, .25), (.15, .16)])
    B = ['b0', 'b1', 'b2', 'b3', 'b4', 'b5']
    for i, b in enumerate(B): m.bone(b, SP[i], SP[i + 1], 'root')
    fr = Frame(A(0, -1.36, 2.18), .80, -10)
    for nm, pts, par in (('f', [(.20, -.52, 1.46), (.26, -1.06, 1.22), (.24, -1.52, 1.42), (.24, -1.98, 1.20)], B[4]), ('h', [(.18, 1.10, 1.52), (.30, 1.00, 1.02), (.27, 1.62, .84), (.27, 2.12, .46)], B[1])):
        leg_bones(m, nm, [A(*p) for p in pts], par)
    m.mirror_bones()
    legs = [dict(name='f', pts=(A(.20, -.52, 1.46), A(.26, -1.06, 1.22), A(.24, -1.52, 1.42), A(.24, -1.98, 1.20)), r=[(.15, .20), (.13, .16), (.085, .10), (.070, .08), (.055, .055), (.085, .06)], n=(1, 0, .2)),
            dict(name='h', pts=(A(.18, 1.10, 1.52), A(.30, 1.00, 1.02), A(.27, 1.62, .84), A(.27, 2.12, .46)), r=[(.17, .26), (.16, .24), (.10, .12), (.075, .09), (.052, .055), (.080, .055)], n=(1, 0, .2))]
    # a fox's head: narrow muzzle, broad cheeks, tall ears
    ex = [tube([fr(0, -.32, -.02), fr(0, -.02, .06), fr(0, .26, .02), fr(0, .62, -.08), fr(0, .92, -.12)], [(.15, .15), (.27, .22), (.20, .17), (.10, .095), (.045, .04)], 22, 6, sharp=180)]
    for q in (1, -1): ex += [tube([fr(q * .14, -.02, .14), fr(q * .24, -.10, .40), fr(q * .31, -.18, .78)], [(.13, .05), (.10, .04), (.004, .004)], 12, 5, sharp=180), tube([fr(q * .16, .06, -.06), fr(q * .34, -.16, -.12), fr(q * .42, -.42, -.10)], [(.10, .10), (.07, .06), (.004, .004)], 10, 5, sharp=180)]
    core = A(0, -.55, 1.62)
    body, _, _ = beast(m, SP, SR, B + [B[-1]], legs, lambda sk: night(3, .85, core, .50, .66, .60), voxel=.026, smooth=6, tris=15000, extra=ex)
    body.use('glow:#c87aa0')
    for q in (1, -1):                                                                          # mask, ears, eyes, legs in glass
        m.add(shard(fr(q * .03, .74, .00), fr.dir(q * .20, -1, .34), fr.dir(q * .30, .30, 1), 1.10, .20, bend=2, curl=14), 'root')
        m.add(shard(fr(q * .16, .02, .20), fr.dir(q * .22, -.22, 1), fr.dir(q * .25, 1, .15), .70, .24, bend=4, curl=-6, thick=.03), 'root')
        m.add(lit_(ball((.120, .045, .034), 16, 10).aim(fr(q * .165, .24, .055), fr.dir(q, .35, .35), fr.dir(0, 1, -.5)), lambda t: t.paint(PALE)), 'root')
        m.add(shard(A(q * .25, -.40, 1.78), A(q * .35, .95, .35), A(q, -.1, .5), .95, .48), 'root'); m.add(shard(A(q * .25, -.62, 1.62), A(q * .22, .9, -.12), A(q, 0, .1), .72, .36), 'root')
        m.add(shard(A(q * .24, .98, 1.72), A(q * .20, .95, -.35), A(q, 0, .4), .85, .46), 'root')
        for a, b, w in (((.25, -1.56, 1.49), (.24, -1.06, 1.34), .17), ((.27, 2.06, .60), (.28, 1.46, 1.06), .17)):
            a, b = A(*a) * [q, 1, 1], A(*b) * [q, 1, 1]; m.add(shard(a, b - a, A(q * .6, -.5 if a[1] < 0 else .6, .6), np.linalg.norm(b - a) * 1.35, w * 1.35, bend=2, curl=4, thick=.03), 'root')
    for i, (k, L) in enumerate(((5, .46), (4, .62), (3, .66), (2, .56))): m.add(shard(SP[k] + UP * SR[k][1] * .85, A(0, 1, .62), UP, L, L * .60), 'root')
    m.add(shard(A(0, -.98, 1.60), A(0, .15, -1), A(0, -1, -.1), .62, .42, bend=-6), 'root')
    # the tail: a comet, its head at the tip, three streams of light that fall behind it
    P = np.array([(0, 1.50, 1.66), (0, 2.10, 1.85), (0, 2.75, 2.45), (0, 2.95, 3.35), (0, 2.45, 4.20), (0, 1.55, 4.62), (0, .62, 4.62)]); head_ = P[-1]
    def comet(t):
        k = np.clip(t.z / t.z.max(), 0, 1); sky(t, 5, .8, .62, sm(k, .30, 1.) * 1.15); t.light(.55, sm(k, .72, 1.), PALE)
        y = np.abs(((np.arctan2(t.x, t.y) / (2 * pi) * 7 + k * 2.2) % 1) - .5); t.light(.30, sm(y, .16, .03) * sm(k, .15, .5), '#ffc0a8')
    m.add(lit_(tube(P, [.10, .20, .34, .44, .42, .34, .16], 26, 9, sharp=180), comet), 'root')
    for i, (dx, dz, L, r) in enumerate(((.42, .10, 1.0, .12), (-.42, .0, 1.05, .12), (0, .42, 1.15, .13), (.1, -.38, .95, .11))):
        Pk = P[1:6] * 1. + np.outer(np.array([0, .45, .95, 1.0, .75]) * L, A(dx, .16, dz)); m.add(lit_(tube(Pk[::-1], [.05, r, r * .9, r * .5, .004], 10, 7, sharp=180), lambda t: t.paint(t.ramp(t.z / top_(t.z), [(0, '#ffe8d8'), (.3, '#e88a78'), (.65, '#7a2e70'), (1, '#1a0e3a')]))), 'root')
    m.add(lit_(ball(.20, 24, 16).move(*(head_ + A(0, -.02, 0))), lambda t: t.paint('#fff4ea')), 'root'); star(m, head_ + A(0, -.06, 0), .98)
    m.add(shard(P[5] + UP * .30, A(0, -1, -.10), UP, 1.05, .52, bend=20, curl=-10), 'root')
    shoot(m, 'small', yaw=58, pitch=-6, zoom=1.0)


def membrane(seed, dim=0., hem=ROSE):
    """Wings of star light: panels of sky that grow bright towards the rim."""
    def fn(t):
        a, u = t.x % 1, t.z; mm = np.minimum(a, 1 - a)
        sky(t, seed, 1.5, .72, sm(u, .62, 1.) * .42 - .06 - dim)
        t.shade(.45, sm(u, .30, 0), '#04030c').light(.42, sm(u, .72, .97), '#ff9a88').paint(hem, t.soft(u - .955, .006)).light(.22, sm(mm, .06, .0), '#ff9a8a')
    return fn


def rose_bone(t):
    k = np.clip(t.z / top_(t.z), 0, 1); t.paint(t.ramp(k, [(0, GLASS[0]), (.45, GLASS[2]), (.75, '#a85a4a'), (1, ROSE)])).light(.3, sm(t.n[:, 2], .3, 1), '#ffd8cc')


def star_wings(m, W, r, seed, parent):
    wing_bones(m, W, parent); m.mirror_bones(); n0 = len(m.parts)
    wing(m, W, membrane(seed), NEB, r=r, scallop=.22, sag=.12, bone_paint=rose_bone, res=14, cross=9)
    for g in m.parts[n0:]:
        if g.mat == 'skin' and g.p0 is not None and g.w[0] == 'map' and g.sharp == 180 and np.ptp(g.p0[:, 0]) > 2.5: g.use('glow:#d88aa0')     # the skin itself shines
        elif g.mat in ('skin', 'bone'): glassy(g, g.art if g.mat == 'bone' else dark_glass())


# ---------------------------------------------------------------- the lance beast: head and weapon are one, its ribs stand open round a star cloud
def medium():
    m = new('medium'); m.bone('root', (0, 0, 0), (0, 0, .3))
    P = np.array([(0, 5.7, 2.2), (0, 5.0, 2.95), (0, 4.0, 3.35), (0, 2.9, 3.20), (0, 1.9, 3.10), (0, .9, 3.45), (0, -.1, 3.75), (0, -1.0, 3.60), (0, -1.75, 3.30)])
    R_ = np.array([.03, .11, .18, .22, .25, .27, .28, .27, .24]); core = A(0, .45, 2.72)
    body = tube(P, R_, 26, 8, sharp=180); m.add(lit_(body, night(6, 1.0, core, 1.5, .62, .7), '#c87aa0'), 'root')
    def cloud(t):
        d = np.linalg.norm(t.w - core, axis=1) / .78; sky(t, 9, .62, .80, .62 * np.exp(-((t.wx - .35) ** 2 + (t.wy - .2) ** 2 + (t.wz - 2.75) ** 2) / .18) + t.noise(.42, 2, 4) * .55)
    g = ball((.74, 1.16, .74), 48, 32).move(*core); nrm = unit(g.v - core); g.v = g.v + nrm * (.14 * np.sin(g.v[:, 0:1] * 6 + g.v[:, 1:2] * 5) * np.cos(g.v[:, 2:3] * 6 + 1)); m.add(lit_(g, cloud), 'root')
    ax = Axis(P, R_, n=(0, 0, 1), res=8)
    for i, k in enumerate((.555, .635, .715, .795)):                                      # ribs: claws of glass that hold the light
        o = np.array([np.interp(k * ax.L, ax.S, ax.P[:, j]) for j in range(3)]); L = (1.02, 1.22, 1.24, 1.02)[i]
        for q in (1, -1):
            Q = [o + A(q * .12, 0, .10), o + A(q * .78 * L, -.05, .02), o + A(q * 1.12 * L, -.16, -.72 * L), o + A(q * .86 * L, -.36, -1.42 * L), o + A(q * .34 * L, -.60, -1.82 * L)]
            m.add(glassy(tube(Q, [(.15, .10), (.16, .09), (.13, .075), (.085, .05), (.004, .004)], 12, 7, sharp=180), dark_glass(lambda t: t.paint(ROSE, sm(np.clip(t.z / top_(t.z), 0, 1), .84, .96)))), 'root')
        m.add(shard(o + UP * .20, A(0, 1, .75), UP, .82 * L, .46), 'root')
    # the lance grows out of a helm without a face
    d = unit(A(0, -1, -.30)); o = P[-1]; tip = 5.2
    def lance(t):
        k = np.clip(t.z / tip, 0, 1); a = np.arctan2(t.x, t.y) / (2 * pi); dark_glass()(t); y = (k * 6.5 + a) % 1
        t.paint(t.ramp(k, [(0, '#b06a56'), (1, '#ffe4d8')]), sm(np.abs(y - .5), .10, .07) * sm(k, .05, .10)).raise_(.012, sm(np.abs(y - .5), .10, .05))
    m.add(glassy(lathe([(.0, -.35), (.30, -.25), (.50, .10), (.46, .42), (.30, .70), (.22, 1.2), (.16, 2.6), (.07, 4.3), (.0, tip)], 32, 4, 180).aim(o, d, UP), lance), 'root')
    zf = unit(np.cross(A(1, 0, 0), d)); zf = zf if zf[2] > 0 else -zf
    for q in (1, -1):
        m.add(shard(o + d * .75 + zf * .20 + A(q * .10, 0, 0), unit(-d + zf * .42 + A(q * .45, 0, 0)), unit(zf + A(q * .7, 0, 0)), 2.1, .62), 'root')
        m.add(shard(o + d * .60 - zf * .12 + A(q * .26, 0, 0), unit(-d - zf * .10 + A(q * .42, 0, 0)), A(q, 0, .1), 1.45, .50), 'root')
        m.add(lit_(tube([o + d * .52 + zf * .20 + A(q * .27, 0, 0), o + d * .22 + zf * .24 + A(q * .42, 0, 0), o - d * .06 + zf * .34 + A(q * .47, 0, 0)], [.012, .050, .012], 8, 4, sharp=180), lambda t: t.paint(PALE)), 'root')
    m.add(shard(o + d * .40 + zf * .36, unit(-d + zf * .8), zf, 1.5, .55), 'root')
    W = dict(shoulder=A(.22, .10, 3.85), elbow=A(1.55, .95, 4.75), wrist=A(2.65, .15, 6.05), tips=[A(4.7, 1.2, 7.9), A(5.5, 2.6, 6.3), A(4.7, 3.9, 4.8)], trail=A(2.3, 3.6, 3.7), flank=A(.18, 2.6, 3.25), bow=(0, 0, .15))
    star_wings(m, W, .085, 12, 'root')
    for k, L in ((3, .62), (2, .52)): m.add(shard(P[k] + UP * R_[k] * .8, A(0, 1, .6), UP, L, L * .55), 'root')
    d0 = unit(P[0] - P[1]); m.add(shard(P[0] - d0 * .35, d0, UP, 1.7, .80, bend=-6, curl=0, base=.2, wide=.4), 'root')
    shoot(m, 'medium', yaw=40, pitch=-10, zoom=1.0)


# ---------------------------------------------------------------- the great dragon
def dragon(m):
    SP = np.array([(0, 6.0, 1.30), (0, 5.0, .46), (0, 3.8, .42), (0, 2.7, 1.20), (0, 1.85, 2.25), (0, 1.20, 3.25), (0, .50, 4.45), (0, .46, 5.60), (0, .92, 6.50), (0, .62, 7.40), (0, -.16, 7.80)])
    SR = np.array([(.04, .04), (.14, .13), (.24, .23), (.38, .38), (.50, .50), (.48, .50), (1.02, .84), (.52, .52), (.35, .37), (.29, .30), (.27, .28)])
    fr = Frame(A(0, -.32, 7.90), 1.72, -14)
    HL = (A(.46, 1.70, 2.25), A(1.36, .50, 1.98), A(1.18, 2.02, 1.02), A(1.42, 1.34, .17)); FL_ = (A(.86, .22, 4.40), A(1.95, .70, 3.62), A(2.25, -.62, 3.35), A(2.15, -1.25, 3.55))
    W = dict(shoulder=A(.60, .98, 4.80), elbow=A(2.20, 1.85, 6.10), wrist=A(3.30, 1.05, 8.30), tips=[A(5.4, 1.7, 11.2), A(7.3, 2.5, 8.9), A(7.0, 3.4, 6.3)], trail=A(3.5, 4.0, 4.5), flank=A(.36, 2.5, 2.9), bow=(0, 0, .13))
    core = A(0, -.45, 4.35)
    ft = dict(r=.19, L=.44, claw_l=.42, spread=30, back=True, cl=(GLASS[1], '#a85a4a', ROSE))
    n0 = len(m.parts)
    D = drake(m, NEB, SP, SR, fr, HL, FL_, W, [(.44, .60), (.42, .56), (.27, .31), (.21, .25), (.17, .18), (.19, .19)], [(.36, .40), (.32, .35), (.22, .23), (.18, .185), (.135, .135), (.125, .125)], ft, None,
              lambda sk: night(4, 1.5, core, 1.15, .62, .6, .16), membrane(12, .24), headkw=dict(cols=('#05040a', '#0d0a18', '#1c1630', '#4a3a5a'), wide=1.0, tris=5200, throat=('#1c1630', '#4a3050', '#9a5a60'), plate_cols=GLASS, trim=ROSE, blades=1.12),
              wingkw=dict(r=.125, bone_paint=rose_bone, scallop=.22, sag=.12, res=14, cross=9), tris=17000, voxel=.052, scales=16, hang=A(.12, -1, -.5), extra=[ball((.48, .55, .56), 16, 10).move(q * .62, .30, 4.50) for q in (1, -1)])
    for g in m.parts[n0:]:
        if g.mat != 'skin' or g.p0 is None: continue
        if len(g.f) > 9000: g.use('glow:#c87aa0')
        elif g.w[0] == 'map' and np.ptp(g.p0[:, 0]) > 2.5 and np.ptp(g.p0[:, 1]) < .01: g.use('glow:#d88aa0')
        elif g.w[0] != 'rigid': glassy(g)
    for q in (1, -1):                                                                          # horns: glass with points of rose gold
        for P_, r in (([(.15, -.12, .18), (.30, -.54, .48), (.44, -1.10, .62), (.44, -1.75, 1.05)], .112), ([(.23, -.18, .0), (.46, -.50, .02), (.62, -.95, .10), (.64, -1.35, .32)], .074)):
            m.add(glassy(curve_horn([fr(q * x, f, z) for x, f, z in P_], r * fr.k, 14, 7), rose_bone), 'head')
    # the breast is open: a deep hollow, the galaxy turns in it, and the ribs reach over its rim like claws
    n = unit(A(0, -1, .06)); c = A(0, -.34, 4.36); R = 1.08
    def hollow(t):
        q = np.hypot(t.x, t.y) / R; sky(t, 21, 1.0, .55, .5 * np.exp(-(q / .55) ** 2)); t.paint('#ff9a84', sm(q, .92, 1.02) * .8)
    m.add(lit_(lathe([(0, -.40), (.55 * R, -.34), (.92 * R, -.10), (1.04 * R, .10), (1.0 * R, .02), (.6 * R, -.42), (0, -.5)], 64, 2, 180).aim(c, n, UP), hollow, '#c87aa0'), 'chest')
    galaxy(m, c + n * .08, unit(n + A(.30, 0, .26)), R * .97, turn=.6, bone='chest', bulge=.20)
    for q in (1, -1):
        for i, (z0, L) in enumerate(((.98, .90), (.42, 1.06), (-.16, 1.02), (-.70, .86))):
            o = c + A(q * 1.30 * (1 - .10 * abs(z0)), .42, z0 + .10); Q = [o, o + A(q * .10, -.42, .08), o + A(-q * .22 * L, -.74, .02), o + A(-q * .66 * L, -.84, -.08), o + A(-q * .98 * L, -.70, -.16)]
            m.add(glassy(tube(Q, [(.17, .15), (.19, .13), (.15, .10), (.085, .06), (.004, .004)], 14, 7, sharp=180), rose_bone), 'chest')
        m.add(shard(A(q * .92, .10, 5.02), A(q * .95, .55, .80), A(q * .3, -.6, .8), 2.45, 1.25), 'chest'); m.add(shard(A(q * 1.10, .14, 4.68), A(q * 1.0, .55, .10), A(q * .6, -.4, .6), 1.75, 1.0), 'chest')
        m.add(shard(A(q * .84, 1.30, 2.72), A(q * .50, .60, .62), A(q, -.4, .3), 1.75, .95), 'hips'); m.add(shard(A(q * 1.20, 1.46, 1.02), A(q * .10, -.50, .72), A(q * .5, -1, .1), 1.75, .62, bend=-4, curl=8), 'hips')
        m.add(shard(A(q * 2.24, -.72, 3.50), A(q * -.02, .95, .28), A(q * .7, -.1, .8), 2.05, .60, bend=2, curl=8), 'chest')
    m.add(shard(c + A(0, -.02, -1.02), A(0, .42, -1), A(0, -1, -.3), 1.75, .95, bend=8, curl=-20), 'chest')
    for k, L, b in ((9, .70, D.neck[-2]), (8, .90, D.neck[-3]), (7, 1.15, D.neck[0]), (6, 1.40, 'chest'), (5, 1.20, 'hips'), (4, 1.05, 'hips'), (3, .85, D.tail[0]), (2, .62, D.tail[1])):
        T = unit(SP[min(k + 1, 10)] - SP[k - 1]); nn = np.cross(T, A(1, 0, 0)); nn = nn if nn @ A(0, 1, .6) > 0 else -nn; m.add(shard(SP[k] + nn * SR[k][1] * .82, unit(nn * .62 - T), nn, L, L * .60), b)
    d0 = unit(SP[0] - SP[1]); m.add(shard(SP[0] - d0 * .3, d0, UP, 1.9, .95, bend=-8, curl=0, wide=.42, base=.2), D.tail[-1])
    m.stance({'jaw': (24, 0, 0), **{b: (0, 0, -9) for b in D.tail}, 'head': (2, 0, -6), 'fthigh.L': (-10, 0, 6), 'fthigh.R': (6, 0, -4)})
    return D


def ace():
    m = new('ace'); dragon(m); shoot(m, 'ace', yaw=30, pitch=-12, zoom=1.0)


# ---------------------------------------------------------------- the entrance
def petals(m, o, open_, L, W_, num=5, lift=0.):
    """The shell of the spear: long blades of glass round one axis, closed (0) or thrown open (1)."""
    for i in range(num):
        a = 2 * pi * i / num - pi / 2 + .0; e = A(cos(a), sin(a), 0); q = math.radians(4 + 58 * open_)
        d = unit(UP * cos(q) + e * sin(q)); n = unit(e * cos(q) - UP * sin(q)); m.add(shard(o + e * (.10 + .55 * open_) + UP * lift, d, n, L, W_, bend=-10 * open_ - 2, curl=30 * open_, cup=.45, base=.45, wide=.30), 'root')


def spear():
    m = new('spear'); m.bone('root', (0, 0, 0), (0, 0, .3)); o = A(0, 0, 0)
    m.add(glassy(lathe([(0, -.55), (.10, -.10), (.30, .55), (.42, 1.30), (.34, 2.2), (.20, 3.0), (.12, 4.4), (.12, 6.2), (.20, 6.35), (.20, 6.5), (0, 6.9)], 28, 4, 180), dark_glass(lambda t: t.paint(ROSE, np.maximum(sm(np.abs(t.wz - 3.05), .07, .05), sm(np.abs(t.wz - 6.3), .07, .05))))), 'root')
    petals(m, A(0, 0, .30), .02, 3.3, .95)
    m.add(lit_(ball((.24, .24, .62), 20, 14).move(0, -.30, 1.45), lambda t: t.paint(t.ramp(np.abs(t.z) / .62, [(0, '#fff4ea'), (1, '#ffb098')]))), 'root')
    for q in (1, -1): m.add(shard(A(q * .12, 0, 3.0), A(q * .75, .05, 1), A(q * .5, -1, -.2), 1.5, .50), 'root')
    m.add(lit_(lathe([(0, 6.7), (.16, 6.9), (.42, 8.2), (.60, 10.2), (.34, 13.5), (.01, 17)], 30, 5, 180), lambda t: (sky(t, 7, 1.2, .55, 1.0 - .75 * sm(t.wz, 6.8, 13.0)), t.shade(.9, sm(t.wz, 12, 17), '#05040c'))), 'root')
    shoot(m, 'spear', 1000, OUT, yaw=10, pitch=2, zoom=1.0)


def burst():
    m = new('burst'); m.bone('root', (0, 0, 0), (0, 0, .3)); petals(m, A(0, 0, .0), .66, 4.3, 1.25, 7)
    galaxy(m, A(0, 0, 1.75), A(0, -.38, 1), 2.45, up=A(0, 1, .4), turn=.3, bulge=.16)
    P = np.array([(0, .35, 1.2), (.35, .55, 2.6), (.30, .70, 4.0), (-.30, .45, 5.2), (-.35, -.20, 6.1), (0, -.75, 6.40)]); R_ = [.95, .80, .58, .42, .33, .30]                # neck and head rise out of the light
    def rising(t):
        k = sm(t.wz, 1.0, 5.6); sky(t, 4, 1.7, .66, 1.05 - .95 * k); t.light(.6, sm(t.wz, 2.6, 1.0), PALE)
    m.add(lit_(tube(P, R_, 28, 8, sharp=180), rising), 'root')
    fr = Frame(A(0, -.92, 6.48), 1.75, -6); m.bone('head', A(0, -.7, 6.4), fr(0, .5, .1), 'root'); m.bone('jaw', fr(0, -.12, -.06), fr(0, .7, -.10), 'head')
    head(m, fr, el=NEB, cols=('#05040a', '#0d0a18', '#1c1630', '#4a3a5a'), tris=4500, throat=('#1c1630', '#4a3050', '#9a5a60'), plate_cols=GLASS, trim=ROSE, blades=1.1)
    for q in (1, -1):
        m.add(glassy(curve_horn([fr(q * x, f, z) for x, f, z in ((.15, -.12, .18), (.30, -.54, .48), (.44, -1.10, .62), (.44, -1.75, 1.05))], .112 * fr.k, 14, 7), rose_bone), 'head')
        for i, (a, L) in enumerate(((26, 5.6), (47, 6.6), (68, 6.2))):                              # the wings are still only rays
            r = math.radians(a); d = A(q * cos(r), .25, sin(r)); o = A(q * .4, .7, 2.6); m.add(lit_(tube([o, o + d * L * .4 + UP * .35, o + d * L * .8 + UP * .35, o + d * L], [.10, .24, .12, .005], 12, 6, sharp=180), lambda t: t.paint(t.ramp(t.z / top_(t.z), [(0, '#fff0e4'), (.35, '#f09a84'), (.75, '#7a2e70'), (1, '#24123e')]))), 'root')
    m.stance({'jaw': (30, 0, 0)}); shoot(m, 'burst', 1000, OUT, yaw=20, pitch=-6, zoom=1.0)


def entrance():
    """Three steps side by side on dark calm ground: the spear stands, it bursts, the dragon is there."""
    from PIL import Image, ImageChops, ImageFilter
    W, H, hz = 1600, 640, 548; y, x = np.mgrid[0:H, 0:W].astype(float); rs = np.random.RandomState(3)
    k = np.clip(y / hz, 0, 1)[..., None]; im = np.array([7, 5, 16.]) * (1 - k) + np.array([34, 20, 46.]) * k
    g = np.clip((y - hz) / (H - hz), 0, 1)[..., None]; fl = np.array([20, 12, 28.]) * (1 - g) + np.array([5, 4, 11.]) * g; mx = sm(y, hz - 10, hz + 14)[..., None]; im = im * (1 - mx) + fl * mx
    for _ in range(170):
        a, b, s_ = rs.randint(0, W), int(rs.rand() ** 1.4 * hz * .9), rs.choice([.5, .7, 1.1], p=[.6, .3, .1]); im += (np.exp(-(((x - a) ** 2 + (y - b) ** 2) / (2 * s_ ** 2))) * 150)[..., None]
    place = (('spear', 190, 800, 592), ('burst', 620, 545, 606), ('ace', 1215, 600, 604))
    for (n, cx, h, foot), pw in zip(place, (.45, 1.0, .8)):                                     # their light on ground and air
        d = ((x - cx) / (110 + 110 * pw)) ** 2 + ((y - hz - 34) / 34) ** 2; im += np.exp(-d)[..., None] * np.array([210, 118, 104.]) * pw * sm(y, hz - 4, hz + 26)[..., None] * .75
        d = ((x - cx) / (210 + 90 * pw)) ** 2 + ((y - 330) / 230) ** 2; im += np.exp(-d)[..., None] * np.array([120, 48, 86.]) * pw * .42
    base = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).convert('RGBA')
    for n, cx, h, foot in place:
        p = os.path.join(HERE, 'nebula_ace.webp') if n == 'ace' else os.path.join(OUT, f'nebula_{n}.png'); a = Image.open(p).convert('RGBA'); a = a.resize((round(a.width * h / a.height), h), Image.LANCZOS)
        lay = Image.new('RGBA', (W, H)); lay.paste(a, (cx - a.width // 2, foot - h)); base.alpha_composite(lay)
        c = np.array(lay).astype(float); lum = c[..., :3].max(-1); hot = (c[..., :3] * np.clip((lum - 150) / 90, 0, 1)[..., None] * (c[..., 3:] / 255)).astype(np.uint8)          # bloom
        for r_, s_ in ((7, .55), (26, .55)):
            b = Image.fromarray(np.clip(np.array(Image.fromarray(hot).filter(ImageFilter.GaussianBlur(r_))).astype(float) * s_, 0, 255).astype(np.uint8)); base = ImageChops.screen(base.convert('RGB'), b).convert('RGBA')
    base.convert('RGB').save(os.path.join(HERE, 'nebula_entrance.webp'), quality=88, method=6); print('still', base.size)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    {'small': small, 'medium': medium, 'ace': ace, 'spear': spear, 'burst': burst, 'entrance': entrance}[sys.argv[1]]()
