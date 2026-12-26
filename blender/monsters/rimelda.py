"""Rimelda, Winterbow: the warrior who wears Frostvane. Scale mail and lacquer in the crimson of the dragon, its face plate and its crown of ice horns on
the closed helmet, its wing for a cape, and a bow of two ice horns that shoots splinters of the glacier."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from decks.dragon import *

E = ICE
m = Knight('rimelda', 'Rimelda, Winterbow', H=2.45, build='f', deck='Dragon', role='medium', attribute='WATER', type='Warrior', level=5, atk=2100, defense=1600, accent='#8fe8ff', range='ranged',
           lore='She asked the wyvern of the cape for one winter, and it gave her a scale. She has not been cold since, and the winters have not been late.')
U, P = m.U, m.P
human.Form.__init__.__defaults__ = (76, 44)
m.hands(left=150, right=95)
SK = m.axes(17)
FRONT_ = (E['k0'], E['k2'], E['k3'])

# ---------------------------------------------------------------- mail, breastplate, limbs
m.shell(lambda c: lo(c.headless, 140.6 - c.z, (1.04 - c.sh) * 37), .010, C2, None, mat='skin', relax=1, art=mail(SK, E, front=FRONT_, low=m.M(A(0, 0, .985))[2]))


def breast(t, k):
    x, y, z = t.wx, t.wy, t.wz
    zc = P['chest'][2]
    e = .30 * U - np.abs(x) * (1 + .0 * z) - .22 * np.maximum(zc + .75 * U - z, 0) * 0
    v = (z - zc) / U                                                                        # a keel of ice plates in the middle, wider above
    w = (.10 + .26 * sm(v, -.6, .9)) * U
    pm = t.soft(w - np.abs(x), .005) * (t.n[:, 1] < .1)
    t.shade(.8, t.band(w - np.abs(x), -.004, .026, .005) * (t.n[:, 1] < .1), INK)
    q = (v * 2.2 + np.abs(x) / U * 1.5) % 1
    t.paint(t.ramp(q, [(0, E['k1']), (.2, E['k2']), (1, E['k3'])]), pm).raise_(.010, pm * q)
    sign(t, (0, y.max(), zc + .42 * U), (0, 1, .1), size=.85 * U, col=E['k3'], edge=E['deep'], mirror=False)


bust = lambda c: 131.5 - c.z - .15 * np.maximum(c.ax - 8.0, 0) ** 1.35
m.shell(lambda c: lo(c.z - 109.5 + .5 * np.maximum(9 - c.ax, 0) * (c.y < 0), bust(c), c.trunk + 1), .040, C2, E['k2'], mat='bone', relax=14, trim_r=.012, art=lacquer(E, over=breast))
gaunt = lacquer(E, cols=(E['deep'], C0, C1, C2))
m.shell(lambda c: lo((c.fo - .16) * 24, (1.02 - c.fo) * 24, c.arm), .034, C2, E['k2'], mat='bone', lift=lambda c: .05 * smoothstep(c.fo, .55, .16), art=lacquer(E, lo_=P['wrist'][2], hi_=P['elbow'][2]))
m.shell(lambda c: lo(c.hand + 1.5, 60), .018, C0, None, mat='skin', relax=1, art=gaunt)


def greave(t, k):
    v = (P['knee'][2] - t.wz) / U
    x = np.abs(np.abs(t.wx) - np.interp(t.wz, [P['ankle'][2], P['knee'][2]], [P['ankle'][0], P['knee'][0]]))
    w = .16 * U * sm(v, 1.5, .1)
    pm = t.soft(w - x, .005) * (t.n[:, 1] < 0)
    q = (v * 2.4 - x / U * 2) % 1
    t.shade(.8, t.band(w - x, -.004, .022, .005) * (t.n[:, 1] < 0), INK)
    t.paint(t.ramp(q, [(0, E['k1']), (.2, E['k2']), (1, E['k3'])]), pm).raise_(.008, pm * q)


m.shell(lambda c: lo((c.sh + .06) * 37 + 3 * cos(np.arctan2(c.x * c.q - 8.5, -c.y)), (.97 - c.sh) * 37, c.leg), .044, C2, E['k2'], mat='bone', art=lacquer(E, over=greave))
dragon_shoe(m, E)
m.gorget((C0, C2), 1, E['k2'], point=2.6)
for q in (1, -1):
    dome(m, q, E, .48, 2)
dragon_helm(m, E, [([(.20, -.06, .44), (.26, .20, .74), (.31, .58, 1.02), (.38, 1.06, 1.16)], .088), ([(.34, .02, .30), (.52, .26, .46), (.68, .60, .56), (.80, .98, .54)], .066), ([(.40, .10, .06), (.58, .32, .08), (.70, .58, .04), (.78, .84, -.06)], .050)])


# ---------------------------------------------------------------- the wing as a cape, scale tassets


wing_cape(m, E, length=3.9, width=1.15, flare=1.9, panels=6, z_off=.20, over=ferns(E))


def tasset(t):
    r, rim, n = tiles(t, t.wx * 0 + np.arctan2(t.wx, -t.wy) / (2 * pi) * 18, (P['hips'][2] - t.wz) / (-.20 * U), 7)
    k = sm((P['hips'][2] + .3 * U - t.wz) / U, 0, 1.6)
    t.paint(t.ramp(k, [(0, C1), (.5, C2), (1, C2)])).shade(.6, rim, '#3a0424').light(.24, sm(r, .6, .95), '#ff7a58').raise_(.009, r)
    h = sm(k, .93, .97)
    t.paint(E['k2'], h * 0)


m.skirt(99.5, 1.35, .42, gap=1.0, pleats=6, deep=.03, col=(C1, C2), trim=E['k2'], inside=C0, line=False, off=.06, nb=8, seg=64)
[g for g in m.parts if g.mat == 'cloth'][-1].use('skin').surface('smooth').brush(tasset)
at = m.belt(101.0, .10, .06, C0, trim=E['k2'], thick=.03)
m.jewel(at, .085, E['k1'], E['k3'], 0, 1.2, 'hips')

# ---------------------------------------------------------------- the bow: two ice horns on a grip of scales, a string of light
G, AX, PN = m.grip[1]
FW = unit(np.cross(AX, PN))
bp = lambda a, f: G + (AX * a + FW * f) * U
hornp = horn((C1, E['k0'], E['k1'], E['k2'], E['k3'], E['k3']), 9)
TIP = 2.75
for s in (1, -1):
    pts = [bp(s * .18, .02), bp(s * .75, .20), bp(s * 1.45, .16), bp(s * 2.15, -.22), bp(s * TIP, -.40), bp(s * 3.0, -.20)]
    rr = np.array([(.085, .110), (.080, .145), (.065, .125), (.050, .090), (.034, .055), (.006, .006)]) * U
    m.add(tube(pts, rr, 14, 6, up=tuple(FW), sharp=180).use('bone').surface('smooth').brush(hornp), 'hand.L')
    for a, f, L in ((1.0, .28, .85),):                                      # two fins of the wing on its back
        g = petal(bp(s * a, f - .06), unit(AX * s * .55 + FW * .8), PN, L * U, .34 * U, 0, bud(10, .9, .5, .4), .03 * U, .1, 10, 0, .01 * U)

        def fin(t, L=L):
            t.paint(t.ramp(t.z / (L * U), [(0, C1), (.5, C2), (1, E['k3'])])).shade(.6, sm(np.abs((t.z / (L * U) * 5 + np.abs(t.x) * 9) % 1 - .5), .12, .04), C0)
        m.add(g.use('skin').surface('smooth').brush(fin), 'hand.L')
m.add(tube([bp(-.32, .04), bp(-.12, .0), bp(.12, .0), bp(.32, .04)], [.10 * U, .075 * U, .075 * U, .10 * U], 12, 4, sharp=180).paint(C1).use('skin').surface('smooth').brush(gaunt), 'hand.L')
NK = bp(0, -.40)
m.bone('nock', NK, NK + AX * .1, 'hand.L')
for s in (1, -1):
    k = np.linspace(0, 1, 9)[:, None]
    g = tube(bp(s * TIP, -.41) * (1 - k) + NK * k, .011 * U, 6, 1, sharp=180)
    q = np.append(np.repeat(np.linspace(0, 1, (len(g.v) - 2) // 6), 6), [0, 1])
    q = np.clip(((g.v - bp(s * TIP, -.41)) @ (NK - bp(s * TIP, -.41))) / np.sum((NK - bp(s * TIP, -.41)) ** 2), 0, 1)
    g.w = ('map', {'hand.L': 1 - q, 'nock': q}, 0)
    m.add(g.paint(E['k3']).use('glow:' + E['k2']))

# ---------------------------------------------------------------- posture
SH = P['shoulder'][2] / U


def ready(b=0.):
    p = m.stand(-1, turn=-18, wide=1.5, head=12)
    p['chest'] = (-3 - 2 * b, -5, 8)
    m.hold(p, 1, A(1.98, -.85, SH - .72 + .03 * b) * U, (.16, -.10, .98), (-.55, -.83, 0), (.5, .7, -.8))
    m.hold(p, -1, A(-1.02, -.22, SH - 2.05 + .02 * b) * U, (.5, -.7, .3), (.9, .4, 0), (-1, .5, .1))
    return p


READY = ready(); m.stance(READY)


def draw(pull, turn=62, aim=0., y=0., deep=.25):
    p = m.fight(1, deep, 1.0, turn, 2)
    p['head'] = (0, 0, turn * .46); p['neck'] = (0, 0, turn * .40)
    h = SH - .10 - .75 * deep
    m.hold(p, 1, A(.10, -2.15, h + aim) * U, (.10, 0, 1), (-1, -.05, 0), (.9, .2, -.5))
    m.hold(p, -1, A(.06, -2.10 + pull, h + .16 + aim * .2) * U, (.05, -.1, 1), (1, .1, 0), (-1, .5, .35))
    return p


IC = (E['k3'], E['k2'], '#4f9fd8')
fx_drop(m, 'fx_arrow', IC, 1.75, .115, shape='shard')
fx_drop(m, 'fx_trail', IC, 3.2, .15, .8)
fx_shards(m, 'fx_ice', IC, 9, .75, 1.45, 4)
fx_ring(m, 'fx_ring', IC, 1.0)
SH_ = [f'fx_s{i}' for i in range(5)]
for i, n in enumerate(SH_):
    fx_drop(m, n, IC, .42, .07, shape='shard')
for i in range(3):
    fx_shards(m, f'fx_wall{i}', IC, 5, .40, 1.55 + .45 * (i == 1), 20 + i, lean=.25)


def string(lo_, hi_):
    """The string follows her right hand from frame lo_ to hi_."""
    def run(a, f):
        g = a.at('hand.R', m.grip[-1][0]); r = a.at('hand.L', NK)
        k = float(smoothstep(f, lo_ - 2, lo_) * (f < hi_))
        d = r.lerp(g, k)
        if hi_ <= f < hi_ + 6:
            d = r + (r - a.at('hand.L', bp(0, 0))) * (-.35 * math.sin((f - hi_) * 2.1) * (1 - (f - hi_) / 6))
        a.put('nock', d)
        if lo_ - 1 <= f < hi_:
            b = a.at('hand.L', bp(.10, .1)); v = (b - g).normalized()
            q = Vector((0, -1, 0)).rotation_difference(v)
            a.put('fx_arrow', g + v * .86, q, min(1, max(.05, (f - lo_ + 1) / 5)))
    return run


m.play('idle', 90, {0: READY, 45: ready(1)}, m.blink({}, 30, 74), string(200, 201), loop=True, step=3)

ATT, REL, HIT = 66, 31, 38
K = {}
AIM = draw(1.90, aim=.02); HOLD_ = draw(2.0, 64, aim=.03, deep=.28); D0_ = draw(.32, 40, deep=.10)


def after(back, up, drop, deep, lean):
    """The arrow is off: the string arm flies back and open, the bow dips forward in the other hand."""
    p = m.fight(1, deep, 1.0, 70, lean); p['head'] = (0, 0, 34); p['neck'] = (0, 0, 30); h = SH - .10 - .75 * deep
    m.hold(p, 1, A(.10, -2.18, h - drop) * U, (.10, -.75 * min(1, drop * 2.2), 1), (-1, -.05, 0), (.9, .2, -.5))
    m.hold(p, -1, A(-.55, back, h + up) * U, (.2, .5, .8), (.9, .2, .3), (-.8, .7, .35))
    return p


LOOSE, L2 = after(1.05, .30, .16, .24, -7), after(.80, .02, .50, .20, -2)
A0 = A(.03, -1.0, SH - .3) * [U, 1, U]; T0 = A(0, -6.3, 1.0)
yw = math.degrees(math.atan2(T0[0] - A0[0], -(T0[1] - A0[1]))); pt = math.degrees(math.atan2(A0[2] - T0[2], 5.3))
way = lambda q: off(A0 + (T0 - A0) * q)
show(K, 'fx_trail', (REL, 1, way(.10), (pt, 0, yw)), *[(REL + i, (1, 1 + .05 * i, 1), way(.10 + .90 * (i / 7)), (pt, 0, yw)) for i in range(1, 8)], (HIT + 3, (.3, .5, .3), way(1.02), (pt, 0, yw)))
I0 = (0, -6.3, 0)
show(K, 'fx_ice', (HIT, (.6, .1, .6), off(I0)), (HIT + 4, 1.1, off(I0)), (HIT + 6, 1, off(I0)), (HIT + 12, 1, off(I0)), (HIT + 17, (1, .02, 1), off(I0)))
for i, n in enumerate(SH_):
    a = 2 * pi * i / 5; v = A(cos(a) * .9, sin(a) * .5 - .4, .7)
    show(K, n, (HIT, .5, off(T0), (-50, 0, math.degrees(a) + 90)), (HIT + 5, 1.2, off(T0 + v * .8), (-50, 0, math.degrees(a) + 90)), (HIT + 12, .05, off(T0 + v * 1.0 - UP * .5), (-50, 0, math.degrees(a) + 90)))
m.play('attack', ATT, {11: D0_, 22: AIM, REL - 1: HOLD_, REL + 3: LOOSE, HIT + 2: L2, 50: after(.35, -.7, .30, .12, 1)}, K, string(12, REL), step=1, hit=HIT)

DEF = 64
def guard(b=0.):
    p = m.fight(1, .75, .9, 30, 14)
    h = SH - 1.55
    m.hold(p, 1, A(.35, -1.35, h) * U, (.85, -.10, .45), (-.35, -.75, .3), (.9, .3, -.6))
    m.hold(p, -1, A(-.55, -1.0, h - .45 - .03 * b) * U, (.7, -.3, .4), (.3, -1, 0), (-.9, .4, -.5))
    return p


K = {}
for i in range(3):
    a = math.radians((i - 1) * 34); p = (1.75 * sin(a), .15 - 1.75 * cos(a), 0); q = 9 + 2 * abs(i - 1)
    show(K, f'fx_wall{i}', (q, (.6, .05, .6), off(p)), (q + 5, 1.06, off(p)), (q + 8, 1, off(p)), (46, 1, off(p)), (53, (1, .02, 1), off(p)))
m.play('defend', DEF, {11: guard(), 46: guard(1)}, K, string(200, 201), guard=(14, 46))


# ---- summon: she lands on one knee out of a fall of snow light, rises and lets the bow sing
def kneel(z=0., arms=0.):
    p = m.fight(1, .95, .85, 24, 20, at=(0, 0))
    p['hips']['loc'] = (0, .05 * U, -(1.05) * U)
    m.hold(p, 1, A(1.35, -.55, SH - 2.2 + arms) * U, (-.2, -.7, .55), (-.9, 0, -.3), (.9, .5, -.4))
    m.hold(p, -1, A(-.75, -.95, SH - 3.0 + arms) * U, (.1, -.5, -.8), (.9, -.3, 0), (-.9, .5, .1))
    return p


SUM = 64
K = merge({0: {'root': dict(loc=(0, .7, 2.9))}, 8: {'root': dict(loc=(0, .25, 1.35))}, 14: {'root': dict(loc=(0, 0, 0))}})
show(K, 'fx_ring', (14, .3, off((0, 0, .03))), (24, 1.6, off((0, 0, .03))), (30, 1.8, off((0, 0, -.05))))
show(K, 'fx_ice', (14, (.4, .05, .4), off((.0, .75, 0))), (19, .75, off((0, .75, 0))), (38, .72, off((0, .75, 0))), (45, (.7, .02, .7), off((0, .75, 0))))
FALL = ready(1); FALL['spine'] = (6, 0, 0)
m.play('summon', SUM, {0: FALL, 10: FALL, 15: kneel(), 28: kneel(arms=.05), 44: draw(.9, 40, aim=.55, deep=.05), 50: draw(1.0, 42, aim=.6, deep=.05), SUM: READY}, K, string(38, 53), step=1)

slim(m)
if __name__ == '__main__':
    m.finish(card=dict(clip='attack', frame=REL - 2, yaw=48, pitch=8, zoom=1.0), ao_tint='#3a1030')
