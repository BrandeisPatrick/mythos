"""Crostaceus: a fruit tart as a shield. Its glaze is a rose window of boiled sugar and fruit, the light comes from the caramel that boils under it."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from cake import *

m = Monster('crostaceus', 'Crostaceus, the Rose Window', deck='Candy', role='medium', attribute='WATER', type='Beast', level=5,
            atk=1700, defense=2600, accent='#ffb86a', range='melee', reach=3.6,
            lore='Every summer the orchard shed its best fruit onto a flat stone by the well. This year the stone rose, turned its face to the village, and all the windows went dark but one.')
R, Z, FACE = 1.12, 1.52, 34                                                 # radius of the tart, height of its middle, how far its face looks up
m.bone('root', (0, 0, 0), (0, 0, .25))
m.bone('hips', (0, 0, Z), (0, 0, Z + .4), 'root')
m.bone('disc', (0, 0, Z), (0, -math.cos(math.radians(FACE)) * .4, Z + math.sin(math.radians(FACE)) * .4), 'hips')
m.bone('fx_burst', (0, -3.2, 1.1), (0, -3.2, 1.5), 'root')
m.bone('fx_ward', (0, -1.7, 1.4), (0, -1.7, 1.8), 'root')
put = lambda g: g.rot(90 - FACE).move(0, 0, Z)                                 # built lying flat, its face up; then stood up
N = 26

# ---- the crust: short pastry, fluted, baked dark at the rim, with butter layers and crumbs
prof = [(0, -.02), (.40, -.02), (.78, 0), (.84, .05), (.93, .20), (1.06, .36), (1.16, .43), (1.20, .48), (1.17, .53), (1.08, .53), (1.02, .47), (.985, .38), (.97, .30)]
cr = lathe(spline(prof, 2), N * 5, sharp=180)
a, r = np.arctan2(cr.v[:, 1], cr.v[:, 0]), np.hypot(cr.v[:, 0], cr.v[:, 1])
fl_ = np.abs(np.cos(N / 2 * a)) ** .7
cr.v[:, :2] *= (1 + (.075 * fl_ - .040) * smoothstep(r, .74, 1.08))[:, None]
cr.v[:, 2] += (.05 * fl_ - .02) * smoothstep(r, 1.02, 1.14)
cr.p0 = cr.v.copy()


def pastry(t):
    q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    k = np.abs(np.cos(N / 2 * a))
    t.paint(t.ramp(t.z, [(-.02, '#a8642a'), (.2, '#cf8f45'), (.42, '#e6b264'), (.55, '#c07a34')]))
    t.paint('#8a4818', smoothstep(t.noise(.24, 6, 3), .1, .9) * .55)
    t.shade(.55, smoothstep(k, .40, .02) * t.soft(q - .80, .03), '#6a2c10').light(.30, smoothstep(k, .75, 1) * t.soft(q - .84, .03), '#ffe6b0')
    e = t.edge(t.z, .47, .030, .012, .12) * t.soft(q - 1.02, .02)
    t.paint('#7a3a14', e * .75)
    c, rim, kk = t.cells(.060, 5, jitter=.95)
    t.shade(.16, kk * .7, '#6a2c10').raise_(.004, kk).shade(.16, smoothstep(rim, .10, 0), '#6a2c10').raise_(-.003, smoothstep(rim, .12, 0))
    p, _ = t.spots(.16, .015, 8, vary=.6, jitter=.95)
    t.shade(.5, p * t.soft(.05 - t.z, .02), '#4a1c0a').raise_(-.008, p * t.soft(.05 - t.z, .02))      # pricked with a fork below
    w = t.soft(q - .52, .006) * t.soft(.60 - q, .006) * t.soft(.03 - t.z, .02)
    t.paint('#8a4a1c', w * .7).shade(.5, t.hollow, '#5a2410')


m.add(put(dough(cr, pastry)), 'disc')


# ---- the glaze: a rose window
def petal_(q, a, n, r0, r1, turn=0., sharp=1.3):
    """Distance inside a ring of n pointed petals between r0 and r1, and the number of the petal."""
    k = (a / (2 * np.pi) * n + turn) % n
    i = np.floor(k)
    w = np.abs(k - i - .5) * 2
    u = (q - r0) / (r1 - r0)
    half = np.pi / n * np.maximum(np.sin(np.clip(u, 0, 1) ** .75 * np.pi), 0) ** .62
    d = np.minimum((half - w * np.pi / n) * q, np.minimum(u, 1 - u) * (r1 - r0) * 1.0)
    return d, i.astype(int)


def rose(t):
    q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    t.paint('#2a0c0a')

    def pane(d, dark, bright, wide, lead=.012):
        t.paint(t.ramp(np.clip(d / wide, 0, 1), [(0, dark), (1, bright)]), t.soft(d - lead, .004))
    # behind the petals: small amber panes
    k = (a / (2 * np.pi) * 32) % 1
    j = np.minimum(np.abs(k - .5) * -2 * q * np.pi / 32 + q * np.pi / 32, np.minimum(np.abs(q - .30), np.minimum(np.abs(q - .64), np.minimum(np.abs(q - .82), np.abs(q - .985)))))
    pane(j, '#8a3208', '#ffb03a', .05)
    d, i = petal_(q, a, 16, .56, .97)
    for c, (dk, br) in enumerate((('#5a0420', '#f0284e'), ('#3a0a4a', '#a050d0'))):
        t.paint('#2a0c0a', t.soft(d + .012, .004) * (i % 2 == c))
        pane(np.where(i % 2 == c, d, -1), dk, br, .055)
    d, i = petal_(q, a, 8, .20, .70, .5)
    t.paint('#2a0c0a', t.soft(d + .014, .004))
    pane(d, '#8a3008', '#ffd268', .085)
    d2, _ = petal_(q, a, 8, .30, .56, .5)
    t.paint('#2a0c0a', t.soft(d2 + .010, .004))
    pane(d2, '#6a0620', '#ff5a6c', .05, .004)
    citrus(t, t.x, t.y, .225, 10, '#ffb82e', '#f07a10', '#fff0b8', '#c85a0c')
    t.light(.25, t.soft(.05 - np.abs(q - .75 + .06 * np.sin(a * 3)), .04) * smoothstep(np.cos(a - 2.2), .2, .9), '#ffffff')


top = lathe([(0, .435), (.3, .43), (.6, .415), (.85, .385), (.99, .36)], 56, 2, sharp=180)
top.p0 = top.v.copy()
m.add(put(top.paint('#ffffff').use('glow:#ffb040').surface('smooth').brush(rose)), 'disc')
RB = .775                                                                   # the whole floor of the tart is a second window: it is what its own player looks at
back = lathe([(0, -.075), (.30, -.072), (.55, -.062), (.72, -.040), (RB, -.012), (RB - .02, .010), (0, -.010)], 64, 2, sharp=180)
back.p0 = back.v.copy()


def small(t):
    """The rose of the front, simpler and larger: eight strawberry petals, eight of plum between them, amber behind, an orange in the middle."""
    q, a = np.hypot(t.x, t.y), np.arctan2(t.y, t.x)
    t.paint('#2a0c0a')

    def pane(d, dark, bright, wide, lead=.012):
        t.paint(t.ramp(np.clip(d / wide, 0, 1), [(0, dark), (1, bright)]), t.soft(d - lead, .004))
    k = (a / (2 * np.pi) * 16) % 1
    j = np.minimum(q * np.pi / 16 - np.abs(k - .5) * 2 * q * np.pi / 16, np.minimum(np.abs(q - .20), RB - .035 - q))
    pane(j, '#8a3208', '#ffb03a', .06)
    for turn, r0, r1, dk, br in ((0., .34, .73, '#3a0a4a', '#9040c8'), (.5, .17, .70, '#5a0420', '#e0203e')):
        d, i = petal_(q, a, 8, r0, r1, turn)
        t.paint('#2a0c0a', t.soft(d + .014, .004)); pane(d, dk, br, .075)
    d, i = petal_(q, a, 8, .27, .56, .5)
    t.paint('#2a0c0a', t.soft(d + .010, .004)); pane(d, '#8a3008', '#ff9a30', .06, .004)
    citrus(t, t.x, t.y, .185, 10, '#ffb82e', '#f07a10', '#fff0b8', '#c85a0c')
    t.paint('#e6b264', t.soft(q - RB + .030, .004))                         # a lip of pastry holds it


m.add(put(back.paint('#ffffff').use('glow:#ffb040').surface('smooth').brush(small)), 'disc')      # and a second one shines through its floor

# ---- and round the wall one tall pane of strawberry or plum glass in every flute: a row of lit windows, seen whole from behind
qr, qz = spline(np.array(prof), 6).T; lo_, hi_ = 3 * 6 + 1, 5 * 6 + 3       # the part of the profile between floor and rim


def wall_(a, s):
    """A point of the fluted wall at the angle a, s 0..1 up the wall, a hair outside the pastry."""
    u = lo_ + s * (hi_ - lo_); r = np.interp(u, np.arange(len(qr)), qr); z = np.interp(u, np.arange(len(qz)), qz)
    k = np.abs(np.cos(N / 2 * a)) ** .7
    r2 = r * (1 + (.075 * k - .040) * smoothstep(r, .74, 1.08)); z2 = z + (.05 * k - .02) * smoothstep(r, 1.02, 1.14)
    return A(r2 * math.cos(a), r2 * math.sin(a), z2) + A(.80 * math.cos(a), .80 * math.sin(a), -.60) * .026


A = lambda *x: np.array(x, float)
for c_, (dk, br) in enumerate((('#5a0420', '#f0284e'), ('#3a0a4a', '#a050d0'))):
    vs, fs, ps = [], [], []
    for i in range(c_, N, 2):
        o = len(vs)
        for y in np.linspace(0, 1, 13):
            half = .106 * (min(1, y / .10) ** .5) * (1 if y < .55 else max(1 - ((y - .55) / .45) ** 2.0, 0) ** .75) * (.80 + .25 * y)
            for x in np.linspace(-1, 1, 7):
                vs.append(wall_(2 * np.pi * i / N + x * half, y)); ps.append((x * half, 0, y * .42))
        fs += [(o + j * 7 + k, o + j * 7 + k + 1, o + (j + 1) * 7 + k + 1, o + (j + 1) * 7 + k) for j in range(12) for k in range(6)]
    g = Geo(np.array(vs), fs, sharp=180); g.p0 = np.array(ps)

    def lancet_(t, dk=dk, br=br):
        y = np.clip(t.z / .42, 0, 1); h = .106 * np.minimum(1, y / .10) ** .5 * np.where(y < .55, 1, np.maximum(1 - (np.clip(y - .55, 0, 1) / .45) ** 2, 0) ** .75) * (.80 + .25 * y)
        e = np.minimum(h - np.abs(t.x), np.minimum(t.z, .42 - t.z))
        t.paint('#2a0c0a').paint(t.ramp(np.clip(e / .06, 0, 1), [(0, dk), (1, br)]), t.soft(e - .014, .004))
    m.add(put(g.paint('#ffffff').use('glow:#ffb040').surface('smooth').brush(lancet_)), 'disc')

# ---- real fruit on the leads: halves of strawberry, blueberries, all under one glaze
sb, bl = [], []
for i in range(8):
    b = 45 * i
    q = ball((.165, .105, .085), 14, 9)
    q.v[:, 1] *= 1 + 1.6 * q.v[:, 0]
    q.p0 = q.v.copy()
    sb.append(q.rot(0, 0, b + 180).move(.60 * math.cos(math.radians(b)), .60 * math.sin(math.radians(b)), .425))
    for e in (-1, 1):
        c = b + 22.5 + e * 6.5
        q = ball(.066, 12, 8)
        q.p0 = q.v.copy()
        bl.append(q.rot(-22 * math.sin(math.radians(c)), 22 * math.cos(math.radians(c)), 0).move(.885 * math.cos(math.radians(c)), .885 * math.sin(math.radians(c)), .425))


def straw(t):
    t.paint(t.ramp(t.z, [(-.03, '#6a061c'), (.03, '#c8142e'), (.085, '#ff5a5e')]))
    s, _ = t.spots(.050, .0075, 2, vary=.2, jitter=.4)
    o, _ = t.spots(.050, .013, 2, vary=.2, jitter=.4)
    t.shade(.5, o, '#6a061c').raise_(-.006, o).paint('#ffd98a', s).light(.7, t.soft(.024 - np.hypot(t.x + .05, (t.y + .035)), .010) * t.soft(t.z, .01), '#ffffff')


def blue(t):
    t.paint(t.ramp(t.z, [(-.05, '#14103a'), (.02, '#2c2c74'), (.066, '#7a80c8')])).light(.25, smoothstep(t.noise(.05, 2, 2), 0, .7), '#c8d0ff')
    a, q = np.arctan2(t.y, t.x), np.hypot(t.x, t.y)
    s = t.soft(.021 * (1 + .35 * np.cos(a * 5)) - q, .003) * t.soft(t.z, .01)
    t.paint('#100a30', s).raise_(-.006, s)


m.add(put(icing(join(sb), straw)), 'disc')
m.add(put(icing(join(bl), blue)), 'disc')

m.bone('pool', (0, 0, 0), (0, 0, .2), 'root')
# ---- below: a pool of boiling caramel, the light
po = np.array([(q * math.cos(b), q * math.sin(b)) for b, q in ((b, .78 + .07 * math.sin(b * 3 + 1) + .045 * math.sin(b * 5)) for b in np.linspace(0, 2 * np.pi, 48, endpoint=False))])
pool = drape([(0, .055), (.40, .055), (.70, .045), (.80, .02), (.84, .0)], .80, 48, 8, .03, 4, po)
m.add(icing(pool, lambda t: (t.paint(t.ramp(np.hypot(t.x, t.y), [(.2, '#ffb43c'), (.5, '#c85a10'), (.85, '#5a1c08')])), t.light(.4, t.band(t.z, .05, .025, .015), '#ffe0a0'))), 'pool')
gl = lathe([(0, .098), (.30, .096), (.46, .088), (.47, .07), (0, .06)], 32)
m.add(gl.paint('#ffa22e').tint('#fff0b0', smoothstep(-np.hypot(gl.v[:, 0], gl.v[:, 1]), -.42, -.05)).use('glow:#ffb040'), 'pool')
bb = [ball(r_, 12, 7).move(x, y, .085) for x, y, r_ in ((.22, -.30, .055), (-.30, -.14, .075), (.08, .32, .045), (-.12, -.40, .035), (.40, .12, .04))]
m.add(join(bb).paint('#ffc860').use('glow:#ffb040'), 'pool')

# ---- effects
burst(m, 'fx_burst', (0, -3.2, 1.1), 18, 1.25, .085, ('#ffb84a', '#f0486a', '#cf8f45', CREAM))
doily(m, 'fx_ward', (0, -1.7, 1.4), 1.6, '#ffcf9a', n=18)

# ---- moves
turn = lambda d: {'disc': dict(rot=tuple(math.degrees(x) for x in Quaternion(Vector((0, -math.cos(math.radians(FACE)), math.sin(math.radians(FACE)))), math.radians(d)).to_euler('XYZ')))}
m.stance({'hips': dict(rot=(0, 0, 14))})
pose = lambda y, z, x, d=0, s=0: {'hips': dict(loc=(0, y, z), rot=(x, 0, s)), **turn(d)}
m.clip('idle', 120, {30: {'hips': dict(loc=(0, 0, .05), rot=(2, 0, 2)), **turn(6)}, 60: {'hips': dict(loc=(0, 0, 0), rot=(-1, 0, 0)), **turn(0)}, 90: {'hips': dict(loc=(0, 0, -.04), rot=(-2, 0, -2)), **turn(-6)}}, loop=True)
pose_ = lambda y, z, x, d=0, s=0, p=1.: {**pose(0, z, x, d, s), 'root': dict(loc=(0, y, 0)), 'pool': dict(scale=(p, 1, p))}      # its caramel comes along under it
# It leans back until the whole window shows, tips over onto him, falls on its face after the blow, bounces once, and the caramel runs out under it.
B_ = {'fx_burst': dict(loc=(0, 1.8, 0))}
m.clip('attack', 72,
       {26: B_, 38: B_, 48: B_, 9: pose_(.34, .16, -34, -50, -6), 14: pose_(.46, .30, -46, -90, -8), 17: pose_(.42, .34, -44, -96, -9), 22: pose_(-.75, .30, 6, -40, -14), 27: {**pose_(-1.75, -.02, 42, 40, -14), **B_}, 31: pose_(-1.98, -.46, 72, 62, -12, 1.35), 35: pose_(-1.94, -.18, 58, 74, -10, 1.62), 39: {**pose_(-1.92, -.45, 70, 82, -8, 1.72), **B_},
        44: pose_(-1.80, -.36, 62, 84, -8, 1.60), 54: pose_(-.80, .12, 14, 50, -4, 1.2), 63: pose_(-.10, .05, -4, 10, 0, 1.)},
       fx=[dict(bone='fx_burst', start=27, peak=38, hold=39, end=48)], hit=27)
m.clip('defend', 60, {9: pose(-.35, -.05, 28, 0, -14), 22: pose(-.15, -.05, 24, 40, -14), 42: pose(-.32, -.05, 28, 60, -14)}, fx=[dict(bone='fx_ward', start=5, peak=12, hold=43, end=52)], guard=(9, 45))
m.clip('summon', 72, {0: pose(0, -1.30, -56, -170), 10: pose(0, -1.26, -56, -150), 28: pose(0, .25, -50, -80), 42: pose(0, .18, 10, -20), 54: pose(0, -.04, -3, 0)})
shrink(m, .92)

if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=0, yaw=18, pitch=12, zoom=1.0, fov=40))
