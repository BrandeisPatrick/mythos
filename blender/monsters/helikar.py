"""Helikar, Thrower of the Falling Star: a tall athlete in the middle of the throw, midnight and ivory, a closed helmet without a face, and in the raised
hand a comet whose tail closes the circle behind him. Cover monster of the Sports deck; replaces goalgrim and bullmitt (same values)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from human import *
from human import _helm_shape

IVORY, IVORY_D, IVORY_L = '#ece4d2', '#a99a8c', '#fffaf0'
NIGHT, NIGHT_D, NIGHT_L = '#1a2342', '#0b1022', '#40528a'
GOLD_ = ('#8a5a1c', '#d9a441', '#ffe6a0')
ICE, ICE_L = '#6fc4ff', '#e8fbff'


class Athlete(Human):
    paint = {}

    def finish(s, card=None, **kw):
        s._dress()
        for f in s._forms:
            f._dress()
        for g in s.parts:
            if g.mat in s.paint and not g.fx and not g.art and not getattr(g, 'keep', False):
                g.paint('#ffffff').surface('smooth').tile(*s.paint[g.mat][1:2], plain=True).brush(s.paint[g.mat][0])
        if '--trial' in sys.argv and card:
            card = dict(card, size=300)
        Monster.finish(s, card=card, **kw)


m = Athlete('helikar', 'Helikar, Thrower of the Falling Star', H=2.35, build=dict(mix=1.0, wide=1.10, legs=1.05, jaw=.4, heads=7.7, arm=1.0), deck='Sports', role='small', attribute='WATER',
            type='Warrior', level=4, atk=1600, defense=1600, accent='#8fd4ff', range='ranged',
            lore='He has thrown it once in every generation, and each time it took years to come back. Those who saw it go by called it a comet and made a wish.')
U, P, HC = m.U, m.P, m.HC
m.bone('walk', (0, 0, 0), (0, 0, .3), 'root')
m.bones['hips'] = (*m.bones['hips'][:2], 'walk')
K_ = 22.16 / U
m.hands(left=16, right=74, spread=.25)

# ---------------------------------------------------------------- the suit: one skin from neck to soles, drawn, not built
m.shell(lambda c: lo(c.headless, 140.6 - c.z, c.z - 6.5), .016, NIGHT, None, mat='cloth', relax=2)


def suit(t):
    x, y, z = t.wx * K_, t.wy * K_, 142 + (t.wz - (m.H - U)) * K_
    ax = np.abs(x)
    up = t.n[:, 2]
    t.paint(t.ramp((z - 10) / 130 + up * .22, [(0, NIGHT_D), (.45, '#141c38'), (.85, NIGHT), (1.2, NIGHT_L)]))
    d_iv = t.ramp((z - 10) / 130 + up * .2, [(0, IVORY_D), (.5, '#d8cdbd'), (.9, IVORY), (1.2, IVORY_L)])
    # one sweep of ivory: from the left hip across the breast into the throwing arm, and down the outside of the left leg
    arm = smoothstep(ax, 17.6, 18.4) * (z > 100)
    s_ = z - (117.5 - .92 * x + .012 * x * x)                                       # its lower edge
    w_ = 15.5 - .10 * x
    e = np.minimum(s_, w_ - s_)
    e = np.where(arm > .5, np.where(x < 0, 4., -4.), np.where(z > 84, e, -9))
    q_ = np.arctan2(x * np.sign(x) - 8.5, -y)                                         # round the leg, 0 = in front
    leg = 3.0 - np.abs(ax - 13.6 - .10 * (84 - z) * 0 - .8 * np.sin((z - 20) / 22)) * 1.0
    e = np.where((z < 92) & (x > 0), np.maximum(np.where(z > 84, e, -9), np.minimum(leg, (z - 40) * .35)), e)
    iv = t.soft(e * .01 * U / .2216 * .22, .004) if False else smoothstep(e, -.12, .12)
    t.paint(d_iv, iv).raise_(.004, iv)
    ln = np.exp(-((e - .05) / .30) ** 2) * (np.abs(e) < 1.2)
    t.paint(GOLD_[1], smoothstep(.34 - np.abs(e), -.08, .08)).raise_(.003, ln)
    # quiet seams that follow the muscles
    for d in (np.abs(ax - 5.2 - .10 * (z - 96)) + 9 * ((z > 124) | (z < 84) | (y > -2)), np.abs(x) + 9 * ((y < 0) | (z < 100))):
        t.shade(.35, smoothstep(.30 - d, -.1, .1), NIGHT_D).raise_(-.003, smoothstep(.35 - d, -.2, .2))
    # bands: knee, wrist
    for a_, b_, c_ in ((ax > 24, np.abs(ax - 57.0), GOLD_[1]), (ax > 24, np.abs(ax - 60.0), GOLD_[1])):
        t.paint(c_, smoothstep(.55 - b_, -.1, .1) * a_)
    boot_ = smoothstep(26.5 + 2.5 * np.cos(np.arctan2(y, ax - 9)) - z, -.15, .15)
    t.paint(t.ramp(z, [(0, IVORY_D), (12, '#d8cdbd'), (27, IVORY_L)]), boot_).raise_(.006, boot_).paint(NIGHT_D, z < 9.3)      # dark under the boots
    t.paint(GOLD_[1], smoothstep(.5 - np.abs(26.5 + 2.5 * np.cos(np.arctan2(y, ax - 9)) - z), -.1, .1))
    t.paint(NIGHT_D, smoothstep(1.7 - z, -.15, .15))
    t.shade(.45, smoothstep(1 - np.hypot(ax / 9, (z - 78) / 9), 0, .8) * (iv < .5), NIGHT_D).light(.10, smoothstep(up, .3, .9), '#cfe0ff').shade(.55, t.hollow, '#0a0a20')


m.paint['cloth'] = (suit, 'weave')

# ---------------------------------------------------------------- the helmet: one ivory shell, one dark visor, one fin that sweeps back. No eyes
F = Form(m, _helm_shape(m, keel=.030, muzzle=.045, wide=.98, brow=.02, top=.53, jaw=.26), 112, 60)
vz = lambda c: 150.6 + .10 * c.ax ** 1.2
F.shell(lambda c: lo(c.z - 139.4, 175 - c.z), .040, IVORY, None, mat='bone', relax=2)


def helmet(t):
    x, y, z = t.wx * K_, (t.wy - HC[1]) * K_, 142 + (t.wz - (m.H - U)) * K_
    ax, az = np.abs(x), np.arctan2(np.abs(x), -y)
    t.paint(t.ramp(t.n[:, 2] * .6 + (z - 140) / 40, [(-.5, IVORY_D), (.2, IVORY), (.9, IVORY_L)]))
    up_, lo_ = 154.6 + 2.6 * (az / 1.6) ** 2, 146.6 + 5.8 * (az / 1.6) ** 1.5 - 2.6 * np.exp(-(az / .22) ** 2)
    e = np.minimum(np.minimum(up_ - z, z - lo_), (1.52 - az) * 9)
    v_ = smoothstep(e, -.10, .10)
    t.paint(t.ramp(z, [(145, '#05070f'), (151, '#0d1830'), (155, '#2c4a86')]), v_).raise_(-.006, v_)
    t.light(.55, v_ * np.exp(-((z - 153.4 - .9 * az) / .55) ** 2) * smoothstep(az, 1.3, .3), '#a8d8ff')
    t.paint(GOLD_[1], smoothstep(.30 - np.abs(e + .30), -.08, .08)).raise_(.004, smoothstep(.34 - np.abs(e + .30), -.1, .1))
    d = np.abs(ax - 1.5 - .05 * (z - 150)) + 9 * (z < 155.5)
    t.paint(NIGHT, smoothstep(1.5 + .05 * (z - 150) - ax, -.1, .1) * (z > 155.6)).paint(GOLD_[1], smoothstep(.24 - d, -.08, .08))
    t.shade(.5, t.hollow, NIGHT_D)


m.paint['bone'] = (helmet, 'lacquer')
fin = extrude([(-.40, .30), (-.22, .50), (.04, .62), (.40, .64), (.86, .54), (1.50, .30), (.92, .42), (.56, .42), (.42, .28), (.36, .26), (.10, .46), (-.14, .42), (-.32, .26)], .050, bevel=.015)
fin.v[:, 1] *= np.clip(1.2 - np.maximum(fin.v[:, 0], 0) * .9, .25, 1)
fin.scale(U).rot(0, 0, 90)
fin.v[:, 0] *= 1
fin.p0 = fin.v.copy()
m.add(fin.move(*HC).paint('#ffffff').use('metal').surface('smooth').tile('brushed', plain=True).brush(lambda t: t.paint(t.ramp(t.n[:, 2] * .5 + t.z / U, [(0, GOLD_[0]), (.6, GOLD_[1]), (1.1, GOLD_[2])]))), 'head')
def collar(t):
    z = 142 + (t.wz - (m.H - U)) * K_
    t.paint(t.ramp(t.n[:, 2], [(-1, GOLD_[0]), (0, GOLD_[1]), (.9, GOLD_[2])])).shade(.4, t.hollow, NIGHT_D)


m.paint['metal'] = (collar, 'brushed')
g = lathe([(.335, -.10), (.365, -.06), (.350, .06), (.315, .20), (.290, .22), (.285, .16), (.30, .0), (.31, -.10)], 44, 3, 180)
g.warp(lambda v: v * A(1.0, 1.04, 1) + np.stack([0 * v[:, 0], 0 * v[:, 0], .10 * v[:, 1] - .16 * np.maximum(np.abs(v[:, 0]) - .1, 0)], 1))
m.add(g.scale(U).move(*(P['neck'] * A(0, 1, 1) + A(0, .02 * U, .02 * U))), bones=['chest', 'neck'], power=5)

# boots without toes, a smooth girdle, and a long front cloth with one golden line
m.shell(lambda c: lo(9.5 - c.z, c.foot + 30), .055, NIGHT_D, None, mat='hair', relax=60)
m.paint['hair'] = (lambda t: t.paint(t.ramp(t.n[:, 2] + t.wz * 2, [(-.6, NIGHT_D), (.4, '#141c38'), (1.2, NIGHT_L)])).shade(.5, t.hollow, NIGHT_D), 'leather')
m.shell(lambda c: lo(c.z - 82.5 + 3.2 * np.exp(-(c.ax / 5.5) ** 2) - .16 * c.ax, 100.5 - c.z, c.trunk + 2.5), .075, NIGHT, None, mat='face', relax=26)
m.paint['face'] = (lambda t: t.paint(t.ramp(t.n[:, 2] + .3, [(-.8, NIGHT_D), (.2, NIGHT), (1.1, NIGHT_L)])).paint(GOLD_[1], smoothstep(.55 - np.abs(142 + (t.wz - (m.H - U)) * K_ - 98.6), -.1, .1)).shade(.5, t.hollow, NIGHT_D), 'skin')

# ---------------------------------------------------------------- one long mantle from the left shoulder: midnight, ivory inside, a golden hem
m.cape((NIGHT_D, '#27345f'), length=4.9, width=1.02, flare=1.05, folds=4, trim=GOLD_[1], z=134.5, inside=IVORY, bones=5, hem=lambda u: 1 - .42 * smoothstep(-u, -.5, 1), off=.20)
for g in m.parts:
    g.keep = True                                                            # the mantle keeps its own colours
for q in (1,):                                                                # its clasp
    h = m.spot(q * 9.5, 131.5)
    if h is not None:
        g = lathe([(0, -.02), (.16, -.02), (.18, 0), (.16, .03), (.08, .055), (0, .06)], 28, 2, 180).scale(U).aim(h[0] + h[1] * .10 * U, h[1], (0, 0, 1))
        m.add(g.paint(GOLD_[1]).use('metal').surface('smooth').tile('brushed', plain=True), 'chest')

# ---------------------------------------------------------------- the comet: a heart of white gold in a shell of ice, and its tail
g_, a_, p_ = m.grip[-1]
BR = .150
BC = g_ + unit(p_) * BR * .62 + unit(g_ - P['wrist'] * A(-1, 1, 1)) * BR * .25
m.bone('comet', BC, BC + A(0, 0, .25), 'hand.R')


def star_(t):
    r = np.sqrt(t.x ** 2 + t.y ** 2 + t.z ** 2) + 1e-6
    a = t.noise(.10, 3, 3)
    t.paint(t.ramp(a, [(-1, '#58b8ff'), (-.1, '#bfeaff'), (.25, '#ffffff'), (.8, '#ffe9b0')]))


m.add(ball(BR, 26, 18).move(*BC).paint('#dff6ff').use('glow:#9fdcff').brush(star_), 'comet')
TAIL = 'fx_tail'
m.bone(TAIL, BC, BC + A(0, 0, .3), 'root')


def ribbon_(R0, a0, a1, w, y, al, cols, n=54, wob=0.):
    """A tapering band of light on a circle behind him; it begins at the ball (angle a0) and thins out to nothing."""
    v, f, c = [], [], []
    for i, k in enumerate(np.linspace(0, 1, n)):
        a = math.radians(a0 + (a1 - a0) * k)
        ww = w * (1 - k) ** .75 * (.55 + .45 * min(1, k * 8))
        r = R0 * (1 + wob * math.sin(k * 7))
        d = A(math.cos(a), 0, math.sin(a))
        for u, q in ((-1, 0.), (-.35, 1.), (.35, 1.), (1, 0.)):
            v.append(d * (r + u * ww) + A(0, y + .55 * k * (1 - .35 * k), 0))
            c.append((*(mix(cols[0], cols[1], k)), al * q * (1 - k) ** .8))
    for i in range(n - 1):
        for j in range(3):
            f.append((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4))
    return Geo(np.array(v), f, np.array(c), mat='fx', sharp=180)


TA = 137
RT = 1.42
bands = [ribbon_(RT, TA, TA - 300, .30, 0, .80, ('#dff4ff', '#4a9cf0')), ribbon_(RT * 1.0, TA, TA - 250, .11, -.03, .98, ('#ffffff', '#bfe6ff')), ribbon_(RT * 1.09, TA - 6, TA - 215, .06, .03, .9, ('#ffe9b0', '#8fd0ff'), wob=.012), ribbon_(RT * .90, TA - 8, TA - 230, .06, .05, .85, ('#e8fbff', '#5fb0ff'), wob=.014)]
rnd = np.random.default_rng(5)
sp_ = []
for i in range(22):
    k = rnd.uniform(.05, .8)
    a = math.radians(TA - 285 * k)
    r = RT + rnd.normal(0, .10)
    s_ = rnd.uniform(.012, .034) * (1.15 - k)
    sp_.append(ball((s_, s_, s_), 7, 5).move(math.cos(a) * r, .55 * k * (1 - .35 * k) + rnd.normal(0, .05), math.sin(a) * r).paint(ICE_L if i % 3 else '#ffe9b0', alpha=.9))

# ---------------------------------------------------------------- the stance: the throw at its highest tension
AN = P['ankle'][2]


def coil(low=.34, turn=64, lean=-20, back=(-1.15, 1.85, 1.15), lead=(.62, -2.75, .95), at=(0, 0), step=1.0, head=0.):
    """Drawn back like a bow: left foot and left hand towards the rival, the comet high behind the right shoulder."""
    p = m.fight(1, low, .98 * step, turn, 4, at)
    p['hips'] = dict(rot=(lean * .3, 5, -turn), loc=(at[0] * U, (.18 + at[1]) * U, -(.10 + .70 * low) * U))
    p['spine'] = (lean * .5, 7, 0); p['chest'] = (lean * .6, 8, -6)
    p['neck'] = (-lean * .5, -8, turn * .45); p['head'] = (-lean * .5 + head, -10, turn * .45)
    c = m._D(p, 'chest') @ Vector(P['chest'])
    m.place(p, 'leg.L', ((.34 + at[0]) * U, (-1.95 * step + at[1]) * U, AN), (.35, -1, .1), 4)
    m.place(p, 'leg.R', ((-.40 + at[0]) * U, (1.55 + at[1]) * U, AN), (-.95, -.75, .1), -66)
    m.place(p, 'arm.L', c + Vector(lead) * U, (.6, .1, -1))
    m.hold(p, -1, c + Vector(back) * U, (.1, -.75, .65), (-.05, -.55, .83), (-.7, .9, -.2))
    return p


READY = coil()
m.stance(READY)
D = m._D(READY, 'comet')
BW = A(*(D @ Vector(BC)))                                                  # where the comet stands in the stance
RT_ = 1.22                                                                # the circle is wide enough to frame all of him
CX = A(.06, 0, 1.28)
w_ = unit(A(BW[0] - CX[0], 0, BW[2] - CX[2]))
CX = BW * A(1, 0, 1) - w_ * RT_
ang = math.degrees(math.atan2(w_[2], w_[0]))
rot = ang - TA
g = bands[0]
for q in bands[1:] + sp_:
    g = g + q.use('fx')
g.scale(RT_ / RT).rot(0, -rot, 0).move(CX[0], BW[1], CX[2])
g.v += BC - BW                                                              # drawn at the bone's rest place, so that it follows the bone
m.add(g, TAIL, fx=True)


def follow(a, f):
    """The tail hangs on the comet, but stays upright and turns only a little with the throw."""
    if max(a.P.get(TAIL, (0, 0, (0, 0, 0)))[2]) > .01:
        a.put(TAIL, a.at('comet', BC), quat((0, 0, 0)), a.P[TAIL][2])


BIG = {TAIL: dict(scale=1)}
# ---------------------------------------------------------------- light of the throw
FL = A(0, -1.6, 1.75)
m.bone('fx_star', FL, FL + A(0, 0, .3), 'root')
m.add(ball(.24, 20, 14).move(*FL).paint('#ffffff', alpha=.95).use('fx'), 'fx_star', fx=True)
m.add(ball(.36, 20, 14).move(*FL).paint(ICE, alpha=.35).use('fx'), 'fx_star', fx=True)
for i, (r_, L_, al, c_) in enumerate(((.30, 3.2, .42, ('#dff4ff', '#4a9cf0')), (.14, 3.8, .8, ('#ffffff', '#bfe6ff')), (.09, 2.6, .7, ('#ffe9b0', '#8fd0ff')))):
    g = tube([FL + A(0, 0, 0), FL + A(0, L_ * .3, .02), FL + A(0, L_ * .7, .05), FL + A(0, L_, .08)], [r_, r_ * .7, r_ * .35, .004], 12, 5, cap='none')
    k = np.clip((g.v[:, 1] - FL[1]) / L_, 0, 1)
    g.col[:, :3] = mix(c_[0], c_[1], k)
    g.col[:, 3] = al * (1 - k)
    m.add(g.use('fx'), 'fx_star', fx=True)
HP = A(0, -6.6, 1.35)
for i, (R_, w_) in enumerate(((.95, .28), (.60, .20))):
    m.bone(f'fx_hit{i}', HP, HP + A(0, 0, .3), 'root')
    g = disc_ring(R_, w_, 56, ICE_L, ICE, 0, 0)
    g.col[:, 3] = np.repeat([0, .75, 0], len(g.v) // 3)
    m.add(g.rot(90, 0, 0).move(*HP), f'fx_hit{i}', fx=True)
m.bone('fx_floor', (0, -.1, .04), (0, -.1, .4), 'root')
g = disc_ring(1.25, .42, 64, ICE_L, ICE, 0, 0)
g.col[:, 3] = np.repeat([0, .55, 0], len(g.v) // 3)
m.add(g.move(0, -.1, .04), 'fx_floor', fx=True)
WP = A(0, -1.15, 1.35)
m.bone('fx_ward', WP, WP + A(0, 0, .3), 'root')
for R_, w_, al in ((1.25, .22, .8), (1.0, .10, .6)):
    g = disc_ring(R_, w_, 64, ICE_L, ICE, 0, 0)
    g.col[:, 3] = np.repeat([0, al, 0], len(g.v) // 3)
    m.add(g.rot(90, 0, 0).move(*WP), 'fx_ward', fx=True)
g = disc_ring(1.2, 1.2, 48, '#9fdcff', '#4a9cf0', 0, 0)
g.col[:, 3] = np.repeat([.30, .14, .05], len(g.v) // 3)
m.add(g.rot(90, 0, 0).move(*WP), 'fx_ward', fx=True)


def S(bone, *k):
    out = {max(k[0][0] - 1, 0): {bone: dict(scale=HIDDEN, loc=k[0][2] if len(k[0]) > 2 else (0, 0, 0))}}
    for q in k:
        out[q[0]] = {bone: dict(scale=q[1], loc=q[2] if len(q) > 2 else (0, 0, 0))}
    out[k[-1][0] + 1] = {bone: dict(scale=HIDDEN, loc=k[-1][2] if len(k[-1]) > 2 else (0, 0, 0))}
    return out


def J(*ds):
    out = {}
    for d in ds:
        for f, p in d.items():
            out.setdefault(f, {}).update(p)
    return out


breath = coil(.36, 65, -21, (-1.18, 1.88, 1.12), (.62, -2.75, .92))
m.play('idle', 96, {0: READY, 48: breath, 96: READY}, {0: BIG, 48: BIG, 96: BIG}, follow, loop=True)


def whip(turn, lean, hand, lead, low, at=(0, 0), step=1.0, flat_=False):
    p = m.fight(1, low, step, turn, lean, at)
    p['hips'] = dict(rot=(lean * .35, 0, -turn), loc=(at[0] * U, (-.10 + at[1]) * U, -(.10 + .7 * low) * U))
    p['spine'] = (lean * .5, 0, -turn * .1); p['chest'] = (lean * .6, 0, -turn * .15)
    p['neck'] = (-lean * .5, 0, turn * .5); p['head'] = (-lean * .6, 0, turn * .5)
    c = m._D(p, 'chest') @ Vector(P['chest'])
    m.place(p, 'leg.L', ((.30 + at[0]) * U, (-1.45 * step + at[1]) * U, AN), (.35, -1, .1), 6)
    m.place(p, 'leg.R', ((-.34 + at[0]) * U, (.92 + at[1]) * U, AN * (1.6 if flat_ else 1)), (-.7, -.8, .1), -40)
    m.place(p, 'arm.L', c + Vector(lead) * U, (.8, .6, -.6), quat((0, 0, 0)))
    m.hold(p, -1, c + Vector(hand) * U, (.3, -.3, .9), (0, -1, 0), (-.9, .2, .3))
    return p


deep = coil(.50, 78, -26, (-.95, 2.05, 1.0), (.50, -2.7, 1.25))
rel = whip(-8, 14, (-.55, -1.75, 1.75), (1.3, .20, -.55), .36, (0, -.25), 1.18)
thru = whip(-34, 34, (.75, -1.9, -1.0), (1.4, 1.2, -.10), .50, (0, -.40), 1.18, True)
hold_ = whip(-24, 24, (.55, -1.9, -.55), (1.4, 1.0, -.30), .42, (0, -.36), 1.18, True)
rise = coil(.32, 52, -10, (-1.2, 1.2, .90), (.90, -2.2, .30))
m.play('attack', 72, {0: READY, 12: deep, 16: deep, 22: rel, 27: thru, 40: hold_, 56: rise, 72: READY},
       J({0: {**BIG, 'comet': dict(scale=1)}, 14: {TAIL: dict(scale=1.05), 'comet': dict(scale=1.12)}, 20: {TAIL: dict(scale=1.0)}, 22: {TAIL: dict(scale=.55), 'comet': dict(scale=1)}, 23: {TAIL: dict(scale=HIDDEN), 'comet': dict(scale=.01)},
          48: {'comet': dict(scale=.01), TAIL: dict(scale=HIDDEN)}, 49: {TAIL: dict(scale=.05)}, 62: {'comet': dict(scale=1.05), TAIL: dict(scale=1)}, 72: {**BIG, 'comet': dict(scale=1)}},
         S('fx_star', (22, .7, (-.05, .5, .35)), (25, 1.05, (0, -.9, .2)), (32, 1.25, (0, -4.6, -.35)), (34, (.4, .4, .4), (0, -5.0, -.4))), S('fx_hit0', (32, .2), (40, 1.15), (45, (1.35, 1.35, .02))), S('fx_hit1', (34, .2), (42, 1.2), (47, (1.4, 1.4, .02)))), follow, hit=32)


def guard_(low, lift=0.):
    p = m.fight(1, low, .9, 30, 12)
    p['head'] = (-4, 0, 14)
    c = m._D(p, 'chest') @ Vector(P['chest'])
    m.place(p, 'arm.L', c + Vector((.20, -1.10, .35 + lift)) * U, (1, .2, -.7), quat((-70, 0, -30)))
    m.hold(p, -1, c + Vector((-.10, -1.05, -.10 + lift)) * U, (0, -.2, 1), (.2, -1, .2), (-1, .2, -.5))
    return p


G1_, G2_ = guard_(.46), guard_(.50, .03)
m.play('defend', 63, {0: READY, 9: G1_, 24: G2_, 39: G1_, 63: READY}, J({0: BIG, 6: {TAIL: dict(scale=.5)}, 9: {TAIL: dict(scale=HIDDEN)}, 40: {TAIL: dict(scale=HIDDEN)}, 41: {TAIL: dict(scale=.05)}, 54: {TAIL: dict(scale=1)}, 63: BIG},
       S('fx_ward', (9, .2), (14, 1), (37, 1), (42, (1.1, 1.1, .02)))), follow, guard=(8, 39))


def kneel():
    p = m.fight(1, .92, .72, 10, 26)
    p['hips'] = dict(rot=(12, 0, -10), loc=(0, .10 * U, -1.62 * U))
    p['head'] = (22, 0, 0); p['neck'] = (10, 0, 0)
    c = m._D(p, 'chest') @ Vector(P['chest'])
    m.place(p, 'leg.L', (.42 * U, -.95 * U, AN), (.3, -1, .4), 8)
    m.place(p, 'leg.R', (-.36 * U, 1.35 * U, AN * 1.5), (-.4, -1, -.3), -20)
    m.place(p, 'arm.L', c + Vector((.85, -.85, -.75)) * U, (1, .3, 0), quat((0, 0, 0)))
    m.hold(p, -1, c + Vector((-.35, -1.0, -1.15)) * U, (0, -1, .1), (0, 0, 1), (-1, .2, 0))
    return p


N0 = kneel()
high = coil(.06, 26, -8, (-.75, .25, 2.55), (1.5, -1.6, .2), step=.7)
m.play('summon', 69, {0: N0, 16: N0, 34: high, 46: high, 69: READY}, J({0: {'comet': dict(scale=.01), TAIL: dict(scale=HIDDEN)}, 9: {'comet': dict(scale=.01)}, 20: {'comet': dict(scale=1.0)}, 28: {TAIL: dict(scale=HIDDEN)}, 29: {TAIL: dict(scale=.05)}, 46: {TAIL: dict(scale=1), 'comet': dict(scale=1.1)}, 69: {**BIG, 'comet': dict(scale=1)}},
       S('fx_floor', (20, .2), (34, 1.2), (40, (1.4, 1.4, 1.4)))), follow)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=-36, pitch=-6, zoom=1.08, shift=(-.069, -.045)), soft=0)
