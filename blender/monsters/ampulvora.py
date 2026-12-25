"""Ampulvora, the Bottle: a great clear Klein bottle with a dragon as the shadow inside. Inside and outside are one: to strike, he runs up the neck, round
the handle, down through the bottle and out of its foot.

The glass is painted, not see-through: only the far half of the wall is drawn (its faces look inwards), deep violet, and round it stands a second, slightly larger
shell in light, of which only the rim is seen. So nothing has to be sorted, and it costs a phone no more than any other body."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'decks'))
from topology import *
import battle

m = Topo('ampulvora', 'Ampulvora, Bottled Dragon', attribute='DARK', level=7, atk=2600, defense=2800, range='ranged',
         lore='The bottle swallowed him whole. He does not mind: it has no inside, so he was never locked in.')

C, K = np.array((0, 0, 1.2)), .74
WALL, RIM = '#241a5c', '#b9fff0'

# ---------------------------------------------------------------- the bottle: belly, neck, handle, and down through itself to its own foot
line = spline(np.array([(0, 0, 0), (0, 0, .5), (0, 0, 1.2), (0, 0, 1.9), (.02, 0, 2.55), (.20, 0, 3.15), (.72, 0, 3.52), (1.26, 0, 3.20), (1.36, 0, 2.55), (1.02, 0, 1.95), (.52, 0, 1.50),
                        (.16, 0, 1.05), (0, 0, .55), (0, 0, 0)]), 40)
way = Way(None, line, None, up=(0, 1, 0), smooth=80)
L = way.L
z = way.P[:, 2]
top = float(way.s[np.argmax(z)])
tab = np.array([(0, .62), (.25, .84), (.6, 1.10), (1.05, 1.20), (1.5, 1.08), (1.95, .74), (2.35, .43), (2.8, .28), (top + .3, .235), (L - 1.6, .215), (L - .75, .22), (L - .35, .31), (L - .12, .48), (L, .62)])
fine = np.linspace(0, L, 2000)
soft = np.interp(fine, tab[:, 0], tab[:, 1])
for _ in range(3):
    soft = np.convolve(np.pad(soft, 40, mode='reflect', reflect_type='odd'), np.ones(81) / 81, 'valid')
rad = lambda s: np.interp(s, fine, soft)

m.bone('body', C, C + (0, 0, .3), 'root')


def inwards(g):
    g.f = [q[::-1] for q in g.f]
    return g


def wall(t):
    s, v = t.z, np.arctan2(t.x, t.y)
    r = np.maximum(rad(np.clip(s, 0, L)), .05)
    t.paint(t.ramp(t.wz, [(0, '#1a4650'), (.30, '#170f3a'), (1.2, '#110926'), (2.4, '#150b2e'), (3.6, '#21144a')]))
    lines, *_ = net(t, s, v, .34, TAU / 12, .016, 1., r)
    t.paint('#33246c', lines * .5)
    for a in (.5, 2.6, 4.7):                                    # long soft reflections, one for every side it is seen from
        d = np.abs(wrap(v - a)) * r
        t.light(.13, np.exp(-(d / .09) ** 2) * smoothstep(s, .3, .9), '#a99bff')


m.add(inwards(sweep(way, rad, 0, L, 102, 30)).use('glow:' + WALL).brush(wall), 'body')
m.add(inwards(sweep(way, lambda s: rad(s) + .026, 0, L, 102, 30)).use('glow:' + RIM).brush(
    lambda t: t.paint(t.ramp(t.wz, [(0, '#35d9a8'), (.8, '#6fa6e6'), (2.4, '#8a7ae0'), (3.6, '#9fd8e6')]))), 'body')


def streak(a0, s0, s1, wide, alpha):
    """A highlight on the near side of the glass."""
    u, v = np.linspace(0, 1, 18), np.linspace(-1, 1, 5)

    def f(U, V):
        s = s0 + (s1 - s0) * U.ravel()
        P, F = way.at(s)
        a = a0 + V.ravel() * wide * np.sin(PI * U.ravel()) ** .45 / rad(s)
        return (P + (F[:, :, 0] * np.sin(a)[:, None] + F[:, :, 2] * np.cos(a)[:, None]) * (rad(s) + .012)[:, None]).reshape(*U.shape, 3)
    g = sheet(f, u, v).use('fx:#f2fffb').paint('#f2fffb', 1.)
    U, V = np.meshgrid(u, v, indexing='ij')
    g.col[:, 3] = (alpha * (1 - V ** 2) * np.sin(PI * U) ** .9).ravel()
    m.add(g, 'body')


for a in (.65, 2.2, 3.75, 5.3):
    streak(a, .75, 1.75, .075, .26)
    streak(a + .30, .95, 1.45, .030, .20)
streak(PI / 2, 2.7, 4.6, .028, .3), streak(-PI / 2, 2.7, 4.6, .028, .3)

th = np.linspace(0, TAU, 65)
s = way.s                                                       # light where the neck goes through the wall, and round the foot
belly = lambda zz: np.interp(zz, z[s < 2.6], rad(s[s < 2.6]))
b = s > top
k = np.argmin(np.abs(np.hypot(way.P[b][:, 0], way.P[b][:, 1]) - belly(way.P[b][:, 2])) + 9 * (way.P[b][:, 2] > 2.4) + 9 * (way.P[b][:, 2] < 1.3))
p, f = way.at(s[b][k])
R = float(rad(s[b][k])) * 1.14
m.add(tube(p + R * (np.outer(np.cos(th), f[:, 0]) + np.outer(np.sin(th), f[:, 2])), .030, 8, 1, cap='none').use('glow:' + MINT).paint(MINT), 'body')
m.add(tube(np.stack([.63 * np.cos(th), .63 * np.sin(th), .075 + 0 * th], 1), .024, 8, 1, cap='none').use('glow:' + MINT).paint(MINT), 'body')
m.add(tube(np.stack([.63 * np.cos(th), .63 * np.sin(th), .035 + 0 * th], 1), .045, 10, 1, cap='none').use('bone').surface('smooth').paint(VIOLET), 'body')      # the foot

# ---------------------------------------------------------------- the dragon inside, wound round the neck that comes back; ahead of him lies the way out
q = np.linspace(0, 1, 260)
ang = -PI / 2 + .02 + TAU * 2.1 * q
Rc = .74 - .10 * q + .05 * np.sin(PI * q)
coil = np.stack([Rc * np.cos(ang), Rc * np.sin(ang), 1.52 - 1.25 * q ** .9], 1)
d = unit((-1, -.30, .04))
P0 = coil[0]
up_ = line[(np.cumsum(np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1)]) > 2.75)]
turn_in = spline(np.array([P0, P0 + d * .30, P0 + (-.56, .06, .10), P0 + (-.52, .46, .30), (-.10, -.10, 2.25), up_[0]]), 24)
OUT = 4.2
ahead = np.vstack([turn_in[:-1], up_, np.stack([(0, 0, -x) for x in np.linspace(.05, OUT, 40)])])[::-1]
run = Way(ahead, coil, None, smooth=120)
LR = run.L
EXIT = -float(run.s[0]) - OUT                                   # metres from where his head rests to the foot of the bottle
i = int(np.argmin(np.abs(run.s + EXIT + 1)))                    # when he comes out his crown shall be on top
g_ = math.atan2(np.dot(np.cross(run.N[i], (0, -1., 0)), run.T[i]), -run.N[i][1])
h_ = (1 - smoothstep(run.s, -EXIT, -.6))[:, None] * g_
run.N = run.N * np.cos(h_) + np.cross(run.T, run.N) * np.sin(h_)
run.B = np.cross(run.T, run.N)
rr = lambda s: .135 * (.8 + .35 * smoothstep(s, 0, .9)) * (1 - .9 * smoothstep(s, LR * .45, LR))
m.spine(run, 44, 0, LR - .02)


def scales(t):
    s, v = t.z, np.arctan2(t.x, t.y)
    r = np.maximum(rr(np.clip(s, 0, LR)), .02)
    t.paint(t.ramp(np.cos(v), [(-1, '#3a2c78'), (-.3, '#1b1240'), (1, NIGHT)]))
    rel, rim, k_ = t.scales(v * r, s, .11)
    t.shade(.5, rim, '#070412').light(.16, smoothstep(rel, .5, .95), '#7f6cf0').raise_(.006, rel)


m.along(sweep(run, rr, -.04, LR, 190, 16, tail=.04).brush(scales))
seam(m, run, rr, LR, 0, 0, .0, .2, LR * .95, sides=(1,), wide=.016)
P, F = run.at(0.)
m.put_head(P, F, 'body', K, wears='swept', keen=True)
m.stance({'jaw': (0, 0, 0)})
AT, F0 = m.spines['s'][1], np.array(F)


def swim(go=0., x=0., amp=.02, small=0.):
    """go: metres he has run ahead on his way. small: 0..1, how far he makes himself thin for the neck."""
    sg = AT - go
    off = np.zeros((len(AT), 3))
    off[:, 2] = amp * np.sin(TAU * (x - AT / 2.4)) * smoothstep(AT, 0, .6)
    inside = smoothstep(-sg, .5, 1.6) * (1 - smoothstep(-sg, EXIT - .1, EXIT + .6))
    k = m.lay_spine('s', sg, off, scale=1 - .12 * inside)
    p, f = run.at(sg[0])
    k |= m.rigid_key('head', p + off[0], f, F0)
    k['head']['scale'] = 1 - .50 * float(smoothstep(go, .3, 1.3) * (1 - smoothstep(go, EXIT + .1, EXIT + .9))) + .25 * float(smoothstep(go, EXIT + .2, EXIT + 1.2))
    return k


def nod(k, rot):
    a = k['head']
    a['rot'] = tuple(math.degrees(q) for q in Matrix((turn(*a['rot']) @ turn(*rot)).tolist()).to_euler('XYZ'))
    return k


def idle(f, L=110):
    x = f / L
    k = swim(.16 - .16 * math.cos(TAU * x), x, .03)
    k['body'] = dict(rot=(1.2 * math.sin(TAU * x), 1.6 * math.sin(TAU * x - .7), 0))
    k['jaw'] = (2 - 2 * math.cos(TAU * x), 0, 0)
    return nod(k, (3 * math.sin(TAU * x), 0, 5 * math.sin(TAU * x - .6))) | both('ear', 0, 0, 5 * math.sin(TAU * x))


HIT, FAR = 40, EXIT + 2.3


def attack(f, L=84):
    x = f / L
    k = swim(float(kf(f, (0, 0), (5, -.25), (30, FAR), (45, FAR), (74, 0))), 2 * x, .03)
    tip = float(kf(f, (0, 0), (8, 8), (26, -87), (46, -87), (72, 0)))                    # the bottle tips over: its foot looks at the enemy
    lift = float(kf(f, (0, 0), (8, 0), (26, .55), (46, .55), (72, 0)))
    k['body'] = dict(rot=(tip, 0, 0), loc=(0, float(kf(f, (0, 0), (26, .5), (31, .15), (46, .3), (72, 0))), lift))
    k['jaw'] = (float(kf(f, (0, 0), (26, 0), (31, 22), (42, 18), (50, 0))), 0, 0)
    nod(k, (float(kf(f, (0, 0), (28, 0), (32, -7), (46, 0))), 0, 0))
    for i in range(3):                                          # three rings leave his throat, one after the other, and open as they fly
        t = (f - 31 - 4 * i) / (HIT + 3 - 31)
        k[f'fx_ring{i}'] = dict(loc=(0, -(3.1 - .3 * i) * t, -.15 * t), rot=(0, 80 * t, 0), scale=max(.25 + .62 * t - .25 * i * t, .05) * float(np.interp(t, (0, .08, 1.1, 1.35), (0.01, 1, 1, .01)))) \
            if 0 <= t <= 1.35 else dict(scale=forge.HIDDEN)
    return k | both('ear', 0, 0, float(kf(f, (0, 0), (26, 0), (32, 20), (46, 0))))


def defend(f, L=64):
    x, g_ = f / L, float(kf(f, (0, 0), (13, 1), (46, 1), (62, 0)))
    k = swim(-.30 * g_, x)                                      # he draws his coils together, and the glass turns in front of him
    k['body'] = dict(rot=tuple(math.degrees(q) for q in Matrix((turn(x=-9 * g_) @ turn(z=float(kf(f, (0, 0), (62, 360))))).tolist()).to_euler('XYZ')), loc=(0, .25 * g_, .10 * g_))
    k['jaw'] = (0, 0, 0)
    return nod(k, (6 * g_, 0, 0)) | both('ear', 0, 0, 20 * g_)


def summon(f, L=74):
    g_ = float(kf(f, (0, 1), (36, 0), ease=lambda q: 1 - (1 - q) ** 2.4))
    k = swim(float(kf(f, (0, EXIT * .93), (20, EXIT * .93), (66, 0))), f / L)            # first the bottle, then he comes in through its neck
    k['body'] = dict(rot=(0, 0, -300 * g_), loc=(0, .6 * g_, 1.2 * g_ * (1 - g_)), scale=1 - .92 * g_ ** 1.4)
    k['jaw'] = (0, 0, 0)
    return k


MOUTH = np.array((0, -3.35, 1.70))
for i in range(3):
    m.light(f'fx_ring{i}', torus_net(.62, .15, 16, 5, .018) + veil(.62, .55, alpha=.25), MOUTH)
m.light('fx_guard', torus_net(1.35, .30, 22, 6, .020), C + (0, -1.9, .3))

m.bake('idle', idle, 110, 4, loop=True)
m.bake('attack', attack, 84, 1, hit=HIT)
m.bake('defend', defend, 64, 1, guard=(13, 46), fx=[dict(bone='fx_guard', start=7, peak=16, end=56, hold=44)])
m.bake('summon', summon, 74, 1)

# ---------------------------------------------------------------- the card: here there is time for real glass
_lit, _setup = battle.lit, battle.setup


def glass(mat):
    if RIM in mat.name or WALL in mat.name:
        nt, N, L_ = battle.nodes(mat)
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        t = N('ShaderNodeBsdfTransparent')
        if RIM in mat.name:
            L_(t.outputs[0], out.inputs['Surface'])
            return
        lw, f, c, e, g, x, y = (N('ShaderNode' + q) for q in ('LayerWeight', 'ValToRGB', 'ValToRGB', 'Emission', 'BsdfGlossy', 'MixShader', 'MixShader'))
        lw.inputs['Blend'].default_value = .5
        for ramp, stops in ((f, ((0, '#3a3a3a'), (.45, '#555555'), (.72, '#a0a0a0'), (1, '#ffffff'))), (c, ((0, '#6a54d8'), (.5, '#8a78f0'), (.78, '#a8c8ff'), (1, '#c8fff0')))):
            q = ramp.color_ramp.elements
            q[0].color, q[1].color = (*rgb(stops[0][1])[:3], 1), (*rgb(stops[-1][1])[:3], 1)
            for p, h in stops[1:-1]:
                q.new(p).color = (*rgb(h)[:3], 1)
            L_(lw.outputs['Facing'], ramp.inputs[0])
        e.inputs['Strength'].default_value, g.inputs['Roughness'].default_value, y.inputs[0].default_value = .85, .22, .035
        L_(c.outputs[0], e.inputs['Color']); L_(f.outputs[0], x.inputs[0]); L_(t.outputs[0], x.inputs[1]); L_(e.outputs[0], x.inputs[2])
        L_(x.outputs[0], y.inputs[1]); L_(g.outputs[0], y.inputs[2]); L_(y.outputs[0], out.inputs['Surface'])
        return
    _lit(mat)


def setup(spp, clear=False):
    _setup(128 if spp >= 48 else 64, clear)                                          # also for the outline: with few samples clear glass comes out in dots
    bpy.context.scene.cycles.sample_clamp_direct = 1.2          # the lamp would burn a white hole into the front of the glass


battle.lit, battle.setup = glass, setup

if __name__ == '__main__':
    print('way out', EXIT, 'dragon', LR)
    m.finish(ao=0, card=dict(clip='idle', frame=0, yaw=8, pitch=9, zoom=1.12, fov=34))
