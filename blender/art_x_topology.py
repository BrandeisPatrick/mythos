"""Card pictures of the deck Topology with the dragons of the ladder (decks/line.py), and the shared Vault of Ages.
  /opt/blender-venv/bin/python blender/art.py field_topology [...] [draft=1 out=build/art]
Dark and calm: seen from above like the table, so that every loop can be counted; one light in mint, one idea in each."""
import math

import art_next  # noqa: F401  (loaded first, so that the pictures below win)
import art_spells  # noqa: F401
from art import *
import bmesh
import numpy as np
from art_again import cast
from art_fields import bare, shape, stand
from art_next import badge, halve, loop, netted, own, scene, turned_out
from art_signs import card_back, curve
from art_spells import hold
from art_ways import frame

V3 = Vector
CALM = dict(finish=.8, vignette=.42, contrast=1.06, bloom=.34)


def lit(at, k=1.0):
    """One soft key, a violet edge from behind, a breath of mint: the same light for all three, so that the loops stand out by their own shadow."""
    x, y, z = at
    lamp('AREA', (x - 3.2 * k, y - 4.2 * k, z + 5.2 * k), '#fff4ee', 4.6 * k * k, to=at, size=1.5 * k)
    for s, c, p in ((1, '#a78cff', 26), (-1, '#8f7cff', 18)): lamp('SPOT', (x + s * 4.2 * k, y + 4.4 * k, z + 3.8 * k), c, p * k * k, to=at, size=.5, angle=60)


@art
def field_topology():
    """Hallowed Ground: the hall itself, and in its middle Nodurath rests, the greatest knot, round the light that belongs to the place."""
    scene('topology', sky=.40, dark=.50); GRADE.update(CALM); camera((0, -10.6, 7.0), (0, 0, 1.75), lens=36, focus=(0, -.6, 1.6), f=9)
    h = cast('nodurath', 'idle', 0, face=0, size=1.0, glow=1.3); stand(h, 0, 0, 0)
    halo((0, 3.4, 2.2), 5.2, '#8f78f0', .45, 1.8); lit((0, 0, 1.4), 1.35); lamp('POINT', (0, -.2, 1.3), '#5dffd0', 1.6, size=.4)
    frame(.03, zoom=1.16)


@art
def way_topology():
    """Unbroken Line: one is untied. The two rings of Catenyx slide out of each other, the line opens, and where they were joined there is light."""
    scene('topology', sky=.24, dark=.30); GRADE.update(CALM); camera((0, -6.6, 5.6), (0, 0, .95), lens=36, focus=(0, -.3, 1.0), f=8)
    h = cast('catenyx', 'untie', 1.04, face=0, size=1.25, glow=1.4); stand(h, 0, 0, 0)
    halo((.05, .9, 1.0), 1.1, '#3dffc0', .7, 2.2); lit((0, 0, 1.0)); lamp('POINT', (0, -.3, 1.2), '#5dffd0', .8, size=.25)
    frame(.06, zoom=1.32)


@art
def sign_topology():
    """Loose Ends: two dragons with one loop each, side by side, close enough to be tied."""
    scene('topology', sky=.24, dark=.30); GRADE.update(CALM); camera((0, -6.6, 5.6), (0, 0, .95), lens=36, focus=(0, -.3, 1.0), f=8)
    for s, x, y in (('torulon', -1.16, .25), ('strophane', 1.16, -.15)): stand(cast(s, 'idle', 0, face=0, size=.92, tilt=(12, 0), glow=1.4), x, y, .25)
    lit((0, 0, 1.2))
    frame(.10, zoom=1.36)


def spun(T, up0):
    """Carries a direction along a line without turning it about the line."""
    U = [V3(up0)]
    for t in T: u = U[-1] - t * U[-1].dot(t); U.append(u.normalized())
    return U[1:]


def mat3(b, t, n): return Matrix((b, t, n)).transposed()


