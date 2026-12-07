# Macro window crest = a bold slash (user Dec 7 05:10: A of mock/macro_crest.py).
# White with alpha, tinted Aether gold in game. Run from tools/.
import sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from gen_skins_art import write_rgba
s = open("../mock/macro_crest.py").read()
src = "W, K = 255, 0\n" + s[s.index("def slash("):s.index("def scroll(")]
ns = {}; exec(src, ns)
size, S = 128, 8
N = size * S
a = Image.new('L', (N, N), 0); ns["slash"](ImageDraw.Draw(a), N)
a = a.resize((size, size), Image.LANCZOS)
im = Image.new('RGBA', (size, size), (255, 255, 255, 0)); im.putalpha(a)
write_rgba('../AetherHub/Media/gl_slash.tga', im)
print("ok gl_slash")
