# Zone level axes for the continent map: F, runed iron, in high res (user Dec 21
# 09:42 "yes @ 24. go ahead with all changes"; mock/zone_axes5.py, drawn by
# mock/zone_axes4.py). Painted (the flat-art rule is case by case since Dec
# 21): hammered dark iron, runes and edge glowing in the level color; gray =
# outleveled, the runes gone dull. 128 px TGAs, one per color, made by area-
# averaging a 768 px drawing and sharpening it. Shown at 24 UI units.
# Run from tools/: python3 -I gen_zone_axes.py  (needs cairocffi)
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'mock'))
from gen_skins_art import write_rgba
from zone_axes4 import GRAY, GREEN, GOLD, RED
from zone_axes5 import texture
for name, col in (("gray", GRAY), ("green", GREEN), ("gold", GOLD), ("red", RED)):
    write_rgba(os.path.join(HERE, '..', 'AetherHub', 'Media', 'zl_axe_%s.tga' % name), texture(col))
    print("ok zl_axe_%s" % name)
