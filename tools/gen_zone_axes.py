# Zone level axes for the continent map (user Dec 7 08:57: A2 of
# mock/zone_axes2.py: double-bit battle axe, dark outline, dark wood handle,
# two-tone blades with a light cutting edge). One TGA per color, colors baked.
# Run from tools/: python3 -I gen_zone_axes.py
import sys, math
sys.path.insert(0, '.')
from PIL import Image
from gen_skins_art import write_rgba
ns = {}
src = open('../mock/zone_axes2.py').read()
src = src[src.index("GRAY, GREEN, GOLD, RED"):src.index("base = Image.open(src)")]
exec("import math\nfrom PIL import Image, ImageDraw, ImageFilter\nL = 16\n" + src, ns)
for name, col in (("gray", ns['GRAY']), ("green", ns['GREEN']), ("gold", ns['GOLD']), ("red", ns['RED'])):
    im = ns['draw_axe'](64, col, "tone")
    write_rgba('../AetherHub/Media/zl_axe_%s.tga' % name, im)
    print("ok zl_axe_%s" % name)
