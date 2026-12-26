"""Macarella: a leaning tower of seven macarons that turn against each other, light in every filling; a ribbon of pulled caramel climbs round it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

m = Monster('macarella', 'Macarella, the Turning Tower', deck='Candy', role='medium', attribute='LIGHT', type='Spellcaster', level=5,
            atk=2000, defense=2200, accent='#ffcf8a', range='ranged',
            lore='Seven rooms, one above the other, and no two turn the same way. Whoever goes up to complain about the noise comes down as crumbs.')
#        radius, height, deep, main, light, decoration
ROW = [(.98, .56, '#1c0a0a', '#4a2320', '#7a4036', 'gold'), (.80, .48, '#a8825a', '#ecd9b4', '#fff6e2', 'cocoa'), (.88, .50, '#3a0618', '#7e1838', '#b83a5c', 'thread'),
       (.66, .43, '#5a3216', '#a8703a', '#d8a868', 'nut'), (.73, .44, '#8a4a5a', '#d897a6', '#f6cdd4', 'gold'), (.52, .38, '#1c0a0a', '#4a2320', '#7a4036', 'thread'), (.56, .36, '#a8825a', '#ecd9b4', '#fff6e2', 'nut')]
OFF = [(0, 0), (.10, .05), (.02, .14), (-.13, .08), (-.08, -.08), (.08, -.09), (.12, .03)]
TILT = [(0, 0), (3, 3), (-3, 4), (-4, -5), (4, -4), (4, 5), (-6, 7)]
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .2), (0, 0, .5), 'root')
m.bone('ribbon', (0, 0, .26), (0, 0, .6), 'hips')
z, C = .26, []
for i, (R, h, *_x) in enumerate(ROW):
    C.append(np.array((*OFF[i], z + h / 2)))
    m.bone(f's{i + 1}', C[i] - (0, 0, h / 2), C[i], f's{i}' if i else 'hips')      # carries what lies above it
    m.bone(f'm{i + 1}', C[i], C[i] + (0, 0, .2), f's{i + 1}')                       # turns
    z += h * .985
TOP = z
SMALL = .86                                                                      # the whole tower is made this much smaller at the end; effects are not
for i in (6, 5, 4):
    m.bone(f'fx_top{i + 1}', C[i] * SMALL, C[i] * SMALL + (0, 0, .3), 'root')
m.bone('fx_burst', (0, -6.2, 1.4), (0, -6.2, 1.8), 'root')
m.bone('fx_ward', (0, -1.35, 1.7), (0, -1.35, 2.1), 'root')


def shell2(size, deep, main, light, deco, seed):
    """A real macaron: smooth dome with a soft sheen and hair cracks, the torn foot, filling to the edge."""
    R, h, g_, f_ = size

    def fn(t):
        z, r, a, up = np.abs(t.z), np.hypot(t.x, t.y), np.arctan2(t.y, t.x), t.n[:, 2]
        t.paint(t.ramp(up, [(-1, deep), (-.2, main), (.55, main), (1, light)]))
        t.paint(light, smoothstep(t.noise(.45, seed, 2), .2, 1.) * .22)
        ft = t.band(z, (f_ + g_) / 2, (f_ - g_) * 1.15, .006) * t.soft(r - R * .86, .01)
        c, rim, k = t.cells(.050, seed + 4, jitter=.95, stretch=(1, 1, .6))
        t.paint(t.ramp(k, [(0, main), (1, light)]), ft).shade(.62, ft * smoothstep(rim, .30, 0), deep).raise_(-.012, ft * smoothstep(rim, .30, 0))
        t.shade(.55, t.band(z, f_ + .010, .022, .008) * t.soft(r - R * .86, .01), deep)
        dome = t.soft(z - f_ - .02, .01)
        c2, rim2, _ = t.cells(.30, seed + 9, jitter=.95)
        ck = smoothstep(rim2, .022, 0) * dome * smoothstep(t.noise(.5, seed + 2, 1), .1, .4)
        t.shade(.35, ck, deep).raise_(-.004, ck)
        fl = t.soft(g_ - z, .006) * t.soft(r - R * .78, .01)
        t.paint('#ffb45a', fl)
        topd = dome * smoothstep(up, .15, .5)
        if deco == 'gold':                                                     # torn gold leaf
            n = t.noise(.20, seed + 20, 3) + .25 * np.cos(a - seed) - .40
            k_ = t.soft(n * .09, .004) * topd
            t.paint(t.ramp(t.noise(.05, 3, 1), [(-1, '#c98a34'), (.3, '#ffd27a'), (1, '#fff0b8')]), k_).raise_(.005, k_)
        if deco == 'cocoa':                                                    # half of it dusted with cocoa through a stencil
            k_ = smoothstep(np.sin(a - .8), -.05, .05) * topd
            t.paint('#7a4424', k_ * (.62 + .30 * np.clip(t.noise(.03, 5, 1), 0, 1)))
        if deco == 'thread':
            u = t.x * math.cos(seed) + t.y * math.sin(seed)
            w = -t.x * math.sin(seed) + t.y * math.cos(seed)
            d = np.abs(((u + .05 * np.sin(w * 7)) / .15) % 1 - .5) * .15
            k_ = t.soft(.016 - d, .004) * topd * t.soft(R * .72 - np.abs(w) * 1.1, .01)
            t.shade(.4, t.soft(.030 - d, .01) * topd, deep).paint('#ffe2b8', k_).raise_(.010, k_)
        if deco == 'nut':
            s, k3 = t.spots(.085, .021, seed, vary=.6, jitter=.95)
            q = s * topd * smoothstep(t.noise(.4, seed + 3, 1) + .5 * np.cos(a - 2), .05, .35)
            t.shade(.4, q, deep).paint(t.pick(k3, ['#c98a44', '#e8c07a', '#8a5a2a']), q).raise_(.012, q)
        t.light(.30, t.band(r, R * .66, R * .14, R * .10) * smoothstep(up, .3, .8), '#fff2e0').shade(.5, t.hollow, deep)
    return fn


for i, (R, h, deep, main, light, deco) in enumerate(ROW):
    g = macaron(R, h, .24, .17, 42 if R > .7 else 34, i + 1)
    m.add(whip(g, shell2(g.size, deep, main, light, deco, i + 3)).rot(*TILT[i]).move(*C[i]), f'm{i + 1}')
    b = g.size[2]
    rn = lathe([(R * .80, -b * .96), (R * .945, -b * .9), (R * .965, 0), (R * .945, b * .9), (R * .80, b * .96)], 32)
    m.add(rn.paint('#e8700e').tint('#ffc850', np.exp(-(rn.v[:, 2] / (b * .62)) ** 2)).use('glow:#ff9a2e').rot(*TILT[i]).move(*C[i]), f'm{i + 1}')     # the filling: hot caramel, lit

# ---- the ribbon: pulled caramel, one turn and a half round the tower, its end stands up as a flame
ks = np.linspace(0, 1, 26)
an = math.radians(-150) + ks * math.radians(560)
zs = .30 + ks ** 1.02 * (TOP + .55 - .30)
rr = np.interp(zs, [.3, .55, .9, 1.4, 1.9, 2.4, 2.8, TOP, TOP + .55], [1.30, 1.16, 1.12, 1.06, .98, .86, .78, .50, .02])
ox, oy = (np.interp(zs, [c[2] for c in C], [c[j] for c in C]) for j in (0, 1))
rb = tube(np.stack([ox + rr * np.cos(an), oy + rr * np.sin(an), zs], 1), [(.03 + .055 * math.sin(math.pi * min(k * 1.25, 1)) if k < .8 else .085 * (1 - k) / .2 * .9, .018 if k < .98 else 0) for k in ks], 8, 3, up=(0, 0, 1), sharp=180)
m.add(icing(rb, lambda t: (t.paint(t.ramp(t.wz, [(.2, '#8a3a0c'), (1.6, '#d8801e'), (TOP + .5, '#ffe6a0')])), t.light(.4, smoothstep(np.abs(t.x), .03, .06), '#fff0c0'))), 'ribbon')
m.add(icing(lathe([(0, -.02), (.09, -.02), (.135, .05), (.12, .15), (.065, .225), (0, .24)], 20, 2), drupes('#a01438', '#40041a', '#e8506c', .058)).rot(-6, 7).move(C[6][0], C[6][1], TOP - .01), 'm7')

# ---- the stand
m.add(lathe(spline([(0, 0), (.60, 0), (.64, .03), (.34, .08), (.30, .14), (.92, .19), (1.10, .22), (1.13, .245), (1.08, .26), (0, .26)], 2), 48).paint('#ffffff').use('metal').surface('smooth').tile('hammered', plain=True).brush(
    lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#7a4a1c'), (.9, '#b87a34'), (1.1, '#ffdc90')])), t.shade(.5, t.hollow, '#3a1810'))), 'root')

# ---- effects: the three storeys on top once more, for the throw
for i in (6, 5, 4):
    R, h, deep, main, light, deco = ROW[i]
    if i == 5:
        deep, main, light = '#4a2320', '#8a4a38', '#c88a6a'                     # light effects cannot show a dark brown
    q = macaron(R * SMALL, h * SMALL, .24, .17, 22, i + 1); g_, up_ = q.size[2], q.normals()[:, 2]; z_ = np.abs(q.v[:, 2])
    q.paint(main, 1.).tint(deep, smoothstep(-up_, -.1, .9)).tint(light, smoothstep(up_, .5, 1) * .7).tint(deep, np.exp(-((z_ - (g_ + q.size[3]) / 2) / (g_ * .5)) ** 2) * .45).tint('#ff9a2e', z_ < g_ * .9)
    m.add(q.rot(*TILT[i]).move(*(C[i] * SMALL)).use('fx'), f'fx_top{i + 1}')
burst(m, 'fx_burst', (0, -6.2, 1.4), 16, 1.1, .085, ('#ffcf6a', '#7e1838', CREAM, '#4a2320'))
doily(m, 'fx_ward', (0, -1.35, 1.7), 1.7, '#ffd9a0', n=18)

# ---- moves
SG = [1, -1, 1, -1, 1, -1, 1]
spin = lambda f: {f'm{i + 1}': (0, 0, SG[i] * f) for i in range(7)}
sway = lambda a, b=0.: {f's{i + 1}': (a * .5, a, 0) if i else (0, 0, 0) for i in range(7)}
m.stance({'hips': dict(rot=(0, 0, 0))})
m.clip('idle', 180, {**{f: {**spin(2 * f), **sway(1.2 * math.sin(f / 180 * 2 * math.pi))} for f in range(20, 180, 20)}, 180: spin(360)}, loop=True)


def path(*rows):
    """(frame, value)... -> a smooth curve that stands still at its turning points."""
    F, V = np.array([r[0] for r in rows], float), np.array([r[1] for r in rows], float); d = np.diff(V) / np.diff(F); D = np.zeros(len(F)); a, b = d[:-1], d[1:]
    D[1:-1] = np.where(a * b > 0, 2 * a * b / np.where(np.abs(a + b) < 1e-9, 1, a + b), 0)

    def at(f):
        f = min(max(f, F[0]), F[-1]); i = min(int(np.searchsorted(F, f, 'right')) - 1, len(F) - 2); h = F[i + 1] - F[i]; u = (f - F[i]) / h
        return float((1 + 2 * u) * (1 - u) ** 2 * V[i] + u * (1 - u) ** 2 * h * D[i] + u * u * (3 - 2 * u) * V[i + 1] + u * u * (u - 1) * h * D[i + 1])
    return at


# The tower winds up against itself like a whip, storey after storey, and cracks: its three top storeys fly off whole, one after the other, hit, bounce up, sail home and drop back on.
twist = path((0, 0), (14, -75), (24, -110), (30, 200), (38, 520), (50, 680), (76, 720))
whip_ = path((0, 0), (8, 1.), (20, -6.2), (24, -6.4), (30, 7.0), (34, 5.), (41, -2.6), (48, 1.4), (55, 0), (76, 0))
THROW = {6: (30, 42, 66), 5: (33, 45, 63), 4: (36, 48, 60)}                    # storey: it leaves, it hits, it is home
squash = path((0, 0), (9, .10), (14, .02), (25, .07), (30, -.06), (36, .02), (44, 0), (59, 0), (61, .09), (62.6, .03), (64, .10), (65.6, .03), (67, .12), (70, -.03), (73, .01), (76, 0))
keys = {}
for f in range(77):
    q = squash(f); p = {'hips': dict(scale=(1 + q * .55, 1 - q, 1 + q * .55))}
    for i in range(7):
        a = whip_(f - (i - 3) * .55) * (1 if i else 0); t = THROW.get(i); away = t and t[0] <= f < t[2]
        p[f'm{i + 1}'] = (0, 0, SG[i] * twist(f)); p[f's{i + 1}'] = dict(rot=(a, a * .12, 0), scale=.004 if away else 1)
    for i, (a, h, b) in THROW.items():
        P0, T_ = C[i] * SMALL, np.array(((i - 5) * .28, -6.1, 1.25 + .22 * (i - 5)))
        if f <= h:
            u = min(max((f - a) / (h - a), 0), 1); at = P0 + (T_ - P0) * u + (0, 0, .30 * 4 * u * (1 - u)); tip = 12 * math.sin(math.pi * u)
        else:
            u = min((f - h) / (b - h), 1); at = T_ + (P0 - T_) * u ** .85 + (0, 0, (1.15 + .25 * (i - 4)) * 4 * u * (1 - u)); tip = -16 * math.sin(math.pi * u)
        p[f'fx_top{i + 1}'] = dict(loc=tuple(at - P0), rot=(tip, 0, SG[i] * (47 * (f - a) if f <= h else 47 * (h - a) + 360 * round(47 * (h - a) / 360 + 1.5) * u - 47 * (h - a) * u)), scale=1 if a <= f < b else .001)
    k = float(np.interp(f, [28, 32, 58, 67], [1, .60, .60, 1])); p['ribbon'] = dict(rot=(0, 0, -twist(f) * .5), scale=(1, k, 1))
    keys[f] = p
m.clip('attack', 76, keys, fx=[dict(bone='fx_burst', start=41, peak=51, hold=52, end=60)], hit=42)
press = lambda k, f: {**spin(f), **{f's{i + 1}': dict(loc=(-(OFF[i][0] - OFF[i - 1][0]) * k, -(OFF[i][1] - OFF[i - 1][1]) * k, -.012 * k)) for i in range(1, 7)}}
m.clip('defend', 58, {9: press(1, 60), 22: press(1, 200), 41: press(1, 320), 58: spin(360)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=41, end=50)], guard=(9, 43))
keys = {}
FALL = 9
for f in range(0, 73, 3):                                                   # they fall one by one and settle, each a little later than the one below
    p, above = {}, 0.
    for i in range(1, 7):
        t0 = 3 + 8 * (i - 1)
        u = min(max((f - t0) / FALL, 0), 1)
        hgt = (1 - u * u) * 2.2 if u < 1 else (.05 * math.sin(min((f - t0 - FALL) / 5, 1) * math.pi))
        p[f's{i + 1}'] = dict(loc=(0, 0, hgt - above))
        above = hgt
    keys[f] = {**p, **spin(min(f, 72) * 5), 'ribbon': dict(rot=(0, 0, -240 * (1 - min(max((f - 42) / 27, 0), 1))), scale=max(.01, min(max((f - 42) / 27, 0), 1)))}
m.clip('summon', 72, keys)
shrink(m, SMALL)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=24, pitch=4, zoom=1.0, fov=40))
