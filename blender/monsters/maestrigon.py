"""Maestrigon, the House without a Master - Puppet deck, the boss. A kneeling giant of black lacquer whose chest stands open: in it a whole theatre, curtain, stage light and three small dark figures on strings.
Its head is an empty oval that has cracked; one arm is pulled up too high, and from its long fingers lines of light run down into its own breast."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from marionette import *

m = Puppet('maestrigon', 'Maestrigon, House without a Master', deck='Puppet', attribute='DARK', type='Machine', level=8, atk=3000, defense=2500, range='ranged', accent='#c86aff',
           lore='It kneels so that the audience can see. Every night the curtain in its chest goes up, three figures dance, and nobody has ever found out who pulls the strings of the one that pulls theirs.')
LO, HI = 0., 3.2
WAI = V3(0, .24, 1.34)
Rb = turn3(-9, 0, 8)
at = lambda x, y, z: WAI + Rb @ V3(x, y, z)
NECK = at(.0, -.10, 1.16)
HO = NECK + V3(.25, -.17, .33)
Rn = frame3((.26, -.96, .02), (.74, .16, .64))             # the head has fallen over to one side
SH = {'.L': at(.76, .02, .94), '.R': at(-.76, .02, 1.00)}
EL = {'.L': SH['.L'] + V3(.50, .20, -.62), '.R': SH['.R'] + V3(-.66, .16, .36)}
WR = {'.L': EL['.L'] + V3(.06, -.92, .10), '.R': EL['.R'] + V3(.12, -.52, .72)}
HD = {'.L': (.02, -.94, -.22), '.R': (.18, -.62, -.72)}
UPV = {'.L': (.05, -.2, 1), '.R': (-.25, -.72, .60)}
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('legs', (0, .2, .1), (0, .2, .4), 'root')
m.bone('mark', (1.3, -1.7, .02), (1.3, -1.7, .3), 'root')
m.bone('body', WAI, WAI + V3(0, 0, .5), 'root')
m.bone('head', NECK, HO, 'body')
for q in ('.L', '.R'):
    m.bone('arm1' + q, SH[q], EL[q], 'body')
    m.bone('arm2' + q, EL[q], WR[q], 'arm1' + q)
    m.bone('hand' + q, WR[q], WR[q] + unit(HD[q]) * .25, 'arm2' + q)

# ---- the body: a cabinet in the shape of a breast, open in front
C0 = .58                                                  # height of the middle of the stage
ARCH = [(-.50, .12), (.50, .12), (.50, .70), (.41, .88), (.22, .985), (0, 1.02), (-.22, .985), (-.41, .88), (-.50, .70)]
SIL = [(-.25, -.10), (.25, -.10), (.44, .10), (.64, .52), (.76, .90), (.58, 1.10), (.20, 1.17), (-.20, 1.17), (-.58, 1.10), (-.76, .90), (-.64, .52), (-.44, .10)]
def ray(poly, a):
    d = np.array([math.cos(a), math.sin(a)])
    best = 0
    for p, q in zip(poly, poly[1:] + poly[:1]):
        p, e = np.array(p) - (0, C0), np.array(q, float) - np.array(p)
        det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) > 1e-9:
            t_ = (p[0] * -e[1] + p[1] * e[0]) / det
            u_ = (d[0] * p[1] - d[1] * p[0]) / det
            if t_ > 0 and -1e-6 <= u_ <= 1 + 1e-6:
                best = max(best, t_)
    return best
an = np.sort(np.concatenate([np.linspace(0, 2 * np.pi, 72, endpoint=False)] + [[math.atan2(z - C0, x) % (2 * np.pi)] for x, z in ARCH[:4] + ARCH[-2:]]))
an = an[np.r_[True, np.diff(an) > .02]]
rA = np.array([ray(ARCH, a) for a in an])
rS = np.array([ray(SIL, a) for a in an])
for _ in range(2):
    rS = (np.roll(rS, 1) + 2 * rS + np.roll(rS, -1)) / 4
rows = [(rA * .86, .24), (rA * .99, -.26), (rA * 1.02, -.345), (rA * 1.10, -.375), (rA * 1.16, -.36), (rA * 1.17, -.325), (np.maximum(rA * 1.19, rS * .80), -.30), (np.maximum(rA * 1.20, rS * .95), -.20), (rS, -.02), (rS * .96, .16), (rS * .76, .32), (rS * .40, .40), (rS * .04, .41)]
v, p0 = [], []
for i, (r, y) in enumerate(rows):
    for a, q in zip(an, r):
        v.append((math.cos(a) * q, y - (.10 * S(math.sin(a) * q, .1, .5) if i in (6, 7) else 0) * 0, C0 + math.sin(a) * q))
        p0.append((a, i, q))
n = len(an)
tk = Geo(np.array(v), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)], sharp=50)
tk.p0 = np.array(p0, float)
P_ = tk.p0.copy()
def torso(t):
    row = t.y
    x, y, z = (Rb.T @ (t.w - WAI).T)
    fn = (Rb.T @ t.n.T)
    a = np.arctan2(x, -y)
    t.paint(LACQ)
    t.paint(SHEEN, S(np.cos(a - .85), .86, 1) * .55).paint('#8a90a8', S(np.cos(a - .85), .975, 1) * .4).paint('#5a2a7a', S(np.cos(a + 2.0), .84, 1) * .45)
    t.light(.22, S(fn[2], .3, .9), STEEL)
    for zz in (.02, -.03):                                  # iron waist
        g = t.soft(.018 - np.abs(z - zz)) * (row > 5.4)
        t.paint(GUN, g).raise_(.008, g)
    s_ = t.soft(.0045 - np.abs(np.abs(x) - (.40 + .22 * S(z, .3, 1)))) * (row > 8.2)
    t.paint(VOID, s_).raise_(-.006, s_)
    s2 = t.soft(.005 - np.abs(y - .06 - .05 * np.cos(z * 5))) * (row > 6.5)
    t.paint(VOID, s2).raise_(-.008, s2)
    fr = S(row, 1.6, 1.8) * (1 - S(row, 5.0, 5.2))           # the frame of the stage: iron, two lines of brass
    t.paint(GUN, fr).light(.35, fr * S(fn[2], .1, .9), STEEL)
    t.paint(BRASS, fr * S(1 - np.abs(row - 3.0) / .32, 0, .4)).paint(BRASS, fr * S(1 - np.abs(row - 4.55) / .25, 0, .4))
    ins = 1 - S(row, 1.3, 1.6)
    t.paint('#1c0820', ins).paint(VIOLET, ins * (1 - S(row, 0, 1.1)) * .55)
    fl = ins * S(fn[2], .5, .8)
    t.paint('#2a1420', fl).shade(.7, fl * t.soft(.004 - np.abs((x % .09) - .045)), VOID).paint(VIOLET, fl * (1 - S(row, 0, 1.2)) * .5)
    dusk(t, .6, 2.6, .85, .2)
    w0 = t.w
    t.w = np.stack([x, y, z], 1).astype(np.float32)
    crack(t, [(-.66, .93), (-.555, .86), (-.575, .74), (-.50, .64), (-.505, .52), (-.44, .44)], .0075)
    crack(t, [(-.575, .74), (-.63, .68)], .005)
    crack(t, [(.40, .02), (.46, .13), (.43, .22), (.50, .33)], .006)
    t.w = w0
tk.v = tk.v @ Rb.T + WAI
m.add(tk.use('bone').brush(torso), 'body')
# the light at the back of the stage
bk = loft([[at(math.cos(a) * r * f, .225, C0 + math.sin(a) * r * f) for f in (.0, .3, .6, .9)] for a, r in zip(np.r_[an, an[0]], np.r_[rA, rA[0]])], res=1, cross=1, sharp=180)
lc = (Rb.T @ (bk.v - WAI).T).T
d_ = np.hypot(lc[:, 0] / .48, (lc[:, 2] - .42) / .56)
bk.paint('#25063a').tint('#8a22d0', 1 - S(d_, .35, 1.0)).tint('#e2a0ff', 1 - S(d_, .0, .55))
m.add(bk.use(VIO), 'body')

# the curtain: drawn aside, with a valance; heavy pleats
def curt(t):
    fd = .5 + .5 * np.cos(t.x * 21)
    t.paint(BLOOD).paint('#8a2040', S(fd, .6, 1) * .7).shade(.75, (1 - fd) ** 1.4, '#14030c')
    t.paint(BRASS, S(t.y, .93, .95)).shade(.5, S(t.y, .93, .95) * (1 - fd), VOID)
    t.shade(.45, S(t.y, .3, 1) * .6, '#14030c')
for sg in (1, -1):
    cs = []
    for u in np.linspace(-1, 1, 37):
        c = []
        for w in np.linspace(0, 1, 8):
            xo = np.interp(w, [0, .45, .62, 1], [.12, .32, .38, .30])      # inner edge, gathered at the tie
            xx = np.interp(u, [-1, 1], [xo, .505])
            c.append(at(sg * xx, -.215 + .024 * math.cos(u * 21), .995 - .865 * w - (.12 * S(xx, .24, .50) * (1 - w))))
        cs.append(c)
    g = loft(cs, res=2, cross=1, sharp=180)
    n_ = len(g.v) // 37
    g.p0 = np.stack([np.repeat(np.linspace(-1, 1, 37), n_), np.tile(np.linspace(0, 1, n_), 37), np.zeros(len(g.v))], 1)
    m.add(velvet(g.solidify(.012)).brush(curt), 'body')
cs = [[at(u * .52, -.262 + .020 * math.cos(u * 21), 1.035 - .16 * abs(u) ** 3 - w * (.085 + .06 * math.cos(u * math.pi * 3) + .08 * abs(u))) for w in (0, .5, 1)] for u in np.linspace(-1, 1, 49)]
g = loft(cs, res=2, cross=1, sharp=180)
n_ = len(g.v) // 49
g.p0 = np.stack([np.repeat(np.linspace(-1, 1, 49), n_), np.tile(np.linspace(0, 1, n_), 49), np.zeros(len(g.v))], 1)
m.add(velvet(g.solidify(.012)).brush(curt), 'body')

# three small dark figures on strings of light
def dancer(x, y, z, k, pose, turn):
    """A small mannequin seen against the light; adult measure: eight heads high."""
    J = dict(h=(0, .46), n=(0, .40), sl=(.055, .385), sr=(-.055, .385), w=(0, .25), hl=(.028, .225), hr=(-.028, .225))
    J.update(pose)
    P = {n_: np.array([p[0], 0, p[1]]) for n_, p in J.items()}
    ps = [ball((.024, .022, .033), 10, 8).move(*P['h']), tube([P['n'], P['h']], .010, 7, 1), tube([P['n'], (P['n'] + P['w']) / 2 + V3(0, 0, .03), P['w'], (P['hl'] + P['hr']) / 2], [.030, .046, .022, .036], 10, 3)]
    for a, b, c in (('sl', 'el', 'al'), ('sr', 'er', 'ar'), ('hl', 'kl', 'fl'), ('hr', 'kr', 'fr')):
        r = .013 if a[0] == 's' else .018
        ps += [tube([P[a], (P[a] + P[b]) / 2, P[b]], [r, r * .95, r * .6], 7, 2), tube([P[b], P[b] * .6 + P[c] * .4, P[c]], [r * .7, r * .85, r * .4], 7, 2), ball(r * .95, 7, 5).move(*P[b])]
    g = ps[0]
    for q in ps[1:]:
        g = g + q
    g.v *= k
    g.v = g.v @ turn3(0, 0, turn).T
    return g, V3(x, y, z), {n_: turn3(0, 0, turn) @ (p * k) + V3(x, y, z) for n_, p in P.items()}
POSE = [dict(el=(.13, .43), al=(.12, .53), er=(-.13, .33), ar=(-.19, .40), kl=(.09, .13), fl=(.045, .02), kr=(-.035, .11), fr=(-.04, -.02), h=(.022, .455)),
        dict(el=(.12, .47), al=(.17, .56), er=(-.12, .47), ar=(-.17, .56), kl=(.035, .11), fl=(.03, -.02), kr=(-.035, .11), fr=(-.03, -.02), h=(-.030, .445)),
        dict(el=(.13, .36), al=(.18, .44), er=(-.12, .40), ar=(-.10, .51), kl=(.04, .11), fl=(.05, -.02), kr=(-.10, .15), fr=(-.07, .03), h=(-.022, .455))]
for i, (x, y, z, k, tn) in enumerate(((-.23, .02, .20, 1.0, 24), (.01, .10, .30, 1.08, 0), (.25, .0, .20, 1.0, -20))):
    g, o, J = dancer(x, y, z, k, POSE[i], tn)
    top = V3(x, y, .95)
    m.bone(f'fig{i}', at(*top), at(*(o + (0, 0, .1))), 'body')
    m.add(place(g.use('metal'), Rb, at(*o), lambda t: t.paint('#07050c').light(.5, S(-t.n[:, 1], .2, .9) * S(t.n[:, 2], .1, .8), '#4a4058')), f'fig{i}')
    st = None
    for j in ('al', 'ar'):
        q = tube([at(*J[j]), at(J[j][0], J[j][1], .98)], .0040, 5, 1, sharp=180)
        st = q if st is None else st + q
    m.add(st.paint('#f0b4ff').use(VIO), f'fig{i}')

# ---- neck, head
nk = tube([at(0, 0, 1.10), NECK + V3(0, 0, .04), HO + Rn @ V3(0, .06, -.30)], [.105, .085, .075], 18, 5)
def neck(t):
    iron(t, 1.6, 3)
    s_ = t.soft(.007 - np.abs((t.z % .048) - .024))
    t.paint(VOID, s_).raise_(-.012, s_)
m.add(nk.use('metal').brush(neck), 'head')
ball_joint(m, 'head', HO + Rn @ V3(0, .05, -.33), .118, (1, 0, 0), 1.6, 3.2)
blank_head(m, 'head', Rn, HO, 1.92, [[(.045, .20), (.030, .135), (.052, .085), (.020, .025), (.040, -.030), (.012, -.090)], [(.052, .085), (.085, .060)], [(.020, .025), (-.022, .005), (-.034, -.03)]], 1.4, 3.3)
# a collar like the wings of a stage
cl = shell([[at(k * .23, -.10 + .30 * (1 - abs(k)) , 1.08), at(k * .37, .02 + .30 * (1 - abs(k)), 1.24), at(k * .50, .02 + .36 * (1 - abs(k)), 1.42 + .14 * abs(k))] for k in (-1, -.75, -.4, 0, .4, .75, 1)], .026, 4, 4)
def collar(t):
    black(t, None, .7, 1.4, 3.)
    v_ = t.y / max(t.y.max(), 1e-6)
    t.paint(GUN, S(v_, .86, .90)).light(.4, S(v_, .93, .97), STEEL)
    dusk(t, 1.2, 3., .8)
m.add(cl.use('bone').brush(collar), 'body')

# ---- arms: too long, with great balls
TIP = {}
for q, sg in (('.L', 1), ('.R', -1)):
    ball_joint(m, 'arm1' + q, SH[q], .205, (0, 1, 0), .4, 3)
    bone_(m, 'arm1' + q, SH[q], EL[q], .140, .098, 1.16, .4, 3.2, (.18, .13))
    ball_joint(m, 'arm1' + q, EL[q], .148, (sg, .2, 0), .4, 3)
    R = bone_(m, 'arm2' + q, EL[q], WR[q], .120, .078, 1.30, .4, 3.4, (.12, .09))
    ball_joint(m, 'hand' + q, WR[q], .098, (1, 0, 0), .4, 3.4)
    cr = ([(22, 26, 24), (14, 22, 20), (10, 16, 18), (4, 10, 14), (20, 20, 10)] if q == '.L' else [(8, 12, 16), (16, 22, 24), (6, 10, 14), (22, 28, 26), (16, 16, 10)])
    for i, p in enumerate(long_hand(m, 'hand' + q, WR[q] + unit(HD[q]) * .07, HD[q], UPV[q], 2.35, 15, side=sg, lo=.4, hi=3.4, curls=cr)):
        TIP[(i, q)] = p
    # shoulder: one lacquer shell, pulled up like the shoulder of a coat on a nail
    c = [[SH[q] + Rb @ V3(sg * (x0 + .02), k * w, z) for x0, w, z in ((-.24, .17, .22), (-.02, .27, .30), (.20, .27, .17), (.29, .19, -.06))] for k in (-1, -.55, 0, .55, 1)]
    sh = shell(c if sg > 0 else c[::-1], .034, 5, 4)
    def cap(t):
        black(t, None, .7 * sg, 1., 3.)
        t.paint(SHEEN, S(t.n[:, 2], .55, .95) * .5)
        W_, H_ = t.x.max(), t.y.max()
        ed = np.minimum(np.minimum(t.x - t.x.min(), W_ - t.x), np.minimum(t.y - t.y.min(), H_ - t.y))
        g = t.soft(.026 - ed)
        t.paint(GUN, g).light(.5, g * S(t.n[:, 2], 0, .8), STEEL).raise_(.008, g).shade(.9, t.soft(.005 - np.abs(ed - .029)), VOID)
        dusk(t, 1., 3., .8)
    m.add(sh.use('bone').brush(cap), 'body')

# ---- the lines of light: the right hand into the theatre, the left hand down to the floor
RAY = {}
def beam(name, A, E, ha, he, r=.0125):
    A, E = np.asarray(A, float), np.asarray(E, float)
    m.bone(name, A, E, 'root')
    m.add(tube([A - unit(E - A) * r * 2, A, A + unit(E - A) * r * 3, A * .5 + E * .5, E], [0, r * 2.4, r, r * .85, r * .7], 7, 2, cap='flat', sharp=180).paint('#d27cff').use(VIO), name)
    RAY[name] = (A, E, ha, he)
for i, x in enumerate((-.24, -.10, .06, .20)):
    beam(f'ray{i}.R', TIP[(i, '.R')], at(x, -.30, .90), 'hand.R', 'body')
for i in range(4):
    p = TIP[(i, '.L')]
    beam(f'ray{i}.L', p, V3(1.3 + (i - 1.5) * -.30 * -1, -1.7 - .22 * (i % 2), .03), 'hand.L', 'mark')
PULL = dict(f=None)                                         # the frame of the attack; see cast() below
def rays(W):
    out = {}
    for n_, (A, E, ha, he) in RAY.items():
        a, e = np.array(spot(W, ha, A)), np.array(spot(W, he, E))
        if PULL['f'] is not None and ha == 'hand.L':         # while it casts its strings at the enemy, those of the left hand are wound up
            e = a + (e - a) * max(.03, 1 - float(S(PULL['f'], 4, 13) * (1 - S(PULL['f'], 56, 68))))
        d0, d = Vector(E - A), Vector(e - a)
        out[n_] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(a - A), scale=(1, max(d.length / d0.length, .02), 1))
    return out
m.hooks.append(rays)

# ---- the legs: one knee down, one up; the thighs reach up under the plates of the hip
HIP = {'.L': at(.32, .0, -.10), '.R': at(-.32, .02, -.10)}
KN = {'.L': V3(.84, -.84, 1.20), '.R': V3(-.92, -.46, .17)}
AN = {'.L': V3(.90, -.82, .13), '.R': V3(-1.10, .74, .15)}
for q, sg in (('.L', 1), ('.R', -1)):
    m.bone('thigh' + q, KN[q], HIP[q], 'root')
    ball_joint(m, 'legs', KN[q], .165, (1, 0, 0), 0, 2)
    bone_(m, 'thigh' + q, HIP[q], KN[q], .155, .115, 1.14, 0, 2, (-.02, .15), front=(0, -.4, 1))
    bone_(m, 'legs', KN[q], AN[q], .130, .082, 1.28, 0, 2, (.14, .08), front=(0, -1, 0) if sg > 0 else (0, 0, -1))
    ball_joint(m, 'legs', AN[q], .095, (1, 0, 0), 0, 2)
    f = V3(0, -1, 0) if sg > 0 else unit((-.12, .9, -.10))
    up_ = V3(0, 0, 1) if sg > 0 else V3(0, .10, 1)
    ft = hull([(-.10, .075, .07, .06, 0), (.02, .095, .085, .035, .01), (.20, .100, .075, .035, .02), (.34, .070, .045, .030, .012), (.42, .02, .015, .015, 0)], 20, .8, 3)
    R = np.stack([np.cross(-up_, f) * -1, -up_ * -1, f], 1)
    R[:, 0] = np.cross(R[:, 1], R[:, 2])
    m.add(place(ft.use('bone'), R, AN[q] + (V3(0, -.02, -.085) if sg > 0 else V3(0, .02, -.03)), lambda t: dusk(t.paint(LACQ).light(.4, S(t.n[:, 2], .3, .95), STEEL), 0, 2)), 'legs')
def thighs(W):
    out = {}
    for q in ('.L', '.R'):
        k, h = np.array(spot(W, 'legs', KN[q])), np.array(spot(W, 'body', HIP[q]))
        d0, d = Vector(HIP[q] - KN[q]), Vector(h - k)
        out['thigh' + q] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(k - KN[q]), scale=(1, d.length / d0.length, 1))
    return out
m.hooks.append(thighs)
# hip: a drum of iron and four long lacquer plates
hp = hull([(-.24, .17, .17, .17, 0), (-.14, .30, .24, .24, 0), (-.02, .29, .24, .25, 0), (.06, .24, .20, .24, 0)], 32, .85, 3)
m.add(place(hp.use('metal'), Rb, WAI, lambda t: iron(t, -1, .6)), 'body')
for a_, w, L in ((0, .24, .52), (180, .34, .60), (90, .22, .34), (-90, .22, .34)):
    r = math.radians(a_)
    n1, s1 = V3(math.sin(r), -math.cos(r), 0), V3(math.cos(r), math.sin(r), 0)
    c = [[at(*(n1 * b + s1 * k * w * f + V3(0, 0, z * (1 - .16 * abs(k) * (z < -.3))))) for b, f, z in ((.24, .45, .03), (.36, .55, -.10), (.42, .55, -.10 - L * .5), (.40, .22, -.10 - L))] for k in (-1, -.5, 0, .5, 1)]
    def plate_(t):
        black(t, None, .6, .2, 1.4)
        W_, H_ = t.x.max(), t.y.max()
        ed = np.minimum(np.minimum(t.x - t.x.min(), W_ - t.x), np.minimum(t.y - t.y.min(), H_ - t.y))
        g = t.soft(.018 - ed)
        t.paint(BRASS, g).raise_(.006, g)
        dusk(t, .2, 1.4, .8)
    m.add(shell(c, .028, 4, 3).use('bone').brush(plate_), 'body')

# ---- the mantle: the great curtain of the house, torn from its rail, hangs from the shoulders and lies on the floor behind
rs = np.random.RandomState(11)
N = 61
U = np.linspace(-1, 1, N)
tr = np.interp(U, np.linspace(-1, 1, 21), np.where(np.arange(21) % 2, .82 + .08 * rs.rand(21), .96 + .04 * rs.rand(21)))
way = spline([at(0, .30, 1.10), at(0, .54, .94), V3(0, .92, 1.58), V3(0, 1.18, .75), V3(0, 1.42, .16), V3(0, 1.85, .05), V3(0, 2.25, .045)], 6)
pt = lambda q: np.array([np.interp(q * (len(way) - 1), range(len(way)), way[:, j]) for j in range(3)])
cols = []
for i, u in enumerate(U):
    c = []
    for v_ in np.linspace(0, 1, 13):
        q = v_ * tr[i]
        p = pt(q)
        wd = np.interp(q, [0, .15, .5, .75, 1], [.60, .80, .86, 1.05, 1.18])
        fold = math.cos(u * 25) * np.interp(q, [0, .2, .7, 1], [.02, .055, .075, .03])
        c.append(V3(p[0] + u * wd, p[1] - .46 * abs(u) ** 2.4 * np.interp(q, [0, .3, 1], [.4, 1, .8]) + fold * (p[2] > .12), max(p[2] + (fold * .5 + .035 if p[2] < .2 else 0), .02)))
    cols.append(c)
def mantle(t):
    fd = .5 + .5 * np.cos(t.x * 25)
    ins = S(-t.n[:, 1], .05, .4) * S(t.wz, .3, .6)
    t.paint('#4a0d22').paint('#741834', S(fd, .6, 1) * .6).shade(.7, (1 - fd) ** 1.4 * S(t.y, 0, .15), '#14030c')
    b_ = S(t.y, .885, .895) * (1 - S(t.y, .945, .955))
    t.paint(BRASS, b_).shade(.5, b_ * (1 - fd), VOID)
    t.shade(.6, S(t.y, .955, 1), VOID)
    t.paint('#1a0612', ins * .8)
    dusk(t, 0, 2.4, .75, .3)
m.bone('man1', at(0, .40, 1.0), pt(.45), 'body')
m.bone('man2', pt(.45), pt(.72), 'man1')
torn(m, cols, ['body', 'man1', 'man2', 'legs'], lambda u, v, p: np.stack([1 - S(v, .05, .22), S(v, .05, .22) - S(v, .35, .55), S(v, .35, .55) - S(v, .62, .80), S(v, .62, .80)]), mantle, .018)

# ---- the stage
sky(m, (0, 0, 5.4))
m.solid('legs', 9, (1, 1, .5), (0, .2, .4), [], 0, fixed=True)
m.solid('mark', 1, (.5, .5, .1), (1.3, -1.7, .05), [], 0, fixed=True)
m.solid('body', 9, (1.2, .7, 1.2), at(0, 0, .5), [], 0, fixed=True)
m.solid('head', 1.6, (.5, .5, .8), HO, [HO + Rn @ V3(*p) for p in ((0, 0, .38), (0, -.2, 0), (.2, 0, 0), (-.2, 0, 0))], 0)
m.link('head', 'body', NECK, None, 85, 26)
for q in ('.L', '.R'):
    m.solid('arm1' + q, 1.2, (.3, .3, .8), None, [EL[q]], 0)
    m.solid('arm2' + q, 1.0, (.3, .3, .8), None, [WR[q]], 0)
    m.solid('hand' + q, .7, (.4, .5, .3), WR[q] + unit(HD[q]) * .25, [TIP[(j, q)] for j in range(5)], 0)
    m.link('arm1' + q, 'body', SH[q], None, 140, 40)
    m.link('arm2' + q, 'arm1' + q, EL[q], None, 135, 40)
    m.link('hand' + q, 'arm2' + q, WR[q], None, 90, 36)
for i in range(3):
    a = m.bones[f'fig{i}'][0]
    m.solid(f'fig{i}', .12, (.2, .1, .4), None, [], 0)
    m.link(f'fig{i}', 'body', a, None, 40, 2.2)
for n_, p, b_ in (('man1', 'body', 1.), ('man2', 'man1', .8)):
    a, b = (np.array(x) for x in m.bones[n_][:2])
    m.solid(n_, .5, (1.6, .2, 1.), None, [b], 0)
    m.link(n_, p, a, None, 16, 9)
strand(m, 'head', 'head', HO + Rn @ V3(0, .06, .39), 1.25, (-.1, .2), .012)
strand(m, 'wrist', 'hand.R', WR['.R'] + V3(0, 0, .09), 1.15, (-.05, .12), .012)
strand(m, 'elbow', 'arm1.R', EL['.R'] + V3(0, 0, .14), 1.65, (-.1, .1), .012)
strand(m, 'elbowL', 'arm1.L', EL['.L'] + V3(0, .0, .14), 2.1, (.12, .15), .012)
strand(m, 'backL', 'body', SH['.L'] + Rb @ V3(0, .05, .30), 1.7, (.05, .15), .012)
strand(m, 'backR', 'body', SH['.R'] + Rb @ V3(0, .05, .30), 1.65, (-.05, .15), .012)
for v_ in m.threads.values():
    v_['L'] += .7
m.drag, m.air = 4.5, 1.6

# ---- effects
CATCH = [(-.62, .55), (-.20, 1.95), (.24, 1.15), (.62, 1.55), (-.45, 1.30), (.45, .70)]      # where on the enemy each of the six strings takes hold: aside, high
FARY = -6.15
for i, (x, z) in enumerate(CATCH):
    A = np.array(TIP[(i % 4, '.L')] if i < 4 else TIP[(1 + (i - 4), '.R')], float)
    E = V3(x, FARY, z); d_ = unit(E - A)
    m.bone(f'fx_line{i}', A, E, 'root')
    m.add(tube([A, A + d_ * .10, A * .5 + E * .5, E], [.010, .030, .026, .030], 4, 1, cap='flat', sharp=180).paint('#d48cff').use('fx'), f'fx_line{i}')
for i, (z, r, tl) in enumerate(((.62, .80, 8), (1.15, .74, -10), (1.70, .62, 7))):            # and the loops they lay round him
    m.bone(f'fx_loop{i}', (0, FARY, z), (0, FARY, z + .3), 'root')
    m.add(ring(r, .036, 18, 3, sharp=180).rot(tl, tl * .6, 0).move(0, FARY, z).paint('#c868ff').use('fx'), f'fx_loop{i}')
dark_drapes(m, 3.9, 3.3, -2.35, .08, n=6)

m.stance({})
m.hang(120)
L = 128
m.act('idle', L, move={'body': dict(loc=jerks({0: (0, 0, 0), 44: (0, -.02, .03), 96: (0, 0, 0), L: (0, 0, 0)}, 5), rot=jerks({0: (0, 0, 0), 44: (0, 0, 2.5), 96: (0, 0, 0), L: (0, 0, 0)}, 5))},
      aim={'head': jerks({0: (0, 0, 0), 24: (0, -26, 0), 30: (0, -22, -6), 70: (6, 10, 16), 108: (0, 0, 0), L: (0, 0, 0)}, 4), 'hand.R': jerks({0: (0, 0, 0), 36: (-16, 0, 0), 58: (10, 0, 6), 86: (0, 0, 0), L: (0, 0, 0)}, 4), 'arm2.R': jerks({0: (0, 0, 0), 36: (-9, 0, 0), 58: (6, 0, 0), 86: (0, 0, 0), L: (0, 0, 0)}, 4), 'hand.L': jerks({0: (0, 0, 0), 50: (-12, 0, 8), 100: (0, 0, 0), L: (0, 0, 0)}, 4)},
      push={f'fig{i}': {a: (0, 0, 0), a + 1: (d, 0, .4), a + 4: (0, 0, 0)} for i, (a, d) in enumerate(((33, 1.0), (55, -1.1), (84, .9)))}, loop=True)
# The master of the strings: it winds the strings of its left hand up, throws them over the enemy with both hands, they lie round him in three loops, and it tears both hands back.
HIT = 40
def cast(W):
    """The strings on their way: from the finger tips, wherever the hands are, out to the enemy, taut at the jerk, and home again."""
    f = PULL['f']
    if f is None:
        return {}
    out = {}
    for i, (x, z) in enumerate(CATCH):
        hand = 'hand.L' if i < 4 else 'hand.R'
        A = np.array(TIP[(i % 4, '.L')] if i < 4 else TIP[(1 + (i - 4), '.R')], float); E = V3(x, FARY, z)
        a = np.array(spot(W, hand, A)); t = i * .5
        go = float(S(f, 19 + t, 29 + t)) * (1 - float(S(f, HIT + 9 + t, HIT + 16 + t)))
        if go < .02:
            continue
        jerk = float(S(f, HIT - 2, HIT + 3) * (1 - S(f, HIT + 8, HIT + 14)))
        sq = 1 - .45 * float(S(f, 32, HIT)) * (go > .5)                      # they close
        e = V3(x * sq, FARY + .55 * jerk, z + .10 * jerk)
        sag = math.sin(math.pi * min(1, go)) * .9 * (go < 1) * (f < HIT)        # thrown in a bow, not pushed
        p_ = a + (e - a) * go + V3(0, 0, sag)
        d0, d = Vector(E - A), Vector(p_ - a)
        w_ = 1.0 + .35 * jerk
        out[f'fx_line{i}'] = dict(rot=deg(d0.rotation_difference(d)), loc=tuple(a - A), scale=(w_, max(d.length / d0.length, .02), w_))
    for i in range(3):
        g = float(S(f, 27 + i, 31 + i)) * (1 - float(S(f, HIT + 9, HIT + 14)))
        if g < .02:
            continue
        jerk = float(S(f, HIT - 2, HIT + 3) * (1 - S(f, HIT + 8, HIT + 14)))
        r_ = (1.55 - .95 * float(S(f, 31 + i, HIT + 1))) * (.3 + .7 * g)
        out[f'fx_loop{i}'] = dict(rot=(0, 0, 14 * (f - 27)), loc=(0, .55 * jerk, .10 * jerk + .5 * (1 - g)), scale=(r_, 1.0 + .5 * jerk, r_))
    return out
m.hooks.append(cast)
def clock(f):
    PULL['f'] = f
    return {}
m.act('attack', 80, move={'body': dict(loc={0: (0, 0, 0), 12: (0, .28, .08), 17: (0, .30, .08), 24: (0, -.34, -.02), 31: (0, -.36, .02), 36: (0, -.30, .06), HIT: (0, .10, -.04), HIT + 4: (0, .34, -.12), HIT + 9: (0, .24, -.06), 62: (0, .05, 0), 72: (0, 0, 0)},
                                       rot={0: (0, 0, 0), 12: (-11, 0, 10), 17: (-12, 0, 11), 24: (13, 0, -12), 31: (12, 0, -10), 36: (9, 0, -8), HIT: (-7, 0, 5), HIT + 4: (-15, 0, 10), HIT + 9: (-9, 0, 5), 62: (-2, 0, 0), 72: (0, 0, 0)}),
                          'mark': dict(loc={0: (0, 0, 0), 10: (-.3, .4, .5), 60: (-.2, .2, .4), 72: (0, 0, 0)})},
      aim={'arm1.L': {0: (0, 0, 0), 12: (-26, 0, 34), 17: (-28, 0, 36), 24: (-42, 0, -46), 31: (-38, 0, -46), 36: (-40, 0, -42), HIT: (-8, 0, 18), HIT + 4: (22, 0, 36), HIT + 9: (14, 0, 28), 68: (0, 0, 0)},
           'arm2.L': {0: (0, 0, 0), 12: (-58, 0, 0), 17: (-62, 0, 0), 24: (10, 0, 0), 31: (12, 0, 0), 36: (4, 0, 0), HIT: (-52, 0, 0), HIT + 4: (-72, 0, 0), HIT + 9: (-58, 0, 0), 68: (0, 0, 0)},
           'hand.L': {0: (0, 0, 0), 12: (-34, 0, 0), 17: (-36, 0, 0), 24: (20, 0, 0), 31: (6, 0, 0), 36: (0, 0, 0), HIT: (-26, 0, 0), HIT + 4: (-34, 0, 0), 68: (0, 0, 0)},
           'arm1.R': {0: (0, 0, 0), 12: (16, 0, -28), 17: (18, 0, -30), 24: (-38, 0, 34), 31: (-36, 0, 34), 36: (-36, 0, 30), HIT: (-6, 0, -16), HIT + 4: (20, 0, -34), HIT + 9: (12, 0, -26), 68: (0, 0, 0)},
           'arm2.R': {0: (0, 0, 0), 12: (-34, 0, 0), 24: (14, 0, 0), 36: (8, 0, 0), HIT: (-40, 0, 0), HIT + 4: (-56, 0, 0), HIT + 9: (-46, 0, 0), 68: (0, 0, 0)}, 'hand.R': {0: (0, 0, 0), 14: (-24, 0, 0), 24: (22, 0, 0), 36: (6, 0, 0), HIT + 3: (-30, 0, 0), 68: (0, 0, 0)},
           'head': {0: (0, 0, 0), 12: (-8, 14, 0), 24: (12, -10, 0), 36: (10, -10, 0), HIT + 4: (-14, 8, 0), 66: (0, 0, 0)}},
      grip={n_: {0: 1, 8: 3, HIT + 14: 3, 66: 1} for n_ in ('arm1.L', 'arm2.L', 'hand.L', 'arm1.R', 'arm2.R', 'hand.R')},
      push={f'fig{i}': {HIT - 1: (0, 0, 0), HIT + 1: (1.5 * (i - 1) + .4, -.5, 2.), HIT + 6: (0, 0, 0)} for i in range(3)}, carry=('body', {0: .5}), bones=clock, step=dense(18, 54, 80), hit=HIT)
PULL['f'] = None
m.act('defend', 70, move={'body': dict(loc={0: (0, 0, 0), 14: (0, .10, -.10), 46: (0, .10, -.10), 62: (0, 0, 0)}, rot={0: (0, 0, 0), 14: (10, 0, -6), 46: (10, 0, -6), 62: (0, 0, 0)})},
      aim={'arm1.L': {0: (0, 0, 0), 14: (-16, 0, -44), 46: (-16, 0, -44), 61: (0, 0, 0)}, 'arm1.R': {0: (0, 0, 0), 14: (30, 0, 40), 46: (30, 0, 40), 61: (0, 0, 0)}, 'head': {0: (0, 0, 0), 14: (16, 0, 0), 46: (16, 0, 0), 61: (0, 0, 0)}}, carry=('body', {0: .5}), bones=lambda f: draw_drapes(f, (7, 17), (46, 58)), guard=(16, 46))
# summon: only his threads stand in the card at first; a hand comes up along them, then he hauls himself out, hand over hand, in three long pulls, sits down on his knee and lifts his head
HAUL = {0: (0, 0, -4.75), 7: (0, 0, -3.55), 13: (0, 0, -3.45), 20: (0, 0, -2.10), 25: (0, 0, -2.22), 33: (0, 0, -.85), 38: (0, 0, -.96), 46: (0, 0, .26), 50: (0, 0, .20), 55: (0, 0, -.08), 61: (0, 0, 0)}
RUP, RDN, LUP, LDN = (0, 46, 0), (18, 4, 0), (-70, 0, 0), (-6, 0, 0)
m.act('summon', 72, move={'legs': dict(loc={**{f: (x, y, z - .1) for f, (x, y, z) in HAUL.items() if f < 46}, 47: (0, 0, .16), 53: (0, 0, 0)}, rot={0: (0, 0, 0), 26: (0, 0, 8), 38: (0, 0, -8), 50: (0, 0, 0)}),
                          'body': dict(loc=HAUL, rot={0: (10, 0, 0), 13: (8, 0, 0), 20: (4, 5, 9), 25: (10, 4, 7), 33: (4, -5, -9), 38: (12, -4, -7), 46: (-9, 0, 0), 55: (6, 0, 0), 62: (0, 0, 0)})},
      aim={'head': {0: (34, 0, 0), 18: (34, 0, 0), 24: (30, 10, 0), 36: (30, -10, 0), 50: (34, 0, 0), 58: (-10, 24, 0), 67: (0, 0, 0)}, 'arm1.R': {0: RUP, 13: RUP, 20: RDN, 26: RUP, 33: RUP, 39: RUP, 46: RDN, 58: (0, 0, 0)}, 'arm2.R': {0: (-34, 0, 0), 13: (-34, 0, 0), 20: (6, 0, 0), 26: (-34, 0, 0), 39: (-34, 0, 0), 46: (8, 0, 0), 58: (0, 0, 0)},
           'arm1.L': {0: LDN, 18: LDN, 25: LUP, 33: LDN, 40: LUP, 47: LDN, 60: (0, 0, 0)}, 'arm2.L': {0: (0, 0, 0), 18: (0, 0, 0), 25: (-60, 0, 0), 33: (-10, 0, 0), 40: (-40, 0, 0), 48: (0, 0, 0)}, 'hand.R': {0: (24, 0, 0), 48: (24, 0, 0), 60: (0, 0, 0)}},
      grip={n_: {0: 3, 56: 3, 66: 1} for n_ in ('arm1.L', 'arm2.L', 'hand.L', 'arm1.R', 'arm2.R', 'hand.R')}, carry=('body', {0: .7, 50: .5}), floor=lambda t: -10 * (1 - float(S(t, 36, 47))), limp=30, step=1)
m.act('hit', 40, move={'body': dict(loc={0: (0, 0, 0), 5: (0, .24, -.02), 16: (0, .12, .02), 30: (0, 0, 0)}, rot={0: (0, 0, 0), 5: (-12, 0, 8), 16: (4, 0, 0), 30: (0, 0, 0)})}, grip={'*': {0: 1, 2: .10, 12: .10, 22: 1}, **{f'fig{i}': {0: 3} for i in range(3)}})
m.act('defeat', 96, move={'mark': dict(loc={0: (0, 0, 0), 14: (0, 0, 0), 40: (-.1, .3, 0)}), 'body': dict(loc={0: (0, 0, 0), 12: (0, .05, .06), 30: (0, 0, 0), 48: (0, -.12, -.30), 96: (0, -.12, -.32)}, rot={0: (0, 0, 0), 12: (-6, 0, 0), 32: (8, 0, 0), 50: (36, 0, 0), 56: (34, 0, 0)})}, cut={'backL': 14, 'backR': 20, 'head': 24, 'elbow': 10, 'elbowL': 12, 'wrist': 28}, grip={'*': {0: 1, 10: .8, 28: .04}, 'fig0': {0: 1}, 'fig1': {0: 1}, 'fig2': {0: 1}}, end=False)

if __name__ == '__main__':
    m.finish(ao=.42, ao_tint='#0a0612', card=dict(clip='idle', frame=24, yaw=16, pitch=-8, zoom=1.25, fov=40), soft=0)
