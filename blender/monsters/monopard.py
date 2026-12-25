"""Monopard, Hunter in the Slipstream: a panther that is a glider. He hangs in the air at the top of a leap: a narrow black visor for a face, one long blade of fins
for a spine, lift rings like cuffs at the wrists, and from the forepaws three claws of light each, as long as his skull.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *
from racer import _away

VAR = int(os.environ.get('VAR', 0))
c = Car('monopard', 'Monopard, Hunter in the Slipstream', yf=-1.42, yr=1.40, track=(.66, .58), R=(.29, .30), wide=(.10, .10), pitch=(24, 6, 32)[VAR], rise=.62, number='7', fly=True, info_h=((.52, .60, .62)[VAR], .30),
        head=-1.05, skew=(-.02, -.16, .44), skew2=(.04, .22, .0), hip=((.42, -.80, 1.06), (.32, .86, 1.00)), knee=(.20, .26), attribute='WIND', level=4, atk=1900, defense=800, reach=3.8,
        lore='It hunts where the air has already been broken. The one in front hears nothing, sees a red dot in the mirror, and then the mirror is gone.')
SPINE = ['hips', 'chest']
# ---- the trunk: deep chest, a waist drawn up, short strong hips
tw = cv((-1.12, .28), (-.80, .45), (-.45, .44), (.10, .27), (.45, .23), (.85, .34), (1.15, .27), (1.34, .13))
tt = cv((-1.12, 1.26), (-.80, 1.46), (-.40, 1.42), (.15, 1.24), (.50, 1.24), (.88, 1.26), (1.15, 1.18), (1.34, 1.08))
tb = cv((-1.12, .80), (-.80, .56), (-.45, .58), (.10, .86), (.45, .96), (.85, .84), (1.15, .90), (1.34, .98))


def trunk(y):
    w, z, b = tw(y), tt(y), tb(y); h = z - b
    return creased([(0, b), (w * .50, b + .02), (w * .92, b + h * .34), (w, b + h * .62), (w * .66, b + h * .90), (w * .20, z), (0, z)], .035)


T = c.shell(trunk, -1.12, 1.36, 40, nose=(.10, 2.4, 1.05), tail=(.10, 2.4, 1.04), res=1)


def under(t):
    graphite(t)
    side = view(t, 'side')
    for y in (.16, .30, .44):
        k = side.ink([[(y, 1.00), (y + .05, 1.16)]], .034); t.paint(CYAN0, k).raise_(-.008, k); t.paint(CYAN, side.ink([[(y + .006, 1.02), (y + .045, 1.14)]], .014))


c.put(T, bones=SPINE, paint=under)


def spots(t, m, size=.19):
    """The leopard in the lacquer: a few broken rings of three sizes, only where m is."""
    u, v = t.p[:, 1] + t.p[:, 2] * .3, t.p[:, 2] + np.abs(t.p[:, 0]) * .8
    j = np.floor(v / size); su = u / size + (j % 2) * .5; i = np.floor(su)
    h = np.abs(np.sin(i * 12.9 + j * 78.2) * 43758.5) % 1
    d = np.hypot((su - i - .5) * size, v - (j + .5) * size); a = np.arctan2(v - (j + .5) * size, (su - i - .5) * size)
    r = .030 + .026 * h
    black(t, t.soft(.0125 - np.abs(d - r)) * t.soft(np.cos(3 * a + h * 20) + .7, .15) * m)


# plates: shoulder blades, ribs, hips
c.pad(T, [(-1.04, 1.20), (-.90, .84), (-.54, .70), (-.18, .90), (-.10, 1.12), (-.46, 1.32)], (1, 0, 0), lift=.05, dome=.05, bones=SPINE, trim=.017,
      paint=lambda t, V: roundel(t, View(t, (t.y + .60) * np.where(t.n[:, 0] < 0, -1, 1), t.z, np.ones(len(t.p))), (0, 1.02), .155, c.number))
c.pad(T, [(.56, 1.16), (.62, .98), (.96, .92), (1.24, 1.02), (1.16, 1.16), (.84, 1.22)], (1, 0, 0), lift=.045, dome=.04, bones=SPINE, trim=.017, paint=lambda t, V: spots(t, t.soft(1.1 - t.y, .05)))

# ---- the skull: a wedge, all front a black visor
HP, HA, HS = A(0, -1.22, 1.20), (27, 10, -8)[VAR], 1.62
hw = cv((-.74, .070), (-.56, .105), (-.34, .165), (-.10, .20), (.12, .15))
ht = cv((-.74, .015), (-.56, .055), (-.34, .125), (-.08, .17), (.12, .15))
hb = cv((-.74, -.070), (-.56, -.105), (-.30, -.165), (-.06, -.17), (.12, -.13))


def skull(y):
    w, z, b = hw(y), ht(y), hb(y)
    return creased([(0, b), (w * .55, b), (w * .94, b * .40), (w, z * .20), (w * .74, z * .78), (w * .28, z), (0, z)], .02)


SK = c.shell(skull, -.75, .13, 30, nose=(.06, 3., -.02), tail=(.07, 2.6, 0), res=1)
EYE = [(.110, .036), (.172, .062), (.176, .088), (.114, .060)]


def onhead(g, fn, bone='head', mirror=False, mat=None):
    g = g.copy(); g.p0 = g.v.copy(); g.v = c.at(g.v @ euler(HA).T * HS + HP)
    M = c.Rot @ euler(HA)

    def f(t):
        t.n = (t.n @ M).astype(np.float32); fn(t)
    if mat:
        g.use(mat)
    if g.surf is None and not g.mat.startswith('glow'):
        g.surface('smooth')
    if g.mat == 'bone':
        g.tile('leather', plain=True)
    return c.add(g.brush(f), bone, mirror=mirror)


def visor(t):
    graphite(t, '#090a0d', '#2a303a')
    t.light(.30, t.stripes(t.x * 1.2 + t.y * .5 - t.z * .4, .60, .12, soft=.01) * smoothstep(t.n[:, 2], .1, .5), '#9cc4e8')      # a pane of dark glass
    V = View(t, np.abs(t.x), t.z, smoothstep(-t.n[:, 1] + np.abs(t.n[:, 0]) * .4, .0, .2)); t.paint('#020304', V.poly(EYE, .028) * t.soft(-.12 - t.y))
    side = view(t, 'side')
    k = side.ink([[(-.70, -.030), (-.34, -.075), (-.10, -.050)]], .014); t.paint('#020304', k).raise_(-.008, k)      # the closed jaw: one clean joint
    for i in range(3):
        k = side.ink([[(-.24 + .06 * i, -.13), (-.20 + .06 * i, -.085)]], .016); t.paint(CYAN, k)


onhead(SK, visor, mat='bone')
L = c.patch(SK, dense(EYE, .03), (0, -1, 0), .008, .008, rings=2, res=1, sink=.02, steep=3)
onhead(L, lambda t: t.paint(t.ramp(_away(np.abs(t.x), t.z, [np.array(EYE + EYE[:1])]) / .010, [(0, '#ff5a12'), (.5, '#ffb03a'), (1, '#fff3cc')])), mirror=True, mat='glow:#ffb03a')


def headpad(outline, frm, lift, dome, trim=.013, paint=None):
    g = c.patch(SK, dense(outline, .05), frm, lift, dome, rings=3, res=1, sink=.02, steep=3)
    ax = int(np.argmax(np.abs(frm))); u, v = [k for k in range(3) if k != ax]; o = np.asarray(outline, float)

    def fn(t):
        V = View(t, t.p[:, u], t.p[:, v], np.ones(len(t.p))); shellcoat(t)
        if paint:
            paint(t, V)
        t.paint(BLACK, 1 - V.poly(o, -trim * 1.9)); t.paint(CYAN, (V.poly(o, -trim * .5) - V.poly(o, -trim * 1.5)).clip(0, 1))
    onhead(g, fn, mat='bone')


headpad([(0, -.60), (.05, -.50), (.075, -.30), (.13, -.05), (.07, .10), (-.07, .10), (-.13, -.05), (-.075, -.30), (-.05, -.50)], (0, 0, 1), .028, .02, paint=lambda t, V: black(t, t.soft(.016 - np.abs(t.x))))
sweepback = lambda t, y0, y1: (shellcoat(t, np.clip((t.y - y0) / (y1 - y0), 0, 1)), black(t, t.soft(y0 + (y1 - y0) * .16 - t.y, .02)), t.paint(t.ramp((t.y - y0 - (y1 - y0) * .55) / ((y1 - y0) * .45), [(0, LIME), (.5, CYAN), (1, '#ffffff')]), t.soft(t.y - y0 - (y1 - y0) * .56, .05)))
onhead(flame([A(.075, -.40, .105), A(.140, -.24, .150), A(.205, .02, .205), A(.27, .40, .36)], [.035, .055, .075, .004], .034, 6), lambda t: sweepback(t, -.40, .40), mirror=True, mat='bone')        # brow and ear in one blade
onhead(flame([A(.150, -.28, -.075), A(.200, -.08, -.10), A(.235, .14, -.10), A(.27, .38, -.03)], [.045, .070, .060, .004], .028, 5), lambda t: sweepback(t, -.28, .38), mirror=True, mat='bone')      # cheek
c.put(tube([A(0, -1.34, 1.15), A(0, -1.12, 1.13), A(0, -.90, 1.06)], [(.24, .24), (.30, .32), (.38, .42)], 18, 4).use('skin'), bones=['chest', 'head'], paint=lambda t: (graphite(t), t.paint('#050608', t.stripes(t.y, .07, .3)), t.raise_(-.008, t.stripes(t.y, .07, .3))))

# ---- the spine: a comb of blades that melts into one line from the neck to the tail
B_ = [(-1.06, 1.34, .84, .40), (-.62, 1.44, .98, .50), (-.10, 1.34, .94, .46), (.40, 1.24, .82, .36)]
for i, (y, z, L_, h) in enumerate(B_):
    g = flame([A(0, y, z - .10), A(0, y + L_ * .28, z + h * .30), A(0, y + L_ * .66, z + h * .62), A(0, y + L_ * 1.14, z + h * .98)], [h * .40, h * .52, h * .36, .004], .042, 6)
    c.put(g, 'chest' if y < -.2 else 'hips', paint=lambda t, y=y, L_=L_: sweepback(t, y, y + L_ * 1.14), mat='bone')

# ---- limbs: shells over dark joints, a lift ring as a cuff, a paw
c.rings(H=(.15, .16), blades=6, arms=False, tilt=((62, 0, 0), (-52, 0, 0)))
for n, (q, k) in SPOTS.items():
    a, kn, e = c.legs[n]
    m = a + (kn - a) * .5
    up_ = c.Rot @ A(0, 0, 1)
    if k == 0:
        c.segment(f'up{n}', [a - (kn - a) * .22, m, kn + (kn - a) * .05], [(.19, .26), (.20, .27), (.115, .13)], up=up_)
        c.segment(f'lo{n}', [kn, kn + (e - kn) * .45, e], [(.125, .145), (.155, .165), (.105, .105)], up=up_)
    else:
        c.segment(f'up{n}', [a - (kn - a) * .22, m, kn + (kn - a) * .05], [(.18, .33), (.19, .30), (.11, .13)], up=up_, paint=lambda t, k: spots(t, t.soft(k - .2) * t.soft(.75 - k)) if False else None)
        c.segment(f'lo{n}', [kn, kn + (e - kn) * .45, e], [(.115, .13), (.135, .145), (.090, .092)], up=up_)
    c.add(lathe([(0, -.150), (.11, -.145), (.13, -.09), (.13, .09), (.11, .145), (0, .150)], 16, 1, 60).rot(y=90).move(*kn).use('metal').surface('smooth').brush(chrome), f'lo{n}')
    d = (e - kn) / np.linalg.norm(e - kn)
    hub = c.hub[n]
    # the paw: a wedge of three knuckles
    pw = hub + d * .10
    fw = d if k == 0 else (d * .55 + c.Rot @ A(0, .2, -.7)); fw = fw / np.linalg.norm(fw)
    c.add(tube([pw - d * .06, pw + fw * .10, pw + fw * .22], [(.145, .10), (.19, .105), (.15, .060)], 12, 4, up=up_).use('bone').surface('smooth').tile('leather', plain=True).brush(graphite), f'hub{n}')
    # claws of light
    for i, x in enumerate((-.125, .0, .125)):
        s_ = c.Rot @ A(q, 0, 0); L_ = ((.92, .60, 1.05)[VAR] if k == 0 else .36) * (1 - .10 * abs(i - 1)); dn = -(c.Rot @ A(0, 0, 1))
        p = pw + fw * .17 + s_ * x
        P_ = [p, p + fw * L_ * .30 + s_ * x * .5 - dn * L_ * .09, p + fw * L_ * .66 + s_ * x * .9 - dn * L_ * .05, p + fw * L_ + s_ * x * .7 + dn * L_ * .16]
        g = tube(P_, [(.034, .080), (.038, .110), (.028, .080), (.003, .004)], 10, 5, up=dn, sharp=180)
        ln = float(np.ptp(g.p0[:, 2])); z0 = float(g.p0[:, 2].min())
        c.add(g.use('glow:' + CYAN).brush(lambda t, ln=ln, z0=z0: t.paint(t.ramp((t.z - z0) / ln, [(0, '#0a5a78'), (.12, '#25b4d4'), (.4, '#7cecfa'), (.8, '#d8fcff'), (1, '#ffffff')]))), f'hub{n}')

# ---- jets at the hips, a long tail that ends in a blade
c.pipe([(.17, .98, 1.02), (.20, 1.22, 1.03), (.21, 1.42, 1.06)], [.070, .085, .095], sides=16, res=3)
JET = [c.plasma('a', (.21, 1.40, 1.06), (0, 1, .05), .62, .078), c.plasma('b', (-.21, 1.40, 1.06), (0, 1, .05), .62, .078)]
TP = [(0, 1.28, 1.10), (0, 1.62, 1.12), (0, 1.96, 1.24), (0, 2.28, 1.46), (0, 2.54, 1.74)]
TB = c.chain('tail', [c.at(*p) for p in TP], 'hips')
c.put(tube(TP, [.10, .070, .058, .048, .040], 12, 5), bones=TB, paint=lambda t: (graphite(t), t.paint('#050608', t.stripes(t.y, .09, .3)), t.raise_(-.006, t.stripes(t.y, .09, .3))), mat='bone', power=4)
c.put(flame([(0, 2.46, 1.66), (0, 2.62, 1.88), (0, 2.78, 2.10), (0, 2.84, 2.46)], [.05, .15, .125, .003], .028), TB[-1], paint=lambda t: t.paint(t.ramp((t.z - 1.70) / .70, [(0, BLACK), (.18, LIME), (.55, CYAN), (1, '#ffffff')])), mat='bone')
c.effects(-4.1, R=.28, back=2, dust=4, wall=6, arc=1.6)
c.stance({})
TAIL = lambda a, n: [dict(bones=TB, axis='x', amp=a, cycles=n, lag=.13)]
c.drive('idle', 90, {0: {}, 22: dict(z=.07, p=2, hy=6, FLz=-.03, FRz=.04, RLy=.03), 45: dict(z=-.02, p=-2, hy=3, hp=3, FRz=-.05, FLz=.03), 68: dict(z=.06, p=1, hy=-7, FLz=-.02, FRz=.05, RRy=.04)}, loop=True, wave=TAIL(9, 2))
H = 36
K = {}
c.blow(K, H, .95); c.gust(K, 20, JET, 2.0, 14)
c.drive('attack', 70, {9: dict(y=.12, p=-4, hp=-4), 18: dict(y=.62, z=-.06, p=-18, hp=10, bp=-8, FLy=.35, FRy=.30, FLz=-.10, FRz=-.20, RLy=-.35, RRy=-.35), 24: dict(y=.1, z=.35, p=8, bp=6, hp=0, FLy=-.10, FRy=-.10, FRz=.25, RLy=.10, RRy=.05),
                       31: dict(y=-1.35, z=.70, p=10, yaw=14, r=10, tw=-6, FRz=.35, FRy=.10, FLz=.05, FLy=-.10, hp=-6), H: dict(y=-2.0, z=.10, p=-14, yaw=-12, r=-8, tw=8, bp=-6, FRz=-.45, FRy=-.10, FRx=.35, FLz=.10, FLy=.15, hp=4),
                       H + 6: dict(y=-2.0, z=.05, p=-10, yaw=-6, r=6, tw=-6, FLz=-.35, FLy=-.12, FLx=-.32, FRz=-.10, FRy=.15, FRx=.2), H + 14: dict(y=-1.75, z=.15, p=4, yaw=0, r=0, tw=0, bp=0, FLx=0, FRx=0, FLy=0, FRy=0, FLz=0, FRz=0, hp=0), 61: dict(y=-.2, z=.05, p=-2), 66: dict(y=.04)}, K, hit=H, wave=TAIL(14, 2))
K = {}
c.screen(K, 10, 24, .9); c.gust(K, 6, JET, 1.4, 10)
c.drive('defend', 60, {6: dict(p=4), 15: dict(y=.28, z=-.10, p=-20, bp=-10, hp=16, FLx=-.40, FRx=-.34, FLy=.18, FRy=.05, FLz=.06, FRz=.0, RLy=-.25, RRy=-.25), 28: dict(y=.30, z=-.06, p=-18), 42: dict(y=.28, z=-.10, p=-20, bp=-10, hp=16, FLx=-.40, FRx=-.34, FLy=.18, FRy=.05, FLz=.06, RLy=-.25, RRy=-.25), 53: dict(y=0, z=.05, p=3, bp=0, hp=-2, FLx=.02, FRx=-.02, FLy=0, FRy=0, RLy=0, RRy=0)}, K, guard=(14, 44), wave=TAIL(10, 2))
K = {}
c.gust(K, 2, JET, 2.0, 18)
c.drive('summon', 58, {0: dict(y=3.8, z=1.3, x=.8, yaw=-16, p=-14, r=16, RLy=.15, RRy=.15), 14: dict(y=1.0, z=.7, x=.35, yaw=-24, p=-8, r=20, FLy=-.10, FRy=-.10), 23: dict(y=-.05, x=0, z=-.05, yaw=8, r=-6, p=-16, bp=-8, hp=10, FLy=.25, FRy=.20, RLy=-.25, RRy=-.25), 32: dict(yaw=0, r=0, z=.25, p=14, bp=6, hp=4, FLy=-.08, FRy=-.10, FRz=.25, FLz=.08, RLy=.1, RRy=.1), 40: dict(z=.28, p=14, hp=6, FRz=.32, FLz=.12, hr=5), 50: dict(z=-.03, p=-3, bp=0, hp=-2, FRz=-.02, FLz=0, FLy=0, FRy=0, RLy=0, RRy=0, hr=0)}, K, wave=TAIL(12, 2))

if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=22, yaw=24, pitch=8, zoom=1.42, shift=(-.04, .02), fov=44), ao_tint='#101c26')
