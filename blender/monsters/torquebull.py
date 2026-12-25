"""Torquebull, Redline King: a charging bull that is a machine. Two turbines as wide as doors are his shoulders, the skull is one long armoured wedge with two
slits of light, chrome horns sweep forward, exhausts lie along the back like ribs. Three hooves stand on rings of light, the fourth is already raised.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *
from racer import _away

VAR = int(os.environ.get('VAR', 0))                                              # outlines tried out before the build: 0 is the chosen one
c = Car('torquebull', 'Torquebull, Redline King', yf=-.92, yr=1.42, track=(.88, .70), R=(.40, .42), wide=(.10, .10), pitch=(5, 2, 16)[VAR], rise=.16, number='1', hoof=True, info_h=(.24, .24),
        head=-1.55, paw=(.0, -.10, .0), skew=(-.02, -.62, .86), skew2=(.06, .34, 0), hip=((.80, -.72, 1.52), (.52, 1.02, 1.42)), knee=(.24, .30), attribute='WIND', level=8, atk=3100, defense=1900, reach=4.2,
        lore='He won the crown of the long road in a single race and has never lifted his foot since. '
             'Those who hear eight cylinders in the dark step aside; the others are remembered as a mark on the asphalt.')
# ---- the trunk: a mountain over the shoulders, a waist, hard haunches
tw = cv((-1.50, .34), (-1.15, .62), (-.70, .82), (-.10, .62), (.50, .44), (1.05, .60), (1.50, .50), (1.80, .28))
tt = cv((-1.50, 1.74), (-1.15, 2.08), (-.65, 2.30), (.0, 2.12), (.55, 1.84), (1.05, 1.84), (1.50, 1.66), (1.80, 1.46))
tb = cv((-1.50, 1.10), (-1.15, .86), (-.65, .78), (.0, .92), (.55, 1.12), (1.05, 1.06), (1.50, 1.16), (1.80, 1.30))


def trunk(y):
    w, z, b = tw(y), tt(y), tb(y); h = z - b
    return creased([(0, b), (w * .42, b + .02), (w * .86, b + h * .26), (w, b + h * .56), (w * .70, b + h * .86), (w * .22, z), (0, z)], .06)


T = c.shell(trunk, -1.50, 1.82, 46, nose=(.14, 2.4, 1.42), tail=(.14, 2.4, 1.38), res=1)
SPINE = ['hips', 'chest']


def under(t):
    graphite(t)
    side = view(t, 'side')
    for y, w in ((.12, .05), (.34, .05), (.56, .05)):                                # ribs of light in the waist
        k = side.ink([[(y, 1.30), (y + .10, 1.66)]], w)
        t.paint(CYAN0, k).raise_(-.012, k); t.paint(CYAN, side.ink([[(y + .015, 1.34), (y + .09, 1.62)]], .018))


c.put(T, bones=SPINE, paint=under)


def back(t, V):
    roundel(t, View(t, -t.x, -.02 - t.y, smoothstep(t.n[:, 2], .1, .3)), (0, 0), .24, c.number)
    black(t, t.soft(.045 - np.abs(np.abs(t.x) - .30)) * t.soft(-.30 - t.y) + t.soft(.045 - np.abs(np.abs(t.x) - .20)) * t.soft(t.y - .30))


# plates: the back in two, the flanks, the haunches, the breast
c.pad(T, [(0, -1.32), (.30, -1.20), (.44, -.78), (.40, -.10), (.26, .36), (0, .46), (-.26, .36), (-.40, -.10), (-.44, -.78), (-.30, -1.20)], lift=.07, dome=.05, bones=SPINE, mirror=False, paint=back, trim=.026)
c.pad(T, [(0, .56), (.24, .58), (.38, 1.02), (.26, 1.44), (0, 1.60), (-.26, 1.44), (-.38, 1.02), (-.24, .58)], lift=.06, dome=.04, bones=SPINE, mirror=False, trim=.026,
      paint=lambda t, V: chequers(t, view(t, 'deck', 1.22), 0, .085, 2, t.soft(.30 - np.abs(t.x))))
c.pad(T, [(-1.32, 1.36), (-1.05, 1.02), (-.62, .92), (-.30, 1.06), (-.44, 1.40), (-.90, 1.66)], (1, 0, 0), lift=.06, dome=.04, bones=SPINE, trim=.024)
# ---- the core of light on the hump
GEM = crystal(.085, .34, 6, .5, .7, 3).rot(x=-90).scale(1.1, 1, .6).move(0, -.16, .405).use('gem')
GEMPAINT = (lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + .5, [(0, '#0f6f8c'), (.5, '#5fe6fa'), (1, '#e8feff')])))

# ---- turbine shoulders, the boast
TR, TH = (.92, .74, .98)[VAR], .52


def turbine(q):
    g, _, d, fan = lift_ring(TR, TH, 11, 48)

    def shell(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x)
        shellcoat(t, np.clip((r / TR - .72) * 3.2, 0, 1) * .6 + np.sin(a * q) * .2 + .2)
        black(t, t.soft(TR * .80 - r)); t.paint(CYAN, t.band(r, TR * .81, .026) * t.soft(t.z))
        for i in range(3):                                                          # three black blocks and a trim line round the ring
            b = np.abs(((a / (2 * math.pi) * 3 + .25 + i * 0) % 1) - .5) * 2
        black(t, t.soft(b - .86, .01) * t.soft(r - TR * .82)); white(t, t.band(b, .84, .02) * t.soft(r - TR * .82), 0)
        black(t, t.soft(-t.z - TH * .16, .01)); t.paint(CYAN, t.band(t.z, -TH * .16, .022) * t.soft(r - TR * .84))
    e = A(q * 1.16, -.72, 1.72); M = euler(0, q * 74, 0) @ euler(0, 0, 0)
    M = euler(0, 0, q * -16) @ M
    c.bone(f'turb{"L" if q > 0 else "R"}', c.at(e), c.at(e + M @ A(0, 0, .3)), 'chest')
    n = f'turb{"L" if q > 0 else "R"}'
    c.bone('fan' + n, c.at(e), c.at(e + M @ A(0, 0, .2)), n)
    for part, fn, b, m in ((g, shell, n, 'bone'), (d, fan, 'fan' + n, 'glow:' + CYAN)):
        part.p0 = part.v.copy(); part.v = c.at(part.v @ M.T + e); part.use(m)
        if m == 'bone':
            part.surface('smooth').tile('leather', plain=True)
        c.add(part.brush(fn), b)
    hub = lathe([(0, -.10), (.15, -.08), (.17, .04), (.10, .14), (.03, .24), (0, .26)], 20, 1, 60); hub.p0 = hub.v.copy(); hub.v = c.at(hub.v @ M.T + e)
    c.add(hub.use('metal').surface('smooth').brush(chrome), 'fan' + n)
    # a blade that covers the shoulder from above and sweeps back
    bl = flame([e + A(-q * .10, -.62, .56), e + A(q * .02, -.10, .94), e + A(q * .16, .62, 1.02), e + A(q * .30, 1.42, 1.12)], [.20, .30, .20, .006], .07, 6)
    c.put(bl, n, paint=lambda t: (shellcoat(t, np.clip((t.y - e[1] + .6) / 2.0, 0, 1)), black(t, t.soft(e[1] - .34 - t.y, .02)), t.paint(CYAN, t.band(t.y, e[1] - .33, .03)), t.paint(t.ramp((t.y - e[1] - .7) / .7, [(0, LIME), (.5, CYAN), (1, '#ffffff')]), t.soft(t.y - e[1] - .72, .12))), mat='bone')
    return M @ A(0, 0, 1)


SPIN = {('L' if q > 0 else 'R'): turbine(q) for q in (1, -1)}

# ---- the skull: one long wedge, carried low
HP, HA = A(0, -1.46, 1.56), (24, 12, 46)[VAR]                                     # where it hangs, how far it is bowed
HS = 1.22                                                                         # size of the head
hw = cv((-1.36, .165), (-1.10, .20), (-.70, .25), (-.42, .34), (-.10, .33), (.18, .26))
ht = cv((-1.36, .10), (-1.10, .16), (-.70, .25), (-.40, .34), (-.05, .36), (.18, .30))
hb = cv((-1.36, -.14), (-1.10, -.20), (-.70, -.25), (-.30, -.36), (.18, -.30))


def skull(y):
    w, z, b = hw(y), ht(y), hb(y)
    return creased([(0, b), (w * .55, b), (w * .92, b * .45), (w, .02), (w * .80, z * .72), (w * .34, z), (0, z)], .035)


SK = c.shell(skull, -1.38, .18, 34, nose=(.10, 3.4, -.02), tail=(.10, 2.6, 0), res=1)
EYE = [(.222, .070), (.312, .118), (.318, .158), (.232, .112)]


def onhead(g, fn, bone='head', mirror=False, mat=None):
    """A part modelled in the head's own frame (nose towards -Y, at the origin), painted there, then bowed and hung on the neck."""
    g = g.copy(); g.p0 = g.v.copy(); g.v = c.at(g.v @ euler(HA).T * HS + HP)
    M = c.Rot @ euler(HA)

    def f(t):
        t.n = (t.n @ M).astype(np.float32); fn(t)
    if mat:
        g.use(mat)
    if g.surf is None and not g.mat.startswith('glow'):
        g.surface('smooth')
    if g.mat == 'bone':
        g.tile('leather', plain=True)
    return c.add(g.brush(f), bone, mirror=mirror)


