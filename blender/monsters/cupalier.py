"""Cupalier: a wedding cake built like a gothic palace, and nothing but a cake. Four tiers of dark chocolate, ruby glaze that ran down in points,
windows of boiled sugar lit from inside; one slice has been cut out, and the light falls through the gap."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

m = Monster('cupalier', 'Cupalier, Palace of the Last Guest', deck='Candy', role='small', attribute='EARTH', type='Warrior', level=3,
            atk=1300, defense=1800, accent='#ffb86a', range='ranged',
            lore='It was set out for a prince who never came down to breakfast. Every night a light goes on behind the sugar windows, and the table has one plate more.')
GLASS = [('#7a2404', '#ffb02e'), ('#5a0420', '#e0244a'), ('#8a3208', '#ffd98a'), ('#6a1c06', '#f58a18')]
T = [(1.04, .20, .66), (.79, .88, .70), (.55, 1.60, .66), (.335, 2.28, .52)]              # radius, foot, height of the four tiers
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('hips', (0, 0, .2), (0, 0, .8), 'root')
for i in (1, 2, 3):
    m.bone(f't{i + 1}', (0, 0, T[i][1]), (0, 0, T[i][1] + .4), 'hips' if i == 1 else f't{i}')
m.bone('spire', (0, 0, 2.82), (0, 0, 3.4), 't4')
m.bone('fx_blade', (0, -.52, .60), (0, -.52, .90), 'root')
m.bone('fx_burst', (0, -5.6, 1.1), (0, -5.6, 1.6), 'root')
m.bone('fx_ward', (0, -1.6, 1.4), (0, -1.6, 2.0), 'root')
B = ['hips', 't2', 't3', 't4']
CUT = (246, 294)
sec = lambda d: (math.cos(math.radians(d)), math.sin(math.radians(d)))


def stone(R, h, n=8, cut=False):
    """Dark chocolate, cast: a few large courses of blocks, a band of gold at foot and top, warm where the windows shine on it."""
    def fn(t):
        a = np.arctan2(t.y, t.x)
        u = a / (2 * np.pi) * n * 3
        side = t.soft(.6 - np.abs(t.n[:, 2]), .1)
        k = t.z / h
        t.paint(t.ramp(k, [(0, '#2a0f12'), (.5, '#4a2020'), (1, '#6a3028')]))
        row = np.floor(t.z / .22)
        j = np.minimum(np.abs(t.z / .22 - np.round(t.z / .22)) * .22, np.abs((u + .5 * (row % 2)) % 1 - .5) * -R * 2 * np.pi / n / 3 + R * np.pi / n / 3)
        t.shade(.42, t.soft(.012 - j, .006) * side, '#14040a').raise_(-.006, t.soft(.014 - j, .008) * side)
        t.light(.14, t.band(t.z, h * .92, h * .2, h * .1) * side, '#ffb48c')
        for z, w in ((.045, .034), (h - .15, .026)):
            b = t.band(t.z, z, w, .004) * side
            t.shade(.5, t.band(t.z, z, w * 2, .01) * side, '#14040a').paint(TRIM, b).raise_(.010, b)
        t.shade(.5, t.hollow, '#14040a')
        if cut:
            on = np.zeros(len(t.x), np.float32)
            for q in CUT:
                c, s = sec(q)
                on = np.maximum(on, t.soft(.012 - np.abs(t.x * -s + t.y * c), .003) * t.soft(t.x * c + t.y * s, .01) * smoothstep(np.abs(t.n[:, 0] * -s + t.n[:, 1] * c), .6, .8))
            t.hull = R * .90
            layers(t, h, on, '#d01c40', ('#6a2c16', '#c07a3c'), 3)
            pores(t, .11, .017, '#3a140c', .55, 4, on * t.soft(.60 - (t.z / h * 3) % 1, .05))
            r = np.hypot(t.x, t.y)
            t.paint('#3a1616', on * t.soft(r - R * .895, .004))
            t.light(.45, on * smoothstep(r, .75, .2), '#ffc060')
    return fn


for i, (R, z, h) in enumerate(T):
    g = tier(R, h, CUT if i == 0 else None, 48 if i < 2 else 40, .07)
    m.add(icing(octagon(g), stone(R, h, cut=i == 0)).move(0, 0, z), B[i])
    ring_ = np.array([(R * 1.004 * math.cos(a), R * 1.004 * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 96 if i < 2 else 64, endpoint=False)])
    w = 2 * np.pi / 8
    a = np.arctan2(ring_[:, 1], ring_[:, 0]) + w / 2
    ring_ *= (np.cos(np.pi / 8) / np.cos((a % w) - w / 2))[:, None]
    dr = drips(16 - 2 * i, .055, (.03, .27 - .03 * i), .115 + .02 * i, 5 + i)
    g = poured(ring_, h, dr, rows=8, main='#520a1c', deep='#1c030a', light='#9c2038')
    if i == 0:                                                                  # no glaze over the gap
        c_ = np.array([g.v[list(f)].mean(0) for f in g.f])
        w_ = np.degrees(np.arctan2(c_[:, 1], c_[:, 0])) % 360
        keep = [f for f, q in zip(g.f, w_) if not CUT[0] - 1 < q < CUT[1] + 1]
        ids = sorted({j for f in keep for j in f})
        new = {o: n for n, o in enumerate(ids)}
        q = Geo(g.v[ids], [tuple(new[j] for j in f) for f in keep], sharp=180)
        q.art, q.grain, q.mat, q.surf, q.p0 = g.art, g.grain, g.mat, g.surf, g.p0[ids]
        g = q
    m.add(g.move(0, 0, z), B[i])

# ---- the light inside: a core that shines out of the cut
core = tube([(0, 0, .22), (0, 0, .50), (0, 0, .84)], [.30, .34, .30], 16, 3)
m.add(core.grad('#ff8a1e', '#ffe6a0', 'z', .2, .8).use('glow:#ffb040'), 'hips')

# ---- one large window on each free side of the two lower tiers; four thick round towers at the corners of the first, nothing on the upper ones
for i, (R, z, h) in enumerate(T[:3]):
    ap = R * math.cos(math.pi / 8)
    ww, wh = R * (.50, .50, .48)[i], h * .66
    for j in range(4):
        d = 90 * j
        if i == 0 and CUT[0] < d < CUT[1]:
            continue
        m.add(window(ww, wh, GLASS, seed=i + j).rot(0, 0, d + 90).move(ap * sec(d)[0] * 1.004, ap * sec(d)[1] * 1.004, z + h * .12), B[i])


def tower(r, h):
    """A corner tower in one piece: a thick round shaft, a soft collar of gold, a low round cap of glaze like a small cake, a pearl of gold on top."""
    g = lathe(spline([(0, 0), (r * 1.06, 0), (r, h * .10), (r, h * .55), (r * .98, h * .92), (r * 1.20, h), (r * 1.26, h + r * .16), (r * 1.22, h + r * .34), (r * 1.24, h + r * .55), (r * 1.14, h + r * .92), (r * .88, h + r * 1.20), (r * .52, h + r * 1.36), (r * .26, h + r * 1.40), (r * .30, h + r * 1.50), (r * .24, h + r * 1.66), (0, h + r * 1.74)], 4), 28, 1, sharp=180)
    g.p0 = g.v.copy()

    def fn(t):
        k = t.z - h
        t.paint(t.ramp(t.z, [(0, '#2a0f12'), (h, '#6a3028')]))
        t.paint(t.ramp(k / r + .35 * t.n[:, 2], [(.2, '#520a1c'), (.9, '#7a1228'), (1.7, '#b83048'), (2.1, '#d85a68')]), t.soft(k - r * .34, .006))
        t.light(.5, t.band(k, r * .62, r * .14, r * .10), '#ffc0c0')
        gold = np.maximum(t.soft(k + r * .05, .006) * t.soft(r * .34 - k, .006), t.soft(k - r * 1.40, .006))
        t.paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, TRIM), (1, '#ffe2a0')]), gold)
        t.shade(.45, t.hollow * (1 - gold), '#14040a')
    return icing(g, fn)


for j in range(4):
    c, s = sec(45 + 90 * j)
    m.add(tower(.225, .70).move(T[0][0] * .99 * c, T[0][0] * .99 * s, T[0][1]), B[0])

# ---- the great spire
SPIRE = [(0, 0), (.36, 0), (.415, .05), (.425, .15), (.39, .26), (.31, .35), (.20, .40), (.11, .415), (.09, .43), (.14, .46), (.185, .54), (.19, .62), (.155, .71), (.09, .765), (.03, .755), (0, .745)]                 # one low round cap of glaze, and on it a cherry


def roof(t):
    u = np.arctan2(t.y, t.x) / (2 * np.pi) * 12
    h, sh, k = t.scales(u * .15, t.z, .15, 1.3, 4)
    f = t.soft(.425 - t.z, .006)
    t.paint(t.ramp(t.z, [(0, '#4a0a1e'), (.22, '#7a1228'), (.42, '#c03a50')])).shade(.5, sh * f, '#1c0410').light(.15, smoothstep(h, .6, .95) * f, '#ff9ab0').raise_(.008, h * f)
    c = 1 - f                                                                  # the cherry: the one thing on the cake that shines
    t.paint(t.ramp(t.z, [(.43, '#5a0010'), (.56, '#d4102c'), (.74, '#ff4a50')]), c).light(.9, c * t.soft(.055 - np.sqrt((t.x - .085) ** 2 + (t.y + .085) ** 2 + (t.z - .665) ** 2), .02), '#fff0f0')
    t.paint(t.ramp(t.n[:, 2], [(-1, '#a8602a'), (.2, TRIM), (1, '#ffe2a0')]), t.soft(.055 - t.z, .004))


m.add(icing(lathe(SPIRE, 36, 3, 180), roof).move(0, 0, 2.79), 'spire')

# ---- the stand: a plate of old gold on a foot
m.add(lathe(spline([(0, 0), (.62, 0), (.66, .03), (.50, .07), (.44, .11), (1.10, .13), (1.30, .16), (1.34, .185), (1.30, .20), (0, .20)], 2), 48).paint('#ffffff').use('metal').surface('smooth').tile('hammered', plain=True).brush(
    lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y), [(0, '#7a4a1c'), (1.1, '#b87a34'), (1.3, '#ffdc90')])), t.shade(.5, t.hollow, '#3a1810'))), 'root')
m.add(whip(border(1.075, .115), bordered(int(round(2 * np.pi * 1.075 / .115)), CREAM, '#c98a6a')).move(0, 0, .215), 'hips')

# ---- effects: the light out of the cut, one flat fan of strawberry round a core of gold
BL = [(-.95, '#ffd070', .0, 0), (-.52, '#ff9a4a', .55, .05), (-.20, '#ffe9a8', 1., .09), (0, '#fff6d8', 1., .10), (.16, '#ff5a78', 1., .06), (.27, '#c81440', .95, 0)]
v, f, c = [], [], []
for side in (1, -1):
    o = len(v)
    for j in range(29):
        a = math.radians(22 + 136 * j / 28); w = math.sin(math.pi * (j + .15) / 28.3) ** .6
        for d_, col, al, up_ in BL:
            r = 1.40 + d_ * w; v.append((r * math.cos(a), 1.20 - r * math.sin(a), side * up_ * w)); c.append((*rgb(col), al * min(1, .25 + w)))
    for j in range(28):
        for q in range(5):
            k = o + j * 6 + q; f.append((k, k + 1, k + 7, k + 6) if side > 0 else (k, k + 6, k + 7, k + 1))
m.add(Geo(np.array(v), f, np.array(c), 'fx', 180).move(0, -.52, .60), 'fx_blade', fx=True)
burst(m, 'fx_burst', (0, -5.6, 1.1), 12, 1.2, .10, (BERRY, '#ffc060', CREAM))
doily(m, 'fx_ward', (0, -1.6, 1.4), 1.6, '#ffcf9a', n=16)

# ---- moves: the tiers turn against each other, rise and fall back into place
up = lambda a, h: {'t2': dict(rot=(0, 0, a), loc=(0, 0, h)), 't3': dict(rot=(0, 0, -2 * a), loc=(0, 0, h * .9)), 't4': dict(rot=(0, 0, 2 * a), loc=(0, 0, h * .8)), 'spire': dict(rot=(0, 0, 0), loc=(0, 0, h * .8))}
m.stance({'hips': dict(rot=(0, 0, 20))})
m.clip('idle', 120, {60: {'t2': dict(loc=(0, 0, .018)), 't3': dict(loc=(0, 0, .022)), 't4': dict(loc=(0, 0, .022)), 'spire': dict(loc=(0, 0, .03))}}, loop=True)

# The cut slice turns to him while the tiers lift one by one; the light gathers in the gap, the cake squeezes itself and it shoots out as a blade; the recoil tips the whole palace and it wobbles to rest.
at_ = lambda f, *r: float(np.interp(f, [q[0] for q in r], [q[1] for q in r]))
soft_ = lambda f, a, b: float(smoothstep(f, a, b))
keys = {}
for f in range(85):
    o = f - 30; tip = 0 if o < 0 else -21 * math.exp(-o / 13) * math.sin(o * .36); q = .11 * soft_(f, 14, 26) * (1 - soft_(f, 28, 31)) - .05 * (math.exp(-max(o, 0) / 5) * math.sin(max(o, 0) * .7))
    turn = -20 * soft_(f, 1, 13) * (1 - soft_(f, 58, 82)); rise = lambda a, h, g=0: h * soft_(f, a, a + 6) * (1 - soft_(f, 17, 27)) + (g * math.sin(math.pi * min(max((o - 1) / 13, 0), 1)) + g * .25 * math.sin(math.pi * min(max((o - 14) / 8, 0), 1)))
    keys[f] = {'hips': dict(loc=(0, -.012 * tip if o >= 0 else .07 * soft_(f, 14, 26), 0), rot=(tip if o >= 0 else 5 * soft_(f, 14, 26) * (1 - soft_(f, 27, 30)), 0, turn), scale=(1 + q * .6, 1 - q, 1 + q * .6)),
               't2': dict(loc=(0, 0, rise(2, .34, .16)), rot=(tip * .25, 0, 0)), 't3': dict(loc=(0, 0, rise(6, .30, .20)), rot=(tip * .30, 0, 0)), 't4': dict(loc=(0, 0, rise(10, .26, .26)), rot=(tip * .35, 0, 0)), 'spire': dict(loc=(0, 0, rise(12, .18, .46)), rot=(tip * .4, 0, 0))}
    u = max(f - 27, 0) / 12; g = at_(f, (13, .001), (18, .16), (27, .36), (29, .46), (32, 1.30), (39, 1.55), (43, 1.65), (46, 1.3))
    keys[f]['fx_blade'] = dict(loc=(0, -5.55 * u, .80 * min(u, 1) + .02 * math.sin(f)), rot=(0, 0, 0), scale=(g, g * at_(f, (39, 1), (46, .1)), g * at_(f, (40, 1), (47, .05))) if 13 < f < 47 else .001) if f < 48 else dict(scale=.001)
m.clip('attack', 84, keys, fx=[dict(bone='fx_burst', start=38, peak=48, hold=49, end=58)], hit=39)
sunk = lambda k: {'t2': dict(loc=(0, 0, -.34 * k)), 't3': dict(loc=(0, 0, -.34 * k)), 't4': dict(loc=(0, 0, -.30 * k)), 'spire': dict(loc=(0, 0, -.10 * k))}
m.clip('defend', 60, {9: sunk(1), 22: sunk(.92), 42: sunk(1)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=43, end=52)], guard=(9, 45))
hide = {'t2': dict(loc=(0, 0, -.62)), 't3': dict(loc=(0, 0, -.62)), 't4': dict(loc=(0, 0, -.60)), 'spire': dict(loc=(0, 0, -.9))}
part = lambda a, b, c, d: {'t2': dict(loc=(0, 0, a)), 't3': dict(loc=(0, 0, b)), 't4': dict(loc=(0, 0, c)), 'spire': dict(loc=(0, 0, d))}
m.clip('summon', 66, {0: hide, 10: hide, 20: part(.05, -.62, -.60, -.9), 30: part(0, .05, -.60, -.9), 40: part(0, 0, .05, -.6), 50: part(0, 0, 0, .06), 58: part(0, 0, 0, 0)})
shrink(m, .84)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=22, pitch=2, zoom=1.0, fov=40))
