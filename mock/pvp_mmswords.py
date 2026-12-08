# PvP timer, take 2 (user, Dec 8 11:39-11:42): the minimap's crossed flame
# swords (AetherHub/Media/mm_sword_x_gold + _silver, 5x5 flipbook of 200 px
# cells, 24 frames, silver 9 frames behind, gold under silver), no shield,
# down and to the left of the portrait, the time in front. Game size on the
# user's full shot mock/ref_ui_full_pvp.png (and the bright orange shot
# mock/ref_frames_pvp.png), 3x zoom, GIF.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = '/home/claude/aether-suite/'
FB = R + 'AetherHub/Media/Fonts/FiraSans-Bold.ttf'
GOLD = (255, 176, 0); DARK = (8, 10, 16)
G = Image.open(R + 'AetherHub/Media/mm_sword_x_gold.tga'); S = Image.open(R + 'AetherHub/Media/mm_sword_x_silver.tga')
def fr(sh, i): r, c = divmod(i % 24, 5); return sh.crop((c * 200, r * 200, c * 200 + 200, r * 200 + 200))
def swords(i, D, text, shade=True):
    im = fr(G, i).copy(); im.alpha_composite(fr(S, i + 9))
    im = im.crop((18, 8, 178, 168)).resize((D, D), Image.LANCZOS)   # art spans 51-145 x 16-160
    if shade:   # a soft dark shadow, so the glow reads on bright ground
        a = im.split()[3].filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
        sh = Image.new('RGBA', im.size, DARK + (0,)); sh.putalpha(a.point(lambda v: int(min(255, v * 1.1) * 0.7)))
        sh.alpha_composite(im); im = sh
    if text:
        d = ImageDraw.Draw(im); f = ImageFont.truetype(FB, 14)
        d.text((D / 2, D * 0.54), text, font=f, fill=(255, 255, 255), anchor='mm', stroke_width=2, stroke_fill=DARK)
    return im
FULL, ORANGE = R + 'mock/ref_ui_full_pvp.png', R + 'mock/ref_frames_pvp.png'
CROP = (790, 1100, 1270, 1390)            # the player and pet frames on the full shot
# offsets from the portrait center: full shot (885, 1138), orange shot (98, 113)
# (distance from the portrait center, size), both in portrait radii; 225 degrees
OPTS = [('A  Down-left, crossing the ring', 1.0, 1.15, True),
        ('B  Further out: the swords sit just under the blue ring (my pick)', 1.45, 1.15, True),
        ('C  Bigger', 1.1, 1.4, True),
        ('D  Like A, no shadow', 1.0, 1.15, False)]
def scene(o, i, text, shot='full'):
    _, dist, size, shade = OPTS[o]
    if shot == 'full': im = Image.open(FULL).convert('RGBA'); cx, cy, r = 944, 1223, 53
    else: im = Image.open(ORANGE).convert('RGBA'); cx, cy, r = 98, 113, 47
    dx = dy = dist * r * 0.7071; dx = -dx; D = int(size * r)
    b = swords(i, D, text, shade)
    im.alpha_composite(b, (int(cx + dx - D / 2), int(cy + dy - D / 2)))
    return im.crop(CROP) if shot == 'full' else im
if __name__ == '__main__':
    F = lambda s: ImageFont.truetype(FB, s)
    states = [('4:32', 'Wearing off: time left'), ('0:45', 'Last minute'), ('', 'PvP on / PvP zone: no time')]
    W, H = CROP[2] - CROP[0], CROP[3] - CROP[1]; pad, lab = 16, 26
    rows = [(OPTS[o][0], [scene(o, 0, s[0]) for s in states]) for o in range(4)]
    rows.append(('B on your bright orange shot', [scene(1, 0, s[0], 'orange').crop((0, 0, W, H)) for s in states]))
    out = Image.new('RGB', (pad + 3 * (W + pad), 40 + len(rows) * (H + lab + pad)), (24, 26, 32)); d = ImageDraw.Draw(out)
    d.text((pad, 10), 'PvP timer: the minimap swords, time in front. Game size (your shots, 1:1). Columns: ' + '; '.join(s[1] for s in states), font=F(14), fill=(220, 224, 232))
    y = 40
    for name, ims in rows:
        d.text((pad, y), name, font=F(16), fill=GOLD if 'pick' in name else (220, 224, 232))
        for i, im in enumerate(ims): out.paste(im.convert('RGB'), (pad + i * (W + pad), y + lab))
        y += H + lab + pad
    out.save(R + 'mock/out_pvp_mmswords.png')
    zc = (20, 20, 300, 250)
    zs = [scene(o, 0, '4:32').crop(zc).convert('RGB') for o in range(4)]
    zs = [z.resize((z.width * 3, z.height * 3), Image.NEAREST) for z in zs]
    z = Image.new('RGB', (2 * zs[0].width + 60, 2 * (zs[0].height + 40) + 40), (24, 26, 32)); d = ImageDraw.Draw(z)
    d.text((20, 8), 'Zoom 3x', font=F(18), fill=(220, 224, 232))
    for k, im in enumerate(zs):
        x = 20 + (k % 2) * (im.width + 20); yy = 40 + (k // 2) * (im.height + 40)
        d.text((x, yy), OPTS[k][0], font=F(16), fill=GOLD if k == 1 else (220, 224, 232)); z.paste(im, (x, yy + 22))
    z.save(R + 'mock/out_pvp_mmswords_zoom.png')
    frames = []
    for k in range(48):
        sec = 272 - k // 12
        im = scene(1, k, '%d:%02d' % (sec // 60, sec % 60)).crop((20, 20, 300, 250)).convert('RGB')
        frames.append(im.resize((im.width * 2, im.height * 2), Image.NEAREST))
    frames[0].save(R + 'mock/out_pvp_mmswords_anim.gif', save_all=True, append_images=frames[1:], duration=83, loop=0)
