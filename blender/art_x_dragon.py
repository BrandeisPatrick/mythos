"""The home ground of Dragon with the Kaivorn of December 25. sign_dragon (Dravenna) and way_dragon (Cindermaw) show monsters that are still current and stay as they are.
    /opt/blender-venv/bin/python blender/art.py field_dragon [draft=1 out=build/art]"""
import math

from art import *
from art import GRADE
import bmesh
import numpy as np
from art_fields import bare, bumps, stand, terrain
from art_next import own, scene
from art_spells import hold, stone_
from art_ways import frame
from art_x_hero import cast

V3 = Vector


def storm(h, cols=('#0c2850', '#4f93cc', '#e8f6ff'), rim='#e8f8ff', power=.74):
    """A body made of cloud with lightning in it: its own drawing stays, in one colour from night blue to white, with a bright edge."""
    own(h)
    for m in {s.material for o in h['body'] for s in o.material_slots if s.material}:
        nt, N, L = nodes(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); t = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB'), None)
        bw, r, e, lw, x, q = (N('ShaderNode' + k) for k in ('RGBToBW', 'ValToRGB', 'Emission', 'LayerWeight', 'Mix', 'Math'))
        if t: L(t.outputs[0], bw.inputs[0]); L(bw.outputs[0], r.inputs[0])
        else: r.inputs[0].default_value = .6
        el = r.color_ramp.elements; el[0].position, el[0].color = .02, rgb(cols[0]); el[1].position, el[1].color = .70, rgb(cols[2]); k = el.new(.22); k.color = rgb(cols[1])
        lw.inputs[0].default_value = .5; q.operation = 'POWER'; L(lw.outputs['Facing'], q.inputs[0]); q.inputs[1].default_value = 3.2
        x.data_type = 'RGBA'; L(q.outputs[0], x.inputs[0]); L(r.outputs[0], x.inputs[6]); x.inputs[7].default_value = rgb(rim); L(x.outputs[2], e.inputs[0]); e.inputs[1].default_value = power; L(e.outputs[0], out.inputs[0])
    for o in h['body']: bare(o)
    return h


@art
def field_dragon():
    """Hallowed Ground: Kaivorn has come down with the rain; over the red mountain the storm cloud winds itself into the great dragon that sent him."""
    scene('dragon', sky=.62, dark=.62); GRADE.update(finish=.55, vignette=.36, contrast=1.05, bloom=.30)
    camera((-.35, -8.6, .85), (.25, 0, 3.05), lens=28, focus=(-1.2, -4.3, 1.6), f=9, roll=-2)
    h = cast('kaivorn', 'idle', .3, face=20, size=1.0, glow=1.0); stand(h, -1.02, -4.3, .02)
    b = cast('shenlao', 'attack', .7, face=-26, size=4.25, glow=1.0); storm(b); stand(b, 3.0, 19, 3.0)
    lamp('AREA', (-3.6, -8.2, 4.2), '#e4f0ff', 6, to=(-1.0, -4.3, 1.5), size=1.6)                   # his face and coat
    lamp('SPOT', (1.8, -1.2, 5.0), '#a8dcff', 30, to=(-1.0, -4.3, 1.6), size=.4, angle=46)            # an edge of cold light from the dragon
    lamp('AREA', (-10, 6, 18), '#d8ecff', 120, to=(3, 19, 10), size=3); lamp('AREA', (13, 12, 1), '#ff5a34', 60, to=(3, 19, 7), size=4)
    frame(.05)


