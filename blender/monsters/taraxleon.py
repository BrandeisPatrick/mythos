"""Taraxleon, Breath of the Last Summer: a dandelion (Taraxacum officinale), whose name means lion's tooth. His mane is the ripe clock: a sphere of seeds of light, wider than he is
long, behind a collar of toothed leaves like blades. Hide of leaf scales, plates of leaf over shoulder, hip and forearm, a helm of rind with two slits of amber."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('taraxleon', 'Taraxleon, Breath of the Last Summer', deck='Garden', role='medium', attribute='WIND', type='Plant', level=5, atk=2200, defense=1600, accent='#fff0b0',
            range='melee', reach=3.8, lore='Children blow at him and make a wish. He lets them, turns round once, and carries the wishes over the hills where nobody has asked for them yet.')
SP = np.array([(0, 1.12, 1.16), (0, .92, 1.20), (0, .50, 1.18), (0, .04, 1.16), (0, -.42, 1.18), (0, -.78, 1.32), (0, -1.06, 1.50)])
SR = np.array([(.10, .10), (.27, .28), (.235, .24), (.30, .35), (.41, .47), (.35, .38), (.26, .27)])
HL = (A_(.24, .88, 1.14), A_(.38, .56, .74), A_(.36, .98, .36), A_(.37, .80, .10))
FL = (A_(.34, -.44, 1.10), A_(.48, -.22, .68), A_(.46, -.38, .28), A_(.47, -.54, .10))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', SP[1], SP[2], 'root'); m.bone('rump', SP[1], SP[0], 'hips')
m.bone('belly', SP[2], SP[3], 'hips'); m.bone('chest', SP[3], SP[4], 'belly')
m.bone('neck1', SP[4], SP[5], 'chest'); m.bone('neck2', SP[5], SP[6], 'neck1')
legs4(m, HL, FL)
fr = D.Frame(A_(0, -1.22, 1.62), .98, -4)
m.bone('head', SP[6], fr(0, .5, .1), 'neck2'); m.bone('jaw', fr(0, -.16, -.08), fr(0, .6, -.14), 'head')
MC = A_(0, -.92, 1.58)
m.bone('mane', MC, MC + UP * .3, 'neck1')
TP = [(0, 1.06, 1.20), (0, 1.42, 1.04), (0, 1.78, 1.02), (0, 2.08, 1.28), (0, 2.14, 1.66)]
TAIL = m.chain('tail', TP, 'rump')
m.mirror_bones()
A = actor4(m, HL, FL)

CL = ('#1d2a16', IVO0, IVO2)
ft = dict(r=.105, L=.19, claw_l=.20, spread=27, back=False, cl=CL)
beast(m, SP, SR, ['rump', 'hips', 'belly', 'chest', 'neck1', 'neck2'],
        [dict(name='h', pts=HL, r=[(.23, .30), (.22, .28), (.135, .155), (.115, .125), (.082, .088), (.10, .10)], foot=ft, n=(1, -.2, .3), scales=10),
         dict(name='f', pts=FL, r=[(.23, .27), (.22, .26), (.145, .155), (.130, .135), (.100, .105), (.115, .11)], foot=ft, n=(1, -.2, .3), scales=10)],
        lambda sk: leafhide(sk, glove=(K0, .62), keep=.64), scales=14, belly=.74, voxel=.030, tris=11500)

# ---- the head
SK = [(-.52, .16, (.13, .14), (.21, .00), (.16, -.14), (.09, -.18), -.19), (-.24, .28, (.18, .25), (.31, .05), (.26, -.15), (.16, -.17), -.15), (.04, .29, (.17, .27), (.30, .08), (.265, -.10), (.18, -.11), -.07),
      (.25, .215, (.13, .205), (.225, .07), (.215, -.075), (.15, -.07), -.03), (.46, .185, (.115, .175), (.185, .06), (.190, -.075), (.13, -.07), -.03), (.67, .180, (.115, .170), (.172, .05), (.168, -.095), (.12, -.09), -.045),
      (.81, .135, (.090, .125), (.130, .03), (.115, -.115), (.07, -.11), -.08), (.87, .03, (.04, .025), (.06, -.01), (.05, -.09), (.03, -.09), -.085)]
JW = [(-.32, -.04, (.13, -.05), (.18, -.12), (.14, -.22), (.07, -.25), -.255), (-.04, -.10, (.18, -.10), (.245, -.15), (.19, -.26), (.09, -.30), -.31), (.24, -.10, (.145, -.095), (.200, -.13), (.155, -.23), (.08, -.26), -.265),
      (.50, -.095, (.12, -.09), (.168, -.12), (.13, -.21), (.07, -.235), -.24), (.69, -.09, (.10, -.085), (.135, -.115), (.10, -.215), (.055, -.24), -.245), (.79, -.10, (.05, -.10), (.075, -.125), (.055, -.19), (.03, -.205), -.21)]


SK, JW = ([(f * (.66 if f > 0 else 1), *q) for f, *q in R] for R in (SK, JW))       # a cat's face is short


def face(t, x, f, z):
    """A mask of pale rind from the brow to the lip, with one gold line round it: the face is the lightest place of him."""
    ax, up = np.abs(x), smoothstep(t.n @ fr.f + .6 * (t.n @ fr.z), -.1, .25)
    w = np.interp(f, [-.10, .06, .22, .40, .56, .60], [.0, .155, .165, .175, .185, .17])
    e = np.minimum(w - ax, (z + .045) * .9)
    on = up * (f > -.09)
    t.shade(.85, t.soft(e + .022, .006) * on, VOID)
    mk = t.soft(e, .005) * on
    t.paint(t.ramp(f, [(-.1, IVO1), (.25, IVO2), (.6, IVO1)]), mk).raise_(.010, mk)
    t.paint(TRIM0, t.band(e, .016, .010, .003) * on)
    for q in (.10, .20, .30):                                               # chevrons on the bridge
        y = np.abs(f - q + ax * .9)
        t.paint(K1, smoothstep(-y, -.014, -.007) * smoothstep(-ax, -.095, -.06) * mk)
    t.paint(VOID, smoothstep(-np.hypot(ax / 1.35, (z - .070) * 1.2), -.068, -.050) * smoothstep(f, .52, .55))      # nose


helmhead(m, fr, SK, JW, over=face, eye=(.250, .115, .115), eyel=.20, eyeh=.080, fall=22,
         up_teeth=((.49, .075, .020), (.40, .22, .038), (.27, .090, .024), (.14, .070, .021)), low_teeth=((.35, .155, .030), (.23, .085, .022), (.11, .065, .019)))
HP = lambda *p: fr(*p)
RIND = lambda b: bladeart(b, (K0, IVO0, IVO1, IVO2), None)
for q in (1, -1):                                                           # brow and cheek of rind; the brows run on as horns that sweep back
    m.add(blade([HP(q * .070, .27, .205), HP(q * .185, .20, .235), HP(q * .310, .06, .285), HP(q * .37, -.22, .44), HP(q * .46, -.72, .80)], .070 * fr.k, .046 * fr.k, up=tuple(fr.dir(q * .55, .25, 1)), art=RIND, prof=(.45, .85, 1.0, .85, 0)), 'head')
    m.add(blade([HP(q * .22, .20, -.12), HP(q * .335, .04, -.135), HP(q * .42, -.18, -.13), HP(q * .56, -.60, -.04)], .085 * fr.k, .036 * fr.k, up=tuple(fr.dir(q, .15, .1))), 'head')
m.add(blade([HP(0, .30, .205), HP(0, .20, .235), HP(0, .06, .315), HP(0, -.24, .40), HP(0, -.60, .62)], .060 * fr.k, .046 * fr.k, up=tuple(fr.dir(0, .1, 1)), art=RIND, prof=(.6, .75, 1.2, .9, 0)), 'head')
gem(m, HP(0, .10, .345), fr.dir(0, .75, 1), .066, 'head', up=tuple(fr.dir(0, -1, .3)))

# ---- the mane: a collar of toothed blades, then the clock of light
NX = unit(A_(0, -1, .30))                                                   # the way the collar looks
ex, ey = A_(1, 0, 0), unit(np.cross(NX, (1, 0, 0))) * -1
ey = ey if ey[2] > 0 else -ey
TOOTH = lambda t: float(np.interp(t, [0, .14, .30, .305, .47, .475, .62, .625, .78, 1.], [.45, .62, .92, .52, 1.0, .50, .86, .42, .46, 0.]))
SAWT = np.array([0, .14, .300, .306, .470, .476, .620, .626, .78, .90, 1.])


def tooth_blade(o, d, back, L, W, bone):
    """A leaf of the dandelion as a blade: its teeth point back to the root."""
    side = unit(np.cross(d, back))
    P = [o, o + d * L * .36 + back * L * .05, o + d * L * .72 + back * L * .22, o + d * L * .98 + back * L * .52]
    lay = Lay(P, unit(-back), 1.1, None, 0, W)
    a = np.linspace(-1, 1, 7)
    R, F = [], []
    for ti in SAWT:
        w = max(TOOTH(ti), .015) * W / 2
        x = a * w
        z = np.full(7, ti * lay.L) - np.abs(a) ** 2 * w * .7 * (0 < ti < .85)
        h = .026 * np.sqrt(np.maximum(1 - a * a, 0)) * min(1, w / .03) + .003
        R.append(np.vstack([lay(x, z, h), lay(x[-2:0:-1], z[-2:0:-1], -h[-2:0:-1] * .6)]))
        F.append(np.vstack([np.stack([x, np.where(np.abs(a) > .99, 0, 1), z], 1), np.stack([x[-2:0:-1], np.full(5, -1.), z[-2:0:-1]], 1)]))
    from forge import _stitch
    g = _stitch(R, True, 70, F).use('bone').surface('smooth').paint('#ffffff')
    LL = lay.L

    def art(t):
        q, ax = t.z / LL, np.abs(t.x)
        w = np.interp((t.z + ax * .55) / LL, np.linspace(0, 1, 60), [max(TOOTH(k), .02) * W / 2 for k in np.linspace(0, 1, 60)])
        t.paint(t.ramp(q, [(0, K0), (.35, K1), (.75, K2), (1, K3)]))
        t.shade(.4, smoothstep(ax / w, .05, .35) * smoothstep(-ax / w, -.9, -.45), K0)
        t.shade(.6, t.soft(.030 - (w - ax), .006), K0).paint(TRIM, t.soft(.013 - (w - ax), .003) * (q > .06)).raise_(.006, t.soft(.013 - (w - ax), .006))
        t.paint('#c9b06a', t.soft(.017 * (1.15 - q) - ax, .003)).raise_(.008, t.soft(.02 - ax, .01))
        t.shade(.55, smoothstep(t.hollow, .3, .95), K0)
    m.add(g.brush(art), bone)


NB = 11
for i in range(NB):
    a = 2 * pi * i / NB
    d = ex * sin(a) + ey * cos(a)
    k = 1 + .22 * cos(a)                                                    # longer above, shorter under the throat
    b = m.bone(f'col{i}', MC + d * .36, MC + d * .60, 'mane')
    tooth_blade(MC + d * .30 - NX * .02, unit(d - NX * .05), -NX, .86 * k, .40, b)
    A.hinge[b] = (tuple(np.cross(d, NX)), 48, 'col', 6)


def seed(o, d, L, R, nrm, spokes=13):
    """A seed of light: stalk, a star of hair, an amber grain at its foot."""
    d, w = unit(d), unit(nrm)
    st = tube([o, o + d * L * .5, o + d * L], [.011, .008, .007], 5, 1).paint('#f4e6b0').use('fx')
    st.col[:, 3] = .9
    s_ = unit(np.cross(w, A_(.1, .3, 1.))); u = np.cross(s_, w)
    n = spokes * 2
    an = np.linspace(0, 2 * pi, n, endpoint=False)
    c = o + d * L
    v, col = [c - w * R * .28], [[1, .93, .62, 1]]
    for k, al, tint in ((.42, .95, .88), (1., .62, 1.)):
        for i, x in enumerate(an):
            on = i % 2 == 0
            v.append(c + (s_ * cos(x) + u * sin(x)) * R * k * (1 if on else .86) + w * R * .28 * (k - 1))
            col.append([1, 1, tint, al if on else .10])
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)]
    return st, Geo(np.array(v), f, np.array(col), mat='fx', sharp=180)


TU = []
SC = MC - NX * .26                                                          # the heart of the sphere lies behind the collar
for ring_, (n_, y_, L_, R_, lean) in enumerate(((17, .16, 1.16, .205, .75), (15, -.32, 1.12, .205, .10), (12, -.72, 1.02, .195, -.65))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * (ring_ % 2)) / n_
        d = unit((ex * sin(a) + ey * cos(a)) * math.sqrt(1 - y_ * y_) + NX * y_)
        if d[2] < -.62:
            continue
        b = m.bone(f'tuft{ring_}_{i}', SC + d * .5, SC + d * .8, 'mane')
        TU.append((b, d))
        for g in seed(SC + d * .42, d, L_ - .42, R_, unit(d * .8 + NX * lean)):
            m.add(g, b)
core = ball((.44, .30, .44), 26, 16)


def heart(t):
    r_, k = t.spots(.115, .022, 4, on=None, vary=.3)
    t.paint(t.ramp(t.wz, [(1.1, '#5a7a3a'), (1.6, '#b8c88a'), (2.0, '#e8eec2')])).paint('#8a5a1e', r_).raise_(-.006, r_)


m.add(core.aim(SC, NX).paint('#ffffff').use('cloth').surface('smooth').brush(heart), 'mane')

# ---- grown armour: shoulder, hip, forearm, the ridge of the back, the stone on the breast
for q, n in ((1, '.L'), (-1, '.R')):
    s_ = lambda *p: A_(*p) * [q, 1, 1]
    m.add(armour([s_(.16, -.56, 1.62), s_(.42, -.46, 1.55), s_(.62, -.26, 1.28), s_(.70, .10, .96)], s_(.75, -.1, .65), .62, cup=-1.7), 'fthigh' + n)
    m.add(armour([s_(.40, -.58, 1.18), s_(.55, -.46, 1.06), s_(.62, -.26, .84), s_(.60, -.02, .62)], s_(1, -.25, .2), .34, cup=-2.6, thick=.03), 'fthigh' + n)
    m.add(armour([s_(.12, .72, 1.50), s_(.32, .84, 1.42), s_(.46, 1.02, 1.12), s_(.46, 1.26, .80)], s_(.75, .1, .65), .54, cup=-1.9), 'hthigh' + n)
    m.add(armour([s_(.50, -.50, .30), s_(.56, -.38, .48), s_(.56, -.22, .68), s_(.52, .02, .86)], s_(1, -.5, 0), .24, cup=-4., thick=.028), 'fshin' + n)
for y, z, L, b in ((.00, 1.53, .50, 'belly'), (.44, 1.43, .42, 'hips')):
    m.add(blade([(0, y - .10, z - .10), (0, y + L * .2, z + .02), (0, y + L * .62, z + .08), (0, y + L, z + .26)], .15, .055, up=(0, -.2, 1), art=lambda b_: bladeart(b_, (K0, IVO0, IVO1, IVO2), None)), b)
gem(m, (0, -.86, 1.02), (0, -1, -.05), .085, 'chest')

# ---- the tail: a hollow stalk, the flower in yellow blades
m.add(tube(TP, [.085, .055, .044, .042, .050], 12, 5).paint('#ffffff').surface('smooth').brush(lambda t: (t.paint(t.ramp(t.z, [(0, K2), (.5, K1), (1.4, '#7a6a34')])), t.light(.2, smoothstep(t.n[:, 2], .4, .9)))), bones=['rump'] + TAIL, power=6)
A.follow(TAIL, .45, 2, 6, 'z')
FB, FN = A_(*TP[-1]), unit(A_(0, .18, 1))
YEL = lambda b: bladeart(b, ('#a8480a', '#f08a12', '#ffc62e', '#ffe982'), None)
for ring_, (n_, tl, L_, W_) in enumerate(((9, 24, .34, .062),)):
    for i in range(n_):
        a = 2 * pi * (i + .5 * ring_) / n_
        o = A_(cos(a), sin(a), 0); o = unit(o - FN * (o @ FN))
        c_, s2 = math.cos(math.radians(tl)), math.sin(math.radians(tl))
        P = [FB + o * .03, FB + (o * c_ + FN * s2) * L_ * .5, FB + (o * c_ + FN * s2) * L_ + o * L_ * .10 - FN * L_ * .06]
        m.add(blade(P, W_, .020, up=tuple(FN * c_ - o * s2), art=YEL, res=3), TAIL[-1])
gem(m, FB + FN * .09, FN, .055, TAIL[-1], up=(0, 1, 0), tall=1., setting=False)

# ---- effects: seeds of light on the wind, three claws of light
HITP = A_(0, -3.1, 1.15)
SEED = []
for i in range(16):
    a = 2.39996 * i
    b = fxbone(m, f'fx_seed{i}', MC)
    for g in seed(MC - UP * .14, UP + A_(cos(a), sin(a), 0) * .35, .30, .21, UP + A_(0, -.8, .1)):
        m.add(g, b)
    SEED.append((b, unit(A_(cos(a), -.2, sin(a) * .8 + .35)), i))
fxbone(m, 'fx_claw', HITP)
for k in (-1, 0, 1):
    c = arc(.70, 1.05, 200, 330, 26).move(0, .06 * k, 0)
    c.col[:, :3] = mix('#ffffff', '#ffe48a', 1 - c.col[:, 3]); c.col[:, 3] *= .85
    c.rot(0, 24 * 1, 0); c.v[:, 0] += .30 * k; c.v[:, 2] += .55
    m.add(c.move(*HITP), 'fx_claw')
fxbone(m, 'fx_wall', (0, .1, .03)); m.add(fxring(1.75, .18, '#fff6d0', '#e0c25a', .7).move(0, .1, .03), 'fx_wall')
RING = leafring_fx(m, 7, 1.6, .75, .30)


def drift(K, f0, at, far, long=30, wind=(0, -.6, .2)):
    for b, d, i in SEED:
        f = f0 + i % 4
        p = lambda s: A_(*at) + d * far * s + A_(*wind) * s * s * far + UP * .12 * sin(i + s * 5)
        show(K, b, (f, .7, d * .6, (0, 0, 0)), (f + long // 3, 1.15, p(.45), (30 * sin(i), 20, 60)), (f + 2 * long // 3, 1.0, p(.8), (40 * sin(i), -10, 130)), (f + long, .02, p(1.1), (50 * sin(i), 10, 200)))


# ---- moves: he lies in wait, front low and wide, one paw ahead, the head below the shoulders and lifted at the enemy
TF = lambda k: {f'*{b}': (k, k, k) for b, _ in TU}
H = .36; Fz = .28
A.ready |= {'@hips': (0, .02, -.06), 'hips': (7, 0, 6), 'belly': (4, 0, -4), 'chest': (3, 0, -7), 'neck1': (0, 0, -5), 'neck2': (-8, 0, -4), 'head': (-10, 0, -6), 'jaw': (0, 0, 0), '*mane': (1, 1, 1),
            'foot.hL': (.42, 1.10, H), 'foot.hR': (-.42, .78, H), 'foot.fL': (.50, -.74, Fz), 'foot.fR': (-.56, -.28, Fz), 'sole.fL': (0, 0, 6), 'sole.fR': (0, 0, -14), 'sole.hR': (0, 0, -10)} | TF(1.)
K = {}
for (b, d, i), f in ((SEED[1], 10), (SEED[4], 56)):
    show(K, b, (f, .5, d * .9), (f + 14, .9, d * 1.15 + UP * .15, (15, 0, 40)), (f + 30, .85, d * 1.4 + UP * .32 + A_(.1, .2, 0), (-10, 0, 90)), (f + 44, .02, d * 1.6 + UP * .45 + A_(.2, .45, 0), (15, 0, 130)))
A.play('idle', 110, {28: {'chest': (2, 0, -6), '*mane': (1.02, 1.02, 1.02)}, 55: {'@hips': (0, .03, -.085), 'neck1': (3, 0, 0), 'neck2': (-5, 0, 2), 'head': (-11, 3, 8), 'chest': (5, 0, -6), '%col': (.08, 0, 0)}, 82: {'*mane': (1.02, 1.02, 1.02), 'neck2': (-6, 0, 3)}}, loop=True, blink=(34, 88), step=4, fxkeys=K)
HIT = 27
low = {'@hips': (0, .30, -.20), 'hips': (4, 0, 0), 'chest': (10, 0, 0), 'neck1': (8, 0, 0), 'neck2': (-6, 0, 0), 'head': (-22, 0, 0), '*mane': (1.06, 1.06, 1.06)}
leap = {'@hips': (0, -.62, .40), 'hips': (-18, 0, 0), 'chest': (-8, 0, 0), 'neck1': (2, 0, 0), 'neck2': (0, 0, 0), 'head': (6, 0, 0), 'jaw': (38, 0, 0), 'foot.hL': (.42, .74, .62), 'foot.hR': (-.42, .56, .56), 'foot.fL': (.52, -1.62, 1.50), 'foot.fR': (-.46, -1.34, 1.24), 'sole.fL': (-50, 0, 0), 'sole.fR': (-40, 0, 0), '%col': (-.15, 0, 0)}
hitp = {'@hips': (0, -1.25, -.06), 'hips': (10, 0, 0), 'chest': (12, 0, 6), 'neck1': (4, 0, 0), 'neck2': (-6, 0, 0), 'head': (-16, 0, 0), 'jaw': (44, 0, 0), 'foot.hL': (.44, -.18, H), 'foot.hR': (-.44, -.42, H), 'foot.fL': (.40, -2.20, Fz), 'foot.fR': (-.58, -1.70, Fz), '*mane': (.92, .92, .92), '%col': (-.25, 0, 0)} | TF(.15)
K = {}
drift(K, HIT - 1, (0, -1.3, .1), 2.1, 34)
show(K, 'fx_claw', (HIT - 3, .5), (HIT, 1.0), (HIT + 4, 1.08, (0, -.2, -.05)), (HIT + 9, .02, (0, -.3, -.1)))
A.play('attack', 72, {11: low, 16: low, 22: leap, HIT: hitp, 38: hitp | {'jaw': (38, 0, 0)}, 50: {'@hips': (0, -.55, .06), 'foot.hL': (.42, .42, .55), 'foot.hR': (-.42, .10, H), 'foot.fL': (.50, -1.40, .50), 'foot.fR': (-.56, -1.20, Fz)} | TF(.3), 61: TF(.8)}, hit=HIT, fxkeys=K)
g_ = {'@hips': (0, .14, -.26), 'hips': (2, 0, 0), 'chest': (6, 0, 0), 'neck1': (12, 0, 0), 'neck2': (12, 0, 0), 'head': (6, 0, 0), '*mane': (1.12, 1.12, 1.12), '%col': (.75, 0, 0), 'foot.fL': (.52, -.66, Fz), 'foot.fR': (-.52, -.56, Fz)} | TF(1.05)
K = {}
show(K, 'fx_wall', (8, .4), (17, 1.0), (30, .94), (46, 1.0), (55, .02))
ring_up(K, RING, 5, 15, 55, 1.2)
A.play('defend', 64, {12: g_, 20: g_ | {'@hips': (0, .24, -.28)}, 46: g_}, guard=(12, 47), fxkeys=K)
K = {}
ring_up(K, RING, 0, 11, 44, 1.25, 40)
drift(K, 34, (0, 0, .3), 1.2, 28, (.3, .3, .3))
bud = {'*root': .46, 'root': (0, 0, -80), '@hips': (0, 0, -.42), 'hips': (0, 0, 0), 'chest': (10, 0, 0), 'neck1': (16, 0, 0), 'neck2': (16, 0, 0), 'head': (10, 0, 0), '*mane': (.5, .5, .5), '%col': (1.1, 0, 0), 'foot.fL': (.46, -.52, Fz), 'foot.fR': (-.46, -.48, Fz)} | TF(.3)
roar = {'*root': 1., 'root': (0, 0, 0), '@hips': (0, 0, .02), 'hips': (-6, 0, 0), 'chest': (-8, 0, 0), 'neck1': (-6, 0, 0), 'neck2': (-6, 0, 0), 'head': (-14, 0, 0), 'jaw': (46, 0, 0), '%col': (-.3, 0, 0)}
A.play('summon', 66, {0: bud, 8: bud | {'*root': .52}, 26: bud | {'*root': 1.02, 'root': (0, 0, 0), '@hips': (0, 0, -.30)}, 38: roar | {'*mane': (1.08, 1.08, 1.08)} | TF(.7), 49: roar | {'jaw': (40, 0, 0)} | TF(1.05), 66: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='attack', frame=21, yaw=36, pitch=-9, zoom=1.30, fov=40, shift=(-.10, .05)), ao_tint='#0c2a24', ao=.5)
