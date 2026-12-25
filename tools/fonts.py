"""The letters of the cards: Alegreya (names, words and sentences; open licence, assets/fonts/OFL-alegreya.txt), cut to what the game needs, with upright figures of one height as its own figures
(a canvas cannot ask for them).   python tools/fonts.py <folder with the @fontsource packages>   needs: fonttools, brotli"""
import os
import sys
from fontTools import subset
from fontTools.ttLib import TTFont

src, out = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts')
LETTERS = [*range(0x20, 0x7f), 0xb7, 0xd7, 0xa9, 0x2013, 0x2014, 0x2018, 0x2019, 0x201c, 0x201d, 0x2212, 0x2026]
for family, cut, to in (('alegreya-sc', '800-normal', 'alegreya-sc-800'), ('alegreya', '500-normal', 'alegreya-500'), ('alegreya', '800-normal', 'alegreya-800'), ('alegreya', '500-italic', 'alegreya-500i')):
    f = TTFont(f'{src}/{family}/package/files/{family}-latin-{cut}.woff2'); g = f['GSUB'].table; swap = {}
    for tag in ('lnum', 'tnum'):
        for r in g.FeatureList.FeatureRecord:
            if r.FeatureTag != tag: continue
            for i in r.Feature.LookupListIndex:
                for s in g.LookupList.Lookup[i].SubTable: swap.setdefault(tag, {}).update(getattr(getattr(s, 'ExtSubTable', s), 'mapping', {}))
    for t in f['cmap'].tables:
        for c in range(0x30, 0x3a):
            if c in t.cmap:
                n = t.cmap[c]
                for tag in ('lnum', 'tnum'): n = swap.get(tag, {}).get(n, n)
                t.cmap[c] = n
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['kern', 'liga']; o.name_IDs = [0, 1, 2, 13, 14]; q = subset.Subsetter(o); q.populate(unicodes=LETTERS); q.subset(f); f.flavor = 'woff2'; f.save(os.path.join(out, to + '.woff2')); print(to, os.path.getsize(os.path.join(out, to + '.woff2')) // 1024, 'KB', {chr(c): f.getBestCmap()[c] for c in (0x30, 0x37)})
