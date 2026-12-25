"""Dawn of the Fallen: a round gate of ivory and gold comes up out of the floor like the rising sun, with a crown of rays on its upper edge. Its two dark leaves swing open, morning light stands in the doorway
and falls out over the floor; at 0.55 s the monster is there. The gate steps back, shuts and goes down. Opening 3.4 wide, 3.4 high. Front is +z in the file.
    /opt/blender-venv/bin/python blender/props/deed_revive.py     -> assets/props/deed_revive.glb, deed_revive_sheet.webp"""
from kit_myth import *

m = prop('deed_revive', 9000)
RI, RO, CZ = 1.72, 2.10, 1.76                                              # opening, outer edge, middle of the ring
m.bone('gate', (0, 0, 0), (0, 0, .5), 'root') if 'root' in m.bones else (m.bone('root', (0, 0, 0), (0, 0, .3)), m.bone('gate', (0, 0, 0), (0, 0, .5), 'root'))
C = A(0, 0, CZ)
m.bone('dawn', C + A(0, .10, 0), C + A(0, .10, .5), 'gate'); m.bone('rays', (0, -.10, .05), (0, -.10, .55), 'gate')
for q, n in SIDES: m.bone('leaf' + n, (q * 1.69, -.06, CZ), (q * 1.69, -.06, CZ + .5), 'gate')
MORN = [(0, '#fffdf0'), (.35, '#fff0bc'), (.68, '#ffc96a'), (1, '#f08a4a')]

# the ring: eight sides to its section, laid in blocks
sec = [(RI, -.20), (RI + .07, -.27), (RO - .10, -.27), (RO, -.18), (RO, .18), (RO - .10, .27), (RI + .07, .27), (RI, .20)]
nu = 72; an = np.linspace(0, 2 * pi, nu, endpoint=False)
rows = [np.stack([r * sin(an), np.full(nu, y), CZ + r * cos(an)], 1) for r, y in sec + sec[:1]]
V = np.vstack(rows[:-1]); k = len(sec); F = [(j * nu + i, j * nu + (i + 1) % nu, ((j + 1) % k) * nu + (i + 1) % nu, ((j + 1) % k) * nu + i) for j in range(k) for i in range(nu)]
g = Geo(V, F, sharp=35)
if np.array(g.normals())[nu * 2 + 0] @ A(0, -1, 0) < 0: g.f = [f[::-1] for f in g.f]


def stonework(t):
    x, z = t.wx, t.wz - CZ; r = np.hypot(x, z); a = np.arctan2(x, z)
    t.paint(t.ramp(t.wz / 4.0, [(0, '#b7a3c4'), (.35, '#e9ddde'), (.8, '#fbf6ee')]))
    face = np.abs(t.n[:, 1]) > .5
    ln = t.soft(.016 - np.abs(((a * 20 / (2 * pi) + .5) % 1) - .5) * 2 * pi / 20 * r) * (r > RI + .075) * (r < RO - .02)
    t.shade(.75, ln, '#5d5478'); t.light(.4, t.soft(.040 - np.abs(((a * 20 / (2 * pi) + .5) % 1) - .5) * 2 * pi / 20 * r, .02) * (1 - ln) * face, '#ffffff')
    gold(t, np.maximum(t.soft(RI + .080 - r), t.soft(.022 - np.abs(r - RO + .085)) * face), 0)
    t.paint('#fff0b8', t.soft(RI + .012 - r) * .85)


m.add(g.use('bone').paint(M2).surface('smooth').brush(stonework), 'gate')
# its foot: a broad dark step that grows out of the floor
st = lathe([(0, -.4), (2.02, -.4), (2.02, .07), (1.96, .12), (0, .12)], 40, 1, 40); st.v[:, 1] *= .34; st.p0 = st.v.copy()
m.add(st.use('bone').paint(NAVY1).surface('smooth').brush(lambda t: (t.paint(t.ramp(t.wz, [(-.1, NAVY0), (.12, NAVY2)])), gold(t, t.soft(.022 - np.abs(t.wz - .045)) * (t.n[:, 2] < .6), 0))), 'gate')
# the crown of rays: the gate is itself a sun
for i in range(11):
    a = math.radians(-100 + 20 * i); L = .66 if i % 2 else .42; w = .115 if i % 2 else .085; d = A(sin(a), 0, cos(a))
    g = plate([(-w, -.06), (w, -.06), (w * .78, L * .30), (0, L), (-w * .78, L * .30)], .10, .055, 2, 1, 30)
    m.add(g.aim(C + d * (RO + .015), d, A(0, -1, 0)).use('metal').paint(O2).surface('smooth').brush(lambda t, L=L: (t.paint(t.ramp(t.z / L, [(0, O0), (.35, O2), (1, '#fff0b8')])), t.light(.4, sst(t.x, -.006, .006), '#fff3c8'), t.shade(.35, sst(-t.x, -.006, .006), '#8a5008'))), 'gate')


