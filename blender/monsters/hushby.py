"""Hushby, Ghost of the Back Row. A servant: a well ironed sheet in a striped scarf, too polite to say boo."""
import os
import sys
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), p) for p in ('..', '../decks')]
from undead import *
from undead import _stitch

m = Token('hushby', 'Hushby, Ghost of the Back Row', deck='Undead', role='small', attribute='DARK', type='Spirit', level=1, atk=500, defense=300, accent=TEAL,
          range='melee', reach=3.1, lore='Present at every lesson since the roof came down. It raises a corner of the sheet when it knows the answer. Nobody has called on it yet.')
SEG = 60
m.bone('root', (0, 0, 0), (0, 0, .2))
m.bone('body', (0, 0, .30), (0, 0, .66), 'root')
m.bone('head', (0, 0, .70), (0, 0, 1.15), 'body')
for i in range(6):
    a = 2 * pi * i / 6
    d = A(sin(a), -cos(a), 0)
    m.bone(f'hem{i}', d * .25 + UP * .44, d * .42 + UP * .05, 'body')
    m.soft.append(dict(bones=[f'hem{i}'], w=.40, gain=1.0, amp=5, phase=-a, axis=(cos(a), sin(a), 0), most=32))
m.bone('arm.L', (.16, -.02, .60), (.50, -.12, .74), 'body')
m.mirror_bones()
SC = [(-.10, .22, .78), (-.20, .42, .84), (-.30, .66, .98), (-.36, .92, 1.04)]
m.chain('scarf', SC, 'body')
m.soft.append(dict(bones=['scarf1', 'scarf2', 'scarf3'], w=.42, gain=.9, amp=5, lag=.9, axis=(1, 0, .4), most=40))

PROF = [(.0, 1.24), (.10, 1.228), (.19, 1.17), (.252, 1.06), (.262, .94), (.225, .82), (.185, .75), (.205, .64), (.255, .48), (.315, .30), (.375, .14), (.42, .05)]
PROF = [(0., 1.24)] + [tuple(q) for q in spline(np.array(PROF, float), 2)[1:]]
PROF = [(max(r, .02), z) if i else (r, z) for i, (r, z) in enumerate(PROF)]
a = np.linspace(0, 2 * pi, SEG, endpoint=False)
rows, p0 = [], []
L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(PROF), axis=0).T))])
for i, (r, z) in enumerate(PROF):
    k = smoothstep(z, .70, .05)
    w = 1 + .16 * k * cos(a * 6 + .4) + .05 * k * cos(a * 12)
    zz = z + .055 * k ** 2 * cos(a * 6 + .4 + pi)
    y = -r * w * cos(a) * (1.0 if z < .7 else .96)
    rows.append(np.stack([r * w * sin(a), y, zz], 1) if r else np.array([[0, 0, z]]))
    p0.append(np.stack([(a if r else np.zeros(1)) * .42, np.zeros(SEG if r else 1), np.full(SEG if r else 1, L[-1] - L[i])], 1))
for r, z in ((.365, .055), (.28, .22)):
    w = 1 + .16 * cos(a * 6 + .4)
    rows.append(np.stack([r * w * sin(a), -r * w * cos(a), z + .055 * cos(a * 6 + .4 + pi)], 1)); p0.append(np.stack([a * .42, np.ones(SEG), np.full(SEG, -.01)], 1))
g = rings(rows); g.p0 = np.vstack(p0)
if g.normals()[SEG * 14][0:2] @ g.v[SEG * 14][0:2] < 0:
    g.f = [f[::-1] for f in g.f]


def linen(t):
    t.paint(t.ramp(t.wz, [(0, BONE1), (.35, BONE2), (.9, BONE3)]))
    fold = cos(np.arctan2(t.wx, -t.wy) * 6 + .4)
    t.shade(.38, smoothstep(fold, .1, -.95) * smoothstep(t.wz, .75, .2), VIOLET).shade(.5, t.hollow, PLUM)


