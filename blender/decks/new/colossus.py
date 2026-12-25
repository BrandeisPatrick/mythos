"""Stills for the deck idea "colossus": one titan, too big for the table. Weathered pale stone, deep emerald light in joints and cracks.
Our own invention: the head is three plates that do not quite close, and the gap between them is the gaze; the family sign is a broken stone ring.
  /opt/blender-venv/bin/python blender/decks/new/colossus.py small|medium|ace|entrance [--draft-look]
small: its hand, up on its fingertips like a beast.  medium: its mask, light bursting through the gap.  ace: the titan from the waist up.
entrance: a hand, the second hand and the ring, then all of it (needs the models of small and ace in build/new: run those first)."""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.join(HERE, '..', '..', '..'); OUT = os.path.join(ROOT_, 'build', 'new')
sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '..', '..')]
from egypt import *
from forge import Monster

LIGHT, DEEP = '#2dff9c', '#00663f'
S0, S1, S2, S3 = '#4f4a42', '#958c7a', '#c2b8a2', '#ddd4c0'


def weather(t, v, ends=None, crack=1.0, seed=3, edge=None):
    """Pale stone that has stood outside for ages: stains, chipped light edges; a few cracks let the light out.
    ends: 0..1, how near a joint is; edge: metres to the next hewn edge."""
    n1, n2 = t.noise(1.5, seed, 4), t.noise(.13, seed + 5, 3)
    t.paint(t.ramp(np.clip(v + .50 * (n1 - .5) + .16 * (n2 - .5), 0, 1), [(0, S0), (.36, S1), (.70, S2), (1, S3)]))
    t.shade(.45, smoothstep(t.noise(.60, seed + 9, 4, stretch=(1, 1, .22)), .55, .80) * (t.n[:, 2] < .55), '#45523f')      # rain has run down here
    pit = smoothstep(t.noise(.055, seed + 11, 2), .76, .86); t.shade(.40, pit, '#3d382f'); t.raise_(-.010, pit); t.raise_(.012, n2 - .5)
    if edge is not None:
        c = smoothstep(edge + .035 * (n2 - .5), .030, .004); t.light(.42, c, '#fff6e6'); t.raise_(-.016, c * n2)
    if crack:
        d = np.abs(t.noise(1.75, seed + 21, 4) - .5); w = smoothstep(t.noise(2.1, seed + 31, 2), .52, .66) * crack
        t.shade(.8, smoothstep(d, .026, .007) * w, '#08261a'); t.paint('#2ee796', smoothstep(d, .0080, .0025) * w); t.raise_(-.034, smoothstep(d, .016, .003) * w)
    if ends is not None:
        t.paint('#0d7a4a', ends * .60); t.paint('#34f0a0', smoothstep(ends, .80, 1.) * .80)
    return t.shade(.6, t.hollow, '#15241c')


