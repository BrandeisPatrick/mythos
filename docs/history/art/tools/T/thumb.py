"""Small quick pictures of the shots to choose from: thumb.py <out.jpg> <shot> ..."""
import sys, time; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ink import *
from PIL import Image
out, names = sys.argv[1], sys.argv[2:]; ims = []
PAL = dict(cindermaw=('#ffe2a0', '#e0602c', '#571a2e'), megalorn=('#dff4f0', '#5fb0c4', '#123a5c'), dravenna=('#ffd9b0', '#d98a7a', '#4a2a52'), fluxara=('#c9d8ff', '#4a5cc0', '#1a1850'), cuculore=('#fff0c8', '#f0b8a0', '#6a86b8'), trileon=('#e8f4ff', '#6ab0e8', '#2a5aa8'), smite=('#ffd890', '#8a4a80', '#231a48'), mirror=('#f0a0e0', '#7a3aa8', '#1c1244'), wide=('#bfe4e8', '#3f7f9c', '#0d2440'))
for n in names:
    t = time.time(); P = Passes(n, HERE + '/thumb'); S = Sheet(P.w, P.h, P.u); a, b, c = PAL[n.split('_')[0]]; S.lay(ramp(np.clip(S.y / S.h + .12 * noise(S.x / P.w * 3, S.y / P.h * 5, 3, 3), 0, 1), (0, c), (.5, b), (1, a)))
    o, A = figure(P, rim=a, flat=2.5, outer=5, inner=2.2, fine=1.2); S.lay(o, A); im = S.save(f'{HERE}/thumb/{n}.png', P.w // 2); ims.append(Image.fromarray((im * 255).astype(np.uint8))); print(n, round(time.time() - t, 1), flush=True)
h = 330; ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; s = Image.new('RGB', (sum(i.width + 6 for i in ims), h + 116), '#777'); x = 0
for i in ims: s.paste(i, (x, 0)); q = i.resize((round(i.width * 108 / h), 108), Image.LANCZOS); s.paste(q, (x, h + 6)); s.paste(q.convert('L'), (x + q.width + 6, h + 6)); x += i.width + 6
s.save(out, quality=92)