def wind(h, ring, normal, head, look, up=(0, 0, 1), bow=(1.0, .9), glide=0.0, thick=1.0, big=1.0):
    """Lays a dragon of the ladder along any closed line. ring: its points, the neck grows out of the first one; normal(point index 0..1): where its back looks;
    head, look: where the skull is and where it looks; bow: how far the neck holds its course at the skull and at the root."""
    hold(h); rig = h['rig']
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    bpy.context.view_layer.update(); I = rig.matrix_world.inverted(); R = {b.name: b.bone.matrix_local.copy() for b in rig.pose.bones}; at = lambda n: R[n].translation.copy()
    n = sum(1 for k in R if k[0] == 'a' and k[1:].isdigit()); P0 = [at(f'a{i}') for i in range(n)]; T0 = [(P0[(i + 1) % n] - P0[i - 1]).normalized() for i in range(n)]
    c = sum(P0, V3()) / n; E = sum(((P0[i] - c).cross(P0[(i + 1) % n] - c) for i in range(n)), V3()).normalized(); N0 = [(E - t * E.dot(t)).normalized() for t in T0]; F0 = [mat3(t.cross(m), t, m) for t, m in zip(T0, N0)]
    Q = np.array([list(p) for p in ring]); Q = np.vstack([Q, Q[:1]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); L = d[-1]; on = lambda s: V3([np.interp(s % L, d, Q[:, k]) for k in range(3)])
    M = I.to_3x3(); F1, P1 = [], []
    for i in range(n):
        s = L * i / n + glide; t = (on(s + .03) - on(s - .03)).normalized(); m = V3(normal(((s % L) / L))); m = (m - t * m.dot(t)).normalized(); P1.append(on(s)); F1.append(mat3(t.cross(m), t, m))

    def put(name, p, F, F_, z=1.0):
        A = (M @ F).normalized() @ Matrix.Diagonal((z, 1, z)) @ F_.transposed(); rig.pose.bones[name].matrix = Matrix.Translation(I @ p) @ A.to_4x4() @ Matrix.Translation(-at(name)) @ R[name]
    for i in range(n): put(f'a{i}', P1[i], F1[i], F0[i], thick)
    for q, i in (('E', 0), ('F', 1), ('Z', n - 1)): put('a' + q, P1[i], F1[i], F0[i], thick)
    # the neck: from the skull into the line
    k = sum(1 for q in R if q[0] == 'n' and q[1:].isdigit()); S0 = [at(f'n{i}') for i in range(k)]
    def frames(S, root, top):
        T = [(S[min(i + 1, k - 1)] - S[max(i - 1, 0)]).normalized() for i in range(k)]; U = spun(T[::-1], root)[::-1]; w = top - T[0] * top.dot(T[0]); w.normalize(); a = math.atan2(U[0].cross(w).dot(T[0]), U[0].dot(w))
        U = [Matrix.Rotation(a * (1 - i / (k - 1)), 3, T[i]) @ u for i, u in enumerate(U)]; return [mat3(t.cross(u), t, u) for t, u in zip(T, U)]
    G0 = frames(S0, N0[0], V3((0, 0, 1))); H, D = V3(head), -V3(look).normalized(); root = P1[0] + F1[0].col[1] * .40 * h['root'].scale[0]; t1 = F1[0].col[1]
    a, b = D * bow[0] * 3, t1 * bow[1] * 3; C = [(2 * q ** 3 - 3 * q ** 2 + 1) * H + (q ** 3 - 2 * q ** 2 + q) * a + (-2 * q ** 3 + 3 * q ** 2) * root + (q ** 3 - q ** 2) * b for q in map(float, np.linspace(0, 1, 200))]
    e = np.concatenate([[0], np.cumsum([(C[i + 1] - C[i]).length for i in range(199)])]); r0 = np.concatenate([[0], np.cumsum([(S0[i + 1] - S0[i]).length for i in range(k - 1)])]); S1 = [V3([np.interp(x / r0[-1] * e[-1], e, [c_[j] for c_ in C]) for j in range(3)]) for x in r0]
    G1 = frames(S1, F1[0].col[2].copy(), V3(up))
    for i in range(k): put(f'n{i}', S1[i], G1[i], G0[i], thick)
    A = (M @ G1[0]).normalized() @ G0[0].transposed(); rig.pose.bones['head'].matrix = Matrix.Translation(I @ S1[0]) @ (A * big).to_4x4() @ Matrix.Translation(-at('head')) @ R['head']
    bpy.context.view_layer.update(); return h


def one_ring(h):
    """Catenyx has two rings; here he comes with the one that carries his head."""
    for o in h['body']:
        G = {g.index for g in o.vertex_groups if g.name[0] == 'b' and (g.name[1:].isdigit() or g.name[1:] in ('E', 'F', 'Z'))}; b = bmesh.new(); b.from_mesh(o.data); lay = b.verts.layers.deform.active
        bmesh.ops.delete(b, geom=[v for v in b.verts if sum(w for g, w in v[lay].items() if g in G) > .5], context='VERTS'); b.to_mesh(o.data); b.free()
    return h


def pair(k, **a):
    """One of the two: k -1 is Torulon on the left, 1 is Catenyx on the right."""
    h = own(cast('torulon' if k < 0 else 'catenyx', 'idle', 0, glow=1.6)); return h if k < 0 else one_ring(h)


def dusk_light(at=(0, 0, 1.9), key=5.0):
    lamp('AREA', (-3.0, -5, 5.0), '#fff4ee', key, to=at, size=1.5)
    for s, c in ((1, '#a78cff'), (-1, '#8f7cff')): lamp('SPOT', (s * 4.2, 4.4, 4.6), c, 26, to=at, size=.5, angle=60)


def lit_line(P, normal=(0, -1, 0), off=.205, near=(0, 0, 1.7), power=3.2):
    """The seam of a ring, burning: strongest where the two meet."""
    n = len(P); V = V3(normal); Q = []
    for i in range(n + 1): t = (P[(i + 1) % n] - P[i - 1]).normalized(); m = (V - t * V.dot(t)).normalized(); Q.append(P[i % n] + m * off)
    bare(front(tube(Q, .021, shine('#c8fff0', power), 10))); bare(front(tube(Q, .05, shine('#3dffc0', power * .45, .45), 12)))


def deep_light(at=(0, 0, 1.75), mid=.55):
    halo(V3(at) + V3((0, 1.3, 0)), 2.7, '#2fe0a8', .42, 1.9); halo((0, 3.4, 2.4), 5.0, '#7a5cff', .5, 1.6); lamp('POINT', at, '#5dffd0', mid, size=.3); dusk_light(at, 3.4)


def void():
    """Where the knots live: no ground, only the dark, and far away the arcs of lines so great that nobody has ever seen the whole of one."""
    stage(None); backdrop('#1a1040', '#0b0820', '#150e36'); GRADE.update(finish=.8, vignette=.42, contrast=1.06, bloom=.36); m = solid('#3a2a78', .6, 0, '#2a1c66', .55); eye = V3((0, -7.6, 2.5))
    for c, r, tip, turn, w in (((-6.5, 17, -1.0), 8.5, 74, 24, .55), ((7.5, 22, 7.0), 9.0, 96, -30, .60), ((1.0, 34, 3.0), 13, 84, 8, .5)):
        R = Euler((math.radians(tip), 0, math.radians(turn))).to_matrix(); P = [V3(c) + R @ V3((r * math.cos(a), r * math.sin(a), 1.4 * math.sin(3 * a))) for a in np.linspace(0, TAU, 200)]
        tube(P, w, m, 24); bare(tube([p + (eye - p).normalized() * w * 1.03 for p in P], .05, shine('#3dffc0', .22), 8))


@art
def make_topology():
    """Tie: two dragons, two lines, laid through each other four times, over, under, over, under, until they are one knot; out of its top the two heads pass each other, and the light runs along both."""
    void(); camera((0, -7.6, 2.5), (0, 0, 1.93), lens=47, focus=(0, -.6, 1.8), f=8); frame(.045)
    for s in (-1, 1):
        P = []; c, d = math.cos(math.radians(45)), s * math.sin(math.radians(45))
        for i in range(260):
            a = math.radians(90) + s * TAU * i / 260; e = .72; x, z = .60 * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), 1.46 * math.copysign(abs(math.sin(a)) ** e, math.sin(a)); P.append(V3((x * c + z * d, -.27 * math.sin(2 * a), z * c - x * d + 1.42)))
        lit_line(P); wind(pair(s), P, lambda u: (0, -1, 0), (-s * .66, -.34 - .30 * s, 3.26), (-s * 1, -.42, -.06), bow=(.6, .85), big=2.05 if s < 0 else 1.85, thick=1.35)
    deep_light((0, 0, 1.42))


