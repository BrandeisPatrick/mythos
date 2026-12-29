"""Step 2 of 2: the pictures. Each one is laid from back to front: place, big shapes, figure, what flies in front.
  /opt/ink-venv/bin/python build/art/work_T/pictures.py <name> [...] [small=1] [out=folder]"""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ink import *
PICS, K = {}, dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); SMALL = 'small' in K
def pic(f): PICS[f.__name__] = f; return f
def new(name): P = Passes(name, HERE + ('/thumb' if SMALL else '/pass')); return P, Sheet(P.w, P.h, P.u)
XY = lambda S, *q: [(x * S.w, y * S.h) for x, y in q]

@pic
def cindermaw():
    """It has held its breath in the crater for a thousand years. Now it lets go."""
    P, S = new('cindermaw'); place(S, 'crater_70_3', 5, 9, zoom=1.12, at=(.35, .1), pal=((0, '#1c0a1c'), (.18, '#4a1426'), (.4, '#a8322a'), (.62, '#ef7436'), (.82, '#ffc06a'), (1, '#fff0c0')), much=.55)
    m = P.p('cindermaw', 'jaw'); w, h = S.w, S.h
    o, A = figure(P, lit='#fff4e2', shade='#8a4a8c', deep='#4a2262', deed='#ffb347', rim='#ffc56a', outer=4.6, inner=2.0, fine=1.1, air=(5.5, 12, '#7a2230', .45), sat=1.22)
    S.lay(o, A)
    z = float(np.median(P.z[int(m[1]) - 4:int(m[1]) + 5, int(m[0]) - 4:int(m[0]) + 5])); v, t = tongue(S, [m, m + (.16 * w, .11 * h), (w * .78, h * .70), (w * .55, h * .94), (w * .20, h * 1.15)], (80, 170, 340, 540, 700), 3, (.35, 1.4))
    bands(S, v, (-.04, '#6a1226'), (.02, '#c8281c'), (.18, '#ff6a1c'), (.40, '#ffa62a'), (.62, '#ffd654'), (.84, '#fff6c4'), over=before(P, t, z + .1, z - 2.6, .3))
    pieces(S, chips(S, 60, None, (3, 11), 5, (30, 200), 2.2, at=(w * .62, h * .82), reach=.75), '#ffd66a', '#ff7a2a')
    finish(S, glow=.45, dim=.12, paper=.004); return P, S

@pic
def megalorn():
    """The whirlpool on every chart is not a place. It is a mouth, and it moves."""
    P, S = new('megalorn'); whirl(S, (.70, .16), 2.4, .8, 2, ((0, '#051a38'), (.22, '#0d3f64'), (.45, '#2a86a0'), (.7, '#8fd6cf'), (.9, '#e6faec'), (1, '#fff6cf')))
    ship(S, (.115, .345), .075, -26); o, A = figure(P, lit='#fbfff6', shade='#5a86b8', deep='#24477f', rim='#d8fff4', outer=4.8, inner=2.0, fine=1.1, line='#04122a', air=(5, 11, '#5fb0b8', .4), sat=1.1)
    S.lay(o, A); w, h = S.w, S.h
    crest(S, [(-.1, .70), (.12, .80), (.45, .88), (.8, .82), (1.1, .66)], '#12557a', '#0a2f55', line='#052040', deep=.06); drops(S, 70, (0, .62, 1, .88), (2, 9), 2, way=115, long=2.2)
    finish(S, glow=.2, dim=.15, paper=.004); return P, S

@pic
def dravenna():
    """The city burned long ago. She has come for the last scale."""
    P, S = new('dravenna'); place(S, 'burned_70_7', 5, 9, zoom=1.0, at=(.5, .5), pal=((0, '#2c1a3c'), (.14, '#6a3258'), (.32, '#c8606a'), (.55, '#f7a67c'), (.8, '#ffdcae'), (1, '#fff4d8')), much=.75)
    W = Passes('wyrm', HERE + ('/thumb' if SMALL else '/pass')); far_off(S, W, (.30, .30), 1.35, '#532448', '#c8505e', '#ffe9a0', .95)
    o, A = figure(P, lit='#fff6ea', shade='#8a5a9c', deep='#4c2c6c', rim='#ffd08a', outer=4.4, inner=2.0, fine=1.0, sat=1.15)
    pieces(S, chips(S, 46, (0, 0, 1, 1), (3, 13), 7, 60, 2.4), '#ffb05a', '#e0503a'); S.lay(o, A); pieces(S, chips(S, 22, (0, .5, 1, 1), (2, 7), 8, 60, 2.6), '#ffd27a', '#ff7a4a')
    finish(S, glow=.3, dim=.15, paper=.004); return P, S

