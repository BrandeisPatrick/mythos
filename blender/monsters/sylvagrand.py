"""Sylvagrand, Heart of the Old Forest: a dragon grown from one dark rose. The great petals are its wings, the inner ones its mane; the stem with its thorns is neck,
back and tail. When it guards itself, wings and mane close into one enormous bud. Nothing else is on it: no plate, no stone."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from garden import *

m = Monster('sylvagrand', 'Sylvagrand, Heart of the Old Forest', deck='Garden', role='ace', attribute='EARTH', type='Plant', level=8, atk=2800, defense=2900, accent='#c8203c',
            range='ranged', reach=6.0, lore='In the year of the axes the last wild rose of the old forest did not wither. It closed for one long winter, and what opened in the spring had wings. There are villages at the edge now, and none of them owns a saw.')
m.budget = 60000
R0, R1, R2, R3, R4 = '#120208', '#33040f', '#620a1a', '#8e1228', '#d04a5c'    # the rose, from the claw of the petal to its rim
S0, S1, S2, S3 = '#05170f', '#0b2d1e', '#17492c', '#3b7440'                   # the stem

SP = np.array([(0, 4.05, .50), (0, 3.45, .30), (0, 2.75, .42), (0, 2.05, .92), (0, 1.40, 1.46), (0, .78, 1.68), (0, .12, 1.74), (0, -.48, 2.00), (0, -.84, 2.46), (0, -.86, 2.98), (0, -1.04, 3.40), (0, -1.42, 3.60)])
SR = np.array([(.03, .03), (.075, .075), (.125, .125), (.20, .20), (.33, .35), (.36, .40), (.42, .47), (.42, .48), (.27, .31), (.205, .235), (.185, .21), (.18, .19)])
HL = (A_(.28, 1.22, 1.54), A_(.52, .74, 1.06), A_(.50, 1.34, .60), A_(.50, 1.10, .14))
FL = (A_(.34, -.38, 1.72), A_(.54, -.14, 1.08), A_(.54, -.40, .56), A_(.54, -.60, .14))
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', SP[4], SP[5], 'root')
TAIL = m.chain('tail', SP[4::-1], 'hips')
m.bone('belly', SP[5], SP[6], 'hips'); m.bone('chest', SP[6], SP[7], 'belly')
NK = [m.bone(f'neck{i + 1}', SP[7 + i], SP[8 + i], 'chest' if not i else f'neck{i}') for i in range(4)]
legs4(m, HL, FL)
fr = D.Frame(A_(0, -1.58, 3.72), 1.12, -14)
m.bone('head', SP[11], fr(0, .5, .1), NK[-1]); m.bone('jaw', fr(0, -.16, -.08), fr(0, .6, -.14), 'head')
SC, NX = A_(0, -.98, 3.22), unit(A_(0, -1, .50))                               # the heart of the mane
m.bone('mane', SC, SC + NX * .3, NK[2])
SH = A_(.27, -.10, 2.10)
m.bone('wing.L', SH, SH + A_(.4, .1, .4), 'chest')
m.mirror_bones()
A = actor4(m, HL, FL)

ft = dict(r=.115, L=.10, claw_l=.27, spread=26, toes=3, back=False, cl=(R0, '#5a1420', '#d8b48a'))


def over(t, c):
    t.paint(R1, smoothstep(-t.wz, -.42, -.05) * (t.wy < 2.0) * .55)           # wine red creeps up from the claws, as on young wood
    t.paint(R1, smoothstep(t.wy, 2.9, 3.9) * .7)


beast(m, SP, SR, [*TAIL[::-1], 'hips', 'belly', 'chest', *NK],
      [dict(name='h', pts=HL, r=[(.29, .37), (.27, .35), (.165, .185), (.130, .145), (.100, .102), (.115, .115)], foot=ft, n=(1, -.2, .3), scales=10),
       dict(name='f', pts=FL, r=[(.27, .32), (.25, .29), (.160, .170), (.135, .140), (.105, .108), (.115, .115)], foot=ft, n=(1, -.2, .3), scales=10)],
      lambda sk: leafhide(sk, cols=(S0, S1, S2, S3), belly=('#2a3a1e', '#6f7f4a', '#a8b07a'), keep=.64, over=over), scales=15, belly=.72, voxel=.036, tris=12500)

# ---- the head: long and keen, green to the lips, a dark mouth, two slits of light
SK = [(-.46, .13, (.11, .11), (.17, .00), (.13, -.12), (.08, -.16), -.17), (-.20, .235, (.15, .21), (.245, .05), (.21, -.13), (.13, -.16), -.14), (.04, .250, (.16, .235), (.255, .08), (.215, -.10), (.15, -.12), -.09),
      (.26, .195, (.125, .185), (.195, .07), (.185, -.075), (.12, -.08), -.05), (.52, .150, (.095, .140), (.145, .05), (.145, -.065), (.09, -.07), -.04), (.80, .135, (.085, .125), (.130, .03), (.125, -.08), (.08, -.08), -.05),
      (1.00, .10, (.065, .09), (.095, .00), (.085, -.11), (.05, -.11), -.085), (1.06, .01, (.03, .005), (.04, -.02), (.03, -.09), (.02, -.09), -.085)]
JW = [(-.30, -.05, (.11, -.06), (.150, -.12), (.115, -.20), (.06, -.225), -.23), (-.02, -.09, (.14, -.09), (.185, -.13), (.14, -.22), (.07, -.245), -.25), (.26, -.075, (.11, -.07), (.150, -.105), (.115, -.175), (.06, -.195), -.20),
      (.60, -.065, (.085, -.06), (.120, -.09), (.09, -.150), (.05, -.165), -.17), (.88, -.075, (.065, -.07), (.095, -.095), (.07, -.145), (.04, -.155), -.16), (.98, -.085, (.03, -.085), (.045, -.10), (.03, -.13), (.02, -.135), -.138)]


def face(t, x, f, z):
    ax, up = np.abs(x), smoothstep(t.n @ fr.z, .0, .35)
    w = np.interp(f, [-.3, .0, .3, .7, 1.0], [.02, .10, .070, .050, .015])
    t.paint(R1, smoothstep(w - ax, -.012, .012) * up).light(.22, smoothstep(.016 - ax, 0, .008) * up * (f > -.2), R3)     # one stroke of the rose from the nose to the brow
    d = np.hypot((ax - .060) / .024, (f - .965) / .036)
    t.paint(VOID, smoothstep(-d, -1.1, -.8) * smoothstep(z, -.03, .01))


helmhead(m, fr, SK, JW, cols=(S0, S1, S2, S3), over=face, eye=(.225, .115, .120), eyel=.190, eyeh=.068, fall=22, tris=4600, throat=('#2a3a1e', '#6f7f4a', '#a8b07a'), mouth='#3a0612',
         up_teeth=((.90, .15, .026), (.74, .085, .020), (.58, .12, .023), (.42, .07, .018), (.28, .06, .016)), low_teeth=((.82, .12, .022), (.62, .075, .018), (.44, .06, .016)))
HP = lambda *p: fr(*p)
THORN = lambda b: bladeart(b, (S1, R1, '#8a2a30', '#e8b48c'), None)
for q in (1, -1):                                                              # two thorns for horns, two short ones at the cheek
    m.add(blade([HP(q * .10, .16, .20), HP(q * .20, -.06, .30), HP(q * .36, -.42, .50), HP(q * .50, -.92, .68), HP(q * .52, -1.42, .98)], .085 * fr.k, .075 * fr.k, up=tuple(fr.dir(q * .5, .3, 1)), art=THORN, prof=(.75, 1., .9, .62, 0)), 'head')
    m.add(blade([HP(q * .19, .10, -.09), HP(q * .28, -.12, -.10), HP(q * .40, -.44, -.08)], .060 * fr.k, .045 * fr.k, up=tuple(fr.dir(q, .15, .1)), art=THORN, prof=(.8, 1., 0)), 'head')

# ---- the petals
PETAL = lambda t: (.20 + .80 * np.sin(pi / 2 * np.clip(t / .66, 0, 1)) ** 1.1) * np.sqrt(np.maximum(1 - (np.maximum(t - .66, 0) / .34) ** 2.1, 0)) + .05 * np.exp(-((t - .985) / .02) ** 2)


def roseart(L, W, dark=0.):
    """Velvet: nearly black at the claw, deep crimson over the breadth, a thin light rim where the petal rolls over; the under side is duller."""
    zz = np.linspace(0, 1, 80); ww = np.maximum(PETAL(zz), .02) * W / 2

    def fn(t):
        q, ax = t.z / L, np.abs(t.x)
        up = t.soft(t.y, .05)
        w = np.interp(q, zz, ww); sl = np.interp(q, zz, np.gradient(ww, zz * L))
        e = (w - ax) / np.sqrt(1 + sl ** 2)
        t.paint(t.ramp(q + .06 * np.sin(ax / W * 9) - dark, [(0, R0), (.26, R1), (.62, R2), (.92, R3), (1.1, R3)]))
        t.shade(.45, (1 - up) * smoothstep(-q, -.95, -.2), R0)
        u = t.x / (w + .04) * 5.5                                               # veins fan out from the claw
        k = np.abs((u + .5) % 1 - .5)
        t.shade(.30, (1 - smoothstep(k, .03, .13)) * smoothstep(-q, -.92, -.55), R0).raise_(.006, smoothstep(k, .0, .3))
        n = t.noise(.40, 4, 2, stretch=(1, 1, 2.2))
        t.shade(.26, smoothstep(n, .1, .8), R0).light(.14, smoothstep(-n, .1, .8) * up, R4)
        t.light(.30, np.exp(-((q - .76) / .10) ** 2) * up * smoothstep(e, .03, .15), R4)
        t.shade(.45, t.band(e, .055, .05, .03), R0).paint(R4, t.soft(.020 - e, .010) * .85).raise_(.010, t.soft(.03 - e, .02))
        t.shade(.6, smoothstep(t.hollow, .3, .95), R0)
    return fn


def petal(P, nrm, W, bones, cup, wave=(.05, .8), dark=0., n=15, k=11, **kw):
    lay = Lay(P, nrm, cup, wave, 0, W)
    m.add(strip(lay, nrm, W, PETAL, thick=.030, n=n, k=k).use('cloth').brush(roseart(lay.L, W, dark)), bones=bones, power=3, **kw)


# the wings: five great petals that overlap like a fan, three smaller ones before them
for ring_, (deg_, LL, WW, fwd) in enumerate((((26, 47, 69, 92, 116), (3.45, 3.60, 3.15, 2.50, 1.80), (1.30, 1.42, 1.36, 1.22, 1.02), .0), ((38, 72), (1.95, 1.75), (1.10, 1.06), .14))):
    for i, (a, L, W) in enumerate(zip(deg_, LL, WW)):
        for q, s in ((1, '.L'), (-1, '.R')):
            d = A_(q * sin(math.radians(a)), .42, cos(math.radians(a)))
            d = unit(d); nn = unit(A_(-q * .25, -1, .12)); nn = unit(nn - d * (nn @ d))
            o = SH * [q, 1, 1] + nn * (fwd + .035 * i)
            P = [o, o + d * L * .36 + nn * .02, o + d * L * .74 + nn * .10, o + d * L * .98 - nn * .16 - UP * .10]      # the rim rolls back
            b1 = m.bone(f'pw{ring_}{i}a{s}', P[0], P[1], 'wing' + s); b2 = m.bone(f'pw{ring_}{i}b{s}', P[1], P[2], b1)
            petal(P, nn, W, [b1, b2], .55, (.045, .95), .02 * i)
            A.follow([b2], .45, 3 + i * .3, 1.8, 'y', phase=i * .5)

# the mane: the same rose, three rings of petals round the neck, the inner ones upright
ex = A_(1, 0, 0); ey = np.cross(NX, ex); ey = ey if ey[2] > 0 else -ey
for ring_, (n_, L, W, r0, tl, bk, cup) in enumerate(((7, 1.02, .92, .12, .20, .34, .75), (6, .80, .74, .12, .55, .16, 1.1), (5, .58, .56, .13, .95, .02, 1.7))):
    for i in range(n_):
        a = 2 * pi * (i + .5 * (ring_ % 2)) / n_
        d = ex * sin(a) + ey * cos(a)
        L_ = L * (1 + .10 * cos(a))
        o = SC + d * r0 + NX * .05 * ring_
        w_ = unit(d + NX * tl)
        nn = unit(NX - w_ * (NX @ w_))
        P = [o, o + w_ * L_ * .4 + nn * .02, o + w_ * L_ * .76 + nn * .05, o + w_ * L_ * .95 - nn * bk * .6]
        b = m.bone(f'man{ring_}_{i}', o, P[1], 'mane')
        A.hinge[b] = (tuple(np.cross(d, NX)), (72, 48, 22)[ring_], 'mane', 6)
        petal(P, nn, W, [b], cup, (.03, .6), .10 * ring_, 12, 9)

# ---- thorns: a row down the back and the tail, the last one is its sting
for i, (k_, L, b) in enumerate(((7.9, .50, NK[0]), (7.0, .62, 'chest'), (6.1, .60, 'belly'), (5.2, .56, 'hips'), (4.35, .50, 'hips'), (3.5, .44, TAIL[0]), (2.75, .38, TAIL[1]), (2.05, .32, TAIL[1]), (1.45, .26, TAIL[2]))):
    j = int(k_); u = k_ - j
    p = SP[j] * (1 - u) + SP[j + 1] * u; T = unit(SP[j + 1] - SP[j]); r = SR[j][1] * (1 - u) + SR[j + 1][1] * u
    up = unit(UP - T * T[2]) if abs(T[2]) < .8 else A_(0, 1, .1)
    o = p + up * r * .80
    m.add(blade([o - up * .06 - T * L * -.10, o + up * L * .40 - T * L * .06, o + up * L * .80 - T * L * .30, o + up * L * 1.10 - T * L * .72], .28 * L, .15 * L, up=tuple(A_(1, 0, 0)), art=THORN, prof=(1., .9, .55, 0), res=4, sides=8), b)
m.add(blade([SP[1] + A_(0, .1, .02), SP[0] + A_(0, -.1, 0), SP[0] + A_(0, .35, .20), SP[0] + A_(0, .62, .62)], .15, .09, up=(1, 0, 0), art=THORN, prof=(.5, 1., .8, 0)), TAIL[-1])
for q in (1, -1):
    m.add(blade([SP[0] + A_(q * .02, -.12, .02), SP[0] + A_(q * .22, .06, .08), SP[0] + A_(q * .36, .40, .26)], .08, .06, up=(0, 0, 1), art=THORN, prof=(.8, 1., 0)), TAIL[-1])
A.follow(TAIL, .35, 2.5, 3.2, 'z')

# ---- effects: thorns that run through the ground, a storm of petals, a rose of light on the floor
HITP = A_(0, -6.0, 0)


def lance(name, p, h, w, lean=(0, 0)):
    b = fxbone(m, name, p); p = A_(*p)
    m.add(blade([p - UP * .1, p + UP * h * .3, p + UP * h * .7 + A_(*lean, 0) * .4, p + UP * h + A_(*lean, 0)], w, w * .7, up=(0, -1, .1), art=THORN, prof=(.8, 1., .6, 0), res=4, sides=8), b)
    return b


SHOOT = [lance(f'fx_run{i}', ((-1) ** i * .26, -2.3 - .72 * i, 0), .8 + .18 * i, .15 + .012 * i, (0, -.4)) for i in range(5)]
BIG = [lance(f'fx_big{i}', HITP + A_(x, y, 0), h, w, (x * 1.3, y * 1.3)) for i, (x, y, h, w) in enumerate(((0, 0, 2.8, .30), (.5, .16, 2.0, .22), (-.5, .10, 2.1, .22), (.2, -.46, 1.7, .20)))]
fxbone(m, 'fx_ring', HITP + UP * .04); m.add(fxring(1.5, .28, '#ffc4c8', '#c8203c', .8).move(*(HITP + UP * .04)), 'fx_ring')
fxbone(m, 'fx_guard', (0, 0, .04)); m.add(fxring(2.1, .22, '#ffc4c8', '#c8203c', .7).move(0, 0, .04), 'fx_guard')
PA = petalart(.40, .28, (R1, R2, R3), lines=5)
PET = petals_fx(m, 'pet', HITP + UP * 1.5, 14, .40, .28, PA, 'petal')
ORB = petals_fx(m, 'orb', A_(0, 0, .5), 8, .36, .26, PA, 'petal')

# ---- moves
HH, FH = .60, .56
F = lambda **k: {f'foot.{a}': b for a, b in k.items()}
wings = lambda up=0, fold=0: {'wing.L': (0, -up, -fold), 'wing.R': (0, up, fold)}                       # up: beat; fold: forward round the body
neck = lambda a, b, c, d, h, z=0: {'neck1': (a, 0, z), 'neck2': (b, 0, z), 'neck3': (c, 0, z), 'neck4': (d, 0, z), 'head': (h, 0, z)}
STAND = F(hL=(.56, 1.46, HH), hR=(-.54, 1.12, HH), fL=(.60, -.52, FH), fR=(-.52, -.82, FH + .40))
A.ready |= {'@hips': (0, .05, -.10), 'hips': (-5, 0, 6), 'belly': (-3, 0, -3), 'chest': (-4, 0, -5), 'jaw': (26, 0, 0), 'mane': (0, 0, 0), '%mane': (0, 0, 0), 'sole.fR': (30, 0, 0), 'sole.fL': (0, 0, 6), 'sole.hL': (0, 0, 8), 'sole.hR': (0, 0, -8),
            'tail1': (4, 0, 8), 'tail2': (2, 0, 14), 'tail3': (-2, 0, 18), 'tail4': (-6, 0, 18)} | neck(0, 0, 2, 4, 10, -4) | STAND | wings(9, 4)
A.play('idle', 120, {30: {'%mane': (.05, 0, 0), 'neck3': (0, 0, -2)} | wings(-3, 9), 60: {'@hips': (0, .06, -.14), 'chest': (-2, 0, -4), 'jaw': (12, 0, 0), '%mane': (-.03, 0, 0)} | neck(2, 0, 2, 5, 9, 1) | wings(-6, 13), 90: {'%mane': (.05, 0, 0)} | wings(-2, 8)}, loop=True, blink=(38, 96), step=4)
HIT = 42
rear = {'@hips': (0, .30, .06), 'hips': (-24, 0, 0), 'belly': (-6, 0, 0), 'chest': (-10, 0, 0), 'jaw': (34, 0, 0), '%mane': (-.18, 0, 0), 'sole.fL': (50, 0, 0), 'sole.fR': (40, 0, 0), 'tail1': (18, 0, 0), 'tail2': (10, 0, 6)} | neck(6, 6, 8, 8, 12) | F(hL=(.58, 1.26, HH), hR=(-.58, 1.0, HH), fL=(.56, -1.12, 1.90), fR=(-.52, -.96, 1.56)) | wings(16, -14)
beat = {'@hips': (0, -.30, -.18), 'hips': (8, 0, 0), 'belly': (4, 0, 0), 'chest': (8, 0, 0), 'jaw': (40, 0, 0), '%mane': (-.12, 0, 0), 'sole.fR': (0, 0, 0)} | neck(8, 10, 6, 0, -14) | F(hL=(.58, 1.26, HH), hR=(-.58, 1.0, HH), fL=(.62, -1.04, FH), fR=(-.62, -.86, FH)) | wings(-26, 52)
K = {}
for i, b in enumerate(SHOOT):
    f0 = 29 + 2 * i
    show(K, b, (f0, (.6, .05, .6)), (f0 + 5, (1.05, 1.1, 1.05)), (f0 + 8, 1.0), (62 + i, 1.0), (70 + i, (.4, .05, .4), (0, 0, -.1)))
for i, b in enumerate(BIG):
    f0 = HIT - 4 + i
    show(K, b, (f0, (.6, .05, .6)), (f0 + 5, (1.05, 1.1, 1.05)), (f0 + 9, 1.0), (66 + i, 1.0), (76 + i, (.4, .05, .4), (0, 0, -.1)))
show(K, 'fx_ring', (HIT - 2, .2), (HIT + 6, 1.0), (HIT + 15, 1.35), (HIT + 20, .02))
fly(K, PET, HIT + 1, HIT + 34, far=1.7, fall=1.4, size=1.1)
A.play('attack', 92, {14: rear, 21: rear | wings(20, -18), 29: beat, 50: beat | wings(-18, 44), 72: {'@hips': (0, -.04, -.08), 'foot.fL': (.60, -.62, FH + .25)}}, hit=HIT, fxkeys=K)
bud = {'@hips': (0, .10, -.42), 'hips': (2, 0, 0), 'belly': (4, 0, 0), 'chest': (6, 0, 0), 'jaw': (0, 0, 0), '%mane': (1., 0, 0), 'sole.fR': (0, 0, 0), 'tail1': (-4, 0, 20), 'tail2': (0, 0, 34), 'tail3': (0, 0, 40), 'tail4': (0, 0, 40)} | neck(14, 14, 10, 4, 4) | F(hL=(.60, 1.34, HH), hR=(-.60, 1.24, HH), fL=(.58, -.50, FH), fR=(-.58, -.44, FH)) | wings(-4, 116)
K = {}
show(K, 'fx_guard', (9, .4), (19, 1.0), (34, .95), (54, 1.0), (62, .02))
A.play('defend', 76, {15: bud, 24: bud | {'@hips': (0, .16, -.46)}, 54: bud}, guard=(15, 55), fxkeys=K)
K = {}
show(K, 'fx_guard', (30, .3), (42, 1.0), (52, 1.2), (57, .02))
fly(K, ORB, 40, 76, at=(0, -.4, 1.8), far=2.2, fall=1.2, size=1.1)
A.play('summon', 82, {0: bud | {'*root': .10, 'root': (0, 0, -150)}, 10: bud | {'*root': .45, 'root': (0, 0, -100)}, 30: bud | {'*root': 1.02, 'root': (0, 0, 0)}, 36: bud | {'*root': 1.0, 'root': (0, 0, 0)}, 50: rear | {'*root': 1., 'root': (0, 0, 0)}, 58: rear | {'*root': 1., 'root': (0, 0, 0)} | wings(20, -10), 70: {'*root': 1.} | wings(-10, 14), 82: {'*root': 1.}}, fxkeys=K)
if __name__ == '__main__':
    m.finish(soft=0, card=dict(clip='idle', frame=0, yaw=30, pitch=-7, zoom=1.34, fov=40), ao_tint='#12060c', ao=.5)