def rock(R, seed=1, p=3.0, cuts=4, n=0, taper=1.0, rough=0, deep=(.86, .97)):
    """A hewn block: a box cut by true flat strokes (all edges and corners off, a few strokes more), narrow light edges.
    R: half sizes; taper: how wide the far end (+z) is. Local coordinates stay in t.x t.y t.z, .edge(t) tells the way to the next edge."""
    import bmesh
    g = np.random.RandomState(seed); R = np.asarray(R, float); PL = []
    for ax in range(3):
        for sg in (1, -1):
            q = g.normal(size=3) * .07; q[ax] = sg; q /= np.linalg.norm(q); PL.append((q, .97))
    for a, b in ((0, 1), (0, 2), (1, 2)):
        for x in (1, -1):
            for y in (1, -1):
                q = g.normal(size=3) * .10; q[a], q[b] = x * g.uniform(.75, 1.25), y * g.uniform(.75, 1.25); h = np.abs(q).sum(); q0 = np.linalg.norm(q); PL.append((q / q0, h / q0 * g.uniform(.80, .90)))
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                q = A(x, y, z) * g.uniform(.7, 1.3, 3); q0 = np.linalg.norm(q); PL.append((q / q0, np.abs(q).sum() / q0 * g.uniform(.70, .80)))
    for _ in range(cuts):
        q = g.normal(size=3); q0 = np.linalg.norm(q); PL.append((q / q0, np.abs(q).sum() / q0 * g.uniform(.66, .78)))
    b = bmesh.new(); bmesh.ops.create_cube(b, size=2.2)
    for q, c in PL:
        e = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=Vector(q * c), plane_no=Vector(q), clear_outer=True)
        ed = [x for x in e['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
        if ed:
            bmesh.ops.contextual_create(b, geom=ed)
    bmesh.ops.remove_doubles(b, verts=b.verts[:], dist=.02); bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
    bmesh.ops.triangulate(b, faces=b.faces[:]); bmesh.ops.subdivide_edges(b, edges=[e for e in b.edges if e.calc_length() > .5], cuts=1); bmesh.ops.triangulate(b, faces=b.faces[:])
    b.verts.ensure_lookup_table(); V = np.array([v.co for v in b.verts]); F = [tuple(v.index for v in f.verts) for f in b.faces]; b.free()
    o = Geo(V * R, F, None, 'stone', 12); k = 1 + (taper - 1) * (V[:, 2:3] + 1) / 2; o.v[:, :2] *= k; N_, C_ = np.array([q for q, _ in PL]), np.array([c for _, c in PL])

    def edge(t):
        d = (C_[None] - (np.stack([t.x, t.y, t.z], 1) / R) @ N_.T) / np.linalg.norm(N_ / R, axis=1)[None]; return np.partition(d, 1, axis=1)[:, 1]
    o.edge = edge; return o.surface('smooth')


class Titan:
    """Collects stones and light for one still. Every part goes to a bone, so that the entrance can move them."""
    def __init__(s, m, bone='root', T=None): s.m, s.bone, s.T, s.k = m, bone, T or (lambda P: np.asarray(P, float)), 0

    def put(s, g, art=None, v=.62, crack=1., ends=None):
        s.k += 1; k = s.k; g.v = s.T(g.v)
        if np.sum(np.einsum('ij,ij->i', g.normals(), g.v - g.v.mean(0))) < 0:
            g.f = [q[::-1] for q in g.f]

        edge = getattr(g, 'edge', None)

        def paint(t):
            weather(t, v + .20 * t.n[:, 2], ends(t) if ends else None, crack, 3 + k * 7, edge(t) if edge else None)
            if art:
                art(t)
        s.m.add(g.brush(paint).tile('stone', plain=True), s.bone)

    def seg(s, a, b, w, d=None, seed=1, fill=.90, up=(0, -1, 0), p=3.0, joint=(1, 1), taper=1.0, **kw):
        """One long stone from joint to joint; it glows where it nears them. joint: how strongly at a and at b."""
        a, b = A(*a), A(*b); h = np.linalg.norm(b - a) / 2 * fill; g = rock((w, d or w, h), seed, taper=taper); g.aim((a + b) / 2, b - a, up)
        s.put(g, ends=lambda t: np.maximum(joint[0] * smoothstep(-t.z, h * .97 - .16, h * .97), joint[1] * smoothstep(t.z, h * .97 - .16, h * .97)), **kw)

    def glow(s, at, r, col='#0b9258'):
        g = ball(r if np.ndim(r) else (r, r, r), 18, 12).move(*at); g.v = s.T(g.v); s.m.add(g.paint(col).use('glow:' + LIGHT), s.bone)

    def rod(s, pts, r, col='#0b9258'):
        g = tube([A(*p) for p in pts], r, 10, 4, sharp=180); g.v = s.T(g.v); s.m.add(g.paint(col).use('glow:' + LIGHT), s.bone)

    def knee(s, q, j, r):
        """The light in one joint: a short core that ends inside both stones."""
        a = A(*q[j]); d1 = unit(A(*q[j + 1]) - a); d0 = unit(a - A(*q[j - 1])) if j else d1
        for d, sg in ((d0, -1), (d1, 1)):
            s.rod([a - d * sg * r * .25, a + d * sg * r * 1.1], r)

    def ring(s, C, X, Y, R, w, d, gaps, seed=1, tips=None):
        """The family sign: a ring of a few great curved stones with a piece missing. X, Y: its plane; gaps: list of (from, to) in degrees that stand."""
        C, X, Y = A(*C), unit(X), unit(Y); Z = np.cross(X, Y); rnd_ = np.random.RandomState(seed); tips = tips or [(1, 1)] * len(gaps)
        for j, (a0, a1) in enumerate(gaps):
            a = np.radians(np.linspace(a0, a1, max(int((a1 - a0) / 7), 5))); sec = [(-1, -.75), (-1, .75), (-.72, 1), (.72, 1), (1, .72), (1, -.72), (.72, -1), (-.72, -1)]; V = []
            for i, q in enumerate(a):
                e = min(i, len(a) - 1 - i); k = .90 if e == 0 else 1.; k = k * np.interp(i / (len(a) - 1), [0, .5, 1], [tips[j][0], 1, tips[j][1]]); dr = X * cos(q) + Y * sin(q); jit = 1 + .035 * rnd_.normal()
                V += [C + dr * (R + w * x * k * jit) + Z * (d * y * k) + (np.cross(Z, dr) * .10 * w * rnd_.normal() if e == 0 else 0) for x, y in sec]
            m_ = len(sec); F = [(i * m_ + k, i * m_ + (k + 1) % m_, (i + 1) * m_ + (k + 1) % m_, (i + 1) * m_ + k) for i in range(len(a) - 1) for k in range(m_)] + [tuple(range(m_))[::-1], tuple((len(a) - 1) * m_ + k for k in range(m_))]
            g = Geo(np.array(V), F, None, 'stone', 18).surface('smooth'); L = R * (a[-1] - a[0]); g.p0 = np.array([(x * w, y * d, R * (q - a[0])) for q in a for x, y in sec])
            cen = np.repeat([C + (X * cos(q) + Y * sin(q)) * R for q in a], m_, 0)
            if np.sum(np.einsum('ij,ij->i', g.normals(), g.v - cen)) < 0:
                g.f = [q[::-1] for q in g.f]
            s.k += 1; k_ = s.k; g.v = s.T(g.v)

            def paint(t, L=L, k_=k_):
                weather(t, .62 + .2 * t.n[:, 2], np.maximum(smoothstep(t.z, .09, 0), smoothstep(t.z, L - .09, L)), .8, 3 + 7 * k_, np.minimum(np.abs(np.abs(t.x) - .86 * w), np.abs(np.abs(t.y) - .88 * d)))
                l = t.soft(.022 * w / .2 - np.abs(np.abs(t.x) - .45 * w)) * t.soft(np.minimum(t.z, L - t.z) - .14); t.shade(.8, l, '#1c2a22'); t.raise_(-.022, l)       # two grooves, turned as on a wheel
            s.m.add(g.brush(paint).tile('stone', plain=True), s.bone)


def carve_ring(R, w=.045, axis=2):
    """The sign cut into a stone, seen along one local axis: a ring with a gap, filled with light."""
    def art(t):
        x, y, z = [(t.y, t.z, t.x), (t.x, t.z, t.y), (t.x, t.y, t.z)][axis]; r = np.hypot(x, y); a = np.degrees(np.arctan2(x, y)); on = t.soft(w / 2 - np.abs(r - R)) * (np.abs(a - 38) > 24) * (np.abs(t.n @ np.eye(3)[2]) > -1)
        t.shade(.8, t.soft(w * 1.1 - np.abs(r - R), .03) * (np.abs(a - 38) > 20), '#0b2a1c'); t.paint('#2ee796', on); t.raise_(-.040, on)
    return art


def frame(at, face=0., size=1., tilt=0., flip=1):
    """Places what is built around the origin (front towards -y): turn, size, place."""
    M = np.array(Euler([math.radians(tilt), 0, math.radians(face)], 'XYZ').to_matrix())
    return lambda P: (np.asarray(P, float) * A(flip, 1, 1) * size) @ M.T + A(*at)


def hand(m, bone='root', T=None, pose='crawl', wrist=True):
    """The hand of the titan. crawl: up on its fingertips, the forefinger already reaching out; fist: knuckles on the ground."""
    h = Titan(m, bone, T)
    if pose == 'crawl':
        g = rock((.98, .92, .40), 4, 3.4, 9); g.rot(-9, 0, 0).move(0, .42, 2.02); h.put(g, carve_ring(.50, .06), v=.70)
        h.glow((0, -.36, 1.92), (.80, .34, .20)); h.glow((0, 1.30, 1.90), (.60, .30, .24))
        roots = [(-.80, -.42, 2.02), (-.28, -.56, 2.12), (.27, -.54, 2.12), (.80, -.32, 2.00)]
        ways = [[(-1.22, -1.02, 2.48), (-1.52, -1.52, 1.30), (-1.56, -1.70, .02)], [(-.42, -1.45, 2.95), (-.50, -2.45, 2.62), (-.52, -3.15, 1.86)], [(.42, -1.32, 2.66), (.62, -1.98, 1.42), (.66, -2.18, .02)], [(1.20, -.86, 2.42), (1.56, -1.32, 1.26), (1.64, -1.46, .02)]]
        for i, (r, w) in enumerate(zip(roots, ways)):
            q = [r] + w; th = (.30, .33, .33, .29)[i]; [h.knee(q, j, th * .54) for j in (0, 1, 2)]
            for j, k in enumerate((1.06, .98, .92)):
                h.seg(q[j], q[j + 1], th * k * 1.04, th * k, 10 * i + j + 5, (.86, .90, .97)[j], crack=.7, joint=(1, 1 if j < 2 else 0), taper=(1, .90, .34)[j])
        tq = [(.86, .78, 1.80), (1.62, .72, 1.72), (2.06, .18, 1.02), (2.12, -.10, .02)]; [h.knee(tq, j, .20) for j in (0, 1, 2)]
        for j, k in enumerate((1.05, .98, .92)):
            h.seg(tq[j], tq[j + 1], .35 * k, .33 * k, 61 + j, (.86, .90, .97)[j], crack=.7, joint=(1, 1 if j < 2 else 0), taper=(1, .90, .36)[j])
        if wrist:                                                           # the arm is broken off; what is left lights the back of it
            g = rock((.72, .54, .62), 31, taper=.86); g.rot(-74, 0, 0).move(0, 1.92, 1.98); h.put(g, ends=lambda t: smoothstep(np.abs(t.z), .40, .62))
            h.ring((0, 1.86, 1.98), (1, 0, 0), (0, .22, 1), 1.06, .17, .30, [(-58, 40), (50, 168), (178, 262)], 5, [(.25, 1), (1, 1), (1, .25)]); h.glow((0, 2.40, 2.06), (.46, .22, .34))
    else:
        g = rock((.98, .74, .70), 4, 3.6, 9); g.move(0, .10, 1.20); h.put(g, carve_ring(.40, .07), v=.70); h.glow((0, -.46, 1.0), (.88, .30, .46))
        for i, x in enumerate((-.75, -.25, .25, .75)):
            z = (.06, .0, .0, .08)[i]; h.seg((x, -.62, 1.62 - z), (x * 1.03, -.96, .82), .262, .31, 20 + i, .97, p=3.6, crack=.6); h.seg((x * 1.03, -.98, .86), (x, -.70, .0), .258, .35, 30 + i, .97, p=3.6, crack=.6)
        h.seg((1.02, .10, .92), (.98, -.98, .74), .27, .27, 44, .92, p=3.2); h.seg((1.02, -1.14, .74), (.18, -1.36, .62), .24, .24, 45, .92, up=(0, 0, 1), p=3.0); h.glow((0, -.74, .84), (.92, .26, .10))
    return h


def mask(m, bone='root', T=None, ring=True, gap=.075):
    """The head: a brow and two cheeks of thick stone round one light. They do not quite close: a slanting gap on either side is the gaze."""
    h = Titan(m, bone, T); wid = lambda v: np.interp(v, [0, .16, .40, .58, .74, .90, 1], [.05, .36, .78, .96, .90, .62, .24])
    place_ = lambda x, v: A(x, -.78 + .95 * (abs(x) / 1.02) ** 1.7 + .55 * (v - .55) ** 2 - .10 * np.exp(-((v - .60) / .10) ** 2), -1.62 + 3.05 * v)
    eye = lambda x: .455 + .135 * np.clip(abs(x) / .90, 0, 1)               # the line of the gap rises outwards

    def plate_of(rows, thick=.30, back=0.):
        P = np.array([[place_(x, v) for x, v in r] for r in rows]) + A(0, back, 0); U = np.array([[(x, 1.0 * v * 3.05) for x, v in r] for r in rows]); g = sheet(P, U, thick); g.sharp = 9; g.mat = 'stone'; return g
    nu, nv = 7, 4
    brow = [[(x_ * wid(v), v) for v in [eye(x_ * .9) + gap * .55 + (1 - eye(x_ * .9) - gap * .55) * k for k in np.linspace(0, 1, nv)]] for x_ in np.linspace(-1, 1, nu)]

    def lines(t):
        r = np.abs(t.x); z = t.z / 3.05; k = t.soft(.040 - r * 1.0) * (z > .62); t.shade(.75, k, '#1c2a22'); t.raise_(-.045, k)
        for o in (.30, .44):
            d = np.abs(z - eye(t.x) - .06 - o * .45 - .05 * (1 - r)); g_ = t.soft(.020 - d * 3.05) * t.soft(.72 - r); t.shade(.7, g_, '#1c2a22'); t.raise_(-.030, g_)
    edge_ = lambda t: smoothstep(np.abs(t.z / 3.05 - eye(t.x)), .085, .035)
    h.put(plate_of(brow, .36), lines, v=.70, crack=.7, ends=edge_)
    for sx in (1, -1):
        ch = [[(sx * (gap * .32 + (wid(v) - gap * .32) * u_), v) for v in [(eye(u_ * .9) - gap * .55) * k for k in np.linspace(.0, 1, nv)]] for u_ in np.linspace(0, 1, 4)]

        def cheek(t):
            r = np.abs(t.x); z = t.z / 3.05; d = np.abs(r - .20 - .42 * z); g_ = t.soft(.018 - d) * t.soft(z - .10) * t.soft(eye(t.x) - .07 - z); t.shade(.7, g_, '#1c2a22'); t.raise_(-.028, g_)
        h.put(plate_of(ch, .32, .13), cheek, v=.66, crack=.7, ends=lambda t: np.maximum(edge_(t), smoothstep(np.abs(t.x), .10, .03) * .8))
    h.glow((0, .10, .06), (.62, .40, .92), '#0b8a52')
    for sx in (1, -1):                                                      # the light stands directly behind the gap
        h.rod([(sx * .05, -.56, -.21), (sx * .45, -.36, -.04), (sx * .84, .08, .17)], [.055, .070, .03], '#8dffca')
    if ring:
        h.ring((0, .42, .62), (1, 0, 0), (0, .16, 1), 1.52, .24, .22, [(-46, 62), (70, 88), (100, 226)], 8, [(.12, 1), (1, 1), (1, .12)])
    return h


def start(name, bones=()):
    m = Monster('colossus_' + name, 'colossus ' + name, deck='Egypt', role='boss', attribute='EARTH', type='Rock', level=8, atk=0, defense=0, accent=LIGHT, range='melee', lore='')
    m.bone('root', (0, 0, 0), (0, 0, .5))
    for b in bones:
        m.bone(b, (0, 0, 0), (0, 0, .5), 'root')
    m.stance({}); return m


def still(m, name, clips=None, **card):
    from PIL import Image
    look = '--draft-look' in sys.argv; m.clip('idle', 30, {0: {}, 30: {}}, loop=True)
    for n, p in (clips or {}).items():
        m.clip(n, 30, {0: {}, 10: p, 20: p})
    m.finish(card=dict(clip='idle', frame=0, **card), out=OUT, texture=2048 if look else 3072, ao=.55, ao_tint='#17322a')
    im = Image.open(os.path.join(OUT, m.slug + '_art.png')); a = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox(); im = im.crop(a)
    k = 900 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); im.save(os.path.join(OUT if look else HERE, f'colossus_{name}.webp'), quality=88); print('DONE', name, im.size, a)


def small():
    m = start('small'); hand(m); still(m, 'small', yaw=40, pitch=4, zoom=1.12)


def medium():
    m = start('medium'); T = frame((0, 0, 2.6), 0, 1.25, 8); h = mask(m, T=T)
    m.bone('beam', (0, 0, 2.6), (0, 0, 3.1), 'root')
    for sx in (1, -1):
        for k, (al, w) in enumerate(((.62, 1.0),)):
            a, b = A(sx * .05, -.78, -.20), A(sx * .88, .0, .17); d = A(sx * .16, -1, -.26) * 2.7; q = (a + b) / 2; a, b = q + (a - q) * w, q + (b - q) * w; n_ = 12; V, C = [], []
            for i in range(n_):
                u = i / (n_ - 1)
                for e in (a, b):
                    V.append(e + (e - q) * u * .55 + d * u); C.append((*rgb('#5dffb8')[:3], al * (1 - u) ** 1.3))
            g = Geo(T(np.array(V)), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n_ - 1)], np.array(C), 'fx', 180); m.add(g, 'beam')
    still(m, 'medium', yaw=33, pitch=-8, zoom=1.0)


