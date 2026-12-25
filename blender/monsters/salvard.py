"""Salvard, engineer and medic of the deck Trooper: a mender's arm over his shoulder, a case in his hand."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from decks.trooper import *

m = Trooper('salvard', 'Salvard, Mender of the Line', '11', H=1.95, build='m', role='small', attribute='LIGHT', level=4, atk=1400, defense=1900, range='ranged',
            lore='He repairs whatever is brought to him, men and machines alike, with the same lamp and the same three words. The words are "stand up, soldier".')
U = m.U
SH = m.P['shoulder'][2] / U
CY = m.P['chest'][2]
m.armour(bulk=1.06, shoulder=.90, sweep=.55, helmet=dict(horn=.55, flare=1.8), hands=(125, 110))
m.tails(3.5, 1.7, .95, c=('#8f8566', BONE), inner=SUIT)
m.pack(w=.78, h=1.22, d=.34, z=-.02, y=.64, num=False, paint=lambda t, k, S: t.paint(BONE, Stencil(t, (0, .1 * k, .62 * k), (-1, 0, 0), size=.56 * k).text('11')))

# ---- the mender's arms: two thick bows from the pack, spread over him like a crab's; a lamp on the right, a clamp on the left
B0 = A(0, .98 * U, CY + .75 * U)
m.bone('boom', B0, B0 + UP * .4 * U, 'chest')
Pt = np.array([(-.58, 1.05, .60), (-1.25, 1.55, 1.75), (-2.05, 1.25, 2.85), (-2.50, .15, 3.05), (-2.40, -1.10, 2.55)]) * U + [0, 0, CY]
bow = tube(Pt, [.20 * U, .175 * U, .16 * U, .15 * U, .13 * U], 18, 7)


def bowp(t):
    z = t.z / U
    coat(t, None, None, 'olive')
    k = t.band(z, 1.55, .75); t.paint(BONE, k); t.paint(INK, Stencil(t, (0, 0, 0), size=U).on * 0)
    for e in (.62, .74, 2.35, 2.47):
        groove(t, t.band(z, e, .035))
    t.paint(YELLOW, t.band(z, .68, .06)); t.paint(YELLOW, t.band(z, 2.41, .06))


m.add(bow.use('bone').brush(bowp), 'boom')
lb = bow.copy(); lb.v[:, 0] *= -1; lb.f = [f[::-1] for f in lb.f]
m.add(lb.use('bone').brush(bowp), 'boom')
E_, D_ = Pt[-1], unit([.12, -.88, -.46])
lamp = pod([(-.22 * U, .15 * U, .15 * U), (.0, .24 * U, .24 * U), (.24 * U, .25 * U, .25 * U), (.34 * U, .15 * U, .15 * U), (.90 * U, .085 * U, .085 * U), (1.42 * U, .012 * U, .012 * U)], 30, 2.1, 1, .03 * U, None, (0, 0))


def lampp(t):
    z, r = t.z / U, np.hypot(t.x, t.y) / U
    coat(t, -.2 * U, .5 * U, 'bone', t.band(z, .06, .12), rims=(0, 1))
    e = t.soft((z - .33) * U); t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_D), (1, STEEL_L)]), e)                # a needle of steel, its point hot
    t.paint(t.ramp(z, [(.85, '#c9760f'), (1.4, '#ffd56a')]), t.soft((z - .92) * U)); groove(t, e * t.stripes(t.z + np.arctan2(t.x, t.y) * .02, .12 * U, .2) * (z < .85), .005, STEEL_D)
    groove(t, t.stripes(np.arctan2(t.x, t.y) * .3 * U, .10 * U, .22) * t.band(z, .06, .10), .005)


m.add(lamp.aim(E_, D_, UP).use('bone').brush(lampp), 'boom')
EL = E_ * [-1, 1, 1]
cl = pod([(-.20 * U, .15 * U, .15 * U), (.0, .24 * U, .24 * U), (.26 * U, .26 * U, .24 * U), (.36 * U, .18 * U, .18 * U)], 28, 2.6, 1, .03 * U, None, (0, 0))
m.add(cl.aim(EL, D_, UP).use('bone').brush(lambda t: (coat(t, None, None, 'bone', t.band(t.z, .06 * U, .14 * U)), groove(t, t.band(t.z, .24 * U, .02)))), 'boom')
for a in (1, -1):                                                         # two round jaws
    jw = sweep(spline(np.array([(a * .10, 0, .28), (a * .34, 0, .48), (a * .34, 0, .78), (a * .10, 0, .98)]) * U, 5), (a, 0, .2), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.13, .15, .07]) * U, .065 * U, 0, 12)
    jw.v = (jw.v - [0, 0, .28 * U]) * 1.7 + [0, 0, .28 * U]; jw.p0 = jw.v.copy()
    m.add(jw.aim(EL, D_, UP).use('metal').brush(lambda t: (steel(t), t.paint(YELLOW, t.soft(t.z - 1.12 * U)), groove(t, t.band(t.z, 1.10 * U, .02)))), 'boom')

# ---- the case in the left hand
CW, CH, CD = .62 * U, .44 * U, .17 * U
case = pod([(-CH, CW * .97, CD), (CH, CW * .97, CD)], 36, 5.5, 2, .05 * U, None, (0, 0))


def casep(t):
    coat(t, -CH, CH, 'bone', t.soft(-.20 * CH - t.z) * 0 + t.band(t.z, 0, .0), rims=(1, 1))
    for q in (1, -1):
        S = Stencil(t, (0, -q * CD * .9, 0), (q, 0, 0), size=U)
        t.paint(OLIVE, S.disc(0, -.02, .27)); t.paint(BONE, Stencil(t, (0, -q * CD * .9, -.02 * U), (q, 0, 0), size=.34 * U).sign())
        rivets(t, S, [(a * .50, b) for a in (1, -1) for b in (.30, .22, -.30, -.22)], .022)
        t.paint(INK, Stencil(t, (q * -.42 * U, -q * CD * .9, -.0 * U), (0, 0, 1), (-q, 0, 0), size=.10 * U).letters('503'))
    seam_ = t.band(np.abs(t.y), 0, .016); groove(t, seam_)
    for a in (-.34, .34):
        k = t.band(t.x, a * U, .11 * U) * t.soft(t.z - .55 * CH); t.paint(YELLOW, k).raise_(.006, k)


m.gun(case.rot(z=90).move(0, 0, -.62 * U).use('bone'), casep, 1, None)
m.gun(tube([(0, .24 * U, -.20 * U), (0, .22 * U, -.03 * U), (0, 0, .0), (0, -.22 * U, -.03 * U), (0, -.24 * U, -.20 * U)], .045 * U, 12, 5).paint(DARK).use('metal'), None, 1)

# ---- the mending iron in the right hand, on a hose
iron = barrel([(-.30 * U, .10 * U, .13 * U), (-.20 * U, .13 * U, .17 * U), (.50 * U, .13 * U, .17 * U), (.62 * U, .09 * U, .11 * U), (1.05 * U, .08 * U, .08 * U), (1.10 * U, .12 * U, .12 * U), (1.22 * U, .12 * U, .12 * U)], 24, 2.8, 1, .025 * U).move(0, 0, .20 * U)


def ironp(t):
    z = t.z / U
    coat(t, -.3 * U, 1.2 * U, 'olive', t.band(z, .36, .10), rims=(1, 0))
    k = t.soft((z - .56) * U); t.paint(t.ramp(t.n[:, 2], [(-1, STEEL_D), (1, STEEL_L)]), k)
    t.paint(YELLOW, t.band(z, .70, .06)); t.paint(BONE, t.soft((z - 1.08) * U)); t.paint(INK, t.soft((z - 1.215) * U + .001))
    for q in (1, -1):
        t.paint(BONE, flank(t, q, .06 * U, .18 * U).sign())


m.gun(iron.use('metal'), ironp)
m.gun(tube([(0, .02 * U, .06 * U), (0, .03 * U, -.32 * U)], [(.055 * U, .08 * U), (.05 * U, .075 * U)], 14, 3).paint(DARK).use('metal'))
hose(m, A(-.50 * U, .80 * U, CY + .10 * U), m.gun_at((0, .28 * U, .18 * U)), A(-.18, .25, -.55) * U, .050)

# ---- light: rings that travel, and a standing pane
LP = E_ + D_ * 1.45 * U
RG = []
for i in range(4):
    b = f'fx_pulse{i}'
    m.bone(b, (0, 0, 0), (0, -.2, 0))
    for R, w, al, c0, c1 in ((1., .30, .75, '#ffd98a', '#ffa92e'), (.62, .20, .45, '#ffe7b0', '#ffbf50')):
        g = disc_ring(R * .30, w * .30, 40, c0, c1, al, 0.).rot(x=90)
        m.add(g, b, fx=True)
    RG.append(b)
m.bone('fx_pane', (0, 0, 0), (0, 0, .3))
PR, PH_ = 1.12, 1.75
spot_ = lambda u, v: (PR * sin(u * 1.02), .30 - PR * cos(u * 1.02), v * PH_)


def ribbon(uv, w, al, c):
    """A clean strip on the pane."""
    uv = np.array(uv, float)
    d = np.gradient(uv, axis=0) * [PR, PH_]; d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([-d[:, 1] / PR, d[:, 0] / PH_], 1) * w / 2
    g = loft([[spot_(*q) for q in uv - n], [spot_(*q) for q in uv + n]], 1)
    g.paint(c).use('fx'); g.col[:, 3] = al
    return m.add(g, 'fx_pane', fx=True)


pane = loft([[spot_(u, v) for v in np.linspace(0, 1, 9)] for u in np.linspace(-1, 1, 29)]).paint('#ffb43a').use('fx'); pane.col[:, 3] = .13
m.add(pane, 'fx_pane', fx=True)
o = [(u, .0) for u in np.linspace(-.9, .9, 25)] + [(1, v) for v in np.linspace(.09, .91, 9)] + [(u, 1.) for u in np.linspace(.9, -.9, 25)] + [(-1, v) for v in np.linspace(.91, .09, 9)] + [(-.9, 0.), (-.86, 0)]
ribbon(o, .055, .85, '#ffdc92')
for i, v0 in enumerate((.14, .36, .58)):
    for q in (1, -1):
        ribbon([(q * u, v0 + .22 * u) for u in np.linspace(.0, .82, 15)], .045, .55, '#ffcf73')
m.dust(6, r=.12); m.shockring('ring', 1.0, .18, '#ffe3a0', '#ffb43a')


def pose(p, iron_at, iron_f, case_at, case_f=(0, -1, 0), boom=0.):
    m.wield(p, -1, iron_at, iron_f, pole=(-1, .7, -.5))
    m.wield(p, 1, case_at, case_f, (0, 0, 1), pole=(1, .5, -.3))
    p['boom'] = (boom, 0, 0)
    return p


def ready(b=0.):
    p = m.fight(1, .34 + .02 * b, 1.10, 10, 17 + b)                          # stooped under his load
    return pose(p, (-1.12, -1.25, SH - 2.35 + .03 * b), (.20, -1, .12), (1.48, -.42, SH - 2.62 + .02 * b), (.15, -1, 0), 3 * b)


READY = ready(); m.stance(READY)
m.play('idle', 90, {0: READY, 45: ready(1)}, loop=True, step=3)

K, T0 = {}, 20
CROUCH = pose(m.fight(1, .45, .95, 26, 14), (-.90, -.70, SH - 2.4), (.2, -1, -.2), (1.32, .25, SH - 2.6), (.2, -1, 0), -20)
SEND = pose(m.fight(1, .40, 1.05, 10, 10, (0, -.35)), (-.72, -1.85, SH - 1.15), (.06, -1, .02), (1.34, .30, SH - 2.5), (.3, -1, 0), 16)
HOLD = pose(m.fight(1, .38, 1.05, 12, 7, (0, -.30)), (-.74, -1.78, SH - 1.12), (.06, -1, .02), (1.34, .30, SH - 2.47), (.3, -1, 0), 13)
S0, E0 = np.array(m._D(SEND, 'boom') @ Vector(LP)) + A(0, -.1, 0), A(0, -6.3, 1.15)
for i, b in enumerate(RG):
    f = T0 + 4 * i
    r = (0, 0, math.degrees(math.atan2(E0[0] - S0[0], -(E0[1] - S0[1]))))
    show(K, b, (f, .5, tuple(S0), r), (f + 5, 1.1, tuple(S0 * .5 + E0 * .5), r), (f + 9, 1.8, tuple(E0), r), (f + 14, 2.6, tuple(E0), r), (f + 15, .01, tuple(E0), r))
show(K, 'fx_ring', (T0 + 9, .2, (0, -6.3, .04)), (T0 + 15, .8, (0, -6.3, .04)), (T0 + 26, 1.1, (0, -6.3, .04)), (T0 + 27, .01, (0, -6.3, .04)))
m.puff(K, T0 + 10, (0, -6.3, .2), .7, 6, 18, .5)
m.play('attack', 64, {12: CROUCH, T0: SEND, 36: HOLD, 44: HOLD}, K, step=1, hit=T0 + 9)

K, GA, GB = {}, 14, 46
KN = pose(m.kneel(8), (-.80, -1.0, SH - 2.75), (.1, -1, .3), (.98, -.55, 1.22), (.15, -1, 0), 10)
KH = pose(m.kneel(15, 10, .1), (-.80, -.95, SH - 2.9), (.1, -1, .3), (.98, -.55, 1.22), (.15, -1, 0), 4)
z0 = (0, -.55, .02)
show(K, 'fx_pane', (GA - 3, (.7, .7, .04), z0), (GA + 3, (1, 1, 1.02), z0), (29, (1, 1, 1), z0), (31, (1.03, 1.03, 1), z0), (37, (1, 1, 1), z0), (GB, (1, 1, 1), z0), (GB + 5, (.9, .9, .03), z0))
m.play('defend', 62, {GA: KN, 28: KN, 31: KH, 37: KN, GB: KN}, K, step=2, guard=(GA, GB))

K = {}
S1 = pose(m.fight(-1, .30, .9, 10, 10, (0, 1.5)), (-.95, .55, SH - 2.2), (.1, -1, -.1), (1.3, 1.1, SH - 2.5), (.1, -1, 0), -14)
S2 = pose(m.fight(1, .30, .9, 10, 8, (0, .5)), (-.95, -.40, SH - 2.2), (.1, -1, -.1), (1.3, .3, SH - 2.5), (.1, -1, 0), 6)
CHECK = pose(m.fight(1, .05, .72, 20, -3), (-.70, -1.25, SH - .75), (.55, -.75, .55), (1.48, -.10, SH - 2.40), (.15, -1, 0), 20)
CHECK['head'] = (6, 0, 0)
m.puff(K, 2, (0, 1.0 * U, 0), .6, 3, 14); m.puff(K, 16, (0, 0, 0), .6, 3, 14, first=3)
m.play('summon', 58, {0: S1, 15: S2, 30: CHECK, 40: CHECK, 58: READY}, K, step=2)

m.make(dict(clip='idle', frame=0, yaw=28, pitch=-6, zoom=1.08))