# the leaves: night-blue metal; over both of them a sun comes up
def leafp(t):
    x, z = t.wx, t.wz; r = np.hypot(x, z - CZ); e = 1.685 - r
    t.paint(t.ramp(z / 3.5, [(0, NAVY0), (.5, NAVY1), (1, NAVY2)]))
    h = np.hypot(x, z - .92); a = np.arctan2(x, z - .92); hor = z > .92
    ray = t.soft((.115 - np.abs(((a / math.radians(24) + .5) % 1) - .5) * math.radians(24)) * h * np.clip(1.25 - h * .42, 0, 1) - .0) * (h > .70) * hor * (e > .20)
    gold(t, ray, 0)
    gold(t, t.soft(.50 - h) * hor, 0); t.paint('#fff0b8', t.soft(.36 - h) * hor); gold(t, t.soft(.030 - np.abs(z - .90)) * (e > .10), 0)
    for k_, zz in enumerate((.68, .46, .24)): gold(t, t.soft(.018 - np.abs(z - zz - .03 * np.sin(x * 9 + k_ * 2))) * (e > .14), 0)      # the sea it rises from
    gold(t, np.maximum(t.soft(.045 - np.abs(e - .085)), t.soft(.026 - np.abs(np.abs(x) - .035))), 0)


for q, n in SIDES:
    a = np.linspace(-pi / 2 + .02, pi / 2 - .02, 22); o = [(q * .012, CZ - 1.68)] + [(q * 1.68 * cos(v), CZ + 1.68 * sin(v)) for v in a] + [(q * .012, CZ + 1.68)]
    g = extrude(o, .13, .0); g.p0 = g.v.copy(); m.add(g.move(0, -.06, 0).use('metal').paint(NAVY1).surface('smooth').brush(leafp), 'leaf' + n)
    for y in (-.155, .035):                                                # a grip on either side
        c = A(q * .20, y, 1.98); th = np.linspace(0, 2 * pi, 15); m.add(tube(np.stack([c[0] + .10 * cos(th), np.full(15, y), c[2] + .13 * sin(th)], 1), .026, 6, 1, cap='none', sharp=180).use('metal').paint(O2), 'leaf' + n)

# ---------------------------------------------------------------- the light: a disc of morning in the doorway, and long rays over the floor
r_ = np.array([1e-3, .45, .95, 1.40, 1.66]); th = np.linspace(0, 2 * pi, 48, endpoint=False)
V = np.vstack([np.stack([r * sin(th), np.full(48, .10 - .16 * (1 - (r / 1.66) ** 2)), CZ + r * cos(th)], 1) for r in r_] + [np.stack([r * sin(th), np.full(48, .14 + .10 * (1 - (r / 1.66) ** 2)), CZ + r * cos(th)], 1) for r in r_[::-1]])
F = [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(9) for i in range(48)]
g = Geo(V, F, sharp=180)
if np.array(g.normals())[48 + 2] @ A(0, -1, 0) < 0: g.f = [f[::-1] for f in g.f]
m.add(g.use(LAMP).brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, (t.wz - CZ + .5) * .9) / 1.75, MORN))), 'dawn')
for i in range(7):
    a = math.radians(-54 + 18 * i); L = (3.3, 2.5)[i % 2]; w = (.34, .22)[i % 2]; d = A(sin(a), -cos(a), 0); s = A(cos(a), sin(a), 0); o = A(1.42 * sin(a) * 1.0, -.16, .035)
    P = [o - s * w * .55, o + s * w * .55, o + d * L * .30 + s * w, o + d * L, o + d * L * .30 - s * w]; V = np.array(P + [p + UP * .02 for p in [(P[0] + P[1]) / 2, o + d * L * .30, o + d * L * .92]])
    g = Geo(V, [(0, 1, 5), (1, 2, 6, 5), (2, 3, 7, 6), (3, 4, 6, 7), (4, 0, 5, 6)], sharp=180)
    if np.array(g.normals())[5][2] < 0: g.f = [f[::-1] for f in g.f]
    m.add(g.use(LAMP).brush(lambda t: t.paint(t.ramp(np.hypot(t.wx, t.wy) / 3.4, [(0, '#fff6d0'), (.45, '#ffdc8c'), (1, '#f7a04a')]))), 'rays')

# ---------------------------------------------------------------- one clip: 39 frames; at frame 17 (0.55 s) the monster stands in the light
H = .002


def ps(z=0., y=0., open_=0., dawn=1., rays=(H, H, H), tilt=0.):
    d = dawn if not np.isscalar(dawn) else (dawn, dawn, dawn)
    return {'gate': dict(loc=(0, y, z), rot=(tilt, 0, 0)), 'leaf.L': (0, 0, -open_ * -1), 'leaf.R': (0, 0, open_ * -1), 'dawn': dict(scale=d), 'rays': dict(scale=rays)}


DN = -4.75
K = {0: ps(DN), 5: ps(-1.5), 8: ps(.10), 10: ps(0, 0, 3), 13: ps(0, 0, 62, 1., (.9, .9, .35)), 16: ps(0, 0, 108, 1.02, (1., 1., .95)), 17: ps(0, 0, 113, 1.035, (1., 1., 1.04)), 19: ps(0, 0, 110, 1.0, (1., 1., 1.)),
     22: ps(0, .10, 108, .80, (.9, .9, .62)), 25: ps(0, .75, 92, .30, (.7, .7, .10)), 27: ps(0, 1.15, 60, H), 30: ps(.05, 1.30, 0, H), 31: ps(.05, 1.30, 0, H), 38: ps(DN, 1.30, 0, H), 39: ps(DN, 1.30, 0, H)}
m.stance({})
m.move('work', 39, K, hit=17)
if __name__ == '__main__':
    ship(m, 1024, [('work', 6), ('work', 13), ('work', 17), ('work', 29)], 260, '0,-.6,1.7', 1.0, 1.25)