def ace():
    m = start('ace', ('body', 'head', 'armL', 'armR')); b = Titan(m, 'body')
    # ---- waist and belly: three broad stones, each wider than the one below
    for i, (z, w, d, h_) in enumerate(((.10, 1.02, .82, .50), (1.02, 1.12, .88, .46))):
        g = rock((w, d, h_), 3 + i, 3.4, 9); g.move(0, .30 - .06 * i, z); b.put(g, ends=lambda t, h_=h_: smoothstep(np.abs(t.z), h_ * .6, h_)); b.glow((0, .28, z + .50), (w * .80, d * .80, .24))
    # ---- the chest: two plates that stand open round the heart
    b.glow((0, -.32, 2.50), (.58, .50, .86), '#14b06c')
    for sx in (1, -1):
        g = rock((1.02, .62, 1.05), 12 + (sx > 0), 3.4, 9); g.rot(-10, 0, sx * -20).move(sx * 1.24, -.42, 2.62); b.put(g, v=.70, ends=lambda t, sx=sx: smoothstep(-sx * t.x, .66, .98))
        g = rock((.62, .50, .52), 22 + (sx > 0), 3.0, 8); g.rot(0, sx * 14, sx * -24).move(sx * .88, -.40, 1.42); b.put(g, crack=.6)
        g = rock((.92, .66, 1.05), 32 + (sx > 0), 3.2, 8); g.rot(10, 0, sx * 16).move(sx * .95, .72, 3.05); b.put(g, v=.52)
        # shoulder: the largest stone of all, with the sign on it
        g = rock((1.22, 1.12, 1.02), 41 + (sx > 0), 2.7, 11, 15); g.rot(0, sx * 18, 0).move(sx * 2.92, .10, 3.55); b.put(g, v=.72, ends=lambda t: smoothstep(-t.z, .62, 1.02) * .8)
        b.glow((sx * 2.05, .05, 3.10), (.42, .50, .50)); b.glow((sx * 3.12, -.18, 2.55), .56)
        b.seg((sx * 3.10, -.10, 2.72), (sx * 3.45, -.95, 1.62), .66, .62, 51 + (sx > 0), .92, p=3.0)
    b.seg((0, -.15, 3.35), (0, -.50, 3.95), .52, .50, 60, .9); b.glow((0, -.30, 3.45), (.70, .50, .40))
    # ---- fore-arms too big for him, fists on the ground
    for sx, bn in ((1, 'armL'), (-1, 'armR')):
        r = Titan(m, bn); w = A(sx * 2.62, -2.72, 1.72); e = A(sx * 3.52, -1.10, 1.95); r.glow(e, .58)
        r.seg(e + A(0, 0, .12), w + (w - e) * -.02, .98, .92, 71 + (sx > 0), .94, up=(0, 0, 1), p=2.9, v=.70, art=carve_ring(.46, .075, 1)); r.glow(w + A(0, -.06, -.08), .62)
        d = unit(w - e); r.ring(e * .30 + w * .70, np.cross(d, UP), np.cross(np.cross(d, UP), d), 1.18, .15, .30, [(-70, 20), (38, 138), (160, 262)] if sx > 0 else [(-40, 70), (92, 196), (214, 300)], 6)
        hand(m, bn, frame((sx * 2.42, -3.22, 0), sx * 8, 1.16, 0, sx), 'fist')
    mask(m, 'head', frame((0, -1.30, 4.45), 0, 1.02, 14))
    # ---- the ground he has broken: a few great slabs that lean away from his waist
    for i, (a, l) in enumerate(((205, .9), (243, .62), (292, .66), (333, .95), (15, 1.1), (165, 1.1))):
        q = math.radians(a); g = rock((.66, .24, .95 * l), 90 + i, taper=.45); g.rot(-30, 0, a + 90).move(1.75 * cos(q), .35 + 1.50 * sin(q), .28); b.put(g, v=.46, crack=0)
    down = lambda z, **k: dict(loc=(0, 0, z), **k)
    still(m, 'ace', {'attack': {'body': down(-3.6), 'head': down(-3.35), 'armL': down(0), 'armR': down(0)}}, yaw=24, pitch=-7, zoom=1.12)


