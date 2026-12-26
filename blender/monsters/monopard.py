"""Monopard, Hunter in the Slipstream: a flying racer of the future and nothing else. One needle, longer than all the rest of him, hung between two great rings
of light on swept wings; a canopy lit from inside, a fin like a blade, and one engine that is too big for him.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *
from racer import _away

c = Car('monopard', 'Monopard, Hunter in the Slipstream', yf=-1.0, yr=.95, track=(.5, 1.42), R=(.3, .84), wide=(.1, .1), pitch=5, rise=.42, number='7', fly=True, info_h=(.8, .86),
        head=-1.2, hip=((.30, -.70, .8), (.40, .70, .86)), knee=(.05, .05), attribute='WIND', level=4, atk=1900, defense=800, reach=3.8, accent=ICE,
        lore='It hunts where the air has already been broken. The one in front hears nothing, sees a red dot in the mirror, and then the mirror is gone.')
SPINE = ['hips', 'chest']
# ---- the needle
w_ = cv((-3.9, .012), (-3.2, .060), (-2.3, .125), (-1.4, .215), (-.6, .330), (.3, .430), (1.1, .440), (1.75, .36), (2.05, .33))
t_ = cv((-3.9, .705), (-3.2, .745), (-2.3, .815), (-1.4, .930), (-.6, 1.05), (.3, 1.16), (1.1, 1.18), (1.75, 1.12), (2.05, 1.10))
b_ = cv((-3.9, .690), (-3.2, .670), (-2.3, .625), (-1.4, .565), (-.6, .500), (.3, .460), (1.1, .480), (1.75, .56), (2.05, .62))
m_ = cv((-3.9, .698), (-2.3, .715), (-.6, .745), (1.1, .800), (2.05, .84))                                    # the chine: one sharp line from the point to the engine


def cut(y):
    w, z, b, m = w_(y), t_(y), b_(y), m_(y)
    return creased([(0, b), (w * .42, b + (m - b) * .04), (w * .90, m - (m - b) * .28), (w * 1.06, m), (w * .92, m + (z - m) * .16), (w * .56, z - (z - m) * .16), (w * .20, z), (0, z)], .022)


B = c.shell(cut, -3.9, 2.05, 76, nose=None, tail=(.05, 4., .86), res=1, sharp=40)


def skin(t):
    coat(t, NAVY)
    y, z, x = t.y, t.z, np.abs(t.x)
    w, m, top, bot = w_(y), m_(y), t_(y), b_(y)
    side = view(t, 'side'); up = smoothstep(t.n[:, 2], .15, .4)
    coat(t, GUN, t.soft(m - z, .004))                                           # below the chine: bare gunmetal
    coat(t, GUN, up * t.soft(w * .50 - x) * t.soft(-1.30 - y))                  # the back of the needle
    k = t.soft(-2.95 - y, .004); coat(t, IRON, k); t.paint('#dfeaf2', t.soft(-3.62 - y, .01))                # a tip of bright steel
    for y0 in (-2.95, -2.30, -1.62, -.12, .62, 1.30, 1.72):
        seam(t, t.band(y, y0, .012))
    f = (z - m) / np.maximum(top - m, .02); g = (z - bot) / np.maximum(m - bot, .02)
    seam(t, side.ink([[(-1.62, .86), (-.95, .92)], [(-.12, .98), (.62, 1.02), (1.30, 1.02)], [(.62, .60), (1.30, .62)], [(-1.2, .64), (-.12, .58), (.62, .60)]], .012))
    dots(t, y, z - (m - .055), .16, .009, smoothstep(np.abs(t.n[:, 0]), .3, .5) * t.soft(y + 2.8), '#9fb4c8')
    pinstripe(t, 0., .055)
    # the line of light that runs along the chine
    k = t.band(z, m + .020, .022) * smoothstep(np.abs(t.n[:, 0]), .1, .3) * t.soft(y + 2.9) * t.soft(1.9 - y)
    t.paint('#02050a', t.band(z, m + .020, .046) * smoothstep(np.abs(t.n[:, 0]), .1, .3) * t.soft(y + 2.95)); t.paint(t.ramp((y + 2.9) / 4.6, [(0, ICE1), (.5, ICE), (1, lit('#38a8e0'))]), k)
    for i in range(5):                                                          # intakes behind the canopy
        k = side.ink([[(.70 + .085 * i, .66), (.78 + .085 * i, .74)]], .030); seam(t, k, -.02)
    t.paint('#8aa0b8', side.text(TEAM, (-.78, .80), .055, .042, .17) )
    t.light(.20, t.noise(.05, 2, 5, stretch=(1, .08, 1)) * (y < -2.9), '#ffffff')


c.put(B, bones=['hips', 'chest', 'head'], paint=skin)
# ---- the canopy: the one core of light
cw_ = cv((-1.50, .02), (-1.15, .115), (-.65, .185), (-.15, .185), (.30, .12)); cz_ = cv((-1.50, .92), (-1.15, 1.10), (-.70, 1.275), (-.25, 1.325), (.30, 1.24))
C = c.shell(lambda y: [(cw_(y) * 1.05, t_(y) - .10), (cw_(y), t_(y) + (cz_(y) - t_(y)) * .30), (cw_(y) * .66, t_(y) + (cz_(y) - t_(y)) * .80), (0, cz_(y))], -1.50, .30, 30, nose=(.05, 2., .92), tail=(.05, 2., 1.18), res=4, sharp=180)


def canopy(t):
    k = (t.z - t_(t.y)) / np.maximum(cz_(t.y) - t_(t.y), .02)
    t.paint(t.ramp(k, [(-.1, '#ffffff'), (.04, ICE1), (.22, ICE), (.55, lit('#1c86c4')), (1, lit('#08223e'))]))
    t.light(.5, t.band(t.y + t.z * .8, .35, .07) + t.band(t.y + t.z * .8, .49, .025), '#ffffff')
    for y0 in (-1.02, -.18):
        t.paint('#04070c', t.band(t.y, y0, .030))


c.put(C.use('glow:' + ICE), bones=SPINE, paint=canopy)
# ---- the fin: a blade out of the back
FL, FT = [(0, -.02, 1.22), (0, .85, 1.52), (0, 1.75, 2.02), (0, 2.75, 2.62)], [(0, 1.70, 1.06), (0, 2.02, 1.32), (0, 2.42, 1.78), (0, 2.86, 2.60)]


def edge(t, V, line, w=.022, inn=.035):
    """A thin line of light just behind a leading edge."""
    d = _away(V.u, V.v, [line])
    t.paint('#02050a', t.soft(inn + w * 1.4 - d)); t.paint(ICE, t.band(d, inn, w)); t.paint(ICE1, t.band(d, inn, w * .35))
    return d


def fin(t):
    coat(t, NAVY); V = View(t, t.y, t.z, np.ones(len(t.y)))
    coat(t, GUN, V.poly([(.4, 1.0), (1.1, 1.0), (2.2, 2.05), (1.95, 2.1)]))
    seam(t, V.ink([[(1.20, 1.2), (1.72, 1.95)], [(1.72, 1.95), (2.35, 1.80)]], .012))
    t.paint(ICE1, view(t, 'side').text(c.number, (1.84, 1.62), .30, .20, .17))
    edge(t, V, [p[1:] for p in FL])


c.put(sheet(FL, FT, [.10, .085, .05, .008]), 'hips', paint=fin)
# ---- wings, rings, lances
RX, RY, RZ, RR = 1.42, .95, .86, .84
c.tilt = [(0, 0, 0), (34, 24, 0)]


def turbine_(t, r0, blades):
    r, a = np.hypot(t.x, t.y) / r0, np.arctan2(t.y, t.x)
    w = np.abs(((a / (2 * math.pi) * blades + r * .60) % 1) - .5) * 2
    t.paint(t.ramp(np.clip(1.0 - w * 1.0, 0, 1) * smoothstep(r, .15, .95), [(0, lit('#04121e')), (.35, DEEP), (.70, ICE), (1, ICE1)]))
    t.paint('#03070d', smoothstep(w, .70, .82) * smoothstep(r, .24, .30)); t.paint('#ffffff', t.band(r, .97, .05))
    t.paint('#0a0e14', t.soft(.27 - r, .01)); t.paint(ICE, t.band(r, .20, .035))


for n, q in (('RL', 1), ('RR', -1)):
    M = euler(34, q * 24, 0); e = A(q * RX, RY, RZ); H = .30; r0 = RR * .74
    prof = [(r0, -H * .40), (RR * .84, -H * .56), (RR * .97, -H * .30), (RR * 1.03, 0), (RR * .97, H * .34), (RR * .84, H * .56), (r0, H * .40), (r0 * .985, 0)]
    g = ring(0, 1, 48, section=creased(prof + prof[:1], .02), sharp=40)

    def shell(t):
        r = np.hypot(t.x, t.y); a = np.arctan2(t.y, t.x)
        n_ = t.n.copy(); coat(t, GUN)
        coat(t, NAVY, t.soft(np.abs(((a / (2 * math.pi) * 6) % 1) - .5) - .16, .004) * t.soft(r - RR * .80))
        seam(t, t.band(np.abs(((a / (2 * math.pi) * 6) % 1) - .5) * r, .16 * r, .012) * t.soft(r - RR * .78))
        dots(t, a * RR, t.z - H * .22, .14, .009, t.soft(r - RR * .9), '#9fb4c8')
        t.paint('#02050a', t.band(t.z, 0, .055) * t.soft(r - RR * .9)); t.paint(ICE, t.band(t.z, 0, .024) * t.soft(r - RR * .9))
        t.paint(ICE, t.soft(RR * .762 - r))
    d = lathe([(0, H * .55), (r0 * .16, H * .30), (r0 * .27, H * .12), (r0 * 1.01, H * .02), (r0 * 1.01, -H * .02), (r0 * .27, -H * .12), (r0 * .16, -H * .30), (0, -H * .55)], 30, 1, 60)
    for part, fn, bn, mt in ((g, shell, f'hub{n}', 'bone'), (d, lambda t: turbine_(t, r0, 13), f'wheel{n}', 'glow:' + ICE)):
        part.p0 = part.v.copy(); part.v = c.at(part.v @ M.T + e); part.use(mt)
        if mt == 'bone':
            part.surface('smooth').tile('leather', plain=True)
        c.add(part.brush(fn), bn)
    P = lambda x, y, z, q=q: (q * x, y, z)
    # the wing: root long on the hull, swept back over the ring's inner half
    WL, WT = [P(.26, -.95, .80), P(.55, -.25, .80), P(.92, .30, .86)], [P(.30, 1.55, .84), P(.55, 1.45, .84), P(.92, 1.42, .74)]

    def wing(t, L=WL):
        coat(t, NAVY); V = View(t, np.abs(t.x), t.y, np.ones(len(t.x)))
        coat(t, GUN, V.poly([(.3, .55), (.95, .75), (.95, 1.5), (.3, 1.6)])); seam(t, V.ink([[(.3, .55), (.95, .75)], [(.62, .1), (.66, 1.5)]], .012))
        edge(t, V, [(abs(p[0]), p[1]) for p in L])
    c.put(sheet(WL, WT, [.20, .15, .09]), 'hips', paint=wing)
    # the lance outside of the ring: it points where the needle points
    o = A(q * (RX + .74), RY, RZ - .33)
    LL, LT = [o + A(q * .02, -2.55, .06), o + A(q * .05, -1.3, .07), o + A(q * .06, -.2, .05), o + A(q * .02, 1.75, .30)], None
    g = tube([o + A(-q * .10, -2.75, .10), o + A(-q * .02, -1.7, .05), o + A(q * .03, -.55, .02), o + A(q * .02, .35, .02), o + A(-q * .06, 1.65, .20)], [(.006, .006), (.050, .075), (.085, .150), (.080, .140), (.006, .010)],
             section=creased([(0, 1), (.8, .25), (1, 0), (.8, -.25), (0, -1), (-.8, -.25), (-1, 0), (-.8, .25), (0, 1)], .1)[1:-1], res=6, up=(0, 0, 1), sharp=40)

    def lance(t, y0=float(o[1])):
        k = t.y - y0
        coat(t, NAVY); coat(t, GUN, t.soft(k + .62) * t.soft(.42 - k)); [seam(t, t.band(k, x, .012)) for x in (-1.5, -.62, .42)]
        coat(t, IRON, t.soft(-1.5 - k)); t.paint('#dfeaf2', t.soft(-2.40 - k, .02))
        t.paint(ICE, t.band(t.n[:, 2], .0, .30) * t.soft(k + 1.45) * t.soft(-.66 - k) * (np.abs(t.n[:, 0]) > .5)); t.paint(ICE, t.soft(k - 1.30, .03))
    c.put(g, f'hub{n}', paint=lance, mat='bone')
    # small winglets that stand on the lances
    TL, TT = [o + A(0, -.10, .08), o + A(q * .10, .50, .42), o + A(q * .22, 1.22, .92)], [o + A(0, .95, .10), o + A(q * .10, 1.08, .42), o + A(q * .22, 1.34, .90)]

    def tip(t, L=TL):
        coat(t, NAVY); edge(t, View(t, t.y, t.z, np.ones(len(t.x))), [tuple(p[1:]) for p in L], .02, .03)
    c.put(sheet(TL, TT, [.07, .05, .008], 10), f'hub{n}', paint=tip)
    # canards near the point
    KL, KT = [P(.09, -2.62, .715), P(.34, -2.20, .70), P(.62, -1.72, .66)], [P(.13, -2.02, .72), P(.36, -1.82, .70), P(.63, -1.62, .66)]

    def canard(t, L=KL):
        coat(t, GUN); edge(t, View(t, np.abs(t.x), t.y, np.ones(len(t.x))), [(abs(p[0]), p[1]) for p in L], .016, .024)
    c.put(sheet(KL, KT, [.045, .032, .006], 9), 'chest', paint=canard)
    # a gun-like intake under each shoulder
    g = tube([P(.36, -1.02, .60), P(.42, -.40, .57), P(.42, .60, .58), P(.36, 1.55, .66)], [(.085, .070), (.135, .11), (.135, .11), (.06, .05)], 16, 5, cap='flat', sharp=60)
    c.put(g.use('metal'), SPINE[0], paint=lambda t: (coat(t, IRON), [seam(t, t.band(t.y, y, .014)) for y in (-.70, -.05, .60)], t.paint('#020305', t.soft(-1.0 - t.y, .006)), t.paint(ICE, t.band(t.y, -.94, .016))))
c.tint = True
# ---- the engine
g = lathe([(.30, 0), (.40, .05), (.43, .22), (.40, .46), (.34, .62), (.31, .62), (.33, .40), (.26, .12), (0, .10)], 36, 2, 50).rot(x=-90).move(0, 1.96, .86)


def bell(t):
    coat(t, IRON); r = np.hypot(t.x, t.z - .86); a = np.arctan2(t.z - .86, t.x)
    k = t.stripes(a, 2 * math.pi / 18, .12) * t.soft(t.y - 2.18); seam(t, k)
    t.paint(t.ramp((t.y - 2.2) / .4, [(0, '#3a3f4a'), (.5, '#6a5a78'), (.8, '#8a6a4a'), (1, '#c8a070')]), .55 * t.soft(t.y - 2.24, .05)); t.paint(ICE, t.band(t.y, 2.10, .022))
    t.paint(t.ramp(r / .33, [(0, '#ffffff'), (.6, ICE), (1, DEEP)]), t.soft(.325 - r) * (t.n[:, 1] > -.9) * t.soft(t.y - 2.0))


c.put(g.use('metal'), 'hips', paint=bell)
JET = [c.plasma('main', (0, 2.50, .86), (0, 1, .02), 1.5, .27), c.plasma('a', (.36, 1.52, .66), (0, 1, .02), .5, .05), c.plasma('b', (-.36, 1.52, .66), (0, 1, .02), .5, .05)]
c.cloud = ('#8d939c', '#eef1f4')
c.effects(-4.3, R=.26, back=2, dust=5, wall=6, arc=1.7, cols=(lit('#1c86c4'), ICE, ICE1, '#ffffff'))
c.cardfx = True
c.stance({})
c.keep = dict(r=9)                                                              # he always leans a little into the next bend


def turn(L, n):
    return {}


c.drive('idle', 90, {0: {}, 22: dict(z=.06, r=-5, p=1.2), 45: dict(z=-.03, r=3, p=-.8), 68: dict(z=.05, r=6, p=.8)}, loop=True)
H = 36                                                                          # a corkscrew: he turns once about his needle, bores on through him with a second turn, and jerks himself out again
K = {}
c.gust(K, 14, JET, 2.4, 22)
c.graze(K, H, (0, -5.5, .95), (0, -1, .1), 1.6, spread=.6)
c.drive('attack', 72, {8: dict(y=.35, p=-3, r=-6), 17: dict(y=.80, p=-5, z=.10, r=-22), 24: dict(y=.20, r=50, p=-2, z=.40), 29: dict(y=-.70, r=195, z=.45), 33: dict(y=-1.35, r=312, p=-5, z=.24), H: dict(y=-1.75, r=351, p=-6, z=.04, spinR=2), H + 4: dict(y=-2.35, r=470, p=-6, z=.06), H + 8: dict(y=-2.45, r=590, p=-3, z=.16), H + 13: dict(y=-1.55, r=690, p=9, z=.42, spinR=3), H + 19: dict(y=-.75, r=732, p=6, z=.26), 64: dict(y=-.04, r=721, p=0, z=.02, spinR=4), 72: dict(r=720, spinR=4)}, K, hit=H, step=1)
K = {}
c.screen(K, 11, 24); c.gust(K, 8, JET, 1.3, 8)
c.drive('defend', 62, {7: dict(p=3, z=.05), 16: dict(yaw=-52, r=-66, z=.42, p=4, y=.15), 28: dict(yaw=-56, r=-70, z=.47, y=.18, spinR=2), 43: dict(yaw=-53, r=-66, z=.42, p=4, y=.15, spinR=3), 54: dict(yaw=2, r=5, z=.03, p=-1, y=0), 62: dict(spinR=3)}, K, guard=(15, 45))
K = {}
c.gust(K, 1, JET, 2.6, 18)
c.drive('summon', 62, {0: dict(y=4.6, x=-.9, z=1.5, r=-52, p=-6, yaw=14), 14: dict(y=1.4, x=-.35, z=.6, r=-40, p=-2, yaw=9), 26: dict(y=-.45, x=0, z=.12, r=10, p=14, yaw=0), 36: dict(y=-.05, z=.25, r=4, p=11), 46: dict(y=.03, z=.0, r=-3, p=-2), 55: dict(y=0, z=.03, r=1, p=.5)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='attack', frame=22, yaw=31, pitch=-7, zoom=1.37, shift=(-0.003, -0.052), fov=44), ao_tint=hull('#0a1422'))
