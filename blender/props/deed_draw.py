"""deed_draw, Vault of Ages. A round vault door of dark steel, ivory and gold comes up out of the floor; its wheel spins, the bolts slide back, it springs open on its hinge, and out of the light two blank
cards shoot up (0.55 s). Then it falls shut and is gone. Outer width 3.8.  Clip: work, 1.3 s."""
from deep import *
from forge import extrude

FPS = 60
WARM = '#ffdf9a'
p = Prop('deed_draw', 'Vault of Ages', fps=FPS)
p.bone('root', (0, 0, 0), (0, 0, .3))
p.bone('vault', (0, 0, 0), (0, 0, .3), 'root')
HY, HZ = 1.36, .20                                              # the hinge lies behind
p.bone('door', (0, HY, HZ), (0, HY - .5, HZ), 'vault')
p.bone('wheel', (0, 0, .36), (0, 0, .8), 'door')
p.bone('locks', (0, 0, .16), (0, .3, .16), 'door')
p.bone('rays', (0, 0, .05), (0, 0, .5), 'vault')
for k in (0, 1):
    p.bone(f'card{k}', (0, 0, .1), (0, 0, .6), 'vault')

GOLD = [(-1, '#5a3208'), (-.2, '#9a6418'), (.35, '#d8a648'), (.75, '#f4d288'), (1, '#fff2cc')]
IVORY = [(-1, '#7a6a58'), (-.2, '#b8a88e'), (.4, '#e6dcc6'), (1, '#fffaf0')]
STEEL = [(-1, '#0a0d16'), (-.3, '#151b28'), (.3, '#263142'), (.75, '#3c4b62'), (1, '#6c809c')]
gold = lambda t: t.paint(t.ramp(t.n[:, 2] + .25 * t.noise(.12, 4, 2, on='w'), GOLD)).shade(.4, t.hollow, '#2a1404')
ivory = lambda t: t.paint(t.ramp(t.n[:, 2], IVORY)).shade(.4, t.hollow, '#4a3828')


def steel(t):
    t.paint(t.ramp(t.n[:, 2], STEEL)).shade(.35, np.clip(t.noise(.20, 3, 3, on='w'), 0, 1), '#070a12').light(.18, np.clip(t.noise(.08, 8, 2, on='w'), 0, 1) * np.clip(t.n[:, 2], 0, 1), '#9fb4d0').shade(.5, t.hollow, '#04060c')


def line(t, d, w, c='#d8a648'):
    """A gold inlay in a dark groove."""
    t.paint('#05070d', t.soft(w * 1.7 - np.abs(d))).raise_(-.008, t.soft(w * 1.7 - np.abs(d))); t.paint(c, t.soft(w - np.abs(d))).raise_(.006, t.soft(w - np.abs(d)))


metal = lambda g, fn: g.use('metal').surface('smooth').paint('#263142').brush(fn)


# ---- the frame in the floor
def frame(t):
    steel(t); r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wy, t.wx)
    k = np.abs((a / (2 * np.pi / 24)) % 1 - .5) * 2 * np.pi / 24 * r                      # four and twenty hours, every sixth one ivory
    hour = np.round(a / (2 * np.pi / 24) - .5) % 6 == 0
    t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(np.where(hour, .050, .018) - k) * t.soft(.085 - np.abs(r - 1.66))).raise_(.010, t.soft(np.where(hour, .050, .018) - k) * t.soft(.085 - np.abs(r - 1.66)))
    line(t, r - 1.54, .014); line(t, r - 1.78, .014)
    t.light(.7, smoothstep(-r, -1.42, -1.31), WARM)


p.add(metal(lathe([(1.31, -.16), (1.31, .10), (1.36, .21), (1.48, .26), (1.72, .24), (1.86, .13), (1.92, -.02), (1.92, -.16)], 48, 1, sharp=180), frame), 'vault')
for q in (1, -1):                                               # the hinge: two heavy lugs and a pin
    p.add(metal(tube([(q * .34, HY + .30, .10), (q * .34, HY + .10, .30), (q * .34, HY - .08, .27)], [(.12, .13), (.13, .15), (.10, .10)], 8, 1, sharp=180), steel), 'vault')
p.add(tube([(-.56, HY, HZ + .05), (.56, HY, HZ + .05)], .075, 12, 1, cap='flat').use('metal').surface('smooth').paint('#d8a648').brush(gold), 'vault')


def well(t):
    r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wy, t.wx)
    t.paint(t.ramp(r, [(0, '#ffffff'), (.45, '#fff3cf'), (.85, '#ffcf6a'), (1.15, '#d98a24'), (1.31, '#6a3608')]))
    t.light(.5, smoothstep(np.cos(a * 12 + 3 * r), .5, 1) * smoothstep(r, .3, .9), '#ffffff')


