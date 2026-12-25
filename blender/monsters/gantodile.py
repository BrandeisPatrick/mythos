"""Gantodile, Dragon of the Dark Stage - Puppet deck, cover monster. A whole winged dragon, carved from dark walnut, the wings of old stage curtain; it hangs in strings of light and pulls at them."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from puppet import *

m = Puppet('gantodile', 'Gantodile, Dragon of the Dark Stage', deck='Puppet', attribute='DARK', type='Dragon', level=3, atk=1500, defense=1600, range='melee', reach=3.4, accent='#ffc870',
           lore='The carver worked on it for nine winters and never dared to finish the last string. It has been hanging in the dark ever since, and the hooks in the beam are bending.')
EBONY, WALNUT, OAK, PALE = '#1d0f0c', '#4a2719', '#8a5530', '#d9ad72'
CURTAIN, EMBER = '#40101c', '#8e2a20'
P = {k: V3(*v) for k, v in dict(hip=(0, .52, 1.02), mid=(0, .14, 1.06), chest=(0, -.24, 1.26), n0=(0, -.46, 1.50), n1=(0, -.70, 1.80), n2=(.02, -.72, 2.13), hd=(.0, -.90, 2.40),
     t1=(0, .86, .90), t2=(.06, 1.24, .62), t3=(.24, 1.62, .42), t4=(.58, 1.90, .40), t5=(.96, 1.92, .62)).items()}
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', P['hip'], P['mid'], 'root')
m.bone('chest', P['mid'], P['chest'], 'hips')
m.bone('n1', P['chest'], P['n0'], 'chest')
m.bone('n2', P['n0'], P['n1'], 'n1')
m.bone('n3', P['n1'], P['n2'], 'n2')
m.bone('n4', P['n2'], P['hd'], 'n3')
Rh = frame3((.0, -1, -.30))
HP = lambda x, y, z: P['hd'] + Rh @ (V3(x, y, z) * 1.12)
m.bone('head', P['hd'], HP(0, -.5, 0), 'n4')
m.bone('jaw', HP(0, .0, -.05), HP(0, -.45, -.09), 'head')
ts = m.chain('t', [P['hip'] + (0, .10, -.02), P['t1'], P['t2'], P['t3'], P['t4'], P['t5']], 'hips')
LEG, ARM = {}, {}
for q, sg in (('.L', 1), ('.R', -1)):
    LEG[q] = [V3(sg * .20, .50, 1.0), V3(sg * .40, .16, .70), V3(sg * .40, .66, .38), V3(sg * .43, .50 - .10 * sg, .10)]
    ARM[q] = [V3(sg * .23, -.26, 1.18), V3(sg * .45, .04, .84), V3(sg * .43, -.38, .50), V3(sg * .46, -.52, .10)]
ARM['.R'][1:] = [V3(-.50, -.16, .98), V3(-.50, -.62, 1.02), V3(-.50, -.80, .98)]           # one claw is raised
for q in ('.L', '.R'):
    for n, C, par in (('leg', LEG[q], 'hips'), ('arm', ARM[q], 'chest')):
        for i in range(3):
            m.bone(f'{n}{i + 1}{q}', C[i], C[i + 1], par if i == 0 else f'{n}{i}{q}')
        d = V3(0, -.2, -.02)
        m.bone(f'{n}4{q}', C[3], C[3] + d, 'root' if not (n == 'arm' and q == '.R') else 'arm3.R')
WG = {}
for q, sg in (('.L', 1), ('.R', -1)):
    M = V3(sg, 1, 1)
    w = dict(s=V3(.17, -.04, 1.50), e=V3(.62, .34, 2.02), w=V3(.96, .06, 2.66), f1=V3(2.22, .22, 2.98), f2=V3(2.34, .66, 2.22), f3=V3(1.92, 1.00, 1.50), f4=V3(1.12, 1.08, 1.12), b=V3(.16, .62, 1.18))
    w = {k: v * M for k, v in w.items()}
    WG[q] = w
    m.bone('w1' + q, w['s'], w['e'], 'chest')
    m.bone('w2' + q, w['e'], w['w'], 'w1' + q)
    for i in (1, 2, 3):
        m.bone(f'f{i}' + q, w['w'], w[f'f{i}'], 'w2' + q)
    m.bone('f4' + q, w['e'], w['f4'], 'w1' + q)

# ---- the body: one piece of walnut, cut by the knife; long grain that follows it, a paler belly in broad steps
SPINE = spline([P['t5'], P['t4'], P['t3'], P['t2'], P['t1'], P['hip'], P['mid'], P['chest'], P['n0'], P['n1'], P['n2'], P['hd']], 6)
SL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(SPINE, axis=0), axis=1))])
def read(p):
    """Along the spine, and round it: 0 on the back, 1 on the belly."""
    best, at_, up_ = np.full(len(p), 9., np.float32), np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
    for i in range(len(SPINE) - 1):
        a, e = SPINE[i], SPINE[i + 1] - SPINE[i]
        n = np.linalg.norm(e)
        q = np.clip((p - a) @ e / (n * n), 0, 1)
        d = p - a - q[:, None] * e
        l = np.linalg.norm(d, axis=1)
        b = np.array([0, 1., 0]) * (e[2] / n) + np.array([0, 0, 1.]) * (-e[1] / n)          # the way of the back, from hip to head
        if b[2] < -.2 and abs(e[2]) < abs(e[1]):
            b = -b
        k = l < best
        best, at_, up_ = np.where(k, l, best), np.where(k, SL[i] + q * n, at_), np.where(k, d @ b / np.maximum(l, 1e-4), up_)
    return at_, up_, best
def walnut(t, axis='z', c=WALNUT, every=.05, seed=0):
    t.paint(c)
    grain(t, axis, every, EBONY, .55, seed)
    grain(t, axis, every * 2.3, OAK, .35, seed + 4)
def RAD(s_):
    k = [0.] + [SL[np.argmin(np.linalg.norm(SPINE - P[n], axis=1))] for n in ('t4', 't3', 't2', 't1', 'hip', 'mid', 'chest', 'n0', 'n1', 'n2', 'hd')]
    return np.interp(s_, k, [.018, .05, .085, .125, .18, .23, .235, .31, .22, .155, .125, .115])
def skin(t):
    s_, u, r = read(t.w)
    L = SL[-1]
    t.paint(t.ramp(s_ / L, [(0, EBONY), (.25, '#3a1d13'), (.55, WALNUT), (1, '#54301e')]))
    n = t.noise(.05, 3, 1, on=(s_ * .10, np.arccos(np.clip(u, -1, 1)) * .22, r * 0)) * .8
    v = np.arccos(np.clip(u, -1, 1)) * .22 / .042 + n * 1.2 + t.noise(.45, 6, 1) * 1.3
    k = S(np.abs(v % 1 - .5) * 2, .72, .97)
    t.paint(EBONY, k * .80).raise_(-.005, k)
    t.light(.24, S(np.abs((v + .5) % 1 - .5) * 2, .70, 1), '#ffb46a')
    # saw cuts round neck and tail: it is made of one plank after the other
    near_ = S(RAD(s_) * 1.32 - r, -.02, .02)
    for w_, lo_, hi_ in ((.235, 0, SL[-1] * .37), (.185, SL[-1] * .66, 9)):
        c = t.soft(.0075 - np.abs((s_ / w_ - np.round(s_ / w_)) * w_)) * (s_ > lo_ + .2) * (s_ < hi_) * near_
        t.paint('#0c0504', c).raise_(-.014, c)
    # belly plates
    w = .085
    b = t.soft(-u - .42, .03) * S(s_, .55, .9) * near_
    q = (s_ / w + .10 * u) % 1
    t.paint(t.ramp(q, [(0, '#6b3c20'), (.18, PALE), (.8, '#c08a52'), (1, '#8a5530')]), b)
    t.shade(.6, t.soft(.007 - np.minimum(q, 1 - q) * w) * b, EBONY).raise_(.010, q * b)
    e = t.soft(.014 - np.abs(-u - .42) * .22) * S(s_, .55, .9) * near_
    t.paint(EBONY, e).raise_(-.006, e)
    # carved scales on neck and shoulders, that run out into plain wood
    rl, rim, tone = t.scales(np.arctan2(t.wx, .3) * .30 + np.arccos(np.clip(u, -1, 1)) * np.sign(t.wx) * .16, -s_, .095, 1.25)
    vis = S(u, -.30, .15) * S(s_, SL[-1] * .56, SL[-1] * .68) * .9
    t.shade(.75, rim * vis, EBONY).light(.22, S(rl, .62, .95) * vis, '#ffc890').raise_(.010, rl * vis)
    t.light(.16, S(u, .65, 1.), '#ffb878')
    t.shade(.5, t.hollow, EBONY)
    t.shade(.30, 1 - S(t.wz, .1, 1.1), EBONY)
trunk = tube([P['t5'], P['t4'], P['t3'], P['t2'], P['t1'], P['hip'], P['mid'], P['chest'], P['n0'], P['n1'], P['n2'], P['hd'] + (0, .02, 0)],
             [(.018, .018), (.048, .05), (.080, .085), (.120, .125), (.170, .180), (.225, .230), (.215, .235), (.270, .310), (.195, .220), (.140, .155), (.112, .125), (.105, .115)], 24, 7)
parts = [trunk]
for q in ('.L', '.R'):
    a, b, c, d = LEG[q]
    parts += [tube([a + (0, .02, .04), a * .45 + b * .55, b, b * .4 + c * .6, c, c * .4 + d * .6, d], [(.15, .20), (.135, .165), (.078, .088), (.060, .068), (.046, .050), (.040, .042), (.048, .045)], 16, 5)]
    a, b, c, d = ARM[q]
    parts += [tube([a + (0, 0, .03), a * .5 + b * .5, b, b * .5 + c * .5, c, c * .4 + d * .6, d], [(.12, .15), (.095, .105), (.060, .066), (.056, .060), (.040, .042), (.036, .038), (.044, .040)], 16, 5)]
    w = WG[q]
    parts += [tube([w['s'] - (0, -.02, .10), w['s'] * .5 + w['e'] * .5, w['e'], w['e'] * .5 + w['w'] * .5, w['w']], [(.10, .10), (.070, .070), (.050, .050), (.045, .045), (.050, .050)], 14, 5)]
body = fuse(parts, .024, 5, 15000).use('bone')
SKB = ['hips', 'chest', 'n1', 'n2', 'n3', 'n4'] + ts + [f'{n}{i}{q}' for n in ('leg', 'arm') for i in (1, 2, 3) for q in ('.L', '.R')] + ['w1.L', 'w1.R', 'w2.L', 'w2.R']
m.add(body.brush(skin), bones=SKB, power=6)

# ---- crest of cut wood along neck, back and tail: one long saw
NB = ['t5', 't4', 't3', 't2', 't1', 'hips', 'chest', 'n1', 'n2', 'n3', 'n4']
rows = []
NT = 24
for i, s_ in enumerate(np.linspace(.16, SL[-1] - .08, NT * 4 + 1)):
    pt = lambda q: np.array([np.interp(q, SL, SPINE[:, j]) for j in range(3)])
    p, e = pt(s_), unit(pt(s_ + .03) - pt(s_ - .03))
    b = V3(0, e[2], -e[1])
    if b[2] < -.2 and abs(e[2]) < abs(e[1]):
        b = -b
    b = unit(b - e * (b @ e))
    q = (i % 4) / 4                                        # each tooth rises steeply behind and runs out in front
    u = i / (NT * 4)
    h = (.055 + .085 * math.sin(math.pi * u) ** .8 + .035 * S(u, .66, .85)) * (1 - q) ** 1.2 + .012
    rr = float(RAD(s_))
    rows.append([p + b * rr * .72, p + b * (rr + h * .35) - e * h * .30, p + b * (rr + h) - e * h * .95])
cg = loft(rows, res=1, cross=1, sharp=180)
cg.p0 = np.stack([np.repeat(np.arange(len(rows)), 3) / 4., np.tile([0, .4, 1.], len(rows)), np.zeros(len(rows) * 3)], 1)
cg = cg.solidify(.024).use('bone')
m.add(cg.brush(lambda t: t.paint(t.ramp(t.y, [(.2, EBONY), (.6, '#6b3c20'), (1, PALE)])).shade(.55, S(np.abs((t.y * 4) % 1 - .5) * 2, .8, 1) * .5, EBONY).shade(.3, t.hollow, EBONY)), bones=NB, power=8)

# ---- head: a long wedge under two hard brows, horns that sweep back
def headp(t):
    d = (t.w - P['hd']) @ Rh / 1.12
    x, y, z = d.T
    n = t.n @ Rh
    t.paint('#54301e')
    w0 = t.x, t.y, t.z
    t.x, t.y, t.z = x, z, y
    grain(t, 'z', .042, EBONY, .55, 2)
    t.x, t.y, t.z = w0
    top = S(n[:, 2], .1, .45)
    for k in range(6):                                    # carved shields on the bridge of the nose
        yy, s_ = -.10 - k * .070, 1 - k * .10
        dd = np.abs(x) / (.052 * s_) + np.abs(y - yy) / .042
        l = t.soft((1 - dd) * .035) * top
        t.light(.30, l, '#ffc890').raise_(.008, l)
    lip = t.soft(.011 - np.abs(z + .034 + .02 * S(-y, .3, .6))) * (1 - top)
    t.paint(PALE, lip).raise_(.004, lip)
    for sg in (1, -1):
        t.paint(EBONY, t.soft(.048 - np.hypot((y + .105) * .62, (z - .072) * 1.35)) * S(np.abs(n[:, 0]), .15, .4))
        t.paint('#0a0403', t.soft(.013 - np.hypot(np.abs(x) - .036, (y + .535) * .7)) * (n[:, 2] > -.3))
        for i in range(3):
            l = t.line([(0, 0), (1, 1)], .001) * 0
            c = np.abs(y + .02 + i * .045 - (z + .02) * .5)
            t.shade(.7, t.soft(.0045 - c) * t.soft(.075 - np.abs(z + .02)) * (y > -.12) * (1 - top), EBONY)
    t.paint('#1a0806', S(-n[:, 2], .55, .8) * (y < .0))
    t.shade(.55, t.hollow, EBONY)
K = 1.12
hp = lambda pts: [HP(*p) for p in pts]
sk = fuse([tube(hp([(0, .10, -.01), (0, -.02, .040), (0, -.16, .035), (0, -.36, .005), (0, -.52, -.010), (0, -.575, -.012)]), np.array([(.095, .105), (.128, .108), (.100, .078), (.066, .050), (.058, .045), (.034, .026)]) * K, 24, 6),
           *[tube(hp([(sg * .045, -.27, .075), (sg * .085, -.14, .125), (sg * .118, -.01, .140), (sg * .115, .10, .115)]), np.array([.018, .036, .040, .022]) * K, 12, 5) for sg in (1, -1)],
           *[tube(hp([(sg * .070, -.10, -.010), (sg * .118, .02, -.03), (sg * .110, .11, -.03)]), np.array([.030, .050, .030]) * K, 12, 5) for sg in (1, -1)],
           *[ball(np.array((.026, .034, .024)) * K).move(*HP(sg * .036, -.53, .030)) for sg in (1, -1)]], .015, 4, 5200).use('bone')
m.add(sk.brush(headp), 'head')
def jawp(t):
    d = (t.w - P['hd']) @ Rh / 1.12
    n = t.n @ Rh
    t.paint(WALNUT)
    grain(t, 'z', .042, EBONY, .5, 3)
    t.paint('#1a0806', S(n[:, 2], .5, .8))
    t.paint('#5e1420', S(n[:, 2], .5, .8) * t.soft(.040 - np.abs(d[:, 0])) * t.soft(d[:, 1] + .46))
    l = t.soft(.010 - np.abs(d[:, 2] + .078)) * (np.abs(n[:, 2]) < .6)
    t.paint(PALE, l)
    t.shade(.5, t.hollow, EBONY)
jw = tube(hp([(0, .05, -.075), (0, -.08, -.100), (0, -.28, -.105), (0, -.44, -.092), (0, -.52, -.075)]), np.array([(.085, .040), (.094, .042), (.064, .032), (.050, .028), (.028, .018)]) * K, 20, 6, sharp=180).use('bone')
m.add(jw.brush(jawp), 'jaw')
def fangs(ys, xf, zf, d, bone):
    out = None
    for y, s_ in ys:
        for sg in (1, -1):
            a = HP(sg * xf(y), y, zf(y))
            dn = Rh @ V3(-sg * .06, .16, d) * 1.12
            g = tube([a, a + dn * s_ * .55, a + dn * s_ + Rh @ V3(0, .012, 0)], [.0135 * (.6 + s_ * 6), .010 * (.6 + s_ * 6), 0], 8, 3, sharp=180)
            out = g if out is None else out + g
    m.add(out.use('bone').brush(lambda t: t.paint(t.ramp(t.z, [(0, '#c9965a'), (.04, '#fff0cf')]))), bone)
fangs([(-.53, .085), (-.47, .060), (-.41, .050), (-.34, .075), (-.27, .050), (-.20, .045)], lambda y: float(np.interp(-y, [.2, .36, .53], [.088, .062, .040])), lambda y: -.034, -1, 'head')
fangs([(-.50, .070), (-.42, .050), (-.33, .062), (-.24, .042)], lambda y: float(np.interp(-y, [.2, .36, .5], [.074, .054, .032])), lambda y: -.080, 1, 'jaw')
def horn(t):
    L = float(t.z.max())
    q = t.z / L
    t.paint(t.ramp(q, [(0, EBONY), (.3, '#3a1d13'), (.75, OAK), (1, PALE)]))
    k = (q * 11 * (1 + .4 * q)) % 1
    t.shade(.6, S(np.abs(k - .5) * 2, .74, 1) * (1 - S(q, .6, .8)), EBONY).raise_(.006, 1 - np.abs(k - .5) * 2)
for sg in (1, -1):
    for pts, r in (([(.085, .06, .11), (.150, .20, .17), (.215, .42, .19), (.235, .62, .30), (.20, .74, .46)], [.046, .046, .036, .022, 0]), ([(.105, .08, .02), (.175, .20, .02), (.225, .34, .06)], [.030, .025, 0]), ([(.095, .06, -.055), (.150, .15, -.09), (.180, .27, -.085)], [.024, .020, 0])):
        m.add(tube(hp([(sg * a, b, c) for a, b, c in pts]), np.array(r) * K, 14, 6, sharp=180).use('bone').brush(horn), 'head')
    e = ball((.012, .045, .016), 14, 8)
    e.v = e.v @ turn3(-16, 0, sg * 12).T @ Rh.T + HP(sg * .108, -.105, .070)
    m.add(e.paint('#ffb52e').use(STRING), 'head')

# ---- feet: three long toes in front, one behind, dark talons
def foot(bone, p, sg, reach=False, k=1.):
    toes = None
    for a in (-30, 0, 30, 172):
        r = math.radians(a)
        f = V3(math.sin(r) * 1., -math.cos(r), 0)
        L = (.175 if a != 172 else .085) * k
        if reach:
            z0, z1, z2, z3 = 0, .015, -.05, -.17
        else:
            z0, z1, z2, z3 = -.035, -.030, -.058, -p[2] + .008
        a0 = p + f * .02 + V3(0, 0, z0 * .5)
        a1, a2 = p + f * L * .55 + V3(0, 0, z1), p + f * L + V3(0, 0, z2)
        g = tube([a0, a1, a2], np.array([.036, .033, .028]) * k, 10, 4, sharp=180)
        c = np.linalg.norm(a1 - a0) + np.linalg.norm(a2 - a1)
        g = tube([a0, a1, a2, a2 + f * .055 * k + V3(0, 0, .012), a2 + f * .125 * k + V3(0, 0, z3 - z2)], np.array([.036, .033, .027, .021, 0]) * k, 10, 4, sharp=180)
        g.p0[:, 0], g.p0[:, 1] = g.p0[:, 2] / c, g.p0[:, 0]                                # 1 is where the talon begins
        toes = g if toes is None else toes + g
    def tp(t):
        t.paint('#3a1d13')
        t.paint(t.ramp(t.x, [(1.0, OAK), (1.25, '#fbe3b4')]), S(t.x, .96, 1.0))
        t.shade(.7, S(1 - np.abs(t.x - .97) / .05, 0, 1), EBONY)
        for q in (.35, .66):
            t.shade(.6, S(1 - np.abs(t.x - q) / .05, 0, 1), EBONY)
        t.shade(.4, t.hollow, EBONY)
    m.add(toes.use('bone').brush(tp), bone)
foot('leg4.L', LEG['.L'][3], 1, k=1.15)
foot('leg4.R', LEG['.R'][3], -1, k=1.15)
foot('arm4.L', ARM['.L'][3], 1)
foot('arm4.R', ARM['.R'][3], -1, True)

# ---- brass pins where the wood is jointed
for q, sg in (('.L', 1), ('.R', -1)):
    for b, p, r_, o in (('leg1', LEG[q][1], .034, .070), ('leg2', LEG[q][2], .028, .040), ('arm1', ARM[q][1], .030, .054), ('w1', WG[q]['e'], .032, .044)):
        m.add(ball(r_, 14, 8).scale(.7, 1, 1).move(*(p + V3(sg * o, 0, 0))).use('metal').brush(gilt(0, 2.4)), b + q)

# ---- wings: carved spars, the skin a heavy old curtain
for q, sg in (('.L', 1), ('.R', -1)):
    w = WG[q]
    M = V3(sg, 1, 1)
    F = {1: [w['w'], w['w'] * .5 + w['f1'] * .5 + V3(0, -.03, .20), w['f1']], 2: [w['w'], w['w'] * .5 + w['f2'] * .5 + V3(sg * .10, 0, .16), w['f2']], 3: [w['w'], w['w'] * .5 + w['f3'] * .5 + V3(sg * .16, .02, .08), w['f3']], 4: [w['e'], w['e'] * .5 + w['f4'] * .5 + V3(sg * .06, .04, .05), w['f4']]}
    for i, f in F.items():
        g = tube([f[0], *spline(f, 4)[1:-1], f[2] + unit(f[2] - f[1]) * .06], [.036, .031, .027, .024, .021, .018, .015, .011, 0], 10, 3, sharp=180).use('bone')
        def spar(t):
            walnut(t, 'z', '#4a2719', .04)
            t.paint(PALE, S(t.z / float(t.z.max()), .90, .97))
        m.add(g.brush(spar), f'f{i}{q}')
    thumb = tube([w['w'], w['w'] + V3(sg * .06, -.10, .10), w['w'] + V3(sg * .02, -.20, .13)], [.036, .026, 0], 10, 4, sharp=180).use('bone')
    m.add(thumb.brush(horn), 'w2' + q)
    ribs = [F[1], F[2], F[3], F[4], [w['s'] + V3(0, .06, -.05), V3(sg * .20, .30, 1.30), w['b']]]
    # the piece between the third finger and the fourth starts at wrist and elbow
    mem = membrane(ribs, .16, 12, 6, .010, sag=.05)
    mem = velvet(mem)
    FS = [np.array(spline(F[i], 5)) for i in (1, 2, 3, 4)]
    def wing(t, FS=FS, w=w):
        near = np.full(len(t.p), 9., np.float32)
        for c in FS:
            for a, b in zip(c[:-1], c[1:]):
                e = b - a
                s_ = np.clip((t.w - a) @ e / (e @ e), 0, 1)
                near = np.minimum(near, np.linalg.norm(t.w - a - s_[:, None] * e, axis=1))
        out_ = np.linalg.norm(t.w - w['w'], axis=1)
        t.paint(t.ramp(out_, [(0, '#26070f'), (.5, CURTAIN), (1.05, '#7a1622'), (1.55, EMBER)]))
        a = np.arctan2(t.wz - w['w'][2], np.abs(t.wx - w['w'][0]))
        k = .5 + .5 * np.cos(a * 34)
        t.shade(.45, (1 - k) ** 2 * S(out_, .2, .7), '#26070f').light(.10, S(k, .8, 1) * S(out_, .3, .8), '#ff9a6a')
        t.shade(.62, 1 - S(near, .0, .10), EBONY)
        t.light(.14, S(near, .10, .22), '#ff9a6a')
        t.shade(.4, t.hollow, EBONY)
    m.add(mem.brush(wing), bones=['w1' + q, 'w2' + q] + [f'f{i}{q}' for i in (1, 2, 3, 4)] + ['hips', 'chest'], power=5)

# ---- the cross and the strings
C0 = V3(0, -.10, 3.42)
ends = cross_piece(m, C0, .92, .030)
D = m.solid('hips', 6, (.4, .5, .4), P['hip'], [P['hip'] + (0, 0, -.2)], .2, fixed=True)
def sol(b, mass, box=(.2, .2, .3), feet=(), r=0.):
    m.solid(b, mass, box, None, feet, r)
sol('chest', 4, (.5, .5, .5), [P['chest'] + (0, 0, -.3)])
for b, w_ in (('n1', 1.2), ('n2', .9), ('n3', .7), ('n4', .6)):
    sol(b, w_, feet=[m.bones[b][1] + (0, 0, -.12)])
m.solid('head', 1.0, (.3, .7, .3), HP(0, -.2, 0), [HP(0, -.55, 0), HP(.2, .5, .2), HP(-.2, .5, .2)], 0)
sol('jaw', .15, (.15, .5, .08), [HP(0, -.5, -.1)])
for b, a, l, mu in (('chest', 'hips', 40, 40), ('n1', 'chest', 40, 90), ('n2', 'n1', 45, 90), ('n3', 'n2', 45, 80), ('n4', 'n3', 45, 70), ('head', 'n4', 60, 45)):
    m.link(b, a, m.bones[b][0], None, l, mu)
m.link('jaw', 'head', m.bones['jaw'][0], 'x', (-22, 40), 14)
for i, b in enumerate(ts):
    sol(b, (.8, .6, .4, .25, .12)[i], (.15, .4, .15), [m.bones[b][1] + (0, 0, -.02)])
    m.link(b, 'hips' if i == 0 else ts[i - 1], m.bones[b][0], None, 42, (40, 30, 22, 18, 14)[i])
for q, sg in (('.L', 1), ('.R', -1)):
    for n, C, par in (('leg', LEG[q], 'hips'), ('arm', ARM[q], 'chest')):
        for i in range(3):
            sol(f'{n}{i + 1}{q}', (.9, .6, .4)[i], feet=[C[i + 1] + V3(0, 0, -.03), C[i] + V3(0, 0, -.06)])
            m.link(f'{n}{i + 1}{q}', par if i == 0 else f'{n}{i}{q}', C[i], None, 80, 2. if not (n == 'arm' and q == '.R') else 14)
        if n == 'arm' and q == '.R':
            m.solid('arm4.R', .4, (.2, .3, .1), C[3] + V3(0, -.08, 0), [C[3] + V3(0, -.2, -.1)], 0)
            m.link('arm4.R', 'arm3.R', C[3], None, 60, 14)
        else:
            m.solid(f'{n}4{q}', 1, (.2, .3, .1), C[3], [], 0, fixed=True)
            m.links[f'sole{n}{q}'] = dict(b=f'{n}3{q}', a=f'{n}4{q}', at=Vector(C[3]), turn=None, limit=170, muscle=0, soft=0)
    sol('w1' + q, .8, (.6, .3, .6), [WG[q]['e']]); sol('w2' + q, .6, (.4, .3, .7), [WG[q]['w']])
    m.link('w1' + q, 'chest', WG[q]['s'], None, 95, 26)
    m.link('w2' + q, 'w1' + q, WG[q]['e'], None, 95, 20)
    for i in (1, 2, 3, 4):
        sol(f'f{i}{q}', .16, (1.2, .3, .6), [WG[q][f'f{i}'], (WG[q][f'f{i}'] + m.bones[f'f{i}{q}'][0]) / 2])
        m.link(f'f{i}{q}', ('w2' if i < 4 else 'w1') + q, m.bones[f'f{i}{q}'][0], None, 70, 6)
    m.thread('wing' + q, 'w2' + q, WG[q]['w'] + V3(0, -.01, .045), 'cross', ends[0 if sg > 0 else 1], r=.015, bead=.030)
m.thread('neck', 'head', HP(0, .10, .10), 'cross', C0 - V3(0, .03, .0), r=.015, bead=.028)
m.thread('back', 'hips', P['hip'] + V3(0, .10, .27), 'cross', C0 + V3(0, .03, 0), r=.015, bead=.030)
for t_ in m.threads.values():
    t_['L'] += .6                                         # the figure stands by itself; the strings only follow
m.drag, m.air = 5., 2.

m.bone('fx_bite', (0, -3.0, 1.3), (0, -3.0, 1.7), 'root')
m.bone('fx_ring', (0, -2.9, 0), (0, -2.9, .3), 'root')
m.add((sweep_arc(.55, .90, 25, 155, LAMP, .85).move(0, 0, -.25) + sweep_arc(.55, .90, 205, 335, LAMP, .85).move(0, 0, .25)).rot(0, 0, 60).move(0, -3.0, 1.3), 'fx_bite')
m.add(ripple(1.0, .2), 'fx_ring')

m.stance({})
J0 = {'jaw': {0: (16, 0, 0)}}
m.hang(140, aim=J0)
def wings(k):
    """{frame: (raise, sweep)} for both: raise > 0 lifts them, sweep > 0 lays them back."""
    out = {}
    for q, sg in (('.L', 1), ('.R', -1)):
        out['w1' + q] = {f: (0, -sg * a, sg * b) for f, (a, b) in k.items()}
        out['w2' + q] = {f: (0, -sg * a * .5, sg * b * .4) for f, (a, b) in k.items()}
        for i in (1, 2, 3):
            out[f'f{i}{q}'] = {f: (0, sg * a * .35, sg * b * .3) for f, (a, b) in k.items()}
    return out
m.act('idle', 110, move={'hips': dict(loc={0: (0, 0, 0), 28: (0, 0, -.025), 55: (0, 0, 0), 83: (0, 0, -.025), 110: (0, 0, 0)}), 'cross': dict(loc={0: (0, 0, 0), 28: (.03, 0, .05), 55: (0, 0, 0), 83: (-.03, 0, .05), 110: (0, 0, 0)}, rot={0: (0, 0, 0), 28: (3, 4, 4), 55: (0, 0, 0), 83: (3, -4, -4), 110: (0, 0, 0)})},
      aim={**wings({0: (0, 0), 28: (6, 3), 55: (-5, 0), 83: (6, 3), 110: (0, 0)}), 'n2': {0: (0, 0, 0), 28: (-4, 0, 5), 83: (-4, 0, -6), 110: (0, 0, 0)}, 'n4': {0: (0, 0, 0), 28: (4, 0, 9), 55: (0, 0, 0), 83: (4, 0, -10), 110: (0, 0, 0)}, 'jaw': {0: (16, 0, 0), 28: (4, 0, 0), 55: (16, 0, 0), 83: (6, 0, 0), 110: (16, 0, 0)},
           't2': {0: (0, 0, 0), 28: (0, 0, 7), 83: (0, 0, -7), 110: (0, 0, 0)}, 't4': {0: (0, 0, 0), 28: (0, 0, 10), 83: (0, 0, -10), 110: (0, 0, 0)}}, loop=True)
fe = lambda n, a: {n: dict(loc=a)}
m.act('attack', 76, move={'hips': dict(loc={0: (0, 0, 0), 13: (0, .30, .10), 17: (0, .28, .12), 26: (0, -1.25, .10), 32: (0, -1.35, .0), 40: (0, -1.25, .05), 54: (0, -.45, .12), 66: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (-20, 0, 0), 26: (14, 0, 0), 34: (8, 0, 0), 48: (-6, 0, 0), 62: (0, 0, 0)}),
      'cross': dict(loc={0: (0, 0, 0), 13: (0, .30, .40), 26: (0, -1.35, .10), 40: (0, -1.25, .10), 66: (0, 0, 0)}),
      'leg4.L': dict(loc={0: (0, 0, 0), 14: (0, 0, 0), 20: (0, -.6, .18), 27: (0, -1.15, 0), 44: (0, -1.15, 0), 51: (0, -.5, .12), 57: (0, 0, 0)}), 'leg4.R': dict(loc={0: (0, 0, 0), 16: (0, 0, 0), 22: (0, -.6, .16), 29: (0, -1.25, 0), 48: (0, -1.25, 0), 55: (0, -.5, .12), 62: (0, 0, 0)}),
      'arm4.L': dict(loc={0: (0, 0, 0), 6: (0, 0, 0), 13: (.05, .10, .55), 20: (0, -.8, .60), 27: (0, -1.45, .0), 42: (0, -1.45, 0), 50: (0, -.6, .22), 58: (0, 0, 0)})},
      aim={**wings({0: (0, 0), 13: (30, 18), 18: (32, 14), 26: (-38, -10), 34: (-20, 0), 46: (22, 6), 60: (0, 0)}), 'n1': {0: (0, 0, 0), 14: (-16, 0, 0), 26: (30, 0, 0), 34: (26, 0, 0), 54: (0, 0, 0)}, 'n2': {0: (0, 0, 0), 14: (-26, 0, 0), 26: (34, 0, 0), 34: (30, 0, 0), 54: (0, 0, 0)}, 'n3': {0: (0, 0, 0), 14: (10, 0, 0), 26: (26, 0, 0), 54: (0, 0, 0)}, 'n4': {0: (0, 0, 0), 14: (22, 0, 0), 26: (-24, 0, 0), 34: (-20, 0, 0), 54: (0, 0, 0)}, 'head': {0: (0, 0, 0), 14: (18, 0, 0), 26: (-46, 0, 0), 34: (-40, 0, 0), 54: (0, 0, 0)},
           'jaw': {0: (16, 0, 0), 13: (34, 0, 0), 23: (38, 0, 0), 27: (-16, 0, 0), 38: (-16, 0, 0), 48: (26, 0, 0), 62: (16, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 14: (-40, 0, 0), 26: (30, 0, 0), 48: (0, 0, 0)}},
      carry=('hips', {0: .75}), fx=[dict(bone='fx_bite', start=23, peak=27, hold=29, end=38), dict(bone='fx_ring', start=26, peak=34, hold=35, end=46)], hit=27)
fold_ = {}
for q, sg in (('.L', 1), ('.R', -1)):
    fold_['w1' + q] = {0: (0, 0, 0), 14: (0, sg * 26, -sg * 58), 46: (0, sg * 26, -sg * 58), 60: (0, 0, 0)}
    fold_['w2' + q] = {0: (0, 0, 0), 14: (0, sg * 10, -sg * 40), 46: (0, sg * 10, -sg * 40), 60: (0, 0, 0)}
m.act('defend', 68, move={'hips': dict(loc={0: (0, 0, 0), 14: (0, .10, -.14), 46: (0, .10, -.14), 60: (0, 0, 0)}), 'cross': dict(loc={0: (0, 0, 0), 14: (0, .1, -.08), 46: (0, .1, -.08), 60: (0, 0, 0)})}, aim={**fold_, 'n2': {0: (0, 0, 0), 14: (22, 0, 0), 46: (22, 0, 0), 60: (0, 0, 0)}, 'jaw': {0: (16, 0, 0), 12: (-16, 0, 0), 48: (-16, 0, 0), 60: (16, 0, 0)}},
      guard=(16, 46))
up = 2.4
m.act('summon', 76, move={'hips': dict(loc={0: (0, .3, up), 24: (0, 0, .10), 29: (0, 0, -.16), 40: (0, 0, -.08), 50: (0, 0, .05), 62: (0, 0, 0)}, rot={0: (12, 0, 24), 24: (0, 0, 0), 30: (6, 0, 0), 48: (-6, 0, 0), 62: (0, 0, 0)}), 'cross': dict(loc={0: (0, .3, up), 24: (0, 0, .05), 34: (0, 0, -.10), 50: (0, 0, .1), 62: (0, 0, 0)}),
      **{n: dict(loc={0: (0, .3, up + .15), 23: (0, 0, .10), 27: (0, 0, 0)}) for n in ('leg4.L', 'leg4.R', 'arm4.L')}}, aim={**wings({0: (-46, 24), 20: (-30, 10), 27: (26, 0), 34: (-24, 0), 48: (22, 4), 62: (0, 0)}), 'n2': {0: (40, 0, 0), 30: (34, 0, 0), 48: (-18, 0, 0), 62: (0, 0, 0)}, 'n4': {0: (20, 0, 0), 30: (20, 0, 0), 48: (-14, 0, 0), 62: (0, 0, 0)}, 'jaw': {0: (-16, 0, 0), 38: (-16, 0, 0), 47: (38, 0, 0), 58: (38, 0, 0), 68: (16, 0, 0)}},
      carry=('hips', {0: .9}), limp=20)
m.act('hit', 40, move={'hips': dict(loc={0: (0, 0, 0), 5: (0, .16, -.06), 28: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-7, 0, 4), 28: (0, 0, 0)})}, grip={'*': {0: 1, 2: .15, 11: .15, 22: 1}}, push={'head': {0: (0, 0, 0), 1: (30, 60, 0), 5: (0, 0, 0)}})
m.act('defeat', 92, move={'cross': dict(loc={0: (0, 0, 0), 12: (0, 0, .12), 30: (0, 0, .08)}), 'hips': dict(loc={0: (0, 0, 0), 14: (0, 0, .05)})}, cut={'neck': 6, 'wing.L': 9, 'wing.R': 13, 'back': 18}, free={'cross': 32, 'hips': 20, 'leg4.L': 22, 'leg4.R': 22, 'arm4.L': 22}, grip={'*': {0: 1, 8: .6, 22: .04, 40: 0}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.4, ao_tint=EBONY, card=dict(clip='idle', frame=40, yaw=36, pitch=-8, zoom=1.42, fov=38), soft=0)
