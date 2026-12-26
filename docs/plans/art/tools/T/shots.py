"""The shots: who stands where, seen from where, lit from where. Units as in the game (a small monster about 2 high, a boss 3 to 6), x right, y away, z up; face 0 looks at us.
light: directions as the camera sees them (x right, y up, z towards us)."""
SHOTS = {}
def shot(name, who, eye, look, lens=24, roll=0, key=(-.6, .8, .5), rim=(.8, .5, -.7), deed=(), ar=2 / 3, w=960, shift=(0, 0), fit=None, extra=None, marks=None, **more):
    SHOTS[name] = dict(who=[dict(zip(('slug', 'clip', 't', 'face'), q)) if isinstance(q, tuple) else q for q in who], cam=dict(eye=eye, look=look, lens=lens, roll=roll, shift=shift, fit=fit), light=dict(key=key, rim=rim, deed=list(deed)), ar=ar, w=w, extra=extra, marks=marks or {}, **more)
# ---- the nine pictures (the letters are other tries)
def blocks(L, col='#f1ece6', kind='stone', seed=1):
    """Broken stone that flies: (place, size, long) ... each the hull of a handful of points, so it has facets like a real break and gets the light and the line of the figure."""
    def put(kit, S):
        import numpy as np, bpy, bmesh; from mathutils import Euler, Vector
        g = np.random.RandomState(seed); m = kit.solid(col); m.name = kind + ':x'
        for p, s, l in L:
            R = np.array(Euler(g.uniform(0, 6.28, 3)).to_matrix()); q = g.normal(size=(15, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; q = np.sign(q) * np.abs(q) ** .7 * g.uniform(.8, 1.1, (15, 1)) * (l, 1, .85) * s
            b = bmesh.new(); [b.verts.new(Vector(p) + Vector(R @ v)) for v in q]; bmesh.ops.convex_hull(b, input=b.verts); [b.verts.remove(v) for v in list(b.verts) if not v.link_faces]
            bmesh.ops.dissolve_limit(b, angle_limit=.30, verts=b.verts, edges=b.edges); bmesh.ops.recalc_face_normals(b, faces=b.faces); d = bpy.data.meshes.new('block'); b.to_mesh(d); b.free(); d.materials.append(m); kit.link(bpy.data.objects.new('block', d))
    return put
shot('cindermaw', [('cindermaw', 'attack', .95, 30)], (.9, -5.6, 1.0), (.4, -1, 2.6), 20, 20, fit=(.385, .44, 1.0), deed=[dict(bone=('cindermaw', 'jaw'), off=(1.1, -1.4, -.9), power=4.5)], key=(-.5, .9, .35), rim=(.9, .2, -.5))
shot('megalorn', [('megalorn', 'attack', .55, 37)], (1.4, -4.4, .5), (0, -.4, 2.5), 22, -38, fit=(.462, .45, .97), key=(.15, .80, .60), rim=(-.8, .1, -.6))
shot('dravenna', [('dravenna', 'attack', 1.05, 4)], (-.25, -5.0, 1.7), (0, 0, 1.6), 24, 16, fit=(.485, .59, 1.17), key=(-.6, .8, .45), rim=(.8, .3, -.55))
shot('dravenna_b', [('dravenna', 'attack', 1.05, 6)], (.0, -6.0, 1.3), (0, 0, 1.6), 24, -12, fit=(.42, .47, 1.0))
shot('dravenna_c', [('dravenna', 'attack', .8, 4)], (-.5, -4.2, 1.1), (0, 0, 1.75), 24, 16, fit=(.46, .47, 1.0))
shot('fluxara', [('fluxara', 'idle', .5, 26)], (.9, -2.35, 3.15), (0, -.1, 1.2), 26, 24, fit=(.5, .42, .98), key=(-.5, .75, .6), rim=(.8, .3, -.6))
shot('cuculore', [dict(slug='cuculore', clip='attack', t=1.35, face=26, bend={'head': dict(by=(-.15, .30, .06))})], (1.05, -4.4, .6), (.4, -.6, 1.5), 20, 56, fit=(.40, .42, .94), key=(.6, .75, .5), rim=(-.7, .4, -.6))
shot('cuculore_b', [dict(slug='cuculore', clip='attack', t=1.35, face=26)], (1.05, -4.4, .6), (.4, -.6, 1.5), 20, 56, fit=(.40, .42, .94), key=(.6, .75, .5), rim=(-.7, .4, -.6))
shot('trileon', [('trileon', 'attack', .76, 32)], (.4, -3.6, .45), (.1, -.5, 1.55), 20, 14, fit=(.40, .45, .92), key=(-.4, .85, .5), rim=(.9, .2, -.5),
    extra=blocks([((-1.5, .6, 2.6), .26, 1.6), ((-1.2, 1.4, .2), .26, 1.2), ((-.3, 1.2, 2.95), .20, 1.4), ((1.1, 1.8, 2.9), .26, 1.5), ((-1.45, -.7, .25), .17, 1.3), ((-.55, -1.7, -.02), .16, 1.5), ((-.95, -1.2, 2.25), .11, 1.4), ((1.7, .5, .1), .17, 1.3), ((.45, .9, -.25), .15, 1.2)], seed=4))
S = dict(ar=7 / 8, w=1050)
shot('smite', [('regnath', 'attack', .51, 32)], (1.3, -5.2, 2.2), (0, 0, 2.2), 24, -14, fit=(.40, .60, .95), deed=[dict(at=(2.6, -1.9, 4.6), power=16)], key=(-.9, .3, .35), rim=(-.8, .3, -.5), **S,
    extra=blocks([((-1.6, .2, .3), .26, 1.2), ((-2.2, 1.2, 1.2), .24, 1.3), ((-1.3, -1.2, .1), .16, 1.4), ((1.9, .2, .5), .24, 1.3), ((2.6, 1.0, 1.6), .20, 1.2), ((1.5, -1.0, .15), .17, 1.5), ((2.3, -.8, 1.3), .10, 1.4), ((-1.9, -.6, 1.7), .10, 1.3), ((.5, -1.6, .1), .11, 1.4)], '#8a7f9a', seed=7))
def mirror(kit, S):
    """The mirror: a ring of dark metal, a pane, stones that hold it."""
    import math; from mathutils import Vector
    at, turn = Vector((2.35, .9, 2.35)), math.radians(-38); u, n = Vector((math.cos(turn), math.sin(turn), 0)), Vector((-math.sin(turn), math.cos(turn), 0)); up = Vector((0, 0, 1)); R = 2.35
    ring = lambda r, d=0, k=96: [at + (u * math.cos(a) + up * math.sin(a)) * r - n * d for a in (math.tau * i / k for i in range(k + 1))]
    g, d, p = kit.solid('#c9a45a', .3, .9), kit.solid('#4a3468', .3, .9), kit.solid('#7a2a9a'); g.name, d.name, p.name = 'metal:a', 'metal:b', 'flat:c'
    kit.tube(ring(R * 1.06), .17, d, 20); kit.tube(ring(R * .985, .10), .05, g, 12); kit.tube(ring(R * 1.13, .10), .045, g, 12)
    for i in range(12): a = math.tau * i / 12; c = at + (u * math.cos(a) + up * math.sin(a)) * R * 1.06 - n * .16; kit.tube([c - (u * math.cos(a) + up * math.sin(a)) * .15, c + (u * math.cos(a) + up * math.sin(a)) * .15], [.075, .075], g, 10)
    q = ring(R, .0); kit.mesh([at] + q, [(0, i + 1, i + 2) for i in range(len(q) - 1)], p, False, 'pane'); S['marks'] = dict(at=at, u=at + u * R, up=at + up * R)
two = lambda at, f, tl, to, g, tl2, t=.85, t2=.49, z=1.45: [dict(slug='vargrim', clip='attack', t=t, face=f, at=at, tilt=(tl, 0)), dict(slug='vargrim', clip='attack', t=t2, face=g, at=to, size=z, tilt=(tl2, 0), **{'as': 'twin'})]
shot('mirror', two((-2.7, -1.2, -1.3), 98, -20, (2.6, 1.0, 1.5), -46, 30, z=1.8), (-.2, -7.6, 1.0), (.6, 0, 2.0), 35, -10, extra=mirror, deed=[dict(at=(.2, -.9, 1.8), power=7)], **S)
W = dict(ar=16 / 9, w=1600)
shot('wide_fish', [('megalorn', 'attack', .62, 50)], (1.6, -4.4, 2.6), (-1.4, 0, 2.6), 24, -6, fit=(.635, .46, .60), key=(.3, .85, .45), rim=(-.8, .1, -.6), **W)
shot('wyrm', [('cindermaw', 'summon', .94, 6)], (.6, -9, .4), (0, 0, 2.6), 24, 0, fit=(.5, .5, .72))

# ---- a monster outside the nine, made with the short way (pictures.py row(...))
shot('vargrim', [('vargrim', 'attack', .49, 30)], (.7, -3.4, .35), (0, -.4, 1.1), 20, 16, fit=(.46, .44, .96), key=(-.5, .8, .5), rim=(.8, .3, -.55))
