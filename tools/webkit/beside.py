# Lays the pictures of tools/webkit/look.mjs beside each other: WebKit, Chromium, and what differs, three times as strong.
#   python3 tools/webkit/beside.py build/webkit 844x390_middle out.jpg [width=640] [1home,7table]
import glob, os, sys; from PIL import Image, ImageChops
folder, begin, out = sys.argv[1:4]; W = int(sys.argv[4]) if len(sys.argv) > 4 else 640; only = sys.argv[5].split(',') if len(sys.argv) > 5 else None; rows = []
for f in sorted(glob.glob(f'{folder}/{begin}_*_webkit.png')):
    n = os.path.basename(f)[len(begin) + 1:-11]; g = f.replace('_webkit', '_chromium')
    if n == 'failed' or not os.path.exists(g) or (only and n not in only): continue
    a, b = Image.open(f).convert('RGB'), Image.open(g).convert('RGB'); b = b.resize(a.size); rows.append([x.resize((W, round(x.height * W / x.width)), Image.LANCZOS) for x in (a, b, ImageChops.difference(a, b).point(lambda x: min(255, x * 3)))])
im = Image.new('RGB', (3 * W + 12, sum(r[0].height + 6 for r in rows))); y = 0
for r in rows:
    for i, x in enumerate(r): im.paste(x, (i * (W + 6), y))
    y += r[0].height + 6
im.save(out, quality=88)
