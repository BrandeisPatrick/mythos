"""The Candy deck's own pictures with its new monsters: cakes that are only cakes, and two whole creatures of caramel and chocolate.
Dark and calm, one warm light. The big model files must be built first: blender/monsters/{cupalier,torteron,confectra,crostaceus,vargrim}.py --nocard
  /opt/blender-venv/bin/python blender/art.py field_candy sign_candy way_candy [draft=1 out=build/art]"""
import math

import bmesh
from art import *
from art import GRADE, TAU  # noqa: F401
import art_egypt_norse as N_
import art_fields as F
import art_signs as S
import art_ways as W
from ground import Geo

V3 = Vector


def actor(slug, clip, t, x, y, z=0.0, **k): return F.stand(N_.plain_(hero(slug, clip, t, **k)), x, y, z)


def glaze(color='#1c0a0c', z=0.0, k=.05, x=(-24, 24), y=(-7, 30)):
    """The ground of the deck: poured chocolate, dark, wet, with slow folds; it mirrors every light."""
    m = solid(color, .13); nt, N, L = nodes(m); p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); p.inputs['Coat Weight'].default_value = .6
    return F.terrain(lambda X, Y: z + k * (np.sin(X * .9 + .8 * np.sin(Y * .7)) * .5 + np.sin(Y * 1.3 + 1.2 * np.sin(X * .5)) * .5) + k * .5 * F.bumps(X, Y, .5, 3), m, x, y, 260)


@art
def field_candy():
    """Hallowed Ground: night over the chocolate lake. The cake palace has all its windows lit, and behind it the dragon of the house opens his wings of glass."""
    stage(None, sky=1.0); backdrop('#d88c88', '#231a44', '#7c4668')
    camera((.55, -4.9, .62), (.02, 0, 1.92), lens=36, focus=(0, -.5, 1.5), f=7, roll=-2); W.frame(.03)
    d = actor('torteron', 'summon', 1.12, .1, 5.4, -.3, face=-10, size=1.42, glow=.42, dark=.55)
    actor('cupalier', 'idle', 0, 0, .3, -.09, face=4, size=1.0, glow=1.7)
    glaze()
    lamp('POINT', (.18, -.75, .50), '#ffa040', .45, size=.3); lamp('SPOT', (0, 9.5, 5.5), '#ff8a90', 34, to=(0, 5, 3.4), size=1, angle=80)
    S.key((-3.6, -3.6, 4.6), '#ffd8c0', 1.6, (0, .3, 2.0), 1.6); S.key((3.8, -1.0, 4.0), '#8a9cff', 2.2, (0, .4, 2.2), 1.6); S.key((0, .5, 7.5), '#ffc0c8', 2.4, (0, 5, 3), 2)
    sparks(26, (-2.4, -1.5, .4), (2.4, 2, 4.4), '#ffb860', .010, 4, 1, (0, 0, 1), .4, 3); GRADE.update(vignette=.34, sat=1.08, bloom=.42)


def crown(at, r=.62, melt=1.0, tilt=(0, 0), seed=6):
    """A great king's crown of soft gold: a band, tall points that bend over and run down. Returns the places of the points."""
    M = Matrix.Translation(V3(at)) @ Euler((math.radians(tilt[0]), math.radians(tilt[1]), 0)).to_matrix().to_4x4(); P = lambda *q: M @ V3(q)
    gold = solid('#e8a02c', .16, .9, '#ff8a10', .10); g = np.random.RandomState(seed); tops = []
    for z, w in ((0, .085), (.13, .06), (.30, .07)):
        tube([P(r * (1 + .05 * z) * math.cos(a), r * (1 + .05 * z) * math.sin(a), z + melt * (.035 * math.sin(2 * a + 1) + .02 * math.sin(5 * a))) for a in np.linspace(0, TAU, 80)], w, gold, 14)
    b = Geo(); A = np.linspace(0, TAU, 81); b.grid(np.stack([np.array([list(P(r * math.cos(a), r * math.sin(a), z + melt * .03 * math.sin(2 * a + 1))) for a in A]) for z in np.linspace(0, .30, 5)])); F.geo(b, gold)
    red = solid('#b80c30', .05, 0, '#ff1840', .5)
    for k in range(9):
        a = TAU * k / 9 - math.pi / 2; o = np.array((math.cos(a), math.sin(a), 0)); s = np.array((-o[1], o[0], 0)); up = .98 if k % 2 == 0 else .60; b_ = melt * (.25, .75, .5, 1.0, .35, .85, .45, 1.0, .6)[k]
        q = S.curve([o * r + (0, 0, .28), o * r * 1.06 + (0, 0, .28 + up * .5), o * (r * 1.14 + .20 * b_) + s * .22 * b_ + (0, 0, .28 + up * (1 - .12 * b_)), o * (r * 1.2 + .42 * b_) + s * .36 * b_ + (0, 0, .28 + up * (1 - .85 * b_))], 26)
        tube([P(*x) for x in q], [.115 * (1 - u) ** .7 + .018 for u in np.linspace(0, 1, len(q))], gold, 14)
        e = P(*q[-1]); W.syrup([(e - V3((0, 0, .16 * b_ * i)), .055 - .006 * i + (.03 if i == 3 else 0)) for i in range(4)], gold, .03); tops.append(e)
        c = P(*(o * (r + .06) + (0, 0, .15)));
        if k % 2 == 0: bpy.ops.mesh.primitive_uv_sphere_add(radius=.075, location=c); bpy.context.object.data.materials.append(red); bpy.ops.object.shade_smooth()
    for k in range(13):
        a = g.uniform(0, TAU); L_ = g.uniform(.25, .85) * melt; o = np.array((math.cos(a), math.sin(a), 0)) * (r + .05)
        W.syrup([(P(*(o + (0, 0, -L_ * u))), .085 - .035 * math.sin(math.pi * u) + (.035 if u > .92 else 0)) for u in np.linspace(0, 1, 10)], gold, .035)
    return tops


