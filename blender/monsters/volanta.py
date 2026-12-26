"""Volanta, Queen of the Long Rally: a shuttlecock that drills. Its cork carries a drill of dark steel, red hot in its grooves; its feathers are fourteen forged blades on golden
quills, tied with two hoops; behind them burns the flame that drives it. Its danger: it does not bounce off. (Winner of the two drafts, sports_drafts.py.)"""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('volanta', 'Volanta, Queen of the Long Rally', H=3.0, role='small', attribute='WIND', level=4, atk=1800, defense=1200, accent='#f47b20', range='ranged',
          lore='The rally has gone on for a hundred years, and whatever she touches does not come back over the net.')
ti = math.radians(33)
D_ = A(0, math.cos(ti), math.sin(ti)); O = A(0, -1.75, .62); face = (0, -math.sin(ti), math.cos(ti))
at = lambda q: O + D_ * q
c.bone('body', at(1.9), at(1.9) + A(0, 0, .4), 'root')                                 # it turns about its middle
c.bone('drill', at(1.4), at(.6), 'body')
c.bone('skirt', at(2.0), at(2.6), 'body')
c.bone('flame', at(2.04), at(2.8), 'body')
c.axes['drill'] = c.axes['skirt'] = D_
lay = lambda g, fn, mat='metal', bone='body': c.add(fresh(g).aim(tuple(O), tuple(D_), face).use(mat).surface('smooth').brush(fn), bone)
# the drill
nz, na, LD = 60, 72, 1.55
V = [(0, 0, -.02)]
prof = lambda k: .62 * k ** .82
for i in range(1, nz + 1):
    k = i / nz
    for j in range(na):
        a = 2 * math.pi * j / na
        q = (a / (2 * math.pi) * 3 + 2.3 * k ** .8) % 1
        r = prof(k) * (.70 + .34 * (q ** 1.6 if q < .9 else (1 - q) / .1 * .9 ** 1.6))
        V.append((r * math.cos(a), r * math.sin(a), k * LD))
F = [(0, 1 + (j + 1) % na, 1 + j) for j in range(na)] + [(1 + i * na + j, 1 + i * na + (j + 1) % na, 1 + (i + 1) * na + (j + 1) % na, 1 + (i + 1) * na + j) for i in range(nz - 1) for j in range(na)]
g = Geo(np.array(V), F, sharp=48)
if (g.normals()[na * 20 + 5] @ A(*V[na * 20 + 5][:2], 0)) < 0:
    g.f = [q[::-1] for q in g.f]
def drill(t):
    k = np.clip(t.z / LD, 1e-3, 1)
    a = np.arctan2(t.y, t.x)
    q = (a / (2 * np.pi) * 3 + 2.3 * k ** .8) % 1
    iron(t)
    t.light(.30, smoothstep(q, .55, .85) * (q < .9), '#fff0dc')
    gold(t, smoothstep(q, .80, .84) * (q < .93))
    t.paint(t.ramp(k, [(0, '#fff0b8'), (.5, '#ffa23c'), (1, '#d8521a')]), smoothstep(.13 - q, .0, .06) + (q > .96) * 1.)     # red hot in the grooves
    light(t, .98, '#2a1010', .5, .15)
lay(g, drill, 'metal', 'drill')
def collar(t):
    z = t.z
    hide(t, (IV_LO, IV, IV_HI), .03)
    a, r = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y)
    u = np.abs((a / (2 * np.pi) * 6) % 1 - .5) * 2 * np.pi / 6 * r
    t.shade(.6, t.soft(.007 - u), '#5a3a3a')
    gold(t, t.soft(1.60 - z) + t.soft(z - 1.98))
    light(t, .9, '#4a1420', .6, .08)