def unarmed(h):
    """Takes lance and shield out of the hands: every loose part that belongs to a hand or a forearm alone and is longer than a hand."""
    for o in h['body']:
        me = o.data = o.data.copy(); P = np.array([o.matrix_world @ v.co for v in me.vertices]); key = {}; idx = [key.setdefault(tuple(np.round(p, 4)), len(key)) for p in P]; par = list(range(len(key)))
        def f(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for e in me.edges:
            a, b = f(idx[e.vertices[0]]), f(idx[e.vertices[1]])
            if a != b: par[a] = b
        comp = np.array([f(i) for i in idx]); G = {g.index: g.name for g in o.vertex_groups}; dom = np.array([G[max(v.groups, key=lambda w: w.weight).group] if v.groups else '' for v in me.vertices]); kill = np.zeros(len(P), bool)
        for c in set(comp):
            q = comp == c; own_ = set(dom[q])
            if len(own_) == 1 and next(iter(own_))[:4] in ('hand', 'fore', 'nock') and np.ptp(P[q], axis=0).max() > .26 and not (next(iter(own_))[:4] == 'hand' and np.ptp(P[q], axis=0).max() < .30): kill |= q
        b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(i)] for i in np.nonzero(kill)[0]], context='VERTS'); b.to_mesh(me); b.free()
    return h


def where(h, bone, rest):
    """Where a point of the body at rest is now, if it hangs on this bone."""
    b = h['rig'].pose.bones[bone]; bpy.context.view_layer.update(); return h['rig'].matrix_world @ b.matrix @ b.bone.matrix_local.inverted() @ V3(rest)


def swing(h, bone, d, tip):
    """Turns a bone in the world so that the way from its root to `tip` (a child, or a point at rest) looks along d."""
    rig = h['rig']; b = rig.pose.bones[bone]; W = rig.matrix_world; a = (W @ b.matrix).translation; e = (W @ rig.pose.bones[tip].matrix).translation if isinstance(tip, str) else where(h, bone, tip)
    R = (e - a).rotation_difference(V3(d)).to_matrix().to_4x4(); b.matrix = W.inverted() @ Matrix.Translation(a) @ R @ Matrix.Translation(-a) @ W @ b.matrix; bpy.context.view_layer.update()


def reach(h, side, to, pole=(0, 0, -1), over=.10):
    """An arm to a place, its elbow towards pole; the hand ends `over` metres before it."""
    B = h['rig'].pose.bones; W = h['rig'].matrix_world; p = [(W @ B[f'{n}.{side}'].matrix).translation for n in ('upper', 'fore', 'hand')]; l1, l2 = (p[1] - p[0]).length, (p[2] - p[1]).length; v = V3(to) - p[0]; l = min(v.length - over, (l1 + l2) * .995); u = v.normalized()
    c = (l1 * l1 + l * l - l2 * l2) / (2 * l1 * l); q = V3(pole); q = (q - u * q.dot(u)).normalized(); elbow = p[0] + u * l1 * c + q * l1 * math.sqrt(max(0, 1 - c * c)); swing(h, 'upper.' + side, elbow - p[0], 'fore.' + side); swing(h, 'fore.' + side, p[0] + u * l - elbow, 'hand.' + side)


def turnb(h, bone, axis, deg):
    rig = h['rig']; b = rig.pose.bones[bone]; W = rig.matrix_world; a = (W @ b.matrix).translation; b.matrix = W.inverted() @ Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, V3(axis)) @ Matrix.Translation(-a) @ W @ b.matrix; bpy.context.view_layer.update()


BROW = (0, -1.80, 3.93)                                          # Cindermaw at rest: the place between his eyes


def one_light(at, r):
    """One round light behind both: brightest in its middle, golden, soft at its edge."""
    o = halo(at, r * 1.06, '#ffffff', 1.0, 1.0); nt, N, L = nodes(o.data.materials[0]); e = next(n for n in nt.nodes if n.type == 'EMISSION'); mr = next(n for n in nt.nodes if n.type == 'MAP_RANGE')
    c, a = N('ShaderNodeValToRGB'), N('ShaderNodeValToRGB'); L(mr.outputs[0], c.inputs[0]); L(mr.outputs[0], a.inputs[0]); q = c.color_ramp.elements; q[0].position, q[0].color, q[1].position, q[1].color = .0, rgb('#f0701c'), 1.0, rgb('#fff2c8'); k = q.new(.45); k.color = rgb('#ffb648')
    q = a.color_ramp.elements; q[0].position, q[0].color, q[1].position, q[1].color = .02, (0, 0, 0, 1), .10, (.62, .62, .62, 1); k = q.new(1.0); k.color = (.95, .95, .95, 1); L(c.outputs[0], e.inputs[0]); L(a.outputs[0], e.inputs[1]); return o


