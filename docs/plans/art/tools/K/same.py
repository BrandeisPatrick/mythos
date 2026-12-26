"""Is it still our monster? The plain render beside the finished picture, only the monster, on grey.   same.py out.jpg names..."""
import sys, numpy as np
from PIL import Image
import pics
out, names = sys.argv[1], sys.argv[2:]; row = []; H = 620
for n in names:
    w, h = pics.PIC[n]['size']; f = np.asarray(Image.open(f'fig/{n}.png').convert('RGBA'), np.float32) / 255; b = np.asarray(Image.open(f'fig/{n}_mask.png').convert('RGBA'), np.float32)[..., 3:] / 255; k = Image.open(f'../dir/K/{n}.png').convert('RGB'); s = max(w / k.width, h / k.height, 1); o = pics.OUT.get((w, h), (w, h)); q = max(o[0] / w, o[1] / h, 1)
    k = np.asarray(k, np.float32) / 255; dx, dy = (round(w * q) - o[0]) // 2, (round(h * q) - o[1]) // 2; r = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8).squeeze()).resize((round(w * q), round(h * q)), Image.LANCZOS), np.float32) / 255
    f, b = r(f[..., :3])[dy:dy + o[1], dx:dx + o[0]], r(b)[dy:dy + o[1], dx:dx + o[0]][..., None]; g = np.array((.42, .45, .5))
    for a in (f, k): row.append(Image.fromarray((np.clip(a * b + g * (1 - b), 0, 1) * 255).astype(np.uint8)).resize((round(o[0] * H / o[1]), H), Image.LANCZOS))
S = Image.new('RGB', (sum(i.width for i in row) + 4 * len(row), H)); x = 0
for i in row: S.paste(i, (x, 0)); x += i.width + 4
S.save(out, quality=92); print(S.size)