@pic
def fluxara():
    """When it passes overhead, the instruments bow."""
    P, S = new('fluxara'); place(S, 'valley_65_7', 3.5, 9, zoom=1.0, at=(.5, 1), pal=((0, '#0a0a30'), (.13, '#1c2472'), (.32, '#3560c4'), (.6, '#62bfe8'), (.8, '#b8f4ec'), (1, '#f6fff4')), much=.6)
    c = (P.p('fluxara', 'core') if any('core' in k for k in P.at['fluxara']) else np.array((.5 * S.w, .42 * S.h))); f = dipole(S, c, 62, (.55, .85, 1.25, 1.8), 2.6); S.light('#1f7fd0', soft(f, 9 * S.u) * .9); S.light('#8ff4ff', f * .9)                              # the lines of its field
    o, A = figure(P, lit='#f4faff', shade='#6a70c8', deep='#2c2c80', rim='#7af4ff', feather=.14, hatch=.3, outer=3.8, inner=2.0, fine=1.0, line='#070726', sat=1.15)
    edge_glow(S, A, '#58e0ff', 12, .35); S.lay(o, A); finish(S, glow=.45, dim=.12, paper=.004); return P, S

@pic
def cuculore(name='cuculore'):
    """One morning it opened the little door and went out to tell the rest of the world."""
    P, S = new(name); place(S, 'village_70_7', 5, 9, zoom=1.0, at=(.5, 1), much=0)
    o, A = figure(P, lit='#fffaee', shade='#8a7ab8', deep='#54447c', rim='#fff0b0', outer=4.4, inner=2.0, fine=1.0, line='#1c1234', sat=1.15)
    S.lay(o, A); finish(S, glow=.2, dim=.10, paper=.004); return P, S

@pic
def trileon():
    """Three lions fell from three gates in one night. One got up."""
    P, S = new('trileon'); w, h, u = S.w, S.h, S.u; place(S, 'gate_65_7', 4, 9, pal=((0, '#0e2f74'), (.25, '#1a56a8'), (.5, '#3c84ca'), (.72, '#6c9fd6'), (.88, '#93b8e2'), (1, '#dfe4ea')), much=.85)
    S.light('#ffffff', streaks(S, 14, 26, (.15, .6), (1.5, 7), (-.1, .25, .7, .8), 4) * .55); G = np.random.RandomState(6)
    puffs(S, [(w * (-.05 + .30 * G.rand() ** 1.3), h * (.70 + .10 * G.rand()), u * 70 * math.exp(G.normal(0, .35))) for _ in range(22)], '#fffaf0', '#cfdcf4', '#92a8dc', '#5a70b4', w=1.6, way=(.5, -.8))
    o, A = figure(P, lit='#fffdf4', shade='#97a2e0', deep='#5760b0', rim='#fff2c0', outer=4.6, inner=2.0, fine=1.0, line='#141a44', sat=1.15); S.lay(o, A)
    puffs(S, [(w * (-.04 + .26 * G.rand()), h * (.79 + .07 * G.rand()), u * 58 * math.exp(G.normal(0, .3))) for _ in range(12)], '#fffaf0', '#cfdcf4', '#92a8dc', '#5a70b4', w=1.6, way=(.5, -.8))
    pieces(S, chips(S, 26, (0, .1, 1, .9), (2, 6), 9), '#ffd24a', '#e89a1c')
    finish(S, glow=.15, dim=.10); return P, S

