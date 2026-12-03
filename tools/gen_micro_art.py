# Flat micro menu glyphs for AetherBars (user approved Dec 3 11:42, style A:
# all gold, navy cut-outs; arrow into the target). Drawing code:
# mock/micro_flat.py. Glyph only, on transparent, centered by its real outline;
# AetherBars draws the navy tile and the blue edge.
# Writes AetherHub/Media/micro/<kind>.tga (128 px); then tools/compress_tga.py.
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(ROOT, 'mock'))
import micro_flat as MF
import micro_shop as SH
sys.path.insert(0, HERE)
from gen_bag_art import write_tga

PX = 128
OUT = os.path.join(ROOT, 'AetherHub', 'Media', 'micro')

def glyph(kind):
    n = PX * MF.SS
    lay = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    if kind == 'shop':   # Forever's Help button opens the Shop: cart (user Dec 3 11:57)
        SH.shop(ImageDraw.Draw(lay), 'cart', n / 2, n / 2, n * .36)
    else:
        MF.glyph(ImageDraw.Draw(lay), kind, n / 2, n / 2, n * .36, MF.PALETTES['A'][kind])
    bb = lay.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
    out = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    out.paste(lay, (round(n / 2 - (bb[0] + bb[2]) / 2), round(n / 2 - (bb[1] + bb[3]) / 2)))
    return out.resize((PX, PX), Image.LANCZOS)

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in MF.ORDER + ['shop']: write_tga(os.path.join(OUT, k + '.tga'), glyph(k))
    print('%d micro glyphs -> %s' % (len(MF.ORDER) + 1, OUT))
