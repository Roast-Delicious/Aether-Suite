# Book / letter window crest = open book (user Nov 28 21:58: C of
# mock/itemtext_crest.py). White with alpha, tinted Aether gold in game.
# Run from tools/: python3 gen_itemtext_crest.py
import sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from gen_skins_art import write_rgba
s = open("../mock/itemtext_crest.py").read()
src = "W, K = 255, 0\n" + s[s.index("def open_book("):s.index("def tga_glyph(")]
ns = {}; exec(src, ns)
size, S = 128, 8
N = size * S
a = Image.new('L', (N, N), 0); ns["open_book"](ImageDraw.Draw(a), N)
a = a.resize((size, size), Image.LANCZOS)
im = Image.new('RGBA', (size, size), (255, 255, 255, 0)); im.putalpha(a)
write_rgba('../AetherSkins/Media/gl_openbook.tga', im)
print("ok gl_openbook")