@pic
def smite():
    """Star of Ruin: a star falls on the strongest."""
    P, S = new('smite'); w, h, u = S.w, S.h, S.u; place(S, 'plain_70_7', 4, 10, zoom=1.05, at=(.0, 1), pal=((0, '#0c0926'), (.15, '#1f1650'), (.35, '#4a3090'), (.55, '#9a4a9c'), (.8, '#ff9a84'), (1, '#ffe8b8')), much=.75); c = np.array((w * .82, h * .24))
    S.light('#6a2a7a', step(.8, .1, np.hypot(S.x - c[0], S.y - c[1]) / h) * .35); S.dark('#5a4a8a', step(.45, 1.0, np.hypot(S.x - c[0], S.y - c[1]) / h) * .8); v, t = tongue(S, [c, (w * .93, h * .06), (w * 1.12, -h * .22)], (230, 420, 640), 5, (.5, 1.3), .9); bands(S, v, (-.04, '#8a1c50'), (.02, '#e03c30'), (.18, '#ff7a2c'), (.42, '#ffb94a'), (.70, '#ffe9a8'))
    S.light('#ffb060', rays(S, c, 30, .24, .9, (.003, .014), 3, (95, 275)) * .30)
    pieces(S, chips(S, 30, None, (4, 15), 5, (20, 160), 1.3, at=(w * .42, h * 1.0), reach=.8), '#c87a6a', '#3a2050'); o, A = figure(P, lit='#d8d4ff', shade='#6a58b0', deep='#33256e', deed='#ffb458', rim='#a08aff', outer=4.6, inner=2.0, fine=1.0, line='#10081e', sat=1.12, deed_at=(.10, .38)); S.lay(o, A)
    star(S, c, 400, 4, 28, .13, 3, ((.0, '#ff5a1c', .9), (.13, '#ff8f26'), (.30, '#ffcf52'), (.50, '#fffbe6')), 12)
    finish(S, glow=.22, dim=.1); return P, S

@pic
def mirror():
    """Vengeful Mirror: whoever strikes at it is struck down by himself."""
    P, S = new('mirror'); w, h, u = S.w, S.h, S.u; place(S, 'shrine_70_7', 5, 9, pal=((0, '#0e0a2a'), (.2, '#241a58'), (.45, '#4a3a94'), (.7, '#8f7ad0'), (1, '#e4d8ff')), much=.6)
    t = P.who('twin'); g = ((P.kind == 11) & (P.a > .5)).astype(f32); l = np.clip(lum(P.col) * 1.15, 0, 1); P.col = mix(P.col, ramp(l, (0, '#4a0a6a'), (.3, '#c4189a'), (.6, '#ff58c0'), (.85, '#ffb8ea'), (1, '#fff0fb')), t)
    m, U, V = (P.p('marks', k) for k in ('at', 'u', 'up')); q = np.stack([S.x - m[0], S.y - m[1]], -1) @ np.linalg.inv(np.stack([U - m, V - m], 0)); r = np.hypot(q[..., 0], q[..., 1]); a = np.arctan2(q[..., 1], q[..., 0])                                  # the pane in its own measure: 0 the middle, 1 the rim
    c = np.array(P.p('twin', 'loin')[:2]); d = np.hypot(S.x - c[0], S.y - c[1]) / h; b = np.arctan2(S.y - c[1], S.x - c[0])
    lit = np.clip(1 - d * 1.9, 0, 1) + .10 * noise(b * 6, d * 2, 3, 2); pane = ramp(np.floor(np.clip(lit, 0, .999) * 6) / 5, (0, '#5a1290'), (.3, '#a01ca8'), (.6, '#f04ac0'), (.85, '#ffa8e4'), (1, '#fff2fc'))
    o, A = figure(P, lit='#fffaff', shade='#6a5ab4', deep='#30246c', deed='#ff7ad8', rim='#ff9ae8', outer=4.4, inner=2.0, fine=1.0, line='#120824', sat=1.12); keep = g * (1 - P.ln); o = mix(o, pane, keep)
    G = np.random.RandomState(8); cr = np.zeros((S.h, S.w), f32)                                                                                              # cracks: rays that jump, and rings between them
    for k in range(15):
        e = k / 15 * 6.283 + G.normal(0, .12); p = [c + np.array((math.cos(e), math.sin(e))) * .02 * h]
        for z in range(7): e2 = e + G.normal(0, .22); p.append(p[-1] + np.array((math.cos(e2), math.sin(e2))) * h * (.035 + .02 * z))
        line(S, np.array([p[i] + (p[i + 1] - p[i]) * f for i in range(len(p) - 1) for f in np.linspace(0, 1, 12, endpoint=False)]), (3.0, 1.8, 1.2, .4), out=cr)
    o = mix(o, hx('#fff4fd'), cr * keep); S.lay(o, A); edge_glow(S, A * np.clip(t + g, 0, 1), '#ff5ad0', 16, .35)
    e = np.array(P.p('twin', 'head')[:2]); v = np.array(P.p('vargrim', 'head')[:2]); j = [q for q in chips(S, 90, None, (6, 46), 11, (95, 265), 1.7, sides=(3, 5), at=c + np.array((-.10, .0)) * w, reach=.75) if np.hypot(*(q.mean(0) - e)) > .19 * h and np.hypot(*(q.mean(0) - v)) > .10 * h]; pieces(S, j, '#ffd8f6', '#c832b0', '#3a0a4a', 1.4)
    finish(S, glow=.4, dim=.12, paper=.005); return P, S