@art
def sign_candy():
    """Melting Crown: the cobra queen of caramel spits, and the crown of the other side bends, sinks and runs down its stone."""
    stage(None, sky=1.0); backdrop('#cc8484', '#231a44', '#74426a')
    camera((.35, -5.6, 1.25), (.05, 0, 1.98), lens=34, focus=(.1, -.3, 1.9), f=7, roll=4); W.frame(.04)
    h = actor('confectra', 'idle', 0, -.62, 1.5, -1.05, face=30, size=1.06, glow=.7)
    top = V3((.92, -1.0, .42)); g_ = Geo(); g_.lathe([(1.0, -2.0), (.98, -.05), (.92, .02), (.80, .05), (.02, .05)], (top.x, top.y, top.z - .10), 40); F.geo(g_, solid('#3a2c34', .7), True, 40)
    crown(top, .46, 1.0, (8, -7)); gold = solid('#e8a02c', .16, .9, '#ff8a10', .10); r = np.random.RandomState(8)
    W.syrup([(top + V3(((.42 + .30 * u) * math.cos(a), (.42 + .30 * u) * math.sin(a), -.02)), .15) for a in np.linspace(0, TAU, 26) for u in (.2, .8)], gold, .04)                                  # what has run down already
    for a in (-2.6, -2.0, -1.45, -.9, -.45): L_ = r.uniform(.3, .75); W.syrup([(top + V3((.95 * math.cos(a), .95 * math.sin(a), -.04 - L_ * u)), .10 - .03 * math.sin(math.pi * u) + (.03 if u > .9 else 0)) for u in np.linspace(0, 1, 9)], gold, .035)
    e, f_ = S.joint(h, 'head'), S.joint(h, 'jaw'); b = h['rig'].pose.bones['head']; w_ = h['rig'].matrix_world; d = (w_ @ b.tail - w_ @ b.head).normalized(); mo = e + d * .72 + V3((0, -.02, -.34)); print('head', e, d, mo)
    hot = W.amber('#ffc848', '#d05008', 1.5); q = S.curve([mo - d * .30, mo, mo.lerp(top, .45) + V3((.10, 0, .42)), top + V3((-.02, 0, .95)), top + V3((0, 0, .15))], 48)
    W.syrup([(V3(p), .075 + .055 * (i / 48) + .02 * math.sin(i * .8)) for i, p in enumerate(q)] + [(top + V3((r.uniform(-.32, .32), r.uniform(-.32, .32), .16 + r.uniform(-.05, .06))), r.uniform(.14, .20)) for _ in range(20)], hot, .035)
    glaze(z=-1.05)
    lamp('POINT', top + V3((-.05, -.15, .75)), '#ff9a30', .8, size=.3); S.key((-3.4, -4.4, 4.0), '#ffe8d4', 3.4, (-.3, 1.0, 2.6), 1.6); S.key((3.2, -4.6, 1.6), '#ffe0b0', 1.6, tuple(top), 1.4); S.key((4.0, 0, 4), '#8a9cff', 2.4, (0, 1.5, 2.4), 1.6); lamp('SPOT', (-.8, 6.5, 6.5), '#ffb8a0', 26, to=(-.2, 1.6, 2.6), size=.5, angle=56)
    sparks(18, (-.2, -1.8, .8), (1.8, -.3, 2.6), '#ffc060', .010, 5, 2, (.3, 0, 1), .5, 3); GRADE.update(vignette=.30, sat=1.08, bloom=.36)


