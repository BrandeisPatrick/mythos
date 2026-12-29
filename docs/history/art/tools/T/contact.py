"""One sheet to judge by: today's picture beside the new one, large, then both at card size on the table in colour and in grey.   python3 contact.py <out.jpg> [folder of the new ones]"""
import os, sys; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, '../dir'); out = sys.argv[1]; new = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, 'T')
N = 'cindermaw megalorn dravenna fluxara cuculore trileon smite mirror wide_fish'.split(); g = 10; rows = [N[:4], N[4:8], N[8:]]; cells = []; h = 540
def small(im, gh=108): s = im.resize((round(im.width * gh / im.height), gh), Image.LANCZOS); return s
for r in rows:
    line = []
    for n in r:
        im = [Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (960, 1440), '#444') for p in (f'{D}/B/{n}.png', f'{new}/{n}.png')]; k = h if n != 'wide_fish' else 700
        big = im[1].resize((round(im[1].width * k / im[1].height), k), Image.LANCZOS); s = [small(i) for i in im]; s = [s[0], s[1], s[0].convert('L').convert('RGB'), s[1].convert('L').convert('RGB')]
        if n == 'wide_fish': cw, ch = big.width + 300, 700; c = Image.new('RGB', (cw, ch), '#777'); c.paste(big, (0, 0)); [c.paste(q, (big.width + g, i * 138)) for i, q in enumerate(s)]
        else: cw = big.width + g + max(q.width for q in s); c = Image.new('RGB', (cw, h), '#777'); c.paste(big, (0, 0)); [c.paste(q, (big.width + g, i * (108 + 30))) for i, q in enumerate(s)]
        line.append(c)
    w = sum(c.width for c in line) + g * 2 * (len(line) - 1); L = Image.new('RGB', (w, max(c.height for c in line)), '#777'); x = 0
    for c in line: L.paste(c, (x, 0)); x += c.width + g * 2
    cells.append(L)
W = max(c.width for c in cells); S = Image.new('RGB', (W, sum(c.height + g * 2 for c in cells)), '#777'); y = 0
for c in cells: S.paste(c, (0, y)); y += c.height + g * 2
S.save(out, quality=90); print(S.size)