@pic
def wide_fish():
    """Night on the open sea: the swell is still on the left, and on the right it gets up."""
    P, S = new('wide_fish'); w, h, u = S.w, S.h, S.u; X, Y = S.x / w, S.y / h
    whirl(S, (.80, .30), 2.0, .62, 7, ((0, '#050f24'), (.16, '#08203e'), (.34, '#10466a'), (.55, '#2a86a0'), (.75, '#8fd6cf'), (.92, '#e6faec'), (1, '#fff6cf')), reach=.95, thick=.8); S.dark('#0a1a36', step(.62, .18, X) * .92)
    o, A = figure(P, lit='#f4fff8', shade='#5682b4', deep='#22437a', rim='#d0fff2', outer=4.6, inner=2.0, fine=1.0, line='#04122a', sat=1.1); S.lay(o, A)
    crest(S, [(-.05, .90), (.20, .88), (.42, .92), (.62, .90), (.80, .78), (1.05, .60)], '#0f4a70', '#08284a', '#eefcf4', '#6fb4c6', deep=.075, seed=3, line='#041a36'); S.dark('#0a1c3a', step(.60, .20, X) * step(.70, .84, Y) * .85)
    drops(S, 46, (.45, .35, 1, .85), (2, 10), 4, way=120); finish(S, glow=.2, dim=.0); return P, S

PICS['cuculore_b'] = lambda: cuculore('cuculore_b')

# ---- the short way for all other monsters: a row of settings instead of a function
TONES = dict(day=dict(lit='#fffaee', shade='#8a86c8', deep='#4c4a92', rim='#fff2c0', line='#17183c'), dusk=dict(lit='#fff4e4', shade='#8a5a9c', deep='#4c2c6c', rim='#ffcf8a', line='#200e24'), night=dict(lit='#eef4ff', shade='#5a68c0', deep='#262a78', rim='#8feaff', line='#08082a'),
    fire=dict(lit='#fff4e2', shade='#8a4a8c', deep='#4a2262', rim='#ffc56a', line='#1e0a18'), ice=dict(lit='#fbffff', shade='#7a94d8', deep='#3a4a9c', rim='#d8fbff', line='#0e1a40'), wood=dict(lit='#fffbe2', shade='#5a8a90', deep='#245060', rim='#f2ffb0', line='#0c2224'))
def simple(name, place_, pal=None, much=.7, zoom=1.0, at=(.5, .5), n=9, tone='day', back=None, front=None, dim=.12, shine=.25, **how):
    P, S = new(name); place(S, place_, 5, n, zoom=zoom, at=at, pal=pal, much=much)
    if back: back(S, P)
    o, A = figure(P, **{**TONES[tone], **dict(outer=4.4, inner=2.0, fine=1.0, sat=1.15), **how}); S.lay(o, A)
    if front: front(S, P)
    finish(S, glow=shine, dim=dim); return P, S
def row(name, *a, **k): PICS[name] = lambda: simple(name, *a, **k)
row('vargrim', 'shrine_70_7', ((0, '#0a1230'), (.2, '#16285c'), (.45, '#2f5aa0'), (.7, '#86b4e0'), (1, '#f0fbff')), .8, tone='ice', back=lambda S, P: S.light('#cfeeff', streaks(S, 200, 30, (.1, .5), (1.5, 6), (.2, .1, 1.1, .8), 5) * .5),
    front=lambda S, P: pieces(S, chips(S, 60, None, (4, 26), 6, (150, 260), 1.8, at=(S.w * .5, S.h * .85), reach=.7), '#e8fbff', '#6f9ad8', '#122048'))

if __name__ == '__main__':
    out = K.get('out', HERE + ('/draft' if SMALL else '/../dir/T')); os.makedirs(out, exist_ok=True); W = dict(smite=1050, mirror=1050, wide_fish=1600)
    for n in [a for a in sys.argv[1:] if '=' not in a] or list(PICS):
        t = time.time(); P, S = PICS[n](); w = S.w // 2 if SMALL else W.get(n, 960); S.save(f'{out}/{n}.png', w); print('PICTURE', n, S.w, S.h, round(time.time() - t, 1), 's', flush=True)
