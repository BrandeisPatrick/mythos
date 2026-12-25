"""Endurion, Watchman of the Long Night: an endurance prototype. Flat as a ray, wheels under four high shoulders, a drop of dark glass for a cockpit, a fin
down the spine and a wing over the whole width. It fights from afar with its headlights: two beams that meet on the target.
"""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from racer import *

c = Car('endurion', 'Endurion, Watchman of the Long Night', yf=-1.30, yr=1.26, track=(.86, .86), R=(.41, .45), wide=(.32, .40), pitch=6, rise=.05, number='24',
        head=-1.05, hip=((.52, -.72, .46), (.50, .70, .46)), knee=(.17, .15), attribute='LIGHT', level=6, atk=2300, defense=2100, range='ranged',
        lore='While the others sleep it is still driving. It has seen every hour of the night twice, and what it looks at has no hour left to hide in.')
ww = cv((-2.16, .90), (-1.9, 1.00), (-1.30, 1.08), (-.6, 1.02), (.3, 1.00), (1.26, 1.10), (2.05, 1.04))
zs = cv((-2.16, .50), (-1.85, .70), (-1.30, .93), (-.65, .70), (.2, .66), (.75, .80), (1.26, .99), (2.05, .86))
zv = cv((-2.16, .50), (-1.7, .52), (-1.0, .62), (-.3, .74), (.6, .80), (2.05, .80))
zb = cv((-2.16, .42), (-1.90, .40), (-1.86, .30), (-.7, .18), (1.6, .18), (2.05, .42))


def body(y):
    w, s, v, b = ww(y), zs(y), zv(y), c.arch(y, zb(y), (.08, .08))
    v = min(v, s + .02) if y < -1.9 else v
    b = min(b, s - .10)
    m = b + (s - b) * .5
    return [(w - .11, b + .02), (w - .01, b), (w + .01, m), (w - .05, max(s - .06, b + (s - b) * .80)), (w - .20, s), (w - .40, s * .80 + v * .20), (w - .52, v + .01), (w * .3, v), (0, v)]


B = c.shell(body, -2.16, 2.05, 84, nose=(.24, 3.2, .44), tail=(.10, 5., .64), res=3, dense=((c.yf, .6), (c.yr, .6)))
cz = cv((-.98, .62), (-.60, .92), (-.15, 1.14), (.25, 1.18), (.9, 1.04), (1.7, .84))
cw_ = cv((-.98, .34), (-.4, .50), (.2, .50), (.9, .34), (1.7, .16))


def pod(y):
    w, z = cw_(y), cz(y)
    return [(w + .05, .56), (w + .02, .56 + (z - .56) * .4), (w * .86, .56 + (z - .56) * .78), (w * .5, z - .015), (0, z)]


G = c.shell(pod, -.98, 1.70, 40, nose=(.10, 2.2, .60), tail=(.10, 2., .72), res=4)
EYE = [(.60, .505), (.75, .495), (.915, .54), (.915, .635), (.78, .665), (.63, .575)]
LID = [(.57, .530), (.75, .600), (.93, .650), (.92, .715), (.77, .720), (.59, .615)]
c.eye(B, EYE, pupil=(.75, .560), r=.044, lid=LID, dome=.035)


