"""Volanta, Queen of the Long Rally: a shuttlecock as large as a chapel bell, and it flies by itself. A nose of cork in white leather, sixteen real feathers tied twice with golden
cord, and inside the feathers a turbine of light. Its boast: it is the shot."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', q) for q in ('decks', '')]
from sports_things import *

c = Thing('volanta', 'Volanta, Queen of the Long Rally', H=3.0, role='small', attribute='WIND', level=4, atk=1800, defense=1200, accent='#f47b20', range='ranged',
          lore='The rally began before the hall had a roof. She has never touched the floor, and she has buried two umpires and a scoreboard.')
TILT = math.radians(38)
D = A(0, math.cos(TILT), math.sin(TILT))                                    # from the nose back to the feathers
C0 = A(0, -.05, 1.62)                                                       # its middle hangs here; s = 1.05 along the axis
at = lambda s: C0 + D * (s - 1.05)
c.bone('body', C0, C0 + A(0, 0, .4), 'root')
c.bone('skirt', at(.62), at(1.0), 'body')
c.axes['skirt'] = D
FACE = (0, -math.sin(TILT), math.cos(TILT))
N = 16


def lay(g, paint, bone='body', mat='bone'):
    c.add(fresh(g).aim(tuple(at(0)), tuple(D), FACE).use(mat).surface('smooth').brush(paint), bone)


# ---------------------------------------------------------------- the nose: white leather over cork, a orange band, one golden boss
def nose(t):
    a, r = np.arctan2(t.x, -t.y), np.hypot(t.x, t.y)
    hide(t, (IV_LO, IV, IV_HI), .030)
    u = np.abs((a / (2 * np.pi) * 6) % 1 - .5) * 2 * np.pi / 6 * r
    on = t.soft(.50 - t.z)
    t.shade(.6, t.soft(.007 - u) * on, '#5a3a4a').raise_(-.008, t.soft(.010 - u) * on)
    st = t.soft(.006 - np.abs(u - .026)) * t.soft((.28 - np.abs((t.z / .046) % 1 - .5)) * .046) * on
    gold(t, st, .003)
    lacquer(t, t.band(t.z, .60, .15))
    for z in (.515, .685):
        gold(t, t.band(t.z, z, .022))
    k = np.abs(((a / (2 * np.pi) * 16) % 1) - .5) * 2 * np.pi / 16 * r + np.abs(t.z - .60)
    gold(t, t.soft(.036 - k))
    s = t.soft(.055 + .15 * np.abs(np.cos(a * 4)) ** 6 - r) * (t.z < .2)          # a golden star where it strikes
    lacquer(t, t.soft(.235 - r) * (t.z < .2))
    gold(t, np.maximum(s, t.soft(.010 - np.abs(r - .235)) * (t.z < .2)))
    light(t, .8, '#3a1a50', .6, .06)


lay(lathe([(0, .0), (.16, .02), (.31, .10), (.415, .24), (.45, .42), (.445, .60), (.42, .72), (.36, .75), (0, .75)], 48, 3, 180), nose, mat='skin')

# ---------------------------------------------------------------- the feathers
R0, R1, S0, S1 = .37, 1.13, .70, 2.42
LV = math.hypot(R1 - R0, S1 - S0)
WD = [(0, .028), (.40, .030), (.50, .085), (.62, .150), (.78, .195), (.90, .190), (.97, .135), (1., .04)]     # slim: the turbine shines out between them


def feather(t):
    x, z = t.x, t.z / LV
    hw = np.interp(z, [q for q, _ in WD], [w for _, w in WD])
    v = (t.z - np.abs(x) * 1.15) / .040                                        # barbs run out and up from the quill
    f = np.abs(v - np.floor(v) - .5) * 2
    k = np.sin(np.floor(v) * 12.9898) * .5
    t.paint(t.ramp(z + k * .06 + t.n[:, 2] * .1, [(.25, IV_LO), (.45, IV), (.8, IV_HI)]))
    t.shade(.30, smoothstep(f, .72, 1.0), '#7a6a86').raise_(.004, 1 - f)
    tip = t.soft(z * LV - .86 * LV + .05 * k)
    lacquer(t, tip)
    t.shade(.35, smoothstep(f, .7, 1.) * tip, LQ_LO)
    gold(t, t.soft(.012 - np.abs(z * LV - .855 * LV + .05 * k)))
    q = t.soft(.020 * (1.2 - z) + .004 - np.abs(x))
    t.paint(t.ramp(z, [(0, '#c79a55'), (.4, IV_HI), (1, IV)]), q).raise_(.006, q)
    t.shade(.4, t.hollow, '#3a2a60')


for part in range(2):                                                         # every other feather lies a little deeper
    F_ = []
    for i in range(part, N, 2):
        zz = np.linspace(0, 1, 15)
        hw = np.interp(zz, [q for q, _ in WD], [w for _, w in WD])
        v, f = [], []
        for z, w in zip(zz, hw):
            for u in (-1, -.5, 0, .5, 1):
                v.append((u * w, .05 * u * u * w / .25 - (.018 if u == 0 else 0), z * LV - .05 * abs(u) ** 2 * (z > .9)))
        n = 5
        for j in range(len(zz) - 1):
            for k in range(4):
                a = j * n + k
                f.append((a, a + 1, a + n + 1, a + n))
        g = Geo(np.array(v), f, sharp=180).solidify(.016)
        g.p0 = g.v.copy()
        q = 2 * math.pi * i / N
        o = A(math.sin(q), -math.cos(q), 0)
        up = unit(o * (R1 - R0) + A(0, 0, S1 - S0))
        nrm = unit(o - up * (o @ up))
        g.rot(0, 0, 14)                                                       # set like the blades of a turbine
        g = board(g, o * (R0 + .02 * part) + A(0, 0, S0), nrm, up)
        F_.append(g)
    g = join(F_)
    g.aim(tuple(at(0)), tuple(D), FACE)
    c.add(g.use('hair').surface('smooth').brush(feather), 'skirt')
for s in (1.06, 1.36):                                                         # tied twice: two clean hoops that lie close on the quills
    R = R0 + (R1 - R0) * (s - S0) / (S1 - S0) + .012
    g = unlid(lathe([(R, s - .034), (R + .040, s - .030), (R + .048, s), (R + .040 + .004, s + .030), (R + .006, s + .034), (R, s - .034)], 80, 1, 50), 80)
    lay(g, lambda t: light(gold(t), .9), 'skirt', 'metal')

# ---------------------------------------------------------------- the turbine inside
lay(lathe([(.0, .74), (.24, .76), (.33, .86), (.34, 1.0), (.27, 1.05), (.18, 1.0), (0, .98)], 36, 2, 60), solid(lacquer), mat='metal')
lay(tube([(.30 * math.cos(q), .30 * math.sin(q), 1.03) for q in np.linspace(0, 2 * math.pi, 41)], .035, 8, 1, sharp=180), lambda t: gold(t), mat='metal')
lay(lathe([(0, 2.02), (.06, 1.86), (.17, 1.58), (.27, 1.30), (.28, 1.12), (.22, 1.0), (0, .97)], 28, 3, 180), lambda t: t.paint(t.ramp(t.z, [(1.0, '#fffdf0'), (1.45, '#ffe39a'), (1.95, '#ff9a30')])), 'body', 'glow:#ffdc90')
c.beam('fx_jet', at(1.05), D, 2.3, .20, .62, '#ffe6a8', .55, 'body')
c.beam('fx_jet', at(1.05), D, 1.5, .32, .95, '#ffb070', .22, 'body', make=False)
g = lathe([(0, 1.0), (.34, 1.02), (.50, 1.30), (.55, 1.65), (.40, 1.95), (0, 2.1)], 28, 3, 180)          # a soft glow that fills the skirt
g.col = np.ones((len(g.v), 4))
c.add(g.use('fx:#ffd98a').grad('#ffe6a8', '#ffc060', 'z', 1.0, 2.1, .45, .15).aim(tuple(at(0)), tuple(D), FACE), 'fx_jet')

# ---------------------------------------------------------------- light of the moves
HIT = A(0, -6.2, 1.2)
c.fx_ring('fx_hit', HIT, (0, -1, 0), 1.2, .24, marks=0)
c.fx_sparks('fx_spark', HIT, 1.5, 11, .15)
c.fx_ring('fx_wall', (0, -1.9, 1.5), (0, -1, 0), 1.35, .2, marks=0)
c.fx_ring('fx_floor', (0, 0, .05), (0, 0, 1), 1.5, .2, up=(0, -1, 0), marks=0)
c.beam('fx_trail', (0, 0, 0), (0, 1, 0), 3.6, .75, .15, '#ffe6a8', .55)
c.ready()

b = lambda x=0, y=0, z=0, r=0: {'body': dict(rot=(x, r, 0), loc=(0, y, z))}
jet = lambda k: {f: {'fx_jet': dict(scale=(w, w, w) if np.isscalar(w) else w)} for f, w in k.items()}
c.play('idle', 120, {0: b(), 30: b(2, 0, .06, 2), 60: b(0, 0, .10), 90: b(-2, 0, .05, -2), 120: b()}, c.run('skirt', {0: 0, 120: 90}, 6), jet({0: 1, 15: 1.08, 30: 1, 45: 1.08, 60: 1, 75: 1.08, 90: 1, 105: 1.08, 120: 1}), loop=True)

H, L = 36, 96
c.play('attack', L, {0: b(), 14: b(14, .35, .55), 22: b(8, .55, .62), 27: b(-32, -.4, .25), H: b(-38, -4.75, -.42), H + 2: b(-34, -4.65, -.36), 46: b(40, -4.1, .7), 58: b(120, -2.4, 2.1), 70: b(250, -.4, 1.5), 82: b(352, .05, .10), 88: b(364, 0, -.03), L: b(360)},
       c.run('skirt', {0: 0, 14: -60, 26: 500, 38: 1700, 60: 2300, L: 2520}, 2), jet({0: 1, 14: .5, 22: 1.4, 27: 1.8, H: 1.5, 46: .9, 70: 1.3, L: 1}),
       c.show('fx_trail', (27, .5, A(0, .3, 1.5)), (31, 1, A(0, -1.4, 1.4)), (H, 1.1, A(0, -4.0, 1.2)), (H + 5, (.1, 1, .1), A(0, -4.4, 1.2))),
       c.show('fx_hit', (H, .3), (H + 7, 1.3), (H + 14, 1.6), (H + 19, .01)), c.show('fx_spark', (H, .3), (H + 8, 1.25), (H + 17, .5)), hit=H)
# it turns its feathers to the enemy: a wheel of blades
c.play('defend', 66, {0: b(), 10: b(-218, -.10, .05), 14: b(-214, -.05, .02), 46: b(-218, -.05, .02), 60: b(4, 0, .04), 66: b()}, c.run('skirt', {0: 0, 12: 200, 46: 1240, 66: 1440}, 2), jet({0: 1, 10: .55, 46: .55, 66: 1}),
       c.show('fx_wall', (10, .2), (16, 1.12), (19, 1.), (46, 1.), (52, .1)), guard=(13, 46))
# it falls out of the sky as every shuttlecock does, turns over, and does not land
L = 84
c.play('summon', L, {0: b(-44, 0, 6.0), 22: b(-52, 0, -.10), 27: b(-20, 0, -.35), 38: b(14, 0, .45), 52: b(-5, 0, -.05), 66: b(2, 0, .04), L: b()}, c.run('skirt', {0: -900, 26: -500, 60: 0, L: 0}, 2), jet({0: HIDDEN, 22: HIDDEN, 28: 1.9, 42: 1.3, 60: 1, L: 1}),
       c.show('fx_floor', (25, .3), (37, 1.3), (46, 1.6), (51, .02)))
if __name__ == '__main__':
    c.finish(card=dict(clip='idle', frame=0, yaw=52, pitch=2, zoom=1.42, shift=(.031, -.017)))