def skullpaint(t):
    graphite(t)
    f, side = view(t, 'face'), view(t, 'side')
    for i in range(4):                                                              # the grille: dark blades at the end of the muzzle, a glow far behind
        k = f.ink([[(-.11, -.085 + .05 * i), (.11, -.085 + .05 * i)]], .024); t.paint('#7a2408', k).raise_(-.014, k); t.paint('#ff7a24', f.ink([[(-.06, -.085 + .05 * i), (.06, -.085 + .05 * i)]], .010))
    for i in range(3):
        k = side.ink([[(-1.02 + .13 * i, -.10), (-.95 + .13 * i, .02)]], .030); t.paint('#050608', k).raise_(-.014, k)
    V = View(t, np.abs(t.x), t.z, smoothstep(-t.n[:, 1] + np.abs(t.n[:, 0]) * .4, .0, .2))
    t.paint('#040507', V.poly(EYE, .045) * t.soft(-.30 - t.y))


onhead(SK, skullpaint, mat='bone')
# the slits
L = c.patch(SK, dense(EYE, .05), (0, -1, 0), .012, .012, rings=2, res=1, sink=.03, steep=3)


def slitpaint(t):
    d = _away(np.abs(t.x), t.z, [np.array(EYE + EYE[:1])]) / .018
    t.paint(t.ramp(d, [(0, '#ff5a12'), (.5, '#ffb03a'), (1, '#fff3cc')]))



