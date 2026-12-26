"""Heliantheon, Gate of the Sun: the chariot of the sun as one living creature. Four marble horses break out of one great wheel of gold whose spokes are fluted columns; it rises, as on the
corner of an old gable, out of a sea of stone, and the gate through which it comes is the wheel itself."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from myth import *
from myth import _kit

m = Beast('heliantheon', 'Heliantheon, Gate of the Sun', role='fusion', attribute='LIGHT', type='Beast', level=8, atk=2600, defense=3200, accent='#ffd977', range='melee', reach=4.4,
          lore='There was a chariot once, and a driver, and four horses that knew the way. The driver let go of the reins a long time ago. The horses have grown together with the wheel since, '
               'and they still open the gate for the sun every morning, and close it behind whoever came to stop them.')
WC = A(0, .42, 2.15)                                                                # the middle of the wheel
S = Stone()
S.egg(WC + A(0, -.30, -.08), (.95, .42, .50), k=.12)                                # the one body they share
LK, LEGS, HD = [], [], []


def horse(i, o, yaw, pitch, k):
    """A horse from the ribs forward. o = middle of its chest; H(a, b, x): a forward, b up, x to its left."""
    H, f, u, s = looker(o, yaw, pitch, k)
    r = lambda *v: [x * k for x in v]
    S.limb([WC + A(o[0] * .45, -.10, (o[2] - WC[2]) * .4), H(-.25, -.04), H(.12, .0)], r(.30, .285, .27), k=.10)
    S.egg(H(.14, -.02), r(.215, .27, .29), k=.08)
    for q in (1, -1):
        S.egg(H(.32, -.02, q * .10), r(.10, .11, .15), k=.05)                        # the two halves of the breast
    N = [H(.02, .10), H(.24, .42), H(.36, .74), H(.55, .98)]
    S.limb(N, r(.235, .195, .155, .108), k=.07, squash=(s, .80), tag=f'n{i}')
    S.limb([H(-.10, .22), H(.08, .60), H(.22, .92), H(.46, 1.08)], r(.09, .105, .095, .065), k=.06, squash=(s, .6))
    H0 = H(.56, .99); hd = unit(f * .80 - UP * .62); hu = unit(np.cross(s, hd)); hu = hu if hu @ (f + UP) > 0 else -hu
    P = lambda a, b, x=0.: H0 + (hd * a + hu * b + s * x) * k
    S.limb([P(-.02, 0), P(.14, 0), P(.30, -.005), P(.44, -.012)], r(.098, .095, .070, .064), k=.04, squash=(s, .86), tag=f'h{i}')
    S.egg(P(.075, -.075), r(.078, .105, .11), k=.04)
    S.egg(P(.45, -.012), r(.070, .066, .064), k=.025); S.egg(P(.455, -.075), r(.045, .042, .034), k=.018)
    for q in (1, -1):
        S.egg(P(.075, -.080, q * .056), r(.040, .092, .092), k=.018)
        S.limb([P(.02, .050, q * .050), P(.10, .064, q * .062), P(.18, .040, q * .046)], r(.022, .036, .016), k=.018)
        S.egg(P(.095, .022, q * .088), r(.026, .038, .028), k=.02, cut=True)
        S.egg(P(.468, .016, q * .054), r(.020, .026, .020), k=.014, cut=True)
        S.limb([P(-.05, .06, q * .055), P(-.13, .09, q * .070), P(-.215, .10, q * .060)], r(.028, .036, .008), k=.02, squash=(hu, .55), tag=f'e{i}')
    S.limb([P(.53, -.060), P(.40, -.048, .0), P(.28, -.050, 0)], r(.012, .016, .004), k=.010, cut=True)
    # mane: seven flames of gold along the crest and one between the ears
    C = spline([P(-.07, .03), H(.30, 1.04), H(.10, .80), H(-.04, .46), H(-.14, .24)], 8)
    for j in range(7):
        b = C[int(round((.02 + .93 * j / 6) * (len(C) - 1)))]; b2 = C[min(int(round((.02 + .93 * j / 6) * (len(C) - 1))) + 3, len(C) - 1)]
        dn = unit(b2 - b + A(0, 0, -1e-6)); bk = unit(-f + UP * (.65 - .06 * j)); q = (-1) ** j
        t_ = f'lock{len(LK)}'; LK.append(t_)
        S.limb([b - bk * .03 * k, b + bk * .10 * k + s * q * .02 * k, b + (bk * .20 + dn * .08 + s * q * .045) * k, b + (bk * .30 + dn * .17 + s * q * .03) * k, b + (bk * .42 + dn * .20) * k], np.array([.070, .085, .066, .042, .004]) * k, k=.014, tag=t_, squash=(s, .72), res=4)
    t_ = f'lock{len(LK)}'; LK.append(t_)
    S.limb([P(-.08, .06), P(-.02, .118, .012), P(.08, .108, -.008), P(.18, .090, .01)], r(.032, .036, .025, .004), k=.014, tag=t_, squash=(s, .8), res=4)
    # forelegs, striding on the air
    for q in (1, -1):
        up = (i * 2 + (q > 0)) % 2
        a = [H(.18, -.12, q * .14), H(.24, -.30, q * .17)]
        a += [H(.62, -.20, q * .18), H(.60, -.52, q * .17), H(.52, -.62, q * .17)] if up else [H(.50, -.52, q * .18), H(.36, -.80, q * .17), H(.26, -.86, q * .17)]
        S.limb([a[0], a[1], a[1] * .5 + a[2] * .5, a[2]], r(.125, .100, .070, .056), k=.06)
        S.egg(a[2], r(.053, .058, .056), k=.03)
        S.limb([a[2], a[2] * .5 + a[3] * .5, a[3]], r(.052, .039, .047), k=.03)
        S.limb([a[3], a[3] * .45 + a[4] * .55, a[4]], r(.045, .046, .064), k=.03)
        LEGS.append((i, q, a, f, k))
    HD.append(dict(H=H, P=P, f=f, s=s, u=u, hd=hd, hu=hu, k=k, N=N, o=np.asarray(o, float)))


horse(0, (.36, -.42, 2.45), 8, 14, 1.04); horse(1, (-.36, -.42, 2.45), -8, 14, 1.04)
horse(2, (.98, -.22, 2.02), 32, 6, .98); horse(3, (-.98, -.22, 2.02), -32, 6, .98)


def marble_horses(t):
    marble(t, .9, 3.7, 5, cut=.16)
    S.relief(t)
    hair = hairline(t, S, LK, ('#d2a024', '#ecc244', '#ffdc6a', '#fff2b4'), .040)
    body = 1 - hair
    joint(t, HD[0]['H'](.15, .05, .1), (.4, .5, 1), .52, .060, 1, body); joint(t, HD[3]['H'](.1, .1, -.1), (-.3, .6, .9), .46, .056, 2, body)
    joint(t, HD[1]['N'][1], (.2, .4, 1), .34, .048, 3, body); joint(t, HD[2]['H'](.1, -.05, .2), (.7, -.2, .7), .40, .052, 4, body)
    chip(t, HD[2]['P'](-.20, .10, .062), .050, 3)
    for i, q, a, f, k in LEGS:
        turn, v, rr = about(t, a[3] * .55 + a[4] * .45, a[4])
        t.paint(t.ramp(t.n[:, 2], [(-1, B0), (0, B1), (.8, B2)]), t.soft(v) * (rr < .10 * k) * (v < .15))
    for i, h in enumerate(HD):
        k, P = h['k'], h['P']
        tn, v, rr = about(t, h['N'][0], h['N'][1] * .8 + h['N'][2] * .2, h['f'])
        frieze(t, 0, v, .27 * k, .125 * k, 'key', (tn, 1.18 * k), body * (rr < .30 * k) * (S.dist(t.w, f'n{i}') < .06))
        hx = (t.w - P(0, 0)) @ h['hd'] / k; near = (S.dist(t.w, f'h{i}') < .05 * k) * body
        st = np.maximum(t.soft((.014 - np.abs(hx - .315)) * k, .002), draw3(t, [[P(.315, -.02, q * .066), P(.21, -.035, q * .088), P(.09, -.045, q * .100), P(-.03, -.03, q * .088), P(-.055, .04, q * .06)] for q in (1, -1)], .022 * k, 0, on=S))
        t.paint(t.ramp(t.n[:, 2], [(-.5, B0), (.6, B1)]), st * near).raise_(.007, st * near)
        for q in (1, -1):
            t.shade(.9, t.soft(.019 * k - np.linalg.norm(t.w - P(.470, .014, q * .062), axis=1), .006), '#4a3a60')
            mo = draw3(t, [[P(.520, -.045, 0), P(.475, -.050, q * .044), P(.42, -.046, q * .062), P(.355, -.052, q * .064)]], .013 * k, on=S)
            t.shade(.85, mo, '#4a3a60')
            t.shade(.55, t.soft(.055 * k - np.linalg.norm(t.w - P(.095, .020, q * .072), axis=1), .02), '#8676ac')
            gold(t, t.soft(.018 * k - np.linalg.norm(t.w - S.snap(P(.315, 0, q * .069))[0], axis=1), .003), .008)


b = m.bone
b('root', (0, 0, 0), (0, 0, .4)); b('sea', (0, .1, 0), (0, .1, .4), 'root'); b('body', WC - UP * .5, WC, 'root'); b('wheel', WC, WC + UP * .6, 'body')
for i, h in enumerate(HD):
    b(f'ch{i}', WC + (h['o'] - WC) * .35, h['o'], 'body')
    b(f'na{i}', h['N'][0], h['N'][1], f'ch{i}'); b(f'nb{i}', h['N'][1], h['N'][3], f'na{i}'); b(f'hd{i}', h['P'](0, 0), h['P'](.45, 0), f'nb{i}')
LN = []
for i, q, a, f, k in LEGS:
    n = f'{i}{"L" if q > 0 else "R"}'
    b('a' + n, a[0], a[1], f'ch{i}'); b('b' + n, a[1], a[2], 'a' + n); b('c' + n, a[2], a[3], 'b' + n); b('d' + n, a[3], a[4], 'c' + n)
    LN.append((n, i, q, np.cross(UP, f)))
g = S.mesh(.0165, 27000, marble_horses)
# every point follows the bones of its own horse only: the necks stand close together
v = g.v
who = np.stack([np.min([np.linalg.norm(v - p, axis=1) for p in (h['N'][0], h['N'][1], h['N'][2], h['N'][3], h['P'](.25, 0), h['o'])], 0) for h in HD])
for (n, i, q, ax), (_, _, a, _, _) in zip(LN, LEGS):
    who[i] = np.minimum(who[i], np.min([np.linalg.norm(v - p, axis=1) for p in (a[0], a[1], a[2], a[3], a[4], (a[1] + a[2]) / 2, (a[2] + a[3]) / 2)], 0))
soft_ = np.exp(-who / .035); soft_ /= soft_.sum(0) + 1e-12
W = {}
for i, h in enumerate(HD):
    names = ['body', f'ch{i}', f'na{i}', f'nb{i}', f'hd{i}'] + [c + n for n, j, *_ in LN if j == i for c in 'abcd']
    gg = Geo(v, []); gg.w = ('skin', names, 5)
    for n_, w in m._weights(gg).items():
        W[n_] = W.get(n_, 0) + w * soft_[i]
tot = sum(W.values())

keep = {k_: w / tot for k_, w in W.items()}
top = np.sort(np.array(list(keep.values())), axis=0)[-4]
keep = {k_: np.where(w >= top, w, 0) for k_, w in keep.items()}; tot = sum(keep.values())
_old = m._weights
m._weights = lambda g_: {k_: w / tot for k_, w in keep.items()} if g_.w[0] == 'map' else _old(g_)
g.w = ('map', list(keep), 0)
m.add(g)
for i, h in enumerate(HD):
    for q in (1, -1):
        eye(m, h['P'](.095, .020, q * .072), unit(h['s'] * q + h['f'] * .42 + UP * .08), .038 * h['k'], f'hd{i}', up=h['hu'] * .5 - h['hd'], tall=.66, ring_=False)

# ---------------------------------------------------------------- the wheel: rim, ten columns, hub, rays. All paint repeats every tenth of a turn
RI, RO = 1.32, 1.56
sec = [(RI, -.10), (RI + .03, -.13), (RO - .03, -.13), (RO, -.10), (RO, .10), (RO - .03, .13), (RI + .03, .13), (RI, .10)]
flat_ = lambda prof, n: _kit._stitch([np.stack([r * np.sin(np.linspace(0, 2 * pi, n, endpoint=False)), np.full(n, y), r * np.cos(np.linspace(0, 2 * pi, n, endpoint=False))], 1) for r, y in prof + [prof[0]]], False, 60)


def shine(t, r, lo_, hi_):
    """Gold that keeps its light while the wheel turns: its tone follows the form, not the sky."""
    k = np.clip((r - lo_) / (hi_ - lo_), 0, 1)
    t.paint(t.ramp(k, [(0, O1), (.35, O2), (.6, O3), (1, O2)]))


def rim(t):
    q = t.p - WC; r = np.hypot(q[:, 0], q[:, 2]); a = (np.arctan2(q[:, 0], q[:, 2]) / (2 * pi)) % 1
    shine(t, r, RI, RO)
    side = sst(np.abs(t.n[:, 1]), .5, .7)
    frieze(t, 0, r, 1.44, .175, 'key', (a, 80 * .175 * .56 * 1.18), side)
    e = np.abs(((a * 40) % 1) - .5) / 40 * 2 * pi * RO
    t.paint(B1, t.soft(.052 - e) * (1 - side) * (r > 1.45))


rg = flat_(sec, 90).move(*WC); rg.p0 = rg.v.copy()
m.add(rg.use('metal').paint(O2).surface('smooth').brush(rim), 'wheel')
rows = 20                                                                            # the rays: one star, long and short in turn
P_ = []
for i in range(rows * 4):
    a = 2 * pi * i / (rows * 4); j = i % 8
    P_.append(((1.95 if j == 0 else 1.78 if j == 4 else 1.60 if j in (2, 6) else 1.68) , a))
V = [[r * sin(a), y, r * cos(a)] for y in (-.045, .045) for r, a in [(1.50, a) for _, a in P_]] + [[r * sin(a), y * (.25 if r > 1.7 else 1), r * cos(a)] for y in (-.045, .045) for r, a in P_]
n = len(P_); F = []
for i in range(n):
    j = (i + 1) % n
    F += [(i, j, 2 * n + j, 2 * n + i), (n + j, n + i, 3 * n + i, 3 * n + j), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)]
st = Geo(np.array(V), F, mat='metal', sharp=40)
if st.normals()[2 * n + 1] @ A(0, -1, 0) < -.2:
    st.f = [x[::-1] for x in st.f]


def rays(t):
    r = np.hypot(t.p[:, 0] - WC[0], t.p[:, 2] - WC[2])
    t.paint(t.ramp(r, [(1.5, O0), (1.65, O1), (1.8, O2), (1.95, O3)]))


st.v = st.v + WC; st.p0 = st.v.copy()
m.add(st.paint(O2).surface('smooth').brush(rays), 'wheel')
for i in range(10):
    a = 2 * pi * (i + .5) / 10; d = A(sin(a), 0, cos(a))

    def col(t):
        an = (np.arctan2(t.y, t.x) / (2 * pi)) % 1; s_ = np.sin(((an * 10) % 1) * pi); z = t.z / t.z.max()
        t.paint(t.ramp(z, [(0, M1), (.4, M2), (1, M3)])).shade(.5, s_ ** 2, '#8676ac').raise_(-.010, s_)
        for c, w in ((.02, .05), (.60, .022), (.97, .045)):
            on = t.soft(w - np.abs(t.z - c * t.z.max())); t.paint(O2, on).raise_(.008, on)
    m.add(tube([WC + d * .42, WC + d * .85, WC + d * 1.36], [.088, .082, .072], section=flutes(10, .14), res=2, cap='flat', sharp=180).use('stone').paint(M2).surface('smooth').brush(col), 'wheel')
hub = lathe([(0, -.20), (.30, -.19), (.44, -.13), (.50, -.06), (.50, .06), (.46, .14), (.36, .20), (.20, .26), (0, .29)], 48, 2, 180).rot(-90, 0, 0)


def hub_(t):
    q = t.p - WC; r = np.hypot(q[:, 0], q[:, 2]); a = (np.arctan2(q[:, 0], q[:, 2]) / (2 * pi)) % 1
    shine(t, r, 0, .5)
    bk = (t.p[:, 1] > WC[1]) * 1.
    t.paint(t.ramp(r, [(0, B2), (.30, B1)]), t.soft(.335 - r) * bk)
    k = np.abs(((a * 10 + .5) % 1) - .5) / 10 * 2 * pi * r                            # ten leaves of laurel round the sign
    lf = t.soft(.030 * (1 - np.minimum(np.abs(r - .245) / .070, 1) ** 2) - k) * (np.abs(r - .245) < .070) * bk
    t.paint(O3, lf).raise_(.007, lf)
    m_ = np.maximum(t.soft(.011 - np.abs(r - .335)), t.soft(.010 - np.abs(r - .150))) * bk
    t.paint(O2, m_).raise_(.009, m_)
    ry = t.soft(.020 * (1 - r / .125) - np.abs(((a * 10) % 1) - .5) / 10 * 2 * pi * r) * bk
    t.paint(O3, np.maximum(ry, t.soft(.035 - r)) * bk).raise_(.006, ry)


hub = hub.move(*WC); hub.p0 = hub.v.copy()
m.add(hub.use('metal').paint(O2).surface('smooth').brush(hub_), 'wheel')

# ---------------------------------------------------------------- the sea of stone: a swell and curling crests
E = Stone()
E.egg((0, .22, .14), (1.55, .95, .34), k=.10)
E.egg((0, .30, .42), (.80, .55, .34), k=.14)
CR = []
for i, (x, y, yaw, k) in enumerate(((0, -.62, 0, 1.0), (.72, -.46, 24, 1.1), (-.72, -.46, -24, 1.1), (1.30, -.02, 62, 1.15), (-1.30, -.02, -62, 1.15), (1.15, .72, 125, .95), (-1.15, .72, -125, .95), (0, 1.05, 180, 1.0))):
    a = math.radians(yaw); f = A(sin(a), -cos(a), 0); s = A(cos(a), sin(a), 0); o = A(x, y, 0)
    for j, w in enumerate((-.15, .0, .15)):
        kk = k * (1 - .14 * abs(j - 1))
        p = [o - f * .22 + UP * .12 + s * w, o - f * .04 + UP * .42 * kk + s * w * 1.1, o + f * .16 + UP * .62 * kk + s * w * 1.1, o + f * .38 + UP * .58 * kk + s * w * 1.0, o + f * .42 + UP * .42 * kk + s * w * .8, o + f * .31 + UP * .38 * kk + s * w * .7]
        E.limb([np.asarray(q) for q in p], np.array([.18, .155, .130, .100, .066, .014]) * k, k=.13, tag=f'c{i}', res=4)
    CR.append((o, f, s, k))


def sea(t):
    marble(t, -.1, .85, 91, .5, cut=.15)
    E.relief(t)
    low = sst(-t.wz + .05 * t.noise(.3, 4, 2, 'w'), -.58, -.24)
    t.paint(t.ramp(t.wz, [(0, B0), (.28, B1), (.58, B2)]), low * .92)
    for o, f, s, k in CR:                                                            # lines of the current run up into every crest
        q = t.w - o; a, x = q @ f, q @ s
        near = (np.abs(x) < .40) * (np.abs(a) < .55)
        c = .5 + .5 * cos((x + .04 * sin(t.wz * 9)) / .085 * 2 * pi)
        ln = sst(c, .72, .95) * near * sst(t.wz, .10, .25)
        t.shade(.42, ln, '#8676ac').raise_(-.008, ln)
        gold(t, t.soft(.060 * k - np.linalg.norm(q - (f * .33 + UP * .39 * k), axis=1) * .55 + .01 * t.noise(.06, 3, 1, 'w')) * near, .005)
    r = np.hypot(t.wx, (t.wy - .22) * 1.55)
    frieze(t, 0, t.wz, .085, .10, 'wave', ((np.arctan2(t.wx, -(t.wy - .22)) / (2 * pi)) % 1, 7.6), sst(r, 1.2, 1.3) * (np.abs(t.n[:, 2]) < .8))
    joint(t, A(.5, .6, .4), (1, .3, .2), .70, .060, 7); joint(t, A(-.8, .1, .3), (.4, 1, .3), .60, .056, 8)


m.add(E.mesh(.021, 9500, sea, ground=0.), 'sea')


# ---------------------------------------------------------------- moves
def gallop(L, cyc, amp, spin, stretch=None, extra=None):
    """The eight legs stride on the air, no two alike; the wheel turns by `spin` tenths of a turn. stretch(f) 0..1 throws all legs forward."""
    def more(a, f):
        t = 2 * pi * cyc * f / L
        st_ = stretch(f) if stretch else 0
        am = amp(f) if callable(amp) else amp
        for j, (n, i, q, ax) in enumerate(LN):
            ph = t + j * 2 * pi * 3 / 8
            for c, v in (('a', -am * sin(ph) - 34 * st_), ('b', am * .8 * sin(ph + .9) - 10 * st_), ('c', -am * .9 * (sin(ph + 1.7) + .3) + 34 * st_), ('d', am * .4 * sin(ph + 2.2))):
                a._set(c + n, Quaternion(Vector(ax), math.radians(v)))
        sp = spin(f) if callable(spin) else spin * f / L
        a._set('wheel', Quaternion(Vector((0, 1, 0)), math.radians(36 * sp)))
    return more


def ps(at=(0, 0, 0), body=0, tilt=0, turn=0, neck=0, head=0, scale=1., sea=1., fan=0, each=(0, 0, 0, 0)):
    p = {'body': dict(rot=(body, tilt, turn), loc=at, scale=scale), 'sea': dict(rot=(0, 0, 0), loc=(at[0] * (sea == 1.), at[1] * (sea == 1.) * 1.0, 0), scale=(1, 1, 1) if sea == 1. else (sea, sea, sea))}
    for i in range(4):
        q = (1, -1, 1, -1)[i]; e = each[i]
        p[f'ch{i}'] = (0, 0, q * fan * (.4 if i < 2 else 1)); p[f'na{i}'] = (neck * .5 + e, 0, 0); p[f'nb{i}'] = (neck * .5 + e * .5, 0, 0); p[f'hd{i}'] = (head - e, 0, 0)
    return p


m.stance({})
ST = ps()
rings_fx(m, ['fx_w0', 'fx_w1'], 1.0); rings_fx(m, ['fx_g0'], 1.0, 'ring')
fxb(m, 'fx_sun', WC + A(0, -1.2, 0), (0, -1, 0))
m.add((wreath(1.75, 34, .18, .8) + disc_ring(1.62, 1.50, 60, GF[0], GF[1], .30, .06)).aim(WC + A(0, -1.75, -.2), (0, -1, .05)), 'fx_sun')
dust = Dust(m, 'chip', 14, .10, 51)
m.move('idle', 100, {0: ST, 25: ps((0, 0, .035), -1, 1, 1, 2, -1, fan=1, each=(3, -2, -1, 2)), 50: ps((0, 0, -.02), 1, 0, 0, -2, 2, fan=-1, each=(-2, 3, 2, -2)), 75: ps((0, 0, .03), 0, -1, -1, 1, 0, fan=1, each=(1, 1, -3, 3)), 100: ST}, loop=True, step=2, more=gallop(100, 1, 11, 1))
cv = lambda pts: (lambda f: float(pchip(sorted(pts), [pts[k_] for k_ in sorted(pts)], float(f))))
# a chariot does not leap: the wheel is drawn back half a turn, the four pull, and all of it drives into him, through him, and spins out
fxb(m, 'fx_band', (0, .4, .03))
q_ = np.linspace(0, 1, 15); g = sweep(np.stack([.05 * sin(q_ * 9), .3 + 3.3 * q_, 0 * q_ + .035], 1), UP, .46 * (1 - q_ ** 1.6 * .85), .012, 0, 6)
g.col = np.concatenate([ramp([(0, GF[0]), (.35, GF[1]), (1, GF[2])], g.t), (.85 * (1 - g.t) ** 1.1)[:, None]], 1); m.add(g.use('fx'), 'fx_band')      # the light it leaves on the ground behind it
K = {0: ST, 6: ps((0, .20, .0), -5, neck=-8, head=8, fan=2), 11: ps((0, .46, .02), -9, neck=-16, head=14, fan=5), 16: ps((0, .52, .03), -8, neck=-12, head=8, fan=4, each=(4, -4, -3, 3)), 21: ps((0, .10, .04), 2, neck=4, head=-2, fan=1, each=(-3, 3, 4, -4)), 26: ps((0, -.75, .04), 9, neck=14, head=-10, fan=-3, each=(4, -3, -4, 3)),
     31: ps((0, -1.75, -.02), 15, neck=20, head=-14, fan=-5), 34: ps((0, -2.05, .0), 13, neck=12, head=-4, fan=-3, each=(-4, 4, 3, -3)), 38: ps((0, -2.40, .02), 11, neck=16, head=-10, fan=-3, each=(4, -3, -4, 4)), 42: ps((0, -2.60, .02), 6, neck=8, head=-4, fan=-1), 48: ps((0, -2.62, .03), -5, neck=-10, head=8, fan=3), 56: ps((0, -2.25, .02), -2, neck=-4, head=4, fan=2, each=(2, -2, -2, 2)), 68: ps((0, -.70, .02), 2, neck=3, fan=0), 82: ST}
yb = lambda f: float(pchip([0, 16, 31, 42, 56, 82], [0, .52, -1.75, -2.60, -2.25, 0], float(f)))
show(K, 'fx_band', *[(f, ((.9, float(s_), 1) if 0 else float(s_)), (0, yb(f), 0)) for f, s_ in zip(range(20, 53), np.concatenate([smoothstep(np.arange(20, 32), 18, 31), np.ones(11), 1 - smoothstep(np.arange(43, 53), 42, 53)]))])
dust.go(K, 31, A(0, -3.9, 1.3), 19, 1.2, .9)
m.move('attack', 82, K, step=1, more=gallop(82, 5, cv({0: 11, 8: 14, 16: 20, 28: 30, 40: 28, 50: 14, 82: 11}), cv({0: 0, 5: -2, 11: -5, 15: -4.5, 22: 1, 31: 11, 42: 22.5, 52: 28, 64: 29.8, 82: 30}), cv({0: 0, 22: 0, 30: .45, 36: .2, 44: 0, 82: 0})), hit=31)
G = ps((0, .16, -.10), 6, neck=22, head=12, fan=-5)
K = {0: ST, 12: G, 26: ps((0, .22, -.13), 7, neck=24, head=13, fan=-5), 42: G, 56: ps((0, 0, .04), -2, neck=-4), 70: ST}
show(K, 'fx_sun', (12, .2), (20, 1), (41, 1.03), (48, .05)); show(K, 'fx_w1', (12, .4), (21, 2.0), (41, 2.05), (48, .05))
m.move('defend', 70, K, step=2, more=gallop(70, 1, cv({0: 11, 14: 3, 42: 3, 70: 11}), cv({0: 0, 20: 3, 44: 7, 70: 10})), guard=(15, 43))
# summon: the sea swells out of the ground, and the sun comes up out of it as it does every morning
K = {0: ps((0, 0, -1.55), 24, neck=26, head=14, scale=.02, sea=.04), 5: ps((0, 0, -1.55), 24, neck=26, head=14, scale=.02, sea=.10), 16: ps((0, 0, -1.35), 22, neck=26, head=14, scale=.20, sea=1.04), 34: ps((0, 0, .10), -12, neck=-10, head=-6, scale=1.03, fan=5), 46: ps((0, 0, .06), -9, neck=-8, head=-8, fan=4), 66: ST}
show(K, 'fx_w0', (4, .4), (16, 1.9), (36, 2.05), (48, 2.6), (54, .05)); show(K, 'fx_g0', (32, .3), (46, 2.8), (51, .05))
dust.go(K, 14, (0, 0, .3), 22, 1.7, 2.0)
m.move('summon', 66, K, step=2, more=gallop(66, 2, cv({0: 8, 20: 20, 46: 22, 66: 11}), cv({0: 0, 14: .5, 40: 7, 66: 10})))

if __name__ == '__main__':
    m.finish(card=dict(clip='summon', frame=44, yaw=26, pitch=2, zoom=1.2), ao_tint='#7a6a9a')
