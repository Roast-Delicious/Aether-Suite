# User 12:33: the minimap's shield behind the crossed swords, with a navy
# face like the continent-map quest shields (1.8.1). Today's blue next to
# navy, same gold rim, smoke and flames.
import sys
sys.argv = ['x']
src = open('sword_shield_mist.py').read().split("\nif __name__ == '__main__':")[0]
M = {'__name__': 'mm'}; exec(compile(src, 'sword_shield_mist', 'exec'), M)
from PIL import Image, ImageDraw, ImageFont
R = M['R']; font = ImageFont.truetype(M['FB'], 16)
N = 48
M['SMK'] = M['smoke_frames'](N)
OPTS = [('Now', 'Aether blue shield (as it is)', M['BLUE']), ('New', 'Navy shield', M['NAVY'])]
frames = []
for i in range(N):
    t = (i % 24) / 24; tiles = []
    for k, lab, fill in OPTS:
        full = M['scene'](t, fill=fill, between=True, smoke_on=True, tm=i / N)
        c = full.crop((230, 0, 570, 270))
        z = full.crop((300, 0, 500, 100)); z = z.resize((z.width * 3, z.height * 3), Image.LANCZOS)
        tile = Image.new('RGB', (c.width + z.width + 30, max(c.height, z.height) + 36), (20, 22, 28))
        tile.paste(c, (10, 30)); tile.paste(z, (c.width + 20, 30))
        ImageDraw.Draw(tile).text((10, 6), k + '  ' + lab + '   (actual size; the top at 3x)', font=font, fill=(230, 230, 235))
        tiles.append(tile)
    Wt, Ht = tiles[0].size
    sheet = Image.new('RGB', (Wt, Ht * 2 + 20), (10, 10, 12))
    for j, tl in enumerate(tiles): sheet.paste(tl, (0, j * (Ht + 10)))
    frames.append(sheet)
frames[0].save(R + 'mock/out_minimap_shield_navy.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
frames[10].save(R + 'mock/out_minimap_shield_navy.png'); print('done', frames[0].size)
