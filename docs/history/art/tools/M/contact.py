"""contact.py <folder of the nine> <out.jpg> [folder to compare with]: the six monster cards, the two spells and the wide picture on one sheet, and all of them once more as small as a card lies on the table"""
import os, sys
from PIL import Image
D, out = sys.argv[1:3]; other = sys.argv[3] if len(sys.argv) > 3 else None
M = 'cindermaw megalorn dravenna fluxara cuculore trileon'.split(); R = 'smite mirror wide_fish'.split(); g = 12
def get(d, n, h): p = os.path.join(d, n + '.png'); im = Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (200, 300), '#400'); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def row(d, L, h): I = [get(d, n, h) for n in L]; o = Image.new('RGB', (sum(i.width for i in I) + g * (len(I) - 1), h), '#16181c'); x = 0; [o.paste(i, (sum(j.width for j in I[:k]) + g * k, 0)) for k, i in enumerate(I)]; return o
rows = []
for d in [D] + ([other] if other else []):
    a = row(d, M, 480); b = row(d, R, 100); b = row(d, R, round(100 * (a.width - 2 * g) / (b.width - 2 * g))); rows += [a, b, row(d, M + R, 108)]
W = max(r.width for r in rows); S = Image.new('RGB', (W + 2 * g, sum(r.height + g for r in rows) + g), '#16181c'); y = g
for r in rows: S.paste(r, (g, y)); y += r.height + g
S.save(out, quality=92); print(S.size)