lay(lathe([(.50, 1.48), (.71, 1.49), (.75, 1.55), (.71, 1.61), (.70, 1.78), (.66, 1.97), (.60, 2.06), (.40, 2.08), (0, 2.08)], 52, 3, 60), collar, 'skin')
# behind it a turbine of fourteen scimitars on golden quills, tied with two hoops: the skirt of a shuttlecock, forged
N, LV = 14, 2.0
ks, kw = [0, .30, .42, .60, .80, .93, 1], [.035, .035, .13, .22, .20, .11, .004]
F_ = []
def blade(t):
    z = t.z / LV
    w = np.interp(z, ks, kw)
    u = (t.x - .55 * np.clip(z - .25, 0, 1) ** 2) / np.maximum(w, 1e-3)
    lacquer(t); t.shade(.5, smoothstep(z, .62, .36), LQ_LO)
    iron(t, t.soft((u - .10) * w) * (z > .36)); t.light(.7, t.soft((u - .62) * w) * (z > .40), '#fff6e8')
    iron(t, t.soft((z - .80) * LV)); t.light(.35, t.soft((z - .80) * LV), '#fff0e0')
    gold(t, t.soft(.010 - np.abs(u - .10) * w) * (z > .36) * (z < .80)); gold(t, t.soft(.012 - np.abs(z - .80) * LV)); gold(t, t.soft(.36 - z, .03))
    light(t, .98, '#2a1010', .5, .12)
zs = np.linspace(0, 1, 19)
for i in range(N):
    v, f = [], []
    for z in zs:
        w = np.interp(z, ks, kw)
        for u in (-1, -.5, .1, .6, 1):
            v.append((u * w + .55 * max(z - .25, 0) ** 2, (-.040 if abs(u - .1) < .01 else -.020 if abs(u) < 1 else .004) * min(1, w / .1), z * LV))
    for j in range(18):
        for k in range(4):
            a = j * 5 + k; f.append((a, a + 1, a + 6, a + 5))
    g = Geo(np.array(v), f, sharp=50).solidify(.022); g.p0 = g.v.copy()
    q = 2 * math.pi * i / N; o = A(math.sin(q), -math.cos(q), 0); up = unit(o * .50 + A(0, 0, 1))
    F_.append(board(g.rot(0, 0, 26), o * .52 + A(0, 0, 1.94), unit(o - up * (o @ up)), up))
c.add(join(F_).aim(tuple(O), tuple(D_), face).use('metal').surface('smooth').brush(blade), 'skirt')
for s_ in (2.24, 2.50):
    r = .52 + .50 * (s_ - 1.94) + .02
    lay(unlid(lathe([(r, s_ - .036), (r + .045, s_ - .03), (r + .05, s_ + .03), (r + .006, s_ + .036), (r, s_ - .036)], 60, 1, 50), 60), solid(gold, .9), 'metal', 'skirt')
lay(lathe([(0, 2.04), (.34, 2.06), (.42, 2.4), (.40, 3.0), (.30, 3.7), (.14, 4.4), (0, 5.0)], 28, 3, 180), lambda t: t.paint(t.ramp(t.z, [(2.05, '#fffdf0'), (3.0, '#ffd27a'), (4.0, '#ff8a28'), (4.9, '#c8400e')])), 'glow:#ffc060', 'flame')
c.beam('fx_jet', O + D_ * 2.1, D_, 3.6, .55, .85, '#ff9a3a', .60, 'body')

# ---------------------------------------------------------------- the light of the moves
HIT = A(0, -6.2, 1.35)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.2, .26, marks=0)
c.fx_ring('fx_hit2', HIT, (0, -1, 0), .8, .2, marks=0)
for i in range(3):
    c.fx_sparks(f'fx_spark{i}', HIT, 1.35, 9, .13, seed=i)
c.fx_ring('fx_wall', (0, -2.1, 1.6), (0, -1, 0), 1.45, .22, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 1.6, .22, up=(0, -1, 0), marks=0)
c.beam('fx_trail', (0, 0, 0), (0, 1, 0), 4.2, .8, .15, '#ffb060', .55)
c.ready()

