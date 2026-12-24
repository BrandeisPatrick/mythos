"""Frostvane, Glacier Wyvern: a slender wyvern whose front limbs are two fans of ruby ice in silver spars.

How it is built
* `fan` makes every pane on the monster: silver spars, glass between them, divided by cross bars like a church window.
  The wings, the crest and the tail vane are all fans. Panes share the weights of the two spars beside them.
* The wrists stand on the ground. `reach` bends an arm so that its wrist is at a given point, `aim_wing` points the spars.
  In `defend` the wrists become the poles of a dome and the spars its ribs.
* The neck is posed by the slope of each piece (`neck_`), not by angles between them.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from forge import *


class Wyvern(Monster):
    """Monster with two more kinds of skinning: ('at', names, power, point), ('custom', names, vertices x names)."""

    def _weights(s, g):
        if g.w[0] == 'at':
            q = Geo([g.w[3]], [])
            q.w = ('skin', g.w[1], g.w[2])
            return {n: np.full(len(g.v), w[0]) for n, w in super()._weights(q).items()}
        if g.w[0] == 'custom':
            return {n: g.w[2][:, i] for i, n in enumerate(g.w[1])}
        return super()._weights(g)


m = Wyvern('frostvane', 'Frostvane, Glacier Wyvern', deck='Dragon', attribute='WATER', type='Dragon', level=6,
           atk=2300, defense=1900, accent='#8fe8ff', range='ranged',
           lore='Sailors swore the silver vane on the northern cape always pointed towards the coming winter. '
                'They were right to fear the day it turned its head and looked at them.')

SNOW, FROSTC, AQUA, TEAL = '#f2fbff', '#c9f0fa', '#86dcee', '#3fa9cf'
NAVY_D, NAVY, NAVY_L = '#3d0814', '#741022', '#b0263a'            # the deep shades, now wine
RUBY_D, RUBY, RUBY_L, BLUSH = '#8f1428', '#c8303a', '#e4686a', '#ffd6d0'
SILVER_D, SILVER, SILVER_L = '#7f93b5', '#c3d1e6', '#f6faff'
ROSE, GOLD, NIGHT = '#ff8f9e', '#ffd79a', '#17143a'
SLATE, SLATE_L, FROST, LAV, WHITE, VIOLET, VIOLET_D, AMBER = NAVY, NAVY_L, SNOW, SILVER_L, '#ffffff', TEAL, NAVY, GOLD   # names used by the shared shapes
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
V = lambda *a: np.array(a, float)
rad = math.radians


def ramp(stops, t):
    x, c = [q[0] for q in stops], np.array([rgb(q[1]) for q in stops])
    return np.stack([np.interp(t, x, c[:, i]) for i in range(3)], -1)


# ---------------------------------------------------------------- shapes
def strips(rows, mat, sharp=35):
    """Bands of quads with crisp colour borders. rows: list of (curve A, colour A, curve B, colour B), curves n x 3."""
    v, f, c, k = [], [], [], 0
    for a, ca, b, cb in rows:
        n = len(a)
        v += [a, b]
        c += [np.broadcast_to(ca, (n, 3)), np.broadcast_to(cb, (n, 3))]
        f += [(k + i, k + n + i, k + n + i + 1, k + i + 1) for i in range(n - 1)]
        k += 2 * n
    v, c = np.vstack(v), np.vstack(c)
    _, first, back = np.unique(np.round(np.hstack([v * 2e4, c * 500])).astype(int), axis=0, return_index=True, return_inverse=True)
    back = back.ravel()                                   # weld what has the same place and colour: smooth shading
    faces = []
    for q in f:
        q = [back[i] for i in q]
        q = [a for i, a in enumerate(q) if a != q[i - 1]]
        if len(q) > 2:
            faces.append(tuple(q))
    v, c = v[first], c[first]
    return Geo(v, faces, np.column_stack([c, np.ones(len(v))]), mat, sharp).surface('smooth')


def shard(r, h, tip=.42, tones=('#e2c8ff', '#b487ff', '#9a60f5', '#bd92ff', '#d3b0ff', '#a26cf8'), foot=VIOLET):
    """An even six-sided crystal growing along +Z: every side one clean tone, light towards the point."""
    a = np.arange(6) * np.pi / 3 + np.pi / 6
    ring_ = lambda q, z: np.stack([q * np.cos(a), q * np.sin(a), np.full(6, z)], 1)
    lv = [ring_(r * .82, 0), ring_(r, h * (1 - tip)), ring_(2e-4, h)]
    v, f, c = [], [], []
    for j in range(6):
        k, j2 = len(v), (j + 1) % 6
        for i, (dark, light) in enumerate(((.85, .0), (.15, .12), (0, .75))):
            for q in (lv[i][j], lv[i][j2]):
                v.append(q)
                c.append(np.append(mix(mix(tones[j], foot, dark), WHITE, light), 1))
        f += [(k, k + 1, k + 3, k + 2), (k + 2, k + 3, k + 5, k + 4)]
    return Geo(v, f, c, 'gem', 8).surface('smooth')


def scute(l, w, thick=.03, tipw=.5, wide=.5, lit=SLATE_L, dark=SLATE, edge=LAV, n=14, rim=.012, blunt=.75, mat='bone'):
    """A smooth domed plate growing along +Z, front -Y, with a light rim."""
    t = np.linspace(0, 1, n + 1)
    a = tipw + (1 - tipw) * np.sin(np.pi / 2 * np.clip(t / wide, 0, 1))
    b = np.maximum(np.cos(np.pi / 2 * np.clip((t - wide) / (1 - wide), 0, 1)), 0) ** blunt
    hw = np.maximum(np.where(t < wide, a, b) * w / 2, 4e-4)
    r_ = np.minimum(rim, hw * .4)
    h = np.minimum(thick, hw * .8)
    P = lambda x, y: np.stack([x, y, t * l], 1)
    base = mix(dark, lit, smoothstep(t, 0, .9))
    top = mix(lit, FROST, smoothstep(t, .2, 1) * .5)
    e = np.tile(rgb(edge), (n + 1, 1))
    xs = [-1, -.6, 0, .6, 1]
    inner = hw - r_
    dome = [.45, .86, 1, .86, .45]
    cols = [base, top, top, top, base]
    rows = [(P(-hw, 0 * h), e, P(-inner, -h * .45), e)]
    for i in range(4):
        rows.append((P(xs[i] * inner, -h * dome[i]), cols[i], P(xs[i + 1] * inner, -h * dome[i + 1]), cols[i + 1]))
    rows += [(P(inner, -h * .45), e, P(hw, 0 * h), e), (P(hw, 0 * h), e, P(-hw, 0 * h + .004), base)]
    return strips(rows, mat, 50)


def cap(o, R, d, ang, c0, c1, mat, up=(0, 0, 1), sx=1.0, sy=1.0, seg=28, rings=6):
    """A round patch of a sphere about o, towards d: iris, pupil, glint."""
    d = unit(d)
    u = unit(np.asarray(up, float) - d * np.dot(up, d))
    s = np.cross(u, d)
    v, f = [o + d * R], []
    for i in range(1, rings + 1):
        t = math.tan(rad(ang * i / rings))
        for j in range(seg):
            b = 2 * math.pi * j / seg
            v.append(o + R * unit(d + t * (s * math.cos(b) * sx + u * math.sin(b) * sy)))
    for j in range(seg):
        f.append((0, 1 + j, 1 + (j + 1) % seg))
        for i in range(rings - 1):
            a, b = 1 + i * seg, 1 + (i + 1) * seg
            f.append((a + j, b + j, b + (j + 1) % seg, a + (j + 1) % seg))
    g = Geo(v, f, mat=mat, sharp=180)
    if np.dot(np.cross(g.v[1] - g.v[0], g.v[2] - g.v[0]), d) < 0:
        g.f = [q[::-1] for q in g.f]
    return g.grad(c0, c1, tuple(u)).surface('smooth')


def slice_(o, R, axis, lo, hi, c, mat='skin', seg=40, n=9, lip=.012):
    """A zone of a sphere between two heights along an axis: an eyelid with a soft lip."""
    prof = [(math.sqrt(max(1 - z * z, 0)) * R, z * R) for z in np.linspace(lo, hi, n)]
    prof = [(prof[0][0] - lip * 1.2, prof[0][1] + .001), (prof[0][0] + lip * .1, prof[0][1] - lip * .5)] + prof
    if hi >= .999:
        prof[-1] = (0, R)
    g = lathe(prof, seg, sharp=180)
    return g.aim(o, axis, (0, -1, 0)).paint(c).use(mat).surface('smooth')



ICE = ('#d63c46', '#ae1a2c', '#861023', '#c42a37', '#e65a5e', '#9a1629')
metal = lambda g, a=SILVER, b=SILVER_L, ax='z': g.grad(a, b, ax).use('metal').surface('smooth')


def pane(l, w, thick=.03, tip=.45, root=.5, rim=.014, n=16, lit='#e4585c', dark='#a81a2c', edge=SILVER_L):
    """One kite of ice in a silver frame, growing along +Z, front -Y: a light and a deep facet with a crisp ridge."""
    t = np.linspace(0, 1, n + 1)
    a = root + (1 - root) * np.sin(np.pi / 2 * np.clip(t / tip, 0, 1))
    b = np.maximum(np.cos(np.pi / 2 * np.clip((t - tip) / (1 - tip), 0, 1)), 0) ** .8
    hw = np.maximum(np.where(t < tip, a, b) * w / 2, 4e-4)
    r_ = np.minimum(rim, hw * .4)
    h = np.minimum(thick, hw * .7)
    P = lambda x, y: np.stack([x, y, t * l], 1)
    e = np.tile(rgb(edge), (n + 1, 1))
    A, Ar = mix(dark, lit, smoothstep(t, 0, .8)), mix(lit, BLUSH, smoothstep(t, .1, 1) * .45)
    B, Br = mix(NAVY_L, dark, smoothstep(t, 0, .7)), mix(dark, lit, smoothstep(t, .1, 1) * .7)
    i_ = hw - r_
    return strips([(P(-hw, 0 * h), e, P(-i_, -h * .6), e), (P(-i_, -h * .6), A, P(0 * h, -h), Ar), (P(0 * h, -h), Br, P(i_, -h * .6), B),
                   (P(i_, -h * .6), e, P(hw, 0 * h), e), (P(hw, 0 * h), e, P(-hw, 0 * h + .004), e)], 'gem', 25)


# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, .36, 1.04), (0, .06, 1.12), 'root')
m.bone('chest', (0, .06, 1.12), (0, -.26, 1.25), 'hips')
NECK = [V(0, -.33, 1.28), V(0, -.55, 1.39), V(0, -.665, 1.61), V(0, -.585, 1.86), V(0, -.61, 2.07), V(0, -.72, 2.18)]
neck = m.chain('neck', NECK, 'chest')
HEAD = NECK[-1]
m.bone('head', HEAD, HEAD + V(0, -.30, -.02), 'neck5')
m.bone('jaw', HEAD + V(0, -.05, -.05), HEAD + V(0, -.34, -.10), 'head')
TAIL = [V(0, .52, 1.02), V(0, .82, .93), V(0, 1.10, .83), V(0, 1.37, .75), V(0, 1.62, .71), V(0, 1.86, .73), V(0, 2.06, .80)]
tail = m.chain('tail', TAIL, 'hips')
LEG = [V(.16, .28, 1.00), V(.25, .00, .72), V(.23, .40, .43), V(.23, .27, .085)]
m.chain('leg', LEG[:3], 'hips', '.L')
m.bone('meta.L', LEG[2], LEG[3], 'leg2.L')
m.bone('toes.L', LEG[3], LEG[3] + V(0, -.22, -.04), 'meta.L')
SH, EL, WR = V(.17, -.20, 1.26), V(.66, .10, 1.34), V(.94, -.42, .30)
m.bone('arm1.L', SH, EL, 'chest')
m.bone('arm2.L', EL, WR, 'arm1.L')
m.bone('hand.L', WR, WR + V(.05, -.18, -.10), 'arm2.L')

# Wing spars: five curves from the wrist, spread like a fan and arched so that their lower side is hollow.
NS, SEG = 5, 3
U = unit(V(.74, -.30, .62))
W = unit(V(.02, .95, .34) - U * (U @ V(.02, .95, .34)))
UP = np.cross(U, W)
ANG, LEN = [-12, 14, 40, 66, 92], [1.62, 1.68, 1.60, 1.46, 1.28]
SD = [U * math.cos(rad(a)) + W * math.sin(rad(a)) for a in ANG]
SB = [-U * math.sin(rad(a)) + W * math.cos(rad(a)) for a in ANG]
O = WR + V(.02, 0, .06)


def spar(i, t):
    t = np.asarray(t, float)[..., None]
    l = LEN[i]
    return O + SD[i] * l * (.05 + .95 * t) + SB[i] * .13 * l * t ** 2 - UP * .16 * l * t ** 2


for i in range(NS):
    par = 'hand.L'
    for k in range(SEG):
        par = m.bone(f's{i}{k}.L', spar(i, k / SEG), spar(i, (k + 1) / SEG), par)
# Crest and vane: five straight spars each, one bone a spar.
CO, CU, CX = HEAD + V(0, .040, .085), unit(V(0, .80, .60)), V(1, 0, 0)
CA, CL = [-60, -30, 0, 30, 60], [.44, .56, .63, .56, .44]
VO, VU = TAIL[-1], unit(TAIL[-1] - TAIL[-2] + V(0, .10, -.03))
VA, VL = [-64, -34, 0, 34, 64], [.40, .54, .70, .54, .40]
for i in range(5):
    d = CU * math.cos(rad(CA[i])) + CX * math.sin(rad(CA[i]))
    m.bone(f'crest{i}', CO, CO + d * CL[i], 'head')
    d = VU * math.cos(rad(VA[i])) + CX * math.sin(rad(VA[i]))
    m.bone(f'vane{i}', VO, VO + d * VL[i], 'tail6')
m.mirror_bones()


# ---------------------------------------------------------------- fans of glass
def along(t):
    """Weights of the three bones of a spar at t."""
    t = np.clip(np.asarray(t, float), 0, 1) * SEG - .5
    k = np.clip(np.floor(t), 0, SEG - 2).astype(int)
    f = np.clip(t - k, 0, 1)
    w = np.zeros((*np.shape(t), SEG))
    np.put_along_axis(w, k[..., None], (1 - f)[..., None], -1)
    np.put_along_axis(w, k[..., None] + 1, f[..., None], -1)
    return w


def add_fan(curve, n, names, up, cells, r0, start=.10, stop=.94, scallop=.065, billow=.03, bars=.011, mirror=False, nt=26, nv=9, tint=0, tips=1.0, weigh=along):
    """Spars and panes. curve(i, t) -> points; names[i]: the bones of spar i; up: the bright side of the glass."""
    K = len(names[0])
    for i in range(n):
        t = np.linspace(0, 1, 15)
        r = r0 * (1 - .72 * t)
        g = tube(curve(i, t), np.stack([r, r * .8], 1), sides=10, res=2, up=up)
        g.grad(SILVER, SILVER_L, unit(curve(i, 1.0) - curve(i, 0.0))).use('metal').surface('smooth')
        L = curve(i, np.linspace(0, 1, 60))
        near = np.argmin(((g.v[:, None] - L[None]) ** 2).sum(-1), 1) / 59
        g.w = ('custom', names[i], weigh(near) if K > 1 else np.ones((len(g.v), 1)))
        m.add(g, mirror=mirror)
        tipd = unit(curve(i, 1.0) - curve(i, .93))                     # a small spear head on each spar
        sp = pane(r0 * 6.0 * tips, r0 * 2.6 * tips, thick=r0 * .7, tip=.35, root=.35, rim=r0 * .3).aim(curve(i, 1.0) - tipd * r0 * 1.2, tipd, up)
        sp.w = ('custom', names[i], np.tile(np.eye(K)[-1], (len(sp.v), 1)))
        m.add(sp, mirror=mirror)
    v_ = np.linspace(0, 1, nv)
    for j in range(n - 1):
        end = lambda v: stop - scallop * 4 * v * (1 - v)

        def S(s, v, dz=0.0):
            s, v = np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float))
            t = start + (end(v) - start) * s
            p = curve(j, t) * (1 - v[..., None]) + curve(j + 1, t) * v[..., None]
            return p + up * (dz - billow * np.sin(np.pi * v) * t ** .5)[..., None], t
        wt = lambda t, v: np.concatenate([weigh(t) * (1 - v[..., None]), weigh(t) * v[..., None]], -1) if K > 1 else np.stack([1 - v, v], -1)
        nm = list(names[j]) + list(names[j + 1])
        B = np.linspace(0, 1, cells + 1) ** .92
        for c in range(cells):
            m_ = max(4, nt // cells)
            s, v = np.meshgrid(np.linspace(B[c], B[c + 1], m_), v_, indexing='ij')
            u = (s - B[c]) / (B[c + 1] - B[c])
            c0, c1 = ICE[(j * 2 + c + tint) % 6], ICE[(j * 2 + c + 3 + tint) % 6]
            sheen = .8 * smoothstep(u + v * .7, .25, .80) * (1 - smoothstep(u + v * .7, .90, 1.45))   # one broad, soft gleam
            top = mix(c0, c1, smoothstep(u * .7 + (1 - v) * .5, .1, 1.1))
            top = top * (1 - .4 * sheen[..., None]) + rgb('#ff8f88') * .4 * sheen[..., None]
            low = mix(NAVY, NAVY_L, smoothstep(u * .6 + v * .5, 0, 1.1))
            for dz, col, flip in ((.004, top, False), (-.004, low, True)):
                p, t = S(s, v, dz)
                idx = np.arange(m_ * nv).reshape(m_, nv)
                f = [(idx[a, b], idx[a + 1, b], idx[a + 1, b + 1], idx[a, b + 1]) for a in range(m_ - 1) for b in range(nv - 1)]
                g = Geo(p.reshape(-1, 3), f, np.column_stack([col.reshape(-1, 3), np.ones(m_ * nv)]), 'gem', 60).surface('smooth')
                if (g.normals() @ up).sum() * (-1 if flip else 1) < 0:
                    g.f = [q[::-1] for q in g.f]
                g.w = ('custom', nm, wt(t, v).reshape(-1, 2 * K))
                m.add(g, mirror=mirror)
        for b in B if bars else ():                                    # silver bars between the panes and along the free edge
            p, t = S(b, v_)
            g = tube(p, bars * (1.25 if b == 1 else 1), sides=8, res=1, up=up).paint(SILVER_L).use('metal').surface('smooth')
            near = np.argmin(((g.v[:, None] - p[None]) ** 2).sum(-1), 1)
            g.w = ('custom', nm, wt(t, v_)[near])
            m.add(g, mirror=mirror)


add_fan(spar, NS, [[f's{i}{k}.L' for k in range(SEG)] for i in range(NS)], UP, 3, .030, mirror=True)
line = lambda o, u, a, l: (lambda i, t: o + (u * math.cos(rad(a[i])) + CX * math.sin(rad(a[i]))) * l[i] * np.asarray(t, float)[..., None])
CN = unit(np.cross(CX, CU)) * (1 if np.cross(CX, CU)[1] < 0 else -1)       # the crest's bright side looks forward and up
VN = unit(np.cross(CX, VU)) * (1 if np.cross(CX, VU)[2] > 0 else -1)
add_fan(line(CO, CU, CA, CL), 5, [[f'crest{i}'] for i in range(5)], CN, 2, .015, start=.16, stop=.92, scallop=.07, billow=.012, bars=.007, nt=12, nv=7, tint=1)
add_fan(line(VO, VU, VA, VL), 5, [[f'vane{i}'] for i in range(5)], VN, 2, .018, start=.14, stop=.90, scallop=.11, billow=.012, bars=.008, nt=14, nv=7, tint=3, tips=1.35)

# ---------------------------------------------------------------- the body
torso = tube([(0, .58, 1.01), (0, .42, 1.03), (0, .22, 1.065), (0, .02, 1.13), (0, -.18, 1.22), (0, -.33, 1.29), *NECK[1:]],
             [(.105, .105), (.150, .150), (.158, .160), (.165, .178), (.192, .212), (.160, .172), (.112, .116), (.084, .088), (.074, .078), (.070, .072), (.066, .066)], sides=30, res=8)
tl = tube([V(0, .40, 1.03), *TAIL], [.135, .108, .086, .068, .054, .043, .034, .026], sides=22, res=8)
limbs = []
for q in (1, -1):
    X = lambda p: V(p[0] * q, p[1], p[2])
    limbs += [tube([X(V(.10, .30, 1.02)), X(V(.19, .16, .88)), X(LEG[1]), X(V(.245, .18, .60)), X(LEG[2])], [(.105, .165), (.110, .145), (.070, .078), (.056, .064), (.038, .044)], sides=22, res=7),
              tube([X(LEG[2] + V(0, .01, .01)), X(V(.23, .34, .26)), X(LEG[3])], [.040, .034, .044], sides=18),
              tube([X(V(.06, -.18, 1.24)), X(SH + V(.06, .02, .02)), X(V(.44, -.03, 1.33)), X(EL)], [(.110, .125), (.092, .100), (.064, .070), (.056, .058)], sides=20, res=6),
              tube([X(EL), X(V(.75, -.05, 1.06)), X(V(.86, -.26, .66)), X(WR)], [(.056, .058), (.058, .064), (.042, .046), (.050, .052)], sides=20, res=7)]
    for a, l in ((-34, .20), (0, .25), (34, .20), (180, .13)):
        d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
        limbs.append(tube([X(LEG[3] + V(0, 0, -.015)), X(LEG[3] + d * l * .55 + V(0, 0, -.025)), X(LEG[3] + d * l + V(0, 0, -.052))], [.046, .036, .028], sides=14))
body = fuse([torso, tl, *limbs], voxel=.0165, smooth=7, tris=24000)


def coat(v, n):
    c = np.tile(rgb('#cf4347'), (len(v), 1))
    over = lambda c, col, t: c * (1 - t[:, None]) + rgb(col) * t[:, None]
    c = over(c, RUBY_D, smoothstep(v[:, 1], .7, 1.9) * .9)
    leg = (np.abs(v[:, 0]) > .08) * (v[:, 1] < .62) * (v[:, 2] < .95) * (np.abs(v[:, 0]) < .45)
    c = over(c, NAVY_L, leg * smoothstep(v[:, 2], .72, .40))
    c = over(c, NAVY, leg * smoothstep(v[:, 2], .40, .10))
    arm = np.abs(v[:, 0]) > .45
    c = over(c, NAVY_L, arm * smoothstep(v[:, 2], 1.10, .70))
    return over(c, NAVY, arm * smoothstep(v[:, 2], .75, .35))


body.col[:, :3] = coat(body.v, body.normals())
body.surface('smooth')
LIMB = [b + s for b in ('leg1', 'leg2', 'meta', 'toes', 'arm1', 'arm2', 'hand') for s in ('.L', '.R')]
m.add(body, bones=['hips', 'chest', *neck, *tail, *LIMB], power=5)
SKIN = BVHTree.FromPolygons([tuple(p) for p in body.v], [tuple(q) for q in body.f])
CORE = Geo(torso.v.copy(), list(torso.f)) + Geo(tl.v.copy(), list(tl.f))
CORE = BVHTree.FromPolygons([tuple(p) for p in CORE.v], [tuple(q) for q in CORE.f])


def seat(p, d, tree=None):
    d = unit(d)
    h = (tree or SKIN).ray_cast(Vector(p + d * .8), Vector(-d), .8)
    if h[0] is None:
        raise ValueError(f'no skin from {p} along {d}')
    n = np.array(h[1])
    return np.array(h[0]), n if n.dot(d) > 0 else -n


SPINE = ['hips', 'chest', *neck, *tail]


def ride(g, p, bones=SPINE, power=5):
    g.w = ('at', list(bones), power, np.asarray(p, float))
    return m.add(g)


# ---------------------------------------------------------------- panes along the back, frost plates down the throat
LINE = spline([NECK[5], NECK[4], NECK[3], NECK[2], NECK[1], V(0, -.33, 1.29), V(0, -.18, 1.22), V(0, .02, 1.13), V(0, .22, 1.065), V(0, .42, 1.03), *TAIL], 24)
DIST = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))])
at = lambda s: np.array([np.interp(s, DIST, LINE[:, k]) for k in range(3)])
where = lambda y: DIST[np.argmin(np.abs(LINE[:, 1] - y) + 9 * (LINE[:, 2] > 1.36))]


def on_line(s, ang, g, l, lift, sink=.006):
    """Seat a plate on the skin at length s along the spine, ang degrees round from the back, pointing to the tail."""
    p, d = at(s), unit(at(s + .02) - at(max(s - .02, 0)))
    up = np.cross(d, CX)
    up = up if up[2] + up[1] > 0 else -up
    o = up * math.cos(rad(ang)) + CX * math.sin(rad(ang))
    q, n = seat(p, o, CORE)
    n = unit(n - d * n.dot(d) * .6)
    f = unit(d - n * n.dot(d))
    b = rad(lift)
    ride(g.aim(q - n * sink - f * l * .1, f * math.cos(b) + n * math.sin(b), n * math.cos(b) - f * math.sin(b)), q)


STAR, ENDS = where(-.10), DIST[-1]
s = .10
while s < ENDS - .06:
    size = np.interp(s, [.1, .5, STAR, STAR + .5, 1.9, ENDS], [.095, .125, .20, .215, .15, .085])
    if abs(s + size * .45 - STAR) > .17:
        on_line(s, 0, pane(size * 1.2, size * .92, thick=.036), size, np.interp(s, [0, ENDS], [24, 13]))
    s += size * .74
s = STAR + .22
while s < STAR + .95:
    size = np.interp(s, [STAR + .2, STAR + .5, STAR + .95], [.115, .125, .085])
    for sg in (1, -1):
        on_line(s, sg * 52, pane(size * 1.15, size * .82, thick=.026, rim=.011), size, 11)
    s += size * .80
s = .07
while s < STAR + .10:
    size = np.interp(s, [.05, .5, STAR], [.105, .150, .235])
    on_line(s, 180, scute(size * 1.0, size * 1.05, thick=.030, blunt=.5, wide=.45, tipw=.65, lit='#f3fbff', dark='#c3e2ee', edge=SILVER_L), size, 10)
    s += size * .60

# The snow-star between the shoulders: six silver arms and a clear stone.
def flake(r, arm, c0, c1, mat, rise=.02, barbs=True):
    """A clean six-armed snow star in the XZ plane, front -Y."""
    out = None

    def kite(o, d, l, w, y):
        d = unit(d)
        s_ = V(d[2], 0, -d[0])
        p = [o, o + d * l * .45 + s_ * w, o + d * l, o + d * l * .45 - s_ * w, o + d * l * .45 + V(0, -y, 0)]
        return Geo(p, [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], [(*rgb(c1), 1), (*rgb(c1), 1), (*rgb(c1), 1), (*rgb(c1), 1), (*rgb(c0), 1)], mat, 12)
    for i in range(6):
        a = i * math.pi / 3
        d = V(math.sin(a), 0, math.cos(a))
        parts = [kite(d * r * .10, d, r * .90, arm, rise)]
        if barbs:
            for sg in (1, -1):
                b = a + sg * rad(52)
                parts.append(kite(d * r * .46, V(math.sin(b), 0, math.cos(b)), r * .36, arm * .62, rise * .8))
        for g in parts:
            out = g if out is None else out + g
    n = out.normals()
    if n[:, 1].sum() > 0:
        out.f = [q[::-1] for q in out.f]
    return out.surface('smooth') if not mat.startswith('fx') else out


q, n = seat(at(STAR), V(0, .25, 1), CORE)
fwd = unit(V(0, -1, 0) - n * -n[1])
dish = lathe([(0, -.03), (.150, -.026), (.172, -.006), (.176, .008), (.164, .020), (.150, .014), (0, .014)], 44, res=3)
ride(metal(dish).aim(q + n * .006, n, fwd), q)
disc = lathe([(.150, .0), (.10, .012), (0, .016)], 44).grad(NAVY, RUBY).use('gem').surface('smooth')
ride(disc.aim(q + n * .020, n, fwd), q)
ride(flake(.150, .020, WHITE, SILVER, 'metal', .022).aim(q + n * .034, fwd, n), q)
stone = lathe([(.038, 0), (.031, .020), (.015, .032), (0, .034)], 6, sharp=8).use('gem').surface('smooth')
stone.col[:, :3] = ramp([(0, '#7fdcf0'), (.6, '#c8f5fb'), (1, '#ffffff')], stone.v[:, 2] / .034)
ride(stone.aim(q + n * .046, n, fwd), q)

# Silver: collar with a stone, shoulder and thigh guards, bracers, wrist hubs, talons.
for sk, w in ((where(-.40) - .03, .017),):
    c0, cd = at(sk), unit(at(sk + .03) - at(sk - .03))
    cu = np.cross(cd, CX)
    cu = cu if cu[2] + cu[1] > 0 else -cu
    loop = []
    for a in np.radians(np.linspace(180, 540, 33)):
        q, n = seat(c0, cu * math.cos(a) + CX * math.sin(a), CORE)
        loop.append(q + n * .010)
    m.add(metal(tube(loop, w, sides=12, res=4, cap='none')), bones=['chest', *neck], power=5)
    q, n = seat(c0, -cu, CORE)
    ride(metal(lathe([(0, -.02), (.044, -.018), (.054, 0), (.050, .018), (.038, .014), (0, .012)], 30, res=3)).aim(q + n * .018, n, -cd), q)
    g = lathe([(.040, 0), (.034, .020), (.017, .033), (0, .035)], 8, sharp=8).grad('#58c4e0', '#f2fdff').use('gem').surface('smooth')
    ride(g.aim(q + n * .032, n, -cd), q)
for o, d, n, l, w, b in ((V(.215, -.18, 1.36), V(.90, .30, -.05), V(-.05, -.25, 1), .32, .21, 'arm1.L'), (V(.200, -.31, 1.27), V(.75, .10, -.62), V(.35, -.9, .35), .26, .16, 'arm1.L'),
                         (V(.262, .22, 1.02), V(.22, -.42, -.80), V(.95, -.1, .25), .34, .22, 'leg1.L')):
    m.add(pane(l, w, thick=.040, tip=.42, root=.6, rim=.016).aim(o, d, n), b, mirror=True)
for o, d, n, l, w, b in ((V(.76, -.095, 1.13), V(.17, -.36, -.72), V(.55, -.72, .45), .52, .125, 'arm2.L'), (V(.23, .345, .40), V(0, -.13, -.34), V(.05, -1, .3), .30, .092, 'meta.L')):
    m.add(pane(l, w, thick=.032, tip=.35, root=.7, rim=.012).aim(o + unit(n) * .030, d, n), b, mirror=True)
hub = lathe([(0, -.05), (.070, -.045), (.092, -.012), (.094, .016), (.078, .034), (.062, .028), (0, .026)], 36, res=3)
m.add(metal(hub).aim(O + UP * .005, UP, (0, -1, 0)), 'hand.L', mirror=True)
g = lathe([(.062, 0), (.050, .020), (.026, .034), (0, .036)], 6, sharp=8).grad(TEAL, SNOW).use('gem').surface('smooth')
m.add(g.aim(O + UP * .032, UP, (0, -1, 0)), 'hand.L', mirror=True)
for a, l in ((-38, .25), (0, .29), (38, .25)):                  # three claws carry each wing
    d = unit(V(math.sin(rad(a)) * .8, -math.cos(rad(a)), 0))
    p = WR + V(0, 0, -.02)
    g = tube([p, p + d * l * .42 + V(0, 0, -.04), p + d * l * .80 + V(0, 0, -.16), p + d * l * .88 + V(0, 0, -.27)], [.046, .036, .024, 0], sides=16, res=6)
    m.add(metal(g, SILVER_L, SILVER_D, (0, 0, -1)), 'hand.L', mirror=True)
for a, l in ((-34, .20), (0, .25), (34, .20), (180, .13)):
    d = V(math.sin(rad(a)), -math.cos(rad(a)), 0)
    p = LEG[3] + d * l + V(0, 0, -.048)
    m.add(metal(tube([p - d * .02, p + d * .045 + V(0, 0, .008), p + d * .095 + V(0, 0, -.030)], [.028, .021, 0], sides=14), SILVER_L, SILVER, d), 'toes.L', mirror=True)

# ---------------------------------------------------------------- head
H = HEAD
sk = [tube([H + V(0, .06, .005), H + V(0, -.03, .025), H + V(0, -.13, .022), H + V(0, -.25, -.004), H + V(0, -.38, -.030), H + V(0, -.475, -.050)],
           [(.066, .066), (.094, .088), (.092, .084), (.062, .056), (.040, .036), (.016, .018)], sides=30, res=8)]
for q in (1, -1):
    sk.append(ball((.042, .075, .042), 20, 14).move(*(H + V(q * .058, -.03, -.030))))
    sk.append(tube([H + V(q * .026, -.29, .032), H + V(q * .052, -.21, .070), H + V(q * .080, -.12, .102), H + V(q * .100, .0, .104), H + V(q * .110, .11, .100)], [.008, .018, .023, .017, .004], sides=14))
skull = fuse(sk, voxel=.0066, smooth=6, tris=13000).paint('#cf4347')
skull.tint(RUBY_D, lambda v, n: smoothstep(v[:, 1], H[1] - .24, H[1] - .44) * .9)
m.add(skull.surface('smooth'), 'head')
HS = BVHTree.FromPolygons([tuple(p) for p in skull.v], [tuple(q) for q in skull.f])
jaw = tube([H + V(0, .0, -.066), H + V(0, -.10, -.072), H + V(0, -.23, -.070), H + V(0, -.36, -.074), H + V(0, -.440, -.076)], [(.070, .030), (.064, .026), (.042, .020), (.026, .015), (.010, .008)], sides=24, res=7).paint(NAVY).surface('smooth')
m.add(jaw, 'jaw')
g = tube([H + V(0, -.02, -.048), H + V(0, -.14, -.054), H + V(0, -.28, -.058), H + V(0, -.42, -.068)], [(.060, .012), (.052, .012), (.032, .010), (.010, .006)], sides=20, res=6).paint('#d85f86').surface('smooth')
m.add(g, 'jaw')
for sg in (1, -1):
    g = tube([H + V(sg * .014, -.435, -.072), H + V(sg * .042, -.26, -.066), H + V(sg * .068, -.10, -.062), H + V(sg * .076, .0, -.052)], [.003, .009, .012, .010], sides=12, res=6)
    m.add(metal(g, SILVER_L, SILVER, 'y'), 'jaw')
EO, ER = H + V(.052, -.105, .034), .064
gaze, lift = unit(V(.76, -.50, .42)), unit(V(-.25, .0, 1))
m.add(ball(ER, 28, 18).move(*EO).paint(NIGHT).use('skin').surface('smooth'), 'head', mirror=True)
m.add(cap(EO, ER * 1.012, gaze, 40, '#ffa83a', '#ffeeb0', 'glow:#ffc860', lift, sx=1.15), 'head', mirror=True)
m.add(cap(EO, ER * 1.028, gaze, 27, NIGHT, '#3a1c4c', 'skin', lift, sx=.42), 'head', mirror=True)
m.add(cap(EO, ER * 1.042, gaze + lift * .13 + V(0, -.12, 0), 8, '#ffffff', '#ffffff', 'glow:#ffffff', lift), 'head', mirror=True)
m.add(slice_(EO, ER * 1.085, unit(V(-.10, .30, 1)), .56, 1.0, SILVER, 'metal', lip=.008), 'head', mirror=True)
q, n = seat(H + V(0, -.12, .03), V(0, 0, 1), HS)
q2, _ = seat(H + V(0, -.36, -.02), V(0, 0, 1), HS)
m.add(pane(np.linalg.norm(q2 - q) + .05, .075, thick=.022, tip=.32, root=.5, rim=.010).aim(q + V(0, 0, .002), q2 - q, V(0, -.1, 1)), 'head')
for p, d, l, w in ((V(.078, .035, .010), V(.42, .88, .12), .25, .070), (V(.074, .03, -.035), V(.40, .85, -.24), .19, .056)):
    m.add(pane(l, w, thick=.022, tip=.38, root=.45, rim=.009).aim(H + p, d, V(1, -.1, .55)), 'head', mirror=True)
m.add(metal(lathe([(0, -.02), (.045, -.018), (.056, 0), (.050, .020), (0, .026)], 28, res=3)).aim(CO - CU * .005, CN, CU), 'head')

# ---------------------------------------------------------------- posing
STANCE = {'tail1': (0, 0, 8), 'tail2': (0, 0, 13), 'tail3': (0, 0, 15), 'tail4': (0, 0, 10), 'tail5': (0, 0, -8), 'tail6': (0, 0, -16)}
m.stance(STANCE)
R3 = lambda r: np.array(Euler([math.radians(a) for a in r], 'XYZ').to_matrix())
angles = lambda R: tuple(math.degrees(a) for a in Matrix(np.asarray(R).tolist()).to_euler('XYZ'))
rest_of = lambda k: k if isinstance(k, dict) else {'rot': k}
flip = lambda r: (r[0], -r[1], -r[2])


def fk(pose, bone):
    """-> (rotation, rest point -> posed point) of a bone under one frame of keys."""
    h, _, par = m.bones[bone]
    R0, f0 = fk(pose, par) if par else (np.eye(3), lambda p: np.asarray(p, float))
    k = rest_of(pose.get(bone, {}))
    R = R3(k.get('rot', (0, 0, 0))) @ R3(STANCE.get(bone, (0, 0, 0)))
    loc = np.asarray(k.get('loc', (0, 0, 0)), float)
    return R0 @ R, lambda p: f0(h + loc + R @ (np.asarray(p, float) - h))


def frame(d, n):
    d = unit(d)
    n = unit(n - d * d.dot(n))
    return np.stack([d, n, np.cross(d, n)], 1)


def neck_(pose, slopes, head):
    """Slope of each piece of the neck in degrees: 0 forwards, 90 up, 180 back. The body must not be turned sideways."""
    R = fk(pose, 'chest')[0]
    par = math.degrees(math.atan2(R[2, 1], R[1, 1]))
    for i, e in enumerate([*slopes, head]):
        a, b = (NECK[i], NECK[i + 1]) if i < 5 else (V(0, 0, 0), V(0, -1, 0))
        r = math.degrees(math.atan2(b[2] - a[2], -(b[1] - a[1])))
        w = -(e - r)
        pose[neck[i] if i < 5 else 'head'] = (w - par, 0, 0)
        par = w
    return pose


def reach(pose, target, Rh=np.eye(3), pole=V(.35, .75, .55)):
    """Bend the left arm so that the wrist is at `target`, the hand turned by Rh; mirror it to the right."""
    R0, f0 = fk(pose, 'chest')
    P = f0(SH)
    la, lb = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
    d = target - P
    D = min(np.linalg.norm(d), (la + lb) * .998)
    u = unit(d)
    pl = unit(pole - u * u.dot(pole))
    x = (la * la + D * D - lb * lb) / (2 * D)
    K = P + u * x + pl * math.sqrt(max(la * la - x * x, 0))
    E = P + u * D
    side = unit(np.cross(EL - SH, WR - EL))
    Ra = frame(K - P, np.cross(unit(np.cross(K - P, E - K)), K - P)) @ frame(EL - SH, np.cross(side, EL - SH)).T
    Rb = frame(E - K, np.cross(unit(np.cross(K - P, E - K)), E - K)) @ frame(WR - EL, np.cross(side, WR - EL)).T
    for b, R in (('arm1', R0.T @ Ra), ('arm2', Ra.T @ Rb), ('hand', Rb.T @ Rh)):
        pose[b + '.L'] = angles(R)
        pose[b + '.R'] = flip(angles(R))
    return pose


def aim_wing(pose, dirs, ups, bend=(0, 0)):
    """Point the spars (left side given), ups: their bright side; bend: extra degrees at the two joints, inwards."""
    R0 = fk(pose, 'hand.L')[0]
    for i in range(NS):
        R = frame(dirs[i], ups[i]) @ frame(SD[i], UP).T
        ax = np.cross(SD[i], -UP)
        ks = [angles(R0.T @ R)] + [angles(np.array(Matrix.Rotation(rad(b), 3, Vector(ax)))) for b in bend]
        for k in range(SEG):
            pose[f's{i}{k}.L'], pose[f's{i}{k}.R'] = ks[k], flip(ks[k])
    return pose


def fan_(pose, u, w, angs, bend=(0, 0)):
    u = unit(u)
    w = unit(w - u * u.dot(w))
    return aim_wing(pose, [u * math.cos(rad(a)) + w * math.sin(rad(a)) for a in angs], [np.cross(u, w)] * NS, bend)


def crest(pose, k, tilt=0):
    """Open (k > 1) or close the crest."""
    for i in range(5):
        pose[f'crest{i}'] = angles(np.array(Matrix.Rotation(rad(CA[i] * (k - 1)), 3, Vector(np.cross(CU, CX)))) @ R3((tilt, 0, 0)))
    return pose


def vane(pose, k):
    for i in range(5):
        pose[f'vane{i}'] = angles(np.array(Matrix.Rotation(rad(VA[i] * (k - 1)), 3, Vector(np.cross(VU, CX)))))
    return pose


def full(body, slopes, head, wrist, wing, cr=1.0, va=1.0, Rh=np.eye(3), pole=V(.35, .75, .55)):
    p = neck_(dict(body), slopes, head)
    reach(p, V(*wrist), Rh, pole)
    wing(p)
    return vane(crest(p, cr), va)


REST_E = [math.degrees(math.atan2(NECK[i + 1][2] - NECK[i][2], -(NECK[i + 1][1] - NECK[i][1]))) for i in range(5)]
for sd in ('.L', '.R'):
    m.ik('foot' + sd, ('leg1' + sd, 'leg2' + sd, 'meta' + sd))
wag = lambda amp, cyc=1, lag=.09: dict(bones=tail, axis='z', amp=amp, cycles=cyc, lag=lag)
still = lambda u, w, a, b=(0, 0): (lambda p: fan_(p, u, w, a, b))

# ---- idle: breathes, fans the panes, looks round
w0 = tuple(WR)
sway = lambda e, h: ([REST_E[i] + e[i] for i in range(5)], h)
a_ = full({'hips': dict(loc=(0, .015, -.035)), 'chest': (2, 0, 0)}, *sway((-5, -4, 4, 6, 3), -7), w0, still(U + V(.03, 0, -.07), W, [-17, 13, 43, 73, 103]), .72, 1.18)
m.clip('idle', 90, {
    22: {'neck3': (0, 0, 5), 'neck4': (0, 0, 7), 'head': (0, 4, 9)},
    45: {**a_, 'neck3': (*a_['neck3'][:2], 6), 'neck4': (*a_['neck4'][:2], 8), 'head': (a_['head'][0], 5, 12)},
    68: {'neck3': (0, 0, -5), 'neck4': (0, 0, -8), 'head': (0, -4, -10)},
}, wave=[wag(6)], loop=True)

# ---------------------------------------------------------------- effects
def bolt(p, d, l, w, c0, c1, a=1.0):
    """A flat spark: a slim rhomb that faces the sky."""
    d = unit(d)
    s_ = unit(np.cross(d, V(0, -.3, .95)))
    q = [p, p + d * l * .35 + s_ * w, p + d * l, p + d * l * .35 - s_ * w, p + d * l * .35]
    return Geo(q, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], [(*rgb(c1), a)] * 4 + [(*rgb(c0), a)], 'fx')


def band_ring(o, r, w, c0, c1, a=.95, seg=56, squash=1.0):
    """A flat ring on the ground with a crisp outer edge."""
    v, f, col = [], [], []
    for i in range(seg):
        t = 2 * math.pi * i / seg
        for q, c, al in ((r - w, c0, 0.0), (r - w * .35, c1, a), (r, WHITE, a)):
            v.append(o + V(math.cos(t) * q, math.sin(t) * q * squash, 0))
            col.append((*rgb(c), al))
    for i in range(seg):
        for j in range(2):
            a_, b_ = i * 3 + j, ((i + 1) % seg) * 3 + j
            f.append((a_, b_, b_ + 1, a_ + 1))
    return Geo(v, f, col, 'fx', 180)


def show(book, bone, *ks, loc=None):
    for f, s_ in ks:
        book.setdefault(f, {}).setdefault(bone, {})['scale'] = s_


def merge(keys, book):
    keys = {f: dict(p) for f, p in keys.items()}              # poses are used on several frames: never write into them
    for f, p in book.items():
        keys.setdefault(f, {})
        for b, k in p.items():
            keys[f][b] = {**keys[f].get(b, {}), **k}
    return keys



TOC = unit(V(0, 0, 1))
fire = full({'hips': dict(loc=(0, -.10, -.12), rot=(9, 0, 0)), 'chest': (6, 0, 0)}, (24, 34, 26, 8, -4), -12, (1.12, -.02, .72), still(V(.72, .42, .55), V(-.30, .90, .34), [-16, 8, 32, 56, 80]), 1.5, 1.5)
fire['jaw'] = (24, 0, 0)
MOUTH = fk(fire, 'head')[1](H + V(0, -.44, -.060))
print('mouth at the hit', MOUTH.round(2))
END = V(0, -6.5, .35)
bd = unit(END - MOUTH)
RUN = np.linalg.norm(END - MOUTH)


def fx_bone(n, h, t, par='root'):
    m.bone(n, h, t, par)
    return n


def wedge(p, q, w0, w1, c, a0, a1, up=V(0, 0, 1), n=10, jag=0):
    """A flat crisp blade of frost from p to q that widens; jag cuts its far edge into even points."""
    d = q - p
    s_ = unit(np.cross(d, up))
    v, f, col = [], [], []
    for i in range(n + 1):
        t = i / n
        w = w0 + (w1 - w0) * t
        for x in (-1, -.8, 0, .8, 1):
            v.append(p + d * t + s_ * w * x)
            e = abs(x) == 1
            col.append((*(rgb(WHITE) if e else rgb(c)), (a0 + (a1 - a0) * t) * (1.0 if abs(x) >= .8 else .55)))
    for i in range(n):
        for j in range(4):
            a, b = i * 5 + j, (i + 1) * 5 + j
            f.append((a, b, b + 1, a + 1))
    k = len(v)
    for j, x in enumerate((-.8, -.4, 0, .4, .8)) if jag else ():
        v += [q + s_ * w1 * (x - .2), q + s_ * w1 * (x + .2), q + d / np.linalg.norm(d) * jag * (1.25 - .35 * abs(x)) + s_ * w1 * x]
        col += [(*rgb(c), a1 * .55), (*rgb(c), a1 * .55), (*rgb(WHITE), a1 * .9)]
        f.append((k + 3 * j, k + 3 * j + 1, k + 3 * j + 2))
    return Geo(v, f, col, 'fx', 180)


fx_bone('fx_cone', MOUTH, MOUTH + bd * .4)
q = MOUTH + bd * (RUN - 1.1)
m.add(wedge(MOUTH, q, .03, .62, AQUA, .60, .40, jag=.60), 'fx_cone')
m.add(wedge(MOUTH + V(0, 0, .05), q + V(0, 0, .10), .015, .22, SNOW, .85, .55, jag=.45), 'fx_cone')
for j in range(3):
    fx_bone(f'fx_streak{j}', MOUTH, MOUTH + bd * .4)
    for i in range(7):
        a = rad((i - 3) * 2.6 + (j - 1) * 1.1)
        d = unit(bd + CX * math.tan(a) + V(0, 0, .05 * ((i + j) % 3 - 1)))
        l0 = 1.0 + .55 * ((i * 2 + j) % 5)
        m.add(bolt(MOUTH + d * l0, d, .95, .045, WHITE, (AQUA, SNOW, TEAL)[(i + j) % 3]), f'fx_streak{j}')
FL = [(.02, .42), (.18, .52), (-.19, .60), (.12, .70), (-.08, .78)]
for j, (x, r) in enumerate(FL):
    fx_bone(f'fx_star{j}', MOUTH, MOUTH + V(0, 0, .3))
    g = flake(r, r * .125, WHITE, '#2f9fd0' if j % 2 else '#48b8dc', 'fx', .0)
    m.add(g.aim(MOUTH, (0, -1, 0), TOC).use('fx'), f'fx_star{j}')
    hx = lathe([(r * .20, 0), (0, .004)], 6).aim(MOUTH + V(0, 0, .02), TOC, (0, -1, 0)).paint(WHITE).use('fx')
    m.add(hx, f'fx_star{j}')
for j in range(2):                                          # stars that gather while it rears
    fx_bone(f'fx_call{j}', H + V(0, -.82, -.02), H + V(0, -.82, .2), 'head')
    m.add(flake((.42, .24)[j], (.045, .030)[j], WHITE, ('#48b8dc', '#ffb3b0')[j], 'fx', 0).aim(H + V(0, -.82, -.02), (0, 0, 1), unit(V(0, -.6, .8))).use('fx'), f'fx_call{j}')
TONES = ('#f4fdff', '#bdeefa', '#8adcf0', '#a9e8f8', '#dff8ff', '#72cbe6')
PATH = 6
for j in range(PATH):                                       # the ground freezes towards the target
    y0, y1 = -1.9 - j * .72, -1.9 - (j + 1) * .72 - .06
    w = .24 + .085 * j
    o = V(0, (y0 + y1) / 2, .012 + .001 * j)
    fx_bone(f'fx_ice{j}', V(0, y0, .01), V(0, y0, .3))
    pl = [(-w * .8, y0), (-w * 1.25, y0 - .30), (-w * .95, y1 - .12), (0, y1 - .24), (w * .95, y1 - .12), (w * 1.25, y0 - .30), (w * .8, y0), (0, y0 - .10)]
    v = [o] + [V(x, y, o[2]) for x, y in pl]
    m.add(Geo(v, [(0, i + 1, (i + 1) % 8 + 1) for i in range(8)], [(*rgb(SNOW), .95)] + [(*rgb(AQUA), .9)] * 8, 'fx', 180), f'fx_ice{j}')
    for sg in (1, -1):
        for dy, r, h_, le in ((-.12, .058, .34, .34), (-.42, .072, .46, .42)):
            m.add(shard(r * (1 + .07 * j), h_ * (1 + .10 * j), tones=TONES, foot=TEAL).aim(V(sg * w * 1.05, y0 + dy, 0), V(sg * le, -.30, 1), (sg, 0, 0)).use('fx'), f'fx_ice{j}')
B0 = V(0, -6.55, 0)
for j in range(3):
    fx_bone(f'fx_bloom{j}', B0, B0 + V(0, 0, .4))
for n_, rr, r_, h_, le, j in ((1, 0, .19, 1.55, 0, 0), (6, .26, .145, 1.18, .36, 0), (8, .54, .125, .92, .78, 1), (10, .82, .105, .66, 1.35, 2)):
    for i in range(n_):
        a = 2 * math.pi * (i + .5 * (j % 2)) / n_
        o = V(math.sin(a), -math.cos(a), 0)
        m.add(shard(r_, h_, tones=TONES, foot=TEAL).aim(B0 + o * rr, V(0, 0, 1) + o * le, o if n_ > 1 else (0, -1, 0)).use('fx'), f'fx_bloom{j}')
fx_bone('fx_ringa', B0 + V(0, 0, .03), B0 + V(0, 0, .3))
m.add(band_ring(B0 + V(0, 0, .03), 1.0, .20, TEAL, AQUA), 'fx_ringa')
fx_bone('fx_flash', B0 + V(0, 0, .5), B0 + V(0, 0, .8))
m.add(flake(1.35, .11, WHITE, AQUA, 'fx', 0).aim(B0 + V(0, 0, .5), (0, -1, 0), TOC).use('fx'), 'fx_flash')

# ---- attack: rears with the crest wide open, breathes a cone of frost
r1 = full({'hips': dict(loc=(0, .05, -.05), rot=(-7, 0, 0)), 'chest': (-7, 0, 0)}, (52, 84, 110, 78, 40), 0, (1.05, -.35, .78), still(V(.80, -.05, .60), V(-.02, .92, .38), [-20, 8, 36, 64, 92]), 1.1, 1.2)
r2 = full({'hips': dict(loc=(0, .15, -.04), rot=(-15, 0, 0)), 'chest': (-12, 0, 0)}, (74, 108, 132, 84, 34), 8, (1.12, -.12, 1.22), still(V(.74, .02, .67), V(-.05, .90, .42), [-24, 7, 38, 69, 100]), 1.62, 1.5)
r2['jaw'] = (8, 0, 0)
hold = full({'hips': dict(loc=(0, -.06, -.11), rot=(8, 0, 0)), 'chest': (5, 0, 0)}, (28, 38, 30, 11, -2), -11, (1.12, -.04, .74), still(V(.74, .38, .55), V(-.28, .90, .34), [-18, 7, 32, 57, 82]), 1.55, 1.5)
hold['jaw'] = (22, 0, 0)
back = full({'hips': dict(loc=(0, .03, -.05), rot=(1, 0, 0))}, *sway((-8, -8, -4, 0, 0), -8), (1.0, -.38, .34), still(U, W, [-15, 13, 41, 69, 97]), .8, 1.1)
HID = HIDDEN
keys = {11: r1, 22: r2, 27: r2, 32: fire, 36: hold, 48: hold, 62: back}
book = {}
for j, (a, b) in enumerate(((9, 0), (13, 60))):
    for f, k, z in ((a, HID, 0), (a + 5, .8, 60), (26, 1.05, 170), (29, .5, 210), (31, HID, 220)):
        book.setdefault(f, {})[f'fx_call{j}'] = dict(scale=k, rot=(0, 0, z * (1 if j else -1)))
show(book, 'fx_cone', (31, HID), (34, (1, .7, 1)), (37, 1), (45, 1), (49, (.45, 1, .45)), (51, HID))
for j in range(3):
    ks = []
    for f in range(31 + 2 * j, 46, 6):
        ks += [(f, HID), (f + 2, .8), (f + 5, 1.45), (f + 6, HID)]
    show(book, f'fx_streak{j}', *ks)
for j, (x, r) in enumerate(FL):                             # large snow stars ride the cone to the target
    f0 = 31 + 3 * j
    for f, t, k in ((f0, .02, HID), (f0 + 2, .22, .45), (f0 + 5, .60, .85), (f0 + 8, .95, 1.1), (f0 + 10, 1.0, HID)):
        p = bd * RUN * t + V(x * 2.6 * t, 0, .18 * math.sin(math.pi * t))
        book.setdefault(f, {})[f'fx_star{j}'] = dict(scale=k, loc=tuple(p), rot=(0, 0, (f - f0) * 14 * (1 if j % 2 else -1)))
for j in range(PATH):
    show(book, f'fx_ice{j}', (31 + j, HID), (34 + j, 1.12), (37 + j, 1), (56 + j, 1), (61 + j, HID))
for j in range(3):
    show(book, f'fx_bloom{j}', (36 + 2 * j, HID), (40 + 2 * j, 1.10), (43 + 2 * j, 1), (61 - j, 1), (66 - j, HID))
show(book, 'fx_ringa', (37, HID), (40, .8), (45, 1.6), (48, 1.85), (50, HID))
for f, k, z in ((36, HID, 0), (39, .8, 10), (42, 1.15, 24), (46, HID, 40)):
    book.setdefault(f, {})['fx_flash'] = dict(scale=k, rot=(0, 0, z))
m.clip('attack', 80, merge(keys, book), wave=[wag(7, 2)], hit=38)

# ---- defend: both wings close in front as a dome of stained glass
ELEV = [116, 88, 60, 32, 5]
HUBD = (.50, -.42, .46)


def dome(p, bend=(34, 42), out=.10):
    ds, ns = [], []
    for e in ELEV:
        f = V(0, -math.cos(rad(e)), math.sin(rad(e)))
        ds.append(unit(f + V(out, 0, 0)))
        ns.append(unit(V(1, 0, 0) - f * out))
    return aim_wing(p, ds, ns, bend)


low = {'hips': dict(loc=(0, .16, -.34), rot=(-4, 0, 0)), 'chest': (4, 0, 0)}
g1 = full({'hips': dict(loc=(0, .05, -.05), rot=(-6, 0, 0)), 'chest': (-5, 0, 0)}, (56, 88, 112, 74, 34), -4, (1.12, -.46, .70), still(V(.72, -.42, .56), V(.25, .85, .48), [-22, 6, 34, 62, 90]), 1.3, 1.3)
shut = full(low, (118, 168, 172, 34, -14), -20, HUBD, dome, .55, 1.4)
push = full({'hips': dict(loc=(0, .24, -.36), rot=(-5, 0, 0)), 'chest': (5, 0, 0)}, (120, 170, 174, 34, -16), -24, (HUBD[0], HUBD[1] + .08, HUBD[2]), lambda p: dome(p, (36, 44)), .5, 1.6)
hd = fk(shut, 'head')[1]
print('in the dome: nose', hd(H + V(0, -.47, -.05)).round(2), 'crest root', hd(CO).round(2), 'hub', fk(shut, 'hand.L')[1](O).round(2),
      'tips', [tuple(fk(shut, f's{i}2.L')[1](spar(i, 1.0)).round(2)) for i in range(NS)])
DO = V(0, HUBD[1], HUBD[2])
fx_bone('fx_seal', DO + V(0, -.80, .98), DO + V(0, -.80, 1.3))
sn = unit(V(0, -.55, .83))
m.add(flake(.52, .052, WHITE, AQUA, 'fx', 0).aim(DO + V(0, -.80, .98), unit(V(0, -.83, -.55)), sn).use('fx'), 'fx_seal')
fx_bone('fx_floor', V(0, -.2, .02), V(0, -.2, .3))
m.add(band_ring(V(0, -.2, .02), 1.0, .16, TEAL, AQUA), 'fx_floor')
for j in range(2):
    fx_bone(f'fx_hedge{j}', V(0, -.2, 0), V(0, -.2, .4))
for i in range(11):                                         # an even hedge of ice in front of the dome
    a = rad(-75 + 15 * i)
    o = V(math.sin(a), -math.cos(a), 0)
    m.add(shard(.085, .62 if i % 2 else .44, tones=TONES, foot=TEAL).aim(V(0, -.2, 0) + o * 1.62, V(0, 0, 1) + o * .45, o).use('fx'), f'fx_hedge{i % 2}')
keys = {8: g1, 16: shut, 24: shut, 27: push, 35: shut, 50: shut, 60: g1}
book = {}
for f, k, z in ((15, HID, 0), (18, 1.15, 20), (21, 1, 30), (26, 1, 45), (28, 1.5, 55), (32, 1, 70), (46, 1, 95), (50, HID, 105)):
    book.setdefault(f, {})['fx_seal'] = dict(scale=k, rot=(0, 0, 0))
show(book, 'fx_floor', (14, HID), (17, 1.0), (22, 1.75), (25, HID), (26, HID), (29, 1.2), (34, 1.95), (37, HID))
show(book, 'fx_hedge0', (15, HID), (19, 1.1), (22, 1), (47, 1), (52, HID))
show(book, 'fx_hedge1', (17, HID), (21, 1.1), (24, 1), (48, 1), (53, HID))
m.clip('defend', 72, merge(keys, book), wave=[wag(5, 1)], guard=(16, 50))

# ---- summon: a closed dome of stained glass on the ice; the wings burst open, the neck rises, the crest spreads, a cry
def sunk(pose, bone):
    """How far a foot is from its place in the stance: the kit pins feet where frame 0 has them, and this clip does not begin in the stance."""
    M = np.eye(4)
    for b in reversed(chain_(bone)):
        k = pose.get(b, {})
        k = k if isinstance(k, dict) else dict(rot=k)
        h = np.asarray(m.bones[b][0], float)
        S = np.eye(4); S[:3, :3] = np.array(Euler([math.radians(a) for a in k.get('rot', (0, 0, 0))]).to_matrix()) * k.get('scale', 1)
        S[:3, 3] = h + np.asarray(k.get('loc', (0, 0, 0)), float) - S[:3, :3] @ h
        M = M @ S
    h = np.asarray(m.bones[bone][0], float)
    return tuple(h - (M[:3, :3] @ h + M[:3, 3]))


chain_ = lambda b: [b, *chain_(m.bones[b][2])] if m.bones[b][2] else [b]
IDLE0 = {b: (0, 0, 6 * math.sin(-2 * math.pi * .09 * i)) for i, b in enumerate(tail)}         # the tail as idle begins
grand = full({'hips': dict(loc=(0, .08, .02), rot=(-13, 0, 0)), 'chest': (-11, 0, 0)}, (70, 100, 118, 80, 38), 6, (1.22, -.10, 1.30), still(V(.86, -.02, .52), V(-.05, .84, .54), [-26, 6, 38, 70, 102]), 1.62, 1.6)
grand['jaw'] = (26, 0, 0)
grand2 = full({'hips': dict(loc=(0, .06, .0), rot=(-11, 0, 0)), 'chest': (-9, 0, 0)}, (66, 96, 112, 74, 30), 2, (1.24, -.14, 1.22), still(V(.88, -.02, .47), V(-.05, .82, .56), [-26, 6, 38, 70, 102]), 1.7, 1.6)
grand2['jaw'] = (30, 0, 0)
crouch = full({'hips': dict(loc=(0, .16, -.40), rot=(-4, 0, 0)), 'chest': (6, 0, 0)}, (118, 168, 172, 34, -14), -22, (HUBD[0], HUBD[1] + .04, HUBD[2] - .03), dome, .5, 1.2)
closed = full({**low, 'hips': dict(loc=low['hips']['loc'])}, (118, 168, 172, 34, -14), -20, HUBD, dome, .55, 1.4)
keys = {0: closed, 12: closed, 18: crouch, 28: grand, 38: grand2, 42: grand2, 60: IDLE0}
book = {}
show(book, 'fx_floor', (4, HID), (8, .9), (16, 1.7), (19, HID), (21, HID), (24, 1.1), (31, 2.1), (34, HID))
show(book, 'fx_hedge0', (6, HID), (11, 1.1), (14, 1), (26, 1), (31, HID))
show(book, 'fx_hedge1', (9, HID), (14, 1.1), (17, 1), (28, 1), (33, HID))
show(book, 'fx_seal', (8, HID), (13, 1.1), (17, 1), (20, 1.7), (22, HID))
for j, a in enumerate((26, 29)):
    for f, k, z in ((a, HID, 0), (a + 4, .8, 50), (a + 10, 1.35, 110), (a + 13, HID, 140)):
        book.setdefault(f, {})[f'fx_call{j}'] = dict(scale=k, rot=(0, 0, z * (1 if j else -1)))
m.clip('summon', 60, merge(keys, book), ik={'foot' + sd: {f: sunk(closed, 'meta' + sd) for f in (0, 60)} for sd in ('.L', '.R')})

if __name__ == '__main__':
    m.finish(ao=.45, ao_tint='#a8607c', ao_dist=.35, card=dict(clip='attack', frame=25, yaw=40, pitch=16, zoom=1.22, shift=(-.08, -.035)))