onhead(L, slitpaint, mirror=True, mat='glow:#ffb03a')


# the mask: a blade over the nose, brows that stand out over the slits, cheek plates that sweep back
def headpad(outline, frm, lift, dome, trim=.018, mirror=False, paint=None, col='lime', sink=.03):
    g = c.patch(SK, dense(outline, .07), frm, lift, dome, rings=3, res=1, sink=sink, steep=3)
    ax = int(np.argmax(np.abs(frm))); u, v = [k for k in range(3) if k != ax]; o = np.asarray(outline, float)

    def fn(t):
        V = View(t, t.p[:, u], t.p[:, v], np.ones(len(t.p)))
        shellcoat(t) if col == 'lime' else graphite(t)
        if paint:
            paint(t, V)
        t.paint(BLACK, 1 - V.poly(o, -trim * 1.9)); t.paint(CYAN, (V.poly(o, -trim * .5) - V.poly(o, -trim * 1.5)).clip(0, 1))
    onhead(g, fn, mirror=mirror, mat='bone')


headpad([(0, -1.30), (.085, -1.20), (.12, -.80), (.20, -.46), (.27, -.10), (.16, .12), (0, .06), (-.16, .12), (-.27, -.10), (-.20, -.46), (-.12, -.80), (-.085, -1.20)], (0, 0, 1), .045, .03,
        paint=lambda t, V: black(t, t.soft(.030 - np.abs(t.x)) * t.soft(-.30 - t.y)))
