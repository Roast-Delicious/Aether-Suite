# RLE-compress every TGA under the given folders (default: all addon Media),
# pixel-identical. Forever loads RLE TGAs (user's /skins rle test, Dec 3).
# Run after any art generator: python3 tools/compress_tga.py
import sys, glob, os
from PIL import Image
import numpy as np
roots = sys.argv[1:] or glob.glob(os.path.join(os.path.dirname(__file__), '..', 'Aether*'))
before = after = n = 0
for root in roots:
    for f in glob.glob(os.path.join(root, '**', '*.tga'), recursive=True):
        im = Image.open(f)
        if im.info.get('compression') == 'tga_rle':
            continue
        b = os.path.getsize(f); im.load()
        tmp = f + '.tmp'
        im.save(tmp, format='TGA', compression='tga_rle')
        if not (np.array(Image.open(tmp)) == np.array(im)).all():
            os.remove(tmp); print('MISMATCH, kept', f); continue
        os.replace(tmp, f)
        before += b; after += os.path.getsize(f); n += 1
print('%d files: %.1f MB -> %.1f MB' % (n, before / 2**20, after / 2**20))
