"""Takes the coloured outline and its glow off the four heroes, for the white screens: blender -b -P clean.py -- ui_dir      (hf_F.png -> hc_F.png ...)
The outline is one flat colour that the figure itself never uses; between them lies a dark ink line, so the edge can be solved for its share of each."""
import bpy, sys, numpy as np
U = sys.argv[sys.argv.index('--') + 1]; LINE = dict(D='ffd24a', F='3dffc4', X='9a4dff', R='ffe08a')
def grow(m, n):
    for _ in range(n): g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; m = g
    return m
def core(m, n, steps): # only what is thicker than 2n, with its own corners: glints and crumbs fall away
    k = ~grow(~m, n)
    for _ in range(steps): k = grow(k, 1) & m
    return k
for c, line in LINE.items():
    im = bpy.data.images.load(f'{U}/hf_{c}.png'); w, h = im.size; p = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(p); p = p.reshape(h, w, 4); o = np.array([int(line[i:i + 2], 16) / 255 for i in (0, 2, 4)], 'f'); rgb, a = p[:, :, :3], p[:, :, 3]
    flat = (np.abs(rgb - o).max(2) < .016) | (a < .02); flat = core(flat, 3, 14); solid = core(~flat, 2, 40); flat |= ~solid; rim = grow(flat, 3) & ~flat; ink = np.array([.04, .03, .06], 'f'); d = ink - o; t = np.clip(((rgb - o) @ d) / (d @ d) * 1.12, 0, 1); far = np.linalg.norm(rgb - o, axis=2); t = np.maximum(t, np.clip(far / .62, 0, 1) * (far > .45)); t = np.where(rim, t, 1) * (~flat)
    fix = (rgb - (1 - t[..., None]) * o) / np.maximum(t[..., None], .05); q = np.zeros_like(p); q[:, :, :3] = np.where(rim[..., None], np.clip(fix, 0, 1), rgb); q[:, :, 3] = t * (a > .5)
    for _ in range(3): # colour under the clear part, so that no light seam shows when the picture is made smaller
        e = q[:, :, 3] < .03; s = np.zeros_like(q[:, :, :3]); n = np.zeros((h, w, 1), 'f'); k = (~e)[..., None].astype('f')
        for ax, by in ((0, 1), (0, -1), (1, 1), (1, -1)): s += np.roll(q[:, :, :3] * k, by, ax); n += np.roll(k, by, ax)
        q[:, :, :3] = np.where((e[..., None]) & (n > 0), s / np.maximum(n, 1), q[:, :, :3])
    if c == 'R': q[h - 330:h - 180, 1310:1660, 3] = 0 # the second ring of light, lost without its glow
    out = bpy.data.images.new('t', w, h, alpha=True); out.pixels.foreach_set(q.ravel()); out.filepath_raw = f'{U}/hc_{c}.png'; out.file_format = 'PNG'; out.save(); print('CLEAN', c)