p.add(lathe([(1.31, .05), (1.0, .035), (.6, .03), (.25, .03), (0, .03)], 32, 1, sharp=180).paint('#ffcf6a').use('glow:' + WARM).brush(well), 'vault')

# ---- the door
DT = [(0, .30), (.30, .30), (.36, .26), (.92, .26), (.97, .29), (1.17, .29), (1.27, .22), (1.27, .09), (1.18, .05), (.98, .05), (.92, .08), (0, .08)]


def leaf(t):
    steel(t); r, a = np.hypot(t.wx, t.wy), np.arctan2(t.wy, t.wx); up = smoothstep(t.n[:, 2], .3, .6); dn = smoothstep(-t.n[:, 2], .3, .6)
    ray = np.abs((a / (2 * np.pi / 16) + .5) % 1 - .5) * 2 * np.pi / 16 * r; long_ = np.round(a / (2 * np.pi / 16)) % 2 == 0
    tip = np.where(long_, .86, .70); w = .070 * np.clip((tip - r) / (tip - .36), 0, 1)
    sun = t.soft(w - ray) * t.soft(r - .40) * up                                          # a sun of sixteen ivory rays laid into the steel
    t.paint('#05070d', t.soft(w + .014 - ray) * t.soft(r - .385) * t.soft(tip + .02 - r) * up).paint(t.ramp(t.n[:, 2], IVORY), sun).raise_(.010, sun)
    ring_ = t.soft(.10 - np.abs(r - 1.07)) * up; t.paint(t.ramp(t.n[:, 2] + .2 * t.noise(.1, 5, 2, on='w'), GOLD), ring_)
    k = np.abs((a / (2 * np.pi / 32)) % 1 - .5) * 2 * np.pi / 32 * r; t.paint('#3a2208', ring_ * t.soft(.016 - k) * t.soft(.07 - np.abs(r - 1.07))).raise_(-.010, ring_ * t.soft(.016 - k))
    # inside: gold cogs in dark steel, lit from the well
    for cx, cy, R, n in ((0, 0, .34, 14), (.62, .10, .24, 10), (-.46, .44, .26, 11), (-.30, -.58, .28, 12), (.40, -.52, .18, 8)):
        q, b = np.hypot(t.wx - cx, t.wy - cy), np.arctan2(t.wy - cy, t.wx - cx); edge = R + .030 * np.sign(np.cos(b * n)); g_ = t.soft(edge - q) * dn
        t.paint('#05070d', t.soft(edge + .02 - q) * dn).paint(t.ramp(q / R, [(0, '#5a3208'), (.3, '#d8a648'), (.7, '#a87020'), (1, '#ffe2a0')]), g_).raise_(.012, g_).paint('#0a0d16', t.soft(R * .30 - q) * dn).paint('#fff3cf', t.soft(R * .16 - q) * dn)
    t.light(.35, dn, WARM); t.paint(t.ramp(t.n[:, 2], IVORY), t.soft(.055 - np.abs(r - 1.10)) * dn)


p.add(metal(lathe(DT, 40, 1, sharp=180), leaf), 'door')
p.add(metal(tube([(0, HY + .02, HZ + .03), (0, HY - .14, .27), (0, HY - .34, .27)], [(.18, .09), (.20, .09), (.17, .06)], 8, 1, sharp=180), steel), 'door')
for i in range(8):                                              # eight bolts that reach into the frame
    a = 2 * math.pi * (i + .5) / 8; d = A(math.cos(a), math.sin(a), 0)
    p.add(tube([d * 1.12 + A(0, 0, .16), d * 1.34 + A(0, 0, .16), d * 1.40 + A(0, 0, .16)], [.070, .070, .045], 6, 1, cap='flat', sharp=180).use('bone').surface('smooth').paint('#e6dcc6').brush(ivory), 'locks')
# ---- the hand wheel
WZ = .47
p.add(ring(.56, .066, 28, 6, sharp=180).move(0, 0, WZ).use('metal').surface('smooth').paint('#d8a648').brush(gold), 'wheel')
for i in range(5):
    a = 2 * math.pi * i / 5 + math.pi / 2; d = A(math.cos(a), math.sin(a), 0)
    p.add(tube([d * .06 + A(0, 0, WZ - .02), d * .55 + A(0, 0, WZ)], [.060, .048], 6, 1, cap='none', sharp=180).use('metal').surface('smooth').paint('#d8a648').brush(gold), 'wheel')
