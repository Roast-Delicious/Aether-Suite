# Continent-map quest shield (AetherCoords 1.8.0, user Dec 4 12:06 "go with
# M"; 1.8.1, 12:30: navy panels): flat shield with a gold rim, navy rivets, navy panels split by
# gold seams, silver-bladed gold-hilted swords crossed behind it, navy
# outline. Our colours only. The numbers are FontStrings in game.
# Writes AetherHub/Media/mq_shield.tga (128x128, art in the top-left
# 117x128; the shield is 73 px tall inside it, see the Lua constants).
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'mock'))
os.chdir(os.path.join(HERE, '..', 'mock'))
import quest_shield_flat as Q
from PIL import Image
Q.PALETTE_ONLY = True
Q.PANEL, Q.PROG = Q.NAVY, Q.ABLUE      # 12:30: navy panels (the in-progress number is blue, in Lua)
H = 73
art = Q.flat_marker(H, (0, 0, 0), False)
print('art', art.size)
tex = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
tex.paste(art, (0, 0))
out = os.path.join(HERE, '..', 'AetherHub', 'Media', 'mq_shield.tga')
tex.save(out, format='TGA', compression='tga_rle')
print('wrote', out, 'texcoords', art.width / 128, art.height / 128)
