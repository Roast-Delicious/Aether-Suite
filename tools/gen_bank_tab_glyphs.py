# Bank side tab = treasure chest, Auction House crest = coin sack
# (user Nov 28 11:19: A and D of mock/bank_tab.py). White with alpha,
# tinted Aether gold in game. Run from tools/: python3 gen_bank_tab_glyphs.py
import sys
sys.path.insert(0, '.')
from PIL import Image, ImageDraw
from gen_skins_art import write_rgba
s = open("../mock/bank_tab.py").read()
src = "W, K = 255, 0\n" + s[s.index("def chest("):s.index("def glyph(")]
ns = {}; exec(src, ns)
for name, fn in (("gl_chest", ns["chest"]), ("gl_coinsack", ns["coin_bag"])):
    size, S = 128, 8
    N = size * S
    a = Image.new('L', (N, N), 0); fn(ImageDraw.Draw(a), N)
    a = a.resize((size, size), Image.LANCZOS)
    im = Image.new('RGBA', (size, size), (255, 255, 255, 0)); im.putalpha(a)
    write_rgba('../AetherSkins/Media/%s.tga' % name, im)
    print("ok", name)