@art
def draw():
    """Vault of Ages: the round vault in the floor stands open, and out of its light two cards rise, one beside the other. Nothing else."""
    stage(None); backdrop('#0a0a18', '#1d1838', '#141130'); GRADE.update(bloom=.42, vignette=.4)
    camera((0, -5.6, 1.75), (0, 0, 1.75), lens=36, focus=(0, -.2, 1.9), f=7)
    stone, gold = solid('#2a2740', .7), solid('#d9a748', .24, 1)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -.02)); bpy.context.object.data.materials.append(stone); age(stone, next(q for q in stone.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), 1.2)
    at = V3((0, .2, 0))
    for r, w, m in ((1.72, .13, gold), (2.02, .05, gold), (1.42, .04, gold)): tube([at + V3((r * math.cos(a), r * math.sin(a), .03)) for a in np.linspace(0, TAU, 140)], w, m, 16)
    for k in range(24):
        a = TAU * k / 24; e = V3((math.cos(a), math.sin(a), 0)); tube([at + e * 1.80 + V3((0, 0, .06)), at + e * 1.98 + V3((0, 0, .06))], .035, gold, 8)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.40, depth=.02, location=at + V3((0, 0, .03))); bpy.context.object.data.materials.append(shine('#ffd58a', 7))
    for s in (-1, 1): card_back(V3((s * .80, -.35 - .12 * s, 2.12 + .10 * s)), 2.15, (84, s * 13, s * -10))
    halo((0, 1.1, 1.2), 3.4, '#ffb84d', 1.3, 2.2)
    sweep([(0, .7, .1), (0, .8, 1.8), (0, .9, 4.2)], [2.3, 2.0, 1.2], '#ffc060', 2.6, '#fff2cc', seed=2, alpha=.8)
    lamp('POINT', (0, .1, .35), '#ffc870', 9, size=.6); lamp('AREA', (-3.4, -5, 3.6), '#dfe4ff', 6.5, to=(0, 0, 2), size=2); lamp('AREA', (3.4, -5, 3.0), '#ffe6c0', 4.5, to=(0, 0, 2), size=2)
    [lamp('SPOT', (s * 2.6, 3.2, 4.4), '#ffcf80', 24, to=(s * .7, -.2, 2.1), size=.3, angle=45) for s in (-1, 1)]
    sparks(26, (-1.2, -.3, .4), (1.2, .8, 3.8), '#ffd890', .010, 8, 3, (0, 0, 1), .12, 3, near=2)
    frame(.05)