brow = flame([A(.10, -.86, .175), A(.24, -.62, .235), A(.40, -.30, .335), A(.56, .16, .50)], [.05, .075, .085, .006], .06, 6)
onhead(brow, lambda t: (shellcoat(t, np.clip((t.y + .86) / 1.0, 0, 1)), black(t, smoothstep(-t.n[:, 2], .1, .4)), t.paint(CYAN, t.soft(t.y - .02, .08))), mirror=True, mat='bone')
cheek = flame([A(.25, -.62, -.10), A(.34, -.30, -.16), A(.42, .10, -.16), A(.50, .52, -.06)], [.09, .13, .10, .006], .05, 6)
onhead(cheek, lambda t: (shellcoat(t, np.clip((t.y + .62) / 1.1, 0, 1)), black(t, t.soft(-.46 - t.y, .02)), t.paint(CYAN, t.band(t.y, -.45, .022))), mirror=True, mat='bone')


onhead(GEM, GEMPAINT)


# ---- horns of chrome, forward and up
def horn(t):
    chrome(t)
    s_ = np.linalg.norm(t.p - A(.26, -.10, .26), axis=1)
    black(t, t.soft(.24 - s_)); t.paint(CYAN, t.band(s_, .255, .028)); black(t, t.band(s_, .44, .05)); black(t, t.band(s_, .56, .03))


HN = ([(.24, -.05, .26), (.66, .06, .46), (1.12, -.08, .84), (1.26, -.56, 1.26), (1.02, -1.10, 1.56)], [(.24, -.05, .26), (.60, .10, .60), (1.0, .10, 1.0), (1.16, -.20, 1.46), (1.06, -.60, 1.80)],
      [(.24, -.10, .24), (.80, -.05, .36), (1.44, -.10, .40), (1.80, -.46, .56), (1.80, -.98, .90)])[VAR]
onhead(tube(HN, [.150, .160, .135, .088, .004], 18, 7, sharp=180).use('metal'), horn, mirror=True)
# the neck: dark cable collar between skull and trunk
nk = tube([A(0, -1.62, 1.62), A(0, -1.36, 1.62), A(0, -1.05, 1.56)], [(.30, .33), (.46, .46), (.60, .58)], 20, 4)
c.put(nk.use('skin'), bones=['chest', 'head'], paint=lambda t: (graphite(t), t.paint('#050608', t.stripes(t.y, .11, .30)), t.raise_(-.012, t.stripes(t.y, .11, .30))))

# ---- exhausts along the back, swept up like quills
for i, (x, y, z) in enumerate(((.46, -.18, 2.02), (.50, .10, 1.88), (.48, .36, 1.74))):
    c.pipe([(x, y, z), (x + .16, y + .16, z + .10), (x + .24, y + .52, z + .22), (x + .30, y + .98 - .06 * i, z + .52)], [.075, .082, .080, .098], 'chest' if i < 2 else 'hips', sides=14, res=4)

# ---- limbs: shells over dark joints, hooves on rings of light
c.rings(H=(.20, .20), blades=7, arms=False)
for n, (q, k) in SPOTS.items():
    a, kn, e = c.legs[n]
    m = a + (kn - a) * .5
    if k == 0:
        c.segment(f'up{n}', [a + A(0, .02, .12), m + A(0, -.04, 0), kn + (kn - a) * .04], [(.24, .30), (.27, .32), (.15, .17)], paint=lambda t, k: black(t, t.band(t.x, 0, .05) * t.soft(k - .2) * t.soft(.8 - k)))
        c.segment(f'lo{n}', [kn, kn + (e - kn) * .45, e + (kn - e) * .06], [(.16, .19), (.20, .22), (.13, .14)])
    else:
        c.segment(f'up{n}', [a + A(0, -.10, .22), m + A(0, .02, .02), kn + (kn - a) * .04], [(.26, .44), (.27, .40), (.14, .17)], paint=lambda t, k: black(t, t.band(t.x, 0, .05) * t.soft(k - .25) * t.soft(.8 - k)))
        c.segment(f'lo{n}', [kn, kn + (e - kn) * .45, e + (kn - e) * .06], [(.15, .18), (.17, .20), (.12, .13)])
    c.add(lathe([(0, -.20), (.15, -.19), (.18, -.12), (.18, .12), (.15, .19), (0, .20)], 20, 1, 60).rot(y=90).move(*kn).use('metal').surface('smooth').brush(chrome), f'lo{n}')
    # the hoof: a cloven shoe that grips the ring
    for j in (1, -1):
        c.add(flame([e + A(j * .10, .16, .05), e + A(j * .13, -.10, .06), e + A(j * .12, -.40, -.04)], [.10, .12, .012], .075, 4).use('bone').surface('smooth').tile('leather', plain=True).brush(graphite), f'hub{n}')