def sheet_(t):
    linen(t)
    t.x, v = np.arctan2(t.wx, -t.wy) * .42, t.z
    c = 2 * pi * .42 / 18
    f = (t.x / c - np.floor(t.x / c) - .5) * c
    lan = t.soft(np.minimum(.030 * np.sqrt(np.clip(1 - np.clip((v - .115) / .05, 0, 1), 0, 1)) - np.abs(f), v - .055))
    q = (t.x / c - np.floor(t.x / c + .5)) * c
    e = t.soft(.016 - np.hypot(q, v - .10))
    t.paint(TEAL1, np.maximum(lan, e) * .95).paint(INK2, np.maximum(t.band(v, .20, .012), t.band(v, .026, .010)))
    fr = (t.wy < 0) * 1.
    ax = np.abs(t.wx)
    d = np.hypot((ax - .098) / .070, (t.wz - 1.005) / .098)
    t.shade(.35, fr * np.exp(-np.maximum(d - .9, 0) ** 2 / .08), PLUM).paint(INK0, fr * t.soft((1 - d) * .07)).raise_(-.006, fr * t.soft((1 - d) * .07))
    t.paint(INK0, fr * t.soft(.0065 - np.abs(t.wz - .876)) * (ax < .034))
    sign(t, -t.wx, t.wz - .46, .30, area=(t.wy > 0) * 1., frame=INK2)
    t.paint(INK0, t.y > .5)


g.paint('#ffffff').use('cloth').brush(sheet_)
an_ = np.arctan2(g.v[:, 0], -g.v[:, 1]) % (2 * pi)
z = g.v[:, 2]
hd, low = smoothstep(z, .72, .84), smoothstep(z, .52, .20)
w = {'head': hd, 'body': (1 - hd) * (1 - low)}
for i in range(6):
    j = an_ / (2 * pi) * 6
    w[f'hem{i}'] = low * np.maximum(0, 1 - np.minimum(np.abs(j - i), 6 - np.abs(j - i)))
m.add(dens(weigh(g, **w), 1.2))
for q in (1, -1):
    for e in eye(A(q * .098, -.232, 1.0), unit(A(q * .25, -1, .05)), .052, .36, -8 * q):
        m.add(e, 'head')
# the corners of the sheet it holds up, like somebody who knows the answer
arm = sweep(spline([(.10, .0, .62), (.26, -.05, .645), (.40, -.10, .72), (.53, -.13, .86)], 4), (0, 0, 1), np.interp(np.linspace(0, 1, 13), [0, .4, .8, 1], [.085, .105, .080, .030]), np.interp(np.linspace(0, 1, 13), [0, .6, 1], [.055, .040, .022]), -.55, 14)
m.add(arm.paint('#ffffff').use('cloth').brush(linen), bones=['body', 'arm.L'], power=5, mirror=True)


# the scarf: a thick roll and two ends that fly
def knit(u, every=.15):
    def fn(t):
        v = u(t)
        k = np.floor(v / every).astype(int) % 3
        t.paint(t.pick((k + .5) / 3, [TEAL, INK1, BONE2])).shade(.35, t.soft(.006 - np.abs((v / every) % 1 * every - .003)), VIOLET)
        rib_ = cos(t.around('z') * 2 * pi / .035) if False else 0
        t.shade(.55, t.hollow, VIOLET).light(.12, smoothstep(t.n[:, 2], .3, 1), BONE3)
        return rib_
    return fn


n = 48
b = np.linspace(0, 2 * pi, n, endpoint=False)
P = np.stack([.215 * sin(b), -.205 * cos(b), .765 + .018 * cos(b)], 1)
sc = []
for i in range(n):
    r = np.array([math.sin(b[i]), -math.cos(b[i]), 0])
    c = np.linspace(0, 2 * pi, 12, endpoint=False)
    sc.append(P[i] + np.outer(.062 * cos(c), r) + np.outer(.080 * sin(c), UP))
