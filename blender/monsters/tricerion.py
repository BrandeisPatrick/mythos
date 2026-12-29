"""Tricerion, Sunfrill King: Triceratops horridus. A skull a third as long as the body, three horns, a solid frill with two false eyes, hips higher than the shoulders."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
import dino
from dino import *

BARK, CHESTNUT, TAWNY = coat('#4a130a', '#7c2812', '#a34422', '#cc8458')

m = Dino('tricerion', 'Tricerion, Sunfrill King', role='ace', attribute='FIRE', level=7, atk=2700, defense=2500, accent='#ffb238', range='melee', reach=4.3,
         lore='The herds set their calendar by the light that falls through his frill. On the one morning he slept late, the sun waited.')

# ---------------------------------------------------------------- skeleton
m.bone('root', (0, 0, 0), (0, 0, .3))
m.bone('hips', (0, .90, 1.55), (0, .20, 1.50), 'root')
m.bone('chest', (0, .20, 1.50), (0, -.70, 1.46), 'hips')
m.bone('neck', (0, -.85, 1.52), (0, -1.30, 1.70), 'chest')
m.bone('head', (0, -1.30, 1.70), (0, -2.40, 1.30), 'neck')
m.bone('jaw', (0, -1.55, 1.36), (0, -2.45, 1.06), 'head')
TAIL = [(0, 1.30, 1.50), (0, 1.66, 1.36), (0, 2.04, 1.20), (0, 2.42, 1.08), (0, 2.80, 1.02), (0, 3.20, 1.04)]
tail = m.chain('tail', TAIL, 'hips')
hind = Leg(m, 'leg', 'hips', (.38, .92, 1.42), (.54, .50, .95), (.54, .94, .46), (.54, .80, .15), [(.40, .54), (.37, .48), (.30, .36), .250, .230, .190, .170, .165, .155],
           [(.70, .56, 0), (.55, .50, 0), (.40, .55, 0)], .078, .075, k=.16, thigh_top=(.28, .96, 1.62), claw_r=1.0, pad=1.05, blunt=True)
fore = Leg(m, 'arm', 'chest', (.44, -.70, 1.30), (.66, -.42, .86), (.63, -.70, .38), (.63, -.80, .14), [(.31, .40), (.30, .36), (.245, .27), .215, .195, .170, .160, .155, .145],
           [(.77, -1.00, 0), (.64, -1.06, 0), (.50, -1.01, 0)], .070, .066, k=.16, bones=('arm1', 'arm2', 'hand', 'fing'), thigh_top=(.36, -.72, 1.48), claw_r=1.0, pad=1.05, blunt=True)
eye = Eye(m, (.262, -1.855, 1.725), (.90, -.36, .12), .088, turn=14)
m.mirror_bones()

# ---------------------------------------------------------------- one skin
spine = Limb([(0, -1.50, 1.76), (0, -1.12, 1.64), (0, -.62, 1.46), (0, .10, 1.42), (0, .82, 1.52), *TAIL],
             [(.35, .30, .32), (.44, .40, .44), (.66, .52, .66), (.88, .62, .74), (.72, .60, .60), (.42, .42, .40), (.32, .32), (.235, .23), (.16, .16), (.10, .10), .025], k=.2, bones=None)
shape = Limb(spine.path, spine.rad, k=.2, bones=['neck', 'chest', 'hips', *tail])
upper = Limb([(0, -1.45, 1.76), (0, -1.82, 1.66), (0, -2.16, 1.50), (0, -2.44, 1.33), (0, -2.64, 1.14), (0, -2.70, 1.02)],
             [(.33, .28, .30), (.285, .26, .24), (.190, .225, .17), (.120, .180, .13), (.058, .105, .08), (.022, .05, .03)], k=.12, bones=['head'], up=(0, -.45, .9))
cheek = Limb([(.20, -1.75, 1.52), (.33, -1.58, 1.42), (.41, -1.50, 1.34)], [.13, .115, .075], k=.12, bones=['head'])
brow = Limb([(.16, -2.02, 1.86), (.275, -1.88, 1.875), (.30, -1.70, 1.87), (.26, -1.50, 1.88)], [.06, .085, .085, .07], k=.07, bones=['head'])
boss = Ell((.215, -1.74, 1.93), (.125, .145, .11), k=.10, bones=['head'])
nosb = Ell((0, -2.33, 1.58), (.075, .13, .07), rot=(28, 0, 0), k=.07, bones=['head'])
rim_ = Limb([(.115, -2.22, 1.50), (.135, -2.36, 1.46), (.110, -2.46, 1.38)], [.035, .045, .03], k=.05, bones=['head'])
nos = Ell((.142, -2.375, 1.405), (.05, .062, .040), rot=(28, 0, -8), k=.03, bones=['head'], cut=True)
gape = Limb([(0, -1.66, 1.375), (0, -2.05, 1.265), (0, -2.40, 1.125), (0, -2.62, 1.00)], [(.20, .035, .10), (.155, .035, .10), (.090, .03, .10), (.04, .02, .06)], k=.03, bones=['head'], cut=True, up=(0, -.35, .94))
trunk = [shape, upper, boss]
body = Body(shape, upper, nosb, *two(*hind.prims, *fore.prims, cheek, boss, brow, rim_, *eye.flesh()), *two(*eye.hole()), *two(nos), gape)
cut = lambda p: (V(0, -1.36, 1.7) - p) @ unit(V(0, 1, -.35))
parts = skin(body, .086, [(.034, (-.8, -3.2, .8), (.8, -1.05, 2.5), cut), (.050, (0, .3, -.05), (1.1, 1.25, .30)), (.050, (0, -1.3, -.05), (1.1, -.55, .28))], tau=.07,
             rigid=[('head', lambda p: smoothstep(cut(p), -.10, .16) * (p[:, 2] > .8))])
jaw = Limb([(0, -1.52, 1.40), (0, -1.90, 1.27), (0, -2.25, 1.13), (0, -2.50, 1.02), (0, -2.60, .985)], [(.20, .10, .16), (.155, .055, .13), (.095, .045, .10), (.045, .045, .06), (.02, .03, .03)], k=.05, bones=['jaw'], up=(0, -.3, .95))
jbody = Body(jaw, Limb([(0, -1.75, 1.36), (0, -2.35, 1.135)], [(.10, .04, .03), (.045, .02, .03)], k=.03, bones=['jaw'], cut=True, up=(0, -.3, .95)))
jparts = skin(jbody, .029, tau=.05)
limbs = [hind.thigh, fore.thigh, *hind.toes, *fore.toes]

# ---------------------------------------------------------------- the frill, one dished shield with a soft wavy rim
FC, FN = V(0, -1.32, 2.06), unit(V(0, -.60, .80))
WAVES = 17


def rim(a):
    q = (a + 90) % 360 - 90                             # -90 below, 90 on top
    R = 1.12 - .08 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .40 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260))
    w = abs(math.sin(math.radians((q + 8) / 196 * 180 * WAVES))) if -8 < q < 188 else 0
    return R * (1 + .075 * w ** .8)


frill = shield(FC, FN, rim, lambda r, a: -.30 * r ** 2 + .16 * r ** 3 + .05 * r ** 2 * math.cos(math.radians(2 * a)) - .0 * r, .085, 13, 160)


def frill_paint(t):
    r = np.hypot(t.x, t.y)
    a = np.degrees(np.arctan2(t.y, t.x))
    front = t.z > 0
    q = (a + 90) % 360 - 90
    lim = 1.12 - .08 * smoothstep(q, 60, 90) * smoothstep(-q, -120, -90) - .40 * (smoothstep(-q, 5, 80) + smoothstep(q, 185, 260))
    u = r / lim
    # stained glass that grew: panes of amber between dark ribs, brightest half way out
    n = 13
    w = q + 5 * np.sin(u * 5 + 1) + t.noise(.5, 7, 1) * 3
    pn = np.abs((w / 180 * n) % 1 - .5) * 2
    lead = smoothstep(pn, .86, .97) * smoothstep(u, .28, .40)
    heart = np.sin(np.pi * np.clip((u - .20) / .80, 0, 1)) ** .8 * (1 - .55 * pn ** 3)
    amber(t, heart, t.x, t.y, .75, 4, None, .8, PALE)
    t.paint(UMBER, lead * .92).raise_(.007, 1 - lead)
    for ring_ in (.60,):
        t.paint(UMBER, t.band(u + .02 * np.cos(np.radians(w) * n), ring_, .018, .006) * .85)
    for sg in (1, -1):                                  # one false eye on each wing of the frill, the same from before and behind
        eyespot(t, t.x, t.y, (.60 * sg, .33), .355)
    t.paint(BRICK, t.band(u, .905, .050, .006)).paint(UMBER, t.band(u, .950, .030, .006))
    k = (q + 8) / 196 * WAVES
    on = t.edge(u, .966, .006) * (q > -8) * (q < 188)
    t.paint(CREAM, on)
    t.shade(.6, on * (1 - smoothstep(np.minimum(k % 1, 1 - k % 1), .02, .14)), '#5a2414')
    t.raise_(.010, on * np.sin(np.pi * (k % 1)))


frill.brush(frill_paint)
m.add(frill.use('gem'), 'head')


def hide(t):
    h = Hide(t, spine, trunk, limbs, .16)
    h.base(line=.62)
    at = smoothstep(cut(t.w.astype(float)), -.05, .10) * (t.wz > .8)
    b = 1 - at
    h.pebbles(.075, b * (1 - smoothstep(h.b, .6, .8)) * .85, .004)
    h.bosses([(0, .30, .070), (20, .36, .085), (44, .40, .085), (70, .52, .060)], TAWNY, 2, .020, b * (h.s > .5) * (1 - smoothstep(h.s, 3.9, 4.6)), .7)
    h.belly(.15, 142, b)
    h.rings(spine, .24, .5, UMBER, .80, 1.0)
    h.light(.12)
    t.shade(.35, smoothstep(t.wz, .42, .08) * h.limb, '#4a1f10')
    # head
    t.paint(t.ramp(t.wz + (t.wy + 2) * .25, [(1.15, SAND), (1.32, TAWNY), (1.62, CHESTNUT), (1.92, BARK)]), at)
    h.pebbles(.055, at * (t.wy > -2.42) * .9, .003, 3)
    h.mask(eye.at, (.14, -2.36, 1.42), (.2, -1.30, 1.70), .062)
    k = t.edge(-t.wy + (1.3 - t.wz) * .55, 2.50, .010, .02, .1) * at
    t.paint(t.ramp(t.wz, [(1.0, HORN2), (1.12, '#7a573c'), (1.40, HORN)]), k).raise_(.008, k)
    t.light(.35, k * np.exp(-((t.wz - 1.30) / .05) ** 2), CREAM)
    x = np.stack([h.x, t.wy, t.wz], 1)
    inside = (t.n[:, 2] < -.25) * (h.x < .17) * (t.wy < -1.60) * (t.wz < 1.44 - (-t.wy - 1.6) * .33) * at
    t.paint(MOUTH, inside)
    t.shade(.9, 1 - smoothstep(np.linalg.norm((x - V(.142, -2.375, 1.405).astype(np.float32)) / V(.05, .062, .04).astype(np.float32), axis=1), .7, 1.12), '#120604')
    e = np.linalg.norm(x - eye.at.astype(np.float32), axis=1) / eye.R
    t.paint(UMBER, (1 - smoothstep(e, 1.0, 1.22)) * at)
    for p, w in ((V(.215, -1.74, 1.93), .15), (V(0, -2.33, 1.60), .11)):      # a dark collar at the root of each horn
        t.shade(.6, (1 - smoothstep(np.linalg.norm(x - p.astype(np.float32), axis=1), w * .9, w * 1.4)) * at, '#3a140c')


def under(t):
    t.paint(t.ramp(t.wz + (t.wy + 2) * .3, [(1.02, CREAM), (1.22, SAND), (1.34, TAWNY)]))
    k = t.edge(-t.wy, 2.40, .010, .02, .1)
    t.paint(t.ramp(t.wz, [(.95, HORN), (1.08, '#7a573c')]), k)
    top = smoothstep(t.n[:, 2], .15, .4) * (np.abs(t.wx) < .12) * (t.wy > -2.42)
    t.paint(MOUTH, top).paint(TONGUE, top * t.soft(.055 - np.abs(t.wx), .008) * (t.wy > -2.3))


m.hide(parts, hide)
m.hide(jparts, under)
eye.add()
hind.add()
fore.add()
BONEY = ('#4a3426', '#b08a5c', '#fff3d6')
m.add(claw([(.205, -1.70, 1.93), (.270, -1.86, 2.16), (.345, -2.18, 2.44), (.390, -2.56, 2.60), (.405, -2.90, 2.66)], [.125, .112, .082, .045, .006], BONEY, 24, 8), 'head', mirror=True)
m.add(claw([(.35, -1.55, 1.40), (.43, -1.48, 1.31), (.50, -1.42, 1.22)], [.085, .060, .006], BONEY, 14, 5), 'head', mirror=True)
m.add(claw([(0, -2.31, 1.56), (0, -2.40, 1.74), (0, -2.50, 1.88), (0, -2.60, 1.97)], [(.066, .095), (.058, .076), (.034, .042), .005], BONEY, 20, 6), 'head')

# ================================================================ motion
LEGS = [('foot' + s, tuple(b + '.' + s for b in ('leg1', 'leg2', 'foot', 'toe'))) for s in 'LR'] + [('footF' + s, tuple(b + '.' + s for b in ('arm1', 'arm2', 'hand', 'fing'))) for s in 'LR']
base = {'jaw': (-8, 0, 0)}
for n in range(4):
    dust(m, f'fx_dust{n}', .7, 7)
mo = Motion(m, base, LEGS, [(tail, 4.0, 2.4, .6)], damp=.85)
K0 = lambda: Keys(m, (0, .1, 1.4))


IDLE = dino.stand(mo, m, tail, 144, eye, (.19, .71), sway=.08, tip=2.0, heave=.022, foot=.13, fore=.14, wave=4.5, breath=1.2, look=20, swing=2.6, late=.02)
dino.go(mo, m, (0, .1, 1.4), tail, 22, 2.3, dino.FOUR, duty=.50, lift=.38, heel=34, narrow=.07, base=-.07, bob=.035, sway=.06, tip=2.6, yaw=5, lean=1, answer=2.4, nod=1.6)
dino.go(mo, m, (0, .1, 1.4), tail, 27, 2.3, dino.FOUR, duty=.58, lift=.55, heel=32, narrow=.02, base=-.19, bob=.09, sway=.15, tip=5, yaw=9, lean=2, answer=3.8, nod=2.6, back=True, look=(7, 9), surge=.13, puff=.8)
# attack: the horns go down, he scrapes once and charges in a straight line; the fore legs brace, and out of the hind legs, over the shoulders and the neck, the horns go up. The tail drops as the head comes up
K, HIT = K0(), 37
way, GO = dino.rushed(HIT, 6.4, 1.05, .68, .03, even=True), 32
dino.lift_tail(K, tail, {0: 0, 8: (-1, -1, 0, 0, 0), 16: (4, 3, 2, 1, 0), GO: (5, 4, 2, 1, 0), HIT: (5, 4, 2, 1, 0), HIT + 8: (6, 5, 3, 2, 1), HIT + 15: (-2, -1, 0, 0, 0), HIT + 26: 0, 76: 0})
at = dino.legs_go(K, 12, GO, way, [(0, 0, 0, 0), (6, .10, .01, -2), (12, .16, -.10, 3), (18, .08, -.08, 3), (27, -.10, -.08, 3), (GO, -.24, -.10, 4)], tail, 2.7, dict(L=0., R=.5, FL=.30, FR=.80), duty=.42, lift=.42, heel=38, end=.52, bob=.05, yaw=2, answer=1.0)
K.body(6, 0, .10, .01, -2); K.body(11, 0, .15, -.09, 2); K.body(HIT, 0, -.52, -.24, 7); K.body(HIT + 2, 0, -.68, -.29, 6); K.body(HIT + 6, 0, -.86, -.18, -4); K.body(HIT + 10, 0, -.92, .02, -12); K.body(HIT + 13, 0, -.90, .0, -11); K.body(HIT + 18, 0, -.80, -.16, 3); K.body(HIT + 24, 0, -.72, -.10, 2); K.body(HIT + 30, 0, -.66, -.08, 1); K.body(HIT + 36, 0, -.15, -.01, 0); K.body(76)
K.at(7, neck=(-5, 0, 0), head=(-6, 0, 0), jaw=(8, 0, 0)); K.at(14, neck=(11, 0, 0), head=(16, 0, 0), jaw=(0, 0, 0)); K.at(GO, neck=(13, 0, 0), head=(17, 0, 0))
K.at(HIT, neck=(11, 0, 0), head=(13, 0, 0), jaw=(2, 0, 0)); K.at(HIT + 2, neck=(8, 0, 0), head=(9, 0, 0), jaw=(6, 0, 0)); K.at(HIT + 6, neck=(-10, 0, 0), head=(0, 0, 0), jaw=(16, 0, 0)); K.at(HIT + 10, neck=(-22, 0, 0), head=(-14, 0, 0), jaw=(20, 0, 0)); K.at(HIT + 13, neck=(-20, 0, 0), head=(-12, 0, 0), jaw=(16, 0, 0)); K.at(HIT + 17, neck=(5, 0, 0), head=(7, 0, 0), jaw=(4, 0, 0)); K.at(HIT + 20, neck=(6, 0, 5), head=(9, 9, 7)); K.at(HIT + 24, neck=(6, 0, -5), head=(9, -9, -7)); K.at(HIT + 28, neck=(6, 0, 0), head=(9, 0, 0), jaw=(0, 0, 0)); K.at(HIT + 38, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.plant(3, 'FR'); K.plant(6, 'FR', -.10, .20, 0, 14, 16); K.plant(8, 'FR', -.12, .01); K.plant(11, 'FR', .16, .0, 0, 14, -14)                # one scrape
for l, d, y in (('FL', 0, -.92), ('FR', 1, -.74)):
    K.plant(HIT - 2 + d, l, y, 0, .08); K.plant(HIT + 5 + d, l, y, 0, .08); K.plant(HIT + 9 + d, l, y - .05, .16, .08, 20, 24); K.plant(HIT + 14 + d, l, y, 0, .08); K.plant(HIT + 22 + d, l, y, 0, .08)
K.plant(HIT - 1, 'L', -.42, 0, .04); K.plant(HIT + 4, 'L', -.42, 0, .04); K.step(HIT + 4, HIT + 11, 'L', -.42, -.74, .12, 14, .04, .04); K.plant(HIT + 20, 'L', -.74, 0, .04)
K.step(HIT, HIT + 6, 'R', -.10, -.62, .20, 20, .04, .04); K.plant(HIT + 20, 'R', -.62, 0, .04)                      # his weight runs on: one more step under it
for a, l, y0, x in ((HIT + 27, 'L', -.74, .04), (HIT + 28, 'FL', -.92, .08), (HIT + 31, 'R', -.62, .04), (HIT + 32, 'FR', -.74, .08)):
    K.step(a, a + 7, l, y0, 0, .16, 12, x, 0)
for f, a in ((10, 0), (18, .35), (34, .4), (HIT, .7), (HIT + 10, .2), (HIT + 18, .6), (HIT + 24, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('attack', 76, K, hit=HIT)
at_ = lambda W, b, p, f: W[f][b][0] @ (V(*p) - m.bones[b][0]) + W[f][b][1]
print('horns at the blow', np.round(at_(W, 'head', (0, -2.90, 2.66), HIT), 2), 'thrown up to', np.round(at_(W, 'head', (0, -2.90, 2.66), HIT + 10), 2), 'beak', np.round(at_(W, 'head', (0, -2.45, 1.2), HIT), 2))
foot = lambda W, b, f: (W[f][b][1][0], W[f][b][1][1], 0)
mo.clip('attack', 76, K, hit=HIT, fx=[dict(bone='fx_dust0', start=11, peak=15, hold=16, end=24, loc=foot(W, 'fing.R', 14)), dict(bone='fx_dust1', start=HIT - 3, peak=HIT + 2, hold=HIT + 3, end=HIT + 12, loc=foot(W, 'fing.L', HIT)),
        dict(bone='fx_dust2', start=HIT + 14, peak=HIT + 19, hold=HIT + 20, end=HIT + 29, loc=foot(W, 'fing.R', HIT + 16))])

# defend: he spreads the fore legs, drops the frill like a gate, and gives way by a hand's breadth; the tail stays level behind it
K = K0()
for f, y, z, p in ((6, .08, .02, -2), (13, -.02, -.20, 4), (26, -.02, -.21, 4), (30, .18, -.24, 3), (38, .02, -.20, 4), (50, -.02, -.20, 4), (59, 0, .01, -1), (67, 0, 0, 0)):
    K.body(f, 0, y, z, p)
K.at(6, neck=(-6, 0, 0), head=(-6, 0, 0), jaw=(8, 0, 0)); K.at(13, neck=(10, 0, 0), head=(21, 0, 0), jaw=(0, 0, 0)); K.at(27, neck=(10, 0, 0), head=(21, 0, 0)); K.at(30, neck=(4, 0, 0), head=(18, 0, 3)); K.at(38, neck=(11, 0, 0), head=(22, 0, 0)); K.at(50, neck=(10, 0, 0), head=(21, 0, 0)); K.at(60, neck=(-4, 0, 0), head=(-5, 0, 0), jaw=(10, 0, 0)); K.at(68, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
for l, d in (('FL', 0), ('FR', 2)):
    K.step(3 + d, 10 + d, l, 0, -.20, .22, 16, 0, .13); K.plant(51 + d, l, -.20, 0, .13); K.step(52 + d, 61 + d, l, -.20, 0, .14, 12, .13)
for l, d in (('L', 0), ('R', 2)):
    K.step(5 + d, 12 + d, l, 0, .14, .14, 12, 0, .08); K.plant(54 + d, l, .14, 0, .08); K.step(55 + d, 63 + d, l, .14, 0, .12, 12, .08)
dino.lift_tail(K, tail, {0: 0, 14: (3, 2, 2, 1, 0), 28: (3, 2, 2, 1, 0), 33: (6, 5, 3, 1, 0), 42: (3, 2, 2, 1, 0), 51: (3, 2, 2, 1, 0), 65: 0})
for f, a in ((7, 0), (13, .3), (28, .3), (30, .9), (36, .3), (50, .3), (58, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('defend', 70, K, guard=(13, 49))
mo.clip('defend', 70, K, guard=(13, 49), fx=[dict(bone='fx_dust0', start=9, peak=14, hold=15, end=24, loc=foot(W, 'fing.L', 14)), dict(bone='fx_dust1', start=11, peak=16, hold=17, end=26, loc=foot(W, 'fing.R', 16)),
        dict(bone='fx_dust2', start=29, peak=34, hold=35, end=44, loc=foot(W, 'toe.L', 30)), dict(bone='fx_dust3', start=29, peak=34, hold=35, end=44, loc=foot(W, 'toe.R', 30))])

mo.damp = .55
# summon: he comes charging with his head low, rams all four legs into the ground, slides, stands, and throws the horns up
K, SL = K0(), 66
for f, y, z, p in ((0, 4.2, -.04, 3), (5, 3.2, .08, -4), (10, 2.15, -.06, 5), (14, 1.42, .04, 0), (17, .95, -.20, 5), (22, .42, -.22, 12), (26, .16, -.02, 18), (28, .10, .0, 17), (32, 0, -.10, -1), (36, .02, .03, -5), (40, 0, -.05, 1), (48, 0, .03, -4), (59, 0, 0, 0)):
    K.body(f, 0, y, z, p)
gallop = dict(FL=((0, 3.6), (7, 2.45)), FR=((2, 3.8), (9, 2.55)), L=((0, 4.4), (6, 3.0)), R=((2, 4.5), (8, 3.1)))
K.step(0, 5, 'FL', 4.1, 2.75, .30, 26); K.step(1, 6, 'FR', 4.3, 2.95, .30, 26); K.step(4, 10, 'L', 4.0, 2.10, .30, 30); K.step(5, 11, 'R', 4.2, 2.25, .30, 30); K.plant(0, 'L', 4.0); K.plant(0, 'R', 4.2)
K.step(9, 15, 'FL', 2.75, .80, .34, 26, 0, .12); K.step(10, 16, 'FR', 2.95, .85, .34, 26, 0, .12); K.step(13, 18, 'L', 2.10, .66, .24, 24, 0, .08); K.step(14, 19, 'R', 2.25, .74, .24, 24, 0, .08)
for l, x, y0, y1 in (('FL', .12, .80, -.30), ('FR', .12, .85, -.22), ('L', .08, .66, -.16), ('R', .08, .74, -.08)):   # four stiff legs plough to a stop
    a, z = (15, 28) if l[0] == 'F' else (18, 24)
    for q in np.linspace(0, 1, 6):
        K.plant(a + 1 + (z - a) * q, l, y1 + (y0 - y1) * (1 - q) ** 2, 0, x)
for l, d, y in (('L', 0, -.16), ('R', 1, -.08)):                                      # the weight runs on, the rump comes up and falls back
    K.plant(27 + d, l, y - .04, .26, .08, 14, 20); K.plant(31 + d, l, y, 0, .08)
for k, (l, x, y) in enumerate((('FR', .12, -.22), ('L', .08, -.16), ('FL', .12, -.30), ('R', .08, -.08))):
    K.plant(41 + 4 * k, l, y, 0, x); K.step(41 + 4 * k, 48 + 4 * k, l, y, 0, .13, 10, x)
K.at(0, neck=(11, 0, 0), head=(15, 0, 0), jaw=(0, 0, 0)); K.at(14, neck=(11, 0, 0), head=(14, 0, 0)); K.at(18, neck=(-4, 0, 0), head=(-4, 0, 0), jaw=(10, 0, 0)); K.at(26, neck=(2, 0, 0), head=(8, 0, 0), jaw=(4, 0, 0)); K.at(32, neck=(-6, 0, 0), head=(-6, 0, 0)); K.at(38, neck=(8, 0, 0), head=(12, 0, 0), jaw=(0, 0, 0))
K.at(45, neck=(-12, 0, 0), head=(-20, 5, 0), jaw=(22, 0, 0)); K.at(49, neck=(-12, 0, 0), head=(-20, -5, 0), jaw=(20, 0, 0)); K.at(59, neck=(0, 0, 0), head=(0, 0, 0), jaw=(0, 0, 0))
K.chain(0, tail, (9, 7, 4, 2, 0, 0)); K.chain(14, tail, (8, 6, 3, 0, 0, 0)); K.chain(24, tail, (14, 11, 8, 5, 2, 0)); K.chain(33, tail, (-8, -6, -2, 2, 3, 3)); K.chain(47, tail, (6, 4, 0, -3, -4, -4)); K.chain(57, tail, 0)
for f, a in ((0, .4), (16, .4), (20, 0), (24, .6), (32, 0), (47, .35), (57, 0)):
    K.put(f, eye.shut(a))
W = mo.clip('summon', SL, K)
slide = lambda b: lambda f: foot(W, b, min(max(f, 16), 29))
mo.clip('summon', SL, K, after=settle(m, tail, IDLE[0], SL), fx=[dict(bone='fx_dust0', start=15, peak=19, hold=27, end=37, loc=slide('fing.L'), scale=1.25), dict(bone='fx_dust1', start=16, peak=20, hold=27, end=37, loc=slide('fing.R'), scale=1.25), dict(bone='fx_dust2', start=30, peak=35, hold=36, end=45, loc=foot(W, 'toe.L', 33)), dict(bone='fx_dust3', start=31, peak=36, hold=37, end=46, loc=foot(W, 'toe.R', 33))])

mo.damp = .85
dino.fall(mo, m, (0, .1, 1.4), tail, eye, 46, .72, ('L', 'FR', 'R', 'FL'), roll=6, spread=.18, tail_x=(-4, -2, 2, 5, 5), head=(5, 3), dust_=('fx_dust0', 1.6), fore=3)

if __name__ == '__main__':
    dino.finish(m, clip='defend', frame=10, yaw=36, pitch=10, zoom=1.15)