def without(h, lo, hi):
    """Takes small loose things off a figure: every separate piece whose longest side lies between lo and hi (in the figure's own metres)."""
    for o in h['body']:
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); seen, bad = set(), []
        for v in b.verts:
            if v in seen: continue
            part, st = [], [v]; seen.add(v)
            while st:
                q = st.pop(); part.append(q)
                for e in q.link_edges:
                    w = e.other_vert(q)
                    if w not in seen: seen.add(w); st.append(w)
            if lo < max(max(q.co[i] for q in part) - min(q.co[i] for q in part) for i in range(3)) < hi: bad += part
        bmesh.ops.delete(b, geom=bad, context='VERTS'); b.to_mesh(o.data); b.free(); print('without', len(bad))
    bpy.context.view_layer.update(); return h


@art
def way_candy():
    """Honeyed Chains: the wolf of the north has leapt at the rose window; hot caramel holds jaw, paws and chest, and does not let go."""
    stage(None, sky=1.0); backdrop('#cc8484', '#231a44', '#74426a')
    camera((-.05, -5.6, 1.15), (.05, 0, 1.52), lens=40, focus=(0, -.5, 1.5), f=7, roll=-5); W.frame(.04)
    c = actor('crostaceus', 'defend', .6, -1.02, .1, -.01, face=34, size=.98, glow=.9); without(c, .10, .135)
    h = actor('vargrim', 'attack', 1.15, .98, -.05, .08, face=-46, size=1.16, glow=.3, tilt=(-20, 0))
    names = [b.name for b in h['rig'].pose.bones if not b.name.startswith('fx')]; print('wolf', box_of(h), names, [(n, tuple(round(v, 2) for v in S.joint(h, n))) for n in names if any(k in n for k in ('head', 'jaw', 'paw', 'foot', 'hand', 'front', 'neck', 'chest'))])
    hot = W.amber('#ff9420', '#7a2602', .42); g = np.random.RandomState(4); R_ = c['root'].matrix_world; q0 = S.joint(c, 'disc'); print('disc', q0)
    M = Matrix.Translation(q0) @ Euler((0, 0, math.radians(34 + 0))).to_matrix().to_4x4(); rim = lambda a, k=1.0: M @ V3((1.0 * k * math.cos(a), -.42, 1.0 * k * math.sin(a)))
    ends = [S.joint(h, 'jaw') + V3((-.02, -.06, -.16)), S.joint(h, 'fc.L') + V3((0, -.06, 0)), S.joint(h, 'fc.R') + V3((0, -.06, 0)), S.joint(h, 'neck1') + V3((-.12, -.20, -.10))]; print('ends', ends)
    for e, a, sag, w, n_ in zip(ends, (.95, -.15, -.75, .45), (.10, .10, .12, .12), (.12, .15, .15, .14), (5, 12, 12, 10)):
        s_ = rim(a); W.thread(s_, e, sag, w * 1.3, hot, .40); z_ = .7 if n_ == 5 else 1
        W.syrup([(e + V3((g.uniform(-.13, .13), g.uniform(-.10, .04), g.uniform(-.13, .10))) * z_, g.uniform(.09, .15) * z_) for _ in range(n_)] + [(s_ + V3((g.uniform(-.12, .10), g.uniform(-.06, .06), g.uniform(-.14, .14))), g.uniform(.10, .17)) for _ in range(9)] + [(s_ + V3((0, 0, -.10 * i)), .09 - .01 * i + (.03 if i == 4 else 0)) for i in range(5)], hot, .035)
    glaze(z=0)
    S.key((-3.4, -4.4, 3.8), '#ffe8d4', 1.8, (-.9, 0, 1.6), 1.6); S.key((3.6, -4.2, 3.4), '#dce8ff', 4, (1.0, -.1, 1.6), 1.6); lamp('SPOT', (1.0, 5.5, 5.6), '#ffc8b0', 26, to=(.4, .3, 1.8), size=.4, angle=56); lamp('POINT', (.1, -.9, 1.5), '#ff9a30', .35, size=.3)
    GRADE.update(vignette=.30, sat=1.08, bloom=.34)