# ================================================================ movement: the drill turns one way, the blades the other
b = lambda x=0, y=0, z=0, r=0: {'body': dict(rot=(x, r, 0), loc=(0, y, z))}
jet = lambda k: {f: {'fx_jet': dict(scale=w), 'flame': dict(scale=min(max(w, .01), 1.12))} for f, w in k.items()}
turn = lambda k, q=-.6, n=2: merge(c.run('drill', k, n), c.run('skirt', {f: round(v * q / (360 / 14)) * 360 / 14 if f == max(k) else v * q for f, v in k.items()}, n))
c.play('idle', 120, {0: b(), 30: b(2, 0, .06, 2), 60: b(0, 0, .10), 90: b(-2, 0, .05, -2), 120: b()}, c.run('drill', {0: 0, 120: 480}, 4), c.run('skirt', {0: 0, 120: -5 * 360 / 14}, 6),
       jet({0: 1, 15: 1.08, 30: 1, 45: 1.08, 60: 1, 75: 1.08, 90: 1, 105: 1.08, 120: 1}), loop=True)

# it winds up, levels out, flies, and bores: the drill stays in the target for half a second
H, L = 36, 124
c.play('attack', L, {0: b(), 14: b(12, .40, .50), 23: b(4, .62, .58), 27: b(-28, -.2, .15), H: b(-33, -4.25, -.28), H + 4: b(-33, -4.45, -.28), H + 8: b(-32, -4.40, -.25, 3), H + 12: b(-34, -4.52, -.29, -3), H + 16: b(-33, -4.55, -.28, 2),
                     60: b(-20, -4.1, .25), 72: b(60, -3.0, 1.7), 86: b(210, -1.2, 2.0), 100: b(338, -.05, .50), 108: b(366, .03, -.05), 116: b(359, 0, .02), L: b(360)},
       turn({0: 0, 14: -90, 24: 420, H: 1750, H + 17: 4100, 66: 4900, 100: 5700, L: 6000}, -.45, 1),
       jet({0: 1, 14: .5, 23: 1.4, 28: 1.9, H: 1.7, H + 16: 1.8, 60: .8, 86: 1.3, L: 1}),
       c.show('fx_trail', (27, .5, A(0, .8, 1.6)), (31, 1, A(0, -1.0, 1.5)), (H, 1.1, A(0, -2.6, 1.35)), (H + 6, (.1, 1, .1), A(0, -2.8, 1.35))),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 13, 1.6), (H + 17, .01)), c.show('fx_hit2', (H + 14, .3), (H + 21, 1.4), (H + 27, 1.8), (H + 30, .01)),
       *[c.show(f'fx_spark{i}', (H + 6 * i, .3), (H + 6 * i + 6, 1.15), (H + 6 * i + 11, .4)) for i in range(3)], hit=H)

# it turns round and holds its blades against the blow, spinning like a fan
L = 70
c.play('defend', L, {0: b(), 11: b(-213, -.10, .12), 15: b(-208, -.02, .08), 48: b(-213, -.02, .08), 63: b(4, 0, .04), L: b()}, turn({0: 0, 12: -240, 48: -2700, 64: -3240, L: -3240}, -.6),
       jet({0: 1, 10: .5, 48: .5, L: 1}), c.show('fx_wall', (11, .2), (17, 1.12), (20, 1.), (48, 1.), (54, .1)), guard=(14, 48))

# it bores up out of the ground, turns over in the air and hangs there, nose down
L = 96
c.play('summon', L, {0: b(-123, 0, -4.6), 10: b(-123, 0, -3.2), 26: b(-122, 0, 1.0), 36: b(-108, 0, 1.75), 52: b(-14, 0, .75), 64: b(7, 0, -.08), 76: b(-2, 0, .05), L: b()}, turn({0: -3240, 26: -1500, 50: -500, 80: 0, L: 0}, -.5),
       jet({0: 1.4, 30: 1.7, 48: .6, 66: 1.3, L: 1}), c.show('fx_floor', (6, .3), (18, 1.2), (30, 1.6), (36, .02)))


def card_pose(clip, frame, pose=c.pose):
    """Only for the card picture: a shorter glow, so that it fades out inside the frame."""
    pose(clip, frame)
    c.arm.pose.bones['fx_jet'].scale = (.74,) * 3
    bpy.context.view_layer.update()


c.pose = card_pose
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=54, pitch=4, zoom=1.30, shift=(0.018, -0.015)))
