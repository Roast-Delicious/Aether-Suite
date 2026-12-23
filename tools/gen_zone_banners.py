# The continent map's zone markers (user Dec 23 04:16 "awesome! go for it";
# 6, "all in one", of mock/zone_banner9.py): a quest shield with crossed axes
# behind it and a flag in the zone's level color, and a small war banner for
# zones without quests. Blue and gold for the Alliance (a), skulls for the
# Horde (h). "city": no level range, a plain flag. The numbers are
# FontStrings in game. Our own drawings, no game emblems.
#   zm_shield_<a|h>_<gray|green|gold|red|city>.tga  256 px, art 148 x 168
#   zm_banner_<a|h>_<gray|green|gold|red>.tga       128 px, art 96 x 96
# (top left; AetherCoords' ZM constants match). About 1.6 to 2 times their
# size on screen, so they stay clean without mipmaps.
# Run from tools/: python3 -I gen_zone_banners.py  (needs cairocffi)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'mock'))
from PIL import Image
from zone_axes6 import GRAY, GREEN, GOLD, RED
from zone_banner9 import banner, onepiece, CITY, BW, BH, S
OUT = os.path.join(HERE, '..', 'AetherHub', 'Media')
def save(name, art, w, h, size):
    t = Image.new('RGBA', (size, size), (0, 0, 0, 0)); t.paste(S.fit(art, w, h), (0, 0))
    t.save(os.path.join(OUT, name + '.tga'), format='TGA', compression='tga_rle'); print('ok', name)
for side, horde in (('a', False), ('h', True)):
    for name, col in (('gray', GRAY), ('green', GREEN), ('gold', GOLD), ('red', RED), ('city', CITY)):
        save('zm_shield_%s_%s' % (side, name), onepiece(col, horde), BW, BH, 256)
        if col != CITY: save('zm_banner_%s_%s' % (side, name), banner(col, horde), 96, 96, 128)
