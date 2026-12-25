"""Garden: an old hollow stump with a light in it, mushrooms on its rim and five great leaves that fold over what has fallen in."""
from grave import *


def cap(G, x, y, z, r, h, lean=(0, 0), node=None, col=('#b4f8e2', '#22b494')):
    st = tube([(x, y, z), (x + lean[0] * .5, y + lean[1] * .5, z + h * .55), (x + lean[0], y + lean[1], z + h)], [r * .34, r * .24, r * .28], 7, 2); G.add(st.grad('#8fae9a', '#eef8ec', 'z', z, z + h), 'soft', node)
    c = turned([(1e-6, .60 * r), (r * .42, .54 * r), (r * .78, .34 * r), (r, .04 * r), (r * .99, -.07 * r), (r * .86, -.06 * r), (r * .30, .10 * r)], 16, at=(0, 0)); c.rot(x=-40 * lean[1] / .1 * .2, y=40 * lean[0] / .1 * .2).move(x + lean[0], y + lean[1], z + h); q = c.v[:, 2]; G.add(c.grad(col[1], col[0], 'z', q.min(), q.max()), 'glow:.5', node)
    for a, k in ((20, .5), (140, .62), (255, .45), (330, .72)): G.add(ball((r * .13, r * .13, r * .06), 7, 4).move(x + lean[0] + r * k * math.cos(math.radians(a)), y + lean[1] + r * k * math.sin(math.radians(a)), z + h + r * (.60 * (1 - k * k * .85))).paint('#fffff0'), 'glow:1.2', node)


def build():
    G = Grave('garden', '#b8f060'); bark, dark, wood = '#6d4a2c', '#2f1f14', '#d8b27a'
    g = slab([(0, 0), (0, .06), (.03, .11), (.12, .15), (.36, .18)]); G.add(g.grad('#1d3315', '#456f2e', 'z', 0, .18), 'moss')
    lobes = [(-105, .9), (-38, 1.0), (28, .8), (95, 1.0), (160, 1.05), (212, .8)]
    def wave(a, z): d = np.array([math.radians(q) for q, _ in lobes]); k = np.array([w for _, w in lobes]); e = np.angle(np.exp(1j * (a[:, None] - d))); w = (np.exp(-(e / .21) ** 2) * k).max(1); up = math.exp(-max(z - .14, 0) * 6.5); return 1 + .33 * w * up + .045 * np.cos(a * 9 + 1) * (z < .7) + .025 * np.cos(a * 17)
    st = turned([(.80, .13), (.79, .20), (.775, .30), (.765, .42), (.765, .56), (.78, .68), (.785, .73), (.755, .765), (.64, .77), (.60, .74), (.585, .60), (.57, .42)], 64, wave=wave)
    v = st.v; k = np.clip((v[:, 2] - .3) / .47, 0, 1); a = np.arctan2(v[:, 1] - C[1], v[:, 0] - C[0]); v[:, 2] += k * (.13 * np.sin(a) + .035 * np.sin(a * 3 + 1) + .02 * np.sin(a * 7))
    r = np.hypot(v[:, 0] - C[0], v[:, 1] - C[1]); st.grad(dark, bark, 'z', .13, .6); rim = smoothstep(v[:, 2] - .13 * np.sin(a), .70, .75) * smoothstep(-r, -.80, -.765); st.tint(wood, rim); G.add(st, 'wood'); G.pool(.56, .585)
    # leaves that hang over the rim and rise to fold over the hollow
    lf = []
    for u in np.linspace(-1, 1, 7): lf.append([(u * .27 * (math.sin(math.pi * min(1, t ** .72 * .98 + .04)) ** .8 + .03), t * .74, .055 * abs(u) * math.sin(math.pi * t) + .30 * t * (1 - t) * 1.0 - .16 * t * t) for t in np.linspace(0, 1, 9)])
    q = loft(lf, 1, 1, .018); y = q.v[:, 1].copy(); u = np.abs(q.v[:, 0]); q.grad('#2c7a22', '#86cc3a', 'y', 0, .74); q.tint('#d9ff96', np.exp(-(u / .016) ** 2)); q.v[:, 1] *= -1; q.f = [f[::-1] for f in q.f]
    q.scale(.84, .84, .84).rot(x=8).move(C[0], C[1] - .70, .70); G.node('leaf', on(.70, -54, .72), ring=5, clear=True, turn=(math.cos(math.radians(36)), math.sin(math.radians(36)), 0, -138), sway=(math.cos(math.radians(36)), math.sin(math.radians(36)), 0, 3, 4.4), wave=.012); G.add(around(q, 36), 'soft', 'leaf')
    G.node('caps', (.72, .84, .72), sway=(0, 1, 0, 2.5, 3.8), turn=(1, 0, 0, 10), hop=(.05, 2), size=.94); cap(G, .60, .80, .74, .235, .40, (.05, .05), 'caps'); cap(G, .86, .62, .62, .16, .27, (.07, 0), 'caps'); cap(G, .30, .98, .80, .13, .22, (0, .05), 'caps')
    G.node('caps2', (-.86, -.42, .2), sway=(0, 1, 0, 3, 3.1), hop=(.05, 2)); cap(G, -.86, -.62, .16, .19, .30, (-.04, -.04), 'caps2'); cap(G, -.62, -.90, .16, .125, .17, (0, -.04), 'caps2')
    for x, y, r in ((.80, -.94, .13), (1.0, -.70, .09)):  # two blossoms
        for i in range(5): p = forge.leaf(r, r * .72, .012, .008, .6, .25, 4).rot(x=62).rot(z=i * 72).move(x, y, .19); G.add(p.paint('#ff9ec4'), 'soft')
        G.add(ball(r * .24, 8, 5).move(x, y, .21).paint('#ffe07a'), 'glow:1')
    G.sign('#5a3d25', '#a9d85a', '#e6ff9a', kinds=('wood', 'satin', 'glow:1.6'))
    return G
