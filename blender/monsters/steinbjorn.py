"""Steinbjorn, the Ring that Opens: seven standing stones on one iron ring. They hang in the air like a shell round one cold light. Shut they are a wall; when they fly open, the light strikes.
Every stone turns on its own hinge at the ring (OPEN in run()), its rune is a part of its own and can go out and light up again.
"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from norse import *
from norse import _stitch

m = Beast('steinbjorn', 'Steinbjorn, the Ring that Opens', deck='Norse', attribute='EARTH', type='Rock', level=5, role='medium', atk=2000, defense=2400, accent='#3affc0', range='melee', reach=3.8,
          lore='Seven stones were set up to keep one light in, and on some nights they agree to let it out.')
m.aim, N = 0, 7
ROCK = [(0, '#0b1118'), (.35, '#1d2834'), (.65, '#3c4c5a'), (.88, '#71838f'), (1, '#a9bac4')]
FIRE, HOT, DEEP = '#3affc0', '#eafff8', '#04070b'
CORE = A(0, 0, 1.55)
bb = m.bone
bb('root', (0, 0, 0), (0, 0, .3)); bb('body', (0, 0, .55), (0, 0, 1.0), 'root'); bb('core', CORE, CORE + UP * .3, 'body'); bb('orbit1', CORE, CORE + UP * .3, 'core'); bb('orbit2', CORE, CORE + UP * .3, 'core')


def basalt(core, rad, size=.50, seed=1):
    """Dark broken rock: every plane its own tone, fine grain, pale chipped edges; the light of `core` shows in the cracks, strongest near it."""
    def fn(t):
        n = t.n; h = np.abs(np.sin(np.round(n[:, 0] * 5) * 12.9 + np.round(n[:, 1] * 5) * 78.2 + np.round(n[:, 2] * 5) * 37.7) * 43758.5) % 1; g3 = t.noise(.10, 7, 3)
        t.paint(t.ramp(np.clip(.36 + .34 * n[:, 2] - .12 * n[:, 0] + .22 * (h - .5) + .10 * g3 + .12 * t.noise(.6, 2), 0, 1), ROCK)).raise_(.010, g3)
        q = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - A(*core), axis=1); g = np.exp(-(q / rad) ** 2)
        d, rim, _ = t.cells(size, seed, on=(t.wx + .10 * t.noise(.25, 4), t.wy, t.wz + .10 * t.noise(.25, 5)), jitter=.95); c = rim / (.018 + .035 * g)
        t.shade(.85, smoothstep(c, 2.6, .8), DEEP).raise_(-.02, smoothstep(c, 2.2, 1.)).paint(FIRE, smoothstep(c, 1., .35) * smoothstep(g, .06, .30)).paint(HOT, smoothstep(c, .45, .1) * smoothstep(g, .2, .6)).light(.30, smoothstep(c, 5., 1.) * g, FIRE)
        t.shade(.5, t.hollow, DEEP)
    return fn


# ================================================================ the seven stones; number 0 stands behind, 3 and 4 in front, lower and further open
ST = []                                                                      # (bone, axis it turns about, degrees until it is shut, direction outwards)
for i in range(N):
    a = 2 * pi * i / N; f = .5 + .5 * cos(a - pi); out = A(sin(a), cos(a), 0)
    H = 2.95 - 1.12 * f + .15 * math.sin(i * 2.7); W0 = .53; lean = 24 + 17 * f; sk = (-1) ** i * .16; q = np.concatenate([[0, .06, .14], np.linspace(.22, .80, 9), [.86, .91, .955, 1]]); nq = len(q); rows = []
    wd = np.interp(q, [0, .10, .35, .80, .93, 1], [.30, .55, .95, .92, .74, .34]) * W0; th = np.interp(q, [0, .15, .6, 1], [.12, .24, .24, .13]); z = q * H
    off = .30 + np.tan(np.radians(lean)) * z * (1 - .46 * q ** 1.6); wob = np.random.default_rng(i).uniform(-.03, .03, (nq, 10)); SEC = [(-1, .10), (-.90, .62), (-.55, 1.0), (0, 1.15), (.55, 1.0), (.90, .62), (1, .10), (.72, -.45), (0, -.30), (-.72, -.45)]
    for j in range(nq):
        rows.append(np.array([(u * wd[j] * (1 + wob[j, k]), off[j] + v * th[j] + wob[j, k] * .5 - .10 * (u * wd[j]) ** 2, z[j] + wob[j, (k + 3) % 10] * .7 + sk * u * smoothstep(q[j], .72, 1.)) for k, (u, v) in enumerate(SEC)]))
    g = _stitch(rows, True, 24); p0 = g.v.copy(); S = Skin(g, far=2.5); ink = basalt(CORE, .62, .62, i + 2)
    turn = lambda p, a=a: np.stack([p[..., 0] * cos(a) + p[..., 1] * sin(a), -p[..., 0] * sin(a) + p[..., 1] * cos(a), p[..., 2] + .22], -1)
    b = bb(f's{i}', turn(A(0, .34, .10)), turn(A(0, .34, .50)), 'body'); ST.append((b, unit(np.cross(UP, out)), .74 * (math.degrees(math.atan2(off[-1] - .30, H)) + 19 * (1 - f)), out))
    g.v = turn(g.v); g.p0 = p0

    def stone_(t, H=H, i=i, ink=ink):
        ink(t); x, z_ = t.x, t.z; rr = np.hypot(t.wx, t.wy); nin = -(t.n[:, 0] * t.wx + t.n[:, 1] * t.wy) / np.maximum(rr, .01)
        ins = smoothstep(nin, .05, .45); dd = np.linalg.norm(np.stack([t.wx, t.wy, t.wz], 1) - CORE, axis=1)
        t.paint(t.ramp(np.clip(dd / 1.9, 0, 1), [(0, HOT), (.35, '#5fe9d8'), (.65, '#1d7f98'), (1, '#0f2c44')]), ins * .85)      # the inner side lies in the light
        P_ = Pad(t, x, z_, 1 - smoothstep(nin, -.35, .05))
        e = P_.line([(-W0 * .50, H * .22), (-W0 * .74, H * .45), (-W0 * .68, H * .70), (0, H * .82), (W0 * .66, H * .72), (W0 * .74, H * .45), (W0 * .50, H * .22)], .038); t.paint(PALE1, e).raise_(-.012, e)
        t.shade(.92, mark(t, P_, i, 0, H * .52, H * .36, 0, .15), DEEP).raise_(-.02, mark(t, P_, i, 0, H * .52, H * .36, 0, .13))      # the bed of the rune, dark: the rune itself lies in it
    m.add(dens(g.paint('#ffffff').use('stone').tile('stone', plain=True).brush(stone_), 1.), b)
    r_ = bb(f'r{i}', turn(A(0, float(np.interp(H * .52, z, off)) + .2, H * .52)), turn(A(0, float(np.interp(H * .52, z, off)) + .2, H * .52 + .3)), b); s = H * .36; ln, dots = MARKS[i % len(MARKS)]; rune = None
    for l in ln:
        l = l if len(l) > 2 else [tuple(A(*l[0]) * (1 - k) + A(*l[1]) * k) for k in (0, .33, .67, 1)]; Q = [S.ray((x * s, 0, H * .52 + (y - .5) * s), (0, 1, .0)) for x, y in l]; P = np.array([h + n_ * .004 for h, n_ in Q])
        t_ = tube(turn(P), [(.050, .022)] * len(P), 8, 3 if len(l) > 4 else 2, sharp=180, up=out); rune = t_ if rune is None else rune + t_
    for x, y in dots:
        h, n_ = S.ray((x * s, 0, H * .52 + (y - .5) * s), (0, 1, 0)); t_ = ball((.062, .03, .062), 12, 8).rot(0, 0, -math.degrees(a)).move(*turn(h)); t_ = Geo(t_.v, t_.f, sharp=180); t_.mat = rune.mat; rune = rune + t_
    m.add(dens(rune.paint('#ffffff').use('glow:' + FIRE).brush(lambda t: t.paint(t.ramp(np.where(np.abs(t.x) < .056, np.abs(t.x) / .050, .6), [(0, '#e4fff6'), (.42, '#a6ffe4'), (.80, FIRE), (1, '#1fc79a')]))), 1.8), r_)

# ================================================================ the iron ring with the endless line, the broken foot, the light and its two orbits
def ring_i(t):
    iron(t, np.full(len(t.p), .5)); a = np.arctan2(t.wx, t.wy); belt(t, (a / (2 * pi) + .5) * 2 * pi * .72, t.wz - .555, .125, 3, line=.022, deep=.018, count=(8, 2 * pi * .72), area=smoothstep(np.hypot(t.wx, t.wy), .63, .67))


m.add(dens(lathe([(.46, .32), (.64, .28), (.71, .40), (.74, .58), (.69, .76), (.56, .82), (.48, .60)], 56, 3, 180).paint('#ffffff').use('metal').brush(ring_i), 1.5), 'body')
rs = np.random.default_rng(5); F = rs.normal(size=(17, 3)); F /= np.linalg.norm(F, axis=1, keepdims=True); hh = rs.uniform(.66, .88, 17); foot = ball((1, 1, 1), 24, 16)
for _ in range(2):
    for n_, h in zip(F, hh): x = foot.v @ n_ - h; foot.v = foot.v - np.outer(np.maximum(x, 0), n_)
foot.scale(.70, .70, .54).move(0, 0, .20); k = smoothstep(foot.v[:, 2], .10, -.34)[:, None]; foot.v = foot.v * (1 - k * [.55, .55, 0]); foot.decimate(150); foot.sharp = 1
m.add(dens(foot.paint('#ffffff').use('stone').tile('stone', plain=True).brush(basalt((0, 0, .5), .62, .36, 6)), .9), 'body')
m.add(ball((.40, .40, .40), 28, 20).move(*CORE).paint('#ffffff').use('glow:#8ffbe8').brush(lambda t: t.paint(t.ramp(t.noise(.30, 3, 2) * .5 + .5, [(0, '#c8fff2'), (.5, '#f4fffc'), (1, '#ffffff')]))), 'core')
for n_, r, tl in (('orbit1', .62, (24, 14)), ('orbit2', .80, (-30, -22))):
    t_ = np.linspace(0, 2 * pi, 49); m.add(tube(np.stack([r * np.cos(t_), r * np.sin(t_), 0 * t_], 1), [.024] * 49, 8, 1, sharp=180).rot(tl[0], tl[1], 0).move(*CORE).paint('#ffffff').use('glow:' + FIRE).brush(lambda t: t.paint('#8ffbe8')), n_)
m.add(ball((.075, .075, .075), 14, 10).move(*(quat((24, 14, 0)).to_matrix() @ Vector((.62, 0, 0)) + Vector(CORE))).paint('#ffffff').use('glow:' + FIRE).brush(lambda t: t.paint(HOT)), 'orbit1')

# ================================================================ moves: OPEN(i, f) says how far a stone has turned: 0 as in the picture, 1 shut, below 0 further open
X = effects(m, hit=(0, -3.6, .5), ward=(0, -2.0, 1.5), R=1.35, big=1.1, ice=0, flakes=6)
lights(m, (0, -3.6, 0), 3, 2.4, 1.7)
fx_bone(m, 'fx_beam', CORE, UP)


def beam(L, r):
    """A lance of light along +Z: white core, soft hull, a point at its end."""
    out = None
    for w, c, al in ((1., FIRE, .42), (.62, '#8ffbe8', .75), (.30, '#ffffff', 1.)):
        k = np.array([0, .06, .22, .60, .88, 1.]); R = r * w * np.array([.55, .95, 1., .82, .55, .02]); a = np.linspace(0, 2 * pi, 14, endpoint=False); V = np.vstack([np.stack([q * np.cos(a), q * np.sin(a), 0 * a + L * z], 1) for z, q in zip(k, R)])
        F_ = [(j * 14 + i, j * 14 + (i + 1) % 14, (j + 1) * 14 + (i + 1) % 14, (j + 1) * 14 + i) for j in range(5) for i in range(14)]; g = Geo(V, F_, np.tile(np.append(rgb(c), al), (len(V), 1)), mat='fx', sharp=180); out = g if out is None else out + g
    return out


m.add(beam(3.2, .34).move(*CORE), 'fx_beam')
RUN = {}
one = lambda t: (lambda g: lambda f: float(g(f)[0]))(track({k: (v,) for k, v in t.items()}))


def run(a, f):
    for i, (b, ax, shut, out) in enumerate(ST):
        o = RUN['open'](i, f); odd = i % 2
        deg = -(shut + 1.5 - 2 * odd) * o if o > 0 else -34 * o
        a._set(b, Quaternion(Vector(ax), math.radians(deg)), Vector(out) * ((.05 + .24 * odd) * max(o, 0) + RUN.get('burst', lambda f: 0.)(f)))
        a._set(f'r{i}', sc=max(RUN['rune'](i, f), .001))


m.also.append(run)


def ps(at=(0, 0, 0), rot=(0, 0, 0), core=1., lift=0., spin=0., orbit=1.):
    e = (core,) * 3
    return {'body': dict(rot=rot, loc=at), 'core': dict(scale=e, loc=(0, 0, lift)), 'orbit1': dict(rot=(0, 0, spin), scale=orbit), 'orbit2': dict(rot=(0, 0, -.7 * spin), scale=orbit)}


m.stance({})
m.base = {}
HV = .16                                                                     # so high he hangs over the ground
STILL = ps(at=(0, 0, HV))
lit = lambda i, f: 1.
RUN.update(open=lambda i, f: 0., rune=lit)
if '--look' in sys.argv:
    for n, e in (('idle', dict(loop=True)), ('attack', dict(hit=5)), ('defend', dict(guard=(1, 9)))):
        m.move(n, 10, {0: STILL, 10: STILL}, **e)
else:
    IDLE = 120                                                               # the shell breathes, a slow wave goes round it; the light turns
    RUN.update(open=lambda i, f: .045 * (1 - math.cos(2 * pi * f / IDLE)) + .04 * sin(2 * pi * f / IDLE) * sin(2 * pi * i / N), rune=lit)
    m.move('idle', IDLE, merge({0: STILL, 30: ps(at=(0, 0, HV + .07), rot=(1.5, 0, 4), core=1.05), 60: ps(at=(0, 0, HV), core=.96), 90: ps(at=(0, 0, HV + .07), rot=(-1.5, 0, -4), core=1.05), IDLE: STILL},
                               {k * 30: {'orbit1': dict(rot=(0, 0, 90 * k), scale=1), 'orbit2': dict(rot=(0, 0, -90 * k), scale=1)} for k in range(5)}), loop=True, step=3)

    ATT, HIT, LAND = 86, 42, -1.05                                           # they shut, the light grows behind them; he leans over the enemy, and they fly open
    op = one({0: 0, 5: -.12, 15: .92, 30: .97, 37: .97, HIT - 1: -.95, HIT + 3: -1.12, 54: -.85, 68: -.15, ATT: 0})
    RUN.update(open=lambda i, f: op(f - .35 * (i % 3) if 5 < f < 36 else f), burst=one({0: 0, 37: 0, HIT: .16, 56: .10, 70: 0, ATT: 0}), rune=lambda i, f: 1 + .35 * max(0, 1 - abs(f - HIT) / 8))
    K = merge({0: STILL, 6: ps(at=(0, .06, HV - .05), spin=60), 16: ps(at=(0, .16, HV + .28), rot=(-8, 0, 0), core=.72, spin=260, orbit=.75), 28: ps(at=(0, LAND * .8, .95), rot=(34, 0, 0), core=.62, spin=620, orbit=.6), 36: ps(at=(0, LAND + .20, 1.08), rot=(50, 0, 0), core=.80, spin=860, orbit=.6),
               HIT: ps(at=(0, LAND - .10, .98), rot=(64, 0, 0), core=1.55, lift=.12, spin=1040, orbit=1.35), 48: ps(at=(0, LAND + .05, 1.0), rot=(60, 0, 0), core=1.25, lift=.05, spin=1130, orbit=1.2), 58: ps(at=(0, LAND + .20, .85), rot=(44, 0, 0), core=1.0, spin=1230), 72: ps(at=(0, LAND * .35, HV + .14), rot=(10, 0, 0), spin=1380), ATT: ps(at=(0, 0, HV), spin=1440)})
    MF = m.track(ATT, K)
    for f0, s in ((HIT - 3, (.25, .25, .05)), (HIT, (1.15, 1.15, 1.02)), (HIT + 4, (1.0, 1.0, 1.05)), (HIT + 9, (.55, .55, 1.05)), (HIT + 13, (.02, .02, 1.05))):
        p = MF(f0, 'core', CORE); d = unit(A(0, -3.6, .15) - p); ang = math.degrees(math.atan2(-d[1], d[2])); show(m, K, 'fx_beam', (f0, s, tuple(p - CORE), (ang, 0, 0)))
    for i in range(3):
        t = HIT + 2 * i; r = (0, 0, (0, 62, -58)[i]); show(m, K, f'fx_light{i}', (t, (.4, .5, .08), (0, 0, 0), r), (t + 6, (1., 1., 1.1), (0, 0, 0), r), (t + 17, (1.12, 1, 1.0), (0, 0, .1), tuple(A(*r) + A(0, 0, 14))), (t + 25, (1.2, 1, .06), (0, 0, .2), tuple(A(*r) + A(0, 0, 20))))
    blow(m, K, HIT, ice=False)
    m.move('attack', ATT, K, hit=HIT)

    DEF, GA, GB = 70, 14, 50                                                 # the stones slam shut, one after the other: nothing but wall
    RUN.update(open=(lambda op: lambda i, f: op[i](f))([one({0: 0, 4: -.10, 9 + .6 * i: 1.05, 13 + .6 * i: 1.0, 30: 1.0, 33: 1.06, 37: 1.0, 51 + .5 * i: 1.0, 62: .0, DEF: 0}) for i in range(N)]), burst=lambda f: 0., rune=lambda i, f: 1 + .4 * max(0, 1 - abs(f - 32) / 5))
    K = merge({0: STILL, 4: ps(at=(0, 0, HV + .08), core=1.1, spin=30), 13: ps(at=(0, .05, HV - .10), core=.55, spin=120, orbit=.5), 29: ps(at=(0, .05, HV - .08), core=.55, spin=180, orbit=.5), 33: ps(at=(0, .22, HV - .12), rot=(-7, 0, 0), core=.62, spin=200, orbit=.5), 40: ps(at=(0, .10, HV - .08), core=.55, spin=230, orbit=.5), GB: ps(at=(0, .05, HV - .08), core=.55, spin=270, orbit=.5), 61: ps(at=(0, 0, HV + .06), core=1.08, spin=330), DEF: ps(at=(0, 0, HV), spin=360)})
    guard_(m, K, GA, GB, 30)
    m.move('defend', DEF, K, guard=(GA, GB))

    SUM = 88                                                                 # a shut, dark thing comes up out of the ground; the runes light one after the other; then it opens
    R0 = [18 + 4.5 * i for i in range(N)]; order = [3, 4, 2, 5, 1, 6, 0]     # from the front round to the back
    op = one({0: 1.0, 54: 1.0, 57: 1.05, 64: -.30, 72: .06, SUM: 0})
    RUN.update(open=lambda i, f: op(f), burst=one({0: 0, 56: 0, 63: .10, 72: 0, SUM: 0}), rune=lambda i, f: (lambda k: float(np.interp(f, [k, k + 3, k + 7], [0, 1.45, 1.])))(R0[order.index(i)]))
    K = merge({0: ps(at=(0, 0, -3.7), core=.30, orbit=.3), 16: ps(at=(0, 0, -.42), rot=(0, 0, -50), core=.30, orbit=.3), 22: ps(at=(0, 0, HV - .02), rot=(0, 0, -30), core=.30, orbit=.3), 52: ps(at=(0, 0, HV + .20), core=.45, spin=90, orbit=.4), 57: ps(at=(0, 0, HV + .10), core=.35, spin=140, orbit=.4), 64: ps(at=(0, 0, HV + .16), core=1.45, lift=.08, spin=230, orbit=1.3), 74: ps(at=(0, 0, HV - .02), core=.94, spin=310), SUM: ps(at=(0, 0, HV), spin=360)})
    whirl(m, K, 4, 36, 1.2)
    show(m, K, 'fx_ring', (10, .3), (18, 1.3), (24, 1.6), (27, .02), (60, .02), (62, .3), (70, 1.7), (76, 2.0), (79, .02))
    for i in range(2):
        r = (0, 0, (0, 90)[i]); o = (0, 3.6, 1.2); t = 59 + 3 * i; show(m, K, f'fx_light{i}', (t, (.4, .5, .06), o, r), (t + 7, (.9, .9, 1.2), o, r), (t + 15, (1., .9, 1.1), o, r), (t + 24, (1.1, .9, .05), o, r))
    m.move('summon', SUM, K)
    RUN.clear(); RUN.update(open=lambda i, f: 0., rune=lit)


def card():
    m.move('card', 8, {0: STILL, 4: dict(STILL), 8: STILL}, soft=[])


m.card_pose = card
if __name__ == '__main__':
    m.finish(card=dict(clip='card', frame=4, yaw=0, pitch=13, zoom=1.0), ao_tint=NIGHT)
