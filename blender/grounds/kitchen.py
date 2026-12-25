"""Kitchen, the Corner Kitchen: a great wooden board on a counter, seen by a guest no taller than a pepper mill; loaf, jars, pan and a sunny window all round."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _paint import *


def spun(g, at, prof, n=28, **kw): g.lathe(prof, at, n, **kw)


def leaf_(g, foot, long, wide, face, lean=0.5, wave=0.12):
    """A salad or herb leaf that stands in a pot."""
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(0, 1, 9)); w = wide * np.sin(np.pi * np.clip(v * 0.93 + 0.06, 0, 1)) ** 0.7; c, s = math.cos(face), math.sin(face); out = lean * long * v ** 1.7 + wave * np.sin(v * 9 + u * 2) * np.abs(u); z = long * (v - 0.25 * v ** 2.5) + 0.15 * wide * np.abs(u)
    P = np.stack([foot[0] - s * u * w + c * out, foot[1] + c * u * w + s * out, foot[2] + z], -1); t = np.stack([u, v ** 1.6], -1); g.grid(P, t=t); g.grid((P + [c * 0.05, s * 0.05, 0])[:, ::-1], t=t[:, ::-1])


def build(G):
    k = Sky(); k.fade((-1, '#c89468'), (-0.1, '#e4b888'), (0.0, '#f8e4c4', 0.92), (0.1, '#f4dcb8', 0.9), (0.4, '#e8c8a4', 0.85), (1, '#d0a888', 0.8)); k.light((-12, 10, 13), '#fff0cc', 3, 0.35, 3, 10); G.panorama(k, 0.6); rnd = G.rnd
    G.sun((-9, -8, 16), '#fff0d0', 3.6); G.haze = ('#f0d8b8', 0.28); G.calm = 0.2; G.tone = 0.105; G.lift = dict(floor=(0.06, 0.6), land=(0.1, 0.6), prop=(0.16, 0.55))
    # The field: a round board of broad staves, dark enough that cards and guests shine on it.
    def staves(t):
        q = t.x / 2.35 + 0.5; row = q.floor(); g = t.noise(1.0, t.vec(q * 2.4, t.y * 0.16, row * 5.3), 2, 0.7); c = t.mix('#74583f', '#8a6a4a', g.ease(0.36, 0.66)); c = t.shade(c, t.dice(row, 4.0, 2.0) * 0.20 + 0.88); return t.mix(c, '#4c3829', t.line(t.x / 2.35, 0.014, 0.8) * 0.6)
    cream, coral = plain('cream', '#ecd8b4', 0, 0.45), plain('coral', '#d8583c', 0, 0.45); G.floor(paint('staves', staves, 0.7), MID('panel', '#6c625a', '#605850'), cream, layout='rock', shape=circle(14.4, 96), rim=False)
    slice_ = [(0.86 * math.cos(a) * (1 + 0.07 * math.cos(2 * a)), 0.80 * math.sin(a) * (1 + 0.05 * math.cos(3 * a))) for a in np.linspace(0, T, 40, endpoint=False)]; bread = [(-0.78, -0.72), (0.78, -0.72), (0.80, 0.18)] + [(0.52 + 0.40 * math.cos(a), 0.42 + 0.34 * math.sin(a)) for a in np.linspace(-0.5, 2.1, 10)] + [(-0.52 + 0.40 * math.cos(a), 0.42 + 0.34 * math.sin(a)) for a in np.linspace(1.04, 3.64, 10)] + [(-0.80, 0.18)]
    d, m = carve(G, cream, [bread]); G.add(d, MID('disc', '#7c4438', '#6c3c32'), 'floor', False); G.add(m, cream, 'floor', False, ink=True); h = Mesh(); h.prism(circle(0.36, 40, 0, -0.10), 0.05, 0.13, chamfer=0.012); G.add(h, coral, 'floor', False, ink=True); h = Mesh(); h.prism(circle(0.20, 32, 0, -0.10), 0.05, 0.15, chamfer=0.012); G.add(h, cream, 'floor', False, ink=True)
    b = Geo(); [b.band(circle(r + w, 160), circle(r - w, 160), -0.1, 0.02, 0.006) for r, w in ((11.75, 0.06), (13.35, 0.035))]; G.add(b, coral, 'floor', ink=True)
    # The edge of the board, and the counter it lies on: cream tiles with a soft blue-grey joint, a checked cloth under the front.
    edge = paint('edge', lambda t: t.mix(t.mix('#b07848', '#d09a60', t.noise(1.0, t.vec(t.angle * 5, t.z * 3, 0.0), 2).ease(0.35, 0.65)), '#7a4c34', t.z.ease(-0.9, -1.5)), 0.6); c = Drawn(); a = np.linspace(0, T, 97)[:-1]; c.grid([np.stack([r * np.cos(a), r * np.sin(a), a * 0 + z], -1) for r, z in [(14.3, 0.02), (14.9, 0.0), (15.25, -0.2), (15.35, -0.6), (15.3, -1.15), (14.9, -1.5)]][::-1], (False, True)); lay(G, c, edge, sharp=60)
    def tiles_(t):
        w = (t.line(t.x / 4.6, 0.016, 1.0)).max(t.line(t.y / 4.6, 0.016, 1.0)); k = t.dice((t.x / 4.6 + 0.5).floor(), (t.y / 4.6 + 0.5).floor(), 1.0); c = t.shade(t.mix('#ccb08a', '#e0c6a0', t.noise(0.3).ease(0.35, 0.65)), k * 0.10 + 0.88); c = t.mix(c, '#94745c', w * 0.55); cl = (t.x * 0.12 - t.y - 11.5).ease(0.0, 0.15) * (t.x.abs()).ease(26.2, 26.0); u, v = (t.x / 3.2).fract().ease(0.48, 0.52), (t.y / 3.2).fract().ease(0.48, 0.52); return t.mix(c, t.mix(t.mix('#e6d6bc', '#d88870', (u + v) * 0.5), '#d06450', u * v), cl)
    G.ground(paint('counter', tiles_, 0.6), lambda x, y, r, a: -1.5 + 0 * x, r0=12, n=(96, 12))
    # ---- what stands on the counter
    enamel = lambda n, c, l, s='#fff6e4', at=1.2: paint(n, lambda t: t.mix(t.mix(c, l, (t.nz * 0.5 + 0.5).ease(0.3, 1.0)), s, (t.z - at).abs().ease(0.42, 0.38) * t.nz.abs().ease(0.6, 0.3)), 0.35); W, S, M, Lf, Lid = Drawn(), Drawn(), Drawn(), Drawn(), Drawn()
    # The loaf, cut open, behind the rival; slices lean against it.
    crust = paint('crust', lambda t: t.mix(t.mix('#b8682c', '#e8a452', (t.nz + t.noise(0.5) - 0.5).ease(-0.2, 0.9)), '#8c4824', t.z.ease(1.5, -1.4) * 0.6), 0.75); crumb = paint('crumb', lambda t: t.mix(t.mix('#f0d49c', '#fdeec8', t.noise(0.5).ease(0.35, 0.65)), '#d8ac6c', (0.30 - t.cells(1.1)[0] - t.cells(1.1)[1] * 0.16).ease(0.0, 0.06) * 0.6), 0.9)
    def toast(cx, cy, cz, w, h, thick, turn, tilt=0.0):
        """A slice with its round shoulders, standing; the crumb looks to -y before it is turned."""
        P = np.array([(-0.42, 0), (0.42, 0), (0.45, 0.10), (0.44, 0.55), (0.53, 0.70), (0.50, 0.88), (0.36, 0.98), (0.0, 1.03), (-0.36, 0.98), (-0.50, 0.88), (-0.53, 0.70), (-0.44, 0.55), (-0.45, 0.10)]) * [w, h]; Q = inset(P, 0.08 * w); co, si = math.cos(turn), math.sin(turn)
        f = lambda R, y: np.stack([cx + R[:, 0] * co - (y + R[:, 1] * tilt) * si, cy + R[:, 0] * si + (y + R[:, 1] * tilt) * co, cz + R[:, 1]], -1); W.grid([f(Q, 0), f(P, 0.10 * w * 0.5), f(P, thick - 0.10 * w * 0.5), f(Q, thick)][::-1], (False, True), (True, True)); S.grid([f(P * 0.86 + [0, 0.07 * h], -0.05), f(P * 0.80 + [0, 0.10 * h], -0.10)], (False, True), (False, True))
    toast(-2.0, 24.0, -1.5, 9.4, 9.0, 13.0, -1.05); toast(-6.6, 20.4, -1.5, 7.4, 7.2, 1.2, -0.5, 0.28); toast(6.0, 21.6, -1.5, 7.4, 7.2, 1.2, 0.42, 0.30)
    # Left: a tall mill, a jar of pickles and a pot of basil. Right: a red pan with its lid, a tomato cut in half, cheese.
    mill = paint('mill', lambda t: t.mix('#9c5a34', '#d49058', (t.nz * 0.4 + 0.5 + t.noise(1.0, t.vec(t.angle * 9, t.z * 0.4, 1.0), 2) * 0.4 - 0.2).ease(0.2, 0.9)), 0.4); spun(M, (-19.6, 9.6, -1.5), [(2.5, 0), (2.6, 0.5), (2.3, 1.0), (1.7, 2.4), (1.5, 4.4), (2.0, 6.0), (2.2, 6.6), (1.5, 7.0), (1.5, 7.4), (2.3, 8.0), (2.5, 9.4), (1.9, 10.8), (0.6, 11.4), (0.7, 11.9), (0.45, 12.4), (0.02, 12.5)]); lay(G, M, mill, sharp=60)
    J = Drawn(); spun(J, (-21.5, -1.6, -1.5), [(2.9, 0), (3.2, 0.4), (3.2, 5.0), (2.6, 5.8), (2.5, 6.2)], 28); lay(G, J, paint('jar', lambda t: t.mix(t.mix('#5c8c3c', '#a8cc64', t.noise(0.55, None, 1).ease(0.38, 0.62)), '#e8f4d4', (t.nx * 0.6 - t.ny * 0.7).ease(0.80, 0.90) * 0.8), 0.15), sharp=50); spun(Lid, (-21.5, -1.6, 4.6), [(2.75, 0), (2.85, 0.15), (2.85, 1.0), (2.6, 1.25), (0.02, 1.3)], 28)
    lb = Drawn(); a = np.linspace(-1.0, 1.0, 9) - 0.15; lb.grid([np.stack([-21.5 + 3.27 * np.cos(a), -1.6 + 3.27 * np.sin(a), a * 0 + z], -1) for z in (1.0, 3.4)]); lay(G, lb, paint('label', lambda t: t.mix('#fff4dc', '#e0644a', ((t.u - 0.5).abs()).ease(0.10, 0.09) * ((t.v - 0.5).abs()).ease(0.24, 0.22)), 0.7), sharp=60, turn=False)
    pot = Drawn(); spun(pot, (-16.9, 15.6, -1.5), [(1.9, 0), (2.5, 2.9), (2.8, 2.9), (2.85, 3.7), (2.5, 3.75), (2.4, 3.3), (0.02, 3.2)], 28); lay(G, pot, enamel('pot', '#d86848', '#f49070', '#fff0dc', 0.2), sharp=50); [leaf_(Lf, (-16.9 + 1.1 * math.cos(q), 15.6 + 1.1 * math.sin(q), 1.6), l, w, q, le) for q, l, w, le in ((0.2, 4.2, 1.1, 0.7), (1.3, 4.8, 1.2, 0.5), (2.4, 4.4, 1.1, 0.6), (3.5, 4.0, 1.1, 0.7), (4.5, 4.3, 1.2, 0.6), (5.4, 4.6, 1.1, 0.6), (0.9, 5.8, 1.2, 0.15), (3.9, 5.6, 1.1, 0.12))]
    pan = Drawn(); spun(pan, (20.9, 8.2, -1.5), [(4.4, 0), (5.0, 0.4), (5.3, 3.8), (5.6, 4.1), (5.4, 4.4), (5.0, 4.2), (4.8, 1.2), (0.02, 1.1)], 36); pan.tube([(15.9, 7.4, 1.6), (15.2, 7.2, 2.0), (15.0, 8.3, 2.1), (15.2, 9.4, 2.0), (15.9, 9.2, 1.6)], 0.34, 9, smooth=3); lay(G, pan, enamel('pan', '#c84430', '#f07858', '#fbe4c8', 1.9), sharp=55); so = Drawn(); spun(so, (20.9, 8.2, 2.45), [(4.95, 0), (0.02, 0.05)], 32); lay(G, so, paint('soup', lambda t: t.mix(t.mix('#e88438', '#f8b458', t.noise(0.5).ease(0.4, 0.6)), '#8cb84c', (0.22 - t.cells(0.9)[0]).ease(0.0, 0.05)), 0.4))
    def tomato(t):
        r_ = ((t.y + 4.6) * (t.y + 4.6) + (t.z - 1.0) * (t.z - 1.0)).sqrt(); an = (t.z - 1.0).op('ARCTAN2', t.y + 4.6); face = t.nx.ease(-0.90, -0.97); c = t.mix('#c83424', '#f06448', (t.nz + 0.3).ease(0, 1)); i = t.mix('#f0543c', '#ffd08c', ((an * 5 / T).fract() - 0.5).abs().ease(0.40, 0.28) * r_.ease(0.7, 0.9) * r_.ease(1.95, 1.8) * 0.7); return t.mix(c, i, face)
    TM = Drawn(); q = len(TM.v); TM.blob((19.4, -4.6, 1.0), (2.5, 2.5, 2.5), 1, 0.02, 18); v = np.array(TM.v[q:]); v[:, 0] = np.maximum(v[:, 0], 18.9); TM.v[q:] = [tuple(p) for p in v]; TM.blob((24.6, -8.4, 0.9), (2.4, 2.4, 2.2), 2, 0.03, 14); lay(G, TM, paint('tomato', tomato, 0.3), sharp=50)
    ch = Drawn(); ch.grid([[(17.2, 15.4, z), (23.6, 14.4, z), (21.2, 19.6, z)] for z in (-1.5, 2.2)], (False, True), (True, True)); lay(G, ch, paint('cheese', lambda t: t.mix(t.mix('#f0b03c', '#ffd878', (t.nz * 0.5 + 0.5 + t.noise(0.4) * 0.3 - 0.15).ease(0.2, 0.9)), '#c88424', (0.42 - t.cells(0.62)[0] - t.cells(0.62)[1] * 0.2).ease(0.0, 0.05) * 0.8), 0.6), sharp=30)
    # The wall behind: a window with sun, shelves with bowls, a rail of spoons that sway; behind you the other corner.
    wall = paint('wall', lambda t: t.mix(t.shade('#f4d8b0', t.noise(0.12).ease(0.3, 0.7) * 0.10 + 0.90), t.mix('#e0705c', '#f08c74', t.noise(0.2).ease(0.35, 0.65)), t.z.ease(4.3, 4.2)), 0.9); wl = Drawn(); wl.arc(41, 42.5, -1.5, 27, 0, T, 40, 0.1); lay(G, wl, wall, sharp=30); tr = Drawn(); tr.arc(40.2, 41.2, 4.0, 4.9, 0, T, 40, 0.2)
    view_ = paint('view', lambda t: t.mix(t.mix('#d8f0fa', '#7cc4ee', t.z.ease(9, 21)), t.mix('#7cb860', '#a4d478', t.noise(0.3).ease(0.4, 0.6)), (t.noise(0.12) * 5 + 6.0 - t.z).ease(0.0, 0.5)), 1.0, glow=0.45); V_ = Drawn()
    def window(a, w, h, z, r=40.6):
        co, si = math.cos(a), math.sin(a); at = lambda u, v, o=0.0: (r * co - o * co - si * u, r * si - o * si + co * u, z + v); V_.grid([[at(u, v, 0.1) for u in (-w / 2, 0, w / 2)] for v in (0, h)])
        for u0, v0, u1, v1, k in ((-w / 2, 0, -w / 2, h, 0.55), (w / 2, 0, w / 2, h, 0.55), (0, 0, 0, h, 0.35), (-w / 2, h, w / 2, h, 0.55), (-w / 2, h / 2, w / 2, h / 2, 0.35), (-w / 2 - 1, 0, w / 2 + 1, 0, 0.75)): tr.tube([at(u0, v0, 0.4), at(u1, v1, 0.4)], k, 8)
    window(T / 4, 17, 13, 7.5); window(T * 0.60, 12, 11, 8); window(T * 0.90, 12, 11, 8); lay(G, V_, view_, turn=False)
    sh = Drawn(); bo = Drawn(); bl = Drawn()
    for i, a in enumerate((0.62, 2.52, 3.32, 6.10)):
        co, si = math.cos(a), math.sin(a)
        for z in (8.6, 14.0): sh.box((38.6 * co, 38.6 * si, z), (4.0, 13.0, 0.5), a, 0.1)
        for j, (u, z) in enumerate(((-4.2, 9.1), (0, 9.1), (4.2, 9.1), (-3.4, 14.5), (2.4, 14.5))): r = 1.7 - 0.2 * (j % 2); g = (bo, bl)[(i + j) % 2]; x, y = 38.2 * co - si * u, 38.2 * si + co * u; spun(g, (x, y, z), [(r * 0.6, 0), (r, 0.9 * r), (r * 1.1, 1.4 * r), (r * 0.95, 1.4 * r), (0.02, 0.8 * r)] if j % 3 else [(r * 0.9, 0), (r, 0.3), (r, 2.4), (r * 0.7, 3.0), (r * 0.72, 3.5), (0.02, 3.6)], 14)
    lay(G, sh, wood('shelf', '#d49a60', '#b07848', '#7a4c34')); lay(G, bo, enamel('bowl', '#f0e4cc', '#fffaf0', '#e4785c', 9.8)); lay(G, bl, enamel('bowl2', '#5c9cb8', '#8cc8dc', '#fff4e0', 9.6)); lay(G, tr, plain('frame', '#fff4e0', 0, 0.6), sharp=60)
    sp = Drawn(); sp.tube([(-30.5, 25.2, 14.0), (-20.5, 33.6, 14.0)], 0.22, 8); sp.tube([(20.5, 33.6, 14.0), (30.5, 25.2, 14.0)], 0.22, 8); metal = paint('steel', lambda t: t.mix('#8c98a4', '#e8eef2', (t.nz * 0.4 + t.nx * 0.5 + 0.5).ease(0.2, 0.9)), 0.35); lay(G, sp, metal)
    for i, (x, y) in enumerate(((-28.6, 26.6), (-25.4, 29.3), (-22.3, 31.9), (28.6, 26.6), (25.4, 29.3), (22.3, 31.9))):
        q = Drawn(); q.tube([(x, y, 13.9), (x, y, 8.6)], 0.24, 7); q.blob((x, y, 7.6), (1.1, 0.7, 1.5), i, 0.0, 9) if i % 2 else q.tube([(x, y, 8.7), (x, y, 8.2), (x, y, 5.8), (x, y, 5.6)], [0.3, 1.2, 1.2, 0.5], 10, 0.25); lay(G, q, metal if i % 3 else mill, sharp=70, move=dict(do='swing', at=[x, y, 13.9], axis=[0.63, 0.77, 0], amp=0.05, speed=0.9) if i < 3 else dict(do='swing', at=[x, y, 13.9], axis=[-0.63, 0.77, 0], amp=0.05, speed=0.9))
    # Behind you: jars and a second loaf, low enough not to stand in the light.
    B2 = Drawn(); spun(B2, (-13, -33, -1.5), [(3.2, 0), (3.5, 0.4), (3.5, 6.5), (2.8, 7.4), (2.8, 7.8)], 24); spun(Lid, (-13, -33, 6.1), [(3.0, 0), (3.1, 0.2), (3.1, 1.2), (2.8, 1.5), (0.02, 1.55)], 24); lay(G, B2, paint('jam', lambda t: t.mix(t.mix('#b83048', '#e8607c', t.noise(0.4).ease(0.38, 0.62)), '#ffe8ec', (t.nx * 0.6 + t.ny * 0.7).ease(0.82, 0.92) * 0.8), 0.15), sharp=50); toast(6.0, -32.0, -1.5, 8.6, 8.2, 9.0, T / 2 + 0.5); toast(16.0, -29.5, -1.5, 6.6, 6.4, 1.1, T / 2 - 0.5, 0.25)
    lay(G, Lid, coral, sharp=50); lay(G, W, crust, sharp=70); lay(G, S, crumb, turn=False); lay(G, Lf, paint('basil', lambda t: t.mix(t.mix('#5ca840', '#a4dc5c', t.v.ease(0.0, 0.8)), '#dcf4a0', (t.u - 0.5).abs().ease(0.07, 0.03) * 0.7), 0.7), sharp=89, turn=False, move=dict(do='sway', amp=0.16))
    G.info.update(fill=['#fbeeda', '#8c6448', 0.8], fog=['#f4dcbc', 70, 170], shadow=0.45, shade='#2a1810', specks=dict(n=70, color='#fff0d0', light=0.7, speed=0.12, size=0.07, sway=1.2))