def bow_down(size=.95):
    """Rider and dragon, brow to brow."""
    r = unarmed(hold(cast('dravenna', 'idle', .3, face=90, size=1.12, glow=.6))); meet = V3((-.30, 0, 2.62))
    turnb(r, 'spine', (0, 1, 0), 10); turnb(r, 'head', (0, 1, 0), 12); brow = (spot_of(r, 'eye.L') + spot_of(r, 'eye.R')) / 2 + V3((.10, 0, .06)); r['root'].location += meet - V3((.12, 0, 0)) - brow; bpy.context.view_layer.update()
    d = hold(cast('cindermaw', 'idle', .3, face=-90, size=size, glow=.9))
    for n, a in (('neck1', -6), ('neck2', -10), ('neck3', -16), ('neck4', -22), ('head', -26)): turnb(d, n, (0, 1, 0), a)
    turnb(d, 'jaw', (0, 1, 0), 8); d['root'].location += meet + V3((.10, 0, 0)) - where(d, 'head', BROW); bpy.context.view_layer.update()
    reach(r, 'R', where(d, 'head', (.24, -2.05, 3.80)), (-.3, -.3, -1), .12); swing(r, 'upper.L', (-.35, .1, -1), 'fore.L'); swing(r, 'fore.L', (.15, .1, -1), 'hand.L'); return r, d, meet


def ridge(y, low, high, color, seed, wide=16, power=1.0):
    """A line of mountains far away: one flat tone, paler the farther it is."""
    X = np.linspace(-wide, wide, 260); q = bumps(X, X * 0, .22, seed, 5); q = (q - q.min()) / np.ptp(q); H = low + (high - low) * (.35 + .65 * (np.abs(X) / wide) ** .7) * q; n = len(X)
    return bare(mesh([(x, y, -12) for x in X] + [(x, y, h) for x, h in zip(X, H)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], shine(color, power), False, 'ridge'))


@art
def make_dragon():
    """Bond: on a ledge high over the mountains the great dragon bows his head, the rider leans the helmet against it, a hand on his brow; between them it grows light, and it is one light for both."""
    stage(None); backdrop('#34161c', '#120c1a', '#241420'); GRADE.update(finish=.6, vignette=.36, contrast=1.05, bloom=.34); camera((-.60, -6.0, 2.10), (-.32, 0, 2.55), lens=54, focus=(0, -.4, 2.4), f=8); frame(.05)
    r, d, meet = bow_down()
    halo(meet + V3((.5, 40, 0)), 24, '#ff5a20', .42, 1.3); o = one_light(meet + V3((1.3, 30, .4)), 11.0); ridge(26, -2.5, 3.6, '#a8401e', 3, 22, .50); ridge(17, -2.6, 2.5, '#4c1a1c', 8, 16, .42)
    terrain(lambda X, Y: r['root'].location.z - .04 + .30 * bumps(X, Y, .9, 4) - .13 - .9 * np.clip((Y - 1.6) / 1.4, 0, 3) ** 1.5, stone_('#3a2a2c', .9, 1.2, 1.4), x=(-6, 7), y=(-3.4, 5))
    halo(meet + V3((.02, -.35, .10)), .42, '#ffe6b0', 1.5, 2.2); lamp('POINT', meet + V3((-.02, -.35, .16)), '#ffd08a', .55, size=.08)
    lamp('SPOT', (-3.6, 3.4, 4.8), '#ffb070', 26, to=meet, size=.4, angle=60); lamp('SPOT', (3.8, 3.6, 5.2), '#ff8a50', 34, to=meet + V3((1, 0, 0)), size=.4, angle=60); lamp('AREA', (-1.0, -5, 4.0), '#dfe4ff', 3.2, to=meet, size=2)