# ---- jets at the hips, a tail of links with a flame at its end
c.pipe([(.24, 1.40, 1.44), (.27, 1.72, 1.42), (.28, 1.98, 1.44)], [.13, .15, .17], sides=18, res=3)
JET = [c.plasma('a', (.28, 1.94, 1.44), (0, 1, .02), 1.0, .13), c.plasma('b', (-.28, 1.94, 1.44), (0, 1, .02), 1.0, .13)]
TP = [(0, 1.74, 1.56), (0, 2.12, 1.76), (0, 2.46, 1.72), (0, 2.74, 1.50), (0, 2.96, 1.24)]
TB = c.chain('tail', [c.at(*p) for p in TP], 'hips')
c.put(tube(TP, [.10, .075, .062, .055, .05], 12, 5), bones=TB, paint=lambda t: (graphite(t), t.paint('#050608', t.stripes(t.y, .12, .3)), t.raise_(-.01, t.stripes(t.y, .12, .3))), mat='bone', power=4)
c.put(flame([(0, 2.90, 1.32), (0, 3.02, 1.14), (0, 3.22, .92), (0, 3.62, .78)], [.06, .17, .13, .004], .05), TB[-1], paint=lambda t: t.paint(t.ramp((t.y - 2.95) / .65, [(0, LIME), (.45, CYAN), (1, '#ffffff')])), mat='bone')
# ---- wings of light: folded away, they open when he charges
WG = []
for q, n in ((1, 'L'), (-1, 'R')):
    p0 = A(q * .62, -.10, 2.05)
    b = c.fx(f'wing{n}', c.at(p0), c.Rot @ A(q, .3, .5), .5, 'chest'); WG.append((b, q))
    for i in range(5):
        k = i / 4
        e = p0 + A(q * (2.5 - .9 * k), .9 + 1.3 * k, 1.7 - 1.3 * k)
        d = e - p0
        g = flame([p0 + d * .06, p0 + d * .35 + A(0, -.10, .16), p0 + d * .72 + A(0, -.06, .12), e], [.10, .24, .18, .004], .012, 3)
        g.v = c.at(g.v); s_ = np.clip(np.linalg.norm(g.v - c.at(p0), axis=1) / np.linalg.norm(d), 0, 1)
        g.col[:, :3] = np.stack([np.interp(s_, [0, .5, 1], [rgb(LIME)[j], rgb(CYAN)[j], 1.]) for j in range(3)], 1); g.col[:, 3] = .15 + .55 * smoothstep(s_, 0, .3) * (1 - .8 * smoothstep(s_, .7, 1))
        c.add(g.use('fx'), b)
c.effects(-4.7, R=.46, dust=6, back=3, wall=7, arc=2.2, wallat=2.7)
c.stance({})


def fans(K, L, turns):
    """The shoulder turbines turn all the time."""
    for f in range(0, L + 1, 3):
        for s_, q in (('L', 1), ('R', -1)):
            K.setdefault(f, {})[f'fanturb{s_}'] = dict(rot=tuple(math.degrees(v) for v in Quaternion(Vector(c.Rot @ SPIN[s_]), q * 2 * math.pi * turns * f / L).to_euler('XYZ')))
    return K


def wings(K, a, b):
    for w, q in WG:
        show(K, w, (a, .05, (0, 0, 0), -q * 40), (a + 6, 1.05, (0, 0, 0), 0), (b, 1, (0, 0, 0), q * 8), (b + 9, .02, (0, 0, 0), -q * 40))