g = _stitch(sc + [sc[0]], False, 180)
k = 12 * n
g.f = [tuple(x - k if x >= k else x for x in f) for f in g.f]; g.v, g.col = g.v[:k], g.col[:k]; g.p0 = g.v.copy()
m.add(g.paint('#ffffff').use('cloth').brush(knit(lambda t: np.arctan2(t.wx, -t.wy) / (2 * pi) * 1.35 + 9, 1.35 / 9)), 'body')
end = []
for dx, dz, s in ((0, 0, 1.), (.16, -.12, .72)):
    Q = spline(np.array(SC) * 1. + np.linspace(0, 1, 4)[:, None] * [dx, 0, dz], 4)
    n_ = int(len(Q) * s)
    e = sweep(Q[:n_], (0, -.4, 1), np.interp(np.linspace(0, 1, n_), [0, .3, 1], [.055, .080, .098]), .020, .15, 12)
    end.append(e)
e = many(end); e.p0 = np.vstack([x.p0 for x in end])
m.add(e.paint('#ffffff').use('cloth').brush(lambda t: (knit(lambda t: t.z + .05)(t), t.shade(.2, np.abs(t.x) > .085, VIOLET))), bones=['scarf1', 'scarf2', 'scarf3'], power=5)

effects(m, hit=(0, -3.0, .6), ward=(0, -.68, 0), W=.80, H=1.22, big=.62, ribs=0, clods=5, pit=(.72, .72), wisps=2)


def hover(L, n=2, amp=.022, base=.05):
    return {int(f): {'body': dict(loc=(0, 0, base + amp * math.sin(2 * pi * n * f / L)))} for f in np.linspace(0, L, n * 6 + 1)}


UPA = lambda a, y=0: both('arm', 0, -a, y)
m.stance({'body': dict(loc=(0, 0, 0)), 'head': (-4, 0, 0)})
L = 96
m.move('idle', L, merge(hover(L, 2), {0: {}, 34: {'arm.L': (0, 0, 0), 'head': (0, 0, 0)}, 42: {'arm.L': (0, -40, 0), 'head': (0, 0, 8)}, 62: {'arm.L': (0, -42, 0), 'head': (0, 0, 8)}, 74: {'arm.L': (0, 6, 0), 'head': (5, 0, 0)}, L: {}}), loop=True)
H = 28
HIDE = {'head': (24, 0, 0), **both('arm', 0, -30, -75)}                     # the corners of the sheet before its eyes, as when it defends itself
WILD = {'head': (-14, 0, 0), **both('arm', 0, -24, -8)}


def sheeted(*k):
    """(frame, (x, y, z) of the ghost, tilt of the body, (wide, tall, deep), how head and arms are held)"""
    K = {0: {}, 66: {}}
    for f, at_, tilt, sc, how in k:
        K[f] = {**how, 'root': dict(loc=at_), 'body': dict(rot=(tilt, 0, 0), loc=(0, 0, .0), scale=sc)}
    return K


# It makes itself small, hides its eyes, floats over like that, dips, and then the whole sheet flies up over the enemy, three times as large, mouth and eyes wide. Then the air goes out of it.
OFF = {'head': (20, 0, 0), **both('arm', 0, 34, 0)}
K = sheeted((5, (0, .06, -.02), 6, (.92, .84, .92), HIDE), (10, (0, .12, -.03), 10, (.84, .76, .84), HIDE), (16, (0, -.75, .10), 16, (.82, .80, .82), HIDE), (22, (0, -2.0, .10), 14, (.82, .80, .82), HIDE),
            (25, (0, -2.30, -.10), 16, (1.04, .58, 1.04), {'head': (30, 0, 0), **both('arm', 0, -4, -70)}),
            (H - 1, (0, -2.42, .10), -2, (1.40, 1.32, 1.40), {'head': (0, 0, 0), **both('arm', 0, 4, -30)}), (H + 1, (0, -2.48, .22), -12, (1.90, 1.78, 1.80), WILD),
            (H + 3, (0, -2.50, .20), -8, (1.74, 1.64, 1.66), {'head': (-10, 0, 7), **both('arm', 0, 6, 0)}), (H + 5, (0, -2.50, .24), -10, (1.86, 1.74, 1.76), {'head': (-12, 0, -7), **both('arm', 0, -28, -10)}),
            (H + 8, (0, -2.48, .20), -8, (1.76, 1.68, 1.68), {'head': (-10, 0, 5), **both('arm', 0, 2, -2)}), (H + 14, (0, -2.40, .04), 4, (1.36, .74, 1.36), OFF), (H + 18, (0, -2.25, -.02), 8, (1.16, .52, 1.16), OFF),
            (H + 24, (0, -1.6, .08), -8, (.94, 1.08, .94), {'head': (4, 0, 0), **both('arm', 0, 6, 0)}), (H + 31, (0, -.5, .04), -8, (1.02, .97, 1.02), {}))
