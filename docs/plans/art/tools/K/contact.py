"""One sheet of the finished nine: large, then at hand size (74 x 108) and in grey, with today's pictures below for comparison.   contact.py out.jpg [today=0]"""
import sys, os
from PIL import Image, ImageDraw
A = sys.argv; O = A[1]; T = 'today=0' not in A; R = '/home/user/mythos/build/lab/build/art/dir/'; N = ['cindermaw', 'megalorn', 'dravenna', 'fluxara', 'cuculore', 'trileon', 'smite', 'mirror', 'wide_fish']
def get(d, n):
    p = f'{R}{d}/{n}.png'; p = p if os.path.exists(p) else p[:-3] + 'jpg'; return Image.open(p).convert('RGB') if os.path.exists(p) else Image.new('RGB', (960, 1440), '#333')
g = 10; H = 520; W = 6 * int(H * 2 / 3) + 7 * g
def rows(d, y0, S, H, small=True):
    x = g
    for n in N[:6]: i = get(d, n).resize((round(H * 2 / 3), H), Image.LANCZOS); S.paste(i, (x, y0)); x += i.width + g
    x, y, h = g, y0 + H + g, round(H * .855)
    for n in N[6:8]: i = get(d, n); i = i.resize((round(h * 1050 / 1200), h), Image.LANCZOS); S.paste(i, (x, y)); x += i.width + g
    i = get(d, N[8]); i = i.resize((round(h * 16 / 9), h), Image.LANCZOS); S.paste(i, (x, y)); x += i.width + g
    if small:
        X = x
        for n in N[:6]:
            i = get(d, n).resize((74, 108), Image.LANCZOS); S.paste(i, (x, y)); S.paste(i.convert('L').convert('RGB'), (x, y + 340 // 1 if False else y + 118)); x += 80
            if x + 74 > S.width: x = X; y += 236
S = Image.new('RGB', (W, 2 * g + H + g + round(H * .855) + (30 + 330 if T else 0)), '#15151b'); rows('K', g, S, H); 
if T:
    y = S.height - 340; x = g; d = ImageDraw.Draw(S); d.text((g, y), "today's pictures", fill='#ccc'); y += 20
    for n in N: i = get('B', n); h = 310; i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS); S.paste(i, (x, y)); x += i.width + 6
S.save(O, quality=93); print(O, S.size)
