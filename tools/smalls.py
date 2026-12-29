# The small figures (the wall of decks, the rival on the key, the road): each painted ace whole, from his free figure (assets/look3/free_<slug>.webp).
#   python3 -I tools/smalls.py [fish kitchen ...]     without a name: all -> assets/look3/small_<deck>.webp, 240 x 240, clear ground
import sys, os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); K = 'assets/look3/'
ACE = dict(dragon='ashkarion', fish='megalorn', kitchen='clubossus', topology='nodurath', hero='aurorin', magician='folianix', myth='heliantheon', garden='sylvagrand', dino='regnath', egypt='khepharon', norse='drakhavn', candy='torteron', tech='polarion', pixel='draxelor', puppet='maestrigon', trooper='bastigon', undead='obsequia', bird='kondorath', racer='torquebull', sports='overtime', starship='dawnkeel', shadow='kohakura')
KEEP = set()  # Clockwork has no free figure and keeps its 3D one
for deck in sys.argv[1:] or [d for d in ACE if d not in KEEP]:
    im = Image.open(f'{K}free_{ACE[deck]}.webp').convert('RGBA'); im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 24 else 0).getbbox()); im.thumbnail((236, 236), Image.LANCZOS)
    full = im.getchannel('A').point(lambda v: 255 if v > 40 else 0).histogram()[255] / 57600; q = max(.84, min(1, (.42 / full) ** .5)); im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS)  # none weighs much more than the others
    out = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); out.alpha_composite(im, ((240 - im.width) // 2, (240 - im.height) // 2)); out.save(f'{K}small_{deck}.webp', quality=84, method=6)