p.add(lathe([(.20, .27), (.19, .44), (.15, .53), (.07, .57), (0, .575)], 14, 1, sharp=180).use('bone').surface('smooth').paint('#e6dcc6').brush(ivory), 'wheel')

# ---- the light that stands in the opening, and the two cards
for i in range(9):
    a = 2 * math.pi * i / 9 + .2; d = A(math.cos(a), math.sin(a), 0); h = 1.5 + .5 * math.sin(i * 2.4)
    p.add(tube([d * .72 + A(0, 0, .04), d * .86 + A(0, 0, h * .45), d * 1.02 + A(0, 0, h)], [(.11, .035), (.075, .026), (0, 0)], 6, 2, sharp=180).paint('#fff3cf').use('glow:' + WARM).brush(lambda t: t.paint(t.ramp(t.wz, [(0, '#ffffff'), (.7, '#ffe6a8'), (1.7, '#ffb84a')]))), 'rays')
CW, CH, r_ = .56, .80, .10


def card(t):
    x, z = np.abs(t.wx), np.abs(t.wz - .1); e = np.minimum(CW - x, CH - z); d = np.hypot(np.maximum(x - CW + r_, 0), np.maximum(z - CH + r_, 0)); e = np.where((x > CW - r_) & (z > CH - r_), r_ - d, e)
    t.paint(t.ramp(np.hypot(x / CW, z / CH), [(0, '#ffffff'), (.6, '#fff6dc'), (1.2, '#ffd98a')])).paint('#b8761c', t.soft(.075 - e)).paint('#ffe9b0', t.soft(.030 - np.abs(e - .040))).paint('#c98a2a', t.soft(.010 - np.abs(e - .115)))
    q = np.abs(np.abs(x) + z * .80 - .20); t.paint('#e8b04a', t.soft(.012 - q))         # an empty lozenge, no sign


O = []
for k_, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
    for a in np.radians((0, 30, 60, 90)):
        b = a + k_ * math.pi / 2; O.append((sx * (CW - r_) + r_ * math.cos(b), sy * (CH - r_) + r_ * math.sin(b)))
for k in (0, 1):
    p.add(extrude(O, .05, 0, 1, sharp=180).move(0, 0, .1).paint('#fff6dc').use('glow:#fff0c8').brush(card), f'card{k}')

# ---- the clip
L, HIT = 78, 33
K = {}
for f in range(L + 1):
    z = key(f, (0, -.75), (9, .05), (13, 0), (62, 0), (75, -.85), (L, -.9)); s = key(f, (0, .55), (9, 1.02), (13, 1), (64, 1), (76, .6), (L, .6))
    op = key(f, (0, 0), (21, 0), (24, 6), (31, 124), (35, 113), (40, 116), (50, 116), (58, 0), (60, 4), (62, 0), (L, 0))
    turn = key(f, (0, 0), (8, 0), (20, 330), (24, 345), (56, 345), (68, 200), (L, 180))
    lock = key(f, (0, 1), (15, 1), (21, .86), (57, .86), (62, 1), (L, 1))
    ray = key(f, (0, 0), (24, 0), (32, 1.12), (37, 1), (48, .92), (56, .02), (L, 0))
    pose = {'vault': dict(loc=(0, 0, z), scale=max(s, 1e-4) if 0 < f < L - 1 else 1e-4), 'door': (-op, 0, 0), 'wheel': (0, 0, -turn), 'locks': dict(scale=(lock, lock, lock)), 'rays': dict(scale=max(ray, 1e-4), rot=(0, 0, f * .8))}
    for k in (0, 1):
        g, x = f - k * 1.5, -1 if k == 0 else 1
        up = key(g, (0, 0), (25, .0), (HIT, 1.95), (42, 2.65), (54, 3.0), (64, 4.6), (L, 5.0)); side = key(g, (0, 0), (26, .06), (HIT, .50), (44, .80), (56, .84), (L, .84)); sc = key(g, (0, 0), (24, 0), (HIT, 1), (54, 1), (64, .02), (L, 0))
        pose[f'card{k}'] = dict(loc=(x * side, -.15 * min(up, 1), up), scale=max(sc, 1e-4), rot=(-key(g, (0, 0), (HIT, 9), (L, 6)), x * key(g, (0, 0), (HIT, 12), (54, 7), (L, 7)), x * key(g, (0, 0), (24, -110), (HIT, -6), (44, 0), (L, 0))))
    K[f] = pose
p.clip('work', L, K, hit=HIT)

if __name__ == '__main__':
    p.done(1024, [('work', .20), ('work', .45), ('work', .55), ('work', .98)], (260, 260 / 420), (0, 0, 1.1), .92, box=1.9)