def entrance():
    """Three steps, one low camera, dark calm ground."""
    from PIL import Image
    import art as K
    import art_fields as Q
    import art_signs as Y
    from battle import stone as rough_, setup
    look = '--draft-look' in sys.argv; w_, h_ = (268, 320) if look else (536, 640); shots = []
    for i in range(3):
        K.stage(None, sky=.55); K.backdrop('#33483f', '#070b10', '#141d20'); K.GRADE.update(vignette=.25, bloom=.42, sat=1.05, contrast=1.05)
        K.camera((-2.6, -11.3, .75), (0, 0, (2.55, 2.75, 3.1)[i]), lens=(42, 36, 36)[i], focus=(0, -2, 2.5), f=14)
        real = K.ROOT; tmp = os.path.join(OUT, 'as'); K.ROOT = tmp
        for s_ in ('small', 'ace'):
            d = os.path.join(tmp, 'assets', 'monsters', 'colossus_' + s_); os.makedirs(d, exist_ok=True); l = os.path.join(d, f'colossus_{s_}.glb')
            if not os.path.exists(l):
                os.symlink(os.path.abspath(os.path.join(OUT, f'colossus_{s_}.glb')), l)
        if i == 0:
            K.hero('colossus_small', 'idle', 0, at=(.35, .6, -.25), face=-30, size=1.42, glow=1.5, wear=.4)
        else:
            K.hero('colossus_ace', 'attack' if i == 1 else 'idle', .5 if i == 1 else 0, at=(0, .8, 0), face=-6, size=1.0, glow=1.5, wear=.4)
        K.ROOT = real
        hole = [(0, 1.8, 1.0), (0, .6, 2.5), (0, .6, 2.5)][i]; f = lambda X, Y_: .05 * Q.bumps(X, Y_, .6, 3) + .22 * np.clip((Y_ - 6) / 8, 0, 1) * Q.bumps(X, Y_, .2, 5)
        Q.terrain(f, rough_('slab', '#4a4f4a', '#23292a', .9, .5, .3, cracks=.5), (-24, 24), (-14, 30), 240)
        r = hole[2]; K.halo((hole[0], hole[1] + 1.6, .6), r * 2.0, LIGHT, (.75, .95, .55)[i], 2.2)
        K.lamp('POINT', (hole[0], hole[1] - .2, .5), '#38ff9f', (4, 9, 4)[i], size=1.0); K.lamp('POINT', (0, -3.4, (1.2, 1.6, 2.6)[i]), '#38ff9f', (.6, 1.2, 1.4)[i], size=1.2)
        Y.key((-8, -10, 9), '#dfe8ff', (14, 14, 20)[i], (0, 0, 2.6), 4); K.lamp('SPOT', (6, 9, 11), '#7dffc0', 75, to=(0, 0, 2.6), size=1.0, angle=60); Y.key((9, -8, 3), '#ffe2bd', 5, (0, 0, 2), 4)
        if i:                                                               # broken slabs round the hole
            Y.stones(16, (0, .6, .15), 3.4 if i == 1 else 2.6, .34, '#4a4f4a', 4 + i, .10)
        setup(24 if look else 80); sc = bpy.context.scene; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 32; sc.view_settings.view_transform, sc.view_settings.exposure = 'Standard', 0
        x = sc.render; x.image_settings.file_format, x.image_settings.color_depth = 'OPEN_EXR', '16'; x.resolution_x, x.resolution_y = w_, h_; x.film_transparent = False; p = os.path.join(OUT, f'step{i}.exr'); x.filepath = p
        bpy.ops.render.render(write_still=True); shots.append(K.develop(p, w_)); os.remove(p)
    W, H = (800, 320) if look else (1600, 640); o = Image.new('RGB', (W, H), '#070b10'); g = W // 267
    for i, im in enumerate(shots):
        wd = (W - 2 * g) // 3; im = im.convert('RGB').resize((round(H * w_ / h_), H), Image.LANCZOS); c = (im.width - wd) // 2; o.paste(im.crop((c, 0, c + wd, H)), (i * (wd + g), 0))
    o.save(os.path.join(OUT if look else HERE, 'colossus_entrance.webp'), quality=88); print('DONE entrance', o.size)


if __name__ == '__main__':
    import bpy
    for a_ in [x for x in sys.argv[1:] if not x.startswith('-')]:
        {'small': small, 'medium': medium, 'ace': ace, 'entrance': entrance}[a_]()