m.move('attack', 66, K, step=1, hit=H)
G0, G1 = 12, 42
FACE = {'head': (24, 0, 0), 'body': dict(rot=(4, 0, 0), loc=(0, .02, -.02), scale=(1.05, .90, 1.05)), **both('arm', 0, -30, -75)}
K = {0: {}, G0: FACE, 26: FACE, 29: merge({0: FACE}, {0: {'root': dict(loc=(0, .10, 0))}})[0], 36: FACE, G1: {**FACE, 'root': dict(loc=(0, 0, 0))}, 49: {'head': (-6, 0, 0)}, 58: {}}
window_(m, K, G0, G1, 26)
m.move('defend', 58, K, guard=(G0, G1))
# summon: it has mistaken the floor for the ceiling: hem first it comes up, as far as the eyes, peeps left and right over the edge of the ground, turns over in one hop, and hides its face
S = 60
WAY = {0: (0, 0), 1: (-1.25, 180), 4: (-1.15, 180), 11: (-.12, 180), 14: (-.16, 180), 19: (-.16, 180), 22: (-.02, 180), 26: (.30, 262), 30: (.30, 342), 32: (.20, 360), 36: (-.02, 360), S: (0, 360)}
tab = lambda i, f: float(pchip(sorted(WAY), [float(WAY[k][i]) for k in sorted(WAY)], float(f)))
MID = A(0, 0, .58)                                                          # it turns about its own middle
K = {}
for f in range(S + 1):
    z, r = (tab(0, f), tab(1, f)) if f else (0, 0)
    K[f] = {'root': dict(loc=tuple(A(0, 0, z) + MID - np.array(quat((r, 0, 0)) @ Vector(MID))), rot=(r, 0, 0))}
K = merge(K, {0: {'body': dict(scale=(.86, 1.0, .86)), **UPA(-10)}, 11: {'body': dict(scale=(1.04, .96, 1.04)), 'head': (0, 0, 0), **UPA(-24)}, 14: {'head': (0, 0, 30)}, 16: {'head': (0, 0, 30)}, 19: {'head': (0, 0, -30)}, 21: {'head': (0, 0, -20), 'body': dict(scale=(1.06, .90, 1.06)), **UPA(-20)},
              26: {'head': (0, 0, 0), 'body': dict(scale=(.92, 1.08, .92)), **UPA(10)}, 32: {'body': dict(scale=(1, 1, 1)), **UPA(-20)}, 36: {'body': dict(scale=(1.12, .86, 1.12)), 'head': (4, 0, 0), **UPA(-36)}, 41: {'body': dict(scale=(.98, 1.03, .98)), 'head': (22, 0, 0), **both('arm', 0, -30, -75)}, 44: {'head': (22, 0, 10)}, 47: {'head': (22, 0, -10)}, 50: {'body': dict(scale=(1, 1, 1)), 'head': (20, 0, 0), **both('arm', 0, -30, -75)}, S: {}})
crumbs(m, K, 5, (0, 0, .05), .5, .45)
m.move('summon', S, K, step=1, soft=[{**q, 'gain': .3} for q in m.soft])      # scarf and hem keep still, or the turn is a tangle
if __name__ == '__main__':
    m.finish(card=dict(clip='idle', frame=50, yaw=22, pitch=2, zoom=1.05), ao_tint='#3a2f63', ao=0 if '--draft' in sys.argv else .5, soft=1)
