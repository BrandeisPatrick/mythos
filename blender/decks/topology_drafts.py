"""Drafts of the deck Topology: still pictures only, no rig work, nothing goes into assets/.
    python blender/decks/topology_drafts.py trefyrn_b|ampulvora_a|ampulvora_b      -> build/draft3/<name>/"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from topology import *
import battle

which = next(a for a in sys.argv[1:] if not a.startswith('-'))
_lit = battle.lit


def glassy(m):
    """Parts of `gem` are clear glass here: nothing to see head on, a bright violet and mint rim where the wall turns away, one soft reflection."""
    kind = m.name.partition(':')[0].partition('|')[0]
    if kind == 'cloth':                                         # a drop of light: white in the middle, mint, gone at its edge
        nt, N, L = battle.nodes(m)
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        lw, f, c, t, e, x = (N('ShaderNode' + q) for q in ('LayerWeight', 'ValToRGB', 'ValToRGB', 'BsdfTransparent', 'Emission', 'MixShader'))
        lw.inputs['Blend'].default_value = .5
        for ramp, stops in ((f, ((0, '#ffffff'), (.35, '#d0d0d0'), (1, '#000000'))), (c, ((0, '#f4fffb'), (.30, '#8dffdc'), (1, MINT)))):
            z = ramp.color_ramp.elements
            z[0].color, z[1].color = (*rgb(stops[0][1])[:3], 1), (*rgb(stops[2][1])[:3], 1)
            z.new(stops[1][0]).color = (*rgb(stops[1][1])[:3], 1)
            L(lw.outputs['Facing'], ramp.inputs[0])
        L(c.outputs[0], e.inputs['Color'])
        e.inputs['Strength'].default_value = 1.1
        L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], out.inputs['Surface'])
        return
    if kind != 'gem':
        return _lit(m)
    dark = which == 'ampulvora_a'                               # his own body is violet glass, the bottle is clear
    nt, N, L = battle.nodes(m)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw, f, c = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB'), N('ShaderNodeValToRGB')
    lw.inputs['Blend'].default_value = .5
    for ramp, stops in ((f, ((0, '#6c6c6c' if dark else '#3a3a3a'), (.45, '#8a8a8a' if dark else '#555555'), (.72, '#dcdcdc' if dark else '#a0a0a0'), (1, '#ffffff'))),
                        (c, ((0, '#2a1a78'), (.45, '#3a2aa0'), (.74, '#8f7cff'), (.90, '#8dffdc'), (1, '#e8fff8')) if dark else ((0, '#6a54d8'), (.5, '#8a78f0'), (.78, '#a8c8ff'), (1, '#c8fff0')))):
        e = ramp.color_ramp.elements
        e[0].color, e[1].color = (*rgb(stops[0][1])[:3], 1), (*rgb(stops[-1][1])[:3], 1)
        for p, h in stops[1:-1]:
            e.new(p).color = (*rgb(h)[:3], 1)
        L(lw.outputs['Facing'], ramp.inputs[0])
    t, e, g, x, y = N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeMixShader'), N('ShaderNodeMixShader')
    e.inputs['Strength'].default_value = .85
    g.inputs['Roughness'].default_value = .22
    L(c.outputs[0], e.inputs['Color'])
    L(f.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2])
    y.inputs[0].default_value = .035
    L(x.outputs[0], y.inputs[1]); L(g.outputs[0], y.inputs[2]); L(y.outputs[0], out.inputs['Surface'])


battle.lit = glassy
_setup = battle.setup


def setup(spp, clear=False):
    _setup(spp if spp < 48 or '--quick' in sys.argv else 128, clear)
    if which == 'ampulvora_b':
        bpy.context.scene.cycles.sample_clamp_direct = 1.2      # the lamp would burn a white hole into the front of the glass


battle.setup = setup


def clear(g):
    return g.use('gem')


def done(m, **card):
    quick = '--quick' in sys.argv
    card['size'] = 550 if quick else 1420 if which == 'trefyrn_b' else 1100
    m.clip('idle', 10, {0: {}, 10: {}}, loop=True)
    m.finish(ao=0, texture=512 if quick else 2048, out=os.path.join(forge.ROOT, 'build', 'draft3', which), card=dict(clip='idle', frame=0, **card))


def crescent(way, rad, s0, s1, out, wide, sweepback=.0):
    """A scythe along the outside of a loop from s0 to s1: `out` points from the middle of the shape, the edge is lit."""
    u, v = np.linspace(0, 1, 60), np.linspace(0, 1, 9)

    def f(U, V):
        s = s0 + (s1 - s0) * U
        P, F = way.at(s.ravel())
        o = out(P)
        o = unit(o - F[:, :, 1] * np.sum(o * F[:, :, 1], 1)[:, None])
        w = wide * U.ravel() ** 1.5
        q = V.ravel()
        return (P + o * (rad(s.ravel()) * .72 * (w > .02) + w * q)[:, None] + F[:, :, 1] * (sweepback * w * q ** 1.6)[:, None]).reshape(*U.shape, 3)
    g = sheet(f, u, v, thick=lambda U, V: .055 * (1 - V) * np.sin(PI * U) + .002, mat='bone')
    U = np.tile(np.repeat(u, 9), 2)
    g.way_s = s0 + (s1 - s0) * U

    def paint(t):
        u_ = np.clip(t.x, 0, 1)
        w = wide * u_ ** 1.5
        t.paint(t.ramp(t.y, [(0, NIGHT), (.16, VIOLET), (.34, LILAC), (.55, WHITE), (1, WHITE)]))
        t.paint(MINT, t.soft(.030 - (1 - t.y) * w, .004))
    return g.brush(paint)


if which == 'trefyrn_b':                                        # the same clean knot, slim; the outside of every loop is a scythe
    m = Topo('trefyrn', 'draft', level=6, atk=0, defense=0)
    K, A, r, LEAN = 1.06, .56, .165, 24
    C = np.array((0, .28, 1.75))
    E1, E2, E3 = np.array((1., 0, 0)), np.array((0, math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN)))), np.array((0, -math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))))

    def knot(t):
        x, y, z = np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t), -np.sin(3 * t)
        return C + A * (np.multiply.outer(-x, E1) + np.multiply.outer(-y, E2) + np.multiply.outer(z * .85, E3))
    cut0, cut1 = PI + .66, 3 * PI - .16
    tan = lambda t: unit(knot(t + .01) - knot(t - .01))
    H, HD = np.array((.32, -1.0, 3.08)), unit((.16, 1, -.05))
    tip = np.array((-1.55, .7, 3.55))
    neck = hermite(H, HD * 2.4, knot(cut0), tan(cut0) * 2.2)
    tail = hermite(knot(cut1), tan(cut1) * 1.6, tip, unit((-.5, .3, .9)) * 1.2)
    ahead = np.stack([H - HD * q for q in np.linspace(3.2, 0, 60)])
    way = Way(ahead, np.vstack([neck, knot(np.linspace(cut0, cut1, 700))[1:], tail[1:]]), tip + np.multiply.outer(np.linspace(0, .5, 9), unit((-.5, .3, .9))), smooth=60, bends=[knot(cut0), knot(cut1)])
    L = way.L
    rad = lambda s: r * (.95 + .30 * np.exp(-((s - 1.4) / 1.0) ** 2)) * (1 - .15 * smoothstep(s, 2.5, 8.)) * (1 - .86 * smoothstep(s, L - 1.9, L) ** 1.1)
    m.bone('body', C, C + (0, 0, .3), 'root')
    m.spine(way, 46, 0, L - .02)
    m.along(sweep(way, rad, -.06, L, 320, 24, tail=.05).brush(skin(rad, L, turns=3, phase=PI, half=1.4, every=.32, around=6)))
    P, F = way.at(0.)
    m.put_head(P, F, 'body', K, pale=True, wears='swept', keen=True)
    lames(m, way, rad, .16, 3, .34)
    seam(m, way, rad, L, 3, PI, 1.4, 1.0)
    out = lambda P: P - C
    for t in (5 * PI / 3, 7 * PI / 3):
        s = float(way.s[np.argmin(np.linalg.norm(way.P - knot(t), axis=1))])
        m.along(crescent(way, rad, s - 1.35, s + .75, out, .50, 1.5))
    blade(m, way, L - .10, 1.5)
    done(m, yaw=22, pitch=6, zoom=1.12, fov=38)

if which == 'ampulvora_a':                                      # one glass ring that swims through its own chest; the light runs round in it
    m = Topo('ampulvora', 'draft', level=7, atk=0, defense=0)
    C = np.array((0, 0, 1.75))
    K = 1.0
    pts = np.array([(-.95, -1.15, 2.75), (-.62, -.72, 2.80), (-.18, -.30, 2.48), (-.10, .0, 1.85), (.05, .10, 1.10), (.62, .15, .42), (1.45, .12, .45),
                    (1.98, .02, 1.15), (1.80, -.04, 2.0), (1.10, -.05, 2.18), (.30, -.02, 1.86), (-.60, .02, 1.42), (-1.35, .10, 1.10), (-1.95, .20, 1.45), (-2.05, .28, 2.10)])
    body = spline(pts, 40)
    d = unit(pts[0] - pts[1] + (0, 0, -.10))
    ahead = np.stack([pts[0] + d * q for q in np.linspace(3, 0, 60)])
    way = Way(ahead, body, None, up=(-.3, 0, 1), smooth=200)
    L = way.L
    rad = lambda s: .27 * (.62 + .72 * smoothstep(s, .2, 2.2)) * (1 - .52 * smoothstep(s, 3.2, 6.4)) * (1 - .88 * smoothstep(s, L - 2.3, L))
    m.bone('body', C, C + (0, 0, .3), 'root')
    m.spine(way, 46, 0, L - .02)
    m.along(clear(sweep(way, rad, .10, L, 320, 32, tail=.05)))
    P, F = way.at(0.)
    m.put_head(P, F, 'body', K, wears='swept', keen=True)
    lames(m, way, rad, .12, 3, .36)
    # the light inside: a thread, and drops that grow where it runs fastest
    core = lambda s: rad(s) * .07 + .004
    g = sweep(way, core, .1, L - .15, 300, 8, tail=.05).use('glow:' + MINT).paint(MINT)
    m.along(g)
    x = .55
    while x < L - 1.1:                                          # comets of light, one behind the other: they run from the tail to the throat
        R = float(rad(np.array([x]))[0]) * .74
        long = R * 5.2
        head = lambda q, x=x, long=long, R=R: R * np.clip((q - x) / (R * .9), 0, 1) ** .5 * (1 - np.clip((q - x) / long, 0, 1)) ** 1.1 + .001
        m.along(sweep(way, head, x, x + long, 60, 20).use('cloth'))
        x += long * 1.02
    # the ring of light where it goes in, and where it comes out
    s = way.s
    a, b = (s > .8) & (s < 2.6), (s > 4.) & (s < L)
    D = np.linalg.norm(way.P[a][:, None] - way.P[b][None], axis=2)
    i, j = np.unravel_index(D.argmin(), D.shape)
    sa, sb = s[a][i], s[b][j]
    print('crossing', D.min(), sa, sb, L)
    for q in (-1, 1):
        p, f = way.at(sb + q * rad(sa) * 1.02)
        R = rad(sb) * 1.28
        th = np.linspace(0, TAU, 65)
        m.add(tube(p + R * (np.outer(np.cos(th), f[:, 0]) + np.outer(np.sin(th), f[:, 2])), .024, 8, 1, cap='none').use('glow:' + MINT).paint(MINT), 'body')
    pair_fins(m, way, .85, 1.5, .24)
    blade(m, way, L - .10, 1.7)
    done(m, yaw=14, pitch=6, zoom=1.2, fov=34)

if which == 'ampulvora_b':                                      # the bottle, huge and clear; the dragon is the shadow inside
    m = Topo('ampulvora', 'draft', level=7, atk=0, defense=0)
    C = np.array((0, 0, 1.2))
    pts = np.array([(0, 0, 0), (0, 0, .5), (0, 0, 1.2), (0, 0, 1.9), (.02, 0, 2.55), (.20, 0, 3.15), (.72, 0, 3.52), (1.26, 0, 3.20), (1.36, 0, 2.55), (1.02, 0, 1.95), (.52, 0, 1.50),
                    (.16, 0, 1.05), (0, 0, .55), (0, 0, 0)])
    body = spline(pts, 40)
    way = Way(None, body, None, up=(0, 1, 0), smooth=80)
    L = way.L
    z = way.P[:, 2]
    top = float(way.s[np.argmax(z)])
    tab = np.array([(0, .62), (.25, .84), (.6, 1.10), (1.05, 1.20), (1.5, 1.08), (1.95, .74), (2.35, .42), (2.8, .25), (top + .3, .215), (L - 1.6, .19), (L - .75, .20), (L - .35, .30), (L - .12, .48), (L, .62)])
    fine = np.linspace(0, L, 2000)
    soft = np.interp(fine, tab[:, 0], tab[:, 1])
    for _ in range(3):
        soft = np.convolve(np.pad(soft, 40, mode='reflect', reflect_type='odd'), np.ones(81) / 81, 'valid')
    rad = lambda s: np.interp(s, fine, soft)
    m.bone('body', C, C + (0, 0, .3), 'root')
    m.add(clear(sweep(way, rad, 0, L, 420, 72)), 'body')
    # the shadow: it winds round the neck that comes back inside
    q = np.linspace(0, 1, 260)
    ang = -PI / 2 + .02 + TAU * 2.1 * q
    R = .74 - .10 * q + .05 * np.sin(PI * q)
    coil = np.stack([R * np.cos(ang) * 1.0, R * np.sin(ang), 1.52 - 1.25 * q ** .9], 1)
    d = unit((-1, -.30, .04))
    P0 = coil[0]
    ahead = np.stack([P0 + d * x for x in np.linspace(3, 0, 60)])
    w2 = Way(ahead, coil, None, smooth=150)
    L2 = w2.L
    r2 = lambda s: .135 * (.8 + .35 * smoothstep(s, 0, .9)) * (1 - .9 * smoothstep(s, L2 * .45, L2))
    m.spine(w2, 30, 0, L2 - .02)
    m.along(sweep(w2, r2, -.04, L2, 260, 20, tail=.04).brush(lambda t: t.paint(NIGHT)))
    seam(m, w2, r2, L2, 0, 0, .0, .2, L2 * .95, sides=(1,), wide=.014)
    P, F = w2.at(0.)
    m.put_head(P, F, 'body', .74, wears='swept', keen=True)
    rim = float(way.s[-1])
    # light where the neck goes through the wall, and round the foot
    s = way.s
    b = s > top
    k = np.argmin([abs(np.hypot(x - 0, y) - float(np.interp(zz, z[s < 2.6], rad(s[s < 2.6])))) + 9 * (zz > 2.4) + 9 * (zz < 1.3) for x, y, zz in way.P[b]])
    p, f = way.at(s[b][k])
    th = np.linspace(0, TAU, 81)
    RR = float(rad(s[b][k])) * 1.12
    m.add(tube(p + RR * (np.outer(np.cos(th), f[:, 0]) + np.outer(np.sin(th), f[:, 2])), .022, 8, 1, cap='none').use('glow:' + MINT).paint(MINT), 'body')
    m.add(tube(np.stack([.62 * np.cos(th), .62 * np.sin(th), 0 * th], 1), .020, 8, 1, cap='none').use('glow:' + MINT).paint(MINT), 'body')
    done(m, yaw=8, pitch=9, zoom=1.12, fov=34)