def livery(t):
    lacquer(t, .2, 1.0)
    side, hood, deck = view(t, 'side'), view(t, 'hood', -1.30), view(t, 'deck', 1.62)
    top, a = smoothstep(t.n[:, 2], .1, .4), np.abs(t.x)
    # cream blade: starts as the whole nose, narrows to a stripe that runs to the tail
    half = np.interp(t.y, [-2.2, -1.75, -1.0, 2.1], [.95, .52, .30, .30])
    t.paint(WHITE, t.soft(half + .03 - a) * smoothstep(t.n[:, 2] - t.n[:, 1], .0, .2)); black(t, t.soft(half - a) * smoothstep(t.n[:, 2] - t.n[:, 1], .0, .2))
    roundel(t, hood, (0, -.02), .25, c.number)
    # fender vents: rows of louvres over each wheel
    for y0 in (c.yf + .05, c.yr):
        for q in (1, -1):
            vents(t, View(t, t.x * q, t.y - y0, hood.seen), (.87, 0), 5, .20, .026, .062)
    # flanks: carbon sill, stripes, number, name
    k = t.soft(.33 - t.z + .06 * (t.y > 5), .006) * smoothstep(np.abs(t.n[:, 0]), .2, .4)
    carbon(t, k, .055); white(t, t.band(t.z, .348, .020) * smoothstep(np.abs(t.n[:, 0]), .3, .5))
    s = side.poly([(.42, .37), (.54, .37), (.70, .74), (.58, .74)]) + side.poly([(.60, .37), (.65, .37), (.81, .74), (.76, .74)])
    black(t, s)
    roundel(t, side, (.18, .52), .145, c.number)
    black(t, side.text('TORVANE', (-.32, .50), .09, .065))
    panel(t, side.ink([[(-.72, .66), (-.70, .37)], [(.36, .64), (.38, .37)]], .012))
    for q in (1, -1):
        panel(t, deck.ink([[(q * .56, .9), (q * .56, -.3)]], .013))
    chequers(t, deck, -.24, .085, 2, top * t.soft(1.0 - a))
    b = view(t, 'back')
    t.paint('#0c0d10', b.poly([(-.9, .44), (.9, .44), (.9, .56), (-.9, .56)]))
    c.socket(t)


def bubble(t):
    lacquer(t, .5, 1.2)
    y, z = t.y, t.z
    scr = t.soft(np.minimum(y + .92, .12 - y + (z - .9) * .6), .008) * t.soft(z - .655, .006)
    q = view(t, 'side').poly([(-.02, .72), (.10, 1.03), (.40, 1.06), (.62, .98), (.52, .72)])
    glass(t, np.clip(scr + q, 0, 1), .6, 1.15)
    V = view(t, 'deck', .5)
    roundel(t, V, (0, -.04), .20, c.number)
    f = view(t, 'face')
    white(t, V.poly([(-.05, -.3), (.05, -.3), (.03, -1.1), (-.03, -1.1)]))


c.put(B, paint=livery)
c.put(G, bones=['hips', 'chest'], paint=bubble)


def fin(t):
    lacquer(t, .7, 1.4)
    s = view(t, 'side')
    black(t, s.text('REDLINE', (1.38, 1.06), .115, .085))
    black(t, s.ink([[(.70, 1.13), (1.30, 1.27), (2.02, 1.36)]], .035))


c.put(extrude([(.62, 1.06), (1.30, 1.27), (2.02, 1.37), (2.08, .80), (1.5, .80), (.9, .92)], .035, .010).rot(z=90).warp(lambda v: v * [-1, 1, 1]).use('bone'), 'hips', paint=fin)


def wing(t):
    lacquer(t, .9, 1.4)
    V = view(t, 'deck', 2.02)
    black(t, V.text('REDLINE', (-.50, 0), .13, .09)); black(t, V.text('GUMMOR', (.50, 0), .13, .09))
    black(t, t.soft(t.y - 2.13) * (np.abs(t.x) < .98))
    s = smoothstep(np.abs(t.n[:, 0]), .6, .8)
    chequers(t, view(t, 'side', 0), 1.12, .06, 2, s)


w = block((1.98, .34, .045), bevel=.018).rot(x=9).move(0, 2.02, 1.27)
for q in (1, -1):
    w = w + block((.035, .52, .50), bevel=.014).move(q * 1.0, 1.98, 1.12)
