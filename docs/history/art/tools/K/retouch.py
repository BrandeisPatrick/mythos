"""Repairs one place of a painted picture without painting the whole again (one window of the painter, about a minute).
   What is to be done stands in pics.py under MIX[picture]['retouch']: [dict(at=(x, y) middle of the window, words='...', free=.45, do=[steps of mixer.py laid over the painting first], spots=[(x, y, rx, ry, free) places to paint anew]), ...]
   retouch.py prep <picture>   -> mix/<picture>_touch.json for brushwork.py;      retouch.py paste <picture>   -> into mix/<picture>_done.png (the first painting stays as _done0.png); then mixer.py done <picture>"""
import sys, os, json, shutil, numpy as np
from PIL import Image
from mixer import Pic, W_, load, save, blur, smooth, pics
A = sys.argv; name = A[2]; s = Pic(name, {}); D, D0 = W_ + f'mix/{name}_done.png', W_ + f'mix/{name}_done0.png'; J = W_ + f'mix/{name}_touch.json'; tw, th = 576, 768
if A[1] == 'prep':
    if not os.path.exists(D0) or os.path.getmtime(D0) < os.path.getmtime(W_ + f'mix/{name}.json'): shutil.copy(D, D0)
    s.im = load(D0, (s.w, s.h)); base = s.im.copy(); jobs = []; b = np.clip(blur(s.body, 2 * s.u) * 1.6, 0, 1)
    for i, t in enumerate(s.mix['retouch']):
        s.free[:] = 0
        for q in t.get('do', []): getattr(s, q[0])(**q[1])
        for x, y, rx, ry, f in t.get('spots', []): e = np.hypot((s.xx / s.w - x) / rx, (s.yy / s.h - y) / ry); s.free = np.maximum(s.free, (1 - smooth(e, .7, 1.1)) * f)
        s.im = s.im * (1 - b[..., None]) + base * b[..., None]; m = blur(np.maximum(s.free, blur(s.free, 14 * s.u) * .9) * (1 - b * .85), 4 * s.u); w, h = [min(a, b) for a, b in zip(t.get('size', (tw, th)), (s.w, s.h))]
        x, y = [int(min(max(round(c * n - v / 2), 0), n - v)) // 8 * 8 for c, n, v in ((t['at'][0], s.w, w), (t['at'][1], s.h, h))]; top = float(max(m[y:y + h, x:x + w].max(), .3)); p = W_ + f'mix/{name}_touch{i}'
        save(s.im[y:y + h, x:x + w], p + '.png'); save(m[y:y + h, x:x + w] / top, p + '_free.png'); jobs.append(dict(name=f'{name}_touch{i}', out=p + '_done.png', src=p + '.png', map=p + '_free.png', free=round(top, 3), prompt=(t.get('words') or s.P['place']) + ', ' + pics.HAND, w=w, h=h, steps=t.get('steps', 7), seed=t.get('seed', 5), guide=7, x=x, y=y, tile=[w, h]))
        if os.path.exists(p + '_done.png'): os.remove(p + '_done.png')
    save(s.im, W_ + f'mix/{name}_touchall.png'); json.dump(jobs, open(J, 'w')); print('OK prep', name, len(jobs))
else:
    im = load(W_ + f'mix/{name}_touchall.png', (s.w, s.h))
    for j in json.load(open(J)):
        a, m = load(j['out']), np.asarray(Image.open(j['map']).convert('L'), np.float32) / 255; k = smooth(blur(m, 5 * s.u), .05, .5)[..., None]; n = 28; rx, ry = np.ones(j['w']), np.ones(j['h']); e = (np.arange(n) + .5) / n
        if j['x'] > 0: rx[:n] = e      # soft where the window ends inside the picture
        if j['x'] + j['w'] < s.w: rx[-n:] = e[::-1]
        if j['y'] > 0: ry[:n] = e
        if j['y'] + j['h'] < s.h: ry[-n:] = e[::-1]
        k = k * (ry[:, None] * rx[None])[..., None]; q = im[j['y']:j['y'] + j['h'], j['x']:j['x'] + j['w']]; im[j['y']:j['y'] + j['h'], j['x']:j['x'] + j['w']] = q * (1 - k) + a * k
    save(im, D); print('OK paste', name)