TAIL = lambda a, n: [dict(bones=TB, axis='z', amp=a, cycles=n, lag=.14)]
c.drive('idle', 96, {0: {}, 24: dict(h=.025, hp=-3, hy=6, FRz=.05), 48: dict(h=-.025, hp=3, hy=2, FRz=-.04, FRy=-.05), 72: dict(h=.02, hp=-2, hy=-6, FRz=.04, FRy=.03)}, fans({}, 96, 3), loop=True, wave=TAIL(10, 2))
H = 46
K = fans({}, 84, 8)
c.burn(K, 16, None, 20, 1.3, 1.1, 1.2); c.blow(K, H, 1.1); c.gust(K, 27, JET, 1.9, 16); wings(K, 28, 56)
c.drive('attack', 84, {7: dict(FRy=-.10, FRz=.10, hp=-6), 12: dict(FRy=.40, FRz=-.52, hp=-8, h=-.03), 18: dict(FRy=-.10, FRz=.0, y=.12), 23: dict(FRy=.40, FRz=-.52, y=.25, hp=-12), 28: dict(FRy=.20, FRz=-.3, y=.60, sy=.12, h=-.22, p=-5, hp=-12, bp=-4),
                       36: dict(y=-.55, sy=-.10, h=-.18, p=-6, hp=-12, bp=-4, FLy=-.35, FLz=.30, RLy=.35, RRy=.10, RRz=.2, FRy=.3, FRz=-.40), 42: dict(y=-1.50, h=-.14, p=-4, hp=-12, FLy=.25, FLz=.0, FRy=-.25, FRz=-.2, RLy=-.2, RLz=.2, RRy=.3, RRz=0),
                       H: dict(y=-2.0, sy=0, p=14, hp=20, bp=6, h=.08, FLy=.10, FLz=0, FRy=.05, FRz=-.1, RLy=0, RLz=0, RRy=0), H + 5: dict(y=-2.05, p=20, hp=26, bp=8, hr=8, h=.12, FLz=.5, FLy=-.1, FRz=.25), H + 15: dict(y=-1.9, p=-3, h=-.12, hp=-4, bp=-1, hr=0, FLz=0, FLy=0, FRz=-.50, FRy=.35),
                       70: dict(y=-.2, p=1, h=0, hp=0, bp=0, FRz=-.3, FRy=.2), 78: dict(y=.03)}, K, hit=H, wave=TAIL(14, 3))
K = fans({}, 68, 5)
c.screen(K, 13, 30, 1.1); c.burn(K, 12, None, 20, 1.4, 1.1, .8)
c.drive('defend', 68, {8: dict(h=.04, p=3), 17: dict(y=.22, h=-.26, p=-4, hp=-12, bp=-4, FRz=-.60, FRy=.30, FLx=.12, FRx=-.12, RLx=.08, RRx=-.08), 28: dict(y=.18, hr=-4), 38: dict(y=.24, hr=4, h=-.24), 49: dict(y=.2, h=-.26, p=-4, hp=-12, bp=-4, hr=0, FRz=-.60, FRy=.30, FLx=.12, FRx=-.12, RLx=.08, RRx=-.08), 60: dict(y=0, h=.03, p=2, hp=2, bp=0, FLx=0, FRx=0, RLx=0, RRx=0, FRz=.03, FRy=0)}, K, guard=(16, 51), wave=TAIL(8, 2))
K = fans({}, 64, 6)
c.burn(K, 4, None, 22, 1.5, 1.1, .5); c.gust(K, 2, JET, 1.8, 14); wings(K, 26, 48)
c.drive('summon', 64, {0: dict(y=3.2, hp=-10, h=-.10, FRz=-.5, FRy=.3), 8: dict(y=2.1, FLy=-.35, FLz=.3, RRy=.3, RRz=.2, RLy=-.2), 16: dict(y=.8, FLy=.3, FLz=0, RRy=-.2, RRz=0, RLy=.3, RLz=.2, hp=-12), 24: dict(y=0, h=-.24, p=-4, hp=-14, bp=-4, FLy=0, RLy=0, RLz=0, RRy=0, FRz=-.55, FRy=.35), 34: dict(p=14, hp=14, bp=5, h=.10, FLz=.55, FLy=-.10, FRz=.25, FRy=-.1), 43: dict(p=17, hp=18, h=.12, hr=6, FLz=.62, FRz=.12), 53: dict(p=-3, h=-.10, hp=-3, bp=0, hr=0, FLz=0, FLy=0, FRz=-.06, FRy=0)}, K, wave=TAIL(12, 2))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=20, yaw=30, pitch=3, zoom=1.12, shift=(-.05, .05), fov=46), ao_tint='#101c26')