c.put(w.use('bone'), 'hips', paint=wing)
c.lamp(B, [(.66, .66), (.98, .66), (.98, .74), (.66, .74)], bars=4)
# ---- splitter jaw
jw = cv((-2.32, .84), (-2.05, .98), (-1.80, 1.02))
J = c.shell(lambda y: [(0, .14), (jw(y) * .7, .14), (jw(y), .16), (jw(y) + .02, .23), (jw(y) - .03, .30), (jw(y) - .10, .295), (jw(y) * .6, .24), (0, .24)], -2.34, -1.76, 18, nose=(.18, 3.5, .22), tail=(.08, 2.5, .22), res=4)
c.jaw(-1.62, .36, 22)


def chin(t):
    lacquer(t, .1, .32)
    carbon(t, t.soft(.185 - t.z), .05); white(t, t.band(t.z, .198, .016) * (t.n[:, 1] < .3))
    t.paint('#1a0508', t.soft(t.n[:, 2] - .5, .05) * t.soft(.80 - np.abs(t.x)) * t.soft(t.y + 2.20))
    black(t, view(t, 'face').text('ZUNDRA', (0, .255), .05, .055))


c.put(J, 'jaw', paint=chin)
c.maw(.82, -1.96, .22, .50, slat=.05)
c.teeth([(-.80, -1.92, .425), (-.62, -2.06, .425), (0, -2.12, .425), (.62, -2.06, .425), (.80, -1.92, .425)], 13, .075, .11, big=lambda k: .8 + .5 * math.exp(-((k - .7) / .15) ** 2))
c.tub(.62, -1.80, 1.95, .20, .50)
c.tub(.92, -.74, .66, .20, .50, ['hips', 'chest'])
c.wheels('GUMMOR', ('slick', 'slick'), leg=.058, seg=44, spokes=7)
END = A(0, -6.2, 1.3)
c.effects(-6.2, R=.32, arc=1.5, high=1.3)
BEAM = []
for q, n in ((1, 'L'), (-1, 'R')):                                              # two soft beams, widest at the target, clear at the rim
    p = c.at(q * .71, -2.02, .60)
    d = END - p; L_ = np.linalg.norm(d); d /= L_
    b = c.fx('beam' + n, p, d, 1.); BEAM.append(b)
    s1 = np.cross(d, UP); s1 /= np.linalg.norm(s1)
    for ax in (s1, np.cross(s1, d)):                                            # two crossed sheets, clear at the rims
        Y = np.linspace(0, 1, 15)
        v = np.vstack([p + np.outer(Y * L_, d) + np.outer((.10 + .55 * Y) * w, ax) for w in (-1, -.5, 0, .5, 1)])
        al = np.concatenate([a * .55 * smoothstep(Y, 0, .10) * (1 - .7 * smoothstep(Y, .6, 1)) for a in (0, .45, 1, .45, 0)])
        f = [(j * 15 + i, j * 15 + i + 1, (j + 1) * 15 + i + 1, (j + 1) * 15 + i) for j in range(4) for i in range(14)]
        c.add(Geo(v, f, np.column_stack([np.tile(rgb('#ffe2a0'), (75, 1)), al]), mat='fx', sharp=180), b)
c.fx('halo', END, (0, -.3, 1)); c.fx('halo2', END, (0, -.3, 1))
for n, R0, R1, c0, c1, al in (('halo', .55, .95, AMBER, '#ffe9b8', .75), ('halo2', 1.0, 1.25, '#9cc40a', LIME, .6)):
    v, f, col = [], [], []
    for i in range(49):
        a = i * math.pi / 24
        for r, x in ((R0, 0), ((R0 + R1) / 2, 1), (R1, 0)):
            v.append((r * math.cos(a), 0, r * math.sin(a))); col.append((*mix(c0, c1, r / R1), al * x))
    f = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(48) for j in (0, 1)]
    c.add(Geo(v, f, np.array(col), mat='fx', sharp=180).rot(x=-28).move(*END), 'fx_' + n)

c.stance({})
c.drive('idle', 96, {0: {}, 26: dict(hy=9, by=3, h=-.015, steer=6), 40: dict(hy=9, by=3, jaw=.25, hp=2), 48: dict(lid=0), 52: dict(lid=1), 56: dict(lid=0), 72: dict(hy=-9, by=-3, h=.012, steer=-6, jaw=.05, hp=0)}, loop=True, shake=.003)
H = 40
K = {}
c.burn(K, 6, 4, 14, 1.4, .8, .4)
for b in BEAM:
    show(K, b, (29, .05, (0, 0, 0)), (32, .4, (0, 0, 0)), (H, 1, (0, 0, 0)), (H + 8, 1, (0, 0, 0)))
    K[H + 14] = K.get(H + 14, {}); K[H + 14][b] = dict(scale=(.02, 1, .02), loc=(0, 0, 0)); K[H + 15] = {b: dict(scale=HIDDEN, loc=(0, 0, 0))}
show(K, 'fx_halo', (H - 1, .3, (0, 0, 0)), (H + 5, 1.1, (0, 0, 0)), (H + 14, 0, (0, 0, 0)))
show(K, 'fx_halo2', (H + 2, .3, (0, 0, 0)), (H + 8, 1.1, (0, 0, 0)), (H + 17, 0, (0, 0, 0)))
smoke_out(K, c.f_dust, H, lambda i: ((i - 2.5) * .3, -.3, .1), 16, .5, .9)
spark_out(K, c.f_sp, H)
c.drive('attack', 74, {8: dict(h=.02, hy=0), 18: dict(y=.30, h=-.08, p=-4, hp=-6, lid=1, jaw=0), 27: dict(y=.34, h=-.09, p=-4, hp=-6, lid=1), 31: dict(y=.0, h=.04, p=9, hp=5, bp=3, lid=0, jaw=.7, ff=.3), 36: dict(y=-.20, p=10, hp=6, jaw=1), H: dict(y=-.12, p=11, hp=6, h=.05, bp=3, ff=.3), H + 9: dict(y=.0, p=8, hp=4, jaw=.8), H + 18: dict(y=.06, p=-2, h=-.05, hp=-2, bp=0, ff=0, jaw=.1), 66: dict(y=0, p=1, h=.01)}, K, hit=H)
K = {}
c.screen(K, 12, 26, 1.)
c.drive('defend', 64, {7: dict(h=.03, p=2), 16: dict(h=-.13, p=-6, y=.15, lid=.85, jaw=0, hp=-2, FLx=.10, FRx=-.10, RLx=.08, RRx=-.08), 24: dict(h=-.14, y=.17, lid=.7, spinR=1), 36: dict(h=-.12, r=1.5, lid=.8, spinR=2), 45: dict(h=-.13, p=-6, y=.15, r=0, lid=.8, hp=-2, FLx=.10, FRx=-.10, RLx=.08, RRx=-.08, spinR=3), 56: dict(h=.03, p=2, y=0, lid=0, hp=1, FLx=0, FRx=0, RLx=0, RRx=0)}, K, guard=(15, 47))
K = {}
for b in BEAM:
    K.setdefault(29, {})[b] = dict(scale=HIDDEN); K.setdefault(34, {})[b] = dict(scale=(.7, .30, .7)); K.setdefault(42, {})[b] = dict(scale=(.7, .30, .7)); K.setdefault(48, {})[b] = dict(scale=(.02, .3, .02)); K.setdefault(49, {})[b] = dict(scale=HIDDEN)
c.drive('summon', 62, {0: dict(y=3.4, lid=1, h=-.09, p=-5), 24: dict(y=.02, lid=1, h=-.10, p=-6), 29: dict(y=0, lid=1, h=-.10), 33: dict(lid=0, p=5, h=.03, hp=4, jaw=.4), 42: dict(p=7, hp=6, jaw=.9, h=.04, hy=5), 52: dict(p=-1, h=-.02, hp=0, jaw=.05, hy=0)}, K)

if __name__ == '__main__':
    c.finish(card=dict(clip='summon', frame=41, yaw=36, pitch=20, zoom=1.1, shift=(-.04, 0)), ao_tint='#1c2a20')
